#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000066 (PC-66):
Origin of the light molybdenum and ruthenium p-nuclei (92Mo, 94Mo, 96Ru, 98Ru).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Reproduces every numerical result, decay-chain calculation, dual Farkas certificate,
exact BFMC hyperbox equivalence check, Martinet Fig. 5 Model A sensitivity check,
moment-space LP bound, perturbation robustness check, and assertion reported in
SOLUTION.md and CHANGES.md.
"""

import math
import numpy as np
from scipy.optimize import linprog

# ==============================================================================
# 0. FUNDAMENTAL CONSTANTS & PUBLISHED SOLAR / METEORITIC ANCHORS
# ==============================================================================

# Solar abundances:
# (a) Lodders (2003) number abundances (Si = 10^6), Table 1 of Rauscher et al. (2013, arXiv:1303.2666)
N_SOL_L03 = {
    "Se74": 0.580, "Kr78": 0.200, "Sr84": 0.131,
    "Mo92": 0.386, "Mo94": 0.241, "Ru96": 0.105, "Ru98": 0.0355,
    "Pd102": 0.0146, "Cd106": 0.0198, "Cd108": 0.0141,
    "Sn112": 0.0363, "Sn114": 0.0244, "La138": 3.97e-4, "Sm144": 7.81e-3,
    "Nb93": 0.780,
}

# (b) Lodders et al. (2009) solar mass fractions, Table 3 of Travaglio et al. (2018, arXiv:1801.01929)
X_SOL_L09 = {
    "Se74": 1.030e-9, "Kr78": 4.273e-10, "Sr84": 2.991e-10,
    "Mo92": 9.722e-10, "Mo94": 6.258e-10, "Ru96": 2.603e-10, "Ru98": 8.858e-11,
    "Pd102": 3.935e-11, "Cd106": 5.807e-11, "Cd108": 4.142e-11,
    "Sn112": 1.074e-10, "Sn114": 7.494e-11, "La138": 1.428e-12, "Sm144": 3.155e-11,
}

# Extinct radionuclide lifetimes & ESS values (Lugaro et al. 2018 arXiv:1808.00233 Table 1;
# Haba et al. 2021 PNAS; Hibiya et al. 2023 ApJL; Soos et al. 2026 arXiv:2604.00719 Table 3)
T_GAL = 8500.0        # Myr (Cote et al. 2019a,b; Soos et al. 2026)
T_GAL_MAX = 9200.0    # Myr (conservative upper limit: 13.8 - 4.57 Gyr)
TAU_92  = 50.1        # Myr (t1/2 = 34.7 +/- 2.4 Myr (1sig) -> tau = 50.1 +/- 3.5 Myr (1sig))
TAU_92_SIG = 3.5      # 1-sigma uncertainty on tau_92 (Myr)
TAU_92_LO, TAU_92_HI = 46.6, 53.6
TAU_92_2SIG_HI = TAU_92 + 2.0 * TAU_92_SIG  # 57.1 Myr (+2sigma)
TAU_129 = 22.6        # Myr (129I, t1/2 = 15.7 Myr)
TAU_247 = 22.5        # Myr (247Cm, t1/2 = 15.6 Myr)
TAU_244 = 115.0       # Myr (244Pu, t1/2 = 80.0 Myr)
TAU_235 = 703.8 / math.log(2.0)   # 1015.37 Myr
TAU_238 = 4468.0 / math.log(2.0)  # 6445.96 Myr

LAM_92  = 1.0 / TAU_92
LAM_129 = 1.0 / TAU_129
LAM_244 = 1.0 / TAU_244
LAM_235 = 1.0 / TAU_235
LAM_238 = 1.0 / TAU_238

# 92Nb/92Mo ESS values:
R92_SOOS_ERR = 1.57e-5   # 92Nb/93Nb (Haba 2017; Lugaro 2018 Table 1 L337; mis-copied into Soos 2026 Table 3 L281)
R92_LUG18    = 3.2e-5    # 92Nb/92Mo (Lugaro 2018 Table 1 L338: 3.2 +/- 0.3e-5)
R92_HABA21   = 3.3e-5    # 92Nb/92Mo inner disk NC (Haba et al. 2021 PNAS: 3.3 +/- 0.2e-5; 92Nb/93Nb = 1.66 +/- 0.10e-5)
R92_HABA21_LO = 3.1e-5
CONV_NB_MO   = 3.3 / 1.66  # 1.9880 (Haba 2021 conversion; Lodders 2003 gives 0.780/0.386 = 2.0207)
R92_HIBIYA23 = 2.96e-5 * CONV_NB_MO  # 5.884e-5 outer disk CC (Hibiya et al. 2023 ApJL: 92Nb/93Nb = 2.96 +/- 0.27e-5)

R129_ESS = 1.28e-4
P129_NOM = 1.28          # Cote et al. 2019a, 2021; Soos et al. 2026 Table 3
F_R127   = 0.95          # r-process fraction of solar 127I
R244_ESS = 7.0e-3        # Hudson et al. 1989; Lugaro 2018; Soos 2026 Table 3
P244_LUG = 0.19          # Lugaro et al. 2022; Soos 2026 Table 3
P244_C21 = 0.53          # Cote et al. 2021 upper r-process production ratio
U235_238_ESS = 0.007253 * math.exp(4567.0 * (LAM_235 - LAM_238))  # 0.3208

P_DDTA = 1.58e-3         # Travaglio et al. 2014 / Lugaro et al. 2016 / Soos et al. 2026 Table 3


# ==============================================================================
# PART 1: VECTOR EXTRACTION CALIBRATION & AUDIT OF SOOS ET AL. (2026, 2604.00719)
# ==============================================================================
print("=" * 80)
print("PART 1: VECTOR EXTRACTION CALIBRATION & SOOS ET AL. (2026) AUDIT")
print("=" * 80)

# 1A. Empirical calibration of PDF vector extraction against printed Table 4 of Friedland et al. (2508.02055)
Y_GR_TAB4 = {
    "Mo92": 2.42e-6, "Mo94": 2.59e-6, "Ru96": 1.47e-6,
    "Ru98": 1.13e-6, "Pd102": 9.01e-8, "Nb92": 8.14e-9,
}
F_GR_PDF = {
    "Se74": 1.1797e5, "Kr78": 5.4941e5, "Sr84": 2.1984e6,
    "Mo92": 2.1397e5, "Mo94": 3.6540e5, "Ru96": 4.7759e5,
    "Ru98": 1.0876e6, "Pd102": 2.1093e5, "Cd106": 7.4493e3,
    "Sn112": 4.4453e0, "Nb92": 2.4147e5,
}
max_cal_err = 0.0
print("1A. Vector-PDF extraction vs printed Table 4 of Friedland et al. (2508.02055, GR 18 Msun):")
for iso in ["Mo94", "Ru96", "Ru98", "Pd102"]:
    r_tab = (Y_GR_TAB4[iso] / N_SOL_L03[iso]) / (Y_GR_TAB4["Mo92"] / N_SOL_L03["Mo92"])
    r_pdf = F_GR_PDF[iso] / F_GR_PDF["Mo92"]
    err = abs(r_pdf - r_tab) / r_tab
    max_cal_err = max(max_cal_err, err)
    print(f"    f({iso})/f(Mo92): Table4={r_tab:.4f}, PDF-vector={r_pdf:.4f}, rel_err={100*err:.2f}%")
r_nb_tab = Y_GR_TAB4["Nb92"] / (3e-3 * Y_GR_TAB4["Mo92"])
r_nb_pdf = F_GR_PDF["Nb92"] / F_GR_PDF["Mo92"]
err_nb = abs(r_nb_pdf - r_nb_tab) / r_nb_tab
max_cal_err = max(max_cal_err, err_nb)
print(f"    f(Nb92)/f(Mo92):  Table4={r_nb_tab:.4f}, PDF-vector={r_nb_pdf:.4f}, rel_err={100*err_nb:.2f}%")
assert max_cal_err < 0.007, f"Calibration error {max_cal_err} exceeds 0.7%!"
print(f"    PASS: Maximum PDF vector extraction discrepancy vs printed Table 4 = {100*max_cal_err:.2f}% (< 0.7%).")

# 1B. Audit of Soos et al. (2026, arXiv:2604.00719) Table 3 line 281 transcription error
print("\n1B. Audit of Soos et al. (2026, arXiv:2604.00719) Table 3 L281 (92Nb/93Nb -> 92Nb/92Mo):")
y_soos_err = R92_SOOS_ERR / P_DDTA
y_haba_cor = R92_HABA21 / P_DDTA
print(f"    Plotted y=(Z_R/Z_ref)/(P_R/P_ref): erroneous={y_soos_err:.4e} (~1e-2 in Fig. 1), corrected(Haba21)={y_haba_cor:.4e}")
assert abs(y_soos_err - 9.9367e-3) < 1e-6
assert abs(y_haba_cor / y_soos_err - 2.1019) < 1e-3

for label, R92 in [("Erroneous Soos26 (1.57e-5)", R92_SOOS_ERR),
                   ("Lugaro18 L338    (3.20e-5)", R92_LUG18),
                   ("Haba21 NC        (3.30e-5)", R92_HABA21),
                   ("Hibiya23 CC      (5.88e-5)", R92_HIBIYA23)]:
    row_s = []
    for K in [1.6, 2.3, 5.7]:
        R_ISM = K * P_DDTA * (TAU_92 / T_GAL)
        t_iso = TAU_92 * math.log(R_ISM / R92)
        t_mix = TAU_92 * (R_ISM / R92 - 1.0)
        row_s.append(f"K={K}: t_iso={t_iso:+5.1f}, t_mix={t_mix:+5.1f} Myr")
    print(f"    {label} | " + " | ".join(row_s))

for K in [1.6, 2.3]:
    R_ISM_K = K * P_DDTA * (TAU_92 / T_GAL)
    assert R_ISM_K < R92_LUG18 and R_ISM_K < R92_HABA21
R_ISM_57 = 5.7 * P_DDTA * (TAU_92 / T_GAL)
assert TAU_92 * (R_ISM_57 / R92_HABA21 - 1.0) < 31.0
assert R_ISM_57 < R92_HIBIYA23

# 1C. Required Galactic effective production ratio P_req(92Nb/92Mo)
# Note: Haba et al. (2021) quotes (3.3 +/- 0.2)e-5 as a 2-sigma uncertainty (1sig = 0.1e-5),
# whereas tau_92 = 50.1 +/- 3.5 Myr is a 1-sigma uncertainty (+2sig = 57.1 Myr).
# We report consistent (-2sig, +2sig) linear-box and 2-sigma quadrature lower bounds.
print("\n1C. Required Galactic P_req(92Nb/92Mo) across independent s/explosive SLR timescales:")
P_req_table = []
for name, K, mode, t in [
    ("Free-decay K=1.6, t_iso=10 Myr", 1.6, "free", 10.0),
    ("Free-decay K=2.3, t_iso=12 Myr", 2.3, "free", 12.0),
    ("Mixing     K=1.6, t_mix=12 Myr", 1.6, "mix",  12.0),
    ("Mixing     K=2.3, t_mix=14 Myr", 2.3, "mix",  14.0),
    ("Mixing     K=5.7, t_mix=38 Myr", 5.7, "mix",  38.0),
    ("Zero-delay K=5.7, t=0 Myr     ", 5.7, "free",  0.0),
]:
    fac = (K * TAU_92 / T_GAL) * (math.exp(-t / TAU_92) if mode == "free" else 1.0 / (1.0 + t / TAU_92))
    fac_2s = (K * TAU_92_2SIG_HI / T_GAL) * (math.exp(-t / TAU_92_2SIG_HI) if mode == "free" else 1.0 / (1.0 + t / TAU_92_2SIG_HI))
    # Analytical 1-sigma relative error of P_nc = R92 / fac wrt R92 (1sig=0.1e-5) and tau_92 (1sig=3.5 Myr)
    dfac_dtau_rel = (1.0 / TAU_92) + (t / (TAU_92 ** 2) if mode == "free" else t / (TAU_92 * (TAU_92 + t)))
    sig_rel_1s = math.hypot(0.1e-5 / R92_HABA21, dfac_dtau_rel * TAU_92_SIG)
    P_nc = R92_HABA21 / fac
    P_nc_2sig_box = R92_HABA21_LO / fac_2s
    P_nc_2sig_quad = P_nc * (1.0 - 2.0 * sig_rel_1s)
    P_cc = R92_HIBIYA23 / fac
    P_req_table.append((name, P_nc, P_nc_2sig_box, P_nc_2sig_quad, P_cc))
    print(f"    {name}: P_req(NC)={P_nc:.2e} (2sig box {P_nc_2sig_box:.2e}, quad {P_nc_2sig_quad:.2e}) | P_req(CC)={P_cc:.2e}")

P_req_zero_delay_min = P_req_table[-1][2]  # 8.10e-4 consistent (-2sig, +2sig) box; quad 8.33e-4


# ==============================================================================
# PART 2: SITE AUDITS — FRIEDLAND+26, KO+22, EICHLER+18, GORIELY+02
# ==============================================================================
print("\n" + "=" * 80)
print("PART 2: SITE AUDITS — FRIEDLAND+26, KO+22, EICHLER+18, AND GORIELY+02")
print("=" * 80)

# 2A. Exact vector-extracted f_{A,Z} from Friedland et al. (2026, arXiv:2607.15392) FigureS6b.pdf & FigureS8b.pdf
FCO_MODELS = [
    ("20Msun dr=20km", 7.0780e4, 2.8449e5, 7.3694e5, 2.9194e4, 4.5331e4, 3.5002e4, 7.5308e4, 5.2979e3, 2.2257e3),
    ("20Msun dr=10km", 7.3493e4, 3.0282e5, 9.1143e5, 4.3615e4, 7.3686e4, 6.1106e4, 1.4735e5, 1.3485e4, 3.8762e3),
    ("20Msun dr=5km ", 7.7007e4, 3.2783e5, 1.2616e6, 8.6659e4, 1.6660e5, 1.6043e5, 4.6497e5, 7.0810e4, 1.2421e4),
    ("20Msun dr=1km ", 7.0011e4, 2.9447e5, 1.3430e6, 1.1728e5, 2.5716e5, 2.7517e5, 9.7592e5, 2.3834e5, 2.9826e4),
    ("18.6Msun unmix", 7.8579e4, 2.3057e5, 2.8132e5, 3.0564e3, 2.6593e3, 1.4828e3, 1.6312e3, 3.6862e1, 3.1448e2),
    ("18.6Msun 1km  ", 1.2785e5, 4.4419e5, 1.3691e6, 5.3276e4, 8.5296e4, 6.4567e4, 1.7675e5, 1.9524e4, 3.0248e4),
]
print("2A. Exact 84Sr-98Ru vise and true P(92Nb/92Mo) in Friedland et al. (2026, arXiv:2607.15392):")
for name, f74, f78, f84, f92, f94, f96, f98, f102, fnb in FCO_MODELS:
    sr_mo = f84 / f92
    ru_mo = f98 / f92
    P_nb  = 3.0e-3 * fnb / f92
    cap_all = 100.0 / max(sr_mo, ru_mo)
    cap_no84 = 100.0 / max(ru_mo, f78/f92, f74/f92, f102/f92)
    print(f"    {name}: Sr84/Mo92={sr_mo:5.2f}, Ru98/Mo92={ru_mo:4.2f}, max_92Mo(all)={cap_all:4.1f}%, max_92Mo(no84Sr)={cap_no84:4.1f}%, P(92Nb/92Mo)={P_nb:.2e}")
    if name.strip() == "20Msun dr=1km":
        assert abs(sr_mo - 11.451) < 0.02
        assert abs(ru_mo - 8.321) < 0.02
        assert abs(P_nb - 7.629e-4) < 1e-6
        assert P_nb < P_req_zero_delay_min

# 2B. CCSN nu-process 92Nb capped by 138La non-overproduction (Ko et al. 2022, arXiv:2203.13365 Table inte_mass)
KO22_MODELS = [
    ("FD EQ NH HKC18", 4.903e-12, 3.395e-11), ("FD EQ IH HKC18", 4.760e-12, 3.267e-11),
    ("FD EQ NH KCK19", 4.551e-12, 3.760e-11), ("FD EQ IH KCK19", 4.226e-12, 3.436e-11),
    ("FD EQ Sh NH",    4.973e-12, 4.164e-11), ("FD EQ Sh IH",    4.271e-12, 3.485e-11),
    ("SI EQ IH KCK19", 15.07e-12, 13.58e-11), ("SI NEQ NH KCK19",16.44e-12, 15.19e-11),
    ("SI NEQ IH KCK19",12.29e-12, 11.31e-11), ("FD NEQ NH KCK19",25.44e-12, 23.14e-11),
    ("FD NEQ IH KCK19",26.15e-12, 23.94e-11), ("SI NEQ NH HKC18",17.92e-12, 14.29e-11),
    ("SI NEQ IH HKC18",13.59e-12, 10.41e-11), ("FD NEQ NH HKC18",27.56e-12, 22.62e-11),
    ("FD NEQ IH HKC18",27.83e-12, 22.94e-11),
]
N_138La_over_N_92Mo_sol = (X_SOL_L09["La138"] / 138.0) / (X_SOL_L09["Mo92"] / 92.0)
p_nu_vals = []
for mname, m92, m138 in KO22_MODELS:
    n_ratio = (m92 / 92.0) / (m138 / 138.0)
    p_nu_vals.append(n_ratio * N_138La_over_N_92Mo_sol)
print(f"\n2B. CCSN nu-process 92Nb ceiling from solar 138La (Ko et al. 2022, 15 SN1987A-type models):")
print(f"    N_sol(138La)/N_sol(92Mo) = {N_138La_over_N_92Mo_sol:.3e}")
print(f"    N(92Nb)/N(138La) range = [{min(p/N_138La_over_N_92Mo_sol for p in p_nu_vals):.3f}, {max(p/N_138La_over_N_92Mo_sol for p in p_nu_vals):.3f}]")
print(f"    Max effective P_nu(92Nb/92Mo) at <=100% solar 138La = [{min(p_nu_vals):.2e}, {max(p_nu_vals):.2e}] (<= {100*max(p_nu_vals)/3.09e-3:.1f}% of K=2.3 required P_req)")
assert max(p_nu_vals) < 2.2e-4

# 2C. Eichler et al. (2018, arXiv:1708.08393) exact decay chains from printed Appendix B tables (T9=0.01 freeze-out masses in Msun)
# Raw undecayed masses for all contributors to our 13 p-nuclei + 92Nb from tab:11.2_yields (M_ej=2.337 Msun) & tab:17.0_yields (M_ej=5.744 Msun)
EICH11_RAW = {
    (74,"Se"):1.070e-6, (74,"Br"):1.020e-7, (74,"Kr"):3.810e-8, (74,"As"):1.420e-8,
    (78,"Kr"):2.930e-7, (78,"Rb"):1.160e-8, (78,"Sr"):2.140e-12,
    (84,"Sr"):1.420e-7, (84,"Y"):7.390e-11, (84,"Zr"):4.760e-9, (84,"Rb"):5.680e-9,
    (92,"Mo"):1.480e-7, (92,"Tc"):2.640e-9, (92,"Ru"):2.810e-10, (92,"Nb"):9.830e-9,
    (94,"Mo"):9.040e-9, (94,"Tc"):1.890e-8, (94,"Ru"):4.030e-8, (94,"Rh"):3.390e-14, (94,"Nb"):8.390e-10,
    (96,"Ru"):1.720e-7, (96,"Rh"):3.450e-8, (96,"Pd"):2.370e-10, (96,"Cd"):1.200e-12,
    (98,"Ru"):4.070e-8, (98,"Rh"):1.090e-9, (98,"Pd"):4.170e-9, (98,"Ag"):5.860e-15, (98,"Tc"):1.110e-9,
    (102,"Pd"):3.150e-8, (102,"Ag"):1.120e-8, (102,"Cd"):1.650e-9, (102,"In"):2.680e-15, (102,"Rh"):2.340e-9,
    (106,"Cd"):2.350e-7, (106,"In"):1.940e-8, (106,"Sn"):1.330e-10,
    (108,"Cd"):1.070e-7, (108,"In"):2.020e-7, (108,"Sn"):3.900e-8, (108,"Sb"):1.100e-14, (108,"Ag"):1.800e-11,
    (112,"Sn"):1.440e-7, (112,"Sb"):8.680e-13, (112,"Te"):7.870e-13, (112,"In"):4.200e-9,
    (114,"Sn"):6.570e-8, (114,"Sb"):6.580e-10, (114,"Te"):1.940e-9, (114,"In"):2.400e-11,
}
EICH17_RAW = {
    (74,"Se"):1.640e-6, (74,"Br"):2.540e-9, (74,"Kr"):1.590e-9, (74,"As"):9.920e-9,
    (78,"Kr"):4.060e-7, (78,"Rb"):4.740e-11, (78,"Sr"):2.300e-12, (78,"Zr"):4.870e-13, (78,"Nb"):1.440e-14,
    (84,"Sr"):2.720e-7, (84,"Y"):5.520e-14, (84,"Zr"):3.150e-12, (84,"Rb"):1.140e-8,
    (92,"Mo"):4.320e-7, (92,"Tc"):9.000e-12, (92,"Ru"):3.340e-14, (92,"Nb"):1.140e-8,
    (94,"Mo"):2.800e-8, (94,"Tc"):1.590e-10, (94,"Ru"):3.160e-10, (94,"Nb"):1.230e-9,
    (96,"Ru"):2.220e-9, (96,"Rh"):5.540e-14, (96,"Pd"):8.180e-15, (96,"Cd"):1.040e-12,
    (98,"Ru"):1.360e-11, (98,"Rh"):1.070e-15, (98,"Pd"):4.360e-15, (98,"Ag"):2.230e-12,
    (98,"Cd"):4.580e-12, (98,"In"):4.080e-12, (98,"Tc"):9.960e-13,
}

def decay_eichler(raw, M_ej):
    g = lambda A, el: raw.get((A, el), 0.0)
    dec = {
        "Se74":  g(74,"Se") + g(74,"Br") + g(74,"Kr") + 0.34 * g(74,"As"),
        "Kr78":  g(78,"Kr") + g(78,"Rb") + g(78,"Sr") + g(78,"Y") + g(78,"Zr") + g(78,"Nb"),
        "Sr84":  g(84,"Sr") + g(84,"Y")  + g(84,"Zr") + 0.039 * g(84,"Rb"),
        "Mo92":  g(92,"Mo") + g(92,"Tc") + g(92,"Ru"),  # 92Nb -> 92Zr (100% EC)
        "Mo94":  g(94,"Mo") + g(94,"Tc") + g(94,"Ru") + g(94,"Rh") + g(94,"Nb"),
        "Ru96":  g(96,"Ru") + g(96,"Rh") + g(96,"Pd") + g(96,"Cd"),  # 96Tc -> 96Mo (100% EC)
        "Ru98":  g(98,"Ru") + g(98,"Rh") + g(98,"Pd") + g(98,"Ag") + g(98,"Cd") + g(98,"In") + g(98,"Tc"),
        "Pd102": g(102,"Pd") + g(102,"Ag") + g(102,"Cd") + g(102,"In") + 0.22 * g(102,"Rh"),
        "Cd106": g(106,"Cd") + g(106,"In") + g(106,"Sn"),
        "Cd108": g(108,"Cd") + g(108,"In") + g(108,"Sn") + g(108,"Sb") + 0.9715 * g(108,"Ag"),
        "Sn112": g(112,"Sn") + g(112,"Sb") + g(112,"Te") + 0.44 * g(112,"In"),
        "Sn114": g(114,"Sn") + g(114,"Sb") + g(114,"Te") + 0.995 * g(114,"In"),
        "Sm144": 0.0,
    }
    ov = {k: (v / M_ej) / X_SOL_L09[k] for k, v in dec.items()}
    P_nb92 = g(92, "Nb") / dec["Mo92"]
    return dec, ov, P_nb92

e11_dec, e11_ov, P_nb_e11 = decay_eichler(EICH11_RAW, 2.337)
e17_dec, e17_ov, P_nb_e17 = decay_eichler(EICH17_RAW, 5.744)
print("\n2C. Eichler et al. (2018, arXiv:1708.08393) 2D CCSN decayed yields (Appendix B tables, L09 normalization):")
print(f"    11.2 Msun (M_ej=2.337 Msun): Mo92={e11_ov['Mo92']:.2f}, Mo94={e11_ov['Mo94']:.2f}, Ru96={e11_ov['Ru96']:.2f}, Ru98={e11_ov['Ru98']:.2f}")
print(f"      Ratios to Mo92: Se74={e11_ov['Se74']/e11_ov['Mo92']:.2f}, Sr84={e11_ov['Sr84']/e11_ov['Mo92']:.2f}, Ru96={e11_ov['Ru96']/e11_ov['Mo92']:.2f}, Cd106={e11_ov['Cd106']/e11_ov['Mo92']:.2f}, Cd108={e11_ov['Cd108']/e11_ov['Mo92']:.2f}")
print(f"      P(92Nb/92Mo) = {P_nb_e11:.4e} (max 92Mo share <= {100*e11_ov['Mo92']/e11_ov['Cd108']:.2f}% incl Cd108; <= {100*e11_ov['Mo92']/e11_ov['Se74']:.1f}% if A<=98)")
print(f"    17.0 Msun (M_ej=5.744 Msun): Mo92={e17_ov['Mo92']:.2f}, Mo94={e17_ov['Mo94']:.2f}, Ru96={e17_ov['Ru96']:.2f}, Ru98={e17_ov['Ru98']:.3f}")
print(f"      Ratios to Mo92: Se74={e17_ov['Se74']/e17_ov['Mo92']:.2f}, Sr84={e17_ov['Sr84']/e17_ov['Mo92']:.2f}, Mo94={e17_ov['Mo94']/e17_ov['Mo92']:.3f}, Ru96={e17_ov['Ru96']/e17_ov['Mo92']:.4f}, Ru98={e17_ov['Ru98']/e17_ov['Mo92']:.5f}")
print(f"      P(92Nb/92Mo) = {P_nb_e17:.4e} (max 92Mo share <= {100*e17_ov['Mo92']/e17_ov['Se74']:.1f}% from Se74)")
assert abs(P_nb_e11 - 6.5133e-2) < 1e-4 and abs(P_nb_e17 - 2.6388e-2) < 1e-4
assert e11_ov["Cd108"] / e11_ov["Mo92"] > 54.0 and e17_ov["Mo94"] / e17_ov["Mo92"] < 0.11

# 2D. Goriely et al. (2002, arXiv:astro-ph/0201199) EPS-decoded Fig. 2a (solar seeds) & Fig. 2b (100x s-process seeds)
G02_SOL_D = {
    "Se74":615.271, "Kr78":7007.646, "Sr84":185.585, "Mo92":49.715, "Mo94":94.359,
    "Ru96":246.736, "Ru98":12.852, "Pd102":12.550, "Cd106":13.800, "Cd108":19.937,
    "Sn112":2.590, "Sn114":0.646, "Sm144":29.845,
}
G02_100S_D = {
    "Se74":1087.535, "Kr78":12534.379, "Sr84":2777.055, "Mo92":2981.993, "Mo94":7348.300,
    "Ru96":22155.412, "Ru98":1480.604, "Pd102":1049.499, "Cd106":1062.028, "Cd108":1571.113,
    "Sn112":232.522, "Sn114":53.383, "Sm144":1855.065,
}
G02_100S_HEAVY_MAX = 14282.144  # 190Pt (highest non-basis p-nuclide in Panel b)
G02_100S_NONP_MAX  = 11535.25   # A=47 (47Ti, highest open-square non-p nuclide in Panel b)
G02_SOL_NONP_MAX   = 7890.58    # A=47 (47Ti, highest open-square non-p nuclide in Panel a)
print("\n2D. Goriely et al. (2002, astro-ph/0201199) EPS-decoded He-detonation overproductions (Dl131_f2.eps, <=0.0042 dex):")
print(f"    Panel (a) solar seeds: Mo92={G02_SOL_D['Mo92']:.1f}, Mo94={G02_SOL_D['Mo94']:.1f}, Ru96={G02_SOL_D['Ru96']:.1f}, Ru98={G02_SOL_D['Ru98']:.1f}; Kr78/Mo92={G02_SOL_D['Kr78']/G02_SOL_D['Mo92']:.1f}, 47Ti/Mo92={G02_SOL_NONP_MAX/G02_SOL_D['Mo92']:.1f} (max 92Mo<={100*G02_SOL_D['Mo92']/G02_SOL_D['Kr78']:.2f}%)")
print(f"    Panel (b) 100x s-seeds: Mo92={G02_100S_D['Mo92']:.1f}, Mo94={G02_100S_D['Mo94']:.1f}, Ru96={G02_100S_D['Ru96']:.1f}, Ru98={G02_100S_D['Ru98']:.1f}; Mo92/Sr84={G02_100S_D['Mo92']/G02_100S_D['Sr84']:.3f}, Mo94/Sr84={G02_100S_D['Mo94']/G02_100S_D['Sr84']:.3f}, Ru96/Sr84={G02_100S_D['Ru96']/G02_100S_D['Sr84']:.3f}")
print(f"      Global ceiling check (Panel b): Ru96={G02_100S_D['Ru96']:.1f} > 190Pt={G02_100S_HEAVY_MAX:.1f} > Kr78={G02_100S_D['Kr78']:.1f} > 47Ti={G02_100S_NONP_MAX:.1f} (92Nb untabulated)")
assert G02_100S_D["Ru96"] > G02_100S_HEAVY_MAX > G02_100S_D["Kr78"] > G02_100S_NONP_MAX


# ==============================================================================
# PART 3: COUPLED-CHRONOMETER & MOMENT-SPACE LP THEOREMS FOR nu-r PROCESS
# ==============================================================================
print("\n" + "=" * 80)
print("PART 3: COUPLED-CHRONOMETER & MOMENT-SPACE LP BOUNDS FOR nu-r PROCESS")
print("=" * 80)

PHI_129_OBS = R129_ESS / (F_R127 * P129_NOM)
DLAM_129_92 = LAM_129 - LAM_92

print(f"3A. Exact Arbitrary-History Support Bound (lam129 - lam92 = {DLAM_129_92:.6f} Myr^-1):")
for dt0 in [80.0, 100.0, 120.0, 150.0, 175.0]:
    ub_nc = (R92_HABA21 / R129_ESS) * (F_R127 * P129_NOM) * math.exp(-DLAM_129_92 * dt0)
    ub_cc = (R92_HIBIYA23 / R129_ESS) * (F_R127 * P129_NOM) * math.exp(-DLAM_129_92 * dt0)
    print(f"    dt0 >= {dt0:5.1f} Myr: f_nur * P_nur <= {ub_nc:.4f} (NC), {ub_cc:.4f} (CC)")
ub_dt100 = (R92_HABA21 / R129_ESS) * (F_R127 * P129_NOM) * math.exp(-DLAM_129_92 * 100.0)
assert abs(ub_dt100 - 0.02764) < 1e-4

exp_lc = (LAM_92 - LAM_238) / (LAM_244 - LAM_238)
phi244_238_lug = R244_ESS / P244_LUG
phi92_238_min = phi244_238_lug ** exp_lc
phi238_unif = (1.0 - math.exp(-LAM_238 * T_GAL)) / (LAM_238 * T_GAL)
phi238_absmin = math.exp(-LAM_238 * T_GAL_MAX)
fp_lc_unif = R92_HABA21 / (phi92_238_min * phi238_unif)
fp_lc_abs  = R92_HABA21 / (phi92_238_min * phi238_absmin)
print(f"\n3B. Exact History-Free Log-Convexity Bound (Lugaro22 P244=0.19, exp={exp_lc:.4f}):")
print(f"    Uniform 238U (T=8.5 Gyr): Phi92 >= {phi92_238_min*phi238_unif:.4e} => f_nur*P_nur <= {fp_lc_unif:.4f} (NC)")
print(f"    Absolute min (t<=9.2 Gyr): Phi92 >= {phi92_238_min*phi238_absmin:.4e} => f_nur*P_nur <= {fp_lc_abs:.4f} (NC)")
assert fp_lc_unif < 0.13 and fp_lc_abs < 0.30

def solve_moment_lp(dt0, Tmax, r244, u_rng=None):
    t_grid = np.unique(np.concatenate([
        np.linspace(dt0, min(Tmax, dt0 + 500.0), 1001),
        np.linspace(min(Tmax, dt0 + 500.0), Tmax, 851),
    ]))
    c = np.exp(-LAM_92 * t_grid)
    A_eq = [np.ones_like(t_grid), np.exp(-LAM_129 * t_grid)]
    b_eq = [1.0, PHI_129_OBS]
    if r244 is not None:
        A_eq.append(np.exp(-LAM_244 * t_grid) - r244 * np.exp(-LAM_238 * t_grid))
        b_eq.append(0.0)
    A_ub, b_ub = None, None
    if u_rng is not None:
        r_lo, r_hi = u_rng
        A_ub = np.array([
            -(np.exp(-LAM_235 * t_grid) - r_lo * np.exp(-LAM_238 * t_grid)),
             (np.exp(-LAM_235 * t_grid) - r_hi * np.exp(-LAM_238 * t_grid)),
        ])
        b_ub = np.array([0.0, 0.0])
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                  bounds=(0, None), method="highs")
    assert res.success, f"Moment LP failed: {res.message}"
    return float(res.fun)

print("\n3C. Exact Moment-Space LP over ALL nonnegative measures dmu(t) >= 0 on [dt0, 8500 Myr]:")
u_band = (U235_238_ESS / 1.9, U235_238_ESS / 1.1)
for label, dt0, r244, ur in [
    ("dt0=0 Myr,   129I + 244Pu(P=0.19)          ", 0.0,   R244_ESS/P244_LUG, None),
    ("dt0=0 Myr,   129I + 244Pu(P=0.19) + 235U/238U", 0.0, R244_ESS/P244_LUG, u_band),
    ("dt0=10 Myr,  129I + 244Pu(P=0.19) + 235U/238U", 10.0,R244_ESS/P244_LUG, u_band),
    ("dt0=0 Myr,   129I + 244Pu(P=0.53) + 235U/238U", 0.0, R244_ESS/P244_C21, u_band),
    ("dt0=80 Myr,  129I + 244Pu(P=0.53) + 235U/238U", 80.0,R244_ESS/P244_C21, u_band),
    ("dt0=100 Myr, 129I ONLY (any 244Pu)         ", 100.0, None,              None),
]:
    p92_min = solve_moment_lp(dt0, T_GAL, r244, ur)
    print(f"    {label}: Phi92_min={p92_min:.4e} => f_nur*P_nur <= {R92_HABA21/p92_min:.4f} (NC), {R92_HIBIYA23/p92_min:.4f} (CC)")
p92_uncons = solve_moment_lp(0.0, T_GAL, R244_ESS / P244_LUG, u_band)
assert R92_HABA21 / p92_uncons < 0.045

fp_max_c21, fp_min_c21, fp_max_c21_cc = 0.0, 1e9, 0.0
for K in [1.6, 2.3, 5.7]:
    for delta in [1.0, 10.0, 50.0, 100.0, 200.0, 300.0]:
        for P129_v in [1.0, 1.28, 1.6]:
            phi129_v = R129_ESS / (F_R127 * P129_v)
            rhs = K * (delta / T_GAL) / (1.0 - math.exp(-delta / TAU_129))
            dt_r = TAU_129 * math.log(rhs / phi129_v)
            phi92 = K * (delta / T_GAL) * math.exp(-dt_r / TAU_92) / (1.0 - math.exp(-delta / TAU_92))
            fp_nc = R92_HABA21 / phi92
            fp_cc = R92_HIBIYA23 / phi92
            fp_max_c21 = max(fp_max_c21, fp_nc)
            fp_min_c21 = min(fp_min_c21, fp_nc)
            fp_max_c21_cc = max(fp_max_c21_cc, fp_cc)
print(f"\n3D. Cote (2019, 2021) Periodic/Discrete-Event GCE Sweep (K in [1.6,5.7], delta in [1,300] Myr, P129 in [1.0,1.6]):")
print(f"    NC bound: f_nur * P_nur <= {fp_max_c21:.4f} (worst-case), down to {fp_min_c21:.4f} (tightest)")
print(f"    CC bound: f_nur * P_nur <= {fp_max_c21_cc:.4f} (worst-case)")
assert fp_max_c21 < 0.021 and fp_max_c21_cc < 0.037

print("\n3E. Decoupled nu-r process minimal delay dt_nur (matching NC 92Nb/92Mo = 3.3e-5):")
for f_nur, P_nur in [(0.50, 0.5), (0.50, 1.0), (0.75, 0.5), (0.75, 1.0), (1.00, 1.0)]:
    dts = [TAU_92 * math.log(f_nur * K * P_nur * (TAU_92 / T_GAL) / R92_HABA21) for K in [1.6, 2.3, 5.7]]
    print(f"    f_nur={f_nur:.2f}, P_nur={P_nur:.1f}: dt_nur = [{dts[0]:.1f}, {dts[1]:.1f}, {dts[2]:.1f}] Myr (K=1.6, 2.3, 5.7)")


# ==============================================================================
# PART 4: GLOBAL MULTI-SITE LP POLYTOPE (ENSEMBLES I, II, III) & FARKAS DUALS
# ==============================================================================
print("\n" + "=" * 80)
print("PART 4: MULTI-SITE MINIMAX LPs, EXACT BFMC HYPERBOX & FARKAS CERTIFICATES")
print("=" * 80)

ISOS = ["Se74", "Kr78", "Sr84", "Mo92", "Mo94", "Ru96", "Ru98", "Pd102", "Cd106", "Cd108", "Sn112", "Sn114", "Sm144"]
TARGET_IDX = [ISOS.index(x) for x in ["Mo92", "Mo94", "Ru96", "Ru98"]]
ALL_IDX = list(range(len(ISOS)))
NO_SR84_IDX = [i for i, x in enumerate(ISOS) if x != "Sr84"]

def vec(d):
    return np.array([d.get(k, 0.0) for k in ISOS], dtype=float)

# 1-2. Travaglio et al. (2018, 1801.01929) Table 3 KEPLER xi45 GCE & NuGrid GCE + Rauscher et al. (2016) MC bounds
KEP_GCE = vec({k: v / X_SOL_L09[k] for k, v in {
    "Se74":4.694e-10,"Kr78":8.208e-11,"Sr84":1.274e-10,"Mo92":4.817e-11,"Mo94":3.178e-11,
    "Ru96":1.331e-11,"Ru98":5.248e-12,"Pd102":3.486e-12,"Cd106":5.140e-12,"Cd108":4.217e-12,
    "Sn112":1.060e-11,"Sn114":7.014e-12,"Sm144":4.448e-12}.items()})
NUG_GCE = vec({k: v / X_SOL_L09[k] for k, v in {
    "Se74":1.883e-9,"Kr78":3.276e-10,"Sr84":1.338e-10,"Mo92":2.306e-11,"Mo94":1.534e-11,
    "Ru96":6.775e-12,"Ru98":2.718e-12,"Pd102":2.202e-12,"Cd106":3.529e-12,"Cd108":2.273e-12,
    "Sn112":6.013e-12,"Sn114":3.903e-12,"Sm144":5.222e-12}.items()})
# Rauscher et al. (2016, 1606.05671) Table 2 exact 15/25 Msun KEPLER 90% MC factors on Sr84 & Mo/Ru targets
# and conservative outer bounds (0.65/0.70--1.40) on non-target nuclides
r16_dn = vec({"Se74":0.65,"Kr78":0.65,"Sr84":0.652,"Mo92":0.819,"Mo94":0.831,"Ru96":0.753,"Ru98":0.886,
              "Pd102":0.70,"Cd106":0.70,"Cd108":0.70,"Sn112":0.70,"Sn114":0.70,"Sm144":0.70})
r16_up = vec({"Se74":1.40,"Kr78":1.40,"Sr84":1.386,"Mo92":1.891,"Mo94":1.084,"Ru96":1.823,"Ru98":1.437,
              "Pd102":1.40,"Cd106":1.40,"Cd108":1.40,"Sn112":1.40,"Sn114":1.40,"Sm144":1.40})

# 3-4. Travaglio et al. (2018, 1801.01929) Table 2 NuGrid 15 Msun alpha-rich freeze-out (Z=0.02 & Z=0.01)
NUG15d_Z02 = vec({k: v / X_SOL_L09[k] for k, v in {
    "Se74":6.317e-5,"Kr78":2.331e-6,"Sr84":1.291e-6,"Mo92":1.849e-6,"Mo94":2.150e-8,
    "Ru96":3.263e-9,"Ru98":1.191e-9,"Pd102":5.976e-10,"Cd106":1.034e-9,"Cd108":9.370e-10,
    "Sn112":2.559e-9,"Sn114":1.425e-9,"Sm144":1.038e-9}.items()})
NUG15d_Z01 = vec({k: v / X_SOL_L09[k] for k, v in {
    "Se74":1.249e-4,"Kr78":4.761e-6,"Sr84":3.055e-6,"Mo92":4.088e-6,"Mo94":3.238e-8,
    "Ru96":1.783e-9,"Ru98":6.130e-10,"Pd102":3.999e-10,"Cd106":6.582e-10,"Cd108":4.009e-10,
    "Sn112":1.072e-9,"Sn114":6.550e-10,"Sm144":6.124e-10}.items()})

# 5-7. Martinet, Goriely & Choplin (July 2026, arXiv:2607.09208) Table 2 exact BFMC [lo, hi]
# NOTE: Table 2 reports ONLY BFMC [min, max] limits (no nominal table column); our nominal
# vectors M25z14_nom, M25z01S4_nom, W7_nom are explicitly the geometric means sqrt(lo * hi).
# For M25z01S4, Fig. 5 additionally plots unperturbed Model A (M25z01S4_modA), verified below.
M25z14_lo = vec({"Se74":175.0,"Kr78":24.3,"Sr84":81.9,"Mo92":2.1,"Mo94":3.0,"Ru96":1.3,"Ru98":6.7,
                 "Pd102":12.5,"Cd106":17.0,"Cd108":10.4,"Sn112":6.4,"Sn114":10.6,"Sm144":52.8})
M25z14_hi = vec({"Se74":530.0,"Kr78":151.0,"Sr84":205.0,"Mo92":4.6,"Mo94":4.8,"Ru96":7.0,"Ru98":19.5,
                 "Pd102":114.0,"Cd106":77.3,"Cd108":50.6,"Sn112":46.3,"Sn114":58.2,"Sm144":106.0})
M25z14_nom = np.sqrt(M25z14_lo * M25z14_hi)

M25z01S4_lo = vec({"Se74":84.3,"Kr78":55.2,"Sr84":208.0,"Mo92":20.3,"Mo94":20.6,"Ru96":9.1,"Ru98":62.3,
                   "Pd102":88.5,"Cd106":74.1,"Cd108":83.5,"Sn112":24.1,"Sn114":71.9,"Sm144":3.5})
M25z01S4_hi = vec({"Se74":167.0,"Kr78":114.0,"Sr84":335.0,"Mo92":36.8,"Mo94":38.6,"Ru96":41.0,"Ru98":162.0,
                   "Pd102":572.0,"Cd106":326.0,"Cd108":353.0,"Sn112":188.0,"Sn114":341.0,"Sm144":7.3})
M25z01S4_nom = np.sqrt(M25z01S4_lo * M25z01S4_hi)
M25z01S4_modA = vec({"Se74":110.96,"Kr78":78.28,"Sr84":278.92,"Mo92":27.49,"Mo94":32.39,"Ru96":26.59,"Ru98":104.97,
                     "Pd102":270.94,"Cd106":135.95,"Cd108":205.95,"Sn112":87.27,"Sn114":152.96,"Sm144":5.42})

W7_lo = vec({"Se74":15.1,"Kr78":4.2,"Sr84":23.2,"Mo92":18.2,"Mo94":8.4,"Ru96":10.8,"Ru98":41.9,
             "Pd102":134.0,"Cd106":157.0,"Cd108":81.0,"Sn112":83.2,"Sn114":147.0,"Sm144":282.0})
W7_hi = vec({"Se74":55.6,"Kr78":24.0,"Sr84":84.0,"Mo92":37.4,"Mo94":21.8,"Ru96":69.3,"Ru98":183.0,
             "Pd102":1170.0,"Cd106":896.0,"Cd108":588.0,"Sn112":637.0,"Sn114":847.0,"Sm144":642.0})
W7_nom = np.sqrt(W7_lo * W7_hi)

# 8. Travaglio et al. (2015, 1411.2399) Table 3 SN Ia DDT-a GCE + Nishimura et al. (2018, 1711.09098) Table 1
DDTa_nom = vec({"Se74":0.41,"Kr78":0.23,"Sr84":1.93,"Mo92":0.37,"Mo94":0.06,"Ru96":0.55,"Ru98":0.71,
                "Pd102":1.84,"Cd106":2.02,"Cd108":0.74,"Sn112":1.35,"Sn114":0.69,"Sm144":1.66})
nish_dn = vec({"Se74":0.988,"Kr78":0.974,"Sr84":0.986,"Mo92":0.978,"Mo94":0.967,"Ru96":0.976,"Ru98":0.978,
               "Pd102":0.970,"Cd106":0.975,"Cd108":0.974,"Sn112":0.963,"Sn114":0.969,"Sm144":0.974})
nish_up = vec({"Se74":1.020,"Kr78":1.018,"Sr84":1.022,"Mo92":1.034,"Mo94":1.041,"Ru96":1.034,"Ru98":1.030,
               "Pd102":1.044,"Cd106":1.034,"Cd108":1.035,"Sn112":1.030,"Sn114":1.040,"Sm144":1.032})

# 9-14. Friedland et al. (2026, 2607.15392) & (2025/2026, 2508.02055) nu-p models (vector-decoded)
FCO20_1km  = vec({"Se74":7.0011e4,"Kr78":2.9447e5,"Sr84":1.3430e6,"Mo92":1.1728e5,"Mo94":2.5716e5,
                  "Ru96":2.7517e5,"Ru98":9.7592e5,"Pd102":2.3834e5,"Cd106":9.7411e3,"Sn112":4.0220e0})
FCO20_5km  = vec({"Se74":7.7007e4,"Kr78":3.2783e5,"Sr84":1.2616e6,"Mo92":8.6659e4,"Mo94":1.6660e5,
                  "Ru96":1.6043e5,"Ru98":4.6497e5,"Pd102":7.0810e4,"Cd106":1.7046e3,"Sn112":3.5855e-1})
FCO20_10km = vec({"Se74":7.3493e4,"Kr78":3.0282e5,"Sr84":9.1143e5,"Mo92":4.3615e4,"Mo94":7.3686e4,
                  "Ru96":6.1106e4,"Ru98":1.4735e5,"Pd102":1.3485e4,"Cd106":1.8966e2,"Sn112":2.0482e-2})
FCO20_20km = vec({"Se74":7.0780e4,"Kr78":2.8449e5,"Sr84":7.3694e5,"Mo92":2.9194e4,"Mo94":4.5331e4,
                  "Ru96":3.5002e4,"Ru98":7.5308e4,"Pd102":5.2979e3,"Cd106":5.7242e1,"Sn112":4.5340e-3})
FCO186_1km = vec({"Se74":1.2785e5,"Kr78":4.4419e5,"Sr84":1.3691e6,"Mo92":5.3276e4,"Mo94":8.5296e4,
                  "Ru96":6.4567e4,"Ru98":1.7675e5,"Pd102":1.9524e4,"Cd106":2.6190e2,"Sn112":2.1350e-2})
GR18_nup   = vec({"Se74":1.1797e5,"Kr78":5.4941e5,"Sr84":2.1984e6,"Mo92":2.1397e5,"Mo94":3.6540e5,
                  "Ru96":4.7759e5,"Ru98":1.0876e6,"Pd102":2.1093e5,"Cd106":7.4493e3,"Sn112":4.4453e0})

# 15-16. Xiong et al. (2020, 2006.11414) s27 & Sasaki et al. (2022, 2106.01679) HN100
X20_s27 = vec({k: v / X_SOL_L09[k] for k, v in {
    "Se74":4.34e-7,"Kr78":6.14e-7,"Sr84":2.34e-6,"Mo92":7.83e-8,"Ru96":2.24e-8}.items()})
HN_nup  = vec({k: v / X_SOL_L09[k] for k, v in {
    "Mo92":2.0e-7,"Mo94":1.5e-7,"Ru96":1.6e-7,"Ru98":2.9e-7}.items()})

# 17-18. Xiong et al. (2024, 2305.11050) nu-r process Case I & 80/20 Case I+II (vector-decoded)
NuR_I    = vec({"Se74":8.024e3,"Kr78":4.354e4,"Sr84":2.307e5,"Mo92":1.823e5,"Mo94":9.504e4,
                "Ru96":4.457e4,"Ru98":1.008e5,"Pd102":5.881e4,"Cd106":7.376e3,"Cd108":9.348e3,
                "Sn112":1.097e3,"Sn114":1.009e3,"Sm144":4.659e-2})
NuR_I_II = vec({"Se74":9.668e3,"Kr78":4.725e4,"Sr84":2.415e5,"Mo92":1.861e5,"Mo94":1.056e5,
                "Ru96":5.624e4,"Ru98":1.684e5,"Pd102":1.649e5,"Cd106":5.244e4,"Cd108":1.766e5,
                "Sn112":4.817e4,"Sn114":1.019e5,"Sm144":2.040e3})

# 19-20. Eichler et al. (2018, 1708.08393) 2D CCSN 11.2 & 17.0 Msun (computed from raw Appendix B above)
Eichler_11p2 = vec(e11_ov)
Eichler_17p0 = vec(e17_ov)
Eichler_11p2_A98 = vec({k: e11_ov[k] for k in ["Se74","Kr78","Sr84","Mo92","Mo94","Ru96","Ru98"]})

# 21-22. Goriely et al. (2002, astro-ph/0201199) sub-Ch He-detonation (solar seeds & 100x s-process seeds)
Goriely02_sol  = vec(G02_SOL_D)
Goriely02_100s = vec(G02_100S_D)

# Master dataset: (name, group, nom, lo, hi, is_vector_extracted)
SITES = [
    ("KEPLER_xi45",    "gamma",  KEP_GCE,          KEP_GCE*r16_dn,    KEP_GCE*r16_up,    False), # 0
    ("NuGrid_GCE",     "gamma",  NUG_GCE,          NUG_GCE*r16_dn,    NUG_GCE*r16_up,    False), # 1
    ("M25z14",         "gamma",  M25z14_nom,       M25z14_lo,         M25z14_hi,         False), # 2
    ("M25z01S4",       "rot",    M25z01S4_nom,     M25z01S4_lo,       M25z01S4_hi,       False), # 3
    ("W7",             "snia",   W7_nom,           W7_lo,             W7_hi,             False), # 4
    ("DDT-a",          "snia",   DDTa_nom,         DDTa_nom*nish_dn,  DDTa_nom*nish_up,  False), # 5
    ("NuGrid15d_Z02",  "alpha",  NUG15d_Z02,       NUG15d_Z02*r16_dn, NUG15d_Z02*r16_up, False), # 6
    ("NuGrid15d_Z01",  "alpha",  NUG15d_Z01,       NUG15d_Z01*r16_dn, NUG15d_Z01*r16_up, False), # 7
    ("FCO20_1km",      "nup",    FCO20_1km,        FCO20_1km,         FCO20_1km,         True),  # 8
    ("FCO20_5km",      "nup",    FCO20_5km,        FCO20_5km,         FCO20_5km,         True),  # 9
    ("FCO20_10km",     "nup",    FCO20_10km,       FCO20_10km,        FCO20_10km,        True),  # 10
    ("FCO20_20km",     "nup",    FCO20_20km,       FCO20_20km,        FCO20_20km,        True),  # 11
    ("FCO18.6_1km",    "nup",    FCO186_1km,       FCO186_1km,        FCO186_1km,        True),  # 12
    ("GR18_nup",       "nup",    GR18_nup,         GR18_nup,          GR18_nup,          True),  # 13
    ("Xiong20_s27",    "nup",    X20_s27,          X20_s27,           X20_s27,           False), # 14
    ("HN100",          "nup",    HN_nup,           HN_nup,            HN_nup,            False), # 15
    ("NuR_CaseI",      "nur",    NuR_I,            NuR_I,             NuR_I,             True),  # 16
    ("NuR_80_20",      "nur",    NuR_I_II,         NuR_I_II,          NuR_I_II,          True),  # 17
    ("Eichler_11.2",   "ccsn2d", Eichler_11p2,     Eichler_11p2,      Eichler_11p2,      False), # 18
    ("Eichler_17.0",   "ccsn2d", Eichler_17p0,     Eichler_17p0,      Eichler_17p0,      False), # 19
    ("Goriely02_sol",  "hedet",  Goriely02_sol,    Goriely02_sol,     Goriely02_sol,     True),  # 20
    ("Goriely02_100s", "hedet",  Goriely02_100s,   Goriely02_100s,    Goriely02_100s,    True),  # 21
    ("Eichler_11.2_A98","ccsn2d",Eichler_11p2_A98, Eichler_11p2_A98,  Eichler_11p2_A98,  False), # 22 (sensitivity only)
]

def build_matrices(site_indices, ceil_indices, bfmc=False, vec_perturb=0.0, nom_mode="geom"):
    """
    Build normalized target lower-bound (A_t) and ceiling upper-bound (A_c) matrices.
    For bfmc=True, by the Exact Box-Uncertainty LP Equivalence Theorem, for any w >= 0 and M >= 1:
      exists A in [L, U] s.t. (Aw)_t >= 1 (t in T) and (Aw)_i <= M (i in C)
      <==>  (Uw)_t >= 1 (t in T) and (Lw)_i <= M (i in C).
    We verify the explicit constructive realization A_real in [L, U] inside solve_minimax_lp!
    """
    n_s = len(site_indices)
    A_t = np.zeros((4, n_s))
    A_c = np.zeros((len(ceil_indices), n_s))
    for col, sidx in enumerate(site_indices):
        name, _, nom, lo, hi, is_vec = SITES[sidx]
        if nom_mode == "modA" and name == "M25z01S4":
            v_nom = M25z01S4_modA
        elif nom_mode == "arith" and name in ("M25z14", "M25z01S4", "W7"):
            v_nom = 0.5 * (lo + hi)
        else:
            v_nom = nom
        scale = np.max(v_nom)
        if bfmc:
            v_t = hi[TARGET_IDX].copy()
            v_c = lo[ceil_indices].copy()
        else:
            v_t = v_nom[TARGET_IDX].copy()
            v_c = v_nom[ceil_indices].copy()
        if is_vec and vec_perturb > 0.0:
            # Exact adversarial +/-p box [v*(1-p), v*(1+p)] for every vector-extracted model
            v_t = v_t * (1.0 + vec_perturb)
            v_c = v_c * (1.0 - vec_perturb)
        A_t[:, col] = v_t / scale
        A_c[:, col] = v_c / scale
    return A_t, A_c

def solve_minimax_lp(site_indices, ceil_indices=ALL_IDX, bfmc=False, nur_cap=None,
                     snia_cap=None, vec_perturb=0.0, nom_mode="geom"):
    n_s = len(site_indices)
    A_t, A_c = build_matrices(site_indices, ceil_indices, bfmc=bfmc,
                              vec_perturb=vec_perturb, nom_mode=nom_mode)
    c = np.zeros(n_s + 1); c[-1] = 1.0
    rows_ub, rhs_ub = [], []
    for r in range(4):
        row = np.zeros(n_s + 1); row[:n_s] = -A_t[r, :]
        rows_ub.append(row); rhs_ub.append(-1.0)
    for r in range(len(ceil_indices)):
        row = np.zeros(n_s + 1); row[:n_s] = A_c[r, :]; row[-1] = -1.0
        rows_ub.append(row); rhs_ub.append(0.0)
    if nur_cap is not None:
        row = np.zeros(n_s + 1)
        for col, sidx in enumerate(site_indices):
            if SITES[sidx][1] == "nur":
                row[col] = A_t[0, col]
        row[-1] = -nur_cap
        rows_ub.append(row); rhs_ub.append(0.0)
    if snia_cap is not None:
        row = np.zeros(n_s + 1)
        for col, sidx in enumerate(site_indices):
            if SITES[sidx][1] == "snia":
                row[col] = A_t[0, col]
        row[-1] = -snia_cap
        rows_ub.append(row); rhs_ub.append(0.0)
    res = linprog(c, A_ub=np.array(rows_ub), b_ub=np.array(rhs_ub), bounds=(0, None), method="highs")
    assert res.success, f"LP failed: {res.message}"
    M_s = float(res.x[-1])
    w_n = res.x[:n_s] / M_s
    u = -res.ineqlin.marginals
    u_t = u[:4]
    u_c = u[4:4 + len(ceil_indices)]
    u_extra = u[4 + len(ceil_indices):]

    # Exact strong-duality & Farkas-certificate verification (< 1e-8 / < 1e-9)
    assert abs(float(np.sum(u_t)) - M_s) < 1e-8, "Strong duality mismatch!"
    lhs_cols = u_t @ A_t
    rhs_cols = u_c @ A_c
    idx_ex = 0
    if nur_cap is not None:
        for col, sidx in enumerate(site_indices):
            if SITES[sidx][1] == "nur":
                rhs_cols[col] += u_extra[idx_ex] * A_t[0, col]
        idx_ex += 1
    if snia_cap is not None:
        for col, sidx in enumerate(site_indices):
            if SITES[sidx][1] == "snia":
                rhs_cols[col] += u_extra[idx_ex] * A_t[0, col]
        idx_ex += 1
    assert float(np.max(lhs_cols - rhs_cols)) < 1e-9, "Farkas certificate violated!"

    # Constructive self-consistency proof for BFMC hyperbox: build a single A_real in [L, U] achieving M_s!
    if bfmc and vec_perturb == 0.0:
        A_real = np.zeros((len(ISOS), n_s))
        for col, sidx in enumerate(site_indices):
            _, _, nom, lo, _, _ = SITES[sidx]
            A_real[:, col] = lo / np.max(nom)
        for t_idx in TARGET_IDX:
            g0 = float(A_real[t_idx, :] @ w_n)
            u_row = np.array([SITES[sidx][4][t_idx] / np.max(SITES[sidx][2]) for sidx in site_indices])
            g1 = float(u_row @ w_n)
            if g0 < 1.0 / M_s:
                alpha = (1.0 / M_s - g0) / (g1 - g0)
                assert -1e-9 <= alpha <= 1.0 + 1e-9
                alpha = min(max(alpha, 0.0), 1.0)
                A_real[t_idx, :] = (1.0 - alpha) * A_real[t_idx, :] + alpha * u_row
        y_real = A_real @ w_n
        assert float(np.min(y_real[TARGET_IDX])) >= 1.0 / M_s - 1e-8
        assert float(np.max(y_real[ceil_indices])) <= 1.0 + 1e-8

    ut_n = u_t / np.sum(u_t)
    uc_n = u_c / np.sum(u_t)
    ue_n = u_extra / np.sum(u_t) if len(u_extra) > 0 else np.array([])
    active = [(SITES[site_indices[j]][0], float(w_n[j]*A_t[0,j]), float(w_n[j]*A_t[1,j]),
               float(w_n[j]*A_t[2,j]), float(w_n[j]*A_t[3,j]))
              for j in range(n_s) if w_n[j] > 1e-9]
    return M_s, math.sqrt(M_s), w_n, A_t @ w_n, A_c @ w_n, ut_n, uc_n, ue_n, active

# Ensemble index definitions:
# Ensemble I (Original 18 models across 6 yield classes):
I_nonur_16  = list(range(16))
I_nonur_15c = [i for i in range(16) if i != 15]
I_all_18    = list(range(18))
I_all_17c   = [i for i in range(18) if i != 15]
# Ablation index sets:
A_eich_17c  = I_nonur_15c + [18, 19]
A_eich_18   = I_nonur_16  + [18, 19]
A_ea98_17c  = I_nonur_15c + [22, 19]
A_ea98_18   = I_nonur_16  + [22, 19]
A_g100_16c  = I_nonur_15c + [21]
A_g100_17   = I_nonur_16  + [21]
# Ensemble II (21 models = Base + Eichler 11.2 & 17.0 + Goriely02_sol, excluding ad-hoc 100x s-seeds):
II_nonur_18c = I_nonur_15c + [18, 19, 20]
II_nonur_19  = I_nonur_16  + [18, 19, 20]
II_all_20c   = [i for i in range(21) if i != 15]
II_all_21    = list(range(21))
# Ensemble III (22 models = Ensemble II + Goriely02_100s ad-hoc 100x s-seed He-detonation):
III_nonur_19c = I_nonur_15c + [18, 19, 20, 21]
III_nonur_20  = I_nonur_16  + [18, 19, 20, 21]
III_all_21c   = [i for i in range(22) if i != 15]
III_all_22    = list(range(22))

# 4A. Sensitivity check on Martinet et al. (2026) nominal proxy (geom mean vs Fig. 5 Model A vs arith mean)
print("4A. Martinet et al. (2026) Table 2 nominal proxy audit (geom mean vs Fig. 5 Model A vs arith mean):")
for lbl, si in [("Ens I   15c non-nur", I_nonur_15c), ("Ens I   16  non-nur", I_nonur_16),
                ("Ens II  18c non-nur", II_nonur_18c), ("Ens II  19  non-nur", II_nonur_19),
                ("Ens III 19c non-nur", III_nonur_19c), ("Ens III 20  non-nur", III_nonur_20)]:
    mg, tg, *_ = solve_minimax_lp(si, nom_mode="geom")
    mm, tm, *_ = solve_minimax_lp(si, nom_mode="modA")
    ma, ta, *_ = solve_minimax_lp(si, nom_mode="arith")
    assert abs(mg - mm) < 1e-10, "M25z01S4 Model A altered nominal optimum!"
    assert ma >= mg - 1e-10, "Arithmetic mean unexpectedly lowered M*!"
    print(f"    {lbl:20s}: geom M*={mg:.4f} (tau*={tg:.3f}x) | ModA M*={mm:.4f} (diff=0) | arith M*={ma:.4f} (tau*={ta:.3f}x)")

# 4A2. Solar-abundance-scale sensitivity check (rescaling Lodders 2003 Friedland nu-p vectors onto Lodders 2009)
A_ISO = {"Se74":74,"Kr78":78,"Sr84":84,"Mo92":92,"Mo94":94,"Ru96":96,"Ru98":98,
         "Pd102":102,"Cd106":106,"Cd108":108,"Sn112":112,"Sn114":114,"Sm144":144}
conv_03_09 = np.array([(N_SOL_L03[iso]*A_ISO[iso]/X_SOL_L09[iso]) / (N_SOL_L03["Mo92"]*92.0/X_SOL_L09["Mo92"]) for iso in ISOS])
saved_fco = SITES[8:14]
for i_f in range(8, 14):
    nm_f, grp_f, nom_f, lo_f, hi_f, iv_f = SITES[i_f]
    SITES[i_f] = (nm_f, grp_f, nom_f * conv_03_09, lo_f * conv_03_09, hi_f * conv_03_09, iv_f)
print("\n4A2. Solar-scale check (rescaling Lodders 2003 Friedland nu-p sites onto Lodders 2009):")
for lbl_s, si_s in [("I-R1c", I_nonur_15c), ("I-R1", I_nonur_16), ("II-R1c", II_nonur_18c),
                    ("II-R1", II_nonur_19), ("II-R7c", II_all_20c), ("III-R1c", III_nonur_19c), ("III-R7c", III_all_21c)]:
    _, t_l09, *_ = solve_minimax_lp(si_s, ALL_IDX, bfmc=False)
    print(f"    {lbl_s:8s}: L09-rescaled Friedland tau*={t_l09:.4f}x")
    if lbl_s in ("I-R1c", "I-R1", "II-R1c", "II-R1"):
        assert t_l09 > 2.20
SITES[8:14] = saved_fco

# 4A3. Exact Rauscher et al. (2016, 1606.05671) Table 2 outer-envelope check across all 13 p-nuclides
r16_exact_dn = vec({"Se74":0.804,"Kr78":0.789,"Sr84":0.652,"Mo92":0.819,"Mo94":0.831,"Ru96":0.753,"Ru98":0.886,
                    "Pd102":0.756,"Cd106":0.733,"Cd108":0.813,"Sn112":0.814,"Sn114":0.856,"Sm144":0.831})
r16_exact_up = vec({"Se74":1.373,"Kr78":2.049,"Sr84":1.386,"Mo92":1.891,"Mo94":1.084,"Ru96":1.823,"Ru98":1.437,
                    "Pd102":2.018,"Cd106":1.364,"Cd108":1.342,"Sn112":1.198,"Sn114":1.214,"Sm144":1.116})
saved_gce = SITES[0:2]
SITES[0] = ("KEPLER_xi45", "gamma", KEP_GCE, KEP_GCE * r16_exact_dn, KEP_GCE * r16_exact_up, False)
SITES[1] = ("NuGrid_GCE",  "gamma", NUG_GCE, NUG_GCE * r16_exact_dn, NUG_GCE * r16_exact_up, False)
print("\n4A3. Exact Rauscher (2016) Table 2 BFMC check (all 13 nuclides exact vs conservative outer non-targets):")
for lbl_r, si_r in [("I-R2c", I_nonur_15c), ("I-R2", I_nonur_16), ("II-R2c", II_nonur_18c), ("II-R2", II_nonur_19)]:
    _, t_ex, *_ = solve_minimax_lp(si_r, ALL_IDX, bfmc=True)
    print(f"    {lbl_r:8s}: exact Rauscher16 Table 2 tau*={t_ex:.4f}x")
    assert t_ex < 2.000
SITES[0:2] = saved_gce

def solve_fixed_cap_tau(site_indices, ceil_indices=ALL_IDX, nur_cap=None, snia_cap=None):
    """Exact minimum symmetric tolerance tau* under FIXED absolute solar cap y_{92,G} <= cap."""
    n_s = len(site_indices)
    A_t, A_c = build_matrices(site_indices, ceil_indices, bfmc=False)
    def feasible(tau):
        rows = [-A_t, A_c]
        rhs = [-1.0 / tau] * 4 + [tau] * len(ceil_indices)
        if nur_cap is not None:
            row = np.array([A_t[0, col] if SITES[site_indices[col]][1] == "nur" else 0.0 for col in range(n_s)])
            rows.append(row.reshape(1, -1)); rhs.append(nur_cap)
        if snia_cap is not None:
            row = np.array([A_t[0, col] if SITES[site_indices[col]][1] == "snia" else 0.0 for col in range(n_s)])
            rows.append(row.reshape(1, -1)); rhs.append(snia_cap)
        return linprog(np.zeros(n_s), A_ub=np.vstack(rows), b_ub=np.array(rhs), bounds=(0, None), method="highs").success
    lo, hi = 1.0, 4.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if feasible(mid): hi = mid
        else: lo = mid
    return hi

# 4B. Complete minimax LP table across Ensemble I, Ablations, Ensemble II, and Ensemble III
print("\n4B. Minimax LP Results & Exact Dual Farkas Certificates (all verified <1e-8 duality, <1e-9 columnwise):")
regimes = [
    # Ensemble I (Original 18 models)
    ("I-R1:   EnsI  No nu-r (16m incl HN100), nom",         I_nonur_16,   ALL_IDX,     False, None,   None,  0.00),
    ("I-R1c:  EnsI  No nu-r (15c complete), nom",           I_nonur_15c,  ALL_IDX,     False, None,   None,  0.00),
    ("I-R1p:  EnsI  No nu-r (16m), nom +10% vec-pert",      I_nonur_16,   ALL_IDX,     False, None,   None,  0.10),
    ("I-R2:   EnsI  No nu-r (16m), BFMC exact box",         I_nonur_16,   ALL_IDX,     True,  None,   None,  0.00),
    ("I-R2c:  EnsI  No nu-r (15c), BFMC exact box",         I_nonur_15c,  ALL_IDX,     True,  None,   None,  0.00),
    ("I-R3:   EnsI  No nu-r (16m), nom drop 84Sr",          I_nonur_16,   NO_SR84_IDX, False, None,   None,  0.00),
    ("I-R5:   EnsI  BNM nu-r (f<=2.05%), 18m, nom",         I_all_18,     ALL_IDX,     False, 0.0205, None,  0.00),
    ("I-R5c:  EnsI  BNM nu-r (f<=2.05%), 17c, nom",         I_all_17c,    ALL_IDX,     False, 0.0205, None,  0.00),
    ("I-R6:   EnsI  BNM nu-r (f<=6.8%), 18m, nom",          I_all_18,     ALL_IDX,     False, 0.068,  None,  0.00),
    ("I-R6c:  EnsI  BNM nu-r (f<=6.8%), 17c, nom",          I_all_17c,    ALL_IDX,     False, 0.068,  None,  0.00),
    ("I-R7:   EnsI  Decoupled nu-r, 18m, nom",              I_all_18,     ALL_IDX,     False, None,   None,  0.00),
    ("I-R7c:  EnsI  Decoupled nu-r, 17c, nom",              I_all_17c,    ALL_IDX,     False, None,   None,  0.00),
    ("I-R8:   EnsI  Decoupled nu-r, 18m, BFMC box",         I_all_18,     ALL_IDX,     True,  None,   None,  0.00),
    ("I-R8c:  EnsI  Decoupled nu-r, 17c, BFMC box",         I_all_17c,    ALL_IDX,     True,  None,   None,  0.00),
    ("I-R9c:  EnsI  Decoupled + SD-SNIa<=6%, 17c, nom",     I_all_17c,    ALL_IDX,     False, None,   0.022, 0.00),
    # Ablations for individual newly added papers
    ("A-Eichc:Base+Eichler (17c non-nur), nom",             A_eich_17c,   ALL_IDX,     False, None,   None,  0.00),
    ("A-Eich: Base+Eichler (18m non-nur), nom",             A_eich_18,    ALL_IDX,     False, None,   None,  0.00),
    ("A-EA98c:Base+Eichler A<=98 trunc (17c), nom",         A_ea98_17c,   ALL_IDX,     False, None,   None,  0.00),
    ("A-G100c:Base+Goriely02_100s only (16c), nom",         A_g100_16c,   ALL_IDX,     False, None,   None,  0.00),
    ("A-G100: Base+Goriely02_100s only (17m), nom",         A_g100_17,    ALL_IDX,     False, None,   None,  0.00),
    # Ensemble II (21 models: Base + Eichler 11.2 & 17.0 + Goriely02_sol)
    ("II-R1:  EnsII No nu-r (19m incl HN100), nom",         II_nonur_19,  ALL_IDX,     False, None,   None,  0.00),
    ("II-R1c: EnsII No nu-r (18c complete), nom",           II_nonur_18c, ALL_IDX,     False, None,   None,  0.00),
    ("II-R1p: EnsII No nu-r (19m), nom +10% vec-pert",      II_nonur_19,  ALL_IDX,     False, None,   None,  0.10),
    ("II-R2:  EnsII No nu-r (19m), BFMC exact box",         II_nonur_19,  ALL_IDX,     True,  None,   None,  0.00),
    ("II-R2c: EnsII No nu-r (18c), BFMC exact box",         II_nonur_18c, ALL_IDX,     True,  None,   None,  0.00),
    ("II-R3:  EnsII No nu-r (19m), nom drop 84Sr",          II_nonur_19,  NO_SR84_IDX, False, None,   None,  0.00),
    ("II-R5:  EnsII BNM nu-r (f<=2.05%), 21m, nom",         II_all_21,    ALL_IDX,     False, 0.0205, None,  0.00),
    ("II-R5c: EnsII BNM nu-r (f<=2.05%), 20c, nom",         II_all_20c,   ALL_IDX,     False, 0.0205, None,  0.00),
    ("II-R6:  EnsII BNM nu-r (f<=6.8%), 21m, nom",          II_all_21,    ALL_IDX,     False, 0.068,  None,  0.00),
    ("II-R6c: EnsII BNM nu-r (f<=6.8%), 20c, nom",          II_all_20c,   ALL_IDX,     False, 0.068,  None,  0.00),
    ("II-R7:  EnsII Decoupled nu-r, 21m, nom",              II_all_21,    ALL_IDX,     False, None,   None,  0.00),
    ("II-R7c: EnsII Decoupled nu-r, 20c, nom",              II_all_20c,   ALL_IDX,     False, None,   None,  0.00),
    ("II-R8:  EnsII Decoupled nu-r, 21m, BFMC box",         II_all_21,    ALL_IDX,     True,  None,   None,  0.00),
    ("II-R8c: EnsII Decoupled nu-r, 20c, BFMC box",         II_all_20c,   ALL_IDX,     True,  None,   None,  0.00),
    ("II-R9c: EnsII Decoupled + SD-SNIa<=6%, 20c, nom",     II_all_20c,   ALL_IDX,     False, None,   0.022, 0.00),
    # Ensemble III (22 models: Ensemble II + Goriely02_100s ad-hoc 100x s-seed He-detonation)
    ("III-R1: EnsIII No nu-r (20m incl HN100), nom",        III_nonur_20, ALL_IDX,     False, None,   None,  0.00),
    ("III-R1c:EnsIII No nu-r (19c complete), nom",          III_nonur_19c,ALL_IDX,     False, None,   None,  0.00),
    ("III-R2: EnsIII No nu-r (20m), BFMC exact box",        III_nonur_20, ALL_IDX,     True,  None,   None,  0.00),
    ("III-R2c:EnsIII No nu-r (19c), BFMC exact box",        III_nonur_19c,ALL_IDX,     True,  None,   None,  0.00),
    ("III-R7: EnsIII Decoupled nu-r, 22m, nom",             III_all_22,   ALL_IDX,     False, None,   None,  0.00),
    ("III-R7c:EnsIII Decoupled nu-r, 21c, nom",             III_all_21c,  ALL_IDX,     False, None,   None,  0.00),
    ("III-R8: EnsIII Decoupled nu-r, 22m, BFMC box",        III_all_22,   ALL_IDX,     True,  None,   None,  0.00),
    ("III-R8c:EnsIII Decoupled nu-r, 21c, BFMC box",        III_all_21c,  ALL_IDX,     True,  None,   None,  0.00),
]

res_map = {}
for title, s_idx, c_idx, bfmc, ncap, scap, pert in regimes:
    M_s, tau_s, w_n, yt, yc, ut_n, uc_n, ue_n, active = solve_minimax_lp(s_idx, c_idx, bfmc, ncap, scap, pert)
    key = title.split(":")[0].strip()
    res_map[key] = (M_s, tau_s, active)
    t_str = " + ".join(f"{ut_n[i]:.4f}*{ISOS[TARGET_IDX[i]]}" for i in range(4) if ut_n[i] > 1e-4)
    c_str = " + ".join(f"{uc_n[i]:.4f}*{ISOS[c_idx[i]]}" for i in range(len(c_idx)) if uc_n[i] > 1e-4)
    if len(ue_n) > 0 and ue_n[0] > 1e-4:
        c_str += f" + {ue_n[0]:.4f}*cap"
    print(f"  {title:49s} | M*={M_s:6.4f} (min={100/M_s:5.2f}%, tau*={tau_s:.3f}x)")
    print(f"      Farkas: {t_str} <= {c_str}")

print("\n4B2. Exact fixed-solar-cap symmetric tolerance tau*_fix (y_{92,G} <= cap vs ceiling-relative y_{92,G} <= cap*max y):")
for lbl_fc, s_idx_fc, ncap_fc, scap_fc in [
    ("I-R5  (BNM<=2.05%, 18m)", I_all_18,  0.0205, None),
    ("I-R5c (BNM<=2.05%, 17c)", I_all_17c, 0.0205, None),
    ("I-R6  (BNM<=6.8%,  18m)", I_all_18,  0.068,  None),
    ("I-R6c (BNM<=6.8%,  17c)", I_all_17c, 0.068,  None),
    ("I-R9c (SD-SNIa<=6%,17c)", I_all_17c, None,   0.022),
    ("II-R5 (BNM<=2.05%, 21m)", II_all_21, 0.0205, None),
    ("II-R5c(BNM<=2.05%, 20c)", II_all_20c,0.0205, None),
    ("II-R6 (BNM<=6.8%,  21m)", II_all_21, 0.068,  None),
    ("II-R6c(BNM<=6.8%,  20c)", II_all_20c,0.068,  None),
    ("II-R9c(SD-SNIa<=6%,20c)", II_all_20c,None,   0.022),
]:
    key_fc = lbl_fc.split()[0].split("(")[0].strip()
    t_rel = res_map[key_fc][1]
    t_fix = solve_fixed_cap_tau(s_idx_fc, ALL_IDX, nur_cap=ncap_fc, snia_cap=scap_fc)
    assert t_fix >= t_rel - 1e-8
    print(f"    {lbl_fc:26s}: ceiling-rel tau*={t_rel:.3f}x -> exact fixed-solar-cap tau*_fix={t_fix:.3f}x")

# Print active optimal composition & 92Nb/92Mo diagnostic for III-R1c (no nu-r with Eichler_17.0 + Goriely02_100s):
act_iii_r1c = res_map["III-R1c"][2]
tot_mo92_iii = sum(x[1] for x in act_iii_r1c)
e17_mo92_iii = [x[1] for x in act_iii_r1c if x[0] == "Eichler_17.0"][0]
g100_mo92_iii = [x[1] for x in act_iii_r1c if x[0] == "Goriely02_100s"][0]
print(f"\n4C. Active mixture for III-R1c (19c non-nur, nom, tau*={res_map['III-R1c'][1]:.3f}x):")
for nm, m92, m94, r96, r98 in act_iii_r1c:
    print(f"      {nm:16s}: Mo92={100*m92:5.1f}%, Mo94={100*m94:5.1f}%, Ru96={100*r96:5.1f}%, Ru98={100*r98:5.1f}%")
print(f"      Eichler_17.0 supplies {100*e17_mo92_iii:.1f}% solar Mo92 ({100*e17_mo92_iii/tot_mo92_iii:.1f}% of mixture Mo92) -> P_eff(92Nb/92Mo)={e17_mo92_iii/tot_mo92_iii * P_nb_e17:.2e} (mixture-norm) or {e17_mo92_iii * P_nb_e17:.2e} (solar-norm); Goriely02_100s 92Nb untabulated.")

# Key minimax assertions across all 3 ensembles:
assert res_map["I-R1"][1]    > 2.25 and res_map["I-R1c"][1]   > 2.42
assert res_map["I-R1p"][1]   > 2.14
assert 1.85 < res_map["I-R2"][1] < 1.86 and 1.99 < res_map["I-R2c"][1] < 2.00   # BFMC reaches < 2.0!
assert res_map["A-Eichc"][1] > 2.31 and res_map["A-Eich"][1]  > 2.21 and res_map["A-EA98c"][1] > 2.15
assert res_map["A-G100c"][1] < 1.86 and res_map["A-G100"][1]  < 1.79            # Goriely02_100s breaks nominal tau=2.0!
assert res_map["II-R1"][1]   > 2.18 and res_map["II-R1c"][1]  > 2.28 and res_map["II-R1p"][1] > 2.04
assert 1.83 < res_map["II-R2"][1] < 1.84 and 1.96 < res_map["II-R2c"][1] < 1.98 # BFMC reaches < 2.0!
assert res_map["II-R5"][1]   > 2.14 and res_map["II-R6"][1]   > 2.05            # BNM nu-r still > 2.0 nominally!
assert res_map["II-R7"][1]   < 1.58 and res_map["II-R7c"][1]  < 1.79            # Decoupled nu-r closes nominal tau=2.0!
assert res_map["III-R1c"][1] < 1.58 and res_map["III-R1"][1]  < 1.55            # Ens III non-nur reaches ~1.55-1.58x!
assert res_map["III-R2c"][1] < 1.43 and res_map["III-R2"][1]  < 1.40            # Ens III non-nur BFMC exact box!
assert res_map["III-R7c"][1] < 1.24 and res_map["III-R7"][1]  < 1.23            # Ens III decoupled nu-r reaches ~1.23x!


# ==============================================================================
# PART 5: EXACT FEASIBLE SITE-CLASS FRACTION INTERVALS AT TOLERANCE tau
# ==============================================================================
print("\n" + "=" * 80)
print("PART 5: EXACT FEASIBLE SITE-CLASS SOLAR 92Mo CONTRIBUTIONS AT TOLERANCE tau")
print("=" * 80)

def site_class_bounds(site_indices, ceil_indices, tau, bfmc=False):
    n_s = len(site_indices)
    A_t, A_c = build_matrices(site_indices, ceil_indices, bfmc=bfmc)
    L_92 = np.zeros(n_s); U_92 = np.zeros(n_s)
    for col, sidx in enumerate(site_indices):
        _, _, nom, lo, hi, _ = SITES[sidx]
        scale = np.max(nom)
        L_92[col] = (lo[TARGET_IDX[0]] if bfmc else nom[TARGET_IDX[0]]) / scale
        U_92[col] = (hi[TARGET_IDX[0]] if bfmc else nom[TARGET_IDX[0]]) / scale
    A_ub0 = np.vstack([-A_t, A_c])
    b_ub0 = np.array([-1.0 / tau] * 4 + [tau] * len(ceil_indices))
    res0 = linprog(np.zeros(n_s), A_ub=A_ub0, b_ub=b_ub0, bounds=(0, None), method="highs")
    if not res0.success:
        return None
    out = {}
    mo92_pos = ceil_indices.index(TARGET_IDX[0])
    for grp in ["gamma", "rot", "snia", "alpha", "nup", "ccsn2d", "hedet", "nur"]:
        if not bfmc:
            c_g = np.array([L_92[col] if SITES[site_indices[col]][1] == grp else 0.0 for col in range(n_s)])
            r_min = linprog( c_g, A_ub=A_ub0, b_ub=b_ub0, bounds=(0, None), method="highs")
            r_max = linprog(-c_g, A_ub=A_ub0, b_ub=b_ub0, bounds=(0, None), method="highs")
            out[grp] = (float(r_min.fun), float(-r_max.fun))
        else:
            # Exact self-consistent BFMC hyperbox LP for group share s = sum_{j in grp} A_{92,j} w_j:
            #   L_{92,G} w_G <= s <= U_{92,G} w_G, s + U_{92,Gbar} w_Gbar >= 1/tau, s + L_{92,Gbar} w_Gbar <= tau
            in_g = np.array([1.0 if SITES[site_indices[col]][1] == grp else 0.0 for col in range(n_s)])
            not_g = 1.0 - in_g
            rows, rhs = [], []
            for r in [1, 2, 3]:
                row = np.zeros(n_s + 1); row[:n_s] = -A_t[r, :]; rows.append(row); rhs.append(-1.0 / tau)
            for r in range(len(ceil_indices)):
                if r == mo92_pos:
                    continue
                row = np.zeros(n_s + 1); row[:n_s] = A_c[r, :]; rows.append(row); rhs.append(tau)
            row = np.zeros(n_s + 1); row[:n_s] =  L_92 * in_g;  row[-1] = -1.0; rows.append(row); rhs.append(0.0)
            row = np.zeros(n_s + 1); row[:n_s] = -U_92 * in_g;  row[-1] =  1.0; rows.append(row); rhs.append(0.0)
            row = np.zeros(n_s + 1); row[:n_s] = -U_92 * not_g; row[-1] = -1.0; rows.append(row); rhs.append(-1.0 / tau)
            row = np.zeros(n_s + 1); row[:n_s] =  L_92 * not_g; row[-1] =  1.0; rows.append(row); rhs.append(tau)
            A_ub = np.array(rows); b_ub = np.array(rhs)
            c_s = np.zeros(n_s + 1); c_s[-1] = 1.0
            r_min = linprog( c_s, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
            r_max = linprog(-c_s, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
            out[grp] = (float(r_min.fun), float(-r_max.fun))
    return out

for label, s_idx, bfmc in [
    ("Ens I   (17c), nom",              I_all_17c,     False),
    ("Ens I   (18m), nom",              I_all_18,      False),
    ("Ens I   (17c), BFMC exact box",   I_all_17c,     True),
    ("Ens I   (18m), BFMC exact box",   I_all_18,      True),
    ("Ens II  (20c), nom",              II_all_20c,    False),
    ("Ens II  (21m), nom",              II_all_21,     False),
    ("Ens II  (20c), BFMC exact box",   II_all_20c,    True),
    ("Ens II  (21m), BFMC exact box",   II_all_21,     True),
    ("Ens III (21c), nom",              III_all_21c,   False),
    ("Ens III (22m), nom",              III_all_22,    False),
    ("Ens III (21c), BFMC exact box",   III_all_21c,   True),
    ("Ens III (22m), BFMC exact box",   III_all_22,    True),
    ("Ens III non-nur (19c), nom",      III_nonur_19c, False),
    ("Ens III non-nur (19c), BFMC box", III_nonur_19c, True),
]:
    print(f"\n  [{label}]")
    for tau in [1.25, 1.50, 1.75, 2.00]:
        b = site_class_bounds(s_idx, ALL_IDX, tau, bfmc=bfmc)
        if b is None:
            print(f"    tau={tau:.2f}x: INFEASIBLE")
        else:
            s_str = ", ".join(f"{g}:[{100*v[0]:.1f}%,{100*v[1]:.1f}%]" for g, v in b.items() if v[1] > 1e-4)
            print(f"    tau={tau:.2f}x: {s_str}")

# Key site-fraction assertions:
b_I_20_17c    = site_class_bounds(I_all_17c,   ALL_IDX, 2.00, bfmc=False)
b_I_15_17c_bf = site_class_bounds(I_all_17c,   ALL_IDX, 1.50, bfmc=True)
b_II_20_20c   = site_class_bounds(II_all_20c,  ALL_IDX, 2.00, bfmc=False)
b_II_20_21m   = site_class_bounds(II_all_21,   ALL_IDX, 2.00, bfmc=False)
b_II_175_20_b = site_class_bounds(II_all_20c,  ALL_IDX, 1.75, bfmc=True)
b_II_15_20_b  = site_class_bounds(II_all_20c,  ALL_IDX, 1.50, bfmc=True)
b_III_15_21c  = site_class_bounds(III_all_21c, ALL_IDX, 1.50, bfmc=False)
b_III_125_21c = site_class_bounds(III_all_21c, ALL_IDX, 1.25, bfmc=False)
b_III_125_21b = site_class_bounds(III_all_21c, ALL_IDX, 1.25, bfmc=True)

assert b_I_20_17c["nur"][0] > 0.358 and b_I_20_17c["snia"][0] > 0.061
assert b_I_15_17c_bf["nur"][0] > 0.913 and b_I_15_17c_bf["snia"][0] > 0.084
assert b_II_20_20c["nur"][0] > 0.264 and b_II_20_21m["nur"][0] > 0.198
assert b_II_175_20_b["nur"][0] > 0.364 and b_II_15_20_b["nur"][0] > 0.875
assert b_III_15_21c["nur"][0] > 0.135 and b_III_15_21c["hedet"][0] > 0.034
assert b_III_125_21c["nur"][0] > 0.802 and b_III_125_21c["hedet"][0] > 0.122
assert b_III_125_21b["nur"][0] > 0.551 and b_III_125_21b["hedet"][0] > 0.100

print("\n" + "=" * 80)
print("ALL VERIFICATION CHECKS AND EXACT DUALITY ASSERTIONS PASSED (EXIT 0).")
print("=" * 80)
