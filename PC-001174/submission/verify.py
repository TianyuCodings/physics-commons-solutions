#!/usr/bin/env python3
"""
Offline numerical verification suite for Physics Commons PC-001174 (PC-1174):
"Piles versus clustered upwellings in Earth's two deep low-velocity provinces"

Self-contained Python 3 script (stdlib + numpy + scipy only; zero network, zero file I/O).
Benchmarks every published reference quantity first, then verifies Theorems 1-4 and all
conditional bounds, tables, and sensitivity checks reported in SOLUTION.md and CHANGES.md.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, root
from scipy.special import eval_legendre, sph_harm_y

t0 = time.perf_counter()

# ==============================================================================
# PHYSICAL CONSTANTS & PUBLISHED PARAMETERS (VERBATIM FROM OPENED SOURCES)
# ==============================================================================
R_GAS = 8.314462618        # J / (mol K)
G_NEWTON = 6.672e-11       # N m^2 kg^-2 (An et al. 2026, p. 6)
R_E = 6371.0e3             # m (PREM; Dziewonski & Anderson 1981)
A_IC = 1221.5e3            # m (ICB radius; PREM & An et al. 2026, Table 1)
A_F = 3480.0e3             # m (CMB radius; PREM & An et al. 2026, Table 1)

# Talavera-Soza et al. (2025, Nature 637:1131-1135; Research Square preprint Extended Data Table 2)
# Extended Burgers Model (EBM; Jackson 2019, Minerals 9:721, Eqs. 5, 7, 8)
# Parameters for Bridgmanite + Periclase (lower mantle):
EBM_LM = dict(
    E_star=286.0e3,        # J/mol
    V_star=2.0e-6,         # m^3/mol
    Delta_B=2.0,
    Delta_P=0.03,
    alpha=0.274,
    m_M=3.0,
    m_a=1.31,              # m_H = m_L = m_P
    tau_HR=1.0e11,         # s
    tau_LR=1.0e-3,         # s
    tau_MR=3.02e7,         # s
    tau_PR=3.98e-4,        # s
    sigma=4.0,
    T_R=900.0 + 273.15,    # K (900 deg C)
    P_R=0.2e9,             # Pa (0.2 GPa)
    d_R=13.4e-6,           # m
)

# Fei et al. (2023, Nature 620:794-799, Eq. 1) grain-growth coarsening exponents:
N_PYROLITE = 5.2           # +/- 0.3 (X_fpc = 30%)
N_PYROLITE_ERR = 0.3
N_BDG = 2.9                # +/- 0.2 (X_fpc = 0%)
N_BDG_ERR = 0.2

# An et al. (2026, arXiv:2606.09296v1) Table 1 & Sections 2.3, 4:
C_IC = 5.8673e34           # kg m^2
E_IC = 2.422e-3            # dynamical ellipticity of inner core (PREM)
GAMMA_OC = 0.0468          # Delta_rho_ICB / rho_ic
F_S_ELASTIC = 0.85         # elastic deformation factor
Q22_TOTAL_OBS = 0.85       # +/- 0.30 kg m^-3
Q22_CMB_HYDRO = 0.48       # +/- 0.17 kg m^-3
Q22_MANTLE_OBS = 0.37      # +/- 0.13 kg m^-3
DRHO_300_MEAN = 0.0055     # +5.5 +/- 0.6 permil mean LLVP excess density over bottom 300 km
DRHO_300_LOW = 0.0049      # -1 sigma (+4.9 permil)

# Mineral-physics & geodynamic reference ranges (from opened sources):
# Vilella et al. (2021, EPSL 554:116685, arXiv:2004.10932v2, Sec. 3.3): imposes 2-2.8% as a
#   geodynamic filter taken from Li, Deschamps & Tackley (2014, GJI 199:914-930); X_fpc < 6%;
#   dlnVs/dT ~ -1% per 200 K = -5.0e-5 K^-1; favors Delta T < 500 K.
# Richards et al. (2023, EPSL 602:117964, EarthArXiv 10.31223/X55601): quotes ~2-4% intrinsic
#   density excess from numerical models; basal h_b = 100-200 km, M = 3-6e22 kg, R_rho(1000-2000)=0.
# Davaille & Romanowicz (2020, Tectonics 39): >=9 plumes/LLVP, unbroadened r_p=200-300 km, B_plume ~ 0.3-0.7.
# Dannberg et al. (2023, arXiv:2310.03229): T_CMB = 3700 K, Q_CMB = 5-17 TW, pyrolite solidus 3430-3950 K.
# Deng et al. (2023, PNAS 120): T_CMB > 3700 K (3800-4200 K most plausible), LLVP ~+500 K.
ALPHA_TH = 1.1e-5          # K^-1 near CMB (range 1.0e-5 - 1.2e-5 K^-1)
T_CMB_REF = 3700.0         # K (Dannberg et al. 2023, Table 1 & Sec. 2.3; Heron et al. 2025, Sec. 2.1)
T_CMB_HIGH = 4200.0        # K (Deng et al. 2023, upper plausible solidus/core estimate)


# ==============================================================================
# HELPER FUNCTIONS: EBM, PREM, SPHERICAL HARMONICS
# ==============================================================================
def ebm_lm(T, d, P_GPa=108.0, period=500.0, gauss_half=False, include_peak=True):
    """Exact Extended Burgers Model (Jackson 2019 Eqs. 5, 7, 8) with Talavera-Soza (2025) Table 2."""
    p = EBM_LM
    P = P_GPa * 1.0e9
    arr = math.exp(
        (p["E_star"] / R_GAS) * (1.0 / T - 1.0 / p["T_R"])
        + (p["V_star"] / R_GAS) * (P / T - p["P_R"] / p["T_R"])
    )
    tau_L = p["tau_LR"] * (d / p["d_R"]) ** p["m_a"] * arr
    tau_H = p["tau_HR"] * (d / p["d_R"]) ** p["m_a"] * arr
    tau_P = p["tau_PR"] * (d / p["d_R"]) ** p["m_a"] * arr
    tau_M = p["tau_MR"] * (d / p["d_R"]) ** p["m_M"] * arr

    omega = 2.0 * math.pi / period
    alpha = p["alpha"]
    uL, uH = math.log(tau_L), math.log(tau_H)
    denom_B = 1.0 - math.exp(alpha * (uL - uH))
    u_crit = -math.log(omega)
    pts_B = [u for u in (u_crit - 10.0, u_crit, u_crit + 10.0) if uL < u < uH]

    def db_j1(u):
        wt = alpha * math.exp(alpha * (u - uH)) / denom_B
        ot = omega * math.exp(u)
        return wt / (1.0 + ot * ot)

    def db_j2(u):
        wt = alpha * math.exp(alpha * (u - uH)) / denom_B
        ot = omega * math.exp(u)
        return wt * ot / (1.0 + ot * ot)

    IB1, _ = quad(db_j1, uL, uH, points=pts_B, epsabs=1e-12, epsrel=1e-10, limit=200)
    IB2, _ = quad(db_j2, uL, uH, points=pts_B, epsabs=1e-12, epsrel=1e-10, limit=200)

    if include_peak:
        uP = math.log(tau_P)
        sig = p["sigma"]
        c_g = 0.5 if gauss_half else 1.0
        norm_P = 1.0 / (sig * math.sqrt(2.0 * math.pi))
        loP, hiP = uP - 12.0 * sig, uP + 12.0 * sig
        pts_P = [u for u in (u_crit, uP) if loP < u < hiP]

        def dp_j1(u):
            z = (u - uP) / sig
            ot = omega * math.exp(u)
            return norm_P * math.exp(-c_g * z * z) / (1.0 + ot * ot)

        def dp_j2(u):
            z = (u - uP) / sig
            ot = omega * math.exp(u)
            return norm_P * math.exp(-c_g * z * z) * ot / (1.0 + ot * ot)

        IP1, _ = quad(dp_j1, loP, hiP, points=pts_P, epsabs=1e-12, epsrel=1e-10, limit=200)
        IP2, _ = quad(dp_j2, loP, hiP, points=pts_P, epsabs=1e-12, epsrel=1e-10, limit=200)
    else:
        IP1, IP2 = 0.0, 0.0

    J1 = 1.0 + p["Delta_B"] * IB1 + p["Delta_P"] * IP1
    J2 = p["Delta_B"] * IB2 + p["Delta_P"] * IP2 + 1.0 / (omega * tau_M)
    Qinv = J2 / J1
    vs_anel_fac = (J1 * J1 + J2 * J2) ** (-0.25)  # sqrt(G(omega) / G_U)
    return Qinv, vs_anel_fac


def prem_rho(r_m):
    """Exact PREM isotropic density profile rho(r) [kg/m^3] (Dziewonski & Anderson 1981)."""
    scalar = np.ndim(r_m) == 0
    r = np.atleast_1d(np.asarray(r_m, dtype=float))
    x = r / R_E
    rho = np.zeros_like(x)
    m = r <= 1221.5e3
    rho[m] = 13088.5 - 8838.1 * x[m] ** 2
    m = (r > 1221.5e3) & (r <= 3480.0e3)
    rho[m] = 12581.5 - 1263.8 * x[m] - 3642.6 * x[m] ** 2 - 5528.1 * x[m] ** 3
    m = (r > 3480.0e3) & (r <= 5701.0e3)
    rho[m] = 7956.5 - 6476.1 * x[m] + 5528.3 * x[m] ** 2 - 3080.7 * x[m] ** 3
    m = (r > 5701.0e3) & (r <= 5771.0e3)
    rho[m] = 5319.7 - 1483.6 * x[m]
    m = (r > 5771.0e3) & (r <= 5971.0e3)
    rho[m] = 11249.4 - 8029.8 * x[m]
    m = (r > 5971.0e3) & (r <= 6151.0e3)
    rho[m] = 7108.9 - 3804.5 * x[m]
    m = (r > 6151.0e3) & (r <= 6346.6e3)
    rho[m] = 2691.0 + 692.4 * x[m]
    m = (r > 6346.6e3) & (r <= 6356.0e3)
    rho[m] = 2900.0
    m = (r > 6356.0e3) & (r <= 6368.0e3)
    rho[m] = 2600.0
    m = r > 6368.0e3
    rho[m] = 1020.0
    return float(rho[0]) if scalar else rho


PREM_DISC = [1221.5e3, 3480.0e3, 5701.0e3, 5771.0e3, 5971.0e3, 6151.0e3, 6346.6e3, 6356.0e3, 6368.0e3]


def W_depth_range(z1_km, z2_km):
    """PREM radial multipole weight int_{R_E - z2}^{R_E - z1} (rho(r)/r) dr [kg m^-3]."""
    r1, r2 = R_E - z2_km * 1.0e3, R_E - z1_km * 1.0e3
    pts = [d for d in PREM_DISC if r1 < d < r2]
    val, _ = quad(lambda r: prem_rho(r) / r, r1, r2, points=pts, epsabs=1e-10, epsrel=1e-10)
    return val


def W_height_range(h1_km, h2_km):
    """PREM radial multipole weight int_{a_f + h1}^{a_f + h2} (rho(r)/r) dr [kg m^-3]."""
    r1, r2 = A_F + h1_km * 1.0e3, A_F + h2_km * 1.0e3
    pts = [d for d in PREM_DISC if r1 < d < r2]
    val, _ = quad(lambda r: prem_rho(r) / r, r1, r2, points=pts, epsabs=1e-10, epsrel=1e-10)
    return val


def I2(u):
    return 0.5 * (u ** 3 - u)


def I4(u):
    return (7.0 * u ** 5 - 10.0 * u ** 3 + 3.0 * u) / 8.0


def cap_Y22_coeff(Omega_L):
    """Unit-normalized Y_{2,2} coefficient of two antipodal equatorial caps of total area fraction Omega_L."""
    c = 1.0 - Omega_L
    return math.sqrt(15.0 * math.pi / 8.0) * c * (1.0 - c * c)


def plume_fill(N_pl, r_p_km, r_shell_km, Om_one=0.125):
    """Area filling fraction of N_pl circular conduits of radius r_p inside one LLVP (area fraction Om_one)."""
    return (N_pl * math.pi * r_p_km ** 2) / (Om_one * 4.0 * math.pi * r_shell_km ** 2)


# ==============================================================================
# SECTION 0: SINGLE-PAPER BENCHMARKS (TALAVERA-SOZA 2025 & AN ET AL. 2026)
# ==============================================================================
print("=" * 84)
print("SECTION 0: SINGLE-PAPER BENCHMARKS (PUBLISHED PARAMETERS, NO FITTED WEIGHTS)")
print("=" * 84)

# 0A. Talavera-Soza et al. (2025) Fig. 4b benchmarks (2400 km, 108 GPa, period = 500 s)
q_ts_llvp, fac_2779_1e2 = ebm_lm(2779.0, 1e-2)
q_ts_slab, fac_2291_1e5 = ebm_lm(2291.0, 1e-5)
q_ts_hot4, fac_2951_1e4 = ebm_lm(2951.0, 1e-4)
q_ts_hot2, fac_2951_1e2 = ebm_lm(2951.0, 1e-2)
q_ts_amb, fac_2449_1e3 = ebm_lm(2449.0, 1e-3)
q_ts_cold2, fac_1985_1e2 = ebm_lm(1985.0, 1e-2)
q_ts_2951_1e3, _ = ebm_lm(2951.0, 1e-3)

# Calibrate anharmonic dln(Vs_U)/dT from Fig. 4b endpoints at d=1e-2 m (1985 K: 7.00 km/s; 2951 K: 6.80 km/s)
vsU_1985 = 7.00 / fac_1985_1e2
vsU_2951 = 6.80 / fac_2951_1e2
DLNVS_U_DT = math.log(vsU_2951 / vsU_1985) / (2951.0 - 1985.0)
vsU_2449 = 6.91 / ebm_lm(2449.0, 1e-2)[1]
vs_pred_slab = vsU_2449 * math.exp(DLNVS_U_DT * (2291.0 - 2449.0)) * fac_2291_1e5
vs_pred_hot4 = vsU_2449 * math.exp(DLNVS_U_DT * (2951.0 - 2449.0)) * fac_2951_1e4

print("0A. Talavera-Soza et al. (2025) Fig. 4b EBM benchmarks (108 GPa, 500 s):")
print(f"  Hot coarse LLVP (2779 K, 1e-2 m): Q^-1*1e3 = {q_ts_llvp*1e3:.3f} (published ~2.3)")
print(f"  Cold fine slab  (2291 K, 1e-5 m): Q^-1*1e3 = {q_ts_slab*1e3:.3f} (published ~7.7), Vs = {vs_pred_slab:.3f} km/s (published ~6.90)")
print(f"  Hot 1e-4 m      (2951 K, 1e-4 m): Q^-1*1e3 = {q_ts_hot4*1e3:.2f} (Fig. 4b ~15.8), Vs = {vs_pred_hot4:.3f} km/s (Fig. 4b ~6.705)")
print(f"  Hot 1e-3 m      (2951 K, 1e-3 m): Q^-1*1e3 = {q_ts_2951_1e3*1e3:.2f} (Fig. 4b ~7.0)")
print(f"  Hot 1e-2 m      (2951 K, 1e-2 m): Q^-1*1e3 = {q_ts_hot2*1e3:.2f} (Fig. 4b ~3.2)")
print(f"  Ambient         (2449 K, 1e-3 m): Q^-1*1e3 = {q_ts_amb*1e3:.3f} (Fig. 4b ~2.3)")
print(f"  Anharmonic slope dln(Vs_U)/dT = {DLNVS_U_DT*1e5:.3f} x 10^-5 K^-1")

assert abs(q_ts_llvp * 1e3 - 2.3) / 2.3 < 0.03
assert abs(q_ts_slab * 1e3 - 7.7) / 7.7 < 0.03
assert abs(q_ts_hot4 * 1e3 - 15.8) / 15.8 < 0.03
assert abs(vs_pred_slab - 6.90) / 6.90 < 0.005
assert abs(vs_pred_hot4 - 6.705) / 6.705 < 0.005

# 0B. An et al. (2026, arXiv:2606.09296v1) PREM + Clairaut ODE benchmarks
def prem_rho_bar_core(a):
    if a <= 1.0:
        return prem_rho(0.0)
    pts = [A_IC] if a > A_IC else []
    val, _ = quad(lambda x: prem_rho(x) * x * x, 0.0, a, points=pts, epsabs=1e-10, epsrel=1e-10)
    return 3.0 * val / (a ** 3)

def clairaut_rhs(a, y):
    e, ep = y
    rr = prem_rho(a) / prem_rho_bar_core(a)
    return [ep, -(6.0 / a) * rr * ep + (6.0 / (a * a)) * (1.0 - rr) * e]

sol_ic = solve_ivp(clairaut_rhs, [1.0e3, A_IC], [1.0, 0.0], rtol=1e-10, atol=1e-12, dense_output=True)
sol_oc = solve_ivp(clairaut_rhs, [A_IC, A_F], sol_ic.y[:, -1], rtol=1e-10, atol=1e-12, dense_output=True)
e_icb = sol_ic.y[0, -1]
e_cmb = sol_oc.y[0, -1]
ratio_cmb_icb = e_cmb / e_icb

def d_x5_e(x, sol):
    e, ep = sol.sol(x)
    return 5.0 * x ** 4 * e + x ** 5 * ep

Q22_icb_raw, _ = quad(lambda x: prem_rho(x) * d_x5_e(x, sol_ic), 1.0e3, A_IC, epsrel=1e-10)
Q22_oc_raw, _ = quad(lambda x: prem_rho(x) * d_x5_e(x, sol_oc), A_IC, A_F, epsrel=1e-10)
o3_ode = Q22_icb_raw / e_icb
Q22_cmb_over_ecmb = (Q22_icb_raw + Q22_oc_raw) / e_cmb
Q00_cmb, _ = quad(lambda r: math.sqrt(4.0 * math.pi) * prem_rho(r) * r * r, 0.0, A_F, points=[A_IC], epsrel=1e-10)
o2_ode = ratio_cmb_icb * (2.5 / math.sqrt(math.pi) * Q00_cmb / (A_F ** 3) - Q22_cmb_over_ecmb / (A_F ** 5))
A_plus_B_ic = 2.0 * C_IC / (1.0 + E_IC)
Q22_ic_per_xi = (1.0 / 8.0) * math.sqrt(15.0 / (2.0 * math.pi)) * A_plus_B_ic * E_IC
o1_ode = Q22_ic_per_xi * (o2_ode / o3_ode)
Gamma_per_xi2 = (32.0 * math.pi / 5.0) * G_NEWTON * GAMMA_OC * F_S_ELASTIC * o1_ode * Q22_ic_per_xi
Delta_rho_cmb = prem_rho(A_F - 1.0) - prem_rho(A_F + 1.0)
eps_cmb_obs = Q22_CMB_HYDRO / Delta_rho_cmb
dh_cmb_pred = A_F * 4.0 * math.sqrt(15.0 / (32.0 * math.pi)) * eps_cmb_obs
dh_icb_pred = A_IC * 4.0 * math.sqrt(15.0 / (32.0 * math.pi)) * (eps_cmb_obs / ratio_cmb_icb)
q22_tot_pred = o2_ode * (eps_cmb_obs / ratio_cmb_icb)

print("\n0B. An et al. (2026) PREM + Clairaut ODE benchmarks:")
print(f"  Q00(CMB)             = {Q00_cmb:.4e} kg       (published: 5.4714e+23 kg)")
print(f"  eps22(CMB)/eps22(ICB)= {ratio_cmb_icb:.5f}          (published: ~1.05)")
print(f"  o3=Q22(ICB)/epsICB   = {o3_ode:.4e} kg m^2   (published: 3.496e+34)")
print(f"  Q22(CMB)/epsCMB      = {Q22_cmb_over_ecmb:.4e} kg m^2   (published: 5.4419e+36)")
print(f"  o2=q22^m/epsICB      = {o2_ode:.4e} kg m^-3  (published: 8.048e+03)")
print(f"  o1=q22^m/xi_ic       = {o1_ode:.3f} kg m^-3       (published: 12.606)")
print(f"  Gamma_z / xi_ic^2    = {Gamma_per_xi2:.4e} N m      (published: 3.7016e+22)")
print(f"  dh_CMB={dh_cmb_pred:.1f} m (pub ~600 m), dh_ICB={dh_icb_pred:.1f} m (pub ~200 m), q22_tot={q22_tot_pred:.3f} (pub 0.85)")

assert abs(Q00_cmb - 5.4714e23) / 5.4714e23 < 1e-4
assert abs(o3_ode - 3.496e34) / 3.496e34 < 5e-4
assert abs(Q22_cmb_over_ecmb - 5.4419e36) / 5.4419e36 < 2e-4
assert abs(o2_ode - 8.048e3) / 8.048e3 < 5e-4
assert abs(o1_ode - 12.606) / 12.606 < 5e-4
assert abs(Gamma_per_xi2 - 3.7016e22) / 3.7016e22 < 0.006


# ==============================================================================
# THEOREM 1: VISCOELASTIC-KINETIC EXCLUSION UNDER THERMALLY CONTROLLED GROWTH
# ==============================================================================
print("\n" + "=" * 84)
print("THEOREM 1: THERMALLY CONTROLLED GRAIN-GROWTH BOUND & JENSEN AMPLIFICATION (2400 km)")
print("=" * 84)

# 1A. Scaling-variable proof: chi(T, d) = m_a * ln(d) + H_EBM / (R T)
H_EBM_108 = EBM_LM["E_star"] + 108.0e9 * EBM_LM["V_star"]  # 502.0 kJ/mol
m_a = EBM_LM["m_a"]
ratio_pyrolite = N_PYROLITE / m_a
ratio_pyrolite_lo = (N_PYROLITE - N_PYROLITE_ERR) / m_a
ratio_pyrolite_hi = (N_PYROLITE + N_PYROLITE_ERR) / m_a
ratio_bdg = N_BDG / m_a
ratio_bdg_lo = (N_BDG - N_BDG_ERR) / m_a
ratio_bdg_hi = (N_BDG + N_BDG_ERR) / m_a

Hg_crit_pyrolite = ratio_pyrolite * H_EBM_108
Hg_crit_pyrolite_lo = ratio_pyrolite_lo * H_EBM_108
Hg_crit_pyrolite_hi = ratio_pyrolite_hi * H_EBM_108
Hg_crit_bdg = ratio_bdg * H_EBM_108

print("1A. Kinetic thermal-compensation bound H_g / H_EBM > n / m_a (for t_plume <= t_amb):")
print(f"  H_EBM(108 GPa) = {H_EBM_108/1e3:.1f} kJ/mol, m_a = {m_a}")
print(f"  Pyrolite (n={N_PYROLITE}+/-{N_PYROLITE_ERR}): n/m_a = {ratio_pyrolite:.3f} [{ratio_pyrolite_lo:.3f}, {ratio_pyrolite_hi:.3f}]"
      f" => H_g > {Hg_crit_pyrolite/1e3:.1f} kJ/mol [{Hg_crit_pyrolite_lo/1e3:.1f}, {Hg_crit_pyrolite_hi/1e3:.1f}]")
print(f"  Pure Bdg (n={N_BDG}+/-{N_BDG_ERR}): n/m_a = {ratio_bdg:.3f} [{ratio_bdg_lo:.3f}, {ratio_bdg_hi:.3f}]"
      f" => H_g > {Hg_crit_bdg/1e3:.1f} kJ/mol")

# Verify scaling cancellation numerically across the full EBM integral
for T_chk, d_chk in [(2449.0, 1e-3), (2779.0, 1e-2), (2779.0, 1e-3), (3000.0, 1e-3)]:
    dT_fd = 2.0
    qp, _ = ebm_lm(T_chk + dT_fd, d_chk)
    qm, _ = ebm_lm(T_chk - dT_fd, d_chk)
    slope_T = (math.log(qp) - math.log(qm)) / (1.0 / (R_GAS * (T_chk - dT_fd)) - 1.0 / (R_GAS * (T_chk + dT_fd)))
    qdp, _ = ebm_lm(T_chk, d_chk * 1.01)
    qdm, _ = ebm_lm(T_chk, d_chk / 1.01)
    slope_d = -(math.log(qdp) - math.log(qdm)) / math.log(1.01 ** 2)
    Hg_num = N_PYROLITE * (slope_T / slope_d)
    assert abs(Hg_num - Hg_crit_pyrolite) / Hg_crit_pyrolite < 0.002, f"Mismatch at {T_chk},{d_chk}: {Hg_num}"
print("  Numerical EBM Jacobian check: Hg_crit matches scaling identity 1992.7 kJ/mol to <0.2% across all (T, d).")

# 1B. Jensen amplification & ad hoc prescribed grain-size stress tests (2400 km, T_amb = 2449 K)
T_AMB = 2449.0
D_AMB = 1.0e-3
q_A, fac_A = ebm_lm(T_AMB, D_AMB)
q_S, _ = ebm_lm(2291.0, 1.0e-5)  # Fine-grained cold slab (Talavera-Soza 2025 ms. p. 8)

def s24_LLVP_center(qA, qS, qL, Om_S=0.30, Om_L=0.25, w4=1.0):
    q_bar = Om_S * qS + Om_L * qL + (1.0 - Om_S - Om_L) * qA
    c2 = 5.0 * ((qS - qA) * I2(Om_S) - (qL - qA) * I2(1.0 - Om_L))
    c4 = 9.0 * w4 * ((qS - qA) * I4(Om_S) - (qL - qA) * I4(1.0 - Om_L))
    return (c2 + c4) / q_bar

def solve_thermal_cluster(f, target_dvs, d_p, anh_slope=DLNVS_U_DT):
    req = target_dvs / f
    def resid(dT):
        _, fac = ebm_lm(T_AMB + dT, d_p)
        return math.exp(anh_slope * dT) * (fac / fac_A) - 1.0 - req
    dT = brentq(resid, -500.0, 5000.0, xtol=1e-6)
    q_p, _ = ebm_lm(T_AMB + dT, d_p)
    q_L = f * q_p + (1.0 - f) * q_A
    return dT, q_p, q_L

print("\n1B. Purely thermal plume clusters (<dVs/Vs>_LLVP = -1.5%, 2400 km, T_amb=2449 K, T_CMB=3700 K):")
print("  (Rows with T_p > 3700 K exceed Dannberg et al. 2023 T_CMB and are flagged explicitly.)")
print("  Baseline TS25 anharmonic slope (-2.450e-5 K^-1), ambient grain size d_p = 1e-3 m:")
prev_qL = -1.0
for f in [1.00, 0.50, 0.25, 0.15]:
    dT, q_p, q_L = solve_thermal_cluster(f, -0.015, D_AMB, DLNVS_U_DT)
    Tp = T_AMB + dT
    s24_L = s24_LLVP_center(q_A, q_S, q_L, w4=1.0)
    s2_L = s24_LLVP_center(q_A, q_S, q_L, w4=0.0)
    flag = " [> T_CMB=3700 K]" if Tp > T_CMB_REF else ""
    print(f"    d_p=1e-3m, f={f:4.2f}: dT={dT:6.1f} K (T_p={Tp:6.1f} K){flag:17s} | "
          f"q_L*1e3={q_L*1e3:5.2f} ({(q_L/q_A-1)*100:+6.1f}% vs amb) | s=2,4={s24_L*100:+6.1f}%, s=2={s2_L*100:+5.1f}%")
    assert q_L > prev_qL, "Strict Jensen monotonicity violated!"
    assert s24_L > 0.0, "Expected strictly positive s=2,4 LLVP attenuation at d_p=1e-3 m!"
    if f <= 0.50:
        assert s2_L > 0.0, "Expected pure s=2 LLVP attenuation to flip positive for f<=0.50!"
    if f <= 0.25:
        assert Tp > T_CMB_REF, f"Expected T_p > 3700 K at d_p=1e-3 m, f={f}!"
    else:
        assert Tp < T_CMB_REF
    prev_qL = q_L

# Ad hoc externally prescribed coarse-grain stress tests (relaxing Part 1A's thermally controlled growth premise)
print("  Prescribed coarse-grain stress tests (relaxing Part 1A growth premise; TS25 slope, <dVs/Vs>=-1.5%):")
for d_p in [1e-2, 1e-1, 0.3]:
    prev_qL = -1.0
    for f in [1.00, 0.50, 0.25, 0.15]:
        dT, q_p, q_L = solve_thermal_cluster(f, -0.015, d_p, DLNVS_U_DT)
        Tp = T_AMB + dT
        s24_L = s24_LLVP_center(q_A, q_S, q_L, w4=1.0)
        s2_L = s24_LLVP_center(q_A, q_S, q_L, w4=0.0)
        flag = " [> T_CMB=3700 K]" if Tp > T_CMB_REF else ""
        print(f"    d_p={d_p:5.1e}m, f={f:4.2f}: dT={dT:6.1f} K (T_p={Tp:6.1f} K){flag:17s} | "
              f"q_L/q_A={q_L/q_A:5.3f} | s=2,4={s24_L*100:+6.1f}%, s=2={s2_L*100:+6.1f}%")
        assert q_L > prev_qL
        prev_qL = q_L
        if f <= 0.25:
            assert Tp > T_CMB_REF
        if d_p == 1e-2:
            assert q_L > q_A and s24_L > 0.0
        elif d_p == 1e-1:
            if f == 1.00:
                assert -0.095 < s24_L < -0.088  # -9.1% negative anomaly at f=1.00!
            elif f <= 0.50:
                assert q_L > q_A and s24_L > 0.0
        elif d_p == 0.3:
            if f == 1.00:
                assert -0.250 < s24_L < -0.240  # -24.5% (close to observed -23%) at f=1.00!
            elif f <= 0.50:
                assert q_L > q_A and s24_L > 0.0

# Exact sign-crossing thresholds under TS25 slope (for complete transparency)
dp_zero_f1 = 10.0 ** brentq(lambda x: s24_LLVP_center(q_A, q_S, solve_thermal_cluster(1.0, -0.015, 10.0 ** x, DLNVS_U_DT)[2], w4=1.0), -2.0, 0.0)
dp_m23_f1 = 10.0 ** brentq(lambda x: s24_LLVP_center(q_A, q_S, solve_thermal_cluster(1.0, -0.015, 10.0 ** x, DLNVS_U_DT)[2], w4=1.0) + 0.23, -2.0, 0.0)
f_zero_01 = brentq(lambda f: s24_LLVP_center(q_A, q_S, solve_thermal_cluster(f, -0.015, 0.1, DLNVS_U_DT)[2], w4=1.0), 0.5, 1.0)
f_zero_03 = brentq(lambda f: s24_LLVP_center(q_A, q_S, solve_thermal_cluster(f, -0.015, 0.3, DLNVS_U_DT)[2], w4=1.0), 0.25, 1.0)
print(f"  Sign-crossing thresholds (TS25 slope): at f=1.0, s=2,4=0% at d_p={dp_zero_f1:.4f} m ({dp_zero_f1/D_AMB:.1f}x amb) "
      f"and reaches -23% at d_p={dp_m23_f1:.4f} m ({dp_m23_f1/D_AMB:.1f}x amb);")
print(f"    at d_p=0.1 m, s=2,4 crosses 0% at f={f_zero_01:.3f}; at d_p=0.3 m, crosses 0% at f={f_zero_03:.3f}.")
assert 0.059 < dp_zero_f1 < 0.062 and 0.260 < dp_m23_f1 < 0.267
assert 0.860 < f_zero_01 < 0.872 and 0.650 < f_zero_03 < 0.665

# Stress-test 2: Steeper Vilella et al. (2021) anharmonic thermal slope (-5.0e-5 K^-1)
print("  Steeper Vilella (2021) anharmonic slope (-5.0e-5 K^-1), <dVs/Vs>_LLVP = -1.5%:")
for d_p in [1e-3, 1e-2, 1e-1, 0.3]:
    prev_qL = -1.0
    for f in [1.00, 0.50, 0.25, 0.15]:
        dT, q_p, q_L = solve_thermal_cluster(f, -0.015, d_p, -5.0e-5)
        Tp = T_AMB + dT
        s24_L = s24_LLVP_center(q_A, q_S, q_L, w4=1.0)
        flag = " [> T_CMB=3700 K]" if Tp > T_CMB_REF else ""
        print(f"    Vilella d_p={d_p:5.1e}m, f={f:4.2f}: dT={dT:6.1f} K (T_p={Tp:6.1f} K){flag:17s} | "
              f"q_L/q_A={q_L/q_A:5.3f} | s=2,4={s24_L*100:+6.1f}%")
        assert q_L > prev_qL
        prev_qL = q_L
        if f == 0.15:
            assert Tp > T_CMB_REF
        if d_p in (1e-3, 1e-2):
            assert s24_L > 0.0
        else:
            if f == 1.00:
                assert s24_L < -0.30
            elif f <= 0.25:
                assert s24_L > 0.0

# Convention invariance check (Jackson 2019 vs unit-area Gaussian vs zero Debye peak)
q_j19, _ = ebm_lm(2779.0, 1e-3, gauss_half=False, include_peak=True)
q_gh, _ = ebm_lm(2779.0, 1e-3, gauss_half=True, include_peak=True)
q_np, _ = ebm_lm(2779.0, 1e-3, gauss_half=False, include_peak=False)
print(f"  Debye-peak convention check (2779 K, 1e-3 m): gauss_half diff={abs(q_j19-q_gh)/q_j19*100:.2f}%, no-peak diff={abs(q_j19-q_np)/q_j19*100:.2f}% (<2.5%)")
assert abs(q_j19 - q_gh) / q_j19 < 0.01 and abs(q_j19 - q_np) / q_j19 < 0.025


# ==============================================================================
# THEOREM 2: EXACT s=2,4 SLAB-BELT IDENTITY & CONDITIONAL f_coarse BOUNDS
# ==============================================================================
print("\n" + "=" * 84)
print("THEOREM 2: s=2,4 SLAB-BELT IDENTITY & CONDITIONAL f_coarse FLOOR BY DEPTH/ASSUMPTION")
print("=" * 84)

# 2A. Exact closed-form identity: f_S^{(2,4)}(x=+-1) = (7/8) * Om_S * (1 - Om_S^2) * (1 - 9 * Om_S^2)
xs = np.linspace(0.0, 1.0, 2001)
print("2A. Pure circum-Pacific slab belt (q_L = q_A, unweighted s=2,4, w4=1.0):")
for Om_S in [0.15, 0.25, 1.0 / 3.0, 0.35, 0.45, 0.50, 0.55]:
    f_analytic_1 = (7.0 / 8.0) * Om_S * (1.0 - Om_S ** 2) * (1.0 - 9.0 * Om_S ** 2)
    f_map = 5.0 * I2(Om_S) * eval_legendre(2, xs) + 9.0 * I4(Om_S) * eval_legendre(4, xs)
    assert abs(f_map[-1] - f_analytic_1) < 1e-14
    ratio_mm = abs(f_map.min()) / f_map.max()
    print(f"  Om_S={Om_S:.4f}: f_S(LLVP x=1)={f_map[-1]:+.5f}, max={f_map.max():+.4f}, min={f_map.min():+.4f}, |min|/max={ratio_mm:.3f}")
    if Om_S < 1.0 / 3.0 - 1e-9:
        assert f_map[-1] > 0.0
    if Om_S <= 0.45:
        assert ratio_mm <= 0.821
    assert ratio_mm < 1.043

# 2B. Conditional 2x2 inversion by depth, damping correction, w4 weighting, and q_coarse/q_A
def invert_axisym_fmin(obs_L, obs_S, Om_S, Om_L=0.25, w4=1.0):
    fS_1 = 5.0 * I2(Om_S) * 1.0 + 9.0 * w4 * I4(Om_S) * 1.0
    fL_1 = -5.0 * I2(1.0 - Om_L) * 1.0 - 9.0 * w4 * I4(1.0 - Om_L) * 1.0
    fS_0 = 5.0 * I2(Om_S) * (-0.5) + 9.0 * w4 * I4(Om_S) * 0.375
    fL_0 = -5.0 * I2(1.0 - Om_L) * (-0.5) - 9.0 * w4 * I4(1.0 - Om_L) * 0.375
    dS_b, dL_b = np.linalg.solve([[fS_1, fL_1], [fS_0, fL_0]], [obs_L, obs_S])
    qA_b = 1.0 - Om_S * dS_b - Om_L * dL_b
    qS_qA = 1.0 + dS_b / qA_b
    qL_qA = 1.0 + dL_b / qA_b
    return qS_qA, qL_qA, 1.0 - qL_qA

# Undamped targets using Talavera-Soza et al. (2025) Extended Data Fig. 7 recovery ratios:
#   2400 km (panel c): LLVP 0.71/1.37 = 0.5182 -> -0.23/0.5182 = -0.4438; slab 0.65/0.77 = 0.8442 -> +0.22/0.8442 = +0.2606
#   1500 km (panel b): LLVP 0.41/0.85 = 0.4824 -> -0.39/0.4824 = -0.8085; slab 0.28/0.62 = 0.4516 -> +0.29/0.4516 = +0.6421
obs_L_2400_und = -0.23 / (0.71 / 1.37)
obs_S_2400_und = +0.22 / (0.65 / 0.77)
obs_L_1500_und = -0.39 / (0.41 / 0.85)
obs_S_1500_und = +0.29 / (0.28 / 0.62)

print("\n2B. Conditional lower bound f_coarse > 1 - q_L/q_A (axisymmetric 3-region, Om_L=0.25, Om_S in [0.20, 0.35]):")
cases_2B = [
    ("2400 km damped (-23%/+22%)",        -0.23,          +0.22,          (0.195, 0.235), (0.090, 0.155)),
    ("2400 km recovery-corr (-44.4/+26.1)", obs_L_2400_und, obs_S_2400_und, (0.365, 0.400), (0.335, 0.375)),
    ("1500 km damped (-39%/+29%)",        -0.39,          +0.29,          (0.330, 0.370), (0.250, 0.305)),
    ("1500 km recovery-corr (-80.9/+64.2)", obs_L_1500_und, obs_S_1500_und, (0.720, 0.775), (0.555, 0.655)),
]
f24_ax_w05 = None
for lbl, oL, oS, rng_w1, rng_w05 in cases_2B:
    f_w1 = [invert_axisym_fmin(oL, oS, os, 0.25, 1.0)[2] for os in (0.20, 0.25, 0.30, 0.35)]
    q_w1 = [invert_axisym_fmin(oL, oS, os, 0.25, 1.0)[1] for os in (0.20, 0.25, 0.30, 0.35)]
    f_w05 = [invert_axisym_fmin(oL, oS, os, 0.25, 0.5)[2] for os in (0.20, 0.25, 0.30, 0.35)]
    if "2400 km damped" in lbl:
        f24_ax_w05 = (min(f_w05), max(f_w05))
    assert rng_w1[0] < min(f_w1) and max(f_w1) < rng_w1[1]
    assert rng_w05[0] < min(f_w05) and max(f_w05) < rng_w05[1]
    print(f"  {lbl:37s} | w4=1.0: qL/qA=[{min(q_w1):.3f},{max(q_w1):.3f}], f(qc=0)=[{min(f_w1):.3f},{max(f_w1):.3f}], "
          f"f(qc=0.3)=[{min(f_w1)/0.7:.3f},{max(f_w1)/0.7:.3f}]")
    print(f"  {'':37s} | w4=0.5: f(qc=0)=[{min(f_w05):.3f},{max(f_w05):.3f}], "
          f"f(qc=0.3)=[{min(f_w05)/0.7:.3f},{max(f_w05)/0.7:.3f}]")

# 2C. Non-axisymmetric Earth-like 3-region geometry check for BOTH w4=1.0 and w4=0.5
n_th, n_ph = 180, 360
mu_g, w_mu = np.polynomial.legendre.leggauss(n_th)
th_g = np.arccos(mu_g)
lat_g = 0.5 * math.pi - th_g
lon_g = np.linspace(-math.pi, math.pi, n_ph, endpoint=False)
TH, PH = np.meshgrid(th_g, lon_g, indexing="ij")
LAT, LON = np.meshgrid(lat_g, lon_g, indexing="ij")
W2D = np.outer(w_mu, np.full(n_ph, 2.0 * math.pi / n_ph)) / (4.0 * math.pi)
X = np.sin(TH) * np.cos(PH)
Y = np.sin(TH) * np.sin(PH)
Z = np.cos(TH)

def wrap_dlon(a, b):
    return np.arctan2(np.sin(a - b), np.cos(a - b))

in_af = ((LAT - math.radians(-10.0)) / math.radians(44.0)) ** 2 + (wrap_dlon(LON, math.radians(15.0)) / math.radians(32.0)) ** 2 <= 1.0
in_pa = ((LAT - math.radians(-5.0)) / math.radians(32.0)) ** 2 + (wrap_dlon(LON, math.radians(-165.0)) / math.radians(52.0)) ** 2 <= 1.0
llvp_earth = (in_af | in_pa).astype(float)
Om_L_earth = float(np.sum(llvp_earth * W2D))
nx = math.cos(math.radians(-7.0)) * math.cos(math.radians(15.0))
ny = math.cos(math.radians(-7.0)) * math.sin(math.radians(15.0))
nz = math.sin(math.radians(-7.0))
dot_n = X * nx + Y * ny + Z * nz

def proj_s24_2d(field, w4=1.0):
    out = np.zeros_like(field, dtype=complex)
    for s, wt in ((2, 1.0), (4, w4)):
        for t in range(-s, s + 1):
            Yst = sph_harm_y(s, t, TH, PH)
            c_st = np.sum(field * np.conj(Yst) * W2D) * (4.0 * math.pi)
            out += wt * c_st * Yst
    return np.real(out)

print(f"\n2C. Non-axisymmetric Earth-like 3-region geometry check (Omega_L = {Om_L_earth:.3f}):")
earth_f24_w05 = []
for w4 in (1.0, 0.5):
    fL_earth = proj_s24_2d(llvp_earth, w4=w4)
    print(f"  Weighting w4 = {w4:.1f}:")
    for Om_S_t in (0.25, 0.30, 0.35):
        slab_e = ((np.abs(dot_n) <= Om_S_t) & (~(in_af | in_pa))).astype(float)
        Om_S_a = float(np.sum(slab_e * W2D))
        fS_earth = proj_s24_2d(slab_e, w4=w4)
        mm_pure_slab = abs(fS_earth.min()) / fS_earth.max()
        assert mm_pure_slab < 1.043
        if w4 == 1.0:
            assert mm_pure_slab < 0.81
        res = {}
        for tag, oL, oS in (("2400d", -0.23, 0.22), ("2400u", obs_L_2400_und, obs_S_2400_und), ("1500d", -0.39, 0.29)):
            sol = root(lambda p: [(p[0] * fS_earth + p[1] * fL_earth).min() - oL, (p[0] * fS_earth + p[1] * fL_earth).max() - oS], [0.5, -0.5])
            dS, dL = sol.x
            qA = 1.0 - Om_S_a * dS - Om_L_earth * dL
            res[tag] = -dL / qA
        if w4 == 1.0:
            assert 0.165 < res["2400d"] < 0.195 and res["2400u"] > 0.385 and res["1500d"] > 0.335
        else:
            earth_f24_w05.append(res["2400d"])
            assert 0.075 < res["2400d"] < 0.125 and res["2400u"] > 0.360 and res["1500d"] > 0.260
        print(f"    Om_S={Om_S_a:.3f}: pure-slab |min|/max={mm_pure_slab:.3f} | "
              f"2400d={res['2400d']:.3f}(qc0.3:{res['2400d']/0.7:.3f}) | "
              f"2400u={res['2400u']:.3f}(qc0.3:{res['2400u']/0.7:.3f}) | "
              f"1500d={res['1500d']:.3f}(qc0.3:{res['1500d']/0.7:.3f})")

# 2D. Conduit area comparison (explicitly verifying overlap at 2400 km damped, w4=0.5)
f_2800_lo, f_2800_hi = plume_fill(9, 200.0, 3571.0), plume_fill(9, 300.0, 3571.0)
f_2400_lo, f_2400_hi = plume_fill(9, 200.0, 3971.0), plume_fill(9, 300.0, 3971.0)
f_1500_lo, f_1500_hi = plume_fill(9, 200.0, 4871.0), plume_fill(9, 300.0, 4871.0)
print(f"\n2D. Conduit area comparison (Davaille & Romanowicz 2020, N=9/LLVP, r_p=200-300 km):")
print(f"  f_plume: 2800 km = {f_2800_lo:.3f}-{f_2800_hi:.3f} | 2400 km = {f_2400_lo:.3f}-{f_2400_hi:.3f} | 1500 km = {f_1500_lo:.3f}-{f_1500_hi:.3f}")
print(f"  2400 km damped w4=0.5 floor ({f24_ax_w05[0]:.3f}-{f24_ax_w05[1]:.3f} axisym; {min(earth_f24_w05):.3f}-{max(earth_f24_w05):.3f} Earth-like) "
      f"OVERLAPS f_plume(2400 km) = {f_2400_lo:.3f}-{f_2400_hi:.3f}!")
assert f24_ax_w05[0] < f_2400_hi and min(earth_f24_w05) < f_2400_hi  # Explicitly verifies overlap!


# ==============================================================================
# THEOREM 3: CONDITIONAL BASAL FILLING-FRACTION, B_b & AN-RICHARDS AUDIT
# ==============================================================================
print("\n" + "=" * 84)
print("THEOREM 3: CONDITIONAL BASAL FILLING FRACTION (0-300 km), B_b & AN-RICHARDS AUDIT")
print("=" * 84)

W_300 = W_height_range(0, 300)
W_200 = W_height_range(0, 200)
W_150 = W_height_range(0, 150)
W_100 = W_height_range(0, 100)
W_1000_2000 = W_depth_range(1000, 2000)
W_0_2591 = W_depth_range(0, 2591)

print("3A. Exact PREM radial multipole weights W = int (rho(r)/r) dr:")
print(f"  W(0-300 km above CMB) = {W_300:.2f}, W(0-200) = {W_200:.2f}, W(0-150) = {W_150:.2f}, W(0-100) = {W_100:.2f} kg/m^3")
print(f"  Overlying mantle W(0-2591 km depth) = {W_0_2591:.2f} kg/m^3 ({W_0_2591/W_300:.2f}x bottom 300 km)")
print(f"  Mid-mantle W(1000-2000 km) = {W_1000_2000:.2f} kg/m^3 ({W_1000_2000/W_0_2591*100:.1f}% of overlying weight)")

def fb_bound(hb_km, drho_c, dT_b=500.0, dT_up=0.0, dT_inter=0.0, drho_300=DRHO_300_MEAN, alpha_t=ALPHA_TH):
    Wh = W_height_range(0, hb_km)
    Wup = W_height_range(hb_km, 300) if hb_km < 300 else 0.0
    num = (W_300 / Wh) * drho_300 + (Wup / Wh) * alpha_t * dT_up + alpha_t * dT_inter
    den = drho_c - alpha_t * (dT_b - dT_inter)
    return num / den

print("\n3B. Conditional basal filling fraction f_b(h_b, drho_c/rho, dT_b, dT_up, dT_inter)")
print("    (Geodynamic/numerical-model contrasts: 2-2.8% Vilella21/Li14 filter; ~2-4% Richards23):")
for drho_c, lbl in [
    (0.020, "2.0% (model low)"),
    (0.028, "2.8% (Vilella21/Li14)"),
    (0.035, "3.5% (Richards23 mid)"),
    (0.040, "4.0% (Richards23 hi)"),
]:
    vals_cons = [fb_bound(h, drho_c, 500.0, 0.0, 0.0, DRHO_300_MEAN) for h in (300, 200, 150, 100)]
    vals_1sig = [fb_bound(h, drho_c, 500.0, 0.0, 0.0, DRHO_300_LOW) for h in (300, 200, 150, 100)]
    vals_strat = [fb_bound(h, drho_c, 500.0, 400.0, 200.0, DRHO_300_MEAN) for h in (300, 200, 150, 100)]
    print(f"  {lbl:22s} | no-penalty: h=300:{vals_cons[0]:.2f}, 200:{vals_cons[1]:.2f}(1s:{vals_1sig[1]:.2f}), 150:{vals_cons[2]:.2f}, 100:{vals_cons[3]:.2f}(1s:{vals_1sig[3]:.2f})")
    print(f"  {'':22s} | stratified: h=300:{vals_strat[0]:.2f}, 200:{vals_strat[1]:.2f}, 150:{vals_strat[2]:.2f}, 100:{vals_strat[3]:.2f}")

# Verify key conditional bounds reported in headline & table (both 4.0% and 2.8% and 2.0%)
assert 0.225 < fb_bound(200, 0.040, 500.0, 0.0, 0.0) < 0.240   # 0.23
assert 0.455 < fb_bound(100, 0.040, 500.0, 0.0, 0.0) < 0.470   # 0.46
assert 0.335 < fb_bound(200, 0.040, 500.0, 400.0, 200.0) < 0.350  # 0.34
assert 0.710 < fb_bound(100, 0.040, 500.0, 400.0, 200.0) < 0.730  # 0.72
assert 0.355 < fb_bound(200, 0.028, 500.0, 0.0, 0.0) < 0.365   # 0.36
assert 0.700 < fb_bound(100, 0.028, 500.0, 0.0, 0.0) < 0.715   # 0.71
assert 0.495 < fb_bound(200, 0.028, 500.0, 400.0, 200.0) < 0.510  # 0.50
assert fb_bound(100, 0.028, 500.0, 400.0, 200.0) > 1.00        # 1.07 (infeasible at 2.8%)
assert fb_bound(100, 0.020, 500.0, 0.0, 0.0) > 1.00            # 1.10 (infeasible at 2.0%)

# Temperature sensitivity for dT_b = 300 K and 800 K (no thermal penalty, +5.5 permil)
print("  Basal temperature sensitivity (no thermal penalty, +5.5 permil, h_b = 200 / 100 km):")
for dT_b in (300.0, 800.0):
    f28_200, f28_100 = fb_bound(200, 0.028, dT_b), fb_bound(100, 0.028, dT_b)
    f40_200, f40_100 = fb_bound(200, 0.040, dT_b), fb_bound(100, 0.040, dT_b)
    print(f"    dT_b={dT_b:.0f} K: 2.8% -> {f28_200:.2f}-{f28_100:.2f} | 4.0% -> {f40_200:.2f}-{f40_100:.2f}")

# 3C. Local basal buoyancy number B_b >= 1 + <drho/rho>_hb / (f_b * alpha * dT_b)
print("\n3C. Required local basal buoyancy number B_b (h_b = 200 km, <drho/rho>_200 = +0.81%):")
drho_200 = (W_300 / W_200) * DRHO_300_MEAN
for dT_b in (500.0, 800.0):
    aDT = ALPHA_TH * dT_b
    Bs = [1.0 + drho_200 / (fb * aDT) for fb in (1.0, 0.5, 0.3, 0.2)]
    print(f"  dT_b={dT_b:3.0f} K: f_b=1.0:{Bs[0]:.2f}, f_b=0.5:{Bs[1]:.2f}, f_b=0.3:{Bs[2]:.2f}, f_b=0.2:{Bs[3]:.2f}")
    assert Bs[2] > 4.0 and Bs[3] > 5.5

# 3D. An et al. (2026) vs. Richards et al. (2023) multipole reconciliation audit
C22_028 = cap_Y22_coeff(0.28)
q_base_an = W_300 * C22_028 * DRHO_300_MEAN
q_above_an = Q22_MANTLE_OBS - q_base_an
q_above_gtr = q_above_an * (1.0 - W_1000_2000 / W_0_2591)
drho_gtr_hydro = (Q22_MANTLE_OBS - q_above_gtr) / (W_300 * C22_028)
drho_gtr_flat = (Q22_TOTAL_OBS - q_above_gtr) / (W_300 * C22_028)
q22_cmb_dep300 = Delta_rho_cmb * (-300.0 / (A_F * 4.0 * math.sqrt(15.0 / (32.0 * math.pi))))
drho_gtr_dep300 = ((Q22_TOTAL_OBS - q22_cmb_dep300) - q_above_gtr) / (W_300 * C22_028)

print(f"\n3D. An et al. (2026) vs. Richards et al. (2023) multipole reconciliation audit (Omega_L = 0.28, C22 = {C22_028:.4f}):")
print(f"  Baseline An et al. (2026):      q_base = +{q_base_an:.2f}, implied q_above = {q_above_an:.2f} kg/m^3 -> +5.50 permil")
print(f"  + R_rho(1000-2000)=0 (+600m):   q_base = +{Q22_MANTLE_OBS - q_above_gtr:.2f} kg/m^3 -> +{drho_gtr_hydro*1e3:.2f} permil")
print(f"      h_b=200 km: 2.8% => {fb_bound(200, 0.028, 500, 0, 0, drho_gtr_hydro):.2f}/{fb_bound(200, 0.028, 500, 400, 200, drho_gtr_hydro):.2f} (0/strat) | "
      f"4.0% => {fb_bound(200, 0.040, 500, 0, 0, drho_gtr_hydro):.2f}/{fb_bound(200, 0.040, 500, 400, 200, drho_gtr_hydro):.2f}")
print(f"      h_b=100 km: 2.8% => {fb_bound(100, 0.028, 500, 0, 0, drho_gtr_hydro):.2f}/{fb_bound(100, 0.028, 500, 400, 200, drho_gtr_hydro):.2f} (0/strat) | "
      f"4.0% => {fb_bound(100, 0.040, 500, 0, 0, drho_gtr_hydro):.2f}/{fb_bound(100, 0.040, 500, 400, 200, drho_gtr_hydro):.2f}")
print(f"  + R_rho(1000-2000)=0 (flat 0m): q_base = +{Q22_TOTAL_OBS - q_above_gtr:.2f} kg/m^3 -> +{drho_gtr_flat*1e3:.2f} permil "
      f"(h_b=200 km, 2.8%: {fb_bound(200, 0.028, 500, 0, 0, drho_gtr_flat):.2f}/{fb_bound(200, 0.028, 500, 400, 200, drho_gtr_flat):.2f}; "
      f"4.0%: {fb_bound(200, 0.040, 500, 0, 0, drho_gtr_flat):.2f}/{fb_bound(200, 0.040, 500, 400, 200, drho_gtr_flat):.2f})")
print(f"  + R_rho(1000-2000)=0 (-300m, q_CMB={q22_cmb_dep300:+.2f}): q_base = +{Q22_TOTAL_OBS - q22_cmb_dep300 - q_above_gtr:.2f} kg/m^3 -> +{drho_gtr_dep300*1e3:.2f} permil")
assert 3.5e-3 < drho_gtr_hydro < 3.8e-3
assert 4.7e-3 < drho_gtr_flat < 5.1e-3
assert 5.3e-3 < drho_gtr_dep300 < 5.8e-3
assert 0.15 < fb_bound(200, 0.040, 500, 0, 0, drho_gtr_hydro) < 0.17
assert 0.23 < fb_bound(200, 0.028, 500, 0, 0, drho_gtr_hydro) < 0.25

# 3E. Mass-balance cross-check against Richards et al. (2023) 3-6e22 kg primordial reservoir
V_200_025 = (4.0 * math.pi / 3.0) * ((A_F + 200e3) ** 3 - A_F ** 3) * 0.25
V_200_030 = (4.0 * math.pi / 3.0) * ((A_F + 200e3) ** 3 - A_F ** 3) * 0.30
rho_bar_200, _ = quad(lambda r: prem_rho(r) * r * r, A_F, A_F + 200e3)
rho_bar_200 /= ((A_F + 200e3) ** 3 - A_F ** 3) / 3.0
M_200_025 = V_200_025 * rho_bar_200
M_200_030 = V_200_030 * rho_bar_200
print(f"\n3E. Mass check (h_b=200 km, mean PREM rho={rho_bar_200:.0f} kg/m^3): "
      f"M(f_b=1, Om_L=0.25)={M_200_025:.2e} kg (f_b >= {3e22/M_200_025:.2f} for 3e22 kg), "
      f"M(Om_L=0.30)={M_200_030:.2e} kg (f_b >= {3e22/M_200_030:.2f})")
assert 3e22 / M_200_030 > 0.55


# ==============================================================================
# THEOREM 4: EXTREMAL l=2 SPECTRAL ALIASING & THERMODYNAMIC CMB-TEMP FLOOR
# ==============================================================================
print("\n" + "=" * 84)
print("THEOREM 4: EXTREMAL l=2 SPECTRAL AMPLIFICATION & THERMODYNAMIC CMB CEILING")
print("=" * 84)

print(f"4A. Davaille & Romanowicz (2020) N=9 plumes/LLVP (r_p=200-300 km):")
print(f"  At 2800 km (r=3571 km): f_plume = {f_2800_lo:.3f} - {f_2800_hi:.3f}")
print(f"  At 2400 km (r=3971 km): f_plume = {f_2400_lo:.3f} - {f_2400_hi:.3f}")
print(f"  At 1500 km (r=4871 km): f_plume = {f_1500_lo:.3f} - {f_1500_hi:.3f}")

def M_min_extremal(f, Om_L=0.25):
    return (1.0 / f) * ((1.0 - Om_L) * (2.0 - Om_L)) / ((1.0 - f * Om_L) * (2.0 - f * Om_L))

M_ext_lo = M_min_extremal(f_2400_hi, 0.25)
M_ext_hi = M_min_extremal(f_2400_lo, 0.25)
print(f"\n4B. Geometry-independent extremal l=2 amplitude boost M_min(f, Om_L=0.25):")
print(f"  For f = {f_2400_lo:.3f} - {f_2400_hi:.3f}: M_min = {M_ext_lo:.2f}x - {M_ext_hi:.2f}x")

beta_cap = math.acos(0.75)  # Om_L = 0.25
cap_f = (np.abs(X) >= math.cos(beta_cap)).astype(float)

def sh_even_power(field, ls=(2, 4, 6, 8, 10, 12)):
    pw = {}
    for l in ls:
        s2 = 0.0
        for m in range(-l, l + 1):
            Ylm = sph_harm_y(l, m, TH, PH)
            clm = np.sum(field * np.conj(Ylm) * W2D) * (4.0 * math.pi)
            s2 += abs(clm) ** 2
        pw[l] = s2 / (4.0 * math.pi)
    return pw

pw_cap = sh_even_power(cap_f)
e2_frac_cap = pw_cap[2] / sum(pw_cap.values())
print(f"  Continuous cap (Om_L=0.25): l=2 RMS={math.sqrt(pw_cap[2]):.4f}, E_2/sum(E_2..12)={e2_frac_cap:.3f}")
for r_p_km in (200.0, 300.0):
    ang_p = r_p_km / 3971.0
    ring_ang = math.radians(24.0)
    pl_f = np.zeros_like(X)
    for sgn in (+1.0, -1.0):
        centers = [(sgn, 0.0, 0.0)] + [
            (sgn * math.cos(ring_ang), math.sin(ring_ang) * math.cos(2 * math.pi * k / 8), math.sin(ring_ang) * math.sin(2 * math.pi * k / 8))
            for k in range(8)
        ]
        for cx, cy, cz in centers:
            pl_f = np.maximum(pl_f, (X * cx + Y * cy + Z * cz >= math.cos(ang_p)).astype(float))
    f_eff = float(np.sum(pl_f * W2D)) / 0.25
    pw_pl = sh_even_power(pl_f)
    boost = math.sqrt(pw_cap[2] / pw_pl[2])
    m_bound = M_min_extremal(f_eff, 0.25)
    e2_frac_pl = pw_pl[2] / sum(pw_pl.values())
    print(f"  9 plumes/cap (r_p={r_p_km:.0f} km, f={f_eff:.3f}): boost={boost:.2f}x >= M_min={m_bound:.2f}x, E_2/sum(E_2..12)={e2_frac_pl:.3f}")
    assert boost >= m_bound - 1e-6
    assert e2_frac_pl < 0.55 and e2_frac_cap > 0.75

# 4C. Thermodynamic CMB-temperature ceiling on purely thermal filling fraction f_therm_min at 2400 km
print("\n4C. Thermodynamic CMB-temperature ceiling (2400 km, T_amb = 2449 K, d = 1e-3 m):")
print(f"    Reference sparse conduit range at 2400 km: f_plume = {f_2400_lo:.3f}-{f_2400_hi:.3f} (M_min at upper end = {M_ext_lo:.2f}x)")
for T_cmb in (T_CMB_REF, T_CMB_HIGH):
    dT_max = T_cmb - T_AMB
    dvs_ts25 = abs(math.exp(DLNVS_U_DT * dT_max) * (ebm_lm(T_cmb, D_AMB)[1] / fac_A) - 1.0)
    dvs_vil = abs(math.exp(-5.0e-5 * dT_max) * (ebm_lm(T_cmb, D_AMB)[1] / fac_A) - 1.0)
    f_ext_10_ts = brentq(lambda f: M_min_extremal(f, 0.25) - dvs_ts25 / 0.010, 1e-4, 1.0)
    f_ext_15_ts = brentq(lambda f: M_min_extremal(f, 0.25) - dvs_ts25 / 0.015, 1e-4, 1.0)
    f_ext_10_vi = brentq(lambda f: M_min_extremal(f, 0.25) - dvs_vil / 0.010, 1e-4, 1.0)
    f_ext_15_vi = brentq(lambda f: M_min_extremal(f, 0.25) - dvs_vil / 0.015, 1e-4, 1.0)
    acap_crit_ts = dvs_ts25 / M_ext_lo
    acap_crit_vi = dvs_vil / M_ext_lo
    print(f"  T_CMB={T_cmb:.0f} K (dT_max={dT_max:.0f} K): max|dVs/Vs|={dvs_ts25*100:.2f}% (TS25) / {dvs_vil*100:.2f}% (Vilella+EBM)")
    print(f"    |A_cap|=1.0%: extremal f >= {f_ext_10_ts:.3f} (unif {0.010/dvs_ts25:.3f}) [Vilella+EBM: {f_ext_10_vi:.3f} / {0.010/dvs_vil:.3f}]")
    print(f"    |A_cap|=1.5%: extremal f >= {f_ext_15_ts:.3f} (unif {0.015/dvs_ts25:.3f}) [Vilella+EBM: {f_ext_15_vi:.3f} / {0.015/dvs_vil:.3f}]")
    print(f"    Critical |A_cap| to exceed f_plume_hi={f_2400_hi:.3f}: {acap_crit_ts*100:.2f}% (TS25) / {acap_crit_vi*100:.2f}% (Vilella+EBM)")
    if T_cmb == T_CMB_REF:
        # TS25 slope at 3700 K: EXCLUDES full conduit range 0.046-0.103 at both |A_cap|=1.0% and 1.5%
        assert f_ext_10_ts > f_2400_hi and 0.134 < f_ext_10_ts < 0.138
        assert f_ext_15_ts > 0.20 and 0.207 < f_ext_15_ts < 0.211
        assert acap_crit_ts < 0.010
        # Vilella+EBM slope at 3700 K: 0.084 lies INSIDE 0.046-0.103 at |A_cap|=1.0% (NOT excluded by T_CMB alone)
        assert f_2400_lo < f_ext_10_vi < f_2400_hi and 0.082 < f_ext_10_vi < 0.086
        assert f_ext_15_vi > f_2400_hi and 0.126 < f_ext_15_vi < 0.130
        assert 0.010 < acap_crit_vi < 0.015
        print(f"    Scope verdict (3700 K, |A_cap|=1.0%): TS25 ({f_ext_10_ts:.3f} > {f_2400_hi:.3f}) EXCLUDES sparse conduits; "
              f"Vilella+EBM ({f_ext_10_vi:.3f} in [{f_2400_lo:.3f}, {f_2400_hi:.3f}]) does NOT exclude by T_CMB alone.")
    else:
        # TS25 slope at 4200 K: 0.087 lies INSIDE 0.046-0.103 at |A_cap|=1.0% (NOT excluded by T_CMB alone)
        assert f_2400_lo < f_ext_10_ts < f_2400_hi and 0.085 < f_ext_10_ts < 0.089
        assert f_ext_15_ts > f_2400_hi and 0.131 < f_ext_15_ts < 0.135
        assert 0.010 < acap_crit_ts < 0.015
        # Vilella+EBM slope at 4200 K: inside 0.046-0.103 at BOTH |A_cap|=1.0% (0.057) and 1.5% (0.086)
        assert f_2400_lo < f_ext_10_vi < f_2400_hi and 0.055 < f_ext_10_vi < 0.059
        assert f_2400_lo < f_ext_15_vi < f_2400_hi and 0.084 < f_ext_15_vi < 0.088
        assert acap_crit_vi > 0.015
        print(f"    Scope verdict (4200 K, |A_cap|=1.0%): BOTH TS25 ({f_ext_10_ts:.3f}) and Vilella+EBM ({f_ext_10_vi:.3f}) "
              f"lie INSIDE [{f_2400_lo:.3f}, {f_2400_hi:.3f}] (NOT excluded by T_CMB alone).")

# 4D. Advective heat-flux check (Koppers et al. 2021 p. 5 & Dannberg et al. 2023)
Q_plumes_18_surf = 18.0 * 1000.0 * (1250.0 / 3.0e-5) / 1.0e12  # TW (surface-calibrated alpha_UM=3e-5)
Q_plumes_18_lm = 18.0 * 1000.0 * (1250.0 / ALPHA_TH) / 1.0e12  # TW (lower-mantle alpha=1.1e-5)
print(f"\n4D. Plume advective heat-flux sanity check (18 plumes x 1000 kg/s): "
      f"{Q_plumes_18_surf:.2f} TW (surface alpha) to {Q_plumes_18_lm:.2f} TW (CMB alpha) vs Q_CMB = 5-17 TW (does NOT by itself exclude 18 plumes).")
assert Q_plumes_18_lm < 5.0

elapsed = time.perf_counter() - t0
print("\n" + "=" * 84)
print(f"ALL BENCHMARKS AND THEOREMS 1-4 PASSED CLEANLY in {elapsed:.2f} s.")
print("=" * 84)
