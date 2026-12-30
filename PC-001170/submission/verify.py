#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-1170 (PC-001170), Issue #11645 Round-2 revision:
Existence and origin of stable stratification at the top of Earth's outer core.

Reproduces and asserts every quantitative result in SOLUTION.md and CHANGES.md using
only Python 3 stdlib, numpy, and scipy (fully offline, deterministic, < 5 min).

All physical constants and published benchmarks are taken strictly from opened
primary sources cited in SOLUTION.md:
  - Davies et al. (2015), Nat. Geosci. 8, 678-685 (Table 1, Eqs. 1-2, Fig. 2)
  - Pozzo et al. (2012), Nature 485, 355-358 (arXiv:1203.4970)
  - Zhang et al. (2022), PNAS 119, e2119001119 (PMC8740763)
  - Irving, Cottaar & Lekic (2018), Sci. Adv. 4, eaar2538 (PMC6021139)
  - Yokoo et al. (2022), Nat. Commun. 13, 644 (PMC8813981)
  - Crepisson et al. (2026), Nat. Commun. 17, 8527 (PMC13482581 / arXiv:2511.20144)
  - Knibbe & Van Hoolst (2021), arXiv:2105.07651
  - Greenwood, Davies & Mound (2021), PEPI 318, 106763
  - Gastine, Aubert & Fournier (2020), GJI 222, 1433-1448 (arXiv:1910.05102)
  - Hardy, Livermore & Niesen (2020), arXiv:1912.02213
  - Monville et al. (2019), GJI 219, S195-S218 (arXiv:1902.08523)
  - Brown, Garaud & Stellmach (2013), ApJ 768, 34 (arXiv:1212.1688)
  - Sengupta & Garaud (2018), ApJ 862, 136 (arXiv:1804.04258)
  - Harrington & Garaud (2019), ApJL 870, L5 (arXiv:1812.04687)
  - Fraser, Reifenstein & Garaud (2024), ApJ 964, 184 (arXiv:2302.11610)
  - Triana et al. (2022), Surv. Geophys. 43, 107-148 (PMC9050808)
  - Nicolas & Buffett (2023), GJI 233, 1961-1973 (github.com/qnicolas/macwaves)
  - Seuren et al. (2025), GJI (arXiv:2510.23361, Eqs. 14, 20-25, 36-38,
    40-41, 50-51, Table 1, Secs. 4.2 & 5, App. A-B, Figs. 12 & A1a)
"""

import time
import math
import numpy as np
from scipy.linalg import eig, eigh, eigvals
from scipy.linalg.lapack import zgbtrf, zgbtrs
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import eigs, LinearOperator
from scipy.special import ive, kve
from scipy.optimize import brentq, minimize, minimize_scalar
from numpy.polynomial.legendre import legval, legder

t0 = time.perf_counter()

# =============================================================================
# SHARED PHYSICAL CONSTANTS (Davies 2015 Table 1; Seuren 2025 Table 1 & App. A)
# =============================================================================
R_CMB   = 3.480e6        # m, CMB radius
R_ICB   = 1.221e6        # m, ICB radius
R_EARTH = 6.371e6        # m, Earth surface radius
OMEGA   = 7.292115e-5    # rad/s, Earth sidereal rotation rate
G_CMB   = 10.682         # m/s^2, PREM CMB gravity
RHO_CMB = 9903.0         # kg/m^3, PREM CMB density
RHO_AVG = 1.0e4          # kg/m^3, Seuren et al. (2025) mean outer-core density
MU0     = 4.0 * np.pi * 1.0e-7  # H/m
C_MCR   = 7.123e37       # kg m^2, mantle+crust moment of inertia (Seuren App. A)
SEC_YR  = 365.25 * 86400.0
VP_PREM = 8064.8         # m/s, PREM CMB P-wave speed
VP_EPOC = 8000.0         # m/s, EPOC-Vinet CMB P-wave speed (Irving et al. 2018)


def cheb_diff(N):
    """Chebyshev-Gauss-Lobatto nodes x in [-1, 1] (x[0]=+1, x[N]=-1) and +d/dx matrix D."""
    k = np.arange(N + 1)
    x = np.cos(np.pi * k / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c = c * ((-1.0) ** k)
    X = np.tile(x, (N + 1, 1)).T
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    return x, D


# Verify Chebyshev differentiation matrix to machine precision
_x_chk, _D_chk = cheb_diff(12)
assert np.max(np.abs(_D_chk @ _x_chk - 1.0)) < 1e-13
assert np.max(np.abs(_D_chk @ (_x_chk ** 2) - 2.0 * _x_chk)) < 1e-13
assert np.max(np.abs((_D_chk @ _D_chk) @ (_x_chk ** 2) - 2.0)) < 1e-12


# =============================================================================
# PART 1: THEOREM 1 (PURELY THERMAL CEILING, VELOCITY BOUND & HEAT-FLUX MAP)
#         & THEOREM 2 (COMPOSITIONAL LOCK, DIFFUSION CEILING & SPHERICAL SKIN)
# =============================================================================
print("=" * 78)
print("PART 1: THERMODYNAMIC CEILINGS, COMPOSITIONAL LOCK & SPHERICAL SKIN EFFECT")
print("=" * 78)

# 1A. Thermal expansivity alpha_T(r_o) = gamma * C_p / v_p^2 (Davies 2015 p. 8, Table 1)
alpha_T_min = 1.4 * 715.0 / (VP_PREM ** 2)
alpha_T_ref = 1.5 * 715.0 / (VP_PREM ** 2)
alpha_T_max = 1.5 * 800.0 / (VP_EPOC ** 2)
assert 1.53e-5 < alpha_T_min < 1.55e-5
assert 1.64e-5 < alpha_T_ref < 1.66e-5
assert 1.87e-5 < alpha_T_max < 1.88e-5
print(f"alpha_T(r_o): min={alpha_T_min:.4e}, ref={alpha_T_ref:.4e}, max={alpha_T_max:.4e} K^-1")

# Davies et al. (2015) Table 1 alloy models:
# (label, drho_ICB [g/cc], |dTa/dr|_ro [K/km], k_CMB [W/m/K], Q_EJ0 [TW], Q_EJ400 [TW])
davies_models = [
    ("82Fe-8O-10Si (drho=0.6)", 0.6, 1.03, 107.0, 7.5, 13.0),
    ("79Fe-13O-8Si (drho=0.8)", 0.8, 1.00,  99.0, 6.5, 10.8),
    ("81Fe-17O-2Si (drho=1.0)", 1.0, 0.96, 101.0, 5.5,  9.0),
]

davies_ref_params = []
ntmax_all = []
nt_ej0_all = []
print("\nTheorem 1 — Davies et al. (2015) Table 1 purely thermal bounds:")
for name, drho, dTdr_km, k_cmb, q_ej0, q_ej400 in davies_models:
    dTdr = dTdr_km * 1e-3
    Q_a = 4.0 * np.pi * (R_CMB ** 2) * k_cmb * dTdr * 1e-12  # TW
    nt_min = math.sqrt(alpha_T_min * G_CMB * dTdr) / OMEGA
    nt_ref = math.sqrt(alpha_T_ref * G_CMB * dTdr) / OMEGA
    nt_max = math.sqrt(alpha_T_max * G_CMB * dTdr) / OMEGA
    nt_ej0_ref = nt_ref * math.sqrt(1.0 - q_ej0 / Q_a)
    nt_ej0_max = nt_max * math.sqrt(1.0 - q_ej0 / Q_a)
    nt_q10 = nt_ref * math.sqrt(1.0 - 10.0 / Q_a)
    nt_q12 = nt_ref * math.sqrt(1.0 - 12.0 / Q_a)
    # Q_CMB windows via Eq. (5):
    q_127 = Q_a * (1.0 - (1.267 / nt_ref) ** 2)  # Br=0.63 mT insulating l=2 (lin N^2)
    q_236 = Q_a * (1.0 - (2.364 / nt_ref) ** 2)  # Br=0.35 mT insulating l=2 (lin N^2)
    q_246 = Q_a * (1.0 - (2.457 / nt_ref) ** 2)  # Br=0.35 mT conducting l=2 (lin N^2)
    ntmax_all.extend([nt_min, nt_max])
    nt_ej0_all.extend([nt_ej0_ref, nt_ej0_max])
    davies_ref_params.append((name, Q_a, nt_ref))
    print(f"  {name:24s} | Q_a={Q_a:5.2f} TW | N_Tmax/Om={nt_ref:.2f} [{nt_min:.2f}-{nt_max:.2f}] "
          f"| EJ>=0: <={nt_ej0_ref:.2f} (abs {nt_ej0_max:.2f}) | Q=10..12: {nt_q12:.2f}..{nt_q10:.2f} "
          f"| Q(1.27)={q_127:.2f} TW | Q(2.36..2.46)={q_246:.2f}..{q_236:.2f} TW")

assert 5.44 < min(ntmax_all) < 5.46 and 6.22 < max(ntmax_all) < 6.24
assert max(nt_ej0_all) < 4.77, "Dynamo-viable purely thermal N_T/Omega must stay < 4.77 (< seismic 7-15)!"


def eq5_heat_flux_summary(N_over_Om):
    """Map target thermal N_T/Omega through Eq. (5) across Davies et al. (2015) Table 1."""
    fracs = [(N_over_Om / nt_ref) ** 2 for _, _, nt_ref in davies_ref_params]
    qs = [Q_a * (1.0 - (N_over_Om / nt_ref) ** 2) for _, Q_a, nt_ref in davies_ref_params]
    return min(fracs), max(fracs), min(qs), max(qs)


# Verify EPOC-Vinet EoS (Irving et al. 2018 Table 1) at CMB P = 135.8 GPa -> K'_S(CMB)
K0S, Kp0S, rho0_v = 67.5e9, 6.12, 6110.0
eta_v = 1.5 * (Kp0S - 1.0)
vinet_P = lambda x: 3.0 * K0S * (1.0 - x) / (x ** 2) * np.exp(eta_v * (1.0 - x))


def vinet_KS(x):
    dPdx = 3.0 * K0S * np.exp(eta_v * (1.0 - x)) * (
        (-1.0 / (x ** 2) - 2.0 * (1.0 - x) / (x ** 3)) - eta_v * (1.0 - x) / (x ** 2)
    )
    return -(x / 3.0) * dPdx


x_cmb = brentq(lambda x: vinet_P(x) - 135.8e9, 0.5, 0.999)
vp_epoc_calc = math.sqrt(vinet_KS(x_cmb) / (rho0_v / (x_cmb ** 3)))
dx_v = 1e-6
KpS_cmb = (vinet_KS(x_cmb + dx_v) - vinet_KS(x_cmb - dx_v)) / (vinet_P(x_cmb + dx_v) - vinet_P(x_cmb - dx_v))
assert abs(vp_epoc_calc - 8000.9) < 2.0
assert 3.65 < KpS_cmb < 3.72
print(f"\nEPOC-Vinet (Irving 2018) at 135.8 GPa: vp={vp_epoc_calc:.1f} m/s, K'_S(CMB)={KpS_cmb:.3f}")

# Thermal P-wave velocity anomaly ceiling: |dv_p/v_p|_T = 0.5 * (delta_S - 1) * alpha_T * Delta_T
dT_kvh21 = 12.0   # Knibbe & Van Hoolst (2021), coupled Earth H=290 km
dT_lin_q10_300 = 0.5 * 1.00 * (1.0 / 3.0) * 300.0  # 50 K
dT_lin_q10_450 = 0.5 * 1.00 * (1.0 / 3.0) * 450.0  # 75 K
dT_lin_ej0_450 = 0.5 * 1.00 * (9.5 / 15.0) * 450.0 # 142.5 K
for lbl, dT in [
    ("KVH21 coupled (H=290 km, dT=12 K)", dT_kvh21),
    ("Linear N^2, Q=10 TW, H=300 km (dT=50 K)", dT_lin_q10_300),
    ("Linear N^2, Q=10 TW, H=450 km (dT=75 K)", dT_lin_q10_450),
    ("Extreme linear E_J=0, H=450 km (dT=142.5 K)", dT_lin_ej0_450),
]:
    dv_typ = 0.5 * (2.5 - 1.0) * alpha_T_ref * dT * 100.0
    dv_max = 0.5 * (3.5 - 1.0) * alpha_T_max * dT * 100.0
    print(f"  Thermal |dv_p/v_p|_T [{lbl:44s}]: {dv_typ:.4f}% (ceiling {dv_max:.4f}%)")
    assert dv_typ < 0.18

# 1B. Theorem 2: Compositional velocity-buoyancy lock & diffusion ceiling
pref_drho = (OMEGA ** 2) * 1.0e5 / G_CMB  # per 100 km at N_0/Omega = 1
assert abs(pref_drho - 4.977995e-5) < 1e-10
N_03_450_u = math.sqrt(0.003 / (pref_drho * 4.5))
N_03_380_u = math.sqrt(0.003 / (pref_drho * 3.8))
N_10_300_u = math.sqrt(0.010 / (pref_drho * 3.0))
N_10_300_l = N_10_300_u * math.sqrt(2.0)
drho_mac_127_u = pref_drho * 1.4 * (1.267 ** 2)
drho_mac_140_u = pref_drho * 1.4 * (2.46 ** 2)
drho_mac_140_l = 0.5 * drho_mac_140_u
drho_mac_200_u = pref_drho * 2.0 * (2.50 ** 2)
print(f"\nTheorem 2 — Hydrostatic density-buoyancy lock (Omega^2 * 100 km / g_o = {pref_drho:.6e}):")
print(f"  Uncompensated 0.3% over 450 km: N_C/Om >= {N_03_450_u:.2f} (unif) / {N_03_450_u*math.sqrt(2):.2f} (lin)")
print(f"  Uncompensated 0.3% over 380 km (Crepisson 177 GPa): N_C/Om >= {N_03_380_u:.2f} (unif) / {N_03_380_u*math.sqrt(2):.2f} (lin)")
print(f"  Uncompensated 1.0% over 300 km: N_C/Om >= {N_10_300_u:.2f} (unif) / {N_10_300_l:.2f} (lin)")
print(f"  Max |drho/rho| at H=140 km, N/Om=1.27 (Br=0.63): {drho_mac_127_u*100:.4f}% (unif), {0.5*drho_mac_127_u*100:.4f}% (lin)")
print(f"  Max |drho/rho| at H=140 km, N/Om=2.46 (Br=0.35): {drho_mac_140_u*100:.4f}% (unif), {drho_mac_140_l*100:.4f}% (lin)")
print(f"  Max |drho/rho| at H=200 km, N/Om=2.50:           {drho_mac_200_u*100:.4f}% (unif), {0.5*drho_mac_200_u*100:.4f}% (lin)")
assert N_03_450_u > 3.65 and N_03_380_u > 3.97 and N_10_300_u > 8.17
assert drho_mac_200_u < 6.3e-4 and drho_mac_127_u < 1.2e-4

t_earth = 4.5e9 * SEC_YR
L2_O_dav = 2.0 * math.sqrt(1.31e-8 * t_earth) * 1e-3
L2_O_cre = 2.0 * math.sqrt(3.30e-8 * t_earth) * 1e-3
L2_Si_lo = 2.0 * math.sqrt(0.46e-8 * t_earth) * 1e-3
L2_Si_hi = 2.0 * math.sqrt(0.52e-8 * t_earth) * 1e-3
print(f"  4.5 Gyr diffusion 2*sqrt(Dt): O(Davies)={L2_O_dav:.1f} km, O(Crepisson max)={L2_O_cre:.1f} km, Si={L2_Si_lo:.1f}-{L2_Si_hi:.1f} km")
assert 86.0 < L2_O_dav < 86.5 and 136.5 < L2_O_cre < 137.2


# 1C. Exact spherical-shell magnetic skin attenuation (complex spherical Bessel functions)
def sph_skin_transmission(l, H_m, P_yr, eta):
    omega = 2.0 * np.pi / (P_yr * SEC_YR)
    k = np.sqrt(1j * omega / eta)
    rb = R_CMB - H_m
    zo = k * R_CMB
    zb = k * rb
    nu = l + 0.5
    Po = (zo ** (-0.5)) * np.exp(-1j * zo.imag) * (
        kve(nu - 1, zo) * ive(nu, zo) + ive(nu - 1, zo) * kve(nu, zo)
    )
    assert abs(Po - zo ** (-1.5)) / abs(Po) < 1e-12
    Pb_sc = (zb ** (-0.5)) * (
        kve(nu - 1, zo) * ive(nu, zb) * np.exp(-2.0 * k.real * H_m - 1j * zo.imag)
        + ive(nu - 1, zo) * kve(nu, zb) * np.exp(-1j * zb.imag)
    )
    return (rb / R_CMB) * abs(Po / Pb_sc) * np.exp(-k.real * H_m), 1.0 / k.real


# Verify static vacuum geometric decay limit (r_b/r_o)^{l+2}
t_st1, _ = sph_skin_transmission(1, 300e3, 1e9, 0.7)
t_st8, _ = sph_skin_transmission(8, 300e3, 1e9, 0.7)
assert abs(t_st1 - (1.0 - 300.0 / 3480.0) ** 3) < 1e-8
assert abs(t_st8 - (1.0 - 300.0 / 3480.0) ** 10) < 1e-8

t6_100, dm6 = sph_skin_transmission(1, 100e3, 6.0, 0.7)
t6_300, _   = sph_skin_transmission(1, 300e3, 6.0, 0.7)
t60_140, dm60 = sph_skin_transmission(1, 140e3, 60.0, 0.7)
t60_300, _  = sph_skin_transmission(1, 300e3, 60.0, 0.7)
print(f"\nExact spherical-shell skin attenuation at eta=0.7 m^2/s (delta_m(6yr)={dm6*1e-3:.2f} km, delta_m(60yr)={dm60*1e-3:.2f} km):")
print(f"  P=6 yr:  H=100 km -> {t6_100:.2e}, H=300 km -> {t6_300:.2e}")
print(f"  P=60 yr: H=140 km -> {t60_140:.2e}, H=300 km -> {t60_300:.2e}")
assert t6_100 < 4.0e-7 and t6_300 < 2.0e-20 and t60_300 < 8.0e-7


# =============================================================================
# SHARED 2D (r, theta) SPHERICAL-SHELL AXISYMMETRIC RESISTIVE-MHD SOLVER
# + EXACT SEPARABLE 1D THIN-LAYER MAC SOLVER
# =============================================================================
_MAC2D_CACHE = {}


def _banded_lu_solve_factory(OP_p):
    """Factor a complex banded matrix OP_p using exact LAPACK zgbtrf/zgbtrs."""
    N = OP_p.shape[0]
    rows, cols = np.nonzero(OP_p)
    kl = int(np.max(rows - cols)) if len(rows) else 0
    ku = int(np.max(cols - rows)) if len(rows) else 0
    ab = np.zeros((2 * kl + ku + 1, N), dtype=np.complex128, order="F")
    for off in range(-kl, ku + 1):
        if off >= 0:
            ab[kl + ku - off, off:] = np.diagonal(OP_p, offset=off)
        else:
            ab[kl + ku - off, :N + off] = np.diagonal(OP_p, offset=off)
    lu_gb, ipiv, info = zgbtrf(ab, kl, ku, overwrite_ab=1)
    assert info == 0, f"zgbtrf failed with info={info}"
    return lu_gb, ipiv, kl, ku


def solve_mac_2d(H_km=140.0, N_over_Om=2.46, eta=0.7, kappa=0.0, sr=5e-5,
                 Br_rms_mT=0.35, N_profile="linear", bot_bphi_bc="dirichlet",
                 include_slip_emf=True, Nr=20, L_modes=14, n_eigs=16, target_P_yr=60.0):
    """
    2D (r, theta) axisymmetric linearized Boussinesq resistive-MHD eigenmode solver
    in a dipolar background field B0, with optional Ohm-TLA conducting mantle (sr > 0)
    or insulating mantle (sr = 0), buoyancy profile in {"linear", "linear_N", "const"}
    (N^2 ~ xi, xi^2, 1), and lower b_phi BC in {"dirichlet", "conducting"}
    (b_phi(r_b) = 0 insulating or E_theta(r_b) = 0 conducting with slip EMF).
    Uses exact dipolar selection rule |l - l'| <= 1, exact Schur elimination of
    non-diffusive buoyancy (when kappa = 0), and LAPACK banded LU (zgbtrf/zgbtrs).
    """
    key = (H_km, N_over_Om, eta, kappa, sr, Br_rms_mT, N_profile, bot_bphi_bc,
           include_slip_emf, Nr, L_modes, n_eigs, target_P_yr)
    if key in _MAC2D_CACHE:
        return _MAC2D_CACHE[key]
    d = (H_km * 1e3) / R_CMB
    rb = 1.0 - d
    B_scale = 1.0e-3
    Le_sc = B_scale / (OMEGA * R_CMB * math.sqrt(MU0 * RHO_AVG))
    Em = eta / (OMEGA * R_CMB ** 2)
    Ek_kap = kappa / (OMEGA * R_CMB ** 2)

    x, Dx = cheb_diff(Nr)
    r = 0.5 * (1.0 + rb) + 0.5 * (1.0 - rb) * x
    Dr = (2.0 / (1.0 - rb)) * Dx
    D2r = Dr @ Dr
    nr = Nr + 1
    inv_r = 1.0 / r
    inv_r2 = inv_r * inv_r
    inv_r3 = inv_r2 * inv_r

    xi = (r - rb) / d
    if N_profile == "linear":
        N2_r = (N_over_Om ** 2) * xi
    elif N_profile == "linear_N":
        N2_r = (N_over_Om ** 2) * (xi ** 2)
    elif N_profile == "const":
        N2_r = (N_over_Om ** 2) * np.ones_like(r)
    else:
        raise ValueError(f"Unknown N_profile: {N_profile}")

    L_v = [2 * k + 1 for k in range(L_modes)]
    L_p = [2 * k + 2 for k in range(L_modes)]
    L_g = [2 * k + 2 for k in range(L_modes)]
    L_a = [2 * k + 1 for k in range(L_modes)]

    L_max = max(max(L_v), max(L_p), max(L_g), max(L_a))
    N_q = 2 * L_max + 16
    mu, w_mu = np.polynomial.legendre.leggauss(N_q)
    sin_th = np.sqrt(1.0 - mu ** 2)

    P_tab, Pp_tab, S_tab = {}, {}, {}
    for l in range(1, L_max + 3):
        c = np.zeros(l + 1)
        c[l] = 1.0
        P_tab[l] = legval(mu, c)
        Pp_tab[l] = legval(mu, legder(c))
        S_tab[l] = sin_th * Pp_tab[l]

    B_pol = math.sqrt(3.0) * Br_rms_mT
    B0r_top = B_pol * mu  # at r = 1
    B0r_bot = B_pol * mu / (rb ** 3)

    nb = L_modes * nr
    Ntot = 5 * nb
    M_L = np.zeros((Ntot, Ntot), dtype=float)
    M_R = np.zeros((Ntot, Ntot), dtype=float)

    def idx(blk, k):
        return slice(blk * nb + k * nr, blk * nb + (k + 1) * nr)

    def norm_S(l):
        return 2.0 * l * (l + 1) / (2.0 * l + 1.0)

    dS_dth = {l: l * (l + 1) * P_tab[l] - mu * Pp_tab[l] for l in range(1, L_max + 3)}
    sin_d_Pp_dth = {l: l * (l + 1) * P_tab[l] - 2.0 * mu * Pp_tab[l] for l in range(1, L_max + 3)}

    # Precompute radial operator building blocks
    D_invr3_Dr = np.diag(inv_r3) @ Dr
    D_invr4 = np.diag(inv_r3 * inv_r)

    # Eq 1: Azimuthal momentum (exact dipolar selection rule |l - l'| <= 1)
    for i, l in enumerate(L_v):
        sl_i = idx(0, i)
        M_R[sl_i, sl_i] = np.eye(nr)
        ns = norm_S(l)
        for j, lp in enumerate(L_p):
            if abs(l - lp) > 1:
                continue
            sl_j = idx(1, j)
            c_ur = float(np.sum(w_mu * S_tab[l] * (sin_th * P_tab[lp]))) / ns
            c_uth = float(np.sum(w_mu * S_tab[l] * (mu * S_tab[lp]))) / ns
            if abs(c_ur) > 1e-12:
                M_L[sl_i, sl_j] += np.diag(-2.0 * lp * (lp + 1) * c_ur * inv_r2)
            if abs(c_uth) > 1e-12:
                M_L[sl_i, sl_j] += np.diag(+2.0 * c_uth * inv_r) @ Dr
        for j, lp in enumerate(L_g):
            if abs(l - lp) > 1:
                continue
            sl_j = idx(2, j)
            a_r = B_pol * float(np.sum(w_mu * S_tab[l] * mu * S_tab[lp])) / ns
            a_th = 0.5 * B_pol * float(np.sum(w_mu * S_tab[l] * sin_th * (lp * (lp + 1) * P_tab[lp]))) / ns
            if abs(a_r) > 1e-12:
                M_L[sl_i, sl_j] += (Le_sc ** 2) * a_r * (D_invr3_Dr + D_invr4)
            if abs(a_th) > 1e-12:
                M_L[sl_i, sl_j] += (Le_sc ** 2) * a_th * D_invr4

    # Eq 2: Azimuthal vorticity
    for i, l in enumerate(L_p):
        sl_i = idx(1, i)
        D2_l = D2r - np.diag(l * (l + 1) * inv_r2)
        M_R[sl_i, sl_i] = np.diag(-inv_r) @ D2_l
        ns = norm_S(l)
        for j, lp in enumerate(L_v):
            if abs(l - lp) > 1:
                continue
            sl_j = idx(0, j)
            c_dr = float(np.sum(w_mu * S_tab[l] * (mu * S_tab[lp]))) / ns
            c_dth = float(np.sum(w_mu * S_tab[l] * (sin_th * dS_dth[lp]))) / ns
            if abs(c_dr) > 1e-12:
                M_L[sl_i, sl_j] += (+2.0 * c_dr) * Dr
            if abs(c_dth) > 1e-12:
                M_L[sl_i, sl_j] += np.diag(-2.0 * c_dth * inv_r)
        M_L[sl_i, idx(4, i)] = np.diag(inv_r)
        for j, lp in enumerate(L_a):
            if abs(l - lp) > 1:
                continue
            sl_j = idx(3, j)
            D2_lp = D2r - np.diag(lp * (lp + 1) * inv_r2)
            Op_dJ_r = np.diag(inv_r) @ (Dr @ D2_lp) - np.diag(2.0 * inv_r2) @ D2_lp
            a_Br = B_pol * float(np.sum(w_mu * S_tab[l] * mu * S_tab[lp])) / ns
            a_Bth = 0.5 * B_pol * float(np.sum(w_mu * S_tab[l] * sin_th * sin_d_Pp_dth[lp])) / ns
            if abs(a_Br) > 1e-12:
                M_L[sl_i, sl_j] += -(Le_sc ** 2) * a_Br * (np.diag(inv_r3) @ Op_dJ_r)
            if abs(a_Bth) > 1e-12:
                M_L[sl_i, sl_j] += -(Le_sc ** 2) * a_Bth * (np.diag(inv_r3 * inv_r2) @ D2_lp)

    # Eq 3: Azimuthal induction
    for i, l in enumerate(L_g):
        sl_i = idx(2, i)
        M_R[sl_i, sl_i] = np.eye(nr)
        M_L[sl_i, sl_i] += Em * (D2r + np.diag(2.0 * inv_r) @ Dr - np.diag(l * (l + 1) * inv_r2))
        ns = norm_S(l)
        for j, lp in enumerate(L_v):
            if abs(l - lp) > 1:
                continue
            sl_j = idx(0, j)
            a_r = B_pol * float(np.sum(w_mu * S_tab[l] * mu * S_tab[lp])) / ns
            a_th = 0.5 * B_pol * float(np.sum(w_mu * S_tab[l] * sin_th * sin_d_Pp_dth[lp])) / ns
            if abs(a_r) > 1e-12:
                M_L[sl_i, sl_j] += a_r * (D_invr3_Dr - D_invr4)
            if abs(a_th) > 1e-12:
                M_L[sl_i, sl_j] += a_th * D_invr4

    # Eq 4: Poloidal induction
    for i, l in enumerate(L_a):
        sl_i = idx(3, i)
        M_R[sl_i, sl_i] = np.eye(nr)
        M_L[sl_i, sl_i] += Em * (D2r - np.diag(l * (l + 1) * inv_r2))
        ns = norm_S(l)
        for j, lp in enumerate(L_p):
            if abs(l - lp) > 1:
                continue
            sl_j = idx(1, j)
            a_ur = 0.5 * B_pol * float(np.sum(w_mu * S_tab[l] * sin_th * (lp * (lp + 1) * P_tab[lp]))) / ns
            a_uth = B_pol * float(np.sum(w_mu * S_tab[l] * mu * S_tab[lp])) / ns
            if abs(a_ur) > 1e-12:
                M_L[sl_i, sl_j] += a_ur * D_invr4
            if abs(a_uth) > 1e-12:
                M_L[sl_i, sl_j] += a_uth * D_invr3_Dr

    # Eq 5: Buoyancy (optional diffusion kappa)
    for i, l in enumerate(L_p):
        sl_i = idx(4, i)
        M_R[sl_i, sl_i] = np.eye(nr)
        M_L[sl_i, idx(1, i)] = np.diag(-N2_r * l * (l + 1) * inv_r2)
        if Ek_kap > 0.0:
            M_L[sl_i, sl_i] += Ek_kap * (D2r + np.diag(2.0 * inv_r) @ Dr - np.diag(l * (l + 1) * inv_r2))

    # Boundary conditions
    for i, l in enumerate(L_p):
        for row_r in (0, Nr):
            row_idx = 1 * nb + i * nr + row_r
            M_L[row_idx, :] = 0.0
            M_R[row_idx, :] = 0.0
            M_L[row_idx, row_idx] = 1.0
        if Ek_kap > 0.0:
            for row_r in (0, Nr):
                row_idx = 4 * nb + i * nr + row_r
                M_L[row_idx, :] = 0.0
                M_R[row_idx, :] = 0.0
                M_L[row_idx, idx(4, i)] = Dr[row_r, :]

    for i, l in enumerate(L_g):
        sl_i = idx(2, i)
        ns = norm_S(l)
        row_top = 2 * nb + i * nr + 0
        M_L[row_top, :] = 0.0
        M_R[row_top, :] = 0.0
        M_L[row_top, sl_i] = sr * Dr[0, :]
        M_L[row_top, row_top] += 1.0 + sr
        if include_slip_emf and sr > 0.0:
            for j, lp in enumerate(L_v):
                if abs(l - lp) > 1:
                    continue
                c_emf = float(np.sum(w_mu * S_tab[l] * B0r_top * S_tab[lp])) / ns
                if abs(c_emf) > 1e-12:
                    M_L[row_top, 0 * nb + j * nr + 0] += (sr / Em) * c_emf
        row_bot = 2 * nb + i * nr + Nr
        M_L[row_bot, :] = 0.0
        M_R[row_bot, :] = 0.0
        if bot_bphi_bc == "conducting":
            # Physically consistent zero-electric-field conducting lower boundary:
            # E_theta(r_b) = 0 <=> d(r b_phi)/dr + (r_b B_0r / eta) u_phi = 0 (zero Poynting flux)
            M_L[row_bot, sl_i] = rb * Dr[Nr, :]
            M_L[row_bot, row_bot] += 1.0
            for j, lp in enumerate(L_v):
                if abs(l - lp) > 1:
                    continue
                c_emf_b = float(np.sum(w_mu * S_tab[l] * B0r_bot * S_tab[lp])) / ns
                if abs(c_emf_b) > 1e-12:
                    M_L[row_bot, 0 * nb + j * nr + Nr] += (rb / Em) * c_emf_b
        elif bot_bphi_bc == "dirichlet":
            M_L[row_bot, row_bot] = 1.0
        else:
            raise ValueError(f"Unknown bot_bphi_bc: {bot_bphi_bc}")

    for i, l in enumerate(L_a):
        sl_i = idx(3, i)
        ns = norm_S(l)
        row_top = 3 * nb + i * nr + 0
        M_L[row_top, :] = 0.0
        M_R[row_top, :] = 0.0
        M_L[row_top, sl_i] = (1.0 + sr * l) * Dr[0, :] + sr * (1.0 + 0.5 * sr * l) * D2r[0, :]
        M_L[row_top, row_top] += l - sr * (1.0 + 0.5 * sr * l) * l * (l + 1)
        if include_slip_emf and sr > 0.0:
            for j, lp in enumerate(L_p):
                if abs(l - lp) > 1:
                    continue
                c_pemf = float(np.sum(w_mu * S_tab[l] * B0r_top * S_tab[lp])) / ns
                if abs(c_pemf) > 1e-12:
                    M_L[row_top, idx(1, j)] += (sr / Em) * c_pemf * Dr[0, :]
        row_bot = 3 * nb + i * nr + Nr
        M_L[row_bot, :] = 0.0
        M_R[row_bot, :] = 0.0
        M_L[row_bot, sl_i] = Dr[Nr, :]
        M_L[row_bot, row_bot] += -(l + 1.0) / rb

    omega_tgt = 2.0 * np.pi / (target_P_yr * SEC_YR * OMEGA)
    A_s = csc_matrix(M_L)
    M_s = csc_matrix(M_R)
    sig = 1j * omega_tgt

    if Ek_kap == 0.0:
        # Exact algebraic Schur elimination of diagonal buoyancy block 4 (zero approximation)
        N4 = 4 * nb
        OP = M_L - sig * M_R
        d14 = np.diag(OP[1 * nb : 2 * nb, 4 * nb : 5 * nb])
        d41 = np.diag(OP[4 * nb : 5 * nb, 1 * nb : 2 * nb])
        OP4 = OP[:N4, :N4].copy()
        idx1 = np.arange(nb, 2 * nb)
        OP4[idx1, idx1] += (d14 * d41) / sig
        perm4 = np.array([blk * nb + lm * nr + ri for lm in range(L_modes) for blk in range(4) for ri in range(nr)], dtype=np.intp)
        inv_perm4 = np.empty_like(perm4)
        inv_perm4[perm4] = np.arange(N4)
        lu_gb, ipiv, kl, ku = _banded_lu_solve_factory(OP4[np.ix_(perm4, perm4)])

        def op_solve(v):
            vc = v.astype(np.complex128, copy=False)
            v4 = vc[N4:]
            rhs4 = vc[:N4].copy()
            rhs4[nb : 2 * nb] += (d14 / sig) * v4
            x4_p, _ = zgbtrs(lu_gb, kl, ku, rhs4[perm4], ipiv)
            x4 = x4_p[inv_perm4]
            out = np.empty(Ntot, dtype=np.complex128)
            out[:N4] = x4
            out[N4:] = (d41 * x4[nb : 2 * nb] - v4) / sig
            return out
    else:
        perm5 = np.array([blk * nb + lm * nr + ri for lm in range(L_modes) for blk in range(5) for ri in range(nr)], dtype=np.intp)
        inv_perm5 = np.empty_like(perm5)
        inv_perm5[perm5] = np.arange(Ntot)
        OP5 = M_L - sig * M_R
        lu_gb, ipiv, kl, ku = _banded_lu_solve_factory(OP5[np.ix_(perm5, perm5)])

        def op_solve(v):
            x_p, _ = zgbtrs(lu_gb, kl, ku, v[perm5].astype(np.complex128, copy=False), ipiv)
            return x_p[inv_perm5]

    OPinv = LinearOperator(A_s.shape, matvec=op_solve, dtype=np.complex128)
    evals, evecs = eigs(A_s, k=n_eigs, M=M_s, sigma=sig, OPinv=OPinv, which="LM")
    modes = []
    for k in range(len(evals)):
        lam = evals[k]
        if not np.isfinite(lam) or lam.imag <= 1e-10:
            continue
        vec = evecs[:, k]
        omega_nd = lam.imag
        sigma_nd = lam.real
        P_yr = (2.0 * np.pi) / (omega_nd * OMEGA * SEC_YR)
        Q = omega_nd / (2.0 * abs(sigma_nd))
        bphi_cmb = sum(vec[2 * nb + i * nr + 0] * S_tab[l] for i, l in enumerate(L_g))
        br_cmb = sum((l * (l + 1)) * vec[3 * nb + i * nr + 0] * P_tab[l] for i, l in enumerate(L_a))
        uphi_cmb = sum(vec[0 * nb + i * nr + 0] * S_tab[l] for i, l in enumerate(L_v))
        br_rms = math.sqrt(0.5 * np.sum(w_mu * np.abs(br_cmb) ** 2))
        uphi_rms = math.sqrt(0.5 * np.sum(w_mu * np.abs(uphi_cmb) ** 2))
        Gamma_nd = 2.0 * np.pi * np.sum(w_mu * sin_th * B0r_top * bphi_cmb)
        Gamma_unit = (R_CMB ** 3 * B_scale ** 2 / MU0) * abs(Gamma_nd)
        Gamma_100nT = Gamma_unit * (100e-9 / (B_scale * br_rms))
        omega_dim = omega_nd * OMEGA
        dLOD_100nT_ms = (86400.0 ** 2 / (2.0 * np.pi)) * (Gamma_100nT / (C_MCR * omega_dim)) * 1e3
        u_1kmyr_nd = (1.0e3 / SEC_YR) / (OMEGA * R_CMB)
        Gamma_1kmyr = Gamma_unit * (u_1kmyr_nd / max(uphi_rms, 1e-30))
        u_req_3e17 = 3.0e17 / max(Gamma_1kmyr, 1e-30) if sr > 0 else np.nan
        g10f = (abs(vec[3 * nb + 0 * nr + 0]) * 2.0 / math.sqrt(3.0)) / max(br_rms, 1e-30)
        eq_mask = np.abs(mu) < 0.5
        eq_frac = float(np.sum(w_mu[eq_mask] * np.abs(uphi_cmb[eq_mask]) ** 2) /
                        max(np.sum(w_mu * np.abs(uphi_cmb) ** 2), 1e-30))
        psi_l_pow = [float(np.linalg.norm(vec[1 * nb + i * nr : 1 * nb + (i + 1) * nr])) for i in range(L_modes)]
        dom_l = L_p[int(np.argmax(psi_l_pow))]
        # Energy partition (kinetic u_phi, toroidal magnetic b_phi, buoyancy potential b'^2 / N^2)
        KE = sum(norm_S(l) * float(np.trapezoid(np.abs(vec[0 * nb + i * nr : 0 * nb + (i + 1) * nr]) ** 2, -r))
                 for i, l in enumerate(L_v))
        ME = (Le_sc ** 2) * sum(norm_S(l) * float(np.trapezoid(np.abs(vec[2 * nb + i * nr : 2 * nb + (i + 1) * nr]) ** 2, -r))
                               for i, l in enumerate(L_g))
        PE = 0.0
        if N_over_Om > 0.0:
            r_int = r[:-1] if N2_r[-1] == 0.0 else r
            n2_int = N2_r[:-1] if N2_r[-1] == 0.0 else N2_r
            sl_int = slice(None, -1) if N2_r[-1] == 0.0 else slice(None)
            PE = sum((2.0 / (2 * l + 1)) * float(np.trapezoid(
                     np.abs(vec[4 * nb + i * nr : 4 * nb + (i + 1) * nr][sl_int]) ** 2 / n2_int, -r_int))
                     for i, l in enumerate(L_p))
        E_tot = max(KE + ME + PE, 1e-30)
        modes.append(dict(P_yr=P_yr, Q=Q, sigma_nd=sigma_nd, omega_nd=omega_nd,
                          Gamma_100nT=Gamma_100nT, dLOD_100nT_ms=dLOD_100nT_ms,
                          u_req_3e17=u_req_3e17, g10f=g10f, eq_frac=eq_frac, dom_l=dom_l,
                          KE_frac=KE / E_tot, ME_frac=ME / E_tot, PE_frac=PE / E_tot))
    _MAC2D_CACHE[key] = modes
    return modes


def horizontal_mac_eigs(B_geom="uniform", N_lat=61):
    """
    Solve the thin-layer horizontal MAC eigenvalue problem Eq. (20b):
      -(f_B(mu)^2 / mu^2) * (1 - mu^2) * Phi''(mu) = mu_lat * Phi(mu),  Phi(+-1) = 0,
    for equatorially symmetric (u_r, u_phi, b') modes, which have odd Phi(mu) = sin(theta)*u_theta.
    """
    if N_lat % 2 == 0:
        N_lat += 1
    y, Dy = cheb_diff(N_lat)
    D2y = Dy @ Dy
    yi = y[1:-1]
    D2i = D2y[1:-1, 1:-1]
    fB2 = 3.0 * (yi ** 2) if B_geom == "dipole" else np.ones_like(yi)
    L_op = -np.diag((fB2 / (yi ** 2)) * (1.0 - yi ** 2)) @ D2i
    evals_h, evecs_h = eig(L_op)
    sym_eigs = []
    for k in range(len(evals_h)):
        ev = evals_h[k]
        if abs(ev.imag) < 1e-6 and ev.real > 1.0:
            v = evecs_h[:, k].real
            odd_err = np.linalg.norm(v + v[::-1]) / np.linalg.norm(v)
            if odd_err < 1e-4:
                sym_eigs.append(float(ev.real))
    return sorted(sym_eigs)


def solve_mac_1d_separable(H_km, N_over_Om, Br_rms_mT, mu_lat, eta=0.7,
                           N_profile="linear", Nr=32):
    """
    Solve the exact 1D separable thin-layer vertical MAC ODE Eq. (20a):
      lambda * (lambda - eta * d^2/dr^2) g(r) = -K * N^2(r) * g(r),  g(r_b) = g(r_o) = 0,
    where K = mu_lat * Br_rms^2 / (4 * Omega^2 * mu0 * rho_avg * R_CMB^2).
    Returns fundamental (gravest radial mode) (P_yr, Q).
    """
    H = H_km * 1e3
    x, Dx = cheb_diff(Nr)
    xi = 0.5 * (1.0 + x)  # xi[0]=1 (CMB), xi[Nr]=0 (base)
    D2r = ((2.0 / H) ** 2) * (Dx @ Dx)
    xi_i = xi[1:-1]
    D2_i = D2r[1:-1, 1:-1]
    n = len(xi_i)
    if N_profile == "const":
        prof = np.ones(n)
    elif N_profile == "linear":
        prof = xi_i
    elif N_profile == "linear_N":
        prof = xi_i ** 2
    else:
        raise ValueError(N_profile)
    Br = Br_rms_mT * 1e-3
    K = mu_lat * (Br ** 2) / (4.0 * (OMEGA ** 2) * MU0 * RHO_AVG * (R_CMB ** 2))
    N2 = ((N_over_Om * OMEGA) ** 2) * prof
    A = np.zeros((2 * n, 2 * n))
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -np.diag(K * N2)
    A[n:, n:] = eta * D2_i
    ev = eigvals(A)
    osc = [z for z in ev if z.imag > 1e-13 and z.real < 0]
    if not osc:
        return 1e9, 0.0
    osc_n1 = min(osc, key=lambda z: abs(z.real))
    P_yr = 2.0 * np.pi / (osc_n1.imag * SEC_YR)
    Q = osc_n1.imag / (2.0 * abs(osc_n1.real))
    return P_yr, Q


def find_1d_N60(H_km, Br_rms_mT, mu_lat, eta=0.7, N_profile="linear"):
    Br = Br_rms_mT * 1e-3
    w60 = 2.0 * np.pi / (60.0 * SEC_YR)
    K = mu_lat * (Br ** 2) / (4.0 * (OMEGA ** 2) * MU0 * RHO_AVG * (R_CMB ** 2))
    N_est = w60 / (math.sqrt(K) * OMEGA)
    N60 = brentq(lambda N: solve_mac_1d_separable(H_km, N, Br_rms_mT, mu_lat, eta, N_profile)[0] - 60.0,
                 0.5 * N_est, 2.5 * N_est, xtol=1e-5)
    P, Q = solve_mac_1d_separable(H_km, N60, Br_rms_mT, mu_lat, eta, N_profile)
    return N60, P, Q


# =============================================================================
# PART 2: THEOREM 3A (DOUBLE-DIFFUSIVE MAC-WAVE RESOLVENT) &
#         THEOREM 3B (SEUREN ET AL. 2025 EKMAN-HARTMANN-TLA EXTRAPOLATION)
# =============================================================================
print("\n" + "=" * 78)
print("PART 2: SEUREN ET AL. (2025) RESOLVENT & EKMAN-HARTMANN-TLA EXTRAPOLATION")
print("=" * 78)

# 2A. Analytical resolvent & 2D spherical-shell verification
kappa_T_earth = 100.0 / (RHO_CMB * 715.0)  # 1.4123e-5 m^2/s (Davies 2015 Table 1)
kappa_C_earth = 1.31e-8                     # m^2/s (D_O, Davies 2015 Table 1)
nu_earth      = 6.7e-7                      # m^2/s (Davies 2015 Table 1)
Pr_earth      = nu_earth / kappa_T_earth
Sc_earth      = nu_earth / kappa_C_earth
L_earth       = kappa_T_earth / kappa_C_earth

kr_140 = np.pi / 140.0e3
w_60   = 2.0 * np.pi / (60.0 * SEC_YR)
eps_T_60 = kappa_T_earth * (kr_140 ** 2) / w_60
eps_C_60 = kappa_C_earth * (kr_140 ** 2) / w_60

# Seuren et al. (2025) numerical MAC mode (Sec. 4.2 & Fig. 12: Ek=2e-9, Le=1e-3, d=0.04, omega_nd=0.166)
eps_seuren_Pr1    = (2e-9 / (1.0 * 1e-3)) * ((np.pi / 0.04) ** 2) / 0.166
eps_seuren_Pr0047 = (2e-9 / (Pr_earth * 1e-3)) * ((np.pi / 0.04) ** 2) / 0.166
Ek_crit_1pct      = 0.01 * Pr_earth * 1e-3 * (0.04 ** 2 * 0.166) / (np.pi ** 2)
print(f"Theorem 3A — Double-diffusive MAC resolvent parameters:")
print(f"  Earth 60-yr MAC (H=140 km): eps_T={eps_T_60:.3e}, eps_C={eps_C_60:.3e}")
print(f"  Seuren numerical MAC (Ek=2e-9, d=0.04, w=0.166): eps(Pr=1)={eps_seuren_Pr1:.4f}, eps(Pr=0.0474)={eps_seuren_Pr0047:.4f}")
print(f"  Exact Ek_crit for <1% thermal artifact at Pr=0.0474, Le=1e-3: {Ek_crit_1pct:.3e}")
assert eps_T_60 < 2.5e-6 and eps_C_60 < 2.5e-9
assert eps_seuren_Pr0047 > 1.5 and Ek_crit_1pct < 1.3e-11

# Direct 2D spherical-shell test of kappa = 0 vs kappa_C vs kappa_T vs Seuren kappa_num
m_k0 = max(solve_mac_2d(H_km=140.0, N_over_Om=2.46, eta=0.7, kappa=0.0, sr=5e-5,
                        Nr=18, L_modes=12, n_eigs=14, target_P_yr=60.0), key=lambda m: m["g10f"])
m_kC = max(solve_mac_2d(H_km=140.0, N_over_Om=2.46, eta=0.7, kappa=kappa_C_earth, sr=5e-5,
                        Nr=18, L_modes=12, n_eigs=14, target_P_yr=60.0), key=lambda m: m["g10f"])
m_kT = max(solve_mac_2d(H_km=140.0, N_over_Om=2.46, eta=0.7, kappa=kappa_T_earth, sr=5e-5,
                        Nr=18, L_modes=12, n_eigs=14, target_P_yr=60.0), key=lambda m: m["g10f"])
nu_seuren_dim = 2e-9 * OMEGA * (R_CMB ** 2)
m_kS = max(solve_mac_2d(H_km=140.0, N_over_Om=2.46, eta=0.7, kappa=nu_seuren_dim / Pr_earth, sr=5e-5,
                        Nr=18, L_modes=12, n_eigs=14, target_P_yr=60.0), key=lambda m: m["g10f"])

dP_T = abs(m_kT["P_yr"] - m_k0["P_yr"]) / m_k0["P_yr"]
dQ_T = abs(m_kT["Q"] - m_k0["Q"]) / m_k0["Q"]
dP_C = abs(m_kC["P_yr"] - m_k0["P_yr"]) / m_k0["P_yr"]
dP_S = abs(m_kS["P_yr"] - m_k0["P_yr"]) / m_k0["P_yr"]
print(f"  2D MAC (H=140, N/Om=2.46, sr=5e-5) diffusivity sensitivity:")
print(f"    kappa=0:       P={m_k0['P_yr']:.6f} yr, Q={m_k0['Q']:.6f}")
print(f"    Earth kappa_C: P={m_kC['P_yr']:.6f} yr (|dP/P|={dP_C:.2e})")
print(f"    Earth kappa_T: P={m_kT['P_yr']:.6f} yr (|dP/P|={dP_T:.2e}, |dQ/Q|={dQ_T:.2e})")
print(f"    Seuren Ek=2e-9, Pr=0.0474 (kap={nu_seuren_dim/Pr_earth:.1f} m^2/s): P={m_kS['P_yr']:.4f} yr (|dP/P|={dP_S:.2%}), Q={m_kS['Q']:.4f}")
assert dP_T < 1e-5 and dQ_T < 5e-5 and dP_C < 1e-8 and dP_S > 0.15

# 2B. Theorem 3B: Exact 1D Braginsky TA mode of Seuren Eq. (14) + 4x4 Ekman-Hartmann-TLA BL
c_B = (1.0 / 32.0) * math.sqrt(15.0 / (182.0 * np.pi))


def seuren_B_sph(r, mu):
    r_s = np.maximum(r, 1e-12)
    sin_th = np.sqrt(np.maximum(1.0 - mu ** 2, 0.0))
    S = c_B * (r ** 2) * (157.0 - 296.0 * (r ** 2) + 143.0 * (r ** 4))
    d_rS = c_B * (3.0 * 157.0 * (r ** 2) - 5.0 * 296.0 * (r ** 4) + 7.0 * 143.0 * (r ** 6))
    P2 = 0.5 * (3.0 * (mu ** 2) - 1.0)
    dP2_dth = -3.0 * sin_th * mu
    Br = 6.0 * (S / r_s) * P2
    Bth = (d_rS / r_s) * dP2_dth
    Bs = Br * sin_th + Bth * mu
    return Br, Bth, Bs


mu_x, mu_w = np.polynomial.legendre.leggauss(96)
mu_q = 0.5 * (mu_x + 1.0)
w_q = 0.5 * mu_w
s_q = np.sqrt(1.0 - mu_q ** 2)
zx, zw = np.polynomial.legendre.leggauss(32)
Bs2_q = np.zeros_like(mu_q)
for i in range(len(mu_q)):
    sv = s_q[i]
    H = mu_q[i]
    zv = H * zx
    rv = np.sqrt(sv ** 2 + zv ** 2)
    _, _, Bs = seuren_B_sph(rv, zv / rv)
    Bs2_q[i] = 0.5 * np.sum(zw * (Bs ** 2))

M_pol = 20
Phi = np.zeros((M_pol, len(mu_q)))
dPhi = np.zeros((M_pol, len(mu_q)))
for k in range(M_pol):
    c = np.zeros(2 * k + 1)
    c[2 * k] = 1.0
    Phi[k] = legval(mu_q, c)
    dPhi[k] = legval(mu_q, legder(c))

K_ta = np.einsum("q,iq,jq->ij", w_q * (s_q ** 4) * Bs2_q, dPhi, dPhi)
M_ta = np.einsum("q,iq,jq->ij", w_q * (s_q ** 2) * (mu_q ** 2), Phi, Phi)
ev_ta, evec_ta = eigh(K_ta, M_ta)
omega1_ta = math.sqrt(ev_ta[1])
assert abs(omega1_ta - 1.027) / 1.027 < 0.01

c_full = np.zeros(2 * M_pol - 1)
for k in range(M_pol):
    c_full[2 * k] = evec_ta[k, 1]
mu_f = np.linspace(0, 1, 1001)
uphi_f = np.sqrt(1.0 - mu_f ** 2) * legval(mu_f, c_full)
c_full /= uphi_f[np.argmax(np.abs(uphi_f))]
dc_full = legder(c_full)

mu_g, w_mu_g = np.polynomial.legendre.leggauss(96)
sin_g = np.sqrt(1.0 - mu_g ** 2)
Br_cmb_s, _, Bs_cmb_s = seuren_B_sph(np.ones_like(mu_g), mu_g)
Br_rms_seuren_mT = 4.0 * math.sqrt(0.5 * np.sum(w_mu_g * (Br_cmb_s ** 2)))
uphi_int_s = sin_g * legval(np.abs(mu_g), c_full)
dzeta_ds_s = -(sin_g / np.abs(mu_g)) * legval(np.abs(mu_g), dc_full)


def bl_4x4_torques(Ek, Em, Le, sr=5e-5, sigma_d=-0.205):
    lam = sigma_d + 1j * omega1_ta
    nu_t = Ek / Le
    eta_t = Em / Le
    bphi_int = (sin_g * Bs_cmb_s / lam) * dzeta_ds_s
    bphi_0 = np.zeros(len(mu_g), dtype=complex)
    duphi_dz_0 = np.zeros(len(mu_g), dtype=complex)
    for i in range(len(mu_g)):
        muv = mu_g[i]
        Br = Br_cmb_s[i]
        f = 2.0 * muv / Le
        M8 = np.zeros((8, 8), dtype=complex)
        M8[0, 4] = 1.0; M8[1, 5] = 1.0; M8[2, 6] = 1.0; M8[3, 7] = 1.0
        M8[4, 0] = lam / nu_t;  M8[4, 1] = f / nu_t;   M8[4, 6] = Br / nu_t
        M8[5, 0] = -f / nu_t;   M8[5, 1] = lam / nu_t; M8[5, 7] = Br / nu_t
        M8[6, 2] = lam / eta_t; M8[6, 4] = Br / eta_t
        M8[7, 3] = lam / eta_t; M8[7, 5] = Br / eta_t
        ev, evec = np.linalg.eig(M8)
        idx_d = np.where(ev.real < 0)[0]
        V = evec[:, idx_d]
        A_bc = np.zeros((4, 4), dtype=complex)
        A_bc[0, :] = V[0, :]
        A_bc[1, :] = V[1, :]
        A_bc[2, :] = V[2, :] - sr * V[6, :]
        A_bc[3, :] = V[3, :] - sr * V[7, :]
        rhs = np.array([-uphi_int_s[i], 0.0, -bphi_int[i], 0.0], dtype=complex)
        coeffs = np.linalg.solve(A_bc, rhs)
        bphi_0[i] = bphi_int[i] + V[2, :] @ coeffs
        duphi_dz_0[i] = V[4, :] @ coeffs
    G_eta_nd = 2.0 * np.pi * np.sum(w_mu_g * sin_g * Br_cmb_s * bphi_0)
    G_nu_nd = (Ek / Le) * 2.0 * np.pi * np.sum(w_mu_g * sin_g * (-duphi_dz_0))
    B0_dim = 4.0e-3
    vA = B0_dim / math.sqrt(MU0 * RHO_AVG)
    u_nd = (0.4e3 / SEC_YR) / vA
    G_eta_u04 = (R_CMB ** 3 * B0_dim ** 2 / MU0) * u_nd * abs(G_eta_nd)
    G_nu_u04 = (R_CMB ** 3 * B0_dim ** 2 / MU0) * u_nd * abs(G_nu_nd)
    return abs(G_nu_nd) / abs(G_eta_nd), G_eta_u04, G_nu_u04


ratio_ref, G_eta_ref_u04, _ = bl_4x4_torques(2e-9, 1e-7, 1e-3, sr=5e-5, sigma_d=-0.205)
ratio_earth, G_eta_earth_u04, G_nu_earth_u04 = bl_4x4_torques(1e-15, 0.7 / (OMEGA * R_CMB ** 2),
                                                              4e-3 / (OMEGA * R_CMB * math.sqrt(MU0 * RHO_AVG)),
                                                              sr=5e-5, sigma_d=0.0)
ratio_seuren_pub = (3.0e14 * math.sqrt(2e-9 / 1e-15)) / 3.1483e16
rel_err_ratio = abs(ratio_ref - ratio_seuren_pub) / ratio_seuren_pub
G_earth_035_5e5 = G_eta_earth_u04 * ((0.35 / Br_rms_seuren_mT) ** 2)
G_earth_063_2e4 = G_eta_earth_u04 * ((0.63 / Br_rms_seuren_mT) ** 2) * (2e-4 / 5e-5)
print(f"\nTheorem 3B — Seuren et al. (2025) 1D Braginsky TA + exact 4x4 Ekman-Hartmann-TLA BL:")
print(f"  1D TA frequency omega1 = {omega1_ta:.5f} (Seuren 3D = 1.027, diff = {(omega1_ta/1.027 - 1)*100:+.2f}%)")
print(f"  Seuren ref Gamma_nu/Gamma_eta: predicted={ratio_ref:.2f} vs published={ratio_seuren_pub:.2f} (err={rel_err_ratio*100:.2f}%)")
print(f"  Fixed-sr conductance distortion factor Em_num/Em_Earth = {1e-7 / (0.7/(OMEGA*R_CMB**2)):.1f}x")
print(f"  Earth TA torque at u_phi=0.4 km/yr (Seuren Br_rms={Br_rms_seuren_mT:.3f} mT, sr=5e-5): {G_eta_earth_u04:.3e} N m")
print(f"  Earth TA torque scaled to Br_rms=0.35..0.63 mT, sr=5e-5..2e-4: [{G_earth_035_5e5:.2e}, {G_earth_063_2e4:.2e}] N m (obs 6-yr = 2.0e17 N m)")
assert rel_err_ratio < 0.02
assert G_earth_035_5e5 < 2.0e17 < G_earth_063_2e4


def solve_seuren_ta_inviscid(Em, Le, sr=5e-5, rb=0.15, Nr=28, L_modes=10):
    eta_t = Em / Le
    x, Dx = cheb_diff(Nr)
    r = 0.5 * (1.0 + rb) + 0.5 * (1.0 - rb) * x
    Dr = (2.0 / (1.0 - rb)) * Dx
    D2r = Dr @ Dr
    nr = Nr + 1
    L_v = [2 * k + 1 for k in range(L_modes)]
    L_p = [2 * k + 2 for k in range(L_modes)]
    L_g = [2 * k + 1 for k in range(L_modes)]
    L_a = [2 * k + 2 for k in range(L_modes)]
    L_max = max(max(L_v), max(L_p), max(L_g), max(L_a))
    mu, w_mu = np.polynomial.legendre.leggauss(2 * L_max + 16)
    sin_th = np.sqrt(1.0 - mu ** 2)
    P_tab, Pp_tab, S_tab = {}, {}, {}
    for l in range(1, L_max + 3):
        c = np.zeros(l + 1); c[l] = 1.0
        P_tab[l] = legval(mu, c); Pp_tab[l] = legval(mu, legder(c)); S_tab[l] = sin_th * Pp_tab[l]
    RR = r[:, None]; MU = mu[None, :]; ST = sin_th[None, :]
    S_r = c_B * (RR ** 2) * (157.0 - 296.0 * (RR ** 2) + 143.0 * (RR ** 4))
    d_rS = c_B * (3.0 * 157.0 * (RR ** 2) - 5.0 * 296.0 * (RR ** 4) + 7.0 * 143.0 * (RR ** 6))
    D2_A0_2 = c_B * (-14.0 * 296.0 * (RR ** 3) + 36.0 * 143.0 * (RR ** 5))
    f_J = -3.0 * D2_A0_2 / (RR ** 2)
    df_J_dr = -3.0 * c_B * (-4144.0 + 3.0 * 5148.0 * (RR ** 2))
    B0r = 6.0 * (S_r / RR) * 0.5 * (3.0 * (MU ** 2) - 1.0)
    B0th = -(d_rS / RR) * (3.0 * ST * MU)
    dJ0s_dr = df_J_dr * MU
    dJ0s_dth = -f_J * ST
    nb = L_modes * nr
    M_L = np.zeros((4 * nb, 4 * nb)); M_R = np.zeros((4 * nb, 4 * nb))
    def idx(blk, k): return slice(blk * nb + k * nr, blk * nb + (k + 1) * nr)
    def norm_S(l): return 2.0 * l * (l + 1) / (2.0 * l + 1.0)
    dS_dth = {l: l * (l + 1) * P_tab[l] - mu * Pp_tab[l] for l in range(1, L_max + 3)}
    sin_d_Pp_dth = {l: l * (l + 1) * P_tab[l] - 2.0 * mu * Pp_tab[l] for l in range(1, L_max + 3)}
    for i, l in enumerate(L_v):
        sl_i = idx(0, i); M_R[sl_i, sl_i] = np.eye(nr)
        for j, lp in enumerate(L_p):
            if abs(l - lp) > 1: continue
            sl_j = idx(1, j)
            c_ur = np.sum(w_mu * S_tab[l] * (sin_th * P_tab[lp])) / norm_S(l)
            c_uth = np.sum(w_mu * S_tab[l] * (mu * S_tab[lp])) / norm_S(l)
            if abs(c_ur) > 1e-12:  M_L[sl_i, sl_j] += np.diag(-(2.0 / Le) * lp * (lp + 1) * c_ur / (r ** 2))
            if abs(c_uth) > 1e-12: M_L[sl_i, sl_j] += np.diag(+(2.0 / Le) * c_uth / r) @ Dr
        for j, lp in enumerate(L_g):
            if abs(l - lp) > 2: continue
            sl_j = idx(2, j)
            c_r = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0r * S_tab[lp][None, :], axis=1) / norm_S(l)
            c_th = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0th * (lp * (lp + 1) * P_tab[lp][None, :]), axis=1) / norm_S(l)
            if np.max(np.abs(c_r)) > 1e-12:  M_L[sl_i, sl_j] += np.diag(c_r) @ Dr + np.diag(c_r / r)
            if np.max(np.abs(c_th)) > 1e-12: M_L[sl_i, sl_j] += np.diag(c_th / r)
    for i, l in enumerate(L_p):
        sl_i = idx(1, i); D2_l = D2r - np.diag(l * (l + 1) / (r ** 2))
        M_R[sl_i, sl_i] = np.diag(-1.0 / r) @ D2_l
        for j, lp in enumerate(L_v):
            if abs(l - lp) > 1: continue
            sl_j = idx(0, j)
            c_dr = np.sum(w_mu * S_tab[l] * (mu * S_tab[lp])) / norm_S(l)
            c_dth = np.sum(w_mu * S_tab[l] * (sin_th * dS_dth[lp])) / norm_S(l)
            if abs(c_dr) > 1e-12:  M_L[sl_i, sl_j] += (+(2.0 / Le) * c_dr) * Dr
            if abs(c_dth) > 1e-12: M_L[sl_i, sl_j] += np.diag(-(2.0 / Le) * c_dth / r)
        for j, lp in enumerate(L_a):
            if abs(l - lp) > 2: continue
            sl_j = idx(3, j); D2_lp = D2r - np.diag(lp * (lp + 1) / (r ** 2))
            Op_dJ_r = np.diag(1.0 / r) @ (Dr @ D2_lp) - np.diag(2.0 / (r ** 2)) @ D2_lp
            c_Br = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0r * S_tab[lp][None, :], axis=1) / norm_S(l)
            c_Bth = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0th * sin_d_Pp_dth[lp][None, :], axis=1) / norm_S(l)
            if np.max(np.abs(c_Br)) > 1e-12:  M_L[sl_i, sl_j] += -(np.diag(c_Br) @ Op_dJ_r)
            if np.max(np.abs(c_Bth)) > 1e-12: M_L[sl_i, sl_j] += -(np.diag(c_Bth / (r ** 2)) @ D2_lp)
            c_J1 = np.sum(w_mu[None, :] * S_tab[l][None, :] * (RR * ST * dJ0s_dr) * (lp * (lp + 1) * P_tab[lp][None, :]), axis=1) / norm_S(l)
            c_J2 = np.sum(w_mu[None, :] * S_tab[l][None, :] * (RR * ST * dJ0s_dth) * S_tab[lp][None, :], axis=1) / norm_S(l)
            if np.max(np.abs(c_J1)) > 1e-12: M_L[sl_i, sl_j] += np.diag(c_J1 / (r ** 2))
            if np.max(np.abs(c_J2)) > 1e-12: M_L[sl_i, sl_j] += -np.diag(c_J2 / (r ** 2)) @ Dr
    for i, l in enumerate(L_g):
        sl_i = idx(2, i); M_R[sl_i, sl_i] = np.eye(nr)
        M_L[sl_i, sl_i] += eta_t * (D2r + np.diag(2.0 / r) @ Dr - np.diag(l * (l + 1) / (r ** 2)))
        for j, lp in enumerate(L_v):
            if abs(l - lp) > 2: continue
            sl_j = idx(0, j)
            c_r = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0r * S_tab[lp][None, :], axis=1) / norm_S(l)
            c_th = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0th * sin_d_Pp_dth[lp][None, :], axis=1) / norm_S(l)
            if np.max(np.abs(c_r)) > 1e-12:  M_L[sl_i, sl_j] += np.diag(c_r) @ Dr - np.diag(c_r / r)
            if np.max(np.abs(c_th)) > 1e-12: M_L[sl_i, sl_j] += np.diag(c_th / r)
    for i, l in enumerate(L_a):
        sl_i = idx(3, i); M_R[sl_i, sl_i] = np.eye(nr)
        M_L[sl_i, sl_i] += eta_t * (D2r - np.diag(l * (l + 1) / (r ** 2)))
        for j, lp in enumerate(L_p):
            if abs(l - lp) > 2: continue
            sl_j = idx(1, j)
            c_ur = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0th * (lp * (lp + 1) * P_tab[lp][None, :]), axis=1) / norm_S(l)
            c_uth = np.sum(w_mu[None, :] * S_tab[l][None, :] * B0r * S_tab[lp][None, :], axis=1) / norm_S(l)
            if np.max(np.abs(c_ur)) > 1e-12:  M_L[sl_i, sl_j] += np.diag(c_ur / r)
            if np.max(np.abs(c_uth)) > 1e-12: M_L[sl_i, sl_j] += np.diag(c_uth) @ Dr
    for i, l in enumerate(L_p):
        for row_r in (0, Nr):
            row_idx = 1 * nb + i * nr + row_r
            M_L[row_idx, :] = 0.0; M_R[row_idx, :] = 0.0; M_L[row_idx, row_idx] = 1.0
    for i, l in enumerate(L_g):
        sl_i = idx(2, i); row_top = 2 * nb + i * nr
        M_L[row_top, :] = 0.0; M_R[row_top, :] = 0.0
        M_L[row_top, sl_i] = sr * Dr[0, :]; M_L[row_top, row_top] += 1.0 + sr
        for j, lp in enumerate(L_v):
            if abs(l - lp) > 2: continue
            c_emf = np.sum(w_mu * S_tab[l] * B0r[0, :] * S_tab[lp]) / norm_S(l)
            if abs(c_emf) > 1e-12: M_L[row_top, 0 * nb + j * nr] += (sr / eta_t) * c_emf
        row_bot = 2 * nb + i * nr + Nr
        M_L[row_bot, :] = 0.0; M_R[row_bot, :] = 0.0; M_L[row_bot, row_bot] = 1.0
    for i, l in enumerate(L_a):
        sl_i = idx(3, i); row_top = 3 * nb + i * nr
        M_L[row_top, :] = 0.0; M_R[row_top, :] = 0.0
        M_L[row_top, sl_i] = (1.0 + sr * l) * Dr[0, :] + sr * (1.0 + 0.5 * sr * l) * D2r[0, :]
        M_L[row_top, row_top] += l - sr * (1.0 + 0.5 * sr * l) * l * (l + 1)
        for j, lp in enumerate(L_p):
            if abs(l - lp) > 2: continue
            c_pemf = np.sum(w_mu * S_tab[l] * B0r[0, :] * S_tab[lp]) / norm_S(l)
            if abs(c_pemf) > 1e-12: M_L[row_top, idx(1, j)] += (sr / eta_t) * c_pemf * Dr[0, :]
        row_bot = 3 * nb + i * nr + Nr
        M_L[row_bot, :] = 0.0; M_R[row_bot, :] = 0.0
        M_L[row_bot, sl_i] = Dr[Nr, :]; M_L[row_bot, row_bot] += -(l + 1.0) / rb
    sig_t = 1j * 1.03
    perm4 = np.array([blk * nb + lm * nr + ri for lm in range(L_modes) for blk in range(4) for ri in range(nr)], dtype=np.intp)
    inv_perm4 = np.empty_like(perm4)
    inv_perm4[perm4] = np.arange(4 * nb)
    lu_t, ipiv_t, kl_t, ku_t = _banded_lu_solve_factory((M_L - sig_t * M_R)[np.ix_(perm4, perm4)])
    OPinv_t = LinearOperator((4 * nb, 4 * nb),
                             matvec=lambda v: zgbtrs(lu_t, kl_t, ku_t, v[perm4].astype(np.complex128, copy=False), ipiv_t)[0][inv_perm4],
                             dtype=np.complex128)
    evals_t, evecs_t = eigs(csc_matrix(M_L), k=6, M=csc_matrix(M_R), sigma=sig_t, OPinv=OPinv_t, which="LM")
    idx_best = int(np.argmin(np.abs(evals_t.imag - 1.03)))
    lam = evals_t[idx_best]; vec = evecs_t[:, idx_best]
    bphi_cmb = sum(vec[2 * nb + i * nr] * S_tab[l] for i, l in enumerate(L_g))
    br_cmb = sum((l * (l + 1)) * vec[3 * nb + i * nr] * P_tab[l] for i, l in enumerate(L_a))
    br_rms = math.sqrt(0.5 * np.sum(w_mu * np.abs(br_cmb) ** 2))
    Gamma_nd = 2.0 * np.pi * np.sum(w_mu * sin_th * B0r[0, :] * bphi_cmb)
    B0_dim = 4.0e-3
    G_60nT = (R_CMB ** 3 * B0_dim / MU0) * 60e-9 * (abs(Gamma_nd) / br_rms)
    u_eq = sum(vec[0 * nb + i * nr : 0 * nb + (i + 1) * nr] * legval(0.0, legder(np.eye(1, l + 1, l)[0])) for i, l in enumerate(L_v))
    u_nd_04 = (0.4e3 / SEC_YR) / (B0_dim / math.sqrt(MU0 * RHO_AVG))
    G_u04 = (R_CMB ** 3 * B0_dim ** 2 / MU0) * u_nd_04 * (abs(Gamma_nd) / np.max(np.abs(u_eq)))
    br_u04 = B0_dim * u_nd_04 * (br_rms / np.max(np.abs(u_eq))) * 1e9
    return lam.imag, lam.real, G_60nT, G_u04, br_u04


w_ref_2d, s_ref_2d, g60_ref_2d, gu_ref_2d, bru_ref_2d = solve_seuren_ta_inviscid(1e-7, 1e-3)
w_le4_2d, s_le4_2d, g60_le4_2d, gu_le4_2d, bru_le4_2d = solve_seuren_ta_inviscid(1e-7, 1e-4)
print(f"  2D inviscid-limit (Ek->0+) Seuren TA Le-inversion test (Em=1e-7):")
print(f"    Le=1e-3: w={w_ref_2d:.4f}, G(60nT)={g60_ref_2d:.3e} Nm, G(0.4km/yr)={gu_ref_2d:.3e} Nm, br(0.4)={bru_ref_2d:.2f} nT")
print(f"    Le=1e-4: w={w_le4_2d:.4f}, G(60nT)={g60_le4_2d:.3e} Nm, G(0.4km/yr)={gu_le4_2d:.3e} Nm, br(0.4)={bru_le4_2d:.2f} nT")
assert g60_le4_2d > g60_ref_2d
assert abs(gu_ref_2d - G_eta_ref_u04) / G_eta_ref_u04 < 0.05

# Verify 1D Ohm-TLA dissipation sign identity
Nr_1d = 28; rb_1d = 0.96
x1, Dx1 = cheb_diff(Nr_1d)
Dr1 = (2.0 / (1.0 - rb_1d)) * Dx1; D2r1 = Dr1 @ Dr1
nr1 = Nr_1d + 1
ML1 = np.zeros((2 * nr1, 2 * nr1)); MR1 = np.eye(2 * nr1)
Le1, Em1, B1, sr1 = 1e-4, 1e-9, 0.35, 5e-5
ML1[:nr1, nr1:] = (Le1 ** 2 * B1) * Dr1
ML1[nr1:, :nr1] = B1 * Dr1
ML1[nr1:, nr1:] = Em1 * D2r1
ML1[nr1, :] = 0.0; MR1[nr1, :] = 0.0
ML1[nr1, nr1:] = sr1 * Dr1[0, :]; ML1[nr1, nr1] += 1.0; ML1[nr1, 0] += sr1 * B1 / Em1
ML1[nr1 + Nr_1d, :] = 0.0; MR1[nr1 + Nr_1d, :] = 0.0; ML1[nr1 + Nr_1d, nr1 + Nr_1d] = 1.0
ev1 = eig(ML1, MR1)[0]
ev1 = ev1[np.isfinite(ev1)]
assert np.max(ev1.real) < 1e-12


# =============================================================================
# PART 3: THEOREM 4 — INSULATING CONTROL & PARAMETER SENSITIVITY STUDY
# =============================================================================
print("\n" + "=" * 78)
print("PART 3: 2D MAC-WAVE INSULATING CONTROL & PARAMETER SENSITIVITY STUDY")
print("=" * 78)


def pick_mode(modes, dom_l=2, P_min=40.0, P_max=90.0, Q_min=0.90, max_ke=0.20, prefer_closest_60=False):
    cands = [m for m in modes if m["dom_l"] == dom_l and m["Q"] > Q_min
             and P_min <= m["P_yr"] <= P_max and m["KE_frac"] < max_ke]
    if prefer_closest_60 or dom_l != 2:
        return min(cands, key=lambda m: abs(m["P_yr"] - 60.0))
    return max(cands, key=lambda m: m["g10f"])


# 3A. Insulating-mantle control (sr=0) vs conducting Ohm-TLA (sr=5e-5) at H=140 km, Br=0.35 mT
print("3A. Insulating-mantle control (sr=0) vs conducting Ohm-TLA (sr=5e-5) at H=140 km, Br=0.35 mT:")
m_ins_246_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.46,  eta=0.7, sr=0.0,  Br_rms_mT=0.35, Nr=20, L_modes=14, n_eigs=20))
m_ins_246_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.46,  eta=0.7, sr=0.0,  Br_rms_mT=0.35, Nr=26, L_modes=18, n_eigs=16))
m_ins_236_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.364, eta=0.7, sr=0.0,  Br_rms_mT=0.35, Nr=20, L_modes=14, n_eigs=20))
m_ins_236_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.364, eta=0.7, sr=0.0,  Br_rms_mT=0.35, Nr=26, L_modes=18, n_eigs=16))
m_cnd_246_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.46,  eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=20, L_modes=14, n_eigs=20))
m_cnd_246_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.46,  eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=26, L_modes=18, n_eigs=16))
m_cnd_2457_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.457, eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=20, L_modes=14, n_eigs=20))
m_cnd_2457_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=2.457, eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=26, L_modes=18, n_eigs=16))
# Also track the gravest conducting n=1 MAC branch (converted by mantle braking from the insulating n=1 hybrid TA/MC shell mode)
m_cnd_n1_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=1.908, eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=20, L_modes=14, n_eigs=20), prefer_closest_60=True)
m_cnd_n1_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=1.908, eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=26, L_modes=18, n_eigs=16), prefer_closest_60=True)

for lbl, ml, mh in [
    ("Insulating sr=0,    N/Om=2.460 (n=2 MAC)", m_ins_246_lo, m_ins_246_hi),
    ("Insulating sr=0,    N/Om=2.364 (n=2 MAC)", m_ins_236_lo, m_ins_236_hi),
    ("Conducting sr=5e-5, N/Om=2.460 (n=2 MAC)", m_cnd_246_lo, m_cnd_246_hi),
    ("Conducting sr=5e-5, N/Om=2.457 (n=2 MAC)", m_cnd_2457_lo, m_cnd_2457_hi),
    ("Conducting sr=5e-5, N/Om=1.908 (n=1 MAC)", m_cnd_n1_lo,  m_cnd_n1_hi),
]:
    err_P = abs(mh["P_yr"] - ml["P_yr"]) / mh["P_yr"]
    print(f"  {lbl}: (20,14) P={ml['P_yr']:5.2f} yr, Q={ml['Q']:.2f} | "
          f"(26,18) P={mh['P_yr']:5.2f} yr, Q={mh['Q']:.2f} (dP={err_P*100:.2f}%), "
          f"g10f={mh['g10f']:.3f}, eq={mh['eq_frac']:.2f}, KE={mh['KE_frac']*100:.1f}%, G(100nT)={mh['Gamma_100nT']:.2e} Nm "
          f"(dLOD={mh['dLOD_100nT_ms']:.2f} ms), u(3e17)={mh['u_req_3e17']:.1f}")
    assert ml["sigma_nd"] < 0 and mh["sigma_nd"] < 0 and err_P < 0.01
    assert mh["KE_frac"] < 0.06 and mh["ME_frac"] + mh["PE_frac"] > 0.94

mantle_shift_pct = (2.457 / 2.364 - 1.0) * 100.0
print(f"  -> Mantle-conductance shift of continuous n=2 60-yr locus at Br=0.35 mT: 2.364 -> 2.457 ({mantle_shift_pct:+.2f}%)")
print(f"  -> Equatorial CMB u_phi trapping by mantle conductance: eq_frac {m_ins_236_hi['eq_frac']:.2f} (sr=0) -> {m_cnd_2457_hi['eq_frac']:.2f} (sr=5e-5)")
print(f"  -> Gravest conducting n=1 MAC branch at Br=0.35 mT: N60/Om=1.908 (P={m_cnd_n1_lo['P_yr']:.2f}/{m_cnd_n1_hi['P_yr']:.2f} yr, Q={m_cnd_n1_hi['Q']:.2f}, dLOD={m_cnd_n1_hi['dLOD_100nT_ms']:.2f} ms)")
assert abs(m_ins_246_lo["P_yr"] - 57.62) < 0.05
assert abs(m_cnd_246_lo["P_yr"] - 59.94) < 0.05
assert abs(m_ins_236_lo["P_yr"] - 60.0) < 0.15
assert abs(m_cnd_2457_lo["P_yr"] - 60.0) < 0.15
assert abs(m_cnd_n1_lo["P_yr"] - 60.0) < 0.15
assert 3.5 < mantle_shift_pct < 4.5
assert m_ins_236_hi["eq_frac"] < 0.40 and m_cnd_2457_hi["eq_frac"] > 0.90

# Additional conducting convergence checks at H=100, 200 km (Br=0.35 mT)
print("\nAdditional two-resolution checks at Br=0.35 mT, sr=5e-5 (H=100, 200 km):")
for H_km, N_om in [(100.0, 2.61), (200.0, 2.28)]:
    m_lo = pick_mode(solve_mac_2d(H_km=H_km, N_over_Om=N_om, eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=20, L_modes=14))
    m_hi = pick_mode(solve_mac_2d(H_km=H_km, N_over_Om=N_om, eta=0.7, sr=5e-5, Br_rms_mT=0.35, Nr=26, L_modes=18))
    err_P = abs(m_hi["P_yr"] - m_lo["P_yr"]) / m_hi["P_yr"]
    print(f"  H={H_km:3.0f} km, N/Om={N_om:4.2f}: (20,14) P={m_lo['P_yr']:5.2f} yr, Q={m_lo['Q']:.2f} | "
          f"(26,18) P={m_hi['P_yr']:5.2f} yr, Q={m_hi['Q']:.2f} (dP={err_P*100:.2f}%), "
          f"g10f={m_hi['g10f']:.3f}, eq={m_hi['eq_frac']:.2f}, G(100nT)={m_hi['Gamma_100nT']:.2e} Nm "
          f"(dLOD={m_hi['dLOD_100nT_ms']:.2f} ms), u(3e17)={m_hi['u_req_3e17']:.1f} km/yr")
    assert err_P < 0.01

# 3B. Inverse-buoyancy scaling P*(N/Om) at H=140 km, Br=0.35 mT & boundary exclusions
print("\n3B. Inverse-buoyancy scaling P*(N/Om) at H=140 km, eta=0.7, Br=0.35 mT (sr=5e-5):")
prods = []
for N_om in [1.0, 1.5, 2.0, 2.46, 2.8, 3.2]:
    m = max(solve_mac_2d(H_km=140.0, N_over_Om=N_om, eta=0.7, sr=5e-5, Br_rms_mT=0.35,
                         Nr=20, L_modes=14, n_eigs=16, target_P_yr=60.0 if abs(N_om - 2.46) < 1e-9 else 147.0 / N_om),
            key=lambda m: m["g10f"])
    assert m["sigma_nd"] < 0
    prod = m["P_yr"] * N_om
    prods.append(prod)
    print(f"  N/Om={N_om:4.2f} -> P={m['P_yr']:6.2f} yr | P*(N/Om)={prod:6.2f} yr | Q={m['Q']:.2f} | g10f={m['g10f']:.3f} | eq={m['eq_frac']:.2f}")
assert max(prods) - min(prods) < 3.0

m_thin = max(solve_mac_2d(H_km=60.0, N_over_Om=1.20, eta=0.7, sr=5e-5,
                          Nr=18, L_modes=12, n_eigs=12, target_P_yr=80.0), key=lambda m: m["g10f"])
m_smks = max([m for m in solve_mac_2d(H_km=300.0, N_over_Om=7.0, eta=0.7, sr=5e-5,
                                      Nr=24, L_modes=16, n_eigs=12, target_P_yr=7.0) if m["Q"] > 0.5],
             key=lambda m: m["g10f"])
m_lowk = max(solve_mac_2d(H_km=140.0, N_over_Om=1.93, eta=1.6, sr=5e-5,
                          Nr=20, L_modes=14, n_eigs=12, target_P_yr=55.0), key=lambda m: m["g10f"])
print(f"\nBoundary exclusion checks:")
print(f"  Thin layer (H=60 km, N/Om=1.2, eta=0.7):   P={m_thin['P_yr']:.2f} yr, Q={m_thin['Q']:.2f} (< 1 overdamped!)")
print(f"  SmKS layer (H=300 km, N/Om=7.0, eta=0.7):  P={m_smks['P_yr']:.2f} yr (<< 60 yr!), Q={m_smks['Q']:.2f}")
print(f"  Low-sigma  (H=140 km, N/Om=1.93, eta=1.6): P={m_lowk['P_yr']:.2f} yr, Q={m_lowk['Q']:.2f}, u(3e17)={m_lowk['u_req_3e17']:.1f} km/yr")
assert m_thin["Q"] < 0.7 and m_smks["P_yr"] < 10.0

# 3C. Separable 1D thin-layer MAC parameter sensitivity study (NOT claiming Buffett setup match)
print("\n3C. Separable 1D thin-layer MAC sensitivity study Eq. (20a-b) (H=140 km; Buffett gap unexplained):")
mu_dip = horizontal_mac_eigs("dipole", 55)
mu_uni = horizontal_mac_eigs("uniform", 65)
assert abs(mu_dip[0] - 18.0) < 1e-8 and abs(mu_dip[1] - 60.0) < 1e-6
assert abs(mu_uni[0] - 12.543) < 0.01 and abs(mu_uni[1] - 44.732) < 0.02
print(f"  Horizontal eigenvalues mu_lat: dipole l=2 -> {mu_dip[0]:.3f}, l=4 -> {mu_dip[1]:.3f} (ratio sqrt={math.sqrt(mu_dip[1]/mu_dip[0]):.3f})")
print(f"                                 uniform 1st -> {mu_uni[0]:.3f}, 2nd -> {mu_uni[1]:.3f} (ratio sqrt={math.sqrt(mu_uni[1]/mu_uni[0]):.3f})")

n60_1d_vals = {}
for lbl, mu_l, Br_mT, eta_v, prof in [
    ("dipole  l=2 | lin N^2 | Br=0.35 | eta=0.7", mu_dip[0], 0.35, 0.7, "linear"),
    ("dipole  l=2 | lin N^2 | Br=0.62 | eta=0.7", mu_dip[0], 0.62, 0.7, "linear"),
    ("dipole  l=2 | const N | Br=0.62 | eta=0.7", mu_dip[0], 0.62, 0.7, "const"),
    ("dipole  l=2 | const N | Br=0.65 | eta=0.7", mu_dip[0], 0.65, 0.7, "const"),
    ("dipole  l=4 | lin N^2 | Br=0.62 | eta=0.7", mu_dip[1], 0.62, 0.7, "linear"),
    ("dipole  l=4 | lin N   | Br=0.62 | eta=0.7", mu_dip[1], 0.62, 0.7, "linear_N"),
    ("uniform 1st | const N | Br=0.62 | eta=0.7", mu_uni[0], 0.62, 0.7, "const"),
    ("uniform 1st | lin N^2 | Br=0.62 | eta=0.7", mu_uni[0], 0.62, 0.7, "linear"),
    ("uniform 1st | lin N   | Br=0.62 | eta=0.7", mu_uni[0], 0.62, 0.7, "linear_N"),
    ("uniform 2nd | lin N^2 | Br=0.62 | eta=0.7", mu_uni[1], 0.62, 0.7, "linear"),
    ("uniform 2nd | lin N   | Br=0.62 | eta=0.7", mu_uni[1], 0.62, 0.7, "linear_N"),
]:
    n60_1d, p_1d, q_1d = find_1d_N60(140.0, Br_mT, mu_l, eta_v, prof)
    n60_1d_vals[lbl] = n60_1d
    print(f"  1D | {lbl} -> N60/Om = {n60_1d:.3f} (Q={q_1d:.2f})")
    assert abs(p_1d - 60.0) < 0.05

# Verify exact 1D inverse-field and inverse-sqrt(mu_lat) scaling laws
rat_Br = n60_1d_vals["dipole  l=2 | lin N^2 | Br=0.62 | eta=0.7"] / n60_1d_vals["dipole  l=2 | lin N^2 | Br=0.35 | eta=0.7"]
rat_mu = n60_1d_vals["dipole  l=4 | lin N^2 | Br=0.62 | eta=0.7"] / n60_1d_vals["dipole  l=2 | lin N^2 | Br=0.62 | eta=0.7"]
assert abs(rat_Br - (0.35 / 0.62)) < 1e-3
assert abs(rat_mu - math.sqrt(18.0 / 60.0)) < 1e-3

# 3D. 2D solve_mac_2d parameter sensitivity study (exact cause of gap to Buffett's 0.74-0.84 unexplained)
print("\n3D. 2D solve_mac_2d parameter sensitivity study (H=140 km, dipolar B0; Buffett gap unexplained):")
sensitivity_2d = [
    ("Case A0:  Baseline cond  (sr=5e-5, Br=0.35, l=2 n=2, linN2, b=0)", 2.457, dict(sr=5e-5, Br_rms_mT=0.35, eta=0.7, N_profile="linear",   bot_bphi_bc="dirichlet"),  2, False),
    ("Case A0b: Gravest cond   (sr=5e-5, Br=0.35, l=2 n=1, linN2, b=0)", 1.908, dict(sr=5e-5, Br_rms_mT=0.35, eta=0.7, N_profile="linear",   bot_bphi_bc="dirichlet"),  2, True),
    ("Case A1:  Insulating     (sr=0,    Br=0.35, l=2,     linN2, b=0)", 2.364, dict(sr=0.0,  Br_rms_mT=0.35, eta=0.7, N_profile="linear",   bot_bphi_bc="dirichlet"),  2, False),
    ("Case B1:  Higher Br      (sr=0,    Br=0.62, l=2,     linN2, b=0)", 1.290, dict(sr=0.0,  Br_rms_mT=0.62, eta=0.7, N_profile="linear",   bot_bphi_bc="dirichlet"),  2, False),
    ("Case B2:  Uniform N, l=2 (sr=0,    Br=0.62, l=2,     const, b=0)", 0.885, dict(sr=0.0,  Br_rms_mT=0.62, eta=0.7, N_profile="const",    bot_bphi_bc="dirichlet"),  2, False),
    ("Case B3:  Uniform N, l=2 (sr=0,    Br=0.65, l=2,     const, b=0)", 0.838, dict(sr=0.0,  Br_rms_mT=0.65, eta=0.7, N_profile="const",    bot_bphi_bc="dirichlet"),  2, False),
    ("Case B4:  Cond base Eth0 (sr=0,    Br=0.62, l=2,     linN2, E=0)", 1.307, dict(sr=0.0,  Br_rms_mT=0.62, eta=0.7, N_profile="linear",   bot_bphi_bc="conducting"), 2, False),
    ("Case C1:  Mode l=4 linN2 (sr=0,    Br=0.62, l=4,     linN2, b=0)", 0.733, dict(sr=0.0,  Br_rms_mT=0.62, eta=0.7, N_profile="linear",   bot_bphi_bc="dirichlet"),  4, True),
    ("Case C2:  Mode l=4 linN  (sr=0,    Br=0.62, l=4,     linN,  b=0)", 0.923, dict(sr=0.0,  Br_rms_mT=0.62, eta=0.7, N_profile="linear_N", bot_bphi_bc="dirichlet"),  4, True),
    ("Case C3:  Mode l=4 Eth0  (sr=0,    Br=0.62, l=4,     linN,  E=0)", 0.875, dict(sr=0.0,  Br_rms_mT=0.62, eta=0.7, N_profile="linear_N", bot_bphi_bc="conducting"), 4, True),
]
for lbl, N60, kw, dl, p60 in sensitivity_2d:
    modes = solve_mac_2d(H_km=140.0, N_over_Om=N60, Nr=20, L_modes=14, n_eigs=20, target_P_yr=60.0, **kw)
    m = pick_mode(modes, dom_l=dl, prefer_closest_60=p60)
    assert abs(m["P_yr"] - 60.0) < 0.15 and m["sigma_nd"] < 0 and m["KE_frac"] < 0.20
    print(f"  {lbl:65s} | N60={N60:.3f} | P={m['P_yr']:5.2f} yr, Q={m['Q']:.2f}, dom_l={m['dom_l']}, g10f={m['g10f']:.3f}, KE={m['KE_frac']*100:.1f}%")

# High-res (26,18) convergence checks on Case B3 (l=2, const N, Br=0.65), Case B4 (l=2, E_th=0), and Case C1 (l=4, lin N^2, Br=0.62)
m_c65_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=0.838, Br_rms_mT=0.65, sr=0.0, N_profile="const",
                                  Nr=20, L_modes=14, n_eigs=20, target_P_yr=60.0), dom_l=2)
m_c65_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=0.838, Br_rms_mT=0.65, sr=0.0, N_profile="const",
                                  Nr=26, L_modes=18, n_eigs=16, target_P_yr=60.0), dom_l=2)
err_c65 = abs(m_c65_hi["P_yr"] - m_c65_lo["P_yr"]) / m_c65_hi["P_yr"]
print(f"  High-res check Case B3 (l=2, const N, Br=0.65, N=0.838): (20,14) P={m_c65_lo['P_yr']:.2f}, Q={m_c65_lo['Q']:.2f} | "
      f"(26,18) P={m_c65_hi['P_yr']:.2f}, Q={m_c65_hi['Q']:.2f} (dP={err_c65*100:.2f}%)")
assert err_c65 < 0.015

m_b4_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=1.307, Br_rms_mT=0.62, sr=0.0, bot_bphi_bc="conducting",
                                 Nr=20, L_modes=14, n_eigs=20, target_P_yr=60.0), dom_l=2)
m_b4_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=1.307, Br_rms_mT=0.62, sr=0.0, bot_bphi_bc="conducting",
                                 Nr=26, L_modes=18, n_eigs=16, target_P_yr=60.0), dom_l=2)
err_b4 = abs(m_b4_hi["P_yr"] - m_b4_lo["P_yr"]) / m_b4_hi["P_yr"]
print(f"  High-res check Case B4 (l=2, Eth=0,   Br=0.62, N=1.307): (20,14) P={m_b4_lo['P_yr']:.2f}, Q={m_b4_lo['Q']:.2f} | "
      f"(26,18) P={m_b4_hi['P_yr']:.2f}, Q={m_b4_hi['Q']:.2f} (dP={err_b4*100:.2f}%)")
assert err_b4 < 0.01

m_l4_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=0.733, Br_rms_mT=0.62, sr=0.0,
                                 Nr=26, L_modes=18, n_eigs=20, target_P_yr=60.0), dom_l=4)
m_l4_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=0.733, Br_rms_mT=0.62, sr=0.0,
                                 Nr=20, L_modes=14, n_eigs=20, target_P_yr=60.0), dom_l=4)
err_l4 = abs(m_l4_hi["P_yr"] - m_l4_lo["P_yr"]) / m_l4_hi["P_yr"]
print(f"  High-res check Case C1 (l=4, linN2,   Br=0.62, N=0.733): (20,14) P={m_l4_lo['P_yr']:.2f}, Q={m_l4_lo['Q']:.2f} | "
      f"(26,18) P={m_l4_hi['P_yr']:.2f}, Q={m_l4_hi['Q']:.2f} (dP={err_l4*100:.2f}%)")
assert err_l4 < 0.005

# 3E. Full (Br_rms, H, N(r), l) -> N60/Omega -> Eq. (5) Q_CMB sensitivity map
print("\n3E. Full (Br_rms, H, N(r), l) sensitivity map & Eq. (5) Q_CMB fine-tuning (Davies et al. 2015 Table 1):")
sens_rows = [
    ("Br=0.30 mT | H=140 | l=2 | linN2 | sr=0   ", 140.0, 0.30, 0.0,  2, "linear", 2.774),
    ("Br=0.30 mT | H=140 | l=2 | linN2 | sr=5e-5", 140.0, 0.30, 5e-5, 2, "linear", 2.888),
    ("Br=0.35 mT | H=140 | l=2 | linN2 | sr=0   ", 140.0, 0.35, 0.0,  2, "linear", 2.364),
    ("Br=0.35 mT | H=140 | l=2 | linN2 | sr=5e-5", 140.0, 0.35, 5e-5, 2, "linear", 2.457),
    ("Br=0.45 mT | H=140 | l=2 | linN2 | sr=0   ", 140.0, 0.45, 0.0,  2, "linear", 1.823),
    ("Br=0.45 mT | H=140 | l=2 | linN2 | sr=5e-5", 140.0, 0.45, 5e-5, 2, "linear", 1.895),
    ("Br=0.55 mT | H=140 | l=2 | linN2 | sr=0   ", 140.0, 0.55, 0.0,  2, "linear", 1.475),
    ("Br=0.62 mT | H=140 | l=2 | linN2 | sr=0   ", 140.0, 0.62, 0.0,  2, "linear", 1.290),
    ("Br=0.63 mT | H=140 | l=2 | linN2 | sr=0   ", 140.0, 0.63, 0.0,  2, "linear", 1.267),
    ("Br=0.63 mT | H=100 | l=2 | linN2 | sr=0   ", 100.0, 0.63, 0.0,  2, "linear", 1.252),
    ("Br=0.63 mT | H=200 | l=2 | linN2 | sr=0   ", 200.0, 0.63, 0.0,  2, "linear", 1.291),
    ("Br=0.62 mT | H=140 | l=2 | const | sr=0   ", 140.0, 0.62, 0.0,  2, "const",  0.885),
    ("Br=0.65 mT | H=140 | l=2 | const | sr=0   ", 140.0, 0.65, 0.0,  2, "const",  0.838),
    ("Br=0.35 mT | H=140 | l=4 | linN2 | sr=0   ", 140.0, 0.35, 0.0,  4, "linear", 1.351),
    ("Br=0.62 mT | H=140 | l=4 | linN2 | sr=0   ", 140.0, 0.62, 0.0,  4, "linear", 0.733),
]
for lbl, H_km, Br_mT, sr_v, dl, prof, N60 in sens_rows:
    m = pick_mode(solve_mac_2d(H_km=H_km, N_over_Om=N60, Br_rms_mT=Br_mT, sr=sr_v, N_profile=prof,
                               Nr=20, L_modes=14, n_eigs=20, target_P_yr=60.0), dom_l=dl)
    assert abs(m["P_yr"] - 60.0) < 0.15 and m["sigma_nd"] < 0
    f_lo, f_hi, q_lo, q_hi = eq5_heat_flux_summary(N60)
    print(f"  {lbl} | N60={N60:.3f} (P={m['P_yr']:5.2f}, Q={m['Q']:.2f}) | "
          f"1-Q/Qa={f_lo*100:4.1f}-{f_hi*100:4.1f}% | Q_CMB={q_lo:5.2f}-{q_hi:5.2f} TW")

# High-res convergence check on Br=0.63 mT insulating (sr=0) + multi-res bracket for conducting (sr=5e-5)
m_063_ins_lo = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=1.267, Br_rms_mT=0.63, sr=0.0, Nr=20, L_modes=14, n_eigs=20))
m_063_ins_hi = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=1.267, Br_rms_mT=0.63, sr=0.0, Nr=26, L_modes=18, n_eigs=16))
err_063_ins = abs(m_063_ins_hi["P_yr"] - m_063_ins_lo["P_yr"]) / m_063_ins_hi["P_yr"]
f63_lo, f63_hi, q63_lo, q63_hi = eq5_heat_flux_summary(1.267)
print(f"\n  High-res check Br=0.63 mT, sr=0, N=1.267: (20,14) P={m_063_ins_lo['P_yr']:.2f}, Q={m_063_ins_lo['Q']:.2f} | "
      f"(26,18) P={m_063_ins_hi['P_yr']:.2f}, Q={m_063_ins_hi['Q']:.2f} (dP={err_063_ins*100:.2f}%)")
print(f"  -> At Br=0.63 mT (sr=0), Eq. (5) forces 1-Q_CMB/Q_a = {f63_lo*100:.2f}%-{f63_hi*100:.2f}% (Q_CMB={q63_lo:.2f}-{q63_hi:.2f} TW) — ~5% fine-tuning reinstated!")
assert err_063_ins < 0.005
assert 0.045 < f63_lo and f63_hi < 0.052

print("  Conducting Ohm-TLA (sr=5e-5) at Br=0.63 mT, N=1.350 multi-res check (equatorial shear-layer sensitivity):")
n60_cond_est = []
for Nr_c, Lm_c in [(20, 14), (24, 18), (28, 18)]:
    mc = pick_mode(solve_mac_2d(H_km=140.0, N_over_Om=1.350, Br_rms_mT=0.63, sr=5e-5, Nr=Nr_c, L_modes=Lm_c, n_eigs=16))
    n60_est = 1.350 * (mc["P_yr"] / 60.0)
    n60_cond_est.append(n60_est)
    print(f"    ({Nr_c},{Lm_c}): P={mc['P_yr']:.2f} yr, Q={mc['Q']:.2f}, eq={mc['eq_frac']:.2f} -> implied N60~{n60_est:.3f}")
f_c_lo, _, _, q_c_hi = eq5_heat_flux_summary(min(n60_cond_est))
_, f_c_hi, q_c_lo, _ = eq5_heat_flux_summary(max(n60_cond_est))
print(f"    -> Conducting Br=0.63 mT locus bracket: N60/Om in [{min(n60_cond_est):.2f}, {max(n60_cond_est):.2f}] "
      f"(1-Q/Qa ~ {f_c_lo*100:.1f}%-{f_c_hi*100:.1f}%, Q_CMB={q_c_lo:.2f}-{q_c_hi:.2f} TW)")
assert 1.28 < min(n60_cond_est) and max(n60_cond_est) < 1.42


# =============================================================================
# PART 4: THEOREM 5 — LINEAR MAGNETO-ROTATING DOUBLE-DIFFUSIVE STABILITY,
#         OBLIQUE (Omega x B0) INVARIANCE & GROWTH-RATE / WAVELENGTH ANISOTROPY
# =============================================================================
print("\n" + "=" * 78)
print("PART 4: LINEAR MAGNETO-ROTATING DOUBLE-DIFFUSIVE STABILITY & (Omega x B0)")
print("=" * 78)

eta_d = 0.7


def ddc_matrix_6x6(kx, ky, kz, NT2, NC2, theta, B_vec):
    k_vec = np.array([kx, ky, kz], dtype=float)
    k2 = float(np.dot(k_vec, k_vec))
    kh = k_vec / math.sqrt(k2)
    ref = np.array([1.0, 0.0, 0.0]) if abs(kh[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(kh, ref); e1 /= np.linalg.norm(e1)
    e2 = np.cross(kh, e1)
    E = np.vstack([e1, e2])
    Om_vec = OMEGA * np.array([-math.sin(theta), 0.0, math.cos(theta)])
    vA_vec = np.array(B_vec, dtype=float) / math.sqrt(MU0 * RHO_CMB)
    omega_A = float(np.dot(k_vec, vA_vec))
    C_cor = np.array([[np.dot(E[i], np.cross(2.0 * Om_vec, E[j])) for j in range(2)] for i in range(2)])
    ez_p = E[:, 2]
    M = np.zeros((6, 6), dtype=complex)
    M[0:2, 0:2] = -nu_earth * k2 * np.eye(2) - C_cor
    M[0:2, 2:4] = 1j * omega_A * np.eye(2)
    M[0:2, 4]   = ez_p
    M[0:2, 5]   = ez_p
    M[2:4, 0:2] = 1j * omega_A * np.eye(2)
    M[2:4, 2:4] = -eta_d * k2 * np.eye(2)
    M[4, 0:2]   = -NT2 * ez_p
    M[4, 4]     = -kappa_T_earth * k2
    M[5, 0:2]   = -NC2 * ez_p
    M[5, 5]     = -kappa_C_earth * k2
    return M


def ddc_poly_roots(kx, ky, kz, NT2, NC2, theta, B_vec):
    k_vec = np.array([kx, ky, kz], dtype=float)
    k2 = float(np.dot(k_vec, k_vec))
    f_h = (kx ** 2 + ky ** 2) / k2
    Om_vec = OMEGA * np.array([-math.sin(theta), 0.0, math.cos(theta)])
    vA_vec = np.array(B_vec, dtype=float) / math.sqrt(MU0 * RHO_CMB)
    wA2 = float(np.dot(k_vec, vA_vec)) ** 2
    wOm2 = 4.0 * (float(np.dot(k_vec, Om_vec)) ** 2) / k2
    P_nu = np.array([1.0, nu_earth * k2])
    P_eta = np.array([1.0, eta_d * k2])
    P_T = np.array([1.0, kappa_T_earth * k2])
    P_C = np.array([1.0, kappa_C_earth * k2])
    Q_m = np.polyadd(np.polymul(P_nu, P_eta), np.array([wA2]))
    P_TC = np.polymul(P_T, P_C)
    poly = np.polyadd(
        np.polyadd(np.polymul(np.polymul(Q_m, Q_m), P_TC), wOm2 * np.polymul(np.polymul(P_eta, P_eta), P_TC)),
        f_h * np.polymul(np.polymul(Q_m, P_eta), np.polyadd(NT2 * P_C, NC2 * P_T))
    )
    return np.roots(poly)


for kv, NT2, NC2, th, Bv in [
    ((1e-2, 2e-2, 0.5e-2), (3 * OMEGA) ** 2, -(0.5 * OMEGA) ** 2, np.pi / 4, (0.28e-3, 3.0e-3, 0.35e-3)),
    ((5e-3, 1e-2, 1e-3), -(1 * OMEGA) ** 2, +(2 * OMEGA) ** 2, np.pi / 2, (0.28e-3, 3.0e-3, 0.35e-3)),
]:
    ev_m = eigvals(ddc_matrix_6x6(*kv, NT2, NC2, th, Bv))
    ev_p = ddc_poly_roots(*kv, NT2, NC2, th, Bv)
    err_mp = max(np.min(np.abs(ev_m - z)) for z in ev_p) / np.max(np.abs(ev_m))
    assert err_mp < 1e-13
print(f"Verified 6x6 PDE matrix == 6th-order polynomial to < 1e-13 (L={L_earth:.2f}, Pr={Pr_earth:.4f}, Sc={Sc_earth:.2f})")


def exact_cubic_peak(NT2, NC2):
    def neg_sig(logk):
        k = 10.0 ** logk
        k2 = k * k
        c2 = (nu_earth + kappa_T_earth + kappa_C_earth) * k2
        c1 = (nu_earth * kappa_T_earth + nu_earth * kappa_C_earth + kappa_T_earth * kappa_C_earth) * (k2 ** 2) + (NT2 + NC2)
        c0 = nu_earth * kappa_T_earth * kappa_C_earth * (k2 ** 3) + (NT2 * kappa_C_earth + NC2 * kappa_T_earth) * k2
        return -float(np.max(np.roots([1.0, c2, c1, c0]).real))
    grid = np.linspace(-3.0, 2.0, 120)
    vals = [neg_sig(g) for g in grid]
    i0 = int(np.argmin(vals))
    lo = grid[max(0, i0 - 2)]
    hi = grid[min(len(grid) - 1, i0 + 2)]
    res = minimize_scalar(neg_sig, bounds=(lo, hi), method="bounded", options={"xatol": 1e-6})
    return -res.fun, 10.0 ** res.x


def exact_fh(theta, B_vec):
    Om_h = np.array([-math.sin(theta), 0.0, math.cos(theta)])
    ob = np.cross(Om_h, np.array(B_vec, dtype=float))
    nrm = np.linalg.norm(ob)
    return 1.0 if nrm < 1e-30 else float(1.0 - (ob[2] / nrm) ** 2)


def _ddc_max_real_batch(kx, ky, kz, NT2, NC2, theta, B_vec):
    """Vectorized batched 6x6 solenoidal PDE eigenvalue max real part over arrays (kx, ky, kz)."""
    k2 = kx * kx + ky * ky + kz * kz
    k = np.sqrt(k2)
    N = len(kx)
    kh = np.stack([kx / k, ky / k, kz / k], axis=-1)
    ref = np.zeros_like(kh)
    mask = np.abs(kh[:, 0]) < 0.9
    ref[mask, 0] = 1.0
    ref[~mask, 1] = 1.0
    e1 = np.cross(kh, ref)
    e1 /= np.linalg.norm(e1, axis=-1, keepdims=True)
    e2 = np.cross(kh, e1)
    Om = OMEGA * np.array([-math.sin(theta), 0.0, math.cos(theta)])
    vA = np.array(B_vec, dtype=float) / math.sqrt(MU0 * RHO_CMB)
    wOm_s = 2.0 * (kh @ Om)
    wA = kx * vA[0] + ky * vA[1] + kz * vA[2]
    M = np.zeros((N, 6, 6), dtype=np.complex128)
    M[:, 0, 0] = -nu_earth * k2
    M[:, 1, 1] = -nu_earth * k2
    M[:, 0, 1] = +wOm_s
    M[:, 1, 0] = -wOm_s
    M[:, 0, 2] = 1j * wA
    M[:, 1, 3] = 1j * wA
    M[:, 0, 4] = e1[:, 2]
    M[:, 1, 4] = e2[:, 2]
    M[:, 0, 5] = e1[:, 2]
    M[:, 1, 5] = e2[:, 2]
    M[:, 2, 0] = 1j * wA
    M[:, 3, 1] = 1j * wA
    M[:, 2, 2] = -eta_d * k2
    M[:, 3, 3] = -eta_d * k2
    M[:, 4, 0] = -NT2 * e1[:, 2]
    M[:, 4, 1] = -NT2 * e2[:, 2]
    M[:, 4, 4] = -kappa_T_earth * k2
    M[:, 5, 0] = -NC2 * e1[:, 2]
    M[:, 5, 1] = -NC2 * e2[:, 2]
    M[:, 5, 5] = -kappa_C_earth * k2
    return np.max(np.linalg.eigvals(M).real, axis=-1)


def max_3d_ddc(NT2, NC2, theta, B_vec):
    """
    Full-hemisphere (S^2 / {+-1}: phi in [0, 2*pi), el in [0, pi/2]) vectorized 3D
    maximization of Eq. (21) followed by continuous Nelder-Mead refinement in (phi, el, log10 k).
    """
    phs = np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False)
    els = np.linspace(0.0, np.pi / 2.0 - 0.02, 13)
    PH, EL = np.meshgrid(phs, els, indexing="ij")
    dxs = (np.cos(EL) * np.cos(PH)).ravel()
    dys = (np.cos(EL) * np.sin(PH)).ravel()
    dzs = np.sin(EL).ravel()
    extra = []
    Om_h = np.array([-math.sin(theta), 0.0, math.cos(theta)])
    ob = np.cross(Om_h, np.array(B_vec, dtype=float))
    if np.linalg.norm(ob) > 1e-20:
        extra.append(ob / np.linalg.norm(ob))
    Bh = math.hypot(B_vec[0], B_vec[1])
    if Bh > 1e-12:
        extra.append(np.array([-B_vec[1] / Bh, B_vec[0] / Bh, 0.0]))
    if extra:
        ed = np.array(extra)
        dxs = np.concatenate([dxs, ed[:, 0]])
        dys = np.concatenate([dys, ed[:, 1]])
        dzs = np.concatenate([dzs, ed[:, 2]])
    ks = np.logspace(-3.5, 1.8, 36)
    KX = np.outer(dxs, ks).ravel()
    KY = np.outer(dys, ks).ravel()
    KZ = np.outer(dzs, ks).ravel()
    s = _ddc_max_real_batch(KX, KY, KZ, NT2, NC2, theta, B_vec)
    idx_top = np.argsort(s)[-6:][::-1]

    def obj(x):
        ph, el, lk = x
        if el < -np.pi / 2 or el > np.pi / 2 or lk < -5.0 or lk > 3.0:
            return 1e10
        k = 10.0 ** lk
        kx = np.array([k * math.cos(el) * math.cos(ph)])
        ky = np.array([k * math.cos(el) * math.sin(ph)])
        kz = np.array([k * math.sin(el)])
        return -float(_ddc_max_real_batch(kx, ky, kz, NT2, NC2, theta, B_vec)[0])

    best_s = -np.inf
    best_k = 1.0
    seen = []
    for idx_i in idx_top:
        d_i, k_i = divmod(int(idx_i), len(ks))
        dx, dy, dz = float(dxs[d_i]), float(dys[d_i]), float(dzs[d_i])
        el0 = math.asin(max(-1.0, min(1.0, dz)))
        ph0 = math.atan2(dy, dx)
        lk0 = math.log10(float(ks[k_i]))
        if any(abs(ph0 - p0) < 0.08 and abs(el0 - e0) < 0.08 for p0, e0 in seen):
            continue
        seen.append((ph0, el0))
        res = minimize(obj, [ph0, el0, lk0], method="Nelder-Mead",
                       options={"xatol": 1e-6, "fatol": 1e-13, "maxiter": 600})
        if -res.fun > best_s:
            best_s = -res.fun
            best_k = 10.0 ** res.x[2]
    return best_s, best_k


def eq_bphi_inf_floor(NT2, NC2):
    """
    Exact B_phi -> infinity equatorial magnetostrophic floor of Eq. (21):
    For k nearly perpendicular to B_phi (f_h=1, |w_Om| -> 2*Omega), minimizing
    D + 4*Omega^2/D over D = lam + nu*k^2 + w_A^2/(lam + eta*k^2) >= lam + nu*k^2
    yields exact minimum drag D_opt + 4*Omega^2/D_opt with D_opt = max(2*Omega, lam + nu*k^2)
    (equals 4*Omega whenever lam + nu*k^2 <= 2*Omega, i.e., for all R_0 >= 10).
    """
    def drag(lam, k2):
        d = max(2.0 * OMEGA, lam + nu_earth * k2)
        return d + (4.0 * OMEGA * OMEGA) / d

    def sig_at_logk(lk):
        k2 = (10.0 ** lk) ** 2
        def G(lam):
            return drag(lam, k2) + NT2 / (lam + kappa_T_earth * k2) + NC2 / (lam + kappa_C_earth * k2)
        if G(0.0) >= 0.0:
            return 0.0
        hi = max(1e-12, abs(NC2) / (4.0 * OMEGA))
        while G(hi) <= 0.0:
            hi *= 2.0
        return brentq(G, 0.0, hi, xtol=1e-16, rtol=1e-12)

    grid = np.linspace(-3.0, 2.0, 120)
    vals = [sig_at_logk(g) for g in grid]
    i0 = int(np.argmax(vals))
    res = minimize_scalar(lambda lk: -sig_at_logk(lk),
                          bounds=(grid[max(0, i0 - 2)], grid[min(len(grid) - 1, i0 + 2)]),
                          method="bounded", options={"xatol": 1e-7})
    return -res.fun, 10.0 ** res.x


B_pol_m = math.sqrt(3.0) * 0.35e-3
NT2_f = (3.0 * OMEGA) ** 2
NC2_f = -NT2_f / 100.0
sig0_f, k0_f = exact_cubic_peak(NT2_f, NC2_f)
print(f"\nOblique (Omega x B0) linear stability verification (N_T/Om=3.0, R0=100, Malkus B_phi=3 mT, dipole 0.35 mT):")
print(f"  Non-rotating non-magnetic peak: sig0/Om={sig0_f/OMEGA:.5e}, tau0={1/(sig0_f*86400):.2f} d, lam0={2*np.pi/k0_f:.3f} m")
for lat in [0, 15, 30, 45, 60, 75, 90]:
    th = math.radians(90.0 - lat)
    Bv = (0.5 * B_pol_m * math.sin(th), 3.0e-3, B_pol_m * math.cos(th))
    fh = exact_fh(th, Bv)
    sig_pred = math.sqrt(fh) * sig0_f
    sig_3d, k_3d = max_3d_ddc(NT2_f, NC2_f, th, Bv)
    tau_d = 1.0 / (sig_3d * 86400.0)
    rat = sig_3d / sig_pred if sig_pred > 0 else np.nan
    print(f"  lat={lat:2d} deg | f_h={fh:.5f} | sqrt(fh)*sig0/Om={sig_pred/OMEGA:.4e} | 3D sig/Om={sig_3d/OMEGA:.4e} (rat={rat:.4f}) | tau={tau_d:5.1f} d | lam={2*np.pi/k_3d:.2f} m")
    if lat >= 15:
        assert 0.9999 <= rat <= 1.06

print("\nEquatorial (lat=0) exact 3D linear growth times, wavelengths & analytic B_phi->inf floor (geologically negligible; no survival claim):")
th_eq = np.pi / 2.0
for R0 in [2.0, 10.0, 100.0, 500.0, 1000.0]:
    s0, k0 = exact_cubic_peak(NT2_f, -NT2_f / R0)
    s_eq3, k_eq3 = max_3d_ddc(NT2_f, -NT2_f / R0, th_eq, (0.5 * B_pol_m, 3.0e-3, 0.0))
    s_eq8, k_eq8 = max_3d_ddc(NT2_f, -NT2_f / R0, th_eq, (0.5 * B_pol_m, 8.0e-3, 0.0))
    s_inf, k_inf = eq_bphi_inf_floor(NT2_f, -NT2_f / R0)
    tau_p_d = 1.0 / (s0 * 86400.0)
    tau_3_d = 1.0 / (s_eq3 * 86400.0)
    tau_3_yr = 1.0 / (s_eq3 * SEC_YR)
    tau_8_d = 1.0 / (s_eq8 * 86400.0)
    tau_8_yr = 1.0 / (s_eq8 * SEC_YR)
    tau_inf_yr = 1.0 / (s_inf * SEC_YR)
    ml_ratio_3 = (s0 / (k0 ** 2)) / (s_eq3 / (k_eq3 ** 2))
    print(f"  R0={R0:6.1f} | pole: tau={tau_p_d:6.1f} d, lam={2*np.pi/k0:.2f} m | "
          f"3mT eq: supp={s0/s_eq3:5.2f}x, tau={tau_3_d:7.1f} d ({tau_3_yr:6.2f} yr), lam={2*np.pi/k_eq3:.2f} m, (sig/k^2)_p/eq={ml_ratio_3:.2f}x | "
          f"8mT eq: supp={s0/s_eq8:5.2f}x ({tau_8_d:7.1f} d / {tau_8_yr:6.2f} yr) | B->inf: {s0/s_inf:5.2f}x ({tau_inf_yr:6.2f} yr)")
    assert s_eq3 > s_eq8 > 0.99 * s_inf > 0
    assert tau_3_yr < 135.0 and tau_8_yr < 150.0 and tau_inf_yr < 150.0, "All linear equatorial growth times are << geological timescales!"

R_semi_crit = (Pr_earth + 1.0) / (Pr_earth + 1.0 / L_earth)
th45 = np.pi / 4.0
Bv45 = (0.5 * B_pol_m * math.sin(th45), 3.0e-3, B_pol_m * math.cos(th45))
s_semi_in, _  = max_3d_ddc(-(OMEGA ** 2), +(OMEGA ** 2) * 20.0, th45, Bv45)
s_semi_out, _ = max_3d_ddc(-(OMEGA ** 2), +(OMEGA ** 2) * 22.0, th45, Bv45)
print(f"\nSemi-convection marginal threshold (invariant under Omega & B0): R0^-1_crit = {R_semi_crit:.4f}")
print(f"  lat=45 deg, B_phi=3 mT: R0^-1=20 -> sig/Om={s_semi_in/OMEGA:+.3e} (>0), R0^-1=22 -> sig/Om={s_semi_out/OMEGA:+.3e} (<0)")
assert abs(R_semi_crit - 21.6557) < 0.01
assert s_semi_in > 0 and s_semi_out < 0

elapsed = time.perf_counter() - t0
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED CLEANLY IN {elapsed:.2f} s.")
print("=" * 78)
