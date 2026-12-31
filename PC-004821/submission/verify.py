#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-004821 (PC-4821):
"Length and global rate of an elongated reconnection layer at uniform resistivity."

Uses ONLY Python 3 stdlib, numpy, and scipy (no numba, no network, no external files).
Executes ALL analytical checks, Theorem A counterexamples & Hopf-lemma verification,
corrected Theorem B transverse pressure-balance verification, exact steady incompressible
MHD Newton checks, AND EVERY SINGLE high-resolution row (32^2 through 97^2) of Tables 1, 2,
and 3 in SOLUTION.md using a bounded multiprocessing pool (<= 8 workers, 1 BLAS/OMP thread
per worker).

Verifies:
  Part 1: (1a-1b) Exact arbitrary-beta & arbitrary-EOS Forbes-Titov-Vasyliunas 1D resistive
                  nozzle ODE eigenvalues (closed-form V_3=0 + converged M=23/33 series roots);
          (1c)    Finite-box Priest-Forbes aspect-ratio scaling tanh(pi*Gamma/2) & sech(pi*Gamma/2);
          (1d)    Theorem A: verification of the current-free counterexample with diverging,
                  flux-piling-up outer inflow (despite local d_x B_y(0,0) > 0), a second
                  uniform-top-field counterexample with sign-changing B_y(x,0), and numerical
                  verification of the restricted Hopf-lemma sufficient condition.
  Part 2: Exact sparse-Jacobian steady incompressible resistive MHD solver: finite-difference
          Jacobian verification and exact Newton convergence from 2D X-point initial guesses
          onto the exact 1D diffusive slab across R in {1000, 2000, 4000} and Gamma in {0.5, 1, 2}.
  Part 3: Conservative 2D Finite-Volume (MUSCL-HLL) + Staggered Flux-CT compressible
          resistive MHD (div(B)=0 to machine precision, strictly uniform eta):
          (3A) Baty et al. (2006) localized-eta Petschek benchmark + corrected Theorem B
               verification on converging inflow (explicitly demonstrating rho*vy*dvx/dx > 0
               in converging outer inflow and quantifying the corrected identity vs the
               erroneous double-counted +0.5*By(Le,Ly)^2 term);
          (3B) Petschek -> uniform-eta release with full quantitative decay diagnostics;
          (3C) Spontaneous Harris-sheet decay under zero_grad (48^2 nu=0 & 96^2 Pm=0.1)
               and open_ptot (48^2 nu=0) with full peak-to-final decay metrics vs 1D diffusion.
  Part 4: Sustained elongated uniform-eta layers (Regime A, nu=0 and Pm->0, isothermal &
          adiabatic gamma=5/3, 48^2, 64^2, 64x80): grid convergence, R-scaling, viscosity
          convergence, adiabatic EOS, corrected Theorem B & global x-momentum conservation,
          inflow-release & outflow-BC-switch collapse, and aspect-ratio Gamma sweep.
  Part 5: Partial-impedance centered-FD outflow regime (ALL 7 rows of Table 3: 49^2, 65^2,
          and 97^2): baseline, high-res 97^2, Pm=0.03, R=2000, no-backflow ablation, and
          Gamma in {0.5, 1.0, 2.0} saturation.
"""
import os

# Pin BLAS/OpenMP threads to 1 before importing numpy/scipy so multiprocessing workers coexist cleanly.
for _env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_env] = "1"

import copy
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.optimize import brentq


# ==============================================================================
# PART 1: EXACT NOZZLE EIGENVALUE, FINITE-BOX SCALING & THEOREM A VERIFICATION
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
    """Exact power-series coefficients w_k = V_{2k+1} of V(x) = sum w_k x^{2k+1}."""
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
    """Exact closed-form V_3 = 0 analyticity root alpha_0 / Lambda_B."""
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


def _verify_theorem_A():
    """
    Part 1d: Verify the exact pointwise Theorem A identity, the reviewer's current-free
    counterexample (diverging, piling-up outer inflow with J_z = 0 and d_x B_y(0,0) > 0),
    a second uniform-top-field counterexample with sign-changing B_y(x,0), and numerical
    verification of the restricted Hopf-lemma sufficient condition.
    """
    print("\n  1d. Theorem A — Current-free counterexamples & Hopf-lemma sufficient condition:")

    # Counterexample 1 (reviewer's exact current-free field):
    #   Bx = 1 - 0.1 cos(x) cosh(y) - 0.02 cos(8x) exp(-8y)
    #   By =   - 0.1 sin(x) sinh(y) + 0.02 sin(8x) exp(-8y)
    def Bx1(x, y):
        return 1.0 - 0.1 * np.cos(x) * np.cosh(y) - 0.02 * np.cos(8.0 * x) * np.exp(-8.0 * y)

    def By1(x, y):
        return -0.1 * np.sin(x) * np.sinh(y) + 0.02 * np.sin(8.0 * x) * np.exp(-8.0 * y)

    def dBx1_dx(x, y):
        return 0.1 * np.sin(x) * np.cosh(y) + 0.16 * np.sin(8.0 * x) * np.exp(-8.0 * y)

    def dBy1_dy(x, y):
        return -0.1 * np.sin(x) * np.cosh(y) - 0.16 * np.sin(8.0 * x) * np.exp(-8.0 * y)

    def dBy1_dx(x, y):
        return -0.1 * np.cos(x) * np.sinh(y) + 0.16 * np.cos(8.0 * x) * np.exp(-8.0 * y)

    def dBx1_dy(x, y):
        return -0.1 * np.cos(x) * np.sinh(y) + 0.16 * np.cos(8.0 * x) * np.exp(-8.0 * y)

    xg = np.linspace(0.0, 1.0, 121)
    yg = np.linspace(0.0, 1.0, 121)
    X, Y = np.meshgrid(xg, yg, indexing="ij")
    max_divB1 = float(np.max(np.abs(dBx1_dx(X, Y) + dBy1_dy(X, Y))))
    max_Jz1 = float(np.max(np.abs(dBy1_dx(X, Y) - dBx1_dy(X, Y))))
    # Cross-check with 2nd-order finite differences on interior
    dx_g = xg[1] - xg[0]
    Bx_v, By_v = Bx1(X, Y), By1(X, Y)
    divB_fd = (Bx_v[2:, 1:-1] - Bx_v[:-2, 1:-1]) / (2 * dx_g) + (By_v[1:-1, 2:] - By_v[1:-1, :-2]) / (2 * dx_g)
    Jz_fd = (By_v[2:, 1:-1] - By_v[:-2, 1:-1]) / (2 * dx_g) - (Bx_v[1:-1, 2:] - Bx_v[1:-1, :-2]) / (2 * dx_g)
    assert max_divB1 < 1e-14 and max_Jz1 < 1e-14
    assert np.max(np.abs(divB_fd)) < 1e-3 and np.max(np.abs(Jz_fd)) < 1e-3

    # Positive By(x, 0) near x = 0 and sign flip along x = 0
    assert By1(0.1, 0.0) > 0.0 and dBy1_dx(0.0, 0.0) > 0.0
    y_star1 = brentq(lambda y: dBy1_dx(0.0, y), 0.0, 1.0, xtol=1e-14)
    Bx_0 = float(Bx1(0.0, 0.0))
    Bx_star = float(Bx1(0.0, y_star1))
    Bx_1 = float(Bx1(0.0, 1.0))
    dvxdx_0 = float(-dBy1_dx(0.0, 0.0) / (Bx_0 ** 2))
    dvxdx_05 = float(-dBy1_dx(0.0, 0.5) / (Bx1(0.0, 0.5) ** 2))
    dvxdx_1 = float(-dBy1_dx(0.0, 1.0) / (Bx_1 ** 2))
    assert Bx_star > Bx_0 > Bx_1  # inward flux pile-up for y > y_star1
    assert dvxdx_0 < 0.0 and dvxdx_05 > 0.0 and dvxdx_1 > 0.0  # diverging outer inflow at O(M_e)
    print(f"    Counterexample 1 (current-free, non-uniform top): max|divB|={max_divB1:.1e}, max|Jz|={max_Jz1:.1e}")
    print(f"      dBy/dx(0,0)={dBy1_dx(0.0,0.0):+.4f} (>0), By(x,0)>0 on (0, pi/8={np.pi/8:.4f}), crossover y*={y_star1:.6f}")
    print(f"      Bx(0,1)={Bx_1:.6f} < Bx(0,0)={Bx_0:.6f} < Bx(0,y*)={Bx_star:.6f} (pile-up!); (dvx/dx)/E0: y=0:{dvxdx_0:+.6f}, y=0.5:{dvxdx_05:+.6f}, y=1.0:{dvxdx_1:+.6f}")

    # Counterexample 2: current-free WITH uniform top field Bx(x,1)=1 & zero-gradient d_x By(1,y)=0,
    # but sign-changing By(x,0) = -0.1 sin(pi*x/2) + 0.05 sin(3*pi*x/2)
    k0, k1 = 0.5 * np.pi, 1.5 * np.pi
    c0, c1 = -0.10, 0.05
    dBy2_dx = lambda y: c0 * k0 * np.cosh(k0 * (1.0 - y)) / np.cosh(k0) + c1 * k1 * np.cosh(k1 * (1.0 - y)) / np.cosh(k1)
    Bx2_axis = lambda y: 1.0 - c0 * np.sinh(k0 * (1.0 - y)) / np.cosh(k0) - c1 * np.sinh(k1 * (1.0 - y)) / np.cosh(k1)
    y_star2 = brentq(dBy2_dx, 0.0, 1.0, xtol=1e-14)
    assert dBy2_dx(0.0) > 0.0 and dBy2_dx(1.0) < 0.0
    assert Bx2_axis(y_star2) > Bx2_axis(1.0)
    print(f"    Counterexample 2 (current-free, uniform top Bx=1, d_x By(1,y)=0, sign-changing By(x,0)):")
    print(f"      dBy/dx(0,0)={dBy2_dx(0.0):+.6f} (>0), y*={y_star2:.6f}, dBy/dx(0,1)={dBy2_dx(1.0):+.6f} (<0), Bx(0,y*)={Bx2_axis(y_star2):.6f} > Bx(0,1)={Bx2_axis(1.0):.6f}")

    # Hopf-lemma numerical verification: harmonic By on [0,1]^2 with By(0,y)=0, d_y By(x,1)=0,
    # d_x By(1,y)=0, and non-negative By(x,0) >= 0 (not identically zero) => d_x By(0,y) > 0 for all y in (0, 1]
    N = 41
    h = 1.0 / (N - 1)
    xs = np.linspace(0.0, 1.0, N)
    # Build discrete Laplacian on interior + Neumann boundaries (x=1, y=1) with Dirichlet x=0 and y=0
    n_u = (N - 1) * (N - 1)  # i=1..N-1, j=1..N-1
    rows, cols, vals = [], [], []
    def idx_u(i, j):
        return (i - 1) * (N - 1) + (j - 1)
    for i in range(1, N):
        for j in range(1, N):
            r = idx_u(i, j)
            rows.append(r); cols.append(r); vals.append(-4.0)
            # x neighbors (Neumann at i=N-1 => ghost i=N equals i=N-2)
            if i > 1:
                rows.append(r); cols.append(idx_u(i - 1, j)); vals.append(1.0 if i < N - 1 else 2.0)
            if i < N - 1:
                rows.append(r); cols.append(idx_u(i + 1, j)); vals.append(1.0)
            # y neighbors (Neumann at j=N-1 => ghost j=N equals j=N-2)
            if j > 1:
                rows.append(r); cols.append(idx_u(i, j - 1)); vals.append(1.0 if j < N - 1 else 2.0)
            if j < N - 1:
                rows.append(r); cols.append(idx_u(i, j + 1)); vals.append(1.0)
    L_mat = sp.csc_matrix((vals, (rows, cols)), shape=(n_u, n_u))
    lu = spla.splu(L_mat)
    profiles = [
        ("sin(pi*x/2)", np.sin(0.5 * np.pi * xs)),
        ("localized near x=0", xs * np.exp(-((xs - 0.15) / 0.08) ** 2)),
        ("localized near x=1", np.exp(-((xs - 0.90) / 0.08) ** 2) * (xs > 0.5)),
    ]
    for pname, by0 in profiles:
        rhs = np.zeros(n_u)
        for i in range(1, N):
            rhs[idx_u(i, 1)] -= by0[i]
        sol = lu.solve(rhs).reshape(N - 1, N - 1)
        dBy_dx_axis = sol[0, :] / h  # (By(h, y) - 0) / h
        min_grad = float(np.min(dBy_dx_axis))
        assert min_grad > 0.0 and float(np.min(sol)) > 0.0
        print(f"    Hopf-lemma Laplace check [{pname:18s}]: min_{{y>0}} dBy/dx(0,y) = {min_grad:.4e} (>0 strictly)")


def run_part1():
    t0 = time.time()
    print("=" * 84)
    print("PART 1: EXACT ARBITRARY-BETA NOZZLE EIGENVALUE, BOX SCALING & THEOREM A CHECKS")
    print("=" * 84)

    # 1a. Verify Forbes et al. (2018) Eq. (10) and Eq. (16) to machine precision
    a_forbes = np.sqrt(3.0 / 4.0)
    w_forbes = compute_nozzle_V_series([1.0, -0.5], a_forbes, beta=0.0, gamma=5.0 / 3.0, M=4)
    assert abs(w_forbes[0] - 4.0 / (5.0 * a_forbes)) < 1e-14
    assert abs(w_forbes[1]) < 1e-14
    print(f"  Forbes et al. (2018) Eq.(10) V1={w_forbes[0]:.6f} vs 4/(5*alpha)={4/(5*a_forbes):.6f}; Eq.(16) |V3|={abs(w_forbes[1]):.1e}")

    # 1b. Table 1: closed-form V3=0 & exact M=23 converged eigenvalues (cross-checked vs M=33)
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

    c_uk = results[("Adiab(g=5/3)", np.inf)][4]
    assert abs(c_uk - 0.9763) < 0.001
    bi_needed_full = 1.4 ** (2.0 / 3.0)
    bi_needed_07 = (1.4 * np.sqrt(0.7)) ** (2.0 / 3.0)
    print(f"\n  Incompressible GS prefactor C_GS(beta=inf) = {c_uk:.5f} (within 2.4% of Uzdensky & Kulsrud 2000)")
    print(f"  Flux pile-up required for C=1.4 (Pontin & Priest Eq. 92): Bi/Be = {bi_needed_full:.4f} (at alpha=Le) or {bi_needed_07:.4f} (at alpha=0.7 Le)")

    # 1c. Finite-box Priest-Forbes aspect-ratio factors
    print("\n  1c. Finite-box aspect-ratio factors (Gamma = Ly / Le):")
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

    # 1d. Theorem A counterexamples & Hopf-lemma verification
    _verify_theorem_A()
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
    print("=" * 84)
    print("PART 2: EXACT SPARSE-JACOBIAN STEADY INCOMPRESSIBLE MHD (1D DIFFUSIVE SLAB ATTRACTION)")
    print("=" * 84)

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

    print("  Newton convergence from 2D X-point guesses onto the exact 1D diffusive slab (E0 = eta / Ly):")
    for R, Ly in [(1000, 1.0), (2000, 1.0), (4000, 1.0), (1000, 0.5), (1000, 2.0)]:
        eta = 1.0 / R
        sol = SteadyIncompMHD(nx=21, ny=21, Lx=1.0, Ly=Ly, alpha_y=0.0, eta=eta, nu=0.1 * eta)
        X, Y = np.meshgrid(sol.x, sol.y, indexing="ij")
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

class MHD2DFV:
    """
    Conservative 2D Finite-Volume MUSCL-HLL + Staggered Flux-CT Resistive MHD on [0, Lx] x [0, Ly].
    Preserves div(B) = 0 to machine precision (~1e-12) on stretched y-grids.
    Optimized pure-NumPy implementation using preallocated ghost buffers and branchless HLL weights.
    """

    def __init__(
        self,
        nx=48,
        ny=48,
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

        self._idx = 1.0 / self.dx
        self._idy = (1.0 / self.dy)[None, :]
        self._inv_dy_corner = (1.0 / self.dy_corner)[None, :]
        self._inv_dy_c2 = (1.0 / ((self.dy_ext[3:-1] + 2.0 * self.dy_ext[2:-2] + self.dy_ext[1:-3]) * 0.5))[None, :]
        de = self.dy_ext[None, :]
        self._inv_dyL = (1.0 / (0.5 * (de[:, 1:-1] + de[:, :-2])))[None, :, :]
        self._inv_dyR = (1.0 / (0.5 * (de[:, 2:] + de[:, 1:-1])))[None, :, :]
        self._hyL = (0.5 * de[:, 1:-2])[None, :, :]
        self._hyR = (0.5 * de[:, 2:-1])[None, :, :]

        # Packed ghost buffer Q:
        #   isothermal (5 ch): [By, rho, vx, vy, Bx] -> x-rec = Q[0:4], y-rec = Q[1:5]
        #   adiabatic  (6 ch): [By, rho, vx, vy, p, Bx] -> x-rec = Q[0:5], y-rec = Q[1:6]
        nch = 5 if isothermal else 6
        self._Q = np.empty((nch, nx + 4, ny + 4))
        self._Qx_buf = np.empty((nch - 1, nx + 4, ny))
        if isothermal:
            self._sx0 = np.array([-1.0, 1.0, -1.0, 1.0, 1.0])[:, None]
            self._sy0 = np.array([1.0, 1.0, 1.0, -1.0, -1.0])[:, None]
        else:
            self._sx0 = np.array([-1.0, 1.0, -1.0, 1.0, 1.0, 1.0])[:, None]
            self._sy0 = np.array([1.0, 1.0, 1.0, -1.0, 1.0, -1.0])[:, None]

        self._Fx_pad = np.empty((nx + 1, ny + 2))
        self._Fy_pad = np.empty((nx + 2, ny + 1))
        self._Bx_pad = np.empty((nx + 1, ny + 2))
        self._By_pad = np.empty((nx + 2, ny + 1))

        xc_pad = np.concatenate([[-self.xc[1], -self.xc[0]], self.xc, [2 * self.Lx - self.xc[-1], 2 * self.Lx - self.xc[-2]]])
        self._vy_top_base = -np.cos(0.5 * np.pi * np.clip(xc_pad / self.Lx, -1.0, 1.0))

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

    def get_state(self):
        return (self.rho.copy(), self.mx.copy(), self.my.copy(), self.Etot.copy(), self.Bx.copy(), self.By.copy(), self.t)

    def set_state(self, state):
        r, mx, my, E, Bx, By, t = state
        self.rho, self.mx, self.my, self.Etot, self.Bx, self.By, self.t = (
            r.copy(), mx.copy(), my.copy(), E.copy(), Bx.copy(), By.copy(), float(t)
        )

    def prim_from_cons(self, rho, mx, my, Etot, Bx, By):
        Bxc = 0.5 * (Bx[:-1, :] + Bx[1:, :])
        Byc = 0.5 * (By[:, :-1] + By[:, 1:])
        inv_rho = 1.0 / np.maximum(rho, 1e-6)
        vx, vy = mx * inv_rho, my * inv_rho
        if self.isothermal:
            p = self.cs2_iso * rho
        else:
            p = np.maximum((self.gamma - 1.0) * (Etot - 0.5 * rho * (vx * vx + vy * vy) - 0.5 * (Bxc * Bxc + Byc * Byc)), 1e-6)
        return vx, vy, p, Bxc, Byc

    def _fill_Q(self, rho, vx, vy, p, Bxc, Byc):
        Q = self._Q
        nx, ny = self.nx, self.ny
        Q[0, 2:-2, 2:-2] = Byc
        Q[1, 2:-2, 2:-2] = rho
        Q[2, 2:-2, 2:-2] = vx
        Q[3, 2:-2, 2:-2] = vy
        if self.isothermal:
            Q[4, 2:-2, 2:-2] = Bxc
            i_bx = 4
        else:
            Q[4, 2:-2, 2:-2] = p
            Q[5, 2:-2, 2:-2] = Bxc
            i_bx = 5

        Q[:, 1, 2:-2] = self._sx0 * Q[:, 2, 2:-2]
        Q[:, 0, 2:-2] = self._sx0 * Q[:, 3, 2:-2]

        Q[:, nx + 2 :, 2:-2] = Q[:, nx + 1 : nx + 2, 2:-2]
        if self.bc_out == "open_ptot":
            pg = np.maximum(0.1 * self.p_inf, self.p_inf + 0.5 * (1.0 - Bxc[-1:, :] ** 2 - Byc[-1:, :] ** 2))
            if self.isothermal:
                Q[1, nx + 2 :, 2:-2] = pg / self.cs2_iso
            else:
                Q[4, nx + 2 :, 2:-2] = pg

        Q[:, :, 1] = self._sy0 * Q[:, :, 2]
        Q[:, :, 0] = self._sy0 * Q[:, :, 3]

        Q[:, :, ny + 2 :] = Q[:, :, ny + 1 : ny + 2]
        Q[1, :, ny + 2 :] = 1.0
        Q[i_bx, :, ny + 2 :] = 1.0
        if not self.isothermal:
            Q[4, :, ny + 2 :] = self.p_inf
        if self.bc_in == "baty_overspec":
            Q[2, :, ny + 2 :] = 0.0
            Q[3, :, ny + 2 :] = -self.ve_baty

        if self.ve_prof > 0.0 and self.t < self.t_turnoff:
            Q[2, :, ny + 2 :] = 0.0
            Q[3, :, ny + 2 :] = (self.ve_prof * self._vy_top_base)[:, None]
        return Q

    def _rec_x(self, Qx_view):
        Qx = self._Qx_buf
        np.copyto(Qx, Qx_view)
        a = Qx[:, 1:-1, :] - Qx[:, :-2, :]
        b = Qx[:, 2:, :] - Qx[:, 1:-1, :]
        ab = a * b
        sl = np.where(ab > 0.0, (2.0 * ab) / (a + b + 1e-30), 0.0)
        return Qx[:, 1:-2, :] + 0.5 * sl[:, :-1, :], Qx[:, 2:-1, :] - 0.5 * sl[:, 1:, :]

    def _rec_y(self, Qy):
        sL = (Qy[:, :, 1:-1] - Qy[:, :, :-2]) * self._inv_dyL
        sR = (Qy[:, :, 2:] - Qy[:, :, 1:-1]) * self._inv_dyR
        ab = sL * sR
        sl = np.where(ab > 0.0, (2.0 * ab) / (sL + sR + 1e-30), 0.0)
        return Qy[:, :, 1:-2] + sl[:, :, :-1] * self._hyL, Qy[:, :, 2:-1] - sl[:, :, 1:] * self._hyR

    def _hll(self, rhoL, vnL, vtL, pL, Bn, BtL, rhoR, vnR, vtR, pR, BtR):
        Bn2 = Bn * Bn
        BtL2 = BtL * BtL
        BtR2 = BtR * BtR
        inv_rL = 1.0 / rhoL
        inv_rR = 1.0 / rhoR
        if self.isothermal:
            a2L = self.cs2_iso
            a2R = self.cs2_iso
        else:
            a2L = self.gamma * pL * inv_rL
            a2R = self.gamma * pR * inv_rR
        b2L = (Bn2 + BtL2) * inv_rL
        b2R = (Bn2 + BtR2) * inv_rR
        dL = a2L - b2L
        dR = a2R - b2R
        cfL = np.sqrt(0.5 * (a2L + b2L + np.sqrt(dL * dL + 4.0 * a2L * BtL2 * inv_rL)))
        cfR = np.sqrt(0.5 * (a2R + b2R + np.sqrt(dR * dR + 4.0 * a2R * BtR2 * inv_rR)))

        SLm = np.minimum(np.minimum(vnL - cfL, vnR - cfR), 0.0)
        SRp = np.maximum(np.maximum(vnL + cfL, vnR + cfR), 0.0)
        inv_dS = 1.0 / np.maximum(SRp - SLm, 1e-14)
        wL = SRp * inv_dS
        wR = -SLm * inv_dS
        wD = SLm * SRp * inv_dS

        ptL = pL + 0.5 * (Bn2 + BtL2)
        ptR = pR + 0.5 * (Bn2 + BtR2)
        mnL = rhoL * vnL
        mtL = rhoL * vtL
        mnR = rhoR * vnR
        mtR = rhoR * vtR

        Fr = wL * mnL + wR * mnR + wD * (rhoR - rhoL)
        Fmn = wL * (mnL * vnL + ptL - Bn2) + wR * (mnR * vnR + ptR - Bn2) + wD * (mnR - mnL)
        Fmt = wL * (mtL * vnL - Bn * BtL) + wR * (mtR * vnR - Bn * BtR) + wD * (mtR - mtL)
        FBt = wL * (vnL * BtL - vtL * Bn) + wR * (vnR * BtR - vtR * Bn) + wD * (BtR - BtL)
        if self.isothermal:
            return Fr, Fmn, Fmt, 0.0, FBt
        inv_gm1 = 1.0 / (self.gamma - 1.0)
        EL = pL * inv_gm1 + 0.5 * rhoL * (vnL * vnL + vtL * vtL) + 0.5 * (Bn2 + BtL2)
        ER = pR * inv_gm1 + 0.5 * rhoR * (vnR * vnR + vtR * vtR) + 0.5 * (Bn2 + BtR2)
        FEL = (EL + ptL) * vnL - Bn * (vnL * Bn + vtL * BtL)
        FER = (ER + ptR) * vnR - Bn * (vnR * Bn + vtR * BtR)
        FE = wL * FEL + wR * FER + wD * (ER - EL)
        return Fr, Fmn, Fmt, FE, FBt

    def rhs(self, rho, mx, my, Etot, Bx, By, prim=None, return_fluxes=False):
        vx, vy, p, Bxc, Byc = self.prim_from_cons(rho, mx, my, Etot, Bx, By) if prim is None else prim
        Q = self._fill_Q(rho, vx, vy, p, Bxc, Byc)

        if self.isothermal:
            QL, QR = self._rec_x(Q[0:4, :, 2:-2])
            ByL, rhoL, vxL, vyL = QL[0], QL[1], QL[2], QL[3]
            ByR, rhoR, vxR, vyR = QR[0], QR[1], QR[2], QR[3]
            pL, pR = self.cs2_iso * rhoL, self.cs2_iso * rhoR
            QB, QT = self._rec_y(Q[1:5, 2:-2, :])
            rhoB, vxB, vyB, BxB = QB[0], QB[1], QB[2], QB[3]
            rhoT, vxT, vyT, BxT = QT[0], QT[1], QT[2], QT[3]
            pB, pT = self.cs2_iso * rhoB, self.cs2_iso * rhoT
        else:
            QL, QR = self._rec_x(Q[0:5, :, 2:-2])
            ByL, rhoL, vxL, vyL, pL = QL[0], QL[1], QL[2], QL[3], QL[4]
            ByR, rhoR, vxR, vyR, pR = QR[0], QR[1], QR[2], QR[3], QR[4]
            QB, QT = self._rec_y(Q[1:6, 2:-2, :])
            rhoB, vxB, vyB, pB, BxB = QB[0], QB[1], QB[2], QB[3], QB[4]
            rhoT, vxT, vyT, pT, BxT = QT[0], QT[1], QT[2], QT[3], QT[4]

        Fx_r, Fx_mx, Fx_my, Fx_E, Fx_By = self._hll(rhoL, vxL, vyL, pL, Bx, ByL, rhoR, vxR, vyR, pR, ByR)
        Fy_r, Fy_my, Fy_mx, Fy_E, Fy_Bx = self._hll(rhoB, vyB, vxB, pB, By, BxB, rhoT, vyT, vxT, pT, BxT)

        if return_fluxes:
            return Fx_r, Fx_mx, Fx_my, Fx_E, Fx_By, Fy_r, Fy_mx, Fy_my, Fy_E, Fy_Bx

        Fx_pad = self._Fx_pad
        Fx_pad[:, 1:-1] = Fx_By; Fx_pad[:, 0] = Fx_By[:, 0]; Fx_pad[:, -1] = Fx_By[:, -1]
        Fy_pad = self._Fy_pad
        Fy_pad[1:-1, :] = Fy_Bx; Fy_pad[0, :] = Fy_Bx[0, :]; Fy_pad[-1, :] = Fy_Bx[-1, :]
        Ez_id = 0.25 * (-Fx_pad[:, :-1] - Fx_pad[:, 1:] + Fy_pad[:-1, :] + Fy_pad[1:, :])

        Bx_pad = self._Bx_pad
        Bx_pad[:, 1:-1] = Bx; Bx_pad[:, 0] = -Bx[:, 0]; Bx_pad[:, -1] = 2.0 - Bx[:, -1]
        By_pad = self._By_pad
        By_pad[1:-1, :] = By; By_pad[0, :] = -By[0, :]; By_pad[-1, :] = By[-1, :]
        Jz_c = (By_pad[1:, :] - By_pad[:-1, :]) * self._idx - (Bx_pad[:, 1:] - Bx_pad[:, :-1]) * self._inv_dy_corner
        Ez_res = self.eta * Jz_c
        Ez = Ez_id + Ez_res

        if not self.isothermal:
            Fx_E = Fx_E - 0.25 * (Ez_res[:, :-1] + Ez_res[:, 1:]) * (ByL + ByR)
            Fy_E = Fy_E + 0.25 * (Ez_res[:-1, :] + Ez_res[1:, :]) * (BxB + BxT)

        if self.nu > 0.0:
            R, VX, VY = Q[1], Q[2], Q[3]
            mu_xf = (0.5 * self.nu) * (R[1:-2, 2:-2] + R[2:-1, 2:-2])
            dvx_dx_xf = (VX[2:-1, 2:-2] - VX[1:-2, 2:-2]) * self._idx
            dvy_dx_xf = (VY[2:-1, 2:-2] - VY[1:-2, 2:-2]) * self._idx
            dvy_dy_c = (VY[1:-1, 3:-1] - VY[1:-1, 1:-3]) * self._inv_dy_c2
            dvx_dy_c = (VX[1:-1, 3:-1] - VX[1:-1, 1:-3]) * self._inv_dy_c2
            tau_xx = mu_xf * ((4.0 / 3.0) * dvx_dx_xf - (1.0 / 3.0) * (dvy_dy_c[:-1, :] + dvy_dy_c[1:, :]))
            tau_xy = mu_xf * (0.5 * (dvx_dy_c[:-1, :] + dvx_dy_c[1:, :]) + dvy_dx_xf)
            Fx_mx = Fx_mx - tau_xx
            Fx_my = Fx_my - tau_xy

            mu_yf = (0.5 * self.nu) * (R[2:-2, 1:-2] + R[2:-2, 2:-1])
            dvx_dy_yf = (VX[2:-2, 2:-1] - VX[2:-2, 1:-2]) * self._inv_dy_corner
            dvy_dy_yf = (VY[2:-2, 2:-1] - VY[2:-2, 1:-2]) * self._inv_dy_corner
            dvx_dx_c = (VX[3:-1, 1:-1] - VX[1:-3, 1:-1]) * (0.5 * self._idx)
            dvy_dx_c = (VY[3:-1, 1:-1] - VY[1:-3, 1:-1]) * (0.5 * self._idx)
            tau_yy = mu_yf * ((4.0 / 3.0) * dvy_dy_yf - (1.0 / 3.0) * (dvx_dx_c[:, :-1] + dvx_dx_c[:, 1:]))
            tau_yx = mu_yf * (dvx_dy_yf + 0.5 * (dvy_dx_c[:, :-1] + dvy_dx_c[:, 1:]))
            Fy_mx = Fy_mx - tau_yx
            Fy_my = Fy_my - tau_yy
            if not self.isothermal:
                Fx_E = Fx_E - (0.5 * (VX[1:-2, 2:-2] + VX[2:-1, 2:-2]) * tau_xx + 0.5 * (VY[1:-2, 2:-2] + VY[2:-1, 2:-2]) * tau_xy)
                Fy_E = Fy_E - (0.5 * (VX[2:-2, 1:-2] + VX[2:-2, 2:-1]) * tau_yx + 0.5 * (VY[2:-2, 1:-2] + VY[2:-2, 2:-1]) * tau_yy)

        idx, idy = self._idx, self._idy
        drho = -(Fx_r[1:, :] - Fx_r[:-1, :]) * idx - (Fy_r[:, 1:] - Fy_r[:, :-1]) * idy
        dmx = -(Fx_mx[1:, :] - Fx_mx[:-1, :]) * idx - (Fy_mx[:, 1:] - Fy_mx[:, :-1]) * idy
        dmy = -(Fx_my[1:, :] - Fx_my[:-1, :]) * idx - (Fy_my[:, 1:] - Fy_my[:, :-1]) * idy
        dE = 0.0 if self.isothermal else (-(Fx_E[1:, :] - Fx_E[:-1, :]) * idx - (Fy_E[:, 1:] - Fy_E[:, :-1]) * idy)
        dBx = -(Ez[:, 1:] - Ez[:, :-1]) * idy
        dBy = +(Ez[1:, :] - Ez[:-1, :]) * idx
        return drho, dmx, dmy, dE, dBx, dBy

    def advance_to(self, t_end, cfl=0.46):
        g = 1.0 if self.isothermal else self.gamma
        d_diff = max(float(np.max(self.eta)), (4.0 / 3.0) * self.nu, 1e-12)
        dt_d = 0.22 / (d_diff * (self._idx * self._idx + 1.0 / (self.dy[0] * self.dy[0])))
        idx, idy = self._idx, self._idy
        while self.t < t_end - 1e-12:
            prim = self.prim_from_cons(self.rho, self.mx, self.my, self.Etot, self.Bx, self.By)
            vx, vy, p, Bxc, Byc = prim
            if self.isothermal:
                cf = np.sqrt(self.cs2_iso + (Bxc * Bxc + Byc * Byc) / self.rho)
            else:
                cf = np.sqrt((g * p + Bxc * Bxc + Byc * Byc) / self.rho)
            dt_h = cfl / np.max((np.abs(vx) + cf) * idx + (np.abs(vy) + cf) * idy)
            dt = min(dt_h, dt_d, t_end - self.t)

            k1 = self.rhs(self.rho, self.mx, self.my, self.Etot, self.Bx, self.By, prim=prim)
            r1 = self.rho + dt * k1[0]
            mx1 = self.mx + dt * k1[1]
            my1 = self.my + dt * k1[2]
            E1 = self.Etot if self.isothermal else (self.Etot + dt * k1[3])
            Bx1 = self.Bx + dt * k1[4]
            By1 = self.By + dt * k1[5]
            k2 = self.rhs(r1, mx1, my1, E1, Bx1, By1)
            hdt = 0.5 * dt
            self.rho = 0.5 * (self.rho + r1) + hdt * k2[0]
            self.mx = 0.5 * (self.mx + mx1) + hdt * k2[1]
            self.my = 0.5 * (self.my + my1) + hdt * k2[2]
            if not self.isothermal:
                self.Etot = 0.5 * (self.Etot + E1) + hdt * k2[3]
            self.Bx = 0.5 * (self.Bx + Bx1) + hdt * k2[4]
            self.By = 0.5 * (self.By + By1) + hdt * k2[5]
            self.t += dt

    def diagnostics(self):
        vx, vy, p, Bxc, Byc = self.prim_from_cons(self.rho, self.mx, self.my, self.Etot, self.Bx, self.By)
        divB = (self.Bx[1:, :] - self.Bx[:-1, :]) / self.dx + (self.By[:, 1:] - self.By[:, :-1]) / self.dy[None, :]
        max_divB = float(np.max(np.abs(divB)))
        Bx_pad = self._Bx_pad
        Bx_pad[:, 1:-1] = self.Bx; Bx_pad[:, 0] = -self.Bx[:, 0]; Bx_pad[:, -1] = 2.0 - self.Bx[:, -1]
        By_pad = self._By_pad
        By_pad[1:-1, :] = self.By; By_pad[0, :] = -self.By[0, :]; By_pad[-1, :] = self.By[-1, :]
        Jz_c = (By_pad[1:, :] - By_pad[:-1, :]) * self._idx - (Bx_pad[:, 1:] - Bx_pad[:, :-1]) * self._inv_dy_corner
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
        Txx_L = float(np.sum((self.rho[-1, :] * vx[-1, :] ** 2 + p[-1, :] + 0.5 * (Byc[-1, :] ** 2 - Bxc[-1, :] ** 2)) * self.dy))
        Txx_0 = float(np.sum((p[0, :] - 0.5 * Bxc[0, :] ** 2) * self.dy))
        Txy_T = float(np.sum((self.rho[:, -1] * vx[:, -1] * vy[:, -1] - Bxc[:, -1] * Byc[:, -1]) * self.dx))
        mom_x_res = abs(Txx_L - Txx_0 + Txy_T) / max(abs(Txx_L), abs(Txx_0), 1e-12)
        return {
            "t": self.t,
            "C_E": (E_X / (Be * vAe)) * np.sqrt(R),
            "C_v": (ve_85 / vAe) * np.sqrt(R),
            "Me_E": E_X / (Be * vAe),
            "Be": Be,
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

    def theorem_B_balance(self):
        """
        Evaluate every term of the CORRECTED inviscid steady transverse y-momentum identity
        (Theorem B, without double-counting +0.5*By(Le,Ly)^2):
          p(0,0) - p(Le,0) = [P_top(0) - P_top(Le)]
                             + int_0^{Ly} (rho vy dvx/dx - Bx dBy/dx)_{x=0} dy
                             - d/dx [int_0^{Ly} (rho vx vy - Bx By) dy]_{x=Le}
                             - 0.5 * By(Le, 0)^2.
        """
        prim = self.prim_from_cons(self.rho, self.mx, self.my, self.Etot, self.Bx, self.By)
        vx, vy, p, Bxc, Byc = prim
        _, _, Fx_my, _, _, _, _, Fy_my, _, _ = self.rhs(
            self.rho, self.mx, self.my, self.Etot, self.Bx, self.By, prim=prim, return_fluxes=True
        )
        By_L0 = float(self.By[-1, 0])
        By_LL = float(self.By[-1, -1])
        lhs_face = float(Fy_my[0, 0] - (Fy_my[-1, 0] + 0.5 * By_L0 * By_L0))
        dPtop = float(Fy_my[0, -1] - Fy_my[-1, -1])
        dTxy0 = float(np.sum((Fx_my[1, :] - Fx_my[0, :]) * self._idx * self.dy))
        dTxyL = float(np.sum((Fx_my[-1, :] - Fx_my[-2, :]) * self._idx * self.dy))
        t_by0 = -0.5 * By_L0 * By_L0
        t_byL_err = +0.5 * By_LL * By_LL
        rhs_disc = dPtop + dTxy0 - dTxyL + t_by0

        dvx_dx_0 = vx[0, :] / self.xc[0]
        dBy_dx_0 = Byc[0, :] / self.xc[0]
        inert = self.rho[0, :] * vy[0, :] * dvx_dx_0
        mag = -Bxc[0, :] * dBy_dx_0
        I_inert = float(np.sum(inert * self.dy))
        mask_conv = dvx_dx_0 < 0.0
        I_inert_conv = float(np.sum(inert[mask_conv] * self.dy[mask_conv])) if np.any(mask_conv) else 0.0
        I_inert_div = float(np.sum(inert[~mask_conv] * self.dy[~mask_conv])) if np.any(~mask_conv) else 0.0
        I_mag = float(np.sum(mag * self.dy))
        rhs_prim_full = dPtop + I_inert + I_mag - dTxyL + t_by0
        rhs_old_buggy = rhs_prim_full + t_byL_err
        return {
            "lhs_face": lhs_face,
            "rhs_disc": rhs_disc,
            "rhs_prim_full": rhs_prim_full,
            "rhs_old_buggy": rhs_old_buggy,
            "diff_disc": abs(lhs_face - rhs_disc),
            "diff_prim": abs(lhs_face - rhs_prim_full),
            "dPtop": dPtop,
            "I_inert": I_inert,
            "I_inert_conv": I_inert_conv,
            "I_inert_div": I_inert_div,
            "n_conv": int(np.sum(mask_conv)),
            "I_mag": I_mag,
            "dTxy0": dTxy0,
            "neg_dTxyL": -dTxyL,
            "t_by0": t_by0,
            "t_byL_err": t_byL_err,
            "By_L0": By_L0,
            "By_LL": By_LL,
        }


# ==============================================================================
# PART 5: PARTIAL-IMPEDANCE CENTERED-FD OUTFLOW REGIME (49^2 - 97^2)
# ==============================================================================

class MHD2DFDImpedance:
    """
    2D centered-FD isothermal resistive MHD (vector potential A_z, exact div(B)=0)
    with centered-Neumann half-flux partial-reflection outflow BC.
    Uses combined d1/d2 stencils for 2x speedup with < 1e-5 steady-state equivalence.
    """

    def __init__(self, nx=65, ny=65, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=1e-4, beta=2.0, noback=False):
        self.nx, self.ny, self.Lx, self.Ly = nx, ny, Lx, Ly
        self.eta, self.nu, self.cs2, self.noback = eta, nu, 0.5 * beta, noback
        self.x = np.linspace(0.0, Lx, nx)
        self.dx = self.x[1] - self.x[0]
        self.xi, self.dxi, self.y, self.y_xi, self.y_xixi = _make_stretched_nodes(ny, Ly, alpha_y)
        self.inv_yxi = (1.0 / self.y_xi)[None, :]
        self.inv_yxi2 = (1.0 / (self.y_xi ** 2))[None, :]
        self.m2 = (-self.y_xixi / (self.y_xi ** 3))[None, :]
        self._inv_dx = 1.0 / self.dx
        self._inv_2dx = 0.5 / self.dx
        self._inv_dx2 = 1.0 / (self.dx * self.dx)
        self._inv_dxi = 1.0 / self.dxi
        self._inv_2dxi = 0.5 / self.dxi
        self._inv_dxi2 = 1.0 / (self.dxi * self.dxi)
        self._dy_loc = self.y_xi * self.dxi
        self._inv_dy_loc = (1.0 / self._dy_loc)[None, :]
        self._dt_d = 0.22 / (max(self.eta, (4.0 / 3.0) * self.nu) * (self._inv_dx2 + 1.0 / (self._dy_loc[0] ** 2)))
        self._gy_add = 2.0 * self.dxi * self.y_xi[-1]

        X, Y = self.x[:, None], self.y[None, :]
        a0 = 0.05
        self.A = np.broadcast_to(a0 * np.log(np.cosh(Y / a0)), (nx, ny)).copy()
        self.A += 0.015 * np.exp(-(X / (0.25 * Lx)) ** 2 - (Y / max(2.0 * a0, 0.1 * Ly)) ** 2)
        sech2 = 1.0 / (np.cosh(Y / a0) ** 2)
        self.rho = np.broadcast_to(1.0 + (0.5 / self.cs2) * sech2, (nx, ny)).copy()
        self.vx = np.zeros((nx, ny))
        self.vy = np.zeros((nx, ny))
        self.t = 0.0

    def _dx(self, f, px):
        df = np.empty_like(f)
        df[1:-1, :] = (f[2:, :] - f[:-2, :]) * self._inv_2dx
        df[0, :] = 0.0 if px == 1 else f[1, :] * self._inv_dx
        df[-1, :] = (f[-1, :] - f[-2, :]) * self._inv_dx
        return df

    def _dy(self, f, py):
        d = np.empty_like(f)
        d[:, 1:-1] = (f[:, 2:] - f[:, :-2]) * self._inv_2dxi
        d[:, 0] = 0.0 if py == 1 else f[:, 1] * self._inv_dxi
        d[:, -1] = (f[:, -1] - f[:, -2]) * self._inv_dxi
        d *= self.inv_yxi
        return d

    def _dx_d2x(self, f, px, gr=None):
        df = np.empty_like(f)
        d2 = np.empty_like(f)
        fwd = f[2:, :] - f[1:-1, :]
        bwd = f[1:-1, :] - f[:-2, :]
        df[1:-1, :] = (fwd + bwd) * self._inv_2dx
        d2[1:-1, :] = (fwd - bwd) * self._inv_dx2
        if px == 1:
            df[0, :] = 0.0
            d2[0, :] = (2.0 * self._inv_dx2) * (f[1, :] - f[0, :])
        else:
            df[0, :] = f[1, :] * self._inv_dx
            d2[0, :] = 0.0
        df[-1, :] = (f[-1, :] - f[-2, :]) * self._inv_dx
        d2[-1, :] = ((gr - 2.0 * f[-1, :] + f[-2, :]) if gr is not None else (f[-1, :] - 2.0 * f[-2, :] + f[-3, :])) * self._inv_dx2
        return df, d2

    def _dy_d2y(self, f, py, gt=None):
        d1 = np.empty_like(f)
        d2 = np.empty_like(f)
        fwd = f[:, 2:] - f[:, 1:-1]
        bwd = f[:, 1:-1] - f[:, :-2]
        d1[:, 1:-1] = (fwd + bwd) * self._inv_2dxi
        d2[:, 1:-1] = (fwd - bwd) * self._inv_dxi2
        if py == 1:
            d1[:, 0] = 0.0
            d2[:, 0] = (2.0 * self._inv_dxi2) * (f[:, 1] - f[:, 0])
        else:
            d1[:, 0] = f[:, 1] * self._inv_dxi
            d2[:, 0] = 0.0
        if gt is not None:
            d1_top = (gt - f[:, -2]) * self._inv_2dxi
            d2[:, -1] = (gt - 2.0 * f[:, -1] + f[:, -2]) * self._inv_dxi2
            d1_os = (f[:, -1] - f[:, -2]) * self._inv_dxi
            d2_out = d2 * self.inv_yxi2
            d1_m = d1.copy()
            d1_m[:, -1] = d1_top
            d2_out += d1_m * self.m2
            d1[:, -1] = d1_os
            d1 *= self.inv_yxi
            return d1, d2_out
        else:
            d1[:, -1] = (f[:, -1] - f[:, -2]) * self._inv_dxi
            d2[:, -1] = (f[:, -1] - 2.0 * f[:, -2] + f[:, -3]) * self._inv_dxi2
            d2 *= self.inv_yxi2
            d2 += d1 * self.m2
            d1 *= self.inv_yxi
            return d1, d2

    def B_J(self, A):
        gx = 2.0 * A[-1, :] - A[-2, :]
        gy = A[:, -2] + self._gy_add
        dAx, d2Ax = self._dx_d2x(A, 1, gx)
        Bx, d2Ay = self._dy_d2y(A, 1, gy)
        Bx[:, -1] = 1.0
        By = -dAx
        Jz = -(d2Ax + d2Ay)
        return Bx, By, Jz

    def rhs(self, rho, vx, vy, A, BJ=None):
        Bx, By, Jz = self.B_J(A) if BJ is None else BJ
        drx, dry = self._dx(rho, 1), self._dy(rho, 1)
        dvxx, d2vxx = self._dx_d2x(vx, -1)
        dvxy, d2vxy = self._dy_d2y(vx, 1)
        dvyx, d2vyx = self._dx_d2x(vy, 1)
        dvyy, d2vyy = self._dy_d2y(vy, -1)
        div = dvxx + dvyy
        ir = 1.0 / rho
        vvx = self.nu * (d2vxx + d2vxy + (1.0 / 3.0) * self._dx(div, 1))
        vvy = self.nu * (d2vyx + d2vyy + (1.0 / 3.0) * self._dy(div, 1))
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

    def advance_to(self, t_end, cfl=0.55):
        idx = self._inv_dx
        idy = self._inv_dy_loc
        dt_d = self._dt_d
        c1, c2 = 1.0 / 3.0, 2.0 / 3.0
        while self.t < t_end - 1e-12:
            BJ0 = self.B_J(self.A)
            Bx, By, _ = BJ0
            cf = np.sqrt(self.cs2 + (Bx * Bx + By * By) / self.rho)
            dt = min(
                cfl / np.max((np.abs(self.vx) + cf) * idx + (np.abs(self.vy) + cf) * idy),
                dt_d,
                t_end - self.t,
            )
            s0 = (self.rho, self.vx, self.vy, self.A)
            k1 = self.rhs(*s0, BJ=BJ0)
            s1 = (s0[0] + dt * k1[0], s0[1] + dt * k1[1], s0[2] + dt * k1[2], s0[3] + dt * k1[3])
            self.bcs(*s1)
            k2 = self.rhs(*s1)
            s2 = (
                0.75 * s0[0] + 0.25 * (s1[0] + dt * k2[0]),
                0.75 * s0[1] + 0.25 * (s1[1] + dt * k2[1]),
                0.75 * s0[2] + 0.25 * (s1[2] + dt * k2[2]),
                0.75 * s0[3] + 0.25 * (s1[3] + dt * k2[3]),
            )
            self.bcs(*s2)
            k3 = self.rhs(*s2)
            s3 = (
                c1 * s0[0] + c2 * (s2[0] + dt * k3[0]),
                c1 * s0[1] + c2 * (s2[1] + dt * k3[1]),
                c1 * s0[2] + c2 * (s2[2] + dt * k3[2]),
                c1 * s0[3] + c2 * (s2[3] + dt * k3[3]),
            )
            self.bcs(*s3)
            self.rho, self.vx, self.vy, self.A = s3
            self.t += dt

    def stats(self):
        Bx, By, Jz = self.B_J(self.A)
        E_X = float(-self.eta * Jz[0, 0])
        C_E = E_X * np.sqrt(self.Lx / self.eta)
        jy = np.abs(Jz[0, :])
        jm = float(jy[0])
        idx_h = np.where(jy <= 0.5 * jm)[0]
        delta_J = (
            float(self.y[idx_h[0] - 1] + (0.5 * jm - jy[idx_h[0] - 1]) / (jy[idx_h[0]] - jy[idx_h[0] - 1] + 1e-30) * (self.y[idx_h[0]] - self.y[idx_h[0] - 1]))
            if (len(idx_h) > 0 and idx_h[0] > 0)
            else float(self.Ly)
        )
        jx = np.abs(Jz[:, 0])
        idx_lj = np.where(jx <= 0.5 * jm)[0]
        L_J = (
            float(self.x[idx_lj[0] - 1] + (0.5 * jm - jx[idx_lj[0] - 1]) / (jx[idx_lj[0]] - jx[idx_lj[0] - 1] + 1e-30) * self.dx)
            if (len(idx_lj) > 0 and idx_lj[0] > 0)
            else float(self.Lx)
        )
        diff_c = self.eta * np.abs(Jz[:, 0]) - self.vx[:, 0] * By[:, 0]
        idx_ld = np.where(diff_c <= 0.0)[0]
        L_diff = (
            float(self.x[idx_ld[0] - 1] + (-diff_c[idx_ld[0] - 1]) / (diff_c[idx_ld[0]] - diff_c[idx_ld[0] - 1] + 1e-30) * self.dx)
            if (len(idx_ld) > 0 and idx_ld[0] > 0)
            else float(self.Lx)
        )
        iu = int(np.argmax(self.vx[:, 0]))
        vo = float(self.vx[iu, 0])
        L_u = float(self.x[iu])
        j_3d = min(self.ny - 1, max(1, int(np.searchsorted(self.y, 3.0 * delta_J))))
        Bi_3d = float(Bx[0, j_3d])
        Be = float(Bx[0, -1])
        p0, pL = float(self.cs2 * self.rho[0, 0]), float(self.cs2 * self.rho[-1, 0])
        return {
            "t": self.t,
            "C_E": C_E,
            "L_J": L_J / self.Lx,
            "L_diff": L_diff / self.Lx,
            "L_u": L_u / self.Lx,
            "vo": vo,
            "Bi_3d/Be": Bi_3d / Be,
            "delta_J": delta_J,
            "cells": delta_J / (self.y[1] - self.y[0]),
            "p0": p0,
            "pL": pL,
        }


# ==============================================================================
# WORKER FUNCTIONS FOR PARALLEL EXECUTION OF ALL TABLE 2 & TABLE 3 SIMULATIONS
# ==============================================================================

def _run_petschek_and_switch(_arg):
    ts, c0 = time.time(), time.process_time()
    pet = MHD2DFV(nx=32, ny=32, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=0.0, beta_inf=1.0,
                  isothermal=False, bc_in="baty_overspec", bc_out="zero_grad", ve_baty=0.02)
    pet.init_harris(a0=0.05, eps_pert=0.0, pert_mode="none")
    Xf, Yf = pet.xf[:, None], pet.yf[None, :]
    pet.eta = (1e-2 - 1e-3) * np.exp(-(Xf / 0.1) ** 2 - (Yf / 0.1) ** 2) + 1e-3
    pet.advance_to(8.0)
    dp = pet.diagnostics()
    tb_pet = pet.theorem_B_balance()

    # Switch to strictly uniform eta=1e-3 and free open_riemann inflow at t=8 -> track decay to t=40
    pet.eta = 1e-3
    pet.bc_in = "open_riemann"
    hist = []
    for tc in (12.0, 20.0, 28.0, 40.0):
        pet.advance_to(tc)
        hist.append(pet.diagnostics())
    return ("3AB", {"pet": dp, "tb_pet": tb_pet, "hist": hist, "wall": time.time() - ts, "cpu": time.process_time() - c0})


def _run_fv_decay(job):
    key, kw, t_pts = job
    ts, c0 = time.time(), time.process_time()
    sim = MHD2DFV(**kw)
    sim.init_harris(a0=0.05, eps_pert=0.015, pert_mode="local")
    hist = []
    for tc in t_pts:
        sim.advance_to(tc)
        hist.append(sim.diagnostics())
    return (key, {"hist": hist, "wall": time.time() - ts, "cpu": time.process_time() - c0})


def _run_fv_steady(job):
    key, kw, t_end, want_tb, return_state = job
    ts, c0 = time.time(), time.process_time()
    sim = MHD2DFV(**kw)
    sim.init_harris(a0=0.05, eps_pert=0.015, pert_mode="local")
    sim.advance_to(t_end)
    d = sim.diagnostics()
    tb = sim.theorem_B_balance() if want_tb else None
    st = sim.get_state() if return_state else None
    return (key, {"diag": d, "tb": tb, "state": st, "wall": time.time() - ts, "cpu": time.process_time() - c0})


def _run_fv_branch(job):
    key, kw, state, mods, t_pts = job
    ts, c0 = time.time(), time.process_time()
    sim = MHD2DFV(**kw)
    sim.set_state(state)
    for attr, val in mods.items():
        setattr(sim, attr, val)
    t0 = sim.t
    hist = []
    for dt in t_pts:
        sim.advance_to(t0 + dt)
        hist.append(sim.diagnostics())
    return (key, {"hist": hist, "diag": hist[-1], "wall": time.time() - ts, "cpu": time.process_time() - c0})


def _run_fd_case(job):
    key, kw, t_win_start, t_end = job
    ts, c0 = time.time(), time.process_time()
    sim = MHD2DFDImpedance(**kw)
    t_pts = np.linspace(t_win_start, t_end, 5)
    snaps = []
    for tc in t_pts:
        sim.advance_to(float(tc))
        snaps.append(sim.stats())
    # Compute window-averaged statistics over [t_win_start, t_end] to filter small acoustic sloshing
    avg = {}
    for field in ("C_E", "L_J", "L_diff", "L_u", "vo", "Bi_3d/Be", "delta_J", "cells", "p0", "pL"):
        vals = [s[field] for s in snaps]
        avg[field] = float(np.mean(vals))
        avg[field + "_std"] = float(np.std(vals))
    avg["t_start"] = float(t_win_start)
    avg["t_end"] = float(t_end)
    return (key, {"avg": avg, "end": snaps[-1], "snaps": snaps, "wall": time.time() - ts, "cpu": time.process_time() - c0})


def _summarize_decay(hist, R, Gamma, label_tag):
    """Extract peak-to-final quantitative decay metrics relative to 1D diffusion & 1D slab."""
    pk = max(hist, key=lambda d: d["vo"])
    fin = hist[-1]
    ce_slab = 1.0 / (Gamma * np.sqrt(R))
    ce_1d_erf = 1.0 / np.sqrt(np.pi * max(fin["t"], 1e-6))
    return {
        "t_pk": pk["t"],
        "t_end": fin["t"],
        "CE_pk": pk["C_E"],
        "CE_end": fin["C_E"],
        "CE_ratio": fin["C_E"] / max(pk["C_E"], 1e-12),
        "CE_over_slab": fin["C_E"] / ce_slab,
        "CE_1d_erf": ce_1d_erf,
        "CE_slab": ce_slab,
        "vo_pk": pk["vo"],
        "vo_end": fin["vo"],
        "vo_ratio": fin["vo"] / max(pk["vo"], 1e-12),
        "Phi_pk": pk["PhiBy"],
        "Phi_end": fin["PhiBy"],
        "del_pk": pk["delta_J"],
        "del_end": fin["delta_J"],
        "cells_pk": pk["cells"],
        "L_J_max": max(d["L_J"] for d in hist),
        "L_diff_max": max(d["L_diff"] for d in hist),
        "L_J_end": fin["L_J"],
        "L_diff_end": fin["L_diff"],
        "Be_end": fin["Be"],
        "max_divB": max(d["max_divB"] for d in hist),
        "tag": label_tag,
    }


def run_parts_3_4_5():
    t0 = time.time()
    n_workers = min(8, int(os.environ.get("VERIFY_WORKERS", str(os.cpu_count() or 1))))
    n_workers = max(1, n_workers)
    print("=" * 84)
    print(f"PARTS 3, 4 & 5: FULL-RESOLUTION TABLE 2 (32^2-96^2) & TABLE 3 (49^2-97^2) [{n_workers} workers]")
    print("=" * 84)

    base48 = dict(nx=48, ny=48, Lx=1.0, Ly=1.0, alpha_y=3.2, eta=1e-3, nu=0.0, beta_inf=2.0,
                  isothermal=True, bc_in="open_riemann", bc_out="zero_grad", ve_prof=0.06)

    res = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        # Submit longest jobs first for optimal load balancing across <= 8 workers!
        futs = []
        # Longest FD & FV jobs
        futs.append(ex.submit(_run_fv_decay, (
            "3C-96",
            dict(nx=96, ny=96, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=1e-4, beta_inf=2.0,
                 isothermal=True, bc_in="open_riemann", bc_out="zero_grad"),
            (5.0, 10.0, 18.0, 26.0),
        )))
        futs.append(ex.submit(_run_fd_case, (
            "5B-97",
            dict(nx=97, ny=97, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=1e-4, beta=2.0),
            48.0, 58.0,
        )))
        futs.append(ex.submit(_run_fv_steady, (
            "4B-1-R2000",
            dict(nx=64, ny=80, Lx=1.0, Ly=1.0, alpha_y=3.4, eta=5e-4, nu=0.0, beta_inf=2.0,
                 isothermal=True, bc_in="open_riemann", bc_out="zero_grad", ve_prof=0.06),
            22.0, False, False,
        )))
        futs.append(ex.submit(_run_fv_steady, (
            "4C-1-Ad64",
            dict(nx=64, ny=64, Lx=1.0, Ly=1.0, alpha_y=3.2, eta=1e-3, nu=0.0, beta_inf=1.0,
                 isothermal=False, bc_in="open_riemann", bc_out="zero_grad", ve_prof=0.06),
            22.0, True, False,
        )))
        futs.append(ex.submit(_run_fv_steady, (
            "4A-2-Iso64",
            dict(nx=64, ny=64, Lx=1.0, Ly=1.0, alpha_y=3.2, eta=1e-3, nu=0.0, beta_inf=2.0,
                 isothermal=True, bc_in="open_riemann", bc_out="zero_grad", ve_prof=0.06),
            22.0, True, False,
        )))
        # Submit 4A-1 (48^2 baseline) early so its 4 continuation branches launch promptly!
        fut_4A1 = ex.submit(_run_fv_steady, ("4A-1-Iso48", base48, 22.0, False, True))

        # Remaining Table 3 (65^2 & 49^2) jobs
        futs.append(ex.submit(_run_fd_case, (
            "5A-65",
            dict(nx=65, ny=65, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=1e-4, beta=2.0),
            50.0, 65.0,
        )))
        futs.append(ex.submit(_run_fd_case, (
            "5D-R2000",
            dict(nx=65, ny=65, Lx=1.0, Ly=1.0, alpha_y=3.0, eta=5e-4, nu=5e-5, beta=2.0),
            50.0, 60.0,
        )))
        futs.append(ex.submit(_run_fd_case, (
            "5C-Pm003",
            dict(nx=65, ny=65, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=3e-5, beta=2.0),
            50.0, 60.0,
        )))
        futs.append(ex.submit(_run_fd_case, (
            "5F-G05",
            dict(nx=65, ny=65, Lx=1.0, Ly=0.5, alpha_y=2.2, eta=1e-3, nu=1e-4, beta=2.0),
            50.0, 60.0,
        )))
        futs.append(ex.submit(_run_fd_case, (
            "5G-G20",
            dict(nx=65, ny=65, Lx=1.0, Ly=2.0, alpha_y=3.1, eta=1e-3, nu=1e-4, beta=2.0),
            50.0, 60.0,
        )))
        futs.append(ex.submit(_run_fd_case, (
            "5E-noback",
            dict(nx=49, ny=49, Lx=1.0, Ly=1.0, alpha_y=2.8, eta=1e-3, nu=1e-4, beta=2.0, noback=True),
            50.0, 60.0,
        )))

        # Remaining Table 2 (48^2 & 32^2) jobs
        futs.append(ex.submit(_run_fv_decay, (
            "3C-zg48",
            dict(nx=48, ny=48, Lx=1.0, Ly=1.0, alpha_y=3.0, eta=1e-3, nu=0.0, beta_inf=2.0,
                 isothermal=True, bc_in="open_riemann", bc_out="zero_grad"),
            (5.0, 10.0, 20.0, 30.0, 40.0),
        )))
        futs.append(ex.submit(_run_fv_decay, (
            "3C-pt48",
            dict(nx=48, ny=48, Lx=1.0, Ly=1.0, alpha_y=3.0, eta=1e-3, nu=0.0, beta_inf=2.0,
                 isothermal=True, bc_in="open_riemann", bc_out="open_ptot"),
            (5.0, 10.0, 20.0, 30.0, 40.0),
        )))
        futs.append(ex.submit(_run_fv_decay, (
            "4C-3-G20",
            dict(nx=48, ny=48, Lx=1.0, Ly=2.0, alpha_y=3.2, eta=1e-3, nu=0.0, beta_inf=2.0,
                 isothermal=True, bc_in="open_riemann", bc_out="zero_grad", ve_prof=0.06),
            (10.0, 18.0, 28.0, 40.0),
        )))
        futs.append(ex.submit(_run_fv_steady, (
            "4B-4-ve25",
            dict(**{**base48, "ve_prof": 0.25}),
            22.0, False, False,
        )))
        futs.append(ex.submit(_run_fv_steady, (
            "4C-2-G05",
            dict(**{**base48, "Ly": 0.5, "alpha_y": 2.5}),
            20.0, False, False,
        )))
        futs.append(ex.submit(_run_petschek_and_switch, None))

        # Wait for 4A-1 baseline, then launch its 4 branches immediately into the pool
        k_base, val_base = fut_4A1.result()
        res[k_base] = val_base
        st48 = val_base["state"]
        futs.append(ex.submit(_run_fv_branch, ("4B-2-Pm01", base48, st48, {"nu": 1e-4}, (10.0,))))
        futs.append(ex.submit(_run_fv_branch, ("4B-3-Pm03", base48, st48, {"nu": 3e-4}, (10.0,))))
        futs.append(ex.submit(_run_fv_branch, ("4D-1-ptot", base48, st48, {"bc_out": "open_ptot"}, (10.0, 20.0, 30.0, 40.0))))
        futs.append(ex.submit(_run_fv_branch, ("4D-2-rel", base48, st48, {"t_turnoff": 0.0}, (10.0, 20.0, 30.0))))

        for f in futs:
            k, v = f.result()
            res[k] = v

    # ---- PART 3 REPORT & ASSERTIONS ----
    print("\n--- PART 3: PETSCHEK BENCHMARK, CONVERGING-INFLOW THEOREM B, AND OPEN-BC DECAY ---")
    dp = res["3AB"]["pet"]
    tb_p = res["3AB"]["tb_pet"]
    print(f"  3A Petschek (Baty 2006, 32^2, t=8): Me={dp['Me_E']:.4f} vo={dp['vo']:.3f} Bi/Be={dp['Bi_3d/Be']:.3f} L_df={dp['L_diff']:.3f} divB={dp['max_divB']:.1e}")
    print(f"     Theorem B (converging inflow, {tb_p['n_conv']}/32 cells dvx/dx<0): LHS={tb_p['lhs_face']:+.5f} vs corrected RHS={tb_p['rhs_disc']:+.5f} (diff={tb_p['diff_disc']:.2e})")
    print(f"     I_inert(conv)={tb_p['I_inert_conv']:+.5e} (>0!), I_inert(div)={tb_p['I_inert_div']:+.5e}, I_inert(tot)={tb_p['I_inert']:+.5e}, I_mag={tb_p['I_mag']:+.5f}, err(+0.5*By(Le,Ly)^2)={tb_p['t_byL_err']:+.5f}")
    assert dp["max_divB"] < 1e-11
    assert 0.025 < dp["Me_E"] < 0.12 and dp["vo"] > 0.75 and dp["Bi_3d/Be"] < 0.88 and dp["L_diff"] < 0.25
    assert tb_p["I_inert_conv"] > 0.0 and tb_p["I_inert"] < 0.0 and tb_p["diff_disc"] < 1e-3

    # Decay summary for 3B, 3C-zg48, 3C-96, 3C-pt48
    h3b = [dp] + res["3AB"]["hist"]
    dec_3b = _summarize_decay(h3b, 1000.0, 1.0, "3B Petschek->uniform (32^2, t=8->40)")
    dec_zg48 = _summarize_decay(res["3C-zg48"]["hist"], 1000.0, 1.0, "3C-i  open/zero_grad (48^2, nu=0, t=0->40)")
    dec_96 = _summarize_decay(res["3C-96"]["hist"], 1000.0, 1.0, "3C-hi open/zero_grad (96^2, Pm=0.1, t=0->26)")
    dec_pt48 = _summarize_decay(res["3C-pt48"]["hist"], 1000.0, 1.0, "3C-ii open/open_ptot (48^2, nu=0, t=0->40)")

    for dec in (dec_3b, dec_zg48, dec_96, dec_pt48):
        print(
            f"  {dec['tag']:44s}: t={dec['t_pk']:.0f}->{dec['t_end']:.0f} | "
            f"C_E={dec['CE_pk']:.3f}->{dec['CE_end']:.3f} ({100*dec['CE_ratio']:.1f}%, 1D-erf={dec['CE_1d_erf']:.3f}, {dec['CE_over_slab']:.1f}x slab) | "
            f"vo={dec['vo_pk']:.3f}->{dec['vo_end']:.3f} ({100*dec['vo_ratio']:.1f}%) | "
            f"Phi={dec['Phi_pk']:+.4f}->{dec['Phi_end']:+.4f} | del={dec['del_pk']:.3f}({dec['cells_pk']:.1f}c)->{dec['del_end']:.3f} | "
            f"max(L_J,L_df)=({dec['L_J_max']:.3f},{dec['L_diff_max']:.3f}) Be={dec['Be_end']:.3f} divB={dec['max_divB']:.1e}"
        )
        assert dec["max_divB"] < 1e-11
        assert dec["L_J_max"] > 0.99 and dec["L_diff_max"] > 0.99
        assert dec["vo_end"] < 0.08 * max(dec["vo_pk"], 1.0) + 0.05
        assert dec["CE_end"] < 0.30 * dec["CE_pk"] and dec["del_end"] > 2.5 * dec["del_pk"]
    assert dec_zg48["Phi_end"] <= 0.0 and dec_96["Phi_end"] <= 0.0 and dec_pt48["Phi_end"] <= 0.0

    # ---- PART 4 REPORT & ASSERTIONS (TABLE 2 REGIME A) ----
    print("\n--- PART 4: REGIME A FULL-RESOLUTION TABLE 2 SWEEP & CORRECTED THEOREM B ---")
    d48 = res["4A-1-Iso48"]["diag"]
    d64 = res["4A-2-Iso64"]["diag"]
    tb64 = res["4A-2-Iso64"]["tb"]
    dr2 = res["4B-1-R2000"]["diag"]
    dpm1 = res["4B-2-Pm01"]["diag"]
    dpm3 = res["4B-3-Pm03"]["diag"]
    dve25 = res["4B-4-ve25"]["diag"]
    dad64 = res["4C-1-Ad64"]["diag"]
    tbad64 = res["4C-1-Ad64"]["tb"]
    dg05 = res["4C-2-G05"]["diag"]

    steady_rows = [
        ("4A-1 Baseline iso b=2 (48^2, R=1000, nu=0)", d48),
        ("4A-2 High-res iso b=2 (64^2, R=1000, nu=0)", d64),
        ("4B-1 R-scaling iso b=2 (64x80, R=2000, nu=0)", dr2),
        ("4B-2 Viscosity Pm=0.1 (48^2, R=1000)", dpm1),
        ("4B-3 Viscosity Pm=0.3 (48^2, R=1000)", dpm3),
        ("4B-4 Strong drive ve=0.25 (48^2, R=1000, nu=0)", dve25),
        ("4C-1 Adiabatic g=5/3 b=1 (64^2, R=1000, nu=0)", dad64),
        ("4C-2 Flat box Gamma=0.5 (48^2, R=1000, nu=0)", dg05),
    ]
    for lbl, d in steady_rows:
        print(
            f"  {lbl:46s}: C_E={d['C_E']:.4f} C_v={d['C_v']:.4f} L_J={d['L_J']:.3f} L_df={d['L_diff']:.3f} L_u={d['L_u']:.3f} "
            f"vo={d['vo']:.3f} BiM={d['Bi_max/Be']:.3f} del={d['delta_J']:.4f}({d['cells']:.1f}c) "
            f"p0={d['p0']:.3f}>pL={d['pL']:.3f} momX={d['mom_x_res']:.2e} divB={d['max_divB']:.1e}"
        )
        assert d["max_divB"] < 1e-11
        assert d["L_J"] > 0.99 and d["L_diff"] > 0.99 and d["p0"] > d["pL"]

    # Grid convergence, resolution (>10 cells), R-scaling, Pm monotonicity
    grid_diff = abs(d64["C_E"] - d48["C_E"]) / d64["C_E"]
    del_ratio = dr2["delta_J"] / d64["delta_J"]
    print(f"  Grid conv 48^2->64^2: {100*grid_diff:.2f}% (< 2%); cells: 64^2 iso={d64['cells']:.1f}, 64x80 R=2000={dr2['cells']:.1f}, 64^2 ad={dad64['cells']:.1f} (all > 10)")
    print(f"  R-scaling 1000->2000: C_E {d64['C_E']:.4f}->{dr2['C_E']:.4f}, C_v {d64['C_v']:.4f}->{dr2['C_v']:.4f}, del_ratio={del_ratio:.4f} (vs 2^-1/2=0.7071)")
    print(f"  Pm->0 monotonicity  : Pm=0.3 ({dpm3['C_E']:.4f}) -> Pm=0.1 ({dpm1['C_E']:.4f}) -> Pm=0 ({d48['C_E']:.4f})")
    assert grid_diff < 0.02
    assert d64["cells"] > 10.0 and dr2["cells"] > 10.0 and dad64["cells"] > 10.0
    assert abs(del_ratio - 1.0 / np.sqrt(2.0)) < 0.03
    assert dpm3["C_E"] > dpm1["C_E"] > d48["C_E"]
    assert dg05["C_E"] > d48["C_E"] and dve25["C_E"] > d48["C_E"]

    # Corrected Theorem B quantitative check on 64^2 isothermal and 64^2 adiabatic
    for tag, tb in [("64^2 iso b=2", tb64), ("64^2 ad  b=1", tbad64)]:
        print(
            f"  Theorem B ({tag}): LHS={tb['lhs_face']:+.6f} vs RHS_disc={tb['rhs_disc']:+.6f} (diff={tb['diff_disc']:.2e}), "
            f"RHS_prim={tb['rhs_prim_full']:+.6f} (diff={tb['diff_prim']:.2e}), old_buggy={tb['rhs_old_buggy']:+.6f} "
            f"[dPtop={tb['dPtop']:+.5f}, I_inert={tb['I_inert']:+.2e}, I_mag={tb['I_mag']:+.5f}, -dTxyL={tb['neg_dTxyL']:+.5f}, "
            f"-0.5By(Le,0)^2={tb['t_by0']:+.5f}, err(+0.5By(Le,Ly)^2)={tb['t_byL_err']:+.5f}]"
        )
        assert tb["diff_disc"] < 1e-4 and tb["diff_prim"] < 5e-4
        assert tb["t_byL_err"] > 10.0 * tb["diff_prim"]  # double-counting error is >> exact residual

    # Decay & BC-sensitivity cases in Part 4:
    #   4C-3 Tall box Gamma=2.0 (collapses), 4D-2 Inflow release (collapses),
    #   4D-1 Outflow switch zero_grad->open_ptot (drops sharply into unsteady shortened low-rate regime)
    dec_g20 = _summarize_decay(res["4C-3-G20"]["hist"], 1000.0, 2.0, "4C-3 Tall box Gamma=2.0 (48^2, t=0->40)")
    dec_rel = _summarize_decay([d48] + res["4D-2-rel"]["hist"], 1000.0, 1.0, "4D-2 Inflow release ve->0 (48^2, +30)")
    for dec, hist_raw in [
        (dec_g20, res["4C-3-G20"]["hist"]),
        (dec_rel, res["4D-2-rel"]["hist"]),
    ]:
        print(
            f"  {dec['tag']:44s}: t={dec['t_pk']:.0f}->{dec['t_end']:.0f} | "
            f"C_E={dec['CE_pk']:.3f}->{dec['CE_end']:.3f} ({100*dec['CE_ratio']:.1f}%, {dec['CE_over_slab']:.1f}x slab) | "
            f"vo={dec['vo_pk']:.3f}->{dec['vo_end']:.3f} ({100*dec['vo_ratio']:.1f}%) | "
            f"Phi={dec['Phi_pk']:+.4f}->{dec['Phi_end']:+.4f} | del={dec['del_pk']:.3f}->{dec['del_end']:.3f} | Be={dec['Be_end']:.3f}"
        )
        assert dec["max_divB"] < 1e-11
        assert dec["CE_end"] < 0.25 * dec["CE_pk"] and dec["vo_end"] < 0.10 * dec["vo_pk"]
        assert hist_raw[-1]["C_E"] < hist_raw[-2]["C_E"] < hist_raw[0]["C_E"]

    h_pt = res["4D-1-ptot"]["hist"]
    pt_min = min(h_pt, key=lambda d: d["C_E"])
    pt_end = h_pt[-1]
    print(
        f"  4D-1 Outflow switch zg->ptot (48^2, +40)    : t={d48['t']:.0f}->{pt_min['t']:.0f}(trough)->{pt_end['t']:.0f} | "
        f"C_E={d48['C_E']:.3f}->{pt_min['C_E']:.3f}->{pt_end['C_E']:.3f} | "
        f"vo={d48['vo']:.3f}->{pt_min['vo']:.3f}->{pt_end['vo']:.3f} | "
        f"L_J={d48['L_J']:.3f}->{pt_min['L_J']:.3f}->{pt_end['L_J']:.3f} | Phi={d48['PhiBy']:+.4f}->{pt_end['PhiBy']:+.4f} (O(1) outflow-BC shift!)"
    )
    assert pt_min["C_E"] < 0.30 * d48["C_E"] and pt_end["C_E"] < 0.50 * d48["C_E"]
    assert pt_end["L_J"] < 0.65 and pt_end["vo"] < 0.55 * d48["vo"] and pt_end["max_divB"] < 1e-11

    # ---- PART 5 REPORT & ASSERTIONS (ALL 7 ROWS OF TABLE 3) ----
    print("\n--- PART 5: PARTIAL-IMPEDANCE CENTERED-FD OUTFLOW (ALL 7 ROWS OF TABLE 3, 49^2-97^2) ---")
    t3_order = [
        ("5A-65",     "5A Baseline       (65^2, R=1000, Pm=0.10, G=1.0)"),
        ("5B-97",     "5B High-res       (97^2, R=1000, Pm=0.10, G=1.0)"),
        ("5C-Pm003",  "5C Low viscosity  (65^2, R=1000, Pm=0.03, G=1.0)"),
        ("5D-R2000",  "5D R-scaling      (65^2, R=2000, Pm=0.10, G=1.0)"),
        ("5E-noback", "5E No-backflow    (49^2, R=1000, Pm=0.10, G=1.0)"),
        ("5F-G05",    "5F Flat box       (65^2, R=1000, Pm=0.10, G=0.5)"),
        ("5G-G20",    "5G Tall box       (65^2, R=1000, Pm=0.10, G=2.0)"),
    ]
    for key, lbl in t3_order:
        a = res[key]["avg"]
        print(
            f"  {lbl:49s} t=[{a['t_start']:.0f},{a['t_end']:.0f}]: "
            f"C_E={a['C_E']:.4f}+/-{a['C_E_std']:.4f} "
            f"L_J={a['L_J']:.3f} L_df={a['L_diff']:.3f} L_u={a['L_u']:.3f} vo={a['vo']:.3f} "
            f"Bi(3d)/Be={a['Bi_3d/Be']:.3f} del={a['delta_J']:.4f}({a['cells']:.1f}c) p0={a['p0']:.3f}<pL={a['pL']:.3f}"
        )
        assert 0.45 < a["C_E"] < 0.85 and 0.55 < a["L_J"] < 0.92 and a["p0"] < a["pL"]

    a65 = res["5A-65"]["avg"]
    a97 = res["5B-97"]["avg"]
    anb = res["5E-noback"]["avg"]
    ag05 = res["5F-G05"]["avg"]
    ag20 = res["5G-G20"]["avg"]
    assert abs(a97["C_E"] - a65["C_E"]) / a97["C_E"] < 0.05
    assert ag05["C_E"] > a65["C_E"] > ag20["C_E"]
    assert anb["L_J"] > a65["L_J"]
    assert abs(ag20["C_E"] - a65["C_E"]) / a65["C_E"] < 0.08  # tall-box saturation
    tot_cpu = sum(v.get("cpu", 0.0) for v in res.values())
    max_cpu = max(v.get("cpu", 0.0) for v in res.values())
    print(f"  [Parts 3, 4 & 5 PASSED in {time.time() - t0:.2f}s wall time | sum_worker_CPU={tot_cpu:.1f}s, max_job_CPU={max_cpu:.1f}s]\n")


if __name__ == "__main__":
    t_all = time.time()
    run_part1()
    run_part2()
    run_parts_3_4_5()
    print("=" * 84)
    print(f"ALL PC-004821 VERIFICATION CHECKS PASSED in {time.time() - t_all:.2f}s!")
    print("=" * 84)
    sys.exit(0)
