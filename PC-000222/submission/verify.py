#!/usr/bin/env python3
"""
Verification suite for PC-000222 (Direct Detection of the Cosmic Neutrino Background).
Self-contained (Python 3 stdlib + numpy + scipy only; no network calls).
Reproduces every theorem check, numerical bound, phase-diagram table, isotope matrix,
and non-capture benchmark reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad
from scipy.special import roots_legendre, jn_zeros
from scipy.linalg import eigh, eigh_tridiagonal

t_start = time.time()

# ==============================================================================
# 0. FUNDAMENTAL CONSTANTS (CODATA 2022) & NuFIT 7.0 (arXiv:2612.27390)
# ==============================================================================
HBAR_C_EV_A   = 1973.269804       # eV * Angstrom
HBAR_C_EV_CM  = 1.973269804e-5    # eV * cm
HBAR_EV_S     = 6.582119569e-16   # eV * s
C_CM_S        = 2.99792458e10     # cm / s
K_B_EV_K      = 8.617333262e-5    # eV / K
M_E_EV        = 510998.95069      # eV
U_EV          = 931.49410372e6    # eV/c^2
N_A           = 6.02214076e23     # mol^-1
SEC_PER_YR    = 365.25 * 86400.0  # s/yr
FWHM_FACTOR   = np.sqrt(8.0 * np.log(2.0))  # 2.354820045...

# Standard LCDM CnuB parameters (T_CMB = 2.7255 K)
T_CMB_K       = 2.7255
T_NU_K        = (4.0 / 11.0)**(1.0 / 3.0) * T_CMB_K
T_NU_EV       = K_B_EV_K * T_NU_K
ZETA3         = 1.2020569031595942
N0_CM3        = (3.0 * ZETA3 / (4.0 * np.pi**2)) * (T_NU_EV / HBAR_C_EV_CM)**3
BETA_OVER_CAP = 1.0 / (np.pi**2 * N0_CM3 * (HBAR_C_EV_CM**3))  # eV^-3

# NuFIT 7.0 (Dec 2026, arXiv:2612.27390, Table 2 with ATM-tables)
NUFIT70 = {
    "NO": {"s12_sq": 0.3038, "s13_sq": 0.02237, "dm21_sq": 7.449e-5, "dm3l_sq": +2.506e-3},
    "IO": {"s12_sq": 0.3034, "s13_sq": 0.02244, "dm21_sq": 7.437e-5, "dm3l_sq": -2.505e-3},
}

def get_nu_masses_and_U(ordering, m0_eV):
    p = NUFIT70[ordering]
    c13_sq = 1.0 - p["s13_sq"]
    Usq = np.array([c13_sq * (1.0 - p["s12_sq"]), c13_sq * p["s12_sq"], p["s13_sq"]])
    if ordering == "NO":
        ms = np.array([m0_eV, np.sqrt(m0_eV**2 + p["dm21_sq"]), np.sqrt(m0_eV**2 + p["dm3l_sq"])])
    else:
        ms = np.array([np.sqrt(m0_eV**2 - p["dm3l_sq"] - p["dm21_sq"]), np.sqrt(m0_eV**2 - p["dm3l_sq"]), m0_eV])
    return ms, Usq

def clustering_factor(m_eV):
    # Calibrated to de Salas et al. (1706.09850), Mertsch et al. (1910.13388),
    # Zimmer et al. (2306.16444), and Elbers (2410.08267)
    return 1.0 + 0.10 * (m_eV / 0.05)**2.1

# ==============================================================================
# 1. VERIFICATION OF THEOREMS 1A, 1B (FINITE-T MANY-BODY BRACKET) & MORSE IDENTITY
# ==============================================================================
print("=== SECTION 1: EXACT QUANTUM BROADENING THEOREMS ===")

# 1a. Verify algebraic convexity identity for v(x)=x coth x vs u(x)=coth x / x
xs = np.logspace(-2, 1.3, 10000)
c = 1.0 / np.tanh(xs)
s = 1.0 / np.sinh(xs)
vp = c - xs * s**2
vpp = 2.0 * s**2 * (xs * c - 1.0)
up = -(c + xs * s**2) / xs**2
upp = 2.0 * (c + xs * s**2 + xs**2 * s**2 * c) / xs**3
lhs = (vp * upp - vpp * up) * xs**3 / 2.0
rhs = (np.cosh(xs) * (0.5 * np.sinh(2.0 * xs) - xs) + 2.0 * xs**2 * np.sinh(xs)) / (np.sinh(xs)**3)
rel_err_conv = np.max(np.abs(lhs - rhs) / np.abs(rhs))
d2v_du2 = (vpp * up - vp * upp) / (up**3)
assert rel_err_conv < 1e-10, f"Convexity identity error: {rel_err_conv}"
assert np.all(d2v_du2 > 0.0), "Convexity violated!"
print(f"[PASS] Theorem 1B convexity identity max rel err = {rel_err_conv:.2e}; min d2v/du2 = {np.min(d2v_du2):.3e} > 0")

def exact_finiteT_lower_bound(var_x, M, kBT, hbar=1.0):
    target = 4.0 * M * kBT * var_x / (hbar**2)
    if target > 1e12:
        return M * kBT * (1.0 + 1.0 / (3.0 * target))
    if target < 1e-12:
        return (hbar**2) / (4.0 * var_x)
    lo = 1e-8
    while 1.0 / (np.tanh(lo) * lo) < target:
        lo /= 10.0
    hi = 100.0
    while (1.0 / np.tanh(hi)) / hi > target:
        hi *= 2.0
    x_star = brentq(lambda x: 1.0 / (np.tanh(x) * x) - target, lo, hi, xtol=1e-14)
    return M * kBT * x_star / np.tanh(x_star)

# 1b. Verify two-sided bracket on 5 single-particle potentials (hbar = M = 1)
def check_1d_potential(name, Vfunc, xmin, xmax, N=1200, Ts=(0.05, 0.5, 2.0), has_curv=True):
    x = np.linspace(xmin, xmax, N)
    dx = x[1] - x[0]
    V = Vfunc(x)
    diag = 1.0 / dx**2 + V
    off = -0.5 / dx**2 * np.ones(N - 1)
    evals, evecs = eigh_tridiagonal(diag, off, select="i", select_range=(0, min(179, N - 1)))
    E = evals
    psi = evecs
    x_diag = np.sum((x[:, None]) * (psi**2), axis=0)
    x2_diag = np.sum((x[:, None]**2) * (psi**2), axis=0)
    p2_diag = 2.0 * (E - np.sum((V[:, None]) * (psi**2), axis=0))
    Vpp = (Vfunc(x + 1e-4) - 2.0 * Vfunc(x) + Vfunc(x - 1e-4)) / 1e-8
    vpp_diag = np.sum((Vpp[:, None]) * (psi**2), axis=0)
    for T in Ts:
        w = np.exp(-(E - E[0]) / T)
        w /= np.sum(w)
        var_x = np.sum(w * x2_diag) - (np.sum(w * x_diag))**2
        p2 = np.sum(w * p2_diag)
        lb = exact_finiteT_lower_bound(var_x, 1.0, T, 1.0)
        assert p2 >= lb * (1.0 - 3e-4), f"{name} T={T}: p2={p2} < lb={lb}"
        ub_str = "n/a"
        if has_curv:
            mvpp = np.sum(w * vpp_diag)
            if mvpp > 0:
                we = np.sqrt(mvpp)
                ub = T * (we / (2.0 * T)) / np.tanh(we / (2.0 * T))
                assert p2 <= ub * (1.0 + 3e-4), f"{name} T={T}: p2={p2} > ub={ub}"
                ub_str = f"{ub:.5f}"
        if T == 0.5:
            print(f"  [{name:12s} T=0.5] LB={lb:.5f} <= <p^2>={p2:.5f} <= UB={ub_str}")

check_1d_potential("Harmonic",   lambda x: 0.5 * x**2, -12, 12)
check_1d_potential("Quartic",    lambda x: 0.5 * x**4, -8, 8)
check_1d_potential("DoubleWell", lambda x: 0.5 * (x**2 - 2.0)**2, -6, 6)
check_1d_potential("Morse",      lambda x: 10.0 * (np.exp(-1.2 * x) - 2.0 * np.exp(-0.6 * x)), -4, 15, Ts=(0.05, 0.5, 1.0))
check_1d_potential("Box[-2,2]",  lambda x: np.zeros_like(x), -2, 2, has_curv=False)

# 1c. Verify exact closed-form Morse ground-state kinetic energy identity:
# <T_z>_Morse = (alpha * hbar / (2 * sqrt(2 * M))) * sqrt(eps_b)
# Test across anharmonicity lambda_M = sqrt(2 M D_e)/(alpha hbar) in [0.7, 1.0, 2.0, 5.0, 10.0]
alpha_m = 0.6
max_morse_err = 0.0
for lam_M in [0.75, 1.2, 2.5, 5.0, 10.0]:
    De = 0.5 * (lam_M * alpha_m)**2  # hbar = M = 1
    E0_exact = -De * (1.0 - 0.5 / lam_M)**2
    eps_b = -E0_exact
    T_formula = (alpha_m / (2.0 * np.sqrt(2.0))) * np.sqrt(eps_b)
    # Numerical ground state on fine grid
    x = np.linspace(-4.0, 30.0 / max(lam_M - 0.5, 0.25), 1200)
    dx = x[1] - x[0]
    V = De * (np.exp(-2.0 * alpha_m * x) - 2.0 * np.exp(-alpha_m * x))
    ev, ec = eigh_tridiagonal(1.0 / dx**2 + V, -0.5 / dx**2 * np.ones(len(x) - 1), select="i", select_range=(0, 0))
    T_num = ev[0] - np.sum(V * (ec[:, 0]**2))
    err = abs(T_num - T_formula) / T_formula
    max_morse_err = max(max_morse_err, err)
assert max_morse_err < 1e-3, f"Morse identity error {max_morse_err}"
print(f"[PASS] Exact Morse <T_z> = (alpha hbar / 2 sqrt(2M)) sqrt(eps_b) verified across lambda_M in [0.75, 10] (max rel err = {max_morse_err:.2e})")

# 1d. Verify 20-mode coupled impurity + substrate phonon chain (Theorem 1B + phonon-softening sign theorem)
N_chain = 20
M_imp, M_sub, k0, k_s, k_pin = 3.0, 12.0, 4.62, 20.0, 2.0
masses = np.array([M_imp] + [M_sub] * (N_chain - 1))
K = np.zeros((N_chain, N_chain))
K[0, 0] += k0; K[1, 1] += k0; K[0, 1] -= k0; K[1, 0] -= k0
for i in range(1, N_chain - 1):
    K[i, i] += k_s; K[i + 1, i + 1] += k_s; K[i, i + 1] -= k_s; K[i + 1, i] -= k_s
for i in range(1, N_chain):
    K[i, i] += k_pin
D = K / np.sqrt(np.outer(masses, masses))
evals_ph, evecs_ph = eigh(D)
om_ph = np.sqrt(evals_ph)
w0_sq = evecs_ph[0, :]**2
assert abs(np.sum(w0_sq) - 1.0) < 1e-12
assert abs(np.sum(w0_sq * evals_ph) - k0 / M_imp) < 1e-12
# Bare substrate for PTOLEMY 2203.11228 Eq. (8) uncorrelated comparison:
K_sub = K[1:, 1:].copy()
K_sub[0, 0] -= k0
ev_sub, vec_sub = eigh(K_sub / M_sub)
om_sub = np.sqrt(ev_sub)
w1_sub = vec_sub[0, :]**2
w_rigid = np.sqrt(k0 / M_imp)
for T_ph in [1e-4, 0.05, 0.2]:
    coth_ph = 1.0 / np.tanh(om_ph / (2.0 * T_ph))
    p2_ex = M_imp * np.sum(w0_sq * 0.5 * om_ph * coth_ph)
    r2_ex = (1.0 / M_imp) * np.sum(w0_sq * (0.5 / om_ph) * coth_ph)
    p2_lb = exact_finiteT_lower_bound(r2_ex, M_imp, T_ph, 1.0)
    p2_ub = M_imp * 0.5 * w_rigid / np.tanh(w_rigid / (2.0 * T_ph))
    v2_C = (1.0 / M_sub) * np.sum(w1_sub * 0.5 * om_sub / np.tanh(om_sub / (2.0 * T_ph)))
    p2_ptol = p2_ub + (M_imp**2) * v2_C
    assert p2_lb <= p2_ex <= p2_ub + 1e-12
    assert p2_ex < p2_ub < p2_ptol  # Strict phonon softening vs rigid wall AND vs PTOLEMY uncorrelated!
    if T_ph == 1e-4:
        print(f"[PASS] 20-mode T-on-C phonon bath (T->0): LB={p2_lb:.5f} <= p2_exact={p2_ex:.5f} < p2_rigid(UB)={p2_ub:.5f} < p2_PTOLEMY_uncorr={p2_ptol:.5f}")
        print(f"       Exact softening ratio p2_exact/p2_rigid = {p2_ex/p2_ub:.5f} ({(p2_ex/p2_ub - 1)*100:+.2f}%); sigma_E ratio = {np.sqrt(p2_ex/p2_ub):.5f}")

# ==============================================================================
# 2. SOLID-STATE AUDIT, CNT COLLIMATION, DEBYE FOILS, MOSSBAUER ZPL, ATOMIC 3H
# ==============================================================================
print("\n=== SECTION 2: SOLID-STATE BROADENING, CNT, DEBYE FOILS, MOSSBAUER ZPL & ATOMIC 3H ===")

# Exact 163Ho EC spin-averaged capture cross section at Q_EC = 2833 eV (Eliseev et al. 2015)
# Atomic levels of 163Dy from Lusignoli & Vignati (PLB 697, 11, 2011) / Li & Xing (1102.2686, 1104.4000)
def compute_163Ho_barsigma(Q_EC=2833.0, t_half_yr=4570.0):
    levels = [
        ("M1", 2047.0, 13.2, 1.000),
        ("M2", 1842.0,  6.0, 0.0526),
        ("N1",  414.2,  5.4, 0.2329),
        ("N2",  333.5,  5.3, 0.0119),
        ("O1",   49.9,  3.0, 0.0345),
        ("O2",   26.3,  3.0, 0.0015),
    ]
    def S_atom(Tc):
        return sum(wi * (Gi / (2.0 * np.pi)) / ((Tc - Ei)**2 + 0.25 * Gi**2) for _, Ei, Gi, wi in levels)
    I_EC, _ = quad(lambda T: (Q_EC - T)**2 * S_atom(T), 0.0, Q_EC, points=[26.3, 49.9, 333.5, 414.2, 1842.0, 2047.0], limit=200)
    bar_sig_eV2 = np.pi**2 * (HBAR_EV_S * np.log(2.0) / (t_half_yr * SEC_PER_YR)) * S_atom(Q_EC) / I_EC
    return bar_sig_eV2 * (HBAR_C_EV_CM**2)

BAR_SIGMA_163HO = compute_163Ho_barsigma(2833.0, 4570.0)
assert 1.75e-47 < BAR_SIGMA_163HO < 1.81e-47
print(f"163Ho EC (Q_EC=2833 eV, t1/2=4570 yr): bar_sigma = {BAR_SIGMA_163HO:.3e} cm^2")

ISOTOPES = [
    dict(name="3H",    A=3.016049,   Z=1,  Q_keV=18.591, t_half_yr=12.32,   bar_sigma=3.834e-45, Theta_D=None,  type="beta-"),
    dict(name="241Pu", A=241.05685,  Z=94, Q_keV=20.8,   t_half_yr=14.4,    bar_sigma=1.52e-45,  Theta_D=180.0, type="beta-"),
    dict(name="171Tm", A=170.93643,  Z=69, Q_keV=96.5,   t_half_yr=1.9216,  bar_sigma=1.13e-46,  Theta_D=200.0, type="beta-"),
    dict(name="151Sm", A=150.91993,  Z=62, Q_keV=76.6,   t_half_yr=88.8,    bar_sigma=4.78e-48,  Theta_D=169.0, type="beta-"),
    dict(name="106Ru", A=105.90733,  Z=44, Q_keV=39.4,   t_half_yr=1.0228,  bar_sigma=2.94e-45,  Theta_D=600.0, type="beta-"),
    dict(name="63Ni",  A=62.92967,   Z=28, Q_keV=66.945, t_half_yr=100.1,   bar_sigma=6.90e-48,  Theta_D=450.0, type="beta-"),
    dict(name="187Re", A=186.95575,  Z=75, Q_keV=2.47,   t_half_yr=4.33e10, bar_sigma=2.16e-52,  Theta_D=416.0, type="beta-"),
    dict(name="163Ho", A=162.92873,  Z=67, Q_keV=2.833,  t_half_yr=4570.0,  bar_sigma=BAR_SIGMA_163HO, Theta_D=190.0, type="EC"),
]

print(f"{'Iso':6s} | {'Q(keV)':6s} | {'pe(keV)':7s} | {'Erec(meV)':9s} | {'dr_10(A)':8s} | {'dr_1.5(A)':9s} | {'DebyeFWHM(meV)':14s} | {'2W_Deb':6s} | {'fM_Debye':9s} | {'fM(k=25)':9s}")
for iso in ISOTOPES:
    if iso["type"] == "EC":
        print(f"{iso['name']:6s} | {iso['Q_keV']:6.3f} | {'0 (EC)':>7s} | {'~0':>9s} | {'0':>8s} | {'0':>9s} | {'0 (calorim)':>14s} | {'0':>6s} | {'1.00e+00':>9s} | {'1.00e+00':>9s}")
        continue
    Q_eV = iso["Q_keV"] * 1e3
    M_eV = iso["A"] * U_EV
    pe_eV = np.sqrt(Q_eV * (Q_eV + 2.0 * M_E_EV))
    Erec_eV = pe_eV**2 / (2.0 * M_eV)
    c_loc = HBAR_C_EV_A * pe_eV / (2.0 * M_eV)
    dr10 = c_loc / 0.010
    dr15 = c_loc / 0.0015
    if iso["Theta_D"] is not None:
        kTD = K_B_EV_K * iso["Theta_D"]
        fwhm_D = FWHM_FACTOR * np.sqrt(0.75 * Erec_eV * kTD) * 1e3
        twoW_D = 1.5 * Erec_eV / kTD
        fM_D = np.exp(-twoW_D)
    else:
        fwhm_D = np.nan; twoW_D = np.nan; fM_D = np.nan
    hw25 = HBAR_C_EV_A * np.sqrt(25.0 / M_eV)
    fM25 = np.exp(-Erec_eV / hw25)
    print(f"{iso['name']:6s} | {iso['Q_keV']:6.3f} | {pe_eV/1e3:7.2f} | {Erec_eV*1e3:9.3f} | {dr10:8.4f} | {dr15:9.4f} | {fwhm_D:14.2f} | {twoW_D:6.2f} | {fM_D:9.2e} | {fM25:9.2e}")

# Verify metallic 171Tm and 151Sm Debye FWHM > 130 meV (rules out bulk metallic foils for m3=50.1 meV!)
Q_Tm = 96.5e3; M_Tm = 170.93643 * U_EV; Erec_Tm = Q_Tm * (Q_Tm + 2 * M_E_EV) / (2 * M_Tm)
fwhm_Tm_D = FWHM_FACTOR * np.sqrt(0.75 * Erec_Tm * K_B_EV_K * 200.0) * 1e3
Q_Sm = 76.6e3; M_Sm = 150.91993 * U_EV; Erec_Sm = Q_Sm * (Q_Sm + 2 * M_E_EV) / (2 * M_Sm)
fwhm_Sm_D = FWHM_FACTOR * np.sqrt(0.75 * Erec_Sm * K_B_EV_K * 169.0) * 1e3
assert 155.0 < fwhm_Tm_D < 157.0 and 134.0 < fwhm_Sm_D < 136.0

# PTOLEMY Carbon Nanotube radial Bessel + polar-cap acceptance + axial Tonks-Girardeau
j01 = jn_zeros(0, 1)[0]
Q_T = 18591.0; M_T = 3.016049 * U_EV
pe_T = np.sqrt(Q_T * (Q_T + 2.0 * M_E_EV))
Erec_T = pe_T**2 / (2.0 * M_T)
print("\nPTOLEMY CNT (2203.11228) exact radial Bessel & polar-cap penalty:")
for Reff in [0.8, 1.0, 1.5]:
    sig_p = (j01 / np.sqrt(2.0)) * (HBAR_C_EV_A * pe_T / (M_T * Reff))
    f_om_10 = 1.0 - np.sqrt(1.0 - (0.010 / sig_p)**2)
    f_om_15 = 1.0 - np.sqrt(1.0 - (0.0015 / sig_p)**2)
    print(f"  R_eff={Reff:.1f} A: sig_perp={sig_p*1e3:.1f} meV (FWHM={FWHM_FACTOR*sig_p*1e3:.1f} meV), f_Omega(sig<=10meV)={f_om_10:.2e}, f_Omega(sig<=1.5meV)={f_om_15:.2e}")
sig_TG_3A = (np.pi / np.sqrt(3.0)) * (HBAR_C_EV_A * pe_T / (M_T * 3.0))
print(f"  Axial Tonks-Girardeau (d_par=3.0 A): sig_par={sig_TG_3A*1e3:.1f} meV (FWHM={FWHM_FACTOR*sig_TG_3A*1e3:.1f} meV)")
assert 58.0 < sig_TG_3A * 1e3 < 60.0

# Cryogenic atomic 3H thermal limits & magnetic-trap volume
T_max_m3 = ((0.020 / FWHM_FACTOR)**2) / (2.0 * Erec_T * K_B_EV_K)
T_max_m2 = ((0.0035 / FWHM_FACTOR)**2) / (2.0 * Erec_T * K_B_EV_K)
assert 0.120 < T_max_m3 < 0.123 and 0.0036 < T_max_m2 < 0.0038
print(f"Cryogenic atomic 3H thermal limits: FWHM<=20 meV => T<={T_max_m3*1e3:.1f} mK; FWHM<=3.5 meV => T<={T_max_m2*1e3:.2f} mK")
N_T_100g_vol = 100.0 / (3.016049 / N_A)
for n_T in [1e12, 1e13, 1e14]:
    V_m3 = (N_T_100g_vol / n_T) * 1e-6
    print(f"  Atomic 3H trap volume (100 g) at n_T={n_T:.0e} cm^-3: V = {V_m3:.2e} m^3 (cube side {V_m3**(1/3):.1f} m)")
# Mossbauer anti-Stokes cryogenic bound: exp(-DeltaE/(k_B T)) <= 1e-11 => T <= DeltaE / (25.33 k_B)
T_AS_m3 = 0.05006 / (np.log(1e11) * K_B_EV_K)
T_AS_m2 = 0.008631 / (np.log(1e11) * K_B_EV_K)
print(f"Mossbauer ZPL anti-Stokes freeze-out (n_B <= 1e-11): m3 => T <= {T_AS_m3:.1f} K; m2 => T <= {T_AS_m2:.2f} K")

# Exact Morse Polanyi-Wigner desorption stability floor (eps_b = 45 k_B T, alpha = 1/1.5 A^-1)
alpha_vdW = 1.0 / 1.5
print("Morse desorption-stability FWHM floor (eps_b = 45 k_B T, alpha = 1/1.5 A^-1):")
for T_K in [0.05, 1.0, 4.0]:
    eps_b = 45.0 * K_B_EV_K * T_K
    vals = []
    for nm, A_u, Qk in [("3H", 3.016049, 18.591), ("241Pu", 241.05685, 20.8), ("171Tm", 170.93643, 96.5), ("151Sm", 150.91993, 76.6)]:
        Qe = Qk * 1e3; Me = A_u * U_EV; pe = np.sqrt(Qe * (Qe + 2.0 * M_E_EV)); Er = pe**2 / (2.0 * Me)
        Tz_m = (alpha_vdW * HBAR_C_EV_A / (2.0 * np.sqrt(2.0 * Me))) * np.sqrt(eps_b)
        fm = FWHM_FACTOR * np.sqrt(4.0 * Er * Tz_m) * 1e3
        ft = FWHM_FACTOR * np.sqrt(2.0 * Er * K_B_EV_K * T_K) * 1e3
        vals.append(f"{nm}:{fm:.1f}(th {ft:.1f})")
    print(f"  T={T_K:4.2f} K: " + " | ".join(vals))

# ==============================================================================
# 3. DEC 2026 POST-JUNO/DESI-DR2 3-NEUTRINO ASIMOV PLR PHASE DIAGRAM
# ==============================================================================
print("\n=== SECTION 3: DEC 2026 3-NEUTRINO ASIMOV POISSON PLR PHASE DIAGRAM ===")

GL_X, GL_W = roots_legendre(72)
GL_U = 0.5 * (GL_X + 1.0)
GL_WU = 0.5 * GL_W
FD_U = 30.0 * GL_U
FD_W = 30.0 * GL_WU * (FD_U**2 / (np.exp(FD_U) + 1.0)) / (1.5 * ZETA3)

N_T_100g = 100.0 / (3.016049 / N_A)
R_UNIT_100g_3H = N_T_100g * 3.834e-45 * C_CM_S * N0_CM3 * SEC_PER_YR
TAU_EFF_3H_3YR = (12.32 / np.log(2.0)) * (1.0 - 2.0**(-3.0 / 12.32))

def convolved_beta_unit(x_arr, ms, Usq, sigma):
    x = np.asarray(x_arr, dtype=float)
    total = np.zeros_like(x)
    pref = BETA_OVER_CAP / np.sqrt(2.0 * np.pi)
    for mj, u2 in zip(ms, Usq):
        z = (x + mj) / sigma
        tmax = np.where(z < 3.0, np.maximum(0.0, -z) + 12.0, np.minimum(12.0, 40.0 / np.maximum(z, 3.0)))
        u = GL_U[None, :]
        t = tmax[:, None] * (u**2)
        dt_w = 2.0 * tmax[:, None] * u * GL_WU[None, :]
        st = sigma * t
        val = (mj + st) * np.sqrt(sigma * tmax[:, None]) * u * np.sqrt(2.0 * mj + st)
        expo = -0.5 * (z[:, None] + t)**2
        integrand = np.where(expo > -700.0, val * np.exp(np.maximum(expo, -700.0)), 0.0)
        total += u2 * pref * np.sum(integrand * dt_w, axis=1)
    return total

def convolved_cnb_unit(x_arr, ms, Usq, sigma, nature="Majorana", clustering=True):
    x = np.asarray(x_arr, dtype=float)
    total = np.zeros_like(x)
    pref = 1.0 / (np.sqrt(2.0 * np.pi) * sigma)
    for mj, u2 in zip(ms, Usq):
        fc = clustering_factor(mj) if clustering else 1.0
        p = FD_U * T_NU_EV
        E = np.sqrt(p**2 + mj**2)
        v = np.where(E > 0, p / E, 1.0)
        A_hel = 2.0 if nature == "Majorana" else (1.0 + v)
        diff = (x[:, None] - E[None, :]) / sigma
        expo = -0.5 * diff**2
        G = np.where(expo > -700.0, np.exp(np.maximum(expo, -700.0)), 0.0)
        total += u2 * fc * pref * np.sum(G * (FD_W * A_hel)[None, :], axis=1)
    return total

# Benchmark check against Long, Lunardini, Sabancilar (1405.7654) Table 1
assert abs(R_UNIT_100g_3H - 4.0564) < 0.01
ms_L14 = np.array([0.15, 0.15, 0.15]); Usq_L14 = np.array([0.68, 0.30, 0.02])
xg_L14 = np.linspace(0.10, 0.20, 400)
s_L14 = np.trapezoid(convolved_cnb_unit(xg_L14, ms_L14, Usq_L14, 0.10 / FWHM_FACTOR, "Majorana", False), xg_L14)
b_L14 = np.trapezoid(convolved_beta_unit(xg_L14, ms_L14, Usq_L14, 0.10 / FWHM_FACTOR), xg_L14)
rSN_L14 = s_L14 / b_L14
assert 73.0 < rSN_L14 < 75.5 and 6.1 < s_L14 * R_UNIT_100g_3H < 6.3
print(f"[PASS] Long et al. (2014) benchmark: Gamma_D={R_UNIT_100g_3H:.3f}/yr, Gamma_M={2*R_UNIT_100g_3H:.3f}/yr, Table-1 r_SN={rSN_L14:.1f} (pub: 74)")

def make_grid(ms, sigma):
    xmin_fine = -max(6.0 * sigma, 0.03)
    xmax_fine = max(ms) + 7.0 * sigma + 0.005
    n_fine = min(2800, max(600, int((xmax_fine - xmin_fine) / (sigma / 10.0))))
    x_fine = np.linspace(xmin_fine, xmax_fine, n_fine)
    dx_fine = x_fine[1] - x_fine[0]
    x_anc = np.linspace(-1.0, xmin_fine - dx_fine, 100)
    x = np.concatenate([x_anc, x_fine])
    edges = np.empty(len(x) + 1)
    edges[1:-1] = 0.5 * (x[:-1] + x[1:])
    edges[0] = x[0] - 0.5 * (x[1] - x[0])
    edges[-1] = x[-1] + 0.5 * (x[-1] - x[-2])
    return x, np.diff(edges)

def profiled_Z0(E_unit, x, dx, s_d, b_d, ms, Usq, sigma, b_ext, t_yr, profile_ep=True):
    s_k = E_unit * s_d * dx
    b0_k = E_unit * b_d * dx
    bext_k = b_ext * t_yr * dx
    n_k = s_k + b0_k + bext_k

    def q0_at(dE):
        bd_sh = b_d if dE == 0.0 else convolved_beta_unit(x - dE, ms, Usq, sigma)
        bk_base = E_unit * bd_sh * dx
        A = np.sum(np.maximum(n_k - bext_k, 0.0)) / np.maximum(np.sum(bk_base), 1e-300)
        for _ in range(3):
            mu = A * bk_base + bext_k
            m = mu > 1e-300
            f = np.sum(bk_base[m] * (n_k[m] / mu[m] - 1.0))
            df = -np.sum((bk_base[m]**2) * n_k[m] / (mu[m]**2))
            if abs(df) < 1e-300:
                break
            step = -f / df
            A = max(0.5, min(1.5, A + step))
            if abs(step) < 1e-12:
                break
        mu = A * bk_base + bext_k
        m = (n_k > 1e-300) & (mu > 1e-300)
        eps = (n_k[m] - mu[m]) / mu[m]
        term = np.where(np.abs(eps) < 1e-4,
                        mu[m] * (0.5 * eps**2 - (1.0 / 6.0) * eps**3 + (1.0 / 12.0) * eps**4),
                        n_k[m] * np.log(n_k[m] / mu[m]) - (n_k[m] - mu[m]))
        return max(0.0, 2.0 * np.sum(term))

    q_unp = q0_at(0.0)
    if (not profile_ep) or q_unp < 1e-6:
        return np.sqrt(q_unp)
    bound = min(0.2 * sigma, 2e-3)
    res = minimize_scalar(q0_at, bounds=(-bound, bound), method="bounded", options={"xatol": 1e-10})
    return np.sqrt(min(q_unp, max(0.0, res.fun)))

def solve_discovery(ordering, m0_eV, fwhm_eV, nature="Majorana", b_ext=1e-2, t_yr=3.0, S_res_min=10.0, profile_ep=False):
    ms, Usq = get_nu_masses_and_U(ordering, m0_eV)
    sigma = fwhm_eV / FWHM_FACTOR
    x, dx = make_grid(ms, sigma)
    s_d = convolved_cnb_unit(x, ms, Usq, sigma, nature=nature, clustering=True)
    b_d = convolved_beta_unit(x, ms, Usq, sigma)

    def zf(lE):
        return profiled_Z0(10.0**lE, x, dx, s_d, b_d, ms, Usq, sigma, b_ext, t_yr, profile_ep=False) - 5.0

    if zf(10.0) < 0:
        return np.inf, np.inf, 0.0, np.inf
    lE0 = brentq(zf, -2.0, 10.0, xtol=1e-4)
    if profile_ep:
        def zp(lE):
            return profiled_Z0(10.0**lE, x, dx, s_d, b_d, ms, Usq, sigma, b_ext, t_yr, profile_ep=True) - 5.0
        lE_plr = lE0 if zp(lE0) >= 0 else brentq(zp, lE0, 10.0, xtol=1e-4)
    else:
        lE_plr = lE0
    E_plr = 10.0**lE_plr

    if np.any(s_d > b_d):
        def S_res_at(E):
            sk = E * s_d * dx; bk = E * b_d * dx + b_ext * t_yr * dx
            return np.sum(sk[sk >= bk])
        if S_res_at(E_plr) >= S_res_min:
            E_spec = E_plr
        elif S_res_at(1e10) < S_res_min:
            E_spec = np.inf
        else:
            E_spec = max(E_plr, 10.0**brentq(lambda lE: S_res_at(10.0**lE) - S_res_min, lE_plr, 10.0, xtol=1e-5))
    else:
        E_spec = np.inf

    f_res = np.sum((s_d * dx)[s_d > b_d]) / np.sum(s_d * dx)
    M_plr  = 100.0 * E_plr  / (R_UNIT_100g_3H * TAU_EFF_3H_3YR)
    M_spec = 100.0 * E_spec / (R_UNIT_100g_3H * TAU_EFF_3H_3YR)
    return M_plr, M_spec, f_res, E_spec

print("\nPhase Diagram (t=3 yr, b_ext=1e-2 yr^-1 eV^-1, S_res>=10):")
print(f"{'FWHM':5s} | {'NO0 M_PLR':9s} | {'NO0 M_spec(M)':13s} | {'NO0 M_spec(D)':13s} | {'f_res':7s} | {'NO15 M_spec(M)':14s} | {'IO0 M_spec(M)':13s} | {'NO0/IO0':7s}")
phase_rows = {}
for fw in [1.0, 2.0, 3.0, 4.0, 5.0, 7.0, 10.0, 15.0, 20.0, 22.0, 25.0, 30.0]:
    mp, msM, fres, E_s = solve_discovery("NO", 0.0,   fw * 1e-3, "Majorana", profile_ep=(fw in [3.0, 15.0, 25.0]))
    _,  msD, _,    _   = solve_discovery("NO", 0.0,   fw * 1e-3, "Dirac")
    _,  ms15, _,   _   = solve_discovery("NO", 0.015, fw * 1e-3, "Majorana")
    _,  msIO, _,   _   = solve_discovery("IO", 0.0,   fw * 1e-3, "Majorana")
    phase_rows[fw] = (mp, msM, msD, fres, ms15, msIO)
    print(f"{fw:5.1f} | {mp:9.1f} | {msM:13.1f} | {msD:13.1f} | {fres:7.4f} | {ms15:14.1f} | {msIO:13.1f} | {msM/msIO:7.2f}")

# Assert key bimodal cliff milestones
assert 135.0 < phase_rows[3.0][1] < 142.0   # nu_2 unlock (~138 g Maj)
assert 1780.0 < phase_rows[15.0][1] < 1850.0 # nu_3 window (~1816 g Maj)
assert 40.0 < phase_rows[15.0][5] < 43.0    # IO (~41.6 g Maj)
assert phase_rows[15.0][1] / phase_rows[15.0][5] > 43.0  # >43x penalty of minimal NO vs IO!
assert phase_rows[15.0][1] / phase_rows[3.0][1] > 13.0   # >13x mass drop across nu_2 unlock cliff!

# 3-sigma Dirac-vs-Majorana discrimination with 0% and 10% clustering/XS systematic
def solve_DM_3sigma(ordering, m0_eV, fwhm_eV, sigma_sys=0.10, b_ext=1e-2, t_yr=3.0):
    ms, Usq = get_nu_masses_and_U(ordering, m0_eV)
    sigma = fwhm_eV / FWHM_FACTOR
    x, dx = make_grid(ms, sigma)
    sM_d = convolved_cnb_unit(x, ms, Usq, sigma, "Majorana", True)
    sD_d = convolved_cnb_unit(x, ms, Usq, sigma, "Dirac",    True)
    b_d  = convolved_beta_unit(x, ms, Usq, sigma)
    m = sD_d > 1e-10
    sM = sM_d[m] * dx[m]; sD = sD_d[m] * dx[m]; bd = b_d[m] * dx[m]; bex = b_ext * t_yr * dx[m]

    def Z_DM(E):
        no = E * (sM + bd) + bex; bk = E * bd + bex; sDk = E * sD
        def q_th(th):
            mu = th * sDk + bk
            ll = 2.0 * np.sum(np.where(no > 0, no * np.log(no / np.maximum(mu, 1e-300)) - (no - mu), mu))
            return ll + (((th - 1.0) / sigma_sys)**2 if sigma_sys > 0 else 0.0)
        q = q_th(1.0) if sigma_sys == 0.0 else minimize_scalar(q_th, bounds=(0.5, 2.5), method="bounded").fun
        return np.sqrt(max(0.0, q))

    lE = brentq(lambda x_: Z_DM(10.0**x_) - 3.0, -1.0, 9.0, xtol=1e-5)
    return 100.0 * (10.0**lE) / (R_UNIT_100g_3H * TAU_EFF_3H_3YR)

print("\n3-sigma Dirac-vs-Majorana discrimination (M_3H in g, t=3 yr, b_ext=1e-2):")
for fw in [3.0, 15.0, 20.0]:
    dm0 = solve_DM_3sigma("NO", 0.0,   fw * 1e-3, 0.0)
    dm1 = solve_DM_3sigma("NO", 0.0,   fw * 1e-3, 0.10)
    dm2 = solve_DM_3sigma("NO", 0.015, fw * 1e-3, 0.10)
    dm3 = solve_DM_3sigma("IO", 0.0,   fw * 1e-3, 0.10)
    print(f"  FWHM={fw:4.1f} meV: NO(0) sys0%={dm0:6.1f} g, sys10%={dm1:6.1f} g | NO(15) sys10%={dm2:5.1f} g | IO(0) sys10%={dm3:5.1f} g")

# 8-isotope mass, activity, foil-area & 237U background audit
_, _, _, E_no15_M = solve_discovery("NO", 0.0, 0.015, "Majorana")
_, _, _, E_no15_D = solve_discovery("NO", 0.0, 0.015, "Dirac")
_, _, _, E_no03_M = solve_discovery("NO", 0.0, 0.003, "Majorana")
_, _, _, E_io15_M = solve_discovery("IO", 0.0, 0.015, "Majorana")

print("\n8-Isotope 5-sigma + S_res>=10 Required Target Mass (t=3 yr, b_ext=1e-2):")
ISOS_MATRIX = [
    ("3H (atomic)",      3.016049,   12.32,   3.834e-45,       1.0,    None),
    ("241Pu (impulse)",  241.05685,  14.4,    1.52e-45,        1.0,    2e20),
    ("241Pu (ZPL 9.8%)", 241.05685,  14.4,    1.52e-45,        0.0983, 2e20),
    ("171Tm",            170.93643,  1.9216,  1.13e-46,        1.0,    2e20),
    ("151Sm",            150.91993,  88.8,    4.78e-48,        1.0,    2e20),
    ("106Ru",            105.90733,  1.0228,  2.94e-45,        1.0,    2e20),
    ("63Ni",             62.92967,   100.1,   6.90e-48,        1.0,    2e20),
    ("187Re",            186.95575,  4.33e10, 2.16e-52,        1.0,    2e20),
    ("163Ho (EC)",       162.92873,  4570.0,  BAR_SIGMA_163HO, 1.0,    None),
]
print(f"{'Isotope':17s} | {'NO15 M (kg)':11s} | {'NO15 D (kg)':11s} | {'NO3 M (kg)':10s} | {'IO15 M (kg)':11s} | {'Act NO15(Bq)':12s} | {'Area(m^2)':10s}")
t_yr = 3.0
iso_out = {}
for name, A, thalf, bsig, feff, n2d in ISOS_MATRIX:
    tau_eff = (thalf / np.log(2.0)) * (1.0 - 2.0**(-t_yr / thalf)) if thalf < 1e7 else t_yr
    R_1kg = (1000.0 * N_A / A) * (bsig * feff) * C_CM_S * N0_CM3 * SEC_PER_YR
    m15M = E_no15_M / (R_1kg * tau_eff)
    m15D = E_no15_D / (R_1kg * tau_eff)
    m03M = E_no03_M / (R_1kg * tau_eff)
    mIO  = E_io15_M / (R_1kg * tau_eff)
    N15 = m15M * 1000.0 * N_A / A
    act = N15 * (np.log(2.0) / (thalf * SEC_PER_YR))
    area = f"{N15/n2d:.2e}" if n2d is not None else "trap/calor"
    iso_out[name] = (m15M, m15D, m03M, mIO, act)
    print(f"{name:17s} | {m15M:11.3e} | {m15D:11.3e} | {m03M:10.3e} | {mIO:11.3e} | {act:12.2e} | {area:>10s}")

# Secular-equilibrium 237U beta background in 362 kg 241Pu (BR_alpha = 2.45e-5, Q_beta(237U) ~ 248 keV dominant)
act_Pu_NO15 = iso_out["241Pu (impulse)"][4]
b_237U_eV_yr = (2.45e-5 * act_Pu_NO15 * SEC_PER_YR) / 2.48e5
print(f"241Pu (362 kg) secular-equilibrium 237U beta background at 20.8 keV: ~{b_237U_eV_yr:.2e} yr^-1 eV^-1")
# 163Ho calorimeter pixels at 300 Bq/pixel for NO 15 meV (19.5 t) and NO 3 meV (1.48 t):
pix_Ho_15 = iso_out["163Ho (EC)"][4] / 300.0
pix_Ho_03 = (iso_out["163Ho (EC)"][4] * (iso_out["163Ho (EC)"][2] / iso_out["163Ho (EC)"][0])) / 300.0
print(f"163Ho calorimeter pixel count at 300 Bq/pixel: {pix_Ho_15:.2e} (NO 15 meV), {pix_Ho_03:.2e} (NO 3 meV)")

# External background sensitivity check (NO m1=0, Majorana, t=3 yr)
print("\nExternal background sensitivity M_spec (M_PLR) in g of 3H (NO m1=0, Maj, t=3 yr):")
for fw in [3.0, 15.0, 20.0]:
    parts = []
    for bext in [1e-4, 1e-2, 1.0, 10.0, 100.0]:
        mp_b, ms_b, _, _ = solve_discovery("NO", 0.0, fw * 1e-3, "Majorana", b_ext=bext)
        parts.append(f"b={bext:.0e}:{ms_b:.0f}({mp_b:.0f})g")
    print(f"  FWHM={fw:4.1f} meV: " + " | ".join(parts))

# ==============================================================================
# 4. DEC 2026 NON-CAPTURE BENCHMARK AUDIT (NuFIT 7.0 minimal NO, m1=0)
# ==============================================================================
print("\n=== SECTION 4: DEC 2026 NON-CAPTURE BENCHMARK AUDIT (NuFIT 7.0 minimal NO, m1=0) ===")
ms_no, Usq_no = get_nu_masses_and_U("NO", 0.0)
p_typ = 3.1514 * T_NU_EV  # 0.5283 meV
E_no = np.sqrt(p_typ**2 + ms_no**2)
beta_no = p_typ / E_no
beta_earth = 1.23e-3

# 4a. Stodolsky spin-torque (Bauer & Shergold 2207.12413 Eq. (56)-(57), 208Pb, R=1 cm, N_m=2, a0=1e-15 cm s^-2)
A_ii = Usq_no - 0.5  # g_A^e = -1/2
stod_RHS_D = 2.18e11 * (208.0 / 82.0)  # 5.53e11
# Standard Dirac CnuB: nu_L + nubar_R add with factor 2 in helicity term
stod_LHS_D = abs(np.sum(A_ii * (3.0 - beta_no**2) / np.maximum(beta_no, beta_earth) * 2.0))
eta_stod_D = stod_RHS_D / stod_LHS_D
print(f"Stodolsky torque (208Pb, a0=1e-15 cm/s^2): Dirac eta_min = {eta_stod_D:.2e} (Majorana: infinity / identically 0)")
assert 1.5e9 < eta_stod_D < 2.5e9

# 4b. Coherent elastic NC scattering (Bauer & Shergold 2207.12413 Eq. (62)-(63), 208Pb, rho=11.34 g/cm^3, a0=1e-15 cm/s^2)
QV_A = (208.0 - 2.0 * 82.0 * (1.0 - 2.0 * 0.2312)) / 208.0  # ~0.576
QA_A_BS = (208.0 - 2.0 * 82.0) / 208.0                       # BS22 proxy (nonzero); true spin-0 208Pb has Q_A = 0!
dp_no = E_no * beta_earth
coh_LHS_D_true = np.sum((dp_no / p_typ**2) * (QV_A**2) * E_no * 2.0)
coh_LHS_M_true = np.sum((dp_no / p_typ**2) * (beta_no**2 * QV_A**2) * E_no * 2.0)
coh_LHS_M_BS   = np.sum((dp_no / p_typ**2) * (beta_no**2 * QV_A**2 + 3.0 * (2.0 - beta_no**2) * QA_A_BS**2) * E_no * 2.0)
eta_coh_D = 6.70e14 / coh_LHS_D_true
eta_coh_M_true = 3.35e14 / coh_LHS_M_true
eta_coh_M_BS   = 3.35e14 / coh_LHS_M_BS
print(f"Coherent NC scattering (208Pb spin-0 Q_A=0, a0=1e-15 cm/s^2): Dirac eta_min = {eta_coh_D:.2e}, Majorana eta_min = {eta_coh_M_true:.2e} (with BS22 Q_A=A-2Z: {eta_coh_M_BS:.2e})")

# 4c. Ion storage ring resonant bound-beta capture (Bauer & Shergold 2207.12413 Eq. (76), 157Gd on nu_3=50.06 meV)
Q_Gd = 10.95e3  # eV
E_nu3 = E_no[2]  # 50.064 meV
gamma_b_Gd = Q_Gd / E_nu3
E_beam_TeV_u = gamma_b_Gd * U_EV / 1e12
x_Gd = 8.91e-8  # t = 1 yr
delta_b = 1e-4
delta_nu3 = (p_typ**2 / (2.0 * E_nu3**2))
RHS_acc = 9.58e6 * 25.0 * (10.95 / 10.0)**7 * (0.010 / E_nu3)**4 * ((1.0 - np.exp(-1.0)) / x_Gd)
LHS_acc_D = Usq_no[2] / np.sqrt(delta_nu3**2 + delta_b**2)
eta_acc_D = RHS_acc / LHS_acc_D
eta_acc_M = 0.5 * eta_acc_D
print(f"Ion storage ring (157Gd RBb on nu_3, gamma={gamma_b_Gd:.2e}, {E_beam_TeV_u:.0f} TeV/u): Dirac eta_min = {eta_acc_D:.2e}, Majorana = {eta_acc_M:.2e}")

# 4d. Spherical Earth refractive asymmetry tunneling parameter (Kalia 2404.11664: delta^(3/2) k R_earth >> 1 required)
delta_ref = 1e-8
R_earth_cm = 6.371e8
k_nu_cm = p_typ / HBAR_C_EV_CM
kalia_param = (delta_ref**1.5) * k_nu_cm * R_earth_cm
print(f"Kalia (2404.11664) spherical-Earth tunneling parameter delta^(3/2) k R_earth = {kalia_param:.3f} (<< 1; >> 1 required for flat-Earth limit -> asymmetry O(delta) ~ 1e-8)")
assert kalia_param < 0.05

elapsed = time.time() - t_start
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
