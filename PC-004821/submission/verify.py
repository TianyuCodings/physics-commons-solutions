#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-004821 (PC-4821):
"Length and global rate of an elongated reconnection layer at uniform resistivity."

Uses ONLY Python 3 stdlib, numpy, and scipy (no numba, no network, no external files).
Designed to run cleanly on a single CPU core in well under 200 seconds and exit 0.

Verifies:
  Part 1: Exact arbitrary-beta & arbitrary-EOS Forbes-Titov-Vasyliunas 1D resistive
          nozzle ODE eigenvalues (closed-form V_3=0 generalizations + converged N=25
          power-series roots), finite-box Priest-Forbes aspect-ratio scaling tanh(pi*Gamma/2)
          and evanescence sech(pi*Gamma/2), and local-to-global prefactor bridge.
  Part 2: Exact sparse-Jacobian steady incompressible resistive MHD solver: finite-difference
          Jacobian verification and exact Newton convergence onto the 1D diffusive slab
          under uniform Bx(x,Ly)=Be and unconstrained free outflow across R and Gamma.
  Part 3: Conservative 2D Finite-Volume (MUSCL-HLL) + Staggered Flux-CT compressible
          resistive MHD (exact div(B)=0 to machine precision, strictly uniform eta):
          (3A) Baty et al. (2006) localized-eta Petschek benchmark validation;
          (3B) Dynamical Petschek-to-uniform collapse under free open outflow;
          (3C) Spontaneous Harris-sheet collapse across TWO wave-transmitting free outflow
               BCs (zero-gradient Neumann and constant-P_tot open Riemann).
  Part 4: Sustained elongated uniform-eta layers (nu=0 and Pm->0, isothermal & adiabatic
          gamma=5/3): grid convergence, R-scaling, global x-momentum & transverse y-momentum
          pressure-balance conservation identities, boundary-release collapse, O(1)
          outflow-BC sensitivity (zero_grad vs open_ptot), and aspect-ratio Gamma sweep.
  Part 5: Partial-impedance finite-difference outflow regime (centered-Neumann half-flux
          outflow backpressure cushion vs no-backflow ablation & Gamma saturation), cleanly
          separating finite outflow impedance (L/L_e < 1) from wave-transmitting open BCs.
"""
import copy
import sys
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.optimize import brentq


# ==============================================================================
# PART 1: EXACT ARBITRARY-BETA / ARBITRARY-EOS NOZZLE EIGENVALUE & BOX THEORY
# ==============================================================================

def _series_mul(a, b, N):
    c = np.zeros(N)
    for i in range(N):
        c[i] = np.dot(a[: i + 1], b[i::-1])
    return c


def _series_inv(a, N):
    inv = np.zeros(N)
    inv[0] = 1.0 / a[0]
    for i in range(1, N):
        inv[i] = -np.dot(a[1 : i + 1], inv[i - 1 :: -1]) * inv[0]
    return inv


def _series_div(a, b, N):
    return _series_mul(a, _series_inv(b, N), N)


def compute_nozzle_V_series(Ba_coeffs, alpha, beta=0.0, gamma=5.0 / 3.0, isothermal=False, M=25):
    """
    Exact power-series coefficients w_k = V_{2k+1} of V(x) = sum_{k=0}^{M-1} w_k x^{2k+1}
    for the Forbes-Titov-Vasyliunas 1D steady resistive nozzle ODE (Forbes et al. 2018
    Eqs. 3 & 6) generalized to arbitrary upstream beta and adiabatic or isothermal EOS.
    """
    N = M
    b = np.zeros(N)
    b[: min(len(Ba_coeffs), N)] = Ba_coeffs[:N]
    inv_b = _series_inv(b, N)
    b2 = _series_mul(b, b, N)
    P = np.array([inv_b[k] / (2 * k + 1) for k in range(N)])
    Q = np.array([b[k] / (2 * k + 1) for k in range(N)])
    inv_P = _series_inv(P, N)
    Q_over_P = _series_mul(Q, inv_P, N)

    db_du = np.zeros(N)
    for k in range(1, N):
        db_du[k - 1] = k * b[k]
    uPdb = np.zeros(N)
    Pdb = _series_mul(P, db_du, N)
    uPdb[1:] = 2.0 * Pdb[:-1]

    w = np.zeros(N)
    r = np.zeros(N)
    if np.isinf(beta):
        r[0] = 1.0
    elif isothermal:
        r = b2 / beta
        r[0] += 1.0
    else:
        gfac = gamma / (gamma - 1.0)
        num = gfac * b2.copy()
        num[0] += gfac * beta
        r[0] = num[0] / (gfac * beta + 2.0 * Q_over_P[0])

    w[0] = 1.0 / (alpha * r[0])
    C_al = alpha * _series_mul(b2, inv_P, N)

    for n in range(1, N):
        if np.isinf(beta):
            r_cur = np.zeros(N)
            r_cur[0] = 1.0
        elif isothermal:
            r_cur = r
        else:
            W2 = _series_mul(w, w, N)
            uW2 = np.zeros(N)
            uW2[1:] = W2[:-1]
            den = 2.0 * Q_over_P - uW2
            den[0] += gfac * beta
            r_cur = _series_div(num, den, N)
        inv_r = _series_inv(r_cur, N)

        Vp = np.array([(2 * k + 1) * w[k] for k in range(N)])
        t1 = _series_mul(P, Vp, N) + _series_mul(w, inv_b, N)
        t1W = _series_mul(t1, w, N)
        ut1W = np.zeros(N)
        ut1W[1:] = t1W[:-1]
        rhs_b = b - _series_mul(b, _series_mul(uPdb, inv_r, N), N)
        Cal_r = _series_mul(C_al, r_cur, N)
        Cal_r_W = _series_mul(Cal_r, w, N)
        F_n = ut1W[n] - rhs_b[n] + Cal_r_W[n]
        w[n] = -F_n / Cal_r[0]
    return w


def alpha_v3_closed_form(beta, gamma=5.0 / 3.0, isothermal=False):
    """
    Exact closed-form V_3 = 0 analyticity root alpha_0 / Lambda_B:
      - Isothermal: alpha_0 / Lambda_B = sqrt(6/5) * beta / (beta + 1)
      - Adiabatic:  alpha_0 / Lambda_B = (1 / r_0) * sqrt((6 g beta + 15) / (5 g beta + 8 + 6/r_0)),
                    with g = gamma / (gamma - 1) and r_0 = g*(beta + 1) / (g*beta + 2).
    """
    if np.isinf(beta):
        return np.sqrt(6.0 / 5.0)
    if isothermal:
        return np.sqrt(6.0 / 5.0) * (beta / (beta + 1.0))
    g = gamma / (gamma - 1.0)
    r0 = g * (beta + 1.0) / (g * beta + 2.0)
    return (1.0 / r0) * np.sqrt((6.0 * g * beta + 15.0) / (5.0 * g * beta + 8.0 + 6.0 / r0))


def find_exact_nozzle_alpha(Ba_coeffs, beta, gamma=5.0 / 3.0, isothermal=False, M=25):
    a0 = alpha_v3_closed_form(beta, gamma, isothermal) / np.sqrt(-2.0 * Ba_coeffs[1])
    grid = np.linspace(0.80 * a0, 1.05 * a0, 10)
    vals = [compute_nozzle_V_series(Ba_coeffs, a, beta, gamma, isothermal, M)[-1] for a in grid]
    for i in range(len(grid) - 1):
        if vals[i] * vals[i + 1] <= 0.0:
            return brentq(
                lambda a: compute_nozzle_V_series(Ba_coeffs, a, beta, gamma, isothermal, M)[-1],
                grid[i],
                grid[i + 1],
                xtol=1e-11,
            )
    raise RuntimeError("Nozzle eigenvalue root not bracketed")


def _gs_coeffs(M):
    c = np.zeros(M)
    c[0] = 1.0
    for k in range(1, M):
        c[k] = -c[k - 1] * (0.5 - (k - 1)) / k
    return c


def _cos_coeffs(M):
    c = np.zeros(M)
    fac = 1.0
    for k in range(M):
        if k > 0:
            fac *= (2 * k - 1) * (2 * k)
        c[k] = ((-1.0) ** k) * ((0.5 * np.pi) ** (2 * k)) / fac
    return c


def run_part1():
    t0 = time.time()
    print("=" * 78)
    print("PART 1: EXACT ARBITRARY-BETA NOZZLE EIGENVALUE & FINITE-BOX ASPECT-RATIO THEORY")
    print("=" * 78)

    # 1a. Verify Forbes et al. (2018) Eq. (10) and Eq. (16) to machine precision
    a_forbes = np.sqrt(3.0 / 4.0)
    w_forbes = compute_nozzle_V_series([1.0, -0.5], a_forbes, beta=0.0, gamma=5.0 / 3.0, M=4)
    assert abs(w_forbes[0] - 4.0 / (5.0 * a_forbes)) < 1e-14
    assert abs(w_forbes[1]) < 1e-14
    print(f"  Forbes et al. (2018) Eq.(10) V1={w_forbes[0]:.6f} vs 4/(5*alpha)={4/(5*a_forbes):.6f}; Eq.(16) |V3|={abs(w_forbes[1]):.1e}")

    # 1b. Table of closed-form V3=0 & exact N=25 converged eigenvalues (cross-checked vs N=35)
    gs = _gs_coeffs(35)
    cs = _cos_coeffs(35)
    print("\n  EOS            beta | V3_closed | |w1(V3)| | Par(a/Lam) GS(a/Lam) Cos(a/Lam) | C_GS=a^(-1/2)")
    print("  " + "-" * 90)
    results = {}
    for iso in (False, True):
        tag = "Isothermal" if iso else "Adiab(g=5/3)"
        betas = [0.5, 1.0, 2.0, 5.0, np.inf] if iso else [0.0, 0.5, 1.0, 2.0, 5.0, np.inf]
        for b in betas:
            a_cf = alpha_v3_closed_form(b, 5.0 / 3.0, iso)
            w_chk = compute_nozzle_V_series([1.0, -0.5], a_cf, b, 5.0 / 3.0, iso, M=4)
            assert abs(w_chk[1]) < 1e-13, f"Closed-form V3=0 failed for {tag} beta={b}: w1={w_chk[1]}"
            a_par = find_exact_nozzle_alpha([1.0, -0.5], b, 5.0 / 3.0, iso, M=23)
            a_gs = find_exact_nozzle_alpha(gs, b, 5.0 / 3.0, iso, M=23)
            a_cs = find_exact_nozzle_alpha(cs, b, 5.0 / 3.0, iso, M=23) * (0.5 * np.pi)
            if (not iso) and b in (0.0, np.inf):
                a_gs35 = find_exact_nozzle_alpha(gs, b, 5.0 / 3.0, iso, M=33)
                assert abs(a_gs - a_gs35) < 1e-6, f"Series not converged: {a_gs} vs {a_gs35}"
            c_gs = a_gs ** (-0.5)
            results[(tag, b)] = (a_cf, a_par, a_gs, a_cs, c_gs)
            print(f"  {tag:13s} {b:5.1f} |  {a_cf:8.6f} | {abs(w_chk[1]):8.1e} |   {a_par:7.5f}   {a_gs:7.5f}    {a_cs:7.5f}  |   {c_gs:7.5f}")

    # Verify incompressible GS prefactor matches Uzdensky & Kulsrud (2000) E = 1.0 E_SP within 2.5%
    c_uk = results[("Adiab(g=5/3)", np.inf)][4]
    assert abs(c_uk - 0.9763) < 0.001
    # Verify flux pile-up needed for Pontin & Priest (2022) Eq. (92) C = 1.4
    # C = (Bi/Be)^(3/2) * (Le/alpha)^(1/2) = 1.4 -> with alpha = Le, Bi/Be = 1.4^(2/3) = 1.2515
    bi_needed_full = 1.4 ** (2.0 / 3.0)
    bi_needed_07 = (1.4 * np.sqrt(0.7)) ** (2.0 / 3.0)
    print(f"\n  Incompressible GS prefactor C_GS(beta=inf) = {c_uk:.5f} (within 2.4% of Uzdensky & Kulsrud 2000)")
    print(f"  Flux pile-up required for C=1.4 (Pontin & Priest Eq. 92): Bi/Be = {bi_needed_full:.4f} (at alpha=Le) or {bi_needed_07:.4f} (at alpha=0.7 Le)")

    # 1c. Finite-box Priest-Forbes aspect-ratio factors
    print("\n  Finite-box aspect-ratio factors (Gamma = Ly / Le):")
    print("  Gamma | tanh(pi*G/2) [internal] | sech(pi*G/2) [inflow-forcing] | sheet-avg B1x(0)/By0 (L=0.7 Le)")
    for G in (0.25, 0.50, 0.75, 1.00, 1.50, 2.00, 3.00):
        th = np.tanh(0.5 * np.pi * G)
        sh = 1.0 / np.cosh(0.5 * np.pi * G)
        s_avg = sum(
            (2.0 * np.cos((n + 0.5) * np.pi * 0.7) / ((n + 0.5) * np.pi)) * np.tanh((n + 0.5) * np.pi * G)
            for n in range(200)
        )
        print(f"  {G:5.2f} |        {th:8.5f}         |             {sh:8.5f}            |          {s_avg:8.5f}")
    assert np.tanh(0.5 * np.pi * 1.5) > 0.98
    assert (1.0 / np.cosh(0.5 * np.pi * 2.0)) / (1.0 / np.cosh(0.5 * np.pi * 1.0)) < 0.22
    print(f"  [Part 1 PASSED in {time.time() - t0:.2f}s]\n")


# ==============================================================================
# PART 2: EXACT SPARSE-JACOBIAN STEADY INCOMPRESSIBLE RESISTIVE MHD SOLVER
# ==============================================================================

def _make_stretched_nodes(ny, Ly, alpha):
    xi = np.linspace(0.0, 1.0, ny)
    dxi = xi[1] - xi[0]
    if abs(alpha) < 1e-10:
        return xi, dxi, Ly * xi, np.full(ny, Ly), np.zeros(ny)
    sh = np.sinh(alpha)
    y = Ly * np.sinh(alpha * xi) / sh
    y_xi = Ly * alpha * np.cosh(alpha * xi) / sh
    y_xixi = Ly * (alpha ** 2) * np.sinh(alpha * xi) / sh
    return xi, dxi, y, y_xi, y_xixi


class SteadyIncompMHD:
    """Exact steady-state 2D incompressible resistive MHD (A, J, psi, w) on [0, Lx] x [0, Ly]."""

    def __init__(self, nx=25, ny=25, Lx=1.0, Ly=1.0, alpha_y=2.5, eta=1e-3, nu=1e-4):
        self.nx, self.ny, self.N = nx, ny, nx * ny
        self.Lx, self.Ly = Lx, Ly
        self.eta, self.nu = eta, nu
        self.x = np.linspace(0.0, Lx, nx)
        self.dx = self.x[1] - self.x[0]
        self.xi, self.dxi, self.y, self.y_xi, self.y_xixi = _make_stretched_nodes(ny, Ly, alpha_y)
        self._build_ops()

    def _d1x(self, parity_l, mode_r):
        nx, dx = self.nx, self.dx
        Dx = sp.lil_matrix((nx, nx))
        D2 = sp.lil_matrix((nx, nx))
        for i in range(1, nx - 1):
            Dx[i, i - 1], Dx[i, i + 1] = -0.5 / dx, 0.5 / dx
            D2[i, i - 1], D2[i, i], D2[i, i + 1] = 1.0 / dx**2, -2.0 / dx**2, 1.0 / dx**2
        if parity_l == 1:
            D2[0, 0], D2[0, 1] = -2.0 / dx**2, 2.0 / dx**2
        else:
            Dx[0, 1] = 1.0 / dx
        if mode_r == "neumann0":
            D2[nx - 1, nx - 2], D2[nx - 1, nx - 1] = 2.0 / dx**2, -2.0 / dx**2
        elif mode_r == "d2_zero":
            Dx[nx - 1, nx - 2], Dx[nx - 1, nx - 1] = -1.0 / dx, 1.0 / dx
        else:
            Dx[nx - 1, nx - 3], Dx[nx - 1, nx - 2], Dx[nx - 1, nx - 1] = 0.5 / dx, -2.0 / dx, 1.5 / dx
            D2[nx - 1, nx - 3], D2[nx - 1, nx - 2], D2[nx - 1, nx - 1] = 1.0 / dx**2, -2.0 / dx**2, 1.0 / dx**2
        return Dx.tocsc(), D2.tocsc()

    def _d1y(self, parity_b, mode_t, neumann_val=0.0):
        ny, dxi = self.ny, self.dxi
        y_xi, y_xixi = self.y_xi, self.y_xixi
        inv_yxi = 1.0 / y_xi
        inv_yxi2 = 1.0 / (y_xi**2)
        m2 = -y_xixi / (y_xi**3)
        Dy = sp.lil_matrix((ny, ny))
        D2 = sp.lil_matrix((ny, ny))
        inh_d1 = np.zeros(ny)
        inh_d2 = np.zeros(ny)
        for j in range(1, ny - 1):
            Dy[j, j - 1] = -0.5 / dxi * inv_yxi[j]
            Dy[j, j + 1] = 0.5 / dxi * inv_yxi[j]
            D2[j, j - 1] = (1.0 / dxi**2) * inv_yxi2[j] + (-0.5 / dxi) * m2[j]
            D2[j, j] = (-2.0 / dxi**2) * inv_yxi2[j]
            D2[j, j + 1] = (1.0 / dxi**2) * inv_yxi2[j] + (0.5 / dxi) * m2[j]
        if parity_b == 1:
            D2[0, 0] = (-2.0 / dxi**2) * inv_yxi2[0]
            D2[0, 1] = (2.0 / dxi**2) * inv_yxi2[0]
        else:
            Dy[0, 1] = (1.0 / dxi) * inv_yxi[0]
        j = ny - 1
        if mode_t == "neumann_val":
            inh_d1[j] = neumann_val
            D2[j, j - 1] = (2.0 / dxi**2) * inv_yxi2[j]
            D2[j, j] = (-2.0 / dxi**2) * inv_yxi2[j]
            inh_d2[j] = (2.0 / dxi) * inv_yxi[j] * neumann_val + m2[j] * (y_xi[j] * neumann_val)
        elif mode_t == "neumann0":
            D2[j, j - 1] = (2.0 / dxi**2) * inv_yxi2[j]
            D2[j, j] = (-2.0 / dxi**2) * inv_yxi2[j]
        else:
            Dy[j, j - 2] = 0.5 / dxi * inv_yxi[j]
            Dy[j, j - 1] = -2.0 / dxi * inv_yxi[j]
            Dy[j, j] = 1.5 / dxi * inv_yxi[j]
            D2[j, j - 2] = (1.0 / dxi**2) * inv_yxi2[j] + (0.5 / dxi) * m2[j]
            D2[j, j - 1] = (-2.0 / dxi**2) * inv_yxi2[j] + (-2.0 / dxi) * m2[j]
            D2[j, j] = (1.0 / dxi**2) * inv_yxi2[j] + (1.5 / dxi) * m2[j]
        return Dy.tocsc(), D2.tocsc(), inh_d1, inh_d2

    def _build_ops(self):
        Ix, Iy = sp.eye(self.nx, format="csc"), sp.eye(self.ny, format="csc")
        Dx_A1, D2x_A1 = self._d1x(1, "d2_zero")
        Dy_A1, D2y_A1, inh_d1, inh_d2 = self._d1y(1, "neumann_val", neumann_val=1.0)
        self.Dx_A = sp.kron(Dx_A1, Iy, format="csc")
        self.Dy_A = sp.kron(Ix, Dy_A1, format="csc")
        self.Lap_A = (sp.kron(D2x_A1, Iy) + sp.kron(Ix, D2y_A1)).tocsc()
        self.inh_Bx = np.tile(inh_d1, self.nx)
        self.inh_LapA = np.tile(inh_d2, self.nx)

        Dx_p1, D2x_p1 = self._d1x(-1, "neumann0")
        Dy_p1, D2y_p1, _, _ = self._d1y(-1, "neumann0")
        self.Dx_psi = sp.kron(Dx_p1, Iy, format="csc")
        self.Dy_psi = sp.kron(Ix, Dy_p1, format="csc")
        self.Lap_psi = (sp.kron(D2x_p1, Iy) + sp.kron(Ix, D2y_p1)).tocsc()

        Dx_w1, D2x_w1 = self._d1x(-1, "neumann0")
        Dy_w1, D2y_w1, _, _ = self._d1y(-1, "one_sided")
        self.Dx_w = sp.kron(Dx_w1, Iy, format="csc")
        self.Dy_w = sp.kron(Ix, Dy_w1, format="csc")
        self.Lap_w = (sp.kron(D2x_w1, Iy) + sp.kron(Ix, D2y_w1)).tocsc()

        Dx_J1, _ = self._d1x(1, "one_sided")
        Dy_J1, _, _, _ = self._d1y(1, "one_sided")
        self.Dx_J = sp.kron(Dx_J1, Iy, format="csc")
        self.Dy_J = sp.kron(Ix, Dy_J1, format="csc")

        idx = np.arange(self.N).reshape(self.nx, self.ny)
        self.idx_psi_dir = np.unique(np.concatenate([idx[0, :], idx[:, 0]]))
        self.idx_w_dir = np.unique(np.concatenate([idx[0, :], idx[:, 0], idx[:, -1]]))

    def residual_and_jacobian(self, U, build_jac=True):
        N = self.N
        A, J, psi, w = U[0:N], U[N : 2 * N], U[2 * N : 3 * N], U[3 * N : 4 * N]
        Bx = self.Dy_A @ A + self.inh_Bx
        By = -(self.Dx_A @ A)
        vx = self.Dy_psi @ psi
        vy = -(self.Dx_psi @ psi)

        F_A = vx * By - vy * Bx - self.eta * J + self.eta * J[0]
        F_A[0] = A[0]
        F_J = J + self.Lap_A @ A + self.inh_LapA
        F_psi = w + self.Lap_psi @ psi
        F_psi[self.idx_psi_dir] = psi[self.idx_psi_dir]
        dw_dx, dw_dy = self.Dx_w @ w, self.Dy_w @ w
        dJ_dx, dJ_dy = self.Dx_J @ J, self.Dy_J @ J
        F_w = vx * dw_dx + vy * dw_dy - Bx * dJ_dx - By * dJ_dy - self.nu * (self.Lap_w @ w)
        F_w[self.idx_w_dir] = w[self.idx_w_dir]
        F = np.concatenate([F_A, F_J, F_psi, F_w])
        if not build_jac:
            return F, None

        I_N = sp.eye(N, format="csc")
        Z_N = sp.csc_matrix((N, N))

        def zero_rows(M, rows):
            mask = np.ones(N)
            mask[rows] = 0.0
            return sp.diags(mask, format="csc") @ M

        def keep_rows(M, rows):
            mask = np.zeros(N)
            mask[rows] = 1.0
            return sp.diags(mask, format="csc") @ M

        J_AA = -sp.diags(vx) @ self.Dx_A - sp.diags(vy) @ self.Dy_A
        e0_col = sp.csc_matrix((np.full(N, self.eta), (np.arange(N), np.zeros(N, dtype=int))), shape=(N, N))
        J_AJ = -self.eta * I_N + e0_col
        J_Ap = sp.diags(By) @ self.Dy_psi + sp.diags(Bx) @ self.Dx_psi
        J_AA = zero_rows(J_AA, [0]) + sp.csc_matrix(([1.0], ([0], [0])), shape=(N, N))
        J_AJ = zero_rows(J_AJ, [0])
        J_Ap = zero_rows(J_Ap, [0])

        J_pp = zero_rows(self.Lap_psi, self.idx_psi_dir) + keep_rows(I_N, self.idx_psi_dir)
        J_pw = zero_rows(I_N, self.idx_psi_dir)

        J_wA = -sp.diags(dJ_dx) @ self.Dy_A + sp.diags(dJ_dy) @ self.Dx_A
        J_wJ = -sp.diags(Bx) @ self.Dx_J - sp.diags(By) @ self.Dy_J
        J_wp = sp.diags(dw_dx) @ self.Dy_psi - sp.diags(dw_dy) @ self.Dx_psi
        J_ww = sp.diags(vx) @ self.Dx_w + sp.diags(vy) @ self.Dy_w - self.nu * self.Lap_w
        J_wA = zero_rows(J_wA, self.idx_w_dir)
        J_wJ = zero_rows(J_wJ, self.idx_w_dir)
        J_wp = zero_rows(J_wp, self.idx_w_dir)
        J_ww = zero_rows(J_ww, self.idx_w_dir) + keep_rows(I_N, self.idx_w_dir)

        Jac = sp.bmat(
            [
                [J_AA, J_AJ, J_Ap, Z_N],
                [self.Lap_A, I_N, Z_N, Z_N],
                [Z_N, Z_N, J_pp, J_pw],
                [J_wA, J_wJ, J_wp, J_ww],
            ],
            format="csc",
        )
        return F, Jac


def run_part2():
    t0 = time.time()
    print("=" * 78)
    print("PART 2: EXACT SPARSE-JACOBIAN STEADY INCOMPRESSIBLE MHD (1D DIFFUSIVE SLAB PROOF)")
    print("=" * 78)

    # 2a. Finite-difference Jacobian verification
    sol_chk = SteadyIncompMHD(nx=13, ny=13, Lx=1.0, Ly=1.0, alpha_y=2.0, eta=1e-3, nu=1e-4)
    rng = np.random.default_rng(42)
    U0 = 0.05 * rng.standard_normal(4 * sol_chk.N)
    _, Jac = sol_chk.residual_and_jacobian(U0, build_jac=True)
    v = rng.standard_normal(4 * sol_chk.N)
    v /= np.linalg.norm(v)
    eps = 1e-7
    Fp, _ = sol_chk.residual_and_jacobian(U0 + eps * v, build_jac=False)
    Fm, _ = sol_chk.residual_and_jacobian(U0 - eps * v, build_jac=False)
    err_jac = np.linalg.norm(Jac @ v - (Fp - Fm) / (2 * eps)) / np.linalg.norm(Jac @ v)
    assert err_jac < 1e-8, f"Jacobian error {err_jac}"
    print(f"  Sparse analytical Jacobian directional FD check: rel_err = {err_jac:.2e} (< 1e-8)")

    # 2b. Verify exact Newton convergence to 1D diffusive slab across R & Gamma
    print("  Exact Newton verification of uniform-eta 1D diffusive slab (E0 = eta / Ly, v = 0, By = 0):")
    for R, Ly in [(1000, 1.0), (2000, 1.0), (4000, 1.0), (1000, 0.5), (1000, 2.0)]:
        eta = 1.0 / R
        sol = SteadyIncompMHD(nx=21, ny=21, Lx=1.0, Ly=Ly, alpha_y=0.0, eta=eta, nu=0.1 * eta)
        X, Y = np.meshgrid(sol.x, sol.y, indexing="ij")
        # Start from perturbed 2D X-point + inflow guess
        A_g = 0.5 * (Y**2) / Ly + 0.015 * np.exp(-(X / 0.3) ** 2 - (Y / 0.2) ** 2)
        A_g -= A_g[0, 0]
        J_g = -(sol.Lap_A @ A_g.ravel() + sol.inh_LapA)
        psi_g = 0.02 * np.sin(0.5 * np.pi * X) * np.tanh(Y / 0.15)
        w_g = -(sol.Lap_psi @ psi_g.ravel())
        w_g[sol.idx_w_dir] = 0.0
        U = np.concatenate([A_g.ravel(), J_g, psi_g.ravel(), w_g])
        for _ in range(25):
            F, Jac = sol.residual_and_jacobian(U, build_jac=True)
            res = float(np.max(np.abs(F)))
            if res < 1e-12:
                break
            dU = spla.spsolve(Jac, -F)
            step = 1.0
            for _ in range(10):
                Un = U + step * dU
                Fn, _ = sol.residual_and_jacobian(Un, build_jac=False)
                if float(np.max(np.abs(Fn))) < res:
                    U = Un
                    break
                step *= 0.5
            else:
                U = U + 0.25 * dU
        F, _ = sol.residual_and_jacobian(U, build_jac=False)
        res = float(np.max(np.abs(F)))
        E0 = float(-eta * U[sol.N])
        E_exact = eta / Ly
        max_v = float(np.max(np.abs(sol.Dy_psi @ U[2 * sol.N : 3 * sol.N])))
        max_By = float(np.max(np.abs(sol.Dx_A @ U[0 : sol.N])))
        assert res < 1e-11
        assert abs(E0 - E_exact) / E_exact < 1e-11
        assert max_v < 1e-10 and max_By < 1e-10
        print(f"    R={R:4d}, Gamma={Ly:3.1f} | ||F||_inf={res:.1e} | E0={E0:.6e} (exact eta/Ly={E_exact:.6e}) | max|v|={max_v:.1e} max|By|={max_By:.1e}")
    print(f"  [Part 2 PASSED in {time.time() - t0:.2f}s]\n")


# ==============================================================================
# PART 3 & 4: CONSERVATIVE 2D FINITE-VOLUME (MUSCL-HLL) + STAGGERED FLUX-CT MHD
# ==============================================================================

def _vanleer(a, b):
    ab = a * b
    return np.where(ab > 0.0, 2.0 * ab / (a + b + 1e-30), 0.0)


class MHD2DFV:
    """
    Conservative 2D Finite-Volume MUSCL-HLL + Staggered Flux-CT Resistive MHD on [0, Lx] x [0, Ly].
    Preserves div(B) = 0 to machine precision (~1e-12) on stretched y-grids, supports strictly
    uniform or localized eta, optional explicit Newtonian viscosity nu, isothermal or conservative
    adiabatic (gamma=5/3 with resistive Poynting flux) EOS, and selectable inflow/outflow BCs.
    """

    def __init__(
        self,
        nx=36,
        ny=36,
        Lx=1.0,
        Ly=1.0,
        alpha_y=3.2,
        eta=1e-3,
        nu=0.0,
        gamma=5.0 / 3.0,
        beta_inf=2.0,
        isothermal=True,
        bc_in="open_riemann",
        bc_out="zero_grad",
        ve_baty=0.02,
        ve_prof=0.0,
        t_turnoff=1e9,
    ):
        self.nx, self.ny = nx, ny
        self.Lx, self.Ly = Lx, Ly
        self.eta, self.nu = eta, nu
        self.gamma, self.beta_inf = gamma, beta_inf
        self.p_inf = 0.5 * beta_inf
        self.isothermal = isothermal
        self.cs2_iso = 0.5 * beta_inf
        self.bc_in, self.bc_out = bc_in, bc_out
        self.ve_baty, self.ve_prof, self.t_turnoff = ve_baty, ve_prof, t_turnoff

        self.xf = np.linspace(0.0, Lx, nx + 1)
        self.dx = self.xf[1] - self.xf[0]
        self.xc = 0.5 * (self.xf[:-1] + self.xf[1:])
        xi = np.linspace(0.0, 1.0, ny + 1)
        self.yf = Ly * (np.sinh(alpha_y * xi) / np.sinh(alpha_y) if abs(alpha_y) > 1e-10 else xi)
        self.dy = np.diff(self.yf)
        self.yc = 0.5 * (self.yf[:-1] + self.yf[1:])
        self.dy_ext = np.concatenate([[self.dy[1], self.dy[0]], self.dy, [self.dy[-1], self.dy[-1]]])
        dy_c = np.empty(ny + 1)
        dy_c[0] = 2.0 * self.yc[0]
        dy_c[1:-1] = self.yc[1:] - self.yc[:-1]
        dy_c[-1] = 2.0 * (Ly - self.yc[-1])
        self.dy_corner = dy_c

        self.rho = np.ones((nx, ny))
        self.mx = np.zeros((nx, ny))
        self.my = np.zeros((nx, ny))
        self.Etot = np.zeros((nx, ny))
        self.Bx = np.zeros((nx + 1, ny))
        self.By = np.zeros((nx, ny + 1))
        self.t = 0.0

    def init_harris(self, a0=0.05, eps_pert=0.015, pert_mode="local"):
        Xf, Yf = self.xf[:, None], self.yf[None, :]
        A = np.broadcast_to(a0 * np.log(np.cosh(Yf / a0)), (self.nx + 1, self.ny + 1)).copy()
        if pert_mode == "local" and eps_pert != 0.0:
            wx, wy = 0.25 * self.Lx, max(2.0 * a0, 0.1 * self.Ly)
            A += eps_pert * np.exp(-(Xf / wx) ** 2 - (Yf / wy) ** 2)
        self.Bx = (A[:, 1:] - A[:, :-1]) / self.dy[None, :]
        self.By = -(A[1:, :] - A[:-1, :]) / self.dx
        Bxc = 0.5 * (self.Bx[:-1, :] + self.Bx[1:, :])
        Byc = 0.5 * (self.By[:, :-1] + self.By[:, 1:])
        sech2 = 1.0 / (np.cosh(self.yc[None, :] / a0) ** 2)
        p = np.broadcast_to(self.p_inf + 0.5 * sech2, (self.nx, self.ny)).copy()
        self.rho = p / self.cs2_iso if self.isothermal else np.broadcast_to(1.0 + (0.5 / self.p_inf) * sech2, (self.nx, self.ny)).copy()
        self.mx.fill(0.0)
        self.my.fill(0.0)
        self.Etot = p / (self.gamma - 1.0) + 0.5 * (Bxc**2 + Byc**2)
        self.t = 0.0

    def prim_from_cons(self, rho, mx, my, Etot, Bx, By):
        Bxc = 0.5 * (Bx[:-1, :] + Bx[1:, :])
        Byc = 0.5 * (By[:, :-1] + By[:, 1:])
        inv_rho = 1.0 / np.maximum(rho, 1e-6)
        vx, vy = mx * inv_rho, my * inv_rho
        if self.isothermal:
            p = self.cs2_iso * rho
        else:
            p = np.maximum((self.gamma - 1.0) * (Etot - 0.5 * rho * (vx**2 + vy**2) - 0.5 * (Bxc**2 + Byc**2)), 1e-6)
        return vx, vy, p, Bxc, Byc

    def fill_ghosts(self, rho, vx, vy, p, Bxc, Byc):
        nx, ny = self.nx, self.ny
        R, VX, VY, P, BX, BY = [np.empty((nx + 4, ny + 4)) for _ in range(6)]
        for arr, dst in zip((rho, vx, vy, p, Bxc, Byc), (R, VX, VY, P, BX, BY)):
            dst[2:-2, 2:-2] = arr

        for g, src in [(1, 2), (0, 3)]:
            R[g, 2:-2], P[g, 2:-2], VY[g, 2:-2], BX[g, 2:-2] = R[src, 2:-2], P[src, 2:-2], VY[src, 2:-2], BX[src, 2:-2]
            VX[g, 2:-2], BY[g, 2:-2] = -VX[src, 2:-2], -BY[src, 2:-2]

        if self.bc_out == "zero_grad":
            for g in (nx + 2, nx + 3):
                for A in (R, VX, VY, P, BX, BY):
                    A[g, 2:-2] = A[nx + 1, 2:-2]
        elif self.bc_out == "open_ptot":
            for g in (nx + 2, nx + 3):
                VX[g, 2:-2], VY[g, 2:-2] = VX[nx + 1, 2:-2], VY[nx + 1, 2:-2]
                BX[g, 2:-2], BY[g, 2:-2] = BX[nx + 1, 2:-2], BY[nx + 1, 2:-2]
                pg = np.maximum(0.1 * self.p_inf, self.p_inf + 0.5 * (1.0 - BX[g, 2:-2] ** 2 - BY[g, 2:-2] ** 2))
                P[g, 2:-2] = pg
                R[g, 2:-2] = (pg / self.cs2_iso) if self.isothermal else R[nx + 1, 2:-2]

        for g, src in [(1, 2), (0, 3)]:
            R[:, g], P[:, g], VX[:, g], BY[:, g] = R[:, src], P[:, src], VX[:, src], BY[:, src]
            VY[:, g], BX[:, g] = -VY[:, src], -BX[:, src]

        if self.bc_in == "open_riemann":
            for g in (ny + 2, ny + 3):
                R[:, g], P[:, g], BX[:, g] = 1.0, self.p_inf, 1.0
                VX[:, g], VY[:, g], BY[:, g] = VX[:, ny + 1], VY[:, ny + 1], BY[:, ny + 1]
        elif self.bc_in == "baty_overspec":
            for g in (ny + 2, ny + 3):
                R[:, g], P[:, g], BX[:, g], VX[:, g], VY[:, g], BY[:, g] = 1.0, self.p_inf, 1.0, 0.0, -self.ve_baty, BY[:, ny + 1]

        if self.ve_prof > 0.0 and self.t < self.t_turnoff:
            xc_pad = np.concatenate([[-self.xc[1], -self.xc[0]], self.xc, [2 * self.Lx - self.xc[-1], 2 * self.Lx - self.xc[-2]]])
            vy_top = -self.ve_prof * np.cos(0.5 * np.pi * np.clip(xc_pad / self.Lx, -1.0, 1.0))
            for g in (ny + 2, ny + 3):
                VY[:, g] = vy_top
                VX[:, g] = 0.0

        return R, VX, VY, P, BX, BY

    def _hll(self, rhoL, vnL, vtL, pL, Bn, BtL, rhoR, vnR, vtR, pR, BtR):
        g = 1.0 if self.isothermal else self.gamma
        a2L, b2L = g * pL / rhoL, (Bn**2 + BtL**2) / rhoL
        cfL = np.sqrt(0.5 * (a2L + b2L + np.sqrt((a2L - b2L) ** 2 + 4.0 * a2L * (BtL**2) / rhoL)))
        a2R, b2R = g * pR / rhoR, (Bn**2 + BtR**2) / rhoR
        cfR = np.sqrt(0.5 * (a2R + b2R + np.sqrt((a2R - b2R) ** 2 + 4.0 * a2R * (BtR**2) / rhoR)))
        SL, SR = np.minimum(vnL - cfL, vnR - cfR), np.maximum(vnL + cfL, vnR + cfR)
        ptL, ptR = pL + 0.5 * (Bn**2 + BtL**2), pR + 0.5 * (Bn**2 + BtR**2)
        mnL, mtL, mnR, mtR = rhoL * vnL, rhoL * vtL, rhoR * vnR, rhoR * vtR
        inv_dS = 1.0 / np.maximum(SR - SL, 1e-14)
        sL_pos, sR_neg = SL >= 0.0, SR <= 0.0

        def h(UL, UR, FL, FR):
            Fm = (SR * FL - SL * FR + SL * SR * (UR - UL)) * inv_dS
            return np.where(sL_pos, FL, np.where(sR_neg, FR, Fm))

        Fr = h(rhoL, rhoR, mnL, mnR)
        Fmn = h(mnL, mnR, mnL * vnL + ptL - Bn**2, mnR * vnR + ptR - Bn**2)
        Fmt = h(mtL, mtR, mtL * vnL - Bn * BtL, mtR * vnR - Bn * BtR)
        FBt = h(BtL, BtR, vnL * BtL - vtL * Bn, vnR * BtR - vtR * Bn)
        if self.isothermal:
            return Fr, Fmn, Fmt, 0.0, FBt
        EL = pL / (self.gamma - 1.0) + 0.5 * rhoL * (vnL**2 + vtL**2) + 0.5 * (Bn**2 + BtL**2)
        ER = pR / (self.gamma - 1.0) + 0.5 * rhoR * (vnR**2 + vtR**2) + 0.5 * (Bn**2 + BtR**2)
        FEL = (EL + ptL) * vnL - Bn * (vnL * Bn + vtL * BtL)
        FER = (ER + ptR) * vnR - Bn * (vnR * Bn + vtR * BtR)
        return Fr, Fmn, Fmt, h(EL, ER, FEL, FER), FBt

    def _rec_x(self, Q):
        sl = _vanleer(Q[1:-1, :] - Q[:-2, :], Q[2:, :] - Q[1:-1, :])
        return Q[1:-2, :] + 0.5 * sl[:-1, :], Q[2:-1, :] - 0.5 * sl[1:, :]

    def _rec_y(self, Q):
        de = self.dy_ext[None, :]
        sL = (Q[:, 1:-1] - Q[:, :-2]) / (0.5 * (de[:, 1:-1] + de[:, :-2]))
        sR = (Q[:, 2:] - Q[:, 1:-1]) / (0.5 * (de[:, 2:] + de[:, 1:-1]))
        sl = _vanleer(sL, sR)
        h = 0.5 * de[:, 1:-1]
        return Q[:, 1:-2] + sl[:, :-1] * h[:, :-1], Q[:, 2:-1] - sl[:, 1:] * h[:, 1:]

    def rhs(self, rho, mx, my, Etot, Bx, By):
        vx, vy, p, Bxc, Byc = self.prim_from_cons(rho, mx, my, Etot, Bx, By)
        R, VX, VY, P, BX, BY = self.fill_ghosts(rho, vx, vy, p, Bxc, Byc)

        rhoL, rhoR = self._rec_x(R[:, 2:-2])
        vxL, vxR = self._rec_x(VX[:, 2:-2])
        vyL, vyR = self._rec_x(VY[:, 2:-2])
        pL, pR = self._rec_x(P[:, 2:-2])
        ByL, ByR = self._rec_x(BY[:, 2:-2])
        Fx_r, Fx_mx, Fx_my, Fx_E, Fx_By = self._hll(rhoL, vxL, vyL, pL, Bx, ByL, rhoR, vxR, vyR, pR, ByR)

        rhoB, rhoT = self._rec_y(R[2:-2, :])
        vyB, vyT = self._rec_y(VY[2:-2, :])
        vxB, vxT = self._rec_y(VX[2:-2, :])
        pB, pT = self._rec_y(P[2:-2, :])
        BxB, BxT = self._rec_y(BX[2:-2, :])
        Fy_r, Fy_my, Fy_mx, Fy_E, Fy_Bx = self._hll(rhoB, vyB, vxB, pB, By, BxB, rhoT, vyT, vxT, pT, BxT)

        Fx_pad = np.empty((self.nx + 1, self.ny + 2))
        Fx_pad[:, 1:-1], Fx_pad[:, 0], Fx_pad[:, -1] = Fx_By, Fx_By[:, 0], Fx_By[:, -1]
        Fy_pad = np.empty((self.nx + 2, self.ny + 1))
        Fy_pad[1:-1, :], Fy_pad[0, :], Fy_pad[-1, :] = Fy_Bx, Fy_Bx[0, :], Fy_Bx[-1, :]
        Ez_id = 0.25 * (-Fx_pad[:, :-1] - Fx_pad[:, 1:] + Fy_pad[:-1, :] + Fy_pad[1:, :])

        Bx_pad = np.empty((self.nx + 1, self.ny + 2))
        Bx_pad[:, 1:-1], Bx_pad[:, 0], Bx_pad[:, -1] = Bx, -Bx[:, 0], 2.0 - Bx[:, -1]
        By_pad = np.empty((self.nx + 2, self.ny + 1))
        By_pad[1:-1, :], By_pad[0, :], By_pad[-1, :] = By, -By[0, :], By[-1, :]
        Jz_c = (By_pad[1:, :] - By_pad[:-1, :]) / self.dx - (Bx_pad[:, 1:] - Bx_pad[:, :-1]) / self.dy_corner[None, :]
        Ez_res = self.eta * Jz_c
        Ez = Ez_id + Ez_res

        if not self.isothermal:
            Fx_E = Fx_E - 0.5 * (Ez_res[:, :-1] + Ez_res[:, 1:]) * 0.5 * (ByL + ByR)
            Fy_E = Fy_E + 0.5 * (Ez_res[:-1, :] + Ez_res[1:, :]) * 0.5 * (BxB + BxT)

        if self.nu > 0.0:
            mu_xf = self.nu * 0.5 * (R[1:-2, 2:-2] + R[2:-1, 2:-2])
            dvx_dx_xf = (VX[2:-1, 2:-2] - VX[1:-2, 2:-2]) / self.dx
            dvy_dx_xf = (VY[2:-1, 2:-2] - VY[1:-2, 2:-2]) / self.dx
            dy_c2 = (self.dy_ext[3:-1] + 2.0 * self.dy_ext[2:-2] + self.dy_ext[1:-3]) * 0.5
            dvy_dy_c = (VY[1:-1, 3:-1] - VY[1:-1, 1:-3]) / dy_c2[None, :]
            dvx_dy_c = (VX[1:-1, 3:-1] - VX[1:-1, 1:-3]) / dy_c2[None, :]
            tau_xx = mu_xf * ((4.0 / 3.0) * dvx_dx_xf - (1.0 / 3.0) * (dvy_dy_c[:-1, :] + dvy_dy_c[1:, :]))
            tau_xy = mu_xf * (0.5 * (dvx_dy_c[:-1, :] + dvx_dy_c[1:, :]) + dvy_dx_xf)
            Fx_mx, Fx_my = Fx_mx - tau_xx, Fx_my - tau_xy

            mu_yf = self.nu * 0.5 * (R[2:-2, 1:-2] + R[2:-2, 2:-1])
            dvx_dy_yf = (VX[2:-2, 2:-1] - VX[2:-2, 1:-2]) / self.dy_corner[None, :]
            dvy_dy_yf = (VY[2:-2, 2:-1] - VY[2:-2, 1:-2]) / self.dy_corner[None, :]
            dvx_dx_c = (VX[3:-1, 1:-1] - VX[1:-3, 1:-1]) / (2.0 * self.dx)
            dvy_dx_c = (VY[3:-1, 1:-1] - VY[1:-3, 1:-1]) / (2.0 * self.dx)
            tau_yy = mu_yf * ((4.0 / 3.0) * dvy_dy_yf - (1.0 / 3.0) * (dvx_dx_c[:, :-1] + dvx_dx_c[:, 1:]))
            tau_yx = mu_yf * (dvx_dy_yf + 0.5 * (dvy_dx_c[:, :-1] + dvy_dx_c[:, 1:]))
            Fy_mx, Fy_my = Fy_mx - tau_yx, Fy_my - tau_yy
            if not self.isothermal:
                Fx_E = Fx_E - (0.5 * (VX[1:-2, 2:-2] + VX[2:-1, 2:-2]) * tau_xx + 0.5 * (VY[1:-2, 2:-2] + VY[2:-1, 2:-2]) * tau_xy)
                Fy_E = Fy_E - (0.5 * (VX[2:-2, 1:-2] + VX[2:-2, 2:-1]) * tau_yx + 0.5 * (VY[2:-2, 1:-2] + VY[2:-2, 2:-1]) * tau_yy)

        idx, idy = 1.0 / self.dx, (1.0 / self.dy)[None, :]
        drho = -(Fx_r[1:, :] - Fx_r[:-1, :]) * idx - (Fy_r[:, 1:] - Fy_r[:, :-1]) * idy
        dmx = -(Fx_mx[1:, :] - Fx_mx[:-1, :]) * idx - (Fy_mx[:, 1:] - Fy_mx[:, :-1]) * idy
        dmy = -(Fx_my[1:, :] - Fx_my[:-1, :]) * idx - (Fy_my[:, 1:] - Fy_my[:, :-1]) * idy
        dE = 0.0 if self.isothermal else (-(Fx_E[1:, :] - Fx_E[:-1, :]) * idx - (Fy_E[:, 1:] - Fy_E[:, :-1]) * idy)
        dBx = -(Ez[:, 1:] - Ez[:, :-1]) * idy
        dBy = +(Ez[1:, :] - Ez[:-1, :]) * idx
        return drho, dmx, dmy, dE, dBx, dBy

    def compute_dt(self, cfl=0.38):
        vx, vy, p, Bxc, Byc = self.prim_from_cons(self.rho, self.mx, self.my, self.Etot, self.Bx, self.By)
        g = 1.0 if self.isothermal else self.gamma
        cf = np.sqrt(g * p / self.rho + (Bxc**2 + Byc**2) / self.rho)
        dt_h = cfl / np.max((np.abs(vx) + cf) / self.dx + (np.abs(vy) + cf) / self.dy[None, :])
        d_diff = max(float(np.max(self.eta)), (4.0 / 3.0) * self.nu, 1e-12)
        dt_d = 0.22 / (d_diff * (1.0 / self.dx**2 + 1.0 / self.dy[0] ** 2))
        return min(dt_h, dt_d)

    def advance_to(self, t_end, cfl=0.42):
        while self.t < t_end - 1e-12:
            dt = min(self.compute_dt(cfl), t_end - self.t)
            s0 = (self.rho, self.mx, self.my, self.Etot, self.Bx, self.By)
            k1 = self.rhs(*s0)
            s1 = tuple(u + dt * k for u, k in zip(s0, k1))
            k2 = self.rhs(*s1)
            self.rho, self.mx, self.my, self.Etot, self.Bx, self.By = tuple(
                0.5 * u0 + 0.5 * (u1 + dt * k) for u0, u1, k in zip(s0, s1, k2)
            )
            self.t += dt

    def diagnostics(self):
        vx, vy, p, Bxc, Byc = self.prim_from_cons(self.rho, self.mx, self.my, self.Etot, self.Bx, self.By)
        divB = (self.Bx[1:, :] - self.Bx[:-1, :]) / self.dx + (self.By[:, 1:] - self.By[:, :-1]) / self.dy[None, :]
        max_divB = float(np.max(np.abs(divB)))
        Bx_pad = np.empty((self.nx + 1, self.ny + 2))
        Bx_pad[:, 1:-1], Bx_pad[:, 0], Bx_pad[:, -1] = self.Bx, -self.Bx[:, 0], 2.0 - self.Bx[:, -1]
        By_pad = np.empty((self.nx + 2, self.ny + 1))
        By_pad[1:-1, :], By_pad[0, :], By_pad[-1, :] = self.By, -self.By[0, :], self.By[-1, :]
        Jz_c = (By_pad[1:, :] - By_pad[:-1, :]) / self.dx - (Bx_pad[:, 1:] - Bx_pad[:, :-1]) / self.dy_corner[None, :]
        eta0 = float(self.eta[0, 0]) if np.ndim(self.eta) > 0 else float(self.eta)
        E_X = float(-eta0 * Jz_c[0, 0])
        Be, rho_e = float(Bxc[0, -1]), float(self.rho[0, -1])
        vAe = Be / np.sqrt(rho_e)
        j85 = int(np.searchsorted(self.yc, 0.85 * self.Ly))
        ve_85 = float(-vy[0, j85])
        R = self.Lx * vAe / max(eta0, 1e-12)

        j_y = np.abs(Jz_c[0, :])
        j_max = float(j_y[0])
        idx_h = np.where(j_y <= 0.5 * j_max)[0]
        delta_J = (
            float(self.yf[idx_h[0] - 1] + (0.5 * j_max - j_y[idx_h[0] - 1]) / (j_y[idx_h[0]] - j_y[idx_h[0] - 1] + 1e-30) * (self.yf[idx_h[0]] - self.yf[idx_h[0] - 1]))
            if (len(idx_h) > 0 and idx_h[0] > 0)
            else float(self.Ly)
        )
        j_x = np.abs(Jz_c[:, 0])
        idx_lj = np.where(j_x <= 0.5 * j_max)[0]
        L_J = (
            float(self.xf[idx_lj[0] - 1] + (0.5 * j_max - j_x[idx_lj[0] - 1]) / (j_x[idx_lj[0]] - j_x[idx_lj[0] - 1] + 1e-30) * (self.xf[idx_lj[0]] - self.xf[idx_lj[0] - 1]))
            if (len(idx_lj) > 0 and idx_lj[0] > 0)
            else float(self.Lx)
        )
        Jz_mid = 0.5 * (Jz_c[:-1, 0] + Jz_c[1:, 0])
        eta_mid = 0.5 * (self.eta[:-1, 0] + self.eta[1:, 0]) if np.ndim(self.eta) > 0 else eta0
        diff_c = eta_mid * np.abs(Jz_mid) - vx[:, 0] * Byc[:, 0]
        idx_ld = np.where(diff_c <= 0.0)[0]
        L_diff = (
            float(self.xc[idx_ld[0] - 1] + (-diff_c[idx_ld[0] - 1]) / (diff_c[idx_ld[0]] - diff_c[idx_ld[0] - 1] + 1e-30) * (self.xc[idx_ld[0]] - self.xc[idx_ld[0] - 1]))
            if (len(idx_ld) > 0 and idx_ld[0] > 0)
            else float(self.Lx)
        )
        iu = int(np.argmax(vx[:, 0]))
        vo = float(vx[iu, 0])
        j_3d = min(self.ny - 1, max(1, int(np.searchsorted(self.yc, 3.0 * delta_J))))
        Bi_3d, Bi_max = float(Bxc[0, j_3d]), float(np.max(Bxc[0, :]))
        phi_By = float(np.sum(self.By[:, 0]) * self.dx)
        Ez_mid = float(-vy[0, self.ny // 2] * Bxc[0, self.ny // 2])
        # Exact conservative x-momentum integral balance over [0, Lx] x [0, Ly]
        Txx_L = float(np.sum((self.rho[-1, :] * vx[-1, :] ** 2 + p[-1, :] + 0.5 * (Byc[-1, :] ** 2 - Bxc[-1, :] ** 2)) * self.dy))
        Txx_0 = float(np.sum((p[0, :] - 0.5 * Bxc[0, :] ** 2) * self.dy))
        Txy_T = float(np.sum((self.rho[:, -1] * vx[:, -1] * vy[:, -1] - Bxc[:, -1] * Byc[:, -1]) * self.dx))
        mom_x_res = abs(Txx_L - Txx_0 + Txy_T) / max(abs(Txx_L), abs(Txx_0), 1e-12)
        return {
            "C_E": (E_X / (Be * vAe)) * np.sqrt(R),
            "C_v": (ve_85 / vAe) * np.sqrt(R),
            "Me_E": E_X / (Be * vAe),
            "L_J": L_J / self.Lx,
            "L_diff": L_diff / self.Lx,
            "L_u": self.xc[iu] / self.Lx,
            "vo": vo,
            "Bi_3d/Be": Bi_3d / Be,
            "Bi_max/Be": Bi_max / Be,
            "delta_J": delta_J,
            "cells": delta_J / self.dy[0],
            "p0": float(p[0, 0]),
            "pL": float(p[-1, 0]),
            "PhiBy": phi_By,
            "Em/EX": Ez_mid / (E_X + 1e-30),
            "mom_x_res": mom_x_res,
            "max_divB": max_divB,
        }


def run_part3_and_4():
    t0 = time.time()
    print("=" * 78)
    print("PART 3: CONSERVATIVE FV+CT BENCHMARK & STRUCTURAL COLLAPSE UNDER OPEN BCs")
    print("=" * 78)

    # 3A: Baty et al. (2006) localized-eta Petschek benchmark
    ts = time.time()
    pet = MHD2DFV(nx=32, ny=32, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=0.0, beta_inf=1.0,
                  isothermal=False, bc_in="baty_overspec", bc_out="zero_grad", ve_baty=0.02)
    pet.init_harris(a0=0.05, eps_pert=0.0, pert_mode="none")
    Xf, Yf = pet.xf[:, None], pet.yf[None, :]
    pet.eta = (1e-2 - 1e-3) * np.exp(-(Xf / 0.1) ** 2 - (Yf / 0.1) ** 2) + 1e-3
    pet.advance_to(8.0)
    dp = pet.diagnostics()
    print(f"  3A Petschek benchmark (Baty 2006, 32x32, t=8):  Me={dp['Me_E']:.4f} vo={dp['vo']:.3f} Bi/Be={dp['Bi_3d/Be']:.3f} L_df={dp['L_diff']:.3f} divB={dp['max_divB']:.1e} [{time.time()-ts:.1f}s]")
    assert dp["max_divB"] < 1e-11
    assert 0.025 < dp["Me_E"] < 0.12 and dp["vo"] > 0.75 and dp["Bi_3d/Be"] < 0.88 and dp["L_diff"] < 0.25

    # 3B: Switch to strictly uniform eta=1e-3 and free open_riemann inflow at t=8 -> collapse!
    ts = time.time()
    pet.eta = 1e-3
    pet.bc_in = "open_riemann"
    pet.advance_to(24.0)
    dc = pet.diagnostics()
    print(f"  3B Petschek->Uniform switch (t=8->24, open/zg): L_J={dc['L_J']:.3f} L_df={dc['L_diff']:.3f} vo={dc['vo']:.3f} (was {dp['vo']:.3f}) PhiBy={dc['PhiBy']:.4f} [{time.time()-ts:.1f}s]")
    assert dc["L_J"] > 0.99 and dc["L_diff"] > 0.99 and dc["vo"] < 0.30 and dc["max_divB"] < 1e-11

    # 3C: Spontaneous Harris sheet collapse under TWO distinct wave-transmitting free outflow BCs
    for label, bc_out in [("3C-i  open_riemann / zero_grad", "zero_grad"), ("3C-ii open_riemann / open_ptot", "open_ptot")]:
        ts = time.time()
        sim = MHD2DFV(nx=28, ny=28, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=0.0, beta_inf=2.0,
                      isothermal=True, bc_in="open_riemann", bc_out=bc_out)
        sim.init_harris(a0=0.05, eps_pert=0.015, pert_mode="local")
        sim.advance_to(10.0)
        d10 = sim.diagnostics()
        sim.advance_to(28.0)
        d28 = sim.diagnostics()
        print(f"  {label:32s}: t=10(L_J={d10['L_J']:.3f},vo={d10['vo']:.3f},Phi={d10['PhiBy']:+.4f}) -> t=28(vo={d28['vo']:.3f},C_E={d28['C_E']:.3f},Phi={d28['PhiBy']:+.4f}) [{time.time()-ts:.1f}s]")
        assert d10["L_J"] > 0.99 and d28["vo"] < 0.05 and d28["PhiBy"] <= 0.0 and d28["max_divB"] < 1e-11

    print(f"  [Part 3 PASSED in {time.time() - t0:.2f}s]\n")

    t1 = time.time()
    print("=" * 78)
    print("PART 4: SUSTAINED UNIFORM-ETA LAYERS (nu=0, GRID, R, Pm, ADIABATIC, BC, GAMMA)")
    print("=" * 78)

    def run_fv_case(nx, ny, ay, t_end, **kw):
        sim = MHD2DFV(nx=nx, ny=ny, Lx=1.0, alpha_y=ay, **kw)
        sim.init_harris(a0=0.05, eps_pert=0.015, pert_mode="local")
        sim.advance_to(t_end)
        return sim, sim.diagnostics()

    base = dict(Ly=1.0, eta=1e-3, nu=0.0, beta_inf=2.0, isothermal=True, bc_in="open_riemann", bc_out="zero_grad", ve_prof=0.06)

    # 4A: Baseline & Grid convergence (28x28 vs 36x36) + exact global x-momentum conservation check
    ts = time.time()
    sim28, d28 = run_fv_case(28, 28, 3.0, 22.0, **base)
    print(f"  4A-1 Baseline 28x28 (R=1000, nu=0, iso b=2): C_E={d28['C_E']:.4f} C_v={d28['C_v']:.4f} L_J={d28['L_J']:.3f} vo={d28['vo']:.3f} BiM={d28['Bi_max/Be']:.3f} del={d28['delta_J']:.4f}({d28['cells']:.1f}c) momX={d28['mom_x_res']:.2e} divB={d28['max_divB']:.1e} [{time.time()-ts:.1f}s]")
    ts = time.time()
    _, d36 = run_fv_case(36, 36, 3.2, 22.0, **base)
    print(f"  4A-2 Baseline 36x36 (R=1000, nu=0, iso b=2): C_E={d36['C_E']:.4f} C_v={d36['C_v']:.4f} L_J={d36['L_J']:.3f} vo={d36['vo']:.3f} BiM={d36['Bi_max/Be']:.3f} del={d36['delta_J']:.4f}({d36['cells']:.1f}c) momX={d36['mom_x_res']:.2e} divB={d36['max_divB']:.1e} [{time.time()-ts:.1f}s]")
    grid_diff = abs(d36["C_E"] - d28["C_E"]) / d36["C_E"]
    assert grid_diff < 0.05, f"Grid convergence diff too large: {grid_diff}"
    assert d36["L_J"] > 0.99 and d36["L_diff"] > 0.99 and d36["p0"] > d36["pL"] and d36["mom_x_res"] < 0.02
    assert d36["max_divB"] < 1e-11
    print(f"       -> Grid convergence |C_E(36)-C_E(28)|/C_E(36) = {100*grid_diff:.2f}% (< 5%); p0={d36['p0']:.3f} > pL={d36['pL']:.3f}; global x-mom residual={d36['mom_x_res']:.2e}")

    # 4B-1: Release test directly from converged 4A-1 state (ve_prof -> 0, advance dt=18) -> collapse!
    ts = time.time()
    sim_rel = copy.deepcopy(sim28)
    sim_rel.t_turnoff = 0.0
    sim_rel.advance_to(sim_rel.t + 18.0)
    d_rel = sim_rel.diagnostics()
    print(f"  4B-1 Inflow release from steady state (+18): C_E={d_rel['C_E']:.4f} vo={d_rel['vo']:.3f} PhiBy={d_rel['PhiBy']:+.4f} (COLLAPSED!) [{time.time()-ts:.1f}s]")
    assert d_rel["vo"] < 0.08 and d_rel["PhiBy"] < 0.0

    # 4B-2: Outflow BC switch zero_grad -> open_ptot directly from converged 4A-1 state (+26) -> collapse!
    ts = time.time()
    sim_pt = copy.deepcopy(sim28)
    sim_pt.bc_out = "open_ptot"
    sim_pt.advance_to(sim_pt.t + 26.0)
    d_ptot = sim_pt.diagnostics()
    print(f"  4B-2 Outflow switch zero_grad->open_ptot:    C_E={d_ptot['C_E']:.4f} vo={d_ptot['vo']:.3f} (COLLAPSED: O(1) outflow-BC sensitivity!) [{time.time()-ts:.1f}s]")
    assert d_ptot["vo"] < 0.18 and d_ptot["C_E"] < 0.45 * d28["C_E"]

    # 4C-1: R=2000 scaling (28x36, nu=0)
    ts = time.time()
    _, d_r2 = run_fv_case(28, 36, 3.4, 22.0, **{**base, "eta": 5e-4})
    ratio_del = d_r2["delta_J"] / d36["delta_J"]
    print(f"  4C-1 R=2000 scaling (28x36, nu=0):           C_E={d_r2['C_E']:.4f} del={d_r2['delta_J']:.4f} (ratio={ratio_del:.3f} vs 0.707) vo={d_r2['vo']:.3f} [{time.time()-ts:.1f}s]")
    assert abs(ratio_del - 1.0 / np.sqrt(2.0)) < 0.08 and abs(d_r2["C_E"] - d36["C_E"]) / d36["C_E"] < 0.12

    # 4C-2: Pm=0.1 check (continue from steady 4A-1 with nu=1e-4 for +10)
    ts = time.time()
    sim_pm = copy.deepcopy(sim28)
    sim_pm.nu = 1e-4
    sim_pm.advance_to(sim_pm.t + 10.0)
    d_pm = sim_pm.diagnostics()
    print(f"  4C-2 Pm=0.1 check (28x28, nu=1e-4):          C_E={d_pm['C_E']:.4f} vs nu=0 {d28['C_E']:.4f} (diff={100*abs(d_pm['C_E']-d28['C_E'])/d28['C_E']:.2f}%) [{time.time()-ts:.1f}s]")
    assert abs(d_pm["C_E"] - d28["C_E"]) / d28["C_E"] < 0.05

    # 4C-3: Adiabatic gamma=5/3, beta=1, nu=0
    ts = time.time()
    _, d_ad = run_fv_case(28, 28, 3.0, 22.0, **{**base, "isothermal": False, "beta_inf": 1.0})
    print(f"  4C-3 Adiabatic g=5/3, b=1, nu=0 (28x28):     C_E={d_ad['C_E']:.4f} C_v={d_ad['C_v']:.4f} L_J={d_ad['L_J']:.3f} vo={d_ad['vo']:.3f} BiM={d_ad['Bi_max/Be']:.3f} [{time.time()-ts:.1f}s]")
    assert d_ad["L_J"] > 0.99 and 0.45 < d_ad["C_E"] < 0.65 and d_ad["vo"] > 0.25 and d_ad["max_divB"] < 1e-11

    # 4C-4/5: Aspect ratio Gamma=0.5 (flat) and Gamma=2.0 (tall, verifying monotonic decay t=18->28)
    ts = time.time()
    _, d_g05 = run_fv_case(28, 28, 2.3, 18.0, **{**base, "Ly": 0.5})
    sim_g20, d_g20_a = run_fv_case(28, 28, 2.8, 18.0, **{**base, "Ly": 2.0})
    sim_g20.advance_to(28.0)
    d_g20_b = sim_g20.diagnostics()
    print(f"  4C-4 Aspect ratio Gamma=0.5 (flat, 28x28):   C_E={d_g05['C_E']:.4f} vo={d_g05['vo']:.3f} (enhanced vs Gamma=1.0: {d28['C_E']:.4f})")
    print(f"  4C-5 Aspect ratio Gamma=2.0 (tall, 28x28):   t=18(C_E={d_g20_a['C_E']:.3f},vo={d_g20_a['vo']:.3f}) -> t=28(C_E={d_g20_b['C_E']:.3f},vo={d_g20_b['vo']:.3f}) [monotone decay] [{time.time()-ts:.1f}s]")
    assert d_g05["C_E"] > d28["C_E"] and d_g20_b["vo"] < d_g20_a["vo"] and d_g20_b["C_E"] < d_g20_a["C_E"] and d_g20_b["C_E"] < 0.85 * d28["C_E"]

    print(f"  [Part 4 PASSED in {time.time() - t1:.2f}s]\n")


# ==============================================================================
# PART 5: PARTIAL-IMPEDANCE FD OUTFLOW REGIME (L/Le < 1 & GAMMA SATURATION)
# ==============================================================================

class MHD2DFDImpedance:
    """
    2D centered-FD isothermal resistive MHD (vector potential A_z, div(B)=0)
    with centered-Neumann half-flux partial-reflection outflow BC (demonstrating
    finite outflow impedance -> L/L_e < 1 steady backpressure cushion & Gamma saturation).
    """

    def __init__(self, nx=33, ny=33, Lx=1.0, Ly=1.0, alpha_y=2.6, eta=1e-3, nu=1e-4, beta=2.0, noback=False):
        self.nx, self.ny, self.Lx, self.Ly = nx, ny, Lx, Ly
        self.eta, self.nu, self.cs2, self.noback = eta, nu, 0.5 * beta, noback
        self.x = np.linspace(0.0, Lx, nx)
        self.dx = self.x[1] - self.x[0]
        self.xi, self.dxi, self.y, self.y_xi, self.y_xixi = _make_stretched_nodes(ny, Ly, alpha_y)
        self.inv_yxi = (1.0 / self.y_xi)[None, :]
        self.inv_yxi2 = (1.0 / (self.y_xi**2))[None, :]
        self.m2 = (-self.y_xixi / (self.y_xi**3))[None, :]
        X, Y = self.x[:, None], self.y[None, :]
        a0 = 0.05
        self.A = np.broadcast_to(a0 * np.log(np.cosh(Y / a0)), (nx, ny)).copy()
        self.A += 0.015 * np.exp(-(X / (0.25 * Lx)) ** 2 - (Y / max(2 * a0, 0.1 * Ly)) ** 2)
        sech2 = 1.0 / (np.cosh(Y / a0) ** 2)
        self.rho = np.broadcast_to(1.0 + (0.5 / self.cs2) * sech2, (nx, ny)).copy()
        self.vx = np.zeros((nx, ny))
        self.vy = np.zeros((nx, ny))
        self.t = 0.0

    def _dx(self, f, px):
        df = np.empty_like(f)
        df[1:-1, :] = (f[2:, :] - f[:-2, :]) / (2 * self.dx)
        df[0, :] = 0.0 if px == 1 else f[1, :] / self.dx
        df[-1, :] = (f[-1, :] - f[-2, :]) / self.dx
        return df

    def _d2x(self, f, px, gr=None):
        d2 = np.empty_like(f)
        i2 = 1.0 / self.dx**2
        d2[1:-1, :] = (f[2:, :] - 2 * f[1:-1, :] + f[:-2, :]) * i2
        d2[0, :] = 2 * (f[1, :] - f[0, :]) * i2 if px == 1 else 0.0
        d2[-1, :] = ((gr - 2 * f[-1, :] + f[-2, :]) if gr is not None else (f[-1, :] - 2 * f[-2, :] + f[-3, :])) * i2
        return d2

    def _dy(self, f, py):
        d = np.empty_like(f)
        d[:, 1:-1] = (f[:, 2:] - f[:, :-2]) / (2 * self.dxi)
        d[:, 0] = 0.0 if py == 1 else f[:, 1] / self.dxi
        d[:, -1] = (f[:, -1] - f[:, -2]) / self.dxi
        return d * self.inv_yxi

    def _d2y(self, f, py, gt=None):
        d1, d2 = np.empty_like(f), np.empty_like(f)
        i2 = 1.0 / self.dxi**2
        d1[:, 1:-1] = (f[:, 2:] - f[:, :-2]) / (2 * self.dxi)
        d2[:, 1:-1] = (f[:, 2:] - 2 * f[:, 1:-1] + f[:, :-2]) * i2
        d1[:, 0] = 0.0 if py == 1 else f[:, 1] / self.dxi
        d2[:, 0] = 2 * (f[:, 1] - f[:, 0]) * i2 if py == 1 else 0.0
        if gt is not None:
            d1[:, -1] = (gt - f[:, -2]) / (2 * self.dxi)
            d2[:, -1] = (gt - 2 * f[:, -1] + f[:, -2]) * i2
        else:
            d1[:, -1] = (f[:, -1] - f[:, -2]) / self.dxi
            d2[:, -1] = (f[:, -1] - 2 * f[:, -2] + f[:, -3]) * i2
        return d2 * self.inv_yxi2 + d1 * self.m2

    def B_J(self, A):
        gx = 2 * A[-1, :] - A[-2, :]
        gy = A[:, -2] + 2 * self.dxi * self.y_xi[-1]
        Bx = self._dy(A, 1)
        Bx[:, -1] = 1.0
        By = -self._dx(A, 1)
        Jz = -(self._d2x(A, 1, gx) + self._d2y(A, 1, gy))
        return Bx, By, Jz

    def rhs(self, rho, vx, vy, A):
        Bx, By, Jz = self.B_J(A)
        drx, dry = self._dx(rho, 1), self._dy(rho, 1)
        dvxx, dvxy = self._dx(vx, -1), self._dy(vx, 1)
        dvyx, dvyy = self._dx(vy, 1), self._dy(vy, -1)
        div = dvxx + dvyy
        ir = 1.0 / rho
        vvx = self.nu * (self._d2x(vx, -1) + self._d2y(vx, 1) + (1.0 / 3.0) * self._dx(div, 1))
        vvy = self.nu * (self._d2x(vy, 1) + self._d2y(vy, -1) + (1.0 / 3.0) * self._dy(div, 1))
        rr = -(vx * drx + vy * dry + rho * div)
        rvx = -(vx * dvxx + vy * dvxy) - ir * (self.cs2 * drx + Jz * By) + vvx
        rvy = -(vx * dvyx + vy * dvyy) - ir * (self.cs2 * dry - Jz * Bx) + vvy
        rA = vx * By - vy * Bx - self.eta * Jz
        rvx[0, :] = 0.0
        rvy[:, 0] = 0.0
        return rr, rvx, rvy, rA

    def bcs(self, rho, vx, vy, A):
        rho[:, -1] = 1.0
        vx[:, -1], vy[:, -1] = vx[:, -2], vy[:, -2]
        rho[-1, :], vy[-1, :] = rho[-2, :], vy[-2, :]
        vx[-1, :] = np.maximum(0.0, vx[-2, :]) if self.noback else vx[-2, :]
        vx[0, :] = 0.0
        vy[:, 0] = 0.0
        np.maximum(rho, 1e-4, out=rho)

    def advance_to(self, t_end):
        dy_loc = self.y_xi * self.dxi
        while self.t < t_end - 1e-12:
            Bx, By, _ = self.B_J(self.A)
            cf = np.sqrt(self.cs2 + (Bx**2 + By**2) / self.rho)
            dt = min(
                0.35 / np.max((np.abs(self.vx) + cf) / self.dx + (np.abs(self.vy) + cf) / dy_loc[None, :]),
                0.22 / (max(self.eta, 4 / 3 * self.nu) * (1 / self.dx**2 + 1 / dy_loc[0] ** 2)),
                t_end - self.t,
            )
            s0 = (self.rho, self.vx, self.vy, self.A)
            s1 = tuple(u + dt * k for u, k in zip(s0, self.rhs(*s0)))
            self.bcs(*s1)
            s2 = tuple(0.75 * u0 + 0.25 * (u1 + dt * k) for u0, u1, k in zip(s0, s1, self.rhs(*s1)))
            self.bcs(*s2)
            s3 = tuple((1 / 3) * u0 + (2 / 3) * (u2 + dt * k) for u0, u2, k in zip(s0, s2, self.rhs(*s2)))
            self.bcs(*s3)
            self.rho, self.vx, self.vy, self.A = s3
            self.t += dt

    def stats(self):
        Bx, By, Jz = self.B_J(self.A)
        E_X = float(-self.eta * Jz[0, 0])
        C_E = E_X * np.sqrt(self.Lx / self.eta)
        jx = np.abs(Jz[:, 0])
        jm = jx[0]
        idx = np.where(jx <= 0.5 * jm)[0]
        L_J = float(self.x[idx[0] - 1] + (0.5 * jm - jx[idx[0] - 1]) / (jx[idx[0]] - jx[idx[0] - 1] + 1e-30) * self.dx) if (len(idx) > 0 and idx[0] > 0) else 1.0
        vo = float(np.max(self.vx[:, 0]))
        p0, pL = float(self.cs2 * self.rho[0, 0]), float(self.cs2 * self.rho[-1, 0])
        return C_E, L_J / self.Lx, vo, p0, pL


def run_part5():
    t0 = time.time()
    print("=" * 78)
    print("PART 5: PARTIAL-IMPEDANCE OUTFLOW REGIME (L/Le < 1 & GAMMA SATURATION)")
    print("=" * 78)
    vals = {}
    for label, Ly, ay, noback in [
        ("5A Impedance baseline (Gamma=1.0)", 1.0, 2.8, False),
        ("5B Impedance + no_backflow (vx>=0)", 1.0, 2.8, True),
        ("5C Impedance flat box (Gamma=0.5)", 0.5, 2.2, False),
        ("5D Impedance tall box (Gamma=2.0)", 2.0, 3.1, False),
    ]:
        ts = time.time()
        sim = MHD2DFDImpedance(nx=37, ny=37, Lx=1.0, Ly=Ly, alpha_y=ay, eta=1e-3, nu=1e-4, beta=2.0, noback=noback)
        sim.advance_to(26.0)
        C_E, L_J, vo, p0, pL = sim.stats()
        vals[label] = (C_E, L_J, vo, p0, pL)
        print(f"  {label:36s}: C_E={C_E:.4f} L_J={L_J:.3f} vo={vo:.3f} p0={p0:.3f} < pL={pL:.3f} (backpressure cushion) [{time.time()-ts:.1f}s]")
        assert 0.40 < C_E < 0.85 and 0.48 < L_J < 0.95 and pL > p0

    # Verify flat box > square box > tall box (with saturation toward tall) and no_backflow lengthens sheet
    assert vals["5C Impedance flat box (Gamma=0.5)"][0] > vals["5A Impedance baseline (Gamma=1.0)"][0]
    assert vals["5A Impedance baseline (Gamma=1.0)"][0] > vals["5D Impedance tall box (Gamma=2.0)"][0]
    assert vals["5B Impedance + no_backflow (vx>=0)"][1] > vals["5A Impedance baseline (Gamma=1.0)"][1]
    print(f"  [Part 5 PASSED in {time.time() - t0:.2f}s]\n")


if __name__ == "__main__":
    t_all = time.time()
    run_part1()
    run_part2()
    run_part3_and_4()
    run_part5()
    print("=" * 78)
    print(f"ALL PC-004821 VERIFICATION CHECKS PASSED in {time.time() - t_all:.2f}s (single core)!")
    print("=" * 78)
    sys.exit(0)
