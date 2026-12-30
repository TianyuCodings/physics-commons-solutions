#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000498 (PC-498):
"Infinite-Rank Interval-Certified Eliashberg Bounds, Bimodal Stability Transitions,
and Sub-Megabar Necessary Conditions for Near-Room-Temperature Hydride Superconductivity"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no numba).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import csv
import hashlib
import time
from pathlib import Path

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq, linprog, minimize, minimize_scalar

t_start = time.perf_counter()

# ==============================================================================
# 0. EXACT SI / CODATA 2018 PHYSICAL CONSTANTS
# ==============================================================================
HBAR = 1.054571817e-34      # J s
KB   = 1.380649e-23         # J K^-1
EV   = 1.602176634e-19      # J eV^-1
AMU  = 1.66053906660e-27    # kg
M_H  = 1.00784 * AMU        # kg (standard atomic weight of H)
ANG  = 1.0e-10              # m
PHI_0 = 2.067833848e-15     # Wb = T m^2
GAMMA_B_MHZ_G = 2.802       # MHz G^-1 (NV-center electron gyromagnetic ratio)

# Conversion: sqrt(I_2) [K] corresponding to Hopfield parameter eta_H = 1 eV / A^2
W_1EV_A2_K = (HBAR / KB) * np.sqrt((EV / ANG**2) / M_H)  # 747.3564 K
K_TO_MEV   = (KB / EV) * 1.0e3                           # 0.08617333 meV / K

def sqrtI2_K_to_etaH(sqrtI2_K):
    return (sqrtI2_K / W_1EV_A2_K) ** 2

print("=" * 94)
print("PC-000498 VERIFICATION SUITE (INFINITE-RANK TAIL + CONTINUOUS-INTERVAL + CONTINUOUS-T)")
print("=" * 94)
print(f"Physical scale: eta_H = 1 eV/A^2 <-> sqrt(I_2) = {W_1EV_A2_K:.4f} K = {W_1EV_A2_K * K_TO_MEV:.4f} meV")
assert abs(W_1EV_A2_K - 747.3564) < 0.001

# ==============================================================================
# 1. PROPOSITION 1 (LEMMA 1): EXACT LEE-RAINER KERNEL g(x) & ANALYTICAL IDENTITIES
# ==============================================================================
print("\n[SECTION 1] Proposition 1 (Lemma 1): Lee-Rainer Kernel g(x) Exact Series, Monotonicity & Negative Lobe")

def g_series_direct(x, N=3000):
    """Direct real Matsubara series g(x) = 6x^2 - 12x^4 sum_{n>=1} n(3n^2-x^2)/(n^2+x^2)^3 + EM tail."""
    x = np.asarray(x, dtype=float)
    shp = x.shape
    xf = x.ravel()
    u = xf * xf
    n = np.arange(1, N + 1, dtype=float)[:, None]
    n2 = n * n
    s = np.sum(n * (3.0 * n2 - u[None, :]) / (n2 + u[None, :]) ** 3, axis=0)
    M2 = (N + 0.5) ** 2
    V = M2 + u
    return (6.0 * u - 12.0 * (u * u) * (s + 1.5 / V - u / (V * V))).reshape(shp)

def g_exact(x, M=28):
    """Fast vectorized exact evaluation of g(x) = 6x^2 + 12x^3 Im psi'(ix) + 6x^4 Re psi''(ix):
    polygamma shift recurrence + Stirling (M=28) for x < 12, and exact Bernoulli asymptotic
    expansion for x >= 12. Accurate to < 1e-11 across all x in (0, inf)."""
    x = np.asarray(x, dtype=float)
    shp = x.shape
    xf = x.ravel()
    out = np.empty_like(xf)
    big = xf >= 12.0
    if np.any(big):
        xb = xf[big]
        inv_u = 1.0 / (xb * xb)
        val = np.full_like(xb, -1.0)
        p = inv_u
        for c in (-3.0 / 5.0, -5.0 / 7.0, -7.0 / 5.0, -45.0 / 11.0,
                  -6.0 * 11.0 * 691.0 / 2730.0, -6.0 * 13.0 * 7.0 / 6.0, -6.0 * 15.0 * 3617.0 / 510.0):
            val = val + c * p
            p = p * inv_u
        out[big] = val
    small = ~big
    if np.any(small):
        xs = xf[small]
        u = xs * xs
        z = 1j * xs
        k = np.arange(1, M, dtype=float)[:, None]
        inv_zk = 1.0 / (k + z[None, :])
        inv_zk2 = inv_zk * inv_zk
        psi1_sum = np.sum(inv_zk2, axis=0)
        psi2_sum = -2.0 * np.sum(inv_zk2 * inv_zk, axis=0)
        zm = M + z
        inv_m = 1.0 / zm
        inv_m2 = inv_m * inv_m
        inv_m3 = inv_m2 * inv_m
        inv_m5 = inv_m3 * inv_m2
        inv_m7 = inv_m5 * inv_m2
        psi1 = psi1_sum + inv_m + 0.5 * inv_m2 + (1.0 / 6.0) * inv_m3 - (1.0 / 30.0) * inv_m5 + (1.0 / 42.0) * inv_m7
        psi2 = psi2_sum - inv_m2 - inv_m3 - 0.5 * (inv_m2 * inv_m2) + (1.0 / 6.0) * (inv_m3 * inv_m3) - (1.0 / 6.0) * (inv_m5 * inv_m3)
        out[small] = 6.0 * u + 12.0 * (u * xs) * np.imag(psi1) + 6.0 * (u * u) * np.real(psi2)
    return out.reshape(shp)

test_xs = np.array([0.01, 0.05, 0.2, 0.327321, 0.519989, 1.0, 1.26848, 2.5, 5.0])
max_id_err = float(np.max(np.abs(g_series_direct(test_xs, N=3000) - g_exact(test_xs))))
err_x20 = float(abs(g_series_direct(20.0, N=3000) - g_exact(20.0)))
print(f"  Algebraic identity max |g_series - g_polygamma| over x in [0.01, 5.0]: {max_id_err:.2e} (at x=20: {err_x20:.2e})")
assert max_id_err < 1e-9 and err_x20 < 2e-8

res_max = minimize_scalar(lambda x: -float(g_exact(x)), bounds=(0.2, 0.45),
                          method="bounded", options={"xatol": 1e-13})
res_min = minimize_scalar(lambda x: float(g_exact(x)), bounds=(0.8, 1.8),
                          method="bounded", options={"xatol": 1e-13})
X_MAX, G_MAX = float(res_max.x), float(-res_max.fun)
X_MIN, G_MIN = float(res_min.x), float(res_min.fun)
G_MIN_LB = -1.485  # conservative global lower bound strictly below G_MIN = -1.48481215
X_ZERO = float(brentq(lambda x: float(g_exact(x)), 0.4, 0.7, xtol=1e-13))
X_MONO = float(np.sqrt(4.0 - np.sqrt(13.0)))
LAM_STAR_E = 1.0 / G_MAX

# Verify two-extrema monotonicity of g(x) on (0, 5000] (and continuity across x = 12 switch)
assert abs(float(g_exact(12.0 - 1e-10)) - float(g_exact(12.0))) < 1e-10
assert np.all(np.diff(g_exact(np.geomspace(1e-4, X_MAX, 400))) >= -1e-12)
assert np.all(np.diff(g_exact(np.linspace(X_MAX, X_MIN, 400))) <= 1e-12)
assert np.all(np.diff(g_exact(np.geomspace(X_MIN, 5000.0, 1200))) >= -1e-12)
assert float(np.min(g_exact(np.geomspace(X_MIN, 5000.0, 1200)))) > G_MIN_LB

print(f"  x_max = {X_MAX:.8f}, g_max = {G_MAX:.8f}, lam_*^E = 1/g_max = {LAM_STAR_E:.8f}")
print(f"  x_0 (sign change) = {X_ZERO:.8f}, x_mono = sqrt(4-sqrt(13)) = {X_MONO:.8f}")
print(f"  x_min = {X_MIN:.8f}, g_min = {G_MIN:.8f}, |g_min|/g_max = {-G_MIN / G_MAX:.6f}, x_min/x_max = {X_MIN / X_MAX:.6f}")

a_test = np.linspace(1e-4, 1.0, 2000)
min_lem1_margin = float(np.min(g_exact(a_test * X_MAX) - (a_test ** 2) * G_MAX))
g_large_x = float(g_exact(100.0))
print(f"  Lemma 1 min_{{a in (0,1]}} [g(a*x_max) - a^2*g_max] = {min_lem1_margin:.2e}; g(100) = {g_large_x:.6f} -> -1")
assert abs(X_MAX - 0.32732148) < 1e-6
assert abs(G_MAX - 0.27089315) < 1e-6
assert abs(LAM_STAR_E - 3.69149237) < 1e-5
assert abs(X_ZERO - 0.51998894) < 1e-6
assert abs(X_MIN - 1.26848061) < 1e-6
assert abs(G_MIN - (-1.48481215)) < 1e-6
assert min_lem1_margin >= -1e-12
assert abs(g_large_x + 1.0) < 1e-3

# ==============================================================================
# 2. PROPOSITION 2: INFINITE-RANK TAIL BOUND, LOGARITHMIC CEILING, INTERVAL MODULUS & CONTINUOUS-T CHAIN
# ==============================================================================
print("\n[SECTION 2] Proposition 2: Analytical Infinite-Rank Tail Bounds, High-w Ceiling & Continuous-T Chain")

N_PH_SEARCH = 80    # Candidate-search rank
N_PH_CERT   = 120   # Rigorous tail-adjusted certification rank (padded with exact N->inf bound)

def Phi_mod(varpi):
    """Exact Schur-modulus function Phi(v) = pi*v*coth(pi*v) - 1 (strictly increasing)."""
    v = np.asarray(varpi, dtype=float)
    pv = np.pi * v
    out = np.empty_like(pv)
    small = pv < 1e-4
    out[small] = (pv[small] ** 2) / 3.0 - (pv[small] ** 4) / 45.0
    big = ~small
    out[big] = pv[big] / np.tanh(pv[big]) - 1.0
    return out

def inv_k4_tail_bound(va):
    """Exact analytical upper bound on sum_{k=1}^inf 1/(va^2 + k^2)^2 <= 1/(va^2+1)^2 + int_1^inf dt/(va^2+t^2)^2."""
    va = np.asarray(va, dtype=float)
    va2 = va * va
    small = va < 1e-2
    safe_va = np.where(small, 1.0, va)
    safe_va2 = np.where(small, 1.0, va2)
    big_val = 1.0 / ((va2 + 1.0) ** 2) + (0.5 * np.arctan(safe_va) / safe_va - 0.5 / (va2 + 1.0)) / safe_va2
    return np.where(small, (np.pi ** 4) / 90.0, np.minimum((np.pi ** 4) / 90.0, big_val))

def B_log(varpi):
    """Exact closed-form logarithmic upper bound on rho_E^{(inf)}(w; T, mu*>=0, wc>0):
    B_log(v) = (4/3)*v^2/(v^2+1) + 1 + (1/2)*ln(1+v^2) + (1/2)*ln(2v+1), with B_log'(w) < 5/(3w) for ALL v > 0."""
    v = np.asarray(varpi, dtype=float)
    return (4.0 / 3.0) * (v**2 / (v**2 + 1.0)) + 1.0 + 0.5 * np.log(1.0 + v**2) + 0.5 * np.log(2.0 * v + 1.0)

def g_interval_bounds(xa, xb):
    """Single-pass evaluation of both min_{[xa,xb]} g(x) and min_{[xa,xb]} g(x)/x^2."""
    ga = g_exact(xa)
    gb = g_exact(xb)
    g_lo = np.minimum(ga, gb)
    g_lo = np.where((xa < X_MIN) & (xb > X_MIN), np.minimum(g_lo, G_MIN), g_lo)
    div_gen = np.where(g_lo >= 0.0, g_lo / (xb * xb), g_lo / (xa * xa))
    g_div_lo = np.where(xb <= X_MONO, gb / (xb * xb), div_gen)
    return g_lo, g_div_lo

_IDX_CACHE = {}
def _get_indices(N_ph):
    if N_ph not in _IDX_CACHE:
        n = np.arange(N_ph)
        idx_diff = np.abs(n[:, None] - n[None, :])
        idx_sum = n[:, None] + n[None, :] + 1
        ks = np.arange(0, 2 * N_ph + 1, dtype=float)
        d_inv_sqrt = 1.0 / np.sqrt(2.0 * n + 1.0)
        inv_k2 = np.zeros(2 * N_ph + 1)
        inv_k2[1:] = 1.0 / (np.arange(1, 2 * N_ph + 1, dtype=float) ** 2)
        cs2 = np.concatenate([[0.0], np.cumsum(inv_k2[1:N_ph])])
        M2 = inv_k2[idx_diff] + inv_k2[idx_sum] - np.diag(2.0 * cs2)
        nf = np.arange(N_ph, dtype=float)
        delta2 = 1.5 / (N_ph * (2.0 * N_ph + 1.0))
        a1 = N_ph - nf
        a2 = N_ph + nf + 1.0
        t1 = 1.0 / (a1 ** 4) + 1.0 / (3.0 * a1 ** 3)
        t2 = 1.0 / (a2 ** 4) + 1.0 / (3.0 * a2 ** 3)
        gamma2 = float(np.sqrt(np.sum(2.0 * (t1 + t2) / ((2.0 * nf + 1.0) * (2.0 * N_ph + 1.0)))))
        _IDX_CACHE[N_ph] = (n, idx_diff, idx_sum, ks, d_inv_sqrt, M2, delta2, gamma2)
    return _IDX_CACHE[N_ph]

def tail_adjust_rho(lam_N, w_arr, T, N_ph):
    """Exact 2x2 block-operator analytical upper bound on rho_E^{(inf)}(w) from lam_N (requires N_ph >= wc/(2piT))."""
    v = np.asarray(w_arr, dtype=float) / (2.0 * np.pi * T)
    delta = (v / (2.0 * N_ph + 1.0)) * (np.arctan(v / N_ph) + np.arctan(v / (2.0 * N_ph)))
    nf = np.arange(N_ph, dtype=float)[None, :]
    vv = v[:, None]
    def tail_sq(a, v_in):
        v2 = v_in * v_in
        a2 = a * a
        u = v_in / a
        # For u < 1e-2, exact upper bound int_a^inf v^4/(v^2+t^2)^2 dt <= v^4/(3*a^3) avoids float cancellation
        integ_exact = 0.5 * v_in * np.arctan(u) - 0.5 * (v2 * a) / (v2 + a2)
        integ_small = (v2 * v2) / (3.0 * a2 * a)
        integ = np.where(u < 1e-2, integ_small, np.maximum(0.0, integ_exact))
        return (v2 / (v2 + a2)) ** 2 + integ
    s1 = tail_sq(N_ph - nf, vv)
    s2 = tail_sq(N_ph + nf + 1.0, vv)
    frob2 = np.sum((2.0 * s1 + 2.0 * s2) / ((2.0 * nf + 1.0) * (2.0 * N_ph + 1.0)), axis=1)
    gamma = np.sqrt(frob2)
    return 0.5 * (lam_N + delta + np.sqrt((lam_N - delta) ** 2 + 4.0 * gamma ** 2))

class OperatorEvaluator:
    """Fast O(N^2)-transform evaluator for rho_E^{(N)} and exact analytical infinite-rank upper bound rho_E^{(inf)}_up.
    Uses exact rank-1 identity: (I + 2*mu* u u^T)^{-1/2} = I - kappa * uhat uhat^T."""
    def __init__(self, T, mu_star, wc, N_ph=N_PH_CERT, need_cinf=False):
        self.T = float(T)
        self.mu_star = float(mu_star)
        self.wc = float(wc)
        N_c = int(np.ceil(wc / (2.0 * np.pi * T))) if mu_star > 0.0 else 0
        self.N_eff = max(int(N_ph), N_c + 4)
        n, idx_diff, idx_sum, ks, d_inv_sqrt, M2, delta2, gamma2 = _get_indices(self.N_eff)
        self.n = n
        self.idx_diff = idx_diff
        self.idx_sum = idx_sum
        self.d = d_inv_sqrt
        self.nu2 = (2.0 * np.pi * self.T * ks) ** 2
        if self.mu_star > 0.0:
            mask = np.clip((self.wc - 2.0 * n * np.pi * self.T) / (2.0 * np.pi * self.T), 0.0, 1.0)
            u = d_inv_sqrt * mask
            unorm2 = float(np.dot(u, u))
            if unorm2 > 0.0:
                self.uhat = u / np.sqrt(unorm2)
                self.kap = 1.0 - 1.0 / np.sqrt(1.0 + 2.0 * self.mu_star * unorm2)
            else:
                self.uhat = None
                self.kap = 0.0
        else:
            self.uhat = None
            self.kap = 0.0
        self.cinf_N = None
        self.cinf_up = None
        if need_cinf:
            H2 = self._transform(M2.copy())
            lam2_N = float(eigh(H2, eigvals_only=True, subset_by_index=[self.N_eff - 1, self.N_eff - 1],
                                check_finite=False, driver="evx")[0])
            lam2_up = 0.5 * (lam2_N + delta2 + np.sqrt((lam2_N - delta2) ** 2 + 4.0 * gamma2 ** 2))
            self.cinf_N = float(np.sqrt(lam2_N) / (2.0 * np.pi))
            self.cinf_up = float(np.sqrt(lam2_up) / (2.0 * np.pi))
        self.evals = 0

    def _transform(self, L):
        L *= self.d[:, None]
        L *= self.d[None, :]
        if self.kap > 0.0:
            u = self.uhat
            q = L @ u
            uq = float(np.dot(u, q))
            k = self.kap
            L -= k * (np.outer(u, q) + np.outer(q, u)) - (k * k * uq) * np.outer(u, u)
        return L

    def rho_N_and_up(self, w_arr):
        w_arr = np.asarray(w_arr, dtype=float)
        lam_N = np.empty(len(w_arr), dtype=float)
        N = self.N_eff
        n = self.n
        for j, w in enumerate(w_arr):
            w2 = w * w
            lb = w2 / (w2 + self.nu2)
            cs = np.concatenate([[0.0], np.cumsum(lb[1:N])])
            L = lb[self.idx_diff] + lb[self.idx_sum]
            L[n, n] -= lb[0] + 2.0 * cs
            H = self._transform(L)
            lam_N[j] = eigh(H, eigvals_only=True, subset_by_index=[N - 1, N - 1],
                            check_finite=False, driver="evx")[0]
        self.evals += len(w_arr)
        return lam_N, tail_adjust_rho(lam_N, w_arr, self.T, N)

def compute_rho_E_fast(T, w_grid, mu_star, wc, N_ph=N_PH_SEARCH, need_cinf=False):
    ev = OperatorEvaluator(T, mu_star, wc, N_ph=N_ph, need_cinf=need_cinf)
    lam_N, _ = ev.rho_N_and_up(w_grid)
    return lam_N, ev.cinf_N

def exact_eliashberg_rho(T, w_grid, lam, mu_star, wc, N_ph=N_PH_CERT):
    ev = OperatorEvaluator(T, mu_star, wc, N_ph=N_ph, need_cinf=False)
    N = ev.N_eff
    w2 = np.asarray(w_grid, dtype=float)[:, None] ** 2
    lb = np.asarray(lam, dtype=float) @ (w2 / (w2 + ev.nu2[None, :]))
    cs = np.concatenate([[0.0], np.cumsum(lb[1:N])])
    L = lb[ev.idx_diff] + lb[ev.idx_sum]
    L[ev.n, ev.n] -= lb[0] + 2.0 * cs
    H = ev._transform(L)
    return float(eigh(H, eigvals_only=True, subset_by_index=[N - 1, N - 1],
                      check_finite=False, driver="evx")[0])

def solve_einstein_Tc(lam, mu_star, wc, w_E=1.0, N_ph=N_PH_CERT):
    def f(T):
        return exact_eliashberg_rho(T, [w_E], [lam], mu_star, wc, N_ph) - 1.0
    lo = 0.02 * w_E
    if f(lo) < 0.0:
        lo = 0.005 * w_E
        if f(lo) < 0.0:
            return 0.0
    hi = 0.6 * w_E * np.sqrt(max(lam, 1.0))
    while f(hi) > 0.0:
        hi *= 2.0
    return float(brentq(f, lo, hi, rtol=1e-7))

def true_xi(w_grid, lam):
    w_arr = np.asarray(w_grid, dtype=float)
    l_arr = np.asarray(lam, dtype=float)
    nz = np.where(l_arr > 1e-12)[0]
    ws, ls = w_arr[nz], l_arr[nz]
    taus = np.geomspace(np.min(ws) * 0.05, np.max(ws) * 15.0, 450)
    vals = g_exact(ws[None, :] / taus[:, None]) @ ls
    imax = int(np.argmax(vals))
    t_lo = taus[max(0, imax - 2)]
    t_hi = taus[min(len(taus) - 1, imax + 2)]
    res = minimize_scalar(lambda t: -float(np.dot(g_exact(ws / t), ls)),
                          bounds=(t_lo, t_hi), method="bounded", options={"xatol": 1e-10})
    return max(float(vals[imax]), float(-res.fun))

def theta_ab(Ta, Tb, mu_star, wc):
    """Exact Cauchy-Schwarz B0 comparison factor: v^T B0(Ta) v <= (1 + theta_ab) v^T B0(T) v for all T in [Ta, Tb]."""
    if mu_star <= 0.0 or Tb <= Ta:
        return 0.0
    Nmax = int(np.ceil(wc / (2.0 * np.pi * Ta))) + 2
    n = np.arange(Nmax, dtype=float)
    ma = np.clip((wc - 2.0 * n * np.pi * Ta) / (2.0 * np.pi * Ta), 0.0, 1.0)
    mb = np.clip((wc - 2.0 * n * np.pi * Tb) / (2.0 * np.pi * Tb), 0.0, 1.0)
    eps2 = float(np.sum(((ma - mb) ** 2) / (2.0 * n + 1.0)))
    r = 2.0 * mu_star * eps2
    return float(0.5 * (r + np.sqrt(r * r + 4.0 * r)))

# 2a. Verify Proposition 2(ii) infinite-rank tail bound across N=80, 120, 160 vs 2N
w_tail_chk = np.array([0.1, 0.5, 1.0, 3.0, 10.0])
for N_chk in [80, 120, 160]:
    ev_N = OperatorEvaluator(0.12, 0.13, 10.0, N_ph=N_chk, need_cinf=True)
    ev_2N = OperatorEvaluator(0.12, 0.13, 10.0, N_ph=2 * N_chk, need_cinf=True)
    rN, rUp = ev_N.rho_N_and_up(w_tail_chk)
    r2N, _ = ev_2N.rho_N_and_up(w_tail_chk)
    assert np.all(r2N >= rN - 1e-12) and np.all(rUp >= r2N)
    assert ev_N.cinf_up >= ev_2N.cinf_N >= ev_N.cinf_N - 1e-12
    print(f"  Tail bound check (T=0.12, mu*=0.13, N={N_chk:3d}): w=1.0 actual={r2N[2]-rN[2]:.2e} <= bound={rUp[2]-rN[2]:.2e} (rel={(rUp[2]-rN[2])/rN[2]:.2e}); c_inf bound={ev_N.cinf_up-ev_N.cinf_N:.2e}")

# 2b. Verify Proposition 2(v) logarithmic high-w ceiling B_log(varpi) and exact derivative bound v*B_log'(v) < 5/3
ev_mu0 = OperatorEvaluator(1.0 / (2.0 * np.pi), 0.0, 10.0, N_ph=300)
vs_chk = np.array([0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 25.0, 50.0, 100.0])
r_v, _ = ev_mu0.rho_N_and_up(vs_chk)
bl_v = B_log(vs_chk)
assert np.all(bl_v > r_v)
vd_chk = np.geomspace(1e-4, 1e5, 50000)
v_dB = (8.0 / 3.0) * (vd_chk**2 / (vd_chk**2 + 1.0)**2) + (vd_chk**2 / (vd_chk**2 + 1.0)) + (vd_chk / (2.0 * vd_chk + 1.0))
sos_gap = (vd_chk * (vd_chk**2 - 2.0)**2 + 2.0 * (vd_chk**2 - vd_chk - 1.0)**2 + (vd_chk - 0.5)**2 + 2.75) / (3.0 * (2.0 * vd_chk + 1.0) * (vd_chk**2 + 1.0)**2)
assert float(np.max(np.abs((5.0 / 3.0 - v_dB) - sos_gap))) < 1e-12
assert float(np.max(v_dB)) < 5.0 / 3.0
print(f"  Logarithmic high-w bound B_log(varpi) > rho_E(varpi; mu*=0): at varpi=100, rho_E={r_v[-1]:.4f} < B_log={bl_v[-1]:.4f} (ratio {bl_v[-1]/r_v[-1]:.2f}x); max v*B_log'(v)={float(np.max(v_dB)):.6f} < 5/3")

# 2c. Verify Proposition 2(iii) small-w bound & Proposition 2(iv) frequency-interval modulus
ev_m = OperatorEvaluator(0.12, 0.13, 10.0, N_ph=120, need_cinf=True)
r_s, _ = ev_m.rho_N_and_up(np.array([0.05, 0.20, 0.25]))
assert r_s[0] / (0.05 ** 2) <= (ev_m.cinf_up / 0.12) ** 2 + (0.05 ** 2) / (360.0 * 0.12 ** 4)
assert r_s[2] <= r_s[1] + float(Phi_mod(0.25 / (2.0 * np.pi * 0.12)) - Phi_mod(0.20 / (2.0 * np.pi * 0.12)))
print(f"  Small-w bound & Schur-Phi frequency-interval modulus verified cleanly. [{time.perf_counter()-t_start:.1f}s]")

# ==============================================================================
# CONTINUOUS-DOMAIN + INFINITE-RANK ADAPTIVE INTERVAL CERTIFIER
# ==============================================================================
def certify_dual_continuous_inf(T, y_sp, t_sp, alpha, beta, mu_star, wc, xi_0,
                                I2_max=None, A_max=None, bounded_support=False,
                                wmax=1.0, N_ph=N_PH_CERT, target_U=1.0 - 1e-6, ev=None):
    """
    Certifies the dual inequality on ALL of (0, wmax] or (0, inf) for the infinite-dimensional
    Eliashberg operator (N -> inf) via:
      1. Near-zero (0, w0]: Prop. 2(iii) + Lemma 1 monotonicity of g(x)/x^2
      2. Middle [w0, w_hi]: adaptive interval bisection with min(rho/w^2 bound, Phi modulus)
         and Prop. 2(ii) analytical N -> inf tail bound rho_E^{(inf)} <= rho_E^{(N)}_up
      3. High-w [w_hi, inf): Prop. 2(v) exact closed-form logarithmic ceiling B_log.
    """
    if ev is None or ev.cinf_up is None:
        ev = OperatorEvaluator(T, mu_star, wc, N_ph=N_ph, need_cinf=True)
    sum_y = float(np.sum(y_sp))
    base_U = xi_0 * sum_y + (alpha * I2_max if I2_max is not None else 0.0) + (beta * A_max if A_max is not None else 0.0)
    budget_U = max(0.0, target_U - base_U)

    min_t = float(np.min(t_sp)) if len(t_sp) > 0 else 10.0
    w0_cap = min(0.50 * min_t, 0.25 * wmax if bounded_support else 0.20)
    if bounded_support and I2_max is None and A_max is None:
        w0_cap = min(w0_cap, 0.60 / X_MAX)

    w0 = min(0.004, w0_cap)
    cands = np.geomspace(w0, max(w0 * 1.01, w0_cap), 20)

    if I2_max is not None:
        budget_par = budget_U / I2_max
        for wcand in cands:
            lhs0 = (ev.cinf_up / T) ** 2 + (wcand ** 2) / (360.0 * T ** 4)
            rhs0 = (float(np.sum(y_sp * g_exact(wcand / t_sp) / (wcand ** 2))) if len(t_sp) > 0 else 0.0) + alpha
            if lhs0 - rhs0 <= 0.75 * budget_par:
                w0 = float(wcand)
            else:
                break
        lhs0 = (ev.cinf_up / T) ** 2 + (w0 ** 2) / (360.0 * T ** 4)
        rhs0 = (float(np.sum(y_sp * g_exact(w0 / t_sp) / (w0 ** 2))) if len(t_sp) > 0 else 0.0) + alpha
        slack_0 = max(0.0, lhs0 - rhs0)

        if bounded_support:
            w_hi = wmax
        else:
            a_eff = max(alpha, 1e-4)
            w_hi = max(6.0, np.sqrt(5.0 / (6.0 * a_eff)) + 0.5)
            while (a_eff * w_hi * w_hi + G_MIN_LB * sum_y) < float(B_log(w_hi / (2.0 * np.pi * T))) + 0.05:
                w_hi *= 1.35
            assert 2.0 * a_eff * w_hi >= 5.0 / (3.0 * w_hi)

        if bounded_support:
            wa = np.geomspace(w0, w_hi, 65, endpoint=False)
        else:
            wa = np.concatenate([np.geomspace(w0, min(2.0, w_hi * 0.5), 55, endpoint=False),
                                 np.geomspace(min(2.0, w_hi * 0.5), w_hi, 25, endpoint=False)])
        wb = np.concatenate([wa[1:], [w_hi]])
        _, rho_a = ev.rho_N_and_up(wa)

        tol_def = max(budget_par * 0.90, 4e-4)
        max_def = 0.0
        for it in range(11):
            va = wa / (2.0 * np.pi * T)
            lhs_div = rho_a / (wa * wa) + 4.0 * (wb * wb - wa * wa) * inv_k4_tail_bound(va) / ((2.0 * np.pi * T) ** 4)
            if len(t_sp) > 0:
                g_lo, g_div_lo = g_interval_bounds(wa[:, None] / t_sp[None, :], wb[:, None] / t_sp[None, :])
                rhs_div = ((g_div_lo / (t_sp[None, :] ** 2)) @ y_sp) + alpha
                rhs_iv = (g_lo @ y_sp) + alpha * (wa * wa)
            else:
                rhs_div = np.full_like(wa, alpha)
                rhs_iv = alpha * (wa * wa)
            def_A = np.maximum(0.0, lhs_div - rhs_div)
            lhs_iv = rho_a + (Phi_mod(wb / (2.0 * np.pi * T)) - Phi_mod(wa / (2.0 * np.pi * T)))
            def_B = np.maximum(0.0, (lhs_iv - rhs_iv) / (wa * wa))
            defects = np.minimum(def_A, def_B)
            good = defects <= tol_def
            if np.any(good):
                max_def = max(max_def, float(np.max(defects[good])))
            bad = np.where(~good)[0]
            if len(bad) == 0 or it == 10 or len(bad) > 1200:
                if len(bad) > 0:
                    max_def = max(max_def, float(np.max(defects[bad])))
                break
            wa_b, wb_b, rho_b = wa[bad], wb[bad], rho_a[bad]
            mids = 0.5 * (wa_b + wb_b)
            _, rho_m = ev.rho_N_and_up(mids)
            wa = np.concatenate([wa_b, mids])
            wb = np.concatenate([mids, wb_b])
            rho_a = np.concatenate([rho_b, rho_m])

        alpha_cert = alpha + max(slack_0, max_def)
        if not bounded_support:
            assert 2.0 * alpha_cert * w_hi >= 5.0 / (3.0 * w_hi)
            assert alpha_cert * w_hi * w_hi + G_MIN_LB * sum_y >= float(B_log(w_hi / (2.0 * np.pi * T)))
        U_cert = xi_0 * sum_y + alpha_cert * I2_max
        return U_cert, alpha_cert, 0.0, 0.0, w_hi, ev.evals

    elif A_max is not None:
        budget_par = budget_U / A_max
        for wcand in cands:
            K0 = (ev.cinf_up / T) ** 2 + (wcand ** 2) / (360.0 * T ** 4)
            S0 = float(np.sum(y_sp * g_exact(wcand / t_sp) / (wcand ** 2))) if len(t_sp) > 0 else 0.0
            if max(0.0, 2.0 * max(0.0, K0 - S0) * wcand - beta) <= 0.75 * budget_par:
                w0 = float(wcand)
            else:
                break
        K0 = (ev.cinf_up / T) ** 2 + (w0 ** 2) / (360.0 * T ** 4)
        S0 = float(np.sum(y_sp * g_exact(w0 / t_sp) / (w0 ** 2))) if len(t_sp) > 0 else 0.0
        slack_0 = max(0.0, 2.0 * max(0.0, K0 - S0) * w0 - beta)

        b_eff = max(beta, 1e-4)
        w_hi = max(15.0, 10.0 / (3.0 * b_eff) + 1.0)
        while (0.5 * b_eff * w_hi + G_MIN_LB * sum_y) < float(B_log(w_hi / (2.0 * np.pi * T))) + 0.05:
            w_hi *= 1.35
        assert 0.5 * b_eff >= 5.0 / (3.0 * w_hi)

        wa = np.concatenate([np.geomspace(w0, 4.0, 55, endpoint=False),
                             np.geomspace(4.0, w_hi, 30, endpoint=False)])
        wb = np.concatenate([wa[1:], [w_hi]])
        _, rho_a = ev.rho_N_and_up(wa)

        tol_def = max(budget_par * 0.90, 4e-4)
        max_def = 0.0
        for it in range(11):
            va = wa / (2.0 * np.pi * T)
            lhs_div = rho_a / (wa * wa) + 4.0 * (wb * wb - wa * wa) * inv_k4_tail_bound(va) / ((2.0 * np.pi * T) ** 4)
            if len(t_sp) > 0:
                g_lo, g_div_lo = g_interval_bounds(wa[:, None] / t_sp[None, :], wb[:, None] / t_sp[None, :])
                rhs_div_y = (g_div_lo / (t_sp[None, :] ** 2)) @ y_sp
                rhs_iv = (g_lo @ y_sp) + 0.5 * beta * wa
            else:
                rhs_div_y = np.zeros_like(wa)
                rhs_iv = 0.5 * beta * wa
            def_A = np.maximum(0.0, 2.0 * wb * np.maximum(0.0, lhs_div - rhs_div_y) - beta)
            lhs_iv = rho_a + (Phi_mod(wb / (2.0 * np.pi * T)) - Phi_mod(wa / (2.0 * np.pi * T)))
            def_B = np.maximum(0.0, (lhs_iv - rhs_iv) / (0.5 * wa))
            defects = np.minimum(def_A, def_B)
            good = defects <= tol_def
            if np.any(good):
                max_def = max(max_def, float(np.max(defects[good])))
            bad = np.where(~good)[0]
            if len(bad) == 0 or it == 10 or len(bad) > 1200:
                if len(bad) > 0:
                    max_def = max(max_def, float(np.max(defects[bad])))
                break
            wa_b, wb_b, rho_b = wa[bad], wb[bad], rho_a[bad]
            mids = 0.5 * (wa_b + wb_b)
            _, rho_m = ev.rho_N_and_up(mids)
            wa = np.concatenate([wa_b, mids])
            wb = np.concatenate([mids, wb_b])
            rho_a = np.concatenate([rho_b, rho_m])

        beta_cert = beta + max(slack_0, max_def)
        assert 0.5 * beta_cert >= 5.0 / (3.0 * w_hi)
        assert 0.5 * beta_cert * w_hi + G_MIN_LB * sum_y >= float(B_log(w_hi / (2.0 * np.pi * T)))
        U_cert = xi_0 * sum_y + beta_cert * A_max
        return U_cert, 0.0, beta_cert, 0.0, w_hi, ev.evals

    else:
        budget_y = budget_U / xi_0
        for wcand in cands:
            lhs0 = (ev.cinf_up / T) ** 2 + (wcand ** 2) / (360.0 * T ** 4)
            rhs0 = float(np.sum(y_sp * g_exact(wcand / t_sp) / (wcand ** 2)))
            denom0 = float(g_exact(wcand * X_MAX / wmax)) / (wcand ** 2)
            if (lhs0 - rhs0) / denom0 <= 0.75 * budget_y:
                w0 = float(wcand)
            else:
                break
        lhs0 = (ev.cinf_up / T) ** 2 + (w0 ** 2) / (360.0 * T ** 4)
        rhs0 = float(np.sum(y_sp * g_exact(w0 / t_sp) / (w0 ** 2)))
        denom0 = float(g_exact(w0 * X_MAX / wmax)) / (w0 ** 2)
        slack_0 = max(0.0, (lhs0 - rhs0) / denom0)

        wa = np.geomspace(w0, wmax, 65, endpoint=False)
        wb = np.concatenate([wa[1:], [wmax]])
        _, rho_a = ev.rho_N_and_up(wa)

        tol_def = max(budget_y * 0.90, 4e-4)
        max_def = 0.0
        for it in range(11):
            va = wa / (2.0 * np.pi * T)
            lhs_div = rho_a / (wa * wa) + 4.0 * (wb * wb - wa * wa) * inv_k4_tail_bound(va) / ((2.0 * np.pi * T) ** 4)
            g_lo, g_div_lo = g_interval_bounds(wa[:, None] / t_sp[None, :], wb[:, None] / t_sp[None, :])
            rhs_div = (g_div_lo / (t_sp[None, :] ** 2)) @ y_sp
            denom_A = g_exact(wb * X_MAX / wmax) / (wb * wb)
            def_A = np.maximum(0.0, (lhs_div - rhs_div) / denom_A)

            lhs_iv = rho_a + (Phi_mod(wb / (2.0 * np.pi * T)) - Phi_mod(wa / (2.0 * np.pi * T)))
            rhs_iv = g_lo @ y_sp
            denom_B = g_exact(wa * X_MAX / wmax)
            def_B = np.maximum(0.0, (lhs_iv - rhs_iv) / denom_B)

            defects = np.minimum(def_A, def_B)
            good = defects <= tol_def
            if np.any(good):
                max_def = max(max_def, float(np.max(defects[good])))
            bad = np.where(~good)[0]
            if len(bad) == 0 or it == 10 or len(bad) > 1200:
                if len(bad) > 0:
                    max_def = max(max_def, float(np.max(defects[bad])))
                break
            wa_b, wb_b, rho_b = wa[bad], wb[bad], rho_a[bad]
            mids = 0.5 * (wa_b + wb_b)
            _, rho_m = ev.rho_N_and_up(mids)
            wa = np.concatenate([wa_b, mids])
            wb = np.concatenate([mids, wb_b])
            rho_a = np.concatenate([rho_b, rho_m])

        y_extra = max(slack_0, max_def)
        U_cert = xi_0 * (sum_y + y_extra)
        return U_cert, 0.0, 0.0, y_extra, wmax, ev.evals

def solve_and_certify_inf(w_lp, taus_lp, G_lp, mu_star, wc, xi_0, T_lo, T_hi,
                          I2_max=None, A_max=None, bounded_support=False,
                          N_ph_cert=N_PH_CERT, fast_dual_only=False, target_U=1.0 - 1e-6):
    rows_A = [G_lp]
    rows_b = [np.full(len(taus_lp), xi_0)]
    if I2_max is not None:
        rows_A.append((w_lp ** 2)[None, :])
        rows_b.append(np.array([I2_max]))
    if A_max is not None:
        rows_A.append((0.5 * w_lp)[None, :])
        rows_b.append(np.array([A_max]))
    A_ub = np.vstack(rows_A)
    b_ub = np.concatenate(rows_b)

    def lp_obj(T, N_ph=N_PH_SEARCH):
        rho_lp, _ = compute_rho_E_fast(T, w_lp, mu_star, wc, N_ph=N_ph)
        res = linprog(-rho_lp, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
        assert res.success, f"LP search failed: {res.message}"
        return float(-res.fun), res

    T_lp = float(brentq(lambda T: lp_obj(T)[0] - 1.0, T_lo, T_hi, rtol=3e-4))
    p_est = 1.70 if I2_max is not None else 1.05

    def eval_cert_at(T):
        ev_c = OperatorEvaluator(T, mu_star, wc, N_ph=N_ph_cert, need_cinf=True)
        _, rho_lp_up = ev_c.rho_N_and_up(w_lp)
        res = linprog(-rho_lp_up, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
        assert res.success, f"LP cert failed: {res.message}"
        duals = -res.ineqlin.marginals
        y_tau = np.maximum(duals[:len(taus_lp)], 0.0)
        idx_ex = len(taus_lp)
        alpha = max(float(duals[idx_ex]), 0.0) if I2_max is not None else 0.0
        if I2_max is not None:
            idx_ex += 1
        beta = max(float(duals[idx_ex]), 0.0) if A_max is not None else 0.0
        nz = np.where(y_tau > 1e-10)[0]
        y_sp, t_sp = y_tau[nz], taus_lp[nz]
        U_c, al_c, be_c, y_ex, w_hi, _ = certify_dual_continuous_inf(
            T, y_sp, t_sp, alpha, beta, mu_star, wc, xi_0,
            I2_max=I2_max, A_max=A_max, bounded_support=bounded_support,
            wmax=float(w_lp[-1]), N_ph=N_ph_cert, target_U=target_U, ev=ev_c)
        duals_out = list(zip(t_sp.tolist(), y_sp.tolist()))
        if y_ex > 0.0:
            duals_out.append((float(w_lp[-1] / X_MAX), y_ex))
        return U_c, res.x, duals_out, al_c, be_c, w_hi

    T_try = T_lp * 1.0030
    U_c, lam0, duals0, al0, be0, w_hi = eval_cert_at(T_try)
    for _ in range(6):
        if U_c <= target_U:
            break
        T_try = T_try * ((U_c / target_U) ** (1.0 / p_est)) * 1.0025
        U_c, lam0, duals0, al0, be0, w_hi = eval_cert_at(T_try)
    assert U_c <= target_U and U_c < 1.0, f"Infinite-rank continuous certification failed: U_c={U_c}"
    T_cert = T_try

    if fast_dual_only:
        return T_cert, T_cert, lam0, duals0, al0, be0, w_hi

    scale = true_xi(w_lp, lam0) / xi_0
    if I2_max is not None:
        scale = max(scale, float(np.sum(lam0 * (w_lp ** 2))) / I2_max)
    if A_max is not None:
        scale = max(scale, float(np.sum(0.5 * lam0 * w_lp)) / A_max)
    lam_feas = lam0 / scale
    T_pr = float(brentq(lambda T: exact_eliashberg_rho(T, w_lp, lam_feas, mu_star, wc, N_ph=N_ph_cert) - 1.0,
                        max(0.005, T_lo * 0.5), T_cert + 0.01, rtol=1e-5))
    return T_pr, T_cert, lam_feas, duals0, al0, be0, w_hi

def verify_continuous_T_chain(T_start, T_cap, w_lp, taus_lp, G_lp, mu_star, wc, xi_0,
                              I2_max=None, A_max=None, bounded_support=False, N_ph_cert=N_PH_CERT):
    """Proposition 2(vi): Proves rho_max^{(inf)}[dnu; T, mu*, wc] < 1 for EVERY real T in [T_start, T_cap]
    WITHOUT assuming T-monotonicity, by exact (T_k, T_{k+1}) chaining (1 + theta_ab)*U(T_k) < 1 - 1e-6."""
    rows_A = [G_lp]
    rows_b = [np.full(len(taus_lp), xi_0)]
    if I2_max is not None:
        rows_A.append((w_lp ** 2)[None, :])
        rows_b.append(np.array([I2_max]))
    if A_max is not None:
        rows_A.append((0.5 * w_lp)[None, :])
        rows_b.append(np.array([A_max]))
    A_ub = np.vstack(rows_A)
    b_ub = np.concatenate(rows_b)

    T_cur = T_start
    steps = 0
    while T_cur < T_cap - 1e-9:
        ev_c = OperatorEvaluator(T_cur, mu_star, wc, N_ph=N_ph_cert, need_cinf=True)
        _, rho_lp_up = ev_c.rho_N_and_up(w_lp)
        res = linprog(-rho_lp_up, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
        assert res.success, f"Continuous-T LP failed at T={T_cur:.5f}: {res.message}"
        duals = -res.ineqlin.marginals
        y_tau = np.maximum(duals[:len(taus_lp)], 0.0)
        idx_ex = len(taus_lp)
        alpha = max(float(duals[idx_ex]), 0.0) if I2_max is not None else 0.0
        if I2_max is not None:
            idx_ex += 1
        beta = max(float(duals[idx_ex]), 0.0) if A_max is not None else 0.0
        nz = np.where(y_tau > 1e-10)[0]
        y_sp, t_sp = y_tau[nz], taus_lp[nz]
        # Generous target budget (40% of headroom) keeps bisection ultra-fast while advancing cleanly
        lp_v = float(-res.fun)
        tgt = min(0.9992, lp_v + 0.40 * max(0.0, 1.0 - lp_v))
        U_cur, _, _, _, _, _ = certify_dual_continuous_inf(
            T_cur, y_sp, t_sp, alpha, beta, mu_star, wc, xi_0,
            I2_max=I2_max, A_max=A_max, bounded_support=bounded_support,
            wmax=float(w_lp[-1]), N_ph=N_ph_cert, target_U=tgt, ev=ev_c)
        assert U_cur < 1.0 - 1e-4, f"Continuous-T chain failed at T={T_cur:.5f}: U={U_cur:.6f}"
        target_th = (1.0 - 1e-5) / U_cur - 1.0
        th_cap = theta_ab(T_cur, T_cap, mu_star, wc)
        if th_cap <= target_th:
            assert (1.0 + th_cap) * U_cur < 1.0 - 1e-6
            steps += 1
            T_cur = T_cap
            break
        T_next = float(brentq(lambda Tb: theta_ab(T_cur, Tb, mu_star, wc) - target_th, T_cur, T_cap, rtol=1e-9))
        assert T_next > T_cur + 1e-7
        assert (1.0 + theta_ab(T_cur, T_next, mu_star, wc)) * U_cur < 1.0 - 1e-6
        T_cur = T_next
        steps += 1
        assert steps <= 35, "Too many continuous-T steps"
    return steps

# ==============================================================================
# 3. RESULT 1: CUTOFF-LIMITED BOUNDS, WIDE mu* SPINODAL BOUNDARY & COUNTEREXAMPLES
# ==============================================================================
print("\n[SECTION 3] Result 1: Infinite-Rank Interval-Certified Cutoff Bounds Tc <= c_w(xi_0, mu*) * w_max (wc = 10 w_max)")
w_grid1 = np.concatenate([np.geomspace(0.015, 0.1, 14, endpoint=False), np.linspace(0.1, 1.0, 42)])
taus1 = np.sort(np.concatenate([np.geomspace(0.005, 10.0, 120), [1.0 / X_MAX]]))
G1 = g_exact(w_grid1[None, :] / taus1[:, None])

RHS_SPINODAL = 6.0 * (X_MAX ** 2) / G_MAX

def xi1_crit_fn(xi, mu_s, N_ph=N_PH_SEARCH):
    lam0 = xi / G_MAX
    tc_E = solve_einstein_Tc(lam0, mu_s, 10.0, 1.0, N_ph=N_ph)
    if tc_E <= 0.0:
        return 1e6
    _, ci = compute_rho_E_fast(tc_E, np.array([1.0]), mu_s, 10.0, N_ph=N_ph, need_cinf=True)
    return lam0 * ((ci / tc_E) ** 2) - RHS_SPINODAL

mu_star_xi1_05 = float(brentq(lambda m: xi1_crit_fn(0.5, m, N_ph=N_PH_CERT), 0.15, 0.30, xtol=1e-5))
print(f"  Spinodal crossing xi_1^crit(mu*) = 0.5 occurs at mu* = {mu_star_xi1_05:.5f}")
assert abs(mu_star_xi1_05 - 0.23173) < 5e-4

def xi2_tangency_fn(xi, mu_s, N_ph=N_PH_SEARCH):
    lam0 = xi / G_MAX
    w_E = 1.0 / np.sqrt(lam0)
    tc_E = solve_einstein_Tc(lam0, mu_s, 10.0, w_E, N_ph=N_ph)
    if tc_E <= 0.0:
        return 1e6
    eps = 1e-4 * w_E
    rho_3, ci = compute_rho_E_fast(tc_E, np.array([w_E - eps, w_E, w_E + eps]), mu_s, 10.0, N_ph=N_ph, need_cinf=True)
    al = (rho_3[2] - rho_3[0]) / (4.0 * eps * w_E)
    y1 = (rho_3[1] - al * (w_E ** 2)) / G_MAX
    return (ci / tc_E) ** 2 - (6.0 * (X_MAX ** 2) / (w_E ** 2) * y1 + al)

mu_star_xi2_1 = float(brentq(lambda m: xi2_tangency_fn(1.0, m, N_ph=N_PH_CERT), 0.05, 0.25, xtol=1e-5))
print(f"  Tangency crossing xi_2^crit(mu*) = 1.0 occurs at mu* = {mu_star_xi2_1:.5f}")
assert abs(mu_star_xi2_1 - 0.13443) < 5e-4

print("\n  Wide-Range Phase Boundaries across mu* in [0.00, 1.00] (13 values):")
wide_mus = [0.00, 0.05, 0.10, 0.13, 0.16, 0.20, 0.25, 0.30, 0.35, 0.39, 0.50, 0.70, 1.00]
xi1_map, xi2_map = {}, {}
prev_x1, prev_x2 = 0.20, 0.60
for m in wide_mus:
    x1 = float(brentq(lambda x: xi1_crit_fn(x, m, N_ph=N_PH_SEARCH), prev_x1, 1.2, xtol=2e-5))
    x2 = float(brentq(lambda x: xi2_tangency_fn(x, m, N_ph=N_PH_SEARCH), prev_x2, 2.2, xtol=1e-4))
    prev_x1, prev_x2 = x1, x2
    xi1_map[m] = x1
    xi2_map[m] = x2
    assert x2 > 0.72 > 0.50
print("    " + " | ".join(f"mu*={m:.2f}:({xi1_map[m]:.4f},{xi2_map[m]:.4f})" for m in wide_mus[:7]))
print("    " + " | ".join(f"mu*={m:.2f}:({xi1_map[m]:.4f},{xi2_map[m]:.4f})" for m in wide_mus[7:]))
assert all(xi1_map[wide_mus[i]] < xi1_map[wide_mus[i + 1]] for i in range(len(wide_mus) - 1))
assert all(xi2_map[wide_mus[i]] < xi2_map[wide_mus[i + 1]] for i in range(len(wide_mus) - 1))

print(f"\n  {'mu*':>5s} | {'xi0':>4s} | {'xi1_crit':>8s} | {'Tc_Einst':>8s} | {'Tc_Primal':>9s} | {'Tc_CertUp':>9s} | {'Gap%':>5s} | {'Gain%':>6s} | {'wmax_min(273/290 K)':>20s}")
res1_tbl = {}
for mu_s in [0.00, 0.10, 0.13, 0.16, 0.20, 0.25, 0.35, 0.39, 0.50]:
    xi_c1 = xi1_map[mu_s]
    for xi_0 in [0.5, 1.0]:
        tc_E = solve_einstein_Tc(xi_0 / G_MAX, mu_s, 10.0, 1.0, N_ph=N_PH_CERT)
        if xi_0 >= xi_c1 + 1e-4:
            # Verify spinodal sufficiency on ALL of (0, 1] with N->inf tail bound!
            tgt_r1 = 0.9985 if (xi_0 in (0.5, 1.0) and mu_s in (0.13, 0.25, 0.39)) else 1.0 - 1e-6
            T_cert = tc_E * 1.0020
            for _ in range(12):
                ev_s = OperatorEvaluator(T_cert, mu_s, 10.0, N_ph=N_PH_CERT, need_cinf=True)
                _, r1_up = ev_s.rho_N_and_up(np.array([1.0]))
                y1_s = float(r1_up[0]) / G_MAX
                U_s, _, _, _, _, _ = certify_dual_continuous_inf(
                    T_cert, np.array([y1_s]), np.array([1.0 / X_MAX]),
                    0.0, 0.0, mu_s, 10.0, xi_0, bounded_support=True, wmax=1.0,
                    N_ph=N_PH_CERT, target_U=tgt_r1, ev=ev_s)
                if U_s <= tgt_r1:
                    break
                T_cert *= 1.0020
            assert U_s <= tgt_r1 and U_s < 1.0, f"Spinodal interval cert failed: U_s={U_s}"
            T_pr = tc_E
        else:
            T_pr, T_cert, lam_f, _, _, _, _ = solve_and_certify_inf(
                w_grid1, taus1, G1, mu_s, 10.0, xi_0, tc_E * 0.9, 0.30, bounded_support=True, target_U=0.9985)
            def neg_rho_t1(p):
                w1 = 1.0 / (1.0 + np.exp(-p[0]))
                r_l = np.exp(p[1])
                sc = true_xi([w1, 1.0], [r_l, 1.0]) / xi_0
                return -exact_eliashberg_rho(max(T_pr, tc_E), [w1, 1.0], [r_l / sc, 1.0 / sc], mu_s, 10.0, N_ph=N_PH_SEARCH)
            opt1 = minimize(neg_rho_t1, [np.log(0.25 / 0.75), np.log(4.0)], method="Nelder-Mead",
                            options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 80})
            w1_o, rl_o = 1.0 / (1.0 + np.exp(-opt1.x[0])), np.exp(opt1.x[1])
            sc_o = true_xi([w1_o, 1.0], [rl_o, 1.0]) / xi_0
            T_2pk = float(brentq(lambda T: exact_eliashberg_rho(T, [w1_o, 1.0], [rl_o / sc_o, 1.0 / sc_o], mu_s, 10.0, N_ph=N_PH_CERT) - 1.0,
                                 tc_E * 0.95, T_cert + 0.01, rtol=1e-6))
            T_pr = max(T_pr, T_2pk, tc_E)
        gap = (T_cert - T_pr) / T_pr * 100.0
        gain = (T_pr - tc_E) / tc_E * 100.0
        res1_tbl[(mu_s, xi_0)] = (xi_c1, tc_E, T_pr, T_cert)
        print(f"  {mu_s:5.2f} | {xi_0:4.1f} | {xi_c1:8.4f} | {tc_E:8.5f} | {T_pr:9.5f} | {T_cert:9.5f} | {gap:4.2f}% | {gain:+5.2f}% | {273.15 / T_cert:8.1f} / {290.0 / T_cert:8.1f} K")

assert res1_tbl[(0.39, 0.5)][2] > res1_tbl[(0.39, 0.5)][1] * 1.02

print("  Continuous-T chaining for Result 1 (starting right at T_cert, xi <= 0.5 & 1.0, zero T-monotonicity assumed):")
for xi_chk in [0.5, 1.0]:
    T_cap = res1_tbl[(0.00, xi_chk)][3]
    for m_chk in [0.13, 0.25, 0.39]:
        T_s = res1_tbl[(m_chk, xi_chk)][3]
        n_st = verify_continuous_T_chain(T_s, T_cap, w_grid1, taus1, G1, m_chk, 10.0, xi_chk, bounded_support=True)
        print(f"    xi<={xi_chk:.1f}, mu*={m_chk:.2f}: proved rho_max^(inf) < 1 on ALL [{T_s:.5f}, {T_cap:.5f}] in {n_st:2d} exact steps (+ all T > {T_cap:.5f} analytically)")

print("\n  Explicit Counterexamples Disproving Unrestricted Einstein Optimality on (0, w_max] (mu* = 0, xi < 0.2873):")
for xi_0, exp_gain_lb in [(0.15, 35.0), (0.20, 9.0), (0.25, 1.0)]:
    tc_E = solve_einstein_Tc(xi_0 / G_MAX, 0.0, 10.0, 1.0, N_ph=N_PH_CERT)
    T_pr, T_cert, lam_f, _, _, _, _ = solve_and_certify_inf(
        w_grid1, taus1, G1, 0.0, 10.0, xi_0, tc_E, 0.16, bounded_support=True)
    def neg_rho_ce(p):
        w1 = 1.0 / (1.0 + np.exp(-p[0]))
        r_l = np.exp(p[1])
        sc = true_xi([w1, 1.0], [r_l, 1.0]) / xi_0
        return -exact_eliashberg_rho(T_pr, [w1, 1.0], [r_l / sc, 1.0 / sc], 0.0, 10.0, N_ph=N_PH_SEARCH)
    opt_c = minimize(neg_rho_ce, [np.log(0.16 / 0.84), np.log(5.5)], method="Nelder-Mead",
                     options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 80})
    w1_c, rl_c = 1.0 / (1.0 + np.exp(-opt_c.x[0])), np.exp(opt_c.x[1])
    sc_c = true_xi([w1_c, 1.0], [rl_c, 1.0]) / xi_0
    l1_c, l2_c = rl_c / sc_c, 1.0 / sc_c
    T_2c = float(brentq(lambda T: exact_eliashberg_rho(T, [w1_c, 1.0], [l1_c, l2_c], 0.0, 10.0, N_ph=N_PH_CERT) - 1.0,
                        tc_E * 0.95, T_cert + 0.01, rtol=1e-6))
    T_best = max(T_pr, T_2c)
    xi_chk = true_xi([w1_c, 1.0], [l1_c, l2_c])
    gain = (T_best - tc_E) / tc_E * 100.0
    gap = (T_cert - T_best) / T_best * 100.0
    print(f"    xi={xi_0:.2f}: Einstein={tc_E:.5f} | 2-Peak Primal={T_best:.5f} ({gain:+.2f}%) | CertUp={T_cert:.5f} (gap={gap:.2f}%) | w1={w1_c:.4f}(lam1={l1_c:.3f}), w2=1.0(lam2={l2_c:.3f}), xi={xi_chk:.5f}")
    assert xi_chk <= xi_0 + 1e-6 and gain > exp_gain_lb
print(f"  [Section 3 elapsed: {time.perf_counter()-t_start:.1f}s]")

# ==============================================================================
# 4. RESULT 2: HOPFIELD SECOND-MOMENT BOUNDS & BIMODAL STABILIZATION TRANSITION
# ==============================================================================
print("\n[SECTION 4] Result 2: Infinite-Rank Interval-Certified Hopfield Bounds Tc <= c_2(xi_0, mu*) * sqrt(I_2) (wc = 10 sqrt(I_2))")
w_grid2 = np.geomspace(0.04, 3.0, 56)
taus2 = np.sort(np.concatenate([np.geomspace(0.012, 12.0, 120), [np.sqrt(G_MAX) / X_MAX]]))
G2 = g_exact(w_grid2[None, :] / taus2[:, None])

print(f"  {'mu*':>5s} | {'xi0':>4s} | {'xi2_crit':>8s} | {'Tc_Einst':>8s} | {'Tc_Primal':>9s} | {'Tc_CertUp':>9s} | {'Gap%':>5s} | {'Gain%':>6s} | {'w_hi':>4s} | {'etaH_min(273/290 eV/A2)':>23s}")
res2_tbl = {}
bimodal_details = []
for mu_s in [0.00, 0.10, 0.13, 0.16, 0.20, 0.25, 0.35, 0.39, 0.50]:
    xi_c2 = xi2_map[mu_s]
    xis_r2 = [0.3, 0.5, 1.0] if mu_s in [0.00, 0.13, 0.25, 0.39, 0.50] else [0.5, 1.0]
    for xi_0 in xis_r2:
        lam_E = xi_0 / G_MAX
        w_E = 1.0 / np.sqrt(lam_E)
        tc_E = solve_einstein_Tc(lam_E, mu_s, 10.0, w_E, N_ph=N_PH_CERT)
        tgt_U = 0.9980 if (xi_0 in (0.5, 1.0) and mu_s in (0.13, 0.25, 0.39)) else 1.0 - 1e-6
        if xi_0 >= xi_c2 + 1e-3:
            T_cert = tc_E * 1.0020
            eps = 1e-4 * w_E
            ev_tg = OperatorEvaluator(T_cert, mu_s, 10.0, N_ph=N_PH_CERT, need_cinf=True)
            _, r3 = ev_tg.rho_N_and_up(np.array([w_E - eps, w_E, w_E + eps]))
            al_tg = max((r3[2] - r3[0]) / (4.0 * eps * w_E), 1e-6)
            y1_tg = max((r3[1] - al_tg * w_E * w_E) / G_MAX, 0.0)
            U_tg, _, _, _, w_hi, _ = certify_dual_continuous_inf(
                T_cert, np.array([y1_tg]), np.array([w_E / X_MAX]),
                al_tg, 0.0, mu_s, 10.0, xi_0, I2_max=1.0, bounded_support=False,
                N_ph=N_PH_CERT, target_U=tgt_U, ev=ev_tg)
            while U_tg > tgt_U:
                T_cert *= 1.0015
                ev_tg = OperatorEvaluator(T_cert, mu_s, 10.0, N_ph=N_PH_CERT, need_cinf=True)
                _, r3 = ev_tg.rho_N_and_up(np.array([w_E - eps, w_E, w_E + eps]))
                al_tg = max((r3[2] - r3[0]) / (4.0 * eps * w_E), 1e-6)
                y1_tg = max((r3[1] - al_tg * w_E * w_E) / G_MAX, 0.0)
                U_tg, _, _, _, w_hi, _ = certify_dual_continuous_inf(
                    T_cert, np.array([y1_tg]), np.array([w_E / X_MAX]),
                    al_tg, 0.0, mu_s, 10.0, xi_0, I2_max=1.0, bounded_support=False,
                    N_ph=N_PH_CERT, target_U=tgt_U, ev=ev_tg)
            assert U_tg <= tgt_U and U_tg < 1.0, f"Tangency interval cert failed: U_tg={U_tg}"
            T_pr, duals, al, lam_f = tc_E, [(w_E / X_MAX, y1_tg)], al_tg, None
        else:
            T_pr, T_cert, lam_f, duals, al, _, w_hi = solve_and_certify_inf(
                w_grid2, taus2, G2, mu_s, 10.0, xi_0,
                max(0.02, tc_E * 0.95), min(0.18, tc_E * 2.3 + 0.02),
                I2_max=1.0, bounded_support=False, target_U=tgt_U)
            T_pr = max(T_pr, tc_E)
        if xi_0 == 0.5 and mu_s in [0.00, 0.13, 0.25, 0.39] and lam_f is not None:
            nz = np.where(lam_f > 1e-3)[0]
            clusters = []
            for idx in nz:
                if not clusters or idx > clusters[-1][-1] + 2:
                    clusters.append([idx])
                else:
                    clusters[-1].append(idx)
            peaks = sorted([(float(np.sum(lam_f[c] * w_grid2[c]) / np.sum(lam_f[c])),
                             float(np.sum(lam_f[c]))) for c in clusters],
                           key=lambda p: -(p[1] * p[0] ** 2))[:2]
            peaks.sort(key=lambda p: p[0])
            w1_0, l1_0 = peaks[0]
            w2_0, l2_0 = peaks[1]
            r0 = np.clip(l2_0 * w2_0 ** 2 / (l1_0 * w1_0 ** 2 + l2_0 * w2_0 ** 2), 0.05, 0.95)
            def neg_rho_2pk(p):
                w1, w2, r = np.exp(p[0]), np.exp(p[1]), 1.0 / (1.0 + np.exp(-p[2]))
                l1, l2 = (1.0 - r) / (w1 * w1), r / (w2 * w2)
                sc = max(1.0, true_xi([w1, w2], [l1, l2]) / xi_0)
                return -exact_eliashberg_rho(T_pr, [w1, w2], [l1 / sc, l2 / sc], mu_s, 10.0, N_ph=N_PH_SEARCH)
            opt = minimize(neg_rho_2pk, [np.log(w1_0), np.log(w2_0), np.log(r0 / (1.0 - r0))],
                           method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 80})
            w1_o, w2_o, r_o = np.exp(opt.x[0]), np.exp(opt.x[1]), 1.0 / (1.0 + np.exp(-opt.x[2]))
            l1_o, l2_o = (1.0 - r_o) / (w1_o ** 2), r_o / (w2_o ** 2)
            sc_o = max(1.0, true_xi([w1_o, w2_o], [l1_o, l2_o]) / xi_0)
            l1_o, l2_o = l1_o / sc_o, l2_o / sc_o
            T_2pk = float(brentq(lambda T: exact_eliashberg_rho(T, [w1_o, w2_o], [l1_o, l2_o], mu_s, 10.0, N_ph=N_PH_CERT) - 1.0,
                                 T_pr * 0.95, T_cert + 0.01, rtol=1e-6))
            T_pr = max(T_pr, T_2pk)
            min_Tm = min(t / (2.0 * np.pi) for (t, y) in duals if y > 1e-5)
            bimodal_details.append((mu_s, w1_o, l1_o, w2_o, l2_o, T_2pk, T_cert, min_Tm))
        gap = (T_cert - T_pr) / T_pr * 100.0
        gain = (T_pr - tc_E) / tc_E * 100.0
        e273, e290 = sqrtI2_K_to_etaH(273.15 / T_cert), sqrtI2_K_to_etaH(290.0 / T_cert)
        res2_tbl[(mu_s, xi_0)] = (xi_c2, tc_E, T_pr, T_cert, e273, e290, w_hi)
        print(f"  {mu_s:5.2f} | {xi_0:4.1f} | {xi_c2:8.4f} | {tc_E:8.5f} | {T_pr:9.5f} | {T_cert:9.5f} | {gap:4.2f}% | {gain:+5.2f}% | {w_hi:4.1f} | {e273:9.2f} / {e290:9.2f}")

print("\n  Universal Optimal Bimodal Architecture & Normal-State Dual Temperature Check (conditional xi <= 0.5):")
for (mu_s, w1, l1, w2, l2, T2, Tce, min_Tm) in bimodal_details:
    print(f"    mu*={mu_s:.2f}: w1={w1:.4f}(lam1={l1:.3f}), w2={w2:.4f}(lam2={l2:.3f}), w2/w1={w2 / w1:.2f}, lam_tot={l1 + l2:.2f}, r2={l2 * w2 ** 2:.3f} | min(T_m)={min_Tm:.4f} vs Tc={Tce:.4f}")
    if mu_s >= 0.13:
        assert min_Tm > Tce

print("\n  Continuous-T Chaining for Result 2 (starting right at T_cert, zero T-monotonicity assumed for ALL T >= T_cert):")
for xi_chk in [0.5, 1.0]:
    T_cap = res2_tbl[(0.00, xi_chk)][3]
    for m_chk in [0.13, 0.25, 0.39]:
        T_s = res2_tbl[(m_chk, xi_chk)][3]
        n_st = verify_continuous_T_chain(T_s, T_cap, w_grid2, taus2, G2, m_chk, 10.0, xi_chk, I2_max=1.0, bounded_support=False)
        print(f"    xi<={xi_chk:.1f}, mu*={m_chk:.2f}: proved rho_max^(inf) < 1 on ALL [{T_s:.5f}, {T_cap:.5f}] in {n_st:2d} exact steps (+ all T > {T_cap:.5f} analytically)")
print(f"  [Section 4 elapsed: {time.perf_counter()-t_start:.1f}s]")

# ==============================================================================
# 5. DIRECT FULL-BANDWIDTH BARE-mu CROSS-CHECK (BOZIER & PICKARD 2610.12563)
# ==============================================================================
print("\n[SECTION 5] Direct Full-Bandwidth Bare-mu Result 2 Bounds (Bozier-Pickard 2610.12563 RPA Hydrides; xi<=0.5 & xi<=1.0)")
w_fbw = np.geomspace(0.04, 3.0, 44)
taus_fbw = np.geomspace(0.015, 10.0, 90)
G_fbw = g_exact(w_fbw[None, :] / taus_fbw[:, None])
A_fbw = np.vstack([G_fbw, (w_fbw ** 2)[None, :]])

bp_cases = [
    ("CaH6",      0.14, 15.0),
    ("LaH10",     0.18, 15.0),
    ("LaSc2H24",  0.24, 12.0),
    ("H3S",       0.30, 15.0),
    ("YSbH6",     0.33, 10.0),
    ("Mg2IrH6",   0.62,  5.0),
]
bp_results = {}
for name, mu_bare, Eel_eV in bp_cases:
    for xi_0 in [0.5, 1.0]:
        b_fbw = np.concatenate([np.full(len(taus_fbw), xi_0), np.array([1.0])])
        # Fast LP estimate for wc_ratio
        mu_tma0 = mu_bare / (1.0 + mu_bare * np.log(Eel_eV / 2.4))
        def lp0(T):
            r, _ = compute_rho_E_fast(T, w_fbw, mu_tma0, 10.0, N_ph=N_PH_SEARCH)
            return float(-linprog(-r, A_ub=A_fbw, b_ub=b_fbw, bounds=(0, None), method="highs").fun) - 1.0
        T_tma0 = float(brentq(lp0, 0.08, 0.17, rtol=1e-3))
        s273_eV = (273.15 / T_tma0) * K_TO_MEV * 1e-3
        wc_ratio = Eel_eV / s273_eV
        mu_tma = mu_bare / (1.0 + mu_bare * np.log(wc_ratio / 10.0))
        tgt_fbw = 0.9980 if (xi_0 == 0.5 and name in ("CaH6", "Mg2IrH6")) else 1.0 - 1e-6
        _, T_tma, _, _, _, _, _ = solve_and_certify_inf(
            w_fbw, taus_fbw, G_fbw, mu_tma, 10.0, xi_0, T_tma0 * 0.90, T_tma0 * 1.08,
            I2_max=1.0, N_ph_cert=120, fast_dual_only=True, target_U=tgt_fbw)
        _, T_fbw, _, _, _, _, _ = solve_and_certify_inf(
            w_fbw, taus_fbw, G_fbw, mu_bare, wc_ratio, xi_0, T_tma * 0.92, T_tma * 1.04,
            I2_max=1.0, N_ph_cert=160, fast_dual_only=True, target_U=tgt_fbw)
        diff_pct = (T_fbw - T_tma) / T_fbw * 100.0
        e273, e290 = sqrtI2_K_to_etaH(273.15 / T_fbw), sqrtI2_K_to_etaH(290.0 / T_fbw)
        bp_results[(name, xi_0)] = (T_fbw, T_tma, mu_tma, e273, e290, wc_ratio)
        assert abs(diff_pct) < 0.60
    r05 = bp_results[(name, 0.5)]
    r10 = bp_results[(name, 1.0)]
    print(f"  {name:9s} (mu={mu_bare:.2f}, E_el={Eel_eV:4.1f} eV): xi<=0.5 FBW c2={r05[0]:.5f} (TMA {r05[2]:.3f}, {(r05[0]-r05[1])/r05[0]*100:+.2f}%) etaH={r05[3]:5.2f}/{r05[4]:5.2f} | xi<=1.0 FBW c2={r10[0]:.5f} etaH={r10[3]:5.2f}/{r10[4]:5.2f} eV/A2")
print("  Continuous-T chaining & 290 K conservative-cutoff check for FBW endpoints (xi <= 0.5):")
T_cap_fbw = res2_tbl[(0.00, 0.5)][3]
for name, mu_bare, Eel_eV in [("CaH6", 0.14, 15.0), ("Mg2IrH6", 0.62, 5.0)]:
    T_s, _, _, _, _, wc_r = bp_results[(name, 0.5)]
    n_st = verify_continuous_T_chain(T_s, T_cap_fbw, w_fbw, taus_fbw, G_fbw, mu_bare, wc_r, 0.5, I2_max=1.0, N_ph_cert=160)
    wc_290 = wc_r * (273.15 / 290.0)
    _, T_fbw_290, _, _, _, _, _ = solve_and_certify_inf(
        w_fbw, taus_fbw, G_fbw, mu_bare, wc_290, 0.5, T_s * 0.90, T_s * 1.05,
        I2_max=1.0, N_ph_cert=160, fast_dual_only=True, target_U=0.9980)
    assert T_fbw_290 <= T_s + 1e-4, f"Expected conservative 273 K cutoff: T290={T_fbw_290} > T273={T_s}"
    print(f"    {name:7s}: proved rho_max^(inf) < 1 on ALL [{T_s:.5f}, {T_cap_fbw:.5f}] in {n_st:2d} exact steps; c2(290 K cutoff)={T_fbw_290:.5f} <= c2(273 K)={T_s:.5f}")
print(f"  [Section 5 elapsed: {time.perf_counter()-t_start:.1f}s]")

# ==============================================================================
# 6. RESULT 3 (SPECTRAL AREA) & RESULT 4 (JOINT (I_2, w_max) MASTER CURVES)
# ==============================================================================
print("\n[SECTION 6] Result 3 (Generalized Leavens Area Bound) & Result 4 (Unified Joint (I_2, w_max) Master Bound)")
w_gridA = np.geomspace(0.05, 5.0, 52)
tausA = np.geomspace(0.015, 20.0, 100)
GA = g_exact(w_gridA[None, :] / tausA[:, None])

def leavens_opt_lam(mu_s):
    res = minimize_scalar(lambda lam: -solve_einstein_Tc(lam, mu_s, 10.0, 2.0 / lam, N_ph=N_PH_CERT),
                          bounds=(0.8, 3.0), method="bounded", options={"xatol": 1e-5})
    return float(res.x), float(-res.fun)

mu_star_A_05 = float(brentq(lambda m: leavens_opt_lam(m)[0] - 0.5 / G_MAX, 0.10, 0.25, xtol=1e-5))
print(f"  Result 3 stability-activation crossing (Leavens lam_opt = 0.5/g_max = 1.8457): mu* = {mu_star_A_05:.5f}")
assert abs(mu_star_A_05 - 0.16666) < 5e-4

res3_tbl = {}
for mu_s in [0.00, 0.10, 0.13, 0.16, 0.20, 0.25, 0.35, 0.39, 0.50]:
    for xi_0 in ([0.5, 1.0] if mu_s in [0.00, 0.13, 0.25, 0.39, 0.50] else [0.5]):
        tgt_r3 = 0.9985 if (xi_0 == 0.5 and mu_s in (0.13, 0.25, 0.39)) else 1.0 - 1e-6
        T_pr, T_cert, lam_f, _, _, _, w_hi = solve_and_certify_inf(
            w_gridA, tausA, GA, mu_s, 10.0, xi_0, 0.07, 0.26, A_max=1.0, bounded_support=False, target_U=tgt_r3)
        gap = (T_cert - T_pr) / T_pr * 100.0
        a273, a290 = 273.15 / T_cert, 290.0 / T_cert
        res3_tbl[(mu_s, xi_0)] = (T_pr, T_cert, a273, a290, w_hi)
        print(f"  Res 3 | mu*={mu_s:.2f}, xi<={xi_0:.1f}: Primal={T_pr:.5f}, CertUp={T_cert:.5f} (gap={gap:.2f}%, w_hi={w_hi:4.1f}), lam_opt={lam_f.sum():.3f} | A_min(273/290)={a273:6.1f}/{a290:6.1f} K ({a273*K_TO_MEV:5.1f}/{a290*K_TO_MEV:5.1f} meV)")
print("  Continuous-T chaining for Result 3 (starting right at T_cert, xi <= 0.5, zero T-monotonicity assumed):")
T_cap3 = res3_tbl[(0.00, 0.5)][1]
for m_chk in [0.13, 0.25, 0.39]:
    T_s = res3_tbl[(m_chk, 0.5)][1]
    n_st = verify_continuous_T_chain(T_s, T_cap3, w_gridA, tausA, GA, m_chk, 10.0, 0.5, A_max=1.0, bounded_support=False)
    print(f"    xi<=0.5, mu*={m_chk:.2f}: proved rho_max^(inf) < 1 on ALL [{T_s:.5f}, {T_cap3:.5f}] in {n_st:2d} exact steps (+ all T > {T_cap3:.5f} analytically)")

print("\n  Result 4: Infinite-Rank Certified Unified Joint (I_2, w_max) Master Curves Tc / w_max vs lam_eff = I_2 / w_max^2 (wc = 10 w_max):")
res4_tbl = {}
for mu_s in [0.00, 0.13, 0.25]:
    for xi_0 in [0.5, 1.0]:
        le_max = xi_0 / G_MAX
        les = [0.2, 0.3, 0.5, 0.7, 1.0, 1.5, le_max] if xi_0 == 0.5 else [0.3, 0.5, 1.0, 2.0, 3.0, le_max]
        outs = []
        for le in les:
            tgt_r4 = 0.9985 if (mu_s == 0.13 and xi_0 == 0.5 and le in (0.5, 1.0, 1.5)) else 1.0 - 1e-6
            T_pr, T_cert, _, _, _, _, _ = solve_and_certify_inf(
                w_grid1, taus1, G1, mu_s, 10.0, xi_0, 0.02, 0.35, I2_max=le, bounded_support=True, target_U=tgt_r4)
            T_pr = max(T_pr, solve_einstein_Tc(le, mu_s, 10.0, 1.0, N_ph=N_PH_CERT))
            res4_tbl[(mu_s, xi_0, round(le, 2))] = (T_pr, T_cert)
            outs.append(f"le={le:.2f}:{T_pr:.4f}/{T_cert:.4f}")
            if abs(le - le_max) < 1e-6:
                assert abs(T_cert - res1_tbl[(mu_s, xi_0)][3]) < 2.0e-3
        print(f"    mu*={mu_s:.2f}, xi<={xi_0:.1f}: " + " | ".join(outs))
print("  Continuous-T chaining for Result 4 (mu*=0.13, xi<=0.5, lam_eff=0.5, 1.0, 1.5):")
for le_chk in [0.5, 1.0, 1.5]:
    T_s = res4_tbl[(0.13, 0.5, le_chk)][1]
    T_cap4 = res4_tbl[(0.00, 0.5, le_chk)][1]
    n_st = verify_continuous_T_chain(T_s, T_cap4, w_grid1, taus1, G1, 0.13, 10.0, 0.5, I2_max=le_chk, bounded_support=True)
    print(f"    lam_eff={le_chk:.1f}: proved rho_max^(inf) < 1 on ALL [{T_s:.5f}, {T_cap4:.5f}] in {n_st:2d} exact steps (+ all T > {T_cap4:.5f} analytically)")
print(f"  [Section 6 elapsed: {time.perf_counter()-t_start:.1f}s]")

# ==============================================================================
# 7. CORRECTED MATERIAL AUDIT: SEPARATE SUB-100 GPa vs MEGABAR & EXACT w2 vs UNDETERMINED
# ==============================================================================
print("\n[SECTION 7] Corrected Material Audit: Sub-100 GPa Exact w2, Megabar Exact w2, Undetermined Jensen-LB Entries & 244-Hydride DB")

print("\n  [Table A] Sub-100 GPa Hydrides WITH Exact Published Second Moments (w2 / nu2):")
li2auh6_modes = [
    ("Li2AuH6 (0 GPa, Harmonic)",       "2502.18281", 0, 3.86, 724.0, 317.0, 108.0),
    ("Li2AuH6 (0 GPa, SSCHA-Aux)",      "2502.18281", 0, 2.10, 982.0, 572.0, 107.0),
    ("Li2AuH6 (0 GPa, SSCHA-Hessian)",  "2502.18281", 0, 2.67, 870.0, 503.0, 118.0),
]
e_li = []
for lbl, src, P, l, w2, wlog, tc in li2auh6_modes:
    e_true = sqrtI2_K_to_etaH(np.sqrt(l) * w2)
    e_lb = sqrtI2_K_to_etaH(np.sqrt(l) * wlog)
    e_li.append(e_true)
    print(f"    {lbl:32s} ({src}): lam={l:.2f}, w2={w2:6.1f} K => eta_H={e_true:.3f} eV/A^2 (Jensen LB={e_lb:.3f}, ratio={e_true/e_lb:.2f}x)")
spread_pct = (max(e_li) - min(e_li)) / np.mean(e_li) * 100.0
print(f"    -> Hopfield invariance in Li2AuH6 across 46% anharmonic drop in lam: spread = {spread_pct:.2f}%")
assert spread_pct < 0.30

e_li_spia = sqrtI2_K_to_etaH(np.sqrt(0.838) * 758.0)
print(f"    Li2AuH6 (0 GPa, PIMD-SPIA 80K*)  (2604.12367): lam=0.84, nu2= 758.0 K => eta_H={e_li_spia:.3f} eV/A^2 (*23.6% H-dimerization, Tc=22 K)")

mg2rhh6_modes = [
    ("Mg2RhH6 (0 GPa, SPIA)",  "2612.13328",  0, 1.02, 1003.0, 42.5),
    ("Mg2RhH6 (30 GPa, SPIA)", "2612.13328", 30, 0.81, 1294.0, 36.4),
    ("Mg2RhH6 (50 GPa, SPIA)", "2612.13328", 50, 0.77, 1348.0, 35.4),
]
e_mg = []
for lbl, src, P, l, w2, tc in mg2rhh6_modes:
    e_true = sqrtI2_K_to_etaH(np.sqrt(l) * w2)
    e_mg.append(e_true)
    print(f"    {lbl:32s} ({src}): lam={l:.2f}, nu2={w2:6.1f} K => eta_H={e_true:.3f} eV/A^2 (Tc_SPIA={tc:.1f} K; expt 24-29 K @ 30-53 GPa)")

sub100_min, sub100_max = min(e_li + e_mg), max(e_li + e_mg)
print(f"\n  Exact Sub-100 GPa Deficit Ratios (intact-lattice exact-w2 set: eta_H in [{sub100_min:.3f}, {sub100_max:.3f}] eV/A^2; NEVER mixing P>100 GPa or mu*):")
for label, xi_0, mu_s in [
    ("Kinetic limit (xi<=1.0, mu*=0.00)", 1.0, 0.00),
    ("Kinetic limit (xi<=1.0, mu*=0.13)", 1.0, 0.13),
    ("Conditional   (xi<=0.5, mu*=0.00)", 0.5, 0.00),
    ("Conditional   (xi<=0.5, mu*=0.13)", 0.5, 0.13),
    ("Conditional   (xi<=0.5, mu*=0.25)", 0.5, 0.25),
    ("Conditional   (xi<=0.5, mu*=0.39)", 0.5, 0.39),
]:
    _, _, _, _, e273, e290, _ = res2_tbl[(mu_s, xi_0)]
    r273_lo, r273_hi = e273 / sub100_max, e273 / sub100_min
    r290_lo, r290_hi = e290 / sub100_max, e290 / sub100_min
    print(f"    {label:36s}: etaH_min={e273:5.2f}/{e290:5.2f} eV/A^2 => deficit 273K: {r273_lo:.2f}-{r273_hi:.2f}x | 290K: {r290_lo:.2f}-{r290_hi:.2f}x (273-290K: {r273_lo:.2f}-{r290_hi:.2f}x)")

print("\n  [Table B] Megabar (P > 100 GPa) Hydrides WITH Exact Published Second Moments (strictly separated from sub-100 GPa):")
megabar_exact = [
    ("A15 LaH5.75 (120 GPa, DFPT)",       "2601.02966", 120, 1.66,  1332.0, None),
    ("Ba0.25La0.75H5.75 (130 GPa, DFPT)", "2601.02966", 130, 3.54,  1056.0, 503.0),
    ("Ba0.25La0.75H5.75 (200 GPa, DFPT)", "2601.02966", 200, 2.03,  1464.0, 888.0),
    ("H3S (200 GPa, DFPT)",               "2205.07247", 200, 2.517, 1441.0, None),
    ("H3S (200 GPa, SPIA)",               "2205.07247", 200, 1.682, 1735.0, None),
    ("H3S (200 GPa, SPIA-0)",             "2205.07247", 200, 1.605, 1734.0, None),
    ("YH6 (165 GPa, DFPT)",               "2507.03383", 165, 2.534, 1399.0, None),
    ("YH6 (165 GPa, SSCHA)",              "2507.03383", 165, 1.779, 1662.0, None),
    ("YH6 (165 GPa, SPIA)",               "2507.03383", 165, 1.712, 1738.0, None),
    ("YH9 (260 GPa, DFPT)",               "2507.03383", 260, 3.038, 1308.0, None),
    ("YH9 (255 GPa, SPIA)",               "2507.03383", 255, 1.749, 1905.0, None),
    ("LaH10 (158 GPa, SPIA vib)",         "2409.09836", 158, 2.30,  1490.0, None),
    ("LaH9.625 (151 GPa, SPIA vib)",      "2409.09836", 151, 2.55,  1325.0, None),
]
for lbl, src, P, l, w2, wlog in megabar_exact:
    e_true = sqrtI2_K_to_etaH(np.sqrt(l) * w2)
    extra = f" (Jensen LB={sqrtI2_K_to_etaH(np.sqrt(l)*wlog):.2f}, ratio={(w2/wlog)**2:.2f}x)" if wlog is not None else ""
    print(f"    {lbl:34s} ({src}): P={P:3d} GPa, lam={l:.3f}, w2={w2:6.1f} K => eta_H={e_true:5.2f} eV/A^2{extra}")

e_ba130 = sqrtI2_K_to_etaH(np.sqrt(3.54) * 1056.0)
e_ba200 = sqrtI2_K_to_etaH(np.sqrt(2.03) * 1464.0)
slope_ba = (e_ba200 - e_ba130) / (200.0 - 130.0)
print(f"    -> Mean pressure slope d(eta_H)/dP in Ba0.25La0.75H5.75 (130-200 GPa): {slope_ba:.4f} eV/(A^2 GPa)")
e_h3s_spia = sqrtI2_K_to_etaH(np.sqrt(1.682) * 1735.0)
e_h3s_lb = sqrtI2_K_to_etaH(np.sqrt(1.49) * 1473.8)
e_yh6_spia = sqrtI2_K_to_etaH(np.sqrt(1.712) * 1738.0)
e_yh6_lb = sqrtI2_K_to_etaH(np.sqrt(1.74) * 1346.1)
print(f"    -> True eta_H vs Jensen LB ratios: H3S(200 GPa) {e_h3s_spia:.2f}/{e_h3s_lb:.2f} = {e_h3s_spia/e_h3s_lb:.2f}x; YH6(165 GPa) {e_yh6_spia:.2f}/{e_yh6_lb:.2f} = {e_yh6_spia/e_yh6_lb:.2f}x")

print("\n  [Table C] Jensen-Only Hydrides (no published w2 => eta_H >= eta_H^LB ONLY; deficit is UNDETERMINED):")
jensen_only = [
    ("PdH (0 GPa, anh)",        "2608.14949",   0,   8.5, 0.48,  510.6, None),
    ("LaBeH8 (50 GPa, har)",    "2106.09879",  50, 185.0, 2.19,  897.6, None),
    ("LaBeH8 (81 GPa, anh)",    "2608.14949",  81, 110.0, 1.62,  986.4, None),
    ("(La,Ce)H9 (123 GPa)",     "2407.12922", 123, 190.0, 2.27,  915.0, 0.33),
    ("(La,Y)H10 (180 GPa)",     "2407.12922", 180, 253.0, 3.87,  868.0, 0.47),
    ("ScH12 (200 GPa, DFT)",    "2407.12922", 200, 325.0, 2.85, 1189.0, 0.47),
    ("Li2MgH16 (250 GPa, DFT)", "2407.12922", 250, 473.0, 3.30, 1111.0, 0.49),
    ("Atomic H (500 GPa, DFT)", "2407.12922", 500, 374.0, 2.85, 1616.0, 0.45),
]
e290_05_013 = res2_tbl[(0.13, 0.5)][5]
for name, src, P, Tc, lam, wlog, xi in jensen_only:
    e_lb = sqrtI2_K_to_etaH(np.sqrt(lam) * wlog)
    xi_str = f"{xi:.2f}" if xi is not None else "  --"
    status = f"EXCEEDS threshold (LB > {e290_05_013:.2f})" if e_lb > e290_05_013 else "UNDETERMINED (LB only)"
    ratio_2p = f"{Tc / (2.0 * P):.2f}" if P > 0 else "  --"
    print(f"    {name:24s} ({src}): P={P:3d} GPa, lam={lam:.2f}, wlog={wlog:6.1f} K => etaH >= {e_lb:5.2f} eV/A^2, xi={xi_str}, Tc/(2P)={ratio_2p} | {status}")
    if "DFT" not in name and "har" not in name and P > 0:
        assert Tc <= 2.0 * P

csv_path = Path(__file__).resolve().parent / "belli_zurek_244.csv"
expected_sha = "6f8f70ae4a2b529bf80646d551204bb89410387e6bd261fd9059e5ca0157a41b"
actual_sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()
print(f"\n  Belli-Zurek 244-Hydride Database Audit ({csv_path.name}, SHA-256={actual_sha[:16]}...):")
assert actual_sha == expected_sha
with csv_path.open("r", newline="") as f:
    bz_rows = list(csv.DictReader(f))
assert len(bz_rows) == 244
bins = [
    ("P = 0 GPa (ambient)",  lambda p: p == 0.0),
    ("0 < P < 50 GPa",       lambda p: 0.0 < p < 50.0),
    ("50 <= P < 100 GPa",    lambda p: 50.0 <= p < 100.0),
    ("P = 100 GPa (exact)",  lambda p: p == 100.0),
    ("100 < P <= 200 GPa",   lambda p: 100.0 < p <= 200.0),
    ("P > 200 GPa",          lambda p: p > 200.0),
]
for label, pred in bins:
    sub = [r for r in bz_rows if pred(float(r["Pressure"]))]
    tcs = [float(r["Tc(K)"]) for r in sub]
    n273 = sum(t >= 273.0 for t in tcs)
    n290 = sum(t >= 290.0 for t in tcs)
    best = max(sub, key=lambda r: float(r["Tc(K)"]))
    print(f"    {label:20s}: N={len(sub):3d}, >=273K:{n273:2d}, >=290K:{n290:2d}, max={max(tcs):5.1f} K ({best['Stoichiometry']} @ {float(best['Pressure']):.0f} GPa, {best['Type']})")

sub_le100 = [r for r in bz_rows if float(r["Pressure"]) <= 100.0]
sub_lt100 = [r for r in bz_rows if float(r["Pressure"]) < 100.0]
assert len(sub_le100) == 68 and len(sub_lt100) == 38
assert sum(float(r["Tc(K)"]) >= 273.0 for r in sub_le100) == 0
assert max(float(r["Tc(K)"]) for r in sub_lt100) == 191.0
assert max(float(r["Tc(K)"]) for r in sub_le100) == 238.0

# ==============================================================================
# 8. SUB-100 GPa MEISSNER / NV-ODMR / LONDON-GRAIN / SQUID OBSERVABILITY BOUNDS
# ==============================================================================
print("\n[SECTION 8] Sub-100 GPa Meissner Observability: London Grain Suppression, NV-ODMR Window & SQUID Scaling")

def Hc1_gauss(lam_nm, xi_nm, c_const=0.497):
    lam = lam_nm * 1.0e-9
    kappa = lam_nm / xi_nm
    return (PHI_0 / (4.0 * np.pi * lam * lam)) * (np.log(kappa) + c_const) * 1.0e4

def london_sphere_fraction(r_over_lam):
    x = float(r_over_lam)
    if x < 1e-3:
        return (x * x) / 15.0
    return 1.0 - (3.0 / x) * (1.0 / np.tanh(x)) + 3.0 / (x * x)

def nv_min_field_G(two_Pi_perp_MHz, f_screen=0.5, delta_min_MHz=10.0):
    def sig(Hz):
        d1 = np.sqrt(two_Pi_perp_MHz ** 2 + (2.0 * GAMMA_B_MHZ_G * Hz) ** 2)
        d0 = np.sqrt(two_Pi_perp_MHz ** 2 + (2.0 * GAMMA_B_MHZ_G * (1.0 - f_screen) * Hz) ** 2)
        return d1 - d0 - delta_min_MHz
    return float(brentq(sig, 0.1, 5000.0, xtol=1e-8))

hc1_220 = Hc1_gauss(220.0, 2.73, 0.497)
hc1_100 = Hc1_gauss(100.0, 2.00, 0.497)
hc1_40  = Hc1_gauss(40.0,  2.00, 0.497)
print(f"  London B_c1(0): dirty/granular (lam_L=220 nm, xi=2.73 nm, 2611.20170) = {hc1_220:.1f} G")
print(f"                  clean hydride  (lam_L=100 nm, xi=2.00 nm)             = {hc1_100:.1f} G")
print(f"                  ultra-clean    (lam_L= 40 nm, xi=2.00 nm)             = {hc1_40:.1f} G")
assert abs(hc1_220 - 166.1) < 0.5

for r_ratio in [0.10, 0.25, 0.50, 1.00, 2.00, 5.00, 10.00]:
    fl = london_sphere_fraction(r_ratio)
    print(f"    r / lambda_L = {r_ratio:5.2f} (r={r_ratio*220:6.1f} nm if lam_L=220 nm): f_L = {fl*100:6.2f}% of bulk Meissner")
r_10pct = float(brentq(lambda x: london_sphere_fraction(x) - 0.10, 0.5, 3.0))
r_50pct = float(brentq(lambda x: london_sphere_fraction(x) - 0.50, 2.0, 8.0))
print(f"    Threshold grain radii: 10% screening requires r >= {r_10pct:.2f} lambda_L; 50% requires r >= {r_50pct:.2f} lambda_L")
assert abs(r_10pct - 1.32) < 0.02 and abs(r_50pct - 4.73) < 0.05

dac_configs = [
    ("Megabar 150 GPa (60 um culet)",  150,  60, 10.0, 1.5, 134.0 * 150.0 / 137.0),
    ("Megabar 137 GPa (CeH9 ref)",     137,  60, 10.0, 1.5, 134.0),
    ("Sub-Mbar  90 GPa (120 um)",       90, 120, 20.0, 3.0, 134.0 *  90.0 / 137.0),
    ("Sub-Mbar  60 GPa (200 um)",       60, 200, 35.0, 5.0, 134.0 *  60.0 / 137.0),
    ("Low-P DAC 30 GPa (300 um)",       30, 300, 50.0, 8.0, 134.0 *  30.0 / 137.0),
]
V_ref = np.pi * (10.0 ** 2) * 1.5
for label, P, d_cul, R_um, d_um, pi2 in dac_configs:
    one_m_N = np.pi * d_um / (4.0 * R_um)
    Hp_dirty = one_m_N * hc1_220
    Hp_clean = one_m_N * hc1_100
    Hz_min = nv_min_field_G(pi2, f_screen=0.5, delta_min_MHz=10.0)
    vol_gain = (np.pi * (R_um ** 2) * d_um) / V_ref
    print(f"    {label:30s}: 2Pi_perp={pi2:5.1f} MHz, 1-N={one_m_N:.3f} | Hz_min={Hz_min:5.2f} G | Hp(220/100nm)={Hp_dirty:4.1f}/{Hp_clean:5.1f} G | Win(220/100nm)={Hp_dirty/Hz_min:4.2f}x/{Hp_clean/Hz_min:5.2f}x | SQUID gain={vol_gain:5.1f}x")
    if P == 150:
        assert Hp_dirty / Hz_min < 2.0
    if P == 30:
        assert Hp_clean / Hz_min > 15.0 and vol_gain > 130.0

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 94)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
print("=" * 94)
