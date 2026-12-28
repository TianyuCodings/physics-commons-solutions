#!/usr/bin/env python3
"""
Verification script for PC-000113:
  Physical mechanism and observational tests of primordial inflation.

Self-contained verification using ONLY Python 3 stdlib + numpy + scipy (no network).
Reproduces every analytical identity, ODE integration, kink-free C^1/C^infty Bogoliubov
calibration, Mukhanov-Sasaki validation, dual-regime PGW-BBN ceiling, canonical scalar
dark-radiation bound, Roest p-universality global supremum, continuously refined 9-family
global (n_s, r) scan, and multi-probe (alpha_s, EFT, PNG, isocurvature, alternatives)
discriminator reported in SOLUTION.md.
"""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gammaln, digamma
from scipy.stats import norm

t_start = time.time()

# ==============================================================================
# 1. Exact Physical Constants (CODATA / PDG 2026) & Variational Kernel Functions
# ==============================================================================
M_PL_GEV = 2.4353637e18             # Reduced Planck mass (8 pi G_N)^{-1/2} [GeV]
T0_K = 2.7255                       # Present CMB temperature [K]
KB_GEV_PER_K = 8.617333262e-14      # Boltzmann constant [GeV/K]
T0_GEV = T0_K * KB_GEV_PER_K        # 2.348654e-13 GeV
HBAR_C_GEV_M = 1.973269804e-16      # hbar * c [GeV * m]
MPC_M = 3.08567758149e22            # 1 Mpc [m]
C_LIGHT = 2.99792458e8              # Speed of light [m/s]
K_PIVOT_MPC = 0.05                  # CMB pivot scale [Mpc^{-1}]
K_PIVOT_GEV = K_PIVOT_MPC * (HBAR_C_GEV_M / MPC_M)
LN_A0T0_OVER_K = np.log(T0_GEV / K_PIVOT_GEV)  # 61.861281
A_S_FID = 2.137e-9                  # ln(10^10 A_s) = 3.062 (P-ACT-LB2, 2503.14452)
RHO_GAMMA0_GEV4 = (np.pi**2 / 15.0) * T0_GEV**4
G_STAR_S0 = 43.0 / 11.0             # Present SM entropy dof
T_BBN_GEV = 4.0e-3                  # 4 MeV standard BBN floor
G_STAR_BBN = 10.75                  # Relativistic dof at T_BBN
G_STAR_HIGH = 106.75                # High-T SM relativistic dof
N_EFF_SM = 3.044                    # Standard Model N_eff
C_EULER = np.euler_gamma + np.log(2.0) - 2.0  # -0.7296371545...
C_PREF = (7.0 * np.pi**4 / 30.0) * (4.0 / 11.0)**(4.0 / 3.0)


def C_tilde(w):
    """Exact Bessel transfer coefficient normalized to C_tilde(1/3) = 1."""
    beta = 2.0 / (1.0 + 3.0 * w)
    lnC = 2.0 * beta * np.log(2.0 / beta) + 2.0 * gammaln(beta + 0.5) - np.log(np.pi)
    return np.exp(lnC)


def g_w(w):
    """Variational kernel g(w) = C_tilde(w) * (1+3w) / (2*(3w-1)) for w > 1/3."""
    if w > 1e5:
        return 0.5
    return C_tilde(w) * (1.0 + 3.0 * w) / (2.0 * (3.0 * w - 1.0))


def gamma_w(w):
    """Exact horizon-scaling exponent gamma(w) = (1+3w)/(2*(3w-1)) for w > 1/3."""
    if w > 1e5:
        return 0.5
    return (1.0 + 3.0 * w) / (2.0 * (3.0 * w - 1.0))


def d_lng_dbeta(beta):
    """Exact logarithmic derivative d(ln g)/d(beta) for beta = 2/(1+3w) in (0, 1)."""
    return 2.0 * (digamma(beta + 0.5) - np.log(beta)) + (1.0 / (1.0 - beta) - 2.0 + 2.0 * np.log(2.0))


def one_sided_95_upper(mean, sig, floor=0.0):
    """Bayesian 95% CL upper bound for x >= floor under Gaussian likelihood N(mean, sig^2)."""
    p0 = norm.cdf((floor - mean) / sig)
    return mean + sig * norm.ppf(p0 + 0.95 * (1.0 - p0))


def N_max_GW_sharp(ln_Hs_He, ln_Hs_Hb, dNeff_max, w_max=1.0, kappa_UV=1.0, dN_reh_est=5.0):
    """Sharpened Variational PGW-Reheating Ceiling (Theorem 1)."""
    fcorr = 1.0 - np.exp(-4.0 * max(dN_reh_est, 0.2))
    return (LN_A0T0_OVER_K
            + 0.5 * ln_Hs_He
            + 0.5 * ln_Hs_Hb
            + 0.25 * np.log(C_PREF * dNeff_max / (g_w(w_max) * kappa_UV * fcorr)))


def N_inst_exact(H_star_GeV, rho_end_GeV4, g_rh=G_STAR_HIGH, gs_rh=G_STAR_HIGH):
    """Instantaneous-reheating pivot e-fold number (Delta N_reh = 0)."""
    return (np.log(H_star_GeV / K_PIVOT_GEV)
            + 0.25 * np.log(RHO_GAMMA0_GEV4 / rho_end_GeV4)
            + 0.25 * np.log((g_rh / 2.0) * (G_STAR_S0 / gs_rh)**(4.0 / 3.0)))


def N_max_BBN_exact(H_star_GeV, rho_end_GeV4, w_max=1.0):
    """BBN-floor upper bound on N_*(k_*) for T_rh >= 4 MeV and w <= w_max."""
    rho_bbn = (np.pi**2 / 30.0) * G_STAR_BBN * T_BBN_GEV**4
    coeff = (3.0 * w_max - 1.0) / (12.0 * (1.0 + w_max)) if w_max < 1e5 else 0.25
    dN_bbn = coeff * np.log(rho_end_GeV4 / rho_bbn)
    return N_inst_exact(H_star_GeV, rho_end_GeV4, g_rh=G_STAR_BBN, gs_rh=G_STAR_BBN) + dN_bbn


def N_min_BBN_md(H_star_GeV, rho_end_GeV4):
    """Minimum N_*(k_*) for matter-like reheating (w = 0) down to T_rh = T_BBN = 4 MeV."""
    rho_bbn = (np.pi**2 / 30.0) * G_STAR_BBN * T_BBN_GEV**4
    dN_md = -(1.0 / 12.0) * np.log(rho_end_GeV4 / rho_bbn)
    return N_inst_exact(H_star_GeV, rho_end_GeV4, g_rh=G_STAR_BBN, gs_rh=G_STAR_BBN) + dN_md


print("=" * 100)
print("SECTION 1: ANALYTICAL IDENTITIES, MONOTONICITY, CANCELLATION, ENTROPY BOUND & CROSSOVER SCALES")
print("=" * 100)

# 1A. Verify exact special values and strict monotonicity of g(w)
assert abs(C_tilde(0.0) - 9.0 / 16.0) < 1e-13
assert abs(C_tilde(1.0 / 3.0) - 1.0) < 1e-13
assert abs(C_tilde(1.0) - 4.0 / np.pi) < 1e-13
assert abs(g_w(1.0) - 4.0 / np.pi) < 1e-13
assert abs(g_w(1e5) - 0.5) < 1e-4
betas = np.linspace(1e-4, 1.0 - 1e-4, 20000)
d_vals = d_lng_dbeta(betas)
min_d_causal = np.min(d_lng_dbeta(np.linspace(0.5, 1.0 - 1e-4, 10000)))
min_d_all = np.min(d_vals)
assert min_d_causal > 2.0 * np.log(2.0) - 1e-9
assert min_d_all > 2.0 * np.log(2.0) - 1.0 - 1e-9
acausal_relax_dS = 0.25 * np.log((4.0 / np.pi) / 0.5)
print(f"ln(a_0 T_0 / k_*) = {LN_A0T0_OVER_K:.6f}")
print(f"C_tilde(0) = {C_tilde(0.0):.6f} (9/16), C_tilde(1/3) = {C_tilde(1/3):.6f}, C_tilde(1) = g(1) = {g_w(1.0):.6f} (4/pi)")
print(f"g(w->inf) = 0.500000; de Sitter acausal relaxation (w_max: 1 -> inf) = +{acausal_relax_dS:.6f} e-folds")
print(f"min d(ln g)/d(beta) on [1/2, 1) = {min_d_causal:.6f} > 2 ln(2) = {2*np.log(2):.6f}")
print(f"min d(ln g)/d(beta) on (0, 1)   = {min_d_all:.6f} > 2 ln(2) - 1 = {2*np.log(2)-1:.6f}")

# 1B. Verify exact cancellation of (g_*, g_{*s}, g_{*s,0}, S_late, r, H_*, A_s, M_Pl, T_rh)
N_cancel_vals = []
for r_test in [1e-10, 1e-5, 3e-3, 0.036]:
    for g_test, gs_test, S_late in [(10.75, 10.75, 1.0), (106.75, 106.75, 1.0), (228.75, 228.75, 1e6), (1000.0, 900.0, 1e12)]:
        H_test = np.sqrt(0.5 * np.pi**2 * A_S_FID * r_test) * M_PL_GEV
        rho_e = 3.0 * M_PL_GEV**2 * H_test**2
        N_i = N_inst_exact(H_test, rho_e, g_test, gs_test) - (1.0 / 3.0) * np.log(S_late)
        rhs_factor = (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0) * 0.1677
        lhs_pref = (g_w(1.0) / 24.0) * (2.0 * H_test**2 / (np.pi**2 * M_PL_GEV**2)) * (g_test / 2.0) * (G_STAR_S0 / gs_test)**(4.0 / 3.0) * (S_late**(-4.0 / 3.0))
        dN_gw = 0.25 * np.log(rhs_factor / lhs_pref)
        N_tot = N_i + dN_gw
        N_cancel_vals.append(N_tot)
N_thm_ref = N_max_GW_sharp(0.0, 0.0, 0.1677, 1.0, 1.0, 100.0)
max_cancel_err = max(abs(v - N_thm_ref) for v in N_cancel_vals)
assert max_cancel_err < 1e-12
print(f"Exact cancellation test across 16 (r, g_*, g_*s, S_late in [1, 1e12]) combos: max |N_tot - N_thm| = {max_cancel_err:.2e}")

# 1C. Verify exact finite-Y(0) late-entropy monotonicity: dN_max / d(ln S_late) = -(1/3)*eta_I/(1+eta_I) < 0
# Test in de Sitter (H=1 => I(Y0) = 1 - 1/Y0 => Y0*I(Y0) = Y0 - 1 = C * S_late^{4/3})
C_demo = 5.0
def N_shift_of_lnS(lnS):
    Y0 = 1.0 + C_demo * np.exp((4.0 / 3.0) * lnS)
    return 0.25 * np.log(Y0) - (1.0 / 3.0) * lnS
lnS0 = 0.7
hS = 1e-6
dN_dlnS_num = (N_shift_of_lnS(lnS0 + hS) - N_shift_of_lnS(lnS0 - hS)) / (2.0 * hS)
Y0_ref = 1.0 + C_demo * np.exp((4.0 / 3.0) * lnS0)
eta_I_ref = (1.0 / Y0_ref) / (1.0 - 1.0 / Y0_ref)
dN_dlnS_ana = -(1.0 / 3.0) * eta_I_ref / (1.0 + eta_I_ref)
assert abs(dN_dlnS_num - dN_dlnS_ana) < 1e-10 and dN_dlnS_ana < 0.0
print(f"Late-entropy strict tightening test (Y0={Y0_ref:.3f}): num dN_max/d(ln S_late) = {dN_dlnS_num:.8f}, exact -(1/3)*eta_I/(1+eta_I) = {dN_dlnS_ana:.8f} (< 0)")

# 1D. Exact Bayesian 95% CL upper bounds on Delta N_eff >= 0 and dual-regime crossover (H_crit, r_crit)
neff_specs = [
    ("CMB-SPA (2506.20707)",       2.82, 0.12),
    ("P-ACT-LB + BBN (2503.14454)",2.89, 0.11),
    ("P-ACT-LB (2503.14454)",      2.86, 0.13),
    ("P-ACT-LB2 (2503.14454)",     2.92, 0.12),
    ("Planck 2018 + BAO",          2.99, 0.17),
    ("CMB-S4 / SO+ forecast",      3.044, 0.03),
]
DNEFF_MAP = {}
print("\nExact 95% CL Delta N_eff bounds and PGW-BBN crossover scales (H_* = H_end = H_bar):")
for label, m, s in neff_specs:
    u95 = one_sided_95_upper(m - N_EFF_SM, s, 0.0)
    DNEFF_MAP[label] = u95
    N0 = N_max_GW_sharp(0.0, 0.0, u95, 1.0, 1.0, 50.0)
    lnHc = brentq(lambda lH: N_max_BBN_exact(np.exp(lH), 3.0 * M_PL_GEV**2 * np.exp(2.0 * lH), 1.0) - N0,
                  np.log(1e4), np.log(1e16))
    Hc = np.exp(lnHc)
    rc = 2.0 * Hc**2 / (np.pi**2 * A_S_FID * M_PL_GEV**2)
    print(f"  {label:28s}: N_eff={m:.3f}+/-{s:.2f} => dNeff<{u95:.4f} | N_GW0={N0:.3f} | H_crit={Hc:.3e} GeV | r_crit={rc:.3e}")

DNEFF_SPA = DNEFF_MAP["CMB-SPA (2506.20707)"]
DNEFF_ACT_BBN = DNEFF_MAP["P-ACT-LB + BBN (2503.14454)"]
DNEFF_LB2 = DNEFF_MAP["P-ACT-LB2 (2503.14454)"]
DNEFF_PLK = DNEFF_MAP["Planck 2018 + BAO"]
DNEFF_S4 = DNEFF_MAP["CMB-S4 / SO+ forecast"]

# ==============================================================================
# 2. Variational Theorem Stress Test (WKB + Kink-Free C^1/C^infty Bogoliubov ODE)
# ==============================================================================
print("\n" + "=" * 100)
print("SECTION 2: VARIATIONAL STRESS TEST (9 WKB HISTORIES), KINK-FREE C^1/C^infty BOGOLIUBOV & SCALAR DR")
print("=" * 100)


def solve_staro_bg():
    s = np.sqrt(2.0 / 3.0)
    dlnV = lambda p: 2.0 * s * np.exp(-s * p) / (1.0 - np.exp(-s * p))
    def rhs(N, y):
        p, dp, lh = y; e = 0.5 * dp**2
        return [dp, -(3.0 - e) * (dp + dlnV(p)), -e]
    def ev(N, y): return 0.5 * y[1]**2 - 1.0
    ev.terminal = True; ev.direction = 1
    p0 = 6.0; dp0 = -dlnV(p0)
    lh0 = 0.5 * (2.0 * np.log(1.0 - np.exp(-s * p0)) - np.log(3.0 - 0.5 * dp0**2))
    sol = solve_ivp(rhs, [0.0, 120.0], [p0, dp0, lh0], events=ev, method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)
    N_end = sol.t_events[0][0]; lh_end = sol.y_events[0][0][2]
    p_end, dp_end, _ = sol.y_events[0][0]
    ddp_end = -(3.0 - 1.0) * (dp_end + dlnV(p_end))
    deps_end = dp_end * ddp_end  # exact eps'(0^-) for C^1 matching
    def bg(N):
        p, dp, lh = sol.sol(N + N_end)
        return np.exp(lh - lh_end), 0.5 * dp**2
    Ns = np.linspace(-65.0, 0.0, 3000)
    Hs = np.array([bg(n)[0] for n in Ns])
    epss = np.array([bg(n)[1] for n in Ns])
    us = np.exp(Ns) * Hs
    return bg, us, Hs, epss, deps_end


bg_st, us_st, Hs_st, epss_st, DEPS_END_ST = solve_staro_bg()
H60_st = bg_st(-60.0)[0]
Hbar_st = np.sqrt(np.trapezoid(Hs_st**2, us_st) / (us_st[-1] - us_st[0]))
SIG_C1_MATCH = 2.0 / DEPS_END_ST  # matches w'(0^+) = w'(0^-) = (2/3)*eps'(0^-)

# Exact Starobinsky canonical scalar dark radiation vs PGW ratio during c_s^2=1 kination (Eroncel+ 2501.17226)
I_ten_st = (1.0 / (3.0 * np.pi**3)) * np.trapezoid(Hs_st**2, us_st)
I_sca_st = (1.0 / (2.0 * np.pi**3)) * np.trapezoid((Hs_st**2) / epss_st, us_st)
RATIO_SCA_TO_TEN_ST = I_sca_st / I_ten_st
DN_SCALAR_DR_ST = 0.25 * np.log(1.0 + RATIO_SCA_TO_TEN_ST)
print(f"Starobinsky Hubble ratios: H(-60)/H_end={H60_st:.5f} (ln={np.log(H60_st):.5f}), "
      f"H_bar/H_end={Hbar_st:.5f}, 0.5*ln(H*/He)+0.5*ln(H*/Hb)={0.5*np.log(H60_st)+0.5*np.log(H60_st/Hbar_st):.5f}")
print(f"Starobinsky C^1 matching: eps'(0^-) = {DEPS_END_ST:.5f} => sigma_match = {SIG_C1_MATCH:.5f}")
print(f"Starobinsky canonical c_s^2=1 scalar DR (2501.17226): Omega_dphi/Omega_GW = {RATIO_SCA_TO_TEN_ST:.2f} => extra tightening -{DN_SCALAR_DR_ST:.3f} e-folds")


def eval_wkb_and_bogoliubov(name, w_func, N_rh, bps=(), run_exact=False):
    pts = sorted(set([0.0, N_rh] + [b for b in bps if 0.0 < b < N_rh]))
    grids, lnH_segs, w_segs = [], [], []
    cur = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        g = np.linspace(a, b, 2001)
        mids = 0.5 * (g[:-1] + g[1:])
        ws = np.array([w_func(m) for m in mids])
        lh = np.zeros_like(g); lh[0] = cur
        lh[1:] = cur + np.cumsum(-1.5 * (1.0 + ws) * np.diff(g))
        cur = lh[-1]
        grids.append(g); lnH_segs.append(lh); w_segs.append(ws)
    grid = np.concatenate([g[:-1] for g in grids[:-1]] + [grids[-1]])
    lnH_all = np.concatenate([l[:-1] for l in lnH_segs[:-1]] + [lnH_segs[-1]])
    lnH_rh = lnH_all[-1]
    dN_reh = 0.25 * (-2.0 * lnH_rh - 4.0 * N_rh)

    # Exact WKB-Bessel integral
    I_wkb = 0.0
    for g, lh, ws in zip(grids, lnH_segs, w_segs):
        dN = np.diff(g)
        N_m = 0.5 * (g[:-1] + g[1:])
        lh_m = 0.5 * (lh[:-1] + lh[1:])
        Y_m = np.exp(2.0 * (lh_m - lnH_rh) + 4.0 * (N_m - N_rh))
        k_m = np.exp(N_m + lh_m)
        Hk_m = np.interp(k_m, us_st, Hs_st)
        mask = ws > -1.0 / 3.0 + 1e-6
        if np.any(mask):
            Ct_m = np.array([C_tilde(w) for w in ws[mask]])
            I_wkb += np.sum(Ct_m * (Hk_m[mask]**2) * Y_m[mask] * 0.5 * (1.0 + 3.0 * ws[mask]) * dN[mask])
    Om_wkb = (1.0 / (12.0 * np.pi**2)) * I_wkb

    u_lo = np.exp(-4.0 * dN_reh)
    m = us_st >= u_lo
    int_H2 = np.trapezoid(np.concatenate([[np.interp(u_lo, us_st, Hs_st)], Hs_st[m]])**2,
                          np.concatenate([[u_lo], us_st[m]]))
    Om_sharp = (g_w(1.0) / (12.0 * np.pi**2)) * np.exp(4.0 * dN_reh) * int_H2
    r_wkb = Om_wkb / Om_sharp
    assert r_wkb >= 0.9999, f"Variational WKB bound violated for {name}: {r_wkb}"

    if not run_exact:
        print(f"  [WKB]   {name:34s} | dN={dN_reh:.3f} | WKB/VarSharp={r_wkb:7.4f}")
        return r_wkb, None

    def bg_at(N):
        if N < 0.0: return bg_st(N)
        if N <= N_rh: return np.exp(np.interp(N, grid, lnH_all)), 1.5 * (1.0 + w_func(N))
        return np.exp(lnH_rh - 2.0 * (N - N_rh)), 2.0

    aH_end_post = np.exp(N_rh + lnH_rh)
    ks = np.geomspace(max(aH_end_post * 0.4, 1e-4), 8.0, 40)
    b2s = []
    for k in ks:
        N_ini = min(-1.5, np.log(k) - 3.8)
        H0, e0 = bg_at(N_ini); aH0 = np.exp(N_ini) * H0
        while k / aH0 < 30.0 and N_ini > -60.0:
            N_ini -= 0.8; H0, e0 = bg_at(N_ini); aH0 = np.exp(N_ini) * H0
        a0 = np.exp(N_ini); om0 = np.sqrt(k**2 - (2.0 - e0) * aH0**2)
        v0 = 1.0 / np.sqrt(2.0 * om0) + 0j
        dlom = -(2.0 - e0) * (1.0 - e0) * (aH0**2) / (om0**2)
        dv0 = (-1j * om0 / aH0 - 0.5 * dlom) * v0
        h0 = v0 / a0; dh0 = dv0 / a0 - h0
        N_rd = max(N_rh + 0.4, 2.0 * N_rh + lnH_rh - np.log(k / 30.0))
        def rhs(N, st):
            H, e = bg_at(N); aH = np.exp(N) * H; c = (k / aH)**2
            hr, hi, dhr, dhi = st
            return [dhr, dhi, -(3.0 - e) * dhr - c * hr, -(3.0 - e) * dhi - c * hi]
        def stop_ev(N, st):
            if N < 1.5: return 1.0
            H, _ = bg_at(N)
            eff_aH = max(np.exp(N) * H, aH_end_post if N < N_rh else 0.0)
            return 60.0 - k / eff_aH
        stop_ev.terminal = True; stop_ev.direction = -1
        solm = solve_ivp(rhs, [N_ini, N_rd], [h0.real, h0.imag, dh0.real, dh0.imag],
                         method='DOP853', rtol=1e-8, atol=1e-10, events=stop_ev)
        y = solm.y[:, -1]; Nf = solm.t[-1]
        Hf, ef = bg_at(Nf); af = np.exp(Nf); aHf = af * Hf
        hf = y[0] + 1j * y[1]; dhf = y[2] + 1j * y[3]
        vf = af * hf; vtau = aHf * af * (dhf + hf)
        omf = np.sqrt(max(k**2 - (2.0 - ef) * aHf**2, 1e-30))
        b2s.append(max((abs(vtau)**2 + omf**2 * abs(vf)**2) / (2.0 * omf) - 0.5, 0.0))
    b2s = np.array(b2s)
    Om_ex = (np.exp(4.0 * dN_reh) / (3.0 * np.pi**2)) * np.trapezoid((ks**4) * b2s, np.log(ks))
    r_ex = Om_ex / Om_sharp
    uv_vals = [ks[np.argmin(abs(ks - kv))]**4 * b2s[np.argmin(abs(ks - kv))] for kv in [0.5, 1.0, 2.0, 4.0, 8.0]]
    assert uv_vals[-1] < 1e-3 * uv_vals[0], f"UV tail did not decay rapidly for {name}: {uv_vals}"
    assert r_ex > 2.0, f"Exact kink-free Bogoliubov ratio unexpectedly low for {name}: {r_ex}"
    print(f"  [C1-EX] {name:34s} | dN={dN_reh:.3f} | WKB/VS={r_wkb:6.4f} | Ex/VS={r_ex:6.4f} | Ex/WKB={Om_ex/Om_wkb:6.4f} | UV(0.5->8)={uv_vals[0]:.2e}->{uv_vals[-1]:.2e}")
    return r_wkb, r_ex


# 9 diverse WKB histories
wkb_tests = [
    ("Pure kination w=1",              lambda N: 1.0, 4.0, []),
    ("Constant stiff w=0.8",           lambda N: 0.8, 5.714286, []),
    ("Constant stiff w=0.6",           lambda N: 0.6, 10.0, []),
    ("Constant stiff w=0.45",          lambda N: 0.45, 22.85714, []),
    ("MD(1.5) -> Kination(4.75)",      lambda N: 0.0 if N < 1.5 else 1.0, 6.25, [1.5]),
    ("RD(1.5) -> Kination(4.0)",       lambda N: 1.0/3.0 if N < 1.5 else 1.0, 5.5, [1.5]),
    ("Kination(4.75) -> MD(1.5)",      lambda N: 1.0 if N < 4.75 else 0.0, 6.25, [4.75]),
    ("3-stage Kin->MD->Kin",           lambda N: 1.0 if N < 2.5 else (0.0 if N < 3.5 else 1.0), 5.5, [2.5, 3.5]),
    ("Oscillatory w=0.65+0.35sin(3N)", lambda N: 0.65 + 0.35*np.sin(3.0*N), 8.5, []),
]
for nm, wf, Nrh, bps in wkb_tests:
    eval_wkb_and_bogoliubov(nm, wf, Nrh, bps, run_exact=False)

# 3 kink-free C^1-matched Starobinsky transitions (zero derivative discontinuity at N=0)
c1_tests = [
    (f"C1-matched Kin (sig={SIG_C1_MATCH:.3f})", lambda N: -1/3 + (4/3)*np.tanh(N/SIG_C1_MATCH), 4.0, []),
    ("C1-matched Kin->TI (w=-1, N=0.5)",         lambda N: (-1/3 + (4/3)*np.tanh(N/SIG_C1_MATCH))*(1 - 0.5*(1+np.tanh((N-3.5)/0.15))) - 0.5*(1+np.tanh((N-3.5)/0.15)), 4.0, []),
    ("C1-matched Kin->MD (w=0, N=1.0)",          lambda N: (-1/3 + (4/3)*np.tanh(N/SIG_C1_MATCH))*(1 - 0.5*(1+np.tanh((N-3.0)/0.15))), 4.0, []),
]
bog_ratios = []
for nm, wf, Nrh, bps in c1_tests:
    _, rex = eval_wkb_and_bogoliubov(nm, wf, Nrh, bps, run_exact=True)
    bog_ratios.append(rex)


# 2B. Multi-parameter C^infty quintessential alpha-attractor family: V = V0 exp[-lam*(1 - tanh(phi/sqrt(6a)))]
def check_quintessential_uv(alpha=1.0, lam=20.0, N_kin=4.5, k_max=8.0):
    s = 1.0 / np.sqrt(6.0 * alpha)
    dlnV = lambda p: lam * s / (np.cosh(s * p)**2)
    def rhs(N, y):
        p, dp, lh = y; e = min(0.5 * dp**2, 3.0)
        return [dp, -(3.0 - e) * (dp + dlnV(p)), -e]
    def ev(N, y): return 0.5 * y[1]**2 - 1.0
    ev.terminal = True; ev.direction = 1
    p0 = np.log(max(800.0 * lam * s**2, 50.0)) / (2.0 * s)
    dp0 = -dlnV(p0)
    lh0 = 0.5 * (-lam * (1.0 - np.tanh(s * p0)) - np.log(3.0 - 0.5 * dp0**2))
    sol = solve_ivp(rhs, [0.0, 200.0], [p0, dp0, lh0], events=ev, method='DOP853', rtol=1e-12, atol=1e-14, dense_output=True)
    N_end = sol.t_events[0][0]; y_end = sol.y_events[0][0].copy(); lh_end = y_end[2]; y_end[2] = 0.0
    sol_post = solve_ivp(rhs, [0.0, N_kin + 0.5], y_end, method='DOP853', rtol=1e-12, atol=1e-14, dense_output=True)
    def bg_q(N):
        if N <= 0.0:
            _, dp, lh = sol.sol(N + N_end); return np.exp(lh - lh_end), min(0.5 * dp**2, 3.0)
        if N <= N_kin:
            _, dp, lh = sol_post.sol(N); return np.exp(lh), min(0.5 * dp**2, 3.0)
        _, _, lh_rh = sol_post.sol(N_kin)
        return np.exp(lh_rh - 2.0 * (N - N_kin)), 2.0
    lnH_rh = sol_post.sol(N_kin)[2]
    dN_reh = 0.25 * (-2.0 * lnH_rh - 4.0 * N_kin)
    Ns_q = np.linspace(-65.0, 0.0, 2000)
    Hs_q = np.array([bg_q(n)[0] for n in Ns_q]); us_q = np.exp(Ns_q) * Hs_q

    Ng = np.linspace(0.0, N_kin, 2001); mids = 0.5*(Ng[:-1]+Ng[1:]); dN = np.diff(Ng)
    Hs_p = np.array([bg_q(n)[0] for n in mids]); es_p = np.array([bg_q(n)[1] for n in mids])
    ws_p = (2.0/3.0)*es_p - 1.0; Y_p = (Hs_p**2 / np.exp(2.0*lnH_rh)) * np.exp(4.0*(mids - N_kin))
    k_p = np.exp(mids) * Hs_p; Hk_p = np.interp(k_p, us_q, Hs_q); mask = ws_p > -1.0/3.0 + 1e-6
    Om_wkb = np.sum(np.array([C_tilde(w) for w in ws_p[mask]]) * (Hk_p[mask]**2) * Y_p[mask] * 0.5*(1.0 + 3.0*ws_p[mask]) * dN[mask]) / (12.0 * np.pi**2)

    u_lo = np.exp(-4.0 * dN_reh); m = us_q >= u_lo
    int_H2 = np.trapezoid(np.concatenate([[np.interp(u_lo, us_q, Hs_q)], Hs_q[m]])**2, np.concatenate([[u_lo], us_q[m]]))
    Om_sharp = (g_w(1.0) / (12.0 * np.pi**2)) * np.exp(4.0 * dN_reh) * int_H2

    k_rh = np.exp(N_kin + lnH_rh)
    ks = np.geomspace(max(k_rh * 0.4, 1e-6), k_max, 40)
    b2s = []
    for k in ks:
        N_ini = min(-1.5, np.log(k) - 3.8)
        H0, e0 = bg_q(N_ini); aH0 = np.exp(N_ini) * H0
        while k / aH0 < 30.0 and N_ini > -60.0:
            N_ini -= 0.8; H0, e0 = bg_q(N_ini); aH0 = np.exp(N_ini) * H0
        a0 = np.exp(N_ini); om0 = np.sqrt(k**2 - (2.0 - e0) * aH0**2)
        v0 = 1.0 / np.sqrt(2.0 * om0) + 0j
        dlom = -(2.0 - e0) * (1.0 - e0) * (aH0**2) / (om0**2)
        dv0 = (-1j * om0 / aH0 - 0.5 * dlom) * v0
        h0 = v0 / a0; dh0 = dv0 / a0 - h0
        N_rd = max(N_kin + 0.4, 2.0 * N_kin + lnH_rh - np.log(k / 30.0))
        def rhs_m(N, st):
            H, e = bg_q(N); aH = np.exp(N) * H; c = (k / aH)**2
            hr, hi, dhr, dhi = st
            return [dhr, dhi, -(3.0 - e) * dhr - c * hr, -(3.0 - e) * dhi - c * hi]
        def stop_ev(N, st):
            if N < 1.5: return 1.0
            H, _ = bg_q(N)
            return 60.0 - k / (np.exp(N) * H)
        stop_ev.terminal = True; stop_ev.direction = -1
        sm = solve_ivp(rhs_m, [N_ini, N_rd], [h0.real, h0.imag, dh0.real, dh0.imag],
                       method='DOP853', rtol=1e-8, atol=1e-10, events=stop_ev)
        y = sm.y[:, -1]; Nf = sm.t[-1]; Hf, ef = bg_q(Nf); af = np.exp(Nf); aHf = af * Hf
        hf = y[0] + 1j * y[1]; dhf = y[2] + 1j * y[3]
        vf = af * hf; vtau = aHf * af * (dhf + hf)
        omf = np.sqrt(max(k**2 - (2.0 - ef) * aHf**2, 1e-30))
        b2s.append(max((abs(vtau)**2 + omf**2 * abs(vf)**2) / (2.0 * omf) - 0.5, 0.0))
    b2s = np.array(b2s)
    Om_ex = (np.exp(4.0 * dN_reh) / (3.0 * np.pi**2)) * np.trapezoid((ks**4) * b2s, np.log(ks))
    r_ex = Om_ex / Om_sharp
    uv_vals = [ks[np.argmin(abs(ks - kv))]**4 * b2s[np.argmin(abs(ks - kv))] for kv in [0.5, 1.0, 2.0, 4.0, 8.0]]
    assert r_ex > 2.0, f"C^infty quintessential ratio below 2.0: {r_ex}"
    if alpha >= 0.1:
        assert uv_vals[-1] < 2.5e-2 * uv_vals[0], f"UV tail did not decay: {uv_vals}"
    print(f"  [C^inf] Quint(a={alpha:4.2f}, lam={lam:2.0f}, Nkin={N_kin:3.1f})     | dN={dN_reh:.3f} | WKB/VS={Om_wkb/Om_sharp:6.4f} | Ex/VS={r_ex:6.4f} | Ex/WKB={Om_ex/Om_wkb:6.4f} | UV(0.5->8)={uv_vals[0]:.2e}->{uv_vals[-1]:.2e}")
    return r_ex


for a_q, l_q, nk_q in [(0.02, 20.0, 4.5), (0.1, 20.0, 4.5), (1.0, 20.0, 4.5), (1.0, 60.0, 4.5), (1.0, 60.0, 8.0)]:
    bog_ratios.append(check_quintessential_uv(a_q, l_q, nk_q))
MIN_KAPPA_BOG = min(bog_ratios)
MAX_KAPPA_BOG = max(bog_ratios)
print(f"  => Kink-free C^1/C^infty Bogoliubov calibration range: kappa_UV in [{MIN_KAPPA_BOG:.4f}, {MAX_KAPPA_BOG:.4f}] (extra tightening >= -{0.25*np.log(MIN_KAPPA_BOG):.3f} e-folds)")

# ==============================================================================
# 3. Exact Background + Exact Mukhanov-Sasaki vs N2LO Horizon-Flow Validation
# ==============================================================================
print("\n" + "=" * 100)
print("SECTION 3: EXACT MUKHANOV-SASAKI vs N2LO HORIZON-FLOW VALIDATION & MODEL BENCHMARKS")
print("=" * 100)


def solve_model_bg(V_fn, dlnV_fn, phi_start, scale_x=1.0, rtol=1e-12, atol=1e-14):
    def rhs_bg(N, y):
        x, dx, lh = y
        phi = x / scale_x; dphi = dx / scale_x
        eps = 0.5 * dphi**2
        ddphi = -(3.0 - eps) * (dphi + dlnV_fn(phi))
        return [dx, ddphi * scale_x, -eps]
    def ev(N, y):
        return 0.5 * (y[1] / scale_x)**2 - 1.0
    ev.terminal = True; ev.direction = 1
    dphi0 = -dlnV_fn(phi_start)
    lh0 = 0.5 * (np.log(V_fn(phi_start)) - np.log(3.0 - 0.5 * dphi0**2))
    sol = solve_ivp(rhs_bg, [0.0, 2500.0], [phi_start * scale_x, dphi0 * scale_x, lh0],
                    events=ev, method='DOP853', rtol=rtol, atol=atol, dense_output=True)
    assert len(sol.t_events[0]) > 0
    N_end = sol.t_events[0][0]; lh_end = sol.y_events[0][0][2]

    N_span = min(N_end - 2.0, 75.0)
    # Dense near N=0 (where u = e^N H/H_end dominates int H^2 du), sparse in deep tail
    N_grid = -(np.geomspace(1e-4, N_span + 1e-4, 240) - 1e-4)[::-1]
    H_grid = np.exp(sol.sol(N_grid + N_end)[2] - lh_end)
    u_grid = np.exp(N_grid) * H_grid

    def int_H2_exact(u_lo, w_max=1.0):
        gam = gamma_w(w_max)
        if abs(gam - 1.0) < 1e-12 and u_lo < 1e-6:
            return np.trapezoid(H_grid**2, u_grid)
        u_eval = np.geomspace(max(u_lo, 1e-15), 1.0, 1000) if u_lo < 0.05 else np.linspace(u_lo, 1.0, 600)
        H_eval = np.interp(u_eval**gam, u_grid, H_grid)
        return np.trapezoid(H_eval**2, u_eval)

    def bg_basic(N):
        x, dx, lh = sol.sol(N + N_end)
        phi = x / scale_x; dphi = dx / scale_x
        eps = 0.5 * dphi**2
        ddphi = -(3.0 - eps) * (dphi + dlnV_fn(phi))
        eps2 = 2.0 * ddphi / dphi
        return np.exp(lh - lh_end), eps, eps2

    def obs_n2lo(N_star, w_max=1.0):
        def get_e1(n):
            x, dx, lh = sol.sol(n + N_end)
            return np.exp(lh - lh_end), 0.5 * (dx / scale_x)**2
        H_s, e1 = get_e1(-N_star)
        h = 1e-3
        lne1 = [np.log(get_e1(-N_star + j * h)[1]) for j in [-2, -1, 0, 1, 2]]
        e2 = (-lne1[4] + 8*lne1[3] - 8*lne1[1] + lne1[0]) / (12.0 * h)
        e2e3 = (-lne1[4] + 16*lne1[3] - 30*lne1[2] + 16*lne1[1] - lne1[0]) / (12.0 * h**2)
        e3 = e2e3 / e2 if abs(e2) > 1e-14 else 0.0
        d3 = (lne1[4] - 2*lne1[3] + 2*lne1[1] - lne1[0]) / (2.0 * h**3)
        C = C_EULER
        PR_unit = (H_s**2 / (8.0 * np.pi**2 * e1)) * (1.0 - 2.0*(C + 1.0)*e1 - C*e2)
        ns = 1.0 - 2.0*e1 - e2 - 2.0*e1**2 - (2.0*C + 3.0)*e1*e2 - C*e2e3
        alpha_s = (-2.0*e1*e2 - e2e3 - 6.0*(e1**2)*e2 - (2.0*C + 3.0)*e1*e2*(e2 + e3) - C*d3) / (1.0 - e1)
        r = 16.0 * e1 * (1.0 + C*e2 + (C - 0.5*np.pi**2 + 5.0)*e1*e2
                         + (0.5*C**2 + np.pi**2/8.0 - 1.0)*e2**2 + (0.5*C**2 - np.pi**2/24.0)*e2e3)
        nt = -2.0*e1 - 2.0*e1**2 - 2.0*(C + 1.0)*e1*e2
        H_end_GeV = np.sqrt(A_S_FID / PR_unit) * M_PL_GEV
        H_star_GeV = H_s * H_end_GeV
        rho_end_GeV4 = 3.0 * M_PL_GEV**2 * H_end_GeV**2
        return dict(N_star=N_star, ns=ns, alpha_s=alpha_s, r=r, nt=nt, H_s=H_s,
                    H_star_GeV=H_star_GeV, rho_end_GeV4=rho_end_GeV4,
                    N_inst=N_inst_exact(H_star_GeV, rho_end_GeV4),
                    N_bbn=N_max_BBN_exact(H_star_GeV, rho_end_GeV4, w_max),
                    N_min_md=N_min_BBN_md(H_star_GeV, rho_end_GeV4))

    def obs_exact_ms(N_star):
        """Exact rescaled scalar & tensor Mukhanov-Sasaki ODEs at N_star."""
        H_s, _, _ = bg_basic(-N_star)
        lnk0 = -N_star + np.log(H_s)
        delta = 0.15
        lnPRs, lnPts = [], []
        for j in [-2, -1, 0, 1, 2]:
            lnk_t = lnk0 + j * delta
            Nex = brentq(lambda n: n + np.log(bg_basic(n)[0]) - lnk_t, -N_star - 1.5, -N_star + 1.5)
            Hex, eex, _ = bg_basic(Nex)
            k = np.exp(Nex) * Hex
            Ni = max(Nex - 4.2, -(N_end - 0.5)); Nf = min(Nex + 5.0, -0.02)
            Hi, ei, e2i = bg_basic(Ni); ai = np.exp(Ni); aHi = ai * Hi
            R0 = (k / (ai * Hex)) * np.sqrt(0.5 * eex / ei) + 0j
            dR0 = (-1j * (k / aHi) - 1.0 - 0.5 * e2i) * R0
            h0 = (k / (ai * Hex)) + 0j
            dh0 = (-1j * (k / aHi) - 1.0) * h0
            def rhs_ms(N, st):
                H, eps, eps2 = bg_basic(N)
                c = (k / (np.exp(N) * H))**2
                Rr, Ri, dRr, dRi, hr, hi, dhr, dhi = st
                fs = 3.0 - eps + eps2; ft = 3.0 - eps
                return [dRr, dRi, -fs*dRr - c*Rr, -fs*dRi - c*Ri,
                        dhr, dhi, -ft*dhr - c*hr, -ft*dhi - c*hi]
            sm = solve_ivp(rhs_ms, [Ni, Nf], [R0.real, R0.imag, dR0.real, dR0.imag, h0.real, h0.imag, dh0.real, dh0.imag],
                           method='DOP853', rtol=1e-10, atol=1e-12)
            sf = sm.y[:, -1]
            PR = (Hex**2 / (4.0 * np.pi**2 * eex)) * (sf[0]**2 + sf[1]**2)
            Pt = (2.0 * Hex**2 / np.pi**2) * (sf[4]**2 + sf[5]**2)
            lnPRs.append(np.log(PR)); lnPts.append(np.log(Pt))
        ns = 1.0 + (-lnPRs[4] + 8*lnPRs[3] - 8*lnPRs[1] + lnPRs[0]) / (12.0 * delta)
        alpha_s = (-lnPRs[4] + 16*lnPRs[3] - 30*lnPRs[2] + 16*lnPRs[1] - lnPRs[0]) / (12.0 * delta**2)
        nt = (-lnPts[4] + 8*lnPts[3] - 8*lnPts[1] + lnPts[0]) / (12.0 * delta)
        r = np.exp(lnPts[2] - lnPRs[2])
        return dict(ns=ns, alpha_s=alpha_s, r=r, nt=nt)

    def fixed_point(mode, dneff=DNEFF_LB2, w_max=1.0, kappa_UV=1.0):
        Nc = 55.0
        for _ in range(10):
            o = obs_n2lo(Nc, w_max)
            if mode == 'inst': Nn = o['N_inst']
            elif mode == 'bbn': Nn = o['N_bbn']
            elif mode == 'min_md': Nn = o['N_min_md']
            elif mode == 'gw':
                dN_est = max(Nc - o['N_inst'], 0.2)
                Iu = int_H2_exact(np.exp(-4.0 * dN_est), w_max)
                Ngw = LN_A0T0_OVER_K + np.log(o['H_s']) - 0.25 * np.log(Iu) + 0.25 * np.log(C_PREF * dneff / (g_w(w_max) * kappa_UV))
                Nn = min(o['N_bbn'], Ngw)
            if abs(Nn - Nc) < 1e-5: Nc = Nn; break
            Nc = Nn
        o = obs_n2lo(Nc, w_max)
        dN_est = max(Nc - o['N_inst'], 0.2)
        Iu = int_H2_exact(np.exp(-4.0 * dN_est), w_max)
        o['N_gw_raw'] = LN_A0T0_OVER_K + np.log(o['H_s']) - 0.25 * np.log(Iu) + 0.25 * np.log(C_PREF * dneff / (g_w(w_max) * kappa_UV))
        o['regime'] = 'PGW' if o['N_gw_raw'] < o['N_bbn'] else 'BBN'
        return o

    return fixed_point, obs_n2lo, obs_exact_ms


# Potential builders
def make_E(a):
    s = np.sqrt(2.0 / (3.0 * a))
    return (lambda p: (1.0 - np.exp(-s*p))**2), (lambda p: 2.0*s*np.exp(-s*p)/(1.0 - np.exp(-s*p))), (1.0/s)*np.log(max(130.0/(0.75*a), 30.0)), s
def make_T(a, n=1):
    s = 1.0 / np.sqrt(6.0 * a)
    return (lambda p: np.tanh(s*p)**(2*n)), (lambda p: 4.0*n*s/np.sinh(2.0*s*p)), (0.5/s)*np.log(max(350.0*n/a, 40.0)), s
def make_poly(k, mu):
    p0 = brentq(lambda p: p**2/(2.0*k) + (p**(k+2.0))/(k*(k+2.0)*(mu**k)) - 105.0, 1e-3, 200.0)
    return (lambda p: (p**k)/(p**k + mu**k)), (lambda p: k*(mu**k)/(p*(p**k + mu**k))), p0, 1.0/max(mu, 1e-3)
def make_hill_sq(q, mu):
    """Bounded-below squared hilltop V = V0 * (1 - (phi/mu)^q)^2 (approaches phi^2 at mu >> M_Pl)."""
    phi_end = brentq(lambda p: 2.0*q*(p**(q-1))/(mu**q*(1.0 - (p/mu)**q)) - np.sqrt(2.0), 1e-9*mu, (1.0 - 1e-9)*mu)
    def N_sr(p):
        return (mu**q / (2.0*q*(q - 2.0))) * (p**(2 - q) - phi_end**(2 - q)) - (phi_end**2 - p**2) / (4.0*q)
    p0 = brentq(lambda p: N_sr(p) - 100.0, 1e-9*mu, phi_end * (1.0 - 1e-6))
    return (lambda p: (1.0 - (p/mu)**q)**2), (lambda p: -2.0*q*(p**(q-1))/(mu**q*(1.0 - (p/mu)**q))), p0, 1.0/mu
def make_hill_unsq(q, mu):
    """Unsquared hilltop V = V0 * (1 - (phi/mu)^q) (Planck convention; approaches linear phi^1 before V=0)."""
    phi_end = brentq(lambda p: q*(p**(q-1))/(mu**q*(1.0 - (p/mu)**q)) - np.sqrt(2.0), 1e-9*mu, (1.0 - 1e-9)*mu)
    def N_sr(p):
        return (mu**q / (q*(q - 2.0))) * (p**(2 - q) - phi_end**(2 - q)) - (phi_end**2 - p**2) / (2.0*q)
    p0 = brentq(lambda p: N_sr(p) - 100.0, 1e-9*mu, phi_end * (1.0 - 1e-6))
    return (lambda p: 1.0 - (p/mu)**q), (lambda p: -q*(p**(q-1))/(mu**q*(1.0 - (p/mu)**q))), p0, 1.0/mu
def make_mono(q):
    return (lambda p: p**q), (lambda p: q/p), np.sqrt(2.0*q*95.0), 1.0
def make_nat(f):
    s_end = np.sin(np.arctan(np.sqrt(2.0) * f))
    p0 = 2.0 * f * np.arcsin(s_end * np.exp(-50.0 / (f**2)))
    return (lambda p: 1.0 + np.cos(p/f)), (lambda p: -np.tan(p/(2.0*f))/f), p0, 1.0/f

# 3A. Cross-check N2LO vs exact Mukhanov-Sasaki ODE on 8 representative models
ms_checks = [
    ("Starobinsky R^2 (a=1)",      make_E(1.0)),
    ("E-model a=10.0",             make_E(10.0)),
    ("T-model a=1, n=1",           make_T(1.0, 1)),
    ("Palatini Higgs xi=1e10",     make_T(1.0/6e10, 2)),
    ("PolyAttr/KKLTI k=2, mu=0.5", make_poly(2, 0.5)),
    ("Sq. Hilltop q=4, mu=10",     make_hill_sq(4, 10.0)),
    ("Monomial phi^{2/3}",         make_mono(2.0/3.0)),
    ("Natural f=7",                make_nat(7.0)),
]
print("Cross-check at PGW-BBN ceiling (P-ACT-LB2 dNeff < 0.1677):")
for nm, (V, dlnV, p0, sc) in ms_checks:
    fp, _, obs_ms = solve_model_bg(V, dlnV, p0, sc)
    o_n2 = fp('gw', DNEFF_LB2)
    o_ms = obs_ms(o_n2['N_star'])
    dns = o_n2['ns'] - o_ms['ns']
    drr = (o_n2['r'] - o_ms['r']) / o_ms['r']
    assert abs(dns) < 2.5e-5, f"ns mismatch on {nm}: {dns}"
    assert abs(drr) < 1.5e-3, f"r mismatch on {nm}: {drr}"
    print(f"  {nm:26s} | N_GW={o_n2['N_star']:5.2f} ({o_n2['regime']}) | ns(MS)={o_ms['ns']:.5f} (diff={dns:+.1e}) | r(MS)={o_ms['r']:.3e} (rel={drr:+.1e}) | as(MS)={o_ms['alpha_s']*1e4:+.2f}e-4")

# 3B. Print 29-model benchmark table
benchmarks = [
    ("Starobinsky R^2 (a=1)",      make_E(1.0)),
    ("E-model a=0.01",             make_E(0.01)),
    ("E-model a=0.1",              make_E(0.1)),
    ("E-model a=5.0",              make_E(5.0)),
    ("E-model a=10.0",             make_E(10.0)),
    ("E-model a=20.0",             make_E(20.0)),
    ("T-model a=1, n=1 (w=0)",     make_T(1.0, 1)),
    ("T-model a=10, n=1 (w=0)",    make_T(10.0, 1)),
    ("T-model a=1, n=3 (w=1/2)",   make_T(1.0, 3)),
    ("T-model a=1, n=4 (w=3/5)",   make_T(1.0, 4)),
    ("Palatini Higgs xi=1e2",      make_T(1.0/6e2, 2)),
    ("Palatini Higgs xi=1e6",      make_T(1.0/6e6, 2)),
    ("Palatini Higgs xi=1e10",     make_T(1.0/6e10, 2)),
    ("Palatini Higgs xi=1e12",     make_T(1.0/6e12, 2)),
    ("PolyAttr/KKLTI k=1,mu=0.5",  make_poly(1, 0.5)),
    ("PolyAttr/KKLTI k=2,mu=0.5",  make_poly(2, 0.5)),
    ("PolyAttr/KKLTI k=2,mu=2.0",  make_poly(2, 2.0)),
    ("PolyAttr/KKLTI k=4,mu=0.5",  make_poly(4, 0.5)),
    ("Sq. Hilltop q=4, mu=1.0",    make_hill_sq(4, 1.0)),
    ("Sq. Hilltop q=4, mu=10.0",   make_hill_sq(4, 10.0)),
    ("Sq. Hilltop q=4, mu=20.0",   make_hill_sq(4, 20.0)),
    ("Sq. Hilltop q=3, mu=10.0",   make_hill_sq(3, 10.0)),
    ("Sq. Hilltop q=6, mu=5.0",    make_hill_sq(6, 5.0)),
    ("Monomial phi^{2/3}",         make_mono(2.0/3.0)),
    ("Monomial phi^1",             make_mono(1.0)),
    ("Monomial phi^{4/3}",         make_mono(4.0/3.0)),
    ("Monomial phi^2",             make_mono(2.0)),
    ("Natural f=5.0",              make_nat(5.0)),
    ("Natural f=7.0",              make_nat(7.0)),
]
print(f"\n{'Model':26s} | {'N_inst':6s} {'ns_inst':7s} {'r_inst':8s} | {'N_GW':6s} {'Reg':3s} {'ns_GW':7s} {'r_GW':8s} {'as(e-4)':7s} | {'N_bbn':6s} {'Z_LB2(i/g)':10s}")
print("-" * 116)
for nm, (V, dlnV, p0, sc) in benchmarks:
    fp, _, _ = solve_model_bg(V, dlnV, p0, sc)
    oi = fp('inst'); og = fp('gw', DNEFF_LB2); ob = fp('bbn')
    zi = (0.9752 - oi['ns']) / 0.0030
    zg = (0.9752 - og['ns']) / 0.0030
    print(f"{nm:26s} | {oi['N_star']:6.2f} {oi['ns']:7.4f} {oi['r']:8.2e} | {og['N_star']:6.2f} {og['regime']:3s} {og['ns']:7.4f} {og['r']:8.2e} {og['alpha_s']*1e4:7.2f} | {ob['N_star']:6.2f} {zi:+4.2f}/{zg:+4.2f}")

# 3C. Starobinsky sensitivity across Delta N_eff benchmarks, Bogoliubov, Scalar DR, exact Acausal (gamma=1/2), CMB-S4
fp_st, _, _ = solve_model_bg(*make_E(1.0))
print("\nStarobinsky R^2 ceiling across Delta N_eff, kink-free Bogoliubov, scalar DR, and exact acausal limit:")
for lbl, dn, wm, kap in [
    ("CMB-SPA (dNeff<0.1309, k=1)",          DNEFF_SPA,     1.0, 1.0),
    ("P-ACT-LB+BBN (dNeff<0.1374, k=1)",     DNEFF_ACT_BBN, 1.0, 1.0),
    ("P-ACT-LB2 (dNeff<0.1677, k=1)",        DNEFF_LB2,     1.0, 1.0),
    ("P-ACT-LB2 + Bogoliubov (k_min=2.118)", DNEFF_LB2,     1.0, MIN_KAPPA_BOG),
    ("P-ACT-LB2 + Scalar DR (c_s^2=1)",      DNEFF_LB2,     1.0, 1.0 + RATIO_SCA_TO_TEN_ST),
    ("Planck+BAO (dNeff<0.2996, k=1)",       DNEFF_PLK,     1.0, 1.0),
    ("Exact acausal w->inf (gamma=1/2)",     DNEFF_LB2,     1e7, 1.0),
    ("Future CMB-S4 (dNeff<0.0588, k=1)",    DNEFF_S4,      1.0, 1.0),
]:
    o = fp_st('gw', dn, wm, kap)
    z_lb2 = (0.9752 - o['ns']) / 0.0030
    z_spad = (0.9726 - o['ns']) / 0.0028
    print(f"  {lbl:38s}: N_max={o['N_star']:6.2f}, ns_max={o['ns']:.5f}, r={o['r']:.4f}, Z(P-ACT-LB2)={z_lb2:.2f}s, Z(SPA+DESI)={z_spad:.2f}s")

# ==============================================================================
# 4. Exact BK18 Likelihood, Roest p-Universality (Global sup_r) & Refined 9-Family Scan
# ==============================================================================
print("\n" + "=" * 100)
print("SECTION 4: BK18 LIKELIHOOD, ROEST p-UNIVERSALITY (GLOBAL sup_r) & REFINED 9-FAMILY 2D SCAN")
print("=" * 100)

R_PK = 0.014
SIG_M_BK = R_PK / np.sqrt(-2.0 * np.log(0.46))
def bk18_cdf(r_val, sig_p):
    g = np.linspace(0.0, 0.15, 20001)
    L = np.exp(-0.5 * np.where(g >= R_PK, ((g - R_PK)/sig_p)**2, ((g - R_PK)/SIG_M_BK)**2))
    return np.trapezoid(L[g <= r_val], g[g <= r_val]) / np.trapezoid(L, g)
SIG_P_BK = brentq(lambda sp: bk18_cdf(0.036, sp) - 0.95, 0.005, 0.020)
def chi2_bk18(r):
    return ((r - R_PK) / (SIG_P_BK if r >= R_PK else SIG_M_BK))**2

assert abs(np.exp(-0.5 * chi2_bk18(0.0)) - 0.46) < 1e-6
assert abs(bk18_cdf(0.036, SIG_P_BK) - 0.95) < 1e-6
print(f"BK18 split-normal exact fit: r_pk={R_PK}, sig_m={SIG_M_BK:.5f}, sig_p={SIG_P_BK:.5f}, L(0)/L_pk=0.4600, CDF(0.036)=0.9500")

# Check Starobinsky 2D chi2 under canonical scalar DR (c_s^2=1)
o_st_sdr = fp_st('gw', DNEFF_LB2, 1.0, 1.0 + RATIO_SCA_TO_TEN_ST)
c2_st_sdr = ((0.9752 - o_st_sdr['ns']) / 0.0030)**2 + chi2_bk18(o_st_sdr['r'])
print(f"Starobinsky on P-ACT-LB2 + canonical scalar DR: N_max={o_st_sdr['N_star']:.2f}, ns={o_st_sdr['ns']:.5f}, c2_2D={c2_st_sdr:.2f}")

# 4A. Roest p-universality class upper bounds p_max (95% CL), INCLUDING global supremum over ALL r in [0, 0.036]
ns_datasets = [
    ("Planck PR4 (2512.05108)",         0.9638, 0.0040, DNEFF_PLK),
    ("Planck+Sroll2 (2503.14452)",      0.9651, 0.0044, DNEFF_PLK),
    ("CMB-SPA (2506.20707)",            0.9679, 0.0033, DNEFF_SPA),
    ("P-ACT (2503.14452)",              0.9709, 0.0038, DNEFF_ACT_BBN),
    ("CMB-SPA+DESI DR2 (2506.20707)",   0.9726, 0.0028, DNEFF_SPA),
    ("P-ACT-LB (DESI DR1, 2503.14452)", 0.9743, 0.0034, DNEFF_ACT_BBN),
    ("P-ACT-LB2 (DESI DR2, 2503.14452)",0.9752, 0.0030, DNEFF_LB2),
    ("CMB-PAS+DESI+9par (2609.35964)",  0.9758, 0.0064, DNEFF_PLK),
]
print(f"\nMukhanov-Roest p-universality ceiling p_max (95% two-sided ns >= mean - 1.960*sigma):")
print(f"  {'Dataset':33s} | {'ns_95lo':7s} | {'w<=1/3':7s} | {'PGW(r<<1)':9s} | {'PGW(r=.036)':11s} | {'PGW(sup_r, r_opt)':19s}")
r_scan = np.concatenate([np.geomspace(1e-8, 1e-3, 10), np.linspace(1e-3, 0.036, 30)])
for dname, nsm, nss, dneff in ns_datasets:
    ns95 = nsm - 1.959964 * nss
    N_gw0 = N_max_GW_sharp(0.0, 0.0, dneff, 1.0, 1.0, 50.0)
    p_conv = (1.0 - ns95) * 55.72
    p_pgw0 = (1.0 - ns95) * N_gw0
    def max_ns_p(p, r_val):
        eps_s = r_val / 16.0
        x = eps_s**(1.0 / p)
        Nc = N_gw0
        for _ in range(5):
            N0 = Nc * x / (1.0 - x)
            Ng = np.linspace(0.0, Nc, 600)
            lnHg = (N0 / (p - 1.0)) * (1.0 - (1.0 + Ng / N0)**(1.0 - p)) if abs(p - 1.0) > 1e-4 else N0 * np.log(1.0 + Ng / N0)
            lnHs = lnHg[-1]
            us = np.exp(-Ng + lnHg)[::-1]; H2s = np.exp(2.0 * lnHg)[::-1]
            lnHb = 0.5 * np.log(np.trapezoid(H2s, us) / (us[-1] - us[0]))
            Nc = N_gw0 + 0.5 * lnHs + 0.5 * (lnHs - lnHb)
        N0 = Nc * x / (1.0 - x)
        return 1.0 - 2.0 * eps_s - p / (Nc + N0)
    def p_of_r(rv):
        return brentq(lambda p: max_ns_p(p, rv) - ns95, 0.5, 5.0)
    p_vals = [p_of_r(rv) for rv in r_scan]
    imax = int(np.argmax(p_vals))
    # Refine interior peak in r
    r_lo_b = r_scan[max(imax - 1, 0)]; r_hi_b = r_scan[min(imax + 1, len(r_scan) - 1)]
    res_r = minimize_scalar(lambda rv: -p_of_r(rv), bounds=(r_lo_b, r_hi_b), method='bounded', options={'xatol': 1e-4})
    p_sup = max(-float(res_r.fun), p_pgw0, p_vals[-1])
    r_opt = float(res_r.x)
    p_pgw36 = p_vals[-1]
    if "P-ACT-LB2" in dname:
        assert p_sup < 2.0, f"P-ACT-LB2 sup_r p_max reached >= 2: {p_sup}"
    print(f"  {dname:33s} | {ns95:7.4f} | {p_conv:7.3f} | {p_pgw0:9.3f} | {p_pgw36:11.3f} | {p_sup:6.3f} (r={r_opt:.4f})")

# 4B. Exact global 9-family scan with CONTINUOUS boundary root-finding & interior optimum refinement
ds_4 = [
    ("CMB-SPA",      0.9679, 0.0033, DNEFF_SPA),
    ("CMB-SPA+DESI", 0.9726, 0.0028, DNEFF_SPA),
    ("P-ACT-LB2",    0.9752, 0.0030, DNEFF_LB2),
    ("CMB-PAS+9par", 0.9758, 0.0064, DNEFF_PLK),
]
CHI2_95_2D = 5.9914645


def eval_single_param(p, builder, nsm, nss, dneff, use_pgw):
    V, dlnV, p0, sc = builder(p)
    fp, obs_n2, _ = solve_model_bg(V, dlnV, p0, sc, rtol=1e-11, atol=1e-13)
    o_min = fp('min_md')
    o_hi = fp('gw', dneff) if use_pgw else fp('inst')
    N_lo = max(o_min['N_star'], 35.0)
    N_hi = o_hi['N_star']
    def c2_of_N(Nv):
        oc = obs_n2(Nv)
        return ((nsm - oc['ns']) / nss)**2 + chi2_bk18(oc['r'])
    best_N = N_hi; c2_p = c2_of_N(N_hi)
    if o_hi['ns'] > nsm or o_hi['r'] > R_PK:
        res = minimize_scalar(c2_of_N, bounds=(N_lo, N_hi), method='bounded', options={'xatol': 1e-3})
        if res.fun < c2_p:
            c2_p = float(res.fun); best_N = float(res.x)
    oc = obs_n2(best_N)
    return (p, oc['N_star'], oc['ns'], oc['r'], abs((nsm - oc['ns']) / nss), c2_p)


def global_family_exact(fam_name, p_grid, builder, continuous=True, log_param=True):
    solvers = []
    for p in p_grid:
        V, dlnV, p0, sc = builder(p)
        fp, obs_n2, _ = solve_model_bg(V, dlnV, p0, sc)
        solvers.append((p, obs_n2, fp('min_md'), fp('inst'), fp('gw', DNEFF_SPA), fp('gw', DNEFF_LB2), fp('gw', DNEFF_PLK)))

    print(f"\n--- {fam_name} ---")
    res_out = {}
    for dname, nsm, nss, dneff in ds_4:
        def best_over_reheating(use_pgw):
            recs = []
            for p, obs_n2, o_min, o_inst, o_spa, o_lb2, o_plk in solvers:
                o_hi = (o_spa if abs(dneff - DNEFF_SPA) < 1e-4 else (o_lb2 if abs(dneff - DNEFF_LB2) < 1e-4 else o_plk)) if use_pgw else o_inst
                N_lo = max(o_min['N_star'], 35.0); N_hi = o_hi['N_star']
                def c2_of_N(Nv):
                    oc = obs_n2(Nv)
                    return ((nsm - oc['ns']) / nss)**2 + chi2_bk18(oc['r'])
                best_N = N_hi; c2_p = c2_of_N(N_hi)
                if o_hi['ns'] > nsm or o_hi['r'] > R_PK:
                    res = minimize_scalar(c2_of_N, bounds=(N_lo, N_hi), method='bounded', options={'xatol': 1e-3})
                    if res.fun < c2_p:
                        c2_p = float(res.fun); best_N = float(res.x)
                oc = obs_n2(best_N)
                recs.append((p, oc['N_star'], oc['ns'], oc['r'], abs((nsm - oc['ns']) / nss), c2_p))

            c2s = [r[5] for r in recs]
            ibest = int(np.argmin(c2s))
            best_rec = recs[ibest]

            # Continuous refinement of interior minimum & 95% CL boundaries
            if continuous and len(p_grid) > 2:
                to_u = (lambda x: np.log(x)) if log_param else (lambda x: x)
                fr_u = (lambda u: np.exp(u)) if log_param else (lambda u: u)
                if 0 < ibest < len(p_grid) - 1:
                    r_opt = minimize_scalar(
                        lambda u: eval_single_param(fr_u(u), builder, nsm, nss, dneff, use_pgw)[5],
                        bounds=(to_u(p_grid[ibest - 1]), to_u(p_grid[ibest + 1])),
                        method='bounded', options={'xatol': 2e-2}
                    )
                    cand = eval_single_param(fr_u(float(r_opt.x)), builder, nsm, nss, dneff, use_pgw)
                    if cand[5] < best_rec[5]:
                        best_rec = cand

                # Find exact continuous 95% CL interval [p_lo, p_hi]
                in_idx = [i for i, c in enumerate(c2s) if c <= CHI2_95_2D]
                if in_idx:
                    i0, i1 = in_idx[0], in_idx[-1]
                    if i0 == 0:
                        p_lo = float(p_grid[0])
                    else:
                        u_lo = brentq(lambda u: eval_single_param(fr_u(u), builder, nsm, nss, dneff, use_pgw)[5] - CHI2_95_2D,
                                      to_u(p_grid[i0 - 1]), to_u(p_grid[i0]), xtol=1e-2)
                        p_lo = float(fr_u(u_lo))
                    if i1 == len(p_grid) - 1:
                        p_hi = float(p_grid[-1])
                    else:
                        u_hi = brentq(lambda u: eval_single_param(fr_u(u), builder, nsm, nss, dneff, use_pgw)[5] - CHI2_95_2D,
                                      to_u(p_grid[i1]), to_u(p_grid[i1 + 1]), xtol=1e-2)
                        p_hi = float(fr_u(u_hi))
                    rng = f"[{p_lo:.3g},{p_hi:.3g}]"
                else:
                    rng = "NONE"
            else:
                allowed = [r[0] for r in recs if r[5] <= CHI2_95_2D]
                rng = f"[{min(allowed):.3g},{max(allowed):.3g}]" if allowed else "NONE"

            z2d = norm.isf(np.exp(-0.5 * best_rec[5]) / 2.0) if best_rec[5] > 1e-12 else 0.0
            return best_rec, z2d, rng

        bi, z2i, ri = best_over_reheating(False)
        bg, z2g, rg = best_over_reheating(True)
        assert bg[5] <= bi[5] + 1e-2, f"PGW chi2 exceeded w<=1/3 chi2 for {fam_name} on {dname}!"
        print(f"  {dname:12s} | w<=1/3: p*={bi[0]:5.3g} N*={bi[1]:4.1f} ns={bi[2]:.4f} r={bi[3]:.2e} Zns={bi[4]:4.2f} c2={bi[5]:5.2f}({z2i:.2f}s) 95%:{ri:12s} | PGW: p*={bg[0]:5.3g} N*={bg[1]:4.1f} ns={bg[2]:.4f} r={bg[3]:.2e} Zns={bg[4]:4.2f} c2={bg[5]:5.2f}({z2g:.2f}s) 95%:{rg}")
        res_out[dname] = (bi, z2i, ri, bg, z2g, rg)
    return res_out


r1 = global_family_exact("1. Starobinsky R^2 / Metric Higgs (a=1)", [1.0], make_E, continuous=False)
r2 = global_family_exact("2. E-model alpha-attractor (alpha)", np.geomspace(1e-3, 60.0, 22), make_E, continuous=True, log_param=True)
r3 = global_family_exact("3. T-model n=1 (alpha)", np.geomspace(1e-3, 30.0, 20), lambda a: make_T(a, 1), continuous=True, log_param=True)
r4 = global_family_exact("4. T-model a=1 (n=1..10)", [1, 2, 3, 4, 6, 8, 10], lambda n: make_T(1.0, int(n)), continuous=False)
r5 = global_family_exact("5. Palatini Higgs xi phi^2 R, V=lam*phi^4 (xi)", np.geomspace(1e0, 1e13, 21), lambda xi: make_T(1.0/(6.0*xi), 2), continuous=True, log_param=True)
r6 = global_family_exact("6. PolyAttr/KKLTI k=2 (mu)", np.geomspace(0.05, 10.0, 16), lambda mu: make_poly(2, mu), continuous=True, log_param=True)
r7 = global_family_exact("7. Squared Quartic Hilltop (1-(phi/mu)^4)^2 (mu)", np.geomspace(1.0, 40.0, 18), lambda mu: make_hill_sq(4, mu), continuous=True, log_param=True)
r8 = global_family_exact("8. Monomial phi^q (q)", np.linspace(0.2, 2.5, 20), make_mono, continuous=True, log_param=False)
r9 = global_family_exact("9. Natural inflation (f)", np.linspace(4.0, 25.0, 18), make_nat, continuous=True, log_param=False)

# 4C. Contrast: Unsquared Quartic Hilltop V = V0*(1 - (phi/mu)^4) on P-ACT-LB2 (PGW ceiling)
mu_unsq_lo = brentq(lambda mu: eval_single_param(mu, lambda m: make_hill_unsq(4, m), 0.9752, 0.0030, DNEFF_LB2, True)[5] - CHI2_95_2D, 10.0, 20.0, xtol=0.05)
r_unsq_opt = minimize_scalar(lambda mu: eval_single_param(mu, lambda m: make_hill_unsq(4, m), 0.9752, 0.0030, DNEFF_LB2, True)[5], bounds=(20.0, 40.0), method='bounded', options={'xatol': 0.1})
rec_unsq = eval_single_param(float(r_unsq_opt.x), lambda m: make_hill_unsq(4, m), 0.9752, 0.0030, DNEFF_LB2, True)
print(f"\nContrast — Unsquared Quartic Hilltop V=V0(1-(phi/mu)^4) on P-ACT-LB2 (PGW): survives for mu >= {mu_unsq_lo:.2f} M_Pl; "
      f"best mu={rec_unsq[0]:.1f}, N*={rec_unsq[1]:.1f}, ns={rec_unsq[2]:.4f}, r={rec_unsq[3]:.3f}, c2_2D={rec_unsq[5]:.2f}")
assert rec_unsq[5] < 2.0

# Also check E-model upper alpha when intersected with 1D BK18 r < 0.036 at P-ACT-LB2 PGW ceiling
a_r036 = brentq(lambda a: eval_single_param(a, make_E, 0.9752, 0.0030, DNEFF_LB2, True)[3] - 0.036, 15.0, 40.0, xtol=0.05)
print(f"E-model P-ACT-LB2 PGW 1D r < 0.036 cap: alpha <= {a_r036:.2f}")

# Headline 9-family assertions
assert r1["P-ACT-LB2"][3][4] > 2.09      # Starobinsky 1D Z_ns > 2.09s even at PGW ceiling
assert r4["P-ACT-LB2"][3][5] > CHI2_95_2D  # T-model a=1 (all n=1..10) excluded >95% in 2D
assert r5["P-ACT-LB2"][3][5] > CHI2_95_2D  # Palatini Higgs (all xi>=1) excluded >95% in 2D
assert r7["P-ACT-LB2"][3][5] > CHI2_95_2D  # Squared Quartic Hilltop (all mu) excluded >95% in 2D
assert all(r9[d][3][5] > 10.7 for d in r9) # Natural inflation excluded >2.8s on ALL 4 datasets
assert r6["P-ACT-LB2"][0][5] < 2.0       # PolyAttr/KKLTI fits within ~1s even for w <= 1/3

# ==============================================================================
# 5. Multi-Probe Discriminators: Running, EFT, Combined PNG, Isocurvature & Alternatives
# ==============================================================================
print("\n" + "=" * 100)
print("SECTION 5: MULTI-PROBE DISCRIMINATORS (alpha_s, EFT, PNG, ISOCURVATURE, ALTERNATIVES)")
print("=" * 100)

# 5A. Running alpha_s tension audit (exact Planck 2018 X 1807.06211 value: -0.0045 +/- 0.0067)
for ds, am, asig in [("Planck 2018 X (1807.06211)", -0.0045, 0.0067),
                     ("P-ACT-LB (2503.14454)", +0.0062, 0.0052),
                     ("CMB-PAS+DESI+9par (2609.35964)", +0.0080, 0.0064)]:
    z_st = (am - (-4.86e-4)) / asig
    z_pa = (am - (-3.97e-4)) / asig
    print(f"  Running {ds:30s}: Z(Starobinsky -4.86e-4)={z_st:+.2f}s, Z(PolyAttr -3.97e-4)={z_pa:+.2f}s")

# 5B. Combined Planck 2018 + DESI DR1 local PNG, Curvaton r_D, Isocurvature, Two-field Ekpyrotic kappa_3
f_plk, s_plk = -0.9, 5.1      # Planck 2018 T+E (1905.05697)
f_desi, s_desi = -3.0, 12.0   # DESI DR1 LRG+QSO 2pcf (2606.24651, p_LRG=1.0+/-0.1, p_QSO=1.6+/-0.1)
w1, w2 = 1.0 / s_plk**2, 1.0 / s_desi**2
f_comb = (w1 * f_plk + w2 * f_desi) / (w1 + w2)
s_comb = 1.0 / np.sqrt(w1 + w2)

rgrid = np.linspace(1e-4, 1.0, 100000)
f_curv = 5.0 / (4.0 * rgrid) - (5.0 / 6.0) * rgrid - 5.0 / 3.0
def rD_95(fm, fs):
    p = np.exp(-0.5 * ((f_curv - fm) / fs)**2)
    return rgrid[np.searchsorted(np.cumsum(p) / np.sum(p), 0.05)]

rD_plk = rD_95(f_plk, s_plk)
rD_comb = rD_95(f_comb, s_comb)
rD_iso_plk = 3.0 / (3.0 + np.sqrt(0.00095 / (1.0 - 0.00095)))  # Planck 2018 X beta_iso^corr < 0.00095
rD_iso_act = 3.0 / (3.0 + np.sqrt(0.0014 / (1.0 - 0.0014)))    # P-ACT-LB beta_iso^corr < 0.0014
print(f"\nCombined CMB+LSS local PNG: f_NL^loc = {f_comb:+.3f} +/- {s_comb:.3f} (95% CI [{f_comb-1.96*s_comb:+.2f}, {f_comb+1.96*s_comb:+.2f}])")
print(f"  Adiabatic curvaton (95% CL): r_D >= {rD_plk:.3f} (Planck) -> r_D >= {rD_comb:.3f} (Planck+DESI DR1)")
print(f"  Relic curvaton CDM (fully corr CDI): r_D > {rD_iso_plk:.4f} (Planck beta<0.00095), r_D > {rD_iso_act:.4f} (P-ACT-LB beta<0.0014)")

kgrid = np.linspace(-5.0, 5.0, 100000)
def ekp_k3(fm, fs, eps_ek, sgn):
    p = np.exp(-0.5 * ((1.5 * kgrid * np.sqrt(eps_ek) + sgn * 5.0 - fm) / fs)**2)
    cdf = np.cumsum(p) / np.sum(p)
    return kgrid[np.searchsorted(cdf, 0.025)], kgrid[np.searchsorted(cdf, 0.975)]
for eps_ek in [50.0, 100.0]:
    p_lo, p_hi = ekp_k3(f_comb, s_comb, eps_ek, +1)
    m_lo, m_hi = ekp_k3(f_comb, s_comb, eps_ek, -1)
    print(f"  Two-field Ekpyrotic (eps={eps_ek:3.0f}, Planck+DESI): (+) kappa_3 in [{p_lo:+.2f}, {p_hi:+.2f}], (-) [{m_lo:+.2f}, {m_hi:+.2f}]")

# 5C. EFT (c_s) + BK18 joint slow-roll ceiling
print(f"\nEFT + BK18 (r = 16 c_s eps_* < 0.036): general EFT c_s >= 0.021 => eps_* < {0.036/(16*0.021):.4f}; DBI c_s >= 0.086 => eps_* < {0.036/(16*0.086):.4f}")

# 5D. Non-inflationary alternatives: Single-field Ekpyrotic, Matter Bounce, String Gas
H100_GEV = (100.0e3 / C_LIGHT) * (HBAR_C_GEV_M / MPC_M)
rho_crit_h2 = 3.0 * M_PL_GEV**2 * H100_GEV**2
Omega_gamma0_h2 = RHO_GAMMA0_GEV4 / rho_crit_h2
g0_eff = 2.0 * (1.0 + N_EFF_SM * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0))
Omega_rad0_h2 = Omega_gamma0_h2 * (g0_eff / 2.0)
G_dof = (G_STAR_HIGH / g0_eff) * (G_STAR_S0 / G_STAR_HIGH)**(4.0 / 3.0)
f_pivot_Hz = K_PIVOT_MPC * C_LIGHT / (2.0 * np.pi * MPC_M)
base_lvk = (1.0 / 24.0) * Omega_rad0_h2 * G_dof * 0.036 * A_S_FID
nt_lvk_flat = np.log(5.8e-9 * 0.679**2 / base_lvk) / np.log(25.0 / f_pivot_Hz)
nt_lvk_interp = brentq(lambda nt: base_lvk * (25.0 / f_pivot_Hz)**nt - (5.8e-9 * (3.4 / 5.8)**(nt / (2.0 / 3.0))) * 0.679**2, 0.1, 0.6)
sg_om_25_lb2 = base_lvk * (25.0 / f_pivot_Hz)**(1.0 - 0.9752)
sg_om_25_spa = base_lvk * (25.0 / f_pivot_Hz)**(1.0 - 0.9679)
assert abs(Omega_rad0_h2 - 4.1824e-5) < 1e-7
assert rD_comb > rD_plk and rD_comb > 0.22
assert rD_iso_act > 0.987 and rD_iso_plk > 0.989
assert sg_om_25_spa < 1e-14 and nt_lvk_interp > 0.40
print(f"\nNon-inflationary alternatives:")
print(f"  Single-field Ekpyrotic (n_s >= 1): excluded at {(1-0.9679)/0.0033:.2f}s (CMB-SPA), {(1-0.9726)/0.0028:.2f}s (CMB-SPA+DESI), {(1-0.9752)/0.0030:.2f}s (P-ACT-LB2)")
print(f"  Canonical Matter Bounce (c_s=1, r=16*eps=24): requires bounce amplitude boost > sqrt(24/0.036) = {np.sqrt(24.0/0.036):.1f} (power > {24.0/0.036:.0f})")
print(f"  String Gas (n_t = 1 - n_s in [0.0248, 0.0321], f_*={f_pivot_Hz:.3e} Hz, 25/f_*={25/f_pivot_Hz:.3e}):")
print(f"    at r=0.036: Omega_GW(25Hz)h^2 in [{sg_om_25_lb2:.2e}, {sg_om_25_spa:.2e}] << LVK O3 (flat n_t < {nt_lvk_flat:.3f}, slope-interp n_t < {nt_lvk_interp:.3f})")

print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s!")
