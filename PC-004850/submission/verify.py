#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-004850:
Energy partition in single-X-line collisionless magnetic reconnection.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Reproduces every analytical identity, core-tail artifact theorem, kinetic 1D3V
charge-conserving TSC-Esirkepov PIC control-volume simulation, ceteris-paribus
parameter scan, and convergence control reported in SOLUTION.md.
"""

import os
import time
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np
from scipy.special import gammaincc
from scipy.integrate import quad
from concurrent.futures import ProcessPoolExecutor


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
# PART 1: EXACT ANALYTICAL CONTROL-VOLUME & CORE-TAIL THEOREMS
# =============================================================================

def asymmetric_cv_theory(B1, B2, Bg, n1, n2, Ti1, Te1, Ti2=None, Te2=None):
    """Exact asymmetric + finite-guide-field + finite-beta CV identities (4*pi=1, m_i=1)."""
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

    f4_M = float(gammaincc(2.5, 4.0))

    def bimodal_stats(T1, T2):
        Tm = w1 * T1 + w2 * T2
        dK = (w1 * w2 * (T1 - T2)**2) / (Tm**2 + 1e-30)
        f4 = (w1 * T1 * float(gammaincc(2.5, 4.0 * Tm / T1))
              + w2 * T2 * float(gammaincc(2.5, 4.0 * Tm / T2))) / (Tm + 1e-30)
        return dK, f4 - f4_M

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


def verify_analytical_theorems():
    rng = np.random.default_rng(2026)

    # 1. Randomized verification of all asymmetric + finite-guide-field CV identities (1000 trials)
    max_err_ident = 0.0
    for _ in range(1000):
        B1 = rng.uniform(0.3, 2.0); B2 = rng.uniform(0.3, 2.0)
        Bg = rng.uniform(0.0, 3.0)
        n1 = rng.uniform(0.2, 5.0); n2 = rng.uniform(0.2, 5.0)
        P1 = max(0.05, 0.5 * (B2**2 - B1**2) + rng.uniform(0.05, 2.0))
        P2 = P1 + 0.5 * (B1**2 - B2**2)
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
    assert max_err_ident < 1e-13, f"CV identity residual too large: {max_err_ident}"

    # 2. Exact reduction of magnetized guide-field Poynting bypass to Zhang et al. (2019) as beta -> 0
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
    # Critical guide field check: f_Kiz == 0 at bg = 1/sqrt(3)
    assert abs(zhang_rows[2][3]) < 1e-14 and zhang_rows[1][3] < 0.0 and zhang_rows[3][3] > 0.0

    # 3. Exact convex relativistic bulk/internal/enthalpy/heat identity (100 random ensembles)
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
        assert np.all(de_int >= -1e-12), "Relativistic convexity violated"
        U_tot = np.mean(eps); K_b = e_b; U_int = np.mean(de_int)
        F_y = np.mean(eps * v[:, 1])
        K_y = e_b * V[1]
        H_y = U_int * V[1] + np.mean((w @ p_b) * w[:, 1])
        q_y = np.mean(de_int * w[:, 1])
        max_err_rel = max(max_err_rel, abs(U_tot - (K_b + U_int)) / U_tot,
                          abs(F_y - (K_y + H_y + q_y)) / (abs(F_y) + 1e-12))
    assert max_err_rel < 1e-13

    # 4. Theorem 1 (Bimodal two-temperature mixing artifact on Abova-Volkova et al. 2026 benchmarks)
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

    # 5. Theorem 2 (Exact pure bi-Maxwellian spurious isotropic >4T excess vs alpha = Tpar/Tperp)
    f4_M = float(gammaincc(2.5, 4.0))
    bm_artifacts = {}
    for alpha in [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0]:
        Teff = (alpha + 2.0) / 3.0; cthr = 4.0 * Teff

        def integrand(u):
            xp = u * u; e_par = alpha * xp
            val = (e_par + 1.0) if e_par >= cthr else np.exp(-(cthr - e_par)) * (cthr + 1.0)
            return (2.0 / np.sqrt(np.pi)) * np.exp(-xp) * val

        num, _ = quad(integrand, 0.0, np.inf, limit=200)
        bm_artifacts[alpha] = num / (1.5 * Teff) - f4_M
    assert abs(bm_artifacts[1.0]) < 1e-12 and bm_artifacts[4.0] > 0.09 and bm_artifacts[6.0] > 0.135

    # 6. Pure-Maxwellian Monte Carlo noise-floor calibration for unbiased df4_BM (N = 8000)
    df4_mc = []
    for _ in range(400):
        v = rng.normal(0.0, 1.0, (8000, 3))
        xi = 0.5 * np.sum(v**2, axis=1)
        df4_mc.append(float(np.sum(xi[xi > 4.0]) / np.sum(xi)) - f4_M)
    mc_mean = float(np.mean(df4_mc)); mc_std = float(np.std(df4_mc))
    assert abs(mc_mean) < 0.002 and mc_std < 0.01

    return dict(
        max_err_ident=max_err_ident, max_err_zhang=max_err_zhang, max_err_rel=max_err_rel,
        zhang_rows=zhang_rows, av_rows=av_rows, bm_artifacts=bm_artifacts,
        f4_M=f4_M, mc_mean=mc_mean, mc_std=mc_std,
    )


# =============================================================================
# PART 2: EXACT CHARGE-CONSERVING TSC-ESIRKEPOV 1D3V RELATIVISTIC PIC ENGINE
# =============================================================================

def pad_periodic(arr, ng=3):
    return np.concatenate((arr[-ng:], arr, arr[:ng]))


def fold_periodic(buf, N, ng=3):
    out = buf[ng:ng + N].copy()
    out[-ng:] += buf[:ng]
    out[:ng] += buf[ng + N:]
    return out


def analyze_snapshot(y, ux, uy, uz, w_p, tag, m, c_r, dy, Ny, iL, iR, Bx_a, Bz_a, Bn, y0):
    """
    Computes exact convex relativistic bulk/internal split inside CV [iL, iR)
    plus the 4-level hierarchical core-tail decomposition on the exhaust:
      Level 0: df4_iso    (exhaust-averaged isotropic Maxwellian excess)
      Level 1: df4_loc    (local cell-wise isotropic excess, removes spatial gradients)
      Level 2: df4_bm     (local bi-Maxwellian whitened excess, removes Tpar/Tperp anisotropy)
      Level 3: df4_bm_sep (origin-separated side-1 / side-2 local bi-Maxwellian excess,
                           removes collisionless two-temperature interpenetration!)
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
    px_b = m * gV * Vx; py_b = m * gV * Vy; pz_b = m * gV * Vz

    wx_all = vx - Vx[ic]; wy_all = vy - Vy[ic]; wz_all = vz - Vz[ic]
    de_int = np.maximum(0.0, eps_lab - e_bulk[ic] - (px_b[ic]*wx_all + py_b[ic]*wy_all + pz_b[ic]*wz_all))

    c_sl = slice(iL, iR)
    yL = iL * dy; yR = iR * dy
    m_cv = (y >= yL) & (y < yR)
    U_tot_cv = float(np.sum(w_p[m_cv] * eps_lab[m_cv]))
    K_tot_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl]) * dy)
    K_x_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl] * (Vx[c_sl]**2 / (V2[c_sl] + 1e-30))) * dy)
    K_z_cv = float(np.sum(ns[c_sl] * e_bulk[c_sl] * (Vz[c_sl]**2 / (V2[c_sl] + 1e-30))) * dy)
    U_int_cv = U_tot_cv - K_tot_cv

    # Exhaust window inside CV: |Vx| > 0.20 * max(|Vx|)
    Vx_cv = np.abs(Vx[iL:iR]); Vx_max = float(np.max(Vx_cv))
    ex_rel = np.where(Vx_cv > 0.20 * Vx_max)[0]
    if len(ex_rel) == 0:
        ex_rel = np.arange(iR - iL)
    ex_idx = ex_rel + iL
    y_lo = ex_idx[0] * dy; y_hi = (ex_idx[-1] + 1) * dy

    Bxc = 0.5 * (Bx_a + np.roll(Bx_a, -1)); Bzc = 0.5 * (Bz_a + np.roll(Bz_a, -1))
    Bmag = np.sqrt(Bxc**2 + Bn**2 + Bzc**2) + 1e-30
    bx_c = Bxc / Bmag; by_c = Bn / Bmag; bz_c = Bzc / Bmag
    f4_M = float(gammaincc(2.5, 4.0))

    def subset_metrics(mask_sub):
        if not np.any(mask_sub):
            return dict(U_ex=0.0, U_NT_bm=0.0, df4_bm=0.0, df4_loc=0.0, df4_iso=0.0,
                        DKL_bm=0.0, K_par=3.0, K_perp=2.0, Tpar=0.0, Tperp=0.0, aniso=1.0, W=0.0)
        ws = w_p[mask_sub]; ics = ic[mask_sub]
        W = float(np.sum(ws)) + 1e-30
        ns_sub = np.bincount(ics, weights=ws, minlength=Ny) + 1e-30
        # Subset's own local cell bulk velocity (critical for clean origin-separated statistics!)
        Vxs = np.bincount(ics, weights=ws * vx[mask_sub], minlength=Ny) / ns_sub
        Vys = np.bincount(ics, weights=ws * vy[mask_sub], minlength=Ny) / ns_sub
        Vzs = np.bincount(ics, weights=ws * vz[mask_sub], minlength=Ny) / ns_sub
        wx = vx[mask_sub] - Vxs[ics]; wy = vy[mask_sub] - Vys[ics]; wz = vz[mask_sub] - Vzs[ics]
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

        df4_bm  = float(np.sum(ws[xi_bm > 4.0] * es[xi_bm > 4.0]) / (U_ex + 1e-30)) - f4_M
        df4_loc = float(np.sum(ws[x_loc > 4.0] * es[x_loc > 4.0]) / (U_ex + 1e-30)) - f4_M
        df4_iso = float(np.sum(ws[x_iso > 4.0] * es[x_iso > 4.0]) / (U_ex + 1e-30)) - f4_M

        xmax = max(10.0, float(np.max(xi_bm)) * 1.005)
        edges = np.concatenate([np.linspace(0.0, 3.0, 16), np.geomspace(3.0, xmax, 16)[1:]])
        dx = np.diff(edges); xc = 0.5 * (edges[:-1] + edges[1:])
        hw, _ = np.histogram(xi_bm, bins=edges, weights=ws)
        g_bm = hw / (W * dx + 1e-30)
        g_M = (2.0 / np.sqrt(np.pi)) * np.sqrt(xc) * np.exp(-xc)
        nz = (g_bm > 0) & (g_M > 1e-300)
        DKL_bm = float(np.sum(g_bm[nz] * np.log(g_bm[nz] / g_M[nz]) * dx[nz]))

        up = vp / np.sqrt(Tpar_c[ics] / m + 1e-30)
        K_par = float(np.sum(ws * up**4) / W)
        uperp2 = vp2 / (2.0 * Tperp_c[ics] / m + 1e-30)
        K_perp = float(np.sum(ws * uperp2**2) / W)

        Tpar_ex = float(m * np.sum(ws * vp*vp) / W)
        Tperp_ex = float(0.5 * m * np.sum(ws * vp2) / W)
        N_sub = int(np.sum(mask_sub))
        # Exact pure-Maxwellian 2.5-sigma detection floor (sigma_0 = 0.660 calibrated in Part 1)
        sig_thr = 2.5 * 0.660 / np.sqrt(max(1, N_sub))
        U_NT_bm = (df4_bm * U_ex) if (df4_bm > sig_thr) else 0.0
        return dict(
            U_ex=U_ex, U_NT_bm=U_NT_bm, N=N_sub,
            df4_bm=df4_bm, df4_loc=df4_loc, df4_iso=df4_iso,
            DKL_bm=DKL_bm, K_par=K_par, K_perp=K_perp,
            Tpar=Tpar_ex, Tperp=Tperp_ex, aniso=Tpar_ex / (Tperp_ex + 1e-30), W=W,
        )

    m_ex = (y >= y_lo) & (y < y_hi)
    m_s1 = m_ex & (tag == 1); m_s2 = m_ex & (tag == 2)
    m_inf = m_s1 | m_s2

    st_inf = subset_metrics(m_inf)
    st_s1 = subset_metrics(m_s1)
    st_s2 = subset_metrics(m_s2)

    # Energy-weighted origin-separated genuine non-Gaussian excess (Level 3!)
    U_sep_tot = st_s1['U_ex'] + st_s2['U_ex'] + 1e-30
    df4_bm_sep = (st_s1['U_ex'] * st_s1['df4_bm'] + st_s2['U_ex'] * st_s2['df4_bm']) / U_sep_tot
    U_NT_bm_sep = st_s1['U_NT_bm'] + st_s2['U_NT_bm']

    W_all = float(np.sum(w_p[m_ex])) + 1e-30
    W1 = st_s1['W']; W2 = st_s2['W']
    f_sheet = 1.0 - (W1 + W2) / W_all
    w1_ex = W1 / (W1 + W2 + 1e-30)
    y1_mean = float(np.sum(w_p[m_s1] * (y[m_s1] - y0)) / (W1 + 1e-30))
    y2_mean = float(np.sum(w_p[m_s2] * (y[m_s2] - y0)) / (W2 + 1e-30))
    seg = abs(y2_mean - y1_mean) / (0.5 * (y_hi - y_lo) + 1e-30)
    cross1 = float(np.sum(w_p[m_s1 & (y > y0)]) / (W1 + 1e-30))
    cross2 = float(np.sum(w_p[m_s2 & (y < y0)]) / (W2 + 1e-30))

    return dict(
        U_tot=U_tot_cv, K_tot=K_tot_cv, K_x=K_x_cv, K_z=K_z_cv, U_int=U_int_cv,
        Vx_max=Vx_max, ex_width=float(y_hi - y_lo),
        f_sheet=f_sheet, w1_ex=w1_ex, seg=seg, cross1=cross1, cross2=cross2,
        inf=st_inf, s1=st_s1, s2=st_s2,
        df4_bm_sep=df4_bm_sep, U_NT_bm_sep=U_NT_bm_sep,
    )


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

    def interp_and_cache(Ex_p, Ey_p, Ez_p, Bx_p, Bz_p, y):
        s0 = y * inv_dy - 0.5; i0 = np.rint(s0).astype(np.int32); d0 = s0 - i0
        wm0 = 0.5 * (0.5 - d0)**2; w0c = 0.75 - d0*d0; wp0 = 0.5 * (0.5 + d0)**2
        k0 = i0 + ng
        ex = wm0 * Ex_p[k0 - 1] + w0c * Ex_p[k0] + wp0 * Ex_p[k0 + 1]
        ez = wm0 * Ez_p[k0 - 1] + w0c * Ez_p[k0] + wp0 * Ez_p[k0 + 1]
        sf = s0 + 0.5; i0f = np.rint(sf).astype(np.int32); df = sf - i0f
        wmf = 0.5 * (0.5 - df)**2; w0f = 0.75 - df*df; wpf = 0.5 * (0.5 + df)**2
        kf = i0f + ng
        ey = wmf * Ey_p[kf - 1] + w0f * Ey_p[kf] + wpf * Ey_p[kf + 1]
        bx = wmf * Bx_p[kf - 1] + w0f * Bx_p[kf] + wpf * Bx_p[kf + 1]
        bz = wmf * Bz_p[kf - 1] + w0f * Bz_p[kf] + wpf * Bz_p[kf + 1]
        return ex, ey, ez, bx, bz, s0, i0, k0, wm0, wp0

    def boris_push(ux, uy, uz, ex, ey, ez, bx, by, bz, h):
        uxm = ux + h * ex; uym = uy + h * ey; uzm = uz + h * ez
        inv_g = 1.0 / np.sqrt(1.0 + (uxm*uxm + uym*uym + uzm*uzm) * inv_c2)
        tx = h * bx * inv_g; ty = h * by * inv_g; tz = h * bz * inv_g
        f2 = 2.0 / (1.0 + tx*tx + ty*ty + tz*tz)
        sx = tx * f2; sy = ty * f2; sz = tz * f2
        uxp = uxm + (uym * tz - uzm * ty); uyp = uym + (uzm * tx - uxm * tz); uzp = uzm + (uxm * ty - uym * tx)
        return (uxm + (uyp * sz - uzp * sy) + h * ex,
                uym + (uzp * sx - uxp * sz) + h * ey,
                uzm + (uxp * sy - uyp * sx) + h * ez)

    def deposit_esirkepov_fast(s0, i0, k0, wm0, wp0, y1, vx, vz, qw):
        s1 = y1 * inv_dy - 0.5; i1 = np.rint(s1).astype(np.int32); d1 = s1 - i1
        wm1 = 0.5 * (0.5 - d1)**2; wp1 = 0.5 * (0.5 + d1)**2; di = i1 - i0
        dC_m1 = np.where(di == -1, -wm1, 0.0)
        dC_0 = np.where(di == 0, 1.0 - wm1, np.where(di == 1, 1.0, wp1)) - (1.0 - wm0)
        dC_1 = np.where(di == 0, wp1, np.where(di == 1, 1.0 - wm1, 0.0)) - wp0
        dC_2 = np.where(di == 1, wp1, 0.0)
        Jy_p = (np.bincount(k0 - 1, weights=qw * dC_m1, minlength=Npad)
              + np.bincount(k0,     weights=qw * dC_0,  minlength=Npad)
              + np.bincount(k0 + 1, weights=qw * dC_1,  minlength=Npad)
              + np.bincount(k0 + 2, weights=qw * dC_2,  minlength=Npad))
        sm = 0.5 * (s0 + s1); im = np.rint(sm).astype(np.int32); dm = sm - im
        wmm = 0.5 * (0.5 - dm)**2; wm0c = 0.75 - dm*dm; wmp = 0.5 * (0.5 + dm)**2; km = im + ng
        qvx = qw * vx; qvz = qw * vz
        Jx_p = (np.bincount(km - 1, weights=qvx * wmm, minlength=Npad)
              + np.bincount(km,     weights=qvx * wm0c, minlength=Npad)
              + np.bincount(km + 1, weights=qvx * wmp, minlength=Npad))
        Jz_p = (np.bincount(km - 1, weights=qvz * wmm, minlength=Npad)
              + np.bincount(km,     weights=qvz * wm0c, minlength=Npad)
              + np.bincount(km + 1, weights=qvz * wmp, minlength=Npad))
        return fold_periodic(Jx_p, Ny, ng) * inv_dy, fold_periodic(Jy_p, Ny, ng) * inv_dt, fold_periodic(Jz_p, Ny, ng) * inv_dy

    def deposit_rho_fast(y, qw):
        s = y * inv_dy - 0.5; i0 = np.rint(s).astype(np.int32); d = s - i0; k0 = i0 + ng
        rho_p = (np.bincount(k0 - 1, weights=qw * 0.5*(0.5-d)**2, minlength=Npad)
               + np.bincount(k0,     weights=qw * (0.75 - d*d),  minlength=Npad)
               + np.bincount(k0 + 1, weights=qw * 0.5*(0.5+d)**2, minlength=Npad))
        return fold_periodic(rho_p, Ny, ng) * inv_dy

    z_p = pad_periodic(Ex, ng); Bx_p = pad_periodic(Bx, ng); Bz_p = pad_periodic(Bz, ng)
    _, _, _, bxi, bzi, *_ = interp_and_cache(z_p, z_p, z_p, Bx_p, Bz_p, yi)
    ui_x, ui_y, ui_z = boris_push(ui_x, ui_y, ui_z, 0.0, 0.0, 0.0, bxi, Bn, bzi, -0.25 * dt)
    _, _, _, bxe, bze, *_ = interp_and_cache(z_p, z_p, z_p, Bx_p, Bz_p, ye)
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
            if not np.any(m_f): continue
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

    for step in range(nsteps):
        dEz_dy_f = (Ez - np.roll(Ez, 1)) * inv_dy
        dEx_dy_f = (Ex - np.roll(Ex, 1)) * inv_dy
        Bx_n = Bx_half - 0.5 * dt * dEz_dy_f
        Bz_n = Bz_half + 0.5 * dt * dEx_dy_f

        if step == step1:
            Uem_cv_1 = cv_em_energy(Ex, Ey, Ez, Bx_n, Bz_n)
            m1_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0)
            m1_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0)
        elif step == step_mid and cfg.get('check_subwin', False):
            Uem_m = cv_em_energy(Ex, Ey, Ez, Bx_n, Bz_n)
            mm_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0)
            mm_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_n, Bz_n, Bn, y0)
            mid_rec = dict(
                Uem=Uem_m, Srec=cv_Srec_in, Sguide=cv_Sguide_in, Wi=W_boris_i, We=W_boris_e,
                Phi_Ki=Phi_Ki, Phi_Hi=Phi_Hi, Phi_qi=Phi_qi, Phi_Ke=Phi_Ke, Phi_He=Phi_He, Phi_qe=Phi_qe,
                mi=mm_i, me=mm_e,
            )

        in_win = (step >= step1)
        if in_win:
            in_i_old = (yi >= yL) & (yi < yR)
            in_e_old = (ye >= yL) & (ye < yR)

        Ex_p = pad_periodic(Ex, ng); Ey_p = pad_periodic(Ey, ng); Ez_p = pad_periodic(Ez, ng)
        Bx_p = pad_periodic(Bx_n, ng); Bz_p = pad_periodic(Bz_n, ng)

        exi, eyi, ezi, bxi, bzi, s0i, i0i, k0i, wm0i, wp0i = interp_and_cache(Ex_p, Ey_p, Ez_p, Bx_p, Bz_p, yi)
        ui_x, ui_y, ui_z = boris_push(ui_x, ui_y, ui_z, exi, eyi, ezi, bxi, Bn, bzi, hi_push)
        exe, eye, eze, bxe, bze, s0e, i0e, k0e, wm0e, wp0e = interp_and_cache(Ex_p, Ey_p, Ez_p, Bx_p, Bz_p, ye)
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

        yi = np.where(yi_new >= Ly, yi_new - Ly, np.where(yi_new < 0.0, yi_new + Ly, yi_new))
        ye = np.where(ye_new >= Ly, ye_new - Ly, np.where(ye_new < 0.0, ye_new + Ly, ye_new))

        if in_win:
            in_i_new = (yi >= yL) & (yi < yR)
            in_e_new = (ye >= yL) & (ye < yR)
            ex_i = in_i_old & (~in_i_new); en_i = (~in_i_old) & in_i_new
            ex_e = in_e_old & (~in_e_new); en_e = (~in_e_old) & in_e_new
            Phi_part_i += float(np.sum(w_p[ex_i] * ei_new[ex_i]) - np.sum(w_p[en_i] * ei_new[en_i]))
            Phi_part_e += float(np.sum(w_p[ex_e] * ee_new[ex_e]) - np.sum(w_p[en_e] * ee_new[en_e]))
            if (step - step1) % 2 == 0:
                w_dt = min(2, nsteps - step) * dt
                dKi, dHi, dqi = face_flux_exact_rel(yi, vix, viy, viz, ei_new, 1.0)
                dKe, dHe, dqe = face_flux_exact_rel(ye, vex, vey, vez, ee_new, me)
                Phi_Ki += dKi * w_dt; Phi_Hi += dHi * w_dt; Phi_qi += dqi * w_dt
                Phi_Ke += dKe * w_dt; Phi_He += dHe * w_dt; Phi_qe += dqe * w_dt

        ei_prev = ei_new; ee_prev = ee_new

        dBz_dy_c = (np.roll(Bz_half_new, -1) - Bz_half_new) * inv_dy
        dBx_dy_c = (np.roll(Bx_half_new, -1) - Bx_half_new) * inv_dy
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
    m2_i = analyze_snapshot(yi, ui_x, ui_y, ui_z, w_p, tag, 1.0, c_r, dy, Ny, iL, iR, Bx_end, Bz_end, Bn, y0)
    m2_e = analyze_snapshot(ye, ue_x, ue_y, ue_z, w_p, tag, me,  c_r, dy, Ny, iL, iR, Bx_end, Bz_end, Bn, y0)

    dUem = Uem_cv_2 - Uem_cv_1
    cv_S_in = cv_Srec_in + cv_Sguide_in
    E_f2p = cv_S_in - dUem
    E_jdotE = cv_Ji_dot_E + cv_Je_dot_E

    # 6-channel partition using Level-3 origin-separated genuine nonthermal energy!
    # Also record Level-2 (combined-inflow local BM) nonthermal share for transparent comparison.
    f_Ki = (m2_i['K_tot'] - m1_i['K_tot'] + Phi_Ki) / E_f2p
    f_Kix = (m2_i['K_x'] - m1_i['K_x']) / E_f2p
    f_Kiz = (m2_i['K_z'] - m1_i['K_z']) / E_f2p
    f_int_i = (m2_i['U_int'] - m1_i['U_int'] + Phi_Hi + Phi_qi) / E_f2p
    f_NT_i = max(0.0, (m2_i['U_NT_bm_sep'] - m1_i['U_NT_bm_sep']) / E_f2p)
    f_NT_i_L2 = max(0.0, (m2_i['inf']['U_NT_bm'] - m1_i['inf']['U_NT_bm']) / E_f2p)
    f_th_i = f_int_i - f_NT_i

    f_Ke = (m2_e['K_tot'] - m1_e['K_tot'] + Phi_Ke) / E_f2p
    f_int_e = (m2_e['U_int'] - m1_e['U_int'] + Phi_He + Phi_qe) / E_f2p
    f_NT_e = max(0.0, (m2_e['U_NT_bm_sep'] - m1_e['U_NT_bm_sep']) / E_f2p)
    f_NT_e_L2 = max(0.0, (m2_e['inf']['U_NT_bm'] - m1_e['inf']['U_NT_bm']) / E_f2p)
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
        label=label, scan=cfg['scan'], wall=wall, nsteps=nsteps,
        B1=B1, B2=B2, Bg=Bg, Bn=Bn, n1=n1, n2=n2, Ti1=Ti1, Te1=Te1, Ti2=Ti2, Te2=Te2,
        mi_me=mi_me, eq_mode=eq_mode, theory=th,
        max_gauss=max_gauss, E_f2p=E_f2p, Srec_in=cv_Srec_in, Sguide_in=cv_Sguide_in, minus_dUem=-dUem,
        f_Sin_guide_pic=cv_Sguide_in / (cv_S_in + 1e-30),
        poynt_JE_rel=abs(E_f2p - E_jdotE) / (abs(E_f2p) + 1e-30),
        boris_JE_rel=abs(W_boris_i + W_boris_e - E_jdotE) / (abs(E_f2p) + 1e-30),
        tele_i_err=abs((m2_i['U_tot'] - m1_i['U_tot'] + Phi_part_i) - W_boris_i) / (abs(E_f2p) + 1e-30),
        tele_e_err=abs((m2_e['U_tot'] - m1_e['U_tot'] + Phi_part_e) - W_boris_e) / (abs(E_f2p) + 1e-30),
        Wi_frac=W_boris_i / E_f2p, We_frac=W_boris_e / E_f2p,
        f_Ki=f_Ki, f_Kix=f_Kix, f_Kiz=f_Kiz, f_int_i=f_int_i, f_th_i=f_th_i, f_NT_i=f_NT_i, f_NT_i_L2=f_NT_i_L2,
        f_Ke=f_Ke, f_int_e=f_int_e, f_th_e=f_th_e, f_NT_e=f_NT_e, f_NT_e_L2=f_NT_e_L2,
        Phi_Hi_frac=Phi_Hi / E_f2p, Phi_qi_frac=Phi_qi / E_f2p,
        Phi_He_frac=Phi_He / E_f2p, Phi_qe_frac=Phi_qe / E_f2p,
        m2_i=m2_i, m2_e=m2_e, subwin=subwin,
    )


def build_cases():
    base = dict(Bn=0.20, Ly=56.0, Ny=256, ppc=80, w0=0.20, t1=8.0, t_end=28.0, c_r=7.0, eq_mode='ff')
    return [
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

        # Scan B1: Plasma beta scan at fixed bg=0.30 (NT peak), bg=0.00, and bg=1.00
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

        # Scan E: Convergence & robustness controls (grid, ppc, seed, Bn, mi/me, Harris equilibrium)
        dict(**{**base, 'Ny': 448}, scan='E', label='E_bg03_Ny448', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'Bn': 0.15, 't1': 10.67, 't_end': 37.33}, scan='E', label='E_bg03_Bn15', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'mi_me': 100.0, 'c_r': 10.0, 'Ny': 240, 'ppc': 75, 't1': 6.0, 't_end': 24.0}, scan='E', label='E_bg03_mime100', B1=1.0, B2=1.0, Bg=0.30, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'Ny': 360, 'ppc': 140}, scan='E', label='E_bg20_fine', B1=1.0, B2=1.0, Bg=2.00, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'seed': 99}, scan='E', label='E_bg20_seed99', B1=1.0, B2=1.0, Bg=2.00, n1=1.0, n2=1.0, Ti1=0.05, Te1=0.05),
        dict(**{**base, 'eq_mode': 'harris'}, scan='E', label='E_bg00_b10_har', B1=1.0, B2=1.0, Bg=0.00, n1=1.0, n2=1.0, Ti1=0.25, Te1=0.25),
    ]


def print_table(title, labels, res_map):
    print(f"\n=== {title} ===")
    print(f"{'Label':15s} {'bg_a':>4s} {'b_as':>4s} {'btot':>4s} {'Wi%':>5s} {'We%':>5s} | "
          f"{'Ki%':>5s} {'thi%':>5s} {'NTi%':>4s} {'Ke%':>4s} {'the%':>5s} {'NTe%':>4s} | "
          f"{'PhiHi':>6s} {'Phiqe':>6s} | "
          f"{'I_iso':>6s} {'I_BM':>6s} {'I_sep':>6s} {'E_BM':>6s} {'E_sep':>6s} | "
          f"{'seg':>4s} {'w1ex':>4s} {'Sg_p':>5s}")
    for lb in labels:
        r = res_map[lb]; th = r['theory']; mi = r['m2_i']; me = r['m2_e']
        print(f"{lb:15s} {th['bg_asym']:4.2f} {th['beta_asym']:4.2f} {th['beta_tot_asym']:4.2f} "
              f"{100*r['Wi_frac']:5.1f} {100*r['We_frac']:5.1f} | "
              f"{100*r['f_Ki']:5.1f} {100*r['f_th_i']:5.1f} {100*r['f_NT_i']:4.1f} "
              f"{100*r['f_Ke']:4.1f} {100*r['f_th_e']:5.1f} {100*r['f_NT_e']:4.1f} | "
              f"{100*r['Phi_Hi_frac']:+6.1f} {100*r['Phi_qe_frac']:+6.1f} | "
              f"{100*mi['inf']['df4_iso']:+6.2f} {100*mi['inf']['df4_bm']:+6.2f} {100*mi['df4_bm_sep']:+6.2f} "
              f"{100*me['inf']['df4_bm']:+6.2f} {100*me['df4_bm_sep']:+6.2f} | "
              f"{mi['seg']:4.2f} {mi['w1_ex']:4.2f} {r['f_Sin_guide_pic']:5.3f}")


def main():
    t0 = time.perf_counter()
    print("=" * 100)
    print("PC-004850 VERIFICATION SUITE: ASYMMETRIC + GUIDE-FIELD + FINITE-BETA RECONNECTION ENERGY PARTITION")
    print("=" * 100)

    # --- PART 1: Analytical Theorems ---
    theo = verify_analytical_theorems()
    print("\n[PART 1] Analytical Control-Volume & Core-Tail Artifact Theorems")
    print(f"  1000-trial random CV identity max relative error : {theo['max_err_ident']:.2e}")
    print(f"  Zhang et al. (2019) beta->0 limit max abs error  : {theo['max_err_zhang']:.2e}")
    print(f"  100-trial convex relativistic decomp max error   : {theo['max_err_rel']:.2e}")
    print(f"  Exact Maxwellian f(>4T) = gammaincc(5/2, 4)      : {100*theo['f4_M']:.4f}%")
    print(f"  Pure-Maxwellian MC noise floor (N=8000, 400 runs): df4 = {100*theo['mc_mean']:+.3f}% +/- {100*theo['mc_std']:.3f}%")

    print("\n  Theorem 1 (Bimodal mixing artifact on Abova-Volkova et al. 2026 arXiv:2612.00889 cases):")
    print(f"  {'Case':6s} {'vA_as^2':>8s} {'beta_as':>8s} {'w1':>6s} {'T1/T2':>6s} {'dK_mix':>8s} {'df4_mix%':>9s} {'Snet(bg=1)/vA2':>15s}")
    for row in theo['av_rows']:
        print(f"  {row[0]:6s} {row[1]:8.3f} {row[2]:8.3f} {row[3]:6.3f} {row[4]:6.2f} {row[5]:8.4f} {100*row[6]:+9.3f} {row[7]:15.4f}")

    print("\n  Theorem 2 (Pure bi-Maxwellian spurious isotropic >4T excess vs Tpar/Tperp):")
    print("  " + " | ".join(f"a={a:.1f}: {100*v:+.2f}%" for a, v in theo['bm_artifacts'].items()))

    # --- PART 2: Parallel 1D3V Charge-Conserving PIC Suite ---
    cases = build_cases()
    # Schedule longest cases first (LPT heuristic) to minimize parallel makespan on 10 CPUs!
    def est_cost(c):
        return (c['Ny'] * c['ppc']) * (c['t_end'] / 28.0) * max(1.0, np.sqrt(c['n1']), c['Bg'], c.get('mi_me', 25.0) / 25.0)
    ordered = sorted(cases, key=est_cost, reverse=True)
    n_workers = detect_workers(len(ordered))
    print(f"\n[PART 2] Running {len(ordered)} charge-conserving TSC-Esirkepov 1D3V PIC cases on {n_workers} workers...")

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        res_list = list(ex.map(run_pic_case, ordered))
    res_map = {r['label']: r for r in res_list}

    # --- Print structured tables ---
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
                ['C_S1_bg0', 'C_ABn3_bg0', 'C_ABT3_bg0',
                 'C_ABn3_bg1', 'C_ABT3_bg1'], res_map)
    print_table("Scan D: Pure density-temperature asymmetry AnT (fixed B1=B2=1 & beta_asym)",
                ['C_S1_bg0', 'D_AnT2_bg0', 'D_AnT4_bg0', 'D_AnT2_bg1',
                 'A1_bg03', 'D_lb_AnT4_bg03'], res_map)
    print_table("Scan E: Convergence & robustness controls (Ny, ppc, seed, Bn, mi/me, Harris)",
                ['A1_bg03', 'E_bg03_Ny448', 'E_bg03_Bn15', 'E_bg03_mime100',
                 'A1_bg20', 'E_bg20_fine', 'E_bg20_seed99',
                 'B1_bg00_b100', 'E_bg00_b10_har'], res_map)

    # Print explicit electromagnetic CV transfer audit for representative regimes
    print("\n=== Explicit Control-Volume Electromagnetic Transfer Audit ([t1, t2] = [8, 28] Omega_ci^-1) ===")
    print(f"  {'Label':15s} {'Srec_in':>8s} {'Sgd_in':>8s} {'-dUem':>8s} {'E_f2p':>8s} {'JE_rel':>9s} {'Sg/S_p':>7s} {'Sg/S_t':>7s} {'PhiHi%':>7s} {'PhiHe%':>7s} {'Phiqe%':>7s}")
    for lb in ['A1_bg00', 'A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20', 'B1_bg03_b004', 'B1_bg03_b200', 'C_ABn3_bg0', 'C_ABT3_bg0', 'C_ABn3_bg1', 'C_ABT3_bg1', 'D_AnT4_bg0']:
        r = res_map[lb]
        print(f"  {lb:15s} {r['Srec_in']:+8.4f} {r['Sguide_in']:+8.4f} {r['minus_dUem']:+8.4f} {r['E_f2p']:+8.4f} "
              f"{r['poynt_JE_rel']:9.2e} {r['f_Sin_guide_pic']:7.3f} {r['theory']['f_Sin_guide']:7.3f} "
              f"{100*r['Phi_Hi_frac']:+7.1f} {100*r['Phi_He_frac']:+7.1f} {100*r['Phi_qe_frac']:+7.1f}")

    # Print origin-separated side1 vs side2 diagnostic for key asymmetric & peak cases
    print("\n=== Origin-Separated Side-1 vs Side-2 Nonthermal Diagnostic (Level 2 vs Level 3) ===")
    for lb in ['B1_bg03_b004', 'A1_bg03', 'B2_TeTi50', 'C_ABT3_bg0', 'D_AnT4_bg0', 'D_lb_AnT4_bg03']:
        r = res_map[lb]; mi = r['m2_i']; me = r['m2_e']
        print(f"  {lb:15s} | ION df4_BM: comb={100*mi['inf']['df4_bm']:+6.2f}% -> s1={100*mi['s1']['df4_bm']:+6.2f}%, s2={100*mi['s2']['df4_bm']:+6.2f}% (sep={100*mi['df4_bm_sep']:+6.2f}%) | "
              f"ELEC df4_BM: comb={100*me['inf']['df4_bm']:+6.2f}% -> s1={100*me['s1']['df4_bm']:+6.2f}%, s2={100*me['s2']['df4_bm']:+6.2f}% (sep={100*me['df4_bm_sep']:+6.2f}%)")

    # Print time-window invariance sub-window checks
    print("\n=== Time-Window Invariance Sub-Window Checks ([8,18] vs [18,28]) ===")
    for lb in ['A1_bg03', 'A1_bg10']:
        sw = res_map[lb]['subwin']
        print(f"  {lb:10s}: Wi(h1/h2)={100*sw['h1_Wi']:.1f}/{100*sw['h2_Wi']:.1f}%, "
              f"Ki(h1/h2)={100*sw['h1_Ki']:.1f}/{100*sw['h2_Ki']:.1f}%, "
              f"Hi(h1/h2)={100*sw['h1_Hi']:.1f}/{100*sw['h2_Hi']:.1f}%")

    # --- PART 3: Strict Quantitative Assertions on ALL Key Claims ---
    max_g = max(r['max_gauss'] for r in res_list)
    max_p = max(r['poynt_JE_rel'] for r in res_list)
    max_b = max(r['boris_JE_rel'] for r in res_list)
    max_ti = max(r['tele_i_err'] for r in res_list)
    max_te = max(r['tele_e_err'] for r in res_list)
    max_sum_err = max(abs((r['f_Ki'] + r['f_th_i'] + r['f_NT_i'] + r['f_Ke'] + r['f_th_e'] + r['f_NT_e']) - (r['Wi_frac'] + r['We_frac'])) for r in res_list)

    print(f"\n[PART 3] Global Conservation & Closure Audit Across All {len(res_list)} PIC Runs")
    print(f"  max |div(E) - c^2 rho|              = {max_g:.2e}  (assert < 1e-10)")
    print(f"  max |E_f2p(Poynt) - J.E| / |E_f2p|  = {max_p:.2e}  (assert < 2e-4)")
    print(f"  max |W_Boris - J.E| / |E_f2p|       = {max_b:.2e}  (assert < 5e-2)")
    print(f"  max ion  telescoping error          = {max_ti:.2e}  (assert < 1e-13)")
    print(f"  max elec telescoping error          = {max_te:.2e}  (assert < 1e-13)")
    print(f"  max 6-channel vs W_Boris sum error  = {max_sum_err:.2e}  (assert < 3e-2)")

    assert max_g < 1e-10
    assert max_p < 2e-4
    assert max_b < 5e-2
    assert max_ti < 1e-13
    assert max_te < 1e-13
    assert max_sum_err < 3e-2

    # Claim 1: Incoming guide-field Poynting share matches exact b_{g,asym}^2/(1+b_{g,asym}^2)
    for lb in ['A1_bg03', 'A1_bg058', 'A1_bg10', 'A1_bg20']:
        r = res_map[lb]
        assert abs(r['f_Sin_guide_pic'] - r['theory']['f_Sin_guide']) < 0.04, f"Poynting guide share mismatch on {lb}"
    assert abs(res_map['D_AnT2_bg1']['f_Sin_guide_pic'] - res_map['D_AnT2_bg1']['theory']['f_Sin_guide']) < 0.07

    # Claim 2: Guide-field transition (both at fixed beta_r and fixed beta_tot):
    # Ion bulk Ki rises strongly from bg=0 to bg=2; ion thermal heating plunges; at bg=2 electron heating > ion heating!
    assert res_map['A1_bg20']['f_Ki'] > 0.84 and res_map['A1_bg00']['f_Ki'] < 0.50
    assert res_map['A2_bg20_bt02']['f_Ki'] > 0.80
    assert res_map['A1_bg20']['f_th_e'] > 1.8 * res_map['A1_bg20']['f_th_i']
    assert res_map['A2_bg20_bt02']['f_th_e'] > 1.5 * res_map['A2_bg20_bt02']['f_th_i']

    # Claim 3: Joint (Ny, ppc, seed) convergence at bg = 2.0 (directly resolving #7368!)
    bg2_Wi = [res_map[lb]['Wi_frac'] for lb in ['A1_bg20', 'E_bg20_fine', 'E_bg20_seed99']]
    bg2_Ki = [res_map[lb]['f_Ki'] for lb in ['A1_bg20', 'E_bg20_fine', 'E_bg20_seed99']]
    bg2_ratio = [res_map[lb]['Wi_frac'] / res_map[lb]['We_frac'] for lb in ['A1_bg20', 'E_bg20_fine', 'E_bg20_seed99']]
    assert max(bg2_Wi) - min(bg2_Wi) < 0.02 and max(bg2_Ki) - min(bg2_Ki) < 0.02
    print(f"  bg=2.0 joint (Ny,ppc,seed) convergence: Wi% = {[round(float(100*x),2) for x in bg2_Wi]}, "
          f"Ki% = {[round(float(100*x),2) for x in bg2_Ki]}, Wi/We = {[round(float(x),2) for x in bg2_ratio]}")

    # Claim 4: Boundary fluxes are large and essential at high beta & strong asymmetry
    assert res_map['B1_bg03_b200']['Phi_Hi_frac'] < -0.12
    assert res_map['C_ABn3_bg0']['Phi_Hi_frac'] < -0.10 and res_map['C_ABn3_bg0']['Phi_qe_frac'] > 0.04

    # Claim 5: Ceteris-paribus nonthermal control ranking!
    # (a) Origin-separated electrons remain strictly sub-Maxwellian/flat-top everywhere in single-X-line exhausts
    max_elec_sep = max(r['m2_e']['df4_bm_sep'] for r in res_list)
    assert max_elec_sep < 0.0, f"Unexpected positive origin-separated electron tail: {max_elec_sep}"
    print(f"  Origin-separated electron max df4_BM_sep across all {len(res_list)} runs = {100*max_elec_sep:+.2f}% (< 0% everywhere!)")
    # (b) Primary control #1: Ion beta (beta_i), NOT total beta or beta_e!
    # At fixed beta_r=0.20, bg=0.30, raising Te0/Ti0 from 0.2 -> 1.0 -> 5.0 (cutting beta_i 5x)
    # dramatically increases genuine origin-separated ion tail excess AND shifts heating to electrons!
    assert res_map['B2_TeTi50']['m2_i']['df4_bm_sep'] > res_map['A1_bg03']['m2_i']['df4_bm_sep'] > res_map['B2_TeTi02']['m2_i']['df4_bm_sep']
    assert res_map['B2_TeTi50']['m2_i']['df4_bm_sep'] > 0.08
    assert res_map['B2_TeTi50']['f_th_e'] > 1.5 * res_map['B2_TeTi02']['f_th_e']
    # High beta suppresses genuine ion tails completely:
    assert res_map['B1_bg03_b004']['m2_i']['df4_bm_sep'] > 0.12
    assert res_map['B1_bg03_b100']['m2_i']['df4_bm_sep'] < 0.01
    # (c) Primary control #2: Non-monotonic weak guide-field peak (0 < bg <= bg_c) and strong-bg suppression
    assert res_map['A1_bg03']['m2_i']['df4_bm_sep'] > res_map['A1_bg00']['m2_i']['df4_bm_sep']
    assert res_map['A1_bg03']['m2_i']['df4_bm_sep'] > res_map['A1_bg10']['m2_i']['df4_bm_sep']
    assert res_map['A1_bg20']['m2_i']['df4_bm_sep'] < 0.02
    assert res_map['A1_bg20']['m2_i']['seg'] > 0.95 and res_map['A1_bg00']['m2_i']['seg'] < 0.60
    # (d) Asymmetry mechanism separation:
    # Magnetic-field asymmetry (ABn3, ABT3) suppresses genuine tails via pressure-balance beta floor;
    # Pure density-temperature asymmetry (AnT4) creates a huge Level-2 combined local halo (>+10% ions, >+8% elec)
    # that collapses by >5x (ions) and flips <0% (elec) at Level 3 (origin-separated), proving interpenetration!
    assert res_map['C_ABn3_bg0']['m2_i']['df4_bm_sep'] < 0.025
    assert res_map['C_ABT3_bg0']['m2_i']['df4_bm_sep'] < 0.025
    assert res_map['D_AnT4_bg0']['m2_i']['inf']['df4_bm'] > 0.10
    assert res_map['D_AnT4_bg0']['m2_i']['inf']['df4_bm'] - res_map['D_AnT4_bg0']['m2_i']['df4_bm_sep'] > 0.10
    assert res_map['D_AnT4_bg0']['m2_e']['inf']['df4_bm'] > 0.08 and res_map['D_AnT4_bg0']['m2_e']['df4_bm_sep'] < 0.0
    assert res_map['D_lb_AnT4_bg03']['m2_i']['inf']['df4_bm'] > 0.08 and res_map['D_lb_AnT4_bg03']['m2_i']['df4_bm_sep'] < 0.02
    assert res_map['D_lb_AnT4_bg03']['m2_e']['inf']['df4_bm'] > 0.04 and res_map['D_lb_AnT4_bg03']['m2_e']['df4_bm_sep'] < 0.0
    # Non-monotonic weak-guide-field peak holds at BOTH beta = 0.04 and beta = 0.20!
    assert res_map['B1_bg03_b004']['m2_i']['df4_bm_sep'] > res_map['B1_bg00_b004']['m2_i']['df4_bm_sep']
    assert res_map['B1_bg03_b004']['m2_i']['df4_bm_sep'] > res_map['B1_bg10_b004']['m2_i']['df4_bm_sep']

    # Claim 6: Mass-ratio scaling check vs Shay et al. (2014) (m_i/m_e = 25 -> 100)
    te_ratio = res_map['E_bg03_mime100']['f_th_e'] / res_map['A1_bg03']['f_th_e']
    shay_pred = (100.0 / 25.0) ** (-0.13)
    assert abs(te_ratio - shay_pred) < 0.15 and res_map['E_bg03_mime100']['f_Ke'] < 0.35 * res_map['A1_bg03']['f_Ke']
    assert abs(res_map['E_bg03_mime100']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.03
    print(f"  mi/me=25->100 check: f_th_e ratio = {te_ratio:.3f} (Shay 2014 scaling = {shay_pred:.3f}), "
          f"f_Ke drops {100*res_map['A1_bg03']['f_Ke']:.2f}% -> {100*res_map['E_bg03_mime100']['f_Ke']:.2f}%")

    # Claim 7: Grid, Bn, and equilibrium convergence on A1_bg03 and B1_bg00_b100
    assert abs(res_map['E_bg03_Ny448']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.02
    assert abs(res_map['E_bg03_Bn15']['f_Ki'] - res_map['A1_bg03']['f_Ki']) < 0.02
    assert abs(res_map['E_bg00_b10_har']['Wi_frac'] - res_map['B1_bg00_b100']['Wi_frac']) < 0.06

    wall_total = time.perf_counter() - t0
    print(f"\nALL ANALYTICAL, CONSERVATION, SCALING, AND CONVERGENCE ASSERTIONS PASSED! (wall = {wall_total:.1f}s)")
    assert wall_total < 300.0, f"Exceeded 5-minute runtime cap: {wall_total:.1f}s"


if __name__ == '__main__':
    main()
