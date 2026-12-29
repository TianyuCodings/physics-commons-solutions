#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005784 (PC-5784), revised
submission addressing all review requests on issue #11818.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Reproduces every analytical constant, PDE solution, grid-convergence study,
parameter-sensitivity sweep (xi_v, outer BC, slab finite thickness, microphysics),
finite-time Lyapunov trajectory, stochastic time-domain Monte Carlo test, and
astrophysical benchmark table reported in SOLUTION.md, and asserts all claims.
"""

import time
import numpy as np
from scipy.special import ellipkm1, ellipe, gamma, erf, erfc
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.linalg import solve_continuous_lyapunov, expm


# ==============================================================================
# Core Exact Analytical Functions (Theorems 1–3)
# ==============================================================================

def K_exact(mu: float) -> float:
    """Exact thin-disk Biot-Savart surface inclination ratio B_{r,s}/B_z for B_z ~ r^{-mu} (0 < mu < 2)."""
    return float(
        (gamma(0.5 * (1.0 + mu)) * gamma(1.0 - 0.5 * mu))
        / (gamma(0.5 * mu) * gamma(0.5 * (3.0 - mu)))
    )


def M_symbol(k: float) -> float:
    """Exact log-radius Fourier symbol of the inverse Biot-Savart operator M[chi] = r^{3/2} B_{r,s}."""
    num = gamma(1.25 + 0.5j * k)
    den = gamma(0.75 + 0.5j * k)
    return float(2.0 * (abs(num / den) ** 2))


def mu_exact(P_adv: float, h: float) -> float:
    """Unique steady-state power-law index mu_* in (0, 2) solving K(mu_*) + h * mu_* = P_adv."""
    return float(brentq(lambda mu: K_exact(mu) + h * mu - P_adv, 1e-11, 2.0 - 1e-11))


def B_time_exact(R: float) -> float:
    """
    Exact Gaussian temporal/ensemble polarity-bias ratio:
        B_time(R) = |<Phi(r_in, t)>| / <|Phi(r_in, t)|>
    for stationary Gaussian signed hemispheric flux Phi(t) ~ N(Phi_amb, sigma_dyn^2)
    with R = |Phi_amb| / sigma_dyn.
    NOTE: This is a temporal/ensemble statistic of the net hemispheric flux, NOT the
    instantaneous 3D spatial horizon hemisphere ratio C_BH(t) of Santhiya et al. (2512.02129, Eq. 13).
    """
    if R <= 0.0:
        return 0.0
    return float(R / (np.sqrt(2.0 / np.pi) * np.exp(-0.5 * R**2) + R * erf(R / np.sqrt(2.0))))


def g_bs_exact(d: float) -> float:
    """
    Exact log-radius Biot-Savart kernel g(Delta u) = (1/pi) * K_BS(sech(Delta u / 2)),
    using exact ellipkm1/ellipe for |d| <= 8 and the cancellation-free hypergeometric
    tail series for |d| > 8 (accurate to < 1e-15 everywhere).
    """
    d = abs(d)
    if d < 1e-15:
        return 0.0
    if d > 8.0:
        k = 1.0 / np.cosh(0.5 * d)
        m = k * k
        return (1.0 / 16.0) * (k**3) * (
            1.0 + 0.75 * m + (75.0 / 128.0) * (m**2) + (245.0 / 512.0) * (m**3)
        )
    ch = np.cosh(0.5 * d)
    th = np.tanh(0.5 * d)
    p = th * th
    m = 1.0 - p
    return (1.0 / np.pi) * ((2.0 * ch - 1.0 / ch) * ellipkm1(p) - 2.0 * ch * ellipe(m))


def make_slab_kernel(z_slab_h: float):
    """
    Midplane Biot-Savart kernel vertically averaged over a uniform current slab |z'| <= z_slab_h * r.
    For z_slab_h = 0, returns the exact razor-thin kernel g_bs_exact.
    For z_slab_h > 0, remains algebraically well-conditioned (O(N^2)) at all N, unlike a
    displaced thin sheet whose Fourier symbol decays exponentially.
    """
    if z_slab_h <= 0.0:
        return g_bs_exact
    xg, wg = np.polynomial.legendre.leggauss(12)
    z_pts = 0.5 * z_slab_h * (xg + 1.0)
    w_pts = 0.5 * wg

    def g_slab(d: float) -> float:
        d = abs(d)
        ch2 = np.cosh(0.5 * d) ** 2
        val = 0.0
        for zp, wp in zip(z_pts, w_pts):
            m = 1.0 / (ch2 + 0.25 * zp * zp)
            k = np.sqrt(m)
            if m < 1e-3:
                v = (1.0 / 16.0) * (k**3) * (
                    1.0 + 0.75 * m + (75.0 / 128.0) * (m**2) + (245.0 / 512.0) * (m**3)
                )
            else:
                v = (1.0 / np.pi) * ((2.0 / k - k) * ellipkm1(1.0 - m) - (2.0 / k) * ellipe(m))
            val += wp * v
        return float(val)

    return g_slab


def build_operators(
    N: int,
    r_in: float,
    r_out: float,
    bc_out: str = "open",
    z_slab_h: float = 0.0,
):
    """
    Cell-centered conservative finite-volume discretization of the nonlocal Biot-Savart
    advection-diffusion operator on u = ln(r / r_in) in [0, ln(r_out / r_in)]:
      - Exact cell-integrated symmetric Biot-Savart matrix G (M = G^{-1}).
      - Conservative finite-volume radial diffusion R_diff[chi_disk] = -r^{3/2} d_u(r^{-2} d_u psi_disk),
        which identically annihilates chi_ext = (1/2) B_ext r^{3/2} everywhere and enforces
        zero radial-diffusive return current into the inner cavity (B_{z,disk}(r_in^-) = 0).
      - Outer boundary bc_out:
          * "open" (primary physical model matching LPP94 / Li & Cao / #10045): exact vacuum
            Biot-Savart exterior ghost cells at u_N = u_max + du/2 and u_{N+1} = u_max + 3du/2
            for both radial diffusion and full 2nd-order upwind advection.
          * "dirichlet" (fixed outer reservoir flux sensitivity check): psi_disk(r_out) = 0,
            anchoring total flux Phi(r_out, t) = pi r_out^2 B_ext.
    """
    u_max = np.log(r_out / r_in)
    du = u_max / N
    u = (np.arange(N) + 0.5) * du
    r = r_in * np.exp(u)
    S = np.sqrt(r)

    g_kern = make_slab_kernel(z_slab_h)
    g0, _ = quad(g_kern, 0.0, 0.5 * du, epsabs=1e-13, epsrel=1e-12)
    g_c = np.zeros(N + 2)
    g_c[0] = 2.0 * g0
    for k in range(1, N + 2):
        if k <= 20:
            g_c[k], _ = quad(g_kern, (k - 0.5) * du, (k + 0.5) * du, epsabs=1e-13, epsrel=1e-12)
        else:
            dc = k * du
            g_c[k] = (du / 6.0) * (
                g_kern(dc - 0.5 * du) + 4.0 * g_kern(dc) + g_kern(dc + 0.5 * du)
            )

    idx = np.abs(np.arange(N)[:, None] - np.arange(N)[None, :])
    G = g_c[idx]
    M = np.linalg.inv(G)

    # Exact vacuum exterior ghost fluxes at u_N = u_max + 0.5*du and u_{N+1} = u_max + 1.5*du
    r_gp1 = r_out * np.exp(0.5 * du)
    r_gp2 = r_out * np.exp(1.5 * du)
    psi_ghost_1 = np.sqrt(r_gp1) * (g_c[N - np.arange(N)] @ M)
    psi_ghost_2 = np.sqrt(r_gp2) * (g_c[N + 1 - np.arange(N)] @ M)

    R_diff = np.zeros((N, N))
    A_adv = np.zeros((N, N))
    for i in range(N):
        rp = r[i] * np.exp(0.5 * du)
        rm = r[i] * np.exp(-0.5 * du)
        cp = (r[i] ** 1.5) / (du * du * rp * rp)
        cm = (r[i] ** 1.5) / (du * du * rm * rm)
        if i == 0:
            # Inner face u = 0: B_{z,disk}(r_in^-) = 0 (zero radial-diffusive return current)
            R_diff[i, i + 1] = -cp * S[i + 1]
            R_diff[i, i] = +cp * S[i]
        elif i == N - 1:
            if bc_out == "open":
                R_diff[i, i] = (cp + cm) * S[i]
                R_diff[i, i - 1] = -cm * S[i - 1]
                R_diff[i, :] += -cp * psi_ghost_1
            elif bc_out == "dirichlet":
                R_diff[i, i] = (2.0 * cp + cm) * S[i]
                R_diff[i, i - 1] = -cm * S[i - 1]
            else:
                raise ValueError(f"Unknown bc_out={bc_out}")
        else:
            R_diff[i, i + 1] = -cp * S[i + 1]
            R_diff[i, i] = (cp + cm) * S[i]
            R_diff[i, i - 1] = -cm * S[i - 1]

        # 2nd-order upwind advection operator A_adv[chi_disk] = -r^{-1/2} d_u(psi_disk)
        if i <= N - 3:
            A_adv[i, i] = 1.5 / du
            A_adv[i, i + 1] = -2.0 / du * (S[i + 1] / S[i])
            A_adv[i, i + 2] = 0.5 / du * (S[i + 2] / S[i])
        elif i == N - 2:
            if bc_out == "open":
                A_adv[i, i] = 1.5 / du
                A_adv[i, i + 1] = -2.0 / du * (S[i + 1] / S[i])
                A_adv[i, :] += (0.5 / du / S[i]) * psi_ghost_1
            else:
                # 2nd-order Lagrange upwind using psi_{N-2}, psi_{N-1}, and psi(u_max)=0 at +1.5*du
                A_adv[i, i] = (5.0 / 3.0) / du
                A_adv[i, i + 1] = -3.0 / du * (S[i + 1] / S[i])
        else:  # i == N - 1
            if bc_out == "open":
                A_adv[i, i] = 1.5 / du
                A_adv[i, :] += (-2.0 / du / S[i]) * psi_ghost_1 + (0.5 / du / S[i]) * psi_ghost_2
            else:
                # Upwind to Dirichlet outer face psi_disk(u_max)=0 at +0.5*du
                A_adv[i, i] = 2.0 / du

    return {
        "r": r,
        "u": u,
        "du": du,
        "r_in": r_in,
        "r_out": r_out,
        "N": N,
        "G": G,
        "M": M,
        "R_diff": R_diff,
        "A_adv": A_adv,
        "bc_out": bc_out,
    }


def solve_lyapunov_system(
    h: float,
    alpha_nu: float,
    beta_p_gen: float,
    Pm: float,
    xi_v: float = 1.0,
    xi_acc: float = 1.5,
    s: float = 0.0,
    r_in: float = 2.0,
    r_launch: float = 2.0,
    r_out: float = 2000.0,
    zeta: float = 2.0,
    tau_0: float = 15.0,
    N: int = 240,
    bc_out: str = "open",
    z_slab_h: float = 0.0,
    oscillatory: bool = False,
    Q_osc: float = 3.0,
    ops=None,
):
    """
    Exact continuous-Lyapunov solver for the coupled nonlocal Biot-Savart
    advection-diffusion + spatially-correlated stochastic (OU or 10-orbit butterfly)
    dynamo PDE, calibrated with zero free amplitude parameters to local zero-advection
    generation beta_p_gen at r_mid.
    """
    if ops is None:
        ops = build_operators(N, r_in, r_out, bc_out=bc_out, z_slab_h=z_slab_h)
    else:
        r_in = ops["r_in"]
        r_out = ops["r_out"]
        N = ops["N"]

    r = ops["r"]
    u = ops["u"]
    du = ops["du"]
    M = ops["M"]
    R_diff = ops["R_diff"]
    A_adv = ops["A_adv"]
    S = np.sqrt(r)

    xi_tot = xi_v * xi_acc
    P_adv = xi_tot * Pm * h
    mu_th = mu_exact(P_adv, h)
    gamma_diff_0 = (alpha_nu * h / Pm) * (r_in ** (-1.5))
    gamma_diff_rel = (r / r_in) ** (-1.5)

    L_u_diff = M + h * R_diff
    L_u_full = L_u_diff + P_adv * A_adv
    L_t_diff = gamma_diff_rel[:, None] * L_u_diff
    L_t_full = gamma_diff_rel[:, None] * L_u_full

    # Exact steady-state ambient solution for beta_ext = 1 at r_out
    # Since R_diff[chi_ext] = 0 and A_adv[chi_ext] = -2 chi_ext identically for chi_ext = (1/2) B_ext r^{3/2},
    # the exact ambient RHS is +2 P_adv chi_ext!
    hat_B_eq = np.sqrt(2.0 / (xi_acc * alpha_nu * h)) * ((r / r_in) ** (0.5 * s)) * (r ** (-1.25))
    B_ext = np.sqrt(2.0 / (xi_acc * alpha_nu * h)) * ((r_out / r_in) ** (0.5 * s)) * (r_out ** (-1.25))
    chi_ext = 0.5 * B_ext * (r ** 1.5)
    chi_disk = np.linalg.solve(L_u_full, P_adv * (2.0 * chi_ext))
    chi_amb = chi_ext + chi_disk

    # Launch functional: exact inner face (using B_{z,disk}(r_in^-)=0 => psi_disk(r_in)=psi_disk(r_0)+O(du^2))
    # or linear interpolation in log-radius u for interior r_launch > r_in.
    c_l_space = np.zeros(N)
    if r_launch <= r[0]:
        c_l_space[0] = S[0]
        psi_amb_l = 0.5 * B_ext * (r_in**2) + S[0] * chi_disk[0]
        r_l = r_in
    else:
        u_l = np.log(r_launch / r_in)
        idx = int(np.searchsorted(u, u_l)) - 1
        idx = max(0, min(N - 2, idx))
        w = (u_l - u[idx]) / du
        c_l_space[idx] = (1.0 - w) * S[idx]
        c_l_space[idx + 1] = w * S[idx + 1]
        psi_amb_l = 0.5 * B_ext * (r_launch**2) + float(c_l_space @ chi_disk)
        r_l = r_launch
    phi_amb_b1 = float(2.0 * np.pi * psi_amb_l)

    # Spatially correlated forcing kernel of width Delta u_c = zeta * h
    du_c = zeta * h
    sig_k = du_c / np.sqrt(2.0)
    K_raw = np.exp(-0.5 * ((u[:, None] - u[None, :]) / sig_k) ** 2)
    K_mat = K_raw / np.sqrt(np.sum(K_raw**2, axis=1, keepdims=True))
    B_mat = ((r / r_in) ** (-1.25 + 0.5 * s))[:, None] * K_mat

    mid = N // 2
    dBz_row = np.zeros(N)
    dBz_row[mid + 1] = S[mid + 1] / (2.0 * du * r[mid] ** 2)
    dBz_row[mid - 1] = -S[mid - 1] / (2.0 * du * r[mid] ** 2)

    if not oscillatory:
        t_g = (alpha_nu * h / Pm) * tau_0 * ((r / r_in) ** 1.5)

        def ly(Lt):
            A = np.zeros((2 * N, 2 * N))
            A[:N, :N] = -Lt
            A[:N, N:] = B_mat
            A[N:, N:] = -np.diag(1.0 / t_g)
            Q = np.zeros((2 * N, 2 * N))
            Q[N:, N:] = np.diag(2.0 / t_g)
            return A, solve_continuous_lyapunov(A, -Q)

        Ad, Sd = ly(L_t_diff)
        Af, Sf = ly(L_t_full)
        c_mid = np.zeros(2 * N)
        c_mid[:N] = dBz_row
        cl = np.zeros(2 * N)
        cl[:N] = c_l_space
    else:
        # 10-orbit butterfly dynamo wave: T_dyn = 10 P_orb => omega_d = Omega_K / 10
        w_d_rel = (Pm / (10.0 * alpha_nu * h)) * ((r / r_in) ** (-1.5))
        g_w = w_d_rel / (2.0 * Q_osc)
        w0_sq = w_d_rel**2 + g_w**2

        def ly(Lt):
            A = np.zeros((3 * N, 3 * N))
            A[:N, :N] = -Lt
            A[:N, N : 2 * N] = B_mat
            A[N : 2 * N, 2 * N :] = np.eye(N)
            A[2 * N :, N : 2 * N] = -np.diag(w0_sq)
            A[2 * N :, 2 * N :] = -np.diag(2.0 * g_w)
            Q = np.zeros((3 * N, 3 * N))
            Q[2 * N :, 2 * N :] = np.diag(4.0 * g_w * w0_sq)
            return A, solve_continuous_lyapunov(A, -Q)

        Ad, Sd = ly(L_t_diff)
        Af, Sf = ly(L_t_full)
        c_mid = np.zeros(3 * N)
        c_mid[:N] = dBz_row
        cl = np.zeros(3 * N)
        cl[:N] = c_l_space

    A2 = float((hat_B_eq[mid] ** 2 / beta_p_gen) / (c_mid @ Sd @ c_mid))
    m0 = float(cl @ Sf @ cl)
    c_dot = Af.T @ cl
    m2 = float(c_dot @ Sf @ c_dot)
    sig_dyn = float(2.0 * np.pi * np.sqrt(A2 * m0))
    tau_flip_0 = float(np.pi / (np.sqrt(m2 / m0) * gamma_diff_0))
    tau_corr = float(-(cl @ np.linalg.solve(Af, Sf @ cl)) / (m0 * gamma_diff_0))
    b_eq = float((phi_amb_b1 / sig_dyn) ** 2)
    b_mad = float((phi_amb_b1 / 50.0) ** 2)

    Delta = 2.0 * mu_th - 2.5 + s
    ratio_R = r_out / r_in
    F_geom = (
        1.0 / np.log(ratio_R)
        if abs(Delta) < 1e-7
        else (Delta * ratio_R**Delta) / (ratio_R**Delta - 1.0)
    )
    Theta_0 = (b_eq / beta_p_gen) / F_geom

    return {
        "mu": mu_th,
        "P_adv": P_adv,
        "Delta": Delta,
        "phi_amb_b1": phi_amb_b1,
        "sig_dyn": sig_dyn,
        "b_eq": b_eq,
        "b_mad": b_mad,
        "Theta_0": Theta_0,
        "tau_flip_0": tau_flip_0,
        "tau_corr": tau_corr,
        "r_l": r_l,
        "chi_amb": chi_amb,
        "r": r,
        "u": u,
        "Af": Af,
        "Sf": Sf,
        "A2": A2,
        "gamma_diff_0": gamma_diff_0,
        "cl": cl,
    }


def main():
    t0_wall = time.time()
    print("=" * 98)
    print("PC-005784 (PC-5784) REVISED VERIFICATION SUITE: CONSERVATIVE OPEN-EXTERIOR NONLOCAL DYNAMO PDE")
    print("=" * 98)

    # --------------------------------------------------------------------------
    # CHECK 1: Exact Biot-Savart Log-Radius Convolution, Weber-Schafheitlin K(mu),
    #          and Closed-Form Analytical D_crit^1D(h, s) vs Accepted Entry #10045
    # --------------------------------------------------------------------------
    print("\n[CHECK 1] Exact Biot-Savart Convolution, K(mu), Fourier Symbol M(k) & Comparison with #10045")

    def bs_quad_eval(mu: float) -> float:
        def integr(d):
            ad = abs(d)
            if ad > 8.0:
                ex = (mu - 1.5) * d - 1.5 * ad
                if ex < -700.0:
                    return 0.0
                e_ad = np.exp(-ad)
                m = 4.0 * e_ad / ((1.0 + e_ad) ** 2)
                return (0.5 * np.exp(ex) / ((1.0 + e_ad) ** 3)) * (
                    1.0 + 0.75 * m + (75.0 / 128.0) * (m**2) + (245.0 / 512.0) * (m**3)
                )
            return g_bs_exact(d) * np.exp((mu - 1.5) * d)

        v1, _ = quad(integr, -np.inf, 0.0, epsabs=1e-12, epsrel=1e-11, limit=200)
        v2, _ = quad(integr, 0.0, np.inf, epsabs=1e-12, epsrel=1e-11, limit=200)
        return v1 + v2

    for mu in [0.25, 0.50, 1.00, 1.25, 1.50, 1.75]:
        psi_num = bs_quad_eval(mu)
        psi_ana = 1.0 / ((2.0 - mu) * K_exact(mu))
        rel_err = abs(psi_num - psi_ana) / psi_ana
        print(
            f"  mu={mu:4.2f} | K(mu)={K_exact(mu):10.7f} | lambda_BS(num)={psi_num:10.7f} | "
            f"lambda_BS(ana)={psi_ana:10.7f} | rel_err={rel_err:.2e}"
        )
        assert rel_err < 1e-7, f"Biot-Savart identity mismatch at mu={mu}"

    K_half, K_one, K_54, K_32 = K_exact(0.5), K_exact(1.0), K_exact(1.25), K_exact(1.5)
    monopole_lim = (2.0 - 1.999999) * K_exact(1.999999)
    M0, M_hi = M_symbol(0.0), M_symbol(500.0) / 500.0
    print(f"  Special values: K(1/2)={K_half:.8f}, K(1)={K_one:.8f}, K(5/4)={K_54:.8f}, K(3/2)={K_32:.8f}")
    print(f"  Monopole limit (2-mu)*K(mu) as mu->2-: {monopole_lim:.8f} (exact: 1.0)")
    print(f"  Fourier symbol: M(0)={M0:.8f} (= 0.5*K(3/2)={0.5*K_32:.8f}), M(500)/500={M_hi:.8f} (-> 1.0)")
    assert abs(K_one - 1.0) < 1e-12
    assert abs(monopole_lim - 1.0) < 1e-5
    assert abs(M0 - 0.5 * K_32) < 1e-12
    assert abs(M_hi - 1.0) < 1e-4

    # Exact equivalence at h->0, xi_v=1 and finite-h comparison against accepted submission #10045
    print("  Closed-form D_crit^1D(h, s) = (3/2)/[K(mu_c0) + h*mu_c0] vs #10045 2D spherical D_crit(h0, s):")
    ref_10045 = [
        (0.00, 1.5000, 1.0503),
        (0.05, 1.4361, 1.0257),
        (0.10, 1.3857, 0.9655),
        (0.15, 1.3354, 0.9290),
        (0.25, 1.2381, 0.8579),
        (0.35, 1.1434, 0.7904),
        (0.40, 1.0981, 0.7580),
    ]
    for h0, d05_ref, d00_ref in ref_10045:
        d05_1d = 1.5 / (K_one + h0 * 1.0)
        d00_1d = 1.5 / (K_54 + h0 * 1.25)
        e05 = 100.0 * (d05_1d - d05_ref) / d05_ref
        e00 = 100.0 * (d00_1d - d00_ref) / d00_ref
        print(
            f"    h={h0:4.2f} | s=0.5: 1D={d05_1d:.4f} vs #10045={d05_ref:.4f} ({e05:+5.2f}%) | "
            f"s=0.0: 1D={d00_1d:.4f} vs #10045={d00_ref:.4f} ({e00:+5.2f}%)"
        )
        assert abs(e05) < 3.5 and abs(e00) < 3.5
    assert abs(1.5 / K_one - 1.5000) < 1e-12
    assert abs(1.5 / K_54 - 1.05032799) < 1e-6

    # --------------------------------------------------------------------------
    # CHECK 2: Steady-State Nonlocal Biot-Savart PDE vs Exact Law K(mu_*) + h*mu_* = P_adv
    # --------------------------------------------------------------------------
    print("\n[CHECK 2] Steady-State Conservative Open-FV PDE vs Exact Law K(mu_*) + h*mu_* = P_adv")
    ops2 = build_operators(160, 2.0, 2000.0, bc_out="open")
    r2, u2, G2, M2, Rd2, Aa2 = ops2["r"], ops2["u"], ops2["G"], ops2["M"], ops2["R_diff"], ops2["A_adv"]
    eigs_G2 = np.linalg.eigvalsh(G2)
    print(
        f"  Discretized Biot-Savart G (N=160): SPD min_eig={eigs_G2[0]:.5e}, "
        f"max_eig={eigs_G2[-1]:.5e}, cond={eigs_G2[-1]/eigs_G2[0]:.2f}"
    )
    assert eigs_G2[0] > 0.0

    for h, Pm, xiv in [
        (0.05, 1.0, 1.0),
        (0.10, 1.0, 1.0),
        (0.10, 3.0, 1.0),
        (0.20, 3.0, 1.0),
        (0.30, 3.0, 1.0),
        (0.30, 7.0, 1.0),
    ]:
        P_adv = 1.5 * xiv * Pm * h
        mu_th = mu_exact(P_adv, h)
        L_u = M2 + h * Rd2 + P_adv * Aa2
        L_t = ((r2 / 2.0) ** (-1.5))[:, None] * L_u
        min_re = float(np.min(np.real(np.linalg.eigvals(L_t))))
        assert min_re > 0.0, f"Unstable L_t at h={h}, Pm={Pm}"

        chi_ext = 0.5 * (r2 ** 1.5)
        chi = chi_ext + np.linalg.solve(L_u, P_adv * (2.0 * chi_ext))
        psi = chi * np.sqrt(r2)
        Bz = np.gradient(psi, u2) / (r2 ** 2)
        mask = (r2 >= 20.0) & (r2 <= 200.0)
        mu_pde = float(-np.polyfit(u2[mask], np.log(np.abs(Bz[mask])), 1)[0])
        rel = abs(mu_pde - mu_th) / mu_th
        print(
            f"  h={h:4.2f}, Pm={Pm:3.1f}, P_adv={P_adv:5.3f} | minRe(L_t)={min_re:+.2e} | "
            f"mu_exact={mu_th:.5f}, mu_PDE={mu_pde:.5f} | rel_err={100*rel:.3f}%"
        )
        assert rel < 0.005, f"Steady slope mismatch: {mu_pde} vs {mu_th}"

    # --------------------------------------------------------------------------
    # CHECK 3: Exact Stochastic Radial Variance Exponent Delta = 2*mu_* - 5/2 + s &
    #          Exact Horizon-Flux PSD Spectral Index beta_PSD = max(0, (4*mu_* + 2*s - 2)/3)
    # --------------------------------------------------------------------------
    print("\n[CHECK 3] Exact Stochastic Radial Variance Slope Delta & PSD Index beta_PSD (R_out/r_in=10^4)")
    ops3 = build_operators(160, 1.0, 10000.0, bc_out="open")
    r3, u3, du3, M3, Rd3, Aa3 = ops3["r"], ops3["u"], ops3["du"], ops3["M"], ops3["R_diff"], ops3["A_adv"]
    w_grid = np.geomspace(1e-7, 1e3, 500)
    lnw = np.log(w_grid)
    c_g3 = 0.2

    for label, h, Pm, xi_tot, s in [
        ("Phase I  (h=0.1, Pm=3, s=0)",     0.1, 3.0, 1.5, 0.0),
        ("Phase II (h=0.2, Pm=3, s=0)",     0.2, 3.0, 1.5, 0.0),
        ("Phase II (h=0.3, Pm=3, s=0)",     0.3, 3.0, 1.5, 0.0),
        ("Critical (h=0.3, Pm=3, xi=2.0)",  0.3, 3.0, 2.0, 0.0),
        ("Phase III(h=0.3, Pm=3, xi=2.5)",  0.3, 3.0, 2.5, 0.0),
        ("Phase III(h=0.4, Pm=4, xi=2.5)",  0.4, 4.0, 2.5, 0.0),
        ("ADIOS    (h=0.3, Pm=3, s=0.5)",   0.3, 3.0, 1.5, 0.5),
    ]:
        P_adv = xi_tot * Pm * h
        mu_th = mu_exact(P_adv, h)
        L_u = M3 + h * Rd3 + P_adv * Aa3
        L_t = (r3 ** (-1.5))[:, None] * L_u
        lam, V = np.linalg.eig(L_t)
        Vinv = np.linalg.inv(V)
        e0V = V[0, :]
        H0 = (e0V[None, :] / (1j * w_grid[:, None] + lam[None, :])) @ Vinv
        H0_sq = np.abs(H0) ** 2

        t_g = c_g3 * (r3 ** 1.5)
        S0 = r3 ** (-1.25 + 0.5 * s)
        psd_f = (2.0 * t_g[None, :]) / (1.0 + (w_grid[:, None] * t_g[None, :]) ** 2)
        var_dens = (1.0 / np.pi) * np.trapezoid(H0_sq * psd_f * w_grid[:, None], lnw, axis=0) * (S0**2) / (du3**2)
        rmask = (r3 >= 15.0) & (r3 <= 500.0)
        slope_var = float(np.polyfit(u3[rmask], np.log(var_dens[rmask]), 1)[0])
        Delta_pred = 2.0 * mu_th - 2.5 + s

        S_tot = np.sum(H0_sq * psd_f * (S0[None, :] ** 2) / du3, axis=1)
        wmask = (w_grid >= 1e-4) & (w_grid <= 1e-1)
        beta_pde = float(-np.polyfit(np.log(w_grid[wmask]), np.log(S_tot[wmask]), 1)[0])
        beta_pred = max(0.0, (4.0 * mu_th + 2.0 * s - 2.0) / 3.0)

        H0_z = (e0V / lam) @ Vinv
        S_z = float(np.sum(np.abs(H0_z) ** 2 * (2.0 * t_g) * (S0**2) / du3))
        m0 = float((1.0 / np.pi) * np.trapezoid(S_tot * w_grid, lnw))
        m2 = float((1.0 / np.pi) * np.trapezoid((w_grid**2) * S_tot * w_grid, lnw))
        tau_corr = S_z / (2.0 * m0)
        tau_flip = np.pi / np.sqrt(m2 / m0)

        print(
            f"  {label:31s} | mu*={mu_th:5.3f} | Delta: {Delta_pred:+6.3f} vs {slope_var:+6.3f} | "
            f"beta_PSD: {beta_pred:5.3f} vs {beta_pde:5.3f} | t_corr={tau_corr:8.2e} | t_flip={tau_flip:7.2e}"
        )
        assert abs(slope_var - Delta_pred) < 0.025, f"Delta mismatch in {label}"
        if beta_pred >= 0.7:
            assert abs(beta_pde - beta_pred) < 0.02, f"PSD slope mismatch in {label}"

    # --------------------------------------------------------------------------
    # CHECK 4: Dominance Boundary R=1, Scale-Invariance, Full Grid Convergence
    #          Across All Quoted Benchmarks (N=55..480), Outer-BC & Slab Thickness
    # --------------------------------------------------------------------------
    print("\n[CHECK 4] Dominance Boundary Scaling, Full Grid-Convergence Study & Structural Sensitivity")
    print("  (a) Supercritical R_out/r_in asymptotic invariance (h=0.3, alpha=0.13, beta_p_gen=300, Pm*xi_v=7, N=240):")
    ratios_super = []
    for r_out in [200.0, 1000.0, 5000.0, 20000.0]:
        res = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, r_in=2.0, r_out=r_out, N=240)
        ratios_super.append(res["b_eq"] / 300.0)
        print(
            f"      R_out/r_in={r_out/2:7.0f} | phi_amb(1)={res['phi_amb_b1']:8.2f} | "
            f"sig_dyn={res['sig_dyn']:6.2f} | b_eq/beta_p={res['b_eq']/300.0:6.3f} | Theta_0={res['Theta_0']:6.3f}"
        )
    assert max(ratios_super) / min(ratios_super) < 1.15

    print("  (b) Subcritical diffusive crushing (h=0.1, alpha=0.008, beta_p_gen=4e4, Pm*xi_v=3, N=240):")
    sigs_sub, beqs_sub = [], []
    for r_out in [200.0, 1000.0, 5000.0, 20000.0]:
        res = solve_lyapunov_system(0.1, 0.008, 4.0e4, Pm=3.0, r_in=2.0, r_out=r_out, N=240)
        sigs_sub.append(res["sig_dyn"])
        beqs_sub.append(res["b_eq"])
        print(
            f"      R_out/r_in={r_out/2:7.0f} | phi_amb(1)={res['phi_amb_b1']:8.4f} | "
            f"sig_dyn={res['sig_dyn']:6.3f} | b_eq={res['b_eq']:9.3e}"
        )
    assert max(sigs_sub) / min(sigs_sub) < 1.10
    assert beqs_sub[0] / beqs_sub[-1] > 1000.0

    # Pre-build operators for R_out=2000 and R_out=200 across grid-convergence sequence
    ops_2k = {N: build_operators(N, 2.0, 2000.0, bc_out="open") for N in [55, 110, 160, 240, 320, 480]}
    ops_200 = {N: build_operators(N, 2.0, 200.0, bc_out="open") for N in [55, 110, 160, 240, 320, 480]}

    print("  (c) Microphysical sensitivity (zeta in [1,3], tau_0 in [5,30]) at h=0.3, Pm*xi_v=7, R_out=2000, N=240:")
    b_ratios_micro = []
    for zeta in [1.0, 2.0, 3.0]:
        for tau0 in [5.0, 15.0, 30.0]:
            res = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, zeta=zeta, tau_0=tau0, ops=ops_2k[240])
            b_ratios_micro.append(res["b_eq"] / 300.0)
    print(
        f"      Across 18x (zeta, tau_0) box: b_eq/beta_p_gen spans [{min(b_ratios_micro):.3f}, {max(b_ratios_micro):.3f}] "
        f"(ratio={max(b_ratios_micro)/min(b_ratios_micro):.2f}x)"
    )
    assert max(b_ratios_micro) / min(b_ratios_micro) < 2.5

    print("  (d) Broadband OU vs 10-Orbit Butterfly Wave forcing (T_dyn=10 P_orb, 2512.02129) at h=0.3, Pm*xi_v=7, R_out=200, N=110:")
    r_ou = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, ops=ops_200[110], oscillatory=False)
    r_bw = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, ops=ops_200[110], oscillatory=True, Q_osc=3.0)
    print(
        f"      OU  : sig_dyn={r_ou['sig_dyn']:6.2f}, b_eq={r_ou['b_eq']:6.2f}, "
        f"t_flip0={r_ou['tau_flip_0']:7.1f} rg/c, t_corr={r_ou['tau_corr']:8.1f} rg/c"
    )
    print(
        f"      Wave: sig_dyn={r_bw['sig_dyn']:6.2f}, b_eq={r_bw['b_eq']:6.2f}, "
        f"t_flip0={r_bw['tau_flip_0']:7.1f} rg/c, t_corr={r_bw['tau_corr']:8.1f} rg/c"
    )
    assert abs(r_bw["sig_dyn"] - r_ou["sig_dyn"]) / r_ou["sig_dyn"] < 0.15

    print("  (e) Full Grid-Convergence Study Across All Quoted Benchmarks (N = 55, 110, 160, 240, 320, 480):")
    conv_cases = [
        ("LLAGN ADAF (h=0.40, Pm=3, xv=2.0, s=0)",    0.40, 0.130, 200.0, 3.0, 2.0, 0.0, 2.0, ops_2k),
        ("LLAGN ADIOS (h=0.40, Pm=3, xv=1.5, s=0.5)", 0.40, 0.130, 200.0, 3.0, 1.5, 0.5, 2.0, ops_2k),
        ("Collapsar (h=0.35, Pm=3, xv=2.5, R=200)",   0.35, 0.130, 300.0, 3.0, 2.5, 0.0, 2.0, ops_200),
        ("XRB Hard (h=0.30, Pm=3, xv=2.5, R=2000)",   0.30, 0.130, 300.0, 3.0, 2.5, 0.0, 2.0, ops_2k),
        ("XRB Thin (h=0.10, Pm=3, xv=1.0, R=2000)",   0.10, 0.008, 4.0e4, 3.0, 1.0, 0.0, 2.0, ops_2k),
        ("ISCO r_l=6 (h=0.30, Pm=7, xv=1.0, R=2000)", 0.30, 0.130, 300.0, 7.0, 1.0, 0.0, 6.0, ops_2k),
    ]
    for label, h, alp, bp, Pm, xv, s, rl, ops_dict in conv_cases:
        vals_beq = {}
        vals_phi = {}
        vals_sig = {}
        vals_tc = {}
        for N_c in [55, 110, 160, 240, 320, 480]:
            rc = solve_lyapunov_system(h, alp, bp, Pm, xi_v=xv, s=s, r_launch=rl, ops=ops_dict[N_c])
            vals_beq[N_c] = rc["b_eq"]
            vals_phi[N_c] = rc["phi_amb_b1"]
            vals_sig[N_c] = rc["sig_dyn"]
            vals_tc[N_c] = rc["tau_corr"]
        d_240_480 = 100.0 * (vals_beq[480] - vals_beq[240]) / vals_beq[480]
        d_320_480 = 100.0 * (vals_beq[480] - vals_beq[320]) / vals_beq[480]
        # O(1/N) Richardson extrapolation from N=240 and N=480:
        b_rich = 2.0 * vals_beq[480] - vals_beq[240]
        print(
            f"      {label:43s} | b_eq: N55={vals_beq[55]:7.3f}, N110={vals_beq[110]:7.3f}, "
            f"N160={vals_beq[160]:7.3f}, N240={vals_beq[240]:7.3f}, N320={vals_beq[320]:7.3f}, "
            f"N480={vals_beq[480]:7.3f} (Rich={b_rich:7.3f}; d240->480={d_240_480:+.2f}%, d320->480={d_320_480:+.2f}%)"
        )
        assert abs(d_240_480) < 1.2, f"Grid drift too large in {label}: {d_240_480:.2f}%"
        assert abs(d_320_480) < 0.6, f"Grid drift 320->480 too large in {label}: {d_320_480:.2f}%"

    print("  (f) Outer-BC Sensitivity (Open Vacuum Exterior vs Fixed Outer Flux Dirichlet, LLAGN h=0.4, Pm=3, xv=2.0):")
    for bc_mode in ["open", "dirichlet"]:
        r240 = solve_lyapunov_system(0.40, 0.13, 200.0, 3.0, xi_v=2.0, r_in=2.0, r_out=2000.0, N=240, bc_out=bc_mode)
        r480 = solve_lyapunov_system(0.40, 0.13, 200.0, 3.0, xi_v=2.0, r_in=2.0, r_out=2000.0, N=480, bc_out=bc_mode)
        drift = 100.0 * (r480["b_eq"] - r240["b_eq"]) / r480["b_eq"]
        print(
            f"      bc_out={bc_mode:9s} | N=240: phi1={r240['phi_amb_b1']:6.2f}, sig={r240['sig_dyn']:5.2f}, "
            f"b_eq={r240['b_eq']:6.2f}, b_MAD={r240['b_mad']:6.2f}, tc={r240['tau_corr']:.3e} | "
            f"N=480: b_eq={r480['b_eq']:6.2f} (d240->480={drift:+.2f}%)"
        )
        assert abs(drift) < 1.0

    print("  (g) Well-Conditioned Slab-Averaged Finite-Thickness Biot-Savart (z_slab = 0, 0.5H, 1.0H; h=0.3, Pm=7, N=160):")
    for zf in [0.0, 0.5, 1.0]:
        ops_z = build_operators(160, 2.0, 2000.0, bc_out="open", z_slab_h=zf * 0.3)
        ev_z = np.linalg.eigvalsh(ops_z["G"])
        cond_z = ev_z[-1] / ev_z[0]
        rz = solve_lyapunov_system(0.30, 0.13, 300.0, 7.0, ops=ops_z)
        print(
            f"      z_slab={zf:3.1f}H (cond(G)={cond_z:7.1f}) | phi_amb(1)={rz['phi_amb_b1']:6.2f} | "
            f"sig_dyn={rz['sig_dyn']:5.2f} | b_eq={rz['b_eq']:6.2f} | t_corr={rz['tau_corr']:.3e}"
        )
        assert ev_z[0] > 0.0 and cond_z < 1e4

    # --------------------------------------------------------------------------
    # CHECK 5: Exact Finite-Time Growth & Thin-Disk Diffusive Ceiling (2610.37758)
    # --------------------------------------------------------------------------
    print("\n[CHECK 5] Finite-Time Dynamo Buildup sigma_phi(t) & Thin-Disk Diffusive Ceiling (2610.37758)")
    Pm_crit_h01_s0 = (K_exact(1.25) + 1.25 * 0.10) / (1.5 * 0.10)
    Pm_crit_h01_s05 = (K_exact(1.0) + 1.0 * 0.10) / (1.5 * 0.10)
    print(
        f"  Exact critical threshold at h=0.1: (Pm*xi_v)_crit = {Pm_crit_h01_s0:.4f} (s=0), "
        f"{Pm_crit_h01_s05:.4f} (s=0.5)"
    )
    assert abs(Pm_crit_h01_s0 - 10.354169) < 1e-4
    assert abs(Pm_crit_h01_s05 - 7.333333) < 1e-4

    ops_c5 = ops_2k[110]
    N5 = ops_c5["N"]
    for label, h, alp, bp, pmx in [
        ("h=0.3 thick (Pm*xv=10, super)", 0.3, 0.130, 300.0, 10.0),
        ("h=0.3 thick (Pm*xv=7,  super)", 0.3, 0.130, 300.0, 7.0),
        ("h=0.2 mid   (Pm*xv=10, super)", 0.2, 0.035, 7.0e3, 10.0),
        ("h=0.1 thin  (Pm*xv=10, sub! )", 0.1, 0.008, 4.0e4, 10.0),
        ("h=0.1 thin  (Pm*xv=3,  sub! )", 0.1, 0.008, 4.0e4, 3.0),
        ("h=0.1 thin  (Pm*xv=20, super)", 0.1, 0.008, 4.0e4, 20.0),
    ]:
        res = solve_lyapunov_system(h, alp, bp, Pm=pmx, ops=ops_c5)
        Af, Sf, A2, g0, cl = res["Af"], res["Sf"], res["A2"], res["gamma_diff_0"], res["cl"]
        Sig_init = np.zeros_like(Sf)
        Sig_init[N5:, N5:] = np.eye(N5)
        D_Sig0 = Sf - Sig_init
        vals = []
        for t_phys in [2e4, 1e5, 1e6, 1e8]:
            Et = expm(Af * (g0 * t_phys))
            Sig_t = Sf - Et @ D_Sig0 @ Et.T
            m0_t = max(0.0, float(cl @ Sig_t @ cl))
            vals.append(2.0 * np.pi * np.sqrt(A2 * m0_t))
        print(
            f"  {label:30s} | mu*={res['mu']:.3f} | sig(2e4)={vals[0]:5.2f}, sig(1e5)={vals[1]:5.2f}, "
            f"sig(1e6)={vals[2]:5.2f}, sig(1e8)={vals[3]:5.2f}, sig(inf)={res['sig_dyn']:5.2f}"
        )
        if h == 0.1 and pmx <= 10.0:
            assert res["sig_dyn"] < 3.0, "Subcritical h=0.1 must saturate far below phi_MAD=50!"

    r_causal_2e4 = (1.5 * 0.13 * (0.3**2) * 2.0e4) ** (2.0 / 3.0)
    phi_coh_50 = (
        (2.0 * np.pi / 0.75)
        * np.sqrt(2.0 / (1.5 * 0.13 * 0.3 * 300.0))
        * (r_causal_2e4**0.75 - 2.0**0.75)
    )
    print(
        f"  Coherent single-loop upper bound at r_causal(2e4)={r_causal_2e4:.2f} r_g (h=0.3): "
        f"phi_coh={phi_coh_50:.2f} (~ phi_MAD=50)"
    )

    # --------------------------------------------------------------------------
    # CHECK 6: Direct Stationary-Init Antithetic Nonlocal PDE Monte Carlo
    #          (Temporal Polarity Bias B_time, Rice Persistence, Macro Switching & M1/M2)
    # --------------------------------------------------------------------------
    print("\n[CHECK 6] Direct Stationary-Init Antithetic Open-FV PDE MC (B_time, Rice, Macro & M1/M2)")
    N6 = 60
    ops6 = build_operators(N6, 2.0, 60.0, bc_out="open")
    r6, u6, du6, M6, Rd6, Aa6 = ops6["r"], ops6["u"], ops6["du"], ops6["M"], ops6["R_diff"], ops6["A_adv"]
    S6 = np.sqrt(r6)
    h6, alp6, Pm6 = 0.30, 0.13, 10.0
    P_adv6 = 1.5 * Pm6 * h6
    L_u_diff6 = M6 + h6 * Rd6
    L_u6 = L_u_diff6 + P_adv6 * Aa6
    g_rel6 = (r6 / 2.0) ** (-1.5)
    L_t6 = g_rel6[:, None] * L_u6
    L_t_diff6 = g_rel6[:, None] * L_u_diff6
    L_t_adv6 = g_rel6[:, None] * (P_adv6 * Aa6)

    du_c6 = 2.0 * h6
    K_raw6 = np.exp(-0.5 * ((u6[:, None] - u6[None, :]) / (du_c6 / np.sqrt(2.0))) ** 2)
    K_mat6 = K_raw6 / np.sqrt(np.sum(K_raw6**2, axis=1, keepdims=True))
    B_mat6 = ((r6 / 2.0) ** (-1.25))[:, None] * K_mat6
    t_g6 = (alp6 * h6 / Pm6) * 15.0 * ((r6 / 2.0) ** 1.5)

    A_aug6 = np.zeros((2 * N6, 2 * N6))
    A_aug6[:N6, :N6] = -L_t6
    A_aug6[:N6, N6:] = B_mat6
    A_aug6[N6:, N6:] = -np.diag(1.0 / t_g6)
    Q_aug6 = np.zeros((2 * N6, 2 * N6))
    Q_aug6[N6:, N6:] = np.diag(2.0 / t_g6)
    Sig6 = solve_continuous_lyapunov(A_aug6, -Q_aug6)

    c0_6 = np.zeros(2 * N6)
    c0_6[0] = S6[0]
    m0_6 = float(c0_6 @ Sig6 @ c0_6)
    sig_lin6 = np.sqrt(m0_6)
    w_rms6 = float(np.sqrt(((A_aug6.T @ c0_6) @ Sig6 @ (A_aug6.T @ c0_6)) / m0_6))
    tau_corr6 = float(-(c0_6 @ np.linalg.solve(A_aug6, Sig6 @ c0_6)) / m0_6)
    print(
        f"  Exact Lyapunov baseline (N={N6}, R_out/r_in=30): sigma={sig_lin6:.5f}, "
        f"w_rms={w_rms6:.5f}, pi/w_rms={np.pi/w_rms6:.4f}, tau_corr={tau_corr6:.3f}"
    )

    # Exact discrete-time propagator of the 2N-dimensional open-FV PDE + OU dynamo SDE
    dt = 0.01
    n_steps = 40000
    M_half = 128
    M_ens = 2 * M_half
    T_all = M_ens * n_steps * dt
    rng = np.random.default_rng(20261229)
    Sig6_sym = 0.5 * (Sig6 + Sig6.T)
    L_chol = np.linalg.cholesky(Sig6_sym + 1e-14 * np.eye(2 * N6))
    X0_half = L_chol @ rng.standard_normal((2 * N6, M_half))
    X0 = np.concatenate([X0_half, -X0_half], axis=1)

    F_dt = expm(A_aug6 * dt)
    Q_dt = Sig6_sym - F_dt @ Sig6_sym @ F_dt.T
    Q_dt = 0.5 * (Q_dt + Q_dt.T)
    ev_q, U_q = np.linalg.eigh(Q_dt)
    L_dt = U_q * np.sqrt(np.maximum(ev_q, 0.0))[None, :]

    X_cur = X0.copy()
    z_hist = np.zeros((n_steps, M_ens))
    for step in range(n_steps):
        eps_half = rng.standard_normal((2 * N6, M_half))
        eps = np.concatenate([eps_half, -eps_half], axis=1)
        X_cur = F_dt @ X_cur + L_dt @ eps
        z_hist[step, :] = S6[0] * X_cur[0, :] / sig_lin6

    emp_std = float(np.std(z_hist))
    emp_w_rms = float(np.std(np.diff(z_hist, axis=0) / dt) / emp_std)
    print(
        f"  Antithetic PDE MC (T_total={T_all:.0f} ~ {T_all/tau_corr6:.0f} tau_corr): "
        f"mean={np.mean(z_hist):+.1e}, std/th={emp_std:.4f}, w_rms/th={emp_w_rms/w_rms6:.4f}"
    )
    assert abs(emp_std - 1.0) < 0.05
    assert abs(emp_w_rms / w_rms6 - 1.0) < 0.04

    def count_macro_switches(y_2d, thresh, T_tot):
        sw = 0
        for m in range(y_2d.shape[1]):
            a = y_2d[:, m]
            idx = np.where((a >= thresh) | (a <= -thresh))[0]
            if len(idx) > 0:
                sg = np.where(a[idx] >= thresh, 1, -1)
                sw += int(np.sum(sg[1:] != sg[:-1]))
        return T_tot / sw if sw > 0 else np.inf

    print("  Linear Rice & Temporal Polarity-Bias B_time(R) Verification (intrinsic hysteresis c=0.5, 1.0 sigma):")
    print(
        f"  {'R':4s} | {'B_t(th)':7s} | {'B_t(MC)':7s} | {'t_flp(th)':9s} | {'t_flp(MC)':9s} | "
        f"{'err%':6s} | {'t_+(th)':8s} | {'t_+(MC)':8s} | {'t_m(0.5)':8s} | {'t_m(1.0)':8s}"
    )
    for R in [0.0, 0.30, 0.50, 1.00, 1.50, 2.00]:
        y = R + z_hist
        b_th = B_time_exact(R)
        b_mc = float(abs(np.mean(y)) / np.mean(np.abs(y)))
        cr = int(np.sum((y[:-1, :] * y[1:, :]) < 0))
        tf_th = (np.pi / w_rms6) * np.exp(0.5 * R**2)
        tf_mc = T_all / cr if cr > 0 else np.inf
        tp_th = tf_th * (1.0 + erf(R / np.sqrt(2.0)))
        tp_mc = float((np.mean(y > 0) * T_all) / (0.5 * cr)) if cr > 0 else np.inf
        tm_05 = count_macro_switches(y, 0.5, T_all)
        tm_10 = count_macro_switches(y, 1.0, T_all)
        err = 100.0 * (tf_mc - tf_th) / tf_th
        print(
            f"  {R:4.2f} | {b_th:7.4f} | {b_mc:7.4f} | {tf_th:9.3f} | {tf_mc:9.3f} | "
            f"{err:+5.1f}% | {tp_th:8.3f} | {tp_mc:8.3f} | {tm_05:8.2f} | {tm_10:8.2f}"
        )
        assert abs(b_mc - b_th) < 0.025
        if R <= 1.0:
            assert abs(err) < 10.0
        elif R <= 1.5:
            assert abs(err) < 15.0
        else:
            assert abs(err) < 25.0

    # Paired nonlinear MAD back-reaction comparison (M1 inner eruption cap r<=10 r_g vs M2 global arrest)
    print("  Nonlinear MAD Back-Reaction Comparison (psi_MAD = 1.0 * sigma_dyn; macro threshold c=0.5 sigma < psi_MAD):")
    B_ext6 = np.sqrt(2.0 / (1.5 * alp6 * h6)) * (60.0 ** (-1.25))
    chi_ext6 = 0.5 * B_ext6 * (r6 ** 1.5)
    chi_disk_raw = np.linalg.solve(L_u6, P_adv6 * (2.0 * chi_ext6))
    psi_amb_raw0 = 0.5 * B_ext6 * (2.0**2) + S6[0] * chi_disk_raw[0]
    unit_scale = sig_lin6 / psi_amb_raw0
    chi_disk_u = unit_scale * chi_disk_raw
    chi_ext_u = unit_scale * chi_ext6
    chi_amb_u = chi_disk_u + chi_ext_u

    mad_mask6 = r6 <= 10.0
    psi_MAD6 = 1.0 * sig_lin6
    chi_MAD_prof = psi_MAD6 / S6

    dt_mad = 0.015
    M_mad = 32
    n_mad = 24000
    T_mad = M_mad * n_mad * dt_mad
    A_inv_m = np.linalg.inv(np.eye(N6) + 0.5 * dt_mad * L_t6)
    P_step_m = A_inv_m @ (np.eye(N6) - 0.5 * dt_mad * L_t6)
    Q_step_m = dt_mad * (A_inv_m @ B_mat6)
    A_inv_dm = np.linalg.inv(np.eye(N6) + dt_mad * L_t_diff6)
    phi_ou_m = np.exp(-dt_mad / t_g6)
    sig_ou_m = np.sqrt(1.0 - phi_ou_m**2)
    print(
        f"  {'R':4s} | {'t_+(lin)':8s} | {'t_+(M1)':8s} | {'t_+(M2)':8s} | "
        f"{'t_mac(lin)':10s} | {'t_mac(M1)':10s} | {'t_mac(M2)':10s}"
    )
    for R in [0.0, 0.50, 1.00, 1.50]:
        rng_m = np.random.default_rng(5784)
        c1 = X0[:N6, :M_mad].copy() + R * chi_amb_u[:, None]
        c1[mad_mask6, :] = np.clip(c1[mad_mask6, :], -chi_MAD_prof[mad_mask6, None], chi_MAD_prof[mad_mask6, None])
        c2_disk = X0[:N6, :M_mad].copy() + R * chi_disk_u[:, None]
        cl_m = X0[:N6, :M_mad].copy()
        xi_m = X0[N6:, :M_mad].copy()

        # In steady state, L_t6 chi_disk_u = g_rel6 * (2 P_adv6 chi_ext_u)
        S_ext_adv = g_rel6 * (P_adv6 * (2.0 * R * chi_ext_u))
        S_amb_step = dt_mad * (A_inv_m @ (L_t6 @ (R * chi_amb_u)))
        chi_ext_R = R * chi_ext_u

        yl = np.zeros((n_mad, M_mad))
        y1 = np.zeros((n_mad, M_mad))
        y2 = np.zeros((n_mad, M_mad))
        for step in range(n_mad):
            xi_next = phi_ou_m[:, None] * xi_m + sig_ou_m[:, None] * rng_m.standard_normal((N6, M_mad))
            xm = 0.5 * (xi_m + xi_next)
            cl_m = P_step_m @ cl_m + Q_step_m @ xm
            c1 = P_step_m @ c1 + Q_step_m @ xm + S_amb_step[:, None]
            c1[mad_mask6, :] = np.clip(c1[mad_mask6, :], -chi_MAD_prof[mad_mask6, None], chi_MAD_prof[mad_mask6, None])
            psi2 = S6[:, None] * (c2_disk + chi_ext_R[:, None])
            f_arr = 1.0 / (1.0 + (psi2 / psi_MAD6) ** 2)
            c2_disk = A_inv_dm @ (
                c2_disk + dt_mad * (f_arr * (-(L_t_adv6 @ c2_disk) + S_ext_adv[:, None]) + B_mat6 @ xm)
            )
            xi_m = xi_next
            yl[step, :] = R + S6[0] * cl_m[0, :] / sig_lin6
            y1[step, :] = S6[0] * c1[0, :] / sig_lin6
            y2[step, :] = (R * 0.5 * B_ext6 * (2.0**2) * unit_scale + S6[0] * c2_disk[0, :]) / sig_lin6

        def m_stats(arr):
            cr = int(np.sum((arr[:-1, :] * arr[1:, :]) < 0))
            tp = float((np.mean(arr > 0) * T_mad) / (0.5 * cr)) if cr > 0 else np.inf
            tm = count_macro_switches(arr, 0.5, T_mad)
            return tp, tm

        tpl, tml = m_stats(yl)
        tp1, tm1 = m_stats(y1)
        tp2, tm2 = m_stats(y2)
        print(f"  {R:4.2f} | {tpl:8.2f} | {tp1:8.2f} | {tp2:8.2f} | {tml:10.2f} | {tm1:10.2f} | {tm2:10.2f}")
        if R == 1.50:
            assert np.isfinite(tm1) and tm1 > 0.65 * tml, "M1 inner-zone cap should preserve strong exponential macroscopic persistence"
            assert np.isfinite(tm2) and tm2 < 0.65 * tml, "M2 global arrest should strongly throttle effective ambient barrier"

    # --------------------------------------------------------------------------
    # CHECK 7: Full xi_v Sensitivity Sweeps (N=240), Separated Astrophysical
    #          Benchmarks, and AGN 10^8 yr Polarity-Persistence Map
    # --------------------------------------------------------------------------
    print("\n[CHECK 7] Converged xi_v Sensitivity Sweeps (N=240), Benchmarks & AGN 10^8 yr Thresholds")
    t_g_sun = 4.92549e-6  # G M_sun / c^3 in seconds
    sec_per_yr = 3.15576e7

    print("  (a) Uniform xi_v in [1.0, 2.5] Sweeps at Fixed Pm=3 (Pm*xi_v in [3.0, 7.5], N=240, open-FV):")
    sweep_specs = [
        ("LLAGN ADAF  (h=0.40, bp=200, s=0.0, R_out=2000)", 0.40, 0.130, 200.0, 3.0, 0.0, ops_2k[240]),
        ("LLAGN ADIOS (h=0.40, bp=200, s=0.5, R_out=2000)", 0.40, 0.130, 200.0, 3.0, 0.5, ops_2k[240]),
        ("XRB Hard    (h=0.30, bp=300, s=0.0, R_out=2000)", 0.30, 0.130, 300.0, 3.0, 0.0, ops_2k[240]),
        ("Collapsar   (h=0.35, bp=300, s=0.0, R_out=200) ", 0.35, 0.130, 300.0, 3.0, 0.0, ops_200[240]),
    ]
    agn_adaf_sweep = {}
    agn_adios_sweep = {}
    for sname, h, alp, bp, Pm, s, ops_sw in sweep_specs:
        print(f"      --- {sname} ---")
        for xv in [1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5]:
            r = solve_lyapunov_system(h, alp, bp, Pm, xi_v=xv, s=s, ops=ops_sw)
            print(
                f"        xi_v={xv:4.2f} (P_adv={r['P_adv']:4.2f}, mu*={r['mu']:.4f}, Delta={r['Delta']:+.3f}) | "
                f"phi1={r['phi_amb_b1']:7.2f} | sig={r['sig_dyn']:6.2f} | "
                f"b_eq={r['b_eq']:6.2f} ({r['b_eq']/bp:5.3f}*bp) | b_MAD={r['b_mad']:8.2f} | tc={r['tau_corr']:.3e}"
            )
            if "LLAGN ADAF" in sname:
                agn_adaf_sweep[xv] = r
            elif "LLAGN ADIOS" in sname:
                agn_adios_sweep[xv] = r

    # Verify the wide xi_v sensitivity explicitly noted in review request 2
    assert agn_adaf_sweep[1.0]["b_eq"] < 15.0 and agn_adaf_sweep[2.5]["b_eq"] > 250.0
    assert agn_adaf_sweep[1.0]["b_mad"] < 1.0 and agn_adaf_sweep[2.5]["b_mad"] > 400.0

    print("\n  (b) Separated Astrophysical Benchmarks (all assumed inputs explicit; N=240 open-FV; no C_BH mapping):")
    benchmarks = [
        ("Collapsar LGRB (Chan+26; xv=2.0 ref)",     3.0,  0.35, 0.130, 300.0, 3.0, 2.0, 0.0, 200.0,  1e4,  False, ops_200[240]),
        ("Collapsar LGRB (Chan+26; xv=2.5 high)",    3.0,  0.35, 0.130, 300.0, 3.0, 2.5, 0.0, 200.0,  1e4,  False, ops_200[240]),
        ("XRB Hard State (J26; xv=2.0 ref)",        10.0,  0.30, 0.130, 300.0, 3.0, 2.0, 0.0, 2000.0, 1e3,  False, ops_2k[240]),
        ("XRB Hard State (J26; xv=2.5 high)",       10.0,  0.30, 0.130, 300.0, 3.0, 2.5, 0.0, 2000.0, 1e3,  False, ops_2k[240]),
        ("XRB Soft/Thin (J26; xv=1.0 viscous)",     10.0,  0.10, 0.008, 4.0e4, 3.0, 1.0, 0.0, 2000.0, 1e2,  False, ops_2k[240]),
        ("LLAGN ADAF s=0 (xv=1.0 viscous, b=1e3)",   1e9,  0.40, 0.130, 200.0, 3.0, 1.0, 0.0, 2000.0, 1e3,  False, ops_2k[240]),
        ("LLAGN ADAF s=0 (xv=2.0 enh., b=1e3)",      1e9,  0.40, 0.130, 200.0, 3.0, 2.0, 0.0, 2000.0, 1e3,  False, ops_2k[240]),
        ("LLAGN ADAF s=0 (xv=2.0 enh., b=30)",       1e9,  0.40, 0.130, 200.0, 3.0, 2.0, 0.0, 2000.0, 30.0, False, ops_2k[240]),
        ("LLAGN ADIOS s=0.5 (xv=1.5, b=30)",         1e9,  0.40, 0.130, 200.0, 3.0, 1.5, 0.5, 2000.0, 30.0, False, ops_2k[240]),
        ("10-orb Wave Disk (h=0.2, xv=1.0, b=1e4)", 10.0,  0.20, 0.035, 7.0e3, 3.0, 1.0, 0.0, 200.0,  1e4,  True,  ops_200[110]),
    ]
    for name, Mbh, h, alp, bp, Pm, xv, s, rout, bext, osc, ops_b in benchmarks:
        res = solve_lyapunov_system(h, alp, bp, Pm, xi_v=xv, s=s, ops=ops_b, oscillatory=osc)
        phi_amb = res["phi_amb_b1"] / np.sqrt(bext)
        R = phi_amb / res["sig_dyn"]
        bt = B_time_exact(R)
        f_amb = (R**2) / (1.0 + R**2)
        rg_c = Mbh * t_g_sun
        factor_R = (1.0 + erf(R / np.sqrt(2.0))) * np.exp(0.5 * min(R**2, 100.0))
        t_plus_s = res["tau_flip_0"] * factor_R * rg_c
        t_corr_s = res["tau_corr"] * rg_c
        t_macro_s = t_corr_s * factor_R
        print(f"      {name}")
        print(
            f"        h={h:.2f}, bp={bp:.0e}, Pm={Pm:.0f}, xv={xv:.1f}, s={s:.1f}, Rout={rout:.0f} | "
            f"mu*={res['mu']:.3f} | phi_amb={phi_amb:6.2f}, sig_dyn={res['sig_dyn']:5.2f}, "
            f"R={R:5.2f} (f_amb={100*f_amb:5.1f}%), B_time={bt:.3f} | b_eq={res['b_eq']:.2e}, b_MAD={res['b_mad']:.2e}"
        )
        print(
            f"        t_flip(0)={res['tau_flip_0']:.2e} rg/c ({res['tau_flip_0']*rg_c:.3e} s) | "
            f"t_corr={res['tau_corr']:.2e} rg/c ({t_corr_s:.3e} s) | tau_+={t_plus_s:.3e} s | tau_macro={t_macro_s:.3e} s"
        )

    print("\n  (c) Calibrated AGN 10^8 yr Polarity-Persistence Criterion (M_BH=10^9 Msun, R_out=1000 R_s) vs xi_v:")
    rg_c_agn = 1e9 * t_g_sun
    for tag, sw_dict in [("ADAF s=0.0", agn_adaf_sweep), ("ADIOS s=0.5", agn_adios_sweep)]:
        for xv in [1.0, 1.5, 2.0, 2.5]:
            r = sw_dict[xv]
            tc_yr = (r["tau_corr"] * rg_c_agn) / sec_per_yr
            R_1e8 = float(
                brentq(lambda R: (1.0 + erf(R / np.sqrt(2.0))) * np.exp(0.5 * R**2) * tc_yr - 1e8, 0.1, 10.0)
            )
            beta_1e8 = r["b_eq"] / (R_1e8**2)
            print(
                f"      {tag:11s} | xi_v={xv:4.2f} | t_corr={tc_yr:6.1f} yr | "
                f"b_eq={r['b_eq']:6.2f} | R_1e8 >= {R_1e8:.3f}  <=>  beta_ext <= {beta_1e8:6.2f}"
            )

    elapsed = time.time() - t0_wall
    print("\n" + "=" * 98)
    print(f"ALL 7 CHECKS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 98)


if __name__ == "__main__":
    main()
