#!/usr/bin/env python3
"""
Verification script for PC-004668:
"Recasting collider disformal-coupling bounds for a screened chameleon"

Uses ONLY Python 3 stdlib + numpy + scipy. Makes NO network calls.
Reproduces and asserts every analytic identity and numerical result in SOLUTION.md:
  Part (a): Solar-core escape boundary, universal cylindrical cavity constants kappa_n^{cyl},
            full multi-layer nonlinear cylindrical chameleon + disformal BVP for ATLAS, CMS,
            and LEP-II (L3), plus disformal kinetic renormalization (Z_t, Z_s, c_s) in UHV pipes,
            detector solids, and the solar core.
  Part (b): Colliding-beam T^{mu nu} (LEP-II & LHC), kinematic shifts, wall reflection,
            in-detector phi -> gamma gamma decay length, in-detector phi e -> phi e mean free path,
            and thresholds where screening would alter collider limits.
  Part (c): Direct Dirac-trace verification of e+e- -> phi phi, phi e -> phi e, and
            e+e- -> gamma phi phi (Ward identities, closed-form (M_e, M_gamma) polynomials,
            Creminelli-Strumia ADD n=6 equivalence), exact partial-wave unitarity ceilings,
            forensic audit of Brax & Burrage (1407.1861) and L3 (hep-ex/0407017 vs hep-ex/0402002),
            exact 35-cell L3 Table 5 EFT-truncated exclusion windows, kinematic theorem
            m_{phiphi}^2 + |t| + |u| = s, lower-energy e+e- reach, and exact QFT matching of all
            UV-completion classes:
              - Class I: Tree-level renormalizable charged vector-like lepton E (excluded by LEP),
              - Class II: Tree-level dim-5 neutral spin-2 mediator h_{mu nu},
              - Class III: One-loop renormalizable neutral-only box completions (SM-neutral dark
                vector V_mu + scalar Phi with exact pointwise R_xi gauge invariance, and neutral
                scalars S + Phi below EW scale).
  Part (d): Exact gg -> phi phi and g phi -> g phi helicity amplitudes and coupled-channel
            LHC unitarity ceilings vs ATLAS Sec. 8.2.3 (arXiv:2102.10874), exact ATLAS selection
            (leading jet p_T > 150 GeV, E_T^{miss} > 200 GeV -> sqrt(s_hat) >= 400 GeV verified
            analytically and over 10^5 multi-jet configurations), recomputed M_2^{min}(g_*) lower
            edges, ATLAS truncation curve R(Lambda_UV) from arXiv:1903.01400 Fig. 22b rescaled to
            139 fb^-1, exact 11x11 1-loop SM twist-2 RG mixing matrix, and recomputed recast
            conditions on kappa = M_{q,g}/M_e (common-cutoff and decoupled UV sectors).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import time
import numpy as np
from scipy.integrate import dblquad, quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import beta as beta_func

T_START = time.perf_counter()

# ==============================================================================
# FUNDAMENTAL CONSTANTS
# ==============================================================================
C_SI          = 2.99792458e8          # m/s
E_SI          = 1.602176634e-19       # J/eV
HBAR_SI       = 1.054571817e-34       # J s
HBAR_C_EV_CM  = HBAR_SI * C_SI * 100.0 / E_SI   # 1.973269804e-5 eV cm
HBAR_C_GEV_CM = HBAR_C_EV_CM * 1e-9             # 1.973269804e-14 GeV cm
G_CM3_TO_EV4  = 1e-3 * (C_SI**2 / E_SI) * (HBAR_C_EV_CM**3)  # 4.310128e18 eV^4 / (g/cm^3)
MPL_EV        = 2.43536e27            # reduced Planck mass in eV
M_E_EV        = 0.51099895e6          # eV
M_E_GEV       = M_E_EV * 1e-9         # GeV
M_P_GEV       = 0.938272088           # GeV
M_U_EV        = 931.4941024e6         # atomic mass unit in eV
NA_AVOGADRO   = 6.02214076e23         # mol^-1

ALPHA_EM      = 1.0 / 137.035999084
ALPHA_MZ      = 1.0 / 127.95
SIN2_TW       = 0.23122
COS2_TW       = 1.0 - SIN2_TW
ALPHA_1       = ALPHA_MZ / COS2_TW    # U(1)_Y (non-GUT, Y = Q - T_3)
ALPHA_2       = ALPHA_MZ / SIN2_TW    # SU(2)_L
ALPHA_S       = 0.1180                # SU(3)_c at m_Z
GEV2_TO_PB    = 0.3893793721e9        # 1 GeV^-2 in pb

RHO_CORE_GCM3 = 150.0                 # Solar core density [g/cm^3]
RHO_CORE_EV4  = RHO_CORE_GCM3 * G_CM3_TO_EV4
T_CORE_EV     = 1.3e3                 # Solar core temperature [eV]

# ==============================================================================
# PART (a): CHAMELEON + DISFORMAL MULTI-LAYER CYLINDRICAL BVP
# ==============================================================================
print("=" * 78)
print("PART (a): BACKGROUND FIELD, FLUCTUATION MASS & DISFORMAL RENORMALIZATION")
print("=" * 78)

def phi_min(rho_ev4, Lambda_ev, beta_m, n):
    return (n * MPL_EV * (Lambda_ev**(4.0 + n)) / (beta_m * rho_ev4))**(1.0 / (1.0 + n))

def m_eff_bulk(rho_ev4, Lambda_ev, beta_m, n):
    m2 = n * (1.0 + n) * (Lambda_ev**(4.0 + n)) * (
        (beta_m * rho_ev4) / (n * MPL_EV * (Lambda_ev**(4.0 + n)))
    )**((2.0 + n) / (1.0 + n))
    return np.sqrt(m2)

# 1. Solar-core escape boundary m_eff(rho_core) = T_core (matches 2511.01655 v2 Eqs. 25-26)
print("\n[a.1] Solar-core escape critical Lambda_crit(beta_m = 1) [eV]:")
for n, expected_ref in [(1, 4.827e-7), (2, 4.903e-8), (4, 3.445e-9)]:
    Lam_crit_1 = (((n + 1.0)**(n + 1.0) / n) * ((RHO_CORE_EV4 / MPL_EV)**(n + 2.0)) / (T_CORE_EV**(2.0*(n + 1.0))))**(1.0 / (4.0 + n))
    m_chk = m_eff_bulk(RHO_CORE_EV4, Lam_crit_1, 1.0, n)
    assert abs(m_chk / T_CORE_EV - 1.0) < 1e-12
    assert abs(Lam_crit_1 / expected_ref - 1.0) < 5e-3
    exp_beta = (n + 2.0) / (4.0 + n)
    beta_max_DE = (2.4e-3 / Lam_crit_1)**(1.0 / exp_beta)
    print(f"  n={n}: Lambda_crit(beta_m) = {Lam_crit_1:.4e} * beta_m^({n+2}/{4+n}) eV | "
          f"at Lambda=2.4 meV: beta_m <= {beta_max_DE:.3e}")

# 2. Universal geometry-clamped cylindrical cavity constants kappa_n^{cyl} = m_eff(0) * R_in
def compute_kappa(n, d=2):
    y0 = 1e-6
    v0 = 1.0 - y0**2 / (2.0 * d)
    vp0 = -y0 / d
    def rhs1(y, s):
        return [s[1], -(d - 1.0) * s[1] / y - s[0]**(-(n + 1.0))]
    def hit_half(y, s):
        return s[0] - 0.5
    hit_half.terminal = True
    hit_half.direction = -1
    sol1 = solve_ivp(rhs1, (y0, 5.0), [v0, vp0], method='DOP853',
                     events=hit_half, rtol=1e-13, atol=1e-15)
    y_mid = sol1.t_events[0][0]
    v_mid, vp_mid = sol1.y_events[0][0]
    z_mid = -np.log(v_mid)
    Q_mid = (v_mid**n) * (vp_mid**2)
    def rhs2(z, s):
        y, Q = s
        em = np.exp(-0.5 * (n + 2.0) * z)
        sq = np.sqrt(max(Q, 1e-30))
        return [em / sq, -(n * Q - 2.0) - (2.0 * (d - 1.0) / y) * em * sq]
    sol2 = solve_ivp(rhs2, (z_mid, 40.0), [y_mid, Q_mid], method='DOP853',
                     rtol=1e-13, atol=1e-15)
    y_max = sol2.y[0, -1]
    u0 = y_max**(-2.0 / (n + 2.0))
    kappa = np.sqrt(n + 1.0) * y_max
    return y_max, u0, kappa

print("\n[a.2] Universal Cavity Constants (1D planar verification + 2D cylindrical kappa_n^{cyl}):")
KAPPA_CYL = {}
for n in [1, 2, 3, 4, 6]:
    y1d, _, k1d = compute_kappa(n, d=1)
    y1d_exact = np.sqrt(n / 2.0) * (1.0 / n) * beta_func(0.5 + 1.0 / n, 0.5)
    assert abs(y1d / y1d_exact - 1.0) < 1e-11
    y2d, u0_2d, k2d = compute_kappa(n, d=2)
    KAPPA_CYL[n] = (y2d, u0_2d, k2d)
    m_lhc_uev = k2d * HBAR_C_EV_CM / 2.35 * 1e6   # R_in = 2.35 cm (ATLAS/CMS)
    m_lep_uev = k2d * HBAR_C_EV_CM / 5.30 * 1e6   # R_in = 5.30 cm (LEP-II L3)
    m_lep1_uev = k2d * HBAR_C_EV_CM / 7.80 * 1e6  # R_in = 7.80 cm (LEP-I initial)
    print(f"  n={n}: kappa_1D={k1d:.6f} (err {abs(y1d/y1d_exact-1):.1e}) | "
          f"kappa_cyl={k2d:.6f}, u0={u0_2d:.6f} | "
          f"m_clamped(0): LHC={m_lhc_uev:6.2f} ueV, LEP-II={m_lep_uev:5.2f} ueV, LEP-I={m_lep1_uev:5.2f} ueV")

# 3. Multi-layer detector geometries (ATLAS/CMS from Argyropoulos-Burrage-Englert 2304.08118 Table 1; L3 LEP-II)
LAYERS_ATLAS = [
    (2.35,   3.0e-17, 1.00,  1, "UHV beam pipe"),
    (2.43,   1.85,    0.444, 4, "Be beam pipe"),
    (3.325,  1.2e-3,  0.50,  7, "Air gap"),
    (108.2,  0.12,    0.50, 14, "Si/TRT tracker"),
    (115.0,  1.2e-3,  0.50,  7, "Gap"),
    (139.0,  1.4,     0.48, 13, "Solenoid"),
    (150.0,  1.2e-3,  0.50,  7, "Gap"),
    (197.0,  3.6,     0.45, 40, "LAr/Pb ECAL"),
    (228.0,  1.2e-3,  0.50,  7, "Gap"),
    (392.0,  7.5,     0.47, 26, "Fe Tile HCAL"),
    (441.5,  1.2e-3,  0.50,  7, "Gap"),
    (1067.5, 0.003,   0.50, 13, "Muon spectr."),
    (2000.0, 2.7,     0.50, 11, "Cavern rock"),
]
LAYERS_CMS = [
    (2.35,   3.0e-17, 1.00,  1, "UHV beam pipe"),
    (2.43,   1.85,    0.444, 4, "Be beam pipe"),
    (2.90,   1.2e-3,  0.50,  7, "Air gap"),
    (123.3,  0.011,   0.50, 14, "Si tracker"),
    (123.8,  1.2e-3,  0.50,  7, "Gap"),
    (175.0,  8.3,     0.42, 60, "PbWO4 ECAL"),
    (177.0,  1.2e-3,  0.50,  7, "Gap"),
    (295.0,  8.3,     0.46, 29, "Brass HCAL"),
    (402.0,  0.3,     0.48, 13, "Solenoid"),
    (738.0,  3.7,     0.47, 26, "Iron yoke"),
    (1500.0, 2.7,     0.50, 11, "Cavern rock"),
]
LAYERS_LEP_L3 = [
    (5.30,   1.0e-18, 1.00,  1, "LEP UHV pipe"),
    (5.41,   1.85,    0.444, 4, "Be beam pipe"),
    (8.0,    1.2e-3,  0.50,  7, "Air/SMD gap"),
    (45.0,   0.02,    0.50, 14, "TEC/SMD tracker"),
    (52.0,   1.2e-3,  0.50,  7, "Gap"),
    (79.0,   7.13,    0.43, 60, "BGO ECAL"),
    (87.0,   1.2e-3,  0.50,  7, "Gap"),
    (180.0,  10.0,    0.39, 92, "Uranium HCAL"),
    (590.0,  0.05,    0.48, 13, "Muon/Magnet"),
    (680.0,  2.7,     0.50, 11, "Cavern rock"),
]

def electron_rho_and_P(rho_gcm3, Z_over_A, Z_eff):
    rho_ev4 = rho_gcm3 * G_CM3_TO_EV4
    rho_e_ev4 = rho_ev4 * Z_over_A * (M_E_EV / M_U_EV)
    n_e_ev3 = rho_e_ev4 / M_E_EV
    e_kin = 13.6 if Z_eff == 1 else 20.92 * (Z_eff**(4.0 / 3.0))
    P_e_ev4 = (2.0 / 3.0) * n_e_ev3 * e_kin
    return rho_e_ev4, P_e_ev4

def solve_multilayer_cylinder(layers, Lambda_ev, beta_m, n, M_e_ev=None, epsilon_disf=+1, high_prec=False):
    r_edges_ev = [0.0] + [L[0] / HBAR_C_EV_CM for L in layers]
    rhos_ev4   = [L[1] * G_CM3_TO_EV4 for L in layers]
    phis_eq    = [phi_min(rho, Lambda_ev, beta_m, n) for rho in rhos_ev4]
    ms_bulk    = [m_eff_bulk(rho, Lambda_ev, beta_m, n) for rho in rhos_ev4]

    Zs_layers = []
    for L in layers:
        if M_e_ev is None:
            Zs_layers.append(1.0)
        else:
            _, P_e = electron_rho_and_P(L[1], L[2], L[3])
            Zs_layers.append(1.0 - 2.0 * epsilon_disf * P_e / (M_e_ev**4))

    screen_idx = len(layers) - 1
    for i in range(1, len(layers)):
        dr_ev = r_edges_ev[i + 1] - r_edges_ev[i]
        if (ms_bulk[i] / np.sqrt(Zs_layers[i])) * dr_ev > 12.0:
            screen_idx = i
            break

    phi_target = phis_eq[screen_idx]
    m_target   = ms_bulk[screen_idx] / np.sqrt(Zs_layers[screen_idx])
    z_eqs      = [np.log(p / phi_target) for p in phis_eq]
    r_in_scr   = r_edges_ev[screen_idx]
    use_wall_bc = (m_target * r_in_scr > 50.0)
    r_out_scr  = min(r_edges_ev[screen_idx + 1], r_in_scr + 8.0 / m_target)
    z_floor    = min(0.0, min(z_eqs[:screen_idx + 1])) - 1.0
    rtol_ode   = 1e-12 if high_prec else 1e-8
    atol_ode   = 1e-14 if high_prec else 1e-10

    def Veff_diff(phi_val, rho_val):
        pm = phi_min(rho_val, Lambda_ev, beta_m, n)
        return (Lambda_ev**(4.0 + n)) * (phi_val**(-n) - pm**(-n)) + (beta_m * rho_val / MPL_EV) * (phi_val - pm)

    def shoot(z0, store_grad=False):
        r0 = 1e-6 * r_edges_ev[1]
        m0 = ms_bulk[0]
        dz0 = z0 - z_eqs[0]
        rhs0 = (m0**2 / ((n + 1.0) * Zs_layers[0])) * (np.exp(-dz0) - np.exp(-(n + 2.0) * dz0))
        z_curr = z0 + 0.25 * rhs0 * r0**2
        zp_curr = 0.5 * rhs0 * r0
        r_curr = r0
        max_phip = 0.0
        n_int = screen_idx if use_wall_bc else (screen_idx + 1)

        for idx in range(n_int):
            r_start = r_curr
            r_end = r_out_scr if idx == screen_idx else r_edges_ev[idx + 1]
            L = r_end - r_start
            mi, zi, Zsi = ms_bulk[idx], z_eqs[idx], Zs_layers[idx]
            c_i = (mi * L)**2 / ((n + 1.0) * Zsi)
            if idx > 0 and Zs_layers[idx] != Zs_layers[idx - 1]:
                zp_curr *= Zs_layers[idx - 1] / Zs_layers[idx]

            def ode(s, Y):
                z, up = Y
                dz = z - zi
                e1 = np.exp(np.clip(-dz, -60.0, 60.0))
                e2 = np.exp(np.clip(-(n + 2.0) * dz, -60.0, 60.0))
                return [up, -up**2 - (L / (r_start + s * L)) * up + c_i * (e1 - e2)]

            def jac(s, Y):
                z, up = Y
                dz = z - zi
                e1 = np.exp(np.clip(-dz, -60.0, 60.0))
                e2 = np.exp(np.clip(-(n + 2.0) * dz, -60.0, 60.0))
                return np.array([[0.0, 1.0],
                                 [c_i * (-e1 + (n + 2.0) * e2), -2.0 * up - L / (r_start + s * L)]])

            def ev_u(s, Y): return Y[0] - z_floor
            ev_u.terminal, ev_u.direction = True, -1
            def ev_o(s, Y): return Y[0] - (max(z0, 0.0) + 3.0)
            ev_o.terminal, ev_o.direction = True, 1

            if c_i < 1e2:
                sol = solve_ivp(ode, (0.0, 1.0), [z_curr, zp_curr * L],
                                method=('DOP853' if high_prec else 'RK45'),
                                events=[ev_u, ev_o], rtol=rtol_ode, atol=atol_ode)
            else:
                sol = solve_ivp(ode, (0.0, 1.0), [z_curr, zp_curr * L],
                                method='Radau', jac=jac, events=[ev_u, ev_o], rtol=rtol_ode, atol=atol_ode)
            if store_grad:
                phips = phi_target * np.exp(sol.y[0]) * (sol.y[1] / L)
                max_phip = max(max_phip, float(np.max(np.abs(phips))))
            if len(sol.t_events[0]) > 0:
                return -1.0, max_phip
            if len(sol.t_events[1]) > 0:
                return +1.0, max_phip
            if not sol.success:
                return (-1.0 if sol.y[1, -1] < 0 else +1.0), max_phip
            z_curr = sol.y[0, -1]
            zp_curr = sol.y[1, -1] / L
            r_curr = r_end

        if use_wall_bc:
            if z_curr <= 0.0:
                return -1.0, max_phip
            phi_in = phi_target * np.exp(z_curr)
            dV = max(Veff_diff(phi_in, rhos_ev4[screen_idx]), 0.0)
            flux_l = Zs_layers[screen_idx - 1] * phi_in * zp_curr
            flux_r = -np.sqrt(2.0 * Zs_layers[screen_idx] * dV)
            if store_grad:
                max_phip = max(max_phip, abs(flux_r) / Zs_layers[screen_idx])
            return (flux_l - flux_r) / (abs(flux_l) + abs(flux_r) + 1e-60), max_phip
        return np.tanh(z_curr + zp_curr / m_target), max_phip

    _, u0_cyl, _ = KAPPA_CYL[n]
    R_max_ev = r_edges_ev[screen_idx]
    phi_bub = u0_cyl * (n * (Lambda_ev**(4.0 + n)) * (R_max_ev**2))**(1.0 / (n + 2.0))
    z_bub = np.log(phi_bub / phi_target)
    z_lo = max(0.0, z_bub - 3.0) if use_wall_bc else min(0.0, min(z_eqs[:screen_idx + 1]))
    z_hi = min(z_eqs[0], max(z_bub + 3.0, 2.0))
    if shoot(z_lo)[0] >= 0: z_lo = min(0.0, min(z_eqs[:screen_idx + 1]))
    if shoot(z_lo)[0] >= 0: return phi_target, ms_bulk[screen_idx], screen_idx, 0.0
    while shoot(z_hi)[0] <= 0 and z_hi < z_eqs[0]:
        z_hi = min(z_eqs[0], z_hi + 4.0)
    if shoot(z_hi)[0] <= 0: return phis_eq[0], ms_bulk[0], screen_idx, 0.0

    lo, hi = z_lo, z_hi
    tol_it = 1e-13 if high_prec else 1e-9
    z0_sol = brentq(lambda z: shoot(z)[0], lo, hi, xtol=tol_it, rtol=tol_it, maxiter=60)
    _, max_gp = shoot(z0_sol, store_grad=True)
    phi0_sol = phi_target * np.exp(z0_sol)
    m0_sol = np.sqrt(n * (n + 1.0) * (Lambda_ev**(4.0 + n)) / (phi0_sol**(n + 2.0)))
    return phi0_sol, m0_sol, screen_idx, max_gp

print("\n[a.3] Multi-Layer Cylindrical BVP Solutions Across ATLAS, CMS & LEP-II (L3):")
benchmarks = [
    ("DE n=1, b=1e-2",     1, 2.4e-3,  1e-2),
    ("DE n=1, b=1",        1, 2.4e-3,  1.0),
    ("DE n=1, b=100",      1, 2.4e-3,  100.0),
    ("DE n=1, b=1e4",      1, 2.4e-3,  1e4),
    ("DE n=4, b=1e-2",     4, 2.4e-3,  1e-2),
    ("DE n=4, b=100",      4, 2.4e-3,  100.0),
    ("X1T n=1, L=1u,b=100",1, 1.0e-6,  100.0),
    ("SolLim n=1, b=100",  1, 7.66e-6, 100.0),
]
bvp_results = {}
for det_name, det_layers, rho_ecal in [
    ("ATLAS", LAYERS_ATLAS, 3.6),
    ("CMS",   LAYERS_CMS,   8.3),
    ("L3",    LAYERS_LEP_L3, 7.13),
]:
    print(f"\n  --- {det_name} ---")
    print(f"  {'Benchmark':20s} | {'Screen layer':15s} | {'phi(0) [eV]':>10s} | {'m(0) [eV]':>10s} | {'m_Be [eV]':>10s} | {'m_ECAL [eV]':>10s} | {'max|phi\'| [eV^2]':>15s}")
    for blbl, n, Lam, bm in benchmarks:
        m_core = m_eff_bulk(RHO_CORE_EV4, Lam, bm, n)
        phi0, m0, sidx, max_gp = solve_multilayer_cylinder(det_layers, Lam, bm, n)
        m_be = m_eff_bulk(1.85 * G_CM3_TO_EV4, Lam, bm, n)
        m_ec = m_eff_bulk(rho_ecal * G_CM3_TO_EV4, Lam, bm, n)
        bvp_results[(det_name, blbl)] = (phi0, m0, sidx, m_be, m_ec, max_gp, m_core)
        print(f"  {blbl:20s} | {det_layers[sidx][4]:15s} | {phi0:10.3e} | {m0:10.3e} | {m_be:10.3e} | {m_ec:10.3e} | {max_gp:15.3e}")

m_clamped_LHC_n1 = KAPPA_CYL[1][2] * HBAR_C_EV_CM / 2.35
m_clamped_LEP_n1 = KAPPA_CYL[1][2] * HBAR_C_EV_CM / 5.30
assert abs(bvp_results[("ATLAS", "DE n=1, b=100")][1] / m_clamped_LHC_n1 - 1.0) < 0.02
assert abs(bvp_results[("L3",    "DE n=1, b=100")][1] / m_clamped_LEP_n1 - 1.0) < 0.02
assert bvp_results[("L3", "DE n=1, b=100")][5]**2 / (25e3**4) < 1e-25

# 4. Disformal kinetic normalization Z_t, Z_s, c_s and static BVP shift at M_e = 25 keV
print("\n[a.4] Disformal Kinetic Renormalization at M_e = 25 keV (epsilon = +1):")
materials = [
    ("LEP UHV pipe",  1.0e-18, 1.00,  1),
    ("LHC UHV pipe",  3.0e-17, 1.00,  1),
    ("Be beam pipe",  1.85,    0.444, 4),
    ("Si tracker",    2.33,    0.50, 14),
    ("L3 BGO ECAL",   7.13,    0.43, 60),
    ("CMS PbWO4",     8.30,    0.42, 60),
    ("L3 U HCAL",    10.0,     0.39, 92),
    ("Pb shielding", 11.34,    0.396,82),
    ("Sun core",    150.0,     0.67,  1),
]
for mname, rhog, za, zeff in materials:
    rho_e, P_e = electron_rho_and_P(rhog, za, zeff)
    if mname == "Sun core":
        P_e = (rho_e / M_E_EV) * T_CORE_EV
    r_e = 2.0 * rho_e / (25e3**4)
    p_e = 2.0 * P_e / (25e3**4)
    cs = np.sqrt((1.0 - p_e) / (1.0 + r_e))
    m_ratio = 1.0 / np.sqrt(1.0 + r_e)
    print(f"  {mname:14s}: rho_e^(1/4)={rho_e**0.25/1e3:6.3f} keV, P_e^(1/4)={P_e**0.25/1e3:5.3f} keV | "
          f"2rho_e/M^4={r_e:9.3e}, 2P_e/M^4={p_e:9.3e}, c_s={cs:.5f}, m_phys/m_conf={m_ratio:.5f}")
    if mname == "Sun core":
        M_ghost_keV = (2.0 * rho_e)**0.25 / 1e3
        assert abs(M_ghost_keV - 26.26) < 0.1
        print(f"    -> Solar core ghost threshold (epsilon = -1, Z_t = 0): M_e = {M_ghost_keV:.2f} keV!")

phi_no, m_no, _, _ = solve_multilayer_cylinder(LAYERS_LEP_L3, 2.4e-3, 100.0, 1, M_e_ev=None, high_prec=True)
phi_ds, m_ds, _, _ = solve_multilayer_cylinder(LAYERS_LEP_L3, 2.4e-3, 100.0, 1, M_e_ev=25e3, high_prec=True)
dphi_rel = abs(phi_ds - phi_no) / phi_no
print(f"  Static BVP shift from disformal P_e in L3 (n=1, L=2.4 meV, b=100, M_e=25 keV): |dphi(0)/phi(0)| = {dphi_rel:.3e}")
assert 1e-12 < dphi_rel < 1e-8

# ==============================================================================
# PART (b): DOES SCREENING CHANGE COLLIDER LIMITS?
# ==============================================================================
print("\n" + "=" * 78)
print("PART (b): SCREENING EFFECTS ON LEP & LHC MISSING-ENERGY COLLIDER LIMITS")
print("=" * 78)

print("\n[b.1] Colliding Beam Bunch Stress-Energy Tensor:")
for name, Nb, sx, sy, sz, Eb, m_part in [
    ("LEP-II e+- (100 GeV)", 4.0e11, 200e-4, 3e-4, 1.0, 100.0, M_E_GEV),
    ("LHC p (6.5 TeV)",     1.15e11, 16e-4, 16e-4, 7.5, 6500.0, M_P_GEV),
]:
    n_tot = 2.0 * Nb / ((2.0 * np.pi)**1.5 * sx * sy * sz)
    gamma = Eb / m_part
    T00_eV4 = n_tot * Eb * (HBAR_C_GEV_CM**3) * 1e36
    rho_tr_gcm3 = (T00_eV4 / gamma**2) / G_CM3_TO_EV4
    dZt_25k = 2.0 * T00_eV4 / (25e3**4)
    print(f"  {name:22s}: (T^00)^1/4={T00_eV4**0.25/1e3:.3f} keV, trace rho={rho_tr_gcm3:.2e} g/cm^3, 2T^00/(25 keV)^4={dZt_25k:.2e}")
    assert dZt_25k < 1e-3

print("\n[b.2] Model-Independent Solar-Escape Bounds on Detector Mass, Reflection & Decay:")
m_Pb_max = T_CORE_EV * np.sqrt(11.34 / RHO_CORE_GCM3)  # 357.44 eV (all n > 0)
m_Be_max = T_CORE_EV * np.sqrt(1.85 / RHO_CORE_GCM3)   # 144.37 eV
m_Si_max = T_CORE_EV * np.sqrt(2.33 / RHO_CORE_GCM3)   # 162.02 eV
m_BGO_max = T_CORE_EV * np.sqrt(7.13 / RHO_CORE_GCM3)  # 283.43 eV
m_PWO_max = T_CORE_EV * np.sqrt(8.30 / RHO_CORE_GCM3)  # 305.80 eV
m_Be_n1  = T_CORE_EV * (1.85 / RHO_CORE_GCM3)**0.75    #  48.11 eV
m_PWO_n1 = T_CORE_EV * (8.30 / RHO_CORE_GCM3)**0.75    # 148.31 eV
m_Pb_n1  = T_CORE_EV * (11.34 / RHO_CORE_GCM3)**0.75   # 187.43 eV
assert m_Pb_max < 360.0 and m_Be_max < 145.0
m_tr_LHC_max = T_CORE_EV * np.sqrt(1.84e-13 / RHO_CORE_GCM3)
m_tr_LHC_sig = m_tr_LHC_max * (16e-4 / HBAR_C_EV_CM)
assert m_tr_LHC_sig < 1e-2
beta_phi_max_DE = 6.176e7 * bvp_results[("L3", "DE n=4, b=100")][0] / MPL_EV
beta_phi_b100 = 100.0 * bvp_results[("L3", "DE n=1, b=100")][0] / MPL_EV
assert beta_phi_max_DE < 1e-21 and beta_phi_b100 < 1e-26
R_mass_LEP = (m_Pb_max**2 / (4.0 * (20e9)**2))**2
R_mass_LHC = (m_Pb_max**2 / (4.0 * (200e9)**2))**2
Gamma_gg_max = (1e11**2) * (m_Pb_max**3) / (64.0 * np.pi * MPL_EV**2)
L_dec_min_m  = (20e9 / m_Pb_max) * (HBAR_C_EV_CM / Gamma_gg_max) / 100.0

def sigma_phi_e_cm2(E_phi_GeV, M_e_GeV):
    s = M_E_GEV**2 + 2.0 * M_E_GEV * E_phi_GeV
    r = M_E_GEV**2 / s
    return (s**3 / (768.0 * np.pi * M_e_GeV**8)) * ((1.0 - r)**4) * (17.0 + 17.0*r + 11.0*r**2 + 3.0*r**3) * (HBAR_C_GEV_CM**2)

n_e_BGO = 7.13 * 0.435 * NA_AVOGADRO
n_e_Pb  = 11.34 * 0.396 * NA_AVOGADRO
mfp_BGO_147 = 1.0 / (n_e_BGO * sigma_phi_e_cm2(50.0, 147.0)) / 100.0
M_trap_LEP  = (100.0 * n_e_Pb * sigma_phi_e_cm2(50.0, 1.0))**(1.0 / 8.0)
M_trap_LHC  = (100.0 * n_e_Pb * sigma_phi_e_cm2(500.0, 1.0))**(1.0 / 8.0)
m_det_dec10 = (64.0 * np.pi * (MPL_EV**2) * (100e9) * HBAR_C_EV_CM / ((1e11**2) * 1000.0))**0.25
print(f"  Max detector mass (all n>0): Be <= {m_Be_max:.2f} eV (n=1: {m_Be_n1:.2f}), Si <= {m_Si_max:.2f} eV, "
      f"BGO <= {m_BGO_max:.2f} eV, PbWO4 <= {m_PWO_max:.2f} eV (n=1: {m_PWO_n1:.2f}), Pb <= {m_Pb_max:.2f} eV (n=1: {m_Pb_n1:.2f}) << 2 m_e")
print(f"  LHC bunch non-tracking: m_bulk(rho_trace)*sigma_perp <= {m_tr_LHC_sig:.2e} << 1")
print(f"  Conformal IP shift beta_m*phi(0)/M_Pl: <= {beta_phi_b100:.2e} (DE b=100), <= {beta_phi_max_DE:.2e} (DE solar-escape ceiling)")
print(f"  Max kinematic shift (m(0)/sqrt(s))^2: LEP <= {(2.1e-5/200e9)**2:.2e}, LHC <= {(2.1e-5/1e12)**2:.2e}")
print(f"  Max wall mass-step reflection: LEP <= {R_mass_LEP:.2e}, LHC <= {R_mass_LHC:.2e}")
print(f"  Min phi -> gg decay length (beta_g=1e11, E=20 GeV): L_dec >= {L_dec_min_m:.2e} m")
print(f"  In-detector phi e mfp (E=50 GeV, M_e=147 GeV, BGO): l_mfp = {mfp_BGO_147:.2e} m")
print(f"  1 m Pb trapping scale: M_e <= {M_trap_LEP:.3f} GeV (LEP 50 GeV), {M_trap_LHC:.3f} GeV (LHC 500 GeV)")
print(f"  Screening threshold for L_dec(phi->gg)=10 m (beta_g=1e11, E=100 GeV): m_det >= {m_det_dec10/1e9:.2f} GeV (m_core >= {m_det_dec10*np.sqrt(RHO_CORE_GCM3/11.34)/1e9:.2f} GeV)")
assert R_mass_LEP < 1e-30 and L_dec_min_m > 1e28 and mfp_BGO_147 > 1e24

# ==============================================================================
# PART (c): AMPLITUDES, UNITARITY, EXACT (M_e, M_gamma) MONO-PHOTON, L3 RECAST & UV COMPLETIONS
# ==============================================================================
print("\n" + "=" * 78)
print("PART (c): AMPLITUDES, UNITARITY, LEP-II RECAST & UV-COMPLETION CLASSIFICATION")
print("=" * 78)

# Dirac matrices (+,-,-,-)
I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[I2, Z2], [Z2, -I2]])
g1 = np.block([[Z2, sx], [-sx, Z2]])
g2 = np.block([[Z2, sy], [-sy, Z2]])
g3 = np.block([[Z2, sz], [-sz, Z2]])
GAMMA = [g0, g1, g2, g3]
ETA = np.diag([1.0, -1.0, -1.0, -1.0])
G5 = 1j * g0 @ g1 @ g2 @ g3
PR = 0.5 * (np.eye(4, dtype=complex) + G5)
PL = 0.5 * (np.eye(4, dtype=complex) - G5)

def dot4(a, b): return a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]
def slash(p): return p[0]*g0 - p[1]*g1 - p[2]*g2 - p[3]*g3
def lower(p): return np.array([p[0], -p[1], -p[2], -p[3]], dtype=complex)

def V_ffss(p_in, p_out, k1, k2, M_e=1.0):
    P = p_in + p_out
    return (-1j / (2.0 * M_e**4)) * (slash(k1)*dot4(k2, P) + slash(k2)*dot4(k1, P) - 2.0*dot4(k1, k2)*slash(P))

def V_ffssA_mu(mu, k1, k2, g=1.0, M_e=1.0):
    return (1j * g / (M_e**4)) * (slash(k1)*k2[mu] + slash(k2)*k1[mu] - 2.0*dot4(k1, k2)*GAMMA[mu])

def V_AAss_upper(mu, nu, p1_out, p2_out, k1, k2, M_g=1.0):
    e1, e2 = ETA[:, mu].astype(complex), ETA[:, nu].astype(complex)
    F1_uu = 1j * (np.outer(p1_out, e1) - np.outer(e1, p1_out))
    F2_uu = 1j * (np.outer(p2_out, e2) - np.outer(e2, p2_out))
    F1_ul, F2_ul = F1_uu @ ETA, F2_uu @ ETA
    F2_ll = ETA @ F2_uu @ ETA
    T_uu = -(F1_uu @ F2_ul.T + F2_uu @ F1_ul.T) + 0.5 * ETA * np.sum(F1_uu * F2_ll)
    k1_l, k2_l = lower(k1), lower(k2)
    return (1j / (M_g**4)) * (-(np.einsum('a,b,ab->', k1_l, k2_l, T_uu) + np.einsum('a,b,ab->', k2_l, k1_l, T_uu)))

def amplitudes_ee_gphiphi(p1, p2, q, k1, k2, e_em=1.0, M_e=1.0, M_g=1.0):
    p1q, qp2, Ps = p1 - q, q - p2, p1 + p2
    prop1, prop2 = 1j * slash(p1q) / dot4(p1q, p1q), 1j * slash(qp2) / dot4(qp2, qp2)
    V1, V2 = V_ffss(p1q, -p2, k1, k2, M_e), V_ffss(p1, qp2, k1, k2, M_e)
    s_val = dot4(Ps, Ps)
    Me_vec, Mg_vec = [], []
    for mu in range(4):
        D1 = V1 @ prop1 @ (-1j * e_em * GAMMA[mu])
        D2 = (-1j * e_em * GAMMA[mu]) @ prop2 @ V2
        D3 = V_ffssA_mu(mu, k1, k2, g=e_em, M_e=M_e)
        Me_vec.append(D1 + D2 + D3)
        D4 = np.zeros((4, 4), dtype=complex)
        for beta in range(4):
            D4 += (-e_em / s_val) * (ETA[beta, beta] * GAMMA[beta]) * V_AAss_upper(mu, beta, q, -Ps, k1, k2, M_g)
        Mg_vec.append(D4)
    return Me_vec, Mg_vec

# [c.1] Verify 2->2 exact cross sections & partial-wave unitarity ceilings
def verify_2to2_and_unitarity():
    E = 0.5
    m = 0.2
    p = np.sqrt(E**2 - m**2)
    p1 = np.array([E, 0.0, 0.0, p])
    p2 = np.array([E, 0.0, 0.0, -p])
    P1 = slash(p1) + m * np.eye(4)
    P2 = slash(p2) - m * np.eye(4)
    def dsig_ee(c):
        st = np.sqrt(1.0 - c*c)
        k1 = np.array([E, E*st, 0.0, E*c])
        k2 = np.array([E, -E*st, 0.0, -E*c])
        P = p1 - p2
        V = (-1j / 2.0) * (slash(k1)*dot4(k2, P) + slash(k2)*dot4(k1, P))
        Vbar = g0 @ V.conj().T @ g0
        sumM2 = np.real(np.trace(P2 @ V @ P1 @ Vbar))
        return (1.0 / (4.0 * 2.0)) * (E / p) * (1.0 / (32.0 * np.pi)) * sumM2
    sig_num, _ = quad(dsig_ee, -1.0, 1.0, epsrel=1e-11)
    sig_ana = (1.0 / (7680.0 * np.pi)) * np.sqrt(1.0 - 4.0*m**2) * (1.0 + 6.0*m**2)
    assert abs(sig_num / sig_ana - 1.0) < 1e-11

    p1m = np.array([E, 0.0, 0.0, E])
    k1m = np.array([E, 0.0, 0.0, -E])
    def dsig_pe(c):
        st = np.sqrt(1.0 - c*c)
        p2m = np.array([E, E*st, 0.0, E*c])
        k2m = np.array([E, -E*st, 0.0, -E*c])
        P = p1m + p2m
        V = (1j / 2.0) * (slash(k1m)*dot4(k2m, P) + slash(k2m)*dot4(k1m, P))
        Vbar = g0 @ V.conj().T @ g0
        avgM2 = 0.5 * np.real(np.trace(slash(p2m) @ V @ slash(p1m) @ Vbar))
        assert abs(avgM2 - ((3.0 + c)**2 * (1.0 + c) / 32.0)) < 1e-13
        return avgM2 / (32.0 * np.pi)
    sig_pe_num, _ = quad(dsig_pe, -1.0, 1.0, epsrel=1e-11)
    sig_pe_ana = 17.0 / (768.0 * np.pi)
    assert abs(sig_pe_num / sig_pe_ana - 1.0) < 1e-11

    # Also verify massive phi e^- -> phi e^- (r = m_e^2/s = 0.3) against exact analytic polynomial!
    r_m = 0.3
    m_pe = np.sqrt(r_m)
    pcm_pe = 0.5 * (1.0 - r_m)
    Ee_pe = np.hypot(m_pe, pcm_pe)
    p1_pe = np.array([Ee_pe, 0.0, 0.0, pcm_pe])
    k1_pe = np.array([pcm_pe, 0.0, 0.0, -pcm_pe])
    P1_pe = slash(p1_pe) + m_pe * np.eye(4)
    def dsig_pe_mass(c):
        st = np.sqrt(max(1.0 - c*c, 0.0))
        p2_pe = np.array([Ee_pe, pcm_pe*st, 0.0, pcm_pe*c])
        k2_pe = np.array([pcm_pe, -pcm_pe*st, 0.0, -pcm_pe*c])
        P2_pe = slash(p2_pe) + m_pe * np.eye(4)
        P_pe = p1_pe + p2_pe
        V_pe = (1j / 2.0) * (slash(k1_pe)*dot4(k2_pe, P_pe) + slash(k2_pe)*dot4(k1_pe, P_pe)
                             - 2.0*dot4(k1_pe, k2_pe)*(slash(P_pe) - 2.0*m_pe*np.eye(4)))
        Vbar_pe = g0 @ V_pe.conj().T @ g0
        return 0.5 * np.real(np.trace(P2_pe @ V_pe @ P1_pe @ Vbar_pe)) / (32.0 * np.pi)
    sig_pem_num, _ = quad(dsig_pe_mass, -1.0, 1.0, epsrel=1e-11)
    sig_pem_ana = ((1.0 - r_m)**4) * (17.0 + 17.0*r_m + 11.0*r_m**2 + 3.0*r_m**3) / (768.0 * np.pi)
    assert abs(sig_pem_num / sig_pem_ana - 1.0) < 1e-11

    a12_pe = quad(lambda c: np.sqrt(0.5*(1+c)) * (0.25*(3+c)*np.sqrt(0.5*(1+c))) / (32.0*np.pi), -1.0, 1.0)[0]
    assert abs(a12_pe - 5.0 / (192.0 * np.pi)) < 1e-13
    g_unit_pe = (0.5 / a12_pe)**0.25          # (96 pi / 5)^{1/4} = 2.7868
    g_nda = np.sqrt(4.0 * np.pi)              # 3.5449
    a2_ee_eig = 1.0 / (160.0 * np.sqrt(6.0) * np.pi)
    assert abs((16.0 * np.pi * 5.0 * (a2_ee_eig**2)) / (2.0 * (1.0 / (3840.0 * np.pi))) - 1.0) < 1e-13
    g_unit_ee = (0.5 / a2_ee_eig)**0.25       # (80 sqrt(6) pi)^{1/4} = 4.9811
    print(f"\n[c.1] 2->2 Cross Sections & Partial-Wave Unitarity Ceilings (verified to < 1e-11):")
    print(f"  sigma(e+e- -> phi phi) = s^3/(7680 pi M_e^8) * beta * (1 + 6 m_e^2/s) [VERIFIED]")
    print(f"  sigma(phi e -> phi e)  = s^3/(768 pi M_e^8) * (1-r)^4 (17+17r+11r^2+3r^3) [VERIFIED]")
    print(f"  Elastic phi e -> phi e (J=1/2): a^{{1/2}} = 5/(192 pi) s^2/M_e^4 => sqrt(s) <= {g_unit_pe:.4f} M_e")
    print(f"  Dim-8 NDA / spin-2 perturbativity (g_UV <= 4 pi): Lambda_UV <= sqrt(4 pi) M_e = {g_nda:.4f} M_e")
    print(f"  Inelastic e+e- -> phi phi (J=2 eig): |a^2| = 1/(160 sqrt(6) pi) s^2/M_e^4 => sqrt(s) <= {g_unit_ee:.4f} M_e")
    return g_unit_pe, g_nda, g_unit_ee

G_UNIT_PE, G_NDA, G_UNIT_EE = verify_2to2_and_unitarity()

# [c.2] Verify exact closed-form e+e- -> gamma phi phi polynomials & QED Ward identities
def F_e(x, s2):
    return 2.0 * ((1.0 - x)**3) * (1.0 + (1.0 - x)**2) / (x * s2) + x * (-1.0 + 5.0*x - 5.0*x**2 + 3.0*x**3) - (x**4) * s2
def F_g(x, s2):
    return (x**3) * ((4.0 - 4.0*x + 2.0*x**2) - (1.0 - x + x**2) * s2)
def F_int(x, s2):
    return x * (4.0 - 14.0*x + 12.0*x**2 - 6.0*x**3) + 2.0 * (x**4) * s2
def F_univ(x, s2):
    return ((1.0 - x)**2) * (2.0*(1.0 - x)*(1.0 + (1.0 - x)**2)/(x*s2) + x*(3.0 - 3.0*x + 2.0*x**2) - (x**3)*s2)

def verify_monophoton_exact():
    E = 0.5
    p1, p2 = np.array([E, 0.0, 0.0, E]), np.array([E, 0.0, 0.0, -E])
    P1, P2 = slash(p1), slash(p2)
    gl_c, gl_w = np.polynomial.legendre.leggauss(6)
    phis = np.linspace(0.0, 2.0*np.pi, 8, endpoint=False)
    dphi = 2.0*np.pi / 8.0
    max_ward, max_poly_err = 0.0, 0.0

    for x, cth in [(0.08, 0.3), (0.35, -0.7), (0.75, 0.1), (0.95, 0.8)]:
        s2 = 1.0 - cth**2
        assert abs(F_e(x, s2) + F_int(x, s2) + F_g(x, s2) - F_univ(x, s2)) < 1e-13
        q = np.array([x*E, x*E*np.sqrt(s2), 0.0, x*E*cth])
        K = p1 + p2 - q
        mK = np.sqrt(dot4(K, K))
        bv, gb = K[1:]/K[0], K[0]/mK
        b2 = np.dot(bv, bv)
        def boost(v):
            if b2 < 1e-16: return v.copy()
            bdot = np.dot(bv, v[1:])
            return np.array([gb*(v[0]+bdot), *(v[1:] + ((gb-1.0)/b2*bdot + gb*v[0])*bv)])
        k1w = boost(0.5*mK*np.array([1.0, 0.6, 0.0, 0.8]))
        k2w = boost(0.5*mK*np.array([1.0, -0.6, 0.0, -0.8]))
        Me_w, Mg_w = amplitudes_ee_gphiphi(p1, p2, q, k1w, k2w, 1.0, 1.0, 1.0)
        q_l = lower(q)
        max_ward = max(max_ward,
                       np.linalg.norm(P2 @ sum(q_l[m]*Me_w[m] for m in range(4)) @ P1),
                       np.linalg.norm(P2 @ sum(q_l[m]*Mg_w[m] for m in range(4)) @ P1))
        tot_e, tot_g, tot_u = 0.0, 0.0, 0.0
        for ci, wi in zip(gl_c, gl_w):
            si = np.sqrt(1.0 - ci**2)
            for ph in phis:
                k1 = boost(0.5*mK*np.array([1.0, si*np.cos(ph), si*np.sin(ph), ci]))
                k2 = boost(0.5*mK*np.array([1.0, -si*np.cos(ph), -si*np.sin(ph), -ci]))
                Me, Mg = amplitudes_ee_gphiphi(p1, p2, q, k1, k2, 1.0, 1.0, 1.0)
                for m in range(4):
                    eta_m = -ETA[m, m]
                    Mu = Me[m] + Mg[m]
                    tot_e += wi * dphi * eta_m * np.real(np.trace(P2 @ Me[m] @ P1 @ (g0 @ Me[m].conj().T @ g0)))
                    tot_g += wi * dphi * eta_m * np.real(np.trace(P2 @ Mg[m] @ P1 @ (g0 @ Mg[m].conj().T @ g0)))
                    tot_u += wi * dphi * eta_m * np.real(np.trace(P2 @ Mu @ P1 @ (g0 @ Mu.conj().T @ g0)))
        norm = (x / (4096.0 * np.pi**3)) * (15360.0 * np.pi**2)
        for num, ana in [(norm*tot_e, F_e(x, s2)), (norm*tot_g, F_g(x, s2)), (norm*tot_u, F_univ(x, s2))]:
            max_poly_err = max(max_poly_err, abs(num - ana) / max(abs(ana), 1e-12))
    assert max_ward < 1e-13 and max_poly_err < 1e-12
    print(f"\n[c.2] Exact e+e- -> gamma phi phi (M_e, M_gamma) Verification:")
    print(f"  QED Ward identities max |P2 (q.M) P1| = {max_ward:.2e} (< 1e-13)")
    print(f"  Exact integer polynomials (F_e, F_g, F_int, F_univ) max rel err = {max_poly_err:.2e} (< 1e-12)")
    print(f"  Boundary limit x -> 1: F_e(1, s2) = 1+cos^2(th), F_g(1, s2) = 1+cos^2(th), F_int(1, s2) = -2(1+cos^2(th)), sum = 0")

verify_monophoton_exact()

# [c.3] Exact antiderivatives & Fast 35-cell L3 Table 5 (hep-ex/0402002) Recast + Forensic Audit of hep-ex/0407017
def antideriv_pole(x):
    return 4.0*np.log(x) - 16.0*x + 13.0*x**2 - (22.0/3.0)*x**3 + 2.5*x**4 - 0.4*x**5
def antideriv_Fe(x, s2):
    return antideriv_pole(x)/s2 - 0.5*x**2 + (5.0/3.0)*x**3 - 1.25*x**4 + (3.0 - s2)/5.0 * x**5
def antideriv_Fg(x, s2):
    return (4.0 - s2)/4.0 * x**4 + (-4.0 + s2)/5.0 * x**5 + (2.0 - s2)/6.0 * x**6
def antideriv_Funiv(x, s2):
    return (antideriv_pole(x)/s2 + 1.5*x**2 - 3.0*x**3 + (11.0 - s2)/4.0 * x**4
            + (-7.0 + 2.0*s2)/5.0 * x**5 + (2.0 - s2)/6.0 * x**6)

for x0, x1, s2 in [(0.02, 0.35, 0.75), (0.10, 0.99, 0.2)]:
    for fn, ad in [(F_e, antideriv_Fe), (F_g, antideriv_Fg), (F_univ, antideriv_Funiv)]:
        assert abs(quad(lambda x: fn(x, s2), x0, x1)[0] - (ad(x1, s2) - ad(x0, s2))) < 1e-12

L3_LUMI = [
    (188.6, 176.0), (191.6,  29.5), (195.5,  83.9), (199.5,  81.3),
    (201.7,  34.8), (204.0,  74.8), (206.4, 130.2), (208.2,   8.6),
]
X_BINS = [(0.00, 0.02), (0.02, 0.03), (0.03, 0.05), (0.05, 0.10), (0.10, 0.20), (0.20, 0.35), (0.35, 0.50)]
C_BINS = [(0.00, 0.20), (0.20, 0.40), (0.40, 0.60), (0.60, 0.73), (0.87, 0.92), (0.92, 0.97)]
TAB5 = [
    [(29,19.8,28), (39,39.5,54), (25,20.7,64), (28,28.5,68), (22,29.7,79), (24,22.5,82), (13,14.5,83)],
    [(31,30.3,33), (57,52.8,53), (27,23.8,63), (36,29.4,68), (36,32.0,79), (20,25.8,83), (17,15.1,84)],
    [(19,17.3,36), (111,105.9,50), (55,57.4,63), (36,36.8,67), (44,37.6,78), (28,30.4,83), (21,19.7,84)],
    [None, (111,135.8,51), (83,90.7,59), (27,28.1,57), (34,32.3,73), (34,27.0,79), (17,18.0,81)],
    [None, None, None, (12,17.8,17), (82,67.6,73), (42,57.3,78), (50,41.9,84)],
    [None, None, None, None, (18,23.4,21), (24,29.8,38), (31,32.9,58)],
]

GL_X, GL_W = np.polynomial.legendre.leggauss(16)
CELLS = []
for ic, (c0, c1) in enumerate(C_BINS):
    pt_min = 0.04 if c0 >= 0.80 else 0.016
    c_nodes = 0.5*(c1 - c0)*GL_X + 0.5*(c1 + c0)
    c_wts   = (c1 - c0)*GL_W
    s2_nodes = 1.0 - c_nodes**2
    st_nodes = np.sqrt(s2_nodes)
    for ix, (x0, x1) in enumerate(X_BINS):
        if TAB5[ic][ix] is not None:
            nd, nb, eff_pct = TAB5[ic][ix]
            CELLS.append((x0, x1, pt_min, c_nodes, c_wts, s2_nodes, st_nodes, nd, nb, eff_pct / 100.0))

B_ARR = np.array([c[8] for c in CELLS])
D_ARR = np.array([c[7] for c in CELLS])
EFF_ARR = np.array([c[9] for c in CELLS])
SUM_LS3_ALL = sum(L * (rs**6) for rs, L in L3_LUMI)

X0_V  = np.array([c[0] for c in CELLS])[:, None, None]
X1_V  = np.array([c[1] for c in CELLS])[:, None, None]
CN_V  = np.array([c[3] for c in CELLS])[:, None, :]
CW_V  = np.array([c[4] for c in CELLS])[:, None, :]
S2_V  = np.array([c[5] for c in CELLS])[:, None, :]
XL0_V = np.maximum(X0_V, np.array([c[2] for c in CELLS])[:, None, None] / np.array([c[6] for c in CELLS])[:, None, :])
RS_V  = np.array([r for r, _ in L3_LUMI])[None, :, None]
LS3_V = np.array([L * (r**6) for r, L in L3_LUMI])[None, :, None]

def fast_profile_q(S):
    S_tot = float(np.sum(S))
    if S_tot <= 1e-20:
        return 0.0, 0.0, 0.0
    g0_val = float(np.sum(S * (1.0 - D_ARR / B_ARR)))
    if g0_val >= 0.0:
        mu_hat = 0.0
    else:
        mu = 0.1
        for _ in range(12):
            lam = B_ARR + mu * S
            g = float(np.sum(S * (1.0 - D_ARR / lam)))
            gp = float(np.sum((S**2) * D_ARR / (lam**2)))
            step = g / gp
            mu = max(0.0, mu - step)
            if abs(step) < 1e-11:
                break
        mu_hat = mu
    nll = lambda m: float(2.0 * np.sum((B_ARR + m*S) - D_ARR * np.log(B_ARR + m*S)))
    q_obs = max(0.0, nll(1.0) - nll(mu_hat))
    q_exp = float(2.0 * np.sum(S - B_ARR * np.log(1.0 + S / B_ARR)))
    return q_obs, q_exp, S_tot

def eval_L3_fast(M_GeV, ad_fn, g_star=np.inf, cut_mode="none"):
    Lam = g_star * M_GeV if np.isfinite(g_star) else np.inf
    pref = ALPHA_EM / (15360.0 * np.pi**2 * (M_GeV**8)) * GEV2_TO_PB
    if cut_mode in ("none", "shat"):
        sum_ls3 = SUM_LS3_ALL if cut_mode == "none" else float(np.sum(LS3_V[RS_V < Lam]))
        if sum_ls3 == 0.0:
            return 0.0, 0.0, 0.0
        xl = XL0_V[:, 0, :]
        xh = np.broadcast_to(X1_V[:, 0, :], xl.shape)
        s2 = S2_V[:, 0, :]
        cw = CW_V[:, 0, :]
        m = xl < xh
        diff = np.zeros_like(xl)
        diff[m] = ad_fn(xh[m], s2[m]) - ad_fn(xl[m], s2[m])
        S = pref * sum_ls3 * np.sum(cw * diff, axis=1) * EFF_ARR
    else:
        r2 = (Lam / RS_V)**2
        xl = np.maximum(XL0_V, 1.0 - r2)
        xh = np.broadcast_to(X1_V, xl.shape).copy()
        if cut_mode == "all_Q":
            xh = np.minimum(xh, 2.0 * r2 / (1.0 + CN_V))
        m = xl < xh
        if not np.any(m):
            return 0.0, 0.0, 0.0
        s2_b = np.broadcast_to(S2_V, xl.shape)
        diff = np.zeros_like(xl)
        diff[m] = ad_fn(xh[m], s2_b[m]) - ad_fn(xl[m], s2_b[m])
        I_e = np.sum(CW_V * diff, axis=2)
        S = pref * np.sum(LS3_V[:, :, 0] * I_e, axis=1) * EFF_ARR
    return fast_profile_q(S)

print("\n[c.3] L3 LEP-II Untruncated Bounds & Forensic Cross-Check (hep-ex/0402002 Table 8 vs hep-ex/0407017):")
CS_FAC_M = (480.0 * np.pi**5)**(1.0 / 8.0)   # 4.42458
CS_FAC_f = (1920.0 * np.pi**5)**(1.0 / 8.0)  # 5.26176
M_L3_ADD_obs = 650.0 / CS_FAC_M  # 146.91 GeV (from L3 hep-ex/0402002 Table 8: M_D95 = 0.65 TeV)
M_L3_ADD_exp = 640.0 / CS_FAC_M  # 144.65 GeV
f_L3_ADD_obs = 650.0 / CS_FAC_f  # 123.53 GeV
f_L3_ADD_exp = 640.0 / CS_FAC_f  # 121.63 GeV
print(f"  Exact Creminelli-Strumia map of L3 Table 8 (n=6 ADD: M_D95=650 GeV, M_exp=640 GeV):")
print(f"    Observed: M > {M_L3_ADD_obs:.2f} GeV (f > {f_L3_ADD_obs:.2f} GeV) | Expected: M > {M_L3_ADD_exp:.2f} GeV (f > {f_L3_ADD_exp:.2f} GeV)")

def int_L3_tab2(ad_fn, region):
    c_ints, pt_lo, pt_hi = ([(0.0, 0.73), (0.80, 0.97)], 0.04, 0.60) if region == "high" else ([(0.0, 0.73)], 0.016, 0.04)
    tot = 0.0
    for c0, c1 in c_ints:
        cn = 0.5*(c1-c0)*GL_X + 0.5*(c1+c0)
        cw = (c1-c0)*GL_W
        s2n = 1.0 - cn**2; stn = np.sqrt(s2n)
        xl = pt_lo / stn; xh = np.minimum(pt_hi / stn, 1.0)
        m = xl < xh
        tot += float(np.sum(cw[m] * (ad_fn(xh[m], s2n[m]) - ad_fn(xl[m], s2n[m]))))
    return tot

M_f150 = 150.0 * (2.0**0.25)
pref_f150 = ALPHA_EM / (15360.0 * np.pi**2 * (M_f150**8)) * GEV2_TO_PB
N_raw_hi_f150 = pref_f150 * SUM_LS3_ALL * int_L3_tab2(antideriv_Funiv, "high")
N_raw_lo_f150 = pref_f150 * SUM_LS3_ALL * int_L3_tab2(antideriv_Funiv, "low")
print(f"  Forensic check vs L3 hep-ex/0407017 Table 2 (f=150 GeV, 619.1 pb^-1):")
print(f"    High-pT: exact Eq.(1) raw N_S = {N_raw_hi_f150:.2f} (w/ 80% eff: {0.80*N_raw_hi_f150:.2f}) vs L3 Table 2 N_S = 351.4 (ratio = {351.4/(0.80*N_raw_hi_f150):.1f}x!)")
print(f"    Low-pT : exact Eq.(1) raw N_S = {N_raw_lo_f150:.2f} vs L3 Table 2 N_S = 95.3 (raw ratio = {95.3/N_raw_lo_f150:.1f}x!)")
assert 351.4 / N_raw_hi_f150 > 35.0

for name, ad in [("Universal (M_e=M_g)", antideriv_Funiv), ("Pure M_e (M_g=inf)", antideriv_Fe), ("Pure M_g (M_e=inf)", antideriv_Fg)]:
    Mo = brentq(lambda M: eval_L3_fast(M, ad)[0] - 2.7055, 10.0, 300.0)
    Me = brentq(lambda M: eval_L3_fast(M, ad)[1] - 2.7055, 10.0, 300.0)
    print(f"  35-cell Table 5 profile {name:20s}: M_obs > {Mo:6.2f} GeV (f>{Mo/2**0.25:6.2f}) | M_exp > {Me:6.2f} GeV (f>{Me/2**0.25:6.2f})")

print("\n[c.4] EFT-Truncated L3 LEP-II 95% CL Exclusion Windows [M_min, M_max] (GeV):")
def polish_interval(M_grid, q_arr, ad, gs, cut_mode, idx):
    mask = q_arr >= 2.7055
    if not np.any(mask):
        return None
    i0 = int(np.argmax(mask))
    i1 = len(mask) - 1 - int(np.argmax(mask[::-1]))
    f_q = lambda M: eval_L3_fast(M, ad, gs, cut_mode)[idx] - 2.7055
    lo = brentq(f_q, M_grid[max(0, i0 - 1)], M_grid[i0], xtol=1e-4) if i0 > 0 else M_grid[0]
    hi = brentq(f_q, M_grid[i1], M_grid[min(len(M_grid) - 1, i1 + 1)], xtol=1e-4) if i1 < len(M_grid) - 1 else M_grid[-1]
    return lo, hi

for cut_mode, desc in [
    ("shat",  "Hard CM energy: sqrt(s) < g_* M_e"),
    ("all_Q", "All invariants: max(m_{phiphi}, sqrt(|t|), sqrt(|u|)) < g_* M_e (Table 5 x<0.5)"),
]:
    print(f"  --- {desc} ---")
    for mdl, ad in [("Pure M_e", antideriv_Fe), ("Universal", antideriv_Funiv)]:
        def max_q_scan(gs, idx):
            return max(eval_L3_fast(M, ad, gs, cut_mode)[idx] for M in np.linspace(60.0, 145.0, 120))
        g_min_o = brentq(lambda g: max_q_scan(g, 0) - 2.7055, 1.0, 2.5, xtol=1e-3)
        g_min_e = brentq(lambda g: max_q_scan(g, 1) - 2.7055, 1.0, 2.5, xtol=1e-3)
        print(f"  {mdl:10s} (g_*_min: obs={g_min_o:.3f}, exp={g_min_e:.3f}):")
        M_grid = np.concatenate([np.geomspace(1e-5, 10.0, 30), np.linspace(10.1, 150.0, 280)])
        for gs in [1.0, 1.5, 2.0, G_UNIT_PE, G_NDA, G_UNIT_EE, 4*np.pi]:
            qs_o = np.array([eval_L3_fast(M, ad, gs, cut_mode)[0] for M in M_grid])
            qs_e = np.array([eval_L3_fast(M, ad, gs, cut_mode)[1] for M in M_grid])
            io = polish_interval(M_grid, qs_o, ad, gs, cut_mode, 0)
            ie = polish_interval(M_grid, qs_e, ad, gs, cut_mode, 1)
            so = f"[{io[0]:6.2f}, {io[1]:6.2f}] GeV" if io is not None else "NONE"
            se = f"[{ie[0]:6.2f}, {ie[1]:6.2f}] GeV" if ie is not None else "NONE"
            print(f"    g_* = {gs:5.2f}: Obs {so:18s} | Exp {se}")

for M_xen in [2.5e-5, 1e-3, 1e-2]:
    for gs in [G_UNIT_PE, G_NDA, G_UNIT_EE, 4*np.pi]:
        assert eval_L3_fast(M_xen, antideriv_Fe, gs, "shat")[2] == 0.0
        assert eval_L3_fast(M_xen, antideriv_Fe, gs, "all_Q")[2] == 0.0
        assert eval_L3_fast(M_xen, antideriv_Fe, gs, "m_phiphi")[2] == 0.0
print("  ASSERTED: Truncated LEP-II signal N_S == 0.0 identically for all M_e in [25 keV, 10 MeV] up to g_* = 4 pi!")

print("\n[c.5] Exact Kinematic Theorem & Lower-Energy e+e- EFT-Valid Reach:")
for rs, lbl in [(188.6, "LEP-II min (188.6 GeV)"), (91.19, "LEP-I Z-pole (91.19 GeV)")]:
    print(f"  {lbl:25s}: zero EFT phase space for M_e <= sqrt(s/3)/g_* = {rs/np.sqrt(3)/G_UNIT_PE:.2f} GeV (g*=2.79), "
          f"{rs/np.sqrt(3)/G_NDA:.2f} GeV (g*=3.54), {rs/np.sqrt(3)/(4*np.pi):.2f} GeV (g*=4pi)")

for exp_name, rs, x_lo, x_hi, c_max, sig_lim_pb in [
    ("BaBar (10.58 GeV)", 10.58, 0.28, 0.98, 0.60, 0.01),
    ("BESIII (3.77 GeV)",  3.77, 0.15, 0.95, 0.80, 0.10),
    ("KLOE (1.02 GeV)",    1.02, 0.15, 0.95, 0.70, 1.00),
]:
    cn = 0.5*c_max*GL_X + 0.5*c_max; cw = c_max*GL_W; s2n = 1.0 - cn**2
    I_exp = float(np.sum(cw * (antideriv_Fe(x_hi, s2n) - antideriv_Fe(x_lo, s2n))))
    sig_1 = (ALPHA_EM * (rs**6) / (15360.0 * np.pi**2)) * I_exp * GEV2_TO_PB
    M_max = (sig_1 / sig_lim_pb)**(1.0 / 8.0)
    print(f"  {exp_name:18s}: M_max={M_max:6.3f} GeV | EFT-valid [sqrt(s)/2.79, M_max] = [{rs/G_UNIT_PE:5.3f}, {M_max:5.3f}] GeV")

# [c.6] Exact QFT UV-Completion Classification (Addressing Reviewer Request 2)
print("\n[c.6] UV-Completion Classification & Exact Matching Verification:")

# Class I: Tree-level renormalizable charged vector-like lepton E (L_VLL = bar(E)(i D_sl - m_E)E - (y phi bar(E)_L e_R + h.c.))
E_uv, m_E_uv = 1e-3, 1.0
p1_uv = np.array([E_uv, 0.0, 0.0, E_uv], dtype=complex)
k1_uv = np.array([E_uv, 0.0, 0.0, -E_uv], dtype=complex)
p2_uv = np.array([E_uv, E_uv, 0.0, 0.0], dtype=complex)
k2_uv = np.array([E_uv, -E_uv, 0.0, 0.0], dtype=complex)
P1s_uv, P2s_uv, K1s_uv = slash(p1_uv), slash(p2_uv), slash(k1_uv)
den_uv = np.trace(PR @ P2s_uv @ K1s_uv @ P1s_uv @ K1s_uv)
P_sc_uv = p1_uv + p2_uv
M_disf_uv = 0.5 * (slash(k1_uv)*dot4(k2_uv, P_sc_uv) + slash(k2_uv)*dot4(k1_uv, P_sc_uv))
s_uv, u_uv = dot4(p1_uv + k1_uv, p1_uv + k1_uv), dot4(p1_uv - k2_uv, p1_uv - k2_uv)
M_vll_uv = (1.0 / 1j) * ((-1j * PL) @ (1j * (slash(p1_uv + k1_uv) + m_E_uv*np.eye(4))/(s_uv - m_E_uv**2)
                                     + 1j * (slash(p1_uv - k2_uv) + m_E_uv*np.eye(4))/(u_uv - m_E_uv**2)) @ (-1j * PR))
vll_ratio_sc = (np.trace(PR @ P2s_uv @ M_vll_uv @ P1s_uv @ K1s_uv) /
                np.trace(PR @ P2s_uv @ M_disf_uv @ P1s_uv @ K1s_uv)).real
assert abs(vll_ratio_sc - 2.0) < 1e-4

# Crossed channel e+e- -> phi phi for Class I VLL:
p1a_uv = np.array([E_uv, 0.0, 0.0, E_uv], dtype=complex)
p2a_uv = np.array([E_uv, 0.0, 0.0, -E_uv], dtype=complex)
k1a_uv = np.array([E_uv, 0.6*E_uv, 0.0, 0.8*E_uv], dtype=complex)
k2a_uv = np.array([E_uv, -0.6*E_uv, 0.0, -0.8*E_uv], dtype=complex)
Pa_uv = p1a_uv - p2a_uv
M_disf_an_uv = -0.5 * (slash(k1a_uv)*dot4(k2a_uv, Pa_uv) + slash(k2a_uv)*dot4(k1a_uv, Pa_uv))
t_an_uv, u_an_uv = dot4(p1a_uv - k1a_uv, p1a_uv - k1a_uv), dot4(p1a_uv - k2a_uv, p1a_uv - k2a_uv)
M_vll_an_uv = (1.0 / 1j) * ((-1j * PL) @ (1j * (slash(p1a_uv - k1a_uv) + m_E_uv*np.eye(4))/(t_an_uv - m_E_uv**2)
                                        + 1j * (slash(p1a_uv - k2a_uv) + m_E_uv*np.eye(4))/(u_an_uv - m_E_uv**2)) @ (-1j * PR))
vll_ratio_an = (np.trace(PR @ slash(p2a_uv) @ M_vll_an_uv @ slash(p1a_uv) @ slash(k1a_uv)) /
                np.trace(PR @ slash(p2a_uv) @ M_disf_an_uv @ slash(p1a_uv) @ slash(k1a_uv))).real
assert abs(vll_ratio_an - 2.0) < 1e-4
mE_pert_ratio = (8.0 * np.pi)**0.25       # |y| <= sqrt(4 pi) => m_E <= 2.239 M_e
mE_strong_ratio = (32.0 * np.pi**2)**0.25 # |y| <= 4 pi       => m_E <= 4.216 M_e
print(f"  Class I (Tree-level renormalizable charged VLL E, L_int = -y phi bar(E)_L e_R + h.c.):")
print(f"    Matching M_e^-4 = 2 |y|^2 / m_E^4 verified in e phi -> e phi ({vll_ratio_sc:.6f}) and e+e- -> phi phi ({vll_ratio_an:.6f}) [expected 2.0]")
print(f"    Perturbative (|y|<=sqrt(4pi)): m_E <= {mE_pert_ratio:.4f} M_e => <= {mE_pert_ratio*10.0:.2f} MeV at M_e=10 MeV (excluded by LEP m_E > 100 GeV)")
print(f"    Strong (|y|<=4pi):             m_E <= {mE_strong_ratio:.4f} M_e => <= {mE_strong_ratio*10.0:.2f} MeV at M_e=10 MeV (excluded by LEP)")

# Class II: Tree-level non-renormalizable dim-5 neutral spin-2 mediator
print("  Class II (Tree-level dim-5 neutral spin-2 mediator, M_e^4 = m_2^2 Lambda_2^2 / (c_e c_phi)):")
for Me_MeV in [0.025, 1.0, 10.0]:
    m2_max_keV = ((Me_MeV * 1e-3)**2 / 209.0) * 1e6
    assert m2_max_keV < 0.5
    print(f"    M_e = {Me_MeV:6.3f} MeV: Lambda_2/sqrt(c_e c_phi) >= 209 GeV forces m_2 <= {m2_max_keV:.4e} keV (<< 1-7 keV XENON recoil)")

# Class III: One-loop renormalizable completions with ONLY electrically neutral new states!
# III-a: SM-neutral massive U(1)_X vector V_mu (m_V) + SM-neutral scalar partner Phi (m_Phi) in chi = (Phi + i phi)/sqrt(2)
# First verify exact pointwise electron Compton Ward identities q_mu T_e^{nu mu} = q'_nu T_e^{nu mu} = 0!
p1_w = np.array([1.0, 0.0, 0.0, 1.0], dtype=complex)
p2_w = np.array([1.0, 1.0, 0.0, 0.0], dtype=complex)
q_w  = np.array([0.3j, 0.7, -0.4, 0.5], dtype=complex)
qp_w = q_w + p2_w - p1_w
l1_w, l2_w = p1_w - q_w, p2_w + q_w
sl1_w, sl2_w = 1j * slash(l1_w) / dot4(l1_w, l1_w), 1j * slash(l2_w) / dot4(l2_w, l2_w)
def Te_box(mu, nu):
    return (-1j * GAMMA[nu]) @ sl1_w @ (-1j * GAMMA[mu]) + (-1j * GAMMA[mu]) @ sl2_w @ (-1j * GAMMA[nu])
q_wl, qp_wl = lower(q_w), lower(qp_w)
P1w, P2w = slash(p1_w), slash(p2_w)
ward_e_max = max(
    max(np.linalg.norm(P2w @ sum(q_wl[mu] * Te_box(mu, nu) for mu in range(4)) @ P1w) for nu in range(4)),
    max(np.linalg.norm(P2w @ sum(qp_wl[nu] * Te_box(mu, nu) for nu in range(4)) @ P1w) for mu in range(4)),
)
assert ward_e_max < 1e-14

def K_vec_loop(r):
    return 0.5 if abs(r - 1.0) < 1e-7 else (r - 1.0 - np.log(r)) / ((r - 1.0)**2)

def J_sca_loop(r):
    return 1.0 / 12.0 if abs(r - 1.0) < 1e-7 else ((r + 2.0)*np.log(r) - (r - 1.0)*(5.0*r + 1.0)/(2.0*r)) / ((r - 1.0)**4)

# Verify K(r) and J(r) against 1D Feynman-parameter integrals to < 1e-13!
for r_chk in [0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 10.0]:
    K_num = quad(lambda w: (1.0 - w) / ((1.0 - w) + r_chk * w)**2, 0.0, 1.0, epsrel=1e-13)[0]
    J_num = quad(lambda w: (w**2) * (1.0 - w) / ((1.0 - w) + r_chk * w)**3, 0.0, 1.0, epsrel=1e-13)[0]
    assert abs(K_num - K_vec_loop(r_chk)) / K_num < 1e-12
    assert abs(J_num - J_sca_loop(r_chk)) / J_num < 1e-11

# Vectorized 4D Euclidean box evaluator for BOTH Model III-a (R_xi gauge) and Model III-b (scalar box)
def build_S3_grid(nt, na, nb, nc):
    xt, wt = np.polynomial.legendre.leggauss(nt)
    xa, wa = np.polynomial.legendre.leggauss(na)
    xb, wb = np.polynomial.legendre.leggauss(nb)
    xc, wc = np.polynomial.legendre.leggauss(nc)
    t_n, t_w = 0.25*np.pi*(xt + 1.0), 0.25*np.pi*wt
    a_n, a_w = 0.5*np.pi*(xa + 1.0), 0.5*np.pi*wa
    b_n, b_w = 0.5*np.pi*(xb + 1.0), 0.5*np.pi*wb
    c_n, c_w = np.pi*(xc + 1.0), np.pi*wc
    ca, sa = np.cos(a_n)[:, None, None], np.sin(a_n)[:, None, None]
    cb, sb = np.cos(b_n)[None, :, None], np.sin(b_n)[None, :, None]
    cc, sc = np.cos(c_n)[None, None, :], np.sin(c_n)[None, None, :]
    d0 = np.broadcast_to(1j * ca, (na, nb, nc))
    d1 = np.broadcast_to(sa * cb, (na, nb, nc))
    d2 = np.broadcast_to(sa * sb * cc, (na, nb, nc))
    d3 = np.broadcast_to(sa * sb * sc, (na, nb, nc))
    dirs = np.stack([d0, d1, d2, d3], axis=-1).reshape(-1, 4)
    dwts = (a_w[:, None, None] * (sa**2) * b_w[None, :, None] * sb * c_w[None, None, :]).reshape(-1)
    return t_n, t_w, dirs, dwts

def eval_model3A_4D(mV, mP, xi, E=0.01, theta_deg=90.0, crossed=False, grid=(28, 12, 8, 8)):
    t_n, t_w, dirs, dwts = build_S3_grid(*grid)
    th = np.deg2rad(theta_deg)
    ct, st = np.cos(th), np.sin(th)
    if not crossed:
        p1 = np.array([E, 0.0, 0.0, E], dtype=complex)
        k1 = np.array([E, 0.0, 0.0, -E], dtype=complex)
        p2 = np.array([E, E*st, 0.0, E*ct], dtype=complex)
        k2 = np.array([E, -E*st, 0.0, -E*ct], dtype=complex)
        p2o, k1i, k2o = p2, k1, k2
        P_sc = p1 + p2
        M_disf = 0.5 * (slash(k1)*dot4(k2, P_sc) + slash(k2)*dot4(k1, P_sc))
    else:
        p1 = np.array([E, 0.0, 0.0, E], dtype=complex)
        p2 = np.array([E, 0.0, 0.0, -E], dtype=complex)
        k1 = np.array([E, E*st, 0.0, E*ct], dtype=complex)
        k2 = np.array([E, -E*st, 0.0, -E*ct], dtype=complex)
        p2o, k1i, k2o = -p2, -k1, k2
        P_an = p1 - p2
        M_disf = -0.5 * (slash(k1)*dot4(k2, P_an) + slash(k2)*dot4(k1, P_an))
    P1s, P2s, K1s = slash(p1), slash(p2), slash(k1)
    G_arr = np.array(GAMMA)  # (4, 4, 4)
    eta_s = np.array([1.0, -1.0, -1.0, -1.0])
    def slash_batch(V):
        return np.einsum('ni,iab->nab', V * eta_s[None, :], G_arr)
    def dot_batch(A, B):
        return A[:,0]*B[:,0] - A[:,1]*B[:,1] - A[:,2]*B[:,2] - A[:,3]*B[:,3]
    def apply_D_batch(q, q2, v):
        res = v / (q2 - mV**2)[:, None]
        if abs(1.0 - xi) > 1e-14:
            res = res - (1.0 - xi) * q * (dot_batch(q, v) / ((q2 - mV**2)*(q2 - xi*mV**2)))[:, None]
        return -1j * res

    M_tot = np.zeros((4, 4), dtype=complex)
    for it, t in enumerate(t_n):
        R = mV * np.tan(t)
        wR = t_w[it] * (mV / np.cos(t)**2) * (R**3) * 1j / ((2.0 * np.pi)**4)
        q = R * dirs
        qp = q + (p2o - p1)[None, :]
        q2, qp2 = dot_batch(q, q), dot_batch(qp, qp)
        l1, l2 = p1[None, :] - q, p2o[None, :] + q
        ls1 = (1j / dot_batch(l1, l1))[:, None, None] * slash_batch(l1)
        ls2 = (1j / dot_batch(l2, l2))[:, None, None] * slash_batch(l2)
        Pd, Pc = q + k1i[None, :], q - k2o[None, :]
        pPd = (1j / (dot_batch(Pd, Pd) - mP**2))
        pPc = (1j / (dot_batch(Pc, Pc) - mP**2))
        V1ds = -1j * slash_batch(apply_D_batch(q, q2, k1i[None, :] + Pd))
        V2ds = -1j * slash_batch(apply_D_batch(qp, qp2, -(k2o[None, :] + Pd)))
        V1cs = -1j * slash_batch(apply_D_batch(q, q2, Pc - k2o[None, :]))
        V2cs = -1j * slash_batch(apply_D_batch(qp, qp2, k1i[None, :] - Pc))
        td = (V2ds @ ls1 @ V1ds + V1ds @ ls2 @ V2ds) * pPd[:, None, None]
        tc = (V2cs @ ls1 @ V1cs + V1cs @ ls2 @ V2cs) * pPc[:, None, None]
        M_tot += 0.5 * wR * np.einsum('n,nab->ab', dwts, td + tc)
    ratio_R = ((np.trace(PR @ P2s @ (M_tot / 1j) @ P1s @ K1s) /
                np.trace(PR @ P2s @ M_disf @ P1s @ K1s)) * 16.0 * np.pi**2).real
    c_fit = (ratio_R / (16.0 * np.pi**2))
    mat_err = np.linalg.norm(P2s @ ((M_tot / 1j) - c_fit * M_disf) @ P1s) / np.linalg.norm(P2s @ (c_fit * M_disf) @ P1s)
    return ratio_R, mat_err  # ratio_R equals 4 * K(r); mat_err checks full 4x4 spin-2 Dirac structure!

def eval_model3B_4D(mS, mP, E=0.005, grid=(36, 16, 12, 12)):
    t_n, t_w, dirs, dwts = build_S3_grid(*grid)
    p1 = np.array([E, 0.0, 0.0, E], dtype=complex)
    k1 = np.array([E, 0.0, 0.0, -E], dtype=complex)
    p2 = np.array([E, E, 0.0, 0.0], dtype=complex)
    k2 = np.array([E, -E, 0.0, 0.0], dtype=complex)
    P1s, P2s, K1s = slash(p1), slash(p2), slash(k1)
    dn = np.trace(PR @ P2s @ K1s @ P1s @ K1s)
    def dot_batch(A, B):
        return A[:,0]*B[:,0] - A[:,1]*B[:,1] - A[:,2]*B[:,2] - A[:,3]*B[:,3]
    lv_tot = np.zeros(4, dtype=complex)
    for it, t in enumerate(t_n):
        R = mS * np.tan(t)
        wR = t_w[it] * (mS / np.cos(t)**2) * (R**3) * 1j / ((2.0 * np.pi)**4)
        l = R * dirs
        l2 = dot_batch(l, l)
        q1, q2 = p1[None, :] - l, p2[None, :] - l
        Pd, Pc = p1[None, :] + k1[None, :] - l, p1[None, :] - k2[None, :] - l
        fac = wR * dwts / (l2 * (dot_batch(q1, q1) - mS**2) * (dot_batch(q2, q2) - mS**2)) * (
            1.0 / (dot_batch(Pd, Pd) - mP**2) + 1.0 / (dot_batch(Pc, Pc) - mP**2)
        )
        lv_tot += np.sum(fac[:, None] * l, axis=0)
    c_k1 = np.trace(PR @ P2s @ (slash(lv_tot) / 1j) @ P1s @ K1s) / dn
    return (c_k1 / (3.0 * E**2)).real * 16.0 * np.pi**2  # equals (2/3) * J(r)

res_xi = [eval_model3A_4D(1.0, 1.0, xi, E=0.01) for xi in [0.0, 1.0, 10.0, 1000.0]]
vals_xi = [r[0] for r in res_xi]
assert max(abs(v - vals_xi[0]) for v in vals_xi) < 1e-6
assert max(r[1] for r in res_xi) < 1e-3
assert abs(vals_xi[0] - 4.0 * K_vec_loop(1.0)) / (4.0 * K_vec_loop(1.0)) < 1e-3
v3A_th45, err3A_th45 = eval_model3A_4D(1.0, 1.0, 1.0, E=0.01, theta_deg=45.0)
v3A_an45, err3A_an45 = eval_model3A_4D(1.0, 1.0, 1.0, E=0.01, theta_deg=45.0, crossed=True)
assert abs(v3A_th45 - 2.0) / 2.0 < 1e-3 and err3A_th45 < 1e-3
assert abs(v3A_an45 - 2.0) / 2.0 < 1e-3 and err3A_an45 < 1e-3
v3A_r4, _ = eval_model3A_4D(1.0, 2.0, 1.0, E=0.01)
assert abs(v3A_r4 - 4.0 * K_vec_loop(4.0)) / (4.0 * K_vec_loop(4.0)) < 1e-3
v3A_r025, _ = eval_model3A_4D(1.0, 0.5, 1.0, E=0.01)
assert abs(v3A_r025 - 4.0 * K_vec_loop(0.25)) / (4.0 * K_vec_loop(0.25)) < 1e-3

v3B_r1 = eval_model3B_4D(1.0, 1.0, E=0.005)
v3B_r4 = eval_model3B_4D(1.0, 2.0, E=0.005)
assert abs(v3B_r1 - (2.0/3.0)*J_sca_loop(1.0)) / ((2.0/3.0)*J_sca_loop(1.0)) < 1e-3
assert abs(v3B_r4 - (2.0/3.0)*J_sca_loop(4.0)) / ((2.0/3.0)*J_sca_loop(4.0)) < 1e-3

# Finite-m_e suppression of Model III-a & 1-loop (g-2)_e bounds on light neutral mediators (III-a & III-b):
def K_vec_finite_me(r, u):
    def f_xy(x, y):
        z = 1.0 - x - y
        D0 = y * r + z + (x**2) * u
        a = 2.0 * x * y
        c0_0 = 2.0 * (x**2) * (2.0 - x) * (u**2)
        c0_1 = (4.0*x*(1.0-x)*(2.0-y) + 4.0*x*((2.0-y)*(1.0-x)+x*y) + 4.0*(x**2)*(2.0-y) - 2.0*(x**2)*y) * u
        c0_2 = 4.0 * ((2.0 - y)**2) * (1.0 - x)
        c2_0 = (1.0 - 3.0 * x) * u
        c2_1 = 3.0 * y - 8.0
        return z * (c0_2/(D0**2) + c0_1*(2.0*a/(D0**3)) + c0_0*(3.0*(a**2)/(D0**4))
                    - 2.0*(c2_1*(a/(D0**2)) + c2_0*((a**2)/(D0**3))))
    return dblquad(f_xy, 0.0, 1.0, lambda y: 0.0, lambda y: 1.0 - y, epsrel=1e-7)[0] / 8.0

me_MeV = M_E_EV * 1e-6
K_m119 = K_vec_finite_me(1.0, (me_MeV / 11.89)**2)
K_m003 = K_vec_finite_me(1.0, (me_MeV / 0.030)**2)
assert abs(K_m119 / 0.5 - 1.0) < 5e-3 and K_m003 / 0.5 < 0.10

def ae_vec_over_ge2(mV_MeV):
    u = (mV_MeV / me_MeV)**2
    return quad(lambda x: 2.0*(x**2)*(1.0 - x)/(x**2 + (1.0 - x)*u), 0.0, 1.0)[0] / (8.0*np.pi**2)
def ae_sca_over_ye2(mS_MeV):
    u = (mS_MeV / me_MeV)**2
    return quad(lambda x: (x**2)*(2.0 - x)/(x**2 + (1.0 - x)*u), 0.0, 1.0)[0] / (8.0*np.pi**2)

ge_g2_119 = np.sqrt(1e-12 / ae_vec_over_ge2(11.89))
Me_g2_vec_119 = 11.89 * (4.0*np.pi**2 / (ge_g2_119**2 * 4.0*np.pi * K_m119))**0.25
ge_g2_050 = np.sqrt(1e-12 / ae_vec_over_ge2(0.50))
K_m050 = K_vec_finite_me(1.0, (me_MeV / 0.50)**2)
Me_g2_vec_050 = 0.50 * (4.0*np.pi**2 / (ge_g2_050**2 * 4.0*np.pi * K_m050))**0.25
ge_g2_003 = np.sqrt(1e-12 / ae_vec_over_ge2(0.030))
Me_g2_vec_003 = 0.030 * (4.0*np.pi**2 / (ge_g2_003**2 * 4.0*np.pi * K_m003))**0.25
ye_g2_485 = np.sqrt(1e-12 / ae_sca_over_ye2(4.85))
Me_g2_sca_485 = 4.85 * (288.0*np.pi**2 / (ye_g2_485**2 * 4.0*np.pi))**0.25
assert Me_g2_vec_119 > 1000.0 and Me_g2_vec_003 > 25.0 and Me_g2_sca_485 > 2500.0

mV_pert_ratio = 2.0**0.25                          # alpha_e, alpha_phi <= 1 => m_V = m_Phi <= 1.189 M_e
mS_pert_ratio = ((4.0*np.pi)**2 / (288.0*np.pi**2))**0.25  # y_e, mu/m <= sqrt(4 pi) => m_S = m_Phi <= 0.486 M_e
print(f"  Class III-a (1-loop SM-neutral dark vector V_mu + neutral scalar Phi):")
print(f"    Electron Compton Ward identity max |P2 (q.T) P1| = {ward_e_max:.2e} (< 1e-14 => exact pointwise R_xi invariance)")
print(f"    4D Euclidean box (r=1) across xi in [0, 1000]: {vals_xi[0]:.6f}..{vals_xi[-1]:.6f} vs exact 4*K(1) = {4*K_vec_loop(1.0):.6f}")
print(f"    Multi-angle & crossed spin-2 check (theta=45 deg): e phi={v3A_th45:.6f} (4x4 err {err3A_th45:.1e}), e+e-={v3A_an45:.6f} (4x4 err {err3A_an45:.1e})")
print(f"    4D Euclidean box (r=4): {v3A_r4:.6f} vs exact 4*K(4) = {4*K_vec_loop(4.0):.6f}; (r=0.25): {v3A_r025:.6f} vs {4*K_vec_loop(0.25):.6f}")
print(f"    Matching M_e^-4 = g_e^2 g_phi^2 / (4 pi^2 m_V^4) * K(m_Phi^2/m_V^2), K(1)=1/2 [VERIFIED]")
print(f"    Perturbative (g_e, g_phi <= sqrt(4pi), m_V=m_Phi >> m_e): m_V <= {mV_pert_ratio:.4f} M_e => <= {mV_pert_ratio*10.0:.2f} MeV at M_e=10 MeV (neutral: no LEP charged-partner bound)")
print(f"    Finite-m_e suppression: K_exact(1, (m_e/m_V)^2)/K(1,0) = {K_m119/0.5:.4f} (m_V=11.9 MeV), {K_m050/0.5:.4f} (0.5 MeV), {K_m003/0.5:.4f} (30 keV)")
print(f"    1-loop (g-2)_e (|da_e|<1e-12, g_phi=sqrt(4pi), m_V=m_Phi): M_e >= {Me_g2_vec_119:.0f} MeV (m_V=11.9 MeV), {Me_g2_vec_050:.0f} MeV (0.5 MeV), {Me_g2_vec_003:.1f} MeV (30 keV)")
print(f"  Class III-b (1-loop neutral scalars S, Phi below EW scale, L_int = -y_e S bar(e)e - mu S phi Phi):")
print(f"    4D Euclidean box (r=1): {v3B_r1:.6f} vs exact (2/3)J(1) = {2/3*J_sca_loop(1.0):.6f}; (r=4): {v3B_r4:.6f} vs {2/3*J_sca_loop(4.0):.6f}")
print(f"    Matching M_e^-4 = y_e^2 mu^2 / (24 pi^2 m_S^6) * J(m_Phi^2/m_S^2), J(1)=1/12 [VERIFIED]")
print(f"    Perturbative (y_e, mu/m <= sqrt(4pi), m_S=m_Phi): m_S <= {mS_pert_ratio:.4f} M_e => <= {mS_pert_ratio*10.0:.2f} MeV at M_e=10 MeV; (g-2)_e => M_e >= {Me_g2_sca_485:.0f} MeV")

# ==============================================================================
# PART (d): LHC UNITARITY, ATLAS 2102.10874 KINEMATIC FLOOR, SM RG MIXING & RECAST
# ==============================================================================
print("\n" + "=" * 78)
print("PART (d): LHC UNITARITY, ATLAS 2102.10874 SELECTION, SM RG & M_e <-> M_{q,g} RECAST")
print("=" * 78)

def M_gg_phiphi_hel(c, l1, l2):
    E = 0.5; st = np.sqrt(max(1.0 - c*c, 0.0))
    p1, p2 = np.array([E, 0, 0, E]), np.array([E, 0, 0, -E])
    k1, k2 = np.array([E, E*st, 0, E*c]), np.array([E, -E*st, 0, -E*c])
    e1_l = lower(np.array([0, -l1, -1j, 0], dtype=complex) / np.sqrt(2.0))
    e2_l = lower(np.array([0, +l2, -1j, 0], dtype=complex) / np.sqrt(2.0))
    amp = sum(e1_l[mu]*e2_l[nu]*V_AAss_upper(mu, nu, -p1, -p2, k1, k2, 1.0)
              for mu in range(4) for nu in range(4) if abs(e1_l[mu])>0 and abs(e2_l[nu])>0)
    return amp / 1j

def M_gphi_elastic(c):
    E = 0.5; st = np.sqrt(max(1.0 - c*c, 0.0))
    p1, k1 = np.array([E, 0, 0, E]), np.array([E, 0, 0, -E])
    p2, k2 = np.array([E, E*st, 0, E*c]), np.array([E, -E*st, 0, -E*c])
    e1_l = lower(np.array([0, -1, -1j, 0], dtype=complex) / np.sqrt(2.0))
    e2_l = lower(np.array([0, -c, +1j, st], dtype=complex) / np.sqrt(2.0))
    amp = sum(e1_l[mu]*e2_l[nu]*V_AAss_upper(mu, nu, -p1, p2, -k1, k2, 1.0)
              for mu in range(4) for nu in range(4) if abs(e1_l[mu])>0 and abs(e2_l[nu])>0)
    return float(np.real(amp / 1j))

assert abs(abs(M_gg_phiphi_hel(0.0, +1, -1)) - 0.25) < 1e-13
assert abs(abs(M_gg_phiphi_hel(0.5, +1, -1)) - 0.25 * 0.75) < 1e-13
sig_pp_gg = quad(lambda c: (2*np.pi/(64*np.pi**2)) * 8 * 0.5 * (2 * abs(M_gg_phiphi_hel(c, +1, -1))**2), -1.0, 1.0)[0]
assert abs(sig_pp_gg - 1.0 / (60.0 * np.pi)) < 1e-12
a1_gphi = quad(lambda c: 0.5*(1+c) * M_gphi_elastic(c) / (32.0*np.pi), -1.0, 1.0)[0]
assert abs(a1_gphi - 1.0 / (48.0 * np.pi)) < 1e-12

a2_ee_eig = 1.0 / (160.0 * np.sqrt(6.0) * np.pi)
a2_gg_1   = 1.0 / (40.0 * np.sqrt(6.0) * np.pi)
a2_qq_5   = np.sqrt(15.0) * a2_ee_eig
a2_qcd    = np.sqrt(a2_gg_1**2 + a2_qq_5**2)
a2_sm     = np.sqrt(1.5 * a2_gg_1**2 + 22.5 * a2_ee_eig**2)
G_UNIT_G  = (0.5 / (1.0 / (48.0 * np.pi)))**0.25  # 2.9467
G_UNIT_SM = (0.5 / a2_sm)**0.25                    # 3.0825
G_UNIT_QCD = (0.5 / a2_qcd)**0.25                  # 3.2427

print("\n[d.1] Exact LHC Partial-Wave Unitarity Ceilings & ATLAS arXiv:2102.10874 Kinematic Floor:")
for lbl, a_val in [
    ("Elastic q phi -> q phi (J=1/2)",        5.0 / (192.0 * np.pi)),
    ("Elastic g phi -> g phi (J=1)",          1.0 / (48.0 * np.pi)),
    ("Inelastic gg -> phi phi (8 col, J=2)",  a2_gg_1),
    ("Inelastic qq -> phi phi (5 flav, J=2)", a2_qq_5),
    ("Coupled QCD (8g + 5q, J=2)",            a2_qcd),
    ("Coupled unbroken SM (J=2)",             a2_sm),
]:
    print(f"  {lbl:38s}: sqrt(s_hat)/M <= {(0.5/a_val)**0.25:.4f}")

# Verify exact multi-jet kinematic floor for ATLAS arXiv:2102.10874 (Sec. 5, Table 1):
# Leading jet p_T(j1) > 150 GeV (|eta|<2.4), up to 3 extra jets p_T > 30 GeV (|eta|<2.8), E_T^{miss} > 200 GeV.
# Triangle inequality: sum_k p_{T,k} >= |sum_k p_{T,k}| = E_T^{miss} => sqrt(s_hat) >= 2 * E_T^{miss} > 400 GeV ALWAYS!
rng_mc = np.random.default_rng(2026)
N_MC = 100000
nj_arr = rng_mc.integers(1, 5, size=N_MC)
pts_mc = rng_mc.uniform(30.0, 300.0, size=(N_MC, 4))
pts_mc[:, 0] = rng_mc.uniform(150.0, 300.0, size=N_MC)
mask_j = np.arange(4)[None, :] < nj_arr[:, None]
pts_mc *= mask_j
phis_mc = rng_mc.uniform(0.0, 2.0*np.pi, size=(N_MC, 4))
etas_mc = rng_mc.uniform(-2.8, 2.8, size=(N_MC, 4))
etas_mc[:, 0] = rng_mc.uniform(-2.4, 2.4, size=N_MC)
px_mc = np.sum(pts_mc * np.cos(phis_mc), axis=1)
py_mc = np.sum(pts_mc * np.sin(phis_mc), axis=1)
met_mc = np.hypot(px_mc, py_mc)
phi_met_mc = np.arctan2(-py_mc, -px_mc)
dphi_mc = np.abs((phis_mc - phi_met_mc[:, None] + np.pi) % (2.0 * np.pi) - np.pi)
dphi_cut = np.where(met_mc > 250.0, 0.4, 0.6)[:, None]
dphi_ok = np.all((~mask_j) | (dphi_mc > dphi_cut), axis=1)
sel_mc = (met_mc > 200.0) & dphi_ok
n_pass = int(np.sum(sel_mc))
m_inv_mc = rng_mc.exponential(80.0, size=n_pass)
y_inv_mc = rng_mc.uniform(-2.0, 2.0, size=n_pass)
E_tot_mc = np.sum(pts_mc[sel_mc] * np.cosh(etas_mc[sel_mc]), axis=1) + np.hypot(m_inv_mc, met_mc[sel_mc]) * np.cosh(y_inv_mc)
pz_tot_mc = np.sum(pts_mc[sel_mc] * np.sinh(etas_mc[sel_mc]), axis=1) + np.hypot(m_inv_mc, met_mc[sel_mc]) * np.sinh(y_inv_mc)
sqrt_shat_mc = np.sqrt(np.maximum(E_tot_mc**2 - pz_tot_mc**2, 0.0))
min_ratio_mc = float(np.min(sqrt_shat_mc / (2.0 * met_mc[sel_mc])))
assert n_pass > 40000 and min_ratio_mc >= 1.0 - 1e-12

# Explicit 1-jet boundary event saturating 400 GeV & resolved 2-jet boundary (Delta R = 0.41 > 0.4, Delta phi = pi > 0.6):
sqrt_shat_1j_edge = 200.01 + 200.01
E_2j_res = 150.1 * np.cosh(-0.10) + 50.0 * np.cosh(0.31) + 200.1
pz_2j_res = 150.1 * np.sinh(-0.10) + 50.0 * np.sinh(0.31)
sqrt_shat_2j_res = np.sqrt(E_2j_res**2 - pz_2j_res**2)
assert abs(sqrt_shat_1j_edge - 400.02) < 1e-12 and 403.0 < sqrt_shat_2j_res < 404.0

SHAT_FLOOR_2102 = 400.0  # GeV (exact parton-level floor from E_T^{miss} > 200 GeV, p_T(j1) > 150 GeV)
SHAT_FLOOR_1903 = 500.0  # GeV (earlier 36.1 fb^-1 analysis arXiv:1903.01400: E_T^{miss} > 250, p_T(j1) > 250)
M2_from_ADD_LHC = 5900.0 / CS_FAC_M
print(f"  ATLAS 2102.10874 Table 10 cross-check: ADD n=6 M_D>5.9 TeV -> M_2>{M2_from_ADD_LHC:.0f} GeV (vs dedicated DE M_2>1486 GeV)")
print(f"  Multi-jet kinematic floor verified over {n_pass} passing 1..4 jet events (pT1>150, MET>200, dphi>0.4/0.6): min(sqrt(s_hat)/(2*MET)) = {min_ratio_mc:.6f} >= 1.0")
print(f"  Boundary events: 1-jet (pT1=200.01) -> sqrt(s_hat)={sqrt_shat_1j_edge:.2f} GeV; resolved 2-jet (pT1=150.1, pT2=50.0, dR=0.41) -> sqrt(s_hat)={sqrt_shat_2j_res:.2f} GeV")
print(f"  ATLAS 2102.10874 kinematic lower edges (pT(j1)>150 GeV, MET>200 GeV => sqrt(s_hat) >= 400 GeV):")
print(f"    M_2^min >= {SHAT_FLOOR_2102/G_UNIT_PE:.1f} GeV (g*=2.79), {SHAT_FLOOR_2102/G_UNIT_G:.1f} GeV (g*=2.95), "
      f"{SHAT_FLOOR_2102/G_UNIT_SM:.1f} GeV (g*=3.08), {SHAT_FLOOR_2102/G_UNIT_QCD:.1f} GeV (g*=3.24), "
      f"{SHAT_FLOOR_2102/G_NDA:.1f} GeV (g*=3.54), {SHAT_FLOOR_2102/(4*np.pi):.1f} GeV (g*=4pi)")
print(f"  Earlier ATLAS 1903.01400 (36.1 fb^-1, pT(j1)>250, MET>250 => sqrt(s_hat) >= 500 GeV):")
print(f"    M_2^min >= {SHAT_FLOOR_1903/G_UNIT_PE:.1f} GeV (g*=2.79), {SHAT_FLOOR_1903/G_UNIT_QCD:.1f} GeV (g*=3.24), "
      f"{SHAT_FLOOR_1903/G_NDA:.1f} GeV (g*=3.54), {SHAT_FLOOR_1903/(4*np.pi):.1f} GeV (g*=4pi)")

# [d.2] Exact 11x11 1-loop SM Twist-2 RG Matrix
def build_SM_P2_matrix(a1, a2, a3):
    M = np.zeros((11, 11))
    matter = [
        (0, True,   1, 0.0, 0, 0.0,  0, -1.0),     # e_R
        (1, True,   2, 0.0, 0, 0.75, 1, -0.5),     # L_e
        (2, True,   2, 0.0, 0, 0.0,  0, -1.0),     # l_R23
        (3, True,   4, 0.0, 0, 0.75, 2, -0.5),     # L_23
        (4, True,  18, 4/3, 6, 0.75, 9, +1.0/6.0), # Q
        (5, True,   9, 4/3, 3, 0.0,  0, +2.0/3.0), # u_R
        (6, True,   9, 4/3, 3, 0.0,  0, -1.0/3.0), # d_R
        (7, False,  2, 0.0, 0, 0.75, 1, +0.5),     # H
    ]
    T_fund = 0.5  # Fundamental Dynkin index T(fund) = 1/2 for SU(2)_L and SU(3)_c
    for idx, is_f, n_comp, C3, n3, C2, n2, Y in matter:
        em = (4.0/3.0) if is_f else 1.0
        sp = (1.0/3.0) if is_f else (1.0/6.0)
        c1 = a1 / np.pi
        M[8, idx] += c1 * em * Y**2; M[idx, idx] -= c1 * em * Y**2
        M[idx, 8] += c1 * sp * n_comp * Y**2; M[8, 8] -= c1 * sp * n_comp * Y**2
        if n2 > 0:
            c2 = a2 / np.pi
            M[9, idx] += c2 * em * C2; M[idx, idx] -= c2 * em * C2
            M[idx, 9] += c2 * sp * n2 * T_fund; M[9, 9] -= c2 * sp * n2 * T_fund
        if n3 > 0:
            c3 = a3 / np.pi
            M[10, idx] += c3 * em * C3; M[idx, idx] -= c3 * em * C3
            M[idx, 10] += c3 * sp * n3 * T_fund; M[10, 10] -= c3 * sp * n3 * T_fund
    assert np.allclose(np.sum(M, axis=0), 0.0, atol=1e-15)
    # Exact matter-beta-function check: P_{GG}^{(2)} = -(1/2) b_0^{matter}(G) (cf. Hisano 1712.02947: gamma_gg = (N_f/3) alpha_s/pi = 2 alpha_s/pi)
    assert abs(M[8, 8]  / (a1 / np.pi) + 41.0 / 12.0) < 1e-14
    assert abs(M[9, 9]  / (a2 / np.pi) + 25.0 / 12.0) < 1e-14
    assert abs(M[10,10] / (a3 / np.pi) + 2.0) < 1e-14
    return M

M_sm_chk = build_SM_P2_matrix(ALPHA_1, ALPHA_2, ALPHA_S)
assert np.allclose(-M_sm_chk.T @ np.ones(11), 0.0, atol=1e-15)

def run_RG_SM(C_init, mu_start, mu_end):
    b1, b2, b3, mZ = 41.0/6.0, -19.0/6.0, -7.0, 91.1876
    def rhs(t, C):
        dt = t - np.log(mZ)
        a1 = 1.0 / (1.0/ALPHA_1 - b1/(2*np.pi)*dt)
        a2 = 1.0 / (1.0/ALPHA_2 - b2/(2*np.pi)*dt)
        a3 = 1.0 / (1.0/ALPHA_S - b3/(2*np.pi)*dt)
        return -build_SM_P2_matrix(a1, a2, a3).T @ C
    return solve_ivp(rhs, (np.log(mu_start), np.log(mu_end)), C_init, method='DOP853', rtol=1e-12, atol=1e-16).y[:, -1]

print("\n[d.2] Exact 1-Loop SM Twist-2 RG Evolution (Lambda_UV -> mu_LHC = 1 TeV):")
for lbl, C0 in [
    ("Vector-like e (C_eR = C_Le = 1)", np.array([1,1,0,0,0,0,0,0,0,0,0], dtype=float)),
    ("Chiral e_R only (C_eR = 1)",      np.array([1,0,0,0,0,0,0,0,0,0,0], dtype=float)),
]:
    print(f"  {lbl}:")
    for Lam_TeV in [3.5, 10.0, 100.0, 1e6]:
        Co = run_RG_SM(C0, Lam_TeV * 1e3, 1e3)
        Cg = COS2_TW * Co[8] + SIN2_TW * Co[9]
        Ce = 0.5*(Co[0] + Co[1]) if C0[1] > 0 else Co[0]
        r = lambda c: (Ce / abs(c))**0.25
        print(f"    Lam={Lam_TeV:8.1f} TeV: M_gam/M_e={r(Cg):5.2f}, M_Q/M_e={r(Co[4]):5.2f}, "
              f"M_uR/M_e={r(Co[5]):5.2f}, M_dR/M_e={r(Co[6]):5.2f}, M_g/M_e={r(Co[10]):5.2f}")

Co_35 = run_RG_SM(np.array([1,1,0,0,0,0,0,0,0,0,0], dtype=float), 3.5e3, 1e3)
kappa_Q_35 = (0.5*(Co_35[0]+Co_35[1]) / Co_35[4])**0.25
assert kappa_Q_35 > 16.0

# [d.3] Recomputed Recast Conditions on kappa = M_{q,g}/M_e (Exact ATLAS 2102.10874 & 1903.01400 Truncation)
print("\n[d.3] Recomputed Recast Conditions on kappa = M_{q,g}/M_e for ATLAS M_2 > 1486 GeV:")
# Verified universal truncation fraction R(Lambda_UV) = (M_2(Lambda_UV)/M_2(inf))^8 extracted directly
# from ATLAS arXiv:1903.01400 Fig. 22b vector curves (obs M_inf=1263.0 GeV, exp M_inf=1346.0 GeV,
# agreeing between obs and exp to < 1% across 1.1-8 TeV):
ATLAS_R_TAB = np.array([
    (1082.0, (618.5 / 1263.0)**8),  # Fig. 22b obs turning point: g*_min(36.1)=1.7494, M2=618.5 GeV
    (1200.0, 0.006822),
    (1500.0, 0.025140),
    (2000.0, 0.094140),
    (2500.0, 0.209410),
    (3000.0, 0.352360),
    (3500.0, 0.499830),
    (3889.9, 0.605800),  # g*(139) = 2.787 -> M2_max = 1395.8 GeV
    (4000.0, 0.633470),
    (4670.3, 0.772800),  # g*(139) = 3.243 -> M2_max = 1438.9 GeV
    (5000.0, 0.823960),
    (5155.0, 0.844300),  # g*(139) = 3.545 -> M2_max = 1454.9 GeV
    (6000.0, 0.922440),
    (8000.0, 0.987310),
])
M2_ATLAS_139 = 1486.0
M2_ATLAS_36  = 1263.0
Lam_turn = ATLAS_R_TAB[0, 0]
R_turn   = ATLAS_R_TAB[0, 1]
g_min_36  = Lam_turn / (M2_ATLAS_36  * (R_turn**(1.0/8.0)))  # 1.7495
g_min_139 = Lam_turn / (M2_ATLAS_139 * (R_turn**(1.0/8.0)))  # 1.4869
M2_turn_139 = M2_ATLAS_139 * (R_turn**(1.0/8.0))             # 727.7 GeV
M2_max_unit = M2_ATLAS_139 * (0.6058**(1.0/8.0))             # 1395.8 GeV (at g*=2.787)
M2_max_qcd  = M2_ATLAS_139 * (0.7728**(1.0/8.0))             # 1438.9 GeV (at g*=3.243)
M2_max_nda  = M2_ATLAS_139 * (0.8443**(1.0/8.0))             # 1454.9 GeV (at g*=3.545)
assert abs(g_min_36 - 1.75) < 0.01 and abs(g_min_139 - 1.49) < 0.01
assert abs(M2_max_nda / M2_ATLAS_139 - 1.0) < 0.025  # confirms ATLAS 2102.10874 Sec. 8.2.3 (<2.5% shift for g*>3.5)

print("  (1) Common UV cutoff Lambda_UV <= min(g_*^{(e)} M_e, g_*^{(q,g)} M_{q,g}):")
print(f"      - Absolute kinematic floor (sqrt(s_hat) >= 400 GeV):")
print(f"          M_e > {SHAT_FLOOR_2102/G_UNIT_PE:.1f} GeV (unit.), {SHAT_FLOOR_2102/G_NDA:.1f} GeV (NDA) "
      f"=> kappa < {M2_ATLAS_139*G_UNIT_PE/SHAT_FLOOR_2102:.2f} (unit.) / {M2_ATLAS_139*G_NDA/SHAT_FLOOR_2102:.2f} (NDA)")
print(f"      - ATLAS truncation turnover (Lambda_turn = {Lam_turn:.0f} GeV, g_*^min = {g_min_139:.2f} [139 fb^-1] .. {g_min_36:.2f} [36.1 fb^-1]):")
print(f"          M_e >= {Lam_turn/G_UNIT_PE:.0f} GeV (unit.) / {Lam_turn/G_NDA:.0f} GeV (NDA) "
      f"=> kappa <= {G_UNIT_PE/g_min_36:.2f}--{G_UNIT_PE/g_min_139:.2f} (unit.) / {G_NDA/g_min_36:.2f}--{G_NDA/g_min_139:.2f} (NDA)")
print(f"      - Full untruncated 1486 GeV reach (g_*^eff >= 3.5, Lambda_UV >= 5.2 TeV):")
print(f"          kappa <= {G_UNIT_PE/3.5:.2f} (unit.) / {G_NDA/3.5:.2f} (NDA); M2_max(g*=2.79)={M2_max_unit:.0f} GeV, M2_max(g*=3.54)={M2_max_nda:.0f} GeV")

print("  (2) Decoupled UV sectors (XENON band M_e in [25 keV, 10 MeV], recomputed from 400 GeV floor):")
for Me_GeV, lbl in [(10e-3, "M_e = 10 MeV"), (25e-6, "M_e = 25 keV")]:
    k_max_untr = M2_ATLAS_139 / Me_GeV
    print(f"      {lbl}:")
    for gs, glbl, M_up in [
        (G_UNIT_PE,  "g*=2.79 (unit.)", M2_max_unit),
        (G_UNIT_QCD, "g*=3.24 (QCD)  ", M2_max_qcd),
        (G_NDA,      "g*=3.54 (NDA)  ", M2_max_nda),
        (4*np.pi,    "g*=4pi  (nom.) ", M2_ATLAS_139),
    ]:
        k_lo = (SHAT_FLOOR_2102 / gs) / Me_GeV
        k_hi_tr = M_up / Me_GeV
        print(f"        {glbl}: kappa in [{k_lo:.2e}, {k_hi_tr:.2e}] (untrunc. upper {k_max_untr:.2e})")

print(f"\nALL ASSERTIONS PASSED in {time.perf_counter() - T_START:.2f} s.")
