#!/usr/bin/env python3
"""
Verification script for PC-004781:
"Physical origin and progenitor dependence of radio pulsar and magnetar magnetic fields"

Uses only Python standard library, NumPy, and SciPy (no network access).
Reproduces every analytical identity, numerical table, regime boundary, and assertion
reported in SOLUTION.md.
"""

import sys
import numpy as np
from scipy import special, optimize, integrate, stats

# ---------------------------------------------------------------------------
# Fundamental constants (CGS) and published reference parameters
# ---------------------------------------------------------------------------
G = 6.67430e-8            # cm^3 g^-1 s^-2
c = 2.99792458e10         # cm s^-1
M_sun = 1.98847e33        # g
R_sun = 6.957e10          # cm
DAY = 86400.0             # s

# Canonical cold NS and pre-collapse iron core benchmarks
R_NS = 1.2e6              # 12 km (Raynaud et al. 2020)
I_NS_STD = 1.5e45         # g cm^2 (1.4 M_sun, 12 km NS)
I_NS_LOW = 1.0e45         # g cm^2 (compact 10 km benchmark)
R_NS_LOW = 1.0e6          # 10 km
R_FE = 1.5e8              # 1500 km canonical pre-collapse iron core radius

# Published observational benchmarks
B_MAG_MIN = 3.0e14        # G (Beniamini et al. 2019 lower typical birth dipole)
B_MAG_MAX = 1.0e15        # G (Beniamini et al. 2019 upper typical birth dipole)
I22_LOGB_MU, I22_LOGB_SIG = 12.44, 0.44   # Igoshev et al. (2022) SNR-paired radio pulsars
I22_LOGP_MU, I22_LOGP_SIG = -1.04, 0.53   # log10(P0 / s), Igoshev et al. (2022)
FK06_LOGB_MU, FK06_LOGB_SIG = 12.65, 0.55 # Faucher-Giguere & Kaspi (2006)
FK06_P_MU_MS, FK06_P_SIG_MS = 300.0, 150.0

# Published 2020-2025 PNS dynamo calibrations
J_CONV_LATE = 9.0e14      # cm^2/s (Raynaud et al. 2020, t=5s, R=12km, Phi0=4e51 erg/s)
J_CONV_EARLY = 4.0e15     # cm^2/s (Raynaud et al. 2020, R=20km, P~6ms strong-branch saturation)
B_TOR_CONV_MAX = 1.0e16   # G (Raynaud et al. 2020 convective dynamo toroidal ceiling)
B_TOR_TS_MAX = 3.0e16     # G (Barrere et al. 2022, 2025 Tayler-Spruit toroidal ceiling)
F_DIP_MRI_LOW = 0.043     # Reboul-Salze et al. (2022) MRI dipole fraction
F_DIP_MRI_HIGH = 0.050    # Reboul-Salze et al. (2021) MRI dipole fraction
P_TS_FULLER_MS = 28.0     # ms (Barrere et al. 2022 Fuller-branch magnetar limit)
M_FB_FULLER = 1.1e-2      # M_sun (Barrere et al. 2022 Fuller-branch fallback mass threshold)
P_TS_SPRUIT_MS = 8.0      # ms (Barrere et al. 2022 Spruit-branch magnetar limit)
M_FB_SPRUIT = 4.0e-2      # M_sun (Barrere et al. 2022 Spruit-branch fallback mass threshold)

# Cutler (2002) normal-fluid toroidal ellipticity coefficient: eps_B = kappa_eps * (B_tor / 1e15 G)^2
KAPPA_EPS_STD = 1.0e-6    # Cutler (2002)
KAPPA_EPS_OPT = 1.6e-6    # Upper perturbative coefficient (Cutler 2002 / Haskell et al. 2008)


# ===========================================================================
# PART 1: SPHERICAL-SHELL TURBULENT INDUCTION BVP & FOSSIL FIELD BOUNDARIES
# ===========================================================================
def bessel_secular(x, ell, f_shell):
    """Exact secular determinant j_{l-1}(x) y_l(f_shell x) - y_{l-1}(x) j_l(f_shell x) = 0."""
    return (special.spherical_jn(ell - 1, x) * special.spherical_yn(ell, f_shell * x)
            - special.spherical_yn(ell - 1, x) * special.spherical_jn(ell, f_shell * x))


def first_bessel_root(ell, f_shell):
    """Smallest positive root x_{l,1} = k_{l,1} r_o of bessel_secular."""
    x_max = max(20.0 / (1.0 - f_shell), 3.0 * ell + 15.0)
    xs = np.linspace(1.0e-3, x_max, 60000)
    vals = bessel_secular(xs, ell, f_shell)
    idx = np.where(np.sign(vals[:-1]) * np.sign(vals[1:]) < 0)[0][0]
    return optimize.brentq(bessel_secular, xs[idx], xs[idx + 1], args=(ell, f_shell), xtol=1e-14)


def verify_bessel_bvp():
    """Verify recurrence identity, ODE/BC satisfaction, and finite-difference PDE agreement."""
    # 1. Outer BC recurrence identity: (l+1) z_l(x) + x z_l'(x) = x z_{l-1}(x)
    for ell in [1, 2, 3, 5, 10]:
        x = 3.7
        for z_fn in (special.spherical_jn, special.spherical_yn):
            lhs = (ell + 1) * z_fn(ell, x) + x * z_fn(ell, x, derivative=True)
            rhs = x * z_fn(ell - 1, x)
            assert abs(lhs - rhs) / max(1.0, abs(rhs)) < 1e-13

    # 2. Independent finite-difference PDE discretization check (N=250 grid points)
    max_ss_err = 0.0
    max_eig_err = 0.0
    f_shell = 0.5
    for ell in [1, 2, 3, 5]:
        N = 250
        r_o = 1.0
        r_i = f_shell * r_o
        r = np.linspace(r_i, r_o, N)
        dr = r[1] - r[0]
        M = N - 1
        A = np.zeros((M, M))
        b = np.zeros(M)
        for j in range(M):
            i = j + 1
            ri = r[i]
            diag = -2.0 / dr**2 - ell * (ell + 1) / ri**2
            if i < N - 1:
                A[j, j] = diag
                if j > 0:
                    A[j, j - 1] = 1.0 / dr**2
                else:
                    b[j] += 1.0 / dr**2
                A[j, j + 1] = 1.0 / dr**2
            else:
                A[j, j - 1] = 2.0 / dr**2
                A[j, j] = diag - (2.0 / dr) * (ell / r_o)
        S_inf_num = np.linalg.solve(A, -b)
        S_inf_exact = (r_i / r[1:])**ell
        ss_err = np.max(np.abs(S_inf_num - S_inf_exact)) / np.max(np.abs(S_inf_exact))
        lam1_num = -np.max(np.real(np.linalg.eigvals(A)))
        lam1_exact = first_bessel_root(ell, f_shell)**2
        eig_err = abs(lam1_num - lam1_exact) / lam1_exact
        assert ss_err < 2.0e-5, f"Steady-state error {ss_err} for ell={ell}"
        assert eig_err < 1.0e-4, f"Eigenvalue error {eig_err} for ell={ell}"
        max_ss_err = max(max_ss_err, ss_err)
        max_eig_err = max(max_eig_err, eig_err)
    return max_ss_err, max_eig_err


# ===========================================================================
# PART 2: COUPLED EM + GW SPIN-DOWN & ARNETT-KASEN-BILDSTEN TRAPPING
# ===========================================================================
def E_rot(P_ms, I=I_NS_STD):
    omega = 2.0 * np.pi / (P_ms * 1.0e-3)
    return 0.5 * I * omega**2


def E_eq_gw_em(B_eq, B_tor, f_mag=2.0, R=R_NS, I=I_NS_STD, kappa_eps=KAPPA_EPS_STD):
    eps_B = kappa_eps * (B_tor / 1.0e15)**2
    A_EM = f_mag * B_eq**2 * R**6 / c**3
    A_GW = (32.0 * G / (5.0 * c**5)) * I**2 * eps_B**2
    omega_eq_sq = A_EM / A_GW
    return 0.5 * I * omega_eq_sq


def E_EM_inj_min(P_ms, B_eq, B_tor, f_mag=2.0, R=R_NS, I=I_NS_STD, kappa_eps=KAPPA_EPS_STD):
    E0 = E_rot(P_ms, I=I)
    Eeq = E_eq_gw_em(B_eq, B_tor, f_mag=f_mag, R=R, I=I, kappa_eps=kappa_eps)
    return Eeq * np.log1p(E0 / Eeq)


def B_tor_min_gw_escape(P_ms, B_eq, E_SNR, f_mag=2.0, R=R_NS, I=I_NS_STD, kappa_eps=KAPPA_EPS_STD):
    """Exact minimum internal toroidal field B_tor such that E_EM,inj^min <= E_SNR."""
    E0 = E_rot(P_ms, I=I)
    if E0 <= E_SNR:
        return 0.0
    log_Eeq_max = optimize.brentq(
        lambda x: (10.0**x) * np.log1p(E0 / (10.0**x)) - E_SNR,
        35.0, 58.0, xtol=1e-13
    )
    Eeq_max = 10.0**log_Eeq_max
    pref = 5.0 * f_mag * c**2 * R**6 / (64.0 * G * I)
    eps_min = np.sqrt(pref * B_eq**2 / Eeq_max)
    return 1.0e15 * np.sqrt(eps_min / kappa_eps)


def verify_em_gw_theorem():
    """Verify inclination monotonicity, closed-form integral vs quadrature & time-domain ODE."""
    # 1. Monotonicity of L_GW / L_EM in u = sin^2(chi) on (0, 1]
    u = np.linspace(1.0e-5, 1.0, 2000)
    g_FF = u * (1.0 + 15.0 * u) / (1.0 + u)
    g_vac = 1.0 + 15.0 * u
    # Exact analytical derivative of g_FF(u) = (1 + 30u + 15u^2) / (1+u)^2 > 0
    dg_FF = (1.0 + 30.0 * u + 15.0 * u**2) / (1.0 + u)**2
    assert np.all(dg_FF > 0.0)
    assert np.all(np.diff(g_FF) > 0.0) and np.all(np.diff(g_vac) > 0.0)
    assert abs(g_FF[-1] - 8.0) < 1e-14 and abs(g_vac[-1] - 16.0) < 1e-14

    # 2. Verify closed-form integral against quadrature and time-domain ODE integration
    P_ms, B_eq, B_tor = 2.0, 5.0e14, 1.0e17
    f_mag, R, I, ke = 2.0, R_NS, I_NS_STD, KAPPA_EPS_STD
    eps_B = ke * (B_tor / 1.0e15)**2
    A_EM = f_mag * B_eq**2 * R**6 / c**3
    A_GW = (32.0 * G / (5.0 * c**5)) * I**2 * eps_B**2
    w0 = 2.0 * np.pi / (P_ms * 1.0e-3)
    E_ana = E_EM_inj_min(P_ms, B_eq, B_tor, f_mag=f_mag, R=R, I=I, kappa_eps=ke)
    E_quad, _ = integrate.quad(lambda w: I * w / (1.0 + (A_GW / A_EM) * w**2), 0.0, w0, epsrel=1e-12)
    rel_quad = abs(E_quad - E_ana) / E_ana
    assert rel_quad < 1e-11

    # Time-domain ODE in dimensionless tau = t / t_0 to avoid floating-point scale issues
    t0 = I / (2.0 * A_EM * w0**2)
    a_ratio = (A_GW / A_EM) * w0**2
    def rhs(tau, y):
        x, e_em, e_gw = y  # x = omega / w0, e = E / E0
        l_em = x**4
        l_gw = a_ratio * x**6
        dx = -0.5 * (l_em + l_gw) / x
        return [dx, l_em, l_gw]
    sol = integrate.solve_ivp(rhs, [0.0, 1.0e5], [1.0, 0.0, 0.0], method='Radau', rtol=1e-11, atol=1e-14)
    x_end = sol.y[0, -1]
    e_rem_em = (1.0 / a_ratio) * np.log1p(a_ratio * x_end**2)
    E_ode = E_rot(P_ms, I=I) * (sol.y[1, -1] + e_rem_em)
    rel_ode = abs(E_ode - E_ana) / E_ana
    assert rel_ode < 1e-9
    return rel_quad, rel_ode


def f_kin_akb(x):
    """
    Exact Arnett-Kasen-Bildsten SNR kinetic trapping efficiency for magnetic dipole spin-down
    L_EM(t) = (E0 / t_p) (1 + t / t_p)^(-2) with x = t_p / t_diff:
      f_kin(x) = 1 - int_0^inf [sqrt(pi/2) x s erfcx(x s / sqrt(2)) / (1 + s)^2] ds.
    """
    def integrand(s):
        u = x * s / np.sqrt(2.0)
        return np.sqrt(np.pi) * u * special.erfcx(u) / (1.0 + s)**2
    f_rad, _ = integrate.quad(integrand, 0.0, np.inf, limit=250, epsrel=1e-11)
    return 1.0 - f_rad, f_rad


def verify_akb_theorem():
    """Verify exact AKB kinetic-trapping integral against direct ODE integration in log-time."""
    max_err = 0.0
    for x in [0.01, 0.05, 0.2]:
        # Integrate in u_t = ln(t / t_p) so t = t_p exp(u_t), dt = t du_t (avoids t=0 stiffness)
        def rhs(u_t, y):
            t_over_tp = np.exp(u_t)
            t_over_td = x * t_over_tp
            E_int, E_kin, E_rad = y
            L_em_t = t_over_tp / (1.0 + t_over_tp)**2  # t * L_em(t) / E0
            pdv_t = E_int                              # t * (E_int / t)
            lrad_t = (t_over_td**2) * E_int            # t * (t / t_diff^2) E_int
            return [L_em_t - pdv_t - lrad_t, pdv_t, lrad_t]
        u_start = -16.0  # t_0 / t_p = e^-16 ~ 1.1e-7
        t0_tp = np.exp(u_start)
        y0 = [0.5 * t0_tp, 0.5 * t0_tp, 0.0]
        u_end = np.log(200.0 / x)  # t_end = 200 t_diff
        sol = integrate.solve_ivp(rhs, [u_start, u_end], y0, method='Radau', rtol=1e-11, atol=1e-14)
        e_tail = 1.0 / (1.0 + np.exp(u_end))
        f_kin_ode = sol.y[1, -1]
        f_rad_ode = sol.y[2, -1] + sol.y[0, -1] + e_tail
        f_kin_ana, _ = f_kin_akb(x)
        assert abs(f_kin_ode + f_rad_ode - 1.0) < 1e-10
        err = abs(f_kin_ode - f_kin_ana)
        assert err < 1e-6, f"AKB ODE mismatch at x={x}: {f_kin_ode} vs {f_kin_ana}"
        max_err = max(max_err, err)
    return max_err


# ===========================================================================
# MAIN COMPUTATION & ASSERTION SUITE
# ===========================================================================
def main():
    print("=============================================================================")
    print("PC-004781 VERIFICATION SUITE")
    print("=============================================================================")

    # --- 1. Spherical-shell BVP verification ---
    ss_err, eig_err = verify_bessel_bvp()
    print(f"[PASS] Spherical-shell BVP verified (max FD steady-state err={ss_err:.2e}, eig err={eig_err:.2e})")

    print("\n1. Spherical-Shell Eigenvalues x_{l,1} = k_{l,1} r_o and Laplace Shielding T_fossil(l) = f_i^(l+2):")
    print(f"{'ell':>3} | {'x(0.4)':>9} | {'x(0.5)':>9} | {'x(0.6)':>9} | {'T(0.4)':>10} | {'T(0.5)':>10} | {'T(0.6)':>10}")
    x_table = {}
    for ell in [1, 2, 3, 4, 5, 10]:
        vals = [first_bessel_root(ell, fr) for fr in (0.4, 0.5, 0.6)]
        x_table[ell] = vals
        print(f"{ell:3d} | {vals[0]:9.5f} | {vals[1]:9.5f} | {vals[2]:9.5f} | "
              f"{0.4**(ell+2):10.4e} | {0.5**(ell+2):10.4e} | {0.6**(ell+2):10.4e}")
    assert abs(x_table[1][1] - 4.05752) < 1e-4
    assert abs(x_table[2][1] - 5.05284) < 1e-4
    assert abs(x_table[10][1] - 13.92189) < 1e-4

    print("\n2. Dynamical Fossil-Survival Threshold B_seed,surv and Erasure Timescale tau_erase(ell=1):")
    x1_05 = x_table[1][1]
    pns_models = [
        ("Early PNS  (t~0.5-1s, R=20km, Phi0=1e52, rho=5e13)", 2.0e6, 1.0e52, 5.0e13),
        ("Mid PNS    (t~2s,     R=15km, Phi0=6e51, rho=8e13)", 1.5e6, 6.0e51, 8.0e13),
        ("Late PNS   (t~5s,     R=12km, Phi0=4e51, rho=1e14)", 1.2e6, 4.0e51, 1.0e14),
        ("Low-M PNS  (9 Msun,   R=15km, Phi0=1e51, rho=6e13)", 1.5e6, 1.0e51, 6.0e13),
        ("High-M PNS (25 Msun,  R=18km, Phi0=2e52, rho=8e13)", 1.8e6, 2.0e52, 8.0e13),
    ]
    surv_vals = []
    tau_vals = []
    for label, R_pns, Phi_0, rho_c in pns_models:
        r_o = 0.9 * R_pns
        r_i = 0.5 * r_o
        r_c = 0.5 * (r_i + r_o)
        D = r_o - r_i
        v_c = (Phi_0 / (4.0 * np.pi * r_c**2 * rho_c))**(1.0 / 3.0)
        B_eq_c = np.sqrt(4.0 * np.pi * rho_c) * v_c
        B_surv = B_eq_c * (R_pns / R_FE)**2
        eta_Hp = (1.0 / 3.0) * v_c * (0.3 * D)
        k1 = x1_05 / r_o
        tau_Hp = 1.0 / (eta_Hp * k1**2)
        tau_1e13 = 1.0 / (1.0e13 * k1**2)
        surv_vals.append(B_surv)
        tau_vals.append(tau_Hp)
        print(f"  {label}")
        print(f"    v_c={v_c/1e8:.2f}e8 cm/s | B_eq,conv={B_eq_c:.2e} G | B_seed,surv={B_surv:.2e} G | "
              f"eta_turb={eta_Hp:.2e} cm^2/s | tau_erase={tau_Hp*1e3:.1f} ms (eta=1e13: {tau_1e13*1e3:.1f} ms)")
    assert 2.5e11 < min(surv_vals) < 3.5e11
    assert 1.0e12 < max(surv_vals) < 1.2e12
    assert max(tau_vals) < 0.02  # all << 10-30 s convective lifetime

    print("\n3. Radio Pulsar & Magnetar Fossil-Flux Shortfalls (R_Fe=1500 km -> R_NS=12 km):")
    comp_NS = (R_FE / R_NS)**2
    assert abs(comp_NS - 15625.0) < 1e-9
    for f_i in [0.4, 0.5, 0.6, 1.0]:
        B_fos_1e8 = 1.0e8 * comp_NS * f_i**3
        logB = np.log10(B_fos_1e8)
        f_I22 = 1.0 - stats.norm.cdf((logB - I22_LOGB_MU) / I22_LOGB_SIG)
        f_FK06 = 1.0 - stats.norm.cdf((logB - FK06_LOGB_MU) / FK06_LOGB_SIG)
        B_seed_mag = B_MAG_MIN / (comp_NS * f_i**3)
        Phi_mag = np.pi * R_FE**2 * B_seed_mag
        B_ms_full = Phi_mag / (np.pi * (5.0 * R_sun)**2)
        B_ms_core = Phi_mag / (np.pi * (1.5 * R_sun)**2)
        print(f"  f_i={f_i:.1f}: B_dip(B_r=1e8G)={B_fos_1e8:.2e} G | Exceeds fossil: "
              f"{100*f_I22:.2f}% (I22), {100*f_FK06:.2f}% (FK06) | "
              f"3e14G mag req B_seed={B_seed_mag:.2e} G (MS B*>={B_ms_full/1e3:.1f} kG full / {B_ms_core/1e3:.1f} kG core)")
        if f_i == 0.5:
            assert f_I22 > 0.995 and f_FK06 > 0.993
            assert abs(B_seed_mag - 1.536e11) / 1.536e11 < 1e-3
            assert B_ms_full > 28.0e3 and B_ms_core > 315.0e3

    # Viscous MRI seed-field gate (Guilet, Muller & Janka 2015: B_comp >= 1e12..1e14 G at R_PNS=20km)
    comp_20km = (R_FE / 2.0e6)**2
    B_seed_mri_lo = 1.0e12 / comp_20km
    B_seed_mri_hi = 1.0e14 / comp_20km
    print(f"  Viscous MRI seed-field gate (R_PNS=20km, comp={comp_20km:.0f}): "
          f"B_comp=1e12..1e14 G => B_seed={B_seed_mri_lo:.2e}..{B_seed_mri_hi:.2e} G")
    assert abs(B_seed_mri_lo - 1.778e8) / 1.778e8 < 1e-2

    # --- 2. Coupled EM+GW theorem & AKB kinetic trapping ---
    rel_quad, rel_ode = verify_em_gw_theorem()
    akb_err = verify_akb_theorem()
    print(f"\n[PASS] Coupled EM+GW spin-down theorem verified (quad err={rel_quad:.2e}, ODE err={rel_ode:.2e})")
    print(f"[PASS] Arnett-Kasen-Bildsten trapping integral verified vs ODE (max err={akb_err:.2e})")

    E0_FF = E_eq_gw_em(1.0e15, 1.0e16, f_mag=2.0, R=R_NS, I=I_NS_STD, kappa_eps=KAPPA_EPS_STD)
    E0_vac = E_eq_gw_em(1.0e15, 1.0e16, f_mag=2.0 / 3.0, R=R_NS, I=I_NS_STD, kappa_eps=KAPPA_EPS_STD)
    print(f"\n4. GW-EM Crossover Prefactor E_0 at B_eq=1e15 G, B_tor=1e16 G (R=12km, I=1.5e45, kappa_eps=1e-6):")
    print(f"  Force-free Spitkovsky (f_mag=2): E_0 = {E0_FF:.3e} erg")
    print(f"  Vacuum dipole (f_mag=2/3):       E_0 = {E0_vac:.3e} erg")
    assert abs(E0_FF - 4.188e56) / 4.188e56 < 1e-3
    assert abs(E0_FF / E0_vac - 3.0) < 1e-12

    print("\n5. Arnett-Kasen-Bildsten Kinetic Trapping f_kin (t_diff = 25 days = 2.16e6 s, force-free f_mag=2):")
    t_diff = 25.0 * DAY
    for P_ms, B_eq in [(1.5, 3.0e14), (2.262, 3.0e14), (2.262, 5.0e14), (2.262, 1.0e15),
                       (5.0, 3.0e14), (5.0, 1.0e15), (2.0, 5.0e13)]:
        w0 = 2.0 * np.pi / (P_ms * 1.0e-3)
        E0_r = 0.5 * I_NS_STD * w0**2
        L0 = 2.0 * B_eq**2 * R_NS**6 * w0**4 / c**3
        t_p = E0_r / L0
        fk, fr = f_kin_akb(t_p / t_diff)
        print(f"  P0={P_ms:5.3f} ms, B_eq={B_eq:.1e} G: t_p={t_p:.2e} s, x={t_p/t_diff:.3e} => "
              f"f_kin={100*fk:6.2f}%, f_rad={100*fr:5.2f}%, E_kin,inj={fk*E0_r:.2e} erg")
        if B_eq >= 3.0e14 and P_ms <= 5.0:
            assert fk > 0.94

    print("\n6. GW-Escape No-Go Bounds B_tor,min and Energy-Conservation Ratio E_mag(B_tor,min) / E_rot:")
    P_conv_early = 2.0 * np.pi * R_NS**2 / J_CONV_EARLY * 1.0e3  # 2.262 ms
    P_conv_late = 2.0 * np.pi * R_NS**2 / J_CONV_LATE * 1.0e3    # 10.053 ms
    assert abs(P_conv_early - 2.26195) < 1e-4
    assert abs(P_conv_late - 10.05310) < 1e-4

    gw_configs = [
        ("Canonical FF (R=12km, I=1.5e45, ke=1.0e-6)", 2.0,     R_NS,     I_NS_STD, KAPPA_EPS_STD),
        ("Favorable Vac (R=10km, I=1.0e45, ke=1.6e-6)", 2.0/3.0, R_NS_LOW, I_NS_LOW, KAPPA_EPS_OPT),
    ]
    for cfg_name, f_mag, R_val, I_val, ke in gw_configs:
        print(f"\n  [{cfg_name}]")
        for P_ms, B_eq, E_snr in [
            (P_conv_early, 1.5e14, 1.0e51), # Polar 3e14 G -> B_eq = 1.5e14 G
            (P_conv_early, 3.0e14, 1.0e51),
            (P_conv_early, 5.0e14, 1.0e51),
            (P_conv_early, 1.0e15, 1.0e51),
            (2.00,         3.0e14, 1.0e51), # MRI magnetar benchmark
            (5.00,         3.0e14, 1.0e50), # RCW 103
            (8.00,         3.0e14, 1.0e50), # RCW 103 at Spruit TS edge
        ]:
            E0_r = E_rot(P_ms, I=I_val)
            bt_min = B_tor_min_gw_escape(P_ms, B_eq, E_snr, f_mag=f_mag, R=R_val, I=I_val, kappa_eps=ke)
            Emag_min = (1.0 / 6.0) * bt_min**2 * R_val**3
            Eem_1e16 = E_EM_inj_min(P_ms, B_eq, B_TOR_CONV_MAX, f_mag=f_mag, R=R_val, I=I_val, kappa_eps=ke)
            Eem_3e16 = E_EM_inj_min(P_ms, B_eq, B_TOR_TS_MAX, f_mag=f_mag, R=R_val, I=I_val, kappa_eps=ke)
            fgw_1 = (E0_r - Eem_1e16) / E0_r
            fgw_3 = (E0_r - Eem_3e16) / E0_r
            print(f"    P0={P_ms:5.2f}ms, B_eq={B_eq:.1e}, E_SNR={E_snr:.0e}: "
                  f"B_tor,min={bt_min:.2e} G (E_mag/E_rot={Emag_min/E0_r:5.2f}) | "
                  f"max f_GW(1e16G)={100*fgw_1:6.4f}%, max f_GW(3e16G)={100*fgw_3:5.2f}%")
            # Key assertions: B_tor,min always exceeds published convective (1e16) and TS (3e16) ceilings
            assert bt_min > 6.0e16
            if cfg_name.startswith("Canonical") and B_eq >= 3.0e14:
                assert Emag_min > E0_r  # violates energy conservation
                assert fgw_1 < 1.0e-4 and fgw_3 < 1.0e-2

    # --- 3. Channel-by-channel allowed spin & fallback windows ---
    print("\n7. Channel-by-Channel Allowed Spin Windows [P_SNR,min, P_dyn,max] Across Magnetar Channels:")
    # MRI required B_rms for B_dip >= 3e14 G
    B_rms_mri_req_lo = B_MAG_MIN / F_DIP_MRI_HIGH
    B_rms_mri_req_hi = B_MAG_MIN / F_DIP_MRI_LOW
    print(f"  MRI required B_rms for B_dip >= 3e14 G (f_dip=4.3-5.0%): {B_rms_mri_req_lo:.2e}..{B_rms_mri_req_hi:.2e} G")
    assert abs(B_rms_mri_req_lo - 6.0e15) < 1e13 and abs(B_rms_mri_req_hi - 6.977e15) < 1e13

    channels = [
        ("Early Convective (Raynaud+2020, j>4e15)", P_conv_early),
        ("MRI Dynamo (Reboul-Salze+21/22, B_rms>=6e15G)", 2.50),
        ("Fallback TS Spruit (Barrere+2022)", P_TS_SPRUIT_MS),
        ("Late Convective (Raynaud+2020, j>9e14)", P_conv_late),
        ("Fallback TS Fuller (Barrere+22/25)", P_TS_FULLER_MS),
    ]
    for snr_label, E_snr in [("RCW 103 (1e50 erg)", 1.0e50),
                             ("Kes 73 / CTB 109 (1e51 erg)", 1.0e51),
                             ("N49 upper (2e51 erg)", 2.0e51)]:
        P_min_15 = np.sqrt(2.0 * np.pi**2 * I_NS_STD / E_snr) * 1.0e3
        P_min_10 = np.sqrt(2.0 * np.pi**2 * I_NS_LOW / E_snr) * 1.0e3
        print(f"\n  {snr_label}: P_SNR,min = {P_min_15:.2f} ms (I=1.5e45) | {P_min_10:.2f} ms (I=1.0e45)")
        for cname, P_max in channels:
            s15 = f"OPEN [{P_min_15:.2f}, {P_max:.2f}] ms ({np.log10(P_max/P_min_15):.2f} dex)" if P_max >= P_min_15 else "CLOSED"
            s10 = f"OPEN [{P_min_10:.2f}, {P_max:.2f}] ms ({np.log10(P_max/P_min_10):.2f} dex)" if P_max >= P_min_10 else "CLOSED"
            print(f"    {cname:46s}: {s15:32s} | I=1e45: {s10}")
        if E_snr == 1.0e50:
            # ONLY Fuller-calibrated TS fallback remains open for RCW 103
            assert P_conv_late < P_min_10 and P_TS_SPRUIT_MS < P_min_10
            assert P_TS_FULLER_MS > P_min_15
        if E_snr == 1.0e51:
            assert P_conv_early < P_min_10
            assert np.log10(P_TS_FULLER_MS / P_min_15) > 2.5 * np.log10(P_conv_late / P_min_15)

    # Fallback angular-momentum self-consistency (Barrere et al. 2022)
    j_fb_F = (I_NS_STD * (2.0 * np.pi / (P_TS_FULLER_MS * 1.0e-3))) / (M_FB_FULLER * M_sun)
    j_fb_S = (I_NS_STD * (2.0 * np.pi / (P_TS_SPRUIT_MS * 1.0e-3))) / (M_FB_SPRUIT * M_sun)
    j_fb_avg = 0.5 * (j_fb_F + j_fb_S)
    M_fb_rcw_max = (I_NS_STD * (2.0 * np.pi / (17.207e-3))) / (j_fb_avg * M_sun)
    M_fb_can_max = (I_NS_STD * (2.0 * np.pi / (5.441e-3))) / (j_fb_avg * M_sun)
    print(f"\n8. Fallback Angular Momentum & Mass Windows (I=1.5e45):")
    print(f"  Implied j_fb from Barrere+2022: {j_fb_F:.2e} (Fuller) and {j_fb_S:.2e} (Spruit) cm^2/s (avg {j_fb_avg:.2e})")
    print(f"  RCW 103 (1e50 erg) allowed Fuller-TS M_fb: [{M_FB_FULLER:.2e}, {M_fb_rcw_max:.2e}] M_sun")
    print(f"  Canonical (1e51 erg) allowed Fuller-TS M_fb: [{M_FB_FULLER:.2e}, {M_fb_can_max:.2e}] M_sun")
    assert 1.4e16 < j_fb_S < 1.6e16 and 1.4e16 < j_fb_F < 1.6e16

    # Observed radio pulsar birth-period fractions (Igoshev+2022 and FK06)
    print("\n9. Observed Radio Pulsar Birth-Period Cumulative Fractions:")
    for P_thr in [P_conv_early, 5.44, P_TS_SPRUIT_MS, P_conv_late, P_TS_FULLER_MS]:
        f_I22 = stats.norm.cdf((np.log10(P_thr * 1.0e-3) - I22_LOGP_MU) / I22_LOGP_SIG)
        # Truncated normal (P0 > 0) for FK06
        Z_pos = 1.0 - stats.norm.cdf((0.0 - FK06_P_MU_MS) / FK06_P_SIG_MS)
        f_FK06 = (stats.norm.cdf((P_thr - FK06_P_MU_MS) / FK06_P_SIG_MS)
                  - stats.norm.cdf((0.0 - FK06_P_MU_MS) / FK06_P_SIG_MS)) / Z_pos
        print(f"  P_0 < {P_thr:5.2f} ms: {100*f_I22:6.2f}% (I22), {100*f_FK06:5.2f}% (FK06)")
    f_I22_10 = stats.norm.cdf((np.log10(0.01005) - I22_LOGP_MU) / I22_LOGP_SIG)
    f_I22_28 = stats.norm.cdf((np.log10(0.028) - I22_LOGP_MU) / I22_LOGP_SIG)
    assert 0.03 < f_I22_10 < 0.04
    assert 0.16 < f_I22_28 < 0.17

    # --- 4. Core-structure / PNS-mass scaling of convective threshold & dipole (Raynaud+2020) ---
    print("\n10. Core-Structure Dependence of Convective Threshold j_crit ~ (Phi_0/M)^(1/3) R^(4/3) & Dipole ~ (M^2 R Phi_0)^(1/6):")
    # Anchored to Raynaud+2020 t=5s benchmark: M=1.4 M_sun, R=12 km, Phi_0=4e51 erg/s, j_c=9e14 cm^2/s (P_max=10.05 ms)
    M_ref, Phi_ref = 1.4, 4.0e51
    for tag, M_pns, Phi_0 in [
        ("Low-mass / low-compactness  (M=1.25 Msun, Phi0=1e51)", 1.25, 1.0e51),
        ("Canonical                   (M=1.40 Msun, Phi0=4e51)", 1.40, 4.0e51),
        ("High-mass / high-compactness(M=1.80 Msun, Phi0=2e52)", 1.80, 2.0e52),
    ]:
        j_ratio = (Phi_0 / Phi_ref)**(1.0 / 3.0) * (M_pns / M_ref)**(-1.0 / 3.0)
        j_c = J_CONV_LATE * j_ratio
        P_max = 2.0 * np.pi * R_NS**2 / j_c * 1.0e3
        B_ratio_fixed_j = (M_pns / M_ref)**(1.0 / 3.0) * (Phi_0 / Phi_ref)**(1.0 / 6.0)
        print(f"  {tag}: j_crit={j_c:.2e} cm^2/s (P_max={P_max:5.2f} ms), B_dip/B_ref (fixed j)={B_ratio_fixed_j:.3f}")
        if M_pns == 1.25:
            assert 15.0 < P_max < 15.8 and 0.75 < B_ratio_fixed_j < 0.78
        if M_pns == 1.80:
            assert 6.2 < P_max < 6.6 and 1.40 < B_ratio_fixed_j < 1.45

    print("\n=============================================================================")
    print("ALL VERIFICATION CHECKS AND ASSERTIONS PASSED (exit 0).")
    print("=============================================================================")


if __name__ == "__main__":
    main()
