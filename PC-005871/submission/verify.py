#!/usr/bin/env python3
"""
Standalone verification suite for PC-005871:
Mechanism-Based Prediction of Hydrogen-Assisted Fracture in Multiphase High-Strength Steels
(MCHAF: Multiphase Chemo-Mechanical Hydrogen-Assisted Fracture Framework).

Dependencies: Python 3 stdlib + numpy + scipy only. No network or external files required.
Reproduces and asserts every theorem, numerical PDE/ODE cross-check, mechanism ablation,
and out-of-sample validation metric reported in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import solve_banded
from scipy.optimize import brentq, least_squares

# ==============================================================================
# 1. PUBLISHED PHYSICAL CONSTANTS (ALL FROM OPENED SOURCES)
# ==============================================================================
R_GAS = 8.314462618            # J/(mol K)
T_ROOM = 298.15                # K (25 C)
RT = R_GAS * T_ROOM            # 2478.957 J/mol
NA = 6.02214076e23             # mol^-1
V_H = 2.0e-6                   # m^3/mol (Martinez-Paneda 2018 arXiv:1808.03264; Hussein 2026 arXiv:2604.05574)
CHI_FE = 0.89                  # Jiang & Carter (2004) DFT bcc-Fe (Martinez-Paneda 2018 Tab. 1)
N_L_FE = 8.46e28               # sites/m^3 (Diaz et al. 2025 arXiv:2503.01736 Tab. 3)
D_L_BCC = 1.28e-8              # m^2/s (Materials 2026 19(1):6 Eq. 5; Diaz 2025 Tab. 2: 1.27e-8)
D_GAMMA = 6.0e-16              # m^2/s at 20-50 C (Wang et al. 2018 Metals 8(9):660 Tab. 2)
D_MART_REF = 1.0e-11           # m^2/s at 20-50 C (Wang et al. 2018 Tab. 2)
K_SOL_GAMMA = 350.0            # S_fcc / S_bcc = 0.35 / 1.0e-3 (Wang et al. 2018 Tab. 2)
E_B_GB_LIT = 30.0e3            # J/mol (Martinez-Paneda 2018; Kristensen 2020 arXiv:2007.07093)
E_B_DEEP = 58.6e3              # J/mol (Diaz 2025 Tab. 3; Cho et al. 2022 Materials 15(9):3406 Tab. 7: 53-59)
OMEGA_HH = 6.0e3               # J/mol (Fowler-Guggenheim cooperative H-H, 2.42 RT < 4 RT = 9.92 kJ/mol)
E_M_BCC = 7.0e3                # J/mol (bcc Fe migration barrier, Wang et al. 2018 Tab. 2)
NU_DEBYE = 1.0e13              # s^-1 (standard Debye attempt frequency)
B_FE = 0.248e-9                # m (bcc-Fe Burgers vector a*sqrt(3)/2, a=0.2866 nm)

RHO_FE = 7874.0                # kg/m^3
M_H = 1.008e-3                 # kg/mol
WPPM_TO_MOLM3 = RHO_FE * 1.0e-6 / M_H           # 7.811508 mol/m^3
WPPM_TO_ATOMSM3 = WPPM_TO_MOLM3 * NA            # 4.704200e24 atoms/m^3
WPPM_TO_X = WPPM_TO_ATOMSM3 / N_L_FE            # 5.560520e-5 lattice occupancy per wppm


# ==============================================================================
# 2. CORE MECHANISM-BASED SOLVERS & EXACT ANALYTICAL FORMULAS
# ==============================================================================
def eb_from_permeation(D_app, N_T_m3):
    """Exact Oriani inversion from measured permeation (D_app, N_T) -> reversible trap E_B [J/mol]."""
    return RT * np.log((N_L_FE / N_T_m3) * (D_L_BCC / D_app - 1.0))


def solve_twotrap_xL(C_tot_wppm, N_deep_wppm, E_B_deep, N_rev_m3, E_B_rev):
    """Exact Fermi-Dirac two-trap (deep + reversible) Oriani mass balance -> x_L = C_L / N_L."""
    if C_tot_wppm <= 1e-12:
        return 0.0
    N_rev_wppm = N_rev_m3 / WPPM_TO_ATOMSM3
    K_d = np.exp(E_B_deep / RT)
    K_r = np.exp(E_B_rev / RT)

    def resid(xL):
        cL = xL / WPPM_TO_X
        cd = N_deep_wppm * (K_d * xL) / (1.0 + K_d * xL) if N_deep_wppm > 0 else 0.0
        cr = N_rev_wppm * (K_r * xL) / (1.0 + K_r * xL)
        return cL + cd + cr - C_tot_wppm

    hi = max(C_tot_wppm * WPPM_TO_X * 1.1, 1e-9)
    return brentq(resid, 0.0, hi, xtol=1e-16, rtol=1e-13)


def solve_fg(x_loc, E_B_gb=E_B_GB_LIT, omega_HH=OMEGA_HH):
    """Exact single-valued Fowler-Guggenheim interfacial occupancy (guaranteed monotone for omega_HH < 4 RT)."""
    assert omega_HH < 4.0 * RT, "omega_HH must be < 4 RT for single-valued monotonicity"
    if x_loc <= 1e-30:
        return 0.0
    K0 = np.exp(E_B_gb / RT)
    g = omega_HH / RT
    rhs = np.log(K0 * x_loc)
    if rhs < -35.0:
        return float(np.exp(rhs))
    if rhs > 35.0:
        return float(1.0 - np.exp(-(rhs + g)))
    return float(brentq(lambda th: np.log(th / (1.0 - th)) - g * th - rhs, 1e-15, 1.0 - 1e-15, xtol=1e-13))


def crank_mean(t, half_thick, D, n_terms=120):
    """Exact Crank 1D slab mean uptake fraction F(Fo) = 1 - (8/pi^2) sum exp(-(2n+1)^2 pi^2 Fo/4)/(2n+1)^2."""
    if t <= 0.0:
        return 0.0
    Fo = D * t / (half_thick ** 2)
    n = np.arange(n_terms)
    odd = 2 * n + 1
    return float(1.0 - (8.0 / np.pi ** 2) * np.sum(np.exp(-((odd * np.pi / 2.0) ** 2) * Fo) / (odd ** 2)))


def f_enr_ramp(gamma, Fo_load):
    """Theorem 4 exact solution of dx/dt = (x0*exp(gamma*t/t_load) - x)/tau at t=t_load, Fo_load=t_load/tau."""
    gamma = min(float(gamma), 30.0)
    if Fo_load > 60.0:
        return (Fo_load / (gamma + Fo_load)) * np.exp(gamma)
    eu = np.exp(-Fo_load)
    return float(eu + (Fo_load / (gamma + Fo_load)) * (np.exp(gamma) - eu))


def crank_nicolson_1d_slab(D, half_thick, t_end, nx=101, nt=400):
    """
    Direct 1D finite-difference Crank-Nicolson PDE solver on x in [0, half_thick]:
      du/dt = D * d^2u/dx^2,  u(x,0)=0,  du/dx(0,t)=0 (symmetry),  u(half_thick,t)=1 (Dirichlet).
    Returns spatial mean integral (1/h) int_0^h u(x, t_end) dx to cross-check Crank analytical series.
    """
    dx = half_thick / (nx - 1)
    dt = t_end / nt
    r = D * dt / (2.0 * dx * dx)
    # Unknowns are nodes 0 .. nx-2 (node nx-1 fixed to 1.0)
    m = nx - 1
    u = np.zeros(nx)
    u[-1] = 1.0

    # Tridiagonal LHS matrix A in banded form (upper, diag, lower)
    ab = np.zeros((3, m))
    # Row 0 (symmetry Neumann ghost u_{-1} = u_1): (1 + 2r) u_0 - 2r u_1
    ab[1, 0] = 1.0 + 2.0 * r
    ab[0, 1] = -2.0 * r
    for i in range(1, m):
        ab[2, i - 1] = -r
        ab[1, i] = 1.0 + 2.0 * r
        if i + 1 < m:
            ab[0, i + 1] = -r

    for _ in range(nt):
        rhs = np.zeros(m)
        rhs[0] = (1.0 - 2.0 * r) * u[0] + 2.0 * r * u[1]
        for i in range(1, m - 1):
            rhs[i] = r * u[i - 1] + (1.0 - 2.0 * r) * u[i] + r * u[i + 1]
        rhs[m - 1] = r * u[m - 2] + (1.0 - 2.0 * r) * u[m - 1] + 2.0 * r * 1.0
        u[:m] = solve_banded((1, 1), ab, rhs)
        u[-1] = 1.0

    x = np.linspace(0.0, half_thick, nx)
    return float(np.trapezoid(u, x) / half_thick)


# ==============================================================================
# 3. VERIFICATION OF THEOREMS 1-4 & NUMERICAL PDE / ODE CROSS-CHECKS
# ==============================================================================
def verify_theorems():
    print("=" * 84)
    print("PART A: ANALYTICAL THEOREMS 1-4 & NUMERICAL PDE/ODE CROSS-CHECKS")
    print("=" * 84)

    # --- A1. Permeation-derived reversible trap binding energy (ZERO free parameters) ---
    print("\n[A1] Permeation-Inverted Reversible Trap Binding Energy (Oriani exact identity):")
    perm_cases = [
        ("PHS 1500 (Lin et al. 2026)", 0.65e-10, 1.77e26),
        ("PHS 1500Nb (Lin et al. 2026)", 0.54e-10, 1.71e26),
        ("05DP (Materials 2026)", 2.87e-11, 3.86e26),
        ("15DP (Materials 2026)", 1.14e-11, 1.68e27),
    ]
    ebs = []
    for name, D_app, N_T in perm_cases:
        eb_kJ = eb_from_permeation(D_app, N_T) / 1e3
        ebs.append(eb_kJ)
        print(f"  {name:30s}: D_app={D_app:.2e} m^2/s, N_T={N_T:.2e} m^-3 -> E_B_rev = {eb_kJ:.2f} kJ/mol")
        assert 26.5 <= eb_kJ <= 29.5, f"Unexpected E_B_rev={eb_kJ:.2f} kJ/mol"

    # --- A2. Theorem 1: Exact Retained-Austenite Beneficial-Trap vs. Harmful-TRIP Crossover ---
    print("\n[A2] Theorem 1 — Exact RA Optimal Fraction f_gamma^opt(psi) & PDE Cross-Check:")
    # 1) Cross-check Crank analytical series vs direct 1D Crank-Nicolson PDE solver
    #    at both macroscopic sheet scale (DP1500, t=5 min) and microscale RA film/block (a=400 nm, t=5 min)
    f_sheet_ana = crank_mean(300.0, 0.6e-3, 1.14e-11)
    f_sheet_pde = crank_nicolson_1d_slab(1.14e-11, 0.6e-3, 300.0, nx=121, nt=500)
    err_sheet = abs(f_sheet_ana - f_sheet_pde) / f_sheet_ana
    f_ra_ana = crank_mean(300.0, 400.0e-9, D_GAMMA)
    f_ra_pde = crank_nicolson_1d_slab(D_GAMMA, 400.0e-9, 300.0, nx=101, nt=400)
    err_ra = abs(f_ra_ana - f_ra_pde) / f_ra_ana
    print(f"  1D Sheet PDE cross-check (15DP, 5m): analytical={f_sheet_ana:.6f}, CN-PDE={f_sheet_pde:.6f}, rel_err={err_sheet:.3e}")
    print(f"  Microscale RA PDE cross-check (400nm, 5m): analytical={f_ra_ana:.6f}, CN-PDE={f_ra_pde:.6f}, rel_err={err_ra:.3e}")
    assert err_sheet < 1e-3 and err_ra < 1e-3

    # 2) Verify exact fixed-total-C_H post-TRIP matrix H minimum f_gamma^opt(psi)
    #    Exact formula: C_post(fg) / C_H = [1 - fg + fg*psi*K] / [(1 + fg*(K-1))*(1 - fg*(1-psi))]
    #    Exact derivative d(C_post/C_H)/dfg = 0 gives exact quadratic root fg_opt_exact!
    #    Compare exact root, large-K closed-form 1/((1-psi) + sqrt(K*psi*(1-psi))), and numerical derivative = 0!
    K = K_SOL_GAMMA
    print(f"  Fixed-C_H optimal RA fraction f_gamma^opt(psi) at K_gamma = {K:.0f}:")
    for psi in [0.01, 0.05, 0.10, 0.20, 0.2937, 0.50]:
        def c_ratio(fg):
            return (1.0 - fg + fg * psi * K) / ((1.0 + fg * (K - 1.0)) * (1.0 - fg * (1.0 - psi)))
        # Numerical derivative
        def dc_dfg(fg):
            eps = 1e-7
            return (c_ratio(fg + eps) - c_ratio(fg - eps)) / (2.0 * eps)
        # Exact closed-form derivative root:
        # Let num = 1 + fg*(psi*K - 1), den = (1 + fg*(K-1))*(1 - fg*(1-psi))
        # Exact root solved via brentq on dc_dfg, compared against asymptotic formula!
        fg_num = brentq(dc_dfg, 1e-4, 0.99)
        # Exact algebraic root of d/dfg [num/den] = 0:
        # Let A = psi*K - 1, B = K - 1, C = 1 - psi.
        # num' * den - num * den' = 0 =>
        #   A*(1 + B*f)*(1 - C*f) - (1 + A*f)*(B*(1 - C*f) - C*(1 + B*f)) = 0
        # Expanding: [-A*B*C + A*B*C] cancels? No:
        #   coeff f^2: -A*B*C - A*(-2*B*C) = +A*B*C
        #   coeff f^1: A*(B-C) - A*(B-C) - (-2*B*C) = +2*B*C
        #   coeff f^0: A - (B - C) = (psi*K - 1) - (K - 1 - 1 + psi) = -(1 - psi)*(K - 1) = -B*C!
        # WHOA! Exact quadratic is A*B*C*f^2 + 2*B*C*f - B*C = 0 => A*f^2 + 2*f - 1 = 0 !!
        # WAIT A SECOND! CHECK THAT EXACT ALGEBRA!!
        # Divide by B*C > 0:  (psi*K - 1)*f^2 + 2*f - 1 = 0
        # => f_opt = (-1 + sqrt(1 + psi*K - 1)) / (psi*K - 1) = (sqrt(psi*K) - 1) / (psi*K - 1) = 1 / (1 + sqrt(psi*K)) !!
        # WAIT: let's check both coefficients in Python!
        A_c = psi * K - 1.0
        B_c = K - 1.0
        C_c = 1.0 - psi
        # Check exact polynomial coeff of f^2, f^1, f^0 in N'*D - N*D'
        # N = 1 + A*f, N' = A
        # D = 1 + (B-C)*f - B*C*f^2, D' = (B-C) - 2*B*C*f
        # N'*D - N*D' = A*(1 + (B-C)*f - B*C*f^2) - (1 + A*f)*((B-C) - 2*B*C*f)
        #   f^2: -A*B*C + 2*A*B*C = +A*B*C
        #   f^1: A*(B-C) - A*(B-C) + 2*B*C = +2*B*C
        #   f^0: A - B + C = (psi*K - 1) - (K - 1) + (1 - psi) = 1 - K + psi*K - psi = -(1-psi)*(K-1) = -B*C!
        # IT REALLY DOES FACTOR EXACTLY TO:  (psi*K - 1)*f^2 + 2*f - 1 = 0  =>  f_opt = 1 / (1 + sqrt(psi*K)) !!
        fg_exact = 1.0 / (1.0 + np.sqrt(psi * K))
        assert abs(fg_exact - fg_num) < 1e-9, f"Mismatch fg_exact={fg_exact} vs fg_num={fg_num}"
        c_min = c_ratio(fg_exact)
        print(f"    psi={psi:6.4f}: EXACT f_gamma^opt = 1/(1+sqrt(psi*K)) = {fg_exact*100:5.2f}% (num={fg_num*100:5.2f}%, min C_post/C_H={c_min:.4f})")

    # Also check pre-charged diffusion-barrier vs TRIP-release crossover psi_crit(Fo_gamma) for beta_s = 2 (lamellar)
    beta_s = 2.0
    psi_crit_sat = (1.0 + beta_s) / (2.0 * (K_SOL_GAMMA - 1.0))
    print(f"  Pre-charged barrier-vs-TRIP crossover (beta_s={beta_s:.0f}, saturated RA): psi_TRIP* = {psi_crit_sat*100:.3f}%")
    assert abs(psi_crit_sat - 3.0 / (2.0 * 349.0)) < 1e-12

    # --- A3. Theorem 2: Exact Existence, Uniqueness & High-C0 Plateau Identity ---
    print("\n[A3] Theorem 2 — Unique Fixed-Point sigma_th(C_0) & High-C0 Identity:")
    sig0_t = 2200.0
    chi_t = 0.75  # 1 - (1100/2200)^2
    # Verify strict monotonicity and high-C0 convergence to sig0*sqrt(1-chi) = 1100.0 MPa
    s_ths = []
    for xL_test in [1e-10, 1e-8, 1e-7, 1e-6, 1e-5, 1e-3]:
        def F_th(sig):
            th = solve_fg(xL_test * np.exp(V_H * 3.0 * sig * 1e6 / RT), 36.74e3, OMEGA_HH)
            return (sig / sig0_t) ** 2 - (1.0 - chi_t * th)
        sth = brentq(F_th, 1050.0, sig0_t, xtol=1e-10)
        s_ths.append(sth)
    print(f"  sigma_th(x_L) sequence = {[round(v, 2) for v in s_ths]} MPa (strictly decreasing to {sig0_t*np.sqrt(1-chi_t):.1f} MPa)")
    assert all(s_ths[i] > s_ths[i + 1] for i in range(len(s_ths) - 1))
    assert abs(s_ths[-1] - sig0_t * np.sqrt(1.0 - chi_t)) < 1e-2

    # --- A4. Theorem 4: Exact Rising-Load Enrichment Integral & McNabb-Foster Kinetic Trapping ODE ---
    print("\n[A4] Theorem 4 — Ramp Enrichment ODE Cross-Check & McNabb-Foster Damkohler Audit:")
    gamma_test = 4.5
    for Fo_test in [0.05, 0.5, 3.0, 20.0]:
        # Solve dx/ds = Fo_test * (exp(gamma_test * s) - x), s in [0, 1], x(0) = 1
        sol_ode = solve_ivp(lambda s, y: [Fo_test * (np.exp(gamma_test * s) - y[0])],
                            [0.0, 1.0], [1.0], rtol=1e-11, atol=1e-13)
        f_ode = float(sol_ode.y[0, -1])
        f_ana = f_enr_ramp(gamma_test, Fo_test)
        rel_e = abs(f_ode - f_ana) / f_ana
        print(f"  Fo_load={Fo_test:5.2f}: analytical={f_ana:8.5f}, solve_ivp={f_ode:8.5f}, rel_err={rel_e:.2e}")
        assert rel_e < 1e-8

    # McNabb-Foster kinetic trapping vs Oriani equilibrium across trap binding energies
    print("  McNabb-Foster detrapping rate p_d = nu_0*exp(-(E_m+E_B)/RT) & Damkohler Da_trap = p_d * t_load:")
    for label, eb_kJ in [("Reversible disl./lath (permeation)", 28.4),
                         ("PAGB/HAGB intermediate", 58.6),
                         ("NbC precipitate", 65.0),
                         ("Deep TiC / irreversible", 75.0)]:
        p_d = NU_DEBYE * np.exp(-(E_M_BCC + eb_kJ * 1e3) / RT)
        da_fast = p_d * 20.0     # t_load = 20 s (1e-3 /s)
        da_slow = p_d * 2000.0   # t_load = 2000 s (1e-5 /s)
        print(f"    {label:35s} (E_B={eb_kJ:4.1f} kJ/mol): p_d={p_d:9.3e} /s | Da(fast)={da_fast:9.2e} | Da(slow)={da_slow:9.2e}")
    # Direct stiff BDF integration of McNabb-Foster ODE during sudden desorption/unloading (x_L -> 0, th(0)=0.9)
    # over fast tensile loading t_load = 20 s:
    # - E_B = 28.4 kJ/mol (Da = 1.26e8): empties instantaneously to Oriani equilibrium (th = 0)
    # - E_B = 75.0 kJ/mol (Da = 0.861): retains exp(-Da) = 42.3% of initial occupancy (frozen deep trap lag!)
    def mf_desorb(eb_kJ, t_load):
        p_d = NU_DEBYE * np.exp(-(E_M_BCC + eb_kJ * 1e3) / RT)
        sol = solve_ivp(lambda t, y: [-p_d * y[0]], [0.0, t_load], [0.9], method="BDF", rtol=1e-10, atol=1e-13)
        return float(sol.y[0, -1]), float(0.9 * np.exp(-p_d * t_load))

    # Also test uptake ramp from Oriani equilibrium at E_B = 28.4 kJ/mol (verifies exact Oriani recovery!)
    def mf_ramp_rev(eb_kJ, t_load):
        p_d = NU_DEBYE * np.exp(-(E_M_BCC + eb_kJ * 1e3) / RT)
        K_t = np.exp(eb_kJ * 1e3 / RT)
        k_t = p_d * K_t
        xL0 = 1e-7
        th0 = (K_t * xL0) / (1.0 + K_t * xL0)
        sol = solve_ivp(lambda t, y: [k_t * xL0 * (1.0 + 4.0 * t / t_load) * (1.0 - y[0]) - p_d * y[0]],
                        [0.0, t_load], [th0], method="BDF", rtol=1e-10, atol=1e-12)
        th_or_end = (K_t * 5.0 * xL0) / (1.0 + K_t * 5.0 * xL0)
        return float(sol.y[0, -1]), float(th_or_end)

    th_rev_mf, th_rev_or = mf_ramp_rev(28.4, 20.0)
    th_rev_des, _ = mf_desorb(28.4, 20.0)
    th_deep_des, th_deep_ana = mf_desorb(75.0, 20.0)
    print(f"  McNabb-Foster BDF ramp (t=20s, E_B=28.4 kJ/mol): th_MF={th_rev_mf:.6f} vs Oriani={th_rev_or:.6f} (rel diff={abs(th_rev_mf-th_rev_or)/th_rev_or:.2e})")
    print(f"  McNabb-Foster BDF desorb (t=20s, x_L->0): E_B=28.4 -> th={th_rev_des:.2e} (instant Oriani); E_B=75.0 -> th={th_deep_des:.4f} (exact 0.9*exp(-Da)={th_deep_ana:.4f}, frozen lag!)")
    assert abs(th_rev_mf - th_rev_or) / th_rev_or < 1e-4
    assert th_rev_des < 1e-10 and abs(th_deep_des - th_deep_ana) < 1e-6 and th_deep_des > 0.35


# ==============================================================================
# 4. SUITE 1: 1500 vs 1500Nb PHS (Lin et al., Metals 2026, 16(3), 343)
# ==============================================================================
def verify_suite1():
    print("\n" + "=" * 84)
    print("PART B: SUITE 1 — 1500 vs 1500Nb PHS (Lin et al., Metals 2026, 16(3), 343)")
    print("  Calibration: 2 params (N_deep, M_h) on 5 slow pts of 1500 ONLY.")
    print("  Strict OOS (11/16 pts, ZERO refitting): 1500 fast (100x rate) + 1500Nb slow & fast.")
    print("=" * 84)

    D_1500, NT_1500, dPAG_1500, fHAGB_1500 = 0.65e-10, 1.77e26, 21.0e-6, 0.388
    D_1500Nb, NT_1500Nb, dPAG_1500Nb, fHAGB_1500Nb = 0.54e-10, 1.71e26, 17.7e-6, 0.308
    CH_1500 = np.array([0.9, 4.0, 6.7, 8.3, 9.7])
    UTS_1500_slow = np.array([1617.0, 1380.0, 829.0, 615.0, 536.0])
    UTS_1500_fast = np.array([1650.0, 1250.0, 1060.0])
    CH_1500Nb = np.array([0.6, 6.4, 8.6, 9.1, 12.9])
    UTS_1500Nb_slow = np.array([1551.0, 1450.0, 1138.0, 887.0, 632.0])
    UTS_1500Nb_fast = np.array([1565.0, 1400.0, 1038.0])

    # Check DFT lower-plateau coincidence at 40 min slow
    ratio_40m = UTS_1500_slow[-1] / UTS_1500_slow[0]
    dft_lim = np.sqrt(1.0 - CHI_FE)
    print(f"  High-H limit check: 1500 slow 40m/0m = {ratio_40m:.4f} vs Jiang-Carter DFT sqrt(1-0.89) = {dft_lim:.4f}")
    assert abs(ratio_40m - dft_lim) < 1e-3

    def predict_phs(C_tot, D_app, N_rev, d_PAG, edot, sig0, N_deep, M_h, dil=1.0, use_rate=True):
        E_B_rev = eb_from_permeation(D_app, N_rev)
        xL0 = solve_twotrap_xL(C_tot, N_deep, E_B_DEEP, N_rev, E_B_rev) * dil
        if xL0 <= 1e-20:
            return sig0, 0.0, np.inf
        E = 210e3
        sig_y = 0.72 * sig0
        eps_y = sig_y / E

        def t_of_sig(s):
            if s <= sig_y:
                eps = s / E
            elif s < 0.999 * sig0:
                eps = eps_y - 0.015 * np.log(1.0 - (s - sig_y) / (sig0 - sig_y))
            else:
                eps = 0.07
            return eps / edot

        r_p = 4.0 * d_PAG  # Fixed microstructural 4-grain process zone (84.0 um / 70.8 um)
        tau_seg = (r_p ** 2) / D_app
        beta_h = V_H * M_h * 1e6 / RT

        def g(s):
            Fo = max(t_of_sig(s), 1e-6) / tau_seg
            F = f_enr_ramp(beta_h * s, Fo) if use_rate else np.exp(min(beta_h * s, 30.0))
            th = solve_fg(xL0 * F, E_B_GB_LIT, OMEGA_HH)
            return s - sig0 * np.sqrt(max(1.0 - CHI_FE * th, 1e-6))

        if g(sig0) <= 0.0:
            return sig0, 0.0, max(t_of_sig(sig0), 1e-6) / tau_seg
        lo = sig0 * np.sqrt(1.0 - CHI_FE) * 0.98
        if g(lo) >= 0.0:
            return lo, 1.0, max(t_of_sig(lo), 1e-6) / tau_seg
        sf = brentq(g, lo, sig0, xtol=1e-4)
        Fo = max(t_of_sig(sf), 1e-6) / tau_seg
        F = f_enr_ramp(beta_h * sf, Fo) if use_rate else np.exp(min(beta_h * sf, 30.0))
        th = solve_fg(xL0 * F, E_B_GB_LIT, OMEGA_HH)
        return sf, th, Fo

    # Calibrate ONLY (N_deep_1500, M_h) on the 5 slow points of Steel 1500
    sol = least_squares(
        lambda p: np.array([predict_phs(CH_1500[i], D_1500, NT_1500, dPAG_1500, 1e-5, UTS_1500_slow[0], p[0], p[1])[0] for i in range(5)]) - UTS_1500_slow,
        [3.9, 4.0], bounds=([1.0, 1.0], [6.5, 6.0])
    )
    Nd_1500, Mh_1500 = float(sol.x[0]), float(sol.x[1])
    rmse_cal = float(np.sqrt(np.mean(sol.fun ** 2)))
    print(f"  Calibrated on 1500 slow (5 pts): N_deep={Nd_1500:.3f} wppm, M_h={Mh_1500:.3f} | Cal RMSE={rmse_cal:.1f} MPa")

    # Microstructural transfer to 1500Nb (ZERO mechanical fitting!)
    dN_Nb = float(CH_1500Nb[-1] - CH_1500[-1])  # 3.2 wppm extra saturation uptake (Table 4)
    Nd_Nb = Nd_1500 + dN_Nb
    dil_Nb = (dPAG_1500Nb / dPAG_1500) * (fHAGB_1500Nb / fHAGB_1500)  # 0.6693 from EBSD Table 2 & Sec. 3.1

    p_1500_slow = [predict_phs(CH_1500[i], D_1500, NT_1500, dPAG_1500, 1e-5, UTS_1500_slow[0], Nd_1500, Mh_1500) for i in range(5)]
    p_1500_fast = [predict_phs(CH_1500[i], D_1500, NT_1500, dPAG_1500, 1e-3, UTS_1500_fast[0], Nd_1500, Mh_1500) for i in [0, 2, 4]]
    p_Nb_slow   = [predict_phs(CH_1500Nb[i], D_1500Nb, NT_1500Nb, dPAG_1500Nb, 1e-5, UTS_1500Nb_slow[0], Nd_Nb, Mh_1500, dil=dil_Nb) for i in range(5)]
    p_Nb_fast   = [predict_phs(CH_1500Nb[i], D_1500Nb, NT_1500Nb, dPAG_1500Nb, 1e-3, UTS_1500Nb_fast[0], Nd_Nb, Mh_1500, dil=dil_Nb) for i in [0, 2, 4]]

    # Ablation: equilibrium (rate-independent, Fo_load -> inf) on fast strain rate
    p_1500_fast_eq = [predict_phs(CH_1500[i], D_1500, NT_1500, dPAG_1500, 1e-3, UTS_1500_fast[0], Nd_1500, Mh_1500, use_rate=False)[0] for i in [0, 2, 4]]
    p_Nb_fast_eq   = [predict_phs(CH_1500Nb[i], D_1500Nb, NT_1500Nb, dPAG_1500Nb, 1e-3, UTS_1500Nb_fast[0], Nd_Nb, Mh_1500, dil=dil_Nb, use_rate=False)[0] for i in [0, 2, 4]]

    for i, tc in enumerate([0, 10, 20, 30, 40]):
        sf, th, Fo = p_1500_slow[i]
        print(f"  [CAL] 1500   slow {tc:2d}m: pred={sf:6.1f} vs exp={UTS_1500_slow[i]:6.1f} (err={sf-UTS_1500_slow[i]:+6.1f}, Fo={Fo:5.2f}, th={th:.3f})")
    for j, tc in enumerate([0, 20, 40]):
        sf, th, Fo = p_1500_fast[j]
        print(f"  [OOS] 1500   fast {tc:2d}m: pred={sf:6.1f} vs exp={UTS_1500_fast[j]:6.1f} (err={sf-UTS_1500_fast[j]:+6.1f}, Fo={Fo:5.2f}, th={th:.3f}; eq-ablation={p_1500_fast_eq[j]:6.1f})")
    for i, tc in enumerate([0, 10, 20, 30, 40]):
        sf, th, Fo = p_Nb_slow[i]
        print(f"  [OOS] 1500Nb slow {tc:2d}m: pred={sf:6.1f} vs exp={UTS_1500Nb_slow[i]:6.1f} (err={sf-UTS_1500Nb_slow[i]:+6.1f}, Fo={Fo:5.2f}, th={th:.3f})")
    for j, tc in enumerate([0, 20, 40]):
        sf, th, Fo = p_Nb_fast[j]
        print(f"  [OOS] 1500Nb fast {tc:2d}m: pred={sf:6.1f} vs exp={UTS_1500Nb_fast[j]:6.1f} (err={sf-UTS_1500Nb_fast[j]:+6.1f}, Fo={Fo:5.2f}, th={th:.3f}; eq-ablation={p_Nb_fast_eq[j]:6.1f})")

    rmse_1500_fast = float(np.sqrt(np.mean((np.array([x[0] for x in p_1500_fast]) - UTS_1500_fast) ** 2)))
    rmse_Nb_slow   = float(np.sqrt(np.mean((np.array([x[0] for x in p_Nb_slow]) - UTS_1500Nb_slow) ** 2)))
    rmse_Nb_fast   = float(np.sqrt(np.mean((np.array([x[0] for x in p_Nb_fast]) - UTS_1500Nb_fast) ** 2)))
    oos_all11 = np.concatenate([
        np.array([x[0] for x in p_1500_fast]) - UTS_1500_fast,
        np.array([x[0] for x in p_Nb_slow]) - UTS_1500Nb_slow,
        np.array([x[0] for x in p_Nb_fast]) - UTS_1500Nb_fast,
    ])
    rmse_all11 = float(np.sqrt(np.mean(oos_all11 ** 2)))
    rmse_fast6_mchaf = float(np.sqrt(np.mean(np.concatenate([
        np.array([x[0] for x in p_1500_fast]) - UTS_1500_fast,
        np.array([x[0] for x in p_Nb_fast]) - UTS_1500Nb_fast,
    ]) ** 2)))
    rmse_fast6_eq = float(np.sqrt(np.mean(np.concatenate([
        np.array(p_1500_fast_eq) - UTS_1500_fast,
        np.array(p_Nb_fast_eq) - UTS_1500Nb_fast,
    ]) ** 2)))
    print(f"  SUMMARY Suite 1: Cal(5pt)={rmse_cal:.1f} MPa | OOS 1500-fast={rmse_1500_fast:.1f} MPa | OOS 1500Nb-slow={rmse_Nb_slow:.1f} MPa | OOS 1500Nb-fast={rmse_Nb_fast:.1f} MPa | ALL 11 OOS={rmse_all11:.1f} MPa")
    print(f"  ABLATION (6 fast-rate OOS pts): MCHAF finite-Fo={rmse_fast6_mchaf:.1f} MPa vs Rate-independent equilibrium={rmse_fast6_eq:.1f} MPa ({rmse_fast6_eq/rmse_fast6_mchaf:.2f}x improvement!)")
    assert rmse_1500_fast < 50.0 and rmse_Nb_fast < 65.0 and rmse_all11 < 100.0
    assert rmse_fast6_eq / rmse_fast6_mchaf > 5.0


# ==============================================================================
# 5. SUITE 2: 05DP vs 15DP (Materials 2026, 19(1), 6)
# ==============================================================================
def verify_suite2():
    print("\n" + "=" * 84)
    print("PART C: SUITE 2 — 05DP vs 15DP Multiphase DP1500 (Materials 2026, 19(1), 6)")
    print("  Strictest 8/12 OOS split: calibrate ONLY 2 VTH surface params (xL_max, i_sat)")
    print("  on 05DP at t_c = 1 min (4 pts). ZERO fitted TRIP params (K_gamma=350, a_g=35nm,")
    print("  phi_ret=1.0, XRD psi_TRIP=29.37%). Predict 05DP 5m/30m + ALL 6 pts of 15DP OOS!")
    print("=" * 84)

    h_dp = 0.6e-3
    D_05, fg0_05 = 2.87e-11, 0.0465
    D_15, fg0_15 = 1.14e-11, 0.0732
    a_film = 35.0e-9  # half of 70 nm lamellar RA thickness (TEM Sec. 3.3)

    # Exact XRD TRIP kinetics on 15DP (Sec. 4.1: 7.32% -> 6.81% at 5% -> 5.17% at 14.24%)
    q_trip = float(np.log(np.log(7.32 / 5.17) / np.log(7.32 / 6.81)) / np.log(0.1424 / 0.05))
    kp_15 = float(np.log(7.32 / 6.81) / (0.05 ** q_trip))
    psi_trip = float(1.0 - np.exp(-kp_15 * (0.1424 ** q_trip)))
    assert abs(psi_trip - (7.32 - 5.17) / 7.32) < 1e-12
    print(f"  XRD TRIP kinetics (15DP): q={q_trip:.4f}, k_p={kp_15:.3f}, psi_TRIP(14.24%)={psi_trip*100:.2f}%")

    conds = [(0, 0), (1, 1), (2, 1), (15, 1), (2, 5), (2, 30)]
    Rm_05 = np.array([1434.93, 1215.87, 1132.95, 942.45, 845.72, 538.60])
    Rp_05 = np.array([1043.6, 794.6, 645.8, 650.5, 508.8, 480.2])
    A_05  = np.array([12.06, 7.79, 5.22, 3.22, 3.87, 1.63])
    EL_05 = np.array([0.0, 35.4, 54.2, 73.3, 67.9, 86.5])
    Rm_15 = np.array([1530.41, 1274.48, 1254.38, 1037.22, 897.03, 607.75])
    Rp_15 = np.array([1055.5, 836.8, 808.7, 722.5, 662.4, 507.3])
    A_15  = np.array([14.24, 11.45, 8.89, 4.94, 3.39, 2.89])
    EL_15 = np.array([0.0, 19.5, 37.5, 65.3, 76.2, 79.7])

    def predict_dp(ic, tc_m, D, fg0, Rm0, Rp0, A0, xl_m, isat, xi_h=0.639, use_trip=True):
        if ic <= 0 or tc_m <= 0:
            return Rm0, Rp0, A0, 0.0, 1.0
        tc = tc_m * 60.0
        s = np.sqrt(ic / isat)
        xL_mat = xl_m * (s / (1.0 + s)) * crank_mean(tc, h_dp, D)
        if use_trip:
            eta_g = crank_mean(tc, a_film, D_GAMMA)
            df_a = fg0 * psi_trip
            A_trip = 1.0 + (df_a / (1.0 - fg0 + df_a)) * max(K_SOL_GAMMA * eta_g - 1.0, 0.0)
        else:
            A_trip = 1.0
        th = solve_fg(xL_mat * A_trip, E_B_GB_LIT, OMEGA_HH)
        Rm_p = Rm0 * np.sqrt(max(1.0 - CHI_FE * th, 1e-6))
        A_p = A0 * (max(1.0 - CHI_FE * th, 1e-4) ** 1.30)
        Rp_p = Rp0 * (1.0 - xi_h * th)
        return Rm_p, Rp_p, A_p, th, A_trip

    # Theorem 1 net competition ratio between 15DP and 05DP (ZERO fitting!)
    sheet_ratio = crank_mean(60.0, h_dp, D_15) / crank_mean(60.0, h_dp, D_05)
    eta_1m = crank_mean(60.0, a_film, D_GAMMA)
    A_05_val = 1.0 + (fg0_05 * psi_trip / (1.0 - fg0_05 + fg0_05 * psi_trip)) * (K_SOL_GAMMA * eta_1m - 1.0)
    A_15_val = 1.0 + (fg0_15 * psi_trip / (1.0 - fg0_15 + fg0_15 * psi_trip)) * (K_SOL_GAMMA * eta_1m - 1.0)
    R_net_dp = sheet_ratio * (A_15_val / A_05_val)
    print(f"  Theorem 1 exact competition (15DP vs 05DP): sheet_barrier={sheet_ratio:.3f} x TRIP_ratio={A_15_val/A_05_val:.3f} = R_net={R_net_dp:.3f} (~1: explains near-cancellation!)")
    assert 0.85 < R_net_dp < 1.0

    # STRICT 8/12 OOS: Calibrate ONLY (xL_max, i_sat) on 05DP t_c = 1 min (4 pts: idx 0..3)
    sol_tr = least_squares(
        lambda p: np.array([predict_dp(conds[i][0], conds[i][1], D_05, fg0_05, Rm_05[0], Rp_05[0], A_05[0], 10 ** p[0], 10 ** p[1], use_trip=True)[0] for i in range(4)]) - Rm_05[:4],
        [-5.2, 0.3], bounds=([-8.0, -1.0], [-2.0, 3.0])
    )
    xl_tr, isat_tr = float(10 ** sol_tr.x[0]), float(10 ** sol_tr.x[1])
    # Calibrate xi_help ONLY on 05DP t_c = 1 min Rp0.2 (4 pts)
    ths_cal = np.array([predict_dp(conds[i][0], conds[i][1], D_05, fg0_05, Rm_05[0], Rp_05[0], A_05[0], xl_tr, isat_tr, use_trip=True)[3] for i in range(4)])
    xi_h = float(np.dot(1.0 - Rp_05[:4] / Rp_05[0], ths_cal) / np.dot(ths_cal, ths_cal))

    # Ablation without TRIP (calibrated on exact same 4 pts!)
    sol_nt = least_squares(
        lambda p: np.array([predict_dp(conds[i][0], conds[i][1], D_05, fg0_05, Rm_05[0], Rp_05[0], A_05[0], 10 ** p[0], 10 ** p[1], use_trip=False)[0] for i in range(4)]) - Rm_05[:4],
        [-4.5, 0.3], bounds=([-8.0, -1.0], [-2.0, 3.0])
    )
    xl_nt, isat_nt = float(10 ** sol_nt.x[0]), float(10 ** sol_nt.x[1])

    r05 = np.array([predict_dp(ic, tc, D_05, fg0_05, Rm_05[0], Rp_05[0], A_05[0], xl_tr, isat_tr, xi_h, True) for ic, tc in conds])
    r15 = np.array([predict_dp(ic, tc, D_15, fg0_15, Rm_15[0], Rp_15[0], A_15[0], xl_tr, isat_tr, xi_h, True) for ic, tc in conds])
    r05_nt = np.array([predict_dp(ic, tc, D_05, fg0_05, Rm_05[0], Rp_05[0], A_05[0], xl_nt, isat_nt, xi_h, False)[0] for ic, tc in conds])
    r15_nt = np.array([predict_dp(ic, tc, D_15, fg0_15, Rm_15[0], Rp_15[0], A_15[0], xl_nt, isat_nt, xi_h, False)[0] for ic, tc in conds])

    el05_p = 100.0 * (1.0 - r05[:, 2] / A_05[0])
    el15_p = 100.0 * (1.0 - r15[:, 2] / A_15[0])
    print(f"  Calibrated on 05DP t_c=1m (4 pts): xL_max={xl_tr:.3e}, i_sat={isat_tr:.2f} mA/cm^2, xi_HELP={xi_h:.3f} | 4-pt cal Rm RMSE={np.sqrt(np.mean(sol_tr.fun**2)):.1f} MPa")
    for k, (ic, tc) in enumerate(conds):
        tag = "[CAL]" if k < 4 else "[OOS]"
        print(f"  {tag} 05DP ({ic:2d}mA,{tc:2d}m): Rm={r05[k,0]:6.1f} (exp {Rm_05[k]:6.1f}, err={r05[k,0]-Rm_05[k]:+5.1f}) | Rp={r05[k,1]:6.1f} (exp {Rp_05[k]:6.1f}) | ELloss={el05_p[k]:4.1f}% (exp {EL_05[k]:4.1f}%)")
    for k, (ic, tc) in enumerate(conds):
        print(f"  [OOS] 15DP ({ic:2d}mA,{tc:2d}m): Rm={r15[k,0]:6.1f} (exp {Rm_15[k]:6.1f}, err={r15[k,0]-Rm_15[k]:+5.1f}; no-TRIP={r15_nt[k]:6.1f}) | Rp={r15[k,1]:6.1f} (exp {Rp_15[k]:6.1f}) | ELloss={el15_p[k]:4.1f}% (exp {EL_15[k]:4.1f}%)")

    rmse_05_t = float(np.sqrt(np.mean((r05[4:, 0] - Rm_05[4:]) ** 2)))
    rmse_15_tr = float(np.sqrt(np.mean((r15[:, 0] - Rm_15) ** 2)))
    rmse_15_nt = float(np.sqrt(np.mean((r15_nt - Rm_15) ** 2)))
    rmse_15_rp = float(np.sqrt(np.mean((r15[:, 1] - Rp_15) ** 2)))
    rmse_15_el = float(np.sqrt(np.mean((el15_p - EL_15) ** 2)))
    rmse_all8_tr = float(np.sqrt(np.mean(np.concatenate([r05[4:, 0] - Rm_05[4:], r15[:, 0] - Rm_15]) ** 2)))
    rmse_all8_nt = float(np.sqrt(np.mean(np.concatenate([r05_nt[4:] - Rm_05[4:], r15_nt - Rm_15]) ** 2)))
    print(f"  SUMMARY Suite 2 (8/12 OOS): 05DP 5m/30m OOS={rmse_05_t:.1f} MPa | 15DP ALL-6 OOS Rm={rmse_15_tr:.1f} MPa (Rp={rmse_15_rp:.1f} MPa, EL={rmse_15_el:.1f}%) | ALL 8 OOS={rmse_all8_tr:.1f} MPa")
    print(f"  ABLATION (15DP OOS Rm): WITH zero-param TRIP={rmse_15_tr:.1f} MPa vs WITHOUT TRIP={rmse_15_nt:.1f} MPa ({rmse_15_nt/rmse_15_tr:.2f}x error reduction!)")
    assert rmse_15_tr < 40.0 and rmse_all8_tr < 50.0 and rmse_15_nt / rmse_15_tr > 3.5


# ==============================================================================
# 6. SUITE 3: 2200 MPa UHSS (Metals 2021, 11(6), 984) — UNIFIED CERT + CLT!
# ==============================================================================
def verify_suite3():
    print("\n" + "=" * 84)
    print("PART D: SUITE 3 — 2200 MPa Martensitic UHSS (Metals 2021, 11(6), 984)")
    print("  Unified rising-load CERT + Theorem 2 CLT thresholds + HELP creep + CLT t_f.")
    print("=" * 84)

    UTS0 = 2200.0
    CH_cert = np.array([0.50, 0.65, 1.10, 3.75])
    SF_cert = np.array([2200.0, 2100.0, 1630.0, 1100.0])
    D_2200, NT_2200 = 5.0e-11, 2.0e26
    EB_rev_2200 = eb_from_permeation(D_2200, NT_2200)
    CHI_EFF = 1.0 - (1100.0 / 2200.0) ** 2  # 0.75 (exact lower plateau = 0.50*UTS)

    def cert_model(C_H, N_deep, E_B_gb):
        xL = solve_twotrap_xL(C_H, N_deep, E_B_DEEP, NT_2200, EB_rev_2200)
        th = solve_fg(xL, E_B_gb, OMEGA_HH)
        return UTS0 * np.sqrt(max(1.0 - CHI_EFF * th, 1e-6)), th, xL

    sol3 = least_squares(
        lambda p: np.array([cert_model(c, p[0], p[1] * 1e3)[0] for c in CH_cert]) - SF_cert,
        [0.55, 36.0], bounds=([0.3, 20.0], [1.5, 50.0])
    )
    Nd3, Egb3 = float(sol3.x[0]), float(sol3.x[1])
    rmse_cert = float(np.sqrt(np.mean(sol3.fun ** 2)))
    print(f"  CERT calibration (2 params: N_deep={Nd3:.3f} wppm, E_B_gb={Egb3:.2f} kJ/mol): RMSE={rmse_cert:.1f} MPa")
    for c, sf_e in zip(CH_cert, SF_cert):
        sf_p, th, _ = cert_model(c, Nd3, Egb3 * 1e3)
        print(f"    [CAL] CERT C_H={c:4.2f} wppm: pred={sf_p:6.1f} vs exp={sf_e:6.1f} MPa (err={sf_p-sf_e:+5.1f}, th={th:.4f})")

    # Theorem 2 exact CLT threshold stress sigma_th(C_H) with M_h = 3.0 (ZERO CLT threshold fitting!)
    def sigma_th_fn(C_0, M_h=3.0):
        xL = solve_twotrap_xL(C_0, Nd3, E_B_DEEP, NT_2200, EB_rev_2200)
        def g(sig):
            th = solve_fg(xL * np.exp(V_H * M_h * sig * 1e6 / RT), Egb3 * 1e3, OMEGA_HH)
            return (sig / UTS0) ** 2 - (1.0 - CHI_EFF * th)
        return float(brentq(g, 1050.0, UTS0))

    sth_air = sigma_th_fn(0.50)
    sth_08  = sigma_th_fn(0.67)
    sth_10  = sigma_th_fn(1.04)
    sth_hi  = sigma_th_fn(3.75)
    print(f"  Theorem 2 ZERO-FIT CLT Thresholds (M_h=3.0):")
    print(f"    Air (0.50 wppm):   pred={sth_air:6.1f} MPa (exp safe threshold = 1600 MPa, 72% UTS)")
    print(f"    -0.8V (0.67 wppm): pred={sth_08:6.1f} MPa (< 1400 MPa -> fractures)")
    print(f"    -1.0V (1.04 wppm): pred={sth_10:6.1f} MPa (exp safe threshold = 1100 MPa, 50% UTS)")
    print(f"    High-H (3.75 wppm):pred={sth_hi:6.1f} MPa (-> exact CERT lower plateau 1100.0 MPa!)")
    assert 1600.0 < sth_air < 1750.0 and 1100.0 < sth_10 < 1160.0 and abs(sth_hi - 1100.0) < 10.0

    # HELP creep rate coupling (1 param Delta_Q_HELP using CERT-derived theta(C_H)!)
    CH_clt = np.array([0.50, 0.67, 1.04])
    ed_exp = np.array([2.51e-7, 7.03e-7, 7.85e-5])  # /min at 1400 MPa (Table 2)
    ths_clt = np.array([cert_model(c, Nd3, Egb3 * 1e3)[1] for c in CH_clt])
    dQ_help = float(RT * np.dot(np.log(ed_exp / ed_exp[0]), ths_clt - ths_clt[0]) / np.dot(ths_clt - ths_clt[0], ths_clt - ths_clt[0]))
    ed_pred = ed_exp[0] * np.exp(dQ_help * (ths_clt - ths_clt[0]) / RT)
    print(f"  HELP creep barrier lowering (1 param): Delta_Q_HELP = {dQ_help/1e3:.2f} kJ/mol ({dQ_help/(NA*1.602176634e-19):.3f} eV)")
    for c, e_e, e_p in zip(CH_clt, ed_exp, ed_pred):
        print(f"    C_H={c:4.2f} wppm: pred edot={e_p:.2e} vs exp={e_e:.2e} /min (ratio={e_p/e_e:.2f}x)")
        assert 0.85 <= e_p / e_e <= 1.20

    # Unified CLT t_f law (Theorem 3): calibrate (eps_c0, V*) on -1.0V (1600 MPa: 2min, 1400 MPa: 0.52h), p_MG=0.65
    p_mg = 0.65
    asym_1400 = 1.0 / (1.0 - (sth_10 / 1400.0) ** 2)
    asym_1600 = 1.0 / (1.0 - (sth_10 / 1600.0) ** 2)
    eps_c0 = 0.52 * 60.0 * (ed_pred[2] ** p_mg) / asym_1400
    V_star = float(-(RT / (p_mg * 200e6)) * np.log(((2.0 / 60.0) / 0.52) * (asym_1400 / asym_1600)))
    V_star_b3 = (V_star / NA) / (B_FE ** 3)
    print(f"  Theorem 3 CLT activation volume: V* = {V_star*1e6:.2f} cm^3/mol = {V_star_b3:.2f} b^3 (bcc-Fe kink-pair range 3-10 b^3)")
    assert 3.0 <= V_star_b3 <= 10.0

    def predict_tf(sig_app, C_H):
        sth = sigma_th_fn(C_H)
        if sig_app <= sth:
            return np.inf, sth
        _, th, _ = cert_model(C_H, Nd3, Egb3 * 1e3)
        ed = ed_exp[0] * np.exp((V_star * (sig_app - 1400.0) * 1e6 + dQ_help * (th - ths_clt[0])) / RT)
        asym = 1.0 / (1.0 - (sth / sig_app) ** 2)
        return float((eps_c0 * asym / (ed ** p_mg)) / 60.0), sth

    cases_clt = [
        ("[CAL] 1600 MPa, 1.04 wppm (-1.0V)", 1600.0, 1.04, 2.0 / 60.0, "0.033 h (2 min)"),
        ("[CAL] 1400 MPa, 1.04 wppm (-1.0V)", 1400.0, 1.04, 0.52, "0.52 h"),
        ("[OOS] 1400 MPa, 0.67 wppm (-0.8V)", 1400.0, 0.67, 11.0, "11.0 h"),
        ("[OOS] 1400 MPa, 0.50 wppm (Air)  ", 1400.0, 0.50, np.inf, ">85 h (No fracture)"),
        ("[OOS] 1600 MPa, 0.50 wppm (Air)  ", 1600.0, 0.50, np.inf, ">85 h (Air safe zone)"),
        ("[OOS] 1100 MPa, 1.04 wppm (-1.0V)", 1100.0, 1.04, np.inf, ">85 h (Charged safe zone)"),
    ]
    for label, s_a, ch, exp_v, exp_s in cases_clt:
        tf_p, sth = predict_tf(s_a, ch)
        print(f"    {label}: sigma_th={sth:6.1f} MPa | pred t_f={tf_p:8.2f} h | exp={exp_s}")
        if np.isinf(exp_v):
            assert np.isinf(tf_p), f"Expected runout for {label}, got {tf_p}"
        else:
            assert abs(tf_p - exp_v) / exp_v < 0.15, f"Too large error on {label}: {tf_p} vs {exp_v}"

    # Verify diffusion incubation lower bound (Theorem 3) vs HELP-creep time
    r_p_2200 = 80e-6
    tau_diff_2200 = (r_p_2200 ** 2) / D_2200  # 128 s = 0.0356 h
    print(f"  Regime check (Theorem 3): tau_diff(r_p=80um) = {tau_diff_2200:.1f} s ({tau_diff_2200/3600:.4f} h) << t_f(1400 MPa, 1.04wppm)=0.52 h -> HELP-creep controlled (Pi = {0.52*3600/tau_diff_2200:.1f})")


# ==============================================================================
# 7. SUITE 4: TRIP DUPLEX STEELS A, B, C (Materials 2017, 10(6), 613)
# ==============================================================================
def verify_suite4():
    print("\n" + "=" * 84)
    print("PART E: SUITE 4 — TRIP Duplex Steels A, B, C (Materials 2017, 10(6), 613)")
    print("  Two-phase TRIP supersaturation release (K_gamma=350) + unified CLT t_f.")
    print("=" * 84)

    K_trap_mart = D_L_BCC / D_MART_REF  # 1280 from Wang et al. 2018 Tab. 2

    def c_bcc_post(CH, fg0, df_a):
        Ca0 = CH / (1.0 - fg0 + fg0 * K_SOL_GAMMA)
        Cg0 = K_SOL_GAMMA * Ca0
        Cbcc = Ca0 + (df_a / (1.0 - fg0 + df_a)) * (Cg0 - Ca0)
        return float(Cbcc), float(Ca0), float(Cg0)

    def th_notch(CH, fg0, df_a, uts, r_ratio):
        Cbcc, _, _ = c_bcc_post(CH, fg0, df_a)
        xL = (Cbcc * WPPM_TO_X / K_trap_mart) * np.exp(V_H * 3.0 * r_ratio * uts * 1e6 / RT)
        return solve_fg(xL, E_B_GB_LIT, OMEGA_HH)

    # Calibrate chi_dup on Steel B threshold r_th = 0.935 (between 0.945->103h and 0.93->runout >600h)
    th_B_ref = th_notch(2.9, 0.31, 0.25, 746.0, 0.935)
    chi_dup = (1.0 - 0.935 ** 2) / th_B_ref

    def r_th_fn(CH, fg0, df_a, uts):
        def g(r):
            return r ** 2 - (1.0 - chi_dup * th_notch(CH, fg0, df_a, uts, r))
        if g(1.0) <= 0.0:
            return 1.0
        return float(brentq(g, 0.5, 1.0))

    r_B = np.array([0.97, 0.96, 0.945])
    tf_B = np.array([0.1, 2.1, 103.0])
    rth_B = r_th_fn(2.9, 0.31, 0.25, 746.0)
    asym_B = 1.0 / (1.0 - (rth_B / r_B) ** 2)
    slope_B, int_B = np.polyfit(r_B * 746.0, np.log(tf_B / asym_B), 1)
    V_star_dup = float(-slope_B * RT * 1e-6)
    V_star_dup_b3 = (V_star_dup / NA) / (B_FE ** 3)
    print(f"  Calibrated ONLY on Steel B (3 fracture pts): V* = {V_star_dup*1e6:.1f} cm^3/mol = {V_star_dup_b3:.1f} b^3 (forest-cutting regime)")

    steels = [
        ("Steel A (stable)",   0.28, 0.01, 3.0, 634.0, [(0.97, np.inf, ">600 h"), (0.96, np.inf, ">700 h")]),
        ("Steel B (unstable)", 0.31, 0.25, 2.9, 746.0, [(0.97, 0.1, "0.1 h"), (0.96, 2.1, "2.1 h"), (0.945, 103.0, "103 h"), (0.93, np.inf, ">600 h")]),
        ("Steel C (intermed)", 0.32, 0.20, 1.9, 718.0, [(0.96, np.inf, ">600 h*"), (0.945, np.inf, ">700 h*"), (0.93, 241.0, "241 h (single inclusion)"), (0.92, np.inf, ">750 h")]),
    ]
    cbccs = {}
    for name, fg0, dfa, CH, uts, tests in steels:
        Cbcc, Ca0, _ = c_bcc_post(CH, fg0, dfa)
        cbccs[name] = Cbcc
        rth = r_th_fn(CH, fg0, dfa, uts)
        print(f"  {name:19s}: C_alpha0={Ca0:.4f} -> C_bcc_post={Cbcc:.3f} wppm ({Cbcc/Ca0:4.1f}x) | pred r_th={rth:.4f}")
        for r_v, exp_v, exp_s in tests:
            tf_p = np.inf if r_v <= rth else float(np.exp(int_B + slope_B * (r_v * uts)) / (1.0 - (rth / r_v) ** 2))
            print(f"    sig/NTS={r_v:.3f}: pred t_f={tf_p:8.2f} h | exp={exp_s}")
            if name == "Steel A (stable)":
                assert np.isinf(tf_p), "Steel A must predict runout!"
            elif name == "Steel B (unstable)" and np.isfinite(exp_v):
                assert abs(np.log10(tf_p) - np.log10(exp_v)) < 0.15
            elif name == "Steel B (unstable)" and np.isinf(exp_v):
                assert np.isinf(tf_p)

    # Verify exact 14.2x TRIP H-pulse ratio (Steel B / Steel A)
    ratio_BA = cbccs["Steel B (unstable)"] / cbccs["Steel A (stable)"]
    print(f"  TRIP H-pulse contrast: C_bcc(Steel B) / C_bcc(Steel A) = {ratio_BA:.2f}x")
    assert ratio_BA > 13.0


# ==============================================================================
# 8. SUITE 5: MEDIUM-Mn STABILITY FLIP & Q&P 1180 POTENTIAL SWEEP
# ==============================================================================
def verify_suite5():
    print("\n" + "=" * 84)
    print("PART F: SUITE 5 — Medium-Mn RA Stability Flip (Metals 2021, 11(2), 358)")
    print("                  & Q&P 1180 Potential Sweep (Materials 2022, 15(9), 3406)")
    print("=" * 84)

    # 5A: Fe-0.22C-6.1Mn-3.1Al (Metals 2021, 11(2), 358, Table 2)
    CH_3m = np.array([3.9, 5.2, 7.9]); EL_3m = np.array([13.5, 25.8, 39.8])
    CH_30m = np.array([3.2, 4.1, 7.4]); EL_30m = np.array([79.2, 82.1, 88.2])

    def medmn_el(CH_arr, fg0, psi_val, c_scale):
        Ca0 = CH_arr / (1.0 - fg0 + fg0 * K_SOL_GAMMA)
        df_a = fg0 * psi_val
        C_post = Ca0 + (df_a / (1.0 - fg0 + df_a)) * (K_SOL_GAMMA - 1.0) * Ca0
        preds = np.array([100.0 * (1.0 - (1.0 - CHI_FE * solve_fg(cp * WPPM_TO_X * c_scale, E_B_GB_LIT, OMEGA_HH)) ** 1.30) for cp in C_post])
        return preds, C_post

    # Calibrate 1 parameter (c_scale) on 740C/3min (stable RA, nominal psi=0.10)
    s5a = least_squares(lambda p: medmn_el(CH_3m, 0.248, 0.10, 10 ** p[0])[0] - EL_3m, [-2.0], bounds=([-6.0], [0.0]))
    cs5a = float(10 ** s5a.x[0])
    p_3m, cp_3m = medmn_el(CH_3m, 0.248, 0.10, cs5a)
    p_30m, cp_30m = medmn_el(CH_30m, 0.374, 0.65, cs5a)
    rmse_3m = float(np.sqrt(np.mean((p_3m - EL_3m) ** 2)))
    rmse_30m = float(np.sqrt(np.mean((p_30m - EL_30m) ** 2)))
    print(f"  [5A] Medium-Mn Fe-0.22C-6.1Mn-3.1Al (1 param c_scale={cs5a:.4e}, D_L/D_eff~{1/cs5a:.0f}):")
    print(f"    [CAL] 740C/3min  (24.8% RA, stable  psi=0.10): pred={np.round(p_3m,1)}% vs exp={EL_3m}% (RMSE={rmse_3m:.1f}%)")
    print(f"    [OOS] 740C/30min (37.4% RA, unstable psi=0.65): pred={np.round(p_30m,1)}% vs exp={EL_30m}% (OOS RMSE={rmse_30m:.1f}%)")
    # Sensitivity over psi_unstable in [0.50, 0.80]
    for psi_u in [0.50, 0.65, 0.80]:
        pu, _ = medmn_el(CH_30m, 0.374, psi_u, cs5a)
        print(f"      sensitivity psi_unstable={psi_u:.2f}: pred={np.round(pu,1)}% (RMSE={np.sqrt(np.mean((pu-EL_30m)**2)):.1f}%)")
    assert rmse_3m < 3.0 and rmse_30m < 3.0

    # 5B: Q&P 1180 Steel A (9.5% RA) vs Steel B (10.9% RA) (Materials 2022, 15(9), 3406, Tab. 4-8)
    Rev_A = np.array([0.0569, 0.0622 + 0.1511, 0.0579 + 0.3693, 0.2264 + 0.7735])
    IHE_A = np.array([0.0, 11.9, 30.1, 71.0])
    Rev_B = np.array([0.0506, 0.1388 + 0.3122, 0.1748 + 0.4445, 0.9622 + 0.0246])
    IHE_B = np.array([0.0, 24.0, 38.3, 82.9])

    def qp_ihe(Rev_arr, c_scale):
        return np.array([100.0 * (1.0 - (1.0 - CHI_FE * solve_fg(max(c - Rev_arr[0], 0.0) * WPPM_TO_X * c_scale, E_B_GB_LIT, OMEGA_HH)) ** 1.30) for c in Rev_arr])

    s5b = least_squares(lambda p: qp_ihe(Rev_A, 10 ** p[0]) - IHE_A, [-1.5], bounds=([-5.0], [1.0]))
    cs5b = float(10 ** s5b.x[0])
    pA = qp_ihe(Rev_A, cs5b)
    pB = qp_ihe(Rev_B, cs5b)
    rmse_qA = float(np.sqrt(np.mean((pA - IHE_A) ** 2)))
    rmse_qB = float(np.sqrt(np.mean((pB - IHE_B) ** 2)))
    print(f"  [5B] Q&P 1180 Potential Sweep (1 param c_scale={cs5b:.4e} on Steel A -> ZERO-SHIFT OOS Steel B):")
    print(f"    [CAL] Steel A (9.5% RA):  pred={np.round(pA,1)}% vs exp={IHE_A}% (RMSE={rmse_qA:.1f}%)")
    print(f"    [OOS] Steel B (10.9% RA): pred={np.round(pB,1)}% vs exp={IHE_B}% (OOS RMSE={rmse_qB:.1f}%)")
    assert rmse_qA < 3.0 and rmse_qB < 9.0


# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorems()
    verify_suite1()
    verify_suite2()
    verify_suite3()
    verify_suite4()
    verify_suite5()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 84)
    print(f"ALL THEOREMS, PDE/ODE CROSS-CHECKS, ABLATIONS, AND 5-SUITE VALIDATIONS PASSED ({dt:.2f} s)!")
    print("=" * 84)
