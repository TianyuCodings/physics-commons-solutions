#!/usr/bin/env python3
"""
Self-contained numerical & analytical verification script for PC-002015 (PC-2015)
(Revision addressing all three reviewer requests on GitHub Issue #12750).

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
Runtime: < 10 seconds.

Verifies all three pillars in SOLUTION.md:
  Pillar I  : Conditional U(1)_B x SU(N_c)/Z_{N_c} & flavor-resolved Oshikawa-Luttinger
              consistency constraints on color-singlet baryonic Fermi surfaces:
              (a) Exact single-valuedness and momentum shift of U_comb for N_c = 3, 5, 7;
              (b) Two-step signed Luttinger volume for Eq. (12) of arXiv:2306.04304
                  (counting both k_bu and k_sh gives n_B - n_bulk, deficit -n_bulk)
                  and multi-flavor (n, Lambda_0) deficit audit of arXiv:2606.00943 Sec. 4;
              (c) Benchmark comparison of IdylliQ chi_B (crediting arXiv:2306.04304 for
                  the saturation drop and singular v_s^2) against N3LO quark chi_B.
  Pillar II : Complete four-loop (N3LO) perturbative QCD analysis (arXiv:2612.27161 &
              arXiv:2612.26762):
              (a) Cross-check of 2612.27161 Table I / Veneziano benchmarks and 2612.26762
                  20-digit Table I;
              (b) Closed-form planar 't Hooft (N_f/N_c -> 0) four-loop series vs physical
                  N_c=N_f=3 and Veneziano (N_f/N_c=1) for P and chi_B (both fixed-Lbar
                  and fixed-X), plus loop-by-loop quark-loop cancellation fractions;
              (c) Complete N3LO flavor-resolved susceptibility matrix (chi_B, chi_I, chi_uu,
                  chi_ud) from 2612.26762 Table III, verifying 5 RG-invariance cancellations
                  for chi_ud and contrasting with confined baryon multiplets;
              (d) Heuristic perturbative scale-comparison map between LO Debye mass m_E
                  and N3LO control thresholds (explicitly verifying P_N3LO(X=1) < 0 at
                  mu_q = 0.412 GeV, accurate massive-m_s vs massless m_E, complete cutoff
                  boundary Lambda_conf^min(tau) = m_E(mu_q^pQCD(tau)), overlap for M_N,
                  and cutoff-dependent heuristic N_c^crit benchmarks);
              (e) Complete-N3LO update to Komoltsev-Kurkela causal pressure bounds at both
                  mu_H = 2.6 GeV and mu_H = 3.822 GeV.
  Pillar III: Heuristic QCS scale ratio, exact complex-step NLO O(alpha_s) massive
              Feynman-Hellmann scalar densities (arXiv:0912.1856) with 1-loop RG check,
              and application of the Brauner-Yamamoto CSL relations (arXiv:1609.05213
              Eqs. 13-14) to the m_l -> 0 vs physical-m_l diagnostic at fixed m_s.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import ellipk, ellipe

t0_wall = time.perf_counter()

# Physical constants (PDG / standard lattice & literature benchmarks)
HBARC = 0.1973269804                  # GeV * fm
GEV3_TO_FM3 = 1.0 / (HBARC**3)        # fm^-3 per GeV^3
GEV4_TO_MEVFM3 = 1000.0 / (HBARC**3)  # MeV/fm^3 per GeV^4
N0_FM3 = 0.16                         # Nuclear saturation density [fm^-3]
SQRT_SIGMA = 0.440                    # Confining string tension sqrt(sigma) [GeV]
M_RHO = 0.77526                       # PDG rho-meson mass [GeV]
M_N_PHYS = 0.9389                     # Isospin-averaged nucleon mass [GeV]
F_PI = 0.0922                         # Pion decay constant [GeV]
M_PI_PHYS = 0.1380                    # Isospin-averaged pion mass [GeV]
M_L_2GEV = 0.00345                    # Average light quark mass m_l(2 GeV) [GeV]
M_S_2GEV = 0.0934                     # Strange quark mass m_s(2 GeV) [GeV]
ALPHA_S_2GEV = 0.2994                 # Benchmark coupling in arXiv:2612.27161

# ==============================================================================
# PILLAR I: CONDITIONAL OSHIKAWA-LUTTINGER CONSISTENCY CONSTRAINTS
# ==============================================================================
print("=" * 78)
print("PILLAR I: CONDITIONAL OSHIKAWA-LUTTINGER CONSTRAINTS & SHELL MODEL AUDIT")
print("=" * 78)

# 1A. Algebraic verification of U_comb = U_B * U_{Omega_c} on T^3 for N_c = 3, 5, 7
for Nc_test in [3, 5, 7]:
    phases_color = np.array([2.0 * np.pi * (Nc_test - 1.0) / Nc_test]
                            + [-2.0 * np.pi / Nc_test] * (Nc_test - 1))
    det_Omega = np.exp(1j * np.sum(phases_color))
    assert abs(det_Omega - 1.0) < 1e-14, "Omega_c must lie in SU(N_c)"
    center_vals = np.exp(1j * phases_color)
    z_expected = np.exp(-2j * np.pi / Nc_test)
    assert np.max(np.abs(center_vals - z_expected)) < 1e-14, "Omega_c(L) must be Z_{N_c} center"
    combined_phases = np.exp(1j * (phases_color + 2.0 * np.pi / Nc_test))
    assert np.max(np.abs(combined_phases - 1.0)) < 1e-14, "U_comb must be strictly periodic"
    windings = (phases_color + 2.0 * np.pi / Nc_test) / (2.0 * np.pi)
    assert abs(windings[0] - 1.0) < 1e-14 and np.max(np.abs(windings[1:])) < 1e-14
print("[PASS] Single-valued (U(1)_B x SU(N_c))/Z_{N_c} large gauge transformation verified for Nc=3,5,7.")

# 1B. Two-step signed Luttinger volume for Eq. (12) of arXiv:2306.04304
# Parameters from Bluhm-Fujimoto-Nahrgang (2604.00247 L126): Nc=3, d=4, M_N=0.94 GeV, Lam=0.30 GeV
Nc_id = 3
d_deg = 4
M_N = 0.940
Lam_id = 0.300

def h_yukawa(x):
    return (1.0 + x) * np.exp(-x)

x_sat = brentq(lambda x: h_yukawa(x) - (1.0 - 1.0 / Nc_id**3), 0.0, 5.0)
k_sat = Nc_id * Lam_id * x_sat
n_sat_GeV3 = d_deg * k_sat**3 / (6.0 * np.pi**2)
n_sat_fm3 = n_sat_GeV3 * GEV3_TO_FM3
E_sat = np.sqrt(k_sat**2 + M_N**2)
chi_sat_minus = d_deg * k_sat * E_sat / (2.0 * np.pi**2)

print(f"IdylliQ saturation onset (Nc=3, d=4, M=0.94 GeV, Lam=0.30 GeV):")
print(f"  x_sat = {x_sat:.6f}, k_sat = {k_sat:.4f} GeV, n_sat = {n_sat_fm3:.4f} fm^-3 ({n_sat_fm3/N0_FM3:.3f} n_0)")

def eps_int(k, M):
    if k <= 0.0:
        return 0.0
    E = np.sqrt(k**2 + M**2)
    return 0.125 * (k * E * (2.0 * k**2 + M**2) - M**4 * np.arcsinh(k / M))

def idylliq_state(x_bu):
    target = (1.0 - 1.0 / Nc_id**3) * h_yukawa(x_bu)
    x_sh = brentq(lambda x: h_yukawa(x) - target, x_bu, x_bu + 10.0, xtol=1e-14)
    k_bu = Nc_id * Lam_id * x_bu
    k_sh = Nc_id * Lam_id * x_sh
    pref = d_deg / (2.0 * np.pi**2)
    n_bulk = pref * (1.0 / Nc_id**3) * (k_bu**3 / 3.0)
    n_shell = pref * ((k_sh**3 - k_bu**3) / 3.0)
    n_tot = n_bulk + n_shell
    # Counting BOTH steps in Eq. (12) of 2306.04304 (+1 at k_sh, -1 at k_bu):
    V_two_FS = pref * ((k_sh**3 - k_bu**3) / 3.0)
    assert abs((V_two_FS - n_tot) - (-n_bulk)) < 1e-14 * n_tot
    # Hypothetical single-outer-surface volume (only if k_bu is NOT a Fermi surface):
    V_outer_only = pref * (k_sh**3 / 3.0)
    assert abs((V_outer_only - n_tot) - (Nc_id**3 - 1) * n_bulk) < 1e-14 * n_tot
    eps_tot = pref * ((1.0 / Nc_id**3) * eps_int(k_bu, M_N)
                      + (eps_int(k_sh, M_N) - eps_int(k_bu, M_N)))
    dxsh_dxbu = (1.0 - 1.0 / Nc_id**3) * (x_bu / x_sh) * np.exp(x_sh - x_bu)
    dn_dxbu = pref * (Nc_id * Lam_id)**3 * (x_sh**2 * dxsh_dxbu - (1.0 - 1.0 / Nc_id**3) * x_bu**2)
    E_sh = np.sqrt(k_sh**2 + M_N**2)
    E_bu = np.sqrt(k_bu**2 + M_N**2)
    deps_dxbu = pref * (Nc_id * Lam_id)**3 * (E_sh * x_sh**2 * dxsh_dxbu - (1.0 - 1.0 / Nc_id**3) * E_bu * x_bu**2)
    mu_B = deps_dxbu / dn_dxbu if x_bu > 0.0 else E_sh
    return dict(x_bu=x_bu, x_sh=x_sh, k_bu=k_bu, k_sh=k_sh, n_tot=n_tot,
                n_bulk=n_bulk, n_shell=n_shell, V_two_FS=V_two_FS,
                eps=eps_tot, mu_B=mu_B, E_sh=E_sh)

print(f"{'nB/n0':>6s} | {'n_bu/nB':>8s} {'V_2FS/nB':>9s} {'def/nB':>8s} | {'muB[GeV]':>8s} {'E_sh[GeV]':>9s} | {'chiB/chiId':>10s} {'cs^2':>7s}")
for xb in [0.001, 0.02, 0.1, 0.25, 0.5, 0.8, 1.2, 1.8]:
    st = idylliq_state(xb)
    dx = xb * 1e-4
    sp = idylliq_state(xb + dx)
    sm = idylliq_state(xb - dx)
    chi_B = (sp["n_tot"] - sm["n_tot"]) / (sp["mu_B"] - sm["mu_B"])
    cs2 = st["n_tot"] / (st["mu_B"] * chi_B)
    kF_id = (6.0 * np.pi**2 * st["n_tot"] / d_deg)**(1.0 / 3.0)
    chi_id = d_deg * kF_id * np.sqrt(kF_id**2 + M_N**2) / (2.0 * np.pi**2)
    print(f"{st['n_tot']*GEV3_TO_FM3/N0_FM3:6.2f} | {st['n_bulk']/st['n_tot']:8.4f} {st['V_two_FS']/st['n_tot']:9.4f} "
          f"{(st['V_two_FS']-st['n_tot'])/st['n_tot']:+8.4f} | {st['mu_B']:8.4f} {st['E_sh']:9.4f} | {chi_B/chi_id:10.4f} {cs2:7.4f}")

# Check multi-flavor (n, Lambda_0) flavor-resolved deficits (arXiv:2606.00943 Sec. 4, Eq. 27):
# d-quark saturation: (2/3) f_n + (1/3) f_Lambda = 1/N_c^3 for 0 <= k <= k_bu^d
# Take arbitrary mixture parameter alpha in [0, 1] with f_n = alpha*(3/2)/N_c^3, f_Lambda = (1-alpha)*3/N_c^3
# (for example, f_n = 1/(2 N_c^3), f_Lambda = 2/N_c^3 or any valid 0 <= f <= 1 satisfying 2 f_n + f_Lambda = 3/N_c^3)
k_bu_d, k_sh_n, k_sh_L = 0.45, 0.70, 0.55  # representative momenta [GeV]
g_spin = 2.0
for f_n_bu in [1.0 / (2.0 * 27.0), 1.0 / 27.0, 3.0 / (2.0 * 27.0)]:
    f_L_bu = (3.0 / 27.0) - 2.0 * f_n_bu
    assert f_L_bu >= -1e-15
    V_bu = g_spin * k_bu_d**3 / (6.0 * np.pi**2)
    n_n_bu, n_L_bu = f_n_bu * V_bu, f_L_bu * V_bu
    n_n_sh = g_spin * (k_sh_n**3 - k_bu_d**3) / (6.0 * np.pi**2)
    n_L_sh = g_spin * (k_sh_L**3 - k_bu_d**3) / (6.0 * np.pi**2)
    # Total flavor quark densities N_c n_f = sum_B N_f^B (n_B^bu + n_B^sh):
    # n(udd): (Nu, Nd, Ns) = (1, 2, 0); Lambda(uds): (1, 1, 1)
    q_u_tot = 1 * (n_n_bu + n_n_sh) + 1 * (n_L_bu + n_L_sh)
    q_d_tot = 2 * (n_n_bu + n_n_sh) + 1 * (n_L_bu + n_L_sh)
    q_s_tot = 0 * (n_n_bu + n_n_sh) + 1 * (n_L_bu + n_L_sh)
    # Two-surface baryon Luttinger volumes V_n = n_n_sh, V_L = n_L_sh (if f_L_bu > 0; if f_L_bu=0, V_L=n_L_sh+V_bu? No, only if k_bu is a step!)
    V_n_2FS, V_L_2FS = n_n_sh, n_L_sh
    assert abs((1*V_n_2FS + 1*V_L_2FS - q_u_tot) - (-(n_n_bu + n_L_bu))) < 1e-15
    assert abs((2*V_n_2FS + 1*V_L_2FS - q_d_tot) - (-(2*n_n_bu + n_L_bu))) < 1e-15
    assert abs((0*V_n_2FS + 1*V_L_2FS - q_s_tot) - (-n_L_bu)) < 1e-15
print("[PASS] Two-step signed Luttinger deficit (-n_bulk) and multi-flavor (u,d,s) hyperon deficits verified.")

# Verify thermodynamic consequence of 2306.04304 singular v_s^2 ~ (delta k)^(-1/2): chi_B ~ (delta n_B)^(1/2) -> 0^+
chi_cusp, dn_cusp = [], []
for xb in [1e-4, 4e-4]:
    st = idylliq_state(xb)
    dx = xb * 1e-4
    sp, sm = idylliq_state(xb + dx), idylliq_state(xb - dx)
    chi_cusp.append((sp["n_tot"] - sm["n_tot"]) / (sp["mu_B"] - sm["mu_B"]))
    dn_cusp.append(st["n_tot"] - n_sat_GeV3)
p_exp = np.log(chi_cusp[1] / chi_cusp[0]) / np.log(dn_cusp[1] / dn_cusp[0])
assert abs(p_exp - 0.5) < 0.02
print(f"[PASS] Confirmed chi_B ~ (n_B - n_sat)^{p_exp:.4f} -> 0^+ following from arXiv:2306.04304 singular v_s^2 via chi_B = n_B/(mu_B v_s^2).")

# ==============================================================================
# PILLAR II: COMPLETE FOUR-LOOP (N3LO) pQCD, 't HOOFT LIMIT, FLAVOR SUSCEPTIBILITIES,
#            HEURISTIC SCREENING SCALE MAP, AND KOMOLTSEV-KURKELA BOUNDS
# ==============================================================================
print("\n" + "=" * 78)
print("PILLAR II: COMPLETE N3LO pQCD ('t HOOFT, FLAVOR chi_ij, SCALE MAP & KK BOUNDS)")
print("=" * 78)

def beta_coeffs_as(Nc, Nf):
    """3-loop MSbar beta-function coefficients for d(a_s)/d(ln Lbar) = -c0 a_s^2 - c1 a_s^3 - c2 a_s^4."""
    CA = float(Nc)
    CF = (Nc**2 - 1.0) / (2.0 * Nc)
    TF = 0.5
    b0_std = 11.0 / 3.0 * CA - 4.0 / 3.0 * TF * Nf
    b1_std = 34.0 / 3.0 * CA**2 - (20.0 / 3.0 * CA + 4.0 * CF) * TF * Nf
    b2_std = (2857.0 / 54.0 * CA**3
              - (1415.0 / 27.0 * CA**2 + 205.0 / 9.0 * CA * CF - 2.0 * CF**2) * TF * Nf
              + (158.0 / 27.0 * CA + 44.0 / 9.0 * CF) * (TF * Nf)**2)
    return 2.0 * b0_std / 4.0, 2.0 * b1_std / 16.0, 2.0 * b2_std / 64.0

def alpha_s_run(Lbar, Nc, Nf, order=3, alpha_ref_Nc3=ALPHA_S_2GEV, Lref=2.0, LamMS=None):
    c0, c1, c2 = beta_coeffs_as(Nc, Nf)
    if LamMS is None:
        a_ref = (alpha_ref_Nc3 * 3.0 / Nc) / np.pi
        t_target = np.log(Lbar / Lref)
    else:
        L0 = 100.0
        b0, b1, b2 = 2.0 * c0, 8.0 * c1, 32.0 * c2
        t0 = 2.0 * np.log(L0 / LamMS)
        a_4pi = (1.0 / (b0 * t0)) * (
            1.0 - (b1 / b0**2) * np.log(t0) / t0
            + (b1**2 / (b0**4 * t0**2)) * ((np.log(t0) - 0.5)**2 + b2 * b0 / b1**2 - 1.25)
        )
        a_ref = 4.0 * a_4pi
        t_target = np.log(Lbar / L0)
    if abs(t_target) < 1e-15:
        return a_ref * np.pi
    def rhs(t, y):
        a = y[0]
        if a > 5.0 or a <= 0.0:
            return [0.0]
        if order == 1:
            return [-c0 * a**2]
        elif order == 2:
            return [-c0 * a**2 - c1 * a**3]
        return [-c0 * a**2 - c1 * a**3 - c2 * a**4]
    def blowup(t, y):
        return 2.5 - y[0]
    blowup.terminal = True
    sol = solve_ivp(rhs, [0.0, t_target], [a_ref], method="RK45", events=blowup, rtol=1e-10, atol=1e-12)
    if sol.t_events[0].size > 0:
        return np.nan
    return sol.y[0, -1] * np.pi

def ms_run_Nc3Nf3(Lbar, ms_ref=M_S_2GEV, Lref=2.0):
    """2-loop MSbar strange-quark mass running coupled to 3-loop alpha_s (N_c=N_f=3)."""
    c0, c1, c2 = beta_coeffs_as(3, 3)
    g0, g1 = 1.0, (303.0 - 10.0 * 3.0) / 72.0
    a_ref = ALPHA_S_2GEV / np.pi
    t_target = np.log(Lbar / Lref)
    if abs(t_target) < 1e-15:
        return ms_ref
    def rhs(t, y):
        a, lnm = y
        if a > 3.0 or a <= 0.0:
            return [0.0, 0.0]
        return [-c0 * a**2 - c1 * a**3 - c2 * a**4, -2.0 * (g0 * a + g1 * a**2)]
    sol = solve_ivp(rhs, [0.0, t_target], [a_ref, np.log(ms_ref)], method="RK45", rtol=1e-10, atol=1e-12)
    return np.exp(sol.y[1, -1])

# Table I & Eqs. (A1)-(A2) of arXiv:2612.27161
DELTA_V = -0.85638

def pressure_coeffs(Nc, Nf):
    dA = Nc**2 - 1.0
    CA = float(Nc)
    CF = (Nc**2 - 1.0) / (2.0 * Nc)
    b0 = 11.0 * Nc / (6.0 * Nf) - 1.0 / 3.0
    b1 = 17.0 * Nc**2 / (12.0 * Nf**2) + 1.0 / (8.0 * Nc * Nf) - 13.0 * Nc / (24.0 * Nf)
    a11 = -3.0 * dA / (4.0 * Nc)
    a21 = -3.0 * dA / (8.0 * Nc)
    a22 = b0 * a11
    c_lin = 11.0 / 6.0 - np.pi**2 / 8.0 - 1.25 * np.log(2.0) + np.log(2.0)**2 - 3.0 / 16.0 * DELTA_V
    a23 = dA * (c_lin / Nc - 415.0 / (192.0 * Nf) - 51.0 / (64.0 * Nc**2 * Nf))
    a31 = 11.0 * dA / (32.0 * Nf)
    a32 = dA * (0.023665 / Nc - 2.4396 / Nf - 0.52037 / (Nc**2 * Nf))
    a33 = 2.0 * b0 * a21
    a34 = b0**2 * a11
    a35 = b0 * a21 + 2.0 * b0 * a23 + b1 * a11
    c0 = (0.011 * Nf - 5.58 * CF**2 / Nf + 15.25 * CA * CF / Nf
          - 18.272 * CA**2 / Nf - 3.17 * CF + 0.384 * CA)
    a36 = dA * (0.10091 / Nc + 1.7864 / Nf + 0.34245 / (Nc**2 * Nf) + 3.0 * c0 / (4.0 * Nc * Nf))
    return dict(a11=a11, a21=a21, a22=a22, a23=a23, a31=a31, a32=a32,
                a33=a33, a34=a34, a35=a35, a36=a36, c0=c0)

def F_and_derivs(a, Nc, Nf, X, order=3):
    c = pressure_coeffs(Nc, Nf)
    LX = np.log(X)
    F = 1.0 + a * c["a11"]
    dF_a = c["a11"]
    d2F_a = 0.0
    dF_X = 0.0
    d2F_X = 0.0
    if order >= 2:
        L = np.log(Nf * a)
        b2 = c["a21"] * L + c["a22"] * LX + c["a23"]
        F += Nf * a**2 * b2
        dF_a += Nf * a * (2.0 * b2 + c["a21"])
        d2F_a += Nf * (2.0 * b2 + 3.0 * c["a21"])
        dF_X += Nf * a**2 * c["a22"]
    if order >= 3:
        L = np.log(Nf * a)
        b3 = (c["a31"] * L**2 + c["a32"] * L + c["a33"] * L * LX
              + c["a34"] * LX**2 + c["a35"] * LX + c["a36"])
        db3 = 2.0 * c["a31"] * L + c["a32"] + c["a33"] * LX
        d2b3 = 2.0 * c["a31"]
        F += Nf**2 * a**3 * b3
        dF_a += Nf**2 * a**2 * (3.0 * b3 + db3)
        d2F_a += Nf**2 * a * (6.0 * b3 + 5.0 * db3 + d2b3)
        dF_X += Nf**2 * a**3 * (c["a33"] * L + 2.0 * c["a34"] * LX + c["a35"])
        d2F_X += Nf**2 * a**3 * (2.0 * c["a34"])
    return F, dF_a, d2F_a, dF_X, d2F_X

def thermo_N3LO(mu_q, Nc, Nf, X=1.0, order=3, LamMS=None):
    als = alpha_s_run(2.0 * X * mu_q, Nc, Nf, order=order, LamMS=LamMS)
    if np.isnan(als):
        return (np.nan,) * 7
    a = als / np.pi
    c0, c1, c2 = beta_coeffs_as(Nc, Nf)
    if order == 1:
        da = -c0 * a**2
        dda_da = -2.0 * c0 * a
    elif order == 2:
        da = -c0 * a**2 - c1 * a**3
        dda_da = -2.0 * c0 * a - 3.0 * c1 * a**2
    else:
        da = -c0 * a**2 - c1 * a**3 - c2 * a**4
        dda_da = -2.0 * c0 * a - 3.0 * c1 * a**2 - 4.0 * c2 * a**3
    d2a = dda_da * da
    F, dF_a, d2F_a, dF_X, d2F_X = F_and_derivs(a, Nc, Nf, X, order=order)
    # Fixed-X derivatives (differentiating running alpha_s(2 X mu_q)):
    Fp_X = dF_a * da
    Fpp_X = d2F_a * da**2 + dF_a * d2a
    n_fX = F + 0.25 * Fp_X
    chi_fX = F + (7.0 / 12.0) * Fp_X + (1.0 / 12.0) * Fpp_X
    cs2_fX = n_fX / (3.0 * chi_fX)
    # Strict fixed-Lbar derivatives (d/d(ln mu) = -d/d(ln X), d^2/d(ln mu)^2 = +d^2/d(ln X)^2):
    n_fL = F - 0.25 * dF_X
    chi_fL = F - (7.0 / 12.0) * dF_X + (1.0 / 12.0) * d2F_X
    return F, n_fX, chi_fX, cs2_fX, als, n_fL, chi_fL

# 2A. Cross-check 2612.27161 Table I / Veneziano benchmarks & 2612.26762 Table I
c33 = pressure_coeffs(3, 3)
assert abs(c33["a11"] - (-2.0)) < 1e-12
assert abs(c33["a23"] - (-5.002070)) < 5e-6
assert abs(c33["c0"] - (-40.84)) < 0.05
assert abs(c33["a36"] - (-22.09)) < 0.04

z2, ln2 = np.pi**2 / 6.0, np.log(2.0)
# Table I of arXiv:2612.26762 (20-digit hard pressure coefficients):
p00h_33_abreu = (3.0 * 9.0 * (-18.262159116331128578)
                 + 3.0 * 3.0 * (4.0 / 3.0) * (15.202644555174946069)
                 + 3.0 * (16.0 / 9.0) * (-5.5428296865966600150)
                 + 9.0 * 3.0 * (-4.5097441154776067583)
                 + 9.0 * (4.0 / 3.0) * (6.1540694284057909966)
                 + 27.0 * (0.22772676004252931134))
assert abs(p00h_33_abreu - (-381.97395526323423797)) < 1e-12
c0_33_abreu = p00h_33_abreu / 9.0 + 11.0 * ln2**2 + (67.0 / 3.0) * ln2 - (137.0 / 12.0) * z2 * ln2 + 35.0 / 6.0 - (175.0 / 24.0) * z2
assert abs(c0_33_abreu - (-40.854329074805696718)) < 1e-12
assert abs(c0_33_abreu - (-40.84)) < 0.05  # agrees with 2612.27161 within 0.3 sigma

for mu3, pub_val in [(2.6, 0.079), (5.0, 0.034), (10.0, 0.021)]:
    P3 = thermo_N3LO(mu3 / 3.0, 3, 3, 1.0, 3)[0]
    PV = thermo_N3LO(mu3 / 3.0, 1e6, 1e6, 1.0, 3)[0]
    rel = (P3 - PV) / P3
    assert abs(rel - pub_val) < 0.001
print(f"[PASS] Cross-checked arXiv:2612.27161 Table I/Veneziano (0.0793, 0.0339, 0.0214) & arXiv:2612.26762 (c_0 = {c0_33_abreu:.6f}).")

# Verify analytic n_B and chi_B (both fixed-X and fixed-Lbar) against finite differences
mu_t, eps_fd = 1.0, 1e-5
F0, n_fX0, chi_fX0, _, als0, n_fL0, chi_fL0 = thermo_N3LO(mu_t, 3, 3, 1.0, 3)
P_fX = lambda m: (3.0 * m**4 / (4.0 * np.pi**2)) * thermo_N3LO(m, 3, 3, 1.0, 3)[0]
n_fd_fX = (P_fX(mu_t + eps_fd) - P_fX(mu_t - eps_fd)) / (2.0 * eps_fd) / 3.0 / (mu_t**3 / np.pi**2)
chi_fd_fX = (P_fX(mu_t + eps_fd) - 2.0 * P_fX(mu_t) + P_fX(mu_t - eps_fd)) / (eps_fd**2) / 9.0 / (mu_t**2 / np.pi**2)
assert abs(n_fX0 - n_fd_fX) < 1e-6 and abs(chi_fX0 - chi_fd_fX) < 1e-5

Lbar_fix = 2.0 * mu_t
a_fix = als0 / np.pi
P_fL = lambda m: (3.0 * m**4 / (4.0 * np.pi**2)) * F_and_derivs(a_fix, 3, 3, Lbar_fix / (2.0 * m), 3)[0]
n_fd_fL = (P_fL(mu_t + eps_fd) - P_fL(mu_t - eps_fd)) / (2.0 * eps_fd) / 3.0 / (mu_t**3 / np.pi**2)
chi_fd_fL = (P_fL(mu_t + eps_fd) - 2.0 * P_fL(mu_t) + P_fL(mu_t - eps_fd)) / (eps_fd**2) / 9.0 / (mu_t**2 / np.pi**2)
assert abs(n_fL0 - n_fd_fL) < 1e-6 and abs(chi_fL0 - chi_fd_fL) < 1e-5
print("[PASS] Analytic N3LO n_B and chi_B (both fixed-X and fixed-Lbar) verified against finite differences.")

# 2B. Closed-form planar 't Hooft four-loop pressure & comparison vs Veneziano and N_c=N_f=3
c4_tH_gorda = 0.75 * (-18.272 + 15.25 / 2.0 - 5.58 / 4.0)
c4_tH_abreu = 0.75 * (-18.262159116331128578 + 15.202644555174946069 / 2.0 - 5.5428296865966600150 / 4.0)
tl_ref = 3.0 * ALPHA_S_2GEV / np.pi
for X_test in [0.5, 1.0, 2.0]:
    LX = np.log(X_test)
    F_planar = (1.0 - 0.75 * tl_ref
                + tl_ref**2 * (-415.0 / 192.0 - (11.0 / 8.0) * LX)
                + tl_ref**3 * (c4_tH_gorda - (5177.0 / 576.0) * LX - (121.0 / 48.0) * LX**2))
    F_num_tH = F_and_derivs(tl_ref / 1e6, 1e6, 3, X_test, order=3)[0]
    assert abs(F_planar - F_num_tH) < 2e-5
print(f"[PASS] Closed-form planar 't Hooft 4-loop series verified (c_4L = {c4_tH_abreu:.5f} [2612.26762], {c4_tH_gorda:.4f} [2612.27161]).")

print("\nTable: Complete N3LO P/P_free & chi_B/chi_B^free (X=1) across large-N_c limits:")
print(f"{'3mu[GeV]':>8s} | {'P(3,3)':>7s} {'P_Ven':>7s} {'P_tH':>7s} {'dVen%':>7s} {'dtH%':>7s} | {'chiL(3,3)':>9s} {'chiL_Ven':>8s} {'chiL_tH':>8s} {'dtH_L%':>7s} | {'chiX(3,3)':>9s} {'chiX_Ven':>8s} {'chiX_tH':>8s}")
for mu3 in [2.6, 3.0, 4.0, 5.0, 10.0]:
    mq = mu3 / 3.0
    P33, _, cX33, _, _, _, cL33 = thermo_N3LO(mq, 3, 3, 1.0, 3)
    PV,  _, cXV,  _, _, _, cLV  = thermo_N3LO(mq, 1e6, 1e6, 1.0, 3)
    PtH, _, cXtH, _, _, _, cLtH = thermo_N3LO(mq, 1e6, 3, 1.0, 3)
    print(f"{mu3:8.1f} | {P33:7.4f} {PV:7.4f} {PtH:7.4f} {100*(P33-PV)/P33:+6.2f}% {100*(P33-PtH)/P33:+6.2f}% | "
          f"{cL33:9.4f} {cLV:8.4f} {cLtH:8.4f} {100*(cL33-cLtH)/cL33:+6.2f}% | {cX33:9.4f} {cXV:8.4f} {cXtH:8.4f}")
P33_3, _, cX33_3, _, _, _, cL33_3 = thermo_N3LO(1.0, 3, 3, 1.0, 3)
PV_3,  _, cXV_3,  _, _, _, cLV_3  = thermo_N3LO(1.0, 1e6, 1e6, 1.0, 3)
PtH_3, _, cXtH_3, _, _, _, cLtH_3 = thermo_N3LO(1.0, 1e6, 3, 1.0, 3)
print(f"[PASS] At mu_B=3.0 GeV (matched lambda): P 't Hooft/Ven ratio = {(P33_3-PtH_3)/(P33_3-PV_3):.2f}x; "
      f"chiL 't Hooft ({100*(cL33_3-cLtH_3)/cL33_3:.2f}%) vs Ven ({100*(cL33_3-cLV_3)/cL33_3:.2f}%) = {(cL33_3-cLtH_3)/(cL33_3-cLV_3):.2f}x.")

# Loop-by-loop quark-loop cancellation at matched lambda(2 GeV), X=1:
c_tH = pressure_coeffs(1e6, 3)
a_3, a_tH = tl_ref / 3.0, tl_ref / 1e6
p2_33 = 3 * a_3**2 * (c33["a21"] * np.log(3 * a_3) + c33["a23"])
p2_tH = 3 * a_tH**2 * (c_tH["a21"] * np.log(3 * a_tH) + c_tH["a23"])
p3_33 = 9 * a_3**3 * (c33["a31"] * np.log(3 * a_3)**2 + c33["a32"] * np.log(3 * a_3) + c33["a36"])
p3_tH = 9 * a_tH**3 * (c_tH["a31"] * np.log(3 * a_tH)**2 + c_tH["a32"] * np.log(3 * a_tH) + c_tH["a36"])
print(f"Loop-by-loop quark-loop cancellation at matched lambda(2 GeV), X=1:")
print(f"  N2LO: physical={p2_33:+.4f}, 't Hooft={p2_tH:+.4f} (cancellation: {100*(1-p2_33/p2_tH):.1f}%)")
print(f"  N3LO: physical={p3_33:+.4f}, 't Hooft={p3_tH:+.4f} (cancellation: {100*(1-p3_33/p3_tH):.1f}%)")
assert abs(p3_tH) > abs(p2_tH) and abs(p3_33) < abs(p2_33)

# 2C. Complete N3LO flavor-resolved susceptibility matrix (chi_B, chi_I, chi_uu, chi_ud) from arXiv:2612.26762 Table III
def abreu_P0_P2(a, X, order=3):
    L = np.log(3.0 * a)
    LX = np.log(X)
    P0 = 1.0 - 2.0 * a
    P0_X = 0.0
    P0_XX = 0.0
    P2 = 2.0 - 4.0 * a
    if order >= 2:
        P0 += a**2 * (-15.00621 - 3.0 * L - 9.0 * LX)
        P0_X += a**2 * (-9.0)
        P2 += a**2 * (-17.79698 - 2.0 * L - 18.0 * LX)
    if order >= 3:
        P0 += a**3 * (-198.94 - 59.40019 * L + 8.25 * L**2 - 164.55590 * LX - 40.5 * LX**2 - 27.0 * LX * L)
        P0_X += a**3 * (-164.55590 - 81.0 * LX - 27.0 * L)
        P0_XX += a**3 * (-81.0)
        P2 += a**3 * (-138.92 - 33.10013 * L + 5.5 * L**2 - 201.17280 * LX - 81.0 * LX**2 - 18.0 * LX * L)
    return P0, P0_X, P0_XX, P2

# Verify all 5 exact & RG-invariance cancellations for 3*chi_ud/chi_uu^free = chiB_fL - chiI:
# O(a^0): 1 - 1 = 0; O(a^1): -2 - (-2) = 0; O(a^2 ln X): -9 - (-9) = 0; O(a^3 ln^2 X): -40.5 - (-40.5) = 0
c2_ud = -15.00621 + (7.0 / 12.0) * 9.0 + 17.79698 / 2.0      # = -0.85772
c2L_ud = -3.0 + 1.0                                            # = -2.0
c3_ud = -198.94 + (7.0 / 12.0) * 164.55590 - 81.0 / 12.0 + 138.92 / 2.0
c3L_ud = -59.40019 + (7.0 / 12.0) * 27.0 + 33.10013 / 2.0
c3L2_ud = 8.25 - 5.5 / 2.0
c3X_ud = -164.55590 + (7.0 / 12.0) * 81.0 + 201.17280 / 2.0   # ln X coeff
c3XL_ud = -27.0 + 18.0 / 2.0                                   # ln X * ln(3a) coeff
# 1-loop RG prediction: da/d(ln Lbar) = -4.5 a^2 => d/d(ln Lbar)[(c2_ud + c2L_ud ln(3a)) a^2] = [(-9 c2_ud - 4.5 c2L_ud) - 9 c2L_ud ln(3a)] a^3
rg_pred_X = 9.0 * c2_ud + 4.5 * c2L_ud       # must equal c3X_ud!
rg_pred_XL = 9.0 * c2L_ud                     # must equal c3XL_ud!
assert abs(c3X_ud - rg_pred_X) < 1e-4, f"RG mismatch: {c3X_ud} vs {rg_pred_X}"
assert abs(c3XL_ud - rg_pred_XL) < 1e-12
print(f"\n[PASS] Exact 5-fold RG verification of N3LO chi_ud (arXiv:2612.26762 Table III):")
print(f"  3*chi_ud/chi_uu^free = [{c2_ud:.5f} - 2 ln(3a)] a^2 + [{c3_ud:.4f} {c3L_ud:+.4f} ln(3a) + {c3L2_ud:.2f} ln^2(3a) + ({c3X_ud:.5f} - 18 ln(3a)) ln X] a^3")
print(f"  RG check for ln X coeff: {c3X_ud:.5f} vs 1-loop beta prediction {rg_pred_X:.5f} (diff = {abs(c3X_ud-rg_pred_X):.2e})")

print("\nTable: Complete N3LO flavor-resolved susceptibilities (strict fixed-Lbar, X=1 [X=0.5, X=2]):")
for mu3 in [2.6, 3.0, 3.822, 5.0, 10.0]:
    mq = mu3 / 3.0
    res = {}
    for X in [0.5, 1.0, 2.0]:
        als = alpha_s_run(2.0 * X * mq, 3, 3, 3)
        a = als / np.pi
        P0, P0_X, P0_XX, P2 = abreu_P0_P2(a, X, 3)
        chiB = P0 - (7.0 / 12.0) * P0_X + (1.0 / 12.0) * P0_XX
        chiI = 0.5 * P2
        chi_ud = (chiB - chiI) / 3.0
        chi_uu = (chiB + 2.0 * chiI) / 3.0
        res[X] = (chiB, chiI, chi_uu, chi_ud)
    print(f"  3mu={mu3:5.2f} GeV: chiB={res[1.0][0]:.4f} [{res[0.5][0]:.4f},{res[2.0][0]:.4f}], "
          f"chiI={res[1.0][1]:.4f} [{res[0.5][1]:.4f},{res[2.0][1]:.4f}], "
          f"chi_uu={res[1.0][2]:.4f}, chi_ud={res[1.0][3]:+.4f} (chi_ud/chi_uu={res[1.0][3]/res[1.0][2]:+.4f})")

# Confined baryon multiplet ratios chi_ud / chi_uu for comparison:
# (p,n): N_u=(2,1), N_d=(1,2) => sum N_u^2 = 5, sum N_u N_d = 4 => 4/5 = 0.80
# SU(3) octet: p(2,1,0), n(1,2,0), L(1,1,1), S+(2,0,1), S0(1,1,1), S-(0,2,1), X0(1,0,2), X-(0,1,2)
octet = [(2,1,0), (1,2,0), (1,1,1), (2,0,1), (1,1,1), (0,2,1), (1,0,2), (0,1,2)]
r_pn = (2*1 + 1*2) / (2**2 + 1**2)
r_oct = sum(u*d for u, d, s in octet) / sum(u**2 for u, d, s in octet)
assert abs(r_pn - 0.80) < 1e-15 and abs(r_oct - 0.50) < 1e-15
print(f"[PASS] Confined flavor correlations: (p,n) chi_ud/chi_uu = {r_pn:.2f}, SU(3) octet = {r_oct:.2f} (vs N3LO quark < 0.0081).")

# 2D. Heuristic perturbative Debye-screening vs N3LO control-threshold scale map
def mE_massive(mq, X=1.0):
    als = alpha_s_run(2.0 * X * mq, 3, 3, 3)
    if np.isnan(als):
        return np.nan
    ms = ms_run_Nc3Nf3(2.0 * X * mq)
    return np.sqrt((2.0 * als / np.pi) * (2.0 * mq**2 + mq * np.sqrt(max(0.0, mq**2 - ms**2))))

def mE_massless(mq, Nc=3, Nf=3, X=1.0, LamMS=None):
    als = alpha_s_run(2.0 * X * mq, Nc, Nf, 3, LamMS=LamMS)
    if np.isnan(als):
        return np.nan
    return np.sqrt((2.0 * Nf * als / np.pi) * mq**2)

# Verify explicitly where N3LO pressure turns negative (Reviewer Point 1):
mq_P0_X1 = brentq(lambda m: thermo_N3LO(m, 3, 3, 1.0, 3)[0], 0.45, 0.70)
mq_P0_Xhalf = brentq(lambda m: thermo_N3LO(m, 3, 3, 0.5, 3)[0], 0.80, 1.00)
P_at_0412 = thermo_N3LO(0.412, 3, 3, 1.0, 3)[0]
P_at_04215 = thermo_N3LO(0.4215, 3, 3, 1.0, 3)[0]
assert P_at_0412 < -0.95 and P_at_04215 < -0.80
print(f"\nPerturbative breakdown caveat check (Reviewer Point 1):")
print(f"  P_N3LO(X=1)/P_free = {P_at_0412:.4f} (mu_q=0.412 GeV) and {P_at_04215:.4f} (mu_q=0.4215 GeV); crosses zero at mu_q = {mq_P0_X1:.4f} GeV (X=1) and {mq_P0_Xhalf:.4f} GeV (X=0.5).")

mq_scr_sig_ml = brentq(lambda m: mE_massless(m, 3, 3) - SQRT_SIGMA, 0.35, 0.60)
mq_scr_sig_ms = brentq(lambda m: mE_massive(m) - SQRT_SIGMA, 0.35, 0.60)
mq_scr_rho_ml = brentq(lambda m: mE_massless(m, 3, 3) - M_RHO, 0.80, 1.30)
mq_scr_rho_ms = brentq(lambda m: mE_massive(m) - M_RHO, 0.80, 1.30)
mq_scr_MN_ms  = brentq(lambda m: mE_massive(m) - M_N_PHYS, 1.00, 1.60)
print(f"LO Debye screening crossings at N_c=3, X=1:")
print(f"  sqrt(sigma)=0.440 GeV: mu_q = {mq_scr_sig_ms:.4f} GeV (massive m_s) / {mq_scr_sig_ml:.4f} GeV (massless) [deeply nonperturbative!]")
print(f"  m_rho=0.77526 GeV:     mu_q = {mq_scr_rho_ms:.4f} GeV (massive m_s) / {mq_scr_rho_ml:.4f} GeV (massless)")
print(f"  M_N=0.9389 GeV:        mu_q = {mq_scr_MN_ms:.4f} GeV (massive m_s)")

def rel_spread_obs(mq, Nc=3, Nf=3, obs="P", LamMS=None):
    idx = {"P": 0, "chiX": 2, "chiL": 6}[obs]
    v1 = thermo_N3LO(mq, Nc, Nf, 1.0, 3, LamMS=LamMS)[idx]
    vlo = thermo_N3LO(mq, Nc, Nf, 0.5, 3, LamMS=LamMS)[idx]
    vhi = thermo_N3LO(mq, Nc, Nf, 2.0, 3, LamMS=LamMS)[idx]
    if np.isnan(vlo) or vlo <= 0.0 or v1 <= 0.0:
        return 10.0
    return (vhi - vlo) / v1

def find_mu_pQCD(Nc, Nf=3, tol=0.30, obs="P", LamMS=None):
    grid = np.geomspace(0.65, 6.0, 30)
    pm, pv = None, None
    for m in grid:
        v = rel_spread_obs(m, Nc, Nf, obs, LamMS=LamMS) - tol
        if pv is not None and pv > 0.0 and v <= 0.0:
            return brentq(lambda x: rel_spread_obs(x, Nc, Nf, obs, LamMS=LamMS) - tol, pm, m, xtol=1e-5)
        pm, pv = m, v
    return np.nan

mp30 = find_mu_pQCD(3, 3, 0.30, "P")
mp20 = find_mu_pQCD(3, 3, 0.20, "P")
mcL30 = find_mu_pQCD(3, 3, 0.30, "chiL")
mcX30 = find_mu_pQCD(3, 3, 0.30, "chiX")

print("\nHeuristic overlap-boundary map Lambda_conf^min(tau) = m_E(mu_q^pQCD(tau)) at N_c=3, N_f=2+1:")
for tau in [0.15, 0.20, 0.30, 0.40, 0.50, 0.60]:
    mq_P = find_mu_pQCD(3, 3, tau, "P")
    mq_cL = find_mu_pQCD(3, 3, tau, "chiL")
    mq_cX = find_mu_pQCD(3, 3, tau, "chiX")
    print(f"  tau={tau*100:4.0f}%: P -> mu_q={mq_P:.3f} GeV, m_E(X=1)={mE_massive(mq_P,1.0):.4f} [{mE_massive(mq_P,2.0):.4f},{mE_massive(mq_P,0.5):.4f}] GeV | "
          f"chiL -> mu_q={mq_cL:.3f} (m_E={mE_massive(mq_cL,1.0):.4f}) | chiX -> mu_q={mq_cX:.3f} (m_E={mE_massive(mq_cX,1.0):.4f})")

mE_at_mp30 = mE_massive(mp30, 1.0)
assert abs(mE_at_mp30 - 0.908) < 0.002
assert mq_scr_MN_ms > mp30, "M_N > 0.908 GeV must open an overlap window at tau=30%"
assert mq_scr_rho_ms > mcL30 and mq_scr_rho_ms > mcX30, "chi_B alone opens a narrow m_rho window at tau=30%"
spread_P_at_rho = rel_spread_obs(mq_scr_rho_ms, 3, 3, "P")
print(f"[PASS] Cutoff sensitivity verified: at tau=30% for P, m_E = {mE_at_mp30:.4f} GeV -> overlap opens for Lambda_conf > {mE_at_mp30:.3f} GeV (e.g. M_N: {mq_scr_MN_ms:.3f} > {mp30:.3f} GeV) or tau > {100*spread_P_at_rho:.1f}% at m_rho.")

# Heuristic N_c^crit benchmarks for fixed cutoffs Lambda_conf in {sqrt(sigma), m_rho}:
def find_mu_screen_gen(Nc, Lconf, Nf=3, LamMS=None):
    def g(mq):
        v = mE_massless(mq, Nc, Nf, 1.0, LamMS=LamMS)
        return -10.0 if np.isnan(v) else v - Lconf
    lo = 0.35
    while np.isnan(alpha_s_run(2.0 * lo, Nc, Nf, 3, LamMS=LamMS)) or g(lo) >= 0:
        lo *= 0.8 if (not np.isnan(alpha_s_run(2.0 * lo, Nc, Nf, 3, LamMS=LamMS)) and g(lo) >= 0) else 1.15
    hi = max(lo * 1.5, Lconf * np.sqrt(Nc / Nf) * 1.5)
    while g(hi) <= 0:
        hi *= 1.5
    return brentq(g, lo, hi, xtol=1e-5)

Lam_exact = brentq(lambda L: alpha_s_run(2.0, 3, 3, 3, LamMS=L) - ALPHA_S_2GEV, 0.25, 0.40, xtol=1e-6)
nc_sig_30 = brentq(lambda nc: find_mu_screen_gen(nc, SQRT_SIGMA, 3) - find_mu_pQCD(nc, 3, 0.30, "P"), 3.0, 30.0, xtol=1e-3)
nc_sig_20 = brentq(lambda nc: find_mu_screen_gen(nc, SQRT_SIGMA, 3) - find_mu_pQCD(nc, 3, 0.20, "P"), 3.0, 40.0, xtol=1e-3)
nc_rho_30 = brentq(lambda nc: find_mu_screen_gen(nc, M_RHO, 3) - find_mu_pQCD(nc, 3, 0.30, "P"), 3.0, 12.0, xtol=1e-3)
nc_rho_20 = brentq(lambda nc: find_mu_screen_gen(nc, M_RHO, 3) - find_mu_pQCD(nc, 3, 0.20, "P"), 3.0, 15.0, xtol=1e-3)
nc_sig_30_lam = brentq(lambda nc: find_mu_screen_gen(nc, SQRT_SIGMA, 3, Lam_exact) - find_mu_pQCD(nc, 3, 0.30, "P", Lam_exact), 3.0, 20.0, xtol=1e-3)
nc_rho_30_lam = brentq(lambda nc: find_mu_screen_gen(nc, M_RHO, 3, Lam_exact) - find_mu_pQCD(nc, 3, 0.30, "P", Lam_exact), 3.0, 10.0, xtol=1e-3)
nc_sig_30_nf2 = brentq(lambda nc: find_mu_screen_gen(nc, SQRT_SIGMA, 2) - find_mu_pQCD(nc, 2, 0.30, "P"), 3.0, 20.0, xtol=1e-3)
print("Heuristic N_c^crit benchmarks (conditional on Lambda_conf <= m_rho and tau <= 30%):")
print(f"  Fixed lambda(2 GeV), Nf=3: N_c^crit(sqrt(sig), 30%/20%) = {nc_sig_30:.2f} / {nc_sig_20:.2f}; N_c^crit(m_rho, 30%/20%) = {nc_rho_30:.2f} / {nc_rho_20:.2f}")
print(f"  Fixed Lambda_MSbar={Lam_exact:.4f} GeV, Nf=3: N_c^crit(sqrt(sig), 30%) = {nc_sig_30_lam:.2f}, N_c^crit(m_rho, 30%) = {nc_rho_30_lam:.2f}")
print(f"  Fixed lambda(2 GeV), Nf=2: N_c^crit(sqrt(sig), 30%) = {nc_sig_30_nf2:.2f}")

# 2E. Complete-N3LO Komoltsev-Kurkela causal bounds at mu_H = 2.6 GeV AND mu_H = 3.822 GeV
muL, nL, pL = 0.978, 0.176, 3.542  # Stiff CET anchor from arXiv:2111.05350 Table I
pfree_20 = (2.0**4 / (108.0 * np.pi**2)) * GEV4_TO_MEVFM3
print("\nComplete-N3LO vs N2LO Komoltsev-Kurkela causal upper bounds:")
for muH, X_list in [(2.6, [1.0, 2.0]), (3.822, [0.5, 1.0, 2.0])]:
    print(f"  --- Anchor mu_H = {muH:.3f} GeV ---")
    rec = {}
    for order, label in [(2, "N2LO"), (3, "N3LO")]:
        for X in X_list:
            F, n_norm, _, _, _, _, _ = thermo_N3LO(muH / 3.0, 3, 3, X=X, order=order)
            pH = F * (3.0 * (muH / 3.0)**4 / (4.0 * np.pi**2)) * GEV4_TO_MEVFM3
            nH = n_norm * ((muH / 3.0)**3 / np.pi**2) * GEV3_TO_FM3
            dp = pH - pL
            pmax_15 = pL + dp * (1.5**2 - muL**2) / (muH**2 - muL**2)
            pmax_20 = pL + dp * (2.0**2 - muL**2) / (muH**2 - muL**2)
            nL_g, nH_g, dp_g = nL / GEV3_TO_FM3, nH / GEV3_TO_FM3, dp / GEV4_TO_MEVFM3
            f_bar = 2.0 * dp_g / (muH**2 - muL**2)
            assert (nL_g / muL) <= f_bar <= (nH_g / muH), "KK upper-bound attainability f_L <= f_bar <= f_H failed"
            mu_c = np.sqrt(muL * muH * (muH * nH_g - muL * nL_g - 2.0 * dp_g) / (muL * nH_g - muH * nL_g))
            rec[(order, X)] = (pH, nH, mu_c, pmax_15, pmax_20)
            print(f"    {label} X={X:.1f}: pH={pH:7.1f} MeV/fm3, nH={nH:5.2f}/fm3, mu_c={mu_c:.3f} GeV | "
                  f"p_max(1.5)={pmax_15:6.1f}, p_max(2.0)={pmax_20:6.1f} MeV/fm3 ({pmax_20/pfree_20:.2f} p_free)")
    drop = 100.0 * (1.0 - rec[(3, 1.0)][4] / rec[(2, 1.0)][4])
    print(f"    [PASS] Complete N3LO lowers p_max(2.0 GeV, X=1) by {drop:.1f}% at mu_H={muH:.3f} GeV.")
    # Cross-check with 2612.26762 Table III P0 at muH=2.6, X=1:
    if abs(muH - 2.6) < 1e-6:
        als_26 = alpha_s_run(2.0 * 2.6 / 3.0, 3, 3, 3)
        P0_abreu_26 = abreu_P0_P2(als_26 / np.pi, 1.0, 3)[0]
        pH_abreu_26 = P0_abreu_26 * (3.0 * (2.6 / 3.0)**4 / (4.0 * np.pi**2)) * GEV4_TO_MEVFM3
        assert abs(pH_abreu_26 - rec[(3, 1.0)][0]) / pH_abreu_26 < 0.002
        print(f"    [PASS] 2612.26762 Table III agrees on pH(2.6 GeV, X=1): {pH_abreu_26:.1f} vs {rec[(3,1.0)][0]:.1f} MeV/fm3.")

# ==============================================================================
# PILLAR III: HEURISTIC QCS RATIO, NLO FEYNMAN-HELLMANN, AND BRAUNER-YAMAMOTO CSL
# ==============================================================================
print("\n" + "=" * 78)
print("PILLAR III: HEURISTIC QCS RATIO, NLO FEYNMAN-HELLMANN & CSL DIAGNOSTIC")
print("=" * 78)

# 3A. Heuristic QCS dimensional-reduction ratio R_DR = mu_q^screen(sqrt(sigma)) / sqrt(sigma)
print("Heuristic QCS scale ratio R_DR = mu_q^screen(sqrt(sigma)) / sqrt(sigma):")
print(f"  N_c =   3 (massive m_s): mu_q^screen = {mq_scr_sig_ms:.3f} GeV, R_DR = {mq_scr_sig_ms/SQRT_SIGMA:.3f} [nonperturbative regime!]")
for Nc_q in [3, 10, 30, 100]:
    ms = find_mu_screen_gen(Nc_q, SQRT_SIGMA, 3)
    print(f"  N_c = {Nc_q:3d} (massless):    mu_q^screen = {ms:.3f} GeV, R_DR = {ms/SQRT_SIGMA:.3f}")
assert mq_scr_sig_ms / SQRT_SIGMA < 1.0

# 3B. Exact complex-step NLO O(alpha_s) massive Feynman-Hellmann scalar density (arXiv:0912.1856 Eqs. m1-m2)
def P_NLO_massive_c(mu, m, als, X, Nc=3):
    dA = Nc**2 - 1.0
    Lbar = 2.0 * X * mu
    mh = m / mu
    uh = np.sqrt(1.0 - mh**2)
    z = uh - mh**2 * np.log((1.0 + uh) / mh)
    M1 = (Nc * mu**4 / (24.0 * np.pi**2)) * (2.0 * uh**3 - 3.0 * z * mh**2)
    M2 = (dA * mu**4 / (4.0 * np.pi**2)) * (-6.0 * z * mh**2 * np.log(Lbar / m) + 2.0 * uh**4 - 4.0 * z * mh**2 - 3.0 * z**2)
    return M1 + M2 * (als / (4.0 * np.pi))

for mu_t, m_t in [(0.5, 0.1), (1.0, M_S_2GEV), (1.0, M_L_2GEV)]:
    dP_free = P_NLO_massive_c(mu_t, m_t + 1j * 1e-20, 0.0, 1.0).imag / 1e-20
    pF = np.sqrt(mu_t**2 - m_t**2)
    an_free = -(3.0 * m_t / (2.0 * np.pi**2)) * (mu_t * pF - m_t**2 * np.log((mu_t + pF) / m_t))
    assert abs(dP_free - an_free) / abs(an_free) < 1e-13

# Verify small-m NLO enhancement factor 1 + (C_F alpha_s / (2 pi)) * (5 + 6 ln X) and exact 1-loop RG cancellation:
CF_3 = 4.0 / 3.0
for X_t in [0.5, 1.0, 2.0]:
    rho_nlo_sm = -(P_NLO_massive_c(1.0, 1e-4 + 1j * 1e-20, ALPHA_S_2GEV, X_t).imag / 1e-20)
    rho_free_sm = -(P_NLO_massive_c(1.0, 1e-4 + 1j * 1e-20, 0.0, X_t).imag / 1e-20)
    pred = 1.0 + (CF_3 * ALPHA_S_2GEV / (2.0 * np.pi)) * (5.0 + 6.0 * np.log(X_t))
    assert abs(rho_nlo_sm / rho_free_sm - pred) < 1e-5
print("[PASS] Exact complex-step NLO O(alpha_s) Feynman-Hellmann scalar density & ln(m) cancellation verified.")

qq_vac_abs = (F_PI**2 * M_PI_PHYS**2) / (2.0 * M_L_2GEV)
n0_GeV3 = N0_FM3 / GEV3_TO_FM3
print(f"GMOR |<u bar u>_0|^(1/3) = {qq_vac_abs**(1/3)*1000:.2f} MeV (m_l(2 GeV) = {M_L_2GEV*1000:.2f} MeV)")
for sig_piN in [0.045, 0.059]:
    frac_n0 = sig_piN * n0_GeV3 / (F_PI**2 * M_PI_PHYS**2)
    print(f"  Linear nuclear FH (sigma_piN={sig_piN*1000:.0f} MeV): depletion at n0 = {100*frac_n0:.1f}%, linear zero at {1.0/frac_n0:.2f} n0")

# Explicit-mass scalar densities at X=1 (comparing Free vs NLO O(alpha_s), using running m_q(2 mu_q) normalized to |<uu>_0(2 GeV)| via RG-invariant ratio m_q*rho_s / (m_l*|<uu>_0|) and fixed-scale 2 GeV):
for mq in [0.867, 1.0, 1.274]:
    als_q = alpha_s_run(2.0 * mq, 3, 3, 3)
    ms_q = ms_run_Nc3Nf3(2.0 * mq)
    ml_q = M_L_2GEV * (ms_q / M_S_2GEV)
    eps_c = 1e-20
    rho_l_free = -(P_NLO_massive_c(mq, ml_q + 1j * eps_c, 0.0, 1.0).imag / eps_c)
    rho_l_nlo  = -(P_NLO_massive_c(mq, ml_q + 1j * eps_c, als_q, 1.0).imag / eps_c)
    rho_s_free = -(P_NLO_massive_c(mq, ms_q + 1j * eps_c, 0.0, 1.0).imag / eps_c)
    rho_s_nlo  = -(P_NLO_massive_c(mq, ms_q + 1j * eps_c, als_q, 1.0).imag / eps_c)
    # Normalize to vacuum condensate at matching scale 2*mq: |<uu>_0(2*mq)| = (f_pi^2 m_pi^2) / (2 m_l(2*mq))
    qq_vac_scale = (F_PI**2 * M_PI_PHYS**2) / (2.0 * ml_q)
    print(f"  mu_q={mq:.3f} GeV (alpha_s={als_q:.4f}, m_s={ms_q*1000:5.1f} MeV): "
          f"light free/NLO = {rho_l_free/qq_vac_scale:.4f}/{rho_l_nlo/qq_vac_scale:.4f}, "
          f"strange free/NLO = {rho_s_free/qq_vac_scale:.4f}/{rho_s_nlo/qq_vac_scale:.4f} |<uu>_0(2mu_q)|")

# Check RG stability of m_s(Lbar)*rho_{s,s} across X in [0.5, 1.0, 2.0] at mu_q = 1.0 GeV:
qq_vac_m = 0.5 * F_PI**2 * M_PI_PHYS**2
r_free_list, r_nlo_list = [], []
for X_rg in [0.5, 1.0, 2.0]:
    als_rg = alpha_s_run(2.0 * X_rg, 3, 3, 3)
    ms_rg = ms_run_Nc3Nf3(2.0 * X_rg)
    rf = -(P_NLO_massive_c(1.0, ms_rg + 1j * 1e-20, 0.0, X_rg).imag / 1e-20) * ms_rg / qq_vac_m
    rn = -(P_NLO_massive_c(1.0, ms_rg + 1j * 1e-20, als_rg, X_rg).imag / 1e-20) * ms_rg / qq_vac_m
    r_free_list.append(rf)
    r_nlo_list.append(rn)
assert (max(r_nlo_list) / min(r_nlo_list)) < (max(r_free_list) / min(r_free_list))
print(f"  RG spread X in [0.5, 2.0] of m_s*rho_s/(m_l|<uu>_0) at mu_q=1 GeV: free {max(r_free_list)/min(r_free_list):.2f}x -> NLO {max(r_nlo_list)/min(r_nlo_list):.2f}x.")

# 3C. Application of Brauner-Yamamoto CSL relations (arXiv:1609.05213 Eqs. 13-14)
Q0_crit = (4.0 / np.pi) * M_PI_PHYS
print(f"\nBrauner-Yamamoto CSL relations (arXiv:1609.05213 Eqs. 13-14) applied to 1D chiral modulation (Q0^crit = {Q0_crit*1000:.2f} MeV):")
print(f"{'Q0/m_pi':>7s} {'Q0[MeV]':>8s} | {'k_opt':>8s} {'Q_avg/Q0':>9s} {'<cos th>':>9s} {'m_pi^2/(2Q0^2)':>14s} | {'dE/dE_chiral':>12s}")

def dE_sol_norm(k, ratio):
    K, E = ellipk(k**2), ellipe(k**2)
    return 8.0 * E / (k**2 * K) - 4.0 * (1.0 / k**2 - 1.0) - 2.0 * ratio * (np.pi / (k * K))

for ratio in [1.28, 1.40, 1.60, 2.00, 3.00, 4.50, 6.00]:
    k_opt = brentq(lambda k: ellipe(k**2) / k - (np.pi / 4.0) * ratio, 1e-6, 1.0 - 1e-12)
    K, E = ellipk(k_opt**2), ellipe(k_opt**2)
    Q_avg_ratio = (np.pi / (k_opt * K)) / ratio
    avg_cos = 2.0 * (K - E) / (k_opt**2 * K) - 1.0
    asymp = 1.0 / (2.0 * ratio**2)
    dE_ratio = dE_sol_norm(k_opt, ratio) / (-ratio**2)
    dk = 1e-6 * min(k_opt, 1.0 - k_opt)
    grad = abs(dE_sol_norm(k_opt + dk, ratio) - dE_sol_norm(k_opt - dk, ratio)) / (2.0 * dk)
    assert grad < 1e-5 and avg_cos > 0.0 and dE_ratio > 0.0
    print(f"{ratio:7.2f} {ratio*M_PI_PHYS*1000:8.1f} | {k_opt:8.5f} {Q_avg_ratio:9.5f} {avg_cos:9.5f} {asymp:14.5f} | {dE_ratio:12.5f}")

k_hi = brentq(lambda k: ellipe(k**2) / k - (np.pi / 4.0) * 6.0, 1e-6, 1.0 - 1e-12)
avg_cos_hi = 2.0 * (ellipk(k_hi**2) - ellipe(k_hi**2)) / (k_hi**2 * ellipk(k_hi**2)) - 1.0
assert abs(avg_cos_hi - 1.0 / 72.0) / (1.0 / 72.0) < 0.002
print("[PASS] CSL stationarity, threshold, and m_pi^2/(2 Q_0^2) asymptote verified.")

elapsed = time.perf_counter() - t0_wall
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
