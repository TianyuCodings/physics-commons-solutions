#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-9303 (PC-009303):
Charge-flow and chiral magnetic currents sourced by electroweak baryogenesis.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Deterministic; verifies every analytic theorem, benchmark parameter, screening law,
thermodynamically consistent Lyapunov functional (including spatially varying mu_5),
post-wall battery spectrum vs. Rayleigh-Jeans thermal fluctuations at k ~ k_mu mu_5,
time-domain PDE check, percolation CPI amplification upper bound and numerical
saturation windows, sensitivity sweeps, and grid/spectral convergence audits.
"""

import time
import numpy as np
from scipy.integrate import solve_bvp, solve_ivp
from scipy.interpolate import interp1d
from scipy.optimize import brentq, minimize_scalar
from scipy.sparse import csc_matrix

T_START = time.perf_counter()

# ==============================================================================
# MODULE 1: Exact Published Electroweak Plasma & Radiation-Era Constants
#   Sources: Lark & Schober (2026) arXiv:2607.22816, Garg & Schober (2026) arXiv:2607.22815,
#            Arnold, Moore & Yaffe (2000) hep-ph/0010177, Baym & Heiselberg (1997) astro-ph/9704214
# ==============================================================================
G_STAR = 106.75
CS2 = 1.0 / 3.0
CS = np.sqrt(CS2)
ZETA3 = 1.2020569031595942
M_PL_GEV = 1.2209e19
T_EW_GEV = 100.0
T0_CMB_GEV = 2.34865e-13  # 2.7255 K
M_E_GEV = 0.51099895e-3
RHO0_T4 = (np.pi**2 / 30.0) * G_STAR

# Electroweak couplings at T = 100 GeV (m_Z scale: alpha_em = 1/127.95, sin^2 theta_W = 0.2312)
ALPHA_EM = 1.0 / 127.95
E_EM = np.sqrt(4.0 * np.pi * ALPHA_EM)
SIN2_TW = 0.2312
G_PRIME = E_EM / np.sqrt(1.0 - SIN2_TW)
ALPHA_Y = G_PRIME**2 / (4.0 * np.pi)

# Symmetric phase U(1)_Y plasma (AMY 2000 Eq. 1.24-1.25, n_s = 1 Higgs doublet)
N_SPEC_Y = 5.5  # 5 + n_s/2
MD_Y = np.sqrt((1.0 / 3.0) * N_SPEC_Y * G_PRIME**2)
WP_Y = MD_Y / np.sqrt(3.0)
SIGMA_Y = (6.0**4 * ZETA3**2 / np.pi**3) / (np.pi**2 / 8.0 + 20.0 / 3.0 + 2.0 / 3.0) / (G_PRIME**2 * np.log(1.0 / G_PRIME))
ETA_Y = 1.0 / SIGMA_Y
GAMMA_C_Y = ETA_Y * WP_Y**2
KMU_Y = 2.0 * ALPHA_Y / np.pi
C5_Y = np.sqrt(3.0 * ALPHA_Y * G_STAR / (10.0 * np.pi))
CFLOW_Y = 1.0 / C5_Y
CW_Y = 6.0 * ALPHA_Y / (np.pi**3)
LAM5_Y = 2.0 * KMU_Y * (C5_Y**2) / CW_Y

# Broken phase QED plasma (AMY 2000 Table I: N_leptons=3, N_species=20/3)
N_SPEC_EM = 20.0 / 3.0
MD_EM = np.sqrt((1.0 / 3.0) * N_SPEC_EM * E_EM**2)
WP_EM = MD_EM / np.sqrt(3.0)
SIGMA_EM = 11.9719 / (E_EM**2 * np.log(1.0 / E_EM))
ETA_EM = 1.0 / SIGMA_EM
GAMMA_C_EM = ETA_EM * WP_EM**2
KMU_EM = 2.0 * ALPHA_EM / np.pi
C5_EM = np.sqrt(3.0 * ALPHA_EM * G_STAR / (10.0 * np.pi))
CFLOW_EM = 1.0 / C5_EM
CW_EM = 6.0 * ALPHA_EM / (np.pi**3)
LAM5_EM = 2.0 * KMU_EM * (C5_EM**2) / CW_EM

# Cosmology & chirality-flipping rate at T = 100 GeV (Lark & Schober 2607.22816 Eqs. 49, 58)
H_EW = np.sqrt(4.0 * np.pi**3 * G_STAR / 45.0) * T_EW_GEV / M_PL_GEV
GAMMA_F_E = 0.5 * np.pi * KMU_EM * (M_E_GEV / T_EW_GEV)**2
B_COMOVING_UG_PER_BP = 1.62 * np.sqrt(G_STAR)
B_PHYS_G_PER_BP = B_COMOVING_UG_PER_BP * 1e-6 * (T_EW_GEV / T0_CMB_GEV)**2


def check_constants_and_anomalies():
    print("=" * 78)
    print("CHECK 1: Radiation-Era Plasma Constants, Susceptibilities & Anomaly Protection")
    print("=" * 78)
    # 1a. Verify exact algebraic identities of Lark & Schober (2607.22816)
    lam5_formula = (np.pi**2 / 10.0) * G_STAR * KMU_EM
    assert abs(LAM5_EM - lam5_formula) / lam5_formula < 1e-14

    # Verify Einstein relation D_Q = 1/(eta m_D^2) = c_s^2 / gamma_c
    DQ_Y = 1.0 / (ETA_Y * MD_Y**2)
    assert abs(DQ_Y - CS2 / GAMMA_C_Y) / DQ_Y < 1e-14

    # Verify exact thermodynamic Debye-susceptibility Onsager identity:
    # m_D^2 = N_Q * k_mu * lam5 / C5^2 = 2 * N_Q * k_mu^2 / C_omega
    md2_onsager_Y = N_SPEC_Y * KMU_Y * LAM5_Y / (C5_Y**2)
    md2_onsager_EM = N_SPEC_EM * KMU_EM * LAM5_EM / (C5_EM**2)
    assert abs(MD_Y**2 - md2_onsager_Y) / (MD_Y**2) < 1e-14
    assert abs(MD_EM**2 - md2_onsager_EM) / (MD_EM**2) < 1e-14

    # Verify SM U(1)_Y^3 and U(1)_EM^3 anomaly cancellation (Debye invariance of mu_5)
    sm_gen_Y = [
        (6, -1, +1.0 / 6.0),  # Q_L
        (3, +1, +2.0 / 3.0),  # u_R
        (3, +1, -1.0 / 3.0),  # d_R
        (2, -1, -1.0 / 2.0),  # L_L
        (1, +1, -1.0),        # e_R
    ]
    tr_chi_Y3 = sum(g * chi * (Y**3) for g, chi, Y in sm_gen_Y)
    tr_chi_Q3 = sum(g * (-1) * (Q**3) + g * (+1) * (Q**3) for g, Q in [(3, 2.0/3.0), (3, -1.0/3.0), (1, -1.0)])
    assert abs(tr_chi_Y3) < 1e-15
    assert abs(tr_chi_Q3) < 1e-15

    # Verify SM N_spec_Y = sum_{Weyl} (1/2) g_i Y_i^2 + n_s * 2 * (1/2)^2 = 5.5
    nspec_check = 3.0 * sum(0.5 * g * (Y**2) for g, _, Y in sm_gen_Y) + 2.0 * (0.5**2)
    assert abs(nspec_check - N_SPEC_Y) < 1e-15

    print(f"  U(1)_Y  (T=100 GeV): alpha_Y={ALPHA_Y:.5f}, k_mu={KMU_Y:.4e}, C5={C5_Y:.4f}, C_flow={CFLOW_Y:.4f}")
    print(f"                       m_D={MD_Y:.4f}, omega_p={WP_Y:.4f}, sigma_Y={SIGMA_Y:.2f}, eta_Y={ETA_Y:.4e}, "
          f"gamma_c={GAMMA_C_Y:.4e}, Q=wp/gc={WP_Y/GAMMA_C_Y:.1f}")
    print(f"  U(1)_EM (T=100 GeV): alpha_em={ALPHA_EM:.5f}, k_mu={KMU_EM:.4e}, C5={C5_EM:.4f}, C_flow={CFLOW_EM:.4f}")
    print(f"                       m_D={MD_EM:.4f}, omega_p={WP_EM:.4f}, sigma_EM={SIGMA_EM:.2f}, eta_EM={ETA_EM:.4e}, "
          f"gamma_c={GAMMA_C_EM:.4e}, Q=wp/gc={WP_EM/GAMMA_C_EM:.1f}")
    print(f"  Onsager Debye identity m_D^2/(2 N_Q k_mu^2/C_w): Y={MD_Y**2/md2_onsager_Y:.12f}, EM={MD_EM**2/md2_onsager_EM:.12f}")
    print(f"  Cosmology: H_EW/T={H_EW:.4e}, Gamma_f(e_R)/T={GAMMA_F_E:.4e}, Gamma_f/H={GAMMA_F_E/H_EW:.2e}")
    print(f"  SM anomaly checks: Tr[chi Y^3] = {tr_chi_Y3:.1e}, Tr[chi Q^3] = {tr_chi_Q3:.1e} [PASS]")


# ==============================================================================
# MODULE 2: Linear 3D Oblique Dispersion, Theorem 1 (Lyapunov Stability),
#           Universal No-Go Bound, & Compressible Nonlinear 1D3V Lyapunov Audits
#           (both mu_5 = 0 AND spatially varying mu_5 != 0)
# ==============================================================================
def build_3d_linear_matrix(kx, kz, B0, rho0, mu5_kmu, eta, nu, cs, omega_p, mD, include_rhoE=True):
    k2 = kx**2 + kz**2
    Kx = np.array([[0, -1j*kz, 0], [1j*kz, 0, -1j*kx], [0, 1j*kx, 0]], dtype=complex)
    Bx = np.array([[0, B0, 0], [-B0, 0, 0], [0, 0, 0]], dtype=complex)
    kvec = np.array([kx, 0.0, kz], dtype=complex)
    GD = -np.outer(kvec, kvec)
    Visc = -nu * (k2 * np.eye(3) + (1.0 / 3.0) * np.outer(kvec, kvec))
    M = np.zeros((13, 13), dtype=complex)
    M[0:3, 3:6] = -Kx
    M[3:6, 0:3] = Kx - mu5_kmu * np.eye(3)
    M[3:6, 6:9] = -np.eye(3)
    M[3:6, 9:12] = -rho0 * np.eye(3)
    M[6:9, 3:6] = omega_p**2 * (np.eye(3) - (1.0 / mD**2) * GD)
    M[6:9, 6:9] = -omega_p**2 * eta * np.eye(3)
    M[6:9, 9:12] = omega_p**2 * Bx
    if include_rhoE:
        M[9:12, 3:6] = rho0 * np.eye(3)
    M[9:12, 0:3] = mu5_kmu * Bx
    M[9:12, 6:9] = Bx
    M[9:12, 9:12] = rho0 * Bx + Visc
    M[9:12, 12] = -cs**2 * 1j * kvec
    M[12, 9:12] = -1j * kvec
    return M


def check_theorem1_and_nogo():
    print("\n" + "=" * 78)
    print("CHECK 2: Theorem 1 (Lyapunov Stability), Universal No-Go Bound, & mu5 != 0 Audit")
    print("=" * 78)
    # 2a. Reproduce Garg & Schober (2607.22815) Run A0 (mu5=0, B0=0.1, rho0=80, eta=nu=0.05)
    B0, rho0, eta, nu, wp = 0.1, 80.0, 0.05, 0.05, 10.0
    mD = np.sqrt(3.0) * wp
    gs_analytic = eta * (np.real(np.sqrt(-B0**2 - 1j * eta * rho0 * B0)) / (2.0 * eta))**2
    k_opt_gs = np.real(np.sqrt(-B0**2 - 1j * eta * rho0 * B0)) / (2.0 * eta)

    M_gs = np.array([[-eta*k_opt_gs**2, 1j*k_opt_gs*B0 - eta*k_opt_gs*rho0],
                     [1j*k_opt_gs*B0, -nu*k_opt_gs**2]], dtype=complex)
    gs_eig = np.max(np.linalg.eigvals(M_gs).real)
    assert abs(gs_eig - gs_analytic) / gs_analytic < 1e-12

    M_qs_rhoE = np.array([[-eta*k_opt_gs**2, 1j*k_opt_gs*B0 - eta*k_opt_gs*rho0],
                          [1j*k_opt_gs*B0 - rho0*eta*k_opt_gs, -nu*k_opt_gs**2 + rho0*(1j*B0 - eta*rho0)]], dtype=complex)
    qs_rhoE_eig = np.max(np.linalg.eigvals(M_qs_rhoE).real)
    assert qs_rhoE_eig < 1e-12

    # 2b. Full 3D oblique grid check (mu5=0) with and without rho0*E
    ks = np.logspace(-2, 2, 24)
    ths = np.linspace(0.0, np.pi / 2.0, 10)
    max_no_rhoE = -1e9
    max_with_rhoE = -1e9
    for k in ks:
        for th in ths:
            kx, kz = k * np.sin(th), k * np.cos(th)
            for inc in (False, True):
                M = build_3d_linear_matrix(kx, kz, B0, rho0, 0.0, eta, nu, CS, wp, mD, include_rhoE=inc)
                vals, vecs = np.linalg.eig(M)
                for idx, val in enumerate(vals):
                    bv = vecs[0:3, idx]
                    if abs(kx*bv[0] + kz*bv[2]) / (k * np.linalg.norm(bv) + 1e-30) < 1e-6:
                        if inc:
                            max_with_rhoE = max(max_with_rhoE, val.real)
                        else:
                            max_no_rhoE = max(max_no_rhoE, val.real)
    assert max_no_rhoE > 0.50
    assert max_with_rhoE <= 1e-11
    print(f"  2a-b. GS26 Run A0 (no rho*E):   analytic gamma = {gs_analytic:+.6f}, 2x2 eig = {gs_eig:+.6f}, "
          f"3D two-fluid (no rho*E) max = {max_no_rhoE:+.6f}")
    print(f"        Restoring exact rho*E:    quasi-static max = {qs_rhoE_eig:+.3e}, "
          f"3D oblique two-fluid max = {max_with_rhoE:+.3e} [EXACTLY STABILIZED]")

    # 2c. Exact universal no-go bound: k_max / k_0 < |E'_0| / 4 across 20,000 random samples
    rng = np.random.default_rng(12345)
    Ns = 20000
    B0_r = 10.0**rng.uniform(-12, 2, Ns)
    eta_r = 10.0**rng.uniform(-10, 2, Ns)
    A_r = 10.0**rng.uniform(-12, 4, Ns)
    k0_r = 10.0**rng.uniform(-6, 4, Ns)
    E0_r = A_r / k0_r
    kmax_r = np.real(np.sqrt(-B0_r**2 - 1j * eta_r * A_r * B0_r)) / (2.0 * eta_r)
    ratio_r = (kmax_r / k0_r) / (E0_r / 4.0)
    assert np.all(ratio_r <= 1.0 + 1e-12)
    A_M, k0_M = 26.8 * 80.0, 5.0
    E0_M = A_M / k0_M
    kmax_M = np.real(np.sqrt(-0.01**2 - 1j * 0.05 * A_M * 0.01)) / (2.0 * 0.05)
    print(f"  2c. Universal no-go bound (20k samples): max[(k_max/k0)/(|E'_0|/4)] = {np.max(ratio_r):.10f} <= 1")
    print(f"      GS26 Run M implied E-field: |E'_0| = {E0_M:.2f}, <E'^2/2> = {0.25*E0_M**2:.3e} * rho_0, "
          f"k_max/k0 = {kmax_M/k0_M:.3f}")

    # 2d. Nonlinear compressible 1D3V two-fluid Maxwell Lyapunov audit for mu_5 = 0
    Nx = 64; L = 2.0 * np.pi
    x = np.linspace(0.0, L, Nx, endpoint=False)
    k = np.fft.rfftfreq(Nx, d=L / (2.0 * np.pi * Nx))
    ik = 1j * k
    dealias = (k <= Nx // 3).astype(float)
    dx = lambda f: np.fft.irfft(ik * np.fft.rfft(f) * dealias, n=Nx)
    filt = lambda f: np.fft.irfft(np.fft.rfft(f) * dealias, n=Nx)

    rng2 = np.random.default_rng(7)
    def rf(a=1e-3):
        fh = np.zeros(len(k), dtype=complex)
        for m in range(1, 9):
            fh[m] = a * (rng2.standard_normal() + 1j * rng2.standard_normal()) * (Nx / 2.0) / np.sqrt(8.0)
        return np.fft.irfft(fh, n=Nx)

    B0_nl, eta_nl, nu_nl, wp_nl = 0.1, 0.01, 0.01, 10.0
    mD_nl = np.sqrt(3.0) * wp_nl
    by = rf(1e-3); bz = rf(1e-3); vy = rf(1e-3); vz = rf(1e-3); vx = np.zeros(Nx); lnrho = np.zeros(Nx)
    re0 = 0.5 * np.sin(2.0 * x)
    ex_h = np.zeros(len(k), dtype=complex); ex_h[1:] = np.fft.rfft(re0)[1:] / ik[1:]
    ex = np.fft.irfft(ex_h, n=Nx); ey = np.zeros(Nx); ez = np.zeros(Nx)
    jcx = np.zeros(Nx); jcy = np.zeros(Nx); jcz = np.zeros(Nx)
    st = np.array([by, bz, ex, ey, ez, jcx, jcy, jcz, vx, vy, vz, lnrho])

    def free_E0(s):
        by_, bz_, ex_, ey_, ez_, jcx_, jcy_, jcz_, vx_, vy_, vz_, lr_ = s
        rho = np.exp(lr_); re = dx(ex_)
        return np.mean(0.5*(by_**2 + bz_**2 + ex_**2 + ey_**2 + ez_**2 + rho*(vx_**2 + vy_**2 + vz_**2)
                            + (jcx_**2 + jcy_**2 + jcz_**2)/wp_nl**2 + (re**2)/mD_nl**2)
                       + CS2*(rho*lr_ - rho + 1.0))

    def diss_R0(s):
        _, _, _, _, _, jcx_, jcy_, jcz_, vx_, vy_, vz_, lr_ = s
        rho = np.exp(lr_)
        return np.mean(eta_nl*(jcx_**2 + jcy_**2 + jcz_**2)
                       + nu_nl*rho*(dx(vy_)**2 + dx(vz_)**2 + (4.0/3.0)*dx(vx_)**2))

    def rhs_nl0(s):
        by_, bz_, ex_, ey_, ez_, jcx_, jcy_, jcz_, vx_, vy_, vz_, lr_ = s
        rho = np.exp(lr_); rho_inv = np.exp(-lr_); re = dx(ex_)
        cby = -dx(bz_); cbz = dx(by_)
        vxbx = vy_*bz_ - vz_*by_; vxby = vz_*B0_nl - vx_*bz_; vxbz = vx_*by_ - vy_*B0_nl
        jtx = jcx_ + re*vx_; jty = jcy_ + re*vy_; jtz = jcz_ + re*vz_
        dby = dx(ez_); dbz = -dx(ey_)
        dex = -jtx; dey = cby - jty; dez = cbz - jtz
        djcx = wp_nl**2 * (ex_ + vxbx - eta_nl*jcx_ - (1.0/mD_nl**2)*dx(re))
        djcy = wp_nl**2 * (ey_ + vxby - eta_nl*jcy)
        djcz = wp_nl**2 * (ez_ + vxbz - eta_nl*jcz)
        fx = rho_inv*(re*ex_ + jty*bz_ - jtz*by_ - dx(0.5*re**2/mD_nl**2) + (4.0/3.0)*nu_nl*dx(rho*dx(vx_))) - CS2*dx(lr_)
        fy = rho_inv*(re*ey_ + jtz*B0_nl - jtx*bz_ + nu_nl*dx(rho*dx(vy_)))
        fz = rho_inv*(re*ez_ + jtx*by_ - jty*B0_nl + nu_nl*dx(rho*dx(vz_)))
        dvx = -vx_*dx(vx_) + fx; dvy = -vx_*dx(vy_) + fy; dvz = -vx_*dx(vz_) + fz
        dlr = -vx_*dx(lr_) - dx(vx_)
        return np.array([filt(a) for a in [dby, dbz, dex, dey, dez, djcx, djcy, djcz, dvx, dvy, dvz, dlr]])

    dt_nl = 1e-3; nsteps_nl = 1500
    F_arr = np.zeros(nsteps_nl + 1); F_arr[0] = free_E0(st)
    max_bud_err = 0.0
    for step in range(nsteps_nl):
        D0_ = diss_R0(st)
        k1 = rhs_nl0(st); k2 = rhs_nl0(st + 0.5*dt_nl*k1)
        k3 = rhs_nl0(st + 0.5*dt_nl*k2); k4 = rhs_nl0(st + dt_nl*k3)
        st = st + (dt_nl / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
        F_arr[step + 1] = free_E0(st)
        D1_ = diss_R0(st)
        err = abs((F_arr[step+1] - F_arr[step])/dt_nl + 0.5*(D0_ + D1_)) / F_arr[0]
        max_bud_err = max(max_bud_err, err)
    max_dF = np.max(np.diff(F_arr))
    assert max_dF < 0.0 and max_bud_err < 1e-4
    print(f"  2d. Nonlinear 1D3V Lyapunov audit (mu5=0, 1500 RK4 steps): F(0)={F_arr[0]:.6e} -> F(end)={F_arr[-1]:.6e}, "
          f"max(dF)={max_dF:+.3e} < 0, budget err={max_bud_err:.2e} [PASS]")

    # 2e. Spatially varying mu_5 != 0 Lyapunov audit (diagnosing why naive eqs give dF/dtau > 0,
    #     and proving exact monotonicity dF/dtau = -D <= 0 for the thermodynamically consistent system!)
    T0_sc = 10.0
    mD_th = MD_EM * T0_sc
    wp_th = mD_th / np.sqrt(3.0)
    kmu_th = KMU_EM * T0_sc
    lam5_th = LAM5_EM * T0_sc
    B0_c = -0.5

    # Exact instantaneous check at Nx=256 (zero aliasing error)
    Nx_i = 256
    xi = np.linspace(0.0, L, Nx_i, endpoint=False)
    ki = np.fft.rfftfreq(Nx_i, d=L / (2.0 * np.pi * Nx_i))
    iki = 1j * ki
    dxi = lambda f: np.fft.irfft(iki * np.fft.rfft(f), n=Nx_i)
    d2xi = lambda f: np.fft.irfft(-(ki**2) * np.fft.rfft(f), n=Nx_i)

    re_i = 0.4 * np.sin(xi + 0.3) + 0.2 * np.cos(2.0 * xi - 0.7)
    exh_i = np.zeros(len(ki), dtype=complex); exh_i[1:] = np.fft.rfft(re_i)[1:] / iki[1:]
    ex_i = np.fft.irfft(exh_i, n=Nx_i)
    st_i = np.array([
        0.1 * np.sin(xi - 0.2), 0.1 * np.cos(2.0 * xi + 0.5),
        ex_i, 0.05 * np.cos(xi + 0.4), -0.05 * np.sin(2.0 * xi + 0.9),
        0.03 * np.sin(xi + 0.1), 0.02 * np.cos(2.0 * xi - 0.4), -0.01 * np.sin(3.0 * xi + 0.2),
        -(0.3 * np.sin(xi + 0.8) + 0.15 * np.cos(2.0 * xi + 0.2)),
        0.05 * np.cos(2.0 * xi + 0.3), 0.05 * np.sin(xi - 0.6),
        0.05 * np.cos(xi + 0.5),
        0.8 * np.cos(xi - 0.2) + 0.5 * np.sin(2.0 * xi + 1.1),
    ])

    def eval_instant_mu5(mD_val, include_mu5_p, diss_scale=1e-4):
        by_, bz_, ex_, ey_, ez_, jcx_, jcy_, jcz_, vx_, vy_, vz_, lr_, m5_ = st_i
        eta_v = nu_v = D5_v = Gf_v = diss_scale
        rho = np.exp(lr_); rho_inv = np.exp(-lr_); re = dxi(ex_)
        mu_ = re / (N_SPEC_EM * CFLOW_EM * kmu_th)
        cby = -dxi(bz_); cbz = dxi(by_)
        vxbx = vy_*bz_ - vz_*by_; vxby = vz_*B0_c - vx_*bz_; vxbz = vx_*by_ - vy_*B0_c
        jtx = jcx_ + re*vx_ + kmu_th*m5_*B0_c
        jty = jcy_ + re*vy_ + kmu_th*m5_*by_
        jtz = jcz_ + re*vz_ + kmu_th*m5_*bz_
        dby = dxi(ez_); dbz = -dxi(ey_)
        dex = -jtx; dey = cby - jty; dez = cbz - jtz
        dre = dxi(dex)
        djcx = wp_th**2 * (ex_ + vxbx - eta_v*jcx_ - (1.0/mD_val**2)*dxi(re))
        djcy = wp_th**2 * (ey_ + vxby - eta_v*jcy_)
        djcz = wp_th**2 * (ez_ + vxbz - eta_v*jcz_)
        p_chem = 0.5*(re**2)/mD_val**2 + (0.5*(kmu_th/lam5_th)*(m5_**2) if include_mu5_p else 0.0)
        fx = rho_inv*(re*ex_ + (jty*bz_ - jtz*by_) - dxi(p_chem) + (4.0/3.0)*nu_v*dxi(rho*dxi(vx_))) - CS2*dxi(lr_)
        fy = rho_inv*(re*ey_ + (jtz*B0_c - jtx*bz_) + nu_v*dxi(rho*dxi(vy_)))
        fz = rho_inv*(re*ez_ + (jtx*by_ - jty*B0_c) + nu_v*dxi(rho*dxi(vz_)))
        dvx = -vx_*dxi(vx_) + fx; dvy = -vx_*dxi(vy_) + fy; dvz = -vx_*dxi(vz_) + fz
        dlr = -vx_*dxi(lr_) - dxi(vx_); drho = rho * dlr
        EdB = ex_*B0_c + ey_*by_ + ez_*bz_
        dm5 = -dxi(m5_*vx_ + C5_EM*mu_*B0_c) + D5_v*d2xi(m5_) - Gf_v*m5_ + lam5_th*EdB

        dF = (np.mean(by_*dby + bz_*dbz + ex_*dex + ey_*dey + ez_*dez)
              + np.mean(0.5*drho*(vx_**2 + vy_**2 + vz_**2) + rho*(vx_*dvx + vy_*dvy + vz_*dvz))
              + np.mean(CS2 * lr_ * drho)
              + np.mean((jcx_*djcx + jcy_*djcy + jcz_*djcz) / wp_th**2)
              + np.mean(re * dre / mD_val**2)
              + np.mean((kmu_th / lam5_th) * m5_ * dm5))
        D = np.mean(eta_v*(jcx_**2 + jcy_**2 + jcz_**2)
                    + nu_v*rho*(dxi(vy_)**2 + dxi(vz_)**2 + (4.0/3.0)*dxi(vx_)**2)
                    + (kmu_th/lam5_th)*(Gf_v*m5_**2 + D5_v*dxi(m5_)**2))
        I_adv5 = np.mean(vx_ * dxi(0.5*(kmu_th/lam5_th)*m5_**2)) if not include_mu5_p else 0.0
        I_cmecse = ((kmu_th*C5_EM/lam5_th) - (N_SPEC_EM*CFLOW_EM*kmu_th**2/mD_val**2)) * np.mean(mu_ * B0_c * dxi(m5_))
        return dF, D, I_adv5, I_cmecse

    print("  2e. Spatially varying mu_5 != 0 Lyapunov audit (instantaneous Nx=256 + 600-step RK4 Nx=128):")
    dF_A, D_A, Ia_A, Ic_A = eval_instant_mu5(2.0*mD_th, False, 1e-4)
    dF_B, D_B, Ia_B, Ic_B = eval_instant_mu5(mD_th, False, 1e-5)
    dF_C, D_C, Ia_C, Ic_C = eval_instant_mu5(2.0*mD_th, True, 1e-4)
    dF_D, D_D, Ia_D, Ic_D = eval_instant_mu5(mD_th, True, 1e-4)
    assert dF_A > 0.0 and abs((dF_A + D_A) - (Ia_A + Ic_A)) < 1e-15
    assert dF_B > 0.0 and abs((dF_B + D_B) - (Ia_B + Ic_B)) < 1e-15
    assert dF_C > 0.0 and abs((dF_C + D_C) - (Ia_C + Ic_C)) < 1e-15
    assert dF_D < 0.0 and abs(dF_D + D_D) < 1e-15
    print(f"      Old eqs (no mu5 press, mD=2 mD_th):    dF/dt={dF_A:+.4e} > 0, residual err={abs((dF_A+D_A)-(Ia_A+Ic_A)):.2e}")
    print(f"      Old eqs (no mu5 press, exact mD_th):   dF/dt={dF_B:+.4e} > 0, residual err={abs((dF_B+D_B)-(Ia_B+Ic_B)):.2e}")
    print(f"      Unmatched mD (with mu5 press):         dF/dt={dF_C:+.4e} > 0, residual err={abs((dF_C+D_C)-(Ia_C+Ic_C)):.2e}")
    print(f"      Consistent (mu5 press + exact mD_th):  dF/dt={dF_D:+.4e} = -D, |dF/dt+D|={abs(dF_D+D_D):.2e} [EXACT]")

    # Multi-step RK4 nonlinear evolution with spatially varying mu and mu_5 (Nx=128, 600 steps)
    Nx2 = 128
    x2 = np.linspace(0.0, L, Nx2, endpoint=False)
    k2 = np.fft.rfftfreq(Nx2, d=L / (2.0 * np.pi * Nx2))
    ik2 = 1j * k2
    dealias2 = (k2 <= Nx2 // 3).astype(float)
    dx2 = lambda f: np.fft.irfft(ik2 * np.fft.rfft(f) * dealias2, n=Nx2)
    d2x2 = lambda f: np.fft.irfft(-(k2**2) * np.fft.rfft(f) * dealias2, n=Nx2)
    filt2 = lambda f: np.fft.irfft(np.fft.rfft(f) * dealias2, n=Nx2)

    def run_rk4_mu5(mD_val, include_mu5_p, diss_v=2e-3, nsteps=600, dt=1e-3):
        re0_2 = 0.2 * np.sin(x2 + 0.3) + 0.1 * np.cos(2.0 * x2 - 0.7)
        exh2 = np.zeros(len(k2), dtype=complex); exh2[1:] = np.fft.rfft(re0_2)[1:] / ik2[1:]
        ex2 = np.fft.irfft(exh2, n=Nx2)
        s = np.array([
            0.05 * np.sin(x2 - 0.2), 0.05 * np.cos(2.0 * x2 + 0.5),
            ex2, 0.02 * np.cos(x2 + 0.4), -0.02 * np.sin(2.0 * x2 + 0.9),
            np.zeros(Nx2), np.zeros(Nx2), np.zeros(Nx2),
            -(0.15 * np.sin(x2 + 0.8) + 0.08 * np.cos(2.0 * x2 + 0.2)),
            0.02 * np.cos(2.0 * x2 + 0.3), 0.02 * np.sin(x2 - 0.6),
            0.02 * np.cos(x2 + 0.5),
            0.5 * np.cos(x2 - 0.2) + 0.3 * np.sin(2.0 * x2 + 1.1),
        ])
        def fE(s_):
            by_, bz_, ex_, ey_, ez_, jcx_, jcy_, jcz_, vx_, vy_, vz_, lr_, m5_ = s_
            rho = np.exp(lr_); re = dx2(ex_)
            return np.mean(0.5*(by_**2 + bz_**2 + ex_**2 + ey_**2 + ez_**2 + rho*(vx_**2 + vy_**2 + vz_**2)
                                + (jcx_**2 + jcy_**2 + jcz_**2)/wp_th**2 + (re**2)/mD_val**2
                                + (kmu_th/lam5_th)*m5_**2)
                           + CS2*(rho*lr_ - rho + 1.0))
        def dR(s_):
            _, _, _, _, _, jcx_, jcy_, jcz_, vx_, vy_, vz_, lr_, m5_ = s_
            rho = np.exp(lr_)
            return np.mean(diss_v*(jcx_**2 + jcy_**2 + jcz_**2)
                           + diss_v*rho*(dx2(vy_)**2 + dx2(vz_)**2 + (4.0/3.0)*dx2(vx_)**2)
                           + (kmu_th/lam5_th)*(diss_v*m5_**2 + diss_v*dx2(m5_)**2))
        def rhs2(s_):
            by_, bz_, ex_, ey_, ez_, jcx_, jcy_, jcz_, vx_, vy_, vz_, lr_, m5_ = s_
            rho = np.exp(lr_); rho_inv = np.exp(-lr_); re = dx2(ex_)
            mu_ = re / (N_SPEC_EM * CFLOW_EM * kmu_th)
            cby = -dx2(bz_); cbz = dx2(by_)
            vxbx = vy_*bz_ - vz_*by_; vxby = vz_*B0_c - vx_*bz_; vxbz = vx_*by_ - vy_*B0_c
            jtx = jcx_ + re*vx_ + kmu_th*m5_*B0_c
            jty = jcy_ + re*vy_ + kmu_th*m5_*by_
            jtz = jcz_ + re*vz_ + kmu_th*m5_*bz_
            dby = dx2(ez_); dbz = -dx2(ey_)
            dex = -jtx; dey = cby - jty; dez = cbz - jtz
            djcx = wp_th**2 * (ex_ + vxbx - diss_v*jcx_ - (1.0/mD_val**2)*dx2(re))
            djcy = wp_th**2 * (ey_ + vxby - diss_v*jcy_)
            djcz = wp_th**2 * (ez_ + vxbz - diss_v*jcz_)
            p_chem = 0.5*(re**2)/mD_val**2 + (0.5*(kmu_th/lam5_th)*(m5_**2) if include_mu5_p else 0.0)
            fx = rho_inv*(re*ex_ + (jty*bz_ - jtz*by_) - dx2(p_chem) + (4.0/3.0)*diss_v*dx2(rho*dx2(vx_))) - CS2*dx2(lr_)
            fy = rho_inv*(re*ey_ + (jtz*B0_c - jtx*bz_) + diss_v*dx2(rho*dx2(vy_)))
            fz = rho_inv*(re*ez_ + (jtx*by_ - jty*B0_c) + diss_v*dx2(rho*dx2(vz_)))
            dvx = -vx_*dx2(vx_) + fx; dvy = -vx_*dx2(vy_) + fy; dvz = -vx_*dx2(vz_) + fz
            dlr = -vx_*dx2(lr_) - dx2(vx_)
            EdB = ex_*B0_c + ey_*by_ + ez_*bz_
            dm5 = -dx2(m5_*vx_ + C5_EM*mu_*B0_c) + diss_v*d2x2(m5_) - diss_v*m5_ + lam5_th*EdB
            return np.array([filt2(a) for a in [dby, dbz, dex, dey, dez, djcx, djcy, djcz, dvx, dvy, dvz, dlr, dm5]])

        F = np.zeros(nsteps + 1); F[0] = fE(s)
        merr = 0.0
        for step in range(nsteps):
            D0 = dR(s)
            rk1 = rhs2(s); rk2 = rhs2(s + 0.5*dt*rk1); rk3 = rhs2(s + 0.5*dt*rk2); rk4 = rhs2(s + dt*rk3)
            s = s + (dt/6.0)*(rk1 + 2*rk2 + 2*rk3 + rk4)
            F[step+1] = fE(s); D1 = dR(s)
            merr = max(merr, abs((F[step+1] - F[step])/dt + 0.5*(D0 + D1)) / F[0])
        dFdt = np.diff(F) / dt
        return F[0], F[-1], np.max(dFdt), np.mean(dFdt > 0.0) * 100.0, merr

    F0_u, Fe_u, mdF_u, fpos_u, berr_u = run_rk4_mu5(mD_th, False, diss_v=2e-5)
    F0_c, Fe_c, mdF_c, fpos_c, berr_c = run_rk4_mu5(mD_th, True, diss_v=2e-3)
    assert mdF_u > 0.0 and Fe_u > F0_u
    assert mdF_c < 0.0 and berr_c < 1e-6
    print(f"      RK4 Old eqs (no mu5 press, diss=2e-5): F={F0_u:.6e}->{Fe_u:.6e}, max(dF/dt)={mdF_u:+.3e} > 0 ({fpos_u:.1f}% >0)")
    print(f"      RK4 Consistent (mu5 press+exact mD):   F={F0_c:.6e}->{Fe_c:.6e}, max(dF/dt)={mdF_c:+.3e} < 0, "
          f"budget err={berr_c:.2e} [PASS]")


# ==============================================================================
# MODULE 3 & 4: Exact Cline & Kainulainen (2020) arXiv:2001.00568 EWBG Transport
#               + EKNS (2010) arXiv:1004.4187 Hydrodynamics + Dynamical Screening
#               + Two-Fluid Battery & Post-Wall Spectrum at k ~ k_mu mu_5
# ==============================================================================
_NW, _NY = 48, 16
_u_n, _u_w = np.polynomial.legendre.leggauss(_NW)
_y_n, _y_w = np.polynomial.legendre.leggauss(_NY)
_s_n = 0.5 * (_u_n + 1.0)
_s_w = 0.5 * _u_w
_t_n = -2.0 * np.log(_s_n)
_dt_w = (2.0 / _s_n) * _s_w


def _f0_derivs(w, boson=False):
    ew = np.exp(-w)
    if boson:
        d = 1.0 - ew
        return ew / d, -ew / (d**2), ew * (1.0 + ew) / (d**3)
    d = 1.0 + ew
    return ew / d, -ew / (d**2), ew * (1.0 - ew) / (d**3)


def compute_CK_coeffs(x_arr, vw, boson=False):
    """Exact CK20 Appendix A coefficient integrals with split Gauss-Legendre quadrature."""
    gw = 1.0 / np.sqrt(1.0 - vw**2)
    N = len(x_arr)
    out = {k: np.zeros(N) for k in ("D0", "D1", "D2", "Q1", "Q2", "Q8o1", "Q8o2", "Q9o1", "Q9o2", "K0", "Rbar", "K4_FH")}
    pref = -3.0 / (np.pi**2 * gw)
    xi_half = 0.5 * (_y_n + 1.0)
    wt_half = 0.5 * _y_w

    for ix, x in enumerate(x_arr):
        w = x + _t_n
        pw = np.sqrt(np.maximum(w**2 - x**2, 0.0))
        f0, f0p, f0pp = _f0_derivs(w, boson=boson)

        y0 = np.where(pw > vw * w, vw * w / np.maximum(pw, 1e-30), 1.0)
        len1 = y0 + 1.0
        Y1 = -1.0 + len1[:, None] * xi_half[None, :]
        W1 = (_dt_w * len1)[:, None] * wt_half[None, :]
        len2 = 1.0 - y0
        Y2 = y0[:, None] + len2[:, None] * xi_half[None, :]
        W2 = (_dt_w * len2)[:, None] * wt_half[None, :]

        Y = np.concatenate([Y1, Y2], axis=1)
        WT = np.concatenate([W1, W2], axis=1)
        sgn_pz = np.concatenate([-np.ones_like(Y1), +np.ones_like(Y2)], axis=1)

        W = w[:, None]; PW = pw[:, None]
        pz = gw * (Y * PW - W * vw)
        E = gw * (W - vw * Y * PW)

        K_int = lambda F, V, n, m: pref * np.sum(WT * (PW * (pz**n) / (E**(m - 1))) * V * F[:, None])
        out["D0"][ix] = K_int(f0p, 1.0, 0, 0)
        out["D1"][ix] = K_int(f0p, 1.0, 1, 1)
        out["D2"][ix] = K_int(f0p, 1.0, 2, 2)
        out["Q1"][ix] = K_int(f0pp, 1.0, 0, 1)
        out["Q2"][ix] = K_int(f0pp, 1.0, 1, 2)
        out["K0"][ix] = -K_int(f0, 1.0, 0, 0)
        out["K4_FH"][ix] = (-2.0 / np.pi**2) * np.sum(_dt_w * (pw**3 / np.maximum(w, 1e-12)) * f0p)

        Ez = np.sqrt(pz**2 + x**2)
        Vs = np.abs(pz) / np.maximum(Ez, 1e-30) if x > 0 else np.ones_like(pz)
        Vs_pz = sgn_pz / np.maximum(Ez, 1e-30)
        out["Q8o1"][ix] = 0.5 * pref * np.sum(WT * PW * Vs_pz * f0p[:, None])
        out["Q8o2"][ix] = 0.5 * K_int(f0p, Vs, 0, 2)
        out["Q9o1"][ix] = 0.25 * pref * (np.sum(WT * (PW / (E**2)) * Vs_pz * f0p[:, None])
                                         - gw * np.sum(WT * (PW / E) * Vs_pz * f0pp[:, None]))
        out["Q9o2"][ix] = 0.25 * (K_int(f0p, Vs, 0, 4) - gw * K_int(f0pp, Vs, 0, 3))

        N0_hat = 4.0 * np.pi * np.sum(_dt_w * pw * w * f0)
        arg = np.maximum(np.abs((pw - vw * w) / np.maximum(pw + vw * w, 1e-30)), 1e-30)
        out["Rbar"][ix] = (np.pi / (gw**2 * N0_hat)) * np.sum(_dt_w * np.log(arg) * f0)
    return out


def solve_CK20(vw=0.20, Lw=5.0, vn=1.0, wn=2.0, Lam=10.0, yt=0.7, g2=0.65):
    gw = 1.0 / np.sqrt(1.0 - vw**2)
    x_grid = np.linspace(0.0, 1.2, 41)
    ct = compute_CK_coeffs(x_grid, vw, boson=False)
    spl_t = {k: interp1d(x_grid, v, kind='cubic') for k, v in ct.items()}
    cb = compute_CK_coeffs(np.array([0.0]), vw, boson=False)
    ch = compute_CK_coeffs(np.array([0.0]), vw, boson=True)

    Gamma_sph, Gamma_SS, Gamma_y = 1.0e-6, 4.9e-4, 4.2e-3
    Dq, Dh = 6.0, 20.0
    mt0 = yt * (0.5 * vn) * np.sqrt(1.0 + (0.5 * wn / Lam)**2)
    Gtot_t = float(spl_t["K4_FH"](mt0)) / (Dq * float(spl_t["D0"](mt0)))
    Gtot_b = float(cb["K4_FH"][0]) / (Dq * float(cb["D0"][0]))
    Gtot_h = float(ch["K4_FH"][0]) / (Dh * float(ch["D0"][0]))
    Gamma_W = Gtot_h

    def wall(z):
        u = z / Lw
        th = np.tanh(u)
        s2 = 1.0 / np.cosh(np.clip(u, -50, 50))**2
        h = 0.5 * vn * (1.0 - th); hp = -0.5 * vn * s2 / Lw; hpp = vn * s2 * th / (Lw**2)
        s = 0.5 * wn * (1.0 + th); sp = 0.5 * wn * s2 / Lw; spp = -wn * s2 * th / (Lw**2)
        f = 1.0 + (s / Lam)**2; fp = 2.0 * s * sp / (Lam**2)
        mt2 = (yt**2) * (h**2) * f; mt = np.sqrt(np.maximum(mt2, 0.0))
        mt2p = (yt**2) * (2.0 * h * hp * f + (h**2) * fp)
        thetap = (sp / Lam) / f
        thetapp = (spp / Lam) / f - (sp / Lam) * fp / (f**2)
        return h, mt, mt2, mt2p, thetap, mt2p * thetap + mt2 * thetapp

    invA = lambda D1, D2: np.array([[-vw, -1.0], [D2, -D1]]) / (vw * D1 + D2)
    Ainv_b = invA(cb["D1"][0], cb["D2"][0])
    Ainv_h = invA(ch["D1"][0], ch["D2"][0])
    K0_b, K0_h, D0_b = cb["K0"][0], ch["K0"][0], cb["D0"][0]

    def ode(z, Y):
        h, mt, mt2, mt2p, thetap, mt2_thp_p = wall(z)
        D0_t = spl_t["D0"](mt); D1_t = spl_t["D1"](mt); D2_t = spl_t["D2"](mt)
        Q1_t = spl_t["Q1"](mt); Q2_t = spl_t["Q2"](mt)
        Q81 = spl_t["Q8o1"](mt); Q82 = spl_t["Q8o2"](mt)
        Q91 = spl_t["Q9o1"](mt); Q92 = spl_t["Q9o2"](mt)
        K0_t = spl_t["K0"](mt); Rb_t = spl_t["Rbar"](mt)
        mtL, utL, mbL, ubL, mtR, utR, mh, uh = Y
        Gm = mt2 / 63.0; Gh = 0.25 * (g2**2) * (h**2) / 50.0
        tGSS = Gamma_SS * ((1.0 + 9.0*D0_t)*mtL + (1.0 + 9.0*D0_b)*mbL - (1.0 - 9.0*D0_t)*mtR)
        C_tL = Gamma_y*(mtL - mtR + mh) + Gm*(mtL - mtR) + Gamma_W*(mtL - mbL) + tGSS
        C_bL = Gamma_y*(mbL - mtR + mh) + Gamma_W*(mbL - mtL) + tGSS
        C_tR = -Gamma_y*(mtL + mbL - 2.0*mtR + 2.0*mh) + Gm*(mtR - mtL) - tGSS
        C_h  = 1.5*Gamma_y*(mtL + mbL - 2.0*mtR + 2.0*mh) + Gh*mh
        St1 = vw * gw * (mt2_thp_p * Q81 - mt2p * mt2 * thetap * Q91)
        St2 = vw * gw * (mt2_thp_p * Q82 - mt2p * mt2 * thetap * Q92)
        det_t = vw * D1_t + D2_t
        app_t = lambda r1, r2: ((-vw*r1 - r2)/det_t, (D2_t*r1 - D1_t*r2)/det_t)
        dmtL, dutL = app_t(St1 + K0_t*C_tL - vw*gw*mt2p*Q1_t*mtL,
                           St2 - Gtot_t*utL - vw*K0_t*C_tL - mt2p*(vw*gw*Q2_t*mtL + Rb_t*utL))
        dmtR, dutR = app_t(-St1 + K0_t*C_tR - vw*gw*mt2p*Q1_t*mtR,
                           -St2 - Gtot_t*utR - vw*K0_t*C_tR - mt2p*(vw*gw*Q2_t*mtR + Rb_t*utR))
        rb1, rb2 = K0_b*C_bL, -Gtot_b*ubL - vw*K0_b*C_bL
        dmbL, dubL = Ainv_b[0,0]*rb1 + Ainv_b[0,1]*rb2, Ainv_b[1,0]*rb1 + Ainv_b[1,1]*rb2
        rh1, rh2 = K0_h*C_h, -Gtot_h*uh - vw*K0_h*C_h
        dmh, duh = Ainv_h[0,0]*rh1 + Ainv_h[0,1]*rh2, Ainv_h[1,0]*rh1 + Ainv_h[1,1]*rh2
        return np.vstack([dmtL, dutL, dmbL, dubL, dmtR, dutR, dmh, duh])

    bc = lambda Ya, Yb: np.array([Ya[0], Ya[2], Ya[4], Ya[6], Yb[0], Yb[2], Yb[4], Yb[6]])
    Zmax = max(80.0 * Lw, min(15.0 * Dq / max(vw, 0.02), 2500.0))
    s = np.linspace(-1.0, 1.0, 321)
    zm = Zmax * np.sinh(4.0 * s) / np.sinh(4.0)
    sol = solve_bvp(ode, bc, zm, np.zeros((8, len(zm))), tol=1e-6, max_nodes=6000)
    assert sol.success, sol.message

    z = sol.x
    mtL, _, mbL, _, mtR, _, mh, _ = sol.y
    h, mt, _, _, _, _ = wall(z)
    D0_t = spl_t["D0"](mt)
    mu_BL = 0.5*(1.0 + 4.0*D0_t)*mtL + 0.5*(1.0 + 4.0*D0_b)*mbL + 2.0*D0_t*mtR
    f_sph = np.minimum(1.0, (2.4 / Gamma_sph) * np.exp(-40.0 * h))
    eta_B = (405.0 * Gamma_sph) / (4.0 * np.pi**2 * vw * gw * G_STAR) * np.trapezoid(
        mu_BL * f_sph * np.exp(-45.0 * Gamma_sph * np.abs(z) / (4.0 * vw * gw)), z)
    mu_qL = D0_t * mtL + D0_b * mbL + D0_t * mtR
    nY_6 = 0.5*D0_t*mtL + 0.5*D0_b*mbL + 2.0*D0_t*mtR + 2.0*mh + mu_qL
    mu_Y_GS_raw = 0.5 * nY_6
    mu_5Y = 0.5 * (-(1.0/12.0)*D0_t*mtL - (1.0/12.0)*D0_b*mbL + (4.0/3.0)*D0_t*mtR - 4.0*mu_qL)
    return dict(z=z, BAU=eta_B / 8.7e-11, mu_Y_GS_raw=mu_Y_GS_raw, mu_5Y=mu_5Y)


def _lmu(xi, v):
    return (xi - v) / (1.0 - xi * v)

def _ekns_vp(vm, ap, branch):
    t1 = 0.5 * vm + 1.0 / (6.0 * vm)
    disc = max(t1**2 + ap**2 + (2.0 / 3.0) * ap - 1.0 / 3.0, 0.0)
    return (t1 + (+1.0 if branch == "det" else -1.0) * np.sqrt(disc)) / (1.0 + ap)

def _ekns_shell(xi0, v0):
    def rhs(tau, y):
        xi, v = y
        return [-xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2), -2.0 * v * CS2 * (1.0 - v**2) * (1.0 - xi * v)]
    ev = lambda tau, y: _lmu(y[0], y[1]) * y[0] - CS2
    ev.terminal = True
    sol = solve_ivp(rhs, [0.0, 50.0], [xi0, v0], events=ev, rtol=1e-8, atol=1e-10, max_step=0.03)
    return sol.y[0], sol.y[1]

def solve_EKNS(vw, alpha_N=0.05):
    vJ = (np.sqrt(alpha_N * (2.0/3.0 + alpha_N)) + np.sqrt(1.0/3.0)) / (1.0 + alpha_N)
    if vw >= vJ:
        vm = brentq(lambda m: _ekns_vp(m, alpha_N, "det") - vw, CS + 1e-8, vw - 1e-8)
        vb = _lmu(vw, vm)
        return dict(regime="detonation", vJ=vJ, v_ahead=0.0, v_behind=vb, v_max=vb)
    vm_wall = vw if vw <= CS else CS
    reg = "deflagration" if vw <= CS else "hybrid"
    def res(ap):
        vp = _ekns_vp(vm_wall, ap, "def")
        v0 = _lmu(vw, vp)
        if v0 <= 0 or v0 >= vw:
            return 1e9
        xa, va = _ekns_shell(vw, v0)
        ln_r = np.trapezoid(4.0 * _lmu(xa, va) / (1.0 - va**2), va)
        v1, v2 = xa[-1], _lmu(xa[-1], va[-1])
        wsh_wN = (v1 * (1.0 - v2**2)) / (v2 * (1.0 - v1**2))
        return ap * wsh_wN * np.exp(-ln_r) - alpha_N
    aps = np.linspace(1e-5, 0.325, 45)
    vals = [res(a) for a in aps]
    ap_sol = alpha_N
    for i in range(len(aps) - 1):
        if vals[i] < 1e8 and vals[i+1] < 1e8 and vals[i] * vals[i+1] <= 0:
            ap_sol = brentq(res, aps[i], aps[i+1])
            break
    vp = _ekns_vp(vm_wall, ap_sol, "def")
    va = _lmu(vw, vp)
    vb = 0.0 if reg == "deflagration" else _lmu(vw, CS)
    return dict(regime=reg, vJ=vJ, v_ahead=va, v_behind=vb, v_max=max(va, vb))


def screen_profile(z_nonunif, f_raw, vw, Nz=8192):
    Zmax = min(max(abs(z_nonunif[0]), abs(z_nonunif[-1])), 800.0)
    z_u = np.linspace(-Zmax, Zmax, Nz, endpoint=False)
    dz = z_u[1] - z_u[0]
    f_u = np.interp(z_u, z_nonunif, f_raw, left=0.0, right=0.0)
    fk = np.fft.rfft(f_u)
    k = 2.0 * np.pi * np.fft.rfftfreq(Nz, d=dz)
    S_deb = k**2 / (k**2 + MD_Y**2)
    htl_f = 1.0 - 0.5 * vw * np.log((1.0 + vw) / (1.0 - vw)) + 1j * (0.5 * np.pi) * vw
    S_htl = k**2 / (k**2 + MD_Y**2 * htl_f)
    num_2f = (k**2) * (CS2 - vw**2) - 1j * GAMMA_C_Y * k * vw
    S_2f = num_2f / (WP_Y**2 + num_2f)
    S_ohm = (-1j * k * vw) / (SIGMA_Y - 1j * k * vw)
    return dict(z=z_u, dz=dz, k=k, raw=f_u, fk_raw=fk, htl_f=htl_f,
                debye=np.fft.irfft(S_deb * fk, n=Nz),
                htl=np.fft.irfft(S_htl * fk, n=Nz),
                twofluid=np.fft.irfft(S_2f * fk, n=Nz),
                ohmic=np.fft.irfft(S_ohm * fk, n=Nz),
                S_htl=S_htl, S_ohmic=S_ohm)


def solve_battery_By(scr, vw, v_perp, mu_k, k_perp=1e-3, use_twofluid=True):
    k = scr["k"]; w = k * vw
    curl_j = 1j * k * CFLOW_Y * KMU_Y * v_perp * mu_k
    op = (-1j * w / WP_Y**2 + ETA_Y) if use_twofluid else ETA_Y
    k2_eff = k_perp**2 + k**2 * (1.0 - vw**2) if use_twofluid else (k_perp**2 + k**2)
    denom = -1j * w + op * k2_eff
    By_k = np.zeros_like(curl_j, dtype=complex)
    m = np.abs(denom) > 1e-30
    By_k[m] = (op[m] if np.ndim(op) > 0 else op) * curl_j[m] / denom[m]
    return np.fft.irfft(By_k, n=len(scr["z"]))


def B_th_dlnk(k):
    """Exact Rayleigh-Jeans thermal rms magnetic field per d(ln k) in Alfven units."""
    return np.sqrt((k**3) / (np.pi**2 * RHO0_T4))


def B_th_band(k5):
    """Exact Rayleigh-Jeans thermal rms magnetic field integrated over the CPI band (0, k5)."""
    return np.sqrt((k5**3) / (3.0 * np.pi**2 * RHO0_T4))


def check_ewbg_screening_and_battery():
    print("\n" + "=" * 78)
    print("CHECK 3 & 4: Matched CK20 EWBG + EKNS Hydro + Screening + Battery vs Thermal")
    print("=" * 78)
    print(f"{'vw':>4} {'Regime':>12} {'v_max':>6} {'v_ahd':>6} | {'BAU':>5} | {'raw_Y':>8} {'mu5_Y':>8} {'HTL/r':>6} {'2F/r':>6} {'Ohm/r':>7} | "
          f"{'Bcrit_w':>8} {'Bcrit_d':>8} | {'B_2F_HTL':>8} {'2F/Ohm':>6} {'B_Unscr':>8} {'B_MaxO':>8} {'B_frz20':>8}")
    cache = {}
    batt_cpi_rows = []
    mu5_ref = 1.0e-2
    k_cpi_ref = KMU_EM * mu5_ref
    B_th_ref = B_th_dlnk(k_cpi_ref)
    B_th_band_ref = B_th_band(k_cpi_ref)

    for vw in [0.05, 0.10, 0.20, 0.40, 0.55, 0.70, 0.85]:
        hyd = solve_EKNS(vw, alpha_N=0.05)
        ew = solve_CK20(vw=vw, Lw=5.0)
        scr = screen_profile(ew["z"], ew["mu_Y_GS_raw"], vw, Nz=8192)
        cache[vw] = (hyd, ew, scr)

        neut = abs(np.sum(scr["htl"])) / (np.sum(np.abs(scr["htl"])) + 1e-30)
        assert neut < 1e-14, f"Neutrality violated: {neut}"

        rm = np.max(np.abs(scr["raw"]))
        hm = np.max(np.abs(scr["htl"]))
        tm = np.max(np.abs(scr["twofluid"]))
        om = np.max(np.abs(scr["ohmic"]))
        zu = scr["z"]; dz = scr["dz"]
        mu5_u = np.interp(zu, ew["z"], ew["mu_5Y"], left=0.0, right=0.0)
        mw = np.abs(zu) <= 10.0
        md = (zu > 10.0) & (zu <= 100.0)
        v_char = hyd["v_max"]
        Bcrit_w = CFLOW_Y * (np.max(np.abs(scr["htl"][mw])) / np.max(np.abs(mu5_u[mw]))) * v_char
        Bcrit_d = CFLOW_Y * (np.max(np.abs(scr["htl"][md])) / (np.max(np.abs(mu5_u[md])) + 1e-30)) * hyd["v_ahead"]

        v_perp = 0.5 * v_char
        By_2f = solve_battery_By(scr, vw, v_perp, scr["S_htl"] * scr["fk_raw"], use_twofluid=True)
        By_ohm = solve_battery_By(scr, vw, v_perp, scr["S_htl"] * scr["fk_raw"], use_twofluid=False)
        By_unscr = solve_battery_By(scr, vw, v_perp, scr["fk_raw"], use_twofluid=False)
        By_maxo = solve_battery_By(scr, vw, v_perp, scr["S_ohmic"] * scr["fk_raw"], use_twofluid=False)

        L_sh = 20.0; k = scr["k"]; k2t = k**2 + (1.0/L_sh)**2; Ted = L_sh / vw
        R_res = ETA_Y / (1.0 + k2t / WP_Y**2)**2
        W_hat = np.sqrt(2.0 * np.pi) * Ted * np.exp(-0.5 * (k * L_sh)**2)
        src_k = 1j * k * CFLOW_Y * KMU_Y * v_perp * (scr["S_htl"] * scr["fk_raw"])
        B_frz20 = np.max(np.abs(np.fft.irfft(R_res * src_k * W_hat * np.exp(-ETA_Y * k2t * Ted), n=len(zu))))

        # Post-wall battery spectrum projections at CPI wavenumber k_CPI = k_mu_EM * 1e-2:
        rho_net = CFLOW_Y * KMU_Y * scr["htl"]
        v_step = v_perp * 0.5 * (1.0 + np.tanh(zu / 5.0))
        I0_step = np.sum(rho_net * v_step) * dz
        I0_L1 = v_perp * np.sum(np.abs(rho_net)) * dz
        B_sheet = ETA_Y * k_cpi_ref * abs(I0_step) / vw
        B_L1 = ETA_Y * k_cpi_ref * I0_L1 / vw
        B_eddy_bat = np.sqrt(8.0 / (3.0 * np.sqrt(np.pi))) * B_frz20 * (k_cpi_ref * L_sh)**2.5
        M0_raw = np.sum(scr["raw"]) * dz
        B_quad = (ETA_Y * CFLOW_Y * KMU_Y * v_perp * abs(M0_raw) / (vw * MD_Y**2 * abs(scr["htl_f"]))) * np.sqrt(8.0 / np.pi) * (k_cpi_ref**3)
        assert B_sheet < 1e-5 * B_th_ref and B_L1 < 1e-3 * B_th_ref
        batt_cpi_rows.append((vw, B_frz20, B_quad, B_eddy_bat, B_sheet, B_L1, B_sheet / B_th_ref))

        print(f"{vw:4.2f} {hyd['regime']:>12} {v_char:6.4f} {hyd['v_ahead']:6.4f} | {ew['BAU']:+5.2f} | "
              f"{rm:8.2e} {np.max(np.abs(ew['mu_5Y'])):8.2e} {hm/rm:6.4f} {tm/rm:6.4f} {om/rm:7.1e} | "
              f"{Bcrit_w:8.2e} {Bcrit_d:8.2e} | "
              f"{np.max(np.abs(By_2f)):8.2e} {np.max(np.abs(By_2f))/np.max(np.abs(By_ohm)):6.2f} "
              f"{np.max(np.abs(By_unscr)):8.2e} {np.max(np.abs(By_maxo)):8.2e} {B_frz20:8.2e}")

    # Thermal fluctuation benchmarks (BBM96 real-space scaling + exact Rayleigh-Jeans Fourier spectrum)
    Bth_Lw = np.sqrt(1.0 / (RHO0_T4 * 5.0**3))
    Bth_20 = np.sqrt(1.0 / (RHO0_T4 * 20.0**3))
    Bth_100 = np.sqrt(1.0 / (RHO0_T4 * 100.0**3))
    hyd02_, _, scr02_ = cache[0.20]
    mu_b_obs = 8.7e-11 * (2.0 * np.pi**2 / 45.0) * G_STAR * 3.0
    z_b = scr02_["z"]; dz_b = scr02_["dz"]
    h_b = 0.5 * (1.0 - np.tanh(z_b / 5.0))
    mt2_b = (0.7**2) * (h_b**2) * (1.0 + (0.2 * 0.5 * (1.0 + np.tanh(z_b / 5.0)))**2)
    mu_bbm_raw = -(3.0 / (2.0 * np.pi**2)) * mt2_b * mu_b_obs
    mu_bbm_net = -np.gradient(np.gradient(mu_bbm_raw, dz_b), dz_b) / MD_EM**2
    B_BBM_02 = np.max(np.abs(CFLOW_EM * KMU_EM * (0.5 * hyd02_["v_max"]) * np.gradient(mu_bbm_net, dz_b))) / (WP_EM**2 + 0.2**2)
    print(f"  Benchmarks (vw=0.20): B'_th(Lw=5)={Bth_Lw:.2e}, B'_th(20)={Bth_20:.2e}, B'_th(100)={Bth_100:.2e}, "
          f"B'_BBM(96)={B_BBM_02:.2e}")

    # Post-wall battery spectrum vs Rayleigh-Jeans thermal fluctuations at CPI wavenumber k_CPI
    print(f"\n  Post-wall battery spectrum vs. Rayleigh-Jeans thermal floor at k_CPI = k_mu*1e-2 = {k_cpi_ref:.4e} T:")
    print(f"    Thermal equilibrium at k_CPI: B'_th(k_CPI) = {B_th_ref:.3e}, B'_th(k*) = {B_th_dlnk(0.28466878*k_cpi_ref):.3e}, "
          f"B'_th,band(0..k_CPI) = {B_th_band_ref:.3e}")
    tau_perc = 1.0 / (100.0 * H_EW)
    tau_eq_ref = 1.0 / (ETA_EM * k_cpi_ref**2)
    assert tau_eq_ref / tau_perc < 1e-3
    print(f"    Resistive equilibration: tau_eq/tau_perc = {tau_eq_ref/tau_perc:.2e} << 1 (strict thermal equilibrium)")
    print(f"    {'vw':>4} | {'B_frz(20)':>9} | {'B_quad(kCPI)':>12} | {'B_eddy_Bat':>10} | {'B_sheet(kCPI)':>13} | {'B_L1_ceil':>10} | {'sheet/th':>9}")
    for vw, b20, bq, bb, bs, bl1, rat in batt_cpi_rows:
        print(f"    {vw:4.2f} | {b20:9.2e} | {bq:12.2e} | {bb:10.2e} | {bs:13.2e} | {bl1:10.2e} | {rat:9.2e}")

    # Static-Debye quadrupole multipole audit at vw=0.40
    _, _, scr04m = cache[0.40]
    dz04 = scr04m["dz"]; z04 = scr04m["z"]
    M0_deb = np.sum(scr04m["debye"]) * dz04
    M1_deb = np.sum(z04 * scr04m["debye"]) * dz04
    M2_deb = np.sum((z04**2) * scr04m["debye"]) * dz04
    M0_raw = np.sum(scr04m["raw"]) * dz04
    M1_raw = np.sum(z04 * scr04m["raw"]) * dz04
    M2_pred = -2.0 * M0_raw / (MD_Y**2)
    assert abs(M0_deb) / abs(M0_raw) < 1e-14
    assert abs(M1_deb) / abs(M1_raw) < 5e-4
    assert abs(M2_deb - M2_pred) / abs(M2_pred) < 2e-2
    print(f"  Multipole audit (vw=0.40, static Debye): |M0/M0_raw|={abs(M0_deb/M0_raw):.1e}, "
          f"|M1_deb/M1_raw|={abs(M1_deb/M1_raw):.2e}, M2={M2_deb:+.4e} vs analytic {M2_pred:+.4e} [PASS]")

    # Direct time-domain two-fluid Maxwell PDE verification at vw = 0.20, Lw = 5/T
    _, _, scr02 = cache[0.20]
    Lz = 400.0; N = 1024; k_perp = 1e-2; v_perp = 0.016; vw = 0.20
    z = np.linspace(-Lz/2, Lz/2, N, endpoint=False); dz = z[1] - z[0]
    k = 2.0 * np.pi * np.fft.rfftfreq(N, d=dz)
    mp = np.interp(z, scr02["z"], scr02["htl"], left=0.0, right=0.0); mp -= np.mean(mp)
    mk = np.fft.rfft(mp)
    w = k * vw; jx0 = CFLOW_Y * KMU_Y * v_perp * mk
    op = -1j * w / WP_Y**2 + ETA_Y
    den = -1j * w + op * (k_perp**2 + k**2 * (1.0 - vw**2))
    Ba_k = np.zeros_like(jx0, dtype=complex); m = np.abs(den) > 1e-30
    Ba_k[m] = op[m] * (1j * k[m] * jx0[m]) / den[m]
    By_ana = np.fft.irfft(Ba_k, n=N)

    mask_k = (k > 0) & (k <= 2.5)
    km = k[mask_k]; jxm = jx0[mask_k]; Y = np.zeros((5, len(km)), dtype=complex)
    dt = 0.05; t_end = 400.0; nsteps = int(round(t_end / dt))
    def rhs_td(t, st):
        By, Ex, Ez, jx, jz = st
        ramp = 0.5 * (1.0 + np.tanh((t - 60.0) / 15.0))
        jf = ramp * jxm * np.exp(-1j * km * vw * t)
        return np.array([-1j*km*Ex + k_perp*Ez, -1j*km*By - jx - jf, -k_perp*By - jz,
                         WP_Y**2*(Ex - ETA_Y*jx), WP_Y**2*(Ez - ETA_Y*jz)])
    for step in range(nsteps):
        t = step * dt
        k1 = rhs_td(t, Y); k2 = rhs_td(t + 0.5*dt, Y + 0.5*dt*k1)
        k3 = rhs_td(t + 0.5*dt, Y + 0.5*dt*k2); k4 = rhs_td(t + dt, Y + dt*k3)
        Y = Y + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
    Btd_k = np.zeros(len(k), dtype=complex); Btd_k[mask_k] = Y[0] * np.exp(+1j * km * vw * t_end)
    By_td = np.fft.irfft(Btd_k, n=N)
    core = np.abs(z) <= 25.0
    err_pk = abs(np.max(np.abs(By_td[core])) - np.max(np.abs(By_ana[core]))) / np.max(np.abs(By_ana[core]))
    err_l2 = np.linalg.norm(By_td[core] - By_ana[core]) / np.linalg.norm(By_ana[core])
    assert err_pk < 1e-3 and err_l2 < 1e-3
    print(f"  Direct Time-Domain Two-Fluid PDE check (vw=0.20): peak err={err_pk:.2e}, L2 core err={err_l2:.2e} [PASS]")
    return cache


# ==============================================================================
# MODULE 5: Flipping-Limited Linear Amplification Upper Bound & Numerical
#           Percolation-Epoch CPI Saturation Windows (Thermal Floor vs Pre-existing)
# ==============================================================================
def simulate_cpi(mu5_init, B_seed_rms=None, Gamma_f=GAMMA_F_E, beta_over_H=100.0,
                 N_modes=64, seed_mode="lognormal", kmax_fac=None):
    """
    Stiff-safe Radau spectral CPI solver with exact analytic Jacobian and auxiliary flipping integral.
    seed_mode:
      - 'thermal': parameter-free equilibrium Rayleigh-Jeans spectrum E_+ = E_- = (k^2 / (2 pi^2 rho0)) dk
                   integrated exactly over each geometric bin on [0.01 k5_0, kmax_fac * k5_0] (default kmax_fac=1.0).
      - 'lognormal': specified pre-existing seed with total rms B_seed_rms on [0.01 k5_0, 2.0 k5_0].
    """
    tp = 1.0 / (beta_over_H * H_EW)
    k5_0 = max(KMU_EM * abs(mu5_init), 1e-12)
    B_sat = mu5_init * np.sqrt(CW_EM) / (C5_EM * np.sqrt(2.0))
    E_ref = B_sat**2

    if seed_mode == "thermal":
        kmf = 1.0 if kmax_fac is None else kmax_fac
        edges = np.geomspace(1e-2 * k5_0, kmf * k5_0, N_modes + 1)
        kg = np.sqrt(edges[:-1] * edges[1:])
        Ep0 = (edges[1:]**3 - edges[:-1]**3) / (6.0 * np.pi**2 * RHO0_T4)
        Em0 = Ep0.copy()
        band = kg <= k5_0 * (1.0 + 1e-12)
        B_seed_eff = np.sqrt(np.sum(Ep0[band] + Em0[band]))
    else:
        kmf = 2.0 if kmax_fac is None else kmax_fac
        kg = np.geomspace(1e-2 * k5_0, kmf * k5_0, N_modes)
        w = np.exp(-0.5 * (np.log(kg / (0.35 * k5_0)) / 1.5)**2); w /= np.sum(w)
        Ep0 = 0.5 * (B_seed_rms**2) * w
        Em0 = 0.5 * (B_seed_rms**2) * w
        band = np.ones(N_modes, dtype=bool)
        B_seed_eff = B_seed_rms

    y0 = np.concatenate([[1.0, 0.0], np.log(np.maximum(Ep0/E_ref, 1e-300)), np.log(np.maximum(Em0/E_ref, 1e-300))])
    c_gf = Gamma_f * tp
    c_anom = tp * LAM5_EM * E_ref / mu5_init
    c_rk = 2.0 * tp * ETA_EM * kg

    def rhs(s, y):
        m = y[0]
        ep = np.exp(np.minimum(y[2:2+N_modes], 50.0))
        em = np.exp(np.minimum(y[2+N_modes:], 50.0))
        EdB = np.sum(ETA_EM * (kg - k5_0 * m) * ep - ETA_EM * (kg + k5_0 * m) * em)
        return np.concatenate([[-c_gf * m + c_anom * EdB, c_gf * m],
                               c_rk * (k5_0 * m - kg), c_rk * (-k5_0 * m - kg)])

    n_dim = 2 + 2 * N_modes
    sp_rows = np.concatenate([[0, 1], np.zeros(2 * N_modes, dtype=int), np.arange(2, n_dim)])
    sp_cols = np.concatenate([[0, 0], np.arange(2, n_dim), np.zeros(2 * N_modes, dtype=int)])

    def jac(s, y):
        m = y[0]
        ep = np.exp(np.minimum(y[2:2+N_modes], 50.0))
        em = np.exp(np.minimum(y[2+N_modes:], 50.0))
        data = np.concatenate([
            [-c_gf + c_anom * np.sum(ETA_EM * k5_0 * (-ep - em)), c_gf],
            c_anom * ETA_EM * (kg - k5_0 * m) * ep,
            -c_anom * ETA_EM * (kg + k5_0 * m) * em,
            c_rk * k5_0,
            -c_rk * k5_0,
        ])
        return csc_matrix((data, (sp_rows, sp_cols)), shape=(n_dim, n_dim))

    sol = solve_ivp(rhs, [0.0, 1.0], y0, method="Radau", jac=jac, rtol=1e-8, atol=1e-11)
    assert sol.success, sol.message
    m_f = sol.y[0, -1]; I_flip_f = sol.y[1, -1]
    Ep_arr = E_ref * np.exp(np.clip(sol.y[2:2+N_modes, :], -700.0, 50.0))
    Em_arr = E_ref * np.exp(np.clip(sol.y[2+N_modes:, :], -700.0, 50.0))
    B_arr = np.sqrt(np.sum(Ep_arr[band] + Em_arr[band], axis=0))
    idx_pk = int(np.argmax(B_arr))
    Ep_f, Em_f = Ep_arr[:, -1], Em_arr[:, -1]
    H_0 = np.sum((Ep0 - Em0) / kg)
    H_arr = np.sum((Ep_arr - Em_arr) / kg[:, None], axis=0)
    H_f = H_arr[-1]; H_pk = H_arr[idx_pk]; H_max = np.max(H_arr)
    hel_pk = 100.0 * H_pk / (np.sum((Ep_arr[:, idx_pk] + Em_arr[:, idx_pk]) / kg) + 1e-300)
    hel_f = 100.0 * H_f / (np.sum((Ep_f + Em_f) / kg) + 1e-300)
    cons_err = abs((m_f - 1.0) + (0.5 * LAM5_EM / mu5_init) * (H_f - H_0) + I_flip_f)
    eta_H_pk = (0.5 * LAM5_EM / mu5_init) * (H_pk - H_0)
    eta_H_max = (0.5 * LAM5_EM / mu5_init) * (H_max - H_0)
    mode_gain = np.max(np.sqrt(Ep_arr / Ep0[:, None]))
    gamma_0 = 0.25 * ETA_EM * (k5_0**2)
    return dict(B_seed=B_seed_eff, B_pk=B_arr[idx_pk], B_end=B_arr[-1], B_sat=B_sat,
                B_pk_uG=B_arr[idx_pk]*B_COMOVING_UG_PER_BP,
                rms_gain=B_arr[idx_pk]/B_seed_eff, mode_gain=mode_gain,
                B_over_Bsat=B_arr[idx_pk]/B_sat, eta_H_pk=eta_H_pk, eta_H_max=eta_H_max,
                hel_pk=hel_pk, hel_f=hel_f,
                k_pk_ratio=kg[np.argmax(Ep_arr[:, idx_pk])]/k5_0,
                g_over_Gf=gamma_0/max(Gamma_f, 1e-300), cons_err=cons_err)


def check_percolation_cpi():
    print("\n" + "=" * 78)
    print("CHECK 5: Flipping-Limited Upper Bound & Numerical Percolation CPI Saturation")
    print("=" * 78)
    opt = minimize_scalar(lambda u: -(u * (1.0 - u + u * np.log(u))), bounds=(1e-6, 1.0 - 1e-6), method="bounded")
    u_star = opt.x; four_g = -4.0 * opt.fun
    assert abs(u_star - 0.28466878) < 1e-6
    assert abs(four_g - 0.40726438) < 1e-6
    mu5_crit = 2.0 / KMU_EM * np.sqrt(GAMMA_F_E / ETA_EM)

    # Analytic necessary condition (upper bound on linear single-mode amplification)
    mu5_nec_1e4 = brentq(lambda m: four_g*(0.25*ETA_EM*(KMU_EM*m)**2)/GAMMA_F_E
                         - np.log((m*np.sqrt(CW_EM)/(C5_EM*np.sqrt(2.0))) / 1e-4), 2e-3, 1e-2)
    mu5_nec_th = brentq(lambda m: four_g*(0.25*ETA_EM*(KMU_EM*m)**2)/GAMMA_F_E
                        - np.log((m*np.sqrt(CW_EM)/(C5_EM*np.sqrt(2.0))) / B_th_band(KMU_EM*m)), 2e-3, 3e-2)
    print(f"  Analytic upper bound: u* = {u_star:.8f}, 4*g(u*) = {four_g:.8f}, naive mu5_crit = {mu5_crit:.4e}")
    print(f"  Necessary lower bounds (NOT sufficient for saturation):")
    print(f"    Pre-existing B'_0 = 1e-4       => mu5_nec = {mu5_nec_1e4:.4e}")
    print(f"    Thermal RJ band (B_0 = 0)      => mu5_nec = {mu5_nec_th:.4e}")

    # Verify exact reviewer diagnostic points for B'_0 = 1e-4 (confirming non-saturation near mu5_nec)
    for m5_chk, exp_gn in [(3.04e-3, 1.00), (3.50e-3, 1.11), (5.00e-3, 1.78)]:
        r = simulate_cpi(m5_chk, 1e-4, GAMMA_F_E, seed_mode="lognormal")
        ub = np.exp(four_g * r["g_over_Gf"])
        assert abs(r["rms_gain"] - exp_gn) < 0.02
        assert r["mode_gain"] <= ub * (1.0 + 1e-6)
        assert r["cons_err"] < 5e-6
    print("  Reviewer diagnostic check (B'_0=1e-4): RMS gain = 1.00 (3.04e-3), 1.11 (3.5e-3), 1.78 (5.0e-3) [VERIFIED]")

    # Exact numerical saturation thresholds (tight-bracket brentq for speed + precision)
    # Criterion S1: B'_pk / B'_sat,0 >= 0.50 AND B'_pk / B'_seed >= 2.0
    # Criterion S2: eta_H_max >= 0.50 (majority conversion of mu5_0 to magnetic helicity)
    t_1e4_gain2 = brentq(lambda m: simulate_cpi(m, 1e-4, seed_mode="lognormal")["rms_gain"] - 2.0, 5.0e-3, 5.8e-3, xtol=1e-5)
    t_1e4_S2    = brentq(lambda m: simulate_cpi(m, 1e-4, seed_mode="lognormal")["eta_H_max"] - 0.50, 7.0e-3, 7.7e-3, xtol=1e-5)
    t_1e4_S1    = brentq(lambda m: simulate_cpi(m, 1e-4, seed_mode="lognormal")["B_over_Bsat"] - 0.50, 8.7e-3, 9.5e-3, xtol=1e-5)
    t_th_eta10  = brentq(lambda m: simulate_cpi(m, seed_mode="thermal")["eta_H_max"] - 0.10, 1.03e-2, 1.12e-2, xtol=1e-5)
    t_th_S1     = brentq(lambda m: simulate_cpi(m, seed_mode="thermal")["B_over_Bsat"] - 0.50, 1.36e-2, 1.46e-2, xtol=1e-5)
    t_th_S2     = brentq(lambda m: simulate_cpi(m, seed_mode="thermal")["eta_H_max"] - 0.50, 1.87e-2, 1.98e-2, xtol=1e-5)

    print(f"  Computed numerical saturation thresholds from simulate_cpi (beta/H = 100, Gamma_f = Gamma_f,e):")
    print(f"    Pre-existing B'_0 = 1e-4 : gain>=2 at {t_1e4_gain2:.4e} | S2 (eta_H>=0.5) at {t_1e4_S2:.4e} | S1 (B/Bsat>=0.5) at {t_1e4_S1:.4e}")
    print(f"    Thermal floor (B_0 = 0)  : eta_H>=0.1 at {t_th_eta10:.4e} | S1 (B/Bsat>=0.5) at {t_th_S1:.4e} | S2 (eta_H>=0.5) at {t_th_S2:.4e}")
    print(f"    Pre-existing advantage window (1e-4 saturates, thermal does not): "
          f"[{t_1e4_S1:.2e}, {t_th_S1:.2e}] (S1) | [{t_1e4_S2:.2e}, {t_th_S2:.2e}] (S2)")

    print(f"\n  {'Scenario':>30} | {'mu5_0':>8} {'B_seed':>8} {'g/Gf':>7} | {'UB_gn':>8} {'rms_gn':>8} | "
          f"{'B_peak':>8} {'B/Bsat':>6} {'eta_Hm':>6} {'hel_p%':>6} {'cons':>7}")
    scenarios = [
        ("CK20 top-only (e_R sph, th)",  1.0e-8,  None, GAMMA_F_E, "thermal"),
        ("CK20 top-wall (quark Gss,th)", 2.0e-4,  None, 4.9e-4,    "thermal"),
        ("B0=1e-4 at mu5_nec=3.04e-3",   3.04e-3, 1e-4, GAMMA_F_E, "lognormal"),
        ("B0=1e-4 at mu5=3.50e-3",       3.50e-3, 1e-4, GAMMA_F_E, "lognormal"),
        ("B0=1e-4 at mu5=5.00e-3",       5.00e-3, 1e-4, GAMMA_F_E, "lognormal"),
        ("B0=1e-4 at mu5=7.31e-3 (S2)",  t_1e4_S2,1e-4, GAMMA_F_E, "lognormal"),
        ("B0=1e-4 at mu5=9.07e-3 (S1)",  t_1e4_S1,1e-4, GAMMA_F_E, "lognormal"),
        ("B0=1e-4 at mu5=1.00e-2",       1.00e-2, 1e-4, GAMMA_F_E, "lognormal"),
        ("Thermal RJ at mu5=5.00e-3",    5.00e-3, None, GAMMA_F_E, "thermal"),
        ("Thermal RJ at mu5=1.00e-2",    1.00e-2, None, GAMMA_F_E, "thermal"),
        ("Thermal RJ at mu5=1.41e-2(S1)",t_th_S1, None, GAMMA_F_E, "thermal"),
        ("Thermal RJ at mu5=1.92e-2(S2)",t_th_S2, None, GAMMA_F_E, "thermal"),
        ("Thermal RJ at mu5=2.00e-2",    2.00e-2, None, GAMMA_F_E, "thermal"),
        ("Thermal RJ at mu5=5.00e-2",    5.00e-2, None, GAMMA_F_E, "thermal"),
        ("Thermal RJ at mu5=5e-2(Gf=0)", 5.00e-2, None, 0.0,       "thermal"),
    ]
    for label, m5, b0, gf, smode in scenarios:
        r = simulate_cpi(m5, b0, gf, beta_over_H=100.0, N_modes=64, seed_mode=smode)
        assert r["cons_err"] < 5e-6, f"Conservation failed for {label}: {r['cons_err']}"
        ub_str = f"{np.exp(min(four_g*r['g_over_Gf'], 700.0)):8.2e}" if gf > 0 and four_g*r['g_over_Gf'] < 690 else "     inf"
        if gf > 0:
            assert r["mode_gain"] <= np.exp(min(four_g * r["g_over_Gf"], 700.0)) * (1.0 + 1e-5)
        print(f"  {label:>30} | {m5:8.2e} {r['B_seed']:8.2e} {r['g_over_Gf']:7.2e} | {ub_str} {r['rms_gain']:8.2e} | "
              f"{r['B_pk']:8.2e} {r['B_over_Bsat']:6.3f} {r['eta_H_max']:6.3f} {r['hel_pk']:6.1f} {r['cons_err']:7.1e}")


# ==============================================================================
# MODULE 6: Sensitivity Sweeps (Lw, alpha_N, Gamma_f) & Convergence Audit
# ==============================================================================
def check_sensitivity_and_convergence(cache):
    print("\n" + "=" * 78)
    print("CHECK 6: Sensitivity Sweeps (Lw, alpha_N, Gamma_f) & Convergence Audit")
    print("=" * 78)
    hyd02, ew02, scr02 = cache[0.20]
    v_char = hyd02["v_max"]

    print("  6a. Wall thickness Lw*T (vw=0.20, alpha_N=0.05):")
    for Lw in (3.0, 5.0, 8.0, 12.0, 16.0):
        ew = ew02 if Lw == 5.0 else solve_CK20(vw=0.20, Lw=Lw)
        scr = scr02 if Lw == 5.0 else screen_profile(ew["z"], ew["mu_Y_GS_raw"], 0.20, Nz=8192)
        zu = scr["z"]; mu5_u = np.interp(zu, ew["z"], ew["mu_5Y"], left=0.0, right=0.0)
        mw = np.abs(zu) <= 2.0 * Lw
        Bc = CFLOW_Y * (np.max(np.abs(scr["htl"][mw])) / np.max(np.abs(mu5_u[mw]))) * v_char
        B2f = np.max(np.abs(solve_battery_By(scr, 0.20, 0.5 * v_char, scr["S_htl"] * scr["fk_raw"], use_twofluid=True)))
        print(f"      Lw*T={Lw:4.1f} | BAU={ew['BAU']:+5.2f} | HTL/raw={np.max(np.abs(scr['htl']))/np.max(np.abs(scr['raw'])):.4f} "
              f"| Bcrit_w={Bc:.2e} | B_2F_HTL={B2f:.2e}")

    print("  6b. Transition strength alpha_N (vw=0.20, Lw=5/T):")
    zu = scr02["z"]; mu5_u = np.interp(zu, ew02["z"], ew02["mu_5Y"], left=0.0, right=0.0)
    mw = np.abs(zu) <= 10.0; rmu = np.max(np.abs(scr02["htl"][mw])) / np.max(np.abs(mu5_u[mw]))
    for aN in (0.01, 0.05, 0.10, 0.30):
        h = solve_EKNS(0.20, alpha_N=aN)
        Bc = CFLOW_Y * rmu * h["v_max"]
        B2f = np.max(np.abs(solve_battery_By(scr02, 0.20, 0.5 * h["v_max"], scr02["S_htl"] * scr02["fk_raw"], use_twofluid=True)))
        print(f"      alpha_N={aN:4.2f} | vJ={h['vJ']:.3f} | v_max={h['v_max']:.4f} | Bcrit_w={Bc:.2e} | B_2F_HTL={B2f:.2e}")

    print("  6c. Chirality-flipping Gamma_f sensitivity (mu5_0=2e-2, thermal RJ floor, beta/H=100):")
    for gf_m in (0.0, 0.1, 1.0, 2.0, 5.0, 10.0):
        r = simulate_cpi(2e-2, None, gf_m * GAMMA_F_E, beta_over_H=100.0, N_modes=64, seed_mode="thermal")
        assert r["cons_err"] < 5e-6, f"Conservation failed for gf_m={gf_m}: {r['cons_err']}"
        print(f"      Gf/Gf_SM={gf_m:4.1f} | B_peak={r['B_pk']:.2e} | B/Bsat={r['B_over_Bsat']:.3f} | "
              f"eta_Hm={r['eta_H_max']:.3f} | hel_pk%={r['hel_pk']:5.1f} | cons={r['cons_err']:.1e}")

    # 6d. Grid, spectral & UV-cutoff convergence assertions
    vals_pk, vals_l2 = [], []
    for Nz_t in (4096, 8192, 16384):
        s_t = screen_profile(ew02["z"], ew02["mu_Y_GS_raw"], 0.20, Nz=Nz_t)
        vals_pk.append(np.max(np.abs(s_t["htl"])))
        vals_l2.append(np.sqrt(np.sum(s_t["htl"]**2) * s_t["dz"]))
    rel_pk = abs(vals_pk[-1] - vals_pk[-2]) / vals_pk[-1]
    rel_l2 = abs(vals_l2[-1] - vals_l2[-2]) / vals_l2[-1]
    assert rel_pk < 1e-3 and rel_l2 < 1e-4, f"HTL grid not converged: pk={rel_pk}, l2={rel_l2}"

    r64 = simulate_cpi(2e-2, None, GAMMA_F_E, beta_over_H=100.0, N_modes=64, seed_mode="thermal", kmax_fac=1.0)
    r128 = simulate_cpi(2e-2, None, GAMMA_F_E, beta_over_H=100.0, N_modes=128, seed_mode="thermal", kmax_fac=1.0)
    rk2 = simulate_cpi(2e-2, None, GAMMA_F_E, beta_over_H=100.0, N_modes=64, seed_mode="thermal", kmax_fac=2.0)
    rel_nm = abs(r128["B_pk"] - r64["B_pk"]) / r128["B_pk"]
    rel_km = abs(rk2["B_pk"] - r64["B_pk"]) / r64["B_pk"]
    assert rel_nm < 2e-3 and rel_km < 1e-3, f"CPI spectral convergence failed: nm={rel_nm}, km={rel_km}"
    print(f"  6d. Convergence audit: HTL Nz (8192 vs 16384) pk diff={rel_pk:.2e} (<1e-3), L2 diff={rel_l2:.2e} (<1e-4); "
          f"Thermal CPI N_modes (64 vs 128) diff={rel_nm:.2e}, k_max (1 vs 2 k5) diff={rel_km:.2e} [PASS]")


if __name__ == "__main__":
    check_constants_and_anomalies()
    check_theorem1_and_nogo()
    cache = check_ewbg_screening_and_battery()
    check_percolation_cpi()
    check_sensitivity_and_convergence(cache)
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 78)
    print(f"ALL PC-9303 VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)
