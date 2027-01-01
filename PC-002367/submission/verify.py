#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-002367 (revised submission):
Absolute radiative production rate of X(2370), interference & phase-space budgets,
and conditional glueball-charmonium mixing analysis.

Uses only Python standard library, numpy, and scipy; no network access.
Reproduces every quantitative number, uncertainty, bound, chi^2, fit fraction,
phase-space ratio, radial Schrodinger M1 recoil overlap, and conditional mixing
contour cited in SOLUTION.md and CHANGES.md, and asserts all key claims.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize, stats

T0 = time.perf_counter()
RNG = np.random.default_rng(20261231)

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
M_ETAC_BES = 2.98455             # GeV (BESIII PRL 136, 051901 (2026), arXiv:2510.15247)
GAM_ETAC_BES = 29.74e-3          # GeV (29.74 +/- 0.17 +/- 0.33 MeV)
EGAM_ETAC_BES = math.hypot(0.17, 0.33) * 1e-3
M_ETAC_PDG = 2.9841              # GeV (PDG 2024)

M_X = 2.359                      # GeV (BESIII combined, arXiv:2605.26495)
GAM_X = 0.170                    # GeV (170 +44 -29 MeV, arXiv:2605.26495)

# Hadron masses (GeV, PDG 2024)
M_PI0 = 0.1349768
M_PICH = 0.1395704
M_PI_ISO = 0.13804
M_KCH = 0.493677
M_KS = 0.497611
M_K_ISO = 0.49564
M_ETA = 0.547862
M_ETAP = 0.95778
M_RHO = 0.77526
M_OMEGA = 0.78266
M_PHI = 1.019461
M_KSTAR0 = 0.89555
GAM_KSTAR0 = 0.0473
M_F2 = 1.2754
M_F2P = 1.5173
M_P = 0.938272
M_LAM = 1.115683
M_SIG = 1.18937
M_XI = 1.32171
M_LAM1520 = 1.5195

# Isospin-averaged masses & decay constants matching Giacosa et al. (arXiv:2610.00484)
M_PI_G = 0.1380
M_K_G = 0.4956
M_ETA_G = 0.5479
M_ETAP_G = 0.9578
F_PI_G = 0.0922
F_K_G = 0.1100
F_S_G = 2.0 * F_K_G - F_PI_G     # 0.1278 GeV

# BESIII 2026 Table 1 (arXiv:2607.20366): 1D mass-fit product BFs (x 10^-4)
# tuple: (central, stat, syst_plus, syst_minus)
BESIII_3P = {
    "KKpi":     (3.25, 0.25, 0.73, 0.75),
    "pipieta":  (3.20, 0.10, 0.90, 1.00),
    "pipietap": (1.94, 0.04, 0.33, 0.88),
    "KKetap":   (0.39, 0.05, 0.10, 0.10),
}

# Lattice QCD transition form factors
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
    """Exact relativistic 3-body decay integral Gamma / |M|^2 (const |M|, S_f=1) [GeV^-1]."""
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
    """Exact nested-quadrature relativistic 4-body decay integral proportional to Phi_4(M)/(2M)."""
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


def phi_nbody_mc(M, masses, n_samples=250_000, seed=77):
    """
    Exact recursive relativistic n-body Lorentz-invariant phase space Phi_n(M)/(2M)
    via Raubold-Lynch ordered intermediate-mass importance sampling.
    Proportional to exact Gamma_n(const |M|^2) up to an n-dependent constant, so
    ratios Gamma_n(M_X)/Gamma_n(M_etac) are exact.
    """
    n = len(masses)
    if M <= sum(masses) + 1e-9:
        return 0.0, 0.0
    if n == 2:
        return p_twobody(M, masses[0], masses[1]) / (M**2), 0.0
    rng = np.random.default_rng(seed)
    T = M - sum(masses)
    u = np.sort(rng.random((n_samples, n - 2)), axis=1)
    Ms = np.empty((n_samples, n))
    Ms[:, 0] = masses[0]
    for k in range(1, n - 1):
        Ms[:, k] = sum(masses[:k + 1]) + u[:, k - 1] * T
    Ms[:, n - 1] = M
    w = np.ones(n_samples)
    for k in range(1, n):
        Mk = Ms[:, k]
        Mprev = Ms[:, k - 1]
        mk = masses[k]
        lam = np.maximum(0.0, (Mk**2 - (Mprev + mk)**2) * (Mk**2 - (Mprev - mk)**2))
        pk = np.sqrt(lam) / (2.0 * Mk)
        w *= (2.0 * pk) if k < n - 1 else (pk / M)
    vol = (T**(n - 2)) / math.factorial(n - 2)
    vals = w * vol / (2.0 * M)
    return float(vals.mean()), float(vals.std() / math.sqrt(n_samples))


# ==============================================================================
# SECTION 1: PROVENANCE AUDIT, PWA-ONLY FLATTE CLOSURE, INTERFERENCE CONTOUR
# ==============================================================================
print("=" * 88)
print("SECTION 1: PROVENANCE AUDIT, PWA-ONLY FLATTE CLOSURE & INTERFERENCE SENSITIVITY MAP")
print("=" * 88)

# 1A. Sole PWA-verified channel: BESIII 2312.05324 (PRL 132, 181901 (2024))
# P(J/psi -> g X(2370)) B(X -> f0(980) eta') B(f0 -> KS KS) = (1.31 +/- 0.22 +2.85 -0.84)e-5
P_pwa_KSKS = 1.31e-5
eP_pwa_KSKS_p = math.hypot(0.22e-5, 2.85e-5)
eP_pwa_KSKS_m = math.hypot(0.22e-5, 0.84e-5)
P_pwa_KK = 4.0 * P_pwa_KSKS
eP_pwa_KK_p = 4.0 * eP_pwa_KSKS_p
eP_pwa_KK_m = 4.0 * eP_pwa_KSKS_m

def rho_2body_c(s, m):
    arg = 1.0 - 4.0 * m**2 / s
    return math.sqrt(arg) if arg >= 0.0 else 1j * math.sqrt(-arg)

def flatte_pipi_to_KK_ratio(M_parent, m_f0=0.965, g1=0.165, r_g=4.21, m_kk_max=1.10):
    """Exact BESII Flatte Eq. (1) (hep-ex/0411001) integrated over X -> f0(980) eta' phase space."""
    g2 = r_g * g1

    def amp2(s):
        r_pi = (2.0 / 3.0) * rho_2body_c(s, M_PICH) + (1.0 / 3.0) * rho_2body_c(s, M_PI0)
        r_K = 0.5 * rho_2body_c(s, M_KCH) + 0.5 * rho_2body_c(s, M_KS)
        den = (m_f0**2 - s) - 1j * (g1 * r_pi + g2 * r_K)
        return 1.0 / (abs(den)**2)

    def int_pipi(s):
        q = p_twobody(M_parent, math.sqrt(s), M_ETAP)
        r_pi = (2.0 / 3.0) * math.sqrt(max(0.0, 1.0 - 4.0 * M_PICH**2 / s)) + (1.0 / 3.0) * math.sqrt(max(0.0, 1.0 - 4.0 * M_PI0**2 / s))
        return q * amp2(s) * g1 * r_pi

    def int_KK(s):
        q = p_twobody(M_parent, math.sqrt(s), M_ETAP)
        r_K = math.sqrt(max(0.0, 1.0 - 4.0 * M_KS**2 / s))
        return q * amp2(s) * g2 * r_K

    I_pi_full, _ = integrate.quad(int_pipi, (2.0 * M_PI0)**2, (M_parent - M_ETAP)**2, limit=200)
    I_pi_cut, _ = integrate.quad(int_pipi, (2.0 * M_PI0)**2, m_kk_max**2, limit=200)
    I_KK_cut, _ = integrate.quad(int_KK, (2.0 * M_KS)**2, m_kk_max**2, limit=200)
    I_KK_full, _ = integrate.quad(int_KK, (2.0 * M_KS)**2, (M_parent - M_ETAP)**2, limit=200)

    def int_Kch(s):
        q = p_twobody(M_parent, math.sqrt(s), M_ETAP)
        r_Kc = math.sqrt(max(0.0, 1.0 - 4.0 * M_KCH**2 / s))
        return q * amp2(s) * g2 * r_Kc

    I_Kch_cut, _ = integrate.quad(int_Kch, (2.0 * M_KCH)**2, m_kk_max**2, limit=200)
    I_Kch_full, _ = integrate.quad(int_Kch, (2.0 * M_KCH)**2, (M_parent - M_ETAP)**2, limit=200)
    iso_cut = 2.0 + 2.0 * (I_Kch_cut / I_KK_cut)
    iso_full = 2.0 + 2.0 * (I_Kch_full / I_KK_full)
    return I_pi_full / I_KK_cut, I_pi_full / I_KK_full, I_pi_cut / I_KK_cut, I_KK_cut / I_KK_full, iso_cut, iso_full

r_fl_fc, r_fl_ff, r_fl_cc, f_kk_cut, iso_kk_cut, iso_kk_full = flatte_pipi_to_KK_ratio(M_X)
# Propagate BESII Flatte parameter uncertainties: M=0.965(10), g1=0.165(18), g2/g1=4.21(33)
fl_draws = []
for _ in range(500):
    mf = RNG.normal(0.965, math.hypot(0.008, 0.006))
    g1v = max(0.05, RNG.normal(0.165, math.hypot(0.010, 0.015)))
    rgv = max(1.0, RNG.normal(4.21, math.hypot(0.25, 0.21)))
    rfc, rff, _, fkc, isoc, isof = flatte_pipi_to_KK_ratio(M_X, mf, g1v, rgv)
    fl_draws.append((rfc, rff, fkc, isoc, isof))
fl_draws = np.array(fl_draws)
er_fl_fc, er_fl_ff = float(fl_draws[:, 0].std()), float(fl_draws[:, 1].std())
r_tot_full_from_cut = (iso_kk_full / f_kk_cut + 4.0 * r_fl_fc) / 4.0
er_tot_full_from_cut = float(((fl_draws[:, 4] / fl_draws[:, 2] + 4.0 * fl_draws[:, 0]) / 4.0).std())

print("1A. Sole PWA-verified, interference-marginalized channel (BESIII 2312.05324):")
print(f"  PWA f0(980)eta' -> K Kbar eta' (x4 isospin) = ({P_pwa_KK*1e4:.3f} +{eP_pwa_KK_p*1e4:.3f} -{eP_pwa_KK_m*1e4:.3f}) x 10^-4 "
      f"[-1s edge: {(P_pwa_KK - eP_pwa_KK_m)*1e4:.3f}e-4]")
print(f"  K+K-/K0K0bar threshold-splitting factor: iso_full={iso_kk_full:.2f} (P_KK={P_pwa_KSKS*iso_kk_full*1e4:.3f}e-4), "
      f"iso_cut(<1.1)={iso_kk_cut:.2f} (P_KK={P_pwa_KSKS*iso_kk_cut*1e4:.3f}e-4)")
print(f"  BESII Flatte (hep-ex/0411001) at M_X=2.359 GeV: I(K0K0b,<1.1)/I(K0K0b,full) = {f_kk_cut:.3f}")
print(f"    R(pipi full / K0K0b full) = {r_fl_ff:.2f} +/- {er_fl_ff:.2f} (f_pipi = {r_fl_ff/(1+r_fl_ff):.3f})")
print(f"    R(pipi full / K0K0b <1.1) = {r_fl_fc:.2f} +/- {er_fl_fc:.2f}")
for lbl, r_pk, er_pk in [
    ("BESII Flatte (full/full)",         r_fl_ff, er_fl_ff),
    ("BESII Flatte (full/cut <1.1)",     r_fl_fc, er_fl_fc),
    ("PDG/BESII f_pipi=0.75 (R=3.00)",   3.00,    0.0),
    ("PDG/BaBar f_pipi=0.52 (R=1.08)",   0.52 / 0.48, 0.0),
]:
    P_pi = P_pwa_KK * r_pk
    P_tot = P_pwa_KK * (1.0 + r_pk)
    e_dn = math.hypot(eP_pwa_KK_m * (1.0 + r_pk), P_pwa_KK * er_pk)
    print(f"    {lbl:32s}: P(f0->pipi)={P_pi*1e4:.2f}e-4, P(f0 tot)={P_tot*1e4:.2f}e-4 (-1s edge: {(P_tot - e_dn)*1e4:.2f}e-4)")
P_tot_extrap = P_pwa_KK * r_tot_full_from_cut
e_dn_extrap = math.hypot(eP_pwa_KK_m * r_tot_full_from_cut, P_pwa_KK * er_tot_full_from_cut)
print(f"    {'BESII Flatte (full KK+pi +split)':32s}: P(f0 tot)={P_tot_extrap*1e4:.2f}e-4 (-1s edge: {(P_tot_extrap - e_dn_extrap)*1e4:.2f}e-4)")

assert (P_tot_extrap - e_dn_extrap) * 1e4 < 1.2  # even full-extrapolated -1s PWA edge strictly < 2.31e-4

# 1B. Four 1D-fit channels (BESIII 2607.20366 Table 1) & Gui et al. benchmark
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

assert abs(c4 - 8.78) < 1e-12
assert abs(c3 - 5.53) < 1e-12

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

print("\n1B. Four 1D-fit channels (BESIII 2607.20366 Table 1; NOT interference-free):")
print(f"  Sigma_4PPP (uncorr) = {c4:.2f} +{sp4_u:.2f} -{sm4_u:.2f} x 10^-4 | "
      f"MC 90% CL > {np.percentile(s4_u, 10):.2f}e-4, 95% CL > {np.percentile(s4_u, 5):.2f}e-4")
print(f"  Sigma_4PPP (corr)   = {c4:.2f} +{sp4_c:.2f} -{sm4_c:.2f} x 10^-4 | "
      f"MC 90% CL > {np.percentile(s4_c, 10):.2f}e-4, 95% CL > {np.percentile(s4_c, 5):.2f}e-4")
print(f"  Sigma_3PPP (uncorr) = {c3:.2f} +{sp3_u:.2f} -{sm3_u:.2f} x 10^-4 [dropping KKpi] | "
      f"MC 90% CL > {np.percentile(s3_u, 10):.2f}e-4")
print(f"  Sigma_3PPP (corr)   = {c3:.2f} +{sp3_c:.2f} -{sm3_c:.2f} x 10^-4 [dropping KKpi] | "
      f"MC 90% CL > {np.percentile(s3_c, 10):.2f}e-4")

r_kkpi_kketap = 3.25 / 0.39
er_kkpi_kketap = r_kkpi_kketap * math.hypot(math.hypot(0.25, 0.75) / 3.25, math.hypot(0.05, 0.10) / 0.39)
print(f"  1D product ratio P(KKpi)/P(KKetap) = {r_kkpi_kketap:.2f} +/- {er_kkpi_kketap:.2f}")
assert abs(r_kkpi_kketap - 8.33) < 0.02 and abs(er_kkpi_kketap - 3.13) < 0.05

# Pure quenched glueball rates from Gui et al. (1906.03666)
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
assert abs(bg_2395 - 2.31) < 0.02 and abs(bg_2560 - 1.07) < 0.02

print("\n1C. Interference-parameterized exclusion contour R = kappa / f_4PPP vs Gui et al.:")
print(f"  Gui pure G: 2.359 GeV -> ({bg_2359:.2f}+/-{ebg_2359:.2f})e-4 | 2.395 GeV -> ({bg_2395:.2f}+/-{ebg_2395:.2f})e-4 | "
      f"2.560 GeV -> ({bg_2560:.2f}+/-{ebg_2560:.2f})e-4")
for lbl, bg, sg in [
    ("2.359 GeV (rescaled)", bg_2359, ebg_2359),
    ("2.395 GeV (Gui 2019)", 2.31, 0.80),
    ("2.560 GeV (Gui 2019)", 1.07, 0.37),
]:
    R2u = optimize.brentq(lambda R: (R * c4 - bg) / math.hypot(R * sm4_u, sg) - 2.0, 0.01, 50.0)
    R3u = optimize.brentq(lambda R: (R * c4 - bg) / math.hypot(R * sm4_u, sg) - 3.0, 0.01, 50.0)
    R2c = optimize.brentq(lambda R: (R * c4 - bg) / math.hypot(R * sm4_c, sg) - 2.0, 0.01, 50.0)
    R3c = optimize.brentq(lambda R: (R * c4 - bg) / math.hypot(R * sm4_c, sg) - 3.0, 0.01, 50.0)
    print(f"  vs {lbl:20s}: 2s compat requires kappa/f_4PPP <= {R2u:.3f} (uncorr) / {R2c:.3f} (corr); "
          f"3s <= {R3u:.3f} / {R3c:.3f}")

print("\n  Concrete interference benchmarks for Sigma_4PPP(kappa) [x 10^-4] & tension vs Gui(2.359/2.395 GeV):")
for blbl, val, sm_u, sm_c in [
    ("BESIII 1D (kappa=1.00)",          c4,          sm4_u,        sm4_c),
    ("BESIII eta_c-cal (kappa=0.70)",   0.70 * c4,   0.70 * sm4_u, 0.70 * sm4_c),
    ("BESIII PWA-down (kappa=0.363)",   0.363 * c4,  0.363 * sm4_u, 0.363 * sm4_c),
    ("Dong+ (kappa_KKpi=0, oth=1.00)",  c3,          sm3_u,        sm3_c),
    ("Dong+ + PWA-down (oth=0.363)",    0.363 * c3,  0.363 * sm3_u, 0.363 * sm3_c),
]:
    z2359_u = (val - bg_2359) / math.hypot(sm_u, ebg_2359)
    z2359_c = (val - bg_2359) / math.hypot(sm_c, ebg_2359)
    z2395_u = (val - 2.31) / math.hypot(sm_u, 0.80)
    z2395_c = (val - 2.31) / math.hypot(sm_c, 0.80)
    print(f"    {blbl:33s}: Sigma={val:5.2f}e-4 | z(2.359)={z2359_u:+.2f}s (u) / {z2359_c:+.2f}s (c) | "
          f"z(2.395)={z2395_u:+.2f}s (u) / {z2395_c:+.2f}s (c)")

# 1D. Kinematics-stripped |M_P(0)| & EM Dalitz QED Kroll-Wada cross-check (2112.14369)
def eff_M0(br, mP):
    kP = k_photon(M_JPSI, mP)
    return math.sqrt(br * GAM_JPSI / ((4.0 * ALPHA_C / 27.0) * (kP**3)))

print("\n1D. Kinematics-stripped effective M1 coupling |M_P(0)| [GeV^-1]:")
for name, br_val, mP in [
    ("eta(548) [PDG]",               1.090e-3, 0.54786),
    ("eta'(958) [PDG]",              5.28e-3,  0.95778),
    ("eta(1405/1475) [PDG >4.8e-3]", 4.80e-3,  1.442),
    ("eta(2225) [PDG]",              3.14e-4,  2.221),
    ("Pure G_0-+ (2.359) [Gui]",     bg_2359 * 1e-4, 2.359),
    ("X(2370) at 8.78e-4 (1D sum)",  8.78e-4,  2.359),
    ("X(2370) at 2.57e-3 (PDG-A)",   2.57e-3,  2.359),
    ("X(2370) at 5.09e-3 (PDG-B)",   5.09e-3,  2.359),
    ("eta_c(1S) [HPQCD]",            2.441e-2, 2.9841),
]:
    Mval = eff_M0(br_val, mP)
    print(f"  {name:30s}: |M(0)| = {Mval:.5f} GeV^-1  ({Mval / MG_2359:6.2f}x M_G)")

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

print("\n1E. EM Dalitz QED Kroll-Wada cross-check (BESIII 2112.14369):")
print(f"  Calibration: R(eta,pt)={R_eta_pt*1e2:.3f}e-2, R(eta',pt)={R_etap_pt*1e2:.3f}e-2, R(X1835,1.75)={R_1835_175*1e2:.3f}e-2")
print(f"  X(2370): R_QED(2.3763,pt)={R_2376_pt*1e2:.4f}e-2 | R_QED(2.359, pt/Jpsi/1.75/phi)="
      f"{R_2359_pt*1e2:.4f}/{R_2359_jpsi*1e2:.4f}/{R_2359_175*1e2:.4f}/{R_2359_phi*1e2:.4f}e-2")
print(f"  R_exp = ({R_exp_X*1e2:.3f} +{eR_exp_up*1e2:.3f} -{eR_exp_dn*1e2:.3f})e-2 -> "
      f"P_pipietap = ({P_dal_2376_pt:.2f}+/-{eP_dal_2376_pt:.2f})e-4 [2.3763 pt], "
      f"({P_dal_2359_175:.2f}+/-{eP_dal_2359_175:.2f})e-4 [1.75], ({P_dal_2359_phi:.2f}+/-{eP_dal_2359_phi:.2f})e-4 [phi]")
assert abs(R_2359_pt - 0.008976) < 1e-5 and abs(P_dal_2376_pt - 1.81) < 0.02

# ==============================================================================
# SECTION 2: DERIVED PDG 2024 eta_c(1S) BUDGET & CONDITIONAL SCENARIO MATRIX
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 2: DERIVED 25-CHANNEL PDG 2024 eta_c(1S) BUDGET & CONDITIONAL SCENARIO MATRIX")
print("=" * 88)

# Cross-check Raubold-Lynch MC against exact 3-body and 4-body quadrature
r3_quad = phi_3body_gamma(M_X, M_K_ISO, M_K_ISO, M_PI_ISO) / phi_3body_gamma(M_ETAC_PDG, M_K_ISO, M_K_ISO, M_PI_ISO)
v3x, e3x = phi_nbody_mc(M_X, [M_K_ISO, M_K_ISO, M_PI_ISO], 250_000, 101)
v3c, e3c = phi_nbody_mc(M_ETAC_PDG, [M_K_ISO, M_K_ISO, M_PI_ISO], 250_000, 102)
r4_quad = phi_4body_gamma_unnorm(M_X, [M_PI_ISO] * 4) / phi_4body_gamma_unnorm(M_ETAC_PDG, [M_PI_ISO] * 4)
v4x, e4x = phi_nbody_mc(M_X, [M_PI_ISO] * 4, 250_000, 103)
v4c, e4c = phi_nbody_mc(M_ETAC_PDG, [M_PI_ISO] * 4, 250_000, 104)
print(f"Phase-space integrator cross-checks:")
print(f"  3-body KKpi: exact quad={r3_quad:.5f}, Raubold-Lynch MC={v3x/v3c:.5f} +/- {(v3x/v3c)*math.hypot(e3x/v3x, e3c/v3c):.5f}")
print(f"  4-body 4pi : exact quad={r4_quad:.5f}, Raubold-Lynch MC={v4x/v4c:.5f} +/- {(v4x/v4c)*math.hypot(e4x/v4x, e4c/v4c):.5f}")
assert abs(v3x / v3c - r3_quad) < 0.002
assert abs(v4x / v4c - r4_quad) < 0.002

# 25 strictly disjoint PDG 2024 eta_c(1S) exclusive channels (no resonant double counting)
PDG_4PPP = [
    ("K Kbar pi",        7.10, 0.40, [M_K_ISO, M_K_ISO, M_PI_ISO]),
    ("eta pi pi (x1.5)", 2.40, 0.60, [M_ETA, M_PI_ISO, M_PI_ISO]),
    ("eta' pi pi",       2.00, 0.40, [M_ETAP, M_PI_ISO, M_PI_ISO]),
    ("eta' K Kbar",      1.73, 0.35, [M_ETAP, M_K_ISO, M_K_ISO]),
]

PDG_OTHER = [
    ("K Kbar eta",           1.32,  0.15,  [M_K_ISO, M_K_ISO, M_ETA],                "nbody"),
    ("eta' eta eta",         0.34,  0.06,  [M_ETAP, M_ETA, M_ETA],                   "nbody"),
    ("pi+ pi- pi0 pi0",      4.60,  1.00,  [M_PICH, M_PICH, M_PI0, M_PI0],           "nbody"),
    ("2(pi+ pi-)",           0.96,  0.15,  [M_PICH] * 4,                             "nbody"),
    ("K+ K- pi+ pi-",        0.83,  0.18,  [M_KCH, M_KCH, M_PICH, M_PICH],           "nbody"),
    ("2(K+ K-)",             0.14,  0.04,  [M_KCH] * 4,                              "nbody"),
    ("eta 2(pi+ pi-)",       4.30,  1.30,  [M_ETA, M_PICH, M_PICH, M_PICH, M_PICH],  "nbody"),
    ("K+ K- pi+ pi- pi0",    3.40,  0.60,  [M_KCH, M_KCH, M_PICH, M_PICH, M_PI0],    "nbody"),
    ("K0 K- 3pi + c.c.",     5.40,  1.50,  [M_KS, M_KCH, M_PICH, M_PICH, M_PICH],    "nbody"),
    ("2(pi+ pi- pi0)",      15.90,  2.00,  [M_PICH, M_PICH, M_PI0] * 2,              "nbody"),
    ("3(pi+ pi-)",           1.89,  0.34,  [M_PICH] * 6,                             "nbody"),
    ("K+ K- 2(pi+ pi-)",     0.84,  0.24,  [M_KCH, M_KCH] + [M_PICH] * 4,            "nbody"),
    ("p pbar",               0.133, 0.011, [M_P, M_P],                               "baryon2"),
    ("p pbar pi0",           0.34,  0.13,  [M_P, M_P, M_PI0],                        "nbody"),
    ("p pbar pi+ pi-",       0.37,  0.05,  [M_P, M_P, M_PICH, M_PICH],               "nbody"),
    ("Lambda Lambdabar",     0.110, 0.028, [M_LAM, M_LAM],                           "baryon2"),
    ("K+ pbar Lambda + cc",  0.25,  0.04,  [M_KCH, M_P, M_LAM],                      "nbody"),
    ("Lam(1520) Lambar +cc", 0.30,  0.13,  [M_LAM1520, M_LAM],                       "baryon2"),
    ("Sigma+ Sigmabar-",     0.26,  0.05,  [M_SIG, M_SIG],                           "baryon2"),
    ("Xi- Xibar+",           0.107, 0.024, [M_XI, M_XI],                             "baryon2"),
    ("gamma gamma",          0.0166,0.0013,[0.0, 0.0],                               "gg"),
]

def r_mode_A_B(masses, kind):
    n = len(masses)
    if kind == "gg":
        return (M_X / M_ETAC_PDG)**3, M_X / M_ETAC_PDG
    if kind == "baryon2":
        # 0-+ -> B Bbar (g bar{u} gamma_5 v): |M|^2 = 2 g^2 M^2 -> Gamma ~ p_cm
        px = p_twobody(M_X, masses[0], masses[1])
        pc = p_twobody(M_ETAC_PDG, masses[0], masses[1])
        r = px / pc if pc > 0.0 else 0.0
        return r, r
    if n == 3:
        rA = phi_3body_gamma(M_X, *masses) / phi_3body_gamma(M_ETAC_PDG, *masses)
        return rA, rA
    vx, _ = phi_nbody_mc(M_X, masses, 250_000, 77)
    vc, _ = phi_nbody_mc(M_ETAC_PDG, masses, 250_000, 78)
    rA = vx / vc if vc > 0.0 else 0.0
    rB = rA * (M_ETAC_PDG / M_X)**(2 * n - 6)
    return rA, rB

r4_list = [(name, bf, err, r_mode_A_B(ms, "nbody")[0]) for name, bf, err, ms in PDG_4PPP]
ro_list = [(name, bf, err, *r_mode_A_B(ms, kind), len(ms)) for name, bf, err, ms, kind in PDG_OTHER]

bf4 = sum(x[1] for x in r4_list)
ebf4 = math.sqrt(sum(x[2]**2 for x in r4_list))
w4 = sum(x[1] * x[3] for x in r4_list) / bf4
bfo = sum(x[1] for x in ro_list)
rA_meas = sum(x[1] * x[3] for x in ro_list) / bfo
rB_meas = sum(x[1] * x[4] for x in ro_list) / bfo
bf_unmeas = 100.0 - bf4 - bfo

# Exact P-wave VV ratios: gauge-invariant G F F~ gives Gamma(0- -> VV) ~ p_cm^3 (M^2 cancels!)
r_vv_rho = (p_twobody(M_X, M_RHO, M_RHO)**3) / (p_twobody(M_ETAC_PDG, M_RHO, M_RHO)**3)
r_vv_rho_m2 = r_vv_rho * (M_ETAC_PDG / M_X)**2
r_vv_om = (p_twobody(M_X, M_OMEGA, M_OMEGA)**3) / (p_twobody(M_ETAC_PDG, M_OMEGA, M_OMEGA)**3)
r_vv_ks = (p_twobody(M_X, M_KSTAR0, M_KSTAR0)**3) / (p_twobody(M_ETAC_PDG, M_KSTAR0, M_KSTAR0)**3)
r_vv_phi = (p_twobody(M_X, M_PHI, M_PHI)**3) / (p_twobody(M_ETAC_PDG, M_PHI, M_PHI)**3)

# Resonant submode substitution inside Case A (rho rho 1.80%, f2f2->4pi 0.68%, K*K*->KKpipi 0.156%,
# f2f2'->KKpipi 0.24%, phi phi->4K 0.043%, omega omega->6pi 0.215%)
r4_4pi_ch = [x[3] for x in ro_list if x[0] == "pi+ pi- pi0 pi0"][0]
r4_KK2pi_ch = [x[3] for x in ro_list if x[0] == "K+ K- pi+ pi-"][0]
r4_4K_ch = [x[3] for x in ro_list if x[0] == "2(K+ K-)"][0]
r6_6pi_ch = [x[3] for x in ro_list if x[0] == "2(pi+ pi- pi0)"][0]
d_num_p3 = (1.80 * (r_vv_rho - r4_4pi_ch) + 0.68 * (0.0 - r4_4pi_ch)
            + 0.156 * (r_vv_ks - r4_KK2pi_ch) + 0.24 * (0.0 - r4_KK2pi_ch)
            + 0.043 * (r_vv_phi - r4_4K_ch) + 0.215 * (r_vv_om - r6_6pi_ch))
d_num_p3m2 = (1.80 * (r_vv_rho_m2 - r4_4pi_ch) + 0.68 * (0.0 - r4_4pi_ch)
              + 0.156 * (r_vv_ks * (M_ETAC_PDG / M_X)**2 - r4_KK2pi_ch) + 0.24 * (0.0 - r4_KK2pi_ch)
              + 0.043 * (r_vv_phi * (M_ETAC_PDG / M_X)**2 - r4_4K_ch) + 0.215 * (r_vv_om * (M_ETAC_PDG / M_X)**2 - r6_6pi_ch))
rA_res_p3 = (bfo * rA_meas + d_num_p3) / bfo
rA_res_p3m2 = (bfo * rA_meas + d_num_p3m2) / bfo

# Resonant submode substitution inside Case B (VV scales as p^3/M^2, closed TT = 0)
sq_m = (M_ETAC_PDG / M_X)**2
r4_4pi_B = [x[4] for x in ro_list if x[0] == "pi+ pi- pi0 pi0"][0]
r4_KK2pi_B = [x[4] for x in ro_list if x[0] == "K+ K- pi+ pi-"][0]
r4_4K_B = [x[4] for x in ro_list if x[0] == "2(K+ K-)"][0]
r6_6pi_B = [x[4] for x in ro_list if x[0] == "2(pi+ pi- pi0)"][0]
d_num_B = (1.80 * (r_vv_rho_m2 - r4_4pi_B) + 0.68 * (0.0 - r4_4pi_B)
           + 0.156 * (r_vv_ks * sq_m - r4_KK2pi_B) + 0.24 * (0.0 - r4_KK2pi_B)
           + 0.043 * (r_vv_phi * sq_m - r4_4K_B) + 0.215 * (r_vv_om * sq_m - r6_6pi_B))
rB_res = (bfo * rB_meas + d_num_B) / bfo

# Sensitivity to <=1.00% potential unvetoed cascade feed-through:
# eta' pi+pi- -> eta 2(pi+pi-) (0.567%), eta pi+pi- -> 2(pi+pi-pi0) (0.368%), Lam(1520)Lam -> K+pbarLam (0.0675%)
r_eta4pi_A, r_eta4pi_B = [(x[3], x[4]) for x in ro_list if x[0] == "eta 2(pi+ pi-)"][0]
r_6pi_A, r_6pi_B = [(x[3], x[4]) for x in ro_list if x[0] == "2(pi+ pi- pi0)"][0]
casc_ov = [(0.567, r_eta4pi_A, r_eta4pi_B), (0.368, r_6pi_A, r_6pi_B), (0.0675, 0.0, 0.0)]
tot_casc_ov = sum(x[0] for x in casc_ov)
rA_dedup = (bfo * rA_meas - sum(x[0] * x[1] for x in casc_ov)) / (bfo - tot_casc_ov)
rB_dedup = (bfo * rB_meas - sum(x[0] * x[2] for x in casc_ov)) / (bfo - tot_casc_ov)
assert abs(rA_dedup - rA_meas) < 0.002 and abs(rB_dedup - rB_meas) < 0.002

print("\nPDG 2024 eta_c(1S) 4PPP channels:")
for name, bf, err, rA in r4_list:
    print(f"  {name:22s}: BF={bf:5.2f} +/- {err:4.2f}%, r_i={rA:.4f}")
print(f"  --> f_4PPP(eta_c) = {bf4:.2f} +/- {ebf4:.2f}%, weighted r_4PPP = {w4:.4f}")

print("\nPDG 2024 eta_c(1S) 21 top-level non-4PPP channels (Case A fixed-Lambda vs Case B threshold-only):")
for name, bf, err, rA, rB, n in ro_list:
    print(f"  {name:22s} (n={n}): BF={bf:6.3f} +/- {err:5.3f}%, rA={rA:.4f}, rB={rB:.4f}")
print(f"  --> Top-level measured non-4PPP = {bfo:.2f}% (unmeasured remainder = {bf_unmeas:.2f}%; max unvetoed cascade overlap ~{tot_casc_ov:.2f}%)")
print(f"  --> Derived branching-weighted r_other^meas: Case A = {rA_meas:.4f} "
      f"(+resonant VV[p^3]/TT: {rA_res_p3:.4f}; +VV[p^3/M^2]/TT: {rA_res_p3m2:.4f}; dedup: {rA_dedup:.4f}) | "
      f"Case B = {rB_meas:.4f} (+res: {rB_res:.4f}; dedup: {rB_dedup:.4f})")
print(f"  --> Gauge-invariant P-wave VV ratios (Gamma~p^3): rhorho={r_vv_rho:.4f} [p^3/M^2={r_vv_rho_m2:.4f}], "
      f"omom={r_vv_om:.4f}, K*K*={r_vv_ks:.4f}, phiphi={r_vv_phi:.4f}; f2f2 & f2f2' = 0.000")

# Propagate PDG BF uncertainties alongside BESIII uncertainties in MC
bf4_mc = np.zeros(N_MC)
w4_num_mc = np.zeros(N_MC)
for _, bf, err, rA in r4_list:
    d = np.maximum(0.01, RNG.normal(bf, err, N_MC))
    bf4_mc += d
    w4_num_mc += d * rA
w4_mc = w4_num_mc / bf4_mc

bfo_mc = np.zeros(N_MC)
woA_num_mc = np.zeros(N_MC)
woB_num_mc = np.zeros(N_MC)
for _, bf, err, rA, rB, _ in ro_list:
    d = np.maximum(0.001, RNG.normal(bf, err, N_MC))
    bfo_mc += d
    woA_num_mc += d * rA
    woB_num_mc += d * rB
rA_meas_mc = woA_num_mc / bfo_mc
rB_meas_mc = woB_num_mc / bfo_mc
print(f"  --> MC PDG error propagation: w_4PPP = {w4_mc.mean():.4f} +/- {w4_mc.std():.4f}, "
      f"rA_meas = {rA_meas_mc.mean():.4f} +/- {rA_meas_mc.std():.4f}, rB_meas = {rB_meas_mc.mean():.4f} +/- {rB_meas_mc.std():.4f}")

assert abs(rA_meas - 0.1681) < 0.002
assert abs(rB_meas - 0.4153) < 0.003

def summarize_mc(arr_1e4):
    a = arr_1e4 * 0.1  # convert 10^-4 to 10^-3
    q05, q16, q50, q84, q95 = np.percentile(a, [5.0, 15.8655, 50.0, 84.1345, 95.0])
    return q50, q84 - q50, q50 - q16, q05, q95

print("\nConditional scenario matrix for BR(J/psi -> gamma X(2370)) [x 10^-3] (full BESIII + PDG MC errors):")
print(f"{'Scenario':48s} | {'f_4PPP(X)':9s} | {'uncorr: med (+1s -1s) [90% CI]':32s} | {'corr: med (+1s -1s) [90% CI]':32s}")

scen_medians = {}
def run_etac_scenario(key, label, su, sc, r_meas_arr, r_unmeas_val):
    bf_un = np.maximum(0.0, 100.0 - bf4_mc - bfo_mc)
    r_tot = (bfo_mc * r_meas_arr + bf_un * r_unmeas_val) / (100.0 - bf4_mc)
    f4_X = (bf4_mc * w4_mc) / (bf4_mc * w4_mc + (100.0 - bf4_mc) * r_tot)
    m1, p1, n1, l1, h1 = summarize_mc(su / f4_X)
    m2, p2, n2, l2, h2 = summarize_mc(sc / f4_X)
    scen_medians[key] = (float(np.median(f4_X)), m1, p1, n1, l1, h1, m2, p2, n2, l2, h2)
    print(f"{label:48s} | {100*np.median(f4_X):7.1f}%  | {m1:5.2f} (+{p1:4.2f} -{n1:4.2f}) [{l1:4.2f}, {h1:4.2f}] | "
          f"{m2:5.2f} (+{p2:4.2f} -{n2:4.2f}) [{l2:4.2f}, {h2:4.2f}]")

run_etac_scenario("pdgA_0",    "1D BESIII + PDG Case A (r_unmeas=0)",             s4_u, s4_c, rA_meas_mc, 0.0)
run_etac_scenario("pdgA_meas", "1D BESIII + PDG Case A (r_unmeas=rA=.168)",       s4_u, s4_c, rA_meas_mc, rA_meas_mc)
run_etac_scenario("pdgA_435",  "1D BESIII + PDG Case A (r_unmeas=0.435)",         s4_u, s4_c, rA_meas_mc, 0.435)
run_etac_scenario("pdgB_meas", "1D BESIII + PDG Case B (r_unmeas=rB=.415)",       s4_u, s4_c, rB_meas_mc, rB_meas_mc)

f4_unif435 = (bf4_mc * w4_mc) / (bf4_mc * w4_mc + (100.0 - bf4_mc) * 0.435)
m1, p1, n1, l1, h1 = summarize_mc(s4_u / f4_unif435)
m2, p2, n2, l2, h2 = summarize_mc(s4_c / f4_unif435)
print(f"{'1D BESIII + uniform r_other=0.435 (4pi check)':48s} | {100*np.median(f4_unif435):7.1f}%  | "
      f"{m1:5.2f} (+{p1:4.2f} -{n1:4.2f}) [{l1:4.2f}, {h1:4.2f}] | {m2:5.2f} (+{p2:4.2f} -{n2:4.2f}) [{l2:4.2f}, {h2:4.2f}]")

m1, p1, n1, l1, h1 = summarize_mc(s4_u / (bf4_mc / 100.0))
m2, p2, n2, l2, h2 = summarize_mc(s4_c / (bf4_mc / 100.0))
print(f"{'1D BESIII + unadjusted eta_c (f4=13.23%)':48s} | {100*np.median(bf4_mc/100.0):7.1f}%  | "
      f"{m1:5.2f} (+{p1:4.2f} -{n1:4.2f}) [{l1:4.2f}, {h1:4.2f}] | {m2:5.2f} (+{p2:4.2f} -{n2:4.2f}) [{l2:4.2f}, {h2:4.2f}]")

for f3p in [0.70, 0.50, 0.25]:
    f4_p = 0.99 * f3p
    m1, p1, n1, l1, h1 = summarize_mc(s4_u / f4_p)
    m2, p2, n2, l2, h2 = summarize_mc(s4_c / f4_p)
    print(f"{f'1D BESIII + illustrative f_3P={f3p:.2f} (f4/7=.99)':48s} | {100*f4_p:7.1f}%  | "
          f"{m1:5.2f} (+{p1:4.2f} -{n1:4.2f}) [{l1:4.2f}, {h1:4.2f}] | {m2:5.2f} (+{p2:4.2f} -{n2:4.2f}) [{l2:4.2f}, {h2:4.2f}]")

run_etac_scenario("dong_A",   "Dong+ (kappa_KKpi=0) + PDG Case A (r_un=.168)",    s3_u, s3_c, rA_meas_mc, rA_meas_mc)
run_etac_scenario("pwa_A",    "PWA-down (kappa=0.363) + PDG Case A (r_un=.168)",  0.363 * s4_u, 0.363 * s4_c, rA_meas_mc, rA_meas_mc)

# ==============================================================================
# SECTION 3: PENG & LIU (2611.24372 v5, TABLES 4-5) & P-WAVE K*Kbar AUDIT
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 3: PENG & LIU (2611.24372 v5, TABLES 4-5) RECONSTRUCTION & K*Kbar BARRIER AUDIT")
print("=" * 88)

RES_0MP = {
    "eta1295": (1.294, 0.055), "eta1475": (1.476, 0.096), "eta1760": (1.751, 0.240),
    "X1835": (1.844, 0.192), "X2100": (2.050, 0.250), "eta2225": (2.221, 0.185),
    "X2370": (2.377, 0.148), "X2500": (2.470, 0.230), "etac": (2.98409, 0.0300),
}
RES_1PP = {
    "f1_1285": (1.2818, 0.023), "f1_1420": (1.4277, 0.0554), "f1_1510": (1.518, 0.073),
    "f1_1970": (1.971, 0.240), "f1_2310": (2.310, 0.255),
}

# 3A. Table 4 of v5 (K_S K_S eta')
M_g3 = np.linspace(2.0 * M_KS + M_ETAP + 1e-4, M_JPSI - 1e-4, 600)
mkk_g3 = np.linspace(2.0 * M_KS + 1e-5, 1.1, 120)
m_f0, g1_f0 = 0.965, 0.165
g2_f0 = 4.21 * g1_f0

def rho_fl_arr(mkk, m):
    arg = 1.0 - 4.0 * m**2 / mkk**2
    return np.where(arg >= 0.0, np.sqrt(np.maximum(0.0, arg)), 1j * np.sqrt(np.maximum(0.0, -arg)))

F_f0 = 1.0 / (m_f0**2 - mkk_g3**2 - 1j * (g1_f0 * rho_fl_arr(mkk_g3, M_PICH) + g2_f0 * rho_fl_arr(mkk_g3, M_KS)))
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
tab4_v5 = {
    "X1835": (86.78, 5.17), "X2100": (23.21, 0.05), "eta2225": (6.72, 0.82),
    "X2370": (14.18, 3.59), "X2500": (31.13, 1.74), "etac": (5.76, 5.72),
}
amps3 = {"BKG": A_bkg3}
A_tot3 = A_bkg3.astype(complex).copy()
for k, (b, ph) in tab4_v5.items():
    m, g = RES_0MP[k]
    ak = F_f0[None, :] * b * np.exp(-1j * ph) / (MM**2 - m**2 + 1j * m * g)
    amps3[k] = ak
    A_tot3 += ak

I_tot3 = np.sum(W3 * np.abs(A_tot3)**2)
ff3 = {k: 100.0 * np.sum(W3 * np.abs(a)**2) / I_tot3 for k, a in amps3.items()}
incoh3 = sum(ff3.values())
r_X_ec_3 = ff3["X2370"] / ff3["etac"]
print("Table 4 of v5 (K_S K_S eta') reconstruction:")
print(f"  FFs: X1835={ff3['X1835']:.2f}%, X2500={ff3['X2500']:.2f}%, BKG={ff3['BKG']:.2f}%, "
      f"X2370={ff3['X2370']:.2f}%, X2100={ff3['X2100']:.2f}%, etac={ff3['etac']:.2f}%, eta2225={ff3['eta2225']:.2f}%")
print(f"  Incoherent sum = {incoh3:.2f}% (net interference = {100.0 - incoh3:+.2f}%), N(X2370)/N(etac) = {r_X_ec_3:.3f}")
assert abs(ff3["X2370"] - 15.62) < 0.1 and abs(r_X_ec_3 - 5.371) < 0.02

# 3B. Table 5 of v5 (pi0 pi0 eta & K_S K_S pi0)
tab5_pipieta_0 = {"eta1295": (0.59, 0.00), "eta1475": (1.18, 0.00), "eta1760": (7.13, 4.87),
                  "X1835": (3.31, 2.19), "X2100": (2.78, 0.00), "eta2225": (1.59, 4.16),
                  "X2370": (1.41, 0.00), "X2500": (2.45, 6.28), "etac": (1.38, 0.31)}
tab5_pipieta_1 = {"f1_1285": (0.90, 1.13), "f1_1420": (1.46, 2.53), "f1_1510": (0.69, 5.30),
                  "f1_1970": (4.58, 1.64), "f1_2310": (4.01, 2.34)}
tab5_kkpi_0 = {"eta1295": (1.31, 5.73), "eta1475": (3.38, 0.58), "eta1760": (2.70, 4.98),
               "X1835": (2.14, 0.49), "X2100": (3.30, 1.99), "eta2225": (0.79, 1.12),
               "X2370": (2.34, 4.23), "X2500": (0.67, 4.29), "etac": (1.40, 0.46)}
tab5_kkpi_1 = {"f1_1285": (0.35, 1.84), "f1_1420": (2.53, 2.69), "f1_1510": (0.64, 3.69),
               "f1_1970": (2.68, 3.62), "f1_2310": (1.58, 5.74)}

Ms4 = np.linspace(1.15, 3.09, 1000)
pg4 = (M_JPSI**2 - Ms4**2) / (2.0 * M_JPSI)

print("\nTable 5 of v5 reconstructions (exact Lorentz-invariant dPhi_4/dM):")
pl_imp = {}
for name, m1, m2, m3, g1, a1, p0, g2, a2, p1, br_ec_ch in [
    ("pi0 pi0 eta", M_PI0, M_PI0, M_ETA, -24.75, 1.52, tab5_pipieta_0, 47.96, 1.49, tab5_pipieta_1, 0.024),
    ("KS KS pi0",   M_KS,  M_KS,  M_PI0, -20.84, 1.55, tab5_kkpi_0,    28.43, 1.58, tab5_kkpi_1,    0.071),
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
    Itot = np.sum(w * (np.abs(A0)**2 + np.abs(A1)**2))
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
    pl_imp[name] = P_X_imp
    print(f"  {name:11s}: 0-+={100*I0/Itot:.2f}%, 1++={100*I1/Itot:.2f}%, incoh={100*incoh/Itot:.1f}%, "
          f"FF(X2370)={100*res_I['X2370']/Itot:.2f}%, FF(etac)={100*res_I['etac']/Itot:.2f}%, "
          f"N(X)/N(etac)={r_X_ec:.3f} -> P_imp={P_X_imp:.2f}e-4 (etac ref={P_ec_ref:.2f}e-4; PDG 1.41% ref={r_X_ec*1.41e-2*br_ec_ch*1e4:.2f}e-4)")

sigma_PL = pl_imp["KS KS pi0"] + pl_imp["pi0 pi0 eta"] + 1.94 + 0.39  # x 10^-4 (keeping 1D pipietap & KKetap)
f4_pdgA = (bf4 * w4) / (bf4 * w4 + (100.0 - bf4) * rA_meas)
f4_pdgB = (bf4 * w4) / (bf4 * w4 + (100.0 - bf4) * rB_meas)
print(f"\nConsistent integration of Peng & Liu coherent scenario (modulo eps(eta_c)/eps(X)):")
print(f"  Implied KKpi alone >= {pl_imp['KS KS pi0']*0.1:.2f} x 10^-3 | Implied Sigma_4PPP^PL = {sigma_PL*0.1:.2f} x 10^-3")
print(f"  With PDG Case A (f_4PPP={100*f4_pdgA:.1f}%): BR^PL = {sigma_PL*0.1/f4_pdgA:.2f} x 10^-3 | "
      f"With PDG Case B (f_4PPP={100*f4_pdgB:.1f}%): BR^PL = {sigma_PL*0.1/f4_pdgB:.2f} x 10^-3")
assert pl_imp["KS KS pi0"] > 28.0

# 3C. P-wave Blatt-Weisskopf barrier & isospin audit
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

ul_kstar_kskspi0 = 2.7e-6
ul_kstar_neutral = 6.0 * ul_kstar_kskspi0
ul_kstar_total = 12.0 * ul_kstar_kskspi0
print(f"\nK*(892)Kbar isospin audit (BESIII 2607.20366 < 2.7e-6 in KS KS pi0):")
print(f"  Neutral K*0 K0b + c.c. (x6)  : < {ul_kstar_neutral:.2e} -> BF < {100*ul_kstar_neutral/1e-3:.2f}% (@1e-3), < {100*ul_kstar_neutral/2.57e-3:.2f}% (@2.57e-3)")
print(f"  All charge K*Kbar + c.c. (x12): < {ul_kstar_total:.2e} -> BF < {100*ul_kstar_total/1e-3:.2f}% (@1e-3), < {100*ul_kstar_total/2.57e-3:.2f}% (@2.57e-3)")

# ==============================================================================
# SECTION 4: 7-PPP TEMPLATES, kappa_KKpi SCAN & K Kbar eta ACCIDENTAL ZERO
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 4: 7-PPP DECAY TEMPLATES, kappa_KKpi SCAN & K Kbar eta ACCIDENTAL ZERO")
print("=" * 88)

PS_7 = {
    "KKpi":     phi_3body_gamma(M_X, M_K_G, M_K_G, M_PI_G),
    "pipieta":  phi_3body_gamma(M_X, M_PI_G, M_PI_G, M_ETA_G),
    "pipietap": phi_3body_gamma(M_X, M_PI_G, M_PI_G, M_ETAP_G),
    "KKeta":    phi_3body_gamma(M_X, M_K_G, M_K_G, M_ETA_G),
    "KKetap":   phi_3body_gamma(M_X, M_K_G, M_K_G, M_ETAP_G),
    "3eta":     phi_3body_gamma(M_X, M_ETA_G, M_ETA_G, M_ETA_G),
    "2etaetap": phi_3body_gamma(M_X, M_ETA_G, M_ETA_G, M_ETAP_G),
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

phi_zero = -math.degrees(math.atan(F_S_G / (math.sqrt(2.0) * F_PI_G)))
c_kketa_ana = 6.0 * (F_S_G * math.cos(math.radians(-44.6)) + math.sqrt(2.0) * F_PI_G * math.sin(math.radians(-44.6))) / (F_PI_G**2 * F_S_G**2)
assert abs(c_kketa_num - c_kketa_ana) < 1e-10
assert abs(r_frac1[1] - 1.34093) < 1e-4 and abs(r_froz3[1] - 0.33935) < 1e-4

print(f"Exact K Kbar eta zero in Tr(A^3): phi_zero = -arctan(F/(sqrt(2)*f_pi)) = {phi_zero:.4f} deg")
print(f"  At phi=-44.6 deg: r_KKeta = {r_frac1[3]:.3e} (vs ord det {r_froz3[3]:.5f}, ratio = {r_froz3[3]/r_frac1[3]:.0f}x)")
print(f"  At FKS phi=-39.3 deg: r_KKeta = {r_frac1_fks[3]:.5f}")

D4 = np.array([3.25, 3.20, 1.94, 0.39])
SP4 = np.array([math.hypot(0.25, 0.73), math.hypot(0.10, 0.90), math.hypot(0.04, 0.33), math.hypot(0.05, 0.10)])
SM4 = np.array([math.hypot(0.25, 0.75), math.hypot(0.10, 1.00), math.hypot(0.04, 0.88), math.hypot(0.05, 0.10)])

def fit_ppp(r7, kappa_kkpi=1.0, drop_kkpi=False, scale_err=True):
    idx7 = [1, 2, 4] if drop_kkpi else [0, 1, 2, 4]
    idx4 = [1, 2, 3] if drop_kkpi else [0, 1, 2, 3]
    d, sp, sm = D4.copy(), SP4.copy(), SM4.copy()
    d[0] *= kappa_kkpi
    if scale_err:
        sp[0] *= kappa_kkpi
        sm[0] *= kappa_kkpi
    r_sub, d_sub, sp_sub, sm_sub = r7[idx7], d[idx4], sp[idx4], sm[idx4]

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

print("\nModel comparison: full 4-ch vs drop-KKpi (3-ch) vs kappa_KKpi scan (rel/abs err):")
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
assert abs((chi2_ord_4 - chi2_ord_3) - 11.39) < 0.05 and chi2_ord_3 < 2.0

# ==============================================================================
# SECTION 5: YUN-HUA CHEN (2611.40963 v3) OPERATOR AUDIT & M1 RADIATIVE BOUNDS
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 5: Y.-H. CHEN (2611.40963 v3) OPERATOR & FLAVOR AUDIT + M1 RADIATIVE BOUNDS")
print("=" * 88)

h1_IV, eh1_IV = -32.69, 0.25
h8_IV, eh8_IV = 39.68, 0.14
ba_IV = h8_IV / h1_IV
eba_IV = abs(ba_IV) * math.hypot(eh8_IV / h8_IV, eh1_IV / h1_IV)
P1_IV = 1.0 / (1.0 + ba_IV**2)
P8_IV = ba_IV**2 / (1.0 + ba_IV**2)
cnn_IV = (math.sqrt(2.0 / 3.0) + math.sqrt(1.0 / 3.0) * ba_IV) / math.sqrt(1.0 + ba_IV**2)
css_IV = (math.sqrt(1.0 / 3.0) - math.sqrt(2.0 / 3.0) * ba_IV) / math.sqrt(1.0 + ba_IV**2)
Pnn_IV, Pss_IV = cnn_IV**2, css_IV**2
print(f"Chen Fit IV (2611.40963 v3): h8/h1 = {ba_IV:.4f} +/- {eba_IV:.4f} -> "
      f"SU(3): P1={100*P1_IV:.2f}%, P8={100*P8_IV:.2f}% | Flavor: P(nnbar)={100*Pnn_IV:.2f}%, P(ssbar)={100*Pss_IV:.2f}%")
assert abs(Pnn_IV - 0.00541) < 1e-4 and abs(Pss_IV - 0.99459) < 1e-4

F_c, FK_c = 0.0921, 0.113
for lbl, F8F, F0F, th8, th0 in [
    ("Chen two-angle",       1.27, 1.14, -21.2, -6.9),
    ("FKS98 two-angle",      1.26, 1.17, -21.2, -9.2),
    ("One-angle (-15.4 deg)",1.00, 1.00, -15.4, -15.4),
]:
    t8, t0 = math.radians(th8), math.radians(th0)
    den = math.cos(t0 - t8)
    a1 = (math.cos(t0) / (math.sqrt(6.0) * F8F) - math.sin(t8) / (math.sqrt(3.0) * F0F)) / den
    a2 = (math.sin(t0) / (math.sqrt(6.0) * F8F) + math.cos(t8) / (math.sqrt(3.0) * F0F)) / den
    a3 = (-2.0 * math.cos(t0) / (math.sqrt(6.0) * F8F) - math.sin(t8) / (math.sqrt(3.0) * F0F)) / den
    a4 = (-2.0 * math.sin(t0) / (math.sqrt(6.0) * F8F) + math.cos(t8) / (math.sqrt(3.0) * F0F)) / den
    mK2, mpi2 = M_K_G**2, M_PI_G**2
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
    print(f"  Pure-h1 {lbl:22s}: |M(etapKK)/M(etappipi)|^2={rM_KK:5.1f} (Gamma rat={rG_KK:5.2f}), "
          f"|M(etapipi)/M(etappipi)|^2={rM_eta:.4f} (Gamma rat={rG_eta:.4f})")
    assert rM_KK > 80.0 and rM_eta < 0.02

k_phi_X = k_photon(M_X, M_PHI)
k_phi_1835 = k_photon(1.844, M_PHI)
k_phi_1405 = k_photon(1.4088, M_PHI)
k_om_X = k_photon(M_X, M_OMEGA)
k_om_1405 = k_photon(1.4088, M_OMEGA)
sup_phi_1835 = (3.37 / 0.11) * (k_phi_X / k_phi_1835)**3
sup_phi_1405 = (3.57 / 0.11) * (k_phi_X / k_phi_1405)**3
sup_om_1405 = (3.54 / 0.04) * (k_om_X / k_om_1405)**3
print(f"\nM1 radiative decay suppression (BESIII 2607.20366 Table 2, k_V^3 scaled):")
print(f"  gamma phi vs X(1835): > {sup_phi_1835:.1f}x | vs eta(1405): > {sup_phi_1405:.1f}x | gamma om vs eta(1405): > {sup_om_1405:.1f}x")
assert sup_phi_1835 > 100.0 and sup_om_1405 > 880.0

for lbl, br_p in [
    ("PWA-down PDG Case A (0.93e-3)", 0.93e-3),
    ("1D PDG Case A (2.57e-3)",       2.57e-3),
    ("1D PDG Case B (5.09e-3)",       5.09e-3),
]:
    print(f"  At {lbl:30s}: Gamma(gamma omega) < {GAM_X*1e6*(0.04e-6/br_p):4.1f} keV, "
          f"Gamma(gamma phi) < {GAM_X*1e6*(0.11e-6/br_p):4.1f} keV")

# ==============================================================================
# SECTION 6: EXACT CORNELL SCHRODINGER M1 RECOIL, CONDITIONAL MIXING & BOUNDS
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 6: CORNELL SCHRODINGER M1 RECOIL, CONDITIONAL MIXING & eta-INDEPENDENT BOUNDS")
print("=" * 88)

k_ec = k_photon(M_JPSI, M_ETAC_BES)
k_X = k_photon(M_JPSI, M_X)
k_G2395 = k_photon(M_JPSI, 2.395)
k_G2560 = k_photon(M_JPSI, 2.560)
k_2s_ec = k_photon(M_PSI2S, M_ETAC_BES)
k_2s_X = k_photon(M_PSI2S, M_X)

def solve_charmonium_S(mc, alpha_s, b, sigma, mu=None, r_max=20.0, N=2500):
    """
    Exact radial Schrodinger solver for L=0 charmonium (Deng-Liu-Gui-Zhong 1608.00287):
      [-1/mc d^2/dr^2 + V_coul(r) + V_conf(r) + (S_1.S_2) V_SS(r)] u(r) = E u(r).
    """
    dr = r_max / (N + 1)
    r = np.linspace(dr, r_max - dr, N)
    V_coul = -(4.0 / 3.0) * alpha_s / r
    V_conf = b * r if mu is None else (b / mu) * (1.0 - np.exp(-mu * r))
    delta_smear = ((sigma / math.sqrt(math.pi))**3) * np.exp(-(sigma * r)**2)
    V_ss = (32.0 * math.pi * alpha_s / (9.0 * mc**2)) * delta_smear

    out = {}
    for lbl, sdot in [("Jpsi", +0.25), ("etac", -0.75)]:
        V = V_coul + V_conf + sdot * V_ss
        diag = 2.0 / (mc * dr**2) + V
        off = np.full(N - 1, -1.0 / (mc * dr**2))
        evals, evecs = linalg.eigh_tridiagonal(diag, off, select="i", select_range=(0, 1))
        for n_idx in range(2):
            u = evecs[:, n_idx]
            if u[10] < 0.0:
                u = -u
            u = u / math.sqrt(np.trapezoid(u**2, r))
            out[(lbl, n_idx + 1)] = (2.0 * mc + evals[n_idx], u)
    return r, out

def m1_overlap(r, u1, u2, k):
    # np.sinc(y) = sin(pi*y)/(pi*y), so j_0(k*r/2) = np.sinc(k*r/(2*pi)) without 0/0 warnings
    j0 = np.sinc(0.5 * k * r / math.pi)
    return float(np.trapezoid(u1 * u2 * j0, r))

pot_results = {}
print("6A. Numerical radial Schrodinger M1 recoil overlaps (Deng-Liu-Gui-Zhong 1608.00287 Table 1):")
E_ec_cm = M_JPSI - k_ec
E_X_cm = M_JPSI - k_X
kin_recoil_sqrt = math.sqrt(E_X_cm / E_ec_cm)

for key, name, params in [
    ("LP", "Linear Cornell (1608.00287 LP)", dict(mc=1.4830, alpha_s=0.5461, b=0.1425, sigma=1.1384, mu=None)),
    ("SP", "Screened Cornell (1608.00287 SP)", dict(mc=1.4110, alpha_s=0.5070, b=0.2100, sigma=1.1600, mu=0.0979)),
]:
    r, sol = solve_charmonium_S(**params)
    m_j, u_j = sol[("Jpsi", 1)]
    m_e, u_e = sol[("etac", 1)]
    m_2s, u_2s = sol[("Jpsi", 2)]
    m_e2s, _ = sol[("etac", 2)]
    r_rms_j = math.sqrt(np.trapezoid((r**2) * u_j**2, r)) * 0.197327
    r_rms_e = math.sqrt(np.trapezoid((r**2) * u_e**2, r)) * 0.197327
    I0 = m1_overlap(r, u_e, u_j, 0.0)
    I_ec = m1_overlap(r, u_e, u_j, k_ec)
    I_X = m1_overlap(r, u_e, u_j, k_X)
    eta_pot = I_X / I_ec
    I2_ec = m1_overlap(r, u_e, u_2s, k_2s_ec)
    I2_X = m1_overlap(r, u_e, u_2s, k_2s_X)
    r2s_1s = I2_X / I2_ec
    pot_results[key] = (eta_pot, eta_pot * kin_recoil_sqrt, r2s_1s)
    print(f"  {name}:")
    print(f"    Spectrum [MeV]: J/psi={m_j*1e3:.1f} (tab 3097), eta_c={m_e*1e3:.1f} (tab 2983/2984), "
          f"psi(2S)={m_2s*1e3:.1f} (tab 3679), eta_c(2S)={m_e2s*1e3:.1f}")
    print(f"    r_rms: J/psi={r_rms_j:.3f} fm, eta_c={r_rms_e:.3f} fm | <eta_c|1|J/psi>={I0:.4f}")
    print(f"    I_1S(k_ec={k_ec:.3f})={I_ec:.4f}, I_1S(k_X={k_X:.3f})={I_X:.4f} -> "
          f"eta_pot={eta_pot:.4f} (eta^2={eta_pot**2:.4f}) | with sqrt(E_X/E_ec)={eta_pot*kin_recoil_sqrt:.4f}")
    print(f"    Hindered 2S->1S: I_2S(k_2S,ec={k_2s_ec:.3f})={I2_ec:.4f}, I_2S(k_2S,X={k_2s_X:.3f})={I2_X:.4f} -> "
          f"ratio={r2s_1s:.3f} (rate x {r2s_1s**2:.2f})")
    assert abs(m_j * 1e3 - 3097.0) < 1.5 and abs(m_e * 1e3 - 2983.7) < 1.5
    assert 0.93 < eta_pot < 0.94

eta_LP, eta_LP_rel, r2s_LP = pot_results["LP"]
eta_SP, eta_SP_rel, r2s_SP = pot_results["SP"]

# Lattice Q^2 Gaussian form factor (Dudek-Edwards-Richards hep-ph/0601137: beta = 540 +/- 10 MeV)
def eta_lat_G(k, beta=0.540):
    return math.exp(-(k**2 - k_ec**2) / (16.0 * beta**2))

eta_latG_cen = eta_lat_G(k_X, 0.540)
eta_latG_err = 0.5 * abs(eta_lat_G(k_X, 0.550) - eta_lat_G(k_X, 0.530))
# Rejected ad-hoc KEDR tail regulator (for explicit contrast only)
eta_kedr_rejected = k_ec / math.sqrt(k_ec * k_X + (k_X - k_ec)**2)
print(f"  Lattice Q^2-Gaussian (hep-ph/0601137, beta=540+/-10 MeV): eta_latG = {eta_latG_cen:.4f} +/- {eta_latG_err:.4f} (eta^2={eta_latG_cen**2:.4f})")
print(f"  [WITHDRAWN] Ad-hoc KEDR tail regulator at 2.359 GeV:      eta_KEDR = {eta_kedr_rejected:.4f} (eta^2={eta_kedr_rejected**2:.4f}, {1.0/eta_kedr_rejected**2:.1f}x rate drop)")

# 6B. Conditional (eta_eff, theta, delta) mixing map
x_nf1 = 49.0 / math.sqrt(2.0)      # 34.648 MeV (Zhang et al. 2107.12749 rescaled to N_f=1 charm)
ex_nf1 = 6.0 / math.sqrt(2.0)      # 4.243 MeV
th_lat_2359 = math.degrees(math.asin(x_nf1 / (M_ETAC_BES * 1e3 - M_X * 1e3)))
eth_lat_2359 = math.degrees(ex_nf1 / (M_ETAC_BES * 1e3 - M_X * 1e3))

def br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG=M_X, V_G=V_G_GUI, M_cc=M_CC_0, gj=GAM_JPSI):
    th = math.radians(th_deg)
    k = k_photon(M_JPSI, mG)
    M_G = 2.0 * V_G / (M_JPSI + mG)
    amp2 = abs(M_G * math.cos(th) - eta_d * M_cc * np.exp(1j * delta_rad) * math.sin(th))**2
    return (4.0 * ALPHA_C / 27.0) * (k**3) * amp2 / gj

def br_jpsi_X_err(th_deg, eth_deg, delta_rad, eta_d, mG=M_X):
    c = br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG)
    dV = (br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, V_G=V_G_GUI + 1e-6) - br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, V_G=V_G_GUI - 1e-6)) / 2e-6
    dM = (br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, M_cc=M_CC_0 + 1e-6) - br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, M_cc=M_CC_0 - 1e-6)) / 2e-6
    dG = (br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, gj=GAM_JPSI + 1e-9) - br_jpsi_X_mix(th_deg, delta_rad, eta_d, mG, gj=GAM_JPSI - 1e-9)) / 2e-9
    dT = (br_jpsi_X_mix(th_deg + 1e-4, delta_rad, eta_d, mG) - br_jpsi_X_mix(th_deg - 1e-4, delta_rad, eta_d, mG)) / 2e-4
    e_no_th = math.sqrt((dV * EV_G_GUI)**2 + (dM * EM_CC_0)**2 + (dG * EGAM_JPSI)**2)
    e_tot = math.hypot(e_no_th, dT * eth_deg)
    return c, e_no_th, e_tot

print(f"\n6B. Conditional (eta_eff, theta, delta) mixing map at M_X=2.359 GeV (N_f=1 lattice theta_lat = {th_lat_2359:.2f} +/- {eth_lat_2359:.2f} deg):")
print(f"  Kinematic leverage (k_X/k_ec)^3 = {(k_X/k_ec)**3:.1f} (2.395 GeV: {(k_G2395/k_ec)**3:.1f}; 2.560 GeV: {(k_G2560/k_ec)**3:.1f})")
for lbl, eta_v in [
    ("Unrecoiled (eta=1.000)",               1.000),
    ("Cornell LP Schrodinger (eta=0.9366)",  eta_LP),
    ("Lattice Q^2-Gaussian (eta=0.9158)",    eta_latG_cen),
    (f"Cornell LP*sqrt(E_X/E_ec) ({eta_LP_rel:.4f})", eta_LP_rel),
    ("Off-shell parametric (eta=0.700)",     0.700),
    ("Off-shell parametric (eta=0.500)",     0.500),
    ("Off-shell parametric (eta=0.300)",     0.300),
]:
    bc, _, ect = br_jpsi_X_err(th_lat_2359, eth_lat_2359, math.pi, eta_v)
    bd, _, edt = br_jpsi_X_err(th_lat_2359, eth_lat_2359, 0.0, eta_v)
    th0 = math.degrees(math.atan((2.0 * V_G_GUI / (M_JPSI + M_X)) / (eta_v * M_CC_0)))
    reqs = []
    for br_t in [0.878e-3, 2.57e-3, 3.51e-3, 5.09e-3, 10.56e-3]:
        tc = optimize.brentq(lambda t: br_jpsi_X_mix(t, math.pi, eta_v) - br_t, 0.0, 45.0)
        td = optimize.brentq(lambda t: br_jpsi_X_mix(t, 0.0, eta_v) - br_t, th0, 45.0)
        reqs.append(f"{br_t*1e3:.2f}:[{tc:.2f},{td:.2f}]")
    print(f"  {lbl:36s} | lat BR: ({bc*1e3:5.2f}+/-{ect*1e3:4.2f}) / ({bd*1e3:5.2f}+/-{edt*1e3:4.2f})e-3 | " + " ".join(reqs))

# Also report unrescaled N_f=2 x=49(6) MeV benchmark (used in 2605.01757 Eq. 10) under Cornell LP recoil
th_nf2 = math.degrees(math.asin(49.0 / (M_ETAC_BES * 1e3 - M_X * 1e3)))
eth_nf2 = math.degrees(6.0 / (M_ETAC_BES * 1e3 - M_X * 1e3))
bc_nf2, _, ect_nf2 = br_jpsi_X_err(th_nf2, eth_nf2, math.pi, eta_LP)
bd_nf2, _, edt_nf2 = br_jpsi_X_err(th_nf2, eth_nf2, 0.0, eta_LP)
print(f"  [Unrescaled N_f=2 x=49(6) MeV -> theta={th_nf2:.2f}+/-{eth_nf2:.2f} deg, Cornell LP]: "
      f"BR = ({bc_nf2*1e3:.2f}+/-{ect_nf2*1e3:.2f}) [const] / ({bd_nf2*1e3:.2f}+/-{edt_nf2*1e3:.2f}) [destr] x 10^-3")

# Print corresponding effective mixing energies x_eff = (M_etac - M_X) sin(theta) for key Cornell LP angles
print("\n  Effective mixing energy x_eff = (M_etac - M_X) sin(theta) under Cornell LP recoil (eta=0.9366):")
for lbl_b, br_t in [("1D sum 0.878e-3", 0.878e-3), ("PDG Case A 2.57e-3", 2.57e-3),
                    ("Peng-Liu floor 3.51e-3", 3.51e-3), ("PDG Case B 5.09e-3", 5.09e-3),
                    ("Peng-Liu Case A 10.56e-3", 10.56e-3)]:
    th0_lp = math.degrees(math.atan((2.0 * V_G_GUI / (M_JPSI + M_X)) / (eta_LP * M_CC_0)))
    tc = optimize.brentq(lambda t: br_jpsi_X_mix(t, math.pi, eta_LP) - br_t, 0.0, 45.0)
    td = optimize.brentq(lambda t: br_jpsi_X_mix(t, 0.0, eta_LP) - br_t, th0_lp, 45.0)
    xc = (M_ETAC_BES - M_X) * 1e3 * math.sin(math.radians(tc))
    xd = (M_ETAC_BES - M_X) * 1e3 * math.sin(math.radians(td))
    print(f"    {lbl_b:26s}: theta=[{tc:.2f}, {td:.2f}] deg  <=>  x_eff=[{xc:4.1f}, {xd:4.1f}] MeV (vs lat N_f=1: {x_nf1:.1f}+/-{ex_nf1:.1f} MeV)")

# Also report lattice predictions at m_G = 2.395 and 2.560 GeV under Cornell LP recoil
print("\n  Sensitivity to glueball mass m_G under Cornell LP spatial recoil (N_f=1 lattice x = 34.6(4.2) MeV):")
for mG in [2.359, 2.395, 2.560]:
    th_l = math.degrees(math.asin(x_nf1 / (M_ETAC_BES * 1e3 - mG * 1e3)))
    eth_l = math.degrees(ex_nf1 / (M_ETAC_BES * 1e3 - mG * 1e3))
    r_lp, sol_lp = solve_charmonium_S(mc=1.4830, alpha_s=0.5461, b=0.1425, sigma=1.1384, mu=None)
    eta_m = m1_overlap(r_lp, sol_lp[("etac", 1)][1], sol_lp[("Jpsi", 1)][1], k_photon(M_JPSI, mG)) / \
            m1_overlap(r_lp, sol_lp[("etac", 1)][1], sol_lp[("Jpsi", 1)][1], k_ec)
    bc, _, ect = br_jpsi_X_err(th_l, eth_l, math.pi, eta_m, mG)
    bd, _, edt = br_jpsi_X_err(th_l, eth_l, 0.0, eta_m, mG)
    print(f"    m_G={mG:.3f} GeV: theta_lat={th_l:.2f}+/-{eth_l:.2f} deg, eta_LP={eta_m:.4f} -> "
          f"BR = ({bc*1e3:.2f}+/-{ect*1e3:.2f}) [const] / ({bd*1e3:.2f}+/-{edt*1e3:.2f}) [destr] x 10^-3")

# 6C. eta-independent upper bounds on |theta| from 2025/2026 eta_c data + HPQCD
P_gg_bes, eP_gg_bes = 5.23e-6, 0.40e-6    # BESIII 2412.12998 / 2510.15247
O_exp = P_gg_bes * (GAM_ETAC_BES * 1e6)   # keV
eO_exp = O_exp * math.hypot(eP_gg_bes / P_gg_bes, EGAM_ETAC_BES / GAM_ETAC_BES)
O_lat_137 = 0.0240 * 6.788
eO_lat_137 = O_lat_137 * math.hypot(0.06 / 2.40, 0.061 / 6.788)
cos4_rat = O_exp / O_lat_137
ecos4_rat = cos4_rat * math.hypot(eO_exp / O_exp, eO_lat_137 / O_lat_137)
res_c4 = optimize.minimize_scalar(lambda s2: (((1.0 - s2)**2 - cos4_rat) / ecos4_rat)**2, bounds=(0.0, 0.5), method="bounded")
s2_c4_95 = optimize.brentq(lambda s2: (((1.0 - s2)**2 - cos4_rat) / ecos4_rat)**2 - res_c4.fun - 3.841459, res_c4.x, 0.99)
th_c4_95 = math.degrees(math.asin(math.sqrt(s2_c4_95)))
s2_c4_95_1s = optimize.brentq(lambda s2: (((1.0 - s2)**2 - cos4_rat) / ecos4_rat)**2 - res_c4.fun - 2.705543, res_c4.x, 0.99)
th_c4_95_1s = math.degrees(math.asin(math.sqrt(s2_c4_95_1s)))

dM_ann = 120.3 - 112.35
edM_ann = math.hypot(1.1, 0.77)
dM_ecX = (M_ETAC_BES - M_X) * 1e3
th_hfs_cen = math.degrees(math.asin(math.sqrt(dM_ann / dM_ecX)))
th_hfs_95 = math.degrees(math.asin(math.sqrt((dM_ann + stats.norm.isf(0.05) * edM_ann) / dM_ecX)))
dM_rem = dM_ann - 3.7
edM_rem = math.hypot(edM_ann, 0.5)
th_hfs_rem_95 = math.degrees(math.asin(math.sqrt((dM_rem + stats.norm.isf(0.05) * edM_rem) / dM_ecX)))

print("\n6C. eta-independent upper bounds on |theta| from BESIII 2025/2026 eta_c + HPQCD:")
print(f"  cos^4(theta) EM product: O_exp={O_exp:.4f}+/-{eO_exp:.4f} keV vs HPQCD {O_lat_137:.4f}+/-{eO_lat_137:.4f} keV -> "
      f"cos^4={cos4_rat:.4f}+/-{ecos4_rat:.4f} -> |theta| < {th_c4_95:.1f} deg (Delta chi^2=3.84, P_cc < {100*s2_c4_95:.1f}%) "
      f"| < {th_c4_95_1s:.1f} deg (one-sided 95% CL, P_cc < {100*s2_c4_95_1s:.1f}%)")
print(f"  Delta_HFS (+{dM_ann:.2f}+/-{edM_ann:.2f} MeV): central={th_hfs_cen:.2f} deg, "
      f"one-sided 95% CL |theta| < {th_hfs_95:.2f} deg (all non-mix >= 0) | < {th_hfs_rem_95:.2f} deg (if +3.7(5) MeV independent)")
assert 18.5 < th_c4_95 < 19.3 and 17.2 < th_c4_95_1s < 18.0 and 7.2 < th_hfs_95 < 7.5 and 5.6 < th_hfs_rem_95 < 5.95

# 6D. eta-independent discriminating observables: Gamma(X -> gamma gamma) and BR(psi(2S) -> gamma X)
br_2s_ec = 3.6e-3   # PDG 2024: (3.6 +/- 0.5) x 10^-3
ratio_12 = 7.94e-3 / 5.971e-2
br_2s_G_12 = bg_2359 * 1e-4 * ratio_12
br_2s_G_k3 = br_2s_G_12 * (k_2s_X / k_X)**3 * ((M_JPSI + M_X) / (M_PSI2S + M_X))**2

print(f"\n6D. Discriminating observables (psi(2S) k^3 leverage = {(k_2s_X/k_2s_ec)**3:.2f}, Cornell 2S->1S overlap^2 = {r2s_LP**2:.2f}x):")
print(f"  Pure-G 12%-rule baseline: BR(psi(2S)->g G) ~ {br_2s_G_12:.2e} (direct) to {br_2s_G_k3:.2e} (with k^3 scaling)")
for th_t in [0.95, 1.52, 2.00, 3.18, th_hfs_rem_95, th_hfs_95]:
    s = math.sin(math.radians(th_t))
    c = math.cos(math.radians(th_t))
    g_gg_m3 = (s**2) * (M_X / M_ETAC_BES)**3 * 6.788e3     # eV
    g_gg_m1 = (s**2) * (M_X / M_ETAC_BES) * 6.788e3        # eV
    br_2s_k3 = br_2s_ec * (k_2s_X / k_2s_ec)**3 * (s**2)
    br_2s_lp = br_2s_k3 * (r2s_LP**2)
    t_G = s * math.sqrt((M_X / M_ETAC_BES) * 170.0)
    gcc_coh_p = ((math.sqrt(29.74) - t_G) / c)**2
    gcc_coh_m = ((math.sqrt(29.74) + t_G) / c)**2
    print(f"  theta={th_t:4.2f} deg (P_cc={100*s**2:.3f}%): Gamma(X->gg)={g_gg_m3:5.1f}/{g_gg_m1:5.1f} eV (M^3/M^1), "
          f"BR_cc(psi2S->g X)={br_2s_k3:.2e} [k^3] / {br_2s_lp:.2e} [Cornell 2S->1S], Gamma_cc={gcc_coh_p:4.1f}/{gcc_coh_m:4.1f} MeV")

elapsed = time.perf_counter() - T0
print("\n" + "=" * 88)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 88)
