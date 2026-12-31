#!/usr/bin/env python3
"""
Verification script for PC-004847 (Revision Round 2 of issue #11789):
"Origin of magnetic dissipation and current-sheet broadening in non-laminar
 electron diffusion regions"

Dependencies: Python 3 stdlib, numpy, scipy only (no network access).
Reproduces every analytical identity, convergence test, numerical table,
regime boundary, empirical benchmark, and parametric illustration in SOLUTION.md.
Exits 0 iff all mathematical identities, convergence checks, and assertions pass.
"""
import math
import time
import warnings
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import wofz, jv, iv, roots_laguerre
from scipy.optimize import root, brentq, minimize_scalar
from scipy.integrate import quad

warnings.filterwarnings("ignore", category=RuntimeWarning)

T_START = time.time()


def Z_func(z):
    """Exact plasma dispersion function Z(z) = i*sqrt(pi)*w(z)."""
    return 1j * np.sqrt(np.pi) * wofz(z)


# ==============================================================================
# PART 1: EXACT NONLINEAR MOMENTUM IDENTITY & KINETIC VLASOV FLR THEOREM (THM 1)
# ==============================================================================
def verify_part1_flr_theorem():
    print("=" * 78)
    print("PART 1: Exact Nonlinear Identity & Kinetic Vlasov FLR-Oblique Theorem (Thm 1)")
    print("=" * 78)

    # 1A. All-orders nonlinear algebraic identity:
    #   D + T_ES + T_EM === -<dn_e dE'>/<n_e> - <dV_e x dB>
    rng = np.random.default_rng(4847)
    N = 2048
    n_e = np.clip(1.0 + 0.45 * rng.standard_normal(N), 0.2, None)
    V_e = rng.standard_normal((N, 3))
    B = np.array([0.4, 0.7, 0.2]) + 0.6 * rng.standard_normal((N, 3))
    E_prime = 0.25 * rng.standard_normal((N, 3))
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
    # Verifies exact total-stress y-momentum closure:
    #   -i*w*d(n_e V_ey)/n_0 + i*k_y*dPi_eyy/(n_0 T_e) + dE_y - B_0*dV_ex = 0
    # and guiding-center Bessel law (D_y + T_ES,y)/D_y = I_1(b_e)/I_0(b_e).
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
    print(f"  {'k*rho_e':>7} {'b_e':>6} | {'mom_res':>9} {'close_err':>9} | {'(D+T)/D':>8} {'I1/I0':>8} | {'|D/T|':>7} {'I0/(I0-I1)':>10} | {'Piyy_frac':>9}")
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
        dnVy = mom(vy)      # delta(n_e V_ey) / n_0
        dPiyy = mom(vy**2)  # total stress moment delta Pi_eyy / (n_0 T_e)
        dEy = -1j * ky

        mom_res = abs(-1j * w_test * dnVy + 1j * ky * dPiyy + dEy - dVx)
        Dy = -0.5 * np.real(np.conj(dn_v) * dEy)
        Ty = +0.5 * np.real(np.conj(dn_v) * dVx)
        Piyy_t = +0.5 * np.real(np.conj(dn_v) * (1j * ky * dPiyy))
        Ine_t = +0.5 * np.real(np.conj(dn_v) * (-1j * w_test * dnVy))
        close_err = abs((Dy + Ty) - (Piyy_t + Ine_t))
        i10 = iv(1, b_e) / iv(0, b_e)
        rat_exact = 1.0 / (1.0 - i10)
        print(f"  {krho:7.2f} {b_e:6.3f} | {mom_res:9.2e} {close_err:9.2e} | {(Dy+Ty)/Dy:8.5f} {i10:8.5f} | {abs(Dy/Ty):7.4f} {rat_exact:10.4f} | {Piyy_t/(Dy+Ty):9.4f}")
        assert mom_res < 1e-13
        assert close_err < 1e-14
        assert abs((Dy + Ty) / Dy - i10) < 3e-3

    # 1C. Guiding-center FLR predictions for BOTH gyroradius conventions:
    #   thermal: rho_{e,th} = sqrt(2 T_e/m_e)/Oce  => b_e = 0.5*(k*rho_e)^2
    #   single:  rho_{e,1}  = sqrt(T_e/m_e)/Oce    => b_e = (k*rho_e)^2
    print("\n[1C] Closed-form FLR predictions (Eq. 12) for both gyroradius conventions:")
    bench_1c = [
        ("Cozzani 2021 EM kinking (k*rho_e=0.3, thermal b_e=0.045)", 0.5 * 0.3**2),
        ("Cozzani 2021 EM kinking (k*rho_e=0.3, single  b_e=0.090)", 0.3**2),
        ("Graham 2022 magnetopause (k*rho_e=0.4, thermal b_e=0.080)", 0.5 * 0.4**2),
        ("Graham 2022 magnetopause (k*rho_e=0.4, single  b_e=0.160)", 0.4**2),
        ("Ng et al. 2024 PIC       (k*rho_e=1.0, thermal b_e=0.500)", 0.5 * 1.0**2),
        ("Ng et al. 2024 PIC       (k*rho_e=1.0, single  b_e=1.000)", 1.0**2),
    ]
    for lbl, b in bench_1c:
        f = iv(1, b) / iv(0, b)
        print(f"  {lbl}: (D+T_ES)/D = {f:.4f}, |D/T_ES| = {1/(1-f):.4f}, FLR diff factor (1-I1/I0) = {1-f:.4f}")
    assert abs(1.0 / (1.0 - iv(1, 0.5) / iv(0, 0.5)) - 1.32013) < 1e-4
    assert abs(1.0 / (1.0 - iv(1, 1.0) / iv(0, 1.0)) - 1.80633) < 1e-4


# ==============================================================================
# PART 2: EXACT DIFFERENTIAL EM VISCOSITY-DISSIPATION & MAXWELL-STRESS THEOREM
# ==============================================================================
def verify_part2_em_viscosity():
    print("\n" + "=" * 78)
    print("PART 2: Exact EM Viscosity-Dissipation & Maxwell-Stress Theorem (Thm 2)")
    print("=" * 78)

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
    for tag, w, with_ions in [
        ("Uncoupled ions, growing (w=0.8+0.15i)", 0.8 + 0.15j, False),
        ("Uncoupled ions, quasi-stationary (w=0.8+0i)", 0.8 + 0.0j, False),
        ("Coupled ions (dJ_i != 0), growing (w=0.8+0.15i)", 0.8 + 0.15j, True),
    ]:
        B_L = (k_M / w) * E_N + (1j / w) * d_dN(E_M)
        B_M = -(1j / w) * d_dN(E_L)
        B_N = -(k_M / w) * E_L
        Jtot_L = (1.0 / mu0) * (1j * k_M * B_N - d_dN(B_M)) + 1j * w * eps0 * E_L
        Jtot_M = (1.0 / mu0) * (d_dN(B_L)) + 1j * w * eps0 * E_M
        Jtot_N = (1.0 / mu0) * (-1j * k_M * B_L) + 1j * w * eps0 * E_N
        if with_ions:
            Ji_L = (0.12 - 0.08j) * env * np.cos(0.4 * N)
            Ji_M = (0.18 + 0.05j) * env * np.exp(0.3j * N)
            Ji_N = (-0.09 + 0.14j) * env * np.tanh(N / 3.0)
            ni_hat = (k_M / w) * Ji_M - (1j / w) * d_dN(Ji_N)  # ion continuity: -i w e n_i + div J_i = 0
        else:
            Ji_L = Ji_M = Ji_N = np.zeros_like(E_L)
            ni_hat = np.zeros_like(E_L)

        # Electron current and density (J_e = J_tot - J_i, -e n_e = rho_q - e n_i)
        Je_L = Jtot_L - Ji_L
        Je_M = Jtot_M - Ji_M
        Je_N = Jtot_N - Ji_N
        # Exact electron continuity: -i w (-e n_e) + i k_M Je_M + d_N Je_N = 0 => e n_e = -(k_M/w) Je_M + (i/w) d_N Je_N
        ne_hat = -(k_M / w) * Je_M + (1j / w) * d_dN(Je_N)

        D_M = -0.5 * np.real(np.conj(ne_hat) * E_M)
        T_EM_M = 0.5 * np.real(np.conj(Je_N) * B_L - np.conj(Je_L) * B_N)
        LHS = D_M + T_EM_M

        JdotE_c = np.conj(Je_L) * E_L + np.conj(Je_M) * E_M + np.conj(Je_N) * E_N
        Je_dot_E = 0.5 * np.real(JdotE_c)
        RHS_fc = ((k_M / abs(w)**2) * (w.real * Je_dot_E + 0.5 * w.imag * np.imag(JdotE_c))
                  - (w.imag / abs(w)**2) * np.real(1j * np.conj(w) * np.conj(ne_hat) * E_M)
                  + 0.5 * d_dN(np.real((1j / w) * np.conj(Je_N) * E_M)))

        F_i_M = 0.5 * np.real(np.conj(ni_hat) * E_M + np.conj(Ji_N) * B_L - np.conj(Ji_L) * B_N)
        stress_NM = 0.5 * np.real(np.conj(B_N) * B_M / mu0 + eps0 * np.conj(E_N) * E_M)
        poynting_M = 0.5 * eps0 * np.real(np.conj(E_N) * B_L - np.conj(E_L) * B_N)
        RHS_mx = -F_i_M + d_dN(stress_NM) - 2.0 * w.imag * poynting_M

        err_fc = np.max(np.abs(LHS - RHS_fc))
        err_mx = np.max(np.abs(LHS - RHS_mx))
        int_LHS = np.sum(LHS) * dN
        int_JeE = np.sum(Je_dot_E) * dN
        int_stress = np.sum(np.real(d_dN(stress_NM))) * dN
        print(f"[2A] {tag}:")
        print(f"     max|LHS - RHS_Eq18(Faraday-Cont)| = {err_fc:.3e}")
        print(f"     max|LHS - RHS_Eq20(MaxwellStress)|= {err_mx:.3e}")
        print(f"     int(D_M+T_EM,M)dN = {int_LHS:+.3e}, int(<dJe.dE>)dN = {int_JeE:+.3e}, int(d_N stress)dN = {int_stress:+.3e}")
        assert err_fc < 1e-13 and err_mx < 1e-13
        assert abs(int_stress) < 1e-15
        if (not with_ions) and w.imag == 0.0:
            assert abs(int_LHS) < 1e-14 and abs(int_JeE) < 1e-14

    # 2B. Benchmark vs Zhong et al. (2025, Nat. Commun. 16:10519, PMC12658115) Event 2 & Table 1
    e_chg = 1.602176634e-19
    mu0_SI = 4e-7 * np.pi
    n_e2 = 0.56e6         # m^-3 (Fig. 1 caption)
    JeE_2 = -5.0e-12      # W/m^3 (-5 pW/m^3 peak in Fig. 2c)
    VphM_2 = -2.5e6       # m/s (-2500 km/s in Sec. Results)
    RM_obs2 = 0.023e-3    # V/m (Table 1 Event 2)
    Erec_2 = 0.68e-3      # V/m (Table 1 Event 2)
    TEM_pred2 = JeE_2 / (e_chg * n_e2 * VphM_2)
    rel_diff2 = abs(TEM_pred2 - RM_obs2) / RM_obs2
    print(f"\n[2B] Zhong et al. (2025) Event 2 & Table 1 benchmark:")
    print(f"     Eq. (19) T_EM,M = {TEM_pred2*1e3:+.4f} mV/m ({100*TEM_pred2/Erec_2:.2f}% of <E'_M>)")
    print(f"     Observed R_M    = +{RM_obs2*1e3:.4f} mV/m ({100*RM_obs2/Erec_2:.2f}% of <E'_M>; Table 1: 3%)")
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
    print(f"     Zhong Table 1 (13 EDRs): median P={np.median(Ps):.2f}%, mean P={np.mean(Ps):.2f}%, "
          f"max P={np.max(Ps):.2f}%, <5% frac={100*np.mean(Ps<5):.1f}%, r(P,Bg)={corr_P_Bg:+.3f}")


# ==============================================================================
# PART 3: 3x3 ELECTROMAGNETIC KINETIC VLASOV-MAXWELL SOLVER (A_y = 0 GAUGE,
#         PIECEWISE GAUSS-LEGENDRE LANDAU CONTOUR QUADRATURE)
# ==============================================================================
_EDGES = [0.0, 0.5, 1.5, 3.0, 6.0, 12.0, 25.0, 50.0]
_XG20, _WG20 = leggauss(20)
_T_GL = np.concatenate([0.5 * (b - a) * _XG20 + 0.5 * (b + a) for a, b in zip(_EDGES[:-1], _EDGES[1:])])
_W_GL = np.concatenate([0.5 * (b - a) * _WG20 for a, b in zip(_EDGES[:-1], _EDGES[1:])])


def precompute_gl(ky, beta_tot, M_harm=8, tan_a=0.18, n_per_seg=20):
    """Piecewise Gauss-Legendre quadrature on deformed Landau contour u = t*(1 - i*tan_a)."""
    if n_per_seg == 20:
        t, wt = _T_GL, _W_GL
    else:
        xg, wg = leggauss(n_per_seg)
        t = np.concatenate([0.5 * (b - a) * xg + 0.5 * (b + a) for a, b in zip(_EDGES[:-1], _EDGES[1:])])
        wt = np.concatenate([0.5 * (b - a) * wg for a, b in zip(_EDGES[:-1], _EDGES[1:])])
    if beta_tot <= 1e-12 or tan_a == 0.0:
        u = t.astype(complex)
        wU = wt * np.exp(-t)
    else:
        u = t * (1.0 - 1j * tan_a)
        wU = wt * np.exp(-u) * (1.0 - 1j * tan_a)
    v_perp = np.sqrt(2.0 * u)
    lam = ky * v_perp
    ms = np.arange(-M_harm, M_harm + 1)
    Nm, Nu = len(ms), len(t)
    P0 = np.empty((Nm, Nu), dtype=complex)
    Px = np.empty((Nm, Nu), dtype=complex)
    Px_s = np.empty((Nm, Nu), dtype=complex)
    for idx, m in enumerate(ms):
        Jm = jv(m, lam)
        Jmp = 0.5 * (jv(m - 1, lam) - jv(m + 1, lam))
        P0[idx] = Jm
        Px[idx] = 1j * v_perp * Jmp
        Px_s[idx] = -1j * v_perp * Jmp
    W = wU[None, :]
    return dict(u=u, ms=ms[:, None], W00=W * P0 * P0, W0x=W * P0 * Px, Wx0=W * Px_s * P0, Wxx=W * Px_s * Px)


def build_disp_Ay0(w, ky, kz, mu, tau, beta_e, wpe, kappa_n, V_di, gradB_fac, pre):
    """
    3x3 electromagnetic kinetic Vlasov-Maxwell dispersion matrix in A_y = 0 gauge
    with unknowns X = (phi, A_x, A_z), assembling Poisson, x-Ampere, and z-Ampere.
    Avoids local-slab y-continuity contamination and satisfies Corollary 2a (T_EM,y = -F_i,EM,y)
    to O(v_ph^2/c^2). Identical to Davidson-Gladd-Wu-Huba (1977) at k_z = 0.
    """
    k = np.hypot(ky, kz)
    beta_tot = (1.0 + tau) * beta_e
    ws = -ky * kappa_n
    c2 = 2.0 * wpe**2 / beta_e
    mu0 = 0.5 * beta_e

    w_B = gradB_fac * (-0.5 * beta_tot * ws) * pre["u"][None, :]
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
        S_zx = np.sum(pre["W0x"] * I1)
        S_zz = np.sum(pre["W00"] * I2)
    else:
        I0 = 1.0 / a
        S_0z = S_z0 = S_xz = S_zx = 0.0j
        S_zz = np.sum(pre["W00"] * I0)

    S_00 = np.sum(pre["W00"] * I0)
    S_0x = np.sum(pre["W0x"] * I0)
    S_x0 = np.sum(pre["Wx0"] * I0)
    S_xx = np.sum(pre["Wxx"] * I0)

    dn_e = np.array([1.0 - (w - ws) * S_00, (w - ws) * S_0x, (w - ws) * S_0z])
    dVe_x = np.array([-(w - ws) * S_x0, (w - ws) * S_xx, (w - ws) * S_xz])
    dVe_z = np.array([-(w - ws) * S_z0, (w - ws) * S_zx, (w - ws) * S_zz])

    # Unmagnetized drifting Maxwellian ions in A_y = 0 gauge
    w_i = w - ky * V_di
    v_ti = np.sqrt(2.0 * tau / mu)
    zeta_i = w_i / (k * v_ti)
    Zi = Z_func(zeta_i)
    phi_eff = np.array([1.0, 0.0, -w_i * kz / k**2], dtype=complex)
    dn_i = -(1.0 / tau) * (1.0 + zeta_i * Zi) * phi_eff
    tf = (1.0 / mu) * (zeta_i * Zi)
    dVi_x = np.array([0.0, tf, 0.0], dtype=complex)
    dVi_z = (w_i * kz / k**2) * dn_i + np.array([0.0, 0.0, tf * (ky**2 / k**2)], dtype=complex)

    M = np.zeros((3, 3), dtype=complex)
    M[0, :] = -(dn_i - dn_e)
    M[0, 0] += k**2 / wpe**2
    M[0, 2] -= w * kz / wpe**2
    M[1, :] = -mu0 * (dVi_x - dVe_x)
    M[1, 1] += k**2 - w**2 / c2
    M[2, :] = -mu0 * (dVi_z - dVe_z)
    M[2, 0] += w * kz / c2
    M[2, 2] += ky**2 - w**2 / c2
    return M, dn_e, dVe_x, dVe_z, dn_i, dVi_x, dVi_z


def solve_eigenmode(ky, kz, mu, tau, beta_e, wpe, r_n, w_guesses, M_harm=8, n_per_seg=20,
                    tan_a=0.18, allow_damped=False, uniform_mtsi=False, V_d_override=None):
    w_lh = 1.0 / np.sqrt(mu)
    rho_i = np.sqrt(2.0 * tau * mu)
    if uniform_mtsi:
        kappa_n = 0.0
        V_di = V_d_override if V_d_override is not None else (1.0 + tau) * r_n / rho_i
        gradB_fac = 0.0
        beta_tot_pre = 0.0
    else:
        kappa_n = r_n / rho_i
        V_di = tau * kappa_n
        gradB_fac = 1.0
        beta_tot_pre = (1.0 + tau) * beta_e
    pre = precompute_gl(ky, beta_tot_pre, M_harm=M_harm, tan_a=tan_a, n_per_seg=n_per_seg)
    k = np.hypot(ky, kz)
    best_w = None
    for wg in w_guesses:
        def f(xy):
            w = xy[0] + 1j * xy[1]
            if not (np.isfinite(w.real) and np.isfinite(w.imag)) or abs(w) < 1e-10 or abs(w) > 3.0:
                return [1e6, 1e6]
            M, *_ = build_disp_Ay0(w, ky, kz, mu, tau, beta_e, wpe, kappa_n, V_di, gradB_fac, pre)
            d = (M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]) / (ky**2) if abs(kz) < 1e-12 else np.linalg.det(M) / (k**4)
            return [d.real, d.imag]
        sol = root(f, [wg.real, wg.imag], method='hybr', tol=1e-11, options={'maxfev': 80})
        w = sol.x[0] + 1j * sol.x[1]
        res_n = np.hypot(*f(sol.x))
        cond_g = True if allow_damped else (w.imag > 1e-5 * w_lh)
        if sol.success and res_n < 1e-8 and 0.01 * w_lh < w.real < 15.0 * w_lh and cond_g:
            if best_w is None or w.imag > best_w.imag:
                best_w = w
    if best_w is None:
        return None
    M, dn_e, dVe_x, dVe_z, dn_i, dVi_x, dVi_z = build_disp_Ay0(
        best_w, ky, kz, mu, tau, beta_e, wpe, kappa_n, V_di, gradB_fac, pre
    )
    if abs(kz) < 1e-12:
        _, s, Vh = np.linalg.svd(M[:2, :2])
        X = np.array([Vh[-1, 0].conj(), Vh[-1, 1].conj(), 0.0])
    else:
        _, s, Vh = np.linalg.svd(M)
        X = Vh[-1].conj()
    E = np.array([1j * best_w * X[1], -1j * ky * X[0], -1j * kz * X[0] + 1j * best_w * X[2]])
    nE = np.linalg.norm(E)
    X /= nE
    E /= nE
    B = np.cross(np.array([0.0, ky, kz]), E) / best_w
    dn = dn_e @ X
    dNVx = dVe_x @ X
    dNVz = dVe_z @ X
    dNVix = dVi_x @ X
    dNViz = dVi_z @ X
    D = -0.5 * np.real(np.conj(dn) * E)
    Van_x = 0.5 * np.real(np.conj(dn) * dNVx)
    T_ES_y = +Van_x
    T_EM_y = -0.5 * np.real(np.conj(dNVz) * B[0] - np.conj(dNVx) * B[2])
    F_i_EM_y = +0.5 * np.real(np.conj(dNViz) * B[0] - np.conj(dNVix) * B[2])
    D_perp = -Van_x / kappa_n if kappa_n > 0.0 else 0.0
    ellip = 2.0 * np.imag(np.conj(B[0]) * B[1]) / (abs(B[0])**2 + abs(B[1])**2 + 1e-30)
    return dict(
        w=best_w, ky=ky, kz=kz, D=D, T_ES_y=T_ES_y, T_EM_y=T_EM_y,
        F_i_EM_y=F_i_EM_y, D_perp=D_perp, E=E, B=B, ellip=ellip, svd=s[-1] / s[0],
    )


def find_peak_es_lhdi(mu, tau, beta_e, wpe, r_n, kr_lo, kr_hi, n_grid=16):
    w_lh = 1.0 / np.sqrt(mu)
    rho_i = np.sqrt(2.0 * tau * mu)
    V_di = tau * r_n / rho_i
    best = None
    for kr in np.linspace(kr_lo, kr_hi, n_grid):
        ky = kr / np.sqrt(2.0)
        w_est = min(0.7 * ky * V_di, 2.5 * w_lh)
        seeds = [w_est + 0.3j * w_est, 0.55 * w_lh + 0.22j * w_lh]
        if best is not None:
            seeds = [best["w"]] + seeds
        res = solve_eigenmode(ky, 0.0, mu, tau, beta_e, wpe, r_n, seeds)
        if res is not None and (best is None or res["w"].imag > best["w"].imag):
            best = res
    if best is None:
        return None
    kr0 = best["ky"] * np.sqrt(2.0)
    w_seed = [best["w"]]

    def neg_g(kr):
        r = solve_eigenmode(kr / np.sqrt(2.0), 0.0, mu, tau, beta_e, wpe, r_n, w_seed)
        if r is None:
            return 0.0
        w_seed[0] = r["w"]
        return -r["w"].imag

    opt = minimize_scalar(neg_g, bounds=(max(0.08, kr0 * 0.85), kr0 * 1.15), method="bounded", options={"xatol": 1e-4})
    return solve_eigenmode(opt.x / np.sqrt(2.0), 0.0, mu, tau, beta_e, wpe, r_n, w_seed)


def verify_part3_kinetic_scans():
    print("\n" + "=" * 78)
    print("PART 3: 3x3 Electromagnetic Kinetic Vlasov-Maxwell Upstream Scans (Thm 3)")
    print("=" * 78)
    mu, wpe, r_n = 1836.0, 10.0, 2.0
    w_lh = 1.0 / np.sqrt(mu)

    # 3A. Finite-beta sweep (Davidson, Gladd, Wu, Huba 1977 regime: mu=1836, Ti/Te=1, rho_i/Ln=2, kz=0)
    print("\n[3A] Finite-beta sweep (mu=1836, Ti/Te=1, rho_i/Ln=2, wpe/Oce=10, kz=0):")
    print(f"  {'beta_e':>6} {'btot':>6} | {'k*re':>6} {'wr/wLH':>6} {'g/wLH':>6} | {'(D+Tes)/D':>9} {'I1/I0':>6} {'|D/Tes|':>7} {'Tem/D':>9} {'|B/E|':>5}")
    beta_rows = {}
    for be in [0.005, 0.05, 0.15, 0.25, 0.45, 0.55, 0.65, 0.75]:
        res = find_peak_es_lhdi(mu, 1.0, be, wpe, r_n, 0.9, 2.0, n_grid=14)
        assert res is not None and res["svd"] < 1e-13
        Dy, Tes, Tem = res["D"][1], res["T_ES_y"], res["T_EM_y"]
        i10 = iv(1, res["ky"]**2) / iv(0, res["ky"]**2)
        beta_rows[be] = (Dy + Tes) / Dy
        print(f"  {be:6.3f} {2*be:6.3f} | {res['ky']*np.sqrt(2):6.3f} {res['w'].real/w_lh:6.3f} {res['w'].imag/w_lh:6.3f} | "
              f"{(Dy+Tes)/Dy:+9.4f} {i10:6.4f} {abs(Dy/Tes):7.3f} {Tem/Dy:+9.2e} {np.linalg.norm(res['B']):5.3f}")
    assert abs(beta_rows[0.005] - 0.513) < 0.015
    assert beta_rows[0.15] < beta_rows[0.005] - 0.10
    assert beta_rows[0.75] > 1.20

    # Explicit Cauchy-contour & quadrature convergence test at high beta_tot
    r_c1 = solve_eigenmode(1.40 / np.sqrt(2.0), 0.0, mu, 1.0, 0.75, wpe, r_n, [(0.95 + 0.06j) * w_lh], M_harm=8, n_per_seg=20, tan_a=0.18)
    r_c2 = solve_eigenmode(1.40 / np.sqrt(2.0), 0.0, mu, 1.0, 0.75, wpe, r_n, [r_c1["w"]], M_harm=12, n_per_seg=36, tan_a=0.25)
    conv_err_1 = abs(r_c1["w"] - r_c2["w"]) / abs(r_c2["w"])
    r_h1 = solve_eigenmode(0.351 / np.sqrt(2.0), 0.0, mu, 10.0, 1.40, wpe, r_n, [(1.09 + 0.001j) * w_lh], M_harm=8, n_per_seg=20, tan_a=0.18)
    r_h2 = solve_eigenmode(0.351 / np.sqrt(2.0), 0.0, mu, 10.0, 1.40, wpe, r_n, [r_h1["w"]], M_harm=12, n_per_seg=36, tan_a=0.25)
    conv_err_2 = abs(r_h1["w"] - r_h2["w"]) / abs(r_h2["w"])
    print(f"  [3A-conv] Cauchy contour & order rel diff: (Ti/Te=1, be=0.75) = {conv_err_1:.2e}, (Ti/Te=10, be=1.40, btot=15.4) = {conv_err_2:.2e}")
    assert conv_err_1 < 1e-8 and conv_err_2 < 1e-7

    # 3B. Ion temperature ratio Ti/Te sweep (unclipped wide k*rho_e grid + continuous peak)
    print("\n[3B] Ion temperature ratio Ti/Te sweep (beta_e=0.05, mu=1836, rho_i/Ln=2, kz=0):")
    print(f"  {'Ti/Te':>6} {'btot':>6} | {'k*re':>6} {'wr/wLH':>6} {'g/wLH':>6} | {'(D+Tes)/D':>9} {'I1/I0':>6} {'|D/Tes|':>7} {'D_perp':>10}")
    ti_uncanc, ti_dperp, ti_peaks = {}, {}, {}
    for tau in [0.25, 0.5, 1.0, 2.0, 5.0, 10.0]:
        kr_lo = 0.25 if tau >= 2.0 else 0.6
        kr_hi = 4.8 if tau <= 0.5 else 2.5
        res = find_peak_es_lhdi(mu, tau, 0.05, wpe, r_n, kr_lo, kr_hi, n_grid=18)
        assert res is not None and res["svd"] < 1e-13
        Dy, Tes = res["D"][1], res["T_ES_y"]
        i10 = iv(1, res["ky"]**2) / iv(0, res["ky"]**2)
        ti_uncanc[tau] = (Dy + Tes) / Dy
        ti_dperp[tau] = res["D_perp"]
        ti_peaks[tau] = res
        print(f"  {tau:6.2f} {(1+tau)*0.05:6.3f} | {res['ky']*np.sqrt(2):6.3f} {res['w'].real/w_lh:6.3f} {res['w'].imag/w_lh:6.3f} | "
              f"{(Dy+Tes)/Dy:+9.4f} {i10:6.4f} {abs(Dy/Tes):7.3f} {res['D_perp']:10.3e}")
    dperp_boost = ti_dperp[10.0] / ti_dperp[0.25]
    print(f"  D_perp boost (Ti/Te = 0.25 -> 10.0): {dperp_boost:.2f}x")
    assert ti_uncanc[0.25] > 0.90 and ti_uncanc[10.0] < 0.07
    assert dperp_boost > 15.0

    # 3C. Maximized-over-k stability (beta_e,cr), addition (beta_e,add), and critical obliquity
    print("\n[3C] Maximized-over-k stability (beta_e,cr), addition (beta_e,add), and critical obliquity vs Ti/Te:")
    print(f"  {'Ti/Te':>5} | {'be_add':>6} {'btot_add':>8} | {'be_cr':>6} {'btot_cr':>7} | {'Bg(be0=1)':>9} {'Bg(be0=2)':>9} | {'(kz/ky)_c':>9} {'*sqrt(mu)':>9}")
    for tau in [0.25, 0.5, 1.0, 2.0, 5.0, 10.0]:
        kr_lo = 0.15 if tau >= 2.0 else 0.5
        kr_hi = 4.5 if tau <= 0.5 else 2.2
        prev_be, prev_rat = 0.05, ti_uncanc[tau]
        be_add = None
        be_cr = None
        for be in np.linspace(0.10, 1.80, 35):
            r = find_peak_es_lhdi(mu, tau, be, wpe, r_n, kr_lo, kr_hi, n_grid=14)
            if r is None or r["w"].imag <= 1e-4 * w_lh:
                lo, hi = prev_be, be
                for _ in range(10):
                    mid = 0.5 * (lo + hi)
                    rm = find_peak_es_lhdi(mu, tau, mid, wpe, r_n, kr_lo, kr_hi, n_grid=14)
                    if rm is not None and rm["w"].imag > 1e-4 * w_lh:
                        lo = mid
                    else:
                        hi = mid
                be_cr = 0.5 * (lo + hi)
                break
            rat = (r["D"][1] + r["T_ES_y"]) / r["D"][1]
            if be_add is None and rat > 1.0 and prev_rat <= 1.0:
                be_add = prev_be + (be - prev_be) * (1.0 - prev_rat) / (rat - prev_rat)
            prev_be, prev_rat = be, rat

        # Critical obliquity at peak k*rho_e (beta_e = 0.05) in exact A_y = 0 gauge
        r0 = ti_peaks[tau]
        ky0 = r0["ky"]
        w_cur = r0["w"]
        prev_a, prev_g2 = 0.0, w_cur.imag
        a_crit = None
        for alpha in np.linspace(0.001, 0.045, 45):
            r2 = solve_eigenmode(ky0, alpha * ky0, mu, tau, 0.05, wpe, r_n, [w_cur], allow_damped=True)
            if r2 is None or r2["w"].imag <= 0.0:
                a_crit = prev_a + (alpha - prev_a) * prev_g2 / (prev_g2 - r2["w"].imag) if (r2 is not None and prev_g2 > 0) else prev_a
                break
            w_cur = r2["w"]
            prev_a, prev_g2 = alpha, r2["w"].imag

        Bg1 = math.sqrt(max(0.0, 1.0 / be_cr - 1.0))
        Bg2 = math.sqrt(max(0.0, 2.0 / be_cr - 1.0))
        print(f"  {tau:5.2f} | {be_add:6.3f} {(1+tau)*be_add:8.3f} | {be_cr:6.3f} {(1+tau)*be_cr:7.3f} | "
              f"{Bg1:9.3f} {Bg2:9.3f} | {a_crit:9.5f} {a_crit*np.sqrt(mu):9.4f}")

    # 3D. Oblique guide-field cancellation -> over-cancellation -> addition (Theorem 1 Eq. 15 vs 3x3 A_y=0 Vlasov)
    print("\n[3D] Oblique guide-field cancellation -> over-cancellation -> addition (k*rho_e=1.0, b_e=0.5, beta_e=0.02):")
    ky_ob = 1.0 / np.sqrt(2.0)
    i10_ob = iv(1, 0.5) / iv(0, 0.5)
    w_prev = 0.64 * w_lh + 0.24j * w_lh
    print(f"  {'kz/ky':>7} {'g/wLH':>7} | {'Bg/BL=+20':>10} {'Thm1(+20)':>10} | {'Bg/BL=-150':>11} {'Thm1(-150)':>11} | {'Regime at -150':>16}")
    for alpha in [0.0, 0.002, 0.005, 0.008, 0.010]:
        res = solve_eigenmode(ky_ob, alpha * ky_ob, mu, 1.0, 0.02, wpe, r_n, [w_prev])
        assert res is not None and res["svd"] < 1e-13
        w_prev = res["w"]
        Dy, Dz, Tes_y = res["D"][1], res["D"][2], res["T_ES_y"]
        r_p = (Dy + 20.0 * Dz + Tes_y) / (Dy + 20.0 * Dz)
        t_p = 1.0 - (1.0 - i10_ob) / (1.0 + 20.0 * alpha)
        r_n_val = (Dy - 150.0 * Dz + Tes_y) / (Dy - 150.0 * Dz)
        t_n = 1.0 - (1.0 - i10_ob) / (1.0 - 150.0 * alpha)
        reg = "ADDITION" if (-150.0 * alpha < -1.0) else ("OVER-CANCEL" if (-150.0 * alpha < -i10_ob) else "PARTIAL-CANCEL")
        print(f"  {alpha:7.4f} {res['w'].imag/w_lh:7.4f} | {r_p:+10.4f} {t_p:+10.4f} | {r_n_val:+11.4f} {t_n:+11.4f} | {reg:>16}")
        if alpha == 0.008:
            assert abs(r_n_val - t_n) / abs(t_n) < 0.01 and r_n_val > 4.0

    # 3E. High-beta oblique EM-LHF / MTSI branch in symmetric EDR center (grad n = 0, exact A_y=0 gauge)
    # Note: In exact A_y=0 local Harris slab (grad B = -0.5*beta_tot*grad n), high-beta oblique modes
    # stabilize above beta_e,cr; in the symmetric EDR center (grad n = 0, intense cross-field jet V_d),
    # the right-hand polarized oblique EM-LHF / MTSI branch grows with T_EM,y = -F_i,EM,y (Corollary 2a exact!).
    print("\n[3E] High-beta oblique EM-LHF / MTSI branch in symmetric EDR center (grad n=0, exact A_y=0 gauge):")
    print(f"  {'beta_e':>6} {'Ti/Te':>5} {'Vd/vti':>6} {'k*rh':>5} | {'wr/wLH':>6} {'g/wLH':>6} | {'Dy':>9} {'Tes_y':>9} {'Tem_y':>9} {'|Tem+Fi|':>8} {'Tem/Ry':>6} {'|B/E|':>5} {'ellip':>6}")
    for be, tau, alpha, kh, Vd_vti in [
        (1.0, 1.0, 0.50, 0.70, 3.0),
        (2.0, 1.0, 0.50, 0.55, 4.0),
        (2.0, 1.0, 0.50, 0.70, 4.0),
        (2.0, 1.0, 0.50, 0.85, 4.0),
        (1.0, 5.0, 0.50, 0.70, 2.5),
        (2.0, 5.0, 0.50, 0.70, 2.5),
    ]:
        rho_h_re = (tau * mu)**0.25
        ky = (kh / rho_h_re) / np.sqrt(2.0)
        kz = alpha * ky
        v_ti = np.sqrt(2.0 * tau / mu)
        Vd = Vd_vti * v_ti
        res = solve_eigenmode(
            ky, kz, mu, tau, be, wpe, 0.0,
            [(0.15 + 0.02j) * w_lh, (0.25 + 0.04j) * w_lh, (0.40 + 0.05j) * w_lh],
            uniform_mtsi=True, V_d_override=Vd,
        )
        assert res is not None and res["svd"] < 1e-13
        Dy, Tes, Tem, FiEM = res["D"][1], res["T_ES_y"], res["T_EM_y"], res["F_i_EM_y"]
        Ry = Dy + Tes + Tem
        cor2a_diff = abs(Tem + FiEM)
        print(f"  {be:6.1f} {tau:5.1f} {Vd_vti:6.1f} {kh:5.2f} | {res['w'].real/w_lh:6.4f} {res['w'].imag/w_lh:6.4f} | "
              f"{Dy:+9.2e} {Tes:+9.2e} {Tem:+9.2e} {cor2a_diff:8.1e} {Tem/Ry:6.3f} {np.linalg.norm(res['B']):5.2f} {res['ellip']:+6.2f}")
        assert Tem > 0.0 and (-FiEM) > 0.0 and cor2a_diff < 1e-4 and res["ellip"] > 0.5

    # 3F. ALL 15 rows of Ng, Yoo, Chen, Bessho, & Ji (2024, arXiv:2411.18020) Table 1
    # Derive density gradient scale L_n(a) directly from Eqs. (3)-(4) of Ng et al. (2024):
    #   n_i(x) = [1 + eps - tanh(alpha*(x^2/a^2 - 1))] / [1 + eps + tanh(alpha)],
    #   eps = n_inf*(1 + tanh(alpha)) / (1 - n_inf), with alpha=5, a=20 d_e, n_inf=0.4.
    alpha_ng, a_ng, n_inf_ng = 5.0, 20.0, 0.4
    eps_ng = n_inf_ng * (1.0 + np.tanh(alpha_ng)) / (1.0 - n_inf_ng)
    L_n_analytic = (a_ng / (2.0 * alpha_ng)) * (1.0 + eps_ng)
    n_at_a = (1.0 + eps_ng) / (1.0 + eps_ng + np.tanh(alpha_ng))
    # Verify L_n_analytic against direct numerical derivative of Eq. (3)
    def n_ng_prof(x):
        return (1.0 + eps_ng - np.tanh(alpha_ng * (x**2 / a_ng**2 - 1.0))) / (1.0 + eps_ng + np.tanh(alpha_ng))
    dx = 1e-5
    dn_num = (n_ng_prof(a_ng + dx) - n_ng_prof(a_ng - dx)) / (2.0 * dx)
    L_n_num = abs(n_ng_prof(a_ng) / dn_num)
    assert abs(L_n_analytic - L_n_num) < 1e-9
    min_Ln_res = minimize_scalar(
        lambda x: abs(n_ng_prof(x) / ((n_ng_prof(x + 1e-6) - n_ng_prof(x - 1e-6)) / 2e-6)),
        bounds=(16.0, 24.0), method="bounded",
    )

    be_ng, tau_ng = 0.16, 1.25
    kappa_ng = np.sqrt(be_ng / 2.0) / L_n_analytic   # rho_{e,1} / L_n(a)
    V_d_ng = (1.0 + tau_ng) * kappa_ng
    Vd_vthi_1836 = V_d_ng / np.sqrt(2.0 * tau_ng / 1836.0)

    print(f"\n[3F] Ng, Yoo, Chen et al. (2024, arXiv:2411.18020) Table 1 (ALL 15 rows + MRX):")
    print(f"     Derived from Eqs. (3)-(4): eps = {eps_ng:.6f}, n_i(a) = {n_at_a:.6f}, "
          f"L_n(a) = {L_n_analytic:.6f} d_e (min_x L_n = {min_Ln_res.fun:.4f} d_e at x = {min_Ln_res.x:.2f} d_e)")
    print(f"     Derived kappa_n*rho_(e,1) = {kappa_ng:.6f}, V_d/v_thi(1836, B=B0) = {Vd_vthi_1836:.4f} (at B=1.05 B0: {Vd_vthi_1836/1.05:.3f})")

    ng_pic_tbl1 = {
        (100, 0.5): 0.0033, (100, 1.0): 0.0041, (100, 2.0): 0.0033, (100, 4.0): 0.0041, (100, 8.0): 0.0042,
        (400, 0.5): 0.0090, (400, 1.0): 0.0089, (400, 2.0): 0.0130, (400, 4.0): 0.0130, (400, 8.0): 0.0160,
        (1836, 0.5): 0.0340, (1836, 1.0): 0.0440, (1836, 2.0): 0.0380, (1836, 4.0): 0.0300, (1836, 8.0): 0.0310,
    }
    print(f"  {'mi/me':>5} {'wpe':>5} | {'k*re':>6} {'|D/Tes|':>7} {'(D+T)/D':>8} | {'D_th/(B0vA)':>11} {'D_PIC':>8} {'Th/PIC':>7} {'R_net/(B0vA)':>12}")
    ratios_15 = []
    rel_1836_4 = rel_1836_8 = None
    for mu_val in [100.0, 400.0, 1836.0]:
        r_n_ng = kappa_ng * np.sqrt(2.0 * tau_ng * mu_val)
        v_A0 = np.sqrt(2.0 / (be_ng * mu_val))
        for wpe_val in [0.5, 1.0, 2.0, 4.0, 8.0, 125.0]:
            res = find_peak_es_lhdi(mu_val, tau_ng, be_ng, wpe_val, r_n_ng, 0.35, 2.0, n_grid=16)
            assert res is not None and res["svd"] < 1e-13
            E_hat2 = (wpe_val**2 / (1.0 + wpe_val**2)) * (V_d_ng**2)
            Dy_p = res["D"][1] * E_hat2 / v_A0
            Tes_p = res["T_ES_y"] * E_hat2 / v_A0
            Ry_p = (res["D"][1] + res["T_ES_y"] + res["T_EM_y"]) * E_hat2 / v_A0
            pic_val = ng_pic_tbl1.get((int(mu_val), wpe_val), None)
            if pic_val is not None:
                rat = Dy_p / pic_val
                ratios_15.append(rat)
                if int(mu_val) == 1836 and wpe_val == 4.0:
                    rel_1836_4 = (Dy_p - pic_val) / pic_val
                if int(mu_val) == 1836 and wpe_val == 8.0:
                    rel_1836_8 = (Dy_p - pic_val) / pic_val
                print(f"  {int(mu_val):5d} {wpe_val:5.1f} | {res['ky']*np.sqrt(2):6.3f} {abs(Dy_p/Tes_p):7.3f} {(Dy_p+Tes_p)/Dy_p:+8.4f} | "
                      f"{Dy_p:11.5f} {pic_val:8.4f} {rat:7.3f} {Ry_p:12.5f}")
            else:
                print(f"  {int(mu_val):5d} {wpe_val:5.1f} | {res['ky']*np.sqrt(2):6.3f} {abs(Dy_p/Tes_p):7.3f} {(Dy_p+Tes_p)/Dy_p:+8.4f} | "
                      f"{Dy_p:11.5f} {'MRX(lab)':>8} {'---':>7} {Ry_p:12.5f}")
    ratios_15 = np.array(ratios_15)
    assert len(ratios_15) == 15
    print(f"  15-row summary: min={ratios_15.min():.3f}, max={ratios_15.max():.3f}, "
          f"median={np.median(ratios_15):.3f}, IQR=[{np.percentile(ratios_15, 25):.3f}, {np.percentile(ratios_15, 75):.3f}], "
          f"geom_mean={np.exp(np.mean(np.log(ratios_15))):.3f}")
    print(f"  mi/me=1836 rel diffs: wpe/Oce=4 -> {100*rel_1836_4:+.2f}%, wpe/Oce=8 -> {100*rel_1836_8:+.2f}%")
    assert 0.50 <= ratios_15.min() <= 0.55 and 2.50 <= ratios_15.max() <= 2.65
    assert 0.07 <= rel_1836_4 <= 0.11 and 0.03 <= rel_1836_8 <= 0.07


# ==============================================================================
# PART 4: 3D KINKING BIFURCATION, DENSITY-WEIGHTED ARTIFACT & DIFFUSIVE BROADENING
# ==============================================================================
def verify_part4_broadening_and_kinking():
    print("\n" + "=" * 78)
    print("PART 4: Current-Sheet Broadening, 3D Kinking Bifurcation & Illustrations (Thm 4)")
    print("=" * 78)

    # 4A. Exact critical bifurcation amplitude xi_{0,c} / delta_loc
    theta = np.linspace(0.0, np.pi, 4096, endpoint=False) + np.pi / 8192.0

    def J_avg(N, a):
        return float(np.mean(1.0 / np.cosh(N - a * np.cos(theta))**2))

    def d2J_at_0(a):
        s2 = 1.0 / np.cosh(a * np.cos(theta))**2
        return float(np.mean(2.0 * s2 * (2.0 - 3.0 * s2)))

    a_bif = brentq(d2J_at_0, 0.5, 2.0, xtol=1e-14)
    print(f"[4A] Exact M-averaged Harris bifurcation threshold: xi_{{0,c}} / delta_loc = {a_bif:.12f}")
    assert abs(a_bif - 1.325701166269) < 1e-10

    for s in [0.5, 1.0, 2.0, 5.0]:
        val, _ = quad(
            lambda xi: (1.0 / (np.sqrt(2.0 * np.pi) * s)) * np.exp(-0.5 * (xi / s)**2)
            * 2.0 * (1.0 / np.cosh(xi)**2) * (2.0 - 3.0 / np.cosh(xi)**2),
            -25.0, 25.0, epsabs=1e-13, epsrel=1e-13,
        )
        assert val < 0.0
    print("     Gaussian broadband kink d^2<J>/dN^2|_0 < 0 verified strictly for sigma/d_loc in {0.5,1,2,5}.")

    # 4B. Parametric illustration: M-averaged broadening & Eq. (24) apparent straight-line viscosity
    # Evaluated for uniform density (n_bg/n_H -> inf), pure Harris sech^2 density (n_bg/n_H = 0),
    # and intermediate Harris+background profiles n_e(s) = n_bg + n_H*sech^2(s/delta_loc).
    u40_0 = np.arccosh(np.sqrt(2.5))
    u50_0 = np.arccosh(np.sqrt(2.0))
    print("\n[4B] Parametric illustration: M-averaged broadening & density-weighted Eq. (24) T_kink / E_R:")
    print(f"  {'xi0/dloc':>8} | {'d_rms':>6} {'d_40%':>6} {'d_FWHM':>6} {'J(0)/J0':>7} {'bif':>4} | {'unif':>7} {'sech2':>7} {'bg=0.2':>7} {'bg=0.5':>7} {'bg=1.0':>7}")
    sech2_15 = None
    for a in [0.0, 0.5, 1.0, a_bif, 1.5, 2.0, 3.0, 4.0]:
        d_rms = np.sqrt(1.0 + (6.0 / np.pi**2) * a**2)
        Ns = np.linspace(0.0, a + 4.0, 1500)
        Js = np.array([J_avg(n, a) for n in Ns])
        Jmax = np.max(Js)
        idx_max = int(np.argmax(Js))
        u40 = brentq(lambda n: J_avg(n, a) - 0.4 * Jmax, Ns[idx_max], a + 8.0)
        u50 = brentq(lambda n: J_avg(n, a) - 0.5 * Jmax, Ns[idx_max], a + 8.0)
        u = a * np.cos(theta)
        s2 = 1.0 / np.cosh(u)**2
        t2 = np.tanh(u)**2
        T_unif = float(np.mean(t2))
        E_unif = float(np.mean(s2))
        T_sech2 = float(np.mean(s2 * t2) / np.mean(s2))
        E_sech2 = float(np.mean(s2 * s2) / np.mean(s2))
        T_bg02 = float(np.mean((s2 + 0.2) * t2) / np.mean(s2 + 0.2))
        T_bg05 = float(np.mean((s2 + 0.5) * t2) / np.mean(s2 + 0.5))
        T_bg10 = float(np.mean((s2 + 1.0) * t2) / np.mean(s2 + 1.0))
        # Exact identity T_kink + <n_e E'_lam>/<n_e> === E_R for EVERY even density profile
        assert abs((T_unif + E_unif) - 1.0) < 1e-15
        assert abs((T_sech2 + E_sech2) - 1.0) < 1e-15
        if abs(a - 1.5) < 1e-9:
            sech2_15 = T_sech2
        bif = "YES" if a > a_bif + 1e-9 else ("CRIT" if abs(a - a_bif) < 1e-6 else "no")
        print(f"  {a:8.4f} | {d_rms:6.3f} {u40/u40_0:6.3f} {u50/u50_0:6.3f} {E_unif:7.4f} {bif:>4} | "
              f"{T_unif:7.4f} {T_sech2:7.4f} {T_bg02:7.4f} {T_bg05:7.4f} {T_bg10:7.4f}")
    # Verify pure sech^2 asymptotic limit a -> inf equals 1/3 exactly
    u_inf = 50.0 * np.cos(theta)
    s2_inf = 1.0 / np.cosh(u_inf)**2
    T_sech2_asym = float(np.mean(s2_inf * np.tanh(u_inf)**2) / np.mean(s2_inf))
    print(f"  Pure sech^2 asymptotic limit (a=50): T_kink/E_R = {T_sech2_asym:.6f} (exact limit 1/3 = {1/3:.6f})")
    assert abs(sech2_15 - 0.3528) < 5e-4
    assert abs(T_sech2_asym - 1.0 / 3.0) < 1e-4

    # 4C. Parametric tilted-cut projection illustration (Eq. 22) vs TREX spread [1.5, 3.0] d_e
    th_c = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    print("\n[4C] Parametric tilted-cut projection illustration (Eq. 22, d_loc = 1.5 d_e):")
    print(f"  {'k_M*xi_0':>10} | {'min/d_e':>8} {'max/d_e':>8} {'mean+-std/d_e':>15}")
    for lbl, slope in [("0.500", 0.5), ("1.000", 1.0), ("sqrt(3)", math.sqrt(3.0)), ("2.000", 2.0)]:
        w_cut = 1.5 * np.sqrt(1.0 + (slope * np.cos(th_c))**2)
        print(f"  {lbl:>10} | {w_cut.min():8.2f} {w_cut.max():8.2f} {w_cut.mean():7.2f} +- {w_cut.std():4.2f}")
        if lbl == "sqrt(3)":
            assert abs(w_cut.max() - 3.0) < 1e-12

    # 4D. Self-consistent FLR-corrected advection-diffusion equilibrium (Eq. 21) vs Graham (2022)
    # Using Dec 6, 2015 midpoint boundary-layer values (between magnetosheath and magnetosphere in Graham 2022 Methods)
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

    print(f"\n[4D] Self-consistent FLR-corrected advection-diffusion equilibrium (Dec 6 2015 midpoint):")
    for conv_lbl, b_mp in [("thermal b_e=0.08", 0.08), ("single  b_e=0.16", 0.16)]:
        flr_mp = 1.0 - iv(1, b_mp) / iv(0, b_mp)
        C_D = 0.0375 * flr_mp * w_lh_mp * rho_e**2 * rho_i**2 * (1.0 + tau_mp) * (1.0 + 1.0 / tau_mp)**2
        Ln_direct = (C_D / (R_rec * v_Ai))**(1.0 / 3.0)
        Ln_closed = (0.0375 * flr_mp / R_rec * np.sqrt(beta_i) * (mu_mp**0.25) * (tau_mp**(-0.25))
                     * (1.0 + tau_mp) * (1.0 + 1.0 / tau_mp)**2)**(1.0 / 3.0) * rho_h
        D_perp_eq = C_D / (Ln_direct**2)
        tau_n_eq = Ln_direct**2 / D_perp_eq
        rel_ln = abs(Ln_direct - Ln_closed) / Ln_direct
        print(f"     [{conv_lbl}] L_n^eq = {Ln_direct/1e3:.2f} km = {Ln_direct/rho_h:.2f}*sqrt(rho_e rho_i) "
              f"(rel err={rel_ln:.2e}), D_perp = {D_perp_eq:.3e} m^2/s, tau_n = {tau_n_eq:.2f} s (Oci^-1={1/Oci:.2f} s)")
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
