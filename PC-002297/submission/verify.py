#!/usr/bin/env python3
"""
Verification script for PC-002297 (revision round 2 of issue #11701):
Quantitative test of the repeating partial-TDE model for ESO 243-49 HLX-1
(Yu, Mummery & Guolo 2026, arXiv:2609.38694) and non-nuclear IMBH assembly bounds.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network calls.
Separates unconditional soft-state internal tests (Sections 1, 2, 4) from
conditional extensions depending on orbital-timing (Section 3) and low-state
outer-disk extrapolation (Section 5) assumptions, alongside the 2022 Chandra
90% CI compatibility check (Section 5), NR GW-recoil survival chains (Section 6),
VMS wind ceilings & host-cluster mass ratios (Section 7), and discovery-window
consistency tests (Section 8) reported in SOLUTION.md, README.md, and CHANGES.md.
"""

import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy import optimize, special, stats

t_start = time.time()

# ---------------------------------------------------------------------------
# Physical Constants (CGS, CODATA 2018 / IAU 2015)
# ---------------------------------------------------------------------------
G = 6.67430e-8
c = 2.99792458e10
M_sun = 1.98847e33
R_sun = 6.957e10
sigma_SB = 5.670374419e-5
a_rad = 4.0 * sigma_SB / c
h_P = 6.62607015e-27
k_B = 1.380649e-16
m_p = 1.67262192369e-24
keV_erg = 1.602176634e-9
day = 86400.0
yr = 365.25 * day
AU = 1.495978707e13
pc = 3.08567758149e18
Mpc = 1e6 * pc
rho_sun = 3.0 * M_sun / (4.0 * np.pi * R_sun**3)
kappa_es = 0.34  # Solar-composition (X=0.7) electron-scattering opacity [cm^2/g]
mu_mol = 0.61    # Mean molecular weight for fully ionized solar gas

print("=" * 78)
print("PC-002297 VERIFICATION SUITE (REVISION 2)")
print("=" * 78)

# ===========================================================================
# SECTION 1: UNCONDITIONAL TEST I — 3D Hill-Limit Roche-Lobe Integration &
#            Press-Teukolsky Tidal Energy (within 2609.38694 soft-state fit)
# ===========================================================================
print("\n[1] UNCONDITIONAL TEST I: 3D Hill-Limit Roche-Lobe Cutoff & Press-Teukolsky Tidal Energy")


def hill_roche_radius(alpha_rot, n_th=100, n_ph=100):
    """Exact 3D volume-equivalent Roche radius f_L = R_L / (q^(1/3) r_p) in the
    Hill limit (q = M_star / M_bh << 1).
    Potential in units of q^(1/3) r_p:
      Phi(X,Y,Z) = -1/R - 0.5*(2+alpha_rot)*X^2 - 0.5*(alpha_rot-1)*Y^2 + 0.5*Z^2
    where alpha_rot = Omega_rot^2 / (G M_bh / r_p^3).
    """
    x_L1 = (2.0 + alpha_rot) ** (-1.0 / 3.0)
    Phi_L1 = -1.0 / x_L1 - 0.5 * (2.0 + alpha_rot) * x_L1**2

    th = np.linspace(0.0, 0.5 * np.pi, n_th)
    ph = np.linspace(0.0, 0.5 * np.pi, n_ph)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    nx = np.sin(TH) * np.cos(PH)
    ny = np.sin(TH) * np.sin(PH)
    nz = np.cos(TH)
    c2 = 0.5 * ((2.0 + alpha_rot) * nx**2 + (alpha_rot - 1.0) * ny**2 - nz**2)

    lo = np.full_like(c2, 1e-7)
    hi = np.full_like(c2, x_L1)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        val = -1.0 / mid - c2 * mid**2 - Phi_L1
        lo = np.where(val < 0.0, mid, lo)
        hi = np.where(val >= 0.0, mid, hi)
    r_surf = 0.5 * (lo + hi)
    vol = 8.0 * np.trapezoid(
        np.trapezoid((1.0 / 3.0) * r_surf**3 * np.sin(TH), ph, axis=1), th, axis=0
    )
    f_L = (3.0 * vol / (4.0 * np.pi)) ** (1.0 / 3.0)
    return x_L1, f_L


roche_cases = [
    ("Circular synchronous (e=0, Eggleton limit)", 1.0),
    ("Eccentric non-rotating (e->1, alpha_rot=0)", 0.0),
    ("Eccentric pseudo-sync (e=0.97, alpha_rot=1.97)", 1.97),
    ("Parabolic sync at peri (e=1, alpha_rot=2.0)", 2.0),
]
roche_res = {}
for label, arot in roche_cases:
    xl1, fL = hill_roche_radius(arot)
    roche_res[arot] = (xl1, fL)
    print(f"  {label:48s}: x_L1={xl1:.4f}, beta_RLOF={fL:.4f} (rp/Rt<={1.0/fL:.3f})")

# Verify Eggleton (1983) limit (0.49) and Ryu+20 (2001.03502 Eq. 17: R_hat_t = 2.1 r_t -> beta_min = 0.4762)
assert abs(roche_res[1.0][1] - 0.4933) < 0.002
assert 0.455 < roche_res[1.97][1] < 0.462
assert 0.542 < roche_res[0.0][1] < 0.550
beta_min_ryu = 1.0 / 2.1  # 0.47619 (Ryu+20 Paper II Eq. 17)
assert roche_res[2.0][1] < beta_min_ryu < roche_res[0.0][1]

# Exact deformed-contour Press-Teukolsky (1977) quadrupole tidal energy deposition
# for n=3/2 polytrope (0.5 Msun fully convective star: omega_f=1.455, Q_f=0.491, Lee & Ostriker 1986)
omega_f_n15 = 1.455
Q_f_n15 = 0.491


def pt77_log10_dE_over_Ebind(eta_val, omega_f=omega_f_n15, Q_f=Q_f_n15, eps_scale=1.0):
    """Evaluate exact parabolic m=-2 quadrupole orbital integral K_{2,-2}(y) via
    analytic continuation along u = s + i*(1 - eps) below the order-4 pole u = +i,
    factoring out exp(-2*sqrt(2)*y/3) to avoid floating-point underflow.
    Returns (log10 T_2, log10(Delta E_tide / (G M*^2 / R*))).
    """
    y = omega_f * eta_val
    z = math.sqrt(2.0) * y
    eps = eps_scale * min(0.5, 1.0 / math.sqrt(z))
    s_max = 10.0 / math.sqrt(z)
    s = np.linspace(-s_max, s_max, 20001)
    u = s + 1j * (1.0 - eps)
    phase = 1j * z * (u + u**3 / 3.0) + (2.0 / 3.0) * z
    integ = math.sqrt(2.0) / (1.0 + 1j * u) ** 4 * np.exp(phase)
    I_scaled = float(np.real(np.trapezoid(integ, s)))
    W2m2 = math.sqrt(3.0 * np.pi / 10.0)
    K_scaled = (W2m2 / (2.0 * np.pi)) * I_scaled
    log10_T2 = math.log10(2.0 * np.pi**2 * Q_f**2 * K_scaled**2) - (4.0 * z / 3.0) / math.log(10.0)
    beta_val = eta_val ** (-2.0 / 3.0)
    log10_dE = 6.0 * math.log10(beta_val) + log10_T2
    return log10_T2, log10_dE


# Verify contour independence at eta = 3.0
_, chk1 = pt77_log10_dE_over_Ebind(3.0, eps_scale=1.0)
_, chk2 = pt77_log10_dE_over_Ebind(3.0, eps_scale=0.7)
assert abs(chk1 - chk2) < 1e-6

M_bh_med = 10**4.5 * M_sun
r_g_med = G * M_bh_med / c**2
r_0_quoted = 2.8e13  # Yu, Mummery & Guolo (2026, 2609.38694) quoted median r_0

Rt_05 = 0.53 * R_sun * (M_bh_med / (0.5 * M_sun)) ** (1.0 / 3.0)
Rt_10 = 1.00 * R_sun * (M_bh_med / (1.0 * M_sun)) ** (1.0 / 3.0)
rp_med = r_0_quoted / 2.0
beta_05_med = Rt_05 / rp_med
beta_10_med = Rt_10 / rp_med
eta_05_med = (rp_med / Rt_05) ** 1.5
eta_10_med = (rp_med / Rt_10) ** 1.5

logT2_05, logdE_05 = pt77_log10_dE_over_Ebind(eta_05_med)
logT2_10, logdE_10 = pt77_log10_dE_over_Ebind(eta_10_med)
print("  HLX-1 median (r_0=2.8e13 cm, r_p=1.4e13 cm):")
print(
    f"    0.5 Msun MS: Rt={Rt_05:.3e} cm, rp/Rt={rp_med/Rt_05:.2f}, beta={beta_05_med:.4f}, "
    f"2*beta^3={2*beta_05_med**3:.3e}, eta={eta_05_med:.2f}, log10(dE/Ebind)={logdE_05:.2f}"
)
print(
    f"    1.0 Msun MS: Rt={Rt_10:.3e} cm, rp/Rt={rp_med/Rt_10:.2f}, beta={beta_10_med:.4f}, "
    f"2*beta^3={2*beta_10_med**3:.3e}, eta={eta_10_med:.2f}, log10(dE/Ebind)={logdE_10:.2f}"
)

assert abs(beta_05_med - 0.1049) < 0.001
assert abs(beta_10_med - 0.1571) < 0.001
assert 2 * beta_05_med**3 < 2.5e-3
assert logdE_05 < -35.0
assert logdE_10 < -19.0

# Exact donor mean-density ceiling at r_0 = 2.8e13 cm, e = 0.9715
e_hlx = 0.9715
rp_hlx = r_0_quoted / (1.0 + e_hlx)
rho_max_ryu = 3.0 * M_bh_med / (4.0 * np.pi * (beta_min_ryu * rp_hlx) ** 3)
R_min_ryu = (rho_sun / rho_max_ryu) ** (1.0 / 3.0)
rho_05_ms = 3.0 * (0.5 * M_sun) / (4.0 * np.pi * (0.53 * R_sun) ** 3)
print(
    f"  Donor density ceiling (Ryu+20 beta_min=0.476, e=0.9715): "
    f"rho_star <= {rho_max_ryu:.4f} g/cm^3 = {rho_max_ryu/rho_sun:.4f} rho_sun"
)
print(f"  Minimum donor radius: R_star >= {R_min_ryu:.2f} Rsun (M*/Msun)^(1/3)")
print(
    f"  Density excess factor: 0.5 Msun MS = {rho_05_ms/rho_max_ryu:.1f}x; "
    f"1.0 Msun MS = {rho_sun/rho_max_ryu:.1f}x"
)
assert 0.047 < rho_max_ryu < 0.050
assert 3.05 < R_min_ryu < 3.12
assert rho_05_ms / rho_max_ryu > 95.0
assert rho_sun / rho_max_ryu > 28.0

# ===========================================================================
# SECTION 2: UNCONDITIONAL TEST I (cont.) — Full 2D Posterior & Eccentricity
#            Propagation for HLX-1 (arXiv:2609.38694)
# ===========================================================================
print("\n[2] UNCONDITIONAL TEST I (cont.): Full Joint Posterior & Eccentricity Propagation (arXiv:2609.38694)")

sig_M = 0.20
sig_r = 0.30
# Infer exact correlation rho from 2609.38694's published r_0 / R_t(1Msun) = 12 +8/-5
sig_ratio_pub = 0.5 * (math.log10(20.0 / 12.0) + math.log10(12.0 / 7.0))
rho_pub = (sig_ratio_pub**2 - sig_r**2 - (4.0 / 9.0) * sig_M**2) / ((4.0 / 3.0) * sig_M * sig_r)
print(
    f"  Published 68% CI sigma[log10(r0/Rt)] = {sig_ratio_pub:.4f} -> "
    f"inferred rho(logM, log r0/rg) = {rho_pub:.3f}"
)
assert -0.75 < rho_pub < -0.65

# Direct check from 2609.38694's published marginal posterior r_0 / R_t(1Msun) = 12 +8/-5
mu_log_rat_pub = math.log10(12.0)
shift_05 = -math.log10(0.53 / (0.5 ** (1.0 / 3.0)))  # +0.1754 dex for 0.5 Msun (0.53 Rsun)
print("  Direct from 2609.38694 published marginal r_0/R_t(1Msun) = 12 +8/-5 (no rho assumption):")
direct_pub_z = {}
for e_val in [0.99, 0.97, 0.90, 0.70, 0.50]:
    log_thresh = math.log10((1.0 + e_val) / beta_min_ryu)
    z05_dir = (mu_log_rat_pub + shift_05 - log_thresh) / sig_ratio_pub
    z10_dir = (mu_log_rat_pub - log_thresh) / sig_ratio_pub
    p05_dir = float(stats.norm.sf(z05_dir))
    p10_dir = float(stats.norm.sf(z10_dir))
    direct_pub_z[e_val] = (p05_dir, z05_dir, p10_dir, z10_dir)
    if e_val in (0.99, 0.97, 0.50):
        print(
            f"    e={e_val:.2f}: 0.5 Msun P={p05_dir:.4f} ({z05_dir:.2f}sig) | "
            f"1.0 Msun P={p10_dir:.4f} ({z10_dir:.2f}sig)"
        )

# 2D correlated Gaussian posterior from (log M = 4.5+-0.2, log(r0/rg) = 3.8+-0.3)
rng = np.random.default_rng(20261227)
N_mc = 100000
post_table = {}
for rho_val in [-0.70, -0.50, 0.00]:
    cov = np.array([[sig_M**2, rho_val * sig_M * sig_r], [rho_val * sig_M * sig_r, sig_r**2]])
    samps = rng.multivariate_normal([4.5, 3.8], cov, size=N_mc)
    M_s = 10.0 ** samps[:, 0] * M_sun
    r0_s = 10.0 ** samps[:, 1] * (G * M_s / c**2)
    Rt1_s = R_sun * (M_s / M_sun) ** (1.0 / 3.0)
    Rt05_s = 0.53 * R_sun * (M_s / (0.5 * M_sun)) ** (1.0 / 3.0)
    rat1 = r0_s / Rt1_s
    q16, q50, q84 = np.percentile(rat1, [16, 50, 84])
    mu_rat_2d = math.log10((10**3.8 * r_g_med) / Rt_10)
    sig_rat_2d = math.sqrt(sig_r**2 + (4.0 / 9.0) * sig_M**2 + (4.0 / 3.0) * rho_val * sig_M * sig_r)
    print(f"  [2D rho={rho_val:+.2f}] r0/Rt(1Msun) = {q50:.1f} (+{q84-q50:.1f}/-{q50-q16:.1f})")
    for e_val in [0.99, 0.97, 0.90, 0.70, 0.50]:
        rp_s = r0_s / (1.0 + e_val)
        p05_mc = float(np.mean((Rt05_s / rp_s) >= beta_min_ryu))
        p10_mc = float(np.mean((Rt1_s / rp_s) >= beta_min_ryu))
        log_thresh = math.log10((1.0 + e_val) / beta_min_ryu)
        z05_ex = (mu_rat_2d + shift_05 - log_thresh) / sig_rat_2d
        z10_ex = (mu_rat_2d - log_thresh) / sig_rat_2d
        p05_ex = float(stats.norm.sf(z05_ex))
        p10_ex = float(stats.norm.sf(z10_ex))
        assert abs(p05_mc - p05_ex) < 4.0 * math.sqrt(max(p05_ex * (1.0 - p05_ex), 1e-6) / N_mc) + 1e-4
        assert abs(p10_mc - p10_ex) < 4.0 * math.sqrt(max(p10_ex * (1.0 - p10_ex), 1e-6) / N_mc) + 1e-4
        post_table[(rho_val, e_val)] = (p05_ex, z05_ex, p10_ex, z10_ex)
        if e_val in (0.99, 0.97, 0.50):
            print(
                f"    e={e_val:.2f}: 0.5 Msun P={p05_ex:.4f} (MC {p05_mc:.4f}, {z05_ex:.2f}sig) | "
                f"1.0 Msun P={p10_ex:.4f} (MC {p10_mc:.4f}, {z10_ex:.2f}sig)"
            )

assert direct_pub_z[0.97][1] > 2.75 and direct_pub_z[0.50][1] > 3.30
assert post_table[(-0.70, 0.99)][1] > 2.95
assert post_table[(-0.70, 0.97)][1] > 2.98
assert post_table[(-0.70, 0.50)][1] > 3.45
assert post_table[(-0.70, 0.97)][3] > 2.20
assert post_table[(0.00, 0.99)][1] > 2.05

# ===========================================================================
# SECTION 3: CONDITIONAL EXTENSION I (timing assumption) — Evolved-Donor
#            Orbital-Energy Normalization, Tests of arXiv:2609.38694 Sec. 4.3
#            Timing Hypotheses, GR Precession & GW Drift
# ===========================================================================
print("\n[3] CONDITIONAL TEST I (timing): Orbital-Energy Normalization, Sec. 4.3 Hypotheses, GR Precession & GW Drift")

# Peak MJDs: E2-E7 from Yan+15 Table 3 (1508.03155); E8 from Soria+26 Table 1 (2607.26137:
# 2018-10-30 MJD 58422.0 is +553 d and 2022-05-22 MJD 59721.7 is +1853 d -> peak MJD 57869)
peaks_mjd = np.array([55060.0, 55446.0, 55792.0, 56178.0, 56586.0, 57060.0, 57869.0])
P_days = np.diff(peaks_mjd)
a_orb = (G * M_bh_med * (P_days * day) ** 2 / (4.0 * np.pi**2)) ** (1.0 / 3.0)
e_seq = 1.0 - rp_med / a_orb
eps_orb = -G * M_bh_med / (2.0 * a_orb)
deps = np.diff(eps_orb)

ebind_05ms = G * (0.5 * M_sun) / (0.53 * R_sun)
ebind_sg35 = G * (1.0 * M_sun) / (3.5 * R_sun)
ebind_rg10 = G * (1.0 * M_sun) / (10.0 * R_sun)
scale_sg_vs_ms = ebind_05ms / ebind_sg35
scale_rg_vs_ms = ebind_05ms / ebind_rg10

print(f"  Intervals (E2->E8, d): {[float(x) for x in P_days]}")
print(f"  Semi-major axes (AU):  {[round(float(x), 2) for x in (a_orb/AU)]}")
print(f"  Eccentricities:        {[round(float(x), 4) for x in e_seq]}")
print(f"  Delta eps_orb (1e14 erg/g): {[round(float(x), 3) for x in (deps/1e14)]}")
print(f"  Binding-energy reduction vs 0.5Msun MS: 3.5Rsun SG = {scale_sg_vs_ms:.2f}x, 10Rsun RGB = {scale_rg_vs_ms:.2f}x")
print(f"  Delta eps / (GM*/R*) [0.5Msun MS (cf. Yu+26 Fig. 9)]: {[round(float(x), 3) for x in (deps/ebind_05ms)]}")
print(f"  Delta eps / (GM*/R*) [1Msun 3.5Rsun SG]:              {[round(float(x), 3) for x in (deps/ebind_sg35)]}")
print(f"  Delta eps / (GM*/R*) [1Msun 10Rsun RGB]:              {[round(float(x), 3) for x in (deps/ebind_rg10)]}")

assert abs(deps[-1] / ebind_sg35 - 2.051) < 0.01
assert abs(deps[-2] / ebind_sg35 - 0.719) < 0.01
assert abs(deps[-1] / ebind_rg10 - 5.859) < 0.02

# Quantitative tests of Yu+26 Sec. 4.3 timing hypotheses:
# (a) Intervening failed-disk pericenter return between E7 and E8
P_failed_eq = np.array([386.0, 346.0, 386.0, 408.0, 474.0, 404.5, 404.5])
a_failed = (G * M_bh_med * (P_failed_eq * day) ** 2 / (4.0 * np.pi**2)) ** (1.0 / 3.0)
eps_failed = -G * M_bh_med / (2.0 * a_failed)
deps_failed_step = float(eps_failed[5] - eps_failed[4])  # 474 d -> 404.5 d contraction
mono_deficit_d = 2.0 * P_days[-2] - P_days[-1]  # 2*474 - 809 = 139 d
print(
    f"  Sec. 4.3 Hypothesis A (failed-disk return in E7->E8): 2*P(E6->E7) = {2*P_days[-2]:.0f} d > 809 d "
    f"(deficit = {mono_deficit_d:.0f} d)"
)
print(
    f"    Equal split (404.5 d): Delta eps(474->404.5 d) = {deps_failed_step/1e14:+.3f}e14 erg/g -> "
    f"{deps_failed_step/ebind_05ms:+.3f} (0.5Msun MS), {deps_failed_step/ebind_sg35:+.3f} (3.5Rsun SG), "
    f"{deps_failed_step/ebind_rg10:+.3f} (10Rsun RGB)"
)
assert mono_deficit_d == 139.0
assert deps_failed_step < -4.0e14
assert abs(deps_failed_step / ebind_sg35 - (-0.763)) < 0.01

# (b) Varying disk-formation delay tau_form (Eq. 24 of 2609.38694) at constant P_orb
for P_const in [380.0, 386.0]:
    dtau = P_days - P_const
    cum_tau = np.cumsum(dtau)
    drift_E4_E8 = float(cum_tau[-1] - cum_tau[1])
    print(
        f"  Sec. 4.3 Hypothesis B (constant P_orb={P_const:.0f} d): "
        f"step dtau={[int(x) for x in dtau]} d, E4->E8 cumulative drift = {drift_E4_E8:+.0f} d ({drift_E4_E8/P_const:.2f} P_orb)"
    )
    if P_const == 380.0:
        assert abs(drift_E4_E8 - 557.0) < 1e-6

# GR apsidal precession per orbit & stream self-intersection radius R_SI
dphi_gr = 6.0 * np.pi * G * M_bh_med / (c**2 * rp_med * (1.0 + e_seq[0]))
one_minus_e = 1.0 - e_seq[0]
r_ap = (1.0 + e_seq[0]) * a_orb[0]
R_SI = (1.0 + e_seq[0]) * rp_med / (1.0 - e_seq[0] * math.cos(0.5 * dphi_gr))
print(f"  GR apsidal precession at rp=1.4e13 cm ({rp_med/r_g_med:.0f} rg): dphi={dphi_gr:.4e} rad ({math.degrees(dphi_gr):.3f} deg)")
print(f"  (1/8)*dphi^2 = {0.125*dphi_gr**2:.3e} << 1-e = {one_minus_e:.4f} -> R_SI = {R_SI/AU:.2f} AU (R_SI/r_ap = {R_SI/r_ap:.5f})")
assert 0.125 * dphi_gr**2 < 1e-4 * one_minus_e
assert R_SI / r_ap > 0.9999

# Peters (1964) GW period drift
P_ref = 380.0 * day
a_ref = (G * M_bh_med * P_ref**2 / (4.0 * np.pi**2)) ** (1.0 / 3.0)
e_ref = 1.0 - rp_med / a_ref
f_e_peters = (1.0 + (73.0 / 24.0) * e_ref**2 + (37.0 / 96.0) * e_ref**4) / (1.0 - e_ref**2) ** 3.5
da_dt_gw = -(64.0 / 5.0) * G**3 * M_bh_med * M_sun * (M_bh_med + M_sun) / (c**5 * a_ref**3) * f_e_peters
dP_dt_gw = 1.5 * (P_ref / a_ref) * da_dt_gw
dP_orb_gw_d = dP_dt_gw * P_ref / day
print(f"  Peters (1964) GW drift (1Msun, P=380d, e={e_ref:.4f}): dP/dt={dP_dt_gw:.3e}, Delta P/orbit={dP_orb_gw_d:.3e} d/orbit")
assert dP_dt_gw < 0.0 and abs(dP_orb_gw_d) < 1e-7

# ===========================================================================
# SECTION 4: UNCONDITIONAL TEST II — Exact FitTeD Soft-State Thin-Disk
#            Viscous-Timescale Inconsistency & Vertical Structure at r_0
# ===========================================================================
print("\n[4] UNCONDITIONAL TEST II: Exact FitTeD Soft-State Viscous-Timescale Inconsistency & Vertical Structure")


def solve_ss_vertical(M_bh_g, r_cm, Sigma, Teff):
    """Self-consistent vertical hydrostatic + radiative balance with combined
    Thomson + Kramers opacity and P_tot = P_gas + P_rad (FitTeD Eq. 18).
    """
    Om = math.sqrt(G * M_bh_g / r_cm**3)

    def resid(logTc):
        Tc = 10.0**logTc
        bq = 2.0 * a_rad * Tc**4 / (3.0 * Sigma)
        cq = k_B * Tc / (mu_mol * m_p)
        H = (bq + math.sqrt(bq**2 + 4.0 * Om**2 * cq)) / (2.0 * Om**2)
        rho = Sigma / (2.0 * H)
        kap = kappa_es + 5.0e24 * rho * Tc ** (-3.5)
        Tc_new = ((3.0 / 8.0) * kap * Sigma * Teff**4) ** 0.25
        return math.log10(Tc_new) - logTc

    Tc = 10.0 ** optimize.brentq(resid, 3.0, 8.5)
    bq = 2.0 * a_rad * Tc**4 / (3.0 * Sigma)
    cq = k_B * Tc / (mu_mol * m_p)
    H = (bq + math.sqrt(bq**2 + 4.0 * Om**2 * cq)) / (2.0 * Om**2)
    rho = Sigma / (2.0 * H)
    P_gas = rho * k_B * Tc / (mu_mol * m_p)
    P_rad = a_rad * Tc**4 / 3.0
    kap = kappa_es + 5.0e24 * rho * Tc ** (-3.5)
    return Tc, H / r_cm, P_gas / P_rad, kap


Omega_r0 = math.sqrt(G * M_bh_med / r_0_quoted**3)
L_Edd_med = 4.0 * np.pi * G * M_bh_med * c / kappa_es
Mdot_Edd_med = L_Edd_med / (0.1 * c**2)
Teff_edd_r0 = (3.0 * G * M_bh_med * Mdot_Edd_med / (8.0 * np.pi * sigma_SB * r_0_quoted**3)) ** 0.25

# Check steady Shakura-Sunyaev thin disk at r_0 = 2.8e13 cm (6000 r_g) for alpha = 0.1, 0.3
ss_steady = {}
for alpha_ss in [0.1, 0.3]:
    def res_ss(logSig):
        Sig = 10.0**logSig
        _, HR, _, _ = solve_ss_vertical(M_bh_med, r_0_quoted, Sig, Teff_edd_r0)
        nu = alpha_ss * (HR * r_0_quoted) ** 2 * Omega_r0
        return math.log10(Mdot_Edd_med / (3.0 * np.pi * nu)) - logSig

    Sig_ss = 10.0 ** optimize.brentq(res_ss, 1.0, 8.0)
    Tc, HR, Pr, kap = solve_ss_vertical(M_bh_med, r_0_quoted, Sig_ss, Teff_edd_r0)
    tv_ss_d = (4.0 / 27.0) / (alpha_ss * HR**2 * Omega_r0) / day
    ss_steady[alpha_ss] = (Sig_ss, Tc, HR, Pr, kap, tv_ss_d)
    print(
        f"  Steady SS (alpha={alpha_ss:.1f}, Mdot_Edd) at r0=6000 rg: "
        f"Sigma={Sig_ss:.0f} g/cm^2, Tc={Tc:.0f} K, H/R={HR:.4f}, Pgas/Prad={Pr:.2f}, "
        f"t_visc={tv_ss_d:.0f} d ({tv_ss_d/365.25:.1f} yr)"
    )

assert ss_steady[0.1][3] > 1.2 and ss_steady[0.3][3] > 1.2
assert ss_steady[0.1][5] > 7000.0 and ss_steady[0.3][5] > 2800.0

ep_visc_checks = [
    ("E2", 26.54, -3.24, 10800.0),
    ("E3", 32.83, -3.35, 10501.0),
    ("E4", 20.27, -3.55, 10000.0),
    ("E8", 19.07, -3.68,  9500.0),
]
for name, tv, logMd, Teff_loc in ep_visc_checks:
    Sig = 10.0**logMd * M_sun / (2.0 * np.pi * r_0_quoted**2)
    Tc, HR, Pr, kap = solve_ss_vertical(M_bh_med, r_0_quoted, Sig, Teff_loc)
    aHR2 = (4.0 / 27.0) / (Omega_r0 * tv * day)
    alpha_req = aHR2 / HR**2
    HR_req_03 = math.sqrt(aHR2 / 0.3)
    print(
        f"  {name} (t_visc={tv:5.2f}d, Teff={Teff_loc:5.0f}K): Sigma={Sig:5.1f}, Tc={Tc:5.0f}K, "
        f"H/R={HR:.4f}, Pgas/Prad={Pr:.2f}, alpha_req={alpha_req:6.1f}, H/R_req(a=0.3)={HR_req_03:.3f}"
    )
    assert alpha_req > 65.0
    assert HR_req_03 > 0.11

print("  FitTeD stress-index mu sensitivity (E3, H/R=0.0073):")
for mu_s in [-0.5, 0.0, 0.1, 0.25, 0.5]:
    fac = 4.0 / (3.0 * (3.0 - 2.0 * mu_s) ** 2)
    aHR2 = fac / (Omega_r0 * 32.83 * day)
    alpha_mu = aHR2 / 0.0073**2
    HR_mu = math.sqrt(aHR2 / 0.3)
    print(
        f"    mu={mu_s:+.2f}: fac={fac:.4f}, alpha(H/R)^2={aHR2:.4e}, "
        f"alpha_req={alpha_mu:6.1f}, H/R_req(a=0.3)={HR_mu:.3f}"
    )
    assert alpha_mu > 35.0

# Full 2D posterior propagation of alpha_req (rho=-0.70, conservative isothermal T_c=1e5 K + rad pressure)
cov_70 = np.array([[sig_M**2, -0.70 * sig_M * sig_r], [-0.70 * sig_M * sig_r, sig_r**2]])
samps_v = rng.multivariate_normal([4.5, 3.8], cov_70, size=50000)
M_sv = 10.0 ** samps_v[:, 0] * M_sun
r0_sv = 10.0 ** samps_v[:, 1] * (G * M_sv / c**2)
tv_sv = np.maximum(rng.normal(27.0, 6.0, size=50000), 5.0) * day
Om_sv = np.sqrt(G * M_sv / r0_sv**3)
vK_sv = np.sqrt(G * M_sv / r0_sv)
aHR2_sv = (4.0 / 27.0) / (Om_sv * tv_sv)
cs_1e5 = math.sqrt(k_B * 1e5 / (mu_mol * m_p))
HR_rad_sv = 15.0 * (G * M_sv / c**2) / r0_sv
HR_cons_sv = np.hypot(cs_1e5 / vK_sv, HR_rad_sv)
alpha_post = aHR2_sv / HR_cons_sv**2
HR_req_post = np.sqrt(aHR2_sv / 0.3)
p_alpha_gt1 = float(np.mean(alpha_post > 1.0))
p_alpha_gt03 = float(np.mean(alpha_post > 0.3))
a16, a50, a84 = np.percentile(alpha_post, [16, 50, 84])
h16, h50, h84 = np.percentile(HR_req_post, [16, 50, 84])
print("  2D Posterior propagation (N=50k, rho=-0.70, conservative Tc=1e5 K):")
print(
    f"    alpha_req = {a50:.1f} (+{a84-a50:.1f}/-{a50-a16:.1f}), "
    f"P(alpha>1)={p_alpha_gt1:.4f}, P(alpha>0.3)={p_alpha_gt03:.4f}"
)
print(
    f"    H/R_req(a=0.3) = {h50:.3f} (+{h84-h50:.3f}/-{h50-h16:.3f}), "
    f"P(H/R_req>0.1)={float(np.mean(HR_req_post>0.1)):.4f}"
)
assert p_alpha_gt1 > 0.998
assert p_alpha_gt03 > 0.999

# ===========================================================================
# SECTION 5: CONDITIONAL EXTENSION II (low-state outer-disk extrapolation) —
#            Stacked FitTeD Disk vs Soria+26 (2607.26137) 2010-2022 HST+Chandra
#            (2022 Chandra 90% CI Compatibility + Conditional UV/Truncation Test)
# ===========================================================================
print("\n[5] CONDITIONAL TEST II (low-state): Stacked FitTeD Disk vs Soria+26 5-Epoch HST + 2022 Chandra CI Check")


def ccm89_k(lam_A, R_V=3.1):
    """Cardelli, Clayton & Mathis (1989) extinction law k(lambda) = A(lambda)/E(B-V)."""
    x = 1e4 / np.asarray(lam_A, dtype=float)
    a = np.zeros_like(x)
    b = np.zeros_like(x)
    m_ir = x < 1.1
    a[m_ir] = 0.574 * x[m_ir] ** 1.61
    b[m_ir] = -0.527 * x[m_ir] ** 1.61
    m_opt = (x >= 1.1) & (x < 3.3)
    y = x[m_opt] - 1.82
    a[m_opt] = (
        1 + 0.17699 * y - 0.50447 * y**2 - 0.02427 * y**3 + 0.72085 * y**4
        + 0.01979 * y**5 - 0.77530 * y**6 + 0.32999 * y**7
    )
    b[m_opt] = (
        1.41338 * y + 2.28305 * y**2 + 1.07233 * y**3 - 5.38434 * y**4
        - 0.62251 * y**5 + 5.30260 * y**6 - 2.09002 * y**7
    )
    m_uv = (x >= 3.3) & (x <= 8.0)
    xu = x[m_uv]
    Fa = np.where(xu >= 5.9, -0.04473 * (xu - 5.9) ** 2 - 0.009779 * (xu - 5.9) ** 3, 0.0)
    Fb = np.where(xu >= 5.9, 0.2130 * (xu - 5.9) ** 2 + 0.1207 * (xu - 5.9) ** 3, 0.0)
    a[m_uv] = 1.752 - 0.316 * xu - 0.104 / ((xu - 4.67) ** 2 + 0.341) + Fa
    b[m_uv] = -3.090 + 1.825 * xu + 1.206 / ((xu - 4.62) ** 2 + 0.263) + Fb
    return R_V * (a + b / R_V)


def calzetti00_k(lam_A, R_V=4.05):
    """Calzetti et al. (2000) attenuation law k(lambda)."""
    lam_um = np.asarray(lam_A, dtype=float) * 1e-4
    k = np.zeros_like(lam_um)
    m1 = lam_um < 0.63
    l1 = lam_um[m1]
    k[m1] = 2.659 * (-2.156 + 1.509 / l1 - 0.198 / l1**2 + 0.011 / l1**3) + R_V
    m2 = lam_um >= 0.63
    l2 = lam_um[m2]
    k[m2] = 2.659 * (-1.857 + 1.040 / l2) + R_V
    return k


lams_hst = np.array([1519.3, 2820.5, 3354.5, 3923.7, 5308.4, 7651.4])
z_hlx = 0.0224
lams_rest = lams_hst / (1.0 + z_hlx)
A_yu26 = 0.02 * ccm89_k(lams_hst) + 0.09 * calzetti00_k(lams_rest)
A_soria26 = 0.011 * ccm89_k(lams_hst) + 0.136 * ccm89_k(lams_rest)

# Exact FitTeD Green's function (Mummery et al. 2025, 2408.15048 Eqs. 9-15, mu=0)
a_spin = -0.2
cos_i = math.cos(math.radians(54.0))
z1_k = 1.0 + (1.0 - a_spin**2) ** (1.0 / 3.0) * ((1.0 + a_spin) ** (1.0 / 3.0) + (1.0 - a_spin) ** (1.0 / 3.0))
z2_k = math.sqrt(3.0 * a_spin**2 + z1_k**2)
r_I = (3.0 + z2_k - np.sign(a_spin) * math.sqrt((3.0 - z1_k) * (3.0 + z1_k + 2.0 * z2_k))) * r_g_med
r_0_ft = 10**3.8 * r_g_med
x_0_ft = 2.0 * r_0_ft / r_I
alp_ft = 0.75


def f_alpha_ft(x, a=alp_ft):
    t1 = (x**a / (2.0 * a)) * np.sqrt(1.0 - 2.0 / x) * (
        1.0 - (1.0 / (x * (a - 1.0))) * special.hyp2f1(1.0, 1.5 - a, 2.0 - a, 2.0 / x)
    )
    t2 = (2.0 ** (a - 2.0) / (a * (a - 1.0))) * math.sqrt(np.pi) * special.gamma(2.0 - a) / special.gamma(1.5 - a)
    return t1 + t2


f0_ft = float(f_alpha_ft(x_0_ft))
c0_ft = x_0_ft ** (1.0 / 8.0) * (1.0 - 2.0 / x_0_ft) ** (0.75 - 0.375 / alp_ft) * (f0_ft * math.exp(1.0 / x_0_ft)) ** (-0.5)
r_grid = np.geomspace(r_I * 1.001, 200.0 * r_0_ft, 1800)
x_grid = 2.0 * r_grid / r_I
fx_grid = f_alpha_ft(x_grid)
rg_r = r_g_med / r_grid
B_fac = 1.0 + a_spin * rg_r**1.5
D_fac = np.maximum(1.0 - 3.0 * rg_r + 2.0 * a_spin * rg_r**1.5, 1e-6)


def fitted_sigma_and_T4(dt_days, M_d_Msun, t_visc_days):
    if dt_days <= 0.0:
        return np.zeros_like(r_grid), np.zeros_like(r_grid)
    M_d = M_d_Msun * M_sun
    w = (2.0 / 9.0) * math.sqrt(G * M_bh_med * r_0_ft**3) / (t_visc_days * day)
    tau = math.sqrt(2.0 / (G * M_bh_med * r_I)) * (w / r_I) * (1.0 - r_I / r_0_ft) * (dt_days * day)
    arg = fx_grid * f0_ft / (2.0 * tau)
    expo = -((fx_grid - f0_ft) ** 2) / (4.0 * tau)
    bess = special.ive(1.0 / (4.0 * alp_ft), arg)
    pref = (M_d / (2.0 * np.pi * r_I**2 * c0_ft)) * np.sqrt(
        x_grid ** (-alp_ft) * fx_grid * np.exp(-1.0 / x_grid) * (1.0 - 2.0 / x_grid) ** (2.5 - 0.75 / alp_ft)
    )
    Sig = pref * (x_grid ** (-0.75) / tau) * np.exp(expo) * bess
    T4 = (0.75 / sigma_SB) * np.sqrt(G * M_bh_med / r_grid**5) * w * Sig * (B_fac / D_fac**1.5)
    return Sig, np.maximum(T4, 0.0)


Sig_chk, _ = fitted_sigma_and_T4(1.0, 10 ** (-3.35), 32.83)
mass_ratio_chk = float(np.trapezoid(2.0 * np.pi * r_grid * Sig_chk, r_grid) / (10 ** (-3.35) * M_sun))
print(f"  FitTeD Green's function mass conservation check (t=1 d): ratio = {mass_ratio_chk:.6f}")
assert abs(mass_ratio_chk - 1.0) < 1e-3


def f_col_done(T):
    f = np.ones_like(T)
    m1 = (T >= 3e4) & (T <= 1e5)
    f[m1] = (T[m1] / 3e4) ** 0.82
    m2 = T > 1e5
    kT_keV = k_B * T[m2] / keV_erg
    f[m2] = np.minimum((72.0 / kT_keV) ** (1.0 / 9.0), 2.7)
    return f


def B_nu(nu, T):
    x = np.minimum(h_P * nu / (k_B * np.maximum(T, 1.0)), 700.0)
    return (2.0 * h_P * nu**3 / c**2) / np.expm1(x)


epochs_E2_E8 = [
    (55045.0, -3.24, 26.54),
    (55431.0, -3.35, 32.83),
    (55777.0, -3.55, 20.27),
    (56163.0, -3.53, 27.70),
    (56571.0, -3.43, 31.39),
    (57045.0, -3.46, 30.80),
    (57854.0, -3.68, 19.07),
]
epochs_E0_E8 = [(53315.0, -3.24, 26.54), (54760.0, -3.24, 26.54)] + epochs_E2_E8

# Soria+26 Table 1 HST photometry (exact MJDs; 2010 F140LP at 55452.28, F300X at 55462.60)
hst_obs = [
    ("2010", 55462.60, 55452.28, 24.34, 0.08, 24.01, 0.02),
    ("2012", 56250.76, 56250.66, 24.75, 0.08, 24.63, 0.02),
    ("2013", 56478.80, 56478.14, 25.79, 0.08, 25.52, 0.02),
    ("2018", 58422.00, 58421.92, 25.93, 0.08, 25.79, 0.02),
    ("2022", 59721.64, 59721.58, 26.00, 0.08, 26.00, 0.02),
]

d_L_98 = 98.0 * Mpc


def ab_to_nuLnu(m_ab, lam_A, A_lam):
    f_nu = 10.0 ** (-0.4 * (m_ab - A_lam + 48.60))
    nu_obs = c / (lam_A * 1e-8)
    return 4.0 * np.pi * d_L_98**2 * nu_obs * f_nu


def stacked_T(mjd, ep_list=epochs_E2_E8):
    T4 = np.zeros_like(r_grid)
    for t0_e, lMd, tv in ep_list:
        if mjd > t0_e:
            _, t4_e = fitted_sigma_and_T4(mjd - t0_e, 10.0**lMd, tv)
            T4 += t4_e
    return T4**0.25


nu140 = c / (lams_rest[0] * 1e-8)
nu300 = c / (lams_rest[1] * 1e-8)
E_X_grid = np.geomspace(0.3, 10.0, 60)
nu_X_grid = E_X_grid * keV_erg / h_P
E_hard_grid = np.geomspace(1.0, 10.0, 40)
nu_hard_grid = E_hard_grid * keV_erg / h_P

mod_results = {}
for epname, mjd_ref, mjd_140, m140, e140, m300, e300 in hst_obs:
    T = stacked_T(mjd_ref)
    fc = f_col_done(T)
    L_bol = float(2.0 * np.trapezoid(sigma_SB * T**4 * 2.0 * np.pi * r_grid, r_grid))
    kT_peak = float(np.max(fc * T) * k_B / keV_erg)
    mod140 = float(nu140 * 4 * np.pi * cos_i * np.trapezoid(B_nu(nu140, fc * T) * fc ** (-4) * 2 * np.pi * r_grid, r_grid))
    mod300 = float(nu300 * 4 * np.pi * cos_i * np.trapezoid(B_nu(nu300, fc * T) * fc ** (-4) * 2 * np.pi * r_grid, r_grid))
    # Exact-MJD F140LP (relevant for 2010: MJD 55452.28 vs 55462.60)
    T_140 = stacked_T(mjd_140)
    fc_140 = f_col_done(T_140)
    mod140_ex = float(nu140 * 4 * np.pi * cos_i * np.trapezoid(B_nu(nu140, fc_140 * T_140) * fc_140 ** (-4) * 2 * np.pi * r_grid, r_grid))
    Lnu_X = np.array([4 * np.pi * cos_i * np.trapezoid(B_nu(nu, fc * T) * fc ** (-4) * 2 * np.pi * r_grid, r_grid) for nu in nu_X_grid])
    Lx_mod = float(np.trapezoid(Lnu_X, nu_X_grid))
    Lnu_hard = np.array([4 * np.pi * cos_i * np.trapezoid(B_nu(nu, fc * T) * fc ** (-4) * 2 * np.pi * r_grid, r_grid) for nu in nu_hard_grid])
    Lhard_mod = float(np.trapezoid(Lnu_hard, nu_hard_grid))
    T_at_r0 = float(np.interp(r_0_ft, r_grid, T))
    r_10k = float(r_grid[T > 1e4][-1]) if np.any(T > 1e4) else 0.0
    obs140_yu = ab_to_nuLnu(m140, lams_hst[0], A_yu26[0])
    obs300_yu = ab_to_nuLnu(m300, lams_hst[1], A_yu26[1])
    obs140_so = ab_to_nuLnu(m140, lams_hst[0], A_soria26[0])
    mod_results[epname] = {
        "Lx": Lx_mod,
        "Lhard": Lhard_mod,
        "Lbol_Edd": L_bol / L_Edd_med,
        "kT_peak": kT_peak,
        "mod140": mod140,
        "mod140_ex": mod140_ex,
        "obs140_yu": obs140_yu,
        "mod300": mod300,
        "obs300_yu": obs300_yu,
        "obs140_so": obs140_so,
        "T_r0": T_at_r0,
        "r_10k": r_10k,
    }
    print(
        f"  {epname}: Lbol/LEdd={L_bol/L_Edd_med:.4f}, kTmax={kT_peak:.3f} keV, Lx={Lx_mod:.2e} | "
        f"F140 mod={mod140:.2e}, obs(Yu)={obs140_yu:.2e} (obs/mod={obs140_yu/mod140:.2f}, Soria={obs140_so/mod140:.2f}) | "
        f"F140/F300 mod={mod140/mod300:.2f}, obs={obs140_yu/obs300_yu:.2f} | T(r0)={T_at_r0:.0f}K | R(T>1e4)={r_10k:.2e}"
    )

# Exact 2010 split-MJD check (F140LP on MJD 55452.28 vs F300X on MJD 55462.60)
r2010 = mod_results["2010"]
print(
    f"  2010 exact Table 1 MJD split (55452.28 / 55462.60): "
    f"F140 mod={r2010['mod140_ex']:.2e} (obs/mod={r2010['obs140_yu']/r2010['mod140_ex']:.2f}), "
    f"F140/F300 mod={r2010['mod140_ex']/r2010['mod300']:.2f} vs obs={r2010['obs140_yu']/r2010['obs300_yu']:.2f}"
)

# 2022 Chandra X-ray comparison against ALL THREE published Soria+26 low-N_H 90% CIs
Lx_22 = mod_results["2022"]["Lx"]
Lhard_22 = mod_results["2022"]["Lhard"]
hard_frac_22 = Lhard_22 / Lx_22
print("  2022 Chandra X-ray comparison (Soria+26 Sec. 3.2, 90% CI):")
print(f"    Stacked FitTeD L_X(0.3-10 keV) = {Lx_22:.2e} erg/s (kT_col,max={mod_results['2022']['kT_peak']:.3f} keV, 1-10 keV frac={hard_frac_22:.4f})")
print(f"    vs diskbb:    6.9 (+6.1/-3.5) e39 -> [3.40e39, 1.30e40] erg/s -> INSIDE 90% CI")
print(f"    vs power-law: 8.6 (+8.4/-3.9) e39 -> [4.70e39, 1.70e40] erg/s -> INSIDE 90% CI")
print(f"    vs blackbody: 4.9 (+5.1/-2.3) e39 -> [2.60e39, 1.00e40] erg/s -> {Lx_22/1.00e40:.2f}x upper bound (no demonstrated X-ray over-prediction)")
assert 3.4e39 <= Lx_22 <= 1.30e40
assert 4.7e39 <= Lx_22 <= 1.70e40
assert 1.00 < Lx_22 / 1.00e40 < 1.10
assert hard_frac_22 < 1e-3  # Ultrasoft thermal disk vs hard 2022 Chandra spectrum

# Also check including 2004+2008 pre-E2 disks for 2022
T_22e = stacked_T(59721.64, epochs_E0_E8)
fc_22e = f_col_done(T_22e)
mod140_22_ext = float(nu140 * 4 * np.pi * cos_i * np.trapezoid(B_nu(nu140, fc_22e * T_22e) * fc_22e ** (-4) * 2 * np.pi * r_grid, r_grid))
print(f"  2022 F140LP including 2004+2008 disks: mod={mod140_22_ext:.2e}, obs(Yu)/mod={mod_results['2022']['obs140_yu']/mod140_22_ext:.2f}")

# Extinction- & distance-independent color evolution Delta(m_F140LP - m_F300X) from 2010 -> 2022
r2022 = mod_results["2022"]
dcol_obs = (26.00 - 26.00) - (24.34 - 24.01)  # -0.330 mag (bluing)
sig_dcol_obs = math.sqrt(0.08**2 + 0.02**2 + 0.08**2 + 0.02**2)  # 0.1166 mag
dcol_mod_same = -2.5 * math.log10((r2022["mod140"] / r2022["mod300"]) / (r2010["mod140"] / r2010["mod300"]))
dcol_mod_split = -2.5 * math.log10((r2022["mod140_ex"] / r2022["mod300"]) / (r2010["mod140_ex"] / r2010["mod300"]))
z_dcol_same = abs(dcol_obs - dcol_mod_same) / sig_dcol_obs
z_dcol_split = abs(dcol_obs - dcol_mod_split) / sig_dcol_obs
print(
    f"  Color evolution 2010->2022 Delta(m_F140-m_F300) [conditional on low-state outer-disk extrapolation]:\n"
    f"    obs = {dcol_obs:+.3f}+/-{sig_dcol_obs:.3f} mag (bluing)\n"
    f"    FitTeD (simultaneous 2010 MJD 55462.6) = {dcol_mod_same:+.3f} mag (reddening, {z_dcol_same:.2f} sigma)\n"
    f"    FitTeD (exact Table 1 split 2010 MJDs) = {dcol_mod_split:+.3f} mag (reddening, {z_dcol_split:.2f} sigma)"
)

# Constant old-cluster blackbody from Soria+26 Table 3 (T_bb,c=4720 K, R_bb,c=8.49e13 cm)
T_cl_old = 4720.0
R_cl_old = 8.49e13
cl140 = float(nu140 * 4.0 * np.pi**2 * R_cl_old**2 * B_nu(nu140, np.array([T_cl_old]))[0])
cl300 = float(nu300 * 4.0 * np.pi**2 * R_cl_old**2 * B_nu(nu300, np.array([T_cl_old]))[0])
frac_cl_140 = cl140 / r2022["obs140_yu"]
frac_cl_300 = cl300 / r2022["obs300_yu"]
dcol_cl_same = -2.5 * math.log10(((r2022["mod140"] + cl140) / (r2022["mod300"] + cl300)) / ((r2010["mod140"] + cl140) / (r2010["mod300"] + cl300)))
dcol_cl_split = -2.5 * math.log10(((r2022["mod140_ex"] + cl140) / (r2022["mod300"] + cl300)) / ((r2010["mod140_ex"] + cl140) / (r2010["mod300"] + cl300)))
z_cl_same = abs(dcol_obs - dcol_cl_same) / sig_dcol_obs
z_cl_split = abs(dcol_obs - dcol_cl_split) / sig_dcol_obs
print(
    f"  Old 4720 K cluster contribution in 2022: F140LP={frac_cl_140:.2e}, F300X={100*frac_cl_300:.2f}%\n"
    f"    disk+cluster shift: {dcol_cl_same:+.3f} mag ({z_cl_same:.2f} sig, same MJD) | {dcol_cl_split:+.3f} mag ({z_cl_split:.2f} sig, split MJD)"
)

# Canonical low/hard-state inner-disk truncation test in 2022 (r_in = r_trunc)
T22_prof = stacked_T(59721.64)
fc22_prof = f_col_done(T22_prof)
print("  2022 Low/Hard-State Inner-Disk Truncation Sensitivity (ADAF inside r_trunc):")
prev_ratio = 0.0
for rt_rg in [r_I / r_g_med, 50.0, 200.0, 500.0, 1000.0, 2000.0]:
    mask = r_grid >= rt_rg * r_g_med
    rg_m = r_grid[mask]
    Tm = T22_prof[mask]
    fcm = fc22_prof[mask]
    m140_t = float(nu140 * 4 * np.pi * cos_i * np.trapezoid(B_nu(nu140, fcm * Tm) * fcm ** (-4) * 2 * np.pi * rg_m, rg_m))
    m300_t = float(nu300 * 4 * np.pi * cos_i * np.trapezoid(B_nu(nu300, fcm * Tm) * fcm ** (-4) * 2 * np.pi * rg_m, rg_m))
    ratio_t = r2022["obs140_yu"] / m140_t
    dcol_t = -2.5 * math.log10((m140_t / m300_t) / (r2010["mod140"] / r2010["mod300"]))
    z_t = abs(dcol_obs - dcol_t) / sig_dcol_obs
    print(f"    r_trunc={rt_rg:6.1f} rg: F140={m140_t:.2e} (obs/mod={ratio_t:6.2f}x), dcol={dcol_t:+.3f} mag ({z_t:5.2f} sig)")
    assert ratio_t >= prev_ratio  # Truncating the inner disk monotonically worsens the F140LP deficit
    prev_ratio = ratio_t

assert abs(r2010["obs140_yu"] / r2010["mod140"] - 1.04) < 0.05
assert abs(r2010["obs300_yu"] / r2010["mod300"] - 0.98) < 0.05
assert r2022["obs140_yu"] / r2022["mod140"] > 2.45
assert r2022["obs140_so"] / r2022["mod140"] > 2.75
assert r2022["obs140_yu"] / mod140_22_ext > 2.10
assert dcol_obs < -0.30 and dcol_mod_same > +0.09 and z_dcol_same > 3.5
assert dcol_mod_split > +0.17 and z_dcol_split > 4.3
assert frac_cl_140 < 1e-5 and frac_cl_300 < 0.05 and z_cl_same > 3.9
assert r2022["T_r0"] < 5000.0  # T(r0) drops below H-ionization (~6500 K)

# ===========================================================================
# SECTION 6: NR GW-Recoil Benchmarks & Hierarchical Merger Survival Chains
# ===========================================================================
print("\n[6] NR GW-Recoil Benchmarks & Multi-Generation Cluster Survival (Gerosa & Kesden 2016)")


def nr_merger_step(m1, m2, s1_vec, s2_vec, Theta):
    """Exact Gerosa & Kesden (2016, arXiv:1605.01067) Eqs. 36-47."""
    q = m2 / m1
    eta = q / (1.0 + q) ** 2
    if np.ndim(q) > 0:
        tilde_chi = (s1_vec + (q**2)[:, None] * s2_vec) / ((1.0 + q) ** 2)[:, None]
        Delta = (s1_vec - q[:, None] * s2_vec) / (1.0 + q)[:, None]
    else:
        tilde_chi = (s1_vec + q**2 * s2_vec) / (1.0 + q) ** 2
        Delta = (s1_vec - q * s2_vec) / (1.0 + q)

    tchi_par = tilde_chi[..., 2]
    tchi_perp = np.hypot(tilde_chi[..., 0], tilde_chi[..., 1])
    Del_par = Delta[..., 2]
    Del_perp = np.hypot(Delta[..., 0], Delta[..., 1])
    tchi_mag2 = np.sum(tilde_chi**2, axis=-1)

    Z1 = 1.0 + (1.0 - tchi_par**2) ** (1.0 / 3.0) * (
        (1.0 + tchi_par) ** (1.0 / 3.0) + (1.0 - tchi_par) ** (1.0 / 3.0)
    )
    Z2 = np.sqrt(3.0 * tchi_par**2 + Z1**2)
    r_isco = 3.0 + Z2 - np.sign(tchi_par) * np.sqrt((3.0 - Z1) * (3.0 + Z1 + 2.0 * Z2))
    E_isco = np.sqrt(1.0 - 2.0 / (3.0 * r_isco))
    M_f = (m1 + m2) * (
        1.0
        - eta * (1.0 - 4.0 * eta) * (1.0 - E_isco)
        - 16.0 * eta**2 * (0.04827 + 4.0 * 0.01707 * tchi_par * (tchi_par + 1.0))
    )

    ell = (
        2.0 * math.sqrt(3.0)
        - 3.51712 * eta
        + 2.5763 * eta**2
        - 0.1229 * ((1.0 + q) ** 4 / (1.0 + q**2) ** 2) * tchi_mag2
        + (0.4537 * eta - 2.8904 + 2.0) * ((1.0 + q) ** 2 / (1.0 + q**2)) * tchi_par
    )
    chi_f_vec = tilde_chi.copy()
    chi_f_vec[..., 2] += eta * ell
    chi_f = np.minimum(1.0, np.linalg.norm(chi_f_vec, axis=-1))

    vm = 1.2e4 * eta**2 * ((1.0 - q) / (1.0 + q)) * (1.0 - 0.93 * eta)
    vs_perp = 6.9e3 * eta**2 * Del_par
    vs_par = (
        16.0
        * eta**2
        * (
            Del_perp * (3677.76 + 2.0 * 2481.21 * tchi_par + 4.0 * 1792.45 * tchi_par**2 + 8.0 * 1506.52 * tchi_par**3)
            + 2.0 * tchi_perp * Del_par * (1140.0 + 2.0 * 2481.0 * tchi_par)
        )
        * np.cos(Theta)
    )
    vk = np.sqrt(vm**2 + 2.0 * vm * vs_perp * math.cos(math.radians(145.0)) + vs_perp**2 + vs_par**2)
    return M_f, chi_f, vk


mf_b1, cf_b1, vk_b1 = nr_merger_step(1.0, 1.0, np.zeros(3), np.zeros(3), 0.0)
mf_b2, cf_b2, vk_b2 = nr_merger_step(1.0, 0.36, np.zeros(3), np.zeros(3), 0.0)
mf_b3, cf_b3, vk_b3 = nr_merger_step(1.0, 1.0, np.array([1.0, 0.0, 0.0]), np.array([-1.0, 0.0, 0.0]), 0.0)
th50 = math.radians(50.0)
mf_b4, cf_b4, vk_b4 = nr_merger_step(
    1.0, 1.0, np.array([math.sin(th50), 0.0, math.cos(th50)]), np.array([-math.sin(th50), 0.0, math.cos(th50)]), 0.0
)
print(f"  Benchmark 1 (q=1.00, non-spin):      vk={vk_b1:.2f} km/s, chi_f={cf_b1:.4f}, Mf/M={mf_b1/2:.4f}")
print(f"  Benchmark 2 (q=0.36, non-spin peak): vk={vk_b2:.2f} km/s")
print(f"  Benchmark 3 (q=1.00, superkick):     vk={vk_b3:.2f} km/s")
print(f"  Benchmark 4 (q=1.00, 50deg hangup):  vk={vk_b4:.1f} km/s")
assert abs(vk_b1) < 1e-10 and abs(cf_b1 - 0.6865) < 0.001 and abs(mf_b1 / 2 - 0.9517) < 0.001
assert abs(vk_b2 - 175.21) < 0.1
assert abs(vk_b3 - 3677.76) < 0.05
assert 4900.0 < vk_b4 < 4950.0


def run_chain_mc(M_seed, chi_seed, M_target, m2, chi2, v_esc_list, N_trials=10000):
    M = np.full(N_trials, float(M_seed))
    chi = np.full(N_trials, float(chi_seed))
    max_vk = np.zeros(N_trials)
    while np.min(M) < M_target:
        act = M < M_target
        na = int(np.sum(act))
        ct1 = rng.uniform(-1.0, 1.0, na)
        st1 = np.sqrt(1.0 - ct1**2)
        p1 = rng.uniform(0.0, 2.0 * np.pi, na)
        s1 = chi[act, None] * np.stack([st1 * np.cos(p1), st1 * np.sin(p1), ct1], axis=-1)
        ct2 = rng.uniform(-1.0, 1.0, na)
        st2 = np.sqrt(1.0 - ct2**2)
        p2 = rng.uniform(0.0, 2.0 * np.pi, na)
        s2 = chi2 * np.stack([st2 * np.cos(p2), st2 * np.sin(p2), ct2], axis=-1)
        Th = rng.uniform(0.0, np.pi, na)
        mf, cf, vk = nr_merger_step(M[act], np.full(na, m2), s1, s2, Th)
        M[act] = mf
        chi[act] = cf
        max_vk[act] = np.maximum(max_vk[act], vk)
    return {v: float(np.mean(max_vk < v)) for v in v_esc_list}, float(np.median(max_vk)), float(np.median(chi))


v_esc_grid = [50, 100, 150, 250, 400]
chain_results = {}
for M_seed, M_targ, label in [
    (30.0, 300.0, "1G BH (30->300 Msun)"),
    (30.0, 1000.0, "1G BH (30->1000 Msun)"),
    (150.0, 1000.0, "Small seed (150->1000 Msun)"),
    (300.0, 1000.0, "Med seed (300->1000 Msun)"),
    (500.0, 3000.0, "Runaway seed (500->3000 Msun)"),
    (1000.0, 30000.0, "Heavy seed (1000->3e4 Msun)"),
]:
    n_tr = 5000 if M_targ >= 30000 else 10000
    surv, med_vk, med_cf = run_chain_mc(M_seed, 0.1, M_targ, 25.0, 0.1, v_esc_grid, N_trials=n_tr)
    chain_results[label] = (surv, med_vk, med_cf)
    s_str = ", ".join([f"v={v}:{surv[v]:.4f}" for v in v_esc_grid])
    print(f"  {label:30s}: med(max_vk)={med_vk:6.1f} km/s, chi_end={med_cf:.2f} | {s_str}")

assert chain_results["1G BH (30->300 Msun)"][0][150] < 1e-3
assert chain_results["1G BH (30->1000 Msun)"][0][150] < 1e-3
assert chain_results["Small seed (150->1000 Msun)"][0][100] < 1e-3
assert chain_results["Runaway seed (500->3000 Msun)"][0][50] > 0.98

for rh_pc in [1.0, 3.0]:
    M_cl_nsc = (300e5) ** 2 * (rh_pc * pc) / (2.0 * G) / M_sun
    print(f"  Cluster mass for v_esc=300 km/s at r_h={rh_pc:.1f} pc: M_cl = {M_cl_nsc:.2e} Msun")
    assert M_cl_nsc > 1.0e7

# Kroupa (2001) IMF BH mass fraction & Martinez+26 (2602.23431 Eq. 20) binary-single scouring budget
m_imf = np.geomspace(0.08, 150.0, 50000)
xi_imf = np.where(m_imf < 0.5, (m_imf / 0.5) ** (-1.3), (m_imf / 0.5) ** (-2.3))
M_imf_tot = float(np.trapezoid(m_imf * xi_imf, m_imf))
m_bh_lowZ = np.where((m_imf >= 20) & (m_imf < 40), 0.5 * m_imf, np.where((m_imf >= 40) & (m_imf <= 100), 40.0, 0.0))
m_bh_sol = np.where((m_imf >= 20) & (m_imf <= 150), 10.0, 0.0)
f_bh_lowZ = float(np.trapezoid(m_bh_lowZ * xi_imf, m_imf) / M_imf_tot)
f_bh_sol = float(np.trapezoid(m_bh_sol * xi_imf, m_imf) / M_imf_tot)
scour_per_efold = 1.0 / (0.14 * 5.0)
print(f"  Kroupa IMF BH mass fraction: low-Z={100*f_bh_lowZ:.2f}%, solar-Z={100*f_bh_sol:.2f}%")
print(f"  Martinez+26 Eq.(20) BH scouring rate per e-folding: dM_ej / d(ln 1/a) = {scour_per_efold:.2f} M_bh")
assert 0.06 < f_bh_lowZ < 0.07 and 0.03 < f_bh_sol < 0.035
assert abs(scour_per_efold - 1.4286) < 0.001

# ===========================================================================
# SECTION 7: VMS Wind Ceiling (Vink 2018 / Rantala+26 Eq. 5) & MGG-11
# ===========================================================================
print("\n[7] VMS Wind Ceiling (Rantala+26 Eq. 5) Applied to MGG-11 & >=1e4 Msun Off-Nuclear Systems")


def vink18_mdot(m_msun, Z_Zsun):
    return 10.0 ** (-9.13 + 2.1 * math.log10(m_msun) + 0.74 * math.log10(Z_Zsun))


M_mgg11 = 3.5e5
rh_mgg11 = 1.2
Sigma_mgg11 = M_mgg11 / (2.0 * np.pi * rh_mgg11**2)
vesc_mgg11 = math.sqrt(2.0 * G * (M_mgg11 * M_sun) / (rh_mgg11 * pc)) / 1e5
print(f"  MGG-11: M_cl={M_mgg11:.1e} Msun, r_h={rh_mgg11} pc -> Sigma_h={Sigma_mgg11:.2e} Msun/pc^2, v_esc={vesc_mgg11:.1f} km/s")
assert 3.8e4 < Sigma_mgg11 < 4.0e4 and 48.0 < vesc_mgg11 < 52.0

wind_caps = {}
for Z_val in [0.01, 0.10, 0.25, 0.50, 1.00]:
    m_3myr = optimize.brentq(lambda m: m / vink18_mdot(m, Z_val) - 3.0e6, 50.0, 1e6)
    wind_caps[Z_val] = m_3myr
    print(f"  Z={Z_val:4.2f} Zsun: Vink (2018) t_wind=3 Myr evaporation mass = {m_3myr:6.0f} Msun")

assert 5500 < wind_caps[0.01] < 6000
assert 240 < wind_caps[1.00] < 275

# Quantitative mass-ratio and runaway-ceiling comparison for >=1e4 Msun off-nuclear IMBH systems
# with published host-cluster masses (separating X-ray transients from non-X-ray dynamical clusters)
massive_offnuc_systems = [
    ("X-ray",     "ESO 243-49 HLX-1", 3.162e4, 3.5e6),   # Yu+26 M_bh, Soria+26 5-10 Gyr cluster (~2-5e6 Msun, mid 3.5e6)
    ("X-ray",     "3XMM J2150-05",    5.0e4,   2.0e7),   # Lin+18 M_bh (~5e4-1e5), Guolo 2026 M_cl=10^(7.3+-0.3)
    ("X-ray",     "EP240222a",        7.7e4,   8.1e6),   # Jin+25 slimdisk M_bh=7.7+-4.0e4, host log M*=6.91
    ("Dynamical", "Omega Centauri",   1.66e4,  3.5e6),   # Goold+26 M_bh,min=1.66e4, M_cl~3.5e6 (non-X-ray)
    ("Dynamical", "M31 B023-G078",    9.1e4,   6.22e6),  # Pechetti+22 M_bh=9.1e4, M_cl=6.22e6 (non-X-ray)
]
print("  Mass ratios M_bh/M_cl & excess over Rantala+26 6000 Msun low-Z runaway ceiling:")
for kind, name, mbh, mcl in massive_offnuc_systems:
    frac = mbh / mcl
    exc_6k = mbh / 6000.0
    exc_vink = mbh / wind_caps[0.01]
    print(
        f"    [{kind:9s}] {name:17s}: M_bh={mbh:.2e}, M_cl={mcl:.2e}, M_bh/M_cl={100*frac:.2f}%, "
        f"M_bh/6000={exc_6k:4.1f}x (M_bh/5717={exc_vink:4.1f}x)"
    )
    assert mbh > 6000.0

# ===========================================================================
# SECTION 8: Quantitative PC-002297 Discovery Window (Self-Consistent Feeding)
# ===========================================================================
print("\n[8] Quantitative PC-002297 Discovery Window (M_bh in [500, 6000] Msun)")

print("  Channel 3b (radiative MS donor M*=1.0 Msun >= 0.7 Msun [Bandopadhyay+25 stable], beta=0.60):")
for M_w in [500.0, 1500.0, 3000.0, 6000.0]:
    Mb = M_w * M_sun
    rg = G * Mb / c**2
    L_Edd = 4.0 * np.pi * G * Mb * c / kappa_es
    Mdot_Edd = L_Edd / (0.1 * c**2)
    Rt_1 = R_sun * (Mb / M_sun) ** (1.0 / 3.0)
    rp_w = Rt_1 / 0.60
    r0_w = 2.0 * rp_w
    T_in_eff = (3.0 * G * Mb * Mdot_Edd / (8.0 * np.pi * sigma_SB * (6.0 * rg) ** 3) * 0.0566) ** 0.25
    kT_col = 1.7 * k_B * T_in_eff / keV_erg
    Sig_w = 1e-3 * M_sun / (2.0 * np.pi * r0_w**2)
    Teff_w = (3.0 * G * Mb * Mdot_Edd / (8.0 * np.pi * sigma_SB * r0_w**3)) ** 0.25
    Tc_w, HR_w, Pr_w, kap_w = solve_ss_vertical(Mb, r0_w, Sig_w, Teff_w)
    Om_w = math.sqrt(G * Mb / r0_w**3)
    tv_01 = (4.0 / 27.0) / (0.1 * HR_w**2 * Om_w) / day
    tv_03 = (4.0 / 27.0) / (0.3 * HR_w**2 * Om_w) / day
    print(
        f"    M={M_w:5.0f} Msun: L_Edd={L_Edd:.2e} erg/s, kT_in={kT_col:.2f} keV, r0={r0_w:.2e} cm, "
        f"H/R={HR_w:.4f}, t_visc(a=0.1)={tv_01:5.1f} d, t_visc(a=0.3)={tv_03:5.1f} d"
    )
    assert L_Edd > 6e40
    assert HR_w < 0.05
    assert 50.0 < tv_03 < 300.0

Rt_075_500 = 0.772 * R_sun * (500.0 / 0.75) ** (1.0 / 3.0)
r0_min_win = 2.0 * Rt_075_500 / 0.80
print(f"  Lower r_0 bound (M_bh=500 Msun, 0.75 Msun radiative MS, beta=0.80): r_0 = {r0_min_win:.2e} cm")
assert 1.0e12 < r0_min_win < 1.3e12

# Channel 3a: Thermal-timescale RLOF from 10 Msun Hertzsprung-gap donor in <20 Myr metal-poor SSC
M_don_10 = 10.0 * M_sun
R_don_10 = 5.0 * R_sun
L_don_10 = 6000.0 * 3.828e33
t_KH_10 = G * M_don_10**2 / (R_don_10 * L_don_10) / yr
Mdot_KH_10 = 10.0 / t_KH_10
Mdot_Edd_3000 = (4.0 * np.pi * G * (3000.0 * M_sun) * c / kappa_es) / (0.1 * c**2) * yr / M_sun
print(
    f"  Channel 3a (10 Msun HG donor): t_KH={t_KH_10:.1e} yr, "
    f"Mdot_th={Mdot_KH_10:.2e} Msun/yr vs Mdot_Edd(3000 Msun)={Mdot_Edd_3000:.2e} Msun/yr"
)
assert Mdot_KH_10 > Mdot_Edd_3000

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s")
print("=" * 78)
