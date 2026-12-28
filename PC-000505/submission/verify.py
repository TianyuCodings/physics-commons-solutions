#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000505 (PC-505):
"Predicting crystalline work hardening from collective dislocation motion"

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
import sys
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
# MODULE 1: DATA INTEGRITY & EXACT FCC ACTIVE-PARTNER TOPOLOGY THEOREM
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

# Material constants of ParaDiS single-crystal Cu (2006.08847 Table 1 & 2310.18539 Table A1)
MU = 54.6e9        # Shear modulus [Pa]
NU = 0.324         # Poisson's ratio
E_ISO = 2.0 * MU * (1.0 + NU)  # Isotropic Young's modulus [Pa]
B_MAG = 0.255e-9   # Burgers vector magnitude [m]
B_DRAG = 15.6e-6   # Linear phonon drag coefficient [Pa*s]
VOL = (15e-6) ** 3 # Simulation cell volume [m^3]
EDOT = 1e3         # Imposed uniaxial strain rate [s^-1]
RHO0_REF = 1.2e12  # Normalization density in Akhondzadeh Eq. (9) [m^-2]

# Exact FCC {111}<110> slip systems (Schmid-Boas ordering: A2,A3,A6,B2,B4,B5,C1,C3,C5,D1,D4,D6)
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

# Exact 24 glissile reaction triples: i <- (jc, jf) where jc is coplanar with i and (jc, jf) form glissile junction along b_i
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

# Verify Schmid factors against FCC slip-system definitions to machine precision
S_CALC = np.abs(np.einsum("sa,jab,sb->sj", EDOTDIR, P_TENS, EDOTDIR))
max_schmid_err = float(np.max(np.abs(S_CALC - S_MAT)))
assert max_schmid_err < 1e-14, f"Schmid mismatch: {max_schmid_err}"
print(f"Verified 120 simulations (119 valid HRate; sim 50 NaN); max |S_calc - S_data| = {max_schmid_err:.2e}")
print(f"Verified FCC pair counts [self,copl,Hirth,Lomer,gliss,coll] = {pair_counts}; 24 glissile triples")

# Dominant slip system index per simulation
DOM = np.zeros(NSIM, dtype=int)
for s in range(NSIM):
    cands = np.where(np.isclose(S_MAT[s], S_MAT[s].max(), atol=1e-6))[0]
    DOM[s] = cands[0] if len(cands) == 1 else cands[np.argmax(GDOT[s, :, cands].mean(axis=1))]

# Verify FCC Active-Partner Topology Theorem at high-symmetry orientations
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
# MODULE 2: THEOREM 1 — EXACT STATIONARY RICCATI ODE FOR GENERALIZED POISSON
#           LINK SPLITTING-AND-GROWTH (arXiv:2509.03743)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: THEOREM 1 — EXACT RICCATI ODE, DOUBLE-EXP CLOSURE & BLOW-UP")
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


def run_poisson_mc(G_func, A=1.0, N_target=60000, dt=0.004, T_end=14.0, seed=42, stop_x_max=None):
    rng = np.random.default_rng(seed)
    L = rng.uniform(0.1, 10.0, size=N_target)
    L /= L.mean()
    for step in range(int(T_end / dt)):
        # Strang splitting: half exact exponential growth -> exact Poisson split -> half growth
        # Re-normalize L /= L.mean() each step (scale-invariant process, avoids float64 overflow!)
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


# 1A: Constant growth -> unique exact single-exponential p(x) = e^{-x}
Gb_c, (xc, Tc, Sc, pc, qc, m0c, m1c, Gbc) = solve_riccati_eigen(
    lambda x: 3.0 + 0.0 * x, A=1.0, x_m=2.0, xmax=40.0, q_inf_fn=lambda Gb, xm: 1.0
)
err_const = float(np.max(np.abs(pc - np.exp(-xc))))
assert err_const < 1e-9 and abs(m0c - 1.0) < 1e-4 and abs(m1c - 1.0) < 1e-4
print(f"Case 1A (Constant G=3): max|p(x)-e^-x| = {err_const:.3e}, m0={m0c:.6f}, m1={m1c:.6f}, |Gb-Gb_chk|={abs(Gb_c-Gbc):.2e}")

# 1B: Saturating super-linear growth -> exact double-exponential closure & f2*Lam2 = delta/dg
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
    # Cross-check against Monte Carlo for first 3 cases (fast!)
    mc_str = ""
    if dg in (1.0, 1.5, 2.0):
        x_mc, Gb_mc, _ = run_poisson_mc(G_fn, A=1.0, N_target=60000, dt=0.004, T_end=15.0, seed=42)
        d_mc = Gb_mc - 3.0
        f2_mc = float(np.mean(x_mc >= x0))
        Lam2_mc = float(np.mean(x_mc[x_mc >= x0]))
        assert abs(delta - d_mc) / delta < 0.08, f"MC mismatch at dg={dg}: {delta} vs {d_mc}"
        assert abs(f2 - f2_mc) / f2 < 0.08
        assert abs(Lam2 - Lam2_mc) / Lam2 < 0.05
        mc_str = f" | MC: delta={d_mc:.4f}, f2={f2_mc:.4f}, Lam2={Lam2_mc:.2f}"
    # Verify excess-growth moment identity f2*Lam2 ~ delta/dg (within 5% due to smooth transition width 0.25)
    assert abs(f2 * Lam2 - delta / dg) / (delta / dg) < 0.06
    print(f"  dg={dg:.1f}, x0={x0:.1f} | delta={delta:.4f} | lam1_th={lam1_th:.3f}, lam2(th/ODE)={lam2_th:.3f}/{lam2_ode:.3f} | f2={f2:.4f}, Lam2={Lam2:.2f} | f2*Lam2={f2*Lam2:.4f} vs delta/dg={delta/dg:.4f}{mc_str}")

# 1C: Piecewise-linear growth of 2509.03743 Fig. 10b -> power-law tail & exact blow-up threshold k_max/A = 3 - 2*sqrt(2)
K_MAX = 3.0 - 2.0 * math.sqrt(2.0)
assert abs(K_MAX - 0.1715728752538099) < 1e-12
print(f"\nCase 1C (Piecewise-linear G = 3 + k*(x-5)_+, exact k_max/A = 3 - 2*sqrt(2) = {K_MAX:.6f}):")
for k_val in [0.08, 0.12, 0.15, 0.165, 0.170]:
    kap = 1.0 / k_val
    r_p = 0.5 * ((kap - 1.0) + math.sqrt(kap**2 - 6.0 * kap + 1.0))
    G_fn = lambda x, k=k_val: 3.0 + k * np.maximum(0.0, x - 5.0)
    Gb, out = solve_riccati_eigen(G_fn, A=1.0, x_m=5.0, xmax=300.0, q_inf_fn=lambda Gb, xm, rp=r_p: rp / xm, gb_max=3.05)
    assert out is not None
    xs, Ts, Ss, ps, qs, m0, m1, Gb_chk = out
    delta = Gb - 3.0
    m_far = (xs >= 100.0) & (xs <= 280.0) & (ps > 1e-35)
    slope_far = float(np.polyfit(np.log(xs[m_far]), np.log(ps[m_far]), 1)[0])
    m_mid = (xs >= 6.0) & (xs <= 20.0) & (ps > 1e-14)
    lam2_mid = -1.0 / float(np.polyfit(xs[m_mid], np.log(ps[m_mid]), 1)[0])
    assert abs(slope_far - (-(r_p + 2.0))) / (r_p + 2.0) < 0.05
    assert abs(Gb - Gb_chk) < 2e-4
    print(f"  k={k_val:.3f}: exact -(r_++2)={-(r_p+2):.2f} vs ODE far={slope_far:.2f} | finite[6,20] eff lam2={lam2_mid:.2f} | delta={delta:.5f}")

# Verify runaway blow-up above k_max (k = 0.25 > 0.171573)
x_bu, Gb_bu, t_bu = run_poisson_mc(
    lambda x: 3.0 + 0.25 * np.maximum(0.0, x - 5.0),
    A=1.0, N_target=25000, dt=0.002, T_end=8.0, seed=42, stop_x_max=500.0,
)
assert (Gb_bu - 3.0) > 1.0 and x_bu.max() > 500.0, f"Expected runaway blow-up for k > k_max, got max={x_bu.max()}, Gb-3={Gb_bu-3}"
print(f"  k=0.25 > k_max (MC check, stopped at T={t_bu:.2f}): max(x)={x_bu.max():.1f}, G_bar-3={Gb_bu-3.0:.3f} (> A=1, runaway blow-up confirmed!)")


# ==============================================================================
# MODULE 3: THEOREM 2 — EXACT CLOSED-FORM FRANK-READ BOW-OUT & LAPLACE
#           INTERNAL-STRESS FLOW RULES (arXiv:2006.08847 & arXiv:2610.23674)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: THEOREM 2 — CLOSED-FORM BOW-OUT & LAPLACE BESSEL-K2 FLOW RULES")
print("=" * 78)

# Verify exact elementary integral identity: int_{u_c}^inf u*e^-u*(1 - u_c/u) du = e^{-u_c}
for uc_test in [0.5, 1.5, 3.0, 5.0]:
    val_q, _ = quad(lambda u: u * math.exp(-u) * max(0.0, 1.0 - uc_test / u), 0.0, 80.0, epsabs=1e-13, epsrel=1e-13)
    assert abs(val_q - math.exp(-uc_test)) < 1e-12
print("Verified exact Frank-Read exponential integral identity to < 1e-12 across u_c in {0.5, 1.5, 3.0, 5.0}")

# Verify exact sub-threshold Laplace Bessel K2 identity against numerical quadrature
tau_t, lb_t, sig_it, a0_t = 8e6, 0.5e-6, 2.638e6, 1.455
z_t = 2.0 * math.sqrt(a0_t * MU * B_MAG / (lb_t * sig_it))
v_k2 = (B_MAG * sig_it / (2.0 * B_DRAG)) * math.exp(tau_t / sig_it) * (0.5 * z_t**2 * float(kv(2, z_t)))
v_k2_sub, _ = quad(
    lambda x: x * math.exp(-x) * (B_MAG * sig_it / (2.0 * B_DRAG)) * math.exp((tau_t - a0_t * MU * B_MAG / (x * lb_t)) / sig_it),
    1e-4, 80.0, epsabs=1e-12, epsrel=1e-12,
)
assert abs(v_k2 - v_k2_sub) / v_k2 < 1e-10
print(f"Verified exact Laplace sub-threshold Bessel K2 identity: K2={v_k2:.6f} vs quad={v_k2_sub:.6f} m/s (rel err={abs(v_k2-v_k2_sub)/v_k2:.2e})")

TAU_ALL = S_MAT[:, None, :] * SIGMA[:, :, None]
V_DDD = GDOT / (RHO * B_MAG)
MASK_ACT = (GDOT > 50.0) & (TAU_ALL > 1e6)
TAU_V, LB_V, V_V = TAU_ALL[MASK_ACT], LBAR[MASK_ACT], V_DDD[MASK_ACT]
assert len(V_V) == 4660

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


# Published 4-param Akhondzadeh Eq. (6) baseline on true (rho_i, lbar_i)
v0_pub, s1_pub, alpha_pub, tau0_pub = 0.557, 2.62e6, 0.39, 4.28e6
vp_eq6 = v0_pub * np.exp((TAU_V - (alpha_pub * MU * B_MAG / LB_V - tau0_pub)) / s1_pub)
v_rmse_eq6 = float(np.sqrt(np.mean((vp_eq6 - V_V) ** 2)))
v_r2_eq6 = float(1.0 - np.sum((vp_eq6 - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
sg_eq6 = SIG_FLAT.copy()
tau_c_eq6 = alpha_pub * MU * B_MAG / LB_FLAT - tau0_pub
for _ in range(15):
    gi = R_FLAT * B_MAG * v0_pub * np.exp(np.clip((S_FLAT * sg_eq6[:, None] - tau_c_eq6) / s1_pub, -50.0, 50.0))
    f = np.sum(S_FLAT * gi, axis=1) - EDOT
    df = np.sum((S_FLAT**2) * gi, axis=1) / s1_pub
    sg_eq6 -= np.clip(f / np.maximum(df, 1e-30), -5e6, 5e6)
sm_eq6, sr_eq6, hm_eq6, hr_eq6, hp_eq6 = metrics_stress_hr(sg_eq6.reshape(NSIM, 9))

# 1-param exact-B_drag FR bow-out law (fitted on v only, AND 5-fold CV on sigma)
a1_v = float(least_squares(lambda p: v_fr(TAU_V, LB_V, p[0], 1.0) - V_V, [1.5], bounds=([0.1], [5.0])).x[0])
sm_1v, sr_1v, hm_1v, hr_1v, hp_1v = metrics_stress_hr(solve_sig_fr(a1_v, 1.0))

all_idx = np.arange(NSIM)
perm = np.random.default_rng(42).permutation(NSIM)
sp_cv1 = np.zeros((NSIM, 9))
sp_cv2 = np.zeros((NSIM, 9))
a1_folds, a2_folds, c2_folds = [], [], []
for fold in range(5):
    val = perm[fold::5]
    trn = np.setdiff1d(all_idx, val)
    a1_f = float(least_squares(lambda p: (solve_sig_fr(p[0], 1.0)[trn] - SIGMA[trn]).ravel() / 1e6, [1.5], bounds=([0.1], [5.0])).x[0])
    p2_f = least_squares(lambda p: (solve_sig_fr(p[0], p[1])[trn] - SIGMA[trn]).ravel() / 1e6, [1.5, 0.7], bounds=([0.1, 0.01], [5.0, 5.0])).x
    a1_folds.append(a1_f)
    a2_folds.append(float(p2_f[0]))
    c2_folds.append(float(p2_f[1]))
    sp_cv1[val] = solve_sig_fr(a1_f, 1.0)[val]
    sp_cv2[val] = solve_sig_fr(float(p2_f[0]), float(p2_f[1]))[val]

a1_s = float(least_squares(lambda p: (solve_sig_fr(p[0], 1.0).ravel() - SIG_FLAT) / 1e6, [1.5], bounds=([0.1], [5.0])).x[0])
p2_s = least_squares(lambda p: (solve_sig_fr(p[0], p[1]).ravel() - SIG_FLAT) / 1e6, [1.5, 0.7], bounds=([0.1, 0.01], [5.0, 5.0])).x
sm_1cv, sr_1cv, hm_1cv, hr_1cv, hp_1cv = metrics_stress_hr(sp_cv1)
sm_2cv, sr_2cv, hm_2cv, hr_2cv, hp_2cv = metrics_stress_hr(sp_cv2)

u_pk_1s = 1.0 + a1_s * MU * B_MAG / (LB_V * TAU_V)
u_pk_1v = 1.0 + a1_v * MU * B_MAG / (LB_V * TAU_V)
u_pk_2s = 1.0 + float(p2_s[0]) * MU * B_MAG / (LB_V * TAU_V)
s_eff_2s = (TAU_V / u_pk_2s) / 1e6

# 3-param Laplace internal-stress bow-out integral on the 4,660 active slip velocities
xg = np.linspace(0.02, 35.0, 300)
wx = xg * np.exp(-xg) * (xg[1] - xg[0])


def v_laplace_vec(tau_arr, lb_arr, sig_int, alpha0, c_mob):
    dtau = tau_arr[:, None] - (alpha0 * MU * B_MAG) / (lb_arr[:, None] * xg[None, :])
    ev = np.where(
        dtau <= 0.0,
        0.5 * sig_int * np.exp(np.clip(dtau / sig_int, -100.0, 0.0)),
        dtau + 0.5 * sig_int * np.exp(np.clip(-dtau / sig_int, -100.0, 0.0)),
    )
    return c_mob * (B_MAG / B_DRAG) * (ev @ wx)


opt_lap = least_squares(
    lambda p: v_laplace_vec(TAU_V, LB_V, p[0] * 1e6, p[1], p[2]) - V_V,
    [2.6, 1.45, 0.55], bounds=([0.1, 0.1, 0.01], [15.0, 6.0, 5.0]),
)
vp_lap = v_laplace_vec(TAU_V, LB_V, opt_lap.x[0] * 1e6, opt_lap.x[1], opt_lap.x[2])
v_rmse_lap = float(np.sqrt(np.mean((vp_lap - V_V) ** 2)))
v_r2_lap = float(1.0 - np.sum((vp_lap - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))

# Also print velocity metrics for 1-param/2-param FR laws and stress/HR for 3-param Laplace law
vp_1s = v_fr(TAU_V, LB_V, a1_s, 1.0)
v_rmse_1s = float(np.sqrt(np.mean((vp_1s - V_V) ** 2)))
v_r2_1s = float(1.0 - np.sum((vp_1s - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))
vp_2s = v_fr(TAU_V, LB_V, float(p2_s[0]), float(p2_s[1]))
v_rmse_2s = float(np.sqrt(np.mean((vp_2s - V_V) ** 2)))
v_r2_2s = float(1.0 - np.sum((vp_2s - V_V) ** 2) / np.sum((V_V - V_V.mean()) ** 2))

sg_lap = SIG_FLAT.copy()
for _ in range(15):
    ti_l = S_FLAT * sg_lap[:, None]
    v0_l = v_laplace_vec(ti_l.ravel(), LB_FLAT.ravel(), opt_lap.x[0] * 1e6, opt_lap.x[1], opt_lap.x[2]).reshape(B_ALL, 12)
    f_l = np.sum(S_FLAT * R_FLAT * B_MAG * v0_l, axis=1) - EDOT
    ds_l = 1e4
    v1_l = v_laplace_vec((S_FLAT * (sg_lap[:, None] + ds_l)).ravel(), LB_FLAT.ravel(), opt_lap.x[0] * 1e6, opt_lap.x[1], opt_lap.x[2]).reshape(B_ALL, 12)
    df_l = (np.sum(S_FLAT * R_FLAT * B_MAG * v1_l, axis=1) - EDOT - f_l) / ds_l
    sg_lap -= np.clip(f_l / np.maximum(df_l, 1e-20), -5e6, 5e6)
    if np.max(np.abs(f_l)) < 1e-2:
        break
sm_lap, sr_lap, hm_lap, hr_lap, _ = metrics_stress_hr(sg_lap.reshape(NSIM, 9))

assert hm_1cv < hm_eq6 and hm_1v < hm_eq6
assert v_rmse_lap < v_rmse_eq6
assert 4.0 < float(np.median(u_pk_1s)) < 4.5
assert abs(float(opt_lap.x[0]) - 2.62) / 2.62 < 0.02
assert abs(float(np.median(s_eff_2s)) - 2.62) / 2.62 < 0.02

print(f"Akhondzadeh Eq(6) empirical (4p): v=({v_rmse_eq6:.3f} m/s, R2={v_r2_eq6:.4f}) | sig=({sm_eq6:.3f} MPa, R2={sr_eq6:.4f}) | HR=({hm_eq6:.2f} MPa, R2={hr_eq6:.4f}) | [001]={hp_eq6[117]:.1f}, [111]={hp_eq6[119]:.1f}, [011]={hp_eq6[118]:.1f}")
print(f"1-param exact-B FR law (v-only fit, alpha0={a1_v:.4f}): sig=({sm_1v:.3f} MPa, R2={sr_1v:.4f}) | HR=({hm_1v:.2f} MPa, R2={hr_1v:.4f}) | u_peak median={np.median(u_pk_1v):.2f}")
print(f"1-param exact-B FR law (5-fold CV, alpha0={a1_s:.4f}): v=({v_rmse_1s:.3f} m/s, R2={v_r2_1s:.4f}) | sig=({sm_1cv:.3f} MPa, R2={sr_1cv:.4f}) | HR=({hm_1cv:.2f} MPa, R2={hr_1cv:.4f}) | [001]={hp_1cv[117]:.1f}, [111]={hp_1cv[119]:.1f}, [011]={hp_1cv[118]:.1f} | u_peak median={np.median(u_pk_1s):.2f} (IQR [{np.percentile(u_pk_1s,25):.2f}, {np.percentile(u_pk_1s,75):.2f}])")
print(f"2-param FR law (5-fold CV, alpha0={p2_s[0]:.4f}, c_mob={p2_s[1]:.3f}): v=({v_rmse_2s:.3f} m/s, R2={v_r2_2s:.4f}) | sig=({sm_2cv:.3f} MPa, R2={sr_2cv:.4f}) | HR=({hm_2cv:.2f} MPa, R2={hr_2cv:.4f}) | s_eff median={np.median(s_eff_2s):.2f} MPa (vs s1=2.62 MPa)")
print(f"3-param Laplace bow-out (sig_int={opt_lap.x[0]:.3f} MPa, alpha0={opt_lap.x[1]:.3f}, c_mob={opt_lap.x[2]:.3f}): v=({v_rmse_lap:.3f} m/s, R2={v_r2_lap:.4f}; MSE reduction={(1 - v_rmse_lap**2/v_rmse_eq6**2)*100:.1f}%) | sig=({sm_lap:.3f} MPa, R2={sr_lap:.4f}) | HR=({hm_lap:.2f} MPa, R2={hr_lap:.4f})")


# ==============================================================================
# MODULE 4: THEOREM 3 — STICKY-NODE UNZIPPING GLOBAL BIFURCATION IN (rho, N)
#           & QUADRATIC LINK-SWEEP EMERGENCE OF a'_ij (arXiv:2210.14343)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 4: THEOREM 3 — STICKY-NODE UNZIPPING BIFURCATION & a'_ij EMERGENCE")
print("=" * 78)

b_Ta = 0.33032e-9 * math.sqrt(3.0) / 2.0  # BCC Ta Burgers vector (2210.14343)
bf_Ta, cg_Ta, nu_r_Ta, nu_N_Ta = 0.08, 0.05, 12.0, 10.0
a1_Ta, a2_Ta = 2.0 * bf_Ta / b_Ta, cg_Ta / b_Ta


def ode_sticky(gam, y, nuN):
    r, N = y
    return [a2_Ta * N / r - nu_r_Ta * r, a1_Ta * r - nuN * N]


# 3A: Sticky-locked (nu_N = 0) -> global divergence with exact asymptotics
sol0 = solve_ivp(ode_sticky, [0.0, 20.0], [1e14, 1e21], args=(0.0,), rtol=1e-10, atol=1e-12)
r_end, N_end, g_end = float(sol0.y[0, -1]), float(sol0.y[1, -1]), float(sol0.t[-1])
r_asym = a1_Ta * a2_Ta / (2.0 * nu_r_Ta) * g_end
N_asym = a1_Ta**2 * a2_Ta / (4.0 * nu_r_Ta) * g_end**2
phi_asym = a1_Ta * nu_r_Ta / (2.0 * a2_Ta) * g_end
phi_end = (N_end**2) / (r_end**3)
assert abs(r_end / r_asym - 1.0) < 0.02 and abs(N_end / N_asym - 1.0) < 0.03 and abs(phi_end / phi_asym - 1.0) < 0.01
print(f"Case 3A (nu_N=0, sticky locked, gam={g_end:.0f}): rho/rho_asym={r_end/r_asym:.5f}, N/N_asym={N_end/N_asym:.5f}, phi/phi_asym={phi_end/phi_asym:.5f}")

# 3B: Unzipping enabled (nu_N > 0) -> globally exponentially stable attractor + exact log-space Lyapunov W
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

# 3C: Emergence of Franciosi-Taylor a'_ij = alpha^2 * p_ij / c_unz from quadratic link-sweep unzipping on ParaDiS Cu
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
a_emergent = (alpha_pub**2) * pN_ls[1:5] / c_unz_est  # [copl, HL, gliss, coll]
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


# Baseline 0: Flow-rule ceiling (Eq. 14 evaluated on true DDD rho_i)
sig_ceil = np.zeros_like(SIGMA)
for w in range(9):
    sig_ceil[:, w], _ = solve_flow_batch(RHO[:, w], S_MAT, SIGMA[:, w], FP_PUB)
sm_c, sr_c, hm_c, hr_c, hp_c = metrics_stress_hr(sig_ceil)
print(f"Baseline 0 (Eq. 14 flow-rule ceiling on true DDD rho_i): sig=({sm_c:.3f} MPa, R2={sr_c:.4f}) | HR=({hm_c:.2f} MPa, R2={hr_c:.4f})")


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
        (g / B_MAG) * sq_ar,  # 0: Kocks-Mecking base storage
        g * r,                # 1: self dynamic recovery
        g * r_coll,           # 2: collinear forest sweep
        aa_gliss,             # 3: active-active glissile junction production
        aa_coll,              # 4: active-active collinear junction production
        aa_rec_gl,            # 5: active-active glissile density-proportional term
        aa_rec_co,            # 6: active-active collinear density-proportional term
        g_coll * r,           # 7: collinear consumption of inactive/forest systems
        copl_aa,              # 8: coplanar slip-free multiplication
        gliss_aa,             # 9: glissile-triple slip-free multiplication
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


def fit_evol(trn_idxs, fp, terms_fn, scales, max_nfev=200):
    A_m = fp[0]
    dt_tr = np.diff(TIME[trn_idxs], axis=1)
    Phi = np.array([terms_fn(RHO[trn_idxs, w], GDOT[trn_idxs, w], A_m) for w in range(9)]).transpose(1, 0, 2, 3)
    Int = np.cumsum(0.5 * (Phi[:, :-1] + Phi[:, 1:]) * dt_tr[:, :, None, None], axis=1)
    Y = RHO[trn_idxs, 1:] - RHO[trn_idxs, 0:1]
    p0, _, _, _ = np.linalg.lstsq(Int.reshape(-1, len(scales)), Y.reshape(-1), rcond=None)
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
    eq9 = float(np.sum((r_out - RHO[sim_idxs]) ** 2) / (RHO0_REF**2) / len(sim_idxs))
    st, sp = SIGMA[sim_idxs] / 1e6, s_out / 1e6
    sm = float(np.sqrt(np.mean((sp - st) ** 2)))
    sr = float(1.0 - np.sum((sp - st) ** 2) / np.sum((st - st.mean()) ** 2))
    hp = np.array([np.polyfit(EPS[s] / S_MAT[s, DOM[s]], S_MAT[s, DOM[s]] * s_out[k], 1)[0] / 1e6 for k, s in enumerate(sim_idxs)])
    ht = HRATE_STORED[sim_idxs] / 1e6
    v = ~np.isnan(ht)
    hm = float(np.sqrt(np.mean((hp[v] - ht[v]) ** 2)))
    hr = float(1.0 - np.sum((hp[v] - ht[v]) ** 2) / np.sum((ht[v] - ht[v].mean()) ** 2))
    return eq9, sm, sr, hm, hr, hp


# Baseline 1: Constant 3-param Akhondzadeh Eq. (7-8) (5-fold CV & full fit)
p_akh3_full = fit_evol(all_idx, FP_PUB, terms_akh3, SCALES3)
r_a3_full, s_a3_full = rollout_model(p_akh3_full, all_idx, FP_PUB, terms_akh3)
ea3, sma3, sra3, hma3, hra3, hpa3 = eval_subset(r_a3_full, s_a3_full, all_idx)
print(f"Baseline 1 (Constant 3p Akhondzadeh Eq. 7-8, in-sample): Eq9={ea3:.4e} | sig=({sma3:.3f} MPa, R2={sra3:.4f}) | HR=({hma3:.2f} MPa, R2={hra3:.4f}) | [001]={hpa3[117]:.1f}, [111]={hpa3[119]:.1f}, [011]={hpa3[118]:.1f}")

# AA-JNM-10: (a) 5-fold CV with published flow rule, (b) STRICT ZERO-LEAKAGE 5-fold CV (both flow & evol refit per fold!)
r_cv_pub = np.zeros_like(RHO)
s_cv_pub = np.zeros_like(SIGMA)
r_cv_zl = np.zeros_like(RHO)
s_cv_zl = np.zeros_like(SIGMA)
for fold in range(5):
    val = perm[fold::5]
    trn = np.setdiff1d(all_idx, val)
    p_f = fit_evol(trn, FP_PUB, terms_10, SCALES10)
    r_cv_pub[val], s_cv_pub[val] = rollout_model(p_f, val, FP_PUB, terms_10)
    fp_f = fit_flow_pure_stress(trn)
    p_zl = fit_evol(trn, fp_f, terms_10, SCALES10)
    r_cv_zl[val], s_cv_zl[val] = rollout_model(p_zl, val, fp_f, terms_10)

e_pub, sm_pub, sr_pub, hm_pub, hr_pub, hp_pub = eval_subset(r_cv_pub, s_cv_pub, all_idx)
e_zl, sm_zl, sr_zl, hm_zl, hr_zl, hp_zl = eval_subset(r_cv_zl, s_cv_zl, all_idx)
assert hm_pub < 34.0 and hr_pub > 0.925 and hp_pub[117] > hp_pub[119] > hp_pub[118]
assert hm_zl < 34.0 and hr_zl > 0.925 and sm_zl < 0.85 and sr_zl > 0.975
print(f"AA-JNM-10 (10p, 5-fold CV, pub flow)       : Eq9={e_pub:.4e} | sig=({sm_pub:.3f} MPa, R2={sr_pub:.4f}) | HR=({hm_pub:.2f} MPa, R2={hr_pub:.4f}) | [001]={hp_pub[117]:.1f}, [111]={hp_pub[119]:.1f}, [011]={hp_pub[118]:.1f}")
print(f"AA-JNM-10 (10p, 5-fold CV, ZERO-LEAK flow) : Eq9={e_zl:.4e} | sig=({sm_zl:.3f} MPa, R2={sr_zl:.4f}) | HR=({hm_zl:.2f} MPa, R2={hr_zl:.4f}) | [001]={hp_zl[117]:.1f}, [111]={hp_zl[119]:.1f}, [011]={hp_zl[118]:.1f}")
print(f"  HR MSE reduction vs constant Akh3p: {(1.0 - hm_zl**2 / hma3**2)*100:.1f}% | vs published 240p in-sample GP (36.39 MPa): {(1.0 - hm_zl**2 / 36.39**2)*100:.1f}%")

# Strict stereographic-triangle region holdouts (AA-JNM-10)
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
    print(f"  Holdout {label:22s} (n_val={len(val):2d}): Eq9={ev:.4e}, sig=({smv:.3f} MPa, R2={srv:.4f}), HR RMSE={hmv:.2f} MPa (mean DDD={np.nanmean(HRATE_STORED[val])/1e6:.1f} vs pred={np.mean(hpv):.1f})")

# Sparse 16-orientation calibration -> 104 completely unseen orientations (STRICT ZERO LEAKAGE!)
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
print(f"\nAA-JNM-10 Sparse 16-Orientation -> 104 Unseen Orientations (ZERO-LEAKAGE):")
print(f"  Eq9={eu:.4e} | sig=({smu:.3f} MPa, R2={sru:.4f}) | HR=({hmu:.2f} MPa, R2={hru:.4f})")

# Full-fit 10 universal parameters (for Table & Module 6 independent cross-paper test!)
p10_full = fit_evol(all_idx, FP_PUB, terms_10, SCALES10)
r10_in, s10_in = rollout_model(p10_full, all_idx, FP_PUB, terms_10)
ein, smin, srin, hmin, hrin, hpin = eval_subset(r10_in, s10_in, all_idx)
print(f"AA-JNM-10 Full-fit (120 sims, in-sample): Eq9={ein:.4e} | sig=({smin:.3f} MPa, R2={srin:.4f}) | HR=({hmin:.2f} MPa, R2={hrin:.4f}) | [001]={hpin[117]:.1f}, [111]={hpin[119]:.1f}, [011]={hpin[118]:.1f}")
NAMES10 = ["c_KM", "c_rec", "c_colsw", "c_aa_gl", "c_aa_co", "c_ar_gl", "c_ar_co", "c_fc_co", "c_cp_aa", "c_gl_aa"]
for nm, val in zip(NAMES10, p10_full):
    print(f"    {nm:8s} = {val:+.6e}")


# ==============================================================================
# MODULE 6: ZERO-REFIT INDEPENDENT CROSS-PAPER MULTIAXIAL VALIDATION
#           Jian, Xiao, Sun & Cai (arXiv:2310.18539 / JMPS 2024)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 6: ZERO-REFIT MULTIAXIAL VALIDATION ON JIAN ET AL. (arXiv:2310.18539)")
print("=" * 78)

# Published slip-system dislocation densities from Tables 1 & 2 of arXiv:2310.18539 (in 10^11 m^-2)
RHO_C0 = np.array([0.6945, 0.8599, 0.8882, 0.7711, 0.6238, 0.8691, 0.8838, 0.7518, 0.8541, 0.7214, 0.7460, 0.6779]) * 1e11
RHO_100_C1 = np.array([0.6354, 0.8833, 1.0106, 0.5372, 0.8580, 1.2066, 0.8195, 0.8251, 0.7792, 0.5979, 0.7744, 0.6584]) * 1e11
RHO_100_C2 = np.array([1.0221, 1.4480, 1.7339, 1.0167, 1.3295, 1.9012, 1.0448, 1.2895, 1.1405, 0.8278, 1.4479, 0.9163]) * 1e11
RHO_110_C1 = np.array([0.5536, 0.6544, 0.7212, 1.0985, 1.0217, 0.8092, 1.5671, 0.9866, 0.5988, 0.5783, 0.5217, 0.5183]) * 1e11
RHO_110_C2 = np.array([0.4540, 0.5682, 0.5563, 1.4954, 1.3904, 1.1442, 2.4345, 1.6820, 0.9298, 0.4366, 0.3388, 0.4730]) * 1e11

ys_data = np.load(str(NPZ_PATH))
U_SPHERE = ys_data["u_sphere"]
KEY_DIRS = ys_data["key_dirs"]
KEY_NAMES = [str(k) for k in ys_data["key_names"]]


def sim_uniaxial_ep(r0, loading_dir, eps_targets, terms_fn, params):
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
        tau_c = MU * B_MAG * np.sqrt(r_pos @ A_PUB.T) - tau0_pub
        g = r_pos * B_MAG * v0_pub * np.exp(np.clip((S_vec * sig - tau_c) / S0_PUB, -50.0, 50.0))
        dsig = E_ISO * (EDOT - float(np.sum(S_vec * g)))
        dr = np.einsum("bik,k->bi", terms_fn(r[None, :], g[None, :], A_PUB), params)[0]
        r_m = np.maximum(r + 0.5 * dt * dr, 1e8)
        sig_m = max(0.0, sig + 0.5 * dt * dsig)
        tau_cm = MU * B_MAG * np.sqrt(r_m @ A_PUB.T) - tau0_pub
        gm = r_m * B_MAG * v0_pub * np.exp(np.clip((S_vec * sig_m - tau_cm) / S0_PUB, -50.0, 50.0))
        drm = np.einsum("bik,k->bi", terms_fn(r_m[None, :], gm[None, :], A_PUB), params)[0]
        r = np.maximum(r + dt * drm, 1e8)
        sig = max(0.0, sig + dt * E_ISO * (EDOT - float(np.sum(S_vec * gm))))
        eps_tot += dt * EDOT
        for et in eps_targets:
            if et not in out and eps_tot >= et:
                out[et] = r.copy()
    return out


def sim_postyield_c1_to_c2(r_init, loading_dir, deps, terms_fn, params):
    u_dir = np.asarray(loading_dir, dtype=float)
    u_dir /= np.linalg.norm(u_dir)
    Sv = np.abs(np.einsum("a,jab,b->j", u_dir, P_TENS, u_dir))
    r = r_init.copy()
    sig_a, g_a = solve_flow_batch(r[None, :], Sv[None, :], np.array([20e6]), FP_PUB)
    sig, g = float(sig_a[0]), g_a[0]
    dt = deps / EDOT / 200.0
    for _ in range(200):
        dr1 = np.einsum("bik,k->bi", terms_fn(r[None, :], g[None, :], A_PUB), params)[0]
        rm = np.maximum(r + 0.5 * dt * dr1, 1e8)
        sigm, gm = solve_flow_batch(rm[None, :], Sv[None, :], np.array([sig]), FP_PUB)
        dr2 = np.einsum("bik,k->bi", terms_fn(rm[None, :], gm, A_PUB), params)[0]
        r = np.maximum(r + dt * dr2, 1e8)
        sig_a, g_a = solve_flow_batch(r[None, :], Sv[None, :], sigm, FP_PUB)
        sig, g = float(sig_a[0]), g_a[0]
    return r


def predict_ys_ramp(rho_in, u_dirs):
    """Exact closed-form constant-stress-rate (10^13 Pa/s) 0.022% offset plane-stress yield magnitude [MPa]."""
    S_ps = np.abs(u_dirs @ M_PS.T)
    M = len(u_dirs)
    tau_c = MU * B_MAG * np.sqrt(np.maximum(rho_in, 1e6) @ A_PUB.T) - tau0_pub
    act = (S_ps > 1e-8).astype(float)
    sig = np.full(M, 20e6)
    pref = B_MAG * v0_pub * S0_PUB / 1e13
    for _ in range(25):
        e1 = np.exp(np.clip((S_ps * sig[:, None] - tau_c[None, :]) / S0_PUB, -80.0, 80.0))
        e0 = np.exp(np.clip(-tau_c[None, :] / S0_PUB, -80.0, 80.0))
        val = pref * np.sum(act * rho_in[None, :] * (e1 - e0), axis=1) - 0.00022
        dval = (B_MAG * v0_pub / 1e13) * np.sum(act * S_ps * rho_in[None, :] * e1, axis=1)
        sig = np.maximum(1e5, sig - np.clip(val / np.maximum(dval, 1e-30), -5e6, 5e6))
        if np.max(np.abs(val)) < 1e-10:
            break
    return sig / 1e6


# Part 6A: Post-yield Config-1 (0.07%) -> Config-2 (0.22%) zero-refit validation
r100_c2_aa = sim_postyield_c1_to_c2(RHO_100_C1, [1, 0, 0], 0.0015, terms_10, p10_full)
r110_c2_aa = sim_postyield_c1_to_c2(RHO_110_C1, [1, 1, 0], 0.0015, terms_10, p10_full)
r100_c2_a3 = sim_postyield_c1_to_c2(RHO_100_C1, [1, 0, 0], 0.0015, terms_akh3, p_akh3_full)
r110_c2_a3 = sim_postyield_c1_to_c2(RHO_110_C1, [1, 1, 0], 0.0015, terms_akh3, p_akh3_full)

ys_100_c1 = predict_ys_ramp(RHO_100_C1, U_SPHERE)
ys_110_c1 = predict_ys_ramp(RHO_110_C1, U_SPHERE)
ys_100_c2_aa = predict_ys_ramp(r100_c2_aa, U_SPHERE)
ys_110_c2_aa = predict_ys_ramp(r110_c2_aa, U_SPHERE)
ys_100_c2_a3 = predict_ys_ramp(r100_c2_a3, U_SPHERE)
ys_110_c2_a3 = predict_ys_ramp(r110_c2_a3, U_SPHERE)

ddd_100_c1, ddd_100_c2 = ys_data["ys_1100"], ys_data["ys_2100"]
ddd_110_c1, ddd_110_c2 = ys_data["ys_1110"], ys_data["ys_2110"]
ddd_c0 = ys_data["ys_0"]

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

print("Part 6A (Post-yield Config-1 0.07% -> Config-2 0.22%, ZERO REFIT):")
print(f"  [100] C2 12-sys rho: RMSE={np.sqrt(np.mean((r100_c2_aa-RHO_100_C2)**2))/1e11:.3f}e11 (R2={r2_rho_100:.3f}) | 3D YS RMSE={rmse_ys100_aa:.2f} MPa (R2={1-np.sum((ys_100_c2_aa-ddd_100_c2)**2)/np.sum((ddd_100_c2-ddd_100_c2.mean())**2):.4f}) vs Akh3p RMSE={rmse_ys100_a3:.2f} MPa")
print(f"  [110] C2 12-sys rho: RMSE={np.sqrt(np.mean((r110_c2_aa-RHO_110_C2)**2))/1e11:.3f}e11 (R2={r2_rho_110:.3f}) | 3D YS RMSE={rmse_ys110_aa:.2f} MPa (R2={1-np.sum((ys_110_c2_aa-ddd_110_c2)**2)/np.sum((ddd_110_c2-ddd_110_c2.mean())**2):.4f})")
print(f"  [100] C2/C1 ratio (isotropic): DDD {R100_ddd.mean():.3f} +/- {R100_ddd.std():.3f} vs AA-JNM-10 {R100_aa.mean():.3f} +/- {R100_aa.std():.3f} (RMSE={np.sqrt(np.mean((R100_aa-R100_ddd)**2)):.4f})")
print(f"  [110] C2/C1 ratio (latent)   : DDD {R110_ddd.mean():.3f} +/- {R110_ddd.std():.3f} vs AA-JNM-10 {R110_aa.mean():.3f} +/- {R110_aa.std():.3f} (RMSE={np.sqrt(np.mean((R110_aa-R110_ddd)**2)):.4f}, r={corr_R110:.4f})")

# Part 6B: Full elastoplastic Config-0 (0%) -> Config-1/2 (0.07%, 0.22%) zero-refit validation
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

# Slip-free coplanar multiplication on [110] inactive systems B5, C5 (indices 5, 8)
sf_ddd = float(RHO_110_C2[[5, 8]].mean() / 1e11)
sf_aa = float(ep_110_aa[0.0022][[5, 8]].mean() / 1e11)
sf_a3 = float(ep_110_a3[0.0022][[5, 8]].mean() / 1e11)

# Key-direction latent hardening anisotropy R([-110]) / R([110])
k_c0_ddd, k_110_c2_ddd = ys_data["key_0"], ys_data["key_2110"]
k_c0_aa = predict_ys_ramp(RHO_C0, KEY_DIRS)
k_110_c2_aa = predict_ys_ramp(ep_110_aa[0.0022], KEY_DIRS)
lat_ddd = float((k_110_c2_ddd[3] / k_c0_ddd[3]) / (k_110_c2_ddd[2] / k_c0_ddd[2]))
lat_aa = float((k_110_c2_aa[3] / k_c0_aa[3]) / (k_110_c2_aa[2] / k_c0_aa[2]))

assert rmse_c2_ep_aa < 1.1 and r2_c2_ep_aa > 0.93 and rmse_c2_ep_aa < 0.4 * rmse_c2_ep_a3
assert abs(sf_aa - sf_ddd) / sf_ddd < 0.06 and corr_c2c0_110 > 0.96 and lat_aa > 1.18

print("\nPart 6B (Elastoplastic Config-0 0% -> Config-2 0.22%, ZERO REFIT):")
print(f"  Config-0 unstrained long-link offset: mean pred={ys_c0_pred.mean():.2f} MPa vs DDD={ddd_c0.mean():.2f} MPa (shape r={np.corrcoef(ys_c0_pred, ddd_c0)[0,1]:.4f})")
print(f"  [100] C2 3D YS (500 dirs): AA-JNM-10 RMSE={rmse_c2_ep_aa:.2f} MPa (R2={r2_c2_ep_aa:.4f}, mean={ys_100_c2_ep_aa.mean():.2f} vs DDD {ddd_100_c2.mean():.2f}) vs Akh3p RMSE={rmse_c2_ep_a3:.2f} MPa (R2={r2_c2_ep_a3:.4f})")
print(f"  [110] C2 slip-free B5,C5 (1e11 m^-2): DDD={sf_ddd:.3f} | AA-JNM-10={sf_aa:.3f} | Akh3p={sf_a3:.3f} (zero slip-free growth!)")
print(f"  [110] C2/C0 directional hardening correlation across 500 3D stress dirs: r={corr_c2c0_110:.4f}")
print(f"  [110]->[-110] latent anisotropy ratio R([-110])/R([110]): DDD={lat_ddd:.3f} | AA-JNM-10={lat_aa:.3f}")

elapsed = time.time() - T_START
assert elapsed < 300.0
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f}s (< 300s limit).")
print("=" * 78)
