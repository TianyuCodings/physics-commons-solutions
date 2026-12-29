#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-002332:
Superfluid coherence of two-dimensional repulsive tilted-dipole Bose stripe crystals.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no numba).
Reproduces every analytical bound, published-data audit, exact RG scaling dimension,
exact Leggett-Bragg elliptic bound, and continuum 1D dipolar Bose PIMC result reported
in SOLUTION.md.
"""

import math
import time
from multiprocessing import Pool
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import ellipe, ellipk, ellipkm1, k0, k1, zeta


# =============================================================================
# Core Exact Mathematical Functions
# =============================================================================

def f_1d(gamma):
    """Exact 1D Galilean / Luttinger-liquid winding-number scaling function:
       f_1D(gamma) = gamma * sum_W W^2 exp(-gamma W^2 / 2) / sum_W exp(-gamma W^2 / 2).
    """
    W = np.arange(-50, 51, dtype=np.float64)
    g = np.atleast_1d(np.asarray(gamma, dtype=np.float64))
    out = np.empty_like(g)
    for idx, gv in enumerate(g):
        if gv < 1e-8:
            out[idx] = 1.0
        elif gv > 200.0:
            out[idx] = 0.0
        else:
            p = np.exp(-0.5 * gv * W * W)
            out[idx] = gv * np.sum(W * W * p) / np.sum(p)
    return float(out[0]) if np.ndim(gamma) == 0 else out


def leggett_bragg_exact(C1):
    """
    Exact universal model-free Leggett upper bound over ALL nonnegative periodic
    density profiles rho(y) >= 0 with mean 1 and fundamental Fourier amplitude
    C1 = (1/d_y) int_0^{d_y} (rho(y)/n) cos(G y) dy = sqrt(S_Bragg(0, G) / N):
       f_{s,max}^{Leggett}(C1) = pi^2 / (4 K(m) E(m)),
       C1(m) = (2 - m)/m - (2/m) E(m)/K(m),   m in (0, 1).
    Parameterized via u = -ln(1 - m) > 0 using ellipkm1 for full precision up to C1 -> 1.
    """
    if C1 <= 0.0:
        return 1.0, 0.0
    def K_of_u(u):
        m1 = math.exp(-u)
        return float(ellipkm1(m1)) if u > 2.0 else float(ellipk(1.0 - m1))
    def E_of_u(u):
        m1 = math.exp(-u)
        return float(ellipe(1.0 - m1))
    def C1_of_u(u):
        m = -math.expm1(-u)
        K = K_of_u(u)
        E = E_of_u(u)
        return (2.0 - m) / m - (2.0 / m) * (E / K)
    u_star = brentq(lambda u: C1_of_u(u) - C1, 1e-12, 80.0, xtol=1e-14, rtol=1e-14)
    K = K_of_u(u_star)
    E = E_of_u(u_star)
    m_star = -math.expm1(-u_star)
    return (math.pi ** 2) / (4.0 * K * E), m_star


def leggett_wrapped_gaussian(C1):
    """Leggett upper bound for a wrapped Gaussian density profile with <cos(phi)> = C1."""
    sig2 = -2.0 * math.log(C1)
    phi = np.linspace(0.0, 2.0 * math.pi, 4000, endpoint=False)
    ks = np.arange(-6, 7)
    rg = np.sum(np.exp(-0.5 * ((phi[:, None] - 2.0 * math.pi * ks[None, :]) ** 2) / sig2), axis=1)
    rg /= np.mean(rg)
    return float(1.0 / np.mean(1.0 / rg))


def dipolar_fourier_kernel_exact(kx, y, alpha):
    """Exact 1D Fourier transform v_hat(kx, y) = int_{-inf}^{inf} V(x, y) cos(kx x) dx (y != 0)."""
    ay = abs(y)
    c2 = math.cos(alpha) ** 2
    s2 = math.sin(alpha) ** 2
    if kx == 0.0:
        return 2.0 * c2 / (ay * ay)
    ak = abs(kx)
    return 2.0 * ak * c2 * float(k1(ak * ay)) / ay + 2.0 * s2 * (ak * ak) * float(k0(ak * ay))


# =============================================================================
# Suite 2 Helper: Exact Pure-NumPy 1D Continuum Dipolar Bose PIMC
# =============================================================================

def _pair_V_1d(dx, L, g, M_img=8):
    """Exact periodic 1D dipolar potential V_1D(x) = g / |x|^3 with analytic Hurwitz tail."""
    dx = dx - L * np.floor(dx / L + 0.5)
    ms = np.arange(-M_img, M_img + 1, dtype=np.float64)
    d = np.maximum(np.abs(dx[..., None] + ms * L), 1e-12)
    v = np.sum(1.0 / (d * d * d), axis=-1)
    v += 1.0 / ((L ** 3) * ((M_img + 0.5) ** 2))
    return g * v


def _run_1d_dipolar_pimc_worker(args):
    """
    Exact continuous-space 1D dipolar Bose PIMC on a ring of circumference L = N / n_l
    with V_1D(x) = (1 - 3 sin^2(alpha)) / |x|^3.
    Because V_1D(x) ~ |x|^{-3} prevents worldline crossings, all bosonic permutations are
    cyclic shifts s in Z with exact total winding W = s. The global winding update
    s -> s +/- 1 with uniform imaginary-time shear x_j(t) -> x_j(t) +/- (t/M)(L/N) leaves
    all pair separations identically invariant (dV === 0) and satisfies exact detailed balance.
    """
    label, N, n_l, T, alpha, M, B, n_therm, n_meas, seed = args
    rng = np.random.default_rng(seed)
    L = N / n_l
    g = 1.0 - 3.0 * (math.sin(alpha) ** 2)
    beta = 1.0 / T
    tau = beta / M

    x = np.empty((B, M, N), dtype=np.float64)
    for j in range(N):
        x[:, :, j] = (j + 0.5) * L / N
    s_wind = np.zeros(B, dtype=np.int64)

    mb_max = min(8, M // 2)
    dx_shift = L / N
    b_i = np.arange(B)
    b_i2 = b_i[:, None]
    j_arange = np.arange(N)[None, :]
    t_ramp = (np.arange(M, dtype=np.float64) / M)[None, :, None]

    def boundary_target(x0, s_arr):
        j_idx = j_arange + s_arr[:, None]
        wraps = np.floor_divide(j_idx, N)
        j_mod = np.remainder(j_idx, N)
        return x0[b_i2, j_mod] + wraps * L

    W2_samples = []
    acc_w = 0
    att_w = 0

    for step in range(n_therm + n_meas):
        # 1. Global cyclic winding shift s -> s +/- 1 (dV === 0 identically)
        for _ in range(4):
            ds = rng.choice(np.array([-1, 1], dtype=np.int64), size=B)
            s_new = s_wind + ds
            d_int_old = x[:, 1:, :] - x[:, :-1, :]
            d_int_new = d_int_old + (ds * (L / (M * N)))[:, None, None]
            tgt_old = boundary_target(x[:, 0, :], s_wind)
            tgt_new = boundary_target(x[:, 0, :], s_new)
            d_bnd_old = tgt_old - x[:, M - 1, :]
            d_bnd_new = tgt_new - (x[:, M - 1, :] + ((M - 1.0) / M) * (ds * dx_shift)[:, None])
            dK = (np.sum(d_int_new * d_int_new - d_int_old * d_int_old, axis=(1, 2)) +
                  np.sum(d_bnd_new * d_bnd_new - d_bnd_old * d_bnd_old, axis=1)) / (2.0 * tau)
            acc = (dK <= 0.0) | (rng.random(B) < np.exp(-np.clip(dK, -50.0, 50.0)))
            acc_w += int(np.sum(acc))
            att_w += B
            if np.any(acc):
                s_wind[acc] = s_new[acc]
                x[acc] += t_ramp * (ds[acc] * dx_shift)[:, None, None]

        # 2. Staging Brownian-bridge moves for interior segments
        for j in range(N):
            mb = int(rng.integers(2, mb_max + 1))
            t_s = int(rng.integers(0, M - mb + 1))
            t_e = t_s + mb
            x_start = x[:, t_s, j].copy()
            x_end = x[:, t_e, j].copy() if t_e < M else boundary_target(x[:, 0, :], s_wind)[:, j]
            dx_end = x_end - x_start
            ux = np.zeros(B)
            new_xs = np.empty((B, mb - 1))
            for k in range(1, mb):
                rem = mb - k
                frac = 1.0 / (rem + 1.0)
                sig = math.sqrt(tau * rem * frac)
                ux = ux + (dx_end - ux) * frac + sig * rng.normal(size=B)
                new_xs[:, k - 1] = x_start + ux
            int_ts = list(range(t_s + 1, t_e))
            others = np.arange(N) != j
            sub = x[:, int_ts]
            ox = sub[:, :, others]
            old_x = sub[:, :, j][:, :, None]
            dV = np.sum(_pair_V_1d(new_xs[:, :, None] - ox, L, g) -
                        _pair_V_1d(old_x - ox, L, g), axis=(1, 2))
            dU = tau * dV
            acc = (dU <= 0.0) | (rng.random(B) < np.exp(-np.clip(dU, -50.0, 50.0)))
            if np.any(acc):
                for ki, tsl in enumerate(int_ts):
                    x[acc, tsl, j] = new_xs[acc, ki]

        # 3. Single-bead thermalization on slice t = 0 (respecting cyclic wrap)
        for j in range(N):
            dx0 = rng.normal(0.0, math.sqrt(tau), size=B)
            old_x0 = x[:, 0, j]
            new_x0 = old_x0 + dx0
            jp = (j - s_wind) % N
            wraps_p = np.floor_divide(jp + s_wind, N)
            xp_prev = x[b_i, M - 1, jp]
            old_d1 = x[:, 1, j] - old_x0
            new_d1 = x[:, 1, j] - new_x0
            old_dm = (old_x0 + wraps_p * L) - xp_prev
            new_dm = (new_x0 + wraps_p * L) - xp_prev
            dK = ((new_d1 * new_d1 - old_d1 * old_d1) +
                  (new_dm * new_dm - old_dm * old_dm)) / (2.0 * tau)
            others = np.arange(N) != j
            ox0 = x[:, 0, others]
            dV = np.sum(_pair_V_1d(new_x0[:, None] - ox0, L, g) -
                        _pair_V_1d(old_x0[:, None] - ox0, L, g), axis=1)
            dU = dK + tau * dV
            acc = (dU <= 0.0) | (rng.random(B) < np.exp(-np.clip(dU, -50.0, 50.0)))
            if np.any(acc):
                x[acc, 0, j] = new_x0[acc]

        if step >= n_therm:
            W2_samples.append(s_wind.astype(np.float64) ** 2)

    W2_arr = np.array(W2_samples)
    gamma = T * L / n_l
    rhos_rep = gamma * np.mean(W2_arr, axis=0)
    mean_rs = float(np.mean(rhos_rep))
    sem_rs = float(np.std(rhos_rep, ddof=1) / math.sqrt(B))
    return label, gamma, mean_rs, sem_rs, acc_w / att_w


# =============================================================================
# Suite 3 Helper: Exact 2D Canonical Free Bosons via Landsberg Recursion
# =============================================================================

def exact_2d_free_bosons_torus(N, Lx, Ly, T, n_k=14):
    """
    Exact canonical partition function Z_N(phi_x, phi_y) and exact superfluid stiffnesses
    rho_s^x/n, rho_s^y/n via Landsberg recursion and centered finite difference of -T ln Z_N.
    """
    beta = 1.0 / T
    kx = (2.0 * math.pi / Lx) * np.arange(-n_k, n_k + 1)
    ky = (2.0 * math.pi / Ly) * np.arange(-n_k, n_k + 1)
    KX, KY = np.meshgrid(kx, ky, indexing='ij')

    def log_Z(phix, phiy):
        E = 0.5 * ((KX - phix / Lx) ** 2 + (KY - phiy / Ly) ** 2)
        E0 = float(np.min(E))
        E_s = E - E0
        z1 = np.empty(N + 1, dtype=np.float64)
        for l in range(1, N + 1):
            z1[l] = float(np.sum(np.exp(-l * beta * E_s)))
        Z = np.zeros(N + 1, dtype=np.float64)
        Z[0] = 1.0
        for m in range(1, N + 1):
            Z[m] = sum(z1[l] * Z[m - l] for l in range(1, m + 1)) / m
        return math.log(Z[N]) - N * beta * E0

    dphi = 1e-3
    lZ0 = log_Z(0.0, 0.0)
    d2x = (log_Z(dphi, 0.0) + log_Z(-dphi, 0.0) - 2.0 * lZ0) / (dphi * dphi)
    d2y = (log_Z(0.0, dphi) + log_Z(0.0, -dphi) - 2.0 * lZ0) / (dphi * dphi)
    # rho_s^x / n = (L_x / L_y) * (1/n) * (-T d^2 ln Z / d phi_x^2) = -(T L_x^2 / N) d^2 ln Z / d phi_x^2
    rhos_x = -(T * Lx * Lx / N) * d2x
    rhos_y = -(T * Ly * Ly / N) * d2y
    return rhos_x, rhos_y


# =============================================================================
# Suite 5 Helper: Classical Madelung Lattice & SLL RG
# =============================================================================

def classical_madelung_energy(alpha, r):
    """
    Exact Madelung energy per particle (in units of n^{3/2}) for a centered-rectangular
    (deformed triangular) Bravais lattice with row aspect ratio r = d_y / d_x (n = 1 =>
    d_x = 1/sqrt(r), d_y = sqrt(r)), evaluated to ~1e-15 accuracy via exact Poisson
    summation using the 1D Fourier Bessel kernel v_hat(kx, y):
      E_cl/n^{3/2} = zeta(3)(1 - 3 sin^2(alpha)) r^{3/2}
                     + (pi^2 cos^2(alpha)) / (3 sqrt(r))
                     + (2 / d_x) sum_{k=1}^8 sum_{p=1}^8 (-1)^{k*p} v_hat(2*pi*p/d_x, k*d_y).
    """
    dx = 1.0 / math.sqrt(r)
    dy = math.sqrt(r)
    e0 = float(zeta(3)) * (1.0 - 3.0 * (math.sin(alpha) ** 2)) * (r ** 1.5)
    e_k0 = (math.pi ** 2) * (math.cos(alpha) ** 2) / (3.0 * math.sqrt(r))
    e_osc = 0.0
    for k in range(1, 9):
        yk = k * dy
        for p in range(1, 9):
            kx = 2.0 * math.pi * p / dx
            if kx * yk > 45.0:
                break
            sgn = -1.0 if ((k * p) & 1) else 1.0
            e_osc += sgn * dipolar_fourier_kernel_exact(kx, yk, alpha)
    return e0 + e_k0 + (2.0 / dx) * e_osc


def run_all_suites():
    t_start = time.time()
    print("=" * 78)
    print("PC-002332 VERIFICATION SUITE (stdlib + numpy + scipy ONLY, strictly offline)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SUITE 1: Exact Anisotropic BKT Invariance & Refutation of BMB (2019) Tc
    # -------------------------------------------------------------------------
    print("\n[SUITE 1] Exact Anisotropic BKT Invariance & Upper Bounds on BMB (2017, 2019)")
    bmb_2017 = [
        ("A", 512, 0.50, 1.06, 0.610, 0.080),
        ("B", 512, 0.53, 0.99, 0.260, 0.030),
        ("C", 512, 0.55, 0.92, 0.140, 0.020),
        ("D", 512, 0.57, 0.95, 0.043, 0.004),
        ("E", 512, 0.60, 0.95, 0.027, 0.003),
        ("F", 400, 0.50, 1.07, 1.040, 0.080),
        ("G", 400, 0.55, 1.001, 0.260, 0.030),
        ("H", 400, 0.60, 1.07, 0.028, 0.003),
        ("I", 256, 0.55, 1.03, 1.080, 0.080),
        ("J", 256, 0.60, 1.00, 0.080, 0.006),
        ("K", 128, 0.60, 0.97, 0.930, 0.070),
    ]
    print(f"  {'Pt':>2s} {'n':>4s} {'theta':>5s} {'rx(0)':>6s} {'ry(0)':>6s} "
          f"{'sqrt(rx*ry)':>11s} {'T_BKT^max/n':>12s}")
    tc_bounds = {}
    for lbl, n, th, rx, ry, _ in bmb_2017:
        geom = math.sqrt(min(rx, 1.0) * min(ry, 1.0))
        tc_max = 0.5 * math.pi * geom
        tc_bounds[lbl] = tc_max
        print(f"  {lbl:>2s} {n:4d} {th:5.2f} {rx:6.3f} {ry:6.3f} {geom:11.4f} {tc_max:12.4f}")

    tc_J_t0 = tc_bounds["J"]
    tc_J_finT = 0.5 * math.pi * math.sqrt(0.62 * 0.05)
    ry_req_J = (2.0 * 0.49 / math.pi) ** 2
    print(f"\n  Point J (n=256, theta=0.60) audit of BMB (2019) claimed Tc/n = 0.49(4):")
    print(f"    BMB(2017) T=0 bound (rx<=1, ry=0.080): T_BKT/n <= {tc_J_t0:.4f} (< 0.49!)")
    print(f"    BMB(2019) Tc bound (ry<0.05, rx<=0.62): T_BKT/n <  {tc_J_finT:.4f} (<< 0.49!)")
    print(f"    Minimum ry(Tc^-)/n required for Tc/n=0.49 (with rx<=1): {ry_req_J:.4f} (> 0.080!)")
    assert abs(tc_J_t0 - 0.444288) < 1e-4
    assert abs(tc_J_finT - 0.276572) < 1e-4
    assert ry_req_J > 0.080
    assert tc_J_finT < 0.49 - 4 * 0.04  # more than 5 sigma below BMB's 0.49(4)

    # -------------------------------------------------------------------------
    # SUITE 2: Exact 1D Galilean Winding Function, BMB Fig. 4 pi-Error,
    #          Spurious Uncoupled-1D Crossing & Exact 1D Dipolar Bose PIMC
    # -------------------------------------------------------------------------
    print("\n[SUITE 2] Exact 1D Galilean Winding, BMB Fig. 4 pi-Error & 1D Dipolar Bose PIMC")
    # 2a. Jacobi modular duality f_1D(gamma) + f_1D(4 pi^2 / gamma) = 1
    max_dual_err = 0.0
    for gam in [0.5, 1.0, 2.5, 4.5, 6.2831853, 12.0, 25.0]:
        err = abs(f_1d(gam) + f_1d(4.0 * math.pi * math.pi / gam) - 1.0)
        max_dual_err = max(max_dual_err, err)
    print(f"  Jacobi duality max |f_1D(g) + f_1D(4*pi^2/g) - 1| = {max_dual_err:.2e}")
    assert max_dual_err < 1e-13

    # 2b. Exact verification of BMB (2019) Fig. 4 (scaling_1D.eps) factor-of-pi plotting error
    # Coordinates extracted directly from 1912.04279/graphs/scaling_1D.eps black 1D-LL curve
    bmb_fig4_eps = [
        (0.996, 0.9541),
        (2.004, 0.4980),
        (3.000, 0.1663),
        (3.996, 0.0472),
    ]
    print("  Audit of BMB (2019) Fig. 4 (scaling_1D.eps) plotted '1D-LL' curve:")
    print(f"    {'gamma':>6s} | {'BMB EPS plot':>12s} | {'f_1D(pi*gamma)':>14s} | {'True f_1D(gamma)':>16s} | {'|plot - f(pi*g)|':>16s}")
    for gv, y_eps in bmb_fig4_eps:
        fpig = f_1d(math.pi * gv)
        fg = f_1d(gv)
        diff = abs(y_eps - fpig)
        print(f"    {gv:6.3f} | {y_eps:12.4f} | {fpig:14.4f} | {fg:16.4f} | {diff:16.4e}")
        assert diff < 5e-4

    # 2c. Spurious BKT crossing of completely uncoupled 1D stripes (rho_s^y === 0)
    N_bmb = np.array([40.0, 77.0, 135.0, 198.0])
    p_bmb = np.array([5.0, 7.0, 9.0, 11.0])
    Tc_bmb = np.array([0.7343, 0.6770, 0.6460, 0.5961])
    t_uncoupled = np.array([
        brentq(lambda t: 0.5 * f_1d(pv * t) - (2.0 / math.pi) * t, 0.05, 1.5)
        for pv in p_bmb
    ])
    x_ln2 = 1.0 / (np.log(np.sqrt(N_bmb)) ** 2)
    slope_u, intercept_u = np.polyfit(x_ln2, t_uncoupled, 1)
    slope_b, intercept_b = np.polyfit(x_ln2, Tc_bmb, 1)
    print("\n  Uncoupled 1D stripes (rho_s^y=0) arithmetic-mean crossing 0.5*f_1D(p*t) = (2/pi)*t:")
    for Nv, pv, tu, tb in zip(N_bmb, p_bmb, t_uncoupled, Tc_bmb):
        print(f"    N={int(Nv):3d} (p={int(pv):2d}): uncoupled t*={tu:.4f} vs BMB Tc(L)/n={tb:.4f}")
    print(f"    1/ln^2(sqrt(N)) extrapolation of PURE UNCOUPLED 1D stripes: fake T_c(inf)/n = {intercept_u:.4f} (true = 0!)")
    print(f"    1/ln^2(sqrt(N)) extrapolation of BMB(2019) Fig. 3 data    : T_c(inf)/n      = {intercept_b:.4f}")
    assert intercept_u > 0.25  # proves spurious positive intercept

    # 2d. Excess of BMB (2019) N=135 (p=9, q=15) points above uncoupled 1D ceiling
    # Exact EPS-calibrated points from 1912.04279/graphs/den_256_Tc.eps (Plot #3, N=135):
    n135_pts = [(0.5700, 0.4803, 0.0297), (0.6400, 0.4330, 0.0271)]
    gamma_factor_135 = 256.0 * 15.0 / (20.24 ** 2)  # exact n*q/n_l^2 = 9.373 for 9x15 box at n_l=20.24
    print("  Inter-stripe phase-locking excess at N=135 (9x15 stripes) in BMB(2019) den_256_Tc.eps:")
    for tn, ns_obs, ns_err in n135_pts:
        ns_1d_sq = 0.5 * f_1d(9.0 * tn)
        ns_1d_ex = 0.5 * f_1d(gamma_factor_135 * tn)
        z_sq = (ns_obs - ns_1d_sq) / ns_err
        z_ex = (ns_obs - ns_1d_ex) / ns_err
        print(f"    T/n={tn:.2f}: observed arith mean = {ns_obs:.4f}({int(round(ns_err*10000)):03d}) | "
              f"uncoupled 1D (sq p=9) = {ns_1d_sq:.4f} ({z_sq:+.2f} sigma) | "
              f"uncoupled 1D (nl=20.24) = {ns_1d_ex:.4f} ({z_ex:+.2f} sigma)")
        assert z_sq > 4.5 and z_ex > 5.0

    # 2e. Direct exact pure-NumPy 1D continuum dipolar Bose PIMC at all 4 CB (2020) points
    print("\n  Running exact pure-NumPy 1D continuum dipolar Bose PIMC (4 parallel workers)...")
    t_pimc = time.time()
    cb_1d_jobs = [
        ("CB-1: N1=8,  nl=20.24, T=128",  8, 20.24, 128.0, 0.60, 24, 48, 160, 320, 1001),
        ("CB-2: N1=8,  nl=14.60, T=72 ",  8, 14.60,  72.0, 0.60, 24, 48, 160, 320, 1002),
        ("CB-3: N1=12, nl=14.60, T=60 ", 12, 14.60,  60.0, 0.60, 24, 48, 160, 320, 1003),
        ("CB-4: N1=32, nl=14.60, T=30 ", 32, 14.60,  30.0, 0.60, 24, 48, 160, 320, 1004),
    ]
    cb_pub = ["0.98(2)", "~1.00  ", "0.95(4)", "0.74(6)"]
    with Pool(processes=4) as pool:
        pimc_res = pool.map(_run_1d_dipolar_pimc_worker, cb_1d_jobs)
    print(f"  1D dipolar Bose PIMC completed in {time.time() - t_pimc:.1f}s:")
    for (lbl, gam, r_mc, e_mc, aw), pub in zip(pimc_res, cb_pub):
        f_ex = f_1d(gam)
        f_bmb = f_1d(math.pi * gam)
        z = (r_mc - f_ex) / e_mc
        print(f"    {lbl} | g={gam:5.3f} | Exact f_1D={f_ex:.4f} | BMB f(pi*g)={f_bmb:.4f} | "
              f"1D PIMC={r_mc:.4f}({e_mc:.4f}) [{z:+.1f}s] | CB(2020)={pub} | accW={aw:.2f}")
        assert abs(r_mc - f_ex) < 3.0 * e_mc + 0.02

    # -------------------------------------------------------------------------
    # SUITE 3: Anisotropic Rectangular-Torus Winding Suppression Theorem,
    #          Conformal Aspect Ratio, Exact 2D Free Bosons & BMB Reply Audit
    # -------------------------------------------------------------------------
    print("\n[SUITE 3] Anisotropic Torus Winding Suppression, Conformal Ratio & BMB Reply Audit")
    f_conf_bkt = f_1d(0.5 * math.pi)
    print(f"  Conformal aspect ratio (Lx/Ly)* = sqrt(rho_s^x / rho_s^y):")
    print(f"    At T = T_BKT: gamma_x = gamma_y = pi/2 => f_1D(pi/2) = {f_conf_bkt:.6f} (> 0.9997!)")
    assert f_conf_bkt > 0.9997

    print("  Square-torus (Lx/Ly=1) exponential suppression vs elongated boxes (Lx/Ly = 3, 5):")
    for Tn in [0.50, 0.25, 0.125]:
        print(f"    --- T/n = {Tn:.3f} ---")
        for ry in [0.08, 0.05, 0.03, 0.02, 0.01]:
            sq = ry * f_1d((Tn / ry) * 1.0)
            el3 = ry * f_1d((Tn / ry) / 3.0)
            el5 = ry * f_1d((Tn / ry) / 5.0)
            print(f"      true ry/n={ry:.3f}: Lx/Ly=1 -> {sq:.6f} | Lx/Ly=3 -> {el3:.6f} | Lx/Ly=5 -> {el5:.6f}")
    assert 0.03 * f_1d(0.50 / 0.03) < 3e-4  # invisible in square box at T/n=0.50!
    assert 0.02 * f_1d(0.25 / 0.02) < 1e-3  # below CB's 1e-3 threshold at T/n=0.25!

    # Exact 2D canonical free bosons on an anisotropic torus (N=16, Lx=1.2, Ly=0.8, T=30)
    rx_fb, ry_fb = exact_2d_free_bosons_torus(16, 1.2, 0.8, 30.0)
    print(f"\n  Exact 2D canonical free bosons (N=16, Lx=1.2, Ly=0.8, T=30): "
          f"rho_s^x/n = {rx_fb:.5f}, rho_s^y/n = {ry_fb:.5f} (ratio y/x = {ry_fb/rx_fb:.3f})")
    assert abs(rx_fb - 0.2384) < 1e-3 and abs(ry_fb - 0.5092) < 1e-3

    # Re-analysis of BMB (2020) Reply Fig. 1 (superfluid_y.pdf, n=128, theta=0.60, T=0.67 T_BKT)
    N_rep = np.array([40.0, 84.0, 135.0, 209.0])
    ry_rep = np.array([0.3290, 0.2813, 0.2748, 0.1784])
    ry_err = np.array([0.0300, 0.0540, 0.0671, 0.0620])
    w_rep = 1.0 / (ry_err ** 2)
    print("\n  Re-analysis of BMB (2020) Reply Fig. 1 (superfluid_y.pdf, n=128, theta=0.60):")
    for name, x_fit in [("1/N (BMB Reply)", 1.0 / N_rep), ("1/sqrt(N) = 1/L", 1.0 / np.sqrt(N_rep))]:
        X = np.vstack([np.ones_like(x_fit), x_fit]).T
        cov = np.linalg.inv(X.T @ (w_rep[:, None] * X))
        coef = cov @ (X.T @ (w_rep * ry_rep))
        chi2_dof = float(np.sum(w_rep * (ry_rep - X @ coef) ** 2)) / 2.0
        sig0 = math.sqrt(cov[0, 0])
        print(f"    {name:16s}: intercept = {coef[0]:.4f} +/- {sig0:.4f} ({coef[0]/sig0:.2f} sigma), "
              f"slope = {coef[1]:.3f}, chi2/dof = {chi2_dof:.3f}")

    # -------------------------------------------------------------------------
    # SUITE 4: Exact Model-Free Elliptic-Integral Leggett-Bragg Upper Bound
    #          & Audit of BMB (2017, 2019) at Point K (structure_factor.eps)
    # -------------------------------------------------------------------------
    print("\n[SUITE 4] Exact Model-Free Elliptic-Integral Leggett-Bragg Upper Bound")
    # Verify exact elliptic formula against direct Gauss-quadrature evaluation of optimal profile
    th_q = np.linspace(0.0, math.pi, 8000, endpoint=False) + 0.5 * math.pi / 8000
    ct_q = np.cos(th_q)
    print(f"  {'C1':>5s} | {'C1^2=S_B/N':>10s} | {'Exact Elliptic':>14s} | {'(pi^2/8)(1-C1)':>14s} | {'Wrapped Gauss':>13s}")
    for C1 in [0.10, 0.20, 0.30, 0.342, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]:
        fm, m_st = leggett_bragg_exact(C1)
        asym = (math.pi ** 2 / 8.0) * (1.0 - C1)
        fg = leggett_wrapped_gaussian(C1)
        if C1 <= 0.70:
            a_par = m_st / (2.0 - m_st)
            w = 1.0 / np.sqrt(1.0 - a_par * ct_q)
            c1_num = float(np.mean(w * ct_q) / np.mean(w))
            f_num = 1.0 / float(np.mean(w) * np.mean(1.0 / w))
            assert abs(c1_num - C1) < 1e-6 and abs(f_num - fm) < 1e-6
        assert fg <= fm + 1e-9  # wrapped Gaussian strictly obeys the universal bound
        print(f"  {C1:5.3f} | {C1*C1:10.5f} | {fm:14.6f} | {asym:14.6f} | {fg:13.6f}")

    # Application to BMB (2019) Fig. 5 (structure_factor.eps) at Point K (n=128, theta=0.60)
    # Extracted from 1912.04279/graphs/structure_factor.eps:
    #   Plot #1 (T = 0.93 T_BKT): dk = 4.8693 => Ly = 1.2904, k_peak = 53.543 = 11 * dk (p = 11 stripes),
    #   S_peak = 25.445, S_bg = 1.004. For N = 209 (11 x 19, matching Reply Fig. 1) or N = 213 (n Ly^2):
    S_pk, S_bg = 25.445, 1.004
    for N_k in [209, 213]:
        C1_k = math.sqrt((S_pk - S_bg) / N_k)
        fmax_k, _ = leggett_bragg_exact(C1_k)
        fg_k = leggett_wrapped_gaussian(C1_k)
        print(f"\n  BMB (2019) Fig. 5 (Point K, T=0.93 T_BKT, S_peak={S_pk:.3f}, N={N_k}):")
        print(f"    C1 = sqrt((S_pk - S_bg)/N) = {C1_k:.4f} => universal Leggett-Bragg bound f_s^y <= {fmax_k:.4f}")
        print(f"    (Wrapped Gaussian stripe profile at same C1: f_s^y <= {fg_k:.4f})")
        print(f"    vs BMB (2017) Table I claimed T=0 value rho_s^y(0)/n = 0.93(7) -> VIOLATED (>{(0.93-fmax_k)/0.07:.1f} sigma even at T=0.93 T_BKT!)")
        assert fmax_k < 0.805

    # -------------------------------------------------------------------------
    # SUITE 5: Exact 1D Dipolar Fourier Bessel Kernel, Classical Madelung Lattice
    #          & Coupled-Stripe Sliding-Luttinger-Liquid (SLL) RG Phase Diagram
    # -------------------------------------------------------------------------
    print("\n[SUITE 5] Exact Dipolar Fourier Kernel, Madelung Geometry & SLL RG Phase Diagram")
    # 5a. Verify closed-form 1D Fourier kernel v_hat(kx, y) against numerical quadrature
    max_kerr = 0.0
    for alpha_t in [0.50, 0.55, 0.60]:
        lam2 = math.sin(alpha_t) ** 2
        for kx_t in [0.0, 2.0, 10.0, 40.0]:
            y_t = 0.12
            val_ex = dipolar_fourier_kernel_exact(kx_t, y_t, alpha_t)
            if kx_t == 0.0:
                val_q, _ = quad(
                    lambda x: 2.0 * (1.0 - 3.0 * lam2 * x * x / (x * x + y_t * y_t))
                    / ((x * x + y_t * y_t) ** 1.5),
                    0.0, np.inf, epsabs=1e-12, epsrel=1e-12
                )
            else:
                # Split near-origin peak from oscillatory tail for zero-warning 1e-14 accuracy
                x_sp = 4.0 * y_t
                v1, _ = quad(
                    lambda x: 2.0 * (1.0 - 3.0 * lam2 * x * x / (x * x + y_t * y_t))
                    / ((x * x + y_t * y_t) ** 1.5) * math.cos(kx_t * x),
                    0.0, x_sp, limit=200, epsabs=1e-12, epsrel=1e-12
                )
                v2, _ = quad(
                    lambda x: 2.0 * (1.0 - 3.0 * lam2 * x * x / (x * x + y_t * y_t))
                    / ((x * x + y_t * y_t) ** 1.5),
                    x_sp, np.inf, weight='cos', wvar=kx_t, limlst=200, epsabs=1e-12, epsrel=1e-12
                )
                val_q = v1 + v2
            rel_err = abs(val_ex - val_q) / max(abs(val_ex), 1e-12)
            max_kerr = max(max_kerr, rel_err)
    print(f"  Exact 1D Fourier Bessel kernel max relative error vs SciPy quad = {max_kerr:.2e}")
    assert max_kerr < 1e-10

    # Bare 2D crystalline locking ratio at k_x = 2*pi*n_l for Point J (n=256, theta=0.60, dy/dx=1.60)
    dy_J = math.sqrt(1.60 / 256.0)
    nl_J = 256.0 * dy_J
    v_cdw_J = dipolar_fourier_kernel_exact(2.0 * math.pi * nl_J, dy_J, 0.60)
    v_0_J = dipolar_fourier_kernel_exact(0.0, dy_J, 0.60)
    print(f"  Point J bare inter-stripe CDW/q=0 kernel ratio v_hat(2pi*nl, dy)/v_hat(0, dy) = {v_cdw_J/v_0_J:.3e}")
    assert v_cdw_J / v_0_J < 1e-3

    # 5b. Classical deformed-triangular Madelung ground state (exact Poisson-Bessel sum)
    print("\n  Classical deformed-triangular Madelung lattice (n=1 units, exact Poisson-Bessel):")
    print(f"    {'theta':>5s} | {'dy/dx (cl)':>10s} | {'E_cl/n^1.5':>11s} | {'1 - 3 sin^2(th)':>15s}")
    cl_ratios = {}
    for th in [0.00, 0.40, 0.50, 0.55, 0.57, 0.60]:
        res = minimize_scalar(lambda r: classical_madelung_energy(th, r),
                              bounds=(0.5, 6.0), method='bounded', options={'xatol': 1e-12})
        r_cl = float(res.x)
        e_cl = float(res.fun)
        cl_ratios[th] = r_cl
        print(f"    {th:5.2f} | {r_cl:10.6f} | {e_cl:11.6f} | {1.0 - 3.0*math.sin(th)**2:15.5f}")
    assert abs(cl_ratios[0.00] - math.sqrt(3.0) / 2.0) < 1e-6  # exact equilateral triangular lattice!

    # 5c. Exact harmonic 1D dipolar zero-point constant C_zp and K_0(eta_1D) bracket
    xis = np.linspace(1e-6, math.pi, 4000)
    ms = np.arange(1, 200)
    I_zp = float(np.mean(np.sqrt(np.sum((1.0 - np.cos(xis[:, None] * ms[None, :])) / (ms[None, :] ** 5), axis=1))))
    C_zp = 0.5 * math.sqrt(24.0) * I_zp
    z3 = float(zeta(3))
    print(f"\n  Exact 1D dipolar harmonic ZP constant C_zp = {C_zp:.6f} (at eta=1.30: K_cl+zp = {math.pi/math.sqrt(12*z3*1.30 + 8.75*C_zp*math.sqrt(1.30)):.4f}, matching RB 2010 K=0.50)")

    def K_bracket(eta):
        c_cl = 12.0 * z3 * eta
        c_zp = 8.75 * C_zp * math.sqrt(eta)
        k_lo = math.pi / math.sqrt(math.pi ** 2 + c_zp + c_cl)
        k_mid = min(1.0, math.pi / math.sqrt(c_zp + c_cl))
        k_hi = math.pi / math.sqrt(math.pi ** 2 + c_cl)
        return k_lo, k_mid, k_hi

    xi_g = np.linspace(-math.pi, math.pi, 4000, endpoint=False) + math.pi / 4000
    B2 = (math.pi ** 2) / 6.0 - 0.5 * math.pi * np.abs(xi_g) + 0.25 * (xi_g ** 2)

    def sll_rg_eval(n, alpha, K0, dy_dx):
        dy = math.sqrt(dy_dx / n)
        nl = n * dy
        coeff = 4.0 * (math.cos(alpha) ** 2) / ((math.pi ** 2) * nl * (dy ** 2))
        invK2 = 1.0 / (K0 ** 2) + coeff * B2
        Kxi = 1.0 / np.sqrt(invK2)
        dJ = float(np.mean((1.0 - np.cos(xi_g)) / (2.0 * Kxi)))
        dCDW = float(np.mean(2.0 * (1.0 - np.cos(xi_g)) * Kxi))
        K0_mod = float(1.0 / math.sqrt(1.0 / (K0 ** 2) + coeff * (math.pi ** 2 / 6.0)))
        Kpi_mod = float(1.0 / math.sqrt(1.0 / (K0 ** 2) - coeff * (math.pi ** 2 / 12.0)))
        c0 = math.pi * nl / K0_mod
        return dJ, dCDW, K0_mod, Kpi_mod, c0

    sll_cases = [
        ("K", 128, 0.60, 1.665),
        ("J", 256, 0.60, 1.600),
        ("H", 400, 0.60, 1.650),
        ("E", 512, 0.60, 1.650),
        ("D", 512, 0.57, 1.650),
        ("I", 256, 0.55, 1.500),
        ("G", 400, 0.55, 1.500),
        ("C", 512, 0.55, 1.500),
        ("F", 400, 0.50, 1.350),
        ("A", 512, 0.50, 1.486),
    ]
    print("\n  Coupled-stripe SLL RG scaling dimensions across exact K_0 bracket [lo, mid, hi]:")
    print(f"  {'Pt':>2s} {'n':>4s} {'th':>4s} {'r':>5s} {'eta1D':>6s} | "
          f"{'Delta_J [lo, mid, hi]':>21s} | {'Delta_CDW [lo, mid, hi]':>23s} | {'K(0),K(pi) mid':>14s} | {'c(0) mid':>8s} | Regime")
    for lbl, n, th, r in sll_cases:
        dy = math.sqrt(r / n)
        nl = n * dy
        eta = nl * (1.0 - 3.0 * (math.sin(th) ** 2))
        klo, kmid, khi = K_bracket(eta)
        r_lo = sll_rg_eval(n, th, klo, r)
        r_md = sll_rg_eval(n, th, kmid, r)
        r_hi = sll_rg_eval(n, th, khi, r)
        regime = "JOSEPHSON (SS)" if (r_lo[0] < r_lo[1] and r_hi[0] < r_hi[1]) else (
                 "CDW-DOM (SOL)" if (r_lo[1] < r_lo[0] and r_hi[1] < r_hi[0]) else "CROSSOVER")
        print(f"  {lbl:>2s} {n:4d} {th:4.2f} {r:5.3f} {eta:6.3f} | "
              f"{r_lo[0]:.3f}, {r_md[0]:.3f}, {r_hi[0]:.3f} | "
              f"  {r_lo[1]:.3f}, {r_md[1]:.3f}, {r_hi[1]:.3f} | "
              f"  {r_md[2]:.3f}, {r_md[3]:.3f} | {r_md[4]:8.1f} | {regime}")
        if th == 0.60:
            assert r_lo[0] < 1.0 < r_lo[1] and r_hi[0] < 1.0 < r_hi[1]
        if th <= 0.57:
            assert r_lo[1] < 1.0 < r_lo[0] and r_hi[1] < 1.0 < r_hi[0]

    # Locate exact competing-order crossover angle theta*(n=256) where Delta_J = Delta_CDW
    def gap_J_minus_CDW(th, mode_idx, n=256.0, r=1.60):
        dy = math.sqrt(r / n)
        nl = n * dy
        eta = nl * (1.0 - 3.0 * (math.sin(th) ** 2))
        k_val = K_bracket(eta)[mode_idx]
        dJ, dCDW, _, _, _ = sll_rg_eval(n, th, k_val, r)
        return dJ - dCDW

    th_star_lo = brentq(lambda t: gap_J_minus_CDW(t, 2), 0.54, 0.605)
    th_star_md = brentq(lambda t: gap_J_minus_CDW(t, 1), 0.54, 0.605)
    th_star_hi = brentq(lambda t: gap_J_minus_CDW(t, 0), 0.54, 0.605)
    print(f"\n  Competing-order crossover angle theta*(n=256, r=1.60) where Delta_J = Delta_CDW:")
    print(f"    Across K_0 bracket [hi, mid, lo]: theta* = [{th_star_lo:.4f}, {th_star_md:.4f}, {th_star_hi:.4f}] rad")
    assert 0.56 < th_star_lo < th_star_md < th_star_hi < 0.595

    # -------------------------------------------------------------------------
    # SUITE 6: Exact BCH Propagator Order Test (Primitive O(tau^2) vs Chin 4A O(tau^4))
    # -------------------------------------------------------------------------
    print("\n[SUITE 6] Exact BCH Propagator Scaling (1D Harmonic Oscillator, beta=2, omega=1)")
    # Exact free-energy / energy convergence of Primitive vs Takahashi-Imada vs Chin 4A
    # using exact Gaussian transfer-matrix eigenvalues on 1D harmonic oscillator H = p^2/2 + x^2/2
    beta_ho = 2.0
    E_exact = 0.5 / math.tanh(0.5 * beta_ho)
    errs_prim, errs_ti, errs_c4a = [], [], []
    Ms = [4, 8, 16]
    for M in Ms:
        tau = beta_ho / M
        # Primitive effective freq: cosh(w_eff tau) = 1 + (tau^2 / 2) => E_M = (d/d beta)(-ln Z_M)
        def lnZ_prim(b):
            t = b / M
            c = 1.0 + 0.5 * t * t
            w = math.acosh(c) / t
            return -math.log(2.0 * math.sinh(0.5 * b * w))
        def lnZ_ti(b):
            t = b / M
            # TI replaces V = x^2/2 with (1 + t^2/12) x^2/2 -> effective omega^2 = 1 + t^2/12
            v_eff = 1.0 + (t * t) / 12.0
            c = 1.0 + 0.5 * t * t * v_eff
            w = math.acosh(c) / t
            return -math.log(2.0 * math.sinh(0.5 * b * w))
        def lnZ_c4a(b):
            # Chin 4A splits step t into two half-steps t/2 with potential weights (1/3, 2/3)
            # and commutator u_0 = 1/48 on middle slice: V_mid = (2/3) x^2/2 + (t^2/72) x^2
            # 2x2 symplectic transfer matrix M_step = K(t/2) V_mid K(t/2) V_end
            t = b / M
            k_end = (1.0 / 3.0) * t
            k_mid = (2.0 / 3.0) * t + (t ** 3) / 36.0  # d^2/dx^2 of (2t/3)(x^2/2) + (t^3/72) x^2
            # Single half-step matrix [[1, t/2], [0, 1]] and kick [[1, 0], [k, 1]]
            A = np.array([[1.0, 0.5 * t], [0.0, 1.0]])
            B_e = np.array([[1.0, 0.0], [k_end, 1.0]])
            B_m = np.array([[1.0, 0.0], [k_mid, 1.0]])
            Tmat = B_e @ A @ B_m @ A
            tr_half = 0.5 * float(np.trace(Tmat))
            w = math.acosh(tr_half) / t
            return -math.log(2.0 * math.sinh(0.5 * b * w))
        db = 1e-5
        e_p = -(lnZ_prim(beta_ho + db) - lnZ_prim(beta_ho - db)) / (2.0 * db)
        e_t = -(lnZ_ti(beta_ho + db) - lnZ_ti(beta_ho - db)) / (2.0 * db)
        e_c = -(lnZ_c4a(beta_ho + db) - lnZ_c4a(beta_ho - db)) / (2.0 * db)
        errs_prim.append(abs(e_p - E_exact))
        errs_ti.append(abs(e_t - E_exact))
        errs_c4a.append(abs(e_c - E_exact))
        print(f"  M={M:2d} (tau={tau:.4f}): |dE_Prim|={errs_prim[-1]:.3e}, "
              f"|dE_TI|={errs_ti[-1]:.3e}, |dE_Chin4A|={errs_c4a[-1]:.3e}")
    ord_p = math.log2(errs_prim[1] / errs_prim[2])
    ord_t = math.log2(errs_ti[1] / errs_ti[2])
    ord_c = math.log2(errs_c4a[1] / errs_c4a[2])
    print(f"  Measured convergence orders (M=8 -> M=16): Primitive={ord_p:.2f}, TI={ord_t:.2f}, Chin4A={ord_c:.2f}")
    assert abs(ord_p - 2.0) < 0.05 and abs(ord_t - 4.0) < 0.05 and abs(ord_c - 4.0) < 0.05

    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED IN {time.time() - t_start:.2f}s (EXIT 0)")
    print("=" * 78)


if __name__ == "__main__":
    run_all_suites()
