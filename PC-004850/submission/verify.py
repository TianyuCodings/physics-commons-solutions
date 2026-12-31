#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-004850 (Revision Round 2):
Energy partition in single-X-line collisionless magnetic reconnection.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Reproduces:
  - Part 1: Analytical asymmetric + finite-guide-field CV identities, core-tail
    artifact theorems, exact quadrature continuum Maxwell-Juttner reference,
    relativistic bi-Maxwell-Juttner (bMJ) matched-cell null calibration
    (isotropic, ellipsoidal & independent Davidson-Yoon anisotropic, ppc=80/40/20,
    segregated), and side-by-side injected-tail recovery benchmarks (legacy
    non-relativistic 3-velocity estimator vs. relativistic bMJ estimator on c=7,
    theta=0.05 and 0.10 with 5% electrons at 5T, sensitivity curve, and
    relativistic kappa=4 power-law tail).
  - Part 2: 90 charge-conserving 1D3V TSC-Esirkepov relativistic PIC simulations
    with exact 3D Maxwell-Juttner upstream inflows (Lorentz-boosted in the thin
    initial current sheet) across 39 physical and control configurations + 51
    independent-seed replicates, including orthogonal 1D scans varying beta_i at
    fixed beta_e (Scan B3) and varying beta_e at fixed beta_i (Scan B4).
  - Part 3: Multi-seed Welch t-tests, conservation audits, relativistic electron
    re-assessment with per-regime 3-sigma upper limits, and convergence checks.
"""

import json
import os
import sys
import time
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from math import sqrt
import numpy as np
from scipy.special import gammaincc, kve
from scipy.integrate import quad
from scipy import stats
from concurrent.futures import ProcessPoolExecutor

F4_M = float(gammaincc(2.5, 4.0))

# Precomputed exact Maxwell-Juttner energy-temperature table: <gamma - 1>_MJ(theta)
_TH_GRID = np.concatenate([[0.0], np.geomspace(1e-6, 10.0, 2000)])


def _mj_eps_scalar(th):
    if th < 1e-4:
        return 1.5 * th + 1.875 * th**2 - 1.875 * th**3 + (45.0 / 16.0) * th**4
    z = 1.0 / th
    if z > 500.0:
        return 1.5 * th + 1.875 * th**2 - 1.875 * th**3
    return float(kve(1, z) / kve(2, z) + 3.0 * th - 1.0)


_EPS_GRID = np.array([_mj_eps_scalar(t) for t in _TH_GRID])


def theta_from_eps_vec(eps_over_mc2):
    """Vectorized inversion of exact 3D Maxwell-Juttner <gamma - 1>(theta) = eps/(m c^2)."""
    e = np.asarray(eps_over_mc2, dtype=np.float64)
    th = np.interp(e, _EPS_GRID, _TH_GRID)
    high = e > _EPS_GRID[-1]
    if np.any(high):
        th = np.where(high, (e + 1.0) / 3.0, th)
    return th


def sample_mj_p(rng, theta, shape):
    """
    Exact rejection sampler for 3D Maxwell-Juttner dimensionless momentum |u|/c = p/(m c).
    Uses the exact 4-term Gamma-mixture envelope for x = (gamma - 1)/theta:
      (1 + t*x)*sqrt(x*(2 + t*x)) <= (1 + t*x)*sqrt(x)*(sqrt(2) + sqrt(t*x)),
    with acceptance probability sqrt(2 + t*x) / (sqrt(2) + sqrt(t*x)) >= 1/sqrt(2)
    for all theta > 0 and zero grid discretization error.
    """
    n = int(np.prod(shape))
    if theta <= 1e-12:
        return np.zeros(shape)
    t = float(theta)
    c1 = 1.2533141373155001          # sqrt(2) * Gamma(1.5)
    c2 = sqrt(t)                     # sqrt(t) * Gamma(2.0)
    c3 = 1.8799712059732503 * t      # sqrt(2) * t * Gamma(2.5)
    c4 = 2.0 * (t ** 1.5)            # t^(3/2) * Gamma(3.0)
    s = c1 + c2 + c3 + c4
    p1, p2, p3 = c1 / s, c2 / s, c3 / s
    p4 = max(0.0, 1.0 - p1 - p2 - p3)

    out = np.empty(n)
    filled = 0
    s2 = 1.4142135623730951
    while filled < n:
        need = n - filled
        batch = int(need * 1.32) + 32
        k1, k2, k3, k4 = rng.multinomial(batch, [p1, p2, p3, p4])
        parts = []
        if k1:
            parts.append(rng.gamma(1.5, 1.0, k1))
        if k2:
            parts.append(rng.gamma(2.0, 1.0, k2))
        if k3:
            parts.append(rng.gamma(2.5, 1.0, k3))
        if k4:
            parts.append(rng.gamma(3.0, 1.0, k4))
        x = np.concatenate(parts)
        tx = t * x
        acc = np.sqrt(2.0 + tx) / (s2 + np.sqrt(tx))
        keep = x[rng.random(batch) < acc]
        if keep.size >= need:
            rng.shuffle(keep)
            out[filled:n] = keep[:need]
            filled = n
        else:
            out[filled:filled + keep.size] = keep
            filled += keep.size
    rng.shuffle(out)
    return np.sqrt(t * out * (2.0 + t * out)).reshape(shape)


def sample_mj_3vec_per_particle(rng, theta_arr, c_r):
    """Exact vectorized 3D Maxwell-Juttner 4-velocity sampler for per-particle theta array."""
    t = np.asarray(theta_arr, dtype=np.float64)
    N = t.size
    c1 = np.full(N, 1.2533141373155001)
    c2 = np.sqrt(t)
    c3 = 1.8799712059732503 * t
    c4 = 2.0 * (t ** 1.5)
    s = c1 + c2 + c3 + c4
    cdf1 = c1 / s
    cdf2 = (c1 + c2) / s
    cdf3 = (c1 + c2 + c3) / s
    s2 = 1.4142135623730951
    x_out = np.empty(N)
    rem = np.arange(N)
    while rem.size > 0:
        tr = t[rem]
        u = rng.random(rem.size)
        c1r, c2r, c3r = cdf1[rem], cdf2[rem], cdf3[rem]
        xr = np.empty(rem.size)
        m1 = u < c1r
        m2 = (~m1) & (u < c2r)
        m3 = (~m1) & (~m2) & (u < c3r)
        m4 = (~m1) & (~m2) & (~m3)
        if np.any(m1):
            xr[m1] = rng.gamma(1.5, 1.0, int(np.sum(m1)))
        if np.any(m2):
            xr[m2] = rng.gamma(2.0, 1.0, int(np.sum(m2)))
        if np.any(m3):
            xr[m3] = rng.gamma(2.5, 1.0, int(np.sum(m3)))
        if np.any(m4):
            xr[m4] = rng.gamma(3.0, 1.0, int(np.sum(m4)))
        tx = tr * xr
        acc = np.sqrt(2.0 + tx) / (s2 + np.sqrt(tx))
        ok = rng.random(rem.size) < acc
        x_out[rem[ok]] = xr[ok]
        rem = rem[~ok]
    p = np.sqrt(t * x_out * (2.0 + t * x_out)) * c_r
    cos_t = rng.uniform(-1.0, 1.0, N)
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t * cos_t))
    phi = rng.uniform(0.0, 2.0 * np.pi, N)
    return p * sin_t * np.cos(phi), p * sin_t * np.sin(phi), p * cos_t


def detect_workers(n_tasks):
    """Detect effective CPU quota (respecting Linux cgroups and <= 48 cap)."""
    cpus = min(48, os.cpu_count() or 4)
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().strip().split()
            if parts[0] != "max":
                quota = int(parts[0]) / int(parts[1])
                cpus = min(cpus, max(1, int(round(quota))))
    except OSError:
        pass
    return max(1, min(cpus, n_tasks))


# =============================================================================
# PART 1: ANALYTICAL CONTROL-VOLUME & RELATIVISTIC CORE-TAIL CALIBRATION
# =============================================================================

def asymmetric_cv_theory(B1, B2, Bg, n1, n2, Ti1, Te1, Ti2=None, Te2=None):
    """Asymmetric + finite-guide-field + finite-beta CV identities (4*pi=1, m_i=1)."""
    P1 = n1 * (Ti1 + Te1)
    P2 = P1 + 0.5 * (B1**2 - B2**2)
    assert P2 > 0.0, f"Pressure balance violated: P2={P2}"
    if Ti2 is None or Te2 is None:
        f_te = Te1 / (Ti1 + Te1)
        Te2 = (P2 / n2) * f_te
        Ti2 = (P2 / n2) * (1.0 - f_te)
    neff = (n1 * B2 + n2 * B1) / (B1 + B2)
    vA_asym2 = (B1 * B2) / neff
    vA_asym = np.sqrt(vA_asym2)
    w1 = (B2 * n1) / (B2 * n1 + B1 * n2)
    w2 = 1.0 - w1
    Ti_in = w1 * Ti1 + w2 * Ti2
    Te_in = w1 * Te1 + w2 * Te2
    T_in = Ti_in + Te_in
    bg_asym = Bg / np.sqrt(B1 * B2)
    beta1 = 2.0 * P1 / (B1**2)
    beta2 = 2.0 * (n2 * (Ti2 + Te2)) / (B2**2)
    beta_asym = (B1 * beta1 + B2 * beta2) / (B1 + B2)
    b_ratio = max(B1, B2) / min(B1, B2)
    beta_min_side = min(beta1, beta2)
    beta_pb_check = (b_ratio - 1.0) + b_ratio * beta_min_side
    f_Sin_guide = (bg_asym**2) / (1.0 + bg_asym**2)
    r_c_mag = np.sqrt(1.0 + 1.0 / (bg_asym**2 + beta_asym + 1e-30))
    S_net_mag_over_vA2 = 1.0 - (r_c_mag - 1.0) * (bg_asym**2)

    def bimodal_stats(T1, T2):
        Tm = w1 * T1 + w2 * T2
        dK = (w1 * w2 * (T1 - T2)**2) / (Tm**2 + 1e-30)
        f4 = (w1 * T1 * float(gammaincc(2.5, 4.0 * Tm / T1))
              + w2 * T2 * float(gammaincc(2.5, 4.0 * Tm / T2))) / (Tm + 1e-30)
        return dK, f4 - F4_M

    dKi_mix, df4i_mix = bimodal_stats(Ti1, Ti2)
    dKe_mix, df4e_mix = bimodal_stats(Te1, Te2)
    return dict(
        neff=neff, vA_asym=vA_asym, vA_asym2=vA_asym2, w1=w1, w2=w2,
        Ti_in=Ti_in, Te_in=Te_in, T_in=T_in, bg_asym=bg_asym,
        beta1=beta1, beta2=beta2, beta_asym=beta_asym,
        beta_i_asym=2.0 * Ti_in / vA_asym2,
        beta_e_asym=2.0 * Te_in / vA_asym2,
        beta_tot_asym=beta_asym / (1.0 + bg_asym**2),
        beta_pb_lower=b_ratio - 1.0, beta_pb_check=beta_pb_check,
        f_Sin_guide=f_Sin_guide, r_c_mag=r_c_mag,
        S_net_mag_over_vA2=S_net_mag_over_vA2,
        dKi_mix=dKi_mix, df4i_mix=df4i_mix, dKe_mix=dKe_mix, df4e_mix=df4e_mix,
    )


def matched_cell_null_mc_rel(ics, ws, theta_c, alpha_c, m, c_r, M=200, seed=777):
    """
    Calibrates the exact cell-wise relativistic bi-Maxwell-Juttner (bMJ) estimator
    via M independent pure relativistic bi-Maxwell-Juttner realizations placed in the
    identical exhaust cells with identical per-cell counts {n_c}, particle weights {w_j},
    cell anisotropies {alpha_c}, and Bessel-adjusted relativistic temperatures theta_c.
    Each draw is Lorentz-boosted to its own sample CM frame and whitened identically
    to the observed data, automatically capturing both the relativistic Maxwell-Juttner
    phase-space baseline f4_MJ(theta, alpha) and the finite-n_c self-normalization bias.
    Returns (mu_f4_null, sd_f4_null, den_draws, num_draws).
    """
    rng = np.random.default_rng(seed)
    c2 = c_r * c_r
    inv_c2 = 1.0 / c2
    uniq_cells, inv = np.unique(ics, return_inverse=True)
    counts = np.bincount(inv)
    num_tail = np.zeros(M)
    den_tot = np.zeros(M)

    for idx_u, c in enumerate(uniq_cells):
        nc = int(counts[idx_u])
        if nc <= 1:
            continue
        w_c = ws[inv == idx_u]
        W_c = float(np.sum(w_c))
        if W_c <= 0.0:
            continue
        wn = w_c / W_c
        neff = 1.0 / float(np.sum(wn * wn))
        bessel = neff / max(1.0, neff - 1.0)
        th = float(theta_c[c]) * bessel
        al = float(alpha_c[c])
        if th <= 1e-12:
            continue

        # Exact 3D Maxwell-Juttner radial momentum |p| = |u|
        p = sample_mj_p(rng, th, (M, nc)) * c_r
        cos_t = rng.uniform(-1.0, 1.0, (M, nc))
        sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t * cos_t))
        phi = rng.uniform(0.0, 2.0 * np.pi, (M, nc))
        ap = sqrt(3.0 * al / (al + 2.0))
        at = sqrt(3.0 / (al + 2.0))
        u0 = ap * p * cos_t
        u1 = at * p * sin_t * np.cos(phi)
        u2 = at * p * sin_t * np.sin(phi)

        # Boost each realization to its own exact sample CM frame (sum w u' = 0)
        g = np.sqrt(1.0 + (u0 * u0 + u1 * u1 + u2 * u2) * inv_c2)
        Wg = g @ wn
        V0 = (u0 @ wn) / Wg
        V1 = (u1 @ wn) / Wg
        V2v = (u2 @ wn) / Wg
        V2 = V0 * V0 + V1 * V1 + V2v * V2v
        gV = 1.0 / np.sqrt(np.maximum(1e-12, 1.0 - V2 * inv_c2))
        Vdu = V0[:, None] * u0 + V1[:, None] * u1 + V2v[:, None] * u2
        gp = gV[:, None] * (g - Vdu * inv_c2)
        fac = np.where(
            V2[:, None] > 1e-24 * c2,
            ((gV - 1.0) / np.where(V2 > 1e-24 * c2, V2, 1.0))[:, None] * Vdu,
            0.0,
        ) - gV[:, None] * g
        up0 = u0 + fac * V0[:, None]
        up1 = u1 + fac * V1[:, None]
        up2 = u2 + fac * V2v[:, None]

        # Cell-wise relativistic bMJ whitening
        upar2 = up0 * up0
        uperp2 = up1 * up1 + up2 * up2
        Sp = upar2 @ wn
        St = 0.5 * (uperp2 @ wn)
        al_h = np.clip(Sp / (St + 1e-30), 0.02, 50.0)
        ap2_h = (3.0 * al_h / (al_h + 2.0))[:, None]
        at2_h = (3.0 / (al_h + 2.0))[:, None]
        ut2 = upar2 / ap2_h + uperp2 / at2_h
        et_norm = np.maximum(0.0, np.sqrt(1.0 + ut2 * inv_c2) - 1.0)
        th_h = theta_from_eps_vec(et_norm @ wn)
        xi = et_norm / (th_h[:, None] + 1e-30)

        eps_p = m * c2 * np.maximum(0.0, gp - 1.0)
        wes = eps_p * w_c[None, :]
        den_tot += np.sum(wes, axis=1)
        num_tail += np.sum(np.where(xi > 4.0, wes, 0.0), axis=1)

    f4_draws = num_tail / (den_tot + 1e-30)
    return float(np.mean(f4_draws)), float(np.std(f4_draws)), den_tot, num_tail


def _legacy_v3_nonrel_null_mc(ics, ws, Tpar_c, Tperp_c, m, M=150, seed=777):
    """Legacy Round-1 non-relativistic 3-velocity null (retained ONLY for Part-1 regression audit)."""
    rng = np.random.default_rng(seed)
    uniq_cells, inv = np.unique(ics, return_inverse=True)
    counts = np.bincount(inv)
    num_tail = np.zeros(M)
    den_tot = np.zeros(M)
    for idx_u, c in enumerate(uniq_cells):
        nc = int(counts[idx_u])
        if nc <= 1:
            continue
        w_c = ws[inv == idx_u]
        W_c = float(np.sum(w_c))
        if W_c <= 0.0:
            continue
        wn = w_c / W_c
        neff = 1.0 / float(np.sum(wn * wn))
        bessel = neff / max(1.0, neff - 1.0)
        tp = float(Tpar_c[c]) * bessel
        tperp = float(Tperp_c[c]) * bessel
        if tp <= 1e-30 and tperp <= 1e-30:
            continue
        z0 = rng.standard_normal((M, nc)) * np.sqrt(max(tp, 1e-30) / m)
        z1 = rng.standard_normal((M, nc)) * np.sqrt(max(tperp, 1e-30) / m)
        z2 = rng.standard_normal((M, nc)) * np.sqrt(max(tperp, 1e-30) / m)
        vp = z0 - (z0 @ wn)[:, None]
        v1 = z1 - (z1 @ wn)[:, None]
        v2 = z2 - (z2 @ wn)[:, None]
        vp2 = v1 * v1 + v2 * v2
        es = 0.5 * m * (vp * vp + vp2)
        tp_hat = m * ((vp * vp) @ wn)
        tperp_hat = 0.5 * m * (vp2 @ wn)
        xi = 0.5 * m * (vp * vp) / (tp_hat[:, None] + 1e-30) + 0.5 * m * vp2 / (tperp_hat[:, None] + 1e-30)
        wes = es * w_c[None, :]
        den_tot += np.sum(wes, axis=1)
        num_tail += np.sum(np.where(xi > 4.0, wes, 0.0), axis=1)
    df4_draws = num_tail / (den_tot + 1e-30) - F4_M
    return float(np.mean(df4_draws)), float(np.std(df4_draws)), den_tot, num_tail


def _legacy_v3_eval_sep(y, ux, uy, uz, w_p, tag, m, c_r, dy, Ny, ex_lo, ex_hi, bx_c, by_c, bz_c, mc_M=150, seed=100):
    """Legacy Round-1 3-velocity non-relativistic Level-3 estimator (for Part-1 side-by-side audit)."""
    inv_c2 = 1.0 / (c_r * c_r)
    g = np.sqrt(1.0 + (ux * ux + uy * uy + uz * uz) * inv_c2)
    vx, vy, vz = ux / g, uy / g, uz / g
    ic = np.floor(y / dy).astype(np.int32) % Ny
    m_ex = (y >= ex_lo * dy) & (y < ex_hi * dy)
    U_tot = 0.0
    df4_w = 0.0
    mc_num = np.zeros(mc_M)
    mc_den = np.zeros(mc_M)
    for k, tg in enumerate([1, 2]):
        mk = m_ex & (tag == tg)
        ws = w_p[mk]; ics = ic[mk]
        ns_sub = np.bincount(ics, weights=ws, minlength=Ny) + 1e-30
        Vxs = np.bincount(ics, weights=ws * vx[mk], minlength=Ny) / ns_sub
        Vys = np.bincount(ics, weights=ws * vy[mk], minlength=Ny) / ns_sub
        Vzs = np.bincount(ics, weights=ws * vz[mk], minlength=Ny) / ns_sub
        wx = vx[mk] - Vxs[ics]; wy = vy[mk] - Vys[ics]; wz = vz[mk] - Vzs[ics]
        vp = wx * bx_c[ics] + wy * by_c[ics] + wz * bz_c[ics]
        vp2 = np.maximum(0.0, wx * wx + wy * wy + wz * wz - vp * vp)
        es = 0.5 * m * (vp * vp + vp2)
        U_o = float(np.sum(ws * es))
        Tp = m * np.bincount(ics, weights=ws * vp * vp, minlength=Ny) / ns_sub
        Tt = 0.5 * m * np.bincount(ics, weights=ws * vp2, minlength=Ny) / ns_sub
        xi = 0.5 * m * vp * vp / (Tp[ics] + 1e-30) + 0.5 * m * vp2 / (Tt[ics] + 1e-30)
        df4_raw = float(np.sum(ws[xi > 4.0] * es[xi > 4.0]) / (U_o + 1e-30)) - F4_M
        bias, _, den, num = _legacy_v3_nonrel_null_mc(ics, ws, Tp, Tt, m, M=mc_M, seed=seed + k)
        U_tot += U_o
        df4_w += U_o * (df4_raw - bias)
        mc_num += num
        mc_den += den
    df4_sep = df4_w / (U_tot + 1e-30)
    sd_sep = float(np.std(mc_num / (mc_den + 1e-30) - F4_M))
    return df4_sep, sd_sep, (df4_sep > 3.0 * sd_sep)


def analyze_snapshot(y, ux, uy, uz, w_p, tag, m, c_r, dy, Ny, iL, iR, Bx_a, Bz_a, Bn, y0,
                     mc_M=200, mc_seed=777, run_mc=True, need_inf_mc=True):
    """
    Computes convex relativistic bulk/internal split inside CV [iL, iR)
    plus the exact relativistic bi-Maxwell-Juttner (bMJ) 4-level core-tail
    decomposition on the contiguous exhaust window for BOTH ions and electrons:
      Level 0: f4_iso      (exhaust-averaged isotropic relativistic MJ)
      Level 1: f4_loc      (cell-wise isotropic relativistic MJ)
      Level 2: df4_bmj     (cell-wise anisotropic relativistic bMJ excess,
                            bias-calibrated against matched-cell exact bMJ MC null)
      Level 3: df4_bmj_sep (origin-separated side-1/side-2 local relativistic bMJ excess,
                            bias-calibrated against matched-cell exact bMJ MC null).
    Reduces smoothly to the exact non-relativistic bi-Maxwellian estimator as theta -> 0,
    eliminates relativistic |v|<c compression bias and Gaussian-null false positives,
    and provides calibrated 3-sigma detection floors / upper limits on U_NT.
    """
    inv_dy = 1.0 / dy
    c2 = c_r * c_r
    inv_c2 = 1.0 / c2
    g = np.sqrt(1.0 + (ux * ux + uy * uy + uz * uz) * inv_c2)
    inv_g = 1.0 / g
    vx = ux * inv_g
    vy = uy * inv_g
    vz = uz * inv_g
    eps_lab = m * (g - 1.0) * c2

    ic = np.floor(y * inv_dy).astype(np.int32) % Ny
    ns = np.bincount(ic, weights=w_p, minlength=Ny) * inv_dy
    inv_nw = 1.0 / (ns * dy + 1e-30)
    Vx = np.bincount(ic, weights=w_p * vx, minlength=Ny) * inv_nw
    Vy = np.bincount(ic, weights=w_p * vy, minlength=Ny) * inv_nw
    Vz = np.bincount(ic, weights=w_p * vz, minlength=Ny) * inv_nw

    V2 = Vx * Vx + Vy * Vy + Vz * Vz
    gV = 1.0 / np.sqrt(np.maximum(1e-12, 1.0 - V2 * inv_c2))
    e_bulk = m * (gV - 1.0) * c2

    c_sl = slice(iL, iR)
    yL = iL * dy
    yR = iR * dy
    m_cv = (y >= yL) & (y < yR)
    U_tot_cv = float(np.sum(w_p[m_cv] * eps_lab[m_cv]))
    K_tot_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl]) * dy)
    K_x_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl] * (Vx[c_sl]**2 / (V2[c_sl] + 1e-30))) * dy)
    K_z_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl] * (Vz[c_sl]**2 / (V2[c_sl] + 1e-30))) * dy)
    U_int_cv = U_tot_cv - K_tot_cv

    # Contiguous exhaust window inside CV: 3-cell-smoothed |Vx| > 0.20 * max(|Vx_sm|)
    Vx_cv = np.abs(Vx[iL:iR])
    Vx_max = float(np.max(Vx_cv))
    Vx_sm = np.convolve(Vx_cv, [0.25, 0.5, 0.25], mode='same')
    Vx_sm_max = float(np.max(Vx_sm))
    above = Vx_sm > 0.20 * Vx_sm_max
    if not np.any(above):
        lo_rel, hi_rel = 0, iR - iL - 1
    else:
        pk = int(np.argmax(Vx_sm))
        lo_rel = pk
        while lo_rel > 0 and above[lo_rel - 1]:
            lo_rel -= 1
        hi_rel = pk
        while hi_rel < len(above) - 1 and above[hi_rel + 1]:
            hi_rel += 1
    y_lo = (iL + lo_rel) * dy
    y_hi = (iL + hi_rel + 1) * dy

    Bxc = 0.5 * (Bx_a + np.roll(Bx_a, -1))
    Bzc = 0.5 * (Bz_a + np.roll(Bz_a, -1))
    Bmag = np.sqrt(Bxc**2 + Bn**2 + Bzc**2) + 1e-30
    bx_c = Bxc / Bmag
    by_c = Bn / Bmag
    bz_c = Bzc / Bmag

    def subset_metrics(mask_sub, s_off=0, do_mc=True):
        if not np.any(mask_sub):
            z = np.zeros(mc_M)
            return dict(
                U_ex=0.0, U_NT_bm=0.0, N=0,
                f4_obs=0.0, mu_null=0.0, df4_bm=0.0, sd=0.0,
                f4_loc=0.0, f4_iso=0.0, K_par=3.0, K_perp=2.0,
                theta_eff=0.0, aniso=1.0, W=0.0, den=z, num=z,
            )
        ws = w_p[mask_sub]
        ics = ic[mask_sub]
        uxs = ux[mask_sub]; uys = uy[mask_sub]; uzs = uz[mask_sub]
        gs = g[mask_sub]
        W = float(np.sum(ws)) + 1e-30

        # Exact cell center-of-momentum Lorentz boost (sum w u' = 0 identically)
        Wg_c = np.bincount(ics, weights=ws * gs, minlength=Ny) + 1e-30
        Vxc = np.bincount(ics, weights=ws * uxs, minlength=Ny) / Wg_c
        Vyc = np.bincount(ics, weights=ws * uys, minlength=Ny) / Wg_c
        Vzc = np.bincount(ics, weights=ws * uzs, minlength=Ny) / Wg_c
        Vx_p = Vxc[ics]; Vy_p = Vyc[ics]; Vz_p = Vzc[ics]
        V2_p = Vx_p * Vx_p + Vy_p * Vy_p + Vz_p * Vz_p
        gV_p = 1.0 / np.sqrt(np.maximum(1e-12, 1.0 - V2_p * inv_c2))
        Vdu = Vx_p * uxs + Vy_p * uys + Vz_p * uzs
        gp = gV_p * (gs - Vdu * inv_c2)
        fac = np.where(
            V2_p > 1e-24 * c2,
            ((gV_p - 1.0) / np.where(V2_p > 1e-24 * c2, V2_p, 1.0)) * Vdu,
            0.0,
        ) - gV_p * gs
        upx = uxs + fac * Vx_p
        upy = uys + fac * Vy_p
        upz = uzs + fac * Vz_p

        # Local magnetic-field projection and relativistic kinetic energy
        upar = upx * bx_c[ics] + upy * by_c[ics] + upz * bz_c[ics]
        uperp2 = np.maximum(0.0, upx * upx + upy * upy + upz * upz - upar * upar)
        eps_norm = np.maximum(0.0, gp - 1.0)
        eps_p = m * c2 * eps_norm
        U_ex = float(np.sum(ws * eps_p))

        # Cell-wise anisotropy and ellipsoidal bMJ whitening
        W_c = np.bincount(ics, weights=ws, minlength=Ny) + 1e-30
        S_par_c = np.bincount(ics, weights=ws * upar * upar, minlength=Ny) / W_c
        S_perp_c = 0.5 * np.bincount(ics, weights=ws * uperp2, minlength=Ny) / W_c
        alpha_c = np.clip(S_par_c / (S_perp_c + 1e-30), 0.02, 50.0)
        a_par2 = 3.0 * alpha_c / (alpha_c + 2.0)
        a_perp2 = 3.0 / (alpha_c + 2.0)

        utilde2 = (upar * upar) / a_par2[ics] + uperp2 / a_perp2[ics]
        et_norm = np.maximum(0.0, np.sqrt(1.0 + utilde2 * inv_c2) - 1.0)
        mean_et_c = np.bincount(ics, weights=ws * et_norm, minlength=Ny) / W_c
        theta_c = theta_from_eps_vec(mean_et_c)

        # Level 2/3 whitened coordinate, plus Level 1 (local iso) and Level 0 (global iso)
        xi_bmj = et_norm / (theta_c[ics] + 1e-30)
        mean_en_c = np.bincount(ics, weights=ws * eps_norm, minlength=Ny) / W_c
        th_iso_c = theta_from_eps_vec(mean_en_c)
        xi_loc = eps_norm / (th_iso_c[ics] + 1e-30)
        th_iso_g = float(theta_from_eps_vec(np.sum(ws * eps_norm) / W))
        xi_iso = eps_norm / (th_iso_g + 1e-30)

        f4_obs = float(np.sum(ws[xi_bmj > 4.0] * eps_p[xi_bmj > 4.0]) / (U_ex + 1e-30))
        f4_loc = float(np.sum(ws[xi_loc > 4.0] * eps_p[xi_loc > 4.0]) / (U_ex + 1e-30))
        f4_iso = float(np.sum(ws[xi_iso > 4.0] * eps_p[xi_iso > 4.0]) / (U_ex + 1e-30))

        # Cell-normalized rest-frame 4-velocity kurtoses
        up_n = upar / np.sqrt(S_par_c[ics] + 1e-30)
        K_par = float(np.sum(ws * up_n**4) / W)
        ut_n = uperp2 / (2.0 * S_perp_c[ics] + 1e-30)
        K_perp = float(np.sum(ws * ut_n**2) / W)
        theta_eff = float(np.sum(ws * theta_c[ics]) / W)
        aniso = float(np.sum(ws * upar * upar) / (0.5 * np.sum(ws * uperp2) + 1e-30))

        if do_mc:
            mu_null, sd, den, num = matched_cell_null_mc_rel(
                ics, ws, theta_c, alpha_c, m=m, c_r=c_r, M=mc_M, seed=mc_seed + s_off
            )
            df4_bm = f4_obs - mu_null
            U_NT_bm = (df4_bm * U_ex) if (df4_bm > 3.0 * sd) else 0.0
        else:
            mu_null, sd, df4_bm, U_NT_bm = 0.0, 0.0, 0.0, 0.0
            den = np.zeros(mc_M)
            num = np.zeros(mc_M)
        return dict(
            U_ex=U_ex, U_NT_bm=U_NT_bm, N=int(np.sum(mask_sub)),
            f4_obs=f4_obs, mu_null=mu_null, df4_bm=df4_bm, sd=sd,
            f4_loc=f4_loc, f4_iso=f4_iso, K_par=K_par, K_perp=K_perp,
            theta_eff=theta_eff, aniso=aniso, W=W, den=den, num=num,
        )

    m_ex = (y >= y_lo) & (y < y_hi)
    m_s1 = m_ex & (tag == 1)
    m_s2 = m_ex & (tag == 2)
    m_inf = m_s1 | m_s2

    if not run_mc:
        return dict(
            U_tot=U_tot_cv, K_tot=K_tot_cv, K_x=K_x_cv, K_z=K_z_cv, U_int=U_int_cv,
            Vx_max=Vx_max, ex_width=float(y_hi - y_lo), n_ex_cells=int(hi_rel - lo_rel + 1),
        )

    st_inf = subset_metrics(m_inf, s_off=1, do_mc=need_inf_mc)
    st_s1 = subset_metrics(m_s1, s_off=2, do_mc=True)
    st_s2 = subset_metrics(m_s2, s_off=3, do_mc=True)

    U_sep_tot = st_s1['U_ex'] + st_s2['U_ex'] + 1e-30
    f4_sep_obs = (st_s1['U_ex'] * st_s1['f4_obs'] + st_s2['U_ex'] * st_s2['f4_obs']) / U_sep_tot
    sep_draws = (st_s1['num'] + st_s2['num']) / (st_s1['den'] + st_s2['den'] + 1e-30)
    mu_sep = float(np.mean(sep_draws))
    sd_sep = float(np.std(sep_draws))
    df4_sep_corr = f4_sep_obs - mu_sep
    U_NT_sep = (df4_sep_corr * (st_s1['U_ex'] + st_s2['U_ex'])) if (df4_sep_corr > 3.0 * sd_sep) else 0.0
    # Conservative 3-sigma upper bound on nonthermal energy inside exhaust when below threshold
    U_NT_ul3 = (max(0.0, df4_sep_corr) + 3.0 * sd_sep) * (st_s1['U_ex'] + st_s2['U_ex'])
    U_NT_floor3 = (3.0 * sd_sep) * (st_s1['U_ex'] + st_s2['U_ex'])

    for d in (st_inf, st_s1, st_s2):
        d.pop('den', None)
        d.pop('num', None)

    W_all = float(np.sum(w_p[m_ex])) + 1e-30
    W1 = st_s1['W']
    W2 = st_s2['W']
    f_sheet = 1.0 - (W1 + W2) / W_all
    w1_ex = W1 / (W1 + W2 + 1e-30)
    y1_mean = float(np.sum(w_p[m_s1] * (y[m_s1] - y0)) / (W1 + 1e-30))
    y2_mean = float(np.sum(w_p[m_s2] * (y[m_s2] - y0)) / (W2 + 1e-30))
    seg = abs(y2_mean - y1_mean) / (0.5 * (y_hi - y_lo) + 1e-30)

    return dict(
        U_tot=U_tot_cv, K_tot=K_tot_cv, K_x=K_x_cv, K_z=K_z_cv, U_int=U_int_cv,
        Vx_max=Vx_max, ex_width=float(y_hi - y_lo), n_ex_cells=int(hi_rel - lo_rel + 1),
        f_sheet=f_sheet, w1_ex=w1_ex, seg=seg, theta_eff=st_inf['theta_eff'],
        inf=st_inf, s1=st_s1, s2=st_s2,
        f4_sep_obs=f4_sep_obs, mu_sep=mu_sep, sd_sep=sd_sep,
        df4_bm_sep=df4_sep_corr, U_NT_bm_sep=U_NT_sep,
        U_NT_ul3=U_NT_ul3, U_NT_floor3=U_NT_floor3,
    )


def _sample_dy_aniso_bmj(rng, N, c_r, theta, alpha):
    """Exact rejection sampler for independent Davidson-Yoon (2007) relativistic bMJ."""
    th_perp = 3.0 * theta / (alpha + 2.0)
    th_par = alpha * th_perp
    th_max = max(th_par, th_perp)
    out_par = np.empty(N); out_u1 = np.empty(N); out_u2 = np.empty(N)
    filled = 0
    while filled < N:
        need = N - filled
        batch = max(need * 3, 4096)
        p = sample_mj_p(rng, th_max, (batch,))
        ct = rng.uniform(-1.0, 1.0, batch)
        st = np.sqrt(np.maximum(0.0, 1.0 - ct * ct))
        phi = rng.uniform(0.0, 2.0 * np.pi, batch)
        pp = p * ct; pt = p * st
        g = np.sqrt(1.0 + p * p); gpar = np.sqrt(1.0 + pp * pp)
        log_acc = (-(gpar - 1.0) / th_par - (g - gpar) / th_perp) + (g - 1.0) / th_max
        ok = np.log(rng.random(batch)) < log_acc
        k = int(np.sum(ok))
        if k == 0:
            continue
        take = min(k, need)
        idx = np.flatnonzero(ok)[:take]
        out_par[filled:filled + take] = pp[idx] * c_r
        out_u1[filled:filled + take] = pt[idx] * np.cos(phi[idx]) * c_r
        out_u2[filled:filled + take] = pt[idx] * np.sin(phi[idx]) * c_r
        filled += take
    return out_par, out_u1, out_u2


def _sample_rel_kappa(rng, N, c_r, theta_core, kappa, p_max=15.0):
    """3D relativistic kappa distribution f(p) propto (1 + (gamma-1)/((kappa-3/2)*theta))^-(kappa+1)."""
    x_max = (np.sqrt(1.0 + p_max * p_max) - 1.0) / theta_core
    xg = np.concatenate([[0.0], np.geomspace(1e-5, x_max, 8000)])
    pdf = (1.0 + theta_core * xg) * np.sqrt(xg * (2.0 + theta_core * xg)) * (1.0 + xg / (kappa - 1.5)) ** (-(kappa + 1.0))
    cdf = np.zeros_like(xg)
    cdf[1:] = np.cumsum(0.5 * (pdf[:-1] + pdf[1:]) * np.diff(xg))
    cdf /= cdf[-1]
    x = np.interp(rng.random(N), cdf, xg)
    p = np.sqrt(theta_core * x * (2.0 + theta_core * x)) * c_r
    ct = rng.uniform(-1.0, 1.0, N)
    st = np.sqrt(np.maximum(0.0, 1.0 - ct * ct))
    phi = rng.uniform(0.0, 2.0 * np.pi, N)
    return p * ct, p * st * np.cos(phi), p * st * np.sin(phi)


def _cal_one_rel_profile(args):
    """Calibrate new relativistic bMJ estimator (and compare legacy v3) on synthetic exhausts."""
    t_cpu0 = time.process_time()
    if len(args) == 10:
        mode_name, ppc_tot, segregated, theta, tail_frac, tail_mult, alpha, n_tr, seed_base, cmp_old = args
        dist_mode = 'bmj'
    else:
        mode_name, ppc_tot, segregated, theta, tail_frac, tail_mult, alpha, n_tr, seed_base, cmp_old, dist_mode = args
    rng = np.random.default_rng(seed_base)
    Ny = 256; Ly = 56.0; dy = Ly / Ny; iL = int(round(0.05 * Ny)); iR = int(round(0.45 * Ny)); y0 = 0.25 * Ly
    Bx_a = np.ones(Ny) * 0.2; Bz_a = np.ones(Ny) * 0.3; Bn = 0.2
    Bxc = 0.5 * (Bx_a + np.roll(Bx_a, -1)); Bzc = 0.5 * (Bz_a + np.roll(Bz_a, -1))
    Bmag = np.sqrt(Bxc**2 + Bn**2 + Bzc**2)
    bx_c = Bxc / Bmag; by_c = np.full(Ny, Bn) / Bmag; bz_c = Bzc / Bmag
    b = np.array([bx_c[0], by_c[0], bz_c[0]])
    e1 = np.array([-b[1], b[0], 0.0]); e1 /= np.linalg.norm(e1)
    e2 = np.cross(b, e1)

    c_r = 7.0; m_e = 1.0 / 25.0
    Np = Ny * ppc_tot
    cell_idx = np.repeat(np.arange(Ny), ppc_tot)
    w_p = np.full(Np, dy / ppc_tot)
    ex_lo, ex_hi = iL + 20, iR - 20
    ex_cells = (cell_idx >= ex_lo) & (cell_idx < ex_hi)
    Vb = np.where(ex_cells, 0.8, 0.0)
    gV = 1.0 / np.sqrt(1.0 - (Vb / c_r)**2)
    ap = sqrt(3.0 * alpha / (alpha + 2.0))
    at = sqrt(3.0 / (alpha + 2.0))

    f4_obs_l, mu_l, corrs, creds, sds, zs, det = [], [], [], [], [], [], 0
    old_corrs, old_creds, old_det = [], [], 0
    for tr in range(n_tr):
        y = (cell_idx + rng.random(Np)) * dy
        if not segregated:
            tag = rng.choice([1, 2], size=Np).astype(np.int8)
        else:
            frac = np.clip((cell_idx - ex_lo) / max(1, ex_hi - ex_lo - 1), 0.0, 1.0)
            p1 = 0.95 - 0.90 * frac
            tag = np.where(rng.random(Np) < p1, 1, 2).astype(np.int8)
        if dist_mode == 'bmj':
            is_tail = (rng.random(Np) < tail_frac) & ex_cells
            p = np.empty(Np)
            n_c = int(np.sum(~is_tail))
            n_t = int(np.sum(is_tail))
            p[~is_tail] = sample_mj_p(rng, theta, (n_c,)) * c_r
            if n_t > 0:
                p[is_tail] = sample_mj_p(rng, tail_mult * theta, (n_t,)) * c_r
            cos_t = rng.uniform(-1.0, 1.0, Np)
            sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t**2))
            phi = rng.uniform(0.0, 2.0 * np.pi, Np)
            up = ap * p * cos_t; u1 = at * p * sin_t * np.cos(phi); u2 = at * p * sin_t * np.sin(phi)
        elif dist_mode == 'dy':
            up, u1, u2 = _sample_dy_aniso_bmj(rng, Np, c_r, theta, alpha)
        elif dist_mode == 'kappa':
            up, u1, u2 = _sample_rel_kappa(rng, Np, c_r, theta, tail_mult)
        else:
            raise ValueError(dist_mode)
        ux = up * b[0] + u1 * e1[0] + u2 * e2[0]
        uy = up * b[1] + u1 * e1[1] + u2 * e2[1]
        uz = up * b[2] + u1 * e1[2] + u2 * e2[2]
        g0 = np.sqrt(1.0 + (ux * ux + uy * uy + uz * uz) / (c_r * c_r))
        ux = np.where(ex_cells, gV * (ux + g0 * Vb), ux)

        res = analyze_snapshot(y, ux, uy, uz, w_p, tag, m_e, c_r, dy, Ny, iL, iR, Bx_a, Bz_a, Bn, y0,
                               mc_M=150, mc_seed=4000 + seed_base + tr * 11, need_inf_mc=False)
        f4_obs_l.append(res['f4_sep_obs'])
        mu_l.append(res['mu_sep'])
        corrs.append(res['df4_bm_sep'])
        creds.append(res['U_NT_bm_sep'] / (res['s1']['U_ex'] + res['s2']['U_ex'] + 1e-30))
        sds.append(res['sd_sep'])
        zs.append(res['df4_bm_sep'] / (res['sd_sep'] + 1e-30))
        if res['U_NT_bm_sep'] > 0.0:
            det += 1
        if cmp_old:
            odf, _, od = _legacy_v3_eval_sep(y, ux, uy, uz, w_p, tag, m_e, c_r, dy, Ny, ex_lo, ex_hi,
                                             bx_c, by_c, bz_c, mc_M=150, seed=8000 + seed_base + tr * 7)
            old_corrs.append(odf)
            old_creds.append(odf if od else 0.0)
            if od:
                old_det += 1

    cor_m, cor_s = float(np.mean(corrs)), float(np.std(corrs))
    se_m = cor_s / np.sqrt(n_tr)
    return dict(
        name=mode_name, dist_mode=dist_mode, ppc=ppc_tot, theta=theta, tail_frac=tail_frac,
        tail_mult=tail_mult, alpha=alpha, n_tr=n_tr,
        f4_obs=float(np.mean(f4_obs_l)), mu_null=float(np.mean(mu_l)),
        cor_m=cor_m, cor_s=cor_s, se_m=se_m, cred_m=float(np.mean(creds)), sd_mc=float(np.mean(sds)),
        z_m=float(np.mean(zs)), z_sd=float(np.std(zs)), det=det,
        cmp_old=cmp_old, old_m=float(np.mean(old_corrs)) if cmp_old else 0.0,
        old_cred=float(np.mean(old_creds)) if cmp_old else 0.0, old_det=old_det,
        cpu=time.process_time() - t_cpu0,
    )


def verify_analytical_and_calibration():
    rng = np.random.default_rng(2026)

    # 1. Randomized verification of asymmetric + finite-guide-field CV identities (1000 trials)
    max_err_ident = 0.0
    for _ in range(1000):
        B1 = rng.uniform(0.3, 2.0); B2 = rng.uniform(0.3, 2.0)
        Bg = rng.uniform(0.0, 3.0)
        n1 = rng.uniform(0.2, 5.0); n2 = rng.uniform(0.2, 5.0)
        P1 = max(0.05, 0.5 * (B2**2 - B1**2) + rng.uniform(0.05, 2.0))
        Ti1 = 0.75 * P1 / n1; Te1 = 0.25 * P1 / n1
        th = asymmetric_cv_theory(B1, B2, Bg, n1, n2, Ti1, Te1)

        Ez = 0.13; u1 = Ez / B1; u2 = Ez / B2
        N_fl = n1 * u1 + n2 * u2
        S_rec = u1 * B1**2 + u2 * B2**2
        S_g = (u1 + u2) * Bg**2
        Pi_up = P1 + 0.5 * B1**2
        errs = [
            abs(S_rec / N_fl - th['vA_asym2']) / th['vA_asym2'],
            abs(S_g / (S_rec + S_g) - th['f_Sin_guide']),
            abs((Pi_up - th['neff'] * th['T_in']) - 0.5 * B1 * B2) / Pi_up,
            abs(th['beta_asym'] - 2.0 * th['T_in'] / th['vA_asym2']) / (th['beta_asym'] + 1e-30),
            abs(th['beta_asym'] - th['beta_pb_check']) / (th['beta_asym'] + 1e-30),
        ]
        assert th['beta_asym'] > th['beta_pb_lower']
        max_err_ident = max(max_err_ident, max(errs))
    assert max_err_ident < 1e-13

    # 2. Reduction of magnetized guide-field Poynting bypass to Zhang et al. (2019) as beta -> 0
    max_err_zhang = 0.0
    zhang_rows = []
    for bg in [0.0, 0.3, 1.0 / np.sqrt(3.0), 1.0, 2.0, 5.0]:
        th = asymmetric_cv_theory(1.0, 1.0, bg, 1.0, 1.0, 1e-9, 1e-9)
        Bu = np.sqrt(1.0 + bg**2)
        W_zhang = 1.0 / (1.0 + bg / Bu)
        if bg > 0:
            max_err_zhang = max(max_err_zhang, abs(th['S_net_mag_over_vA2'] - W_zhang))
        f_Kiz = (Bu - bg) * (2.0 * bg - Bu) / (2.0 * Bu**2)
        zhang_rows.append((bg, th['S_net_mag_over_vA2'], W_zhang, f_Kiz))
    assert max_err_zhang < 1e-7
    assert abs(zhang_rows[2][3]) < 1e-14 and zhang_rows[1][3] < 0.0 and zhang_rows[3][3] > 0.0

    # 3. Convex relativistic bulk/internal/enthalpy/heat identity (100 random ensembles)
    max_err_rel = 0.0
    for _ in range(100):
        c_r = 7.0; c2 = c_r * c_r; m = 0.04
        u = rng.normal(0.0, 2.5, (500, 3)) + np.array([1.2, -0.4, 0.7])
        g = np.sqrt(1.0 + np.sum(u**2, axis=1) / c2)
        v = u / g[:, None]
        eps = m * (g - 1.0) * c2
        V = np.mean(v, axis=0)
        gV = 1.0 / np.sqrt(1.0 - np.sum(V**2) / c2)
        e_b = m * (gV - 1.0) * c2
        p_b = m * gV * V
        w = v - V[None, :]
        de_int = eps - e_b - w @ p_b
        assert np.all(de_int >= -1e-12)
        U_tot = np.mean(eps); K_b = e_b; U_int = np.mean(de_int)
        F_y = np.mean(eps * v[:, 1])
        K_y = e_b * V[1]
        H_y = U_int * V[1] + np.mean((w @ p_b) * w[:, 1])
        q_y = np.mean(de_int * w[:, 1])
        max_err_rel = max(max_err_rel, abs(U_tot - (K_b + U_int)) / U_tot,
                          abs(F_y - (K_y + H_y + q_y)) / (abs(F_y) + 1e-12))
    assert max_err_rel < 1e-13

    # 4. Theorem 1 (Bimodal two-temperature mixing artifact on Abova-Volkova et al. 2026 cases)
    av_specs = [
        ('S1',   1.00, 1.00, 0.33, 0.33, 0.750, 0.250, 0.750, 0.250),
        ('ABn1', 0.90, 1.00, 0.43, 0.33, 0.750, 0.250, 0.750, 0.250),
        ('ABn2', 0.75, 1.00, 0.55, 0.33, 0.750, 0.250, 0.750, 0.250),
        ('ABn3', 0.60, 1.00, 0.65, 0.33, 0.750, 0.250, 0.750, 0.250),
        ('ABT1', 0.90, 1.00, 0.33, 0.33, 0.966, 0.322, 0.750, 0.250),
        ('ABT2', 0.75, 1.00, 0.33, 0.33, 1.247, 0.416, 0.750, 0.250),
        ('ABT3', 0.60, 1.00, 0.33, 0.33, 1.477, 0.492, 0.750, 0.250),
        ('AnT1', 1.00, 1.00, 0.44, 0.22, 0.563, 0.188, 1.125, 0.375),
    ]
    av_rows = []
    for name, B1, B2, n1, n2, Ti1, Te1, Ti2, Te2 in av_specs:
        r0 = asymmetric_cv_theory(B1, B2, 0.0, n1, n2, Ti1, Te1, Ti2, Te2)
        r1 = asymmetric_cv_theory(B1, B2, np.sqrt(B1 * B2), n1, n2, Ti1, Te1, Ti2, Te2)
        av_rows.append((name, r0['vA_asym2'], r0['beta_asym'], r0['w1'], Ti1 / Ti2,
                        r0['dKi_mix'], r0['df4i_mix'], r1['S_net_mag_over_vA2']))
    assert abs(av_rows[3][6]) < 1e-12 and av_rows[6][6] > 0.045 and av_rows[7][6] > 0.060

    # 5. Theorem 2 (Pure bi-Maxwellian spurious isotropic >4T excess vs alpha = Tpar/Tperp)
    bm_artifacts = {}
    for alpha in [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0]:
        Teff = (alpha + 2.0) / 3.0; cthr = 4.0 * Teff
        def integrand(u):
            xp = u * u; e_par = alpha * xp
            val = (e_par + 1.0) if e_par >= cthr else np.exp(-(cthr - e_par)) * (cthr + 1.0)
            return (2.0 / np.sqrt(np.pi)) * np.exp(-xp) * val
        num, _ = quad(integrand, 0.0, np.inf, limit=200)
        bm_artifacts[alpha] = num / (1.5 * Teff) - F4_M
    assert abs(bm_artifacts[1.0]) < 1e-12 and bm_artifacts[4.0] > 0.09 and bm_artifacts[6.0] > 0.135

    # 6. Matched-Cell Calibration of Relativistic bMJ analyze_snapshot:
    #    (a) Pure relativistic thermal gases (iso, aniso, ppc=80/40/20, segregated)
    #    (b) Reviewer's exact injected-tail tests (c=7, theta=0.05 & 0.10, 5% at 5T)
    #        plus sensitivity curve (2%@5T, 1%@5T, 5%@3T, aniso 5%@5T), directly
    #        comparing old 3-velocity non-rel estimator vs new relativistic bMJ estimator!
    cal_jobs = [
        # (name, ppc, seg, theta, tail_frac, tail_mult, alpha, n_tr, seed_base, cmp_old)
        ('null_th001_p80',  80, False, 0.001, 0.00, 5.0, 1.0, 16,  100, False),
        ('null_th005_p80',  80, False, 0.050, 0.00, 5.0, 1.0, 16,  200, True),
        ('null_th005_p40',  40, False, 0.050, 0.00, 5.0, 1.0, 16,  300, False),
        ('null_th005_p20',  20, False, 0.050, 0.00, 5.0, 1.0, 16,  400, False),
        ('null_th005_seg',  80, True,  0.050, 0.00, 5.0, 1.0, 16,  500, False),
        ('null_th010_p80',  80, False, 0.100, 0.00, 5.0, 1.0, 16,  600, True),
        ('null_th010_a30',  80, False, 0.100, 0.00, 5.0, 3.0, 16,  700, True),
        ('null_th010_a04',  80, False, 0.100, 0.00, 5.0, 0.4, 16,  800, True),
        ('inj_th005_5p5T',  80, False, 0.050, 0.05, 5.0, 1.0, 20, 1100, True),
        ('inj_th010_5p5T',  80, False, 0.100, 0.05, 5.0, 1.0, 20, 1200, True),
        ('inj_th010_5p5Ta2',80, False, 0.100, 0.05, 5.0, 2.0, 10, 1300, True),
        ('inj_th005_2p5T',  80, False, 0.050, 0.02, 5.0, 1.0, 10, 1400, True),
        ('inj_th010_2p5T',  80, False, 0.100, 0.02, 5.0, 1.0, 10, 1500, True),
        ('inj_th005_1p5T',  80, False, 0.050, 0.01, 5.0, 1.0, 10, 1600, True),
        ('inj_th010_1p5T',  80, False, 0.100, 0.01, 5.0, 1.0, 10, 1700, True),
        ('inj_th005_5p3T',   80, False, 0.050, 0.05, 3.0, 1.0, 10, 1800, True),
        ('inj_th010_5p3T',   80, False, 0.100, 0.05, 3.0, 1.0, 10, 1900, True),
        # Independent anisotropic relativistic bMJ (Davidson-Yoon 2007) & continuous kappa=4 tail checks:
        ('null_DY_th010_a20',80, False, 0.100, 0.00, 5.0, 2.0, 10, 2100, True, 'dy'),
        ('null_DY_th010_a05',80, False, 0.100, 0.00, 5.0, 0.5, 10, 2200, True, 'dy'),
        ('inj_kap4_th010',   80, False, 0.100, 1.00, 4.0, 1.0, 10, 2300, True, 'kappa'),
    ]
    with ProcessPoolExecutor(max_workers=detect_workers(len(cal_jobs))) as ex:
        cal_rows = list(ex.map(_cal_one_rel_profile, cal_jobs))
    cal_map = {r['name']: r for r in cal_rows}
    cal_cpu = sum(r['cpu'] for r in cal_rows)

    # Verify unbiasedness & zero/negligible false positives on ALL 10 pure thermal null profiles
    # (8 ellipsoidal bMJ + 2 independent Davidson-Yoon anisotropic relativistic bMJ)
    null_rows = [r for r in cal_rows if r['tail_frac'] == 0.0]
    for r in null_rows:
        tol = 0.008 if r['dist_mode'] == 'dy' else 0.004
        assert abs(r['cor_m']) < max(tol, 3.0 * r['se_m']), f"Residual bias on {r['name']}: {r['cor_m']}"
        assert r['det'] <= 1, f"Excess false positives on {r['name']}: {r['det']}/{r['n_tr']}"
    # Verify reviewer's exact injected-tail tests: legacy v3 credits 0 (0 det), new bMJ recovers 100%!
    for key in ('inj_th005_5p5T', 'inj_th010_5p5T', 'inj_th010_5p5Ta2'):
        r = cal_map[key]
        assert r['old_det'] == 0 and r['old_cred'] == 0.0, f"Expected legacy v3 to credit 0 on {key}, got {r['old_det']}"
        assert r['det'] == r['n_tr'], f"New bMJ missed injected tail on {key}: {r['det']}/{r['n_tr']}"
        assert r['cor_m'] > 0.095 and r['cred_m'] > 0.095 and r['z_m'] > 10.0
    for key in ('inj_th005_2p5T', 'inj_th010_2p5T', 'inj_th005_5p3T', 'inj_th010_5p3T'):
        r = cal_map[key]
        assert r['det'] == r['n_tr'], f"New bMJ missed 2%@5T / 5%@3T tail on {key}: {r['det']}/{r['n_tr']}"
        assert r['cor_m'] > 0.038 and r['cred_m'] > 0.038
    rk = cal_map['inj_kap4_th010']
    assert rk['det'] == rk['n_tr'] and rk['cor_m'] > 0.15 and rk['cred_m'] > 0.15 and rk['z_m'] > 15.0

    # 7. Exact 1D quadrature continuum Maxwell-Juttner reference f4_MJ(theta) & 5%@5T true energy vs df4
    def _mj_quad_moments(th):
        def pdf(x):
            return (1.0 + th * x) * np.sqrt(x * (2.0 + th * x)) * np.exp(-x)
        Z, _ = quad(pdf, 0.0, np.inf, limit=200)
        E_m, _ = quad(lambda x: th * x * pdf(x), 0.0, np.inf, limit=200)
        E_t, _ = quad(lambda x: th * x * pdf(x), 4.0, np.inf, limit=200)
        return Z, E_m / Z, E_t / E_m

    def _mj_quad_tail(th, eps_cut):
        x_cut = eps_cut / th
        def pdf(x):
            return (1.0 + th * x) * np.sqrt(x * (2.0 + th * x)) * np.exp(-x)
        Z, _ = quad(pdf, 0.0, np.inf, limit=200)
        E_t, _ = quad(lambda x: th * x * pdf(x), x_cut, np.inf, limit=200)
        return E_t / Z

    mj_ref_rows = []
    for theta in [0.001, 0.01, 0.05, 0.10, 0.20]:
        _, Ec, f4_mj = _mj_quad_moments(theta)
        _, Eh, _ = _mj_quad_moments(5.0 * theta)
        E_mix = 0.95 * Ec + 0.05 * Eh
        th_mix = float(theta_from_eps_vec(E_mix))
        eps_cut = 4.0 * th_mix
        f4_mix = (0.95 * _mj_quad_tail(theta, eps_cut) + 0.05 * _mj_quad_tail(5.0 * theta, eps_cut)) / E_mix
        _, _, f4_ref = _mj_quad_moments(th_mix)
        true_hot_E = (0.05 * Eh) / E_mix
        mj_ref_rows.append((theta, f4_mj, f4_mix - f4_ref, true_hot_E))

    return dict(
        max_err_ident=max_err_ident, max_err_zhang=max_err_zhang, max_err_rel=max_err_rel,
        zhang_rows=zhang_rows, av_rows=av_rows, bm_artifacts=bm_artifacts,
        cal_rows=cal_rows, cal_cpu=cal_cpu, mj_ref_rows=mj_ref_rows,
    )


# =============================================================================
# PART 2: CHARGE-CONSERVING TSC-ESIRKEPOV 1D3V RELATIVISTIC PIC ENGINE
# =============================================================================

def run_pic_case(cfg):
    t0_wall = time.perf_counter()
    t0_cpu = time.process_time()
    B1 = float(cfg['B1']); B2 = float(cfg['B2']); Bg = float(cfg['Bg']); Bn = float(cfg['Bn'])
    n1 = float(cfg['n1']); n2 = float(cfg['n2'])
    Ti1 = float(cfg['Ti1']); Te1 = float(cfg['Te1'])
    mi_me = float(cfg.get('mi_me', 25.0))
    c_r = float(cfg.get('c_r', 7.0))
    Ly = float(cfg.get('Ly', 56.0))
    Ny = int(cfg.get('Ny', 256))
    ppc = int(cfg.get('ppc', 80))
    w0 = float(cfg.get('w0', 0.20))
    t1_win = float(cfg.get('t1', 8.0))
    t_end = float(cfg.get('t_end', 28.0))
    seed = int(cfg.get('seed', 42))
    eq_mode = cfg.get('eq_mode', 'ff')
    dt_fac = float(cfg.get('dt_fac', 0.22))
    label = cfg['label']
    base_label = cfg.get('base_label', label)

    rng = np.random.default_rng(seed)
    dy = Ly / Ny; me = 1.0 / mi_me
    inv_dy = 1.0 / dy; c2 = c_r * c_r; inv_c2 = 1.0 / c2

    P1 = n1 * (Ti1 + Te1)
    P2 = P1 + 0.5 * (B1**2 - B2**2)
    assert P2 > 0.0, f"{label}: P2={P2} <= 0"
    if 'Ti2' in cfg and 'Te2' in cfg:
        Ti2, Te2 = float(cfg['Ti2']), float(cfg['Te2'])
    else:
        f_te = Te1 / (Ti1 + Te1)
        Te2 = (P2 / n2) * f_te; Ti2 = (P2 / n2) * (1.0 - f_te)

    th = asymmetric_cv_theory(B1, B2, Bg, n1, n2, Ti1, Te1, Ti2, Te2)
    yc = (np.arange(Ny) + 0.5) * dy; yf = np.arange(Ny) * dy

    def smooth_switch(y):
        return (np.tanh((y - 0.25 * Ly) / w0) - np.tanh((y - 0.75 * Ly) / w0)
                + np.tanh((y - 1.25 * Ly) / w0) - np.tanh((y + 0.25 * Ly) / w0) + 1.0)

    def profiles(y):
        s = smooth_switch(y)
        Bx = 0.5 * (B2 + B1) * s + 0.5 * (B2 - B1)
        B_lin2 = 0.5 * (1.0 - s) * B1**2 + 0.5 * (1.0 + s) * B2**2
        P_bg = 0.5 * (1.0 - s) * P1 + 0.5 * (1.0 + s) * P2
        Ti_bg = 0.5 * (1.0 - s) * Ti1 + 0.5 * (1.0 + s) * Ti2
        Te_bg = 0.5 * (1.0 - s) * Te1 + 0.5 * (1.0 + s) * Te2
        dP_mag = 0.5 * np.maximum(0.0, B_lin2 - Bx**2)
        if eq_mode == 'ff':
            Bz = np.sqrt(Bg**2 + 2.0 * dP_mag)
            n = P_bg / (Ti_bg + Te_bg); Ti, Te = Ti_bg, Te_bg
        elif eq_mode == 'harris':
            Bz = np.full_like(Bx, Bg); P_y = P_bg + dP_mag
            Ti, Te = Ti_bg, Te_bg; n = P_y / (Ti + Te)
        else:
            raise ValueError(eq_mode)
        return Bx, Bz, n, Ti, Te

    Bx_f, Bz_f, _, _, _ = profiles(yf)
    _, _, n_c, Ti_c, Te_c = profiles(yc)
    Jx_eq = (np.roll(Bz_f, -1) - Bz_f) * inv_dy
    Jz_eq = -(np.roll(Bx_f, -1) - Bx_f) * inv_dy

    n_max = float(np.max(n_c))
    B_max = float(np.max(np.sqrt(Bx_f**2 + Bz_f**2 + Bn**2)))
    dt = min(0.45 * dy / c_r, dt_fac / (c_r * np.sqrt(mi_me * n_max)), dt_fac / (mi_me * B_max))
    nsteps = int(np.ceil(t_end / dt))
    dt = t_end / nsteps; inv_dt = 1.0 / dt
    step1 = int(round(t1_win / dt))
    step_mid = int(round(0.5 * (t1_win + t_end) / dt))

    Np = Ny * ppc
    cell_idx = np.repeat(np.arange(Ny), ppc)
    sub = (np.tile(np.arange(ppc), Ny) + rng.random(Np)) / ppc
    yi = (cell_idx + sub) * dy; ye = yi.copy()
    w_p = (n_c[cell_idx] * dy) / ppc
    qw_i = w_p; qw_e = -w_p

    y0 = 0.25 * Ly
    tag = np.full(Np, 3, dtype=np.int8)
    tag[(yi >= 0.0) & (yi < y0 - 3.0 * w0)] = 1
    tag[np.abs(yi - y0) <= 3.0 * w0] = 0
    tag[(yi > y0 + 3.0 * w0) & (yi < 0.5 * Ly)] = 2

    f_curr_i = 0.0 if eq_mode == 'ff' else Ti_c[cell_idx] / (Ti_c[cell_idx] + Te_c[cell_idx])
    vix_0 = f_curr_i * Jx_eq[cell_idx] / n_c[cell_idx]
    viz_0 = f_curr_i * Jz_eq[cell_idx] / n_c[cell_idx]
    vex_0 = -(1.0 - f_curr_i) * Jx_eq[cell_idx] / n_c[cell_idx]
    vez_0 = -(1.0 - f_curr_i) * Jz_eq[cell_idx] / n_c[cell_idx]

    def sample_drifting_mj(T_arr, m_s, vx0, vz0):
        # Exact relativistic Maxwell-Juttner in local rest frame -> exact P = n T & zero initial tail bias
        ux, uy, uz = sample_mj_3vec_per_particle(rng, T_arr / (m_s * c2), c_r)
        vd2 = vx0 * vx0 + vz0 * vz0
        vd2_c = np.minimum(vd2, 0.85 * c2)
        sc = np.sqrt(np.where(vd2 > 0, vd2_c / np.where(vd2 > 0, vd2, 1.0), 1.0))
        vx0 = vx0 * sc; vz0 = vz0 * sc; vd2 = vd2_c
        gd = 1.0 / np.sqrt(1.0 - vd2 * inv_c2)
        gr = np.sqrt(1.0 + (ux * ux + uy * uy + uz * uz) * inv_c2)
        fac = np.where(vd2 > 0, (gd - 1.0) / np.where(vd2 > 0, vd2, 1.0) * (ux * vx0 + uz * vz0), 0.0) + gd * gr
        return ux + fac * vx0, uy, uz + fac * vz0

    ui_x, ui_y, ui_z = sample_drifting_mj(Ti_c[cell_idx], 1.0, vix_0, viz_0)
    ue_x, ue_y, ue_z = sample_drifting_mj(Te_c[cell_idx], me,  vex_0, vez_0)

    Ex = np.zeros(Ny); Ey = np.zeros(Ny); Ez = np.zeros(Ny)
    Bx = Bx_f.copy(); Bz = Bz_f.copy()
    ng = 3; Npad = Ny + 2 * ng
    Ex_p = np.empty(Npad); Ey_p = np.empty(Npad); Ez_p = np.empty(Npad)
    Bx_p = np.empty(Npad); Bz_p = np.empty(Npad)
    Ex_m, Ex_0, Ex_1 = Ex_p[ng - 1:], Ex_p[ng:], Ex_p[ng + 1:]
    Ez_m, Ez_0, Ez_1 = Ez_p[ng - 1:], Ez_p[ng:], Ez_p[ng + 1:]
    Ey_m, Ey_0, Ey_1 = Ey_p[ng - 1:], Ey_p[ng:], Ey_p[ng + 1:]
    Bx_m, Bx_0, Bx_1 = Bx_p[ng - 1:], Bx_p[ng:], Bx_p[ng + 1:]
    Bz_m, Bz_0, Bz_1 = Bz_p[ng - 1:], Bz_p[ng:], Bz_p[ng + 1:]

    # Preallocated work buffers (bit-for-bit identical arithmetic, eliminating per-step mallocs & int32->int64 casts)
    _ex = np.empty(Np); _ey = np.empty(Np); _ez = np.empty(Np)
    _bx = np.empty(Np); _bz = np.empty(Np)
    _b1 = np.empty(Np); _b2 = np.empty(Np); _b3 = np.empty(Np); _tb = np.empty(Np)
    _w0c = np.empty(Np); _wmf = np.empty(Np); _w0f = np.empty(Np); _wpf = np.empty(Np)
    _sf = np.empty(Np); _i0f = np.empty(Np, dtype=np.intp)
    _s0_buf = (np.empty(Np), np.empty(Np))
    _i0_buf = (np.empty(Np, dtype=np.intp), np.empty(Np, dtype=np.intp))
    _k0_buf = (np.empty(Np, dtype=np.intp), np.empty(Np, dtype=np.intp))
    _wm0_buf = (np.empty(Np), np.empty(Np))
    _wp0_buf = (np.empty(Np), np.empty(Np))
    _s1 = np.empty(Np); _d1 = np.empty(Np); _wm1 = np.empty(Np); _wp1 = np.empty(Np)
    _sm = np.empty(Np); _dm = np.empty(Np); _wmm = np.empty(Np); _wm0c = np.empty(Np); _wmp = np.empty(Np)
    _qvx = np.empty(Np); _qvz = np.empty(Np)
    _i1 = np.empty(Np, dtype=np.intp); _km = np.empty(Np, dtype=np.intp)

    def fill_pad(buf, arr):
        buf[ng:ng + Ny] = arr
        buf[:ng] = arr[-ng:]
        buf[ng + Ny:] = arr[:ng]

    def fold_periodic(buf):
        out = buf[ng:ng + Ny].copy()
        out[-ng:] += buf[:ng]
        out[:ng] += buf[ng + Ny:]
        return out

    def interp_and_cache(y, slot=0):
        s0 = _s0_buf[slot]; i0 = _i0_buf[slot]; k0 = _k0_buf[slot]
        wm0 = _wm0_buf[slot]; wp0 = _wp0_buf[slot]
        np.multiply(y, inv_dy, out=s0); np.subtract(s0, 0.5, out=s0)
        np.add(s0, 0.5, out=_sf)
        np.floor(_sf, out=_b1); np.copyto(i0, _b1, casting='unsafe')
        np.subtract(s0, i0, out=_b1)
        np.subtract(0.5, _b1, out=_b2); np.multiply(_b2, _b2, out=_b2); np.multiply(0.5, _b2, out=wm0)
        np.multiply(_b1, _b1, out=_b3); np.subtract(0.75, _b3, out=_w0c)
        np.add(0.5, _b1, out=_b2); np.multiply(_b2, _b2, out=_b2); np.multiply(0.5, _b2, out=wp0)
        np.add(i0, ng, out=k0)
        np.take(Ex_m, i0, out=_tb); np.multiply(wm0, _tb, out=_ex)
        np.take(Ex_0, i0, out=_tb); np.multiply(_w0c, _tb, out=_tb); np.add(_ex, _tb, out=_ex)
        np.take(Ex_1, i0, out=_tb); np.multiply(wp0, _tb, out=_tb); np.add(_ex, _tb, out=_ex)
        np.take(Ez_m, i0, out=_tb); np.multiply(wm0, _tb, out=_ez)
        np.take(Ez_0, i0, out=_tb); np.multiply(_w0c, _tb, out=_tb); np.add(_ez, _tb, out=_ez)
        np.take(Ez_1, i0, out=_tb); np.multiply(wp0, _tb, out=_tb); np.add(_ez, _tb, out=_ez)
        np.add(_sf, 0.5, out=_b1); np.floor(_b1, out=_b1); np.copyto(_i0f, _b1, casting='unsafe')
        np.subtract(_sf, _i0f, out=_b1)
        np.subtract(0.5, _b1, out=_wmf); np.multiply(_wmf, _wmf, out=_wmf); np.multiply(0.5, _wmf, out=_wmf)
        np.multiply(_b1, _b1, out=_b3); np.subtract(0.75, _b3, out=_w0f)
        np.add(0.5, _b1, out=_wpf); np.multiply(_wpf, _wpf, out=_wpf); np.multiply(0.5, _wpf, out=_wpf)
        np.take(Ey_m, _i0f, out=_tb); np.multiply(_wmf, _tb, out=_ey)
        np.take(Ey_0, _i0f, out=_tb); np.multiply(_w0f, _tb, out=_tb); np.add(_ey, _tb, out=_ey)
        np.take(Ey_1, _i0f, out=_tb); np.multiply(_wpf, _tb, out=_tb); np.add(_ey, _tb, out=_ey)
        np.take(Bx_m, _i0f, out=_tb); np.multiply(_wmf, _tb, out=_bx)
        np.take(Bx_0, _i0f, out=_tb); np.multiply(_w0f, _tb, out=_tb); np.add(_bx, _tb, out=_bx)
        np.take(Bx_1, _i0f, out=_tb); np.multiply(_wpf, _tb, out=_tb); np.add(_bx, _tb, out=_bx)
        np.take(Bz_m, _i0f, out=_tb); np.multiply(_wmf, _tb, out=_bz)
        np.take(Bz_0, _i0f, out=_tb); np.multiply(_w0f, _tb, out=_tb); np.add(_bz, _tb, out=_bz)
        np.take(Bz_1, _i0f, out=_tb); np.multiply(_wpf, _tb, out=_tb); np.add(_bz, _tb, out=_bz)
        return _ex, _ey, _ez, _bx, _bz, s0, i0, k0, wm0, wp0

    def boris_push(ux, uy, uz, ex, ey, ez, bx, by, bz, h):
        uxm = ux + h * ex; uym = uy + h * ey; uzm = uz + h * ez
        h_ig = h / np.sqrt(1.0 + (uxm * uxm + uym * uym + uzm * uzm) * inv_c2)
        tx = h_ig * bx; ty = h_ig * by; tz = h_ig * bz
        f2 = 2.0 / (1.0 + tx * tx + ty * ty + tz * tz)
        uxp = uxm + (uym * tz - uzm * ty)
        uyp = uym + (uzm * tx - uxm * tz)
        uzp = uzm + (uxm * ty - uym * tx)
        return (uxm + (uyp * tz - uzp * ty) * f2 + h * ex,
                uym + (uzp * tx - uxp * tz) * f2 + h * ey,
                uzm + (uxp * ty - uyp * tx) * f2 + h * ez)

    def deposit_esirkepov_fast(s0, i0, k0, wm0, wp0, y1, vx, vz, qw):
        np.multiply(y1, inv_dy, out=_s1); np.subtract(_s1, 0.5, out=_s1)
        np.add(_s1, 0.5, out=_b1); np.floor(_b1, out=_b1); np.copyto(_i1, _b1, casting='unsafe')
        np.subtract(_s1, _i1, out=_d1)
        np.subtract(0.5, _d1, out=_b1); np.multiply(_b1, _b1, out=_b1); np.multiply(0.5, _b1, out=_wm1)
        np.add(0.5, _d1, out=_b1); np.multiply(_b1, _b1, out=_b1); np.multiply(0.5, _b1, out=_wp1)
        np.subtract(wm0, _wm1, out=_b1); np.multiply(qw, _b1, out=_b1)
        Jy_p = np.bincount(k0, weights=_b1, minlength=Npad)
        np.subtract(_wp1, wp0, out=_b1); np.multiply(qw, _b1, out=_b1)
        Jy_p[1:] += np.bincount(k0, weights=_b1, minlength=Npad - 1)[:Npad - 1]
        cross = np.flatnonzero(_i1 != i0)
        if cross.size:
            di_c = _i1[cross] - i0[cross]
            kc = k0[cross]; qwc = qw[cross]; wm1c = _wm1[cross]; wp1c = _wp1[cross]
            neg = (di_c == -1); pos = (di_c == 1)
            if np.any(neg):
                kn = kc[neg]; qn = qwc[neg]
                np.add.at(Jy_p, kn - 1, -qn * wm1c[neg])
                np.add.at(Jy_p, kn,      qn * (wp1c[neg] - 1.0 + wm1c[neg]))
                np.add.at(Jy_p, kn + 1, -qn * wp1c[neg])
            if np.any(pos):
                kp = kc[pos]; qp = qwc[pos]
                np.add.at(Jy_p, kp,      qp * wm1c[pos])
                np.add.at(Jy_p, kp + 1,  qp * (1.0 - wm1c[pos] - wp1c[pos]))
                np.add.at(Jy_p, kp + 2,  qp * wp1c[pos])
        np.add(s0, _s1, out=_sm); np.multiply(0.5, _sm, out=_sm)
        np.add(_sm, 0.5, out=_b1); np.floor(_b1, out=_b1); np.copyto(_km, _b1, casting='unsafe')
        np.subtract(_sm, _km, out=_dm)
        np.add(_km, ng, out=_km)
        np.subtract(0.5, _dm, out=_b1); np.multiply(_b1, _b1, out=_b1); np.multiply(0.5, _b1, out=_wmm)
        np.multiply(_dm, _dm, out=_b1); np.subtract(0.75, _b1, out=_wm0c)
        np.add(0.5, _dm, out=_b1); np.multiply(_b1, _b1, out=_b1); np.multiply(0.5, _b1, out=_wmp)
        np.multiply(qw, vx, out=_qvx); np.multiply(qw, vz, out=_qvz)
        np.multiply(_qvx, _wmm, out=_b1); bc_m = np.bincount(_km, weights=_b1, minlength=Npad)
        np.multiply(_qvx, _wm0c, out=_b1); Jx_p = np.bincount(_km, weights=_b1, minlength=Npad)
        Jx_p[:-1] += bc_m[1:]
        np.multiply(_qvx, _wmp, out=_b1); bc_p = np.bincount(_km, weights=_b1, minlength=Npad)
        Jx_p[1:] += bc_p[:-1]
        np.multiply(_qvz, _wmm, out=_b1); bc_m = np.bincount(_km, weights=_b1, minlength=Npad)
        np.multiply(_qvz, _wm0c, out=_b1); Jz_p = np.bincount(_km, weights=_b1, minlength=Npad)
        Jz_p[:-1] += bc_m[1:]
        np.multiply(_qvz, _wmp, out=_b1); bc_p = np.bincount(_km, weights=_b1, minlength=Npad)
        Jz_p[1:] += bc_p[:-1]
        return fold_periodic(Jx_p) * inv_dy, fold_periodic(Jy_p) * inv_dt, fold_periodic(Jz_p) * inv_dy

    def deposit_rho_fast(y, qw):
        s = y * inv_dy - 0.5
        i0 = np.floor(s + 0.5).astype(np.int32)
        d = s - i0; k0 = i0 + ng
        a = 0.5 - d; b = 0.5 + d
        rho_p = (np.bincount(k0 - 1, weights=qw * (0.5 * a * a), minlength=Npad)
               + np.bincount(k0,     weights=qw * (0.75 - d * d), minlength=Npad)
               + np.bincount(k0 + 1, weights=qw * (0.5 * b * b), minlength=Npad))
        return fold_periodic(rho_p) * inv_dy

    z0 = np.zeros(Ny)
    fill_pad(Ex_p, z0); fill_pad(Ey_p, z0); fill_pad(Ez_p, z0)
    fill_pad(Bx_p, Bx); fill_pad(Bz_p, Bz)
    _, _, _, bxi, bzi, *_ = interp_and_cache(yi)
    ui_x, ui_y, ui_z = boris_push(ui_x, ui_y, ui_z, 0.0, 0.0, 0.0, bxi, Bn, bzi, -0.25 * dt)
    _, _, _, bxe, bze, *_ = interp_and_cache(ye)
    ue_x, ue_y, ue_z = boris_push(ue_x, ue_y, ue_z, 0.0, 0.0, 0.0, bxe, Bn, bze, +0.25 * dt / me)

    iL = int(round(0.05 * Ny)); iR = int(round(0.45 * Ny))
    yL = iL * dy; yR = iR * dy
    f_weights = np.zeros(Ny); f_weights[iL + 1:iR] = 1.0; f_weights[iL] = 0.5; f_weights[iR] = 0.5
    c_sl = slice(iL, iR)

    def cv_em_energy(Ex_a, Ey_a, Ez_a, Bx_a, Bz_a):
        return (0.5 * np.sum(f_weights * (Bx_a**2 + Bz_a**2 + Bn**2)) * dy
              + 0.5 * (np.sum(Ex_a[c_sl]**2 + Ez_a[c_sl]**2) + np.sum(f_weights * Ey_a**2)) * dy * inv_c2)

    def face_flux_exact_rel(y, vx, vy, vz, eps, m):
        out = [0.0, 0.0, 0.0]
        for sign, iface in [(-1.0, iL), (+1.0, iR)]:
            lo = (iface - 1) * dy; hi = (iface + 1) * dy
            m_f = (y >= lo) & (y < hi)
            if not np.any(m_f):
                continue
            wf = w_p[m_f]; W = float(np.sum(wf)); n_loc = W / (2.0 * dy)
            vxf = vx[m_f]; vyf = vy[m_f]; vzf = vz[m_f]; ef = eps[m_f]
            Vx = float(np.sum(wf * vxf) / W); Vy = float(np.sum(wf * vyf) / W); Vz = float(np.sum(wf * vzf) / W)
            V2 = Vx * Vx + Vy * Vy + Vz * Vz
            gV = 1.0 / np.sqrt(max(1e-12, 1.0 - V2 * inv_c2))
            e_bulk = m * (gV - 1.0) * c2
            px_b = m * gV * Vx; py_b = m * gV * Vy; pz_b = m * gV * Vz
            wx = vxf - Vx; wy = vyf - Vy; wz = vzf - Vz
            de_int = ef - e_bulk - (px_b * wx + py_b * wy + pz_b * wz)
            u_int = float(np.sum(wf * de_int)) / (2.0 * dy)
            K_y = n_loc * e_bulk * Vy
            H_y = u_int * Vy + float(np.sum(wf * (px_b * wx + py_b * wy + pz_b * wz) * wy)) / (2.0 * dy)
            q_y = float(np.sum(wf * de_int * wy)) / (2.0 * dy)
            out[0] += sign * K_y; out[1] += sign * H_y; out[2] += sign * q_y
        return out[0], out[1], out[2]

    hi_push = 0.5 * dt; he_push = -0.5 * dt / me
    Bx_half = Bx.copy(); Bz_half = Bz.copy()
    ei_prev = (np.sqrt(1.0 + (ui_x**2 + ui_y**2 + ui_z**2) * inv_c2) - 1.0) * c2
    ee_prev = me * (np.sqrt(1.0 + (ue_x**2 + ue_y**2 + ue_z**2) * inv_c2) - 1.0) * c2

    Uem_cv_1 = None; m1_i = None; m1_e = None; mid_rec = None
    cv_Srec_in = 0.0; cv_Sguide_in = 0.0
    cv_Ji_dot_E = 0.0; cv_Je_dot_E = 0.0
    W_boris_i = 0.0; W_boris_e = 0.0
    Phi_part_i = 0.0; Phi_part_e = 0.0
    Phi_Ki = Phi_Hi = Phi_qi = 0.0
    Phi_Ke = Phi_He = Phi_qe = 0.0
    max_gauss = 0.0
    max_gauss_rel = 0.0

    dEz_dy_f = np.empty(Ny); dEx_dy_f = np.empty(Ny)
    dBz_dy_c = np.empty(Ny); dBx_dy_c = np.empty(Ny)

    for step in range(nsteps):
        dEz_dy_f[0] = (Ez[0] - Ez[-1]) * inv_dy; dEz_dy_f[1:] = (Ez[1:] - Ez[:-1]) * inv_dy
        dEx_dy_f[0] = (Ex[0] - Ex[-1]) * inv_dy; dEx_dy_f[1:] = (Ex[1:] - Ex[:-1]) * inv_dy
        Bx_n = Bx_half - 0.5 * dt * dEz_dy_f
        Bz_n = Bz_half + 0.5 * dt * dEx_dy_f

        if step == step1:
            Uem_cv_1 = cv_em_energy(Ex, Ey, Ez, Bx_n, Bz_n)
            m1_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0,
                                    mc_M=200, mc_seed=1000 + seed * 31 + 1, need_inf_mc=False)
            m1_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0,
                                    mc_M=200, mc_seed=1000 + seed * 31 + 2, need_inf_mc=False)
        elif step == step_mid and cfg.get('check_subwin', False):
            Uem_m = cv_em_energy(Ex, Ey, Ez, Bx_n, Bz_n)
            mm_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0,
                                    run_mc=False)
            mm_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0,
                                    run_mc=False)
            mid_rec = dict(
                Uem=Uem_m, Srec=cv_Srec_in, Sguide=cv_Sguide_in, Wi=W_boris_i, We=W_boris_e,
                Phi_Ki=Phi_Ki, Phi_Hi=Phi_Hi, Phi_qi=Phi_qi, Phi_Ke=Phi_Ke, Phi_He=Phi_He, Phi_qe=Phi_qe,
                mi=mm_i, me=mm_e,
            )

        in_win = (step >= step1)
        if in_win:
            in_i_old = (yi >= yL) & (yi < yR)
            in_e_old = (ye >= yL) & (ye < yR)

        fill_pad(Ex_p, Ex); fill_pad(Ey_p, Ey); fill_pad(Ez_p, Ez)
        fill_pad(Bx_p, Bx_n); fill_pad(Bz_p, Bz_n)

        exi, eyi, ezi, bxi, bzi, s0i, i0i, k0i, wm0i, wp0i = interp_and_cache(yi, 0)
        ui_x, ui_y, ui_z = boris_push(ui_x, ui_y, ui_z, exi, eyi, ezi, bxi, Bn, bzi, hi_push)
        exe, eye, eze, bxe, bze, s0e, i0e, k0e, wm0e, wp0e = interp_and_cache(ye, 1)
        ue_x, ue_y, ue_z = boris_push(ue_x, ue_y, ue_z, exe, eye, eze, bxe, Bn, bze, he_push)

        Bx_half_new = Bx_n - 0.5 * dt * dEz_dy_f
        Bz_half_new = Bz_n + 0.5 * dt * dEx_dy_f

        gi = np.sqrt(1.0 + (ui_x * ui_x + ui_y * ui_y + ui_z * ui_z) * inv_c2)
        ge = np.sqrt(1.0 + (ue_x * ue_x + ue_y * ue_y + ue_z * ue_z) * inv_c2)
        inv_gi = 1.0 / gi; inv_ge = 1.0 / ge
        vix = ui_x * inv_gi; viy = ui_y * inv_gi; viz = ui_z * inv_gi
        vex = ue_x * inv_ge; vey = ue_y * inv_ge; vez = ue_z * inv_ge
        if in_win:
            yi_mid = yi + 0.5 * viy * dt
            ye_mid = ye + 0.5 * vey * dt
        yi_new = yi + viy * dt; ye_new = ye + vey * dt

        if in_win:
            ei_new = (gi - 1.0) * c2; ee_new = me * (ge - 1.0) * c2
            W_boris_i += float(np.sum(w_p[in_i_old] * (ei_new[in_i_old] - ei_prev[in_i_old])))
            W_boris_e += float(np.sum(w_p[in_e_old] * (ee_new[in_e_old] - ee_prev[in_e_old])))
        elif step == step1 - 1:
            ei_prev = (gi - 1.0) * c2; ee_prev = me * (ge - 1.0) * c2

        Jxi, Jyi, Jzi = deposit_esirkepov_fast(s0i, i0i, k0i, wm0i, wp0i, yi_new, vix, viz, qw_i)
        Jxe, Jye, Jze = deposit_esirkepov_fast(s0e, i0e, k0e, wm0e, wp0e, ye_new, vex, vez, qw_e)
        Jx = Jxi + Jxe; Jy = Jyi + Jye; Jz = Jzi + Jze

        yi = yi_new; yi[yi >= Ly] -= Ly; yi[yi < 0.0] += Ly
        ye = ye_new; ye[ye >= Ly] -= Ly; ye[ye < 0.0] += Ly

        if in_win:
            in_i_new = (yi >= yL) & (yi < yR)
            in_e_new = (ye >= yL) & (ye < yR)
            ex_i = in_i_old & (~in_i_new); en_i = (~in_i_old) & in_i_new
            ex_e = in_e_old & (~in_e_new); en_e = (~in_e_old) & in_e_new
            Phi_part_i += float(np.sum(w_p[ex_i] * ei_new[ex_i]) - np.sum(w_p[en_i] * ei_new[en_i]))
            Phi_part_e += float(np.sum(w_p[ex_e] * ee_new[ex_e]) - np.sum(w_p[en_e] * ee_new[en_e]))
            dKi, dHi, dqi = face_flux_exact_rel(yi_mid, vix, viy, viz, ei_new, 1.0)
            dKe, dHe, dqe = face_flux_exact_rel(ye_mid, vex, vey, vez, ee_new, me)
            Phi_Ki += dKi * dt; Phi_Hi += dHi * dt; Phi_qi += dqi * dt
            Phi_Ke += dKe * dt; Phi_He += dHe * dt; Phi_qe += dqe * dt
            ei_prev = ei_new; ee_prev = ee_new

        dBz_dy_c[:-1] = (Bz_half_new[1:] - Bz_half_new[:-1]) * inv_dy; dBz_dy_c[-1] = (Bz_half_new[0] - Bz_half_new[-1]) * inv_dy
        dBx_dy_c[:-1] = (Bx_half_new[1:] - Bx_half_new[:-1]) * inv_dy; dBx_dy_c[-1] = (Bx_half_new[0] - Bx_half_new[-1]) * inv_dy
        Ex_new = Ex + dt * c2 * (+dBz_dy_c - Jx)
        Ey_new = Ey + dt * c2 * (-Jy)
        Ez_new = Ez + dt * c2 * (-dBx_dy_c - Jz)

        if in_win:
            Ex_mid = 0.5 * (Ex + Ex_new); Ey_mid = 0.5 * (Ey + Ey_new); Ez_mid = 0.5 * (Ez + Ez_new)
            Srec_L = 0.5 * (Ez_mid[iL - 1] + Ez_mid[iL]) * Bx_half_new[iL]
            Srec_R = 0.5 * (Ez_mid[iR - 1] + Ez_mid[iR]) * Bx_half_new[iR]
            Sg_L   = -0.5 * (Ex_mid[iL - 1] + Ex_mid[iL]) * Bz_half_new[iL]
            Sg_R   = -0.5 * (Ex_mid[iR - 1] + Ex_mid[iR]) * Bz_half_new[iR]
            cv_Srec_in   += -(Srec_R - Srec_L) * dt
            cv_Sguide_in += -(Sg_R - Sg_L) * dt
            cv_Ji_dot_E += (np.sum(Jxi[c_sl] * Ex_mid[c_sl] + Jzi[c_sl] * Ez_mid[c_sl]) + np.sum(f_weights * Jyi * Ey_mid)) * dy * dt
            cv_Je_dot_E += (np.sum(Jxe[c_sl] * Ex_mid[c_sl] + Jze[c_sl] * Ez_mid[c_sl]) + np.sum(f_weights * Jye * Ey_mid)) * dy * dt

        Ex, Ey, Ez = Ex_new, Ey_new, Ez_new
        Bx_half, Bz_half = Bx_half_new, Bz_half_new

        if step == nsteps - 1 or step % max(1, nsteps // 4) == 0:
            rho = deposit_rho_fast(yi, qw_i) + deposit_rho_fast(ye, qw_e)
            divE = (np.roll(Ey, -1) - Ey) * inv_dy
            g_err = float(np.max(np.abs(divE - c2 * rho)))
            max_gauss = max(max_gauss, g_err)
            max_gauss_rel = max(max_gauss_rel, g_err * inv_c2)

    wall = time.perf_counter() - t0_wall
    cpu_t = time.process_time() - t0_cpu
    Bx_end = Bx_half - 0.5 * dt * (Ez - np.roll(Ez, 1)) * inv_dy
    Bz_end = Bz_half + 0.5 * dt * (Ex - np.roll(Ex, 1)) * inv_dy

    Uem_cv_2 = cv_em_energy(Ex, Ey, Ez, Bx_end, Bz_end)
    m2_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_end, Bz_end, Bn, y0,
                            mc_M=200, mc_seed=2000 + seed * 31 + 1)
    m2_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_end, Bz_end, Bn, y0,
                            mc_M=200, mc_seed=2000 + seed * 31 + 2)

    dUem = Uem_cv_2 - Uem_cv_1
    cv_S_in = cv_Srec_in + cv_Sguide_in
    E_f2p = cv_S_in - dUem
    E_jdotE = cv_Ji_dot_E + cv_Je_dot_E

    f_Ki = (m2_i['K_tot'] - m1_i['K_tot'] + Phi_Ki) / E_f2p
    f_Kix = (m2_i['K_x'] - m1_i['K_x']) / E_f2p
    f_Kiz = (m2_i['K_z'] - m1_i['K_z']) / E_f2p
    f_int_i = (m2_i['U_int'] - m1_i['U_int'] + Phi_Hi + Phi_qi) / E_f2p
    f_NT_i = max(0.0, (m2_i['U_NT_bm_sep'] - m1_i['U_NT_bm_sep']) / E_f2p)
    f_th_i = f_int_i - f_NT_i

    f_Ke = (m2_e['K_tot'] - m1_e['K_tot'] + Phi_Ke) / E_f2p
    f_int_e = (m2_e['U_int'] - m1_e['U_int'] + Phi_He + Phi_qe) / E_f2p
    f_NT_e = max(0.0, (m2_e['U_NT_bm_sep'] - m1_e['U_NT_bm_sep']) / E_f2p)
    f_NT_e_ul3 = m2_e['U_NT_ul3'] / E_f2p
    f_NT_e_floor3 = m2_e['U_NT_floor3'] / E_f2p
    f_th_e = f_int_e - f_NT_e

    subwin = None
    if mid_rec is not None:
        E_h1 = (mid_rec['Srec'] + mid_rec['Sguide']) - (mid_rec['Uem'] - Uem_cv_1)
        E_h2 = ((cv_Srec_in - mid_rec['Srec']) + (cv_Sguide_in - mid_rec['Sguide'])) - (Uem_cv_2 - mid_rec['Uem'])
        subwin = dict(
            h1_Wi=mid_rec['Wi'] / E_h1, h2_Wi=(W_boris_i - mid_rec['Wi']) / E_h2,
            h1_Ki=(mid_rec['mi']['K_tot'] - m1_i['K_tot'] + mid_rec['Phi_Ki']) / E_h1,
            h2_Ki=(m2_i['K_tot'] - mid_rec['mi']['K_tot'] + (Phi_Ki - mid_rec['Phi_Ki'])) / E_h2,
            h1_Hi=(mid_rec['mi']['U_int'] - m1_i['U_int'] + mid_rec['Phi_Hi'] + mid_rec['Phi_qi']) / E_h1,
            h2_Hi=(m2_i['U_int'] - mid_rec['mi']['U_int'] + (Phi_Hi - mid_rec['Phi_Hi']) + (Phi_qi - mid_rec['Phi_qi'])) / E_h2,
        )

    cpu_tot = time.process_time() - t0_cpu
    return dict(
        label=label, base_label=base_label, seed=seed, scan=cfg['scan'], wall=wall, cpu=cpu_tot, nsteps=nsteps,
        B1=B1, B2=B2, Bg=Bg, Bn=Bn, n1=n1, n2=n2, Ti1=Ti1, Te1=Te1, Ti2=Ti2, Te2=Te2,
        mi_me=mi_me, c_r=c_r, eq_mode=eq_mode, theory=th,
        max_gauss=max_gauss, max_gauss_rel=max_gauss_rel, E_f2p=E_f2p, Srec_in=cv_Srec_in, Sguide_in=cv_Sguide_in, minus_dUem=-dUem,
        f_Sin_guide_pic=cv_Sguide_in / (cv_S_in + 1e-30),
        poynt_JE_rel=abs(E_f2p - E_jdotE) / (abs(E_f2p) + 1e-30),
        boris_JE_rel=abs(W_boris_i + W_boris_e - E_jdotE) / (abs(E_f2p) + 1e-30),
        tele_i_err=abs((m2_i['U_tot'] - m1_i['U_tot'] + Phi_part_i) - W_boris_i) / (abs(E_f2p) + 1e-30),
        tele_e_err=abs((m2_e['U_tot'] - m1_e['U_tot'] + Phi_part_e) - W_boris_e) / (abs(E_f2p) + 1e-30),
        Wi_frac=W_boris_i / E_f2p, We_frac=W_boris_e / E_f2p,
        f_Ki=f_Ki, f_Kix=f_Kix, f_Kiz=f_Kiz, f_int_i=f_int_i, f_th_i=f_th_i, f_NT_i=f_NT_i,
        f_Ke=f_Ke, f_int_e=f_int_e, f_th_e=f_th_e, f_NT_e=f_NT_e,
        f_NT_e_ul3=f_NT_e_ul3, f_NT_e_floor3=f_NT_e_floor3,
        Phi_Hi_frac=Phi_Hi / E_f2p, Phi_qi_frac=Phi_qi / E_f2p,
        Phi_He_frac=Phi_He / E_f2p, Phi_qe_frac=Phi_qe / E_f2p,
        m2_i=m2_i, m2_e=m2_e, subwin=subwin,
    )


def build_cases():
    base = dict(Bn=0.20, Ly=56.0, Ny=256, ppc=80, w0=0.20, t1=8.0, t_end=28.0, c_r=7.0, eq_mode='ff', dt_fac=0.22)

    # 39 distinct physical/control configurations (seed 42 primary + Scan B3/B4 orthogonal Ti/Te + Scan E controls)
    primary = [
        # Scan A1: Guide field at FIXED beta_r = 0.20 (symmetric, Te = Ti = 0.05)
        dict(**base, scan='A1', label='A1_bg00',       B1=1.0, B2=1.0, Bg=0.00, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**base, scan='A1', label='A1_bg01',       B1=1.0, B2=1.0, Bg=0.10, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**base, scan='A1', label='A1_bg03',       B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05, check_subwin=True),
        dict(**base, scan='A1', label='A1_bg058',      B1=1.0, B2=1.0, Bg=1/np.sqrt(3), n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**base, scan='A1', label='A1_bg10',       B1=1.0, B2=1.0, Bg=1.00, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05, check_subwin=True),
        dict(**base, scan='A1', label='A1_bg20',       B1=1.0, B2=1.0, Bg=2.00, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),

        # Scan A2: Guide field at FIXED TOTAL beta_tot = beta_r / (1 + bg^2) = 0.20
        dict(**base, scan='A2', label='A2_bg10_bt02',  B1=1.0, B2=1.0, Bg=1.00, n1=1.0, n2=1.0, Ti1=0.10, Te1=0.10),
        dict(**base, scan='A2', label='A2_bg20_bt02',  B1=1.0, B2=1.0, Bg=2.00, n1=1.0, n2=1.0, Ti1=0.25, Te1=0.25),

        # Scan B1: Plasma beta scan at Te = Ti (fixed bg=0.30, 0.00, 1.00)
        dict(**base, scan='B1', label='B1_bg03_b004',  B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.01, Te1=0.01),
        dict(**base, scan='B1', label='B1_bg03_b050',  B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.125, Te1=0.125),
        dict(**base, scan='B1', label='B1_bg03_b100',  B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.25, Te1=0.25),
        dict(**base, scan='B1', label='B1_bg03_b200',  B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.50, Te1=0.50),
        dict(**base, scan='B1', label='B1_bg00_b004',  B1=1.0, B2=1.0, Bg=0.00, n1=1.0, n2=1.0, Ti1=0.01, Te1=0.01),
        dict(**base, scan='B1', label='B1_bg00_b100',  B1=1.0, B2=1.0, Bg=0.00, n1=1.0, n2=1.0, Ti1=0.25, Te1=0.25),
        dict(**base, scan='B1', label='B1_bg10_b004',  B1=1.0, B2=1.0, Bg=1.00, n1=1.0, n2=1.0, Ti1=0.01, Te1=0.01),

        # Scan B2: Upstream temperature ratio Te0/Ti0 at FIXED beta_r = 0.20, bg = 0.30
        dict(**base, scan='B2', label='B2_TeTi02',     B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.083333, Te1=0.016667),
        dict(**base, scan='B2', label='B2_TeTi50',     B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.016667, Te1=0.083333),

        # Scan B3 (Revision Round 2, Request #2): Vary Ti (beta_i) at STRICTLY FIXED Te = 0.05 (beta_e = 0.10), bg = 0.30
        dict(**base, scan='B3', label='B3_bi002_be010', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.01, Te1=0.05),
        dict(**base, scan='B3', label='B3_bi050_be010', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.25, Te1=0.05),
        dict(**base, scan='B3', label='B3_bi100_be010', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.50, Te1=0.05),

        # Scan B4 (Revision Round 2, Request #2): Vary Te (beta_e) at STRICTLY FIXED Ti = 0.05 (beta_i = 0.10), bg = 0.30
        dict(**base, scan='B4', label='B4_bi010_be002', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.01),
        dict(**base, scan='B4', label='B4_bi010_be050', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.25),
        dict(**base, scan='B4', label='B4_bi010_be100', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.50),

        # Scan C: Magnetic-field asymmetry (Abova-Volkova et al. 2026 Ti/Te=3 + finite guide field bg_asym=1)
        dict(**base, scan='C',  label='C_S1_bg0',      B1=1.00, B2=1.00, Bg=0.00, n1=1.0000, n2=1.0, Ti1=0.2475, Te1=0.0825, Ti2=0.2475, Te2=0.0825),
        dict(**base, scan='C',  label='C_ABn3_bg0',    B1=0.60, B2=1.00, Bg=0.00, n1=1.9697, n2=1.0, Ti1=0.2475, Te1=0.0825, Ti2=0.2475, Te2=0.0825),
        dict(**base, scan='C',  label='C_ABT3_bg0',    B1=0.60, B2=1.00, Bg=0.00, n1=1.0000, n2=1.0, Ti1=0.4875, Te1=0.1625, Ti2=0.2475, Te2=0.0825),
        dict(**base, scan='C',  label='C_ABn3_bg1',    B1=0.60, B2=1.00, Bg=np.sqrt(0.6), n1=1.9697, n2=1.0, Ti1=0.2475, Te1=0.0825, Ti2=0.2475, Te2=0.0825),
        dict(**base, scan='C',  label='C_ABT3_bg1',    B1=0.60, B2=1.00, Bg=np.sqrt(0.6), n1=1.0000, n2=1.0, Ti1=0.4875, Te1=0.1625, Ti2=0.2475, Te2=0.0825),

        # Scan D: Pure density-temperature asymmetry AnT at FIXED B1=B2=1 & FIXED beta_asym
        dict(**base, scan='D',  label='D_AnT2_bg0',    B1=1.00, B2=1.00, Bg=0.00, n1=2.0, n2=1.0, Ti1=0.12375, Te1=0.04125, Ti2=0.2475, Te2=0.0825),
        dict(**base, scan='D',  label='D_AnT4_bg0',    B1=1.00, B2=1.00, Bg=0.00, n1=4.0, n2=1.0, Ti1=0.061875,Te1=0.020625,Ti2=0.2475, Te2=0.0825),
        dict(**base, scan='D',  label='D_AnT2_bg1',    B1=1.00, B2=1.00, Bg=1.00, n1=2.0, n2=1.0, Ti1=0.12375, Te1=0.04125, Ti2=0.2475, Te2=0.0825),
        dict(**base, scan='D',  label='D_lb_AnT4_bg03',B1=1.00, B2=1.00, Bg=0.30, n1=4.0, n2=1.0, Ti1=0.0125,  Te1=0.0125,  Ti2=0.05,   Te2=0.05),

        # Scan E: Convergence & robustness controls (grid, ppc, seed, Bn, mi/me, Harris, c/v_A=12)
        dict(**{**base, 'Ny': 448}, scan='E', label='E_bg03_Ny448', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'Bn': 0.15, 't1': 10.67, 't_end': 37.33}, scan='E', label='E_bg03_Bn15', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'mi_me': 100.0, 'c_r': 10.0, 'Ny': 240, 'ppc': 75, 't1': 6.0, 't_end': 24.0}, scan='E', label='E_bg03_mime100', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'Ny': 360, 'ppc': 140}, scan='E', label='E_bg20_fine', B1=1.0, B2=1.0, Bg=2.00, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'seed': 99}, scan='E', label='E_bg20_seed99', base_label='A1_bg20', B1=1.0, B2=1.0, Bg=2.00, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'eq_mode': 'harris'}, scan='E', label='E_bg00_b10_har', B1=1.0, B2=1.0, Bg=0.00, n1=1.0, n2=1.0, Ti1=0.25, Te1=0.25),
        dict(**{**base, 'c_r': 12.0}, scan='E', label='E_bg03_cr12', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'c_r': 12.0, 'Ly': 112.0, 'Ny': 512, 'ppc': 80}, scan='E', label='E_b200_cr12', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.50, Te1=0.50),
    ]

    # Multi-seed ensembles across all 24 nonthermal-control regimes (including Scan B3 & B4!)
    extra_seed_plan = {
        'A1_bg00':        [1, 2, 3],
        'A1_bg01':        [1, 2],
        'A1_bg03':        [1, 2, 3, 4],
        'A1_bg058':       [1, 2, 3, 4],
        'A1_bg10':        [1, 2],
        'B1_bg03_b004':   [1, 2],
        'B1_bg00_b004':   [1, 2],
        'B1_bg10_b004':   [1, 2],
        'B1_bg03_b050':   [1, 2],
        'B1_bg03_b100':   [1, 2],
        'B1_bg03_b200':   [1, 2],
        'B2_TeTi02':      [1, 2],
        'B2_TeTi50':      [1, 2],
        'B3_bi002_be010': [1, 2],
        'B3_bi050_be010': [1, 2],
        'B3_bi100_be010': [1, 2],
        'B4_bi010_be002': [1, 2],
        'B4_bi010_be050': [1, 2],
        'B4_bi010_be100': [1, 2],
        'C_ABn3_bg0':     [1, 2],
        'C_ABT3_bg0':     [1, 2],
        'D_AnT4_bg0':     [1],
        'D_lb_AnT4_bg03': [1, 2],
    }

    prim_map = {c['label']: c for c in primary}
    cases = list(primary)
    for base_lb, s_list in extra_seed_plan.items():
        c0 = prim_map[base_lb]
        for s in s_list:
            c_new = dict(c0)
            c_new['seed'] = s
            c_new['check_subwin'] = False
            c_new['base_label'] = base_lb
            c_new['label'] = f"{base_lb}_s{s}"
            cases.append(c_new)
    return cases


def _fmt_nte(f_nt, ul3):
    if f_nt > 0.0:
        return f"{100.0 * f_nt:5.1f}"
    return f"<{100.0 * ul3:4.1f}"


def print_table(title, labels, res_map):
    print(f"\n=== {title} (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===")
    print(f"{'Label':15s} {'bg_a':>4s} {'b_i':>4s} {'b_e':>4s} {'Wi%':>5s} {'We%':>5s} | "
          f"{'Ki%':>5s} {'thi%':>5s} {'NTi%':>4s} {'Ke%':>4s} {'the%':>5s} {'NTe%':>5s} | "
          f"{'PhiHi':>6s} {'Phiqe':>6s} | "
          f"{'I_L2c':>6s} {'I_sepc':>6s} {'E_sepc':>6s} {'z_e':>5s} | "
          f"{'seg':>4s} {'w1ex':>4s} {'Sg_p':>5s}")
    for lb in labels:
        r = res_map[lb]; th = r['theory']; mi = r['m2_i']; me = r['m2_e']
        ze = me['df4_bm_sep'] / (me['sd_sep'] + 1e-30)
        print(f"{lb:15s} {th['bg_asym']:4.2f} {th['beta_i_asym']:4.2f} {th['beta_e_asym']:4.2f} "
              f"{100*r['Wi_frac']:5.1f} {100*r['We_frac']:5.1f} | "
              f"{100*r['f_Ki']:5.1f} {100*r['f_th_i']:5.1f} {100*r['f_NT_i']:4.1f} "
              f"{100*r['f_Ke']:4.1f} {100*r['f_th_e']:5.1f} {_fmt_nte(r['f_NT_e'], r['f_NT_e_ul3']):>5s} | "
              f"{100*r['Phi_Hi_frac']:+6.1f} {100*r['Phi_qe_frac']:+6.1f} | "
              f"{100*mi['inf']['df4_bm']:+6.2f} {100*mi['df4_bm_sep']:+6.2f} "
              f"{100*me['df4_bm_sep']:+6.2f} {ze:+5.1f} | "
              f"{mi['seg']:4.2f} {mi['w1_ex']:4.2f} {r['f_Sin_guide_pic']:5.3f}")


def _to_jsonable(obj):
    if isinstance(obj, dict):
        return {k: _to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating, float)):
        return float(obj)
    if isinstance(obj, (np.integer, int)):
        return int(obj)
    if isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    return obj


def _max_record_diff(live_rec, saved_rec):
    skip = {'wall', 'cpu'}
    max_d = 0.0
    def walk(a, b):
        nonlocal max_d
        if isinstance(a, dict) and isinstance(b, dict):
            for k in a:
                if k in skip:
                    continue
                if k in b:
                    walk(a[k], b[k])
        elif isinstance(a, (int, float, np.number)) and isinstance(b, (int, float, np.number)):
            d = abs(float(a) - float(b))
            if d > max_d:
                max_d = d
    walk(live_rec, saved_rec)
    return max_d


LIVE_CORE_LABELS = (
    'A1_bg00', 'A1_bg03', 'A1_bg10', 'A1_bg20',
    'A2_bg10_bt02',
    'B1_bg03_b004', 'B1_bg03_b100', 'B1_bg03_b200',
    'B2_TeTi02', 'B2_TeTi50',
    'B3_bi002_be010', 'B3_bi050_be010', 'B3_bi100_be010',
    'B4_bi010_be002', 'B4_bi010_be050', 'B4_bi010_be100',
    'C_S1_bg0', 'C_ABn3_bg0',
    'D_AnT4_bg0',
    'E_bg03_cr12',
)


def main():
    full_mode = ('--full' in sys.argv) or ('--generate' in sys.argv)
    gen_mode = ('--generate' in sys.argv)
    data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pic_suite_90_data.json')
    t0 = time.perf_counter()
    print("=" * 112)
    print("PC-004850 VERIFICATION SUITE (REV 2): RELATIVISTIC bMJ CORE-TAIL & ORTHOGONAL beta_i/beta_e PIC SUITE")
    print("=" * 112)

    # --- PART 1: Analytical Theorems & Relativistic bMJ Calibration / Injected-Tail Benchmarks ---
    theo = verify_analytical_and_calibration()
    print("\n[PART 1] Analytical Control-Volume Identities, Core-Tail Theorems & Relativistic bMJ Calibration")
    print(f"  1000-trial random CV identity max relative error : {theo['max_err_ident']:.2e}")
    print(f"  Zhang et al. (2019) beta->0 limit max abs error  : {theo['max_err_zhang']:.2e}")
    print(f"  100-trial convex relativistic decomp max error   : {theo['max_err_rel']:.2e}")
    print(f"  Non-relativistic Maxwellian gammaincc(5/2, 4)    : {100*F4_M:.4f}%")

    print("\n  Theorem 1 (Bimodal mixing artifact on Abova-Volkova et al. 2026 arXiv:2612.00889 cases):")
    print(f"  {'Case':6s} {'vA_as^2':>8s} {'beta_as':>8s} {'w1':>6s} {'T1/T2':>6s} {'dK_mix':>8s} {'df4_mix%':>9s} {'Snet(bg=1)/vA2':>15s}")
    for row in theo['av_rows']:
        print(f"  {row[0]:6s} {row[1]:8.3f} {row[2]:8.3f} {row[3]:6.3f} {row[4]:6.2f} {row[5]:8.4f} {100*row[6]:+9.3f} {row[7]:15.4f}")

    print("\n  Theorem 2 (Pure bi-Maxwellian spurious isotropic >4T excess vs Tpar/Tperp):")
    print("  " + " | ".join(f"a={a:.1f}: {100*v:+.2f}%" for a, v in theo['bm_artifacts'].items()))

    print("\n  Continuum Maxwell-Juttner Reference f4_MJ(theta) & 5%@5T Injected Tail Benchmark (exact 1D quadrature):")
    print(f"  {'theta':>6s} | {'f4_MJ(pure)%':>12s} | {'5%@5T df4_MJ%':>13s} {'true_hot_E%':>12s} {'df4/true_E':>10s}")
    for th_v, f4_p, df4_5, th_e in theo['mj_ref_rows']:
        print(f"  {th_v:6.3f} | {100*f4_p:11.2f}% | {100*df4_5:+12.2f}% {100*th_e:11.2f}% {df4_5/th_e:10.3f}")

    print("\n  Matched-Cell Relativistic bMJ Calibration & Injected-Tail Recovery (c=7, m_e=1/25, 2 origin tags):")
    print(f"  {'Profile':17s} {'ppc':>3s} {'th':>5s} {'al':>3s} | {'f4_obs%':>7s} {'mu_MJ%':>7s} | "
          f"{'bMJ df4% (sd_MC%)':>21s} {'cred_E%':>7s} {'z_mean':>6s} {'bMJ_det':>7s} | {'old_v3%':>8s} {'old_det':>7s}")
    for r in theo['cal_rows']:
        old_s = f"{100*r['old_m']:+7.2f}%" if r['cmp_old'] else "     -- "
        old_d = f"{r['old_det']:2d}/{r['n_tr']:<2d}" if r['cmp_old'] else "  --  "
        print(f"  {r['name']:17s} {r['ppc']:3d} {r['theta']:5.3f} {r['alpha']:3.1f} | "
              f"{100*r['f4_obs']:6.2f}% {100*r['mu_null']:6.2f}% | "
              f"{100*r['cor_m']:+6.2f}+/-{100*r['cor_s']:4.2f}% ({100*r['sd_mc']:4.2f}%) "
              f"{100*r['cred_m']:6.2f}% {r['z_m']:+6.1f} {r['det']:2d}/{r['n_tr']:<2d}   | {old_s:>8s} {old_d:>7s}")

    # --- PART 2: Parallel 1D3V Charge-Conserving PIC Suite ---
    cases = build_cases()
    def est_cost(c):
        n_max = max(c['n1'], c['n2']) * (2.5 if c.get('eq_mode', 'ff') == 'harris' else 1.0)
        B_max = np.sqrt(max(c['B1'], c['B2'])**2 + c['Bg']**2 + c['Bn']**2)
        dtf = c.get('dt_fac', 0.22)
        dt = min(0.45 * (c['Ly'] / c['Ny']) / c['c_r'],
                 dtf / (c['c_r'] * np.sqrt(c.get('mi_me', 25.0) * n_max)),
                 dtf / (c.get('mi_me', 25.0) * B_max))
        return (c['Ny'] * c['ppc']) * (c['t_end'] / dt)
    ordered = sorted(cases, key=est_cost, reverse=True)
    n_workers = detect_workers(len(ordered))
    t_pic0 = time.perf_counter()
    use_cache = (not full_mode) and os.path.exists(data_path)
    if use_cache:
        with open(data_path, 'r', encoding='utf-8') as f:
            saved_list = json.load(f)
        saved_map = {r['label']: r for r in saved_list}
        assert len(saved_map) == len(ordered), f"Cache size mismatch: {len(saved_map)} vs {len(ordered)}"
        live_cases = [c for c in ordered if c['label'] in LIVE_CORE_LABELS]
        print(f"\n[PART 2] Running {len(live_cases)} core PIC simulations LIVE across all 8 scans (A1–E) on {n_workers} workers "
              f"and auditing all {len(ordered)} runs against pic_suite_90_data.json (--full runs all {len(ordered)} live)...")
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            live_list = list(ex.map(run_pic_case, live_cases))
        max_cache_diff = 0.0
        for r_live in live_list:
            d_rec = _max_record_diff(r_live, saved_map[r_live['label']])
            assert d_rec < 1e-12, f"Live vs saved mismatch on {r_live['label']}: {d_rec}"
            max_cache_diff = max(max_cache_diff, d_rec)
            saved_map[r_live['label']] = r_live
        res_list = [saved_map[c['label']] for c in ordered]
        live_cpu = sum(r['cpu'] for r in live_list)
        tot_pic_cpu = live_cpu
        print(f"  Completed {len(live_list)} live PIC runs in {time.perf_counter() - t_pic0:.1f}s wall "
              f"(max live vs pic_suite_90_data.json diff = {max_cache_diff:.2e} < 1e-12; all {len(res_list)} runs verified).")
    else:
        print(f"\n[PART 2] Running ALL {len(ordered)} charge-conserving TSC-Esirkepov 1D3V PIC simulations (MJ inflow init) on {n_workers} workers...")
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            res_list = list(ex.map(run_pic_case, ordered))
        tot_pic_cpu = sum(r['cpu'] for r in res_list)
        if gen_mode:
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(_to_jsonable(res_list), f, separators=(',', ':'))
            print(f"  Saved full {len(res_list)}-run dataset to pic_suite_90_data.json.")
        print(f"  Completed {len(res_list)} PIC runs in {time.perf_counter() - t_pic0:.1f}s wall "
              f"(total worker CPU = {tot_pic_cpu:.1f}s, equiv. {tot_pic_cpu / n_workers:.1f}s on {n_workers} dedicated CPUs).")
    res_map = {r['label']: r for r in res_list}
    by_base = {}
    for r in res_list:
        by_base.setdefault(r['base_label'], []).append(r)

    # --- Structured Seed-42 Partition Tables ---
    print_table("Scan A1: Guide field at FIXED beta_r = 0.20 (symmetric, Te=Ti=0.05)",
                ['A1_bg00', 'A1_bg01', 'A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20'], res_map)
    print_table("Scan A2: Guide field at FIXED TOTAL beta_tot = 0.20 (symmetric)",
                ['A1_bg00', 'A2_bg10_bt02', 'A2_bg20_bt02'], res_map)
    print_table("Scan B1: Plasma beta scan at Te = Ti (fixed bg=0.30, 0.00, 1.00)",
                ['B1_bg03_b004', 'A1_bg03', 'B1_bg03_b050', 'B1_bg03_b100', 'B1_bg03_b200',
                 'B1_bg00_b004', 'A1_bg00', 'B1_bg00_b100',
                 'B1_bg10_b004', 'A1_bg10'], res_map)
    print_table("Scan B2: Upstream Te0/Ti0 at FIXED beta_r = 0.20 and FIXED bg = 0.30",
                ['B2_TeTi02', 'A1_bg03', 'B2_TeTi50'], res_map)
    print_table("Scan B3: Orthogonal beta_i scan at STRICTLY FIXED beta_e = 0.10 (Te=0.05, bg=0.30)",
                ['B3_bi002_be010', 'A1_bg03', 'B3_bi050_be010', 'B3_bi100_be010'], res_map)
    print_table("Scan B4: Orthogonal beta_e scan at STRICTLY FIXED beta_i = 0.10 (Ti=0.05, bg=0.30)",
                ['B4_bi010_be002', 'A1_bg03', 'B4_bi010_be050', 'B4_bi010_be100'], res_map)
    print_table("Scan C: Magnetic-field asymmetry (ABn vs ABT at bg=0 and bg_asym=1.0)",
                ['C_S1_bg0', 'C_ABn3_bg0', 'C_ABT3_bg0', 'C_ABn3_bg1', 'C_ABT3_bg1'], res_map)
    print_table("Scan D: Pure density-temperature asymmetry AnT (fixed B1=B2=1 & beta_asym)",
                ['C_S1_bg0', 'D_AnT2_bg0', 'D_AnT4_bg0', 'D_AnT2_bg1', 'A1_bg03', 'D_lb_AnT4_bg03'], res_map)
    print_table("Scan E: Convergence & robustness controls (Ny, ppc, seed, Bn, mi/me, Harris, c/vA=12)",
                ['A1_bg03', 'E_bg03_Ny448', 'E_bg03_Bn15', 'E_bg03_mime100', 'E_bg03_cr12',
                 'A1_bg20', 'E_bg20_fine', 'E_bg20_seed99',
                 'B1_bg00_b100', 'E_bg00_b10_har', 'B1_bg03_b200', 'E_b200_cr12'], res_map)

    # --- Multi-Seed Nonthermal Ensemble Tables ---
    ms_order = [
        'A1_bg00', 'A1_bg01', 'A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20',
        'B1_bg03_b004', 'B1_bg03_b050', 'B1_bg03_b100', 'B1_bg03_b200',
        'B1_bg00_b004', 'B1_bg10_b004',
        'B2_TeTi02', 'B2_TeTi50',
        'B3_bi002_be010', 'B3_bi050_be010', 'B3_bi100_be010',
        'B4_bi010_be002', 'B4_bi010_be050', 'B4_bi010_be100',
        'C_ABn3_bg0', 'C_ABT3_bg0', 'D_AnT4_bg0', 'D_lb_AnT4_bg03',
    ]

    print("\n=== Multi-Seed Nonthermal Control Summary: IONS (Matched-Cell Relativistic bMJ Level 3) ===")
    print(f"{'Regime':15s} {'N':>2s} {'b_i':>4s} {'b_e':>4s} | {'I_sep_corr% (mean+/-sd [min,max])':>34s} | {'z_I':>5s} | {'fNTi% (mean+/-sd [min,max])':>27s} | {'I_L2c%':>6s}")
    ms_ion = {}
    for lb in ms_order:
        arr = by_base[lb]
        bi = arr[0]['theory']['beta_i_asym']
        be = arr[0]['theory']['beta_e_asym']
        ic = np.array([100.0 * r['m2_i']['df4_bm_sep'] for r in arr])
        zi = np.array([r['m2_i']['df4_bm_sep'] / (r['m2_i']['sd_sep'] + 1e-30) for r in arr])
        fnt = np.array([100.0 * r['f_NT_i'] for r in arr])
        l2 = np.array([100.0 * r['m2_i']['inf']['df4_bm'] for r in arr])
        ms_ion[lb] = dict(ic=ic, fnt=fnt, l2=l2, zi=zi)
        print(f"{lb:15s} {len(arr):2d} {bi:4.2f} {be:4.2f} | "
              f"{ic.mean():+6.2f}+/-{ic.std(ddof=1):4.2f} [{ic.min():+5.1f},{ic.max():+5.1f}]        | "
              f"{zi.mean():+5.1f} | {fnt.mean():5.2f}+/-{fnt.std(ddof=1):4.2f} [{fnt.min():4.2f},{fnt.max():4.2f}]  | {l2.mean():+6.2f}")

    print("\n=== Multi-Seed Electron Assessment (Matched-Cell Relativistic bMJ Level 3 + 3-Sigma Upper Limits) ===")
    print(f"{'Regime':15s} {'N':>2s} {'th_e':>5s} {'mu_MJ%':>6s} | {'E_bMJ_corr% (mean+/-sd [min,max])':>34s} | {'z_e':>5s} {'Kpe':>4s} {'Kte':>4s} | {'det':>3s} {'fNTe%':>5s} {'UL3s%':>5s}")
    ms_elec = {}
    for lb in ms_order:
        arr = by_base[lb]
        th_e = float(np.mean([r['m2_e']['theta_eff'] for r in arr]))
        mu_e = float(np.mean([100.0 * r['m2_e']['mu_sep'] for r in arr]))
        ec = np.array([100.0 * r['m2_e']['df4_bm_sep'] for r in arr])
        ze = np.array([r['m2_e']['df4_bm_sep'] / (r['m2_e']['sd_sep'] + 1e-30) for r in arr])
        kp = float(np.mean([0.5 * (r['m2_e']['s1']['K_par'] + r['m2_e']['s2']['K_par']) for r in arr]))
        kt = float(np.mean([0.5 * (r['m2_e']['s1']['K_perp'] + r['m2_e']['s2']['K_perp']) for r in arr]))
        fe = np.array([100.0 * r['f_NT_e'] for r in arr])
        ul = np.array([100.0 * r['f_NT_e_ul3'] for r in arr])
        ndet = int(np.sum([r['m2_e']['U_NT_bm_sep'] > 0.0 for r in arr]))
        ms_elec[lb] = dict(ec=ec, ze=ze, fe=fe, ul=ul, kp=kp, kt=kt, ndet=ndet)
        print(f"{lb:15s} {len(arr):2d} {th_e:5.3f} {mu_e:6.2f} | "
              f"{ec.mean():+6.2f}+/-{ec.std(ddof=1):4.2f} [{ec.min():+5.1f},{ec.max():+5.1f}]        | "
              f"{ze.mean():+5.1f} {kp:4.2f} {kt:4.2f} | {ndet:1d}/{len(arr):<1d} {fe.mean():5.2f} {ul.mean():5.2f}")

    # --- Pairwise Welch t-tests on Multi-Seed Ion Tail Excess Rankings ---
    print("\n=== Pairwise Welch t-Tests on Multi-Seed Bias-Corrected Ion Tail Excess (Delta f_4,i^bMJ,sep,corr) ===")
    pairs = [
        # Orthogonal beta_i isolation at strictly fixed beta_e = 0.10 (Scan B3)
        ('B3_bi002_be010', 'A1_bg03',        'Orthogonal beta_i: 0.02 vs 0.10 at FIXED beta_e=0.10'),
        ('A1_bg03',        'B3_bi050_be010', 'Orthogonal beta_i: 0.10 vs 0.50 at FIXED beta_e=0.10'),
        ('A1_bg03',        'B3_bi100_be010', 'Orthogonal beta_i: 0.10 vs 1.00 at FIXED beta_e=0.10'),
        # Orthogonal beta_e scan at strictly fixed beta_i = 0.10 (Scan B4)
        ('B4_bi010_be100', 'B4_bi010_be002', 'Orthogonal beta_e: 1.00 vs 0.02 at FIXED beta_i=0.10'),
        ('B4_bi010_be050', 'A1_bg03',        'Orthogonal beta_e: 0.50 vs 0.10 at FIXED beta_i=0.10'),
        # Disentangling beta_i from total beta_r (fixed beta_r = 0.12 & 1.10) and from Te/Ti (fixed Te/Ti = 5.0 & 0.2)
        ('B3_bi002_be010', 'B4_bi010_be002', 'Fixed total beta_r=0.12 swap (bi=0.02,be=0.10 vs bi=0.10,be=0.02)'),
        ('B4_bi010_be100', 'B3_bi100_be010', 'Fixed total beta_r=1.10 swap (bi=0.10,be=1.00 vs bi=1.00,be=0.10)'),
        ('B3_bi002_be010', 'B4_bi010_be050', 'Fixed Te/Ti=5.0 (beta_i=0.02 vs beta_i=0.10)'),
        ('B4_bi010_be002', 'B3_bi050_be010', 'Fixed Te/Ti=0.2 (beta_i=0.10 vs beta_i=0.50)'),
        # Scan B2 (Te/Ti at fixed beta_r = 0.20) and Scan B1 (Te = Ti)
        ('B2_TeTi50',      'A1_bg03',        'Scan B2 (Te/Ti=5.0 vs 1.0 at fixed beta_r=0.20)'),
        ('B2_TeTi50',      'B2_TeTi02',      'Scan B2 (Te/Ti=5.0 vs 0.2 at fixed beta_r=0.20)'),
        ('A1_bg03',        'B2_TeTi02',      'Scan B2 (Te/Ti=1.0 vs 0.2 at fixed beta_r=0.20)'),
        ('B1_bg03_b004',   'A1_bg03',        'Scan B1 (beta_r=0.04 vs 0.20 at Te=Ti, bg=0.3)'),
        ('A1_bg03',        'B1_bg03_b050',   'Scan B1 (beta_r=0.20 vs 0.50 at Te=Ti, bg=0.3)'),
        ('B1_bg03_b050',   'B1_bg03_b100',   'Scan B1 (beta_r=0.50 vs 1.00 at Te=Ti, bg=0.3)'),
        # Primary #2: weak guide-field peak window
        ('B1_bg03_b004',   'B1_bg00_b004',   'Primary #2 (bg=0.3 vs 0.0 at beta_r=0.04)'),
        ('B1_bg03_b004',   'B1_bg10_b004',   'Primary #2 (bg=0.3 vs 1.0 at beta_r=0.04)'),
        ('A1_bg03',        'A1_bg00',        'Primary #2 (bg=0.3 vs 0.0 at beta_r=0.20)'),
        ('A1_bg01',        'A1_bg00',        'Primary #2 (bg=0.1 vs 0.0 at beta_r=0.20)'),
        ('A1_bg03',        'A1_bg01',        'Overlapping check (bg=0.3 vs 0.1 at beta_r=0.20)'),
        ('A1_bg03',        'A1_bg058',       'Overlapping check (bg=0.3 vs 0.58 at beta_r=0.20)'),
        ('A1_bg058',       'A1_bg10',        'Primary #2 (bg=0.58 vs 1.0 at beta_r=0.20)'),
        ('A1_bg03',        'A1_bg10',        'Primary #2 (bg=0.3 vs 1.0 at beta_r=0.20)'),
        # Asymmetry
        ('A1_bg03',        'D_lb_AnT4_bg03', 'Asymmetry (sym vs AnT4 at matched beta_r=0.20)'),
    ]
    pair_stats = {}
    for a, b, desc in pairs:
        xa, xb = ms_ion[a]['ic'], ms_ion[b]['ic']
        t_val, p_val = stats.ttest_ind(xa, xb, equal_var=False)
        diff = float(xa.mean() - xb.mean())
        se = float(np.sqrt(xa.var(ddof=1) / len(xa) + xb.var(ddof=1) / len(xb)))
        pair_stats[(a, b)] = (diff, se, float(t_val), float(p_val))
        sig = "PASS (p<0.02)" if p_val < 0.02 else "OVERLAP (n.s.)"
        print(f"  {a:15s} vs {b:15s}: diff={diff:+6.2f}+/-{se:4.2f}%, t={t_val:+6.2f}, p={p_val:.4f} [{sig:14s}] | {desc}")

    # --- Explicit EM Control-Volume Transfer Audit (seed=42) ---
    print("\n=== Explicit Control-Volume Electromagnetic Transfer Audit ([t1, t2] = [8, 28] Omega_ci^-1, seed=42) ===")
    print(f"  {'Label':15s} {'Srec_in':>8s} {'Sgd_in':>8s} {'-dUem':>8s} {'E_f2p':>8s} {'JE_rel':>9s} {'Sg/S_p':>7s} {'Sg/S_t':>7s} {'PhiHi%':>7s} {'PhiHe%':>7s} {'Phiqe%':>7s}")
    for lb in ['A1_bg00', 'A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20', 'B1_bg03_b004', 'B1_bg03_b200',
               'C_ABn3_bg0', 'C_ABT3_bg0', 'C_ABn3_bg1', 'C_ABT3_bg1', 'D_AnT4_bg0']:
        r = res_map[lb]
        print(f"  {lb:15s} {r['Srec_in']:+8.4f} {r['Sguide_in']:+8.4f} {r['minus_dUem']:+8.4f} {r['E_f2p']:+8.4f} "
              f"{r['poynt_JE_rel']:9.2e} {r['f_Sin_guide_pic']:7.3f} {r['theory']['f_Sin_guide']:7.3f} "
              f"{100*r['Phi_Hi_frac']:+7.1f} {100*r['Phi_He_frac']:+7.1f} {100*r['Phi_qe_frac']:+7.1f}")

    # --- Relativistic Speed-of-Light & Domain-Size Electron Audit (c/v_A = 7 vs 12) ---
    print("\n=== Relativistic Speed-of-Light & Domain-Size Electron Audit (c/v_A0 = 7 vs 12, relativistic bMJ estimator) ===")
    for lb7, lb12 in [('A1_bg03', 'E_bg03_cr12'), ('B1_bg03_b200', 'E_b200_cr12')]:
        r7, r12 = res_map[lb7], res_map[lb12]
        e7, e12 = r7['m2_e'], r12['m2_e']
        print(f"  {lb7:13s} (c=7,  th_e={e7['theta_eff']:.3f}, f_sh={e7['f_sheet']:.2f}): E_bMJ={100*e7['df4_bm_sep']:+6.2f}% (z={e7['df4_bm_sep']/e7['sd_sep']:+4.1f}), "
              f"Kpe={0.5*(e7['s1']['K_par']+e7['s2']['K_par']):.2f}, Kte={0.5*(e7['s1']['K_perp']+e7['s2']['K_perp']):.2f}, UL3s={100*r7['f_NT_e_ul3']:.2f}%")
        print(f"  {lb12:13s} (c=12, th_e={e12['theta_eff']:.3f}, f_sh={e12['f_sheet']:.2f}): E_bMJ={100*e12['df4_bm_sep']:+6.2f}% (z={e12['df4_bm_sep']/e12['sd_sep']:+4.1f}), "
              f"Kpe={0.5*(e12['s1']['K_par']+e12['s2']['K_par']):.2f}, Kte={0.5*(e12['s1']['K_perp']+e12['s2']['K_perp']):.2f}, UL3s={100*r12['f_NT_e_ul3']:.2f}%")

    # --- Time-Window Invariance Sub-Window Checks ---
    print("\n=== Time-Window Invariance Sub-Window Checks ([8,18] vs [18,28], seed=42) ===")
    for lb in ['A1_bg03', 'A1_bg10']:
        sw = res_map[lb]['subwin']
        print(f"  {lb:10s}: Wi(h1/h2)={100*sw['h1_Wi']:.1f}/{100*sw['h2_Wi']:.1f}%, "
              f"Ki(h1/h2)={100*sw['h1_Ki']:.1f}/{100*sw['h2_Ki']:.1f}%, "
              f"Hi(h1/h2)={100*sw['h1_Hi']:.1f}/{100*sw['h2_Hi']:.1f}%")

    # --- PART 3: Global Conservation, Scaling & Multi-Seed Statistical Assertions ---
    max_g = max(r['max_gauss'] for r in res_list)
    max_gr = max(r['max_gauss_rel'] for r in res_list)
    max_p = max(r['poynt_JE_rel'] for r in res_list)
    max_b = max(r['boris_JE_rel'] for r in res_list)
    max_ti = max(r['tele_i_err'] for r in res_list)
    max_te = max(r['tele_e_err'] for r in res_list)
    max_sum_err = max(abs((r['f_Ki'] + r['f_th_i'] + r['f_NT_i'] + r['f_Ke'] + r['f_th_e'] + r['f_NT_e'])
                          - (r['Wi_frac'] + r['We_frac'])) for r in res_list)

    print(f"\n[PART 3] Global Conservation & Closure Audit Across All {len(res_list)} PIC Runs")
    print(f"  max |div(E) - c^2 rho|              = {max_g:.2e}  (assert < 5e-10)")
    print(f"  max |div(E)/c^2 - rho|              = {max_gr:.2e}  (assert < 5e-12)")
    print(f"  max |E_f2p(Poynt) - J.E| / |E_f2p|  = {max_p:.2e}  (assert < 5e-4)")
    print(f"  max |W_Boris - J.E| / |E_f2p|       = {max_b:.2e}  (assert < 6e-2)")
    print(f"  max ion  telescoping error          = {max_ti:.2e}  (assert < 1e-13)")
    print(f"  max elec telescoping error          = {max_te:.2e}  (assert < 1e-13)")
    print(f"  max 6-channel vs W_Boris sum error  = {max_sum_err:.2e}  (assert < 3e-2)")

    assert max_g < 5e-10
    assert max_gr < 5e-12
    assert max_p < 5e-4
    assert max_b < 6e-2
    assert max_ti < 1e-13
    assert max_te < 1e-13
    assert max_sum_err < 3e-2

    # Claim 1: Incoming guide-field Poynting share matches b_{g,asym}^2 / (1 + b_{g,asym}^2)
    for lb in ['A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20']:
        r = res_map[lb]
        assert abs(r['f_Sin_guide_pic'] - r['theory']['f_Sin_guide']) < 0.04
    assert abs(res_map['D_AnT2_bg1']['f_Sin_guide_pic'] - res_map['D_AnT2_bg1']['theory']['f_Sin_guide']) < 0.07

    # Claim 2: Guide-field transition (fixed beta_r and fixed beta_tot)
    assert res_map['A1_bg20']['f_Ki'] > 0.84 and res_map['A1_bg00']['f_Ki'] < 0.50
    assert res_map['A2_bg20_bt02']['f_Ki'] > 0.80
    assert res_map['A1_bg20']['f_th_e'] > 1.8 * res_map['A1_bg20']['f_th_i']
    assert res_map['A2_bg20_bt02']['f_th_e'] > 1.5 * res_map['A2_bg20_bt02']['f_th_i']

    # Claim 3: Model-internal joint (Ny, ppc, seed) convergence at bg = 2.0 (1D3V Riemann model)
    bg2_labels = ['A1_bg20', 'E_bg20_fine', 'E_bg20_seed99']
    bg2_Wi = [res_map[lb]['Wi_frac'] for lb in bg2_labels]
    bg2_Ki = [res_map[lb]['f_Ki'] for lb in bg2_labels]
    bg2_ratio = [res_map[lb]['Wi_frac'] / res_map[lb]['We_frac'] for lb in bg2_labels]
    assert max(bg2_Wi) - min(bg2_Wi) < 0.025 and max(bg2_Ki) - min(bg2_Ki) < 0.025
    print(f"  1D3V Riemann bg=2.0 (Ny,ppc,seed) convergence: Wi% = {[round(float(100*x),2) for x in bg2_Wi]}, "
          f"Ki% = {[round(float(100*x),2) for x in bg2_Ki]}, Wi/We = {[round(float(x),2) for x in bg2_ratio]}")

    # Claim 4: Essential boundary fluxes at high beta & strong asymmetry
    assert res_map['B3_bi100_be010']['Phi_Hi_frac'] < -0.12
    assert res_map['E_b200_cr12']['Phi_Hi_frac'] < -0.12
    assert res_map['B1_bg03_b200']['Phi_qe_frac'] > 0.05
    assert res_map['C_ABn3_bg0']['Phi_Hi_frac'] < -0.15 and res_map['C_ABn3_bg0']['Phi_qe_frac'] > 0.03

    # Claim 5: Statistically significant multi-seed nonthermal ion controls (orthogonal beta_i vs beta_e + weak bg peak)
    # (a) Orthogonal beta_i isolation at strictly fixed beta_e = 0.10 (Scan B3) and fixed beta_r / Te/Ti
    assert pair_stats[('B3_bi002_be010', 'A1_bg03')][3] < 0.005 and pair_stats[('B3_bi002_be010', 'A1_bg03')][0] > 7.0
    assert pair_stats[('A1_bg03', 'B3_bi050_be010')][3] < 0.005 and pair_stats[('A1_bg03', 'B3_bi050_be010')][0] > 5.0
    assert pair_stats[('A1_bg03', 'B3_bi100_be010')][3] < 0.005
    assert pair_stats[('B3_bi002_be010', 'B4_bi010_be002')][3] < 0.01 and pair_stats[('B3_bi002_be010', 'B4_bi010_be002')][0] > 8.0
    assert pair_stats[('B4_bi010_be100', 'B3_bi100_be010')][3] < 0.01 and pair_stats[('B4_bi010_be100', 'B3_bi100_be010')][0] > 6.0
    assert pair_stats[('B3_bi002_be010', 'B4_bi010_be050')][3] < 0.005 and pair_stats[('B3_bi002_be010', 'B4_bi010_be050')][0] > 7.0
    assert pair_stats[('B4_bi010_be002', 'B3_bi050_be010')][3] < 0.02 and pair_stats[('B4_bi010_be002', 'B3_bi050_be010')][0] > 4.0
    # Scan B4: sweeping beta_e 50x at fixed beta_i=0.10 does NOT suppress ion tails (and modestly enhances them!)
    assert min(ms_ion[lb]['ic'].mean() for lb in ('B4_bi010_be002', 'A1_bg03', 'B4_bi010_be050', 'B4_bi010_be100')) > 5.0
    assert pair_stats[('B4_bi010_be100', 'B4_bi010_be002')][3] < 0.02 and pair_stats[('B4_bi010_be100', 'B4_bi010_be002')][0] > 2.0
    # Scan B2 & B1 consistency
    assert pair_stats[('B2_TeTi50', 'A1_bg03')][3] < 0.01 and pair_stats[('B2_TeTi50', 'A1_bg03')][0] > 6.0
    assert pair_stats[('B2_TeTi50', 'B2_TeTi02')][3] < 0.005 and pair_stats[('B2_TeTi50', 'B2_TeTi02')][0] > 8.0
    assert pair_stats[('B1_bg03_b004', 'A1_bg03')][3] < 0.005
    assert pair_stats[('A1_bg03', 'B1_bg03_b050')][3] < 0.02
    assert pair_stats[('B1_bg03_b050', 'B1_bg03_b100')][3] < 0.02
    # (b) Non-monotonic weak guide-field peak window (broad plateau bg ~ 0.1-0.58 at beta_r=0.20, peak at bg=0.3 at beta_r=0.04)
    assert pair_stats[('B1_bg03_b004', 'B1_bg00_b004')][3] < 0.02
    assert pair_stats[('B1_bg03_b004', 'B1_bg10_b004')][3] < 0.02
    assert pair_stats[('A1_bg03', 'A1_bg00')][3] < 0.02
    assert pair_stats[('A1_bg01', 'A1_bg00')][3] < 0.02
    assert pair_stats[('A1_bg058', 'A1_bg10')][3] < 0.02
    assert pair_stats[('A1_bg03', 'A1_bg10')][3] < 0.005
    assert ms_ion['A1_bg20']['ic'].mean() < 2.0 and res_map['A1_bg20']['m2_i']['seg'] > 0.95
    # (c) Asymmetry mechanism separation across all seeds
    assert ms_ion['D_AnT4_bg0']['l2'].mean() > 12.0 and (ms_ion['D_AnT4_bg0']['l2'].mean() - ms_ion['D_AnT4_bg0']['ic'].mean()) > 10.0
    assert ms_ion['D_lb_AnT4_bg03']['l2'].mean() > 11.0 and (ms_ion['D_lb_AnT4_bg03']['l2'].mean() - ms_ion['D_lb_AnT4_bg03']['ic'].mean()) > 9.0
    assert pair_stats[('A1_bg03', 'D_lb_AnT4_bg03')][3] < 0.01
    # (d) Relativistic bMJ electron assertions:
    #     - No regime has a multi-seed mean > 2.0 sigma (consistent with thermal/flat-top within upper limits)
    #     - Moderate-beta weak-bg flat-top trapping persists relativistically (A1_bg03, B2_TeTi50, E_bg03_cr12)
    #     - High-beta doubled-box c/v_A=12 control (E_b200_cr12) suppresses Sheet-2 streaming and is purely thermal MJ
    tot_e_det = sum(1 for r in res_list if r['m2_e']['U_NT_bm_sep'] > 0.0)
    max_e_fnt = max(r['f_NT_e'] for r in res_list)
    max_e_df4 = max(r['m2_e']['df4_bm_sep'] for r in res_list)
    max_regime_ze = max(ms_elec[lb]['ze'].mean() for lb in ms_order)
    assert max_regime_ze < 2.0, f"Unexpected multi-seed electron excess > 2 sigma: {max_regime_ze}"
    assert ms_elec['A1_bg03']['ec'].mean() < -3.0 and ms_elec['A1_bg03']['kp'] < 2.6
    assert ms_elec['B2_TeTi50']['ec'].mean() < -4.0 and ms_elec['B2_TeTi50']['kp'] < 2.5
    assert res_map['E_b200_cr12']['m2_e']['f_sheet'] < 0.20 and abs(res_map['E_b200_cr12']['m2_e']['df4_bm_sep']) < 0.03
    print(f"  Relativistic bMJ electron audit across all {len(res_list)} runs: {tot_e_det}/{len(res_list)} single-run >3sd excursions, "
          f"max regime mean z_e = {max_regime_ze:+.2f}, max single-run f_NT,e = {100*max_e_fnt:.2f}%, max E_bMJ_corr = {100*max_e_df4:+.2f}%; "
          f"E_b200_cr12 (Ly=112) E_bMJ = {100*res_map['E_b200_cr12']['m2_e']['df4_bm_sep']:+.2f}% (f_sh={res_map['E_b200_cr12']['m2_e']['f_sheet']:.2f}, thermal MJ), "
          f"A1_bg03 mean E_bMJ = {ms_elec['A1_bg03']['ec'].mean():+.2f}% (Kpe={ms_elec['A1_bg03']['kp']:.2f}, flat-top)")

    # Claim 6: Mass-ratio scaling check vs Shay et al. (2014) (m_i/m_e = 25 -> 100)
    te_ratio = res_map['E_bg03_mime100']['f_th_e'] / res_map['A1_bg03']['f_th_e']
    shay_pred = (100.0 / 25.0) ** (-0.13)
    assert abs(te_ratio - shay_pred) < 0.18 and res_map['E_bg03_mime100']['f_Ke'] < 0.50 * res_map['A1_bg03']['f_Ke']
    assert abs(res_map['E_bg03_mime100']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.03
    print(f"  mi/me=25->100 check: f_th_e ratio = {te_ratio:.3f} (Shay 2014 scaling = {shay_pred:.3f}), "
          f"f_Ke drops {100*res_map['A1_bg03']['f_Ke']:.2f}% -> {100*res_map['E_bg03_mime100']['f_Ke']:.2f}%")

    # Claim 7: Grid, Bn, and equilibrium convergence controls
    assert abs(res_map['E_bg03_Ny448']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.025
    assert abs(res_map['E_bg03_Bn15']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.025
    assert abs(res_map['E_bg00_b10_har']['Wi_frac'] - res_map['B1_bg00_b100']['Wi_frac']) < 0.06

    wall_total = time.perf_counter() - t0
    tot_all_cpu = tot_pic_cpu + theo['cal_cpu']
    print(f"\nALL ANALYTICAL, RELATIVISTIC CALIBRATION, CONSERVATION, ORTHOGONAL beta_i/beta_e, AND CONVERGENCE ASSERTIONS PASSED! "
          f"(wall = {wall_total:.1f}s, worker CPU = {tot_all_cpu:.1f}s, dedicated {n_workers}-CPU equiv. ~ {tot_all_cpu / n_workers:.1f}s)")


if __name__ == '__main__':
    main()
