#!/usr/bin/env python3
"""
Offline verification script for Physics Commons PC-6551 (PC-006551, Revision 1):
"Recovery of metastable solid atomic metallic hydrogen at near-zero sample pressure"

Dependencies: Python 3 stdlib, numpy, scipy only. Zero network calls.
Reproduces every quantitative table, conditional bound, harmonic/anharmonic TDSE
calculation, ODE/PDE solution, and diagnostic observable in SOLUTION.md.
"""

import sys
import time
import numpy as np
from scipy.optimize import brentq, minimize
from scipy.integrate import solve_ivp

t_start = time.time()

# Physical constants (CODATA 2018)
HBAR = 1.054571817e-34       # J*s
C_CM = 2.99792458e10         # cm/s
M_P = 1.67262192369e-27      # kg (proton mass)
M_D = 3.3435837724e-27       # kg (deuteron mass)
K_B = 1.380649e-23           # J/K
EV_J = 1.602176634e-19       # J
N_A = 6.02214076e23          # mol^-1
A_BOHR = 0.529177210903      # Angstrom
EV_A2_TO_NM = 16.02176634    # 1 eV/A^2 = 16.02176634 N/m = 16.02176634 GPa*nm

print("=" * 80)
print("PC-6551 VERIFICATION SUITE (REVISION 1)")
print("=" * 80)

# ============================================================================
# SECTION 1: EXACT AUDIT & CORRECTION OF XU ET AL. (arXiv:2511.17868)
# ============================================================================
print("\n[1] Audit of Xu et al. (ACS Appl. Mater. Interfaces 17, 60985, 2025; arXiv:2511.17868)")

# Verbatim parameters from Xu et al. Sec. III.A (p. 11), Fig. 4 (p. 13), Fig. 7 (p. 17),
# Table I (p. 19), Sec. III.E (p. 20)
xu_mats = {
    "graphene":    dict(a0=2.46,  b0=4.25, dr=0.342, dEda_b=20.95, dEdb_b=12.09,
                        dEda_u=10.366, dEdb_u=7.197, Ptube_b=258, Ptube_u=145, Psph=315, lam_pk=1.2100),
    "h-BN":        dict(a0=2.51,  b0=4.35, dr=0.332, dEda_b=18.93, dEdb_b=10.97,
                        dEda_u=9.15,   dEdb_u=6.279, Ptube_b=229, Ptube_u=124, Psph=279, lam_pk=1.2199),
    "biphenylene": dict(a0=3.76,  b0=4.52, dr=0.351, dEda_b=18.61, dEdb_b=15.56,
                        dEda_u=9.18,   dEdb_u=7.632, Ptube_b=225, Ptube_u=110, Psph=264, lam_pk=1.2370),
    "g-graphyne":  dict(a0=11.95, b0=6.90, dr=0.345, dEda_b=25.14, dEdb_b=43.55,
                        dEda_u=12.03,  dEdb_u=21.56, Ptube_b=223, Ptube_u=108, Psph=233, lam_pk=1.2040),
}

print(f"{'Material':<12} {'t_a':>8} {'t_b':>8} {'t_a/t_b':>8} {'Eq16':>8} {'(rep)':>6} "
      f"{'Eq11':>8} {'(rep)':>6} {'2T_C':>8} {'Factor':>7}")
for name, d in xu_mats.items():
    a0, b0 = d["a0"], d["b0"]
    ta = (d["dEda_b"] / b0) * EV_A2_TO_NM  # GPa*nm
    tb = (d["dEdb_b"] / a0) * EV_A2_TO_NM  # GPa*nm
    ratio = ta / tb
    # Verify total-derivative smoking gun: ta == tb within 0.6% even for anisotropic crystals
    assert abs(ratio - 1.0) < 0.006, f"{name}: ta/tb={ratio} deviates from 1"
    eq16 = 2.0 * (ta + tb)
    assert abs(eq16 - d["Psph"]) < 0.6, f"{name}: Eq16 {eq16} vs {d['Psph']}"
    # Eq. (11) as evaluated by Xu et al.
    k1 = (2.0 * np.pi * b0 + a0) / (2.0 * np.pi * b0**2)
    k2 = (2.0 * np.pi * b0 + a0) / (np.pi * a0 * b0)
    eq11_b = (k1 * d["dEda_b"] + k2 * d["dEdb_b"]) * EV_A2_TO_NM
    eq11_u = (k1 * d["dEda_u"] + k2 * d["dEdb_u"]) * EV_A2_TO_NM
    assert abs(eq11_b - d["Ptube_b"]) < 0.6, f"{name}: Eq11_b {eq11_b} vs {d['Ptube_b']}"
    assert abs(eq11_u - d["Ptube_u"]) < 1.5, f"{name}: Eq11_u {eq11_u} vs {d['Ptube_u']}"
    # Exact virtual work: P * r_def = u'(lam)/lam = 2 * T_bar_Cauchy, where u'(lam) = 0.5*(ta + tb)
    Pr_true_el = 0.5 * (ta + tb) / d["lam_pk"]
    fac = d["Psph"] / Pr_true_el
    print(f"{name:<12} {ta:8.3f} {tb:8.3f} {ratio:8.4f} {eq16:8.2f} {d['Psph']:6d} "
          f"{eq11_b:8.2f} {d['Ptube_b']:6d} {Pr_true_el:8.2f} {fac:6.2f}x")

# Cross-check against Isaacs & Marianetti (arXiv:1311.1497, DFT-PBE) & Marianetti & Yevick (1004.1849, LDA)
print("\nCross-check against independent DFT ideal-strength literature:")
im_cases = [
    ("Graphene PBE elastic (1311.1497)", 0.297, 135.0, 0.335, 315.0),
    ("Graphene PBE K1 mode (1311.1497)", 0.206, 125.9, 0.335, 315.0),
    ("h-BN PBE elastic (1311.1497)",     0.311, 118.2, 0.333, 279.0),
    ("h-BN PBE K1 mode (1311.1497)",     0.231, 114.1, 0.333, 279.0),
]
for label, eps_eq, sig_eq, h0, xu_val in im_cases:
    lam = 1.0 + eps_eq / np.sqrt(2.0)
    T_c = (sig_eq / np.sqrt(2.0)) * h0  # N/m = GPa*nm
    Pr_def = 2.0 * T_c
    Pr_0 = Pr_def / lam
    print(f"  {label:<34}: lam={lam:.4f}, T_C={T_c:6.3f} N/m, "
          f"P*r_def={Pr_def:5.2f} ({xu_val/Pr_def:.2f}x), P*r_0={Pr_0:5.2f} ({xu_val/Pr_0:.2f}x)")

C_PBE_EL = 2.0 * (135.0 / np.sqrt(2.0)) * 0.335   # 63.9578 GPa*nm
C_PBE_K1 = 2.0 * (125.9 / np.sqrt(2.0)) * 0.335   # 59.6466 GPa*nm
C_BN_EL = 2.0 * (118.2 / np.sqrt(2.0)) * 0.333    # 55.6643 GPa*nm
C_BN_K1 = 2.0 * (114.1 / np.sqrt(2.0)) * 0.333    # 53.7335 GPa*nm
C_LDA_EL = 2.0 * (48.3 / np.sqrt(2.0))            # 68.3065 GPa*nm (1004.1849)
C_LDA_K1 = 2.0 * (45.4 / np.sqrt(2.0))            # 64.2053 GPa*nm (1004.1849)
C_HSE_EL = C_PBE_EL * (151.0 / 145.0)             # 66.6043 GPa*nm (+4.1% from Xu Fig. S1)
C_EXP_LEE = 2.0 * 42.0                            # 84.0000 GPa*nm (Lee et al. Science 2008)

assert abs(65.17 - C_PBE_EL) / C_PBE_EL < 0.02
assert abs(57.28 - C_BN_EL) / C_BN_EL < 0.03

# Exact 4-parameter PBE graphene constitutive curve matching Isaacs & Marianetti (1311.1497)
K2D_GR = 413.0
E_K1 = 0.206 / np.sqrt(2.0)
E_EL = 0.297 / np.sqrt(2.0)
T_K1 = C_PBE_K1 / 2.0
T_EL = C_PBE_EL / 2.0
c2_g, c3_g, c4_g = np.linalg.solve(
    [[E_K1**2, E_K1**3, E_K1**4],
     [E_EL**2, E_EL**3, E_EL**4],
     [2*E_EL,  3*E_EL**2, 4*E_EL**3]],
    [T_K1 - K2D_GR * E_K1, T_EL - K2D_GR * E_EL, -K2D_GR]
)

def T_graphene_pbe(lam):
    e = lam - 1.0
    return K2D_GR * e + c2_g * e**2 + c3_g * e**3 + c4_g * e**4

lams_grid = np.linspace(1.0001, 1.0 + E_EL, 50000)
Pr0_grid = 2.0 * T_graphene_pbe(lams_grid) / lams_grid
idx_infl = int(np.argmax(Pr0_grid))
lam_infl = lams_grid[idx_infl]
Pr0_infl = Pr0_grid[idx_infl]
assert 1.0 + E_K1 < lam_infl < 1.0 + E_EL
print(f"\nSpherical balloon inflation Considere peak (dP/dr=0): lam_infl={lam_infl:.4f}, "
      f"max(P*r0)={Pr0_infl:.2f} GPa*nm (preceded by K1 at lam={1+E_K1:.4f}, P*r0={C_PBE_K1/(1+E_K1):.2f} GPa*nm)")

print("\nCorrected monolayer graphene nanosphere radii (nm) and Eq. (19) multilayer counts at r1=4.0 nm:")
r1_ref, dr_gr = 4.0, 0.342
for P_t in [170, 200, 250, 315, 500, 577]:
    row = []
    for tag, Cval in [("Xu", 315.44), ("PBE-K1", C_PBE_K1), ("PBE-el", C_PBE_EL),
                      ("HSE06", C_HSE_EL), ("LDA-el", C_LDA_EL), ("Lee08", C_EXP_LEE)]:
        P_acc, j = 0.0, 0
        while P_acc < P_t:
            j += 1
            P_acc += Cval / (r1_ref + (j - 1) * dr_gr)
        rout = r1_ref + (j - 1) * dr_gr
        vrat = (rout / r1_ref)**3 - 1.0
        row.append((tag, j, rout, vrat))
    print(f"  P={P_t:3d} GPa | mono r_max(K1/el)={C_PBE_K1/P_t:.3f}/{C_PBE_EL/P_t:.3f} nm (Xu: {315.44/P_t:.3f} nm)")
    print("    " + " | ".join(f"{t}: j={j} (V={v:.1f}x)" for t, j, _, v in row))

def eq19_layers(P_t, Cval, r1=4.0, dr=0.342):
    P_acc, j = 0.0, 0
    while P_acc < P_t:
        j += 1
        P_acc += Cval / (r1 + (j - 1) * dr)
    return j, r1 + (j - 1) * dr

assert eq19_layers(250, C_PBE_K1)[0] == 36
assert eq19_layers(250, C_PBE_EL)[0] == 32
assert eq19_layers(500, C_PBE_K1)[0] == 186
assert eq19_layers(500, C_PBE_EL)[0] == 152
assert eq19_layers(577, C_PBE_K1)[0] == 296
assert eq19_layers(577, C_PBE_EL)[0] == 234

# ============================================================================
# SECTION 2: UN-PRESTRESSED MULTILAYER GRAPHENE ONION CEILINGS
# ============================================================================
print("\n" + "=" * 80)
print("[2] Un-Prestressed Multilayer Graphene Onion Ceilings")
print("=" * 80)

graphite_sets = [
    ("Blakslee 1970 (2005.05778 Table I)",  1060.0, 180.0,  15.0, 36.5),
    ("Bosak 2007 (PRB 75, 153408)",         1109.0, 139.0,   0.0, 38.7),
    ("Mittal 2020 optB88-vdW (2005.05778)", 1058.6, 191.8,  -3.5, 41.1),
]
sig_gr_K1 = T_K1 / 0.335
sig_gr_el = T_EL / 0.335
sig_gr_exp = 42.0 / 0.335

print("2A. Linear spherically-anisotropic elasticity (r_out -> infinity):")
for name, C11, C12, C13, C33 in graphite_sets:
    beta = np.sqrt(0.25 + 2.0 * (C11 + C12 - C13) / C33)
    m1, m2 = -0.5 + beta, -0.5 - beta
    SCF_inf = (C13 * m2 + C11 + C12) / (-(C33 * m2 + 2.0 * C13))
    k1r, k2r = C33 * m1 + 2.0 * C13, C33 * m2 + 2.0 * C13
    k1t, k2t = C13 * m1 + C11 + C12, C13 * m2 + C11 + C12
    fac = 1.5**(-2.0 * beta)
    B_c = -1.0 / (k2r * (1.0 - fac))
    A_c = -B_c * (k2r / k1r) * fac
    SCF_15 = A_c * k1t + B_c * k2t
    P_K1 = sig_gr_K1 / SCF_inf
    P_el = sig_gr_el / SCF_inf
    P_exp = sig_gr_exp / SCF_inf
    assert P_K1 < 25.0 and P_el < 27.0
    print(f"  {name:<36}: beta={beta:.3f}, SCF(inf)={SCF_inf:.4f} (rho=1.5: {SCF_15:.4f}), "
          f"P_max: K1={P_K1:.2f}, el={P_el:.2f}, Lee={P_exp:.2f} GPa")

# 2B. Discrete nonlinear multilayer onion with Kolmogorov-Crespi AB potential (arXiv:1803.05162)
d_I = np.array([
    0, 1, 1.7321, 2, 2.6458, 3, 3.4641, 3.6056, 4, 4.3589, 4.5826, 5, 5.1962, 5.2915,
    5.5678, 6, 6.0828, 6.245, 6.5574, 6.9282, 7, 7.2111, 7.5498, 7.8102, 7.9373, 8,
    8.1854, 8.544, 8.6603, 8.7178, 8.8882, 9, 9.1652, 9.5394, 9.6437, 9.8489, 10,
    10.1489, 10.3923, 10.4403, 10.5357
]) * 1.42
N_I = np.array([
    1, 3, 6, 3, 6, 6, 6, 6, 3, 6, 12, 3, 6, 6, 6, 6, 6, 12, 6, 6, 9, 6, 12, 6, 12, 3,
    6, 6, 6, 6, 6, 6, 12, 12, 12, 6, 3, 6, 6, 6, 12
], dtype=float)
d_II = np.array([
    1, 2, 2.6458, 3.6056, 4, 4.3589, 5, 5.2915, 5.5678, 6.0828, 6.5574, 7, 7.2111,
    7.8102, 8, 8.1854, 8.544, 8.7178, 8.8882, 9.5394, 9.8489, 10, 10.1489, 10.4403, 10.583
]) * 1.42
N_II = np.array([
    6, 6, 12, 12, 6, 12, 6, 12, 12, 12, 12, 18, 12, 12, 6, 12, 12, 12, 12, 24, 12, 6,
    12, 12, 12
], dtype=float)
d_all = np.concatenate([d_I, d_II])
d_all_sq = d_all**2
N_all = 0.5 * np.concatenate([N_I, N_II])

KC_MODELS = {
    "KC-orig (2005)":       dict(A=10.238, C=3.030, C0=15.71, C2=12.29, C4=4.933, z0=3.34,  lam=3.629, delta=0.578),
    "KC-setA (1803.05162)": dict(A=9.89,   C=0.7,   C0=5.255, C2=2.336, C4=1.168, z0=3.449, lam=3.2,   delta=2.1),
}
ETA_C = 61.171  # GPa * A / eV (Koziol et al. arXiv:1803.05162 Eq. 12)

print("\n2B. Discrete nonlinear multilayer graphene onion (Kolmogorov-Crespi AB + PBE graphene):")
for kc_name, kp in KC_MODELS.items():
    x_sq = d_all_sq / (kp["delta"]**2)
    f_rho = (kp["C"] + 2.0 * np.exp(-x_sq) * (kp["C0"] + kp["C2"]*x_sq + kp["C4"]*x_sq**2)) * 1e-3
    A_z6 = kp["A"] * (kp["z0"]**6) * 1e-3
    lam_k = kp["lam"]
    z0_k = kp["z0"]

    def P_gap_kc_analytic(z):
        # Exact analytical derivative -ETA_C * d(phi_ab_pair)/dz
        r = np.sqrt(z*z + d_all_sq)
        du_dr = 6.0 * A_z6 / (r**7) - lam_k * np.exp(-lam_k * (r - z0_k)) * f_rho
        return -ETA_C * float(np.dot(N_all, du_dr * (z / r)))

    c0_g = brentq(P_gap_kc_analytic, 3.0, 3.8, xtol=1e-13)
    c_tab = np.linspace(1.5, c0_g, 2000)
    P_tab = np.array([P_gap_kc_analytic(cv) for cv in c_tab])

    def inv_P_gap(P_val):
        if P_val <= 0.0:
            return c0_g
        idx = int(np.searchsorted(-P_tab, -P_val))
        c_lo = c_tab[max(idx - 1, 0)]
        c_hi = c_tab[min(idx, len(c_tab) - 1)]
        if abs(c_hi - c_lo) < 1e-12:
            return c_lo
        return brentq(lambda c: P_gap_kc_analytic(c) - P_val, c_lo, c_hi, xtol=1e-12)

    def shoot_onion(lam_N, N, r0_1_nm):
        r0 = r0_1_nm * 10.0 + np.arange(N) * c0_g
        r = np.zeros(N)
        lam = np.zeros(N)
        Pg = np.zeros(N)
        r[N - 1] = lam_N * r0[N - 1]
        lam[N - 1] = lam_N
        Pc = 0.0
        for i in range(N - 1, -1, -1):
            if lam[i] > 1.0 + E_EL + 1e-9:
                return None, None, None
            Pin = Pc + 20.0 * T_graphene_pbe(lam[i]) / r[i]
            Pg[i] = Pin
            if i > 0:
                cg = inv_P_gap(Pin)
                r[i - 1] = r[i] - cg
                lam[i - 1] = r[i - 1] / r0[i - 1]
                Pc = Pin
        return lam, Pg, r

    c33_pair = -c0_g * (P_gap_kc_analytic(c0_g + 1e-5) - P_gap_kc_analytic(c0_g - 1e-5)) / 2e-5
    print(f"  Potential: {kc_name} (pair c0={c0_g:.4f} A, pair C33={c33_pair:.1f} GPa)")
    for r0_1_nm in [2.0, 4.0, 10.0]:
        for N in [2, 5, 10, 20, 40]:
            vals = []
            for l_tgt in [1.0 + E_K1, 1.0 + E_EL]:
                def res(lN):
                    la, _, _ = shoot_onion(lN, N, r0_1_nm)
                    return 1.0 if la is None else la[0] - l_tgt
                lo, step = 1.0, 1e-10
                hi = 1.0 + step
                while res(hi) < 0.0 and hi < l_tgt:
                    lo = hi
                    step *= 2.0
                    hi = min(1.0 + step, l_tgt)
                lN_sol = brentq(res, lo, hi, xtol=1e-13)
                la, Pg, ra = shoot_onion(lN_sol, N, r0_1_nm)
                vals.append((Pg[0], Pg[1], ra[1] - ra[0]))
            assert vals[0][0] < 80.0 and vals[1][0] < 100.0
            if N in [2, 5, 20, 40]:
                print(f"    r0_1={r0_1_nm:4.1f} nm, N={N:2d}: K1 P_int={vals[0][0]:5.2f} GPa "
                      f"(P_gap1={vals[0][1]:5.2f}, c1={vals[0][2]:.3f} A) | "
                      f"el P_int={vals[1][0]:5.2f} GPa (P_gap1={vals[1][1]:5.2f}, c1={vals[1][2]:.3f} A)")

# ============================================================================
# SECTION 3: 3D DIAMOND CAPSULE BOUNDS (ELASTIC, FINITE-STRAIN, REBOUND, AND
#            STRENGTH-CRITERION-CONDITIONAL CAUCHY-EQUILIBRIUM AUTOFRETTAGE)
# ============================================================================
print("\n" + "=" * 80)
print("[3] 3D Diamond Capsule Bounds (Conditional on Assumed Strength Criteria)")
print("=" * 80)

# 3A. Un-prestressed isotropic Lame bounds
SIG_T_PBE, TAU_0_PBE = 92.4, 93.6   # Zhang, Fu, Zhang (arXiv:1810.11775 Table 2)
SIG_T_LDA, TAU_0_LDA = 95.0, 95.0   # Roundy & Cohen (PRB 64, 212103, 2001)
SIG_T_111_MAX = 126.0               # Zhang et al. (arXiv:1810.11775 Fig. 5c max (111)-plane ideal tensile)

P_VM_PBE = (2.0 / np.sqrt(3.0)) * TAU_0_PBE
P_TR_PBE = (4.0 / 3.0) * TAU_0_PBE
P_CL_PBE = 2.0 * SIG_T_PBE
P_VM_LDA = (2.0 / np.sqrt(3.0)) * TAU_0_LDA
P_TR_LDA = (4.0 / 3.0) * TAU_0_LDA
P_CL_LDA = 2.0 * SIG_T_LDA

print("3A. Un-prestressed isotropic Lame r_out->inf ceilings (conditional on strength criterion):")
print(f"  PBE (1810.11775): von Mises < {P_VM_PBE:.2f} GPa | Tresca/Schmid < {P_TR_PBE:.2f} GPa | [111] cleavage < {P_CL_PBE:.2f} GPa")
print(f"  LDA (Roundy 01) : von Mises < {P_VM_LDA:.2f} GPa | Tresca/Schmid < {P_TR_LDA:.2f} GPa | [111] cleavage < {P_CL_LDA:.2f} GPa")
assert abs(P_VM_PBE - 108.08) < 0.05 and abs(P_TR_PBE - 124.80) < 0.01
assert abs(P_VM_LDA - 109.70) < 0.05 and abs(P_TR_LDA - 126.67) < 0.01

# 3B. Exact 3D cubic-anisotropic elasticity around a spherical cavity in single-crystal diamond
C11_D, C12_D, C44_D = 1079.0, 124.0, 578.0  # McSkimin & Andreatch (1972)
B_D = (C11_D + 2.0 * C12_D) / 3.0
G_V = (C11_D - C12_D + 3.0 * C44_D) / 5.0
G_R = 5.0 / (4.0 / (C11_D - C12_D) + 3.0 / C44_D)
G_VRH = 0.5 * (G_V + G_R)
A_ZENER = 2.0 * C44_D / (C11_D - C12_D)
H_ANISO = C11_D - C12_D - 2.0 * C44_D

def apply_C_cubic(eps):
    tr = eps[..., 0, 0] + eps[..., 1, 1] + eps[..., 2, 2]
    sig = 2.0 * C44_D * eps
    for i in range(3):
        sig[..., i, i] += C12_D * tr + H_ANISO * eps[..., i, i]
    return sig

n_th, n_ph = 32, 64
mu_q, w_mu = np.polynomial.legendre.leggauss(n_th)
th_q = np.arccos(mu_q)
ph_q = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
TH, PH = np.meshgrid(th_q, ph_q, indexing="ij")
W_S2 = (w_mu[:, None] * np.ones((1, n_ph)) * (2.0 * np.pi / n_ph)).ravel()
N_vec = np.stack([
    (np.sin(TH) * np.cos(PH)).ravel(),
    (np.sin(TH) * np.sin(PH)).ravel(),
    np.cos(TH).ravel()
], axis=-1)
M_q = len(W_S2)

monos = [
    (1, 0, 0), (3, 0, 0), (5, 0, 0), (1, 2, 2), (1, 4, 0),
    (7, 0, 0), (3, 2, 2), (3, 4, 0), (1, 4, 2),
    (9, 0, 0), (5, 2, 2), (1, 4, 4),
]
V_fields = []
x, y, z = N_vec[:, 0], N_vec[:, 1], N_vec[:, 2]
coords = [x, y, z]
for (a, b, c) in monos:
    V = np.zeros((M_q, 3))
    dV = np.zeros((M_q, 3, 3))
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        ci, cj, ck = coords[i], coords[j], coords[k]
        if b == c:
            V[:, i] = (ci**a) * (cj**b) * (ck**b)
            if a > 0: dV[:, i, i] = a * (ci**(a - 1)) * (cj**b) * (ck**b)
            if b > 0:
                dV[:, i, j] = (ci**a) * b * (cj**(b - 1)) * (ck**b)
                dV[:, i, k] = (ci**a) * (cj**b) * b * (ck**(b - 1))
        else:
            V[:, i] = (ci**a) * ((cj**b) * (ck**c) + (cj**c) * (ck**b))
            if a > 0: dV[:, i, i] = a * (ci**(a - 1)) * ((cj**b) * (ck**c) + (cj**c) * (ck**b))
            dV[:, i, j] = (ci**a) * ((b * (cj**(b - 1)) * (ck**c) if b > 0 else 0.0)
                                     + (c * (cj**(c - 1)) * (ck**b) if c > 0 else 0.0))
            dV[:, i, k] = (ci**a) * ((c * (cj**b) * (ck**(c - 1)) if c > 0 else 0.0)
                                     + (b * (cj**c) * (ck**(b - 1)) if b > 0 else 0.0))
    V_fields.append((V, dV))

p_exps = [1.7, 2.0, 2.3, 3.5, 4.5, 6.0, 8.0]
basis_eps, basis_p, basis_un = [], [], []
for V, dV in V_fields:
    dV_n = np.einsum("mik,mk->mi", dV, N_vec)
    for p in p_exps:
        G = -p * V[:, :, None] * N_vec[:, None, :] + dV - dV_n[:, :, None] * N_vec[:, None, :]
        basis_eps.append(0.5 * (G + np.swapaxes(G, 1, 2)))
        basis_p.append(p)
        basis_un.append(np.einsum("mi,mi->m", V, N_vec))

basis_sig = [apply_C_cubic(e) for e in basis_eps]
N_b = len(basis_eps)
K_mat = np.zeros((N_b, N_b))
f_vec = np.zeros(N_b)
for a in range(N_b):
    f_vec[a] = np.sum(W_S2 * basis_un[a])
    for b in range(a, N_b):
        val = (1.0 / (basis_p[a] + basis_p[b] - 1.0)) * np.sum(
            W_S2 * np.einsum("mij,mij->m", basis_eps[a], basis_sig[b])
        )
        K_mat[a, b] = K_mat[b, a] = val

U_s, s_val, Vt_s = np.linalg.svd(K_mat)
keep = s_val > 1e-10 * s_val[0]
c_sol = Vt_s[keep].T @ ((U_s[:, keep].T @ f_vec) / s_val[keep])
sig_wall = sum(c_sol[a] * basis_sig[a] for a in range(N_b))
traction = np.einsum("mij,mj->mi", sig_wall, N_vec)
bc_rms = np.sqrt(np.sum(W_S2 * np.sum((traction + N_vec)**2, axis=-1)) / (4.0 * np.pi))
assert bc_rms < 1.5e-3, f"Cubic Galerkin BC RMS too high: {bc_rms}"

sig_m_wall = (sig_wall[:, 0, 0] + sig_wall[:, 1, 1] + sig_wall[:, 2, 2]) / 3.0
s_dev = sig_wall - sig_m_wall[:, None, None] * np.eye(3)[None, :, :]
sig_vM_max = float(np.max(np.sqrt(1.5 * np.einsum("mij,mij->m", s_dev, s_dev))))

slip_planes = [np.array([1, 1, 1]), np.array([-1, 1, 1]), np.array([1, -1, 1]), np.array([1, 1, -1])]
max_rss_111, sig_m_at_rss, max_cl_111 = 0.0, 0.0, 0.0
for pl in slip_planes:
    m_hat = pl / np.linalg.norm(pl)
    max_cl_111 = max(max_cl_111, float(np.max(np.einsum("i,mij,j->m", m_hat, sig_wall, m_hat))))
    for d_idx in range(3):
        s = pl.astype(float).copy()
        s[d_idx] = -2.0 * pl[d_idx]
        s_hat = s / np.linalg.norm(s)
        rss = np.abs(np.einsum("i,mij,j->m", s_hat, sig_wall, m_hat))
        idx_m = int(np.argmax(rss))
        if rss[idx_m] > max_rss_111:
            max_rss_111 = float(rss[idx_m])
            sig_m_at_rss = float(sig_m_wall[idx_m])

P_cub_schmid = TAU_0_PBE / max_rss_111
P_cub_vM = np.sqrt(3.0) * TAU_0_PBE / sig_vM_max
P_cub_cleav = SIG_T_PBE / max_cl_111
assert sig_m_at_rss > 0.0, "Mean stress at max-{111}<11-2> RSS point should remain tensile"
assert P_cub_schmid < 130.0 and P_cub_vM < 107.0
print(f"\n3B. Exact 3D cubic-anisotropic single-crystal diamond (A={A_ZENER:.3f}, BC RMS={bc_rms:.2e}):")
print(f"  {{111}}<11-2> Schmid: tau/P={max_rss_111:.5f} -> P_max={P_cub_schmid:.2f} GPa (sig_m/P={sig_m_at_rss:+.5f}, tensile!)")
print(f"  von Mises           : vM/P ={sig_vM_max:.5f} -> P_max={P_cub_vM:.2f} GPa")
print(f"  [111] cleavage      : s111/P={max_cl_111:.5f} -> P_max={P_cub_cleav:.2f} GPa")

# 3C. Finite-strain third-order hyperelastic thick-walled diamond sphere (Liao et al. arXiv:2104.02954 Table II)
C111, C112, C123, C144, C155, C456 = -5912.0, -1646.0, 642.0, -241.0, -2757.0, -1808.0
B0_prime_toec = -(C111 + 6.0 * C112 + 2.0 * C123) / (9.0 * B_D)
assert abs(B0_prime_toec - 3.65) < 0.02

def W3_cubic(E):
    e11, e22, e33 = E[0, 0], E[1, 1], E[2, 2]
    e12, e13, e23 = E[0, 1], E[0, 2], E[1, 2]
    return ((1/6)*C111*(e11**3 + e22**3 + e33**3)
            + 0.5*C112*(e11**2*(e22+e33) + e22**2*(e11+e33) + e33**2*(e11+e22))
            + C123*e11*e22*e33
            + 2*C144*(e11*e23**2 + e22*e13**2 + e33*e12**2)
            + 2*C155*((e22+e33)*e23**2 + (e11+e33)*e13**2 + (e11+e22)*e12**2)
            + 8*C456*e12*e23*e13)

def avg_W3_iso(E0):
    al = np.linspace(0, 2*np.pi, 10, endpoint=False)
    ga = np.linspace(0, 2*np.pi, 10, endpoint=False)
    cbt, wbt = np.polynomial.legendre.leggauss(10)
    sbt = np.sqrt(1.0 - cbt**2)
    tot, wtot = 0.0, 0.0
    for a in al:
        ca, sa = np.cos(a), np.sin(a)
        Rz1 = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
        for cb, sb, wb in zip(cbt, sbt, wbt):
            Ry = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
            for g in ga:
                cg, sg = np.cos(g), np.sin(g)
                Rz2 = np.array([[cg, -sg, 0], [sg, cg, 0], [0, 0, 1]])
                R = Rz1 @ Ry @ Rz2
                tot += wb * W3_cubic(R @ E0 @ R.T)
                wtot += wb
    return tot / wtot

E_tests = [np.diag([1.0, 1.0, 1.0]), np.diag([1.0, 0.0, 0.0]), np.diag([2.0, -1.0, -1.0])]
M_abc = [[np.trace(E @ E @ E)/3.0, np.trace(E)*np.trace(E @ E), np.trace(E)**3/3.0] for E in E_tests]
A_L, B_L, C_L = np.linalg.solve(M_abc, [avg_W3_iso(E) for E in E_tests])
lam_L, mu_L = B_D - (2.0 / 3.0) * G_VRH, G_VRH

def cauchy_stresses_toec(lr, lt):
    Er, Et = 0.5 * (lr**2 - 1.0), 0.5 * (lt**2 - 1.0)
    I1, I2 = Er + 2.0 * Et, Er**2 + 2.0 * Et**2
    Sr = lam_L*I1 + 2.0*mu_L*Er + A_L*Er**2 + B_L*(I2 + 2.0*I1*Er) + C_L*I1**2
    St = lam_L*I1 + 2.0*mu_L*Et + A_L*Et**2 + B_L*(I2 + 2.0*I1*Et) + C_L*I1**2
    return (lr / lt**2) * Sr, (1.0 / lr) * St, lr * Sr, lt * St

def solve_lr_toec(lt, Pr_t):
    # Fast exact Newton solver with analytic derivative (fallback brentq if needed)
    Et = 0.5 * (lt * lt - 1.0)
    lr = 1.0
    for _ in range(12):
        Er = 0.5 * (lr * lr - 1.0)
        I1 = Er + 2.0 * Et
        I2 = Er * Er + 2.0 * Et * Et
        Sr = lam_L*I1 + 2.0*mu_L*Er + A_L*Er*Er + B_L*(I2 + 2.0*I1*Er) + C_L*I1*I1
        f = lr * Sr - Pr_t
        if abs(f) < 1e-13:
            return lr
        dSr_dEr = lam_L + 2.0*mu_L + 2.0*A_L*Er + B_L*(4.0*Er + 2.0*I1) + 2.0*C_L*I1
        df_dlr = Sr + lr * lr * dSr_dEr
        lr -= f / df_dlr
    return brentq(lambda x: cauchy_stresses_toec(x, lt)[2] - Pr_t, 0.72, 1.10, xtol=1e-13)

def finite_strain_diamond(P_t, R_out):
    def shoot(u_out):
        def rhs(s, y):
            lt, Pr_v = y
            lr = solve_lr_toec(lt, Pr_v)
            _, _, _, Pt_v = cauchy_stresses_toec(lr, lt)
            return [lr - lt, 2.0 * (Pt_v - Pr_v)]
        sol = solve_ivp(rhs, (np.log(R_out), 0.0), [1.0 + u_out, 0.0], rtol=1e-9, atol=1e-11)
        lt_in, Pr_in = sol.y[:, -1]
        lr_in = solve_lr_toec(lt_in, Pr_in)
        sr, st, _, _ = cauchy_stresses_toec(lr_in, lt_in)
        return -sr - P_t, (lr_in, lt_in, sr, st)
    eta = R_out**(-3)
    ug = (P_t / (1.0 - eta)) * (1.0 / (3.0 * B_D) + 1.0 / (4.0 * G_VRH)) * eta
    u_sol = brentq(lambda u: shoot(u)[0], 0.2 * ug, 2.5 * ug, xtol=1e-11)
    return shoot(u_sol)[1]

print(f"\n3C. Finite-strain third-order hyperelastic diamond sphere (Liao et al. 2104.02954, B0'={B0_prime_toec:.3f}):")
for R_out in [3.0, 15.0]:
    P_nl = brentq(lambda P: 0.5*(finite_strain_diamond(P, R_out)[3] - finite_strain_diamond(P, R_out)[2]) - TAU_0_PBE, 100.0, 150.0, xtol=1e-3)
    lr, lt, sr, st = finite_strain_diamond(P_nl, R_out)
    sm = (sr + 2.0 * st) / 3.0
    P_lin = P_TR_PBE * (1.0 - R_out**(-3))
    assert P_nl < 132.0
    print(f"  R_out/R_in={R_out:4.1f}: P_Tresca={P_nl:.2f} GPa (linear={P_lin:.2f} GPa, {(P_nl/P_lin-1)*100:+.2f}%), sig_m={sm:+.2f} GPa")

# 3D. Elastic-rebound decompression drop (P_syn -> P_rec)
A_GENG = [1.0683, 19.1824, -36.3776, 28.5165, -10.6068, 1.5224]
def P_H_geng(rs):
    return 10.0**sum(A_GENG[n] * rs**n for n in range(6))

def rs_H_from_P(P_gpa):
    return brentq(lambda rs: P_H_geng(rs) - P_gpa, 0.5, 2.0)

def V_H_from_P(P_gpa):
    rs = rs_H_from_P(P_gpa)
    return (4.0 * np.pi / 3.0) * (rs * A_BOHR)**3

B0_KUNC, BP_KUNC = 444.8, 3.65
ETA_KUNC = 1.5 * BP_KUNC - 3.0
def P_diam_kunc(X):
    return 3.0 * B0_KUNC * X**(-3.5) * (1.0 - X) * np.exp(ETA_KUNC * (1.0 - X))

def Vrel_diam_from_P(P_gpa):
    X = brentq(lambda x: P_diam_kunc(x) - P_gpa, 0.4, 1.0)
    return X**3

print("\n3D. Elastic-rebound decompression drop (stress-free diamond capsule sealed at P_syn, unloaded to P_ext=0):")
for P_syn in [250, 350, 500, 577, 1000, 1500]:
    VH_s = V_H_from_P(P_syn)
    Vd = Vrel_diam_from_P(P_syn)
    recs = {}
    for rr in [2.0, 3.0, 1e9]:
        eta = rr**(-3)
        def eq_u(Pr):
            u_rel = (Pr / (1.0 - eta)) * (1.0 / (4.0 * G_VRH) + eta / (3.0 * B0_KUNC))
            return V_H_from_P(Pr) - (VH_s / Vd) * (1.0 + u_rel)**3
        recs[rr] = brentq(eq_u, 45.0, P_syn)
    assert recs[1e9] < 150.0, "Even P_syn=1500 GPa stays below P_spinodal=200 GPa!"
    print(f"  P_syn={P_syn:4d} GPa (diam V/V0={Vd:.4f}): P_rec = {recs[2.0]:5.1f} (r2/r1=2) | "
          f"{recs[3.0]:5.1f} (r2/r1=3) | {recs[1e9]:5.1f} GPa (r2/r1->inf)")

# 3E. Strength-criterion-conditional Cauchy-equilibrium autofrettage bounds
# (Independent of elastic/plastic deformation history; explicitly CONDITIONAL on
#  spherical static equilibrium + assumed shear/tensile failure criterion!)
p_f10 = np.array([0.0, 20.0, 40.0, 60.0, 80.0, 100.0, 120.0, 140.0, 160.0])
tau_f10 = np.array([93.6, 103.5, 111.5, 119.5, 126.5, 131.5, 135.5, 139.0, 142.6])
res_pad = minimize(lambda ab: np.sum((93.6 + ab[0]*p_f10/(1.0 + ab[1]*p_f10) - tau_f10)**2),
                   [0.5, 0.005], bounds=[(0.1, 2.0), (0.0, 0.05)])
a_pad, b_pad = res_pad.x
rms_pad = np.sqrt(res_pad.fun / len(p_f10))
assert rms_pad < 0.6
mu_sec = (142.6 - 93.6) / 160.0

def make_tau_fn(mode):
    if mode == "const_PBE": return lambda p: TAU_0_PBE
    if mode == "const_LDA": return lambda p: TAU_0_LDA
    if mode == "concave_tan":
        t160 = 93.6 + a_pad * 160.0 / (1.0 + b_pad * 160.0)
        s160 = a_pad / (1.0 + b_pad * 160.0)**2
        def fn(p):
            if p <= 0.0: return 93.6
            if p <= 160.0: return 93.6 + a_pad * p / (1.0 + b_pad * p)
            return t160 + s160 * (p - 160.0)
        return fn
    if mode == "linear_sec":
        return lambda p: 93.6 + mu_sec * max(p, 0.0)
    raise ValueError(mode)

# Yield factor c_y: Tresca -> (st + pr) <= 2*tau (c_y=2.0); von Mises -> |st + pr| <= sqrt(3)*tau (c_y=sqrt(3))
def max_hoop(pr, sig_T, tau_fn, c_y=2.0):
    if (sig_T + pr) <= c_y * tau_fn((pr - 2.0 * sig_T) / 3.0):
        return sig_T
    return brentq(lambda st: (st + pr) - c_y * tau_fn((pr - 2.0*st)/3.0), -2.0*pr - 800.0, sig_T, xtol=1e-12)

def solve_autofrettage(P_t, sig_T, mode, c_y=2.0, check_integrals=False):
    tf = make_tau_fn(mode)
    def rhs(u, y):
        pr = y[0]
        return [2.0 * (max_hoop(pr, sig_T, tf, c_y) + pr)]
    def ev(u, y): return y[0] - P_t
    ev.terminal, ev.direction = True, 1
    sol = solve_ivp(rhs, (0.0, 6.0), [0.0], events=ev, rtol=1e-11, atol=1e-12, max_step=0.01)
    u_end = float(sol.t_events[0][0])
    ratio = float(np.exp(u_end))
    st_in = max_hoop(P_t, sig_T, tf, c_y)
    p_in = (P_t - 2.0 * st_in) / 3.0
    if check_integrals:
        us = np.linspace(0.0, u_end, 2001)
        sol_d = solve_ivp(rhs, (0.0, u_end), [0.0], t_eval=us, rtol=1e-11, atol=1e-12)
        prs = sol_d.y[0]
        sts = np.array([max_hoop(pr, sig_T, tf, c_y) for pr in prs])
        rs = ratio * np.exp(-us)
        mean_st_num = np.trapezoid(2.0 * sts * rs**2, us) / (ratio**2 - 1.0)
        mean_st_exact = P_t / (ratio**2 - 1.0)
        sms = (2.0 * sts - prs) / 3.0
        mean_sm_num = np.trapezoid(3.0 * sms * rs**3, us) / (ratio**3 - 1.0)
        mean_sm_exact = P_t / (ratio**3 - 1.0)
        assert abs(mean_st_num - mean_st_exact) < 1e-4, f"Equatorial mean hoop mismatch: {mean_st_num} vs {mean_st_exact}"
        assert abs(mean_sm_num - mean_sm_exact) < 1e-4, f"Volume mean stress mismatch: {mean_sm_num} vs {mean_sm_exact}"
    return ratio, ratio**3 - 1.0, st_in, p_in

print(f"\n3E. Strength-criterion-conditional Cauchy-equilibrium autofrettage bounds (Pade fit RMS={rms_pad:.2f} GPa to 1810.11775 Fig. 10b):")
# Verify closed-form Theorem 4A (both Tresca c_y=2 and von Mises c_y=sqrt(3)) against ODE solver to < 1e-8
# and verify exact global integral equilibrium identities Eq. (10a)
for cy_chk in [2.0, np.sqrt(3.0)]:
    for P_t in [250.0, 500.0, 577.0]:
        r_ode, _, _, _ = solve_autofrettage(P_t, SIG_T_PBE, "const_PBE", c_y=cy_chk, check_integrals=True)
        r_cf = np.sqrt(cy_chk * TAU_0_PBE / SIG_T_PBE) * np.exp((P_t - (cy_chk * TAU_0_PBE - SIG_T_PBE)) / (2.0 * cy_chk * TAU_0_PBE))
        assert abs(r_ode - r_cf) < 1e-8

for mlabel, sT, mode, cy in [
    ("Tresca Const PBE (93.6/92.4)",  SIG_T_PBE,     "const_PBE",   2.0),
    ("Tresca Const LDA (95.0/95.0)",  SIG_T_LDA,     "const_LDA",   2.0),
    ("Tresca Concave+tan (92.4)",     SIG_T_PBE,     "concave_tan", 2.0),
    ("Tresca Linear secant (92.4)",   SIG_T_PBE,     "linear_sec",  2.0),
    ("vMises Const PBE (93.6/92.4)",  SIG_T_PBE,     "const_PBE",   np.sqrt(3.0)),
    ("vMises Concave+tan (92.4)",     SIG_T_PBE,     "concave_tan", np.sqrt(3.0)),
    ("Tresca Concave+tan (126.0)",    SIG_T_111_MAX, "concave_tan", 2.0),
    ("Tresca Concave+tan (30.0 def)", 30.0,          "concave_tan", 2.0),
]:
    tf = make_tau_fn(mode)
    P_comp = brentq(lambda P: max_hoop(P, sT, tf, cy), 50.0, 450.0)
    print(f"  Model {mlabel:<30} (net compressive sig_tt(r1)<0 above P_comp={P_comp:.1f} GPa):")
    for P_t in [200, 250, 315, 500, 577]:
        chk = (P_t == 500)
        rr, vv, sti, pi = solve_autofrettage(P_t, sT, mode, cy, check_integrals=chk)
        mean_st = P_t / (rr**2 - 1.0)
        print(f"    P={P_t:3d} GPa: r2/r1>={rr:5.3f}, V_s/V_c>={vv:6.2f}x, sig_tt(r1)<={sti:+6.1f}, "
              f"p_m(r1)>={pi:5.1f}, <sig_tt>_A={mean_st:5.1f} GPa")
        if P_t >= 315:
            assert sti < -35.0, "Mandatory compressive hoop prestress required for P >= 315 GPa under all tested criteria!"

# Verify von Mises is strictly tighter than Tresca for identical pure-shear calibration
r_tr500, _, _, _ = solve_autofrettage(500.0, SIG_T_PBE, "concave_tan", 2.0)
r_vm500, _, _, _ = solve_autofrettage(500.0, SIG_T_PBE, "concave_tan", np.sqrt(3.0))
assert r_vm500 > r_tr500, "von Mises calibrated to pure shear must require thicker shell than Tresca!"

# ============================================================================
# SECTION 4: SINGLE-MODE HARMONIC INVERTED-PARABOLA MODEL ESTIMATES &
#            ANHARMONIC QUANTUM TDSE DEMONSTRATION OF MODEL BREAKDOWN
# ============================================================================
print("\n" + "=" * 80)
print("[4] Single-Mode Harmonic Model Estimates (T -> 0) & Anharmonic Breakdown")
print("=" * 80)

DELTA_Q = 0.50e-10  # 0.50 A pairing displacement
MU_H = 0.5 * M_P
S0_ZPM = 0.20e-10   # 0.20 A representative ZP width (cf. Borinaga 1602.06877 3D single-proton RMS at 500 GPa)
K_REF_CL = MU_H * (2.0 * np.pi * C_CM * 1500.0)**2  # isotope-independent Born-Oppenheimer reference stiffness (66.74 N/m)
S_CL10 = np.sqrt(K_B * 10.0 / K_REF_CL)             # 0.01438 A classical 10 K RMS amplitude (same for H and D)
assert abs(S_CL10 * 1e10 - 0.01438) < 1e-4

# Exact analytical gamma -> 0+ free-particle spreading limits of Eqs. (12)-(13)
t_free_opt_fs = (MU_H * DELTA_Q**2 / HBAR) * 1e15
t_free_zpm_fs = (2.0 * MU_H * S0_ZPM / HBAR) * np.sqrt(DELTA_Q**2 - S0_ZPM**2) * 1e15
assert abs(t_free_opt_fs - 19.8258) < 0.01
assert abs(t_free_zpm_fs - 14.5365) < 0.01
print(f"4A. Single-mode harmonic inverted-parabola estimates (Delta_q = 0.50 A, sigma_cl(10 K) = {S_CL10*1e10:.4f} A; NOT real-crystal universal bounds):")
print(f"    Exact gamma->0+ free-spreading limits: t_opt(0+) = mu*Delta_q^2/hbar = {t_free_opt_fs:.3f} fs (sigma_0* = {DELTA_Q/np.sqrt(2)*1e10:.3f} A), "
      f"t_ZPM(0+) = {t_free_zpm_fs:.3f} fs (sigma_0 = 0.20 A)")

t_opt_by_nu = {}
t_cl10_H1500 = None
t_cl10_D1500 = None
for label, nu_cm, mass, sig0_A in [
    ("AIRSS 0-GPa H (5000 cm^-1, 1705.04900)",              5000.0, M_P, 0.20),
    ("I4_1/amd H, 0 GPa (1900 cm^-1, 1705.04900/1709.05300)", 1900.0, M_P, 0.20),
    ("I4_1/amd H, 0 GPa (1500 cm^-1, 1705.04900/1709.05300)", 1500.0, M_P, 0.20),
    ("I4_1/amd D, 0 GPa (1500/sqrt(2) cm^-1)",              1500.0/np.sqrt(2.0), M_D, 0.20/2**0.25),
    ("Mid-spinodal H (1000 cm^-1)",                         1000.0, M_P, 0.20),
    ("Weak-instability H (500 cm^-1)",                       500.0, M_P, 0.20),
    ("Near-spinodal H (200 cm^-1; quad. model unreliable)",  200.0, M_P, 0.20),
    ("Near-spinodal H (100 cm^-1; quad. model unreliable)",  100.0, M_P, 0.20),
    ("Spinodal limit H (10 cm^-1; quad. model invalid)",      10.0, M_P, 0.20),
    ("Spinodal limit H (1 cm^-1 -> free-spreading limit)",     1.0, M_P, 0.20),
]:
    mu = 0.5 * mass
    gamma = 2.0 * np.pi * C_CM * nu_cm
    ell_q = np.sqrt(HBAR / (2.0 * mu * gamma))
    t_opt = (1.0 / (2.0 * gamma)) * np.arcsinh((DELTA_Q / ell_q)**2) * 1e15
    s0 = sig0_A * 1e-10
    lp = HBAR / (2.0 * mu * gamma * s0)
    t_zpm = (1.0 / gamma) * np.arcsinh(np.sqrt((DELTA_Q**2 - s0**2) / (s0**2 + lp**2))) * 1e15
    t_cl10 = (1.0 / gamma) * np.arccosh(DELTA_Q / S_CL10) * 1e15
    assert t_zpm <= t_opt + 1e-12, "Within 1D inverted parabola, fixed-sigma0 time <= optimal-width time"
    assert t_opt < t_cl10, "Within 1D inverted parabola, T=0 quantum spreading < classical 10 K"
    if mass == M_P:
        t_opt_by_nu[nu_cm] = t_opt
        if nu_cm == 1500.0:
            t_cl10_H1500 = t_cl10
    else:
        t_cl10_D1500 = t_cl10
    print(f"  {label:<55}: 1/g={1e15/gamma:7.2f} fs | t_opt={t_opt:6.2f} fs | t_ZPM={t_zpm:5.2f} fs | t_cl(10K)={t_cl10:8.2f} fs")

# Verify exact classical isotope mass scaling (t_cl(D) = sqrt(2) * t_cl(H) under Born-Oppenheimer equipartition)
assert abs(t_cl10_D1500 - np.sqrt(2.0) * t_cl10_H1500) < 1e-9

# Explicit verification of reviewer point 2 numbers (200 cm^-1 -> ~15.81 fs, gamma->0+ -> ~19.83 fs)
assert abs(t_opt_by_nu[200.0] - 15.811) < 0.01, f"Expected ~15.81 fs at 200 cm^-1, got {t_opt_by_nu[200.0]}"
assert abs(t_opt_by_nu[1.0] - t_free_opt_fs) < 1e-3, "Must converge to exact mu*Delta_q^2/hbar free-spreading limit!"

print("\n  Displacement-threshold sensitivity (Delta_q = 0.40, 0.50, 0.60 A):")
for dq_A in [0.40, 0.50, 0.60]:
    dq = dq_A * 1e-10
    vals = [(1.0/(2.0*2*np.pi*C_CM*nu))*np.arcsinh((2*MU_H*2*np.pi*C_CM*nu/HBAR)*dq**2)*1e15 for nu in [1900.0, 1500.0, 200.0]]
    t0 = (MU_H * dq**2 / HBAR) * 1e15
    print(f"    Delta_q={dq_A:.2f} A: 1900 cm^-1->{vals[0]:.2f} fs | 1500 cm^-1->{vals[1]:.2f} fs | 200 cm^-1->{vals[2]:.2f} fs | 0+->{t0:.2f} fs")

# 4B. Illustrative 1D Landau-quartic toy TDSE check (NOT a DFT potential of metallic H)
def tdse_1d_propagate(nu_cm, alpha=0.0, s0_A=0.20, t_max_fs=60.0, dt_fs=0.05, dq_target_A=0.50, L_A=8.0, N=1024):
    g = 2.0 * np.pi * C_CM * nu_cm
    L = L_A * 1e-10
    q = np.linspace(-L/2, L/2, N, endpoint=False)
    dq = q[1] - q[0]
    k = 2.0 * np.pi * np.fft.fftfreq(N, d=dq)
    T_k = (HBAR * k)**2 / (2.0 * MU_H)
    V = -0.5 * MU_H * g**2 * q**2 + 0.25 * alpha * q**4
    edge_mask = np.abs(q) > 0.4 * L
    s0 = s0_A * 1e-10
    psi = (2.0 * np.pi * s0**2)**(-0.25) * np.exp(-q**2 / (4.0 * s0**2)) + 0j
    psi /= np.sqrt(np.sum(np.abs(psi)**2) * dq)
    dt = dt_fs * 1e-15
    expV_half = np.exp(-0.5j * V * dt / HBAR)
    expT = np.exp(-1.0j * T_k * dt / HBAR)
    nsteps = int(round(t_max_fs / dt_fs))
    t_cross, max_rms, max_edge_prob = None, s0_A, 0.0
    prev_rms_A = s0_A
    for step in range(1, nsteps + 1):
        psi *= expV_half
        psi = np.fft.ifft(np.fft.fft(psi) * expT)
        psi *= expV_half
        prob = np.abs(psi)**2
        edge_p = float(np.sum(prob[edge_mask]) * dq)
        if edge_p > max_edge_prob:
            max_edge_prob = edge_p
        rms_A = float(np.sqrt(np.sum(prob * q**2) * dq) * 1e10)
        if rms_A > max_rms:
            max_rms = rms_A
        if t_cross is None and rms_A >= dq_target_A:
            frac = (dq_target_A - prev_rms_A) / max(rms_A - prev_rms_A, 1e-30)
            t_cross = (step - 1 + frac) * dt_fs
            if alpha == 0.0:
                break
        prev_rms_A = rms_A
    norm_err = abs(float(np.sum(np.abs(psi)**2) * dq) - 1.0)
    assert norm_err < 1e-11, f"TDSE norm drift {norm_err}"
    assert max_edge_prob < 1e-8, f"TDSE periodic boundary contamination {max_edge_prob}"
    return t_cross, max_rms, max_edge_prob

g_ref_1900 = 2.0 * np.pi * C_CM * 1900.0
ALPHA_QUARTIC = MU_H * g_ref_1900**2 / (0.60e-10)**2  # 18.57 eV/A^4 (q_min = 0.60 A, V_min = -0.60 eV/pair at 1900 cm^-1)
V_MIN_1900_EV = -0.25 * (MU_H * g_ref_1900**2)**2 / ALPHA_QUARTIC / EV_J
print(f"\n4B. Illustrative 1D Landau-quartic toy TDSE check (NOT a DFT potential of metallic H; demonstrates anharmonic breakdown of Eq. 13):")
print(f"    Fixed alpha={ALPHA_QUARTIC/EV_J*1e-40:.2f} eV/A^4 (calibrated to q_min=0.60 A, V_min={V_MIN_1900_EV:.2f} eV/pair = {0.5*V_MIN_1900_EV:.2f} eV/H at 1900 cm^-1):")
for nu_cm in [1900.0, 1500.0, 1000.0, 500.0, 200.0, 0.0]:
    g = 2.0 * np.pi * C_CM * nu_cm
    if nu_cm > 0.0:
        lp = HBAR / (2.0 * MU_H * g * S0_ZPM)
        t_an = (1.0 / g) * np.arcsinh(np.sqrt((DELTA_Q**2 - S0_ZPM**2) / (S0_ZPM**2 + lp**2))) * 1e15
        t_opt_v = t_opt_by_nu[nu_cm]
    else:
        t_an = t_free_zpm_fs
        t_opt_v = t_free_opt_fs
    t_pure, _, _ = tdse_1d_propagate(nu_cm, alpha=0.0, t_max_fs=30.0)
    assert t_pure is not None and abs(t_pure - t_an) < 0.005, f"TDSE pure mismatch at {nu_cm}: {t_pure} vs {t_an}"
    t_anh, max_anh, _ = tdse_1d_propagate(nu_cm, alpha=ALPHA_QUARTIC, t_max_fs=60.0)
    qmin_A = np.sqrt(MU_H * g**2 / ALPHA_QUARTIC) * 1e10
    if nu_cm in (1900.0, 1500.0):
        assert t_anh is not None and t_anh > t_opt_v, "Quartic restoring force must exceed Eq. (13) t_opt!"
    else:
        assert t_anh is None and max_anh < 0.50, "Quartic anharmonicity arrests collapse near spinodal!"
    t_anh_str = f"{t_anh:5.2f} fs" if t_anh is not None else "BOUNDED"
    print(f"  nu={nu_cm:6.1f} cm^-1 | Eq.(12)={t_an:5.2f} fs (TDSE={t_pure:5.2f} fs) | Eq.(13) t_opt={t_opt_v:5.2f} fs | "
          f"Quartic (q_min={qmin_A:.3f} A): {t_anh_str:>8} (max_rms={max_anh:.3f} A)")

# Fixed-q_min = 0.60 A (> Delta_q = 0.50 A) test at 1500 cm^-1 + fine-grid convergence check
g_1500 = 2.0 * np.pi * C_CM * 1500.0
ALPHA_QMIN060_1500 = MU_H * g_1500**2 / (0.60e-10)**2
V_MIN_1500_EV = -0.25 * (MU_H * g_1500**2)**2 / ALPHA_QMIN060_1500 / EV_J
t_anh_1500_q060, max_1500_q060, _ = tdse_1d_propagate(1500.0, alpha=ALPHA_QMIN060_1500, t_max_fs=60.0)
assert t_anh_1500_q060 is not None and t_anh_1500_q060 > t_opt_by_nu[1500.0]
t_anh_1900_coarse, _, _ = tdse_1d_propagate(1900.0, alpha=ALPHA_QUARTIC, t_max_fs=12.0, dt_fs=0.05, L_A=8.0, N=1024)
t_anh_1900_fine, _, _ = tdse_1d_propagate(1900.0, alpha=ALPHA_QUARTIC, t_max_fs=12.0, dt_fs=0.01, L_A=12.0, N=1536)
assert abs(t_anh_1900_fine - t_anh_1900_coarse) < 0.002, f"TDSE grid convergence mismatch: {t_anh_1900_fine} vs {t_anh_1900_coarse}"
print(f"    Fixed-q_min=0.60 A (> Delta_q) at 1500 cm^-1 (alpha={ALPHA_QMIN060_1500/EV_J*1e-40:.2f} eV/A^4, V_min={V_MIN_1500_EV:.2f} eV/pair): "
      f"TDSE={t_anh_1500_q060:.2f} fs > t_opt={t_opt_by_nu[1500.0]:.2f} fs")
print(f"    TDSE grid-convergence check (1900 cm^-1 quartic): L=8 A/N=1024/dt=0.05 fs -> {t_anh_1900_coarse:.4f} fs vs "
      f"L=12 A/N=1536/dt=0.01 fs -> {t_anh_1900_fine:.4f} fs (diff={abs(t_anh_1900_fine-t_anh_1900_coarse):.5f} fs; edge_prob < 1e-8)")

print("\n4C. Above-spinodal barrier at P=315 GPa (V_b = 0.03 eV/H = 348.1 K, pair barrier V_pair = 2*V_b = 0.06 eV, Geng 1010.3392 / 1803.11418):")
V_b = 0.03 * EV_J
V_pair = 2.0 * V_b
for d_A in [0.15, 0.20, 0.25]:
    omega_b = np.sqrt((V_pair * np.pi**2 / (2.0 * (d_A * 1e-10)**2)) / (0.5 * M_P))
    T_c = HBAR * omega_b / (2.0 * np.pi * K_B)
    S_E = 8.0 * V_pair / (HBAR * omega_b)
    assert T_c > 300.0
    print(f"  d={d_A:.2f} A: omega_b={omega_b/(2*np.pi*C_CM):6.1f} cm^-1, T_c={T_c:5.1f} K, exact pair S_E/hbar={S_E:.2f}")

# ============================================================================
# SECTION 5: CONDITIONAL EXPERIMENTAL DIAGNOSTICS (H EOS + DIAMOND F2g RAMAN)
# ============================================================================
print("\n" + "=" * 80)
print("[5] Conditional Experimental Diagnostics (H EOS 1010.3392 + Diamond F2g 0304692)")
print("=" * 80)

def kunc_Vrel_omega(P_hydro):
    X = brentq(lambda x: P_diam_kunc(x) - P_hydro, 0.65, 1.16)
    Vrel = X**3
    dw_rel = (1.00 / 0.80) * (Vrel**(-0.80) - 1.0)
    return Vrel, 1332.5 * (1.0 + dw_rel)

print("5A. Atomic H EOS benchmarks (Geng 1010.3392 Eq. 5):")
for P_v in [200, 250, 315, 500, 577]:
    rs = rs_H_from_P(P_v)
    v = V_H_from_P(P_v)
    rho = 1.00794 / (N_A * v * 1e-24)
    print(f"  P={P_v:3d} GPa: r_s={rs:.4f} a_B, V={v:.4f} A^3/H, rho={rho:.3f} g/cm^3")

print("\n5B. Outer-wall diamond F2g Raman shift: assigned-tension benchmarks (hydrostatic-equivalent triplet-centroid estimate; neglects deviatoric singlet-doublet splitting):")
for tag, sig_tt in [
    ("Assigned strength-limit outer wall (sigma_tt=+92.4 GPa, p=-61.6 GPa; V/V0>1.10 extrap!)", 92.4),
    ("Assigned tensile outer wall        (sigma_tt=+45.0 GPa, p=-30.0 GPa)", 45.0),
]:
    vrel, w = kunc_Vrel_omega(-2.0 * sig_tt / 3.0)
    print(f"  {tag}: V/V0={vrel:.4f}, omega={w:7.1f} cm^-1 (Delta={w - 1332.5:+6.1f} cm^-1)")

print("\n5C. Exact constitutive-independent thick-shell equilibrium averages vs r2/r1 (<sig_tt>_A -> 0, <sig_m>_V -> 0; hydrostatic-equivalent centroid shifts):")
for P_v, rlist in [
    (250, [2.15, 3.0, 4.0, 5.0, 10.0, 20.0]),
    (500, [3.15, 4.20, 5.0, 10.0, 20.0]),
    (577, [3.53, 5.16, 10.0, 20.0]),
]:
    print(f"  P_local = {P_v} GPa:")
    for rr in rlist:
        mean_st_A = P_v / (rr**2 - 1.0)
        mean_sm_V = P_v / (rr**3 - 1.0)
        _, w_mean_A = kunc_Vrel_omega(-2.0 * mean_st_A / 3.0)
        _, w_vol = kunc_Vrel_omega(-mean_sm_V)
        dw_A = w_mean_A - 1332.5
        dw_V = w_vol - 1332.5
        print(f"    r2/r1={rr:5.2f} (Vs/Vc={rr**3-1:7.1f}x): <sig_tt>_A={mean_st_A:5.2f} GPa (ref dw={dw_A:+6.1f} cm^-1) | "
              f"<sig_m>_V={mean_sm_V:5.2f} GPa (vol-avg dw={dw_V:+6.1f} cm^-1)")
    assert P_v / (20.0**2 - 1.0) < 1.5 and abs(kunc_Vrel_omega(-P_v / (20.0**3 - 1.0))[1] - 1332.5) < 0.3

print("\n5D. Thick-shell-robust inner-wall interface F2g blue shifts (sig_rr(r1)=-P_local exact; hydrostatic-equivalent triplet-centroid estimate, conditional on shear criterion):")
for tag, P_h in [
    ("Inner wall P=250 GPa, Tresca Concave+tan (p>= 81.8 GPa)",  +81.8),
    ("Inner wall P=250 GPa, Tresca Const PBE   (p>=125.2 GPa)", +125.2),
    ("Inner wall P=250 GPa, vMises Concave+tan (p>= 99.1 GPa)",  +99.1),
    ("Inner wall P=250 GPa, vMises Const PBE   (p>=141.9 GPa)", +141.9),
    ("Inner wall P=500 GPa, Tresca Concave+tan (p>=282.3 GPa)", +282.3),
    ("Inner wall P=500 GPa, Tresca Const PBE   (p>=375.2 GPa)", +375.2),
    ("Inner wall P=500 GPa, vMises Concave+tan (p>=306.8 GPa)", +306.8),
    ("Inner wall P=500 GPa, vMises Const PBE   (p>=391.9 GPa)", +391.9),
    ("Inner wall P=577 GPa, Tresca Concave+tan (p>=345.4 GPa)", +345.4),
    ("Inner wall P=577 GPa, vMises Concave+tan (p>=371.4 GPa)", +371.4),
]:
    _, w = kunc_Vrel_omega(P_h)
    print(f"  {tag:<58}: omega={w:7.1f} cm^-1 (Delta={w - 1332.5:+6.1f} cm^-1)")

print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")
sys.exit(0)
