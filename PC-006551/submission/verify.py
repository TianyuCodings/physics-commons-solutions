#!/usr/bin/env python3
"""
Offline verification script for Physics Commons PC-6551 (PC-006551):
"Recovery of metastable solid atomic metallic hydrogen at near-zero sample pressure"

Dependencies: Python 3 stdlib, numpy, scipy only. Zero network calls.
Reproduces every quantitative table, bound, ODE solution, and assertion in SOLUTION.md.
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
print("PC-6551 VERIFICATION SUITE")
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

# Check consistency between Xu et al. corrected PBE graphene (65.17) and Isaacs & Marianetti (63.96)
C_PBE_EL = 2.0 * (135.0 / np.sqrt(2.0)) * 0.335   # 63.9578 GPa*nm
C_PBE_K1 = 2.0 * (125.9 / np.sqrt(2.0)) * 0.335   # 59.6466 GPa*nm
C_BN_EL = 2.0 * (118.2 / np.sqrt(2.0)) * 0.333    # 55.6643 GPa*nm
C_BN_K1 = 2.0 * (114.1 / np.sqrt(2.0)) * 0.333    # 53.7335 GPa*nm
C_LDA_EL = 2.0 * (48.3 / np.sqrt(2.0))            # 68.3065 GPa*nm (1004.1849)
C_LDA_K1 = 2.0 * (45.4 / np.sqrt(2.0))            # 64.2053 GPa*nm (1004.1849)
C_HSE_EL = C_PBE_EL * (151.0 / 145.0)             # 66.6043 GPa*nm (+4.1% from Xu Fig. S1)
C_EXP_LEE = 2.0 * 42.0                            # 84.0000 GPa*nm (Lee et al. Science 2008)

assert abs(65.17 - C_PBE_EL) / C_PBE_EL < 0.02
assert abs(57.27 - C_BN_EL) / C_BN_EL < 0.03

# Exact 4-parameter PBE graphene constitutive curve matching Isaacs & Marianetti (1311.1497)
# T(e) = K2D*e + c2*e^2 + c3*e^3 + c4*e^4, where e = lam - 1
K2D_GR = 413.0  # N/m = (C11+C12)*h0 ~ 1240*0.335 = 415.4 N/m (or E/(1-nu)=345/0.835=413.2 N/m)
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

# Corrected monolayer max radii & multilayer Eq. (19) counts at r1 = 4.0 nm, dr = 0.342 nm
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

# Verify specific headline claims for r1=4 nm:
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

# 2A. Exact Saint-Venant / Lekhnitskii spherically-anisotropic elasticity
graphite_sets = [
    ("Blakslee 1970 (2005.05778 Table I)",  1060.0, 180.0,  15.0, 36.5),
    ("Bosak 2007 (PRB 75, 153408)",         1109.0, 139.0,   0.0, 38.7),
    ("Mittal 2020 optB88-vdW (2005.05778)", 1058.6, 191.8,  -3.5, 41.1),
]
sig_gr_K1 = T_K1 / 0.335    # 89.025 GPa
sig_gr_el = T_EL / 0.335    # 95.460 GPa
sig_gr_exp = 42.0 / 0.335   # 125.373 GPa

print("2A. Linear spherically-anisotropic elasticity (r_out -> infinity):")
for name, C11, C12, C13, C33 in graphite_sets:
    beta = np.sqrt(0.25 + 2.0 * (C11 + C12 - C13) / C33)
    m1, m2 = -0.5 + beta, -0.5 - beta
    SCF_inf = (C13 * m2 + C11 + C12) / (-(C33 * m2 + 2.0 * C13))
    # Finite rho = 1.5 check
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

KC_MODELS = {
    "KC-orig (2005)":    dict(A=10.238, C=3.030, C0=15.71, C2=12.29, C4=4.933, z0=3.34,  lam=3.629, delta=0.578),
    "KC-setA (1803.05162)": dict(A=9.89, C=0.7,  C0=5.255, C2=2.336, C4=1.168, z0=3.449, lam=3.2,   delta=2.1),
}
ETA_C = 61.171  # GPa * A / eV (Koziol et al. arXiv:1803.05162 Eq. 12)

print("\n2B. Discrete nonlinear multilayer graphene onion (Kolmogorov-Crespi AB + PBE graphene):")
for kc_name, kp in KC_MODELS.items():
    def phi_ab_pair(z):
        def u_arr(d):
            r = np.sqrt(z**2 + d**2)
            x = d / kp["delta"]
            return (-kp["A"] * (kp["z0"] / r)**6
                    + np.exp(-kp["lam"] * (r - kp["z0"]))
                    * (kp["C"] + 2.0 * np.exp(-x**2) * (kp["C0"] + kp["C2"]*x**2 + kp["C4"]*x**4))) * 1e-3
        return 0.5 * (np.sum(N_I * u_arr(d_I)) + np.sum(N_II * u_arr(d_II)))

    def P_gap_kc(c):
        dc = 1e-4
        return -ETA_C * (phi_ab_pair(c + dc) - phi_ab_pair(c - dc)) / (2.0 * dc)

    c0_g = brentq(P_gap_kc, 3.0, 3.8)
    # Build fast monotone lookup table for P_gap(c) inversion on [1.5, c0_g]
    c_tab = np.linspace(1.5, c0_g, 2000)
    P_tab = np.array([P_gap_kc(cv) for cv in c_tab])

    def inv_P_gap(P_val):
        if P_val <= 0.0:
            return c0_g
        # P_tab is strictly decreasing with c_tab; interpolate then polish with 1 Newton/brentq
        idx = np.searchsorted(-P_tab, -P_val)
        c_lo = c_tab[max(idx - 1, 0)]
        c_hi = c_tab[min(idx, len(c_tab) - 1)]
        if abs(c_hi - c_lo) < 1e-12:
            return c_lo
        return brentq(lambda c: P_gap_kc(c) - P_val, c_lo, c_hi, xtol=1e-12)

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

    print(f"  Potential: {kc_name} (pair c0={c0_g:.4f} A)")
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
            # Verify all ceilings remain strictly below 100 GPa (far below P_spinodal = 200-250 GPa)
            assert vals[0][0] < 80.0 and vals[1][0] < 100.0
            if N in [2, 5, 20, 40]:
                print(f"    r0_1={r0_1_nm:4.1f} nm, N={N:2d}: K1 P_int={vals[0][0]:5.2f} GPa "
                      f"(P_gap1={vals[0][1]:5.2f}, c1={vals[0][2]:.3f} A) | "
                      f"el P_int={vals[1][0]:5.2f} GPa (P_gap1={vals[1][1]:5.2f}, c1={vals[1][2]:.3f} A)")

# ============================================================================
# SECTION 3: 3D DIAMOND CAPSULE BOUNDS (LAME, CUBIC ANISOTROPY, FINITE-STRAIN,
#            DECOMPRESSION REBOUND, AND CAUCHY-EQUILIBRIUM AUTOFRETTAGE)
# ============================================================================
print("\n" + "=" * 80)
print("[3] 3D Diamond Capsule Bounds")
print("=" * 80)

# 3A. Un-prestressed isotropic Lame bounds
SIG_T_PBE, TAU_0_PBE = 92.4, 93.6   # Zhang, Fu, Zhang (arXiv:1810.11775 Table 2)
SIG_T_LDA, TAU_0_LDA = 95.0, 95.0   # Roundy & Cohen (PRB 64, 212103, 2001)

P_VM_PBE = (2.0 / np.sqrt(3.0)) * TAU_0_PBE
P_TR_PBE = (4.0 / 3.0) * TAU_0_PBE
P_CL_PBE = 2.0 * SIG_T_PBE
P_VM_LDA = (2.0 / np.sqrt(3.0)) * TAU_0_LDA
P_TR_LDA = (4.0 / 3.0) * TAU_0_LDA
P_CL_LDA = 2.0 * SIG_T_LDA

print(f"3A. Isotropic Lame r_out->inf ceilings:")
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

# Analytic Voigt rotational average of cubic TOECs to isotropic Landau (A_L, B_L, C_L)
# Exact Haar quadrature over SO(3) (exact for degree <= 6 polynomials)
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
    return brentq(lambda lr: cauchy_stresses_toec(lr, lt)[2] - Pr_t, 0.72, 1.10, xtol=1e-13)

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
# Geng et al. (arXiv:1010.3392 Eq. 5) 0 K atomic H EOS
A_GENG = [1.0683, 19.1824, -36.3776, 28.5165, -10.6068, 1.5224]
def P_H_geng(rs):
    return 10.0**sum(A_GENG[n] * rs**n for n in range(6))

def rs_H_from_P(P_gpa):
    return brentq(lambda rs: P_H_geng(rs) - P_gpa, 0.5, 2.0)

def V_H_from_P(P_gpa):
    rs = rs_H_from_P(P_gpa)
    return (4.0 * np.pi / 3.0) * (rs * A_BOHR)**3

# Kunc, Loa, Syassen (arXiv:cond-mat/0304692 Eq. 2 & Table I) diamond EOS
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

# 3E. Exact Cauchy-equilibrium autofrettage bounds (constant tau & pressure-dependent tau(p) from 1810.11775 Fig. 10b)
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

def max_hoop(pr, sig_T, tau_fn):
    if 0.5 * (sig_T + pr) <= tau_fn((pr - 2.0 * sig_T) / 3.0):
        return sig_T
    return brentq(lambda st: 0.5*(st + pr) - tau_fn((pr - 2.0*st)/3.0), -2.0*pr - 500.0, sig_T, xtol=1e-12)

def solve_autofrettage(P_t, sig_T, mode):
    tf = make_tau_fn(mode)
    def rhs(u, y):
        pr = y[0]
        return [2.0 * (max_hoop(pr, sig_T, tf) + pr)]
    def ev(u, y): return y[0] - P_t
    ev.terminal, ev.direction = True, 1
    sol = solve_ivp(rhs, (0.0, 5.0), [0.0], events=ev, rtol=1e-11, atol=1e-12, max_step=0.01)
    ratio = float(np.exp(sol.t_events[0][0]))
    st_in = max_hoop(P_t, sig_T, tf)
    p_in = (P_t - 2.0 * st_in) / 3.0
    return ratio, ratio**3 - 1.0, st_in, p_in

print(f"\n3E. Exact Cauchy-equilibrium autofrettage bounds (Pade fit RMS={rms_pad:.2f} GPa to 1810.11775 Fig. 10b):")
# Verify closed-form Theorem 4A against ODE solver to < 1e-8
for P_t in [250.0, 500.0, 577.0]:
    r_ode, _, _, _ = solve_autofrettage(P_t, SIG_T_PBE, "const_PBE")
    r_cf = np.sqrt(2.0 * TAU_0_PBE / SIG_T_PBE) * np.exp((P_t - (2.0 * TAU_0_PBE - SIG_T_PBE)) / (4.0 * TAU_0_PBE))
    assert abs(r_ode - r_cf) < 1e-8

for mlabel, sT, mode in [("Const PBE (93.6/92.4)", SIG_T_PBE, "const_PBE"),
                          ("Const LDA (95.0/95.0)", SIG_T_LDA, "const_LDA"),
                          ("Concave+tan (1810.11775)", SIG_T_PBE, "concave_tan"),
                          ("Linear secant (mu=0.306)", SIG_T_PBE, "linear_sec")]:
    tf = make_tau_fn(mode)
    P_comp = brentq(lambda P: max_hoop(P, sT, tf), 100.0, 400.0)
    print(f"  Model {mlabel:<26} (compressive prestress mandatory above P_comp={P_comp:.1f} GPa):")
    for P_t in [200, 250, 315, 500, 577]:
        rr, vv, sti, pi = solve_autofrettage(P_t, sT, mode)
        print(f"    P={P_t:3d} GPa: r2/r1>={rr:5.3f}, V_s/V_c>={vv:6.2f}x, sig_tt(r1)<={sti:+6.1f} GPa, p_m(r1)>={pi:5.1f} GPa")
        if P_t >= 315:
            assert sti < -35.0, "Mandatory compressive hoop prestress required for P >= 315 GPa!"

# ============================================================================
# SECTION 4: QUANTUM T -> 0 SPINODAL COLLAPSE LIFETIME & BARRIER BOUNDS
# ============================================================================
print("\n" + "=" * 80)
print("[4] Quantum T -> 0 Spinodal Collapse Lifetime & Barrier Bounds")
print("=" * 80)

DELTA_Q = 0.50e-10  # 0.50 A pairing displacement
print("4A. Inverted-oscillator quantum collapse times (Delta_q = 0.50 A):")
for label, nu_cm, mass, sig0_A in [
    ("I4_1/amd H, 0 GPa (1900 cm^-1, 1705.04900/1709.05300)", 1900.0, M_P, 0.20),
    ("I4_1/amd H, 0 GPa (1500 cm^-1, 1705.04900/1709.05300)", 1500.0, M_P, 0.20),
    ("I4_1/amd D, 0 GPa (1500/sqrt(2) cm^-1)",                1500.0/np.sqrt(2.0), M_D, 0.20/2**0.25),
    ("AIRSS 0-GPa H (5000 cm^-1, 1705.04900)",                5000.0, M_P, 0.20),
    ("Near-spinodal H (500 cm^-1, P < P_spinodal)",           500.0,  M_P, 0.20),
]:
    mu = 0.5 * mass
    gamma = 2.0 * np.pi * C_CM * nu_cm
    ell_q = np.sqrt(HBAR / (2.0 * mu * gamma))
    t_heis = (1.0 / (2.0 * gamma)) * np.arcsinh((DELTA_Q / ell_q)**2) * 1e15
    s0 = sig0_A * 1e-10
    lp = HBAR / (2.0 * mu * gamma * s0)
    t_zpm = (1.0 / gamma) * np.arcsinh(np.sqrt((DELTA_Q**2 - s0**2) / (s0**2 + lp**2))) * 1e15
    s_cl10 = np.sqrt(K_B * 10.0 / (mu * (2.0 * np.pi * C_CM * 1500.0)**2))
    t_cl10 = (1.0 / gamma) * np.arccosh(DELTA_Q / s_cl10) * 1e15
    assert t_zpm <= t_heis + 1e-12, "ZPM time must not exceed stationary-state Heisenberg upper bound!"
    assert t_heis < t_cl10, "Quantum T=0 collapse must be strictly faster than classical 10 K collapse!"
    print(f"  {label:<54}: 1/g={1e15/gamma:5.2f} fs | t_Heis={t_heis:5.2f} fs | t_ZPM={t_zpm:5.2f} fs | t_cl(10K)={t_cl10:5.2f} fs")

print("\n4B. Above-spinodal barrier at P=315 GPa (V_b = 0.03 eV/H = 348.1 K, pair barrier V_pair = 2*V_b = 0.06 eV, Geng 1010.3392 / 1803.11418):")
V_b = 0.03 * EV_J
V_pair = 2.0 * V_b  # 2-proton pair moving symmetrically in relative coordinate q (mu = m_p/2)
for d_A in [0.15, 0.20, 0.25]:
    # V_pair(q) = 0.5*V_pair*(1 - cos(pi*q/d)), |V_pair''(d)| = (pi^2/(2*d^2))*V_pair = (pi^2/d^2)*V_b
    omega_b = np.sqrt((V_pair * np.pi**2 / (2.0 * (d_A * 1e-10)**2)) / (0.5 * M_P))
    T_c = HBAR * omega_b / (2.0 * np.pi * K_B)
    # Exact sinusoidal WKB bounce action: S_E = 2 * int_0^{2d} sqrt(2*mu*V_pair)*sin(pi*q/(2d)) dq = 8*V_pair/omega_b
    S_E = 8.0 * V_pair / (HBAR * omega_b)
    assert T_c > 300.0, "Tunneling crossover T_c exceeds room temperature across d=0.15-0.25 A!"
    print(f"  d={d_A:.2f} A: omega_b={omega_b/(2*np.pi*C_CM):6.1f} cm^-1, T_c={T_c:5.1f} K, exact pair S_E/hbar={S_E:.2f}")

# ============================================================================
# SECTION 5: EXPERIMENTAL DIAGNOSTIC TABLE (H EOS + DIAMOND F2g RAMAN)
# ============================================================================
print("\n" + "=" * 80)
print("[5] Experimental Diagnostic Observables (H EOS 1010.3392 + Diamond F2g 0304692)")
print("=" * 80)

def omega_F2g_kunc(P_hydro):
    X = brentq(lambda x: P_diam_kunc(x) - P_hydro, 0.65, 1.15)
    Vrel = X**3
    dw_rel = (1.00 / 0.80) * (Vrel**(-0.80) - 1.0)
    return 1332.5 * (1.0 + dw_rel)

print("Atomic H EOS benchmarks (Geng 1010.3392 Eq. 5):")
for P_v in [200, 250, 315, 500, 577]:
    rs = rs_H_from_P(P_v)
    v = V_H_from_P(P_v)
    rho = 1.00794 / (N_A * v * 1e-24)
    print(f"  P={P_v:3d} GPa: r_s={rs:.4f} a_B, V={v:.4f} A^3/H, rho={rho:.3f} g/cm^3")

print("\nDiamond F2g Raman shifts (Kunc et al. cond-mat/0304692 Eqs. 2 & 7, omega_0=1332.5 cm^-1):")
for tag, P_h in [
    ("Outer tensile shell (sigma_tt=+92.4 GPa, p=-61.6 GPa)", -61.6),
    ("Outer tensile shell (sigma_tt=+45.0 GPa, p=-30.0 GPa)", -30.0),
    ("Inner autofrettage wall at P=250 GPa (p=+81.8 GPa)",    +81.8),
    ("Inner autofrettage wall at P=250 GPa (p=+125.2 GPa)",  +125.2),
    ("Inner autofrettage wall at P=500 GPa (p=+282.3 GPa)",  +282.3),
    ("Inner autofrettage wall at P=500 GPa (p=+375.2 GPa)",  +375.2),
    ("Inner autofrettage wall at P=577 GPa (p=+345.4 GPa)",  +345.4),
]:
    w = omega_F2g_kunc(P_h)
    print(f"  {tag:<56}: omega={w:7.1f} cm^-1 (Delta={w - 1332.5:+6.1f} cm^-1)")

print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")
sys.exit(0)
