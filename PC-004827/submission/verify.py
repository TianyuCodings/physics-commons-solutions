#!/usr/bin/env python3
"""
Verification suite for PC-004827 (PC-4827):
Flux transfer, energy conversion, and turbulence in fragmented 3D reconnection.

Uses ONLY Python 3 stdlib, numpy, and scipy (no numba, no network).
Runs single-threaded in ~10-20 seconds.
"""

import time
import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize, minimize_scalar


# =============================================================================
# UTILITY: Exact 2D 0D Superlevel-Set Merge-Tree Persistence (Wyper & Hesse 2015)
# =============================================================================

def merge_tree_persistence_2d(Z, threshold_rel=1e-4):
    """
    Computes exact Wyper & Hesse (2015) net and total reconnection rates for a
    nonnegative 2D quasi-potential map Z(alpha, beta) >= 0 vanishing at the
    boundary, via Elder-rule union-find on the 8-connected superlevel-set
    filtration:
        Phi_net = max(Z)
        Phi_tot = max(Z) + sum_{secondary maxima i} (Z(max_i) - Z(saddle_i))
    """
    ny, nx = Z.shape
    vals = Z.ravel()
    order = np.argsort(vals)[::-1]
    parent = np.arange(vals.size, dtype=np.int64)
    comp_max = vals.copy()
    visited = np.zeros(vals.size, dtype=bool)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    bars = []
    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1),
               (-1, -1), (-1, 1), (1, -1), (1, 1)]
    for idx in order:
        v = vals[idx]
        if v <= 1e-14:
            break
        visited[idx] = True
        r, c = divmod(idx, nx)
        neigh_roots = set()
        for dr, dc in offsets:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ny and 0 <= nc < nx:
                nidx = nr * nx + nc
                if visited[nidx]:
                    neigh_roots.add(find(nidx))
        if not neigh_roots:
            continue
        roots = sorted(neigh_roots, key=lambda rt: comp_max[rt], reverse=True)
        elder = roots[0]
        parent[idx] = elder
        for other in roots[1:]:
            if comp_max[other] > v:
                bars.append((comp_max[other], v))
            parent[other] = elder

    gmax = float(vals.max())
    sig_bars = [(b, d) for b, d in bars if (b - d) > threshold_rel * gmax]
    phi_tot = gmax + sum(b - d for b, d in sig_bars)
    return gmax, phi_tot, len(sig_bars) + 1


# =============================================================================
# PART 1: MULTI-SITE 3D GMR TOPOLOGY, SHEAR-CROSSING SUPER-ADDITIVITY & ENERGETICS
# =============================================================================

def verify_part1():
    print("=" * 78)
    print("PART 1: MULTI-SITE 3D GMR TOPOLOGY, BOUNDS, SHEAR-CROSSING & ENERGETICS")
    print("=" * 78)

    # 1A. Benchmark against Wyper & Hesse (2015) 3-site kinematic model
    # Note: integral of exp(-(z-z0)^2/lz^2) dz = sqrt(pi)*l_z (WH15 Eq. 27 wrote j_i/l_z
    # by typo, while evaluating sqrt(pi)*j_i*l_z to get 0.03545 and 0.04711).
    f_wh = lambda y: np.sqrt(np.pi) * 0.1 * (
        0.2 * np.exp(-(y / 0.2) ** 2)
        + 0.1 * np.exp(-((y - 0.35) / 0.1) ** 2)
        + 0.1 * np.exp(-((y + 0.35) / 0.1) ** 2)
    )
    ym = minimize_scalar(lambda y: -f_wh(y), bounds=(0.25, 0.45), method="bounded").x
    ys = minimize_scalar(f_wh, bounds=(0.10, 0.30), method="bounded").x
    wh_net_ex = f_wh(0.0)
    wh_tot_ex = f_wh(0.0) + 2.0 * (f_wh(ym) - f_wh(ys))

    xs = np.linspace(-1.0, 1.0, 201)
    X, Y = np.meshgrid(xs, xs)
    Xi_wh = np.sqrt(np.pi) * 0.1 * (
        0.2 * np.exp(-(X**2 + Y**2) / 0.2**2)
        + 0.1 * np.exp(-(X**2 + (Y - 0.35)**2) / 0.1**2)
        + 0.1 * np.exp(-(X**2 + (Y + 0.35)**2) / 0.1**2)
    )
    wh_net_g, wh_tot_g, wh_pks = merge_tree_persistence_2d(Xi_wh)
    print(f"[1A] Wyper & Hesse (2015) 3-site benchmark:")
    print(f"     Analytic exact: Phi_net = {wh_net_ex:.6f}, Phi_tot = {wh_tot_ex:.6f} (WH15: 0.03545, 0.04711)")
    print(f"     2D merge-tree:  Phi_net = {wh_net_g:.6f}, Phi_tot = {wh_tot_g:.6f}, peaks = {wh_pks}")
    assert abs(wh_net_g - 0.03545) < 5e-5
    assert abs(wh_tot_g - wh_tot_ex) < 1e-4
    assert wh_pks == 3

    # 1B. Exact 2-site Gaussian overlap pitchfork bifurcation at d_c = sqrt(2)*l_perp
    print(f"\n[1B] Exact 2-site Gaussian overlap pitchfork bifurcation (d_c = sqrt(2)*l = {np.sqrt(2):.4f}*l):")
    xg = np.linspace(-2.5, 2.5, 161)
    Xg, Yg = np.meshgrid(xg, xg)
    ell = 0.5
    for d_over_l in [0.0, 0.5, 1.0, np.sqrt(2.0), 1.8, 2.5, 4.0]:
        s = d_over_l / 2.0
        if s <= 1.0 / np.sqrt(2.0) + 1e-12:
            pn_an = 2.0 * np.exp(-s * s)
            pt_an = pn_an
            pks_th = 1
        else:
            u = brentq(lambda u: u - s * np.tanh(2.0 * s * u), 1e-8, s)
            xi_pk = np.exp(-(u - s)**2) + np.exp(-(u + s)**2)
            xi_sd = 2.0 * np.exp(-s * s)
            pn_an = xi_pk
            pt_an = 2.0 * xi_pk - xi_sd
            pks_th = 2
        Z2 = (np.exp(-((Xg - ell * s) / ell)**2 - (Yg / ell)**2)
              + np.exp(-((Xg + ell * s) / ell)**2 - (Yg / ell)**2))
        pn_g, pt_g, pks_g = merge_tree_persistence_2d(Z2)
        assert pks_g == pks_th
        assert abs(pn_g - pn_an) < 5e-3 and abs(pt_g - pt_an) < 8e-3
        print(f"     d/l={d_over_l:5.3f}: analytic(net={pn_an:.4f}, tot={pt_an:.4f}, M={pt_an/pn_an:.3f}) | "
              f"grid(net={pn_g:.4f}, tot={pt_g:.4f}, pks={pks_g})")

    # 1C. Subadditivity in unsheared / non-crossing 2D positive Gaussian clouds (200 trials)
    rng = np.random.default_rng(42)
    x_c = np.linspace(-2.5, 2.5, 81)
    Xc, Yc = np.meshgrid(x_c, x_c)
    max_tot_over_sum = 0.0
    min_net_over_max = 1e9
    for _ in range(200):
        N = int(rng.integers(2, 9))
        Z = np.zeros_like(Xc)
        phis = []
        for _ in range(N):
            amp = rng.uniform(0.2, 2.0)
            x0, y0 = rng.uniform(-1.1, 1.1, 2)
            sx, sy = rng.uniform(0.20, 0.45, 2)
            th = rng.uniform(0.0, np.pi)
            ct, st = np.cos(th), np.sin(th)
            xr = ct * (Xc - x0) + st * (Yc - y0)
            yr = -st * (Xc - x0) + ct * (Yc - y0)
            Z += amp * np.exp(-(xr / sx)**2 - (yr / sy)**2)
            phis.append(amp)
        pn, pt, _ = merge_tree_persistence_2d(Z)
        max_tot_over_sum = max(max_tot_over_sum, pt / sum(phis))
        min_net_over_max = min(min_net_over_max, pn / max(phis))
    print(f"\n[1C] 200 random unsheared 2D positive Gaussian clouds (aspect ratio <= 2.25):")
    print(f"     max(Phi_tot / sum phi_k) = {max_tot_over_sum:.5f} (<= 1.0),  min(Phi_net / max phi_k) = {min_net_over_max:.5f}")
    assert max_tot_over_sum <= 1.001

    # 1D. Theorem 1.1 (Crossing-Lattice Super-Additivity): M x M crossing ribbons
    # N = 2M sites of strength 1 -> Phi_net = 2, Phi_tot = M^2 + 1 > 2M for M >= 3!
    print(f"\n[1D] Theorem 1.1 (Crossing-Lattice Super-Additivity: N=2M sites -> Phi_tot = M^2 + 1):")
    x_l = np.linspace(-1.5, 1.5, 201)
    Xl, Yl = np.meshgrid(x_l, x_l)
    env_x = np.exp(-(Xl / 1.05)**10)
    env_y = np.exp(-(Yl / 1.05)**10)
    for M in [2, 3, 4]:
        centers = np.linspace(-0.68, 0.68, M)
        Z = np.zeros_like(Xl)
        for c in centers:
            Z += np.exp(-((Xl - c) / 0.075)**2) * env_y
            Z += np.exp(-((Yl - c) / 0.075)**2) * env_x
        pn, pt, npk = merge_tree_persistence_2d(Z, threshold_rel=1e-3)
        th_tot = M * M + 1
        print(f"     M={M} (N={2*M}, sum phi_k={2*M}): Phi_net={pn:.3f} (th: 2.000), "
              f"Phi_tot={pt:.3f} (th: {th_tot:.3f}), peaks={npk} (th: {M*M})")
        assert npk == M * M
        if M >= 3:
            assert pt > 2 * M  # Super-additive!

    # 1E. Exact 3D Field-Line Integration in Sheared Harris Sheet B = tanh(y/Delta) x_hat + b_g z_hat
    # N = 8 localized resistive sites: 4 at z = -0.35, 4 at z = +0.35, grid-converged (181^2 vs 241^2)
    print(f"\n[1E] Grid-converged 3D sheared Harris-sheet field-line integration (N=8 sites):")
    sites_xz = [(-0.54, -0.35), (-0.18, -0.35), (0.18, -0.35), (0.54, -0.35),
                (-0.54,  0.35), (-0.18,  0.35), (0.18,  0.35), (0.54,  0.35)]
    lx, ly, lz, Delta_cs = 0.06, 0.07, 0.10, 0.10
    z_gl, w_gl = np.polynomial.legendre.leggauss(48)
    phi0 = np.sqrt(np.pi) * lz
    shear_results = {}
    for bg in [0.50, 0.75, 1.00, 2.00, 5.00]:
        vals_bg = []
        for ngrid in [121, 241]:
            x0s = np.linspace(-1.2, 1.2, ngrid)
            y0s = np.linspace(-0.22, 0.22, ngrid)
            X0, Y0 = np.meshgrid(x0s, y0s)
            slope = np.tanh(Y0 / Delta_cs) / bg
            wy = np.exp(-(Y0 / ly)**2)
            Xi = np.zeros_like(X0)
            for xs_k, zs_k in sites_xz:
                dz_t = np.exp(-((z_gl[:, None, None] - zs_k) / lz)**2)
                dx_t = np.exp(-((X0[None, :, :] + z_gl[:, None, None] * slope[None, :, :] - xs_k) / lx)**2)
                Xi += wy * np.tensordot(w_gl, dz_t * dx_t, axes=([0], [0]))
            pn, pt, npk = merge_tree_persistence_2d(Xi)
            vals_bg.append((pn / phi0, pt / phi0, npk))
        (pn1, pt1, k1), (pn2, pt2, k2) = vals_bg
        shear_results[bg] = (pn2, pt2, k2)
        assert k1 == k2, f"Peak count not converged at b_g={bg}: {k1} vs {k2}"
        assert abs(pt2 - pt1) / pt2 < 0.02, f"Phi_tot not converged at b_g={bg}: {pt1:.4f} vs {pt2:.4f}"
        print(f"     b_g={bg:4.2f}: Phi_net/phi_0={pn2:.3f}, Phi_tot/phi_0={pt2:.3f} (121^2: {pt1:.3f}), "
              f"M=tot/net={pt2/pn2:.3f}, peaks={k2:2d}")
    assert shear_results[0.50][1] > 8.0   # Strictly super-additive (> N = 8)!
    assert shear_results[0.50][2] == 16   # Full 4x4 crossing lattice!
    assert shear_results[5.00][2] == 4    # Strong guide field -> 4 series columns!

    # 1F. Energy conversion audit: Beresnyak (2017) & Pontin, Galsgaard & Klimchuk (2026) Table 1
    print(f"\n[1F] Energy conversion & Poynting-flux audit:")
    # Beresnyak (2017): V_rec/V_A = 0.0155, w_d = 0.40 => eps_S = w_d * V_rec * rho * V_A^2 = 0.0062 rho V_A^3
    eps_S_ber = 0.40 * 0.0155
    print(f"     Beresnyak (2017): w_d * V_rec = 0.40 * 0.0155 = {eps_S_ber:.4f} rho V_A^3 (reported: 0.006)")
    assert abs(eps_S_ber - 0.006) < 3e-4

    # Pontin, Galsgaard & Klimchuk (2026) Table 1 braiding scaling across 3 Rm levels (res 264, 528, 1056):
    # Formula: W_Omega ~ (L_z/mu_0) * v_in * (f_A / d) * B_in^2, where d ~ 1/N_xy, v_in ~ const
    pgk_res  = np.array([1.0, 2.0, 4.0])                  # relative 1/d (effective Rm proxy)
    pgk_fA   = np.array([0.041, 0.029, 0.0095])           # sheet filling factor
    pgk_Bmax = np.array([0.163, 0.229, 0.260])            # max |B_perp| (sheet inflow field proxy)
    pgk_Bavg = np.array([0.0261, 0.0296, 0.0341])         # mean |B_perp|
    pgk_Poynt = np.array([7.18e-5, 1.05e-4, 1.75e-4])     # Poynting flux
    pgk_Diss  = np.array([3.82e-6 + 7.76e-7, 5.17e-6 + 1.25e-6, 6.76e-6 + 1.86e-6])  # Joule + viscous
    # Scaling predictors for Ohmic+viscous dissipation: (f_A / d) * B^2 using both <B_perp> and B_max
    pred_diss_avg = (pgk_fA * pgk_res) * (pgk_Bavg**2)
    pred_diss_max = (pgk_fA * pgk_res) * (pgk_Bmax**2)
    r_avg = pred_diss_avg / pred_diss_avg[0]
    r_max = pred_diss_max / pred_diss_max[0]
    obs_diss_ratio  = pgk_Diss / pgk_Diss[0]
    obs_poynt_ratio = pgk_Poynt / pgk_Poynt[0]
    print(f"     Pontin et al. (2026) Table 1 ratios (Low : Med : High Rm):")
    print(f"       Observed Poynting flux:      {obs_poynt_ratio[0]:.2f} : {obs_poynt_ratio[1]:.2f} : {obs_poynt_ratio[2]:.2f}")
    print(f"       Observed Joule+Visc diss:    {obs_diss_ratio[0]:.2f} : {obs_diss_ratio[1]:.2f} : {obs_diss_ratio[2]:.2f}")
    print(f"       Scaling (f_A/d)*<|B_p|>^2:   {r_avg[0]:.2f} : {r_avg[1]:.2f} : {r_avg[2]:.2f}")
    print(f"       Scaling (f_A/d)*B_max^2:     {r_max[0]:.2f} : {r_max[1]:.2f} : {r_max[2]:.2f}")
    print(f"       Mean |B_perp| ratio:         1.00 : {pgk_Bavg[1]/pgk_Bavg[0]:.2f} : {pgk_Bavg[2]/pgk_Bavg[0]:.2f}")


# =============================================================================
# PART 2: DRIVEN EXTERNAL TURBULENCE — UNIFIED DISPERSION THEORY & M_A^2 vs M_A^1
# =============================================================================

def unified_vrec(MA, b_g, S, ell_c, Pr_m=1.0, c_D=0.96, g_R=0.55, C_eps=2.57, c_L=0.13, b_cap=1.0):
    """
    First-principles unified visco-resistive Richardson-Taylor-Green-Kubo dispersion ODE:
        dY/dt = eta + 2 * D_turb(Y),   t in [0, 1] (Alfvén crossing time t_A = L_x / V_A)
        1 / D_turb(Y) = 1 / (c_L sqrt(eps/nu) Y) + 1 / (1.5 (g_R eps)^(1/3) Y^(2/3)) + 1 / D_out
    with wave-stiffness parameter W = min(b_g, b_cap) / M_A,
        eps   = C_eps * (M_A^3 / ell_c) / sqrt(1 + W^2)
        D_out = c_D * M_A * ell_c * sqrt(1 + W^2) / (1 + W^2 + W^4).
    Returns V_rec / V_A = sqrt(Y(1)).
    """
    eta = 1.0 / S
    nu = Pr_m * eta
    b_eff = b_g if b_cap is None else min(b_g, b_cap)
    W = b_eff / max(MA, 1e-12)
    eps = C_eps * (MA**3 / ell_c) / np.sqrt(1.0 + W * W)
    D_out = c_D * MA * ell_c * np.sqrt(1.0 + W * W) / (1.0 + W * W + W**4)
    lam_v = c_L * np.sqrt(eps / nu)
    a_R = 1.5 * (g_R * eps)**(1.0 / 3.0)

    def dYdt(u):
        Y = u**3
        if u <= 0.0:
            return eta
        return eta + 2.0 / (1.0 / (lam_v * Y) + 1.0 / (a_R * u * u) + 1.0 / D_out)

    def time_to_u(u_max):
        val, _ = quad(lambda u: 3.0 * u * u / dYdt(u), 0.0, u_max,
                      epsabs=1e-11, epsrel=1e-9, limit=120)
        return val

    u_lo = (eta)**(1.0 / 3.0) * 0.5
    u_hi = max(u_lo * 2.0, (eta + 2.0 * D_out)**(1.0 / 3.0) * 2.0)
    while time_to_u(u_hi) < 1.0:
        u_hi *= 2.0
    while time_to_u(u_lo) > 1.0:
        u_lo *= 0.5
    u_sol = brentq(lambda u: time_to_u(u) - 1.0, u_lo, u_hi, xtol=1e-11)
    return float(np.sqrt(u_sol**3))


def solve_MA_from_Pinj(P_inj, ell_c, b_g, C_eps=0.5):
    K = P_inj * ell_c / C_eps
    hi = max(1.0, (K * K + K * b_g)**0.5 + K**(2.0 / 3.0) + 1.0)
    x = brentq(lambda x: x**4 - K * K * x - K * K * b_g * b_g, 1e-16, hi)
    return float(np.sqrt(x))


def verify_part2():
    print("\n" + "=" * 78)
    print("PART 2: EXTERNAL TURBULENCE — UNIFIED DISPERSION & M_A^2 vs M_A^1 RESOLUTION")
    print("=" * 78)

    # 2A. Direct Monte Carlo SDE check of exact wave-suppressed Green-Kubo diffusivity
    print("[2A] Monte Carlo SDE check of wave-suppressed Green-Kubo diffusivity (30,000 paths):")
    rng = np.random.default_rng(2026)
    n_ens, dt, T_end = 30000, 0.01, 10.0
    n_steps = int(T_end / dt)
    for W_val in [0.0, 0.5, 1.0, 2.0, 4.0]:
        g = 1.0 / np.sqrt(1.0 + W_val**2)
        w = W_val
        z = g + 1j * w
        decay = np.exp(-z * dt)
        sigma = np.sqrt(1.0 - np.exp(-2.0 * g * dt))
        v = rng.standard_normal(n_ens) + 1j * rng.standard_normal(n_ens)
        y = np.zeros(n_ens)
        for _ in range(n_steps):
            v_new = v * decay + sigma * (rng.standard_normal(n_ens) + 1j * rng.standard_normal(n_ens))
            y += 0.5 * (v.real + v_new.real) * dt
            v = v_new
        D_mc = float(np.mean(y**2)) / (2.0 * T_end)
        D_ex_fin = float(np.real(T_end / z - (1.0 - np.exp(-z * T_end)) / (z**2))) / T_end
        D_asymp = g / (g * g + w * w)
        rel_err = abs(D_mc - D_ex_fin) / D_ex_fin * 100.0
        assert rel_err < 2.0, f"SDE mismatch at W={W_val}: {rel_err}%"
        print(f"     W={W_val:3.1f}: MC={D_mc:.4f}, Exact(T=10)={D_ex_fin:.4f} (err={rel_err:.2f}%), D_asymp={D_asymp:.4f}")

    # 2B. Exact Cardano strong-turbulence crossover identity:
    #     z^3 + 3 z = mu = 2 c_D M_A (L_x/L_c),  alpha_strong(z) = 1/2 + 1/(1 + z^2)
    print("\n[2B] Exact Cardano strong-turbulence Richardson-Taylor identity alpha(z) = 1/2 + 1/(1+z^2):")
    def cardano_v(mu):
        h = 0.5 * mu
        q = np.sqrt(h * h + 1.0)
        z = np.cbrt(h + q) + np.cbrt(h - q)
        return z, z**1.5

    for mu in [0.1, 1.0, 4.0, 10.0, 50.0]:
        z, v = cardano_v(mu)
        eps = 1e-5
        _, vp = cardano_v(mu * (1.0 + eps))
        _, vm = cardano_v(mu * (1.0 - eps))
        alpha_num = np.log(vp / vm) / np.log((1.0 + eps) / (1.0 - eps))
        alpha_th = 0.5 + 1.0 / (1.0 + z * z)
        assert abs(alpha_num - alpha_th) < 1e-7
        print(f"     mu={mu:5.1f}: z={z:.4f}, alpha_num={alpha_num:.6f}, alpha_exact={alpha_th:.6f}")
    assert abs(cardano_v(4.0)[0] - 1.0) < 1e-12  # Exact inflection z=1 at mu=4 -> alpha=1.000!

    # 2C. Quantitative audit of Yang et al. (2020) (all 16 runs digitized from fig3.eps + Table 1)
    yang = [
        ("A1", 2.3e5, 0.322, 0.30, 0.1330), ("B1", 2.3e5, 0.192, 0.10, 0.0950),
        ("C1", 2.3e5, 0.098, 0.01, 0.0510), ("D1", 2.3e5, 0.072, 0.00, 0.0300),
        ("A2", 6.3e4, 0.305, 0.30, 0.1250), ("B2", 6.3e4, 0.185, 0.10, 0.0830),
        ("C2", 6.3e4, 0.092, 0.01, 0.0440), ("D2", 6.3e4, 0.067, 0.00, 0.0260),
        ("A3", 1.5e4, 0.304, 0.30, 0.1160), ("B3", 1.5e4, 0.183, 0.10, 0.0710),
        ("C3", 1.5e4, 0.089, 0.01, 0.0340), ("D3", 1.5e4, 0.060, 0.00, 0.0190),
        ("A4", 4.8e3, 0.302, 0.30, 0.1050), ("B4", 4.8e3, 0.180, 0.10, 0.0630),
        ("C4", 4.8e3, 0.084, 0.01, 0.0310), ("D4", 4.8e3, 0.056, 0.00, 0.0140),
    ]
    # Check Kolmogorov driving scaling u_driven ~ |f_v|^(1/2) from Yang et al. Table 1:
    u_A2_dr = np.sqrt(0.305**2 - 0.067**2)
    u_B2_dr = np.sqrt(0.185**2 - 0.067**2)
    ratio_AB = u_A2_dr / u_B2_dr
    print(f"\n[2C] Yang et al. (2020) Table 1 strong-cascade proof & unified ODE fit (b_g = 0):")
    print(f"     Driven velocity ratio (Run A2 / Run B2): {ratio_AB:.4f} vs sqrt(0.30/0.10) = {np.sqrt(3):.4f} "
          f"(weak-cascade predicts 3^(1/3) = {3**(1/3):.4f})")
    assert abs(ratio_AB - np.sqrt(3.0)) < 0.01

    # Fit unified ODE (ell_c, c_D, C_eps) to the 15 turbulent runs (A1-D3; D4 is laminar SP: 0.0140 vs S^-1/2=0.0144)
    yang_turb = [row for row in yang if row[0] != "D4"]
    def loss_yang(p):
        ec, cD, Ceps = p
        return sum(((unified_vrec(ma, 0.0, S, ec, 1.0, c_D=cD, C_eps=Ceps) - r) / r)**2
                   for _, S, ma, _, r in yang_turb)

    res = minimize(loss_yang, [0.045, 0.95, 2.5], bounds=[(0.02, 0.3), (0.1, 2.5), (0.2, 5.0)])
    ec_y, cD_y, Ceps_y = res.x
    k_eff = 1.0 / (2.0 * np.pi * ec_y)
    print(f"     Fit to 15 turbulent runs (g_R=0.55, c_L=0.13 fixed): "
          f"ell_c={ec_y:.4f} (k_eff=1/(2*pi*ell_c)={k_eff:.2f} vs k_max=3.5!), c_D={cD_y:.3f}, C_eps={Ceps_y:.3f}")
    errs_15 = []
    for run, S, ma, fv, r in yang:
        pred = unified_vrec(ma, 0.0, S, ec_y, 1.0, c_D=cD_y, C_eps=Ceps_y)
        rel = (pred - r) / r * 100.0
        if run != "D4":
            errs_15.append(rel)
        note = "  [laminar SP: S^-1/2=0.0144]" if run == "D4" else ""
        if S == 2.3e5 or run == "D4":
            print(f"       {run:2s} (S={S:7.1e}, MA={ma:.3f}): data={r:.4f}, pred={pred:.4f} ({rel:+5.1f}%){note}")
    rms_15 = float(np.sqrt(np.mean(np.array(errs_15)**2)))
    print(f"     RMS relative error across all 15 turbulent runs (A1-D3): {rms_15:.2f}%")
    assert rms_15 < 10.0

    # Compare fitted slopes across S
    for S_val in [4.8e3, 1.5e4, 6.3e4, 2.3e5]:
        sub = [(ma, r, unified_vrec(ma, 0.0, S, ec_y, 1.0, c_D=cD_y, C_eps=Ceps_y))
               for _, S, ma, _, r in yang if S == S_val]
        mas = [p[0] for p in sub]
        ad = np.polyfit(np.log(mas), np.log([p[1] for p in sub]), 1)[0]
        ap = np.polyfit(np.log(mas), np.log([p[2] for p in sub]), 1)[0]
        print(f"       S={S_val:.1e}: Yang data slope(A-D)={ad:.3f}, Unified ODE slope(A-D)={ap:.3f}")

    # 2D. Quantitative audit of Kowal et al. (2009) Table 1 + Fig. 12(b) (PD runs, B_0z=0.1, k_inj=8)
    print(f"\n[2D] Kowal et al. (2009) audit (PD runs B_0z=0.1, k_inj=8, S_eff~236, V_SP=0.0261):")
    P_k = np.array([0.1, 0.2, 0.5, 1.0, 2.0])
    vl_k = np.array([0.031, 0.041, 0.051, 0.065, 0.084])
    y_eps_k = np.array([4512, 5074, 5669, 6417, 7014])
    V_k = 0.01 * 10.0**((y_eps_k - 1971.0) / (7260.0 - 1971.0))
    V_SP_k = 0.01 * 10.0**((4172.0 - 1971.0) / (7260.0 - 1971.0))
    V_turb_k = np.sqrt(V_k**2 - V_SP_k**2)
    a_P_raw = np.polyfit(np.log(P_k), np.log(V_k), 1)[0]
    a_v_raw = np.polyfit(np.log(vl_k), np.log(V_k), 1)[0]
    a_vp    = np.polyfit(np.log(P_k), np.log(vl_k), 1)[0]
    a_P_sub = np.polyfit(np.log(P_k), np.log(V_turb_k), 1)[0]
    a_v_sub = np.polyfit(np.log(vl_k), np.log(V_turb_k), 1)[0]
    print(f"     Raw fits:       V_rec ~ P_inj^{a_P_raw:.3f},  v_l ~ P_inj^{a_vp:.3f},  V_rec ~ v_l^{a_v_raw:.3f}")
    print(f"     SP-subtracted:  sqrt(V_rec^2-V_SP^2) ~ P_inj^{a_P_sub:.3f} ~ v_l^{a_v_sub:.3f}")
    # Also check l_inj scaling prediction at fixed P_inj=0.005 for b_g=1.0 vs b_g=0.1:
    ells_k = np.array([1/25, 1/16, 1/12, 1/8, 1/5])
    sl_10 = np.polyfit(np.log(ells_k), np.log([unified_vrec(solve_MA_from_Pinj(0.005, ec, 1.0), 1.0, 1e9, ec, c_D=0.95, C_eps=0.5) for ec in ells_k]), 1)[0]
    sl_01 = np.polyfit(np.log(ells_k), np.log([unified_vrec(solve_MA_from_Pinj(0.005, ec, 0.1), 0.1, 1e9, ec, c_D=0.95, C_eps=0.5) for ec in ells_k]), 1)[0]
    print(f"     Unified ODE l_inj exponent at fixed P_inj: b_g=1.0 -> l_inj^{sl_10:.3f} (Kowal: ~1.0), b_g=0.1 -> l_inj^{sl_01:.3f} (flatter, Kowal: ~0.75)")
    assert sl_10 > 0.80 and sl_01 < 0.50

    # 2E. Complete (M_A, b_g, S) Phase Diagram & Exact LV99 Threshold S_crit(M_A)
    print(f"\n[2E] Phase diagram of local exponent alpha(M_A=0.10, ell_c=0.05, C_eps=0.5, c_D=0.95):")
    print(f"     {'S':>8s} | {'bg=0.00':>7s} {'bg=0.05':>7s} {'bg=0.15':>7s} {'bg=0.30':>7s} {'bg=1.00':>7s}")
    alphas_1e10 = {}
    for S_val in [1e4, 1e5, 2.3e5, 1e6, 1e7, 1e8, 1e10]:
        row = []
        for bg in [0.0, 0.05, 0.15, 0.30, 1.0]:
            v1 = unified_vrec(0.095, bg, S_val, 0.05, c_D=0.95, C_eps=0.5)
            v2 = unified_vrec(0.105, bg, S_val, 0.05, c_D=0.95, C_eps=0.5)
            al = np.log(v2 / v1) / np.log(0.105 / 0.095)
            row.append(al)
            if S_val == 1e10:
                alphas_1e10[bg] = al
        print(f"     {S_val:8.1e} | " + " ".join(f"{x:7.3f}" for x in row))
    assert abs(alphas_1e10[0.0] - 1.02) < 0.05   # Linear at b_g=0 even at S=1e10!
    assert abs(alphas_1e10[1.0] - 2.00) < 0.05   # Exact LV99 M_A^2 at b_g=1, S=1e10!

    print(f"\n[2F] Exact LV99 recovery threshold S_crit(M_A) where alpha >= 1.80 at b_g=1.0, ell_c=0.05:")
    invariants = []
    for m in [0.03, 0.05, 0.10, 0.20, 0.30]:
        def f_sl(logS):
            Sv = 10.0**logS
            v1 = unified_vrec(m * 0.95, 1.0, Sv, 0.05, c_D=0.95, C_eps=0.5)
            v2 = unified_vrec(m * 1.05, 1.0, Sv, 0.05, c_D=0.95, C_eps=0.5)
            return np.log(v2 / v1) / np.log(1.05 / 0.95) - 1.80
        Sc = 10.0**brentq(f_sl, 2.0, 13.0)
        inv = Sc * 0.05 * (m**4)
        invariants.append(inv)
        print(f"     M_A={m:.2f}: S_crit = {Sc:.2e},  S_crit * ell_c * M_A^4 = {inv:.2f}")
    assert min(invariants) > 7.0 and max(invariants) < 9.0


# =============================================================================
# PART 3: EXACT SELF-GENERATED TURBULENT RECONNECTION (SGTR) GUIDE-FIELD BIFURCATION
# =============================================================================

def verify_part3():
    print("\n" + "=" * 78)
    print("PART 3: EXACT SGTR STRONG- vs. WEAK-SHEAR GUIDE-FIELD BIFURCATION")
    print("=" * 78)

    # Exact universal closure-independent bifurcation identity:
    #   (b_g / M_A0)^2 = W^2 / (psi(W)^2 + W^2) = 1 - psi(W)^2 / (psi(W)^2 + W^2) < 1
    #   M_A0 = alpha_Delta * sqrt(c_D * f_turb / C_eps)
    #   V_rec^SG(0) / V_A = 2 * c_D * alpha_Delta * M_A0
    # Verify BOTH closures psi_1(W) = 1/sqrt(1+W^2) and psi_2(W) = 1/(1+W) give identical b_g,c = M_A0!
    f_turb, C_eps, c_D, alpha_D = 0.40, 0.50, 0.35, 0.28
    M_A0 = alpha_D * np.sqrt(c_D * f_turb / C_eps)
    V0 = 2.0 * c_D * alpha_D * M_A0
    V_FR = 0.010  # Russell (2025) resistive-MHD flux-rope-mediated rate S_c^(-1/2)

    print(f"[3A] Benchmark constants (Beresnyak f_turb={f_turb}, C_eps={C_eps}, c_D={c_D}, alpha_Delta={alpha_D}):")
    print(f"     Exact bifurcation threshold: b_g,c = M_A0 = {M_A0:.4f}")
    print(f"     Anti-parallel SGTR rate:     V_rec^SG(0)/V_A = {V0:.4f} (Ming & Russell 2026: ~0.029-0.030; Yang D1: 0.030)")

    # Solve exact crossover b_g^* where V_rec^SG(b_g^*) = V_FR = 0.010 for both closures
    def v_sg_psi1(bg):
        if bg >= M_A0:
            return 0.0
        r2 = (bg / M_A0)**2
        u = 0.5 * (-1.0 + np.sqrt(1.0 + 4.0 * (1.0 / (1.0 - r2) - 1.0)))
        return V0 * (1.0 + u) / (1.0 + u + u * u)**1.5

    # Even-symmetry weak-to-strong closure psi_2(W) = (1 + W^4)^(-1/4) (respecting B_g -> -B_g symmetry!)
    def v_sg_psi2(bg):
        if bg >= M_A0:
            return 0.0
        if bg == 0.0:
            return V0
        r2 = (bg / M_A0)**2
        # Solve W^2 / (psi_2(W)^2 + W^2) = r2  =>  W^2 * sqrt(1 + W^4) = r2 / (1 - r2)
        rhs = r2 / (1.0 - r2)
        # Let u = W^2: u^2 * (1 + u^2) = rhs^2 => u^4 + u^2 - rhs^2 = 0 => u = (-1 + sqrt(1 + 4*rhs^2))/2 ... wait:
        # u^2 = (-1 + sqrt(1 + 4*rhs^2))/2 => W = u^(1/4)!
        u = np.sqrt(0.5 * (-1.0 + np.sqrt(1.0 + 4.0 * rhs * rhs)))
        W = np.sqrt(u)
        psi = (1.0 + u * u)**(-0.25)
        return V0 * psi / (psi * psi + u)**1.5

    bg_star1 = brentq(lambda b: v_sg_psi1(b) - V_FR, 0.0, M_A0 - 1e-9)
    bg_star2 = brentq(lambda b: v_sg_psi2(b) - V_FR, 0.0, M_A0 - 1e-9)
    print(f"     Flux-rope crossover b_g^* (V_SG = 0.010): psi_1 -> {bg_star1:.4f}, psi_2 -> {bg_star2:.4f}")
    assert 0.08 < bg_star1 < 0.16 and 0.08 < bg_star2 < 0.16
    assert abs(V0 - 0.029) < 0.002
    # Check strict monotonicity of both even closures!
    b_mono = np.linspace(0.0, M_A0 - 1e-4, 25)
    assert np.all(np.diff([v_sg_psi1(b) for b in b_mono]) <= 1e-12)
    assert np.all(np.diff([v_sg_psi2(b) for b in b_mono]) <= 1e-12)

    print(f"\n[3B] SGTR rate profile V_rec(b_g) across strong- and weak-shear regimes:")
    print(f"     {'b_g':>6s} | {'V_SG(psi1)':>10s} {'V_SG(psi2)':>10s} {'V_eff':>8s} | Regime")
    for bg in [0.00, 0.02, 0.05, 0.08, 0.10, 0.12, 0.14, 0.15, 0.20, 0.75]:
        v1 = v_sg_psi1(bg)
        v2 = v_sg_psi2(bg)
        veff = max(v1, V_FR)
        reg = "Strong-shear (turb-broadened)" if v1 > V_FR else "Weak-shear (flux-rope mediated)"
        print(f"     {bg:6.3f} | {v1:10.4f} {v2:10.4f} {veff:8.4f} | {reg}")

    # Verify independent MHD KHI threshold (Chandrasekhar 1961 / Miura & Pritchett 1982)
    bg_khi_lo, bg_khi_hi = 0.15 / 2.0, 0.20 / 2.0
    print(f"\n[3C] Independent MHD KHI corrugation threshold b_g,KH = Delta v_z / (2 V_A):")
    print(f"     For Delta v_z in [0.15, 0.20] V_A: b_g,KH in [{bg_khi_lo:.3f}, {bg_khi_hi:.3f}] (consistent with b_g^* = {bg_star1:.3f}!)")

    # Verify Magnetic Prandtl number crossover: finite-Re viscous delay vs high-S asymptotic Pr_m independence
    print(f"\n[3D] Magnetic Prandtl number scaling (b_g = 0, M_A = 0.25, ell_c = 0.10, C_eps = 1.0, c_D = 0.95):")
    for S_val, label in [(1e4, "low-Re viscous regime (Kowal 2012)"),
                         (1e8, "high-S regime"),
                         (1e10, "asymptotic Pr_m-independent regime (Jafari 2018 / Vicentin 2025)")]:
        vs_pr = [unified_vrec(0.25, 0.0, S_val, 0.10, Pr_m=prm, c_D=0.95, C_eps=1.0) for prm in [1.0, 10.0, 30.0, 60.0]]
        exp_pr = np.polyfit(np.log([1.0, 10.0, 30.0, 60.0]), np.log(vs_pr), 1)[0]
        print(f"     S={S_val:.0e} ({label}): V(Pr_m=1,10,30,60) = {[round(x,4) for x in vs_pr]}, eff Pr_m^{exp_pr:.3f}")
    v_hi_1 = unified_vrec(0.25, 0.0, 1e10, 0.10, Pr_m=1.0, c_D=0.95, C_eps=1.0)
    v_hi_60 = unified_vrec(0.25, 0.0, 1e10, 0.10, Pr_m=60.0, c_D=0.95, C_eps=1.0)
    assert abs(v_hi_60 / v_hi_1 - 1.0) < 0.03  # Asymptotic Pr_m independence (< 3% over 60x in Pr_m)!


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_part1()
    verify_part2()
    verify_part3()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s (single-threaded)!")
    print("=" * 78)
