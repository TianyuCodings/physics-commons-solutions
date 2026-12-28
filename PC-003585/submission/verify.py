#!/usr/bin/env python3
"""
Verification script for PC-3585 (PC-003585):
Origin of the residual specific heat and suppressed thermal transport
in spin-gapped kappa-(BEDT-TTF)2Cu2(CN)3.

Uses only Python stdlib, numpy, and scipy.
Reproduces every analytical identity, linear-program bound, witness inequality,
transport bound, TLS elastic-coupling bound, gapped-hiding test, and nuclear
Schottky calculation reported in SOLUTION.md, asserting all quantitative claims.
"""

import math
import sys
import numpy as np
from scipy import integrate, optimize, special

# =============================================================================
# 0. Fundamental Physical Constants (CODATA 2018) & Published Material Inputs
# =============================================================================
kB = 1.380649e-23            # J K^-1
h_planck = 6.62607015e-34    # J s
hbar = h_planck / (2.0 * math.pi)
NA = 6.02214076e23           # mol^-1
R = NA * kB                  # 8.314462618 J mol^-1 K^-1
muB = 9.2740100783e-24       # J T^-1
muB_cgs = 9.2740100783e-21   # erg G^-1
kB_cgs = 1.380649e-16        # erg K^-1
eV_J = 1.602176634e-19       # J eV^-1
g_spin = 2.0023              # organic BEDT-TTF radical g-factor

# Derived magnetic constants
C_curie = NA * (g_spin * muB_cgs) ** 2 / (4.0 * kB_cgs)  # emu K mol^-1 for S=1/2
# Free-fermion Wilson-ratio conversion chi/gamma at R_W = 1:
#   R_W = (4 pi^2 kB^2) / (3 (g muB)^2) * (chi / gamma)
# Note: 1 mJ = 1e4 erg
chi_over_gamma_RW1 = (3.0 * (g_spin * muB_cgs) ** 2 / (4.0 * math.pi ** 2 * kB_cgs ** 2)) * 1e4
h_per_T = g_spin * muB / kB  # K / T
h_8T = 8.0 * h_per_T         # K at B = 8 T

# Monoclinic P2_1/c (Z = 2 formula units/cell) 5 K lattice parameters
a_lat = 15.92e-10
b_lat = 8.55e-10
c_lat = 13.27e-10
beta_deg = 114.0
beta_rad = math.radians(beta_deg)
V_cell = a_lat * b_lat * c_lat * math.sin(beta_rad)
V_fu = V_cell / 2.0
V_mol = NA * V_fu            # m^3 mol^-1
d_perp = a_lat * math.sin(beta_rad)
A_dimer = (b_lat * c_lat) / 2.0
a_tri = math.sqrt((2.0 / math.sqrt(3.0)) * A_dimer)
M_mol = (
    2 * (10 * 12.011 + 8 * 1.008 + 8 * 32.06)
    + 2 * 63.546
    + 3 * (12.011 + 14.007)
)  # g mol^-1
rho_mass = (M_mol * 1e-3) / V_mol  # kg m^-3

# Published experimental benchmarks
gamma_exp = 12.6             # mJ K^-2 mol^-1 (S. Yamashita et al., Nat. Phys. 2008; range 12-15)
gamma_hi = 15.0              # mJ K^-2 mol^-1 (upper literature citation)
J_exch = 250.0               # K (Shimizu et al., PRL 2003)
n_Cu2_low_dimer = 2 * 88e-6  # 0.0176% per dimer (Komatsu et al., JPSJ 1996: 88-1200 ppm/Cu in kappa'-salt)
n_Cu2_hi_dimer = 2 * 1200e-6 # 0.2400% per dimer

print("=== 0. Material and Fundamental Constants ===")
print(f"R = {R:.6f} J/(mol K), R ln 2 = {R * math.log(2):.6f} J/(mol K)")
print(f"V_cell = {V_cell * 1e30:.2f} A^3, V_fu = {V_fu * 1e30:.2f} A^3, V_mol = {V_mol * 1e6:.2f} cm^3/mol")
print(f"M_mol = {M_mol:.2f} g/mol, rho = {rho_mass:.2f} kg/m^3, d_perp = {d_perp * 1e10:.2f} A, a_tri = {a_tri * 1e10:.2f} A")
print(f"g*muB/kB = {h_per_T:.5f} K/T -> h(8 T) = {h_8T:.4f} K")
print(f"C_curie = {C_curie:.5f} emu K/mol, chi/gamma(R_W=1) = {chi_over_gamma_RW1:.5e} emu K^2/mJ")
assert abs(R * math.log(2) - 5.76314) < 1e-4
assert abs(h_8T - 10.760) < 0.01
assert abs(V_mol * 1e6 - 496.86) < 0.5


# =============================================================================
# 1. Bulk 2D Gapped Triplons: Lower Bound on T->0 Spin Gap Delta_0 from B = 8 T
# =============================================================================
print("\n=== 1. Bulk 2D Gapped Triplons at B = 0 and B = 8 T ===")

def C_triplon_parabolic(T, Delta0, B, W=J_exch):
    hB = h_per_T * B
    tot = 0.0
    for m in (-1, 0, 1):
        Dm = Delta0 - m * hB
        if Dm <= 0.0:
            return float("nan")
        def integr(E):
            x = E / T
            if x > 500.0:
                return 0.0
            ex = math.exp(-x)
            return x * x * ex / ((1.0 - ex) ** 2)
        val, _ = integrate.quad(integr, Dm, Dm + W, epsabs=1e-14, epsrel=1e-10)
        tot += 0.5 * R * val / W
    return tot * 1e3  # mJ/(mol K)

kx = np.linspace(0.0, 2.0 * math.pi, 200, endpoint=False)
KX, KY = np.meshgrid(kx, kx)
eps_tri_norm = (3.0 - (np.cos(KX) + np.cos(KY) + np.cos(KX - KY))) / 4.5

def C_triplon_cosine(T, Delta0, B, W=J_exch):
    hB = h_per_T * B
    tot = 0.0
    for m in (-1, 0, 1):
        E = Delta0 + W * eps_tri_norm - m * hB
        if np.min(E) <= 0.0:
            return float("nan")
        x = E / T
        ex = np.exp(-np.clip(x, 0.0, 700.0))
        tot += 0.5 * R * float(np.mean(x * x * ex / ((1.0 - ex) ** 2)))
    return tot * 1e3  # mJ/(mol K)

def C_triplon_relativistic(T, Delta0, B, W=J_exch):
    hB = h_per_T * B
    tot = 0.0
    E_max = math.sqrt(Delta0 ** 2 + W ** 2)
    for m in (-1, 0, 1):
        if Delta0 - m * hB <= 0.0:
            return float("nan")
        def integr(E0):
            x = (E0 - m * hB) / T
            if x > 500.0:
                return 0.0
            ex = math.exp(-x)
            return (2.0 * E0 / (W ** 2)) * x * x * ex / ((1.0 - ex) ** 2)
        val, _ = integrate.quad(integr, Delta0, E_max, epsabs=1e-14, epsrel=1e-10)
        tot += 0.5 * R * val
    return tot * 1e3  # mJ/(mol K)

for Delta0 in (12.0, 15.0, 20.0, 25.0, 30.0):
    cp0_1 = C_triplon_parabolic(1.0, Delta0, 0.0) / 1.0
    cp8_1 = C_triplon_parabolic(1.0, Delta0, 8.0) / 1.0
    cc0_1 = C_triplon_cosine(1.0, Delta0, 0.0) / 1.0
    cc8_1 = C_triplon_cosine(1.0, Delta0, 8.0) / 1.0
    cr0_1 = C_triplon_relativistic(1.0, Delta0, 0.0) / 1.0
    cr8_1 = C_triplon_relativistic(1.0, Delta0, 8.0) / 1.0
    cp8_15 = C_triplon_parabolic(1.5, Delta0, 8.0) / 1.5
    cc8_15 = C_triplon_cosine(1.5, Delta0, 8.0) / 1.5
    cr8_15 = C_triplon_relativistic(1.5, Delta0, 8.0) / 1.5
    print(
        f"  Delta0={Delta0:4.1f} K: "
        f"Par(1K) 0T={cp0_1:6.3f} 8T={cp8_1:6.3f} (1.5K,8T={cp8_15:6.3f}) | "
        f"Cos(1K) 0T={cc0_1:6.3f} 8T={cc8_1:6.3f} (1.5K,8T={cc8_15:6.3f}) | "
        f"Rel(1K) 0T={cr0_1:6.3f} 8T={cr8_1:6.3f} (1.5K,8T={cr8_15:6.3f}) mJ/(mol K^2)"
    )

# Assertions for bulk triplon behavior
assert C_triplon_parabolic(1.0, 12.0, 8.0) > 30.0
assert C_triplon_cosine(1.0, 12.0, 8.0) > 14.0
assert C_triplon_relativistic(1.0, 12.0, 8.0) > 3.5
assert C_triplon_parabolic(1.5, 25.0, 8.0) / 1.5 < 0.14
assert C_triplon_parabolic(1.5, 30.0, 8.0) / 1.5 < 0.01


# =============================================================================
# 2. Exact Entropy Sum Rule for Localized S = 1/2 Defect Spins
# =============================================================================
print("\n=== 2. Model-Independent Entropy Sum Rule ===")
S_Rln2 = R * math.log(2.0) * 1e3  # 5763.14 mJ/(mol K)
for label, dT in [("[0.3, 1.5] K", 1.2), ("[0, 1.5] K", 1.5), ("[0, 2.0] K", 2.0), ("[0, 4.0] K", 4.0)]:
    n_min_126 = (gamma_exp * dT) / S_Rln2
    n_min_150 = (gamma_hi * dT) / S_Rln2
    print(f"  Window {label:12s}: n_def >= {n_min_126*100:.3f}% (gamma=12.6), >= {n_min_150*100:.3f}% (gamma=15.0)")
assert (gamma_exp * 1.2) / S_Rln2 > n_Cu2_hi_dimer  # exceeds upper Komatsu 1996 Cu2+ density 0.24%!


# =============================================================================
# 3. Exact Random-Singlet Mellin Identity, Pointwise Bound & 4-Point Dual Witness
# =============================================================================
print("\n=== 3. Exact Random-Singlet Wilson Ratio Theorems ===")
# Closed-form identity: I0 = int_0^inf 3 x^2 e^{-x}/(1+3 e^{-x})^2 dx = -2 Li_2(-3)
I0_num, _ = integrate.quad(lambda x: 3.0 * x * x * math.exp(-x) / ((1.0 + 3.0 * math.exp(-x)) ** 2), 0.0, np.inf)
I0_exact = -2.0 * float(special.spence(4.0))  # scipy.special.spence(z) = Li_2(1 - z), so Li_2(-3) = spence(4)
K0_exact = (4.0 / 3.0) * math.log(2.0)
IB_exact = (math.pi ** 2) / 3.0
RW_RS_0 = (4.0 * math.pi ** 2 / 3.0) * (K0_exact / I0_exact)

print(f"I0 = {I0_num:.12f}, -2 Li_2(-3) = {I0_exact:.12f}, diff = {abs(I0_num - I0_exact):.2e}")
print(f"K0 = 4/3 ln 2 = {K0_exact:.12f}, IB = pi^2/3 = {IB_exact:.12f}, IB/I0 = {IB_exact/I0_exact:.6f}")
print(f"R_W^RS(s=0) = {RW_RS_0:.6f} -> chi_RS(gamma=12.6) = {RW_RS_0 * chi_over_gamma_RW1 * gamma_exp * 1e4:.3f}e-4 emu/mol")
print(f"                           -> chi_RS(gamma=15.0) = {RW_RS_0 * chi_over_gamma_RW1 * gamma_hi * 1e4:.3f}e-4 emu/mol")
assert abs(I0_num - I0_exact) < 1e-12
assert abs(RW_RS_0 - 3.135529) < 1e-5

# Mellin Wilson ratio R_W^RS(alpha) for power-law P(J) ~ J^{-alpha} (equivalently Mellin exponent s = alpha)
print("Power-law / Mellin R_W^RS(alpha):")
RW_prev = 0.0
for alpha in (-0.5, 0.0, 0.2, 0.4, 0.5, 0.6, 0.7):
    MC, _ = integrate.quad(lambda u: (u ** (2.0 - alpha)) * 3.0 * math.exp(-u) / ((1.0 + 3.0 * math.exp(-u)) ** 2), 0.0, np.inf)
    Mchi, _ = integrate.quad(lambda u: (u ** (-alpha)) * 2.0 * math.exp(-u) / (1.0 + 3.0 * math.exp(-u)), 0.0, np.inf)
    RW_a = (4.0 * math.pi ** 2 / 3.0) * (Mchi / MC)
    print(f"  alpha={alpha:+.1f}: M_C={MC:.5f}, M_chi={Mchi:.5f}, R_W={RW_a:.4f}")
    assert RW_a > RW_prev
    RW_prev = RW_a

# Exact single-temperature pointwise kernel theorem:
# For ALL J >= 0 and lambda = T_chi / T_C > 1:
#   chi_dimer(J, lambda*T_C) / [C_dimer(J, T_C, 0)/T_C] >= (3 (g muB)^2 / (4 pi^2 kB^2)) * R_W^min(lambda)
def min_RW_pointwise(lam):
    def f(x):
        if x < 1e-7:
            return 1e12
        return (
            (4.0 * math.pi ** 2 / 3.0)
            * (2.0 / (3.0 * lam))
            * ((1.0 + 3.0 * math.exp(-x)) ** 2 * math.exp(x * (1.0 - 1.0 / lam)))
            / (x * x * (1.0 + 3.0 * math.exp(-x / lam)))
        )
    xs = np.geomspace(1e-3, 80.0, 4000)
    vals = [f(float(x)) for x in xs]
    idx = int(np.argmin(vals))
    res = optimize.minimize_scalar(f, bounds=(xs[max(0, idx - 5)], xs[min(len(xs) - 1, idx + 5)]), method="bounded")
    return float(res.fun), float(res.x)

RW_lam2, x_lam2 = min_RW_pointwise(2.0)
res_lam = optimize.minimize_scalar(lambda l: -min_RW_pointwise(l)[0], bounds=(1.5, 3.0), method="bounded")
lam_opt = float(res_lam.x)
RW_lam_opt, x_lam_opt = min_RW_pointwise(lam_opt)
print(f"Pointwise kernel bound: lambda=2.0 -> R_W^min={RW_lam2:.4f} (x*={x_lam2:.4f}), "
      f"optimal lambda*={lam_opt:.4f} -> R_W^min={RW_lam_opt:.4f} (x*={x_lam_opt:.4f})")
assert abs(RW_lam2 - 1.596) < 0.002
assert abs(RW_lam_opt - 1.6203) < 0.001

# Exact 4-point non-negative analytical dual witness for chi_RS(2.0 K):
#   chi_dimer(J, 2.0 K) >= sum_{k=1}^4 w_k * [c_dimer(J, T_k, 0) / T_k]  for ALL J in [0, inf)
T_wit = np.array([0.3, 0.6, 1.0, 1.5])
w_wit = np.array([0.728, 0.977, 1.076, 0.906]) * 1e-5  # emu K^2 / mJ

def c_dimer_0_mJ(J, T):
    x = np.asarray(J, dtype=float) / T
    ex = np.exp(-np.clip(x, 0.0, 700.0))
    return (R * 1e3 / T) * 3.0 * (x ** 2) * ex / ((1.0 + 3.0 * ex) ** 2)

def chi_dimer_emu(J, T):
    x = np.asarray(J, dtype=float) / T
    ex = np.exp(-np.clip(x, 0.0, 700.0))
    return (4.0 * C_curie / T) * (2.0 * ex / (1.0 + 3.0 * ex))

J_verify = np.concatenate([[0.0], np.geomspace(1e-6, 100.0, 100000)])
lhs_wit = sum(w_wit[k] * c_dimer_0_mJ(J_verify, T_wit[k]) for k in range(4))
rhs_wit = chi_dimer_emu(J_verify, 2.0)
ratio_wit = lhs_wit / rhs_wit
max_ratio_wit = float(np.max(ratio_wit))
J_at_max = float(J_verify[int(np.argmax(ratio_wit))])
sum_w = float(np.sum(w_wit))
RW_wit = sum_w / chi_over_gamma_RW1
chi_lb_wit_126 = sum_w * gamma_exp * 1e4  # 10^-4 emu/mol
chi_lb_wit_150 = sum_w * gamma_hi * 1e4
# Asymptotic analytical closure for ALL J >= 30 K:
# LHS(J)/RHS(J) < (1 + 3 e^{-15}) * sum_k c_k * J^2 * exp(-a_k * J),
# where a_k = 1/T_k - 1/2 >= 1/6 K^-1, so every term decreases strictly for J > 2/a_k <= 12 K.
a_rates = 1.0 / T_wit - 0.5
c_pref = (w_wit * 3.0 * R * 1e3 / (T_wit ** 3)) / (4.0 * C_curie)
J_tail = 30.0
tail_upper_bound = (1.0 + 3.0 * math.exp(-J_tail / 2.0)) * float(
    np.sum(c_pref * (J_tail ** 2) * np.exp(-a_rates * J_tail))
)
assert np.all(2.0 / a_rates <= 12.0 + 1e-12)
assert tail_upper_bound < 0.28
# Analytical global Lipschitz constant L_ana on ALL J in [0, inf):
# For each k, f_k(J) = J^2 * [(1 + 3 e^{-J/2}) / (1 + 3 e^{-J/T_k})^2] * e^{-a_k J},
# with 0 <= (1 + 3 e^{-J/2}) / (1 + 3 e^{-J/T_k})^2 <= 4,
# |f_k'(J)| <= 4 * [2/(e*a_k) + (a_k + 3/8 + 3/(2*T_k)) * 4/(e^2 * a_k^2)].
L_ana = float(
    np.sum(
        c_pref
        * 4.0
        * (
            2.0 / (math.e * a_rates)
            + (a_rates + 3.0 / 8.0 + 3.0 / (2.0 * T_wit)) * 4.0 / ((math.e ** 2) * (a_rates ** 2))
        )
    )
)
# Check global enclosure on [0, 30 K] with uniform 1,500,001-point grid (dJ = 2e-5 K):
J_unif = np.linspace(0.0, 30.0, 1500001)
dJ_unif = J_unif[1] - J_unif[0]
r_unif = sum(w_wit[k] * c_dimer_0_mJ(J_unif, T_wit[k]) for k in range(4)) / chi_dimer_emu(J_unif, 2.0)
max_r_unif = float(np.max(r_unif))
J_at_max = float(J_unif[int(np.argmax(r_unif))])
# Strictly proved analytical Lipschitz enclosure: max_{[0,30]} R(J) <= max_r_unif + 0.5 * dJ * L_ana
lipschitz_bound = max_r_unif + 0.5 * dJ_unif * L_ana
assert lipschitz_bound < 1.0

print(f"4-point analytical witness: sum(w) = {sum_w:.5e} emu K^2/mJ -> R_W^wit = {RW_wit:.4f}")
print(f"  Analytical global Lipschitz constant L_ana = {L_ana:.4f} K^-1 (dJ = {dJ_unif:.1e} K)")
print(f"  max(LHS/RHS) on [0, 30 K] = {max_r_unif:.6f} at J = {J_at_max:.5f} K (proved Lipschitz bound = {lipschitz_bound:.6f} < 1)")
print(f"  Analytical tail bound for ALL J >= 30 K: <= {tail_upper_bound:.4f} (strictly decreasing for J > 12 K)")
print(f"  Forces chi_RS(2 K) >= {chi_lb_wit_126:.3f}e-4 (gamma=12.6), >= {chi_lb_wit_150:.3f}e-4 emu/mol (gamma=15.0)")
print(f"  Inverted bound: if chi_def(2 K) <= 2.0e-4 (all SQUID) -> gamma_RS <= {2.0e-4 / sum_w:.2f} mJ/(mol K^2)")
print(f"                  if chi_def(2 K) <= 1.0e-4 (ESR bound) -> gamma_RS <= {1.0e-4 / sum_w:.2f} mJ/(mol K^2)")
print(f"                  if chi_def(2 K) <= 0.5e-4 (low-def)   -> gamma_RS <= {0.5e-4 / sum_w:.2f} mJ/(mol K^2)")
assert max_ratio_wit < 1.0
assert abs(RW_wit - 2.6822) < 0.001

# Multi-field exact LP over ALL non-negative pair measures rho(J) >= 0 (B = 0, 2, 4, 6, 8 T)
print("\n=== 4. Multi-Field Exact LP over ALL rho(J) >= 0 ===")

def c_dimer_B_mJ(J, T, B):
    x = J / T
    y = h_per_T * B / T
    E = np.array([0.0, x - y, x, x + y])
    dE = E - np.min(E)
    w = np.exp(-np.clip(dE, 0.0, 700.0))
    Z = np.sum(w)
    e1 = np.sum(w * dE) / Z
    e2 = np.sum(w * dE * dE) / Z
    return (R * 1e3 / T) * float(e2 - e1 * e1)

J_lp = np.concatenate([[0.0], np.linspace(0.01, 25.0, 400), np.geomspace(25.5, 100.0, 80)])
nJ = len(J_lp)
T_lp = np.linspace(0.3, 1.5, 19)
Bs_lp = [0.0, 2.0, 4.0, 6.0, 8.0]
A_CB = {B: np.array([[c_dimer_B_mJ(float(J), float(T), B) for J in J_lp] for T in T_lp]) for B in Bs_lp}
c_chi2 = chi_dimer_emu(J_lp, 2.0)
c_chi6 = chi_dimer_emu(J_lp, 6.0)

# B = 0 only LP (tol = 5% and 15%)
for tol in (0.05, 0.15):
    A_ub0 = np.vstack([A_CB[0.0], -A_CB[0.0]])
    b_ub0 = np.concatenate([(1.0 + tol) * gamma_exp * np.ones(len(T_lp)), -(1.0 - tol) * gamma_exp * np.ones(len(T_lp))])
    res_chi = optimize.linprog(c_chi2, A_ub=A_ub0, b_ub=b_ub0, bounds=(0, None), method="highs")
    res_n = optimize.linprog(2.0 * np.ones(nJ), A_ub=A_ub0, b_ub=b_ub0, bounds=(0, None), method="highs")
    assert res_chi.success and res_n.success
    c8_ratio = (A_CB[8.0] @ res_chi.x) / (A_CB[0.0] @ res_chi.x)
    print(f"  B=0 only, tol=±{tol*100:2.0f}%: min chi(2K)={res_chi.fun*1e4:.3f}e-4 emu/mol, "
          f"min n_spin={res_n.fun*100:.3f}%, C(8T)/C(0T) on [0.3,1.5]K in [{c8_ratio.min():.3f}, {c8_ratio.max():.3f}]")
    assert c8_ratio.min() < 0.01

# Multi-field B in {0, 2, 4, 6, 8} T LP (tol = 10%, 20%, 30%)
for tol in (0.10, 0.20, 0.30):
    A_ub = np.vstack([M for B in Bs_lp for M in (A_CB[B], -A_CB[B])])
    b_ub = np.concatenate([
        v for _ in Bs_lp for v in ((1.0 + tol) * gamma_exp * np.ones(len(T_lp)), -(1.0 - tol) * gamma_exp * np.ones(len(T_lp)))
    ])
    res_chi = optimize.linprog(c_chi2, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    res_n = optimize.linprog(2.0 * np.ones(nJ), A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    assert res_chi.success and res_n.success
    print(f"  Multi-field B=0..8T, tol=±{tol*100:2.0f}%: min chi(2K)={res_chi.fun*1e4:.3f}e-4 "
          f"(chi(6K)={(c_chi6 @ res_chi.x)*1e4:.3f}e-4) emu/mol, min n_spin={res_n.fun*100:.3f}%")
    assert res_chi.fun > 3.3e-4
    assert res_n.fun > 0.0095


# =============================================================================
# 5. Higher-Spin SU(2), Exchange Anisotropy (XXZ/XY/Ising) & DM Check
# =============================================================================
print("\n=== 5. Robustness Against Higher Spin, Exchange Anisotropy, and DM Interaction ===")
for S in (1, 2, 3):
    gS = 2 * S + 1
    Sz2 = S * (S + 1) / 3.0
    I_S, _ = integrate.quad(lambda x: x * x * gS * math.exp(-x) / ((1.0 + gS * math.exp(-x)) ** 2), 0.0, np.inf)
    K_S, _ = integrate.quad(lambda x: gS * Sz2 * math.exp(-x) / (1.0 + gS * math.exp(-x)), 0.0, np.inf)
    RW_S = (4.0 * math.pi ** 2 / 3.0) * (K_S / I_S)
    print(f"  Singlet -> Spin-{S} flat distribution: R_W = {RW_S:.4f}")
    assert RW_S >= RW_RS_0 - 1e-4

sx = np.array([[0, 0.5], [0.5, 0]], dtype=complex)
sy = np.array([[0, -0.5j], [0.5j, 0]], dtype=complex)
sz = np.array([[0.5, 0], [0, -0.5]], dtype=complex)
I2 = np.eye(2, dtype=complex)
S1x, S2x = np.kron(sx, I2), np.kron(I2, sx)
S1y, S2y = np.kron(sy, I2), np.kron(I2, sy)
S1z, S2z = np.kron(sz, I2), np.kron(I2, sz)
H_heis = S1x @ S2x + S1y @ S2y + S1z @ S2z
H_dm_z = S1x @ S2y - S1y @ S2x
Stotz = S1z + S2z
Stotx = S1x + S2x

def dimer_matrix_c_chi(H0, T=1.0, eps=1e-4):
    ev = np.linalg.eigvalsh(H0)
    dE = (ev - ev.min()) / T
    w = np.exp(-np.clip(dE, 0.0, 700.0))
    Z = np.sum(w)
    e1 = np.sum(w * dE) / Z
    e2 = np.sum(w * dE * dE) / Z
    c_val = float(e2 - e1 * e1)
    def chi_op(Op):
        def lnZ(h):
            e = np.linalg.eigvalsh(H0 - h * Op)
            e0 = e.min()
            return float(-e0 / T + np.log(np.sum(np.exp(-np.clip((e - e0) / T, 0.0, 700.0)))))
        return T * (lnZ(eps) - 2.0 * lnZ(0.0) + lnZ(-eps)) / (eps ** 2)
    czz = chi_op(Stotz)
    cxx = chi_op(Stotx)
    return c_val, czz, (czz + 2.0 * cxx) / 3.0

Js_dm = np.geomspace(1e-4, 30.0, 1200)
for label, H_unit in [
    ("Heisenberg (D/J=0)", H_heis),
    ("Heis + DM (D/J=0.10)", H_heis + 0.10 * H_dm_z),
    ("Heis + DM (D/J=0.20)", H_heis + 0.20 * H_dm_z),
    ("XXZ (Jxy/Jz=0.50)", 0.50 * (S1x @ S2x + S1y @ S2y) + S1z @ S2z),
    ("XY (Jz=0)", S1x @ S2x + S1y @ S2y),
]:
    vals = [dimer_matrix_c_chi(float(J) * H_unit, T=1.0) for J in Js_dm]
    Ic = float(np.trapezoid([v[0] for v in vals], Js_dm))
    Kzz = float(np.trapezoid([v[1] for v in vals], Js_dm))
    Kiso = float(np.trapezoid([v[2] for v in vals], Js_dm))
    RW_iso = (4.0 * math.pi ** 2 / 3.0) * Kiso / Ic
    RW_zz = (4.0 * math.pi ** 2 / 3.0) * Kzz / Ic
    print(f"  {label:22s}: R_W(powder) = {RW_iso:.4f}, R_W(zz) = {RW_zz:.4f}")
    assert RW_iso > 2.90


# =============================================================================
# 6. 1D Spin-1/2 Heisenberg VBS Domain Walls: Quadruple Contradiction
# =============================================================================
print("\n=== 6. 1D Spin-1/2 Heisenberg VBS Domain Walls ===")
RW_1D = (4.0 * math.pi ** 2 / 3.0) * (1.0 / (math.pi ** 2)) / (2.0 / 3.0)
assert abs(RW_1D - 2.0) < 1e-12
chi_1D_126 = RW_1D * chi_over_gamma_RW1 * gamma_exp * 1e4  # 10^-4 emu/mol
chi_1D_150 = RW_1D * chi_over_gamma_RW1 * gamma_hi * 1e4
G_Q = (math.pi ** 2 * kB ** 2) / (3.0 * h_planck)  # W K^-2

print(f"Exact 1D AFH Wilson ratio R_W^1D = {RW_1D:.6f}")
print(f"Forced Pauli chi_1D = {chi_1D_126:.3f}e-4 (gamma=12.6), {chi_1D_150:.3f}e-4 emu/mol (gamma=15.0)")
for J_dw in (250.0, 100.0, 50.0, 25.0, 12.0, 5.38):
    f_dw = (gamma_exp * 1e-3) * (3.0 * J_dw) / (2.0 * R)
    xi_a = 2.0 / f_dw
    h_ratio = h_8T / (2.0 * J_dw)
    # 3D thermal conductivity: kappa_dw / T = (1/2) * G_Q * f_dw * a_tri * l_dw / V_fu [W/(K^2 m)]
    # 1 W/(K^2 m) = 10 mW/(K^2 cm)
    k_per_la_mW_cm = 0.5 * G_Q * f_dw * (a_tri ** 2) / V_fu * 10.0
    print(f"  J_dw={J_dw:6.2f} K: f_dw={f_dw*100:5.2f}%, xi/a={xi_a:5.1f}, "
          f"h(8T)/h_sat={h_ratio:.2f}, kappa_dw/T = {k_per_la_mW_cm:.5f} * (l_dw/a) mW/(K^2 cm)")

f_dw_250 = (gamma_exp * 1e-3) * (3.0 * 250.0) / (2.0 * R)
assert abs(f_dw_250 - 0.5683) < 0.001
assert chi_1D_126 > 3.45


# =============================================================================
# 7. Non-Magnetic (S = 0) Localized Two-Level Systems & Phonon Scattering
# =============================================================================
print("\n=== 7. Non-Magnetic (S = 0) TLS Density, Sound Velocity & Phonon Scattering ===")
c_vol = (gamma_exp * 1e-3) / V_mol            # J m^-3 K^-2
c_mass_uJ = (gamma_exp * 1e-3) / (M_mol * 1e-3) * 1e3  # uJ g^-1 K^-2
P_bar = 6.0 * c_vol / (math.pi ** 2 * kB ** 2)  # J^-1 m^-3
P_bar_fu_K = P_bar * V_fu * kB                # TLS per formula unit per K

print(f"c_vol = {c_vol:.2f} J/(m^3 K^2), c_mass = {c_mass_uJ:.2f} uJ/(g K^2)")
print(f"P_bar = {P_bar:.3e} J^-1 m^-3 = {P_bar_fu_K:.4e} TLS/(f.u. * K)")
print(f"Active S=0 TLS fraction f_S0 = P_bar_fu_K * W_S0: "
      f"{P_bar_fu_K*6.0*100:.2f}% (W=6 K), {P_bar_fu_K*12.0*100:.2f}% (W=12 K), {P_bar_fu_K*30.0*100:.2f}% (W=30 K)")
assert abs(P_bar - 8.088e46) < 0.05e46

# Debye sound velocity from beta = 11..18 mJ/(mol K^4)
beta_ref = 14.0e-3  # J/(mol K^4)
vs_ref = ((2.0 * math.pi ** 2 / 5.0) * (kB ** 4) * V_mol / ((hbar ** 3) * beta_ref)) ** (1.0 / 3.0)
E_mod_ref = rho_mass * (vs_ref ** 2)  # Pa
Theta_D_fu = ((12.0 * math.pi ** 4 / 5.0) * R / beta_ref) ** (1.0 / 3.0)
Theta_D_atom = (60.0 ** (1.0 / 3.0)) * Theta_D_fu  # 60 atoms per formula unit
print(f"At beta=14 mJ/(mol K^4): v_s = {vs_ref:.0f} m/s, rho*v_s^2 = {E_mod_ref/1e9:.2f} GPa, "
      f"Theta_D(1/fu)={Theta_D_fu:.1f} K, Theta_D(60 atoms/fu)={Theta_D_atom:.1f} K")
assert abs(Theta_D_atom - 202.7) < 2.0

# Exact STM integral int_0^inf x^3 e^x/(e^x-1)^2 / tanh(x/2) dx = pi^2
I_STM, _ = integrate.quad(
    lambda x: (x ** 3) * math.exp(x) * (math.exp(x) + 1.0) / ((math.exp(x) - 1.0) ** 3) if x > 1e-4 else 2.0,
    0.0,
    100.0,
)
assert abs(I_STM - math.pi ** 2) < 1e-8
print(f"Exact STM phonon integral = {I_STM:.8f} (pi^2 = {math.pi**2:.8f})")

for gam_eV in (0.02, 0.03, 0.05, 0.10, 0.50, 1.00):
    gam_J = gam_eV * eV_J
    C_TLS = P_bar * (gam_J ** 2) / E_mod_ref
    l_over_lam = 1.0 / (2.0 * math.pi ** 2 * C_TLS * math.tanh(1.9))
    k_T2_W_m = (kB ** 3) / (2.0 * math.pi * (hbar ** 2) * vs_ref * C_TLS)  # W/(K^3 m) for 3 modes
    print(f"  gamma_el={gam_eV:4.2f} eV: C_TLS={C_TLS:.2e}, l_ph/lambda_ph={l_over_lam:6.1f}, "
          f"kappa_TLS/T(0.1K)={k_T2_W_m*0.1*10:.4f}, (1K)={k_T2_W_m*1.0*10:.4f} mW/(K^2 cm)")
    if gam_eV >= 0.50:
        assert l_over_lam < 1.0  # Ioffe-Regel violation for structural-glass couplings (Lambda_cal=1)!
    if 0.02 <= gam_eV <= 0.05:
        assert 1e-4 <= C_TLS <= 1.2e-3  # Universal glassy range (Lambda_cal=1)!

# Check broad-distribution STM calorimetric factor Lambda_cal = n0_SH / P_bar in {5, 10}:
print("STM broad-distribution sensitivity (Lambda_cal = n0_SH / P_bar):")
for lam_cal in (5.0, 10.0):
    P_ac = P_bar / lam_cal
    gam_lo = math.sqrt(1e-4 * E_mod_ref / P_ac) / eV_J
    gam_hi = math.sqrt(1e-3 * E_mod_ref / P_ac) / eV_J
    C_1eV = P_ac * (eV_J ** 2) / E_mod_ref
    l_1eV = 1.0 / (2.0 * math.pi ** 2 * C_1eV * math.tanh(1.9))
    print(f"  Lambda_cal={lam_cal:4.1f}: P_bar={P_ac:.3e} J^-1 m^-3, glassy window gamma_el in [{gam_lo:.3f}, {gam_hi:.3f}] eV, "
          f"at 1.0 eV: C_TLS={C_1eV:.3e} (l/lam={l_1eV:.2f})")
    assert C_1eV > 0.035  # 1 eV structural-glass TLS still >> 1e-3 glassy ceiling!


# =============================================================================
# 8. Gapped-Hiding Theorem (Can a Gapped S=0 Spectrum Hide Below 0.3 K?)
# =============================================================================
print("\n=== 8. Gapped S=0 Hiding Test on [0.075, 1.5] K ===")
def c_tls_mJ(E, T):
    x = E / T
    ex = np.exp(-np.clip(x, 0.0, 700.0))
    return (R * 1e3 / T) * (x ** 2) * ex / ((1.0 + ex) ** 2)

T_hide = np.geomspace(0.075, 1.5, 40)
A_0, beta_0 = 0.25, 14.0  # mJ K/mol, mJ/(mol K^4)
Cp_T_ref = A_0 / (T_hide ** 3) + gamma_exp + beta_0 * (T_hide ** 2)

err_046 = None
err_100 = None
for E_min in (0.46, 0.70, 1.00, 1.20, 1.50):
    E_grid = np.linspace(E_min, 6.0, 200)
    nE = len(E_grid)
    M_tls = np.array([[c_tls_mJ(float(E), float(T)) for E in E_grid] for T in T_hide])
    col_A = (1.0 / (T_hide ** 3))[:, None]
    col_t = Cp_T_ref[:, None]
    y_tar = Cp_T_ref - beta_0 * (T_hide ** 2)
    M_base = np.hstack([M_tls, col_A])
    A_ub = np.vstack([np.hstack([M_base, -col_t]), np.hstack([-M_base, -col_t])])
    b_ub = np.concatenate([y_tar, -y_tar])
    c_obj = np.zeros(nE + 2)
    c_obj[-1] = 1.0
    res = optimize.linprog(c_obj, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    assert res.success
    t_err = float(res.x[-1])
    A_fit = float(res.x[nE])
    f_tls = float(np.sum(res.x[:nE]))
    print(f"  E_min={E_min:4.2f} K (fixed beta=14.0): max rel err = {t_err*100:5.2f}%, A_fit={A_fit:.3f}, f_TLS={f_tls*100:.3f}%")
    if abs(E_min - 0.46) < 1e-6:
        err_046 = t_err
    if abs(E_min - 1.00) < 1e-6:
        err_100 = t_err

assert err_046 < 0.005  # < 0.5% error for E_min = 0.46 K!
assert err_100 < 0.05   # < 5% error for E_min = 1.00 K!


# =============================================================================
# 9. Exact Nuclear Schottky (h8 vs d8) and Sample-Dependent Defect Upturn
# =============================================================================
print("\n=== 9. Nuclear Schottky (h8-ET vs d8-ET) & Defect-Spin Sub-0.3 K Upturn ===")
gam_H = 42.577478518  # MHz/T, I=1/2
gam_D = 6.53590       # MHz/T, I=1
gam_63Cu = 11.285     # MHz/T, I=3/2
gam_65Cu = 12.089     # MHz/T, I=3/2
gam_14N = 3.077       # MHz/T, I=1
nuQ_63 = 40.7e6       # Hz (Kobayashi et al., PRR 2, 042023(R), 2020)
nuQ_65 = nuQ_63 * 0.925
T_Q63 = h_planck * nuQ_63 / kB
T_Q65 = h_planck * nuQ_65 / kB
A_NQR_mJ = 2.0 * R * (0.6917 * T_Q63 ** 2 + 0.3083 * T_Q65 ** 2) / 4.0 * 1e3  # mJ K / mol

def A_nuc_mJ(B, deuterated=False):
    if not deuterated:
        th_HD = h_planck * (gam_H * 1e6 * B) / kB
        A_HD = 16.0 * R * (0.5 * 1.5 / 3.0) * (th_HD ** 2) * 1e3
    else:
        th_HD = h_planck * (gam_D * 1e6 * B) / kB
        A_HD = 16.0 * R * (1.0 * 2.0 / 3.0) * (th_HD ** 2) * 1e3
    th_63 = h_planck * (gam_63Cu * 1e6 * B) / kB
    th_65 = h_planck * (gam_65Cu * 1e6 * B) / kB
    th_N = h_planck * (gam_14N * 1e6 * B) / kB
    A_Cu = 2.0 * R * (1.5 * 2.5 / 3.0) * (0.6917 * th_63 ** 2 + 0.3083 * th_65 ** 2) * 1e3
    A_N = 3.0 * R * (1.0 * 2.0 / 3.0) * (th_N ** 2) * 1e3
    return A_NQR_mJ + A_HD + A_Cu + A_N

print(f"Pure 63/65Cu NQR (40.7 MHz): A_NQR = {A_NQR_mJ:.5f} mJ K/mol -> C_NQR/T(0.3 K) = {A_NQR_mJ / 0.3**3:.3f} mJ/(mol K^2)")
for B in (0.0, 4.0, 8.0):
    Ah = A_nuc_mJ(B, False)
    Ad = A_nuc_mJ(B, True)
    Th = (Ah / gamma_exp) ** (1.0 / 3.0)
    Td = (Ad / gamma_exp) ** (1.0 / 3.0)
    print(f"  B={B:.0f} T: h8 A_tot={Ah:.4f} mJ K/mol (T_cross={Th*1e3:5.1f} mK) | "
          f"d8 A_tot={Ad:.4f} mJ K/mol (T_cross={Td*1e3:5.1f} mK) | reduction={Ah/Ad:.2f}x")

assert abs(A_NQR_mJ - 0.015155) < 1e-4
assert abs(A_nuc_mJ(8.0, False) - 9.3338) < 0.01
assert abs(A_nuc_mJ(8.0, False) / A_nuc_mJ(8.0, True) - 9.29) < 0.05

# Sample-dependent magnetic defect upturn (n_def = 0.0176% - 0.24% per dimer, Komatsu et al., 1996)
# Note: C(T) Schottky peaks at x_C = 2.39936 (T = 0.41678*h = 4.49 K), while C(T)/T peaks at x_CT = 3.24364 (T = 0.30830*h = 3.32 K).
res_ct = optimize.minimize_scalar(
    lambda x: -(x ** 3 * math.exp(-x) / ((1.0 + math.exp(-x)) ** 2)),
    bounds=(1.0, 6.0),
    method="bounded",
)
x_CT_peak = float(res_ct.x)
val_CT_peak = float(-res_ct.fun)
T_CT_peak = h_8T / x_CT_peak
assert abs(T_CT_peak - 3.317) < 0.01
for n_def in (n_Cu2_low_dimer, 0.001, n_Cu2_hi_dimer):
    c01 = (n_def / 2.0) * float(c_dimer_0_mJ(0.20, 0.10))
    c02 = (n_def / 2.0) * float(c_dimer_0_mJ(0.20, 0.20))
    c03 = (n_def / 2.0) * float(c_dimer_0_mJ(0.20, 0.30))
    c_at_Cpeak_8T = n_def * R * 1e3 * 0.439229 / (0.41678 * h_8T)
    c_CT_peak_8T = n_def * R * 1e3 * val_CT_peak / h_8T
    print(f"  n_def={n_def*100:.4f}% (J_eff=0.20 K): B=0 C/T(0.1,0.2,0.3 K)=({c01:.2f}, {c02:.2f}, {c03:.2f}) | "
          f"B=8T C/T peak@{T_CT_peak:.2f}K={c_CT_peak_8T:.2f} (at C-peak 4.49K: {c_at_Cpeak_8T:.2f}) mJ/(mol K^2)")

print("\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")
sys.exit(0)
