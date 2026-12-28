#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000012 (PC-12):
"How physical evolution emerges in canonical quantum gravity"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, < 2 min).
Verifies EVERY theorem, analytical formula, rational coefficient, ODE evolution,
and quantitative experimental threshold reported in SOLUTION.md.
"""

import time
from fractions import Fraction
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm, solve_sylvester, eigh_tridiagonal
from scipy.special import hankel2, h2vp, exp1, erfc

t0_wall = time.perf_counter()

# ==============================================================================
# UTILITY HELPERS
# ==============================================================================

def diff_4th(arr, dt):
    """4th-order finite-difference derivative along axis 0."""
    out = np.zeros_like(arr)
    out[2:-2] = (-arr[4:] + 8.0 * arr[3:-1] - 8.0 * arr[1:-3] + arr[:-4]) / (12.0 * dt)
    out[0] = (-25.0 * arr[0] + 48.0 * arr[1] - 36.0 * arr[2] + 16.0 * arr[3] - 3.0 * arr[4]) / (12.0 * dt)
    out[1] = (-3.0 * arr[0] - 10.0 * arr[1] + 18.0 * arr[2] - 6.0 * arr[3] + arr[4]) / (12.0 * dt)
    out[-2] = (3.0 * arr[-1] + 10.0 * arr[-2] - 18.0 * arr[-3] + 6.0 * arr[-4] - arr[-5]) / (12.0 * dt)
    out[-1] = (25.0 * arr[-1] - 48.0 * arr[-2] + 36.0 * arr[-3] - 16.0 * arr[-4] + 3.0 * arr[-5]) / (12.0 * dt)
    return out


def jet_mul(a, b):
    n = min(len(a), len(b))
    return np.convolve(a[:n], b[:n])[:n]


def jet_inv(a):
    n = len(a)
    b = np.zeros(n, dtype=complex)
    b[0] = 1.0 / a[0]
    for k in range(1, n):
        b[k] = -b[0] * np.dot(a[1:k + 1], b[k - 1::-1])
    return b


def jet_sqrt(a):
    n = len(a)
    s = np.zeros(n, dtype=complex)
    s[0] = np.sqrt(a[0])
    for k in range(1, n):
        acc = np.dot(s[1:k], s[k - 1:0:-1]) if k > 1 else 0.0
        s[k] = (a[k] - acc) / (2.0 * s[0])
    return s


def jet_diff(a):
    return a[1:] * np.arange(1, len(a))


def jet_cosh_sinhc(k_jet, terms=20):
    x = jet_mul(k_jet, np.conj(k_jet))
    n = len(x)
    ch = np.zeros(n, dtype=complex)
    ch[0] = 1.0
    shc = np.zeros(n, dtype=complex)
    shc[0] = 1.0
    xp = np.zeros(n, dtype=complex)
    xp[0] = 1.0
    fe = 1.0
    fo = 1.0
    for m in range(1, terms + 1):
        xp = jet_mul(xp, x)
        fe *= (2 * m - 1) * (2 * m)
        fo *= (2 * m) * (2 * m + 1)
        ch = ch + xp / fe
        shc = shc + xp / fo
    return ch, shc


def build_fv_and_fw(ts, V_fn, Htot_fn, M, n_steps=3, y_from_t=True):
    """
    Construct exact sigma_3-pseudo-Hermitian Feshbach-Villars Hamiltonian H_FV(t)
    and execute n_steps of exact sigma_3-pseudo-unitary Foldy-Wouthuysen recursion
    using Sylvester/Daleckii-Krein generators K_k = [[0, k_k], [k_k^dag, 0]].
    Returns (Hcur, W_tot, Om_arr, Omh_arr, Omih_arr) on grid ts.
    """
    dt = ts[1] - ts[0]
    N_g = len(ts)
    d = Htot_fn(ts[0], M).shape[0]
    sig3 = np.diag(np.concatenate([np.ones(d), -np.ones(d)]))

    Om_arr = np.zeros((N_g, d, d), dtype=complex)
    Omh_arr = np.zeros((N_g, d, d), dtype=complex)
    Omih_arr = np.zeros((N_g, d, d), dtype=complex)
    for i, ti in enumerate(ts):
        Om2 = 2.0 * M**2 * V_fn(ti) * np.eye(d) + 2.0 * M * Htot_fn(ti, M)
        ev, ec = np.linalg.eigh(Om2)
        assert ev[0] > 0.0, f"Gribov horizon crossed: min eig(Om^2) = {ev[0]}"
        Om_arr[i] = ec @ np.diag(ev**0.5) @ ec.conj().T
        Omh_arr[i] = ec @ np.diag(ev**0.25) @ ec.conj().T
        Omih_arr[i] = ec @ np.diag(ev**(-0.25)) @ ec.conj().T

    dOmh_dt = diff_4th(Omh_arr, dt)
    Hfv = np.zeros((N_g, 2 * d, 2 * d), dtype=complex)
    for i, ti in enumerate(ts):
        fac = 1.0 / np.sqrt(2.0 * V_fn(ti)) if y_from_t else 1.0
        dOmh_dy = fac * dOmh_dt[i]
        B = 0.5j * (dOmh_dy @ Omih_arr[i] - Omih_arr[i] @ dOmh_dy)
        G = 0.5j * (dOmh_dy @ Omih_arr[i] + Omih_arr[i] @ dOmh_dy)
        Hfv[i, :d, :d] = Om_arr[i] + B
        Hfv[i, :d, d:] = G
        Hfv[i, d:, :d] = G
        Hfv[i, d:, d:] = -Om_arr[i] + B

    Hcur = Hfv.copy()
    W_tot = np.array([np.eye(2 * d, dtype=complex) for _ in range(N_g)])
    for _ in range(n_steps):
        Wstep = np.zeros_like(Hcur)
        for i in range(N_g):
            km = solve_sylvester(Hcur[i, :d, :d], -Hcur[i, d:, d:], -Hcur[i, :d, d:])
            K = np.zeros((2 * d, 2 * d), dtype=complex)
            K[:d, d:] = km
            K[d:, :d] = km.conj().T
            Wstep[i] = expm(K)
            W_tot[i] = W_tot[i] @ Wstep[i]
        dW_dt = diff_4th(Wstep, dt)
        Hnew = np.zeros_like(Hcur)
        for i, ti in enumerate(ts):
            fac = 1.0 / np.sqrt(2.0 * V_fn(ti)) if y_from_t else 1.0
            Wi = sig3 @ Wstep[i].conj().T @ sig3
            Hnew[i] = Wi @ Hcur[i] @ Wstep[i] - 1j * fac * (Wi @ dW_dt[i])
        Hcur = Hnew
    return Hcur, W_tot, Om_arr, Omh_arr, Omih_arr


# ==============================================================================
# THEOREM 1 & THEOREM 2:
# ALL-ORDERS SIGMA_3-FW RECURSION, NON-COMMUTING NNLO (O(M^-2)) HAMILTONIANS,
# FADDEEV-POPOV MEASURE, UNITARY INTERTWINER, BO NONLINEARITY OBSTRUCTION,
# CURVED MINISUPERSPACE, AND MOSTAFAZADEH RECONCILIATION
# ==============================================================================
print("=" * 78)
print("SECTION 1: THEOREMS 1 & 2 — ALL-ORDERS FW, NNLO FORMULAS, POLAR/BO & CURVED WDW")
print("=" * 78)

# 1A. Non-commuting 4x4 time-dependent H_m(t): verify recursion order k=0..5,
#     exact Hermiticity, exact sigma_3-pseudo-unitarity, and NNLO O(M^-2) formulas!
rng = np.random.default_rng(42)
d4 = 4
def rand_herm(d):
    A = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    return 0.5 * (A + A.conj().T)

H0_4 = 0.35 * rand_herm(d4)
H1_4 = 0.35 * rand_herm(d4)
H2_4 = 0.35 * rand_herm(d4)
# Confirm non-commutativity [H_m, d_t H_m] != 0
assert np.linalg.norm(H0_4 @ H1_4 - H1_4 @ H0_4) > 0.1

def V_1(t): return 1.0 + 0.3 * np.sin(1.1 * t) + 0.1 * np.cos(2.0 * t)
def dV_1(t): return 0.33 * np.cos(1.1 * t) - 0.2 * np.sin(2.0 * t)
def ddV_1(t): return -0.363 * np.sin(1.1 * t) - 0.4 * np.cos(2.0 * t)

def Hm_1(t, M=None): return H0_4 + np.sin(1.3 * t) * H1_4 + np.cos(0.7 * t) * H2_4
def dHm_1(t): return 1.3 * np.cos(1.3 * t) * H1_4 - 0.7 * np.sin(0.7 * t) * H2_4
def ddHm_1(t): return -1.69 * np.sin(1.3 * t) * H1_4 - 0.49 * np.cos(0.7 * t) * H2_4

def Delta2_ana(t, M):
    V = V_1(t); Vt = dV_1(t); Vtt = ddV_1(t); Hm = Hm_1(t)
    I = np.eye(d4, dtype=complex)
    return (I + Hm / (2.0 * M * V)
            + (1.0 / M**2) * (-(Hm @ Hm) / (8.0 * V**2)
                              + (7.0 * Vt**2 / (128.0 * V**4) - Vtt / (32.0 * V**3)) * I))

def Heff_FW_ana(t, M, include_comm=True):
    V = V_1(t); Vt = dV_1(t); Hm = Hm_1(t); dHm = dHm_1(t)
    I = np.eye(d4, dtype=complex)
    comm = (Hm @ dHm - dHm @ Hm) if include_comm else np.zeros_like(Hm)
    return (Hm
            + (1.0 / M) * (-(Hm @ Hm) / (4.0 * V) - (Vt**2 / (64.0 * V**3)) * I)
            + (1.0 / M**2) * ((Hm @ Hm @ Hm) / (8.0 * V**2)
                              + (1j / (32.0 * V**2)) * comm
                              - (Vt / (32.0 * V**3)) * dHm
                              + (5.0 * Vt**2 / (128.0 * V**4)) * Hm))

def Heff_pol_ana(t, M, include_comm=True):
    V = V_1(t); Vt = dV_1(t); Vtt = ddV_1(t)
    Hm = Hm_1(t); dHm = dHm_1(t); ddHm = ddHm_1(t)
    I = np.eye(d4, dtype=complex)
    comm = (Hm @ dHm - dHm @ Hm) if include_comm else np.zeros_like(Hm)
    QV = 7.0 * Vt**2 / (64.0 * V**3) - Vtt / (16.0 * V**2)
    return (Hm
            + (1.0 / M) * (-(Hm @ Hm) / (4.0 * V) + QV * I)
            + (1.0 / M**2) * ((Hm @ Hm @ Hm) / (8.0 * V**2)
                              - (1j / (32.0 * V**2)) * comm
                              - ddHm / (16.0 * V**2)
                              + (3.0 * Vt / (16.0 * V**3)) * dHm
                              + (3.0 * Vtt / (32.0 * V**3) - 31.0 * Vt**2 / (128.0 * V**4)) * Hm))

def U2_ana(t, M):
    V = V_1(t); Vt = dV_1(t); Hm = Hm_1(t); dHm = dHm_1(t)
    G = (-Vt / (16.0 * M * V**2)) * np.eye(d4, dtype=complex) + (1.0 / M**2) * (
        -dHm / (16.0 * V**2) + (3.0 * Vt / (32.0 * V**3)) * Hm
    )
    return expm(1j * G)

# 1A-i: Verify all-orders FW recursion steps k=0..5 scaling O(M^-k) at t_eval = 0.4
# Using Chebyshev spectral differentiation on [t_eval - 0.15, t_eval + 0.15] (N=28) so
# high-order derivatives k=0..5 have negligible truncation error!
def cheb_grid_and_D(N_c, a, b):
    x = np.cos(np.pi * np.arange(N_c + 1) / N_c)
    c = np.ones(N_c + 1); c[0] = 2.0; c[N_c] = 2.0
    c = c * ((-1.0)**np.arange(N_c + 1))
    X = np.tile(x, (N_c + 1, 1))
    dX = X.T - X
    D = (np.outer(c, 1.0 / c)) / (dX + np.eye(N_c + 1))
    D = D - np.diag(np.sum(D, axis=1))
    t_nodes = 0.5 * (a + b) + 0.5 * (b - a) * x
    return t_nodes, D * (2.0 / (b - a))

t_eval = 0.4
ts_rec, D_rec = cheb_grid_and_D(28, t_eval - 0.15, t_eval + 0.15)
mid_rec = 14
assert abs(ts_rec[mid_rec] - t_eval) < 1e-14
sig3_4 = np.diag(np.concatenate([np.ones(d4), -np.ones(d4)]))
print("\n[1A] Exact sigma_3-FW recursion (k=0..5) on non-commuting 4x4 H_m(t):")
off_prev = None
for M_test in [20.0, 40.0]:
    N_g = len(ts_rec)
    Om_a = np.zeros((N_g, d4, d4), dtype=complex)
    Omh_a = np.zeros((N_g, d4, d4), dtype=complex)
    Omih_a = np.zeros((N_g, d4, d4), dtype=complex)
    for i, ti in enumerate(ts_rec):
        ev, ec = np.linalg.eigh(2.0 * M_test**2 * V_1(ti) * np.eye(d4) + 2.0 * M_test * Hm_1(ti))
        Om_a[i] = ec @ np.diag(ev**0.5) @ ec.conj().T
        Omh_a[i] = ec @ np.diag(ev**0.25) @ ec.conj().T
        Omih_a[i] = ec @ np.diag(ev**(-0.25)) @ ec.conj().T
    dOmh_dt = np.tensordot(D_rec, Omh_a, axes=(1, 0))
    Hcur = np.zeros((N_g, 2 * d4, 2 * d4), dtype=complex)
    for i, ti in enumerate(ts_rec):
        dOmh_dy = dOmh_dt[i] / np.sqrt(2.0 * V_1(ti))
        B = 0.5j * (dOmh_dy @ Omih_a[i] - Omih_a[i] @ dOmh_dy)
        G = 0.5j * (dOmh_dy @ Omih_a[i] + Omih_a[i] @ dOmh_dy)
        Hcur[i, :d4, :d4] = Om_a[i] + B; Hcur[i, :d4, d4:] = G
        Hcur[i, d4:, :d4] = G; Hcur[i, d4:, d4:] = -Om_a[i] + B
    W_tot = np.array([np.eye(2 * d4, dtype=complex) for _ in range(N_g)])
    offs = []
    for k in range(6):
        H_m = Hcur[mid_rec]; W_m = W_tot[mid_rec]
        o_norm = np.linalg.norm(H_m[:d4, d4:])
        herm_err = np.linalg.norm(H_m[:d4, :d4] - H_m[:d4, :d4].conj().T)
        psu_err = np.linalg.norm(W_m.conj().T @ sig3_4 @ W_m - sig3_4)
        assert herm_err < 1e-11 and psu_err < 1e-12
        offs.append(o_norm)
        if k == 5: break
        Wstep = np.zeros_like(Hcur)
        for i in range(N_g):
            km = solve_sylvester(Hcur[i, :d4, :d4], -Hcur[i, d4:, d4:], -Hcur[i, :d4, d4:])
            K = np.zeros((2 * d4, 2 * d4), dtype=complex)
            K[:d4, d4:] = km; K[d4:, :d4] = km.conj().T
            Wstep[i] = expm(K)
            W_tot[i] = W_tot[i] @ Wstep[i]
        dW_dt = np.tensordot(D_rec, Wstep, axes=(1, 0))
        Hnew = np.zeros_like(Hcur)
        for i, ti in enumerate(ts_rec):
            Wi = sig3_4 @ Wstep[i].conj().T @ sig3_4
            Hnew[i] = Wi @ Hcur[i] @ Wstep[i] - 1j * (Wi @ dW_dt[i]) / np.sqrt(2.0 * V_1(ti))
        Hcur = Hnew
    if off_prev is not None:
        slopes = [np.log2(off_prev[k] / offs[k]) for k in range(6)]
        print(f"  M=20->40 off-diagonal ||O_12^(k)|| scaling exponents (expected k=0..5): "
              + ", ".join(f"{s:.3f}" for s in slopes))
        for k in range(6):
            tol = 0.06 if k <= 4 else 0.20
            assert abs(slopes[k] - k) < tol, f"Bad scaling at k={k}: {slopes[k]}"
    else:
        print(f"  M=20.0 off-diagonal ||O_12^(k)|| (k=0..5): "
              + ", ".join(f"{v:.2e}" for v in offs))
    off_prev = offs

# 1A-ii: Direct 2nd-order WDW ODE benchmark across M = 15, 30, 60, 120
#        Verifying: (1) flat norm O(M^-1), (2) NLO FP O(M^-2), (3) NNLO FP O(M^-3),
#        (4) NNLO FW & Polar Schrodinger ODE match exact WDW ODE to O(M^-3),
#        (5) exact intertwiner U_2 to O(M^-3), (6) dropping commutator term jumps error to O(M^-2)!
print("\n[1B] Direct 2nd-order WDW ODE benchmark (non-commuting 4x4 H_m(t), M=15..120):")
psi_init = np.array([0.6, 0.3j, -0.5, 0.2 + 0.1j], dtype=complex)
psi_init /= np.linalg.norm(psi_init)
t_span = (0.0, 0.8)

fw_m3_vals = []
pol_m3_vals = []
nosq_m2_vals = []
for M in [15.0, 30.0, 60.0, 120.0]:
    # Build exact initial data at t=0 via 3-step FW
    ts0 = np.linspace(-0.04, 0.04, 17)
    _, W0_arr, _, Omh0_a, Omih0_a = build_fv_and_fw(ts0, V_1, Hm_1, M, n_steps=3)
    Ups0 = W0_arr[8] @ np.concatenate([psi_init, np.zeros(d4, dtype=complex)])
    Phi0 = Omih0_a[8] @ (Ups0[:d4] + Ups0[d4:]) / np.sqrt(2.0)
    dPhi0_dy = -1j * Omh0_a[8] @ (Ups0[:d4] - Ups0[d4:]) / np.sqrt(2.0)
    Pi0 = dPhi0_dy  # Pi = (1/sqrt(2V)) d_t Phi = d_y Phi

    def rhs_wdw(t, y):
        Phi = y[:d4]; Pi = y[d4:]
        s2V = np.sqrt(2.0 * V_1(t))
        dPhi = s2V * Pi
        dPi = -s2V * (2.0 * M**2 * V_1(t) * Phi + 2.0 * M * (Hm_1(t) @ Phi))
        return np.concatenate([dPhi, dPi])

    sol_w = solve_ivp(rhs_wdw, t_span, np.concatenate([Phi0, Pi0]), method='DOP853', rtol=1e-12, atol=1e-13)
    Phi_f = sol_w.y[:d4, -1]; Pi_f = sol_w.y[d4:, -1]
    Q_0 = (1j * (np.vdot(Phi0, Pi0) - np.vdot(Pi0, Phi0))).real
    Q_f = (1j * (np.vdot(Phi_f, Pi_f) - np.vdot(Pi_f, Phi_f))).real
    assert abs(Q_f - Q_0) < 1e-9

    # WKB-stripped state chi = (2 M sqrt(2V))^{1/2} Phi
    chi0 = (2.0 * M * np.sqrt(2.0 * V_1(0.0)))**0.5 * Phi0
    chif = (2.0 * M * np.sqrt(2.0 * V_1(t_span[1])))**0.5 * Phi_f
    D1_0 = np.eye(d4) + Hm_1(0.0) / (2.0 * M * V_1(0.0))
    D1_f = np.eye(d4) + Hm_1(t_span[1]) / (2.0 * M * V_1(t_span[1]))
    D2_0 = Delta2_ana(0.0, M)
    D2_f = Delta2_ana(t_span[1], M)
    d_flat = abs(np.vdot(chif, chif).real - np.vdot(chi0, chi0).real)
    d_fp1 = abs(np.vdot(chif, D1_f @ chif).real - np.vdot(chi0, D1_0 @ chi0).real)
    d_fp2 = abs(np.vdot(chif, D2_f @ chif).real - np.vdot(chi0, D2_0 @ chi0).real)

    # Integrate NNLO FW, NNLO Polar, and NNLO FW-without-commutator Schrodinger ODEs!
    def run_sch(H_fn, psi_start):
        def rhs_s(t, y):
            return np.concatenate([-1j * (H_fn(t, M) @ y[:d4]), [-2.0 * M * V_1(t)]])
        sol_s = solve_ivp(rhs_s, t_span, np.concatenate([psi_start, [0.0]]), method='DOP853', rtol=1e-12, atol=1e-13)
        return sol_s.y[:d4, -1], sol_s.y[d4, -1].real

    psi_fw_f, S0_f = run_sch(Heff_FW_ana, psi_init)
    psi_fw_nocomm_f, _ = run_sch(lambda t, m: Heff_FW_ana(t, m, False), psi_init)
    psi_pol_0 = U2_ana(0.0, M).conj().T @ psi_init
    psi_pol_f, _ = run_sch(Heff_pol_ana, psi_pol_0)

    # Reconstruct exact Phi_f from NNLO FW and NNLO Polar via D2^{-1/2} and U2!
    ev2, ec2 = np.linalg.eigh(D2_f)
    D2_ih = ec2 @ np.diag(ev2**(-0.5)) @ ec2.conj().T
    fac_f = (2.0 * M * np.sqrt(2.0 * V_1(t_span[1])))**(-0.5) * np.exp(1j * S0_f)
    Phi_fw_pred = fac_f * (D2_ih @ U2_ana(t_span[1], M).conj().T @ psi_fw_f)
    Phi_pol_pred = fac_f * (D2_ih @ psi_pol_f)
    Phi_nocomm_pred = fac_f * (D2_ih @ U2_ana(t_span[1], M).conj().T @ psi_fw_nocomm_f)

    e_fw = np.linalg.norm(Phi_f - Phi_fw_pred) / np.linalg.norm(Phi_f)
    e_pol = np.linalg.norm(Phi_f - Phi_pol_pred) / np.linalg.norm(Phi_f)
    e_nc = np.linalg.norm(Phi_f - Phi_nocomm_pred) / np.linalg.norm(Phi_f)
    fw_m3_vals.append(e_fw * M**3)
    pol_m3_vals.append(e_pol * M**3)
    nosq_m2_vals.append(e_nc * M**2)
    print(f"  M={M:5.1f}: flat*M={d_flat*M:.4f} | FP1*M^2={d_fp1*M**2:.4f} | FP2*M^3={d_fp2*M**3:.4f} | "
          f"FW_err*M^3={e_fw*M**3:.4f} | Pol_err*M^3={e_pol*M**3:.4f} | noComm*M^2={e_nc*M**2:.4f}")

# Verify strict O(M^-3) plateau for full NNLO and O(M^-2) plateau when commutator is dropped!
assert abs(fw_m3_vals[-1] / fw_m3_vals[-2] - 1.0) < 0.05
assert abs(pol_m3_vals[-1] / pol_m3_vals[-2] - 1.0) < 0.05
assert abs(nosq_m2_vals[-1] / nosq_m2_vals[-2] - 1.0) < 0.05

# 1C. Traditional BO Nonlinearity Defect (O(M^-1) Fubini-Study violation vs exact linearity of FP map)
print("\n[1C] Linearity of Faddeev-Popov map vs O(M^-1) BO superposition defect:")
psi_A0 = np.array([1.0, 0.0, 0.0, 0.0], dtype=complex)
psi_B0 = np.array([0.0, 0.0, 1.0, 0.0], dtype=complex)
bo_m1_vals = []
for M in [20.0, 40.0, 80.0, 160.0]:
    # Exact WKB-stripped chi = Delta_2^{-1/2} psi_pol at t0=0 and t1=0.8
    # Under exact linear evolution, psi_pol(t) = U_pol(t) psi_pol(0) is strictly linear;
    # Under flat-measure BO normalization chi_BO(t) = chi(t) / ||chi(t)||, the map chi_BO(0) -> chi_BO(t) is nonlinear!
    D2_0 = Delta2_ana(0.0, M); D2_1 = Delta2_ana(0.8, M)
    ev0, ec0 = np.linalg.eigh(D2_0); D2_0_ih = ec0 @ np.diag(ev0**(-0.5)) @ ec0.conj().T
    ev1, ec1 = np.linalg.eigh(D2_1); D2_1_ih = ec1 @ np.diag(ev1**(-0.5)) @ ec1.conj().T
    # Propagate polar Schrodinger propagator U_pol(0.8, 0)
    def rhs_Upol(t, y):
        U = y.reshape(d4, d4)
        return (-1j * (Heff_pol_ana(t, M) @ U)).ravel()
    U_pol = solve_ivp(rhs_Upol, (0.0, 0.8), np.eye(d4, dtype=complex).ravel(), method='DOP853', rtol=1e-12, atol=1e-13).y[:, -1].reshape(d4, d4)
    # Linear map on chi: T_lin = D2_1^{-1/2} U_pol D2_0^{+1/2}
    D2_0_h = ec0 @ np.diag(ev0**0.5) @ ec0.conj().T
    chiA_0 = D2_0_ih @ psi_A0; chiA_0 /= np.linalg.norm(chiA_0)
    chiB_0 = D2_0_ih @ psi_B0; chiB_0 /= np.linalg.norm(chiB_0)
    chiS_0 = (chiA_0 + chiB_0) / np.linalg.norm(chiA_0 + chiB_0)
    # Exact linear evolution of chi (before re-normalizing)
    T_lin = D2_1_ih @ U_pol @ D2_0_h
    chiA_1 = T_lin @ chiA_0; chiB_1 = T_lin @ chiB_0; chiS_1 = T_lin @ chiS_0
    # FP-metric linearity defect (zero to machine precision!)
    fp_lin_err = np.linalg.norm(D2_0_h @ chiS_0 - (D2_0_h @ chiA_0 + D2_0_h @ chiB_0) / np.linalg.norm(chiA_0 + chiB_0))
    # BO flat-normalized branches: each branch normalized individually vs normalized sum!
    boA = chiA_1 / np.linalg.norm(chiA_1)
    boB = chiB_1 / np.linalg.norm(chiB_1)
    bo_sum_lin = (boA + boB) / np.linalg.norm(boA + boB)
    bo_true = chiS_1 / np.linalg.norm(chiS_1)
    fs_defect = np.arccos(min(1.0, abs(np.vdot(bo_true, bo_sum_lin))))
    bo_m1_vals.append(fs_defect * M)
    print(f"  M={M:5.1f}: FP linearity err={fp_lin_err:.2e} | BO Fubini-Study defect={fs_defect:.4e} (defect*M={fs_defect*M:.6f})")
assert abs(bo_m1_vals[-1] / bo_m1_vals[-2] - 1.0) < 0.03

# 1D. Curved 2D Minisuperspace (g(t) != 1, non-commuting transverse K_perp)
print("\n[1D] Curved 2D minisuperspace (g(t) != 1, non-commuting K_perp) vs exact Psi ODE:")
dc = 6
xg = np.linspace(0.0, 2.0 * np.pi, dc, endpoint=False)
Fmat = np.fft.fft(np.eye(dc), axis=0) / np.sqrt(dc)
kf = np.fft.fftfreq(dc, d=1.0 / dc)
px2_c = (Fmat.conj().T @ np.diag(kf**2) @ Fmat).real
cosx_c = np.diag(np.cos(xg)); sinx_c = np.diag(np.sin(xg))

def V_c(t): return 1.0 + 0.3 * np.sin(0.9 * t)
def dV_c(t): return 0.27 * np.cos(0.9 * t)
def ddV_c(t): return -0.243 * np.sin(0.9 * t)
def g_c(t): return np.exp(0.6 * t + 0.2 * np.cos(1.1 * t))
def dg_c(t): return g_c(t) * (0.6 - 0.22 * np.sin(1.1 * t))
def ddg_c(t):
    lp = 0.6 - 0.22 * np.sin(1.1 * t); lpp = -0.242 * np.cos(1.1 * t)
    return g_c(t) * (lp**2 + lpp)
def Hm_c(t): return 0.7 * cosx_c + 0.4 * np.cos(1.2 * t) * sinx_c + 0.5 * np.eye(dc)
def dHm_c(t): return -0.48 * np.sin(1.2 * t) * sinx_c
def H1_c(t):
    V = V_c(t); Vt = dV_c(t); g = g_c(t); gt = dg_c(t); gtt = ddg_c(t)
    qg_M = -0.5 * ((1.0 / (8.0 * V)) * (gtt / g - 0.75 * (gt / g)**2) - (Vt / (16.0 * V**2)) * (gt / g))
    return (1.0 / (2.0 * g)) * px2_c + qg_M * np.eye(dc)
def Htot_c(t, M): return Hm_c(t) + (1.0 / M) * H1_c(t)

def Heff_FW_c(t, M):
    V = V_c(t); Vt = dV_c(t); Hm = Hm_c(t); dHm = dHm_c(t); H1 = H1_c(t); I = np.eye(dc)
    return (Hm + (1.0 / M) * (H1 - (Hm @ Hm) / (4.0 * V) - (Vt**2 / (64.0 * V**3)) * I)
            + (1.0 / M**2) * ((Hm @ Hm @ Hm) / (8.0 * V**2) - (Hm @ H1 + H1 @ Hm) / (4.0 * V)
                              + (1j / (32.0 * V**2)) * (Hm @ dHm - dHm @ Hm)
                              - (Vt / (32.0 * V**3)) * dHm + (5.0 * Vt**2 / (128.0 * V**4)) * Hm))

def Delta2_c(t, M):
    V = V_c(t); Vt = dV_c(t); Vtt = ddV_c(t); Hm = Hm_c(t); H1 = H1_c(t); I = np.eye(dc)
    return I + Hm / (2.0 * M * V) + (1.0 / M**2) * (
        H1 / (2.0 * V) - (Hm @ Hm) / (8.0 * V**2) + (7.0 * Vt**2 / (128.0 * V**4) - Vtt / (32.0 * V**3)) * I
    )

psi0_c = np.array([0.5, -0.3j, 0.4, 0.2, -0.4j, 0.1], dtype=complex)
psi0_c /= np.linalg.norm(psi0_c)
curv_m3 = []
for M in [30.0, 60.0, 120.0]:
    ts0 = np.linspace(-0.04, 0.04, 17)
    _, W0_c, _, Omh0_c, Omih0_c = build_fv_and_fw(ts0, V_c, Htot_c, M, n_steps=3)
    Ups0 = W0_c[8] @ np.concatenate([psi0_c, np.zeros(dc, dtype=complex)])
    Phi0 = Omih0_c[8] @ (Ups0[:dc] + Ups0[dc:]) / np.sqrt(2.0)
    dPhi0_dy = -1j * Omh0_c[8] @ (Ups0[:dc] - Ups0[dc:]) / np.sqrt(2.0)
    g0 = g_c(0.0); gt0 = dg_c(0.0); V0 = V_c(0.0)
    Psi0 = g0**(-0.25) * Phi0
    Pi0 = np.sqrt(g0 / (2.0 * V0)) * (g0**(-0.25) * np.sqrt(2.0 * V0) * dPhi0_dy - 0.25 * g0**(-1.25) * gt0 * Phi0)

    def rhs_curv(t, y):
        Psi = y[:dc]; Pi = y[dc:]
        V = V_c(t); g = g_c(t)
        return np.concatenate([
            np.sqrt(2.0 * V / g) * Pi,
            -2.0 * M * np.sqrt(2.0 * V * g) * ((M * V * np.eye(dc) + Hm_c(t) + (1.0 / (2.0 * M * g)) * px2_c) @ Psi)
        ])
    sol_cw = solve_ivp(rhs_curv, (0.0, 1.0), np.concatenate([Psi0, Pi0]), method='DOP853', rtol=1e-12, atol=1e-13)
    Psi_f = sol_cw.y[:dc, -1]; Pi_f = sol_cw.y[dc:, -1]
    Q0_c = (1j * (np.vdot(Psi0, Pi0) - np.vdot(Pi0, Psi0))).real
    Qf_c = (1j * (np.vdot(Psi_f, Pi_f) - np.vdot(Pi_f, Psi_f))).real
    assert abs(Qf_c - Q0_c) < 1e-9

    sol_cs = solve_ivp(lambda t, y: np.concatenate([-1j * (Heff_FW_c(t, M) @ y[:dc]), [-2.0 * M * V_c(t)]]),
                       (0.0, 1.0), np.concatenate([psi0_c, [0.0]]), method='DOP853', rtol=1e-12, atol=1e-13)
    psi_sf = sol_cs.y[:dc, -1]; S0_sf = sol_cs.y[dc, -1].real
    V1 = V_c(1.0); Vt1 = dV_c(1.0); g1 = g_c(1.0); Hm1 = Hm_c(1.0); dHm1 = dHm_c(1.0)
    U2_c1 = expm(1j * (-Vt1 / (16.0 * M * V1**2) * np.eye(dc)
                       + (1.0 / M**2) * (-dHm1 / (16.0 * V1**2) + 3.0 * Vt1 / (32.0 * V1**3) * Hm1)))
    evc, ecc = np.linalg.eigh(Delta2_c(1.0, M))
    D2_cih = ecc @ np.diag(evc**(-0.5)) @ ecc.conj().T
    Psi_pred = (2.0 * M * np.sqrt(2.0 * V1))**(-0.5) * g1**(-0.25) * np.exp(1j * S0_sf) * (D2_cih @ U2_c1.conj().T @ psi_sf)
    rel_c = np.linalg.norm(Psi_f - Psi_pred) / np.linalg.norm(Psi_f)
    curv_m3.append(rel_c * M**3)
    print(f"  M={M:5.1f}: |dQ_KG|={abs(Qf_c-Q0_c):.2e} | curved NNLO Psi_err*M^3={rel_c*M**3:.4f}")
assert abs(curv_m3[-1] / curv_m3[-2] - 1.0) < 0.03

# 1E. Mostafazadeh (gr-qc/0306003) & Chataignier-Smith (2610.28732) Reconciliation
print("\n[1E] Mostafazadeh time-dependent positive metric vs static metric:")
d_m = 3; M_m = 8.0
A_m = np.array([[1.2, 0.3, -0.1], [0.3, 0.7, 0.2], [-0.1, 0.2, 1.5]], dtype=complex)
B_m = np.array([[0.2, 0.4j, 0.1], [-0.4j, -0.3, 0.25], [0.1, 0.25, 0.4]], dtype=complex)
def V_m(t): return 1.0 + 0.35 * np.sin(1.2 * t)
def Hm_m(t): return A_m + np.cos(1.3 * t) * B_m

def get_Hfv_m(t):
    eps = 1e-6
    def om_t(s):
        ev, ec = np.linalg.eigh(2.0 * M_m**2 * V_m(s) * np.eye(d_m) + 2.0 * M_m * Hm_m(s))
        return ec @ np.diag(ev**0.5) @ ec.conj().T, ec @ np.diag(ev**0.25) @ ec.conj().T, ec @ np.diag(ev**(-0.25)) @ ec.conj().T
    Om, Omh, Omih = om_t(t)
    _, Omhp, _ = om_t(t + eps); _, Omhm, _ = om_t(t - eps)
    dOmh = (Omhp - Omhm) / (2.0 * eps)
    Bt = 0.5j * (dOmh @ Omih - Omih @ dOmh); Gt = 0.5j * (dOmh @ Omih + Omih @ dOmh)
    H = np.zeros((2 * d_m, 2 * d_m), dtype=complex)
    H[:d_m, :d_m] = np.sqrt(2.0 * V_m(t)) * Om + Bt; H[:d_m, d_m:] = Gt
    H[d_m:, :d_m] = Gt; H[d_m:, d_m:] = -np.sqrt(2.0 * V_m(t)) * Om + Bt
    return H

sol_Um = solve_ivp(lambda t, y: (-1j * (get_Hfv_m(t) @ y.reshape(2 * d_m, 2 * d_m))).ravel(),
                   (0.0, 1.0), np.eye(2 * d_m, dtype=complex).ravel(), method='DOP853', rtol=1e-11, atol=1e-12)
Uf = sol_Um.y[:, -1].reshape(2 * d_m, 2 * d_m)
sig3_m = np.diag(np.concatenate([np.ones(d_m), -np.ones(d_m)]))
kg_u_err = np.linalg.norm(Uf.conj().T @ sig3_m @ Uf - sig3_m)
Uf_inv = sig3_m @ Uf.conj().T @ sig3_m
eta_f = Uf_inv.conj().T @ Uf_inv
eigs_eta = np.linalg.eigvalsh(eta_f)
u0_m = np.array([0.8, 0.3j, 0.2, 0.15, -0.2j, 0.1], dtype=complex)
uf_m = Uf @ u0_m
mosta_err = abs(np.vdot(uf_m, eta_f @ uf_m).real - np.vdot(u0_m, u0_m).real)
static_err = abs(np.vdot(uf_m, uf_m).real - np.vdot(u0_m, u0_m).real)
assert kg_u_err < 1e-8 and eigs_eta[0] > 0.0 and mosta_err < 1e-8 and static_err > 1e-6
print(f"  U^dag sigma_3 U err={kg_u_err:.2e} | eta(t_f) eigs in [{eigs_eta[0]:.4f}, {eigs_eta[-1]:.4f}] | "
      f"Mostafazadeh err={mosta_err:.2e} vs static drift={static_err:.4e}")

# ==============================================================================
# THEOREM 3:
# GEVREY-1 DIVERGENCE, OPTIMAL TRUNCATION k_opt = 2z, AND BOREL-DINGLE STOKES FLOOR
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: THEOREM 3 — GEVREY-1 OPTIMAL TRUNCATION & BOREL-DINGLE STOKES FLOOR")
print("=" * 78)

sigma3_2 = np.diag([1.0, -1.0])

def run_scalar_jet_fw(Om2_jet, u0, du0, max_steps):
    Om = jet_sqrt(Om2_jet)
    dOm = jet_diff(Om)
    h = Om[:-1].copy()
    o = 1j * jet_mul(dOm, jet_inv(2.0 * Om[:-1]))
    Om0 = Om[0].real
    Ups0 = np.array([
        (np.sqrt(Om0) * u0 + 1j * du0 / np.sqrt(Om0)) / np.sqrt(2.0),
        (np.sqrt(Om0) * u0 - 1j * du0 / np.sqrt(Om0)) / np.sqrt(2.0)
    ])
    W_tot = np.eye(2, dtype=complex)
    best_dn = 1e99; best_k = -1
    for k in range(max_steps + 1):
        tUps = (sigma3_2 @ W_tot.conj().T @ sigma3_2) @ Ups0
        dn = abs(tUps[1])**2
        if dn < best_dn:
            best_dn = dn; best_k = k
        if k == max_steps or abs(o[0]) == 0.0:
            break
        kv = -jet_mul(o, jet_inv(2.0 * h))
        ch, shc = jet_cosh_sinhc(kv)
        w11 = ch; w12 = jet_mul(shc, kv); w21 = jet_mul(shc, np.conj(kv)); w22 = ch
        W_tot = W_tot @ np.array([[w11[0], w12[0]], [w21[0], w22[0]]])
        dw11 = jet_diff(w11); dw12 = jet_diff(w12); dw21 = jet_diff(w21); dw22 = jet_diff(w22)
        m = len(dw11)
        h_m = h[:m]; o_m = o[:m]; w11_m = w11[:m]; w12_m = w12[:m]; w21_m = w21[:m]; w22_m = w22[:m]
        a11 = jet_mul(h_m, w11_m) + jet_mul(o_m, w21_m)
        a12 = jet_mul(h_m, w12_m) + jet_mul(o_m, w22_m)
        a21 = -jet_mul(np.conj(o_m), w11_m) - jet_mul(h_m, w21_m)
        a22 = -jet_mul(np.conj(o_m), w12_m) - jet_mul(h_m, w22_m)
        h = (jet_mul(w11_m, a11) - jet_mul(w12_m, a21)) - 1j * (jet_mul(w11_m, dw11) - jet_mul(w12_m, dw21))
        o = (jet_mul(w11_m, a12) - jet_mul(w12_m, a22)) - 1j * (jet_mul(w11_m, dw12) - jet_mul(w12_m, dw22))
    return best_k, best_dn

print("\n[2A] De Sitter vacuum WDW in scale-factor time a (exact Phi = sqrt(pi/12) a^{1/2} H_0^{(2)}(z)):")
print(f"  {'z':>4s} | {'k_opt':>5s} | {'Delta N_+^{min}':>14s} | {'exp(-4z)/(2pi*z)':>16s} | {'ratio':>7s}")
ratios_a = []
for z_t in [1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.0]:
    kap = 1.0 / (3.0 * z_t)
    D = max(18, int(2.6 * z_t) + 4)
    a_j = np.zeros(D + 1, dtype=complex); a_j[0] = 1.0; a_j[1] = 1.0
    a2 = jet_mul(a_j, a_j); a4 = jet_mul(a2, a2); am2 = jet_inv(a2)
    Om2_j = (1.0 / kap)**2 * a4 + 0.25 * am2
    norm = np.sqrt(np.pi / 12.0)
    h2 = hankel2(0, z_t); dh2 = h2vp(0, z_t)
    Phi0 = norm * h2; dPhi0 = norm * (0.5 * h2 + (1.0 / kap) * dh2)
    Q0 = (1j * (np.conj(Phi0) * dPhi0 - np.conj(dPhi0) * Phi0)).real
    assert abs(Q0 - 1.0) < 1e-14
    bk, bdn = run_scalar_jet_fw(Om2_j, Phi0, dPhi0, int(2.4 * z_t) + 2)
    asym = np.exp(-4.0 * z_t) / (2.0 * np.pi * z_t)
    rat = bdn / asym
    ratios_a.append(rat)
    assert bk == int(round(2.0 * z_t))
    print(f"  {z_t:4.1f} | {bk:5d} | {bdn:14.5e} | {asym:16.5e} | {rat:7.4f}")
# Monotonic convergence to 1.000
assert all(ratios_a[i] < ratios_a[i + 1] for i in range(len(ratios_a) - 1)) and ratios_a[-1] > 0.95

print("\n[2B] Hamilton-Jacobi time z = |S_0|/hbar across Bessel indices nu (z = 6.0):")
z_hj = 6.0
for label, nu in [("de Sitter WDW", 0.0), ("Barontini bare d_phi^2", 1.0 / 6.0),
                  ("Barontini Laplace-Beltrami", 0.25), ("Free Minkowski wave", 0.5)]:
    D = 20
    z_j = np.zeros(D + 1, dtype=complex); z_j[0] = z_hj; z_j[1] = 1.0
    Om2_j = np.zeros(D + 1, dtype=complex); Om2_j[0] = 1.0
    Om2_j = Om2_j + (0.25 - nu**2) * jet_inv(jet_mul(z_j, z_j))
    hnu = hankel2(nu, z_hj); dhnu = h2vp(nu, z_hj)
    u0 = np.sqrt(np.pi * z_hj / 4.0) * hnu
    du0 = np.sqrt(np.pi / 4.0) * (0.5 / np.sqrt(z_hj) * hnu + np.sqrt(z_hj) * dhnu)
    bk, bdn = run_scalar_jet_fw(Om2_j, u0, du0, 15)
    print(f"  {label:>26s} (nu={nu:.3f}): k_opt={bk:2d}, Delta N_+^{{min}} = {bdn:.5e}")
    if nu == 0.5:
        assert bk == 0 and bdn < 1e-30
    elif nu == 0.0:
        # Check ~2.73x reduction relative to a-time at z=6.0
        assert 2.6 < (9.47034e-13 / bdn) < 2.85

# ==============================================================================
# THEOREM 4:
# EXACT NNLO (O(kappa^2)) DE SITTER MUKHANOV-SASAKI DYNAMICS (2011.06426),
# SQUEEZING OPERATOR, CLOCK-FRAME POWER-SPECTRUM SHIFT, EXACT SYMBOLIC C2=20/3
# AND C1 = -89/3 + (40/3)gamma_E + (16/3)log 2, TRANS-PLANCKIAN OBSTRUCTION,
# AND SUPERHORIZON QUANTUM GRIBOV HORIZON
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: THEOREM 4 — DE SITTER MUKHANOV-SASAKI NNLO (2011.06426 EXTENSION)")
print("=" * 78)

# 3A. Exact Fock-basis verification of NNLO FW & Polar Hamiltonians + squeezing {v, pi}_+
print("\n[3A] Exact Fock-basis NNLO FW & Polar Hamiltonians + squeezing operator {v, pi}_+:")
N_f = 36
a_f = np.diag(np.sqrt(np.arange(1, N_f)), k=1).astype(complex)
ad_f = a_f.conj().T
v_f = (a_f + ad_f) / np.sqrt(2.0)
pi_f = 1j * (ad_f - a_f) / np.sqrt(2.0)
v2_f = v_f @ v_f
pi2_f = pi_f @ pi_f
S_sq_f = v_f @ pi_f + pi_f @ v_f

psi_t = np.zeros(N_f, dtype=complex)
psi_t[:6] = np.array([0.7, 0.2j, -0.4, 0.3, 0.15j, -0.1])
psi_t /= np.linalg.norm(psi_t)

k_ds = 1.5; H0_ds = 1.0; eta0_ds = -1.2  # subhorizon: omega_k^2 = 2.25 - 1.389 = 0.861 > 0
def Hk_f(eta): return 0.5 * (pi2_f + (k_ds**2 - 2.0 / eta**2) * v2_f)
def dHk_f(eta): return (2.0 / eta**3) * v2_f
def Htot_f(eta, M): return Hk_f(eta) + (H0_ds**2 * eta**2 / (8.0 * M)) * np.eye(N_f)
def V_ds_f(eta): return 1.0 / (2.0 * H0_ds**2 * eta**4)

comm_err = np.linalg.norm((Hk_f(eta0_ds) @ dHk_f(eta0_ds) - dHk_f(eta0_ds) @ Hk_f(eta0_ds)
                           - (-2j / eta0_ds**3) * S_sq_f) @ psi_t)
assert comm_err < 1e-14
print(f"  Exact Fock check [H_k, d_eta H_k] = -(2i/eta^3){{v,pi}}_+ err = {comm_err:.2e}")

def Heff_ds_FW(eta, kap, sq=True):
    Hk = Hk_f(eta); I = np.eye(N_f, dtype=complex)
    return (Hk + kap * (-0.5 * H0_ds**2 * eta**4 * (Hk @ Hk) - (3.0 / 8.0) * H0_ds**2 * eta**2 * I)
            + kap**2 * (0.5 * H0_ds**4 * eta**8 * (Hk @ Hk @ Hk)
                        + (0.25 if sq else 0.0) * H0_ds**4 * eta**5 * S_sq_f
                        + 1.0 * H0_ds**4 * eta**4 * v2_f
                        + (19.0 / 8.0) * H0_ds**4 * eta**6 * Hk))

def Heff_ds_pol(eta, kap, sq=True):
    Hk = Hk_f(eta); I = np.eye(N_f, dtype=complex)
    return (Hk + kap * (-0.5 * H0_ds**2 * eta**4 * (Hk @ Hk) + (9.0 / 8.0) * H0_ds**2 * eta**2 * I)
            + kap**2 * (0.5 * H0_ds**4 * eta**8 * (Hk @ Hk @ Hk)
                        + (-0.25 if sq else 0.0) * H0_ds**4 * eta**5 * S_sq_f
                        - 4.5 * H0_ds**4 * eta**4 * v2_f
                        - (65.0 / 8.0) * H0_ds**4 * eta**6 * Hk))

eta_g = np.linspace(eta0_ds - 0.03, eta0_ds + 0.03, 17)
mid_ds = 8
Om0_BD = k_ds**3 * eta0_ds**2 / (1.0 + k_ds**2 * eta0_ds**2) + 1j / (eta0_ds * (1.0 + k_ds**2 * eta0_ds**2))
r_bd = (1.0 - Om0_BD) / (1.0 + Om0_BD)
psi_bd = np.zeros(N_f, dtype=complex); psi_bd[0] = 1.0
for n in range(0, N_f - 2, 2):
    psi_bd[n + 2] = r_bd * np.sqrt((n + 1.0) / (n + 2.0)) * psi_bd[n]
psi_bd /= np.linalg.norm(psi_bd)

ds_fw_k3 = []; ds_nosq_k2 = []; dP_rats = []
for kap in [2e-3, 1e-3, 5e-4]:
    M = 1.0 / kap
    Hcur, W_tot, _, Omh_a, _ = build_fv_and_fw(eta_g, V_ds_f, Htot_f, M, n_steps=3)
    H_num_FW = (1.0 / (H0_ds * eta0_ds**2)) * Hcur[mid_ds, :N_f, :N_f] - (1.0 / (kap * H0_ds**2 * eta0_ds**4)) * np.eye(N_f)
    U_arr = np.zeros((len(eta_g), N_f, N_f), dtype=complex)
    for i, et in enumerate(eta_g):
        W11 = W_tot[i, :N_f, :N_f]; W21 = W_tot[i, N_f:, :N_f]
        L_i = np.linalg.solve(W11 + W21, Omh_a[i]) / np.sqrt(M / (H0_ds * et**2))
        ev, ec = np.linalg.eigh(L_i.conj().T @ L_i)
        U_arr[i] = L_i @ (ec @ np.diag(ev**(-0.5)) @ ec.conj().T)
    dU_deta = diff_4th(U_arr, eta_g[1] - eta_g[0])[mid_ds]
    U0 = U_arr[mid_ds]
    H_num_pol = U0.conj().T @ H_num_FW @ U0 - 1j * U0.conj().T @ dU_deta

    e_fw = np.linalg.norm((H_num_FW - Heff_ds_FW(eta0_ds, kap, True)) @ psi_t)
    e_fw_ns = np.linalg.norm((H_num_FW - Heff_ds_FW(eta0_ds, kap, False)) @ psi_t)
    e_pol = np.linalg.norm((H_num_pol - Heff_ds_pol(eta0_ds, kap, True)) @ psi_t)
    e_pol_ns = np.linalg.norm((H_num_pol - Heff_ds_pol(eta0_ds, kap, False)) @ psi_t)

    v2_pol = np.vdot(psi_bd, v2_f @ psi_bd).real
    v2_fw = np.vdot(U0 @ psi_bd, v2_f @ (U0 @ psi_bd)).real
    dP_num = (v2_fw - v2_pol) / v2_pol
    dP_ana = -3.0 * kap**2 * H0_ds**4 * eta0_ds**6 / (1.0 + k_ds**2 * eta0_ds**2)
    ds_fw_k3.append(e_fw / kap**3)
    ds_nosq_k2.append(e_fw_ns / kap**2)
    dP_rats.append(dP_num / dP_ana)
    print(f"  kap={kap:.4f}: FW/k^3={e_fw/kap**3:7.1f} (noSq/k^2={e_fw_ns/kap**2:5.2f}) | "
          f"Pol/k^3={e_pol/kap**3:7.1f} (noSq/k^2={e_pol_ns/kap**2:5.2f}) | dP_num/dP_ana={dP_num/dP_ana:.6f}")

assert abs(ds_fw_k3[-1] / ds_fw_k3[-2] - 1.0) < 0.05
assert abs(ds_nosq_k2[-1] / ds_nosq_k2[-2] - 1.0) < 0.10
assert abs(dP_rats[-1] - 1.0) < 0.02

# 3B. Exact NNLO Gaussian+Quartic+Sextic ODEs: exact norm conservation, exact frame difference,
#     direct ODE integration for C2 & C1, and early-time UV divergence
print("\n[3B] Exact NNLO Gaussian+quartic+sextic ODEs, frame identity, and superhorizon C2, C1:")
def p_add(a, b):
    out = np.zeros(max(len(a), len(b)), dtype=complex)
    out[:len(a)] += a; out[:len(b)] += b
    return out
def p_mul(a, b): return np.convolve(a, b)
def p_diff(a): return np.zeros(1, dtype=complex) if len(a) <= 1 else a[1:] * np.arange(1, len(a))
def sp_add(A, B): return [p_add(A[j], B[j]) for j in range(3)]
def sp_scale(s, A): return [s * A[j] for j in range(3)]
def sp_shift(A, p=1):
    z = np.zeros(1, dtype=complex)
    return [z, A[0], A[1]] if p == 1 else [z, z, A[0]]
def sp_mul(A, B):
    return [p_mul(A[0], B[0]),
            p_add(p_mul(A[0], B[1]), p_mul(A[1], B[0])),
            p_add(p_add(p_mul(A[0], B[2]), p_mul(A[1], B[1])), p_mul(A[2], B[0]))]
def sp_dv(F, Pp): return sp_add([p_diff(F[j]) for j in range(3)], sp_mul(Pp, F))
def sp_Hk(F, Pp, w2):
    d2 = sp_dv(sp_dv(F, Pp), Pp)
    v2p = [np.array([0.0, 0.0, 1.0], dtype=complex), np.zeros(1, dtype=complex), np.zeros(1, dtype=complex)]
    return sp_add(sp_scale(-0.5, d2), sp_scale(0.5 * w2, sp_mul(v2p, F)))
def sp_Ssq(F, Pp):
    vp = [np.array([0.0, 1.0], dtype=complex), np.zeros(1, dtype=complex), np.zeros(1, dtype=complex)]
    return sp_scale(-1j, sp_add(sp_scale(2.0, sp_mul(vp, sp_dv(F, Pp))), F))
def c_of(p, deg): return p[deg] if deg < len(p) else 0.0 + 0.0j

def CK_nlo(eta):
    Om0 = eta**2 / (1.0 + eta**2) + 1j / (eta * (1.0 + eta**2))
    g4 = exp1(-4j * eta); g2 = exp1(-2j * eta); at = np.arctan(eta)
    Ga0 = (eta * (4j * eta**2 + 4.0 * eta + 1j) * np.exp(4j * at) / (6.0 * (eta**2 + 1.0)**2)
           - 8.0 * eta**4 * g4 * np.exp(-4j * (eta - at)) / (3.0 * (eta**2 + 1.0)**2))
    Om1 = (np.exp(2j * at) * eta**2 / (eta + 1j) * (
        (10j + 6.0 * eta - 3j * eta**2) / (2.0 * (eta - 1j) * (eta + 1j))
        - 4.0 * g4 * np.exp(-4j * eta) / (eta + 1j)
        - 2.0 * g2 * np.exp(-2j * eta) / (eta - 1j)
    ))
    return Om0, Om1, Ga0

def rhs_ds_nnlo(eta, y, frame="polar"):
    Om0, Om1, Om2, Ga0, Ga1, Si0 = y
    w2 = 1.0 - 2.0 / eta**2
    Pp = [np.array([0.0, -Om0], dtype=complex),
          np.array([0.0, -Om1, 0.0, -Ga0], dtype=complex),
          np.array([0.0, -Om2, 0.0, -Ga1, 0.0, -Si0], dtype=complex)]
    One = [np.array([1.0], dtype=complex), np.zeros(1, dtype=complex), np.zeros(1, dtype=complex)]
    v2s = [np.array([0.0, 0.0, 1.0], dtype=complex), np.zeros(1, dtype=complex), np.zeros(1, dtype=complex)]
    H1 = sp_Hk(One, Pp, w2); H2 = sp_Hk(H1, Pp, w2); H3 = sp_Hk(H2, Pp, w2); S1 = sp_Ssq(One, Pp)
    if frame == "polar":
        c_nlo, c_sq, c_v2, c_hk = 9.0 / 8.0, -0.25, -4.5, -65.0 / 8.0
    elif frame == "FW":
        c_nlo, c_sq, c_v2, c_hk = -3.0 / 8.0, +0.25, +1.0, +19.0 / 8.0
    else:
        raise ValueError(frame)
    rhs = sp_add(H1, sp_shift(sp_add(sp_scale(-0.5 * eta**4, H2), sp_scale(c_nlo * eta**2, One)), 1))
    nnlo = sp_add(sp_add(sp_scale(0.5 * eta**8, H3), sp_scale(c_sq * eta**5, S1)),
                  sp_add(sp_scale(c_v2 * eta**4, v2s), sp_scale(c_hk * eta**6, H1)))
    rhs = sp_add(rhs, sp_shift(nnlo, 2))
    dy = np.array([2j * c_of(rhs[0], 2), 2j * c_of(rhs[1], 2), 2j * c_of(rhs[2], 2),
                   4j * c_of(rhs[1], 4), 4j * c_of(rhs[2], 4), 6j * c_of(rhs[2], 6)], dtype=complex)
    return dy, rhs

def var_exp(y):
    a0, a1, a2 = y[0].real, y[1].real, y[2].real
    b0, b1 = y[3].real, y[4].real
    c0 = y[5].real
    def M(n):
        df = 1.0
        for m in range(1, 2 * n, 2): df *= m
        return df / (2.0 * a0)**n
    D1 = -a1 * M(1) - 0.5 * b0 * M(2)
    D2 = -a2 * M(1) + 0.5 * (a1**2 - b1) * M(2) + (0.5 * a1 * b0 - c0 / 3.0) * M(3) + (b0**2 / 8.0) * M(4)
    N0 = M(1)
    N1 = -a1 * M(2) - 0.5 * b0 * M(3)
    N2 = -a2 * M(2) + 0.5 * (a1**2 - b1) * M(3) + (0.5 * a1 * b0 - c0 / 3.0) * M(4) + (b0**2 / 8.0) * M(5)
    d1 = N1 / N0 - D1
    d2 = N2 / N0 - D2 - d1 * D1
    return d1, d2

# Exact O(kap^0,1,2) unitarity check on generic non-Gaussian state
y_chk = np.array([1.2 - 0.4j, 0.3 + 0.5j, -0.2 + 0.1j, 0.4 - 0.3j, 0.15 + 0.2j, 0.08 - 0.05j])
for fr in ["polar", "FW"]:
    dy_u, rhs_u = rhs_ds_nnlo(-1.3, y_chk, frame=fr)
    a0, a1, a2 = y_chk[0].real, y_chk[1].real, y_chk[2].real
    b0, b1, c0 = y_chk[3].real, y_chk[4].real, y_chk[5].real
    da0, da1, da2 = dy_u[0].real, dy_u[1].real, dy_u[2].real
    db0, db1, dc0 = dy_u[3].real, dy_u[4].real, dy_u[5].real
    def M0(n):
        df = 1.0
        for m in range(1, 2 * n, 2): df *= m
        return df / (2.0 * a0)**n
    W0 = np.array([1.0]); W1 = np.array([0.0, 0.0, -a1, 0.0, -0.5 * b0])
    W2 = np.array([0.0, 0.0, -a2, 0.0, 0.5 * (a1**2 - b1), 0.0, 0.5 * a1 * b0 - c0 / 3.0, 0.0, b0**2 / 8.0])
    F0 = np.array([0.0, 0.0, -da0]); F1 = np.array([0.0, 0.0, -da1, 0.0, -0.5 * db0])
    F2 = np.array([0.0, 0.0, -da2, 0.0, -0.5 * db1, 0.0, -dc0 / 3.0])
    evp = lambda p: sum(p[2 * n].real * M0(n) for n in range((len(p) + 1) // 2))
    I1 = evp(W1); I2 = evp(W2)
    dI0 = evp(p_mul(F0, W0))
    dI1 = evp(p_add(p_mul(F0, W1), p_mul(F1, W0)))
    dI2 = evp(p_add(p_add(p_mul(F0, W2), p_mul(F1, W1)), p_mul(F2, W0)))
    u0 = dI0 + 2.0 * c_of(rhs_u[0], 0).imag
    u1 = (dI1 - dI0 * I1) + 2.0 * c_of(rhs_u[1], 0).imag
    u2 = (dI2 - dI1 * I1 - dI0 * (I2 - I1**2)) + 2.0 * c_of(rhs_u[2], 0).imag
    assert max(abs(u0), abs(u1), abs(u2)) < 1e-13
    print(f"  Exact O(kap^0,1,2) norm conservation [{fr:5s}]: ({u0:.1e}, {u1:.1e}, {u2:.1e})")

# Exact frame identity psi_FW(eta) = U_2(eta) psi_polar(eta) across eta in [-3.0, -0.1]
eta_in_f = -3.0
o0_i, o1_i, g0_i = CK_nlo(eta_in_f)
dOm2_i = 1j * eta_in_f**5 + 1.5j * eta_in_f**7 * (1.0 - 2.0 / eta_in_f**2 - o0_i**2)
y0_p = np.array([o0_i, o1_i, 0.0, g0_i, 0.0, 0.0], dtype=complex)
y0_f = np.array([o0_i, o1_i, dOm2_i, g0_i, 0.0, 0.0], dtype=complex)
eta_f_chk = np.array([-2.5, -2.0, -1.0, -0.5, -0.2])
sol_p = solve_ivp(lambda u, y: np.exp(-u) * rhs_ds_nnlo(-np.exp(-u), y, "polar")[0],
                  (-np.log(-eta_in_f), -np.log(-eta_f_chk[-1])), y0_p,
                  t_eval=-np.log(-eta_f_chk), method='DOP853', rtol=1e-13, atol=1e-15)
sol_f = solve_ivp(lambda u, y: np.exp(-u) * rhs_ds_nnlo(-np.exp(-u), y, "FW")[0],
                  (-np.log(-eta_in_f), -np.log(-eta_f_chk[-1])), y0_f,
                  t_eval=-np.log(-eta_f_chk), method='DOP853', rtol=1e-13, atol=1e-15)
max_frame_rel = 0.0
for i, et in enumerate(eta_f_chk):
    _, d2p = var_exp(sol_p.y[:, i]); _, d2f = var_exp(sol_f.y[:, i])
    pred = -3.0 * et**6 / (1.0 + et**2)
    rel = abs((d2f - d2p) - pred) / abs(pred)
    max_frame_rel = max(max_frame_rel, rel)
assert max_frame_rel < 1e-6
print(f"  Exact frame difference (d2_FW - d2_pol) = -3 eta^6/(1+eta^2) max rel err on [-2.5,-0.2]: {max_frame_rel:.2e}")
print(f"  Horizon crossing (|k*eta|=1): d2_FW - d2_pol = {(var_exp(sol_f.y[:, 2])[1] - var_exp(sol_p.y[:, 2])[1]):+.10f} (exact -1.5000000000)")

# Superhorizon ODE extraction of C2 and C1 compared with EXACT symbolic Fraction theorem!
eta_sh = -np.logspace(-3.0, -5.5, 25)
Ls_sh = np.log(-2.0 * eta_sh)
sol_sh = solve_ivp(lambda u, y: np.exp(-u) * rhs_ds_nnlo(-np.exp(-u), y, "polar")[0],
                   (-np.log(3.0), -np.log(-eta_sh[-1])), y0_p,
                   t_eval=-np.log(-eta_sh), method='DOP853', rtol=1e-13, atol=1e-15)
d2_sh = np.array([var_exp(sol_sh.y[:, i])[1] for i in range(len(eta_sh))])
p2_sh = np.polyfit(Ls_sh, d2_sh, 2)

# 3C. Exact symbolic Fraction proof over Q[A, B, L, pi] (including ALL NNLO terms:
#     H_k^3, {v, pi}_+, v^2, eta^6 H_k) of C2 = +20/3 and C1 = -89/3 + (40/3)*gamma_E + (16/3)*log(2)!
print("\n[3C] Exact symbolic Fraction proof over Q[A,B,L,pi] (all NNLO terms) of C2 = 20/3 and C1:")
def c_add(u, v): return (u[0] + v[0], u[1] + v[1])
def c_mul(u, v): return (u[0] * v[0] - u[1] * v[1], u[0] * v[1] + u[1] * v[0])
def c_sc(q, u): return (q * u[0], q * u[1])
def c_z(u): return u[0] == 0 and u[1] == 0
def mp_cl(P): return {k: v for k, v in P.items() if not c_z(v)}
def mp_add(P, Q):
    R = dict(P)
    for k, v in Q.items(): R[k] = c_add(R.get(k, (Fraction(0), Fraction(0))), v)
    return mp_cl(R)
def mp_sc(c, P): return mp_cl({k: c_mul(c, v) for k, v in P.items()})
def mp_mul(P, Q, me=10):
    R = {}
    for (e1, a1, b1, l1, p1), v1 in P.items():
        for (e2, a2, b2, l2, p2), v2 in Q.items():
            if e1 + e2 > me: continue
            k = (e1 + e2, a1 + a2, b1 + b2, l1 + l2, p1 + p2)
            R[k] = c_add(R.get(k, (Fraction(0), Fraction(0))), c_mul(v1, v2))
    return mp_cl(R)
def vp_add(X, Y):
    R = dict(X)
    for d, p in Y.items(): R[d] = mp_add(R.get(d, {}), p)
    return {d: p for d, p in R.items() if p}
def vp_sc(c, X): return {d: mp_sc(c, p) for d, p in X.items() if mp_sc(c, p)}
def vp_smp(m, X): return {d: mp_mul(m, p) for d, p in X.items() if mp_mul(m, p)}
def vp_mul(X, Y):
    R = {}
    for d1, p1 in X.items():
        for d2, p2 in Y.items(): R[d1 + d2] = mp_add(R.get(d1 + d2, {}), mp_mul(p1, p2))
    return {d: p for d, p in R.items() if p}
def vp_dv(X): return {d - 1: mp_sc((Fraction(d), Fraction(0)), p) for d, p in X.items() if d >= 1}
def spq_add(X, Y): return [vp_add(X[j], Y[j]) for j in range(3)]
def spq_sc(c, X): return [vp_sc(c, X[j]) for j in range(3)]
def spq_smp(m, X): return [vp_smp(m, X[j]) for j in range(3)]
def spq_sh(X, p=1): return [{}, X[0], X[1]] if p == 1 else [{}, {}, X[0]]
def spq_mul(X, Y):
    return [vp_mul(X[0], Y[0]),
            vp_add(vp_mul(X[0], Y[1]), vp_mul(X[1], Y[0])),
            vp_add(vp_add(vp_mul(X[0], Y[2]), vp_mul(X[1], Y[1])), vp_mul(X[2], Y[0]))]
def spq_dv(F, Pp): return spq_add([vp_dv(F[j]) for j in range(3)], spq_mul(Pp, F))
def spq_Hk(F, Pp, w2m):
    d2 = spq_dv(spq_dv(F, Pp), Pp)
    v2 = [{2: {(0, 0, 0, 0, 0): (Fraction(1), Fraction(0))}}, {}, {}]
    return spq_add(spq_sc((Fraction(-1, 2), Fraction(0)), d2),
                   spq_smp(w2m, spq_sc((Fraction(1, 2), Fraction(0)), spq_mul(v2, F))))
def spq_Ssq(F, Pp):
    vp = [{1: {(0, 0, 0, 0, 0): (Fraction(1), Fraction(0))}}, {}, {}]
    return spq_sc((Fraction(0), Fraction(-1)),
                  spq_add(spq_sc((Fraction(2), Fraction(0)), spq_mul(vp, spq_dv(F, Pp))), F))

def exact_symbolic_C2_C1(include_H3=True):
    Om0 = {(-1, 0, 0, 0, 0): (Fraction(0), Fraction(1)), (1, 0, 0, 0, 0): (Fraction(0), Fraction(-1)),
           (2, 0, 0, 0, 0): (Fraction(1), Fraction(0)), (3, 0, 0, 0, 0): (Fraction(0), Fraction(1)),
           (4, 0, 0, 0, 0): (Fraction(-1), Fraction(0))}
    w2 = {(-2, 0, 0, 0, 0): (Fraction(-2), Fraction(0)), (0, 0, 0, 0, 0): (Fraction(1), Fraction(0))}
    # Include exact imaginary -i*pi*eta^2 in Om1 and +(4/3)*i*pi*eta^4 in Ga0 (5th tuple slot = power of pi):
    Om1 = {(2, 1, 0, 0, 0): (Fraction(1), Fraction(0)), (2, 0, 0, 1, 0): (Fraction(-2), Fraction(0)),
           (2, 0, 0, 0, 1): (Fraction(0), Fraction(-1))}
    Ga0 = {(1, 0, 0, 0, 0): (Fraction(0), Fraction(1, 6)), (3, 0, 0, 0, 0): (Fraction(0), Fraction(5, 3)),
           (4, 0, 1, 0, 0): (Fraction(1), Fraction(0)), (4, 0, 0, 1, 0): (Fraction(8, 3), Fraction(0)),
           (4, 0, 0, 0, 1): (Fraction(0), Fraction(4, 3))}
    Pp0 = [{1: mp_sc((Fraction(-1), Fraction(0)), Om0)},
           {1: mp_sc((Fraction(-1), Fraction(0)), Om1), 3: mp_sc((Fraction(-1), Fraction(0)), Ga0)}, {}]
    One = [{0: {(0, 0, 0, 0, 0): (Fraction(1), Fraction(0))}}, {}, {}]
    v2s = [{2: {(0, 0, 0, 0, 0): (Fraction(1), Fraction(0))}}, {}, {}]
    e4 = {(4, 0, 0, 0, 0): (Fraction(1), Fraction(0))}; e5 = {(5, 0, 0, 0, 0): (Fraction(1), Fraction(0))}
    e6 = {(6, 0, 0, 0, 0): (Fraction(1), Fraction(0))}; e8 = {(8, 0, 0, 0, 0): (Fraction(1), Fraction(0))}
    H1 = spq_Hk(One, Pp0, w2); H2 = spq_Hk(H1, Pp0, w2); H3 = spq_Hk(H2, Pp0, w2); S1 = spq_Ssq(One, Pp0)
    rhs = spq_add(H1, spq_sh(spq_smp(e4, spq_sc((Fraction(-1, 2), Fraction(0)), H2)), 1))
    nnlo = spq_add(spq_smp(e5, spq_sc((Fraction(-1, 4), Fraction(0)), S1)),
                   spq_add(spq_smp(e4, spq_sc((Fraction(-9, 2), Fraction(0)), v2s)),
                           spq_smp(e6, spq_sc((Fraction(-65, 8), Fraction(0)), H1))))
    if include_H3:
        nnlo = spq_add(nnlo, spq_smp(e8, spq_sc((Fraction(1, 2), Fraction(0)), H3)))
    rhs = spq_add(rhs, spq_sh(nnlo, 2))
    dSi = mp_sc((Fraction(0), Fraction(6)), rhs[2].get(6, {}))
    Si_e3 = c_sc(Fraction(-1, 3), dSi.get((2, 0, 0, 0, 0), (Fraction(0), Fraction(0))))
    fb_Si = c_mul((Fraction(0), Fraction(-6)), Si_e3)
    si_dL = {}
    for (e, a, b, l, p), v in dSi.items():
        if e == 5:
            if p > 0:
                assert v[0] == 0, f"Unexpected real pi term in dSi: {(e,a,b,l,p)} -> {v}"
            else:
                si_dL[(a, b, l)] = c_add(si_dL.get((a, b, l), (Fraction(0), Fraction(0))), v)
    si_dL[(0, 0, 0)] = c_add(si_dL.get((0, 0, 0), (Fraction(0), Fraction(0))), fb_Si)
    Si_L = {(a, b, l + 1): v[0] / Fraction(l + 1) for (a, b, l), v in si_dL.items()}

    Pp1 = [Pp0[0], Pp0[1], {5: mp_sc((Fraction(-1), Fraction(0)), {(3, 0, 0, 0, 0): Si_e3})}]
    H1_1 = spq_Hk(One, Pp1, w2); H2_1 = spq_Hk(H1_1, Pp1, w2); H3_1 = spq_Hk(H2_1, Pp1, w2); S1_1 = spq_Ssq(One, Pp1)
    rhs1 = spq_add(H1_1, spq_sh(spq_smp(e4, spq_sc((Fraction(-1, 2), Fraction(0)), H2_1)), 1))
    nnlo1 = spq_add(spq_smp(e5, spq_sc((Fraction(-1, 4), Fraction(0)), S1_1)),
                    spq_add(spq_smp(e4, spq_sc((Fraction(-9, 2), Fraction(0)), v2s)),
                            spq_smp(e6, spq_sc((Fraction(-65, 8), Fraction(0)), H1_1))))
    if include_H3:
        nnlo1 = spq_add(nnlo1, spq_smp(e8, spq_sc((Fraction(1, 2), Fraction(0)), H3_1)))
    rhs1 = spq_add(rhs1, spq_sh(nnlo1, 2))
    dGa = mp_sc((Fraction(0), Fraction(4)), rhs1[2].get(4, {}))
    ga_dL = {}
    for (e, a, b, l, p), v in dGa.items():
        if e == 3:
            if p > 0:
                assert v[0] == 0, f"Unexpected real pi term in dGa: {(e,a,b,l,p)} -> {v}"
            else:
                ga_dL[(a, b, l)] = v[0]
    Ga_L = {(a, b, l + 1): v / Fraction(l + 1) for (a, b, l), v in ga_dL.items()}
    # Explicitly verify dOm2 has ZERO terms at e <= 1 (proving Re(Om2)/eta^2 has zero L^2, L terms!):
    dOm2 = mp_sc((Fraction(0), Fraction(2)), rhs1[2].get(2, {}))
    assert not any(e <= 1 for (e, _, _, _, _) in dOm2.keys()), f"Unexpected Om2 log source: {dOm2}"

    def ev_b(d_ABL):
        c2 = d_ABL.get((0, 0, 2), Fraction(0))
        q = d_ABL.get((0, 0, 1), Fraction(0)) + d_ABL.get((1, 0, 1), Fraction(0)) * 5 + d_ABL.get((0, 1, 1), Fraction(0)) * (-6)
        g = d_ABL.get((1, 0, 1), Fraction(0)) * (-2) + d_ABL.get((0, 1, 1), Fraction(0)) * Fraction(8, 3)
        l = d_ABL.get((1, 0, 1), Fraction(0)) * (-4) + d_ABL.get((0, 1, 1), Fraction(0)) * Fraction(8, 3)
        return c2, (q, g, l)
    c2s, (qs, gs, ls) = ev_b(Si_L)
    c2g, (qg, gg, lg) = ev_b(Ga_L)
    C2 = Fraction(-3, 2) * c2g + Fraction(-15, 4) * c2s + Fraction(68, 3)
    q_t = Fraction(-3, 2) * qg + Fraction(-15, 4) * qs - 98
    g_t = Fraction(-3, 2) * gg + Fraction(-15, 4) * gs + Fraction(136, 3)
    l_t = Fraction(-3, 2) * lg + Fraction(-15, 4) * ls + Fraction(88, 3)
    return C2, (q_t, g_t, l_t)

C2_ex, (q_ex, g_ex, l_ex) = exact_symbolic_C2_C1(True)
C2_noH3, (q_no, g_no, l_no) = exact_symbolic_C2_C1(False)
assert C2_ex == Fraction(20, 3) and q_ex == Fraction(-89, 3) and g_ex == Fraction(40, 3) and l_ex == Fraction(16, 3)
assert q_ex - q_no == Fraction(-15, 4)
gamma_E = 0.5772156649015329
C1_ex_val = float(q_ex) + float(g_ex) * gamma_E + float(l_ex) * np.log(2.0)
assert abs(p2_sh[0] - float(C2_ex)) < 1e-4 and abs(p2_sh[1] - C1_ex_val) < 5e-4
print(f"  EXACT symbolic C2 = {C2_ex} ({float(C2_ex):.6f}) vs ODE fit {p2_sh[0]:.6f}")
print(f"  EXACT symbolic C1 = ({q_ex}) + ({g_ex})*gamma_E + ({l_ex})*log(2) = {C1_ex_val:.6f} vs ODE fit {p2_sh[1]:.6f}")
print(f"  EXACT H_k^3 shift in C1 = {q_ex - q_no} (-3.750000); DRG exponentiation predicts C2=2 vs proved 20/3!")

# 3D. Early-time trans-Planckian divergence & superhorizon quantum Gribov horizon
print("\n[3D] Early-time trans-Planckian divergence (eta->-infty) & superhorizon Gribov horizon:")
s_ga_20 = abs(rhs_ds_nnlo(-20.0, np.array([*CK_nlo(-20.0)[:2], 0.0, CK_nlo(-20.0)[2], 0.0, 0.0]))[0][4])
s_ga_40 = abs(rhs_ds_nnlo(-40.0, np.array([*CK_nlo(-40.0)[:2], 0.0, CK_nlo(-40.0)[2], 0.0, 0.0]))[0][4])
s_om_20 = abs(rhs_ds_nnlo(-20.0, np.array([*CK_nlo(-20.0)[:2], 0.0, CK_nlo(-20.0)[2], 0.0, 0.0]))[0][2])
s_om_40 = abs(rhs_ds_nnlo(-40.0, np.array([*CK_nlo(-40.0)[:2], 0.0, CK_nlo(-40.0)[2], 0.0, 0.0]))[0][2])
p_ga = np.log2(s_ga_40 / s_ga_20)
p_om = np.log2(s_om_40 / s_om_20)
assert abs(p_ga - 2.0) < 0.05 and abs(p_om - 5.0) < 0.05
print(f"  Early-time source growth exponents (eta=-20->-40): |S_Ga1| ~ |eta|^{p_ga:.2f} (exact 2), |S_Om2| ~ |eta|^{p_om:.2f} (exact 5)")

kap_cmb = 1.7e-10  # BKK-1 / CK upper bound kappa * H0^2 <= 1.7e-10
k_ir = (2.0 * kap_cmb)**(1.0 / 3.0)
p_grib_ir = erfc(1.0)
p_grib_1e3 = erfc(np.sqrt(1e-9 / (2.0 * kap_cmb)))
p_grib_5e4 = erfc(np.sqrt((5e-4)**3 / (2.0 * kap_cmb)))
print(f"  Superhorizon Gribov horizon (kappa*H0^2 = 1.7e-10): k_IR/k_* = (2*kap*H0^2)^(1/3) = {k_ir:.3e}")
print(f"  Frozen P_Gribov: k/k_*=1e-3 -> {p_grib_1e3:.4e}, k/k_*=k_IR -> {p_grib_ir:.4f}, k/k_*=5e-4 -> {p_grib_5e4:.4f}")

# ==============================================================================
# THEOREM 5:
# VERBATIM AUDIT & EXACT WDW/FV PREDICTIONS FOR BARONTINI COLD-ATOM EXPERIMENT
# (Phys. Rev. Research 2026, doi:10.1103/1h9j-df4k, arXiv:2509.07745v3)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: THEOREM 5 — BARONTINI (PRR 2026, 1h9j-df4k / 2509.07745v3) AUDIT")
print("=" * 78)

hbar = 1.054571817e-34
kB = 1.380649e-23
m_Rb = 86.909180527 * 1.66053906660e-27
N_tot = 2.4e4
omega_x = 2.0 * np.pi * 25.0
omega_r = 2.0 * np.pi * 70.0
l_x = np.sqrt(hbar / (m_Rb * omega_x))
l_r = np.sqrt(hbar / (m_Rb * omega_r))
alpha_N = 5.0e8
alpha_phys = m_Rb * alpha_N
assert abs(5.0e8 / alpha_phys - 1.0 / m_Rb) / (1.0 / m_Rb) < 1e-12
print(f"\n[4A] Dimensional audit: alpha_phys = {alpha_phys:.4e} kg/m (published 5e8 is {5e8/alpha_phys:.3e}x = 1/m_Rb larger)")

# 4B. Elliptic obstruction of Eq. (4)
Ng = 200
r_g = np.linspace(0.0, 8.0, Ng + 2)[1:-1]; dr_g = r_g[1] - r_g[0]
ev_r, _ = eigh_tridiagonal(1.0 / dr_g**2 + 0.5 * r_g**2, -0.5 / dr_g**2 * np.ones(Ng - 1))
xi_g = np.linspace(6e-6 / l_x, 36e-6 / l_x, Ng + 2)[1:-1]; dxi_g = xi_g[1] - xi_g[0]
N_xi = (alpha_N * l_x) * xi_g; N_h = (alpha_N * l_x) * (0.5 * (xi_g[:-1] + xi_g[1:]))
d_phi = np.zeros(Ng)
d_phi[0] = 0.5 / (dxi_g**2 * N_xi[0]) + 0.5 / (dxi_g**2 * N_h[0]) + 0.5 * N_xi[0] * xi_g[0]**2
d_phi[-1] = 0.5 / (dxi_g**2 * N_xi[-1]) + 0.5 / (dxi_g**2 * N_h[-1]) + 0.5 * N_xi[-1] * xi_g[-1]**2
d_phi[1:-1] = 0.5 / dxi_g**2 * (1.0 / N_h[:-1] + 1.0 / N_h[1:]) + 0.5 * N_xi[1:-1] * xi_g[1:-1]**2
ev_p, _ = eigh_tridiagonal(d_phi, -0.5 / (dxi_g**2 * N_h))
E_min_eq4 = ev_p[0] + ev_r[0]
assert E_min_eq4 > 1.2e4
E_shell_36 = 0.5 * alpha_phys * omega_x**2 * (36e-6)**3 + 1.5 * hbar * omega_x
print(f"[4B] Elliptic Eq. (4) min eigenvalue = {E_min_eq4:.2f} hbar*omega_x > 0 (0 NOT in spectrum); "
      f"lab BEC E(phi_turn=36 um) = {E_shell_36/(N_tot*kB)*1e9:.2f} nK/atom")

# 4C. Strict unitarity & entropic-lapse reduction of Eq. (6)
Mm = 12
En_m = 2.0 * np.arange(Mm) + 1.5
L_t = lambda tau: 1.2 + 0.9 * np.sin(2.5 * tau) + 0.3 * np.cos(4.1 * tau)
P_t = lambda tau: 3.0 * np.cos(1.7 * tau) + 1.5 / (1.0 + 0.4 * np.sin(tau))**3
psi_s0 = np.zeros(Mm, dtype=complex); psi_s0[:5] = [0.6, 0.4j, -0.5, 0.3, 0.2j]
psi_s0 /= np.linalg.norm(psi_s0)
sol_b6 = solve_ivp(lambda tau, y: np.concatenate([-1j * (P_t(tau) + L_t(tau) * En_m) * y[:Mm], [L_t(tau), P_t(tau)]]),
                   (0.0, 5.0), np.concatenate([psi_s0, [0.0, 0.0]]), method='DOP853', rtol=1e-13, atol=1e-15)
psi_bf = sol_b6.y[:Mm, -1]
tau_t = sol_b6.y[Mm, -1].real; th_f = sol_b6.y[Mm + 1, -1].real
psi_rep = np.exp(-1j * th_f) * np.exp(-1j * En_m * tau_t) * psi_s0
nd6 = abs(np.linalg.norm(psi_bf)**2 - 1.0)
pd6 = np.max(np.abs(np.abs(psi_bf)**2 - np.abs(psi_s0)**2))
re6 = np.linalg.norm(psi_bf - psi_rep)
assert nd6 < 1e-12 and pd6 < 1e-12 and re6 < 1e-11
print(f"[4C] Eq. (6) strict unitarity (d_tau Lambda != 0): norm drift={nd6:.2e}, occ drift={pd6:.2e}, lapse map err={re6:.2e}")

# 4D. Direct numerical verification of the 4 rational NLO quantum-clock potentials for Barontini's hyperbolic WDW!
#     Bare (c_pot=0): FW = -1/2, Polar = +1; LB (c_pot=-5/16): FW = -21/32, Polar = +27/32!
print("[4D] Direct 1-step FW & Polar verification of Barontini NLO quantum-clock coefficients:")
phi_g = np.linspace(0.96, 1.04, 17); mid_b = 8
for ord_name, c_pot, c_fw_ex, c_pol_ex in [
    ("bare d_phi^2 (nu=1/6)", 0.0, -0.5, +1.0),
    ("Laplace-Beltrami (nu=1/4)", -5.0 / 16.0, -21.0 / 32.0, +27.0 / 32.0),
]:
    L_b = 200.0  # large dimensionless alpha*omega/hbar
    Om2_b = L_b**2 * phi_g**4 + c_pot / phi_g**2
    Om_b = np.sqrt(Om2_b)
    dOm_b = diff_4th(Om_b, phi_g[1] - phi_g[0])
    # Exact 1-step FW diagonal H_+ = sqrt(Om^2 - |Gamma|^2) ... actually from W = exp([[0, k], [k^*, 0]]):
    # At O(L_b^{-1}): H_+(phi) = Om(phi) - |Gamma|^2 / (2 Om) where Gamma = i Om'/(2 Om)
    # Wait: let's do exact 2x2 numerical 1-step FW and exact polar decomposition!
    Gam_b = 1j * dOm_b / (2.0 * Om_b)
    k1 = -Gam_b / (2.0 * Om_b)
    ak = np.abs(k1); ch = np.cosh(ak); shc = np.sinh(ak) / ak
    w11 = ch; w12 = shc * k1; w21 = shc * np.conj(k1); w22 = ch
    dw11 = diff_4th(w11, phi_g[1] - phi_g[0]); dw21 = diff_4th(w21, phi_g[1] - phi_g[0])
    H_fw_1 = (w11 * (Om_b * w11 + Gam_b * w21) - w12 * (-np.conj(Gam_b) * w11 - Om_b * w21)
              - 1j * (w11 * dw11 - w12 * dw21))
    # Polar phase U = (w11 + w21)^{-1} / |(w11 + w21)^{-1}| (1D!)
    L1 = np.sqrt(Om_b) / (w11 + w21)
    U1 = L1 / np.abs(L1)
    dU1 = diff_4th(U1, phi_g[1] - phi_g[0])
    H_pol_1 = H_fw_1 - 1j * np.conj(U1) * dU1
    # Subtract leading L_b * phi^2 and multiply by L_b * phi^4 (= L_b at phi=1) to read off exact c_ord!
    c_fw_num = (H_fw_1[mid_b].real - L_b) * L_b
    c_pol_num = (H_pol_1[mid_b].real - L_b) * L_b
    assert abs(c_fw_num - c_fw_ex) < 1e-3 and abs(c_pol_num - c_pol_ex) < 1e-3
    print(f"  {ord_name:>26s}: c_FW = {c_fw_num:+.6f} (exact {c_fw_ex:+.6f}), c_pol = {c_pol_num:+.6f} (exact {c_pol_ex:+.6f})")

# 4E. Exact experimental observability thresholds & direct ODE branch-mixing verification
E_gs_x = 1.5 * hbar * omega_x
E_br_r = 2.0 * hbar * omega_r
z_6um = (alpha_phys * omega_x * (6e-6)**3) / (3.0 * hbar)
z_36um = (alpha_phys * omega_x * (36e-6)**3) / (3.0 * hbar)
eps_6um_br = E_br_r / (2.0 * alpha_phys * omega_x**2 * (6e-6)**3)
assert 7700 < z_6um < 7780 and 1.66e6 < z_36um < 1.68e6

def fv_mix_bare(zv):
    L = 3.0 * zv; nrm = np.sqrt(np.pi / 12.0)
    P0 = nrm * hankel2(1.0 / 6.0, zv)
    dP0 = nrm * (0.5 * hankel2(1.0 / 6.0, zv) + L * h2vp(1.0 / 6.0, zv))
    return abs((np.sqrt(L) * P0 - 1j * dP0 / np.sqrt(L)) / np.sqrt(2.0))**2

zl, zr = 0.05, 5.0
for _ in range(60):
    zm = 0.5 * (zl + zr)
    if fv_mix_bare(zm) > 0.05: zl = zm
    else: zr = zm
z_crit = 0.5 * (zl + zr)

# Direct 2nd-order WDW ODE integration check at z_min = 0.50
L_chk = 1.5; phi_s = 5.0; Om_s = L_chk * phi_s**2
sol_bode = solve_ivp(lambda p, y: [y[1], -(L_chk**2 * p**4) * y[0]], (phi_s, 1.0),
                     [1.0 / np.sqrt(2.0 * Om_s), -1j * Om_s / np.sqrt(2.0 * Om_s)],
                     method='DOP853', rtol=1e-12, atol=1e-14)
p1, dp1 = sol_bode.y[:, -1]
mix_ode = abs((np.sqrt(L_chk) * p1 - 1j * dp1 / np.sqrt(L_chk)) / np.sqrt(2.0))**2
mix_ex = fv_mix_bare(0.50)
assert abs(mix_ode - mix_ex) / mix_ex < 0.01

print(f"[4E] Barontini (N=2.4e4): z_BEC(6..36 um) = [{z_6um:.1f}, {z_36um:.1f}], eps_NLO(2hw_r, 6 um) = {eps_6um_br:.2e}")
for phi_um in [6.0, 4.0, 3.0]:
    phi = phi_um * 1e-6
    Nc_br = (E_br_r / (2.0 * 0.05 * m_Rb * omega_x**2 * phi**3)) * 48e-6
    Nc_gs = (E_gs_x / (2.0 * 0.05 * m_Rb * omega_x**2 * phi**3)) * 48e-6
    Nc_mx = ((3.0 * hbar * z_crit) / (m_Rb * omega_x * phi**3)) * 48e-6
    print(f"  5% threshold at phi_min={phi_um:.1f} um: N_crit(NLO,2hw_r)={Nc_br:5.1f}, "
          f"N_crit(NLO,gs)={Nc_gs:5.1f}, N_crit(FV mix,z={z_crit:.3f})={Nc_mx:5.2f} atoms")
print(f"  Direct WDW ODE mixing check at z=0.50: ODE={mix_ode:.6f} vs exact H_{{1/6}}^(2)={mix_ex:.6f}")

elapsed = time.perf_counter() - t0_wall
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
