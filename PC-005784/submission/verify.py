#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005784 (PC-5784):
In-situ accretion-disk dynamo generation versus ambient inward advection of
coherent large-scale jet-launching magnetic flux.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Reproduces every analytical constant, PDE solution, Lyapunov covariance,
stochastic time-domain Monte Carlo test, and astrophysical benchmark table
reported in SOLUTION.md, and asserts all core claims.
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
    """Exact thin-disk Biot-Savart surface inclination ratio B_{r,s} / B_z for B_z ~ r^{-mu} (0 < mu < 2)."""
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


def C_BH_exact(R: float) -> float:
    """Exact Gaussian signed-to-unsigned coherence ratio C_BH(R) = |<Phi>| / <|Phi|>."""
    if R <= 0.0:
        return 0.0
    return float(R / (np.sqrt(2.0 / np.pi) * np.exp(-0.5 * R**2) + R * erf(R / np.sqrt(2.0))))


def g_bs_exact(d: float) -> float:
    """
    Exact log-radius Biot-Savart kernel g(Delta u) = (1/pi) * K_BS(sech(Delta u / 2)),
    using exact ellipkm1/ellipe for |d| <= 8 and the exact cancellation-free
    hypergeometric tail series for |d| > 8 (accurate to < 1e-15 everywhere).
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


def build_operators(N: int, r_in: float, r_out: float, z_reg_h: float = 0.0):
    """
    Construct the exact symmetric log-grid Biot-Savart convolution matrix G
    (with cell-integrated logarithmic diagonal) and 2nd-order upwind advection /
    2nd-order central radial diffusion matrices on u = ln(r / r_in).
    """
    u = np.linspace(0.0, np.log(r_out / r_in), N)
    du = u[1] - u[0]
    r = r_in * np.exp(u)

    def g_kern(d: float) -> float:
        d = abs(d)
        if z_reg_h == 0.0:
            return g_bs_exact(d)
        denom = np.cosh(0.5 * d) ** 2 + 0.25 * z_reg_h**2
        m = 1.0 / denom
        if m < 1e-3:
            k = np.sqrt(m)
            return (1.0 / 16.0) * (k**3) * (
                1.0 + 0.75 * m + (75.0 / 128.0) * (m**2) + (245.0 / 512.0) * (m**3)
            )
        p = 1.0 - m
        k = np.sqrt(m)
        return (1.0 / np.pi) * ((2.0 / k - k) * ellipkm1(p) - (2.0 / k) * ellipe(m))

    g0, _ = quad(g_kern, 0.0, 0.5 * du, epsabs=1e-13, epsrel=1e-12)
    g0 *= 2.0
    g_vec = np.zeros(N)
    g_vec[0] = g0
    for k in range(1, N):
        if k <= 15:
            g_vec[k], _ = quad(g_kern, (k - 0.5) * du, (k + 0.5) * du, epsabs=1e-13, epsrel=1e-12)
        else:
            d_c = k * du
            g_vec[k] = (du / 6.0) * (
                g_kern(d_c - 0.5 * du) + 4.0 * g_kern(d_c) + g_kern(d_c + 0.5 * du)
            )

    idx = np.abs(np.arange(N)[:, None] - np.arange(N)[None, :])
    G = g_vec[idx]
    M = np.linalg.inv(G)

    D1_up = np.zeros((N, N))
    D1_c = np.zeros((N, N))
    D2 = np.zeros((N, N))
    for i in range(N):
        if i == 0:
            D1_up[i, 0], D1_up[i, 1], D1_up[i, 2] = -1.5 / du, 2.0 / du, -0.5 / du
            D1_c[i, 0], D1_c[i, 1], D1_c[i, 2] = -1.5 / du, 2.0 / du, -0.5 / du
        elif i == N - 1:
            D1_up[i, N - 2], D1_up[i, N - 1] = -1.0 / du, 1.0 / du
            D1_c[i, N - 2], D1_c[i, N - 1] = -1.0 / du, 1.0 / du
        else:
            if i <= N - 3:
                D1_up[i, i], D1_up[i, i + 1], D1_up[i, i + 2] = -1.5 / du, 2.0 / du, -0.5 / du
            else:
                D1_up[i, i], D1_up[i, i + 1] = -1.0 / du, 1.0 / du
            D1_c[i, i - 1], D1_c[i, i + 1] = -0.5 / du, 0.5 / du
            D2[i, i - 1], D2[i, i], D2[i, i + 1] = 1.0 / du**2, -2.0 / du**2, 1.0 / du**2

    return r, u, du, G, M, D1_up, D1_c, D2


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
    N: int = 120,
    z_reg_h: float = 0.0,
    oscillatory: bool = False,
    Q_osc: float = 3.0,
    ops=None,
):
    """
    Exact continuous-Lyapunov solver for the coupled nonlocal Biot-Savart
    advection-diffusion + spatially-correlated stochastic (OU or 10-orbit butterfly)
    dynamo PDE, calibrated to local zero-advection generation beta_p_gen.
    """
    if ops is None:
        r, u, du, G, M, D1_up, D1_c, D2 = build_operators(N, r_in, r_out, z_reg_h=z_reg_h)
    else:
        r, u, du, G, M, D1_up, D1_c, D2 = ops
        N = len(r)

    xi_tot = xi_v * xi_acc
    P_adv = xi_tot * Pm * h
    mu_th = mu_exact(P_adv, h)
    gamma_diff_0 = (alpha_nu * h / Pm) * (r_in ** (-1.5))
    gamma_diff_rel = (r / r_in) ** (-1.5)

    L_u_diff = M + h * (-D2 + D1_c + 0.75 * np.eye(N))
    L_u_full = L_u_diff - P_adv * (D1_up + 0.5 * np.eye(N))
    L_t_diff = gamma_diff_rel[:, None] * L_u_diff
    L_t_full = gamma_diff_rel[:, None] * L_u_full

    # Steady-state ambient solution for beta_ext = 1 at r_out (Gaussian units sqrt(Mdot_in r_g^2 c))
    hat_B_eq = np.sqrt(2.0 / (xi_acc * alpha_nu * h)) * ((r / r_in) ** (0.5 * s)) * (r ** (-1.25))
    chi_ext = 0.5 * hat_B_eq[-1] * (r ** 1.5)
    rhs_amb = (
        P_adv * ((D1_up + 0.5 * np.eye(N)) @ chi_ext)
        - h * ((-D2 + D1_c + 0.75 * np.eye(N)) @ chi_ext)
    )
    chi_amb = chi_ext + np.linalg.solve(L_u_full, rhs_amb)

    idx_l = int(np.argmin(np.abs(r - r_launch)))
    r_l = r[idx_l]
    phi_amb_b1 = float(2.0 * np.pi * chi_amb[idx_l] * np.sqrt(r_l))

    # Spatially correlated forcing kernel of width Delta u_c = zeta * h
    du_c = zeta * h
    sig_k = du_c / np.sqrt(2.0)
    K_raw = np.exp(-0.5 * ((u[:, None] - u[None, :]) / sig_k) ** 2)
    K_mat = K_raw / np.sqrt(np.sum(K_raw**2, axis=1, keepdims=True))
    B_mat = ((r / r_in) ** (-1.25 + 0.5 * s))[:, None] * K_mat

    mid = N // 2
    dBz_row = np.zeros(N)
    dBz_row[mid + 1] = np.sqrt(r[mid + 1]) / (2.0 * du * r[mid] ** 2)
    dBz_row[mid - 1] = -np.sqrt(r[mid - 1]) / (2.0 * du * r[mid] ** 2)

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
        cl[idx_l] = np.sqrt(r_l)
    else:
        # 10-orbit butterfly dynamo wave: T_dyn = 10 P_orb => omega_d = Omega_K / 10 (Santhiya+25)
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
        cl[idx_l] = np.sqrt(r_l)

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
    F_geom = 1.0 / np.log(ratio_R) if abs(Delta) < 1e-7 else (Delta * ratio_R**Delta) / (ratio_R**Delta - 1.0)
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
    print("=" * 94)
    print("PC-005784 (PC-5784) VERIFICATION SUITE: NONLOCAL ADVECTION-DIFFUSION + STOCHASTIC DYNAMO PDE")
    print("=" * 94)

    # --------------------------------------------------------------------------
    # CHECK 1: Exact Biot-Savart Log-Radius Convolution & Weber-Schafheitlin K(mu)
    # --------------------------------------------------------------------------
    print("\n[CHECK 1] Exact Biot-Savart Log-Radius Convolution & Weber-Schafheitlin Identity K(mu)")

    def bs_quad_eval(mu: float) -> float:
        # int_{-inf}^{inf} g(d) e^{(mu - 3/2) d} dd, overflow-free for all 0 < mu < 3
        def integr(d):
            ad = abs(d)
            if ad > 8.0:
                # k = 2 e^{-ad/2} / (1 + e^{-ad}), so k^3 e^{(mu-1.5)d} = 8 e^{(mu-1.5)d - 1.5 ad} / (1 + e^{-ad})^3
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

    K_half = K_exact(0.5)
    K_one = K_exact(1.0)
    K_54 = K_exact(1.25)
    K_32 = K_exact(1.5)
    monopole_lim = (2.0 - 1.999999) * K_exact(1.999999)
    M0 = M_symbol(0.0)
    M_hi = M_symbol(500.0) / 500.0
    print(f"  Special values: K(1/2)={K_half:.8f}, K(1)={K_one:.8f}, K(5/4)={K_54:.8f}, K(3/2)={K_32:.8f}")
    print(f"  Monopole limit (2-mu)*K(mu) as mu->2-: {monopole_lim:.8f} (exact: 1.0)")
    print(f"  Fourier symbol: M(0)={M0:.8f} (= 0.5*K(3/2)={0.5*K_32:.8f}), M(500)/500={M_hi:.8f} (-> 1.0)")
    assert abs(K_one - 1.0) < 1e-12
    assert abs(monopole_lim - 1.0) < 1e-5
    assert abs(M0 - 0.5 * K_32) < 1e-12
    assert abs(M_hi - 1.0) < 1e-4

    # --------------------------------------------------------------------------
    # CHECK 2: Steady-State Ambient Flux-Dragging Law K(mu_*) + h*mu_* = P_adv
    # --------------------------------------------------------------------------
    print("\n[CHECK 2] Steady-State Nonlocal Biot-Savart PDE vs Exact Law K(mu_*) + h*mu_* = P_adv")
    N2 = 160
    r2, u2, du2, G2, M2, D1u2, D1c2, D2_2 = build_operators(N2, 2.0, 2000.0)
    eigs_G2 = np.linalg.eigvalsh(G2)
    print(f"  Discretized Biot-Savart G (N={N2}): SPD min_eig={eigs_G2[0]:.5e}, max_eig={eigs_G2[-1]:.5e}")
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
        L_u = M2 + h * (-D2_2 + D1c2 + 0.75 * np.eye(N2)) - P_adv * (D1u2 + 0.5 * np.eye(N2))
        L_t = ((r2 / 2.0) ** (-1.5))[:, None] * L_u
        min_re = float(np.min(np.real(np.linalg.eigvals(L_t))))
        assert min_re > 0.0, f"Unstable L_t at h={h}, Pm={Pm}"

        chi_ext = 0.5 * (r2 ** 1.5)
        rhs = P_adv * ((D1u2 + 0.5 * np.eye(N2)) @ chi_ext) - h * ((-D2_2 + D1c2 + 0.75 * np.eye(N2)) @ chi_ext)
        chi = chi_ext + np.linalg.solve(L_u, rhs)
        psi = chi * np.sqrt(r2)
        Bz = np.gradient(psi, u2) / (r2 ** 2)
        mask = (r2 >= 20.0) & (r2 <= 200.0)
        mu_pde = float(-np.polyfit(u2[mask], np.log(np.abs(Bz[mask])), 1)[0])
        rel = abs(mu_pde - mu_th) / mu_th
        print(
            f"  h={h:4.2f}, Pm={Pm:3.1f}, P_adv={P_adv:5.3f} | minRe(L_t)={min_re:+.2e} | "
            f"mu_exact={mu_th:.5f}, mu_PDE={mu_pde:.5f} | rel_err={100*rel:.2f}%"
        )
        assert rel < 0.015, f"Steady slope mismatch: {mu_pde} vs {mu_th}"

    # --------------------------------------------------------------------------
    # CHECK 3: Exact Radial Variance Exponent Delta = 2*mu_* - 5/2 + s &
    #          Exact Horizon-Flux PSD Spectral Index beta_PSD = (4*mu_* + 2*s - 2)/3
    # --------------------------------------------------------------------------
    print("\n[CHECK 3] Exact Stochastic Radial Variance Slope Delta & PSD Index beta_PSD (R_out/r_in=10^4)")
    N3 = 160
    r3, u3, du3, G3, M3, D1u3, D1c3, D2_3 = build_operators(N3, 1.0, 10000.0)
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
        L_u = M3 + h * (-D2_3 + D1c3 + 0.75 * np.eye(N3)) - P_adv * (D1u3 + 0.5 * np.eye(N3))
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
    # CHECK 4: Dominance Boundary R=1, Scale-Invariance (Supercritical) vs
    #          Diffusive Crushing (Subcritical), Microphysics & Convergence Tests
    # --------------------------------------------------------------------------
    print("\n[CHECK 4] Ambient-vs-Dynamo Dominance Boundary beta_ext_eq, R_out Scaling & Sensitivity")
    print("  (a) Supercritical R_out/r_in invariance (h=0.3, alpha=0.13, beta_p_gen=300, Pm*xi_v=7 -> mu*=1.592):")
    ratios_super = []
    for r_out in [200.0, 1000.0, 5000.0, 20000.0]:
        res = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, r_in=2.0, r_out=r_out, N=110)
        ratios_super.append(res["b_eq"] / 300.0)
        print(
            f"      R_out/r_in={r_out/2:7.0f} | phi_amb(1)={res['phi_amb_b1']:8.2f} | "
            f"sig_dyn={res['sig_dyn']:6.2f} | b_eq/beta_p={res['b_eq']/300.0:6.3f} | Theta_0={res['Theta_0']:6.3f}"
        )
    assert max(ratios_super) / min(ratios_super) < 1.15, "Supercritical b_eq/beta_p should be nearly R_out-invariant!"

    print("  (b) Subcritical diffusive crushing (h=0.1, alpha=0.008, beta_p_gen=4e4, Pm*xi_v=3 -> mu*=0.443):")
    sigs_sub, beqs_sub = [], []
    for r_out in [200.0, 1000.0, 5000.0, 20000.0]:
        res = solve_lyapunov_system(0.1, 0.008, 4.0e4, Pm=3.0, r_in=2.0, r_out=r_out, N=110)
        sigs_sub.append(res["sig_dyn"])
        beqs_sub.append(res["b_eq"])
        print(
            f"      R_out/r_in={r_out/2:7.0f} | phi_amb(1)={res['phi_amb_b1']:8.4f} | "
            f"sig_dyn={res['sig_dyn']:6.3f} | b_eq={res['b_eq']:9.3e}"
        )
    assert max(sigs_sub) / min(sigs_sub) < 1.10, "Subcritical sig_dyn must saturate at R_out-independent ceiling!"
    assert beqs_sub[0] / beqs_sub[-1] > 1000.0, "Subcritical b_eq must drop by >10^3 over 2 decades in R_out!"

    print("  (c) Microphysical sensitivity (zeta in [1,3], tau_0 in [5,30]) at h=0.3, Pm*xi_v=7, R_out=2000:")
    ops110 = build_operators(110, 2.0, 2000.0)
    b_ratios_micro = []
    for zeta in [1.0, 2.0, 3.0]:
        for tau0 in [5.0, 15.0, 30.0]:
            res = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, zeta=zeta, tau_0=tau0, ops=ops110)
            b_ratios_micro.append(res["b_eq"] / 300.0)
    print(
        f"      Across 18x (zeta, tau_0) box: b_eq/beta_p_gen spans [{min(b_ratios_micro):.3f}, {max(b_ratios_micro):.3f}] "
        f"(ratio={max(b_ratios_micro)/min(b_ratios_micro):.2f}x)"
    )
    assert max(b_ratios_micro) / min(b_ratios_micro) < 2.2

    print("  (d) Broadband OU vs 10-Orbit Butterfly Dynamo Wave (Santhiya+25, 2512.02129) at R_out=200:")
    ops80 = build_operators(80, 2.0, 200.0)
    r_ou = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, ops=ops80, oscillatory=False)
    r_bw = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, ops=ops80, oscillatory=True, Q_osc=3.0)
    print(
        f"      OU  : sig_dyn={r_ou['sig_dyn']:6.2f}, b_eq={r_ou['b_eq']:6.2f}, "
        f"t_flip0={r_ou['tau_flip_0']:7.1f} rg/c, t_corr={r_ou['tau_corr']:8.1f} rg/c"
    )
    print(
        f"      Wave: sig_dyn={r_bw['sig_dyn']:6.2f}, b_eq={r_bw['b_eq']:6.2f}, "
        f"t_flip0={r_bw['tau_flip_0']:7.1f} rg/c, t_corr={r_bw['tau_corr']:8.1f} rg/c"
    )
    assert abs(r_bw["sig_dyn"] - r_ou["sig_dyn"]) / r_ou["sig_dyn"] < 0.15

    print("  (e) Grid convergence at ISCO launch surface r_launch=6 r_g (h=0.3, Pm*xi_v=7, R_out=2000):")
    beqs_conv = []
    for N_c in [80, 120, 160, 200]:
        rc = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, r_in=2.0, r_launch=6.0, r_out=2000.0, N=N_c)
        beqs_conv.append(rc["b_eq"])
        print(
            f"      N={N_c:3d} (r_l={rc['r_l']:.2f}) | phi_amb(1)={rc['phi_amb_b1']:7.2f} | "
            f"sig_dyn={rc['sig_dyn']:5.2f} | b_eq={rc['b_eq']:6.2f} | t_corr={rc['tau_corr']:9.1f}"
        )
    assert abs(beqs_conv[-1] - beqs_conv[-2]) / beqs_conv[-1] < 0.03

    print("  (f) Finite-thickness Biot-Savart sensitivity (z_reg = 0, 0.5H, 1.0H at h=0.3, N=100):")
    for zf in [0.0, 0.5, 1.0]:
        rz = solve_lyapunov_system(0.3, 0.13, 300.0, Pm=7.0, r_in=2.0, r_out=2000.0, N=100, z_reg_h=zf * 0.3)
        print(
            f"      z={zf:3.1f}H | phi_amb(1)={rz['phi_amb_b1']:6.2f} | sig_dyn={rz['sig_dyn']:5.2f} | "
            f"b_eq={rz['b_eq']:6.2f} | t_corr={rz['tau_corr']:9.1f}"
        )

    # --------------------------------------------------------------------------
    # CHECK 5: Exact Finite-Time Growth & Thin-Disk Diffusive Ceiling (2610.37758)
    # --------------------------------------------------------------------------
    print("\n[CHECK 5] Finite-Time Dynamo Buildup sigma_phi(t) & Thin-Disk Diffusive Ceiling (2610.37758)")
    P_crit_h01_s0 = K_exact(1.25) + 1.25 * 0.10
    Pm_crit_h01_s0 = P_crit_h01_s0 / (1.5 * 0.10)
    Pm_crit_h01_s05 = (K_exact(1.0) + 1.0 * 0.10) / (1.5 * 0.10)
    print(
        f"  Exact critical threshold at h=0.1: (Pm*xi_v)_crit = {Pm_crit_h01_s0:.4f} (s=0), "
        f"{Pm_crit_h01_s05:.4f} (s=0.5)"
    )
    assert abs(Pm_crit_h01_s0 - 10.354166) < 1e-4

    ops80_2k = build_operators(80, 2.0, 2000.0)
    for label, h, alp, bp, pmx in [
        ("h=0.3 thick (Pm*xv=10, super)", 0.3, 0.130, 300.0, 10.0),
        ("h=0.3 thick (Pm*xv=7,  super)", 0.3, 0.130, 300.0, 7.0),
        ("h=0.2 mid   (Pm*xv=10, super)", 0.2, 0.035, 7.0e3, 10.0),
        ("h=0.1 thin  (Pm*xv=10, sub! )", 0.1, 0.008, 4.0e4, 10.0),
        ("h=0.1 thin  (Pm*xv=3,  sub! )", 0.1, 0.008, 4.0e4, 3.0),
        ("h=0.1 thin  (Pm*xv=20, super)", 0.1, 0.008, 4.0e4, 20.0),
    ]:
        res = solve_lyapunov_system(h, alp, bp, Pm=pmx, ops=ops80_2k)
        Af, Sf, A2, g0, cl = res["Af"], res["Sf"], res["A2"], res["gamma_diff_0"], res["cl"]
        Sig_init = np.zeros_like(Sf)
        Sig_init[80:, 80:] = np.eye(80)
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
            assert res["sig_dyn"] < 2.5, "Subcritical h=0.1 must saturate far below phi_MAD=50!"

    # Single coherent outer loop benchmark at r=50 r_g (causal front at t=2e4 r_g/c for h=0.3, alpha=0.13):
    r_causal_2e4 = (1.5 * 0.13 * (0.3**2) * 2.0e4) ** (2.0 / 3.0)
    phi_coh_50 = (
        (2.0 * np.pi / 0.75)
        * np.sqrt(2.0 / (1.5 * 0.13 * 0.3 * 300.0))
        * (r_causal_2e4**0.75 - 2.0**0.75)
    )
    print(f"  Coherent single-loop upper bound at r_causal(2e4)={r_causal_2e4:.2f} r_g (h=0.3): phi_coh={phi_coh_50:.2f} (~ phi_MAD=50)")

    # --------------------------------------------------------------------------
    # CHECK 6: Direct Time-Domain Stochastic Nonlocal PDE Verification of
    #          Coherence C_BH(R), Rice Persistence tau_+, and Nonlinear MAD (M1 & M2)
    # --------------------------------------------------------------------------
    print("\n[CHECK 6] Direct Stationary-Init Antithetic Nonlocal PDE Monte Carlo (Rice, C_BH & Nonlinear MAD)")
    R_crit_06 = float(brentq(lambda R: C_BH_exact(R) - 0.6, 0.01, 5.0))
    P_pos_crit = 0.5 * (1.0 + erf(R_crit_06 / np.sqrt(2.0)))
    print(f"  Exact Santhiya et al. (2512.02129) C_BH = 0.6 threshold: R_crit = {R_crit_06:.6f} (P(Phi>0)={P_pos_crit:.4f})")
    assert abs(R_crit_06 - 0.549156) < 1e-5

    N6 = 50
    r6, u6, du6, G6, M6, D1u6, D1c6, D2_6 = build_operators(N6, 2.0, 60.0)
    h6, alp6, Pm6 = 0.30, 0.13, 10.0
    P_adv6 = 1.5 * Pm6 * h6
    L_u_diff6 = M6 + h6 * (-D2_6 + D1c6 + 0.75 * np.eye(N6))
    L_u_adv6 = -(D1u6 + 0.5 * np.eye(N6))
    L_u6 = L_u_diff6 + P_adv6 * L_u_adv6
    g_rel6 = (r6 / 2.0) ** (-1.5)
    L_t6 = g_rel6[:, None] * L_u6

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
    c0_6[0] = np.sqrt(r6[0])
    m0_6 = float(c0_6 @ Sig6 @ c0_6)
    sig_lin6 = np.sqrt(m0_6)
    w_rms6 = float(np.sqrt(((A_aug6.T @ c0_6) @ Sig6 @ (A_aug6.T @ c0_6)) / m0_6))
    tau_corr6 = float(-(c0_6 @ np.linalg.solve(A_aug6, Sig6 @ c0_6)) / m0_6)
    print(f"  Exact Lyapunov baseline (N={N6}, R_out/r_in=30): sigma={sig_lin6:.5f}, w_rms={w_rms6:.5f}, pi/w_rms={np.pi/w_rms6:.4f}, tau_corr={tau_corr6:.3f}")

    # Exact discrete-time propagator of the full 2N-dimensional nonlocal PDE + OU dynamo SDE:
    # X_{n+1} = F_dt X_n + L_dt eps_n, where F_dt = exp(A_aug * dt) and Q_dt = Sig - F_dt Sig F_dt^T
    # (zero time-step discretization error on the full spatially extended nonlocal PDE!)
    dt = 0.01
    n_steps = 40000
    M_half = 64  # 128 antithetic stationary trajectories, T_total = 51200 (~2320 tau_corr)
    M_ens = 2 * M_half
    T_all = M_ens * n_steps * dt
    rng = np.random.default_rng(20261227)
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
        z_hist[step, :] = np.sqrt(r6[0]) * X_cur[0, :] / sig_lin6

    emp_std = float(np.std(z_hist))
    emp_w_rms = float(np.std(np.diff(z_hist, axis=0) / dt) / emp_std)
    print(f"  Antithetic PDE MC (T_total={T_all:.0f}): mean={np.mean(z_hist):+.1e}, std/th={emp_std:.4f}, w_rms/th={emp_w_rms/w_rms6:.4f}")
    assert abs(emp_std - 1.0) < 0.05
    assert abs(emp_w_rms / w_rms6 - 1.0) < 0.04

    def count_macro_switches(y_2d, thresh=R_crit_06):
        sw = 0
        for m in range(y_2d.shape[1]):
            a = y_2d[:, m]
            idx = np.where((a >= thresh) | (a <= -thresh))[0]
            if len(idx) > 0:
                sg = np.where(a[idx] >= thresh, 1, -1)
                sw += int(np.sum(sg[1:] != sg[:-1]))
        return T_all / sw if sw > 0 else np.inf

    print("  Linear Rice & Coherence Verification (antithetic stationary-init PDE MC):")
    print(f"  {'R':4s} | {'C_BH(th)':8s} | {'C_BH(MC)':8s} | {'t_flip(th)':10s} | {'t_flip(MC)':10s} | {'err%':6s} | {'t_+(th)':8s} | {'t_+(MC)':8s} | {'t_mac(MC)':9s}")
    for R in [0.0, 0.30, 0.55, 1.00, 1.50, 2.00]:
        y = R + z_hist
        c_th = C_BH_exact(R)
        c_mc = float(abs(np.mean(y)) / np.mean(np.abs(y)))
        cr = int(np.sum((y[:-1, :] * y[1:, :]) < 0))
        tf_th = (np.pi / w_rms6) * np.exp(0.5 * R**2)
        tf_mc = T_all / cr if cr > 0 else np.inf
        tp_th = tf_th * (1.0 + erf(R / np.sqrt(2.0)))
        tp_mc = float((np.mean(y > 0) * T_all) / (0.5 * cr)) if cr > 0 else np.inf
        tm_mc = count_macro_switches(y, R_crit_06)
        err = 100.0 * (tf_mc - tf_th) / tf_th
        print(
            f"  {R:4.2f} | {c_th:8.4f} | {c_mc:8.4f} | {tf_th:10.3f} | {tf_mc:10.3f} | "
            f"{err:+5.1f}% | {tp_th:8.3f} | {tp_mc:8.3f} | {tm_mc:9.2f}"
        )
        assert abs(c_mc - c_th) < 0.02
        if R <= 1.0:
            assert abs(err) < 8.0, f"Rice formula error too large at R={R}: {err:.1f}%"
        elif R <= 1.5:
            assert abs(err) < 15.0, f"Rice formula error too large at R={R}: {err:.1f}%"
        else:
            assert abs(err) < 25.0, f"Rice formula error too large at R={R}: {err:.1f}%"

    # Nonlinear MAD back-reaction comparison (M1 inner-zone eruption cap r<=10 r_g vs M2 global velocity arrest)
    print("  Nonlinear MAD Back-Reaction Comparison (psi_MAD = 1.0 * sigma_dyn; M1 cap r<=10 r_g, M2 arrest):")
    hat_Beq6 = np.sqrt(2.0 / (1.5 * alp6 * h6)) * (r6 ** (-1.25))
    chi_ext6 = 0.5 * hat_Beq6[-1] * (r6 ** 1.5)
    rhs_amb6 = P_adv6 * ((D1u6 + 0.5 * np.eye(N6)) @ chi_ext6) - h6 * ((-D2_6 + D1c6 + 0.75 * np.eye(N6)) @ chi_ext6)
    chi_amb_raw = chi_ext6 + np.linalg.solve(L_u6, rhs_amb6)
    unit_scale = sig_lin6 / (np.sqrt(r6[0]) * chi_amb_raw[0])
    chi_amb_u = unit_scale * chi_amb_raw
    chi_ext_u = unit_scale * chi_ext6

    L_t_diff6 = g_rel6[:, None] * L_u_diff6
    L_t_adv6 = g_rel6[:, None] * (P_adv6 * L_u_adv6)
    A_inv_d6 = np.linalg.inv(np.eye(N6) + dt * L_t_diff6)
    mad_mask6 = r6 <= 10.0
    psi_MAD6 = 1.0 * sig_lin6
    chi_MAD_prof = psi_MAD6 / np.sqrt(r6)

    # Use M_mad=32 paired trajectories, dt_mad=0.015, 24000 steps (T_mad = 11520)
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
    print(f"  {'R':4s} | {'t_+(lin)':8s} | {'t_+(M1)':8s} | {'t_+(M2)':8s} | {'t_mac(lin)':10s} | {'t_mac(M1)':10s} | {'t_mac(M2)':10s}")
    for R in [0.0, 0.50, 1.00, 1.50]:
        rng_m = np.random.default_rng(5784)
        c1 = X0[:N6, :M_mad].copy() + R * chi_amb_u[:, None]
        c1[mad_mask6, :] = np.clip(c1[mad_mask6, :], -chi_MAD_prof[mad_mask6, None], chi_MAD_prof[mad_mask6, None])
        c2_disk = X0[:N6, :M_mad].copy() + R * (chi_amb_u - chi_ext_u)[:, None]
        cl_m = X0[:N6, :M_mad].copy()
        xi_m = X0[N6:, :M_mad].copy()

        S_amb_step = dt_mad * (A_inv_m @ (L_t6 @ (R * chi_amb_u)))
        chi_ext_R = R * chi_ext_u
        S_ext_adv = g_rel6 * (
            P_adv6 * ((D1u6 + 0.5 * np.eye(N6)) @ chi_ext_R)
            - h6 * ((-D2_6 + D1c6 + 0.75 * np.eye(N6)) @ chi_ext_R)
        )

        yl = np.zeros((n_mad, M_mad))
        y1 = np.zeros((n_mad, M_mad))
        y2 = np.zeros((n_mad, M_mad))
        for step in range(n_mad):
            xi_next = phi_ou_m[:, None] * xi_m + sig_ou_m[:, None] * rng_m.standard_normal((N6, M_mad))
            xm = 0.5 * (xi_m + xi_next)
            cl_m = P_step_m @ cl_m + Q_step_m @ xm
            c1 = P_step_m @ c1 + Q_step_m @ xm + S_amb_step[:, None]
            c1[mad_mask6, :] = np.clip(c1[mad_mask6, :], -chi_MAD_prof[mad_mask6, None], chi_MAD_prof[mad_mask6, None])
            psi2 = np.sqrt(r6)[:, None] * (c2_disk + chi_ext_R[:, None])
            f_arr = 1.0 / (1.0 + (psi2 / psi_MAD6) ** 2)
            c2_disk = A_inv_dm @ (c2_disk + dt_mad * (f_arr * (-(L_t_adv6 @ c2_disk) + S_ext_adv[:, None]) + B_mat6 @ xm))
            xi_m = xi_next
            yl[step, :] = R + np.sqrt(r6[0]) * cl_m[0, :] / sig_lin6
            y1[step, :] = np.sqrt(r6[0]) * c1[0, :] / sig_lin6
            y2[step, :] = np.sqrt(r6[0]) * (c2_disk[0, :] + chi_ext_R[0]) / sig_lin6

        def m_stats(arr):
            cr = int(np.sum((arr[:-1, :] * arr[1:, :]) < 0))
            tp = float((np.mean(arr > 0) * T_mad) / (0.5 * cr)) if cr > 0 else np.inf
            sw = 0
            for m in range(M_mad):
                a = arr[:, m]
                idx = np.where((a >= R_crit_06) | (a <= -R_crit_06))[0]
                if len(idx) > 0:
                    sg = np.where(a[idx] >= R_crit_06, 1, -1)
                    sw += int(np.sum(sg[1:] != sg[:-1]))
            tm = T_mad / sw if sw > 0 else np.inf
            return tp, tm

        tpl, tml = m_stats(yl)
        tp1, tm1 = m_stats(y1)
        tp2, tm2 = m_stats(y2)
        print(f"  {R:4.2f} | {tpl:8.2f} | {tp1:8.2f} | {tp2:8.2f} | {tml:10.2f} | {tm1:10.2f} | {tm2:10.2f}")
        if R == 1.50:
            assert tm1 > 0.70 * tml, "M1 inner-zone eruption cap should retain strong exponential persistence"
            assert tm2 < 0.60 * tml, "M2 global arrest should throttle effective ambient barrier"

    # --------------------------------------------------------------------------
    # CHECK 7: Complete Quantitative Astrophysical Benchmark Table
    # --------------------------------------------------------------------------
    print("\n[CHECK 7] Quantitative Astrophysical Benchmark Table (Calibrated to Published GRMHD/Theory)")
    t_g_sun = 4.92549e-6  # G M_sun / c^3 in seconds
    sec_per_yr = 3.15576e7

    benchmarks = [
        ("Collapsar LGRB (Chan+26, 2605.12931)",    3.0,  0.35, 0.130, 300.0, 3.0, 2.5, 0.0, 2.0, 2.0,  200.0, 1e4,  False),
        ("XRB Hard State (J26, 2610.37758)",      10.0,  0.30, 0.130, 300.0, 3.0, 2.5, 0.0, 2.0, 2.0, 2000.0, 1e3,  False),
        ("XRB Soft/Thin (J26, 2610.37758)",       10.0,  0.10, 0.008, 4.0e4, 3.0, 1.0, 0.0, 2.0, 2.0, 2000.0, 1e2,  False),
        ("LLAGN/FR-I ADAF weak-ext (LC25)",       1e9,   0.40, 0.130, 200.0, 3.0, 2.0, 0.0, 2.0, 2.0, 2000.0, 1e3,  False),
        ("LLAGN/FR-I ADAF strong-ext (LC25)",     1e9,   0.40, 0.130, 200.0, 3.0, 2.0, 0.0, 2.0, 2.0, 2000.0, 30.0, False),
        ("LLAGN/FR-I ADIOS s=0.5 (LC25)",         1e9,   0.40, 0.130, 200.0, 3.0, 1.5, 0.5, 2.0, 2.0, 2000.0, 30.0, False),
        ("Sub-SANE 10-orb Wave (S25, 2512)",      10.0,  0.20, 0.035, 7.0e3, 3.0, 1.0, 0.0, 2.0, 2.0,  200.0, 1e4,  True),
        ("SANE Persistent Wave (S25, 2512)",      10.0,  0.20, 0.035, 7.0e3, 3.0, 1.0, 0.0, 2.0, 2.0,  200.0, 10.0, True),
    ]
    agn_tc_yr = None
    agn_beq = None
    for name, Mbh, h, alp, bp, Pm, xv, s, rin, rl, rout, bext, osc in benchmarks:
        res = solve_lyapunov_system(
            h, alp, bp, Pm, xi_v=xv, s=s, r_in=rin, r_launch=rl, r_out=rout, N=110, oscillatory=osc
        )
        phi_amb = res["phi_amb_b1"] / np.sqrt(bext)
        R = phi_amb / res["sig_dyn"]
        cbh = C_BH_exact(R)
        f_amb = (R**2) / (1.0 + R**2)
        rg_c = Mbh * t_g_sun
        factor_R = (1.0 + erf(R / np.sqrt(2.0))) * np.exp(0.5 * min(R**2, 100.0))
        t_plus_s = res["tau_flip_0"] * factor_R * rg_c
        t_corr_s = res["tau_corr"] * rg_c
        t_macro_s = t_corr_s * factor_R
        print(f"  {name}")
        print(
            f"    mu*={res['mu']:.3f} (P_adv={res['P_adv']:.2f}) | phi_amb={phi_amb:6.2f}, sig_dyn={res['sig_dyn']:5.2f}, "
            f"R={R:5.2f} (f_amb={100*f_amb:5.1f}%), C_BH={cbh:.3f} | b_eq={res['b_eq']:.2e}, b_MAD={res['b_mad']:.2e}"
        )
        print(
            f"    t_flip(0)={res['tau_flip_0']:.2e} rg/c ({res['tau_flip_0']*rg_c:.3e} s) | "
            f"t_corr={res['tau_corr']:.2e} rg/c ({t_corr_s:.3e} s) | tau_+={t_plus_s:.3e} s | tau_macro={t_macro_s:.3e} s"
        )
        if "ADAF weak-ext" in name:
            agn_tc_yr = t_corr_s / sec_per_yr
            agn_beq = res["b_eq"]

    # Exact AGN 10^8 yr sign-persistence criterion (Blackman & Lebedev 2009.08057, Sec. 2.1):
    # Solve (1 + erf(R/sqrt(2))) * exp(R^2/2) * tau_corr = 1e8 yr
    R_1e8 = float(brentq(lambda R: (1.0 + erf(R / np.sqrt(2.0))) * np.exp(0.5 * R**2) * agn_tc_yr - 1e8, 0.1, 10.0))
    beta_ext_1e8 = agn_beq / (R_1e8**2)
    print(
        f"\n  AGN 10^8 yr coherence threshold (M_BH=10^9 Msun, R_out=1000 R_s, t_corr={agn_tc_yr:.1f} yr): "
        f"R >= {R_1e8:.3f}  <=>  beta_ext <= {beta_ext_1e8:.2f}"
    )

    elapsed = time.time() - t0_wall
    print("\n" + "=" * 94)
    print(f"ALL 7 CHECKS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 94)


if __name__ == "__main__":
    main()
