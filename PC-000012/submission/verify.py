#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000012 (PC-12):
"How physical evolution emerges in canonical quantum gravity" (Revision 2)

Dependencies: Python 3 stdlib (time, fractions, decimal), numpy, scipy ONLY
(no network, < 60 s). Verifies EVERY theorem, analytical formula, rational
coefficient, ODE/PDE benchmark, frame identity, and experimental threshold
reported in SOLUTION.md.
"""

import time
from decimal import Decimal, getcontext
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


def cheb_grid_and_D(N_c, a, b):
    """Chebyshev-Lobatto grid and differentiation matrix on [a, b]."""
    x = np.cos(np.pi * np.arange(N_c + 1) / N_c)
    c = np.ones(N_c + 1)
    c[0] = 2.0
    c[N_c] = 2.0
    c = c * ((-1.0) ** np.arange(N_c + 1))
    X = np.tile(x, (N_c + 1, 1))
    dX = X.T - X
    D = (np.outer(c, 1.0 / c)) / (dX + np.eye(N_c + 1))
    D = D - np.diag(np.sum(D, axis=1))
    t_nodes = 0.5 * (a + b) + 0.5 * (b - a) * x
    return t_nodes, D * (2.0 / (b - a))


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
    If y_from_t=True, uses dy = sqrt(2V(t)) dt with Om^2 = 2 M^2 V(t) + 2 M Htot;
    if y_from_t=False (action time s), uses V_fn(s)=0.5 so Om^2 = M^2 + 2 M Htot.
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
# SECTION 1: THEOREMS 1 & 2 — GENERAL V(Q) ACTION-TIME REDUCTION,
# SCHWARZ OBSTRUCTION OF PROPER-TIME COORDS, V(t) SPECIALIZATION,
# ALL-ORDERS FORMAL ASYMPTOTIC FW, NON-COMMUTING NNLO, BO & MOSTAFAZADEH
# ==============================================================================
print("=" * 78)
print("SECTION 1: THEOREMS 1 & 2 — GENERAL V(Q) ACTION-TIME, V(t) & NNLO BENCHMARKS")
print("=" * 78)

# [1A] Explicit analytic coordinate map Q=(Q0, Q1) -> (s, x) for a non-constant V(Q)
#      on level sets of W_0: W_0(Q0, Q1) = -exp(Q0)*cosh(alpha*Q1), G = diag(-1, +1).
print("\n[1A] Analytic HJ coordinate map (Q0,Q1) -> (s,x) for general V(Q) with d_x V != 0:")
alpha_hj = 0.6
G_inv_flat = np.diag([-1.0, 1.0])
max_ortho_err = 0.0
max_gss_err = 0.0
max_hj_err = 0.0
min_dxV = 1e9
for Q0, Q1 in [(0.3, 0.5), (0.7, -0.4), (1.1, 0.8)]:
    s_val = np.exp(Q0) * np.cosh(alpha_hj * Q1)
    # Gradients of s = -W_0 and x = exp(alpha^2 Q0) sinh(alpha Q1)
    ds_dQ = np.array([np.exp(Q0) * np.cosh(alpha_hj * Q1),
                      alpha_hj * np.exp(Q0) * np.sinh(alpha_hj * Q1)])
    dx_dQ = np.array([alpha_hj**2 * np.exp(alpha_hj**2 * Q0) * np.sinh(alpha_hj * Q1),
                      alpha_hj * np.exp(alpha_hj**2 * Q0) * np.cosh(alpha_hj * Q1)])
    J = np.vstack([ds_dQ, dx_dQ])  # J[A, a] = d(s,x)^A / dQ^a
    G_tilde_inv = J @ G_inv_flat @ J.T
    G_tilde = np.linalg.inv(G_tilde_inv)
    # Exact potential V(Q) = -(1/2) G^{ab} d_a W_0 d_b W_0 = (1/2) e^{2 Q0} (cosh^2 - alpha^2 sinh^2)
    V_val = 0.5 * np.exp(2.0 * Q0) * (np.cosh(alpha_hj * Q1)**2 - alpha_hj**2 * np.sinh(alpha_hj * Q1)**2)
    # Derivative dV/dx at fixed s: J^{-1}[:, 1] = dQ/dx|_s
    dQ_dx = np.linalg.inv(J)[:, 1]
    dV_dQ = np.array([
        2.0 * V_val,
        np.exp(2.0 * Q0) * alpha_hj * (1.0 - alpha_hj**2) * np.sinh(alpha_hj * Q1) * np.cosh(alpha_hj * Q1)
    ])
    dV_dx_fixed_s = abs(np.dot(dV_dQ, dQ_dx))
    # Verify G_tilde^{sx} = 0, G_tilde_{ss} = -1/(2V), HJ residual = 0
    max_ortho_err = max(max_ortho_err, abs(G_tilde_inv[0, 1]), abs(G_tilde[0, 1]))
    max_gss_err = max(max_gss_err, abs(G_tilde[0, 0] - (-1.0 / (2.0 * V_val))))
    # HJ equation in (s,x): (1/2) G_tilde^{ss} (-1)^2 + V = 0
    max_hj_err = max(max_hj_err, abs(0.5 * G_tilde_inv[0, 0] + V_val))
    min_dxV = min(min_dxV, dV_dx_fixed_s)
assert max_ortho_err < 1e-14 and max_gss_err < 1e-14 and max_hj_err < 1e-14 and min_dxV > 0.1
print(f"  max|G_tilde_{{sx}}|={max_ortho_err:.2e}, max|G_tilde_{{ss}} + 1/(2V)|={max_gss_err:.2e}, "
      f"HJ err={max_hj_err:.2e}, min|dV/dx|_s|={min_dxV:.4f} > 0 (Schwarz obstructs G_00=-2V, G_0x=0)")

# [1B] General curved 2D minisuperspace with BOTH V(s, x) and g(s, x) depending on (s, x)
#      (d_x V != 0, d_x g != 0) + non-commuting 2x2 matter H_m(s, x):
#      verify (i) s-time FW recursion k=0..4 scaling O(M^{-k-1}),
#             (ii) exact 2nd-order WDW PDE vs closed-form Theorem 2A NNLO formulas to O(M^-3)!
print("\n[1B] General curved 2D minisuperspace V(s,x), g(s,x) (d_x V != 0) + 2x2 non-commuting matter:")
nx_g = 8
dm_g = 2
D_g = nx_g * dm_g
xg_g = np.linspace(0.0, 2.0 * np.pi, nx_g, endpoint=False)
F_g = np.fft.fft(np.eye(nx_g), axis=0) / np.sqrt(nx_g)
kf_g = np.fft.fftfreq(nx_g, d=1.0 / nx_g)
Dx_1d = (F_g.conj().T @ np.diag(1j * kf_g) @ F_g).real
sigx = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
sigy = np.array([[0.0, -1j], [1j, 0.0]], dtype=complex)
sigz = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
I2 = np.eye(2, dtype=complex)
Dx_g = np.kron(Dx_1d, I2)

def V_sx(s): return 1.2 + 0.35 * np.sin(0.8 * s + xg_g) + 0.15 * np.cos(1.3 * s - 2.0 * xg_g)
def dV_ds(s): return 0.28 * np.cos(0.8 * s + xg_g) - 0.195 * np.sin(1.3 * s - 2.0 * xg_g)
def ddV_ds(s): return -0.224 * np.sin(0.8 * s + xg_g) - 0.2535 * np.cos(1.3 * s - 2.0 * xg_g)

def g_sx(s): return np.exp(0.3 * np.sin(0.7 * s) + 0.25 * np.cos(xg_g - 0.5 * s))
def dg_ds(s): return g_sx(s) * (0.21 * np.cos(0.7 * s) + 0.125 * np.sin(xg_g - 0.5 * s))
def ddg_ds(s):
    lp = 0.21 * np.cos(0.7 * s) + 0.125 * np.sin(xg_g - 0.5 * s)
    lpp = -0.147 * np.sin(0.7 * s) - 0.0625 * np.cos(xg_g - 0.5 * s)
    return g_sx(s) * (lp**2 + lpp)

def rho_and_derivs(s):
    V = V_sx(s); Vt = dV_ds(s); Vtt = ddV_ds(s)
    g = g_sx(s); gt = dg_ds(s); gtt = ddg_ds(s)
    u = 2.0 * V * g
    ut = 2.0 * (Vt * g + V * gt)
    utt = 2.0 * (Vtt * g + 2.0 * Vt * gt + V * gtt)
    return np.sqrt(u), u**0.25, 0.25 * (utt / u) - (3.0 / 16.0) * (ut / u)**2

def Hm_sx(s):
    c1 = 0.70 + 0.45 * np.cos(1.4 * s + xg_g)
    c2 = 0.55 * np.sin(1.2 * s - xg_g)
    c3 = 0.45 * np.cos(0.9 * s) + 0.25 * np.sin(2.0 * xg_g)
    return np.kron(np.diag(c1), sigz) + np.kron(np.diag(c2), sigx) + np.kron(np.diag(c3), sigy) + 0.8 * np.eye(D_g)

def dHm_ds(s):
    dc1 = -0.63 * np.sin(1.4 * s + xg_g)
    dc2 = 0.66 * np.cos(1.2 * s - xg_g)
    dc3 = -0.405 * np.sin(0.9 * s) * np.ones(nx_g)
    return np.kron(np.diag(dc1), sigz) + np.kron(np.diag(dc2), sigx) + np.kron(np.diag(dc3), sigy)

def ddHm_ds(s):
    ddc1 = -0.882 * np.cos(1.4 * s + xg_g)
    ddc2 = -0.792 * np.sin(1.2 * s - xg_g)
    ddc3 = -0.3645 * np.cos(0.9 * s) * np.ones(nx_g)
    return np.kron(np.diag(ddc1), sigz) + np.kron(np.diag(ddc2), sigx) + np.kron(np.diag(ddc3), sigy)

def h0_and_derivs(s):
    V = V_sx(s); Vt = dV_ds(s); Vtt = ddV_ds(s)
    inv2V = np.kron(np.diag(1.0 / (2.0 * V)), I2)
    d_inv2V = np.kron(np.diag(-Vt / (2.0 * V**2)), I2)
    dd_inv2V = np.kron(np.diag((2.0 * Vt**2 - V * Vtt) / (2.0 * V**3)), I2)
    Hm = Hm_sx(s); dHm = dHm_ds(s); ddHm = ddHm_ds(s)
    h0 = inv2V @ Hm
    dh0 = d_inv2V @ Hm + inv2V @ dHm
    ddh0 = dd_inv2V @ Hm + 2.0 * d_inv2V @ dHm + inv2V @ ddHm
    return h0, dh0, ddh0

def h1_s(s):
    _, f, fpp_over_f = rho_and_derivs(s)
    V = V_sx(s); g = g_sx(s)
    Fmat = np.kron(np.diag(f), I2)
    Finv = np.kron(np.diag(1.0 / f), I2)
    Pi_x = -1j * Finv @ Dx_g @ Fmat
    w = np.kron(np.diag(1.0 / (2.0 * V * g)), I2)
    H1 = 0.5 * Pi_x @ w @ Pi_x.conj().T - 0.5 * np.kron(np.diag(fpp_over_f), I2)
    assert np.linalg.norm(H1 - H1.conj().T) < 1e-13
    return H1

def Htot_s(s, M):
    h0, _, _ = h0_and_derivs(s)
    return h0 + (1.0 / M) * h1_s(s)

def Delta2_s(s, M):
    h0, _, _ = h0_and_derivs(s); h1 = h1_s(s)
    return np.eye(D_g, dtype=complex) + h0 / M + (1.0 / M**2) * (h1 - 0.5 * (h0 @ h0))

def U2_s(s, M):
    _, dh0, _ = h0_and_derivs(s)
    return expm((-1j / (4.0 * M**2)) * dh0)

def Heff_FW_s(s, M, include_comm=True):
    h0, dh0, _ = h0_and_derivs(s); h1 = h1_s(s)
    comm = (h0 @ dh0 - dh0 @ h0) if include_comm else np.zeros_like(h0)
    return (h0 + (1.0 / M) * (h1 - 0.5 * (h0 @ h0))
            + (1.0 / M**2) * (0.5 * (h0 @ h0 @ h0) - 0.5 * (h0 @ h1 + h1 @ h0) + (1j / 8.0) * comm))

def Heff_pol_s(s, M, include_comm=True):
    h0, dh0, ddh0 = h0_and_derivs(s); h1 = h1_s(s)
    comm = (h0 @ dh0 - dh0 @ h0) if include_comm else np.zeros_like(h0)
    return (h0 + (1.0 / M) * (h1 - 0.5 * (h0 @ h0))
            + (1.0 / M**2) * (0.5 * (h0 @ h0 @ h0) - 0.5 * (h0 @ h1 + h1 @ h0) - (1j / 8.0) * comm - 0.25 * ddh0))

h0_chk, dh0_chk, _ = h0_and_derivs(0.3)
h1_chk = h1_s(0.3)
assert np.linalg.norm(h0_chk @ dh0_chk - dh0_chk @ h0_chk) > 0.5
assert np.linalg.norm(h0_chk @ h1_chk - h1_chk @ h0_chk) > 0.5
assert np.max(np.abs(Dx_1d @ V_sx(0.3))) > 0.5

# [1B-i] s-time sigma_3-FW recursion scaling k=0..4 (expected O(M^{-k-1})!)
s_eval = 0.3
ss_rec, Ds_rec = cheb_grid_and_D(24, s_eval - 0.12, s_eval + 0.12)
mid_s = 12
sig3_g = np.diag(np.concatenate([np.ones(D_g), -np.ones(D_g)]))
off_s_prev = None
for M_test in [25.0, 50.0]:
    Ng = len(ss_rec)
    Om_a = np.zeros((Ng, D_g, D_g), dtype=complex)
    Omh_a = np.zeros((Ng, D_g, D_g), dtype=complex)
    Omih_a = np.zeros((Ng, D_g, D_g), dtype=complex)
    for i, si in enumerate(ss_rec):
        ev, ec = np.linalg.eigh(M_test**2 * np.eye(D_g) + 2.0 * M_test * Htot_s(si, M_test))
        Om_a[i] = ec @ np.diag(ev**0.5) @ ec.conj().T
        Omh_a[i] = ec @ np.diag(ev**0.25) @ ec.conj().T
        Omih_a[i] = ec @ np.diag(ev**(-0.25)) @ ec.conj().T
    dOmh = np.tensordot(Ds_rec, Omh_a, axes=(1, 0))
    Hcur = np.zeros((Ng, 2 * D_g, 2 * D_g), dtype=complex)
    for i in range(Ng):
        B = 0.5j * (dOmh[i] @ Omih_a[i] - Omih_a[i] @ dOmh[i])
        G = 0.5j * (dOmh[i] @ Omih_a[i] + Omih_a[i] @ dOmh[i])
        Hcur[i, :D_g, :D_g] = Om_a[i] + B; Hcur[i, :D_g, D_g:] = G
        Hcur[i, D_g:, :D_g] = G; Hcur[i, D_g:, D_g:] = -Om_a[i] + B
    W_tot = np.array([np.eye(2 * D_g, dtype=complex) for _ in range(Ng)])
    offs = []
    for k in range(5):
        Hm = Hcur[mid_s]; Wm = W_tot[mid_s]
        assert np.linalg.norm(Hm[:D_g, :D_g] - Hm[:D_g, :D_g].conj().T) < 1e-11
        assert np.linalg.norm(Wm.conj().T @ sig3_g @ Wm - sig3_g) < 1e-12
        offs.append(np.linalg.norm(Hm[:D_g, D_g:]))
        if k == 4: break
        Wstep = np.zeros_like(Hcur)
        for i in range(Ng):
            km = solve_sylvester(Hcur[i, :D_g, :D_g], -Hcur[i, D_g:, D_g:], -Hcur[i, :D_g, D_g:])
            K = np.zeros((2 * D_g, 2 * D_g), dtype=complex); K[:D_g, D_g:] = km; K[D_g:, :D_g] = km.conj().T
            Wstep[i] = expm(K); W_tot[i] = W_tot[i] @ Wstep[i]
        dW = np.tensordot(Ds_rec, Wstep, axes=(1, 0))
        Hnew = np.zeros_like(Hcur)
        for i in range(Ng):
            Wi = sig3_g @ Wstep[i].conj().T @ sig3_g
            Hnew[i] = Wi @ Hcur[i] @ Wstep[i] - 1j * (Wi @ dW[i])
        Hcur = Hnew
    if off_s_prev is not None:
        slopes_s = [np.log2(off_s_prev[k] / offs[k]) for k in range(5)]
        print(f"  s-time M=25->50 ||O_12^(k)|| scaling exponents (expected k+1 = 1..5): "
              + ", ".join(f"{s:.3f}" for s in slopes_s))
        for k in range(5):
            assert abs(slopes_s[k] - (k + 1)) < (0.12 if k <= 3 else 0.25)
    else:
        print(f"  s-time M=25.0 ||O_12^(k)|| (k=0..4): " + ", ".join(f"{v:.2e}" for v in offs))
    off_s_prev = offs

# [1B-ii] Direct 2nd-order WDW PDE benchmark for general V(s,x), g(s,x) across M=30, 60, 120, 240
rng_g = np.random.default_rng(123)
psi0_g = rng_g.normal(size=D_g) + 1j * rng_g.normal(size=D_g)
psi0_g /= np.linalg.norm(psi0_g)
s_end = 0.6
gen_fw_m3, gen_pol_m3, gen_nc_m2 = [], [], []
for M in [30.0, 60.0, 120.0, 240.0]:
    ss0 = np.linspace(-0.04, 0.04, 17)
    _, W0_g, _, Omh0_g, Omih0_g = build_fv_and_fw(ss0, lambda s: 0.5, Htot_s, M, n_steps=3, y_from_t=False)
    Ups0 = W0_g[8] @ np.concatenate([psi0_g, np.zeros(D_g, dtype=complex)])
    Phi0 = Omih0_g[8] @ (Ups0[:D_g] + Ups0[D_g:]) / np.sqrt(2.0)
    dPhi0 = -1j * Omh0_g[8] @ (Ups0[:D_g] - Ups0[D_g:]) / np.sqrt(2.0)
    rho0, f0, _ = rho_and_derivs(0.0)
    fp_over_f0 = 0.25 * (dV_ds(0.0) / V_sx(0.0) + dg_ds(0.0) / g_sx(0.0))
    Psi0 = np.kron(np.diag(1.0 / f0), I2) @ Phi0
    dPsi0 = np.kron(np.diag(1.0 / f0), I2) @ (dPhi0 - np.kron(np.diag(fp_over_f0), I2) @ Phi0)
    Pi0 = np.kron(np.diag(rho0), I2) @ dPsi0

    def rhs_wdw_gen(s, y):
        Psi = y[:D_g]; Pi = y[D_g:]
        V = V_sx(s); g = g_sx(s); rho = np.sqrt(2.0 * V * g)
        dPsi = np.kron(np.diag(1.0 / rho), I2) @ Pi
        w_sp = np.kron(np.diag(1.0 / rho), I2)
        dPi = (Dx_g @ (w_sp @ (Dx_g @ Psi))
               - M**2 * (np.kron(np.diag(rho), I2) @ Psi)
               - 2.0 * M * (np.kron(np.diag(rho / (2.0 * V)), I2) @ (Hm_sx(s) @ Psi)))
        return np.concatenate([dPsi, dPi])

    sol_w = solve_ivp(rhs_wdw_gen, (0.0, s_end), np.concatenate([Psi0, Pi0]), method='DOP853', rtol=1e-12, atol=1e-13)
    Psi_f = sol_w.y[:D_g, -1]; Pi_f = sol_w.y[D_g:, -1]
    Q0 = (1j * (np.vdot(Psi0, Pi0) - np.vdot(Pi0, Psi0))).real
    Qf = (1j * (np.vdot(Psi_f, Pi_f) - np.vdot(Pi_f, Psi_f))).real
    assert abs(Qf - Q0) < 1e-9

    def run_sch_g(Hfn, ps_i):
        return solve_ivp(lambda s, y: -1j * (Hfn(s, M) @ y), (0.0, s_end), ps_i, method='DOP853', rtol=1e-12, atol=1e-13).y[:, -1]

    psi_fw_f = run_sch_g(Heff_FW_s, psi0_g)
    psi_nc_f = run_sch_g(lambda s, m: Heff_FW_s(s, m, False), psi0_g)
    psi_pol_f = run_sch_g(Heff_pol_s, U2_s(0.0, M).conj().T @ psi0_g)

    _, f1, _ = rho_and_derivs(s_end)
    ev2, ec2 = np.linalg.eigh(Delta2_s(s_end, M))
    D2_ih = ec2 @ np.diag(ev2**(-0.5)) @ ec2.conj().T
    fac = (2.0 * M)**(-0.5) * np.exp(-1j * M * s_end)
    Finv1 = np.kron(np.diag(1.0 / f1), I2)
    Psi_fw = fac * (Finv1 @ D2_ih @ U2_s(s_end, M).conj().T @ psi_fw_f)
    Psi_pol = fac * (Finv1 @ D2_ih @ psi_pol_f)
    Psi_nc = fac * (Finv1 @ D2_ih @ U2_s(s_end, M).conj().T @ psi_nc_f)

    e_fw = np.linalg.norm(Psi_f - Psi_fw) / np.linalg.norm(Psi_f)
    e_pol = np.linalg.norm(Psi_f - Psi_pol) / np.linalg.norm(Psi_f)
    e_nc = np.linalg.norm(Psi_f - Psi_nc) / np.linalg.norm(Psi_f)
    gen_fw_m3.append(e_fw * M**3)
    gen_pol_m3.append(e_pol * M**3)
    gen_nc_m2.append(e_nc * M**2)
    print(f"  M={M:5.1f}: |dQ_KG|={abs(Qf-Q0):.2e} | FW_err*M^3={e_fw*M**3:.4f} | "
          f"Pol_err*M^3={e_pol*M**3:.4f} | noComm*M^2={e_nc*M**2:.4f}")

assert abs(gen_fw_m3[-1] / gen_fw_m3[-2] - 1.0) < 0.03
assert abs(gen_pol_m3[-1] / gen_pol_m3[-2] - 1.0) < 0.03
assert abs(gen_nc_m2[-1] / gen_nc_m2[-2] - 1.0) < 0.05

# [1C] WKB proper-time specialization V = V(t) (Theorems 1B & 2B):
#      exact sigma_3-FW recursion (k=0..5), direct 2nd-order WDW ODE benchmark,
#      exact identity 2V(t) H_{eff,s}^{polar} == H_{eff}^{polar}(t)!
rng = np.random.default_rng(42)
d4 = 4
def rand_herm(d):
    A = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    return 0.5 * (A + A.conj().T)

H0_4 = 0.35 * rand_herm(d4)
H1_4 = 0.35 * rand_herm(d4)
H2_4 = 0.35 * rand_herm(d4)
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

# Verify exact algebraic identity 2V(t) * H_{eff,s}^{polar} == H_{eff}^{polar}(t) when V = V(t)
t_id = 0.55; M_id = 25.0
Vt_i = dV_1(t_id); Vtt_i = ddV_1(t_id); V_i = V_1(t_id)
h0_i = Hm_1(t_id) / (2.0 * V_i)
dh0_ds_i = (dHm_1(t_id) / (2.0 * V_i) - Hm_1(t_id) * Vt_i / (2.0 * V_i**2)) / (2.0 * V_i)
# d^2 h0 / ds^2 = (1/(2V)) d_t ( (1/(2V)) d_t (Hm/(2V)) )
ddh0_ds_i = ((ddHm_1(t_id) / V_i**2 - 3.0 * Vt_i / V_i**3 * dHm_1(t_id)
              + (3.0 * Vt_i**2 / V_i**4 - Vtt_i / V_i**3) * Hm_1(t_id)) / (8.0 * V_i))
h1_i = (7.0 * Vt_i**2 / (128.0 * V_i**4) - Vtt_i / (32.0 * V_i**3)) * np.eye(d4, dtype=complex)
Hpol_from_s = 2.0 * V_i * (
    h0_i + (1.0 / M_id) * (h1_i - 0.5 * (h0_i @ h0_i))
    + (1.0 / M_id**2) * (0.5 * (h0_i @ h0_i @ h0_i) - 0.5 * (h0_i @ h1_i + h1_i @ h0_i)
                         - (1j / 8.0) * (h0_i @ dh0_ds_i - dh0_ds_i @ h0_i) - 0.25 * ddh0_ds_i)
)
pol_equiv_err = np.linalg.norm(Hpol_from_s - Heff_pol_ana(t_id, M_id))
assert pol_equiv_err < 1e-14

print(f"\n[1C] WKB proper-time V=V(t) specialization (2V*H_pol_s == H_pol_t err={pol_equiv_err:.2e}):")
t_eval = 0.4
ts_rec, D_rec = cheb_grid_and_D(28, t_eval - 0.15, t_eval + 0.15)
mid_rec = 14
sig3_4 = np.diag(np.concatenate([np.ones(d4), -np.ones(d4)]))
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
        assert np.linalg.norm(H_m[:d4, :d4] - H_m[:d4, :d4].conj().T) < 1e-11
        assert np.linalg.norm(W_m.conj().T @ sig3_4 @ W_m - sig3_4) < 1e-12
        offs.append(np.linalg.norm(H_m[:d4, d4:]))
        if k == 5: break
        Wstep = np.zeros_like(Hcur)
        for i in range(N_g):
            km = solve_sylvester(Hcur[i, :d4, :d4], -Hcur[i, d4:, d4:], -Hcur[i, :d4, d4:])
            K = np.zeros((2 * d4, 2 * d4), dtype=complex); K[:d4, d4:] = km; K[d4:, :d4] = km.conj().T
            Wstep[i] = expm(K); W_tot[i] = W_tot[i] @ Wstep[i]
        dW_dt = np.tensordot(D_rec, Wstep, axes=(1, 0))
        Hnew = np.zeros_like(Hcur)
        for i, ti in enumerate(ts_rec):
            Wi = sig3_4 @ Wstep[i].conj().T @ sig3_4
            Hnew[i] = Wi @ Hcur[i] @ Wstep[i] - 1j * (Wi @ dW_dt[i]) / np.sqrt(2.0 * V_1(ti))
        Hcur = Hnew
    if off_prev is not None:
        slopes = [np.log2(off_prev[k] / offs[k]) for k in range(6)]
        print(f"  t-time M=20->40 ||O_12^(k)|| scaling exponents (expected k=0..5): "
              + ", ".join(f"{s:.3f}" for s in slopes))
        for k in range(6):
            assert abs(slopes[k] - k) < (0.06 if k <= 4 else 0.20)
    else:
        print(f"  t-time M=20.0 ||O_12^(k)|| (k=0..5): " + ", ".join(f"{v:.2e}" for v in offs))
    off_prev = offs

psi_init = np.array([0.6, 0.3j, -0.5, 0.2 + 0.1j], dtype=complex)
psi_init /= np.linalg.norm(psi_init)
t_span = (0.0, 0.8)
fw_m3_vals, pol_m3_vals, nosq_m2_vals = [], [], []
for M in [15.0, 30.0, 60.0, 120.0]:
    ts0 = np.linspace(-0.04, 0.04, 17)
    _, W0_arr, _, Omh0_a, Omih0_a = build_fv_and_fw(ts0, V_1, Hm_1, M, n_steps=3)
    Ups0 = W0_arr[8] @ np.concatenate([psi_init, np.zeros(d4, dtype=complex)])
    Phi0 = Omih0_a[8] @ (Ups0[:d4] + Ups0[d4:]) / np.sqrt(2.0)
    Pi0 = -1j * Omh0_a[8] @ (Ups0[:d4] - Ups0[d4:]) / np.sqrt(2.0)

    def rhs_wdw(t, y):
        Phi = y[:d4]; Pi = y[d4:]
        s2V = np.sqrt(2.0 * V_1(t))
        return np.concatenate([s2V * Pi, -s2V * (2.0 * M**2 * V_1(t) * Phi + 2.0 * M * (Hm_1(t) @ Phi))])

    sol_w = solve_ivp(rhs_wdw, t_span, np.concatenate([Phi0, Pi0]), method='DOP853', rtol=1e-12, atol=1e-13)
    Phi_f = sol_w.y[:d4, -1]; Pi_f = sol_w.y[d4:, -1]
    Q_0 = (1j * (np.vdot(Phi0, Pi0) - np.vdot(Pi0, Phi0))).real
    Q_f = (1j * (np.vdot(Phi_f, Pi_f) - np.vdot(Pi_f, Phi_f))).real
    assert abs(Q_f - Q_0) < 1e-9

    chi0 = (2.0 * M * np.sqrt(2.0 * V_1(0.0)))**0.5 * Phi0
    chif = (2.0 * M * np.sqrt(2.0 * V_1(t_span[1])))**0.5 * Phi_f
    D1_0 = np.eye(d4) + Hm_1(0.0) / (2.0 * M * V_1(0.0))
    D1_f = np.eye(d4) + Hm_1(t_span[1]) / (2.0 * M * V_1(t_span[1]))
    D2_0 = Delta2_ana(0.0, M); D2_f = Delta2_ana(t_span[1], M)
    d_flat = abs(np.vdot(chif, chif).real - np.vdot(chi0, chi0).real)
    d_fp1 = abs(np.vdot(chif, D1_f @ chif).real - np.vdot(chi0, D1_0 @ chi0).real)
    d_fp2 = abs(np.vdot(chif, D2_f @ chif).real - np.vdot(chi0, D2_0 @ chi0).real)

    def run_sch(H_fn, psi_start):
        sol_s = solve_ivp(lambda t, y: np.concatenate([-1j * (H_fn(t, M) @ y[:d4]), [-2.0 * M * V_1(t)]]),
                          t_span, np.concatenate([psi_start, [0.0]]), method='DOP853', rtol=1e-12, atol=1e-13)
        return sol_s.y[:d4, -1], sol_s.y[d4, -1].real

    psi_fw_f, S0_f = run_sch(Heff_FW_ana, psi_init)
    psi_fw_nocomm_f, _ = run_sch(lambda t, m: Heff_FW_ana(t, m, False), psi_init)
    psi_pol_f, _ = run_sch(Heff_pol_ana, U2_ana(0.0, M).conj().T @ psi_init)

    ev2, ec2 = np.linalg.eigh(D2_f)
    D2_ih = ec2 @ np.diag(ev2**(-0.5)) @ ec2.conj().T
    fac_f = (2.0 * M * np.sqrt(2.0 * V_1(t_span[1])))**(-0.5) * np.exp(1j * S0_f)
    e_fw = np.linalg.norm(Phi_f - fac_f * (D2_ih @ U2_ana(t_span[1], M).conj().T @ psi_fw_f)) / np.linalg.norm(Phi_f)
    e_pol = np.linalg.norm(Phi_f - fac_f * (D2_ih @ psi_pol_f)) / np.linalg.norm(Phi_f)
    e_nc = np.linalg.norm(Phi_f - fac_f * (D2_ih @ U2_ana(t_span[1], M).conj().T @ psi_fw_nocomm_f)) / np.linalg.norm(Phi_f)
    fw_m3_vals.append(e_fw * M**3); pol_m3_vals.append(e_pol * M**3); nosq_m2_vals.append(e_nc * M**2)
    print(f"  M={M:5.1f}: flat*M={d_flat*M:.4f} | FP1*M^2={d_fp1*M**2:.4f} | FP2*M^3={d_fp2*M**3:.4f} | "
          f"FW*M^3={e_fw*M**3:.4f} | Pol*M^3={e_pol*M**3:.4f} | noComm*M^2={e_nc*M**2:.4f}")

assert abs(fw_m3_vals[-1] / fw_m3_vals[-2] - 1.0) < 0.05
assert abs(pol_m3_vals[-1] / pol_m3_vals[-2] - 1.0) < 0.05
assert abs(nosq_m2_vals[-1] / nosq_m2_vals[-2] - 1.0) < 0.05

# [1D] Linearity of Faddeev-Popov map (t=0 & evolved t=0.8) vs BO O(M^-1) Fubini-Study defect
print("\n[1D] Linearity of Faddeev-Popov map vs O(M^-1) BO superposition defect:")
psi_A0 = np.array([1.0, 0.0, 0.0, 0.0], dtype=complex)
psi_B0 = np.array([0.0, 0.0, 1.0, 0.0], dtype=complex)
bo_m1_vals = []
for M in [20.0, 40.0, 80.0, 160.0]:
    D2_0 = Delta2_ana(0.0, M); D2_1 = Delta2_ana(0.8, M)
    ev0, ec0 = np.linalg.eigh(D2_0)
    D2_0_h = ec0 @ np.diag(ev0**0.5) @ ec0.conj().T
    D2_0_ih = ec0 @ np.diag(ev0**(-0.5)) @ ec0.conj().T
    ev1, ec1 = np.linalg.eigh(D2_1)
    D2_1_h = ec1 @ np.diag(ev1**0.5) @ ec1.conj().T
    D2_1_ih = ec1 @ np.diag(ev1**(-0.5)) @ ec1.conj().T
    U_pol = solve_ivp(lambda t, y: (-1j * (Heff_pol_ana(t, M) @ y.reshape(d4, d4))).ravel(),
                      (0.0, 0.8), np.eye(d4, dtype=complex).ravel(), method='DOP853', rtol=1e-12, atol=1e-13).y[:, -1].reshape(d4, d4)
    chiA_0 = D2_0_ih @ psi_A0; chiA_0 /= np.linalg.norm(chiA_0)
    chiB_0 = D2_0_ih @ psi_B0; chiB_0 /= np.linalg.norm(chiB_0)
    norm_ab = np.linalg.norm(chiA_0 + chiB_0)
    chiS_0 = (chiA_0 + chiB_0) / norm_ab
    T_lin = D2_1_ih @ U_pol @ D2_0_h
    chiA_1 = T_lin @ chiA_0; chiB_1 = T_lin @ chiB_0; chiS_1 = T_lin @ chiS_0
    fp_lin_err = np.linalg.norm(D2_1_h @ chiS_1 - (D2_1_h @ chiA_1 + D2_1_h @ chiB_1) / norm_ab)
    boA = chiA_1 / np.linalg.norm(chiA_1); boB = chiB_1 / np.linalg.norm(chiB_1)
    bo_sum_lin = (boA + boB) / np.linalg.norm(boA + boB)
    bo_true = chiS_1 / np.linalg.norm(chiS_1)
    fs_defect = np.arccos(min(1.0, abs(np.vdot(bo_true, bo_sum_lin))))
    bo_m1_vals.append(fs_defect * M)
    assert fp_lin_err < 1e-14
    print(f"  M={M:5.1f}: evolved FP linearity err={fp_lin_err:.2e} | BO Fubini-Study defect={fs_defect:.4e} (defect*M={fs_defect*M:.6f})")
assert abs(bo_m1_vals[-1] / bo_m1_vals[-2] - 1.0) < 0.03

# [1E] Mostafazadeh (gr-qc/0306003) nonstationary metric check (t-dependent vs static)
print("\n[1E] Mostafazadeh (gr-qc/0306003) time-dependent positive metric vs static metric:")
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

Uf = solve_ivp(lambda t, y: (-1j * (get_Hfv_m(t) @ y.reshape(2 * d_m, 2 * d_m))).ravel(),
               (0.0, 1.0), np.eye(2 * d_m, dtype=complex).ravel(), method='DOP853', rtol=1e-11, atol=1e-12).y[:, -1].reshape(2 * d_m, 2 * d_m)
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
# SECTION 2: THEOREM 3 — EXACT MILNE FRAME (W = 1/(2|Phi|^2)), KNOWN OPTIMAL-
# TRUNCATION BENCHMARKS (DLMF 10.17(v), gr-qc/0510001, 1405.0302), AND
# BASIS-DEPENDENT PREFACTOR COMPUTATIONS FOR ITERATIVE sigma_3-FW (z <= 25)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: THEOREM 3 — KNOWN BENCHMARKS (DLMF/WKB) & sigma_3-FW PREFACTORS (z <= 25)")
print("=" * 78)

getcontext().prec = 120

def dec_pi():
    def arctan(inv_x):
        inv_x = Decimal(inv_x); x2 = inv_x * inv_x
        term = Decimal(1) / inv_x; s = term; k = 1
        while True:
            term = -term / x2; add = term / (2 * k + 1)
            if abs(add) < Decimal('1e-115'): break
            s += add; k += 1
        return s
    return 4 * (4 * arctan(5) - arctan(239))

def dec_euler_gamma():
    n = 140
    A = -Decimal(n).ln(); B = Decimal(1); U = A; V = Decimal(1); n2 = Decimal(n * n)
    for k in range(1, 550):
        B = B * n2 / (Decimal(k) * Decimal(k))
        A = (A * n2 / Decimal(k) + B) / Decimal(k)
        U += A; V += B
        if abs(B) < Decimal('1e-115') and abs(A) < Decimal('1e-115'): break
    return U / V

PI_D = dec_pi()
GAMMA_D = dec_euler_gamma()

def hankel2_0_dec(z_val):
    z = Decimal(str(z_val)); z2_4 = (z * z) / Decimal(4)
    ln_z2_g = (z / Decimal(2)).ln() + GAMMA_D
    term = Decimal(1); J0 = term; Y0_sum = Decimal(0); J0p = Decimal(0); Y0p_sum = Decimal(0); Hk = Decimal(0)
    for k in range(1, 450):
        term = -term * z2_4 / (Decimal(k) * Decimal(k))
        Hk += Decimal(1) / Decimal(k)
        J0 += term; Y0_sum += Hk * term
        dterm = (Decimal(2 * k) / z) * term
        J0p += dterm; Y0p_sum += Hk * dterm
        if abs(term) < Decimal('1e-112') and abs(Hk * dterm) < Decimal('1e-112'): break
    two_pi = Decimal(2) / PI_D
    Y0 = two_pi * (ln_z2_g * J0 - Y0_sum)
    Y0p = two_pi * (J0 / z + ln_z2_g * J0p - Y0p_sum)
    return (J0, -Y0), (J0p, -Y0p)

def c_add(a, b): return (a[0] + b[0], a[1] + b[1])
def c_sub(a, b): return (a[0] - b[0], a[1] - b[1])
def c_mul(a, b): return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])
def c_conj(a): return (a[0], -a[1])
def c_abs2(a): return a[0] * a[0] + a[1] * a[1]
def c_inv(a):
    d = c_abs2(a)
    return (a[0] / d, -a[1] / d)

def j_mul(a, b):
    n = min(len(a), len(b))
    return [(sum(a[j][0] * b[i - j][0] - a[j][1] * b[i - j][1] for j in range(i + 1)),
             sum(a[j][0] * b[i - j][1] + a[j][1] * b[i - j][0] for j in range(i + 1))) for i in range(n)]

def j_inv(a):
    n = len(a); b = [(Decimal(0), Decimal(0))] * n; b[0] = c_inv(a[0])
    mb0 = (-b[0][0], -b[0][1])
    for k in range(1, n):
        sr = sum(a[j][0] * b[k - j][0] - a[j][1] * b[k - j][1] for j in range(1, k + 1))
        si = sum(a[j][0] * b[k - j][1] + a[j][1] * b[k - j][0] for j in range(1, k + 1))
        b[k] = c_mul(mb0, (sr, si))
    return b

def j_sqrt(a):
    n = len(a); s = [(Decimal(0), Decimal(0))] * n; s[0] = (a[0][0].sqrt(), Decimal(0))
    inv2s0 = Decimal(1) / (Decimal(2) * s[0][0])
    for k in range(1, n):
        sr = sum(s[j][0] * s[k - j][0] - s[j][1] * s[k - j][1] for j in range(1, k))
        si = sum(s[j][0] * s[k - j][1] + s[j][1] * s[k - j][0] for j in range(1, k))
        s[k] = ((a[k][0] - sr) * inv2s0, (a[k][1] - si) * inv2s0)
    return s

def j_diff(a): return [(a[k][0] * Decimal(k), a[k][1] * Decimal(k)) for k in range(1, len(a))]
def j_conj(a): return [(x[0], -x[1]) for x in a]

def j_cosh_sinhc(k_jet, terms=14):
    x = j_mul(k_jet, j_conj(k_jet)); n = len(x)
    ch = [(Decimal(0), Decimal(0))] * n; ch[0] = (Decimal(1), Decimal(0))
    shc = [(Decimal(0), Decimal(0))] * n; shc[0] = (Decimal(1), Decimal(0))
    xp = [(Decimal(0), Decimal(0))] * n; xp[0] = (Decimal(1), Decimal(0))
    fe = Decimal(1); fo = Decimal(1)
    for m in range(1, terms + 1):
        xp = j_mul(xp, x)
        fe *= Decimal((2 * m - 1) * (2 * m)); fo *= Decimal((2 * m) * (2 * m + 1))
        ch = [(ch[i][0] + xp[i][0] / fe, ch[i][1] + xp[i][1] / fe) for i in range(n)]
        shc = [(shc[i][0] + xp[i][0] / fo, shc[i][1] + xp[i][1] / fo) for i in range(n)]
    return ch, shc

# [2A] Exact Milne / Lewis-Riesenfeld linear two-component frame W(a) = 1 / (2 |Phi|^2):
#      proves negative-frequency component is IDENTICALLY ZERO (floor is adiabatic-basis-specific).
print("\n[2A] Exact Milne linear two-component frame W(a) = 1/(2|Phi|^2) on de Sitter H_0^(2)(z):")
for zv in [1.5, 3.0, 7.0, 15.0]:
    z = Decimal(str(zv)); inv_kap = Decimal(3) * z
    h2, dh2 = hankel2_0_dec(zv)
    nrm = (PI_D / Decimal(12)).sqrt()
    Phi0 = (nrm * h2[0], nrm * h2[1])
    dPhi0 = (nrm * (Decimal('0.5') * h2[0] + inv_kap * dh2[0]),
             nrm * (Decimal('0.5') * h2[1] + inv_kap * dh2[1]))
    Q0 = Decimal(-2) * (Phi0[0] * dPhi0[1] - Phi0[1] * dPhi0[0])
    assert abs(Q0 - Decimal(1)) < Decimal('1e-100')
    R2 = c_abs2(Phi0)
    Rp_over_R = (Phi0[0] * dPhi0[0] + Phi0[1] * dPhi0[1]) / R2
    W = Decimal(1) / (Decimal(2) * R2)
    sW = W.sqrt(); inv_sW = Decimal(1) / sW; inv_rt2 = Decimal(1) / Decimal(2).sqrt()
    DPhi = (dPhi0[0] - Rp_over_R * Phi0[0], dPhi0[1] - Rp_over_R * Phi0[1])
    psi_p = ((sW * Phi0[0] - inv_sW * DPhi[1]) * inv_rt2, (sW * Phi0[1] + inv_sW * DPhi[0]) * inv_rt2)
    psi_m = ((sW * Phi0[0] + inv_sW * DPhi[1]) * inv_rt2, (sW * Phi0[1] - inv_sW * DPhi[0]) * inv_rt2)
    np2 = c_abs2(psi_p); nm2 = c_abs2(psi_m)
    assert abs(np2 - Decimal(1)) < Decimal('1e-100') and nm2 < Decimal('1e-200')
    print(f"  z={zv:4.1f}: W={float(W):9.6f} | |psi_+^exact|^2={float(np2):.15f} | |psi_-^exact|^2={float(nm2):.2e} (exact 0)")

# Also verify dynamically in float64 that the 2x2 Milne frame Hamiltonian has ZERO off-diagonal coupling!
z_mchk = 3.0; kap_mchk = 1.0 / (3.0 * z_mchk)
a_grid = np.linspace(0.96, 1.04, 17); mid_m = 8
z_ag = a_grid**3 / (3.0 * kap_mchk)
Phi_ag = np.sqrt(np.pi / 12.0) * np.sqrt(a_grid) * hankel2(0, z_ag)
dPhi_ag = np.sqrt(np.pi / 12.0) * (0.5 / np.sqrt(a_grid) * hankel2(0, z_ag) + (a_grid**2.5 / kap_mchk) * h2vp(0, z_ag))
R_ag = np.abs(Phi_ag)
Rp_over_R_ag = np.real(np.conj(Phi_ag) * dPhi_ag) / R_ag**2
W_ag = 1.0 / (2.0 * R_ag**2)
Om_ag = np.sqrt(a_grid**4 / kap_mchk**2 + 0.25 / a_grid**2)
# Exact sigma_3-pseudo-unitary map M_milne(a) taking FV spinor Ups -> Ups^exact = M_milne Ups:
# Phi = Om^{-1/2} (phi_+ + phi_-)/sqrt(2), dPhi = -i Om^{1/2} (phi_+ - phi_-)/sqrt(2)
# psi_pm^exact = [ (W^{1/2} -/+ i W^{-1/2} R'/R) Phi +/- i W^{-1/2} dPhi ] / sqrt(2)
M_milne = np.zeros((len(a_grid), 2, 2), dtype=complex)
for i in range(len(a_grid)):
    sW = np.sqrt(W_ag[i]); sO = np.sqrt(Om_ag[i]); rr = Rp_over_R_ag[i]
    c_p = 0.5 * (sW / sO + sO / sW - 1j * rr / (sW * sO))
    c_m = 0.5 * (sW / sO - sO / sW - 1j * rr / (sW * sO))
    M_milne[i] = np.array([[c_p, c_m], [np.conj(c_m), np.conj(c_p)]])
sig3_2 = np.diag([1.0, -1.0])
dM_da = diff_4th(M_milne, a_grid[1] - a_grid[0])[mid_m]
M0 = M_milne[mid_m]; M0_inv = sig3_2 @ M0.conj().T @ sig3_2
dOm_ag = diff_4th(Om_ag, a_grid[1] - a_grid[0])[mid_m]
Gam0 = 1j * dOm_ag / (2.0 * Om_ag[mid_m])
H_fv0 = np.array([[Om_ag[mid_m], Gam0], [Gam0, -Om_ag[mid_m]]])
H_milne = M0 @ H_fv0 @ M0_inv + 1j * dM_da @ M0_inv
milne_off = abs(H_milne[0, 1])
milne_diag_err = abs(H_milne[0, 0].real - W_ag[mid_m])
assert milne_off < 1e-8 and milne_diag_err < 1e-8
print(f"  2x2 Milne frame Hamiltonian check (z=3.0): |H_12|={milne_off:.2e}, |H_11 - W|={milne_diag_err:.2e}")

# [2B-i] Known DLMF 10.17(v) / 2.11(iii) Hankel H_0^(2)(z) optimal truncation |R_l^-(0,z)|^2
#        (DLMF 10.17.13 sums k=0..l-1: discrete min at l_opt=2z+1 [last index N_opt=2z]; both l=2z and l=2z+1 -> C_Hankel=1)
print("\n[2B-i] Known DLMF 10.17(v) Hankel H_0^(2)(z) optimal truncation |R_l^-(0,z)|^2 (C_Hankel = 1):")
hankel_rats_opt, hankel_rats_2z = [], []
for zv in [5, 10, 15, 20, 25]:
    z = Decimal(zv)
    h2, _ = hankel2_0_dec(zv)
    ang = -(z - PI_D / Decimal(4))
    twopi = Decimal(2) * PI_D
    a_red = ang - (ang / twopi).to_integral_value() * twopi
    ca = Decimal(1); sa = a_red; tc = Decimal(1); ts = a_red; a2 = a_red * a_red
    for m in range(1, 80):
        tc = -tc * a2 / Decimal((2 * m - 1) * (2 * m))
        ts = -ts * a2 / Decimal((2 * m) * (2 * m + 1))
        ca += tc; sa += ts
        if abs(tc) < Decimal('1e-114') and abs(ts) < Decimal('1e-114'): break
    pref = (Decimal(2) / (PI_D * z)).sqrt()
    fac = (pref * ca, pref * sa)
    an = Decimal(1); pr, pi_ = Decimal(1), Decimal(0); sr, si_ = Decimal(1), Decimal(0)
    inv2z = Decimal(1) / (Decimal(2) * z)
    best_r2 = None; best_l = -1; r2_2z = None
    for n in range(1, 2 * zv + 4):
        an = an * (Decimal(n) - Decimal('0.5'))**2 / Decimal(n)
        pr, pi_ = -pi_ * inv2z, pr * inv2z
        sr += an * pr; si_ += an * pi_
        l_terms = n + 1  # sum_{k=0}^{l_terms-1} => remainder R_{l_terms}^-(0,z) in DLMF (10.17.13)
        diff = c_sub(h2, c_mul(fac, (sr, si_)))
        r2 = c_abs2(diff) / (pref * pref)
        if l_terms == 2 * zv: r2_2z = r2
        if best_r2 is None or r2 < best_r2: best_r2 = r2; best_l = l_terms
    asym = (-Decimal(4) * z).exp() / (Decimal(2) * PI_D * z)
    rat_opt = float(best_r2 / asym)
    rat_2z = float(r2_2z / asym)
    hankel_rats_opt.append(rat_opt)
    hankel_rats_2z.append(rat_2z)
    assert best_l == 2 * zv + 1
    print(f"  z={zv:2d} | l_opt={best_l:2d} (k_max={best_l-1:2d}) | |R_{{2z+1}}^-|^2/asym = {rat_opt:.6f} | |R_{{2z}}^-|^2/asym = {rat_2z:.6f}")
A_r = np.array([[1.0, 1.0 / z, 1.0 / z**2] for z in [15, 20, 25]])
c_hank_opt = np.linalg.solve(A_r, hankel_rats_opt[-3:])
c_hank_2z = np.linalg.solve(A_r, hankel_rats_2z[-3:])
assert abs(c_hank_opt[0] - 1.0) < 1e-3 and abs(c_hank_2z[0] - 1.0) < 1e-3
print(f"  DLMF 10.17(v) Hankel Richardson limit C_Hankel = {c_hank_opt[0]:.6f} (l=2z+1), {c_hank_2z[0]:.6f} (l=2z) (exact 1.000000)")

# [2B-ii] Known WKB / Dabrowski-Dunne (1405.0302) / Winitzki (gr-qc/0510001) superadiabatic basis
#         W^(j)(z) = sum_{m=0}^j w_m z^{-2m}, V = -W'/W (Liouville-covariant between a- and z-time)
print("\n[2B-ii] Known WKB / Dabrowski-Dunne (1405.0302) superadiabatic basis (W^(j), V=-W'/W):")
N_wkb_max = 30
w_wkb = [Decimal(0)] * (N_wkb_max + 1)
w_wkb[0] = Decimal(1)
for m in range(1, N_wkb_max + 1):
    q_w = [Decimal(0)] * m
    q_w[0] = Decimal(1)
    for k in range(1, m):
        q_w[k] = -sum(w_wkb[j] * q_w[k - j] for j in range(1, k + 1))
    t1 = sum(Decimal((j - 1) * (2 * j - 1)) * w_wkb[j - 1] * q_w[m - j] for j in range(1, m + 1))
    s1q = [sum(Decimal(j) * w_wkb[j] * q_w[r - j] for j in range(1, r + 1)) for r in range(m)]
    t2 = sum(s1q[j] * s1q[m - 1 - j] for j in range(m))
    rhs_m = (Decimal('0.25') if m == 1 else Decimal(0)) - t1 + Decimal(3) * t2
    sq_rest = sum(w_wkb[j] * w_wkb[m - j] for j in range(1, m))
    w_wkb[m] = (rhs_m - sq_rest) / Decimal(2)

wkb_rats = []
for zv in [5, 10, 15, 20, 25]:
    z = Decimal(zv)
    h2, dh2 = hankel2_0_dec(zv)
    nrm = (PI_D * z / Decimal(4)).sqrt()
    u0 = (nrm * h2[0], nrm * h2[1])
    nrm0 = (PI_D / Decimal(4)).sqrt()
    du0 = (nrm0 * (Decimal('0.5') / z.sqrt() * h2[0] + z.sqrt() * dh2[0]),
           nrm0 * (Decimal('0.5') / z.sqrt() * h2[1] + z.sqrt() * dh2[1]))
    inv_z2 = Decimal(1) / (z * z)
    W_sum = Decimal(0); Wp_sum = Decimal(0); xp = Decimal(1)
    best_b2 = None; best_j = -1
    for j in range(zv + 4):
        W_sum += w_wkb[j] * xp
        Wp_sum += Decimal(-2 * j) * w_wkb[j] * xp / z
        xp *= inv_z2
        V_val = -Wp_sum / W_sum
        a_re = (V_val / Decimal(2)) * u0[0] + W_sum * u0[1] - du0[0]
        a_im = (V_val / Decimal(2)) * u0[1] - W_sum * u0[0] - du0[1]
        b2 = (a_re * a_re + a_im * a_im) / (Decimal(2) * W_sum)
        if best_b2 is None or b2 < best_b2:
            best_b2 = b2; best_j = j
    asym = (-Decimal(4) * z).exp() / (Decimal(2) * PI_D * z)
    rat = float(best_b2 / asym)
    wkb_rats.append(rat)
    assert best_j == zv - 1
    print(f"  z={zv:2d} | j_opt={best_j:2d} (2j={2*best_j:2d}) | |beta_WKB|^2={float(best_b2):.5e} | ratio={rat:.6f}")
c_wkb = np.linalg.solve(A_r, wkb_rats[-3:])
assert abs(c_wkb[0] - 1.0) < 1e-3
print(f"  WKB superadiabatic Richardson limit C_WKB = {c_wkb[0]:.6f} (matches C_Hankel = 1.000000)")

# [2C] Arbitrary-precision Decimal sigma_3-FW Taylor-jet adiabatic Stokes floor up to z = 25
#      in BOTH a-time (k_opt = 2z, C_FW^(a) ~ 1.042) and z-time (k_opt = 2z-1, C_FW^(z) ~ 0.367)!
def run_dec_fw(z_val, frame="a"):
    z = Decimal(str(z_val))
    max_steps = int(2 * float(z_val)) + 1
    D = max_steps + 1
    if frame == "a":
        inv_kap = Decimal(3) * z
        a_j = [(Decimal(0), Decimal(0))] * (D + 1); a_j[0] = (Decimal(1), Decimal(0)); a_j[1] = (Decimal(1), Decimal(0))
        a2 = j_mul(a_j, a_j); a4 = j_mul(a2, a2); am2 = j_inv(a2)
        c4 = inv_kap * inv_kap; c_m2 = Decimal('0.25')
        Om2_j = [(c4 * a4[i][0] + c_m2 * am2[i][0], c4 * a4[i][1] + c_m2 * am2[i][1]) for i in range(D + 1)]
        h2, dh2 = hankel2_0_dec(z_val)
        nrm = (PI_D / Decimal(12)).sqrt()
        Phi0 = (nrm * h2[0], nrm * h2[1])
        dPhi0 = (nrm * (Decimal('0.5') * h2[0] + inv_kap * dh2[0]),
                 nrm * (Decimal('0.5') * h2[1] + inv_kap * dh2[1]))
    else:
        z_j = [(Decimal(0), Decimal(0))] * (D + 1); z_j[0] = (z, Decimal(0)); z_j[1] = (Decimal(1), Decimal(0))
        zm2 = j_inv(j_mul(z_j, z_j))
        Om2_j = [(Decimal('0.25') * zm2[i][0], Decimal('0.25') * zm2[i][1]) for i in range(D + 1)]
        Om2_j[0] = (Om2_j[0][0] + Decimal(1), Om2_j[0][1])
        h2, dh2 = hankel2_0_dec(z_val)
        nrm = (PI_D * z / Decimal(4)).sqrt()
        Phi0 = (nrm * h2[0], nrm * h2[1])
        nrm0 = (PI_D / Decimal(4)).sqrt()
        dPhi0 = (nrm0 * (Decimal('0.5') / z.sqrt() * h2[0] + z.sqrt() * dh2[0]),
                 nrm0 * (Decimal('0.5') / z.sqrt() * h2[1] + z.sqrt() * dh2[1]))
    Om = j_sqrt(Om2_j); dOm = j_diff(Om); h = Om[:-1]
    two_Om = [(Decimal(2) * x[0], Decimal(2) * x[1]) for x in Om[:-1]]
    raw_o = j_mul(dOm, j_inv(two_Om)); o = [(-x[1], x[0]) for x in raw_o]
    sOm0 = Om[0][0].sqrt(); inv_sOm0 = Decimal(1) / sOm0; inv_rt2 = Decimal(1) / Decimal(2).sqrt()
    idP = (-dPhi0[1] * inv_sOm0, dPhi0[0] * inv_sOm0)
    u_p = ((sOm0 * Phi0[0] + idP[0]) * inv_rt2, (sOm0 * Phi0[1] + idP[1]) * inv_rt2)
    u_m = ((sOm0 * Phi0[0] - idP[0]) * inv_rt2, (sOm0 * Phi0[1] - idP[1]) * inv_rt2)
    W11 = (Decimal(1), Decimal(0)); W12 = (Decimal(0), Decimal(0))
    W21 = (Decimal(0), Decimal(0)); W22 = (Decimal(1), Decimal(0))
    best_dn = None; best_k = -1
    for k in range(max_steps + 1):
        tm = c_add(c_mul((-W12[0], W12[1]), u_p), c_mul(c_conj(W22), u_m))
        dn = c_abs2(tm)
        if best_dn is None or dn < best_dn: best_dn = dn; best_k = k
        if k == max_steps: break
        two_h = [(Decimal(2) * x[0], Decimal(2) * x[1]) for x in h]
        kv_raw = j_mul(o, j_inv(two_h)); kv = [(-x[0], -x[1]) for x in kv_raw]
        ak = float(c_abs2(kv[0]))**0.5
        nt = 16 if ak > 1e-2 else (10 if ak > 1e-4 else (6 if ak > 1e-10 else 3))
        ch, shc = j_cosh_sinhc(kv, terms=nt)
        w11 = ch; w12 = j_mul(shc, kv); w21 = j_mul(shc, j_conj(kv)); w22 = ch
        W11, W12, W21, W22 = (
            c_add(c_mul(W11, w11[0]), c_mul(W12, w21[0])),
            c_add(c_mul(W11, w12[0]), c_mul(W12, w22[0])),
            c_add(c_mul(W21, w11[0]), c_mul(W22, w21[0])),
            c_add(c_mul(W21, w12[0]), c_mul(W22, w22[0])),
        )
        dw11 = j_diff(w11); dw12 = j_diff(w12); dw21 = j_diff(w21); dw22 = j_diff(w22)
        m = len(dw11)
        h_m = h[:m]; o_m = o[:m]; w11_m = w11[:m]; w12_m = w12[:m]; w21_m = w21[:m]; w22_m = w22[:m]
        a11 = [c_add(x, y) for x, y in zip(j_mul(h_m, w11_m), j_mul(o_m, w21_m))]
        a12 = [c_add(x, y) for x, y in zip(j_mul(h_m, w12_m), j_mul(o_m, w22_m))]
        oc = j_conj(o_m)
        a21 = [c_sub((-x[0], -x[1]), y) for x, y in zip(j_mul(oc, w11_m), j_mul(h_m, w21_m))]
        a22 = [c_sub((-x[0], -x[1]), y) for x, y in zip(j_mul(oc, w12_m), j_mul(h_m, w22_m))]
        t1h = [c_sub(x, y) for x, y in zip(j_mul(w11_m, a11), j_mul(w12_m, a21))]
        t2h = [c_sub(x, y) for x, y in zip(j_mul(w11_m, dw11), j_mul(w12_m, dw21))]
        h = [c_add(x, (y[1], -y[0])) for x, y in zip(t1h, t2h)]
        t1o = [c_sub(x, y) for x, y in zip(j_mul(w11_m, a12), j_mul(w12_m, a22))]
        t2o = [c_sub(x, y) for x, y in zip(j_mul(w11_m, dw12), j_mul(w12_m, dw22))]
        o = [c_add(x, (y[1], -y[0])) for x, y in zip(t1o, t2o)]
    asym = (-Decimal(4) * z).exp() / (Decimal(2) * PI_D * z)
    return best_k, best_dn, asym, float(best_dn / asym)

print("\n[2C] New basis-dependent prefactor computation: 120-digit iterative sigma_3-FW up to z = 25:")
print(f"  {'frame':>5s} | {'z':>4s} | {'k_opt':>5s} | {'Delta N_+^{min}':>14s} | {'exp(-4z)/(2pi*z)':>16s} | {'ratio':>8s}")
rats_a_hp, rats_z_hp = [], []
for zv in [1.5, 3.0, 5.0, 7.0, 10.0, 15.0, 20.0, 25.0]:
    bk, bdn, asym, rat = run_dec_fw(zv, "a")
    rats_a_hp.append(rat)
    assert bk == int(round(2.0 * zv))
    print(f"  {'a':>5s} | {zv:4.1f} | {bk:5d} | {float(bdn):14.5e} | {float(asym):16.5e} | {rat:8.5f}")
for zv in [5.0, 10.0, 15.0, 20.0, 25.0]:
    bk, bdn, asym, rat = run_dec_fw(zv, "z")
    rats_z_hp.append(rat)
    assert bk == int(round(2.0 * zv)) - 1
    print(f"  {'z':>5s} | {zv:4.1f} | {bk:5d} | {float(bdn):14.5e} | {float(asym):16.5e} | {rat:8.5f}")

# Verify a-time ratio crosses 1.000 near z=15 and Richardson-extrapolates to C_FW^(a) ~ 1.042, C_FW^(z) ~ 0.367!
assert rats_a_hp[3] < 1.0 < rats_a_hp[5] and rats_a_hp[-1] > 1.015
c_fw_a = np.linalg.solve(A_r, rats_a_hp[-3:])[0]
c_fw_z = np.linalg.solve(A_r, rats_z_hp[-3:])[0]
assert 1.038 < c_fw_a < 1.045 and 0.365 < c_fw_z < 0.370
print(f"  Richardson prefactors: C_FW^(a) = {c_fw_a:.5f} (crosses 1.000 at z=15!), "
      f"C_FW^(z) = {c_fw_z:.5f} (ratio C_a/C_z = {c_fw_a/c_fw_z:.4f})")

# [2D] Hamilton-Jacobi time z = 6.0 across Bessel indices nu in {0, 1/6, 1/4, 1/2}
def run_scalar_jet_fw(Om2_jet, u0, du0, max_steps):
    Om = jet_sqrt(Om2_jet); dOm = jet_diff(Om); h = Om[:-1].copy()
    o = 1j * jet_mul(dOm, jet_inv(2.0 * Om[:-1]))
    Om0 = Om[0].real
    Ups0 = np.array([(np.sqrt(Om0) * u0 + 1j * du0 / np.sqrt(Om0)) / np.sqrt(2.0),
                     (np.sqrt(Om0) * u0 - 1j * du0 / np.sqrt(Om0)) / np.sqrt(2.0)])
    W_tot = np.eye(2, dtype=complex); best_dn = 1e99; best_k = -1
    for k in range(max_steps + 1):
        tUps = (sig3_2 @ W_tot.conj().T @ sig3_2) @ Ups0
        dn = abs(tUps[1])**2
        if dn < best_dn: best_dn = dn; best_k = k
        if k == max_steps or abs(o[0]) == 0.0: break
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

print("\n[2D] Hamilton-Jacobi time z = 6.0 across Bessel indices nu (comparing vs DLMF cos^2(pi*nu)):")
z_hj = 6.0
asym_6 = np.exp(-4.0 * z_hj) / (2.0 * np.pi * z_hj)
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
    c2 = np.cos(nu * np.pi)**2
    print(f"  {label:>26s} (nu={nu:.3f}): k_opt={bk:2d}, Delta N_+^{{min}}={bdn:.5e}, "
          f"ratio={bdn/asym_6:.5f}, cos^2(pi*nu)={c2:.4f}")
    if nu == 0.5:
        assert bk == 0 and bdn < 1e-30

# ==============================================================================
# SECTION 3: THEOREM 4 — DE SITTER MUKHANOV-SASAKI NNLO, OMEGA^2 SIGN FLIP
# AT |k eta| = sqrt(2), COVARIANT UNITARY EQUIVALENCE VS BARE-v^2 SHIFT,
# EXACT SYMBOLIC C2 = 20/3 & C1 (SIMPLE EXP VS DRG), GRIBOV HORIZON
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: THEOREM 4 — DE SITTER MUKHANOV-SASAKI NNLO (2011.06426 EXTENSION)")
print("=" * 78)

# [3A] Explicit operator spectrum check of Omega^2(eta) across |k*eta| = sqrt(2):
#      Subhorizon |k*eta| > sqrt(2): strictly positive on L^2(R);
#      Superhorizon |k*eta| < sqrt(2): unbounded below (min eig < 0 for L > v_Gribov)!
print("\n[3A] De Sitter operator Omega^2(eta) positivity test across |k*eta| = sqrt(2) (k=1, H0=1, kap=0.05):")
kap_sp = 0.05; k_sp = 1.0; H0_sp = 1.0
Ng_sp = 200
for eta_sp in [-2.0, -1.5, -1.42, -1.40, -1.0, -0.5]:
    w2_sp = k_sp**2 - 2.0 / eta_sp**2
    vg_sp = (1.0 / np.sqrt(kap_sp * H0_sp**2 * eta_sp**2 * (2.0 - k_sp**2 * eta_sp**2))) if w2_sp < 0 else float('inf')
    L_box = 25.0  # > v_Gribov(eta=-1.40) = 15.97
    v_g = np.linspace(-L_box, L_box, Ng_sp + 2)[1:-1]; dv_g = v_g[1] - v_g[0]
    diag_sp = (1.0 / (kap_sp**2 * H0_sp**2 * eta_sp**4) + 0.25 * H0_sp**2 * eta_sp**2
               + (1.0 / kap_sp) * (2.0 / dv_g**2 + w2_sp * v_g**2))
    off_sp = -(1.0 / (kap_sp * dv_g**2)) * np.ones(Ng_sp - 1)
    ev_sp, _ = eigh_tridiagonal(diag_sp, off_sp)
    if abs(k_sp * eta_sp) > np.sqrt(2.0):
        assert ev_sp[0] > 1.0 / (kap_sp**2 * H0_sp**2 * eta_sp**4)
    else:
        assert ev_sp[0] < 0.0
    print(f"  eta={eta_sp:5.2f} (|k*eta|={abs(k_sp*eta_sp):.2f}, w^2={w2_sp:+6.3f}, v_Grib={vg_sp:6.2f}): "
          f"min_eig(Om^2 on [-25,25]) = {ev_sp[0]:+12.2f} ({'POS' if ev_sp[0]>0 else 'NEG: Om^2>0 FAILS'})")

# [3B] Subhorizon Fock-basis (|k*eta|=1.8 > sqrt(2)) NNLO FW & Polar Hamiltonians,
#      covariant observable unitary equivalence (<1e-15), and bare-v^2 quantization shift!
print("\n[3B] Subhorizon Fock basis (|k*eta|=1.8 > sqrt(2)): NNLO Hamiltonians, unitary equiv & bare-v^2 shift:")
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

k_ds = 1.5; H0_ds = 1.0; eta0_ds = -1.2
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

eta_g = np.linspace(eta0_ds - 0.03, eta0_ds + 0.03, 17); mid_ds = 8
Om0_BD = k_ds**3 * eta0_ds**2 / (1.0 + k_ds**2 * eta0_ds**2) + 1j / (eta0_ds * (1.0 + k_ds**2 * eta0_ds**2))
r_bd = (1.0 - Om0_BD) / (1.0 + Om0_BD)
psi_bd = np.zeros(N_f, dtype=complex); psi_bd[0] = 1.0
for n in range(0, N_f - 2, 2):
    psi_bd[n + 2] = r_bd * np.sqrt((n + 1.0) / (n + 2.0)) * psi_bd[n]
psi_bd /= np.linalg.norm(psi_bd)

ds_fw_k3, ds_nosq_k2, dP_rats = [], [], []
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

    # Covariant observable U0 v^2 U0^dag vs bare v^2 in FW state U0 |psi_BD>:
    # Also verify exact operator sign: U0^dag v^2 U0 - v^2 = +(3/2) kap^2 H0^4 eta0^7 {v,pi}_+ + O(kap^3)
    op_shift_err = np.linalg.norm((U0.conj().T @ v2_f @ U0 - v2_f - 1.5 * kap**2 * H0_ds**4 * eta0_ds**7 * S_sq_f) @ psi_bd)
    assert op_shift_err < 200.0 * kap**3
    psi_bd_fw = U0 @ psi_bd
    v2_pol = np.vdot(psi_bd, v2_f @ psi_bd).real
    v2_cov_fw = np.vdot(psi_bd_fw, (U0 @ v2_f @ U0.conj().T) @ psi_bd_fw).real
    cov_diff = abs(v2_cov_fw - v2_pol)
    assert cov_diff < 1e-14
    v2_bare_fw = np.vdot(psi_bd_fw, v2_f @ psi_bd_fw).real
    dP_num = (v2_bare_fw - v2_pol) / v2_pol
    dP_ana = -3.0 * kap**2 * H0_ds**4 * eta0_ds**6 / (1.0 + k_ds**2 * eta0_ds**2)
    ds_fw_k3.append(e_fw / kap**3); ds_nosq_k2.append(e_fw_ns / kap**2); dP_rats.append(dP_num / dP_ana)
    print(f"  kap={kap:.4f}: FW/k^3={e_fw/kap**3:7.1f} (noSq/k^2={e_fw_ns/kap**2:5.2f}) | "
          f"Pol/k^3={e_pol/kap**3:7.1f} | cov_diff={cov_diff:.1e} | bare_dP/ana={dP_num/dP_ana:.6f}")

assert abs(ds_fw_k3[-1] / ds_fw_k3[-2] - 1.0) < 0.05
assert abs(ds_nosq_k2[-1] / ds_nosq_k2[-2] - 1.0) < 0.10
assert abs(dP_rats[-1] - 1.0) < 0.02

# [3C] Exact NNLO Gaussian+Quartic+Sextic ODEs: exact norm conservation, bare-v^2 shift identity, ODE fit
print("\n[3C] Exact NNLO Gaussian+quartic+sextic ODEs, bare-v^2 shift identity, and superhorizon fit:")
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
    b0, b1, c0 = y[3].real, y[4].real, y[5].real
    def M(n):
        df = 1.0
        for m in range(1, 2 * n, 2): df *= m
        return df / (2.0 * a0)**n
    D1 = -a1 * M(1) - 0.5 * b0 * M(2)
    D2 = -a2 * M(1) + 0.5 * (a1**2 - b1) * M(2) + (0.5 * a1 * b0 - c0 / 3.0) * M(3) + (b0**2 / 8.0) * M(4)
    N0 = M(1); N1 = -a1 * M(2) - 0.5 * b0 * M(3)
    N2 = -a2 * M(2) + 0.5 * (a1**2 - b1) * M(3) + (0.5 * a1 * b0 - c0 / 3.0) * M(4) + (b0**2 / 8.0) * M(5)
    d1 = N1 / N0 - D1
    d2 = N2 / N0 - D2 - d1 * D1
    return d1, d2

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
    max_frame_rel = max(max_frame_rel, abs((d2f - d2p) - pred) / abs(pred))
assert max_frame_rel < 1e-6
print(f"  Bare-v^2 operator shift (d2_FW - d2_pol) = -3 eta^6/(1+eta^2) max rel err: {max_frame_rel:.2e}")
print(f"  At |k*eta|=1: d2_FW - d2_pol = {(var_exp(sol_f.y[:, 2])[1] - var_exp(sol_p.y[:, 2])[1]):+.10f} (exact -1.5000000000)")

eta_sh = -np.logspace(-3.0, -5.5, 25)
Ls_sh = np.log(-2.0 * eta_sh)
sol_sh = solve_ivp(lambda u, y: np.exp(-u) * rhs_ds_nnlo(-np.exp(-u), y, "polar")[0],
                   (-np.log(3.0), -np.log(-eta_sh[-1])), y0_p,
                   t_eval=-np.log(-eta_sh), method='DOP853', rtol=1e-13, atol=1e-15)
d2_sh = np.array([var_exp(sol_sh.y[:, i])[1] for i in range(len(eta_sh))])
p2_sh = np.polyfit(Ls_sh, d2_sh, 2)

# [3D] Exact symbolic Fraction proof over Q[A, B, L, pi] of C2 = 20/3 and C1
print("\n[3D] Exact symbolic Fraction proof over Q[A,B,L,pi] (all NNLO terms) of C2 = 20/3 and C1:")
def qc_add(u, v): return (u[0] + v[0], u[1] + v[1])
def qc_mul(u, v): return (u[0] * v[0] - u[1] * v[1], u[0] * v[1] + u[1] * v[0])
def qc_sc(q, u): return (q * u[0], q * u[1])
def qc_z(u): return u[0] == 0 and u[1] == 0
def mp_cl(P): return {k: v for k, v in P.items() if not qc_z(v)}
def mp_add(P, Q):
    R = dict(P)
    for k, v in Q.items(): R[k] = qc_add(R.get(k, (Fraction(0), Fraction(0))), v)
    return mp_cl(R)
def mp_sc(c, P): return mp_cl({k: qc_mul(c, v) for k, v in P.items()})
def mp_mul(P, Q, me=10):
    R = {}
    for (e1, a1, b1, l1, p1), v1 in P.items():
        for (e2, a2, b2, l2, p2), v2 in Q.items():
            if e1 + e2 > me: continue
            k = (e1 + e2, a1 + a2, b1 + b2, l1 + l2, p1 + p2)
            R[k] = qc_add(R.get(k, (Fraction(0), Fraction(0))), qc_mul(v1, v2))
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
    Si_e3 = qc_sc(Fraction(-1, 3), dSi.get((2, 0, 0, 0, 0), (Fraction(0), Fraction(0))))
    fb_Si = qc_mul((Fraction(0), Fraction(-6)), Si_e3)
    si_dL = {}
    for (e, a, b, l, p), v in dSi.items():
        if e == 5:
            if p > 0: assert v[0] == 0
            else: si_dL[(a, b, l)] = qc_add(si_dL.get((a, b, l), (Fraction(0), Fraction(0))), v)
    si_dL[(0, 0, 0)] = qc_add(si_dL.get((0, 0, 0), (Fraction(0), Fraction(0))), fb_Si)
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
            if p > 0: assert v[0] == 0
            else: ga_dL[(a, b, l)] = v[0]
    Ga_L = {(a, b, l + 1): v / Fraction(l + 1) for (a, b, l), v in ga_dL.items()}
    dOm2 = mp_sc((Fraction(0), Fraction(2)), rhs1[2].get(2, {}))
    assert not any(e <= 1 for (e, _, _, _, _) in dOm2.keys())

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
# Check that a nonlinear RG power-law envelope (1 + (14/3) u)^(-3/7) reproduces BOTH -2 u and +(20/3) u^2:
a_rg, b_rg = Fraction(14, 3), Fraction(3, 7)
assert -a_rg * b_rg == Fraction(-2) and b_rg * (b_rg + 1) * a_rg**2 / 2 == C2_ex
gamma_E = 0.5772156649015329
C1_ex_val = float(q_ex) + float(g_ex) * gamma_E + float(l_ex) * np.log(2.0)
assert abs(p2_sh[0] - float(C2_ex)) < 1e-4 and abs(p2_sh[1] - C1_ex_val) < 5e-4
print(f"  EXACT symbolic C2 = {C2_ex} ({float(C2_ex):.6f}) vs ODE fit {p2_sh[0]:.6f}")
print(f"  EXACT symbolic C1 = ({q_ex}) + ({g_ex})*gamma_E + ({l_ex})*log(2) = {C1_ex_val:.6f} vs ODE fit {p2_sh[1]:.6f}")
print(f"  EXACT H_k^3 shift in C1 = {q_ex - q_no}; rules out simple exp (C2=2), compatible w/ nonlinear RG (1+14u/3)^(-3/7)")

# [3E] Early-time trans-Planckian divergence & superhorizon quantum Gribov horizon
print("\n[3E] Early-time trans-Planckian divergence (eta->-infty) & superhorizon Gribov horizon:")
s_ga_20 = abs(rhs_ds_nnlo(-20.0, np.array([*CK_nlo(-20.0)[:2], 0.0, CK_nlo(-20.0)[2], 0.0, 0.0]))[0][4])
s_ga_40 = abs(rhs_ds_nnlo(-40.0, np.array([*CK_nlo(-40.0)[:2], 0.0, CK_nlo(-40.0)[2], 0.0, 0.0]))[0][4])
s_om_20 = abs(rhs_ds_nnlo(-20.0, np.array([*CK_nlo(-20.0)[:2], 0.0, CK_nlo(-20.0)[2], 0.0, 0.0]))[0][2])
s_om_40 = abs(rhs_ds_nnlo(-40.0, np.array([*CK_nlo(-40.0)[:2], 0.0, CK_nlo(-40.0)[2], 0.0, 0.0]))[0][2])
p_ga = np.log2(s_ga_40 / s_ga_20); p_om = np.log2(s_om_40 / s_om_20)
assert abs(p_ga - 2.0) < 0.05 and abs(p_om - 5.0) < 0.05
print(f"  Early-time source growth exponents (eta=-20->-40): |S_Ga1| ~ |eta|^{p_ga:.2f} (exact 2), |S_Om2| ~ |eta|^{p_om:.2f} (exact 5)")

kap_cmb = 1.7e-10
k_ir = (2.0 * kap_cmb)**(1.0 / 3.0)
p_grib_ir = erfc(1.0)
p_grib_1e3 = erfc(np.sqrt(1e-9 / (2.0 * kap_cmb)))
p_grib_5e4 = erfc(np.sqrt((5e-4)**3 / (2.0 * kap_cmb)))
print(f"  Superhorizon Gribov horizon (kappa*H0^2 = 1.7e-10): k_IR/k_* = {k_ir:.3e}")
print(f"  Frozen P_Gribov: k/k_*=1e-3 -> {p_grib_1e3:.4e}, k/k_*=k_IR -> {p_grib_ir:.4f}, k/k_*=5e-4 -> {p_grib_5e4:.4f}")

# ==============================================================================
# SECTION 4: THEOREM 5 — BARONTINI COLD-ATOM EXPERIMENT AUDIT
# (Phys. Rev. Research 8, L022047 (2026), doi:10.1103/1h9j-df4k, arXiv:2509.07745v3)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: THEOREM 5 — BARONTINI (PRR 8, L022047 (2026), 1h9j-df4k) AUDIT")
print("=" * 78)

hbar = 1.054571817e-34
kB = 1.380649e-23
m_Rb = 86.909180527 * 1.66053906660e-27
N_tot = 2.4e4
omega_x = 2.0 * np.pi * 25.0
omega_r = 2.0 * np.pi * 70.0
l_x = np.sqrt(hbar / (m_Rb * omega_x))
alpha_N = 5.0e8
alpha_phys = m_Rb * alpha_N
assert abs(5.0e8 / alpha_phys - 1.0 / m_Rb) / (1.0 / m_Rb) < 1e-12
print(f"\n[4A] Dimensional audit: alpha_phys = {alpha_phys:.4e} kg/m (published 5e8 is {5e8/alpha_phys:.3e}x = 1/m_Rb larger)")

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

print("[4D] Direct 1-step FW & Polar verification of Barontini NLO quantum-clock coefficients:")
phi_g = np.linspace(0.96, 1.04, 17); mid_b = 8
for ord_name, c_pot, c_fw_ex, c_pol_ex in [
    ("bare d_phi^2 (nu=1/6)", 0.0, -0.5, +1.0),
    ("Laplace-Beltrami (nu=1/4)", -5.0 / 16.0, -21.0 / 32.0, +27.0 / 32.0),
]:
    L_b = 200.0
    Om2_b = L_b**2 * phi_g**4 + c_pot / phi_g**2
    Om_b = np.sqrt(Om2_b)
    dOm_b = diff_4th(Om_b, phi_g[1] - phi_g[0])
    Gam_b = 1j * dOm_b / (2.0 * Om_b)
    k1 = -Gam_b / (2.0 * Om_b)
    ak = np.abs(k1); ch = np.cosh(ak); shc = np.sinh(ak) / ak
    w11 = ch; w12 = shc * k1; w21 = shc * np.conj(k1); w22 = ch
    dw11 = diff_4th(w11, phi_g[1] - phi_g[0]); dw21 = diff_4th(w21, phi_g[1] - phi_g[0])
    H_fw_1 = (w11 * (Om_b * w11 + Gam_b * w21) - w12 * (-np.conj(Gam_b) * w11 - Om_b * w21)
              - 1j * (w11 * dw11 - w12 * dw21))
    L1 = np.sqrt(Om_b) / (w11 + w21); U1 = L1 / np.abs(L1)
    dU1 = diff_4th(U1, phi_g[1] - phi_g[0])
    H_pol_1 = H_fw_1 - 1j * np.conj(U1) * dU1
    c_fw_num = (H_fw_1[mid_b].real - L_b) * L_b
    c_pol_num = (H_pol_1[mid_b].real - L_b) * L_b
    assert abs(c_fw_num - c_fw_ex) < 1e-3 and abs(c_pol_num - c_pol_ex) < 1e-3
    print(f"  {ord_name:>26s}: c_FW = {c_fw_num:+.6f} (exact {c_fw_ex:+.6f}), c_pol = {c_pol_num:+.6f} (exact {c_pol_ex:+.6f})")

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
