#!/usr/bin/env python3
"""
Verification script for PC-001001 (Particle acceleration at relativistic collisionless shocks).
Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network calls. Deterministic seeds.

Verifies every mathematical identity, spectral convergence table, asymptotic phase transition,
non-WKB Weibel cutoff spectrum, independent Monte Carlo cross-check, exact dual Corner 3 /
Edge 2 solution, and GRB synchrotron cutoff convolution reported in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, sparse, special
from scipy.sparse.linalg import spsolve


# =============================================================================
# PART 0: CORE EXACT EIGENFUNCTIONS AND DOWNSTREAM RETURN MAP
# =============================================================================

def build_mode_list(N_max):
    """Order 2D isotropic harmonic-oscillator modes by shell N = 2k + m (m parity = N parity)."""
    modes = []
    for N in range(N_max + 1):
        for m in range(N % 2, N + 1, 2):
            k = (N - m) // 2
            modes.append((k, m, N))
    return modes


def omega_N(N, eta_s):
    """Exact oscillator frequency Omega_N(eta_s) = (N + 1) + sqrt((N + 1)^2 + eta_s^2)."""
    return (N + 1.0) + math.sqrt((N + 1.0) ** 2 + eta_s ** 2)


def lambda_N(N, eta_s):
    """Exact upstream eigenvalue Lambda_N(eta_s) = -Omega_N(eta_s)^2 / 4."""
    Om = omega_N(N, eta_s)
    return -0.25 * Om * Om


def D_norm_exact(N, eta_s):
    """Exact closed-form bi-orthogonal norm D_{ii} = (N+1)/Omega_N - 1."""
    r = math.sqrt((N + 1.0) ** 2 + eta_s ** 2)
    return -r / ((N + 1.0) + r)


def psi_matrix(modes, eta_s, w_par, w_perp):
    """
    Evaluate orthonormal 2D isotropic harmonic oscillator eigenfunctions psi_{k,m}(w; eta_s)
    satisfying int_{R^2} |psi_{k,m}|^2 d^2w = 1, where:
      Q_{k,m}(w; eta_s)    = exp(+eta_s * w_perp) * psi_{k,m}(w; eta_s)
      Qbar_{k,m}(w; eta_s) = exp(-eta_s * w_perp) * psi_{k,m}(w; eta_s).
    """
    xi = w_par ** 2 + w_perp ** 2
    phi = np.arctan2(w_perp, w_par)
    out = np.empty((len(modes), len(w_par)), dtype=np.float64)
    max_m = max(m for _, m, _ in modes)
    ang_cache = {m: (np.cos(m * phi) if m % 2 == 0 else np.sin(m * phi)) for m in range(max_m + 1)}
    for idx, (k, m, N) in enumerate(modes):
        Om = omega_N(N, eta_s)
        z = Om * xi
        log_norm = 0.5 * (math.log(2.0 * Om) + math.lgamma(k + 1) - math.lgamma(k + m + 1))
        norm_ang = 1.0 / math.sqrt(2.0 * math.pi) if m == 0 else 1.0 / math.sqrt(math.pi)
        L_val = special.eval_genlaguerre(k, m, z)
        if m == 0:
            rad = np.exp(log_norm - 0.5 * z) * L_val
        else:
            rad = np.exp(log_norm + 0.5 * m * np.log(np.maximum(z, 1e-300)) - 0.5 * z) * L_val
        out[idx] = norm_ang * rad * ang_cache[m]
    return out


def psi_matrix_var_eta(modes, eta_arr, w_par, w_perp):
    """Evaluate psi_{k,m}(w_q; eta_q) with point-dependent eta_q."""
    xi = w_par ** 2 + w_perp ** 2
    phi = np.arctan2(w_perp, w_par)
    out = np.empty((len(modes), len(w_par)), dtype=np.float64)
    max_m = max(m for _, m, _ in modes)
    ang_cache = {m: (np.cos(m * phi) if m % 2 == 0 else np.sin(m * phi)) for m in range(max_m + 1)}
    for idx, (k, m, N) in enumerate(modes):
        Om = (N + 1.0) + np.sqrt((N + 1.0) ** 2 + eta_arr ** 2)
        z = Om * xi
        log_norm = 0.5 * (np.log(2.0 * Om) + math.lgamma(k + 1) - math.lgamma(k + m + 1))
        norm_ang = 1.0 / math.sqrt(2.0 * math.pi) if m == 0 else 1.0 / math.sqrt(math.pi)
        L_val = special.eval_genlaguerre(k, m, z)
        if m == 0:
            rad = np.exp(log_norm - 0.5 * z) * L_val
        else:
            rad = np.exp(log_norm + 0.5 * m * np.log(np.maximum(z, 1e-300)) - 0.5 * z) * L_val
        out[idx] = norm_ang * rad * ang_cache[m]
    return out


def eval_Q_single(k, m, eta_s, wp, wt, adjoint=False):
    """Scalar evaluation of Q_{k,m} or Qbar_{k,m}."""
    N = 2 * k + m
    Om = omega_N(N, eta_s)
    xi = wp * wp + wt * wt
    phi = math.atan2(wt, wp)
    z = Om * xi
    log_norm = 0.5 * (math.log(2.0 * Om) + math.lgamma(k + 1) - math.lgamma(k + m + 1))
    norm_ang = 1.0 / math.sqrt(2.0 * math.pi) if m == 0 else 1.0 / math.sqrt(math.pi)
    L_val = float(special.eval_genlaguerre(k, m, z))
    ang = math.cos(m * phi) if (m % 2 == 0) else math.sin(m * phi)
    sgn = -1.0 if adjoint else +1.0
    m_term = 0.5 * m * math.log(max(z, 1e-300)) if m > 0 else 0.0
    return norm_ang * math.exp(log_norm + m_term - 0.5 * z + sgn * eta_s * wt) * L_val * ang


def downstream_map_quadrature(beta_d=1.0 / 3.0, n_vz=50, n_phi0=65, power=2.0):
    """
    Singularity-free Gauss-Legendre quadrature over the exact downstream return region R
    in (v_z, Phi_0) coordinates with power clustering near grazing Phi_0 -> -arccos(zeta).
    Returns array of columns:
      (w0_par, w0_perp, wp_par, wp_perp, G, flux_wt, zeta, phi0, phi_p, vx0, vxp)
    where flux_wt integrates int_R (xi_0 - 1) (...) d^2w_0 (including both +-w_par halves).
    """
    uv, wv = np.polynomial.legendre.leggauss(n_vz)
    ut, wt = np.polynomial.legendre.leggauss(n_phi0)
    uv = 0.5 * (uv + 1.0); wv = 0.5 * wv
    ut = 0.5 * (ut + 1.0); wt = 0.5 * wt
    vz_max = math.sqrt(1.0 - beta_d ** 2)
    vz_nodes = vz_max * uv
    vz_weights = vz_max * wv
    jac_pref = 4.0 * (1.0 + beta_d) / ((1.0 - beta_d) ** 2)

    rows = []
    for iv, vz in enumerate(vz_nodes):
        bp = math.sqrt(1.0 - vz ** 2)
        zeta = beta_d / bp
        if zeta >= 1.0 - 1e-10:
            continue
        ac = math.acos(zeta)
        phi_crit = optimize.brentq(
            lambda p0: zeta * (ac - p0) - (math.sin(ac) - math.sin(p0)),
            -2.0 * math.pi + ac + 1e-13, -ac - 1e-13, xtol=1e-14
        )
        span = -ac - phi_crit
        for ip, t in enumerate(ut):
            u = 1.0 - t ** power
            du_dt = power * (t ** (power - 1.0))
            phi0 = phi_crit + u * span
            if -ac - phi0 < 1e-10 * ac or phi0 - phi_crit < 1e-10 * span:
                continue
            w_jac = vz_weights[iv] * span * du_dt * wt[ip]

            def f_ret(pp):
                return zeta * (pp - phi0) - (math.sin(pp) - math.sin(phi0))

            fa, fb = f_ret(-ac), f_ret(ac)
            if fa * fb > 0:
                continue
            elif fa == 0.0:
                phi_p = -ac
            elif fb == 0.0:
                phi_p = ac
            else:
                phi_p = optimize.brentq(f_ret, -ac, ac, xtol=1e-14)

            xi0 = ((1.0 + beta_d) * (zeta - beta_d * math.cos(phi0))) / ((1.0 - beta_d) * (zeta + beta_d * math.cos(phi0)))
            xip = ((1.0 + beta_d) * (zeta - beta_d * math.cos(phi_p))) / ((1.0 - beta_d) * (zeta + beta_d * math.cos(phi_p)))
            den0 = math.sqrt(zeta ** 2 - (beta_d * math.cos(phi0)) ** 2)
            denp = math.sqrt(zeta ** 2 - (beta_d * math.cos(phi_p)) ** 2)
            szb = math.sqrt(max(0.0, zeta ** 2 - beta_d ** 2))
            w0_par = math.sqrt(xi0) * szb / den0
            w0_perp = math.sqrt(xi0) * (beta_d * math.sin(phi0)) / den0
            wp_par = math.sqrt(xip) * szb / denp
            wp_perp = math.sqrt(xip) * (beta_d * math.sin(phi_p)) / denp
            G = (zeta + beta_d * math.cos(phi_p)) / (zeta + beta_d * math.cos(phi0))
            vx0 = bp * math.cos(phi0)
            vxp = bp * math.cos(phi_p)
            flux_wt = jac_pref * w_jac * (beta_d - vx0) / ((1.0 + vx0) ** 3)
            rows.append((w0_par, w0_perp, wp_par, wp_perp, G, flux_wt, zeta, phi0, phi_p, vx0, vxp))
    return np.array(rows)


def find_s_edge1(eta_s, beta_d, N_max, arr, s_lo, s_hi, n_grid=35):
    """Find spectral index s(eta_s, beta_d) on Edge 1 (eta_d = infinity) via exact R-factorized Galerkin."""
    modes = build_mode_list(N_max)
    w0p, w0t, wpp, wpt, G, wt, zeta, phi0, phip, vx0, vxp = arr.T
    psi0 = psi_matrix(modes, eta_s, w0p, w0t)
    psip = psi_matrix(modes, eta_s, wpp, wpt)
    lnG = np.log(G)
    dw = wpt - w0t

    def mat(s):
        e1 = -s * lnG + eta_s * dw
        e2 = (s - 3.0) * lnG - eta_s * dw
        if np.max(e1) > 650.0 or np.max(e2) > 650.0:
            return None
        return (psi0 * wt) @ psi0.T \
            - (psi0 * (wt * np.exp(e1))) @ psip.T \
            + (psip * (wt * np.exp(e2))) @ psi0.T \
            - (psip * (wt * np.exp(-3.0 * lnG))) @ psip.T

    def signed_sv(s):
        M = mat(s)
        if M is None:
            return np.nan
        sign, _ = np.linalg.slogdet(M)
        sv = np.linalg.svd(M, compute_uv=False)
        return sign * sv[-1] / sv[0]

    grid = np.linspace(s_lo, s_hi, n_grid)
    vals = [signed_sv(s) for s in grid]
    for i in range(len(grid) - 1):
        if np.isfinite(vals[i]) and np.isfinite(vals[i + 1]) and vals[i] * vals[i + 1] < 0:
            root = optimize.brentq(signed_sv, grid[i], grid[i + 1], xtol=1e-11)
            M = mat(root)
            U, S, Vt = np.linalg.svd(M)
            a = Vt[-1]
            b = U[:, -1]
            res_vec = (psi0.T @ a) - np.exp(-root * lnG + eta_s * dw) * (psip.T @ a)
            ref_vec = psi0.T @ a
            l2_rel = math.sqrt(np.sum(wt * res_vec ** 2) / np.sum(wt * ref_vec ** 2))
            prod = np.abs((psi0.T @ a) * (psi0.T @ b)) * wt
            imax = int(np.argmax(prod))
            return root, l2_rel, (zeta[imax], phi0[imax], G[imax]), a, b
    return None, None, None, None, None


def downstream_return_vec(w0_par, w0_perp, beta_d=1.0 / 3.0):
    """Vectorized exact downstream helical return map (eta_d = infinity)."""
    xi0 = w0_par ** 2 + w0_perp ** 2
    phi0_ang = np.arctan2(w0_perp, w0_par)
    vx0 = ((1.0 + beta_d) - (1.0 - beta_d) * xi0) / ((1.0 + beta_d) + (1.0 - beta_d) * xi0)
    s_perp = np.sqrt(np.maximum(0.0, 1.0 - vx0 ** 2))
    vz = s_perp * np.cos(phi0_ang)
    vy = -s_perp * np.sin(phi0_ang)
    bp = np.sqrt(np.maximum(0.0, 1.0 - vz ** 2))

    alive = bp > beta_d + 1e-12
    idx = np.where(alive)[0]
    if len(idx) == 0:
        return np.array([], dtype=int), np.array([]), np.array([]), np.array([])

    zeta = beta_d / bp[idx]
    ac = np.arccos(zeta)
    Phi0 = np.arctan2(-vy[idx], vx0[idx])
    Phi0 = np.where(Phi0 > -ac, Phi0 - 2.0 * np.pi, Phi0)
    d_ac = zeta * (ac - Phi0) - (np.sin(ac) - np.sin(Phi0))
    ret_mask = d_ac < -1e-12
    idx = idx[ret_mask]
    if len(idx) == 0:
        return np.array([], dtype=int), np.array([]), np.array([]), np.array([])

    zeta = zeta[ret_mask]; ac = ac[ret_mask]; Phi0 = Phi0[ret_mask]; vz_r = vz[idx]
    lo = -ac.copy(); hi = ac.copy(); pp = 0.5 * (lo + hi)
    for _ in range(18):
        f = zeta * (pp - Phi0) - (np.sin(pp) - np.sin(Phi0))
        df = zeta - np.cos(pp)
        lo = np.where(f > 0, pp, lo)
        hi = np.where(f <= 0, pp, hi)
        pp_new = pp - f / np.where(np.abs(df) > 1e-12, df, -1.0)
        in_br = (pp_new > lo) & (pp_new < hi)
        pp = np.where(in_br, pp_new, 0.5 * (lo + hi))

    xip = ((1.0 + beta_d) * (zeta - beta_d * np.cos(pp))) / ((1.0 - beta_d) * (zeta + beta_d * np.cos(pp)))
    denp = np.sqrt(np.maximum(1e-30, zeta ** 2 - (beta_d * np.cos(pp)) ** 2))
    szb = np.sqrt(np.maximum(0.0, zeta ** 2 - beta_d ** 2))
    sgn_par = np.where(vz_r >= 0.0, 1.0, -1.0)
    wp_par = sgn_par * np.sqrt(xip) * szb / denp
    wp_perp = np.sqrt(xip) * (beta_d * np.sin(pp)) / denp
    G = (zeta + beta_d * np.cos(pp)) / (zeta + beta_d * np.cos(Phi0))
    return idx, wp_par, wp_perp, G


# =============================================================================
# CHECK 1: EXACT PDE, BI-ORTHOGONALITY, JACOBIAN & EQ. (B11) TYPO
# =============================================================================

def check_1_exact_identities():
    print("=" * 78)
    print("CHECK 1: Exact Upstream PDE, Bi-Orthogonality, Jacobian & KR&H Eq. (B11)")
    print("=" * 78)
    h = 1e-5
    pts = [(0.31, 0.43), (-0.53, 0.67), (0.87, -0.79), (0.17, -1.13)]
    max_pde_err = 0.0
    for eta_s in [-1.20, 0.0, 1.37]:
        for k in range(3):
            for m in range(4):
                N = 2 * k + m
                Lam = lambda_N(N, eta_s)
                for wp, wt in pts:
                    f0 = eval_Q_single(k, m, eta_s, wp, wt)
                    lap = (
                        eval_Q_single(k, m, eta_s, wp + h, wt)
                        + eval_Q_single(k, m, eta_s, wp - h, wt)
                        + eval_Q_single(k, m, eta_s, wp, wt + h)
                        + eval_Q_single(k, m, eta_s, wp, wt - h)
                        - 4.0 * f0
                    ) / (h * h)
                    dfdy = (eval_Q_single(k, m, eta_s, wp, wt + h) - eval_Q_single(k, m, eta_s, wp, wt - h)) / (2.0 * h)
                    rhs = 0.25 * lap - 0.5 * eta_s * dfdy
                    lhs = Lam * (1.0 - wp * wp - wt * wt) * f0
                    err = abs(rhs - lhs) / (abs(lhs) + 1e-12)
                    max_pde_err = max(max_pde_err, err)
    print(f"  [1a] Finite-difference PDE residual (eta_s in [-1.2, 0, 1.37], N<=7): max rel err = {max_pde_err:.3e}")
    assert max_pde_err < 1e-5

    # Exact bi-orthogonality check int_{R^2} Qbar_i (xi - 1) Q_j d^2w = D_{ii} delta_{ij}
    # Note Qbar_i Q_j = psi_i psi_j (exp(+-eta_s w_perp) cancels identically!), so integrate in polar (xi, phi)
    # via Gauss-Laguerre in z_scale * xi and uniform FFT/trapezoid in phi!
    eta_test = 1.37
    modes4 = build_mode_list(4)
    M4 = len(modes4)
    # Use Gauss-Legendre on xi in [0, 14] (psi^2 ~ exp(-Omega*xi) < 1e-16 at xi=14 since Omega >= 2.7)
    u_gl, w_gl = np.polynomial.legendre.leggauss(120)
    xi_q = 7.0 * (u_gl + 1.0)
    w_xi = 7.0 * w_gl
    phi_q = np.linspace(0.0, 2.0 * math.pi, 32, endpoint=False)
    dphi = 2.0 * math.pi / len(phi_q)
    XI, PH = np.meshgrid(xi_q, phi_q, indexing="ij")
    WXI, _ = np.meshgrid(w_xi, phi_q, indexing="ij")
    wt_2d = 0.5 * WXI.ravel() * dphi
    wp_2d = np.sqrt(XI.ravel()) * np.cos(PH.ravel())
    wt_2d_y = np.sqrt(XI.ravel()) * np.sin(PH.ravel())
    psi_2d = psi_matrix(modes4, eta_test, wp_2d, wt_2d_y)
    G_mat = (psi_2d * (wt_2d * (XI.ravel() - 1.0))) @ psi_2d.T
    D_exact = np.diag([D_norm_exact(N, eta_test) for _, _, N in modes4])
    max_bio_err = float(np.max(np.abs(G_mat - D_exact)))
    print(f"  [1b] Exact bi-orthogonality int Qbar_i (xi-1) Q_j d^2w = D_ii delta_ij (eta_s={eta_test}): max err = {max_bio_err:.3e}")
    assert max_bio_err < 1e-12

    # Exact Jacobian check and KR&H (2023) Eq. (B11) factor (1+beta_d)/(1-beta_d) check
    beta_d = 1.0 / 3.0
    h_j = 1e-6

    def xi_phi(vz, Phi):
        bp = math.sqrt(1.0 - vz * vz)
        zeta = beta_d / bp
        xi = ((1.0 + beta_d) * (zeta - beta_d * math.cos(Phi))) / ((1.0 - beta_d) * (zeta + beta_d * math.cos(Phi)))
        phi = math.atan2(beta_d * math.sin(Phi), math.sqrt(zeta * zeta - beta_d * beta_d))
        return xi, phi

    jac_target = 4.0 * (1.0 + beta_d) / ((1.0 - beta_d) ** 2)
    max_jac_err = 0.0
    for vz, Phi in [(0.3, -2.0), (0.6, -1.7), (0.8, -1.4)]:
        x0, _ = xi_phi(vz, Phi)
        xvp, pvp = xi_phi(vz + h_j, Phi); xvm, pvm = xi_phi(vz - h_j, Phi)
        xpp, ppp = xi_phi(vz, Phi + h_j); xpm, ppm = xi_phi(vz, Phi - h_j)
        J = abs(((xvp - xvm) / (2 * h_j)) * ((ppp - ppm) / (2 * h_j)) - ((xpp - xpm) / (2 * h_j)) * ((pvp - pvm) / (2 * h_j)))
        vx = math.sqrt(1.0 - vz * vz) * math.cos(Phi)
        ratio = ((x0 - 1.0) * J) / ((beta_d - vx) / ((1.0 + vx) ** 3))
        max_jac_err = max(max_jac_err, abs(ratio - jac_target) / jac_target)
    print(f"  [1c] Singularity-free Jacobian (xi-1)dxi dphi / [(bd-vx)/(1+vx)^3 dvz dPhi] = {jac_target:.1f}: rel err = {max_jac_err:.3e}")
    assert max_jac_err < 1e-8

    arr = downstream_map_quadrature(beta_d, n_vz=30, n_phi0=30, power=2.0)
    w0p, w0t, _, _, G_ex, _, zeta, phi0, phip, _, _ = arr.T
    xi0 = w0p ** 2 + w0t ** 2
    G_B11 = (zeta + beta_d * np.cos(phip)) * ((1.0 - beta_d) * xi0 + (1.0 + beta_d)) / (2.0 * (1.0 - beta_d) * zeta)
    b11_ratios = G_B11 / G_ex
    expected_b11_factor = (1.0 + beta_d) / (1.0 - beta_d)
    b11_err = float(np.max(np.abs(b11_ratios - expected_b11_factor)))
    print(f"  [1d] KR&H (2023) Eq. (B11) typo ratio G_B11 / G_exact = {b11_ratios[0]:.10f} (exact (1+bd)/(1-bd) = {expected_b11_factor:.1f}, max diff = {b11_err:.2e})")
    assert b11_err < 1e-12


# =============================================================================
# CHECK 2: EDGE 1 SPECTRUM s(eta_s, beta_d), PERTURBATION, TRAPPING, ASYMPTOTICS & SMC
# =============================================================================

def smc_edge1(eta_s, beta_d, s_ref, n_part=3500, n_cycles=34, dt_near=1.5e-4, seed=101):
    """Independent tilted Sequential Monte Carlo (Perron-Frobenius) for Edge 1 (eta_d = infinity)."""
    rng = np.random.default_rng(seed)
    r = np.sqrt(rng.random(n_part)) * 0.9
    th = rng.uniform(0.0, 2.0 * math.pi, n_part)
    wp = r * np.cos(th)
    wt = r * np.sin(th)
    dt_cap = 0.015 / max(abs(eta_s), 1.0)
    dt_lo = min(dt_near, dt_cap)
    dt_mid = min(1.5e-3, dt_cap)
    dt_hi = min(6.0e-3, dt_cap)

    log_lams = []
    lnG_means = []
    for cyc in range(n_cycles):
        x = np.zeros(n_part, dtype=np.float64)
        w_par = wp.copy()
        w_perp = wt.copy()
        alive = np.ones(n_part, dtype=bool)
        out_par = np.empty(n_part)
        out_perp = np.empty(n_part)
        while np.any(alive):
            ia = np.where(alive)[0]
            m = len(ia)
            x_old = x[ia]
            r2 = w_par[ia] ** 2 + w_perp[ia] ** 2
            # Predictable (adapted) step size: ultra-fine near shock x=0, larger deep upstream
            dt_p = np.where(x_old < 0.008, dt_lo, np.where(x_old < 0.08, dt_mid, dt_hi))
            sig = np.sqrt(0.5 * dt_p)
            x_new = x_old + (1.0 - r2) * dt_p
            dw1 = rng.standard_normal(m) * sig
            dw2 = 0.5 * eta_s * dt_p + rng.standard_normal(m) * sig
            crossed = (x_new <= 0.0) & (x_old >= 0.0)
            if np.any(crossed):
                ic = ia[crossed]
                frac = x_old[crossed] / np.maximum(x_old[crossed] - x_new[crossed], 1e-30)
                out_par[ic] = w_par[ic] + frac * dw1[crossed]
                out_perp[ic] = w_perp[ic] + frac * dw2[crossed]
                alive[ic] = False
            still = ~crossed
            if np.any(still):
                is_ = ia[still]
                x[is_] = x_new[still]
                w_par[is_] = w_par[is_] + dw1[still]
                w_perp[is_] = w_perp[is_] + dw2[still]

        ret_idx, new_wp, new_wt, G = downstream_return_vec(out_par, out_perp, beta_d)
        w = np.zeros(n_part, dtype=np.float64)
        w[ret_idx] = G ** (s_ref - 3.0)
        lam_c = float(np.mean(w))
        if cyc >= 8:
            log_lams.append(math.log(lam_c))
            w_r = w[ret_idx] / np.sum(w[ret_idx])
            lnG_means.append(float(np.sum(w_r * np.log(G))))
        probs = w[ret_idx] / np.sum(w[ret_idx])
        cdf = np.cumsum(probs)
        u = rng.random() / n_part + np.arange(n_part) / n_part
        picks = np.clip(np.searchsorted(cdf, u), 0, len(ret_idx) - 1)
        wp = new_wp[picks]
        wt = new_wt[picks]

    ll = np.array(log_lams)
    mean_ll = float(np.mean(ll))
    sem_ll = float(np.std(ll, ddof=1) / math.sqrt(len(ll)))
    mean_lnG = float(np.mean(lnG_means))
    return s_ref - mean_ll / mean_lnG, sem_ll / mean_lnG


def alpha_graz_exact(bd):
    bd_crit = math.sqrt(2.0) - 1.0
    if bd >= bd_crit:
        return 2.0 / (1.0 - bd), bd
    z_star = (-bd + math.sqrt(4.0 * bd + 5.0 * bd * bd)) / (2.0 * (1.0 + bd))
    val = (1.0 / math.sqrt(1.0 - bd * bd)) * (1.0 + bd / z_star) * math.sqrt((1.0 + z_star) / (1.0 - z_star))
    return val, z_star


def check_2_edge1_full():
    print("\n" + "=" * 78)
    print("CHECK 2: Edge 1 s(eta_s, beta_d), Perturbation, Trapping, Asymptotics & SMC")
    print("=" * 78)
    beta_d = 1.0 / 3.0
    arr_13 = downstream_map_quadrature(beta_d, n_vz=55, n_phi0=70, power=2.0)

    # 2a. Truncation convergence at eta_s = 0, beta_d = 1/3 (KR&H 2023 benchmark: s = 4.17)
    print("  [2a] Truncation convergence at eta_s = 0, beta_d = 1/3:")
    s0_conv = {}
    for N_max in [2, 4, 6, 8, 10, 14, 18]:
        r, l2, _, _, _ = find_s_edge1(0.0, beta_d, N_max, arr_13, 3.8, 4.6, n_grid=25)
        s0_conv[N_max] = r
        print(f"       N_max={N_max:2d} (M={len(build_mode_list(N_max)):3d}): s = {r:.6f} (L2_res = {l2:.3e})")
    assert abs(s0_conv[14] - 4.17032) < 5e-4
    assert abs(s0_conv[18] - s0_conv[14]) < 3e-4

    # 2b. Exact first-order perturbation theory ds/d(eta_s)|_0 across beta_d
    print("  [2b] Exact first-order perturbation theory ds/d(eta_s)|_0 vs central FD:")
    for bd in [0.1, 0.2, 1.0 / 3.0, 0.5, 0.7]:
        arr = arr_13 if abs(bd - beta_d) < 1e-12 else downstream_map_quadrature(bd, n_vz=50, n_phi0=65, power=2.0)
        N_p = 12
        s0, _, _, a, b = find_s_edge1(0.0, bd, N_p, arr, 3.05, 8.0, n_grid=55)
        modes = build_mode_list(N_p)
        w0p, w0t, wpp, wpt, G, wt, *_ = arr.T
        psi0 = psi_matrix(modes, 0.0, w0p, w0t)
        psip = psi_matrix(modes, 0.0, wpp, wpt)
        lnG = np.log(G); dw = wpt - w0t
        dA_deta = -(psi0 * (wt * dw * G ** (-s0))) @ psip.T - (psip * (wt * dw * G ** (s0 - 3.0))) @ psi0.T
        dA_ds = +(psi0 * (wt * lnG * G ** (-s0))) @ psip.T + (psip * (wt * lnG * G ** (s0 - 3.0))) @ psi0.T
        c1_ex = float(-(b @ dA_deta @ a) / (b @ dA_ds @ a))
        h = 1e-3
        sp, *_ = find_s_edge1(+h, bd, N_p, arr, s0 - 0.1, s0 + 0.1, n_grid=15)
        sm, *_ = find_s_edge1(-h, bd, N_p, arr, s0 - 0.1, s0 + 0.1, n_grid=15)
        c1_fd = (sp - sm) / (2.0 * h)
        c2_fd = (sp - 2.0 * s0 + sm) / (h * h)
        diff = abs(c1_ex - c1_fd)
        print(f"       beta_d={bd:.4f}: s(0)={s0:.6f}, c1_exact={c1_ex:.6f}, c1_FD={c1_fd:.6f} (diff={diff:.2e}), s''(0)={c2_fd:.4f}")
        assert diff < 1e-6

    # 2c. Full Edge 1 table s(eta_s, 1/3) for eta_s in [-8, +15]
    print("  [2c] Full Edge 1 spectral index s(eta_s, beta_d = 1/3):")
    edge1_vals = {}
    eta_list = [-8.0, -6.0, -4.0, -2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 15.0]
    for e in eta_list:
        N_use = 14 if abs(e) <= 4.0 else (18 if e <= 10.0 else 22)
        if e < 0:
            lo, hi = 3.00001, 4.25
        elif e == 0:
            lo, hi = 3.8, 4.6
        else:
            g = 3.5 + 2.97 * e
            lo, hi = max(3.5, g - 2.0), g + 2.0
        r, l2, pk, _, _ = find_s_edge1(e, beta_d, N_use, arr_13, lo, hi, n_grid=35)
        edge1_vals[e] = r
        print(f"       eta_s={e:+6.2f} (N={N_use:2d}): s={r:10.6f}, p=s-2={r-2:9.6f} (L2={l2:.2e}, z*={pk[0]:.3f})")
    assert edge1_vals[-8.0] < 3.002 and edge1_vals[-8.0] > 3.0
    assert abs(edge1_vals[1.0] - 6.3737) < 1e-3
    assert abs(edge1_vals[2.0] - 9.1610) < 1e-3
    assert abs(edge1_vals[10.0] - 32.8055) < 2e-3

    # 2d. Independent Tilted SMC verification of Edge 1 across reversed & uniform polarity!
    print("  [2d] Independent Tilted SMC verification of Edge 1 (beta_d = 1/3):")
    for idx_s, e in enumerate([-0.5, 0.0, 0.5, 1.0, 2.0]):
        s_gal = edge1_vals[e]
        s_mc, s_err = smc_edge1(e, beta_d, s_gal, n_part=3500, n_cycles=34, dt_near=1.5e-4, seed=300 + idx_s)
        z = (s_mc - s_gal) / s_err
        print(f"       eta_s={e:+5.2f}: s_Gal={s_gal:.5f}, s_SMC={s_mc:.5f} +- {s_err:.5f} ({z:+.2f} sigma)")
        assert abs(z) < 3.0, f"SMC mismatch at eta_s={e}: z={z}"

    # 2e. Universal reversed-polarity topological trapping M_up^{(-)}(U) subset R + scatter-free bd_sf
    # Exact algebraic proof: d(zeta, alpha, -2*alpha) = -cos(alpha)*g(alpha) < 0 where g'(alpha) = (1-cos)^2(1+2cos)/cos^2 > 0
    alphas = np.linspace(1e-2, 0.5 * math.pi - 1e-5, 5000)
    ineq = np.sin(alphas) + np.sin(2.0 * alphas) - 3.0 * alphas * np.cos(alphas)
    assert np.all(ineq > 0.0)
    rng = np.random.default_rng(7)
    r_u = np.sqrt(rng.random(20000)); th_u = rng.uniform(0.0, 2.0 * math.pi, 20000)
    wp_u, wt_u = r_u * np.cos(th_u), r_u * np.sin(th_u)
    w0p_u = wp_u
    w0t_u = -0.5 * (wt_u + np.sqrt(np.maximum(0.0, 12.0 * (1.0 - wp_u ** 2) - 3.0 * wt_u ** 2)))
    for bd in [0.1, 1.0 / 3.0, 0.5, 0.7, 0.9, 0.99]:
        ret, *_ = downstream_return_vec(w0p_u, w0t_u, bd)
        assert len(ret) == len(wp_u), f"Trapping failed at bd={bd}"
    print(f"  [2e] Universal reversed-polarity trapping M_up^(-)(U) subset R verified: 100.00% across beta_d in [0.1, 0.99]")

    # Exact scatter-free uniform-polarity threshold beta_d^{sf}
    def g_sf(bd):
        ac = math.acos(bd)
        pc = optimize.brentq(lambda p0: bd * (ac - p0) - (math.sin(ac) - math.sin(p0)), -2 * math.pi + ac + 1e-13, -ac - 1e-13)
        if pc >= -math.pi:
            return 100.0
        xi_c = ((1.0 + bd) / (1.0 - bd)) * (1.0 - math.cos(pc)) / (1.0 + math.cos(pc))
        return math.sqrt(xi_c) - 2.0

    bd_sf = optimize.brentq(g_sf, 0.01, 0.20, xtol=1e-12)
    print(f"  [2f] Exact uniform-polarity scatter-free touching threshold: beta_d_sf = {bd_sf:.8f}")
    assert abs(bd_sf - 0.03264769) < 1e-7

    # 2g. Large-eta_s critical phase transition at beta_d,c = sqrt(2) - 1
    print("  [2g] Large-eta_s grazing slope alpha_inf(beta_d) & pitch-angle tilting transition at beta_d,c = sqrt(2)-1:")
    for bd in [0.25, 1.0 / 3.0, math.sqrt(2.0) - 1.0, 0.50, 0.60]:
        ag, zs = alpha_graz_exact(bd)
        arr = arr_13 if abs(bd - beta_d) < 1e-12 else downstream_map_quadrature(bd, n_vz=45, n_phi0=60, power=2.0)
        s8, *_ = find_s_edge1(8.0, bd, 18, arr, max(3.5, 3.0 + ag * 8.0 - 4.0), 3.0 + ag * 8.0 + 4.0, n_grid=30)
        s12, _, pk12, _, _ = find_s_edge1(12.0, bd, 18, arr, max(3.5, 3.0 + ag * 12.0 - 4.0), 3.0 + ag * 12.0 + 4.0, n_grid=30)
        sl = (s12 - s8) / 4.0
        vz_star = math.sqrt(max(0.0, 1.0 - (bd / zs) ** 2))
        print(f"       beta_d={bd:.4f}: alpha_inf={ag:.6f} (z*={zs:.4f}, |vz*|={vz_star:.4f}), 2/(1-bd)={2/(1-bd):.6f}, ds/deta[8,12]={sl:.5f}")
        assert abs(sl - ag) / ag < 0.015
    return edge1_vals


# =============================================================================
# CHECK 3: COMPLETE EDGE 2 (eta_d = 0) & EXACT GIBBS-FREE CORNER 3 + SMC
# =============================================================================

def downstream_eigenmodes(beta_d, m, L_max):
    """Exact tridiagonal symmetric eigenmodes of (mu - beta_d) Lambda Y = L_m Y."""
    ls = np.arange(m, m + L_max, dtype=np.float64)
    l_off = ls[:-1]
    off = np.sqrt(((l_off + 1.0) ** 2 - m ** 2) / ((2.0 * l_off + 1.0) * (2.0 * l_off + 3.0)))
    if m == 0:
        b01 = off[0]
        ls_sub = ls[1:]
        B_eff = np.diag(np.full(len(ls_sub), -beta_d))
        B_eff[0, 0] += (b01 * b01) / beta_d
        for i in range(len(ls_sub) - 1):
            B_eff[i, i + 1] = off[i + 1]; B_eff[i + 1, i] = off[i + 1]
        inv_sq = 1.0 / np.sqrt(ls_sub * (ls_sub + 1.0))
        evals, evecs = linalg.eigh((inv_sq[:, None] * B_eff) * inv_sq[None, :])
        lams = -1.0 / evals
        V_sub = inv_sq[:, None] * evecs
        V_full = np.vstack([(b01 / beta_d) * V_sub[0:1, :], V_sub])
    else:
        B = np.diag(np.full(len(ls), -beta_d))
        for i in range(len(ls) - 1):
            B[i, i + 1] = off[i]; B[i + 1, i] = off[i]
        inv_sq = 1.0 / np.sqrt(ls * (ls + 1.0))
        evals, evecs = linalg.eigh((inv_sq[:, None] * B) * inv_sq[None, :])
        lams = -1.0 / evals
        V_full = inv_sq[:, None] * evecs
    forb = np.where(lams < 0.0)[0]
    pos = np.where(lams > 0.0)[0]
    order_f = forb[np.argsort(-lams[forb])]
    order_p = pos[np.argsort(lams[pos])]
    return lams[order_f], V_full[:, order_f], lams[order_p]


def eval_orthonormal_Plm(m, L_max, mu):
    mu = np.asarray(mu, dtype=np.float64)
    out = np.empty((L_max, len(mu)), dtype=np.float64)
    log_cm = 0.5 * (math.lgamma(2 * m + 2) - (2 * m + 1) * math.log(2.0) - 2.0 * math.lgamma(m + 1))
    out[0] = math.exp(log_cm) * ((1.0 - mu * mu) ** (0.5 * m))
    if L_max == 1:
        return out
    a_prev = 0.0
    for idx in range(L_max - 1):
        l = m + idx
        a_cur = math.sqrt(((l + 1.0) ** 2 - m ** 2) / ((2.0 * l + 1.0) * (2.0 * l + 3.0)))
        out[idx + 1] = (mu * out[idx]) / a_cur if idx == 0 else (mu * out[idx] - a_prev * out[idx - 1]) / a_cur
        a_prev = a_cur
    return out


def solve_corner3(beta_d=1.0 / 3.0, N_deg=12, L_leg=70, n_r=40, n_th=48):
    """Exact Gibbs-free negative-mode projection on smooth disk U for Corner 3 (eta_s=inf, eta_d=0)."""
    ux, wx = np.polynomial.legendre.leggauss(n_r)
    ut, wt = np.polynomial.legendre.leggauss(n_th)
    xi_p = 0.5 * (ux + 1.0); w_xi = 0.5 * wx
    phi_p = -0.5 * math.pi + math.pi * 0.5 * (ut + 1.0); w_phi = 0.5 * math.pi * wt
    XI, PH = np.meshgrid(xi_p, phi_p, indexing="ij")
    WXI, WPH = np.meshgrid(w_xi, w_phi, indexing="ij")
    xi_arr = XI.ravel(); phi_arr = PH.ravel(); w_d2w = (WXI * WPH).ravel()
    r_arr = np.sqrt(xi_arr); w_par = r_arr * np.cos(phi_arr); w_perp = r_arr * np.sin(phi_arr)

    w0_par = w_par
    w0_perp = 0.5 * (-w_perp + np.sqrt(np.maximum(0.0, 12.0 * (1.0 - w_par ** 2) - 3.0 * w_perp ** 2)))
    xi0 = w0_par ** 2 + w0_perp ** 2
    phi0 = np.arctan2(w0_perp, w0_par)
    mu_p = ((1.0 + beta_d) - (1.0 - beta_d) * xi_arr) / ((1.0 + beta_d) + (1.0 - beta_d) * xi_arr)
    mu_0 = ((1.0 + beta_d) - (1.0 - beta_d) * xi0) / ((1.0 + beta_d) + (1.0 - beta_d) * xi0)
    G_up = ((1.0 + beta_d) + (1.0 - beta_d) * xi0) / ((1.0 + beta_d) + (1.0 - beta_d) * xi_arr)
    wt_flux = w_d2w * (1.0 - xi_arr) / (((1.0 + beta_d) + (1.0 - beta_d) * xi_arr) ** 3)

    pairs = [( (deg - m) // 2, m ) for deg in range(N_deg + 1) for m in range(deg % 2, deg + 1, 2)]
    M_dim = len(pairs)
    B_mat = np.empty((M_dim, len(xi_arr)))
    Zp_mat = np.empty((M_dim, len(xi_arr)))
    Z0_mat = np.empty((M_dim, len(xi_arr)))
    eig_c = {}; pp_c = {}; p0_c = {}
    for m in range(N_deg + 1):
        _, V_f, _ = downstream_eigenmodes(beta_d, m, L_leg)
        eig_c[m] = V_f
        pp_c[m] = eval_orthonormal_Plm(m, L_leg, mu_p)
        p0_c[m] = eval_orthonormal_Plm(m, L_leg, mu_0)
    for idx, (n, m) in enumerate(pairs):
        ap = np.cos(m * phi_arr) if (m % 2 == 0) else np.sin(m * phi_arr)
        a0 = np.cos(m * phi0) if (m % 2 == 0) else np.sin(m * phi0)
        B_mat[idx] = (r_arr ** m) * special.eval_jacobi(n, 0, m, 2.0 * xi_arr - 1.0) * ap
        v = eig_c[m][:, n]
        Zp_mat[idx] = (v @ pp_c[m]) * ap
        Z0_mat[idx] = (v @ p0_c[m]) * a0

    def signed_sv(s):
        M = ((Zp_mat - (G_up ** (s - 3.0)) * Z0_mat) * wt_flux) @ B_mat.T
        sign, _ = np.linalg.slogdet(M)
        sv = np.linalg.svd(M, compute_uv=False)
        return sign * sv[-1] / sv[0]

    grid = np.linspace(3.15, 6.0, 50)
    vals = [signed_sv(s) for s in grid]
    for i in range(len(grid) - 1):
        if vals[i] * vals[i + 1] < 0:
            return optimize.brentq(signed_sv, grid[i], grid[i + 1], xtol=1e-12)
    return None


def solve_edge2(eta_s, beta_d=1.0 / 3.0, N_max=10, L_leg=60, n_mu=90, n_ph=48):
    """Exact spectral solution along Edge 2 (arbitrary eta_s, eta_d = 0)."""
    mu_nodes, mu_wts = np.polynomial.legendre.leggauss(n_mu)
    phi_nodes, phi_wts = np.polynomial.legendre.leggauss(n_ph)
    phi_nodes = -0.5 * math.pi + math.pi * 0.5 * (phi_nodes + 1.0)
    phi_wts = 0.5 * math.pi * phi_wts
    MU, PH = np.meshgrid(mu_nodes, phi_nodes, indexing="ij")
    WMU, WPH = np.meshgrid(mu_wts, phi_wts, indexing="ij")
    mu_arr = MU.ravel(); phi_arr = PH.ravel()
    wt_all = (mu_arr - beta_d) * (WMU * WPH).ravel()
    xi_arr = ((1.0 + beta_d) / (1.0 - beta_d)) * (1.0 - mu_arr) / (1.0 + mu_arr)
    r_arr = np.sqrt(xi_arr); w_perp = r_arr * np.sin(phi_arr)

    modes = build_mode_list(N_max)
    M_dim = len(modes)
    max_m = max(m for _, m, _ in modes)
    ang_c = {m: (np.cos(m * phi_arr) if m % 2 == 0 else np.sin(m * phi_arr)) for m in range(max_m + 1)}
    Q_all = np.empty((M_dim, len(mu_arr)))
    for idx, (k, m, N) in enumerate(modes):
        Om = omega_N(N, eta_s)
        z = Om * xi_arr
        log_norm = 0.5 * (math.log(2.0 * Om) + math.lgamma(k + 1) - math.lgamma(k + m + 1))
        norm_ang = 1.0 / math.sqrt(2.0 * math.pi) if m == 0 else 1.0 / math.sqrt(math.pi)
        L_val = special.eval_genlaguerre(k, m, z)
        expo = log_norm + (0.5 * m * np.log(np.maximum(z, 1e-300)) if m > 0 else 0.0) - 0.5 * z + eta_s * w_perp
        Q_all[idx] = np.where(expo > -700.0, norm_ang * np.exp(np.maximum(expo, -700.0)) * L_val * ang_c[m], 0.0)

    Z_all = np.empty((M_dim, len(mu_arr)))
    eig_c = {}; plm_c = {}
    for m in range(max_m + 1):
        _, V_f, _ = downstream_eigenmodes(beta_d, m, L_leg)
        eig_c[m] = V_f; plm_c[m] = eval_orthonormal_Plm(m, L_leg, mu_arr)
    for idx, (k, m, N) in enumerate(modes):
        Z_all[idx] = (eig_c[m][:, k] @ plm_c[m]) * ang_c[m]

    inv_1pmu = 1.0 / (1.0 + mu_arr)

    def signed_sv(s):
        M = (Z_all * (wt_all * (inv_1pmu ** s))) @ Q_all.T
        sign, _ = np.linalg.slogdet(M)
        sv = np.linalg.svd(M, compute_uv=False)
        return sign * sv[-1] / sv[0]

    grid = np.linspace(4.0, 4.5, 25)
    vals = [signed_sv(s) for s in grid]
    for i in range(len(grid) - 1):
        if vals[i] * vals[i + 1] < 0:
            return optimize.brentq(signed_sv, grid[i], grid[i + 1], xtol=1e-11)
    return None


def smc_corner3(beta_d=1.0 / 3.0, n_part=3500, n_cycles=40, s_ref=4.298137, seed=123):
    """Independent tilted SMC verification of Corner 3 (exact M_up + 3D spherical diffusion)."""
    rng = np.random.default_rng(seed)
    mu = rng.uniform(beta_d + 0.05, 0.98, n_part)
    phi = rng.uniform(-math.pi, math.pi, n_part)
    s_th = np.sqrt(1.0 - mu * mu)
    nx = mu; ny = -s_th * np.sin(phi); nz = s_th * np.cos(phi)

    log_lams = []; G_hist = []
    for cyc in range(n_cycles):
        xi_p = ((1.0 + beta_d) / (1.0 - beta_d)) * (1.0 - nx) / (1.0 + nx)
        phi_p = np.arctan2(-ny, nz)
        rp = np.sqrt(xi_p)
        wp_par = rp * np.cos(phi_p); wp_perp = rp * np.sin(phi_p)
        w0_par = wp_par
        w0_perp = 0.5 * (-wp_perp + np.sqrt(np.maximum(0.0, 12.0 * (1.0 - wp_par ** 2) - 3.0 * wp_perp ** 2)))
        xi_0 = w0_par ** 2 + w0_perp ** 2; phi_0 = np.arctan2(w0_perp, w0_par)
        G_up = ((1.0 + beta_d) + (1.0 - beta_d) * xi_0) / ((1.0 + beta_d) + (1.0 - beta_d) * xi_p)

        nx = ((1.0 + beta_d) - (1.0 - beta_d) * xi_0) / ((1.0 + beta_d) + (1.0 - beta_d) * xi_0)
        s0 = np.sqrt(np.maximum(0.0, 1.0 - nx * nx))
        ny = -s0 * np.sin(phi_0); nz = s0 * np.cos(phi_0)

        x = np.zeros(n_part)
        alive = np.ones(n_part, dtype=bool); returned = np.zeros(n_part, dtype=bool)
        out_nx = np.empty(n_part); out_ny = np.empty(n_part); out_nz = np.empty(n_part)
        while np.any(alive):
            ia = np.where(alive)[0]; m = len(ia); x_old = x[ia]
            dt_p = np.where(x_old > -0.02, 2e-4, np.where(x_old > -0.25, 2e-3, 1e-2))
            sig_p = np.sqrt(2.0 * dt_p)
            x_new = x_old + (nx[ia] - beta_d) * dt_p
            gx = rng.standard_normal(m); gy = rng.standard_normal(m); gz = rng.standard_normal(m)
            dot = gx * nx[ia] + gy * ny[ia] + gz * nz[ia]
            nnx = nx[ia] + (gx - dot * nx[ia]) * sig_p
            nny = ny[ia] + (gy - dot * ny[ia]) * sig_p
            nnz = nz[ia] + (gz - dot * nz[ia]) * sig_p
            invn = 1.0 / np.sqrt(nnx * nnx + nny * nny + nnz * nnz)
            nnx *= invn; nny *= invn; nnz *= invn
            hit = (x_new >= 0.0) & (x_old <= 0.0)
            esc = x_new < -5.0
            if np.any(hit):
                ih = ia[hit]
                frac = (-x_old[hit]) / np.maximum(x_new[hit] - x_old[hit], 1e-30)
                hx = nx[ih] + frac * (nnx[hit] - nx[ih])
                hy = ny[ih] + frac * (nny[hit] - ny[ih])
                hz = nz[ih] + frac * (nnz[hit] - nz[ih])
                hn = 1.0 / np.sqrt(hx * hx + hy * hy + hz * hz)
                out_nx[ih] = hx * hn; out_ny[ih] = hy * hn; out_nz[ih] = hz * hn
                returned[ih] = True; alive[ih] = False
            if np.any(esc):
                alive[ia[esc]] = False
            cont = (~hit) & (~esc)
            if np.any(cont):
                ic = ia[cont]
                x[ic] = x_new[cont]; nx[ic] = nnx[cont]; ny[ic] = nny[cont]; nz[ic] = nnz[cont]

        w = np.where(returned, G_up ** (s_ref - 3.0), 0.0)
        if cyc >= 8:
            log_lams.append(math.log(float(np.mean(w))))
            G_hist.append(float(np.sum((w / np.sum(w)) * np.log(G_up))))
        probs = w / np.sum(w)
        cdf = np.cumsum(probs)
        picks = np.clip(np.searchsorted(cdf, rng.random() / n_part + np.arange(n_part) / n_part), 0, n_part - 1)
        nx = out_nx[picks]; ny = out_ny[picks]; nz = out_nz[picks]

    ll = np.array(log_lams)
    mean_lnG = float(np.mean(G_hist))
    return s_ref - float(np.mean(ll)) / mean_lnG, float(np.std(ll, ddof=1) / math.sqrt(len(ll))) / mean_lnG


def check_3_edge2_and_corner3():
    print("\n" + "=" * 78)
    print("CHECK 3: Complete Edge 2 (eta_d = 0) & Exact Gibbs-Free Corner 3 + SMC")
    print("=" * 78)
    beta_d = 1.0 / 3.0
    lams_f, _, lams_p = downstream_eigenmodes(beta_d, 0, 60)
    print(f"  [3a] Downstream m=0 eigenvalues (beta_d=1/3): Lambda_pos[:2]={np.round(lams_p[:2], 6)} (Kirk+00: 7.247245, 21.727737)")
    print(f"       Forbidden Lambda_neg[:3]={np.round(lams_f[:3], 6)}")
    assert abs(lams_p[0] - 7.247245) < 1e-5

    # Edge 2 curve & evenness check
    print("  [3b] Edge 2 spectral index s(eta_s; eta_d = 0, beta_d = 1/3) [N_max = 10]:")
    e2 = {}
    for eta in [-1.0, 0.0, 0.2, 0.5, 1.0, 2.0, 4.0, 8.0]:
        r = solve_edge2(eta, beta_d, N_max=10)
        e2[eta] = r
        print(f"       eta_s={eta:+5.1f}: s = {r:.6f}")
    assert abs(e2[0.0] - 4.226979) < 1e-5
    assert abs(e2[-1.0] - e2[+1.0]) < 1e-9, "Edge 2 must be strictly even in eta_s!"
    print(f"       Verified even symmetry |s(-1) - s(+1)| = {abs(e2[-1.0] - e2[+1.0]):.2e}")

    # Corner 3 Gibbs-free spectral convergence
    print("  [3c] Corner 3 (eta_s = inf, eta_d = 0) Gibbs-free convergence (beta_d = 1/3):")
    c3 = {}
    for nd in [2, 4, 6, 8, 10, 12, 14]:
        r = solve_corner3(beta_d, N_deg=nd)
        c3[nd] = r
        print(f"       N_deg={nd:2d}: s_Corner3 = {r:.8f}")
    assert abs(c3[14] - 4.298137) < 5e-6
    assert abs(c3[14] - c3[10]) < 1e-5
    # Also Corner 3 across beta_d
    print("  [3d] Corner 3 across beta_d (N_deg = 12):")
    for bd in [0.1, 0.2, 1.0 / 3.0, 0.5]:
        r = solve_corner3(bd, N_deg=12)
        print(f"       beta_d={bd:.4f}: s_Corner3 = {r:.6f}")

    # Independent SMC verification of Corner 3
    s_mc, s_err = smc_corner3(beta_d, n_part=3500, n_cycles=40, s_ref=c3[14], seed=123)
    z = (s_mc - c3[14]) / s_err
    print(f"  [3e] Independent Tilted SMC verification of Corner 3: s_SMC = {s_mc:.5f} +- {s_err:.5f} vs {c3[14]:.6f} ({z:+.2f} sigma)")
    assert abs(z) < 3.0


# =============================================================================
# CHECK 4: EXACT NON-WKB WEIBEL CUTOFF SPECTRUM + NON-LOCAL JUMP + MC
# =============================================================================

def exact_I_sym(wp, w0):
    """Exact constrained Freidlin-Wentzell action I_sym(wp, w0) with int_0^T (1-|w|^2) dt = 0."""
    rp2 = wp[0] ** 2 + wp[1] ** 2
    r02 = w0[0] ** 2 + w0[1] ** 2
    dot = wp[0] * w0[0] + wp[1] * w0[1]
    d2 = (w0[0] - wp[0]) ** 2 + (w0[1] - wp[1]) ** 2

    def eval_path(mu, T):
        if T <= 1e-12:
            return 1e9, 1e9, 1e9
        if abs(mu) < 1e-10:
            F1 = T - T * (rp2 + dot + r02) / 3.0
            E = d2 / (T * T) - 0.25 + mu * (1.0 - rp2)
            return F1, E, d2 / T + 0.25 * T
        elif mu > 0:
            k = math.sqrt(mu); u = k * T
            if u > 50.0:
                return 1e9, 1e9, 1e9
            sh = math.sinh(u); ch = math.cosh(u)
            I_d = (math.sinh(2.0 * u) / (4.0 * k) - 0.5 * T) / (sh * sh)
            I_c = (0.5 * T * ch - 0.5 * sh / k) / (sh * sh)
            F1 = T - ((rp2 + r02) * I_d + 2.0 * dot * I_c)
            v02 = (k / sh) ** 2 * (rp2 * ch * ch + r02 - 2.0 * dot * ch)
            E = v02 - 0.25 + mu * (1.0 - rp2)
            return F1, E, (0.5 + E) * T - mu * F1
        else:
            k = math.sqrt(-mu); u = k * T
            if u >= math.pi - 1e-8:
                return 1e9, 1e9, 1e9
            sn = math.sin(u); cs = math.cos(u)
            I_d = (0.5 * T - math.sin(2.0 * u) / (4.0 * k)) / (sn * sn)
            I_c = (0.5 * sn / k - 0.5 * T * cs) / (sn * sn)
            F1 = T - ((rp2 + r02) * I_d + 2.0 * dot * I_c)
            v02 = (k / sn) ** 2 * (rp2 * cs * cs + r02 - 2.0 * dot * cs)
            E = v02 - 0.25 + mu * (1.0 - rp2)
            return F1, E, (0.5 + E) * T - mu * F1

    T0 = max(2.0 * math.sqrt(d2), 1e-4)
    sol = optimize.root(lambda x: list(eval_path(x[0], math.exp(x[1]))[:2]), [0.0, math.log(T0)], method="hybr")
    if sol.success:
        F1, E, act = eval_path(sol.x[0], math.exp(sol.x[1]))
        if abs(F1) < 1e-8 and abs(E) < 1e-8:
            return act, sol.x[0]
    return None, None


def solve_weibel_non_wkb(beta_d=1.0 / 3.0, N_max=10, y_min=-6.0, y_max=2.4, n_y=141, alpha_pre=2.15):
    """Exact non-WKB energy-coupled delay-advance Galerkin solver for eta_s(gamma_u) = exp(y)."""
    arr = downstream_map_quadrature(beta_d, n_vz=36, n_phi0=44, power=2.0)
    w0p, w0t, wpp, wpt, G, wt, *_ = arr.T
    lnG = np.log(G); G_m3 = G ** (-3.0)
    modes = build_mode_list(N_max); M = len(modes)

    s0, _, _, a0, _ = find_s_edge1(0.0, beta_d, N_max, arr, 3.05, 7.0, n_grid=35)
    psi0_0 = psi_matrix(modes, 0.0, w0p, w0t)
    if np.sum(wt * (psi0_0.T @ a0)) < 0:
        a0 = -a0
    a0 = a0 / a0[0]

    ys = np.linspace(y_min, y_max, n_y); dy = ys[1] - ys[0]

    def Phi(y):
        return s0 * y + alpha_pre * np.exp(y)

    rows_l = []; cols_l = []; vals_l = []
    rhs = np.zeros(n_y * M, dtype=np.float64)

    for n in range(n_y):
        yn = ys[n]; etan = math.exp(yn); Phi_n = Phi(yn)
        psi0_n = psi_matrix(modes, etan, w0p, w0t)
        psip_n = psi_matrix(modes, etan, wpp, wpt)
        col_blocks = {n: (psi0_n * wt) @ psi0_n.T - (psip_n * (wt * G_m3)) @ psip_n.T}

        # Advance term y_n + lnG
        y_adv = yn + lnG
        exp_adv = Phi_n - Phi(y_adv) + etan * (G * wpt - w0t)
        mask_a = (y_adv < y_max) & (exp_adv > -700.0)
        if np.any(mask_a):
            ia = np.where(mask_a)[0]
            w_adv = wt[ia] * np.exp(exp_adv[ia])
            psip_adv = psi_matrix_var_eta(modes, etan * G[ia], wpp[ia], wpt[ia])
            fpos = (y_adv[ia] - y_min) / dy
            k0 = np.floor(fpos).astype(int); frac = fpos - k0
            for kk in np.unique(k0):
                sel = (k0 == kk); sub_ia = ia[sel]; f_sel = frac[sel]
                if 0 <= kk < n_y:
                    col_blocks[kk] = col_blocks.get(kk, 0.0) - (psi0_n[:, sub_ia] * (w_adv[sel] * (1.0 - f_sel))) @ psip_adv[:, sel].T
                if 0 <= kk + 1 < n_y:
                    col_blocks[kk + 1] = col_blocks.get(kk + 1, 0.0) - (psi0_n[:, sub_ia] * (w_adv[sel] * f_sel)) @ psip_adv[:, sel].T

        # Delay term y_n - lnG
        y_del = yn - lnG
        exp_del = Phi_n - Phi(y_del) + etan * (w0t / G - wpt)
        mask_d = exp_del > -700.0
        if np.any(mask_d):
            id_all = np.where(mask_d)[0]
            w_del = wt[id_all] * G_m3[id_all] * np.exp(exp_del[id_all])
            psi0_del = psi_matrix_var_eta(modes, etan / G[id_all], w0p[id_all], w0t[id_all])
            is_bc = y_del[id_all] <= y_min
            if np.any(is_bc):
                sel = np.where(is_bc)[0]; sub_id = id_all[sel]
                amp_bc = np.exp(alpha_pre * np.exp(y_del[sub_id]))
                rhs[n * M:(n + 1) * M] -= psip_n[:, sub_id] @ (w_del[sel] * (psi0_del[:, sel].T @ a0) * amp_bc)
            is_in = ~is_bc
            if np.any(is_in):
                sel = np.where(is_in)[0]; sub_id = id_all[sel]
                fpos = (y_del[sub_id] - y_min) / dy
                k0 = np.floor(fpos).astype(int); frac = fpos - k0
                for kk in np.unique(k0):
                    s2 = (k0 == kk); sel_k = sel[s2]; sub_k = sub_id[s2]; f_k = frac[s2]
                    if 0 <= kk < n_y:
                        col_blocks[kk] = col_blocks.get(kk, 0.0) + (psip_n[:, sub_k] * (w_del[sel_k] * (1.0 - f_k))) @ psi0_del[:, sel_k].T
                    if 0 <= kk + 1 < n_y:
                        col_blocks[kk + 1] = col_blocks.get(kk + 1, 0.0) + (psip_n[:, sub_k] * (w_del[sel_k] * f_k)) @ psi0_del[:, sel_k].T

        r_idx = np.repeat(np.arange(n * M, (n + 1) * M), M)
        for m_col, blk in col_blocks.items():
            rows_l.append(r_idx)
            cols_l.append(np.tile(np.arange(m_col * M, (m_col + 1) * M), M))
            vals_l.append(blk.ravel())

    A_sp = sparse.coo_matrix(
        (np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))),
        shape=(n_y * M, n_y * M),
    ).tocsc()
    C_tilde = spsolve(A_sp, rhs).reshape((n_y, M))
    return ys, C_tilde, Phi, s0, modes


def eval_upstream_JU(ys, C_tilde, Phi, modes, s0):
    ur, wr = np.polynomial.legendre.leggauss(24)
    ur = 0.5 * (ur + 1.0); wr = 0.5 * wr
    phis = np.linspace(0.0, 2.0 * math.pi, 48, endpoint=False)
    XI, PH = np.meshgrid(ur, phis, indexing="ij")
    WR, _ = np.meshgrid(wr, phis, indexing="ij")
    wt_U = 0.5 * (1.0 - XI.ravel()) * WR.ravel() * (2.0 * math.pi / len(phis))
    wp_U = np.sqrt(XI.ravel()) * np.cos(PH.ravel())
    wt_pU = np.sqrt(XI.ravel()) * np.sin(PH.ravel())
    log_JU = np.empty(len(ys))
    for n, yn in enumerate(ys):
        etan = math.exp(yn)
        psiU = psi_matrix(modes, etan, wp_U, wt_pU)
        val = np.sum(wt_U * np.exp(etan * wt_pU) * (psiU.T @ C_tilde[n]))
        log_JU[n] = -Phi(yn) + math.log(max(val, 1e-300))
    norm = np.interp(-5.0, ys, log_JU + s0 * ys)
    R_U = np.exp((log_JU + s0 * ys) - norm)
    return log_JU, R_U


def eval_downstream_spectra(ys, C_tilde, Phi, modes, s0, beta_d=1.0 / 3.0, n_vx=90, n_phi=64):
    u1, w1 = np.polynomial.legendre.leggauss(n_vx)
    vx_d = -1.0 + (beta_d + 1.0) * 0.5 * (u1 + 1.0); w_d = (beta_d + 1.0) * 0.5 * w1
    u2, w2 = np.polynomial.legendre.leggauss(n_vx // 2)
    vx_u = beta_d + (1.0 - beta_d) * 0.5 * (u2 + 1.0); w_u = (1.0 - beta_d) * 0.5 * w2
    vx_all = np.concatenate([vx_d, vx_u]); wvx_all = np.concatenate([w_d, w_u])
    up, wp = np.polynomial.legendre.leggauss(n_phi)
    phi_all = -0.5 * math.pi + math.pi * 0.5 * (up + 1.0); wphi_all = 0.5 * math.pi * wp
    VX, PH = np.meshgrid(vx_all, phi_all, indexing="ij")
    WVX, WPH = np.meshgrid(wvx_all, wphi_all, indexing="ij")
    vx_f = VX.ravel(); ph_f = PH.ravel(); w_ang = (WVX * WPH).ravel()

    xi_f = ((1.0 + beta_d) / (1.0 - beta_d)) * (1.0 - vx_f) / (1.0 + vx_f)
    r_f = np.sqrt(xi_f); w_perp_f = r_f * np.sin(ph_f)
    s_perp = np.sqrt(np.maximum(0.0, 1.0 - vx_f * vx_f))
    vz_f = s_perp * np.cos(ph_f); vy_f = -s_perp * np.sin(ph_f)
    bp_f = np.sqrt(np.maximum(0.0, 1.0 - vz_f * vz_f))

    is_E = np.zeros(len(vx_f), dtype=bool)
    dm = vx_f < beta_d
    is_E[dm & (bp_f <= beta_d)] = True
    cand = np.where(dm & (bp_f > beta_d))[0]
    zc = beta_d / bp_f[cand]; ac = np.arccos(zc)
    P0 = np.arctan2(-vy_f[cand], vx_f[cand]); P0 = np.where(P0 > -ac, P0 - 2.0 * np.pi, P0)
    is_E[cand[(zc * (ac - P0) - (np.sin(ac) - np.sin(P0))) >= 0.0]] = True

    wt_esc = np.where(is_E, w_ang * (beta_d - vx_f), 0.0)
    wt_sh = w_ang
    a_low = C_tilde[0] * math.exp(-(Phi(ys[0]) - s0 * ys[0]))
    eta_fac = math.sqrt((1.0 - beta_d) / (1.0 + beta_d)) * (1.0 + vx_f)
    M = len(modes); max_m = max(m for _, m, _ in modes)
    ang_c = {m: (np.cos(m * ph_f) if m % 2 == 0 else np.sin(m * ph_f)) for m in range(max_m + 1)}

    g_grid = np.geomspace(0.005, 8.0, 95)
    F_esc = np.zeros_like(g_grid); F_sh = np.zeros_like(g_grid)
    y_min, y_max = ys[0], ys[-1]; dy = ys[1] - ys[0]

    for ig, g in enumerate(g_grid):
        eta_q = eta_fac * g; y_q = np.log(np.maximum(eta_q, 1e-300))
        c_q = np.zeros((len(vx_f), M)); Phi_q = np.zeros(len(vx_f))
        ml = y_q <= y_min
        if np.any(ml):
            c_q[ml] = a_low[None, :]; Phi_q[ml] = s0 * y_q[ml]
        mi = (y_q > y_min) & (y_q < y_max)
        if np.any(mi):
            fp = (y_q[mi] - y_min) / dy
            k0 = np.clip(np.floor(fp).astype(int), 0, len(ys) - 2); fr = fp - k0
            c_q[mi] = (1.0 - fr)[:, None] * C_tilde[k0] + fr[:, None] * C_tilde[k0 + 1]
            Phi_q[mi] = Phi(y_q[mi])
        ln_g = math.log(g); f_sc = np.zeros(len(vx_f))
        ia = np.where(y_q < y_max)[0]
        if len(ia) > 0:
            eta_a = eta_q[ia]; xi_a = xi_f[ia]; base = s0 * ln_g - Phi_q[ia] + eta_a * w_perp_f[ia]
            for idx, (k, m, N) in enumerate(modes):
                Om = (N + 1.0) + np.sqrt((N + 1.0) ** 2 + eta_a ** 2)
                z = Om * xi_a
                ln_n = 0.5 * (np.log(2.0 * Om) + math.lgamma(k + 1) - math.lgamma(k + m + 1))
                na = 1.0 / math.sqrt(2.0 * math.pi) if m == 0 else 1.0 / math.sqrt(math.pi)
                expo = base + ln_n + (0.5 * m * np.log(np.maximum(z, 1e-300)) if m > 0 else 0.0) - 0.5 * z
                ok = expo > -650.0
                if np.any(ok):
                    f_sc[ia[ok]] += c_q[ia[ok], idx] * na * np.exp(expo[ok]) * special.eval_genlaguerre(k, m, z[ok]) * ang_c[m][ia[ok]]
        F_esc[ig] = np.sum(wt_esc * f_sc)
        F_sh[ig] = np.sum(wt_sh * f_sc)

    R_esc_0 = F_esc[0] / (1.0 - (F_esc[0] - F_esc[1]) / (g_grid[1] - g_grid[0]) * g_grid[0] / F_esc[0])
    R_sh_0 = F_sh[0] / (1.0 - (F_sh[0] - F_sh[1]) / (g_grid[1] - g_grid[0]) * g_grid[0] / F_sh[0])
    return g_grid, F_esc / R_esc_0, F_sh / R_sh_0


def run_combined_weibel_mc_batch(beta_d, n_init, seed, y_u_edges, ln_g_edges):
    """Single unbiased splitting MC batch recording BOTH upstream returning flux R_U(eta_s) AND far-downstream escaping R_esc(g)."""
    rng = np.random.default_rng(seed)
    r_i = np.sqrt(rng.random(n_init)) * 0.95
    th_i = rng.uniform(0.0, 2.0 * math.pi, n_init)
    wp = r_i * np.cos(th_i); wt = r_i * np.sin(th_i)
    y = np.full(n_init, -5.0, dtype=np.float64); wgt = np.ones(n_init, dtype=np.float64)
    milestones = np.array([-4.2, -3.5, -2.8, -2.1, -1.45, -0.85, -0.35, 0.08, 0.45, 0.78, 1.08, 1.35])
    level = np.zeros(n_init, dtype=np.int32)

    hu = np.zeros(len(y_u_edges) - 1); cu = np.zeros(len(y_u_edges) - 1, dtype=np.int64)
    he = np.zeros(len(ln_g_edges) - 1); ce = np.zeros(len(ln_g_edges) - 1, dtype=np.int64)
    denom_d = 2.0 * math.sqrt(1.0 - beta_d * beta_d)

    queue = [(wp, wt, y, wgt, level)]
    while queue:
        wp, wt, y, wgt, level = queue.pop()
        for _ in range(350):
            n_act = len(y)
            if n_act == 0:
                break
            in_u = (y >= y_u_edges[0]) & (y < y_u_edges[-1])
            if np.any(in_u):
                bu = np.searchsorted(y_u_edges, y[in_u], side="right") - 1
                np.add.at(hu, bu, wgt[in_u]); np.add.at(cu, bu, 1)

            eta = np.exp(y)
            dt_cap = 0.016 / np.maximum(eta, 1.0)
            x = np.zeros(n_act); w_par = wp.copy(); w_perp = wt.copy()
            alive = np.ones(n_act, dtype=bool)
            out_par = np.empty(n_act); out_perp = np.empty(n_act)
            while np.any(alive):
                ia = np.where(alive)[0]; m = len(ia); x_old = x[ia]
                r2 = w_par[ia] ** 2 + w_perp[ia] ** 2
                dt_p = np.minimum(dt_cap[ia], np.where(x_old < 0.008, 1.5e-4, np.where(x_old < 0.08, 1.5e-3, 6.0e-3)))
                sig_p = np.sqrt(0.5 * dt_p)
                x_new = x_old + (1.0 - r2) * dt_p
                dw1 = rng.standard_normal(m) * sig_p
                dw2 = 0.5 * eta[ia] * dt_p + rng.standard_normal(m) * sig_p
                crossed = (x_new <= 0.0) & (x_old >= 0.0)
                if np.any(crossed):
                    ic = ia[crossed]
                    frac = x_old[crossed] / np.maximum(x_old[crossed] - x_new[crossed], 1e-30)
                    out_par[ic] = w_par[ic] + frac * dw1[crossed]
                    out_perp[ic] = w_perp[ic] + frac * dw2[crossed]
                    alive[ic] = False
                still = ~crossed
                if np.any(still):
                    is_ = ia[still]
                    x[is_] = x_new[still]; w_par[is_] = w_par[is_] + dw1[still]; w_perp[is_] = w_perp[is_] + dw2[still]

            ret_idx, new_wp, new_wt, G = downstream_return_vec(out_par, out_perp, beta_d)
            esc_m = np.ones(n_act, dtype=bool); esc_m[ret_idx] = False
            if np.any(esc_m):
                xi_e = out_par[esc_m] ** 2 + out_perp[esc_m] ** 2
                ln_ge = y[esc_m] + np.log(((1.0 + beta_d) + (1.0 - beta_d) * xi_e) / denom_d)
                in_e = (ln_ge >= ln_g_edges[0]) & (ln_ge < ln_g_edges[-1])
                if np.any(in_e):
                    be = np.searchsorted(ln_g_edges, ln_ge[in_e], side="right") - 1
                    np.add.at(he, be, wgt[esc_m][in_e]); np.add.at(ce, be, 1)

            if len(ret_idx) == 0:
                break
            wp, wt = new_wp, new_wt; y = y[ret_idx] + np.log(G); wgt = wgt[ret_idx]; level = level[ret_idx]
            keep = y < 1.80
            wp, wt, y, wgt, level = wp[keep], wt[keep], y[keep], wgt[keep], level[keep]
            if len(y) == 0:
                break
            ns = (level < len(milestones)) & (y >= milestones[np.minimum(level, len(milestones) - 1)])
            if np.any(ns):
                ispl = np.where(ns)[0]
                new_lv = np.searchsorted(milestones, y[ispl], side="right")
                mult = np.minimum(2 ** (new_lv - level[ispl]), 8)
                wgt[ispl] /= mult; level[ispl] = new_lv
                if np.any(mult > 1):
                    wp = np.concatenate([wp, np.repeat(wp[ispl], mult - 1)])
                    wt = np.concatenate([wt, np.repeat(wt[ispl], mult - 1)])
                    y = np.concatenate([y, np.repeat(y[ispl], mult - 1)])
                    wgt = np.concatenate([wgt, np.repeat(wgt[ispl], mult - 1)])
                    level = np.concatenate([level, np.repeat(level[ispl], mult - 1)])
                while len(y) > 8000:
                    queue.append((wp[8000:], wt[8000:], y[8000:], wgt[8000:], level[8000:]))
                    wp, wt, y, wgt, level = wp[:8000], wt[:8000], y[:8000], wgt[:8000], level[:8000]
    return hu, cu, he, ce


def find_level(x, y, lvl):
    return float(np.interp(-math.log(lvl), -np.log(np.maximum(y, 1e-300)), x))


def check_4_weibel_non_wkb():
    print("\n" + "=" * 78)
    print("CHECK 4: Exact Non-WKB Weibel Cutoff Spectrum & Independent MC Verification")
    print("=" * 78)
    beta_d = 1.0 / 3.0

    # 4a. Non-local single-jump optimal exponent kappa_W = inf_R Phi_up/(G - 1)
    # Check along v_z = 0 (zeta = beta_d = 1/3, where the 2D minimum occurs) and full 2D grid!
    ac_0 = math.acos(beta_d)
    pc_0 = optimize.brentq(lambda p0: beta_d * (ac_0 - p0) - (math.sin(ac_0) - math.sin(p0)), -2 * math.pi + ac_0 + 1e-13, -ac_0 - 1e-13)
    G_max_13 = (1.0 + math.cos(ac_0)) / (1.0 + math.cos(pc_0))
    best_con = (1e9, None)
    vz_max = math.sqrt(1.0 - beta_d * beta_d)
    for vz in np.linspace(1e-4, vz_max - 1e-4, 25):
        bp = math.sqrt(1.0 - vz * vz); zeta = beta_d / bp; ac = math.acos(zeta)
        pc = optimize.brentq(lambda p0: zeta * (ac - p0) - (math.sin(ac) - math.sin(p0)), -2 * math.pi + ac + 1e-13, -ac - 1e-13)
        for u in np.linspace(0.02, 0.98, 35):
            phi0 = pc + u * (-ac - pc)
            phip = optimize.brentq(lambda pp: zeta * (pp - phi0) - (math.sin(pp) - math.sin(phi0)), -ac, ac, xtol=1e-13)
            xi0 = ((1.0 + beta_d) * (zeta - beta_d * math.cos(phi0))) / ((1.0 - beta_d) * (zeta + beta_d * math.cos(phi0)))
            xip = ((1.0 + beta_d) * (zeta - beta_d * math.cos(phip))) / ((1.0 - beta_d) * (zeta + beta_d * math.cos(phip)))
            den0 = math.sqrt(zeta * zeta - (beta_d * math.cos(phi0)) ** 2)
            denp = math.sqrt(zeta * zeta - (beta_d * math.cos(phip)) ** 2)
            szb = math.sqrt(max(0.0, zeta * zeta - beta_d * beta_d))
            w0 = (math.sqrt(xi0) * szb / den0, math.sqrt(xi0) * beta_d * math.sin(phi0) / den0)
            wp = (math.sqrt(xip) * szb / denp, math.sqrt(xip) * beta_d * math.sin(phip) / denp)
            G = (zeta + beta_d * math.cos(phip)) / (zeta + beta_d * math.cos(phi0))
            act, _ = exact_I_sym(wp, w0)
            if act is not None:
                val = (act + (wp[1] - w0[1])) / (G - 1.0)
                if val < best_con[0]:
                    best_con = (val, (zeta, phi0, G))
    ag_13, _ = alpha_graz_exact(beta_d)
    print(f"  [4a] Max single-cycle gain G_max(1/3) = {G_max_13:.4f}")
    print(f"       Non-local single-jump exponent kappa_W = {best_con[0]:.6f} (at G*={best_con[1][2]:.3f}, zeta={best_con[1][0]:.4f}) vs WKB alpha_inf = {ag_13:.6f} (ratio {ag_13/best_con[0]:.3f}x)")
    assert abs(G_max_13 - 17.43) < 0.05
    assert abs(best_con[0] - 1.556) < 0.01

    # 4b. Non-WKB Galerkin convergence & preconditioning invariance
    print("  [4b] Non-WKB Galerkin convergence (N_max = 6, 8, 10) & envelope invariance (alpha_pre = 2.15 vs 2.50):")
    ys6, Ct6, Ph6, s06, m6 = solve_weibel_non_wkb(beta_d, N_max=6, n_y=141, alpha_pre=2.15)
    ys8, Ct8, Ph8, s08, m8 = solve_weibel_non_wkb(beta_d, N_max=8, n_y=141, alpha_pre=2.15)
    ys8b, Ct8b, Ph8b, s08b, m8b = solve_weibel_non_wkb(beta_d, N_max=8, n_y=141, alpha_pre=2.50)
    ys10, Ct10, Ph10, s0, m10 = solve_weibel_non_wkb(beta_d, N_max=10, n_y=151, alpha_pre=2.15)
    _, RU6 = eval_upstream_JU(ys6, Ct6, Ph6, m6, s06)
    _, RU8 = eval_upstream_JU(ys8, Ct8, Ph8, m8, s08)
    _, RU8b = eval_upstream_JU(ys8b, Ct8b, Ph8b, m8b, s08b)
    log_JU10, RU10 = eval_upstream_JU(ys10, Ct10, Ph10, m10, s0)

    g_grid, R_esc8, R_sh8 = eval_downstream_spectra(ys8, Ct8, Ph8, m8, s08, beta_d)
    g_grid, R_esc10, R_sh10 = eval_downstream_spectra(ys10, Ct10, Ph10, m10, s0, beta_d)

    max_pre_diff = float(np.max(np.abs(RU8[ys8 <= 1.6] - RU8b[ys8b <= 1.6])))
    max_n_diff_U = abs(np.interp(0.0, ys10, RU10) - np.interp(0.0, ys8, RU8))
    max_n_diff_E = float(np.max(np.abs(R_esc10 - R_esc8)))
    print(f"       Preconditioning invariance max|R_U(ap=2.15)-R_U(ap=2.50)| = {max_pre_diff:.2e}")
    print(f"       Convergence |R_U(1; N10)-R_U(1; N8)| = {max_n_diff_U:.2e}, max|R_esc(N10)-R_esc(N8)| = {max_n_diff_E:.2e}")
    assert max_pre_diff < 5e-4
    assert max_n_diff_U < 5e-4
    assert max_n_diff_E < 5e-4

    # Electron cutoff scales
    ge_U, g10_U = find_level(np.exp(ys10), RU10, math.exp(-1.0)), find_level(np.exp(ys10), RU10, 0.10)
    ge_sh, g10_sh = find_level(g_grid, R_sh10, math.exp(-1.0)), find_level(g_grid, R_sh10, 0.10)
    ge_esc, g10_esc = find_level(g_grid, R_esc10, math.exp(-1.0)), find_level(g_grid, R_esc10, 0.10)
    print(f"       Electron cutoffs (in gamma_{{max,+}}):")
    print(f"         Upstream returning flux J_U:     g(1/e)={ge_U:.4f}, g(10%)={g10_U:.4f}")
    print(f"         Shock-front isotropic N_d^sh:    g(1/e)={ge_sh:.4f}, g(10%)={g10_sh:.4f}")
    print(f"         Far-downstream escaping N_d^esc: g(1/e)={ge_esc:.4f}, g(10%)={g10_esc:.4f}")
    print("       Cutoff envelope values at g = [0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0]:")
    for gv in [0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0]:
        ru_v = float(np.interp(math.log(gv), ys10, RU10))
        rs_v = float(np.interp(gv, g_grid, R_sh10))
        re_v = float(np.interp(gv, g_grid, R_esc10))
        print(f"         g={gv:4.1f}: R_U={ru_v:.5f}, R_sh={rs_v:.5f}, R_esc={re_v:.5f}, exp(-g)={math.exp(-gv):.5f}")
    assert abs(ge_U - 0.8875) < 0.01
    assert abs(ge_sh - 1.010) < 0.01
    assert abs(ge_esc - 2.592) < 0.02

    # Compute frozen-eta_s WKB curve for direct comparison
    etas_w = np.concatenate([[0.0], np.geomspace(1e-3, 8.0, 35)])
    s_w = [s0]
    arr_w = downstream_map_quadrature(beta_d, n_vz=35, n_phi0=45, power=2.0)
    sp = s0
    for i in range(1, len(etas_w)):
        e = etas_w[i]; de = e - etas_w[i - 1]
        r, *_ = find_s_edge1(e, beta_d, 14, arr_w, max(3.5, sp - 0.5), sp + 3.5 * de + 1.5, n_grid=25)
        s_w.append(r); sp = r
    s_w = np.array(s_w)
    integ = np.empty_like(etas_w); integ[0] = 1.534935; integ[1:] = (s_w[1:] - s0) / etas_w[1:]
    cint = np.zeros_like(etas_w)
    for i in range(1, len(etas_w)):
        cint[i] = cint[i - 1] + 0.5 * (integ[i - 1] + integ[i]) * (etas_w[i] - etas_w[i - 1])
    R_wkb_tab = np.exp(-cint)

    # 4c. Combined 12-batch unbiased splitting MC verifying BOTH R_U(eta_s) AND R_esc(g) simultaneously!
    print("  [4c] Combined 12-batch unbiased splitting MC verifying R_U(eta_s) & R_esc(g) vs WKB:")
    y_u_edges = np.linspace(-4.2, 1.4, 21)
    ln_g_edges = np.linspace(math.log(0.04), math.log(7.5), 21)
    hu_all = []; he_all = []
    cu_tot = np.zeros(len(y_u_edges) - 1, dtype=np.int64)
    ce_tot = np.zeros(len(ln_g_edges) - 1, dtype=np.int64)
    n_b = 12
    for b in range(n_b):
        hu, cu, he, ce = run_combined_weibel_mc_batch(beta_d, n_init=600, seed=5000 + b, y_u_edges=y_u_edges, ln_g_edges=ln_g_edges)
        hu_all.append(hu); he_all.append(he); cu_tot += cu; ce_tot += ce
    hu_all = np.array(hu_all); he_all = np.array(he_all)

    # Analyze R_U(eta_s)
    yu_mid = 0.5 * (y_u_edges[:-1] + y_u_edges[1:])
    eta_mid = np.exp(yu_mid)
    RU_b = hu_all * np.exp((s0 - 3.0) * yu_mid)[None, :]
    RU_m = np.mean(RU_b, axis=0); RU_s = np.std(RU_b, axis=0, ddof=1) / math.sqrt(n_b)
    RU_g = np.interp(yu_mid, ys10, RU10)
    RU_w = np.interp(eta_mid, etas_w, R_wkb_tab)
    sel_u = (yu_mid >= -4.0) & (yu_mid <= -2.4) & (RU_s > 0)
    sc_u = np.sum(RU_m[sel_u] * RU_g[sel_u] / RU_s[sel_u] ** 2) / np.sum(RU_m[sel_u] ** 2 / RU_s[sel_u] ** 2)
    RU_mc = RU_m * sc_u; RU_err = RU_s * sc_u
    chi2_u_gal = 0.0; chi2_u_wkb = 0.0; nd_u = 0
    for i in range(len(yu_mid)):
        if cu_tot[i] >= 30 and eta_mid[i] >= 0.2 and RU_err[i] > 0:
            chi2_u_gal += ((RU_mc[i] - RU_g[i]) / RU_err[i]) ** 2
            chi2_u_wkb += ((RU_mc[i] - RU_w[i]) / RU_err[i]) ** 2
            nd_u += 1

    # Analyze R_esc(g)
    lg_mid = 0.5 * (ln_g_edges[:-1] + ln_g_edges[1:])
    g_mid = np.exp(lg_mid)
    RE_b = he_all * np.exp((s0 - 3.0) * lg_mid)[None, :]
    RE_m = np.mean(RE_b, axis=0); RE_s = np.std(RE_b, axis=0, ddof=1) / math.sqrt(n_b)
    RE_g = np.interp(g_mid, g_grid, R_esc10)
    sel_e = (g_mid >= 0.05) & (g_mid <= 0.35) & (RE_s > 0)
    sc_e = np.sum(RE_m[sel_e] * RE_g[sel_e] / RE_s[sel_e] ** 2) / np.sum(RE_m[sel_e] ** 2 / RE_s[sel_e] ** 2)
    RE_mc = RE_m * sc_e; RE_err = RE_s * sc_e
    chi2_e_gal = 0.0; chi2_e_exp = 0.0; nd_e = 0
    for i in range(len(g_mid)):
        if ce_tot[i] >= 20 and g_mid[i] >= 0.3 and RE_err[i] > 0:
            chi2_e_gal += ((RE_mc[i] - RE_g[i]) / RE_err[i]) ** 2
            chi2_e_exp += ((RE_mc[i] - math.exp(-g_mid[i])) / RE_err[i]) ** 2
            nd_e += 1

    print(f"       Upstream R_U (eta_s>=0.2, {nd_u} bins):  chi2/dof(Exact Non-WKB) = {chi2_u_gal/nd_u:.2f} (chi2={chi2_u_gal:.1f}) vs WKB chi2/dof = {chi2_u_wkb/nd_u:.2f} (chi2={chi2_u_wkb:.1f})")
    print(f"       Escaping R_esc (g>=0.3, {nd_e} bins):    chi2/dof(Exact Non-WKB) = {chi2_e_gal/nd_e:.2f} (chi2={chi2_e_gal:.1f}) vs exp(-g) chi2/dof = {chi2_e_exp/nd_e:.2f} (chi2={chi2_e_exp:.1f})")
    assert chi2_u_gal / nd_u < 2.2
    assert chi2_u_wkb / nd_u > 8.0
    assert chi2_e_gal / nd_e < 2.2
    assert chi2_e_exp / nd_e > 15.0

    R_wkb_g = np.exp(-np.interp(g_grid, etas_w, cint))
    return s0, g_grid, R_esc10, R_sh10, R_wkb_g


# =============================================================================
# CHECK 5: EXACT SYNCHROTRON CUTOFF CONVOLUTION & GRB AFTERGLOW IMPACT
# =============================================================================

def synch_F_exact(u):
    u = np.asarray(u, dtype=np.float64)
    out = np.zeros_like(u)
    for i, ui in enumerate(u):
        if ui <= 0.0 or ui > 650.0:
            out[i] = 0.0
        elif ui > 100.0:
            out[i] = math.sqrt(0.5 * math.pi * ui) * math.exp(-ui) * (1.0 + 55.0 / (72.0 * ui))
        else:
            s_max = math.log((ui + 65.0) / ui)
            val, _ = integrate.quad(lambda s: ui * math.exp(s) * special.kv(5.0 / 3.0, ui * math.exp(s)), 0.0, s_max, epsrel=1e-12, epsabs=0.0, limit=100)
            out[i] = ui * val
    return out


def check_5_synchrotron_and_grb(s0, g_grid, R_esc, R_sh, R_wkb):
    print("\n" + "=" * 78)
    print("CHECK 5: Exact Synchrotron Cutoff Convolution & GRB Afterglow Impact")
    print("=" * 78)
    p0 = s0 - 2.0
    u_tab = np.geomspace(1e-6, 100.0, 450)
    F_tab = synch_F_exact(u_tab)
    ln_u_tab = np.log(u_tab); ln_F_tab = np.log(F_tab)

    mu = 0.5 * (p0 - 3.0)
    C_syn = 0.5 * (2.0 ** (mu + 1.0) / (mu + 2.0)) * math.gamma(0.5 * mu + 7.0 / 3.0) * math.gamma(0.5 * mu + 2.0 / 3.0)
    c_low = 4.0 * math.pi / (math.sqrt(3.0) * math.gamma(1.0 / 3.0)) * (0.5 ** (1.0 / 3.0))
    C_num = 0.5 * np.trapezoid((u_tab ** (mu + 1.0)) * F_tab, ln_u_tab) + 0.5 * c_low * (u_tab[0] ** (mu + 4.0 / 3.0)) / (mu + 4.0 / 3.0)
    rel_c = abs(C_num - C_syn) / C_syn
    print(f"  [5a] Rybicki-Lightman C_syn(p0={p0:.5f}) = {C_syn:.6f} (quad rel err = {rel_c:.2e})")
    assert rel_c < 1e-6

    def synch_ratio(R_g, nu_g):
        ln_gd = np.linspace(math.log(1e-4), math.log(50.0), 2200)
        gd = np.exp(ln_gd)
        ln_R = np.log(np.maximum(R_g, 1e-300))
        valid = np.where(R_g > 1e-12)[0]
        if len(valid) >= 2 and R_g[-1] > 0:
            i1, i2 = valid[-2], valid[-1]
            sl = (ln_R[i2] - ln_R[i1]) / (g_grid[i2] - g_grid[i1])
            Rd = np.where(
                gd <= g_grid[0], 1.0,
                np.where(
                    gd <= g_grid[i2],
                    np.exp(np.interp(np.log(gd), np.log(g_grid[:i2 + 1]), ln_R[:i2 + 1])),
                    np.exp(np.maximum(ln_R[i2] + sl * (gd - g_grid[i2]), -700.0)),
                ),
            )
        else:
            Rd = np.where(gd <= 1.0, 1.0, 0.0)
        out = np.zeros_like(nu_g)
        for ix, x in enumerate(nu_g):
            u = x / (gd * gd)
            F = np.zeros_like(u)
            ms = (u > 0.0) & (u < u_tab[0]); F[ms] = c_low * (u[ms] ** (1.0 / 3.0))
            mm = (u >= u_tab[0]) & (u <= u_tab[-1]); F[mm] = np.exp(np.interp(np.log(u[mm]), ln_u_tab, ln_F_tab))
            mh = (u > u_tab[-1]) & (u < 650.0); F[mh] = np.sqrt(0.5 * math.pi * u[mh]) * np.exp(-u[mh]) * (1.0 + 55.0 / (72.0 * u[mh]))
            out[ix] = np.trapezoid((gd ** (1.0 - p0)) * Rd * F, ln_gd) / (C_syn * (x ** (-0.5 * (p0 - 1.0))))
        return out

    nu_g = np.geomspace(1e-3, 250.0, 220)
    s_esc = synch_ratio(R_esc, nu_g)
    s_sh = synch_ratio(R_sh, nu_g)
    s_exp = synch_ratio(np.exp(-g_grid), nu_g)
    s_stp = synch_ratio((g_grid <= 1.0).astype(float), nu_g)
    s_wkb = synch_ratio(R_wkb, nu_g)

    print("  [5b] Synchrotron cutoff frequencies x_cut = nu_cut / nu_c(gamma_{max,+}) & curvature:")
    lv = {}
    for name, sy in [
        ("Exact Non-WKB Escaping (R_esc)", s_esc),
        ("Exact Non-WKB Shock-Front (R_sh)", s_sh),
        ("Naive Exponential exp(-g)", s_exp),
        ("Sharp Step Theta(1-g)", s_stp),
        ("Frozen-eta_s WKB", s_wkb),
    ]:
        xe = find_level(nu_g, sy, math.exp(-1.0))
        x10 = find_level(nu_g, sy, 0.10)
        x01 = find_level(nu_g, sy, 0.01)
        beta_10 = math.log(math.log(10.0)) / math.log(x10 / xe)
        dG = -np.gradient(np.log(np.maximum(sy, 1e-300)), np.log(nu_g))
        dG_e = float(np.interp(xe, nu_g, dG))
        lv[name] = (xe, x10, x01, beta_10, dG_e)
        print(f"       {name:34s}: x(1/e)={xe:7.4f}, x(10%)={x10:7.4f}, x(1%)={x01:7.4f} | beta_syn={beta_10:.4f}, dGamma(x_e)={dG_e:.4f}")

    xe_esc, x10_esc, x01_esc, b_esc, dG_esc = lv["Exact Non-WKB Escaping (R_esc)"]
    xe_exp, x10_exp, x01_exp, _, _ = lv["Naive Exponential exp(-g)"]
    xe_stp, x10_stp, x01_stp, _, _ = lv["Sharp Step Theta(1-g)"]
    xe_wkb, x10_wkb, x01_wkb, _, _ = lv["Frozen-eta_s WKB"]
    boost_exp_e = xe_esc / xe_exp; boost_exp_10 = x10_esc / x10_exp
    boost_stp_e = xe_esc / xe_stp; boost_stp_10 = x10_esc / x10_stp
    boost_wkb_e = xe_esc / xe_wkb
    print(f"  [5c] Exact boost ratios (Exact Non-WKB Escaping vs baselines):")
    print(f"       vs Naive exp(-g):   1/e = {boost_exp_e:.3f}x, 10% = {boost_exp_10:.3f}x  (Psi reduction: {boost_exp_e**2:.2f}x at 1/e)")
    print(f"       vs Sharp step:      1/e = {boost_stp_e:.3f}x, 10% = {boost_stp_10:.3f}x  (Psi reduction: {boost_stp_e**2:.2f}x at 1/e)")
    print(f"       vs Frozen-eta WKB:  1/e = {boost_wkb_e:.3f}x")
    assert abs(xe_esc - 3.76) < 0.03
    assert abs(x10_esc - 19.97) < 0.15
    assert abs(boost_exp_e - 7.31) < 0.05
    assert abs(boost_stp_e - 4.31) < 0.05
    assert abs(b_esc - 0.500) < 0.01

    # 5d. Application to 6 late-time Swift/XRT GRBs (Huang et al. 2026, arXiv:2601.21827 Tables 1 & 3, Eq. 1-2)
    m_p = 1.67262192369e-24; c_cgs = 2.99792458e10
    sig_u1 = (1e-6) ** 2 / (4.0 * math.pi * 1.0 * m_p * c_cgs * c_cgs)
    coeff_ISM = 2.85 / math.sqrt(sig_u1 / 1e-9)
    t_cross_3uG = 1e7 * ((2.85 / 620.0) ** (4.0 / 3.0)) * ((9.0 * sig_u1 / 1e-9) ** (-2.0 / 3.0))
    print(f"  [5d] Cooling-to-magnetization crossover (ISM, E54=1, n0=1, epsB=1e-3, B_ISM=3uG, z=0): t_cross = {t_cross_3uG:.1f} s ({t_cross_3uG/86400:.3f} d)")
    grbs = [
        ("GRB 221009A", 0.151, 3.0e54, 1.0e7, 0.77),
        ("GRB 190829A", 0.0785, 2.0e50, 3.0e6, 1.11),
        ("GRB 161219B", 0.1475, 1.6e50, 5.0e6, 0.71),
        ("GRB 130925A", 0.347, 1.5e53, 5.0e6, 0.94),
        ("GRB 130702A", 0.145, 6.4e50, 1.0e7, 0.68),
        ("GRB 130427A", 0.34, 8.5e53, 4.0e6, 1.00),
    ]
    print(f"       Spherical Eq. (2) ISM Psi/E_{{gamma,53}} (ell_w=10): raw h*nu_c vs exact x_{{1/e}}={xe_esc:.3f} vs vs-exp(-g) {boost_exp_e**2:.2f}x:")
    for name, z, Eg, tobs, logEc in grbs:
        Ec = 10.0 ** logEc
        Psi_raw = (Ec / (coeff_ISM * math.sqrt(1.0 + z) * ((tobs / 1e7) ** (-1.5)))) ** 2 / (Eg / 1e53)
        print(f"         {name:11s}: raw={Psi_raw:8.3f} | /x_e^2 ({xe_esc**2:.2f}x) = {Psi_raw/(xe_esc**2):6.3f} | /boost_exp^2 ({boost_exp_e**2:.2f}x) = {Psi_raw/(boost_exp_e**2):6.3f}")
    assert abs(t_cross_3uG - 12537.0) < 50.0


if __name__ == "__main__":
    t_start = time.time()
    check_1_exact_identities()
    check_2_edge1_full()
    check_3_edge2_and_corner3()
    s0, g_grid, R_esc, R_sh, R_wkb = check_4_weibel_non_wkb()
    check_5_synchrotron_and_grb(s0, g_grid, R_esc, R_sh, R_wkb)
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s!")
    print("=" * 78)
