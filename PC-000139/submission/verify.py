#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000139 (PC-139, Revision 2 of #11511):
1. Analytic variational Theorems 1-3 & Corollary 1.1 for the local constant-w Bessel transfer
   functional I_C[w] and unit-transfer WKB functional I[w] (including 2,000-history stress
   tests on both [0, 1] and [-0.30, 1] and the corner-smoothing nuance in I_C[w] for w_min <= 0,
   confirming stiff-first is an asymptotic near-minimizer of I_C[w], not its exact minimizer).
2. Linear tensor perturbation mode equation analysis (piecewise DOP853 ODE solver AND
   independent closed-form 2x2 Bessel transfer matrix):
   - Exact non-local energy evolution law dE_k/dN = (1 - 3w) e^X h_k (h_{k,N} + h_k) and
     radiation-era conservation (w = 1/3).
   - Direct reproduction of the reviewer's alternating w in {1, -0.3} bulk-period deficits:
     (3.0, 3.0) e-folds (~0.517x sharp / ~0.565x smooth tanh of I_C) and
     (3.0, 0.7) e-folds (~0.809x sharp / ~0.922-0.975x smooth tanh of g(1)*Delta(e^X)).
   - Analytic asymptotic proof & numerical verification of bulk-period breakdown -> 0 as
     (1/(2(1-e^{-Delta X}))) sqrt(pi/N_2) for w_2 -> -1/3^+ (ruling out any universal local-in-N
     mode-equation lower bound).
   - Full-integral [k_re, k_end] tests across classical IC, sharp de Sitter Bunch-Davies QFT,
     smooth de Sitter exit, numerical Starobinsky Bunch-Davies QFT (including alternating histories),
     KKT functional-derivative tests around stiff-first, and 2D dip searches.
3. Multi-family Bunch-Davies QFT verification across alpha-E, alpha-T, MHI, and RGI,
   Theorem 3 parameter-cancellation checks, Starobinsky (w_bar, T_re) plane with SM g_*(T),
   2025-2026 CMB/BAO/BBN/SO constraints under I_C[w] and prefactor sensitivity (eta = 0.50, 0.88,
   1.00, 4.00), and microphysical reheating benchmarks.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
"""

import time
from functools import lru_cache
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gammaln, digamma, polygamma, zeta, jv, yv
from scipy.stats import norm

t_start = time.time()

# ============================================================================
# 0. Fundamental Constants (CODATA 2022 / PDG 2024) & Exact SM g_*rho, g_*s
# ============================================================================
HBAR_C_GEV_M    = 1.973269804e-16      # GeV * m
HBAR_GEV_S      = 6.582119569e-25      # GeV * s
MPC_M           = 3.08567758149e22     # m
KB_GEV_K        = 8.617333262e-14      # GeV / K
M_PL            = 2.4353637e18         # reduced Planck mass (8 pi G)^(-1/2) [GeV]
T0_K            = 2.7255               # CMB temperature today [K] (Fixsen 2009)
T0_GEV          = T0_K * KB_GEV_K      # 2.348654e-13 GeV
K_PIVOT_MPC     = 0.05                 # Mpc^-1
K_PIVOT_GEV     = K_PIVOT_MPC * HBAR_C_GEV_M / MPC_M
H0_OVER_H_GEV   = (1.0e5 / MPC_M) * HBAR_GEV_S
RHO_C0_H2       = 3.0 * M_PL**2 * H0_OVER_H_GEV**2
RHO_GAMMA0      = (np.pi**2 / 15.0) * T0_GEV**4
OMEGA_GAMMA0_H2 = RHO_GAMMA0 / RHO_C0_H2
N_EFF_SM        = 3.044
G_S0            = 2.0 + (7.0 / 8.0) * 2.0 * N_EFF_SM * (4.0 / 11.0)  # 3.93709
T_BBN_GEV       = 5.96e-3              # Barbieri et al. 2025 (arXiv:2501.01369) 95% CL
A_S_PLANCK      = 2.10e-9              # ln(10^10 As) = 3.0445
A_S_ACT         = 2.138e-9             # ln(10^10 As) = 3.0625 (P-ACT-LB2)
CONST_THM3      = (7.0 * np.pi**4 / 30.0) * (4.0 / 11.0)**(4.0 / 3.0)
C_SL            = np.euler_gamma + np.log(2.0) - 2.0  # Stewart-Lyth constant

# SM thermodynamics smoothly matched to lattice QCD crossover (Saikawa & Shirai 2018, arXiv:1803.01038)
_SM_TABLE = np.array([
    [-2.50,  10.74,  10.74],
    [-2.00,  10.76,  10.76],
    [-1.50,  11.08,  11.05],
    [-1.20,  12.60,  12.40],
    [-1.00,  15.60,  15.00],
    [-0.85,  23.00,  21.50],
    [-0.75,  36.00,  33.00],
    [-0.60,  51.00,  48.50],
    [-0.30,  65.50,  64.00],
    [ 0.00,  74.50,  73.50],
    [ 0.50,  82.00,  81.50],
    [ 1.00,  86.20,  86.00],
    [ 1.50,  92.50,  92.00],
    [ 2.00, 102.50, 102.00],
    [ 2.50, 106.20, 106.15],
    [ 3.00, 106.70, 106.70],
    [ 4.00, 106.75, 106.75],
    [17.00, 106.75, 106.75],
])
_GRHO_SPL = PchipInterpolator(_SM_TABLE[:, 0], _SM_TABLE[:, 1])
_GS_SPL   = PchipInterpolator(_SM_TABLE[:, 0], _SM_TABLE[:, 2])


def g_sm(T_GeV):
    lt = np.clip(np.log10(T_GeV), -2.50, 17.0)
    return float(_GRHO_SPL(lt)), float(_GS_SPL(lt))


def C_g(T_GeV, fixed_high_T=False):
    gr, gs = (106.75, 106.75) if fixed_high_T else g_sm(T_GeV)
    return (8.0 / 7.0) * (11.0 / 4.0)**(4.0 / 3.0) * (gr / 2.0) * (G_S0 / gs)**(4.0 / 3.0)


def C_w(w):
    """Exact Bessel horizon-re-entry transfer prefactor for constant EoS w > -1/3 (overflow-safe)."""
    p = 2.0 / (1.0 + 3.0 * w)
    ln_C = -np.log(np.pi) + 2.0 * p * np.log(2.0 / p) + 2.0 * gammaln(p + 0.5)
    return float(np.exp(ln_C))


def g_w(w):
    """Exact constant-w prefactor g(w) = C(w)*(1+3w) / [2*(3w-1)] for w > 1/3."""
    return C_w(w) * (1.0 + 3.0 * w) / (2.0 * (3.0 * w - 1.0))


def bayesian_dneff_ub(mu, sigma, cl=0.95, neff_sm=N_EFF_SM):
    """95% CL Bayesian upper bound on Delta N_eff >= 0 for Gaussian N(mu, sigma^2)."""
    z0 = (neff_sm - mu) / sigma
    p0 = norm.cdf(z0)
    p_up = p0 + cl * (1.0 - p0)
    return mu + norm.ppf(p_up) * sigma - neff_sm


# ============================================================================
# BLOCK 1: Analytic Variational Theorems 1 & 2 for I_C[w] and I[w]
# ============================================================================
print("=" * 78)
print("BLOCK 1: Analytic Variational Theorems 1 & 2 for Local I_C[w] and WKB I[w]")
print("=" * 78)

# 1A. Verify special values of C(w) and g(w)
assert abs(C_w(0.0) - 9.0 / 16.0) < 1e-14
assert abs(C_w(1.0 / 3.0) - 1.0) < 1e-14
assert abs(C_w(1.0) - 4.0 / np.pi) < 1e-14
assert abs(g_w(1.0) - 4.0 / np.pi) < 1e-14
print(f"C(0)={C_w(0.0):.6f} (9/16), C(1/3)={C_w(1/3):.6f} (1), C(1)=g(1)={C_w(1.0):.6f} (4/pi)")
print(f"C(-0.30)={C_w(-0.30):.3e}, C(-0.33)={C_w(-0.33):.3e} (overflow-safe gammaln)")

# 1B. Verify analytic digamma proof d/dp ln g(p) > 2*(ln 2 - gamma_E) > 0 on p in [1/2, 1)
p_grid = np.linspace(0.5, 0.9999, 5000)
dln_g = 1.0 / (1.0 - p_grid) + 2.0 * np.log(2.0 / p_grid) - 2.0 + 2.0 * digamma(p_grid + 0.5)
d2ln_g = 1.0 / (1.0 - p_grid)**2 - 2.0 / p_grid + 2.0 * polygamma(1, p_grid + 0.5)
d3ln_g = 2.0 / (1.0 - p_grid)**3 + 2.0 / p_grid**2 + 2.0 * polygamma(2, p_grid + 0.5)
min_dln_g = float(np.min(dln_g))
exact_at_half = 4.0 * np.log(2.0) - 2.0 * np.euler_gamma
analytic_lb = 2.0 * (np.log(2.0) - np.euler_gamma)
assert np.all(d3ln_g > 18.0 - 4.0 * zeta(3.0)) and (18.0 - 4.0 * zeta(3.0) > 13.0)
assert np.all(d2ln_g > 0.0) and abs(d2ln_g[0] - np.pi**2 / 3.0) < 1e-12
assert abs(min_dln_g - exact_at_half) < 1e-12
assert min_dln_g > analytic_lb > 0.0
print(f"min_[0.5,1) d/dp ln g(p) = {min_dln_g:.6f} (exact 4 ln 2 - 2 gamma_E; d^2/dp^2 ln g >= pi^2/3 = {d2ln_g[0]:.4f} > 0) > 2(ln 2 - gamma_E) = {analytic_lb:.6f} > 0")

# Verify secant inequality Delta_{w_max}(w) = C(w)*(1+3w)/2 - g(w_max)*(3w-1) >= 0 across full causal (-1/3, w_max]
for wmax in [0.40, 0.50, 0.60, 2.0 / 3.0, 0.75, 0.90, 1.00]:
    w_test = np.linspace(-0.333, wmax, 2000)
    delta_vals = np.array([C_w(w) * 0.5 * (1.0 + 3.0 * w) - g_w(wmax) * (3.0 * w - 1.0) for w in w_test])
    assert np.all(delta_vals >= -1e-14), f"Secant inequality failed at wmax={wmax}"

# Verify Corollary 1.1 (red tensor tilt n_t <= 0)
for nt in [0.0, -0.0005, -0.005, -0.01]:
    p_v = np.linspace(0.5, 1.0 + 0.5 * nt - 1e-4, 2000)
    dln_gnt = 2.0 / (2.0 * (1.0 - p_v) + nt) + 2.0 * np.log(2.0 / p_v) - 2.0 + 2.0 * digamma(p_v + 0.5)
    assert np.all(dln_gnt >= exact_at_half - 1e-12) and np.all(dln_gnt > analytic_lb)
print("Corollary 1.1 (red tensor tilt n_t in [-0.01, 0]) verified: d/dp ln g_{n_t}(p) >= 1.618157 > 0.")

# 1C. 2,000-history random stress tests at fixed (w_bar = 0.60, N_re = 10, X0 = 8.0) on [0, 1] AND [-0.30, 1]
def run_mc_stress(w_min_mc, seed):
    rng = np.random.default_rng(seed)
    N_re_mc, w_bar_mc = 10.0, 0.60
    X0_mc = (3.0 * w_bar_mc - 1.0) * N_re_mc  # 8.0
    n_bins = 200
    dN_bin = N_re_mc / n_bins
    N_edges = np.linspace(0.0, N_re_mc, n_bins + 1)

    Ns_mc = N_re_mc * (w_bar_mc - w_min_mc) / (1.0 - w_min_mc)
    N2_mc = N_re_mc - Ns_mc
    s_min = 1.0 - 3.0 * w_min_mc  # > 0 since w_min < 1/3
    X_min_env = np.maximum(X0_mc - 2.0 * N_edges, -s_min * (N_re_mc - N_edges))
    X_max_env = np.minimum(X0_mc + s_min * N_edges, 2.0 * (N_re_mc - N_edges))

    I_wkb_floor = np.exp(X0_mc) - 1.0
    I_wkb_min   = (np.exp(X0_mc) - 1.0) + (3.0 * (1.0 - w_min_mc) / (2.0 * s_min)) * (1.0 - np.exp(-s_min * N2_mc))
    I_wkb_const = (1.0 + 3.0 * w_bar_mc) / (2.0 * (3.0 * w_bar_mc - 1.0)) * (np.exp(X0_mc) - 1.0)
    I_wkb_max   = (np.exp(X0_mc) - 1.0) + (3.0 * (1.0 - w_min_mc) / (2.0 * s_min)) * (np.exp(X0_mc + s_min * N2_mc) - np.exp(X0_mc))

    IC_floor   = g_w(1.0) * (np.exp(X0_mc) - 1.0)
    IC_stiff_s = (g_w(1.0) * (np.exp(X0_mc) - np.exp(-s_min * N2_mc))
                  + C_w(w_min_mc) * 0.5 * (1.0 + 3.0 * w_min_mc) * (1.0 - np.exp(-s_min * N2_mc)) / s_min)
    IC_const   = g_w(w_bar_mc) * (np.exp(X0_mc) - 1.0)
    IC_s_stiff = (C_w(w_min_mc) * 0.5 * (1.0 + 3.0 * w_min_mc) * (np.exp(X0_mc + s_min * N2_mc) - np.exp(X0_mc)) / s_min
                  + g_w(1.0) * (np.exp(X0_mc + s_min * N2_mc) - 1.0))

    n_beat_const_IC = 0
    for trial in range(2000):
        mode_t = trial % 4
        if mode_t == 0:
            w_raw = rng.uniform(w_min_mc, 1.0, n_bins)
        elif mode_t == 1:
            cuts = np.sort(rng.choice(np.arange(1, n_bins), size=rng.integers(1, 6), replace=False))
            w_raw = np.zeros(n_bins)
            prev = 0
            for c in list(cuts) + [n_bins]:
                w_raw[prev:c] = rng.uniform(w_min_mc, 1.0)
                prev = c
        elif mode_t == 2:
            t_p = np.linspace(0, 1, n_bins)
            mid = 0.5 * (1.0 + w_min_mc)
            amp = 0.45 * (1.0 - w_min_mc)
            w_raw = np.clip(mid + amp * np.sin(2*np.pi*rng.uniform(0.5, 4.0)*t_p + rng.uniform(0, 2*np.pi)), w_min_mc, 1.0)
        else:
            w_raw = w_min_mc + (1.0 - w_min_mc) * rng.beta(0.3, 0.2, n_bins)
        s_shift = brentq(lambda s: np.mean(np.clip(w_raw + s, w_min_mc, 1.0)) - w_bar_mc, -2.0, 2.0)
        w_arr = np.clip(w_raw + s_shift, w_min_mc, 1.0)
        dX_bin = (3.0 * w_arr - 1.0) * dN_bin
        X_edges = np.zeros(n_bins + 1)
        X_edges[:-1] = np.cumsum(dX_bin[::-1])[::-1]
        assert abs(X_edges[0] - X0_mc) < 1e-10
        assert np.all(X_edges >= X_min_env - 1e-10)
        assert np.all(X_edges <= X_max_env + 1e-10)
        I_wkb_val, IC_val = 0.0, 0.0
        for i in range(n_bins):
            wi = w_arr[i]
            Xi, Xip1 = X_edges[i], X_edges[i + 1]
            a_slope = 3.0 * wi - 1.0
            int_eX = np.exp(Xi) * dN_bin if abs(a_slope) < 1e-10 else (np.exp(Xi) - np.exp(Xip1)) / a_slope
            fac = 0.5 * (1.0 + 3.0 * wi)
            I_wkb_val += fac * int_eX
            IC_val    += C_w(wi) * fac * int_eX
        assert I_wkb_val >= I_wkb_min - 1e-8
        assert I_wkb_val <= I_wkb_max + 1e-6
        assert IC_val    >= IC_floor - 1e-8
        if IC_val < IC_const:
            n_beat_const_IC += 1
    assert IC_stiff_s < IC_const and I_wkb_min < I_wkb_const
    return I_wkb_floor, I_wkb_min, I_wkb_const, I_wkb_max, IC_floor, IC_stiff_s, IC_const, IC_s_stiff, n_beat_const_IC

res_mc0 = run_mc_stress(0.0, 20261227)
print(f"2,000 random causal histories on [0, 1] (w_bar=0.60, N_re=10, X0=8.0): ALL 2,000 PASS!")
print(f"  WKB I[w]:  Floor={res_mc0[0]:.2f} < Min(stiff->m)={res_mc0[1]:.2f} < Const={res_mc0[2]:.2f} < Max(m->stiff)={res_mc0[3]:.2f}")
print(f"  Local I_C: Floor={res_mc0[4]:.2f} < Stiff->m={res_mc0[5]:.2f} < Const={res_mc0[6]:.2f} < M->stiff={res_mc0[7]:.2f}")
print(f"  Ratio I_C[stiff->m]/I_C[const] = {res_mc0[5]/res_mc0[6]:.4f} (const is {res_mc0[6]/res_mc0[5]:.4f}x larger); {res_mc0[8]}/2000 beat const-w.")

res_mc_neg = run_mc_stress(-0.30, 20261229)
print(f"2,000 random causal histories on [-0.30, 1] (w_bar=0.60, N_re=10, X0=8.0): ALL 2,000 PASS!")
print(f"  Local I_C: Floor={res_mc_neg[4]:.2f} < Stiff->(-0.3)={res_mc_neg[5]:.2f} < Const={res_mc_neg[6]:.2f} < (-0.3)->stiff={res_mc_neg[7]:.2f}; {res_mc_neg[8]}/2000 beat const-w.")

# 1D. Explicitly verify the subtle nonlinearity/corner-smoothing nuance in I_C[w] for w_min <= 0 vs exact bang-bang for I[w]
def eval_IC_bins(w_arr, dN):
    n = len(w_arr)
    Xe = np.zeros(n + 1)
    Xe[:-1] = np.cumsum(((3.0 * w_arr - 1.0) * dN)[::-1])[::-1]
    tot = 0.0
    for i, w in enumerate(w_arr):
        s = 3.0 * w - 1.0
        int_eX = np.exp(Xe[i]) * dN if abs(s) < 1e-12 else (np.exp(Xe[i]) - np.exp(Xe[i+1])) / s
        tot += C_w(w) * 0.5 * (1.0 + 3.0 * w) * int_eX
    return Xe[0], tot

# Verify Fréchet corner-derivative jump f'(1) > f'(w_min) for w_min in {-0.30, 0.0} and sub-chord property up to w_min = 1/3
f_loc = lambda w: C_w(w) * 0.5 * (1.0 + 3.0 * w)
df_loc = lambda w, h=1e-6: (f_loc(w + h) - f_loc(w - h)) / (2.0 * h)
assert df_loc(1.0) > df_loc(0.0) > df_loc(-0.30) > 0.0
ws_ch = np.linspace(1.0 / 3.0, 1.0, 401)
assert np.min([f_loc(w) - (f_loc(1.0 / 3.0) + (f_loc(1.0) - f_loc(1.0 / 3.0)) * (w - 1.0 / 3.0) / (2.0 / 3.0)) for w in ws_ch]) < -1e-4

for n_c, N_re_c, k_c, w_min_c in [(40, 2.0, 25, -0.30), (40, 2.0, 24, 0.0), (200, 10.0, 120, 0.0)]:
    w_sf_c = np.array([1.0]*k_c + [w_min_c]*(n_c - k_c))
    X0_c, ic_sf_c = eval_IC_bins(w_sf_c, N_re_c / n_c)
    best_ic_c = ic_sf_c
    for dw in np.linspace(0.0, 0.65, 131):
        wt = w_sf_c.copy()
        wt[k_c - 1] -= dw; wt[k_c] += dw
        if wt[k_c - 1] >= w_min_c and wt[k_c] <= 1.0:
            _, ic_t = eval_IC_bins(wt, N_re_c / n_c)
            if ic_t < best_ic_c:
                best_ic_c = ic_t
    assert best_ic_c < ic_sf_c and best_ic_c > g_w(1.0) * (np.exp(X0_c) - 1.0)
    print(f"I_C[w] corner-smoothing nuance (N_re={N_re_c:.1f}, w_min={w_min_c:+.2f}, X0={X0_c:.3f}): "
          f"stiff->soft={ic_sf_c:.6f} vs smoothed={best_ic_c:.6f} (diff={best_ic_c - ic_sf_c:+.6e}, still > Floor={g_w(1.0)*(np.exp(X0_c)-1):.6f}).")

# ============================================================================
# BLOCK 2: Exact Linear Tensor Mode Equation vs Local I_C[w] & Bunch-Davies QFT
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 2: Exact Tensor Mode Equation (Reviewer Cases, Asymptotics, KKT & BD QFT)")
print("=" * 78)

# 2A. Exact analytic 2x2 Bessel transfer matrix + independent piecewise DOP853 ODE solver
def propagate_segment_exact(h, hN, w, dN, kap_a):
    """Exact analytic transfer matrix for h_NN + 1.5*(1-w)*h_N + kappa(N)^2 * h = 0 on constant-w segment."""
    if abs(1.0 + 3.0 * w) < 1e-6:
        kap = kap_a
        h_out, hN_out = np.empty_like(h), np.empty_like(hN)
        sub = kap < 1.0 - 1e-7
        sup = kap > 1.0 + 1e-7
        crit = (~sub) & (~sup)
        em = np.exp(-dN)
        if np.any(sub):
            s = np.sqrt(1.0 - kap[sub]**2)
            ep = np.exp(-(1.0 - s) * dN)
            em2 = np.exp(-(1.0 + s) * dN)
            h_out[sub]  = 0.5 * h[sub] * ((1.0 + 1.0 / s) * ep + (1.0 - 1.0 / s) * em2) + 0.5 * hN[sub] * (ep - em2) / s
            hN_out[sub] = -0.5 * kap[sub]**2 * h[sub] * (ep - em2) / s + 0.5 * hN[sub] * ((1.0 - 1.0 / s) * ep + (1.0 + 1.0 / s) * em2)
        if np.any(sup):
            om = np.sqrt(kap[sup]**2 - 1.0)
            cs, sn = np.cos(om * dN), np.sin(om * dN)
            h_out[sup]  = em * (h[sup] * (cs + sn / om) + hN[sup] * (sn / om))
            hN_out[sup] = em * (-kap[sup]**2 * h[sup] * (sn / om) + hN[sup] * (cs - sn / om))
        if np.any(crit):
            h_out[crit]  = em * (h[crit] * (1.0 + dN) + hN[crit] * dN)
            hN_out[crit] = em * (-h[crit] * dN + hN[crit] * (1.0 - dN))
        return h_out, hN_out, kap_a

    p = 2.0 / (1.0 + 3.0 * w)
    nu = p - 0.5
    kap_b = kap_a * np.exp(0.5 * (1.0 + 3.0 * w) * dN)
    za, zb = p * kap_a, p * kap_b
    ratio = np.exp(-0.75 * (1.0 - w) * dN)
    Ja, Ya   = jv(nu, za), yv(nu, za)
    Jap, Yap = jv(nu + 1.0, za), yv(nu + 1.0, za)
    Jb, Yb   = jv(nu, zb), yv(nu, zb)
    Jbp, Ybp = jv(nu + 1.0, zb), yv(nu + 1.0, zb)
    c = 0.5 * np.pi * za * ratio
    M11 = c * (Jap * Yb - Yap * Jb)
    M12 = (c / kap_a) * (Ja * Yb - Ya * Jb)
    M21 = -kap_b * c * (Jap * Ybp - Yap * Jbp)
    M22 = -(kap_b / kap_a) * c * (Ja * Ybp - Ya * Jbp)
    return M11 * h + M12 * hN, M21 * h + M22 * hN, kap_b


def eval_exact_transfer(segs, lnks, ic="classical"):
    """Exact late-time radiation energy E_k(inf) = E_k(N_re) (using exact dE_k/dN = 0 for w = 1/3)."""
    ks = np.exp(lnks)
    if ic == "classical":
        h, hN = np.ones_like(ks), np.zeros_like(ks)
    else:
        # Exact de Sitter (w=-1) Bunch-Davies vacuum at N=0: h_norm = 1 - i k, h_norm,N = -k^2
        h = (1.0 - 1j * ks).astype(np.complex128)
        hN = (-ks * ks + 0j).astype(np.complex128)
    kap = ks.copy()
    X0 = sum((3.0 * w - 1.0) * dN for w, dN in segs)
    for w, dN in segs:
        if dN > 1e-14:
            h, hN, kap = propagate_segment_exact(h, hN, w, dN, kap)
    if ic == "classical":
        return (hN + h)**2 + (kap * h)**2
    return np.abs(hN + h)**2 + (kap * np.abs(h))**2 - 2.0 * (ks**4) * np.exp(X0)


def solve_mode_ode_piecewise(lnk, segs):
    """Independent piecewise DOP853 integration of exact tensor mode ODE (splitting at w discontinuities)."""
    N_pts = [0.0]
    ln_aH_pts = [0.0]
    for w, dN in segs:
        N_pts.append(N_pts[-1] + dN)
        ln_aH_pts.append(ln_aH_pts[-1] - 0.5 * (1.0 + 3.0 * w) * dN)
    N_pts, ln_aH_pts = np.array(N_pts), np.array(ln_aH_pts)
    N_re, ln_k_re = N_pts[-1], ln_aH_pts[-1]

    y = np.array([1.0, 0.0])
    for i, (w, dN) in enumerate(segs):
        Na, Nb = N_pts[i], N_pts[i + 1]
        la_a = ln_aH_pts[i]
        alpha_k = 0.5 * (1.0 + 3.0 * w)
        c_fric = 1.5 * (1.0 - w)
        def rhs(N, st, la0=la_a, ak=alpha_k, cf=c_fric, n0=Na):
            la = la0 - ak * (N - n0)
            return [st[1], -cf * st[1] - np.exp(2.0 * (lnk - la)) * st[0]]
        sol = solve_ivp(rhs, [Na, Nb], y, method='DOP853', rtol=1e-10, atol=1e-12)
        y = sol.y[:, -1]
    kap_re = np.exp(lnk - ln_k_re)
    E_at_re = (y[1] + y[0])**2 + (kap_re * y[0])**2
    # Propagate further in radiation domination (w = 1/3) to verify exact E_k(N_stop) == E_k(N_re)!
    dN_rd = min(2.0, 30.0 / max(kap_re, 1.0))
    def rhs_rd(N, st):
        la = ln_k_re - (N - N_re)
        return [st[1], -st[1] - np.exp(2.0 * (lnk - la)) * st[0]]
    sol_rd = solve_ivp(rhs_rd, [N_re, N_re + dN_rd], y, method='DOP853', rtol=1e-10, atol=1e-12)
    y_f = sol_rd.y[:, -1]
    kap_f = np.exp(lnk - (ln_k_re - dN_rd))
    E_at_inf = (y_f[1] + y_f[0])**2 + (kap_f * y_f[0])**2
    return E_at_re, E_at_inf


# Verify exact radiation-era conservation E_k(N_re) == E_k(inf) AND ODE == Bessel transfer matrix to < 1e-7!
segs_chk = [(1.0, 3.0), (-0.3, 0.7), (1.0, 3.0), (-0.3, 0.7)]
lnks_chk = np.array([-12.5, -11.0, -8.0, -6.2, -3.5])
E_tm = eval_exact_transfer(segs_chk, lnks_chk, ic="classical")
for idx_c, lk in enumerate(lnks_chk):
    E_re, E_inf = solve_mode_ode_piecewise(lk, segs_chk)
    assert abs(E_re - E_inf) / E_re < 1e-9
    assert abs(E_re - E_tm[idx_c]) / E_re < 1e-7
print("2A. Exact radiation conservation dE_k/dN = 0 (w=1/3, <1e-9) & DOP853 vs 2x2 Bessel transfer matrix (<1e-7) verified!")

# 2B. Direct reproduction of Reviewer Request 1 alternating histories: (3, 3) and (3, 0.7), sharp + smooth tanh!
print("\n2B. Reviewer Alternating Histories w in {1, -0.3} (Bulk Period 2, w=1 Onset):")

def eval_smooth_periodic_ode(N1, N2, delta, n_modes=75):
    P = N1 + N2
    N_re = 3.0 * P
    N_grid = np.linspace(0.0, N_re, 10001)
    s_arr = np.zeros_like(N_grid)
    for c in range(-1, 5):
        s_arr += 0.5 * (np.tanh((N_grid - c * P) / delta) - np.tanh((N_grid - (c * P + N1)) / delta))
    w_grid = -0.3 + 1.3 * s_arr
    dN = N_grid[1] - N_grid[0]
    dln_aH = -0.5 * (1.0 + 3.0 * w_grid)
    ln_aH = np.zeros_like(N_grid)
    ln_aH[1:] = np.cumsum(0.5 * (dln_aH[:-1] + dln_aH[1:]) * dN)
    dX = 3.0 * w_grid - 1.0
    X_grid = np.zeros_like(N_grid)
    X_grid[:-1] = np.cumsum(0.5 * (dX[:-1] + dX[1:])[::-1] * dN)[::-1]
    ln_k_re = ln_aH[-1]

    Na, Nb = P, 2.0 * P
    lnk_hi, lnk_lo = np.interp(Na, N_grid, ln_aH), np.interp(Nb, N_grid, ln_aH)
    Xa, Xb = np.interp(Na, N_grid, X_grid), np.interp(Nb, N_grid, X_grid)
    lnks = np.linspace(lnk_lo, lnk_hi, n_modes)
    amps = []
    for lnk in lnks:
        tla = lnk - np.log(60.0)
        N_stop = np.interp(-tla, -ln_aH, N_grid) if tla >= ln_k_re else N_re + (ln_k_re - tla)
        def rhs(N, st):
            if N < N_re:
                w = np.interp(N, N_grid, w_grid)
                la = np.interp(N, N_grid, ln_aH)
            else:
                w = 1.0 / 3.0
                la = ln_k_re - (N - N_re)
            return [st[1], -1.5 * (1.0 - w) * st[1] - np.exp(2.0 * (lnk - la)) * st[0]]
        sol = solve_ivp(rhs, [0.0, N_stop], [1.0, 0.0], method='DOP853', rtol=1e-8, atol=1e-10)
        hf, hNf = sol.y[0, -1], sol.y[1, -1]
        la_f = np.interp(N_stop, N_grid, ln_aH) if N_stop < N_re else ln_k_re - (N_stop - N_re)
        X_f = np.interp(N_stop, N_grid, X_grid) if N_stop < N_re else 0.0
        amps.append(np.exp(X_f) * ((hNf + hf)**2 + (np.exp(lnk - la_f) * hf)**2))
    ode_p = np.trapezoid(amps, lnks)
    mask = (N_grid >= Na) & (N_grid <= Nb)
    ic_p = np.trapezoid(np.array([C_w(w) for w in w_grid[mask]]) * 0.5 * (1.0 + 3.0 * w_grid[mask]) * np.exp(X_grid[mask]), N_grid[mask])
    g1_d = g_w(1.0) * (np.exp(Xa) - np.exp(Xb))
    return ode_p / ic_p, ode_p / g1_d, ic_p / g1_d

for N1, N2 in [(3.0, 3.0), (3.0, 0.7)]:
    segs_p = [(1.0, N1), (-0.3, N2)] * 3
    ln_ka = -(2.0 * N1 + 0.05 * N2)
    ln_kb = 2.0 * ln_ka
    lnks_p = np.linspace(ln_kb, ln_ka, 301)
    amps_p = eval_exact_transfer(segs_p, lnks_p, ic="classical")
    ode_p = np.trapezoid(amps_p, lnks_p)
    Xa = 2.0 * (2.0 * N1 - 1.9 * N2)
    Xmid = Xa - 2.0 * N1
    Xb = 1.0 * (2.0 * N1 - 1.9 * N2)
    ic_p = C_w(1.0) * (np.exp(Xa) - np.exp(Xmid)) + C_w(-0.3) * 0.05 * (np.exp(Xmid) - np.exp(Xb)) / (-1.9)
    g1_d = g_w(1.0) * (np.exp(Xa) - np.exp(Xb))
    r_ic, r_g1 = ode_p / ic_p, ode_p / g1_d
    print(f"  ({N1:.1f}, {N2:.1f}) sharp  (delta=0.00): Exact/I_C = {r_ic:.5f} | Exact/[g1*Delta(e^X)] = {r_g1:.5f} | I_C/[g1*Delta(e^X)] = {ic_p/g1_d:.5f}")
    if N2 == 3.0:
        assert 0.50 < r_ic < 0.53
    else:
        assert 0.79 < r_g1 < 0.82  # ~19.1% below g(1)*Delta(e^X) for sharp step!
    for delta_s in ([0.15] if N2 == 3.0 else [0.15, 0.22]):
        ric_s, rg1_s, icg1_s = eval_smooth_periodic_ode(N1, N2, delta_s)
        print(f"  ({N1:.1f}, {N2:.1f}) smooth (delta={delta_s:.2f}): ODE/I_C   = {ric_s:.5f} | ODE/[g1*Delta(e^X)]   = {rg1_s:.5f} | I_C/[g1*Delta(e^X)] = {icg1_s:.5f}")
        if N2 == 3.0 and abs(delta_s - 0.15) < 1e-6:
            assert 0.55 < ric_s < 0.58  # reproduces reviewer ~0.56x!
        if N2 == 0.7 and abs(delta_s - 0.22) < 1e-6:
            assert 0.96 < rg1_s < 0.99  # reproduces reviewer ~2% below g(1)*Delta(e^X)!

# 2C. Analytic asymptotic proof of unbounded bulk-period breakdown -> 0 as N_2 -> infty (w_2 -> -1/3^+)
print("\n2C. Unbounded Bulk Breakdown Proof: Periodic w1=1, w2=-1/3^+ (fixed Delta X = 3.0):")
xs_as = np.linspace(0.0, 1.0, 2001)
bulk_ratios = []
for N2 in [0.7, 2.0, 5.0, 10.0, 20.0]:
    N1 = N2 + 1.5  # exact 2*N1 - 2*N2 = 3.0
    u_split = min(12.0, 2.0 * N1)
    u_g = np.concatenate([np.linspace(0.0, u_split, 501), np.linspace(u_split, 2.0 * N1, 101)[1:]]) if 2.0 * N1 > u_split else np.linspace(0.0, 2.0 * N1, 501)
    # Propagate deep-superhorizon modes through end of Period 1 (w1=1, N1_pre) -> w2=-1/3 (N2) ->
    # exact analytic z -> inf Bessel matching into Period 2's w1=1 phase (z0 = 0.5*x <= 0.5, zero large-z precision loss!)
    N1_pre = min(N1, 4.0)
    kap_init = np.exp(-u_g - 2.0 * N1_pre)
    h_p, hN_p, kap_p = propagate_segment_exact(np.ones_like(kap_init), np.zeros_like(kap_init), 1.0, N1_pre, kap_init)
    h_p, hN_p, kap_p = propagate_segment_exact(h_p, hN_p, -1.0 / 3.0, N2, kap_p)
    z0 = 0.5 * kap_p
    A_c = 0.5 * np.pi * z0 * (-yv(1.0, z0) * h_p - (yv(0.0, z0) / kap_p) * hN_p)
    B_c = 0.5 * np.pi * z0 * ( jv(1.0, z0) * h_p + (jv(0.0, z0) / kap_p) * hN_p)
    amps_inf = (4.0 * kap_p / np.pi) * (A_c**2 + B_c**2)
    val_as = np.trapezoid(amps_inf, u_g)
    g1_as = g_w(1.0) * (1.0 - np.exp(-3.0))
    r_ex = val_as / g1_as
    r_an = np.trapezoid(np.exp(-2.0 * N2 * (1.0 - np.sqrt(1.0 - xs_as**2))), xs_as) / (1.0 - np.exp(-3.0))
    r_sqrt = 0.5 * np.sqrt(np.pi / N2) / (1.0 - np.exp(-3.0))
    bulk_ratios.append(r_ex)
    print(f"  N2={N2:4.1f}, N1={N1:5.2f}: Exact/[g1*Delta(e^X)] = {r_ex:.5f} | Analytic integral = {r_an:.5f} | 0.5*sqrt(pi/N2)/(1-e^-3) = {r_sqrt:.5f}")
    assert abs(r_ex - r_an) / r_an < 0.015
assert bulk_ratios[-1] < 0.21  # strictly driven toward 0 as N_2^{-1/2}!

# 2D. Full integral [k_re, k_end] comparison (classical vs sharp de Sitter BD), KKT checks & 7-history ODE table
print("\n2D. Full Integral [k_re, k_end] Exact Mode-Equation Tests (X0 = 8.0, N_re = 10, w_bar = 0.60):")
f1_neg = 9.0 / 13.0
full_histories = [
    ("Pure kination w=1 (N=4)",             [(1.0, 4.0)]),
    ("Stiff->matter (6.0, 4.0)",            [(1.0, 6.0), (0.0, 4.0)]),
    ("Stiff->(-0.3) (6.923, 3.077)",        [(1.0, 10.0 * f1_neg), (-0.3, 10.0 * (1.0 - f1_neg))]),
    ("Alternating (1,1.0),(-0.3,0.7)->rem", [(1.0, 1.0), (-0.3, 0.7), (1.0, 10.0*f1_neg - 1.0), (-0.3, 10.0*(1.0-f1_neg) - 0.7)]),
    ("Alternating (1,0.5),(-0.3,0.5)->rem", [(1.0, 0.5), (-0.3, 0.5), (1.0, 10.0*f1_neg - 0.5), (-0.3, 10.0*(1.0-f1_neg) - 0.5)]),
    ("Constant w=0.60 (Sec. V base)",       [(0.60, 10.0)]),
    ("Rad->stiff (6.0, 4.0) [Sec. V]",      [(1.0/3.0, 6.0), (1.0, 4.0)]),
    ("Matter->stiff (4.0, 6.0) [Sec. V]",   [(0.0, 4.0), (1.0, 6.0)]),
]
print(f"  {'History':38s} | {'Cl/g1_fl':9s} | {'dS-BD/g1_fl':11s} | {'I_C/g1_fl':9s} | {'Cl/I_C':8s}")
print("  " + "-" * 85)
full_res = {}
for lbl, segs in full_histories:
    X0_h = sum((3.0 * w - 1.0) * dN for w, dN in segs)
    lnk_re = -sum(0.5 * (1.0 + 3.0 * w) * dN for w, dN in segs)
    u1 = np.linspace(0.0, min(4.0, -lnk_re), 121)
    u = np.concatenate([u1, np.linspace(4.0, -lnk_re, 121)[1:]]) if -lnk_re > 4.0 else u1
    lnks_h = (-u)[::-1]
    v_cl = np.trapezoid(eval_exact_transfer(segs, lnks_h, ic="classical"), lnks_h)
    v_bd = np.trapezoid(eval_exact_transfer(segs, lnks_h, ic="desitter_bogoliubov"), lnks_h)
    # Exact I_C
    Xe = [0.0] * (len(segs) + 1)
    for i in range(len(segs) - 1, -1, -1):
        Xe[i] = Xe[i + 1] + (3.0 * segs[i][0] - 1.0) * segs[i][1]
    ic_h = sum(C_w(w) * 0.5 * (1.0 + 3.0 * w) * (np.exp(Xe[i]) * dN if abs(3*w - 1) < 1e-12 else (np.exp(Xe[i]) - np.exp(Xe[i+1])) / (3*w - 1))
               for i, (w, dN) in enumerate(segs))
    fl_h = g_w(1.0) * (np.exp(X0_h) - 1.0)
    full_res[lbl] = (v_cl / fl_h, v_bd / fl_h, ic_h / fl_h)
    print(f"  {lbl:38s} | {v_cl/fl_h:9.5f} | {v_bd/fl_h:11.5f} | {ic_h/fl_h:9.5f} | {v_cl/ic_h:8.5f}")

# Assert UV-boundary dependence at constant w=1 (classical > 1, sharp dS BD k<=k_end < 1) AND strict hierarchy!
assert 1.14 < full_res["Pure kination w=1 (N=4)"][0] < 1.16
assert 0.87 < full_res["Pure kination w=1 (N=4)"][1] < 0.89
# Verify both Dorsch Sec. V within-family ordering (const < rad->stiff < matter->stiff) and outside-family stiff->matter < const!
assert full_res["Stiff->matter (6.0, 4.0)"][0] < full_res["Constant w=0.60 (Sec. V base)"][0] < full_res["Rad->stiff (6.0, 4.0) [Sec. V]"][0] < full_res["Matter->stiff (4.0, 6.0) [Sec. V]"][0]
assert full_res["Stiff->matter (6.0, 4.0)"][1] < full_res["Constant w=0.60 (Sec. V base)"][1] < full_res["Rad->stiff (6.0, 4.0) [Sec. V]"][1] < full_res["Matter->stiff (4.0, 6.0) [Sec. V]"][1]
print(f"  Full-integral ratio Constant / Stiff->matter: {full_res['Constant w=0.60 (Sec. V base)'][0]/full_res['Stiff->matter (6.0, 4.0)'][0]:.3f}x (classical), "
      f"{full_res['Constant w=0.60 (Sec. V base)'][1]/full_res['Stiff->matter (6.0, 4.0)'][1]:.3f}x (sharp dS BD).")

# Exact KKT functional-derivative test around stiff-first (40 bins) at X0=8.0 (holds!) and X0=1.075 (corner nuance!)
def kkt_check(N_re_k, w_bar_k, w_min_k, ic_k, n_bins=40):
    dN_k = N_re_k / n_bins
    k_full = int(round(n_bins * (w_bar_k - w_min_k) / (1.0 - w_min_k)))
    w_sf = np.array([1.0] * k_full + [w_min_k] * (n_bins - k_full))
    def eval_w(wa):
        segs = [(w, dN_k) for w in wa]
        lnk_re = -np.sum(0.5 * (1.0 + 3.0 * wa) * dN_k)
        u1 = np.linspace(0.0, min(4.0, -lnk_re), 101)
        u = np.concatenate([u1, np.linspace(4.0, -lnk_re, 101)[1:]]) if -lnk_re > 4.0 else u1
        lnks = (-u)[::-1]
        return np.trapezoid(eval_exact_transfer(segs, lnks, ic=ic_k), lnks)
    v0 = eval_w(w_sf)
    eps = 1e-3
    grads = np.zeros(n_bins)
    for i in range(n_bins):
        wt = w_sf.copy()
        if i < k_full:
            wt[i] -= eps
            grads[i] = (v0 - eval_w(wt)) / eps
        else:
            wt[i] += eps
            grads[i] = (eval_w(wt) - v0) / eps
    return float(np.max(grads[:k_full])), float(np.min(grads[k_full:]))

for ic_k in ["classical", "desitter_bogoliubov"]:
    for wmin_k in [0.0, -0.30]:
        ms, mw = kkt_check(10.0, 0.60, wmin_k, ic_k, n_bins=40)
        assert ms < mw, f"Unexpected KKT violation at X0=8 for {ic_k}, w_min={wmin_k}"
ms_sm, mw_sm = kkt_check(2.0, 0.50, -0.30, "classical", n_bins=24)
assert ms_sm > mw_sm  # confirms genuine small-X0 corner-smoothing violation in exact mode equation too!
print(f"  KKT functional-derivative check (40 bins): stiff-first locally optimal at X0=8.0 across classical & dS-BD (w_min in {{0, -0.3}}); "
      f"small-X0 (N=2, X0=1.08, w_min=-0.3) exhibits corner-smoothing violation (max_stiff_g={ms_sm:.3f} > min_soft_g={mw_sm:.3f}).")

# 2D dip search around stiff-first at X0=8.0 (w1=1, w2=-1/3, Ns=7, Nsoft=3)
def eval_segs_full(segs, ic="classical"):
    lnk_re = -sum(0.5 * (1.0 + 3.0 * w) * dN for w, dN in segs)
    u1 = np.linspace(0.0, min(4.0, -lnk_re), 101)
    u = np.concatenate([u1, np.linspace(4.0, -lnk_re, 101)[1:]]) if -lnk_re > 4.0 else u1
    lnks = (-u)[::-1]
    return np.trapezoid(eval_exact_transfer(segs, lnks, ic=ic), lnks)

for ic_d in ["classical", "desitter_bogoliubov"]:
    v_sf_d = eval_segs_full([(1.0, 7.0), (-1.0/3.0, 3.0)], ic=ic_d)
    min_dip = v_sf_d
    for N1_d in [0.0, 0.1, 0.3, 0.7, 1.5, 3.0]:
        for N2_d in [0.1, 0.4, 1.0, 2.0, 3.0]:
            vt = eval_segs_full([(1.0, N1_d), (-1.0/3.0, N2_d), (1.0, 7.0 - N1_d), (-1.0/3.0, 3.0 - N2_d)], ic=ic_d)
            min_dip = min(min_dip, vt)
    assert min_dip >= v_sf_d - 1e-9
print("  2D dip search (1, N1)->(-1/3, N2)->(1, 7-N1)->(-1/3, 3-N2): 0/30 dips beat stiff-first (both classical & dS-BD).")

# 2E. Original 7-history tensor ODE table (k <= 0.5 k_end) with improved adiabatic invariant (h_N+h)^2 + kap^2 h^2
def run_tensor_ode_smooth(w_fn, N_re, k_max_frac=0.5, n_modes=65):
    N_grid = np.linspace(0.0, N_re, 15001)
    w_grid = np.array([w_fn(n) for n in N_grid])
    dN = N_grid[1] - N_grid[0]
    dln_aH = -0.5 * (1.0 + 3.0 * w_grid)
    ln_aH = np.zeros_like(N_grid)
    ln_aH[1:] = np.cumsum(0.5 * (dln_aH[:-1] + dln_aH[1:]) * dN)
    dX = 3.0 * w_grid - 1.0
    X_grid = np.zeros_like(N_grid)
    X_grid[:-1] = np.cumsum(0.5 * (dX[:-1] + dX[1:])[::-1] * dN)[::-1]
    ln_k_re, ln_k_max = ln_aH[-1], np.log(k_max_frac)
    lnk_vals = np.linspace(ln_k_re, ln_k_max, n_modes)
    mask = ln_aH <= ln_k_max
    ana_Cw = np.trapezoid(np.array([C_w(w) for w in w_grid[mask]]) * 0.5 * (1.0 + 3.0 * w_grid[mask]) * np.exp(X_grid[mask]), N_grid[mask])
    amps = []
    for lnk in lnk_vals:
        tla = lnk - np.log(60.0)
        N_stop = np.interp(-tla, -ln_aH, N_grid) if tla >= ln_k_re else N_re + (ln_k_re - tla)
        def rhs(N, y):
            if N < N_re:
                w = w_fn(N)
                la = np.interp(N, N_grid, ln_aH)
            else:
                w = 1.0 / 3.0
                la = ln_k_re - (N - N_re)
            return [y[1], -1.5 * (1.0 - w) * y[1] - np.exp(2.0 * (lnk - la)) * y[0]]
        sol = solve_ivp(rhs, [0.0, N_stop], [1.0, 0.0], method='DOP853', rtol=1e-8, atol=1e-10)
        hf, hNf = sol.y[0, -1], sol.y[1, -1]
        la_f = np.interp(N_stop, N_grid, ln_aH) if N_stop < N_re else ln_k_re - (N_stop - N_re)
        X_f = np.interp(N_stop, N_grid, X_grid) if N_stop < N_re else 0.0
        amps.append(np.exp(X_f) * ((hNf + hf)**2 + (np.exp(lnk - la_f) * hf)**2))
    return X_grid[0], np.trapezoid(amps, lnk_vals), ana_Cw

def eval_piecewise_05(segs, n_modes=120):
    lnk_re = -sum(0.5 * (1.0 + 3.0 * w) * dN for w, dN in segs)
    ln_k_max = np.log(0.5)
    lnks = np.linspace(lnk_re, ln_k_max, n_modes)
    ode_v = np.trapezoid(eval_exact_transfer(segs, lnks, ic="classical"), lnks)
    # Exact analytic I_C for ln_aH <= ln(0.5)
    N_cur, la_cur = 0.0, 0.0
    Xe = [0.0] * (len(segs) + 1)
    for i in range(len(segs) - 1, -1, -1):
        Xe[i] = Xe[i + 1] + (3.0 * segs[i][0] - 1.0) * segs[i][1]
    ana_v = 0.0
    for i, (w, dN) in enumerate(segs):
        la_next = la_cur - 0.5 * (1.0 + 3.0 * w) * dN
        if la_next < ln_k_max:
            dN_skip = max(0.0, (la_cur - ln_k_max) / (0.5 * (1.0 + 3.0 * w))) if la_cur > ln_k_max else 0.0
            dN_eff = dN - dN_skip
            X_start = Xe[i] - (3.0 * w - 1.0) * dN_skip
            X_end = Xe[i + 1]
            s = 3.0 * w - 1.0
            int_eX = np.exp(X_start) * dN_eff if abs(s) < 1e-12 else (np.exp(X_start) - np.exp(X_end)) / s
            ana_v += C_w(w) * 0.5 * (1.0 + 3.0 * w) * int_eX
        la_cur = la_next
        N_cur += dN
    return ode_v, ana_v

print(f"\n2E. 7-History Tensor Mode Equation Table (k <= 0.5 k_end, X0 = 8.0):")
print(f"  {'History':25s} | {'Exact (k<=0.5)':14s} | {'Local I_C (<=0.5)':17s} | {'Exact/I_C':9s}")
print("  " + "-" * 73)
ode_res = {}
for name, kind, data in [
    ("pure_stiff (w=1)",        "pw",     [(1.0, 4.0)]),
    ("stiff->matter",           "pw",     [(1.0, 6.0), (0.0, 4.0)]),
    ("smooth_stiff->matter",    "smooth", (10.0, lambda n: 0.5 * (1.0 - np.tanh((n - 6.0) / 0.5)))),
    ("oscillatory (w_bar=0.6)", "smooth", (10.0, lambda n: 0.6 + 0.35 * np.sin(2.0 * np.pi * n / 5.0))),
    ("constant (w=0.6)",        "pw",     [(0.6, 10.0)]),
    ("rad->stiff (Sec. V)",     "pw",     [(1.0 / 3.0, 6.0), (1.0, 4.0)]),
    ("matter->stiff (Sec. V)",  "pw",     [(0.0, 4.0), (1.0, 6.0)]),
]:
    if kind == "pw":
        o05, a05 = eval_piecewise_05(data)
    else:
        _, o05, a05 = run_tensor_ode_smooth(data[1], data[0], k_max_frac=0.5, n_modes=65)
    ode_res[name] = o05
    print(f"  {name:25s} | {o05:14.2f} | {a05:17.2f} | {o05/a05:9.4f}")

assert ode_res["pure_stiff (w=1)"] < ode_res["stiff->matter"] < ode_res["smooth_stiff->matter"]
assert ode_res["smooth_stiff->matter"] < ode_res["oscillatory (w_bar=0.6)"] < ode_res["constant (w=0.6)"]
assert ode_res["constant (w=0.6)"] < ode_res["rad->stiff (Sec. V)"] < ode_res["matter->stiff (Sec. V)"]
print(f"  7-history hierarchy verified: constant-w is {ode_res['constant (w=0.6)']/ode_res['stiff->matter']:.2f}x ABOVE stiff->matter; matter->stiff is {ode_res['matter->stiff (Sec. V)']/ode_res['stiff->matter']:.0f}x ABOVE.")

# 2F. Inflationary Background ODE & Full Bunch-Davies QFT Verification (including alternating histories!)
def get_model_potentials(name, alpha):
    if name == 'alpha-E':
        b = np.sqrt(2.0 / (3.0 * alpha))
        V_hat = lambda phi: (1.0 - np.exp(-b * phi))**2
        dlnV  = lambda phi: 2.0 * b * np.exp(-b * phi) / (1.0 - np.exp(-b * phi))
        rhs_sr = 4.0 * 88.0 / (3.0 * alpha) + 2.0
        phi_init = brentq(lambda x: np.exp(x) - x - 1.0 - rhs_sr, 1e-4, 60.0) / b
    elif name == 'alpha-T':
        b = 1.0 / np.sqrt(6.0 * alpha)
        V_hat = lambda phi: np.tanh(b * phi)**2
        dlnV  = lambda phi: 2.0 * b / (np.sinh(b * phi) * np.cosh(b * phi))
        phi_init = np.arccosh(4.0 * 88.0 / (3.0 * alpha) + 1.0) / (2.0 * b)
    elif name == 'RGI':
        V_hat = lambda phi: phi**2 / (alpha + phi**2)
        dlnV  = lambda phi: 2.0 * alpha / (phi * (alpha + phi**2))
        phi_init = brentq(lambda p: p**4 / (8.0 * alpha) + p**2 / 4.0 - 92.0, 0.01, 500.0)
    elif name == 'MHI':
        V_hat = lambda phi: 1.0 - 1.0 / np.cosh(phi / alpha)
        dlnV  = lambda phi: np.sinh(phi / alpha) / (alpha * np.cosh(phi / alpha) * (np.cosh(phi / alpha) - 1.0))
        phi_e_sr = brentq(lambda p: 0.5 * dlnV(p)**2 - 1.0, 1e-5 * alpha, 100.0 * alpha)
        def sr_N(p):
            return quad(lambda x: 1.0 / dlnV(x), phi_e_sr, p, limit=100)[0]
        hi = max(phi_e_sr * 2.0, alpha * 2.0)
        while sr_N(hi) < 92.0:
            hi *= 1.5
        phi_init = brentq(lambda p: sr_N(p) - 92.0, phi_e_sr * 1.01, hi)
    else:
        raise ValueError(name)
    return V_hat, dlnV, phi_init


def solve_bg_ode(name, alpha):
    V_hat, dlnV, phi_init = get_model_potentials(name, alpha)
    def rhs(N, y):
        phi, pi = y
        eps = 0.5 * pi * pi
        if eps >= 2.99 or phi <= 1e-10:
            return [pi, 0.0]
        return [pi, -(3.0 - eps) * (pi + dlnV(phi))]
    def end_ev(N, y):
        return 0.5 * y[1]**2 - 1.0
    end_ev.terminal = True
    end_ev.direction = 1
    sol = solve_ivp(rhs, [0.0, 300.0], [phi_init, -dlnV(phi_init)],
                    events=end_ev, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True)
    assert len(sol.t_events[0]) > 0
    return sol, sol.t_events[0][0], sol.y_events[0][0][0], V_hat, dlnV


def run_bd_qft(sol_inf, N_end_inf, phi_end, V_hat, w_post_fn, N_re, dN_t=0.15, desitter_mode=False):
    H2_end = V_hat(phi_end) / 2.0 if not desitter_mode else 1.0
    N_grid = np.linspace(-25.0, N_re + 3.5, 25001)
    dN = N_grid[1] - N_grid[0]
    eps_grid = np.zeros_like(N_grid)
    ln_H_grid = np.zeros_like(N_grid)
    i0 = np.argmin(np.abs(N_grid - 0.0))
    for i, n in enumerate(N_grid):
        if n <= 0.0:
            if not desitter_mode:
                phi, pi = sol_inf.sol(N_end_inf + n)
                eps = 0.5 * pi**2
                eps_grid[i] = eps
                ln_H_grid[i] = 0.5 * np.log((V_hat(phi) / (3.0 - eps)) / H2_end)
            else:
                eps_grid[i] = 0.0
                ln_H_grid[i] = 0.0
        else:
            w_p = w_post_fn(n) if n < N_re else 1.0 / 3.0
            eps_t = 1.5 * (1.0 + w_p)
            eps_grid[i] = (1.0 + (eps_t - 1.0) * np.tanh(n / dN_t)) if not desitter_mode else (eps_t * np.tanh(n / dN_t))
    for i in range(i0 + 1, len(N_grid)):
        ln_H_grid[i] = ln_H_grid[i - 1] - 0.5 * (eps_grid[i - 1] + eps_grid[i]) * dN
    ln_aH_grid = N_grid + ln_H_grid
    if desitter_mode:
        i_split = i0 + np.argmax(ln_aH_grid[i0:i0 + 5000])
        ln_k_end_true = ln_aH_grid[i_split]
        mask_re = (N_grid >= N_grid[i_split]) & (N_grid <= N_re)
    else:
        i_split = i0
        ln_k_end_true = 0.0
        mask_re = (N_grid >= 0.0) & (N_grid <= N_re)

    eps_re = eps_grid[mask_re]
    dX = 2.0 * eps_re - 4.0
    X_grid_re = np.zeros_like(eps_re)
    X_grid_re[:-1] = np.cumsum(0.5 * (dX[:-1] + dX[1:])[::-1] * dN)[::-1]
    X0 = X_grid_re[0]
    ln_k_re = np.interp(N_re, N_grid, ln_aH_grid)
    ln_aH_inf, N_inf_sub = ln_aH_grid[:i_split + 1], N_grid[:i_split + 1]
    ln_aH_post, N_post = ln_aH_grid[i_split:], N_grid[i_split:]
    floor_val = (4.0 / np.pi) * (np.exp(X0) - 1.0)
    uv_hi = 1.8 if desitter_mode else 1.4
    lnk_vals = np.concatenate([
        np.linspace(ln_k_re, ln_k_end_true - 0.5, 30),
        np.linspace(ln_k_end_true - 0.45, ln_k_end_true + uv_hi, 38 if desitter_mode else 35)
    ])
    omega_ratios = []
    for lnk in lnk_vals:
        t_start_k = lnk - np.log(22.0)
        if t_start_k < ln_aH_inf[0]:
            omega_ratios.append(0.0)
            continue
        N_s = np.interp(t_start_k, ln_aH_inf, N_inf_sub)
        t_stop_k = lnk - np.log(30.0)
        N_e = max(N_grid[i_split] + 4.0 * dN_t + 0.5, np.interp(-t_stop_k, -ln_aH_post, N_post)) if t_stop_k >= ln_aH_post[-1] else N_re + 3.0
        def ode_v(N, y):
            vr, vi, vpr, vpi = y
            eps = np.interp(N, N_grid, eps_grid)
            la = np.interp(N, N_grid, ln_aH_grid)
            w2 = np.exp(2.0 * (lnk - la)) - (2.0 - eps)
            c1 = 1.0 - eps
            return [vpr, vpi, -c1 * vpr - w2 * vr, -c1 * vpi - w2 * vi]
        eps0 = np.interp(N_s, N_grid, eps_grid)
        kap0 = np.exp(lnk - np.interp(N_s, N_grid, ln_aH_grid))
        om0 = np.sqrt(kap0**2 - (2.0 - eps0))
        amp0 = (kap0 / om0)**0.5
        sol = solve_ivp(ode_v, [N_s, N_e], [amp0, 0.0, 0.0, -amp0 * om0], method='DOP853', rtol=1e-7, atol=1e-9)
        vr, vi, vpr, vpi = sol.y[:, -1]
        kap_f = np.exp(lnk - np.interp(N_e, N_grid, ln_aH_grid))
        beta2 = max(0.25 * ((vpr**2 + vpi**2) / kap_f**2 + (vr**2 + vi**2)) - 0.5, 0.0)
        omega_ratios.append(4.0 * np.exp(4.0 * (lnk - ln_k_end_true) + X0) * beta2)
    omega_ratios = np.array(omega_ratios)
    bd_all = np.trapezoid(omega_ratios, lnk_vals)
    bd_le1 = np.trapezoid(omega_ratios[lnk_vals <= ln_k_end_true], lnk_vals[lnk_vals <= ln_k_end_true])
    return X0, bd_all, bd_le1, floor_val

sol_staro, Nend_staro, phiend_staro, V_staro, dlnV_staro = solve_bg_ode('alpha-E', 1.0)

print("\n2F. Smooth de Sitter -> Pure Kination BD QFT (all k vs k <= k_end):")
for dNt_ds in [0.05, 0.15, 0.30, 0.60]:
    X0, bda, bdl, flr = run_bd_qft(sol_staro, Nend_staro, phiend_staro, V_staro, lambda n: 1.0, 5.0, dN_t=dNt_ds, desitter_mode=True)
    print(f"  Smooth dS -> w=1 (dN_t={dNt_ds:.2f}): X0={X0:.3f} | BD_all/Floor={bda/flr:.3f} | BD(k<=k_end)/Floor={bdl/flr:.3f}")
    assert bda / flr > 2.5

def find_sw(kind, N_re, X0_target, dN_t=0.15):
    def get_X0(p):
        Ng = np.linspace(0.0, p if kind == 'pure' else N_re, 8001)
        if kind == 'pure':
            wp = np.ones_like(Ng)
        elif kind == 'sm':
            wp = np.where(Ng < p, 1.0, 0.0)
        elif kind == 'ms':
            wp = np.where(Ng < p, 0.0, 1.0)
        else:
            wp = np.full_like(Ng, p)
        eps = 1.0 + (1.5 * (1.0 + wp) - 1.0) * np.tanh(Ng / dN_t)
        return np.trapezoid(2.0 * eps - 4.0, Ng)
    if kind == 'const':
        return brentq(lambda x: get_X0(x) - X0_target, 0.35, 0.99)
    return brentq(lambda x: get_X0(x) - X0_target, 0.5, N_re - 0.5)

dNt_bd = 0.15
p_pure = find_sw('pure', 10.0, 8.0, dNt_bd)
p_sm   = find_sw('sm',   10.0, 8.0, dNt_bd)
p_con  = find_sw('const',10.0, 8.0, dNt_bd)
p_ms   = find_sw('ms',   10.0, 8.0, dNt_bd)

print("\nFull Bunch-Davies QFT on Numerical Starobinsky Background (dN_t=0.15, including Reviewer Alternating Cases):")
bd_vals = {}
for lbl, nr, wf in [
    ("pure_stiff",              p_pure, lambda n: 1.0),
    ("stiff->matter",           10.0,   lambda n, t=p_sm: 1.0 if n < t else 0.0),
    ("constant",                10.0,   lambda n, w=p_con: w),
    ("matter->stiff",           10.0,   lambda n, t=p_ms: 0.0 if n < t else 1.0),
    ("alt_(1,3.0)/(-0.3,0.7)x2", 7.4,   lambda n: 1.0 if (n % 3.7) < 3.0 else -0.3),
    ("alt_(1,0.5)/(-0.3,0.2)x10",7.0,   lambda n: 1.0 if (n % 0.7) < 0.5 else -0.3),
]:
    X0, bda, bdl, flr = run_bd_qft(sol_staro, Nend_staro, phiend_staro, V_staro, wf, nr, dN_t=dNt_bd)
    bd_vals[lbl] = (bda, bdl, flr)
    print(f"  {lbl:26s}: X0={X0:.3f} | BD_all={bda:10.1f} | BD(k<=k_end)={bdl:10.1f} | Floor={flr:7.1f} | BD_all/Floor={bda/flr:6.2f} | BD_le1/Floor={bdl/flr:5.2f}")

assert bd_vals["stiff->matter"][0] < bd_vals["constant"][0] < bd_vals["matter->stiff"][0]
assert bd_vals["stiff->matter"][1] < bd_vals["constant"][1] < bd_vals["matter->stiff"][1]
for lbl, (bda, bdl, flr) in bd_vals.items():
    assert bda > 3.5 * flr and bdl > 2.2 * flr

for dNt_s in [0.30, 0.60]:
    X0, bda, bdl, flr = run_bd_qft(sol_staro, Nend_staro, phiend_staro, V_staro, lambda n: 1.0, 4.5, dN_t=dNt_s)
    print(f"  smooth dN_t={dNt_s:.2f}: X0={X0:.3f} | BD_all/Floor={bda/flr:.2f} | BD(k<=k_end)/Floor={bdl/flr:.2f}")
    assert bda > 4.0 * flr and bdl > 2.5 * flr

print("\nMulti-Family Bunch-Davies QFT Verification (smooth dN_t=0.25 -> pure kination, N_re=4.5):")
bd_fam_ratios, bd_fam_le1 = [], []
for mname_bd, a_bd in [('alpha-E', 1.0), ('alpha-E', 10.0), ('alpha-E', 30.0),
                       ('alpha-T', 1.0), ('alpha-T', 10.0), ('MHI', 1.2), ('RGI', 1.0)]:
    sol_m, Nend_m, phiend_m, V_m, _ = solve_bg_ode(mname_bd, a_bd)
    X0, bda, bdl, flr = run_bd_qft(sol_m, Nend_m, phiend_m, V_m, lambda n: 1.0, 4.5, dN_t=0.25)
    r_all, r_le1 = bda / flr, bdl / flr
    dN_tight = 0.25 * np.log(r_all)
    bd_fam_ratios.append(r_all); bd_fam_le1.append(r_le1)
    print(f"  {mname_bd:7s}({a_bd:4.1f}): X0={X0:.3f} | BD_all/Floor={r_all:5.2f} | BD(k<=k_end)/Floor={r_le1:5.2f} | dN_*_BD=-{dN_tight:.3f}")
    if mname_bd != 'RGI':
        assert r_all > 4.0
assert 3.7 < min(bd_fam_ratios) < 3.9 and 6.1 < max(bd_fam_ratios) < 6.5
assert 2.2 < min(bd_fam_le1) < 2.4 and 4.8 < max(bd_fam_le1) < 5.2
print(f"  Range across all 4 families: BD_all/Floor = {min(bd_fam_ratios):.2f}--{max(bd_fam_ratios):.2f}x "
      f"(k<=k_end: {min(bd_fam_le1):.2f}--{max(bd_fam_le1):.2f}x; tightens N_*^max by {0.25*np.log(min(bd_fam_ratios)):.2f}--{0.25*np.log(max(bd_fam_ratios)):.2f} e-folds).")

# ============================================================================
# BLOCK 3: 2025-2026 Delta N_eff Bounds & Exact Theorem 3 (for I_C[w])
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 3: 2025-2026 Delta N_eff Bounds & Exact Theorem 3 Expansion Ceiling (I_C[w])")
print("=" * 78)

neff_datasets = [
    ("SO goal (sigma=0.05, fid SM)",    3.044, 0.05),
    ("CMB-SPA (2506.20707)",            2.82,  0.12),
    ("P-ACT-LB + D + He (2503.14454)",  2.89,  0.11),
    ("P-ACT-LB DR1 (2503.14454)",       2.86,  0.13),
    ("P-ACT-LB DR2 (2503.14454)",       2.92,  0.12),
    ("Planck 2018 + BAO",               2.99,  0.17),
]
dneff_ub = {}
for name, mu, sig in neff_datasets:
    ub95 = bayesian_dneff_ub(mu, sig, 0.95)
    dneff_ub[name] = ub95
    K_val = np.log(T0_GEV / K_PIVOT_GEV) + 0.25 * np.log(CONST_THM3 * ub95 / g_w(1.0))
    f_end_max = (T0_GEV / (2.0 * np.pi * HBAR_GEV_S)) * (CONST_THM3 * ub95 / g_w(1.0))**0.25
    print(f"  {name:32s}: dNeff < {ub95:.4f} (95%) | K = {K_val:.4f} | f_end^max = {f_end_max:.3e} Hz")

K_bbn40 = np.log(T0_GEV / K_PIVOT_GEV) + 0.25 * np.log(CONST_THM3 * 0.40 / g_w(1.0))
f_bbn40 = (T0_GEV / (2.0 * np.pi * HBAR_GEV_S)) * (CONST_THM3 * 0.40 / g_w(1.0))**0.25
print(f"  {'BBN conservative (2606.28502)':32s}: dNeff < 0.4000       | K = {K_bbn40:.4f} | f_end^max = {f_bbn40:.3e} Hz")

DNEFF_ACT_BBN = dneff_ub["P-ACT-LB + D + He (2503.14454)"]
DNEFF_CMBSPA  = dneff_ub["CMB-SPA (2506.20707)"]
DNEFF_SO      = dneff_ub["SO goal (sigma=0.05, fid SM)"]

dNeff_extra_demo = 0.05
dN_extra_shift = 0.25 * np.log(1.0 - dNeff_extra_demo / DNEFF_ACT_BBN)
assert dN_extra_shift < -0.10
print(f"  Conservativeness check (preheating/oscillon GWs or dark rad dNeff_extra={dNeff_extra_demo:.2f}): "
      f"tightens N_*^max by {dN_extra_shift:+.4f} e-folds (< 0).")

# ============================================================================
# BLOCK 4: Multi-Model Solver, Exact Theorem 3 Cancellation Check & (w_bar, T_re)
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 4: Exact Cancellation Check & Starobinsky (w_bar, T_re) Exclusion Plane")
print("=" * 78)

@lru_cache(maxsize=None)
def make_model_evaluator(name, alpha, A_s=A_S_PLANCK):
    sol, N_end, phi_end, V_hat, dlnV = solve_bg_ode(name, alpha)
    Vhat_end = V_hat(phi_end)

    def eval_N(Nstar, gr_re=106.75, gs_re=106.75):
        N_ev = N_end - Nstar
        phi_s, pi_s = sol.sol(N_ev)
        eps1 = 0.5 * pi_s**2
        dpi = -(3.0 - eps1) * (pi_s + dlnV(phi_s))
        eps2 = 2.0 * dpi / pi_s
        dN_h = 1e-4
        p_p, pi_p = sol.sol(N_ev + dN_h)
        p_m, pi_m = sol.sol(N_ev - dN_h)
        e1_p, e1_m = 0.5 * pi_p**2, 0.5 * pi_m**2
        e2_p = -2.0 * (3.0 - e1_p) * (1.0 + dlnV(p_p) / pi_p)
        e2_m = -2.0 * (3.0 - e1_m) * (1.0 + dlnV(p_m) / pi_m)
        eps3 = (np.log(abs(e2_p)) - np.log(abs(e2_m))) / (2.0 * dN_h)

        ns = 1.0 - 2.0 * eps1 - eps2 - 2.0 * eps1**2 - (2.0 * C_SL + 3.0) * eps1 * eps2 - C_SL * eps2 * eps3
        r  = 16.0 * eps1 * (1.0 + C_SL * eps2)
        corr_As = 1.0 - 2.0 * (C_SL + 1.0) * eps1 - C_SL * eps2
        H2_s_MP2 = 8.0 * np.pi**2 * eps1 * A_s / corr_As
        H_star = np.sqrt(H2_s_MP2) * M_PL
        V0_MP4 = H2_s_MP2 * (3.0 - eps1) / V_hat(phi_s)
        H2_e_MP2 = V0_MP4 * Vhat_end / 2.0
        H_end = np.sqrt(H2_e_MP2) * M_PL
        rho_end = 3.0 * M_PL**2 * H_end**2
        N_inst_rhs = (np.log(H_star / K_PIVOT_GEV)
                      + (1.0 / 3.0) * np.log(G_S0 / gs_re)
                      + 0.25 * np.log(np.pi**2 * gr_re / 30.0)
                      + np.log(T0_GEV / rho_end**0.25))
        return {
            'Nstar': Nstar, 'ns': ns, 'r': r, 'H_star': H_star, 'H_end': H_end,
            'rho_end': rho_end, 'V0_MP4': V0_MP4, 'N_inst_rhs': N_inst_rhs,
            'T_re_max': (30.0 * rho_end / (np.pi**2 * gr_re))**0.25,
            'ln_H_ratio': 0.5 * np.log(H2_s_MP2 / H2_e_MP2),
            'H_ratio_sq': H2_s_MP2 / H2_e_MP2,
        }

    N_inst = brentq(lambda N: N - eval_N(N)['N_inst_rhs'], 42.0, 66.0)
    info_inst = eval_N(N_inst)

    def solve_causal_max(dneff_max, w_max=1.0, pt_boost=1.0, gr_override=None):
        """Self-consistent max N_* under local I_C[w] (or rescaled by prefactor eta = pt_boost)."""
        def eval_at_T(N, T_re):
            gr, gs = g_sm(T_re) if gr_override is None else (gr_override, gr_override)
            d = eval_N(N, gr_re=gr, gs_re=gs)
            Cg = (8.0 / 7.0) * (11.0 / 4.0)**(4.0 / 3.0) * (gr / 2.0) * (G_S0 / gs)**(4.0 / 3.0)
            lnR_gw = 0.25 * np.log(1.0 + (12.0 * np.pi**2 * M_PL**2 * dneff_max) / (Cg * g_w(w_max) * pt_boost * d['H_end']**2))
            rho_r = (np.pi**2 / 30.0) * gr * T_re**4
            lnR_kin = (3.0 * w_max - 1.0) / (12.0 * (1.0 + w_max)) * np.log(d['rho_end'] / rho_r)
            return d, lnR_gw, lnR_kin

        def resid_gw(N):
            d, lnR_gw, _ = eval_at_T(N, 1e6)
            return (N - d['N_inst_rhs']) - lnR_gw
        N_gw = brentq(resid_gw, N_inst, min(N_end - 2.0, 78.0))
        _, lnR_gw_b, lnR_kin_b = eval_at_T(N_gw, T_BBN_GEV)
        if lnR_kin_b < lnR_gw_b:
            def resid_bbn(N):
                d, _, lnR_k = eval_at_T(N, T_BBN_GEV)
                return (N - d['N_inst_rhs']) - lnR_k
            N_sol = brentq(resid_bbn, N_inst, min(N_end - 2.0, 78.0))
            d_sol, _, lnR_sol = eval_at_T(N_sol, T_BBN_GEV)
            return N_sol, lnR_sol, d_sol['ns'], d_sol['r'], d_sol['H_end'], T_BBN_GEV, 'BBN'
        lt_opt = brentq(lambda lt: eval_at_T(N_gw, 10.0**lt)[2] - eval_at_T(N_gw, 10.0**lt)[1],
                        np.log10(T_BBN_GEV), 15.3)
        T_opt = 10.0**lt_opt
        d_sol, lnR_sol, _ = eval_at_T(N_gw, T_opt)
        return N_gw, lnR_sol, d_sol['ns'], d_sol['r'], d_sol['H_end'], T_opt, 'GW'

    return info_inst, solve_causal_max, eval_N

_, sm_s1, ev_s1 = make_model_evaluator('alpha-E', 1.0, A_s=A_S_PLANCK)
_, sm_s2, _     = make_model_evaluator('alpha-E', 1.0, A_s=A_S_ACT)
r_p106 = sm_s1(DNEFF_ACT_BBN, w_max=1.0, gr_override=106.75)
r_p10  = sm_s1(DNEFF_ACT_BBN, w_max=1.0, gr_override=10.75)
r_p228 = sm_s1(DNEFF_ACT_BBN, w_max=1.0, gr_override=228.75)
r_act  = sm_s2(DNEFF_ACT_BBN, w_max=1.0, gr_override=106.75)

K_act = np.log(T0_GEV / K_PIVOT_GEV) + 0.25 * np.log(CONST_THM3 * DNEFF_ACT_BBN / g_w(1.0))
N_thm3_direct = K_act + ev_s1(r_p106[0])['ln_H_ratio']
assert abs(r_p106[0] - r_p10[0]) < 1e-8
assert abs(r_p106[0] - r_p228[0]) < 1e-8
assert abs(r_p106[0] - r_act[0]) < 1e-8
assert abs(r_p106[0] - N_thm3_direct) < 1e-8
print("Theorem 3 exact cancellation verified to <1e-8 across g_* in {10.75, 106.75, 228.75} and A_s in {2.10, 2.138}e-9:")
print(f"  Starobinsky N_*^max = {r_p106[0]:.6f}, K + ln(H*/H_end) = {N_thm3_direct:.6f}, ns^max = {r_p106[2]:.5f}, r_min = {r_p106[3]*1e3:.4f}e-3")
cg_ratio = C_g(T_BBN_GEV) / C_g(1.0e4)
assert abs(cg_ratio - 2.150) < 1e-3
print(f"  SM thermodynamics boost C_g(T_BBN=5.96 MeV) / C_g(T>=10 TeV) = {cg_ratio:.4f}x")

def solve_N_wT(w_bar, T_re, eval_fn, use_sm_g=True):
    gr, gs = g_sm(T_re) if use_sm_g else (106.75, 106.75)
    rho_re = (np.pi**2 / 30.0) * gr * T_re**4
    def resid(N):
        d = eval_fn(N, gr_re=gr, gs_re=gs)
        lnR = (3.0 * w_bar - 1.0) / (12.0 * (1.0 + w_bar)) * np.log(d['rho_end'] / rho_re)
        return N - (d['N_inst_rhs'] + lnR)
    N_s = brentq(resid, 40.0, 75.0)
    d = eval_fn(N_s, gr_re=gr, gs_re=gs)
    lnR = (3.0 * w_bar - 1.0) / (12.0 * (1.0 + w_bar)) * np.log(d['rho_end'] / rho_re)
    N_re = (1.0 / (3.0 * (1.0 + w_bar))) * np.log(d['rho_end'] / rho_re)
    return N_s, lnR, N_re, d


def dneff_wT(w_bar, T_re, eval_fn, mode='const', use_sm_g=True):
    N_s, lnR, N_re, d = solve_N_wT(w_bar, T_re, eval_fn, use_sm_g=use_sm_g)
    X0 = 4.0 * lnR
    Cg = C_g(T_re, fixed_high_T=(not use_sm_g))
    pref = Cg * (d['H_end']**2 / (12.0 * np.pi**2 * M_PL**2))
    if mode == 'const':
        I_val = g_w(w_bar) * (np.exp(X0) - 1.0)
    elif mode == 'stiff_first':
        N2 = N_re * (1.0 - w_bar)
        I_val = g_w(1.0) * (np.exp(X0) - np.exp(-N2)) + C_w(0.0) * 0.5 * (1.0 - np.exp(-N2))
    elif mode == 'matter_first':
        Ns = N_re * w_bar
        X_pk = 2.0 * Ns
        I_val = C_w(0.0) * 0.5 * (np.exp(X_pk) - np.exp(X0)) + g_w(1.0) * (np.exp(X_pk) - 1.0)
    return pref * I_val


def Tmin_w(w_bar, dneff_max, eval_fn, mode='const', use_sm_g=True):
    if dneff_wT(w_bar, T_BBN_GEV, eval_fn, mode=mode, use_sm_g=use_sm_g) <= dneff_max:
        return T_BBN_GEV, False
    lt = brentq(lambda x: np.log(dneff_wT(w_bar, 10.0**x, eval_fn, mode=mode, use_sm_g=use_sm_g)) - np.log(dneff_max),
                np.log10(T_BBN_GEV), 15.0)
    return 10.0**lt, True

print("\nStarobinsky (alpha=1) T_re^min(w_bar) [GeV] under I_C[w] for P-ACT-LB-DHe (dNeff < 0.1374), T_BBN = 5.96 MeV:")
print(f"{'w_bar':6s} | {'Const (g=106.75)':18s} | {'Const (SM g*)':18s} | {'Stiff->m (SM)':18s} | {'Const/S->m':10s} | {'M->stiff (SM)':18s}")
print("-" * 101)
for wb in [0.55, 0.58, 0.60, 0.65, 0.70, 0.80, 0.90, 1.00]:
    t1, f1 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'const', False)
    t2, f2 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'const', True)
    t3, f3 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'stiff_first', True)
    t4, f4 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'matter_first', True)
    if wb < 1.0 and f2 and f3:
        assert t3 < t2 < t4
    print(f"{wb:6.2f} | {t1:12.3e}{'' if f1 else ' (BBN)':6s} | {t2:12.3e}{'' if f2 else ' (BBN)':6s} | {t3:12.3e}{'' if f3 else ' (BBN)':6s} | {t2/t3:10.2f} | {t4:12.3e}{'' if f4 else ' (BBN)':6s}")

for lbl, mode, smg, dn in [
    ("const, g=106.75, dNeff=0.17",       'const',       False, 0.17),
    ("const, SM g*, dNeff=0.1374",        'const',       True,  DNEFF_ACT_BBN),
    ("stiff->m, SM g*, dNeff=0.1374",     'stiff_first', True,  DNEFF_ACT_BBN),
    ("stiff->m, SM g*, dNeff=0.40",       'stiff_first', True,  0.40),
]:
    wc = brentq(lambda wb: dneff_wT(wb, T_BBN_GEV, ev_s1, mode=mode, use_sm_g=smg) - dn, 0.35, 0.95)
    print(f"  w_crit (T_GW = 5.96 MeV) [{lbl:34s}]: w_crit = {wc:.4f}")

# ============================================================================
# BLOCK 5: Multi-Model Ceilings & Global BK18/ACT Maxima Over All alpha (I_C[w])
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 5: Multi-Model Ceilings (I_C[w]) & Global alpha-Maxima")
print("=" * 78)

for a_chk, ns_cls, N_cls in [(0.1, 0.9638, 55.0), (1.0, 0.9653, 55.7), (10.0, 0.9678, 56.5)]:
    ii, _, _ = make_model_evaluator('alpha-E', a_chk, A_s=A_S_PLANCK)
    assert abs(ii['ns'] - ns_cls) < 1e-4
    assert abs(ii['Nstar'] - N_cls) < 0.05
print("Validation vs Carrion et al. (2611.31285) CLASS exact mode-by-mode spectra: agrees to <1e-4 in n_s!")

print(f"\n{'Model':13s} | {'N_inst':6s} {'ns_i':6s} {'r_i*1e3':7s} | {'ACT+BBN (0.1374)':38s} | {'BBN (0.40)':21s}")
print("-" * 104)
rep_models = [
    ('alpha-E', 0.1), ('alpha-E', 1.0), ('alpha-E', 3.0), ('alpha-E', 10.0), ('alpha-E', 36.56),
    ('alpha-T', 0.1), ('alpha-T', 1.0), ('alpha-T', 3.0), ('alpha-T', 10.0), ('alpha-T', 18.67),
    ('MHI',     0.5), ('MHI',     1.2), ('MHI',     2.2), ('MHI',      4.09),
    ('RGI',     0.5), ('RGI',     1.0), ('RGI',     4.0), ('RGI',     10.0),
]
for mname, a in rep_models:
    ii, sm, _ = make_model_evaluator(mname, a, A_s=A_S_PLANCK)
    r1 = sm(DNEFF_ACT_BBN, w_max=1.0)
    r3 = sm(0.40, w_max=1.0)
    lbl = f"{mname}({a:g})"
    s1 = f"N<{r1[0]:5.2f} lnR<{r1[1]:4.2f} ns<{r1[2]:.5f} r={r1[3]*1e3:5.2f}"
    s3 = f"N<{r3[0]:5.2f} ns<{r3[2]:.5f}"
    print(f"{lbl:13s} | {ii['Nstar']:6.2f} {ii['ns']:6.4f} {ii['r']*1e3:7.2f} | {s1:38s} | {s3:21s}")

print("\nGlobal max n_s across ALL alpha with r <= 0.038 (and r <= 0.036) under I_C[w]:")
global_max = {}
for mname, a_lo, a_hi in [('alpha-E', 1.0, 42.0), ('alpha-T', 1.0, 22.0), ('MHI', 0.5, 9.0)]:
    for r_lim in [0.036, 0.038]:
        for dn_lbl, dn in [('ACT+BBN', DNEFF_ACT_BBN), ('BBN0.40', 0.40)]:
            if mname in ('alpha-E', 'alpha-T'):
                a_opt = brentq(lambda a: make_model_evaluator(mname, a)[1](dn, 1.0)[3] - r_lim, a_lo, a_hi, xtol=1e-3)
            else:
                def neg_ns(la):
                    r_out = make_model_evaluator(mname, 10.0**la)[1](dn, 1.0)
                    return -r_out[2] if r_out[3] <= r_lim else 10.0 + r_out[3]
                res = minimize_scalar(neg_ns, bounds=(np.log10(2.0), np.log10(7.5)), method='bounded')
                a_opt = 10.0**res.x
            r_out = make_model_evaluator(mname, a_opt)[1](dn, 1.0)
            r_bd  = make_model_evaluator(mname, a_opt)[1](dn, 1.0, pt_boost=4.0)
            r_05  = make_model_evaluator(mname, a_opt)[1](dn, 1.0, pt_boost=0.5)
            global_max[(mname, r_lim, dn_lbl)] = (a_opt, r_out, r_bd, r_05)
            print(f"  {mname:8s} r<={r_lim:.3f} [{dn_lbl:7s}]: a={a_opt:6.2f}, N<{r_out[0]:5.2f}, ns<{r_out[2]:.5f} (BD4x<{r_bd[2]:.5f}, eta=0.5<{r_05[2]:.5f}), r={r_out[3]*1e3:5.2f}e-3")

assert global_max[('alpha-T', 0.038, 'ACT+BBN')][1][2] < 0.9688
assert global_max[('alpha-E', 0.038, 'ACT+BBN')][1][2] < 0.9722
assert global_max[('MHI',     0.038, 'ACT+BBN')][1][2] < 0.9722

print("\nStarobinsky (alpha=1) Ceiling vs w_max under I_C[w] (dNeff < 0.1374):")
ii_s, sm_s, _ = make_model_evaluator('alpha-E', 1.0, A_s=A_S_PLANCK)
for k_lbl, wmax in [('k=4 (w=1/3)', 1.0/3.0), ('k=6 (w=0.50)', 0.50), ('k=8 (w=0.60)', 0.60),
                    ('k=10 (w=2/3)', 2.0/3.0), ('k=14 (w=0.75)', 0.75), ('k=18 (w=0.80)', 0.80), ('k->inf (w=1.00)', 1.00)]:
    if wmax <= 1.0 / 3.0 + 1e-9:
        print(f"  {k_lbl:16s}: N_max={ii_s['Nstar']:5.2f} | lnR=0.00 | ns_max={ii_s['ns']:.5f} | T_opt=instantaneous")
    else:
        Nm, lnRm, nsm, rm, _, Topt, cap = sm_s(DNEFF_ACT_BBN, w_max=wmax)
        print(f"  {k_lbl:16s}: g={g_w(wmax):5.3f} | N_max={Nm:5.2f} | lnR={lnRm:4.2f} | ns_max={nsm:.5f} | T_opt={Topt:.2e} GeV ({cap})")

# ============================================================================
# BLOCK 6: Minimum Gaussian Tensions (I_C[w] & Mode-Equation Prefactor Sensitivity)
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 6: Minimum Gaussian Tensions (I_C[w], BD 4x, & Prefactor Sensitivity eta)")
print("=" * 78)

def min_tension_for_family(mname, agrid, nsm_o, nss_o, rm_o, rs_o, r95, dn_o, allow_stiff=True, pt_boost=1.0):
    gr_b, gs_b = g_sm(T_BBN_GEV)
    rho_b = (np.pi**2 / 30.0) * gr_b * T_BBN_GEV**4

    def eval_alpha(a_val):
        ii, sm, ev = make_model_evaluator(mname, float(a_val), A_s=A_S_PLANCK)
        N_lo = brentq(lambda N: N - (ev(N, gr_b, gs_b)['N_inst_rhs'] - (1.0/12.0)*np.log(ev(N, gr_b, gs_b)['rho_end']/rho_b)), 32.0, ii['Nstar'])
        N_hi = sm(dn_o, w_max=1.0, pt_boost=pt_boost)[0] if allow_stiff else ii['Nstar']

        def obj(N_t):
            d = ev(N_t)
            if rm_o is None:
                if d['r'] > r95 + 1e-6:
                    return 1e8 + 1e6 * (d['r'] - r95)
                return ((d['ns'] - nsm_o) / nss_o)**2
            return ((d['ns'] - nsm_o) / nss_o)**2 + ((d['r'] - rm_o) / rs_o)**2

        res = minimize_scalar(obj, bounds=(N_lo, N_hi), method='bounded', options={'xatol': 1e-4})
        best_a = (1e9, float(a_val), 0.0, 0.0)
        for N_cand in (N_lo, N_hi, res.x):
            c2 = obj(N_cand)
            if c2 < best_a[0]:
                d = ev(N_cand)
                best_a = (c2, float(a_val), d['ns'], d['r'])
        return best_a

    best = (1e9, 0.0, 0.0, 0.0)
    best_idx = 0
    for idx, a in enumerate(agrid):
        cand = eval_alpha(a)
        if cand[0] < best[0]:
            best = cand
            best_idx = idx
    if len(agrid) > 1 and best[0] > 1e-10:
        lo_a = float(agrid[max(0, best_idx - 1)])
        hi_a = float(agrid[min(len(agrid) - 1, best_idx + 1)])
        if hi_a > lo_a * (1.0 + 1e-4):
            res_a = minimize_scalar(lambda la: eval_alpha(10.0**la)[0],
                                    bounds=(np.log10(lo_a), np.log10(hi_a)),
                                    method='bounded', options={'xatol': 1e-3})
            cand_ref = eval_alpha(10.0**res_a.x)
            if cand_ref[0] < best[0]:
                best = cand_ref
    return np.sqrt(best[0]), best[1], best[2], best[3]

obs_benchmarks = [
    ("P-ACT-LB2-BK18 (2503.14454)", 0.9752, 0.0030, None,   None,   0.038, DNEFF_ACT_BBN),
    ("CMB-SPA+DESI (2512.05108)",   0.9737, 0.0025, None,   None,   0.038, DNEFF_CMBSPA),
    ("CMB-SPA v2 (2506.20707)",     0.9679, 0.0033, None,   None,   0.036, DNEFF_CMBSPA),
    ("SO(opt.)C (2606.12519)",      0.9710, 0.0020, 0.0036, 0.0007, 1.0,   DNEFF_SO),
    ("SO(opt.)D (2606.12519)",      0.9740, 0.0020, 0.0036, 0.0007, 1.0,   DNEFF_SO),
    ("SO(pess.)D (2606.12519)",     0.9740, 0.0020, 0.0036, 0.0012, 1.0,   DNEFF_ACT_BBN),
    ("SO+Euclid D (sig_ns=0.00085)",0.9740, 0.00085,0.0036, 0.0007, 1.0,   DNEFF_SO),
]

families = [
    ("Starobinsky (a=1)", 'alpha-E', [1.0]),
    ("alpha-E (free a)",  'alpha-E', np.array([0.1, 0.5, 1.0, 1.25, 1.35, 1.45, 1.6, 1.8, 2.0, 3.0, 5.0, 10.0, 20.0, 30.0, 36.50, 36.55])),
    ("alpha-T (free a)",  'alpha-T', np.array([0.1, 0.5, 0.9, 1.0, 1.15, 1.25, 1.35, 2.0, 5.0, 10.0, 15.0, 18.60, 18.66])),
    ("MHI (free a)",      'MHI',     np.array([0.3, 0.8, 1.2, 1.35, 1.45, 1.6, 1.75, 2.0, 3.0, 4.09, 6.0, 7.2])),
    ("RGI (free a)",      'RGI',     np.array([0.1, 0.3, 0.5, 0.7, 0.85, 0.90, 1.0, 1.15, 1.25, 1.5, 2.5, 5.0, 10.0])),
]

so_d_tensions = {}
for oname, nsm_o, nss_o, rm_o, rs_o, r95, dn_o in obs_benchmarks:
    print(f"\n--- {oname} ---")
    for flbl, mname, agrid in families:
        s_ns, a_ns, ns_ns, r_ns = min_tension_for_family(mname, agrid, nsm_o, nss_o, rm_o, rs_o, r95, dn_o, allow_stiff=False)
        s_ca, a_ca, ns_ca, r_ca = min_tension_for_family(mname, agrid, nsm_o, nss_o, rm_o, rs_o, r95, dn_o, allow_stiff=True, pt_boost=1.0)
        s_bd, a_bd, ns_bd, r_bd = min_tension_for_family(mname, agrid, nsm_o, nss_o, rm_o, rs_o, r95, dn_o, allow_stiff=True, pt_boost=4.0)
        print(f"  {flbl:18s} | w<=1/3: {s_ns:5.2f}sig (ns={ns_ns:.4f}) | I_C[w] Floor: {s_ca:5.2f}sig (ns={ns_ca:.4f}, r={r_ca*1e3:5.2f}e-3, a={a_ca:5.2f}) | BD 4x: {s_bd:5.2f}sig")
        if oname == "SO(opt.)D (2606.12519)":
            so_d_tensions[flbl] = (s_ca, s_bd)
        if oname in ("SO(opt.)C (2606.12519)", "SO(opt.)D (2606.12519)") and flbl == "RGI (free a)":
            assert s_ca < 0.01

assert so_d_tensions["alpha-T (free a)"][0] > 2.90
assert so_d_tensions["Starobinsky (a=1)"][0] > 2.75
assert so_d_tensions["alpha-E (free a)"][0] > 2.35
assert so_d_tensions["MHI (free a)"][0] > 2.19

# Explicit sensitivity check to hypothetical exact-mode prefactor rescaling eta = I_exact / I_C in {0.50, 0.880, 1.00, 4.00}
print("\nPrefactor Sensitivity Check: Effect of Rescaling Floor by eta = I_exact / I_C (dN_* = -0.25 ln eta):")
for eta_lbl, eta_val in [("eta=0.50 (hypothetical 2x drop)", 0.50),
                         ("eta=0.880 (sharp dS BD k<=k_end)", 0.88007),
                         ("eta=1.000 (Theorem 1 I_C floor)", 1.00),
                         ("eta=4.000 (plateau BD QFT cal.)", 4.00)]:
    dN_eta = -0.25 * np.log(eta_val)
    r_st = sm_s1(DNEFF_ACT_BBN, w_max=1.0, pt_boost=eta_val)
    t_act_st = (0.9752 - r_st[2]) / 0.0030
    t_act_aT = min_tension_for_family('alpha-T', families[2][2], 0.9752, 0.0030, None, None, 0.038, DNEFF_ACT_BBN, True, eta_val)[0]
    t_soD_aT = min_tension_for_family('alpha-T', families[2][2], 0.9740, 0.0020, 0.0036, 0.0007, 1.0, DNEFF_SO, True, eta_val)[0]
    t_soD_st = min_tension_for_family('alpha-E', [1.0],          0.9740, 0.0020, 0.0036, 0.0007, 1.0, DNEFF_SO, True, eta_val)[0]
    print(f"  {eta_lbl:34s} | dN*={dN_eta:+.4f} | Staro ns<={r_st[2]:.5f} (ACT {t_act_st:.2f}sig, SO-D {t_soD_st:.2f}sig) | alpha-T (ACT {t_act_aT:.2f}sig, SO-D {t_soD_aT:.2f}sig)")

# ============================================================================
# BLOCK 7: Microphysical Mechanisms (Gravitational, Heavy-Neutrino 1104.2750, Scalar Kination 2501.17226)
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 7: Microphysical Reheating Benchmarks & Two-Stage Kination -> N_1 Decay")
print("=" * 78)

for lbl, w_b, T_r in [
    ("Starobinsky grav decay (1 scalar, w=0)", 0.0, 2.0e9),
    ("Starobinsky grav decay (4 Higgs, w=0)",  0.0, 4.0e9),
    ("Heavy-neutrino 1104.2750 (w=0)",         0.0, 1.0e10),
    ("Instantaneous reheating (N_re=0)",       0.0, ii_s['T_re_max']),
]:
    Ns, lnR, Nre, d = solve_N_wT(w_b, T_r, ev_s1, use_sm_g=True)
    print(f"  {lbl:39s}: T={T_r:.1e} GeV | lnR={lnR:+5.2f} | N*={Ns:5.2f} | ns={d['ns']:.5f} | vs ACT: {(0.9752-d['ns'])/0.0030:.2f}sig | vs SPAv2: {(0.9679-d['ns'])/0.0033:.2f}sig")

T_nu = 1.0e10
gr_nu, gs_nu = g_sm(T_nu)
rho_nu = (np.pi**2 / 30.0) * gr_nu * T_nu**4
print("\nTwo-stage Kination (w=1) -> Heavy-Neutrino Domination (w=0, T_re = 1e10 GeV):")
for frac_k in [0.0, 0.25, 0.50, 0.75, 1.0]:
    def res_2s(N):
        d = ev_s1(N, gr_nu, gs_nu)
        L = np.log(d['rho_end'] / rho_nu)
        N1 = frac_k * L / 6.0
        N2 = (1.0 - frac_k) * L / 3.0
        return N - (d['N_inst_rhs'] + (2.0 * N1 - N2) / 4.0)
    Ns = brentq(res_2s, 45.0, 68.0)
    d = ev_s1(Ns, gr_nu, gs_nu)
    L = np.log(d['rho_end'] / rho_nu)
    N1, N2 = frac_k * L / 6.0, (1.0 - frac_k) * L / 3.0
    wb = N1 / (N1 + N2)
    lnR = (2.0 * N1 - N2) / 4.0
    dn_gw = C_g(T_nu) * (d['H_end']**2 / (12.0 * np.pi**2 * M_PL**2)) * (g_w(1.0) * (np.exp(4.0 * lnR) - np.exp(-N2)) + C_w(0.0) * 0.5 * (1.0 - np.exp(-N2)))
    print(f"  frac_kin={frac_k:.2f}: N1={N1:4.2f}, N2={N2:5.2f}, w_bar={wb:.2f}, lnR={lnR:+5.2f}, N*={Ns:5.2f}, ns={d['ns']:.5f}, dNeff_GW={dn_gw:.2e}")

dN_scalar = 0.25 * np.log(2.5)
r_s_kin = sm_s(DNEFF_ACT_BBN, w_max=1.0, pt_boost=2.5)
print(f"\nScalar-field kination at k_KD=k_end (2501.17226 + Tensor): dNeff_tot = 2.5 * dNeff_t -> dN_* = -{dN_scalar:.4f} e-folds")
print(f"  Starobinsky (alpha=1, P-ACT-LB-DHe): N_*^max = {r_s_kin[0]:.2f}, ns^max = {r_s_kin[2]:.5f} (tension vs P-ACT-LB2: {(0.9752-r_s_kin[2])/0.0030:.2f}sig)")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
print("=" * 78)
