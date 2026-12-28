#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003039 (PC-3039):
Lowering the decompression instability pressure of high-temperature superconducting hydrides.

Uses ONLY Python 3 standard library, numpy, and scipy (no network calls).
Reproduces every quantitative result, scaling identity, persistence-time bound,
and Matsubara Migdal-Eliashberg Tc retention ratio reported in SOLUTION.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import math
import numpy as np
from scipy.linalg import eigh, eigh_tridiagonal
from scipy.integrate import quad
from scipy.optimize import brentq, curve_fit

t_start = time.perf_counter()

# =============================================================================
# Physical constants (CODATA 2018)
# =============================================================================
KB_EV = 8.617333262e-5        # eV / K
HBAR_EV_S = 6.582119569e-16   # eV * s
EV_TO_J = 1.602176634e-19     # J / eV
AMU_KG = 1.66053906660e-27    # kg / u
MEV_TO_K = 1e-3 / KB_EV       # 11.60451812 K / meV
CM1_TO_MEV = 0.1239841984     # meV / cm^-1

# Atomic masses (u)
M_H = 1.00784
M_D = 2.01410
M_T = 3.01605
M_SI = 28.0855
M_B = 10.811


def section(title: str) -> None:
    print(f"\n{'=' * 74}\n{title}\n{'=' * 74}")


# =============================================================================
# 1. Exact 1D Schrodinger M^(-1/3) Scaling for Symmetric Double-Well Hydrides
#    (Regime I: H3S -> D3S, LaH10 -> LaD10)
# =============================================================================
section("1. REGIME I: EXACT 1D SCHRODINGER DOUBLE-WELL M^(-1/3) SCALING")


def dw_ground_state_energy(mass_ratio: float, alpha: float, half_box: float = 6.0, n_grid: int = 1201) -> float:
    """Ground-state energy E_0 of -1/(2 M_r) psi'' + (-0.5 alpha x^2 + 0.25 x^4) psi = E psi.
    Since V(0) = 0, psi_0''(0) = -2 M_r E_0 psi_0(0), so E_0 = 0 coincides identically
    with the unimodal-to-bimodal probability-density transition psi_0''(0) = 0.
    """
    x = np.linspace(-half_box, half_box, n_grid)
    dx = x[1] - x[0]
    V = -0.5 * alpha * x**2 + 0.25 * x**4
    kin = 1.0 / (2.0 * mass_ratio * dx**2)
    diag = 2.0 * kin + V
    off = np.full(n_grid - 1, -kin)
    w = eigh_tridiagonal(diag, off, eigvals_only=True, select="i", select_range=(0, 0))
    return float(w[0])


lambda_c_vals = []
for iso, m_r in [("H", 1.0), ("D", M_D / M_H), ("T", M_T / M_H)]:
    ac = brentq(lambda a: dw_ground_state_energy(m_r, a), 0.5, 4.0, xtol=1e-10)
    lam_c = ac * (m_r ** (1.0 / 3.0))
    lambda_c_vals.append(lam_c)
    print(f"  {iso}: alpha_c = {ac:.8f},  lambda_c = alpha_c * M_r^(1/3) = {lam_c:.8f}")

assert max(lambda_c_vals) - min(lambda_c_vals) < 1e-5, "M^(-1/3) scaling invariance failed"
lambda_c = lambda_c_vals[0]
assert abs(lambda_c - 1.398252) < 1e-4

# Control benchmark: Im-3m -> R3m H3S / D3S (Errea et al., arXiv:1512.02933; dP_ZP from arXiv:2608.14949 Table S1)
P_h3s_harm = 175.0   # GPa
P_h3s_sscha = 103.0  # GPa
P_d3s_sscha_pub = 115.0  # GPa
dP_zp_h3s = 10.0     # GPa (210 - 200 GPa in arXiv:2608.14949 Table S1)

m13_D = (M_H / M_D) ** (1.0 / 3.0)
m12_D = (M_H / M_D) ** 0.5
P_d3s_pure = P_h3s_harm - (P_h3s_harm - P_h3s_sscha) * m13_D
dP_q_h3s = (P_h3s_harm + dP_zp_h3s) - P_h3s_sscha  # 82 GPa quartic symmetrization
P_d3s_dual = P_h3s_harm + dP_zp_h3s * m12_D - dP_q_h3s * m13_D

print(f"\n  H3S -> D3S control benchmark (arXiv:1512.02933):")
print(f"    Pure M^(-1/3):          P_sym(D3S) = {P_d3s_pure:.2f} GPa")
print(f"    With dP_ZP = +10 GPa:   P_sym(D3S) = {P_d3s_dual:.2f} GPa  (published SSCHA: {P_d3s_sscha_pub:.1f} GPa, err = {P_d3s_dual - P_d3s_sscha_pub:+.2f} GPa)")
assert abs(P_d3s_dual - P_d3s_sscha_pub) < 2.5

# Control benchmark: Fm-3m LaH10 -> LaD10 (Errea et al., arXiv:1907.11916)
P_lah10_harm = 230.0
P_lah10_sscha = 129.0
P_lad10_pred = P_lah10_harm - (P_lah10_harm - P_lah10_sscha) * m13_D
print(f"  LaH10 -> LaD10 control benchmark (arXiv:1907.11916):")
print(f"    M^(-1/3) prediction:    P_dyn(LaD10) = {P_lad10_pred:.1f} GPa (published lowest LaD10 point: 159 GPa)")
assert 145.0 < P_lad10_pred < 160.0


# =============================================================================
# 2. Regime II: Free-Wyckoff Covalent-Cage XYH8 (BaSiH8 & LaBH8)
#    EOS calibration, ZPE self-consistency, O_h reduced-mass scaling,
#    and Inverse-Isotope Dynamical Stability Lowering
# =============================================================================
section("2. REGIME II: BaSiH8 & LaBH8 EOS, ZPE SELF-CONSISTENCY, & INVERSE ISOTOPE")

# 2A. BaSiH8 structural table from Lucrezi et al. (arXiv:2212.09789 Table 1)
a_bsh = np.array([6.541, 6.323, 6.242, 6.171])
V_bsh = a_bsh**3 / 4.0  # primitive cell volume (A^3 / f.u.)
p_bsh_dft = np.array([10.0, 20.0, 25.0, 30.0])
p_bsh_sscha = np.array([12.2, 22.6, 27.9, 33.1])
d_bsh_dft = np.array([1.625, 1.611, 1.603, 1.597])
d_bsh_sscha = np.array([1.653, 1.640, 1.633, 1.626])


def bm3(V, V0, B0, B0p):
    f = (V0 / V) ** (2.0 / 3.0)
    return 1.5 * B0 * (f**3.5 - f**2.5) * (1.0 + 0.75 * (B0p - 4.0) * (f - 1.0))


# Cross-check BM3 fits against Semenok et al. (arXiv:2603.14051 Eq. 5)
(V0_bsh_dft, B0_bsh_dft), _ = curve_fit(lambda V, V0, B0: bm3(V, V0, B0, 4.3), V_bsh, p_bsh_dft, p0=[83.0, 39.4])
(V0_bsh_q, B0_bsh_q), _ = curve_fit(lambda V, V0, B0: bm3(V, V0, B0, 5.0), V_bsh, p_bsh_sscha, p0=[88.3, 29.2])
print(f"  BaSiH8 BM3 fit to 2212.09789 Tab 1 vs 2603.14051 Eq. 5:")
print(f"    DFT   (B0'=4.3): V0={V0_bsh_dft:.2f} A^3, B0={B0_bsh_dft:.2f} GPa (2603.14051: B0=39.4 GPa)")
print(f"    SSCHA (B0'=5.0): V0={V0_bsh_q:.2f} A^3, B0={B0_bsh_q:.2f} GPa (2603.14051: V0=88.3 A^3, B0=29.2 GPa)")
assert abs(V0_bsh_q - 88.3) / 88.3 < 0.01
assert abs(B0_bsh_q - 29.2) / 29.2 < 0.03

# 2B. Internal ZPE force self-consistency check at a = 6.242 A (25 GPa) in arXiv:2212.09789
# Published: Delta E_tot(ZPE) = -30 meV/uc (-27 meV/uc SSCHA), Delta d = 0.030 A,
#            Cartesian DFT force component on H at x_tilde ~ 150 meV/A.
dd_25 = 0.030   # A
dE_zpe = 0.030  # eV / uc (8 H atoms)
K_u = 2.0 * dE_zpe / (dd_25**2)  # eV / A^2 per uc
F_H_alpha = (K_u * dd_25) / (8.0 * np.sqrt(3.0))  # eV / A per Cartesian component
M_H_kg = M_H * AMU_KG
omega_A1g = np.sqrt((K_u * EV_TO_J / 1e-20) / (8.0 * M_H_kg))
hw_A1g_meV = HBAR_EV_S * omega_A1g * 1e3
print(f"\n  BaSiH8 internal ZPE self-consistency at a=6.242 A (25 GPa, 2212.09789):")
print(f"    K_u = {K_u:.2f} eV/A^2 -> F_H,alpha = {F_H_alpha * 1e3:.1f} meV/A (published: ~150 meV/A)")
print(f"    Implied A1g breathing energy hbar*omega_A1g = {hw_A1g_meV:.1f} meV (high-opt manifold >150 meV)")
assert abs(F_H_alpha * 1e3 - 150.0) / 150.0 < 0.05
assert 150.0 < hw_A1g_meV < 220.0

# 2C. LaBH8 BM2 EOS fit to Table 1 of Belli & Errea (arXiv:2206.07439)
a_lbh = np.array([5.577, 5.427, 5.311])
V_lbh = a_lbh**3 / 4.0
p_lbh_dft = np.array([50.0, 75.0, 100.0])
p_lbh_sscha = np.array([58.0, 84.0, 110.0])
(V0_lbh_c, B0_lbh_c), _ = curve_fit(lambda V, V0, B0: bm3(V, V0, B0, 4.0), V_lbh, p_lbh_dft, p0=[58.0, 90.0])
(V0_lbh_q, B0_lbh_q), _ = curve_fit(lambda V, V0, B0: bm3(V, V0, B0, 4.0), V_lbh, p_lbh_sscha, p0=[62.0, 80.0])
print(f"\n  LaBH8 BM2 fit (B0'=4) to 2206.07439 Tab 1:")
print(f"    DFT: V0={V0_lbh_c:.2f} A^3, B0={B0_lbh_c:.1f} GPa | SSCHA: V0={V0_lbh_q:.2f} A^3, B0={B0_lbh_q:.1f} GPa")
assert 85.0 < B0_lbh_c < 98.0

# 2D. Exact O_h YH8 (27x27) dynamical-matrix isotope scaling factors eta_ZPE & eta_force
def oh_yh8_isotope_ratios(M_Y: float, M_iso: float, k_r: float = 1.0, k_hh: float = 0.25):
    """Exact 9-atom (Y + 8 H cube) O_h dynamical matrix eigenvalue ratios for ZPE and radial ZPE force."""
    verts = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], dtype=float)
    r_hat = verts / np.sqrt(3.0)

    def sum_omega(m_h_val: float, kr_val: float) -> float:
        masses = np.array([M_Y] + [m_h_val] * 8)
        K = np.zeros((27, 27))
        for i in range(8):
            u = r_hat[i]
            P = kr_val * np.outer(u, u)
            iH = 3 * (i + 1)
            K[0:3, 0:3] += P
            K[iH:iH + 3, iH:iH + 3] += P
            K[0:3, iH:iH + 3] -= P
            K[iH:iH + 3, 0:3] -= P
        for i in range(8):
            for j in range(i + 1, 8):
                diff = verts[j] - verts[i]
                if np.isclose(np.linalg.norm(diff), 2.0):
                    u = diff / 2.0
                    P = k_hh * np.outer(u, u)
                    ii, jj = 3 * (i + 1), 3 * (j + 1)
                    K[ii:ii + 3, ii:ii + 3] += P
                    K[jj:jj + 3, jj:jj + 3] += P
                    K[ii:ii + 3, jj:jj + 3] -= P
                    K[jj:jj + 3, ii:ii + 3] -= P
        inv_sm = np.repeat(1.0 / np.sqrt(masses), 3)
        w2 = np.maximum(eigh(K * np.outer(inv_sm, inv_sm), eigvals_only=True), 0.0)
        return float(np.sum(np.sqrt(w2[w2 > 1e-10])))

    dk = 1e-4
    eta_zpe = sum_omega(M_iso, k_r) / sum_omega(M_H, k_r)
    d_H = (sum_omega(M_H, k_r + dk) - sum_omega(M_H, k_r - dk)) / (2.0 * dk)
    d_I = (sum_omega(M_iso, k_r + dk) - sum_omega(M_iso, k_r - dk)) / (2.0 * dk)
    eta_force = d_I / d_H
    return eta_zpe, eta_force


# Verify sensitivity over k_hh/k_r in [0.05, 0.60]
print("\n  Exact O_h YH8 reduced-mass isotope scaling (k_hh/k_r = 0.25, range over [0.05, 0.60]):")
eta_table = {}
for comp, MY in [("BaSiH8", M_SI), ("LaBH8", M_B)]:
    for iso, MI in [("H", M_H), ("D", M_D), ("T", M_T)]:
        rz, rf = oh_yh8_isotope_ratios(MY, MI, k_hh=0.25)
        _, rf_lo = oh_yh8_isotope_ratios(MY, MI, k_hh=0.05)
        _, rf_hi = oh_yh8_isotope_ratios(MY, MI, k_hh=0.60)
        eta_table[(comp, iso)] = (rz, rf, min(rf_lo, rf_hi), max(rf_lo, rf_hi))
        if iso != "H":
            print(f"    {comp} -> {iso}: eta_ZPE={rz:.4f}, eta_force={rf:.4f} (band [{min(rf_lo, rf_hi):.4f}, {max(rf_lo, rf_hi):.4f}])")
            assert (max(rf_lo, rf_hi) - min(rf_lo, rf_hi)) < 0.012

# 2E. Dual-exponent dynamical stability predictions for BaSiH8/D8/T8 & LaBH8/D8/T8
# BaSiH8 (2112.02131 & 2212.09789):
#   P_harm = 5.0 GPa, frozen-phonon 1D quartic = 3.0 GPa -> dP_quartic = 2.0 GPa (M^-1/3)
#   dP_ZP(H) = 2.6 GPa at a=6.323 A (eta_ZPE)
#   dP_QI+phph(H) = (22.6 - 5.0) + 2.0 - 2.6 = 17.0 GPa (eta_force)
#   Xi_QI = (2.6 + 17.0) / 2.0 = 9.8 >> 1
Xi_QI_bsh = (2.6 + 17.0) / 2.0
assert abs(Xi_QI_bsh - 9.8) < 1e-12

print(f"\n  Dual-exponent inverse-isotope dynamical stability lowering:")
print(f"  [BaSiH8: P_harm=5.0, P_SSCHA(H)=22.6 GPa, Xi_QI={Xi_QI_bsh:.1f} > 1]")
bsh_Pdyn = {}
for iso, MI in [("H", M_H), ("D", M_D), ("T", M_T)]:
    rz, rf, _, _ = eta_table[("BaSiH8", iso)]
    m13 = (M_H / MI) ** (1.0 / 3.0)
    P_phys = 5.0 + 2.6 * rz + 17.0 * rf - 2.0 * m13
    P_dft = 5.0 + 17.0 * rf - 2.0 * m13
    P_nl = 5.0 + 2.6 * rz + 12.5 * rf + 4.5 * (1.0 - 0.35) * rf / (1.0 - 0.35 * rf) - 2.0 * m13
    bsh_Pdyn[iso] = (P_phys, P_dft, P_nl)
    print(f"    BaSi{iso}8: P_dyn(phys)={P_phys:5.2f} GPa (shift {P_phys - 22.6:+5.2f} GPa; DFT={P_dft:5.2f}, nl={P_nl:5.2f}), dd_QI={0.029 * rf:.4f} A")

assert bsh_Pdyn["D"][0] < bsh_Pdyn["H"][0] - 4.5
assert bsh_Pdyn["T"][0] < bsh_Pdyn["D"][0] - 1.8
assert abs(bsh_Pdyn["D"][0] - 17.54) < 0.10
assert abs(bsh_Pdyn["T"][0] - 15.36) < 0.10

# LaBH8 (2102.11227 & 2206.07439):
#   P_harm = 45.0 GPa, P_SSCHA(H) = 77.0 GPa; interpolated dP_ZP at 77 GPa = 8.73 GPa
dP_zp_lbh = 8.0 + (9.0 - 8.0) * (77.0 - 58.0) / (84.0 - 58.0)
dP_nonzp_lbh = 77.0 - 45.0 - dP_zp_lbh
print(f"\n  [LaBH8: P_harm=45.0, P_SSCHA(H)=77.0 GPa, dP_ZP={dP_zp_lbh:.2f}, dP_QI+D4={dP_nonzp_lbh:.2f} GPa]")
lbh_Pdyn = {}
for iso, MI in [("H", M_H), ("D", M_D), ("T", M_T)]:
    rz, rf, _, _ = eta_table[("LaBH8", iso)]
    P_lin = 45.0 + dP_zp_lbh * rz + dP_nonzp_lbh * rf
    P_nl35 = 45.0 + dP_zp_lbh * rz + dP_nonzp_lbh * (1.0 - 0.35) * rf / (1.0 - 0.35 * rf)
    P_nl50 = 45.0 + dP_zp_lbh * rz + dP_nonzp_lbh * (1.0 - 0.50) * rf / (1.0 - 0.50 * rf)
    lbh_Pdyn[iso] = (P_lin, P_nl35, P_nl50)
    print(f"    LaB{iso}8:  P_dyn(lin)={P_lin:5.2f} GPa (shift {P_lin - 77.0:+6.2f} GPa; D4-nl[0.35,0.50]=[{P_nl35:5.2f}, {P_nl50:5.2f}] GPa)")

assert lbh_Pdyn["D"][0] < 70.0 and lbh_Pdyn["D"][2] < 66.0
assert lbh_Pdyn["T"][0] < 66.0 and lbh_Pdyn["T"][2] < 62.0

# Finite-temperature Bose factor check at T = 50, 77, 300 K
coth_stretch_300 = 1.0 / np.tanh(185.9e-3 / (2.0 * KB_EV * 300.0))
coth_bend_50 = 1.0 / np.tanh(35.0e-3 / (2.0 * KB_EV * 50.0))
coth_bend_300 = 1.0 / np.tanh(35.0e-3 / (2.0 * KB_EV * 300.0))
print(f"\n  Finite-T Bose variance factor coth(hw/2kBT) in BaSiH8:")
print(f"    Stretch (185.9 meV) @ 300 K: {coth_stretch_300:.4f} (quantum-frozen)")
print(f"    Soft T2g (35 meV)   @ 50 K:  {coth_bend_50:.4f}  vs  @ 300 K: {coth_bend_300:.4f} (+{(coth_bend_300 - 1.0)*100:.1f}% thermal broadening)")
assert coth_stretch_300 < 1.005 and coth_bend_300 > 1.65


# =============================================================================
# 3. Saddle-Node (Fold) Bounce/Instanton Persistence Theory & Cryogenic Protocols
#    (BaSiH8 / BaSiD8 and Mg2RhH6)
# =============================================================================
section("3. SADDLE-NODE BOUNCE/INSTANTON PERSISTENCE & CRYOGENIC PROTOCOLS")

# 3A. Direct numerical WKB quadrature verification of universal bounce prefactors
val_fold, _ = quad(lambda q: 2.0 * np.sqrt(2.0 * (0.5 * q**2 - (1.0 / 3.0) * q**3)), 0.0, 1.5)
c_fold = val_fold / (1.0 / 6.0)
val_parab, _ = quad(lambda q: 2.0 * np.sqrt(2.0 * (1.0 - q**2)), -1.0, 1.0)
c_parab = val_parab / (1.0 / np.sqrt(2.0))
val_qdw, _ = quad(lambda q: 2.0 * np.sqrt(2.0 * (1.0 - q**2)**2), -1.0, 1.0)
c_qdw = val_qdw / (1.0 / np.sqrt(8.0))

print(f"  Exact WKB bounce action coefficients S_E/hbar = c * dE/(hbar*w):")
print(f"    Cubic saddle-node fold:  c = {c_fold:.12f}  (exact 36/5 = 7.2, diff = {abs(c_fold - 7.2):.2e})")
print(f"    Inverted parabola bound: c = {c_parab:.12f}  (exact 2*pi,       diff = {abs(c_parab - 2*np.pi):.2e})")
print(f"    Quartic double-well RT:  c = {c_qdw:.12f}  (exact 32/3,       diff = {abs(c_qdw - 32/3):.2e})")
assert abs(c_fold - 7.2) < 1e-12
assert abs(c_parab - 2.0 * np.pi) < 1e-12
assert abs(c_qdw - 32.0 / 3.0) < 1e-12


def log10_tau_fold(dE_eV: float, hw0_eV: float, T_K: float, c_bounce: float = 7.2):
    """Conservative persistence time log10(tau / s) combining thermal TST and quantum bounce."""
    nu0 = hw0_eV / (2.0 * np.pi * HBAR_EV_S)
    T_cross = hw0_eV / (2.0 * np.pi * KB_EV)
    exp_th = dE_eV / (KB_EV * T_K)
    exp_Q = c_bounce * dE_eV / hw0_eV
    m = min(exp_th, exp_Q)
    ln_rate_over_nu = -m + math.log(math.exp(-(exp_th - m)) + math.exp(-(exp_Q - m)))
    log10_tau = -(math.log10(nu0) + ln_rate_over_nu / math.log(10.0))
    regime = "quantum" if exp_Q < exp_th else "thermal"
    return log10_tau, regime, T_cross


# 3B. BaSiH8 VCNEB barriers (Lucrezi et al., arXiv:2112.02131):
#     100 GPa -> 153 meV/at, 35 GPa -> 57 meV/at, 25 GPa -> 9 meV/at
#     Saddle-node fold law dH(P) = A_fold * (P - P_s)^(3/2) through (25, 9) and (35, 57):
r_23 = (57.0 / 9.0) ** (2.0 / 3.0)
Ps_H = (35.0 - r_23 * 25.0) / (1.0 - r_23)
A_fold = 57.0 / ((35.0 - Ps_H) ** 1.5)
dP_iso_D = bsh_Pdyn["H"][0] - bsh_Pdyn["D"][0]  # 5.06 GPa
Ps_D = Ps_H - dP_iso_D
eta_D_bsh = eta_table[("BaSiH8", "D")][1]  # 0.7218

print(f"\n  BaSiH8 saddle-node fit to VCNEB (25 GPa: 9 meV/at, 35 GPa: 57 meV/at):")
print(f"    P_s(H) = {Ps_H:.2f} GPa (cf. independent SSCHA P_dyn = 20.0 DFT / 22.6 phys GPa)")
print(f"    A_fold = {A_fold:.4f} meV/(at * GPa^(3/2))")
print(f"    Deuterated spinodal P_s(D) = P_s(H) - {dP_iso_D:.2f} = {Ps_D:.2f} GPa")
assert 20.0 < Ps_H < 21.5
assert 15.0 < Ps_D < 16.5

# Direct evaluation at published VCNEB points (N = 1 f.u. = 10 atoms, strict lower bound)
print("\n  Direct evaluation at published BaSiH8 VCNEB pressures (N = 1 f.u. = 10 atoms):")
lt_bsh_25_300, _, tc_25 = log10_tau_fold(0.090, 0.025, 300.0)
lt_bsh_35_300, _, tc_35 = log10_tau_fold(0.570, 0.035, 300.0)
lt_bsh_35_77, _, _ = log10_tau_fold(0.570, 0.035, 77.0)
lt_bsh_100_300, _, tc_100 = log10_tau_fold(1.530, 0.050, 300.0)
print(f"    P= 25 GPa (90 meV/f.u.,  hw0=25 meV, T_cross={tc_25:.1f} K): log10(tau@300K) = {lt_bsh_25_300:6.2f}")
print(f"    P= 35 GPa (570 meV/f.u., hw0=35 meV, T_cross={tc_35:.1f} K): log10(tau@300K) = {lt_bsh_35_300:6.2f}, @77K = {lt_bsh_35_77:6.2f}")
print(f"    P=100 GPa (1530 meV/f.u.,hw0=50 meV, T_cross={tc_100:.1f} K): log10(tau@300K) = {lt_bsh_100_300:6.2f}")
assert lt_bsh_25_300 < -10.0 and lt_bsh_35_300 < -2.0 and lt_bsh_35_77 > 20.0 and lt_bsh_100_300 > 12.0


def barrier_meV_at_bsh(P: float, Ps: float) -> float:
    """Piecewise smooth barrier: saddle-node fold for P <= Ps + 14.13 (i.e. dH <= 57 meV/at),
    then conservative linear interpolation from (35, 57) to (100, 153) shifted by (Ps - Ps_H)."""
    dP = P - Ps
    if dP <= 0.0:
        return 0.0
    dP_35 = 35.0 - Ps_H  # 14.13 GPa
    if dP <= dP_35:
        return A_fold * (dP ** 1.5)
    return 57.0 + (153.0 - 57.0) * (dP - dP_35) / (100.0 - 35.0)


def hw0_eV_bsh(P: float, Ps: float, iso_scale: float = 1.0) -> float:
    dP = max(P - Ps, 0.05)
    dP_25 = 25.0 - Ps_H
    hw = 0.025 * ((dP / dP_25) ** 0.25)
    return min(hw, 0.050) * iso_scale


def find_P_kin(Ps: float, T_K: float, iso_scale: float = 1.0, N_fu: float = 1.0, target_log10_tau: float = 6.0, c_bounce: float = 7.2) -> float:
    """Minimum pressure P_kin where log10(tau / s) >= target_log10_tau."""
    def f(P):
        dE = barrier_meV_at_bsh(P, Ps) * 10e-3 * N_fu
        hw = hw0_eV_bsh(P, Ps, iso_scale)
        return log10_tau_fold(dE, hw, T_K, c_bounce=c_bounce)[0] - target_log10_tau
    return brentq(f, Ps + 0.1, 100.0, xtol=1e-4)


print("\n  Kinetic stability threshold P_kin (tau >= 10^6 s ~ 11.6 days) for BaSiH8, BaSiD8, BaSiT8:")
dP_iso_T = bsh_Pdyn["H"][0] - bsh_Pdyn["T"][0]  # 7.24 GPa
Ps_T = Ps_H - dP_iso_T
eta_T_bsh = eta_table[("BaSiH8", "T")][1]  # 0.6009
pkin_table = {}
for label, Ps, sc, T_K in [
    ("BaSiH8 @ 300 K", Ps_H, 1.0, 300.0),
    ("BaSiH8 @  77 K", Ps_H, 1.0, 77.0),
    ("BaSiH8 @  50 K", Ps_H, 1.0, 50.0),
    ("BaSiH8 @  10 K (Q-floor)", Ps_H, 1.0, 10.0),
    ("BaSiD8 @ 300 K", Ps_D, eta_D_bsh, 300.0),
    ("BaSiD8 @  77 K", Ps_D, eta_D_bsh, 77.0),
    ("BaSiD8 @  50 K", Ps_D, eta_D_bsh, 50.0),
    ("BaSiD8 @  10 K (Q-floor)", Ps_D, eta_D_bsh, 10.0),
    ("BaSiT8 @  10 K (Q-floor)", Ps_T, eta_T_bsh, 10.0),
]:
    p1 = find_P_kin(Ps, T_K, sc, N_fu=1.0)
    p2 = find_P_kin(Ps, T_K, sc, N_fu=2.0)
    p3 = find_P_kin(Ps, T_K, sc, N_fu=3.0)
    p1_parab = find_P_kin(Ps, T_K, sc, N_fu=1.0, c_bounce=2.0 * np.pi)
    pkin_table[label] = (p1, p2, p3, p1_parab)
    print(f"    {label:25s}: P_kin(N=1) = {p1:5.2f} GPa (parab={p1_parab:5.2f}), N=2: {p2:5.2f} GPa, N=3: {p3:5.2f} GPa")

# Check massive lifetime jump at P = 25 GPa, T = 50 K between BaSiH8 and BaSiD8
lt_H_25_50, reg_H_25_50, _ = log10_tau_fold(barrier_meV_at_bsh(25.0, Ps_H) * 10e-3, hw0_eV_bsh(25.0, Ps_H, 1.0), 50.0)
lt_D_25_50, reg_D_25_50, _ = log10_tau_fold(barrier_meV_at_bsh(25.0, Ps_D) * 10e-3, hw0_eV_bsh(25.0, Ps_D, eta_D_bsh), 50.0)
print(f"\n  Direct comparison at P=25 GPa, T=50 K (N=1 f.u.):")
print(f"    BaSiH8: dH={barrier_meV_at_bsh(25.0, Ps_H):5.1f} meV/at -> log10(tau/s) = {lt_H_25_50:6.2f} ({reg_H_25_50})")
print(f"    BaSiD8: dH={barrier_meV_at_bsh(25.0, Ps_D):5.1f} meV/at -> log10(tau/s) = {lt_D_25_50:6.2f} ({reg_D_25_50}, +{lt_D_25_50 - lt_H_25_50:.1f} orders of magnitude!)")
assert lt_D_25_50 - lt_H_25_50 > 18.0
assert pkin_table["BaSiD8 @  50 K"][0] < 23.0
assert pkin_table["BaSiH8 @  77 K"][0] < 30.0
assert pkin_table["BaSiH8 @  50 K"][0] < 28.0
assert pkin_table["BaSiD8 @  10 K (Q-floor)"][0] < 20.7
assert pkin_table["BaSiT8 @  10 K (Q-floor)"][0] < 18.0
# Verify synergistic quantum-tunneling amplification beyond pure dynamical shift:
dP_qfloor_D = pkin_table["BaSiH8 @  10 K (Q-floor)"][0] - pkin_table["BaSiD8 @  10 K (Q-floor)"][0]
dP_qfloor_T = pkin_table["BaSiH8 @  10 K (Q-floor)"][0] - pkin_table["BaSiT8 @  10 K (Q-floor)"][0]
print(f"\n  Synergistic Q-tunneling amplification at T=10 K (N=1 f.u.):")
print(f"    BaSiH8 -> BaSiD8: total Q-floor drop = -{dP_qfloor_D:.2f} GPa (dynamical -{dP_iso_D:.2f} + tunneling -{dP_qfloor_D - dP_iso_D:.2f} GPa)")
print(f"    BaSiH8 -> BaSiT8: total Q-floor drop = -{dP_qfloor_T:.2f} GPa (dynamical -{dP_iso_T:.2f} + tunneling -{dP_qfloor_T - dP_iso_T:.2f} GPa)")
assert dP_qfloor_D > dP_iso_D + 1.0
assert dP_qfloor_T > dP_iso_T + 1.5

# 3C. Mg2RhH6 (JACS 2026, arXiv:2608.15745) cryogenic decompression analysis
# Measured Raman T2g mode of [RhH6]^4- = 423 cm^-1; room-T decomposition at 28.34 GPa -> Mg2RhH5
hw_rh_eV = 423.0 * CM1_TO_MEV * 1e-3  # 0.052445 eV
nu0_rh = hw_rh_eV / (2.0 * np.pi * HBAR_EV_S)
T_cross_rh_H = hw_rh_eV / (2.0 * np.pi * KB_EV)
T_cross_rh_D = T_cross_rh_H / np.sqrt(M_D / M_H)
Ea_upper_1e3 = KB_EV * 300.0 * math.log(nu0_rh * 1e3)  # upper bound from 300 K decomposition in ~10^3 s
Ea_upper_1e2 = KB_EV * 300.0 * math.log(nu0_rh * 1e2)
Ea_upper_1e4 = KB_EV * 300.0 * math.log(nu0_rh * 1e4)

print(f"\n  Mg2RhH6 (JACS 2026, arXiv:2608.15745) cryogenic decompression bounds:")
print(f"    Measured T2g Raman = 423 cm^-1 = {hw_rh_eV*1e3:.2f} meV -> nu0 = {nu0_rh:.3e} s^-1")
print(f"    Tunneling crossover: T_cross(H) = {T_cross_rh_H:.1f} K, T_cross(D) = {T_cross_rh_D:.1f} K")
print(f"    Upper bound on Ea(28.34 GPa) from 300 K decomposition (t_exp=10^2..10^4 s): {Ea_upper_1e2:.3f} - {Ea_upper_1e4:.3f} eV")
print("    Parametric cryogenic trapping threshold T_trap(Ea) for tau >= 10^6 s (and T->0 tunneling floor):")
for Ea in [0.35, 0.45, 0.56, 0.70, 0.90]:
    # Thermal condition: Ea / (kB * T_trap) = ln(nu0 * 10^6)
    T_trap = Ea / (KB_EV * math.log(nu0_rh * 1e6))
    lt_QH, _, _ = log10_tau_fold(Ea, hw_rh_eV, 10.0, c_bounce=7.2)
    lt_QD, _, _ = log10_tau_fold(Ea, hw_rh_eV / np.sqrt(M_D / M_H), 10.0, c_bounce=7.2)
    lt_300, _, _ = log10_tau_fold(Ea, hw_rh_eV, 300.0, c_bounce=7.2)
    print(f"      Ea={Ea:.2f} eV | T_trap(10^6s)={T_trap:5.1f} K | log10(tau@300K)={lt_300:6.2f} | Q-floor(H)={lt_QH:5.1f}, Q-floor(D)={lt_QD:5.1f}")
assert abs(T_cross_rh_H - 96.9) < 0.3
assert log10_tau_fold(0.45, hw_rh_eV, 10.0)[0] > 13.0


# =============================================================================
# 4. Exact Matsubara Migdal-Eliashberg Solver, Anderson Cancellation Theorem,
#    and Quantitative Tc Retention & Figure-of-Merit Bounds
# =============================================================================
section("4. MATSUBARA MIGDAL-ELIASHBERG, ANDERSON CANCELLATION, & Tc RETENTION")


def solve_eliashberg_Tc(w_modes_meV, lam_modes, mu_star=0.10, w_cut_meV=1000.0, N_max=600, drop_lam0=False):
    """Linearized isotropic Matsubara Migdal-Eliashberg Tc solver (Allen & Dynes 1975 folded kernel)."""
    w_modes = np.asarray(w_modes_meV, dtype=float)
    lam_modes = np.asarray(lam_modes, dtype=float)

    def max_eig_minus_one(T_K: float) -> float:
        T = T_K / MEV_TO_K
        N = min(N_max, max(16, int(math.ceil((w_cut_meV / (math.pi * T) - 1.0) / 2.0))))
        n = np.arange(N)
        k = np.arange(2 * N + 1)
        nu_k = 2.0 * math.pi * T * k
        lam_k = np.sum(lam_modes[:, None] * (w_modes[:, None] ** 2) / (w_modes[:, None] ** 2 + nu_k[None, :] ** 2), axis=0)
        if drop_lam0:
            lam_k[0] = 0.0
        csum = np.cumsum(lam_k[:N])
        denom = (2.0 * n + 1.0) + (2.0 * csum - lam_k[0])
        idx_diff = np.abs(n[:, None] - n[None, :])
        idx_sum = n[:, None] + n[None, :] + 1
        M = lam_k[idx_diff] + lam_k[idx_sum] - 2.0 * mu_star
        inv_sd = 1.0 / np.sqrt(denom)
        K = M * np.outer(inv_sd, inv_sd)
        return float(eigh(K, eigvals_only=True)[-1] - 1.0)

    T_lo, T_hi = 0.5, 500.0
    if max_eig_minus_one(T_lo) <= 0.0:
        return 0.0
    while max_eig_minus_one(T_hi) > 0.0:
        T_hi *= 2.0
    return float(brentq(max_eig_minus_one, T_lo, T_hi, xtol=1e-6))


def allen_dynes_Tc(lam: float, wlog_K: float, w2_K: float = None, mu_star: float = 0.10) -> float:
    if w2_K is None:
        w2_K = wlog_K
    Lam1 = 2.46 * (1.0 + 3.8 * mu_star)
    Lam2 = 1.82 * (1.0 + 6.3 * mu_star) * (w2_K / wlog_K)
    f1 = (1.0 + (lam / Lam1) ** 1.5) ** (1.0 / 3.0)
    f2 = 1.0 + ((w2_K / wlog_K - 1.0) * lam**2) / (lam**2 + Lam2**2)
    return float((f1 * f2 * wlog_K / 1.20) * math.exp(-1.04 * (1.0 + lam) / (lam - mu_star * (1.0 + 0.62 * lam))))


# 4A. Verify Allen-Dynes 1975 asymptotic limit Tc / (w_E sqrt(lam)) -> 0.182726 at mu*=0
tc_asymp_test = solve_eliashberg_Tc([100.0], [200.0], mu_star=0.0, w_cut_meV=20000.0, N_max=400)
ratio_asymp = (tc_asymp_test / MEV_TO_K) / (100.0 * math.sqrt(200.0))
print(f"  Allen-Dynes (1975) mu*=0 strong-coupling check (lam=200): Tc/(wE*sqrt(lam)) = {ratio_asymp:.6f} (exact: 0.182726)")
assert abs(ratio_asymp - 0.182726) < 5e-4

# 4B. Verify exact Anderson cancellation of lambda(0) in Matsubara Eliashberg
tc_with0 = solve_eliashberg_Tc([16.0, 150.0], [1.59, 0.53], mu_star=0.10, drop_lam0=False)
tc_drop0 = solve_eliashberg_Tc([16.0, 150.0], [1.59, 0.53], mu_star=0.10, drop_lam0=True)
print(f"  Exact Anderson cancellation of lambda(0): Tc(full)={tc_with0:.8f} K, Tc(lam(0)=0)={tc_drop0:.8f} K, |diff|={abs(tc_with0 - tc_drop0):.2e} K")
assert abs(tc_with0 - tc_drop0) < 1e-7

# 4C. Bimodal Hopfield-invariant soft-mode ceiling & isotope retention for BaSiH8 (2212.09789 Tab 3 & 2112.02131)
# In 2112.02131, soft modes (T2g ~40% + Eg ~35%) carry 75% of lambda in the softened state.
# Calibrate on 25 GPa SSCHA (lam=2.12, wlog=28 meV) with f_s=0.75, w_h=150 meV -> w_s0 = 16.00 meV.
w_h0 = 150.0
lam_s0, lam_h0 = 0.75 * 2.12, 0.25 * 2.12
w_s0 = (28.0 / (w_h0**0.25)) ** (1.0 / 0.75)
eta_s0 = lam_s0 * (w_s0**2)
tc_bsh_iso_25 = solve_eliashberg_Tc([w_s0, w_h0], [lam_s0, lam_h0], mu_star=0.10)
tc_bsh_ceil = solve_eliashberg_Tc([0.05, w_h0], [eta_s0 / (0.05**2), lam_h0], mu_star=0.10)
w2_25 = math.sqrt((lam_s0 * w_s0**2 + lam_h0 * w_h0**2) / 2.12)
tc_ad_25 = allen_dynes_Tc(2.12, 28.0 * MEV_TO_K, w2_25 * MEV_TO_K, mu_star=0.10)

print(f"\n  BaSiH8 25 GPa SSCHA bimodal Eliashberg (f_s=0.75, w_s0={w_s0:.2f} meV, w_h={w_h0:.0f} meV, w2={w2_25:.1f} meV):")
print(f"    Allen-Dynes (w2): {tc_ad_25:.2f} K  |  2-mode ME(iso): {tc_bsh_iso_25:.2f} K  |  Soft-mode ceiling (w_s->0+): {tc_bsh_ceil:.2f} K")
print(f"    Monotonic saturation under Hopfield-invariant softening (fixed eta_s = {eta_s0:.1f} meV^2):")
prev_tc = 0.0
for r in [2.5, 1.5, 1.0, 0.5, 0.15]:
    ws = r * w_s0
    ls = eta_s0 / (ws**2)
    lam_tot = ls + lam_h0
    wlog = (ws**ls * w_h0**lam_h0) ** (1.0 / lam_tot)
    tc_H = solve_eliashberg_Tc([ws, w_h0], [ls, lam_h0], mu_star=0.10)
    tc_D = solve_eliashberg_Tc([ws * eta_D_bsh, w_h0 * eta_D_bsh], [ls, lam_h0], mu_star=0.10)
    print(f"      w_s/w_s0={r:4.2f} (w_s={ws:5.1f} meV) | lam={lam_tot:6.2f}, wlog={wlog:5.1f} meV | Tc(H)={tc_H:5.2f} K, Tc(D)={tc_D:5.2f} K (R_Tc={tc_D/tc_H:.4f})")
    assert tc_H >= prev_tc - 1e-6 and tc_H <= tc_bsh_ceil + 1e-4
    prev_tc = tc_H

# 4D. Fixed-pressure super-BCS isotope exponent vs equal-proximity retention in BaSiH8 -> BaSiD8
# Match Table 3 Harm (lam=1.25, wlog=54) -> SSCHA (lam=2.12, wlog=28) with w_h: 130->110 meV & 160->140 meV
print("\n  BaSiH8 -> BaSiD8 isotope retention: equal-proximity (P_min - 5.1 GPa) vs fixed-P (25 GPa, QI hardening):")
alpha_fp_vals = []
ret_eq_vals = []
for w_h1, w_h2 in [(115.0, 95.0), (130.0, 110.0), (160.0, 140.0)]:
    def err_wlog2(ls1):
        lh1 = 1.25 - ls1
        ws1 = (54.0 / (w_h1 ** (lh1 / 1.25))) ** (1.25 / ls1)
        lh2 = lh1 * (w_h1 / w_h2) ** 2
        ls2 = 2.12 - lh2
        if ls2 <= 0:
            return 1e6
        ws2 = ws1 * math.sqrt(ls1 / ls2)
        return (ws2**ls2 * w_h2**lh2) ** (1.0 / 2.12) - 28.0
    ls1 = brentq(err_wlog2, 0.20, 1.00)
    lh1 = 1.25 - ls1
    ws1 = (54.0 / (w_h1 ** (lh1 / 1.25))) ** (1.25 / ls1)
    lh2 = lh1 * (w_h1 / w_h2) ** 2
    ls2 = 2.12 - lh2
    ws2 = ws1 * math.sqrt(ls1 / ls2)
    eta_s = ls1 * ws1**2
    tc_H = solve_eliashberg_Tc([ws2, w_h2], [ls2, lh2], mu_star=0.10)
    tc_D_eq = solve_eliashberg_Tc([ws2 * eta_D_bsh, w_h2 * eta_D_bsh], [ls2, lh2], mu_star=0.10)
    # Fixed-P = 25 GPa: QI shift reduced by eta_D_bsh -> stiffened bare frequencies
    ws_D_fp = math.sqrt(ws1**2 - eta_D_bsh * (ws1**2 - ws2**2))
    wh_D_fp = w_h1 - eta_D_bsh * (w_h1 - w_h2)
    ls_D_fp = eta_s / (ws_D_fp**2)
    lh_D_fp = lh1 * (w_h1 / wh_D_fp) ** 2
    tc_D_fp = solve_eliashberg_Tc([ws_D_fp * eta_D_bsh, wh_D_fp * eta_D_bsh], [ls_D_fp, lh_D_fp], mu_star=0.10)
    alpha_fp = -math.log(tc_D_fp / tc_H) / math.log(M_D / M_H)
    ret_eq = tc_D_eq / tc_H
    ret_fp = tc_D_fp / tc_H
    alpha_fp_vals.append(alpha_fp)
    ret_eq_vals.append(ret_eq)
    print(f"    w_h={w_h1:.0f}->{w_h2:.0f} meV | R_Tc(eq-prox)={ret_eq:.4f} | R_Tc(fixed 25 GPa)={ret_fp:.4f} | alpha_eff(25 GPa)={alpha_fp:.3f} (>0.50!)")

assert all(0.720 < r < 0.732 for r in ret_eq_vals)
assert all(0.55 < a < 0.60 for a in alpha_fp_vals)

# Check LaBH8 -> LaBD8 equal-proximity retention (eta_D_lbh = 0.7390)
eta_D_lbh = eta_table[("LaBH8", "D")][1]
tc_lbh_50_H = solve_eliashberg_Tc([71.0], [1.54], mu_star=0.09)
tc_lbh_50_D = solve_eliashberg_Tc([71.0 * eta_D_lbh], [1.54], mu_star=0.09)
ret_lbh_D = tc_lbh_50_D / tc_lbh_50_H
print(f"\n  LaBH8 -> LaBD8 equal-proximity ME retention (mu*=0.09): R_Tc = {ret_lbh_D:.4f} (Tc ~ {170.0 * ret_lbh_D:.1f} K vs 170 K SSCHA)")
assert 0.735 < ret_lbh_D < 0.750

# 4E. Cross-family Pickard-Errea-Eremets Figure of Merit S = Tc / sqrt(39^2 + P^2)
print("\n  Cross-family Tc retention & Pickard-Errea-Eremets Figure of Merit S = Tc / sqrt(39^2 + P^2):")
summary_rows = [
    ("H3S (exp, 150 GPa)",                   150.0, 203.0),
    ("LaH10 (exp, 170 GPa)",                 170.0, 250.0),
    ("LaH10 (SSCHA, 129 GPa)",               129.0, 255.3),
    ("LaBeH8 (exp, 80 GPa)",                  80.0, 110.0),
    ("LaBeH8 (theory, 20 GPa)",               20.0, 185.0),
    ("LaBH8 (SSCHA dyn, 77/84 GPa)",          84.0, 170.0),
    ("LaBD8 (this work, dyn 68.5 GPa)",       68.5, 170.0 * ret_lbh_D),
    ("SrSiH8 (anh, 30 GPa)",                  30.0, 126.0),
    ("BaSiH8 (300K kin N=2, 34.9 GPa)",         pkin_table["BaSiH8 @ 300 K"][1],  84.0),
    ("BaSiH8 (SSCHA dyn, 22.6 GPa)",          22.6,  94.0),
    ("BaSiH8 (cryo<=50K kin N=1, 27.6 GPa)",  pkin_table["BaSiH8 @  50 K"][0], 94.0),
    ("BaSiD8 (SSCHA dyn, 17.5 GPa)",          bsh_Pdyn["D"][0], 94.0 * ret_eq_vals[1]),
    ("BaSiD8 (cryo<=50K kin N=1, 22.5 GPa)",  pkin_table["BaSiD8 @  50 K"][0], 94.0 * ret_eq_vals[1]),
    ("BaSiD8 (10K Q-floor N=1, 20.6 GPa)",    pkin_table["BaSiD8 @  10 K (Q-floor)"][0], 94.0 * ret_eq_vals[1]),
    ("Mg2RhH6 (exp 300K, 53 GPa)",            53.0,  29.0),
    ("Mg2RhH6 (exp 300K, 30 GPa)",            30.0,  24.0),
    ("Mg2RhH6 (cryo-quench 0 GPa, iso-ME)",    0.0,  48.5),
]
S_map = {}
for name, P, Tc in summary_rows:
    S = Tc / math.sqrt(39.0**2 + P**2)
    S_map[name] = S
    print(f"    {name:40s} | P={P:5.1f} GPa | Tc={Tc:5.1f} K | S={S:.2f}")

assert S_map["BaSiH8 (cryo<=50K kin N=1, 27.6 GPa)"] > S_map["BaSiH8 (300K kin N=2, 34.9 GPa)"]
assert S_map["Mg2RhH6 (cryo-quench 0 GPa, iso-ME)"] > 2.5 * S_map["Mg2RhH6 (exp 300K, 30 GPa)"]

elapsed = time.perf_counter() - t_start
print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")
