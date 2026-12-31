#!/usr/bin/env python3
"""
Standalone verification script for PC-006648 (PC-6648):
Asymptotic Rm and Pm scaling of the magnetic field-reversal scale k_rev
in tearing-limited fluctuation dynamos.

Uses only Python 3 stdlib, numpy, and scipy (no network access).
Reproduces every analytical theorem (including full-parity & Bloch-Floquet
extensions of Theorems 1 & 1B with exact integer SOS certificate), spectral
eigenvalue, nonlinear 2D viscoresistive/Stokes-MHD PDE result, 3D polarization
identity & dissipation-budget audit, and quantitative GKS22 (PRX 12, 041027)
+ Schekochihin et al. (2004) diagnostic test reported in SOLUTION.md.
"""
import os
for _env in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

from collections import defaultdict
from fractions import Fraction
import time
import numpy as np
from scipy.integrate import simpson
from scipy.linalg import eig, eigvals
from scipy.optimize import brentq, minimize_scalar

T_GLOBAL = time.time()

# =============================================================================
# PART 1: EXACT 6TH-ORDER SINUSOIDAL STIELTJES CF, FULL-PARITY & BLOCH-FLOQUET
#         STABILITY PROOF, AND MULTI-PROFILE CHEBYSHEV SOLVERS
# =============================================================================

def cf_residual(gamma, k, S, Pm, N=800):
    """Exact tridiagonal Stieltjes continued fraction R_0(gamma; k, S, Pm) for B_0 = sin(x)."""
    k2 = k * k
    invS = 1.0 / S
    nu = Pm * invS
    n_last = 2 * N - 1
    R = gamma + nu * (n_last * n_last + k2)
    for l in range(N - 1, 0, -1):
        m = 2 * l
        m2 = m * m
        num = 0.25 * k2 * (m2 + k2 - 1.0)
        n_hi = 2 * l + 1
        R = (gamma + invS * (m2 + k2)) + (num / (n_hi * n_hi + k2)) / R
        n_lo = 2 * l - 1
        R = (gamma + nu * (n_lo * n_lo + k2)) + (num / (n_lo * n_lo + k2)) / R
    p0 = 0.5 * k2 * (1.0 - k2) / (1.0 + k2)
    return (gamma + invS * k2) - p0 / R

def cf_residual_stokes(g_hat, k, H, N=600):
    """Exact Stokes-limit (Pm -> inf) Stieltjes continued fraction for gamma_hat = gamma * Pm^{1/2}."""
    k2 = k * k
    invH = 1.0 / H
    n_last = 2 * N - 1
    R = invH * (n_last * n_last + k2)
    for l in range(N - 1, 0, -1):
        m = 2 * l
        m2 = m * m
        num = 0.25 * k2 * (m2 + k2 - 1.0)
        n_hi = 2 * l + 1
        R = (g_hat + invH * (m2 + k2)) + (num / (n_hi * n_hi + k2)) / R
        n_lo = 2 * l - 1
        R = (invH * (n_lo * n_lo + k2)) + (num / (n_lo * n_lo + k2)) / R
    p0 = 0.5 * k2 * (1.0 - k2) / (1.0 + k2)
    return (g_hat + invH * k2) - p0 / R

def solve_gamma_cf(k, S, Pm, N=600):
    if k <= 0.0 or k >= 1.0:
        return 0.0
    if Pm > 0.0:
        if cf_residual(0.0, k, S, Pm, N=N) >= 0.0:
            return 0.0
        lo = 0.0
    else:
        lo = 1e-14
        if cf_residual(lo, k, S, Pm, N=N) >= 0.0:
            return 0.0
    hi = 0.5
    while cf_residual(hi, k, S, Pm, N=N) < 0.0:
        hi *= 2.0
    return brentq(cf_residual, lo, hi, args=(k, S, Pm, N), xtol=1e-15, rtol=1e-13)

def solve_gamma_stokes(k, H, N=600):
    if k <= 0.0 or k >= 1.0 or H <= np.sqrt(2.0):
        return 0.0
    if cf_residual_stokes(0.0, k, H, N=N) >= 0.0:
        return 0.0
    hi = 0.5
    while cf_residual_stokes(hi, k, H, N=N) < 0.0:
        hi *= 2.0
    return brentq(cf_residual_stokes, 0.0, hi, args=(k, H, N), xtol=1e-15, rtol=1e-13)

def find_max_gamma(S, Pm, N=350):
    if Pm > 0.0 and S / np.sqrt(Pm) <= np.sqrt(2.0) * 1.00001:
        return 0.0, 0.0
    k_est = min(0.75, max(1e-4, 0.65 * S**(-1.0 / 7.0) * (1.0 + Pm)**(1.0 / 14.0)))
    lo = np.log(max(1e-6, k_est / 6.0))
    hi = np.log(min(0.999, k_est * 3.5))
    if Pm > 0.0 and S / np.sqrt(Pm) < 6.0:
        lks = np.linspace(np.log(1e-4), hi, 14)
        gs = [solve_gamma_cf(np.exp(lk), S, Pm, N=N) for lk in lks]
        im = int(np.argmax(gs))
        if gs[im] <= 0.0:
            return 0.0, 0.0
        lo, hi = lks[max(0, im - 1)], lks[min(len(lks) - 1, im + 1)]
    res = minimize_scalar(lambda lk: -solve_gamma_cf(np.exp(lk), S, Pm, N=N),
                          bounds=(lo, hi), method='bounded', options={'xatol': 1e-8})
    return -res.fun, np.exp(res.x)

def find_max_stokes(H, N=350):
    if H <= np.sqrt(2.0) * 1.00001:
        return 0.0, 0.0
    k_est = min(0.70, max(1e-4, 0.62 * H**(-1.0 / 7.0)))
    lo = np.log(max(1e-5, k_est / 6.0))
    hi = np.log(min(0.999, k_est * 3.5))
    if H < 6.0:
        lks = np.linspace(np.log(1e-4), hi, 14)
        gs = [solve_gamma_stokes(np.exp(lk), H, N=N) for lk in lks]
        im = int(np.argmax(gs))
        if gs[im] <= 0.0:
            return 0.0, 0.0
        lo, hi = lks[max(0, im - 1)], lks[min(len(lks) - 1, im + 1)]
    res = minimize_scalar(lambda lk: -solve_gamma_stokes(np.exp(lk), H, N=N),
                          bounds=(lo, hi), method='bounded', options={'xatol': 1e-8})
    return -res.fun, np.exp(res.x)

def dense_sin_check(k, S, Pm, N=40):
    m = 2.0 * np.arange(N)
    n = 2.0 * np.arange(N) + 1.0
    D_psi = -(m**2 + k**2)
    D_phi = -(n**2 + k**2)
    A = np.zeros((2 * N, 2 * N))
    for l in range(N):
        A[l, l] = (1.0 / S) * D_psi[l]
        A[N + l, N + l] = (Pm / S) * D_phi[l]
    s2 = 1.0 / np.sqrt(2.0)
    A[0, N] = k * s2
    A[N, 0] = -(k / D_phi[0]) * s2 * (D_psi[0] + 1.0)
    for l in range(1, N):
        A[l, N + l] = 0.5 * k
        A[N + l, l] = -(k / D_phi[l]) * 0.5 * (D_psi[l] + 1.0)
        A[l, N + l - 1] = -0.5 * k
        A[N + l - 1, l] = -(k / D_phi[l - 1]) * (-0.5) * (D_psi[l] + 1.0)
    W = np.empty(2 * N)
    W[0] = -(1.0 - k * k)
    W[1:N] = m[1:]**2 + k * k - 1.0
    W[N:] = n**2 + k * k
    A_off = A - np.diag(np.diag(A))
    WA_off = W[:, None] * A_off
    skew_err = float(np.max(np.abs(WA_off + WA_off.T))) / float(np.max(np.abs(WA_off)))
    ev = eigvals(A)
    n_pos = int(np.sum(ev.real > 1e-12))
    return float(np.max(ev.real)), skew_err, n_pos

def verify_exact_floquet_sos_certificate():
    """Exact arbitrary-precision integer SOS certificate proving F(q*, k) > 1 on
       q* in [0, 1), 0 < s = k^2 < 1 - q*^2 (Theorem 1 all-parity & Bloch-Floquet proof)."""
    def p_add(A, B, scale=1):
        C = defaultdict(int, A)
        for key, v in B.items():
            C[key] += scale * v
            if C[key] == 0:
                del C[key]
        return dict(C)

    def p_mul(A, B):
        C = defaultdict(int)
        for (i1, j1), v1 in A.items():
            for (i2, j2), v2 in B.items():
                C[(i1 + i2, j1 + j2)] += v1 * v2
        return {key: v for key, v in C.items() if v != 0}

    def p_pow(A, n):
        R = {(0, 0): 1}
        for _ in range(n):
            R = p_mul(R, A)
        return R

    def p_eval(P, av, cv):
        return sum(v * (av**i) * (cv**j) for (i, j), v in P.items())

    A = {(0, 0): 1, (1, 0): 1}      # 1 + a
    a = {(1, 0): 1}
    c = {(0, 1): 1}
    one_2a = {(0, 0): 1, (1, 0): 2} # 1 + 2a
    Ac = p_add(A, c)                # 1 + a + c
    X = p_mul(p_pow(A, 2), Ac)      # (1 + a)^2 (1 + a + c)
    S = p_mul(c, one_2a)            # s * X
    T = p_mul(A, one_2a)            # (1 - K0) * X
    K0 = p_add(p_mul(p_pow(a, 2), Ac), S)
    Km1 = p_add(Ac, S)
    Kp1 = p_add(p_mul(p_pow(one_2a, 2), Ac), S)
    Km2 = p_add(p_mul(p_pow({(0, 0): 2, (1, 0): 1}, 2), Ac), S)
    Wm2 = p_add(Km2, X, -1)
    Km3 = p_add(p_mul(p_pow({(0, 0): 3, (1, 0): 2}, 2), Ac), S)
    K3sq = p_pow(Km3, 2)
    di = p_add(p_mul({(0, 0): 4}, p_mul(Km2, K3sq)), p_mul({(0, 0): 2}, p_mul(p_mul(S, Wm2), X)))
    NM = p_add(p_mul(p_pow(Km1, 2), di), p_mul({(0, 0): 2}, p_mul(p_mul(S, Wm2), p_mul(X, K3sq))))
    DM = p_mul({(0, 0): 2}, di)
    Kp1sq = p_pow(Kp1, 2)
    ST = p_mul(S, T)
    Pc = p_add(
        p_add(p_mul({(0, 0): 4}, p_mul(K0, p_mul(Kp1sq, NM))),
              p_mul({(0, 0): 2}, p_mul(X, p_mul(ST, NM))), -1),
        p_mul(DM, p_mul(X, p_mul(ST, Kp1sq))), -1,
    )
    neg = [(key, v) for key, v in sorted(Pc.items()) if v < 0]
    min_disc = None
    for (i, j), v in neg:
        assert j == 1
        vL, vR = Pc.get((i, 0), 0), Pc.get((i, 2), 0)
        disc = 4 * vL * vR - v * v
        assert vL > 0 and vR > 0 and disc > 0
        min_disc = disc if min_disc is None else min(min_disc, disc)
    # Verify a=0 slice strictly positive for all c > 0
    a0_vals = [v for (i, j), v in Pc.items() if i == 0]
    assert len(a0_vals) > 0 and all(v > 0 for v in a0_vals)
    # Cross-check exact polynomial against direct floating-point F(q*, k)
    max_rel = 0.0
    for av, cv in [(0.0, 0.5), (0.3, 1.2), (1.0, 0.4), (5.0, 0.8)]:
        q = av / (1.0 + av)
        s = (cv / (1.0 + av + cv)) * (1.0 - q * q)
        K0v = q * q + s; Km1v = (1.0 - q)**2 + s; Kp1v = (1.0 + q)**2 + s
        Km2v = (2.0 - q)**2 + s; Wm2v = Km2v - 1.0; Km3v = (3.0 - q)**2 + s
        Mv = 0.5 * Km1v**2 + 1.0 / (4.0 * Km2v / (s * Wm2v) + 2.0 / Km3v**2)
        d_dir = 4.0 * K0v / (s * (1.0 - K0v)) - 2.0 / Kp1v**2 - 1.0 / Mv
        d_pc = p_eval(X, av, cv) * p_eval(Pc, av, cv) / (p_eval(ST, av, cv) * p_eval(Kp1sq, av, cv) * p_eval(NM, av, cv))
        max_rel = max(max_rel, abs(d_dir - d_pc) / abs(d_dir))
    assert max_rel < 1e-14
    return len(Pc), len(neg), min_disc, max_rel

def floquet_2d_all_parities_eigs(k, H, Pm, q=0.0, mu=0.0, M=22):
    """Full complex Fourier-Bloch 2-field (psi, phi) matrix on m in [-M, M] (ALL parities & Floquet q)."""
    ms = np.arange(-M, M + 1, dtype=float)
    n = len(ms)
    kap = ms + q
    D = -(kap**2 + k * k)
    invD = 1.0 / D
    S_mat = np.zeros((n, n), dtype=complex)
    for j in range(n - 1):
        S_mat[j + 1, j] = -0.5j
        S_mat[j, j + 1] = +0.5j
    invS = 1.0 / (H * np.sqrt(Pm))
    nu = Pm * invS
    F = S_mat + mu * np.eye(n)
    A = np.zeros((2 * n, 2 * n), dtype=complex)
    A[0:n, 0:n] = np.diag(invS * D)
    A[0:n, n:2 * n] = k * F
    A[n:2 * n, 0:n] = -k * (invD[:, None] * (F * D[None, :] + S_mat))
    A[n:2 * n, n:2 * n] = np.diag(nu * D)
    return eigvals(A)

def chain_Hcrit_mu0(q_star, k, M=22):
    """Exact marginal H_crit(q*, k) for single Bloch-Floquet chain (mu=0, q* in [0, 1))."""
    ls = np.arange(-M, M + 1, dtype=float)
    kp = 2.0 * ls + q_star
    kf = 2.0 * ls + 1.0 + q_star
    N = len(ls)
    Dp = -(kp**2 + k * k)
    Df = -(kf**2 + k * k)
    S_pf = np.zeros((N, N), dtype=complex)
    for idx in range(N):
        if idx - 1 >= 0:
            S_pf[idx, idx - 1] = -0.5j
        S_pf[idx, idx] = +0.5j
    S_fp = S_pf.conj().T
    K_op = -(k * k) * (1.0 / Df**2)[:, None] * (S_fp @ (((Dp + 1.0) / Dp)[:, None] * S_pf))
    ev = eigvals(K_op)
    rp = ev[(np.abs(ev.imag) < 1e-8) & (ev.real > 1e-14)].real
    return float(1.0 / np.sqrt(np.max(rp))) if len(rp) > 0 else np.inf

def get_stokes_eigenmode(k, H, N=150):
    """Exact stable backward-CF eigenvector reconstruction for B_0 = sin(x) in Stokes limit."""
    g_h = solve_gamma_stokes(k, H, N=N)
    k2 = k * k
    invH = 1.0 / H
    R = np.zeros(2 * N)
    n_last = 2 * N - 1
    R[2 * N - 1] = invH * (n_last * n_last + k2)
    for l in range(N - 1, 0, -1):
        m = 2 * l
        m2 = m * m
        num = 0.25 * k2 * (m2 + k2 - 1.0)
        n_hi = 2 * l + 1
        R[2 * l] = (g_h + invH * (m2 + k2)) + (num / (n_hi * n_hi + k2)) / R[2 * l + 1]
        n_lo = 2 * l - 1
        R[2 * l - 1] = (invH * (n_lo * n_lo + k2)) + (num / (n_lo * n_lo + k2)) / R[2 * l]
    v = np.zeros(2 * N)
    v[0] = 1.0
    l0 = -(k / (1.0 + k2)) * (1.0 / np.sqrt(2.0)) * (1.0 - k2)
    v[1] = -(l0 / R[1]) * v[0]
    for l in range(1, N):
        v[2 * l] = -(0.5 * k / R[2 * l]) * v[2 * l - 1]
        n_hi = 2 * l + 1
        l_even = -(k / (n_hi * n_hi + k2)) * 0.5 * (1.0 - (2 * l)**2 - k2)
        v[2 * l + 1] = -(l_even / R[2 * l + 1]) * v[2 * l]
    a = v[0::2]
    psi_x0 = a[0] / np.sqrt(2.0) + np.sum(a[1:])
    return g_h, a / psi_x0

def cheb_diff(N):
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1)
    c[0] = 2.0; c[-1] = 2.0
    c *= (-1.0) ** np.arange(N + 1)
    X = np.tile(x, (N + 1, 1)).T
    D = np.outer(c, 1.0 / c) / (X - X.T + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    return D, x

def solve_cheb_profile(profile, k, S_or_H, Pm=0.0, N=120, L_map=2.5, stokes=True):
    D, xi = cheb_diff(N)
    xi_i = xi[1:-1]
    x_i = L_map * xi_i / (1.0 - xi_i**2)
    s = (1.0 - xi_i**2)**2 / (L_map * (1.0 + xi_i**2))
    Dx = s[:, None] * D[1:-1, 1:-1]
    D2 = Dx @ Dx - (k * k) * np.eye(N - 1)
    ax = np.clip(np.abs(x_i), 0.0, 300.0)
    sh2 = np.where(ax < 250.0, 4.0 * np.exp(-2.0 * ax) / (1.0 + np.exp(-2.0 * ax))**2, 0.0)
    th = np.tanh(x_i)
    if profile == 'harris':
        B0 = th
        B0pp = -2.0 * th * sh2
    elif profile == 'pucci_n2':
        norm = 1.5 * np.sqrt(3.0)
        B0 = norm * th * sh2
        B0pp = norm * 4.0 * th * sh2 * (3.0 * th**2 - 2.0)
    else:
        raise ValueError(profile)
    M = N // 2
    P_e = np.zeros((N - 1, M))
    for i in range(M):
        P_e[i, i] = 1.0
        if i < M - 1:
            P_e[N - 2 - i, i] = 1.0
    P_o = np.zeros((N - 1, M - 1))
    for i in range(M - 1):
        P_o[i, i] = 1.0
        P_o[N - 2 - i, i] = -1.0
    D2_e = (D2 @ P_e)[:M, :]
    D2_o = (D2 @ P_o)[:M - 1, :]
    B0_o = B0[:M - 1]
    B0pp_o = B0pp[:M - 1]
    if stokes:
        H = S_or_H
        rhs_psi = B0_o[:, None] * D2_e[:M - 1, :]
        rhs_psi[:, :M - 1] -= np.diag(B0pp_o)
        X = np.linalg.solve(D2_o @ D2_o, rhs_psi)
        A = (1.0 / H) * D2_e
        A[:M - 1, :] += (H * k * k) * (B0_o[:, None] * X)
        ev = np.linalg.eigvals(A)
        real_ev = ev[np.abs(ev.imag) < 1e-6].real
        return float(np.max(real_ev)) if len(real_ev) > 0 else 0.0
    else:
        S = S_or_H
        n_tot = 2 * M - 1
        LHS = np.zeros((n_tot, n_tot))
        RHS = np.zeros((n_tot, n_tot))
        LHS[:M, :M] = np.eye(M)
        RHS[:M, :M] = (1.0 / S) * D2_e
        RHS[:M - 1, M:] = k * np.diag(B0_o)
        LHS[M:, M:] = D2_o
        RHS[M:, M:] = (Pm / S) * (D2_o @ D2_o)
        coup = B0_o[:, None] * D2_e[:M - 1, :]
        coup[:, :M - 1] -= np.diag(B0pp_o)
        RHS[M:, :M] = -k * coup
        ev = eig(RHS, LHS, right=False)
        ev = ev[np.isfinite(ev)]
        real_ev = ev[np.abs(ev.imag) < 1e-6].real
        return float(np.max(real_ev)) if len(real_ev) > 0 else 0.0

def find_max_cheb(profile, S_or_H, Pm=0.0, N=120, L_map=2.5, stokes=True):
    k_hi = 0.98 if profile == 'harris' else 2.20
    if profile == 'harris':
        k_est = min(0.7, max(1e-3, 0.5 * S_or_H**(-0.25) * (1.0 if stokes else (1.0 + Pm)**0.125)))
    else:
        k_est = min(1.5, max(1e-3, 0.8 * S_or_H**(-1.0 / 7.0) * (1.0 if stokes else (1.0 + Pm)**(1.0 / 14.0))))
    lo = np.log(max(1e-4, k_est / 6.0))
    hi = np.log(min(k_hi, k_est * 4.0))
    lks = np.linspace(lo, hi, 11)
    gs = [solve_cheb_profile(profile, np.exp(lk), S_or_H, Pm, N=N, L_map=L_map, stokes=stokes) for lk in lks]
    im = int(np.argmax(gs))
    if gs[im] <= 0.0:
        return 0.0, 0.0
    res = minimize_scalar(
        lambda lk: -solve_cheb_profile(profile, np.exp(lk), S_or_H, Pm, N=N, L_map=L_map, stokes=stokes),
        bounds=(lks[max(0, im - 1)], lks[min(len(lks) - 1, im + 1)]),
        method='bounded', options={'xatol': 1e-6})
    return -res.fun, np.exp(res.x)

print("=" * 78)
print("[1] THEOREM 1: EXACT 6TH-ORDER TEARING, ALL PARITIES & BLOCH-FLOQUET PROOF")
print("=" * 78)

g_dense, skew_err, n_pos_ev = dense_sin_check(0.2, 1e4, 10.0, N=40)
g_cf = solve_gamma_cf(0.2, 1e4, 10.0, N=40)
diff_dc = abs(g_dense - g_cf)
print(f"Dense vs CF cross-check (N=40, k=0.2, S=1e4, Pm=10): dense={g_dense:.15e}, CF={g_cf:.15e}, diff={diff_dc:.2e}, n_unstable={n_pos_ev}, skew_err={skew_err:.2e}")
assert diff_dc < 1e-14 and skew_err < 1e-14 and n_pos_ev == 1

# Exact all-4-parity (q=0) check on full complex Fourier basis (m in [-36, 36]) at S=1e4, Pm=10 (H=3162.3)
ev_full_q0 = floquet_2d_all_parities_eigs(0.2, 1e4 / np.sqrt(10.0), 10.0, q=0.0, mu=0.0, M=36)
n_uns_all4 = int(np.sum(ev_full_q0.real > 1e-12))
g_full_q0 = float(np.max(ev_full_q0.real))
print(f"All-4-parity q=0 full-Fourier check (k=0.2, S=1e4, Pm=10, M=36): max_Re={g_full_q0:.15e}, |full-CF|={abs(g_full_q0 - g_cf):.2e}, total_unstable_across_all_4_subspaces={n_uns_all4}")
assert abs(g_full_q0 - g_cf) < 1e-14 and n_uns_all4 == 1

# Exact integer SOS certificate for all parities & all Bloch-Floquet modes q in (-1/2, 1/2] at H <= sqrt(2)
n_terms_pc, n_neg_pc, min_disc_pc, max_rel_pc = verify_exact_floquet_sos_certificate()
print(f"Exact integer SOS certificate for P_c(a,c) > 0 (all parities & all Floquet q in (-1/2,1/2], H<=sqrt(2)):")
print(f"  {n_terms_pc} nonzero integer monomials = {n_terms_pc - 3*n_neg_pc} strictly positive + {n_neg_pc} disjoint strictly positive quadratics (min 4*P0*P2-P1^2={min_disc_pc}, float_crosscheck={max_rel_pc:.2e})")

# Numerical Floquet marginal stability curve H_crit(q*) across q* in [0, 1) (both chains!)
fl_pts = []
for qs in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99):
    if qs == 0.0:
        hc = chain_Hcrit_mu0(0.0, 1e-5, M=22)
    else:
        ks_q = np.geomspace(1e-5, np.sqrt(1.0 - qs * qs) * 0.999, 45)
        hs_q = [chain_Hcrit_mu0(qs, kv, M=22) for kv in ks_q]
        im_q = int(np.argmin(hs_q))
        res_q = minimize_scalar(lambda kv: chain_Hcrit_mu0(qs, kv, M=22),
                                bounds=(ks_q[max(0, im_q - 1)], ks_q[min(len(ks_q) - 1, im_q + 1)]),
                                method='bounded', options={'xatol': 1e-5})
        hc = float(res_q.fun)
    fl_pts.append((qs, hc))
    if qs > 0.0:
        assert hc > np.sqrt(2.0) + 0.05
print("Floquet marginal curve H_crit(q*) (q*->1- limit 4*sqrt(2)/3=1.8856): " + ", ".join(f"q*={q:.2f}:{h:.4f}" for q, h in fl_pts))

# Full complex-gamma stability check at H = sqrt(2) across ALL parities, Floquet q, k, and Pm
H_s2 = np.sqrt(2.0)
worst_fl = -1e9
for Pm_c in (0.1, 1.0, 10.0, 100.0):
    for q_c in (0.0, 0.05, 0.25, 0.5):
        for k_c in (0.01, 0.1, 0.25, 0.5):
            ev_c = floquet_2d_all_parities_eigs(k_c, H_s2, Pm_c, q=q_c, mu=0.0, M=12)
            worst_fl = max(worst_fl, float(np.max(ev_c.real)))
print(f"Complex-gamma all-parity & Floquet stability check at H=sqrt(2): max_Re(gamma)={worst_fl:+.4e} < 0")
assert worst_fl < 0.0

g_below = solve_gamma_stokes(1e-3, H_s2 * (1.0 - 1e-4), N=200)
g_above = solve_gamma_stokes(1e-3, H_s2 * (1.0 + 1e-4), N=200)
print(f"Exact sinusoidal threshold H_crit=sqrt(2)={H_s2:.10f} (at k=1e-3): g(H_c*(1-1e-4))={g_below:.2e}, g(H_c*(1+1e-4))={g_above:.4e}")
assert g_below == 0.0 and g_above > 0.0

# Universal periodic multi-harmonic k->0+ marginal stability (q=0 tearing parity): H_crit = (<psi_0^2>)^{-1/2}
print("Universal periodic fold k->0+ (q=0 tearing parity) threshold H_crit = (0.5 * sum |B_m|^2 / m^2)^(-1/2):")
for c in (0.0, 0.3, 0.5, -0.5, 1.0):
    H_pred = (0.5 * (1.0 + c * c / 9.0))**(-0.5)
    N_m = 36; k0 = 1e-4; M_g = 128
    xg = np.linspace(0.0, 2.0 * np.pi, M_g, endpoint=False)
    B0 = np.sin(xg) + c * np.sin(3.0 * xg)
    B0pp = -np.sin(xg) - 9.0 * c * np.sin(3.0 * xg)
    E = np.zeros((M_g, N_m)); E[:, 0] = 1.0 / np.sqrt(2.0 * np.pi)
    for l in range(1, N_m):
        E[:, l] = np.cos(2.0 * l * xg) / np.sqrt(np.pi)
    O = np.column_stack([np.sin((2 * j + 1) * xg) / np.sqrt(np.pi) for j in range(N_m)])
    dx = 2.0 * np.pi / M_g
    m2 = (2.0 * np.arange(N_m))**2 + k0 * k0
    n2 = (2.0 * np.arange(N_m) + 1.0)**2 + k0 * k0
    B_eo = (E.T * B0) @ O * dx
    C_oe = -(O.T * B0) @ (E * m2) * dx - (O.T * B0pp) @ E * dx
    M_mat = (k0 * k0) * (B_eo / (n2 * n2)) @ C_oe / m2[:, None]
    H_num = 1.0 / np.sqrt(float(np.max(eigvals(M_mat).real)))
    rd = abs(H_num - H_pred) / H_pred
    print(f"  B0=sin(x){c:+.1f}sin(3x): H_pred={H_pred:.10f}, H_num(k=1e-4)={H_num:.10f}, rel_diff={rd:.2e}")
    assert rd < 1e-7

# Exact asymptotic sinusoidal prefactors (S = 1e8, N = 2000; Stokes H = 1e8, N = 2500)
g_inv8, k_inv8 = find_max_gamma(1e8, 0.0, N=2000)
c_g_inv = g_inv8 * (1e8)**(3.0 / 7.0)
c_k_inv = k_inv8 * (1e8)**(1.0 / 7.0)
G_st8, k_st8 = find_max_stokes(1e8, N=2500)
c_g_visc = G_st8 * (1e8)**(3.0 / 7.0)
c_k_visc = k_st8 * (1e8)**(1.0 / 7.0)
Pm_x_sin = (c_g_visc / c_g_inv)**3.5
print(f"Exact sinusoidal n=2 prefactors (S,H=1e8): c_g_inv={c_g_inv:.5f}, c_k_inv={c_k_inv:.5f} | c_g_visc={c_g_visc:.5f}, c_k_visc={c_k_visc:.5f} | Pm_x={Pm_x_sin:.4f}")
assert abs(c_g_inv - 0.6732) < 0.002 and abs(c_g_visc - 0.7984) < 0.002 and abs(Pm_x_sin - 1.82) < 0.02

# Exact Stokes saddle-node turning point H_turn & peak H_peak of G_max(H)
res_pk = minimize_scalar(lambda lH: -find_max_stokes(np.exp(lH), N=300)[0], bounds=(np.log(3.0), np.log(40.0)), method='bounded')
H_peak = float(np.exp(res_pk.x)); G_peak = float(-res_pk.fun)
res_tn = minimize_scalar(lambda lH: np.exp(lH) / find_max_stokes(np.exp(lH), N=300)[0], bounds=(np.log(2.0), np.log(15.0)), method='bounded')
H_turn = float(np.exp(res_tn.x)); Phi_min = float(res_tn.fun)
print(f"Exact Stokes curve G_max(H): peak G={G_peak:.6f} at H_peak={H_peak:.4f}; saddle-node min Phi(H)=H/G_max(H)={Phi_min:.4f} at H_turn={H_turn:.4f}")

# Numerical verification of S_G(H) = -d ln G_max / d ln H < 3/7 across H > H_peak
sg_vals = []
for H_sg, lbl_sg, N_sg in ((15.0, "15", 250), (100.0, "100", 400), (1e4, "1e4", 600), (1e6, "1e6", 1200), (1e8, "1e8", 2200)):
    gp_sg, _ = find_max_stokes(H_sg * np.exp(1e-3), N=N_sg)
    gm_sg, _ = find_max_stokes(H_sg * np.exp(-1e-3), N=N_sg)
    sg = -(np.log(gp_sg) - np.log(gm_sg)) / 2e-3
    sg_vals.append((lbl_sg, sg))
    assert 0.0 < sg < 3.0 / 7.0
print("Stokes slope S_G(H) < 3/7=0.428571 check (H>H_peak): " + ", ".join(f"H={lbl}:{s:.5f}" for lbl, s in sg_vals))

# Exact resistive-separation threshold Re_c(Pm)
print("Exact resistive-separation critical Re_c(Pm) (alpha_A=1):")
for Lam in (1.0, 2.0, 4.0):
    rec_st = float(np.exp(brentq(lambda lRe: np.exp(0.5 * lRe) * find_max_stokes(np.exp(0.5 * lRe), N=300)[0] - Lam, np.log(2.1), np.log(1e9))))
    rec_1 = float(np.exp(brentq(lambda lRe: np.exp(0.5 * lRe) * find_max_gamma(np.exp(0.5 * lRe), 1.0, N=300)[0] - Lam, np.log(2.1), np.log(1e9))))
    rec_10 = float(np.exp(brentq(lambda lRe: np.exp(0.5 * lRe) * np.sqrt(10.0) * find_max_gamma(np.exp(0.5 * lRe) * np.sqrt(10.0), 10.0, N=300)[0] - Lam, np.log(2.1), np.log(1e9))))
    print(f"  Lambda={Lam:.1f}: Re_c(Pm=1)={rec_1:8.2f}, Re_c(Pm=10)={rec_10:8.2f}, Re_c(Pm->inf)={rec_st:8.2f} (Re_c^(1/5)={rec_st**0.2:.3f}, saddle-node Lam*Phi_min={Lam*Phi_min:.2f})")

# Multi-profile Chebyshev collocation cross-check
print("Multi-profile Chebyshev collocation cross-check (finite-(S,H)=(1e5,1e4), N=160, L_map=1.0):")
for prof, p_g, p_pm in (('harris', 0.5, 0.25), ('pucci_n2', 3.0 / 7.0, 2.0 / 7.0)):
    g120 = solve_cheb_profile(prof, 0.3, 100.0, N=120, L_map=3.0, stokes=True)
    g160 = solve_cheb_profile(prof, 0.3, 100.0, N=160, L_map=3.0, stokes=True)
    g_fin = solve_cheb_profile(prof, 0.3, 100.0 * 1e3, Pm=1e6, N=120, L_map=3.0, stokes=False) * 1e3
    g_inv5, _ = find_max_cheb(prof, 1e5, Pm=0.0, N=160, L_map=1.0, stokes=False)
    g_st4, _ = find_max_cheb(prof, 1e4, N=160, L_map=1.0, stokes=True)
    c_i = g_inv5 * (1e5)**p_g
    c_v = g_st4 * (1e4)**p_g
    pm_x = (c_v / c_i)**(1.0 / p_pm)
    print(f"  {prof:8s}: N120 vs N160 diff={abs(g120 - g160):.2e}, Pm=1e6 vs Stokes diff={abs(g160 - g_fin):.2e} | finite-(1e5,1e4): c_inv={c_i:.4f}, c_visc={c_v:.4f}, Pm_x={pm_x:.3f}")
    assert abs(g120 - g160) < 1e-10 and abs(g160 - g_fin) < 1e-5
    if prof == 'pucci_n2':
        assert abs(pm_x - Pm_x_sin) / Pm_x_sin < 0.05
    else:
        assert 0.80 < pm_x < 1.00
gp_lo = max(solve_cheb_profile('pucci_n2', k, 2.5, N=120, L_map=4.0, stokes=True) for k in (0.05, 0.15, 0.25, 0.35))
gp_hi = max(solve_cheb_profile('pucci_n2', k, 2.75, N=120, L_map=4.0, stokes=True) for k in (0.05, 0.15, 0.25, 0.35))
print(f"  pucci_n2 finite threshold check: max_g(H=2.5)={gp_lo:+.2e} < 0, max_g(H=2.75)={gp_hi:+.4e} > 0 (H_crit ~ 2.68)")
assert gp_lo < 0.0 and gp_hi > 0.0

# =============================================================================
# PART 1B: THEOREM 1B — EXACT 3D OBLIQUE-MODE, GUIDE-FIELD & FLOQUET EXTENSION
# =============================================================================
print("\n" + "=" * 78)
print("[1B] THEOREM 1B: 3D OBLIQUE-MODE, GUIDE-FIELD & FLOQUET TEARING EXTENSION")
print("=" * 78)

def full_3d_4field_eigs(k, theta, S, Pm, b_g=0.0, q=0.0, M=36):
    """Exact 3D incompressible viscoresistive MHD 4-field (u_x, u_z, b_x, b_z) dense matrix
       with Bloch-Floquet quasimomentum q for B_0(x) = sin(x) e_y + b_g e_z."""
    ky = k * np.cos(theta); kz = k * np.sin(theta); k2 = k * k
    ms = np.arange(-M, M + 1, dtype=float); n = len(ms)
    kap = ms + q
    D = -(kap**2 + k2); invD = 1.0 / D; dx_op = 1j * kap
    S_mat = np.zeros((n, n), dtype=complex); C_mat = np.zeros((n, n), dtype=complex)
    for j in range(n - 1):
        S_mat[j + 1, j] = -0.5j; C_mat[j + 1, j] = 0.5
        S_mat[j, j + 1] = 0.5j;  C_mat[j, j + 1] = 0.5
    iF = 1j * (ky * S_mat + (kz * b_g) * np.eye(n))
    invS = 1.0 / S; nu = Pm * invS
    M_bx = (-2j * ky) * ((dx_op * invD)[:, None] * C_mat) + iF
    A = np.zeros((4 * n, 4 * n), dtype=complex)
    A[0:n, 0:n] = np.diag(nu * D)
    A[n:2*n, n:2*n] = np.diag(nu * D)
    A[2*n:3*n, 2*n:3*n] = np.diag(invS * D)
    A[3*n:4*n, 3*n:4*n] = np.diag(invS * D)
    A[0:n, 2*n:3*n] = M_bx
    A[n:2*n, 2*n:3*n] = (2.0 * ky * kz) * (invD[:, None] * C_mat)
    A[n:2*n, 3*n:4*n] = iF
    A[2*n:3*n, 0:n] = iF
    A[3*n:4*n, n:2*n] = iF
    ev4 = eigvals(A)
    A2 = np.zeros((2 * n, 2 * n), dtype=complex)
    A2[0:n, 0:n] = np.diag(nu * D); A2[n:2*n, n:2*n] = np.diag(invS * D)
    A2[0:n, n:2*n] = M_bx; A2[n:2*n, 0:n] = iF
    ev2 = eigvals(A2)
    Aalf = np.zeros((2 * n, 2 * n), dtype=complex)
    Aalf[0:n, 0:n] = np.diag(nu * D); Aalf[n:2*n, n:2*n] = np.diag(invS * D)
    Aalf[0:n, n:2*n] = iF; Aalf[n:2*n, 0:n] = iF
    evalf = eigvals(Aalf)
    return ev4, ev2, evalf

def stokes_mu_eigs(k, mu, H_eff, q=0.0, M=64, return_vec=False):
    """Exact 2-field Stokes operator for rescaled 3D guide-field system in (H_eff, mu, q)."""
    ms = np.arange(-M, M + 1, dtype=float); n = len(ms)
    kap = ms + q
    D = -(kap**2 + k * k); invD = 1.0 / D; dx_op = 1j * kap
    S_mat = np.zeros((n, n), dtype=complex); C_mat = np.zeros((n, n), dtype=complex)
    for j in range(n - 1):
        S_mat[j + 1, j] = -0.5j; C_mat[j + 1, j] = 0.5
        S_mat[j, j + 1] = 0.5j;  C_mat[j, j + 1] = 0.5
    iF = 1j * k * (S_mat + mu * np.eye(n))
    M_bx = (-2j * k) * ((dx_op * invD)[:, None] * C_mat) + iF
    A = np.diag((1.0 / H_eff) * D) - H_eff * (iF @ (invD[:, None] * M_bx))
    if return_vec:
        w, V = eig(A)
        idx = int(np.argmax(w.real))
        return float(w[idx].real), V[:, idx], kap
    ev = eigvals(A)
    return float(np.max(ev.real))

def H_eff_crit_mu_at_k(k, mu, q=0.0, M=44):
    ms = np.arange(-M, M + 1, dtype=float); n = len(ms)
    kap = ms + q
    D = -(kap**2 + k * k); invD = 1.0 / D; dx_op = 1j * kap
    S_mat = np.zeros((n, n), dtype=complex); C_mat = np.zeros((n, n), dtype=complex)
    for j in range(n - 1):
        S_mat[j + 1, j] = -0.5j; C_mat[j + 1, j] = 0.5
        S_mat[j, j + 1] = 0.5j;  C_mat[j, j + 1] = 0.5
    iF = 1j * k * (S_mat + mu * np.eye(n))
    M_bx = (-2j * k) * ((dx_op * invD)[:, None] * C_mat) + iF
    K_op = invD[:, None] * (iF @ (invD[:, None] * M_bx))
    ev = eigvals(K_op)
    rp = ev[(np.abs(ev.imag) < 1e-8) & (ev.real > 1e-10)].real
    return float(1.0 / np.sqrt(np.max(rp))) if len(rp) > 0 else np.inf

def solve_parabolic_stokes(kh, Ht, N=100, L_map=2.2):
    """Exact even-parity Chebyshev collocation for universal parabolic Stokes operator F(eta) = 0.5*eta^2 - 1."""
    D, xi = cheb_diff(N)
    xi_i = xi[1:-1]
    eta = L_map * xi_i / (1.0 - xi_i**2)
    s = (1.0 - xi_i**2)**2 / (L_map * (1.0 + xi_i**2))
    Dx = s[:, None] * D[1:-1, 1:-1]
    D2 = Dx @ Dx - (kh * kh) * np.eye(N - 1)
    F = 0.5 * eta**2 - 1.0
    M = N // 2
    P_e = np.zeros((N - 1, M))
    for i in range(M):
        P_e[i, i] = 1.0
        if i < M - 1:
            P_e[N - 2 - i, i] = 1.0
    D2_e = (D2 @ P_e)[:M, :]
    F_e = F[:M]
    X = np.linalg.solve(D2_e @ D2_e, F_e[:, None] * D2_e - np.eye(M))
    A = (1.0 / Ht) * D2_e + (Ht * kh * kh) * (F_e[:, None] * X)
    ev = eigvals(A)
    real_ev = ev[np.abs(ev.imag) < 1e-6].real
    return float(np.max(real_ev)) if len(real_ev) > 0 else -1e9

def max_k_parabolic(Ht, N=100, L_map=2.2):
    k_est = min(1.5, max(0.05, 0.5 * (Ht / 10.0)**(-1.0 / 7.0)))
    ks = np.geomspace(max(0.02, k_est / 6.0), min(2.0, k_est * 4.0), 11)
    gs = [solve_parabolic_stokes(kv, Ht, N=N, L_map=L_map) for kv in ks]
    im = int(np.argmax(gs))
    if gs[im] <= 0.0:
        return 0.0, 0.0
    res = minimize_scalar(lambda kv: -solve_parabolic_stokes(kv, Ht, N=N, L_map=L_map),
                          bounds=(ks[max(0, im - 1)], ks[min(len(ks) - 1, im + 1)]),
                          method='bounded', options={'xatol': 1e-5})
    return -float(res.fun), float(res.x)

# 1B-i: Pure 3D fold (b_g = 0) exact Squire-Hartmann reduction vs full 4-field dense matrix
print("1B-i. Pure 3D fold (b_g=0) exact Squire-Hartmann reduction vs full 4-field (u_x,u_z,b_x,b_z) matrix (M=36):")
for k3, th_deg, S3, Pm3 in [
    (0.20,  0.0, 1e4,  10.0),
    (0.20, 30.0, 1e4,  10.0),
    (0.20, 60.0, 1e4,  10.0),
    (0.35, 45.0, 1e3, 100.0),
]:
    th3 = np.radians(th_deg)
    ev4, ev2, evalf = full_3d_4field_eigs(k3, th3, S3, Pm3, b_g=0.0, q=0.0, M=36)
    g4 = float(np.max(ev4.real)); g2 = float(np.max(ev2.real)); g_alf = float(np.max(evalf.real))
    g_cf3 = np.cos(th3) * solve_gamma_cf(k3, S3 * np.cos(th3), Pm3, N=40)
    d_cf = abs(g4 - g_cf3); d_blk = abs(g4 - g2)
    damp_bnd = -min(1.0 / S3, Pm3 / S3) * k3 * k3
    print(f"  k={k3:.2f}, th={th_deg:4.1f}deg, S={S3:7.1f}, Pm={Pm3:5.1f}: g_4f={g4:.12e}, g_CF={g_cf3:.12e}, |4f-CF|={d_cf:.2e}, |4f-2f|={d_blk:.2e}, max_alf={g_alf:+.3e}")
    assert d_cf < 1e-14 and d_blk < 1e-14 and g_alf <= damp_bnd + 1e-12
th_m = np.radians(60.0)
S_m = (np.sqrt(2.0) / np.cos(th_m)) * np.sqrt(10.0)
ev4_m, _, _ = full_3d_4field_eigs(0.20, th_m, S_m, 10.0, b_g=0.0, q=0.0, M=36)
ev4_mq, _, _ = full_3d_4field_eigs(0.20, th_m, S_m, 10.0, b_g=0.0, q=0.5, M=30)
print(f"  3D oblique stability check at H_eff=sqrt(2) (th=60deg, Pm=10): q=0 max_Re={np.max(ev4_m.real):+.4e}, q=0.5 max_Re={np.max(ev4_mq.real):+.4e} (both < 0)")
assert np.max(ev4_m.real) < 0.0 and np.max(ev4_mq.real) < 0.0

# 1B-ii: Nonzero guide field b_g != 0 (2pi-periodic q=0): 4-field reduction, theta=0 invariance, & H_eff,crit^(q=0)(mu)
print("1B-ii. Nonzero guide field b_g != 0 (2pi-periodic q=0, all parities): 4-field reduction & H_eff,crit^(q=0)(mu):")
g_ref_th0 = float(np.max(full_3d_4field_eigs(0.25, 0.0, 1e3, 100.0, b_g=0.0, q=0.0, M=32)[0].real))
for bg3, th_deg in [(1.0, 0.0), (1.0, 20.0), (1.0, 45.0), (2.0, 0.0), (2.0, 20.0), (2.0, 30.0)]:
    th3 = np.radians(th_deg); mu3 = bg3 * np.tan(th3)
    ev4, ev2, evalf = full_3d_4field_eigs(0.25, th3, 1e3, 100.0, b_g=bg3, q=0.0, M=32)
    g4 = float(np.max(ev4.real)); g2 = float(np.max(ev2.real)); g_alf = float(np.max(evalf.real))
    print(f"  b_g={bg3:.1f}, th={th_deg:4.1f}deg (mu={mu3:4.2f}): max_Re(4f)={g4:+.6e}, max_Re(2f)={g2:+.6e}, max_alf={g_alf:+.3e}")
    assert abs(g4 - max(g2, g_alf)) < 1e-13 and g_alf < 0.0
    if th_deg == 0.0:
        assert abs(g4 - g_ref_th0) < 1e-14
    if mu3 >= 1.0 - 1e-12:
        assert g4 < 0.0
    else:
        assert abs(g4 - g2) < 1e-13

print("  2pi-periodic (q=0) Pm-independent marginal curve H_eff,crit^(q=0)(mu):")
hc_prev = 0.0
for mu3 in (0.0, 0.3, 0.5, 0.8, 0.9, 0.95, 1.05):
    if mu3 == 0.0:
        kc3, hc3 = 1e-4, H_eff_crit_mu_at_k(1e-4, 0.0, q=0.0, M=36)
    elif mu3 >= 1.0:
        hc3 = min(H_eff_crit_mu_at_k(kv, mu3, q=0.0, M=40) for kv in (0.1, 0.3, 0.6, 1.0, 1.5))
        kc3 = np.nan
    else:
        eps3 = 1.0 - mu3
        k_est3 = 0.36 / np.sqrt(eps3)
        ks3 = np.geomspace(max(0.05, k_est3 / 5.0), k_est3 * 3.0, 11)
        M_u = 44 if eps3 >= 0.1 else 60
        hs3 = [H_eff_crit_mu_at_k(kv, mu3, q=0.0, M=M_u) for kv in ks3]
        im3 = int(np.argmin(hs3))
        res3 = minimize_scalar(lambda kv: H_eff_crit_mu_at_k(kv, mu3, q=0.0, M=M_u),
                               bounds=(ks3[max(0, im3 - 1)], ks3[min(len(ks3) - 1, im3 + 1)]),
                               method='bounded', options={'xatol': 1e-4})
        kc3, hc3 = float(res3.x), float(res3.fun)
    if np.isfinite(hc3):
        eps3 = 1.0 - mu3
        print(f"    mu={mu3:4.2f}: k_crit={kc3:7.4f}, H_eff,crit^(q=0)={hc3:9.4f} (H*eps^1.5={hc3*eps3**1.5:.4f}, k*sqrt(eps)={kc3*np.sqrt(eps3):.4f})")
        assert hc3 > hc_prev
        hc_prev = hc3
    else:
        print(f"    mu={mu3:4.2f}: STABLE for all H_eff at q=0 (no resonant surfaces, H_eff,crit^(q=0) = inf)")
        assert not np.isfinite(hc3)

Hc_05 = 4.793923; th_05 = np.arctan(0.5)
pm_inv_str = []
for Pm_t in (1.0, 10.0, 100.0):
    g_lo = float(np.max(full_3d_4field_eigs(0.44089, th_05, (Hc_05 * 0.9999 / np.cos(th_05)) * np.sqrt(Pm_t), Pm_t, b_g=1.0, q=0.0, M=32)[1].real))
    g_hi = float(np.max(full_3d_4field_eigs(0.44089, th_05, (Hc_05 * 1.0001 / np.cos(th_05)) * np.sqrt(Pm_t), Pm_t, b_g=1.0, q=0.0, M=32)[1].real))
    assert g_lo < 0.0 and g_hi > 0.0
    pm_inv_str.append(f"Pm={Pm_t:.0f}:({g_lo:+.2e},{g_hi:+.2e})")
print("  Exact Pm-invariance at mu=0.5, q=0 (H_eff/Hc=0.9999,1.0001): " + ", ".join(pm_inv_str))

# 1B-iii: Universal parabolic crest-localized double-tearing branch (H_lam^(-1/3)) for b_g != 0
res_p = minimize_scalar(lambda lH: -(np.exp(lH)**(1.0 / 3.0)) * max_k_parabolic(np.exp(lH), N=100, L_map=2.2)[0],
                        bounds=(np.log(40.0), np.log(300.0)), method='bounded', options={'xatol': 1e-4})
Ht_opt = float(np.exp(res_p.x)); C_parab = -float(res_p.fun)
_, kh_opt = max_k_parabolic(Ht_opt, N=120, L_map=2.2)
# Verify odd-eta parity of parabolic operator is strictly damped at (Ht_opt, kh_opt)
D_p, xi_p = cheb_diff(100); xi_pi = xi_p[1:-1]; eta_p = 2.2 * xi_pi / (1.0 - xi_pi**2)
sp_p = (1.0 - xi_pi**2)**2 / (2.2 * (1.0 + xi_pi**2))
Dx_p = sp_p[:, None] * D_p[1:-1, 1:-1]; D2_p = Dx_p @ Dx_p - (kh_opt**2) * np.eye(99)
Fp_p = 0.5 * eta_p**2 - 1.0
A_pfull = (1.0 / Ht_opt) * D2_p + (Ht_opt * kh_opt**2) * (Fp_p[:, None] * np.linalg.solve(D2_p @ D2_p, Fp_p[:, None] * D2_p - np.eye(99)))
ev_pf, V_pf = np.linalg.eig(A_pfull)
idx_pf = np.argsort(ev_pf.real)[::-1]
par_dom = "EVEN" if np.linalg.norm(V_pf[:, idx_pf[0]] + V_pf[:, idx_pf[0]][::-1]) > np.linalg.norm(V_pf[:, idx_pf[0]] - V_pf[:, idx_pf[0]][::-1]) else "ODD"
assert par_dom == "EVEN" and ev_pf[idx_pf[1]].real < 0.0
print(f"1B-iii. Universal parabolic crest double-tearing F(eta)=0.5*eta^2-1: C_parab={C_parab:.5f} at Ht_opt={Ht_opt:.2f}, kh_opt={kh_opt:.5f} (unique unstable parity={par_dom}, 2nd_ev={ev_pf[idx_pf[1]].real:+.4f}<0)")
for H_e, M_e in [(1000.0, 88), (3000.0, 112)]:
    eps_e = (Ht_opt / H_e)**(2.0 / 3.0); mu_e = 1.0 - eps_e; k_e = kh_opt / np.sqrt(eps_e)
    g_sin_e, vec_e, ms_e = stokes_mu_eigs(k_e, mu_e, H_e, q=0.0, M=M_e, return_vec=True)
    g_par_e = C_parab * H_e**(-1.0 / 3.0)
    g_2d_e, _ = find_max_stokes(H_e, N=400)
    rd_e = abs(g_sin_e - g_par_e) / g_par_e
    xg_e = np.linspace(-np.pi, np.pi, 512, endpoint=False)
    p_e = np.abs(np.exp(1j * np.outer(xg_e, ms_e)) @ vec_e)**2
    xs_w = np.sqrt(2.0 * eps_e)
    f_crest = float(np.sum(p_e[np.abs(xg_e + np.pi / 2.0) < 2.0 * xs_w]) / np.sum(p_e))
    null_ratio = float(p_e[len(xg_e) // 2] / np.max(p_e))
    extra_q = ""
    if H_e == 3000.0:
        g_q5 = stokes_mu_eigs(k_e, mu_e, H_e, q=0.5, M=M_e)
        rd_q = abs(g_q5 - g_sin_e) / g_sin_e
        extra_q = f", |g(q=0.5)-g(q=0)|/g={rd_q:.2e}"
        assert rd_q < 5e-4
    print(f"  H_eff={H_e:4.0f}: mu={mu_e:.4f}, k={k_e:.4f} | g_sin={g_sin_e:.6f} vs C_parab*H^(-1/3)={g_par_e:.6f} (diff={100*rd_e:.2f}%, {g_sin_e/g_2d_e:.3f}x 2D) | crest_frac={f_crest:.4f}, |bx(0)/bx_pk|^2={null_ratio:.2e}{extra_q}")
    assert rd_e < 0.05 and f_crest > 0.98 and null_ratio < 0.02
for bg3 in (1.0, 2.0):
    c_inf = bg3 / np.sqrt(1.0 + bg3 * bg3)
    row_3d = []
    for H3, M3 in [(100.0, 56), (500.0, 72), (2000.0, 104)]:
        g2d3, _ = find_max_stokes(H3, N=400)
        eps3 = min(0.75, (Ht_opt / (H3 * c_inf))**(2.0 / 3.0))
        mu3 = 1.0 - eps3; th3 = np.arctan(mu3 / bg3); c3 = np.cos(th3)
        k3 = kh_opt / np.sqrt(eps3)
        g3d = c3 * stokes_mu_eigs(k3, mu3, H3 * c3, q=0.0, M=M3)
        row_3d.append(f"H={H3:.0f}: {g3d:.5f}/{g2d3:.5f} ({g3d/g2d3:.3f}x, th={np.degrees(th3):.1f}deg)")
    print(f"  3D oblique vs 2D (b_g={bg3:.0f}): " + " | ".join(row_3d))
assert C_parab > 0.47 and C_parab < 0.49

# 1B-iv: Guide-field Floquet subharmonic (q != 0) extension — non-resonant instability for 1 <= |mu| < mu_max
print("1B-iv. Guide-field Floquet subharmonic (q=0.5, period 4*pi) extension & non-resonant instability island:")
def Hcrit_q05_min(mu, M=20):
    ks = np.geomspace(0.01, 0.7, 16)
    hs = [H_eff_crit_mu_at_k(kv, mu, q=0.5, M=M) for kv in ks]
    im = int(np.argmin(hs))
    if not np.isfinite(hs[im]):
        return np.inf, np.nan
    res = minimize_scalar(lambda kv: H_eff_crit_mu_at_k(kv, mu, q=0.5, M=M),
                          bounds=(ks[max(0, im - 1)], ks[min(len(ks) - 1, im + 1)]),
                          method='bounded', options={'xatol': 1e-4})
    return float(res.fun), float(res.x)

q05_row = []
for mu_f in (0.0, 0.2736, 0.5, 0.8, 1.0, 1.1, 1.2, 1.3, 1.35):
    hf, kf = Hcrit_q05_min(mu_f, M=20)
    q05_row.append(f"mu={mu_f:.2f}:{'inf' if not np.isfinite(hf) else f'{hf:.3f}(k={kf:.3f})'}")
    if np.isfinite(hf):
        assert hf > np.sqrt(2.0) + 0.3
print("  H_eff,crit^(q=0.5)(mu): " + " | ".join(q05_row))

# Exact k->0+ non-resonant upper cutoff mu_max at q=0.5 and resistive-timescale scaling H*gamma -> const
def k0_has_root_q(mu, q=0.5, M=32):
    ms = np.arange(-M, M + 1, dtype=float); n = len(ms)
    kap = ms + q; D = -(kap**2); invD = 1.0 / D
    S_mat = np.zeros((n, n), dtype=complex)
    for j in range(n - 1):
        S_mat[j + 1, j] = -0.5j; S_mat[j, j + 1] = +0.5j
    F = S_mat + mu * np.eye(n)
    K0 = -(invD**2)[:, None] * ((F * D[None, :] + S_mat) @ (invD[:, None] * F))
    ev = eigvals(K0)
    rp = ev[(np.abs(ev.imag) < 1e-8) & (ev.real > 1e-12)].real
    return len(rp) > 0

mu_lo, mu_hi = 1.33, 1.35
for _ in range(25):
    mu_mid = 0.5 * (mu_lo + mu_hi)
    if k0_has_root_q(mu_mid, q=0.5, M=32):
        mu_lo = mu_mid
    else:
        mu_hi = mu_mid
mu_max_q05 = 0.5 * (mu_lo + mu_hi)
# Verify non-resonant mu=1.05, q=0.5 directly in full 4-field 3D MHD matrix across Pm=1, 10, 100
th_105 = np.arctan(1.05 / 2.0); c_105 = np.cos(th_105)
nr_checks = []
for Pm_nr in (1.0, 10.0, 100.0):
    g_nr = float(np.max(full_3d_4field_eigs(0.16, th_105, (6.0 / c_105) * np.sqrt(Pm_nr), Pm_nr, b_g=2.0, q=0.5, M=22)[0].real)) / c_105
    assert g_nr > 1e-3
    nr_checks.append(f"Pm={Pm_nr:.0f}:{g_nr:+.4e}")
# Verify resistive scaling H_eff * gamma_tilde -> const at mu=1.20, q=0.5, H*k=1.2
g_nr_100 = float(np.max(floquet_2d_all_parities_eigs(1.2 / 100.0, 100.0, 10.0, q=0.5, mu=1.20, M=26).real))
g_nr_1000 = float(np.max(floquet_2d_all_parities_eigs(1.2 / 1000.0, 1000.0, 10.0, q=0.5, mu=1.20, M=26).real))
assert abs(1000.0 * g_nr_1000 - 100.0 * g_nr_100) / (1000.0 * g_nr_1000) < 0.02
print(f"  Non-resonant subharmonic cutoff mu_max(q=0.5)={mu_max_q05:.5f} | 4-field check (mu=1.05, H_eff=6, k=0.16): " + ", ".join(nr_checks))
print(f"  Resistive-timescale check (mu=1.20, q=0.5, H*k=1.2, Pm=10): H*gamma_tilde(H=100)={100*g_nr_100:.6f}, (H=1000)={1000*g_nr_1000:.6f} (gamma ~ H^-1)")

# Complex-gamma spectral check at H_eff = sqrt(2) across nonzero guide field (mu, q, k, Pm)
worst_bg = -1e9
for mu_c in (0.1, 0.3, 0.5, 0.8, 1.05):
    for q_c in (0.0, 0.25, 0.5):
        for k_c in (0.02, 0.15, 0.40):
            for Pm_c in (0.1, 1.0, 10.0, 100.0):
                ev_b = floquet_2d_all_parities_eigs(k_c, H_s2, Pm_c, q=q_c, mu=mu_c, M=12)
                worst_bg = max(worst_bg, float(np.max(ev_b.real)))
print(f"  Guide-field complex-gamma Floquet stability scan at H_eff=sqrt(2): max_Re(gamma)={worst_bg:+.4e} < 0")
assert worst_bg < 0.0

# =============================================================================
# PART 2: EXACT FINITE-(Rm, Pm) CROSSOVER MAP & OPPOSITE-SIGN DISTORTION
# =============================================================================
print("\n" + "=" * 78)
print("[2] EXACT FINITE-(Rm, Pm) LOCAL EXPONENTS (alpha_eff, beta_eff) FOR SINUSOIDAL TEARING")
print("=" * 78)

def solve_k_tear(Rm, Pm, Lambda=1.0, alpha_A=1.0, N=250):
    y_Hmax = alpha_A * Rm / (np.sqrt(2.0) * np.sqrt(Pm)) if Pm > 0 else alpha_A * Rm * 10.0
    y_est = (Lambda / 0.7984)**0.7 * alpha_A**(-0.4) * Rm**0.3 * (1.0 + Pm)**0.2
    def func(ly):
        y = np.exp(ly)
        S_lam = alpha_A * Rm / y
        if Pm > 0.0 and S_lam / np.sqrt(Pm) <= np.sqrt(2.0) * 1.0001:
            return -Lambda
        g, _ = find_max_gamma(S_lam, Pm, N=N)
        return alpha_A * y * g - Lambda
    ly_lo = np.log(max(1.0, y_est * 0.4))
    while ly_lo > 0.0 and func(ly_lo) > 0.0:
        ly_lo -= 0.7
    ly_hi = np.log(min(y_Hmax * 0.98, y_est * 2.2))
    if func(ly_hi) < 0.0:
        res = minimize_scalar(lambda ly: -func(ly), bounds=(ly_lo, np.log(y_Hmax * 0.998)), method='bounded')
        if -res.fun < 0.0:
            return np.nan, np.nan
        ly_hi = res.x
    ly_r = brentq(func, ly_lo, ly_hi, xtol=1e-7)
    y_r = float(np.exp(ly_r))
    _, km = find_max_gamma(alpha_A * Rm / y_r, Pm, N=N)
    return y_r, km

print(f"{'Rm':>9s} {'Pm':>8s} {'Re':>9s} {'k_tear*L':>10s} {'alpha_eff':>10s} {'beta_eff':>10s} {'a+b':>8s} {'k_m*lam':>8s} {'lam/l_n':>8s}")
eps_fd = 0.02
for Rm, Pm in [
    (4.5e4, 1.0), (4.5e4, 10.0), (4.5e4, 50.0), (4.5e4, 100.0),
    (1.0e6, 1.0), (1.0e6, 10.0), (1.0e6, 100.0), (1.0e6, 1000.0),
    (1.0e8, 1.0), (1.0e8, 10.0), (1.0e8, 100.0), (1.0e8, 1.0e4),
]:
    N_cf = 180 if Rm <= 1e6 else 350
    y0, km0 = solve_k_tear(Rm, Pm, Lambda=1.0, alpha_A=1.0, N=N_cf)
    yp, _ = solve_k_tear(Rm * np.exp(eps_fd), Pm, Lambda=1.0, alpha_A=1.0, N=N_cf)
    ym, _ = solve_k_tear(Rm * np.exp(-eps_fd), Pm, Lambda=1.0, alpha_A=1.0, N=N_cf)
    ybp, _ = solve_k_tear(Rm, Pm * np.exp(eps_fd), Lambda=1.0, alpha_A=1.0, N=N_cf)
    ybm, _ = solve_k_tear(Rm, Pm * np.exp(-eps_fd), Lambda=1.0, alpha_A=1.0, N=N_cf)
    ae = (np.log(yp) - np.log(ym)) / (2.0 * eps_fd)
    be = (np.log(ybp) - np.log(ybm)) / (2.0 * eps_fd)
    print(f"{Rm:9.1e} {Pm:8.1f} {Rm/Pm:9.1f} {y0:10.3f} {ae:10.5f} {be:10.5f} {ae+be:8.5f} {km0:8.4f} {np.sqrt(Rm)/y0:8.3f}")
    if Pm >= 1000.0:
        assert abs((ae + be) - 0.5) < 1.0 / Pm

y_c, _ = solve_k_tear(1e7, 100.0, Lambda=1.0, N=250)
yp_c, _ = solve_k_tear(1e7 * np.exp(eps_fd), 100.0, Lambda=1.0, N=250)
ym_c, _ = solve_k_tear(1e7 * np.exp(-eps_fd), 100.0, Lambda=1.0, N=250)
ybp_c, _ = solve_k_tear(1e7, 100.0 * np.exp(eps_fd), Lambda=1.0, N=250)
ybm_c, _ = solve_k_tear(1e7, 100.0 * np.exp(-eps_fd), Lambda=1.0, N=250)
ae_c = (np.log(yp_c) - np.log(ym_c)) / (2.0 * eps_fd)
be_c = (np.log(ybp_c) - np.log(ybm_c)) / (2.0 * eps_fd)
print(f"Simultaneous +-0.01 convergence benchmark (Rm=1e7, Pm=100, Re=1e5): alpha_eff={ae_c:.5f}, beta_eff={be_c:.5f}, sum={ae_c+be_c:.5f}")
assert abs(ae_c - 0.30) < 0.01 and abs(be_c - 0.20) < 0.01

# =============================================================================
# PART 3: THEOREM 2 & DIRECT NONLINEAR 2D VISCORESISTIVE / STOKES-MHD PDEs
# =============================================================================
print("\n" + "=" * 78)
print("[3] THEOREM 2 & DIRECT NONLINEAR 2D VISCORESISTIVE / STOKES-MHD TEARING PDEs")
print("=" * 78)

def rkc2_step(y0, rhs, dt, s, eps_damp=2.0 / 13.0):
    w0 = 1.0 + eps_damp / (s * s)
    T = np.zeros(s + 1); Tp = np.zeros(s + 1); Tpp = np.zeros(s + 1)
    T[0] = 1.0; T[1] = w0; Tp[1] = 1.0
    for j in range(2, s + 1):
        T[j] = 2.0 * w0 * T[j - 1] - T[j - 2]
        Tp[j] = 2.0 * T[j - 1] + 2.0 * w0 * Tp[j - 1] - Tp[j - 2]
        Tpp[j] = 4.0 * Tp[j - 1] + 2.0 * w0 * Tpp[j - 1] - Tpp[j - 2]
    b = np.zeros(s + 1)
    b[2:] = Tpp[2:] / (Tp[2:]**2)
    b[0] = b[2]; b[1] = b[2]
    w1 = Tp[s] / Tpp[s]
    F0 = rhs(y0)
    Y_jm2 = y0
    Y_jm1 = y0 + (b[1] * w1 * dt) * F0
    for j in range(2, s + 1):
        mu = 2.0 * w0 * b[j] / b[j - 1]
        nu = -b[j] / b[j - 2]
        mu_t = 2.0 * w1 * b[j] / b[j - 1]
        gam_t = -(1.0 - b[j - 1] * T[j - 1]) * mu_t
        Fj = rhs(Y_jm1)
        Y_j = (1.0 - mu - nu) * y0 + mu * Y_jm1 + nu * Y_jm2 + (mu_t * dt) * Fj + (gam_t * dt) * F0
        Y_jm2, Y_jm1 = Y_jm1, Y_j
    return Y_jm1

def run_stokes_2d(H, Nx, Ny, eps_init=1e-3, forced_eq=True, stop_dpsi=0.82):
    g_lin, k_max = find_max_stokes(H, N=500)
    _, a_eig = get_stokes_eigenmode(k_max, H, N=min(Nx // 4, 150))
    Lx, Ly = 2.0 * np.pi, 2.0 * np.pi / k_max
    x = np.linspace(0.0, Lx, Nx, endpoint=False)
    y = np.linspace(0.0, Ly, Ny, endpoint=False)
    X, Y = np.meshgrid(x, y, indexing='ij')
    kx = np.fft.fftfreq(Nx, d=Lx / (2.0 * np.pi * Nx))
    ky = np.fft.rfftfreq(Ny, d=Ly / (2.0 * np.pi * Ny))
    KX, KY = np.meshgrid(kx, ky, indexing='ij')
    K2 = KX**2 + KY**2
    K4 = K2 * K2
    inv_K4 = np.zeros_like(K4)
    inv_K4[K4 > 0] = 1.0 / K4[K4 > 0]
    kx_max = (Nx // 3) * (2.0 * np.pi / Lx)
    ky_max = (Ny // 3) * (2.0 * np.pi / Ly)
    dealias = (np.abs(KX) <= kx_max) & (np.abs(KY) <= ky_max)
    K2_max = float(np.max(K2 * dealias))
    psi_eig_x = np.full(Nx, a_eig[0] / np.sqrt(2.0))
    for l in range(1, len(a_eig)):
        psi_eig_x += a_eig[l] * np.cos(2.0 * l * x)
    psi_k = np.fft.rfft2(np.cos(X) + eps_init * psi_eig_x[:, None] * np.cos(k_max * Y)) * dealias
    src_k = np.fft.rfft2((1.0 / H) * np.cos(X)) * dealias if forced_eq else np.zeros_like(psi_k)
    cos_X = np.cos(X)
    invH = 1.0 / H

    def full_rhs(pk):
        Jk = K2 * pk
        Bx = np.fft.irfft2(1j * KY * pk, s=(Nx, Ny))
        By = np.fft.irfft2(-1j * KX * pk, s=(Nx, Ny))
        Jx = np.fft.irfft2(1j * KX * Jk, s=(Nx, Ny))
        Jy = np.fft.irfft2(1j * KY * Jk, s=(Nx, Ny))
        phi_k = -H * inv_K4 * (np.fft.rfft2(Bx * Jx + By * Jy) * dealias)
        ux = np.fft.irfft2(-1j * KY * phi_k, s=(Nx, Ny))
        uy = np.fft.irfft2(1j * KX * phi_k, s=(Nx, Ny))
        out = np.fft.rfft2(ux * By - uy * Bx) * dealias - (invH * K2) * pk
        if forced_eq:
            out = out + src_k
        return out * dealias

    def diag(pk):
        Jk = K2 * pk
        Bx = np.fft.irfft2(1j * KY * pk, s=(Nx, Ny))
        By = np.fft.irfft2(-1j * KX * pk, s=(Nx, Ny))
        Jz = np.fft.irfft2(Jk, s=(Nx, Ny))
        Jx = np.fft.irfft2(1j * KX * Jk, s=(Nx, Ny))
        Jy = np.fft.irfft2(1j * KY * Jk, s=(Nx, Ny))
        phi_k = -H * inv_K4 * (np.fft.rfft2(Bx * Jx + By * Jy) * dealias)
        ux = np.fft.irfft2(-1j * KY * phi_k, s=(Nx, Ny))
        uy = np.fft.irfft2(1j * KX * phi_k, s=(Nx, Ny))
        om = np.fft.irfft2(-K2 * phi_k, s=(Nx, Ny))
        B2 = Bx * Bx + By * By
        k_rev = np.sqrt(float(np.mean(B2 * Jz * Jz)) / float(np.mean(B2 * B2)))
        k_J = np.sqrt(float(np.mean(Jz * Jz)) / float(np.mean(B2)))
        E_bx = 0.5 * float(np.mean(Bx * Bx))
        eps_eta = invH * float(np.mean(Jz * Jz))
        eps_nu = invH * float(np.mean(om * om))
        E_B = 0.5 * float(np.mean(B2))
        P_src = (invH * float(np.mean(Jz * cos_X))) if forced_eq else 0.0
        psi_r = np.fft.irfft2(pk, s=(Nx, Ny))
        dpsi = 0.5 * (float(np.max(psi_r[0, :])) - float(np.min(psi_r[0, :])))
        w_s = np.sqrt(max(0.0, 2.0 * dpsi))
        jx0 = np.abs(Jz[0, :])
        iy_X = int(np.argmax(jx0))
        J_X = float(jx0[iy_X])
        n_pk = int(np.sum((jx0 > np.roll(jx0, 1)) & (jx0 > np.roll(jx0, -1)) & (jx0 > 0.5 * J_X)))
        jp = np.roll(np.abs(Jz[:, iy_X]), Nx // 2)
        half_j = 0.5 * jp[Nx // 2]
        ir = Nx // 2
        while ir < Nx - 1 and jp[ir] >= half_j:
            ir += 1
        frac_r = (jp[ir - 1] - half_j) / max(jp[ir - 1] - jp[ir], 1e-30)
        del_X = ((ir - 1 - Nx // 2) + frac_r) * (Lx / Nx)
        EJ_k = K4 * np.abs(pk)**2
        EJ_tot = float(np.sum(EJ_k))
        jtx = float(np.sum(EJ_k[np.abs(KX) > 0.85 * kx_max])) / max(EJ_tot, 1e-30)
        jty = float(np.sum(EJ_k[np.abs(KY) > 0.85 * ky_max])) / max(EJ_tot, 1e-30)
        return (k_rev, k_J, E_bx, dpsi, w_s, J_X, del_X, eps_eta, eps_nu, jtx, jty, n_pk, E_B, P_src), (
            float(np.max(np.abs(ux))), float(np.max(np.abs(uy))), float(np.max(B2)))

    delta_in = (k_max * H)**(-1.0 / 3.0)
    dx, dy = Lx / Nx, Ly / Ny
    t = 0.0; tmax = 22.0 / g_lin; dt_max = 0.04 / g_lin
    hist = []
    t_din = None; t_50 = None; t_80 = None
    while t < tmax:
        d, (umx, umy, B2max) = diag(psi_k)
        hist.append((t, *d))
        if t_din is None and d[4] >= delta_in:
            t_din = t
        if t_50 is None and d[3] >= 0.50:
            t_50 = t
        if t_80 is None and d[3] >= 0.80:
            t_80 = t
        if d[3] >= stop_dpsi:
            break
        dt = min(dt_max, 0.25 / max(1e-12, umx / dx + umy / dy))
        rho = invH * K2_max + H * max(B2max, 1.0)
        s = max(2, int(np.ceil(np.sqrt(dt * rho / 0.55))))
        if s > 40:
            s = 40; dt = 0.55 * s * s / rho
        psi_k = rkc2_step(psi_k, full_rhs, dt, s)
        t += dt

    hist = np.array(hist)
    w0 = np.sqrt(2.0 * eps_init)
    m_lin = (hist[:, 5] > 1.3 * w0) & (hist[:, 5] < 0.28 * delta_in)
    if t_din is not None:
        m_lin &= (hist[:, 0] < t_din)
    g_meas = 0.5 * np.polyfit(hist[m_lin, 0], np.log(hist[m_lin, 3]), 1)[0] if np.sum(m_lin) >= 3 else np.nan
    idx_50 = int(np.argmin(np.abs(hist[:, 4] - 0.50)))
    idx_kr = int(np.argmax(hist[:, 1]))
    idx_jx = int(np.argmax(hist[:, 6]))
    m_nl = (hist[:, 0] >= t_din) & (hist[:, 0] <= (t_80 if t_80 else hist[-1, 0]))
    idx_nl = np.where(m_nl)[0]
    t_nl = hist[idx_nl, 0]
    E_eta = float(np.trapezoid(hist[idx_nl, 8], t_nl))
    E_nu = float(np.trapezoid(hist[idx_nl, 9], t_nl))
    E_src = float(np.trapezoid(hist[idx_nl, 14], t_nl))
    dE_B = float(hist[idx_nl[0], 13] - hist[idx_nl[-1], 13])
    E_eta_net = E_eta - E_src
    ebal_err = abs((dE_B + E_src) - (E_eta + E_nu)) / max(E_eta + E_nu, 1e-30)
    Enu_Eet = E_nu / max(E_eta, 1e-30)
    f_eta_net = E_eta_net / max(dE_B, 1e-30)
    Enu_Eet_net = E_nu / max(E_eta_net, 1e-30)
    Esrc_Eet = E_src / max(E_eta, 1e-30)
    return {
        'H': H, 'g_lin': g_lin, 'err_g': abs(g_meas - g_lin) / g_lin if np.isfinite(g_meas) else np.nan,
        'tau50': (t_50 - t_din) if (t_50 and t_din) else np.nan,
        'tau50_g': (t_50 - t_din) * g_lin if (t_50 and t_din) else np.nan,
        'kr_50': float(hist[idx_50, 1]), 'kr_pk': float(hist[idx_kr, 1]),
        'kJ_pk': float(np.max(hist[:, 2])), 'J_X': float(hist[idx_jx, 6]),
        'del_X': float(hist[idx_jx, 7]), 'E_rec': float(hist[idx_jx, 6]) / H,
        'Enu_Eet': Enu_Eet, 'f_eta_net': f_eta_net, 'Enu_Eet_net': Enu_Eet_net,
        'Esrc_Eet': Esrc_Eet, 'ebal_err': ebal_err, 'n_pk_50': int(hist[idx_50, 12]),
        'jtx': float(np.max(hist[:idx_50 + 1, 10])), 'jty': float(np.max(hist[:idx_50 + 1, 11])),
    }

def run_full_mhd_2d(H, Pm, Nx=96, Ny=64, eps_init=4e-3):
    """Exact FULL 2D incompressible nonlinear viscoresistive MHD (with inertia)."""
    S = H * np.sqrt(Pm)
    g_lin, k_max = find_max_gamma(S, Pm, N=500)
    Lx, Ly = 2.0 * np.pi, 2.0 * np.pi / k_max
    x = np.linspace(0.0, Lx, Nx, endpoint=False)
    y = np.linspace(0.0, Ly, Ny, endpoint=False)
    X, Y = np.meshgrid(x, y, indexing='ij')
    kx = np.fft.fftfreq(Nx, d=Lx / (2.0 * np.pi * Nx))
    ky = np.fft.rfftfreq(Ny, d=Ly / (2.0 * np.pi * Ny))
    KX, KY = np.meshgrid(kx, ky, indexing='ij')
    K2 = KX**2 + KY**2
    inv_K2 = np.zeros_like(K2); inv_K2[K2 > 0] = 1.0 / K2[K2 > 0]
    kx_max = (Nx // 3) * (2.0 * np.pi / Lx); ky_max = (Ny // 3) * (2.0 * np.pi / Ly)
    dealias = (np.abs(KX) <= kx_max) & (np.abs(KY) <= ky_max)
    psi_k = np.fft.rfft2(np.cos(X) + eps_init * np.cos(k_max * Y)) * dealias
    om_k = np.zeros_like(psi_k)
    src_k = np.fft.rfft2((1.0 / S) * np.cos(X)) * dealias
    invS = 1.0 / S; nu = Pm / S

    def rhs(pk, wk):
        phi_k = -inv_K2 * wk
        ux = np.fft.irfft2(-1j * KY * phi_k, s=(Nx, Ny))
        uy = np.fft.irfft2(1j * KX * phi_k, s=(Nx, Ny))
        Bx = np.fft.irfft2(1j * KY * pk, s=(Nx, Ny))
        By = np.fft.irfft2(-1j * KX * pk, s=(Nx, Ny))
        Jk = K2 * pk
        Jx = np.fft.irfft2(1j * KX * Jk, s=(Nx, Ny))
        Jy = np.fft.irfft2(1j * KY * Jk, s=(Nx, Ny))
        wx = np.fft.irfft2(1j * KX * wk, s=(Nx, Ny))
        wy = np.fft.irfft2(1j * KY * wk, s=(Nx, Ny))
        nlp = np.fft.rfft2(ux * By - uy * Bx) * dealias + src_k
        nlw = np.fft.rfft2(-(ux * wx + uy * wy) + (Bx * Jx + By * Jy)) * dealias
        return nlp, nlw, ux, uy, Bx, By

    delta_in = (k_max * S)**(-1.0 / 3.0) * (1.0 + Pm)**(1.0 / 6.0)
    dx, dy = Lx / Nx, Ly / Ny
    t = 0.0; tmax = 22.0 / g_lin; dt_glin = 0.08 / g_lin
    t_din = None; t_50 = None; next_d = 0.0; d_dt = 0.08 / g_lin
    kr_pk = 0.0; kJ_pk = 0.0; J_X_pk = 0.0; jtx_m = 0.0; jty_m = 0.0
    while t < tmax:
        if t >= next_d:
            Jk = K2 * psi_k
            Bx = np.fft.irfft2(1j * KY * psi_k, s=(Nx, Ny))
            By = np.fft.irfft2(-1j * KX * psi_k, s=(Nx, Ny))
            Jz = np.fft.irfft2(Jk, s=(Nx, Ny))
            B2 = Bx * Bx + By * By
            kr = np.sqrt(float(np.mean(B2 * Jz * Jz)) / float(np.mean(B2 * B2)))
            kj = np.sqrt(float(np.mean(Jz * Jz)) / float(np.mean(B2)))
            psi_r = np.fft.irfft2(psi_k, s=(Nx, Ny))
            dpsi = 0.5 * (float(np.max(psi_r[0, :])) - float(np.min(psi_r[0, :])))
            w_s = np.sqrt(max(0.0, 2.0 * dpsi))
            J_X = float(np.max(np.abs(Jz[0, :])))
            kr_pk = max(kr_pk, kr); kJ_pk = max(kJ_pk, kj); J_X_pk = max(J_X_pk, J_X)
            EJ_k = (K2 * K2) * np.abs(psi_k)**2
            EJ_t = float(np.sum(EJ_k))
            jtx_m = max(jtx_m, float(np.sum(EJ_k[np.abs(KX) > 0.85 * kx_max])) / max(EJ_t, 1e-30))
            jty_m = max(jty_m, float(np.sum(EJ_k[np.abs(KY) > 0.85 * ky_max])) / max(EJ_t, 1e-30))
            if t_din is None and w_s >= delta_in:
                t_din = t
            if t_50 is None and dpsi >= 0.50:
                t_50 = t
            if dpsi >= 0.82:
                break
            next_d = t + d_dt
        kp1, kw1, ux, uy, Bx, By = rhs(psi_k, om_k)
        umx = max(1e-12, float(np.max(np.abs(ux))) + float(np.max(np.abs(Bx))))
        umy = max(1e-12, float(np.max(np.abs(uy))) + float(np.max(np.abs(By))))
        B2m = max(1.0, float(np.max(Bx * Bx + By * By)))
        dt = min(dt_glin, 0.65 / (umx / dx + umy / dy), 1.4 * np.sqrt(Pm) / (H * B2m) if Pm >= 5.0 else 1e9)
        Eph = np.exp(-invS * K2 * 0.5 * dt); Epf = Eph * Eph
        Ewh = np.exp(-nu * K2 * 0.5 * dt); Ewf = Ewh * Ewh
        kp2, kw2, *_ = rhs(Eph * (psi_k + 0.5 * dt * kp1), Ewh * (om_k + 0.5 * dt * kw1))
        kp3, kw3, *_ = rhs(Eph * psi_k + 0.5 * dt * kp2, Ewh * om_k + 0.5 * dt * kw2)
        kp4, kw4, *_ = rhs(Epf * psi_k + dt * Eph * kp3, Ewf * om_k + dt * Ewh * kw3)
        psi_k = (Epf * psi_k + (dt / 6.0) * (Epf * kp1 + 2.0 * Eph * (kp2 + kp3) + kp4)) * dealias
        om_k = (Ewf * om_k + (dt / 6.0) * (Ewf * kw1 + 2.0 * Ewh * (kw2 + kw3) + kw4)) * dealias
        t += dt
    sPm = np.sqrt(Pm)
    return g_lin * sPm, (t_50 - t_din) / sPm, kr_pk, kJ_pk, J_X_pk, jtx_m, jty_m

print("3A. Exact RKC2 nonlinear 2D Stokes-MHD tearing of prescribed B_0=sin(x) (initial k_rev=1/sqrt(3)=0.5774):")
print(f"{'H':>5s} {'grid':>8s} {'g_lin':>8s} {'err_g':>8s} {'tau50':>6s} {'t50*g':>6s} {'kr_50':>6s} {'kr_pk':>6s} {'kJ_pk':>6s} {'J_X':>6s} {'del_X':>7s} {'E_rec':>7s} {'Enu/Eet':>7s} {'npk':>3s} {'jtx50':>7s} {'jty50':>7s}")
st_res = []
for H, Nx, Ny in [(15.0, 128, 96), (30.0, 160, 112), (60.0, 192, 144), (120.0, 256, 192)]:
    r = run_stokes_2d(H, Nx, Ny, forced_eq=True)
    st_res.append(r)
    print(f"{H:5.0f} {Nx:3d}x{Ny:<3d} {r['g_lin']:8.5f} {r['err_g']:8.1e} {r['tau50']:6.2f} {r['tau50_g']:6.3f} {r['kr_50']:6.4f} {r['kr_pk']:6.4f} {r['kJ_pk']:6.4f} {r['J_X']:6.3f} {r['del_X']:7.4f} {r['E_rec']:7.4f} {r['Enu_Eet']:7.4f} {r['n_pk_50']:3d} {r['jtx']:7.1e} {r['jty']:7.1e}")
    assert r['err_g'] < 2e-4 and r['jtx'] < 1e-8 and r['jty'] < 1e-4 and r['ebal_err'] < 1e-2
print("Exact source-separated nonlinear energy budget (-dE_B + E_src = E_eta + E_nu over [t_din, t_80]):")
for r in st_res:
    print(f"  H={r['H']:3.0f}: E_src/E_eta={r['Esrc_Eet']:.3f}, total Enu/Eet={r['Enu_Eet']:.4f}, net Ohmic (E_eta-E_src)/(-dE_B)={r['f_eta_net']:.4f}, net Enu/(E_eta-E_src)={r['Enu_Eet_net']:.4f}, ebal_err={r['ebal_err']:.2e}")
assert st_res[0]['f_eta_net'] < st_res[1]['f_eta_net'] < st_res[2]['f_eta_net'] < st_res[3]['f_eta_net'] and st_res[3]['f_eta_net'] > 0.70

dlH_30_120 = np.log(120.0 / 30.0)
sig_tau = np.log(st_res[3]['tau50'] / st_res[1]['tau50']) / dlH_30_120
th_kr = np.log(st_res[3]['kr_pk'] / st_res[1]['kr_pk']) / dlH_30_120
p_JX = np.log(st_res[3]['J_X'] / st_res[1]['J_X']) / dlH_30_120
print(f"Measured H=30->120 exponents: tau50 ~ H^{sig_tau:.3f} (lin=3/7=0.429, SP=4/7=0.571), kr_pk ~ H^{th_kr:.3f} (SP=3/14=0.214), J_X ~ H^{p_JX:.3f}")
assert sig_tau > 0.55 and st_res[3]['tau50_g'] > 1.7 * st_res[0]['tau50_g'] and st_res[3]['kr_pk'] > 2.7 * (1.0 / np.sqrt(3.0))

print("3B. Full 2D nonlinear viscoresistive MHD (with inertia) -> Stokes-MHD at H=30 (96x64):")
print(f"{'Pm':>7s} {'g_hat':>8s} {'tau50_h':>8s} {'kr_pk':>8s} {'kJ_pk':>8s} {'J_X_pk':>8s} {'jtx':>8s} {'jty':>8s}")
r_st30 = st_res[1]
for pm in (1.0, 3.0, 10.0, 30.0):
    gh, t50h, krp, kjp, jxp, jtx, jty = run_full_mhd_2d(30.0, pm, Nx=96, Ny=64)
    print(f"{pm:7.1f} {gh:8.5f} {t50h:8.3f} {krp:8.4f} {kjp:8.4f} {jxp:8.3f} {jtx:8.1e} {jty:8.1e}")
print(f"{'Stokes':>7s} {r_st30['g_lin']:8.5f} {r_st30['tau50']:8.3f} {r_st30['kr_pk']:8.4f} {r_st30['kJ_pk']:8.4f} {r_st30['J_X']:8.3f} {r_st30['jtx']:8.1e} {r_st30['jty']:8.1e}")
assert abs(krp - r_st30['kr_pk']) / r_st30['kr_pk'] < 0.01 and abs(jxp - r_st30['J_X']) / r_st30['J_X'] < 0.02

def run_stokes_2d_unforced(H, Nx, Ny, eps_init=1e-2, stop_frac=0.80, dt_fac=0.010, cfl=0.09):
    """Exact unforced (P_src == 0) 2D nonlinear Stokes-MHD run verifying -dE_B = E_eta + E_nu to <1e-6."""
    g_lin, k_max = find_max_stokes(H, N=500)
    _, a_eig = get_stokes_eigenmode(k_max, H, N=min(Nx // 4, 150))
    Lx, Ly = 2.0 * np.pi, 2.0 * np.pi / k_max
    x = np.linspace(0.0, Lx, Nx, endpoint=False)
    y = np.linspace(0.0, Ly, Ny, endpoint=False)
    X, Y = np.meshgrid(x, y, indexing='ij')
    kx = np.fft.fftfreq(Nx, d=Lx / (2.0 * np.pi * Nx))
    ky = np.fft.rfftfreq(Ny, d=Ly / (2.0 * np.pi * Ny))
    KX, KY = np.meshgrid(kx, ky, indexing='ij')
    K2 = KX**2 + KY**2; K4 = K2 * K2
    inv_K4 = np.zeros_like(K4); inv_K4[K4 > 0] = 1.0 / K4[K4 > 0]
    kx_max = (Nx // 3) * (2.0 * np.pi / Lx); ky_max = (Ny // 3) * (2.0 * np.pi / Ly)
    dealias = (np.abs(KX) <= kx_max) & (np.abs(KY) <= ky_max)
    K2_max = float(np.max(K2 * dealias))
    psi_eig_x = np.full(Nx, a_eig[0] / np.sqrt(2.0))
    for l in range(1, len(a_eig)):
        psi_eig_x += a_eig[l] * np.cos(2.0 * l * x)
    psi_k = np.fft.rfft2(np.cos(X) + eps_init * psi_eig_x[:, None] * np.cos(k_max * Y)) * dealias
    invH = 1.0 / H

    def full_rhs(pk):
        Jk = K2 * pk
        Bx = np.fft.irfft2(1j * KY * pk, s=(Nx, Ny))
        By = np.fft.irfft2(-1j * KX * pk, s=(Nx, Ny))
        Jx = np.fft.irfft2(1j * KX * Jk, s=(Nx, Ny))
        Jy = np.fft.irfft2(1j * KY * Jk, s=(Nx, Ny))
        phi_k = -H * inv_K4 * (np.fft.rfft2(Bx * Jx + By * Jy) * dealias)
        ux = np.fft.irfft2(-1j * KY * phi_k, s=(Nx, Ny))
        uy = np.fft.irfft2(1j * KX * phi_k, s=(Nx, Ny))
        return (np.fft.rfft2(ux * By - uy * Bx) - (invH * K2) * pk) * dealias

    def diag(pk):
        Jk = K2 * pk
        Bx = np.fft.irfft2(1j * KY * pk, s=(Nx, Ny))
        By = np.fft.irfft2(-1j * KX * pk, s=(Nx, Ny))
        Jz = np.fft.irfft2(Jk, s=(Nx, Ny))
        Jx = np.fft.irfft2(1j * KX * Jk, s=(Nx, Ny))
        Jy = np.fft.irfft2(1j * KY * Jk, s=(Nx, Ny))
        phi_k = -H * inv_K4 * (np.fft.rfft2(Bx * Jx + By * Jy) * dealias)
        ux = np.fft.irfft2(-1j * KY * phi_k, s=(Nx, Ny))
        uy = np.fft.irfft2(1j * KX * phi_k, s=(Nx, Ny))
        om = np.fft.irfft2(-K2 * phi_k, s=(Nx, Ny))
        B2 = Bx * Bx + By * By
        k_rev = np.sqrt(float(np.mean(B2 * Jz * Jz)) / float(np.mean(B2 * B2)))
        k_J = np.sqrt(float(np.mean(Jz * Jz)) / float(np.mean(B2)))
        psi_r = np.fft.irfft2(pk, s=(Nx, Ny))
        dpsi = 0.5 * (float(np.max(psi_r[0, :])) - float(np.min(psi_r[0, :])))
        psi_tot = 0.5 * (float(np.max(psi_r)) - float(np.min(psi_r)))
        f_rec = dpsi / max(psi_tot, 1e-12)
        w_s = np.sqrt(max(0.0, 2.0 * f_rec))
        jx0 = np.abs(Jz[0, :]); iy_X = int(np.argmax(jx0)); J_X = float(jx0[iy_X])
        jp = np.roll(np.abs(Jz[:, iy_X]), Nx // 2)
        half_j = 0.5 * jp[Nx // 2]; ir = Nx // 2
        while ir < Nx - 1 and jp[ir] >= half_j:
            ir += 1
        del_X = ((ir - 1 - Nx // 2) + (jp[ir - 1] - half_j) / max(jp[ir - 1] - jp[ir], 1e-30)) * (Lx / Nx)
        EJ_k = K4 * np.abs(pk)**2; EJ_t = float(np.sum(EJ_k))
        jtx = float(np.sum(EJ_k[np.abs(KX) > 0.85 * kx_max])) / max(EJ_t, 1e-30)
        jty = float(np.sum(EJ_k[np.abs(KY) > 0.85 * ky_max])) / max(EJ_t, 1e-30)
        return (k_rev, k_J, f_rec, w_s, J_X, del_X, invH * float(np.mean(Jz * Jz)),
                invH * float(np.mean(om * om)), 0.5 * float(np.mean(B2)),
                float(np.sqrt(np.max(B2))), jtx, jty), (
            float(np.max(np.abs(ux))), float(np.max(np.abs(uy))), float(np.max(B2)))

    delta_in = (k_max * H)**(-1.0 / 3.0); dx, dy = Lx / Nx, Ly / Ny
    t = 0.0; dt_max = dt_fac / g_lin; hist = []; t_din = None
    while t < 22.0 / g_lin:
        d, (umx, umy, B2m) = diag(psi_k)
        hist.append((t, *d))
        if t_din is None and d[3] >= delta_in:
            t_din = t
        if d[2] >= stop_frac:
            break
        dt = min(dt_max, cfl / max(1e-12, umx / dx + umy / dy))
        rho = invH * K2_max + H * max(B2m, 1.0)
        s = max(2, int(np.ceil(np.sqrt(dt * rho / 0.55))))
        if s > 40:
            s = 40; dt = 0.55 * s * s / rho
        psi_k = rkc2_step(psi_k, full_rhs, dt, s)
        t += dt
    h = np.array(hist)
    dEB_tot = float(h[0, 9] - h[-1, 9])
    E_et_tot = float(simpson(h[:, 7], x=h[:, 0])); E_nu_tot = float(simpson(h[:, 8], x=h[:, 0]))
    ebal_tot = abs(dEB_tot - (E_et_tot + E_nu_tot)) / dEB_tot
    m_nl = h[:, 0] >= t_din
    dEB_nl = float(h[m_nl, 9][0] - h[m_nl, 9][-1])
    E_et_nl = float(simpson(h[m_nl, 7], x=h[m_nl, 0])); E_nu_nl = float(simpson(h[m_nl, 8], x=h[m_nl, 0]))
    ebal_nl = abs(dEB_nl - (E_et_nl + E_nu_nl)) / dEB_nl
    ijx = int(np.argmax(h[:, 5]))
    return {
        'H': H, 'kr_pk': float(np.max(h[:, 1])), 'kJ_pk': float(np.max(h[:, 2])),
        'J_X': float(h[ijx, 5]), 'J_X_over_B': float(h[ijx, 5] / h[ijx, 10]),
        'del_X': float(h[ijx, 6]), 'f_eta_tot': E_et_tot / dEB_tot,
        'f_eta_nl': E_et_nl / dEB_nl, 'Enu_Eet_nl': E_nu_nl / E_et_nl,
        'ebal_tot': ebal_tot, 'ebal_nl': ebal_nl,
        'jtx': float(np.max(h[:, 11])), 'jty': float(np.max(h[:, 12])),
    }

print("3C. Live unforced (P_src = 0) nonlinear 2D Stokes-MHD verification (eps_init=1e-2, exact -dE_B = E_eta + E_nu):")
print(f"{'H':>5s} {'grid':>8s} {'kr_pk':>7s} {'kr/kr0':>7s} {'kJ_pk':>7s} {'JX/Bpk':>7s} {'del_X':>7s} {'f_et_nl':>8s} {'Enu/Eet':>8s} {'ebal_tot':>9s} {'ebal_nl':>9s} {'jtx':>8s} {'jty':>8s}")
unf_res = []
for Hu, Nxu, Nyu in [(30.0, 128, 96), (60.0, 160, 112)]:
    ru = run_stokes_2d_unforced(Hu, Nxu, Nyu)
    unf_res.append(ru)
    print(f"{Hu:5.0f} {Nxu:3d}x{Nyu:<3d} {ru['kr_pk']:7.4f} {ru['kr_pk']*np.sqrt(3):6.2f}x {ru['kJ_pk']:7.4f} {ru['J_X_over_B']:7.3f} {ru['del_X']:7.4f} {ru['f_eta_nl']:8.4f} {ru['Enu_Eet_nl']:8.4f} {ru['ebal_tot']:9.2e} {ru['ebal_nl']:9.2e} {ru['jtx']:8.1e} {ru['jty']:8.1e}")
    assert ru['ebal_tot'] < 1e-6 and ru['ebal_nl'] < 1e-6 and ru['f_eta_nl'] > 0.80 and ru['jtx'] < 1e-15 and ru['jty'] < 1e-10
assert unf_res[1]['kr_pk'] > 2.1 * (1.0 / np.sqrt(3.0)) and unf_res[1]['del_X'] < 0.25 and unf_res[1]['J_X_over_B'] > 4.0

# =============================================================================
# PART 4: THEOREMS 3 & 4 — EXACT 3D MHD BOX IDENTITY, POLARIZATION THEOREM &
#         DISSIPATION-BUDGET-CONSISTENT SECTOR II BOUNDS
# =============================================================================
print("\n" + "=" * 78)
print("[4] THEOREMS 3 & 4: 3D POLARIZATION IDENTITY & DISSIPATION-BUDGET AUDIT")
print("=" * 78)

N3 = 32
L3 = 2.0 * np.pi
x3 = np.linspace(0.0, L3, N3, endpoint=False)
X3, Y3, Z3 = np.meshgrid(x3, x3, x3, indexing='ij')
kf = np.fft.fftfreq(N3, d=L3 / (2.0 * np.pi * N3))
KX3, KY3, KZ3 = np.meshgrid(kf, kf, kf, indexing='ij')
K2_3 = KX3**2 + KY3**2 + KZ3**2
K3 = np.sqrt(K2_3)
kp3 = np.sqrt(KX3**2 + KZ3**2)
mask3 = (K3 >= 4.0) & (K3 <= 12.0) & (kp3 > 1e-12)
rng3 = np.random.default_rng(2026)

def make_3d_divfree(aA, aS, k_par_cut=None):
    r1 = np.fft.fftn(rng3.standard_normal((N3, N3, N3)))
    r2 = np.fft.fftn(rng3.standard_normal((N3, N3, N3)))
    m = mask3.copy()
    if k_par_cut is not None:
        m &= (np.abs(KY3) <= k_par_cut)
    w = np.zeros_like(K3)
    w[m] = K3[m]**(-(5.0 / 3.0 + 2.0) / 2.0)
    c1 = aA * r1 * w; c2 = aS * r2 * w
    kps = np.where(kp3 > 1e-12, kp3, 1.0)
    ks = np.where(K3 > 1e-12, K3, 1.0)
    e1x, e1y, e1z = KZ3 / kps, np.zeros_like(KZ3), -KX3 / kps
    e2x, e2y, e2z = KX3 * KY3 / (ks * kps), -kps / ks, KZ3 * KY3 / (ks * kps)
    Bx = np.fft.ifftn(1j * c1 * e1x + c2 * e2x).real
    By = np.fft.ifftn(1j * c1 * e1y + c2 * e2y).real
    Bz = np.fft.ifftn(1j * c1 * e1z + c2 * e2z).real
    E = float(np.mean(Bx * Bx + By * By + Bz * Bz))
    return Bx, By, Bz, E, c1, c2

def diag_3d(Bx, By, Bz):
    Bxk, Byk, Bzk = np.fft.fftn(Bx), np.fft.fftn(By), np.fft.fftn(Bz)
    Jx = np.fft.ifftn(1j * (KY3 * Bzk - KZ3 * Byk)).real
    Jy = np.fft.ifftn(1j * (KZ3 * Bxk - KX3 * Bzk)).real
    Jz = np.fft.ifftn(1j * (KX3 * Byk - KY3 * Bxk)).real
    BxJ2 = (By * Jz - Bz * Jy)**2 + (Bz * Jx - Bx * Jz)**2 + (Bx * Jy - By * Jx)**2
    BdJ2 = (Bx * Jx + By * Jy + Bz * Jz)**2
    B2 = Bx * Bx + By * By + Bz * Bz
    J2 = Jx * Jx + Jy * Jy + Jz * Jz
    kr = np.sqrt(float(np.mean(BxJ2)) / float(np.mean(B2 * B2)))
    kbdj = np.sqrt(float(np.mean(BdJ2)) / float(np.mean(B2 * B2)))
    kj = np.sqrt(float(np.mean(J2)) / float(np.mean(B2)))
    s2 = float(np.mean(BxJ2)) / float(np.mean(B2 * J2))
    cbj = float(np.mean(B2 * J2)) / (float(np.mean(B2)) * float(np.mean(J2)))
    kap = float(np.mean(B2 * B2)) / (float(np.mean(B2))**2)
    ierr = abs((kr / kj)**2 - s2 * cbj / kap)
    return kr, kbdj, kj, s2, cbj, kap, ierr

dBx, dBy, dBz, E0, c1, c2 = make_3d_divfree(1.0, 1.0)
fac = 1.0 / np.sqrt(E0)
dBx_k, dBy_k, dBz_k = np.fft.fftn(dBx * fac), np.fft.fftn(dBy * fac), np.fft.fftn(dBz * fac)
dJx = np.fft.ifftn(1j * (KY3 * dBz_k - KZ3 * dBy_k)).real
dJy = np.fft.ifftn(1j * (KZ3 * dBx_k - KX3 * dBz_k)).real
dJz = np.fft.ifftn(1j * (KX3 * dBy_k - KY3 * dBx_k)).real
act_bxj2 = float(np.mean(dJz * dJz + dJx * dJx))
act_bdj2 = float(np.mean(dJy * dJy))
pred_bxj2 = float(np.sum(K2_3 * np.abs(c2 * fac)**2 + KY3**2 * np.abs(c1 * fac)**2)) / (N3**6)
pred_bdj2 = float(np.sum(kp3**2 * np.abs(c1 * fac)**2)) / (N3**6)
rd_bxj = abs(act_bxj2 - pred_bxj2) / pred_bxj2
rd_bdj = abs(act_bdj2 - pred_bdj2) / pred_bdj2
_, _, _, _, _, _, ie1 = diag_3d(dBx * fac * 1e-3, 1.0 + dBy * fac * 1e-3, dBz * fac * 1e-3)
print(f"Exact 3D polarization theorem (N=32^3, div-free dB): <|B0 x dJ|^2> rel_diff={rd_bxj:.2e}, <|B0 . dJ|^2> rel_diff={rd_bdj:.2e}, box_id_err={ie1:.2e}")
assert rd_bxj < 1e-14 and rd_bdj < 1e-14 and ie1 < 1e-15

B0y = np.sqrt(2.0) * np.sin(X3)
kr0, _, kj0, _, _, kap0, ie0 = diag_3d(np.zeros_like(X3), B0y, np.zeros_like(X3))
print(f"3D sinusoidal fold (k_rev0={kr0:.4f}=1/sqrt(3)) + 15%-energy sub-fold cascade (k in [4,12]):")
for lbl, aA, aS, kpc in [
    ("Pure Alfvenic (aniso k_par<=1)", 1.0, 0.0, 1.0),
    ("50/50 Alfven+Slow (aniso)",      1.0, 1.0, 1.0),
    ("Pure Slow (aniso k_par<=1)",     0.0, 1.0, 1.0),
]:
    bx, by, bz, e, _, _ = make_3d_divfree(aA, aS, k_par_cut=kpc)
    f = np.sqrt(0.15 / e)
    kr, kbdj, kj, s2, cbj, kap, ierr = diag_3d(bx * f, B0y + by * f, bz * f)
    print(f"  {lbl:32s}: k_rev={kr:.4f} ({kr/kr0:.2f}x), k_B.J={kbdj:.4f}, k_J={kj:.4f}, sin^2(th)={s2:.3f}, id_err={ierr:.1e}")
    assert ierr < 1e-15

# 4B: Exact Ohmic-dissipation-budget audit of withdrawn vs repaired Sector II scalings
print("4B. Exact Ohmic dissipation budget audit (eps_M,slow / (U^3/L) and k_rev^slow / Rm^(1/2)) at Re=1e6, f_s=1, a_A=1:")
# Each entry: (label, alpha, p_kmin_Re, p_kmin_Pm, p_kcut_Re, p_kcut_Pm, consistent)
budget_cases = [
    ("WITHDRAWN sub-k* a=5/3 @k_nu",     Fraction(5, 3),  Fraction(3, 10), Fraction(1, 2), Fraction(3, 4), Fraction(0, 1), False),
    ("WITHDRAWN sub-k* a=3/2 @k_nu",     Fraction(3, 2),  Fraction(3, 10), Fraction(1, 2), Fraction(3, 4), Fraction(0, 1), False),
    ("WITHDRAWN outer a=3/2 @Re^(3/4)",  Fraction(3, 2),  Fraction(0, 1),  Fraction(0, 1), Fraction(3, 4), Fraction(0, 1), False),
    ("REPAIRED outer a=5/3 @Re^(3/4)",   Fraction(5, 3),  Fraction(0, 1),  Fraction(0, 1), Fraction(3, 4), Fraction(0, 1), True),
    ("REPAIRED outer a=3/2 @Re^(2/3)",   Fraction(3, 2),  Fraction(0, 1),  Fraction(0, 1), Fraction(2, 3), Fraction(0, 1), True),
    ("REPAIRED sub-k* a=19/9 @k_nu",     Fraction(19, 9), Fraction(3, 10), Fraction(1, 2), Fraction(3, 4), Fraction(0, 1), True),
    ("REPAIRED sub-k* a=19/9 @k_eta,tr", Fraction(19, 9), Fraction(3, 10), Fraction(1, 2), Fraction(3, 4), Fraction(1, 2), True),
]
for lbl, alp, pk0_Re, pk0_Pm, pkc_Re, pkc_Pm, is_ok in budget_cases:
    pref = (alp - 1) / (3 - alp)
    p_Re_k2 = (alp - 1) * pk0_Re + (3 - alp) * pkc_Re
    p_Pm_k2 = (alp - 1) * pk0_Pm + (3 - alp) * pkc_Pm
    p_Re_eps = p_Re_k2 - 1
    p_Pm_eps = p_Pm_k2 - 1
    eps_pm1 = float(pref) * (1e6)**float(p_Re_eps)
    kr_over_rm05_pm1 = np.sqrt(eps_pm1)
    eps_pm100 = float(pref) * (1e6)**float(p_Re_eps) * (100.0)**float(p_Pm_eps)
    print(f"  {lbl:34s}: k_rev~Re^({p_Re_k2/2})Pm^({p_Pm_k2/2}) | eps_M~({pref})Re^({p_Re_eps})Pm^({p_Pm_eps}) | Pm=1: eps={eps_pm1:6.3f}, kr/Rm^.5={kr_over_rm05_pm1:5.3f} | Pm=100: eps={eps_pm100:.4f}")
    if is_ok:
        assert p_Re_eps <= 0 and p_Pm_eps <= 0 and p_Re_k2 <= 1 and p_Pm_k2 <= 1
    else:
        assert p_Re_eps > 0 and eps_pm1 > 1.5

# =============================================================================
# PART 5: QUANTITATIVE FORENSIC AUDIT OF GKS22 (2022) FIGS. 8, 9, 11 & TABLE I
# =============================================================================
print("\n" + "=" * 78)
print("[5] QUANTITATIVE AUDIT OF GKS22 (PRX 12, 041027) FIGS. 8, 9, 11 & TABLE I")
print("=" * 78)

GKS22_DATA = [
    ('a1', 280,   1,   920.0,   920, 0.12, 0.06,  6.834, 0.06, 0.3937),
    ('a2', 280,  10,    76.0,   760, 0.10, 0.07,  5.550, 0.20, 1.0963),
    ('a3', 280,  50,    12.9,   640, 0.08, 0.08,  5.790, 0.19, 1.6963),
    ('a4', 280, 100,     7.0,   700, 0.09, 0.10,  5.744, 0.23, 2.1706),
    ('a5', 280, 200,     3.6,   720, 0.09, 0.11,  5.662, 0.35, np.nan),
    ('a6', 280, 300,     2.5,   750, 0.09, 0.12,  5.743, 0.27, np.nan),
    ('a7', 280, 500,     1.45,  720, 0.09, 0.12,  5.478, 0.31, np.nan),
    ('b1', 560,   1,  2200.0,  2200, 0.14, 0.09, 10.187, 0.79, 0.3446),
    ('b2', 560,  10,   189.0,  1890, 0.12, 0.09,  9.623, 0.27, 0.8957),
    ('b3', 560,  50,    33.0,  1640, 0.10, 0.11,  9.243, 0.36, 1.1446),
    ('b4', 560, 100,    18.7,  1870, 0.12, 0.13,  9.887, 0.07, 1.4142),
    ('b5', 560, 200,    10.2,  2000, 0.13, 0.16,  9.188, 0.25, np.nan),
    ('b6', 560, 300,     7.2,  2200, 0.14, 0.18,  9.579, 0.28, np.nan),
    ('b7', 560, 500,     4.7,  2300, 0.15, 0.19,  9.556, 0.08, np.nan),
    ('c1',1120,   1, 10400.0, 10400, 0.16, 0.12, 14.473, 0.39, 0.3868),
    ('c2',1120,  10,   940.0,  9400, 0.15, 0.13, 14.493, 0.63, 1.3637),
    ('c3',1120,  50,   163.0,  8200, 0.13, 0.13, 15.812, 0.58, 1.3509),
    ('c4',1120, 100,    82.0,  8200, 0.13, 0.14, 16.298, 0.58, 1.4372),
    ('c5',1120, 200,    47.0,  9300, 0.15, 0.17, 15.605, 0.88, np.nan),
    ('c6',1120, 300,    33.0, 10000, 0.16, 0.19, 15.535, 0.50, np.nan),
    ('c7',1120, 500,    22.0, 11200, 0.18, 0.23, 15.720, 0.43, np.nan),
    ('d1',2240,   1, 50000.0, 50000, 0.19, 0.16, 21.563, 0.94, 0.3959),
    ('d2',2240,  10,  4800.0, 48000, 0.18, 0.17, 20.670, 0.64, 2.6141),
    ('d3',2240,  50,   870.0, 43000, 0.16, 0.17, 21.547, 0.99, 3.0937),
    ('d4',2240, 100,   430.0, 43000, 0.16, 0.16, 24.963, 0.51, 3.1483),
    ('b2d',1120, 10,   250.0,  2500, 0.16, 0.12, 11.818, 0.10, np.nan),
    ('c2d',2240, 10,  1130.0, 11300, 0.18, 0.16, 17.528, 0.77, np.nan),
]
DMAP = {r[0]: r for r in GKS22_DATA}

print("5A. Pairwise Pm-exponent beta_meas of k_BxJ / Rm^(3/10) within 2240^3 (d1-d4):")
for r1n, r2n in [('d1', 'd2'), ('d2', 'd3'), ('d3', 'd4')]:
    r1, r2 = DMAP[r1n], DMAP[r2n]
    q1, q2 = r1[7] / r1[4]**0.3, r2[7] / r2[4]**0.3
    s1, s2 = r1[8] / r1[7], r2[8] / r2[7]
    dlP = np.log(r2[2] / r1[2])
    beta_m = np.log(q2 / q1) / dlP
    sig_b = np.sqrt(s1 * s1 + s2 * s2) / dlP
    z_02 = (0.20 - beta_m) / sig_b
    print(f"  {r1n}->{r2n} (Pm={r1[2]:3d}->{r2[2]:3d}, Re={r1[3]:5.0f}->{r2[3]:4.0f}): q={q1:.4f}->{q2:.4f}, beta_meas={beta_m:+.4f}+-{sig_b:.4f} ({z_02:+.1f} sigma from +0.20)")

def fit_pl(rows, fix_a=None, fix_b=None, weighted=True):
    y = np.array([np.log(r[7]) for r in rows])
    sig = np.array([r[8] / r[7] for r in rows])
    w = (1.0 / (sig * sig)) if weighted else np.ones_like(y)
    lRm = np.array([np.log(r[4]) for r in rows])
    lPm = np.array([np.log(r[2]) for r in rows])
    cols = [np.ones_like(y)]; ya = y.copy()
    if fix_a is None: cols.append(lRm)
    else: ya -= fix_a * lRm
    if fix_b is None: cols.append(lPm)
    else: ya -= fix_b * lPm
    X = np.column_stack(cols)
    cov = np.linalg.inv((X.T * w) @ X)
    th = cov @ ((X.T * w) @ ya)
    resid = ya - X @ th
    chi2 = float(np.sum((resid / sig)**2))
    rms_pct = 100.0 * float(np.sqrt(np.mean(resid**2)))
    return th, np.sqrt(np.diag(cov)), chi2, len(rows) - len(th), rms_pct

print("\n5B. WLS & OLS model comparison (viscoresistive (0.3,0.2) vs inviscid (0.3,0.0) vs resistive (0.5,0.0)):")
for lbl, flt in [
    ("2240^3 tearing (d1-d3, Re>=870, n=3)",      lambda r: r[0] in ('d1', 'd2', 'd3')),
    ("2240^3 all (d1-d4, n=4)",                   lambda r: r[0] in ('d1', 'd2', 'd3', 'd4')),
    ("High-Rm tearing (Rm>=8000, Re>=400, n=7)",  lambda r: r[4] >= 8000 and r[3] >= 400),
    ("All tearing candidates (Re>=400, n=9)",     lambda r: r[3] >= 400),
]:
    sub = [r for r in GKS22_DATA if flt(r)]
    _, _, c2_v, dof_v, rms_v = fit_pl(sub, 0.3, 0.2, True)
    _, _, c2_i, dof_i, rms_i = fit_pl(sub, 0.3, 0.0, True)
    _, _, c2_r, dof_r, rms_r = fit_pl(sub, 0.5, 0.0, True)
    th_o, se_o, _, _, _ = fit_pl(sub, None, None, False) if len(sub) >= 4 else (None, None, 0, 0, 0)
    print(f"  {lbl}:")
    print(f"    (0.3,0.2) visc: chi2/dof={c2_v:7.2f}/{dof_v} (rms={rms_v:5.2f}%) | (0.3,0.0) inv: chi2/dof={c2_i:6.2f}/{dof_i} (rms={rms_i:5.2f}%) | (0.5,0.0) res: chi2/dof={c2_r:7.2f}/{dof_r}")
    if len(sub) >= 7:
        th_w, se_w, c2_w, dof_w, _ = fit_pl(sub, None, None, True)
        print(f"    Free WLS: alpha={th_w[1]:+.4f}+-{se_w[1]:.4f}, beta={th_w[2]:+.4f}+-{se_w[2]:.4f} (chi2/dof={c2_w:.2f}/{dof_w}) | Free OLS: alpha={th_o[1]:+.4f}, beta={th_o[2]:+.4f}")
assert fit_pl([DMAP[k] for k in ('d1', 'd2', 'd3')], 0.3, 0.2, True)[2] > 140.0
assert fit_pl([DMAP[k] for k in ('d1', 'd2', 'd3')], 0.3, 0.0, True)[2] < 2.5

print("\n5C. Model-independent matched-Re Stokes-invariance test (k/Rm^.5 ratio vs Stokes Re^-.2):")
for r1n, r2n in [('c2', 'd3'), ('c2d', 'd3'), ('b2', 'c3'), ('a2', 'c4'), ('b3', 'c6'), ('b4', 'c7')]:
    r1, r2 = DMAP[r1n], DMAP[r2n]
    y1, y2 = r1[7] / np.sqrt(r1[4]), r2[7] / np.sqrt(r2[4])
    print(f"  {r1n:>3s} (Re={r1[3]:6.1f}, Pm={r1[2]:3d}) vs {r2n:>3s} (Re={r2[3]:6.1f}, Pm={r2[2]:3d}): k/Rm^.5 = {y1:.4f} vs {y2:.4f} | obs_ratio={y2/y1:.3f} vs Stokes={(r2[3]/r1[3])**(-0.2):.3f}")

q_b2, q_b2d = DMAP['b2'][7] / DMAP['b2'][4]**0.3, DMAP['b2d'][7] / DMAP['b2d'][4]**0.3
q_c2, q_c2d = DMAP['c2'][7] / DMAP['c2'][4]**0.3, DMAP['c2d'][7] / DMAP['c2d'][4]**0.3
print(f"Resolution jumps at fixed (nu, eta), Pm=10: b2->b2d +{100*(q_b2d/q_b2 - 1):.1f}%, c2->c2d +{100*(q_c2d/q_c2 - 1):.1f}% in k_BxJ/Rm^.3")

print("\n5D. Exact 6th-order tearing y_tear (Lambda=1, Table I alpha_A) & Fig. 11 G_struct on d1-d4:")
print(f"{'run':>4s} {'Pm':>4s} {'Re':>6s} {'Rm':>6s} {'aA':>5s} {'f_eta':>6s} {'G_str':>8s} {'Pm/Re^.4':>8s} | {'k_obs':>6s} {'y_tear':>7s} {'k/y_t':>6s} {'H_lam':>7s}")
for rn in ('d1', 'd2', 'd3', 'd4'):
    r = DMAP[rn]
    aA = r[6] / r[5]
    f_eta = 1.0 / (1.0 + r[9])
    G_str = (r[7] / np.sqrt(r[4]))**2 * (aA * aA / f_eta)
    yt, _ = solve_k_tear(r[4], r[2], Lambda=1.0, alpha_A=aA, N=350)
    H_l = aA * r[4] / (yt * np.sqrt(r[2]))
    print(f"{rn:>4s} {r[2]:4d} {r[3]:6.0f} {r[4]:6d} {aA:5.3f} {f_eta:6.4f} {G_str:8.5f} {r[2]/r[3]**0.4:8.3f} | {r[7]:6.3f} {yt:7.2f} {r[7]/yt:6.4f} {H_l:7.2f}")

f_b2 = 1.0 / (1.0 + DMAP['b2'][9])
f_d2 = 1.0 / (1.0 + DMAP['d2'][9])
ku_ratio_pred = np.sqrt(((1.0 - f_d2) * DMAP['d2'][3]) / ((1.0 - f_b2) * DMAP['b2'][3]))
print(f"Fig. 9 energy-balance k_u(d2)/k_u(b2): sqrt((1-f_eta)*Re) predicts {ku_ratio_pred:.2f}x (observed Fig. 9: 20.5/3.75 = {20.5/3.75:.2f}x)")

print("\n5E. Complete 4-sector (Re, Pm) phase diagram & classification of 27 GKS22 + 6 Schekochihin et al. (2004) S1-S6 runs:")
S04_DATA = [
    ('S1-sat', 128,   50, 2.0, 0.39, 0.13, 2.8, 0.95),
    ('S2-sat', 128,  125, 1.9, 0.36, 0.20, 3.6, 1.20),
    ('S3-sat', 128,  250, 1.9, 0.34, 0.36, 4.3, 1.50),
    ('S4-sat', 256,  500, 1.9, 0.36, 0.33, 5.5, 1.80),
    ('S5-sat', 256, 1250, 1.8, 0.33, 0.49, 7.4, 2.40),
    ('S6-sat', 256, 2500, 1.8, 0.32, 0.43, 9.6, 3.00),
]
H_C_PLASM = 1e4
RE_PLASM = H_C_PLASM**(11.0 / 8.0)
print(f"Exact boundaries (Lambda=1): Sector I (aA^2*Re < Phi_min={Phi_min:.2f}) | Sector II (Pm < Re^0.9; IIa Pm < Re^0.4, IIb Re^0.4<=Pm<Re^0.9) | Sector III (Pm >= Re^0.9, {Phi_min:.2f} <= aA^2*Re < {RE_PLASM:.2e}) | Sector IV (aA^2*Re >= {RE_PLASM:.2e})")

def classify_4sector(Re, Pm, aA2, Lam=1.0):
    Re_eff = aA2 * Re
    if Re_eff < Lam * Phi_min:
        return "I"
    if Pm < Re**0.9:
        return "IIa" if Pm < Re**0.4 else "IIb"
    if Re_eff < Lam * RE_PLASM:
        return "III"
    return "IV"

all_dns = []
for r in GKS22_DATA:
    all_dns.append(('GKS22', r[0], r[2], r[3], r[4], (r[6] / r[5])**2, r[7] / np.sqrt(r[4])))
for r in S04_DATA:
    rm4 = r[2] * r[3]
    all_dns.append(('S04', r[0], r[2], r[3], rm4, r[5] / r[4], r[6] / np.sqrt(rm4)))

print(f"  {'Src':>5s} {'Run':>6s} {'Pm':>4s} {'Re':>7s} {'aA^2*Re':>8s} {'Pm/Re^.4':>8s} {'Pm/Re^.9':>9s} {'k/Rm^.5':>7s} | {'Sec(L=1)':>8s} {'Sec(L=3)':>8s}")
cnt_L1 = {'I': 0, 'IIa': 0, 'IIb': 0, 'III': 0, 'IV': 0}
cnt_L3 = {'I': 0, 'IIa': 0, 'IIb': 0, 'III': 0, 'IV': 0}
for src, rn, pm, re, rm, aA2, kr_rm in all_dns:
    s1 = classify_4sector(re, pm, aA2, Lam=1.0)
    s3 = classify_4sector(re, pm, aA2, Lam=3.0)
    cnt_L1[s1] += 1; cnt_L3[s3] += 1
    print(f"  {src:>5s} {rn:>6s} {pm:4d} {re:7.1f} {aA2*re:8.2f} {pm/re**0.4:8.3f} {pm/re**0.9:9.4f} {kr_rm:7.4f} | {s1:>8s} {s3:>8s}")

s04_pms = np.array([r[2] for r in S04_DATA], float)
s04_ks = np.array([r[6] for r in S04_DATA], float)
s04_max_Reeff = max((r[5] / r[4]) * r[3] for r in S04_DATA)
s04_slope = float(np.polyfit(np.log(s04_pms), np.log(s04_ks), 1)[0])
print(f"Sector census (33 published DNS runs): Lam=1 -> I:{cnt_L1['I']}, IIa:{cnt_L1['IIa']}, IIb:{cnt_L1['IIb']}, III:{cnt_L1['III']} (all marginal aA^2*Re<=95.1), IV:{cnt_L1['IV']} | Lam=3 -> I:{cnt_L3['I']}, IIa:{cnt_L3['IIa']}, IIb:{cnt_L3['IIb']}, III:{cnt_L3['III']}, IV:{cnt_L3['IV']}")
print(f"S04 S1-S6 check: max(aA^2*Re)={s04_max_Reeff:.2f} << Phi_min={Phi_min:.2f} (100% Sector I), finite-Pm OLS slope k_BxJ ~ Pm^{s04_slope:.3f}")
print(f"Asymptotic reach thresholds: Sector III (Re>=1e4) needs Pm>={1e4**0.9:.0f}, Rm>={1e4**1.9:.2e} | Sector IV needs Re>={RE_PLASM:.2e}, Pm>={RE_PLASM**0.9:.2e}, Rm>={RE_PLASM**1.9:.2e}")
assert cnt_L1['IV'] == 0 and cnt_L3['III'] == 0 and cnt_L3['IV'] == 0 and s04_max_Reeff < 3.0 and sum(cnt_L1.values()) == 33

print("\n" + "=" * 78)
print(f"ALL CHECKS PASSED (exit 0) in {time.time() - T_GLOBAL:.2f} s")
print("=" * 78)
