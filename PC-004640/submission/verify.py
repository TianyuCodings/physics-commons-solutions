#!/usr/bin/env python3
"""
Verification suite for PC-4640 (PC-004640):
  Superspace Hubbard-Stratonovich Self-Consistent Single-Particle Variational Field Theory
  (Gamma_SC-1p[Delta] and its Gaussian-trajectory closure Gamma_SC-1p^Gauss[Delta, C_X])
  for finite-dimensional overdamped Brownian liquids with smooth positive-definite bare
  interactions (Gaussian Core Model, v(r) = eps * exp(-(r/sigma)^2)).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: ~60-90 seconds single-threaded (well under 5 minutes).
Exit code: 0 if all assertions pass.
"""
import os
# Prevent thread-pool contention on high-core hosts for small NumPy arrays
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import sys
import time
import numpy as np
from scipy import optimize, special, linalg

_GL_CACHE = {}

def get_gl(n):
    if n not in _GL_CACHE:
        _GL_CACHE[n] = np.polynomial.legendre.leggauss(n)
    return _GL_CACHE[n]

def get_k_grid(d, n_k=140, k_max=28.0):
    """Gauss-Legendre radial grid on [0, k_max] with d-dim spherical Fourier weight S_{d-1}/(2pi)^d k^{d-1} dk."""
    x, w = get_gl(n_k)
    k = 0.5 * k_max * (x + 1.0)
    wk = 0.5 * k_max * w
    log_pref = np.log(2.0) + 0.5 * d * np.log(np.pi) - special.gammaln(0.5 * d) - d * np.log(2.0 * np.pi)
    weight = wk * np.exp(log_pref + (d - 1.0) * np.log(k))
    return k, weight

def gcm_v(k, d, eps=1.0, sigma=1.0):
    """Fourier transform of d-dim GCM pair potential v(r) = eps * exp(-(r/sigma)^2)."""
    return np.exp(np.log(eps) + 0.5 * d * np.log(np.pi * sigma**2) - 0.25 * (k * sigma)**2)

# =============================================================================
# Core static replica & dynamical plateau / critical-point evaluators
# =============================================================================
def eval_gcm_logdomain(d, rho, beta, A, n_pts=300):
    """Overflow-safe log-domain evaluation of plateau, derivative, lambda, and variances for arbitrary d."""
    log_u0 = np.log(beta * rho) + 0.5 * d * np.log(np.pi)
    k_cross = np.sqrt(max(4.0 * log_u0, 1.0))
    k_peak = np.sqrt((d + 5.0) / (1.0 + 4.0 * max(A, 1e-12)))
    k_max = max(28.0, max(k_cross, k_peak) + 12.0 / np.sqrt(0.5 + 2.0 * max(A, 1e-12)))

    x, w = get_gl(n_pts)
    k = 0.5 * k_max * (x + 1.0)
    wk = 0.5 * k_max * w

    log_pref = np.log(2.0) + 0.5 * d * np.log(np.pi) - special.gammaln(0.5 * d) - d * np.log(2.0 * np.pi)
    log_v = 0.5 * d * np.log(np.pi) - 0.25 * k**2
    log_u = np.log(beta * rho) + log_v
    log_1pu = np.logaddexp(0.0, log_u)

    Ak2 = A * k**2
    omfs = -np.expm1(-Ak2)
    log_Dk = np.logaddexp(0.0, log_u + np.log(np.maximum(omfs, 1e-300)))
    log_jac = log_pref + (d - 1.0) * np.log(k)

    base = log_jac + 2.0 * log_u - np.log(d * rho)
    M_inf = np.sum(wk * np.exp(base + 2.0 * np.log(k) - 2.0 * Ak2 - log_1pu - log_Dk))
    dM_dA = -np.sum(wk * (
        np.exp(base + 4.0 * np.log(k) - 2.0 * Ak2 - log_1pu - log_Dk)
        + np.exp(base + 4.0 * np.log(k) - 2.0 * Ak2 - 2.0 * log_Dk)
    ))
    Cl = A * np.sum(wk * (
        0.125 * np.exp(base + 6.0 * np.log(k) - 2.0 * Ak2 - log_1pu - log_Dk)
        + 0.375 * np.exp(base + 6.0 * np.log(k) - 2.0 * Ak2 - 2.0 * log_Dk)
    ))
    Cc = A * 0.25 * np.sum(wk * np.exp(base + 6.0 * np.log(k) + log_u - 3.0 * Ak2 - 3.0 * log_Dk))
    lam_dyn = Cl / (0.25 / (A**2) - Cc)
    w2 = (4.0 * d / A) * Cl
    w1 = (d / A**3) * (1.0 - 4.0 * A**2 * Cc)
    lam_rep = w2 / w1

    sig2_slow = np.sum(wk * np.exp(log_jac + 2.0 * log_u - Ak2 - log_1pu - log_Dk - np.log(rho)))
    sig2_tot = np.sum(wk * np.exp(log_jac + 2.0 * log_u - log_1pu - np.log(rho)))
    return {
        "M_inf": M_inf, "F": A * M_inf, "dF_dA": M_inf + A * dM_dA,
        "lam_dyn": lam_dyn, "lam_rep": lam_rep, "w1": w1, "w2": w2,
        "sig2_slow": sig2_slow, "sig2_tot": sig2_tot,
    }

def solve_mct_exponents(lam):
    a = optimize.brentq(lambda x: special.gamma(1.0 - x)**2 / special.gamma(1.0 - 2.0 * x) - lam, 1e-6, 0.499999)
    b = optimize.brentq(lambda x: special.gamma(1.0 + x)**2 / special.gamma(1.0 + 2.0 * x) - lam, 1e-6, 0.999999)
    return a, b, 0.5 / a + 0.5 / b

def find_critical_gcm(d, rho, lb_init=None, la_init=None):
    if lb_init is None:
        def max_F(lb):
            beta = np.exp(lb)
            grid = np.linspace(-16.0, 2.0, 60)
            vals = [eval_gcm_logdomain(d, rho, beta, np.exp(la), 160)["F"] for la in grid]
            idx = int(np.argmax(vals))
            res = optimize.minimize_scalar(
                lambda la: -eval_gcm_logdomain(d, rho, beta, np.exp(la), 200)["F"],
                bounds=(grid[max(0, idx - 2)], grid[min(59, idx + 2)]), method="bounded"
            )
            return -res.fun, res.x
        lo, hi = -2.0, 20.0
        while max_F(hi)[0] < 1.0:
            hi += 15.0
        while max_F(lo)[0] > 1.0:
            lo -= 5.0
        lb_init = optimize.brentq(lambda x: max_F(x)[0] - 1.0, lo, hi, xtol=1e-6)
        _, la_init = max_F(lb_init)

    sol = optimize.root(
        lambda z: [
            eval_gcm_logdomain(d, rho, np.exp(z[0]), np.exp(z[1]), 320)["F"] - 1.0,
            eval_gcm_logdomain(d, rho, np.exp(z[0]), np.exp(z[1]), 320)["dF_dA"] * np.exp(z[1]),
        ],
        [lb_init, la_init], tol=1e-13
    )
    beta_c, A_c = np.exp(sol.x[0]), np.exp(sol.x[1])
    out = eval_gcm_logdomain(d, rho, beta_c, A_c, 400)
    a, b, gamma = solve_mct_exponents(out["lam_dyn"])
    out.update({"T_d": 1.0 / beta_c, "A_c": A_c, "a": a, "b": b, "gamma": gamma,
                "lb": sol.x[0], "la": sol.x[1]})
    return out

def solve_static_replica_grid(d, rho, beta, k, weight, v_k):
    u = beta * rho * v_k
    inv_1pu = 1.0 / (1.0 + u)
    coeff = (rho / d) * weight * (k**2) * ((beta * v_k)**2) * inv_1pu

    def F_A(A):
        fs = np.exp(-A * k**2)
        om = -np.expm1(-A * k**2)
        return A * np.sum(coeff * (fs**2) / (1.0 + u * om))

    grid = np.linspace(-18.0, 2.0, 100)
    vals = [F_A(np.exp(la)) for la in grid]
    idx = int(np.argmax(vals))
    res = optimize.minimize_scalar(
        lambda la: -F_A(np.exp(la)),
        bounds=(grid[max(0, idx - 2)], grid[min(99, idx + 2)]),
        method="bounded", options={"xatol": 1e-13}
    )
    F_max = -res.fun
    A_peak = np.exp(res.x)
    if F_max < 1.0:
        return None, F_max
    A_rep = optimize.brentq(lambda A: F_A(A) - 1.0, 1e-12, A_peak, xtol=1e-14, rtol=1e-14)
    fs = np.exp(-A_rep * k**2)
    om = -np.expm1(-A_rep * k**2)
    f_rep = fs / (1.0 + u * om)
    g_rep = inv_1pu * f_rep
    sig2_slow = rho * np.sum(weight * ((beta * v_k)**2) * g_rep)
    sig2_tot = rho * np.sum(weight * ((beta * v_k)**2) * inv_1pu)
    k_curv = (rho / d) * np.sum(weight * (k**2) * ((beta * v_k)**2) * g_rep)
    return {
        "A": A_rep, "Delta_inf": 2.0 * A_rep, "fs": fs, "f": f_rep, "g": g_rep,
        "sig2_slow": sig2_slow, "sig2_tot": sig2_tot, "k_curv": k_curv, "F_max": F_max,
    }, F_max

def find_critical_on_grid(d, rho, k, weight, v_k):
    def F_d(beta, A):
        u = beta * rho * v_k
        fs = np.exp(-A * k**2)
        om = -np.expm1(-A * k**2)
        Dk = 1.0 + u * om
        c = (rho / d) * weight * (k**2) * ((beta * v_k)**2)
        gc = fs / ((1.0 + u) * Dk)
        M = np.sum(c * gc * fs)
        dM = -np.sum(c * (k**2) * fs * (gc + fs / Dk**2))
        Cl = A * np.sum(c * (k**4) * fs * (0.125 * gc + 0.375 * fs / Dk**2))
        Cc = A * 0.25 * np.sum(c * (k**4) * u * (fs**3) / Dk**3)
        lam = Cl / (0.25 / A**2 - Cc)
        w2 = (4.0 * d / A) * Cl
        w1 = (d / A**3) * (1.0 - 4.0 * A**2 * Cc)
        return A * M, M + A * dM, lam, w1, w2

    # Coarse guess from log-domain finder
    ref = find_critical_gcm(d, rho)
    sol = optimize.root(
        lambda z: [F_d(np.exp(z[0]), np.exp(z[1]))[0] - 1.0,
                   F_d(np.exp(z[0]), np.exp(z[1]))[1] * np.exp(z[1])],
        [ref["lb"], ref["la"]], tol=1e-14
    )
    bc, Ac = np.exp(sol.x[0]), np.exp(sol.x[1])
    _, _, lam, w1, w2 = F_d(bc, Ac)
    a, b, gamma = solve_mct_exponents(lam)
    return 1.0 / bc, Ac, lam, w1, w2, a, b, gamma

# =============================================================================
# Real-time 2nd-order hybrid FGHL solver for coupled Eqs. (I)-(III)
# =============================================================================
def solve_dynamics_fghl(d, rho, beta, k, weight, v_k, D0=1.0, N_block=128, dt0=None, t_max=1e12, store_full=False):
    """
    2nd-order midpoint-split Fuchs-Gotze-Hofacker-Latz logarithmic-time decimation solver
    for Eqs. (I)-(III) of Gamma_SC-1p^Gauss.
    """
    n_k = len(k)
    k2 = k**2
    u = beta * rho * v_k
    S_k = 1.0 / (1.0 + u)
    M_c = (rho / d) * weight * k2 * ((beta * v_k)**2) * S_k

    gamma_max = np.max(D0 * k2 * (1.0 + u))
    if dt0 is None:
        dt0 = min(1e-5, 0.01 / max(gamma_max, 1.0))
    n_dec = max(1, int(np.ceil(np.log2(t_max / (N_block * dt0)))))

    h = dt0
    Delta = np.zeros(N_block + 1)
    M = np.zeros(N_block + 1)
    fs = np.ones((N_block + 1, n_k))
    phi = np.ones((N_block + 1, n_k))
    bD = np.zeros(N_block + 1)
    bM = np.zeros(N_block + 1)
    bfs = np.ones((N_block + 1, n_k))
    bphi = np.ones((N_block + 1, n_k))
    M[0] = np.sum(M_c)

    def step(i, h_c):
        m = i // 2
        if m >= 1:
            I3_k = fs[i - 1] * bphi[1]
            if m >= 2:
                ja = np.arange(2, m + 1)
                I3_k = I3_k + np.sum((fs[i - ja] - fs[i - ja + 1]) * bphi[ja], axis=0)
            if i - 1 >= m + 1:
                ja2 = np.arange(m + 1, i)
                r = i - ja2
                I3_k = I3_k + np.sum((fs[r] - bfs[r + 1]) * phi[ja2] + (bfs[r + 1] - fs[r + 1]) * phi[ja2 - 1], axis=0)
            cfs3 = -bphi[1]
            w_i = 1.0 - bfs[1]
            w_p = bfs[1] - fs[1]
            stiff = (u * w_p) > 0.4 * (1.0 + u * w_i)
            w_i_eff = np.where(stiff, 1.0 - fs[1], w_i)
            w_p_eff = np.where(stiff, 0.0, w_p)
            denom3 = 1.0 + u * w_i_eff

            I1_k = M[i - m] * Delta[m] - M[i - 1] * bD[1]
            if m >= 2:
                ja = np.arange(2, m + 1)
                I1_k -= np.sum((M[i - ja] - M[i - ja + 1]) * bD[ja])
            if i - 1 >= m + 1:
                ja2 = np.arange(m + 1, i)
                I1_k += np.sum(bM[i - ja2 + 1] * (Delta[ja2] - Delta[ja2 - 1]))
            cM1 = bD[1]

        def ev(Dv, nd=False):
            fsi = np.exp(-0.5 * k2 * Dv)
            if i == 1:
                om1 = -np.expm1(-0.5 * k2 * Dv)
                phii = (fsi - 0.5 * u * om1) / (1.0 + 0.5 * u * om1)
                Mi = np.sum(M_c * phii * fsi)
                return Dv - 2.0 * D0 * h_c * (1.0 - 0.125 * (M[0] + Mi) * Dv), 1.0, fsi, phii, Mi
            phii = (fsi * (1.0 - u * cfs3) - u * (I3_k + w_p_eff * phi[i - 1])) / denom3
            Mi = np.sum(M_c * phii * fsi)
            I1t = I1_k + cM1 * Mi + bM[1] * (Dv - Delta[i - 1])
            dD = (3.0 * Dv - 4.0 * Delta[i - 1] + Delta[i - 2]) / (2.0 * h_c) if i >= 2 else (Dv - Delta[i - 1]) / h_c
            ddD = (1.5 / h_c) if i >= 2 else (1.0 / h_c)
            res = dD / (2.0 * D0) + 0.5 * I1t - 1.0
            if nd:
                dfs = -0.5 * k2 * fsi
                dphi = (1.0 - u * cfs3) * dfs / denom3
                dM = np.sum(M_c * (dphi * fsi + phii * dfs))
                dres = ddD / (2.0 * D0) + 0.5 * (cM1 * dM + bM[1])
            else:
                dres = 0.0
            return res, dres, fsi, phii, Mi

        if i == 1:
            Ds = optimize.brentq(lambda x: ev(x)[0], 0.0, 5.0 * D0 * h_c, xtol=1e-15)
        else:
            slope = max((Delta[i - 1] - Delta[i - 2]) / h_c, 0.0) if i >= 2 else 2.0 * D0
            Dc = max(1e-15, Delta[i - 1] + slope * h_c)
            for _ in range(30):
                r, dr, _, _, _ = ev(Dc, True)
                if abs(r) < 1e-13:
                    break
                if dr <= 0.0:
                    Dc = max(Dc * 1.02, Delta[i - 1] * 1.02)
                    continue
                st = np.clip(r / dr, -0.2 * max(Dc, 1e-8), 0.2 * max(Dc, 1e-8))
                Dc = max(1e-15, Dc - st)
                if abs(st) <= 1e-14 * max(1.0, Dc) and abs(r) < 1e-10:
                    break
            Ds = Dc
        _, _, fs[i], phi[i], M[i] = ev(Ds)
        Delta[i] = Ds
        bD[i] = 0.5 * (Delta[i - 1] + Delta[i])
        bM[i] = 0.5 * (M[i - 1] + M[i])
        bfs[i] = 0.5 * (fs[i - 1] + fs[i])
        bphi[i] = np.where(stiff, phi[i], 0.5 * (phi[i - 1] + phi[i])) if m >= 1 else 0.5 * (phi[i - 1] + phi[i])

    k_probe_idx = np.argmin(np.abs(k - 8.4))
    t_out = [0.0]
    D_out = [0.0]
    fsk_out = [1.0]
    fs_full = [fs[0].copy()] if store_full else None
    g_full = [(S_k * phi[0]).copy()] if store_full else None

    for i in range(1, N_block + 1):
        step(i, h)
        t_out.append(i * h)
        D_out.append(Delta[i])
        fsk_out.append(fs[i, k_probe_idx])
        if store_full:
            fs_full.append(fs[i].copy())
            g_full.append((S_k * phi[i]).copy())

    half = N_block // 2
    for _ in range(n_dec):
        Delta[:half + 1] = Delta[::2]
        M[:half + 1] = M[::2]
        fs[:half + 1] = fs[::2]
        phi[:half + 1] = phi[::2]
        bD[1:half + 1] = 0.5 * (bD[1:N_block:2] + bD[2:N_block + 1:2])
        bM[1:half + 1] = 0.5 * (bM[1:N_block:2] + bM[2:N_block + 1:2])
        bfs[1:half + 1] = 0.5 * (bfs[1:N_block:2] + bfs[2:N_block + 1:2])
        bphi[1:half + 1] = 0.5 * (bphi[1:N_block:2] + bphi[2:N_block + 1:2])
        h *= 2.0
        for i in range(half + 1, N_block + 1):
            step(i, h)
            t_out.append(i * h)
            D_out.append(Delta[i])
            fsk_out.append(fs[i, k_probe_idx])
            if store_full:
                fs_full.append(fs[i].copy())
                g_full.append((S_k * phi[i]).copy())

    res = {
        "t": np.array(t_out), "Delta": np.array(D_out), "fsk": np.array(fsk_out),
        "fs_end": fs[N_block].copy(), "phi_end": phi[N_block].copy(), "g_end": (S_k * phi[N_block]).copy(),
        "g_0": S_k.copy(), "g_1": (S_k * phi[1]).copy(),
    }
    if store_full:
        res["fs_all"] = np.array(fs_full)
        res["g_all"] = np.array(g_full)
    return res

# =============================================================================
# Standard 3D microscopic MCT solver (for direct head-to-head comparison)
# =============================================================================
def solve_mct_3d(rho, beta, n_k=240, k_max=160.0, max_iter=3000, tol=1e-11, solve_self=True):
    dk = k_max / n_k
    k = (np.arange(n_k) + 0.5) * dk
    v = gcm_v(k, 3)
    c = -beta * v
    u = beta * rho * v
    S = 1.0 / (1.0 + u)

    ii, jj = np.meshgrid(np.arange(n_k), np.arange(n_k), indexing="ij")
    idx_diff = np.abs(ii - jj).ravel()
    idx_sum = (ii + jj).ravel()
    mask_sum = idx_sum < (n_k - 1)
    idx_sum_sub = idx_sum[mask_sum]

    def bipolar_vec(W):
        wf = W.ravel()
        cd = np.cumsum(np.bincount(idx_diff, weights=wf, minlength=n_k))
        ss = np.bincount(idx_sum_sub, weights=wf[mask_sum], minlength=n_k - 1)
        cl = np.empty(n_k)
        cl[0] = 0.0
        cl[1:] = np.cumsum(ss)
        return cd - cl

    k2 = k**2
    X = (k2[:, None] - k2[None, :]) * (c[:, None] - c[None, :])
    Y = c[:, None] + c[None, :]
    kp = k[:, None] * k[None, :]
    W0 = kp * (X**2)
    W2 = kp * (2.0 * X * Y)
    W4 = kp * (Y**2)
    pref_coll = (rho * S * (dk**2)) / (32.0 * np.pi**2 * (k**5))

    f = np.ones(n_k)
    for _ in range(max_iter):
        Sf = S * f
        P = Sf[:, None] * Sf[None, :]
        M = pref_coll * (bipolar_vec(W0 * P) + k2 * bipolar_vec(W2 * P) + (k2**2) * bipolar_vec(W4 * P))
        f_new = M / (1.0 + M)
        if np.max(np.abs(f_new - f)) < tol:
            f = f_new
            break
        f = f_new

    if not solve_self:
        return k, dk, S, f, None

    d_kp = k2[:, None] - k2[None, :]
    c2_k = (c**2)[:, None]
    Ws0 = kp * (d_kp**2) * c2_k
    Ws2 = kp * (2.0 * d_kp) * c2_k
    Ws4 = kp * c2_k
    pref_self = (rho * (dk**2)) / (16.0 * np.pi**2 * (k**5))
    Sf_col = (S * f)[:, None]

    fs = np.ones(n_k)
    for _ in range(max_iter):
        Ps = Sf_col * fs[None, :]
        Ms = pref_self * (bipolar_vec(Ws0 * Ps) + k2 * bipolar_vec(Ws2 * Ps) + (k2**2) * bipolar_vec(Ws4 * Ps))
        fs_new = Ms / (1.0 + Ms)
        if np.max(np.abs(fs_new - fs)) < tol:
            fs = fs_new
            break
        fs = fs_new
    return k, dk, S, f, fs

def van_hove_3d(k, dk, fs, r_grid):
    kr = r_grid[:, None] * k[None, :]
    return (dk / (2.0 * np.pi**2 * r_grid)) * np.sum(k[None, :] * np.sin(kr) * fs[None, :], axis=1)


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t_global = time.time()
    print("=" * 78)
    print("PC-4640 VERIFICATION SUITE: Superspace HS Self-Consistent Single-Particle FT")
    print("=" * 78, flush=True)

    d = 3
    k, weight = get_k_grid(d, n_k=140, k_max=28.0)
    v_k = gcm_v(k, d)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact ideal-gas limit, short-time sum rules, FDR, single-counting
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Ideal-gas limit, short-time sum rules, equilibrium FDR & single-counting", flush=True)
    # 1a. Exact v -> 0 ideal-gas limit
    out_id = solve_dynamics_fghl(d, 2.0, 1.0, k, weight, np.zeros_like(v_k), D0=1.0, N_block=64, dt0=1e-4, t_max=10.0)
    err_id_D = np.max(np.abs(out_id["Delta"] - 2.0 * out_id["t"]) / np.maximum(2.0 * out_id["t"], 1.0))
    err_id_g = np.max(np.abs(out_id["g_end"] - np.exp(-k**2 * out_id["t"][-1])))
    print(f"  1a. Ideal-gas limit (v=0): max rel err Delta=2D0*t: {err_id_D:.2e}, max err g=e^(-D0 k^2 t): {err_id_g:.2e}")
    assert err_id_D < 1e-12 and err_id_g < 1e-12

    # 1b. Exact weak-coupling self-diffusivity vs Dean-Lefevre (2004, Eq. 47) / DBJ (2014, arXiv:1401.5515 Sec. 4.1)
    rho_wc = 2.0
    wc_diffs = []
    for T_wc in [100.0, 10.0, 2.0, 0.5]:
        beta_wc = 1.0 / T_wc
        out_wc = solve_dynamics_fghl(d, rho_wc, beta_wc, k, weight, v_k, D0=1.0, N_block=64, t_max=1e5)
        D_num = (out_wc["Delta"][-1] - out_wc["Delta"][-2]) / (2.0 * (out_wc["t"][-1] - out_wc["t"][-2]))
        u = beta_wc * rho_wc * v_k
        dl_corr = (rho_wc / (2.0 * d * T_wc**2)) * np.sum(weight * v_k**2 / ((1.0 + u) * (1.0 + 0.5 * u)))
        D_dl = 1.0 - dl_corr
        diff_wc = abs(D_num - D_dl)
        wc_diffs.append(diff_wc)
        print(f"  1b. Weak coupling T={T_wc:6.2f}: D_eff(dyn)={D_num:.10f}, D_DL(1-loop)={D_dl:.10f}, |diff|={diff_wc:.2e}")
    assert wc_diffs[0] < 1e-8 and wc_diffs[1] < 1e-5

    # 1c. Exact short-time sum rules & direct equilibrium FDR check (independent response Dyson solve)
    beta_fdr = 1.0 / 0.2
    rho_fdr = 2.0
    out_fdr = solve_dynamics_fghl(d, rho_fdr, beta_fdr, k, weight, v_k, D0=1.0, N_block=64, dt0=1e-5, t_max=20.0, store_full=True)
    # Short-time sum rules at step 1 (dt0 = 1e-5)
    t1 = out_fdr["t"][1]
    dD0 = out_fdr["Delta"][1] / t1
    dg0 = (out_fdr["g_all"][1] - out_fdr["g_all"][0]) / t1
    err_dD0 = abs(dD0 - 2.0) / 2.0
    # Check at moderate k where k^2 * dt0 << 1
    mask_k = (k > 0.5) & (k < 6.0)
    err_dg0 = np.max(np.abs(dg0[mask_k] + k[mask_k]**2) / (k[mask_k]**2))
    print(f"  1c. Short-time sum rules (T=0.2, dt0=1e-5): dDelta/dt(0+)={dD0:.6f} (exact 2.0, rel={err_dD0:.2e}), max rel err dg/dt(k,0+)=-D0*k^2: {err_dg0:.2e}")
    assert err_dD0 < 5e-3 and err_dg0 < 5e-3

    # Independent FDR check in Laplace/frequency domain:
    # From exact FDT R_X(t) = -beta dC_X/dt, R_Gs(t) = -beta dG_s/dt, the response Dyson equation
    #   R_G(z) = R_Gs(z) / (1 + v(k) R_Gs(z))
    # must equal beta * (G(0) - z G_hat(z)) IDENTICALLY for every (k, z)!
    u_fdr = beta_fdr * rho_fdr * v_k
    t_fdr = out_fdr["t"]
    fs_fdr = out_fdr["fs_all"]
    g_fdr = out_fdr["g_all"]
    dt_f = np.diff(t_fdr)
    max_fdr_err = 0.0
    for z_test in [10.0, 5.0, 2.0]:
        e0 = np.exp(-z_test * t_fdr[:-1])[:, None]
        e1 = np.exp(-z_test * t_fdr[1:])[:, None]
        zt = (z_test * dt_f)[:, None]
        # Exact piecewise-linear Laplace transform L_z[X] = z int_0^T e^{-zt} X(t) dt
        fac = np.where(zt > 1e-6, (e0 - e1) / zt, e0 * (1.0 - 0.5 * zt))
        Lz_fs = np.sum((fs_fdr[:-1] * e0 - fs_fdr[1:] * e1) + (fs_fdr[1:] - fs_fdr[:-1]) * fac, axis=0)
        Lz_g = np.sum((g_fdr[:-1] * e0 - g_fdr[1:] * e1) + (g_fdr[1:] - g_fdr[:-1]) * fac, axis=0)
        # FDT response from self: R_Gs_hat(z) = beta * rho * (1 - Lz_fs)
        R_Gs_hat = beta_fdr * rho_fdr * (1.0 - Lz_fs)
        # Independent response Dyson equation: R_G_hat = R_Gs_hat / (1 + v_k * R_Gs_hat)
        R_G_dyson = R_Gs_hat / (1.0 + v_k * R_Gs_hat)
        # FDT prediction from collective correlator G(k,t) = rho * g(k,t): R_G_fdt = beta * rho * (S(k) - Lz_g)
        R_G_fdt = beta_fdr * rho_fdr * (1.0 / (1.0 + u_fdr) - Lz_g)
        err_z = np.max(np.abs(R_G_dyson - R_G_fdt) / np.maximum(np.abs(R_G_fdt), 1e-6))
        max_fdr_err = max(max_fdr_err, err_z)
    print(f"  1d. Independent response-Dyson vs FDT check (z=2, 5, 10): max relative discrepancy = {max_fdr_err:.2e}")
    assert max_fdr_err < 5e-4

    # -------------------------------------------------------------------------
    # CHECK 2: 3D GCM phase diagram & exact dynamic arrest == static replica overlap
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] 3D GCM phase diagram & exact dynamical plateau == static m->1 replica overlap", flush=True)
    print(f"  {'rho':>5} {'T_d':>13} {'A_c':>11} {'r_cage':>8} {'lambda':>9} {'a':>8} {'b':>8} {'gamma':>8} {'sig2_slow':>9} {'|ld-lr|':>9}")
    lb_p, la_p = None, None
    td_table = {}
    for rho_val in [0.01, 0.02, 0.1, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0]:
        c_out = find_critical_gcm(3, rho_val, lb_p, la_p)
        lb_p, la_p = c_out["lb"], c_out["la"]
        td_table[rho_val] = c_out
        r_cage = np.sqrt(6.0 * c_out["A_c"])
        ldiff = abs(c_out["lam_dyn"] - c_out["lam_rep"])
        print(f"  {rho_val:5.2f} {c_out['T_d']:13.6e} {c_out['A_c']:11.5e} {r_cage:8.5f} {c_out['lam_dyn']:9.6f} "
              f"{c_out['a']:8.5f} {c_out['b']:8.5f} {c_out['gamma']:8.5f} {c_out['sig2_slow']:9.3f} {ldiff:9.2e}")
        assert ldiff < 1e-14
        assert c_out["sig2_tot"] < 1.0 / c_out["T_d"]
    # Verify reentrant glass dome (T_d peaks near rho~0.02 and melts at both low and high rho)
    assert td_table[0.02]["T_d"] > td_table[0.01]["T_d"] and td_table[0.02]["T_d"] > td_table[5.0]["T_d"] * 1e7

    # Check exact dynamical plateau == static replica overlap for 3D GCM at rho = 2.0
    rho = 2.0
    T_d, A_c, lam, w1, w2, a_th, b_th, g_th = find_critical_on_grid(3, rho, k, weight, v_k)
    for frac in [0.95, 0.80, 0.50]:
        beta_v = 1.0 / (frac * T_d)
        rep, _ = solve_static_replica_grid(3, rho, beta_v, k, weight, v_k)
        dyn = solve_dynamics_fghl(3, rho, beta_v, k, weight, v_k, D0=1.0, N_block=64, t_max=1e12)
        rel_D = abs(dyn["Delta"][-1] - rep["Delta_inf"]) / rep["Delta_inf"]
        max_dfs = np.max(np.abs(dyn["fs_end"] - rep["fs"]))
        max_dg = np.max(np.abs(dyn["g_end"] - rep["g"]))
        # Also verify low-k collective-vs-self decoupling at k ~ 2.0
        ik2 = np.argmin(np.abs(k - 2.0))
        print(f"  Arrest match T/T_d={frac:.2f}: Delta_dyn={dyn['Delta'][-1]:.10e} vs 2A_rep={rep['Delta_inf']:.10e} "
              f"(rel={rel_D:.2e}), max|df_s|={max_dfs:.2e}, max|dg|={max_dg:.2e}, f(k=2)={dyn['phi_end'][ik2]:.2e} << f_s(k=2)={dyn['fs_end'][ik2]:.4f}")
        assert rel_D < 1e-10 and max_dfs < 1e-10 and max_dg < 1e-10
        assert dyn["phi_end"][ik2] < 1e-3 and dyn["fs_end"][ik2] > 0.98

    # -------------------------------------------------------------------------
    # CHECK 3: Exact dynamic = static critical exponent parameter lambda
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Exact dynamic == static critical exponent parameter lambda (a, b, gamma)", flush=True)
    # 3a. Independent m x m static replica matrix 3rd derivative check (m = 6, 7, 8)
    beta_c = 1.0 / T_d
    u_c = beta_c * rho * v_k
    fs_c = np.exp(-A_c * k**2)
    Dk_c = 1.0 + u_c * (-np.expm1(-A_c * k**2))

    def make_replicon_pair(m):
        rng_m = np.random.default_rng(100 + m)
        mats = []
        for _ in range(2):
            X = rng_m.standard_normal((m, m))
            X = 0.5 * (X + X.T)
            np.fill_diagonal(X, 0.0)
            for _ in range(80):
                r = X.sum(axis=1)
                s = r.sum()
                X -= (r[:, None] + r[None, :]) / (m - 2.0) - s / ((m - 1.0) * (m - 2.0))
                np.fill_diagonal(X, 0.0)
            mats.append(X / np.linalg.norm(X))
        return mats[0], mats[1]

    def beta_f_rep_mat(m, E, eps_v):
        J = np.ones((m, m))
        I = np.eye(m)
        _, ldC = np.linalg.slogdet(A_c * I - eps_v * E)
        A_mat = A_c * (J - I) + eps_v * E
        M_mat = I[None, :, :] + u_c[:, None, None] * np.exp(-k[:, None, None]**2 * A_mat[None, :, :])
        _, ldM = np.linalg.slogdet(M_mat)
        return -0.5 * d * ldC + (0.5 / rho) * np.sum(weight * ldM)

    def d3_fd(func, h=5e-5):
        return (-func(3*h) + 8*func(2*h) - 13*func(h) + 13*func(-h) - 8*func(-2*h) + func(-3*h)) / (8.0 * h**3)

    for m in [6, 7, 8]:
        E1, E2 = make_replicon_pair(m)
        I1_1, I2_1 = np.trace(E1 @ E1 @ E1), np.sum(E1**3)
        I1_2, I2_2 = np.trace(E2 @ E2 @ E2), np.sum(E2**3)
        sol_w = np.linalg.solve(
            [[I1_1, I2_1], [I1_2, I2_2]],
            [d3_fd(lambda e: beta_f_rep_mat(m, E1, e)), d3_fd(lambda e: beta_f_rep_mat(m, E2, e))]
        )
        g_m = fs_c / (Dk_c * (Dk_c + m * u_c * fs_c))
        w2_m_ex = 0.5 * rho * np.sum(weight * (k**6) * ((beta_c * v_k)**2) * fs_c * (g_m + 3.0 * fs_c / (Dk_c**2)))
        rel_w1 = abs(sol_w[0] - w1) / abs(w1)
        rel_w2 = abs(sol_w[1] - w2_m_ex) / abs(w2_m_ex)
        print(f"  3a. Replica matrix m={m}: w1 rel_err={rel_w1:.2e}, w2(m) rel_err={rel_w2:.2e}")
        assert rel_w1 < 1e-4 and rel_w2 < 1e-4

    # 3b. Real-time critical decay at T = T_d: 2*A_c - Delta(t) ~ c * t^(-a)
    out_crit = solve_dynamics_fghl(3, rho, 1.0 / T_d, k, weight, v_k, D0=1.0, N_block=128, t_max=1e11)
    t_c, D_c = out_crit["t"], out_crit["Delta"]
    diff_c = 2.0 * A_c - D_c
    i1 = np.argmin(np.abs(t_c - 1e8))
    i2 = np.argmin(np.abs(t_c - 1e10))
    a_meas = -np.log(diff_c[i2] / diff_c[i1]) / np.log(t_c[i2] / t_c[i1])
    lam_meas = special.gamma(1.0 - a_meas)**2 / special.gamma(1.0 - 2.0 * a_meas)
    print(f"  3b. Real-time T=T_d decay (1e8->1e10): a_meas={a_meas:.6f} (exact {a_th:.6f}), lam_meas={lam_meas:.6f} (exact {lam:.6f})")
    assert abs(a_meas - a_th) < 5e-4 and abs(lam_meas - lam) < 1e-3

    # 3c. Real-time alpha-relaxation & diffusivity divergence tau_alpha ~ eps^(-gamma), D_eff ~ eps^(+gamma)
    eps_list = [1e-2, 1e-3, 1e-4, 3e-5, 1e-5]
    taus, Deffs = [], []
    for eps_v in eps_list:
        out_l = solve_dynamics_fghl(3, rho, 1.0 / (T_d * (1.0 + eps_v)), k, weight, v_k, D0=1.0, N_block=128, t_max=1e16)
        fsk = out_l["fsk"]
        ic = np.where(fsk < np.exp(-1.0))[0][0]
        tl, D_l = out_l["t"], out_l["Delta"]
        tau_a = np.exp(np.log(tl[ic - 1]) + (np.log(tl[ic]) - np.log(tl[ic - 1])) * (np.exp(-1.0) - fsk[ic - 1]) / (fsk[ic] - fsk[ic - 1]))
        Deff = (D_l[-1] - D_l[-2]) / (2.0 * (tl[-1] - tl[-2]))
        taus.append(tau_a)
        Deffs.append(Deff)
    g_tau = -np.log(taus[-1] / taus[-2]) / np.log(eps_list[-1] / eps_list[-2])
    g_D = np.log(Deffs[-1] / Deffs[-2]) / np.log(eps_list[-1] / eps_list[-2])
    print(f"  3c. Critical divergence (eps=3e-5->1e-5): gamma(tau)={g_tau:.5f}, gamma(D_eff)={g_D:.5f} (exact {g_th:.5f})")
    assert abs(g_tau - g_th) < 1e-3 and abs(g_D - g_th) < 1e-3

    # -------------------------------------------------------------------------
    # CHECK 4: Head-to-head comparison vs standard 3D MCT & ad hoc Gaussian-Vineyard
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Head-to-head comparison on 3D GCM (rho=2.0) with identical RPA S(k)", flush=True)
    # 4a. Sanity-check vectorized 3D bipolar sum against explicit brute-force triple loop on n_k=24
    nt = 24
    rng_b = np.random.default_rng(42)
    W_test = rng_b.standard_normal((nt, nt))
    ii_t, jj_t = np.meshgrid(np.arange(nt), np.arange(nt), indexing="ij")
    id_t = np.abs(ii_t - jj_t).ravel()
    is_t = (ii_t + jj_t).ravel()
    ms_t = is_t < (nt - 1)
    cd_t = np.cumsum(np.bincount(id_t, weights=W_test.ravel(), minlength=nt))
    cl_t = np.concatenate([[0.0], np.cumsum(np.bincount(is_t[ms_t], weights=W_test.ravel()[ms_t], minlength=nt - 1))])
    fast_res = cd_t - cl_t
    brute_res = np.array([
        sum(W_test[p, q] for p in range(nt) for q in range(nt) if abs(p - q) <= m <= p + q)
        for m in range(nt)
    ])
    assert np.max(np.abs(fast_res - brute_res)) < 1e-13

    # 4b. Find T_c of standard 3D MCT on RPA S(k) (n_k=200, k_max=120)
    def is_mct_glass(log_beta):
        _, _, _, f_m, _ = solve_mct_3d(2.0, np.exp(log_beta), n_k=200, k_max=120.0, max_iter=1500, tol=1e-8, solve_self=False)
        return np.max(f_m) > 1e-3
    lo_m, hi_m = 20.0, 25.0
    for _ in range(22):
        mid = 0.5 * (lo_m + hi_m)
        if is_mct_glass(mid):
            hi_m = mid
        else:
            lo_m = mid
    Tc_mct = np.exp(-hi_m)
    # Converged raw van Hove check at T = 0.90 * Tc_mct with k_max=160, n_k=320 (fs(k_max) < 1e-9 -> zero Gibbs ringing)
    km, dkm, Sm, fm, fsm = solve_mct_3d(2.0, 1.0 / (0.90 * Tc_mct), n_k=320, k_max=160.0, max_iter=3000, tol=1e-11, solve_self=True)
    r_grid = np.linspace(0.005, 0.25, 400)
    Gs_mct = van_hove_3d(km, dkm, fsm, r_grid)
    neg_ratio = np.min(Gs_mct) / np.max(Gs_mct)
    r_neg = r_grid[np.argmin(Gs_mct)]
    # 4c. Ad hoc Gaussian-Vineyard MCT (Ikeda-Miyazaki 2010, arXiv:1003.5472 Eq. (6)) on identical RPA S(k)
    def max_F_vg(log_beta):
        bt = np.exp(log_beta)
        u_vg = bt * 2.0 * v_k
        cf = (2.0 / 3.0) * weight * (k**2) * ((bt * v_k)**2) / (1.0 + u_vg)
        res = optimize.minimize_scalar(lambda la: -np.exp(la) * np.sum(cf * np.exp(-2.0 * np.exp(la) * k**2)),
                                       bounds=(-12.0, 2.0), method="bounded")
        return -res.fun, np.exp(res.x)
    lb_vg = optimize.brentq(lambda x: max_F_vg(x)[0] - 1.0, 0.0, 10.0, xtol=1e-12)
    Tc_vg = np.exp(-lb_vg)
    print(f"  Published MD (1105.5776):       T_c = 2.68e-06, r_cage ~ 0.14")
    print(f"  Gamma_SC-1p^Gauss (ours, RPA):  T_d = {T_d:.4e}, r_cage = {np.sqrt(6*A_c):.4f}, G_s(r,t) > 0 strictly")
    print(f"  Standard MCT (identical RPA):   T_c = {Tc_mct:.4e}, fs(k_max)={fsm[-1]:.2e}, NEGATIVE tail min(G_s)/max(G_s) = {neg_ratio:+.4f} at r={r_neg:.4f}")
    print(f"  Ad-hoc Gauss-Vineyard (RPA):    T_c = {Tc_vg:.4e} (misses high-density reentrant drop)")
    assert fsm[-1] < 1e-8 and neg_ratio < -0.02
    assert 0.5e-6 < T_d < 3.0e-6 and Tc_mct < 1e-9 and Tc_vg > 1e-2

    # -------------------------------------------------------------------------
    # CHECK 5: Dimensional scaling d = 2 .. 100 (GCM at fixed rho = 2.0)
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Dimensional scaling of Gamma_SC-1p^Gauss (GCM, rho=2.0, d=2..100)", flush=True)
    lb_d, la_d = None, None
    sig2_by_d = {}
    for d_val in [2, 3, 5, 10, 20, 40, 60, 100]:
        out_d = find_critical_gcm(d_val, 2.0, lb_d, la_d)
        lb_d, la_d = out_d["lb"], out_d["la"]
        sig2_by_d[d_val] = out_d["sig2_slow"]
        print(f"  d={d_val:3d}: T_d={out_d['T_d']:.5e}, A_c={out_d['A_c']:.5e}, d*A_c={d_val*out_d['A_c']:.5f}, "
              f"lam={out_d['lam_dyn']:.6f}, sig2_slow={out_d['sig2_slow']:.2f}")
        assert 0.5 < out_d["lam_dyn"] < 0.7 and out_d["A_c"] > 0.0
    assert sig2_by_d[100] > 4.0 * sig2_by_d[10]

    # -------------------------------------------------------------------------
    # CHECK 6: Finite-d dynamical rounding & transient plateau in full Gamma_SC-1p
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Finite-d rounding & transient plateau in full non-Gaussian Gamma_SC-1p", flush=True)
    # 6a. Exact 1D Bloch-Floquet Smoluchowski solution (rho=0.05, T=0.03912 = 0.98 T_d)
    rho1, T1 = 0.05, 0.03912
    beta1 = 1.0 / T1
    k1, w1_grid = get_k_grid(1, 200, 28.0)
    v1 = gcm_v(k1, 1)
    rep1, _ = solve_static_replica_grid(1, rho1, beta1, k1, w1_grid, v1)
    A_rep1 = rep1["A"]
    sig2_1 = rep1["sig2_slow"]

    L = 32.0
    N_grid = 256
    dx = L / N_grid
    k_fft = 2.0 * np.pi * np.fft.rfftfreq(N_grid, d=dx)
    v_fft = gcm_v(k_fft, 1)
    u_fft = beta1 * rho1 * v_fft
    fs_fft = np.exp(-A_rep1 * k_fft**2)
    g_fft = fs_fft / ((1.0 + u_fft) * (1.0 + u_fft * (-np.expm1(-A_rep1 * k_fft**2))))
    P_k = rho1 * ((beta1 * v_fft)**2) * g_fft

    k_probes = np.array([(2.0 * np.pi / L) * (m + 0.5) for m in [6, 10, 15]])  # 1.28, 2.06, 3.04
    fs_rep_p = np.exp(-A_rep1 * k_probes**2)
    u_p = beta1 * rho1 * gcm_v(k_probes, 1)
    f_rep_p = fs_rep_p / (1.0 + u_p * (1.0 - fs_rep_p))

    t_grid = np.logspace(-3, 7, 61)
    n_samples = 25
    rng1 = np.random.default_rng(777)
    Fs_avg = np.zeros((len(t_grid), len(k_probes)))
    idx_ar = np.arange(N_grid)
    bloch_err = None

    for s in range(n_samples):
        c_rfft = np.zeros(len(k_fft), dtype=complex)
        std_mid = np.sqrt(0.5 * P_k[1:-1] / L) * N_grid
        c_rfft[1:-1] = rng1.normal(0.0, std_mid) + 1j * rng1.normal(0.0, std_mid)
        c_rfft[-1] = rng1.normal(0.0, np.sqrt(P_k[-1] / L) * N_grid)
        bU = np.fft.irfft(c_rfft, n=N_grid)
        bU -= np.mean(bU)

        D_lj = 1.0 / (np.mean(np.exp(0.5 * (bU + np.roll(bU, -1)))) * np.mean(np.exp(-bU)))
        w_r = np.exp(0.5 * (bU - np.roll(bU, -1)))
        w_l = np.exp(0.5 * (bU - np.roll(bU, 1)))
        diag = (w_r + w_l) / (dx**2)
        psi0 = np.exp(-0.5 * bU)
        psi0 /= np.linalg.norm(psi0)

        if s == 0:
            k_tiny = 1e-3
            H_t = np.diag(diag).astype(complex)
            H_t[idx_ar, (idx_ar + 1) % N_grid] = -np.exp(1j * k_tiny * dx) / (dx**2)
            H_t[idx_ar, (idx_ar - 1) % N_grid] = -np.exp(-1j * k_tiny * dx) / (dx**2)
            D_bl = linalg.eigvalsh(H_t)[0] / (k_tiny**2)
            bloch_err = abs(D_bl - D_lj) / D_lj

        for j, kp in enumerate(k_probes):
            Hk = np.diag(diag).astype(complex)
            ph = np.exp(1j * kp * dx)
            Hk[idx_ar, (idx_ar + 1) % N_grid] = -ph / (dx**2)
            Hk[idx_ar, (idx_ar - 1) % N_grid] = -np.conj(ph) / (dx**2)
            ev, evec = linalg.eigh(Hk)
            ev = np.maximum(ev, 0.0)
            ov2 = np.abs(evec.conj().T @ psi0)**2
            Fs_avg[:, j] += (np.exp(-t_grid[:, None] * ev[None, :]) @ ov2) / n_samples

    # Compute Laplace-space collective transient plateau via exact Eq. (III)
    t_full = np.concatenate([[0.0], t_grid])
    Fs_full = np.vstack([np.ones((1, len(k_probes))), Fs_avg])
    dt_seg = np.diff(t_full)
    def eval_Lz_phi(z_v):
        e0 = np.exp(-z_v * t_full[:-1])[:, None]
        e1 = np.exp(-z_v * t_full[1:])[:, None]
        zt = (z_v * dt_seg)[:, None]
        fac = np.where(zt > 1e-6, (e0 - e1) / zt, e0 * (1.0 - 0.5 * zt))
        fs_z = np.sum((Fs_full[:-1] * e0 - Fs_full[1:] * e1) + (Fs_full[1:] - Fs_full[:-1]) * fac, axis=0)
        phi_z = fs_z / (1.0 + u_p * (1.0 - fs_z))
        return fs_z, phi_z

    fs_plat_z, phi_plat_z = eval_Lz_phi(0.1)
    fs_late_z, phi_late_z = eval_Lz_phi(1e-7)
    it_p = np.argmin(np.abs(t_grid - 10.0))
    print(f"  6a. 1D Exact Bloch-Floquet (rho=0.05, T=0.98*T_d, sig2_slow={sig2_1:.3f}):")
    print(f"      Bloch eigenvalue vs exact Lifson-Jackson D_LJ rel_err = {bloch_err:.2e}")
    print(f"      Transient plateau at t=10 (k=3.04): F_s^NG={Fs_avg[it_p, 2]:.4f} (rep={fs_rep_p[2]:.4f}), decays to {Fs_avg[-1, 2]:.4f} at t=1e7")
    print(f"      Collective Eq.(III) Laplace (k=3.04): phi(z=0.1)={phi_plat_z[2]:.4f} (rep={f_rep_p[2]:.4f}) -> phi(z=1e-7)={phi_late_z[2]:.4f}")
    assert bloch_err < 1e-2
    assert abs(Fs_avg[it_p, 2] - fs_rep_p[2]) < 0.05 and Fs_avg[-1, 2] < 0.03
    assert abs(phi_plat_z[2] - f_rep_p[2]) < 0.05 and phi_late_z[2] < 0.03

    # 6b. Direct 3D Palm-measure Brownian dynamics in self-consistent 3D U_slow(r) (rho=0.01, T=0.98 T_d)
    rho3, T3 = 0.01, 0.01597
    beta3 = 1.0 / T3
    rep3, _ = solve_static_replica_grid(3, rho3, beta3, k, weight, v_k)
    A_rep3 = rep3["A"]
    sig2_3 = rep3["sig2_slow"]

    M_feat = 96
    n_traj = 300
    rng3 = np.random.default_rng(2026)
    pdf_rad = rho3 * weight * ((beta3 * v_k)**2) * rep3["g"]
    pdf_rad /= np.sum(pdf_rad)
    cdf_rad = np.cumsum(pdf_rad)
    k_mags = np.interp(rng3.random((n_traj, M_feat)), cdf_rad, k)
    dirs = rng3.standard_normal((n_traj, M_feat, 3))
    dirs /= np.linalg.norm(dirs, axis=-1, keepdims=True)
    kx = np.ascontiguousarray(k_mags * dirs[:, :, 0])
    ky = np.ascontiguousarray(k_mags * dirs[:, :, 1])
    kz = np.ascontiguousarray(k_mags * dirs[:, :, 2])

    v_m = sig2_3 / M_feat
    std_m = np.sqrt(v_m)
    a_c = np.ascontiguousarray(rng3.normal(-v_m, std_m, size=(n_traj, M_feat)))
    b_c = np.ascontiguousarray(rng3.normal(0.0, std_m, size=(n_traj, M_feat)))

    def force_3d(px, py, pz):
        kr = kx * px[:, None] + ky * py[:, None] + kz * pz[:, None]
        c_v = np.cos(kr)
        s_v = np.sin(kr)
        w_v = a_c * s_v - b_c * c_v
        return np.sum(w_v * kx, axis=1), np.sum(w_v * ky, axis=1), np.sum(w_v * kz, axis=1)

    def bU_3d(px, py, pz):
        kr = kx * px[:, None] + ky * py[:, None] + kz * pz[:, None]
        return np.sum(a_c * np.cos(kr) + b_c * np.sin(kr), axis=1)

    px = np.zeros(n_traj)
    py = np.zeros(n_traj)
    pz = np.zeros(n_traj)
    bU_init = np.mean(bU_3d(px, py, pz))

    dt3 = 0.005
    n_steps3 = 8000  # t_max = 40.0
    s2dt = np.sqrt(2.0 * dt3)
    k3_p = np.array([2.0, 3.0, 4.0])
    fs3_rep = np.exp(-A_rep3 * k3_p**2)
    step_plat = int(round(0.4 / dt3))  # t = 0.40 (cage plateau window)
    msd_plat = None
    fs_plat = None
    msd_mid = None
    step_mid = int(round(10.0 / dt3))

    for st in range(1, n_steps3 + 1):
        fx1, fy1, fz1 = force_3d(px, py, pz)
        nx = s2dt * rng3.standard_normal(n_traj)
        ny = s2dt * rng3.standard_normal(n_traj)
        nz = s2dt * rng3.standard_normal(n_traj)
        fx2, fy2, fz2 = force_3d(px + fx1 * dt3 + nx, py + fy1 * dt3 + ny, pz + fz1 * dt3 + nz)
        px += 0.5 * (fx1 + fx2) * dt3 + nx
        py += 0.5 * (fy1 + fy2) * dt3 + ny
        pz += 0.5 * (fz1 + fz2) * dt3 + nz
        if st == step_plat:
            r2 = px*px + py*py + pz*pz
            msd_plat = np.mean(r2) / 3.0
            rn = np.sqrt(r2)
            krp = rn[:, None] * k3_p[None, :]
            fs_plat = np.mean(np.where(krp > 1e-8, np.sin(krp) / krp, 1.0 - krp**2 / 6.0), axis=0)
        elif st == step_mid:
            msd_mid = np.mean(px*px + py*py + pz*pz) / 3.0

    r2_end = px*px + py*py + pz*pz
    msd_end = np.mean(r2_end) / 3.0
    a2_end = 3.0 * np.mean(r2_end**2) / (5.0 * (np.mean(r2_end)**2)) - 1.0
    bU_end = np.mean(bU_3d(px, py, pz))
    Deff_3d = (msd_end - msd_mid) / (2.0 * (n_steps3 - step_mid) * dt3)
    kv_bound = np.exp(-sig2_3)
    print(f"  6b. 3D Palm-measure Brownian dynamics (rho=0.01, T=0.98*T_d, sig2_slow={sig2_3:.3f}):")
    print(f"      Stationarity: <bU(0)>={bU_init:.2f}, <bU(40)>={bU_end:.2f} (exact {-sig2_3:.2f})")
    print(f"      Transient plateau (t=0.40): MSD/3={msd_plat:.4f} (2*A_rep={2*A_rep3:.4f}), "
          f"Fs(k=3)={fs_plat[1]:.4f} (rep={fs3_rep[1]:.4f}), Fs(k=4)={fs_plat[2]:.4f} (rep={fs3_rep[2]:.4f})")
    print(f"      Hopping escape (t=40.0): MSD/3={msd_end:.4f} ({msd_end/(2*A_rep3):.1f}x cage), "
          f"alpha_2={a2_end:.2f}, D_eff/D0={Deff_3d:.3e} >> KV bound {kv_bound:.3e}")
    assert abs(bU_init + sig2_3) < 1.0 and abs(bU_end + sig2_3) < 1.0
    assert abs(msd_plat - 2.0 * A_rep3) / (2.0 * A_rep3) < 0.25
    assert abs(fs_plat[1] - fs3_rep[1]) < 0.06
    assert msd_end > 2.5 * (2.0 * A_rep3) and a2_end > 1.0 and Deff_3d > kv_bound

    elapsed = time.time() - t_global
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s!")
    print("=" * 78)

if __name__ == "__main__":
    main()
