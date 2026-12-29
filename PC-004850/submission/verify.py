#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-004850:
Energy partition in single-X-line collisionless magnetic reconnection.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Reproduces every analytical identity, core-tail artifact theorem, matched-cell
finite-sample bias calibration on pure Maxwellians (ppc = 80, 40, 20 and
spatially segregated profiles), charge-conserving 1D3V TSC-Esirkepov PIC
control-volume simulations, multi-seed nonthermal ensembles with Welch t-tests,
relativistic electron 3-vel vs 4-vel audit, and convergence controls reported
in SOLUTION.md and CHANGES.md.
"""

import os
import time
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np
from scipy.special import gammaincc
from scipy.integrate import quad
from scipy import stats
from concurrent.futures import ProcessPoolExecutor

F4_M = float(gammaincc(2.5, 4.0))


def detect_workers(n_tasks):
    """Detect effective CPU quota (respecting Linux cgroups) to avoid oversubscription."""
    cpus = os.cpu_count() or 4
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
# PART 1: ANALYTICAL CONTROL-VOLUME & CORE-TAIL ARTIFACT THEOREMS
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


def matched_cell_null_mc(ics, ws, Tpar_c, Tperp_c, m=1.0, M=300, seed=777):
    """
    Calibrates the exact cell-wise bi-Maxwellian whitened df4_bm estimator via M
    independent Monte Carlo pure bi-Maxwellian realizations placed in the identical
    exhaust cells with the identical per-cell particle counts {n_c}, weights {w_j},
    and Bessel-adjusted cell temperatures (Tpar_c, Tperp_c).
    Returns (bias_mean, null_std, den_draws, num_draws).
    """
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


def analyze_snapshot(y, ux, uy, uz, w_p, tag, m, c_r, dy, Ny, iL, iR, Bx_a, Bz_a, Bn, y0,
                     mc_M=300, mc_seed=777, eval_u=True):
    """
    Computes convex relativistic bulk/internal split inside CV [iL, iR)
    plus the 4-level core-tail decomposition on the contiguous exhaust window:
      Level 0: df4_iso      (exhaust-averaged isotropic Maxwellian excess)
      Level 1: df4_loc      (cell-wise isotropic excess)
      Level 2: df4_bm       (cell-wise bi-Maxwellian whitened excess, bias-corrected)
      Level 3: df4_bm_sep   (origin-separated side-1/side-2 local bi-Maxwellian excess,
                             bias-corrected against matched-cell MC null at actual per-origin
                             exhaust cell counts, weights, and cell temperatures).
    Also evaluates the identical matched-cell calibrated estimator in 4-velocity (u = gamma*v)
    when eval_u=True to separate physical flat-top distributions from relativistic |v|<c
    kinematic compression of hot electrons at finite c/v_A.
    """
    inv_dy = 1.0 / dy; c2 = c_r * c_r; inv_c2 = 1.0 / c2
    g = np.sqrt(1.0 + (ux*ux + uy*uy + uz*uz) * inv_c2)
    inv_g = 1.0 / g
    vx = ux * inv_g; vy = uy * inv_g; vz = uz * inv_g
    eps_lab = m * (g - 1.0) * c2

    ic = np.floor(y * inv_dy).astype(np.int32) % Ny
    ns = np.bincount(ic, weights=w_p, minlength=Ny) * inv_dy
    inv_nw = 1.0 / (ns * dy + 1e-30)
    Vx = np.bincount(ic, weights=w_p * vx, minlength=Ny) * inv_nw
    Vy = np.bincount(ic, weights=w_p * vy, minlength=Ny) * inv_nw
    Vz = np.bincount(ic, weights=w_p * vz, minlength=Ny) * inv_nw

    V2 = Vx*Vx + Vy*Vy + Vz*Vz
    gV = 1.0 / np.sqrt(np.maximum(1e-12, 1.0 - V2 * inv_c2))
    e_bulk = m * (gV - 1.0) * c2

    c_sl = slice(iL, iR)
    yL = iL * dy; yR = iR * dy
    m_cv = (y >= yL) & (y < yR)
    U_tot_cv = float(np.sum(w_p[m_cv] * eps_lab[m_cv]))
    K_tot_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl]) * dy)
    K_x_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl] * (Vx[c_sl]**2 / (V2[c_sl] + 1e-30))) * dy)
    K_z_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl] * (Vz[c_sl]**2 / (V2[c_sl] + 1e-30))) * dy)
    U_int_cv = U_tot_cv - K_tot_cv

    # Contiguous exhaust window inside CV: 3-cell-smoothed |Vx| > 0.20 * max(|Vx_sm|)
    # around the exhaust peak (prevents noisy high-beta inflow cells from inflating U_ex).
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

    Bxc = 0.5 * (Bx_a + np.roll(Bx_a, -1)); Bzc = 0.5 * (Bz_a + np.roll(Bz_a, -1))
    Bmag = np.sqrt(Bxc**2 + Bn**2 + Bzc**2) + 1e-30
    bx_c = Bxc / Bmag; by_c = Bn / Bmag; bz_c = Bzc / Bmag

    def subset_metrics(mask_sub, use_u=False, s_off=0):
        if not np.any(mask_sub):
            z = np.zeros(mc_M)
            return dict(U_ex=0.0, U_NT_bm=0.0, N=0,
                        df4_bm_raw=0.0, df4_bm=0.0, bias=0.0, sd=0.0,
                        df4_loc=0.0, df4_iso=0.0, K_par=3.0, K_perp=2.0,
                        Tpar=0.0, Tperp=0.0, aniso=1.0, W=0.0, nc_ew=0.0, den=z, num=z)
        ws = w_p[mask_sub]; ics = ic[mask_sub]
        W = float(np.sum(ws)) + 1e-30
        ns_sub = np.bincount(ics, weights=ws, minlength=Ny) + 1e-30
        ax = ux[mask_sub] if use_u else vx[mask_sub]
        ay = uy[mask_sub] if use_u else vy[mask_sub]
        az = uz[mask_sub] if use_u else vz[mask_sub]
        Axs = np.bincount(ics, weights=ws * ax, minlength=Ny) / ns_sub
        Ays = np.bincount(ics, weights=ws * ay, minlength=Ny) / ns_sub
        Azs = np.bincount(ics, weights=ws * az, minlength=Ny) / ns_sub
        wx = ax - Axs[ics]; wy = ay - Ays[ics]; wz = az - Azs[ics]
        vp = wx * bx_c[ics] + wy * by_c[ics] + wz * bz_c[ics]
        vp2 = np.maximum(0.0, wx*wx + wy*wy + wz*wz - vp*vp)
        es = 0.5 * m * (vp*vp + vp2)
        U_ex = float(np.sum(ws * es))
        Teff_g = (2.0 / 3.0) * U_ex / W

        Tpar_c = m * np.bincount(ics, weights=ws * vp*vp, minlength=Ny) / ns_sub
        Tperp_c = 0.5 * m * np.bincount(ics, weights=ws * vp2, minlength=Ny) / ns_sub
        Teff_c = (Tpar_c + 2.0 * Tperp_c) / 3.0

        xi_bm = 0.5 * m * vp*vp / (Tpar_c[ics] + 1e-30) + 0.5 * m * vp2 / (Tperp_c[ics] + 1e-30)
        x_loc = es / (Teff_c[ics] + 1e-30)
        x_iso = es / (Teff_g + 1e-30)

        df4_bm_raw = float(np.sum(ws[xi_bm > 4.0] * es[xi_bm > 4.0]) / (U_ex + 1e-30)) - F4_M
        df4_loc = float(np.sum(ws[x_loc > 4.0] * es[x_loc > 4.0]) / (U_ex + 1e-30)) - F4_M
        df4_iso = float(np.sum(ws[x_iso > 4.0] * es[x_iso > 4.0]) / (U_ex + 1e-30)) - F4_M

        up = vp / np.sqrt(Tpar_c[ics] / m + 1e-30)
        K_par = float(np.sum(ws * up**4) / W)
        uperp2 = vp2 / (2.0 * Tperp_c[ics] / m + 1e-30)
        K_perp = float(np.sum(ws * uperp2**2) / W)
        Tpar_ex = float(m * np.sum(ws * vp*vp) / W)
        Tperp_ex = float(0.5 * m * np.sum(ws * vp2) / W)
        N_sub = int(np.sum(mask_sub))
        c_cnt = np.bincount(ics, minlength=Ny)
        c_U = np.bincount(ics, weights=ws * es, minlength=Ny)
        nc_ew = float(np.sum(c_U * c_cnt) / (U_ex + 1e-30))

        bias, sd, den, num = matched_cell_null_mc(ics, ws, Tpar_c, Tperp_c, m=m, M=mc_M, seed=mc_seed + s_off)
        df4_bm = df4_bm_raw - bias
        # Matched-cell 3.0-sigma detection floor (controls family-wise FP across multi-seed suite)
        U_NT_bm = (df4_bm * U_ex) if (df4_bm > 3.0 * sd) else 0.0
        return dict(
            U_ex=U_ex, U_NT_bm=U_NT_bm, N=N_sub,
            df4_bm_raw=df4_bm_raw, df4_bm=df4_bm, bias=bias, sd=sd,
            df4_loc=df4_loc, df4_iso=df4_iso, K_par=K_par, K_perp=K_perp,
            Tpar=Tpar_ex, Tperp=Tperp_ex, aniso=Tpar_ex / (Tperp_ex + 1e-30),
            W=W, nc_ew=nc_ew, den=den, num=num,
        )

    m_ex = (y >= y_lo) & (y < y_hi)
    m_s1 = m_ex & (tag == 1); m_s2 = m_ex & (tag == 2)
    m_inf = m_s1 | m_s2

    def eval_vel_mode(use_u, off):
        st_inf = subset_metrics(m_inf, use_u=use_u, s_off=off + 1)
        st_s1 = subset_metrics(m_s1, use_u=use_u, s_off=off + 2)
        st_s2 = subset_metrics(m_s2, use_u=use_u, s_off=off + 3)
        U_sep_tot = st_s1['U_ex'] + st_s2['U_ex'] + 1e-30
        df4_sep_raw = (st_s1['U_ex'] * st_s1['df4_bm_raw'] + st_s2['U_ex'] * st_s2['df4_bm_raw']) / U_sep_tot
        df4_sep_corr = (st_s1['U_ex'] * st_s1['df4_bm'] + st_s2['U_ex'] * st_s2['df4_bm']) / U_sep_tot
        bias_sep = (st_s1['U_ex'] * st_s1['bias'] + st_s2['U_ex'] * st_s2['bias']) / U_sep_tot
        sep_draws = (st_s1['num'] + st_s2['num']) / (st_s1['den'] + st_s2['den'] + 1e-30) - F4_M
        sd_sep = float(np.std(sep_draws))
        # Level-3 nonthermal energy credited iff the matched-cell bias-corrected origin-separated
        # excess exceeds the matched-cell 3.0-sigma null floor (0% FP on pure Maxwellians).
        U_NT_sep = (df4_sep_corr * (st_s1['U_ex'] + st_s2['U_ex'])) if (df4_sep_corr > 3.0 * sd_sep) else 0.0
        for d in (st_inf, st_s1, st_s2):
            d.pop('den', None); d.pop('num', None)
        return dict(
            inf=st_inf, s1=st_s1, s2=st_s2,
            df4_bm_sep_raw=df4_sep_raw, df4_bm_sep=df4_sep_corr,
            bias_sep=bias_sep, sd_sep=sd_sep, U_NT_bm_sep=U_NT_sep,
        )

    v_res = eval_vel_mode(use_u=False, off=0)
    u_res = eval_vel_mode(use_u=True, off=100) if eval_u else None

    W_all = float(np.sum(w_p[m_ex])) + 1e-30
    W1 = v_res['s1']['W']; W2 = v_res['s2']['W']
    f_sheet = 1.0 - (W1 + W2) / W_all
    w1_ex = W1 / (W1 + W2 + 1e-30)
    y1_mean = float(np.sum(w_p[m_s1] * (y[m_s1] - y0)) / (W1 + 1e-30))
    y2_mean = float(np.sum(w_p[m_s2] * (y[m_s2] - y0)) / (W2 + 1e-30))
    seg = abs(y2_mean - y1_mean) / (0.5 * (y_hi - y_lo) + 1e-30)
    theta_eff = float((v_res['inf']['Tpar'] + 2.0 * v_res['inf']['Tperp']) / (3.0 * m * c2))

    return dict(
        U_tot=U_tot_cv, K_tot=K_tot_cv, K_x=K_x_cv, K_z=K_z_cv, U_int=U_int_cv,
        Vx_max=Vx_max, ex_width=float(y_hi - y_lo), n_ex_cells=int(hi_rel - lo_rel + 1),
        f_sheet=f_sheet, w1_ex=w1_ex, seg=seg, theta_eff=theta_eff,
        inf=v_res['inf'], s1=v_res['s1'], s2=v_res['s2'],
        df4_bm_sep_raw=v_res['df4_bm_sep_raw'], df4_bm_sep=v_res['df4_bm_sep'],
        bias_sep=v_res['bias_sep'], sd_sep=v_res['sd_sep'], U_NT_bm_sep=v_res['U_NT_bm_sep'],
        u=u_res,
    )


def _cal_one_profile(args):
    mode_name, ppc_tot, segregated, n_tr, seed_base = args
    rng = np.random.default_rng(seed_base)
    Ny = 256; Ly = 56.0; dy = Ly / Ny; iL = int(round(0.05 * Ny)); iR = int(round(0.45 * Ny)); y0 = 0.25 * Ly
    Bx_a = np.ones(Ny) * 0.2; Bz_a = np.ones(Ny) * 0.3; Bn = 0.2
    Np = Ny * ppc_tot
    cell_idx = np.repeat(np.arange(Ny), ppc_tot)
    w_p = np.full(Np, dy / ppc_tot)
    ex_lo, ex_hi = iL + 20, iR - 20
    ex_cells = (cell_idx >= ex_lo) & (cell_idx < ex_hi)
    Vx_shift = np.where(ex_cells, 0.8, 0.0)
    raws, corrs, sds, zs, fp = [], [], [], [], 0
    for tr in range(n_tr):
        y = (cell_idx + rng.random(Np)) * dy
        if not segregated:
            tag = rng.choice([1, 2], size=Np).astype(np.int8)
        else:
            frac = np.clip((cell_idx - ex_lo) / max(1, ex_hi - ex_lo - 1), 0.0, 1.0)
            p1 = 0.95 - 0.90 * frac
            tag = np.where(rng.random(Np) < p1, 1, 2).astype(np.int8)
        ux = rng.normal(0.0, 0.2, Np) + Vx_shift
        uy = rng.normal(0.0, 0.2, Np)
        uz = rng.normal(0.0, 0.2, Np)
        res = analyze_snapshot(y, ux, uy, uz, w_p, tag, 1.0, 1000.0, dy, Ny, iL, iR, Bx_a, Bz_a, Bn, y0,
                               mc_M=200, mc_seed=4000 + seed_base + tr * 11, eval_u=False)
        raws.append(res['df4_bm_sep_raw'])
        corrs.append(res['df4_bm_sep'])
        sds.append(res['sd_sep'])
        zs.append(res['df4_bm_sep'] / (res['sd_sep'] + 1e-30))
        if res['U_NT_bm_sep'] > 0.0:
            fp += 1
    raw_m, raw_s = float(np.mean(raws)), float(np.std(raws))
    cor_m, cor_s = float(np.mean(corrs)), float(np.std(corrs))
    se_m = cor_s / np.sqrt(n_tr)
    z_sd = float(np.std(zs))
    return (mode_name, ppc_tot, raw_m, raw_s, cor_m, cor_s, se_m, float(np.mean(sds)), z_sd, fp, n_tr)


def verify_analytical_and_calibration():
    rng = np.random.default_rng(2026)

    # 1. Randomized verification of all asymmetric + finite-guide-field CV identities (1000 trials)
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

    # 6. Direct calibration & zero-bias verification of analyze_snapshot on pure Maxwellians
    #    with two random origin tags at total ppc = 80, 40, 20 AND spatially segregated exhaust (80 trials each)!
    cal_jobs = [
        ('unif_ppc80', 80, False, 80, 100),
        ('unif_ppc40', 40, False, 80, 200),
        ('unif_ppc20', 20, False, 80, 300),
        ('seg_ppc80',  80, True,  80, 400),
    ]
    with ProcessPoolExecutor(max_workers=detect_workers(4)) as ex:
        cal_rows = list(ex.map(_cal_one_profile, cal_jobs))
    for mode_name, ppc_tot, raw_m, raw_s, cor_m, cor_s, se_m, sdm, z_sd, fp, n_tr in cal_rows:
        assert abs(cor_m) < max(0.003, 3.0 * se_m), f"Residual bias on {mode_name}: {cor_m}"
        assert 0.75 < z_sd < 1.30, f"Uncalibrated z-std on {mode_name}: {z_sd}"
    assert -0.020 < cal_rows[0][2] < -0.010
    assert -0.036 < cal_rows[1][2] < -0.022
    assert -0.072 < cal_rows[2][2] < -0.050

    # 7. Relativistic |v|<c compression audit on pure thermal Gaussian-u and Maxwell-Juttner gases
    rel_rows = []
    for theta in [0.01, 0.03, 0.06, 0.10, 0.20]:
        N_r = 120000
        # (a) Gaussian in 4-velocity u (matching PIC initialization)
        u_g = rng.normal(0.0, np.sqrt(theta), (N_r, 3))
        gg = np.sqrt(1.0 + np.sum(u_g**2, axis=1))
        v_g = u_g / gg[:, None]
        ev = 0.5 * np.sum(v_g**2, axis=1); Tv = (2.0 / 3.0) * np.mean(ev)
        df4_gv = float(np.sum(ev[ev / Tv > 4.0]) / np.sum(ev)) - F4_M
        eu = 0.5 * np.sum(u_g**2, axis=1); Tu = (2.0 / 3.0) * np.mean(eu)
        df4_gu = float(np.sum(eu[eu / Tu > 4.0]) / np.sum(eu)) - F4_M
        # (b) Maxwell-Juttner thermal gas
        px = np.linspace(0.0, max(12.0 * np.sqrt(theta) + 25.0 * theta, 4.0), 10000)
        pdf = (px**2) * np.exp(-(np.sqrt(1.0 + px**2) - 1.0) / theta)
        cdf = np.cumsum(pdf); cdf /= cdf[-1]
        pm = np.interp(rng.random(N_r), cdf, px)
        gm = np.sqrt(1.0 + pm**2)
        ev_m = 0.5 * (pm / gm)**2; Tv_m = (2.0 / 3.0) * np.mean(ev_m)
        df4_mv = float(np.sum(ev_m[ev_m / Tv_m > 4.0]) / np.sum(ev_m)) - F4_M
        eu_m = 0.5 * pm**2; Tu_m = (2.0 / 3.0) * np.mean(eu_m)
        df4_mu = float(np.sum(eu_m[eu_m / Tu_m > 4.0]) / np.sum(eu_m)) - F4_M
        rel_rows.append((theta, df4_gv, df4_gu, df4_mv, df4_mu))

    return dict(
        max_err_ident=max_err_ident, max_err_zhang=max_err_zhang, max_err_rel=max_err_rel,
        zhang_rows=zhang_rows, av_rows=av_rows, bm_artifacts=bm_artifacts,
        cal_rows=cal_rows, rel_rows=rel_rows,
    )


# =============================================================================
# PART 2: CHARGE-CONSERVING TSC-ESIRKEPOV 1D3V RELATIVISTIC PIC ENGINE
# =============================================================================

def run_pic_case(cfg):
    t0_wall = time.perf_counter()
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
    dt = min(0.45 * dy / c_r, 0.16 / (c_r * np.sqrt(mi_me * n_max)), 0.16 / (mi_me * B_max))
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

    def sample_drifting(vth, vx0, vz0):
        ux = rng.normal(0.0, vth); uy = rng.normal(0.0, vth); uz = rng.normal(0.0, vth)
        vd2 = vx0*vx0 + vz0*vz0; vd2_c = np.minimum(vd2, 0.85 * c2)
        sc = np.sqrt(np.where(vd2 > 0, vd2_c / np.where(vd2 > 0, vd2, 1.0), 1.0))
        vx0 = vx0 * sc; vz0 = vz0 * sc; vd2 = vd2_c
        gd = 1.0 / np.sqrt(1.0 - vd2 * inv_c2)
        gr = np.sqrt(1.0 + (ux*ux + uy*uy + uz*uz) * inv_c2)
        fac = np.where(vd2 > 0, (gd - 1.0) / np.where(vd2 > 0, vd2, 1.0) * (ux*vx0 + uz*vz0), 0.0) + gd * gr
        return ux + fac * vx0, uy, uz + fac * vz0

    ui_x, ui_y, ui_z = sample_drifting(np.sqrt(Ti_c[cell_idx]), vix_0, viz_0)
    ue_x, ue_y, ue_z = sample_drifting(np.sqrt(Te_c[cell_idx] / me), vex_0, vez_0)

    Ex = np.zeros(Ny); Ey = np.zeros(Ny); Ez = np.zeros(Ny)
    Bx = Bx_f.copy(); Bz = Bz_f.copy()
    ng = 3; Npad = Ny + 2 * ng
    Ex_p = np.empty(Npad); Ey_p = np.empty(Npad); Ez_p = np.empty(Npad)
    Bx_p = np.empty(Npad); Bz_p = np.empty(Npad)

    def fill_pad(buf, arr):
        buf[ng:ng + Ny] = arr
        buf[:ng] = arr[-ng:]
        buf[ng + Ny:] = arr[:ng]

    def fold_periodic(buf):
        out = buf[ng:ng + Ny].copy()
        out[-ng:] += buf[:ng]
        out[:ng] += buf[ng + Ny:]
        return out

    def interp_and_cache(y):
        s0 = y * inv_dy - 0.5
        i0 = np.floor(s0 + 0.5).astype(np.int32)
        d0 = s0 - i0
        a = 0.5 - d0; wm0 = 0.5 * (a * a)
        w0c = 0.75 - d0 * d0
        b = 0.5 + d0; wp0 = 0.5 * (b * b)
        k0 = i0 + ng
        ex = wm0 * Ex_p[k0 - 1] + w0c * Ex_p[k0] + wp0 * Ex_p[k0 + 1]
        ez = wm0 * Ez_p[k0 - 1] + w0c * Ez_p[k0] + wp0 * Ez_p[k0 + 1]
        sf = s0 + 0.5
        i0f = np.floor(sf + 0.5).astype(np.int32)
        df = sf - i0f
        a = 0.5 - df; wmf = 0.5 * (a * a)
        w0f = 0.75 - df * df
        b = 0.5 + df; wpf = 0.5 * (b * b)
        kf = i0f + ng
        ey = wmf * Ey_p[kf - 1] + w0f * Ey_p[kf] + wpf * Ey_p[kf + 1]
        bx = wmf * Bx_p[kf - 1] + w0f * Bx_p[kf] + wpf * Bx_p[kf + 1]
        bz = wmf * Bz_p[kf - 1] + w0f * Bz_p[kf] + wpf * Bz_p[kf + 1]
        return ex, ey, ez, bx, bz, s0, i0, k0, wm0, wp0

    def boris_push(ux, uy, uz, ex, ey, ez, bx, by, bz, h):
        uxm = ux + h * ex; uym = uy + h * ey; uzm = uz + h * ez
        h_ig = h / np.sqrt(1.0 + (uxm*uxm + uym*uym + uzm*uzm) * inv_c2)
        tx = h_ig * bx; ty = h_ig * by; tz = h_ig * bz
        f2 = 2.0 / (1.0 + tx*tx + ty*ty + tz*tz)
        uxp = uxm + (uym * tz - uzm * ty)
        uyp = uym + (uzm * tx - uxm * tz)
        uzp = uzm + (uxm * ty - uym * tx)
        return (uxm + (uyp * tz - uzp * ty) * f2 + h * ex,
                uym + (uzp * tx - uxp * tz) * f2 + h * ey,
                uzm + (uxp * ty - uyp * tx) * f2 + h * ez)

    def deposit_esirkepov_fast(s0, i0, k0, wm0, wp0, y1, vx, vz, qw):
        s1 = y1 * inv_dy - 0.5
        i1 = np.floor(s1 + 0.5).astype(np.int32)
        d1 = s1 - i1
        a = 0.5 - d1; wm1 = 0.5 * (a * a)
        b = 0.5 + d1; wp1 = 0.5 * (b * b)
        Jy_p = (np.bincount(k0,     weights=qw * (wm0 - wm1), minlength=Npad)
              + np.bincount(k0 + 1, weights=qw * (wp1 - wp0), minlength=Npad))
        cross = np.flatnonzero(i1 != i0)
        if cross.size:
            di_c = i1[cross] - i0[cross]
            kc = k0[cross]; qwc = qw[cross]; wm1c = wm1[cross]; wp1c = wp1[cross]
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
        sm = 0.5 * (s0 + s1)
        im = np.floor(sm + 0.5).astype(np.int32)
        dm = sm - im
        a = 0.5 - dm; wmm = 0.5 * (a * a)
        wm0c = 0.75 - dm * dm
        b = 0.5 + dm; wmp = 0.5 * (b * b)
        km = im + ng
        qvx = qw * vx; qvz = qw * vz
        Jx_p = (np.bincount(km - 1, weights=qvx * wmm, minlength=Npad)
              + np.bincount(km,     weights=qvx * wm0c, minlength=Npad)
              + np.bincount(km + 1, weights=qvx * wmp, minlength=Npad))
        Jz_p = (np.bincount(km - 1, weights=qvz * wmm, minlength=Npad)
              + np.bincount(km,     weights=qvz * wm0c, minlength=Npad)
              + np.bincount(km + 1, weights=qvz * wmp, minlength=Npad))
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
    f_weights = np.zeros(Ny); f_weights[iL+1:iR] = 1.0; f_weights[iL] = 0.5; f_weights[iR] = 0.5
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
            V2 = Vx*Vx + Vy*Vy + Vz*Vz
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
                                    mc_M=250, mc_seed=1000 + seed * 31 + 1, eval_u=False)
            m1_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0,
                                    mc_M=250, mc_seed=1000 + seed * 31 + 2, eval_u=True)
        elif step == step_mid and cfg.get('check_subwin', False):
            Uem_m = cv_em_energy(Ex, Ey, Ez, Bx_n, Bz_n)
            mm_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0,
                                    mc_M=200, mc_seed=1000 + seed * 31 + 3, eval_u=False)
            mm_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0,
                                    mc_M=200, mc_seed=1000 + seed * 31 + 4, eval_u=False)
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

        exi, eyi, ezi, bxi, bzi, s0i, i0i, k0i, wm0i, wp0i = interp_and_cache(yi)
        ui_x, ui_y, ui_z = boris_push(ui_x, ui_y, ui_z, exi, eyi, ezi, bxi, Bn, bzi, hi_push)
        exe, eye, eze, bxe, bze, s0e, i0e, k0e, wm0e, wp0e = interp_and_cache(ye)
        ue_x, ue_y, ue_z = boris_push(ue_x, ue_y, ue_z, exe, eye, eze, bxe, Bn, bze, he_push)

        Bx_half_new = Bx_n - 0.5 * dt * dEz_dy_f
        Bz_half_new = Bz_n + 0.5 * dt * dEx_dy_f

        gi = np.sqrt(1.0 + (ui_x*ui_x + ui_y*ui_y + ui_z*ui_z) * inv_c2)
        ge = np.sqrt(1.0 + (ue_x*ue_x + ue_y*ue_y + ue_z*ue_z) * inv_c2)
        inv_gi = 1.0 / gi; inv_ge = 1.0 / ge
        vix = ui_x * inv_gi; viy = ui_y * inv_gi; viz = ui_z * inv_gi
        vex = ue_x * inv_ge; vey = ue_y * inv_ge; vez = ue_z * inv_ge
        ei_new = (gi - 1.0) * c2; ee_new = me * (ge - 1.0) * c2
        yi_new = yi + viy * dt; ye_new = ye + vey * dt

        if in_win:
            W_boris_i += float(np.sum(w_p[in_i_old] * (ei_new[in_i_old] - ei_prev[in_i_old])))
            W_boris_e += float(np.sum(w_p[in_e_old] * (ee_new[in_e_old] - ee_prev[in_e_old])))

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
            if (step - step1) % 4 == 0:
                w_dt = min(4, nsteps - step) * dt
                dKi, dHi, dqi = face_flux_exact_rel(yi, vix, viy, viz, ei_new, 1.0)
                dKe, dHe, dqe = face_flux_exact_rel(ye, vex, vey, vez, ee_new, me)
                Phi_Ki += dKi * w_dt; Phi_Hi += dHi * w_dt; Phi_qi += dqi * w_dt
                Phi_Ke += dKe * w_dt; Phi_He += dHe * w_dt; Phi_qe += dqe * w_dt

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
            cv_Ji_dot_E += (np.sum(Jxi[c_sl]*Ex_mid[c_sl] + Jzi[c_sl]*Ez_mid[c_sl]) + np.sum(f_weights * Jyi * Ey_mid)) * dy * dt
            cv_Je_dot_E += (np.sum(Jxe[c_sl]*Ex_mid[c_sl] + Jze[c_sl]*Ez_mid[c_sl]) + np.sum(f_weights * Jye * Ey_mid)) * dy * dt

        Ex, Ey, Ez = Ex_new, Ey_new, Ez_new
        Bx_half, Bz_half = Bx_half_new, Bz_half_new

        if step == nsteps - 1 or step % max(1, nsteps // 4) == 0:
            rho = deposit_rho_fast(yi, qw_i) + deposit_rho_fast(ye, qw_e)
            divE = (np.roll(Ey, -1) - Ey) * inv_dy
            max_gauss = max(max_gauss, float(np.max(np.abs(divE - c2 * rho))))

    wall = time.perf_counter() - t0_wall
    Bx_end = Bx_half - 0.5 * dt * (Ez - np.roll(Ez, 1)) * inv_dy
    Bz_end = Bz_half + 0.5 * dt * (Ex - np.roll(Ex, 1)) * inv_dy

    Uem_cv_2 = cv_em_energy(Ex, Ey, Ez, Bx_end, Bz_end)
    m2_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_end, Bz_end, Bn, y0,
                            mc_M=250, mc_seed=2000 + seed * 31 + 1, eval_u=False)
    m2_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_end, Bz_end, Bn, y0,
                            mc_M=250, mc_seed=2000 + seed * 31 + 2, eval_u=True)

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
    f_NT_e_u = max(0.0, (m2_e['u']['U_NT_bm_sep'] - m1_e['u']['U_NT_bm_sep']) / E_f2p)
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

    return dict(
        label=label, base_label=base_label, seed=seed, scan=cfg['scan'], wall=wall, nsteps=nsteps,
        B1=B1, B2=B2, Bg=Bg, Bn=Bn, n1=n1, n2=n2, Ti1=Ti1, Te1=Te1, Ti2=Ti2, Te2=Te2,
        mi_me=mi_me, c_r=c_r, eq_mode=eq_mode, theory=th,
        max_gauss=max_gauss, E_f2p=E_f2p, Srec_in=cv_Srec_in, Sguide_in=cv_Sguide_in, minus_dUem=-dUem,
        f_Sin_guide_pic=cv_Sguide_in / (cv_S_in + 1e-30),
        poynt_JE_rel=abs(E_f2p - E_jdotE) / (abs(E_f2p) + 1e-30),
        boris_JE_rel=abs(W_boris_i + W_boris_e - E_jdotE) / (abs(E_f2p) + 1e-30),
        tele_i_err=abs((m2_i['U_tot'] - m1_i['U_tot'] + Phi_part_i) - W_boris_i) / (abs(E_f2p) + 1e-30),
        tele_e_err=abs((m2_e['U_tot'] - m1_e['U_tot'] + Phi_part_e) - W_boris_e) / (abs(E_f2p) + 1e-30),
        Wi_frac=W_boris_i / E_f2p, We_frac=W_boris_e / E_f2p,
        f_Ki=f_Ki, f_Kix=f_Kix, f_Kiz=f_Kiz, f_int_i=f_int_i, f_th_i=f_th_i, f_NT_i=f_NT_i,
        f_Ke=f_Ke, f_int_e=f_int_e, f_th_e=f_th_e, f_NT_e=f_NT_e, f_NT_e_u=f_NT_e_u,
        Phi_Hi_frac=Phi_Hi / E_f2p, Phi_qi_frac=Phi_qi / E_f2p,
        Phi_He_frac=Phi_He / E_f2p, Phi_qe_frac=Phi_qe / E_f2p,
        m2_i=m2_i, m2_e=m2_e, subwin=subwin,
    )


def build_cases():
    base = dict(Bn=0.20, Ly=56.0, Ny=256, ppc=80, w0=0.20, t1=8.0, t_end=28.0, c_r=7.0, eq_mode='ff')

    # Base 33 physical configurations (seed 42 primary + Scan E controls including c_r=12 electron controls)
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

        # Scan B1: Plasma beta scan at fixed bg=0.30, bg=0.00, and bg=1.00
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
        dict(**{**base, 'c_r': 12.0}, scan='E', label='E_b200_cr12', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.50, Te1=0.50),
    ]

    # Multi-seed ensembles for EVERY nonthermal-control comparison (Reviewer Request #1):
    # - 5 seeds [42, 1, 2, 3, 4] on A1_bg03 and A1_bg058; 4 seeds [42, 1, 2, 3] on A1_bg00
    # - 3 seeds [42, 1, 2] on A1_bg01, A1_bg10, low-beta peak (B1_bg*_b004), B1_bg03_b050,
    #   Scan B2 (Te0/Ti0), C_ABn3_bg0, C_ABT3_bg0, D_lb_AnT4_bg03
    # - 2 baseline seeds on null/suppressed endpoints (A1_bg20 [42,99]+fine, B1_bg03_b100,
    #   B1_bg03_b200 [42,1]+cr12, D_AnT4_bg0) -> 68 runs total, < 4 min on 10 CPUs!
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
        'B1_bg03_b200':   [1],
        'B2_TeTi02':      [1, 2],
        'B2_TeTi50':      [1, 2],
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


def print_table(title, labels, res_map):
    print(f"\n=== {title} (seed=42 baseline; bias-corrected tail excesses) ===")
    print(f"{'Label':15s} {'bg_a':>4s} {'b_as':>4s} {'btot':>4s} {'Wi%':>5s} {'We%':>5s} | "
          f"{'Ki%':>5s} {'thi%':>5s} {'NTi%':>4s} {'Ke%':>4s} {'the%':>5s} {'NTe%':>4s} | "
          f"{'PhiHi':>6s} {'Phiqe':>6s} | "
          f"{'I_L2c':>6s} {'I_sepc':>6s} {'Ev_c':>6s} {'Eu_c':>6s} | "
          f"{'seg':>4s} {'w1ex':>4s} {'Sg_p':>5s}")
    for lb in labels:
        r = res_map[lb]; th = r['theory']; mi = r['m2_i']; me = r['m2_e']
        print(f"{lb:15s} {th['bg_asym']:4.2f} {th['beta_asym']:4.2f} {th['beta_tot_asym']:4.2f} "
              f"{100*r['Wi_frac']:5.1f} {100*r['We_frac']:5.1f} | "
              f"{100*r['f_Ki']:5.1f} {100*r['f_th_i']:5.1f} {100*r['f_NT_i']:4.1f} "
              f"{100*r['f_Ke']:4.1f} {100*r['f_th_e']:5.1f} {100*r['f_NT_e']:4.1f} | "
              f"{100*r['Phi_Hi_frac']:+6.1f} {100*r['Phi_qe_frac']:+6.1f} | "
              f"{100*mi['inf']['df4_bm']:+6.2f} {100*mi['df4_bm_sep']:+6.2f} "
              f"{100*me['df4_bm_sep']:+6.2f} {100*me['u']['df4_bm_sep']:+6.2f} | "
              f"{mi['seg']:4.2f} {mi['w1_ex']:4.2f} {r['f_Sin_guide_pic']:5.3f}")


def main():
    t0 = time.perf_counter()
    print("=" * 106)
    print("PC-004850 VERIFICATION SUITE: MULTI-SEED, BIAS-CALIBRATED ASYMMETRIC GUIDE-FIELD ENERGY PARTITION")
    print("=" * 106)

    # --- PART 1: Analytical Theorems & Matched-Cell Pure-Maxwellian Calibration ---
    theo = verify_analytical_and_calibration()
    print("\n[PART 1] Analytical Control-Volume Identities, Core-Tail Theorems & Matched-Cell Calibration")
    print(f"  1000-trial random CV identity max relative error : {theo['max_err_ident']:.2e}")
    print(f"  Zhang et al. (2019) beta->0 limit max abs error  : {theo['max_err_zhang']:.2e}")
    print(f"  100-trial convex relativistic decomp max error   : {theo['max_err_rel']:.2e}")
    print(f"  Analytical Maxwellian f(>4T) = gammaincc(5/2, 4) : {100*F4_M:.4f}%")

    print("\n  Theorem 1 (Bimodal mixing artifact on Abova-Volkova et al. 2026 arXiv:2612.00889 cases):")
    print(f"  {'Case':6s} {'vA_as^2':>8s} {'beta_as':>8s} {'w1':>6s} {'T1/T2':>6s} {'dK_mix':>8s} {'df4_mix%':>9s} {'Snet(bg=1)/vA2':>15s}")
    for row in theo['av_rows']:
        print(f"  {row[0]:6s} {row[1]:8.3f} {row[2]:8.3f} {row[3]:6.3f} {row[4]:6.2f} {row[5]:8.4f} {100*row[6]:+9.3f} {row[7]:15.4f}")

    print("\n  Theorem 2 (Pure bi-Maxwellian spurious isotropic >4T excess vs Tpar/Tperp):")
    print("  " + " | ".join(f"a={a:.1f}: {100*v:+.2f}%" for a, v in theo['bm_artifacts'].items()))

    print("\n  Matched-Cell Pure-Maxwellian Calibration of analyze_snapshot (2 origin tags, 80 trials each):")
    print(f"  {'Profile':12s} {'ppc':>4s} | {'raw_sep%':>16s} | {'corr_sep% (SE)':>22s} | {'sd_MC%':>6s} {'std(z)':>6s} {'FP@3sd':>6s}")
    for nm, ppc, rm, rs, cm, cs, se, sdm, zsd, fp, ntr in theo['cal_rows']:
        print(f"  {nm:12s} {ppc:4d} | {100*rm:+6.2f}+/-{100*rs:4.2f}% | {100*cm:+6.3f}+/-{100*cs:4.2f}% ({100*se:4.2f}%) | "
              f"{100*sdm:6.2f} {zsd:6.2f} {fp:2d}/{ntr:<2d}")

    print("\n  Relativistic |v|<c Compression Audit on Pure Thermal Gases (theta = T / m c^2):")
    print(f"  {'theta':>6s} | {'Gauss-u df4(v)':>14s} {'Gauss-u df4(u)':>14s} | {'Maxw-Jutt df4(v)':>16s} {'Maxw-Jutt df4(u)':>16s}")
    for th_e, gv, gu, mv, mu in theo['rel_rows']:
        print(f"  {th_e:6.2f} | {100*gv:+13.2f}% {100*gu:+13.2f}% | {100*mv:+15.2f}% {100*mu:+15.2f}%")

    # --- PART 2: Parallel 1D3V Charge-Conserving PIC Suite ---
    cases = build_cases()
    def est_cost(c):
        n_max = max(c['n1'], c['n2']) * (2.5 if c.get('eq_mode', 'ff') == 'harris' else 1.0)
        B_max = np.sqrt(max(c['B1'], c['B2'])**2 + c['Bg']**2 + c['Bn']**2)
        dt = min(0.45 * (c['Ly'] / c['Ny']) / c['c_r'],
                 0.16 / (c['c_r'] * np.sqrt(c.get('mi_me', 25.0) * n_max)),
                 0.16 / (c.get('mi_me', 25.0) * B_max))
        return (c['Ny'] * c['ppc']) * (c['t_end'] / dt)
    ordered = sorted(cases, key=est_cost, reverse=True)
    n_workers = detect_workers(len(ordered))
    t_pic0 = time.perf_counter()
    print(f"\n[PART 2] Running {len(ordered)} charge-conserving TSC-Esirkepov 1D3V PIC simulations on {n_workers} workers...")

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        res_list = list(ex.map(run_pic_case, ordered))
    res_map = {r['label']: r for r in res_list}
    by_base = {}
    for r in res_list:
        by_base.setdefault(r['base_label'], []).append(r)
    print(f"  Completed {len(res_list)} PIC runs in {time.perf_counter() - t_pic0:.1f}s.")

    # --- Structured Seed-42 Partition Tables ---
    print_table("Scan A1: Guide field at FIXED beta_r = 0.20 (symmetric, Te=Ti=0.05)",
                ['A1_bg00', 'A1_bg01', 'A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20'], res_map)
    print_table("Scan A2: Guide field at FIXED TOTAL beta_tot = 0.20 (symmetric)",
                ['A1_bg00', 'A2_bg10_bt02', 'A2_bg20_bt02'], res_map)
    print_table("Scan B1: Plasma beta scan at fixed bg=0.30, bg=0.00, and bg=1.00",
                ['B1_bg03_b004', 'A1_bg03', 'B1_bg03_b050', 'B1_bg03_b100', 'B1_bg03_b200',
                 'B1_bg00_b004', 'A1_bg00', 'B1_bg00_b100',
                 'B1_bg10_b004', 'A1_bg10'], res_map)
    print_table("Scan B2: Upstream Te0/Ti0 at FIXED beta_r = 0.20 and FIXED bg = 0.30",
                ['B2_TeTi02', 'A1_bg03', 'B2_TeTi50'], res_map)
    print_table("Scan C: Magnetic-field asymmetry (ABn vs ABT at bg=0 and bg_asym=1.0)",
                ['C_S1_bg0', 'C_ABn3_bg0', 'C_ABT3_bg0', 'C_ABn3_bg1', 'C_ABT3_bg1'], res_map)
    print_table("Scan D: Pure density-temperature asymmetry AnT (fixed B1=B2=1 & beta_asym)",
                ['C_S1_bg0', 'D_AnT2_bg0', 'D_AnT4_bg0', 'D_AnT2_bg1', 'A1_bg03', 'D_lb_AnT4_bg03'], res_map)
    print_table("Scan E: Convergence & robustness controls (Ny, ppc, seed, Bn, mi/me, Harris, c/vA=12)",
                ['A1_bg03', 'E_bg03_Ny448', 'E_bg03_Bn15', 'E_bg03_mime100', 'E_bg03_cr12',
                 'A1_bg20', 'E_bg20_fine', 'E_bg20_seed99',
                 'B1_bg00_b100', 'E_bg00_b10_har', 'B1_bg03_b200', 'E_b200_cr12'], res_map)

    # --- Multi-Seed Nonthermal Ensemble Tables (Reviewer Requests #1 & #2) ---
    ms_order = [
        'A1_bg00', 'A1_bg01', 'A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20',
        'B1_bg03_b004', 'B1_bg03_b050', 'B1_bg03_b100', 'B1_bg03_b200',
        'B1_bg00_b004', 'B1_bg10_b004',
        'B2_TeTi02', 'B2_TeTi50',
        'C_ABn3_bg0', 'C_ABT3_bg0', 'D_AnT4_bg0', 'D_lb_AnT4_bg03',
    ]

    print("\n=== Multi-Seed Nonthermal Control Summary: IONS (Matched-Cell Bias-Corrected Level 3) ===")
    print(f"{'Regime':14s} {'N':>2s} | {'raw_rng%':>13s} {'bias%':>6s} | {'I_sep_corr% (mean+/-sd [min,max])':>34s} | {'z_I':>5s} | {'fNTi% (mean+/-sd [min,max])':>28s} | {'I_L2c%':>6s}")
    ms_ion = {}
    for lb in ms_order:
        arr = by_base[lb]
        ir = np.array([100.0 * r['m2_i']['df4_bm_sep_raw'] for r in arr])
        ib = np.array([100.0 * r['m2_i']['bias_sep'] for r in arr])
        ic = np.array([100.0 * r['m2_i']['df4_bm_sep'] for r in arr])
        zi = np.array([r['m2_i']['df4_bm_sep'] / (r['m2_i']['sd_sep'] + 1e-30) for r in arr])
        fnt = np.array([100.0 * r['f_NT_i'] for r in arr])
        l2 = np.array([100.0 * r['m2_i']['inf']['df4_bm'] for r in arr])
        ms_ion[lb] = dict(ic=ic, fnt=fnt, l2=l2, zi=zi)
        print(f"{lb:14s} {len(arr):2d} | [{ir.min():+5.1f},{ir.max():+5.1f}] {ib.mean():+6.2f} | "
              f"{ic.mean():+6.2f}+/-{ic.std(ddof=1):4.2f} [{ic.min():+5.1f},{ic.max():+5.1f}]        | "
              f"{zi.mean():+5.1f} | {fnt.mean():5.2f}+/-{fnt.std(ddof=1):4.2f} [{fnt.min():4.2f},{fnt.max():4.2f}]   | {l2.mean():+6.2f}")

    print("\n=== Multi-Seed Electron Re-Assessment (Matched-Cell Bias-Corrected 3-vel v vs 4-vel u & Kurtoses) ===")
    print(f"{'Regime':14s} {'N':>2s} {'th_e':>5s} {'bias%':>6s} | {'Ev_corr% (mean+/-sd [min,max])':>31s} | {'Eu_corr% (mean+/-sd [min,max])':>31s} | {'Kp_u':>4s} {'Kt_u':>4s} {'fNTe_v':>6s} {'fNTe_u':>6s}")
    ms_elec = {}
    for lb in ms_order:
        arr = by_base[lb]
        th_e = float(np.mean([r['m2_e']['theta_eff'] for r in arr]))
        eb = np.array([100.0 * r['m2_e']['bias_sep'] for r in arr])
        ev = np.array([100.0 * r['m2_e']['df4_bm_sep'] for r in arr])
        eu = np.array([100.0 * r['m2_e']['u']['df4_bm_sep'] for r in arr])
        kp = float(np.mean([0.5 * (r['m2_e']['u']['s1']['K_par'] + r['m2_e']['u']['s2']['K_par']) for r in arr]))
        kt = float(np.mean([0.5 * (r['m2_e']['u']['s1']['K_perp'] + r['m2_e']['u']['s2']['K_perp']) for r in arr]))
        fv = np.array([100.0 * r['f_NT_e'] for r in arr])
        fu = np.array([100.0 * r['f_NT_e_u'] for r in arr])
        ms_elec[lb] = dict(ev=ev, eu=eu, fv=fv, fu=fu, kp=kp, kt=kt)
        print(f"{lb:14s} {len(arr):2d} {th_e:5.3f} {eb.mean():+6.2f} | "
              f"{ev.mean():+6.2f}+/-{ev.std(ddof=1):4.2f} [{ev.min():+5.1f},{ev.max():+5.1f}]     | "
              f"{eu.mean():+6.2f}+/-{eu.std(ddof=1):4.2f} [{eu.min():+5.1f},{eu.max():+5.1f}]     | "
              f"{kp:4.2f} {kt:4.2f} {fv.mean():6.2f} {fu.mean():6.2f}")

    # --- Pairwise Welch t-tests on Multi-Seed Ion Tail Excess Rankings ---
    print("\n=== Pairwise Welch t-Tests on Multi-Seed Bias-Corrected Ion Tail Excess (Delta f_4,i^BM,sep,corr) ===")
    pairs = [
        ('B2_TeTi50',      'A1_bg03',        'Primary #1 (beta_i via Te/Ti: 0.033 vs 0.100)'),
        ('A1_bg03',        'B2_TeTi02',      'Primary #1 (beta_i via Te/Ti: 0.100 vs 0.167)'),
        ('B1_bg03_b004',   'A1_bg03',        'Primary #1 (beta_r: 0.04 vs 0.20 at bg=0.3)'),
        ('A1_bg03',        'B1_bg03_b050',   'Primary #1 (beta_r: 0.20 vs 0.50 at bg=0.3)'),
        ('B1_bg03_b050',   'B1_bg03_b100',   'Primary #1 (beta_r: 0.50 vs 1.00 at bg=0.3)'),
        ('B1_bg03_b004',   'B1_bg00_b004',   'Primary #2 (bg=0.3 vs 0.0 at beta_r=0.04)'),
        ('B1_bg03_b004',   'B1_bg10_b004',   'Primary #2 (bg=0.3 vs 1.0 at beta_r=0.04)'),
        ('A1_bg03',        'A1_bg00',        'Primary #2 (bg=0.3 vs 0.0 at beta_r=0.20)'),
        ('A1_bg03',        'A1_bg01',        'Overlapping check (bg=0.3 vs 0.1 at beta_r=0.20)'),
        ('A1_bg03',        'A1_bg058',       'Primary #2 (bg=0.3 vs 0.58 at beta_r=0.20)'),
        ('A1_bg03',        'A1_bg10',        'Primary #2 (bg=0.3 vs 1.0 at beta_r=0.20)'),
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
        print(f"  {a:14s} vs {b:14s}: diff={diff:+6.2f}+/-{se:4.2f}%, t={t_val:+5.2f}, p={p_val:.4f} [{sig:14s}] | {desc}")

    # --- Explicit EM Control-Volume Transfer Audit (seed=42) ---
    print("\n=== Explicit Control-Volume Electromagnetic Transfer Audit ([t1, t2] = [8, 28] Omega_ci^-1, seed=42) ===")
    print(f"  {'Label':15s} {'Srec_in':>8s} {'Sgd_in':>8s} {'-dUem':>8s} {'E_f2p':>8s} {'JE_rel':>9s} {'Sg/S_p':>7s} {'Sg/S_t':>7s} {'PhiHi%':>7s} {'PhiHe%':>7s} {'Phiqe%':>7s}")
    for lb in ['A1_bg00', 'A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20', 'B1_bg03_b004', 'B1_bg03_b200',
               'C_ABn3_bg0', 'C_ABT3_bg0', 'C_ABn3_bg1', 'C_ABT3_bg1', 'D_AnT4_bg0']:
        r = res_map[lb]
        print(f"  {lb:15s} {r['Srec_in']:+8.4f} {r['Sguide_in']:+8.4f} {r['minus_dUem']:+8.4f} {r['E_f2p']:+8.4f} "
              f"{r['poynt_JE_rel']:9.2e} {r['f_Sin_guide_pic']:7.3f} {r['theory']['f_Sin_guide']:7.3f} "
              f"{100*r['Phi_Hi_frac']:+7.1f} {100*r['Phi_He_frac']:+7.1f} {100*r['Phi_qe_frac']:+7.1f}")

    # --- Relativistic Electron Control c/v_A = 7 vs 12 ---
    print("\n=== Relativistic Speed-of-Light Electron Audit (c/v_A0 = 7 vs 12) ===")
    for lb7, lb12 in [('A1_bg03', 'E_bg03_cr12'), ('B1_bg03_b200', 'E_b200_cr12')]:
        r7, r12 = res_map[lb7], res_map[lb12]
        e7, e12 = r7['m2_e'], r12['m2_e']
        print(f"  {lb7:13s} (c=7,  th_e={e7['theta_eff']:.3f}): Ev_corr={100*e7['df4_bm_sep']:+6.2f}%, Eu_corr={100*e7['u']['df4_bm_sep']:+6.2f}%, "
              f"Kp_u={0.5*(e7['u']['s1']['K_par']+e7['u']['s2']['K_par']):.2f}, Kt_u={0.5*(e7['u']['s1']['K_perp']+e7['u']['s2']['K_perp']):.2f}")
        print(f"  {lb12:13s} (c=12, th_e={e12['theta_eff']:.3f}): Ev_corr={100*e12['df4_bm_sep']:+6.2f}%, Eu_corr={100*e12['u']['df4_bm_sep']:+6.2f}%, "
              f"Kp_u={0.5*(e12['u']['s1']['K_par']+e12['u']['s2']['K_par']):.2f}, Kt_u={0.5*(e12['u']['s1']['K_perp']+e12['u']['s2']['K_perp']):.2f}")

    # --- Time-Window Invariance Sub-Window Checks ---
    print("\n=== Time-Window Invariance Sub-Window Checks ([8,18] vs [18,28], seed=42) ===")
    for lb in ['A1_bg03', 'A1_bg10']:
        sw = res_map[lb]['subwin']
        print(f"  {lb:10s}: Wi(h1/h2)={100*sw['h1_Wi']:.1f}/{100*sw['h2_Wi']:.1f}%, "
              f"Ki(h1/h2)={100*sw['h1_Ki']:.1f}/{100*sw['h2_Ki']:.1f}%, "
              f"Hi(h1/h2)={100*sw['h1_Hi']:.1f}/{100*sw['h2_Hi']:.1f}%")

    # --- PART 3: Global Conservation, Scaling & Multi-Seed Statistical Assertions ---
    max_g = max(r['max_gauss'] for r in res_list)
    max_p = max(r['poynt_JE_rel'] for r in res_list)
    max_b = max(r['boris_JE_rel'] for r in res_list)
    max_ti = max(r['tele_i_err'] for r in res_list)
    max_te = max(r['tele_e_err'] for r in res_list)
    max_sum_err = max(abs((r['f_Ki'] + r['f_th_i'] + r['f_NT_i'] + r['f_Ke'] + r['f_th_e'] + r['f_NT_e'])
                          - (r['Wi_frac'] + r['We_frac'])) for r in res_list)

    print(f"\n[PART 3] Global Conservation & Closure Audit Across All {len(res_list)} PIC Runs")
    print(f"  max |div(E) - c^2 rho|              = {max_g:.2e}  (assert < 1e-10)")
    print(f"  max |E_f2p(Poynt) - J.E| / |E_f2p|  = {max_p:.2e}  (assert < 2e-4)")
    print(f"  max |W_Boris - J.E| / |E_f2p|       = {max_b:.2e}  (assert < 6e-2)")
    print(f"  max ion  telescoping error          = {max_ti:.2e}  (assert < 1e-13)")
    print(f"  max elec telescoping error          = {max_te:.2e}  (assert < 1e-13)")
    print(f"  max 6-channel vs W_Boris sum error  = {max_sum_err:.2e}  (assert < 3e-2)")

    assert max_g < 1e-10
    assert max_p < 2e-4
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
    assert res_map['B1_bg03_b200']['Phi_Hi_frac'] < -0.12
    assert res_map['C_ABn3_bg0']['Phi_Hi_frac'] < -0.10 and res_map['C_ABn3_bg0']['Phi_qe_frac'] > 0.04

    # Claim 5: Statistically significant multi-seed nonthermal ion controls (all p < 0.02!)
    # (a) Primary control #1: upstream ion beta (beta_i), decoupled from beta_r and beta_e
    assert pair_stats[('B2_TeTi50', 'A1_bg03')][3] < 0.01 and pair_stats[('B2_TeTi50', 'A1_bg03')][0] > 6.0
    assert pair_stats[('A1_bg03', 'B2_TeTi02')][3] < 0.02 and pair_stats[('A1_bg03', 'B2_TeTi02')][0] > 2.5
    assert pair_stats[('B1_bg03_b004', 'A1_bg03')][3] < 0.005
    assert pair_stats[('A1_bg03', 'B1_bg03_b050')][3] < 0.005
    assert pair_stats[('B1_bg03_b050', 'B1_bg03_b100')][3] < 0.02
    assert abs(ms_ion['B1_bg03_b100']['ic'].mean()) < 1.0 and abs(ms_ion['B1_bg03_b200']['ic'].mean()) < 1.5
    # (b) Primary control #2: non-monotonic weak guide-field window (peak around bg ~ 0.1-0.3)
    assert pair_stats[('B1_bg03_b004', 'B1_bg00_b004')][3] < 0.02
    assert pair_stats[('B1_bg03_b004', 'B1_bg10_b004')][3] < 0.02
    assert pair_stats[('A1_bg03', 'A1_bg00')][3] < 0.01
    assert pair_stats[('A1_bg03', 'A1_bg058')][3] < 0.01
    assert pair_stats[('A1_bg03', 'A1_bg10')][3] < 0.005
    assert ms_ion['A1_bg20']['ic'].mean() < 2.0 and res_map['A1_bg20']['m2_i']['seg'] > 0.95
    # (c) Asymmetry mechanism separation across all seeds
    assert ms_ion['D_AnT4_bg0']['l2'].mean() > 12.0 and (ms_ion['D_AnT4_bg0']['l2'].mean() - ms_ion['D_AnT4_bg0']['ic'].mean()) > 10.0
    assert ms_ion['D_lb_AnT4_bg03']['l2'].mean() > 11.0 and (ms_ion['D_lb_AnT4_bg03']['l2'].mean() - ms_ion['D_lb_AnT4_bg03']['ic'].mean()) > 9.0
    assert pair_stats[('A1_bg03', 'D_lb_AnT4_bg03')][3] < 0.005
    assert ms_ion['C_ABT3_bg0']['ic'].mean() < 2.5 and ms_ion['C_ABn3_bg0']['ic'].mean() < 3.0
    # (d) Revised electron assessment: NO power-law nonthermal electron tail in 3-vel across all runs,
    #     AND low-beta runs are consistent with Maxwellian (NOT strictly sub-Maxwellian everywhere!),
    #     AND c/v_A=12 confirms |v|<c compression drives high-beta negative Ev_corr!
    max_fNTe_v = max(r['f_NT_e'] for r in res_list)
    max_ev_corr = max(r['m2_e']['df4_bm_sep'] for r in res_list)
    assert max_fNTe_v == 0.0, f"Unexpected nonzero 3-vel electron f_NT_e: {max_fNTe_v}"
    assert max_ev_corr > -0.005, f"Expected near-zero/positive bias-corrected low-beta Ev_corr, got {max_ev_corr}"
    assert abs(ms_elec['B1_bg10_b004']['ev'].mean()) < 1.5
    assert abs(res_map['E_b200_cr12']['m2_e']['df4_bm_sep']) < 0.65 * abs(res_map['B1_bg03_b200']['m2_e']['df4_bm_sep'])
    print(f"  Electron re-assessment: max f_NT,e^(v) = {100*max_fNTe_v:.2f}%, max Ev_corr = {100*max_ev_corr:+.2f}% across all {len(res_list)} runs; "
          f"low-beta Ev_corr mean = {ms_elec['B1_bg10_b004']['ev'].mean():+.2f}% (b004,bg1.0), "
          f"{ms_elec['B1_bg03_b004']['ev'].mean():+.2f}% (b004,bg0.3) -> consistent with Maxwellian!")

    # Claim 6: Mass-ratio scaling check vs Shay et al. (2014) (m_i/m_e = 25 -> 100)
    te_ratio = res_map['E_bg03_mime100']['f_th_e'] / res_map['A1_bg03']['f_th_e']
    shay_pred = (100.0 / 25.0) ** (-0.13)
    assert abs(te_ratio - shay_pred) < 0.15 and res_map['E_bg03_mime100']['f_Ke'] < 0.35 * res_map['A1_bg03']['f_Ke']
    assert abs(res_map['E_bg03_mime100']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.03
    print(f"  mi/me=25->100 check: f_th_e ratio = {te_ratio:.3f} (Shay 2014 scaling = {shay_pred:.3f}), "
          f"f_Ke drops {100*res_map['A1_bg03']['f_Ke']:.2f}% -> {100*res_map['E_bg03_mime100']['f_Ke']:.2f}%")

    # Claim 7: Grid, Bn, and equilibrium convergence controls
    assert abs(res_map['E_bg03_Ny448']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.02
    assert abs(res_map['E_bg03_Bn15']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.02
    assert abs(res_map['E_bg00_b10_har']['Wi_frac'] - res_map['B1_bg00_b100']['Wi_frac']) < 0.06

    wall_total = time.perf_counter() - t0
    print(f"\nALL ANALYTICAL, CALIBRATION, CONSERVATION, MULTI-SEED, AND CONVERGENCE ASSERTIONS PASSED! (wall = {wall_total:.1f}s)")
    assert wall_total < 300.0, f"Exceeded 5-minute runtime cap: {wall_total:.1f}s"


if __name__ == '__main__':
    main()
