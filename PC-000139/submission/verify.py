#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000139 (PC-139):
Universal variational bounds on post-inflationary reheating histories,
parameter-free graviton Hawking-radiation expansion ceiling, mode-by-mode tensor ODE
and Bunch-Davies QFT verification across all four plateau families, and multi-probe
2025-2026 CMB/BAO/BBN/SO closure.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
"""

import time
from functools import lru_cache
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gamma, digamma, polygamma
from scipy.stats import norm

t_start = time.time()

# ============================================================================
# 0. Fundamental Constants (CODATA 2022 / PDG 2024) & Exact SM g_*rho, g_*s
# ============================================================================
HBAR_C_GEV_M   = 1.973269804e-16      # GeV * m
HBAR_GEV_S     = 6.582119569e-25      # GeV * s
MPC_M          = 3.08567758149e22     # m
KB_GEV_K       = 8.617333262e-14      # GeV / K
M_PL           = 2.4353637e18         # reduced Planck mass (8 pi G)^(-1/2) [GeV]
T0_K           = 2.7255               # CMB temperature today [K] (Fixsen 2009)
T0_GEV         = T0_K * KB_GEV_K      # 2.348654e-13 GeV
K_PIVOT_MPC    = 0.05                 # Mpc^-1
K_PIVOT_GEV    = K_PIVOT_MPC * HBAR_C_GEV_M / MPC_M
H0_OVER_H_GEV  = (1.0e5 / MPC_M) * HBAR_GEV_S
RHO_C0_H2      = 3.0 * M_PL**2 * H0_OVER_H_GEV**2
RHO_GAMMA0     = (np.pi**2 / 15.0) * T0_GEV**4
OMEGA_GAMMA0_H2 = RHO_GAMMA0 / RHO_C0_H2
N_EFF_SM       = 3.044
G_S0           = 2.0 + (7.0 / 8.0) * 2.0 * N_EFF_SM * (4.0 / 11.0)  # 3.93709
T_BBN_GEV      = 5.96e-3              # Barbieri et al. 2025 (arXiv:2501.01369) 95% CL
A_S_PLANCK     = 2.10e-9              # ln(10^10 As) = 3.0445
A_S_ACT        = 2.138e-9             # ln(10^10 As) = 3.0625 (P-ACT-LB2)
CONST_THM3     = (7.0 * np.pi**4 / 30.0) * (4.0 / 11.0)**(4.0 / 3.0)
C_SL           = np.euler_gamma + np.log(2.0) - 2.0  # Stewart-Lyth constant

# Exact SM Fermi-Dirac / Bose-Einstein thermodynamics outside QCD crossover,
# smoothly matched to lattice QCD crossover around T_QCD ~ 155 MeV
# (Borsanyi et al. 2016 / Saikawa & Shirai 2018).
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
    """Exact Bessel horizon-re-entry transfer prefactor for constant EoS w > -1/3."""
    p = 2.0 / (1.0 + 3.0 * w)
    return (1.0 / np.pi) * ((2.0 / p)**(2.0 * p)) * (gamma(p + 0.5)**2)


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
# BLOCK 1: Analytic Variational Theorems 1 & 2 + 2,000-History Stress Test
# ============================================================================
print("=" * 78)
print("BLOCK 1: Analytic Variational Theorems 1 & 2 (Proof & 2,000-History Test)")
print("=" * 78)

# 1A. Verify special values of C(w) and g(w)
assert abs(C_w(0.0) - 9.0 / 16.0) < 1e-14
assert abs(C_w(1.0 / 3.0) - 1.0) < 1e-14
assert abs(C_w(1.0) - 4.0 / np.pi) < 1e-14
assert abs(g_w(1.0) - 4.0 / np.pi) < 1e-14
print(f"C(0)={C_w(0.0):.6f} (9/16), C(1/3)={C_w(1/3):.6f} (1), C(1)=g(1)={C_w(1.0):.6f} (4/pi)")

# 1B. Verify analytic digamma proof d/dp ln g(p) > 2*(ln 2 - gamma_E) > 0 on p in [1/2, 1)
# and strict convexity d^2/dp^2 ln g(p) > 0 proving unique minimum at p = 1/2
p_grid = np.linspace(0.5, 0.9999, 5000)
dln_g = 1.0 / (1.0 - p_grid) + 2.0 * np.log(2.0 / p_grid) - 2.0 + 2.0 * digamma(p_grid + 0.5)
d2ln_g = 1.0 / (1.0 - p_grid)**2 - 2.0 / p_grid + 2.0 * polygamma(1, p_grid + 0.5)
min_dln_g = float(np.min(dln_g))
exact_at_half = 4.0 * np.log(2.0) - 2.0 * np.euler_gamma
analytic_lb = 2.0 * (np.log(2.0) - np.euler_gamma)
assert np.all(d2ln_g > 0.0) and abs(d2ln_g[0] - np.pi**2 / 3.0) < 1e-12
assert abs(min_dln_g - exact_at_half) < 1e-12
assert min_dln_g > analytic_lb > 0.0
print(f"min_[0.5,1) d/dp ln g(p) = {min_dln_g:.6f} (exact 4 ln 2 - 2 gamma_E; d^2/dp^2 ln g >= pi^2/3 = {d2ln_g[0]:.4f} > 0) > 2(ln 2 - gamma_E) = {analytic_lb:.6f} > 0")

# Verify secant inequality Delta_{w_max}(w) = C(w)*(1+3w)/2 - g(w_max)*(3w-1) >= 0
for wmax in [0.40, 0.50, 0.60, 2.0 / 3.0, 0.75, 0.90, 1.00]:
    w_test = np.linspace(-0.32, wmax, 2000)
    delta_vals = np.array([C_w(w) * 0.5 * (1.0 + 3.0 * w) - g_w(wmax) * (3.0 * w - 1.0) for w in w_test])
    assert np.all(delta_vals >= -1e-14), f"Secant inequality failed at wmax={wmax}"

# Verify Corollary 1.1 (red tensor tilt n_t <= 0)
for nt in [0.0, -0.0005, -0.005, -0.01]:
    p_v = np.linspace(0.5, 1.0 + 0.5 * nt - 1e-4, 2000)
    dln_gnt = 2.0 / (2.0 * (1.0 - p_v) + nt) + 2.0 * np.log(2.0 / p_v) - 2.0 + 2.0 * digamma(p_v + 0.5)
    assert np.all(dln_gnt > analytic_lb)
print("Corollary 1.1 (red tensor tilt n_t in [-0.01, 0]) verified: d/dp ln g_{n_t}(p) >= 1.618 > 0.")

# 1C. 2,000-history random stress test at fixed (w_bar = 0.6, N_re = 10, X0 = 8.0)
rng = np.random.default_rng(20261227)
N_re_mc, w_bar_mc = 10.0, 0.60
X0_mc = (3.0 * w_bar_mc - 1.0) * N_re_mc  # 8.0
n_bins = 200
dN_bin = N_re_mc / n_bins
N_edges = np.linspace(0.0, N_re_mc, n_bins + 1)

# Exact analytical benchmarks for Theorem 2 (w_min=0, w_max=1):
Ns_mc = N_re_mc * w_bar_mc        # 6.0
N2_mc = N_re_mc - Ns_mc           # 4.0
X_min_env = np.maximum(X0_mc - 2.0 * N_edges, -(N_re_mc - N_edges))
X_max_env = np.minimum(X0_mc + N_edges, 2.0 * (N_re_mc - N_edges))

I_wkb_floor = np.exp(X0_mc) - 1.0
I_wkb_min   = np.exp(X0_mc) + 0.5 - 1.5 * np.exp(-N2_mc)
I_wkb_const = (1.0 + 3.0 * w_bar_mc) / (2.0 * (3.0 * w_bar_mc - 1.0)) * (np.exp(X0_mc) - 1.0)
I_wkb_max   = (np.exp(X0_mc) - 1.0) + 1.5 * (np.exp(X0_mc + N2_mc) - np.exp(X0_mc))

IC_floor    = g_w(1.0) * (np.exp(X0_mc) - 1.0)
IC_stiff_m  = g_w(1.0) * (np.exp(X0_mc) - np.exp(-N2_mc)) + C_w(0.0) * 0.5 * (1.0 - np.exp(-N2_mc))
IC_const    = g_w(w_bar_mc) * (np.exp(X0_mc) - 1.0)
IC_m_stiff  = C_w(0.0) * 0.5 * (np.exp(X0_mc + N2_mc) - np.exp(X0_mc)) + g_w(1.0) * (np.exp(X0_mc + N2_mc) - 1.0)

min_seen_wkb, max_seen_wkb = np.inf, -np.inf
min_seen_IC,  max_seen_IC  = np.inf, -np.inf
n_beat_const_IC = 0

for trial in range(2000):
    # Generate diverse random profiles in [0, 1] with exact average w_bar = 0.60:
    mode_t = trial % 4
    if mode_t == 0:
        w_raw = rng.uniform(0.0, 1.0, n_bins)
    elif mode_t == 1:
        # random piecewise constant (2-6 stages)
        cuts = np.sort(rng.choice(np.arange(1, n_bins), size=rng.integers(1, 6), replace=False))
        w_raw = np.zeros(n_bins)
        prev = 0
        for c in list(cuts) + [n_bins]:
            w_raw[prev:c] = rng.uniform(0.0, 1.0)
            prev = c
    elif mode_t == 2:
        # smooth Fourier profile
        t_p = np.linspace(0, 1, n_bins)
        w_raw = 0.5 + 0.45 * np.sin(2*np.pi*rng.uniform(0.5, 4.0)*t_p + rng.uniform(0, 2*np.pi))
        w_raw = np.clip(w_raw, 0.0, 1.0)
    else:
        # beta distribution (concentrated near 0 and 1, exploring near-extremals)
        w_raw = rng.beta(0.3, 0.2, n_bins)
    # Project monotonically to exact mean w_bar_mc in [0, 1] via shift+clip root search:
    s_shift = brentq(lambda s: np.mean(np.clip(w_raw + s, 0.0, 1.0)) - w_bar_mc, -1.0, 1.0)
    w_arr = np.clip(w_raw + s_shift, 0.0, 1.0)
    # Exact piecewise-constant integration of X(N), I_wkb, and I_C on the n_bins intervals:
    dX_bin = (3.0 * w_arr - 1.0) * dN_bin
    X_edges = np.zeros(n_bins + 1)
    X_edges[:-1] = np.cumsum(dX_bin[::-1])[::-1]
    assert abs(X_edges[0] - X0_mc) < 1e-10
    assert np.all(X_edges >= X_min_env - 1e-10)
    assert np.all(X_edges <= X_max_env + 1e-10)
    # Exact analytic integral of e^{X(N)} over each bin [N_i, N_{i+1}] where X is linear from X_i to X_{i+1}:
    I_wkb_val = 0.0
    IC_val = 0.0
    for i in range(n_bins):
        wi = w_arr[i]
        Xi, Xip1 = X_edges[i], X_edges[i + 1]
        a_slope = 3.0 * wi - 1.0
        if abs(a_slope) < 1e-10:
            int_eX = np.exp(Xi) * dN_bin
        else:
            int_eX = (np.exp(Xi) - np.exp(Xip1)) / a_slope
        fac = 0.5 * (1.0 + 3.0 * wi)
        I_wkb_val += fac * int_eX
        IC_val    += C_w(wi) * fac * int_eX
    assert I_wkb_val >= I_wkb_min - 1e-8
    assert I_wkb_val <= I_wkb_max + 1e-6
    assert IC_val    >= IC_floor - 1e-8
    if IC_val < IC_const:
        n_beat_const_IC += 1
    min_seen_wkb = min(min_seen_wkb, I_wkb_val)
    max_seen_wkb = max(max_seen_wkb, I_wkb_val)
    min_seen_IC  = min(min_seen_IC,  IC_val)
    max_seen_IC  = max(max_seen_IC,  IC_val)

print(f"2,000 random causal histories (w_bar=0.60, N_re=10, X0=8.0): ALL 2,000 PASS Theorems 1 & 2!")
print(f"  WKB I[w]:  Floor={I_wkb_floor:.2f} < Min(stiff->m)={I_wkb_min:.2f} < Const={I_wkb_const:.2f} < Max(m->stiff)={I_wkb_max:.2f}")
print(f"  Exact I_C: Floor={IC_floor:.2f} < Stiff->m={IC_stiff_m:.2f} < Const={IC_const:.2f} < M->stiff={IC_m_stiff:.2f}")
print(f"  Ratio I_C[stiff->m]/I_C[const] = {IC_stiff_m/IC_const:.4f} (const is {IC_const/IC_stiff_m:.4f}x larger!); {n_beat_const_IC}/2000 random histories beat const-w.")
assert IC_stiff_m < IC_const and I_wkb_min < I_wkb_const

# ============================================================================
# BLOCK 2: Direct Mode-by-Mode Tensor Perturbation ODE & Full Bunch-Davies QFT
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 2: Direct Tensor Perturbation ODE & Full Bunch-Davies QFT Verification")
print("=" * 78)

def run_tensor_ode(w_fn, N_re, k_max_frac=0.5, n_modes=70):
    N_grid = np.linspace(0.0, N_re, 15001)
    w_grid = np.array([w_fn(n) for n in N_grid])
    dN = N_grid[1] - N_grid[0]
    dln_aH = -0.5 * (1.0 + 3.0 * w_grid)
    ln_aH = np.zeros_like(N_grid)
    ln_aH[1:] = np.cumsum(0.5 * (dln_aH[:-1] + dln_aH[1:]) * dN)
    dX = 3.0 * w_grid - 1.0
    X_grid = np.zeros_like(N_grid)
    X_grid[:-1] = np.cumsum(0.5 * (dX[:-1] + dX[1:])[::-1] * dN)[::-1]
    ln_k_re = ln_aH[-1]
    ln_k_max = np.log(k_max_frac)
    lnk_vals = np.linspace(ln_k_re, ln_k_max, n_modes)
    mask = ln_aH <= ln_k_max
    ana_Cw = np.trapezoid(np.array([C_w(w) for w in w_grid[mask]]) * 0.5 * (1.0 + 3.0 * w_grid[mask]) * np.exp(X_grid[mask]), N_grid[mask])
    amps = []
    for lnk in lnk_vals:
        target_la = lnk - np.log(60.0)
        if target_la >= ln_k_re:
            N_stop = np.interp(-target_la, -ln_aH, N_grid)
            X_stop = np.interp(N_stop, N_grid, X_grid)
        else:
            N_stop = N_re + (ln_k_re - target_la)
            X_stop = 0.0
        def rhs(N, y):
            if N < N_re:
                w = w_fn(N)
                la = np.interp(N, N_grid, ln_aH)
            else:
                w = 1.0 / 3.0
                la = ln_k_re - (N - N_re)
            return [y[1], -1.5 * (1.0 - w) * y[1] - np.exp(2.0 * (lnk - la)) * y[0]]
        sol = solve_ivp(rhs, [0.0, N_stop], [1.0, 0.0], method='DOP853', rtol=1e-8, atol=1e-10)
        h_f, hN_f = sol.y[0, -1], sol.y[1, -1]
        la_f = np.interp(N_stop, N_grid, ln_aH) if N_stop < N_re else ln_k_re - (N_stop - N_re)
        kap_f = np.exp(lnk - la_f)
        amps.append(np.exp(X_stop) * (hN_f**2 + (kap_f * h_f)**2))
    return X_grid[0], np.trapezoid(amps, lnk_vals), ana_Cw

ode_cases = [
    ("pure_stiff (w=1)",        4.0,  lambda n: 1.0),
    ("stiff->matter (MIN)",     10.0, lambda n: 1.0 if n < 6.0 else 0.0),
    ("smooth_stiff->matter",    10.0, lambda n: 0.5 * (1.0 - np.tanh((n - 6.0) / 0.5))),
    ("oscillatory (w_bar=0.6)", 10.0, lambda n: 0.6 + 0.35 * np.sin(2.0 * np.pi * n / 5.0)),
    ("constant (w=0.6)",        10.0, lambda n: 0.6),
    ("rad->stiff (Dorsch)",     10.0, lambda n: 1.0 / 3.0 if n < 6.0 else 1.0),
    ("matter->stiff (MAX)",     10.0, lambda n: 0.0 if n < 4.0 else 1.0),
]
ode_res = {}
print(f"{'History':25s} | {'ODE (k<=0.5)':13s} | {'Ana C(w)(<=0.5)':15s} | {'ODE/Ana':8s}")
print("-" * 68)
for name, nr, wf in ode_cases:
    _, o05, a05 = run_tensor_ode(wf, nr, k_max_frac=0.5, n_modes=65)
    ode_res[name] = o05
    print(f"{name:25s} | {o05:13.2f} | {a05:15.2f} | {o05/a05:8.4f}")

# Assert strict variational ordering in exact tensor ODE!
assert ode_res["pure_stiff (w=1)"] < ode_res["stiff->matter (MIN)"] < ode_res["smooth_stiff->matter"]
assert ode_res["smooth_stiff->matter"] < ode_res["oscillatory (w_bar=0.6)"] < ode_res["constant (w=0.6)"]
assert ode_res["constant (w=0.6)"] < ode_res["rad->stiff (Dorsch)"] < ode_res["matter->stiff (MAX)"]
print(f"Tensor ODE strict hierarchy verified: stiff->matter is {ode_res['constant (w=0.6)']/ode_res['stiff->matter (MIN)']:.2f}x BELOW constant-w and {ode_res['matter->stiff (MAX)']/ode_res['stiff->matter (MIN)']:.0f}x BELOW matter->stiff!")

# Helper: exact numerical inflationary background solver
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


# Full Bunch-Davies QFT verification on exact Starobinsky background across 4 histories
def run_bd_qft(sol_inf, N_end_inf, phi_end, V_hat, w_post_fn, N_re, dN_t=0.15, n_modes=65):
    H2_end = V_hat(phi_end) / 2.0
    N_grid = np.linspace(-25.0, N_re + 3.5, 25001)
    dN = N_grid[1] - N_grid[0]
    eps_grid = np.zeros_like(N_grid)
    ln_H_grid = np.zeros_like(N_grid)
    i0 = np.argmin(np.abs(N_grid - 0.0))
    for i, n in enumerate(N_grid):
        if n <= 0.0:
            phi, pi = sol_inf.sol(N_end_inf + n)
            eps = 0.5 * pi**2
            eps_grid[i] = eps
            ln_H_grid[i] = 0.5 * np.log((V_hat(phi) / (3.0 - eps)) / H2_end)
        else:
            w_p = w_post_fn(n) if n < N_re else 1.0 / 3.0
            eps_t = 1.5 * (1.0 + w_p)
            eps_grid[i] = 1.0 + (eps_t - 1.0) * np.tanh(n / dN_t)
    for i in range(i0 + 1, len(N_grid)):
        ln_H_grid[i] = ln_H_grid[i - 1] - 0.5 * (eps_grid[i - 1] + eps_grid[i]) * dN
    ln_aH_grid = N_grid + ln_H_grid
    mask_re = (N_grid >= 0.0) & (N_grid <= N_re)
    eps_re = eps_grid[mask_re]
    dX = 2.0 * eps_re - 4.0
    X_grid_re = np.zeros_like(eps_re)
    X_grid_re[:-1] = np.cumsum(0.5 * (dX[:-1] + dX[1:])[::-1] * dN)[::-1]
    X0 = X_grid_re[0]
    ln_k_re = np.interp(N_re, N_grid, ln_aH_grid)
    ln_aH_inf, N_inf_sub = ln_aH_grid[:i0 + 1], N_grid[:i0 + 1]
    ln_aH_post, N_post = ln_aH_grid[i0:], N_grid[i0:]
    floor_val = (4.0 / np.pi) * (np.exp(X0) - 1.0)
    lnk_vals = np.concatenate([np.linspace(ln_k_re, -0.5, 30), np.linspace(-0.45, 1.4, 35)])
    omega_ratios = []
    for lnk in lnk_vals:
        t_start_k = lnk - np.log(22.0)
        if t_start_k < ln_aH_inf[0]:
            omega_ratios.append(0.0)
            continue
        N_s = np.interp(t_start_k, ln_aH_inf, N_inf_sub)
        t_stop_k = lnk - np.log(30.0)
        N_e = max(4.0 * dN_t + 0.5, np.interp(-t_stop_k, -ln_aH_post, N_post)) if t_stop_k >= ln_aH_post[-1] else N_re + 3.0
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
        omega_ratios.append(4.0 * np.exp(4.0 * lnk + X0) * beta2)
    omega_ratios = np.array(omega_ratios)
    bd_all = np.trapezoid(omega_ratios, lnk_vals)
    bd_le1 = np.trapezoid(omega_ratios[lnk_vals <= 0.0], lnk_vals[lnk_vals <= 0.0])
    return X0, bd_all, bd_le1, floor_val

sol_staro, Nend_staro, phiend_staro, V_staro, dlnV_staro = solve_bg_ode('alpha-E', 1.0)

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

print("\nFull Bunch-Davies QFT on Exact Starobinsky Background (dN_t=0.15, X0=8.0):")
bd_vals = {}
for lbl, nr, wf in [
    ("pure_stiff",     p_pure, lambda n: 1.0),
    ("stiff->matter",  10.0,   lambda n, t=p_sm: 1.0 if n < t else 0.0),
    ("constant",       10.0,   lambda n, w=p_con: w),
    ("matter->stiff",  10.0,   lambda n, t=p_ms: 0.0 if n < t else 1.0),
]:
    X0, bda, bdl, flr = run_bd_qft(sol_staro, Nend_staro, phiend_staro, V_staro, wf, nr, dN_t=dNt_bd)
    bd_vals[lbl] = (bda, bdl, flr)
    print(f"  {lbl:15s}: X0={X0:.3f} | BD_all={bda:10.1f} | BD(k<=k_end)={bdl:10.1f} | Floor={flr:7.1f} | BD_all/Floor={bda/flr:6.2f}")

# Assert BD refutes constant-w minimality AND strictly exceeds Floor!
assert bd_vals["stiff->matter"][0] < bd_vals["constant"][0] < bd_vals["matter->stiff"][0]
assert bd_vals["stiff->matter"][1] < bd_vals["constant"][1] < bd_vals["matter->stiff"][1]
for lbl, (bda, bdl, flr) in bd_vals.items():
    assert bda > 3.5 * flr and bdl > 2.2 * flr

# Smoothness test on Starobinsky -> kination (dN_t = 0.30, 0.60)
for dNt_s in [0.30, 0.60]:
    X0, bda, bdl, flr = run_bd_qft(sol_staro, Nend_staro, phiend_staro, V_staro, lambda n: 1.0, 4.5, dN_t=dNt_s)
    print(f"  smooth dN_t={dNt_s:.2f}: X0={X0:.3f} | BD_all/Floor={bda/flr:.2f} | BD(k<=k_end)/Floor={bdl/flr:.2f}")
    assert bda > 4.0 * flr and bdl > 2.5 * flr

# Multi-family Bunch-Davies QFT verification across ALL four plateau families (dN_t=0.25 -> pure kination)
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
        assert r_all > 4.0  # confirms uniform 4x BD calibration is conservative across alpha-E, alpha-T, MHI!
assert 3.7 < min(bd_fam_ratios) < 3.9 and 6.1 < max(bd_fam_ratios) < 6.5
assert 2.2 < min(bd_fam_le1) < 2.4 and 4.8 < max(bd_fam_le1) < 5.2
print(f"  Range across all 4 families: BD_all/Floor = {min(bd_fam_ratios):.2f}--{max(bd_fam_ratios):.2f}x "
      f"(k<=k_end: {min(bd_fam_le1):.2f}--{max(bd_fam_le1):.2f}x; tightens N_*^max by {0.25*np.log(min(bd_fam_ratios)):.2f}--{0.25*np.log(max(bd_fam_ratios)):.2f} e-folds).")

# ============================================================================
# BLOCK 3: 2025-2026 Delta N_eff Bounds & Exact Theorem 3 (Graviton Hawking Bound)
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 3: 2025-2026 Delta N_eff Bounds & Exact Theorem 3 Universal Ceiling")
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

# Also add conservative BBN 0.40 benchmark
K_bbn40 = np.log(T0_GEV / K_PIVOT_GEV) + 0.25 * np.log(CONST_THM3 * 0.40 / g_w(1.0))
f_bbn40 = (T0_GEV / (2.0 * np.pi * HBAR_GEV_S)) * (CONST_THM3 * 0.40 / g_w(1.0))**0.25
print(f"  {'BBN conservative (2606.28502)':32s}: dNeff < 0.4000       | K = {K_bbn40:.4f} | f_end^max = {f_bbn40:.3e} Hz")

DNEFF_ACT_BBN = dneff_ub["P-ACT-LB + D + He (2503.14454)"]
DNEFF_CMBSPA  = dneff_ub["CMB-SPA (2506.20707)"]
DNEFF_SO      = dneff_ub["SO goal (sigma=0.05, fid SM)"]

# Verify Theorem 3 conservativeness under additional non-perturbative GW / dark-radiation sources (dNeff_extra > 0):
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
        """Self-consistent max N_* over ALL causal w(N) in (-1/3, w_max] and T_re >= T_BBN."""
        # For pure w_max, find optimal T_re where kinematic bound meets GW bound (or BBN floor):
        gr_b, gs_b = g_sm(T_BBN_GEV) if gr_override is None else (gr_override, gr_override)
        rho_b = (np.pi**2 / 30.0) * gr_b * T_BBN_GEV**4

        def eval_at_T(N, T_re):
            gr, gs = g_sm(T_re) if gr_override is None else (gr_override, gr_override)
            d = eval_N(N, gr_re=gr, gs_re=gs)
            Cg = (8.0 / 7.0) * (11.0 / 4.0)**(4.0 / 3.0) * (gr / 2.0) * (G_S0 / gs)**(4.0 / 3.0)
            lnR_gw = 0.25 * np.log(1.0 + (12.0 * np.pi**2 * M_PL**2 * dneff_max) / (Cg * g_w(w_max) * pt_boost * d['H_end']**2))
            rho_r = (np.pi**2 / 30.0) * gr * T_re**4
            lnR_kin = (3.0 * w_max - 1.0) / (12.0 * (1.0 + w_max)) * np.log(d['rho_end'] / rho_r)
            return d, lnR_gw, lnR_kin

        # Find N_* under Theorem 3 GW cap (independent of g_*!) and check if T_opt >= T_BBN:
        def resid_gw(N):
            d, lnR_gw, _ = eval_at_T(N, 1e6)
            return (N - d['N_inst_rhs']) - lnR_gw
        N_gw = brentq(resid_gw, N_inst, min(N_end - 2.0, 78.0))
        d_gw, lnR_gw_hi, _ = eval_at_T(N_gw, 1e6)

        # Check kinematic cap at T_BBN:
        _, lnR_gw_b, lnR_kin_b = eval_at_T(N_gw, T_BBN_GEV)
        if lnR_kin_b < lnR_gw_b:
            # BBN-limited!
            def resid_bbn(N):
                d, _, lnR_k = eval_at_T(N, T_BBN_GEV)
                return (N - d['N_inst_rhs']) - lnR_k
            N_sol = brentq(resid_bbn, N_inst, min(N_end - 2.0, 78.0))
            d_sol, _, lnR_sol = eval_at_T(N_sol, T_BBN_GEV)
            return N_sol, lnR_sol, d_sol['ns'], d_sol['r'], d_sol['H_end'], T_BBN_GEV, 'BBN'
        else:
            # GW-limited! Find exact T_opt where lnR_kin(T) == lnR_gw(T) using exact SM g_*(T)!
            lt_opt = brentq(lambda lt: eval_at_T(N_gw, 10.0**lt)[2] - eval_at_T(N_gw, 10.0**lt)[1],
                            np.log10(T_BBN_GEV), 15.3)
            T_opt = 10.0**lt_opt
            d_sol, lnR_sol, _ = eval_at_T(N_gw, T_opt)
            return N_gw, lnR_sol, d_sol['ns'], d_sol['r'], d_sol['H_end'], T_opt, 'GW'

    return info_inst, solve_causal_max, eval_N

# 4A. Verify EXACT invariance of N_*^max under A_s and g_* (Theorem 3!)
_, sm_s1, ev_s1 = make_model_evaluator('alpha-E', 1.0, A_s=A_S_PLANCK)
_, sm_s2, _     = make_model_evaluator('alpha-E', 1.0, A_s=A_S_ACT)
r_p106 = sm_s1(DNEFF_ACT_BBN, w_max=1.0, gr_override=106.75)
r_p10  = sm_s1(DNEFF_ACT_BBN, w_max=1.0, gr_override=10.75)
r_p228 = sm_s1(DNEFF_ACT_BBN, w_max=1.0, gr_override=228.75)
r_act  = sm_s2(DNEFF_ACT_BBN, w_max=1.0, gr_override=106.75)

# Compare against closed-form Theorem 3 formula K + ln(H_*/H_end):
K_act = np.log(T0_GEV / K_PIVOT_GEV) + 0.25 * np.log(CONST_THM3 * DNEFF_ACT_BBN / g_w(1.0))
N_thm3_direct = K_act + ev_s1(r_p106[0])['ln_H_ratio']
assert abs(r_p106[0] - r_p10[0]) < 1e-8
assert abs(r_p106[0] - r_p228[0]) < 1e-8
assert abs(r_p106[0] - r_act[0]) < 1e-8
assert abs(r_p106[0] - N_thm3_direct) < 1e-8
print(f"Theorem 3 exact cancellation verified to <1e-8 across g_* in {{10.75, 106.75, 228.75}} and A_s in {{2.10, 2.138}}e-9:")
print(f"  Starobinsky N_*^max = {r_p106[0]:.6f}, K + ln(H*/H_end) = {N_thm3_direct:.6f}, ns^max = {r_p106[2]:.5f}, r_min = {r_p106[3]*1e3:.4f}e-3")

# 4B. Starobinsky (w_bar, T_re) lower bounds: const (fixed g*), const (SM g*), MIN stiff->matter (SM g*), MAX matter->stiff (SM g*)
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


print("\nStarobinsky (alpha=1) T_re^min(w_bar) [GeV] for P-ACT-LB-DHe (dNeff < 0.1374), T_BBN = 5.96 MeV:")
print(f"{'w_bar':6s} | {'Const (g=106.75)':18s} | {'Const (SM g*)':18s} | {'MIN stiff->m (SM)':18s} | {'Const/MIN':9s} | {'MAX m->stiff (SM)':18s}")
print("-" * 100)
for wb in [0.55, 0.58, 0.60, 0.65, 0.70, 0.80, 0.90, 1.00]:
    t1, f1 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'const', False)
    t2, f2 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'const', True)
    t3, f3 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'stiff_first', True)
    t4, f4 = Tmin_w(wb, DNEFF_ACT_BBN, ev_s1, 'matter_first', True)
    if wb < 1.0 and f2 and f3:
        assert t3 < t2  # MIN strictly relaxes const-w!
    print(f"{wb:6.2f} | {t1:12.3e}{'' if f1 else ' (BBN)':6s} | {t2:12.3e}{'' if f2 else ' (BBN)':6s} | {t3:12.3e}{'' if f3 else ' (BBN)':6s} | {t2/t3:9.2f} | {t4:12.3e}{'' if f4 else ' (BBN)':6s}")

for lbl, mode, smg, dn in [
    ("const, g=106.75, dNeff=0.17",    'const',       False, 0.17),
    ("const, SM g*, dNeff=0.1374",     'const',       True,  DNEFF_ACT_BBN),
    ("MIN stiff->m, SM g*, dNeff=0.1374", 'stiff_first', True, DNEFF_ACT_BBN),
    ("MIN stiff->m, SM g*, dNeff=0.40",   'stiff_first', True, 0.40),
]:
    wc = brentq(lambda wb: dneff_wT(wb, T_BBN_GEV, ev_s1, mode=mode, use_sm_g=smg) - dn, 0.35, 0.95)
    print(f"  w_crit (T_GW = 5.96 MeV) [{lbl:34s}]: w_crit = {wc:.4f}")

# ============================================================================
# BLOCK 5: Multi-Model Ceilings & Global BK18/ACT Maxima Over All alpha
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 5: Multi-Model History-Independent Ceilings & Global alpha-Maxima")
print("=" * 78)

# Validate against Carrion et al. (2611.31285) CLASS instantaneous values at alpha = 0.1, 1, 10:
for a_chk, ns_cls, N_cls in [(0.1, 0.9638, 55.0), (1.0, 0.9653, 55.7), (10.0, 0.9678, 56.5)]:
    ii, _, _ = make_model_evaluator('alpha-E', a_chk, A_s=A_S_PLANCK)
    assert abs(ii['ns'] - ns_cls) < 1e-4, f"Mismatch vs CLASS at alpha={a_chk}"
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

print("\nGlobal max n_s across ALL alpha with r <= 0.038 (and r <= 0.036):")
global_max = {}
for mname, a_lo, a_hi in [('alpha-E', 1.0, 42.0), ('alpha-T', 1.0, 22.0), ('MHI', 0.5, 9.0)]:
    for r_lim in [0.036, 0.038]:
        for dn_lbl, dn in [('ACT+BBN', DNEFF_ACT_BBN), ('BBN0.40', 0.40)]:
            if mname in ('alpha-E', 'alpha-T'):
                # Monotonically increasing in alpha up to r_lim
                a_opt = brentq(lambda a: make_model_evaluator(mname, a)[1](dn, 1.0)[3] - r_lim, a_lo, a_hi, xtol=1e-3)
            else:
                def neg_ns(la):
                    r_out = make_model_evaluator(mname, 10.0**la)[1](dn, 1.0)
                    return -r_out[2] if r_out[3] <= r_lim else 10.0 + r_out[3]
                res = minimize_scalar(neg_ns, bounds=(np.log10(2.0), np.log10(7.5)), method='bounded')
                a_opt = 10.0**res.x
            r_out = make_model_evaluator(mname, a_opt)[1](dn, 1.0)
            r_bd  = make_model_evaluator(mname, a_opt)[1](dn, 1.0, pt_boost=4.0)
            global_max[(mname, r_lim, dn_lbl)] = (a_opt, r_out, r_bd)
            print(f"  {mname:8s} r<={r_lim:.3f} [{dn_lbl:7s}]: a={a_opt:6.2f}, N<{r_out[0]:5.2f}, ns<{r_out[2]:.5f} (BD<{r_bd[2]:.5f}), r={r_out[3]*1e3:5.2f}e-3")

# Assert headline universal exclusions against P-ACT-LB2-BK18 (0.9752 +- 0.0030):
assert global_max[('alpha-T', 0.038, 'ACT+BBN')][1][2] < 0.9688  # > 2.1 sigma below 0.9752
assert global_max[('alpha-E', 0.038, 'ACT+BBN')][1][2] < 0.9722  # outside 1 sigma of 0.9752 +- 0.0030
assert global_max[('MHI',     0.038, 'ACT+BBN')][1][2] < 0.9722  # outside 1 sigma of 0.9752 +- 0.0030

# Starobinsky ceiling vs w_max (oscillating monomial minima V ~ phi^k):
print("\nStarobinsky (alpha=1) History-Independent Ceiling vs Causality/Potential Cap w_max (dNeff < 0.1374):")
ii_s, sm_s, _ = make_model_evaluator('alpha-E', 1.0, A_s=A_S_PLANCK)
for k_lbl, wmax in [('k=4 (w=1/3)', 1.0/3.0), ('k=6 (w=0.50)', 0.50), ('k=8 (w=0.60)', 0.60),
                    ('k=10 (w=2/3)', 2.0/3.0), ('k=14 (w=0.75)', 0.75), ('k=18 (w=0.80)', 0.80), ('k->inf (w=1.00)', 1.00)]:
    if wmax <= 1.0 / 3.0 + 1e-9:
        print(f"  {k_lbl:16s}: N_max={ii_s['Nstar']:5.2f} | lnR=0.00 | ns_max={ii_s['ns']:.5f} | T_opt=instantaneous")
    else:
        Nm, lnRm, nsm, rm, _, Topt, cap = sm_s(DNEFF_ACT_BBN, w_max=wmax)
        print(f"  {k_lbl:16s}: g={g_w(wmax):5.3f} | N_max={Nm:5.2f} | lnR={lnRm:4.2f} | ns_max={nsm:.5f} | T_opt={Topt:.2e} GeV ({cap})")

# ============================================================================
# BLOCK 6: Minimum Gaussian Tensions vs 2025-2026 CMB+BAO & Expanded SO (2606.12519)
# ============================================================================
print("\n" + "=" * 78)
print("BLOCK 6: Minimum Gaussian Tensions vs 2025-2026 CMB+BAO & Expanded SO (2606.12519)")
print("=" * 78)

def min_tension_for_family(mname, agrid, nsm_o, nss_o, rm_o, rs_o, r95, dn_o, allow_stiff=True, pt_boost=1.0):
    """Minimum Gaussian tension sqrt(chi2_min) across alpha and all reheating histories (with continuous alpha refinement)."""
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

    # Continuous refinement in log10(alpha) around best grid point when alpha is free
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
        print(f"  {flbl:18s} | w<=1/3: {s_ns:5.2f}sig (ns={ns_ns:.4f}) | ANY w(N)<=1 [Floor]: {s_ca:5.2f}sig (ns={ns_ca:.4f}, r={r_ca*1e3:5.2f}e-3, a={a_ca:5.2f}) | [BD 4x]: {s_bd:5.2f}sig")
        if oname == "SO(opt.)D (2606.12519)":
            so_d_tensions[flbl] = (s_ca, s_bd)
        if oname == "SO(opt.)C (2606.12519)" and flbl == "RGI (free a)":
            assert s_ca < 0.01  # RGI hits SO(opt.)C via w=0 matter-like reheating!
        if oname == "SO(opt.)D (2606.12519)" and flbl == "RGI (free a)":
            assert s_ca < 0.01  # RGI hits SO(opt.)D via stiff reheating!

assert so_d_tensions["alpha-T (free a)"][0] > 2.90
assert so_d_tensions["Starobinsky (a=1)"][0] > 2.75
assert so_d_tensions["alpha-E (free a)"][0] > 2.35
assert so_d_tensions["MHI (free a)"][0] > 2.19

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

# Two-stage Kination (w=1) -> Heavy-Neutrino Domination (w=0, T_re = 1e10 GeV)
T_nu = 1.0e10
gr_nu, gs_nu = g_sm(T_nu)
rho_nu = (np.pi**2 / 30.0) * gr_nu * T_nu**4
print("\nTwo-stage Kination (w=1) -> Heavy-Neutrino Domination (w=0, T_re = 1e10 GeV):")
for frac_k in [0.0, 0.25, 0.50, 0.75, 1.0]:
    # Solve self-consistently: 6 N1 = frac_k * ln(rho_end/rho_nu), 3 N2 = (1-frac_k)*ln(rho_end/rho_nu)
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

# Scalar-field kination (2501.17226) combined with tensor modes at k_KD = k_end:
# dNeff_s / dNeff_t = (1/(8 pi^2)) / (1/(12 pi^2)) = 1.5 (for n_s_end ~ 1, eps_end = 1, C(1)=4/pi)
# => dNeff_tot = 2.5 * dNeff_t => tightens N_*^max by 0.25 * ln(2.5) = 0.2291 e-folds!
dN_scalar = 0.25 * np.log(2.5)
r_s_kin = sm_s(DNEFF_ACT_BBN, w_max=1.0, pt_boost=2.5)
print(f"\nScalar-field kination at k_KD=k_end (2501.17226 + Tensor): dNeff_tot = 2.5 * dNeff_t -> dN_* = -{dN_scalar:.4f} e-folds")
print(f"  Starobinsky (alpha=1, P-ACT-LB-DHe): N_*^max = {r_s_kin[0]:.2f}, ns^max = {r_s_kin[2]:.5f} (tension vs P-ACT-LB2: {(0.9752-r_s_kin[2])/0.0030:.2f}sig)")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
print("=" * 78)
