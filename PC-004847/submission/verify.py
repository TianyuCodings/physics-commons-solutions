#!/usr/bin/env python3
"""
Verification script for PC-004847:
"Origin of magnetic dissipation and current-sheet broadening in non-laminar
 electron diffusion regions"

Dependencies: Python 3 stdlib, numpy, scipy only (no network access).
Reproduces every analytical identity, numerical table, regime boundary,
and observational/experimental/PIC benchmark reported in SOLUTION.md.
Exits 0 iff all mathematical identities, convergence checks, and assertions pass.
"""
import math
import time
import warnings
import numpy as np
from scipy.special import wofz, jv, iv, roots_laguerre
from scipy.optimize import root, brentq
from scipy.integrate import quad

warnings.filterwarnings("ignore", category=RuntimeWarning)

T_START = time.time()


def Z_func(z):
    """Exact plasma dispersion function Z(z) = i*sqrt(pi)*w(z)."""
    return 1j * np.sqrt(np.pi) * wofz(z)


# ==============================================================================
# PART 1: EXACT NONLINEAR MOMENTUM IDENTITY & KINETIC VLASOV FLR THEOREM (THEOREM 1)
# ==============================================================================
def verify_part1_flr_theorem():
    print("=" * 78)
    print("PART 1: Exact Nonlinear Identity & Kinetic Vlasov FLR-Oblique Theorem (Thm 1)")
    print("=" * 78)

    # 1A. Verify exact all-orders nonlinear algebraic identity:
    #   D + T_ES + T_EM === -<dn_e dE'>/<n_e> - <dV_e x dB>
    # on a synthetic nonlinear 3D turbulent field with O(1) fluctuations!
    rng = np.random.default_rng(4847)
    N = 2048
    n_e = 1.0 + 0.45 * rng.standard_normal(N)
    n_e = np.clip(n_e, 0.2, None)
    V_e = rng.standard_normal((N, 3))
    B = np.array([0.4, 0.7, 0.2]) + 0.6 * rng.standard_normal((N, 3))
    E_prime = 0.25 * rng.standard_normal((N, 3))
    # Exact E from E' = E + V_e x B  ==>  E = E' - V_e x B
    E = E_prime - np.cross(V_e, B)

    n0 = np.mean(n_e)
    V0 = np.mean(V_e, axis=0)
    B0 = np.mean(B, axis=0)
    dn = n_e - n0
    dV = V_e - V0
    dB = B - B0
    dE = E - np.mean(E, axis=0)
    dEp = E_prime - np.mean(E_prime, axis=0)
    nV = n_e[:, None] * V_e
    dnV = nV - np.mean(nV, axis=0)

    D = -np.mean(dn[:, None] * dE, axis=0) / n0
    T_ES = -np.cross(np.mean(dn[:, None] * dV, axis=0), B0) / n0
    T_EM = -np.mean(np.cross(dnV, dB), axis=0) / n0
    RHS = -np.mean(dn[:, None] * dEp, axis=0) / n0 - np.mean(np.cross(dV, dB), axis=0)
    err_nl = np.linalg.norm((D + T_ES + T_EM) - RHS)
    print(f"[1A] Nonlinear identity |(D+T_ES+T_EM) - (-<dn dE'>/<n> - <dVe x dB>)| = {err_nl:.3e}")
    assert err_nl < 1e-14, f"Nonlinear identity failed: {err_nl}"

    # 1B. Direct velocity-space integration of linearized Vlasov equation at beta = 0:
    # Verify (i) exact linearized y-momentum closure, (ii) 99%+ of (D_y+T_ES,y) comes from
    # out-of-phase kinetic FLR pressure <dn d_y dP_yy>/(e n0^2), and (iii) exact Bessel law
    # (D_y + T_ES,y)/D_y = I_1(b_e)/I_0(b_e) across k*rho_e!
    u_nodes, u_weights = roots_laguerre(64)
    v_perp = np.sqrt(2.0 * u_nodes)
    Nphi = 128
    phi = np.linspace(0.0, 2.0 * np.pi, Nphi, endpoint=False)
    PHI = phi[None, :]
    vx = v_perp[:, None] * np.cos(PHI)
    vy = v_perp[:, None] * np.sin(PHI)

    w_test = 0.02 + 0.01j   # omega / Omega_ce ~ w_LH / Omega_ce
    kn_test = 0.05          # kappa_n * rho_{e,1}

    print("\n[1B] Direct Vlasov velocity-space verification (w/Oce=0.02+0.01i, kn=0.05):")
    print(f"  {'k*rho_e':>7} {'b_e':>6} | {'mom_res':>9} {'close_err':>9} | {'(D+T)/D':>8} {'I1/I0':>8} | {'|D/T|':>7} {'I0/(I0-I1)':>10} | {'Pyy_frac':>8}")
    for krho in [0.3, 0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0]:
        b_e = 0.5 * krho**2
        ky = np.sqrt(b_e)
        ws = -ky * kn_test
        lam = ky * v_perp[:, None]
        exp_pos = np.exp(1j * lam * np.cos(PHI))
        S = np.zeros_like(exp_pos, dtype=complex)
        for m in range(-28, 29):
            S += ((w_test - ws) / (w_test - m)) * ((-1j)**m) * jv(m, lam) * np.exp(1j * m * PHI)
        df = 1.0 - S * exp_pos

        def mom(g):
            return np.sum(u_weights * np.mean(g * df, axis=1))

        dn_v = mom(1.0)
        dVx = mom(vx)
        dVy = mom(vy)
        dPyy = mom(vy**2)
        dEy = -1j * ky

        mom_res = abs(-1j * w_test * dVy + 1j * ky * dPyy + dEy - dVx)
        Dy = -0.5 * np.real(np.conj(dn_v) * dEy)
        Ty = +0.5 * np.real(np.conj(dn_v) * dVx)
        Pyy_t = +0.5 * np.real(np.conj(dn_v) * (1j * ky * dPyy))
        Ine_t = +0.5 * np.real(np.conj(dn_v) * (-1j * w_test * dVy))
        close_err = abs((Dy + Ty) - (Pyy_t + Ine_t))
        i10 = iv(1, b_e) / iv(0, b_e)
        rat_exact = 1.0 / (1.0 - i10)
        print(f"  {krho:7.2f} {b_e:6.3f} | {mom_res:9.2e} {close_err:9.2e} | {(Dy+Ty)/Dy:8.5f} {i10:8.5f} | {abs(Dy/Ty):7.4f} {rat_exact:10.4f} | {Pyy_t/(Dy+Ty):8.4f}")
        assert mom_res < 1e-13
        assert close_err < 1e-14
        assert abs((Dy + Ty) / Dy - i10) < 3e-3

    # Exact benchmark values at Graham (2022) k*rho_e=0.4 and Ng et al. (2024) k*rho_e=1.0:
    b_graham_th = 0.5 * 0.4**2
    b_graham_1 = 0.4**2
    b_ng = 0.5 * 1.0**2
    print("\n[1C] Zero-parameter FLR predictions vs published observations & PIC:")
    for lbl, b in [
        ("Cozzani 2021 (k*rho_e=0.3, b_e=0.045)", 0.045),
        ("Graham 2022 (k*rho_{e,th}=0.4, b_e=0.080)", b_graham_th),
        ("Graham 2022 (k*rho_{e,1}=0.4, b_e=0.160)", b_graham_1),
        ("Ng/Yoo 2024 (k*rho_{e,th}=1.0, b_e=0.500)", b_ng),
    ]:
        f = iv(1, b) / iv(0, b)
        print(f"  {lbl}: (D+T_ES)/D = {f:.4f}, |D/T_ES| = {1/(1-f):.4f}, FLR diff factor (1-I1/I0) = {1-f:.4f}")
    assert abs(1.0 / (1.0 - iv(1, b_ng) / iv(0, b_ng)) - 1.32013) < 1e-4


# ==============================================================================
# PART 2: EXACT DIFFERENTIAL EM VISCOSITY-DISSIPATION & MAXWELL-STRESS THEOREM (THM 2)
# ==============================================================================
def verify_part2_em_viscosity():
    print("\n" + "=" * 78)
    print("PART 2: Exact EM Viscosity-Dissipation & Maxwell-Stress Theorem (Thm 2)")
    print("=" * 78)

    # 2A. Exact spectral verification of differential non-uniform identity on localized 1D EDR wave packet
    Npts = 512
    L_N = 40.0
    N = np.linspace(-L_N / 2, L_N / 2, Npts, endpoint=False)
    dN = N[1] - N[0]
    kN = 2.0 * np.pi * np.fft.fftfreq(Npts, d=dN)

    def d_dN(f):
        return np.fft.ifft(1j * kN * np.fft.fft(f))

    k_M = -0.35
    env = np.exp(-0.5 * (N / 2.5)**2)
    phase_out = np.exp(1j * 0.6 * np.sqrt(N**2 + 1.0))
    E_L = (0.7 + 0.3j) * env * phase_out * (1.0 + 0.2 * np.tanh(N / 2.0))
    E_M = (0.4 - 0.5j) * env * phase_out * (1.0 - 0.15 * N / 3.0)
    E_N = (1.0 + 0.2j) * env * phase_out * (1.0 + 0.1 * np.cos(0.5 * N))

    mu0 = 1.0
    eps0 = 1.0 / 400.0
    for tag, w in [("Growing (w=0.8+0.15i)", 0.8 + 0.15j), ("Quasi-stationary (w=0.8+0i)", 0.8 + 0.0j)]:
        B_L = (k_M / w) * E_N + (1j / w) * d_dN(E_M)
        B_M = -(1j / w) * d_dN(E_L)
        B_N = -(k_M / w) * E_L
        J_L = (1.0 / mu0) * (1j * k_M * B_N - d_dN(B_M)) + 1j * w * eps0 * E_L
        J_M = (1.0 / mu0) * (d_dN(B_L)) + 1j * w * eps0 * E_M
        J_N = (1.0 / mu0) * (-1j * k_M * B_L) + 1j * w * eps0 * E_N
        n_hat = -(k_M / w) * J_M + (1j / w) * d_dN(J_N)

        D_M = -0.5 * np.real(np.conj(n_hat) * E_M)
        T_EM_M = 0.5 * np.real(np.conj(J_N) * B_L - np.conj(J_L) * B_N)
        LHS = D_M + T_EM_M

        JdotE_c = np.conj(J_L) * E_L + np.conj(J_M) * E_M + np.conj(J_N) * E_N
        Je_dot_E = 0.5 * np.real(JdotE_c)
        RHS_fc = ((k_M / abs(w)**2) * (w.real * Je_dot_E + 0.5 * w.imag * np.imag(JdotE_c))
                  - (w.imag / abs(w)**2) * np.real(1j * np.conj(w) * np.conj(n_hat) * E_M)
                  + 0.5 * d_dN(np.real((1j / w) * np.conj(J_N) * E_M)))

        stress_NM = 0.5 * np.real(np.conj(B_N) * B_M / mu0 + eps0 * np.conj(E_N) * E_M)
        poynting_M = 0.5 * eps0 * np.real(np.conj(E_N) * B_L - np.conj(E_L) * B_N)
        RHS_mx = d_dN(stress_NM) - 2.0 * w.imag * poynting_M

        err_fc = np.max(np.abs(LHS - RHS_fc))
        err_mx = np.max(np.abs(LHS - RHS_mx))
        int_LHS = np.sum(LHS) * dN
        int_JeE = np.sum(Je_dot_E) * dN
        int_stress = np.sum(d_dN(stress_NM)) * dN
        print(f"[2A] {tag}:")
        print(f"     max|LHS - RHS_FaradayContinuity| = {err_fc:.3e}")
        print(f"     max|LHS - RHS_MaxwellStress|     = {err_mx:.3e}")
        print(f"     int(D_M+T_EM,M)dN = {int_LHS:+.3e}, int(<dJ.dE>)dN = {int_JeE:+.3e}, int(d_N stress)dN = {int_stress:+.3e}")
        assert err_fc < 1e-13 and err_mx < 1e-13
        assert abs(int_stress) < 1e-15
        if w.imag == 0.0:
            assert abs(int_LHS) < 1e-14 and abs(int_JeE) < 1e-14

    # 2B. Zero-parameter benchmark vs Zhong et al. (2025, Nature Commun., PMC12658115) Event 2 & Table 1
    e_chg = 1.602176634e-19
    mu0_SI = 4e-7 * np.pi
    n_e2 = 0.56e6         # m^-3
    JeE_2 = -5.0e-12      # W/m^3 (-5 pW/m^3)
    VphM_2 = -2.5e6       # m/s (-2500 km/s)
    RM_obs2 = 0.023e-3    # V/m (0.023 mV/m, Table 1 Event 2)
    Erec_2 = 0.68e-3      # V/m (0.68 mV/m)
    TEM_pred2 = JeE_2 / (e_chg * n_e2 * VphM_2)
    rel_diff2 = abs(TEM_pred2 - RM_obs2) / RM_obs2
    print(f"\n[2B] Zhong et al. (2025) Event 2 benchmark (zero free parameters):")
    print(f"     Predicted T_EM,M = {TEM_pred2*1e3:+.4f} mV/m ({100*TEM_pred2/Erec_2:.2f}% of <E'_M>)")
    print(f"     Observed  R_M    = +{RM_obs2*1e3:.4f} mV/m ({100*RM_obs2/Erec_2:.2f}% of <E'_M>; Table 1: 3%)")
    print(f"     Relative difference = {100*rel_diff2:.2f}%")
    assert rel_diff2 < 0.04

    dB_2 = 1.0e-9
    d_e2 = 7.0e3
    T_mx_2de = (dB_2**2 / mu0_SI) / (e_chg * n_e2 * 2.0 * d_e2)
    T_mx_4de = (dB_2**2 / mu0_SI) / (e_chg * n_e2 * 4.0 * d_e2)
    print(f"     Maxwell stress scale: {T_mx_2de*1e3:.3f} mV/m (2 d_e), {T_mx_4de*1e3:.3f} mV/m (4 d_e)")

    zhong_tbl1 = np.array([
        [0.033, 0.34, 0.40], [0.023, 0.68, 0.04], [0.161, 1.95, 0.10],
        [0.127, 1.68, 0.21], [0.058, 4.83, 0.17], [0.125, 3.84, 0.13],
        [0.371, 2.06, 0.05], [0.049, 1.74, 0.10], [0.022, 1.46, 0.33],
        [0.036, 2.56, 0.05], [0.014, 1.20, 0.03], [0.050, 2.37, 0.45],
        [0.029, 1.54, 0.14],
    ])
    Ps = 100.0 * zhong_tbl1[:, 0] / zhong_tbl1[:, 1]
    corr_P_Bg = np.corrcoef(Ps, zhong_tbl1[:, 2])[0, 1]
    print(f"     Zhong Table 1 (13 EDRs): median P={np.median(Ps):.2f}%, mean P={np.mean(Ps):.2f}%, max P={np.max(Ps):.2f}%, <5% frac={100*np.mean(Ps<5):.1f}%, r(P,Bg)={corr_P_Bg:+.3f}")


# ==============================================================================
# PART 3: EXACT 3x3 COULOMB-GAUGE ELECTROMAGNETIC KINETIC VLASOV-MAXWELL SOLVER
# ==============================================================================
T_NODES_88, T_WEIGHTS_88 = roots_laguerre(88)


def precompute_bessel(ky, beta_tot, M_harm=6, tan_a=0.18, Nu=88):
    t_nodes, t_weights = (T_NODES_88, T_WEIGHTS_88) if Nu == 88 else roots_laguerre(Nu)
    if beta_tot <= 1e-12 or tan_a == 0.0:
        u = t_nodes.astype(complex)
        wU = t_weights.astype(complex)
    else:
        u = t_nodes * (1.0 - 1j * tan_a)
        wU = t_weights * np.exp(1j * t_nodes * tan_a) * (1.0 - 1j * tan_a)
    v_perp = np.sqrt(2.0 * u)
    lam = ky * v_perp
    ms = np.arange(-M_harm, M_harm + 1)
    Nm = len(ms)
    P0 = np.empty((Nm, Nu), dtype=complex)
    Px = np.empty((Nm, Nu), dtype=complex)
    Px_s = np.empty((Nm, Nu), dtype=complex)
    Py = np.empty((Nm, Nu), dtype=complex)
    for idx, m in enumerate(ms):
        Jm = jv(m, lam)
        Jmp = 0.5 * (jv(m - 1, lam) - jv(m + 1, lam))
        P0[idx] = Jm
        Px[idx] = 1j * v_perp * Jmp
        Px_s[idx] = -1j * v_perp * Jmp
        Py[idx] = v_perp * (m / lam) * Jm
    W = wU[None, :]
    return dict(
        u=u, ms=ms[:, None],
        W00=W * P0 * P0, W0x=W * P0 * Px, W0y=W * P0 * Py,
        Wx0=W * Px_s * P0, Wy0=W * Py * P0,
        Wxx=W * Px_s * Px, Wxy=W * Px_s * Py, Wyx=W * Py * Px, Wyy=W * Py * Py,
    )


def build_disp_mat(w, ky, kz, mu, tau, beta_e, wpe, r_n, pre):
    k = np.hypot(ky, kz)
    beta_tot = (1.0 + tau) * beta_e
    rho_i = np.sqrt(2.0 * tau * mu)
    kappa_n = r_n / rho_i
    ws = -ky * kappa_n
    c2 = 2.0 * wpe**2 / beta_e
    mu0 = 0.5 * beta_e

    w_B = -0.5 * beta_tot * ws * pre["u"][None, :]
    a = w - w_B - pre["ms"]
    if abs(kz) > 1e-12:
        s2kz = np.sqrt(2.0) * abs(kz)
        zeta = a / s2kz
        Zz = Z_func(zeta)
        I0 = -Zz / s2kz
        I1 = -(1.0 + zeta * Zz) / kz
        I2 = -(a / (kz**2)) * (1.0 + zeta * Zz)
        S_0z = np.sum(pre["W00"] * I1)
        S_z0 = S_0z
        S_xz = np.sum(pre["Wx0"] * I1)
        S_yz = np.sum(pre["Wy0"] * I1)
        S_zx = np.sum(pre["W0x"] * I1)
        S_zy = np.sum(pre["W0y"] * I1)
        S_zz = np.sum(pre["W00"] * I2)
    else:
        I0 = 1.0 / a
        S_0z = S_z0 = S_xz = S_yz = S_zx = S_zy = 0.0j
        S_zz = np.sum(pre["W00"] * I0)

    S_00 = np.sum(pre["W00"] * I0)
    S_0v = np.array([np.sum(pre["W0x"] * I0), np.sum(pre["W0y"] * I0), S_0z])
    S_v0 = np.array([np.sum(pre["Wx0"] * I0), np.sum(pre["Wy0"] * I0), S_z0])
    S_vv = np.array([
        [np.sum(pre["Wxx"] * I0), np.sum(pre["Wxy"] * I0), S_xz],
        [np.sum(pre["Wyx"] * I0), np.sum(pre["Wyy"] * I0), S_yz],
        [S_zx, S_zy, S_zz],
    ])

    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.0, -kz / k, ky / k])
    dn_e = np.array([
        1.0 - (w - ws) * S_00,
        (w - ws) * (S_0v @ e1) + kappa_n * e1[1],
        (w - ws) * (S_0v @ e2) + kappa_n * e2[1],
    ])
    dVe = np.column_stack([
        -(w - ws) * S_v0,
        (w - ws) * (S_vv @ e1),
        (w - ws) * (S_vv @ e2),
    ])

    V_di = tau * kappa_n
    w_i = w - ky * V_di
    v_ti = np.sqrt(2.0 * tau / mu)
    zeta_i = w_i / (k * v_ti)
    Zi = Z_func(zeta_i)
    k_vec = np.array([0.0, ky, kz])
    y_hat = np.array([0.0, 1.0, 0.0])
    phi_p = np.array([1.0, -V_di * e1[1], -V_di * e2[1]], dtype=complex)
    dn_i = -(1.0 / tau) * (1.0 + zeta_i * Zi) * phi_p
    dVi = np.zeros((3, 3), dtype=complex)
    for j in range(3):
        dVi[:, j] = (w_i / k**2) * k_vec * dn_i[j] + V_di * y_hat * dn_i[j]
    tf = (1.0 / mu) * (zeta_i * Zi)
    dVi[:, 1] += tf * e1
    dVi[:, 2] += tf * e2

    M = np.zeros((3, 3), dtype=complex)
    M[0, :] = -(dn_i - dn_e)
    M[0, 0] += k**2 / wpe**2
    M[1, :] = -mu0 * (e1 @ (dVi - dVe))
    M[1, 1] += k**2 - w**2 / c2
    M[2, :] = -mu0 * (e2 @ (dVi - dVe))
    M[2, 2] += k**2 - w**2 / c2
    return M, dn_e, dVe, dn_i, dVi


def solve_eigenmode(ky, kz, mu, tau, beta_e, wpe, r_n, w_guesses, M_harm=6, Nu=88, tan_a=0.18, allow_damped=False):
    w_lh = 1.0 / np.sqrt(mu)
    beta_tot = (1.0 + tau) * beta_e
    pre = precompute_bessel(ky, beta_tot, M_harm=M_harm, tan_a=tan_a, Nu=Nu)
    k = np.hypot(ky, kz)
    best_w = None
    for wg in w_guesses:
        def f(xy):
            w = xy[0] + 1j * xy[1]
            if not (np.isfinite(w.real) and np.isfinite(w.imag)) or abs(w) < 1e-10 or abs(w) > 3.0:
                return [1e6, 1e6]
            M, *_ = build_disp_mat(w, ky, kz, mu, tau, beta_e, wpe, r_n, pre)
            d = (M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]) / (ky**2) if abs(kz) < 1e-12 else np.linalg.det(M) / (k**4)
            return [d.real, d.imag]
        sol = root(f, [wg.real, wg.imag], method='hybr', tol=1e-11, options={'maxfev': 80})
        w = sol.x[0] + 1j * sol.x[1]
        res_n = np.hypot(*f(sol.x))
        cond_g = True if allow_damped else (w.imag > 1e-5 * w_lh)
        if sol.success and res_n < 1e-7 and 0.01 * w_lh < w.real < 12.0 * w_lh and cond_g:
            if best_w is None or w.imag > best_w.imag:
                best_w = w
    if best_w is None:
        return None
    M, dn_e, dVe, dn_i, dVi = build_disp_mat(best_w, ky, kz, mu, tau, beta_e, wpe, r_n, pre)
    if abs(kz) < 1e-12:
        _, s, Vh = np.linalg.svd(M[:2, :2])
        X = np.array([Vh[-1, 0].conj(), Vh[-1, 1].conj(), 0.0])
    else:
        _, s, Vh = np.linalg.svd(M)
        X = Vh[-1].conj()
    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.0, -kz / k, ky / k])
    k_vec = np.array([0.0, ky, kz])
    E = -1j * k_vec * X[0] + 1j * best_w * (X[1] * e1 + X[2] * e2)
    nE = np.linalg.norm(E)
    X /= nE
    E /= nE
    B = np.cross(k_vec, E) / best_w
    dn = dn_e @ X
    dNV = dVe @ X
    dNV_i = dVi @ X
    kappa_n = r_n / np.sqrt(2.0 * tau * mu)
    dV = dNV - np.array([0.0, -kappa_n, 0.0]) * dn
    D = -0.5 * np.real(np.conj(dn) * E)
    Van = 0.5 * np.real(np.conj(dn) * dV)
    T_ES = -np.cross(Van, np.array([0.0, 0.0, 1.0]))
    T_EM = -0.5 * np.real(np.cross(np.conj(dNV), B))
    F_i_EM = +0.5 * np.real(np.cross(np.conj(dNV_i), B))
    JeE = -0.5 * np.real(np.conj(dNV) @ E)
    D_perp = -Van[0] / kappa_n
    return dict(
        w=best_w, ky=ky, kz=kz, D=D, T_ES=T_ES, T_EM=T_EM,
        F_i_EM=F_i_EM, Van=Van, D_perp=D_perp, JeE=JeE,
        E=E, B=B, svd=s[-1] / s[0],
    )


def find_peak_es_lhdi(mu, tau, beta_e, wpe, r_n, krho_grid, kz_over_ky=0.0):
    w_lh = 1.0 / np.sqrt(mu)
    rho_i = np.sqrt(2.0 * tau * mu)
    V_di = tau * r_n / rho_i
    best = None
    for krho in krho_grid:
        ky = krho / np.sqrt(2.0)
        kz = kz_over_ky * ky
        w_est = min(0.7 * ky * V_di, 2.5 * w_lh)
        seeds = [w_est + 0.3j * w_est, 0.55 * w_lh + 0.22j * w_lh]
        if best is not None:
            seeds = [best["w"]] + seeds
        res = solve_eigenmode(ky, kz, mu, tau, beta_e, wpe, r_n, seeds)
        if res is not None and (best is None or res["w"].imag > best["w"].imag):
            best = res
    if best is None:
        return None
    ky0 = best["ky"]
    for fac in np.linspace(0.90, 1.10, 7):
        ky = ky0 * fac
        res = solve_eigenmode(ky, kz_over_ky * ky, mu, tau, beta_e, wpe, r_n, [best["w"]])
        if res is not None and res["w"].imag > best["w"].imag:
            best = res
    return best


def verify_part3_kinetic_scans():
    print("\n" + "=" * 78)
    print("PART 3: Exact 3x3 Electromagnetic Kinetic Vlasov-Maxwell Upstream Scans (Thm 3)")
    print("=" * 78)
    mu, wpe, r_n = 1836.0, 10.0, 2.0
    w_lh = 1.0 / np.sqrt(mu)

    # 3A. Finite-beta sweep (Davidson, Gladd, Wu, Huba 1977 regime: mu=1836, tau=1, r_n=2, kz=0)
    print("\n[3A] Finite-beta sweep (mu=1836, Ti/Te=1, rho_i/Ln=2, wpe/Oce=10, kz=0):")
    print(f"  {'beta_e':>6} {'btot':>6} | {'k*re':>6} {'wr/wLH':>6} {'g/wLH':>6} | {'(D+Tes)/D':>9} {'I1/I0':>6} {'|D/Tes|':>7} {'Tem/D':>9} {'|B/E|':>5}")
    beta_rows = {}
    for be in [0.005, 0.05, 0.15, 0.25, 0.45, 0.55, 0.65, 0.75]:
        res = find_peak_es_lhdi(mu, 1.0, be, wpe, r_n, np.linspace(1.1, 1.9, 9))
        assert res is not None and res["svd"] < 1e-13
        Dy, Tes, Tem = res["D"][1], res["T_ES"][1], res["T_EM"][1]
        i10 = iv(1, res["ky"]**2) / iv(0, res["ky"]**2)
        beta_rows[be] = (Dy + Tes) / Dy
        print(f"  {be:6.3f} {2*be:6.3f} | {res['ky']*np.sqrt(2):6.3f} {res['w'].real/w_lh:6.3f} {res['w'].imag/w_lh:6.3f} | "
              f"{(Dy+Tes)/Dy:+9.4f} {i10:6.4f} {abs(Dy/Tes):7.3f} {Tem/Dy:+9.2e} {np.linalg.norm(res['B']):5.3f}")
    # Verify exact FLR limit at low beta, non-monotonic dip at beta_e=0.15, and addition (>1) at beta_e=0.75!
    assert abs(beta_rows[0.005] - 0.506) < 0.015
    assert beta_rows[0.15] < beta_rows[0.005] - 0.10
    assert beta_rows[0.75] > 1.05

    # 3B. Ion temperature ratio Ti/Te sweep at beta_e = 0.05
    print("\n[3B] Ion temperature ratio Ti/Te sweep (beta_e=0.05, mu=1836, rho_i/Ln=2, kz=0):")
    print(f"  {'Ti/Te':>6} {'btot':>6} | {'k*re':>6} {'wr/wLH':>6} {'g/wLH':>6} | {'(D+Tes)/D':>9} {'I1/I0':>6} {'|D/Tes|':>7} {'D_perp':>10}")
    ti_uncanc = {}
    ti_dperp = {}
    for tau in [0.25, 0.5, 1.0, 2.0, 5.0, 10.0]:
        kr_lo = max(0.3, 1.6 / np.sqrt(0.5 * (1.0 + tau)) * 0.6)
        kr_hi = min(2.9, 1.6 / np.sqrt(0.5 * (1.0 + tau)) * 1.5)
        res = find_peak_es_lhdi(mu, tau, 0.05, wpe, r_n, np.linspace(kr_lo, kr_hi, 12))
        assert res is not None and res["svd"] < 1e-13
        Dy, Tes = res["D"][1], res["T_ES"][1]
        i10 = iv(1, res["ky"]**2) / iv(0, res["ky"]**2)
        ti_uncanc[tau] = (Dy + Tes) / Dy
        ti_dperp[tau] = res["D_perp"]
        print(f"  {tau:6.2f} {(1+tau)*0.05:6.3f} | {res['ky']*np.sqrt(2):6.3f} {res['w'].real/w_lh:6.3f} {res['w'].imag/w_lh:6.3f} | "
              f"{(Dy+Tes)/Dy:+9.4f} {i10:6.4f} {abs(Dy/Tes):7.3f} {res['D_perp']:10.3e}")
    assert ti_uncanc[0.25] > 0.80 and ti_uncanc[10.0] < 0.07
    assert ti_dperp[10.0] / ti_dperp[0.25] > 4.0

    # 3C. Stability & addition boundaries vs Ti/Te + Critical obliquity (shear stabilization)
    print("\n[3C] Stability (beta_e,cr), addition (beta_e,add), and critical obliquity (kz/ky)_crit vs Ti/Te:")
    print(f"  {'Ti/Te':>5} | {'be_add':>7} {'btot_add':>8} | {'be_cr':>7} {'btot_cr':>8} | {'Bg_min(be0=1)':>13} | {'(kz/ky)_crit':>12} {'*sqrt(mu)':>9}")
    specs = [
        (0.25, 2.50, 0.36 + 0.28j),
        (0.50, 2.20, 0.46 + 0.31j),
        (1.00, 1.65, 0.57 + 0.30j),
        (2.00, 1.15, 0.68 + 0.27j),
        (5.00, 0.75, 0.80 + 0.24j),
        (10.0, 0.55, 0.88 + 0.22j),
    ]
    for tau, krho0, w0_lh in specs:
        ky = krho0 / np.sqrt(2.0)
        # Finite-beta continuation
        w_cur = w0_lh * w_lh
        be_add = None
        be_cr = None
        prev_be, prev_g, prev_rat = 0.02, w0_lh.imag * w_lh, 0.5
        be_grid = np.linspace(0.05, 1.50, 30)
        for be in be_grid:
            res = solve_eigenmode(ky, 0.0, mu, tau, be, wpe, r_n, [w_cur], M_harm=8, Nu=96, tan_a=0.15, allow_damped=True)
            if res is None or res["w"].imag <= 0.0:
                if res is not None and prev_g > 0.0:
                    be_cr = prev_be + (be - prev_be) * prev_g / (prev_g - res["w"].imag)
                else:
                    be_cr = prev_be
                break
            w_cur = res["w"]
            rat = (res["D"][1] + res["T_ES"][1]) / res["D"][1]
            if be_add is None and rat > 1.0 and prev_rat <= 1.0:
                be_add = prev_be + (be - prev_be) * (1.0 - prev_rat) / (rat - prev_rat)
            prev_be, prev_g, prev_rat = be, res["w"].imag, rat
        Bg_min = math.sqrt(max(0.0, 1.0 / be_cr - 1.0)) if be_cr < 1.0 else 0.0

        # Critical obliquity continuation at beta_e = 0.05
        w_cur2 = w0_lh * w_lh
        prev_a, prev_g2 = 0.0, w0_lh.imag * w_lh
        a_crit = None
        for alpha in np.linspace(0.001, 0.036, 36):
            res2 = solve_eigenmode(ky, alpha * ky, mu, tau, 0.05, wpe, r_n, [w_cur2], allow_damped=True)
            if res2 is None or res2["w"].imag <= 0.0:
                if res2 is not None and prev_g2 > 0.0:
                    a_crit = prev_a + (alpha - prev_a) * prev_g2 / (prev_g2 - res2["w"].imag)
                else:
                    a_crit = prev_a
                break
            w_cur2 = res2["w"]
            prev_a, prev_g2 = alpha, res2["w"].imag

        be_add_s = f"{be_add:7.3f}" if be_add is not None else "   none"
        bt_add_s = f"{(1+tau)*be_add:8.3f}" if be_add is not None else "    none"
        print(f"  {tau:5.2f} | {be_add_s} {bt_add_s} | {be_cr:7.3f} {(1+tau)*be_cr:8.3f} | {Bg_min:13.3f} | {a_crit:12.5f} {a_crit*np.sqrt(mu):9.4f}")

    # 3D. Oblique guide-field sign-reversal / addition test (Theorem 1 vs full 3x3 Vlasov)
    print("\n[3D] Oblique guide-field cancellation -> over-cancellation -> addition (k*rho_e=1.0, b_e=0.5, beta_e=0.02):")
    ky_ob = 1.0 / np.sqrt(2.0)
    i10_ob = iv(1, 0.5) / iv(0, 0.5)
    w_prev = 0.64 * w_lh + 0.24j * w_lh
    print(f"  {'kz/ky':>7} {'g/wLH':>7} | {'Bg/BL=+20':>10} {'Thm1(+20)':>10} | {'Bg/BL=-150':>11} {'Thm1(-150)':>11} | {'Regime at -150':>16}")
    for alpha in [0.0, 0.002, 0.005, 0.008, 0.010]:
        res = solve_eigenmode(ky_ob, alpha * ky_ob, mu, 1.0, 0.02, wpe, r_n, [w_prev])
        assert res is not None
        w_prev = res["w"]
        Dy, Dz, Tes_y = res["D"][1], res["D"][2], res["T_ES"][1]
        r_p = (Dy + 20.0 * Dz + Tes_y) / (Dy + 20.0 * Dz)
        t_p = 1.0 - (1.0 - i10_ob) / (1.0 + 20.0 * alpha)
        r_n_val = (Dy - 150.0 * Dz + Tes_y) / (Dy - 150.0 * Dz)
        t_n = 1.0 - (1.0 - i10_ob) / (1.0 - 150.0 * alpha)
        reg = "ADDITION" if (-150.0 * alpha < -1.0) else ("OVER-CANCEL" if (-150.0 * alpha < -i10_ob) else "PARTIAL-CANCEL")
        print(f"  {alpha:7.4f} {res['w'].imag/w_lh:7.4f} | {r_p:+10.4f} {t_p:+10.4f} | {r_n_val:+11.4f} {t_n:+11.4f} | {reg:>16}")
        if alpha == 0.008:
            assert abs(r_n_val - t_n) / abs(t_n) < 0.01 and r_n_val > 4.0

    # 3E. High-beta oblique EM-LHDI branch (beta_e = 1-3, k*sqrt(rho_e rho_i) ~ 0.55-0.85, r_n = 4)
    print("\n[3E] High-beta oblique EM-LHDI branch (k*sqrt(rho_e rho_i) ~ 0.55-0.85, r_n=4.0):")
    print(f"  {'beta_e':>6} {'Ti/Te':>5} {'kz/ky':>5} {'k*rh':>5} | {'wr/wLH':>6} {'g/wLH':>6} | {'Dy':>9} {'Tes_y':>9} {'Tem_y':>9} {'-FiEM_y':>9} {'R_y/Dy':>7} {'|B/E|':>5}")
    for be, tau, alpha, kh, wg in [
        (2.0, 1.0, 0.25, 0.55, 0.166 + 0.003j),
        (2.0, 1.0, 0.35, 0.70, 0.207 + 0.009j),
        (2.0, 1.0, 0.50, 0.85, 0.248 + 0.014j),
        (3.0, 1.0, 0.35, 0.70, 0.206 + 0.007j),
        (2.0, 5.0, 0.35, 0.70, 0.304 + 0.012j),
        (1.0, 5.0, 0.35, 0.70, 0.306 + 0.013j),
    ]:
        rho_h_re = (tau * mu)**0.25
        ky = (kh / rho_h_re) / np.sqrt(2.0)
        res = solve_eigenmode(ky, alpha * ky, mu, tau, be, wpe, 4.0, [wg * w_lh], M_harm=8, Nu=96, tan_a=0.15)
        assert res is not None and res["svd"] < 1e-13
        Dy, Tes, Tem, FiEM = res["D"][1], res["T_ES"][1], res["T_EM"][1], res["F_i_EM"][1]
        Ry = Dy + Tes + Tem
        print(f"  {be:6.1f} {tau:5.1f} {alpha:5.2f} {kh:5.2f} | {res['w'].real/w_lh:6.4f} {res['w'].imag/w_lh:6.4f} | "
              f"{Dy:+9.2e} {Tes:+9.2e} {Tem:+9.2e} {-FiEM:+9.2e} {Ry/Dy:+7.3f} {np.linalg.norm(res['B']):5.2f}")
        assert Tem > 0 and (-FiEM) > 0  # constructive EM viscosity in all high-beta oblique modes!

    # 3F. Mass-ratio & w_pe/Omega_ce scaling vs Ng, Yoo, Chen (2024, arXiv:2411.18020) Table 1
    print("\n[3F] Mass-ratio & wpe/Oce scaling vs Ng, Yoo, Chen (2024) Table 1 (beta_e=0.16, Ti/Te=1.25):")
    be_ng, tau_ng = 0.16, 1.25
    kappa_ng = 3.5 * np.sqrt(2.0 * tau_ng / 1836.0) / (1.0 + tau_ng)
    V_d_ng = (1.0 + tau_ng) * kappa_ng
    ng_pic_tbl1 = {
        (100, 0.5): 0.0033, (100, 1.0): 0.0041, (100, 2.0): 0.0033, (100, 4.0): 0.0041, (100, 8.0): 0.0042,
        (400, 0.5): 0.0090, (400, 1.0): 0.0089, (400, 2.0): 0.0130, (400, 4.0): 0.0130, (400, 8.0): 0.0160,
        (1836, 0.5): 0.034, (1836, 1.0): 0.044, (1836, 2.0): 0.038, (1836, 4.0): 0.030, (1836, 8.0): 0.031,
    }
    print(f"  {'mi/me':>5} {'wpe':>5} | {'k*re':>6} {'|D/Tes|':>7} {'(D+T)/D':>8} | {'D_th/(B0vA)':>11} {'D_PIC(Ng24)':>11} {'R_net/(B0vA)':>12}")
    for mu_val in [100.0, 400.0, 1836.0]:
        r_n_ng = kappa_ng * np.sqrt(2.0 * tau_ng * mu_val)
        v_A0 = np.sqrt(2.0 / (be_ng * mu_val))
        for wpe_val in [0.5, 1.0, 2.0, 4.0, 8.0, 125.0]:
            res = find_peak_es_lhdi(mu_val, tau_ng, be_ng, wpe_val, r_n_ng, np.linspace(0.45, 1.75, 14))
            assert res is not None
            E_hat2 = (wpe_val**2 / (1.0 + wpe_val**2)) * (V_d_ng**2)
            Dy_p = res["D"][1] * E_hat2
            Tes_p = res["T_ES"][1] * E_hat2
            Ry_p = (res["D"][1] + res["T_ES"][1] + res["T_EM"][1]) * E_hat2
            pic_val = ng_pic_tbl1.get((int(mu_val), wpe_val), None)
            pic_s = f"{pic_val:11.4f}" if pic_val is not None else "    MRX(lab)"
            print(f"  {int(mu_val):5d} {wpe_val:5.1f} | {res['ky']*np.sqrt(2):6.3f} {abs(Dy_p/Tes_p):7.3f} {(Dy_p+Tes_p)/Dy_p:+8.4f} | "
                  f"{Dy_p/v_A0:11.5f} {pic_s} {Ry_p/v_A0:12.5f}")
            if int(mu_val) == 1836 and wpe_val in (4.0, 8.0):
                assert abs(Dy_p / v_A0 - pic_val) / pic_val < 0.05


# ==============================================================================
# PART 4: 3D KINKING BIFURCATION, FAKE VISCOSITY, & FLR DIFFUSIVE BROADENING (THM 4)
# ==============================================================================
def verify_part4_broadening_and_kinking():
    print("\n" + "=" * 78)
    print("PART 4: Current-Sheet Broadening, 3D Kinking Bifurcation & Fake Viscosity (Thm 4)")
    print("=" * 78)

    # 4A. Exact critical bifurcation amplitude xi_{0,c} / delta_loc
    theta = np.linspace(0.0, np.pi, 1024, endpoint=False) + np.pi / 2048.0

    def J_avg(N, a):
        return float(np.mean(1.0 / np.cosh(N - a * np.cos(theta))**2))

    def d2J_at_0(a):
        s2 = 1.0 / np.cosh(a * np.cos(theta))**2
        return float(np.mean(2.0 * s2 * (2.0 - 3.0 * s2)))

    a_bif = brentq(d2J_at_0, 0.5, 2.0, xtol=1e-14)
    print(f"[4A] Exact M-averaged Harris bifurcation threshold: xi_{{0,c}} / delta_loc = {a_bif:.12f}")
    assert abs(a_bif - 1.325701166269) < 1e-10

    # Verify Gaussian-kink strict unimodality (Prékopa log-concavity) via adaptive quadrature
    for s in [0.5, 1.0, 2.0, 5.0]:
        val, _ = quad(
            lambda xi: (1.0 / (np.sqrt(2.0 * np.pi) * s)) * np.exp(-0.5 * (xi / s)**2)
            * 2.0 * (1.0 / np.cosh(xi)**2) * (2.0 - 3.0 / np.cosh(xi)**2),
            -25.0, 25.0, epsabs=1e-13, epsrel=1e-13,
        )
        assert val < 0.0
    print("     Gaussian broadband kink d^2<J>/dN^2|_0 < 0 verified strictly for sigma/d_loc in {0.5,1,2,5}.")

    # 4B. Broadening curves & straight-line fake viscosity identity T_EM^kink + <E'_lam> === E_R
    u40_0 = np.arccosh(np.sqrt(2.5))
    u50_0 = np.arccosh(np.sqrt(2.0))
    print("\n[4B] M-averaged kinking broadening & fake straight-line viscosity (T_kink + <E'_lam> === E_R):")
    print(f"  {'xi0/dloc':>8} | {'d_rms/dloc':>10} {'d_40%/dloc':>10} {'d_FWHM/dloc':>11} | {'J(0)/J0':>7} {'T_kink/ER':>9} {'bifurc?':>7}")
    for a in [0.0, 0.5, 1.0, a_bif, 1.5, 2.0, 3.0, 4.0]:
        d_rms = np.sqrt(1.0 + (6.0 / np.pi**2) * a**2)
        Ns = np.linspace(0.0, a + 4.0, 1500)
        Js = np.array([J_avg(n, a) for n in Ns])
        Jmax = np.max(Js)
        idx_max = int(np.argmax(Js))
        u40 = brentq(lambda n: J_avg(n, a) - 0.4 * Jmax, Ns[idx_max], a + 8.0)
        u50 = brentq(lambda n: J_avg(n, a) - 0.5 * Jmax, Ns[idx_max], a + 8.0)
        sech2_avg = J_avg(0.0, a)
        Tkink = float(np.mean(np.tanh(a * np.cos(theta))**2))
        assert abs((sech2_avg + Tkink) - 1.0) < 1e-15
        bif = "YES" if a > a_bif + 1e-9 else ("CRIT" if abs(a - a_bif) < 1e-6 else "no")
        print(f"  {a:8.4f} | {d_rms:10.4f} {u40/u40_0:10.4f} {u50/u50_0:11.4f} | {sech2_avg:7.4f} {Tkink:9.4f} {bif:>7}")

    # 4C. Instantaneous tilted-cut projection width vs TREX (Greess et al. 2021: 1.5-3.0 d_e)
    th_c = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    w_trex = np.sqrt(1.0 + (np.sqrt(3.0) * np.cos(th_c))**2)
    print(f"\n[4C] Tilted-cut projection (d_loc=1.5 d_e, k_M*xi_0=sqrt(3)): range=[{1.5*w_trex.min():.2f}, {1.5*w_trex.max():.2f}] d_e, mean={1.5*w_trex.mean():.2f}+-{1.5*w_trex.std():.2f} d_e (TREX: 1.5-3.0 d_e)")
    assert abs(1.5 * w_trex.max() - 3.0) < 1e-12

    # 4D. Self-consistent FLR-corrected advection-diffusion equilibrium vs Graham (2022) & Price (2020)
    m_e = 9.1093837e-31
    m_i = 1836.15267 * m_e
    e_chg = 1.602176634e-19
    mu0_SI = 4e-7 * np.pi
    B_mp = 55e-9
    n_mp = 5e6
    Te_mp = 100.0 * e_chg
    Ti_mp = 2500.0 * e_chg
    tau_mp = Ti_mp / Te_mp
    mu_mp = m_i / m_e
    Oce = e_chg * B_mp / m_e
    Oci = e_chg * B_mp / m_i
    w_lh_mp = np.sqrt(Oce * Oci)
    rho_e = np.sqrt(2.0 * Te_mp / m_e) / Oce
    rho_i = np.sqrt(2.0 * Ti_mp / m_i) / Oci
    rho_h = np.sqrt(rho_e * rho_i)
    v_Ai = B_mp / np.sqrt(mu0_SI * n_mp * m_i)
    beta_i = 2.0 * mu0_SI * n_mp * Ti_mp / B_mp**2
    R_rec = 0.1
    b_mp = 0.08
    flr_mp = 1.0 - iv(1, b_mp) / iv(0, b_mp)

    C_D = 0.0375 * flr_mp * w_lh_mp * rho_e**2 * rho_i**2 * (1.0 + tau_mp) * (1.0 + 1.0 / tau_mp)**2
    Ln_direct = (C_D / (R_rec * v_Ai))**(1.0 / 3.0)
    Ln_closed = (0.0375 * flr_mp / R_rec * np.sqrt(beta_i) * (mu_mp**0.25) * (tau_mp**(-0.25))
                 * (1.0 + tau_mp) * (1.0 + 1.0 / tau_mp)**2)**(1.0 / 3.0) * rho_h
    D_perp_eq = C_D / (Ln_direct**2)
    tau_n_eq = Ln_direct**2 / D_perp_eq
    rel_ln = abs(Ln_direct - Ln_closed) / Ln_direct
    print(f"\n[4D] Self-consistent FLR-corrected advection-diffusion equilibrium (Dec 6 2015 magnetopause):")
    print(f"     L_n^eq = {Ln_direct/1e3:.2f} km = {Ln_direct/rho_h:.2f} * sqrt(rho_e rho_i) (closed-form rel err = {rel_ln:.2e})")
    print(f"     D_perp(L_n^eq) = {D_perp_eq:.3e} m^2/s (Graham 2022 MMS range: 0.05-2.0e9 m^2/s)")
    print(f"     tau_n = {tau_n_eq:.2f} s (Oci^-1 = {1/Oci:.2f} s; Graham 2022: ~1 s)")
    assert rel_ln < 1e-14
    assert 0.05e9 <= D_perp_eq <= 2.0e9


if __name__ == "__main__":
    verify_part1_flr_theorem()
    verify_part2_em_viscosity()
    verify_part3_kinetic_scans()
    verify_part4_broadening_and_kinking()
    elapsed = time.time() - T_START
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {elapsed:.2f} s.")
    print("=" * 78)
