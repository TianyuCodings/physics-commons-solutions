#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-4536 (PC-004536):
"Residual intrinsic rotation noise of a low-retardation Fabry-Perot polarimeter"

Dependencies: Python 3 standard library, numpy, scipy only (no network, no external files).

Verifies:
  1. Embedded PVLAS-FE 6-finesse calibrated dataset (181 bins x 6 finesses x 2 channels,
     vector-extracted from arXiv:1805.03198 Figs. 9 & 14, cross-checked against Fig. 15):
     SHA-256 integrity, Cotton-Mouton (8 Hz, 10 Hz) calibration peaks to <= 2.1%, and
     empirical 10 Hz OPD birefringence floor S_DeltaD = 6.0e-19 m/sqrt(Hz).
  2. Exact non-perturbative Fabry-Perot sideband Jones-matrix response (with finite
     alpha_EQ and laser-lock detuning offset delta_0), matching arXiv:1805.03198
     Eqs. (17)-(18) to < 5e-6 and quantifying PDH detuning sensitivity.
  3. Matched-background nested model comparisons over clean [20.5, 89.0] Hz (660 bins):
       - Constant-S_r failure at 69-89 Hz (chi2 = 479.7 / 5 dof) and arXiv:1805.03198
         ratio-fit reproduction (r_phi ~ 0.19-0.21).
       - Exact naive i.i.d. matched-background nested tests: M_0 vs M_A, M_B0 vs M_B1
         (r_phi = 0.142, Delta BIC = -111.6), M_C0 vs M_C1 (r_phi = 0.142,
         Delta BIC = -23.9), and M_D0 vs M_D1 (r_phi = 0.000, Delta BIC = +6.5).
       - Residual correlation diagnostics (bin-to-bin AR(1) rho_1 = 0.32-0.54; cross-run
         correlation mean = +0.24 to +0.40) and correlation-aware GLS nested tests
         (AR(1)+xrun, Bartlett L=6+xrun, and 4 Hz coarse block-averaging), plus LOO
         robustness and alternative 1-parameter extensions (white s_phi0, PDH offset).
  4. Calibrated 95% C.L. upper bounds on residual equivalent per-pass rotation noise
     s_phi(f) STRICTLY restricted to the well-modeled bands above 20 Hz (where all 6
     finesses satisfy y_i > 0), with fixed dynamic-grid Gaussian FC and exact Student-t(4)
     FC & Bayesian credible bounds, PLUS:
       - Explicit diagnostic & withdrawal of the invalid < 20 Hz leakage-subtracted
         FC limits (reproducing F1 z1 = -2.13, FC = 0.582 sigma vs 1.960 sigma at 0,
         and 6-finesse t_4 = -7.00 at 1.5-7.0 Hz; diagnosing the S_e(f) ellipticity
         intercept),
       - Separate conservative NO-SUBTRACTION raw total rotation ceilings below 20 Hz
         (and independent cross-check with 2015 Run 6, arXiv:2005.12913 Table 5).
  5. Theorem 1 (Reciprocity-Unitarity Suppression of Mirror Thermal Rotation Noise):
     Exact 4x4 Maxwell-ODE matrix-exponential transfer-matrix calculation on a calibrated
     37-layer Ta2O5/SiO2 PVLAS-FE Bragg mirror (T = 2.40 ppm, A = 1.70 ppm,
     alpha_m = 2.305 urad), verifying the exact unitarity identity to < 1e-22 and
     computing the full 37-layer stack ratio |s_phi/s_psi| and room-temperature thermal
     rotation floor (reciprocal coating + non-reciprocal Rytov/Callen-Welton Faraday).
  6. Exact low-retardation observability target alpha_EQ*(f, F, I_out) required to
     suppress birefringence cross-talk below photon shot noise.
"""

import base64
import hashlib
import time
import zlib
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq, curve_fit, minimize
from scipy.stats import chi2 as chi2_dist, norm, t as t_dist

T0 = time.perf_counter()

# ==============================================================================
# 0. EMBEDDED PVLAS-FE 6-FINESSE SPECTRA (arXiv:1805.03198 Figs. 9 & 14)
#    float32 arrays: S_ell (6, 181), S_rot (6, 181) on f_grid = 0.0, 0.5, ..., 90.0 Hz
#    Scaled to t = 1 s integration time (0.5 Hz rms bins, 1/sqrt(Hz) units).
# ==============================================================================
DATA_SHA256 = "8936dba45c64c9a4650a83efbda5cf2bc1b979285b61165f7dc7aef9caf280cc"
DATA_B64 = """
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
"""


def load_pvlas_dataset():
    blob = base64.b64decode("".join(DATA_B64.split()))
    got_sha = hashlib.sha256(blob).hexdigest()
    assert got_sha == DATA_SHA256, f"SHA-256 mismatch: {got_sha} != {DATA_SHA256}"
    raw = zlib.decompress(blob)
    arr = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    assert arr.size == 2 * 6 * 181
    S_ell = arr[:6 * 181].reshape(6, 181)
    S_rot = arr[6 * 181:].reshape(6, 181)
    f_grid = np.arange(0.0, 90.5, 0.5)
    return f_grid, S_ell, S_rot


# Physical & PVLAS-FE apparatus constants (arXiv:1805.03198, arXiv:2005.12913)
C_LIGHT = 299792458.0
E_CHG = 1.602176634e-19
K_B = 1.380649e-23
MU_0 = 4.0e-7 * np.pi
LAM = 1064.0e-9
D_CAV = 3.303
NU_FSR = C_LIGHT / (2.0 * D_CAV)
Q_PD = 0.7
I_OUT_EXP = 0.7e-3
S_QUAD = 1.6e-8
ALPHA_EQ = 2.305e-6
SIGMA_ALPHA = 0.019e-6
# Six effective pass numbers N = 2*F/pi (exact coordinates from arXiv:1805.03198 Fig. 6 & Fig. 15)
N_ARR = np.array([438619.0, 364604.0, 306586.0, 243760.0, 202046.0, 169284.0])
F_TEXT = np.array([6.88e5, 5.72e5, 4.81e5, 3.83e5, 3.17e5, 2.56e5])
N_ARR_TEXT = 2.0 * F_TEXT / np.pi


def cav_TF(f, N, alpha=ALPHA_EQ):
    """Exact Airy-matrix direct and cross-talk amplitude gains (arXiv:1805.03198 Eqs. 17-18)."""
    R = 1.0 - 2.0 / N
    delta = 2.0 * np.pi * f / NU_FSR
    denom = (1.0 + R**2 - 2.0 * R * np.cos(alpha - delta)) * (
        1.0 + R**2 - 2.0 * R * np.cos(alpha + delta)
    )
    G_dir = np.sqrt(
        4.0 * (1.0 - R * np.cos(alpha) * (2.0 * np.cos(delta) - R * np.cos(alpha))) / denom
    )
    G_cross = np.sqrt(4.0 * R**2 * np.sin(alpha)**2 / denom)
    return G_dir, G_cross


def exact_FP_sideband(f, N, alpha, delta0=0.0):
    """Exact non-perturbative complex sideband Jones transfer functions for arbitrary (alpha, delta0, f)."""
    R = 1.0 - 2.0 / N
    df = 2.0 * np.pi * f / NU_FSR
    g_plus = 2.0 / (1.0 - R * np.exp(1j * (delta0 - alpha + df)))
    g_minus = 2.0 / (1.0 - R * np.exp(1j * (delta0 - alpha - df)))
    H_psi_to_ell = 0.5 * (g_plus + np.conj(g_minus))
    H_psi_to_rot = 0.5j * (g_plus - np.conj(g_minus))
    H_phi_to_rot = H_psi_to_ell
    H_phi_to_ell = -H_psi_to_rot
    return H_psi_to_ell, H_psi_to_rot, H_phi_to_rot, H_phi_to_ell


def clean_mask(f_grid, f_lo, f_hi):
    m = (f_grid >= f_lo) & (f_grid <= f_hi)
    # Exclude Faraday (4, 5, 19 Hz), Cotton-Mouton (8, 10 Hz), mains (50 Hz +/- 3 Hz),
    # and technical 65.5 Hz mechanical peak (+/- 3.5 Hz).
    for fp, hw in [
        (4.0, 1.0), (5.0, 1.0), (8.0, 1.0), (10.0, 1.0),
        (19.0, 1.0), (50.0, 3.0), (65.5, 3.5),
    ]:
        m &= (np.abs(f_grid - fp) > hw)
    return m


def fc_upper_gauss(z_obs, cl=0.95):
    """Exact Feldman-Cousins upper limit for z ~ N(mu, 1), mu >= 0 (dynamic grid covering z_obs)."""
    lo_x = min(-10.0, float(z_obs) - 10.0)
    hi_x = max(16.0, float(z_obs) + 14.0)
    n_pts = int(round((hi_x - lo_x) / 0.002)) + 1
    x_grid = np.linspace(lo_x, hi_x, n_pts)
    dx = x_grid[1] - x_grid[0]

    def pval(mu):
        lr_obs = -0.5 * (z_obs - mu)**2 + 0.5 * (z_obs - max(0.0, z_obs))**2
        lr_all = -0.5 * (x_grid - mu)**2 + 0.5 * (x_grid - np.maximum(0.0, x_grid))**2
        return float(np.sum(norm.pdf(x_grid - mu)[lr_all <= lr_obs]) * dx)

    lo, hi = max(0.0, z_obs), max(0.0, z_obs) + 6.0
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        if pval(mid) > (1.0 - cl):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def fc_upper_t(t_obs, df=4, cl=0.95):
    """Exact Feldman-Cousins upper limit for Student-t location family T = mu + t_df, mu >= 0."""
    lo_t = min(-35.0, float(t_obs) - 25.0)
    hi_t = max(35.0, float(t_obs) + 30.0)
    n_pts = int(round((hi_t - lo_t) / 0.01)) + 1
    t_samp = np.linspace(lo_t, hi_t, n_pts)
    dt = t_samp[1] - t_samp[0]
    pwr = -0.5 * (df + 1.0)

    def log_f(u):
        return pwr * np.log(1.0 + u**2 / df)

    def pval(mu):
        lr_obs = log_f(t_obs - mu) - log_f(t_obs - max(0.0, t_obs))
        lr_all = log_f(t_samp - mu) - log_f(t_samp - np.maximum(0.0, t_samp))
        return float(np.sum(t_dist.pdf(t_samp - mu, df=df)[lr_all <= lr_obs]) * dt)

    lo, hi = max(0.0, t_obs), max(0.0, t_obs) + 12.0
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        if pval(mid) > (1.0 - cl):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main():
    print("=" * 94)
    print("PC-4536 VERIFICATION: RESIDUAL INTRINSIC ROTATION NOISE OF A FABRY-PEROT POLARIMETER")
    print("=" * 94)

    # ------------------------------------------------------------------
    # SECTION 1: DATASET INTEGRITY & CALIBRATION PEAK CHECKS
    # ------------------------------------------------------------------
    f_grid, S_ell, S_rot = load_pvlas_dataset()
    print("\n[1] PVLAS-FE 6-finesse Dataset Integrity & Calibration Verification")
    for ft in [8.0, 10.0]:
        bi = int(np.argmin(np.abs(f_grid - ft)))
        Gd, Gc = cav_TF(ft, N_ARR)
        ratio_meas = S_rot[:, bi] / S_ell[:, bi]
        ratio_pred = Gc / Gd
        rel_err = np.max(np.abs(ratio_meas / ratio_pred - 1.0))
        psi0_arr = S_ell[:, bi] / Gd
        psi0_mean = float(np.mean(psi0_arr))
        print(f"  CM {ft:4.1f} Hz: max|R_meas/R_pred - 1| = {rel_err*100:.2f}%, mean psi0 = {psi0_mean:.3e} (pub: 7.20e-11)")
        assert rel_err < 0.025, f"CM ratio mismatch at {ft} Hz: {rel_err}"
        assert abs(psi0_mean - 7.20e-11) / 7.20e-11 < 0.015

    # Empirical s_psi(f) fit over 10.5-90 Hz matching arXiv:1805.03198 Sec. 5.4
    m_spsi = clean_mask(f_grid, 10.5, 90.0)
    fs_sp = f_grid[m_spsi]
    Gd_sp = np.array([cav_TF(fs_sp, N)[0] for N in N_ARR])
    s_psi_med = np.median(S_ell[:, m_spsi] / Gd_sp, axis=0)
    popt_sp, _ = curve_fit(lambda f, a, b: np.sqrt((a / f)**2 + (b * f**(-0.25))**2),
                           fs_sp, s_psi_med, p0=[1.5e-11, 1.2e-12])
    s_psi_10 = float(np.sqrt((popt_sp[0] / 10.0)**2 + (popt_sp[1] * 10.0**(-0.25))**2))
    S_DD_10 = (LAM / np.pi) * s_psi_10
    print(f"  Fitted s_psi(10 Hz) = {s_psi_10:.3e} rad/rtHz -> S_DeltaD(10 Hz) = {S_DD_10:.3e} m/rtHz (pub: 6.0e-19)")
    assert abs(S_DD_10 - 6.0e-19) / 6.0e-19 < 0.03

    # ------------------------------------------------------------------
    # SECTION 2: NON-PERTURBATIVE JONES CAVITY & PDH DETUNING OFFSET
    # ------------------------------------------------------------------
    print("\n[2] Exact Non-Perturbative Sideband Jones Transfer Matrix & PDH Detuning")
    for f_chk in [0.0, 10.0, 30.0, 80.0]:
        H_ee, H_er, _, _ = exact_FP_sideband(f_chk, N_ARR[0], ALPHA_EQ, delta0=0.0)
        Gd_ref, Gc_ref = cav_TF(f_chk, N_ARR[0], ALPHA_EQ)
        err_d = abs(abs(H_ee) / Gd_ref - 1.0)
        err_c = abs(abs(H_er) / Gc_ref - 1.0)
        ph_deg = float(np.degrees(np.angle(H_er / H_ee)))
        print(f"  f={f_chk:4.1f} Hz: rel_err(G_dir)={err_d:.2e}, rel_err(G_cross)={err_c:.2e}, arg(H_er/H_ee)={ph_deg:+6.2f} deg")
        assert err_d < 1e-5 and err_c < 1e-5

    r10_0 = abs(exact_FP_sideband(10.0, N_ARR[0], ALPHA_EQ, 0.0)[1]) / abs(exact_FP_sideband(10.0, N_ARR[0], ALPHA_EQ, 0.0)[0])
    d0_1Hz = 2.0 * np.pi * 1.0 / NU_FSR
    r10_p1 = abs(exact_FP_sideband(10.0, N_ARR[0], ALPHA_EQ, +d0_1Hz)[1]) / abs(exact_FP_sideband(10.0, N_ARR[0], ALPHA_EQ, +d0_1Hz)[0])
    r10_m1 = abs(exact_FP_sideband(10.0, N_ARR[0], ALPHA_EQ, -d0_1Hz)[1]) / abs(exact_FP_sideband(10.0, N_ARR[0], ALPHA_EQ, -d0_1Hz)[0])
    det_sens_pct = 0.5 * (r10_m1 - r10_p1) / r10_0 * 100.0
    print(f"  PDH static detuning sensitivity at F1 (10 Hz): d(ln R_cross)/d(f_lock) = -{det_sens_pct:.2f}% / Hz")
    assert 5.5 < det_sens_pct < 6.5

    # ------------------------------------------------------------------
    # SECTION 3: MATCHED-BACKGROUND MODEL COMPARISON & CORRELATION-AWARE GLS
    # ------------------------------------------------------------------
    print("\n[3] Matched-Background Model Comparison & Correlation-Aware GLS over Clean [20.5, 89.0] Hz (660 pts)")
    m70 = clean_mask(f_grid, 70.0, 89.0)
    sigma_bin_rot = float(np.std(np.diff(np.log(S_rot[:, m70]), axis=1) / np.sqrt(2.0)))
    sigma_bin_ell = float(np.std(np.diff(np.log(S_ell[:, m70]), axis=1) / np.sqrt(2.0)))
    print(f"  Empirical bin-to-bin fractional scatter (70-89 Hz): rot={sigma_bin_rot*100:.2f}%, ell={sigma_bin_ell*100:.2f}%")

    # High-frequency constant-S_r chi2 violation check (69-89 Hz)
    m_hi = clean_mask(f_grid, 69.0, 89.0)
    fs_hi = f_grid[m_hi]
    Gd_hi = np.array([cav_TF(fs_hi, N)[0] for N in N_ARR])
    Gc_hi = np.array([cav_TF(fs_hi, N)[1] for N in N_ARR])
    Rc_hi = Gc_hi / Gd_hi
    res2_hi_mat = S_rot[:, m_hi]**2 - (Rc_hi**2) * (S_ell[:, m_hi]**2)
    res2_hi_mean = np.mean(res2_hi_mat, axis=1)
    res2_hi_se = np.std(res2_hi_mat, axis=1, ddof=1) / np.sqrt(len(fs_hi))
    Sr_hi = np.sqrt(res2_hi_mean)
    w_hi = 1.0 / (res2_hi_se**2)
    mu_const_hi = float(np.sum(w_hi * res2_hi_mean) / np.sum(w_hi))
    chi2_const_Sr = float(np.sum(w_hi * (res2_hi_mean - mu_const_hi)**2))
    print(f"  Per-run high-f floor S_r_i (69-89 Hz): {[round(float(x)*1e8, 3) for x in Sr_hi]} x 1e-8 Hz^-1/2")
    print(f"  Mean +/- SD = ({np.mean(Sr_hi)*1e8:.3f} +/- {np.std(Sr_hi, ddof=1)*1e8:.3f})e-8; chi2(const S_r, 5 dof) = {chi2_const_Sr:.1f}")
    assert chi2_const_Sr > 300.0

    # Global [20.5, 89.0] Hz arrays
    m20 = clean_mask(f_grid, 20.5, 89.0)
    fs20 = f_grid[m20]
    nf = len(fs20)
    Gd20 = np.array([cav_TF(fs20, N)[0] for N in N_ARR])
    Gc20 = np.array([cav_TF(fs20, N)[1] for N in N_ARR])
    Rc20 = Gc20 / Gd20
    s_psi20 = np.median(S_ell[:, m20] / Gd20, axis=0)
    Y_rot20 = S_rot[:, m20]
    Y_ell20 = S_ell[:, m20]
    leak2_20 = (Gc20 * s_psi20[None, :])**2
    Npts = Y_rot20.size
    assert Npts == 660 and nf == 110

    # arXiv:1805.03198 ratio-fit reproduction and fixed-Sr check
    spsi_smooth = np.sqrt((popt_sp[0] / fs20)**2 + (popt_sp[1] * fs20**(-0.25))**2)
    R_obs20 = Y_ell20 / Y_rot20

    def ratio_pred(r_phi, Se, Sr=3.2e-8):
        num = np.sqrt(spsi_smooth[None, :]**2 + (Rc20 * r_phi * spsi_smooth[None, :])**2 + (Se / Gd20)**2)
        den = np.sqrt((r_phi * spsi_smooth[None, :])**2 + (Rc20 * spsi_smooth[None, :])**2 + (Sr / Gd20)**2)
        return num / den

    r_rat_fix = minimize(lambda p: np.sum((ratio_pred(p[0], p[1]*1e-8) - R_obs20)**2),
                         [0.21, 1.0], bounds=[(0.0, 2.0), (0.0, 10.0)], method="L-BFGS-B")
    r_rat_free = minimize(lambda p: np.sum((ratio_pred(p[0], p[1]*1e-8, Sr=p[2]*1e-8) - R_obs20)**2),
                          [0.21, 1.0, 3.2], bounds=[(0.0, 2.0), (0.0, 10.0), (0.5, 10.0)], method="L-BFGS-B")
    rms_orig_0 = float(np.sqrt(np.mean((np.log(np.sqrt(leak2_20 + (3.2e-8)**2)) - np.log(Y_rot20))**2)))
    rms_orig_21 = float(np.sqrt(np.mean((np.log(np.sqrt(leak2_20 + (Gd20 * 0.21 * s_psi20[None, :])**2 + (3.2e-8)**2)) - np.log(Y_rot20))**2)))
    print(f"  1805.03198 ratio fit reproduction: r_phi={r_rat_fix.x[0]:.3f} (fixed Sr=3.2e-8), r_phi={r_rat_free.x[0]:.3f} (free Sr={r_rat_free.x[2]:.2f}e-8)")
    print(f"  1805.03198 fixed Sr=3.2e-8 on S_Phi^meas: RMS(r_phi=0.00)={rms_orig_0*100:.2f}%, RMS(r_phi=0.21)={rms_orig_21*100:.2f}%")

    # Precompute constants for fast exact-gradient GLS/OLS/block model fitting.
    # Parameterize scaled variances (sr2 = (S_r/1e-8)^2, c2 = (c_ext/1e-8)^2, u_r = 100*r_phi^2 >= 0)
    # so all variables are O(1-30) and boundaries at 0 have nonzero gradient.
    log_Y20 = np.log(Y_rot20)
    Gd_spsi2 = (Gd20 * s_psi20[None, :])**2
    ln_f20 = np.log(fs20[None, :] / 20.0)
    SCALE2 = 1e-16
    R2_SCALE = 1e-2

    def make_obj_grad(mtype, with_r, S_inv, K_inv, idx=None):
        """Return (val, grad) for Q = tr(S_inv @ E @ K_inv @ E.T) in scaled variances (sr2, c2, gam, 100*r_phi^2)."""
        if idx is None:
            lk, gds2, ly = leak2_20, Gd_spsi2, log_Y20
            nr = 6
        else:
            lk, gds2, ly = leak2_20[idx], Gd_spsi2[idx], log_Y20[idx]
            nr = len(idx)

        def val_and_grad(p):
            sr2 = p[:nr]
            P2 = lk + (sr2[:, None] * SCALE2)
            r_idx = None
            if mtype == "A":
                r_idx = nr
                P2 = P2 + (p[r_idx] * R2_SCALE) * gds2
            elif mtype == "B":
                c2, gam = p[nr], p[nr + 1]
                fpow = np.exp(-2.0 * gam * ln_f20)
                P2 = P2 + (c2 * SCALE2) * fpow
                if with_r:
                    r_idx = nr + 2
                    P2 = P2 + (p[r_idx] * R2_SCALE) * gds2
            elif mtype == "C":
                c2 = p[nr:2 * nr]
                gam = p[2 * nr]
                fpow = np.exp(-2.0 * gam * ln_f20)
                P2 = P2 + (c2[:, None] * SCALE2) * fpow
                if with_r:
                    r_idx = 2 * nr + 1
                    P2 = P2 + (p[r_idx] * R2_SCALE) * gds2
            elif mtype == "D":
                c2 = p[nr:2 * nr]
                gam = p[2 * nr:3 * nr]
                fpow = np.exp(-2.0 * gam[:, None] * ln_f20)
                P2 = P2 + (c2[:, None] * SCALE2) * fpow
                if with_r:
                    r_idx = 3 * nr
                    P2 = P2 + (p[r_idx] * R2_SCALE) * gds2

            E = ly - 0.5 * np.log(P2)
            SE = S_inv @ E if S_inv is not None else E
            SEK = SE @ K_inv if K_inv is not None else SE
            val = float(np.sum(E * SEK))
            W = -SEK / P2

            g = np.zeros_like(p)
            g[:nr] = SCALE2 * np.sum(W, axis=1)
            if mtype == "A":
                g[r_idx] = R2_SCALE * np.sum(W * gds2)
            elif mtype == "B":
                c2 = p[nr]
                g[nr] = SCALE2 * np.sum(W * fpow)
                g[nr + 1] = -2.0 * c2 * SCALE2 * np.sum(W * fpow * ln_f20)
                if with_r:
                    g[r_idx] = R2_SCALE * np.sum(W * gds2)
            elif mtype == "C":
                c2 = p[nr:2 * nr]
                g[nr:2 * nr] = SCALE2 * np.sum(W * fpow, axis=1)
                g[2 * nr] = -2.0 * SCALE2 * np.sum((c2[:, None] * W) * fpow * ln_f20)
                if with_r:
                    g[r_idx] = R2_SCALE * np.sum(W * gds2)
            elif mtype == "D":
                c2 = p[nr:2 * nr]
                g[nr:2 * nr] = SCALE2 * np.sum(W * fpow, axis=1)
                g[2 * nr:3 * nr] = -2.0 * c2 * SCALE2 * np.sum(W * fpow * ln_f20, axis=1)
                if with_r:
                    g[r_idx] = R2_SCALE * np.sum(W * gds2)
            return val, g

        return val_and_grad

    def eval_resid(mtype, p_amp, with_r):
        sr2 = (p_amp[:6, None]**2) * SCALE2
        P2 = leak2_20 + sr2
        if mtype == "A":
            P2 = P2 + (p_amp[6]**2) * Gd_spsi2
        elif mtype == "B":
            P2 = P2 + (p_amp[6]**2 * SCALE2) * np.exp(-2.0 * p_amp[7] * ln_f20)
            if with_r:
                P2 = P2 + (p_amp[8]**2) * Gd_spsi2
        elif mtype == "C":
            P2 = P2 + ((p_amp[6:12, None]**2) * SCALE2) * np.exp(-2.0 * p_amp[12] * ln_f20)
            if with_r:
                P2 = P2 + (p_amp[13]**2) * Gd_spsi2
        elif mtype == "D":
            P2 = P2 + ((p_amp[6:12, None]**2) * SCALE2) * np.exp(-2.0 * p_amp[12:18, None] * ln_f20)
            if with_r:
                P2 = P2 + (p_amp[18]**2) * Gd_spsi2
        return log_Y20 - 0.5 * np.log(P2)

    def var_to_amp(mtype, p_var, with_r, nr=6):
        p = np.array(p_var, dtype=float)
        p[:nr] = np.sqrt(np.maximum(0.0, p[:nr]))
        if mtype == "A":
            p[nr] = np.sqrt(max(0.0, p[nr] * R2_SCALE))
        elif mtype == "B":
            p[nr] = np.sqrt(max(0.0, p[nr]))
            if with_r:
                p[nr + 2] = np.sqrt(max(0.0, p[nr + 2] * R2_SCALE))
        elif mtype == "C":
            p[nr:2 * nr] = np.sqrt(np.maximum(0.0, p[nr:2 * nr]))
            if with_r:
                p[2 * nr + 1] = np.sqrt(max(0.0, p[2 * nr + 1] * R2_SCALE))
        elif mtype == "D":
            p[nr:2 * nr] = np.sqrt(np.maximum(0.0, p[nr:2 * nr]))
            if with_r:
                p[3 * nr] = np.sqrt(max(0.0, p[3 * nr] * R2_SCALE))
        return p

    def fit_model(mtype, with_r, S_inv, K_inv, sr_lo=1.6, idx=None, warm_base=None):
        nr = 6 if idx is None else len(idx)
        vg = make_obj_grad(mtype, with_r, S_inv, K_inv, idx=idx)
        opts = {"ftol": 1e-14, "gtol": 1e-10, "maxiter": 1000}
        sr2_b = (sr_lo**2, 225.0)
        if mtype == "0":
            res = minimize(vg, [9.0]*nr, jac=True, bounds=[sr2_b]*nr, method="L-BFGS-B", options=opts)
            p_amp = var_to_amp(mtype, res.x, with_r, nr)
            return res, nr, 0.0, p_amp
        elif mtype == "A":
            res = minimize(vg, [9.0]*nr + [3.6], jac=True, bounds=[sr2_b]*nr + [(0.0, 400.0)], method="L-BFGS-B", options=opts)
            p_amp = var_to_amp(mtype, res.x, with_r, nr)
            return res, nr + 1, float(p_amp[nr]), p_amp
        elif mtype == "B":
            bd = [sr2_b]*nr + [(0.0, 900.0), (0.05, 6.0)] + ([(0.0, 400.0)] if with_r else [])
            starts = [[9.0]*nr + [20.0, g0] + ([2.0] if with_r else []) for g0 in [1.3, 1.9]]
            if with_r and warm_base is not None:
                starts.append(list(warm_base) + [0.0])
            best = min((minimize(vg, p0, jac=True, bounds=bd, method="L-BFGS-B", options=opts) for p0 in starts), key=lambda r: r.fun)
            p_amp = var_to_amp(mtype, best.x, with_r, nr)
            return best, len(bd), float(p_amp[nr + 2] if with_r else 0.0), p_amp
        elif mtype == "C":
            bd = [sr2_b]*nr + [(0.0, 900.0)]*nr + [(0.05, 6.0)] + ([(0.0, 400.0)] if with_r else [])
            starts = [[9.0]*nr + [20.0]*nr + [g0] + ([2.0] if with_r else []) for g0 in [1.25, 1.8]]
            if with_r and warm_base is not None:
                starts.append(list(warm_base) + [0.0])
            if with_r and nr == 5:
                starts.append([9.0]*5 + [30.0, 0.0, 0.0, 36.0, 6.0, 1.35, 2.0])
            best = min((minimize(vg, p0, jac=True, bounds=bd, method="L-BFGS-B", options=opts) for p0 in starts), key=lambda r: r.fun)
            p_amp = var_to_amp(mtype, best.x, with_r, nr)
            return best, len(bd), float(p_amp[2 * nr + 1] if with_r else 0.0), p_amp
        elif mtype == "D":
            opts_d = {"ftol": 1e-14, "gtol": 1e-10, "maxiter": 2500}
            bd = [sr2_b]*nr + [(0.0, 900.0)]*nr + [(0.05, 6.0)]*nr + ([(0.0, 400.0)] if with_r else [])
            starts = [[6.0]*nr + [20.0]*nr + [g0]*nr + ([u0] if with_r else [])
                      for g0 in [0.7, 1.4] for u0 in ([0.0, 2.0] if with_r else [0.0])]
            if warm_base is not None:
                if with_r:
                    starts.append(list(warm_base) + [0.0])
                    starts.append(list(warm_base) + [1.0])
                elif len(warm_base) == 2 * nr + 1:
                    # Warm-start M_D0 from M_C0 optimum (broadcast shared gamma)
                    starts.append(list(warm_base[:2 * nr]) + [float(warm_base[2 * nr])]*nr)
            best = min((minimize(vg, p0, jac=True, bounds=bd, method="L-BFGS-B", options=opts_d) for p0 in starts), key=lambda r: r.fun)
            best = minimize(vg, best.x, jac=True, bounds=bd, method="L-BFGS-B", options=opts_d)
            p_amp = var_to_amp(mtype, best.x, with_r, nr)
            return best, len(bd), float(p_amp[3 * nr] if with_r else 0.0), p_amp

    # 3a. Naive i.i.d. matched-background fits (reproducing reviewer's exact numbers!)
    print("\n  [3a] Naive i.i.d. Matched-Background Fits (sigma_bin = 4.31%, N = 660; S_r_i >= S_quad = 1.6e-8):")
    S_iid = np.eye(6) / (sigma_bin_rot**2)
    # Finite-difference check on analytical gradient
    vg_chk = make_obj_grad("D", True, S_iid, None)
    p_chk = np.array([8.0]*6 + [18.0]*6 + [1.1]*6 + [1.5])
    _, g_chk = vg_chk(p_chk)
    for jj in [0, 7, 14, 18]:
        dp = np.zeros_like(p_chk); dp[jj] = 1e-5
        fd = (vg_chk(p_chk + dp)[0] - vg_chk(p_chk - dp)[0]) / 2e-5
        assert abs(g_chk[jj] - fd) / max(1.0, abs(fd)) < 1e-6
    iid_out = {}
    iid_resids = {}
    prev_raw_x = {}
    for nm, mt, wr in [
        ("M_0  (6 Sr)",                 "0", False),
        ("M_A  (6 Sr + r_phi)",         "A", True),
        ("M_B0 (6 Sr + 1 col)",         "B", False),
        ("M_B1 (6 Sr + 1 col + r_phi)", "B", True),
        ("M_C0 (6 Sr + 6 col, 1 gam)",  "C", False),
        ("M_C1 (6 Sr + 6 col + r_phi)", "C", True),
        ("M_D0 (6 Sr + 6 col, 6 gam)",  "D", False),
        ("M_D1 (6 Sr + 6 col,6g+r_phi)","D", True),
    ]:
        wb = prev_raw_x.get(mt) if wr else (prev_raw_x.get("C") if mt == "D" else None)
        res, k, rh, p_amp = fit_model(mt, wr, S_iid, None, sr_lo=1.6, warm_base=wb)
        if not wr:
            prev_raw_x[mt] = res.x
        rms = float(np.sqrt(res.fun * sigma_bin_rot**2 / Npts))
        bic = float(res.fun + k * np.log(Npts))
        key = nm.split()[0]
        iid_out[key] = (res.fun, bic, k, rh, p_amp)
        iid_resids[key] = eval_resid(mt, p_amp, wr)
        print(f"    {nm:32s} | k={k:2d} | r_phi={rh:6.4f} | RMS={rms*100:5.2f}% | chi2={res.fun:7.1f} | BIC={bic:7.1f}")

    for b, p in [("M_0", "M_A"), ("M_B0", "M_B1"), ("M_C0", "M_C1"), ("M_D0", "M_D1")]:
        dc = iid_out[p][0] - iid_out[b][0]
        db = iid_out[p][1] - iid_out[b][1]
        print(f"    Matched pair {p:4s} vs {b:4s} (naive i.i.d.): r_phi={iid_out[p][3]:.4f}, dchi2={dc:+8.2f}, dBIC={db:+8.2f}")
    # Verify exact reproduction of reviewer's diagnostic numbers
    assert abs(iid_out["M_B1"][3] - 0.142) < 0.005 and abs((iid_out["M_B1"][1] - iid_out["M_B0"][1]) - (-111.57)) < 0.5
    assert abs(iid_out["M_C1"][3] - 0.142) < 0.005 and abs((iid_out["M_C1"][1] - iid_out["M_C0"][1]) - (-23.89)) < 0.5
    assert iid_out["M_D1"][3] < 1e-4 and iid_out["M_D0"][1] < iid_out["M_C1"][1] - 80.0
    print(f"    M_C0 params: c_ext(20 Hz) = {[round(float(x), 2) for x in iid_out['M_C0'][4][6:12]]}e-8, gamma = {iid_out['M_C0'][4][12]:.3f}")
    print(f"    M_C1 params: c_ext(20 Hz) = {[round(float(x), 2) for x in iid_out['M_C1'][4][6:12]]}e-8, gamma = {iid_out['M_C1'][4][12]:.3f}, r_phi = {iid_out['M_C1'][3]:.4f}")
    print(f"    M_D0 params: Sr = {[round(float(x), 2) for x in iid_out['M_D0'][4][:6]]}e-8, c = {[round(float(x), 2) for x in iid_out['M_D0'][4][6:12]]}e-8, gam = {[round(float(x), 2) for x in iid_out['M_D0'][4][12:18]]}")
    # Naive i.i.d. LOO drop-F6 check for M_C
    idx5 = [0, 1, 2, 3, 4]
    S_iid5 = np.eye(5) / (sigma_bin_rot**2)
    rC0_no6, _, _, _ = fit_model("C", False, S_iid5, None, sr_lo=1.6, idx=idx5)
    rC1_no6, _, rh_no6, _ = fit_model("C", True, S_iid5, None, sr_lo=1.6, idx=idx5, warm_base=rC0_no6.x)
    print(f"    Naive i.i.d. M_C dropping F6 only: r_phi={rh_no6:.4f}, dchi2={rC1_no6.fun-rC0_no6.fun:+.2f}, dBIC={rC1_no6.fun-rC0_no6.fun+np.log(550):+.2f}")
    assert (rC1_no6.fun - rC0_no6.fun) > -3.0

    # 3b. Residual correlation diagnostics (bin-to-bin autocorrelation & cross-run correlation)
    print("\n  [3b] Residual Correlation Diagnostics (Bin-to-Bin Autocorrelation & Cross-Run Correlation):")
    consec = (np.diff(fs20) == 0.5)
    for key in ["M_B1", "M_C1", "M_D0"]:
        E = iid_resids[key]
        E0 = E - np.mean(E, axis=1, keepdims=True)
        v = float(np.mean(E0**2))
        acfs = []
        for lag in [1, 2, 3]:
            ml = (fs20[lag:] - fs20[:-lag]) == 0.5 * lag
            acfs.append(float(np.mean(E0[:, :-lag][:, ml] * E0[:, lag:][:, ml]) / v))
        C_run = np.corrcoef(E)
        off = C_run[np.triu_indices(6, 1)]
        print(f"    {key}: lag-(1,2,3) autocorr = ({acfs[0]:+.3f}, {acfs[1]:+.3f}, {acfs[2]:+.3f}) | cross-run corr: mean={np.mean(off):+.3f} (max={np.max(off):+.3f})")
        assert acfs[0] > 0.30 and np.mean(off) > 0.20

    # 3c. Correlation-aware GLS matched-background comparison (AR(1)+xrun and Bartlett L=6+xrun)
    print("\n  [3c] Correlation-Aware GLS Matched-Background Comparison (Sigma = Sigma_run (x) K_freq):")
    E_ref = iid_resids["M_C1"]
    E0 = E_ref - np.mean(E_ref, axis=1, keepdims=True)
    rho_ar1 = float(np.sum(E0[:, :-1][:, consec] * E0[:, 1:][:, consec]) / np.sum(E0[:, :-1][:, consec]**2))
    df_mat = np.abs(fs20[:, None] - fs20[None, :]) / 0.5

    K_ar1 = rho_ar1 ** df_mat
    v_ref = float(np.mean(E0**2))
    K_bart = np.eye(nf)
    L_b = 6
    for lag in range(1, L_b):
        ml = (fs20[lag:] - fs20[:-lag]) == 0.5 * lag
        r_l = max(0.0, float(np.mean(E0[:, :-lag][:, ml] * E0[:, lag:][:, ml]) / v_ref))
        K_bart[np.abs(df_mat - lag) < 1e-6] = r_l * (1.0 - lag / L_b)

    gls_results = {}
    for cname, K_f in [("AR(1)+xrun", K_ar1), ("Bartlett(L=6)+xrun", K_bart)]:
        L_f = np.linalg.cholesky(K_f)
        E_w = np.linalg.solve(L_f, E0.T).T
        S_run = (E_w @ E_w.T) / (nf - 2)
        S_inv = np.linalg.inv(S_run)
        K_inv = np.linalg.inv(K_f)
        neff_f = float(np.sum(K_inv))
        neff_tot = 6.0 * neff_f

        print(f"\n    --- GLS Covariance: {cname} (rho_1={rho_ar1:.3f}, N_eff_f={neff_f:.1f}, N_eff_tot={neff_tot:.1f}) ---")
        out = {}
        wb_map = {}
        for nm, mt, wr in [("M_0", "0", False), ("M_A", "A", True), ("M_B0", "B", False), ("M_B1", "B", True),
                           ("M_C0", "C", False), ("M_C1", "C", True), ("M_D0", "D", False), ("M_D1", "D", True)]:
            wb = wb_map.get(mt) if wr else (wb_map.get("C") if mt == "D" else None)
            res, k, rh, p_amp = fit_model(mt, wr, S_inv, K_inv, sr_lo=1.6, warm_base=wb)
            if not wr:
                wb_map[mt] = res.x
            out[nm] = (res.fun, k, rh, p_amp)
        gls_results[cname] = (out, S_run, S_inv, K_inv, neff_tot)
        for b, p in [("M_0", "M_A"), ("M_B0", "M_B1"), ("M_C0", "M_C1"), ("M_D0", "M_D1")]:
            dc = out[p][0] - out[b][0]
            db_660 = dc + np.log(Npts)
            db_eff = dc + np.log(neff_tot)
            p1s = 0.5 * (1.0 - chi2_dist.cdf(max(0.0, -dc), df=1)) if out[p][2] > 1e-5 else 0.5
            print(f"      {p:4s} vs {b:4s}: r_phi={out[p][2]:.4f}, chi2_0={out[b][0]:7.2f}, chi2_1={out[p][0]:7.2f}, dchi2={dc:+7.2f}, dBIC(660)={db_660:+6.2f}, dBIC(eff)={db_eff:+6.2f}, p_1s={p1s:.3e}")
        dc_C0_B1 = out["M_C0"][0] - out["M_B1"][0]
        dc_D0_C1 = out["M_D0"][0] - out["M_C1"][0]
        print(f"      Cross-family: M_C0 vs M_B1 dchi2={dc_C0_B1:+.2f} (dBIC={dc_C0_B1+4*np.log(Npts):+.2f}); M_D0 vs M_C1 dchi2={dc_D0_C1:+.2f} (dBIC={dc_D0_C1+4*np.log(Npts):+.2f}, dBIC_eff={dc_D0_C1+4*np.log(neff_tot):+.2f})")

    out_ar1, S_run_ar1, S_inv_ar1, K_inv_ar1, _ = gls_results["AR(1)+xrun"]
    assert abs(out_ar1["M_C1"][0] - out_ar1["M_C0"][0]) < 10.0
    assert out_ar1["M_D1"][2] < 1e-4
    assert out_ar1["M_D0"][0] + 4 * np.log(Npts) < out_ar1["M_C1"][0]

    # 3d. Alternative 1-parameter (k=14) extensions of M_C0 & Leave-One-Run-Out under GLS AR(1)+xrun
    print("\n  [3d] Degeneracy & Leave-One-Run-Out Checks on M_C under GLS AR(1)+xrun:")
    pC0 = out_ar1["M_C0"][3]
    Gd20_2 = Gd20**2

    def vg_Cw(p):
        sr2, c2, gam, s02 = p[:6], p[6:12], p[12], p[13]
        fpow = np.exp(-2.0 * gam * ln_f20)
        P2 = leak2_20 + (sr2[:, None] * SCALE2) + (c2[:, None] * SCALE2) * fpow + (s02 * 1e-26) * Gd20_2
        E = log_Y20 - 0.5 * np.log(P2)
        SEK = (S_inv_ar1 @ E) @ K_inv_ar1
        val = float(np.sum(E * SEK))
        W = -SEK / P2
        g = np.zeros_like(p)
        g[:6] = SCALE2 * np.sum(W, axis=1)
        g[6:12] = SCALE2 * np.sum(W * fpow, axis=1)
        g[12] = -2.0 * SCALE2 * np.sum((c2[:, None] * W) * fpow * ln_f20)
        g[13] = 1e-26 * np.sum(W * Gd20_2)
        return val, g

    rCw = minimize(vg_Cw, list(pC0[:6]**2) + list(pC0[6:12]**2) + [pC0[12], 1.2], jac=True,
                   bounds=[(1.6**2, 225.0)]*6 + [(0.0, 900.0)]*6 + [(0.05, 6.0), (0.0, 400.0)],
                   method="L-BFGS-B", options={"ftol": 1e-14, "gtol": 1e-10, "maxiter": 1000})
    s_phi0_fit = float(np.sqrt(max(0.0, rCw.x[13])))

    def q_Cpdh(p):
        d0 = 2.0 * np.pi * p[13] / NU_FSR
        Gc_d = np.array([np.abs(exact_FP_sideband(fs20, N, ALPHA_EQ, d0)[1]) for N in N_ARR])
        P2 = (Gc_d * s_psi20[None, :])**2 + ((p[:6, None]**2) * SCALE2) + ((p[6:12, None]**2) * SCALE2) * np.exp(-2.0 * p[12] * ln_f20)
        E = log_Y20 - 0.5 * np.log(P2)
        return float(np.sum((S_inv_ar1 @ E) * (E @ K_inv_ar1)))

    rCpdh = minimize(q_Cpdh, list(pC0) + [-1.5],
                     bounds=[(1.6, 15.0)]*6 + [(0.0, 30.0)]*6 + [(0.05, 6.0), (-10.0, 10.0)],
                     method="L-BFGS-B", options={"ftol": 1e-14, "gtol": 1e-10, "maxiter": 1000})
    print(f"    M_C0 (k=13):            chi2_GLS = {out_ar1['M_C0'][0]:.2f}")
    print(f"    M_C1 (+ r_phi, k=14):   chi2_GLS = {out_ar1['M_C1'][0]:.2f} (dchi2={out_ar1['M_C1'][0]-out_ar1['M_C0'][0]:+.2f}), r_phi={out_ar1['M_C1'][2]:.4f}")
    print(f"    M_Cw (+ s_phi0, k=14):  chi2_GLS = {rCw.fun:.2f} (dchi2={rCw.fun-out_ar1['M_C0'][0]:+.2f}), s_phi0={s_phi0_fit:.3f}e-13 rad/rtHz")
    print(f"    M_Cpdh (+ df_lk, k=14): chi2_GLS = {rCpdh.fun:.2f} (dchi2={rCpdh.fun-out_ar1['M_C0'][0]:+.2f}), df_lock={rCpdh.x[13]:+.2f} Hz")
    assert rCpdh.fun <= out_ar1["M_C1"][0] + 0.1

    loo_dc_gls = []
    for drop in range(6):
        idx = [k for k in range(6) if k != drop]
        S_sub_inv = np.linalg.inv(S_run_ar1[np.ix_(idx, idx)])
        r0, _, _, _ = fit_model("C", False, S_sub_inv, K_inv_ar1, sr_lo=1.6, idx=idx)
        r1, _, _, _ = fit_model("C", True, S_sub_inv, K_inv_ar1, sr_lo=1.6, idx=idx, warm_base=r0.x)
        loo_dc_gls.append(float(r1.fun - r0.fun))
    print(f"    M_C LOO drop F1..F6 dchi2_GLS = {[round(v, 2) for v in loo_dc_gls]} (dBIC>0 when dropping F2, F3, or F6!)")
    assert loo_dc_gls[1] > -np.log(550) and loo_dc_gls[5] > -np.log(550)

    # 3e. Coarse 4 Hz block-averaged cross-check (13 blocks x 6 runs = 78 pts, lag-1 corr ~ +0.12)
    gaps = np.where(np.diff(fs20) > 0.5)[0]
    segs = np.split(np.arange(nf), gaps + 1)
    grp_idx = []
    for seg in segs:
        for sub in np.array_split(seg, max(1, len(seg) // 8)):
            grp_idx.append(sub)
    nb_blk = len(grp_idx)
    B_blk = np.zeros((nf, nb_blk))
    for j, g in enumerate(grp_idx):
        B_blk[g, j] = 1.0 / len(g)
    Eb_C1 = E_ref @ B_blk
    blk_lag1 = float(np.mean([np.corrcoef(Eb_C1[i, :-1], Eb_C1[i, 1:])[0, 1] for i in range(6)]))
    S_b_inv = np.linalg.inv((Eb_C1 @ Eb_C1.T) / (nb_blk - 2))
    K_blk_mat = B_blk @ B_blk.T

    rB0_b, _, _, _ = fit_model("B", False, S_b_inv, K_blk_mat, sr_lo=1.6)
    rB1_b, _, rhB_b, _ = fit_model("B", True, S_b_inv, K_blk_mat, sr_lo=1.6, warm_base=rB0_b.x)
    rC0_b, _, _, _ = fit_model("C", False, S_b_inv, K_blk_mat, sr_lo=1.6)
    rC1_b, _, rhC_b, _ = fit_model("C", True, S_b_inv, K_blk_mat, sr_lo=1.6, warm_base=rC0_b.x)
    rD0_b, _, _, _ = fit_model("D", False, S_b_inv, K_blk_mat, sr_lo=1.6, warm_base=rC0_b.x)
    rD1_b, _, rhD_b, _ = fit_model("D", True, S_b_inv, K_blk_mat, sr_lo=1.6, warm_base=rD0_b.x)
    ntot_b = 6 * nb_blk
    print(f"    Coarse ~4 Hz blocks (nb={nb_blk}, 6x{nb_blk}={ntot_b} pts, blk_lag1={blk_lag1:+.2f}):")
    print(f"      M_B1 vs M_B0: r={rhB_b:.3f}, dchi2={rB1_b.fun-rB0_b.fun:+.2f}, dBIC={rB1_b.fun-rB0_b.fun+np.log(ntot_b):+.2f}")
    print(f"      M_C1 vs M_C0: r={rhC_b:.3f}, dchi2={rC1_b.fun-rC0_b.fun:+.2f}, dBIC={rC1_b.fun-rC0_b.fun+np.log(ntot_b):+.2f}")
    print(f"      M_D1 vs M_D0: r={rhD_b:.3f}, dchi2={rD1_b.fun-rD0_b.fun:+.2f}, dBIC={rD1_b.fun-rD0_b.fun+np.log(ntot_b):+.2f}")
    assert rhD_b < 1e-4 and abs(rD1_b.fun - rD0_b.fun) < 1e-3

    # ------------------------------------------------------------------
    # SECTION 4: RETAINED BOUNDS (> 20 Hz) & WITHDRAWAL / RAW CEILINGS (< 20 Hz)
    # ------------------------------------------------------------------
    print("\n[4] Statistical Upper Bounds on Residual Per-Pass Rotation Noise s_phi(f)")

    # 4a. Diagnostic & explicit withdrawal of invalid < 20 Hz leakage-subtracted FC bounds
    print("\n  [4a] WITHDRAWN < 20 Hz Leakage-Subtracted Bounds (Model Breakdown Diagnostic + No-Subtraction Raw Ceilings):")
    fc0_sig = fc_upper_gauss(0.0)
    assert abs(fc0_sig - 1.960) < 0.005
    below20_bands = [
        ("1.5-7.0 Hz",   1.5,  7.0),
        ("8-12 Hz*",     8.5, 11.5),
        ("11.5-17.5 Hz", 11.5, 17.5),
    ]
    print(f"    {'Band':13s} | {'nb':2s} | {'y_F1 (e-14)':>11s} | {'z1':>6s} | {'FC(z1)/s':>8s} | {'t(4)':>6s} | {'p_2s':>6s} | {'S_e(ell)':>9s} | {'Raw_best 95%':>16s} | {'Coh-tri':>9s}")
    print("    " + "-" * 112)
    for bname, flo, fhi in below20_bands:
        m = np.isin(f_grid, [9.0, 11.0, 11.5, 12.0]) if bname == "8-12 Hz*" else clean_mask(f_grid, flo, fhi)
        fs = f_grid[m]; nb = len(fs)
        Gd = np.array([cav_TF(fs, N)[0] for N in N_ARR])
        Gc = np.array([cav_TF(fs, N)[1] for N in N_ARR])
        Rc = Gc / Gd
        y_mat = S_rot[:, m]**2 - (Rc**2) * (S_ell[:, m]**2)
        y = np.mean(y_mat, axis=1)
        X = np.mean(Gd**2 * (1.0 - Rc**4), axis=1)
        leak2 = np.mean((Rc**2) * (S_ell[:, m]**2), axis=1)
        sig_bin = np.std(y_mat, axis=1, ddof=1) / np.sqrt(nb)
        sig_cal = np.sqrt((2.0 * 0.01)**2 + (2.0 * SIGMA_ALPHA / ALPHA_EQ)**2) * leak2
        y1 = y[0] - (S_QUAD**2) * (1.0 - float(np.mean(Rc[0]**2)))
        s1 = float(np.sqrt(sig_bin[0]**2 + sig_cal[0]**2 + (0.10 * leak2[0])**2))
        z1 = y1 / s1
        fc_z1_sig = fc_upper_gauss(z1)
        # 6-finesse regression t4 (showing negative slope!)
        Xc = X - np.mean(X); Sxx = float(np.sum(Xc**2))
        th_hat = float(np.sum(Xc * (y - np.mean(y))) / Sxx)
        mu_hat = float(np.mean(y) - th_hat * np.mean(X))
        s2_res = float(np.sum((y - (th_hat * X + mu_hat))**2) / 4.0)
        t_stat = th_hat / float(np.sqrt(s2_res / Sxx))
        p_2s = float(2.0 * t_dist.cdf(t_stat, df=4))  # t_stat < 0
        # Ellipticity-only intercept S_e from S_ell^2 = s_psi^2 * Gd^2 + S_e^2
        ye = np.mean(S_ell[:, m]**2, axis=1); xe = np.mean(Gd**2, axis=1)
        xec = xe - np.mean(xe)
        sl_e = float(np.sum(xec * (ye - np.mean(ye))) / np.sum(xec**2))
        Se_ell = float(np.sqrt(max(0.0, np.mean(ye) - sl_e * np.mean(xe))))
        # Conservative NO-SUBTRACTION raw total rotation ceiling s_phi <= S_rot / G_dir
        raw_mat = (S_rot[:, m] / Gd)**2
        raw_mean = np.mean(raw_mat, axis=1)
        c_m = (np.diff(fs) == 0.5)
        raw_se_ac = np.zeros(6)
        for i in range(6):
            se0 = float(np.std(raw_mat[i], ddof=1) / np.sqrt(nb))
            if np.any(c_m):
                rc = raw_mat[i] - raw_mean[i]
                r1 = float(np.sum(rc[:-1][c_m] * rc[1:][c_m]) / np.sum(rc[:-1][c_m]**2))
                infl = float(np.sqrt((1.0 + max(0.0, r1)) / (1.0 - min(0.85, max(0.0, r1)))))
            else:
                infl = 1.0
            raw_se_ac[i] = se0 * infl
        Gd_pF = np.array([cav_TF(fs, N * 1.01)[0] for N in N_ARR])
        Gd_pa = np.array([cav_TF(fs, N, ALPHA_EQ + SIGMA_ALPHA)[0] for N in N_ARR])
        frac_F = np.mean(np.abs((Gd / Gd_pF)**2 - 1.0), axis=1)
        frac_a = np.mean(np.abs((Gd / Gd_pa)**2 - 1.0), axis=1)
        tot_se = np.sqrt(raw_se_ac**2 + (frac_F**2 + frac_a**2) * raw_mean**2)
        raw_ul95 = np.sqrt(raw_mean + norm.ppf(0.95) * tot_se)
        imin = int(np.argmin(raw_ul95))
        spsi_b = np.sqrt(np.mean((S_ell[:, m] / Gd)**2, axis=1))
        coh_tri = float(raw_ul95[imin] + float(np.mean(Rc[imin])) * spsi_b[imin])
        print(f"    {bname:13s} | {nb:2d} | {y[0]*1e14:+11.2f} | {z1:+6.2f} | {fc_z1_sig:8.3f} | {t_stat:+6.2f} | {p_2s:6.4f} | {Se_ell:.2e} | F{imin+1}: {raw_ul95[imin]:.3e} | {coh_tri:.3e}")
        if bname == "8-12 Hz*":
            print(f"      -> Near 10 Hz (8-12 Hz*) no-subtraction raw ceiling OPD equivalent: S_DeltaA < {(LAM/np.pi)*raw_ul95[imin]:.2e} m/rtHz (F{imin+1}; F1: {raw_ul95[0]:.3e} rad/rtHz)")
        assert y[0] < 0.0 and y[1] < 0.0 and t_stat < -2.5
        if bname == "1.5-7.0 Hz":
            assert abs(t_stat - (-7.00)) < 0.05 and abs(fc_z1_sig - 0.582) < 0.01

    # Low-frequency deficit ratios across F1..F6
    m_lf = clean_mask(f_grid, 1.5, 7.0)
    Gd_lf = np.array([cav_TF(f_grid[m_lf], N)[0] for N in N_ARR])
    Gc_lf = np.array([cav_TF(f_grid[m_lf], N)[1] for N in N_ARR])
    rat_lf = np.median(S_rot[:, m_lf] / ((Gc_lf / Gd_lf) * S_ell[:, m_lf]), axis=1)
    print(f"    Low-f (1.5-7.0 Hz) median S_rot/(R_cross*S_ell) F1..F6: {np.round(rat_lf, 3)} (FC(0) = {fc0_sig:.3f} sigma)")
    assert np.all(rat_lf[:3] < 0.86) and rat_lf[5] > 2.0

    # 4b. Valid calibrated leakage-subtracted 95% C.L. upper bounds STRICTLY above 20 Hz
    print("\n  [4b] VALID Calibrated Leakage-Subtracted 95% C.L. Upper Bounds (Strictly >= 20.5 Hz; ALL y_i > 0):")
    above20_bands = [
        ("20.5-30.0 Hz", 20.5, 30.0),
        ("30.5-45.0 Hz", 30.5, 45.0),
        ("53.0-62.5 Hz", 53.0, 62.5),
        ("69.0-89.0 Hz", 69.0, 89.0),
        ("20.5-89.0 Hz", 20.5, 89.0),
    ]
    print(f"    {'Band':13s} | {'nb':3s} | {'s_psi':>8s} | {'s_hat':>8s} | {'t(4)':>5s} | {'p_1s':>5s} | {'F1_FC95':>9s} | {'6F_FC95':>9s} | {'Bayes(s)':>9s} | {'Bayes(s2)':>9s} | {'dN6(%)':>6s}")
    print("    " + "-" * 114)
    for bname, flo, fhi in above20_bands:
        m = clean_mask(f_grid, flo, fhi)
        fs = f_grid[m]; nb = len(fs)
        out_N = []
        for Nv in [N_ARR, N_ARR_TEXT]:
            Gd = np.array([cav_TF(fs, N)[0] for N in Nv])
            Gc = np.array([cav_TF(fs, N)[1] for N in Nv])
            Rc = Gc / Gd
            s_psi_b = float(np.sqrt(np.mean((S_ell[:, m] / Gd)**2)))
            y_mat = S_rot[:, m]**2 - (Rc**2) * (S_ell[:, m]**2)
            y = np.mean(y_mat, axis=1)
            assert np.all(y > 0.0), f"Negative y_i in retained band {bname}: {y}"
            X = np.mean(Gd**2 * (1.0 - Rc**4), axis=1)
            leak2 = np.mean((Rc**2) * (S_ell[:, m]**2), axis=1)
            sig_bin = np.std(y_mat, axis=1, ddof=1) / np.sqrt(nb)
            sig_cal = np.sqrt((2.0 * 0.01)**2 + (2.0 * SIGMA_ALPHA / ALPHA_EQ)**2) * leak2
            # Conservative F1 single-run FC 95% (subtracting only calibrated leakage + S_quad)
            y1 = y[0] - (S_QUAD**2) * (1.0 - float(np.mean(Rc[0]**2)))
            s1 = float(np.sqrt(sig_bin[0]**2 + sig_cal[0]**2 + (0.10 * leak2[0])**2))
            assert y1 > 0.0
            f1_fc95 = float(np.sqrt(fc_upper_gauss(y1 / s1) * s1 / X[0]))
            # Hierarchical 6-finesse exact Student-t(df=4) inference
            Xc = X - np.mean(X); Sxx = float(np.sum(Xc**2))
            th_hat = float(np.sum(Xc * (y - np.mean(y))) / Sxx)
            mu_hat = float(np.mean(y) - th_hat * np.mean(X))
            s2_res = float(np.sum((y - (th_hat * X + mu_hat))**2) / 4.0)
            se_th = float(np.sqrt(s2_res / Sxx))
            t_stat = th_hat / se_th
            p_val = float(1.0 - t_dist.cdf(t_stat, df=4))
            s_hat = float(np.sign(th_hat) * np.sqrt(abs(th_hat)))
            fc6_95 = float(np.sqrt(fc_upper_t(t_stat, df=4) * se_th))
            # Exact marginalized Bayesian 95% credible upper bounds
            s_max = max(5.0e-12, 10.0 * np.sqrt(max(th_hat, 0.0) + 5.0 * se_th))
            sg = np.linspace(0.0, s_max, 25000)
            rss_g = 4.0 * s2_res + Sxx * (sg**2 - th_hat)**2
            lp = -2.5 * np.log(rss_g / np.min(rss_g))
            ps = np.exp(lp); cs = np.cumsum(ps); cs /= cs[-1]
            b_s = float(np.interp(0.95, cs, sg))
            pt = np.exp(lp) * (2.0 * sg); ct = np.cumsum(pt); ct /= ct[-1]
            b_s2 = float(np.interp(0.95, ct, sg))
            out_N.append((s_psi_b, s_hat, t_stat, p_val, f1_fc95, fc6_95, b_s, b_s2))
        s_psi_b, s_hat, t_stat, p_val, f1_fc95, fc6_95, b_s, b_s2 = out_N[0]
        dN6_pct = (out_N[1][5] - fc6_95) / fc6_95 * 100.0
        print(f"    {bname:13s} | {nb:3d} | {s_psi_b:.2e} | {s_hat:.2e} | {t_stat:+5.2f} | {p_val:5.3f} | {f1_fc95:.3e} | {fc6_95:.3e} | {b_s:.3e} | {b_s2:.3e} | {dN6_pct:+5.2f}%")
        assert abs(dN6_pct) < 2.0 and p_val > 0.01
        if bname == "20.5-89.0 Hz":
            S_dA_fc6 = (LAM / np.pi) * fc6_95
            S_dA_bs = (LAM / np.pi) * b_s
            print(f"    Broadband 20.5-89.0 Hz OPD absorption-diff bounds: 6F_FC95 = {S_dA_fc6:.2e} m/rtHz, Bayes(s) = {S_dA_bs:.2e} m/rtHz")

    # Cross-check 2015 Run 6 (arXiv:2005.12913 Table 5, 10 Hz, T = 700 ks)
    N_15 = 2.0 * 7.0e5 / np.pi
    Rc_15 = cav_TF(10.0, N_15, 3.3e-6)[1] / cav_TF(10.0, N_15, 3.3e-6)[0]
    s_phi_tot_15 = (np.pi / LAM) * (1.64 * 2.2e-19)
    s_psi_15 = (np.pi / LAM) * (0.82 * 4.6e-19)
    print(f"    2015 Run 6 (10 Hz, F=700k, a=3.3urad, Table 5): s_phi_tot={s_phi_tot_15:.3e}, leakage={Rc_15*s_psi_15:.3e} rad/rtHz (ratio={s_phi_tot_15/(Rc_15*s_psi_15):.2f})")

    # ------------------------------------------------------------------
    # SECTION 5: THEOREM 1 — 4x4 LOSSY ANISOTROPIC BRAGG MIRROR & FDT
    # ------------------------------------------------------------------
    print("\n[5] Theorem 1: Exact 4x4 Lossy Anisotropic Bragg Stack & Thermal Rotation Floor")
    k0 = 2.0 * np.pi / LAM
    nL0, ns, Np = 1.45, 1.45, 18

    def scalar_bragg(nH_c):
        def iface(n1, n2):
            return 0.5 * np.array([[1 + n2/n1, 1 - n2/n1], [1 - n2/n1, 1 + n2/n1]], dtype=complex)
        def prop(n, d):
            ph = k0 * n * d
            return np.array([[np.exp(-1j*ph), 0], [0, np.exp(1j*ph)]], dtype=complex)
        dH = LAM / (4.0 * np.real(nH_c)); dL = LAM / (4.0 * nL0)
        M = iface(1.0, nH_c)
        for _ in range(Np):
            M = M @ prop(nH_c, dH) @ iface(nH_c, nL0) @ prop(nL0, dL) @ iface(nL0, nH_c)
        M = M @ prop(nH_c, dH) @ iface(nH_c, ns)
        r = M[1, 0] / M[0, 0]; t = 1.0 / M[0, 0]
        R = abs(r)**2; T = ns * abs(t)**2; A = 1.0 - R - T
        return r, t, R, T, A

    nH0 = float(brentq(lambda x: scalar_bragg(x)[3] - 2.40e-6, 2.0, 2.2))
    kappa_H = float(brentq(lambda k: scalar_bragg(nH0 + 1j * k)[4] - 1.70e-6, 0.0, 1e-3))
    r0_sc, t0_sc, R0_sc, T0_sc, A0_sc = scalar_bragg(nH0 + 1j * kappa_H)
    dH, dL = LAM / (4.0 * nH0), LAM / (4.0 * nL0)
    print(f"  Calibrated 37-layer Ta2O5/SiO2 mirror: nH={nH0:.4f}+{kappa_H:.4e}i, T={T0_sc*1e6:.3f} ppm, A={A0_sc*1e6:.3f} ppm")
    assert abs(T0_sc - 2.40e-6) < 1e-10 and abs(A0_sc - 1.70e-6) < 1e-10

    def build_4x4(layers):
        M = np.eye(4, dtype=complex); I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
        for eps_mat, d in layers:
            M = M @ expm(-1j * k0 * d * np.block([[Z2, I2], [eps_mat, Z2]]))
        A = M[:2, :2] + M[:2, 2:] * ns
        B = M[2:, :2] + M[2:, 2:] * ns
        invAB = np.linalg.inv(A + B)
        return (A - B) @ invAB, 2.0 * invAB

    def make_stack(dn_st=0.0, pert_l=None, dn_p=0.0, dkap_p=0.0, gyro=0.0, kh=kappa_H, n_pairs=Np):
        layers = []
        for idx in range(2 * n_pairs + 1):
            is_H = (idx % 2 == 0)
            nb = (nH0 + 1j * kh) if is_H else (nL0 + 0j)
            d0 = dH if is_H else dL
            Nm = np.diag([nb + 0.5 * dn_st, nb - 0.5 * dn_st]) if is_H else np.diag([nb, nb])
            if idx == pert_l:
                Nm = Nm + 0.5 * (dn_p + 1j * dkap_p) * np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
            em = Nm @ Nm
            if idx == pert_l and gyro != 0.0:
                em = em + np.array([[0.0, 1j * gyro], [-1j * gyro, 0.0]], dtype=complex)
            layers.append((em, d0))
        return layers

    rm0, tm0 = build_4x4(make_stack())
    assert abs(rm0[0, 0] - r0_sc) < 1e-14 and abs(tm0[0, 0] - t0_sc) < 1e-16

    dn_st_cal = float(brentq(
        lambda x: np.angle(build_4x4(make_stack(dn_st=x))[0][0, 0] / build_4x4(make_stack(dn_st=x))[0][1, 1]) - ALPHA_EQ,
        0.0, 1e-4,
    ))

    dn_step = 1e-7
    for label, kh, dnst, dkp, npairs, max_rat in [
        ("Lossless Np=30 (T=3e-10, a=0)       ", 0.0,     0.0,       0.0,                  30, 1e-9),
        ("Lossless PVLAS (T=2.4ppm, a=0)      ", 0.0,     0.0,       0.0,                  Np, 2e-6),
        ("Real PVLAS (T=2.4, A=1.7ppm, a=0)   ", kappa_H, 0.0,       0.0,                  Np, 3e-6),
        ("Real PVLAS (T=2.4, A=1.7, a=2.3urad)", kappa_H, dn_st_cal, 0.0,                  Np, 4.5e-6),
        ("Real PVLAS + prop dkap/kap = dn/n   ", kappa_H, dn_st_cal, dn_step*(kappa_H/nH0),Np, 4.5e-6),
    ]:
        rm, _ = build_4x4(make_stack(dn_st=dnst, pert_l=0, dn_p=dn_step, dkap_p=dkp, kh=kh, n_pairs=npairs))
        rat = rm[1, 0] / rm[0, 0]
        phi, psi = float(np.real(rat)), float(np.imag(rat))
        R_xx = float(abs(rm[0, 0])**2)
        rd_r_12 = (rm.conj().T @ rm)[0, 1]
        am = float(np.angle(rm[0, 0] / rm[1, 1]))
        phi_id = float((psi * np.sin(am) + np.real(rd_r_12) / R_xx) / (1.0 + np.cos(am)))
        id_err = abs(phi - phi_id)
        recip_err = abs(rm[0, 1] - rm[1, 0])
        print(f"  {label}: |phi/psi|={abs(phi/psi):.3e}, id_err={id_err:.1e}, |r12-r21|={recip_err:.1e}")
        assert id_err < 1e-22 and recip_err < 1e-16 and abs(phi / psi) < max_rat

    for tag, dnst in [("alpha_m=2.305 urad", dn_st_cal), ("alpha_m=0         ", 0.0)]:
        dpsi = np.zeros(2 * Np + 1); dphi = np.zeros(2 * Np + 1); dphi_k = np.zeros(2 * Np + 1)
        for idx in range(2 * Np + 1):
            rm_n, _ = build_4x4(make_stack(dn_st=dnst, pert_l=idx, dn_p=dn_step))
            dpsi[idx] = np.imag(rm_n[1, 0] / rm_n[0, 0]) / dn_step
            dphi[idx] = np.real(rm_n[1, 0] / rm_n[0, 0]) / dn_step
            rm_k, _ = build_4x4(make_stack(dn_st=dnst, pert_l=idx, dkap_p=dn_step))
            dphi_k[idx] = np.real(rm_k[1, 0] / rm_k[0, 0]) / dn_step
        r_ind = float(np.sqrt(np.sum(dphi**2)) / np.sqrt(np.sum(dpsi**2)))
        r_coh = float(abs(np.sum(dphi[0::2])) / abs(np.sum(dpsi[0::2])))
        r_prop = float(np.sqrt(np.sum((dphi[0::2] + (kappa_H / nH0) * dphi_k[0::2])**2)) / np.sqrt(np.sum(dpsi[0::2]**2)))
        s_th_ind = r_ind * s_psi_10
        s_th_coh = r_coh * s_psi_10
        print(f"  37-layer stack ({tag}): indep={r_ind:.3e} ({s_th_ind:.2e} rad/rtHz), coher={r_coh:.3e} ({s_th_coh:.2e} rad/rtHz), +dkap={r_prop:.3e}")
        assert s_th_coh < 5e-17

    dphi_gyro = np.zeros(2 * Np + 1)
    for idx in range(2 * Np + 1):
        rm_g, _ = build_4x4(make_stack(dn_st=0.0, pert_l=idx, gyro=dn_step))
        dphi_gyro[idx] = np.real(rm_g[1, 0] / rm_g[0, 0]) / dn_step
    V_H, V_L = 5.0, 1.0  # rad/(T*m) at 1064 nm
    dphi_dBz = float(sum(dphi_gyro[i] * ((nH0 * LAM / np.pi) * V_H if i % 2 == 0 else (nL0 * LAM / np.pi) * V_L) for i in range(2 * Np + 1)))
    S_Bz_Al = float(np.sqrt(MU_0**2 * K_B * 300.0 * 3.5e7 / (8.0 * np.pi * 0.01)))
    S_Bz_SS = float(np.sqrt(MU_0**2 * K_B * 300.0 * 1.4e6 / (8.0 * np.pi * 0.01)))
    s_far_Al = abs(dphi_dBz) * S_Bz_Al
    s_far_SS = abs(dphi_dBz) * S_Bz_SS
    print(f"  Non-reciprocal thermal Faraday: |dphi/dBz|={abs(dphi_dBz):.3e} rad/T -> s_phi_Far={s_far_SS:.2e} (SS) to {s_far_Al:.2e} (Al) rad/rtHz")
    assert s_far_Al < 1e-17

    # ------------------------------------------------------------------
    # SECTION 6: EXACT TARGET alpha_EQ* FOR SHOT-NOISE-LIMITED ROTATION
    # ------------------------------------------------------------------
    print("\n[6] Target Round-Trip Retardation alpha_EQ* for Shot-Noise-Limited Rotation Readout")
    A_th, B_th, nu0 = 2.01e-18, 4.63e-19, 15.0  # arXiv:2005.12913 Sec. 6.3.8 Eq. (209)

    def s_psi_emp(f):
        return (np.pi / LAM) * np.sqrt(A_th**2 / (f * (1.0 + (f / nu0)**2)) + B_th**2 * f**(-0.5))

    for I_mW in [0.7, 10.0, 100.0]:
        S_shot = float(np.sqrt(E_CHG / (Q_PD * I_mW * 1e-3)))
        F_ref = 6.88e5
        N_ref = 2.0 * F_ref / np.pi
        a10 = float(brentq(lambda a: cav_TF(10.0, N_ref, a)[1] * s_psi_emp(10.0) - S_shot, 1e-12, 2.0 / N_ref))
        a30 = float(brentq(lambda a: cav_TF(30.0, N_ref, a)[1] * s_psi_emp(30.0) - S_shot, 1e-12, 2.0 / N_ref))
        a80 = float(brentq(lambda a: cav_TF(80.0, N_ref, a)[1] * s_psi_emp(80.0) - S_shot, 1e-12, 2.0 / N_ref))
        s_shot_10 = S_shot / cav_TF(10.0, N_ref, 0.0)[0]
        print(f"  F=6.88e5, I_out={I_mW:5.1f} mW (s_shot@10Hz={s_shot_10:.2e}): alpha_EQ* = {a10*1e9:5.1f} nrad (10Hz), {a30*1e9:5.1f} nrad (30Hz), {a80*1e9:6.1f} nrad (80Hz)")
        assert s_shot_10 > 100.0 * s_th_coh

    elapsed = time.perf_counter() - T0
    print(f"\nALL VERIFICATION CHECKS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
