#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-002367:
Absolute radiative production rate of X(2370) as a pseudoscalar glueball test.

Uses only Python standard library, numpy, and scipy; no network access.
Reproduces every quantitative number, bound, chi^2, fit fraction, operator
ratio, and mixing-angle contour cited in SOLUTION.md, and asserts all key claims.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, stats

T0 = time.perf_counter()
RNG = np.random.default_rng(20261228)

# ==============================================================================
# PHYSICAL CONSTANTS & PUBLISHED INPUTS
# ==============================================================================
ALPHA_EM = 1.0 / 137.035999084
ALPHA_C = 1.0 / 134.0            # alpha(m_c) convention in Gui:1906.03666 & Chen:2605.01757
M_E = 0.00051099895              # GeV
M_JPSI = 3.096900                # GeV (PDG 2024)
GAM_JPSI = 92.6e-6               # GeV (PDG 2024: 92.6 +/- 1.7 keV)
EGAM_JPSI = 1.7e-6               # GeV
M_PSI2S = 3.686097               # GeV (PDG 2024)
GAM_PSI2S = 293.0e-6             # GeV (PDG 2024: 293 +/- 9 keV)
M_ETAC_BES = 2.98455             # GeV (BESIII PRL 2026, arXiv:2510.15247)
GAM_ETAC_BES = 29.74e-3          # GeV (29.74 +/- 0.17 +/- 0.33 MeV -> +/- 0.37 MeV)
EGAM_ETAC_BES = math.hypot(0.17, 0.33) * 1e-3
M_ETAC_PDG = 2.9841              # GeV (PDG 2024, used in HPQCD & 2605.01757)

M_X = 2.359                      # GeV (BESIII combined, arXiv:2605.26495)
GAM_X = 0.170                    # GeV (170 +44 -29 MeV, arXiv:2605.26495)

# Light meson masses (GeV)
M_PI0 = 0.1349768
M_PICH = 0.1395704
M_KS = 0.497611
M_ETA = 0.547862
M_ETAP = 0.95778
M_OMEGA = 0.78266
M_PHI = 1.019461
M_KSTAR0 = 0.89555
GAM_KSTAR0 = 0.0473

# Isospin-averaged masses & decay constants used in Giacosa et al. (arXiv:2610.00484)
M_PI_ISO = 0.1380
M_K_ISO = 0.4956
M_ETA_ISO = 0.5479
M_ETAP_ISO = 0.9578
F_PI_G = 0.0922
F_K_G = 0.1100
F_S_G = 2.0 * F_K_G - F_PI_G     # 0.1278 GeV

# BESIII 2026 Table I (arXiv:2607.20366): product BFs (x 10^-4)
# tuple: (central, stat, syst_plus, syst_minus)
BESIII_3P = {
    "KKpi":     (3.25, 0.25, 0.73, 0.75),
    "pipieta":  (3.20, 0.10, 0.90, 1.00),
    "pipietap": (1.94, 0.04, 0.33, 0.88),
    "KKetap":   (0.39, 0.05, 0.10, 0.10),
}

# Lattice QCD form-factor inputs
V_CC_HPQCD = 1.865
EV_CC_HPQCD = math.hypot(0.007, 0.008)          # 0.01063 (arXiv:2305.06231)
M_CC_0 = 4.0 * V_CC_HPQCD / (M_JPSI + M_ETAC_PDG)
EM_CC_0 = 4.0 * EV_CC_HPQCD / (M_JPSI + M_ETAC_PDG)

V_G_GUI = 0.0246
EV_G_GUI = 0.0043                                # arXiv:1906.03666


def kallen(x, y, z):
    return np.maximum(0.0, x**2 + y**2 + z**2 - 2.0 * x * y - 2.0 * x * z - 2.0 * y * z)


def p_twobody(M, m1, m2):
    if M <= m1 + m2:
        return 0.0
    return math.sqrt(max(0.0, (M**2 - (m1 + m2)**2) * (M**2 - (m1 - m2)**2))) / (2.0 * M)


def k_photon(M_parent, M_child):
    return (M_parent**2 - M_child**2) / (2.0 * M_parent)


def phi_3body_gamma(M, m1, m2, m3):
    """Exact relativistic 3-body decay phase-space integral Gamma / |M|^2 (const |M|, S_f=1) [GeV^-1]."""
    if M <= m1 + m2 + m3 + 1e-9:
        return 0.0
    s12_min = (m1 + m2)**2
    s12_max = (M - m3)**2

    def integrand(s12):
        l1 = max(0.0, (s12 - (m1 + m2)**2) * (s12 - (m1 - m2)**2))
        l2 = max(0.0, ((M + m3)**2 - s12) * ((M - m3)**2 - s12))
        return math.sqrt(l1 * l2) / s12

    val, _ = integrate.quad(integrand, s12_min, s12_max, epsabs=0.0, epsrel=1e-9, limit=200)
    return val / (256.0 * math.pi**3 * M**3)


def phi_4body_gamma_unnorm(M, masses):
    """Unnormalized exact relativistic 4-body decay integral proportional to Gamma_4(const |M|^2)."""
    m1, m2, m3, m4 = masses
    if M <= sum(masses) + 1e-9:
        return 0.0

    def outer(m12):
        p12 = p_twobody(m12, m1, m2)
        if p12 <= 0.0:
            return 0.0

        def inner(m34):
            p0 = p_twobody(M, m12, m34)
            p34 = p_twobody(m34, m3, m4)
            return 4.0 * m12 * m34 * (p0 / M) * (p12 / m12) * (p34 / m34)

        val, _ = integrate.quad(inner, m3 + m4, M - m12, epsabs=0.0, epsrel=1e-5, limit=100)
        return val

    val, _ = integrate.quad(outer, m1 + m2, M - m3 - m4, epsabs=0.0, epsrel=1e-5, limit=100)
    return val / M


# ==============================================================================
# SECTION 1: MODEL-INDEPENDENT LOWER BOUNDS, TENSION VS GUI ET AL. & EM DALITZ
# ==============================================================================
print("=" * 84)
print("SECTION 1: MODEL-INDEPENDENT LOWER BOUNDS, GUI TENSION & EM DALITZ CROSS-CHECK")
print("=" * 84)

c4 = sum(v[0] for v in BESIII_3P.values())
c3 = sum(v[0] for k, v in BESIII_3P.items() if k != "KKpi")

sp4_u = math.sqrt(sum(v[1]**2 + v[2]**2 for v in BESIII_3P.values()))
sm4_u = math.sqrt(sum(v[1]**2 + v[3]**2 for v in BESIII_3P.values()))
sp3_u = math.sqrt(sum(v[1]**2 + v[2]**2 for k, v in BESIII_3P.items() if k != "KKpi"))
sm3_u = math.sqrt(sum(v[1]**2 + v[3]**2 for k, v in BESIII_3P.items() if k != "KKpi"))

stat4 = math.sqrt(sum(v[1]**2 for v in BESIII_3P.values()))
stat3 = math.sqrt(sum(v[1]**2 for k, v in BESIII_3P.items() if k != "KKpi"))
sp4_c = math.hypot(stat4, sum(v[2] for v in BESIII_3P.values()))
sm4_c = math.hypot(stat4, sum(v[3] for v in BESIII_3P.values()))
sp3_c = math.hypot(stat3, sum(v[2] for k, v in BESIII_3P.items() if k != "KKpi"))
sm3_c = math.hypot(stat3, sum(v[3] for k, v in BESIII_3P.items() if k != "KKpi"))

print(f"Analytical sums (x 10^-4):")
print(f"  Sigma_4PPP (uncorr) = {c4:.2f} +{sp4_u:.2f} -{sm4_u:.2f}")
print(f"  Sigma_4PPP (corr)   = {c4:.2f} +{sp4_c:.2f} -{sm4_c:.2f}")
print(f"  Sigma_3PPP (uncorr) = {c3:.2f} +{sp3_u:.2f} -{sm3_u:.2f}  [dropping KKpi]")
print(f"  Sigma_3PPP (corr)   = {c3:.2f} +{sp3_c:.2f} -{sm3_c:.2f}  [dropping KKpi]")

assert abs(c4 - 8.78) < 1e-12
assert abs(c3 - 5.53) < 1e-12
r_kkpi_kketap = 3.25 / 0.39
er_kkpi_kketap = r_kkpi_kketap * math.hypot(math.hypot(0.25, 0.75) / 3.25, math.hypot(0.05, 0.10) / 0.39)
print(f"  Experimental ratio P(KKpi)/P(KKetap) = {r_kkpi_kketap:.2f} +/- {er_kkpi_kketap:.2f}")
assert abs(r_kkpi_kketap - 8.33) < 0.02 and abs(er_kkpi_kketap - 3.13) < 0.05

N_MC = 500_000
s4_u = np.zeros(N_MC)
s3_u = np.zeros(N_MC)
for k, (c, st, sp, sm) in BESIII_3P.items():
    tp, tm = math.hypot(st, sp), math.hypot(st, sm)
    z = RNG.standard_normal(N_MC)
    draw = np.where(z >= 0.0, c + tp * z, c + tm * z)
    s4_u += draw
    if k != "KKpi":
        s3_u += draw

z_sys = RNG.standard_normal(N_MC)
s4_c = np.zeros(N_MC)
s3_c = np.zeros(N_MC)
for k, (c, st, sp, sm) in BESIII_3P.items():
    draw = c + RNG.normal(0.0, st, N_MC) + np.where(z_sys >= 0.0, sp * z_sys, sm * z_sys)
    s4_c += draw
    if k != "KKpi":
        s3_c += draw

mc_summary = {}
print("\nSplit-normal Monte Carlo lower bounds (x 10^-4, N=500,000):")
for label, arr in [
    ("Sigma_4PPP_uncorr", s4_u),
    ("Sigma_4PPP_corr",   s4_c),
    ("Sigma_3PPP_uncorr", s3_u),
    ("Sigma_3PPP_corr",   s3_c),
]:
    q05, q10, q16, q50, q84 = np.percentile(arr, [5.0, 10.0, 15.8655, 50.0, 84.1345])
    mc_summary[label] = (q05, q10, q16, q50, q84)
    print(f"  {label:18s}: median={q50:.2f} (68% CI [{q16:.2f}, {q84:.2f}]), 90% CL > {q10:.2f}, 95% CL > {q05:.2f}")

# Pure glueball rates from Gui et al. (1906.03666)
def pure_glueball_br(mG):
    kG = k_photon(M_JPSI, mG)
    M_G = 2.0 * V_G_GUI / (M_JPSI + mG)
    eM_G = 2.0 * EV_G_GUI / (M_JPSI + mG)
    gam = (4.0 * ALPHA_C / 27.0) * (kG**3) * (M_G**2)
    br = gam / GAM_JPSI
    ebr = br * math.hypot(2.0 * eM_G / M_G, EGAM_JPSI / GAM_JPSI)
    return br * 1e4, ebr * 1e4, gam * 1e6, M_G

bg_2359, ebg_2359, gg_2359, MG_2359 = pure_glueball_br(2.359)
bg_2395, ebg_2395, gg_2395, MG_2395 = pure_glueball_br(2.395)
bg_2560, ebg_2560, gg_2560, MG_2560 = pure_glueball_br(2.560)
print("\nPure quenched glueball benchmark rates (Gui et al. V_hat(0) = 0.0246(43)):")
print(f"  mG=2.359 GeV: Gamma={gg_2359:.4f} keV, BR=({bg_2359:.2f} +/- {ebg_2359:.2f}) x 10^-4, M_G={MG_2359:.5f} GeV^-1")
print(f"  mG=2.395 GeV: Gamma={gg_2395:.4f} keV, BR=({bg_2395:.2f} +/- {ebg_2395:.2f}) x 10^-4 (Gui quoted: 2.31(80)e-4)")
print(f"  mG=2.560 GeV: Gamma={gg_2560:.4f} keV, BR=({bg_2560:.2f} +/- {ebg_2560:.2f}) x 10^-4 (Gui quoted: 1.07(37)e-4)")
assert abs(bg_2395 - 2.31) < 0.02
assert abs(bg_2560 - 1.07) < 0.02

print("\nDirect model-independent tension (analytic lower-side z & MC 1-sided p-value):")
for lbl, bg, sg in [
    ("2.359 GeV (rescaled)", bg_2359, ebg_2359),
    ("2.395 GeV (Gui 2019)", 2.31, 0.80),
    ("2.560 GeV (Gui 2019)", 1.07, 0.37),
]:
    bg_draw = RNG.normal(bg, sg, N_MC)
    z4u = (c4 - bg) / math.hypot(sm4_u, sg)
    z4c = (c4 - bg) / math.hypot(sm4_c, sg)
    z3u = (c3 - bg) / math.hypot(sm3_u, sg)
    z3c = (c3 - bg) / math.hypot(sm3_c, sg)
    p4u = np.mean(s4_u <= bg_draw)
    p4c = np.mean(s4_c <= bg_draw)
    p3u = np.mean(s3_u <= bg_draw)
    p3c = np.mean(s3_c <= bg_draw)
    print(f"  vs {lbl:20s}: 4PPP uncorr={z4u:.2f}s (p={p4u:.2e}), corr={z4c:.2f}s (p={p4c:.2e}) | "
          f"3PPP uncorr={z3u:.2f}s (p={p3u:.2e}), corr={z3c:.2f}s (p={p3c:.2e})")

# Kinematics-stripped M1 reduced coupling |M_P(0)| comparison across 0-+ spectrum
def eff_M0(br, mP):
    kP = k_photon(M_JPSI, mP)
    return math.sqrt(br * GAM_JPSI / ((4.0 * ALPHA_C / 27.0) * (kP**3)))

print("\nKinematics-stripped effective coupling |M_P(0)| [GeV^-1] (alpha=1/134, Gamma_Jpsi=92.6 keV):")
for name, br_val, mP in [
    ("eta(548) [PDG]",               1.090e-3, 0.54786),
    ("eta'(958) [PDG]",              5.28e-3,  0.95778),
    ("eta(1405/1475) [PDG >4.8e-3]", 4.80e-3,  1.442),
    ("eta(2225) [PDG]",              3.14e-4,  2.221),
    ("Pure G_0-+ (2.359) [Gui]",     bg_2359*1e-4, 2.359),
    ("X(2370) lower bd 8.78e-4",     8.78e-4,  2.359),
    ("X(2370) at 2.0e-3",            2.00e-3,  2.359),
    ("X(2370) at 3.5e-3",            3.50e-3,  2.359),
    ("eta_c(1S) [HPQCD]",            2.441e-2, 2.9841),
]:
    Mval = eff_M0(br_val, mP)
    print(f"  {name:30s}: |M(0)| = {Mval:.5f} GeV^-1  (ratio to M_G = {Mval/MG_2359:6.2f}x)")

# EM Dalitz QED Kroll-Wada cross-check (arXiv:2112.14369)
def kroll_wada_R(mP, Lambda=None):
    q2_min = 4.0 * M_E**2
    q2_max = (M_JPSI - mP)**2

    def integrand(u):
        q2 = math.exp(u)
        lam = (1.0 + q2 / (M_JPSI**2 - mP**2))**2 - 4.0 * M_JPSI**2 * q2 / (M_JPSI**2 - mP**2)**2
        if lam <= 0.0:
            return 0.0
        beta = math.sqrt(max(0.0, 1.0 - 4.0 * M_E**2 / q2))
        ff2 = 1.0 if Lambda is None else 1.0 / (1.0 - q2 / Lambda**2)**2
        return (ALPHA_EM / (3.0 * math.pi)) * beta * (1.0 + 2.0 * M_E**2 / q2) * (lam**1.5) * ff2

    val, _ = integrate.quad(integrand, math.log(q2_min), math.log(q2_max), epsabs=1e-13, epsrel=1e-10, limit=200)
    return val

R_eta_pt = kroll_wada_R(M_ETA, None)
R_etap_pt = kroll_wada_R(M_ETAP, None)
R_1835_175 = kroll_wada_R(1.8365, 1.75)
R_2376_pt = kroll_wada_R(2.3763, None)
R_2376_175 = kroll_wada_R(2.3763, 1.75)
R_2359_pt = kroll_wada_R(2.359, None)
R_2359_jpsi = kroll_wada_R(2.359, M_JPSI)
R_2359_175 = kroll_wada_R(2.359, 1.75)
R_2359_phi = kroll_wada_R(2.359, M_PHI)

br_dalitz = 1.08e-6
ebr_dalitz = math.hypot(0.14e-6, 0.10e-6)
br_rad_ch = 1.94e-4 / 1.5
ebr_rad_ch_p = math.hypot(0.04, 0.33) * 1e-4 / 1.5
ebr_rad_ch_m = math.hypot(0.04, 0.88) * 1e-4 / 1.5
R_exp_X = br_dalitz / br_rad_ch
eR_exp_up = R_exp_X * math.hypot(ebr_dalitz / br_dalitz, ebr_rad_ch_m / br_rad_ch)
eR_exp_dn = R_exp_X * math.hypot(ebr_dalitz / br_dalitz, ebr_rad_ch_p / br_rad_ch)

P_dal_2376_pt = 1.5 * br_dalitz / R_2376_pt * 1e4
eP_dal_2376_pt = 1.5 * ebr_dalitz / R_2376_pt * 1e4
P_dal_2359_175 = 1.5 * br_dalitz / R_2359_175 * 1e4
eP_dal_2359_175 = 1.5 * ebr_dalitz / R_2359_175 * 1e4
P_dal_2359_phi = 1.5 * br_dalitz / R_2359_phi * 1e4
eP_dal_2359_phi = 1.5 * ebr_dalitz / R_2359_phi * 1e4

print("\nEM Dalitz QED Kroll-Wada cross-check (arXiv:2112.14369):")
print(f"  Calibration: R(eta, pt)={R_eta_pt*1e2:.3f}e-2 [PDG 1.303(75)], R(eta', pt)={R_etap_pt*1e2:.3f}e-2 [PDG 1.248(37)], "
      f"R(X1835, Lam=1.75)={R_1835_175*1e2:.3f}e-2 [BESIII 1.19(17)]")
print(f"  X(2370): R_QED(2.3763, pt)={R_2376_pt*1e2:.4f}e-2, R_QED(2.359, pt/Jpsi/1.75/phi)="
      f"{R_2359_pt*1e2:.4f}/{R_2359_jpsi*1e2:.4f}/{R_2359_175*1e2:.4f}/{R_2359_phi*1e2:.4f} x 10^-2")
print(f"  Experimental ratio R_exp(X2370) = ({R_exp_X*1e2:.3f} +{eR_exp_up*1e2:.3f} -{eR_exp_dn*1e2:.3f}) x 10^-2")
print(f"  Implied P_pipietap: ({P_dal_2376_pt:.2f} +/- {eP_dal_2376_pt:.2f})e-4 [2.3763 pt], "
      f"({P_dal_2359_175:.2f} +/- {eP_dal_2359_175:.2f})e-4 [2.359 Lam=1.75], "
      f"({P_dal_2359_phi:.2f} +/- {eP_dal_2359_phi:.2f})e-4 [2.359 phi-VMD]")
assert abs(R_2359_pt - 0.008976) < 1e-5
assert abs(P_dal_2376_pt - 1.81) < 0.02

# ==============================================================================
# SECTION 2: UNMEASURED DECAY-MODE BUDGETS & ABSOLUTE BR(J/psi -> gamma X)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 2: UNMEASURED-MODE CLOSURE BUDGETS & PHASE-SPACE-ADJUSTED eta_c ANALOGY")
print("=" * 84)

# PDG 2024 eta_c(1S) exclusive 4-measured-3P fraction
br_ec_KKpi, e_ec_KKpi = 0.071, 0.004
br_ec_pipieta, e_ec_pipieta = 1.5 * 0.016, 1.5 * 0.004     # 2.4 +/- 0.6 %
br_ec_pipietap, e_ec_pipietap = 0.020, 0.004
br_ec_KKetap, e_ec_KKetap = 0.0173, 0.0035
f4_etac = br_ec_KKpi + br_ec_pipieta + br_ec_pipietap + br_ec_KKetap
ef4_etac = math.sqrt(e_ec_KKpi**2 + e_ec_pipieta**2 + e_ec_pipietap**2 + e_ec_KKetap**2)

r3_KKpi = phi_3body_gamma(M_X, M_K_ISO, M_K_ISO, M_PI_ISO) / phi_3body_gamma(M_ETAC_PDG, M_K_ISO, M_K_ISO, M_PI_ISO)
r3_pipieta = phi_3body_gamma(M_X, M_PI_ISO, M_PI_ISO, M_ETA_ISO) / phi_3body_gamma(M_ETAC_PDG, M_PI_ISO, M_PI_ISO, M_ETA_ISO)
r3_pipietap = phi_3body_gamma(M_X, M_PI_ISO, M_PI_ISO, M_ETAP_ISO) / phi_3body_gamma(M_ETAC_PDG, M_PI_ISO, M_PI_ISO, M_ETAP_ISO)
r3_KKetap = phi_3body_gamma(M_X, M_K_ISO, M_K_ISO, M_ETAP_ISO) / phi_3body_gamma(M_ETAC_PDG, M_K_ISO, M_K_ISO, M_ETAP_ISO)
r3_KKeta = phi_3body_gamma(M_X, M_K_ISO, M_K_ISO, M_ETA_ISO) / phi_3body_gamma(M_ETAC_PDG, M_K_ISO, M_K_ISO, M_ETA_ISO)

w_4ppp = (br_ec_KKpi * r3_KKpi + br_ec_pipieta * r3_pipieta + br_ec_pipietap * r3_pipietap + br_ec_KKetap * r3_KKetap) / f4_etac

r4_4pi = phi_4body_gamma_unnorm(M_X, [M_PI_ISO] * 4) / phi_4body_gamma_unnorm(M_ETAC_PDG, [M_PI_ISO] * 4)
r4_KK2pi = phi_4body_gamma_unnorm(M_X, [M_K_ISO, M_K_ISO, M_PI_ISO, M_PI_ISO]) / phi_4body_gamma_unnorm(M_ETAC_PDG, [M_K_ISO, M_K_ISO, M_PI_ISO, M_PI_ISO])
r2_rhorho = ((p_twobody(M_X, 0.775, 0.775)**3 / M_X**2) / (p_twobody(M_ETAC_PDG, 0.775, 0.775)**3 / M_ETAC_PDG**2))
r2_KstarKstar = ((p_twobody(M_X, 0.896, 0.896)**3 / M_X**2) / (p_twobody(M_ETAC_PDG, 0.896, 0.896)**3 / M_ETAC_PDG**2))
r2_phiphi = ((p_twobody(M_X, M_PHI, M_PHI)**3 / M_X**2) / (p_twobody(M_ETAC_PDG, M_PHI, M_PHI)**3 / M_ETAC_PDG**2))
r5_massless = (M_X / M_ETAC_PDG)**5
r6_massless = (M_X / M_ETAC_PDG)**7

print(f"PDG 2024 eta_c(1S) 4-channel 3P sum: f_4PPP(eta_c) = ({100*f4_etac:.2f} +/- {100*ef4_etac:.2f})%")
print(f"Phase-space ratios M_X(2.359)/M_etac(2.9841):")
print(f"  3-body: KKpi={r3_KKpi:.3f}, pipieta={r3_pipieta:.3f}, pipietap={r3_pipietap:.3f}, KKetap={r3_KKetap:.3f}, weighted={w_4ppp:.3f}")
print(f"  4-body: 4pi={r4_4pi:.3f}, KK2pi={r4_KK2pi:.3f} | 2-body P-wave VV: rhorho={r2_rhorho:.3f}, K*K*={r2_KstarKstar:.3f}, phiphi={r2_phiphi:.3f}")
print(f"  Higher-body massless ceilings: 5-body={r5_massless:.3f}, 6-body={r6_massless:.3f} | f2f2 & SigmaSigmabar = 0.000 (closed)")

br_naive_ec = (c4 * 1e-4) / f4_etac
print(f"\nConditional BR(J/psi -> gamma X(2370)) benchmarks:")
print(f"  (i)  3P-only saturation (f_4PPP=1.00):    >= {c4:.2f}e-4  (90% CL > {mc_summary['Sigma_4PPP_uncorr'][1]:.2f}e-4 uncorr / {mc_summary['Sigma_4PPP_corr'][1]:.2f}e-4 corr)")
print(f"  (ii) Naive unadjusted eta_c (f=13.23%):   {br_naive_ec*1e3:.2f} x 10^-3")
for r_oth in [0.15, 0.25, 0.35]:
    f4_adj = (f4_etac * w_4ppp) / (f4_etac * w_4ppp + (1.0 - f4_etac) * r_oth)
    br4 = (c4 * 1e-4) / f4_adj
    br3 = (c3 * 1e-4) / f4_adj
    print(f"  (iii) PS-adjusted eta_c (r_other={r_oth:.2f}): f_4PPP(X)={100*f4_adj:.1f}% -> BR(4PPP)={br4*1e3:.2f}e-3, BR(3PPP, drop KKpi)={br3*1e3:.2f}e-3")

# eLSM/effective-Lagrangian f_3P in [0.25, 0.70] with f_{4/7} ~ 0.99 (fractional det / hybrid)
for f3p_val in [0.70, 0.50, 0.35, 0.25]:
    br4 = (c4 * 1e-4) / (0.99 * f3p_val)
    br3 = (c3 * 1e-4) / (0.99 * f3p_val)
    print(f"  (iv) 7PPP+SP/VV closure (f_3P={f3p_val:.2f}):  BR(4PPP)={br4*1e3:.2f}e-3, BR(3PPP, drop KKpi)={br3*1e3:.2f}e-3")

# ==============================================================================
# SECTION 3: QUANTITATIVE INTERFERENCE AUDIT (PENG & LIU 2611.24372 & BESIII)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 3: PENG & LIU (2611.24372) RECONSTRUCTION & P-WAVE K*Kbar BARRIER TEST")
print("=" * 84)

RES_0MP = {
    "eta1295": (1.294, 0.055), "eta1475": (1.476, 0.096), "eta1760": (1.751, 0.240),
    "X1835": (1.844, 0.192), "X2100": (2.050, 0.250), "eta2225": (2.221, 0.185),
    "X2370": (2.377, 0.148), "X2500": (2.470, 0.230), "etac": (2.98409, 0.0300),
}
RES_1PP = {
    "f1_1285": (1.2818, 0.023), "f1_1420": (1.4277, 0.0554), "f1_1510": (1.518, 0.073),
    "f1_1970": (1.971, 0.240), "f1_2310": (2.310, 0.255),
}

# 3A. Table III: K_S K_S eta' (exact Eqs. 228-268, 508-513 of 2611.24372)
M_g3 = np.linspace(2.0 * M_KS + M_ETAP + 1e-4, M_JPSI - 1e-4, 600)
mkk_g3 = np.linspace(2.0 * M_KS + 1e-5, 1.1, 120)
m_f0, g1_f0 = 0.965, 0.165
g2_f0 = 4.21 * g1_f0

def rho_fl(mkk, m):
    arg = 1.0 - 4.0 * m**2 / mkk**2
    return np.where(arg >= 0.0, np.sqrt(np.maximum(0.0, arg)), 1j * np.sqrt(np.maximum(0.0, -arg)))

F_f0 = 1.0 / (m_f0**2 - mkk_g3**2 - 1j * (g1_f0 * rho_fl(mkk_g3, M_PICH) + g2_f0 * rho_fl(mkk_g3, M_KS)))
MM, MKK = np.meshgrid(M_g3, mkk_g3, indexing="ij")
mask3 = MKK <= np.minimum(1.1, MM - M_ETAP)
W3 = np.where(
    mask3,
    ((M_JPSI**2 - MM**2) / (2.0 * M_JPSI))
    * (np.sqrt(kallen(MKK**2, M_KS**2, M_KS**2)) / (2.0 * MKK))
    * (np.sqrt(kallen(MM**2, MKK**2, M_ETAP**2)) / (2.0 * MM)),
    0.0,
)
x3 = np.maximum(0.0, MM - 2.0 * M_KS - M_ETAP)
A_bkg3 = 248.21 * x3 * np.exp(-1.10 * x3)
tab3 = {
    "X1835": (86.78, 5.17), "X2100": (23.21, 0.05), "eta2225": (6.72, 0.82),
    "X2370": (14.18, 3.59), "X2500": (31.13, 1.74), "etac": (5.76, 5.72),
}
amps3 = {"BKG": A_bkg3}
A_tot3 = A_bkg3.astype(complex).copy()
for k, (b, ph) in tab3.items():
    m, g = RES_0MP[k]
    ak = F_f0[None, :] * b * np.exp(-1j * ph) / (MM**2 - m**2 + 1j * m * g)
    amps3[k] = ak
    A_tot3 += ak

I_tot3 = np.sum(W3 * np.abs(A_tot3)**2)
ff3 = {k: 100.0 * np.sum(W3 * np.abs(a)**2) / I_tot3 for k, a in amps3.items()}
incoh3 = sum(ff3.values())
r_X_ec_3 = ff3["X2370"] / ff3["etac"]
print("Table III (K_S K_S eta') reconstruction:")
print(f"  FFs: X1835={ff3['X1835']:.2f}%, X2500={ff3['X2500']:.2f}%, BKG={ff3['BKG']:.2f}%, "
      f"X2370={ff3['X2370']:.2f}%, X2100={ff3['X2100']:.2f}%, etac={ff3['etac']:.2f}%, eta2225={ff3['eta2225']:.2f}%")
print(f"  Incoherent sum = {incoh3:.2f}% (net interference = {100.0 - incoh3:+.2f}%), N(X2370)/N(etac) = {r_X_ec_3:.3f}")
assert abs(ff3["X2370"] - 15.62) < 0.1
assert abs(r_X_ec_3 - 5.371) < 0.02

# 3B. Table IV: pi0 pi0 eta (full) & K_S K_S pi0 (full) with exact Lorentz-invariant dPhi_4/dM
tab4_pipieta_0 = {"eta1295": (0.59, 0.00), "eta1475": (1.18, 0.00), "eta1760": (7.13, 4.87),
                  "X1835": (3.31, 2.19), "X2100": (2.78, 0.00), "eta2225": (1.59, 4.16),
                  "X2370": (1.41, 0.00), "X2500": (2.45, 6.28), "etac": (1.38, 0.31)}
tab4_pipieta_1 = {"f1_1285": (0.90, 1.13), "f1_1420": (1.46, 2.53), "f1_1510": (0.69, 5.30),
                  "f1_1970": (4.58, 1.64), "f1_2310": (4.01, 2.34)}
tab4_kkpi_0 = {"eta1295": (1.31, 5.73), "eta1475": (3.38, 0.58), "eta1760": (2.70, 4.98),
               "X1835": (2.14, 0.49), "X2100": (3.30, 1.99), "eta2225": (0.79, 1.12),
               "X2370": (2.34, 4.23), "X2500": (0.67, 4.29), "etac": (1.40, 0.46)}
tab4_kkpi_1 = {"f1_1285": (0.35, 1.84), "f1_1420": (2.53, 2.69), "f1_1510": (0.64, 3.69),
               "f1_1970": (2.68, 3.62), "f1_2310": (1.58, 5.74)}

Ms4 = np.linspace(1.15, 3.09, 1000)
pg4 = (M_JPSI**2 - Ms4**2) / (2.0 * M_JPSI)

print("\nTable IV reconstructions (exact Lorentz-invariant dPhi_4/dM ~ p_gamma * M^2 * phi_3body_gamma):")
pl_ratios = {}
for name, m1, m2, m3, g1, a1, p0, g2, a2, p1, br_ec_ch in [
    ("pi0 pi0 eta", M_PI0, M_PI0, M_ETA, -24.75, 1.52, tab4_pipieta_0, 47.96, 1.49, tab4_pipieta_1, 0.024),
    ("KS KS pi0",   M_KS,  M_KS,  M_PI0, -20.84, 1.55, tab4_kkpi_0,    28.43, 1.58, tab4_kkpi_1,    0.071),
]:
    ph3 = np.array([phi_3body_gamma(m, m1, m2, m3) * (m**2) for m in Ms4])
    w = pg4 * ph3
    x = np.maximum(0.0, Ms4 - (m1 + m2 + m3))
    A0 = g1 * x * np.exp(-a1 * x) + sum(
        b * np.exp(-1j * ph) / (Ms4**2 - RES_0MP[k][0]**2 + 1j * RES_0MP[k][0] * RES_0MP[k][1])
        for k, (b, ph) in p0.items()
    )
    A1 = g2 * x * np.exp(-a2 * x) + sum(
        b * np.exp(-1j * ph) / (Ms4**2 - RES_1PP[k][0]**2 + 1j * RES_1PP[k][0] * RES_1PP[k][1])
        for k, (b, ph) in p1.items()
    )
    tot = w * (np.abs(A0)**2 + np.abs(A1)**2)
    Itot = np.sum(tot)
    I0 = np.sum(w * np.abs(A0)**2)
    I1 = np.sum(w * np.abs(A1)**2)
    incoh = np.sum(w * (g1 * x * np.exp(-a1 * x))**2) + np.sum(w * (g2 * x * np.exp(-a2 * x))**2)
    res_I = {}
    for k, (b, _) in p0.items():
        Ik = np.sum(w * np.abs(b / (Ms4**2 - RES_0MP[k][0]**2 + 1j * RES_0MP[k][0] * RES_0MP[k][1]))**2)
        res_I[k] = Ik
        incoh += Ik
    for k, (b, _) in p1.items():
        incoh += np.sum(w * np.abs(b / (Ms4**2 - RES_1PP[k][0]**2 + 1j * RES_1PP[k][0] * RES_1PP[k][1]))**2)
    r_X_ec = res_I["X2370"] / res_I["etac"]
    P_ec_ref = 2.29e-2 * br_ec_ch * 1e4
    P_X_imp = r_X_ec * P_ec_ref
    pl_ratios[name] = (100.0 * I0 / Itot, 100.0 * I1 / Itot, 100.0 * incoh / Itot,
                       100.0 * res_I["X2370"] / Itot, 100.0 * res_I["etac"] / Itot, r_X_ec, P_X_imp)
    print(f"  {name:11s}: 0-+={100*I0/Itot:.2f}%, 1++={100*I1/Itot:.2f}%, incoh={100*incoh/Itot:.1f}%, "
          f"FF(X2370)={100*res_I['X2370']/Itot:.2f}%, FF(etac)={100*res_I['etac']/Itot:.2f}%, "
          f"N(X)/N(etac)={r_X_ec:.3f} -> P_imp={P_X_imp:.2f}e-4 (etac ref={P_ec_ref:.2f}e-4)")

assert pl_ratios["pi0 pi0 eta"][5] > 0.70
assert pl_ratios["KS KS pi0"][5] > 1.70

# 3C. Exact P-wave Blatt-Weisskopf barrier test of Peng & Liu's K*Kbar argument
def pwave_nw(M, m1, m2, R):
    p = p_twobody(M, m1, m2)
    return (p**3 / M**2) / (1.0 + (p * R)**2)

def pwave_fw(M, m_res, g_res, m_spec, R):
    m_min = M_KS + M_PI0 + 1e-4
    m_max = M - m_spec - 1e-4
    p0 = p_twobody(m_res, M_KS, M_PI0)

    def integrand(m):
        pd = p_twobody(m, M_KS, M_PI0)
        gm = g_res * (m_res / m) * (pd / p0)**3 * ((1.0 + (p0 * R)**2) / (1.0 + (pd * R)**2))
        spec = (1.0 / math.pi) * (m * gm) / ((m**2 - m_res**2)**2 + (m * gm)**2)
        return spec * pwave_nw(M, m, m_spec, R)

    val, _ = integrate.quad(integrand, m_min, m_max, epsabs=0.0, epsrel=1e-6, limit=200)
    return val

print("\nP-wave Blatt-Weisskopf kinematic ratio [Gamma_kin(X2370 -> K*Kbar)] / [Gamma_kin(eta* -> K*Kbar)]:")
for R in [0.0, 1.5, 3.0, 5.0]:
    r1405_nw = pwave_nw(M_X, M_KSTAR0, M_KS, R) / pwave_nw(1.4088, M_KSTAR0, M_KS, R)
    r1475_nw = pwave_nw(M_X, M_KSTAR0, M_KS, R) / pwave_nw(1.475, M_KSTAR0, M_KS, R)
    r1405_fw = pwave_fw(M_X, M_KSTAR0, GAM_KSTAR0, M_KS, R) / pwave_fw(1.4088, M_KSTAR0, GAM_KSTAR0, M_KS, R)
    r1475_fw = pwave_fw(M_X, M_KSTAR0, GAM_KSTAR0, M_KS, R) / pwave_fw(1.475, M_KSTAR0, GAM_KSTAR0, M_KS, R)
    print(f"  R={R:.1f} GeV^-1: NW X/1405={r1405_nw:6.1f}x, X/1475={r1475_nw:5.1f}x | "
          f"FW(K* width) X/1405={r1405_fw:5.1f}x, X/1475={r1475_fw:5.1f}x")
    assert r1405_fw > 9.0 and r1475_fw > 2.5

# Isospin factor check on BESIII 2607.20366 K*Kbar bound (< 2.7e-6 in KS KS pi0)
ul_kstar_kskspi0 = 2.7e-6
ul_kstar_neutral = 6.0 * ul_kstar_kskspi0   # K*0 K0b + c.c. (x3 K*0->K0pi0, x2 K0K0b->KSKS)
ul_kstar_total = 12.0 * ul_kstar_kskspi0    # All 4 charge modes K*Kbar + c.c. (x2 charged+neutral)
print(f"\nK*(892)Kbar isospin audit (from < 2.7e-6 in KS KS pi0):")
print(f"  Neutral K*0 K0b + c.c. (x6)  : < {ul_kstar_neutral:.2e} -> at BR=1e-3: BF < {100*ul_kstar_neutral/1e-3:.2f}% (Gamma < {GAM_X*1e3*ul_kstar_neutral/1e-3:.2f} MeV)")
print(f"  All charge K*Kbar + c.c. (x12): < {ul_kstar_total:.2e} -> at BR=1e-3: BF < {100*ul_kstar_total/1e-3:.2f}% (Gamma < {GAM_X*1e3*ul_kstar_total/1e-3:.2f} MeV)")

# ==============================================================================
# SECTION 4: 3P DECAY-PATTERN RESOLUTION & K Kbar eta ACCIDENTAL ZERO
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 4: 7-PPP DECAY TEMPLATES, kappa_KKpi SCAN & K Kbar eta ACCIDENTAL ZERO")
print("=" * 84)

PS_7 = {
    "KKpi":     phi_3body_gamma(M_X, M_K_ISO, M_K_ISO, M_PI_ISO),
    "pipieta":  phi_3body_gamma(M_X, M_PI_ISO, M_PI_ISO, M_ETA_ISO),
    "pipietap": phi_3body_gamma(M_X, M_PI_ISO, M_PI_ISO, M_ETAP_ISO),
    "KKeta":    phi_3body_gamma(M_X, M_K_ISO, M_K_ISO, M_ETA_ISO),
    "KKetap":   phi_3body_gamma(M_X, M_K_ISO, M_K_ISO, M_ETAP_ISO),
    "3eta":     phi_3body_gamma(M_X, M_ETA_ISO, M_ETA_ISO, M_ETA_ISO),
    "2etaetap": phi_3body_gamma(M_X, M_ETA_ISO, M_ETA_ISO, M_ETAP_ISO),
}

def build_A_giacosa(fields, phi_deg):
    pi0, pip, pim, Kp, Km, K0, K0b, eta, etap = fields
    c, s = math.cos(math.radians(phi_deg)), math.sin(math.radians(phi_deg))
    etaN = c * eta - s * etap
    etaS = s * eta + c * etap
    rt2 = math.sqrt(2.0)
    return np.array([
        [(etaN + pi0) / F_PI_G, rt2 * pip / F_PI_G, rt2 * Kp / F_PI_G],
        [rt2 * pim / F_PI_G, (etaN - pi0) / F_PI_G, rt2 * K0 / F_PI_G],
        [rt2 * Km / F_S_G, rt2 * K0b / F_S_G, rt2 * etaS / F_S_G],
    ], dtype=float)

def cubic_feynman_coeff(op_func, triplet, phi_deg):
    """Exact 3rd mixed derivative of homogeneous cubic operator."""
    i, j, k = triplet
    acc = 0.0
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            for s3 in (-1.0, 1.0):
                v = np.zeros(9)
                v[i] += s1
                v[j] += s2
                v[k] += s3
                acc += s1 * s2 * s3 * op_func(build_A_giacosa(v, phi_deg))
    return acc / 8.0

def op_frac(n):
    qn = 0.5 * (n / 3.0)**2
    return lambda A: np.trace(A @ A @ A) + qn * (np.trace(A)**3)

def op_frozen(n):
    a = n / 3.0
    return lambda A: np.trace(A @ A @ A) - 1.5 * a * np.trace(A @ A) * np.trace(A) + 0.5 * (a**2) * (np.trace(A)**3)

def ratios_7ppp(op_func, phi_deg):
    g_KKpi = sum(cubic_feynman_coeff(op_func, t, phi_deg)**2 for t in [(3, 4, 0), (5, 6, 0), (3, 6, 2), (4, 5, 1)]) * PS_7["KKpi"]
    g_pipieta = (cubic_feynman_coeff(op_func, (1, 2, 7), phi_deg)**2 + 0.5 * cubic_feynman_coeff(op_func, (0, 0, 7), phi_deg)**2) * PS_7["pipieta"]
    g_pipietap = (cubic_feynman_coeff(op_func, (1, 2, 8), phi_deg)**2 + 0.5 * cubic_feynman_coeff(op_func, (0, 0, 8), phi_deg)**2) * PS_7["pipietap"]
    c_KKeta_p = cubic_feynman_coeff(op_func, (3, 4, 7), phi_deg)
    g_KKeta = (c_KKeta_p**2 + cubic_feynman_coeff(op_func, (5, 6, 7), phi_deg)**2) * PS_7["KKeta"]
    g_KKetap = (cubic_feynman_coeff(op_func, (3, 4, 8), phi_deg)**2 + cubic_feynman_coeff(op_func, (5, 6, 8), phi_deg)**2) * PS_7["KKetap"]
    g_3eta = (cubic_feynman_coeff(op_func, (7, 7, 7), phi_deg)**2 / 6.0) * PS_7["3eta"]
    g_2etaetap = (cubic_feynman_coeff(op_func, (7, 7, 8), phi_deg)**2 / 2.0) * PS_7["2etaetap"]
    raw = np.array([g_KKpi, g_pipieta, g_pipietap, g_KKeta, g_KKetap, g_3eta, g_2etaetap])
    return raw / raw[0], c_KKeta_p

r_frac1, c_kketa_num = ratios_7ppp(op_frac(1), -44.6)
r_frac2, _ = ratios_7ppp(op_frac(2), -44.6)
r_frac3, _ = ratios_7ppp(op_frac(3), -44.6)
r_frac1_fks, _ = ratios_7ppp(op_frac(1), -39.3)
r_froz3, _ = ratios_7ppp(op_frozen(3), -44.6)

# Verify analytic C(K+K-eta) formula and exact zero angle
phi_zero = -math.degrees(math.atan(F_S_G / (math.sqrt(2.0) * F_PI_G)))
c_kketa_ana = 6.0 * (F_S_G * math.cos(math.radians(-44.6)) + math.sqrt(2.0) * F_PI_G * math.sin(math.radians(-44.6))) / (F_PI_G**2 * F_S_G**2)
assert abs(c_kketa_num - c_kketa_ana) < 1e-10
assert abs(r_frac1[1] - 1.34093) < 1e-4
assert abs(r_frac1[2] - 0.68587) < 1e-4
assert abs(r_frac1[4] - 0.09603) < 1e-4
assert abs(r_froz3[1] - 0.33935) < 1e-4
assert abs(r_froz3[2] - 0.18354) < 1e-4
assert abs(r_froz3[4] - 0.02320) < 1e-4

print(f"Exact K Kbar eta zero in Tr(A^3): phi_zero = -arctan(F/(sqrt(2)*f_pi)) = {phi_zero:.4f} deg")
print(f"  At Giacosa phi=-44.6 deg: r_KKeta = {r_frac1[3]:.3e} (vs ordinary det {r_froz3[3]:.5f}, ratio = {r_froz3[3]/r_frac1[3]:.0f}x!)")
print(f"  At FKS     phi=-39.3 deg: r_KKeta = {r_frac1_fks[3]:.5f}")

# 4-channel asymmetric chi^2 fitting (matching 2609.05908 & 2610.00484)
D4 = np.array([3.25, 3.20, 1.94, 0.39])
SP4 = np.array([math.hypot(0.25, 0.73), math.hypot(0.10, 0.90), math.hypot(0.04, 0.33), math.hypot(0.05, 0.10)])
SM4 = np.array([math.hypot(0.25, 0.75), math.hypot(0.10, 1.00), math.hypot(0.04, 0.88), math.hypot(0.05, 0.10)])

def fit_ppp(r7, kappa_kkpi=1.0, drop_kkpi=False, scale_err=True):
    idx7 = [1, 2, 4] if drop_kkpi else [0, 1, 2, 4]
    idx4 = [1, 2, 3] if drop_kkpi else [0, 1, 2, 3]
    d = D4.copy()
    sp = SP4.copy()
    sm = SM4.copy()
    d[0] *= kappa_kkpi
    if scale_err:
        sp[0] *= kappa_kkpi
        sm[0] *= kappa_kkpi
    r_sub = r7[idx7]
    d_sub, sp_sub, sm_sub = d[idx4], sp[idx4], sm[idx4]

    def chi2(N):
        pred = N * r_sub
        sig = np.where(pred > d_sub, sp_sub, sm_sub)
        return float(np.sum(((d_sub - pred) / sig)**2))

    res = optimize.minimize_scalar(chi2, bounds=(0.01, 60.0), method="bounded")
    return res.x, res.fun

TEMPLATES = {
    "Frac-det n=1 (-44.6)":   r_frac1,
    "Frac-det n=2 (-44.6)":   r_frac2,
    "Frac-det n=3 (-44.6)":   r_frac3,
    "Frac-det n=1 (-39.3)":   r_frac1_fks,
    "Ord-det (Giacosa frz)":  r_froz3,
    "Ord-det (2609 eLSM)":    np.array([1.0, 0.2886, 0.2266, 0.1072, 0.01887, 0.03167, 0.000352]),
    "Trigluon 3g (2609)":     np.array([1.0, 0.640623, 0.225725, 0.013476, 0.192841, 0.010238, 0.030330]),
    "Singlet hybrid (2609)":  np.array([1.0, 0.8192, 0.2883, 0.002670, 0.1423, 0.000505, 0.01810]),
    "Compact 4q (2609)":      np.array([1.0, 0.0704, 2.0162, 0.3415, 0.5371, 0.1374, 0.0258]),
}

print("\nModel comparison: full 4-ch vs drop-KKpi (3-ch) vs kappa_KKpi scan (fixed rel. err | fixed abs. err):")
print(f"{'Model':23s} | {'chi2/3 (p)':14s} | {'drop chi2/2 (p)':15s} | {'dChi2':6s} | {'k=0.35(r/a)':11s} | {'k=2.50(r/a)':11s} | {'f_4/7':6s} | {'P(KKeta)':9s} | {'P(2e e\')':8s}")
for name, r7 in TEMPLATES.items():
    N4, c4_v = fit_ppp(r7, 1.0, False)
    _, c3_v = fit_ppp(r7, 1.0, True)
    _, ck35r = fit_ppp(r7, 0.35, False, True)
    _, ck35a = fit_ppp(r7, 0.35, False, False)
    _, ck250r = fit_ppp(r7, 2.50, False, True)
    _, ck250a = fit_ppp(r7, 2.50, False, False)
    p4_v, p3_v = stats.chi2.sf(c4_v, 3), stats.chi2.sf(c3_v, 2)
    f47 = (r7[0] + r7[1] + r7[2] + r7[4]) / float(np.sum(r7))
    print(f"{name:23s} | {c4_v:5.2f}/3 ({p4_v:5.3f}) | {c3_v:5.2f}/2 ({p3_v:5.3f}) | {c4_v-c3_v:6.2f} | "
          f"{ck35r:5.2f}/{ck35a:5.2f} | {ck250r:5.2f}/{ck250a:5.2f} | {f47:.4f} | {N4*r7[3]:7.4f}e-4 | {N4*r7[6]*100:6.2f}e-6")

_, chi2_ord_4 = fit_ppp(r_froz3, 1.0, False)
_, chi2_ord_3 = fit_ppp(r_froz3, 1.0, True)
assert abs((chi2_ord_4 - chi2_ord_3) - 11.39) < 0.05
assert chi2_ord_3 < 2.0

print("\nGiacosa fractional-phase phi scan (n=1):")
for phi in [-46.0, -44.6, phi_zero, -43.0, -41.0, -39.3, -38.0]:
    r7, _ = ratios_7ppp(op_frac(1), phi)
    N4, c4_v = fit_ppp(r7, 1.0, False)
    print(f"  phi={phi:7.3f} deg: chi2/3={c4_v:5.2f} (p={stats.chi2.sf(c4_v,3):.3f}), "
          f"r_pipieta={r7[1]:.3f}, r_pipietap={r7[2]:.3f}, r_KKeta={r7[3]:.5f}, P(KKeta)={N4*r7[3]:.4f}e-4")

# ==============================================================================
# SECTION 5: YUN-HUA CHEN (2611.40963) OPERATOR AUDIT & M1 RADIATIVE BOUNDS
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 5: CHEN (2611.40963) OPERATOR & FLAVOR AUDIT + M1 RADIATIVE BOUNDS")
print("=" * 84)

h1_IV, eh1_IV = -32.69, 0.25
h8_IV, eh8_IV = 39.68, 0.14
ba_IV = h8_IV / h1_IV
eba_IV = abs(ba_IV) * math.hypot(eh8_IV / h8_IV, eh1_IV / h1_IV)
P1_IV = 1.0 / (1.0 + ba_IV**2)
P8_IV = ba_IV**2 / (1.0 + ba_IV**2)
cnn_IV = (math.sqrt(2.0 / 3.0) + math.sqrt(1.0 / 3.0) * ba_IV) / math.sqrt(1.0 + ba_IV**2)
css_IV = (math.sqrt(1.0 / 3.0) - math.sqrt(2.0 / 3.0) * ba_IV) / math.sqrt(1.0 + ba_IV**2)
Pnn_IV, Pss_IV = cnn_IV**2, css_IV**2
print(f"Chen Fit IV (2611.40963 Table II): h8/h1 = b/a = {ba_IV:.4f} +/- {eba_IV:.4f}")
print(f"  SU(3): P_1 = {100*P1_IV:.2f}%, P_8 = {100*P8_IV:.2f}%")
print(f"  Quark flavor: P(n nbar) = {100*Pnn_IV:.2f}%, P(s sbar) = {100*Pss_IV:.2f}%")
assert abs(Pnn_IV - 0.00541) < 1e-4
assert abs(Pss_IV - 0.99459) < 1e-4

# Verify Chen's pure-h1 O(m_q^2) spurion operator ratios from Appendix Eqs. (624), (660), (718)
F_c, FK_c = 0.0921, 0.113
print("\nChen pure-h1 chiral-breaking operator i*h1*V1*<chi_+><chi_-> ratios:")
for lbl, F8F, F0F, th8, th0 in [
    ("Chen:2014yta two-angle", 1.27, 1.14, -21.2, -6.9),
    ("FKS98 two-angle",        1.26, 1.17, -21.2, -9.2),
    ("One-angle (-15.4 deg)",  1.00, 1.00, -15.4, -15.4),
]:
    t8, t0 = math.radians(th8), math.radians(th0)
    den = math.cos(t0 - t8)
    a1 = (math.cos(t0) / (math.sqrt(6.0) * F8F) - math.sin(t8) / (math.sqrt(3.0) * F0F)) / den
    a2 = (math.sin(t0) / (math.sqrt(6.0) * F8F) + math.cos(t8) / (math.sqrt(3.0) * F0F)) / den
    a3 = (-2.0 * math.cos(t0) / (math.sqrt(6.0) * F8F) - math.sin(t8) / (math.sqrt(3.0) * F0F)) / den
    a4 = (-2.0 * math.sin(t0) / (math.sqrt(6.0) * F8F) + math.cos(t8) / (math.sqrt(3.0) * F0F)) / den
    mK2, mpi2 = M_K_ISO**2, M_PI_ISO**2
    M_etapKK = -(1.0 / (6.0 * math.sqrt(3.0) * F_c * FK_c**2)) * (
        6.0 * math.sqrt(2.0) * a4 * (24.0 * mK2**2 - 6.0 * mK2 * mpi2 - mpi2**2)
        + 6.0 * math.sqrt(2.0) * a2 * (4.0 * mK2**2 + 20.0 * mK2 * mpi2 + mpi2**2)
    )
    M_etappipi = -(1.0 / (3.0 * math.sqrt(3.0) * F_c**3)) * (
        36.0 * a2 * math.sqrt(2.0) * mK2 * mpi2 + 66.0 * a2 * math.sqrt(2.0) * mpi2**2
        - 24.0 * a4 * math.sqrt(2.0) * mpi2 * (-2.0 * mK2 + mpi2)
    )
    M_etapipi = -(1.0 / (3.0 * math.sqrt(3.0) * F_c**3)) * (
        36.0 * a1 * math.sqrt(2.0) * mK2 * mpi2 + 66.0 * a1 * math.sqrt(2.0) * mpi2**2
        - 24.0 * a3 * math.sqrt(2.0) * mpi2 * (-2.0 * mK2 + mpi2)
    )
    rM_KK = (M_etapKK / M_etappipi)**2
    rM_eta = (M_etapipi / M_etappipi)**2
    rG_KK = rM_KK * (2.0 / 1.5) * (PS_7["KKetap"] / PS_7["pipietap"])
    rG_eta = rM_eta * (PS_7["pipieta"] / PS_7["pipietap"])
    print(f"  {lbl:24s}: |M(etapKK)/M(etappipi)|^2={rM_KK:5.1f} (Gamma rat={rG_KK:5.2f} vs exp 0.20), "
          f"|M(etapipi)/M(etappipi)|^2={rM_eta:.4f} (Gamma rat={rG_eta:.4f} vs exp 1.65)")
    assert rM_KK > 80.0 and rM_eta < 0.02

# M1 radiative bounds (arXiv:2607.20366 Table II)
k_phi_X = k_photon(M_X, M_PHI)
k_phi_1835 = k_photon(1.844, M_PHI)
k_phi_1405 = k_photon(1.4088, M_PHI)
k_om_X = k_photon(M_X, M_OMEGA)
k_om_1405 = k_photon(1.4088, M_OMEGA)

sup_phi_1835 = (3.37 / 0.11) * (k_phi_X / k_phi_1835)**3
sup_phi_1405 = (3.57 / 0.11) * (k_phi_X / k_phi_1405)**3
sup_om_1405 = (3.54 / 0.04) * (k_om_X / k_om_1405)**3
print("\nM1 radiative decay suppression factors (product-BF ratio * k_V^3 scaling):")
print(f"  gamma phi vs X(1835)  : k^3 ratio={(k_phi_X/k_phi_1835)**3:.3f} -> > {sup_phi_1835:.1f}x suppression")
print(f"  gamma phi vs eta(1405): k^3 ratio={(k_phi_X/k_phi_1405)**3:.3f} -> > {sup_phi_1405:.1f}x suppression")
print(f"  gamma om  vs eta(1405): k^3 ratio={(k_om_X/k_om_1405)**3:.3f} -> > {sup_om_1405:.1f}x suppression")
assert sup_phi_1835 > 100.0 and sup_om_1405 > 880.0

q10_4u = mc_summary["Sigma_4PPP_uncorr"][1] * 1e-4
print("Model-independent partial-width upper limits (Gamma_X = 170 MeV):")
for lbl, br_p in [(f"90% CL Sigma_4PPP ({q10_4u*1e4:.2f}e-4)", q10_4u),
                  ("Central Sigma_4PPP (8.78e-4)", 8.78e-4),
                  ("Benchmark 2.0e-3", 2.0e-3),
                  ("Benchmark 3.5e-3", 3.5e-3)]:
    g_om = GAM_X * 1e6 * (0.04e-6 / br_p)
    g_phi = GAM_X * 1e6 * (0.11e-6 / br_p)
    print(f"  At {lbl:28s}: Gamma(gamma omega) < {g_om:5.1f} keV, Gamma(gamma phi) < {g_phi:5.1f} keV")

# ==============================================================================
# SECTION 6: COUPLED 5-OBSERVABLE G(0-+) - c cbar(0-) MIXING & RECOIL DAMPING
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 6: COUPLED G(0-+) - c cbar(0-) MIXING LIKELIHOOD & RECOIL/OFF-SHELL DAMPING")
print("=" * 84)

k_ec = k_photon(M_JPSI, M_ETAC_BES)
k_X = k_photon(M_JPSI, M_X)
k_G2395 = k_photon(M_JPSI, 2.395)
k_G2560 = k_photon(M_JPSI, 2.560)

def eta_HO_amp(k, beta):
    """Exact 1S-1S HO M1 amplitude overlap ratio exp(-(k^2 - k_ec^2)/(16 beta^2))."""
    return math.exp(-(k**2 - k_ec**2) / (16.0 * beta**2))

def eta_KEDR_amp(k):
    """Square root of KEDR empirical off-shell damping factor preferred 4.7sigma by BESIII 2510.15247."""
    return k_ec / math.sqrt(k_ec * k + (k - k_ec)**2)

def br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG=M_X, V_G=V_G_GUI, M_cc=M_CC_0, gj=GAM_JPSI):
    th = math.radians(th_deg)
    k = k_photon(M_JPSI, mG)
    M_G = 2.0 * V_G / (M_JPSI + mG)
    amp2 = abs(M_G * math.cos(th) - eta_d * M_cc * np.exp(1j * delta_rad) * math.sin(th))**2
    return (4.0 * ALPHA_C / 27.0) * (k**3) * amp2 / gj

def br_jpsi_X_err(th_deg, delta_rad, eta_d, mG=M_X):
    c = br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG)
    dV = (br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, V_G=V_G_GUI + 1e-6) - br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, V_G=V_G_GUI - 1e-6)) / 2e-6
    dM = (br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, M_cc=M_CC_0 + 1e-6) - br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, M_cc=M_CC_0 - 1e-6)) / 2e-6
    dG = (br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, gj=GAM_JPSI + 1e-9) - br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, gj=GAM_JPSI - 1e-9)) / 2e-9
    return c, math.sqrt((dV * EV_G_GUI)**2 + (dM * EM_CC_0)**2 + (dG * EGAM_JPSI)**2)

print(f"Kinematic leverage (k_G/k_ec)^3: 2.359 GeV = {(k_X/k_ec)**3:.1f}, 2.395 GeV = {(k_G2395/k_ec)**3:.1f}, 2.560 GeV = {(k_G2560/k_ec)**3:.1f}")
print(f"Amplitude damping at M_X=2.359 GeV: HO(0.50/0.54/0.65) = "
      f"{eta_HO_amp(k_X,0.50):.4f}/{eta_HO_amp(k_X,0.54):.4f}/{eta_HO_amp(k_X,0.65):.4f} | "
      f"KEDR = {eta_KEDR_amp(k_X):.4f} (rate x {eta_KEDR_amp(k_X)**2:.5f})")

x_nf1 = 49.0 / math.sqrt(2.0)      # 34.648 MeV (Zhang et al. 2107.12749 matched to N_f=1 charm)
ex_nf1 = 6.0 / math.sqrt(2.0)      # 4.243 MeV

print("\nMixing angle intervals [constructive, destructive] (deg) & N_f=1 lattice predictions across m_G:")
for mG in [2.359, 2.395, 2.560]:
    kG = k_photon(M_JPSI, mG)
    th_lat = math.degrees(math.asin(x_nf1 / (M_ETAC_BES * 1e3 - mG * 1e3)))
    eth_lat = math.degrees(ex_nf1 / (M_ETAC_BES * 1e3 - mG * 1e3))
    print(f"  m_G = {mG:.3f} GeV (N_f=1 lattice theta_lat = {th_lat:.2f} +/- {eth_lat:.2f} deg):")
    for rlbl, ed in [("const (eta=1.00)", 1.0),
                     ("HO b=0.54", eta_HO_amp(kG, 0.54)),
                     ("KEDR off-shell", eta_KEDR_amp(kG))]:
        M_G = 2.0 * V_G_GUI / (M_JPSI + mG)
        th_zero = math.degrees(math.atan(M_G / (ed * M_CC_0)))
        seg = []
        for br_t in [8.78e-4, 2.0e-3, 3.5e-3]:
            tc = optimize.brentq(lambda t: br_jpsi_X_mix(t, math.pi, ed, mG) - br_t, 0.0, 45.0)
            td = optimize.brentq(lambda t: br_jpsi_X_mix(t, 0.0, ed, mG) - br_t, th_zero, 45.0)
            seg.append(f"{br_t*1e3:.2f}e-3:[{tc:.2f},{td:.2f}]")
        b_c, e_c = br_jpsi_X_err(th_lat, math.pi, ed, mG)
        b_d, e_d = br_jpsi_X_err(th_lat, 0.0, ed, mG)
        print(f"    {rlbl:16s} (eta={ed:.4f}, zero={th_zero:.2f}d): " + ", ".join(seg)
              + f" | lat: ({b_c*1e3:.2f}+/-{e_c*1e3:.2f}) / ({b_d*1e3:.2f}+/-{e_d*1e3:.2f})e-3")

# Verify KEDR mass-invariance across [2.359, 2.560] GeV
br_kedr_2359 = br_jpsi_X_mix(math.degrees(math.asin(x_nf1 / (2984.55 - 2359.0))), math.pi, eta_KEDR_amp(k_X), 2.359)
br_kedr_2560 = br_jpsi_X_mix(math.degrees(math.asin(x_nf1 / (2984.55 - 2560.0))), math.pi, eta_KEDR_amp(k_G2560), 2.560)
assert abs(br_kedr_2560 / br_kedr_2359 - 1.0) < 0.06

# Correlation-free eta_c constraints on |theta|
# 1) Direct cos^4(theta) EM product test: [BR(J/psi->g etac)*BR(etac->gg)] * Gamma_etac
P_gg_bes, eP_gg_bes = 5.23e-6, 0.40e-6    # BESIII 2510.15247 (citing BESIII:2024rex)
O_exp = P_gg_bes * (GAM_ETAC_BES * 1e6)   # keV
eO_exp = O_exp * math.hypot(eP_gg_bes / P_gg_bes, EGAM_ETAC_BES / GAM_ETAC_BES)
O_lat_137 = 0.0240 * 6.788
eO_lat_137 = O_lat_137 * math.hypot(0.06 / 2.40, 0.061 / 6.788)
cos4_rat = O_exp / O_lat_137
ecos4_rat = cos4_rat * math.hypot(eO_exp / O_exp, eO_lat_137 / O_lat_137)
res_c4 = optimize.minimize_scalar(lambda s2: (((1.0 - s2)**2 - cos4_rat) / ecos4_rat)**2, bounds=(0.0, 0.5), method="bounded")
s2_c4_95 = optimize.brentq(lambda s2: (((1.0 - s2)**2 - cos4_rat) / ecos4_rat)**2 - res_c4.fun - 3.841459, res_c4.x, 0.99)
th_c4_95 = math.degrees(math.asin(math.sqrt(s2_c4_95)))

# 2) Hyperfine splitting bound: HPQCD conn+QED 120.3(1.1) MeV (2005.01845) vs BESIII 2026 112.35(77) MeV (2510.15247)
dM_ann = 120.3 - 112.35
edM_ann = math.hypot(1.1, 0.77)
dM_ecX = (M_ETAC_BES - M_X) * 1e3
th_hfs_cen = math.degrees(math.asin(math.sqrt(dM_ann / dM_ecX)))
th_hfs_95 = math.degrees(math.asin(math.sqrt((dM_ann + stats.norm.isf(0.05) * edM_ann) / dM_ecX)))
# Also if Zhang et al. non-resonant charm annihilation (+3.7 +/- 0.5 MeV) is separated:
dM_rem = dM_ann - 3.7
edM_rem = math.hypot(edM_ann, 0.5)
th_hfs_rem_95 = math.degrees(math.asin(math.sqrt((dM_rem + stats.norm.isf(0.05) * edM_rem) / dM_ecX)))

br_kedr_cap_c, ebr_kedr_cap_c = br_jpsi_X_err(th_hfs_95, math.pi, eta_KEDR_amp(k_X), M_X)
br_kedr_cap_d, ebr_kedr_cap_d = br_jpsi_X_err(th_hfs_95, 0.0, eta_KEDR_amp(k_X), M_X)

print("\nModel-independent & semi-model-independent upper bounds on |theta| from 2026 eta_c data:")
print(f"  Direct cos^4(theta) EM product: O_exp={O_exp:.4f}+/-{eO_exp:.4f} keV vs HPQCD {O_lat_137:.4f}+/-{eO_lat_137:.4f} keV "
      f"-> cos^4={cos4_rat:.4f}+/-{ecos4_rat:.4f} -> |theta| < {th_c4_95:.1f} deg (95% CL, P_cc < {100*s2_c4_95:.1f}%)")
print(f"  Delta_HFS shift (+{dM_ann:.2f}+/-{edM_ann:.2f} MeV): central={th_hfs_cen:.2f} deg, "
      f"95% CL |theta| < {th_hfs_95:.2f} deg (all ann >= 0) | < {th_hfs_rem_95:.2f} deg (after +3.7(5) MeV non-res)")
print(f"  Implied KEDR ceiling at |theta|={th_hfs_95:.2f} deg: BR(const) <= ({br_kedr_cap_c*1e3:.2f}+/-{ebr_kedr_cap_c*1e3:.2f})e-3, "
      f"BR(destr) <= ({br_kedr_cap_d*1e3:.2f}+/-{ebr_kedr_cap_d*1e3:.2f})e-3")

# 3) Testable predictions: Gamma(X -> gamma gamma) and BR(psi(2S) -> gamma X)
k_2s_ec = k_photon(M_PSI2S, M_ETAC_BES)
k_2s_X = k_photon(M_PSI2S, M_X)
br_2s_ec = 3.6e-3   # PDG 2024: (3.6 +/- 0.5) x 10^-3
ratio_12 = 7.94e-3 / 5.971e-2
br_2s_G_12 = bg_2359 * 1e-4 * ratio_12
br_2s_G_k3 = br_2s_G_12 * (k_2s_X / k_X)**3 * ((M_JPSI + M_X) / (M_PSI2S + M_X))**2

print(f"\nTestable predictions across mixing angles (psi(2S) kinematic leverage = {(k_2s_X/k_2s_ec)**3:.2f} vs 204.6 for J/psi):")
print(f"  Pure-G 12%-rule baseline: BR(psi(2S)->g G) ~ {br_2s_G_12:.2e} (direct) to {br_2s_G_k3:.2e} (with k^3 scaling)")
for th_t in [0.80, 1.50, 3.18, 5.00, 7.32]:
    s = math.sin(math.radians(th_t))
    c = math.cos(math.radians(th_t))
    g_gg_m3 = (s**2) * (M_X / M_ETAC_BES)**3 * 6.788e3     # eV
    g_gg_m1 = (s**2) * (M_X / M_ETAC_BES) * 6.788e3        # eV
    br_2s_cc = br_2s_ec * (k_2s_X / k_2s_ec)**3 * (s**2)
    t_G = s * math.sqrt((M_X / M_ETAC_BES) * 170.0)
    gcc_coh_p = ((math.sqrt(29.74) - t_G) / c)**2
    gcc_coh_m = ((math.sqrt(29.74) + t_G) / c)**2
    print(f"  theta={th_t:4.2f} deg (P_cc={100*s**2:.3f}%): Gamma(X->gg)={g_gg_m3:5.1f}/{g_gg_m1:5.1f} eV (M^3/M^1), "
          f"BR_cc(psi2S->g X)={br_2s_cc:.2e}, Gamma_cc(coh+/-)={gcc_coh_p:4.1f}/{gcc_coh_m:4.1f} MeV")

elapsed = time.perf_counter() - T0
print("\n" + "=" * 84)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 84)
