#!/usr/bin/env python3
"""
Verification script for PC-000073:
Neutrino-Drag Cutoff, Buoyancy-Diffusion Ceiling, and Scale Bifurcation of the
Proto-Neutron-Star Tayler Instability and Tayler-Spruit Dynamo.

Dependencies: Python 3 stdlib, numpy, scipy (no network access).
Reproduces every quantitative result in SOLUTION.md and verifies all analytical
identities, asymptotics, matrix eigenvalues, and bounds with assertions.
"""
import sys
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar

# ==============================================================================
# Fundamental Physical Constants (CGS, CODATA / PDG / Tubbs & Schramm 1975)
# ==============================================================================
c = 2.99792458e10          # speed of light [cm/s]
kB = 1.380649e-16          # Boltzmann constant [erg/K]
hbar = 1.054571817e-27     # reduced Planck constant [erg*s]
MeV_to_erg = 1.602176634e-6
MeV_to_K = MeV_to_erg / kB
m_n = 1.674927498e-24      # neutron mass [g]
m_e_erg = 0.51099895 * MeV_to_erg
sigma_0 = 1.76e-44         # weak cross-section scale [cm^2]
g_A = 1.27                 # nucleon axial-vector coupling constant

# Exact Fermi-Dirac integrals F_n(0) = int_0^inf u^n / (e^u + 1) du
F1_0 = np.pi**2 / 12.0
F3_0 = 7.0 * np.pi**4 / 120.0
F5_0 = 31.0 * np.pi**6 / 252.0

# Weak transport cross-section coefficients (Tubbs & Schramm 1975)
C_nc = (1.0 + 5.0 * g_A**2) / 24.0   # neutral-current transport on nucleons
C_cc = (1.0 + 3.0 * g_A**2) / 4.0    # charged-current absorption (nu_e n, nubar_e p)
a_nc = (1.0 - g_A**2) / (1.0 + 3.0 * g_A**2)  # NC scattering P_1 anisotropy
PREF_FD = 1.0 / (2.0 * np.pi**2 * (hbar * c)**3)


# ==============================================================================
# 1. Closed-Form Radiation-MHD Transfer Functions
# ==============================================================================
def phi_v(x):
    """Boltzmann transverse-shear momentum damping transfer function:
       Phi_v(x) = 1 + 3/(2 x^2) - (3/2)(1 + 1/x^2) arctan(x)/x
                = (3/4) int_{-1}^1 (1 - mu^2) [x^2 mu^2 / (1 + x^2 mu^2)] dmu.
    """
    x = np.asarray(x, dtype=float)
    scalar = (x.ndim == 0)
    x = np.atleast_1d(x)
    out = np.empty_like(x)
    s = x < 1e-3
    xs = x[s]
    out[s] = xs**2 / 5.0 - 3.0 * xs**4 / 35.0 + xs**6 / 21.0
    xl = x[~s]
    out[~s] = 1.0 + 1.5 / xl**2 - 1.5 * (1.0 + 1.0 / xl**2) * (np.arctan(xl) / xl)
    return float(out[0]) if scalar else out


def phi_th(x, albedo=0.0):
    """Albedo-generalized Spiegel (1957) radiative buoyancy relaxation function:
       Phi_th(x, w) = (1 - w)(1 - arctan(x)/x) / (1 - w arctan(x)/x).
    """
    x = np.asarray(x, dtype=float)
    scalar = (x.ndim == 0)
    x = np.atleast_1d(x)
    out = np.empty_like(x)
    s = x < 1e-3
    xs = x[s]
    f0 = xs**2 / 3.0 - xs**4 / 5.0 + xs**6 / 7.0
    out[s] = (1.0 - albedo) * f0 / ((1.0 - albedo) + albedo * f0)
    xl = x[~s]
    ax = np.arctan(xl) / xl
    out[~s] = (1.0 - albedo) * (1.0 - ax) / (1.0 - albedo * ax)
    return float(out[0]) if scalar else out


# ==============================================================================
# 2. Six-Species Non-Grey Boltzmann PNS Transport + Microscopic Transport
# ==============================================================================
def build_pns_transport(T_MeV, rho, Ye=0.1, eta=1e-4, eta_nu=0.0, block_cc=False):
    """Build six-species non-grey Fermi-Dirac neutrino damping rates gamma_v(k),
    gamma_T(k), gamma_Y(k) from the Lorentz-covariant linearized Boltzmann
    equation (weight -E df_0/dE = u df_u), plus microscopic shear viscosity
    (Cutler & Lindblom 1987) and magnetic diffusivity (Thompson & Duncan 1993)."""
    T_K = T_MeV * MeV_to_K
    T_erg = T_MeV * MeV_to_erg
    n_b = rho / m_n

    cc_eff = 0.0 if block_cc else C_cc
    C_tot = [(1.0 - Ye) * cc_eff + C_nc, Ye * cc_eff + C_nc, C_nc, C_nc, C_nc, C_nc]
    C_abs = [(1.0 - Ye) * cc_eff, Ye * cc_eff, 1e-3 * C_nc, 1e-3 * C_nc, 1e-3 * C_nc, 1e-3 * C_nc]
    albs = [1.0 - ca / ct for ca, ct in zip(C_abs, C_tot)]
    etas = [eta_nu, -eta_nu, 0.0, 0.0, 0.0, 0.0]

    # Baryon heat capacity interpolating smoothly from non-degenerate to degenerate nucleons
    E_F_MeV = 60.0 * (rho / 2.8e14)**(2.0 / 3.0)
    c_V = n_b * kB * 1.5 / np.sqrt(1.0 + (3.0 * E_F_MeV / (np.pi**2 * T_MeV))**2)

    # Microscopic shear viscosity (Cutler & Lindblom 1987, ApJ 314, 234)
    eta_n_dyn = 347.0 * (rho**2.25) * (T_K**(-2))
    eta_e_dyn = 6.0e18 * (rho / 1e15)**2 * (T_K / 1e9)**(-2)
    nu_nn = eta_n_dyn / rho
    nu_ee = eta_e_dyn / rho
    nu_mic = nu_nn + nu_ee

    # Log-spaced quadrature grid for u = E / (k_B T) in [1e-3, 50]
    u = np.geomspace(1e-3, 50.0, 400)
    du = np.gradient(u)
    lam0 = [1.0 / (n_b * ct * sigma_0 * (T_erg / m_e_erg)**2) for ct in C_tot]

    w_v_list, w_T_list = [], []
    Gamma_drag = nu_nu = chi_T = Gamma_T = chi_Y = Gamma_Y = 0.0
    for idx in range(6):
        e_arg = np.clip(u - etas[idx], -500.0, 500.0)
        ex = np.exp(e_arg)
        df_u = ex / (ex + 1.0)**2
        # Exact non-grey Lorentz-boosted Boltzmann weight:
        #   (1/3)/(rho*c) * [E^3 / (2 pi^2 (hbar c)^3)] * (-E df_0/dE) dE
        #   = (1/3)/(rho*c) * PREF_FD * T_erg^4 * u^4 * df_u * du
        wv = (1.0 / 3.0) / (rho * c) * PREF_FD * T_erg**4 * (u**4 * df_u * du)
        wT = (c / c_V) * PREF_FD * (T_erg**4 / T_K) * (u**4 * df_u * du)
        w_v_list.append(wv)
        w_T_list.append(wT)
        lu = lam0[idx] / u**2
        Gamma_drag += np.sum(wv / lu)
        nu_nu += np.sum(wv * lu / 5.0)
        chi_T += np.sum(wT * lu / 3.0)
        Gamma_T += np.sum((wT / lu) * (1.0 - albs[idx]))
        if idx in (0, 1):
            chi_Y += 0.5 * np.sum(wT * lu / 3.0)
            Gamma_Y += 0.5 * np.sum((wT / lu) * (1.0 - albs[idx]))

    # Closed-form analytic integration-by-parts check at eta_nu == 0:
    #   int_0^inf u^6 df_u du = 6 F_5(0) -> prefactor (1/3)*6 = 2 for Gamma_drag
    #   int_0^inf u^2 df_u du = 2 F_1(0) -> prefactor (1/15)*2 = 2/15 for nu_nu
    if eta_nu == 0.0:
        Gd_exact = sum(2.0 / (m_n * c) * ct * sigma_0 / m_e_erg**2 * PREF_FD * T_erg**6 * F5_0 for ct in C_tot)
        nu_exact = sum((2.0 / 15.0) / (rho * c) * PREF_FD * m_e_erg**2 / (n_b * ct * sigma_0) * T_erg**2 * F1_0 for ct in C_tot)
        chiT_exact = sum((c / 3.0) * PREF_FD * m_e_erg**2 / (n_b * ct * sigma_0) * (T_erg**2 / T_K) * 2.0 * F1_0 for ct in C_tot) / c_V
        GT_exact = sum((c / c_V) * PREF_FD * n_b * ca * sigma_0 / m_e_erg**2 * (T_erg**6 / T_K) * 6.0 * F5_0 for ca in C_abs)
        assert abs(Gamma_drag / Gd_exact - 1.0) < 2e-4
        assert abs(nu_nu / nu_exact - 1.0) < 2e-4
        assert abs(chi_T / chiT_exact - 1.0) < 2e-4
        assert abs(Gamma_T / GT_exact - 1.0) < 2e-4

    def gv_rad(k):
        return sum(np.sum((w_v_list[i] / (lam0[i] / u**2)) * phi_v(k * lam0[i] / u**2)) for i in range(6))

    def gv(k):
        return gv_rad(k) + nu_mic * k**2

    def gT(k):
        return sum(np.sum((w_T_list[i] / (lam0[i] / u**2)) * phi_th(k * lam0[i] / u**2, albs[i])) for i in range(6))

    def gY(k):
        return 0.5 * sum(np.sum((w_T_list[i] / (lam0[i] / u**2)) * phi_th(k * lam0[i] / u**2, albs[i])) for i in (0, 1))

    return {
        'Gamma_drag': Gamma_drag, 'nu_nu': nu_nu, 'chi_T': chi_T, 'Gamma_T': Gamma_T,
        'chi_Y': chi_Y, 'Gamma_Y': Gamma_Y, 'nu_nn': nu_nn, 'nu_ee': nu_ee, 'nu_mic': nu_mic,
        'eta': eta, 'Pm_nu': nu_nu / eta, 'Pm_mic': nu_mic / eta, 'Pr_nu': nu_nu / chi_T,
        'gv_rad': gv_rad, 'gv': gv, 'gT': gT, 'gY': gY,
    }


# ==============================================================================
# 3. 6x6 Linearized Boussinesq Radiation-MHD Eigenvalue Solver
# ==============================================================================
def ti_matrix_eigs(kz, kp, wA, Om, NT, NY, gv, gT, gY, geta, p=1.0, m=1):
    """6x6 state-space matrix eigenvalues for polar m=1 Tayler modes
    with dual thermal (NT, gT) and lepton (NY, gY) stratification."""
    rk = (kz**2 + kp**2) / kz**2
    rp = kp / kz
    M = np.zeros((6, 6), dtype=complex)
    M[0, 0] = -gv
    M[0, 1] = 2.0 * Om
    M[0, 2] = 1j * m * wA
    M[0, 3] = -2.0 * wA
    M[1, 0] = -2.0 * Om / rk
    M[1, 1] = -gv
    M[1, 2] = (1.0 + p) * wA / rk
    M[1, 3] = 1j * m * wA
    M[1, 4] = -(rp * NT) / rk
    M[1, 5] = -(rp * NY) / rk
    M[2, 0] = 1j * m * wA
    M[2, 2] = -geta
    M[3, 0] = (1.0 - p) * wA
    M[3, 1] = 1j * m * wA
    M[3, 3] = -geta
    M[4, 1] = rp * NT
    M[4, 4] = -gT
    M[5, 1] = rp * NY
    M[5, 5] = -gY
    return np.linalg.eigvals(M)


def mag_quadratic_root(kz, kp, wA, Om, NT, NY, gv, gT, gY, geta, p=1.0):
    """Closed-form magnetostrophic quadratic root (diffusive-buoyancy regime gT,gY >> |sigma|)."""
    gB = (NT**2 / gT + NY**2 / gY) * (kp / kz)**2
    A_c = gv * (gv + gB) + 4.0 * Om**2
    B_c = ((4.0 - 2.0 * p) * gv + (3.0 - 2.0 * p) * gB - 8.0j * Om) * wA**2
    C_c = -(2.0 * p + 1.0) * wA**4
    disc = np.sqrt(B_c**2 - 4.0 * A_c * C_c)
    s1 = (-B_c + disc) / (2.0 * A_c) - geta
    s2 = (-B_c - disc) / (2.0 * A_c) - geta
    return s1 if s1.real >= s2.real else s2


def viscous_optimum(p):
    """Optimal u = gamma_v/(2*Om) and dimensionless peak growth rate for p in (-1/2, 3/2)."""
    def neg_rew(lu):
        u = 10.0**lu
        disc = ((2.0 - p) * u - 2.0j)**2 + (2.0 * p + 1.0) * (u**2 + 1.0)
        w = (-(2.0 - p) * u + 2.0j + np.sqrt(disc)) / (u**2 + 1.0)
        return -np.real(w)
    res = minimize_scalar(neg_rew, bounds=(-3.0, 2.0), method='bounded', options={'xatol': 1e-12})
    return 10.0**res.x, -res.fun


def analytic_buoyancy_optimum(p):
    """Exact cubic solution t^3 + 4 t^2 - 16 t - 16*(3 - 2p) = 0 for Peak I."""
    c_p = 3.0 - 2.0 * p
    t_star = brentq(lambda t: t**3 + 4.0 * t**2 - 16.0 * t - 16.0 * c_p, 1e-12, 100.0, xtol=1e-14)
    s_star = np.sqrt(t_star)
    b_star = s_star * np.sqrt((t_star + c_p) / (t_star + 4.0))
    y_star = s_star - b_star
    # gamma_B_opt / Omega = 4 b_star / (3 - 2p); gamma_max / (wA^2 / (4 Om)) = 2 y_star
    return t_star, 4.0 * b_star / c_p, 2.0 * y_star


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    print("========================================================================")
    print("PC-000073 VERIFICATION SUITE: RADIATION-MHD PNS TAYLER INSTABILITY")
    print("========================================================================")

    # --- CHECK 1: Transfer Function Identities & Limits ---
    print("\n[CHECK 1] Radiation Transfer Function Identities & Asymptotics")
    for x in [1e-4, 0.1, 1.0, 3.0, 10.0, 50.0]:
        iv, _ = quad(lambda mu: 0.75 * (1.0 - mu**2) * (x**2 * mu**2) / (1.0 + x**2 * mu**2),
                     -1.0, 1.0, epsabs=1e-13, epsrel=1e-12)
        it, _ = quad(lambda mu: 0.5 * (x**2 * mu**2) / (1.0 + x**2 * mu**2),
                     -1.0, 1.0, epsabs=1e-13, epsrel=1e-12)
        assert abs(phi_v(x) - iv) < 1e-12
        assert abs(phi_th(x, 0.0) - it) < 1e-12
        assert 0.0 < phi_v(x) < 1.0 and 0.0 < phi_th(x, 0.0) < 1.0
    assert abs(phi_v(1e-5) / (1e-10 / 5.0) - 1.0) < 1e-9
    assert abs(phi_th(1e-5, 0.8) / (1e-10 / 3.0) - 1.0) < 1e-9
    assert abs(phi_th(1e6, 0.8) - 0.2) < 1e-5
    x_half_v = brentq(lambda x: phi_v(x) - 0.5, 0.1, 10.0, xtol=1e-12)
    x_half_t = brentq(lambda x: phi_th(x, 0.0) - 0.5, 0.1, 10.0, xtol=1e-12)
    print(f"  Integral identities verified to <1e-12; low-k/high-k limits verified.")
    print(f"  Weak coefficients (g_A={g_A:.2f}): C_nc={C_nc:.4f}, C_cc={C_cc:.4f}, a_nc={a_nc:.4f} (|a_nc|/3={abs(a_nc)/3:.3f})")
    print(f"  Half-maximum optical depths: x_1/2(Phi_v) = {x_half_v:.6f}, x_1/2(Phi_th, w=0) = {x_half_t:.6f}")

    # --- CHECK 2: Non-Grey Boltzmann PNS Viscosity, Drag & T_crit Bracket ---
    print("\n[CHECK 2] Non-Grey PNS Neutrino Viscosity, Drag Rate & T_crit(P, p=1)")
    Om5 = 2.0 * np.pi / 5e-3
    Om20 = 2.0 * np.pi / 20e-3
    tr_full_13 = build_pns_transport(10.0, 1e13, eta_nu=0.0, block_cc=False)
    tr_full = build_pns_transport(10.0, 1e14, eta_nu=0.0, block_cc=False)
    tr_nc = build_pns_transport(10.0, 1e14, eta_nu=0.0, block_cc=True)
    tr_deg2 = build_pns_transport(10.0, 1e14, eta_nu=2.0, block_cc=False)
    tr_deg3 = build_pns_transport(10.0, 1e14, eta_nu=3.0, block_cc=False)
    # Verify density independence of Gamma_drag and agreement of nu_nu with Guilet et al. (2015)
    assert abs(tr_full['Gamma_drag'] / tr_full_13['Gamma_drag'] - 1.0) < 1e-12
    nu_gmj = 1.2e10
    nu_rel_diff = (tr_full_13['nu_nu'] - nu_gmj) / nu_gmj
    assert abs(nu_rel_diff) < 0.05
    print(f"  Optically-thick shear viscosity at T=10 MeV, rho=1e13 g/cm^3:")
    print(f"    Non-grey Boltzmann nu_nu = {tr_full_13['nu_nu']:.3e} cm^2/s vs GMJ15 {nu_gmj:.3e} cm^2/s ({100*nu_rel_diff:+.1f}%)")

    rows_tc = [
        ("Unblocked CC+NC (eta_nu=0)", tr_full['Gamma_drag']),
        ("Pure NC (complete CC block)", tr_nc['Gamma_drag']),
        ("Guilet, Muller & Janka (2015)", 6.0e3),
        ("Degenerate nu_e (eta_nu=2)", tr_deg2['Gamma_drag']),
        ("Degenerate nu_e (eta_nu=3)", tr_deg3['Gamma_drag']),
    ]
    for label, Gd10 in rows_tc:
        tc5 = 10.0 * (2.0 * Om5 / Gd10)**(1.0 / 6.0)
        tc20 = 10.0 * (2.0 * Om20 / Gd10)**(1.0 / 6.0)
        print(f"  {label:<30} | Gamma_drag(10MeV)={Gd10:9.3e} s^-1 | T_crit(5ms)={tc5:.3f} MeV | T_crit(20ms)={tc20:.3f} MeV")
    assert 5.3 < 10.0 * (2.0 * Om5 / tr_deg3['Gamma_drag'])**(1.0 / 6.0) < 8.7

    # --- CHECK 3: General-p Optima & 6x6 Matrix vs Magnetostrophic Quadratic ---
    print("\n[CHECK 3] General-p Optima (Peak II & Peak I) & 6x6 Matrix Agreement")
    print(f"  {'p':>5} | {'u_opt=gv/2Om':>12} {'g_visc/gref':>12} | {'t_star':>10} {'gB_opt/Om':>10} {'g_buoy/gref':>12} {'(u_opt)^(1/6)':>13}")
    u_min, u_max = 10.0, 0.0
    for p in [0.0, 0.5, 0.75, 1.0, 1.25, 1.4]:
        u_opt, rew = viscous_optimum(p)
        t_s, gB_Om, g_b_rel = analytic_buoyancy_optimum(p)
        u_min = min(u_min, u_opt)
        u_max = max(u_max, u_opt)
        print(f"  {p:5.2f} | {u_opt:12.6f} {2.0*rew:12.6f} | {t_s:10.6f} {gB_Om:10.6f} {g_b_rel:12.6f} {u_opt**(1/6):13.6f}")
        if p == 1.0:
            assert abs(u_opt - 1.0) < 1e-9
            assert abs(2.0 * rew - 1.0) < 1e-9
            assert abs(gB_Om - 5.269783) < 1e-5
            assert abs(g_b_rel - 0.845496) < 1e-5
            c_ad_1 = 1.0 / np.sqrt(g_b_rel)
            assert abs(c_ad_1 - 1.087537) < 1e-5
    max_tc_shift_pct = 100.0 * (1.0 - (u_min / u_max)**(1.0 / 6.0))
    print(f"  Max T_crit shift over p in [0, 1.4]: {max_tc_shift_pct:.2f}% (< 2.2%); adiabatic prefactor 1/sqrt(g_buoy/gref)|_(p=1) = {c_ad_1:.6f}")
    assert max_tc_shift_pct < 2.20

    # Verify 6x6 matrix vs closed-form magnetostrophic quadratic
    r0 = 1e6; kp0 = 1.0 / r0; rho0 = 1e14
    wA_14 = 1e14 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    for T_chk in [10.0, 5.0]:
        tr = build_pns_transport(T_chk, rho0)
        max_rel = 0.0
        for lk in np.linspace(-5.0, 0.0, 26):
            kz = 10.0**lk; k = np.hypot(kz, kp0)
            gv, gT, gY, ge = tr['gv'](k), tr['gT'](k), tr['gY'](k), tr['eta'] * k**2
            eigs = ti_matrix_eigs(kz, kp0, wA_14, Om5, 1e3, 1e3, gv, gT, gY, ge, p=1.0)
            s_mat = eigs[np.argmax(np.real(eigs))]
            s_q = mag_quadratic_root(kz, kp0, wA_14, Om5, 1e3, 1e3, gv, gT, gY, ge, p=1.0)
            max_rel = max(max_rel, abs(s_mat - s_q) / abs(s_mat))
        print(f"  6x6 matrix vs magnetostrophic quadratic (T={T_chk:4.1f} MeV, B=1e14 G): max rel err = {max_rel:.3e}")
        assert max_rel < 3e-3

    # --- CHECK 4: Asymptotic High-B Buoyancy-Diffusion Ceiling & nu_x Decoupling ---
    print("\n[CHECK 4] Asymptotic High-B Buoyancy-Diffusion Ceiling & Optically-Thin nu_x Decoupling")
    Om_t = 1000.0; kp_t = 1e-6; NT_t = 1e4; NY_t = 1e4; cT_t = 1e5; cY_t = 1e4
    for p_chk, wA_t in [(1.0, 100.0), (1.0, 300.0), (0.5, 300.0), (1.25, 300.0)]:
        g_ceil_ex = 0.25 * np.sqrt(3.0 - 2.0 * p_chk) * np.sqrt((NT_t**2 * cT_t + NY_t**2 * cY_t) / Om_t) * kp_t
        kz_res = np.sqrt((3.0 - 2.0 * p_chk) / (2.0 * p_chk + 1.0)) * np.hypot(NT_t, NY_t) * kp_t / wA_t
        res = minimize_scalar(
            lambda lk: -np.max(np.real(ti_matrix_eigs(10**lk, kp_t, wA_t, Om_t, NT_t, NY_t,
                                                      0.0, cT_t*(10**(2*lk)+kp_t**2), cY_t*(10**(2*lk)+kp_t**2), 0.0, p=p_chk))),
            bounds=(np.log10(kz_res) - 0.1, np.log10(kz_res) + 0.1), method='bounded'
        )
        rel_err = abs(-res.fun - g_ceil_ex) / g_ceil_ex
        print(f"  Asymptotic check (p={p_chk:4.2f}, wA={wA_t:5.1f}): kz_num/kz_res={10**res.x/kz_res:.5f}, "
              f"g_num={-res.fun:.6f} vs g_ceil={g_ceil_ex:.6f} (err={rel_err:.3e})")
        if p_chk == 1.0 and wA_t == 300.0:
            assert rel_err < 1e-3 and abs(10**res.x / kz_res - 1.0) < 1e-3
        elif wA_t == 300.0:
            assert rel_err < 3e-3 and abs(10**res.x / kz_res - 1.0) < 1e-3

    # Full FD ceiling vs optically-thick formula in cooling PNS (rho=1e14, B=1e16 G, P=5ms)
    wA_16 = 1e16 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    for T_chk in [5.0, 2.0, 1.0, 0.5]:
        tr = build_pns_transport(T_chk, rho0)
        g_thick = 0.25 * np.sqrt((1e6 * tr['chi_T'] + 1e6 * tr['chi_Y']) / Om5) * kp0
        lks = np.linspace(np.log10(kp0), -3.5, 140)
        gs = [np.max(np.real(ti_matrix_eigs(10**lk, kp0, wA_16, Om5, 1e3, 1e3,
              tr['gv'](np.hypot(10**lk, kp0)), tr['gT'](np.hypot(10**lk, kp0)),
              tr['gY'](np.hypot(10**lk, kp0)), tr['eta']*(10**(2*lk)+kp0**2), p=1.0))) for lk in lks]
        g_ex = max(gs)
        print(f"  PNS high-B ceiling (rho=1e14, B=1e16 G, T={T_chk:3.1f} MeV): "
              f"g_FD={g_ex:.3f} s^-1 vs g_thick={g_thick:.3f} s^-1 (ratio={g_ex/g_thick:.3f})")
        assert g_ex <= g_thick * 1.01

    # --- CHECK 5: Solid-Angle Extinction & Discontinuous Scale Bifurcation Across T_crit ---
    print("\n[CHECK 5] Solid-Angle Extinction of Peak II & Scale Bifurcation Across T_crit")
    T_crit_5ms = 10.0 * (2.0 * Om5 / tr_full['Gamma_drag'])**(1.0 / 6.0)
    for T_chk in [10.0, 7.0, 5.0, 3.0]:
        f_II = min(1.0, (T_chk / T_crit_5ms)**6)
        th_deg = np.degrees(np.arccos(f_II))
        print(f"  P=5ms, T={T_chk:4.1f} MeV: f_II = {100.0*f_II:6.2f}%, polar dead zone 0 <= theta < {th_deg:5.1f} deg")
    assert min(1.0, (5.0 / T_crit_5ms)**6) < 0.08
    assert min(1.0, (3.0 / T_crit_5ms)**6) < 0.004

    # Verify 6x6 spectrum discontinuous jump in dominant scale across T_crit -> T_jump (B=1e15 G, rho=1e14, P=5ms)
    _, _, g_buoy_1 = analytic_buoyancy_optimum(1.0)
    u_jump = (1.0 - np.sqrt(1.0 - g_buoy_1**2)) / g_buoy_1
    T_jump_ratio = u_jump**(1.0 / 6.0)
    print(f"  Low-B drag-to-Peak-I crossover: u_jump = {u_jump:.6f}, T_jump / T_crit = {T_jump_ratio:.4f} "
          f"(T_jump(5ms) = {T_jump_ratio*T_crit_5ms:.3f} MeV)")
    wA_15 = 1e15 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    gref_15 = wA_15**2 / (4.0 * Om5)
    lks_full = np.linspace(-6.0, 3.5, 320)
    lr_by_T = {}
    for T_chk in [15.0, 10.0, 7.0, 5.0, 3.0]:
        tr = build_pns_transport(T_chk, rho0)
        gs = np.array([np.max(np.real(ti_matrix_eigs(10**lk, kp0, wA_15, Om5, 1e3, 1e3,
            tr['gv'](np.hypot(10**lk, kp0)), tr['gT'](np.hypot(10**lk, kp0)),
            tr['gY'](np.hypot(10**lk, kp0)), tr['eta']*(10**(2*lk)+kp0**2), p=1.0))) for lk in lks_full])
        imax = int(np.argmax(gs))
        kz_best = 10.0**lks_full[imax]
        lr_by_T[T_chk] = 1.0 / kz_best
        print(f"  Dominant 6x6 mode (rho=1e14, P=5ms, B=1e15 G, T={T_chk:4.1f} MeV): "
              f"l_r={1.0/kz_best:9.2e} cm, g/gref={gs[imax]/gref_15:.3f}")
    up_jump = lr_by_T[5.0] / lr_by_T[10.0]
    drag_to_I = lr_by_T[5.0] / lr_by_T[7.0]
    print(f"  Upward scale jump across T_crit -> T_jump (B=1e15 G): {up_jump:.0f}x (10->5 MeV), {drag_to_I:.1e}x (7->5 MeV)")
    assert lr_by_T[10.0] < 1.0e2 and lr_by_T[5.0] > 5.0e4 and up_jump > 800.0 and drag_to_I > 1e5

    # Also check B = 3e15 G (> B_crit^mic at T = 5 MeV): downward scale collapse to Peak III (~130 um)
    wA_315 = 3e15 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    gref_315 = wA_315**2 / (4.0 * Om5)
    lr_hiB = {}
    for T_chk in [10.0, 5.0]:
        tr = build_pns_transport(T_chk, rho0)
        gs = np.array([np.max(np.real(ti_matrix_eigs(10**lk, kp0, wA_315, Om5, 1e3, 1e3,
            tr['gv'](np.hypot(10**lk, kp0)), tr['gT'](np.hypot(10**lk, kp0)),
            tr['gY'](np.hypot(10**lk, kp0)), tr['eta']*(10**(2*lk)+kp0**2), p=1.0))) for lk in lks_full])
        imax = int(np.argmax(gs))
        kz_best = 10.0**lks_full[imax]
        lr_hiB[T_chk] = 1.0 / kz_best
        print(f"  Dominant 6x6 mode (rho=1e14, P=5ms, B=3e15 G, T={T_chk:4.1f} MeV): "
              f"l_r={1.0/kz_best:9.2e} cm, g/gref={gs[imax]/gref_315:.3f}")
    dn_jump = lr_hiB[10.0] / lr_hiB[5.0]
    print(f"  Downward scale collapse across T_crit (B=3e15 G, T=10 -> 5 MeV): {dn_jump:.0f}x")
    assert dn_jump > 3000.0

    # --- CHECK 6: Strict Damping of Inertial-Wave (IW) Branch Across PNS Space ---
    print("\n[CHECK 6] Strict Stability of Inertial-Wave (IW) Branch Across PNS Space")
    max_iw = -1e99
    for rho_g in [1e12, 1e13, 1e14]:
        for T_g in [20.0, 10.0, 5.0, 2.0, 1.0, 0.5]:
            tr = build_pns_transport(T_g, rho_g)
            for P_g in [2.0, 5.0, 20.0]:
                Om_g = 2.0 * np.pi / (P_g * 1e-3)
                for B_g in [1e13, 1e14, 1e15, 5e15]:
                    wA_g = B_g / (1e6 * np.sqrt(4.0 * np.pi * rho_g))
                    if wA_g > 0.3 * Om_g:
                        continue
                    for lk in np.linspace(-6.0, 4.0, 31):
                        kz = 10.0**lk; k = np.hypot(kz, 1e-6)
                        eigs = ti_matrix_eigs(kz, 1e-6, wA_g, Om_g, 1e3, 1e3,
                                              tr['gv'](k), tr['gT'](k), tr['gY'](k), tr['eta'] * k**2, p=1.0)
                        for z in eigs:
                            if abs(z.imag) > 0.5 * Om_g:
                                max_iw = max(max_iw, z.real)
    print(f"  Max Re(sigma_IW) across entire PNS parameter grid = {max_iw:+.4e} s^-1 (< 0 everywhere)")
    assert max_iw < 0.0

    # --- CHECK 7: Microscopic-Viscosity (Peak III) Dynamo No-Go Theorem ---
    print("\n[CHECK 7] Peak III (Microscopic Viscosity) Resistive Threshold & Dynamo No-Go")
    for P_ms in [5.0, 20.0]:
        Om_p = 2.0 * np.pi / (P_ms * 1e-3)
        nu_req = (2.0 * np.sqrt(2.0) * 1e6 * 1e-4 * np.sqrt(Om_p))**(2.0 / 3.0)
        print(f"  Required nu_mic for q_min^mic <= 1 (r=10km, eta=1e-4, P={P_ms:4.1f}ms): nu_mic >= {nu_req:.1f} cm^2/s")
        for rho_g in [1e13, 1e14]:
            for T_g in [5.0, 2.0, 1.0]:
                tr = build_pns_transport(T_g, rho_g)
                kz_m = np.sqrt(2.0 * Om_p / tr['nu_mic'])
                B_cr = 1e6 * np.sqrt(4.0 * np.pi * rho_g) * Om_p * np.sqrt(8.0 / tr['Pm_mic'])
                q_min = 2.0 * kz_m * 1e6 / tr['Pm_mic']
                print(f"    rho={rho_g:.0e}, T={T_g:3.1f}MeV, P={P_ms:4.1f}ms | nu_mic={tr['nu_mic']:.2e} cm^2/s | "
                      f"l_r={1e4/kz_m:6.1f} um | B_crit^mic={B_cr:.2e} G | q_min^mic={q_min:.2e}")
                assert q_min > 400.0 and tr['nu_mic'] < nu_req / 50.0

    # --- CHECK 8: Conditional Magnetostrophic Dynamo Saturation & SNR Bounds ---
    print("\n[CHECK 8] Conditional Magnetostrophic Saturation (Peak II vs Peak I) & SNR Constraints")
    _, b_star_1, g_b_rel_1 = analytic_buoyancy_optimum(1.0)
    c_star_1 = g_b_rel_1 / 4.0

    for label, rho_g, r_g in [
        ("Inner PNS (rho=1e14, r=10km)", 1e14, 1.0e6),
        ("Outer Mantle (rho=1e13, r=12km)", 1e13, 1.2e6),
    ]:
        Om_h = 2.0 * np.pi / 5e-3
        tr_h = build_pns_transport(15.0, rho_g)
        kz_II = brentq(lambda k: tr_h['gv_rad'](k) - 2.0 * Om_h, 1e-6, 1e1)
        wA_II = 2.0 * Om_h / np.sqrt(kz_II * r_g)
        B_phi_II = r_g * np.sqrt(4.0 * np.pi * rho_g) * wA_II
        B_r_II = B_phi_II / (kz_II * r_g)
        print(f"  {label}:")
        print(f"    Hot Peak II  (T=15MeV, P= 5ms, q=1): l_r={1/kz_II/1e2:5.2f} m, "
              f"B_phi={B_phi_II:.2e} G, B_r={B_r_II:.2e} G, B_r/B_phi={1/(kz_II*r_g):.2e}")
        assert B_r_II < 1e13 and B_phi_II > 5e14

        tr_c = build_pns_transport(5.0, rho_g)
        kp_g = 1.0 / r_g
        inv_chi_eff = 1e6 / tr_c['chi_T'] + 1e6 / tr_c['chi_Y']
        for P_c in [5.0, 20.0]:
            Om_c = 2.0 * np.pi / (P_c * 1e-3)
            kz_I = (inv_chi_eff * kp_g**2 / (b_star_1 * Om_c))**0.25
            g_ceil = 0.25 * np.sqrt((1e6 * tr_c['chi_T'] + 1e6 * tr_c['chi_Y']) / Om_c) * kp_g
            W_I = Om_c / (kz_I * r_g)
            D_buoy = g_ceil / W_I
            B_ad = r_g * np.sqrt(4.0 * np.pi * rho_g) * np.sqrt(g_ceil * Om_c / c_star_1)
            B_r_I_at_ad = B_ad / (kz_I * r_g)
            print(f"    Cool Peak I  (T= 5MeV, P={P_c:2.0f}ms, q=1): l_r={1/kz_I/1e5:5.2f} km, "
                  f"g_ceil={g_ceil:5.2f} s^-1, D_buoy={D_buoy:.3f}, B_ad={B_ad:.2e} G, "
                  f"B_r(B_ad)={B_r_I_at_ad:.2e} G, B_r/B_phi={1/(kz_I*r_g):.3f}")
            assert B_r_I_at_ad > 1e14
        # Spin period where D_buoy = 1 (since D_buoy ~ P^(7/4))
        P_D1 = 20.0 * (1.0 / D_buoy)**(4.0 / 7.0)
        print(f"    Self-closure D_buoy = 1 (T=5MeV, q=1) reached at P = {P_D1:.1f} ms")

    # Rotational energies and SNR rotational energy bounds (I_NS = 1.4e45 g cm^2)
    I_NS = 1.4e45
    E_rot_10 = 0.5 * I_NS * (2.0 * np.pi / 10e-3)**2
    E_rot_20 = 0.5 * I_NS * (2.0 * np.pi / 20e-3)**2
    print(f"  NS rotational energy (I_NS=1.4e45): E_rot(10ms)={E_rot_10:.2e} erg, E_rot(20ms)={E_rot_20:.2e} erg")
    snrs = [
        ("Kes 73 (Zhou+2019)",    "1E 1841-045",   7.0e14, 5.4e50),
        ("Kes 73 (B&R 2017)",     "1E 1841-045",   7.0e14, 1.9e51),
        ("CTB 109 (Zhou+2019)",   "1E 2259+586",   5.9e13, 1.7e51),
        ("N49 (Zhou+2019)",       "SGR 0526-66",   5.6e14, 1.0e50),
        ("N49 (Vink&Kuiper 2006)","SGR 0526-66",   5.6e14, 1.0e51),
        ("G57.2+0.8 (Zhou+2020)", "SGR 1935+2154", 2.2e14, 1.5e50),
    ]
    print("  Observed Magnetar-Hosting SNR Rotational Bounds (I_NS = 1.4e45 g cm^2):")
    for snr, mag, Bdip, Esn in snrs:
        Om_max = np.sqrt(2.0 * Esn / I_NS)
        P_min_ms = (2.0 * np.pi / Om_max) * 1e3
        T_crit_FD = 10.0 * (2.0 * Om_max / tr_full['Gamma_drag'])**(1.0 / 6.0)
        T_crit_GMJ = 10.0 * (2.0 * Om_max / 6.0e3)**(1.0 / 6.0)
        print(f"    {snr:<22} ({mag:<13}, Bdip={Bdip:.1e} G, E_SN={Esn:.1e} erg): "
              f"P_min={P_min_ms:5.2f} ms, T_crit(FD/GMJ)={T_crit_FD:.2f}/{T_crit_GMJ:.2f} MeV")
        assert P_min_ms > 3.5 and 6.0 < T_crit_FD < 8.5

    print("\nALL CHECKS AND ASSERTIONS PASSED SUCCESSFULLY.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
