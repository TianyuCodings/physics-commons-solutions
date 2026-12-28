#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005465:
Intrinsic parent-limit superconductivity and doping continuity in LaNiO2 and NdNiO2 films.

Uses Python standard library, numpy, and scipy only; no network calls.
All parameters and experimental benchmarks come strictly from opened literature sources
cited in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy import stats
from scipy.optimize import brentq
from scipy.special import digamma

t_start = time.perf_counter()

# =============================================================================
# Physical constants (CODATA 2018 SI definitions)
# =============================================================================
H_PLANCK = 6.62607015e-34       # J s
HBAR = H_PLANCK / (2.0 * np.pi) # J s
E_CHG = 1.602176634e-19         # C
K_B = 1.380649e-23              # J / K
EPS0 = 8.8541878128e-12         # F / m
C_LIGHT = 299792458.0           # m / s
PHI0 = H_PLANCK / (2.0 * E_CHG) # Wb
GAMMA_E = 0.5772156649015329    # Euler-Mascheroni constant
E2_EPS0_EV_A = (E_CHG / EPS0) * 1e10  # e^2 / eps0 in eV * Angstrom (180.951...)


def print_header(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# SECTION 1: Epitaxial mismatch, quantum sheet resistance, and 3D BZ integrals
#            of published Wannier/tight-binding models (Been 2021; Sun 2025;
#            Di Cataldo 2024; Kitatani 2020)
# =============================================================================
print_header("SECTION 1: Lattice Mismatch, rho_Q, and Published Band Models")

# Lattice parameters from opened sources:
# STO a = 3.905 A (2203.02580, 2401.07129), LSAT a = 3.868 A (2203.02580)
# Bulk perovskite pseudocubic a_pc: LaNiO3 ~3.838 A, PrNiO3 ~3.820 A, NdNiO3 3.807 A (2401.07129)
# Bulk infinite-layer a_IL: LaNiO2 3.959 A (2105.13494), PrNiO2 3.930 A, NdNiO2 3.920 A (2104.14195: 3.914-3.921 A)
# Film c-axis on STO: LaNiO2 3.405 A (2105.13492, 2105.13494), PrNiO2 3.320 A (2607.16684),
# NdNiO2/STO 3.285 A (2410.02007, 2507.04378), NdNiO2/LSAT 3.310 A (2203.02580, 2410.02007)
a_STO = 3.905
a_LSAT = 3.868
lattice_data = [
    ("LaNiO2/STO",  3.838, 3.959, a_STO,  3.405),
    ("PrNiO2/STO",  3.820, 3.930, a_STO,  3.320),
    ("NdNiO2/STO",  3.807, 3.920, a_STO,  3.285),
    ("NdNiO2/LSAT", 3.807, 3.920, a_LSAT, 3.310),
]

rhoQ_map = {}
print("Epitaxial strain (precursor RNiO3 & infinite-layer RNiO2) and rho_Q = h c / e^2:")
for name, a_per, a_il, a_sub, c_il in lattice_data:
    eps_per = (a_sub - a_per) / a_per * 100.0
    eps_il = (a_sub - a_il) / a_il * 100.0
    rhoQ_mOhm = (H_PLANCK / E_CHG**2) * (c_il * 1e-8) * 1e3
    rhoQ_map[name] = rhoQ_mOhm
    print(f"  {name:12s}: eps(RNiO3)={eps_per:+5.2f}%, eps(RNiO2)={eps_il:+5.2f}%, "
          f"c={c_il:.3f} A -> rho_Q={rhoQ_mOhm:.3f} mOhm*cm")

assert abs(rhoQ_map["PrNiO2/STO"] - 0.857) < 0.005
assert abs(rhoQ_map["NdNiO2/STO"] - 0.848) < 0.005
assert abs(rhoQ_map["LaNiO2/STO"] - 0.879) < 0.005

# 1B. Been et al., Phys. Rev. X 11, 011050 (2021) [arXiv:2002.12300], Table 1
# Ni 3d_{x^2-y^2} Wannier parameters across La, Pr, Nd (eV)
been_Ni = {
    "La": dict(t000=0.267, t100=-0.355, t110=0.090, t200=-0.043, t001=-0.043, t111=0.013, c=3.405),
    "Pr": dict(t000=0.312, t100=-0.376, t110=0.079, t200=-0.033, t001=-0.038, t111=0.021, c=3.320),
    "Nd": dict(t000=0.308, t100=-0.374, t110=0.094, t200=-0.043, t001=-0.033, t111=0.000, c=3.285),
}


def fermi_dirac(x):
    """Numerically overflow-safe Fermi-Dirac occupation 1 / (1 + exp(x))."""
    xc = np.clip(x, -500.0, 500.0)
    return 1.0 / (1.0 + np.exp(xc))


def compute_been_ni_properties(params, p_hole=0.09, Nxy=192, Nz=32, sigma=0.030, a_in=3.905):
    """Evaluate 3D BZ integrals for Been et al. (2002.12300) Eq. (2) & Table 1."""
    kxy = np.linspace(-np.pi, np.pi, Nxy, endpoint=False)
    kz_1d = np.linspace(-np.pi, np.pi, Nz, endpoint=False)
    kx, ky, kz = np.meshgrid(kxy, kxy, kz_1d, indexing="ij")
    cx, cy, cz = np.cos(kx), np.cos(ky), np.cos(kz)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    sx, sy, sz = np.sin(kx), np.sin(ky), np.sin(kz)
    s2x, s2y = np.sin(2.0 * kx), np.sin(2.0 * ky)

    ed = (params["t000"]
          + 2.0 * params["t100"] * (cx + cy)
          + 4.0 * params["t110"] * cx * cy
          + 2.0 * params["t200"] * (c2x + c2y)
          + (2.0 * params["t001"] + 8.0 * params["t111"] * cx * cy) * cz)

    # Analytical group velocities d(ed)/dk_alpha (eV * Angstrom)
    vx = (-2.0 * params["t100"] * sx
          - 4.0 * params["t110"] * sx * cy
          - 4.0 * params["t200"] * s2x
          - 8.0 * params["t111"] * sx * cy * cz) * a_in
    vz = -(2.0 * params["t001"] + 8.0 * params["t111"] * cx * cy) * sz * params["c"]

    n_target = 1.0 - p_hole
    T_sm = 0.015  # eV smooth Fermi-Dirac smearing for grid-convergent chemical potential
    mu = brentq(lambda m: 2.0 * np.mean(fermi_dirac((ed - m) / T_sm)) - n_target, -0.6, 0.8)
    E = ed - mu
    w = np.exp(-0.5 * (E / sigma) ** 2) / (np.sqrt(2.0 * np.pi) * sigma)
    dos = 2.0 * np.mean(w)  # states / (eV * u.c.), both spins
    vx2_int = 2.0 * np.mean(w * vx**2)
    vz2_int = 2.0 * np.mean(w * vz**2)
    vF_rms = np.sqrt(2.0 * vx2_int / dos)
    gamma_band = np.sqrt(vx2_int / vz2_int)
    V_uc = a_in**2 * params["c"]
    wp_bare_eV = np.sqrt(E2_EPS0_EV_A * vx2_int / V_uc)
    return dict(mu=mu, dos=dos, vF_rms=vF_rms, gamma_band=gamma_band, wp_bare_eV=wp_bare_eV)


print("\nBeen et al. (2002.12300) Table 1 Ni 3d_{x^2-y^2} band metrics (192x192x32, checked vs 256x256x48):")
been_results = {}
for R in ["La", "Pr", "Nd"]:
    res_p03 = compute_been_ni_properties(been_Ni[R], p_hole=0.03, Nxy=192, Nz=32)
    res_p09 = compute_been_ni_properties(been_Ni[R], p_hole=0.09, Nxy=192, Nz=32)
    res_p09_hi = compute_been_ni_properties(been_Ni[R], p_hole=0.09, Nxy=256, Nz=48)
    assert abs(res_p09["dos"] - res_p09_hi["dos"]) / res_p09["dos"] < 5e-4
    assert abs(res_p09["wp_bare_eV"] - res_p09_hi["wp_bare_eV"]) / res_p09["wp_bare_eV"] < 5e-4
    been_results[R] = (res_p03, res_p09)
    print(f"  {R}NiO2 | p=0.03: N(EF)={res_p03['dos']:.3f}/eV, vF={res_p03['vF_rms']:.2f} eV*A, "
          f"wp_bare={res_p03['wp_bare_eV']:.2f} eV, gamma_d={res_p03['gamma_band']:.2f}")
    print(f"         | p=0.09: N(EF)={res_p09['dos']:.3f}/eV, vF={res_p09['vF_rms']:.2f} eV*A, "
          f"wp_bare={res_p09['wp_bare_eV']:.2f} eV, gamma_d={res_p09['gamma_band']:.2f}")

# Fractional spread across La -> Pr -> Nd at p=0.09
wp_vals = [been_results[R][1]["wp_bare_eV"] for R in ["La", "Pr", "Nd"]]
vF_vals = [been_results[R][1]["vF_rms"] for R in ["La", "Pr", "Nd"]]
print(f"  Across La->Pr->Nd (p=0.09): wp_bare spread = {(max(wp_vals)-min(wp_vals))/np.mean(wp_vals)*100:.1f}%, "
      f"vF spread = {(max(vF_vals)-min(vF_vals))/np.mean(vF_vals)*100:.1f}%")

# 1C. Sun et al., Sci. Adv. 11, eadr5116 (2025) [arXiv:2403.07344], Eqs. (3)-(5) & Table S1
# Two-orbital ds model (Ni 3d_{x^2-y^2} + interstitial s)
def eval_sun_ds(mu, N=80, sigma=0.025, dEds=0.0):
    td100, td110, td200 = -0.384, 0.053, -0.057
    Eds = 1.077 + dEds
    ts100, ts110, ts101, ts111, ts001 = 0.004, -0.050, -0.199, 0.077, -0.126
    tds100, tds200 = 0.088, 0.028

    k = np.linspace(-np.pi, np.pi, N, endpoint=False)
    kx, ky, kz = np.meshgrid(k, k, k, indexing="ij")
    cx, cy, cz = np.cos(kx), np.cos(ky), np.cos(kz)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)

    ed = 2.0 * td100 * (cx + cy) + 4.0 * td110 * cx * cy + 2.0 * td200 * (c2x + c2y)
    es = (Eds + 2.0 * ts100 * (cx + cy) + 2.0 * ts001 * cz + 4.0 * ts110 * cx * cy
          + 4.0 * ts101 * (cx + cy) * cz + 8.0 * ts111 * cx * cy * cz)
    Vmag2 = (2.0 * tds100 * (cx - cy) + 2.0 * tds200 * (c2x - c2y))**2 * (2.0 + 2.0 * cz)

    avg = 0.5 * (ed + es)
    diff = 0.5 * (ed - es)
    rad = np.sqrt(diff**2 + Vmag2)
    E1 = avg - rad - mu
    E2 = avg + rad - mu

    # Ni d_{x^2-y^2} weight in lower band E1: when ed < es (diff < 0), E1 is mainly d -> wd1 > 0.5
    wd1 = 0.5 * (1.0 - np.where(rad > 1e-12, diff / rad, 0.0))
    wd2 = 1.0 - wd1

    T_sm = 0.010
    f1 = fermi_dirac(E1 / T_sm)
    f2 = fermi_dirac(E2 / T_sm)
    n_tot = 2.0 * (np.mean(f1) + np.mean(f2))
    # Interstitial-s electron pocket around A=(pi,pi,pi) where E1<0 and s-character dominates (wd1<0.5)
    n_beta = 2.0 * np.mean(f1 * (wd1 < 0.5))
    # Alpha hole doping relative to half-filled Ni 3d^9
    n_alpha_e = 2.0 * (np.mean(f1 * (wd1 >= 0.5)) + np.mean(f2))
    p_alpha = 1.0 - n_alpha_e
    es_G = Eds + 4.0 * ts100 + 2.0 * ts001 + 4.0 * ts110 + 8.0 * ts101 + 8.0 * ts111 - mu
    es_A = Eds - 4.0 * ts100 - 2.0 * ts001 + 4.0 * ts110 + 8.0 * ts101 - 8.0 * ts111 - mu

    w1 = np.exp(-0.5 * (E1 / sigma) ** 2) / (np.sqrt(2.0 * np.pi) * sigma)
    w2 = np.exp(-0.5 * (E2 / sigma) ** 2) / (np.sqrt(2.0 * np.pi) * sigma)
    dos_tot = 2.0 * np.mean(w1 + w2)
    dos_d = 2.0 * np.mean(wd1 * w1 + wd2 * w2)
    dos_s = 2.0 * np.mean((1.0 - wd1) * w1 + (1.0 - wd2) * w2)

    dk = 2.0 * np.pi / N
    a_A, c_A = 3.905, 3.369
    vx1 = (np.roll(E1, -1, 0) - np.roll(E1, 1, 0)) / (2.0 * dk) * a_A
    vx2 = (np.roll(E2, -1, 0) - np.roll(E2, 1, 0)) / (2.0 * dk) * a_A
    vz1 = (np.roll(E1, -1, 2) - np.roll(E1, 1, 2)) / (2.0 * dk) * c_A
    vz2 = (np.roll(E2, -1, 2) - np.roll(E2, 1, 2)) / (2.0 * dk) * c_A

    vx2_tot = 2.0 * np.mean(w1 * vx1**2 + w2 * vx2**2)
    vz2_tot = 2.0 * np.mean(w1 * vz1**2 + w2 * vz2**2)
    vx2_d = 2.0 * np.mean(w1 * wd1 * vx1**2 + w2 * wd2 * vx2**2)
    vz2_d = 2.0 * np.mean(w1 * wd1 * vz1**2 + w2 * wd2 * vz2**2)
    V_uc = a_A**2 * c_A
    wp_tot = np.sqrt(E2_EPS0_EV_A * vx2_tot / V_uc)
    wp_d = np.sqrt(E2_EPS0_EV_A * vx2_d / V_uc)
    gamma_tot = np.sqrt(vx2_tot / vz2_tot)
    gamma_d = np.sqrt(vx2_d / vz2_d)
    return dict(n_tot=n_tot, n_beta=n_beta, p_alpha=p_alpha, es_G=es_G, es_A=es_A,
                dos_tot=dos_tot, dos_d=dos_d, dos_s=dos_s, wp_tot=wp_tot, wp_d=wp_d,
                gamma_tot=gamma_tot, gamma_d=gamma_d)


print("\nSun et al. (2403.07344) Table S1 ds-model (N=80^3):")
for label, n_t, dEds in [
    ("Undoped bare (n=1.00)", 1.00, 0.0),
    ("Undoped Gamma-lifted (+0.15 eV, ARPES-like)", 1.00, 0.15),
    ("x=0.05 (n=0.95)", 0.95, 0.0),
    ("x=0.20 (n=0.80, matches 2403.07344)", 0.80, 0.0),
]:
    mu_s = brentq(lambda m: eval_sun_ds(m, N=48, dEds=dEds)["n_tot"] - n_t, -0.8, 0.6)
    r = eval_sun_ds(mu_s, N=80, dEds=dEds)
    # Verify Luttinger charge conservation: p_alpha - n_beta == 1 - n_tot
    assert abs((r["p_alpha"] - r["n_beta"]) - (1.0 - r["n_tot"])) < 1e-12
    print(f"  {label:44s}: n_beta={r['n_beta']:.4f}, p_alpha={r['p_alpha']:.4f}, "
          f"es(G)={r['es_G']:+.3f} eV, es(A)={r['es_A']:+.3f} eV, "
          f"N(EF)={r['dos_tot']:.2f} (d:{r['dos_d']:.2f}, s:{r['dos_s']:.2f}), "
          f"wp_tot={r['wp_tot']:.2f} eV, gamma_d={r['gamma_d']:.2f}")


# =============================================================================
# SECTION 2: Discrete Layered Thomas-Fermi-Poisson Electrostatics & ARPES
#            Luttinger Charge-Balance Audit
# =============================================================================
print_header("SECTION 2: Discrete Layered Thomas-Fermi Screening & Luttinger Audit")

a_m = 3.905e-10
c_Pr_m = 3.320e-10
E_C0_eV = (E_CHG**2 * c_Pr_m / (EPS0 * a_m**2)) / E_CHG  # e^2 c / (eps0 a^2) in eV
print(f"Bare interlayer electrostatic charging scale E_C0 = e^2 c / (eps0 a^2) = {E_C0_eV:.3f} eV")


def solve_finite_slab_TF(N_layers, eta, sigma_bottom=0.0, sigma_top=0.0):
    """
    Solve discrete layered Thomas-Fermi-Poisson matrix for N_layers metallic NiO2 planes
    with negative external polar sheet densities -e*sigma_bottom/a^2 (at z=-c/2) and
    -e*sigma_top/a^2 (at z=(N-1/2)c), inducing positive holes dp_j per unit cell
    (surface charge +e*dp_j/a^2; global neutrality sum_j dp_j = sigma_bottom + sigma_top).

    Discrete Gauss's law across plane j carrying surface charge +e*dp_j/a^2 gives:
      E_{j+1/2} - E_{j-1/2} = +(e / (eps0 eps_c a^2)) dp_j
    With E_{j+1/2} = -(phi_{j+1}-phi_j)/c, E_{-1/2} = -(e/(eps0 eps_c a^2)) sigma_bottom,
    E_{N-1/2} = +(e/(eps0 eps_c a^2)) sigma_top, and dp_j = -N_2D * e * (phi_j - phi_ref):
      Layer 0 (j=0):         (phi_1 - phi_0) - eta * (phi_0 - phi_ref) = +(E_C0/(e*eps_c)) * sigma_bottom
      Interior (0<j<N-1):    (phi_{j+1} - 2 phi_j + phi_{j-1}) - eta * (phi_j - phi_ref) = 0
      Top layer (j=N-1):     (phi_{N-2} - phi_{N-1}) - eta * (phi_{N-1} - phi_ref) = +(E_C0/(e*eps_c)) * sigma_top
    Written directly in terms of dp_j (since phi_j - phi_ref = -dp_j / (e N_2D)):
      j=0:         dp_1 - (1 + eta) dp_0 = -eta * sigma_bottom
      0<j<N-1:     dp_{j+1} - (2 + eta) dp_j + dp_{j-1} = 0
      j=N-1:       dp_{N-2} - (1 + eta) dp_{N-1} = -eta * sigma_top
    Summing all N rows gives: -eta * sum_j dp_j = -eta * (sigma_bottom + sigma_top),
    guaranteeing global charge neutrality!
    """
    M = np.zeros((N_layers, N_layers))
    rhs = np.zeros(N_layers)
    for j in range(N_layers):
        if j == 0:
            M[j, j] = -(1.0 + eta)
            M[j, j + 1] = 1.0
            rhs[j] = -eta * sigma_bottom
        elif j == N_layers - 1:
            M[j, j - 1] = 1.0
            M[j, j] = -(1.0 + eta)
            rhs[j] = -eta * sigma_top
        else:
            M[j, j - 1] = 1.0
            M[j, j] = -(2.0 + eta)
            M[j, j + 1] = 1.0
    dp = np.linalg.solve(M, rhs)
    assert abs(np.sum(dp) - (sigma_bottom + sigma_top)) < 1e-12
    return dp


print("\n2A. Spacer experiment attenuation (20 uc PrNiO2 / 3 uc Pr0.97Ca0.03NiO2 / STO, 2607.16684):")
# Parameter sweep spanning bare DFT N_2D=1.2/eV to DMFT-renormalized (m*/m=2-3) N_2D=3.6/eV
# and background interlayer dielectric constant eps_c in [5, 20]
r_min, r_max = 1.0, 0.0
lam_min, lam_max = 1e9, 0.0
avg11_uncomp_max = 0.0
avg11_goodge_max = 0.0

for N2D in [1.2, 2.5, 3.6]:
    for eps_c in [5.0, 10.0, 20.0]:
        eta = (E_C0_eV / eps_c) * N2D
        # Semi-infinite analytical decay factor
        r = 1.0 + 0.5 * eta - np.sqrt(eta + 0.25 * eta**2)
        lam_uc = -1.0 / np.log(r)
        # Verify against 23-uc finite slab matrix (3 uc spacer + 20 uc PrNiO2)
        dp_uncomp = solve_finite_slab_TF(23, eta, sigma_bottom=0.5, sigma_top=0.0)
        dp_goodge = solve_finite_slab_TF(23, eta, sigma_bottom=0.05, sigma_top=0.0)
        # Check analytical vs matrix fraction penetrating past j=0,1,2 (i.e. j>=3)
        frac_mat = np.sum(dp_uncomp[3:]) / 0.5
        # Closed-form semi-infinite sum_{j>=3} dp_j / sigma_0:
        # Since r^2 - (2+eta)r + 1 = 0 => eta = (1-r)^2/r, we have 1 + eta - r = (1-r)/r,
        # hence dp_0 = sigma_0 * eta / ((1-r)/r) = sigma_0 * (1-r), and sum_{j>=3} dp_j / sigma_0 = r^3.
        assert abs(frac_mat - r**3) < 1e-8, f"Mismatch {frac_mat} vs {r**3}"
        avg11_u = np.mean(dp_uncomp[3:14])  # 11 uc ~ d_sc = 3.56 nm
        avg11_g = np.mean(dp_goodge[3:14])
        r_min, r_max = min(r_min, r), max(r_max, r)
        lam_min, lam_max = min(lam_min, lam_uc), max(lam_max, lam_uc)
        avg11_uncomp_max = max(avg11_uncomp_max, avg11_u)
        avg11_goodge_max = max(avg11_goodge_max, avg11_g)
        print(f"  N2D={N2D:.1f}/eV, eps_c={eps_c:4.1f}: eta={eta:5.2f}, r={r:.4f}/uc, "
              f"lam_TF={lam_uc:.2f} uc ({lam_uc*3.32:.2f} A), r^3={r**3:.2e}, "
              f"<dp>_11uc(0.5e)={avg11_u:.2e}, <dp>_11uc(0.05e)={avg11_g:.2e}")

print(f"  SUMMARY bounds: lam_TF in [{lam_min:.2f}, {lam_max:.2f}] uc ([{lam_min*3.32:.2f}, {lam_max*3.32:.2f}] A), "
      f"max <dp>_11uc(uncomp 0.5e) = {avg11_uncomp_max:.2e}, max <dp>_11uc(Goodge 0.05e) = {avg11_goodge_max:.2e}")
assert avg11_uncomp_max < 7e-4
assert avg11_goodge_max < 7e-5

# 2B. Universal +0.06 ARPES Luttinger Charge-Balance Audit & Surface Polar Modeling
print("\n2B. ARPES Luttinger Charge-Balance Audit (2403.07448, 2507.04378, 2607.16684 vs 2403.07344):")
arpes_cases = [
    ("LaNiO2 (Ding 2403.07448)",         0.00, 0.09, 0.03),
    ("NdNiO2 (Li 2507.04378)",           0.00, 0.09, 0.03),
    ("PrNiO2 (Li 2607.16684)",           0.00, 0.09, 0.03),
    ("Pr0.95Ca0.05NiO2 (Li 2607.16684)", 0.05, 0.14, 0.025),
    ("La0.8Ca0.2NiO2 (Ding 2403.07448)", 0.20, 0.28, 0.02),
    ("La0.8Sr0.2NiO2 (Sun 2403.07344)",  0.20, 0.224, 0.026),
]
for label, x_div, p_a, n_b in arpes_cases:
    d_lutt = p_a - n_b - x_div
    print(f"  {label:35s}: x={x_div:.2f}, p_alpha={p_a:.3f}, n_beta={n_b:.3f} -> "
          f"Delta_Lutt = p_alpha - n_beta - x = {d_lutt:+.3f} holes/Ni")

# Surface polar screening into VUV-ARPES (lambda_IMFP = 5 A) vs SX-ARPES (lambda_IMFP = 15 A)
print("\n  Surface polar accumulation needed to explain Delta_Lutt = +0.06 in VUV-ARPES (lam_IMFP=5 A):")
for N2D, eps_c in [(2.5, 10.0), (1.2, 10.0), (3.6, 10.0), (2.5, 20.0)]:
    eta = (E_C0_eV / eps_c) * N2D
    dp_unit = solve_finite_slab_TF(20, eta, sigma_bottom=0.0, sigma_top=1.0)[::-1]  # index 0 = top surface
    j_arr = np.arange(20)
    w_vuv = np.exp(-j_arr * 3.32 / 5.0)
    w_sx = np.exp(-j_arr * 3.32 / 15.0)
    f_vuv = np.sum(dp_unit * w_vuv) / np.sum(w_vuv)
    f_sx = np.sum(dp_unit * w_sx) / np.sum(w_sx)
    sigma_req = 0.06 / f_vuv
    dp_sx_pred = sigma_req * f_sx
    dp_layer2 = sigma_req * dp_unit[2]
    print(f"    N2D={N2D:.1f}, eps_c={eps_c:4.1f}: sigma_surf={sigma_req:.3f} e/uc "
          f"({sigma_req/0.5*100:.1f}% of 0.5e polar mismatch) -> "
          f"<dp>_VUV=0.060, <dp>_SX(15A)={dp_sx_pred:.3f}, dp(layer j=2)={dp_layer2:.2e}")


# =============================================================================
# SECTION 3: Multi-Probe Excess Apical Oxygen Bounds (XAS, XRD, Progressive H-Red)
# =============================================================================
print_header("SECTION 3: Apical Oxygen Bounds (XAS 2410.02007/2011.00595, XRD, Fig. 6)")

# 3A. Parzyck 2410.02007 Fig. 3(e) XAS excess weight y = A2/(A1+A2) vs rho_res
# Reference Nd1-xSrxNiO2 curve (Rossi 2011.00595 + Li 2003.08506, dashed grey in 2410.02007 Fig. 3e)
sr_ref_x = np.array([0.000, 0.125, 0.225])
sr_ref_y = np.array([0.000, 0.115, 0.165])
sr_ref_rho = np.array([2.38, 0.90, 0.25])  # mOhm*cm
res_sr = stats.linregress(sr_ref_y, sr_ref_rho)
slope_sr, corr_sr, p_sr = res_sr.slope, res_sr.rvalue, res_sr.pvalue
dy_dx_avg = stats.linregress(sr_ref_x, sr_ref_y).slope

# Complete N=22 NdNiO2 ensemble parsed directly from vector EPS coordinates of Parzyck 2410.02007 Fig. 3(e)
# Columns: (kind, y = A2/(A1+A2), rho_res [mOhm*cm])
nno_xas_all = [
    ("STO_SC",     0.0208, 0.3134), ("STO_SC",     0.1270, 0.8410), ("STO_SC",     0.1236, 1.2054),
    ("STO_SC",     0.0991, 0.5478), ("STO_SC",     0.0266, 0.4306),
    ("LSAT_SC",    0.0585, 0.2828), ("LSAT_SC",    0.0286, 0.2139),
    ("STO_nonSC",  0.3208, 1.4423), ("STO_nonSC",  0.1508, 0.7925), ("STO_nonSC",  0.1052, 0.6141),
    ("STO_nonSC",  0.0943, 1.8704), ("STO_nonSC",  0.2009, 0.6447), ("STO_nonSC",  0.2261, 0.5733),
    ("STO_nonSC",  0.2734, 0.5937), ("STO_nonSC",  0.1621, 0.5580), ("STO_nonSC",  0.1154, 1.5927),
    ("STO_nonSC",  0.1781, 0.6090), ("STO_nonSC",  0.2830, 1.0906), ("STO_nonSC",  0.0402, 0.3668),
    ("STO_nonSC",  0.0892, 0.3311),
    ("LSAT_nonSC", 0.0374, 1.0396), ("LSAT_nonSC", 0.0276, 0.7898),
]
xas_kinds = np.array([p[0] for p in nno_xas_all])
y_all = np.array([p[1] for p in nno_xas_all])
rho_all = np.array([p[2] for p in nno_xas_all])
m_sc_xas = np.char.endswith(xas_kinds, "_SC")
y_sc = y_all[m_sc_xas]
rho_sc = rho_all[m_sc_xas]

res_nno = stats.linregress(y_sc, rho_sc)
tcrit_sc = stats.t.ppf(0.975, len(y_sc) - 2)
ci_nno_lo = res_nno.slope - tcrit_sc * res_nno.stderr
ci_nno_hi = res_nno.slope + tcrit_sc * res_nno.stderr
sp_all, p_sp_all = stats.spearmanr(y_all, rho_all)
_, p_mw_sc = stats.mannwhitneyu(y_sc, y_all[~m_sc_xas], alternative="less")

y_min_sto_sc = 0.0208
y_min_lsat_sc = 0.0286
print(f"XAS calibration (Nd1-xSrxNiO2, 2410.02007 Fig. 3e / 2011.00595):")
print(f"  dy/dx = {dy_dx_avg:.3f}; d(rho_res)/dy = {slope_sr:+.2f} +/- {res_sr.stderr:.2f} mOhm*cm "
      f"(Pearson r = {corr_sr:+.3f}, p = {p_sr:.4f})")
print(f"Superconducting NdNiO2 ensemble (2410.02007 Fig. 3e vector data, n={len(y_sc)}):")
print(f"  d(rho_res)/dy = {res_nno.slope:+.2f} +/- {res_nno.stderr:.2f} mOhm*cm "
      f"(95% CI [{ci_nno_lo:+.2f}, {ci_nno_hi:+.2f}], r = {res_nno.rvalue:+.3f}, p = {res_nno.pvalue:.4f}) -- OPPOSITE SIGN!")
print(f"All NdNiO2 films (n={len(y_all)}): Spearman rho_S = {sp_all:+.3f} (p = {p_sp_all:.4f}); "
      f"SC mean y={y_sc.mean():.4f} vs nonSC {y_all[~m_sc_xas].mean():.4f} (Mann-Whitney p = {p_mw_sc:.4f})")
print(f"  Cleanest SC STO film (y={y_min_sto_sc:.4f}): upper bound 2*delta_mobile <= y/(dy/dx) = {y_min_sto_sc/dy_dx_avg:.3f} "
      f"(delta <= {y_min_sto_sc/(2*dy_dx_avg):.3f})")
print(f"  Cleanest/highest-Tc LSAT film (y={y_min_lsat_sc:.4f}): upper bound 2*delta_mobile <= {y_min_lsat_sc/dy_dx_avg:.3f} "
      f"(delta <= {y_min_lsat_sc/(2*dy_dx_avg):.3f})")
assert slope_sr < -10.0 and res_nno.slope > +4.0 and ci_nno_lo > 0.0 and res_nno.pvalue < 0.02
assert sp_all > 0.40 and p_sp_all < 0.05 and p_mw_sc < 0.03

# 3B. XRD c-axis Vegard bound (RNiO2 -> RNiO3)
dc_Pr = 3.750 - 3.320  # 0.430 A (2607.16684)
dc_Nd = 3.736 - 3.285  # 0.451 A (2401.07129, 2410.02007)
print(f"\nXRD c-axis Vegard bound (for |Delta c| <= 0.005-0.010 A):")
print(f"  PrNiO2 (dc=0.430 A/O): delta_bulk <= {0.005/dc_Pr:.3f} to {0.010/dc_Pr:.3f}")
print(f"  NdNiO2 (dc=0.451 A/O): delta_bulk <= {0.005/dc_Nd:.3f} to {0.010/dc_Nd:.3f}")


# =============================================================================
# SECTION 4: Geometry-Invariant Scattering Scale T_imp = rho_0 / (d rho / dT)
#            Across All 6 Parent Datasets + Progressive Over-Reduction Analysis
# =============================================================================
print_header("SECTION 4: Conducting-Fraction Invariance T_imp = rho_0 / A Across Groups")

# Reference intrinsic slope A_int ~ 1.00 uOhm*cm/K (2607.16684 stoich PrNiO2 & 2203.02580 LSAT/LSCO ~1.07-1.12)
A_INT_REF = 1.00  # uOhm*cm/K


def calc_Timp(rho_low, T_low, rho_high, T_high):
    """Linear extrapolation rho(T) = rho_0 + A * T -> T_imp = rho_0 / A, f_eff = A_INT_REF / A."""
    A_mOhm_K = (rho_high - rho_low) / (T_high - T_low)
    A_uOhm_K = A_mOhm_K * 1e3
    rho0 = rho_low - A_mOhm_K * T_low
    T_imp = rho0 / A_mOhm_K
    RRR = rho_high / rho_low
    f_eff = A_INT_REF / A_uOhm_K
    rho0_int = rho0 * f_eff
    return dict(A_uOhm_K=A_uOhm_K, rho0=rho0, T_imp=T_imp, RRR=RRR, f_eff=f_eff, rho0_int=rho0_int)


# 4A. Sahib et al. (2410.16147) Fig. 1(b): 10 zero-resistance STO6uc/PrNiO2//STO films
# (rho(20K), rho(300K)) in mOhm*cm, read from FIG1NEW.png (linear regime ~50-300 K; rho_min~rho(20K))
sahib_films = [
    (0.61, 2.15), (0.87, 2.52), (0.91, 3.08), (1.63, 5.66), (2.10, 6.65),
    (2.66, 8.20), (2.95, 9.25), (2.97, 9.48), (3.92, 10.75), (4.08, 11.45),
]
sahib_Timps, sahib_RRRs, sahib_feffs = [], [], []
print("4A. Sahib et al. (2410.16147) 10 zero-resistance STO6uc-PrNiO2 films:")
for i, (r20, r300) in enumerate(sahib_films, 1):
    # Linear fit over [40 K, 300 K] where rho(40K) ~ rho(20K) (flat plateau before SC drop)
    st = calc_Timp(r20, 40.0, r300, 300.0)
    sahib_Timps.append(st["T_imp"])
    sahib_RRRs.append(st["RRR"])
    sahib_feffs.append(st["f_eff"])
    print(f"  Film {i:2d}: rho(20K)={r20:4.2f} ({r20/0.857:4.2f} rho_Q), rho(300K)={r300:5.2f}, "
          f"RRR={st['RRR']:.2f}, A={st['A_uOhm_K']:5.2f} uOhm*cm/K, "
          f"T_imp={st['T_imp']:5.1f} K, f_eff={st['f_eff']:.3f}")

sahib_Timp_mean, sahib_Timp_std = np.mean(sahib_Timps), np.std(sahib_Timps, ddof=1)
sahib_RRR_mean, sahib_RRR_std = np.mean(sahib_RRRs), np.std(sahib_RRRs, ddof=1)
sahib_rho20 = np.array([x[0] for x in sahib_films])
sahib_rho_cv = np.std(sahib_rho20, ddof=1) / np.mean(sahib_rho20) * 100.0
sahib_Timp_min = np.array([t + 40.0 for t in sahib_Timps])  # rho_min / A
print(f"  COLLAPSE across {sahib_rho20.max()/sahib_rho20.min():.1f}x span in rho(20K) "
      f"({sahib_rho20.min()/0.857:.2f} to {sahib_rho20.max()/0.857:.2f} rho_Q, raw CV={sahib_rho_cv:.1f}%):")
print(f"    RRR(300K/20K) = {sahib_RRR_mean:.2f} +/- {sahib_RRR_std:.2f} (CV={sahib_RRR_std/sahib_RRR_mean*100:.1f}%)")
print(f"    T_imp (lin intercept rho0/A) = {sahib_Timp_mean:.1f} +/- {sahib_Timp_std:.1f} K "
      f"(CV={sahib_Timp_std/sahib_Timp_mean*100:.1f}%)")
print(f"    T_imp_min (rho_min/A)        = {np.mean(sahib_Timp_min):.1f} +/- {np.std(sahib_Timp_min, ddof=1):.1f} K "
      f"(CV={np.std(sahib_Timp_min, ddof=1)/np.mean(sahib_Timp_min)*100:.1f}%)")
assert sahib_RRR_std / sahib_RRR_mean < 0.10
assert sahib_Timp_std / sahib_Timp_mean < 0.20
assert sahib_rho_cv > 50.0

# 4B. Cross-compound parent & dilute-doped comparison
print("\n4B. Cross-compound T_imp = rho_0 / A comparison across La, Pr, Nd:")
cross_films = [
    # (label, rho_low, T_low, rho_high, T_high, status)
    ("PrNiO2 stoich (Li 2607.16684 Fig.1b)",        0.140, 30.0, 0.310, 200.0, "Zero-R Tc0~7 K"),
    ("Pr0.98NiO2 off-st (Li 2607.16684 Fig.1b)",    0.610, 45.0, 1.380, 200.0, "Partial drop (upturn)"),
    ("Pr1.02NiO2 off-st (Li 2607.16684 Fig.1b)",    0.990, 45.0, 1.870, 200.0, "Partial drop (upturn)"),
    ("Pr0.99Sr0.01NiO2 (Li 2607.16684 Fig.2e)",     0.300, 25.0, 0.920, 200.0, "Zero-R Tc0~2-3.5 K"),
    ("Pr0.98Sr0.02NiO2 (Li 2607.16684 Fig.2e)",     0.190, 25.0, 0.570, 200.0, "Partial drop"),
    ("Pr0.97Sr0.03NiO2 (Li 2607.16684 Fig.2e)",     0.105, 25.0, 0.390, 200.0, "NON-SC (cleaner!)"),
    ("Pr0.97Ca0.03NiO2 (Li 2607.16684 Fig.2f)",     0.110, 25.0, 0.240, 200.0, "NON-SC"),
    ("NdNiO2/LSAT #1 (Parzyck 2410.02007 Fig.1a)",  0.210, 30.0, 0.670, 300.0, "Partial Tc_on=11 K"),
    ("NdNiO2/LSAT #2 (Parzyck 2410.02007 Fig.1a)",  0.240, 30.0, 0.720, 300.0, "Partial Tc_on=10.7 K"),
    ("NdNiO2/STO green (Parzyck 2410.02007 Fig.1a)",0.340, 30.0, 0.900, 300.0, "Partial Tc_on~7.5 K"),
    ("NdNiO2/STO outlier (Parzyck Fig.1a brown)",   1.050, 30.0, 2.400, 300.0, "Partial (1.44 rho_Q!)"),
    ("NdNiO2/STO N2 (Zhang 2508.12974 Fig.1c)",     0.245, 35.0, 0.395, 150.0, "NON-SC (upturn)"),
    ("LaNiO2/STO opt (Osada 2105.13494 Fig.2a)",    0.320, 20.0, 0.650, 300.0, "Incomplete drop ~1-2 K"),
]
for label, rl, tl, rh, th, status in cross_films:
    st = calc_Timp(rl, tl, rh, th)
    print(f"  {label:45s}: rho_l={rl:.3f}, A={st['A_uOhm_K']:5.2f}, "
          f"T_imp={st['T_imp']:5.1f} K, rho0_int={st['rho0_int']*1e3:5.1f} uOhm*cm | {status}")

# 4C. Progressive atomic-H reduction sequence (Parzyck 2410.02007 Fig. 6a-b, vector-parsed EPS)
# Columns: (label, T_up [K], rho_min, rho_20K, rho_299K, rho_15K, rho_10K, rho_2K [all mOhm*cm])
print("\n4C. Disentangling Progressive Atomic-H Reduction (Parzyck 2410.02007 Fig. 6a-b, vector EPS):")
prog_red = [
    ("T0 = 14.0 m",          20.22, 0.2694, 0.2696, 1.1004, 0.2737, 0.2813, 0.2660),
    ("T0 +  1.0 m",          19.44, 0.2867, 0.2867, 1.1447, 0.2894, 0.2958, 0.2568),
    ("T0 +  2.0 m",          18.67, 0.2821, 0.2821, 1.0787, 0.2852, 0.2912, 0.2121),
    ("T0 +  3.5 m (opt)",    19.82, 0.2489, 0.2489, 1.0097, 0.2519, 0.2568, 0.2392),
    ("T0 +  5.5 m",          19.82, 0.2729, 0.2738, 1.0580, 0.2777, 0.2856, 0.2275),
    ("T0 +  7.5 m",          23.34, 0.2592, 0.2603, 1.0218, 0.2642, 0.2718, 0.2530),
    ("T0 + 10.5 m (quench)", 24.11, 0.2902, 0.2933, 1.1720, 0.3009, 0.3125, 0.3360),
]
prog_stats = []
for label, tup, rmin, r20, r299, r15, r10, r2 in prog_red:
    st = calc_Timp(r20, 20.0, r299, 299.0)
    u15 = (r15 - rmin) / r15
    u10 = (r10 - rmin) / r10
    rmin_int = rmin * st["f_eff"] * 1e3  # uOhm*cm
    r10_int = r10 * st["f_eff"] * 1e3    # uOhm*cm
    r2_int = r2 * st["f_eff"] * 1e3      # uOhm*cm
    prog_stats.append(dict(label=label, st=st, tup=tup, u15=u15, u10=u10,
                           rmin_int=rmin_int, r10_int=r10_int, r2_int=r2_int))
    print(f"  {label:20s}: r_min={rmin:.4f}, r(300K)={r299:.4f}, RRR={st['RRR']:.2f}, "
          f"A={st['A_uOhm_K']:.2f}, T_imp={st['T_imp']:4.1f} K | "
          f"T_up={tup:4.1f} K, u(15K)={u15*100:4.2f}%, u(10K)={u10*100:4.2f}%, r2_int={r2_int:5.1f}")

prog_RRRs = np.array([p["st"]["RRR"] for p in prog_stats])
prog_Timps = np.array([p["st"]["T_imp"] for p in prog_stats])
u15_T0 = prog_stats[0]["u15"]
u15_min = prog_stats[1]["u15"]
u15_opt = prog_stats[3]["u15"]
u15_end = prog_stats[6]["u15"]
u10_T0 = prog_stats[0]["u10"]
u10_opt = prog_stats[3]["u10"]
u10_end = prog_stats[6]["u10"]
d_rho_lo_int_10 = prog_stats[6]["r2_int"] - prog_stats[3]["r10_int"]    # 12.5 uOhm*cm
d_rho_lo_int_min = prog_stats[6]["r2_int"] - prog_stats[3]["rmin_int"]  # 15.4 uOhm*cm

print(f"  High-T invariance across all 7 steps: RRR = {prog_RRRs.mean():.2f} +/- {prog_RRRs.std(ddof=1):.2f} "
      f"(CV={prog_RRRs.std(ddof=1)/prog_RRRs.mean()*100:.1f}%), "
      f"T_imp = {prog_Timps.mean():.1f} +/- {prog_Timps.std(ddof=1):.1f} K "
      f"(CV={prog_Timps.std(ddof=1)/prog_Timps.mean()*100:.1f}%)")
print(f"  V-shaped f_eff-invariant low-T upturn:")
print(f"    u(15K): {u15_T0*100:.2f}% (T0) -> {u15_min*100:.2f}% (+1.0m, min) -> {u15_opt*100:.2f}% (+3.5m) -> "
      f"{u15_end*100:.2f}% (+10.5m, {u15_end/u15_min:.2f}x min, {u15_end/u15_opt:.2f}x opt)")
print(f"    u(10K): {u10_T0*100:.2f}% (T0) -> {u10_opt*100:.2f}% (+3.5m) -> {u10_end*100:.2f}% (+10.5m, {u10_end/u10_opt:.2f}x); "
      f"T_up: 20.2 -> 18.7 -> 24.1 K")
print(f"  f_eff-normalized low-T resistivity increment (+3.5m opt -> +10.5m quenched): "
      f"d_rho_int = {d_rho_lo_int_10:.1f} uOhm*cm (vs 10K opt; {d_rho_lo_int_min:.1f} uOhm*cm vs r_min opt)")
assert prog_RRRs.std(ddof=1) / prog_RRRs.mean() < 0.03
assert u15_min < u15_T0 and u15_end > 3.5 * u15_min and u10_end > 2.2 * u10_opt


# =============================================================================
# SECTION 5: THz-Calibrated Optical Spectral Weight & Abrikosov-Gor'kov Bounds
#            (Cheng 2310.02586; Harvey 2201.12971; Li 2607.16684; Parzyck 2410.02007)
# =============================================================================
print_header("SECTION 5: THz Drude Calibration & Abrikosov-Gor'kov Pair-Breaking Bounds")

gamma_D_Hz = 3.3e12  # Cheng 2310.02586: 1/(2*pi*tau_n) = 3.3 THz at 20 K
tau_tr_Cheng = 1.0 / (2.0 * np.pi * gamma_D_Hz)
Gamma_tr_Cheng_eV = (HBAR / (2.0 * tau_tr_Cheng)) / E_CHG
Gamma_tr_Cheng_K = Gamma_tr_Cheng_eV * E_CHG / K_B
sigma0_Cheng = 9.5e5  # S/m (9.5 x 10^3 Ohm^-1 cm^-1, Cheng Fig. 1c inset)
rho0_Cheng_uOhm = 1.0 / (9.5e3) * 1e6  # 105.26 uOhm*cm
wp_exp_eV = HBAR * np.sqrt(sigma0_Cheng / (EPS0 * tau_tr_Cheng)) / E_CHG
Z_opt_avg = (wp_exp_eV / np.mean(wp_vals))**2
lam_clean_nm = (HBAR * C_LIGHT / (wp_exp_eV * E_CHG)) * 1e9
gamma_per_uOhm = Gamma_tr_Cheng_K / rho0_Cheng_uOhm  # K / (uOhm*cm)

# Check Cheng's own dirty-limit ratio l/xi = pi * tau * Delta / hbar (2Delta = 1.2 THz)
Delta_Cheng_Hz = 0.6e12  # Delta/h = 0.6 THz -> 2Delta = 1.2 THz (5.0 meV)
l_over_xi_Cheng = np.pi * tau_tr_Cheng * (2.0 * np.pi * Delta_Cheng_Hz)

print(f"Cheng et al. (2310.02586) Nd0.85Sr0.15NiO2/LSAT (Tc=17 K, T0=15 K):")
print(f"  gamma_D = 3.3 THz -> tau_tr = {tau_tr_Cheng*1e15:.2f} fs, "
      f"Gamma_tr = hbar/(2*tau_tr) = {Gamma_tr_Cheng_eV*1e3:.2f} meV ({Gamma_tr_Cheng_K:.2f} K)")
print(f"  sigma_1(20K, 0) = 9.5e3 S/cm (rho0 = {rho0_Cheng_uOhm:.1f} uOhm*cm) -> "
      f"hbar*wp_exp = {wp_exp_eV:.3f} eV")
print(f"  Drude spectral weight renormalization Z_opt = (wp_exp/wp_bare)^2 = {Z_opt_avg:.4f} "
      f"(wp_bare = {np.mean(wp_vals):.2f} eV)")
print(f"  Clean penetration depth lam_clean = c/wp_exp = {lam_clean_nm:.1f} nm; "
      f"vs Harvey (2201.12971) lam0 = 750-1350 nm -> condensed fraction f_s = "
      f"{(lam_clean_nm/1350.0)**2:.3f}-{(lam_clean_nm/750.0)**2:.3f}")
print(f"  Dirty-limit check: l_tr/xi_0 = pi*tau*Delta/hbar = {l_over_xi_Cheng:.3f} (Cheng reports ~0.57)")
print(f"  Transport scattering-to-resistivity calibration: Gamma_tr/kB = {gamma_per_uOhm:.3f} K per uOhm*cm")
assert abs(l_over_xi_Cheng - 0.571) < 0.005

# Weak-coupling Abrikosov-Gor'kov d-wave equations
AG_CRIT_FACTOR = np.pi / (2.0 * np.exp(GAMMA_E))  # 0.881938...
print(f"\nWeak-coupling d-wave AG critical threshold: Gamma_pb^crit / (kB*Tc0) = pi/(2*exp(gamma_E)) = {AG_CRIT_FACTOR:.4f}")


def ag_Tc0_given_Gamma(Tc, Gamma_K):
    alpha = Gamma_K / (2.0 * np.pi * Tc)
    return Tc * np.exp(digamma(0.5 + alpha) - digamma(0.5))


def ag_Gamma_given_Tc(Tc, Tc0):
    rhs = np.log(Tc0 / Tc) + digamma(0.5)
    alpha = brentq(lambda a: digamma(0.5 + a) - rhs, 1e-12, 200.0)
    return alpha * 2.0 * np.pi * Tc


print("\n5A. Background AG test across doped & parent films (at wp_exp = 0.982 eV):")
ag_cases = [
    ("Nd0.85Sr0.15NiO2 (Cheng 2310.02586)",  17.00, 105.3),
    ("La0.8Sr0.2NiO2 (Sun 2403.07344)",      11.90, 150.0),
    ("PrNiO2 parent (Li 2607.16684 Tc50%)",   7.62, 140.0),
    ("PrNiO2 parent (Li 2607.16684 Tc_on)",  11.00, 140.0),
    ("NdNiO2/LSAT (Parzyck 2410.02007)",     11.00, 210.0),
]
for name, Tc, rho0_u in ag_cases:
    G_tr = gamma_per_uOhm * rho0_u
    Tc0_iso = ag_Tc0_given_Gamma(Tc, G_tr)
    g25 = ag_Gamma_given_Tc(Tc, 25.0) / G_tr
    g40 = ag_Gamma_given_Tc(Tc, 40.0) / G_tr
    # Also sensitivity check if parent wp_exp is 30% higher (1.28 eV -> G_tr scales by 1/1.3^2 = 0.592)
    Tc0_iso_hiwp = ag_Tc0_given_Gamma(Tc, G_tr / 1.3**2)
    print(f"  {name:38s}: Tc={Tc:5.2f} K, rho0={rho0_u:5.1f} -> Gamma_tr={G_tr:5.1f} K | "
          f"g=1 => Tc0={Tc0_iso:5.1f} K (1.3*wp: {Tc0_iso_hiwp:5.1f} K) | "
          f"g_pb(Tc0=25/40K) = {g25:.3f}/{g40:.3f}")

# 5B. Independent cross-check from Harvey et al. (2201.12971) Table 1 penetration depth T**
print("\n5B. Independent cross-check from Harvey (2201.12971) Table 1 (T** = 0.83*sqrt(Gamma_pb*Delta0)):")
for R, Tc, tss_ratio in [("La0.8Sr0.2NiO2", 7.6, 0.50), ("Pr0.8Sr0.2NiO2", 10.1, 0.30)]:
    Tss = tss_ratio * Tc
    Delta0_K = 1.7 * Tc  # Cheng's 2Delta/kBTc = 3.4
    Gamma_pb_Harvey = (Tss / 0.83)**2 / Delta0_K
    print(f"  {R}: Tc={Tc:.1f} K, T**/Tc={tss_ratio:.2f} (T**={Tss:.2f} K) -> "
          f"Gamma_pb ~ {Gamma_pb_Harvey:.2f} K << Gamma_tr (~80-150 K), confirming g_pb << 1!")
    assert Gamma_pb_Harvey < 5.0

# 5C. Incremental pair-breaking efficiency of over-reduction in-plane O vacancies (Parzyck Fig. 6)
print("\n5C. Over-reduction point-defect pair-breaking efficiency g_pb^{O-vac} (Parzyck Fig. 6 vector EPS):")
d_Gamma_tr_10 = gamma_per_uOhm * d_rho_lo_int_10    # 9.4 K (12.5 uOhm*cm)
d_Gamma_tr_min = gamma_per_uOhm * d_rho_lo_int_min  # 11.6 K (15.4 uOhm*cm)
for Tc0_parent in [15.0, 20.0, 25.0, 40.0]:
    G_at_9K = ag_Gamma_given_Tc(9.0, Tc0_parent)
    G_at_7K = ag_Gamma_given_Tc(7.0, Tc0_parent)
    G_crit = AG_CRIT_FACTOR * Tc0_parent
    dG_9K = G_crit - G_at_9K
    dG_7K = G_crit - G_at_7K
    print(f"  Clean parent Tc0={Tc0_parent:4.1f} K: dGamma(9K->0)={dG_9K:4.2f} K => "
          f"g_pb^(O-vac) = {dG_9K/d_Gamma_tr_10:.2f} (12.5 uOhm*cm) / {dG_9K/d_Gamma_tr_min:.2f} (15.4 uOhm*cm); "
          f"dGamma(7K->0)={dG_7K:4.2f} K => g = {dG_7K/d_Gamma_tr_10:.2f} / {dG_7K/d_Gamma_tr_min:.2f}")


# =============================================================================
# SECTION 6: 2D Tinkham GL Deconstruction of Hc2 Anisotropy (2607.16684)
#            & Underdoped Pauli-Violation Continuity (2510.04431, 2205.15355)
# =============================================================================
print_header("SECTION 6: 2D Tinkham Hc2 Anisotropy & Pauli-Limit Continuity")

Tc50_Pr = 14.18 / 1.86  # 7.624 K (from 2607.16684: H_P = 1.86 * Tc_50% = 14.18 T)
HP_Pr = 14.18           # T
xi_ab_Pr = 6.23e-9      # m (2607.16684)
d_sc_Pr = 3.56e-9       # m (2607.16684)

Hc2_c_0 = PHI0 / (2.0 * np.pi * xi_ab_Pr**2)
Hc2_ab_orb_0 = np.sqrt(12.0) * PHI0 / (2.0 * np.pi * d_sc_Pr * xi_ab_Pr)
gamma_2D_0 = Hc2_ab_orb_0 / Hc2_c_0  # = sqrt(12) * xi_ab(0) / d_sc
alpha_M_ab = np.sqrt(2.0) * Hc2_ab_orb_0 / HP_Pr
alpha_M_c = np.sqrt(2.0) * Hc2_c_0 / HP_Pr

print(f"PrNiO2 (2607.16684): Tc_50%={Tc50_Pr:.3f} K, H_P={HP_Pr:.2f} T, xi_ab(0)={xi_ab_Pr*1e9:.2f} nm, d_sc={d_sc_Pr*1e9:.2f} nm")
print(f"  2D Tinkham GL scales: Hc2^c(0)={Hc2_c_0:.2f} T, Hc2^ab,orb(0)={Hc2_ab_orb_0:.2f} T, "
      f"gamma_2D(0)=sqrt(12)*xi_ab/d_sc={gamma_2D_0:.2f}")
print(f"  Maki parameters: alpha_M^ab={alpha_M_ab:.2f}, alpha_M^c={alpha_M_c:.2f}")
print(f"  Experimental Hc2^ab(0.6 Tc) >= 35 T => mu0*Hc2^ab/Tc50 >= {35.0/Tc50_Pr:.2f} T/K ({35.0/HP_Pr:.2f} H_P),")
print(f"  continuously extending Osada (2510.04431) La1-xSrxNiO2: 3.2 T/K (x=0.24) -> 3.5 (x=0.16) -> 4.4 T/K (x=0.12)!")

print("  2D Tinkham temperature profile gamma_2D(T) = gamma_2D(0) / sqrt(1 - T/Tc):")
for t_red in [0.992, 0.990, 0.950, 0.900, 0.600]:
    hc = Hc2_c_0 * (1.0 - t_red)
    hab = Hc2_ab_orb_0 * np.sqrt(1.0 - t_red)
    gam = gamma_2D_0 / np.sqrt(1.0 - t_red)
    print(f"    T/Tc={t_red:.3f}: Hc2^c={hc:5.2f} T, Hc2^ab,orb={hab:5.2f} T, gamma_2D={gam:5.1f}")
assert abs(gamma_2D_0 / np.sqrt(1.0 - 0.992) - 67.8) < 0.5
assert abs(Hc2_ab_orb_0 * np.sqrt(1.0 - 0.60) - 32.51) < 0.2


# =============================================================================
# SECTION 7: Disconnected Parent Regime Audit (Steric Variance, A-Site
#            Electrostatics, Percolation, & Two-Band Hole Freeze-Out 2203.02580)
# =============================================================================
print_header("SECTION 7: Disconnected Parent Regime & Cross-Compound Gap Audit")

# 7A. Tabulated 8-fold (VIII) effective ionic radii (Angstrom; Shannon 1976, DOI:10.1107/S0567739476001551)
r_Pr3 = 1.126
r_La3 = 1.160
r_Nd3 = 1.109
r_Ca2 = 1.120
r_Sr2 = 1.260

steric_cases = [
    ("Pr0.97Ca0.03NiO2 (NON-SC)",    0.03, r_Pr3, r_Ca2),
    ("Pr0.97Sr0.03NiO2 (NON-SC)",    0.03, r_Pr3, r_Sr2),
    ("La1/3Pr2/3NiO2 (SC Tc0~6.5K)", 1/3,  r_Pr3, r_La3),
    ("La2/3Pr1/3NiO2 (SC Tc0~4.0K)", 2/3,  r_Pr3, r_La3),
]
sig2_map = {}
print("7A. Cation-size variance sigma_A^2 = x(1-x)(r_sub - r_host)^2 (8-fold Shannon radii):")
for name, x, r0, r1 in steric_cases:
    dr = r1 - r0
    sig2 = x * (1.0 - x) * dr**2
    sig2_map[name] = sig2
    print(f"  {name:32s}: x={x:.3f}, dr={dr:+.3f} A, sigma_A^2 = {sig2:.3e} A^2")

ratio_La_Ca = sig2_map["La2/3Pr1/3NiO2 (SC Tc0~4.0K)"] / sig2_map["Pr0.97Ca0.03NiO2 (NON-SC)"]
ratio_Sr_Ca = sig2_map["Pr0.97Sr0.03NiO2 (NON-SC)"] / sig2_map["Pr0.97Ca0.03NiO2 (NON-SC)"]
print(f"  Ratio sigma_A^2(67% La) / sigma_A^2(3% Ca) = {ratio_La_Ca:.0f}x (yet 67% La is SC, 3% Ca is NON-SC!)")
print(f"  Ratio sigma_A^2(3% Sr)  / sigma_A^2(3% Ca) = {ratio_Sr_Ca:.0f}x (yet both extinguish SC at x_c~0.02-0.03!)")
assert ratio_La_Ca > 200.0 and ratio_Sr_Ca > 400.0

# 7B. Local A-site geometry, electrostatic potential, and Cooper-pair dopant occupancy (no blocking layer)
a_Pr, c_Pr = 3.905, 3.320  # Angstrom
r_As = a_Pr / np.sqrt(2.0)  # distance from R-site (0.5,0.5,0.5) to apical-void interstitial-s (0,0,0.5)
r_ANi = np.sqrt(a_Pr**2 / 2.0 + c_Pr**2 / 4.0)  # distance from R-site to 8 nearest Ni sites
print(f"\n7B. Infinite-layer A-site proximity (no rock-salt blocking layer):")
print(f"  r(A - interstitial s) = {r_As:.3f} A (z_s = 4 voids); r(A - Ni) = {r_ANi:.3f} A (z_Ni = 8 Ni sites)")
for eps_r in [5.0, 10.0]:
    Vc_s = (E_CHG / (4.0 * np.pi * EPS0 * eps_r * r_As * 1e-10))
    Vc_Ni = (E_CHG / (4.0 * np.pi * EPS0 * eps_r * r_ANi * 1e-10))
    print(f"  Unscreened Coulomb scale (eps_r={eps_r:4.1f}): V_C(s) = {Vc_s:.2f} eV, V_C(Ni) = {Vc_Ni:.2f} eV")

for x in [0.01, 0.02, 0.03, 0.05, 0.14]:
    p_s = 1.0 - (1.0 - x)**4
    p_Ni = 1.0 - (1.0 - x)**8
    d_imp_nm = (a_Pr * 0.1) / np.sqrt(x)
    N_cp = np.pi * (xi_ab_Pr * 1e10)**2 * x / a_Pr**2
    print(f"  x={x:.2f}: P_>=1(s)={p_s*100:5.1f}%, P_>=1(Ni)={p_Ni*100:5.1f}%, "
          f"d_imp={d_imp_nm:.2f} nm, N_imp(pi*xi_ab^2)={N_cp:5.1f}")

# 7C. Lee et al. (2203.02580) Algebraic Audit of SI Eqs. (3)-(6) & Table S2,
#     plus Bug-Free Multiband Conductivity-Space Hall Diagnostic across x = 0.050-0.100
print("\n7C. Lee et al. (2203.02580) SI Eqs. (3)-(6) Algebraic Audit & Conductivity-Space Hall Diagnostic:")

# 7C-1: Algebraic audit of Lee et al. (2203.02580) SI Eqs. (3)-(6) & Table S2
# SI Eq. (3): rho_xx = -c1 * R_H + c2/2 with c1 = 0.075 V s cm^-2, c2/2 = 0.120 mOhm*cm => c2 = 0.240 mOhm*cm.
c1_Lee = 0.075       # V s cm^-2
c2_half = 0.120e-3   # Ohm*cm
c2_Lee = 2.0 * c2_half  # 0.240e-3 Ohm*cm
V_uc_LSAT_cm3 = (3.868e-8)**2 * (3.32e-8)  # 4.9672e-23 cm^3

# Direct undifferentiated expansion of SI Eq. (3) in powers of mu_h(T) (only mu_h varying):
#   2(n_h mu_h + n_e mu_e) = -2 c1 (n_h mu_h^2 - n_e mu_e^2) + c2 e (n_h mu_h + n_e mu_e)^2
#   [mu_h^2]: c2 e n_h^2 - 2 c1 n_h = 0  => n_h = 2 c1 / (c2 e)   [Table S2 dropped factor of 2!]
#   [mu_h^1]: c2 e n_e mu_e - 1 = 0      => n_e mu_e = 1 / (c2 e) [SI Eq. 5 used c2=0.120 instead of 0.240!]
#   [mu_h^0]: 2 c1 mu_e - 1 = 0          => mu_e = 1/(2 c1), n_e = n_h = 2 c1/(c2 e), sigma_e = 1/c2!
ne_mue_true_cm = 1.0 / (c2_Lee * E_CHG)
ne_mue_true_uc = ne_mue_true_cm * V_uc_LSAT_cm3
nh_true_cm = 2.0 * c1_Lee / (c2_Lee * E_CHG)
nh_true_uc = nh_true_cm * V_uc_LSAT_cm3
mue_forced = 1.0 / (2.0 * c1_Lee)
ne_forced_uc = ne_mue_true_uc / mue_forced
sig_e_forced = 1.0 / c2_Lee

# Verify polynomial identity holds for arbitrary mu_h > 0 iff all 3 conditions hold
test_muh = np.array([0.1, 1.0, 5.0, 20.0])
sxx_chk = E_CHG * (nh_true_cm * test_muh + ne_mue_true_cm)
rxx_chk = 1.0 / sxx_chk
RH_chk = (1.0 / E_CHG) * (nh_true_cm * test_muh**2 - ne_mue_true_cm * mue_forced) / (nh_true_cm * test_muh + ne_mue_true_cm)**2
resid_eq3 = float(np.max(np.abs(rxx_chk - (-c1_Lee * RH_chk + c2_half))))
assert resid_eq3 < 1e-16
assert abs(ne_forced_uc - nh_true_uc) < 1e-14

print(f"  [Audit] Lee SI Eq. (3) undifferentiated polynomial audit (residual = {resid_eq3:.2e}):")
print(f"    (i)  Table S2 Row 2 dropped factor of 2 in d(mu_h^2)/dT: wrote c1=c2*e*n_h instead of 2*c1=c2*e*n_h.")
print(f"    (ii) SI Eqs. (5)-(6) plugged c2=0.120 instead of 0.240 mOhm*cm: true n_e*mu_e = {ne_mue_true_cm:.2e} (V s cm)^-1 "
      f"= {ne_mue_true_uc:.3f} cm^2/(V s)/u.c. (half published 2.58), while cancelling (i) in n_h = {nh_true_uc:.3f}/u.c.")
print(f"    (iii) Restoring dropped mu_h^0 integration constant forces mu_e = 1/(2*c1) = {mue_forced:.2f} cm^2/(V s), "
      f"unphysical compensation n_e = n_h = {ne_forced_uc:.3f}/u.c. (6.5x ARPES n_beta ~ 0.030), and hard bound "
      f"rho_xx <= c2 = {c2_Lee*1e3:.3f} mOhm*cm (sigma_e = {sig_e_forced:.0f} S/cm).")

# 7C-2: Bug-free multiband conductivity-space Hall diagnostic on Lee et al. (2203.02580) Fig. 3 + Fig. S1 (x=0.075)
# Columns: (T [K], R_H [1e-3 cm^3/C], sxy_S1 [1e4 C cm V^-2 s^-2], rho0 [mOhm*cm], rho14 [mOhm*cm])
lee_0075 = np.array([
    [ 0.43, -1.9576, -2.7718, 0.2658, 0.2500],
    [ 1.18, -1.8694, -2.7520, 0.2606, 0.2449],
    [ 2.05, -1.8163, -2.7875, 0.2553, 0.2424],
    [ 3.03, -1.7074, -2.8233, 0.2459, 0.2376],
    [ 4.98, -1.5701, -2.8582, 0.2344, 0.2309],
    [ 7.97, -1.4713, -2.9183, 0.2245, 0.2234],
    [ 9.98, -1.3376, -2.7793, 0.2194, 0.2197],
    [15.00, -1.1688, -2.6644, 0.2094, 0.2083],
    [19.96, -1.0174, -2.4967, 0.2019, 0.2028],
    [29.98, -0.8234, -2.2304, 0.1921, 0.1924],
    [40.01, -0.7173, -1.9810, 0.1903, 0.1919],
    [60.00, -0.6573, -1.6539, 0.1994, 0.2007],
])
T_e, RH_e, sxy_1e4, r0_e, r14_e = lee_0075.T
assert np.max(np.abs(r0_e - np.sqrt(RH_e / (10.0 * sxy_1e4)))) < 5e-4
assert r0_e[0] > c2_Lee * 1e3 and r0_e[1] > c2_Lee * 1e3  # Falsifies Lee SI Eq. (3) hard bound!
print(f"    VIOLATION in Fig. 3: rho_xx(1.18 K) = {r0_e[1]:.4f}, rho_xx(0.43 K) = {r0_e[0]:.4f} > 0.240 mOhm*cm "
      f"(forces sigma_h < 0 below ~4 K) => Lee SI Eq. (6) n_h = 0.194/u.c. is NOT relied upon.")

sxx_e = 1000.0 / r0_e          # S/cm
sxy_e = sxy_1e4 * 1e4          # cm C / (V^2 s^2) = (S/cm) * (cm^2 / V s)
mr14_e = (r14_e - r0_e) / r0_e

# Analytically verify S_Hall = d(sigma_xy/B)/d(sigma_xx) = mu_H * (2 - gamma_H) on a two-band trajectory (R_H < 0)
mu_h_t, mu_e_t, ne_t = 10.0, 20.0, 0.035 / V_uc_LSAT_cm3
nh_vec = np.linspace(0.04, 0.12, 200) / V_uc_LSAT_cm3
sx_syn = E_CHG * (nh_vec * mu_h_t + ne_t * mu_e_t)
sy_syn = E_CHG * (nh_vec * mu_h_t**2 - ne_t * mu_e_t**2)
rh_syn = sy_syn / sx_syn**2
muH_syn = rh_syn * sx_syn
dsx_dnh = E_CHG * mu_h_t
dsy_dnh = E_CHG * mu_h_t**2
drh_dnh = (dsy_dnh * sx_syn - 2.0 * sy_syn * dsx_dnh) / sx_syn**3
drho_dnh = -dsx_dnh / sx_syn**2
gH_syn = (drh_dnh / rh_syn) / (drho_dnh * sx_syn)
assert np.max(np.abs(dsy_dnh / dsx_dnh - muH_syn * (2.0 - gH_syn))) < 1e-12

# Two-stage conductivity-space regression on x = 0.075 (split at T = 8 K)
m_s1 = (T_e >= 7.5) & (T_e <= 42.0)   # 8 - 40 K (Stage 1)
m_s2 = (T_e <= 8.5)                   # 0.43 - 8 K (Stage 2)
r_s1 = stats.linregress(sxx_e[m_s1], sxy_e[m_s1])
g_s1 = stats.linregress(np.log(r0_e[m_s1]), np.log(np.abs(RH_e[m_s1])))
r_s2 = stats.linregress(sxx_e[m_s2], sxy_e[m_s2])
g_s2 = stats.linregress(np.log(r0_e[m_s2]), np.log(np.abs(RH_e[m_s2])))

dS_tot = sxx_e[T_e == 40.01][0] - sxx_e[0]
dS_s1 = sxx_e[T_e == 40.01][0] - sxx_e[T_e == 7.97][0]
dS_s2 = sxx_e[T_e == 7.97][0] - sxx_e[0]

# ARPES-consistent two-band inversion in Stage 1: sigma_xy/B = mu_h * sigma_xx - sigma_e * (mu_h + mu_e)
mu_h_s1 = r_s1.slope
int_s1 = -r_s1.intercept
sig_e_lo, sig_e_hi = 2200.0, 2500.0  # both < sigma_xx(0.43 K) = 3763 S/cm => sigma_h > 0 everywhere
mu_e_lo = int_s1 / sig_e_lo - mu_h_s1
ne_lo_uc = (sig_e_lo / (E_CHG * mu_e_lo)) * V_uc_LSAT_cm3
mu_e_hi = int_s1 / sig_e_hi - mu_h_s1
ne_hi_uc = (sig_e_hi / (E_CHG * mu_e_hi)) * V_uc_LSAT_cm3
dnh_s1_uc = (dS_s1 / (E_CHG * mu_h_s1)) * V_uc_LSAT_cm3

print(f"  [Diagnostic] x=0.075 (40 K -> 0.43 K, total Delta sigma_xx = -{dS_tot:.1f} S/cm, -{dS_tot/sxx_e[T_e==40.01][0]*100:.1f}%):")
print(f"    Stage 1 (8-40 K, {dS_s1/dS_tot*100:.1f}% of drop, max|MR(14T)|={np.max(np.abs(mr14_e[m_s1]))*100:.2f}%):")
print(f"      S_Hall = d(sigma_xy/B)/d(sigma_xx) = {r_s1.slope:+.2f} +/- {r_s1.stderr:.2f} cm^2/(V s) "
      f"(r={r_s1.rvalue:+.3f}, p={r_s1.pvalue:.2e}), gamma_H = {g_s1.slope:.2f} +/- {g_s1.stderr:.2f} > 2")
print(f"      Strictly excludes any WL+EEI mixture (0 <= gamma_H <= 2, S_Hall <= 0) => Ni 3d hole freeze-out sigma_h(T)!")
print(f"      ARPES-consistent inversion (sigma_e = 2200-2500 S/cm < sigma_xx(0.43K)={sxx_e[0]:.0f} S/cm):")
print(f"        mu_h = {mu_h_s1:.2f} cm^2/(V s), mu_e = {mu_e_hi:.1f}-{mu_e_lo:.1f} cm^2/(V s), "
      f"n_e = {ne_lo_uc:.3f}-{ne_hi_uc:.3f}/u.c. (ARPES n_beta ~ 0.030!), Delta n_h(40->8K) = {dnh_s1_uc:.3f}/u.c.")
print(f"    Stage 2 (0.43-8 K, {dS_s2/dS_tot*100:.1f}% of drop, MR(14T,0.43K)={mr14_e[0]*100:+.2f}%):")
print(f"      S_Hall = {r_s2.slope:+.2f} +/- {r_s2.stderr:.2f} cm^2/(V s) (r={r_s2.rvalue:+.3f}, p={r_s2.pvalue:.2e}), "
      f"gamma_H = {g_s2.slope:.2f} +/- {g_s2.stderr:.2f} < 2 (subdominant spin/disorder tail)")
assert r_s1.slope > 8.0 and r_s1.pvalue < 0.005 and g_s1.slope > 3.0
assert r_s2.slope < -1.5 and r_s2.pvalue < 0.005 and g_s2.slope < 2.0
assert 0.025 <= ne_lo_uc <= 0.035 and 0.035 <= ne_hi_uc <= 0.045

# Cross-doping verification on Lee et al. Extended Data Figs. 2 & 4 (x = 0.050, 0.075, 0.100, T = 20-40 K)
ed_underdoped = {
    0.050: np.array([[19.9, 0.2950, -0.9816], [29.9, 0.2764, -0.7933], [39.9, 0.2680, -0.6664]]),
    0.075: np.array([[19.9, 0.2209, -0.9912], [29.9, 0.2102, -0.7726], [39.9, 0.2063, -0.6780]]),
    0.100: np.array([[19.9, 0.3149, -0.5468], [30.0, 0.3040, -0.4477], [39.9, 0.3028, -0.3929]]),
}
print("  [Cross-doping ED Figs. 2 & 4, T = 20-40 K across non-SC gap]:")
for xv, arr in ed_underdoped.items():
    sxx_ed = 1000.0 / arr[:, 1]
    sxy_ed = (arr[:, 2] / arr[:, 1]**2) * 1e3
    rs = stats.linregress(sxx_ed, sxy_ed)
    rg = stats.linregress(np.log(arr[:, 1]), np.log(np.abs(arr[:, 2])))
    print(f"    x={xv:.3f}: S_Hall = {rs.slope:+.2f} cm^2/(V s) (r={rs.rvalue:+.3f}), gamma_H = {rg.slope:.2f} (> 2)")
    assert rs.slope > 3.0 and rg.slope > 3.0

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.2f} s.")
print("=" * 78)
