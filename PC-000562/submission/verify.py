#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000562 (PC-562, Revision Round 2):
"Which fully gapped pairing symmetry does CeCu2Si2 realize?"

Self-contained Python 3 + numpy + scipy only, zero network calls, deterministic,
runtime < 3 min (well under 5 min), clean under `python3 -W error`.

Verifies all published baselines, analytical theorems, and symmetric numerical sweeps:
  Section 1 (Theorem 1): Conditional 4x4 BdG node, enhanced line-nodal DOS, and
    low-T specific heat bounds for multiorbital B_1g matrix d+d (s*tau_3 / s*Gamma_3),
    including quantitative heavy-quasiparticle band-splitting renormalization table.
  Section 2 (Theorem 2): All-orders 4x4 T-matrix pair-breaking theorems for s*tau_3
    (arbitrary splitting B, Born to unitary) and s*Gamma_3 (explicitly separating
    pure f-c, Amorese 6%-hybridized f-c, and pure f-f realizations at B = 0).
  Section 3 (Theorems 3 & 4, Result 4C): Cutoff-independent nonlinear two-band
    SCTMA solver (Gauss-Legendre + Euler-Maclaurin tails, global free-energy minimum
    branch selection across competing s_pm / s_++ solutions) for gaps, superfluid
    density, penetration depth, and exact Luttinger-Ward / Eilenberger specific heat:
      - Clean/dirty BCS & Abrikosov-Gor'kov specific heat benchmarks
      - Audit of Zhao et al. (PRB 2024, arXiv:2403.01455)
      - Exact double-boundary gapless-window theorem (Theorem 4A)
      - Exact reproduction of reviewer test point (w1=0.65, |rD|=0.375, ratio=0.80, f_m=0)
      - Symmetric 576 vs. 576 Kittaka-box scan of isotropic two-band s_pm and s_++
        across IDENTICAL <lam>/lam_max in {-0.5, 0, 0.5, 0.70, 0.75, 0.80, 0.85, 0.90}
        and f_m in {0, 0.123, 0.18, 0.30, 0.60, 1.0}, tracking physical Green's function
        sign sgn[sin(theta_1(w0))*sin(theta_2(w0))], intermediate-dose dips, and
        gapless-skipping s_pm -> s_++ transitions (first-order in real gap space,
        resolved into a narrow continuous TRSB s+is bridge in complex gap space per
        Stanev & Koshelev 1306.4268, verified with exact off-shell free-energy gradient)
      - Clean T->0 gap-ratio control test (|Delta_2(0)/Delta_1(0)| = 0.375)
      - Exact analytical V_22 >= 0 bounds for BOTH nonmagnetic s_++ and s_pm
      - Symmetric irradiation trajectories & exact pristine Ce(T)/(gamma_N T) tables
        comparing illustrative s_++ fits and high-<lam> s_pm -> s_++ fits at matched ratios.
  Section 4 (Result 5): 3D Eremin (PRL 2008) heavy-band RPA INS spin susceptibility
    at Q_AF and 63Cu NQR Hebel-Slichter coherence-peak threshold audit.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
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

print("=" * 88)
print("PC-000562 VERIFICATION SUITE (ROUND 2) — CeCu2Si2 FULLY GAPPED PAIRING SYMMETRY")
print("=" * 88)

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

rng = np.random.default_rng(2026)
max_eig_err = 0.0
for _ in range(200):
    xi0, B, D1, D2 = rng.uniform(-5.0, 5.0, 4)
    ev = bdg_4x4_eigs(xi0, B, D1, D2)
    Em, Ep = bdg_analytic_eigs(xi0, B, D1, D2)
    max_eig_err = max(max_eig_err, abs(ev[2] - Em), abs(ev[3] - Ep))
assert max_eig_err < 1e-13, f"BdG eigenvalue error {max_eig_err}"
print(f"  [Baseline 1A] 4x4 BdG closed-form E_pm(k) max error (200 trials): {max_eig_err:.2e}")

Tc_pang_K = 0.65
D1_pang, D2_pang = 2.08, 0.55
D2_exp_meV = D2_pang * Tc_pang_K * kB_meV   # 0.030807 meV
D_max_meV = 2.50 * Tc_pang_K * kB_meV       # 0.140032 meV
deltaE_crit_meV = 2.0 * (D_max_meV - D2_exp_meV)           # 0.21845 meV (Tc=0.65 K)
deltaE_crit_060_meV = 2.0 * (2.50 - 0.55) * 0.60 * kB_meV  # 0.20165 meV (Tc=0.60 K)
deltaE_node_meV = 2.0 * D2_exp_meV                         # 0.06161 meV

deltaE_DFT_meV = 60.0
deltaE_CEF_meV = 30.0
B_DFT = 0.5 * deltaE_DFT_meV
ratio_DFT = B_DFT / D2_exp_meV

xi_node_DFT = np.sqrt(B_DFT**2 - D2_exp_meV**2)
eps_minus_node_meV = B_DFT - xi_node_DFT
eps_minus_node_mK = (eps_minus_node_meV / kB_meV) * 1e3
ev_node = bdg_4x4_eigs(xi_node_DFT, B_DFT, 0.0, D2_exp_meV)
assert ev_node[2] < 1e-11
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
    assert rel_err < 1e-7
    print(f"    B/D2={B_rat:6.2f}: numeric={s_num:.10f}, analytic={s_ana:.10f}, rel_err={rel_err:.2e}")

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
for V0 in [0.05, 5.0]:
    for B_val in [0.0, 2.0, 500.0]:
        rn, ra = check_stau3_4x4(B_val, 0.50, V0)
        assert abs(rn - ra) < 1e-4
        tag = "Cavanagh-Brydon Born/Unitary limit" if B_val == 500.0 else ("Degenerate Anderson limit" if B_val == 0.0 else "Finite-B crossover")
        print(f"    V0={V0:4.2f}, F_C=0.50, B/T={B_val:5.1f} ({tag}): num={rn:.6f}, ana={ra:.6f}")

print("  [Theorem 2B] s*Gamma_3 (Gamma_7 + Gamma_6, Nica-Si 1911.13274) at B = 0 — Scoped by Realization:")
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
#            GLOBAL FREE-ENERGY SOLVER + ZHAO AUDIT + SYMMETRIC 576 vs 576 SCAN
# ==============================================================================
print("\n[SECTION 3] Cutoff-Independent Two-Band SCTMA: Zhao Audit & Symmetric s_pm vs s_++")

Tc0 = 1.0
wc = 50.0 * Tc0
L00 = np.log(2.0 * np.exp(EULER_GAMMA) * wc / (np.pi * Tc0))
lam_max = 1.0 / L00
UG16, WG16 = np.polynomial.legendre.leggauss(16)
U16 = 0.5 * (UG16 + 1.0)
UG24, WG24 = np.polynomial.legendre.leggauss(24)
U24 = 0.5 * (UG24 + 1.0)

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

def max_eig_2x2(A):
    tr = A[0, 0] + A[1, 1]
    diff = A[0, 0] - A[1, 1]
    disc = diff * diff + 4.0 * A[0, 1] * A[1, 0]
    return 0.5 * (tr + np.sqrt(max(disc, 0.0)))

def solve_Tc(lam, Na, Nb, Gab, Gba, Gm=0.0):
    L00_m = 1.0 / max_eig_2x2(lam)
    Gsum = Gab + Gba
    wa, wb = Na / (Na + Nb), Nb / (Na + Nb)
    l00, l01, l10, l11 = lam[0, 0], lam[0, 1], lam[1, 0], lam[1, 1]
    def det_f(Tc):
        Lb = L00_m + np.log(Tc0 / Tc)
        L0 = max(Lb - (digamma(0.5 + Gm / (2.0 * np.pi * Tc)) - digamma(0.5)), 0.0)
        L1 = max(Lb - (digamma(0.5 + (Gsum + Gm) / (2.0 * np.pi * Tc)) - digamma(0.5)), 0.0)
        m00 = wa * L0 + wb * L1
        m01 = wb * (L0 - L1)
        m10 = wa * (L0 - L1)
        m11 = wb * L0 + wa * L1
        a00 = l00 * m00 + l01 * m10
        a01 = l00 * m01 + l01 * m11
        a10 = l10 * m00 + l11 * m10
        a11 = l10 * m01 + l11 * m11
        tr = a00 + a11
        df = a00 - a11
        disc = df * df + 4.0 * a01 * a10
        return 0.5 * (tr + np.sqrt(max(disc, 0.0))) - 1.0
    if Gab == 0.0 and Gba == 0.0 and Gm == 0.0:
        return Tc0
    if det_f(1e-6) < 0.0:
        return 0.0
    if det_f(Tc0 * (1.0 - 1e-11)) >= 0.0:
        return Tc0
    return brentq(det_f, 1e-6, Tc0 * (1.0 - 1e-11), xtol=1e-11)

def find_S_for_Tc(lam, Na, Nb, f_m, tc_tgt):
    """Safely brackets S > 0 for target Tc/Tc0 without crossing unphysical L0 <= 0."""
    w1, w2 = Na / (Na + Nb), Nb / (Na + Nb)
    def f(x):
        return solve_Tc(lam, Na, Nb, (1.0 - f_m) * x * w2, (1.0 - f_m) * x * w1, Gm=f_m * x) - tc_tgt
    prev_x = 1e-6
    for hi in [0.05, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 40.0, 80.0, 160.0]:
        if f(hi) < 0.0:
            return brentq(f, prev_x, hi, xtol=1e-10)
        prev_x = hi
    return None

def solve_theta_exact_matsubara(wn, Da, Db, Gab, Gba, eta_T, Gm=0.0):
    """Global bijection x_i = tan(theta_i) in (-inf, +inf) guaranteeing cos(theta_i) > 0."""
    det = (wn + Gab + Gm) * (wn + Gba + Gm) - Gab * Gba
    xa = ((wn + Gba + Gm) * Da + Gab * Db) / det
    xb = (Gba * Da + (wn + Gab + Gm) * Db) / det
    for _ in range(80):
        ra = np.sqrt(1.0 + xa**2)
        rb = np.sqrt(1.0 + xb**2)
        if abs(eta_T) < 1e-12:
            f1 = wn * xa - Da + Gm * xa / ra + Gab * (xa - xb) / rb
            f2 = wn * xb - Db + Gm * xb / rb + Gba * (xb - xa) / ra
            if max(np.max(np.abs(f1)), np.max(np.abs(f2))) < 1e-13 * (np.max(wn) + abs(Da) + abs(Db) + Gab + Gba + 1e-20):
                break
            J11 = wn + Gm / (ra**3) + Gab / rb
            J12 = Gab * (-1.0 - xa * xb) / (rb**3)
            J21 = Gba * (-1.0 - xa * xb) / (ra**3)
            J22 = wn + Gm / (rb**3) + Gba / ra
        else:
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

def eval_dOm_for_Delta(Delta, wn, ta, tb, w1, w2, Gab, Gba, eta_T, T, Gm=0.0):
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
        return (2.0 * w1 * w_arr * omc_a - w1 * Delta[0] * np.sin(t1)
              + 2.0 * w2 * w_arr * omc_b - w2 * Delta[1] * np.sin(t2)
              + w1 * Gm * np.sin(t1)**2 + w2 * Gm * np.sin(t2)**2
              + 2.0 * w1 * Gab * phi_inter)
    f_vals = eval_term(wn, ta, tb)
    Gscale = max(W, Gab + Gba + Gm + 1.0)
    w_gl = W + Gscale * (1.0 / U24 - 1.0)
    jac = Gscale / (U24**2)
    ta_g, tb_g = solve_theta_exact_matsubara(w_gl, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
    I_tail = 0.5 * np.sum(WG24 * eval_term(w_gl, ta_g, tb_g) * jac)
    eps = 1e-4 * W
    w_ep = np.array([W - eps, W + eps])
    ta_e, tb_e = solve_theta_exact_matsubara(w_ep, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
    fe = eval_term(w_ep, ta_e, tb_e)
    fp_W = (fe[1] - fe[0]) / (2.0 * eps)
    return h * np.sum(f_vals) + I_tail + (h**2 / 24.0) * fp_W

def solve_gap_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=0.0, init_Delta=None, n_min=160, n_cap=240, check_branches=None, tol=1e-13):
    """Cutoff-independent gap solver selecting the true global free-energy minimum when branches coexist."""
    h = 2.0 * np.pi * T
    n_m = max(n_min, min(int(np.ceil(25.0 / h)), n_cap))
    wn = np.pi * T * (2 * np.arange(n_m) + 1)
    W = h * n_m
    Gscale = max(W, Gab + Gba + Gm + 1.0)
    w_gl = W + Gscale * (1.0 / U24 - 1.0)
    jac = Gscale / (U24**2)
    L_T = L00 + np.log(Tc0 / T)
    eps = 1e-4 * W
    w_ep = np.array([W - eps, W + eps])
    w1, w2 = Na / (Na + Nb), Nb / (Na + Nb)
    if check_branches is None:
        check_branches = (np.min(np.real(np.linalg.eigvals(lam))) > 0.01)

    w_all = np.concatenate([wn, w_gl, w_ep])
    n_gl = len(w_gl)

    def residual(Delta):
        ta_all, tb_all = solve_theta_exact_matsubara(w_all, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
        ta, tb = ta_all[:n_m], tb_all[:n_m]
        ta_g, tb_g = ta_all[n_m:n_m + n_gl], tb_all[n_m:n_m + n_gl]
        ta_e, tb_e = ta_all[n_m + n_gl:], tb_all[n_m + n_gl:]
        Ia = 0.5 * np.sum(WG24 * (np.sin(ta_g) - Delta[0] / w_gl) * jac)
        Ib = 0.5 * np.sum(WG24 * (np.sin(tb_g) - Delta[1] / w_gl) * jac)
        fpa = ((np.sin(ta_e[1]) - Delta[0] / w_ep[1]) - (np.sin(ta_e[0]) - Delta[0] / w_ep[0])) / (2.0 * eps)
        fpb = ((np.sin(tb_e[1]) - Delta[1] / w_ep[1]) - (np.sin(tb_e[0]) - Delta[1] / w_ep[0])) / (2.0 * eps)
        Sa = Delta[0] * L_T + h * np.sum(np.sin(ta) - Delta[0] / wn) + Ia + (h**2 / 24.0) * fpa
        Sb = Delta[1] * L_T + h * np.sum(np.sin(tb) - Delta[1] / wn) + Ib + (h**2 / 24.0) * fpb
        return Delta - lam @ np.array([Sa, Sb])

    if not check_branches:
        if init_Delta is None:
            Gsum = Gab + Gba
            L0 = max(L_T - (digamma(0.5 + Gm / (2.0 * np.pi * T)) - digamma(0.5)), 0.0)
            L1 = max(L_T - (digamma(0.5 + (Gsum + Gm) / (2.0 * np.pi * T)) - digamma(0.5)), 0.0)
            M = np.array([[w1 * L0 + w2 * L1, w2 * (L0 - L1)], [w1 * (L0 - L1), w2 * L0 + w1 * L1]])
            evals, evecs = np.linalg.eig(lam @ M)
            vec = np.real(evecs[:, np.argmax(np.real(evals))])
            vec /= max(np.max(np.abs(vec)), 1e-12)
            if vec[0] < 0:
                vec = -vec
            init_Delta = 1.5 * Tc0 * vec
        Delta = None
        for sc in [1.0, 0.3, 0.08, 2.0, 0.02]:
            sol = root(residual, sc * np.array(init_Delta, dtype=float), method='hybr', tol=tol)
            if np.linalg.norm(sol.x) > 1e-6 * T and np.linalg.norm(residual(sol.x)) < 1e-8:
                Delta = sol.x
                break
        if Delta is None:
            sol = root(residual, np.array(init_Delta, dtype=float), method='lm', tol=tol)
            Delta = sol.x
        if Delta[0] < 0:
            Delta = -Delta
        assert np.linalg.norm(residual(Delta)) < 1e-7
        ta, tb = solve_theta_exact_matsubara(wn, Delta[0], Delta[1], Gab, Gba, eta_T, Gm=Gm)
        return Delta, wn, ta, tb

    # Multi-branch global minimum search (when lam has two positive eigenvalues)
    guesses = []
    if init_Delta is not None:
        guesses.append(np.array(init_Delta, dtype=float))
        guesses.append(np.array([init_Delta[0], -init_Delta[1]], dtype=float))
    else:
        guesses.extend([
            np.array([1.5, -0.7]) * Tc0,
            np.array([1.5, +0.7]) * Tc0,
        ])
    cands = []
    for g in guesses:
        sol = root(residual, g, method='hybr', tol=tol)
        x = sol.x
        if np.linalg.norm(x) > 1e-6 * T and np.linalg.norm(residual(x)) < 1e-8:
            if x[0] < 0:
                x = -x
            if not any(np.linalg.norm(x - c[0]) < 1e-4 * max(1.0, np.linalg.norm(x)) for c in cands):
                ta, tb = solve_theta_exact_matsubara(wn, x[0], x[1], Gab, Gba, eta_T, Gm=Gm)
                om = eval_dOm_for_Delta(x, wn, ta, tb, w1, w2, Gab, Gba, eta_T, T, Gm=Gm)
                cands.append((x, om, ta, tb))
    if not cands:
        Gsum = Gab + Gba
        L0 = max(L_T - (digamma(0.5 + Gm / (2.0 * np.pi * T)) - digamma(0.5)), 0.0)
        L1 = max(L_T - (digamma(0.5 + (Gsum + Gm) / (2.0 * np.pi * T)) - digamma(0.5)), 0.0)
        M = np.array([[w1 * L0 + w2 * L1, w2 * (L0 - L1)], [w1 * (L0 - L1), w2 * L0 + w1 * L1]])
        ev, evec = np.linalg.eig(lam @ M)
        v = np.real(evec[:, np.argmax(np.real(ev))])
        v /= max(np.max(np.abs(v)), 1e-12)
        if v[0] < 0:
            v = -v
        for sc in [1.5, 0.3, 0.05]:
            sol = root(residual, sc * Tc0 * v, method='hybr', tol=tol)
            x = sol.x
            if np.linalg.norm(x) > 1e-6 * T and np.linalg.norm(residual(x)) < 1e-8:
                if x[0] < 0:
                    x = -x
                ta, tb = solve_theta_exact_matsubara(wn, x[0], x[1], Gab, Gba, eta_T, Gm=Gm)
                om = eval_dOm_for_Delta(x, wn, ta, tb, w1, w2, Gab, Gba, eta_T, T, Gm=Gm)
                cands.append((x, om, ta, tb))
                break
    assert len(cands) > 0, f"Gap solver failed at T={T}"
    cands.sort(key=lambda c: c[1])
    return cands[0][0], wn, cands[0][2], cands[0][3]

def dOm_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=0.0, init_Delta=None):
    w1, w2 = Na / (Na + Nb), Nb / (Na + Nb)
    D, wn, ta, tb = solve_gap_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=Gm, init_Delta=init_Delta, n_min=200)
    dOm = eval_dOm_for_Delta(D, wn, ta, tb, w1, w2, Gab, Gba, eta_T, T, Gm=Gm)
    return dOm, D

def Ce_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Tc, Gm=0.0, init_Delta=None):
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
    def eval_ab(w_arr, t1, t2):
        ca, sa = np.cos(t1), np.sin(t1)
        cb, sb = np.cos(t2), np.sin(t2)
        cd = np.cos(t1 - t2)
        fac = (1.0 + eta_T) / (1.0 + eta_T * cd)
        ra = ca * w_arr + sa * Da + 0.5 * Gm * (ca**2 - sa**2) + (Gia + Gab * cd) * fac
        rb = cb * w_arr + sb * Db + 0.5 * Gm * (cb**2 - sb**2) + (Gib + Gba * cd) * fac
        return (sa**2) / ra, (sb**2) / rb
    fa, fb = eval_ab(wn, ta, tb)
    h = 2.0 * np.pi * T
    W = h * len(wn)
    Gscale = max(W, max(Gia, Gib) + Gab + Gba + Gm + 1.0)
    w_gl = W + Gscale * (1.0 / U24 - 1.0)
    jac = Gscale / (U24**2)
    eps = 1e-4 * W
    w_ep = np.array([W - eps, W + eps])
    w_tail = np.concatenate([w_gl, w_ep])
    ta_t, tb_t = solve_theta_exact_matsubara(w_tail, Da, Db, Gab, Gba, eta_T, Gm=Gm)
    ft_a, ft_b = eval_ab(w_tail, ta_t, tb_t)
    Ia = 0.5 * np.sum(WG24 * ft_a[:-2] * jac)
    Ib = 0.5 * np.sum(WG24 * ft_b[:-2] * jac)
    fpa = (ft_a[-1] - ft_a[-2]) / (2.0 * eps)
    fpb = (ft_b[-1] - ft_b[-2]) / (2.0 * eps)
    rho_a = h * np.sum(fa) + Ia + (h**2 / 24.0) * fpa
    rho_b = h * np.sum(fb) + Ib + (h**2 / 24.0) * fpb
    return weights[0] * rho_a + weights[1] * rho_b, rho_a, rho_b

def eval_observables(lam, Na, Nb, Gia, Gib, Gab, Gba, eta_T, Tc, Gm=0.0, weights=(0.5, 0.5), do_dos=True, fast=False):
    w1, w2 = Na / (Na + Nb), Nb / (Na + Nb)
    two_pos = (np.min(np.real(np.linalg.eigvals(lam))) > 0.01)
    if fast:
        T_fracs = np.array([0.04, 0.08, 0.11, 0.15, 0.20, 0.25])
        i25_end, i20_end = 6, 5
        n_min_use = 48
        n_cap_use = 64
        tol_use = 1e-10
    else:
        T_fracs = np.array([0.04, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20, 0.25, 0.30, 0.50])
        i25_end, i20_end = 8, 7
        n_min_use = 160
        n_cap_use = 240
        tol_use = 1e-13
    rhos = np.zeros(len(T_fracs))
    D_prev = None
    D_low = None
    phys_sgn = '?'
    for i, tf in enumerate(T_fracs):
        T = tf * Tc
        D, wn, ta, tb = solve_gap_exact_em(lam, Na, Nb, Gab, Gba, eta_T, T, Gm=Gm,
                                           init_Delta=D_prev, n_min=n_min_use, n_cap=n_cap_use,
                                           check_branches=(two_pos and i == 0), tol=tol_use)
        D_prev = D
        if i == 0:
            D_low = D
            phys_sgn = '+' if np.sin(ta[0]) * np.sin(tb[0]) > 0 else '-'
        rhos[i], _, _ = calc_rho_s_exact_em(wn, ta, tb, D[0], D[1], Gia, Gib, Gab, Gba, eta_T, T, Gm=Gm, weights=weights)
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
                Eg=Eg, N1_0=N1_0, N2_0=N2_0, Ce08_dos=ce08_dos, Dlow=D_low, psgn=phys_sgn)

# 3.1 Clean/Dirty BCS & Abrikosov-Gor'kov Benchmarks
lam_1b = np.array([[lam_max, 0.0], [0.0, 0.0]])
obs_1b_clean = eval_observables(lam_1b, 1.0, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, weights=(1.0, 0.0), do_dos=False)
obs_1b_dirty = eval_observables(lam_1b, 1.0, 0.01, 200.0, 200.0, 0.0, 0.0, 0.0, 1.0, weights=(1.0, 0.0), do_dos=False)
wn_chk = np.pi * 0.10 * (2 * np.arange(1200) + 1)
r_d010, _, _ = calc_rho_s_exact_em(wn_chk, np.arctan2(1.763877, wn_chk), np.zeros_like(wn_chk), 1.763877, 0.0, 200.0, 0.0, 0.0, 0.0, 0.0, 0.10, weights=(1.0, 0.0))
wn_chk0 = np.pi * 0.04 * (2 * np.arange(3000) + 1)
r_d004, _, _ = calc_rho_s_exact_em(wn_chk0, np.arctan2(1.763877, wn_chk0), np.zeros_like(wn_chk0), 1.763877, 0.0, 200.0, 0.0, 0.0, 0.0, 0.0, 0.04, weights=(1.0, 0.0))
err_dirty_tanh = abs(r_d010 / r_d004 - np.tanh(1.763877 / 0.20))

ce_bcs_jump, _ = Ce_exact_em(lam_1b, 1.0, 0.0, 0.0, 0.0, 0.0, 0.999, 1.0)
ce_bcs_015_mat, D_bcs_015 = Ce_exact_em(lam_1b, 1.0, 0.0, 0.0, 0.0, 0.0, 0.15, 1.0)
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
r_ref = 0.375
lam_k0 = build_lam(w1_ref, w2_ref, -r_ref, 0.0)
for Gsum in [0.0, 0.20, 0.40, 0.65, 0.75, 0.85, 1.00, 1.20]:
    tc = solve_Tc(lam_k0, w1_ref, w2_ref, Gsum * w2_ref, Gsum * w1_ref)
    D, wn, ta, tb = solve_gap_exact_em(lam_k0, w1_ref, w2_ref, Gsum * w2_ref, Gsum * w1_ref, 0.0, 0.04 * tc)
    c1, c2 = exact_zero_energy_dos(D[0], D[1], Gsum * w2_ref, Gsum * w1_ref, 0.0)
    G_low = (Gsum * w1_ref / abs(D[1]) + Gsum * w2_ref / abs(D[0])) if D[0] * D[1] < 0 else 0.0
    G_high = (Gsum * w1_ref / abs(D[1]) - Gsum * w2_ref / abs(D[0])) if D[0] * D[1] < 0 else 2.0
    in_window = (G_low > 1.0) and (G_high < 1.0)
    assert (c2 > 0.01) == in_window
    print(f"    G={Gsum:4.2f}, Tc={tc:.3f}: G_low={G_low:.3f}, G_high={G_high:.3f} | N1(0)={c1:.3f}, N2(0)={c2:.3f} [{'GAPLESS' if in_window else 'gapped'}]")

# 3.4 Exact Reproduction of Reviewer Round-2 Test Point (w1=0.65, |r|=0.375, ratio=0.80, f_m=0)
print("\n  [Reviewer Test Point Verification] s_pm at w1=0.65, rD=-0.375, <lam>/lam_max=0.80, f_m=0:")
lam_rev = build_lam(w1_ref, w2_ref, -r_ref, 0.80 * lam_max)
rev_ns = []
for tc_tgt in [0.90, 0.785, 0.73, 0.55, 0.45]:
    S_r = find_S_for_Tc(lam_rev, w1_ref, w2_ref, 0.0, tc_tgt)
    obs_r = eval_observables(lam_rev, w1_ref, w2_ref, 3.0*S_r, 3.0*S_r, S_r*w2_ref, S_r*w1_ref, 0.0, tc_tgt, Gm=0.0, weights=(0.5, 0.5), do_dos=True, fast=False)
    if tc_tgt in [0.90, 0.73, 0.55, 0.45]:
        rev_ns.append(obs_r['n25'])
    print(f"    Tc={tc_tgt:.3f}, S={S_r:.3f}, sgn={obs_r['psgn']}, D=({obs_r['Dlow'][0]:+.3f},{obs_r['Dlow'][1]:+.3f}): n25={obs_r['n25']:5.2f}, Df20/Tc={obs_r['Df20']:.3f}, r50={obs_r['r50']:.3f}, Ce08={obs_r['Ce08_dos']:.4f}")
assert abs(rev_ns[0] - 5.08) < 0.05 and abs(rev_ns[1] - 3.35) < 0.05 and abs(rev_ns[2] - 8.10) < 0.05 and abs(rev_ns[3] - 11.46) < 0.08
S_rev90 = find_S_for_Tc(lam_rev, w1_ref, w2_ref, 0.0, 0.90)
ce_rev = []
D_pr_rev = None
for tf in [0.08, 0.10, 0.20]:
    c_v, D_pr_rev = Ce_exact_em(lam_rev, w1_ref, w2_ref, S_rev90*w2_ref, S_rev90*w1_ref, 0.0, tf*0.90, 0.90, Gm=0.0, init_Delta=D_pr_rev)
    ce_rev.append(c_v)
assert abs(ce_rev[0] - 0.015) < 0.002 and abs(ce_rev[1] - 0.048) < 0.002 and abs(ce_rev[2] - 0.356) < 0.005
print(f"    Pristine (Tc=0.90) exact Ce/(gT) at (0.08, 0.10, 0.20) Tc = ({ce_rev[0]:.3f}, {ce_rev[1]:.3f}, {ce_rev[2]:.3f}) [matches reviewer's (0.015, 0.048, 0.36)]")

# 3.5 Theorem 4B — Symmetric 576 vs 576 Kittaka-Box Scan of Isotropic Two-Band s_pm and s_++
#     across IDENTICAL <lam>/lam_max in [-0.50..0.90] and f_m in [0..1]
print("\n  [Theorem 4B] Symmetric 576 vs 576 Kittaka-Box Scan (w1 in [0.55..0.85], |rD| in [0.30..0.45]):")
print("    IDENTICAL <lam>/lam_max in {-0.50, 0.00, 0.50, 0.70, 0.75, 0.80, 0.85, 0.90} and f_m in {0, 0.123, 0.18, 0.30, 0.60, 1.0}")

ratios_all = [-0.50, 0.00, 0.50, 0.70, 0.75, 0.80, 0.85, 0.90]
fm_grid = [0.0, 0.123, 0.18, 0.30, 0.60, 1.0]
doses_disc = [0.90, 0.73, 0.55, 0.45]

spm_tot_reach = spm_tot_disc = spm_tot_stay = spm_tot_flip = spm_tot_cont = 0
spm_le070_disc = 0
best_stay_spm = (0.0, None)
spp_tot_reach = spp_tot_disc = 0

for sym, sgn in [("s_pm", -1.0), ("s_++", +1.0)]:
    print(f"    --- {sym} ---")
    for ratio in ratios_all:
        n_reach = n_disc = n_stay = n_flip = n_cont = 0
        max_stay_r = 0.0
        best_disc_r = (0.0, None)
        for w1_s in [0.55, 0.65, 0.75, 0.85]:
            w2_s = 1.0 - w1_s
            for rD_abs in [0.30, 0.375, 0.45]:
                lam_s = build_lam(w1_s, w2_s, sgn * rD_abs, ratio * lam_max)
                tc_inf = np.exp(1.0 / lam_max - 1.0 / (ratio * lam_max)) if ratio > 0 else 0.0
                for f_m in fm_grid:
                    if f_m == 0.0 and tc_inf > 0.45:
                        continue
                    Ss = [find_S_for_Tc(lam_s, w1_s, w2_s, f_m, tc) for tc in doses_disc]
                    if any(s is None for s in Ss):
                        continue
                    n_reach += 1
                    ns_l, ps_l = [], []
                    for tc_t, S_t in zip(doses_disc, Ss):
                        Gi, Gm = (1.0 - f_m) * S_t, f_m * S_t
                        obs = eval_observables(lam_s, w1_s, w2_s, 3.0*S_t, 3.0*S_t, Gi*w2_s, Gi*w1_s, 0.0, tc_t, Gm=Gm, weights=(0.5, 0.5), do_dos=False, fast=True)
                        ns_l.append(obs['n25']); ps_l.append(obs['psgn'])
                    min_n = min(ns_l); pstr = "".join(ps_l)
                    if min_n > best_disc_r[0]:
                        best_disc_r = (min_n, (w1_s, rD_abs, f_m, pstr))
                    if sym == "s_pm" and pstr == "----":
                        if min_n > max_stay_r:
                            max_stay_r = min_n
                        if min_n > best_stay_spm[0]:
                            best_stay_spm = (min_n, (ratio, w1_s, rD_abs, f_m))
                    if min_n >= 3.1:
                        n_disc += 1
                        if sym == "s_pm":
                            if pstr == "----":
                                n_stay += 1
                            else:
                                n_flip += 1
                            # Coarse-to-fine continuous check on [0.45, 0.90] (0.005 resolution across flip & min)
                            min_c = min_n
                            tc_mc = doses_disc[int(np.argmin(ns_l))]
                            prev_tc_c, prev_ps_c = 0.90, ps_l[0]
                            flip_center = None
                            for tc_c in np.linspace(0.88, 0.48, 11):
                                Sc = find_S_for_Tc(lam_s, w1_s, w2_s, f_m, tc_c)
                                Gi_c, Gm_c = (1.0 - f_m) * Sc, f_m * Sc
                                obs_c = eval_observables(lam_s, w1_s, w2_s, 3.0*Sc, 3.0*Sc, Gi_c*w2_s, Gi_c*w1_s, 0.0, tc_c, Gm=Gm_c, weights=(0.5, 0.5), do_dos=False, fast=True)
                                if prev_ps_c == '-' and obs_c['psgn'] == '+' and flip_center is None:
                                    flip_center = 0.5 * (prev_tc_c + tc_c)
                                prev_tc_c, prev_ps_c = tc_c, obs_c['psgn']
                                if obs_c['n25'] < min_c:
                                    min_c = obs_c['n25']; tc_mc = tc_c
                                if min_c < 3.1:
                                    break
                            if min_c >= 3.1:
                                ctr = flip_center if flip_center is not None else tc_mc
                                lo_z, hi_z = max(0.46, ctr - 0.04), min(0.89, ctr + 0.04)
                                for tc_c in np.linspace(hi_z, lo_z, 17):
                                    Sc = find_S_for_Tc(lam_s, w1_s, w2_s, f_m, tc_c)
                                    Gi_c, Gm_c = (1.0 - f_m) * Sc, f_m * Sc
                                    obs_c = eval_observables(lam_s, w1_s, w2_s, 3.0*Sc, 3.0*Sc, Gi_c*w2_s, Gi_c*w1_s, 0.0, tc_c, Gm=Gm_c, weights=(0.5, 0.5), do_dos=False, fast=True)
                                    if obs_c['n25'] < min_c:
                                        min_c = obs_c['n25']
                                    if min_c < 3.1:
                                        break
                            if min_c >= 3.1:
                                n_cont += 1
        if sym == "s_pm":
            spm_tot_reach += n_reach; spm_tot_disc += n_disc; spm_tot_stay += n_stay
            spm_tot_flip += n_flip; spm_tot_cont += n_cont
            if ratio <= 0.70:
                spm_le070_disc += n_disc
            print(f"      ratio={ratio:+.2f}: reach={n_reach:2d}/72 | pass_disc={n_disc:2d} (stay_s+-={n_stay}, flip_to_s++={n_flip:2d}) | pass_cont={n_cont:2d} | max_stay={max_stay_r:.3f} | max_disc={best_disc_r[0]:.2f} {best_disc_r[1]}")
        else:
            spp_tot_reach += n_reach; spp_tot_disc += n_disc
            print(f"      ratio={ratio:+.2f}: reach={n_reach:2d}/72 | pass_disc={n_disc:2d} | max_disc={best_disc_r[0]:.2f} {best_disc_r[1]}")

assert spm_tot_reach == 552 and spp_tot_reach == 552
assert spm_le070_disc == 0 and spm_tot_stay == 0 and spm_tot_disc == spm_tot_flip and spm_tot_disc > 0 and spm_tot_cont > 0
print(f"    SUMMARY s_pm: {spm_tot_disc}/{spm_tot_reach} pass discrete doses (0/288 for ratio<=0.70; 0/552 stay s_pm; ALL {spm_tot_flip}/{spm_tot_disc} flip s_pm->s_++; {spm_tot_cont}/{spm_tot_reach} stay n>=3.1 continuously via 1st-order jump)")
print(f"    SUMMARY s_++: {spp_tot_disc}/{spp_tot_reach} pass discrete doses (all stay physically s_++)")
print(f"    Best stay_s_pm config: min_n={best_stay_spm[0]:.3f} at (ratio, w1, |rD|, f_m)={best_stay_spm[1]}")

# Sensitivity at best stay_s_pm config over w_rho1 in {0.2, 0.5, 0.8} and G_intra/S in {1, 3, 10}
r_b, w1_b, rD_b, fm_b = best_stay_spm[1]
lam_b = build_lam(w1_b, 1.0 - w1_b, -rD_b, r_b * lam_max)
max_sens_stay = 0.0
for wr1 in [0.2, 0.5, 0.8]:
    for gin_f in [1.0, 3.0, 10.0]:
        mn = 99.0
        for tc_t in doses_disc:
            S_t = find_S_for_Tc(lam_b, w1_b, 1.0 - w1_b, fm_b, tc_t)
            Gi, Gm = (1.0 - fm_b) * S_t, fm_b * S_t
            obs = eval_observables(lam_b, w1_b, 1.0 - w1_b, gin_f*S_t, gin_f*S_t, Gi*(1.0 - w1_b), Gi*w1_b, 0.0, tc_t, Gm=Gm, weights=(wr1, 1.0 - wr1), do_dos=False, fast=False)
            mn = min(mn, obs['n25'])
        max_sens_stay = max(max_sens_stay, mn)
assert max_sens_stay < 3.1
print(f"    Sensitivity at best stay_s_pm over w_rho1 in {{0.2,0.5,0.8}} x G_intra/S in {{1,3,10}}: max min_n = {max_sens_stay:.3f} (< 3.1)")

# Zoom into real-gap first-order jump & complex s+is TRSB bridge (Stanev-Koshelev 1306.4268) at (w1=0.65, rD=-0.375, ratio=0.90, f_m=0.18)
print("\n    [Real-Gap First-Order Jump & Complex s+is TRSB Bridge] s_pm at w1=0.65, rD=-0.375, ratio=0.90, f_m=0.18:")
lam_spm_090 = build_lam(w1_ref, w2_ref, -r_ref, 0.90 * lam_max)
fo_ns = []
for tc_z in [0.8300, 0.8217, 0.8133, 0.8050]:
    S_z = find_S_for_Tc(lam_spm_090, w1_ref, w2_ref, 0.18, tc_z)
    Gi, Gm = 0.82 * S_z, 0.18 * S_z
    obs_z = eval_observables(lam_spm_090, w1_ref, w2_ref, 3.0*S_z, 3.0*S_z, Gi*w2_ref, Gi*w1_ref, 0.0, tc_z, Gm=Gm, weights=(0.5, 0.5), do_dos=True, fast=False)
    fo_ns.append((tc_z, obs_z['psgn'], obs_z['Dlow'], obs_z['n25'], obs_z['Ce08_dos']))
    print(f"      [Real] Tc={tc_z:.4f}, S={S_z:.4f}, sgn={obs_z['psgn']}: D=({obs_z['Dlow'][0]:+.3f},{obs_z['Dlow'][1]:+.3f}) | n25={obs_z['n25']:.2f} | Ce08={obs_z['Ce08_dos']:.4f}")
assert fo_ns[1][1] == '-' and fo_ns[2][1] == '+' and min(x[3] for x in fo_ns) > 4.2

# Full microscopic complex Usadel solver (Born limit) for s+is TRSB phase (Delta_1 real, Delta_2 = D2x + i*D2y)
def _solve_cplx_u(wn, D1x, D2x, D2y, Gab, Gba, Gm=0.0):
    det = (wn + Gab + Gm) * (wn + Gba + Gm) - Gab * Gba
    p1x = ((wn + Gba + Gm) * D1x + Gab * D2x) / det; p1y = (Gab * D2y) / det
    p2x = (Gba * D1x + (wn + Gab + Gm) * D2x) / det; p2y = ((wn + Gab + Gm) * D2y) / det
    N = len(wn)
    for _ in range(90):
        r1 = np.sqrt(1.0 + p1x**2 + p1y**2); r2 = np.sqrt(1.0 + p2x**2 + p2y**2)
        F1x = wn*p1x - D1x + Gm*p1x/r1 + Gab*(p1x - p2x)/r2
        F1y = wn*p1y       + Gm*p1y/r1 + Gab*(p1y - p2y)/r2
        F2x = wn*p2x - D2x + Gm*p2x/r2 + Gba*(p2x - p1x)/r1
        F2y = wn*p2y - D2y + Gm*p2y/r2 + Gba*(p2y - p1y)/r1
        tol_u = 1e-14 * (wn + abs(D1x) + np.hypot(D2x, D2y) + Gab + Gba + 1.0)
        if np.all(np.abs(F1x) < tol_u) and np.all(np.abs(F1y) < tol_u) and np.all(np.abs(F2x) < tol_u) and np.all(np.abs(F2y) < tol_u):
            break
        J = np.zeros((N, 4, 4))
        ir1, ir2 = 1.0 / (r1**3), 1.0 / (r2**3)
        J[:, 0, 0] = wn + Gm*(1.0 + p1y**2)*ir1 + Gab/r2; J[:, 0, 1] = -Gm*p1x*p1y*ir1
        J[:, 1, 0] = -Gm*p1x*p1y*ir1;                     J[:, 1, 1] = wn + Gm*(1.0 + p1x**2)*ir1 + Gab/r2
        J[:, 0, 2] = Gab*(-1.0/r2 - (p1x - p2x)*p2x*ir2); J[:, 0, 3] = Gab*(-(p1x - p2x)*p2y*ir2)
        J[:, 1, 2] = Gab*(-(p1y - p2y)*p2x*ir2);          J[:, 1, 3] = Gab*(-1.0/r2 - (p1y - p2y)*p2y*ir2)
        J[:, 2, 0] = Gba*(-1.0/r1 - (p2x - p1x)*p1x*ir1); J[:, 2, 1] = Gba*(-(p2x - p1x)*p1y*ir1)
        J[:, 3, 0] = Gba*(-(p2y - p1y)*p1x*ir1);          J[:, 3, 1] = Gba*(-1.0/r1 - (p2y - p1y)*p1y*ir1)
        J[:, 2, 2] = wn + Gm*(1.0 + p2y**2)*ir2 + Gba/r1; J[:, 2, 3] = -Gm*p2x*p2y*ir2
        J[:, 3, 2] = -Gm*p2x*p2y*ir2;                     J[:, 3, 3] = wn + Gm*(1.0 + p2x**2)*ir2 + Gba/r1
        dp = np.linalg.solve(J, np.stack([F1x, F1y, F2x, F2y], axis=-1)[..., None])[..., 0]
        step = np.max(np.abs(dp), axis=-1)
        sc = np.minimum(1.0, 2.0 * np.maximum(1.0, np.maximum(np.hypot(p1x, p1y), np.hypot(p2x, p2y))) / np.maximum(step, 1e-12))
        p1x -= sc*dp[:, 0]; p1y -= sc*dp[:, 1]; p2x -= sc*dp[:, 2]; p2y -= sc*dp[:, 3]
    r1 = np.sqrt(1.0 + p1x**2 + p1y**2); r2 = np.sqrt(1.0 + p2x**2 + p2y**2)
    return p1x/r1, p1y/r1, 1.0/r1, p2x/r2, p2y/r2, 1.0/r2

def _eval_cplx_dOm_res(D3, lam, w1, w2, Gab, Gba, T, Gm=0.0, n_m=120):
    D1x, D2x, D2y = D3
    Vmat = np.array([[lam[0, 0]/w1, lam[0, 1]/w2], [lam[1, 0]/w1, lam[1, 1]/w2]])
    Vinv = np.linalg.inv(Vmat)
    h = 2.0 * np.pi * T; wn = np.pi * T * (2 * np.arange(n_m) + 1); W = h * n_m
    L_T = L00 + np.log(Tc0 / T)
    Gscale = max(W, Gab + Gba + Gm + 1.0); w_gl = W + Gscale * (1.0 / U24 - 1.0); jac = Gscale / (U24**2)
    eps = 1e-4 * W; w_ep = np.array([W - eps, W + eps])
    w_all = np.concatenate([wn, w_gl, w_ep])
    f1x, f1y, g1, f2x, f2y, g2 = _solve_cplx_u(w_all, D1x, D2x, D2y, Gab, Gba, Gm=Gm)
    omc1 = (f1x**2 + f1y**2) / (1.0 + g1); omc2 = (f2x**2 + f2y**2) / (1.0 + g2)
    u12 = f1x*f2x + f1y*f2y + g1*g2
    ft = (2.0*w1*w_all*omc1 - 2.0*w1*D1x*f1x + w1*(D1x**2)/w_all
        + 2.0*w2*w_all*omc2 - 2.0*w2*(D2x*f2x + D2y*f2y) + w2*(D2x**2 + D2y**2)/w_all
        + w1*Gm*(f1x**2 + f1y**2) + w2*Gm*(f2x**2 + f2y**2) + 2.0*w1*Gab*(1.0 - u12))
    ms = h*np.sum(ft[:n_m]) + 0.5*np.sum(WG24*ft[n_m:n_m+24]*jac) + (h**2/24.0)*(ft[-1] - ft[-2])/(2.0*eps)
    qt = (Vinv[0, 0]*D1x**2 + Vinv[1, 1]*(D2x**2 + D2y**2) + 2.0*Vinv[0, 1]*D1x*D2x
          - (w1*D1x**2 + w2*(D2x**2 + D2y**2))*L_T)
    def _Sc(fa, Dv):
        return Dv*L_T + h*np.sum(fa[:n_m] - Dv/wn) + 0.5*np.sum(WG24*(fa[n_m:n_m+24] - Dv/w_gl)*jac) + (h**2/24.0)*((fa[-1] - Dv/w_ep[1]) - (fa[-2] - Dv/w_ep[0]))/(2.0*eps)
    S1x, S1y, S2x, S2y = _Sc(f1x, D1x), _Sc(f1y, 0.0), _Sc(f2x, D2x), _Sc(f2y, D2y)
    r4 = np.array([D1x - (lam[0, 0]*S1x + lam[0, 1]*S2x), -(lam[0, 0]*S1y + lam[0, 1]*S2y),
                   D2x - (lam[1, 0]*S1x + lam[1, 1]*S2x), D2y - (lam[1, 0]*S1y + lam[1, 1]*S2y)])
    return qt + ms, r4, Vinv

def _calc_rho_cplx(D3, Gia, Gib, Gab, Gba, T, Gm=0.0, n_m=120):
    D1x, D2x, D2y = D3
    h = 2.0 * np.pi * T; wn = np.pi * T * (2 * np.arange(n_m) + 1); W = h * n_m
    Gscale = max(W, max(Gia, Gib) + Gab + Gba + Gm + 1.0); w_gl = W + Gscale * (1.0 / U24 - 1.0); jac = Gscale / (U24**2)
    eps = 1e-4 * W; w_ep = np.array([W - eps, W + eps])
    w_all = np.concatenate([wn, w_gl, w_ep])
    f1x, f1y, g1, f2x, f2y, g2 = _solve_cplx_u(w_all, D1x, D2x, D2y, Gab, Gba, Gm=Gm)
    f1sq = f1x**2 + f1y**2; f2sq = f2x**2 + f2y**2; u12 = f1x*f2x + f1y*f2y + g1*g2
    fa = f1sq / (g1*w_all + D1x*f1x + 0.5*Gm*(g1**2 - f1sq) + Gia + Gab*u12)
    fb = f2sq / (g2*w_all + D2x*f2x + D2y*f2y + 0.5*Gm*(g2**2 - f2sq) + Gib + Gba*u12)
    ra = h*np.sum(fa[:n_m]) + 0.5*np.sum(WG24*fa[n_m:n_m+24]*jac) + (h**2/24.0)*(fa[-1] - fa[-2])/(2.0*eps)
    rb = h*np.sum(fb[:n_m]) + 0.5*np.sum(WG24*fb[n_m:n_m+24]*jac) + (h**2/24.0)*(fb[-1] - fb[-2])/(2.0*eps)
    return 0.5 * (ra + rb)

def _solve_cplx_ground(lam, w1, w2, Gab, Gba, T, Gm=0.0, n_m=64, init_v=None):
    def res3(v):
        _, r4, Vinv = _eval_cplx_dOm_res(v, lam, w1, w2, Gab, Gba, T, Gm=Gm, n_m=n_m)
        gx = Vinv @ np.array([r4[0], r4[2]]); gy = Vinv @ np.array([r4[1], r4[3]])
        return np.array([gx[0], gx[1], gy[1]])
    if init_v is not None:
        guesses = [init_v]
        if abs(init_v[2]) > 1e-4:
            guesses.extend([[init_v[0], -abs(init_v[1]) - 0.2, 0.0], [init_v[0], +0.45, 0.0]])
    else:
        guesses = [[1.55, -0.7, 0.0], [1.45, +0.45, 0.0], [1.5, -0.2, 0.45]]
    best = None
    for gi in guesses:
        sol = root(res3, np.array(gi, float), method='hybr', tol=1e-11)
        v = sol.x
        if v[0] > 1e-4:
            if v[2] < 0: v[2] = -v[2]
            om, r4, _ = _eval_cplx_dOm_res(v, lam, w1, w2, Gab, Gba, T, Gm=Gm, n_m=n_m)
            if np.linalg.norm(r4) < 1e-8 and (best is None or om < best[1]):
                best = (v, om)
    return best

# Verify off-shell free-energy gradient vs gap equation & on-shell identity
S_chk = find_S_for_Tc(lam_spm_090, w1_ref, w2_ref, 0.18, 0.8180)
Gi_c, Gm_c = 0.82 * S_chk, 0.18 * S_chk; T_chk = 0.04 * 0.8180
D_probe = np.array([1.3, -0.5, 0.0])
eps_g = 1e-3; g_fd = np.zeros(2)
for k_i in range(2):
    d2p, d1p, d1m, d2m = D_probe.copy(), D_probe.copy(), D_probe.copy(), D_probe.copy()
    d2p[k_i] += 2*eps_g; d1p[k_i] += eps_g; d1m[k_i] -= eps_g; d2m[k_i] -= 2*eps_g
    g_fd[k_i] = (-_eval_cplx_dOm_res(d2p, lam_spm_090, w1_ref, w2_ref, Gi_c*w2_ref, Gi_c*w1_ref, T_chk, Gm=Gm_c, n_m=240)[0]
                 +8*_eval_cplx_dOm_res(d1p, lam_spm_090, w1_ref, w2_ref, Gi_c*w2_ref, Gi_c*w1_ref, T_chk, Gm=Gm_c, n_m=240)[0]
                 -8*_eval_cplx_dOm_res(d1m, lam_spm_090, w1_ref, w2_ref, Gi_c*w2_ref, Gi_c*w1_ref, T_chk, Gm=Gm_c, n_m=240)[0]
                 +_eval_cplx_dOm_res(d2m, lam_spm_090, w1_ref, w2_ref, Gi_c*w2_ref, Gi_c*w1_ref, T_chk, Gm=Gm_c, n_m=240)[0]) / (12*eps_g)
_, r4_p, Vinv_p = _eval_cplx_dOm_res(D_probe, lam_spm_090, w1_ref, w2_ref, Gi_c*w2_ref, Gi_c*w1_ref, T_chk, Gm=Gm_c, n_m=240)
grad_err = float(np.max(np.abs(g_fd - 2.0 * (Vinv_p @ np.array([r4_p[0], r4_p[2]])))))
assert grad_err < 1e-9
print(f"      [Off-shell dOm gradient check] max|grad_FD - 2*V^-1*(Delta - lam*S)| = {grad_err:.2e}")

T_fr_c = np.array([0.04, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20, 0.25])
sis_ns = []
for tc_z in [0.8200, 0.8180, 0.8170, 0.8140]:
    S_z = find_S_for_Tc(lam_spm_090, w1_ref, w2_ref, 0.18, tc_z)
    Gi, Gm = 0.82 * S_z, 0.18 * S_z; Gab_z, Gba_z = Gi*w2_ref, Gi*w1_ref
    rhos_c = []; v0_c = None; om0_c = 0.0; v_prev_c = None
    for j_t, tf_c in enumerate(T_fr_c):
        vt, omt = _solve_cplx_ground(lam_spm_090, w1_ref, w2_ref, Gab_z, Gba_z, tf_c*tc_z, Gm=Gm, n_m=64, init_v=v_prev_c)
        v_prev_c = vt
        if j_t == 0: v0_c, om0_c = vt, omt
        rhos_c.append(_calc_rho_cplx(vt, 3.0*S_z, 3.0*S_z, Gab_z, Gba_z, tf_c*tc_z, Gm=Gm, n_m=64))
    rhos_c = np.array(rhos_c); dlam_c = (rhos_c / rhos_c[0])**(-0.5) - 1.0
    n25_c = float(np.polyfit(np.log(T_fr_c[1:]), np.log(dlam_c[1:]), 1)[0])
    phi_c = float(np.rad2deg(np.arctan2(v0_c[2], v0_c[1])))
    D_r, wn_r, ta_r, tb_r = solve_gap_exact_em(lam_spm_090, w1_ref, w2_ref, Gab_z, Gba_z, 0.0, 0.04*tc_z, Gm=Gm, n_min=64, n_cap=64, check_branches=True)
    om_r = eval_dOm_for_Delta(D_r, wn_r, ta_r, tb_r, w1_ref, w2_ref, Gab_z, Gba_z, 0.0, 0.04*tc_z, Gm=Gm)
    sis_ns.append((tc_z, phi_c, n25_c, om0_c - om_r))
    print(f"      [Complex s+is] Tc={tc_z:.4f}: D1={v0_c[0]:.3f}, D2=({v0_c[1]:+.3f},{v0_c[2]:+.3f}) phi={phi_c:5.1f} deg | dOm_c-dOm_r={om0_c-om_r:+.2e} | n25={n25_c:.2f}")
assert 10.0 < sis_ns[1][1] < 170.0 and sis_ns[1][3] < -5e-5 and min(x[2] for x in sis_ns) > 4.2

# Also verify reviewer point (ratio=0.80, f_m=0) at Tc=0.785 still dips sharply (< 3.1) in complex s+is!
S_r785 = find_S_for_Tc(lam_rev, w1_ref, w2_ref, 0.0, 0.785)
rhos_r8 = []; v0_r8 = None; v_prev_r8 = None
for j_t, tf_c in enumerate(T_fr_c):
    vt, _ = _solve_cplx_ground(lam_rev, w1_ref, w2_ref, S_r785*w2_ref, S_r785*w1_ref, tf_c*0.785, Gm=0.0, n_m=64, init_v=v_prev_r8)
    v_prev_r8 = vt
    if j_t == 0: v0_r8 = vt
    rhos_r8.append(_calc_rho_cplx(vt, 3.0*S_r785, 3.0*S_r785, S_r785*w2_ref, S_r785*w1_ref, tf_c*0.785, Gm=0.0, n_m=64))
rhos_r8 = np.array(rhos_r8); dlam_r8 = (rhos_r8 / rhos_r8[0])**(-0.5) - 1.0
n25_r8_c = float(np.polyfit(np.log(T_fr_c[1:]), np.log(dlam_r8[1:]), 1)[0])
phi_r8 = float(np.rad2deg(np.arctan2(v0_r8[2], v0_r8[1])))
assert n25_r8_c < 1.0
print(f"      [Complex s+is at Reviewer point ratio=0.80, f_m=0, Tc=0.785]: D2=({v0_r8[1]:+.3f},{v0_r8[2]:+.3f}) phi={phi_r8:5.1f} deg | n25={n25_r8_c:.2f} (dip persists!)")

# Clean T->0 gap-ratio control test: fixing clean |Delta_2(0)/Delta_1(0)| = 0.375 for s_pm
print("\n    [Clean T->0 Gap-Ratio Control Test] s_pm at w1=0.65 fixing clean |D2(0)/D1(0)| = 0.375:")
for ratio in [0.00, 0.70, 0.80, 0.85, 0.90]:
    def gdiff(rD_tc):
        lm = build_lam(w1_ref, w2_ref, rD_tc, ratio * lam_max)
        D, _, _, _ = solve_gap_exact_em(lm, w1_ref, w2_ref, 0.0, 0.0, 0.0, 0.03, Gm=0.0, n_min=100)
        return (D[1] / D[0]) - (-r_ref)
    rD_star = brentq(gdiff, -0.45, -0.005, xtol=1e-4)
    lm = build_lam(w1_ref, w2_ref, rD_star, ratio * lam_max)
    fm_use = 0.0 if ratio <= 0.80 else 0.123
    ns_c, ps_c = [], []
    ce08_90 = np.nan
    for tc_t in doses_disc:
        S_t = find_S_for_Tc(lm, w1_ref, w2_ref, fm_use, tc_t)
        Gi, Gm = (1.0 - fm_use) * S_t, fm_use * S_t
        obs = eval_observables(lm, w1_ref, w2_ref, 3.0*S_t, 3.0*S_t, Gi*w2_ref, Gi*w1_ref, 0.0, tc_t, Gm=Gm, weights=(0.5, 0.5), do_dos=(tc_t == 0.90), fast=True)
        ns_c.append(obs['n25']); ps_c.append(obs['psgn'])
        if tc_t == 0.90:
            ce08_90 = obs['Ce08_dos']
    print(f"      ratio={ratio:.2f} (rD_Tc={rD_star:+.4f}, f_m={fm_use:.3f}) [{''.join(ps_c)}]: n=[{ns_c[0]:.2f},{ns_c[1]:.2f},{ns_c[2]:.2f},{ns_c[3]:.2f}] (min={min(ns_c):.2f}), Ce08(90)={ce08_90:.4f}")

# Monotonicity in eta_T > 0 at <lam>=0 & Band-Selective Magnetic Loophole Check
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
print(f"    Monotonicity in eta_T at <lam>=0 (0.0, 0.2, 0.4, 0.6): gapless doses out of 5 = {gapless_counts}")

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
print(f"    [Scope Boundary / Loophole] Band-selective s_pm (Gm1>0, Gm2=0, G_inter=0) at Tc=0.45: Gm1/D1={Gm1_45/abs(D_bs[0]):.2f} < 1, |D2|/Tc={abs(D_bs[1])/0.45:.3f}")

# 3.6 Result 4C — Analytical Nonmagnetic Bounds (s_++ vs s_pm), Symmetric Trajectories,
#     and Exact Pristine Specific Heat Comparison at Matched Coupling Ratios
print("\n  [Result 4C] Analytical Nonmagnetic Bounds, Symmetric Trajectories & Exact Specific Heat:")

avg_min_spp = 1.0 - w2_ref * (1.0 - r_ref)**2   # 0.8633 (all-attractive s_++, V22 >= 0)
avg_min_spm = 1.0 - w2_ref * (1.0 + r_ref)**2   # 0.3383 (intraband-attractive s_pm, V22 >= 0)
lam_spp_090 = build_lam(w1_ref, w2_ref, +r_ref, 0.90 * lam_max)
lam_spp_070 = build_lam(w1_ref, w2_ref, +r_ref, 0.70 * lam_max)
lam_spm_070 = build_lam(w1_ref, w2_ref, -r_ref, 0.70 * lam_max)
lam_spm_075 = build_lam(w1_ref, w2_ref, -r_ref, 0.75 * lam_max)
lam_spm_080 = build_lam(w1_ref, w2_ref, -r_ref, 0.80 * lam_max)
lam_spm_085 = build_lam(w1_ref, w2_ref, -r_ref, 0.85 * lam_max)
assert abs(build_lam(w1_ref, w2_ref, +r_ref, avg_min_spp * lam_max)[1, 1]) < 1e-12
assert abs(build_lam(w1_ref, w2_ref, -r_ref, avg_min_spm * lam_max)[1, 1]) < 1e-12
ratio_45_max = 1.0 / (1.0 - np.log(0.45) / L00)  # 0.8348 at wc/Tc0=50
print(f"    Exact V22 >= 0 analytical bounds at (w1=0.65, |rD|=0.375):")
print(f"      All-attractive s_++ (V11,V12,V22>=0):  <lam>/lam_max >= {avg_min_spp:.4f} -> Tc(inf)/Tc0 >= 0.4727..0.6100 (wc/Tc0=100..20) > 0.45")
print(f"      Intraband-attr s_pm (V11,V22>=0,V12<0): <lam>/lam_max >= {avg_min_spm:.4f} -> reaches Tc/Tc0=0.45 at f_m=0 up to ratio <= {ratio_45_max:.4f} (wc/Tc0=50)")

print("\n    Detailed Symmetric Irradiation Trajectories (w1=0.65, |rD|=0.375, G_intra=3*S):")
traj_cases = [
    ("Illustrative s_++ Fit A (all-attr, ratio=0.90, f_m=0.180)", lam_spp_090, 0.180),
    ("Illustrative s_++ Fit B (V22<0,    ratio=0.70, f_m=0.123)", lam_spp_070, 0.123),
    ("Purely nonmagnetic s_++ (V22<0,    ratio=0.70, f_m=0.000)", lam_spp_070, 0.000),
    ("Nonmagnetic s_pm->s_++  (Reviewer, ratio=0.80, f_m=0.000)", lam_spm_080, 0.000),
    ("Moderate-fm s_pm->s_++  (          ratio=0.85, f_m=0.123)", lam_spm_085, 0.123),
    ("First-order s_pm->s_++  (gapless-skip, 0.90,   f_m=0.180)", lam_spm_090, 0.180),
]
for label, lam_m, f_m in traj_cases:
    print(f"      {label}:")
    r0_prist = None
    for tc_tgt in [1.00, 0.90, 0.73, 0.55, 0.45]:
        S = 0.0 if tc_tgt == 1.0 else find_S_for_Tc(lam_m, w1_ref, w2_ref, f_m, tc_tgt)
        Gi, Gm = (1.0 - f_m) * S, f_m * S
        g_tr = 2.0 * (3.0 * S + 0.5 * Gi + Gm)
        obs = eval_observables(lam_m, w1_ref, w2_ref, 3.0*S, 3.0*S, Gi*w2_ref, Gi*w1_ref, 0.0, tc_tgt, Gm=Gm, weights=(0.5, 0.5), do_dos=True, fast=False)
        if tc_tgt == 0.90:
            r0_prist = obs['r0']
        lrat = np.sqrt(r0_prist / obs['r0']) if r0_prist is not None else 1.0
        print(f"        Tc={tc_tgt:.2f} [{obs['psgn']}], g={g_tr:5.1f}, Gm={Gm:.3f}: n25={obs['n25']:5.2f}, Df20/Tc={obs['Df20']:.3f}, Eg/Tc={obs['Eg']:.3f}, r50={obs['r50']:.3f}, l/l_p={lrat:.2f}, Ce08={obs['Ce08_dos']:.4f}")

print("\n    Full Pristine Specific Heat Profiles Ce(T)/(gamma_N T) at Matched Coupling Ratios (Tc/Tc0=0.90 vs Clean):")
T_prof = [0.06, 0.08, 0.10, 0.15, 0.20, 0.30, 0.50, 0.999]
ce_cases = [
    ("Clean two-gap ref (s++, 0.70)", lam_spp_070, 1.00, 0.000),
    ("Pristine s++ Fit A (0.90,.18)",  lam_spp_090, 0.90, 0.180),
    ("Pristine s++ Fit B (0.70,.123)", lam_spp_070, 0.90, 0.123),
    ("Pristine s++ nonmag (0.70,0)",   lam_spp_070, 0.90, 0.000),
    ("Pristine s+- (0.00, f_m=0)",     lam_k0,      0.90, 0.000),
    ("Pristine s+- (0.70, f_m=0)",     lam_spm_070, 0.90, 0.000),
    ("Pristine s+- (0.70, f_m=.123)",  lam_spm_070, 0.90, 0.123),
    ("Pristine s+- (0.75, f_m=0)",     lam_spm_075, 0.90, 0.000),
    ("Pristine s+- (0.80, f_m=0,Rev)", lam_spm_080, 0.90, 0.000),
    ("Pristine s+- (0.85, f_m=.123)",  lam_spm_085, 0.90, 0.123),
    ("Pristine s+- (0.90, f_m=.18)",   lam_spm_090, 0.90, 0.180),
]
print("      Model                          |" + "".join([f" {t:5.2f}" for t in T_prof[:-1]]) + "  dC/gTc | Mat-DOS@0.08")
ce_summary = {}
for name, lam_m, tc_tgt, f_m in ce_cases:
    S = 0.0 if tc_tgt == 1.0 else find_S_for_Tc(lam_m, w1_ref, w2_ref, f_m, tc_tgt)
    Gi, Gm = (1.0 - f_m) * S, f_m * S
    vals = []
    D_prev = None
    D_008 = None
    for tf in T_prof:
        ce, D_prev = Ce_exact_em(lam_m, w1_ref, w2_ref, Gi*w2_ref, Gi*w1_ref, 0.0, tf*tc_tgt, tc_tgt, Gm=Gm, init_Delta=D_prev)
        vals.append(ce)
        if abs(tf - 0.08) < 1e-9:
            D_008 = D_prev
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

assert 0.010 < ce_summary["Pristine s++ Fit B (0.70,.123)"][0] < 0.025
assert 0.010 < ce_summary["Pristine s+- (0.80, f_m=0,Rev)"][0] < 0.025
assert 0.015 < ce_summary["Pristine s+- (0.70, f_m=.123)"][0] < 0.030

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
print("\n" + "=" * 88)
print(f"ALL BASELINES, THEOREMS, BOUNDS, AND ASSERTIONS PASSED IN {elapsed:.1f}s (EXIT 0)")
print("=" * 88)
