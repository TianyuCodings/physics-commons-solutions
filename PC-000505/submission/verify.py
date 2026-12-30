#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000505 (PC-505):
"Predicting crystalline work hardening from collective dislocation motion"
(Round 2 revision addressing all reviewer points on issue #11575.)

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network calls).
Bundled published data (loaded relative to this script, SHA-256 verified):
  1. DDD_120sims_nWindows9_1e3.mat
     Upstream: https://gitlab.com/micronano_public/ParaDiS_Database/-/raw/master/DDD_120sims_nWindows9_1e3.mat
     Source: Akhondzadeh, Sills, Bertin & Cai, J. Mech. Phys. Solids 145, 104152 (2020), arXiv:2006.08847.
  2. jian2024_ys_500dirs.npz
     Extracted deterministically from the 5 dense ParaDiS Cu plane-stress yield surfaces at
     https://github.com/stvsun/yieldingmanifold (train-moredense-data-config-{0,1100,2100,1110,2110}.npy)
     Source: Jian, Xiao, Sun & Cai, arXiv:2310.18539 (2023/2024).
"""

import hashlib
import math
import os
import time
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import scipy.io as sio
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, least_squares
from scipy.special import kv

T_START = time.time()
HERE = Path(__file__).resolve().parent

MAT_PATH = HERE / "DDD_120sims_nWindows9_1e3.mat"
NPZ_PATH = HERE / "jian2024_ys_500dirs.npz"

EXPECTED_MAT_SHA256 = "9ed39e1f9ee6463a62f3857e3ade4c69d405bc23ff2cfff62ac7e17b4f1864c1"
EXPECTED_NPZ_SHA256 = "fcde9ed7703ab86b9ca05549ad3daa5b47c2ae1d6a976ecc33ffddd67c583b75"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# MODULE 1: DATA INTEGRITY & FCC ACTIVE-PARTNER TOPOLOGY THEOREM
# ==============================================================================
print("=" * 78)
print("MODULE 1: DATA INTEGRITY & FCC ACTIVE-PARTNER TOPOLOGY THEOREM")
print("=" * 78)

mat_sha = sha256_file(MAT_PATH)
npz_sha = sha256_file(NPZ_PATH)
assert mat_sha == EXPECTED_MAT_SHA256, f"MAT SHA-256 mismatch: {mat_sha}"
assert npz_sha == EXPECTED_NPZ_SHA256, f"NPZ SHA-256 mismatch: {npz_sha}"
print(f"Verified SHA-256 of DDD_120sims_nWindows9_1e3.mat : {mat_sha}")
print(f"Verified SHA-256 of jian2024_ys_500dirs.npz       : {npz_sha}")

# Material constants of ParaDiS single-crystal Cu (arXiv:2006.08847 & arXiv:2310.18539)
MU = 54.6e9        # Shear modulus [Pa]
NU = 0.324         # Poisson's ratio
E_ISO = 2.0 * MU * (1.0 + NU)  # Isotropic Young's modulus [Pa]
B_MAG = 0.255e-9   # Burgers vector magnitude [m]
B_DRAG = 15.6e-6   # Linear phonon drag coefficient [Pa*s]
VOL = (15e-6) ** 3 # Simulation cell volume [m^3]
EDOT = 1e3         # Imposed uniaxial strain rate [s^-1]
RHO0_REF = 1.2e12  # Normalization density in Akhondzadeh loss Eq. (13) [m^-2]

# FCC {111}<110> slip systems (Schmid-Boas ordering: A2,A3,A6,B2,B4,B5,C1,C3,C5,D1,D4,D6)
N_LIST = np.array([
    [-1, 1, 1], [-1, 1, 1], [-1, 1, 1],
    [ 1, 1, 1], [ 1, 1, 1], [ 1, 1, 1],
    [-1,-1, 1], [-1,-1, 1], [-1,-1, 1],
    [ 1,-1, 1], [ 1,-1, 1], [ 1,-1, 1],
], dtype=float)
B_LIST = np.array([
    [ 0,-1, 1], [ 1, 0, 1], [ 1, 1, 0],
    [ 0,-1, 1], [-1, 0, 1], [-1, 1, 0],
    [ 0, 1, 1], [ 1, 0, 1], [-1, 1, 0],
    [ 0, 1, 1], [-1, 0, 1], [ 1, 1, 0],
], dtype=float)
N_HAT = N_LIST / np.linalg.norm(N_LIST, axis=1, keepdims=True)
B_HAT = B_LIST / np.linalg.norm(B_LIST, axis=1, keepdims=True)
P_TENS = np.array([0.5 * (np.outer(B_HAT[i], N_HAT[i]) + np.outer(N_HAT[i], B_HAT[i])) for i in range(12)])
M_PS = np.column_stack([P_TENS[:, 0, 0], P_TENS[:, 1, 1], np.sqrt(2.0) * P_TENS[:, 0, 1]])

# Classify all 144 slip-system pairs: 0=self, 1=coplanar, 2=Hirth, 3=Lomer, 4=glissile, 5=collinear
CLS = np.zeros((12, 12), dtype=int)
for i in range(12):
    for j in range(12):
        same_n = np.isclose(abs(np.dot(N_HAT[i], N_HAT[j])), 1.0)
        dot_b = abs(np.dot(B_HAT[i], B_HAT[j]))
        if i == j:
            CLS[i, j] = 0
        elif same_n:
            CLS[i, j] = 1
        elif np.isclose(dot_b, 1.0):
            CLS[i, j] = 5
        elif np.isclose(dot_b, 0.0):
            CLS[i, j] = 2
        else:
            sgn = 1.0 if np.dot(B_LIST[i], B_LIST[j]) > 0 else -1.0
            b_r = B_LIST[i] - sgn * B_LIST[j]
            if np.isclose(np.dot(b_r, N_LIST[i]), 0.0) or np.isclose(np.dot(b_r, N_LIST[j]), 0.0):
                CLS[i, j] = 4
            else:
                CLS[i, j] = 3

pair_counts = [int(np.sum(CLS == c)) for c in range(6)]
assert pair_counts == [12, 24, 24, 24, 48, 12], f"Unexpected FCC pair counts: {pair_counts}"
M_CLS = np.array([(CLS == c).astype(float) for c in range(6)])

COPL_PAIRS = np.array([[j for j in range(12) if CLS[i, j] == 1] for i in range(12)])
IP, IPP = COPL_PAIRS[:, 0], COPL_PAIRS[:, 1]

# 24 glissile reaction triples: i <- (jc, jf) where jc is coplanar with i and (jc, jf) form glissile junction along b_i
GLISS_TRIPLES = np.zeros((12, 2, 2), dtype=int)
for i in range(12):
    ts = []
    for j in range(12):
        for k in range(j + 1, 12):
            if CLS[j, k] == 4:
                sgn = 1.0 if np.dot(B_LIST[j], B_LIST[k]) > 0 else -1.0
                b_r = B_LIST[j] - sgn * B_LIST[k]
                if np.isclose(abs(np.dot(B_HAT[i], b_r / np.linalg.norm(b_r))), 1.0):
                    if np.isclose(abs(np.dot(N_HAT[i], N_HAT[j])), 1.0) or np.isclose(abs(np.dot(N_HAT[i], N_HAT[k])), 1.0):
                        ts.append((j, k) if CLS[i, j] == 1 else (k, j))
    assert len(ts) == 2
    GLISS_TRIPLES[i] = ts
JC0, JF0 = GLISS_TRIPLES[:, 0, 0], GLISS_TRIPLES[:, 0, 1]
JC1, JF1 = GLISS_TRIPLES[:, 1, 0], GLISS_TRIPLES[:, 1, 1]

# Load ParaDiS 120-simulation database
mat_data = sio.loadmat(str(MAT_PATH))
d_arr = mat_data["DDD_120sims_avgWindows"]
NSIM = d_arr.shape[1]
assert NSIM == 120

EDOTDIR = np.array([d_arr["edotdir"][0, i][0] for i in range(NSIM)], dtype=float)
EDOTDIR /= np.linalg.norm(EDOTDIR, axis=1, keepdims=True)
S_MAT = np.array([d_arr["SchmidFactor"][0, i][0] for i in range(NSIM)], dtype=float)
SIGMA = np.array([d_arr["Stress"][0, i][0] for i in range(NSIM)], dtype=float)
EPS = np.array([d_arr["Strain"][0, i][0] for i in range(NSIM)], dtype=float)
TIME = np.array([d_arr["totalTimeFreq100"][0, i][0] for i in range(NSIM)], dtype=float)
RHO = np.array([d_arr["rhoiFreq100"][0, i] for i in range(NSIM)], dtype=float)
GDOT = np.array([d_arr["avgGammaidot"][0, i] for i in range(NSIM)], dtype=float)
N_LINKS = np.array([d_arr["Ni"][0, i] for i in range(NSIM)], dtype=float) / VOL
LBAR = RHO / N_LINKS
KAPPA = N_LINKS / RHO
HRATE_STORED = np.array([float(d_arr["HRate"][0, i][0, 0]) for i in range(NSIM)])
VALID_HR = ~np.isnan(HRATE_STORED)
assert int(np.sum(VALID_HR)) == 119 and np.isnan(HRATE_STORED[50])

S_CALC = np.abs(np.einsum("sa,jab,sb->sj", EDOTDIR, P_TENS, EDOTDIR))
max_schmid_err = float(np.max(np.abs(S_CALC - S_MAT)))
assert max_schmid_err < 1e-14, f"Schmid mismatch: {max_schmid_err}"
print(f"Verified 120 simulations (119 valid HRate; sim 50 NaN); max |S_calc - S_data| = {max_schmid_err:.2e}")
print(f"Verified FCC pair counts [self,copl,Hirth,Lomer,gliss,coll] = {pair_counts}; 24 glissile triples")

DOM = np.zeros(NSIM, dtype=int)
for s in range(NSIM):
    cands = np.where(np.isclose(S_MAT[s], S_MAT[s].max(), atol=1e-6))[0]
    DOM[s] = cands[0] if len(cands) == 1 else cands[np.argmax(GDOT[s, :, cands].mean(axis=1))]

expected_topo = {
    "[001]": (8, 1, 2, 1, 2, 1, 0, 8, 4),
    "[111]": (6, 1, 0, 1, 2, 1, 0, 6, 3),
    "[011]": (4, 1, 1, 1, 0, 0, 0, 0, 2),
    "[112]": (2, 0, 0, 1, 0, 0, 0, 0, 0),
    "[123]": (1, 0, 0, 0, 0, 0, 0, 0, 0),
}
print("\nFCC Active-Partner Topology Theorem:")
print("  Orient | M_act | n_cp n_Hi n_Lo n_gl n_co | gl_tr(act/inact) | cp_sf(inact)")
for lbl, vec in [("[001]", [0, 0, 1]), ("[111]", [1, 1, 1]), ("[011]", [0, 1, 1]), ("[112]", [1, 1, 2]), ("[123]", [1, 2, 3])]:
    u = np.array(vec, dtype=float)
    u /= np.linalg.norm(u)
    sv = np.abs(np.einsum("a,jab,b->j", u, P_TENS, u))
    act = np.where(np.isclose(sv, sv.max(), atol=1e-6))[0]
    inact = np.setdiff1d(np.arange(12), act)
    act_set = set(act.tolist())
    c_act = [sum(1 for j in act if CLS[act[0], j] == c) for c in range(1, 6)]
    assert all([sum(1 for j in act if CLS[i, j] == c) for c in range(1, 6)] == c_act for i in act)
    gt_act = sum(1 for t in GLISS_TRIPLES[act[0]] if (t[0] in act_set and t[1] in act_set))
    gt_inact = sum(sum(1 for t in GLISS_TRIPLES[i] if (t[0] in act_set and t[1] in act_set)) for i in inact)
    cp_inact = sum(1 for i in inact if sum(1 for j in act if CLS[i, j] == 1) == 2)
    tup = (len(act), c_act[0], c_act[1], c_act[2], c_act[3], c_act[4], gt_act, gt_inact, cp_inact)
    assert tup == expected_topo[lbl], f"Topology mismatch for {lbl}: {tup}"
    print(f"  {lbl:6s} |   {tup[0]:2d}  |   {tup[1]}    {tup[2]}    {tup[3]}    {tup[4]}    {tup[5]}  |       {tup[6]} / {tup[7]:2d}     |      {tup[8]}")


# ==============================================================================
# MODULE 2: THEOREM 1 — STATIONARY RICCATI ODE, DOUBLE-EXP CLOSURE,
#           NON-UNIQUENESS OF r_- CONTINUUM, DYNAMICAL MOMENT SELECTION,
#           AND NON-EXISTENCE ABOVE k_max/A = 3 - 2*sqrt(2) (arXiv:2509.03743)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: THEOREM 1 — RICCATI ODE, TAIL SELECTION & THRESHOLD k_max/A")
print("=" * 78)


def solve_riccati_eigen(G_func, A=1.0, x_m=2.0, xmax=90.0, q_inf_fn=None, gb_max=None):
    eps = 1e-6

    def rhs(x, q, Gb):
        w = float(G_func(x)) - Gb + A
        return q**2 - (A * (1.0 + x) / (x * w)) * q + A / (x * w)

    def blowup(x, q, Gb):
        return 1e3 - abs(q[0])

    blowup.terminal = True

    def mismatch(Gb):
        g0 = float(G_func(0.0))
        w0 = g0 - Gb + A
        if w0 <= 1e-6:
            return None
        q_eps = 1.0 + ((w0 - A) / (w0 + A)) * eps
        sL = solve_ivp(rhs, [eps, x_m], [q_eps], args=(Gb,), events=blowup, method="RK45", rtol=1e-9, atol=1e-11)
        sR = solve_ivp(rhs, [xmax, x_m], [q_inf_fn(Gb, xmax)], args=(Gb,), events=blowup, method="RK45", rtol=1e-9, atol=1e-11)
        if (not sL.success) or (not sR.success) or len(sL.t_events[0]) > 0 or len(sR.t_events[0]) > 0:
            return None
        return float(sL.y[0, -1] - sR.y[0, -1])

    g0 = float(G_func(0.0))
    m0 = mismatch(g0)
    if m0 is not None and abs(m0) < 1e-10:
        Gb_star = g0
    else:
        hi = (g0 + A - 1e-4) if gb_max is None else gb_max
        grid = np.linspace(g0, hi, 24)
        vals = [mismatch(g) for g in grid]
        Gb_star = None
        for k in range(len(vals) - 1):
            if vals[k] is not None and vals[k + 1] is not None and vals[k] * vals[k + 1] <= 0:
                Gb_star = brentq(mismatch, grid[k], grid[k + 1], xtol=1e-11)
                break
        if Gb_star is None:
            return None, None

    xL = np.linspace(eps, x_m, 600)
    xR = np.linspace(x_m, xmax, 2400)
    w0 = float(G_func(0.0)) - Gb_star + A
    q_eps = 1.0 + ((w0 - A) / (w0 + A)) * eps
    sL = solve_ivp(rhs, [eps, x_m], [q_eps], args=(Gb_star,), t_eval=xL, method="RK45", rtol=1e-11, atol=1e-13)
    sR = solve_ivp(rhs, [xmax, x_m], [q_inf_fn(Gb_star, xmax)], args=(Gb_star,), t_eval=xR[::-1], method="RK45", rtol=1e-11, atol=1e-13)
    x_full = np.concatenate([[0.0], xL, xR[1:]])
    q_full = np.concatenate([[1.0], sL.y[0], sR.y[0][::-1][1:]])
    G_full = G_func(x_full)
    w_full = G_full - Gb_star + A
    cum_q = np.zeros_like(x_full)
    cum_q[1:] = np.cumsum(0.5 * (q_full[:-1] + q_full[1:]) * np.diff(x_full))
    T = np.exp(-cum_q)
    S = q_full * T
    p = np.zeros_like(x_full)
    p[0] = 2.0 * A / (w_full[0] + A)
    p[1:] = ((A * (1.0 + x_full[1:]) * q_full[1:] - A) / (x_full[1:] * w_full[1:])) * T[1:]
    m0_chk = float(np.trapezoid(p, x_full))
    m1_chk = float(np.trapezoid(x_full * p, x_full))
    Gb_chk = float(np.trapezoid(x_full * G_full * p, x_full))
    return Gb_star, (x_full, T, S, p, q_full, m0_chk, m1_chk, Gb_chk)


def shoot_forward_pwl(k_val, delta, A=1.0, g0=3.0, x0=5.0, xmax=600.0):
    """Integrate the Riccati ODE forward from the analytic Frobenius branch at x=0."""
    Gb = g0 + delta
    eps = 1e-6
    w0 = A - delta
    q_eps = 1.0 + ((w0 - A) / (w0 + A)) * eps

    def rhs(x, q):
        w = g0 + k_val * max(0.0, x - x0) - Gb + A
        return q**2 - (A * (1.0 + x) / (x * w)) * q + A / (x * w)

    def blow(x, q):
        return 1e3 - abs(q[0])

    blow.terminal = True

    def neg_q(x, q):
        return q[0]

    neg_q.terminal = True

    sol = solve_ivp(rhs, [eps, xmax], [q_eps], events=[blow, neg_q], method="Radau", rtol=1e-11, atol=1e-13, max_step=1.0)
    if len(sol.t_events[0]) > 0 or len(sol.t_events[1]) > 0 or sol.t[-1] < xmax - 1e-3:
        return None
    x = np.concatenate([[0.0], sol.t])
    q = np.concatenate([[1.0], sol.y[0]])
    G = g0 + k_val * np.maximum(0.0, x - x0)
    w = G - Gb + A
    cum_q = np.zeros_like(x)
    cum_q[1:] = np.cumsum(0.5 * (q[:-1] + q[1:]) * np.diff(x))
    T = np.exp(-cum_q)
    S = q * T
    p = np.zeros_like(x)
    p[0] = 2.0 * A / (w[0] + A)
    p[1:] = ((A * (1.0 + x[1:]) * q[1:] - A) / (x[1:] * w[1:])) * T[1:]
    r_eff = float(x[-1] * q[-1])
    # Exact power-law tail closures beyond xmax:
    m0_tot = float(np.trapezoid(p, x) + S[-1])
    m1_tot = float(np.trapezoid(x * p, x) + x[-1] * S[-1] + T[-1])
    tail_x2p = (r_eff * (r_eff + 1.0) / max(r_eff - 1.0, 1e-6)) * x[-1] * T[-1]
    Gb_tot = float(np.trapezoid(x * G * p, x) + (g0 - k_val * x0) * (x[-1] * S[-1] + T[-1]) + k_val * tail_x2p)
    m2_tot = float(np.trapezoid(x**2 * p, x) + tail_x2p)
    m_far = (x >= 150.0) & (x <= 550.0) & (p > 1e-35)
    slope = float(np.polyfit(np.log(x[m_far]), np.log(p[m_far]), 1)[0])
    return dict(min_p=float(np.min(p)), m0=m0_tot, m1=m1_tot, Gb=Gb, Gb_tot=Gb_tot,
                r_eff=r_eff, slope=slope, m2=m2_tot, xT_end=float(x[-1] * T[-1]))


def run_poisson_mc(G_func, A=1.0, N_target=60000, dt=0.004, T_end=14.0, seed=42, stop_x_max=None, init="uniform"):
    rng = np.random.default_rng(seed)
    if init == "uniform":
        L = rng.uniform(0.1, 10.0, size=N_target)
    elif init == "exp":
        L = rng.exponential(1.0, size=N_target)
    L /= L.mean()
    for step in range(int(T_end / dt)):
        L = L * np.exp(np.minimum(0.5 * dt * G_func(L), 50.0))
        L /= L.mean()
        sp = rng.random(len(L)) < (-np.expm1(-A * L * dt))
        if np.any(sp):
            Lsp = L[sp]
            f = rng.random(len(Lsp))
            L = np.concatenate([L[~sp], Lsp * f, Lsp * (1.0 - f)])
        L /= L.mean()
        L = L * np.exp(np.minimum(0.5 * dt * G_func(L), 50.0))
        L /= L.mean()
        if len(L) > 2 * N_target:
            L = L[rng.choice(len(L), size=N_target, replace=False)]
            L /= L.mean()
        if stop_x_max is not None and L.max() > stop_x_max:
            return L, float(np.mean(L * G_func(L))), (step + 1) * dt
    return L, float(np.mean(L * G_func(L))), T_end


def run_pde_conservative(k_val, A=1.0, g0=3.0, x0=5.0, T_end=20.0, init_type="exp", N=350, xmax=1500.0):
    """Conservative finite-volume solver for the normalized splitting-and-growth PDE on [0, xmax]."""
    a = 1.5
    s_edges = np.linspace(0.0, math.log(1.0 + xmax / a), N + 1)
    x_edges = a * (np.exp(s_edges) - 1.0)
    dx = np.diff(x_edges)
    xc = 0.5 * (x_edges[:-1] + x_edges[1:])
    dxc = np.diff(xc)
    G_c = g0 + k_val * np.maximum(0.0, xc - x0)

    R = np.zeros((N, N))
    for m in range(N):
        L = xc[m]
        lo = np.minimum(x_edges[:-1], L)
        hi = np.minimum(x_edges[1:], L)
        w = 2.0 * np.maximum(0.0, hi - lo) / L
        if m > 0:
            dw = float(np.dot(xc, w) - L) / (xc[m] - xc[m - 1])
            w[m] -= dw
            w[m - 1] += dw
        R[:, m] = w

    if init_type == "exp":
        n0 = np.exp(-xc) * dx
    elif init_type == "compact":
        n0 = np.where((xc >= 0.2) & (xc <= 3.0), 1.0, 0.0) * dx
    n0 /= np.sum(n0)
    mean0 = np.sum(xc * n0)
    p0 = np.interp(xc * mean0, xc, n0 / dx, right=0.0) * mean0
    n0 = p0 * dx
    n0 /= np.sum(n0)

    def rhs(t, n):
        n_pos = np.maximum(n, 0.0)
        m1 = float(np.sum(xc * n_pos))
        Gb = float(np.sum(xc * G_c * n_pos) / max(m1, 1e-12))
        w = G_c - Gb + A
        F = np.zeros(N + 1)
        F[1:-1] = np.maximum(w[:-1], 0.0) * (xc[:-1] / dxc) * n_pos[:-1] + np.minimum(w[1:], 0.0) * (xc[1:] / dxc) * n_pos[1:]
        F[-1] = np.maximum(w[-1], 0.0) * (xc[-1] / dx[-1]) * n_pos[-1]
        return -(F[1:] - F[:-1]) + R @ (A * xc * n_pos) - A * (1.0 + xc) * n_pos

    sol = solve_ivp(rhs, [0.0, T_end], n0, method="BDF", rtol=1e-7, atol=1e-11)
    n_end = np.maximum(sol.y[:, -1], 0.0)
    p_end = n_end / dx
    m0 = float(np.sum(n_end))
    m1 = float(np.sum(xc * n_end))
    m2 = float(np.sum(xc**2 * n_end) / max(m0, 1e-12))
    delta = float(np.sum(xc * (G_c - g0) * n_end) / max(m1, 1e-12))
    mask = (xc >= 40.0) & (xc <= min(400.0, 0.4 * xmax)) & (p_end > 1e-30)
    sl = float(np.polyfit(np.log(xc[mask]), np.log(p_end[mask]), 1)[0]) if np.sum(mask) > 5 else float("nan")
    return m0, m1, delta, m2, sl


# 1A: Constant growth -> unique single-exponential p(x) = e^{-x}
Gb_c, (xc, Tc, Sc, pc, qc, m0c, m1c, Gbc) = solve_riccati_eigen(
    lambda x: 3.0 + 0.0 * x, A=1.0, x_m=2.0, xmax=40.0, q_inf_fn=lambda Gb, xm: 1.0
)
err_const = float(np.max(np.abs(pc - np.exp(-xc))))
assert err_const < 1e-9 and abs(m0c - 1.0) < 1e-4 and abs(m1c - 1.0) < 1e-4
print(f"Case 1A (Constant G=3): max|p(x)-e^-x| = {err_const:.3e}, m0={m0c:.6f}, m1={m1c:.6f}, |Gb-Gb_chk|={abs(Gb_c-Gbc):.2e}")

# 1B: Saturating super-linear growth -> double-exponential closure & f2*Lam2 ~ delta/dg
print("\nCase 1B (Saturating bow-out G = 3 + dg*sigma((x-x0)/0.25)):")
for dg, x0 in [(1.0, 5.0), (1.5, 5.0), (2.0, 5.0), (2.5, 6.0), (3.0, 6.0)]:
    G_fn = lambda x, dg=dg, x0=x0: 3.0 + dg / (1.0 + np.exp(-(x - x0) / 0.25))
    q_inf = lambda Gb, xm, dg=dg: 1.0 / (1.0 + (3.0 + dg - Gb))
    Gb, out = solve_riccati_eigen(G_fn, A=1.0, x_m=x0, xmax=110.0, q_inf_fn=q_inf)
    assert out is not None
    xs, Ts, Ss, ps, qs, m0, m1, Gb_chk = out
    delta = Gb - 3.0
    assert abs(Gb - Gb_chk) < 2e-4 and abs(m0 - 1.0) < 2e-4 and abs(m1 - 1.0) < 2e-4
    lam1_th = 1.0 - delta
    lam2_th = 1.0 + (dg - delta)
    m_lg = (xs >= x0 + 8.0) & (xs <= x0 + 35.0) & (ps > 1e-14)
    lam2_ode = -1.0 / float(np.polyfit(xs[m_lg], np.log(ps[m_lg]), 1)[0])
    ix0 = int(np.argmin(np.abs(xs - x0)))
    f2 = float(Ss[ix0])
    Lam2 = float((x0 * Ss[ix0] + Ts[ix0]) / Ss[ix0])
    mc_str = ""
    if dg in (1.0, 1.5, 2.0):
        x_mc, Gb_mc, _ = run_poisson_mc(G_fn, A=1.0, N_target=60000, dt=0.004, T_end=15.0, seed=42)
        d_mc = Gb_mc - 3.0
        f2_mc = float(np.mean(x_mc >= x0))
        Lam2_mc = float(np.mean(x_mc[x_mc >= x0]))
        assert abs(delta - d_mc) / delta < 0.08
        assert abs(f2 - f2_mc) / f2 < 0.08
        assert abs(Lam2 - Lam2_mc) / Lam2 < 0.05
        mc_str = f" | MC: delta={d_mc:.4f}, f2={f2_mc:.4f}, Lam2={Lam2_mc:.2f}"
    assert abs(f2 * Lam2 - delta / dg) / (delta / dg) < 0.06
    print(f"  dg={dg:.1f}, x0={x0:.1f} | delta={delta:.4f} | lam1_th={lam1_th:.3f}, lam2(th/ODE)={lam2_th:.3f}/{lam2_ode:.3f} | f2={f2:.4f}, Lam2={Lam2:.2f} | f2*Lam2={f2*Lam2:.4f} vs delta/dg={delta/dg:.4f}{mc_str}")

# 1C: Piecewise-linear growth G = 3 + k*(x-5)_+ (REVISED: non-uniqueness, moment selection, non-existence above k_max)
K_MAX = 3.0 - 2.0 * math.sqrt(2.0)
assert abs(K_MAX - 0.1715728752538099) < 1e-12
print(f"\nCase 1C (Piecewise-linear G = 3 + k*(x-5)_+, threshold k_max/A = 3 - 2*sqrt(2) = {K_MAX:.6f}):")
print("  (i) Subcritical minimal r_+ branch (selected by finite moment M_{m+1} < inf for m in (r_-, r_+)):")
delta_star_012 = None
for k_val in [0.08, 0.12, 0.15, 0.165, 0.170]:
    kap = 1.0 / k_val
    r_p = 0.5 * ((kap - 1.0) + math.sqrt(kap**2 - 6.0 * kap + 1.0))
    r_m = 0.5 * ((kap - 1.0) - math.sqrt(kap**2 - 6.0 * kap + 1.0))
    assert 1.0 < r_m < 1.0 + math.sqrt(2.0) < r_p
    G_fn = lambda x, k=k_val: 3.0 + k * np.maximum(0.0, x - 5.0)
    Gb, out = solve_riccati_eigen(G_fn, A=1.0, x_m=5.0, xmax=300.0, q_inf_fn=lambda Gb, xm, rp=r_p: rp / xm, gb_max=3.05)
    assert out is not None
    xs, Ts, Ss, ps, qs, m0, m1, Gb_chk = out
    delta = Gb - 3.0
    if abs(k_val - 0.12) < 1e-9:
        delta_star_012 = delta
    m_far = (xs >= 100.0) & (xs <= 280.0) & (ps > 1e-35)
    slope_far = float(np.polyfit(np.log(xs[m_far]), np.log(ps[m_far]), 1)[0])
    m_mid = (xs >= 6.0) & (xs <= 20.0) & (ps > 1e-14)
    lam2_mid = -1.0 / float(np.polyfit(xs[m_mid], np.log(ps[m_mid]), 1)[0])
    assert abs(slope_far - (-(r_p + 2.0))) / (r_p + 2.0) < 0.05
    assert abs(Gb - Gb_chk) < 2e-4
    print(f"    k={k_val:.3f}: r_-={r_m:.3f}, r_+={r_p:.3f} | -(r_++2)={-(r_p+2):.2f} vs ODE far={slope_far:.2f} | finite[6,20] eff lam2={lam2_mid:.2f} | delta*={delta:.6f}")

# (ii) Explicit verification of non-uniqueness of stationary ODE at A=1, g0=3, x0=5, k=0.12:
kap_012 = 1.0 / 0.12
rp_012 = 0.5 * ((kap_012 - 1.0) + math.sqrt(kap_012**2 - 6.0 * kap_012 + 1.0))
rm_012 = 0.5 * ((kap_012 - 1.0) - math.sqrt(kap_012**2 - 6.0 * kap_012 + 1.0))
assert shoot_forward_pwl(0.12, 0.005) is None, "Expected delta < delta* to lose positivity"
print(f"  (ii) Non-uniqueness of stationary ODE at k=0.12 (delta*={delta_star_012:.6f}, -(r_-+2)={-(rm_012+2):.3f}):")
print("    delta=0.005 < delta*: loses positivity (no nonnegative stationary density)")
for d_test in [0.02, 0.05]:
    res = shoot_forward_pwl(0.12, d_test, xmax=600.0)
    assert res is not None and res["min_p"] > 0.0
    assert abs(res["m0"] - 1.0) < 1e-3 and abs(res["m1"] - 1.0) < 1e-3
    assert abs(res["Gb"] - res["Gb_tot"]) < 5e-4
    assert abs(res["slope"] - (-(rm_012 + 2.0))) < 0.03
    print(f"    delta={d_test:.2f} > delta*: min(p)={res['min_p']:.2e}>0, m0={res['m0']:.6f}, m1={res['m1']:.6f}, |Gb-Gb_chk|={abs(res['Gb']-res['Gb_tot']):.2e}, far_slope={res['slope']:.3f} (~ -(r_-+2)={-(rm_012+2):.3f}), M2={res['m2']:.3f} (M3=inf)")

# (iii) Dynamical moment selection at k=0.12: c_m < 0 on (r_-, r_+) bounds M_m(t) and time-avg M_{m+1}, selecting delta*
c2_012 = 2.0 * 0.12 - 1.0 / 3.0  # m=2 in (r_-=1.406, r_+=5.927) -> c_2 = -0.09333 < 0
assert c2_012 < 0.0
x_mc_012, Gb_mc_012, _ = run_poisson_mc(lambda x: 3.0 + 0.12 * np.maximum(0.0, x - 5.0), A=1.0, N_target=60000, dt=0.004, T_end=18.0, seed=42, init="uniform")
d_mc_012 = Gb_mc_012 - 3.0
m3_mc_012 = float(np.mean(x_mc_012**3))
m0_p12e, m1_p12e, d_p12e, m2_p12e, sl_p12e = run_pde_conservative(0.12, T_end=25.0, init_type="exp", N=500, xmax=1500.0)
m0_p12c, m1_p12c, d_p12c, m2_p12c, sl_p12c = run_pde_conservative(0.12, T_end=25.0, init_type="compact", N=500, xmax=1500.0)
assert abs(d_mc_012 - delta_star_012) < 0.003 and d_mc_012 < 0.015  # cleanly selects delta* ~ 0.0082, NOT 0.02 or 0.05
assert abs(d_p12e - d_p12c) < 1e-5 and sl_p12e < -7.0  # steep r_+ tail, NOT -3.41
print(f"  (iii) Dynamical selection at k=0.12 (c_2 = {c2_012:.4f} < 0 bounds M_2(t) and avg M_3):")
print(f"    MC (uniform IC, T=18): delta={d_mc_012:.5f} (vs delta*={delta_star_012:.5f}), M3={m3_mc_012:.2f} (finite)")
print(f"    Conservative PDE (N=500, xmax=1500, T=25): exp IC -> delta={d_p12e:.5f}, slope={sl_p12e:.2f}; compact IC -> delta={d_p12c:.5f}, slope={sl_p12c:.2f}")

# (iv) Supercritical k > k_max: proved non-existence & c_m > 0 for all m > 0; numerical cutoff divergence & MC behavior
c_min_020 = (1.0 + math.sqrt(2.0)) * 0.20 - (math.sqrt(2.0) / (2.0 + math.sqrt(2.0)))
assert c_min_020 > 0.0
print("  (iv) Supercritical k > k_max (no stationary solution exists; c_m > 0 for all m > 0):")
pde_deltas_020 = []
for xm in [500.0, 2000.0, 8000.0]:
    _, _, d_xm, m2_xm, sl_xm = run_pde_conservative(0.20, T_end=15.0, init_type="exp", N=300, xmax=xm)
    pde_deltas_020.append(d_xm)
    print(f"    Truncated PDE k=0.20 (xmax={xm:6.0f}, T=15): delta={d_xm:7.3f}, M2={m2_xm:6.2f}, slope={sl_xm:.2f}")
assert pde_deltas_020[2] > 3.0 * pde_deltas_020[1] > 3.0 * pde_deltas_020[0]

x_bu, Gb_bu, t_bu = run_poisson_mc(
    lambda x: 3.0 + 0.25 * np.maximum(0.0, x - 5.0),
    A=1.0, N_target=25000, dt=0.002, T_end=8.0, seed=42, stop_x_max=500.0,
)
assert (Gb_bu - 3.0) > 1.0 and x_bu.max() > 500.0
x_meta, Gb_meta, _ = run_poisson_mc(
    lambda x: 3.0 + 0.18 * np.maximum(0.0, x - 5.0),
    A=1.0, N_target=25000, dt=0.004, T_end=10.0, seed=42, stop_x_max=500.0,
)
print(f"    Finite-N MC k=0.25 (strongly supercritical, stopped at T={t_bu:.2f}): max(x)={x_bu.max():.1f}, Gbar-3={Gb_bu-3.0:.3f} (> A=1, runaway)")
print(f"    Finite-N MC k=0.18 (weakly supercritical, T=10.0): max(x)={x_meta.max():.1f}, Gbar-3={Gb_meta-3.0:.4f} (finite-N metastability)")


# ==============================================================================
# MODULE 3: THEOREM 2 — FRANK-READ BOW-OUT & EXACT SPLIT-DOMAIN PIECEWISE
#           LAPLACE INTERNAL-STRESS FLOW RULES (arXiv:2006.08847 Eq. 9 & 2610.23674)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: THEOREM 2 — FRANK-READ & SPLIT-DOMAIN PIECEWISE LAPLACE FLOW RULES")
print("=" * 78)

# 2A: Exact elementary integral identity: int_{u_c}^inf u*e^-u*(1 - u_c/u) du = e^{-u_c}
for uc_test in [0.5, 1.5, 3.0, 5.0]:
    val_q, _ = quad(lambda u: u * math.exp(-u) * max(0.0, 1.0 - uc_test / u), 0.0, 80.0, epsabs=1e-13, epsrel=1e-13)
    assert abs(val_q - math.exp(-uc_test)) < 1e-12
print("Verified Frank-Read exponential integral identity to < 1e-12 across u_c in {0.5, 1.5, 3.0, 5.0}")

# 2C: Full piecewise Laplace integral (withdrawing naive Bessel-K2 for tau > 0)
xi_gl, wi_gl = np.polynomial.legendre.leggauss(48)
T01_GL, W01_GL = 0.5 * (xi_gl + 1.0), 0.5 * wi_gl
T01_SQ = T01_GL**2
T01_JAC_W = (2.0 * T01_GL) * W01_GL
S_LAG, W_LAG = np.polynomial.laguerre.laggauss(48)


def v_lap_full_quad(tau, lb, sig_int, alpha0, c_mob=1.0):
    """Direct scipy.integrate.quad integration of the FULL piecewise Laplace velocity law."""
    uc = alpha0 * MU * B_MAG / (lb * tau)
    v_below, _ = quad(
        lambda u: u * math.exp(-u) * 0.5 * sig_int * math.exp((tau - alpha0 * MU * B_MAG / (lb * u)) / sig_int),
        0.0, uc, epsabs=1e-13, epsrel=1e-13,
    )
    v_above, _ = quad(
        lambda u: u * math.exp(-u) * ((tau - alpha0 * MU * B_MAG / (lb * u)) + 0.5 * sig_int * math.exp(-(tau - alpha0 * MU * B_MAG / (lb * u)) / sig_int)),
        uc, np.inf, epsabs=1e-13, epsrel=1e-13,
    )
    return c_mob * (B_MAG / B_DRAG) * (v_below + v_above)


def v_lap_split_quad(tau, lb, sig_int, alpha0, c_mob=1.0):
    """Exact split-domain decomposition: v_FR + (b*sig_int/(2*B)) * [e^eta*I_-(a,uc) + e^-eta*I_+(a,uc)]."""
    a = alpha0 * MU * B_MAG / (lb * sig_int)
    eta = tau / sig_int
    uc = a / eta
    v_fr_part = tau * math.exp(-uc)
    Im_e, _ = quad(lambda u: u * math.exp(-u - a / u + eta), 0.0, uc, epsabs=1e-13, epsrel=1e-13)
    Ip_e, _ = quad(lambda u: u * math.exp(-u + a / u - eta), uc, np.inf, epsabs=1e-13, epsrel=1e-13)
    return c_mob * (B_MAG / B_DRAG) * (v_fr_part + 0.5 * sig_int * (Im_e + Ip_e))


def v_and_dv_lap_split_vec(tau_arr, lb_arr, sig_int, alpha0, c_mob=1.0, symmetric=False):
    """Vectorized Gauss-Legendre ([0, uc]) + Gauss-Laguerre ([uc, inf)) evaluator & analytical dv/dtau."""
    tp = np.maximum(tau_arr, 1e2)
    a = alpha0 * MU * B_MAG / (lb_arr * sig_int)
    eta = tp / sig_int
    uc = a / eta
    e_uc = np.exp(-np.minimum(uc, 700.0))
    u_m = uc[:, None] * T01_SQ[None, :]
    arg_m = -u_m - a[:, None] / np.maximum(u_m, 1e-30) + eta[:, None]
    Im_e = (u_m * np.exp(np.clip(arg_m, -700.0, 0.0)) * uc[:, None]) @ T01_JAC_W
    u_p = uc[:, None] + S_LAG[None, :]
    arg_p = a[:, None] / u_p - eta[:, None]
    Ip_e = e_uc * ((u_p * np.exp(np.clip(arg_p, -700.0, 0.0))) @ W_LAG)
    pref = c_mob * (B_MAG / B_DRAG)
    v_fwd = pref * (tp * e_uc + 0.5 * sig_int * (Im_e + Ip_e))
    dv_fwd = pref * ((1.0 + uc) * e_uc + 0.5 * (Im_e - Ip_e))
    if not symmetric:
        return v_fwd, dv_fwd
    z = 2.0 * np.sqrt(a)
    bwd = pref * 0.5 * sig_int * np.exp(-np.minimum(eta, 700.0)) * (0.5 * z**2 * kv(2, z))
    return v_fwd - bwd, dv_fwd + bwd / sig_int


def v_naive_k2(tau_arr, lb_arr, sig_int, alpha0, c_mob=1.0):
    """Invalid naive sub-threshold Bessel-K2 continuation for tau > 0 (retained ONLY as error diagnostic)."""
    z = 2.0 * np.sqrt(alpha0 * MU * B_MAG / (lb_arr * sig_int))
    return c_mob * (B_MAG * sig_int / (2.0 * B_DRAG)) * np.exp(np.minimum(tau_arr / sig_int, 80.0)) * (0.5 * z**2 * kv(2, z))


# Check exact split-domain identity vs full piecewise quad across 4 regimes (including tau=8 MPa, lb=0.5 um)
sig_it, a0_t = 2.638e6, 1.455
print("\nVerification of full piecewise Laplace integral vs split-domain decomposition (c_mob=1):")
for tau_t, lb_t in [(8e6, 0.5e-6), (1.03e6, 0.5e-6), (12e6, 1.2e-6), (3e6, 0.3e-6)]:
    q_full = v_lap_full_quad(tau_t, lb_t, sig_it, a0_t, 1.0)
    q_split = v_lap_split_quad(tau_t, lb_t, sig_it, a0_t, 1.0)
    q_vec, _ = v_and_dv_lap_split_vec(np.array([tau_t]), np.array([lb_t]), sig_it, a0_t, 1.0)
    q_k2 = float(v_naive_k2(np.array([tau_t]), np.array([lb_t]), sig_it, a0_t, 1.0)[0])
    assert abs(q_full - q_split) / q_full < 1e-12
    assert abs(q_full - float(q_vec[0])) / q_full < 1e-7
    assert q_full < q_k2  # strict upper bound for all tau > 0
    uc_t = a0_t * MU * B_MAG / (lb_t * tau_t)
    print(f"  tau={tau_t/1e6:5.2f} MPa, lb={lb_t*1e6:.2f} um (u_c={uc_t:5.2f}): full_quad={q_full:.6f} vs split={q_split:.6f} (rel={abs(q_full-q_split)/q_full:.2e}), vec_rel={abs(q_full-q_vec[0])/q_full:.2e} | naive_K2={q_k2:.6f} (overshoot)")

# Also check exact Bessel-K2 limit at tau = 0 (u_c = inf, where sub-threshold branch genuinely applies to all l > 0)
v_tau0_quad, _ = quad(lambda u: u * math.exp(-u) * (B_MAG * sig_it / (2.0 * B_DRAG)) * math.exp(-a0_t * MU * B_MAG / (0.5e-6 * u * sig_it)), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
v_tau0_k2 = float(v_naive_k2(np.array([0.0]), np.array([0.5e-6]), sig_it, a0_t, 1.0)[0])
assert abs(v_tau0_quad - v_tau0_k2) / v_tau0_k2 < 1e-12
print(f"  tau= 0.00 MPa, lb=0.50 um (u_c=  inf): full_quad={v_tau0_quad:.6f} vs exact K2={v_tau0_k2:.6f} (rel={abs(v_tau0_quad-v_tau0_k2)/v_tau0_k2:.2e})")

TAU_ALL = S_MAT[:, None, :] * SIGMA[:, :, None]
V_DDD = GDOT / (RHO * B_MAG)
MASK_ACT = (GDOT > 50.0) & (TAU_ALL > 1e6)
TAU_V, LB_V, V_V = TAU_ALL[MASK_ACT], LBAR[MASK_ACT], V_DDD[MASK_ACT]
assert len(V_V) == 4660 and float(TAU_V.min()) > 1e6

B_ALL = NSIM * 9
S_FLAT = np.repeat(S_MAT, 9, axis=0)
R_FLAT = RHO.reshape(B_ALL, 12)
LB_FLAT = LBAR.reshape(B_ALL, 12)
SIG_FLAT = SIGMA.reshape(B_ALL)


def metrics_stress_hr(sig_pred):
    st, sp = SIGMA / 1e6, sig_pred / 1e6
    s_rmse = float(np.sqrt(np.mean((sp - st) ** 2)))
    s_r2 = float(1.0 - np.sum((sp - st) ** 2) / np.sum((st - st.mean()) ** 2))
    hr_p = np.array([np.polyfit(EPS[s] / S_MAT[s, DOM[s]], S_MAT[s, DOM[s]] * sig_pred[s], 1)[0] / 1e6 for s in range(NSIM)])
    hr_t = HRATE_STORED / 1e6
    hr_rmse = float(np.sqrt(np.mean((hr_p[VALID_HR] - hr_t[VALID_HR]) ** 2)))
    hr_r2 = float(1.0 - np.sum((hr_p[VALID_HR] - hr_t[VALID_HR]) ** 2) / np.sum((hr_t[VALID_HR] - hr_t[VALID_HR].mean()) ** 2))
    return s_rmse, s_r2, hr_rmse, hr_r2, hr_p


def v_fr(tau, lb, alpha0, c_mob=1.0):
    tp = np.maximum(tau, 1e3)
    return c_mob * (B_MAG * tp / B_DRAG) * np.exp(-np.minimum(alpha0 * MU * B_MAG / (lb * tp), 80.0))


def solve_sig_fr(alpha0, c_mob=1.0):
    sg = SIG_FLAT.copy()
    for _ in range(15):
        ti = np.maximum(S_FLAT * sg[:, None], 1e3)
        uc = np.minimum(alpha0 * MU * B_MAG / (LB_FLAT * ti), 80.0)
        vi = c_mob * (B_MAG * ti / B_DRAG) * np.exp(-uc)
        dvi = (vi / ti) * (1.0 + uc)
        f = np.sum(S_FLAT * R_FLAT * B_MAG * vi, axis=1) - EDOT
        df = np.sum((S_FLAT**2) * R_FLAT * B_MAG * dvi, axis=1)
        sg -= np.clip(f / np.maximum(df, 1e-20), -5e6, 5e6)
        if np.max(np.abs(f)) < 1e-3:
            break
    return sg.reshape(NSIM, 9)


def solve_sig_lap(sig_int, alpha0, c_mob, idxs=None, symmetric=False):
    if idxs is None:
        idxs = np.arange(NSIM)
    B = len(idxs) * 9
    Sf = np.repeat(S_MAT[idxs], 9, axis=0)
    Rf = RHO[idxs].reshape(B, 12)
    Lf = LBAR[idxs].reshape(B, 12)
    sg = SIGMA[idxs].reshape(B).copy()
    for _ in range(12):
        ti = Sf * sg[:, None]
        v0, dv0 = v_and_dv_lap_split_vec(ti.ravel(), Lf.ravel(), sig_int, alpha0, c_mob, symmetric)
        v0, dv0 = v0.reshape(B, 12), dv0.reshape(B, 12)
        f = np.sum(Sf * Rf * B_MAG * v0, axis=1) - EDOT
        df = np.sum((Sf**2) * Rf * B_MAG * dv0, axis=1)
        sg -= np.clip(f / np.maximum(df, 1e-20), -5e6, 5e6)
        if np.max(np.abs(f)) < 1e-2:
            break
    return sg.reshape(len(idxs), 9)


# Published 4-param Akhondzadeh link-length empirical law (arXiv:2006.08847 Eq. 9; called "Eq. 6" in #11575)
v0_pub, s1_pub, alpha_pub, tau0_pub = 0.557, 2.62e6, 0.39, 4.28e6
vp_eq9 = v0_pub * np.exp((TAU_V - (alpha_pub * MU * B_MAG / LB_V - tau0_pub)) / s1_pub)
v_rmse_eq9 = float(np.sqrt(np.mean((vp_eq9 - V_V) ** 2)))
v_r2_eq9 = float(1.0 - np.sum((vp_eq9 - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
sg_eq9 = SIG_FLAT.copy()
tau_c_eq9 = alpha_pub * MU * B_MAG / LB_FLAT - tau0_pub
for _ in range(15):
    gi = R_FLAT * B_MAG * v0_pub * np.exp(np.clip((S_FLAT * sg_eq9[:, None] - tau_c_eq9) / s1_pub, -50.0, 50.0))
    f = np.sum(S_FLAT * gi, axis=1) - EDOT
    df = np.sum((S_FLAT**2) * gi, axis=1) / s1_pub
    sg_eq9 -= np.clip(f / np.maximum(df, 1e-30), -5e6, 5e6)
sm_eq9, sr_eq9, hm_eq9, hr_eq9, hp_eq9 = metrics_stress_hr(sg_eq9.reshape(NSIM, 9))

# 1-param & 2-param Frank-Read bow-out laws (velocity-only fit + 5-fold CV)
a1_v = float(least_squares(lambda p: v_fr(TAU_V, LB_V, p[0], 1.0) - V_V, [1.5], bounds=([0.1], [5.0])).x[0])
vp_1v = v_fr(TAU_V, LB_V, a1_v, 1.0)
v_rmse_1v = float(np.sqrt(np.mean((vp_1v - V_V) ** 2)))
v_r2_1v = float(1.0 - np.sum((vp_1v - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
sm_1v, sr_1v, hm_1v, hr_1v, hp_1v = metrics_stress_hr(solve_sig_fr(a1_v, 1.0))

all_idx = np.arange(NSIM)
perm = np.random.default_rng(42).permutation(NSIM)
sp_cv1 = np.zeros((NSIM, 9))
sp_cv2 = np.zeros((NSIM, 9))
vp_cv_lap = np.zeros_like(V_DDD)
sp_cv_lap = np.zeros((NSIM, 9))
for fold in range(5):
    val = perm[fold::5]
    trn = np.setdiff1d(all_idx, val)
    a1_f = float(least_squares(lambda p: (solve_sig_fr(p[0], 1.0)[trn] - SIGMA[trn]).ravel() / 1e6, [1.5], bounds=([0.1], [5.0])).x[0])
    p2_f = least_squares(lambda p: (solve_sig_fr(p[0], p[1])[trn] - SIGMA[trn]).ravel() / 1e6, [1.5, 0.7], bounds=([0.1, 0.01], [5.0, 5.0])).x
    sp_cv1[val] = solve_sig_fr(a1_f, 1.0)[val]
    sp_cv2[val] = solve_sig_fr(float(p2_f[0]), float(p2_f[1]))[val]

    m_tr = MASK_ACT[trn]
    opt_lv = least_squares(
        lambda p: v_and_dv_lap_split_vec(TAU_ALL[trn][m_tr], LBAR[trn][m_tr], p[0] * 1e6, p[1], p[2])[0] - V_DDD[trn][m_tr],
        [2.6, 1.45, 0.55], bounds=([0.1, 0.1, 0.01], [15.0, 6.0, 5.0]),
    )
    vp_cv_lap[val] = v_and_dv_lap_split_vec(TAU_ALL[val].ravel(), LBAR[val].ravel(), opt_lv.x[0] * 1e6, opt_lv.x[1], opt_lv.x[2])[0].reshape(len(val), 9, 12)
    sp_cv_lap[val] = solve_sig_lap(opt_lv.x[0] * 1e6, opt_lv.x[1], opt_lv.x[2], val)

a1_s = float(least_squares(lambda p: (solve_sig_fr(p[0], 1.0).ravel() - SIG_FLAT) / 1e6, [1.5], bounds=([0.1], [5.0])).x[0])
p2_s = least_squares(lambda p: (solve_sig_fr(p[0], p[1]).ravel() - SIG_FLAT) / 1e6, [1.5, 0.7], bounds=([0.1, 0.01], [5.0, 5.0])).x
sm_1cv, sr_1cv, hm_1cv, hr_1cv, hp_1cv = metrics_stress_hr(sp_cv1)
sm_2cv, sr_2cv, hm_2cv, hr_2cv, hp_2cv = metrics_stress_hr(sp_cv2)

u_pk_1s = 1.0 + a1_s * MU * B_MAG / (LB_V * TAU_V)
u_pk_1v = 1.0 + a1_v * MU * B_MAG / (LB_V * TAU_V)
u_pk_2s = 1.0 + float(p2_s[0]) * MU * B_MAG / (LB_V * TAU_V)
s_eff_2s = (TAU_V / u_pk_2s) / 1e6

vp_1s = v_fr(TAU_V, LB_V, a1_s, 1.0)
v_rmse_1s = float(np.sqrt(np.mean((vp_1s - V_V) ** 2)))
v_r2_1s = float(1.0 - np.sum((vp_1s - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
vp_2s = v_fr(TAU_V, LB_V, float(p2_s[0]), float(p2_s[1]))
v_rmse_2s = float(np.sqrt(np.mean((vp_2s - V_V) ** 2)))
v_r2_2s = float(1.0 - np.sum((vp_2s - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))

# Full-fit 3-param exact split-domain piecewise Laplace (one-sided AND physically symmetric odd-in-tau)
opt_lap = least_squares(
    lambda p: v_and_dv_lap_split_vec(TAU_V, LB_V, p[0] * 1e6, p[1], p[2], False)[0] - V_V,
    [2.6, 1.45, 0.55], bounds=([0.1, 0.1, 0.01], [15.0, 6.0, 5.0]),
)
vp_lap, _ = v_and_dv_lap_split_vec(TAU_V, LB_V, opt_lap.x[0] * 1e6, opt_lap.x[1], opt_lap.x[2], False)
v_rmse_lap = float(np.sqrt(np.mean((vp_lap - V_V) ** 2)))
v_r2_lap = float(1.0 - np.sum((vp_lap - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
sm_lap, sr_lap, hm_lap, hr_lap, _ = metrics_stress_hr(solve_sig_lap(opt_lap.x[0] * 1e6, opt_lap.x[1], opt_lap.x[2]))

v_rmse_lap_cv = float(np.sqrt(np.mean((vp_cv_lap[MASK_ACT] - V_V) ** 2)))
v_r2_lap_cv = float(1.0 - np.sum((vp_cv_lap[MASK_ACT] - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
sm_lap_cv, sr_lap_cv, hm_lap_cv, hr_lap_cv, _ = metrics_stress_hr(sp_cv_lap)

# Symmetric (odd-in-tau) two-sided Laplace model
opt_sym = least_squares(
    lambda p: v_and_dv_lap_split_vec(TAU_V, LB_V, p[0] * 1e6, p[1], p[2], True)[0] - V_V,
    [2.6, 1.45, 0.55], bounds=([0.1, 0.1, 0.01], [15.0, 6.0, 5.0]),
)
vp_sym, _ = v_and_dv_lap_split_vec(TAU_V, LB_V, opt_sym.x[0] * 1e6, opt_sym.x[1], opt_sym.x[2], True)
v_rmse_sym = float(np.sqrt(np.mean((vp_sym - V_V) ** 2)))
v_r2_sym = float(1.0 - np.sum((vp_sym - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
sm_sym, sr_sym, hm_sym, hr_sym, _ = metrics_stress_hr(solve_sig_lap(opt_sym.x[0] * 1e6, opt_sym.x[1], opt_sym.x[2], symmetric=True))

# Diagnostic: Naive Bessel-K2 formula with the exact fitted Laplace parameters (demonstrating why it is withdrawn!)
vp_k2_diag = v_naive_k2(TAU_V, LB_V, opt_lap.x[0] * 1e6, opt_lap.x[1], opt_lap.x[2])
v_rmse_k2_diag = float(np.sqrt(np.mean((vp_k2_diag - V_V) ** 2)))
v_r2_k2_diag = float(1.0 - np.sum((vp_k2_diag - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
a_diag = opt_lap.x[1] * MU * B_MAG / (LB_V * opt_lap.x[0] * 1e6)
uc_diag = a_diag / (TAU_V / (opt_lap.x[0] * 1e6))
ustar_diag = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * a_diag))
frac_above_saddle = float(np.mean(uc_diag < ustar_diag))
assert np.all(vp_lap <= vp_k2_diag * (1.0 + 1e-10)), "Upper bound v_Lap <= v_naive_K2 failed"
assert np.all(vp_lap[uc_diag < 15.0] < vp_k2_diag[uc_diag < 15.0]), "Strict upper bound failed for u_c < 15"
assert v_rmse_k2_diag > 5.0 and frac_above_saddle > 0.80

# Honest trade-off assertions (explicitly verifying BOTH gains and deficits vs Akhondzadeh Eq. 9)
assert hm_1cv < hm_eq9 and hm_1v < hm_eq9  # 1p FR beats Eq. 9 on hardening rate
assert v_rmse_1s > v_rmse_eq9 and sm_1cv > sm_eq9  # Eq. 9 beats 1p FR on velocity & stress
assert v_rmse_lap < v_rmse_eq9 and v_rmse_lap_cv < v_rmse_eq9  # 3p Laplace beats Eq. 9 on velocity
assert sm_lap > sm_eq9 and hm_lap > hm_eq9  # Eq. 9 beats 3p Laplace on stress & hardening rate
assert 4.0 < float(np.median(u_pk_1s)) < 4.5
assert abs(float(opt_lap.x[0]) - 2.62) / 2.62 < 0.02
assert abs(float(np.median(s_eff_2s)) - 2.62) / 2.62 < 0.02

print("\nLink-length flow-rule comparison across 120 ParaDiS Cu runs (true DDD rho_i, lbar_i):")
print(f"  Akhondzadeh Eq(9) empirical (4p)      : v=({v_rmse_eq9:.3f} m/s, R2={v_r2_eq9:.4f}) | sig=({sm_eq9:.3f} MPa, R2={sr_eq9:.4f}) | HR=({hm_eq9:.2f} MPa, R2={hr_eq9:.4f}) | [001]={hp_eq9[117]:.1f}, [111]={hp_eq9[119]:.1f}, [011]={hp_eq9[118]:.1f}")
print(f"  1p FR exact-B (v-fit, a0={a1_v:.4f})   : v=({v_rmse_1v:.3f} m/s, R2={v_r2_1v:.4f}) | sig=({sm_1v:.3f} MPa, R2={sr_1v:.4f}) | HR=({hm_1v:.2f} MPa, R2={hr_1v:.4f}) | u_peak med={np.median(u_pk_1v):.2f}")
print(f"  1p FR exact-B (5-fold CV, a0={a1_s:.4f}): v=({v_rmse_1s:.3f} m/s, R2={v_r2_1s:.4f}) | sig=({sm_1cv:.3f} MPa, R2={sr_1cv:.4f}) | HR=({hm_1cv:.2f} MPa, R2={hr_1cv:.4f}) | [001]={hp_1cv[117]:.1f}, [111]={hp_1cv[119]:.1f}, [011]={hp_1cv[118]:.1f} | u_peak med={np.median(u_pk_1s):.2f} (IQR [{np.percentile(u_pk_1s,25):.2f}, {np.percentile(u_pk_1s,75):.2f}])")
print(f"  2p FR (5-fold CV, a0={p2_s[0]:.4f}, cm={p2_s[1]:.3f}): v=({v_rmse_2s:.3f} m/s, R2={v_r2_2s:.4f}) | sig=({sm_2cv:.3f} MPa, R2={sr_2cv:.4f}) | HR=({hm_2cv:.2f} MPa, R2={hr_2cv:.4f}) | s_eff med={np.median(s_eff_2s):.2f} MPa")
print(f"  3p Split-Laplace full (si={opt_lap.x[0]:.3f}, a0={opt_lap.x[1]:.3f}, cm={opt_lap.x[2]:.3f}): v=({v_rmse_lap:.3f} m/s, R2={v_r2_lap:.4f}; MSE red={(1-v_rmse_lap**2/v_rmse_eq9**2)*100:.1f}%) | sig=({sm_lap:.3f} MPa, R2={sr_lap:.4f}) | HR=({hm_lap:.2f} MPa, R2={hr_lap:.4f})")
print(f"  3p Split-Laplace 5-fold CV            : v=({v_rmse_lap_cv:.3f} m/s, R2={v_r2_lap_cv:.4f}; MSE red={(1-v_rmse_lap_cv**2/v_rmse_eq9**2)*100:.1f}%) | sig=({sm_lap_cv:.3f} MPa, R2={sr_lap_cv:.4f}) | HR=({hm_lap_cv:.2f} MPa, R2={hr_lap_cv:.4f})")
print(f"  3p Sym-Laplace odd-in-tau (si={opt_sym.x[0]:.3f}, a0={opt_sym.x[1]:.3f}, cm={opt_sym.x[2]:.3f}): v=({v_rmse_sym:.3f} m/s, R2={v_r2_sym:.4f}) | sig=({sm_sym:.3f} MPa, R2={sr_sym:.4f}) | HR=({hm_sym:.2f} MPa, R2={hr_sym:.4f})")
print(f"  [WITHDRAWN DIAGNOSTIC] Naive K2 (same 3p params): v=({v_rmse_k2_diag:.3f} m/s, R2={v_r2_k2_diag:.4f}); u_c < u_* in {frac_above_saddle*100:.1f}% of 4,660 states (median u_c={np.median(uc_diag):.2f} vs u_*={np.median(ustar_diag):.2f})")


# ==============================================================================
# MODULE 4: THEOREM 3 — STICKY-NODE UNZIPPING GLOBAL BIFURCATION IN (rho, N)
#           & QUADRATIC LINK-SWEEP EMERGENCE OF a'_ij (arXiv:2210.14343)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 4: THEOREM 3 — STICKY-NODE UNZIPPING BIFURCATION & a'_ij EMERGENCE")
print("=" * 78)

b_Ta = 0.33032e-9 * math.sqrt(3.0) / 2.0  # BCC Ta Burgers vector (arXiv:2210.14343)
bf_Ta, cg_Ta, nu_r_Ta, nu_N_Ta = 0.08, 0.05, 12.0, 10.0
a1_Ta, a2_Ta = 2.0 * bf_Ta / b_Ta, cg_Ta / b_Ta


def ode_sticky(gam, y, nuN):
    r, N = y
    return [a2_Ta * N / r - nu_r_Ta * r, a1_Ta * r - nuN * N]


sol0 = solve_ivp(ode_sticky, [0.0, 20.0], [1e14, 1e21], args=(0.0,), rtol=1e-10, atol=1e-12)
r_end, N_end, g_end = float(sol0.y[0, -1]), float(sol0.y[1, -1]), float(sol0.t[-1])
r_asym = a1_Ta * a2_Ta / (2.0 * nu_r_Ta) * g_end
N_asym = a1_Ta**2 * a2_Ta / (4.0 * nu_r_Ta) * g_end**2
phi_asym = a1_Ta * nu_r_Ta / (2.0 * a2_Ta) * g_end
phi_end = (N_end**2) / (r_end**3)
assert abs(r_end / r_asym - 1.0) < 0.02 and abs(N_end / N_asym - 1.0) < 0.03 and abs(phi_end / phi_asym - 1.0) < 0.01
print(f"Case 3A (nu_N=0, sticky locked, gam={g_end:.0f}): rho/rho_asym={r_end/r_asym:.5f}, N/N_asym={N_end/N_asym:.5f}, phi/phi_asym={phi_end/phi_asym:.5f}")

rho_ss = a1_Ta * a2_Ta / (nu_N_Ta * nu_r_Ta)
N_ss = a1_Ta**2 * a2_Ta / (nu_N_Ta**2 * nu_r_Ta)
max_err_ss = 0.0
lyap_ok = True
for r0, N0 in [(1e-3 * rho_ss, 1e-4 * N_ss), (1e3 * rho_ss, 1e-2 * N_ss), (1e-2 * rho_ss, 1e3 * N_ss), (1e2 * rho_ss, 1e4 * N_ss)]:
    sol1 = solve_ivp(ode_sticky, [0.0, 5.0], [r0, N0], args=(nu_N_Ta,), t_eval=np.linspace(0.0, 5.0, 500), rtol=1e-11, atol=1e-14)
    X = np.log(sol1.y[0] / rho_ss)
    Y = np.log(sol1.y[1] / N_ss)
    W = np.maximum(np.abs(X), (2.0 / 3.0) * np.abs(Y))
    if np.any(np.diff(W) > 1e-10):
        lyap_ok = False
    max_err_ss = max(max_err_ss, abs(sol1.y[0, -1] - rho_ss) / rho_ss, abs(sol1.y[1, -1] - N_ss) / N_ss)
assert lyap_ok and max_err_ss < 1e-6
print(f"Case 3B (nu_N={nu_N_Ta:.1f}, unzipping enabled): global Lyapunov W strictly monotone={lyap_ok}, max rel err across 4 extreme ICs={max_err_ss:.3e}")

dt_all = np.diff(TIME, axis=1)


def terms_N_quad(r, k_arr, g):
    r = np.maximum(r, 1e6)
    k_arr = np.maximum(k_arr, 1e4)
    g = np.maximum(g, 0.0)
    gi, gj = g[:, :, None], g[:, None, :]
    H = 2.0 * gi * gj / (gi + gj + 1e-12)
    r_copl = r @ M_CLS[1].T
    r_HL = r @ (M_CLS[2] + M_CLS[3]).T
    r_gliss = r @ M_CLS[4].T
    r_coll = r @ M_CLS[5].T
    g_copl = g @ M_CLS[1].T
    g_HL = g @ (M_CLS[2] + M_CLS[3]).T
    g_gliss = g @ M_CLS[4].T
    g_coll = g @ M_CLS[5].T
    H_gl_r = np.einsum("ij,bij,bj->bi", M_CLS[4], H, r) / (B_MAG * r)
    H_co_r = np.einsum("ij,bij,bj->bi", M_CLS[5], H, r) / (B_MAG * r)
    return np.stack([
        (g / B_MAG),
        (g / B_MAG) * (r_copl / r),
        (g / B_MAG) * (r_HL / r),
        (g / B_MAG) * (r_gliss / r),
        (g / B_MAG) * (r_coll / r),
        (g / B_MAG) * (k_arr**2 / r),
        g_copl / B_MAG,
        g_HL / B_MAG,
        g_gliss / B_MAG,
        g_coll / B_MAG,
        H_gl_r,
        H_co_r,
        (g_copl + g_HL + g_gliss + g_coll) * k_arr,
    ], axis=-1)


PhiN = np.array([terms_N_quad(RHO[:, w], KAPPA[:, w], GDOT[:, w]) for w in range(9)]).transpose(1, 0, 2, 3)
IntN = np.cumsum(0.5 * (PhiN[:, :-1] + PhiN[:, 1:]) * dt_all[:, :, None, None], axis=1)
dlnr = np.diff(np.log(RHO), axis=1)
k_mid_w = 0.5 * (KAPPA[:, :-1] + KAPPA[:, 1:])
Y_N_over_r = (KAPPA[:, 1:] - KAPPA[:, 0:1]) + np.cumsum(k_mid_w * dlnr, axis=1)
pN_ls, _, _, _ = np.linalg.lstsq(IntN.reshape(-1, 13), Y_N_over_r.reshape(-1), rcond=None)
c_unz_est = float(-pN_ls[5])
a_emergent = (alpha_pub**2) * pN_ls[1:5] / c_unz_est
assert c_unz_est > 0.01 and (a_emergent[0] < a_emergent[1] < a_emergent[2] < a_emergent[3])
print(f"Case 3C (Quadratic link-sweep unzipping, ZERO stress fit): c_unz={c_unz_est:.4f} > 0")
print(f"  Emergent a'_c = alpha^2*p_c/c_unz [copl, HL, gliss, coll] = {np.round(a_emergent, 3)} (strictly ordered!)")


# ==============================================================================
# MODULE 5: ORIENTATION-INDEPENDENT AA-JNM-10 MODEL vs PUBLISHED BASELINES
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 5: AA-JNM-10 (10 UNIVERSAL PARAMS) vs BASELINES ON 120 PARADIS SIMS")
print("=" * 78)

A_PUB_VALS = [0.300, 0.152, 0.083, 0.326, 0.661, 0.578]
A_PUB = np.zeros((12, 12))
for c in range(6):
    A_PUB[CLS == c] = A_PUB_VALS[c]
S0_PUB = 1.39e6
FP_PUB = (A_PUB, v0_pub, S0_PUB, tau0_pub)


def solve_flow_batch(r_mat, S_mat, sig_init, fp):
    A_m, v0_, s0_, tau0_ = fp
    r_pos = np.maximum(r_mat, 1e6)
    tau_c = MU * B_MAG * np.sqrt(r_pos @ A_m.T) - tau0_
    sig = sig_init.copy()
    for _ in range(10):
        expo = np.clip((S_mat * sig[:, None] - tau_c) / s0_, -50.0, 50.0)
        gi = r_pos * B_MAG * v0_ * np.exp(expo)
        f = np.sum(S_mat * gi, axis=1) - EDOT
        df = np.sum((S_mat**2) * gi, axis=1) / s0_
        sig -= np.clip(f / np.maximum(df, 1e-30), -5e6, 5e6)
        if np.max(np.abs(f)) < 1e-4:
            break
    expo = np.clip((S_mat * sig[:, None] - tau_c) / s0_, -50.0, 50.0)
    return sig, r_pos * B_MAG * v0_ * np.exp(expo)


sig_ceil = np.zeros_like(SIGMA)
for w in range(9):
    sig_ceil[:, w], _ = solve_flow_batch(RHO[:, w], S_MAT, SIGMA[:, w], FP_PUB)
sm_c, sr_c, hm_c, hr_c, hp_c = metrics_stress_hr(sig_ceil)
hr_ddd_corners = (HRATE_STORED[117] / 1e6, HRATE_STORED[119] / 1e6, HRATE_STORED[118] / 1e6)
print(f"DDD Ground Truth (HRate)                             : [001]={hr_ddd_corners[0]:.1f}, [111]={hr_ddd_corners[1]:.1f}, [011]={hr_ddd_corners[2]:.1f} MPa")
print(f"Baseline 0 (Eq. 6/16 flow-rule ceiling on DDD rho_i) : sig=({sm_c:.3f} MPa, R2={sr_c:.4f}) | HR=({hm_c:.2f} MPa, R2={hr_c:.4f}) | [001]={hp_c[117]:.1f}, [111]={hp_c[119]:.1f}, [011]={hp_c[118]:.1f}")


def terms_akh3(r, g, A_m=A_PUB):
    r = np.maximum(r, 1e6)
    g = np.maximum(g, 0.0)
    sq_ar = np.sqrt(r @ A_m.T)
    r_coll = r @ M_CLS[5].T
    return np.stack([(g / B_MAG) * sq_ar, g * r, g * r_coll], axis=-1)


def terms_10(r, g, A_m=A_PUB):
    r = np.maximum(r, 1e6)
    g = np.maximum(g, 0.0)
    sr = np.sqrt(r)
    sq_ar = np.sqrt(r @ A_m.T)
    gi, gj = g[:, :, None], g[:, None, :]
    H = 2.0 * gi * gj / (gi + gj + 1e-12)
    r_coll = r @ M_CLS[5].T
    aa_gliss = np.einsum("ij,bij,bj->bi", M_CLS[4], H, sr) / B_MAG
    aa_coll = np.einsum("ij,bij,bj->bi", M_CLS[5], H, sr) / B_MAG
    aa_rec_gl = np.einsum("ij,bij->bi", M_CLS[4], H) * r
    aa_rec_co = np.einsum("ij,bij->bi", M_CLS[5], H) * r
    g_coll = g @ M_CLS[5].T
    copl_aa = (2.0 * g[:, IP] * g[:, IPP] / (g[:, IP] + g[:, IPP] + 1e-12)) * sr / B_MAG
    P_gl = (
        2.0 * g[:, JC0] * g[:, JF0] / (g[:, JC0] + g[:, JF0] + 1e-12)
        + 2.0 * g[:, JC1] * g[:, JF1] / (g[:, JC1] + g[:, JF1] + 1e-12)
    )
    gliss_aa = P_gl * sr / B_MAG
    return np.stack([
        (g / B_MAG) * sq_ar,
        g * r,
        g * r_coll,
        aa_gliss,
        aa_coll,
        aa_rec_gl,
        aa_rec_co,
        g_coll * r,
        copl_aa,
        gliss_aa,
    ], axis=-1)


SCALES3 = np.array([1e-2, 1e2, 1e2])
SCALES10 = np.array([1e-2, 1e2, 1e2, 1e-2, 1e-2, 1e2, 1e2, 1e2, 1e-2, 1e-2])


def rollout_model(params, sim_idxs, fp, terms_fn, nsub=4):
    A_m = fp[0]
    S_sub = S_MAT[sim_idxs]
    t_sub = TIME[sim_idxs]
    r_cur = RHO[sim_idxs, 0].copy()
    sig_cur, g_cur = solve_flow_batch(r_cur, S_sub, SIGMA[sim_idxs, 0], fp)
    B = len(sim_idxs)
    r_out = np.zeros((B, 9, 12))
    s_out = np.zeros((B, 9))
    r_out[:, 0] = r_cur
    s_out[:, 0] = sig_cur
    for win in range(8):
        dt_w = (t_sub[:, win + 1] - t_sub[:, win]) / nsub
        for _ in range(nsub):
            dr1 = np.einsum("bik,k->bi", terms_fn(r_cur, g_cur, A_m), params)
            r_mid = np.maximum(r_cur + 0.5 * dt_w[:, None] * dr1, 1e8)
            sig_mid, g_mid = solve_flow_batch(r_mid, S_sub, sig_cur, fp)
            dr2 = np.einsum("bik,k->bi", terms_fn(r_mid, g_mid, A_m), params)
            r_cur = np.maximum(r_cur + dt_w[:, None] * dr2, 1e8)
            sig_cur, g_cur = solve_flow_batch(r_cur, S_sub, sig_mid, fp)
        r_out[:, win + 1] = r_cur
        s_out[:, win + 1] = sig_cur
    return r_out, s_out


def fit_evol_ols(trn_idxs, fp, terms_fn):
    A_m = fp[0]
    dt_tr = np.diff(TIME[trn_idxs], axis=1)
    Phi = np.array([terms_fn(RHO[trn_idxs, w], GDOT[trn_idxs, w], A_m) for w in range(9)]).transpose(1, 0, 2, 3)
    Int = np.cumsum(0.5 * (Phi[:, :-1] + Phi[:, 1:]) * dt_tr[:, :, None, None], axis=1)
    Y = RHO[trn_idxs, 1:] - RHO[trn_idxs, 0:1]
    p0, _, _, _ = np.linalg.lstsq(Int.reshape(-1, Phi.shape[-1]), Y.reshape(-1), rcond=None)
    return p0


def fit_evol(trn_idxs, fp, terms_fn, scales, max_nfev=200):
    p0 = fit_evol_ols(trn_idxs, fp, terms_fn)
    opt = least_squares(
        lambda u: ((rollout_model(u * scales, trn_idxs, fp, terms_fn, nsub=3)[0][:, 1:] - RHO[trn_idxs, 1:]) / RHO0_REF).ravel(),
        p0 / scales, method="trf", max_nfev=max_nfev, xtol=1e-6, ftol=1e-6,
    )
    return opt.x * scales


def fit_flow_pure_stress(trn_idxs):
    S_tr = S_MAT[trn_idxs]
    r_tr = RHO[trn_idxs]
    sig_tr = SIGMA[trn_idxs]
    B = len(trn_idxs) * 9
    S_f = np.repeat(S_tr, 9, axis=0)
    r_f = r_tr.reshape(B, 12)
    sig_f = sig_tr.reshape(B)
    R_cls = np.stack([r_f @ M_CLS[c].T for c in range(6)], axis=-1)

    def res(p):
        a_v, s0_, tau0_ = p[:6], p[6] * 1e6, p[7] * 1e6
        tau_c = MU * B_MAG * np.sqrt(np.maximum(np.tensordot(R_cls, a_v, axes=([-1], [0])), 1e6)) - tau0_
        sg = sig_f.copy()
        for _ in range(8):
            ex = np.clip((S_f * sg[:, None] - tau_c) / s0_, -50.0, 50.0)
            gi = r_f * B_MAG * v0_pub * np.exp(ex)
            f = np.sum(S_f * gi, axis=1) - EDOT
            df = np.sum((S_f**2) * gi, axis=1) / s0_
            sg -= np.clip(f / np.maximum(df, 1e-30), -5e6, 5e6)
        return (sg - sig_f) / 1e6

    p_init = np.array([0.30, 0.15, 0.08, 0.33, 0.66, 0.58, 1.4, 4.3])
    opt = least_squares(res, p_init, bounds=([0.01] * 6 + [0.3, 0.0], [1.5] * 6 + [6.0, 12.0]), max_nfev=80)
    A_m = np.zeros((12, 12))
    for c in range(6):
        A_m[CLS == c] = opt.x[c]
    return (A_m, v0_pub, float(opt.x[6] * 1e6), float(opt.x[7] * 1e6))


def eval_subset(r_out, s_out, sim_idxs):
    loss13 = float(np.sum((r_out - RHO[sim_idxs]) ** 2) / (RHO0_REF**2) / len(sim_idxs))
    st, sp = SIGMA[sim_idxs] / 1e6, s_out / 1e6
    sm = float(np.sqrt(np.mean((sp - st) ** 2)))
    sr = float(1.0 - np.sum((sp - st) ** 2) / np.sum((st - st.mean()) ** 2))
    hp = np.array([np.polyfit(EPS[s] / S_MAT[s, DOM[s]], S_MAT[s, DOM[s]] * s_out[k], 1)[0] / 1e6 for k, s in enumerate(sim_idxs)])
    ht = HRATE_STORED[sim_idxs] / 1e6
    v = ~np.isnan(ht)
    hm = float(np.sqrt(np.mean((hp[v] - ht[v]) ** 2)))
    hr = float(1.0 - np.sum((hp[v] - ht[v]) ** 2) / np.sum((ht[v] - ht[v].mean()) ** 2))
    return loss13, sm, sr, hm, hr, hp


p_akh3_full = fit_evol(all_idx, FP_PUB, terms_akh3, SCALES3)
r_a3_full, s_a3_full = rollout_model(p_akh3_full, all_idx, FP_PUB, terms_akh3)
ea3, sma3, sra3, hma3, hra3, hpa3 = eval_subset(r_a3_full, s_a3_full, all_idx)
print(f"Baseline 1 (Constant 3p Akhondzadeh Eqs. 11-12, in-sample): Loss13={ea3:.4e} | sig=({sma3:.3f} MPa, R2={sra3:.4f}) | HR=({hma3:.2f} MPa, R2={hra3:.4f}) | [001]={hpa3[117]:.1f}, [111]={hpa3[119]:.1f}, [011]={hpa3[118]:.1f}")

r_cv_pub = np.zeros_like(RHO)
s_cv_pub = np.zeros_like(SIGMA)
r_cv_ref = np.zeros_like(RHO)
s_cv_ref = np.zeros_like(SIGMA)
fp_folds = []
for fold in range(5):
    val = perm[fold::5]
    trn = np.setdiff1d(all_idx, val)
    p_f = fit_evol(trn, FP_PUB, terms_10, SCALES10)
    r_cv_pub[val], s_cv_pub[val] = rollout_model(p_f, val, FP_PUB, terms_10)
    fp_f = fit_flow_pure_stress(trn)
    fp_folds.append(fp_f)
    p_ref = fit_evol(trn, fp_f, terms_10, SCALES10)
    r_cv_ref[val], s_cv_ref[val] = rollout_model(p_ref, val, fp_f, terms_10)

e_pub, sm_pub, sr_pub, hm_pub, hr_pub, hp_pub = eval_subset(r_cv_pub, s_cv_pub, all_idx)
e_ref, sm_ref, sr_ref, hm_ref, hr_ref, hp_ref = eval_subset(r_cv_ref, s_cv_ref, all_idx)
# Verify coarse separation {[001],[111]} >> [011] AND explicitly verify near-equality of [001] vs [111] in AA-JNM-10
assert hm_pub < 34.0 and hr_pub > 0.925 and min(hp_pub[117], hp_pub[119]) - hp_pub[118] > 300.0
assert hm_ref < 34.0 and hr_ref > 0.925 and sm_ref < 0.85 and sr_ref > 0.975
assert abs(hp_ref[117] - hp_ref[119]) < 20.0 and (hr_ddd_corners[0] - hr_ddd_corners[1]) > 190.0
print(f"AA-JNM-10 (10p, fixed-form param 5-fold CV, pub flow)   : Loss13={e_pub:.4e} | sig=({sm_pub:.3f} MPa, R2={sr_pub:.4f}) | HR=({hm_pub:.2f} MPa, R2={hr_pub:.4f}) | [001]={hp_pub[117]:.1f}, [111]={hp_pub[119]:.1f}, [011]={hp_pub[118]:.1f}")
print(f"AA-JNM-10 (10p, fixed-form param 5-fold CV, refit flow) : Loss13={e_ref:.4e} | sig=({sm_ref:.3f} MPa, R2={sr_ref:.4f}) | HR=({hm_ref:.2f} MPa, R2={hr_ref:.4f}) | [001]={hp_ref[117]:.1f}, [111]={hp_ref[119]:.1f}, [011]={hp_ref[118]:.1f}")
print(f"  Note: Fixed-form 5-fold CV is out-of-sample ONLY for fitted coefficients (not model-form selection).")
print(f"  Side-by-side [001]/[111]/[011] HR (MPa): DDD=({hr_ddd_corners[0]:.1f}, {hr_ddd_corners[1]:.1f}, {hr_ddd_corners[2]:.1f}) | FlowCeil=({hp_c[117]:.1f}, {hp_c[119]:.1f}, {hp_c[118]:.1f}) | AA-JNM-10 pub=({hp_pub[117]:.1f}, {hp_pub[119]:.1f}, {hp_pub[118]:.1f}) | AA-JNM-10 refit=({hp_ref[117]:.1f}, {hp_ref[119]:.1f}, {hp_ref[118]:.1f})")
print(f"  [001]-[111] splitting: DDD={hr_ddd_corners[0]-hr_ddd_corners[1]:+.1f} MPa vs FlowCeil={hp_c[117]-hp_c[119]:+.1f} MPa vs AA-JNM-10(refit)={hp_ref[117]-hp_ref[119]:+.1f} MPa (active-partner topology does NOT split [001] from [111]!)")

# Per-active-slip multiplication & network refinement diagnostic for [001] vs [111] vs [011]
print("\nDDD [001] vs [111] vs [011] Microscopic Splitting Diagnostic:")
for cname, cidx in [("[001]", 117), ("[111]", 119), ("[011]", 118)]:
    Sd_c = S_MAT[cidx, DOM[cidx]]
    act_c = np.where(np.isclose(S_MAT[cidx], Sd_c, atol=1e-4))[0]
    dt_c = np.diff(TIME[cidx])
    dgam_a = float(np.mean(0.5 * (GDOT[cidx, :-1][:, act_c] + GDOT[cidx, 1:][:, act_c]) * dt_c[:, None], axis=1).sum())
    drho_a = float(RHO[cidx, -1, act_c].mean() - RHO[cidx, 0, act_c].mean())
    phi_a0 = float(((N_LINKS[cidx, 0, act_c] ** 2) / (RHO[cidx, 0, act_c] ** 3)).mean())
    phi_a1 = float(((N_LINKS[cidx, -1, act_c] ** 2) / (RHO[cidx, -1, act_c] ** 3)).mean())
    print(f"  {cname}: M_act={len(act_c)}, S_d={Sd_c:.4f} | drho_act/dgam_act={drho_a/dgam_a:.3e} m^-2 | phi_act: {phi_a0:.2f} -> {phi_a1:.2f}")

# MODULE 5B: Nested 5-Fold CV over a 10-Model O_h-Invariant Candidate Library
# (Model-form selection strictly inside each outer training fold via 4-fold inner CV on microscopic Loss13)
print("\nModule 5B — Nested 5-Fold CV over 10-Model O_h-Invariant Candidate Library (inner 4-fold CV by Loss13):")
ALL_LIB_SCALES = np.array([1e-2, 1e2, 1e2, 1e-2, 1e-2, 1e2, 1e2, 1e2, 1e-2, 1e-2, 1e-2, 1e2, 1e-2, 1e2])


def make_candidate_terms(cols, rate_mode="harm"):
    cols = list(cols)
    scales = ALL_LIB_SCALES[cols]

    def fn(r, g, A_m=A_PUB):
        r = np.maximum(r, 1e6)
        g = np.maximum(g, 0.0)
        sr = np.sqrt(r)
        sq_ar = np.sqrt(r @ A_m.T)
        gi, gj = g[:, :, None], g[:, None, :]
        if rate_mode == "harm":
            E = 2.0 * gi * gj / (gi + gj + 1e-12)
            ep = lambda a, b: 2.0 * a * b / (a + b + 1e-12)
        elif rate_mode == "geom":
            E = np.sqrt(gi * gj)
            ep = lambda a, b: np.sqrt(a * b)
        else:
            E = np.minimum(gi, gj)
            ep = lambda a, b: np.minimum(a, b)
        r_coll = r @ M_CLS[5].T
        g_coll = g @ M_CLS[5].T
        feats = [
            (g / B_MAG) * sq_ar,
            g * r,
            g * r_coll,
            np.einsum("ij,bij,bj->bi", M_CLS[4], E, sr) / B_MAG,
            np.einsum("ij,bij,bj->bi", M_CLS[5], E, sr) / B_MAG,
            np.einsum("ij,bij->bi", M_CLS[4], E) * r,
            np.einsum("ij,bij->bi", M_CLS[5], E) * r,
            g_coll * r,
            ep(g[:, IP], g[:, IPP]) * sr / B_MAG,
            (ep(g[:, JC0], g[:, JF0]) + ep(g[:, JC1], g[:, JF1])) * sr / B_MAG,
            np.einsum("ij,bij,bj->bi", M_CLS[2], E, sr) / B_MAG,
            np.einsum("ij,bij->bi", M_CLS[2], E) * r,
            np.einsum("ij,bij,bj->bi", M_CLS[3], E, sr) / B_MAG,
            np.einsum("ij,bij->bi", M_CLS[3], E) * r,
        ]
        return np.stack([feats[c] for c in cols], axis=-1)

    return fn, scales


CAND_LIBRARY = [
    ("M0_Akh3p(3p)",        [0, 1, 2],                                     "harm"),
    ("M1_CoreSF(5p)",       [0, 1, 2, 8, 9],                               "harm"),
    ("M2_AAmul(6p)",        [0, 1, 2, 3, 4, 9],                            "harm"),
    ("M3_AA8(8p)",          [0, 1, 2, 3, 4, 5, 6, 9],                      "harm"),
    ("M4_AA9_nofc(9p)",     [0, 1, 2, 3, 4, 5, 6, 8, 9],                   "harm"),
    ("M5_AA-JNM-10(10p)",   [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],                "harm"),
    ("M6_AA10_geom(10p)",   [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],                "geom"),
    ("M7_AA10_min(10p)",    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],                "min"),
    ("M8_AA12_Hirth(12p)",  [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],        "harm"),
    ("M9_AA14_HiLo(14p)",   [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13], "harm"),
]
CAND_TFNS = [make_candidate_terms(cols, rm) for _, cols, rm in CAND_LIBRARY]

r_n10_pub, s_n10_pub = np.zeros_like(RHO), np.zeros_like(SIGMA)
r_n10_ref, s_n10_ref = np.zeros_like(RHO), np.zeros_like(SIGMA)
r_n8_pub, s_n8_pub = np.zeros_like(RHO), np.zeros_like(SIGMA)
r_n8_ref, s_n8_ref = np.zeros_like(RHO), np.zeros_like(SIGMA)

for fold in range(5):
    val = perm[fold::5]
    trn = np.setdiff1d(all_idx, val)
    fp_f = fp_folds[fold]
    inner_perm = np.random.default_rng(100 + fold).permutation(trn)
    fp_in_list = [
        fit_flow_pure_stress(np.setdiff1d(trn, inner_perm[infold::4]))
        for infold in range(4)
    ]
    in_loss_pub = []
    in_loss_ref = []
    for tfn, _ in CAND_TFNS:
        lp, lr = 0.0, 0.0
        for infold in range(4):
            ival = inner_perm[infold::4]
            itrn = np.setdiff1d(trn, ival)
            p_ip = fit_evol_ols(itrn, FP_PUB, tfn)
            ro_p, _ = rollout_model(p_ip, ival, FP_PUB, tfn, nsub=3)
            lp += float(np.sum((ro_p - RHO[ival]) ** 2) / (RHO0_REF**2))
            fp_in = fp_in_list[infold]
            p_ir = fit_evol_ols(itrn, fp_in, tfn)
            ro_r, _ = rollout_model(p_ir, ival, fp_in, tfn, nsub=3)
            lr += float(np.sum((ro_r - RHO[ival]) ** 2) / (RHO0_REF**2))
        in_loss_pub.append(lp / len(trn))
        in_loss_ref.append(lr / len(trn))
    i10_p, i10_r = int(np.argmin(in_loss_pub)), int(np.argmin(in_loss_ref))
    i8_p, i8_r = int(np.argmin(in_loss_pub[:8])), int(np.argmin(in_loss_ref[:8]))
    print(f"  Outer fold {fold}: full-10(pub={CAND_LIBRARY[i10_p][0]}, ref={CAND_LIBRARY[i10_r][0]}) | <=10p(pub={CAND_LIBRARY[i8_p][0]}, ref={CAND_LIBRARY[i8_r][0]})")

    cache_p = {5: (r_cv_pub[val], s_cv_pub[val])}
    cache_r = {5: (r_cv_ref[val], s_cv_ref[val])}
    for ci in {i10_p, i8_p}:
        if ci not in cache_p:
            tfn, sc = CAND_TFNS[ci]
            pf = fit_evol(trn, FP_PUB, tfn, sc)
            cache_p[ci] = rollout_model(pf, val, FP_PUB, tfn)
    for ci in {i10_r, i8_r}:
        if ci not in cache_r:
            tfn, sc = CAND_TFNS[ci]
            pf = fit_evol(trn, fp_f, tfn, sc)
            cache_r[ci] = rollout_model(pf, val, fp_f, tfn)
    r_n10_pub[val], s_n10_pub[val] = cache_p[i10_p]
    r_n8_pub[val], s_n8_pub[val] = cache_p[i8_p]
    r_n10_ref[val], s_n10_ref[val] = cache_r[i10_r]
    r_n8_ref[val], s_n8_ref[val] = cache_r[i8_r]

en10p, smn10p, srn10p, hmn10p, hrn10p, hpn10p = eval_subset(r_n10_pub, s_n10_pub, all_idx)
en10r, smn10r, srn10r, hmn10r, hrn10r, hpn10r = eval_subset(r_n10_ref, s_n10_ref, all_idx)
en8p, smn8p, srn8p, hmn8p, hrn8p, hpn8p = eval_subset(r_n8_pub, s_n8_pub, all_idx)
en8r, smn8r, srn8r, hmn8r, hrn8r, hpn8r = eval_subset(r_n8_ref, s_n8_ref, all_idx)
assert hmn10p < 35.0 and hmn10r < 35.0 and hmn8p < 34.0 and hmn8r < 38.5
print(f"  Nested CV full-10 lib (3-14p, pub flow) : Loss13={en10p:.4e} | sig=({smn10p:.3f} MPa, R2={srn10p:.4f}) | HR=({hmn10p:.2f} MPa, R2={hrn10p:.4f}) | [001]={hpn10p[117]:.1f}, [111]={hpn10p[119]:.1f}, [011]={hpn10p[118]:.1f}")
print(f"  Nested CV full-10 lib (3-14p, ref flow) : Loss13={en10r:.4e} | sig=({smn10r:.3f} MPa, R2={srn10r:.4f}) | HR=({hmn10r:.2f} MPa, R2={hrn10r:.4f}) | [001]={hpn10r[117]:.1f}, [111]={hpn10r[119]:.1f}, [011]={hpn10r[118]:.1f}")
print(f"  Nested CV <=10p lib   (3-10p, pub flow) : Loss13={en8p:.4e} | sig=({smn8p:.3f} MPa, R2={srn8p:.4f}) | HR=({hmn8p:.2f} MPa, R2={hrn8p:.4f}) | [001]={hpn8p[117]:.1f}, [111]={hpn8p[119]:.1f}, [011]={hpn8p[118]:.1f}")
print(f"  Nested CV <=10p lib   (3-10p, ref flow) : Loss13={en8r:.4e} | sig=({smn8r:.3f} MPa, R2={srn8r:.4f}) | HR=({hmn8r:.2f} MPa, R2={hrn8r:.4f}) | [001]={hpn8r[117]:.1f}, [111]={hpn8r[119]:.1f}, [011]={hpn8r[118]:.1f}")

print("\nAA-JNM-10 Strict Stereographic-Triangle Region Holdouts:")
for label, cvec, deg_cut in [
    ("[001] corner (<15 deg)", np.array([0.0, 0.0, 1.0]), 15.0),
    ("[111] corner (<15 deg)", np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0), 15.0),
    ("[011] corner (<15 deg)", np.array([0.0, 1.0, 1.0]) / math.sqrt(2.0), 15.0),
    ("[123] center (<12 deg)", np.array([1.0, 2.0, 3.0]) / math.sqrt(14.0), 12.0),
]:
    ang = np.degrees(np.arccos(np.clip(np.abs(EDOTDIR @ cvec), 0.0, 1.0)))
    val = np.where(ang <= deg_cut)[0]
    trn = np.setdiff1d(all_idx, val)
    pf = fit_evol(trn, FP_PUB, terms_10, SCALES10)
    rv, sv = rollout_model(pf, val, FP_PUB, terms_10)
    ev, smv, srv, hmv, hrv, hpv = eval_subset(rv, sv, val)
    assert hmv < 55.0
    print(f"  Holdout {label:22s} (n_val={len(val):2d}): Loss13={ev:.4e}, sig=({smv:.3f} MPa, R2={srv:.4f}), HR RMSE={hmv:.2f} MPa (mean DDD={np.nanmean(HRATE_STORED[val])/1e6:.1f} vs pred={np.mean(hpv):.1f})")

sel = [117]
for _ in range(15):
    dists = np.min([np.linalg.norm(EDOTDIR - EDOTDIR[j], axis=1) for j in sel], axis=0)
    dists[sel] = -1.0
    sel.append(int(np.argmax(dists)))
sel = np.array(sorted(sel))
unseen = np.setdiff1d(all_idx, sel)
fp_sp = fit_flow_pure_stress(sel)
p_sp = fit_evol(sel, fp_sp, terms_10, SCALES10)
ru, su = rollout_model(p_sp, unseen, fp_sp, terms_10)
eu, smu, sru, hmu, hru, _ = eval_subset(ru, su, unseen)
assert smu < 0.85 and hmu < 35.0 and hru > 0.915
print("\nAA-JNM-10 Sparse 16-Orientation -> 104 Unseen Orientations (fixed-form param split; refitted flow + evol):")
print(f"  Loss13={eu:.4e} | sig=({smu:.3f} MPa, R2={sru:.4f}) | HR=({hmu:.2f} MPa, R2={hru:.4f})")

p10_full = fit_evol(all_idx, FP_PUB, terms_10, SCALES10)
r10_in, s10_in = rollout_model(p10_full, all_idx, FP_PUB, terms_10)
ein, smin, srin, hmin, hrin, hpin = eval_subset(r10_in, s10_in, all_idx)
print(f"AA-JNM-10 Full-fit (120 sims, in-sample): Loss13={ein:.4e} | sig=({smin:.3f} MPa, R2={srin:.4f}) | HR=({hmin:.2f} MPa, R2={hrin:.4f}) | [001]={hpin[117]:.1f}, [111]={hpin[119]:.1f}, [011]={hpin[118]:.1f}")
NAMES10 = ["c_KM", "c_rec", "c_colsw", "c_aa_gl", "c_aa_co", "c_ar_gl", "c_ar_co", "c_fc_co", "c_cp_aa", "c_gl_aa"]
for nm, val in zip(NAMES10, p10_full):
    print(f"    {nm:8s} = {val:+.6e}")


# ==============================================================================
# MODULE 6: CROSS-PAPER EARLY-STRAIN & MULTIAXIAL YIELD-ONSET TRANSFER ON
#           JIAN ET AL. (arXiv:2310.18539) — FULL FIT & CORNER-EXCLUDED HOLDOUT
# Note: Pre-straining in Jian et al. is monotonic [100] & [110] tension,
#       cubic-symmetry-equivalent to [001] & [011] in the 120-sim database.
#       This tests early-strain (0-0.22%) evolution and 0.022%-offset multiaxial
#       reloading yield onset, NOT sustained non-proportional plastic hardening.
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 6: CROSS-PAPER EARLY-STRAIN & YIELD-ONSET TEST (arXiv:2310.18539)")
print("=" * 78)

RHO_C0 = np.array([0.6945, 0.8599, 0.8882, 0.7711, 0.6238, 0.8691, 0.8838, 0.7518, 0.8541, 0.7214, 0.7460, 0.6779]) * 1e11
RHO_100_C1 = np.array([0.6354, 0.8833, 1.0106, 0.5372, 0.8580, 1.2066, 0.8195, 0.8251, 0.7792, 0.5979, 0.7744, 0.6584]) * 1e11
RHO_100_C2 = np.array([1.0221, 1.4480, 1.7339, 1.0167, 1.3295, 1.9012, 1.0448, 1.2895, 1.1405, 0.8278, 1.4479, 0.9163]) * 1e11
RHO_110_C1 = np.array([0.5536, 0.6544, 0.7212, 1.0985, 1.0217, 0.8092, 1.5671, 0.9866, 0.5988, 0.5783, 0.5217, 0.5183]) * 1e11
RHO_110_C2 = np.array([0.4540, 0.5682, 0.5563, 1.4954, 1.3904, 1.1442, 2.4345, 1.6820, 0.9298, 0.4366, 0.3388, 0.4730]) * 1e11

ys_data = np.load(str(NPZ_PATH))
U_SPHERE = ys_data["u_sphere"]
KEY_DIRS = ys_data["key_dirs"]
ddd_100_c1, ddd_100_c2 = ys_data["ys_1100"], ys_data["ys_2100"]
ddd_110_c1, ddd_110_c2 = ys_data["ys_1110"], ys_data["ys_2110"]
ddd_c0 = ys_data["ys_0"]


def sim_uniaxial_ep(r0, loading_dir, eps_targets, terms_fn, params, fp=FP_PUB):
    A_m, v0_, s0_, tau0_ = fp
    u_dir = np.asarray(loading_dir, dtype=float)
    u_dir /= np.linalg.norm(u_dir)
    S_vec = np.abs(np.einsum("a,jab,b->j", u_dir, P_TENS, u_dir))
    r = r0.copy()
    sig = 0.0
    eps_tot = 0.0
    dt = 1e-9
    out = {}
    for _ in range(int(max(eps_targets) / (EDOT * dt)) + 5):
        r_pos = np.maximum(r, 1e6)
        tau_c = MU * B_MAG * np.sqrt(r_pos @ A_m.T) - tau0_
        g = r_pos * B_MAG * v0_ * np.exp(np.clip((S_vec * sig - tau_c) / s0_, -50.0, 50.0))
        dsig = E_ISO * (EDOT - float(np.sum(S_vec * g)))
        dr = np.einsum("bik,k->bi", terms_fn(r[None, :], g[None, :], A_m), params)[0]
        r_m = np.maximum(r + 0.5 * dt * dr, 1e8)
        sig_m = max(0.0, sig + 0.5 * dt * dsig)
        tau_cm = MU * B_MAG * np.sqrt(r_m @ A_m.T) - tau0_
        gm = r_m * B_MAG * v0_ * np.exp(np.clip((S_vec * sig_m - tau_cm) / s0_, -50.0, 50.0))
        drm = np.einsum("bik,k->bi", terms_fn(r_m[None, :], gm[None, :], A_m), params)[0]
        r = np.maximum(r + dt * drm, 1e8)
        sig = max(0.0, sig + dt * E_ISO * (EDOT - float(np.sum(S_vec * gm))))
        eps_tot += dt * EDOT
        for et in eps_targets:
            if et not in out and eps_tot >= et:
                out[et] = r.copy()
    return out


def sim_postyield_c1_to_c2(r_init, loading_dir, deps, terms_fn, params, fp=FP_PUB):
    A_m = fp[0]
    u_dir = np.asarray(loading_dir, dtype=float)
    u_dir /= np.linalg.norm(u_dir)
    Sv = np.abs(np.einsum("a,jab,b->j", u_dir, P_TENS, u_dir))
    r = r_init.copy()
    sig_a, g_a = solve_flow_batch(r[None, :], Sv[None, :], np.array([20e6]), fp)
    sig, g = float(sig_a[0]), g_a[0]
    dt = deps / EDOT / 200.0
    for _ in range(200):
        dr1 = np.einsum("bik,k->bi", terms_fn(r[None, :], g[None, :], A_m), params)[0]
        rm = np.maximum(r + 0.5 * dt * dr1, 1e8)
        sigm, gm = solve_flow_batch(rm[None, :], Sv[None, :], np.array([sig]), fp)
        dr2 = np.einsum("bik,k->bi", terms_fn(rm[None, :], gm, A_m), params)[0]
        r = np.maximum(r + dt * dr2, 1e8)
        sig_a, g_a = solve_flow_batch(r[None, :], Sv[None, :], sigm, fp)
        sig, g = float(sig_a[0]), g_a[0]
    return r


def predict_ys_ramp(rho_in, u_dirs, fp=FP_PUB):
    """Closed-form constant-stress-rate (10^13 Pa/s) 0.022% offset plane-stress yield magnitude [MPa]."""
    A_m, v0_, s0_, tau0_ = fp
    S_ps = np.abs(u_dirs @ M_PS.T)
    M = len(u_dirs)
    tau_c = MU * B_MAG * np.sqrt(np.maximum(rho_in, 1e6) @ A_m.T) - tau0_
    act = (S_ps > 1e-8).astype(float)
    sig = np.full(M, 20e6)
    pref = B_MAG * v0_ * s0_ / 1e13
    for _ in range(25):
        e1 = np.exp(np.clip((S_ps * sig[:, None] - tau_c[None, :]) / s0_, -80.0, 80.0))
        e0 = np.exp(np.clip(-tau_c[None, :] / s0_, -80.0, 80.0))
        val = pref * np.sum(act * rho_in[None, :] * (e1 - e0), axis=1) - 0.00022
        dval = (B_MAG * v0_ / 1e13) * np.sum(act * S_ps * rho_in[None, :] * e1, axis=1)
        sig = np.maximum(1e5, sig - np.clip(val / np.maximum(dval, 1e-30), -5e6, 5e6))
        if np.max(np.abs(val)) < 1e-10:
            break
    return sig / 1e6


# Part 6A & 6B: Full-fit AA-JNM-10 (note: [001] & [011] are in calibration DB)
r100_c2_aa = sim_postyield_c1_to_c2(RHO_100_C1, [1, 0, 0], 0.0015, terms_10, p10_full)
r110_c2_aa = sim_postyield_c1_to_c2(RHO_110_C1, [1, 1, 0], 0.0015, terms_10, p10_full)
r100_c2_a3 = sim_postyield_c1_to_c2(RHO_100_C1, [1, 0, 0], 0.0015, terms_akh3, p_akh3_full)

ys_100_c1 = predict_ys_ramp(RHO_100_C1, U_SPHERE)
ys_110_c1 = predict_ys_ramp(RHO_110_C1, U_SPHERE)
ys_100_c2_aa = predict_ys_ramp(r100_c2_aa, U_SPHERE)
ys_110_c2_aa = predict_ys_ramp(r110_c2_aa, U_SPHERE)
ys_100_c2_a3 = predict_ys_ramp(r100_c2_a3, U_SPHERE)

r2_rho_100 = float(1.0 - np.sum((r100_c2_aa - RHO_100_C2) ** 2) / np.sum((RHO_100_C2 - RHO_100_C2.mean()) ** 2))
r2_rho_110 = float(1.0 - np.sum((r110_c2_aa - RHO_110_C2) ** 2) / np.sum((RHO_110_C2 - RHO_110_C2.mean()) ** 2))
rmse_ys100_aa = float(np.sqrt(np.mean((ys_100_c2_aa - ddd_100_c2) ** 2)))
rmse_ys100_a3 = float(np.sqrt(np.mean((ys_100_c2_a3 - ddd_100_c2) ** 2)))
rmse_ys110_aa = float(np.sqrt(np.mean((ys_110_c2_aa - ddd_110_c2) ** 2)))
R100_ddd, R100_aa = ddd_100_c2 / ddd_100_c1, ys_100_c2_aa / ys_100_c1
R110_ddd, R110_aa = ddd_110_c2 / ddd_110_c1, ys_110_c2_aa / ys_110_c1
corr_R110 = float(np.corrcoef(R110_aa, R110_ddd)[0, 1])

assert r2_rho_100 > 0.65 and r2_rho_110 > 0.85
assert rmse_ys100_aa < rmse_ys100_a3 and corr_R110 > 0.93

print("Part 6A (Post-yield Config-1 0.07% -> Config-2 0.22%, full-fit AA-JNM-10):")
print(f"  [100] C2 12-sys rho: RMSE={np.sqrt(np.mean((r100_c2_aa-RHO_100_C2)**2))/1e11:.3f}e11 (R2={r2_rho_100:.3f}) | 3D YS RMSE={rmse_ys100_aa:.2f} MPa (R2={1-np.sum((ys_100_c2_aa-ddd_100_c2)**2)/np.sum((ddd_100_c2-ddd_100_c2.mean())**2):.4f}) vs Akh3p RMSE={rmse_ys100_a3:.2f} MPa")
print(f"  [110] C2 12-sys rho: RMSE={np.sqrt(np.mean((r110_c2_aa-RHO_110_C2)**2))/1e11:.3f}e11 (R2={r2_rho_110:.3f}) | 3D YS RMSE={rmse_ys110_aa:.2f} MPa (R2={1-np.sum((ys_110_c2_aa-ddd_110_c2)**2)/np.sum((ddd_110_c2-ddd_110_c2.mean())**2):.4f})")
print(f"  [100] C2/C1 ratio (isotropic): DDD {R100_ddd.mean():.3f} +/- {R100_ddd.std():.3f} vs AA-JNM-10 {R100_aa.mean():.3f} +/- {R100_aa.std():.3f} (RMSE={np.sqrt(np.mean((R100_aa-R100_ddd)**2)):.4f})")
print(f"  [110] C2/C1 ratio (latent)   : DDD {R110_ddd.mean():.3f} +/- {R110_ddd.std():.3f} vs AA-JNM-10 {R110_aa.mean():.3f} +/- {R110_aa.std():.3f} (RMSE={np.sqrt(np.mean((R110_aa-R110_ddd)**2)):.4f}, r={corr_R110:.4f})")

ep_100_aa = sim_uniaxial_ep(RHO_C0, [1, 0, 0], [0.0007, 0.0022], terms_10, p10_full)
ep_110_aa = sim_uniaxial_ep(RHO_C0, [1, 1, 0], [0.0007, 0.0022], terms_10, p10_full)
ep_100_a3 = sim_uniaxial_ep(RHO_C0, [1, 0, 0], [0.0007, 0.0022], terms_akh3, p_akh3_full)
ep_110_a3 = sim_uniaxial_ep(RHO_C0, [1, 1, 0], [0.0007, 0.0022], terms_akh3, p_akh3_full)

ys_c0_pred = predict_ys_ramp(RHO_C0, U_SPHERE)
ys_100_c2_ep_aa = predict_ys_ramp(ep_100_aa[0.0022], U_SPHERE)
ys_100_c2_ep_a3 = predict_ys_ramp(ep_100_a3[0.0022], U_SPHERE)
ys_110_c2_ep_aa = predict_ys_ramp(ep_110_aa[0.0022], U_SPHERE)

rmse_c2_ep_aa = float(np.sqrt(np.mean((ys_100_c2_ep_aa - ddd_100_c2) ** 2)))
r2_c2_ep_aa = float(1.0 - np.sum((ys_100_c2_ep_aa - ddd_100_c2) ** 2) / np.sum((ddd_100_c2 - ddd_100_c2.mean()) ** 2))
rmse_c2_ep_a3 = float(np.sqrt(np.mean((ys_100_c2_ep_a3 - ddd_100_c2) ** 2)))
r2_c2_ep_a3 = float(1.0 - np.sum((ys_100_c2_ep_a3 - ddd_100_c2) ** 2) / np.sum((ddd_100_c2 - ddd_100_c2.mean()) ** 2))
corr_c2c0_110 = float(np.corrcoef(ys_110_c2_ep_aa / ys_c0_pred, ddd_110_c2 / ddd_c0)[0, 1])

sf_ddd = float(RHO_110_C2[[5, 8]].mean() / 1e11)
sf_aa = float(ep_110_aa[0.0022][[5, 8]].mean() / 1e11)
sf_a3 = float(ep_110_a3[0.0022][[5, 8]].mean() / 1e11)

k_c0_ddd, k_110_c2_ddd = ys_data["key_0"], ys_data["key_2110"]
k_c0_aa = predict_ys_ramp(RHO_C0, KEY_DIRS)
k_110_c2_aa = predict_ys_ramp(ep_110_aa[0.0022], KEY_DIRS)
lat_ddd = float((k_110_c2_ddd[3] / k_c0_ddd[3]) / (k_110_c2_ddd[2] / k_c0_ddd[2]))
lat_aa = float((k_110_c2_aa[3] / k_c0_aa[3]) / (k_110_c2_aa[2] / k_c0_aa[2]))

assert rmse_c2_ep_aa < 1.1 and r2_c2_ep_aa > 0.93 and rmse_c2_ep_aa < 0.4 * rmse_c2_ep_a3
assert abs(sf_aa - sf_ddd) / sf_ddd < 0.06 and corr_c2c0_110 > 0.96 and lat_aa > 1.18

print("\nPart 6B (Elastoplastic Config-0 0% -> Config-2 0.22%, full-fit AA-JNM-10):")
print(f"  Config-0 unstrained long-link offset: mean pred={ys_c0_pred.mean():.2f} MPa vs DDD={ddd_c0.mean():.2f} MPa (shape r={np.corrcoef(ys_c0_pred, ddd_c0)[0,1]:.4f})")
print(f"  [100] C2 3D YS (500 dirs): AA-JNM-10 RMSE={rmse_c2_ep_aa:.2f} MPa (R2={r2_c2_ep_aa:.4f}, mean={ys_100_c2_ep_aa.mean():.2f} vs DDD {ddd_100_c2.mean():.2f}) vs Akh3p RMSE={rmse_c2_ep_a3:.2f} MPa (R2={r2_c2_ep_a3:.4f})")
print(f"  [110] C2 slip-free B5,C5 (1e11 m^-2): DDD={sf_ddd:.3f} | AA-JNM-10={sf_aa:.3f} | Akh3p={sf_a3:.3f} (zero slip-free growth)")
print(f"  [110] C2/C0 directional hardening correlation across 500 3D stress dirs: r={corr_c2c0_110:.4f}")
print(f"  [110]->[-110] latent anisotropy ratio R([-110])/R([110]): DDD={lat_ddd:.3f} | AA-JNM-10={lat_aa:.3f}")

# Part 6C (NEW): Strict symmetry-excluded holdout — exclude ALL 52 orientations within 15 deg of [001] OR [011]!
ang001 = np.degrees(np.arccos(np.clip(np.abs(EDOTDIR @ np.array([0.0, 0.0, 1.0])), 0.0, 1.0)))
ang011 = np.degrees(np.arccos(np.clip(np.abs(EDOTDIR @ (np.array([0.0, 1.0, 1.0]) / math.sqrt(2.0))), 0.0, 1.0)))
trn_no_corners = np.where((ang001 > 15.0) & (ang011 > 15.0))[0]
assert len(trn_no_corners) == 68 and (117 not in trn_no_corners) and (118 not in trn_no_corners)

p_ex_pub = fit_evol(trn_no_corners, FP_PUB, terms_10, SCALES10)
fp_ex_zl = fit_flow_pure_stress(trn_no_corners)
p_ex_zl = fit_evol(trn_no_corners, fp_ex_zl, terms_10, SCALES10)

print(f"\nPart 6C (Strict [001]+[011] <15 deg corner-excluded holdout: {len(trn_no_corners)}/120 training orientations):")
for lbl_ex, p_ex, fp_ex in [("Published Eq. 6/16 flow + corner-excluded AA-JNM-10 (fixed form)", p_ex_pub, FP_PUB),
                             ("Corner-excluded refitted flow + AA-JNM-10 (fixed form)", p_ex_zl, fp_ex_zl)]:
    r100_py = sim_postyield_c1_to_c2(RHO_100_C1, [1, 0, 0], 0.0015, terms_10, p_ex, fp_ex)
    r110_py = sim_postyield_c1_to_c2(RHO_110_C1, [1, 1, 0], 0.0015, terms_10, p_ex, fp_ex)
    r100_ep = sim_uniaxial_ep(RHO_C0, [1, 0, 0], [0.0022], terms_10, p_ex, fp_ex)[0.0022]
    r110_ep = sim_uniaxial_ep(RHO_C0, [1, 1, 0], [0.0022], terms_10, p_ex, fp_ex)[0.0022]
    ys100_py = predict_ys_ramp(r100_py, U_SPHERE, fp_ex)
    ys110_py = predict_ys_ramp(r110_py, U_SPHERE, fp_ex)
    ys100_ep = predict_ys_ramp(r100_ep, U_SPHERE, fp_ex)
    ys110_ep = predict_ys_ramp(r110_ep, U_SPHERE, fp_ex)
    ys_c0_e = predict_ys_ramp(RHO_C0, U_SPHERE, fp_ex)
    ys110_c1_e = predict_ys_ramp(RHO_110_C1, U_SPHERE, fp_ex)
    r2_r100_e = float(1.0 - np.sum((r100_py - RHO_100_C2) ** 2) / np.sum((RHO_100_C2 - RHO_100_C2.mean()) ** 2))
    r2_r110_e = float(1.0 - np.sum((r110_py - RHO_110_C2) ** 2) / np.sum((RHO_110_C2 - RHO_110_C2.mean()) ** 2))
    rm100_py_e = float(np.sqrt(np.mean((ys100_py - ddd_100_c2) ** 2)))
    rm110_py_e = float(np.sqrt(np.mean((ys110_py - ddd_110_c2) ** 2)))
    rm100_ep_e = float(np.sqrt(np.mean((ys100_ep - ddd_100_c2) ** 2)))
    r2_100_ep_e = float(1.0 - np.sum((ys100_ep - ddd_100_c2) ** 2) / np.sum((ddd_100_c2 - ddd_100_c2.mean()) ** 2))
    corr110_py_e = float(np.corrcoef(ys110_py / ys110_c1_e, ddd_110_c2 / ddd_110_c1)[0, 1])
    corr110_ep_e = float(np.corrcoef(ys110_ep / ys_c0_e, ddd_110_c2 / ddd_c0)[0, 1])
    sf_e = float(r110_ep[[5, 8]].mean() / 1e11)
    if fp_ex is FP_PUB:
        assert rm100_ep_e < 2.0 and r2_100_ep_e > 0.80 and corr110_ep_e > 0.94 and abs(sf_e - sf_ddd) / sf_ddd < 0.06
    print(f"  [{lbl_ex}]")
    print(f"    C1->C2 [100]: rho RMSE={np.sqrt(np.mean((r100_py-RHO_100_C2)**2))/1e11:.3f}e11 (R2={r2_r100_e:.3f}) | 3D YS RMSE={rm100_py_e:.2f} MPa")
    print(f"    C1->C2 [110]: rho RMSE={np.sqrt(np.mean((r110_py-RHO_110_C2)**2))/1e11:.3f}e11 (R2={r2_r110_e:.3f}) | 3D YS RMSE={rm110_py_e:.2f} MPa, C2/C1 r={corr110_py_e:.4f}")
    print(f"    C0->C2 [100]: 3D YS RMSE={rm100_ep_e:.2f} MPa (R2={r2_100_ep_e:.4f}, mean={ys100_ep.mean():.2f} vs DDD {ddd_100_c2.mean():.2f})")
    print(f"    C0->C2 [110]: slip-free B5,C5={sf_e:.3f}e11 (DDD {sf_ddd:.3f}e11) | C2/C0 r={corr110_ep_e:.4f}")

elapsed = time.time() - T_START
assert elapsed < 300.0
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f}s (< 300s limit).")
print("=" * 78)
