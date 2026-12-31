#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005465 (revised for issue #11805, round 2):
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
#            of published Wannier/tight-binding models (Been 2021; Sun 2025)
# =============================================================================
print_header("SECTION 1: Lattice Mismatch, rho_Q, and Published Band Models")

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

    vx = (-2.0 * params["t100"] * sx
          - 4.0 * params["t110"] * sx * cy
          - 4.0 * params["t200"] * s2x
          - 8.0 * params["t111"] * sx * cy * cz) * a_in
    vz = -(2.0 * params["t001"] + 8.0 * params["t111"] * cx * cy) * sz * params["c"]

    n_target = 1.0 - p_hole
    T_sm = 0.015
    mu = brentq(lambda m: 2.0 * np.mean(fermi_dirac((ed - m) / T_sm)) - n_target, -0.6, 0.8)
    E = ed - mu
    w = np.exp(-0.5 * (E / sigma) ** 2) / (np.sqrt(2.0 * np.pi) * sigma)
    dos = 2.0 * np.mean(w)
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

wp_vals = [been_results[R][1]["wp_bare_eV"] for R in ["La", "Pr", "Nd"]]
vF_vals = [been_results[R][1]["vF_rms"] for R in ["La", "Pr", "Nd"]]
print(f"  Across La->Pr->Nd (p=0.09): wp_bare spread = {(max(wp_vals)-min(wp_vals))/np.mean(wp_vals)*100:.1f}%, "
      f"vF spread = {(max(vF_vals)-min(vF_vals))/np.mean(vF_vals)*100:.1f}%")


# 1C. Sun et al., Sci. Adv. 11, eadr5116 (2025) [arXiv:2403.07344], Eqs. (3)-(5) & Table S1
def build_sun_ds_bands(N=80, dEds=0.0):
    """Precompute eigenvalues and Ni-d weights for Sun et al. (2403.07344) ds model."""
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
    E1_0 = avg - rad
    E2_0 = avg + rad
    wd1 = 0.5 * (1.0 - np.where(rad > 1e-12, diff / rad, 0.0))
    es_G0 = Eds + 4.0 * ts100 + 2.0 * ts001 + 4.0 * ts110 + 8.0 * ts101 + 8.0 * ts111
    es_A0 = Eds - 4.0 * ts100 - 2.0 * ts001 + 4.0 * ts110 + 8.0 * ts101 - 8.0 * ts111
    return E1_0, E2_0, wd1, es_G0, es_A0


def eval_sun_ds_ntot(bands, mu, T_sm=0.010):
    """Fast total electron count on the 3D k-grid for exact chemical-potential root finding."""
    E1_0, E2_0 = bands[0], bands[1]
    return 2.0 * (np.mean(fermi_dirac((E1_0 - mu) / T_sm)) + np.mean(fermi_dirac((E2_0 - mu) / T_sm)))


def eval_sun_ds_from_bands(bands, mu, sigma=0.025, T_sm=0.010):
    E1_0, E2_0, wd1, es_G0, es_A0 = bands
    N = E1_0.shape[0]
    E1 = E1_0 - mu
    E2 = E2_0 - mu
    wd2 = 1.0 - wd1

    f1 = fermi_dirac(E1 / T_sm)
    f2 = fermi_dirac(E2 / T_sm)
    n_tot = 2.0 * (np.mean(f1) + np.mean(f2))
    n_beta_A = 2.0 * np.mean(f1 * (wd1 < 0.5))
    n_beta_G = 2.0 * np.mean(f2 * (wd2 < 0.5))
    n_beta = n_beta_A + n_beta_G
    n_alpha_e = 2.0 * (np.mean(f1 * (wd1 >= 0.5)) + np.mean(f2 * (wd2 >= 0.5)))
    p_alpha = 1.0 - n_alpha_e
    es_G = es_G0 - mu
    es_A = es_A0 - mu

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
    return dict(n_tot=n_tot, n_beta=n_beta, n_beta_A=n_beta_A, n_beta_G=n_beta_G,
                p_alpha=p_alpha, es_G=es_G, es_A=es_A,
                dos_tot=dos_tot, dos_d=dos_d, dos_s=dos_s, wp_tot=wp_tot, wp_d=wp_d,
                gamma_tot=gamma_tot, gamma_d=gamma_d)


bands_sun_0_80 = build_sun_ds_bands(N=80, dEds=0.0)
bands_sun_15_80 = build_sun_ds_bands(N=80, dEds=0.15)

print("\nSun et al. (2403.07344) Table S1 ds-model (N=80^3, exact mu solved on N=80^3):")
sun_x20_res = None
for label, n_t, b80 in [
    ("Undoped bare (n=1.00)", 1.00, bands_sun_0_80),
    ("Undoped Gamma-lifted (+0.15 eV, ARPES-like)", 1.00, bands_sun_15_80),
    ("x=0.05 (n=0.95)", 0.95, bands_sun_0_80),
    ("x=0.20 (n=0.80, 2403.07344 Fig. 1E-F model)", 0.80, bands_sun_0_80),
]:
    mu_s = brentq(lambda m: eval_sun_ds_ntot(b80, m, T_sm=0.010) - n_t, -0.8, 0.6)
    r = eval_sun_ds_from_bands(b80, mu_s, T_sm=0.010)
    if abs(n_t - 0.80) < 1e-9:
        sun_x20_res = r
    assert abs(r["n_tot"] - n_t) < 1e-10
    assert abs((r["p_alpha"] - r["n_beta"]) - (1.0 - n_t)) < 1e-10
    print(f"  {label:44s}: n_beta={r['n_beta']:.4f} (A:{r['n_beta_A']:.4f}, G:{r['n_beta_G']:.4f}), "
          f"p_alpha={r['p_alpha']:.4f}, es(G)={r['es_G']:+.3f} eV, es(A)={r['es_A']:+.3f} eV, "
          f"N(EF)={r['dos_tot']:.2f} (d:{r['dos_d']:.2f}, s:{r['dos_s']:.2f}), "
          f"wp_tot={r['wp_tot']:.2f} eV, gamma_d={r['gamma_d']:.2f}")


# =============================================================================
# SECTION 2: Discrete Layered Thomas-Fermi-Poisson Electrostatics & Two-Band
#            ARPES Luttinger Surface-Charge Hypothesis Test
# =============================================================================
print_header("SECTION 2: Discrete Layered TF Screening & 2-Band ARPES Hypothesis Test")

a_m = 3.905e-10
c_Pr_m = 3.320e-10
E_C0_eV = (E_CHG**2 * c_Pr_m / (EPS0 * a_m**2)) / E_CHG  # 39.397 eV
print(f"Bare interlayer electrostatic charging scale E_C0 = e^2 c / (eps0 a^2) = {E_C0_eV:.3f} eV")


def solve_finite_slab_TF(N_layers, eta, sigma_bottom=0.0, sigma_top=0.0):
    """
    Solve discrete layered Thomas-Fermi-Poisson matrix for N_layers metallic NiO2 planes
    with negative external polar sheet densities -e*sigma_bottom/a^2 and -e*sigma_top/a^2,
    inducing positive holes dp_j per unit cell (sum_j dp_j = sigma_bottom + sigma_top).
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
r_min, r_max = 1.0, 0.0
lam_min, lam_max = 1e9, 0.0
avg11_uncomp_max = 0.0
avg11_goodge_max = 0.0

for N2D in [1.2, 2.5, 3.6]:
    for eps_c in [5.0, 10.0, 20.0]:
        eta = (E_C0_eV / eps_c) * N2D
        r = 1.0 + 0.5 * eta - np.sqrt(eta + 0.25 * eta**2)
        lam_uc = -1.0 / np.log(r)
        dp_uncomp = solve_finite_slab_TF(23, eta, sigma_bottom=0.5, sigma_top=0.0)
        dp_goodge = solve_finite_slab_TF(23, eta, sigma_bottom=0.05, sigma_top=0.0)
        frac_mat = np.sum(dp_uncomp[3:]) / 0.5
        assert abs(frac_mat - r**3) < 1e-8, f"Mismatch {frac_mat} vs {r**3}"
        avg11_u = np.mean(dp_uncomp[3:14])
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

# 2B. ARPES Luttinger Charge-Balance Audit & Untested Two-Band Surface-Polar Hypothesis
print("\n2B. ARPES Luttinger Charge-Balance Audit & Untested 2-Band Surface-Polar Hypothesis:")
arpes_cases = [
    ("LaNiO2 (Ding 2403.07448, 107-253 eV)",            0.00, 0.090, 0.030),
    ("NdNiO2 (Li 2507.04378, 111-210 eV)",              0.00, 0.090, 0.030),
    ("PrNiO2 (Li 2607.16684, 110-158 eV)",              0.00, 0.090, 0.030),
    ("Pr0.95Ca0.05NiO2 (Li 2607.16684, 110-158 eV)",    0.05, 0.140, 0.025),
    ("La0.8Ca0.2NiO2 (Ding 2403.07448, 107-155 eV)",    0.20, 0.280, 0.020),
    ("La0.8Sr0.2NiO2 (Sun 2403.07344, 72-106 eV, DFT)", 0.20, sun_x20_res["p_alpha"], sun_x20_res["n_beta"]),
]
for label, x_div, p_a, n_b in arpes_cases:
    d_lutt = p_a - n_b - x_div
    print(f"  {label:50s}: x={x_div:.2f}, p_alpha={p_a:.3f}, n_beta={n_b:.3f} -> "
          f"Delta_Lutt = {d_lutt:+.3f} holes/Ni")

# Self-consistent 2-band susceptibilities from Sun et al. Gamma-lifted ds model (N=80^3, T_sm=0.020 eV, checked vs N=64^3)
dmu_step = 0.005
T_sm_chi = 0.020
mu_glifted_chi = brentq(lambda m: eval_sun_ds_ntot(bands_sun_15_80, m, T_sm=T_sm_chi) - 1.0, -0.8, 0.6)
r_m_80 = eval_sun_ds_from_bands(bands_sun_15_80, mu_glifted_chi - dmu_step, T_sm=T_sm_chi)
r_p_80 = eval_sun_ds_from_bands(bands_sun_15_80, mu_glifted_chi + dmu_step, T_sm=T_sm_chi)
Nd_ds = (r_m_80["p_alpha"] - r_p_80["p_alpha"]) / (2.0 * dmu_step)
Ns_ds = -(r_m_80["n_beta"] - r_p_80["n_beta"]) / (2.0 * dmu_step)

bands_sun_15_64 = build_sun_ds_bands(N=64, dEds=0.15)
mu_glifted_64 = brentq(lambda m: eval_sun_ds_ntot(bands_sun_15_64, m, T_sm=T_sm_chi) - 1.0, -0.8, 0.6)
r_m_64 = eval_sun_ds_from_bands(bands_sun_15_64, mu_glifted_64 - dmu_step, T_sm=T_sm_chi)
r_p_64 = eval_sun_ds_from_bands(bands_sun_15_64, mu_glifted_64 + dmu_step, T_sm=T_sm_chi)
Nd_ds_64 = (r_m_64["p_alpha"] - r_p_64["p_alpha"]) / (2.0 * dmu_step)
Ns_ds_64 = -(r_m_64["n_beta"] - r_p_64["n_beta"]) / (2.0 * dmu_step)
assert abs(Nd_ds - Nd_ds_64) / Nd_ds < 0.01
assert abs(Ns_ds - Ns_ds_64) / Ns_ds < 0.02

print(f"\n  Sun et al. (2403.07344) Gamma-lifted ds susceptibilities (N=80^3, converged vs 64^3):")
print(f"    N_d = dp_alpha/d(-mu) = {Nd_ds:.3f}/eV, N_s = d(-n_beta)/d(-mu) = {Ns_ds:.3f}/eV "
      f"(bare s-share = {Ns_ds/(Nd_ds+Ns_ds)*100:.1f}%)")
print("  NOTE: sigma_surf below is INFERRED to match <Delta_Lutt>_VUV = +0.060 by construction")
print("        (untested hypothesis requiring SX-ARPES verification, NOT an independent prediction).")

j_arr = np.arange(20)
w_vuv = np.exp(-j_arr * 3.32 / 5.0)
w_sx = np.exp(-j_arr * 3.32 / 15.0)

print("\n  [Limit A] Local layer-by-layer 2-band rigid-band screening (both alpha and beta feel -e*phi_j):")
print("            Using Sun et al. (2403.07344) m*_d/m_DFT in [1, 3] and unrenormalized m*_s/m_DFT = 1:")
for md_renorm in [1.0, 2.0, 3.0]:
    Nd_eff = md_renorm * Nd_ds
    Ns_eff = Ns_ds
    N_tot = Nd_eff + Ns_eff
    s_frac = Ns_eff / N_tot
    assert s_frac < 0.10
    for eps_c in [10.0, 20.0]:
        eta = (E_C0_eV / eps_c) * N_tot
        dp_unit = solve_finite_slab_TF(20, eta, sigma_bottom=0.0, sigma_top=1.0)[::-1]
        f_vuv = np.sum(dp_unit * w_vuv) / np.sum(w_vuv)
        f_sx = np.sum(dp_unit * w_sx) / np.sum(w_sx)
        sigma_inf = 0.060 / f_vuv  # inferred by construction to match +0.060
        dp_j = sigma_inf * dp_unit
        dphi_eV = dp_j / N_tot
        dpa_j = Nd_eff * dphi_eV
        dnb_j = -Ns_eff * dphi_eV
        dpa_vuv = np.sum(dpa_j * w_vuv) / np.sum(w_vuv)
        dnb_vuv = np.sum(dnb_j * w_vuv) / np.sum(w_vuv)
        assert abs((dpa_vuv - dnb_vuv) - 0.060) < 1e-12
        dLutt_sx = sigma_inf * f_sx
        dp_j2 = dp_j[2]
        # Exact nonlinear ds-model check at layer j=0 for bare m*_d/m=1
        nl_str = ""
        if md_renorm == 1.0 and eps_c == 10.0:
            r_nl0 = eval_sun_ds_from_bands(bands_sun_15_80, mu_glifted_chi - dphi_eV[0], T_sm=T_sm_chi)
            r_b0 = eval_sun_ds_from_bands(bands_sun_15_80, mu_glifted_chi, T_sm=T_sm_chi)
            nl_str = f" [NL j=0: dnb={r_nl0['n_beta']-r_b0['n_beta']:+.4f}]"
        print(f"    m*_d/m={md_renorm:.0f}, eps_c={eps_c:4.1f} (N_tot={N_tot:.2f}/eV, s={s_frac*100:4.1f}%): "
              f"sigma_inf={sigma_inf:.3f} e ({sigma_inf/0.5*100:4.1f}%), -dmu_0={dphi_eV[0]*1e3:5.1f} meV, "
              f"<dp_a>={dpa_vuv:+.4f}, <dn_b>={dnb_vuv:+.4f} (j=0:{dnb_j[0]:+.4f}), "
              f"n_b^bulk~{0.030 - dnb_vuv:.4f}, <dLutt>_SX={dLutt_sx:.3f}, dp(j=2)={dp_j2:.2e}{nl_str}")

print("\n  [Limit B] 3D film-wide quantum-well beta states across N=20 uc (2507.04378, 2607.16684):")
N_film = 20
for md_renorm in [1.0, 2.0, 3.0]:
    Nd_eff = md_renorm * Nd_ds
    eta = (E_C0_eV / 10.0) * Nd_eff
    dp_unit = solve_finite_slab_TF(N_film, eta, sigma_bottom=0.0, sigma_top=1.0)[::-1]
    f_vuv = np.sum(dp_unit * w_vuv) / np.sum(w_vuv)
    sigma_inf = 0.060 / f_vuv
    dphi_eV = (sigma_inf * dp_unit) / Nd_eff
    dE_unif = np.mean(dphi_eV)
    psi1 = np.sqrt(2.0 / (N_film + 1)) * np.sin(1.0 * np.pi * (j_arr + 1) / (N_film + 1))
    psi2 = np.sqrt(2.0 / (N_film + 1)) * np.sin(2.0 * np.pi * (j_arr + 1) / (N_film + 1))
    dE_qws1 = np.sum(psi1**2 * dphi_eV)
    dE_qws2 = np.sum(psi2**2 * dphi_eV)
    dnb_unif = -Ns_ds * dE_unif
    dnb_qws1 = -Ns_ds * dE_qws1
    dnb_qws2 = -Ns_ds * dE_qws2
    assert abs(dnb_unif) < 1e-3 and abs(dnb_qws1) < 1e-4
    print(f"    m*_d/m={md_renorm:.0f} (eps_c=10): -dmu_0={dphi_eV[0]*1e3:5.1f} meV -> "
          f"film-avg dn_b={dnb_unif:+.5f}, QWS m=1 dn_b={dnb_qws1:+.5f}, QWS m=2 dn_b={dnb_qws2:+.5f}")


# =============================================================================
# SECTION 3: Quantifying Parzyck et al. (2410.02007) XAS & XRD Apical-O Bounds
#            (with explicit caveat on subdominant dispersed apical oxygen)
# =============================================================================
print_header("SECTION 3: Apical-Oxygen Bounds (Quantifying Parzyck 2410.02007 & XRD)")

sr_ref_x = np.array([0.000, 0.125, 0.225])
sr_ref_y = np.array([0.000, 0.115, 0.165])
sr_ref_rho = np.array([2.38, 0.90, 0.25])  # mOhm*cm
res_sr = stats.linregress(sr_ref_y, sr_ref_rho)
slope_sr, corr_sr, p_sr = res_sr.slope, res_sr.rvalue, res_sr.pvalue
dy_dx_avg = stats.linregress(sr_ref_x, sr_ref_y).slope

# Complete N=22 NdNiO2 ensemble parsed from vector EPS coordinates of Parzyck 2410.02007 Fig. 3(e)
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
print("Quantifying Parzyck et al. (2410.02007 Fig. 3e) XAS trend (Parzyck et al. already concluded")
print("excess XAS weight tracks insulating clusters rather than mobile holes, with caveat on dispersed O):")
print(f"  Sr-doped ref (2011.00595/2003.08506): dy/dx = {dy_dx_avg:.3f}; "
      f"d(rho_res)/dy = {slope_sr:+.2f} +/- {res_sr.stderr:.2f} mOhm*cm (r = {corr_sr:+.3f}, p = {p_sr:.4f})")
print(f"  SC NdNiO2 (n={len(y_sc)}): d(rho_res)/dy = {res_nno.slope:+.2f} +/- {res_nno.stderr:.2f} mOhm*cm "
      f"(95% CI [{ci_nno_lo:+.2f}, {ci_nno_hi:+.2f}], r = {res_nno.rvalue:+.3f}, p = {res_nno.pvalue:.4f})")
print(f"  All NdNiO2 (N={len(y_all)}): Spearman rho_S = {sp_all:+.3f} (p = {p_sp_all:.4f}); "
      f"SC mean y={y_sc.mean():.4f} vs nonSC {y_all[~m_sc_xas].mean():.4f} (Mann-Whitney p = {p_mw_sc:.4f})")
print(f"  Conservative 100%-mobile upper bounds (do NOT exclude sub-percent dispersed O below this ceiling):")
print(f"    Cleanest SC STO  (y={y_min_sto_sc:.4f}): 2*delta_mobile <= {y_min_sto_sc/dy_dx_avg:.3f} (delta <= {y_min_sto_sc/(2*dy_dx_avg):.3f})")
print(f"    Cleanest SC LSAT (y={y_min_lsat_sc:.4f}): 2*delta_mobile <= {y_min_lsat_sc/dy_dx_avg:.3f} (delta <= {y_min_lsat_sc/(2*dy_dx_avg):.3f})")
assert slope_sr < -10.0 and res_nno.slope > +4.0 and ci_nno_lo > 0.0 and res_nno.pvalue < 0.02
assert sp_all > 0.40 and p_sp_all < 0.05 and p_mw_sc < 0.03

dc_Pr = 3.750 - 3.320  # 0.430 A (2607.16684)
dc_Nd = 3.736 - 3.285  # 0.451 A (2401.07129, 2410.02007)
print(f"\nXRD c-axis Vegard bound (for |Delta c| <= 0.005-0.010 A):")
print(f"  PrNiO2 (dc=0.430 A/O): delta_bulk <= {0.005/dc_Pr:.3f} to {0.010/dc_Pr:.3f}")
print(f"  NdNiO2 (dc=0.451 A/O): delta_bulk <= {0.005/dc_Nd:.3f} to {0.010/dc_Nd:.3f}")


# =============================================================================
# SECTION 4: Geometry-Invariant Scattering Scale T_imp = rho_0 / (d rho / dT)
#            & Quantification of Parzyck Fig. 6 Progressive Atomic-H Reduction
# =============================================================================
print_header("SECTION 4: Conducting-Fraction Invariance T_imp & Fig. 6 Quantification")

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


sahib_films = [
    (0.61, 2.15), (0.87, 2.52), (0.91, 3.08), (1.63, 5.66), (2.10, 6.65),
    (2.66, 8.20), (2.95, 9.25), (2.97, 9.48), (3.92, 10.75), (4.08, 11.45),
]
sahib_Timps, sahib_RRRs, sahib_feffs = [], [], []
print("4A. Sahib et al. (2410.16147) 10 zero-resistance STO6uc-PrNiO2 films:")
for i, (r20, r300) in enumerate(sahib_films, 1):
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
sahib_Timp_min = np.array([t + 40.0 for t in sahib_Timps])
print(f"  COLLAPSE across {sahib_rho20.max()/sahib_rho20.min():.1f}x span in rho(20K) "
      f"({sahib_rho20.min()/0.857:.2f} to {sahib_rho20.max()/0.857:.2f} rho_Q, raw CV={sahib_rho_cv:.1f}%):")
print(f"    RRR(300K/20K) = {sahib_RRR_mean:.2f} +/- {sahib_RRR_std:.2f} (CV={sahib_RRR_std/sahib_RRR_mean*100:.1f}%)")
print(f"    T_imp (rho0/A) = {sahib_Timp_mean:.1f} +/- {sahib_Timp_std:.1f} K (CV={sahib_Timp_std/sahib_Timp_mean*100:.1f}%)")
print(f"    rho_min/A      = {np.mean(sahib_Timp_min):.1f} +/- {np.std(sahib_Timp_min, ddof=1):.1f} K "
      f"(CV={np.std(sahib_Timp_min, ddof=1)/np.mean(sahib_Timp_min)*100:.1f}%)")
assert sahib_RRR_std / sahib_RRR_mean < 0.10
assert sahib_Timp_std / sahib_Timp_mean < 0.20
assert sahib_rho_cv > 50.0

print("\n4B. Cross-compound T_imp = rho_0 / A comparison across La, Pr, Nd:")
cross_films = [
    ("PrNiO2 stoich (Li 2607.16684 Fig.1b)",         0.140, 30.0, 0.310, 200.0, "Zero-R Tc0~7 K"),
    ("Pr0.98NiO2 off-st (Li 2607.16684 Fig.1b)",     0.610, 45.0, 1.380, 200.0, "Partial drop (upturn)"),
    ("Pr1.02NiO2 off-st (Li 2607.16684 Fig.1b)",     0.990, 45.0, 1.870, 200.0, "Partial drop (upturn)"),
    ("Pr0.99Sr0.01NiO2 (Li 2607.16684 Fig.2e)",      0.300, 25.0, 0.920, 200.0, "Zero-R Tc0~2-3.5 K"),
    ("Pr0.98Sr0.02NiO2 (Li 2607.16684 Fig.2e)",      0.190, 25.0, 0.570, 200.0, "Partial drop"),
    ("Pr0.97Sr0.03NiO2 (Li 2607.16684 Fig.2e)",      0.105, 25.0, 0.390, 200.0, "NON-SC (cleaner!)"),
    ("Pr0.97Ca0.03NiO2 (Li 2607.16684 Fig.2f)",      0.110, 25.0, 0.240, 200.0, "NON-SC"),
    ("NdNiO2/LSAT #1 (Parzyck 2410.02007 Fig.1a)",   0.210, 30.0, 0.670, 300.0, "Partial Tc_on=11 K"),
    ("NdNiO2/LSAT #2 (Parzyck 2410.02007 Fig.1a)",   0.240, 30.0, 0.720, 300.0, "Partial Tc_on=10.7 K"),
    ("NdNiO2/STO green (Parzyck 2410.02007 Fig.1a)", 0.340, 30.0, 0.900, 300.0, "Partial Tc_on~7.5 K"),
    ("NdNiO2/STO outlier (Parzyck Fig.1a brown)",    1.050, 30.0, 2.400, 300.0, "Partial (1.44 rho_Q!)"),
    ("NdNiO2/STO N2 (Zhang 2508.12974 Fig.1c)",      0.245, 35.0, 0.395, 150.0, "NON-SC (upturn)"),
    ("LaNiO2/STO opt (Osada 2105.13494 Fig.2a)",     0.320, 20.0, 0.650, 300.0, "Incomplete drop ~1-2 K"),
]
for label, rl, tl, rh, th, status in cross_films:
    st = calc_Timp(rl, tl, rh, th)
    print(f"  {label:45s}: rho_l={rl:.3f}, A={st['A_uOhm_K']:5.2f}, "
          f"T_imp={st['T_imp']:5.1f} K, rho0_int={st['rho0_int']*1e3:5.1f} uOhm*cm | {status}")

print("\n4C. Quantifying Progressive Atomic-H Reduction (Parzyck 2410.02007 Fig. 6a-b, vector EPS):")
print("    NOTE: O removal and disorder co-vary in this single series; numbers quantify the")
print("    f_eff-invariant upturn evolution consistent with Parzyck's pair-breaking disorder")
print("    suggestion, without unequivocally refuting subdominant dispersed apical-O loss.")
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
    rmin_int = rmin * st["f_eff"] * 1e3
    r10_int = r10 * st["f_eff"] * 1e3
    r2_int = r2 * st["f_eff"] * 1e3
    prog_stats.append(dict(label=label, st=st, tup=tup, u15=u15, u10=u10,
                           rmin_int=rmin_int, r10_int=r10_int, r2_int=r2_int))
    print(f"  {label:20s}: r_min={rmin:.4f}, r(300K)={r299:.4f}, RRR={st['RRR']:.2f}, "
          f"A={st['A_uOhm_K']:.2f}, T_imp={st['T_imp']:4.1f} K | "
          f"T_up={tup:4.1f} K, u(15K)={u15*100:4.2f}%, u(10K)={u10*100:4.2f}%, r2_int={r2_int:5.1f}")

prog_RRRs = np.array([p["st"]["RRR"] for p in prog_stats])
prog_Timps = np.array([p["st"]["T_imp"] for p in prog_stats])
u15_T0, u15_min, u15_opt, u15_end = prog_stats[0]["u15"], prog_stats[1]["u15"], prog_stats[3]["u15"], prog_stats[6]["u15"]
u10_T0, u10_opt, u10_end = prog_stats[0]["u10"], prog_stats[3]["u10"], prog_stats[6]["u10"]
d_rho_lo_int_10 = prog_stats[6]["r2_int"] - prog_stats[3]["r10_int"]    # 12.5 uOhm*cm
d_rho_lo_int_min = prog_stats[6]["r2_int"] - prog_stats[3]["rmin_int"]  # 15.4 uOhm*cm

print(f"  High-T invariance across 7 steps: RRR = {prog_RRRs.mean():.2f} +/- {prog_RRRs.std(ddof=1):.2f} "
      f"(CV={prog_RRRs.std(ddof=1)/prog_RRRs.mean()*100:.1f}%), "
      f"T_imp = {prog_Timps.mean():.1f} +/- {prog_Timps.std(ddof=1):.1f} K "
      f"(CV={prog_Timps.std(ddof=1)/prog_Timps.mean()*100:.1f}%)")
print(f"  V-shaped f_eff-invariant low-T upturn:")
print(f"    u(15K): {u15_T0*100:.2f}% (T0) -> {u15_min*100:.2f}% (+1.0m) -> {u15_opt*100:.2f}% (+3.5m) -> "
      f"{u15_end*100:.2f}% (+10.5m, {u15_end/u15_min:.2f}x min, {u15_end/u15_opt:.2f}x opt)")
print(f"    u(10K): {u10_T0*100:.2f}% (T0) -> {u10_opt*100:.2f}% (+3.5m) -> {u10_end*100:.2f}% (+10.5m, {u10_end/u10_opt:.2f}x); "
      f"T_up: 20.2 -> 18.7 -> 24.1 K")
print(f"  f_eff-normalized low-T resistivity increment (+3.5m opt -> +10.5m quenched): "
      f"d_rho_int = {d_rho_lo_int_10:.1f} uOhm*cm (vs 10K opt; {d_rho_lo_int_min:.1f} uOhm*cm vs r_min opt)")
assert prog_RRRs.std(ddof=1) / prog_RRRs.mean() < 0.03
assert u15_min < u15_T0 and u15_end > 3.5 * u15_min and u10_end > 2.2 * u10_opt


# =============================================================================
# SECTION 5: THz-Calibrated Optical Spectral Weight & Abrikosov-Gor'kov Bounds
# =============================================================================
print_header("SECTION 5: THz Drude Calibration & Abrikosov-Gor'kov Pair-Breaking Bounds")

gamma_D_Hz = 3.3e12
tau_tr_Cheng = 1.0 / (2.0 * np.pi * gamma_D_Hz)
Gamma_tr_Cheng_eV = (HBAR / (2.0 * tau_tr_Cheng)) / E_CHG
Gamma_tr_Cheng_K = Gamma_tr_Cheng_eV * E_CHG / K_B
sigma0_Cheng = 9.5e5
rho0_Cheng_uOhm = 1.0 / (9.5e3) * 1e6
wp_exp_eV = HBAR * np.sqrt(sigma0_Cheng / (EPS0 * tau_tr_Cheng)) / E_CHG
Z_opt_avg = (wp_exp_eV / np.mean(wp_vals))**2
lam_clean_nm = (HBAR * C_LIGHT / (wp_exp_eV * E_CHG)) * 1e9
gamma_per_uOhm = Gamma_tr_Cheng_K / rho0_Cheng_uOhm

Delta_Cheng_Hz = 0.6e12
l_over_xi_Cheng = np.pi * tau_tr_Cheng * (2.0 * np.pi * Delta_Cheng_Hz)

print(f"Cheng et al. (2310.02586) Nd0.85Sr0.15NiO2/LSAT (Tc=17 K, T0=15 K):")
print(f"  gamma_D = 3.3 THz -> tau_tr = {tau_tr_Cheng*1e15:.2f} fs, "
      f"Gamma_tr = {Gamma_tr_Cheng_eV*1e3:.2f} meV ({Gamma_tr_Cheng_K:.2f} K)")
print(f"  sigma_1(20K, 0) = 9.5e3 S/cm (rho0 = {rho0_Cheng_uOhm:.1f} uOhm*cm) -> hbar*wp_exp = {wp_exp_eV:.3f} eV")
print(f"  Z_opt = (wp_exp/wp_bare)^2 = {Z_opt_avg:.4f} (wp_bare = {np.mean(wp_vals):.2f} eV)")
print(f"  lam_clean = {lam_clean_nm:.1f} nm; vs Harvey lam0=750-1350 nm -> f_s = "
      f"{(lam_clean_nm/1350.0)**2:.3f}-{(lam_clean_nm/750.0)**2:.3f}")
print(f"  Dirty-limit check: l_tr/xi_0 = {l_over_xi_Cheng:.3f} (Cheng reports ~0.57)")
print(f"  Calibration: Gamma_tr/kB = {gamma_per_uOhm:.3f} K per uOhm*cm")
assert abs(l_over_xi_Cheng - 0.571) < 0.005

AG_CRIT_FACTOR = np.pi / (2.0 * np.exp(GAMMA_E))


def ag_Tc0_given_Gamma(Tc, Gamma_K):
    alpha = Gamma_K / (2.0 * np.pi * Tc)
    return Tc * np.exp(digamma(0.5 + alpha) - digamma(0.5))


def ag_Gamma_given_Tc(Tc, Tc0):
    rhs = np.log(Tc0 / Tc) + digamma(0.5)
    alpha = brentq(lambda a: digamma(0.5 + a) - rhs, 1e-12, 200.0)
    return alpha * 2.0 * np.pi * Tc


print("\n5A. Background AG test across doped & parent films (Gamma_tr = (hbar*eps0/2)*wp^2*rho0):")
print("    At wp_exp = 0.982 eV, conservative -30% downward shift 0.7*wp_exp = 0.687 eV (-51% Drude weight),")
print("    and +30% upward shift 1.3*wp_exp = 1.276 eV (+69% Drude weight):")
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
    # Because Gamma_tr = (hbar*eps0/2) * wp^2 * rho0 at fixed rho0, lowering wp lowers Gamma_tr:
    Tc0_iso_lowp = ag_Tc0_given_Gamma(Tc, (0.7**2) * G_tr)
    Tc0_iso_hiwp = ag_Tc0_given_Gamma(Tc, (1.3**2) * G_tr)
    assert Tc0_iso_lowp < Tc0_iso < Tc0_iso_hiwp and Tc0_iso_lowp > 50.0
    print(f"  {name:38s}: Tc={Tc:5.2f} K, rho0={rho0_u:5.1f} -> Gamma_tr={G_tr:5.1f} K | "
          f"g=1 => Tc0={Tc0_iso:5.1f} K (0.7*wp: {Tc0_iso_lowp:4.1f} K; 1.3*wp: {Tc0_iso_hiwp:5.1f} K) | "
          f"g_pb(Tc0=25/40K) = {g25:.3f}/{g40:.3f}")

print("\n5B. Independent cross-check from Harvey (2201.12971) Table 1 (T** = 0.83*sqrt(Gamma_pb*Delta0)):")
for R, Tc, tss_ratio in [("La0.8Sr0.2NiO2", 7.6, 0.50), ("Pr0.8Sr0.2NiO2", 10.1, 0.30)]:
    Tss = tss_ratio * Tc
    Delta0_K = 1.7 * Tc
    Gamma_pb_Harvey = (Tss / 0.83)**2 / Delta0_K
    print(f"  {R}: Tc={Tc:.1f} K, T**/Tc={tss_ratio:.2f} (T**={Tss:.2f} K) -> Gamma_pb ~ {Gamma_pb_Harvey:.2f} K << Gamma_tr")
    assert Gamma_pb_Harvey < 5.0

print("\n5C. Required pair-breaking efficiency g_pb^(O-vac) IF Parzyck Fig. 6 quenching is disorder-driven:")
d_Gamma_tr_10 = gamma_per_uOhm * d_rho_lo_int_10
d_Gamma_tr_min = gamma_per_uOhm * d_rho_lo_int_min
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
# SECTION 6: Un-Tuned Qualitative Comparison of 2D Tinkham GL with Vector-Parsed
#            Li et al. (2607.16684) Fig. 4b Data & Pauli-Limit Continuity
# =============================================================================
print_header("SECTION 6: Un-Tuned 2D Tinkham Consistency Check (Fig. 4b) & Pauli Continuity")

Tc50_Pr = 14.18 / 1.86  # 7.624 K (Li 2607.16684 Fig. 4b caption: H_P = 1.86*Tc_50% = 14.18 T)
HP_Pr = 14.18           # T
xi_ab_Pr = 6.23e-9      # m (from Li et al.'s own GL analysis of Fig. 4b)
d_sc_Pr = 3.56e-9       # m (from Li et al.'s own GL analysis of Fig. 4b)

Hc2_c_0 = PHI0 / (2.0 * np.pi * xi_ab_Pr**2)                           # 8.48 T
Hc2_ab_orb_0 = np.sqrt(12.0) * PHI0 / (2.0 * np.pi * d_sc_Pr * xi_ab_Pr)  # 51.40 T
gamma_2D_0 = Hc2_ab_orb_0 / Hc2_c_0                                    # 6.06
alpha_M_ab = np.sqrt(2.0) * Hc2_ab_orb_0 / HP_Pr                       # 5.13
alpha_M_c = np.sqrt(2.0) * Hc2_c_0 / HP_Pr                             # 0.85

# Vector-parsed experimental points from Li et al. (2607.16684) Fig. 4b (PDF stream 1)
# High-field WM5 star series (H||ab and Hperp_ab):
li_ab_wm5 = np.array([
    [0.5946, 35.00], [0.6441, 31.54], [0.6928, 29.30], [0.7434, 25.67],
    [0.7926, 22.84], [0.8421, 17.96], [0.8916, 13.48], [0.9410,  7.53], [0.9905, 2.40],
])
li_c_wm5 = np.array([
    [0.1587, 10.78], [0.1986,  9.85], [0.2976,  7.32], [0.3966,  5.37],
    [0.4956,  3.95], [0.5946,  2.83], [0.6936,  1.94], [0.7926,  1.22],
    [0.8915,  0.55], [0.9481,  0.08],
])
# Near-Tc PPMS dark-red circle series:
li_ab_ppms = np.array([
    [0.9677, 8.96], [0.9728, 6.95], [0.9806, 4.94], [0.9898, 2.43], [0.9950, 1.42],
])
li_c_ppms = np.array([
    [0.2693, 7.03], [0.3991, 5.02], [0.6886, 3.00], [0.7784, 1.19],
    [0.8283, 0.78], [0.8683, 0.38], [0.9581, 0.08],
])

print(f"PrNiO2 (2607.16684): Tc_50%={Tc50_Pr:.3f} K, H_P={HP_Pr:.2f} T; "
      f"Li et al. GL fits: xi_ab(0)={xi_ab_Pr*1e9:.2f} nm, d_sc={d_sc_Pr*1e9:.2f} nm")
print(f"  2D Tinkham scales from Li's GL params: Hc2^c(0)={Hc2_c_0:.2f} T, Hc2^ab,orb(0)={Hc2_ab_orb_0:.2f} T, "
      f"gamma_2D(0)={gamma_2D_0:.2f}, alpha_M^ab={alpha_M_ab:.2f}, alpha_M^c={alpha_M_c:.2f}")
print("  NOTE: Because xi_ab(0) and d_sc come from Li et al.'s own GL analysis and gamma_2D(T) diverges at Tc,")
print("        this is an UN-TUNED qualitative consistency check at measured T/Tc, NOT a 0-parameter derivation of 68.")

print("\n  6A. Matched-temperature comparison on WM5 high-field PrNiO2 (Fig. 4b orange stars, NO T-tuning):")
matched_pairs = [
    (0.5946, 35.00, 2.83),
    (0.6932, 29.30, 1.94),
    (0.7926, 22.84, 1.22),
    (0.8916, 13.48, 0.55),
]
gam_obs_list, gam_2d_list = [], []
for t_m, hab_obs, hc_obs in matched_pairs:
    hab_gl = Hc2_ab_orb_0 * np.sqrt(1.0 - t_m)
    hc_gl = Hc2_c_0 * (1.0 - t_m)
    g_obs = hab_obs / hc_obs
    g_2d = gamma_2D_0 / np.sqrt(1.0 - t_m)
    gam_obs_list.append(g_obs)
    gam_2d_list.append(g_2d)
    print(f"    T/Tc={t_m:.4f}: Hc2^ab={hab_obs:5.2f} T (GL:{hab_gl:5.2f}), "
          f"Hc2^c={hc_obs:4.2f} T (GL:{hc_gl:4.2f}) | "
          f"gamma_obs={g_obs:4.1f} vs gamma_2D={g_2d:4.1f} (ratio={g_obs/g_2d:.2f})")

# Verify monotonic rise of measured anisotropy and systematic excess above single-slope GL
assert all(gam_obs_list[i] < gam_obs_list[i + 1] for i in range(len(gam_obs_list) - 1))
assert all(1.25 < gam_obs_list[i] / gam_2d_list[i] < 1.45 for i in range(len(gam_obs_list)))

# Near-Tc slope audit (explaining why gamma_obs > gamma_2D and why near-Tc ratio reaches ~57-68)
m_c_wm5_hi = li_c_wm5[:, 0] >= 0.55
slope_c_wm5 = np.sum((1.0 - li_c_wm5[m_c_wm5_hi, 0]) * li_c_wm5[m_c_wm5_hi, 1]) / np.sum((1.0 - li_c_wm5[m_c_wm5_hi, 0])**2)
m_c_ppms_hi = li_c_ppms[:, 0] >= 0.75
slope_c_ppms = np.sum((1.0 - li_c_ppms[m_c_ppms_hi, 0]) * li_c_ppms[m_c_ppms_hi, 1]) / np.sum((1.0 - li_c_ppms[m_c_ppms_hi, 0])**2)
slope_ab_ppms = np.sum((1.0 - li_ab_ppms[:, 0]) * li_ab_ppms[:, 1]) / np.sum((1.0 - li_ab_ppms[:, 0])**2)
slope_ratio_ppms = slope_ab_ppms / slope_c_ppms

print("\n  6B. Near-Tc PPMS PrNiO2 comparison (Fig. 4b dark-red circles, t = 0.968-0.995):")
for t_m, hab_obs in li_ab_ppms:
    hab_gl = Hc2_ab_orb_0 * np.sqrt(1.0 - t_m)
    print(f"    T/Tc={t_m:.4f}: Hc2^ab(obs)={hab_obs:4.2f} T vs 51.40*sqrt(1-t)={hab_gl:4.2f} T (obs < 2D Tinkham)")
    assert hab_obs < hab_gl
print(f"    Near-Tc linear Hc2^c slopes (depressed below global GL 8.48 T by low-T upward curvature):")
print(f"      WM5 (t>=0.59): {slope_c_wm5:.2f} T; PPMS (t>=0.77): {slope_c_ppms:.2f} T")
print(f"    Near-Tc PPMS linear Hc2^ab slope: {slope_ab_ppms:.1f} T -> slope ratio = {slope_ratio_ppms:.1f} "
      f"(qualitatively consistent with Li et al.'s ~68 'near Tc,50%')")
assert 50.0 < slope_ratio_ppms < 65.0

print(f"\n  6C. Un-tuned Pauli-limit ratio at measured t=0.5946 (Hc2^ab = 35.00 T):")
pauli_ratio_TK = 35.00 / Tc50_Pr
pauli_mult = 35.00 / HP_Pr
print(f"    mu0*Hc2^ab(0.595 Tc)/Tc_50% = {pauli_ratio_TK:.2f} T/K ({pauli_mult:.2f} H_P),")
print("    smoothly extending Osada (2510.04431) La1-xSrxNiO2: 3.2 (x=0.24) -> 3.5 (x=0.16) -> 4.4 T/K (x=0.12).")
assert abs(pauli_ratio_TK - 4.59) < 0.02
assert abs(pauli_mult - 2.47) < 0.02


# =============================================================================
# SECTION 7: Disconnected Parent Regime Audit (Steric Variance, A-Site
#            Electrostatics, & Lee et al. 2203.02580 Hole Freeze-Out Audit)
# =============================================================================
print_header("SECTION 7: Disconnected Parent Regime & Lee et al. Hole Freeze-Out Audit")

r_Pr3, r_La3, r_Nd3, r_Ca2, r_Sr2 = 1.126, 1.160, 1.109, 1.120, 1.260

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
print(f"  Ratio sigma_A^2(67% La) / sigma_A^2(3% Ca) = {ratio_La_Ca:.0f}x")
print(f"  Ratio sigma_A^2(3% Sr)  / sigma_A^2(3% Ca) = {ratio_Sr_Ca:.0f}x")
assert ratio_La_Ca > 200.0 and ratio_Sr_Ca > 400.0

a_Pr, c_Pr = 3.905, 3.320
r_As = a_Pr / np.sqrt(2.0)
r_ANi = np.sqrt(a_Pr**2 / 2.0 + c_Pr**2 / 4.0)
print(f"\n7B. Infinite-layer A-site proximity (no rock-salt blocking layer):")
print(f"  r(A - interstitial s) = {r_As:.3f} A (z_s = 4); r(A - Ni) = {r_ANi:.3f} A (z_Ni = 8)")
for eps_r in [5.0, 10.0]:
    Vc_s = E_CHG / (4.0 * np.pi * EPS0 * eps_r * r_As * 1e-10)
    Vc_Ni = E_CHG / (4.0 * np.pi * EPS0 * eps_r * r_ANi * 1e-10)
    print(f"  Unscreened Coulomb scale (eps_r={eps_r:4.1f}): V_C(s) = {Vc_s:.2f} eV, V_C(Ni) = {Vc_Ni:.2f} eV")

for x in [0.01, 0.02, 0.03, 0.05, 0.14]:
    p_s = 1.0 - (1.0 - x)**4
    p_Ni = 1.0 - (1.0 - x)**8
    d_imp_nm = (a_Pr * 0.1) / np.sqrt(x)
    N_cp = np.pi * (xi_ab_Pr * 1e10)**2 * x / a_Pr**2
    print(f"  x={x:.2f}: P_>=1(s)={p_s*100:5.1f}%, P_>=1(Ni)={p_Ni*100:5.1f}%, "
          f"d_imp={d_imp_nm:.2f} nm, N_imp(pi*xi_ab^2)={N_cp:5.1f}")

print("\n7C. Lee et al. (2203.02580) Hole Freeze-Out Interpretation: SI Eqs. (3)-(6) Audit,")
print("    Conductivity-Space Hall Diagnostic & Stage 1 Parameter-Degeneracy Audit:")

c1_Lee = 0.075
c2_half = 0.120e-3
c2_Lee = 2.0 * c2_half
V_uc_LSAT_cm3 = (3.868e-8)**2 * (3.32e-8)

ne_mue_true_cm = 1.0 / (c2_Lee * E_CHG)
ne_mue_true_uc = ne_mue_true_cm * V_uc_LSAT_cm3
nh_true_cm = 2.0 * c1_Lee / (c2_Lee * E_CHG)
nh_true_uc = nh_true_cm * V_uc_LSAT_cm3
mue_forced = 1.0 / (2.0 * c1_Lee)
ne_forced_uc = ne_mue_true_uc / mue_forced
sig_e_forced = 1.0 / c2_Lee

test_muh = np.array([0.1, 1.0, 5.0, 20.0])
sxx_chk = E_CHG * (nh_true_cm * test_muh + ne_mue_true_cm)
rxx_chk = 1.0 / sxx_chk
RH_chk = (1.0 / E_CHG) * (nh_true_cm * test_muh**2 - ne_mue_true_cm * mue_forced) / (nh_true_cm * test_muh + ne_mue_true_cm)**2
resid_eq3 = float(np.max(np.abs(rxx_chk - (-c1_Lee * RH_chk + c2_half))))
assert resid_eq3 < 1e-16
assert abs(ne_forced_uc - nh_true_uc) < 1e-14

print(f"  [Audit] Lee SI Eq. (3) undifferentiated polynomial audit (residual = {resid_eq3:.2e}):")
print(f"    True n_e*mu_e = {ne_mue_true_cm:.2e} (V s cm)^-1 = {ne_mue_true_uc:.3f} cm^2/(V s)/u.c.; "
      f"forced mu_e = {mue_forced:.2f} cm^2/(V s), n_e = n_h = {ne_forced_uc:.3f}/u.c., "
      f"hard bound rho_xx <= {c2_Lee*1e3:.3f} mOhm*cm (sigma_e = {sig_e_forced:.0f} S/cm).")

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
assert r0_e[0] > c2_Lee * 1e3 and r0_e[1] > c2_Lee * 1e3
print(f"    VIOLATION in Fig. 3: rho_xx(1.18 K) = {r0_e[1]:.4f}, rho_xx(0.43 K) = {r0_e[0]:.4f} > 0.240 mOhm*cm.")

sxx_e = 1000.0 / r0_e
sxy_e = sxy_1e4 * 1e4
mr14_e = (r14_e - r0_e) / r0_e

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

m_s1 = (T_e >= 7.5) & (T_e <= 42.0)
m_s2 = (T_e <= 8.5)
r_s1 = stats.linregress(sxx_e[m_s1], sxy_e[m_s1])
g_s1 = stats.linregress(np.log(r0_e[m_s1]), np.log(np.abs(RH_e[m_s1])))
r_s2 = stats.linregress(sxx_e[m_s2], sxy_e[m_s2])
g_s2 = stats.linregress(np.log(r0_e[m_s2]), np.log(np.abs(RH_e[m_s2])))

dS_tot = sxx_e[T_e == 40.01][0] - sxx_e[0]
dS_s1 = sxx_e[T_e == 40.01][0] - sxx_e[T_e == 7.97][0]
dS_s2 = sxx_e[T_e == 7.97][0] - sxx_e[0]

S1_s1 = r_s1.slope
I1_s1 = -r_s1.intercept
sxx_043 = float(sxx_e[0])                  # 3762.23 S/cm (positivity ceiling sigma_e < sigma_xx(0.43 K))
sxx_8K = float(sxx_e[T_e == 7.97][0])      # 4454.34 S/cm
sig_e_zero_mue = I1_s1 / S1_s1             # 7289.21 S/cm (> sxx_043 => mu_e > 0 on all (0, sxx_043))
dnh_pure_nh_uc = (dS_s1 / (E_CHG * S1_s1)) * V_uc_LSAT_cm3  # pure-n_h(T) ansatz only
dSig_sq_uS = dS_s1 * 3.32e-8 * 1e6         # 26.6 uS per NiO2 plane
e2_pih_uS = (E_CHG**2 / (np.pi * H_PLANCK)) * 1e6


def stage1_degeneracy(sig_e):
    """Under affine hole-density freeze-out (sigma_xy/B = S1*sigma_xx - I1), map any
    0 < sigma_e < sigma_xx(0.43 K) to (mu_e, n_e/u.c., classical 2-band orbital MR at 14 T, 8 K)."""
    mu_e = I1_s1 / sig_e - S1_s1
    ne_uc = (sig_e / (E_CHG * mu_e)) * V_uc_LSAT_cm3
    sig_h_8K = sxx_8K - sig_e
    mr_orb_14T_8K = sig_h_8K * sig_e * ((S1_s1 + mu_e) * 1e-4 * 14.0)**2 / (sxx_8K**2)
    return mu_e, ne_uc, mr_orb_14T_8K


def invert_external_ne(ne_uc):
    """Given external n_e/u.c. (e.g. ARPES), solve sigma_e^2 + (e*n_e*S1)*sigma_e - (e*n_e*I1) = 0."""
    ne_cm3 = ne_uc / V_uc_LSAT_cm3
    b_q = E_CHG * ne_cm3 * S1_s1
    c_q = -E_CHG * ne_cm3 * I1_s1
    sig_e = 0.5 * (-b_q + np.sqrt(b_q**2 - 4.0 * c_q))
    mu_e, ne_chk, _ = stage1_degeneracy(sig_e)
    assert abs(ne_chk - ne_uc) < 1e-12
    return sig_e, mu_e


# Verify full monotonicity and positivity across the entire allowed domain (0, sigma_xx(0.43 K))
sig_grid = np.linspace(500.0, sxx_043, 200)
mu_grid = I1_s1 / sig_grid - S1_s1
ne_grid = (sig_grid / (E_CHG * mu_grid)) * V_uc_LSAT_cm3
assert np.all(mu_grid > 0.0) and np.all(np.diff(ne_grid) > 0.0)
assert sig_e_zero_mue > sxx_043
assert abs(sxx_043 - 3762.23) < 0.1

mu_1000, ne_1000, mr_1000 = stage1_degeneracy(1000.0)
mu_2200, ne_2200, mr_2200 = stage1_degeneracy(2200.0)
mu_2500, ne_2500, mr_2500 = stage1_degeneracy(2500.0)
mu_3000, ne_3000, mr_3000 = stage1_degeneracy(3000.0)
mu_3700, ne_3700, mr_3700 = stage1_degeneracy(3700.0)
mu_ceil, ne_ceil, mr_ceil = stage1_degeneracy(sxx_043)

sig_ext_030, mue_ext_030 = invert_external_ne(0.030)
sig_ext_025, mue_ext_025 = invert_external_ne(0.025)
sig_ext_035, mue_ext_035 = invert_external_ne(0.035)

print(f"  [Diagnostic] x=0.075 (40 K -> 0.43 K, total Delta sigma_xx = -{dS_tot:.1f} S/cm, -{dS_tot/sxx_e[T_e==40.01][0]*100:.1f}%):")
print(f"    Stage 1 (8-40 K, {dS_s1/dS_tot*100:.1f}% of drop, Delta sigma_sq={dSig_sq_uS:.1f} uS = {dSig_sq_uS/e2_pih_uS:.2f} e^2/(pi h), "
      f"max|MR(14T)|={np.max(np.abs(mr14_e[m_s1]))*100:.2f}%):")
print(f"      sigma_e-independent observables: S_Hall = {S1_s1:+.2f} +/- {r_s1.stderr:.2f} cm^2/(V s) "
      f"(r={r_s1.rvalue:+.3f}, p={r_s1.pvalue:.2e}), I1 = ({I1_s1/1e4:.3f} +/- {r_s1.intercept_stderr/1e4:.3f})e4 C cm V^-2 s^-2, "
      f"gamma_H = {g_s1.slope:.2f} +/- {g_s1.stderr:.2f} > 2")
print("      Excludes pure EEI (gamma_H=2), band-uniform WL+EEI (0<=gamma_H<=2), and electron-only suppression;")
print("      isolates hole-channel suppression delta(sigma_h) < 0 (band-selective hole-WL disfavored by MR(14T) in [-0.53%, +0.84%]).")
print(f"    [Degeneracy audit] Low-field (rho_xx, R_H) leaves sigma_e in (0, sigma_xx(0.43K)={sxx_043:.1f} S/cm) UNCONSTRAINED")
print(f"      (I1/S1 = {sig_e_zero_mue:.1f} S/cm > {sxx_043:.1f} S/cm; Lee et al. Hall is linear to 14 T with omega_c*tau ~ 0.002):")
for lbl, se_v, me_v, ne_v, mr_v in [
    ("low-sigma_e benchmark",              1000.0, mu_1000, ne_1000, mr_1000),
    ("intermediate sweep point",           2200.0, mu_2200, ne_2200, mr_2200),
    ("intermediate sweep point",           2500.0, mu_2500, ne_2500, mr_2500),
    ("intermediate sweep point",           3000.0, mu_3000, ne_3000, mr_3000),
    ("high-sigma_e benchmark",             3700.0, mu_3700, ne_3700, mr_3700),
    ("positivity ceiling sigma_h(0.43K)=0", sxx_043, mu_ceil, ne_ceil, mr_ceil),
]:
    print(f"      sigma_e={se_v:6.1f} S/cm [{lbl:35s}] -> mu_e={me_v:5.2f} cm^2/(V s), "
          f"n_e={ne_v:.5f}/u.c., MR_orb(14T,8K)={mr_v*100:.3f}%")
print(f"      => n_e spans >{ne_3700/ne_1000:.1f}x across [1000, 3700] S/cm (0 to {ne_ceil:.4f}/u.c. across full allowed domain);")
print("         Stage 1 transport does NOT determine n_e or mu_e (and pure-n_h Delta n_h = "
      f"{dnh_pure_nh_uc:.3f}/u.c. & mu_h = {S1_s1:.2f} also depend on assuming constant mu_h).")
print(f"      Compatibility-only inverse check (external ARPES input, NOT a transport determination):")
print(f"        external n_beta = 0.030/u.c. (0.025-0.035) -> sigma_e = {sig_ext_030:.1f} S/cm "
      f"({sig_ext_025:.1f}-{sig_ext_035:.1f}, inside (0, {sxx_043:.1f})), mu_e = {mue_ext_030:.2f} cm^2/(V s)")
print(f"    Stage 2 (0.43-8 K, {dS_s2/dS_tot*100:.1f}% of drop, MR(14T,0.43K)={mr14_e[0]*100:+.2f}%):")
print(f"      S_Hall = {r_s2.slope:+.2f} +/- {r_s2.stderr:.2f} cm^2/(V s) (r={r_s2.rvalue:+.3f}, p={r_s2.pvalue:.2e}), "
      f"gamma_H = {g_s2.slope:.2f} +/- {g_s2.stderr:.2f} < 2")
assert r_s1.slope > 8.0 and r_s1.pvalue < 0.005 and g_s1.slope > 3.0
assert r_s2.slope < -1.5 and r_s2.pvalue < 0.005 and g_s2.slope < 2.0
assert abs(dSig_sq_uS - 26.6) < 0.1 and abs(dSig_sq_uS / e2_pih_uS - 2.16) < 0.01
assert abs(ne_1000 - 0.00475) < 1e-4 and abs(ne_2200 - 0.02844) < 1e-4
assert abs(ne_2500 - 0.03902) < 1e-4 and abs(ne_3700 - 0.11404) < 1e-4
assert abs(ne_ceil - 0.1200) < 1e-4 and ne_3700 / ne_1000 > 20.0
assert all(mr_v < 0.0025 for mr_v in [mr_1000, mr_2200, mr_2500, mr_3000, mr_3700, mr_ceil])
assert 0.0 < sig_ext_030 < sxx_043 and abs(sig_ext_030 - 2248.8) < 1.0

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
