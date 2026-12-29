#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000562 (PC-562, Revision):
"Which fully gapped pairing symmetry does CeCu2Si2 realize?"

Self-contained Python 3 + numpy + scipy only, zero network calls, deterministic,
runtime < 90 s (well under 5 min), clean under `python3 -W error`.

Verifies all published baselines, analytical theorems, and numerical sweeps:
  Section 1 (Theorem 1): Conditional 4x4 BdG node, enhanced line-nodal DOS, and
    low-T specific heat bounds for multiorbital B_1g matrix d+d (s*tau_3 / s*Gamma_3),
    including quantitative heavy-quasiparticle band-splitting renormalization table.
  Section 2 (Theorem 2): All-orders 4x4 T-matrix pair-breaking theorems for s*tau_3
    (arbitrary splitting B, Born to unitary) and s*Gamma_3 (explicitly separating
    pure f-c, Amorese 6%-hybridized f-c, and pure f-f realizations at B = 0).
  Section 3 (Theorems 3 & 4, Result 4C): Cutoff-independent nonlinear two-band
    SCTMA solver (Gauss-Legendre + Euler-Maclaurin tails) for gaps, superfluid
    density, penetration depth, and exact Luttinger-Ward / Eilenberger specific
    heat Ce(T)/(gamma_N T):
      - Clean/dirty BCS & Abrikosov-Gor'kov specific heat benchmarks
      - Audit of Zhao et al. (PRB 2024, arXiv:2403.01455)
      - Exact double-boundary gapless-window theorem (Theorem 4A)
      - Equal-freedom 216-configuration scan for BOTH isotropic two-band s_pm
        and isotropic two-band s_++ with identical uniform Gm freedom f_m in [0,1]
        and identical G_intra = 3*S, plus sensitivity & band-selective loophole
      - Exact analytical bound on purely nonmagnetic (Gm=0) all-attractive s_++
      - Exact specific heat Ce(T)/(gamma_N T) profiles compared with Kittaka (2014/2016)
        and Yamashita (2017) for clean two-gap, illustrative s_++ fits, pure-nonmag
        s_++, and equal-freedom s_pm counterparts.
  Section 4 (Result 5): 3D Eremin (PRL 2008) heavy-band RPA INS spin susceptibility
    at Q_AF and 63Cu NQR Hebel-Slichter coherence-peak threshold audit.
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
AG_GC = np.pi / np.exp(EULER_GAMMA)  # 1.763877... (g_c = hbar/(tau_imp kB Tc0))

print("=" * 84)
print("PC-000562 VERIFICATION SUITE (REVISED) — CeCu2Si2 FULLY GAPPED PAIRING SYMMETRY")
print("=" * 84)

# ==============================================================================
# SECTION 1: BASELINE & THEOREM 1 — CONDITIONAL 4x4 BdG FINITE-BAND-SPLITTING
#            NODE & ENHANCED LINE-NODAL DOS THEOREM FOR B_1g MATRIX d+d
# ==============================================================================
print("\n[SECTION 1] Conditional 4x4 BdG Finite-Band-Splitting Bound for B_1g Matrix d+d")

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

# 1.1 Exact eigenvalue identity check (Nica-Yu-Si 1703.03170 Eq. 5 generalized to arbitrary D1, D2)
rng = np.random.default_rng(2026)
max_eig_err = 0.0
for _ in range(200):
    xi0, B, D1, D2 = rng.uniform(-5.0, 5.0, 4)
    ev = bdg_4x4_eigs(xi0, B, D1, D2)
    Em, Ep = bdg_analytic_eigs(xi0, B, D1, D2)
    max_eig_err = max(max_eig_err, abs(ev[2] - Em), abs(ev[3] - Ep))
assert max_eig_err < 1e-13, f"BdG eigenvalue error {max_eig_err}"
print(f"  [Baseline 1A] 4x4 BdG closed-form E_pm(k) max error (200 trials): {max_eig_err:.2e}")

# 1.2 Exact zero-energy nodes & Fermi-surface spectral weight for delta_E_qp = 2B > 2*D2
Tc_pang_K = 0.65
D1_pang, D2_pang = 2.08, 0.55  # Pang 1605.04786 specific-heat fit (units of kB Tc)
D2_exp_meV = D2_pang * Tc_pang_K * kB_meV   # 0.030807 meV
D_max_meV = 2.50 * Tc_pang_K * kB_meV       # 0.140032 meV (Pang penetration-depth D1)
deltaE_crit_meV = 2.0 * (D_max_meV - D2_exp_meV)  # 0.21845 meV (at Tc=0.65 K)
deltaE_crit_060_meV = 2.0 * (2.50 - 0.55) * 0.60 * kB_meV  # 0.20165 meV (at Kittaka Tc=0.60 K)
deltaE_node_meV = 2.0 * D2_exp_meV          # 0.06161 meV

deltaE_DFT_meV = 60.0  # Li et al. 1801.01690 bare DFT+U minimal splitting
deltaE_CEF_meV = 30.0  # Amorese et al. 2010.01836 CEF splitting / Zwicknagl RBC Gamma_6
B_DFT = 0.5 * deltaE_DFT_meV
ratio_DFT = B_DFT / D2_exp_meV

xi_node_DFT = np.sqrt(B_DFT**2 - D2_exp_meV**2)
eps_minus_node_meV = B_DFT - xi_node_DFT
eps_minus_node_mK = (eps_minus_node_meV / kB_meV) * 1e3
ev_node = bdg_4x4_eigs(xi_node_DFT, B_DFT, 0.0, D2_exp_meV)
assert ev_node[2] < 1e-11, f"Expected exact zero node, got {ev_node[2]}"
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
print(f"  [Theorem 1A] Reference node at delta_E_qp=60 meV, D2=0.55 kB Tc={D2_exp_meV:.5f} meV (B/D2={ratio_DFT:.1f}):")
print(f"    Exact node energy E_- = {ev_node[2]:.2e} meV (omega=0, Fermi level)")
print(f"    Normal-state distance |eps_-(k_node)| = {eps_minus_node_meV:.3e} meV = {eps_minus_node_mK:.3f} mK")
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

assert abs(exact_dos_dplusd_hp(1.0, 0.0, 0.0, 1.5) - 1.0) < 1e-12
E_tiny = 1e-5
print("  [Theorem 1B] Exact Enhanced Line-Nodal DOS Slope N(E)/(N0*E) = [D1*sqrt(1-(D2/B)^2)]^-1:")
for B_rat in [1.05, 1.5, 5.0, 100.0, 974.0]:
    s_num = exact_dos_dplusd_hp(E_tiny, D1_pang, D2_pang, B_rat * D2_pang) / E_tiny
    s_ana = (1.0 / D1_pang) / np.sqrt(1.0 - (1.0 / B_rat)**2)
    rel_err = abs(s_num - s_ana) / s_ana
    assert rel_err < 1e-7, f"DOS slope mismatch at B/D2={B_rat}: {rel_err}"
    print(f"    B/D2={B_rat:6.2f}: numeric={s_num:.10f}, analytic={s_ana:.10f}, rel_err={rel_err:.2e}")

# 1.4 Heavy-quasiparticle band-splitting renormalization table (Reviewer Point 2)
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
def Ce_over_gT_dplusd(dos_arr, t):
    x = E_c / (2.0 * t)
    sech2 = np.where(x < 80.0, 1.0 / np.cosh(np.minimum(x, 80.0))**2, 0.0)
    return (3.0 / (2.0 * np.pi**2 * t**3)) * np.trapezoid((E_c**2) * dos_arr * sech2, E_c)

print(f"  [Baseline 1B & Theorem 1C] Conditional BdG Ceiling & Heavy-Quasiparticle Splitting Scale Table:")
print(f"    Full-gap ceiling (D2 <= 2.50 kBTc, E_min >= 0.55 kBTc): delta_E_crit = {deltaE_crit_meV:.5f} meV (Tc=0.65 K) / {deltaE_crit_060_meV:.5f} meV (Tc=0.60 K)")
print(f"    Node onset for Pang D2=0.55 kBTc: delta_E_node = 2*D2 = {deltaE_node_meV:.5f} meV")
print(f"    Required uniform Z to evade ceiling: Z < {deltaE_crit_meV/deltaE_DFT_meV:.5f} (1/{deltaE_DFT_meV/deltaE_crit_meV:.0f}) of 60 meV; Z < {deltaE_crit_meV/deltaE_CEF_meV:.5f} (1/{deltaE_CEF_meV/deltaE_crit_meV:.0f}) of 30 meV")

scales = [
    ("DFT+U bare min splitting (Li 1801.01690)",       60.0),
    ("CEF / Zwicknagl RBC Gamma_6 (Amorese Fig 5b)",   30.0),
    ("ARPES c-f hyb / RBC Z-N sep (Wu/Amorese)",       15.0),
    ("Kondo energy scale kB T_K (T_K = 20 K)",          1.72),
    ("Hypothetical uniform Z=1/50 x 60 meV",            1.20),
    ("Hypothetical uniform Z=1/100 x 60 meV",           0.60),
    ("Hypothetical uniform Z=1/200 x 60 meV",           0.30),
    ("Full-gap ceiling delta_E_crit (D2<=2.50 Tc)",     deltaE_crit_meV),
    ("Node onset 2*D2 (for D2=0.55 kBTc)",              deltaE_node_meV),
    ("Degenerate B = 0 (Pang 2018 baseline)",           0.0),
]
ce_by_scale = {}
for label, dE in scales:
    B_meV = 0.5 * dE
    B_tc = B_meV / (Tc_pang_K * kB_meV)
    ce08 = Ce_over_gT_dplusd(fast_dos_grid_dplusd(E_c, D1_pang, D2_pang, B_tc), 0.08)
    ce_by_scale[dE] = ce08
    if B_meV > D2_exp_meV + 1e-12:
        xi_n = np.sqrt(B_meV**2 - D2_exp_meV**2)
        eps_m_mK = ((B_meV - xi_n) / kB_meV) * 1e3
        w_FS = 1.0 / (1.0 + (D2_exp_meV / (B_meV + xi_n))**2)
        enh = 1.0 / np.sqrt(1.0 - (D2_exp_meV / B_meV)**2)
        print(f"    {label:46s} | dE={dE:6.3f} meV | |eps_-|={eps_m_mK:7.3f} mK | w_FS={w_FS:.7f} | enh={enh:.3f} | Ce(0.08Tc)={ce08:.4f}")
    else:
        Emin_tc = D2_pang - B_tc
        print(f"    {label:46s} | dE={dE:6.3f} meV | GAPPED/NODE E_min={Emin_tc:.3f} kBTc                 | Ce(0.08Tc)={ce08:.4f}")

assert ce_by_scale[0.0] < 0.015 and ce_by_scale[0.30] > 0.125 and ce_by_scale[60.0] > 0.125

# ==============================================================================
# SECTION 2: BASELINE & THEOREM 2 — EXACT ALL-ORDERS 4x4 T-MATRIX PAIR-BREAKING
#            FOR s*tau_3 AND s*Gamma_3 (f-c vs HYBRIDIZED vs f-f REALIZATIONS)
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

print("  [Baseline 2A & Theorem 2A] s*tau_3 / orbital-symmetric f-f s*Gamma_3 all-orders 4x4 T-matrix:")
print("    Gamma_pb/Gamma_0 = F_C * B^2 / ((|wn| + Gamma_0)^2 + B^2)")
for V0 in [0.05, 5.0]:
    for B_val in [0.0, 2.0, 500.0]:
        rn, ra = check_stau3_4x4(B_val, 0.50, V0)
        assert abs(rn - ra) < 1e-4, f"s*tau_3 mismatch: {rn} vs {ra}"
        tag = "Cavanagh-Brydon Born/Unitary limit" if B_val == 500.0 else ("Degenerate Anderson limit" if B_val == 0.0 else "Finite-B crossover")
        print(f"    V0={V0:4.2f}, F_C=0.50, B/T={B_val:5.1f} ({tag}): num={rn:.6f}, ana={ra:.6f}")

print("  [Theorem 2B] s*Gamma_3 (Gamma_7 + Gamma_6, Nica-Si 1911.13274) at B = 0 — Scoped by Realization:")
print("    Exact identity: Gamma_pb / Gamma_avg = sin^2(delta_7 - delta_6) / [sin^2(delta_7) + sin^2(delta_6)]")
sg3_cases = [
    ("Pure f-c Ce vacancy (unitary, V7=10, V6=0)",       10.0, 0.0),
    ("Pure f-c Ce vacancy (Born, V7=0.1, V6=0)",          0.1, 0.0),
    ("Pure f-c Cu defect  (V7=0, V6=1.0)",                0.0, 1.0),
    ("Hybridized f-c p_f=6% (Born, V7=0.1, V6=0.006)",    0.1, 0.006),
    ("Hybridized f-c p_f=6% (Interm, V7=1.0, V6=0.06)",   1.0, 0.06),
    ("Hybridized f-c p_f=6% (Strong, V7=5.0, V6=0.30)",   5.0, 0.30),
    ("Hybridized f-c p_f=6% (Unitary, V7=50, V6=3.0)",   50.0, 3.0),
    ("Pure f-f Ce vacancy at B=0 (V7=V6=10, protected)", 10.0, 10.0),
]
for label, V7, V6 in sg3_cases:
    t7 = V7 / (1.0 + 1j * np.pi * V7)
    t6 = V6 / (1.0 + 1j * np.pi * V6)
    Gavg = 0.5 * (-np.imag(t7) - np.imag(t6))
    Gpb = Gavg - np.pi * np.real(t7 * np.conj(t6))
    d7, d6 = np.arctan(np.pi * V7), np.arctan(np.pi * V6)
    rat_ana = np.sin(d7 - d6)**2 / (np.sin(d7)**2 + np.sin(d6)**2)
    assert abs(Gpb / Gavg - rat_ana) < 1e-13
    gc = AG_GC / rat_ana if rat_ana > 1e-12 else np.inf
    gc_str = f"{gc:6.2f}" if np.isfinite(gc) else "   inf"
    print(f"    {label:50s}: d7={d7:.3f}, d6={d6:.3f}, G_pb/G_avg={rat_ana:.4f}, g_c={gc_str}")

# ==============================================================================
# SECTION 3: CUTOFF-INDEPENDENT NONLINEAR TWO-BAND SCTMA ENGINE
#            SPECIFIC HEAT + ZHAO AUDIT + EQUAL-FREEDOM s_pm vs s_++
# ==============================================================================
print("\n[SECTION 3] Cutoff-Independent Two-Band SCTMA: Specific Heat, Zhao Audit & Equal-Freedom s_pm vs s_++")

Tc0 = 1.0
wc = 50.0 * Tc0
L00 = np.log(2.0 * np.exp(EULER_GAMMA) * wc / (np.pi * Tc0))
lam_max = 1.0 / L00
UG16, WG16 = np.polynomial.legendre.leggauss(16)
U16 = 0.5 * (UG16 + 1.0)

def normal_D(Na, Nb, u, v):
    return (1.0 + np.pi**2 * u**2 * (Na**2 + Nb**2)
            + np.pi**4 * Na**2 * Nb**2 * (u**2 - v**2)**2
            + 2.0 * np.pi**2 * v**2 * Na * Nb)

def eta_T_func(Na, Nb, u, v):
    D0 = 1.0 + np.pi**2 * u**2 * (Na**2 + Nb**2) + np.pi**4 * Na**2 * Nb**2 * (u**2 - v**2)**2
    D1 = 2.0 * np.pi**2 * v**2 * Na * Nb
    return D1 / D0, D0, D1

def build_lam(N1, N2, rD, avg_lam):
    A = np.array([
        [N1, N2 * rD, 0.0],
        [0.0, N1, N2 * rD],
        [N1**2 / (N1 + N2), 2.0 * N1 * N2 / (N1 + N2), N2**2 / (N1 + N2)]
    ])
    V11, V12, V22 = np.linalg.solve(A, [lam_max, lam_max * rD, avg_lam])
    return np.array([[V11 * N1, V12 * N2], [V12 * N1, V22 * N2]])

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
    """Global bijection x_i = tan(theta_i) in (-inf, +inf) guaranteeing cos(theta_i) > 0."""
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
        if max(np.max(np.abs(f1)), np.max(np.abs(f2))) < 1e-13 * (np.max(wn) + abs(Da) + abs(Db) + Gab + Gba + 1e-20):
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
    return np.arctan(xa), np.arctan(xb)

def solve_gap_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=0.0, init_Delta=None, n_min=160):
    h = 2.0 * np.pi * T
    n_m = max(n_min, min(int(np.ceil(max(45.0, 14.0 * (Gab + Gba + Gm + 1.0)) / h)), 2500))
    wn = np.pi * T * (2 * np.arange(n_m) + 1)
    W = h * n_m
    w_gl = W / U16
    L_T = L00 + np.log(Tc0 / T)
    eps = 1e-4 * W
    w_ep = np.array([W - eps, W + eps])
    def residual(Delta):
        ta, tb = solve_theta_exact_matsubara(wn, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
        ta_g, tb_g = solve_theta_exact_matsubara(w_gl, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
        ta_e, tb_e = solve_theta_exact_matsubara(w_ep, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
        Ia = 0.5 * np.sum(WG16 * (np.sin(ta_g) - Delta[0] / w_gl) * (W / U16**2))
        Ib = 0.5 * np.sum(WG16 * (np.sin(tb_g) - Delta[1] / w_gl) * (W / U16**2))
        fpa = ((np.sin(ta_e[1]) - Delta[0] / w_ep[1]) - (np.sin(ta_e[0]) - Delta[0] / w_ep[0])) / (2.0 * eps)
        fpb = ((np.sin(tb_e[1]) - Delta[1] / w_ep[1]) - (np.sin(tb_e[0]) - Delta[1] / w_ep[0])) / (2.0 * eps)
        Sa = Delta[0] * L_T + h * np.sum(np.sin(ta) - Delta[0] / wn) + Ia + (h**2 / 24.0) * fpa
        Sb = Delta[1] * L_T + h * np.sum(np.sin(tb) - Delta[1] / wn) + Ib + (h**2 / 24.0) * fpb
        return Delta - lam @ np.array([Sa, Sb])
    if init_Delta is None:
        wa, wb = Na / (Na + Nb), Nb / (Na + Nb)
        Gsum = Gab + Gba
        L0 = L_T - (digamma(0.5 + Gm / (2.0 * np.pi * T)) - digamma(0.5))
        L1 = L_T - (digamma(0.5 + (Gsum + Gm) / (2.0 * np.pi * T)) - digamma(0.5))
        M = np.array([[wa * L0 + wb * L1, wb * (L0 - L1)], [wa * (L0 - L1), wb * L0 + wa * L1]])
        evals, evecs = np.linalg.eig(lam @ M)
        vec = np.real(evecs[:, np.argmax(np.real(evals))])
        vec /= np.max(np.abs(vec))
        if vec[0] < 0:
            vec = -vec
        init_Delta = 1.5 * Tc0 * vec
    Delta = None
    for sc in [1.0, 0.3, 0.08, 2.0, 0.02]:
        sol = root(residual, sc * np.array(init_Delta, dtype=float), method='hybr', tol=1e-13)
        if np.linalg.norm(sol.x) > 1e-6 * T and np.linalg.norm(residual(sol.x)) < 1e-9:
            Delta = sol.x
            break
    if Delta is None:
        sol = root(residual, np.array(init_Delta, dtype=float), method='lm', tol=1e-13)
        Delta = sol.x
    res = np.linalg.norm(residual(Delta))
    assert res < 1e-8, f"Gap residual failed: {res} at T={T}"
    ta, tb = solve_theta_exact_matsubara(wn, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
    return Delta, wn, ta, tb

def dOm_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=0.0, init_Delta=None):
    """Exact cutoff-independent Luttinger-Ward / Eilenberger condensation free energy."""
    w1, w2 = Na / (Na + Nb), Nb / (Na + Nb)
    D, wn, ta, tb = solve_gap_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=Gm, init_Delta=init_Delta, n_min=200)
    h = 2.0 * np.pi * T
    W = h * len(wn)
    def eval_term(w_arr, t1, t2):
        cd = np.cos(t1 - t2)
        if abs(eta_T) < 1e-12:
            phi_inter = 1.0 - cd
        else:
            phi_inter = -((1.0 + eta_T) / eta_T) * np.log((1.0 + eta_T * cd) / (1.0 + eta_T))
        omc_a = np.sin(t1)**2 / (1.0 + np.cos(t1))
        omc_b = np.sin(t2)**2 / (1.0 + np.cos(t2))
        return (2.0 * w1 * w_arr * omc_a - w1 * D[0] * np.sin(t1)
              + 2.0 * w2 * w_arr * omc_b - w2 * D[1] * np.sin(t2)
              + w1 * Gm * np.sin(t1)**2 + w2 * Gm * np.sin(t2)**2
              + 2.0 * w1 * Gab * phi_inter)
    f_vals = eval_term(wn, ta, tb)
    w_gl = W / U16
    ta_g, tb_g = solve_theta_exact_matsubara(w_gl, D[0], D[1], Gab, Gba, eta_T, Gm=Gm)
    I_tail = 0.5 * np.sum(WG16 * eval_term(w_gl, ta_g, tb_g) * (W / U16**2))
    eps = 1e-4 * W
    w_ep = np.array([W - eps, W + eps])
    ta_e, tb_e = solve_theta_exact_matsubara(w_ep, D[0], D[1], Gab, Gba, eta_T, Gm=Gm)
    fe = eval_term(w_ep, ta_e, tb_e)
    fp_W = (fe[1] - fe[0]) / (2.0 * eps)
    dOm = h * np.sum(f_vals) + I_tail + (h**2 / 24.0) * fp_W
    return dOm, D

def Ce_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Tc, Gm=0.0, init_Delta=None):
    """Exact electronic specific heat Ce(T)/(gamma_N T) = 1 - (3/(2 pi^2)) d^2(dOmega)/dT^2."""
    if T >= Tc:
        return 1.0, np.zeros(2)
    dt = min(0.004 * Tc, 0.04 * T, 0.2 * (Tc - T))
    f0, D0 = dOm_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=Gm, init_Delta=init_Delta)
    fp1, _ = dOm_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T + dt, Gm=Gm, init_Delta=D0)
    fm1, _ = dOm_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T - dt, Gm=Gm, init_Delta=D0)
    if T + 2.0 * dt < Tc and T - 2.0 * dt > 0.0:
        fp2, _ = dOm_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T + 2.0 * dt, Gm=Gm, init_Delta=D0)
        fm2, _ = dOm_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T - 2.0 * dt, Gm=Gm, init_Delta=D0)
        d2 = (-fp2 + 16.0 * fp1 - 30.0 * f0 + 16.0 * fm1 - fm2) / (12.0 * dt**2)
    else:
        d2 = (fp1 - 2.0 * f0 + fm1) / (dt**2)
    return 1.0 - (3.0 / (2.0 * np.pi**2)) * d2, D0

def solve_real_axis_dos(E_arr, Da, Db, Gab, Gba, eta_T, Gm=0.0, delta_smear=1e-5):
    N1 = np.zeros(len(E_arr))
    N2 = np.zeros(len(E_arr))
    E_rev = E_arr[::-1]
    t1 = 1j * Da / (E_rev[0] + 1j * delta_smear)
    t2 = 1j * Db / (E_rev[0] + 1j * delta_smear)
    for k, E in enumerate(E_rev):
        z = -1j * E + delta_smear
        for _ in range(50):
            s1, c1 = np.sin(t1), np.cos(t1)
            s2, c2 = np.sin(t2), np.cos(t2)
            sd = np.sin(t1 - t2)
            cd = np.cos(t1 - t2)
            denom = 1.0 + eta_T * cd
            fac = (1.0 + eta_T) / denom
            dfac = (1.0 + eta_T) * eta_T * sd / (denom**2)
            f1 = z * s1 - Da * c1 + Gm * s1 * c1 + Gab * fac * sd
            f2 = z * s2 - Db * c2 + Gm * s2 * c2 - Gba * fac * sd
            if max(abs(f1), abs(f2)) < 1e-12 * (E + abs(Da) + abs(Db) + Gab + Gba + Gm + 1.0):
                break
            d_fs = dfac * sd + fac * cd
            J11 = z * c1 + Da * s1 + Gm * (c1**2 - s1**2) + Gab * d_fs
            J12 = -Gab * d_fs
            J21 = -Gba * d_fs
            J22 = z * c2 + Db * s2 + Gm * (c2**2 - s2**2) + Gba * d_fs
            det = J11 * J22 - J12 * J21
            dt1 = (J22 * f1 - J12 * f2) / det
            dt2 = (-J21 * f1 + J11 * f2) / det
            sc = min(1.0, 0.5 / max(abs(dt1), abs(dt2), 1e-12))
            t1 -= sc * dt1
            t2 -= sc * dt2
        idx = len(E_arr) - 1 - k
        N1[idx] = max(0.0, np.real(np.cos(t1)))
        N2[idx] = max(0.0, np.real(np.cos(t2)))
    return N1, N2

def low_T_Ce_from_dos(E_arr, N1, N2, w1, w2, T):
    x = E_arr / (2.0 * T)
    sech2 = np.where(x < 80.0, 1.0 / np.cosh(np.minimum(x, 80.0))**2, 0.0)
    Ntot = w1 * N1 + w2 * N2
    return (3.0 / (2.0 * np.pi**2 * T**3)) * np.trapezoid((E_arr**2) * Ntot * sech2, E_arr)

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
    ca, sa = np.cos(ta), np.sin(ta)
    cb, sb = np.cos(tb), np.sin(tb)
    cd = np.cos(ta - tb)
    fac = (1.0 + eta_T) / (1.0 + eta_T * cd)
    ra = ca * wn + sa * Da + 0.5 * Gm * (ca**2 - sa**2) + (Gia + Gab * cd) * fac
    rb = cb * wn + sb * Db + 0.5 * Gm * (cb**2 - sb**2) + (Gib + Gba * cd) * fac
    h = 2.0 * np.pi * T
    W = h * len(wn)
    w_gl = W / U16
    def tail_band(D_val, G_tot):
        def f_ex(w):
            return (D_val**2 / (w**2 + D_val**2)) / (np.sqrt(w**2 + D_val**2) + G_tot)
        I_ex = 0.5 * np.sum(WG16 * f_ex(w_gl) * (W / U16**2))
        eps = 1e-4 * W
        fp = (f_ex(W + eps) - f_ex(W - eps)) / (2.0 * eps)
        return I_ex + (h**2 / 24.0) * fp
    rho_a = h * np.sum((sa**2) / ra) + tail_band(Da, Gia + Gab + 0.5 * Gm)
    rho_b = h * np.sum((sb**2) / rb) + tail_band(Db, Gib + Gba + 0.5 * Gm)
    return weights[0] * rho_a + weights[1] * rho_b, rho_a, rho_b

def eval_observables(lam, Na, Nb, Gia, Gib, Gab, Gba, eta_T, Tc, Gm=0.0, weights=(0.5, 0.5), do_dos=True, fast=False):
    w1, w2 = Na / (Na + Nb), Nb / (Na + Nb)
    if fast:
        T_fracs = np.array([0.04, 0.08, 0.11, 0.15, 0.20, 0.25, 0.50])
        i25_end, i20_end = 6, 5
        n_min_use = 120
    else:
        T_fracs = np.array([0.04, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20, 0.25, 0.30, 0.50])
        i25_end, i20_end = 8, 7
        n_min_use = 160
    rhos = np.zeros(len(T_fracs))
    D_prev = None
    D_low = None
    for i, tf in enumerate(T_fracs):
        T = tf * Tc
        D, wn, ta, tb = solve_gap_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=Gm, init_Delta=D_prev, n_min=n_min_use)
        D_prev = D
        if i == 0:
            D_low = D
        Gmax = max(Gia, Gib) + Gab + Gba + Gm
        wn_need = max(120.0 * Tc, 40.0 * Gmax)
        if wn[-1] < wn_need:
            n_rho = min(int(np.ceil(wn_need / (2.0 * np.pi * T))), 12000)
            wn_r = np.pi * T * (2 * np.arange(n_rho) + 1)
            ta_r, tb_r = solve_theta_exact_matsubara(wn_r, D[0], D[1], Gab, Gba, eta_T, Gm=Gm)
        else:
            wn_r, ta_r, tb_r = wn, ta, tb
        rhos[i], _, _ = calc_rho_s_exact_em(wn_r, ta_r, tb_r, D[0], D[1], Gia, Gib, Gab, Gba, eta_T, T, Gm=Gm, weights=weights)
    rho_norm = rhos / rhos[0]
    dlam = rho_norm**(-0.5) - 1.0
    t25, dl25 = T_fracs[1:i25_end], dlam[1:i25_end]
    m25 = dl25 > 1e-11
    n25 = np.polyfit(np.log(t25[m25]), np.log(dl25[m25]), 1)[0] if np.sum(m25) >= 3 else np.nan
    Df25 = -np.polyfit(1.0 / t25[m25], np.log(dl25[m25] * np.sqrt(t25[m25])), 1)[0] if np.sum(m25) >= 3 else np.nan
    t20, dl20 = T_fracs[1:i20_end], dlam[1:i20_end]
    m20 = dl20 > 1e-11
    n20 = np.polyfit(np.log(t20[m20]), np.log(dl20[m20]), 1)[0] if np.sum(m20) >= 3 else np.nan
    Df20 = -np.polyfit(1.0 / t20[m20], np.log(dl20[m20] * np.sqrt(t20[m20])), 1)[0] if np.sum(m20) >= 3 else np.nan
    Eg, N1_0, N2_0, ce08_dos = np.nan, np.nan, np.nan, np.nan
    if do_dos:
        E_g = np.linspace(1e-4, 8.0 * Tc, 1200)
        N1, N2 = solve_real_axis_dos(E_g, D_low[0], D_low[1], Gab, Gba, eta_T, Gm=Gm)
        ce08_dos = low_T_Ce_from_dos(E_g, N1, N2, w1, w2, 0.08 * Tc)
        idx_g = np.where((w1 * N1 + w2 * N2) > 0.01)[0]
        Eg = E_g[idx_g[0]] / Tc if len(idx_g) > 0 else np.nan
        N1_0, N2_0 = N1[0], N2[0]
    return dict(r0=rhos[0], r50=rho_norm[-1], n20=n20, n25=n25, Df20=Df20, Df25=Df25,
                Eg=Eg, N1_0=N1_0, N2_0=N2_0, Ce08_dos=ce08_dos, Dlow=D_low)

# 3.1 Clean/Dirty BCS & Abrikosov-Gor'kov Specific Heat + Superfluid Benchmarks
lam_1b = np.array([[lam_max, 0.0], [0.0, 0.0]])
obs_1b_clean = eval_observables(lam_1b, 1.0, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, weights=(1.0, 0.0), do_dos=False)
obs_1b_dirty = eval_observables(lam_1b, 1.0, 0.01, 200.0, 200.0, 0.0, 0.0, 0.0, 1.0, weights=(1.0, 0.0), do_dos=False)
wn_chk = np.pi * 0.10 * (2 * np.arange(1200) + 1)
r_d010, _, _ = calc_rho_s_exact_em(wn_chk, np.arctan2(1.763877, wn_chk), np.zeros_like(wn_chk), 1.763877, 0.0, 200.0, 0.0, 0.0, 0.0, 0.0, 0.10, weights=(1.0, 0.0))
wn_chk0 = np.pi * 0.04 * (2 * np.arange(3000) + 1)
r_d004, _, _ = calc_rho_s_exact_em(wn_chk0, np.arctan2(1.763877, wn_chk0), np.zeros_like(wn_chk0), 1.763877, 0.0, 200.0, 0.0, 0.0, 0.0, 0.0, 0.04, weights=(1.0, 0.0))
err_dirty_tanh = abs(r_d010 / r_d004 - np.tanh(1.763877 / 0.20))

# BCS & AG Specific Heat cross-check (Matsubara EM vs exact quadrature / real-axis DOS)
ce_bcs_jump, _ = Ce_exact_em(lam_1b, 1.0, 0.0, 0.0, 0.0, 0.0, 0.999, 1.0)
ce_bcs_015_mat, D_bcs_015 = Ce_exact_em(lam_1b, 1.0, 0.0, 0.0, 0.0, 0.0, 0.15, 1.0)
# Exact BCS integral via substitution E = D * cosh(u) (eliminates square-root singularity at E=D)
def bcs_exact_ce(D_val, T_val):
    def integ(u):
        E = D_val * np.cosh(u)
        x = E / (2.0 * T_val)
        return (E**2) * (D_val * np.cosh(u)) / (np.cosh(x)**2) if x < 80.0 else 0.0
    val, _ = quad(integ, 0.0, 12.0, epsabs=1e-13, epsrel=1e-12)
    return (3.0 / (2.0 * np.pi**2 * T_val**3)) * val
ce_bcs_015_exact = bcs_exact_ce(D_bcs_015[0], 0.15)
err_ce_bcs = abs(ce_bcs_015_mat - ce_bcs_015_exact)

Gm_ag = 0.30
Tc_ag = solve_Tc(lam_1b, 1.0, 0.0, 0.0, 0.0, Gm=Gm_ag)
ce_ag_015_mat, D_ag_015 = Ce_exact_em(lam_1b, 1.0, 0.0, 0.0, 0.0, 0.0, 0.15 * Tc_ag, Tc_ag, Gm=Gm_ag)
E_bcs = np.linspace(1e-4, 8.0, 1500)
N1_ag, N2_ag = solve_real_axis_dos(E_bcs * Tc_ag, D_ag_015[0], 0.0, 0.0, 0.0, 0.0, Gm=Gm_ag)
ce_ag_015_dos = low_T_Ce_from_dos(E_bcs * Tc_ag, N1_ag, N2_ag, 1.0, 0.0, 0.15 * Tc_ag)
err_ce_ag = abs(ce_ag_015_mat - ce_ag_015_dos)

assert abs(obs_1b_clean['r50'] - 0.834) < 0.002 and abs(obs_1b_dirty['r50'] - 0.894) < 0.005 and err_dirty_tanh < 1e-7
assert abs((ce_bcs_jump - 1.0) - 1.4261) < 0.004 and err_ce_bcs < 2e-5 and err_ce_ag < 2e-5
print(f"  [Baseline 3A] Single-gap BCS & AG Benchmarks:")
print(f"    rho_s(0.5 Tc): clean={obs_1b_clean['r50']:.4f} (0.834), dirty={obs_1b_dirty['r50']:.4f} (0.894), tanh err={err_dirty_tanh:.2e}")
print(f"    Specific heat: BCS dC/(gTc)={ce_bcs_jump-1:.4f} (1.4261); Ce(0.15Tc) err: BCS Mat-vs-exact={err_ce_bcs:.2e}, AG(Gm=0.30,Tc={Tc_ag:.3f}) Mat-vs-DOS={err_ce_ag:.2e}")

# 3.2 Reproduce Zhao et al. (PRB 2024, 2403.01455) Baseline & Theorem 3 Audit
Na_z, Nb_z = 10.5, 1.75
Tc0_z_eV = 0.6 * kB_eV
Uc_z = 1.0 / np.sqrt(np.pi**2 * Na_z * Nb_z * (1.0 - 0.8**2))
gamma_z = 0.5 + np.sqrt(Na_z * Nb_z) / (Na_z + Nb_z)
lam_z = np.array([[0.0, -Nb_z], [-Na_z, 0.0]]) / (np.sqrt(Na_z * Nb_z) * L00)

u_scan = np.logspace(-3, 3, 2000)
for r_val in [0.5, 0.8, 1.0]:
    eta_vals = np.array([eta_T_func(Na_z, Nb_z, u, r_val * u)[0] for u in u_scan])
    eta_bound = 2.0 * r_val**2 * Na_z * Nb_z / (Na_z**2 + Nb_z**2 + 2.0 * abs(1.0 - r_val**2) * Na_z * Nb_z)
    assert np.max(eta_vals) <= eta_bound + 1e-12 and abs(np.max(eta_vals) - eta_bound) < 1e-3
print(f"  [Baseline 3B & Theorem 3A] Zhao 2024 (Na=10.5, Nb=1.75): Uc(r=0.8)={Uc_z:.4f} eV, gamma={gamma_z:.5f}")
print(f"    Exact AM-GM upper bound eta_T_max(r=0.8)={2*0.64*Na_z*Nb_z/(Na_z**2+Nb_z**2+2*0.36*Na_z*Nb_z):.4f}, eta_T_max(r=1.0)={2*Na_z*Nb_z/(Na_z**2+Nb_z**2):.4f}")

Gsum_45_z = brentq(lambda G: solve_Tc(lam_z, Na_z, Nb_z, G*Nb_z/(Na_z+Nb_z), G*Na_z/(Na_z+Nb_z)) - 0.45, 1e-5, 10.0)
print(f"  [Theorem 3B] Zhao 2024 Audit at Fig. 3(a) (n_imp=0.02, r=0.8) & Takenaka Tc/Tc0=0.45 (Gsum/Tc0={Gsum_45_z:.4f}):")
for u in [0.1, 1.0, 2.0, 2.5, 10.0]:
    v = 0.8 * u
    D_z = normal_D(Na_z, Nb_z, u, v)
    G_fig3 = np.pi * 0.02 * (Na_z + Nb_z) * v**2 / (D_z * Tc0_z_eV)
    tc_fig3 = solve_Tc(lam_z, Na_z, Nb_z, G_fig3*Nb_z/(Na_z+Nb_z), G_fig3*Na_z/(Na_z+Nb_z))
    n_req = (Gsum_45_z * Tc0_z_eV) * D_z / (np.pi * (Na_z + Nb_z) * v**2)
    Aa = np.pi * Na_z * (u**2 + np.pi**2 * Nb_z**2 * (u**2 - v**2)**2)
    Ab = np.pi * Nb_z * (u**2 + np.pi**2 * Na_z**2 * (u**2 - v**2)**2)
    ga_45 = 2.0 * (n_req * (Aa + np.pi * Nb_z * v**2) / D_z) / Tc0_z_eV
    gb_45 = 2.0 * (n_req * (Ab + np.pi * Na_z * v**2) / D_z) / Tc0_z_eV
    print(f"    u={u:5.2f} eV: Tc(n=2%)={tc_fig3:.4f} | At Tc=0.45: n_imp={n_req*100:5.2f}%, g_a={ga_45:6.1f}, g_b={gb_45:7.1f}")
D_10 = normal_D(Na_z, Nb_z, 10.0, 8.0)
assert (Gsum_45_z * Tc0_z_eV) * D_10 / (np.pi * (Na_z + Nb_z) * 64.0) > 0.60

D_z_clean, _, _, _ = solve_gap_exact_em(lam_z, Na_z, Nb_z, 0.0, 0.0, 0.0, 0.03)
wa_z, wb_z = Na_z / (Na_z + Nb_z), Nb_z / (Na_z + Nb_z)
dC_zhao = 1.426 * (wa_z + wb_z * (Na_z / Nb_z))**2 / (wa_z + wb_z * (Na_z / Nb_z)**2)
ce_zhao_jump, _ = Ce_exact_em(lam_z, Na_z, Nb_z, 0.0, 0.0, 0.0, 0.999, 1.0)
ce_zhao_008, _ = Ce_exact_em(lam_z, Na_z, Nb_z, 0.0, 0.0, 0.0, 0.08, 1.0)
eta_z1, D0_z1, D1_z1 = eta_T_func(Na_z, Nb_z, 1.0, 0.8)
D_Nz1 = D0_z1 + D1_z1
Aa_z1 = np.pi * Na_z * (1.0 + np.pi**2 * Nb_z**2 * (1.0 - 0.64)**2)
Ab_z1 = np.pi * Nb_z * (1.0 + np.pi**2 * Na_z**2 * (1.0 - 0.64)**2)
n_z1_45 = Gsum_45_z * D_Nz1 / (np.pi * (Na_z + Nb_z) * 0.64)
obs_z_clean = eval_observables(lam_z, Na_z, Nb_z, 0.0, 0.0, 0.0, 0.0, eta_z1, 1.0, weights=(0.20, 0.80), do_dos=False)
obs_z_45 = eval_observables(lam_z, Na_z, Nb_z, n_z1_45*Aa_z1/D_Nz1, n_z1_45*Ab_z1/D_Nz1, Gsum_45_z*wb_z, Gsum_45_z*wa_z, eta_z1, 0.45, weights=(0.20, 0.80), do_dos=False)
assert abs(dC_zhao - 0.6984) < 0.002 and obs_z_45['r50'] < obs_z_clean['r50'] - 0.08
print(f"  [Theorem 3C] Zhao 2024 thermodynamic & superfluid inversion:")
print(f"    Clean |Da|/Tc0={abs(D_z_clean[0]):.3f} (85.7% heavy), |Db|/Tc0={abs(D_z_clean[1]):.3f} (14.3% light)")
print(f"    dC/(gTc)={dC_zhao:.4f} (num {ce_zhao_jump-1:.4f}, vs 1.2-1.4 exp), Ce(0.08Tc)/(gT)={ce_zhao_008:.4f}")
print(f"    Light-band-dominated rho_s(0.5 Tc)/rho0 shifts DOWNWARD: {obs_z_clean['r50']:.4f} -> {obs_z_45['r50']:.4f} (opposite Takenaka Fig. 4)")

# 3.3 Theorem 4A — Exact Double-Boundary Gapless Window
print("\n  [Theorem 4A] Exact Double-Boundary Gapless Window (w1=0.65, w2=0.35, rD=-0.375, <lam>=0):")
w1_ref, w2_ref = 0.65, 0.35
lam_k0 = build_lam(w1_ref, w2_ref, -0.375, 0.0)
for Gsum in [0.0, 0.20, 0.40, 0.65, 0.75, 0.85, 1.00, 1.20]:
    tc = solve_Tc(lam_k0, w1_ref, w2_ref, Gsum * w2_ref, Gsum * w1_ref)
    D, wn, ta, tb = solve_gap_exact_em(lam_k0, w1_ref, w2_ref, Gsum * w2_ref, Gsum * w1_ref, 0.0, 0.04 * tc)
    c1, c2 = exact_zero_energy_dos(D[0], D[1], Gsum * w2_ref, Gsum * w1_ref, 0.0)
    G_low = (Gsum * w1_ref / abs(D[1]) + Gsum * w2_ref / abs(D[0])) if D[0] * D[1] < 0 else 0.0
    G_high = (Gsum * w1_ref / abs(D[1]) - Gsum * w2_ref / abs(D[0])) if D[0] * D[1] < 0 else 2.0
    in_window = (G_low > 1.0) and (G_high < 1.0)
    assert (c2 > 0.01) == in_window
    print(f"    G={Gsum:4.2f}, Tc={tc:.3f}: G_low={G_low:.3f}, G_high={G_high:.3f} | N1(0)={c1:.3f}, N2(0)={c2:.3f} [{'GAPLESS' if in_window else 'gapped'}]")

# 3.4 Theorem 4B — Equal-Freedom 216-Config Scan of Isotropic Two-Band s_pm (36 models x 6 f_m)
#     with IDENTICAL parameter freedom as s_++ (uniform f_m in [0,1], G_intra = 3*S)
print("\n  [Theorem 4B] Equal-Freedom Scan of Isotropic Two-Band s_pm (36 Kittaka-box models x 6 uniform f_m = 216 configs, G_intra=3*S):")
fm_grid = [0.0, 0.123, 0.18, 0.30, 0.60, 1.0]
n_spm_total, n_spm_pass = 0, 0
best_n_all, best_cfg_all = 0.0, None
best_n_core, best_cfg_core = 0.0, None

for w1_s in [0.55, 0.65, 0.75, 0.85]:
    w2_s = 1.0 - w1_s
    for rD_abs in [0.30, 0.375, 0.45]:
        for avg_f in [-0.5, 0.0, +0.5]:
            lam_s = build_lam(w1_s, w2_s, -rD_abs, avg_f * lam_max)
            for f_m in fm_grid:
                min_n = 99.0
                for tc_tgt in [0.73, 0.62, 0.55, 0.45]:
                    S = brentq(lambda x: solve_Tc(lam_s, w1_s, w2_s, (1.0 - f_m)*x*w2_s, (1.0 - f_m)*x*w1_s, Gm=f_m*x) - tc_tgt, 1e-6, 40.0)
                    Gi, Gm = (1.0 - f_m) * S, f_m * S
                    obs = eval_observables(lam_s, w1_s, w2_s, 3.0*S, 3.0*S, Gi*w2_s, Gi*w1_s, 0.0, tc_tgt, Gm=Gm, weights=(0.5, 0.5), do_dos=False, fast=True)
                    if np.isfinite(obs['n25']):
                        min_n = min(min_n, obs['n25'])
                n_spm_total += 1
                if min_n >= 3.1:
                    n_spm_pass += 1
                if min_n > best_n_all:
                    best_n_all, best_cfg_all = min_n, (w1_s, rD_abs, avg_f, f_m)
                if w1_s <= 0.75 and min_n > best_n_core:
                    best_n_core, best_cfg_core = min_n, (w1_s, rD_abs, avg_f, f_m)

assert n_spm_total == 216 and n_spm_pass == 0 and best_n_all < 3.0
print(f"    Isotropic two-band s_pm passing n(0.25) >= 3.1 at all doses: {n_spm_pass}/{n_spm_total}")
print(f"    Max min-n across ALL 216 configs:    {best_n_all:.3f} at (w1, |rD|, <lam>/lm, f_m) = {best_cfg_all}")
print(f"    Max min-n in core w1<=0.75 (162):    {best_n_core:.3f} at (w1, |rD|, <lam>/lm, f_m) = {best_cfg_core}")

# Sensitivity at best s_pm config to superfluid weight w_rho1 and G_intra/S (full 10-T grid)
w1_b, rD_b, avg_b, fm_b = best_cfg_all
lam_b = build_lam(w1_b, 1.0 - w1_b, -rD_b, avg_b * lam_max)
max_sens_n = 0.0
for wr1 in [0.2, 0.5, 0.8]:
    for gin_f in [1.0, 3.0, 10.0]:
        min_n = 99.0
        for tc_tgt in [0.73, 0.62, 0.55, 0.45]:
            S = brentq(lambda x: solve_Tc(lam_b, w1_b, 1.0 - w1_b, (1.0 - fm_b)*x*(1.0 - w1_b), (1.0 - fm_b)*x*w1_b, Gm=fm_b*x) - tc_tgt, 1e-6, 40.0)
            Gi, Gm = (1.0 - fm_b) * S, fm_b * S
            obs = eval_observables(lam_b, w1_b, 1.0 - w1_b, gin_f*S, gin_f*S, Gi*(1.0 - w1_b), Gi*w1_b, 0.0, tc_tgt, Gm=Gm, weights=(wr1, 1.0 - wr1), do_dos=False)
            min_n = min(min_n, obs['n25'])
        max_sens_n = max(max_sens_n, min_n)
assert max_sens_n < 3.0
print(f"    Sensitivity at best s_pm {best_cfg_all} over w_rho1 in {{0.2,0.5,0.8}} x G_intra/S in {{1,3,10}}: max min-n = {max_sens_n:.3f} (< 3.1)")

# Monotonicity in eta_T > 0 (confirming eta_T=0 is optimal for s_pm)
gapless_counts = []
for eta_val in [0.0, 0.2, 0.4, 0.6]:
    cnt = 0
    for tc_tgt in [0.90, 0.73, 0.62, 0.55, 0.45]:
        Gsum = brentq(lambda G: solve_Tc(lam_k0, w1_ref, w2_ref, G*w2_ref, G*w1_ref) - tc_tgt, 1e-5, 20.0)
        D, _, _, _ = solve_gap_exact_em(lam_k0, w1_ref, w2_ref, Gsum*w2_ref, Gsum*w1_ref, eta_val, 0.04*tc_tgt)
        _, c2 = exact_zero_energy_dos(D[0], D[1], Gsum*w2_ref, Gsum*w1_ref, eta_val)
        if c2 > 0.05:
            cnt += 1
    gapless_counts.append(cnt)
assert gapless_counts == sorted(gapless_counts) and gapless_counts[-1] > gapless_counts[0]
print(f"    Monotonicity in eta_T (0.0, 0.2, 0.4, 0.6): gapless doses out of 5 = {gapless_counts} (eta_T=0 strictly optimal)")

# Explicit Loophole Check: Band-Selective Magnetic Pair-Breaking (Gm1 > 0, Gm2 = 0, G_inter = 0)
def solve_Tc_bandsel(lam, Gm1, Gm2):
    L00_m = 1.0 / np.max(np.real(np.linalg.eigvals(lam)))
    def det_f(Tc):
        Lb = L00_m + np.log(Tc0 / Tc)
        L1 = Lb - (digamma(0.5 + Gm1 / (2.0 * np.pi * Tc)) - digamma(0.5))
        L2 = Lb - (digamma(0.5 + Gm2 / (2.0 * np.pi * Tc)) - digamma(0.5))
        return np.max(np.real(np.linalg.eigvals(lam @ np.diag([L1, L2])))) - 1.0
    if Gm1 == 0.0 and Gm2 == 0.0:
        return Tc0
    if det_f(1e-6) < 0.0:
        return 0.0
    if det_f(Tc0 * (1.0 - 1e-11)) >= 0.0:
        return Tc0
    return brentq(det_f, 1e-6, Tc0 * (1.0 - 1e-11), xtol=1e-11)

def solve_1b_ag(wn, D, Gm):
    x = D / (wn + Gm)
    for _ in range(60):
        r = np.sqrt(1.0 + x**2)
        f = wn * x - D + Gm * x / r
        if np.max(np.abs(f)) < 1e-13 * (np.max(wn) + abs(D) + Gm + 1.0):
            break
        x -= f / (wn + Gm / (r**3))
    return np.arctan(x)

Gm1_45 = brentq(lambda g1: solve_Tc_bandsel(lam_k0, g1, 0.0) - 0.45, 1e-6, 50.0)
T_bs = 0.04 * 0.45
wn_bs = np.pi * T_bs * (2 * np.arange(1000) + 1)
h_bs = 2.0 * np.pi * T_bs
L_bs = L00 + np.log(Tc0 / T_bs)
D_bs = np.array([1.5 * 0.45, -0.6 * 0.45])
for _ in range(120):
    t1_b, t2_b = solve_1b_ag(wn_bs, D_bs[0], Gm1_45), solve_1b_ag(wn_bs, D_bs[1], 0.0)
    Sa = D_bs[0] * L_bs + h_bs * np.sum(np.sin(t1_b) - D_bs[0] / wn_bs) - Gm1_45 * D_bs[0] / (h_bs * 1000)
    Sb = D_bs[1] * L_bs + h_bs * np.sum(np.sin(t2_b) - D_bs[1] / wn_bs)
    D_new = lam_k0 @ np.array([Sa, Sb])
    if np.linalg.norm(D_new - D_bs) < 1e-11:
        D_bs = D_new
        break
    D_bs = 0.5 * D_bs + 0.5 * D_new
assert Gm1_45 / abs(D_bs[0]) < 0.7 and abs(D_bs[1]) / 0.45 > 0.8
print(f"    [Scope Boundary / Loophole] Band-selective s_pm (Gm1>0, Gm2=0, G_inter=0) at Tc=0.45:")
print(f"      Gm1={Gm1_45:.3f}, D1={D_bs[0]:.3f} (Gm1/D1={Gm1_45/abs(D_bs[0]):.2f} < 1, gapped), |D2|/Tc={abs(D_bs[1])/0.45:.3f} (gapped)")

# 3.5 Result 4C — Analytical Bound on Purely Nonmagnetic s_++, Equal-Freedom s_++ Scan,
#     Illustrative s_++ Fits & Exact Specific Heat Comparison (Reviewer Point 1)
print("\n  [Result 4C] Purely Nonmagnetic s_++ Bound, Equal-Freedom s_++ vs s_pm & Exact Specific Heat:")

# Exact analytical bound for all-attractive s_++ (V11, V12, V22 >= 0) with clean rD = +0.375
r_ref = 0.375
avg_lam_min_ratio = 1.0 - w2_ref * (1.0 - r_ref)**2
Tc_inf_min = np.exp(1.0 / lam_max - 1.0 / (avg_lam_min_ratio * lam_max))
Tc_inf_090 = np.exp(1.0 / lam_max - 1.0 / (0.90 * lam_max))
lam_v22_zero = build_lam(w1_ref, w2_ref, +r_ref, avg_lam_min_ratio * lam_max)
lam_spp_090 = build_lam(w1_ref, w2_ref, +r_ref, 0.90 * lam_max)
lam_spp_070 = build_lam(w1_ref, w2_ref, +r_ref, 0.70 * lam_max)
assert abs(lam_v22_zero[1, 1]) < 1e-12 and lam_spp_090[1, 1] > 0.0 and lam_spp_070[1, 1] < 0.0
assert Tc_inf_min > 0.51 and Tc_inf_090 > 0.63
print(f"    Exact all-attractive s_++ bound (w1=0.65, rD=+0.375, V22>=0, Gm=0):")
print(f"      <lam>/lam_max >= 1 - w2*(1-rD)^2 = {avg_lam_min_ratio:.4f}")
for wc_r in [20.0, 30.0, 50.0, 100.0]:
    L_r = np.log(2.0 * np.exp(EULER_GAMMA) * wc_r / np.pi)
    tc_i_min = np.exp(-L_r * (1.0 / avg_lam_min_ratio - 1.0))
    tc_i_090 = np.exp(-L_r * (1.0 / 0.90 - 1.0))
    print(f"      Cutoff wc/Tc0={wc_r:5.1f} (lam_max={1/L_r:.4f}): Tc(inf)/Tc0 >= {tc_i_min:.4f} (V22=0), {tc_i_090:.4f} (<lam>=0.90*lm) [all > 0.45]")
print(f"      At wc/Tc0=50: <lam>=0.90*lm has V22*N2=+{lam_spp_090[1,1]:.4f}; prev <lam>=0.70*lm has repulsive V22*N2={lam_spp_070[1,1]:.4f} (Tc(inf)={np.exp(1/lam_max - 1/(0.70*lam_max)):.4f})")

# Equal-freedom s_++ test across the EXACT same 6 f_m values (G_intra = 3*S) for both <lam>=0.90 and <lam>=0.70
print("\n    Equal-freedom f_m scan at reference (w1=0.65, |rD|=0.375, G_intra=3*S) — s_++ vs s_pm:")
for m_label, lam_m in [
    ("All-attractive s_++ (<lam>=0.90, V22>0)", lam_spp_090),
    ("Repulsive-V22 s_++  (<lam>=0.70, V22<0)", lam_spp_070),
    ("Reference s_pm      (<lam>=0.00)",        lam_k0),
]:
    print(f"      {m_label}:")
    for f_m in fm_grid:
        # Exact analytical saturation check when f_m == 0 (purely nonmagnetic): Tc(inf)/Tc0 = exp(1/lam_max - 1/<lam>)
        avg_lam_m = w1_ref * (lam_m[0, 0] + lam_m[0, 1]) + w2_ref * (lam_m[1, 0] + lam_m[1, 1])
        if f_m == 0.0 and avg_lam_m > 0.0:
            tc_inf_exact = np.exp(1.0 / lam_max - 1.0 / avg_lam_m)
            if tc_inf_exact > 0.45:
                print(f"        f_m={f_m:.3f}: CANNOT reach Tc=0.45 (exact saturation Tc(inf)/Tc0={tc_inf_exact:.4f} > 0.45)")
                continue
        ns, dfs, r50s, ce08s = [], [], [], []
        for tc_tgt in [0.90, 0.73, 0.55, 0.45]:
            S = brentq(lambda x: solve_Tc(lam_m, w1_ref, w2_ref, (1.0 - f_m)*x*w2_ref, (1.0 - f_m)*x*w1_ref, Gm=f_m*x) - tc_tgt, 1e-6, 80.0)
            Gi, Gm = (1.0 - f_m) * S, f_m * S
            obs = eval_observables(lam_m, w1_ref, w2_ref, 3.0*S, 3.0*S, Gi*w2_ref, Gi*w1_ref, 0.0, tc_tgt, Gm=Gm, weights=(0.5, 0.5), do_dos=True, fast=False)
            ns.append(obs['n25']); dfs.append(obs['Df20']); r50s.append(obs['r50']); ce08s.append(obs['Ce08_dos'])
        print(f"        f_m={f_m:.3f}: min n(0.25)={min(ns):.2f} | Df20/Tc={dfs[0]:.2f}->{dfs[-1]:.2f} | r50={r50s[0]:.3f}->{r50s[-1]:.3f} | Ce(0.08Tc)={ce08s[0]:.4f}->{ce08s[-1]:.4f}")

# Detailed trajectory for the two illustrative s_++ fits (with G_intra=3*S) & pure-nonmag s_++
print("\n    Detailed Irradiation Trajectories (G_intra = 3*S, g_tr = 2*(G_intra + 0.5*G_inter + Gm)):")
for label, lam_m, f_m in [
    ("Illustrative Fit A: all-attractive s_++ (<lam>=0.90, f_m=0.18)", lam_spp_090, 0.18),
    ("Illustrative Fit B: previous s_++ (<lam>=0.70, f_m=0.123)",      lam_spp_070, 0.123),
    ("Purely nonmagnetic s_++ (<lam>=0.70, f_m=0.00)",                 lam_spp_070, 0.00),
]:
    print(f"      {label}:")
    r0_prist = None
    for tc_tgt in [1.00, 0.90, 0.73, 0.55, 0.45]:
        S = 0.0 if tc_tgt == 1.0 else brentq(lambda x: solve_Tc(lam_m, w1_ref, w2_ref, (1.0 - f_m)*x*w2_ref, (1.0 - f_m)*x*w1_ref, Gm=f_m*x) - tc_tgt, 1e-6, 80.0)
        Gi, Gm = (1.0 - f_m) * S, f_m * S
        g_tr = 2.0 * (3.0 * S + 0.5 * Gi + Gm)
        obs = eval_observables(lam_m, w1_ref, w2_ref, 3.0*S, 3.0*S, Gi*w2_ref, Gi*w1_ref, 0.0, tc_tgt, Gm=Gm, weights=(0.5, 0.5), do_dos=True)
        ce_j, _ = Ce_exact_em(lam_m, w1_ref, w2_ref, Gi*w2_ref, Gi*w1_ref, 0.0, 0.999*tc_tgt, tc_tgt, Gm=Gm)
        if tc_tgt == 0.90:
            r0_prist = obs['r0']
        lrat = np.sqrt(r0_prist / obs['r0']) if r0_prist is not None else 1.0
        print(f"        Tc={tc_tgt:.2f}, g={g_tr:4.1f}, Gm={Gm:.3f}: n25={obs['n25']:.2f}, Df20/Tc={obs['Df20']:.3f}, Eg/Tc={obs['Eg']:.3f}, r50={obs['r50']:.3f}, l/l_p={lrat:.2f}, Ce08={obs['Ce08_dos']:.4f}, dC/gTc={ce_j-1:.3f}")

# Exact Full Specific Heat Curves Ce(T)/(gamma_N T) vs Kittaka (2014/2016) & Yamashita (2017)
print("\n    Full Specific Heat Profiles Ce(T)/(gamma_N T) (Exact Matsubara Luttinger-Ward, cross-checked vs DOS at 0.08 Tc):")
T_prof = [0.06, 0.08, 0.10, 0.15, 0.20, 0.30, 0.50, 0.999]
ce_cases = [
    ("Clean two-gap (s++ or s+-)",     lam_spp_070, 1.00, 0.000),
    ("Pristine s++ Fit A (0.90,.18)",  lam_spp_090, 0.90, 0.180),
    ("Pristine s++ Fit B (0.70,.123)", lam_spp_070, 0.90, 0.123),
    ("Pristine s++ nonmag (0.70,0)",   lam_spp_070, 0.90, 0.000),
    ("Pristine s+- (0.00, f_m=0)",     lam_k0,      0.90, 0.000),
    ("Pristine s+- (0.00, f_m=.123)",  lam_k0,      0.90, 0.123),
    ("Pristine s+- (0.00, f_m=.18)",   lam_k0,      0.90, 0.180),
]
print("      Model                          |" + "".join([f" {t:5.2f}" for t in T_prof[:-1]]) + "  dC/gTc | Mat-DOS@0.08")
ce_summary = {}
for name, lam_m, tc_tgt, f_m in ce_cases:
    S = 0.0 if tc_tgt == 1.0 else brentq(lambda x: solve_Tc(lam_m, w1_ref, w2_ref, (1.0 - f_m)*x*w2_ref, (1.0 - f_m)*x*w1_ref, Gm=f_m*x) - tc_tgt, 1e-6, 80.0)
    Gi, Gm = (1.0 - f_m) * S, f_m * S
    vals = []
    D_prev = None
    D_008 = None
    for tf in T_prof:
        ce, D_prev = Ce_exact_em(lam_m, w1_ref, w2_ref, Gi*w2_ref, Gi*w1_ref, 0.0, tf*tc_tgt, tc_tgt, Gm=Gm, init_Delta=D_prev)
        vals.append(ce)
        if abs(tf - 0.08) < 1e-9:
            D_008 = D_prev
    # Cross-check Matsubara vs exact DOS at T = 0.08 Tc
    if Gi == 0.0 and Gm == 0.0:
        ce08_dos = w1_ref * bcs_exact_ce(abs(D_008[0]), 0.08 * tc_tgt) + w2_ref * bcs_exact_ce(abs(D_008[1]), 0.08 * tc_tgt)
    else:
        E_chk = np.linspace(1e-4, 8.0 * tc_tgt, 1500)
        N1_c, N2_c = solve_real_axis_dos(E_chk, D_008[0], D_008[1], Gi*w2_ref, Gi*w1_ref, 0.0, Gm=Gm)
        ce08_dos = low_T_Ce_from_dos(E_chk, N1_c, N2_c, w1_ref, w2_ref, 0.08 * tc_tgt)
    diff_08 = abs(vals[1] - ce08_dos)
    assert diff_08 < 1e-3, f"Ce(0.08Tc) Mat vs DOS mismatch {diff_08} for {name}"
    ce_summary[name] = (vals[1], vals[-1] - 1.0)
    print(f"      {name:30s} |" + "".join([f" {v:5.3f}" for v in vals[:-1]]) + f"  {vals[-1]-1:6.3f} | {diff_08:.2e}")

assert ce_summary["Pristine s++ nonmag (0.70,0)"][0] < 0.003
assert 0.010 < ce_summary["Pristine s++ Fit B (0.70,.123)"][0] < 0.025
assert ce_summary["Pristine s+- (0.00, f_m=0)"][0] > 0.075
assert ce_summary["Pristine s+- (0.00, f_m=.123)"][0] > 0.070

# ==============================================================================
# SECTION 4: BASELINE & RESULT 5 — UNIFIED 3D EREMIN (0804.2363) INS SPIN
#            SUSCEPTIBILITY AT Q_AF & 63Cu NQR 1/T_1(T) AUDIT
# ==============================================================================
print("\n[SECTION 4] 3D Eremin (0804.2363) INS at Q_AF & 63Cu NQR 1/T_1(T) Audit")

Tc_K = 0.65
t1, t2, t3, mu_e = 17.5, -5.2, -11.2, -57.4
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
assert sgn_chg == 1.0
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

Dd = (2.5 * Tc_K / max_d_fs) * d_form
DdQ = (2.5 * Tc_K / max_d_fs) * d_form_Q
chi_d = (lambda c: c / (1.0 - U_rpa * c))(calc_chi0_3d(om_K, Dd, DdQ, 0.05, 0.15))

Dd1 = (2.1 * Tc_K / max_d_fs) * d_form
Dd1Q = (2.1 * Tc_K / max_d_fs) * d_form_Q
Dd2 = (0.55 * Tc_K / max_dxy_fs) * dxy_form
Dd2Q = (0.55 * Tc_K / max_dxy_fs) * dxy_form_Q
chi_dd = (lambda c: c / (1.0 - U_rpa * c))(calc_chi0_3d(om_K, Dd1, Dd1Q, 0.05, 0.15, D2_k=Dd2, D2_kQ=Dd2Q))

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
    print(f"    {name:46s}: w_pk={w_pk:.3f} meV ({om_K[ipk]/Tc_K:4.2f} Tc), enh={enh:5.2f}x, dS/S_N={dS_rel:+.3f}")
    return w_pk, enh, dS_rel

print("  [Baseline 4A & Result 5A] 3D Eremin heavy-band RPA spin susceptibility at Q_AF (100% d-wave nesting):")
wp_d, enh_d, dS_d = summarize_ins("Eremin d_(x^2-y^2) baseline (Dmax=2.5 Tc)", chi_d, chi_N)
wp_dd, enh_dd, dS_dd = summarize_ins("Degenerate d+d (D1=2.1, D2=0.55 Tc)", chi_dd, chi_N)
wp_ok, enh_ok, dS_ok = summarize_ins("s_++ / intra-s_pm OK (D=1.76 Tc, gN=0.5->0.05)", chi_s_OK, chi_N)
wp_oks, enh_oks, dS_oks = summarize_ins("s_++ strong OK (D=1.76 Tc, gN=1.5->0.05)", chi_s_OK_str, chi_N_str)
assert dS_d > 0.05 and enh_d > 4.0 and 0.18 < wp_d < 0.28
assert dS_ok < -0.05 and dS_oks < -0.05 and enh_ok < 1.5 and enh_oks < 1.5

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
print("\n" + "=" * 84)
print(f"ALL BASELINES, THEOREMS, BOUNDS, AND ASSERTIONS PASSED IN {elapsed:.1f}s (EXIT 0)")
print("=" * 84)
