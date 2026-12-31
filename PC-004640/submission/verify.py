#!/usr/bin/env python3
"""
Verification suite for PC-004640 (PC-4640, Revision Round 2):
  Superspace Hubbard-Stratonovich Self-Consistent Single-Particle Variational Field Theory
  (Gamma_SC-1p[Delta] and its Gaussian-trajectory closure Gamma_SC-1p^Gauss[Delta, C_X])
  for finite-dimensional overdamped Brownian liquids with smooth positive-definite bare
  interactions (Gaussian Core Model, v(r) = eps * exp(-(r/sigma)^2)).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: ~150-240 seconds (well under 5 minutes).
Exit code: 0 if all assertions pass.
"""
import os
# Prevent thread-pool contention on high-core hosts for small NumPy arrays
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import optimize, special, linalg
from scipy.fft import dst

_GL_CACHE = {}


def get_gl(n):
    if n not in _GL_CACHE:
        _GL_CACHE[n] = np.polynomial.legendre.leggauss(n)
    return _GL_CACHE[n]


def get_k_grid(d, n_k=140, k_max=28.0, k_min=0.0):
    """Gauss-Legendre radial grid on [k_min, k_max] with d-dim spherical Fourier weight S_{d-1}/(2pi)^d k^{d-1} dk."""
    x, w = get_gl(n_k)
    k = 0.5 * (k_max - k_min) * x + 0.5 * (k_max + k_min)
    wk = 0.5 * (k_max - k_min) * w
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
    k_tot = (rho / d) * np.sum(weight * (k**2) * ((beta * v_k)**2) * inv_1pu)
    m4 = (rho / (d * (d + 2.0))) * np.sum(weight * (k**4) * ((beta * v_k)**2) * g_rep)
    return {
        "A": A_rep, "Delta_inf": 2.0 * A_rep, "fs": fs, "f": f_rep, "g": g_rep,
        "sig2_slow": sig2_slow, "sig2_tot": sig2_tot, "k_curv": k_curv, "k_tot": k_tot,
        "m4": m4, "F_max": F_max,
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
# 3D HNC integral equation (Ng-splitting + Anderson/DIIS) & 3D MCT solvers
# =============================================================================
def solve_hnc_gcm_ng(rho, T, N=4096, dr=0.01, tol=1e-11, max_iter=300, m_hist=10, beta_mix=0.25, gs_init=None):
    """
    Solve 3D HNC integral equation for GCM v(r) = exp(-r^2) via DST-I and Ng splitting:
      c_s(r) = c(r) + beta*v(r),  gamma_s(r) = gamma(r) - beta*v(r),  g(r) = exp(gamma_s(r)).
    """
    beta = 1.0 / T
    r = np.arange(1, N + 1) * dr
    dk_h = np.pi / ((N + 1) * dr)
    kh = np.arange(1, N + 1) * dk_h
    vk = (np.pi**1.5) * np.exp(-0.25 * kh**2)
    bvk = beta * vk

    def r_to_k(fr):
        return (2.0 * np.pi * dr / kh) * dst(r * fr, type=1)

    def k_to_r(fk):
        return (dk_h / (4.0 * np.pi**2 * r)) * dst(kh * fk, type=1)

    def hnc_map(gs):
        gr = np.exp(np.clip(gs, -500.0, 50.0))
        cs_k = r_to_k(gr - 1.0 - gs)
        ck = cs_k - bvk
        denom = 1.0 - rho * ck
        if np.any(denom <= 1e-12):
            return None
        return k_to_r(ck / denom - cs_k)

    gs = k_to_r(-bvk / (1.0 + rho * bvk)) if gs_init is None else gs_init.copy()
    G_hist, F_hist = [], []
    for _ in range(max_iter):
        g_out = hnc_map(gs)
        if g_out is None:
            gs = 0.5 * (gs + G_hist[-1]) if G_hist else 0.5 * gs
            G_hist.clear()
            F_hist.clear()
            continue
        f_res = g_out - gs
        if np.max(np.abs(f_res)) < tol:
            gs = g_out
            break
        G_hist.append(g_out.copy())
        F_hist.append(f_res.copy())
        if len(G_hist) > m_hist:
            G_hist.pop(0)
            F_hist.pop(0)
        m = len(G_hist)
        if m == 1:
            gs = gs + beta_mix * f_res
        else:
            F_mat = np.column_stack(F_hist)
            dF = F_mat[:, 1:] - F_mat[:, :-1]
            alpha, _, _, _ = np.linalg.lstsq(dF, F_mat[:, -1], rcond=1e-12)
            w = np.empty(m)
            w[0] = alpha[0]
            for j in range(1, m - 1):
                w[j] = alpha[j] - alpha[j - 1]
            w[-1] = 1.0 - alpha[-1]
            gs_cand = sum(w[j] * G_hist[j] for j in range(m)) - (1.0 - beta_mix) * sum(w[j] * F_hist[j] for j in range(m))
            if hnc_map(gs_cand) is not None:
                gs = gs_cand
            else:
                gs = gs + 0.1 * f_res
                G_hist.clear()
                F_hist.clear()

    gr = np.exp(np.clip(gs, -500.0, 50.0))
    cr_raw = gr - 1.0 - gs - beta * np.exp(-r**2)
    ck = r_to_k(gr - 1.0 - gs) - bvk
    hk = ck / (1.0 - rho * ck)
    Sk = 1.0 + rho * hk
    hr_oz = k_to_r(hk)
    oz_err = float(np.max(np.abs((gr - 1.0) - hr_oz)))
    mask_g = gr > 1e-12
    hnc_err = float(np.max(np.abs(np.log(gr[mask_g]) + beta * np.exp(-r[mask_g]**2) - (hr_oz[mask_g] - cr_raw[mask_g]))))
    return r, kh, gr, Sk, ck, gs, oz_err, hnc_err


def solve_mct_3d_exact_pos(rho, kh, Sh, n_k=200, dk=0.20, max_iter=2000, tol=1e-9, solve_self=False):
    """
    Cancellation-free strictly non-negative 3D MCT bipolar solver for arbitrary S(k).
    Avoids catastrophic float64 cancellation when |c(q)| >> 1 at small q (e.g. GCM HNC S(k)).
    """
    km = (np.arange(n_k) + 0.5) * dk
    Sm = np.interp(km, kh, Sh)
    cm = (1.0 - 1.0 / Sm) / rho
    k2 = km**2
    pref = (rho * Sm * dk**2) / (32.0 * np.pi**2 * km**5)
    K = np.zeros((n_k, n_k, n_k))
    kp = km[:, None] * km[None, :]
    dq2 = k2[:, None] - k2[None, :]
    ii = np.arange(n_k)[:, None]
    jj = np.arange(n_k)[None, :]
    adiff = np.abs(ii - jj)
    asum = ii + jj
    for ik in range(n_k):
        m_ik = (adiff <= ik) & (ik <= asum)
        V = (k2[ik] + dq2) * cm[:, None] + (k2[ik] - dq2) * cm[None, :]
        K[ik] = np.where(m_ik, pref[ik] * kp * (V**2), 0.0)
    f = np.ones(n_k)
    for _ in range(max_iter):
        Sf = Sm * f
        M = (K @ Sf) @ Sf
        f_new = M / (1.0 + M)
        if np.max(np.abs(f_new - f)) < tol:
            f = f_new
            break
        f = f_new
    if not solve_self:
        return km, dk, Sm, f, None
    pref_s = (rho * dk**2) / (16.0 * np.pi**2 * km**5)
    Sf = Sm * f
    A_s = np.zeros((n_k, n_k))
    for ik in range(n_k):
        m_ik = (adiff <= ik) & (ik <= asum)
        Vs = (k2[ik] + dq2) * cm[:, None]
        W_s = np.where(m_ik, pref_s[ik] * kp * (Vs**2), 0.0)
        A_s[ik] = Sf @ W_s
    fs = np.ones(n_k)
    for _ in range(max_iter):
        Ms = A_s @ fs
        fs_new = Ms / (1.0 + Ms)
        if np.max(np.abs(fs_new - fs)) < tol:
            fs = fs_new
            break
        fs = fs_new
    return km, dk, Sm, f, fs


def solve_mct_3d_rpa(rho, beta, n_k=240, k_max=160.0, max_iter=3000, tol=1e-11, solve_self=True):
    """Fast O(n_k^2) 3D MCT bipolar solver for RPA S(k) (verified against exact-pos solver)."""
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
# 1D Static Palm Boltzmann Quadrature & Fully Self-Consistent Non-Gaussian GLE
# =============================================================================
def solve_volterra_eq3_uniform(Fs_tk, u_k):
    """Solve Eq. (III): phi(k,t) + u_k int_0^t [-dFs(t-s)] phi(s) ds = Fs(k,t) on a uniform time grid."""
    nt, nk = Fs_tk.shape
    phi = np.ones((nt, nk))
    dFs = Fs_tk[:-1] - Fs_tk[1:]
    for i in range(1, nt):
        rhs = Fs_tk[i] - 0.5 * u_k * dFs[0] * phi[i - 1]
        if i >= 2:
            p_avg = 0.5 * (phi[i - 1:0:-1] + phi[i - 2::-1])
            rhs -= u_k * np.sum(dFs[1:i] * p_avg, axis=0)
        phi[i] = rhs / (1.0 + 0.5 * u_k * dFs[0])
    return phi


def run_1d_static_palm_boltzmann(rho, T_frac, c1, k1, w1, v1, n_samp=20000, seed=2026):
    """
    Exact local-well Boltzmann quadrature of the 1D thermodynamic Palm measure
    beta*U_Palm(x) = -beta^2 W_slow(x) + beta*U_0(x) on the M=24, dk=0.25 mode grid,
    verifying Theorem 5(c)'s exact O(sigma_slow^-2) cancellation (+4 - 5 + 3 = +2)
    and universal leading non-Gaussian parameter alpha2 = (7/2) M_4 / K_Palm^2.
    """
    T = T_frac * c1["T_d"]
    beta = 1.0 / T
    rep1, _ = solve_static_replica_grid(1, rho, beta, k1, w1, v1)
    A_rep = rep1["A"]
    K_palm = rep1["k_curv"]
    M4 = rep1["m4"]  # C4 = 3 * M4 in 1D
    M = 24
    dk = 0.25
    km = (np.arange(M) + 0.5) * dk
    vm = gcm_v(km, 1)
    u_m = beta * rho * vm
    S_m = 1.0 / (1.0 + u_m)
    fs_m = np.exp(-A_rep * km**2)
    f_m = fs_m / (1.0 + u_m * (1.0 - fs_m))
    v_slow_m = (dk / np.pi) * rho * ((beta * vm)**2) * S_m * f_m

    L_w = min(1.0, 6.0 * np.sqrt(2.0 * A_rep))
    xg = np.linspace(-L_w, L_w, 241)
    cos_kx = np.cos(np.outer(xg, km))
    sin_kx = np.sin(np.outer(xg, km))
    probe_idx = [5, 8, 12]
    cos_kp = np.cos(np.outer(xg, km[probe_idx]))

    rng = np.random.default_rng(seed)
    msd_v = np.empty(n_samp)
    x4_v = np.empty(n_samp)
    fs_v = np.empty((n_samp, len(probe_idx)))
    bs = 2500
    for i0 in range(0, n_samp, bs):
        nb = min(bs, n_samp - i0)
        a = rng.normal(-v_slow_m[None, :], np.sqrt(v_slow_m[None, :]), size=(nb, M))
        b = rng.normal(0.0, np.sqrt(v_slow_m[None, :]), size=(nb, M))
        U = a @ cos_kx.T + b @ sin_kx.T
        U -= np.min(U, axis=1, keepdims=True)
        w = np.exp(-U)
        w[:, 0] *= 0.5
        w[:, -1] *= 0.5
        Z = np.sum(w, axis=1)
        msd_v[i0:i0 + nb] = (w @ (xg**2)) / Z
        x4_v[i0:i0 + nb] = (w @ (xg**4)) / Z
        fs_v[i0:i0 + nb] = (w @ cos_kp) / Z[:, None]

    mean_m = float(np.mean(msd_v))
    se_m = float(np.std(msd_v, ddof=1) / np.sqrt(n_samp))
    alpha2 = float(np.mean(x4_v) / (3.0 * mean_m**2) - 1.0)
    # 20-block jackknife SE for alpha2
    n_blk = 20
    bsz = n_samp // n_blk
    a2_jk = []
    for b in range(n_blk):
        mask = np.ones(n_samp, dtype=bool)
        mask[b * bsz:(b + 1) * bsz] = False
        a2_jk.append(np.mean(x4_v[mask]) / (3.0 * np.mean(msd_v[mask])**2) - 1.0)
    alpha2_se = float(np.sqrt((n_blk - 1.0) / n_blk * np.sum((np.array(a2_jk) - np.mean(a2_jk))**2)))
    return {
        "T_frac": T_frac, "sig2_slow": rep1["sig2_slow"], "A_rep": A_rep,
        "K_palm": K_palm, "M4": M4, "C4_over_K2": 3.0 * M4 / K_palm**2,
        "alpha2_th": 3.5 * M4 / K_palm**2, "msd": mean_m, "msd_se": se_m,
        "alpha2": alpha2, "alpha2_se": alpha2_se,
        "fs_palm": np.mean(fs_v, axis=0), "fs_palm_se": np.std(fs_v, axis=0, ddof=1) / np.sqrt(n_samp),
        "fs_rep": fs_m[probe_idx], "k_probes": km[probe_idx],
    }


def run_1d_sc_nongaussian_gle(rho, T_frac, c1, k1, w1, v1, t_max=10.0, dt=0.00125,
                              n_traj=1000, n_iter=4, method="strang_heun", seed=2026,
                              compute_phi_se=False):
    """
    Solve the coupled self-consistent time-dependent non-Gaussian GLE + Eq. (III) of
    Gamma_SC-1p[Delta] in 1D using the exact reversible Ornstein-Uhlenbeck Markovian
    embedding of Theorem 5(a) with nonnegative Prony (completely monotone) bath fitting.
    Supports:
      - method='em': explicit Euler-Maruyama on x + midpoint exact OU on bath (to audit O(dt) bias)
      - method='strang_heun': 2nd-order Strang-split exact OU(dt/2) -> Heun_x(dt) -> OU(dt/2)
    Computes independent-trajectory standard errors (+/- 1 sigma SE) on MSD, Fs, <bU>,
    and optional 10-block jackknife SE on nonlinear Volterra phi(k, t).
    """
    T = T_frac * c1["T_d"]
    beta = 1.0 / T
    M = 24
    dk = 0.25
    km = (np.arange(M) + 0.5) * dk
    vm = gcm_v(km, 1)
    u_m = beta * rho * vm
    S_m = 1.0 / (1.0 + u_m)
    var_tot = (dk / np.pi) * rho * ((beta * vm)**2) * S_m

    rep1, _ = solve_static_replica_grid(1, rho, beta, k1, w1, v1)
    A_rep = rep1["A"]
    K_palm = rep1["k_curv"]
    K_tot = rep1["k_tot"]
    C4_1d = 3.0 * rep1["m4"]
    fs_rep_m = np.exp(-A_rep * km**2)
    f_rep_m = fs_rep_m / (1.0 + u_m * (1.0 - fs_rep_m))

    obs_every = max(1, int(round(0.05 / dt)))
    n_steps = int(round(t_max / dt))
    n_obs = n_steps // obs_every + 1
    t_obs = np.arange(n_obs) * (obs_every * dt)

    omegas = np.concatenate([[0.0], np.geomspace(1e-2, 60.0, 8)])
    B_mat = np.exp(-t_obs[:, None] * omegas[None, :])
    P = len(omegas)

    phi_cur = f_rep_m[None, :] + (1.0 - f_rep_m[None, :]) * np.exp(-t_obs[:, None] * (km**2 * (1.0 + u_m))[None, :])
    bU_ex = -float(np.sum(var_tot))

    # Active wavenumbers carrying > 99.9999% of bath variance & curvature
    M_act = int(np.max(np.where(var_tot > 1e-6)[0])) + 1
    km_a = km[:M_act]

    i1 = int(round(1.0 / 0.05))
    i5 = int(round(5.0 / 0.05))
    i10 = n_obs - 1
    iter_hist = []

    for it in range(n_iter):
        W_mp = np.zeros((M, P))
        for m in range(M):
            w_fit, _ = optimize.nnls(B_mat, phi_cur[:, m])
            s = np.sum(w_fit)
            if s > 0:
                w_fit /= s
            W_mp[m] = w_fit
        V_mp = var_tot[:M_act, None] * W_mp[:M_act]
        v_stat = V_mp[:, 0].copy()
        dyn_mask = V_mp[:, 1:] > 1e-3
        # Preserve exact total variance per wavenumber m
        for m in range(M_act):
            disc = float(np.sum(V_mp[m, 1:][~dyn_mask[m]]))
            if disc > 0.0:
                if np.any(dyn_mask[m]):
                    act_s = float(np.sum(V_mp[m, 1:][dyn_mask[m]]))
                    V_mp[m, 1:][dyn_mask[m]] *= (act_s + disc) / act_s
                else:
                    v_stat[m] += disc

        dyn_m, dyn_p0 = np.where(dyn_mask)
        dyn_p = dyn_p0 + 1
        om_dyn = omegas[dyn_p]
        v_dyn = V_mp[dyn_m, dyn_p]
        n_dyn = len(dyn_m)
        S_map = np.zeros((n_dyn, M_act))
        if n_dyn > 0:
            S_map[np.arange(n_dyn), dyn_m] = 1.0

        rng = np.random.default_rng(seed + 17 * it)
        x = np.zeros(n_traj)
        a_stat = rng.normal(-v_stat[None, :], np.sqrt(np.maximum(v_stat[None, :], 0.0)), size=(n_traj, M_act))
        b_stat = rng.normal(0.0, np.sqrt(np.maximum(v_stat[None, :], 0.0)), size=(n_traj, M_act))
        a_dyn = rng.normal(-v_dyn[None, :], np.sqrt(v_dyn[None, :]), size=(n_traj, n_dyn))
        b_dyn = rng.normal(0.0, np.sqrt(v_dyn[None, :]), size=(n_traj, n_dyn))

        s2dt = np.sqrt(2.0 * dt)
        exp_om = np.exp(-om_dyn * dt)
        v_one_m = v_dyn * (-np.expm1(-om_dyn * dt))
        ou_std = np.sqrt(v_dyn * (-np.expm1(-2.0 * om_dyn * dt)))
        exp_om_h = np.exp(-0.5 * om_dyn * dt)
        v_one_m_h = v_dyn * (-np.expm1(-0.5 * om_dyn * dt))
        ou_std_h = np.sqrt(v_dyn * (-np.expm1(-om_dyn * dt)))

        x_hist = np.zeros((n_obs, n_traj))
        obs_idx = 0

        if method == "em":
            for st in range(1, n_steps + 1):
                A_tot = a_stat + a_dyn @ S_map if n_dyn > 0 else a_stat
                B_tot = b_stat + b_dyn @ S_map if n_dyn > 0 else b_stat
                kx = np.outer(x, km_a)
                fx = (A_tot * np.sin(kx) - B_tot * np.cos(kx)) @ km_a
                nx = s2dt * rng.standard_normal(n_traj)
                x_new = x + fx * dt + nx
                if n_dyn > 0:
                    kxm = np.outer(0.5 * (x + x_new), km_a)
                    a_dyn *= exp_om
                    a_dyn -= np.cos(kxm)[:, dyn_m] * v_one_m
                    a_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std
                    b_dyn *= exp_om
                    b_dyn -= np.sin(kxm)[:, dyn_m] * v_one_m
                    b_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std
                x = x_new
                if st % obs_every == 0:
                    obs_idx += 1
                    x_hist[obs_idx] = x
        elif method == "strang_heun":
            ckx = np.ones((n_traj, M_act))
            skx = np.zeros((n_traj, M_act))
            if n_dyn > 0:
                a_dyn *= exp_om_h
                a_dyn -= v_one_m_h
                a_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std_h
                b_dyn *= exp_om_h
                b_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std_h
            for st in range(1, n_steps + 1):
                A_tot = a_stat + a_dyn @ S_map if n_dyn > 0 else a_stat
                B_tot = b_stat + b_dyn @ S_map if n_dyn > 0 else b_stat
                fx1 = (A_tot * skx - B_tot * ckx) @ km_a
                nx = s2dt * rng.standard_normal(n_traj)
                xp = x + fx1 * dt + nx
                kxp = np.outer(xp, km_a)
                fx2 = (A_tot * np.sin(kxp) - B_tot * np.cos(kxp)) @ km_a
                x = x + 0.5 * (fx1 + fx2) * dt + nx
                if st % obs_every == 0:
                    obs_idx += 1
                    x_hist[obs_idx] = x
                kx = np.outer(x, km_a)
                ckx = np.cos(kx)
                skx = np.sin(kx)
                if n_dyn > 0:
                    if st < n_steps:
                        a_dyn *= exp_om
                        a_dyn -= ckx[:, dyn_m] * v_one_m
                        a_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std
                        b_dyn *= exp_om
                        b_dyn -= skx[:, dyn_m] * v_one_m
                        b_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std
                    else:
                        a_dyn *= exp_om_h
                        a_dyn -= ckx[:, dyn_m] * v_one_m_h
                        a_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std_h
                        b_dyn *= exp_om_h
                        b_dyn -= skx[:, dyn_m] * v_one_m_h
                        b_dyn += rng.standard_normal((n_traj, n_dyn), dtype=np.float32) * ou_std_h
        else:
            raise ValueError(f"Unknown method: {method}")

        Fs_meas = np.zeros((n_obs, M))
        msd_meas = np.zeros(n_obs)
        msd_se = np.zeros(n_obs)
        Fs_se = np.zeros((n_obs, M))
        alpha2_meas = np.zeros(n_obs)
        msd_inwell = {}
        alpha2_inwell = {}
        n_esc = {}
        Fs_meas[0] = 1.0
        for lag in range(1, n_obs):
            max_o = n_obs - 1 - lag
            origins = np.unique(np.linspace(0, max_o, min(8, max_o + 1), dtype=int))
            dx = x_hist[origins + lag] - x_hist[origins]  # (n_orig, n_traj)
            msd_pt = np.mean(dx**2, axis=0)
            msd_meas[lag] = np.mean(msd_pt)
            msd_se[lag] = np.std(msd_pt, ddof=1) / np.sqrt(n_traj)
            if lag in (i1, i5, i10):
                alpha2_meas[lag] = np.mean(dx**4) / (3.0 * msd_meas[lag]**2) - 1.0
                mask_in = np.abs(dx) <= 1.0
                dx_in = dx[mask_in]
                m_in = float(np.mean(dx_in**2)) if dx_in.size > 0 else float("nan")
                msd_inwell[lag] = m_in
                alpha2_inwell[lag] = float(np.mean(dx_in**4) / (3.0 * m_in**2) - 1.0) if dx_in.size > 0 else float("nan")
                n_esc[lag] = (int(np.sum(~mask_in)), int(dx.size))
            if it == n_iter - 1 and lag in (i1, i5, i10):
                fs_pt = np.zeros((n_traj, M))
                for o in origins:
                    fs_pt += np.cos(np.outer(x_hist[o + lag] - x_hist[o], km))
                fs_pt /= len(origins)
                Fs_meas[lag] = np.mean(fs_pt, axis=0)
                Fs_se[lag] = np.std(fs_pt, axis=0, ddof=1) / np.sqrt(n_traj)
            else:
                Fs_meas[lag] = np.mean(np.cos(np.outer(dx.ravel(), km)), axis=0)

        phi_new = solve_volterra_eq3_uniform(Fs_meas, u_m)
        phi_se = np.zeros((n_obs, M))
        if compute_phi_se and it == n_iter - 1:
            n_blk = 10
            blk_sz = n_traj // n_blk
            phi_jk = np.zeros((n_blk, n_obs, M))
            for b in range(n_blk):
                mask = np.ones(n_traj, dtype=bool)
                mask[b * blk_sz:(b + 1) * blk_sz] = False
                xb = x_hist[:, mask]
                Fs_b = np.zeros((n_obs, M))
                Fs_b[0] = 1.0
                for lag in range(1, n_obs):
                    max_o = n_obs - 1 - lag
                    origins = np.unique(np.linspace(0, max_o, min(8, max_o + 1), dtype=int))
                    dxb = (xb[origins + lag] - xb[origins]).ravel()
                    Fs_b[lag] = np.mean(np.cos(np.outer(dxb, km)), axis=0)
                phi_jk[b] = solve_volterra_eq3_uniform(Fs_b, u_m)
            phi_se = np.sqrt((n_blk - 1.0) / n_blk * np.sum((phi_jk - np.mean(phi_jk, axis=0, keepdims=True))**2, axis=0))

        A_tot = a_stat + a_dyn @ S_map if n_dyn > 0 else a_stat
        B_tot = b_stat + b_dyn @ S_map if n_dyn > 0 else b_stat
        kx_end = np.outer(x, km_a)
        bU_vec = np.sum(A_tot * np.cos(kx_end) + B_tot * np.sin(kx_end), axis=1)
        bU_end = float(np.mean(bU_vec))
        bU_se = float(np.std(bU_vec, ddof=1) / np.sqrt(n_traj))
        diff_phi = float(np.max(np.abs(phi_new - phi_cur)))
        iter_hist.append((it + 1, msd_meas[i1], msd_se[i1], msd_meas[i5], msd_se[i5],
                          msd_meas[i10], msd_se[i10], diff_phi))
        K_bath_t = [float(np.sum(v_stat * km_a**2) + (np.sum(v_dyn * (km_a[dyn_m]**2) * np.exp(-om_dyn * tt)) if n_dyn > 0 else 0.0))
                    for tt in (1.0, 5.0, 10.0)]
        phi_cur = 0.4 * phi_cur + 0.6 * phi_new

    return {
        "T_frac": T_frac, "method": method, "dt": dt, "n_traj": n_traj, "n_iter": n_iter,
        "km": km, "u_m": u_m, "t_obs": t_obs, "msd": msd_meas, "msd_se": msd_se,
        "alpha2": alpha2_meas, "msd_inwell": msd_inwell, "alpha2_inwell": alpha2_inwell,
        "n_esc": n_esc, "K_bath_t": K_bath_t, "Fs": Fs_meas, "Fs_se": Fs_se,
        "phi": phi_new, "phi_se": phi_se, "fs_rep": fs_rep_m, "f_rep": f_rep_m,
        "A_rep": A_rep, "K_palm": K_palm, "K_tot": K_tot, "C4_1d": C4_1d,
        "sig2_slow": rep1["sig2_slow"], "bU_end": bU_end, "bU_se": bU_se,
        "bU_ex": bU_ex, "diff_phi": diff_phi, "iter_hist": iter_hist,
    }


def _spherical_design_deg5():
    """
    18-direction upper-hemisphere quadrature (3 Gauss-Legendre in cos(theta) x 6 uniform in phi),
    exact to machine precision for all even polynomials up to degree 5 (exact sig2, K_Palm, M_4).
    """
    x_gl, w_gl = get_gl(3)
    z = 0.5 * (x_gl + 1.0)
    wz = 0.5 * w_gl
    n_phi = 6
    phi = (np.arange(n_phi) + 0.5) * (2.0 * np.pi / n_phi)
    dirs, w_dir = [], []
    for zi, wi in zip(z, wz):
        st = np.sqrt(1.0 - zi**2)
        for ph in phi:
            dirs.append([st * np.cos(ph), st * np.sin(ph), zi])
            w_dir.append(wi / n_phi)
    return np.array(dirs), np.array(w_dir)


def run_3d_palm_static_proxy(rho, T_frac, k, weight, v_k, t_snaps, n_traj=1000, n_rad=10, dt_fac=0.06, seed=2026):
    """
    3D exact Palm-measure Brownian dynamics in the static slow-component Gaussian potential proxy
    using deterministic exact-moment spherical-design quadrature (eliminating radial cdf interpolation
    bias and finite-M random-curvature inflation), with independent-trajectory +/- 1 sigma SE.
    """
    c_out = find_critical_gcm(3, rho)
    T = T_frac * c_out["T_d"]
    beta = 1.0 / T
    rep, _ = solve_static_replica_grid(3, rho, beta, k, weight, v_k)
    A_rep = rep["A"]
    sig2 = rep["sig2_slow"]
    K_palm = rep["k_curv"]
    M4 = rep["m4"]
    A_pert = (1.0 / K_palm) * (1.0 + 5.0 * M4 / K_palm**2)

    # Support interval [k_lo, k_hi] containing > 99.999% of radial spectrum P(k)
    P_full = rho * weight * ((beta * v_k)**2) * rep["g"]
    cum = np.cumsum(P_full) / np.sum(P_full)
    i_lo = max(0, int(np.searchsorted(cum, 1e-5)) - 1)
    i_hi = min(len(k) - 1, int(np.searchsorted(cum, 1.0 - 1e-6)) + 1)
    k_lo = 0.0 if i_lo == 0 else float(k[i_lo])
    k_hi = float(k[i_hi])

    kr, wr = get_k_grid(3, n_k=n_rad, k_max=k_hi, k_min=k_lo)
    vr = gcm_v(kr, 3)
    ur = beta * rho * vr
    fsr = np.exp(-A_rep * kr**2)
    gr = fsr / ((1.0 + ur) * (1.0 + ur * (-np.expm1(-A_rep * kr**2))))
    Pr = rho * wr * ((beta * vr)**2) * gr

    dirs, w_dir = _spherical_design_deg5()
    k_vec = np.ascontiguousarray((kr[:, None, None] * dirs[None, :, :]).reshape(-1, 3))
    v_mode = (Pr[:, None] * w_dir[None, :]).reshape(-1)
    M_tot = len(v_mode)

    sig2_err = abs(float(np.sum(v_mode)) - sig2) / sig2
    K_err = abs(float(np.sum(v_mode * k_vec[:, 0]**2)) - K_palm) / K_palm
    M4_err = abs(float(np.sum(v_mode * k_vec[:, 0]**4) / 3.0) - M4) / M4

    rng = np.random.default_rng(seed)
    a_c = rng.normal(-v_mode[None, :], np.sqrt(v_mode[None, :]), size=(n_traj, M_tot))
    b_c = rng.normal(0.0, np.sqrt(v_mode[None, :]), size=(n_traj, M_tot))
    k_T = np.ascontiguousarray(k_vec.T)

    def force_3d(pos):
        kr_mat = pos @ k_T
        return (a_c * np.sin(kr_mat) - b_c * np.cos(kr_mat)) @ k_vec

    def bU_3d(pos):
        kr_mat = pos @ k_T
        return np.sum(a_c * np.cos(kr_mat) + b_c * np.sin(kr_mat), axis=1)

    r = np.zeros((n_traj, 3))
    bU0 = bU_3d(r)
    bU_init = float(np.mean(bU0))
    bU_init_se = float(np.std(bU0, ddof=1) / np.sqrt(n_traj))

    dt = min(0.005, dt_fac / max(K_palm, 1.0))
    s2dt = np.sqrt(2.0 * dt)
    snap_steps = {int(round(ts / dt)): ts for ts in t_snaps}
    max_step = max(snap_steps.keys())
    k_probes = np.array([0.3, 0.6, 0.9, 1.2]) / np.sqrt(A_rep)
    fs_rep = np.exp(-A_rep * k_probes**2)
    snaps = {}

    for st in range(1, max_step + 1):
        f1 = force_3d(r)
        nr = s2dt * rng.standard_normal((n_traj, 3))
        f2 = force_3d(r + f1 * dt + nr)
        r += 0.5 * (f1 + f2) * dt + nr
        if st in snap_steps:
            r2 = np.sum(r**2, axis=1)
            msd3 = float(np.mean(r2) / 3.0)
            msd3_se = float(np.std(r2 / 3.0, ddof=1) / np.sqrt(n_traj))
            rn = np.sqrt(r2)
            krp = np.outer(rn, k_probes)
            fs_mat = np.where(krp > 1e-8, np.sin(krp) / krp, 1.0 - krp**2 / 6.0)
            fs_t = np.mean(fs_mat, axis=0)
            fs_se = np.std(fs_mat, axis=0, ddof=1) / np.sqrt(n_traj)
            a2 = float(3.0 * np.mean(r2**2) / (5.0 * (np.mean(r2)**2)) - 1.0)
            bU_v = bU_3d(r)
            snaps[snap_steps[st]] = {
                "msd3": msd3, "msd3_se": msd3_se, "fs": fs_t, "fs_se": fs_se,
                "a2": a2, "bU": float(np.mean(bU_v)), "bU_se": float(np.std(bU_v, ddof=1) / np.sqrt(n_traj)),
            }

    return {
        "rho": rho, "T_frac": T_frac, "n_traj": n_traj, "M_tot": M_tot, "dt": dt, "dt_fac": dt_fac,
        "A_rep": A_rep, "K_palm": K_palm, "M4": M4, "A_pert": A_pert, "alpha2_th": 3.5 * M4 / K_palm**2,
        "sig2_slow": sig2, "sig2_err": sig2_err, "K_err": K_err, "M4_err": M4_err,
        "bU_init": bU_init, "bU_init_se": bU_init_se, "k_probes": k_probes, "fs_rep": fs_rep,
        "snaps": snaps,
    }


def _check6_worker(spec):
    """Top-level multiprocessing worker for Check 6a and 6c jobs (deterministic per-job seeds)."""
    kind = spec[0]
    if kind == "1d":
        _, key, rho1, T_frac, method, dt, n_traj, n_iter, seed, do_phi_se = spec
        k1, w1_grid = get_k_grid(1, 200, 28.0)
        v1 = gcm_v(k1, 1)
        c1 = find_critical_gcm(1, rho1)
        res = run_1d_sc_nongaussian_gle(
            rho1, T_frac, c1, k1, w1_grid, v1, t_max=10.0, dt=dt,
            n_traj=n_traj, n_iter=n_iter, method=method, seed=seed, compute_phi_se=do_phi_se
        )
        return key, res
    elif kind == "3d":
        _, key, rho3, T_frac, t_snaps, n_traj, n_rad, dt_fac, seed = spec
        k3, w3_grid = get_k_grid(3, n_k=140, k_max=28.0)
        v3 = gcm_v(k3, 3)
        res = run_3d_palm_static_proxy(
            rho3, T_frac, k3, w3_grid, v3, t_snaps, n_traj=n_traj, n_rad=n_rad, dt_fac=dt_fac, seed=seed
        )
        return key, res
    raise ValueError(f"Unknown job kind: {kind}")


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t_global = time.time()
    print("=" * 78)
    print("PC-004640 VERIFICATION SUITE: Superspace HS Self-Consistent Single-Particle FT")
    print("=" * 78, flush=True)

    d = 3
    k, weight = get_k_grid(d, n_k=140, k_max=28.0)
    v_k = gcm_v(k, d)

    # -------------------------------------------------------------------------
    # CHECK 1: Ideal-gas limit, short-time sum rules, FDR, single-counting
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Ideal-gas limit, short-time sum rules, equilibrium FDR & single-counting", flush=True)
    out_id = solve_dynamics_fghl(d, 2.0, 1.0, k, weight, np.zeros_like(v_k), D0=1.0, N_block=64, dt0=1e-4, t_max=10.0)
    err_id_D = np.max(np.abs(out_id["Delta"] - 2.0 * out_id["t"]) / np.maximum(2.0 * out_id["t"], 1.0))
    err_id_g = np.max(np.abs(out_id["g_end"] - np.exp(-k**2 * out_id["t"][-1])))
    print(f"  1a. Ideal-gas limit (v=0): max rel err Delta=2D0*t: {err_id_D:.2e}, max err g=e^(-D0 k^2 t): {err_id_g:.2e}")
    assert err_id_D < 1e-12 and err_id_g < 1e-12

    # 1b. Weak-coupling self-diffusivity vs Dean-Lefevre (2004, Eq. 47) / DJB (2014, arXiv:1401.5515 Sec. 4.2)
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

    # 1c. Short-time sum rules & independent response-Dyson vs FDT check
    beta_fdr = 1.0 / 0.2
    rho_fdr = 2.0
    out_fdr = solve_dynamics_fghl(d, rho_fdr, beta_fdr, k, weight, v_k, D0=1.0, N_block=64, dt0=1e-5, t_max=20.0, store_full=True)
    t1 = out_fdr["t"][1]
    dD0 = out_fdr["Delta"][1] / t1
    dg0 = (out_fdr["g_all"][1] - out_fdr["g_all"][0]) / t1
    err_dD0 = abs(dD0 - 2.0) / 2.0
    mask_k = (k > 0.5) & (k < 6.0)
    err_dg0 = np.max(np.abs(dg0[mask_k] + k[mask_k]**2) / (k[mask_k]**2))
    print(f"  1c. Short-time sum rules (T=0.2, dt0=1e-5): dDelta/dt(0+)={dD0:.6f} (exact 2.0, rel={err_dD0:.2e}), max rel err dg/dt(k,0+)=-D0*k^2: {err_dg0:.2e}")
    assert err_dD0 < 5e-3 and err_dg0 < 5e-3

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
        fac = np.where(zt > 1e-6, (e0 - e1) / zt, e0 * (1.0 - 0.5 * zt))
        Lz_fs = np.sum((fs_fdr[:-1] * e0 - fs_fdr[1:] * e1) + (fs_fdr[1:] - fs_fdr[:-1]) * fac, axis=0)
        Lz_g = np.sum((g_fdr[:-1] * e0 - g_fdr[1:] * e1) + (g_fdr[1:] - g_fdr[:-1]) * fac, axis=0)
        R_Gs_hat = beta_fdr * rho_fdr * (1.0 - Lz_fs)
        R_G_dyson = R_Gs_hat / (1.0 + v_k * R_Gs_hat)
        R_G_fdt = beta_fdr * rho_fdr * (1.0 / (1.0 + u_fdr) - Lz_g)
        err_z = np.max(np.abs(R_G_dyson - R_G_fdt) / np.maximum(np.abs(R_G_fdt), 1e-6))
        max_fdr_err = max(max_fdr_err, err_z)
    print(f"  1d. Independent response-Dyson vs FDT check (z=2, 5, 10): max relative discrepancy = {max_fdr_err:.2e}")
    assert max_fdr_err < 5e-4

    # -------------------------------------------------------------------------
    # CHECK 2: 3D GCM phase diagram & dynamical plateau == static replica overlap
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] 3D GCM phase diagram & dynamical plateau == static m->1 replica overlap", flush=True)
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
    assert td_table[0.02]["T_d"] > td_table[0.01]["T_d"] and td_table[0.02]["T_d"] > td_table[5.0]["T_d"] * 1e7

    rho = 2.0
    T_d, A_c, lam, w1, w2, a_th, b_th, g_th = find_critical_on_grid(3, rho, k, weight, v_k)
    for frac in [0.95, 0.80, 0.50]:
        beta_v = 1.0 / (frac * T_d)
        rep, _ = solve_static_replica_grid(3, rho, beta_v, k, weight, v_k)
        dyn = solve_dynamics_fghl(3, rho, beta_v, k, weight, v_k, D0=1.0, N_block=64, t_max=1e12)
        rel_D = abs(dyn["Delta"][-1] - rep["Delta_inf"]) / rep["Delta_inf"]
        max_dfs = np.max(np.abs(dyn["fs_end"] - rep["fs"]))
        max_dg = np.max(np.abs(dyn["g_end"] - rep["g"]))
        ik2 = np.argmin(np.abs(k - 2.0))
        print(f"  Arrest match T/T_d={frac:.2f}: Delta_dyn={dyn['Delta'][-1]:.10e} vs 2A_rep={rep['Delta_inf']:.10e} "
              f"(rel={rel_D:.2e}), max|df_s|={max_dfs:.2e}, max|dg|={max_dg:.2e}, f(k=2)={dyn['phi_end'][ik2]:.2e} << f_s(k=2)={dyn['fs_end'][ik2]:.4f}")
        assert rel_D < 1e-10 and max_dfs < 1e-10 and max_dg < 1e-10
        assert dyn["phi_end"][ik2] < 1e-3 and dyn["fs_end"][ik2] > 0.98

    # -------------------------------------------------------------------------
    # CHECK 3: Dynamic == static critical exponent parameter lambda
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Dynamic == static critical exponent parameter lambda (a, b, gamma)", flush=True)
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
                r_sum = X.sum(axis=1)
                s = r_sum.sum()
                X -= (r_sum[:, None] + r_sum[None, :]) / (m - 2.0) - s / ((m - 1.0) * (m - 2.0))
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
        return (-func(3 * h) + 8 * func(2 * h) - 13 * func(h) + 13 * func(-h) - 8 * func(-2 * h) + func(-3 * h)) / (8.0 * h**3)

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

    out_crit = solve_dynamics_fghl(3, rho, 1.0 / T_d, k, weight, v_k, D0=1.0, N_block=128, t_max=1e11)
    t_c, D_c = out_crit["t"], out_crit["Delta"]
    diff_c = 2.0 * A_c - D_c
    i1 = np.argmin(np.abs(t_c - 1e8))
    i2 = np.argmin(np.abs(t_c - 1e10))
    a_meas = -np.log(diff_c[i2] / diff_c[i1]) / np.log(t_c[i2] / t_c[i1])
    lam_meas = special.gamma(1.0 - a_meas)**2 / special.gamma(1.0 - 2.0 * a_meas)
    print(f"  3b. Real-time T=T_d decay (1e8->1e10): a_meas={a_meas:.6f} (exact {a_th:.6f}), lam_meas={lam_meas:.6f} (exact {lam:.6f})")
    assert abs(a_meas - a_th) < 5e-4 and abs(lam_meas - lam) < 1e-3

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
    # CHECK 4: 3D GCM benchmark (rho=2.0) across RPA, HNC, and simulated S(k)
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] 3D GCM benchmark (rho=2.0): RPA S(k) vs HNC S(k) vs published simulated S(k)", flush=True)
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

    gs_hnc = None
    hnc_diag = {}
    for T_h in [1e-1, 1e-2, 1e-3, 1e-4, 3e-5, 1e-5, 5e-6, 2.93e-6, 2.68e-6, 1.0e-6]:
        r_h, kh, gr_h, Sh, ch, gs_hnc, oz_e, hnc_e = solve_hnc_gcm_ng(2.0, T_h, N=4096, dr=0.01, gs_init=gs_hnc)
        assert oz_e < 1e-9 and hnc_e < 1e-9
        if T_h in (2.93e-6, 2.68e-6):
            pk = int(np.argmax(Sh))
            Srpa_h = 1.0 / (1.0 + (2.0 / T_h) * gcm_v(kh, 3))
            i84 = int(np.argmin(np.abs(kh - 8.4)))
            i2 = int(np.argmin(np.abs(kh - 2.0)))
            hnc_diag[T_h] = {
                "S_max": float(Sh[pk]), "k_max": float(kh[pk]), "g_max": float(np.max(gr_h)),
                "S_hnc_84": float(Sh[i84]), "S_rpa_84": float(Srpa_h[i84]),
                "S_hnc_2": float(Sh[i2]), "S_rpa_2": float(Srpa_h[i2]),
                "oz_err": oz_e, "hnc_err": hnc_e,
            }
    d293 = hnc_diag[2.93e-6]
    d268 = hnc_diag[2.68e-6]
    print(f"  4a. Static S(k) at rho=2.0, T=2.93e-6 (HNC oz_err={d293['oz_err']:.2e}, hnc_err={d293['hnc_err']:.2e}):")
    print(f"      HNC: S_max={d293['S_max']:.4f} at k={d293['k_max']:.3f}, S(8.4)={d293['S_hnc_84']:.4f}, g_max={d293['g_max']:.4f}, S(2.0)={d293['S_hnc_2']:.3e}")
    print(f"      RPA: monotonic (no peak), S(8.4)={d293['S_rpa_84']:.4f}, S(2.0)={d293['S_rpa_2']:.3e} (low-k agrees with HNC)")
    print(f"      At T=2.68e-6: S_HNC_max={d268['S_max']:.4f} at k={d268['k_max']:.3f}, S_RPA(8.4)={d268['S_rpa_84']:.4f}, S_HNC(2.0)={d268['S_hnc_2']:.3e} vs S_RPA(2.0)={d268['S_rpa_2']:.3e}")
    assert d268["S_max"] > 4.0 and d268["S_rpa_84"] < 0.95
    assert abs(d268["S_hnc_2"] - d268["S_rpa_2"]) / d268["S_rpa_2"] < 1e-3

    lo_h, hi_h = 5.8e-7, 6.7e-7
    for _ in range(9):
        mid_h = 0.5 * (lo_h + hi_h)
        _, kh_m, _, Sh_m, _, _, _, _ = solve_hnc_gcm_ng(2.0, mid_h, N=4096, dr=0.01, gs_init=gs_hnc)
        _, _, _, f_h, _ = solve_mct_3d_exact_pos(2.0, kh_m, Sh_m, n_k=200, dk=0.20, max_iter=1500, tol=1e-7)
        if np.max(f_h) > 0.1:
            lo_h = mid_h
        else:
            hi_h = mid_h
    Tc_mct_hnc_20 = 0.5 * (lo_h + hi_h)
    _, kh_lo, _, Sh_lo, _, _, _, _ = solve_hnc_gcm_ng(2.0, 6.20e-7, N=4096, dr=0.01, gs_init=gs_hnc)
    _, _, _, f_lo16, _ = solve_mct_3d_exact_pos(2.0, kh_lo, Sh_lo, n_k=250, dk=0.16, max_iter=1500, tol=1e-7)
    _, kh_hi, _, Sh_hi, _, _, _, _ = solve_hnc_gcm_ng(2.0, 6.38e-7, N=4096, dr=0.01, gs_init=gs_hnc)
    _, _, _, f_hi16, _ = solve_mct_3d_exact_pos(2.0, kh_hi, Sh_hi, n_k=250, dk=0.16, max_iter=1500, tol=1e-7)
    assert np.max(f_lo16) > 0.5 and np.max(f_hi16) < 1e-3

    _, kh_s, _, Sh_s, _, _, _, _ = solve_hnc_gcm_ng(2.0, 0.90 * Tc_mct_hnc_20, N=4096, dr=0.01, gs_init=gs_hnc)
    km_h, dkm_h, Sm_h, fm_h, fsm_h = solve_mct_3d_exact_pos(2.0, kh_s, Sh_s, n_k=250, dk=0.32, max_iter=2000, tol=1e-9, solve_self=True)
    r_grid_h = np.linspace(0.01, 0.6, 500)
    Gs_mct_hnc = van_hove_3d(km_h, dkm_h, fsm_h, r_grid_h)
    neg_ratio_hnc = float(np.min(Gs_mct_hnc) / np.max(Gs_mct_hnc))
    r_neg_hnc = float(r_grid_h[np.argmin(Gs_mct_hnc)])

    def is_mct_rpa_glass(log_beta):
        _, _, _, f_m, _ = solve_mct_3d_rpa(2.0, np.exp(log_beta), n_k=200, k_max=120.0, max_iter=1500, tol=1e-8, solve_self=False)
        return np.max(f_m) > 1e-3

    lo_m, hi_m = 20.0, 25.0
    for _ in range(22):
        mid = 0.5 * (lo_m + hi_m)
        if is_mct_rpa_glass(mid):
            hi_m = mid
        else:
            lo_m = mid
    Tc_mct_rpa = np.exp(-hi_m)
    km, dkm, Sm, fm, fsm = solve_mct_3d_rpa(2.0, 1.0 / (0.90 * Tc_mct_rpa), n_k=320, k_max=160.0, max_iter=3000, tol=1e-11, solve_self=True)
    r_grid = np.linspace(0.005, 0.25, 400)
    Gs_mct_rpa = van_hove_3d(km, dkm, fsm, r_grid)
    neg_ratio_rpa = float(np.min(Gs_mct_rpa) / np.max(Gs_mct_rpa))
    r_neg_rpa = float(r_grid[np.argmin(Gs_mct_rpa)])

    def max_F_vg_rpa(log_beta):
        bt = np.exp(log_beta)
        u_vg = bt * 2.0 * v_k
        cf = (2.0 / 3.0) * weight * (k**2) * ((bt * v_k)**2) / (1.0 + u_vg)
        res = optimize.minimize_scalar(lambda la: -np.exp(la) * np.sum(cf * np.exp(-2.0 * np.exp(la) * k**2)),
                                       bounds=(-12.0, 2.0), method="bounded")
        return -res.fun, np.exp(res.x)

    lb_vg_rpa = optimize.brentq(lambda x: max_F_vg_rpa(x)[0] - 1.0, 0.0, 10.0, xtol=1e-12)
    Tc_vg_rpa = np.exp(-lb_vg_rpa)

    gs_vg = None
    for T_init in [1e-1, 5e-2]:
        _, _, _, _, _, gs_vg, _, _ = solve_hnc_gcm_ng(2.0, T_init, N=4096, dr=0.01, gs_init=gs_vg)

    def max_F_vg_hnc(T_val):
        _, kh_v, _, Sh_v, ch_v, _, _, _ = solve_hnc_gcm_ng(2.0, T_val, N=4096, dr=0.01, gs_init=gs_vg)
        dk_v = kh_v[1] - kh_v[0]
        m_v = kh_v < 60.0
        wt_v = (kh_v[m_v]**2 * dk_v) / (2.0 * np.pi**2)
        cf_v = (2.0 / 3.0) * wt_v * (kh_v[m_v]**2) * (ch_v[m_v]**2) * Sh_v[m_v]
        res = optimize.minimize_scalar(lambda la: -np.exp(la) * np.sum(cf_v * np.exp(-2.0 * np.exp(la) * kh_v[m_v]**2)),
                                       bounds=(-14.0, 2.0), method="bounded")
        return -res.fun

    Tc_vg_hnc = optimize.brentq(lambda T_val: max_F_vg_hnc(T_val) - 1.0, 3.5e-2, 5.5e-2, xtol=1e-6)

    print(f"  4b. Transition temperatures at rho=2.0 (explicitly separated by static S(k) input):")
    print(f"      Published MD simulation (1105.5776):          T_c = 2.68e-06, r_cage ~ 0.14")
    print(f"      Published MCT on simulated S(k) (1105.5776):  T_c = 3.17e-06 (closest to MD; weak non-Gauss shoulder)")
    print(f"      Gamma_SC-1p^Gauss (ours, self-consist RPA):   T_d = {T_d:.4e}, r_cage = {np.sqrt(6*A_c):.4f}, G_s(r,t) > 0 strictly")
    print(f"      Standard 3D MCT on HNC S(k) (dk=0.20):        T_c = {Tc_mct_hnc_20:.4e} (dk=0.16 in (6.20e-7, 6.38e-7)), "
          f"fs(80)={fsm_h[-1]:.2e}, NEG tail min/max={neg_ratio_hnc:+.4f} at r={r_neg_hnc:.4f}")
    print(f"      Standard 3D MCT on RPA S(k):                  T_c = {Tc_mct_rpa:.4e}, fs(160)={fsm[-1]:.2e}, "
          f"NEG tail min/max={neg_ratio_rpa:+.4f} at r={r_neg_rpa:.4f}")
    print(f"      Ad-hoc Gauss-Vineyard (1003.5472 Eq. 6):      T_c(RPA) = {Tc_vg_rpa:.4e}, T_c(HNC) = {Tc_vg_hnc:.4e}")
    assert fsm[-1] < 1e-8 and neg_ratio_rpa < -0.02
    assert fsm_h[-1] < 1e-7 and neg_ratio_hnc < -0.003
    assert 0.5e-6 < T_d < 3.0e-6 and 5e-7 < Tc_mct_hnc_20 < 8e-7 and Tc_mct_rpa < 1e-9 and Tc_vg_rpa > 1e-2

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
    # CHECK 6: Finite-d rounding, Theorem 5(c) cancellation, 1D dt-converged
    #          self-consistent non-Gaussian GLE with error bars, & 3D Palm proxy
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Finite-d rounding, Theorem 5(c) cancellation, & dt-converged non-Gaussian audit", flush=True)
    rho1 = 0.05
    k1, w1_grid = get_k_grid(1, 200, 28.0)
    v1 = gcm_v(k1, 1)
    c1 = find_critical_gcm(1, rho1)

    # 6a-i: Exact 1D static Palm Boltzmann quadrature verifying Theorem 5(c):
    #       MSD_Palm / (2*A_rep) = 1 + O(sigma_slow^-4) while alpha2 = (7/2)*M4/K^2 + O(sigma_slow^-4)
    print("  6a-i. Direct 1D Static Palm Local-Well Boltzmann Quadrature (Theorem 5c verification, n=20000):", flush=True)
    palm_1d = {}
    for tf in [0.60, 0.50, 0.40, 0.30]:
        pm = run_1d_static_palm_boltzmann(rho1, tf, c1, k1, w1_grid, v1, n_samp=20000, seed=2026)
        palm_1d[tf] = pm
        rel_p = (pm["msd"] - 2.0 * pm["A_rep"]) / (2.0 * pm["A_rep"])
        rel_se = pm["msd_se"] / (2.0 * pm["A_rep"])
        print(f"      T/Td={tf:.2f} (sig2={pm['sig2_slow']:5.2f}, C4/K^2={pm['C4_over_K2']:.4f}): "
              f"2A_rep={2*pm['A_rep']:.5f}, 2/K={2/pm['K_palm']:.5f}, "
              f"MSD_Palm={pm['msd']:.5f}+/-{pm['msd_se']:.5f} (rel={rel_p:+.4f}+/-{rel_se:.4f}), "
              f"alpha2={pm['alpha2']:+.4f}+/-{pm['alpha2_se']:.4f} (7/2*M4/K^2={pm['alpha2_th']:.4f})")
        assert abs(rel_p) < 0.025  # exact O(sigma^-2) cancellation: < 2.5% even when C4/K^2 = 9-12%
    pm50 = palm_1d[0.50]
    print(f"      Static Palm Fs at T=0.50*T_d (k={np.round(pm50['k_probes'],3)}): "
          f"{np.round(pm50['fs_palm'],4)} +/- {np.round(pm50['fs_palm_se'],4)} vs Gauss rep {np.round(pm50['fs_rep'],4)}", flush=True)

    # Launch Check 6a-ii (1D self-consistent dt-convergence + near-Td) & Check 6c (3D clean quadrature) in parallel
    # Ordered longest-first for optimal multi-worker load balance (capped <= 6 workers)
    job_specs = [
        ("1d", "sh_50_000625", rho1, 0.50, "strang_heun", 0.000625,  600, 3, 2026, False),
        ("1d", "em_50_000625", rho1, 0.50, "em",          0.000625,  600, 3, 2026, False),
        ("1d", "sh_50_00125",  rho1, 0.50, "strang_heun", 0.00125,  1000, 4, 2026, True),
        ("1d", "em_50_00125",  rho1, 0.50, "em",          0.00125,   800, 3, 2026, False),
        ("1d", "sh_98_0025",   rho1, 0.98, "strang_heun", 0.0025,   1000, 4, 2026, True),
        ("1d", "sh_50_0025",   rho1, 0.50, "strang_heun", 0.0025,    800, 3, 2026, False),
        ("1d", "em_50_0025",   rho1, 0.50, "em",          0.0025,    800, 3, 2026, False),
        ("3d", "p3_esc",       0.01, 0.98, [0.4, 2.0, 10.0, 40.0],   500, 10, 0.10, 2026),
        ("3d", "p3_deep_01",   0.01, 0.50, [0.1, 0.5, 1.0, 2.0],    1000, 10, 0.06, 2026),
        ("3d", "p3_deep_2_f",  2.0,  0.95, [0.005, 0.02, 0.05, 0.10], 800, 16, 0.03, 3026),
        ("1d", "sh_98_005",    rho1, 0.98, "strang_heun", 0.005,     800, 3, 2026, False),
        ("1d", "sh_50_005",    rho1, 0.50, "strang_heun", 0.005,     800, 3, 2026, False),
        ("1d", "em_50_005",    rho1, 0.50, "em",          0.005,     800, 3, 2026, False),
        ("3d", "p3_deep_2",    2.0,  0.95, [0.005, 0.02, 0.05, 0.10], 1000, 16, 0.06, 2026),
    ]
    n_workers = min(6, os.cpu_count() or 1)
    c6_res = {}
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        for key, val in pool.map(_check6_worker, job_specs):
            c6_res[key] = val

    # 6a-ii: Report 1D dt-convergence table and converged observables with error bars
    i1 = int(round(1.0 / 0.05))
    i5 = int(round(5.0 / 0.05))
    i10 = int(round(10.0 / 0.05))
    probe_idx = [5, 8, 12]  # k = 1.375, 2.125, 3.125

    sc_deep = c6_res["sh_50_00125"]
    sc_near = c6_res["sh_98_0025"]
    twoA_50 = 2.0 * sc_deep["A_rep"]
    K_palm_50 = sc_deep["K_palm"]
    K_tot_50 = sc_deep["K_tot"]

    print(f"\n  6a-ii. 1D Self-Consistent Non-Gaussian GLE Time-Step Convergence (rho={rho1}, T=0.50*T_d, sig2_slow={sc_deep['sig2_slow']:.2f}):")
    print(f"         2*A_rep={twoA_50:.5f}, 2/K_Palm={2/K_palm_50:.5f}, Static Palm MSD={pm50['msd']:.5f}+/-{pm50['msd_se']:.5f}, K_Palm={K_palm_50:.2f}, K_tot={K_tot_50:.2f}")
    print(f"         {'Method':<11} {'dt':>8} {'K_P*dt':>7} {'HarmFac':>7} {'n':>5} {'it':>2}  {'MSD(t=1)':>17}  {'MSD(t=5)':>17}  {'MSD(t=10)':>17}  {'r(t=5)':>7}")
    for key in ["em_50_005", "em_50_0025", "em_50_00125", "em_50_000625",
                "sh_50_005", "sh_50_0025", "sh_50_00125", "sh_50_000625"]:
        r = c6_res[key]
        kpdt = K_palm_50 * r["dt"]
        em_fac = 1.0 / (1.0 - 0.5 * kpdt) if r["method"] == "em" else 1.0 - 0.25 * (kpdt**2)
        m1, s1 = r["msd"][i1], r["msd_se"][i1]
        m5, s5 = r["msd"][i5], r["msd_se"][i5]
        m10, s10 = r["msd"][i10], r["msd_se"][i10]
        print(f"         {r['method']:<11} {r['dt']:8.6f} {kpdt:7.4f} {em_fac:7.4f} {r['n_traj']:5d} {r['n_iter']:2d}  "
              f"{m1:.5f}+/-{s1:.5f}  {m5:.5f}+/-{s5:.5f}  {m10:.5f}+/-{s10:.5f}  {m5/twoA_50:7.4f}")

    # Verify EM O(dt) discretization inflation diagnosis & Strang-Heun dt convergence
    em_coarse = c6_res["em_50_005"]
    em_fine = c6_res["em_50_000625"]
    sh_fine = c6_res["sh_50_000625"]
    assert em_coarse["msd"][i5] / twoA_50 > 1.10  # reproduces ~12-16% EM inflation at dt=0.005
    assert abs(em_fine["msd"][i5] - twoA_50) / twoA_50 < 0.06
    assert abs(sc_deep["msd"][i1] - sh_fine["msd"][i1]) < 3.0 * np.hypot(sc_deep["msd_se"][i1], sh_fine["msd_se"][i1])
    assert abs(sc_deep["msd"][i5] - sh_fine["msd"][i5]) < 3.0 * np.hypot(sc_deep["msd_se"][i5], sh_fine["msd_se"][i5])
    assert abs(sc_deep["msd"][i5] - twoA_50) / twoA_50 < 0.06

    print(f"      [Converged Deep Cage: Strang-Heun dt={sc_deep['dt']}, n={sc_deep['n_traj']}, {sc_deep['n_iter']} bath iters]:")
    print(f"        Stationarity: <bU_end>={sc_deep['bU_end']:.2f}+/-{sc_deep['bU_se']:.2f} (exact {sc_deep['bU_ex']:.2f}), "
          f"alpha2(1,5,10)={sc_deep['alpha2'][i1]:+.3f},{sc_deep['alpha2'][i5]:+.3f},{sc_deep['alpha2'][i10]:+.3f}, diff_phi={sc_deep['diff_phi']:.4f}")
    kb = sc_deep["K_bath_t"]
    miw, a2iw, ne = sc_deep["msd_inwell"], sc_deep["alpha2_inwell"], sc_deep["n_esc"]
    print(f"        SC Prony bath K_bath(1,5,10)={kb[0]:.2f}, {kb[1]:.2f}, {kb[2]:.2f} (replica K_Palm={K_palm_50:.2f})")
    print(f"        Rare 1D barrier excursions (|dx|>1.0, >4.3*sig_cage): "
          f"t=1: {ne[i1][0]}/{ne[i1][1]}, t=5: {ne[i5][0]}/{ne[i5][1]}, t=10: {ne[i10][0]}/{ne[i10][1]}")
    print(f"        Intra-well (|dx|<=1.0, matching 6a-i L_w=1.0): "
          f"MSD(1,5,10)={miw[i1]:.5f}, {miw[i5]:.5f}, {miw[i10]:.5f} | "
          f"alpha2={a2iw[i1]:+.3f}, {a2iw[i5]:+.3f}, {a2iw[i10]:+.3f}")
    assert abs(miw[i10] - twoA_50) / twoA_50 < 0.04
    for it_n, m1, s1, m5, s5, m10, s10, dp in sc_deep["iter_hist"]:
        print(f"        Bath iter {it_n}: MSD(1,5,10)={m1:.5f}+/-{s1:.5f}, {m5:.5f}+/-{s5:.5f}, {m10:.5f}+/-{s10:.5f}, max|dphi|={dp:.4f}")
    for idx_k in probe_idx:
        kk = sc_deep["km"][idx_k]
        fs_1, fs_5, fs_10 = sc_deep["Fs"][i1, idx_k], sc_deep["Fs"][i5, idx_k], sc_deep["Fs"][i10, idx_k]
        fse_1, fse_5, fse_10 = sc_deep["Fs_se"][i1, idx_k], sc_deep["Fs_se"][i5, idx_k], sc_deep["Fs_se"][i10, idx_k]
        ph_1, ph_5, ph_10 = sc_deep["phi"][i1, idx_k], sc_deep["phi"][i5, idx_k], sc_deep["phi"][i10, idx_k]
        pse_5 = sc_deep["phi_se"][i5, idx_k]
        ph_eq3_5 = fs_5 / (1.0 + sc_deep["u_m"][idx_k] * (1.0 - fs_5))
        print(f"        k={kk:.3f}: Fs(1,5,10)={fs_1:.4f}+/-{fse_1:.4f}, {fs_5:.4f}+/-{fse_5:.4f}, {fs_10:.4f}+/-{fse_10:.4f} (Gauss rep {sc_deep['fs_rep'][idx_k]:.4f})")
        print(f"                 phi(1,5,10)={ph_1:.4f}, {ph_5:.4f}+/-{pse_5:.4f}, {ph_10:.4f} (Eq.III from Fs(5)={ph_eq3_5:.4f}, Gauss rep {sc_deep['f_rep'][idx_k]:.4f})")
        assert abs(fs_10 - fs_1) < 0.025
        assert abs(fs_5 - sc_deep["fs_rep"][idx_k]) < 0.015
        assert abs(ph_5 - ph_eq3_5) < 0.005
    assert abs(sc_deep["bU_end"] - sc_deep["bU_ex"]) < 3.5 * sc_deep["bU_se"] + 0.5
    assert abs(sc_deep["msd"][i10] - sc_deep["msd"][i1]) / sc_deep["msd"][i1] < 0.12

    sc_near_c = c6_res["sh_98_005"]
    print(f"      [Near-T_d Crossover T=0.98*T_d, sig2_slow={sc_near['sig2_slow']:.2f}, 2*A_rep={2*sc_near['A_rep']:.5f}, 2/K_Palm={2/sc_near['K_palm']:.5f}]:")
    print(f"        dt=0.0050 (K_P*dt={sc_near['K_palm']*0.005:.4f}): MSD(1,5,10)={sc_near_c['msd'][i1]:.5f}+/-{sc_near_c['msd_se'][i1]:.5f}, "
          f"{sc_near_c['msd'][i5]:.5f}+/-{sc_near_c['msd_se'][i5]:.5f}, {sc_near_c['msd'][i10]:.5f}+/-{sc_near_c['msd_se'][i10]:.5f}")
    print(f"        dt=0.0025 (K_P*dt={sc_near['K_palm']*0.0025:.4f}): MSD(1,5,10)={sc_near['msd'][i1]:.5f}+/-{sc_near['msd_se'][i1]:.5f}, "
          f"{sc_near['msd'][i5]:.5f}+/-{sc_near['msd_se'][i5]:.5f}, {sc_near['msd'][i10]:.5f}+/-{sc_near['msd_se'][i10]:.5f} (NO flat plateau)")
    print(f"        Stationarity: <bU_end>={sc_near['bU_end']:.2f}+/-{sc_near['bU_se']:.2f} (exact {sc_near['bU_ex']:.2f}), "
          f"alpha2(1,5,10)={sc_near['alpha2'][i1]:+.3f},{sc_near['alpha2'][i5]:+.3f},{sc_near['alpha2'][i10]:+.3f}")
    for idx_k in probe_idx:
        kk = sc_near["km"][idx_k]
        print(f"        k={kk:.3f}: Fs(1,5,10)={sc_near['Fs'][i1,idx_k]:.4f}+/-{sc_near['Fs_se'][i1,idx_k]:.4f}, "
              f"{sc_near['Fs'][i5,idx_k]:.4f}+/-{sc_near['Fs_se'][i5,idx_k]:.4f}, "
              f"{sc_near['Fs'][i10,idx_k]:.4f}+/-{sc_near['Fs_se'][i10,idx_k]:.4f} (Gauss rep {sc_near['fs_rep'][idx_k]:.4f}) | "
              f"phi(5)={sc_near['phi'][i5,idx_k]:.4f}+/-{sc_near['phi_se'][i5,idx_k]:.4f} (Gauss rep {sc_near['f_rep'][idx_k]:.4f})")
    assert abs(sc_near["bU_end"] - sc_near["bU_ex"]) < 3.5 * sc_near["bU_se"] + 0.5
    assert sc_near["msd"][i10] > 1.3 * sc_near["msd"][i1]

    # 6b. 1D Exact Bloch-Floquet spectral verification of Theorem 5(a) (Lifson-Jackson bound & ergodic decay across ALL k)
    T1 = 0.98 * c1["T_d"]
    beta1 = 1.0 / T1
    rep1, _ = solve_static_replica_grid(1, rho1, beta1, k1, w1_grid, v1)
    A_rep1 = rep1["A"]
    L = 32.0
    N_grid = 256
    dx = L / N_grid
    k_fft = 2.0 * np.pi * np.fft.rfftfreq(N_grid, d=dx)
    v_fft = gcm_v(k_fft, 1)
    u_fft = beta1 * rho1 * v_fft
    fs_fft = np.exp(-A_rep1 * k_fft**2)
    g_fft = fs_fft / ((1.0 + u_fft) * (1.0 + u_fft * (-np.expm1(-A_rep1 * k_fft**2))))
    P_k = rho1 * ((beta1 * v_fft)**2) * g_fft
    k_probes_bf = np.array([(2.0 * np.pi / L) * (m + 0.5) for m in [6, 10, 15]])  # 1.28, 2.06, 3.04
    t_bf = np.array([1.0, 10.0, 100.0, 1e7])
    n_samples = 20
    rng1 = np.random.default_rng(777)
    Fs_bf = np.zeros((len(t_bf), len(k_probes_bf)))
    idx_ar = np.arange(N_grid)
    bloch_err = None
    D_lj_list = []

    for s in range(n_samples):
        c_rfft = np.zeros(len(k_fft), dtype=complex)
        std_mid = np.sqrt(0.5 * P_k[1:-1] / L) * N_grid
        c_rfft[1:-1] = rng1.normal(0.0, std_mid) + 1j * rng1.normal(0.0, std_mid)
        c_rfft[-1] = rng1.normal(0.0, np.sqrt(P_k[-1] / L) * N_grid)
        bU = np.fft.irfft(c_rfft, n=N_grid)
        bU -= np.mean(bU)
        D_lj = 1.0 / (np.mean(np.exp(0.5 * (bU + np.roll(bU, -1)))) * np.mean(np.exp(-bU)))
        D_lj_list.append(D_lj)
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
        for j, kp in enumerate(k_probes_bf):
            Hk = np.diag(diag).astype(complex)
            ph = np.exp(1j * kp * dx)
            Hk[idx_ar, (idx_ar + 1) % N_grid] = -ph / (dx**2)
            Hk[idx_ar, (idx_ar - 1) % N_grid] = -np.conj(ph) / (dx**2)
            ev, evec = linalg.eigh(Hk)
            ev = np.maximum(ev, 0.0)
            ov2 = np.abs(evec.conj().T @ psi0)**2
            Fs_bf[:, j] += (np.exp(-t_bf[:, None] * ev[None, :]) @ ov2) / n_samples

    print(f"\n  6b. 1D Exact Bloch-Floquet Spectral Check (finite-box L=32 ergodicity & Lifson-Jackson bound, NOT Palm plateau):")
    print(f"      Bloch eigenvalue vs exact Lifson-Jackson D_LJ rel_err = {bloch_err:.2e}, mean D_LJ = {np.mean(D_lj_list):.3e} > e^(-sig2)={np.exp(-rep1['sig2_slow']):.3e}")
    for j, kp in enumerate(k_probes_bf):
        print(f"      k={kp:.2f}: Fs(t=1, 10, 100, 1e7) = {Fs_bf[0,j]:.4f}, {Fs_bf[1,j]:.4f}, {Fs_bf[2,j]:.4f} -> {Fs_bf[3,j]:.4f} (ergodic decay)")
        assert Fs_bf[3, j] < 0.05
    assert bloch_err < 1e-2 and np.mean(D_lj_list) > np.exp(-rep1["sig2_slow"])

    # 6c. 3D Exact-Moment Spherical-Design Palm Static-Bath Proxy (with error bars & dt check)
    p3_deep_2 = c6_res["p3_deep_2"]
    p3_deep_2_f = c6_res["p3_deep_2_f"]
    p3_deep_01 = c6_res["p3_deep_01"]
    p3_esc = c6_res["p3_esc"]

    print(f"\n  6c. 3D Degree-5 Spherical-Design Palm Static-Bath Proxy (Gaussian-replica W_slow; full 3D SC bath open):")
    for label, p3, t_list in [
        ("Deep cage rho=2.0, T=0.95*T_d (dt_fac=0.06)", p3_deep_2, [0.005, 0.02, 0.05, 0.10]),
        ("Deep cage rho=2.0, T=0.95*T_d (dt_fac=0.03, dt-check)", p3_deep_2_f, [0.005, 0.02, 0.05, 0.10]),
        ("Deep cage rho=0.01, T=0.50*T_d", p3_deep_01, [0.1, 0.5, 1.0, 2.0]),
        ("Activated escape rho=0.01, T=0.98*T_d", p3_esc, [0.4, 2.0, 10.0, 40.0]),
    ]:
        s_end = p3["snaps"][t_list[-1]]
        print(f"      [{label}, M={p3['M_tot']}, n={p3['n_traj']}, sig2={p3['sig2_slow']:.2f}]: "
              f"quad err (sig2,K,M4)=({p3['sig2_err']:.1e},{p3['K_err']:.1e},{p3['M4_err']:.1e})")
        print(f"        <bU(0)>={p3['bU_init']:.2f}+/-{p3['bU_init_se']:.2f}, <bU(end)>={s_end['bU']:.2f}+/-{s_end['bU_se']:.2f} (exact {-p3['sig2_slow']:.2f})")
        print(f"        2*A_rep={2*p3['A_rep']:.5e}, 2/K_Palm={2/p3['K_palm']:.5e}, 2*A_pert={2*p3['A_pert']:.5e} "
              f"(ratio A_pert/A_rep={p3['A_pert']/p3['A_rep']:.4f}), alpha2_th={p3['alpha2_th']:.4f}")
        print(f"        k_probes={np.round(p3['k_probes'], 2)}, Gauss rep Fs={np.round(p3['fs_rep'], 4)}")
        for ts in t_list:
            sp = p3["snaps"][ts]
            rat = sp["msd3"] / (2.0 * p3["A_rep"])
            rat_se = sp["msd3_se"] / (2.0 * p3["A_rep"])
            print(f"        t={ts:6.3f}: MSD/3={sp['msd3']:.5e}+/-{sp['msd3_se']:.2e} (ratio {rat:.4f}+/-{rat_se:.4f}), "
                  f"alpha2={sp['a2']:+.3f}, Fs={np.round(sp['fs'], 4)}")
        assert p3["sig2_err"] < 2e-3 and p3["K_err"] < 2e-3 and p3["M4_err"] < 5e-3

    # Verify Theorem 5(c) cancellation in 3D: deep-cage MSD/3 matches 2*A_rep within ~3 sigma (< 8%), and dt-check agrees
    assert abs(p3_deep_2["A_pert"] / p3_deep_2["A_rep"] - 1.0) < 0.01
    assert abs(p3_deep_01["A_pert"] / p3_deep_01["A_rep"] - 1.0) < 0.02
    assert abs(p3_deep_2["snaps"][0.05]["msd3"] / (2.0 * p3_deep_2["A_rep"]) - 1.0) < 0.08
    assert abs(p3_deep_01["snaps"][1.0]["msd3"] / (2.0 * p3_deep_01["A_rep"]) - 1.0) < 0.08
    s_c = p3_deep_2["snaps"][0.05]
    s_f = p3_deep_2_f["snaps"][0.05]
    assert abs(s_c["msd3"] - s_f["msd3"]) < 3.0 * np.hypot(s_c["msd3_se"], s_f["msd3_se"])
    # Verify activated escape at rho=0.01, T=0.98*T_d: continuous growth (no flat plateau) and Deff >> KV bound
    msd_04 = p3_esc["snaps"][0.4]["msd3"]
    msd_10 = p3_esc["snaps"][10.0]["msd3"]
    msd_40 = p3_esc["snaps"][40.0]["msd3"]
    Deff_3d = (msd_40 - msd_10) / (2.0 * (40.0 - 10.0))
    kv_bound = np.exp(-p3_esc["sig2_slow"])
    print(f"      Activated escape check (rho=0.01, T=0.98*T_d): MSD/3 grows {msd_04:.4f} (t=0.4) -> {msd_10:.4f} (t=10) -> {msd_40:.4f} (t=40), "
          f"D_eff/D0={Deff_3d:.3e} >> KV bound {kv_bound:.3e}")
    assert msd_10 > 1.3 * msd_04 and msd_40 > 1.2 * msd_10 and msd_40 > 2.0 * (2.0 * p3_esc["A_rep"]) and p3_esc["snaps"][40.0]["a2"] > 2.0 and Deff_3d > kv_bound

    elapsed = time.time() - t_global
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
