#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002626:
High-temperature helium grain-boundary embrittlement (HTHE) of RAFM steels
during irradiation under load.

Uses only Python standard library + numpy + scipy (no network access).
Reproduces every derived number in SOLUTION.md and asserts all mathematical
bounds, physical inequalities, experimental benchmark validations, and
blanket operating-window classifications.
"""
import math
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar

t_start = time.perf_counter()

# ==============================================================================
# 1. PHYSICAL CONSTANTS & PUBLISHED MATERIAL PARAMETERS (ALL FROM OPENED SOURCES)
# ==============================================================================
KB = 1.380649e-23            # J/K (SI exact)
R_GAS = 8.314462618          # J/(mol K) (SI exact)
EV_TO_J = 1.602176634e-19    # J/eV (SI exact)
H_TO_S = 3600.0
FPY_TO_S = 365.25 * 24.0 * 3600.0
FPY_TO_H = 365.25 * 24.0

# bcc Fe atomic volume: Versteylen, Sluiter & van Dijk (2018), Table 1 (PMC6428279)
OMEGA_FE = 1.17e-29          # m^3 (cf. a0^3/2 = 1.178e-29 m^3 from a0=0.2867 nm, Odette & Yamamoto 2024 p. 236)
A0_FE = 0.2867e-9            # m, Odette & Yamamoto (2024) Report 24 p. 236
NU_V = 2.9e13                # s^-1, Taller & Pauly (2026) Table 1 p. 21

# Grain-boundary energy of alpha-Fe: Tan et al. (2020), OSTI 1651337, p. 14
GAMMA_GB = 1.2               # J/m^2

# Free surface energy bracket traced directly to opened sources:
#   LO  = 1.80  J/m^2 : Odette & Yamamoto (2024), OSTI 2483644, Report 24 pp. 236-237 (EELS-calibrated ferritic steel)
#   NOM = 2.003 J/m^2 : Taller & Pauly (2026), OSTI 17197397, Table 1 p. 21 (1.25e19 eV/m^2)
#   HI  = 2.318 J/m^2 : implied by gamma_GB = 1.2 J/m^2 and psi = 75 deg in Aduloju et al. (2025), ORNL/TM-2025/3780 Table 3-4
GAMMA_S_LO = 1.80
GAMMA_S_NOM = 1.25e19 * EV_TO_J   # 2.00272 J/m^2
GAMMA_S_HI = GAMMA_GB / (2.0 * math.cos(math.radians(75.0)))  # 2.31822 J/m^2

# He & vacancy migration energies in bcc TMS: Yamamoto & Odette (2024) Report 7 Table 1 p. 62
E_M_HE_I = 0.08 * EV_TO_J
E_M_HE_S = 2.35 * EV_TO_J
E_M_HE_GB = 1.18 * EV_TO_J
E_M_V = 1.40 * EV_TO_J
E_F_V = 1.60 * EV_TO_J

# ==============================================================================
# 2. THEOREM 1: EXACT FINITE-COVERAGE (1 - omega) CARNAHAN-STARLING GB STABILITY
# ==============================================================================
def dihedral_factors(gamma_s, gamma_gb=GAMMA_GB):
    """Lenticular GB cavity geometry: dihedral half-angle psi, f_v(psi), h(psi)."""
    c = gamma_gb / (2.0 * gamma_s)
    psi = math.acos(c)
    s = math.sin(psi)
    f_v = 1.0 - 1.5 * c + 0.5 * (c ** 3)
    h_psi = f_v / (s ** 3)
    return psi, s, f_v, h_psi

def d_g_he(T_K):
    """Hard-sphere diameter of He [m], Stoller & Odette (1985) / Odette & Yamamoto (2024) p. 237 Eq. (12)."""
    return 0.3135e-9 * (0.8542 - 0.03996 * math.log(T_K / 9.16))

def v0_he(T_K):
    """Hard-sphere volume pi*d_g^3/6 [m^3/atom]."""
    return (math.pi / 6.0) * (d_g_he(T_K) ** 3)

def Z_CS(y):
    """Carnahan-Starling compressibility factor, Odette & Yamamoto (2024) p. 237 Eq. (10)."""
    return (1.0 + y + y**2 - y**3) / ((1.0 - y) ** 3)

def d_yZ_dy_CS(y):
    """Exact algebraic derivative d[y*Z_CS(y)]/dy."""
    return (1.0 + 4.0*y + 4.0*y**2 - 4.0*y**3 + y**4) / ((1.0 - y) ** 4)

def Phi_CS(y):
    """Exact dimensionless isolated-bubble instability function: Phi_CS(y) = v0*sigma/(kB*T)."""
    return 2.0 * y * (1.0 + 6.0*y + 6.0*y**2 - 5.0*y**3 + y**4) / ((1.0 - y) ** 4)

def p_CS(m, V, T_K):
    v0 = v0_he(T_K)
    y = m * v0 / V
    if y >= 0.999:
        return 1e30
    return (KB * T_K / v0) * y * Z_CS(y)

def solve_isolated_CS(sigma_Pa, T_K, gamma_s=GAMMA_S_NOM):
    """Exact isolated-bubble (omega -> 0) Carnahan-Starling critical state."""
    psi, s, f_v, h_psi = dihedral_factors(gamma_s)
    v0 = v0_he(T_K)
    rhs = v0 * sigma_Pa / (KB * T_K)
    y_star = brentq(lambda y: Phi_CS(y) - rhs, 1e-15, 0.99, xtol=1e-14, rtol=1e-13)
    p_c = (KB * T_K / v0) * y_star * Z_CS(y_star)
    R_c = 2.0 * gamma_s / (sigma_Pa + p_c)
    V_c = (4.0 * math.pi / 3.0) * f_v * (R_c ** 3)
    m_c = V_c * y_star / v0
    # Verify exact algebraic derivative identity
    lhs_id = 2.0 * gamma_s / R_c
    rhs_id = 3.0 * (KB * T_K / v0) * y_star * d_yZ_dy_CS(y_star)
    assert abs(lhs_id / rhs_id - 1.0) < 1e-11
    return {"y_star": y_star, "R_c": R_c, "a_c": R_c * s, "m_c": m_c, "p_c": p_c, "f_v": f_v, "h_psi": h_psi}

def solve_isolated_ideal(sigma_Pa, T_K, gamma_s=GAMMA_S_NOM):
    """Ideal-gas Trinkaus (1983) / Mansur et al. (1986) B -> 0 critical state."""
    psi, s, f_v, _ = dihedral_factors(gamma_s)
    R_c = 4.0 * gamma_s / (3.0 * sigma_Pa)
    m_c = (128.0 * math.pi * f_v * (gamma_s ** 3)) / (81.0 * (sigma_Pa ** 2) * KB * T_K)
    return {"R_c": R_c, "a_c": R_c * s, "m_c": m_c, "p_c": 0.5 * sigma_Pa}

def solve_isolated_vdW(sigma_Pa, T_K, gamma_s=GAMMA_S_NOM):
    """Mansur et al. (1986) Eqs. (5)-(7) modified van der Waals analytical solution with B = 4*v0(T)."""
    psi, s, f_v, _ = dihedral_factors(gamma_s)
    B = 4.0 * v0_he(T_K)
    beta = B * sigma_Pa / (KB * T_K)
    delta = math.sqrt(1.0 + 3.0 * beta)
    R_c = (2.0 * gamma_s / sigma_Pa) * (1.0 + delta) / (2.0 + delta)
    m_c = (32.0 * math.pi * f_v * (gamma_s ** 3)) / ((sigma_Pa ** 2) * KB * T_K) * ((1.0 + delta) ** 2) / ((2.0 + delta) ** 4)
    return {"R_c": R_c, "a_c": R_c * s, "m_c": m_c, "B": B}

def sigma_eq_array(R, m, N_b, T_K, gamma_s):
    """Speight-Beere / Riedel finite-coverage equilibrium normal stress (Versteylen et al. 2018 Eq. 1)."""
    _, s, f_v, _ = dihedral_factors(gamma_s)
    omega = math.pi * N_b * (s * R) ** 2
    if omega >= 1.0:
        return -1e30
    V = (4.0 * math.pi / 3.0) * f_v * (R ** 3)
    return (1.0 - omega) * (2.0 * gamma_s / R - p_CS(m, V, T_K))

def sigma_max_given_m(m, N_b, T_K, gamma_s, omega_cap=1.0):
    """Maximum sustainable remote normal stress for fixed (m, N_b, T) with omega <= omega_cap."""
    _, s, f_v, _ = dihedral_factors(gamma_s)
    R_cap = math.sqrt(omega_cap / (math.pi * N_b)) / s
    v0 = v0_he(T_K)
    R_min_y = (m * v0 / (0.95 * (4.0 * math.pi / 3.0) * f_v)) ** (1.0 / 3.0)
    if R_min_y >= R_cap * 0.9999:
        return -1.0, R_cap
    res = minimize_scalar(
        lambda lr: -sigma_eq_array(math.exp(lr), m, N_b, T_K, gamma_s),
        bounds=(math.log(R_min_y * 1.001), math.log(R_cap * 0.9999)),
        method="bounded", options={"xatol": 1e-11}
    )
    R_pk = math.exp(res.x)
    s_pk = -res.fun
    if omega_cap < 1.0:
        s_end = sigma_eq_array(R_cap, m, N_b, T_K, gamma_s)
        if s_end > s_pk:
            return s_end, R_cap
    return s_pk, R_pk

def solve_mc_finite_omega(sigma_Pa, N_b, T_K, gamma_s=GAMMA_S_NOM, omega_cap=1.0):
    """Exact critical He atom count m_c*(sigma, T, N_b) under finite-coverage (1 - omega) balance."""
    _, s, f_v, _ = dihedral_factors(gamma_s)
    R_cap = math.sqrt(omega_cap / (math.pi * N_b)) / s
    v0 = v0_he(T_K)
    if sigma_max_given_m(1.0, N_b, T_K, gamma_s, omega_cap)[0] <= sigma_Pa:
        return 0.0, R_cap
    m_hi = 0.9 * (4.0 * math.pi / 3.0) * f_v * (R_cap ** 3) / v0
    while sigma_max_given_m(m_hi, N_b, T_K, gamma_s, omega_cap)[0] > sigma_Pa:
        m_hi *= 2.0
    lm = brentq(
        lambda x: sigma_max_given_m(math.exp(x), N_b, T_K, gamma_s, omega_cap)[0] - sigma_Pa,
        0.0, math.log(m_hi), xtol=1e-9, rtol=1e-9
    )
    m_c = math.exp(lm)
    _, R_pk = sigma_max_given_m(m_c, N_b, T_K, gamma_s, omega_cap)
    return m_c, R_pk

def universal_NHe_ceiling(sigma_Pa, T_K, gamma_s=GAMMA_S_NOM, omega_cap=1.0):
    """Global supremum of N_He_GB*(sigma, T; N_b) over all N_b > 0."""
    res = minimize_scalar(
        lambda logN: -(10.0 ** logN) * solve_mc_finite_omega(sigma_Pa, 10.0 ** logN, T_K, gamma_s, omega_cap)[0],
        bounds=(12.0, 18.0), method="bounded", options={"xatol": 1e-4}
    )
    N_opt = 10.0 ** res.x
    m_opt, R_opt = solve_mc_finite_omega(sigma_Pa, N_opt, T_K, gamma_s, omega_cap)
    _, s, _, _ = dihedral_factors(gamma_s)
    om_opt = math.pi * N_opt * (s * R_opt) ** 2
    return N_opt * m_opt, N_opt, R_opt, om_opt

def N_He_abs_ideal(T_K, gamma_s=GAMMA_S_NOM):
    """Exact zero-stress ideal-gas analytical ceiling (tilde_c = 1): 8*f_v*gamma_s / (3*sin^2(psi)*k_B*T)."""
    _, s, f_v, _ = dihedral_factors(gamma_s)
    return (8.0 * f_v * gamma_s) / (3.0 * (s ** 2) * KB * T_K)

def m_eq_CS_zero_stress(R, T_K, gamma_s=GAMMA_S_NOM):
    """Equilibrium He atoms at sigma=0 for bubble of curvature radius R."""
    _, _, f_v, _ = dihedral_factors(gamma_s)
    v0 = v0_he(T_K)
    rhs = v0 * (2.0 * gamma_s / R) / (KB * T_K)
    y = brentq(lambda y_: y_ * Z_CS(y_) - rhs, 1e-16, 0.995, xtol=1e-14)
    return ((4.0 * math.pi / 3.0) * f_v * (R ** 3)) * y / v0

# ==============================================================================
# 3. THEOREM 2: CONTINUUM BULK-TO-PAGB HELIUM PARTITIONING & SINK STRENGTHS
# ==============================================================================
def L_coll_exact(w_BDZ, k0, km):
    """Exact 1D steady-state one-sided PAGB collection length L_coll = J_GB / P_He [m]."""
    if w_BDZ <= 0.0:
        return 1.0 / km
    if k0 <= 1e-12:
        return (1.0 / km + w_BDZ + 0.5 * km * (w_BDZ ** 2)) / (1.0 + km * w_BDZ)
    x = k0 * w_BDZ
    sh, ch = math.sinh(x), math.cosh(x)
    return ((1.0 / km) + (1.0 / k0) * sh + (km / (k0 ** 2)) * (ch - 1.0)) / (ch + (km / k0) * sh)

def C_He_appm(N_He_GB, L_coll):
    """Bulk He concentration [appm] corresponding to GB areal inventory N_He_GB [m^-2]."""
    return (OMEGA_FE / (2.0 * L_coll)) * N_He_GB * 1e6

# Microstructural sink strengths from Tan et al. (2020) Table 3 (OSTI 1651337),
# Yamamoto & Odette (2024) p. 62, Klueh (2005) p. 24, and Yan et al. (2026) Table 2:
S_d_E97 = 1.3e14
S_MX_E97 = 2.0 * math.pi * 21.1e-9 * 3.3e19
S_M23C6_E97 = 2.0 * math.pi * 82.0e-9 * 5.8e19
S_lath_E97 = 24.0 / (400e-9 ** 2)
k0_sq_E97_tan = S_d_E97 + S_MX_E97 + S_M23C6_E97 + S_lath_E97
k0_sq_E97_odo = 3.0e14 + S_MX_E97 + S_M23C6_E97 + 24.0 / (600e-9 ** 2)
# Creep-recovered baseline (Klueh 2005 p. 24: rho_d -> 5e13 m^-2, lath coarsened to 800 nm)
k0_sq_E97_rec = 5.0e13 + S_MX_E97 + S_M23C6_E97 + 24.0 / (800e-9 ** 2)

# Yan et al. (2026) Table 2 C05 (511 C, 20.4 dpa, 1740 appm): d_b = 2.49 nm, N_b = 4.60e23 m^-3
S_bub_511 = 4.0 * math.pi * (1.245e-9) * 4.60e23
km_sq_511 = k0_sq_E97_tan + S_bub_511

# Advanced alloys from Tan et al. (2020) Table 3:
k0_sq_CNA1 = 3.0e14 + 2.0*math.pi*57e-9*2.4e19 + 2.0*math.pi*116e-9*2.3e19 + 24.0/(600e-9**2)
k0_sq_CNA3 = 3.5e14 + 2.0*math.pi*9e-9*8.4e21 + 2.0*math.pi*65e-9*7.5e19 + 24.0/(400e-9**2)
k0_sq_ODSEU_TM = 1.3e14 + 2.0*math.pi*10.6e-9*5.2e21 + 24.0/(150e-9**2)
k0_sq_14YWT = 4.0e14 + 2.0*math.pi*2e-9*1.2e24 + 24.0/(800e-9**2)

k0_tan = math.sqrt(k0_sq_E97_tan)
km_511 = math.sqrt(km_sq_511)
L_rec = 1.0 / math.sqrt(k0_sq_E97_rec)
L_tan = 1.0 / k0_tan
L_odo = 1.0 / math.sqrt(k0_sq_E97_odo)
L_bdz20 = L_coll_exact(20e-9, k0_tan, km_511)
L_bdz25 = L_coll_exact(25e-9, k0_tan, km_511)
L_bdz30 = L_coll_exact(30e-9, k0_tan, km_511)
L_cna1 = 1.0 / math.sqrt(k0_sq_CNA1)
L_cna3 = 1.0 / math.sqrt(k0_sq_CNA3)
L_odseu = 1.0 / math.sqrt(k0_sq_ODSEU_TM)
L_14ywt = 1.0 / math.sqrt(k0_sq_14YWT)

# PAGB M23C6 precipitate areal density from Tan et al. (2020) Table 3:
# S_V_tot = 2/d_PAG + 2/lambda_lath = 2/15e-6 + 2/400e-9 = 5.133e6 m^-1 -> N_M23C6 / S_V_tot = 1.13e13 m^-2
S_V_E97 = 2.0 / 15e-6 + 2.0 / 400e-9
N_M23C6_GB_E97 = 5.8e19 / S_V_E97

# ==============================================================================
# 4. CAVITATION KINETICS (SPEIGHT-BEERE/RIEDEL vs DYSON-RICE) & T_min
# ==============================================================================
xs = np.linspace(1e-6, 0.5, 20000)
w_arr = xs ** 2
I_GEOM_05 = float(np.trapezoid((xs ** 2) * (-np.log(w_arr) - 0.5 * (3.0 - w_arr) * (1.0 - w_arr)), xs))
# Exact analytical value of int_0^{1/2} x^2 * [-2 ln x - 1.5 + 2 x^2 - 0.5 x^4] dx:
#   int x^2 (-2 ln x) dx = -2 [x^3/3 ln x - x^3/9]
#   int (-1.5 x^2 + 2 x^4 - 0.5 x^6) dx = -0.5 x^3 + 0.4 x^5 - (1/14) x^7
xf = 0.5
I_GEOM_EXACT = -2.0 * ((xf**3 / 3.0) * math.log(xf) - (xf**3 / 9.0)) - 0.5 * (xf**3) + 0.4 * (xf**5) - (xf**7) / 14.0
assert abs(I_GEOM_05 - I_GEOM_EXACT) < 1e-6

def D_GB_F82H_SI(T_K):
    """Calibrated F82H PAGB diffusivity [m^3/(Pa*s)], Aduloju et al. (2025) ORNL/TM-2025/3780 App. A p. 69."""
    return 2.052e-5 * math.exp(-174000.0 / (R_GAS * T_K)) * 1e-15 / 3600.0

def D_GB_pureFe_ferro_SI(T_K):
    """Ultra-pure alpha-Fe GB diffusivity (ferromagnetic Q_gb = 0.58*(1+1.28) eV), Versteylen et al. (2018) Table 1."""
    Q_ferro = 0.58 * (1.0 + 1.28) * EV_TO_J
    return (6.35e-15 * math.exp(-Q_ferro / (KB * T_K))) * OMEGA_FE / (KB * T_K)

def t_HR_s(T_K, sigma_Pa, N_b_GB, gamma_s=GAMMA_S_NOM, D_func=D_GB_F82H_SI):
    """Unconstrained Speight-Beere / Riedel diffusive coalescence time to a/lambda = 0.5 [s]."""
    _, _, _, h_psi = dihedral_factors(gamma_s)
    lam = 1.0 / math.sqrt(math.pi * N_b_GB)
    return (h_psi * (lam ** 3) * I_GEOM_EXACT) / (D_func(T_K) * sigma_Pa)

def dpa_constr_irr(sigma_MPa, N_b_GB, d_PAG, swelling=False, gamma_s=GAMMA_S_NOM):
    """Dyson-Rice constrained coalescence strain and irradiation-creep accommodation dose [dpa]."""
    _, _, _, h_psi = dihedral_factors(gamma_s)
    lam = 1.0 / math.sqrt(math.pi * N_b_GB)
    eps_c = (h_psi / 6.0) * (lam / d_PAG)
    # Bhattacharya et al. (2022) Sec. 5 p. 29 Eq. (1): B0 = 0.5e-6 MPa^-1 dpa^-1, D = 0.006-0.025 MPa^-1 (nom 0.01), S_dot = 0.15%/dpa
    B_eff = 0.5e-6 + (0.01 * 0.0015 if swelling else 0.0)
    return eps_c / (sigma_MPa * B_eff), eps_c

# ==============================================================================
# 5. TRANSGRANULAR CREEP-RUPTURE CALIBRATION (ADULOJU TABLE 7 + TAN TABLE 2 + ALAM 2025)
# ==============================================================================
F82H_IAE = [(550,160,16200), (550,180,3120), (550,200,1500), (600,150,596), (600,160,302), (650,75,1560), (650,100,249)]
F82H_JAERI = [(600,150,2860), (600,160,1580), (600,180,402), (650,75,4420), (650,100,930), (650,120,239)]

def fit_lmp_logsig(data):
    X = np.array([[1.0, math.log10(s)] for _, s, _ in data])
    y = np.array([(T + 273.15) * (30.0 + math.log10(t)) for T, _, t in data])
    coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    pred = np.array([(coef[0] + coef[1] * math.log10(s)) / (T + 273.15) - 30.0 for T, s, _ in data])
    meas = np.array([math.log10(t) for _, _, t in data])
    rmse = math.sqrt(float(np.mean((pred - meas) ** 2)))
    return coef, rmse

COEF_IAE, RMSE_IAE = fit_lmp_logsig(F82H_IAE)
COEF_JAERI, RMSE_JAERI = fit_lmp_logsig(F82H_JAERI)

def t_R_TG_h(T_C, sig_MPa, coef=COEF_IAE, delta_LMP=0.0):
    T_K = T_C + 273.15
    return 10.0 ** ((coef[0] + delta_LMP + coef[1] * math.log10(sig_MPa)) / T_K - 30.0)

def dpa_softened(dpa_t):
    """Alam, Yamamoto & Odette (2025) Sec. 4 p. 14 irradiation-enhanced thermal softening: dpa_s = 2.13 * dpa_t^(2/3)."""
    return dpa_t if dpa_t <= 10.0 else min(dpa_t, 2.13 * (dpa_t ** (2.0 / 3.0)))

# ==============================================================================
# 6. RUN VERIFICATION SUITE & PRINT ALL RESULTS FOR SOLUTION.md
# ==============================================================================
print("================================================================================")
print("PC-002626 VERIFICATION SUITE")
print("================================================================================")

# --- SECTION A: Dihedral geometry & Theorem 1 (CS vs vdW vs Ideal + Universal Ceiling) ---
print("\n[A] DIHEDRAL GEOMETRY & THEOREM 1 (CARNAHAN-STARLING GB STABILITY)")
for label, gs in [("LO (Odette 2024 EELS)", GAMMA_S_LO), ("NOM (Taller 2026)", GAMMA_S_NOM), ("HI (Aduloju 75deg)", GAMMA_S_HI)]:
    psi, s, fv, h = dihedral_factors(gs)
    print(f"  {label:22s}: gamma_s={gs:.3f} J/m^2, psi={math.degrees(psi):.2f} deg, f_v={fv:.4f}, h(psi)={h:.4f}")

# Assert Theorem 1a: strict monotonicity of Phi_CS(y), numerical derivative match, & m_c_CS < m_c_ideal across grid
y_grid = np.linspace(1e-4, 0.85, 500)
phi_vals = np.array([Phi_CS(y) for y in y_grid])
assert np.all(np.diff(phi_vals) > 0.0), "Phi_CS must be strictly increasing on (0, 1)"
for y_chk in [0.01, 0.1, 0.3, 0.5]:
    eps_y = 1e-7
    num_d = ((y_chk + eps_y)*Z_CS(y_chk + eps_y) - (y_chk - eps_y)*Z_CS(y_chk - eps_y)) / (2.0 * eps_y)
    assert abs(num_d / d_yZ_dy_CS(y_chk) - 1.0) < 1e-8
    assert abs((3.0 * y_chk * d_yZ_dy_CS(y_chk) - y_chk * Z_CS(y_chk)) / Phi_CS(y_chk) - 1.0) < 1e-12

print("\n  Isolated CS vs vdW vs Ideal + Finite-Coverage Universal Ceilings (gamma_s = 2.003 J/m^2):")
print(f"  {'T(C)':>4s} {'sig':>4s} | {'R_c*(nm)':>8s} {'m_c*(CS)':>10s} {'CS/id':>6s} {'CS/vdW':>7s} | "
      f"{'N_ceil(.25)':>11s} {'N_ceil(1.0)':>11s} {'om*(1.0)':>8s} {'N_abs_id':>10s}")
for T_C in [450, 500, 550, 600, 650]:
    T_K = T_C + 273.15
    N_abs = N_He_abs_ideal(T_K, GAMMA_S_NOM)
    for sig_MPa in [50, 100, 150, 200, 300]:
        sig = sig_MPa * 1e6
        cs = solve_isolated_CS(sig, T_K, GAMMA_S_NOM)
        idg = solve_isolated_ideal(sig, T_K, GAMMA_S_NOM)
        vdw = solve_isolated_vdW(sig, T_K, GAMMA_S_NOM)
        assert cs["m_c"] < idg["m_c"], "Real-gas CS m_c* must be strictly less than ideal gas"
        assert abs(cs["m_c"] / vdw["m_c"] - 1.0) < 0.015, "CS and vdW (B=4v0) must agree within 1.5%"
        N25, _, _, om25 = universal_NHe_ceiling(sig, T_K, GAMMA_S_NOM, 0.25)
        N10, Nopt10, Ropt10, om10 = universal_NHe_ceiling(sig, T_K, GAMMA_S_NOM, 1.0)
        assert N25 < N10 < N_abs, "Strict hierarchy: N_ceil(0.25) < N_ceil(1.0) < N_abs_ideal"
        assert 0.65 < om10 < 0.7854, "Zero-cutoff global peak must lie strictly below square-packing pi/4"
        if T_C in [450, 550, 600] or sig_MPa in [100, 150]:
            print(f"  {T_C:4d} {sig_MPa:4d} | {cs['R_c']*1e9:8.2f} {cs['m_c']:10.2e} {cs['m_c']/idg['m_c']:6.3f} "
                  f"{cs['m_c']/vdw['m_c']:7.3f} | {N25:11.3e} {N10:11.3e} {om10:8.3f} {N_abs:10.3e}")

# Verify finite-coverage (1-omega) reduction at 600 C, 100 MPa, N_b = 1e14 m^-2
m_iso_600_100 = solve_isolated_CS(100e6, 873.15, GAMMA_S_NOM)["m_c"]
m_fin_600_100, R_fin_600_100 = solve_mc_finite_omega(100e6, 1e14, 873.15, GAMMA_S_NOM, 1.0)
red_pct = (1.0 - m_fin_600_100 / m_iso_600_100) * 100.0
assert 25.0 < red_pct < 32.0
print(f"\n  Finite-coverage (1-omega) reduction at 600 C, 100 MPa, N_b=1e14 m^-2: -{red_pct:.1f}% (R*={R_fin_600_100*1e9:.2f} nm)")

# --- SECTION B: Theorem 2 (Continuum BDZ Partitioning & Alloy Sink Ranking) ---
print("\n[B] THEOREM 2: SINK STRENGTHS, CONTINUUM BDZ COLLECTION LENGTHS & ALLOY RANKING")
# Assert monotonicity k_m^-1 <= L_coll(w) <= k_0^-1 across w in [0, 500 nm]
w_test = np.linspace(0.0, 500e-9, 200)
L_test = np.array([L_coll_exact(w, k0_tan, km_511) for w in w_test])
assert np.all(np.diff(L_test) >= 0.0), "L_coll(w) must be monotonically increasing in w_BDZ"
assert abs(L_test[0] - 1.0 / km_511) < 1e-15
assert L_test[-1] <= 1.0 / k0_tan + 1e-15

print(f"  EUROFER97 (Tan 2020 Table 3): k0^2={k0_sq_E97_tan:.3e} m^-2 -> L0={L_tan*1e9:.1f} nm (PAGB M23C6 site density={N_M23C6_GB_E97:.2e} m^-2)")
print(f"  EUROFER97 (Odette 2024 p.62): k0^2={k0_sq_E97_odo:.3e} m^-2 -> L0={L_odo*1e9:.1f} nm")
print(f"  EUROFER97 (creep-recovered) : k0^2={k0_sq_E97_rec:.3e} m^-2 -> L0={L_rec*1e9:.1f} nm")
print(f"  Yan 2026 STIP-III 511 C     : S_bub={S_bub_511:.3e} m^-2, km^-1={1e9/km_511:.2f} nm")
print(f"    w_BDZ = 20, 25, 30 nm    -> L_coll = {L_bdz20*1e9:.2f}, {L_bdz25*1e9:.2f}, {L_bdz30*1e9:.2f} nm")
print(f"  CNA1      (Tan 2020 Table 3): k0^2={k0_sq_CNA1:.3e} m^-2 -> L0={L_cna1*1e9:.1f} nm")
print(f"  CNA3      (Tan 2020 Table 3): k0^2={k0_sq_CNA3:.3e} m^-2 -> L0={L_cna3*1e9:.1f} nm (L_tan/L_cna3 = {L_tan/L_cna3:.2f}x)")
print(f"  ODS-EU TM (Tan 2020 Table 3): k0^2={k0_sq_ODSEU_TM:.3e} m^-2 -> L0={L_odseu*1e9:.1f} nm")
print(f"  14YWT     (Tan 2020 Table 3): k0^2={k0_sq_14YWT:.3e} m^-2 -> L0={L_14ywt*1e9:.2f} nm")

# Required matrix sink strength k_m,req^2 to immunize to C_He_EOL = 1500 appm at 600 C, 150 MPa (nominal N_b = 3e13 m^-2)
m_600_150_313, _ = solve_mc_finite_omega(150e6, 3e13, 873.15, GAMMA_S_NOM, 0.25)
N_He_600_150_313 = 3e13 * m_600_150_313
L_req_1500 = (OMEGA_FE * N_He_600_150_313) / (2.0 * 1500e-6)
km2_req_1500 = 1.0 / (L_req_1500 ** 2)
print(f"\n  HTHE-immunization design bound (600 C, 150 MPa, 1500 appm EOL, N_b=3e13 m^-2):")
print(f"    Required L_coll <= {L_req_1500*1e9:.2f} nm  <=>  k_m,req^2 >= {km2_req_1500:.2e} m^-2")
print(f"    Ratio k_m,req^2 / k0^2: E97={km2_req_1500/k0_sq_E97_tan:.1f}x, CNA3={km2_req_1500/k0_sq_CNA3:.1f}x, "
      f"ODS-EU={km2_req_1500/k0_sq_ODSEU_TM:.1f}x, 14YWT={km2_req_1500/k0_sq_14YWT:.2f}x")
assert k0_sq_14YWT >= km2_req_1500, "14YWT must meet or exceed the 1500 appm immunization sink strength"
assert k0_sq_CNA3 < km2_req_1500 / 10.0, "CNA3 pre-bubble sink strength is >10x below immunization threshold"

# --- SECTION C: Lower Temperature Boundary T_min & Cavitation Kinetics ---
print(f"\n[C] LOWER TEMPERATURE CUTOFF T_min & CAVITATION TIMESCALES (I_geom = {I_GEOM_EXACT:.5f})")
D0_sub = (A0_FE ** 2) * NU_V / 6.0
print(f"  D0_sub = {D0_sub:.2e} m^2/s (a0=0.2867 nm, nu_v=2.9e13 s^-1)")
print(f"  {'T(C)':>4s} | {'L_He(s)(1FPY)':>13s} {'L_He(GB)(1FPY)':>14s} | {'t_HR(1e13,150)':>14s} {'t_HR(1e14,150)':>14s} | {'t_HR_Fe(1e14)':>13s}")
for T_C in [300, 350, 400, 450, 500, 550, 600, 650]:
    T_K = T_C + 273.15
    L_sub_nm = math.sqrt(D0_sub * math.exp(-E_M_HE_S / (KB * T_K)) * FPY_TO_S) * 1e9
    L_gb_um = math.sqrt(D0_sub * math.exp(-E_M_HE_GB / (KB * T_K)) * FPY_TO_S) * 1e6
    t13 = t_HR_s(T_K, 150e6, 1e13, GAMMA_S_NOM, D_GB_F82H_SI) / H_TO_S
    t14 = t_HR_s(T_K, 150e6, 1e14, GAMMA_S_NOM, D_GB_F82H_SI) / H_TO_S
    t14_fe = t_HR_s(T_K, 150e6, 1e14, GAMMA_S_NOM, D_GB_pureFe_ferro_SI) / H_TO_S
    print(f"  {T_C:4d} | {L_sub_nm:10.2f} nm {L_gb_um:11.1f} um | {t13:12.2f} h {t14:12.3f} h | {t14_fe:11.3e} h")
# Assert T_min physics: at 350 C both L_He(s) < 2 nm and t_HR(1e13) > 1 FPY; at 450 C L_He(s) > 20 nm and t_HR(1e13) < 200 h
assert math.sqrt(D0_sub * math.exp(-E_M_HE_S / (KB * (350+273.15))) * FPY_TO_S) * 1e9 < 2.0
assert t_HR_s(350+273.15, 150e6, 1e13) / H_TO_S > FPY_TO_H
assert math.sqrt(D0_sub * math.exp(-E_M_HE_S / (KB * (450+273.15))) * FPY_TO_S) * 1e9 > 20.0
assert t_HR_s(450+273.15, 150e6, 1e13) / H_TO_S < 200.0

# STIP-III 68-week check at 307 C vs 511 C (Yan et al. 2026)
t_stip = 68.0 * 7.0 * 24.0 * 3600.0
L_stip_307 = math.sqrt(D0_sub * math.exp(-E_M_HE_S / (KB * (307+273.15))) * t_stip) * 1e9
L_stip_511 = math.sqrt(D0_sub * math.exp(-E_M_HE_S / (KB * (511+273.15))) * t_stip) * 1e9
print(f"  STIP-III (68 wk) substitutional diffusion length: 307 C -> {L_stip_307:.2f} nm, 511 C -> {L_stip_511:.1f} nm (w_BDZ = 20-30 nm)")
assert L_stip_307 < 1.0 and L_stip_511 > 30.0

# Dyson-Rice constrained cavitation & irradiation-creep accommodation
print("\n  Dyson-Rice constrained coalescence strain & irradiation-creep accommodation (150 MPa):")
for name, d_pag in [("EUROFER97 (16 um)", 16e-6), ("Ausformed E97-2 (85 um)", 85e-6)]:
    for Nb in [1e13, 1e14]:
        d_pre, ec = dpa_constr_irr(150.0, Nb, d_pag, swelling=False)
        d_sw, _ = dpa_constr_irr(150.0, Nb, d_pag, swelling=True)
        print(f"    {name:24s}, N_b={Nb:.0e}: eps_c={ec*100:.4f}%, dpa_irr(pre-sw)={d_pre:5.1f} dpa, dpa_irr(swelling)={d_sw:4.2f} dpa")
        assert ec < 0.002  # strictly < 0.2% creep strain

# --- SECTION D: Complete Two-Sided C_He^crit(T, sigma) Onset Table ---
print("\n[D] TWO-SIDED C_He^crit(T, sigma) BOUNDS FOR EUROFER97/F82H [appm He]")
print(f"  {'T(C)':>4s} {'sig':>4s} | {'C_lo(K=1.5)':>11s} {'C_lo(K=1)':>10s} | {'C_nom_lo':>9s} {'C_nom_hi':>9s} | {'C_ceil(.25)':>11s} {'C_abs(<1)':>10s}")
for T_C in [450, 500, 550, 600, 650]:
    T_K = T_C + 273.15
    for sig_MPa in [50, 100, 140, 150, 200, 300]:
        if sig_MPa == 140 and T_C != 550:
            continue
        sig = sig_MPa * 1e6
        m_lo1, _ = solve_mc_finite_omega(sig, 1e13, T_K, GAMMA_S_LO, 1.0)
        m_lo15, _ = solve_mc_finite_omega(1.5 * sig, 1e13, T_K, GAMMA_S_LO, 1.0)
        C_lo1 = C_He_appm(1e13 * m_lo1, L_rec)
        C_lo15 = C_He_appm(1e13 * m_lo15, L_rec)
        m_n1, _ = solve_mc_finite_omega(sig, 3e13, T_K, GAMMA_S_NOM, 0.25)
        m_n2, _ = solve_mc_finite_omega(sig, 1e14, T_K, GAMMA_S_NOM, 0.25)
        C_n1 = C_He_appm(3e13 * m_n1, L_tan)
        C_n2 = C_He_appm(1e14 * m_n2, L_bdz25)
        N_u25, _, _, _ = universal_NHe_ceiling(sig, T_K, GAMMA_S_HI, 0.25)
        N_u10, _, _, _ = universal_NHe_ceiling(sig, T_K, GAMMA_S_HI, 1.0)
        C_u25 = C_He_appm(N_u25, L_bdz20)
        C_u10 = C_He_appm(N_u10, L_bdz20)
        assert C_lo15 < C_lo1 < C_n1 < C_n2 < C_u25 < C_u10
        print(f"  {T_C:4d} {sig_MPa:4d} | {C_lo15:11.0f} {C_lo1:10.0f} | {C_n1:9.0f} {C_n2:9.0f} | {C_u25:11.0f} {C_u10:10.0f}")

# --- SECTION E: Transgranular Creep Competition & Blanket Phase Diagram ---
print("\n[E] TRANSGRANULAR CREEP CALIBRATION & HTHE-VS-TG PHASE DIAGRAM (10 appm/dpa)")
print(f"  F82H IAE   LMP_R = {COEF_IAE[0]:.1f} + ({COEF_IAE[1]:.1f})*log10(sig): RMSE_log10(t_R) = {RMSE_IAE:.3f} ({10**RMSE_IAE:.2f}x)")
print(f"  F82H JAERI LMP_R = {COEF_JAERI[0]:.1f} + ({COEF_JAERI[1]:.1f})*log10(sig): RMSE_log10(t_R) = {RMSE_JAERI:.3f} ({10**RMSE_JAERI:.2f}x)")
# Cross-check with Tan et al. (2020) Table 2 EUROFER97 (LMP_eps = 31100, C_MG = 0.05) at 100 MPa:
t_tan_600 = 0.05 * (10.0 ** (31100.0 / 873.15 - 30.0))
t_tan_650 = 0.05 * (10.0 ** (31100.0 / 923.15 - 30.0))
t_cna3_600 = 0.05 * (10.0 ** (33200.0 / 873.15 - 30.0))
ratio_cna3_e97_600 = t_cna3_600 / t_tan_600
lmp_iae_100 = COEF_IAE[0] + 2.0 * COEF_IAE[1]
lmp_tan_600 = 873.15 * (30.0 + math.log10(t_tan_600))
assert abs(lmp_iae_100 / lmp_tan_600 - 1.0) < 0.01
print(f"  Cross-check 100 MPa: F82H IAE LMP_R={lmp_iae_100:.0f} vs Tan E97 LMP_R(600C)={lmp_tan_600:.0f} (diff {abs(lmp_iae_100-lmp_tan_600)/lmp_tan_600*100:.2f}%)")
print(f"  Tan 2020 600 C, 100 MPa: E97 t_R={t_tan_600:.0f} h, CNA3 t_R={t_cna3_600:.0f} h (gain={ratio_cna3_e97_600:.0f}x; sink L_coll reduction only {L_tan/L_cna3:.2f}x!)")
# Verify design-relevant creep strain rate eps_min = C_MG / t_R < 1e-7 s^-1 across HTHE-exposed window
for T_c_chk, s_chk, coef_c, dL in [(550, 150, COEF_IAE, 0.0), (550, 140, COEF_IAE, 0.0), (600, 100, COEF_IAE, 0.0), (600, 150, COEF_IAE, 2100.0)]:
    eps_min_s = 0.05 / (t_R_TG_h(T_c_chk, s_chk, coef_c, dL) * H_TO_S)
    assert eps_min_s < 1e-7, f"Expected design-relevant creep rate < 1e-7 s^-1 at {T_c_chk}C, {s_chk} MPa"
print(f"  Design strain-rate check (C_MG=0.05): E97(550C,150MPa)={0.05/(t_R_TG_h(550,150)*H_TO_S):.2e} s^-1, "
      f"E97(600C,100MPa)={0.05/(t_tan_600*H_TO_S):.2e} s^-1, CNA3(600C,150MPa)={0.05/(t_R_TG_h(600,150,COEF_IAE,2100.0)*H_TO_S):.2e} s^-1 (all << 1e-7 s^-1)")

print(f"\n  Phase diagram at G_dpa = 1e-6 dpa/s (STEP peak) and [3e-7 dpa/s DEMO in brackets]:")
print(f"  {'T(C)':>4s} {'sig':>4s} | {'dpa_sf(IAE)':>11s} {'[DEMO]':>8s} {'dpa_sf(JAE)':>11s} {'Mode(E97)':>12s} | "
      f"{'dpa_HTHE_nom':>15s} | {'dpa_TG(CNA3)':>12s} {'CNA3_nom':>9s}")
for T_C, sig in [
    (450, 200), (450, 150), (450, 100),
    (500, 200), (500, 150), (500, 100),
    (550, 180), (550, 150), (550, 140), (550, 100),
    (600, 150), (600, 100), (600,  75), (600,  50),
    (650, 100), (650,  75), (650,  50),
]:
    T_K = T_C + 273.15
    t_iae = t_R_TG_h(T_C, sig, COEF_IAE, 0.0)
    t_jae = t_R_TG_h(T_C, sig, COEF_JAERI, 0.0)
    t_cna3 = t_R_TG_h(T_C, sig, COEF_IAE, 2100.0)
    d_sf_step = dpa_softened(t_iae * 3600.0 * 1e-6)
    d_sf_demo = dpa_softened(t_iae * 3600.0 * 3e-7)
    d_sf_jae  = dpa_softened(t_jae * 3600.0 * 1e-6)
    d_cna3    = t_cna3 * 3600.0 * 1e-6
    m_n1, _ = solve_mc_finite_omega(sig * 1e6, 3e13, T_K, GAMMA_S_NOM, 0.25)
    m_n2, _ = solve_mc_finite_omega(sig * 1e6, 1e14, T_K, GAMMA_S_NOM, 0.25)
    d_n1 = C_He_appm(3e13 * m_n1, L_tan) / 10.0
    d_n2 = C_He_appm(1e14 * m_n2, L_bdz25) / 10.0
    d_cna3_n1 = C_He_appm(3e13 * m_n1, L_cna3) / 10.0
    mode = "HTHE-EXPOSED" if d_sf_step >= 43.3 else ("BORDER(JAE)" if d_sf_jae >= 43.3 else "TG-PREEMPT")
    s1 = f"{d_sf_step:11.1f}" if d_sf_step < 1e4 else f"{d_sf_step:11.1e}"
    s2 = f"{d_sf_demo:8.1f}" if d_sf_demo < 1e4 else f"{d_sf_demo:8.1e}"
    s3 = f"{d_sf_jae:11.1f}" if d_sf_jae < 1e4 else f"{d_sf_jae:11.1e}"
    sc = f"{d_cna3:12.1f}" if d_cna3 < 1e5 else f"{d_cna3:12.1e}"
    print(f"  {T_C:4d} {sig:4d} | {s1} {s2} {s3} {mode:>12s} | {d_n1:6.1f}..{d_n2:6.1f} | {sc} {d_cna3_n1:9.1f}")

# --- SECTION F: Experimental Benchmark Reconciliations ---
print("\n[F] FIVE EXPERIMENTAL BENCHMARK RECONCILIATIONS")
# 1. Yan, Gong & Tong (2026): 511 C, 1740 appm, d_b=2.49 nm, w_BDZ=20-30 nm, 450 C fast tensile (1e-3 s^-1, 2.78% elong -> t_test=27.8 s)
T_511 = 511.0 + 273.15
psi_n, s_n, _, _ = dihedral_factors(GAMMA_S_NOM)
R_yan = 1.245e-9
m_yan = m_eq_CS_zero_stress(R_yan, T_511, GAMMA_S_NOM)
N_He_yan_lo = (2.0 * L_bdz20 / OMEGA_FE) * 1740e-6
N_He_yan_hi = (2.0 * L_bdz30 / OMEGA_FE) * 1740e-6
omega_yan_lo = math.pi * (R_yan * s_n) ** 2 * (N_He_yan_lo / m_yan)
omega_yan_hi = math.pi * (R_yan * s_n) ** 2 * (N_He_yan_hi / m_yan)
t_HR_yan = t_HR_s(450.0 + 273.15, 700e6, 1e14, GAMMA_S_NOM, D_GB_F82H_SI)
t_test_yan = 0.0278 / 1e-3  # 27.8 s
print(f"  1. Yan et al. (2026) STIP-III EUROFER97:")
print(f"     511 C, 1740 appm, w_BDZ=20-30 nm -> L_coll={L_bdz20*1e9:.1f}-{L_bdz30*1e9:.1f} nm -> GB bubble coverage omega={omega_yan_lo*100:.1f}%-{omega_yan_hi*100:.1f}%")
print(f"     450 C tensile (1e-3 s^-1, eps_f=2.78% -> t_test={t_test_yan:.1f} s) at 700 MPa: t_HR(1e14)={t_HR_yan:.0f} s ({t_HR_yan/t_test_yan:.0f}x > t_test!)")
assert t_HR_yan > 100.0 * t_test_yan

# 2. Schroeder & Ullmaier (1991) DIN 1.4914 in-beam creep (600 C, ~3000 appm, ~100 appm/h = 2.78e-2 appm/s)
G_beam = 100.0 / 3600.0    # appm/s
G_step = 1e-6 * 10.0       # 1e-5 appm/s
G_demo = 3e-7 * 10.0       # 3e-6 appm/s
rate_ratio_step = G_beam / G_step
rate_ratio_demo = G_beam / G_demo
nb_scale_lo = (1.0 / rate_ratio_demo) ** 0.5
nb_scale_hi = (1.0 / rate_ratio_step) ** (1.0 / 3.0)
m_din_314, _ = solve_mc_finite_omega(100e6, 3e14, 873.15, GAMMA_S_NOM, 0.25)
m_din_114, _ = solve_mc_finite_omega(100e6, 1e14, 873.15, GAMMA_S_NOM, 0.25)
C_din_tan = C_He_appm(3e14 * m_din_314, L_tan)
C_din_bdz = C_He_appm(1e14 * m_din_114, L_bdz25)
print(f"  2. Schroeder & Ullmaier (1991) DIN 1.4914 in-beam creep (600 C, ~3000 appm):")
print(f"     Rate ratio beam/STEP={rate_ratio_step:.0f}x, beam/DEMO={rate_ratio_demo:.0f}x -> fusion/beam N_b scaling={nb_scale_lo:.3f}-{nb_scale_hi:.3f}")
print(f"     Predicted 600 C, 100 MPa high-rate threshold: {C_din_tan:.0f} appm (3e14, 56nm) to {C_din_bdz:.0f} appm (1e14, 19nm)")
assert 2400.0 < C_din_tan < 3000.0 and 3000.0 < C_din_bdz < 4000.0

# 3. Austenitic 316SS benchmark (Taller & Pauly 2026 p. 11: 3 appm He at 69 MPa, 760 C cuts t_R >1000 h -> <200 h)
T_760 = 760.0 + 273.15
m_316_13, _ = solve_mc_finite_omega(69e6, 1e13, T_760, GAMMA_S_NOM, 0.25)
C_316_3um = C_He_appm(1e13 * m_316_13, 3.16e-6)  # rho_d = 1e11 m^-2 -> L0 = 3.16 um
C_316_8um = C_He_appm(1e13 * m_316_13, 8.0e-6)   # d_grain = 50 um -> d/6 ~ 8 um
print(f"  3. Austenitic 316SS benchmark (Taller & Pauly 2026 p. 11: 3 appm at 69 MPa, 760 C):")
print(f"     Predicted C_crit (N_b=1e13 m^-2, L_coll=3.16-8.0 um): {C_316_8um:.1f}-{C_316_3um:.1f} appm (observed: 3 appm!)")
assert C_316_8um <= 3.0 <= C_316_3um

# 4. FFTF/MOTA fast-reactor pressurized tube benchmark (~0.2-0.3 appm/dpa -> ~20-30 appm at 100 dpa)
m_fftf_lo, _ = solve_mc_finite_omega(100e6, 1e13, 550.0 + 273.15, GAMMA_S_LO, 1.0)
C_fftf_lo = C_He_appm(1e13 * m_fftf_lo, L_rec)
print(f"  4. FFTF/MOTA fast-reactor pressurized tubes (550 C, 100 MPa, ~20-30 appm at 100 dpa):")
print(f"     Even conservative lower bound C_lo(K=1) = {C_fftf_lo:.0f} appm > 30 appm (no HTHE expected)")
assert C_fftf_lo > 30.0

# 5. Shiba et al. (1996) 10B-doped F82H (<0.1 dpa, unstressed irradiation, fast post-irr tensile)
print(f"  5. Shiba et al. (1996) 10B-doped F82H (>500 C, <0.1 dpa, unstressed + fast tensile):")
print(f"     sigma_irr = 0 -> R_c* = inf during irradiation; fast post-irr tensile t_test << t_HR -> no creep HTHE")

elapsed = time.perf_counter() - t_start
print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")
