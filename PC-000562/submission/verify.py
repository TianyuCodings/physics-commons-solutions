#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000562 (PC-562):
"Which fully gapped pairing symmetry does CeCu2Si2 realize?"

Pure Python 3 + numpy + scipy, no network calls, deterministic, runtime < 60 s.
Reproduces published baselines FIRST (Nica-Yu-Si 2017 / Pang 2018 d+d,
Cavanagh-Brydon 2020, Zhao et al. PRB 2024, Efremov et al. PRB 2011,
clean/dirty BCS benchmarks, Eremin et al. PRL 2008, Kitagawa/Kittaka NQR),
then rigorously verifies all five original quantitative theorems and sweeps.
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, root
from scipy.special import digamma

t_start = time.time()

# Physical constants & published CeCu2Si2 scales
kB_eV = 8.617333262e-5       # eV / K
kB_meV = 0.08617333262       # meV / K
EULER_GAMMA = 0.5772156649015329
AG_GC = np.pi / np.exp(EULER_GAMMA)  # 1.763877... (g_c = hbar/(tau_imp kB Tc0) for 1/tau = 2*Gamma0)

print("=" * 80)
print("PC-000562 VERIFICATION SUITE — CeCu2Si2 FULLY GAPPED PAIRING SYMMETRY")
print("=" * 80)

# ==============================================================================
# SECTION 1: BASELINE & THEOREM 1 — 4x4 BdG FINITE-BAND-SPLITTING NODE/DOS
#            THEOREM FOR B_1g MATRIX d+d (s*tau_3 / s*Gamma_3)
# ==============================================================================
print("\n[SECTION 1] 4x4 BdG Finite-Band-Splitting Theorem for B_1g Matrix d+d")

def bdg_4x4_eigs(xi0, B, D1, D2):
    H = np.array([
        [xi0 + B,  0.0,      D1,       D2],
        [0.0,      xi0 - B,  D2,      -D1],
        [D1,       D2,     -(xi0 + B), 0.0],
        [D2,      -D1,       0.0,    -(xi0 - B)]
    ], dtype=float)
    return np.linalg.eigvalsh(H)

def bdg_analytic_eigs(xi0, B, D1, D2):
    Em = np.sqrt((np.sqrt(xi0**2 + D2**2) - abs(B))**2 + D1**2)
    Ep = np.sqrt((np.sqrt(xi0**2 + D2**2) + abs(B))**2 + D1**2)
    return Em, Ep

# 1.1 Exact eigenvalue identity check (Nica-Yu-Si 1703.03170 Eq. 4 generalized to arbitrary D1, D2)
rng = np.random.default_rng(2026)
max_eig_err = 0.0
for _ in range(200):
    xi0, B, D1, D2 = rng.uniform(-5.0, 5.0, 4)
    ev = bdg_4x4_eigs(xi0, B, D1, D2)
    Em, Ep = bdg_analytic_eigs(xi0, B, D1, D2)
    max_eig_err = max(max_eig_err, abs(ev[2] - Em), abs(ev[3] - Ep))
assert max_eig_err < 1e-13, f"BdG eigenvalue error {max_eig_err}"
print(f"  [Baseline 1A] 4x4 BdG closed-form E_pm(k) max error (200 trials): {max_eig_err:.2e}")

# 1.2 Exact zero-energy nodes & Fermi-surface spectral weight for delta_E = 2B > 2*D2
D2_exp_meV = 0.55 * 0.65 * kB_meV  # 0.0308 meV (Pang 2018 specific-heat D2 = 0.55 kB Tc, Tc=0.65 K)
deltaE_DFT_meV = 60.0              # Li-Liu-Yang 1801.01690 minimal band splitting
deltaE_CEF_meV = 30.0              # Amorese 2010.01836 CEF splitting
B_DFT = 0.5 * deltaE_DFT_meV
ratio_DFT = B_DFT / D2_exp_meV     # ~ 974

xi_node_DFT = np.sqrt(B_DFT**2 - D2_exp_meV**2)
eps_minus_node_meV = B_DFT - xi_node_DFT  # exact normal-state energy distance from FS
eps_minus_node_mK = (eps_minus_node_meV / kB_meV) * 1e3
ev_node = bdg_4x4_eigs(xi_node_DFT, B_DFT, 0.0, D2_exp_meV)
assert ev_node[2] < 1e-11, f"Expected exact zero node, got {ev_node[2]}"
# Lower-band Fermi-surface quasiparticle coherence weight at exact node
w_FS_DFT = 1.0 / (1.0 + (D2_exp_meV / (B_DFT + xi_node_DFT))**2)
H_node = np.array([
    [xi_node_DFT + B_DFT, 0.0, 0.0, D2_exp_meV],
    [0.0, xi_node_DFT - B_DFT, D2_exp_meV, 0.0],
    [0.0, D2_exp_meV, -(xi_node_DFT + B_DFT), 0.0],
    [D2_exp_meV, 0.0, 0.0, -(xi_node_DFT - B_DFT)]
])
vals_n, vecs_n = np.linalg.eigh(H_node)
v0_n = vecs_n[:, np.argmin(np.abs(vals_n))]
w_FS_num = v0_n[1]**2 + v0_n[3]**2
assert abs(w_FS_num - w_FS_DFT) < 1e-12
print(f"  [Theorem 1A] At CeCu2Si2 delta_E=60 meV, D2=0.55 kB Tc={D2_exp_meV:.4f} meV (B/D2={ratio_DFT:.1f}):")
print(f"    Exact node energy E_- = {ev_node[2]:.2e} meV (omega=0, Fermi level)")
print(f"    Normal-state distance |eps_-(k_node)| = {eps_minus_node_meV:.3e} meV = {eps_minus_node_mK:.3f} mK (<< Tc=650 mK)")
print(f"    Lower-band FS spectral weight w_FS = {w_FS_num:.10f} (analytic {w_FS_DFT:.10f})")

# 1.3 High-precision singular-free DOS quadrature verifying enhanced line-nodal DOS theorem
def exact_dos_dplusd_hp(E, D1_0, D2_0, B):
    if E <= 0.0:
        return 0.0
    if E < D1_0:
        x_max = E / D1_0
        def integ(alpha):
            x = x_max * np.sin(alpha)
            d2 = D2_0 * np.sqrt(max(1.0 - x**2, 0.0))
            u = E * np.cos(alpha)
            acc = 0.0
            for s in (+1.0, -1.0):
                for sgn_u in (+1.0, -1.0):
                    R = -s * abs(B) + sgn_u * u
                    if R > d2 + 1e-15:
                        acc += R / np.sqrt(R**2 - d2**2)
            return (x_max / np.sqrt(1.0 - x**2)) * acc
        val, _ = quad(integ, 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13, limit=200)
        return val / np.pi
    else:
        def integ(alpha):
            x = np.sin(alpha)
            d1 = D1_0 * x
            d2 = D2_0 * np.cos(alpha)
            u = np.sqrt(max(E**2 - d1**2, 1e-30))
            acc = 0.0
            for s in (+1.0, -1.0):
                for sgn_u in (+1.0, -1.0):
                    R = -s * abs(B) + sgn_u * u
                    if R > d2 + 1e-15:
                        acc += (E / u) * (R / np.sqrt(R**2 - d2**2))
            return acc
        val, _ = quad(integ, 0.0, 0.5 * np.pi, epsabs=1e-11, epsrel=1e-11, limit=200)
        return val / np.pi

D1_pang, D2_pang = 2.08, 0.55  # Pang 1605.04786 specific-heat fit (units of kB Tc)
# Normal-state normalization check
dos_n_chk = exact_dos_dplusd_hp(1.0, 0.0, 0.0, 1.5)
assert abs(dos_n_chk - 1.0) < 1e-12
# Low-E linear slope theorem check: N(E)/N0 = (E / D1_0) / sqrt(1 - (D2_0 / B)^2)
E_tiny = 1e-5
print("  [Theorem 1B] Exact Enhanced Line-Nodal DOS Slope N(E)/(N0*E) = [D1*sqrt(1-(D2/B)^2)]^-1:")
for B_rat in [1.05, 1.5, 5.0, 100.0, 974.0]:
    s_num = exact_dos_dplusd_hp(E_tiny, D1_pang, D2_pang, B_rat * D2_pang) / E_tiny
    s_ana = (1.0 / D1_pang) / np.sqrt(1.0 - (1.0 / B_rat)**2)
    rel_err = abs(s_num - s_ana) / s_ana
    assert rel_err < 1e-7, f"DOS slope mismatch at B/D2={B_rat}: {rel_err}"
    print(f"    B/D2={B_rat:6.2f}: numeric={s_num:.10f}, analytic={s_ana:.10f}, rel_err={rel_err:.2e}")

# 1.4 Specific heat Ce(T)/(gamma_N T) at T/Tc = 0.08 (~50 mK, Yamashita exp ~0.020, Kittaka ~0.035)
def fast_dos_grid_dplusd(E_arr, D1_0, D2_0, B, n_phi=1500):
    phi = (np.arange(n_phi) + 0.5) * (np.pi / 4.0) / n_phi
    d1 = D1_0 * np.cos(2.0 * phi)
    d2 = D2_0 * np.sin(2.0 * phi)
    dos = np.zeros_like(E_arr)
    for i, E in enumerate(E_arr):
        m = E > np.abs(d1)
        if not np.any(m):
            continue
        u = np.sqrt(E**2 - d1[m]**2)
        d2m = np.abs(d2[m])
        acc = np.zeros_like(u)
        for s in (+1.0, -1.0):
            for sgn_u in (+1.0, -1.0):
                R = -s * abs(B) + sgn_u * u
                v = R > d2m + 1e-14
                if np.any(v):
                    acc[v] += (E / u[v]) * (R[v] / np.sqrt(R[v]**2 - d2m[v]**2))
        dos[i] = 0.5 * np.sum(acc) / n_phi
    return dos

E_c = np.linspace(1e-4, 12.0, 2500)
def Ce_over_gT(dos_arr, t):
    x = E_c / (2.0 * t)
    sech2 = np.where(x < 80.0, 1.0 / np.cosh(np.minimum(x, 80.0))**2, 0.0)
    return (3.0 / (2.0 * np.pi**2 * t**3)) * np.trapezoid((E_c**2) * dos_arr * sech2, E_c)

ce_B0 = Ce_over_gT(fast_dos_grid_dplusd(E_c, D1_pang, D2_pang, 0.0), 0.08)
ce_B05 = Ce_over_gT(fast_dos_grid_dplusd(E_c, D1_pang, D2_pang, 0.5 * D2_pang), 0.08)
ce_B10 = Ce_over_gT(fast_dos_grid_dplusd(E_c, D1_pang, D2_pang, 1.0 * D2_pang), 0.08)
ce_B15 = Ce_over_gT(fast_dos_grid_dplusd(E_c, D1_pang, D2_pang, 1.5 * D2_pang), 0.08)
ce_B500 = Ce_over_gT(fast_dos_grid_dplusd(E_c, D1_pang, D2_pang, 500.0 * D2_pang), 0.08)
assert ce_B0 < 0.02 and ce_B500 > 0.12
# Exact splitting ceiling: E_min = D2 - delta_E/2 >= E_min_exp -> delta_E <= 2*(D_max - E_min_exp)
D_max_meV = 2.50 * 0.65 * kB_meV  # 0.140 meV (Pang penetration depth upper D1)
E_min_meV = 0.55 * 0.65 * kB_meV  # 0.0308 meV
deltaE_ceil_meV = 2.0 * (D_max_meV - E_min_meV)
print(f"  [Baseline 1B & Theorem 1C] Low-T Ce/(gamma_N T) at T/Tc=0.08 (~50 mK, Yamashita exp=0.020):")
print(f"    Degenerate B=0 (Pang 2018 baseline): {ce_B0:.4f}")
print(f"    B=0.5*D2: {ce_B05:.4f} | B=1.0*D2: {ce_B10:.4f} | B=1.5*D2: {ce_B15:.4f} | B=500*D2 (CeCu2Si2): {ce_B500:.4f} ({ce_B500/0.020:.1f}x exp!)")
print(f"    Strict full-gap band-splitting ceiling: delta_E < {deltaE_ceil_meV:.3f} meV (vs 30 meV CEF / 60 meV DFT+U = {deltaE_CEF_meV/deltaE_ceil_meV:.0f}x-{deltaE_DFT_meV/deltaE_ceil_meV:.0f}x too large)")

# ==============================================================================
# SECTION 2: BASELINE & THEOREM 2 — EXACT ALL-ORDERS 4x4 T-MATRIX PAIR-BREAKING
#            FOR s*tau_3 AND s*Gamma_3 (EXTENDING CAVANAGH-BRYDON 1908.09476)
# ==============================================================================
print("\n[SECTION 2] Exact All-Orders 4x4 T-Matrix Pair-Breaking for s*tau_3 and s*Gamma_3")

tau0 = np.eye(2, dtype=complex)
tau1 = np.array([[0, 1], [1, 0]], dtype=complex)
tau3 = np.array([[1, 0], [0, -1]], dtype=complex)

def check_stau3_4x4(B_val, F_C, V0, Nbar=1.0, n_imp=0.01):
    gN = -1j * np.pi * Nbar * tau0
    V = V0 * tau0
    TN_p = np.linalg.solve(tau0 - V @ gN, V)
    TN_m = np.linalg.solve(tau0 - V @ (-gN), V)
    Gamma0 = -n_imp * np.imag(TN_p[0, 0])
    wn = np.pi
    wt = wn + Gamma0
    t_grid = np.linspace(-0.5 * np.pi + 1e-5, 0.5 * np.pi - 1e-5, 16000)
    scale = abs(B_val) + wt
    xi = scale * np.tan(t_grid)
    dxi = scale / np.cos(t_grid)**2 * (t_grid[1] - t_grid[0])
    phi0 = np.arcsin(np.sqrt(F_C))
    phis = [phi0, np.pi - phi0, -phi0, np.pi + phi0]
    f_mat = np.zeros((2, 2), dtype=complex)
    for ph in phis:
        HB = B_val * (np.cos(ph) * tau3 + np.sin(ph) * tau1)
        Gp = ((1j * wt - xi)[:, None, None] * tau0 + HB[None, :, :]) / ((1j * wt - xi)**2 - B_val**2)[:, None, None]
        Gm = ((-1j * wt - xi)[:, None, None] * tau0 + HB[None, :, :]) / ((-1j * wt - xi)**2 - B_val**2)[:, None, None]
        prod = np.einsum('nij,jk,nkl->nil', Gp, tau3, Gm)
        f_mat += (Nbar / len(phis)) * np.sum(prod * dxi[:, None, None], axis=0)
    SigmaA = n_imp * (TN_p @ f_mat @ TN_m)
    Gpb_num = (Gamma0 - wt * np.real(SigmaA[0, 0])) / Gamma0
    Gpb_ana = F_C * (B_val**2 / (wt**2 + B_val**2))
    return Gpb_num, Gpb_ana

print("  [Baseline 2A & Theorem 2A] s*tau_3 all-orders 4x4 T-matrix: Gamma_pb/Gamma_0 = F_C * B^2/((|wn|+Gamma_0)^2 + B^2)")
for V0 in [0.05, 5.0]:  # Born and Unitary!
    for B_val in [0.0, 2.0, 500.0]:
        rn, ra = check_stau3_4x4(B_val, 0.50, V0)
        assert abs(rn - ra) < 1e-4, f"s*tau_3 mismatch: {rn} vs {ra}"
        tag = "Cavanagh-Brydon Born/Unitary limit" if B_val == 500.0 else ("Degenerate Anderson limit" if B_val == 0.0 else "Finite-B crossover")
        print(f"    V0={V0:4.2f}, F_C=0.50, B/T={B_val:5.1f} ({tag}): num={rn:.6f}, ana={ra:.6f}")

print("  [Theorem 2B] s*Gamma_3 (Gamma_7 + Gamma_6, Nica-Si 2021) exact all-orders phase-shift theorem:")
print("               Gamma_pb / Gamma_avg = sin^2(delta_7 - delta_6) / [sin^2(delta_7) + sin^2(delta_6)]")
for label, V7, V6 in [
    ("Ce vacancy (unitary f, V7=10, V6=0)", 10.0, 0.0),
    ("Ce vacancy (weak c, V7=10, V6=0.05)", 10.0, 0.05),
    ("Cu defect  (V7=0, V6=1.0)", 0.0, 1.0),
    ("Equal orbital (V7=V6=0.1, Anderson)", 0.1, 0.1),
]:
    t7 = V7 / (1.0 + 1j * np.pi * V7)
    t6 = V6 / (1.0 + 1j * np.pi * V6)
    Gavg = 0.5 * (-np.imag(t7) - np.imag(t6))
    Gpb = Gavg - np.pi * np.real(t7 * np.conj(t6))
    d7, d6 = np.arctan(np.pi * V7), np.arctan(np.pi * V6)
    rat_ana = np.sin(d7 - d6)**2 / (np.sin(d7)**2 + np.sin(d6)**2)
    assert abs(Gpb / Gavg - rat_ana) < 1e-13
    gc = AG_GC / rat_ana if rat_ana > 1e-12 else np.inf
    print(f"    {label:38s}: G_pb/G_avg={rat_ana:.4f}, g_c={gc:5.2f} (vs Takenaka 21.1 / Yamashita 30.6)")

# ==============================================================================
# SECTION 3: EXACT INTRABAND-ELIMINATED NONLINEAR TWO-BAND SCTMA ENGINE
#            REPRODUCING ZHAO (2403.01455), EFREMOV (1104.3840), BCS BASELINES
#            AND PROVING THEOREMS 3 & 4 (s_pm AUDIT + DOUBLE-BOUNDARY GAPLESS
#            WINDOW + FULL KITTAKA-BOX EXCLUSION + s_++ KONDO-HOLE MATCH)
# ==============================================================================
print("\n[SECTION 3] Exact Nonlinear Two-Band SCTMA: Audit of Zhao 2024 (2403.01455) & General s_pm vs s_++")

Tc0 = 1.0
wc = 50.0 * Tc0
L00 = digamma(0.5 + wc / (2.0 * np.pi * Tc0)) - digamma(0.5)
lam_max = 1.0 / L00

def normal_D(Na, Nb, u, v):
    return (1.0 + np.pi**2 * u**2 * (Na**2 + Nb**2)
            + np.pi**4 * Na**2 * Nb**2 * (u**2 - v**2)**2
            + 2.0 * np.pi**2 * v**2 * Na * Nb)

def eta_T_func(Na, Nb, u, v):
    D0 = 1.0 + np.pi**2 * u**2 * (Na**2 + Nb**2) + np.pi**4 * Na**2 * Nb**2 * (u**2 - v**2)**2
    D1 = 2.0 * np.pi**2 * v**2 * Na * Nb
    return D1 / D0, D0, D1

def solve_Tc(lam, Na, Nb, Gab, Gba, Gm=0.0):
    L00_m = 1.0 / np.max(np.real(np.linalg.eigvals(lam)))
    Gsum = Gab + Gba
    wa, wb = Na / (Na + Nb), Nb / (Na + Nb)
    def det_f(Tc):
        Lb = L00_m + np.log(Tc0 / Tc)
        L0 = Lb - (digamma(0.5 + Gm / (2.0 * np.pi * Tc)) - digamma(0.5))
        L1 = Lb - (digamma(0.5 + (Gsum + Gm) / (2.0 * np.pi * Tc)) - digamma(0.5))
        M = np.array([[wa * L0 + wb * L1, wb * (L0 - L1)], [wa * (L0 - L1), wb * L0 + wa * L1]])
        return np.max(np.real(np.linalg.eigvals(lam @ M))) - 1.0
    if Gab == 0.0 and Gba == 0.0 and Gm == 0.0:
        return Tc0
    if det_f(1e-6) < 0.0:
        return 0.0
    if det_f(Tc0 * (1.0 - 1e-11)) >= 0.0:
        return Tc0
    return brentq(det_f, 1e-6, Tc0 * (1.0 - 1e-11), xtol=1e-11)

def solve_theta_exact_matsubara(wn, Da, Db, Gab, Gba, eta_T, Gm=0.0):
    """Exact global bijection x_i = tan(theta_i) in (-inf, +inf) guaranteeing cos(theta_i) > 0."""
    det = (wn + Gab + Gm) * (wn + Gba + Gm) - Gab * Gba
    xa = ((wn + Gba + Gm) * Da + Gab * Db) / det
    xb = (Gba * Da + (wn + Gab + Gm) * Db) / det
    for _ in range(80):
        ra = np.sqrt(1.0 + xa**2)
        rb = np.sqrt(1.0 + xb**2)
        cd = (1.0 + xa * xb) / (ra * rb)
        denom = 1.0 + eta_T * cd
        fac = (1.0 + eta_T) / denom
        f1 = wn * xa - Da + Gm * xa / ra + Gab * fac * (xa - xb) / rb
        f2 = wn * xb - Db + Gm * xb / rb + Gba * fac * (xb - xa) / ra
        if max(np.max(np.abs(f1)), np.max(np.abs(f2))) < 1e-12 * (np.max(wn) + abs(Da) + abs(Db) + Gab + Gba + 1e-20):
            break
        dcd_a = (xb - xa) / (ra**3 * rb)
        dcd_b = (xa - xb) / (ra * rb**3)
        dfac_a = -fac * eta_T * dcd_a / denom
        dfac_b = -fac * eta_T * dcd_b / denom
        J11 = wn + Gm / (ra**3) + Gab * (fac / rb + dfac_a * (xa - xb) / rb)
        J12 = Gab * (fac * (-1.0 - xa * xb) / (rb**3) + dfac_b * (xa - xb) / rb)
        J21 = Gba * (fac * (-1.0 - xa * xb) / (ra**3) + dfac_a * (xb - xa) / ra)
        J22 = wn + Gm / (rb**3) + Gba * (fac / ra + dfac_b * (xb - xa) / ra)
        detJ = J11 * J22 - J12 * J21
        dxa = (J22 * f1 - J12 * f2) / detJ
        dxb = (-J21 * f1 + J11 * f2) / detJ
        step = np.maximum(np.abs(dxa), np.abs(dxb))
        scale = np.minimum(1.0, 2.0 * np.maximum(1.0, np.maximum(np.abs(xa), np.abs(xb))) / np.maximum(step, 1e-12))
        xa -= scale * dxa
        xb -= scale * dxb
    ra = np.sqrt(1.0 + xa**2)
    rb = np.sqrt(1.0 + xb**2)
    cd = (1.0 + xa * xb) / (ra * rb)
    fac = (1.0 + eta_T) / (1.0 + eta_T * cd)
    f1 = wn * xa - Da + Gm * xa / ra + Gab * fac * (xa - xb) / rb
    f2 = wn * xb - Db + Gm * xb / rb + Gba * fac * (xb - xa) / ra
    assert max(np.max(np.abs(f1)), np.max(np.abs(f2))) < 1e-9 * (np.max(wn) + abs(Da) + abs(Db) + Gab + Gba + 1.0)
    return np.arctan(xa), np.arctan(xb)

def solve_gap_exact(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=0.0, init_Delta=None):
    n_needed = max(400, min(int(np.ceil(max(80.0, 25.0 * (Gab + Gba + Gm + 1.0)) / (2.0 * np.pi * T))), 4000))
    wn = np.pi * T * (2 * np.arange(n_needed) + 1)
    wn_cut = 2.0 * np.pi * T * n_needed
    L_T = digamma(0.5 + wc / (2.0 * np.pi * T)) - digamma(0.5)
    def residual(Delta):
        ta, tb = solve_theta_exact_matsubara(wn, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
        c2_a = -(Gm * Delta[0] + Gab * (Delta[0] - Delta[1]))
        c2_b = -(Gm * Delta[1] + Gba * (Delta[1] - Delta[0]))
        Sa = Delta[0] * L_T + 2.0 * np.pi * T * np.sum(np.sin(ta) - Delta[0] / wn) + c2_a / wn_cut
        Sb = Delta[1] * L_T + 2.0 * np.pi * T * np.sum(np.sin(tb) - Delta[1] / wn) + c2_b / wn_cut
        return Delta - lam @ np.array([Sa, Sb])
    if init_Delta is None:
        evals, evecs = np.linalg.eig(lam)
        vec = np.real(evecs[:, np.argmax(np.real(evals))])
        vec /= np.max(np.abs(vec))
        if vec[0] < 0:
            vec = -vec
        init_Delta = 2.0 * Tc0 * vec
    sol = root(residual, np.array(init_Delta, dtype=float), method='hybr', tol=1e-12)
    Delta = sol.x
    if np.linalg.norm(Delta) < 1e-4 * T:
        sol = root(residual, 1.8 * max(T, 0.2) * np.sign(init_Delta + 1e-12), method='hybr', tol=1e-12)
        Delta = sol.x
    res = np.linalg.norm(residual(Delta))
    assert res < 1e-10, f"Gap residual failed: {res}"
    ta, tb = solve_theta_exact_matsubara(wn, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
    return Delta, wn, ta, tb

def exact_zero_energy_dos(Da, Db, Gab, Gba, eta_T):
    for t1_0, t2_0 in [(0.5, -0.5), (1.2, 0.0), (1.0, -0.2), (1.3, 0.3), (0.2, -0.2)]:
        t1, t2 = t1_0, t2_0
        for _ in range(80):
            cd, sd = np.cos(t1 - t2), np.sin(t1 - t2)
            denom = 1.0 + eta_T * cd
            if abs(denom) < 1e-12:
                break
            fac = (1.0 + eta_T) / denom
            dfac = (1.0 + eta_T) * eta_T * sd / (denom**2)
            f1 = -Da * np.cos(t1) + Gab * fac * sd
            f2 = -Db * np.cos(t2) - Gba * fac * sd
            if max(abs(f1), abs(f2)) < 1e-13:
                c1, c2 = np.cos(t1), np.cos(t2)
                if c1 > 1e-5 and c2 > 1e-5 and abs(t1) < 0.5 * np.pi and abs(t2) < 0.5 * np.pi:
                    return c1, c2
                break
            d_fs = dfac * sd + fac * cd
            J11 = Da * np.sin(t1) + Gab * d_fs
            J12 = -Gab * d_fs
            J21 = -Gba * d_fs
            J22 = Db * np.sin(t2) + Gba * d_fs
            det = J11 * J22 - J12 * J21
            if abs(det) < 1e-14:
                break
            dt1 = (J22 * f1 - J12 * f2) / det
            dt2 = (-J21 * f1 + J11 * f2) / det
            sc = min(1.0, 0.25 / max(abs(dt1), abs(dt2), 1e-12))
            t1 -= sc * dt1
            t2 -= sc * dt2
    return 0.0, 0.0

def calc_rho_s_exact_em(wn, ta, tb, Da, Db, Gia, Gib, Gab, Gba, eta_T, T, Gm=0.0, weights=(0.5, 0.5)):
    """Exact superfluid density with Gauss-Legendre + Euler-Maclaurin high-wn tail."""
    ca, sa = np.cos(ta), np.sin(ta)
    cb, sb = np.cos(tb), np.sin(tb)
    cd = np.cos(ta - tb)
    fac = (1.0 + eta_T) / (1.0 + eta_T * cd)
    ra = ca * wn + sa * Da + 0.5 * Gm * (ca**2 - sa**2) + (Gia + Gab * cd) * fac
    rb = cb * wn + sb * Db + 0.5 * Gm * (cb**2 - sb**2) + (Gib + Gba * cd) * fac
    h = 2.0 * np.pi * T
    W = h * len(wn)
    ug, wg = np.polynomial.legendre.leggauss(16)
    u = 0.5 * (ug + 1.0)
    w_gl = W / u
    def tail_band(D_val, G_tot):
        def f_ex(w):
            return (D_val**2 / (w**2 + D_val**2)) / (np.sqrt(w**2 + D_val**2) + G_tot)
        I_ex = 0.5 * np.sum(wg * f_ex(w_gl) * (W / u**2))
        eps = 1e-4 * W
        fp = (f_ex(W + eps) - f_ex(W - eps)) / (2.0 * eps)
        return I_ex + (h**2 / 24.0) * fp
    rho_a = h * np.sum((sa**2) / ra) + tail_band(Da, Gia + Gab + 0.5 * Gm)
    rho_b = h * np.sum((sb**2) / rb) + tail_band(Db, Gib + Gba + 0.5 * Gm)
    return weights[0] * rho_a + weights[1] * rho_b, rho_a, rho_b

def eval_penetration_exact(lam, Na, Nb, Gia, Gib, Gab, Gba, eta_T, Tc, Gm=0.0, weights=(0.5, 0.5)):
    T_fracs = np.array([0.04, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20, 0.25, 0.30, 0.50])
    rhos = np.zeros(len(T_fracs))
    D_prev = None
    D_low = None
    for i, tf in enumerate(T_fracs):
        T = tf * Tc
        D, wn, ta, tb = solve_gap_exact(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=Gm, init_Delta=D_prev)
        D_prev = D
        if i == 0:
            D_low = D
        Gmax = max(Gia, Gib) + Gab + Gba + Gm
        wn_need = max(150.0 * Tc, 60.0 * Gmax)
        if wn[-1] < wn_need:
            n_rho = min(int(np.ceil(wn_need / (2.0 * np.pi * T))), 15000)
            wn_r = np.pi * T * (2 * np.arange(n_rho) + 1)
            ta_r, tb_r = solve_theta_exact_matsubara(wn_r, D[0], D[1], Gab, Gba, eta_T, Gm=Gm)
        else:
            wn_r, ta_r, tb_r = wn, ta, tb
        rhos[i], _, _ = calc_rho_s_exact_em(wn_r, ta_r, tb_r, D[0], D[1], Gia, Gib, Gab, Gba, eta_T, T, Gm=Gm, weights=weights)
    rho_norm = rhos / rhos[0]
    dlam = rho_norm**(-0.5) - 1.0
    t_sub = T_fracs[1:8]
    dl_sub = dlam[1:8]
    mask = dl_sub > 1e-11
    n_025 = np.polyfit(np.log(t_sub[mask]), np.log(dl_sub[mask]), 1)[0] if np.sum(mask) >= 3 else np.nan
    n_020 = np.polyfit(np.log(T_fracs[1:7][dlam[1:7]>1e-11]), np.log(dlam[1:7][dlam[1:7]>1e-11]), 1)[0] if np.sum(dlam[1:7]>1e-11) >= 3 else np.nan
    D_fit = -np.polyfit(1.0 / t_sub[mask], np.log(dl_sub[mask] * np.sqrt(t_sub[mask])), 1)[0] if np.sum(mask) >= 3 else np.nan
    c1, c2 = exact_zero_energy_dos(D_low[0], D_low[1], Gab, Gba, eta_T) if Gm == 0.0 else (0.0, 0.0)
    return rhos[0], rho_norm[-1], n_020, n_025, D_fit, D_low, (c1, c2)

def build_lam(N1, N2, rD, avg_lam):
    A = np.array([
        [N1, N2 * rD, 0.0],
        [0.0, N1, N2 * rD],
        [N1**2 / (N1 + N2), 2.0 * N1 * N2 / (N1 + N2), N2**2 / (N1 + N2)]
    ])
    V11, V12, V22 = np.linalg.solve(A, [lam_max, lam_max * rD, avg_lam])
    return np.array([[V11 * N1, V12 * N2], [V12 * N1, V22 * N2]])

# 3.1 Clean & Dirty Single-Gap BCS Baselines (Euler-Maclaurin exact!)
lam_1b = np.array([[lam_max, 0.0], [0.0, 0.0]])
_, r50_clean, _, _, _, _, _ = eval_penetration_exact(lam_1b, 1.0, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, weights=(1.0, 0.0))
_, r50_dirty, _, _, _, _, _ = eval_penetration_exact(lam_1b, 1.0, 0.01, 200.0, 200.0, 0.0, 0.0, 0.0, 1.0, weights=(1.0, 0.0))
# Check exact dirty-limit formula tanh(Delta(T)/(2T)) at T=0.10 Tc
wn_chk = np.pi * 0.10 * (2 * np.arange(1200) + 1)
ta_chk = np.arctan2(1.763877, wn_chk)
tb_chk = np.zeros_like(wn_chk)
r_dirty_010, _, _ = calc_rho_s_exact_em(wn_chk, ta_chk, tb_chk, 1.763877, 0.0, 200.0, 0.0, 0.0, 0.0, 0.0, 0.10, weights=(1.0, 0.0))
wn_chk0 = np.pi * 0.04 * (2 * np.arange(3000) + 1)
ta_chk0 = np.arctan2(1.763877, wn_chk0)
r_dirty_004, _, _ = calc_rho_s_exact_em(wn_chk0, ta_chk0, np.zeros_like(wn_chk0), 1.763877, 0.0, 200.0, 0.0, 0.0, 0.0, 0.0, 0.04, weights=(1.0, 0.0))
err_dirty_tanh = abs(r_dirty_010 / r_dirty_004 - np.tanh(1.763877 / 0.20))
assert abs(r50_clean - 0.834) < 0.002 and abs(r50_dirty - 0.894) < 0.005 and err_dirty_tanh < 1e-7
print(f"  [Baseline 3A] Single-gap BCS: clean rho_s(0.5 Tc)={r50_clean:.4f} (0.834), dirty={r50_dirty:.4f} (0.894), tanh(D/2T) err={err_dirty_tanh:.2e}")

# 3.2 Reproduce Zhao et al. (PRB 2024, 2403.01455) Baseline & Theorem 3 Audit!
Na_z, Nb_z = 10.5, 1.75
Tc0_z_eV = 0.6 * kB_eV
Uc_z = 1.0 / np.sqrt(np.pi**2 * Na_z * Nb_z * (1.0 - 0.8**2))
gamma_z = 0.5 + np.sqrt(Na_z * Nb_z) / (Na_z + Nb_z)
lam_z = np.array([[0.0, -Nb_z], [-Na_z, 0.0]]) / (np.sqrt(Na_z * Nb_z) * L00)
# Check exact AM-GM upper bound on eta_T for all u in [1e-3, 1e3]
u_scan = np.logspace(-3, 3, 2000)
for r_val in [0.5, 0.8, 1.0]:
    eta_vals = np.array([eta_T_func(Na_z, Nb_z, u, r_val * u)[0] for u in u_scan])
    eta_bound = 2.0 * r_val**2 * Na_z * Nb_z / (Na_z**2 + Nb_z**2 + 2.0 * abs(1.0 - r_val**2) * Na_z * Nb_z)
    assert np.max(eta_vals) <= eta_bound + 1e-12
    assert abs(np.max(eta_vals) - eta_bound) < 1e-3
print(f"  [Baseline 3B & Theorem 3A] Zhao 2024 (Na=10.5, Nb=1.75): Uc(r=0.8)={Uc_z:.4f} eV, gamma={gamma_z:.5f}")
print(f"    Exact AM-GM upper bound eta_T_max(r=0.8)={2*0.64*Na_z*Nb_z/(Na_z**2+Nb_z**2+2*0.36*Na_z*Nb_z):.4f}, eta_T_max(r=1.0)={2*Na_z*Nb_z/(Na_z**2+Nb_z**2):.4f}")

# Audit Zhao 2024 at n_imp=0.02 (Fig. 3a baseline) AND at Takenaka's actual Tc/Tc0 = 0.45!
Gsum_45_z = brentq(lambda G: solve_Tc(lam_z, Na_z, Nb_z, G*Nb_z/(Na_z+Nb_z), G*Na_z/(Na_z+Nb_z)) - 0.45, 1e-5, 10.0)
print(f"  [Theorem 3B] Zhao 2024 Audit at Fig. 3(a) (n_imp=0.02, r=0.8) & Takenaka Tc/Tc0=0.45 (Gsum/Tc0={Gsum_45_z:.4f}):")
for u in [0.1, 1.0, 2.0, 2.5, 10.0]:
    v = 0.8 * u
    D_z = normal_D(Na_z, Nb_z, u, v)
    # Fig 3(a) Tc/Tc0 at n_imp = 0.02:
    G_fig3 = np.pi * 0.02 * (Na_z + Nb_z) * v**2 / (D_z * Tc0_z_eV)
    tc_fig3 = solve_Tc(lam_z, Na_z, Nb_z, G_fig3*Nb_z/(Na_z+Nb_z), G_fig3*Na_z/(Na_z+Nb_z))
    # Required n_imp & transport g_a, g_b to ACTUALLY reach Takenaka Tc/Tc0 = 0.45!
    n_req = (Gsum_45_z * Tc0_z_eV) * D_z / (np.pi * (Na_z + Nb_z) * v**2)
    Aa = np.pi * Na_z * (u**2 + np.pi**2 * Nb_z**2 * (u**2 - v**2)**2)
    Ab = np.pi * Nb_z * (u**2 + np.pi**2 * Na_z**2 * (u**2 - v**2)**2)
    ga_45 = 2.0 * (n_req * (Aa + np.pi * Nb_z * v**2) / D_z) / Tc0_z_eV
    gb_45 = 2.0 * (n_req * (Ab + np.pi * Na_z * v**2) / D_z) / Tc0_z_eV
    print(f"    u={u:5.2f} eV: Tc(n=2%)={tc_fig3:.4f} | To reach Tc=0.45: n_imp={n_req:.4f} ({n_req*100:5.2f}%), g_a={ga_45:6.1f}, g_b={gb_45:7.1f}")
# Assert key contradiction at u=10 eV:
D_10 = normal_D(Na_z, Nb_z, 10.0, 8.0)
n_req_10 = (Gsum_45_z * Tc0_z_eV) * D_10 / (np.pi * (Na_z + Nb_z) * 64.0)
assert n_req_10 > 0.60, f"Expected unphysical n_imp > 60% at u=10 eV, got {n_req_10}"

# Band-gap inversion & specific-heat jump check for Zhao pure-interband s_pm:
D_z_clean, _, _, _ = solve_gap_exact(lam_z, Na_z, Nb_z, 0.0, 0.0, 0.0, 0.03)
wa_z, wb_z = Na_z / (Na_z + Nb_z), Nb_z / (Na_z + Nb_z)
dC_zhao = 1.426 * (wa_z + wb_z * (Na_z / Nb_z))**2 / (wa_z + wb_z * (Na_z / Nb_z)**2)
assert abs(dC_zhao - 0.6984) < 0.002
# Check light-band-dominated rho_s(0.5 Tc) shift in Zhao (2024) at u=1.0 eV, r=0.8:
eta_z1, D0_z1, D1_z1 = eta_T_func(Na_z, Nb_z, 1.0, 0.8)
D_Nz1 = D0_z1 + D1_z1
Aa_z1 = np.pi * Na_z * (1.0 + np.pi**2 * Nb_z**2 * (1.0 - 0.64)**2)
Ab_z1 = np.pi * Nb_z * (1.0 + np.pi**2 * Na_z**2 * (1.0 - 0.64)**2)
n_z1_45 = Gsum_45_z * D_Nz1 / (np.pi * (Na_z + Nb_z) * 0.64)
_, r50_z_clean, _, _, _, _, _ = eval_penetration_exact(lam_z, Na_z, Nb_z, 0.0, 0.0, 0.0, 0.0, eta_z1, 1.0, weights=(0.20, 0.80))
_, r50_z_45, _, _, _, _, _ = eval_penetration_exact(lam_z, Na_z, Nb_z, n_z1_45*Aa_z1/D_Nz1, n_z1_45*Ab_z1/D_Nz1, Gsum_45_z*wb_z, Gsum_45_z*wa_z, eta_z1, 0.45, weights=(0.20, 0.80))
assert r50_z_45 < r50_z_clean - 0.08  # moves DOWNWARD, opposite to Takenaka Fig. 4!
print(f"  [Theorem 3C] Zhao 2024 thermodynamic & superfluid inversion:")
print(f"    Clean |Da|/Tc0={abs(D_z_clean[0]):.3f} (85.7% heavy), |Db|/Tc0={abs(D_z_clean[1]):.3f} (14.3% light), dC/(gamma Tc)={dC_zhao:.4f} (vs 1.2-1.4 exp)")
print(f"    Light-band-dominated rho_s(0.5 Tc)/rho0 shifts DOWNWARD: {r50_z_clean:.4f} -> {r50_z_45:.4f} (opposite Takenaka Fig. 4!)")

# 3.3 Theorem 4 — Exact Double-Boundary Gapless Window & Full 36-Model Kittaka Box Exclusion of s_pm!
print("\n  [Theorem 4A] Exact Double-Boundary Gapless Window Verification (w1=0.65, w2=0.35, clean rD=-0.375, <lam>=0):")
w1, w2 = 0.65, 0.35
lam_k0 = build_lam(w1, w2, -0.375, 0.0)
for Gsum in [0.0, 0.20, 0.40, 0.65, 0.75, 0.85, 1.00, 1.20]:
    tc = solve_Tc(lam_k0, w1, w2, Gsum * w2, Gsum * w1)
    D, wn, ta, tb = solve_gap_exact(lam_k0, w1, w2, Gsum * w2, Gsum * w1, 0.0, 0.04 * tc)
    c1, c2 = exact_zero_energy_dos(D[0], D[1], Gsum * w2, Gsum * w1, 0.0)
    G_low = (Gsum * w1 / abs(D[1]) + Gsum * w2 / abs(D[0])) if D[0] * D[1] < 0 else 0.0
    G_high = (Gsum * w1 / abs(D[1]) - Gsum * w2 / abs(D[0])) if D[0] * D[1] < 0 else 2.0
    in_window = (G_low > 1.0) and (G_high < 1.0)
    assert (c2 > 0.01) == in_window, f"Double-boundary mismatch at G={Gsum}: c2={c2}, Gl={G_low}, Gh={G_high}"
    print(f"    G={Gsum:4.2f}, Tc={tc:.3f}: G_low={G_low:.3f}, G_high={G_high:.3f} | N1(0)={c1:.3f}, N2(0)={c2:.3f} | sin(tb0)={np.sin(tb[0]):+.3f} [{'GAPLESS' if in_window else 'gapped'}]")

# 3.4 Full 36-model Kittaka-allowed s_pm box sweep (eta_T=0 best case!) + eta_T > 0 monotonicity check
print("\n  [Theorem 4B] Full 36-Model Kittaka-Allowed s_pm Parameter Box (w1 in [0.55,0.85], |rD| in [0.30,0.45], <lam>/lm in {-0.5,0,+0.5}):")
n_total_models = 0
n_fail_31 = 0
n_kittaka27 = 0
n_kittaka27_below2 = 0
max_min_n_27 = 0.0
max_min_n_36 = 0.0
for w1_s in [0.55, 0.65, 0.75, 0.85]:
    w2_s = 1.0 - w1_s
    for rD_abs in [0.30, 0.375, 0.45]:
        for avg_f in [-0.5, 0.0, +0.5]:
            lam_s = build_lam(w1_s, w2_s, -rD_abs, avg_f * lam_max)
            min_n = 99.0
            for tc_tgt in [0.73, 0.65, 0.55, 0.45]:
                Gsum = brentq(lambda G: solve_Tc(lam_s, w1_s, w2_s, G*w2_s, G*w1_s) - tc_tgt, 1e-5, 30.0)
                _, _, _, n25, _, _, _ = eval_penetration_exact(
                    lam_s, w1_s, w2_s, 10.0*Gsum, 10.0*Gsum, Gsum*w2_s, Gsum*w1_s, 0.0, tc_tgt, weights=(0.50, 0.50)
                )
                if np.isfinite(n25):
                    min_n = min(min_n, n25)
            n_total_models += 1
            if min_n < 3.1:
                n_fail_31 += 1
            max_min_n_36 = max(max_min_n_36, min_n)
            if w1_s <= 0.75:
                n_kittaka27 += 1
                if min_n < 2.0:
                    n_kittaka27_below2 += 1
                max_min_n_27 = max(max_min_n_27, min_n)
assert n_total_models == 36 and n_fail_31 == 36
assert n_kittaka27 == 27 and n_kittaka27_below2 == 27
print(f"    Full 36-model box: {n_fail_31}/{n_total_models} FAIL Takenaka n > 3.1 (max min-n = {max_min_n_36:.2f})")
print(f"    Kittaka/Pang 27-model core (w1 in [0.55,0.75]): {n_kittaka27_below2}/{n_kittaka27} crash BELOW n = 2.0 (max min-n = {max_min_n_27:.2f}!)")

# Verify finite eta_T > 0 strictly widens gapless window (confirming eta_T=0 is best case!)
gapless_counts = []
for eta_val in [0.0, 0.2, 0.4, 0.6]:
    cnt = 0
    for tc_tgt in [0.90, 0.73, 0.62, 0.55, 0.45]:
        Gsum = brentq(lambda G: solve_Tc(lam_k0, w1, w2, G*w2, G*w1) - tc_tgt, 1e-5, 20.0)
        D, _, _, _ = solve_gap_exact(lam_k0, w1, w2, Gsum*w2, Gsum*w1, eta_val, 0.04*tc_tgt)
        _, c2 = exact_zero_energy_dos(D[0], D[1], Gsum*w2, Gsum*w1, eta_val)
        if c2 > 0.05:
            cnt += 1
    gapless_counts.append(cnt)
assert gapless_counts == sorted(gapless_counts) and gapless_counts[-1] > gapless_counts[0]
print(f"    Monotonicity in eta_T (0.0, 0.2, 0.4, 0.6): gapless doses out of 5 = {gapless_counts} (eta_T=0 strictly optimal)")

# 3.5 Positive Quantitative Match: Two-Band s_++ + Weak Kondo-Hole/Magnetic Fraction (3.9% of total rate)
print("\n  [Result 4C] Two-Band s_++ + 3.9% Kondo-Hole Pair-Breaking (Gm/G_inter=0.14, G_intra=3*G_inter):")
lam_spp = build_lam(0.65, 0.35, +0.375, +0.70 * lam_max)
alpha_m = 0.14
r50_list, n25_list, df_list, r0_list = [], [], [], []
for tc_tgt in [1.00, 0.90, 0.73, 0.55, 0.45]:
    Ginter = 0.0 if tc_tgt == 1.0 else brentq(lambda G: solve_Tc(lam_spp, 0.65, 0.35, G*0.35, G*0.65, Gm=alpha_m*G) - tc_tgt, 1e-5, 50.0)
    Gm = alpha_m * Ginter
    g_tr = 2.0 * (3.0 * Ginter + 0.5 * Ginter + 0.5 * Gm)
    r0, r50, n20, n25, Df, _, _ = eval_penetration_exact(
        lam_spp, 0.65, 0.35, 3.0*Ginter, 3.0*Ginter, Ginter*0.35, Ginter*0.65, 0.0, tc_tgt, Gm=Gm, weights=(0.50, 0.50)
    )
    r50_list.append(r50); n25_list.append(n25); df_list.append(Df); r0_list.append(r0)
    print(f"    Tc/Tc0={tc_tgt:.2f}, g={g_tr:4.1f}, Gm/Tc0={Gm:.3f}: rho_s(0.5)/rho0={r50:.4f}, n(0.25)={n25:.2f}, D_fit/Tc={Df:.3f}, lam/lam_c={1/np.sqrt(r0):.2f}")
assert all(n > 4.0 for n in n25_list)
assert r50_list[-1] > r50_list[0] + 0.15  # Upward shift matching Takenaka Fig. 4!
assert all(0.60 < d < 0.80 for d in df_list)  # Flat D_fit/Tc matching Takenaka Fig. 3(d)!

# ==============================================================================
# SECTION 4: BASELINE & RESULT 5 — UNIFIED 3D EREMIN (0804.2363) INS SPIN
#            SUSCEPTIBILITY AT Q_AF & 63Cu NQR 1/T_1(T) AUDIT
# ==============================================================================
print("\n[SECTION 4] 3D Eremin (0804.2363) INS at Q_AF & 63Cu NQR 1/T_1(T) Audit")

Tc_K = 0.65
t1, t2, t3, mu_e = 17.5, -5.2, -11.2, -57.4  # Eremin (0804.2363) exact CeCu2Si2 TB (Kelvin)
Q_AF = 2.0 * np.pi * np.array([0.215, 0.215, 0.53])

Nkx, Nky, Nkz = 48, 48, 24
kx1 = np.linspace(-np.pi, np.pi, Nkx, endpoint=False)
ky1 = np.linspace(-np.pi, np.pi, Nky, endpoint=False)
kz1 = np.linspace(-np.pi, np.pi, Nkz, endpoint=False)
KX, KY, KZ = np.meshgrid(kx1, ky1, kz1, indexing='ij')

def eps_eremin(kx, ky, kz):
    return (2.0 * t1 * (np.cos(kx) + np.cos(ky))
            + 4.0 * t2 * np.cos(kx) * np.cos(ky)
            + 8.0 * t3 * np.cos(0.5 * kx) * np.cos(0.5 * ky) * np.cos(0.5 * kz)
            - mu_e)

EK = eps_eremin(KX, KY, KZ).ravel()
EKQ = eps_eremin(KX + Q_AF[0], KY + Q_AF[1], KZ + Q_AF[2]).ravel()
Ntot = float(len(EK))
d_form = (0.5 * (np.cos(KX) - np.cos(KY))).ravel()
d_form_Q = (0.5 * (np.cos(KX + Q_AF[0]) - np.cos(KY + Q_AF[1]))).ravel()
dxy_form = (np.sin(KX) * np.sin(KY)).ravel()
dxy_form_Q = (np.sin(KX + Q_AF[0]) * np.sin(KY + Q_AF[1])).ravel()

fs_mask = np.abs(EK) < 3.0
nested_mask = (np.abs(EK) < 3.0) & (np.abs(EKQ) < 3.0)
sgn_chg = np.mean((d_form[nested_mask] * d_form_Q[nested_mask]) < 0.0)
assert sgn_chg == 1.0, f"Expected 100% d-wave sign change on nested FS, got {sgn_chg}"
max_d_fs = np.max(np.abs(d_form[fs_mask]))
max_dxy_fs = np.max(np.abs(dxy_form[fs_mask]))

def calc_chi0_3d(om_K, D_k, D_kQ, T_K, gamma_arr, D2_k=None, D2_kQ=None):
    if D2_k is None:
        Ek = np.sqrt(EK**2 + D_k**2)
        Ekq = np.sqrt(EKQ**2 + D_kQ**2)
        dotD = D_k * D_kQ
    else:
        Ek = np.sqrt(EK**2 + D_k**2 + D2_k**2)
        Ekq = np.sqrt(EKQ**2 + D_kQ**2 + D2_kQ**2)
        dotD = D_k * D_kQ + D2_k * D2_kQ
    fk = 1.0 / (np.exp(np.minimum(Ek / T_K, 100.0)) + 1.0)
    fkq = 1.0 / (np.exp(np.minimum(Ekq / T_K, 100.0)) + 1.0)
    coh_p = 0.5 * (1.0 + (EK * EKQ + dotD) / (Ek * Ekq + 1e-30))
    coh_m = 0.5 * (1.0 - (EK * EKQ + dotD) / (Ek * Ekq + 1e-30))
    if np.ndim(gamma_arr) == 0:
        gamma_arr = np.full(len(om_K), float(gamma_arr))
    chi0 = np.zeros(len(om_K), dtype=complex)
    for i, (w, g) in enumerate(zip(om_K, gamma_arr)):
        z = w + 1j * g
        chi0[i] = np.sum(-coh_p * (fk - fkq) / (z + Ek - Ekq)
                         - 0.5 * coh_m * (1.0 - fk - fkq) * (1.0 / (z - Ek - Ekq) - 1.0 / (z + Ek + Ekq))) / Ntot
    return chi0

om_K = np.concatenate([np.linspace(0.05, 6.0, 50), np.linspace(6.5, 24.0, 30)])
om_meV = om_K * kB_meV
D0_3d = np.zeros_like(EK)
gamma_N = 0.50
chi0_N = calc_chi0_3d(om_K, D0_3d, D0_3d, T_K=0.70, gamma_arr=gamma_N)
chi0_N0 = np.real(calc_chi0_3d(np.array([0.0]), D0_3d, D0_3d, T_K=0.70, gamma_arr=gamma_N)[0])
U_rpa = 0.90 / chi0_N0
chi_N = chi0_N / (1.0 - U_rpa * chi0_N)

# Baseline: Eremin d_{x^2-y^2}
Dd = (2.5 * Tc_K / max_d_fs) * d_form
DdQ = (2.5 * Tc_K / max_d_fs) * d_form_Q
chi_d = (lambda c: c / (1.0 - U_rpa * c))(calc_chi0_3d(om_K, Dd, DdQ, 0.05, 0.15))

# Degenerate d+d
Dd1 = (2.1 * Tc_K / max_d_fs) * d_form
Dd1Q = (2.1 * Tc_K / max_d_fs) * d_form_Q
Dd2 = (0.55 * Tc_K / max_dxy_fs) * dxy_form
Dd2Q = (0.55 * Tc_K / max_dxy_fs) * dxy_form_Q
chi_dd = (lambda c: c / (1.0 - U_rpa * c))(calc_chi0_3d(om_K, Dd1, Dd1Q, 0.05, 0.15, D2_k=Dd2, D2_kQ=Dd2Q))

# s_++ / intraband two-sheet s_pm with Onari-Kontani damping suppression (gN=0.5->0.05 AND gN=1.5->0.05)
Ds176 = np.full_like(EK, 1.76 * Tc_K)
g_OK = 0.05 + (gamma_N - 0.05) * 0.5 * (1.0 + np.tanh((om_K - 3.0 * 1.76 * Tc_K) / 0.5))
chi_s_OK = (lambda c: c / (1.0 - U_rpa * c))(calc_chi0_3d(om_K, Ds176, Ds176, 0.05, g_OK))

chi0_N_str = calc_chi0_3d(om_K, D0_3d, D0_3d, 0.70, 1.50)
U_rpa_str = 0.90 / np.real(calc_chi0_3d(np.array([0.0]), D0_3d, D0_3d, 0.70, 1.50)[0])
chi_N_str = chi0_N_str / (1.0 - U_rpa_str * chi0_N_str)
g_OK_str = 0.05 + (1.50 - 0.05) * 0.5 * (1.0 + np.tanh((om_K - 3.0 * 1.76 * Tc_K) / 0.5))
chi_s_OK_str = (lambda c: c / (1.0 - U_rpa_str * c))(calc_chi0_3d(om_K, Ds176, Ds176, 0.05, g_OK_str))

def summarize_ins(name, ch, chN):
    im, imN = np.imag(ch), np.imag(chN)
    ipk = np.argmax(im)
    w_pk = om_meV[ipk]
    enh = im[ipk] / imN[ipk]
    dS_rel = np.trapezoid(im - imN, om_K) / np.trapezoid(imN, om_K)
    print(f"    {name:44s}: w_pk={w_pk:.3f} meV ({om_K[ipk]/Tc_K:4.2f} Tc), enh={enh:5.2f}x, dS/S_N={dS_rel:+.3f}")
    return w_pk, enh, dS_rel

print(f"  [Baseline 4A & Result 5A] 3D Eremin heavy-band RPA spin susceptibility at Q_AF (100% d-wave nesting sign change):")
wp_d, enh_d, dS_d = summarize_ins("Eremin d_(x^2-y^2) baseline (Dmax=2.5 Tc)", chi_d, chi_N)
wp_dd, enh_dd, dS_dd = summarize_ins("Degenerate d+d (D1=2.1, D2=0.55 Tc)", chi_dd, chi_N)
wp_ok, enh_ok, dS_ok = summarize_ins("s_++ / intra-s_pm OK (D=1.76 Tc, gN=0.5->0.05)", chi_s_OK, chi_N)
wp_oks, enh_oks, dS_oks = summarize_ins("s_++ strong OK (D=1.76 Tc, gN=1.5->0.05)", chi_s_OK_str, chi_N_str)
assert dS_d > 0.05 and enh_d > 4.0 and 0.18 < wp_d < 0.28
assert dS_ok < -0.05 and dS_oks < -0.05 and enh_ok < 1.5 and enh_oks < 1.5

# 4.2 63Cu NQR 1/T_1(T) Hebel-Slichter coherence-peak threshold audit
def nqr_peak(D1_0, D2_0, w1_n, w2_n, eta, mode="two_band"):
    T_arr = np.linspace(0.50, 0.99, 25)
    E_g = np.linspace(1e-4, 14.0, 2500)
    mx = 0.0
    for t in T_arr:
        gf = np.tanh(1.74 * np.sqrt(max(1.0 / t - 1.0, 0.0)))
        x = E_g / (2.0 * t)
        df = np.where(x < 80.0, 1.0 / (4.0 * t * np.cosh(np.minimum(x, 80.0))**2), 0.0)
        z = E_g - 1j * eta
        if mode == "two_band":
            def nm(d):
                sq = np.sqrt(z**2 - d**2)
                sq = np.where(np.real(z / sq) < 0, -sq, sq)
                return np.real(z / sq), np.real(d / sq)
            N1, M1 = nm(D1_0 * gf)
            N2, M2 = nm(D2_0 * gf)
            val = np.trapezoid(2.0 * df * ((w1_n * N1 + w2_n * N2)**2 + (w1_n * M1 + w2_n * M2)**2), E_g)
        else:
            phis = (np.arange(80) + 0.5) * (0.25 * np.pi) / 80
            d_ph = np.sqrt((D1_0 * gf * np.cos(2 * phis))**2 + (D2_0 * gf * np.sin(2 * phis))**2)
            sq = np.sqrt(z[:, None]**2 - d_ph[None, :]**2)
            sq = np.where(np.real(z[:, None] / sq) < 0, -sq, sq)
            Nt = np.mean(np.real(z[:, None] / sq), axis=1)
            val = np.trapezoid(2.0 * df * (Nt**2), E_g)
        mx = max(mx, val)
    return mx

print("  [Result 5B] 63Cu NQR Hebel-Slichter Peak Height R_HS (Exp CeCu2Si2: R_HS <= 1.00):")
for eta in [0.05, 0.10, 0.20, 0.40, 0.65]:
    r_pp = nqr_peak(2.1, +0.8, 0.65, 0.35, eta, "two_band")
    r_pm = nqr_peak(2.1, -0.8, 0.65, 0.35, eta, "two_band")
    r_dd = nqr_peak(2.1,  0.55, 0.65, 0.35, eta, "dplusd")
    print(f"    eta/Tc={eta:.2f}: s_++ R_HS={r_pp:.3f} | s_pm R_HS={r_pm:.3f} | d+d R_HS={r_dd:.3f}")
assert nqr_peak(2.1, +0.8, 0.65, 0.35, 0.10, "two_band") > 1.20
assert nqr_peak(2.1, +0.8, 0.65, 0.35, 0.65, "two_band") <= 1.005

elapsed = time.time() - t_start
print("\n" + "=" * 80)
print(f"ALL BASELINES, THEOREMS, BOUNDS, AND ASSERTIONS PASSED IN {elapsed:.1f}s (EXIT 0)")
print("=" * 80)
