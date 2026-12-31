#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-003156 (Revision Round 2 for issue #11904):
"Physical origin of the 1/f magnetic power spectrum in the solar-wind injection range"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Verifies:
  Part 1: Theorem 1 — Exact S^2 Parseval bounds, fixed-alignment amplitude-independent
          Lambda_exact(L0) vs. unconstrained Lambda_abs and required L0_max, AND exact
          directional autocorrelation crossing lag (Ci(x_0)=0 -> tau_0*f_min = 0.098120,
          why the small-argument zero 0.089359 fails, O(1/X) upper-cutoff cancellation
          with inertial tail, finite-bandwidth roots, and low-frequency turnover effects).
  Part 2: Theorem 2 — Exact Wiener-Khinchin structure-function curve (Huang+23 Fig. 4b).
  Part 3: Theorem 3 — Exact spectral gap, Darboux intertwining, and strict monotonicity
          of reversible vMF Smoluchowski drift-diffusion on S^2.
  Part 4: Theorem 4 — Exact correlation/spectral scaling for two specific memoryless
          Gaussian-to-S^2 transforms (geodesic exponential wrapping & 3D radial projection).
  Part 5: Theorem 5 — Expanding-wind wave-kinetic theory of PDI:
          [5a] Chandran (2018) homogeneous benchmark;
          [5b] Exact Alfven-surface critical-point scaling, audit of linear fixed-F+
               threshold sensitivity (0.03 vs 0.10), AND full coupled nonlinear 2D
               time-dependent PDE solved across r = r_A (M_A in [0.4, 4.0]) with pump
               depletion, 2D wave-action conservation, grid convergence, and reflection-seed
               sensitivity;
          [5c] Super-Alfvenic radial PDE (12.5 -> 215-430 Rs): conservation, scaling laws,
               Davis+23 steepening & convergence, two-scale bandwidth sensitivity audit
               (showing constant-width migration is NOT resolved by 1D PDI), Tu (1988)
               cascade ablation, and fast-vs-slow 1 au lower-frequency floor.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy import integrate, linalg, optimize, special
from scipy.linalg.blas import dtbsv
from scipy.linalg.lapack import dptsv

R_SUN = 6.957e5       # km
GM_SUN = 1.3271244e11 # km^3 / s^2


def langevin(k):
    if np.isscalar(k):
        return 0.0 if k == 0.0 else 1.0 / np.tanh(k) - 1.0 / k
    k = np.asarray(k, dtype=float)
    out = np.zeros_like(k)
    nz = k > 1e-8
    out[nz] = 1.0 / np.tanh(k[nz]) - 1.0 / k[nz]
    out[~nz] = k[~nz] / 3.0 - (k[~nz] ** 3) / 45.0
    return out


def vmf_longlag_stats(kappa):
    """Exact E[|b1 - b2|], rms(|b1 - b2|), L0 = L(kappa), and Bale+26 eps for vMF(kappa)."""
    m, wm = np.polynomial.legendre.leggauss(40)
    phi = np.linspace(0.0, np.pi, 40, endpoint=False) + np.pi / 80.0
    wphi = np.ones_like(phi) / len(phi)
    pm = np.exp(kappa * (m - 1.0))
    pm /= np.sum(wm * pm)
    mu1 = m[:, None, None]
    mu2 = m[None, :, None]
    s1 = np.sqrt(1.0 - mu1 ** 2)
    s2 = np.sqrt(1.0 - mu2 ** 2)
    d2 = np.maximum(0.0, 2.0 - 2.0 * (mu1 * mu2 + s1 * s2 * np.cos(phi[None, None, :])))
    w3 = (wm * pm)[:, None, None] * (wm * pm)[None, :, None] * wphi[None, None, :]
    d1 = float(np.sum(w3 * np.sqrt(d2)))
    L0 = float(np.sum(wm * pm * m))
    d2_rms = float(np.sqrt(2.0 * (1.0 - L0 ** 2)))
    eps = float(np.sqrt(2.0 / (kappa * L0))) if kappa > 1e-6 else np.inf
    return d1, d2_rms, L0, eps


def part1_parseval_bounds():
    print("=" * 76)
    print("PART 1: THEOREM 1 — EXACT S^2 PARSEVAL BOUNDS & CORONAL-BOUNDARY DICHOTOMY")
    print("=" * 76)

    # Verify uniform-sphere exact <dB>/B = 4/3, hemisphere-like ~1.13, and Huang+26 vMF chords
    d1_iso, d2_iso, L_iso, _ = vmf_longlag_stats(1e-6)
    d1_hem, _, L_hem, _ = vmf_longlag_stats(1.8)
    assert abs(d1_iso - 4.0 / 3.0) < 1e-4, f"Uniform sphere <dB>/B={d1_iso} != 4/3"
    assert abs(d2_iso - np.sqrt(2.0)) < 1e-4
    assert abs(d1_hem - 1.1275) < 1e-3 and abs(L_hem - 0.5006) < 1e-3
    print(f"  Uniform sphere:  E[|db|]/B = {d1_iso:.6f} (exact 4/3 = {4/3:.6f}), rms = {d2_iso:.6f}")
    print(f"  Hemisphere-like (kappa=1.80): L0 = {L_hem:.4f}, E[|db|]/B = {d1_hem:.4f} (Huang+26: ~1.13)")

    # Cross-check Huang+26 Methods vMF mean chords L at <cos theta> = 0.97, 0.90, 0.80, 0.67, 0.31
    for L0_ref, L_h26 in [(0.97, 0.32), (0.90, 0.55), (0.80, 0.76), (0.67, 0.95), (0.31, 1.25)]:
        k_ref = optimize.brentq(lambda k: langevin(k) - L0_ref, 1e-4, 500.0)
        d1_ref, _, _, _ = vmf_longlag_stats(k_ref)
        assert abs(d1_ref - L_h26) < 0.02, f"vMF chord mismatch at L0={L0_ref}: {d1_ref} vs {L_h26}"
    print("  Huang+26 Methods vMF chord table (L0=0.97..0.31 -> L=0.32..1.25) reproduced to < 0.02.")

    # Exact Parseval bounds across published datasets (Bale+26, Huang+26, Matteini+18)
    print("\n  Exact S^2 Parseval ceilings c_{1/f,max} and c_{steep,max}:")
    print(f"  {'Dataset':42s} | {'kappa':>6s} | {'L0':>6s} | {'1-L0^2':>6s} | {'c_1f_max':>8s} | {'c_stp_max':>9s}")
    datasets = [
        ("PSP inner corona (10.6 Rs, Bale+26)", 0.26, None, 1.5, 1.0),
        ("PSP coronal med (Huang+26 <dB>/B=0.45)", None, 15.13, 1.5, 1.0),
        ("PSP outer E1-E28 (56.8 Rs, Bale+26)", 0.57, None, 5.0 / 3.0, 1.0),
        ("Helios 0.3 au (Matteini+18/19, k=1.8)", None, 1.80, 5.0 / 3.0, 1.5),
        ("Ulysses 2.0 au (Matteini+18/19, k=0.8)", None, 0.80, 5.0 / 3.0, 1.5),
    ]
    for label, eps_in, k_in, alpha, dec in datasets:
        if k_in is None:
            k_val = optimize.brentq(lambda k: np.sqrt(2.0 / (k * langevin(k))) - eps_in, 1e-4, 1e4)
        else:
            k_val = k_in
        L0 = float(langevin(k_val))
        var = 1.0 - L0 ** 2
        R = 10.0 ** dec
        c_1f = var / (np.log(R) + 1.0 / (alpha - 1.0))
        c_stp = var * (alpha - 1.0) / (R ** (alpha - 1.0))
        assert c_1f < var and c_stp < c_1f
        print(f"  {label:42s} | {k_val:6.2f} | {L0:6.4f} | {var:6.4f} | {c_1f:8.4f} | {c_stp:9.4f}")

    # Exact dichotomy at Huang+26 coronal crossings (R = 8.0/0.37 = 21.6216, p = -0.69):
    # (a) Fixed-alignment Lambda_exact(L0) is AMPLITUDE-INDEPENDENT and > 1!
    # (b) Unconstrained Lambda_abs < 1 requires L0 to fall to at most L0_max = sqrt(1 - Lambda_abs^2).
    R_H26 = 8.0 / 0.37
    p_cor = -0.69
    phi_p = (1.0 - R_H26 ** (-(1.0 + p_cor))) / (1.0 + p_cor)
    lam_fixed = {}
    var_1f_fac = {}
    for alpha in [1.5, 5.0 / 3.0]:
        denom_cor = phi_p + 1.0 / (alpha - 1.0)
        lam_fixed[alpha] = float(np.sqrt((R_H26 ** (alpha - 1.0) / (alpha - 1.0)) / denom_cor))
        var_1f_fac[alpha] = float((np.log(R_H26) + 1.0 / (alpha - 1.0)) / denom_cor)

    assert abs(lam_fixed[1.5] - 1.5283) < 1e-3 and abs(lam_fixed[5.0 / 3.0] - 1.8285) < 1e-3
    print(f"\n  Coronal-boundary dichotomy (Huang+26: R = 8.0/0.37 = {R_H26:.2f}, p = {p_cor}):")
    print(f"  (a) At FIXED mean alignment L0 (amplitude-independent, 1-L0^2 cancels identically):")
    print(f"      Lambda_exact(L0) = {lam_fixed[1.5]:.4f} (alpha=3/2) and {lam_fixed[5.0/3.0]:.4f} (alpha=5/3) > 1 at ALL amplitudes.")
    print(f"      Even a 1/f continuation at fixed c_b raises variance by {var_1f_fac[1.5]:.4f}x (alpha=3/2) / {var_1f_fac[5.0/3.0]:.4f}x (alpha=5/3).")
    print(f"      (Note: Huang+26's 1.0 and 1.25 are extrapolated increments 0.45*R^((a-1)/2) = "
          f"{0.45*R_H26**0.25:.2f} and {0.45*R_H26**(1/3):.2f}; they state they did not evaluate Lambda.)")

    print(f"\n  (b) Unconstrained sphere/hemisphere ratios & required alignment drop L0_max = sqrt(1 - Lam_abs^2):")
    print(f"  {'Regime (<dB>/|B|)':20s} | {'L0':>6s} | {'1-L0^2':>6s} | {'Lam_ex(3/2)':>11s} | {'Lam_ab(3/2)':>11s} | {'L0_max(3/2)':>11s} | {'Lam_ex(5/3)':>11s} | {'Lam_ab(5/3)':>11s} | {'L0_max(5/3)':>11s}")
    med_vals = {}
    for label, target_d1 in [
        ("Corona lo (0.29)", 0.29),
        ("Corona med (0.45)", 0.45),
        ("Wind <30Rs (0.48)", 0.48),
        ("Wind >30Rs (0.63)", 0.63),
        ("Corona hi (0.70)", 0.70),
    ]:
        km = optimize.brentq(lambda k: vmf_longlag_stats(k)[0] - target_d1, 0.01, 200.0)
        _, _, L0, _ = vmf_longlag_stats(km)
        var = 1.0 - L0 ** 2
        row = {}
        for alpha in [1.5, 5.0 / 3.0]:
            denom_cor = phi_p + 1.0 / (alpha - 1.0)
            cb = var / denom_cor
            la = float(np.sqrt(cb * (R_H26 ** (alpha - 1.0)) / (alpha - 1.0)))
            lex = float(la / np.sqrt(var))
            assert abs(lex - lam_fixed[alpha]) < 1e-12  # exact amplitude independence!
            L0_max = float(np.sqrt(max(0.0, 1.0 - la ** 2)))
            row[alpha] = (lex, la, L0_max)
        if target_d1 == 0.45:
            med_vals = (L0, var, row)
        print(f"  {label:20s} | {L0:6.4f} | {var:6.4f} | {row[1.5][0]:11.4f} | {row[1.5][1]:11.4f} | {row[1.5][2]:11.4f} | "
              f"{row[5.0/3.0][0]:11.4f} | {row[5.0/3.0][1]:11.4f} | {row[5.0/3.0][2]:11.4f}")

    # Verify exact median crossing values (L0=0.9339, L0_max=0.8375 for 3/2 and 0.7566 for 5/3)
    L0_m, var_m, row_m = med_vals
    assert abs(L0_m - 0.9339) < 1e-3 and abs(var_m - 0.1279) < 1e-3
    assert abs(row_m[1.5][2] - 0.8375) < 1e-3 and abs(row_m[5.0 / 3.0][2] - 0.7566) < 1e-3
    k_req_32 = optimize.brentq(lambda k: langevin(k) - row_m[1.5][2], 0.01, 200.0)
    k_req_53 = optimize.brentq(lambda k: langevin(k) - row_m[5.0 / 3.0][2], 0.01, 200.0)
    d1_req_32, _, _, _ = vmf_longlag_stats(k_req_32)
    d1_req_53, _, _, _ = vmf_longlag_stats(k_req_53)
    lh_32, lh_53 = row_m[1.5][1] / np.sqrt(0.75), row_m[5.0 / 3.0][1] / np.sqrt(0.75)
    print(f"  At coronal median (L0={L0_m:.4f}, <dB>/|B|=0.45): Lam_hemi = {lh_32:.3f} (3/2) / {lh_53:.3f} (5/3);")
    print(f"  accommodating steep continuation inside S^2 requires L0 <= {row_m[1.5][2]:.4f} (<dB>/|B| >= {d1_req_32:.3f}, alpha=3/2)")
    print(f"  or L0 <= {row_m[5.0/3.0][2]:.4f} (<dB>/|B| >= {d1_req_53:.3f}, alpha=5/3), contrasting with Huang+26's constant long-lag")
    print(f"  amplitude across crossings (median ratio 1.04).")

    # Exact directional autocorrelation floor-crossing lag (Theorem 1, Corollary 3)
    def r_ir_over_c(X, alpha):
        """Exact X^(alpha-1) * int_X^inf u^(-alpha) cos(u) du via Euler-accelerated half-periods."""
        k0 = int(np.floor(X / np.pi - 0.5)) + 1
        pts = [X] + [(k0 + m + 0.5) * np.pi for m in range(55)]
        terms = [
            integrate.quad(lambda u: (u ** (-alpha)) * np.cos(u), a0, b0, epsabs=1e-15, epsrel=1e-13)[0]
            for a0, b0 in zip(pts[:-1], pts[1:])
        ]
        s = np.cumsum(terms[1:])
        v = s[-25:].copy()
        for _ in range(len(v) - 1):
            v = 0.5 * (v[:-1] + v[1:])
        return float((X ** (alpha - 1.0)) * (terms[0] + v[0]))

    x0 = float(optimize.brentq(lambda x: special.sici(x)[1], 0.1, 1.5, xtol=1e-15, rtol=1e-15))
    tau0_fmin = x0 / (2.0 * np.pi)
    x_asym = float(np.exp(-np.euler_gamma))
    tau_asym_fmin = x_asym / (2.0 * np.pi)
    ci_at_asym = float(special.sici(x_asym)[1])
    rel_err_asym = (tau_asym_fmin - tau0_fmin) / tau0_fmin
    assert abs(x0 - 0.6165054856) < 1e-8 and abs(tau0_fmin - 0.09811990) < 1e-7
    assert ci_at_asym < -0.077 and abs(-ci_at_asym - 0.077781) < 1e-5
    print(f"\n  Exact R(tau) floor-crossing lag (Theorem 1, Corollary 3):")
    print(f"    Pure 1/f wide-band limit (R=f_b/f_min -> inf): Ci(x_0) = 0 at x_0 = {x0:.10f},")
    print(f"      giving exact first crossing tau_0 * f_min = x_0/(2*pi) = {tau0_fmin:.6f} (approx 0.0981).")
    print(f"    Invalid small-argument asymptotic zero (gamma_E + ln x = 0): x_asym = {x_asym:.6f},")
    print(f"      tau_asym * f_min = {tau_asym_fmin:.6f} ({rel_err_asym*100:+.2f}% error); there Ci(x_asym) = {ci_at_asym:+.6f} < 0,")
    print(f"      so (R(tau_asym) - L0^2)/c_1f = -Ci(x_asym) = {-ci_at_asym:+.6f} > 0 (still strictly above L0^2).")

    # Verify exact O(1/X) boundary cancellation between Ci(X) and R_IR(X)/c_{1/f}
    for X_chk in [20.0, 50.0]:
        for a_chk in [1.5, 5.0 / 3.0]:
            s_tot = float(special.sici(X_chk)[1]) + r_ir_over_c(X_chk, a_chk)
            asym_2 = (a_chk - 1.0) * np.cos(X_chk) / (X_chk ** 2)
            assert abs(s_tot - asym_2) < 5.0 / (X_chk ** 3)
    print(f"    Upper-cutoff continuity check: O(1/(2*pi*f_b*tau)) Gibbs terms cancel identically between")
    print(f"      Ci(2*pi*f_b*tau) and R_IR(tau)/c_1f, leaving (alpha-1)*cos(X)/X^2 + O(X^-3).")

    # Exact finite-bandwidth roots tau_* * f_min(R, alpha)
    print(f"    Finite-bandwidth first crossing tau_* * f_min (R = f_b/f_min):")
    print(f"      {'R = f_b/f_min':>13s} | {'Pure 1/f box':>14s} | {'1/f + tail (3/2)':>16s} | {'1/f + tail (5/3)':>16s}")
    for R_bw in [10.0, 21.6216, 10.0 ** 1.5, 100.0, 1000.0]:
        xb = optimize.brentq(lambda x: special.sici(R_bw * x)[1] - special.sici(x)[1], 0.1, 1.5, xtol=1e-13)
        x32 = optimize.brentq(lambda x: special.sici(R_bw * x)[1] - special.sici(x)[1] + r_ir_over_c(R_bw * x, 1.5), 0.1, 1.5, xtol=1e-12)
        x53 = optimize.brentq(lambda x: special.sici(R_bw * x)[1] - special.sici(x)[1] + r_ir_over_c(R_bw * x, 5.0 / 3.0), 0.1, 1.5, xtol=1e-12)
        if R_bw >= 10.0 ** 1.5 - 0.1:
            assert abs(x32 / (2.0 * np.pi) - tau0_fmin) < 2e-4
            assert abs(x53 / (2.0 * np.pi) - tau0_fmin) < 2e-4
        print(f"      {R_bw:13.4f} | {xb/(2*np.pi):14.6f} | {x32/(2*np.pi):16.6f} | {x53/(2*np.pi):16.6f}")

    # Low-frequency turnover comparison below f_min (R -> inf)
    x_wh = float(optimize.brentq(lambda x: np.sin(x) / x - special.sici(x)[1], 1.5, 3.0, xtol=1e-13))
    tau_wh_fmin = x_wh / (2.0 * np.pi)
    # Smooth turnover P(f)/B^2 = c_1f / sqrt(f^2 + f_min^2) -> (R-L0^2)/c_1f = K_0(2*pi*f_min*tau) > 0
    x_k0_chk = 1.0
    pts_k0 = [0.0] + [(m + 0.5) * np.pi / x_k0_chk for m in range(55)]
    tk0 = [
        integrate.quad(lambda u: np.cos(x_k0_chk * u) / np.sqrt(u * u + 1.0), a0, b0, epsabs=1e-14, epsrel=1e-12)[0]
        for a0, b0 in zip(pts_k0[:-1], pts_k0[1:])
    ]
    sk0 = np.cumsum(tk0[1:])
    vk0 = sk0[-25:].copy()
    for _ in range(len(vk0) - 1):
        vk0 = 0.5 * (vk0[:-1] + vk0[1:])
    k0_num = float(tk0[0] + vk0[0])
    k0_ex = float(special.k0(x_k0_chk))
    assert abs(tau_wh_fmin - 0.343175) < 1e-5 and abs(k0_num - k0_ex) < 1e-11
    print(f"    Low-f turnover sensitivity (R -> inf): continuous flat f^0 on [0, f_min] shifts first crossing")
    print(f"      to tau_* * f_min = {tau_wh_fmin:.6f} (x = {x_wh:.6f}); smooth (f^2+f_min^2)^(-1/2) turnover yields")
    print(f"      (R(tau)-L0^2)/c_1f = K_0(2*pi*f_min*tau) > 0 (num={k0_num:.10f} vs K_0(1)={k0_ex:.10f}, no crossing).")


def exact_S2(tau_arr, alpha0, f1=1e-5, f2=1.0):
    out = np.zeros_like(tau_arr, dtype=float)
    for i, tau in enumerate(tau_arr):
        if abs(alpha0 + 1.0) < 1e-12:
            x2, x1 = 2.0 * np.pi * f2 * tau, 2.0 * np.pi * f1 * tau
            _, ci2 = special.sici(x2)
            _, ci1 = special.sici(x1)
            out[i] = 2.0 * ((np.euler_gamma + np.log(x2) - ci2) - (np.euler_gamma + np.log(x1) - ci1))
        elif abs(alpha0) < 1e-12:
            out[i] = 2.0 * ((f2 - f1) - (np.sin(2 * np.pi * f2 * tau) - np.sin(2 * np.pi * f1 * tau)) / (2 * np.pi * tau))
        else:
            x1, x2 = 2.0 * np.pi * f1 * tau, 2.0 * np.pi * f2 * tau
            xm = min(x2, max(x1, 20.0))
            val = 0.0
            if xm > x1:
                v1, _ = integrate.quad(lambda x: (x ** alpha0) * (1.0 - np.cos(x)), x1, xm, limit=200, epsabs=1e-13, epsrel=1e-12)
                val += v1
            if x2 > xm:
                p_int = (x2 ** (alpha0 + 1.0) - xm ** (alpha0 + 1.0)) / (alpha0 + 1.0)
                c_int, _ = integrate.quad(lambda x: x ** alpha0, xm, x2, weight="cos", wvar=1.0, limit=200, epsabs=1e-13, epsrel=1e-12)
                val += p_int - c_int
            out[i] = 2.0 * val / ((2.0 * np.pi * tau) ** (alpha0 + 1.0))
    return out


def part2_wiener_khinchin_sf():
    print("\n" + "=" * 76)
    print("PART 2: THEOREM 2 — EXACT WIENER-KHINCHIN SF CURVE (HUANG+23 FIG. 4b)")
    print("=" * 76)
    f1, f2 = 1e-5, 1.0
    f_win = np.geomspace(10.0 ** (-2.5), 1e-1, 40)
    print(f"  Single power-law P(f) = f^alpha0 on [1e-5, 1] Hz, fit window [10^-2.5, 10^-1] Hz:")
    print(f"  {'alpha0':>7s} | {'naive':>8s} | {'beta2(1/2dt)':>12s} | {'beta2(1/dt)':>11s} | {'deviation':>10s}")
    b_at_m1 = None
    for a0 in [-2.00, -1.67, -1.50, -1.20, -1.00, -0.80, -0.60, -0.40, 0.00]:
        naive = (a0 + 1.0) / 2.0 if a0 < -1.0 else 0.0
        S2_h23 = exact_S2(1.0 / (2.0 * f_win), a0, f1, f2)
        b_h23 = float(np.polyfit(np.log10(f_win), 0.5 * np.log10(S2_h23), 1)[0])
        S2_std = exact_S2(1.0 / f_win, a0, f1, f2)
        b_std = float(np.polyfit(np.log10(f_win), 0.5 * np.log10(S2_std), 1)[0])
        if abs(a0 + 1.0) < 1e-9:
            b_at_m1 = b_h23
        print(f"  {a0:+7.2f} | {naive:+8.4f} | {b_h23:+12.4f} | {b_std:+11.4f} | {b_h23 - naive:+10.4f}")

    assert abs(b_at_m1 - (-0.0888)) < 1e-3, f"Expected -0.0888, got {b_at_m1}"

    f_b = 1e-2
    f_low = np.geomspace(3e-4, 5e-3, 30)
    print(f"\n  Broken power-law (f_b=10 mHz, inertial -5/3, low-f fit window [0.3, 5] mHz):")
    for p in [-1.20, -1.00, -0.80, -0.61, -0.40, 0.00]:
        S2_bpl = exact_S2(1.0 / (2.0 * f_low), p, 1e-5, f_b) * (f_b ** (-p)) + \
                 exact_S2(1.0 / (2.0 * f_low), -5.0 / 3.0, f_b, 1.0) * (f_b ** (5.0 / 3.0))
        b_bpl = float(np.polyfit(np.log10(f_low), 0.5 * np.log10(S2_bpl), 1)[0])
        print(f"    p = {p:+5.2f} -> beta_2(low) = {b_bpl:+.4f} (naive = {min(0.0, (p + 1.0) / 2.0):+.4f})")
        if abs(p + 1.0) < 1e-9:
            assert abs(b_bpl - (-0.0968)) < 1e-3
        if abs(p + 0.61) < 1e-9:
            assert abs(b_bpl - (-0.0314)) < 1e-3


def part3_vmf_spectral_gap():
    print("\n" + "=" * 76)
    print("PART 3: THEOREM 3 — EXACT SPECTRAL GAP OF REVERSIBLE vMF DIFFUSION ON S^2")
    print("=" * 76)

    N = 90
    M = 2 * N + 30
    mu, w = np.polynomial.legendre.leggauss(M)

    P0 = np.zeros((N, M))
    P0[0] = np.sqrt(0.5)
    P0[1] = np.sqrt(1.5) * mu
    for l in range(2, N):
        P0[l] = (np.sqrt((2 * l + 1) * (2 * l - 1)) / l) * mu * P0[l - 1] - \
                ((l - 1) / l) * np.sqrt((2 * l + 1) / (2 * l - 3)) * P0[l - 2]

    s_mu = np.sqrt(1.0 - mu ** 2)
    P1 = np.zeros((N, M))
    P1[0] = np.sqrt(0.75) * s_mu
    P1[1] = np.sqrt(15.0 / 4.0) * mu * s_mu
    for i in range(2, N):
        l = i + 1
        cl = np.sqrt((2 * l + 1) / (2.0 * l * (l + 1)))
        cl1 = np.sqrt((2 * l - 1) / (2.0 * (l - 1) * l))
        cl2 = np.sqrt((2 * l - 3) / (2.0 * (l - 2) * (l - 1)))
        P1[i] = (cl / (l - 1)) * ((2 * l - 1) * mu * (P1[i - 1] / cl1) - l * (P1[i - 2] / cl2))

    h_test = 1.0 + 0.4 * mu - 0.3 * mu ** 2
    hp_test = 0.4 - 0.6 * mu
    for k_chk in [0.5, 2.0, 5.0]:
        wt = np.exp(k_chk * (mu - 1.0))
        lhs = np.sum(w * wt * (((1.0 - mu ** 2) ** 2) * hp_test ** 2 + (2.0 + k_chk * mu) * (1.0 - mu ** 2) * h_test ** 2))
        rhs = np.sum(w * wt * (((1.0 - mu ** 2) * hp_test + (1.0 - mu) * h_test) ** 2 + k_chk * (1.0 - mu ** 2) * h_test ** 2))
        assert abs(lhs - rhs) < 1e-13 * max(1.0, abs(lhs)), f"Completion of squares failed: {lhs} vs {rhs}"
    print("  Completion-of-squares identity verified to < 1e-13 across test kappa.")

    l0_arr = np.arange(0, N)
    l1_arr = np.arange(1, N + 1)
    D0 = np.diag(l0_arr * (l0_arr + 1.0))
    D1 = np.diag(l1_arr * (l1_arr + 1.0))

    def solve_kappa(kappa):
        V_m = 0.25 * (kappa ** 2) * (1.0 - mu ** 2) - kappa * mu
        V_M2 = 0.25 * (kappa ** 2) * (1.0 - mu ** 2)
        ev0, vec0 = linalg.eigh(D0 + (P0 * (w * V_m)) @ P0.T)
        ev1, vec1 = linalg.eigh(D1 + (P1 * (w * V_m)) @ P1.T)
        evM2, _ = linalg.eigh(D1 + (P1 * (w * V_M2)) @ P1.T)

        psi_eq = np.exp(0.5 * kappa * (mu - 1.0))
        psi_eq /= np.sqrt(np.sum(w * psi_eq ** 2))
        L0 = float(np.sum(w * mu * psi_eq ** 2))
        c_par = ((P0 @ (w * (mu - L0) * psi_eq)) @ vec0) ** 2
        c_perp = ((P1 @ (w * s_mu * psi_eq)) @ vec1) ** 2
        parseval_err = abs(np.sum(c_par[1:]) + np.sum(c_perp) - (1.0 - L0 ** 2))

        lams = np.concatenate([ev0[1:30], ev1[:30]])
        cs = np.concatenate([c_par[1:30], c_perp[:30]])
        om = np.geomspace(1e-2, 1e4, 15000)
        denom = lams[:, None] ** 2 + om[None, :] ** 2
        terms = (2.0 * cs * lams)[:, None] / denom
        P_om = np.sum(terms, axis=0)
        slope = np.sum(terms * (-2.0 * om[None, :] ** 2 / denom), axis=0) / P_om
        in_band = np.abs(slope + 1.0) <= 0.1
        w_dec = float(np.sum(in_band) * np.log10(om[1] / om[0]))

        psi1 = vec1[:, 0] @ P1
        if psi1[M // 2] < 0:
            psi1 = -psi1
        mu_exp = float(np.sum(w * mu * psi1 ** 2))
        dlam_dk = float(np.sum(w * (0.5 * kappa * (1.0 - mu ** 2) - mu) * psi1 ** 2))
        h_k = psi1 / (s_mu * np.exp(0.5 * kappa * (mu - 1.0)))
        if kappa > 0:
            mask_in = np.abs(mu) < 0.95
            assert np.all(np.diff(h_k[mask_in]) < 0), f"h_kappa not strictly decreasing at kappa={kappa}!"

        darboux_err = float(np.max(np.abs(ev0[1:11] - evM2[:10])))
        return ev0[0], ev1[0], ev0[1], darboux_err, mu_exp, dlam_dk, w_dec, parseval_err

    print(f"  {'kappa':>5s} | {'lam0(0)':>9s} | {'lam1=lam0(1)':>12s} | {'lam1(0)':>10s} | {'lam1-k':>10s} | {'dlam1/dk':>8s} | {'<mu>_1':>7s} | {'Darboux':>9s} | {'W_1/f(dec)':>10s}")
    max_w_dec = 0.0
    prev_lam1 = -1.0
    for k in [0.0, 0.5, 1.0, 2.0, 4.0, 7.1, 10.0, 15.0, 20.0]:
        l00, l01, l10, derr, mu1, dl, wdec, perr = solve_kappa(k)
        max_w_dec = max(max_w_dec, wdec)
        assert abs(l00) < 1e-11
        assert derr < 1e-10
        assert perr < 1e-12
        assert l01 > prev_lam1
        prev_lam1 = l01
        if k > 0.0:
            assert l01 > max(2.0, k) and l01 < l10
            assert mu1 > 0.0 and dl > 0.0
            if abs(k - 2.0) < 1e-9:
                dk = 1e-4
                fd = (solve_kappa(k + dk)[1] - solve_kappa(k - dk)[1]) / (2.0 * dk)
                assert abs(fd - dl) < 1e-7
        print(f"  {k:5.1f} | {l00:+9.2e} | {l01:12.8f} | {l10:10.6f} | {l01 - k:10.3e} | {dl:8.5f} | {mu1:7.4f} | {derr:9.2e} | {wdec:10.5f}")

    w_lor = float(np.log10(1.1 / 0.9))
    assert max_w_dec < 0.095
    print(f"  Analytic single-Lorentzian 1/f-band width = log10(11/9) = {w_lor:.5f} dec; max over all kappa = {max_w_dec:.5f} dec (< 0.095 dec).")


def part4_memoryless_transforms():
    print("\n" + "=" * 76)
    print("PART 4: THEOREM 4 — TWO SPECIFIC MEMORYLESS GAUSSIAN-TO-S^2 TRANSFORMS")
    print("=" * 76)

    for name, s, gamma in [("gamma=5/3 (s=2/3)", 2.0 / 3.0, 5.0 / 3.0), ("gamma=3/2 (s=1/2)", 0.5, 1.5)]:
        om = np.geomspace(1e-2, 1e3, 120)
        cs, sn = np.cos(0.5 * np.pi * s), np.sin(0.5 * np.pi * s)
        P_w = np.array([
            2.0 * integrate.quad(lambda y: np.exp(-w0 * y - (y ** s) * cs) * np.sin((y ** s) * sn),
                                 0.0, np.inf, limit=200, epsabs=1e-14, epsrel=1e-12)[0]
            for w0 in om
        ])
        slopes = np.gradient(np.log(P_w), np.log(om))
        w_dec = float(np.sum(np.abs(slopes + 1.0) <= 0.1) * np.log10(om[1] / om[0]))
        assert abs(slopes[2]) < 0.03 and abs(slopes[-3] + gamma) < 0.02 and w_dec < 0.40
        print(f"  Geodesic wrapping {name}: slope(low)={slopes[2]:+.4f} (->0), slope(high)={slopes[-3]:+.4f} (->-{gamma:.3f}), "
              f"1/f-width={w_dec:.3f} dec")

    print("  3D radial projection G_3(rho) near-unity expansion check:")
    for eps_r in [1e-2, 1e-3, 1e-4]:
        rho = 1.0 - eps_r
        G3 = (8.0 / (3.0 * np.pi)) * rho * special.hyp2f1(0.5, 0.5, 2.5, rho ** 2)
        asym = 2.0 * eps_r - (16.0 * np.sqrt(2.0) / (3.0 * np.pi)) * (eps_r ** 1.5)
        err = abs((1.0 - G3) - asym)
        assert err < 3.5 * (eps_r ** 2)
        print(f"    1-rho={eps_r:.0e}: 1-G3={1.0 - G3:.8e}, asym={asym:.8e}, (diff)/eps^2={((1.0 - G3) - asym) / eps_r**2:+.4f}")

    rng = np.random.default_rng(3156)
    n_mc = 200000
    rho_mc = 0.7
    X1 = rng.standard_normal((n_mc, 3))
    X2 = rho_mc * X1 + np.sqrt(1.0 - rho_mc ** 2) * rng.standard_normal((n_mc, 3))
    b1 = X1 / np.linalg.norm(X1, axis=1, keepdims=True)
    b2 = X2 / np.linalg.norm(X2, axis=1, keepdims=True)
    mc_val = float(np.mean(np.sum(b1 * b2, axis=1)))
    ex_val = float((8.0 / (3.0 * np.pi)) * rho_mc * special.hyp2f1(0.5, 0.5, 2.5, rho_mc ** 2))
    assert abs(mc_val - ex_val) < 4e-3
    print(f"  3D radial projection MC check (rho=0.7, N=200k): MC={mc_val:.5f} vs exact G_3={ex_val:.5f} (diff={mc_val - ex_val:+.5f})")


def broken_pl_integrals(p, alpha, break_s=1.0):
    I0, _ = integrate.quad(
        lambda y: np.exp((1.0 + p) * y) / ((1.0 + np.exp(break_s * (alpha + p) * y)) ** (1.0 / break_s)),
        -40.0, 40.0, epsabs=1e-12, epsrel=1e-11
    )
    xm = ((1.0 + p) / (alpha - 1.0)) ** (1.0 / (break_s * (alpha + p)))
    Fm = (xm ** (1.0 + p)) / ((1.0 + xm ** (break_s * (alpha + p))) ** (1.0 / break_s))
    intF, _ = integrate.quad(
        lambda x: (x ** (1.0 + p)) / ((1.0 + x ** (break_s * (alpha + p))) ** (1.0 / break_s)),
        0.0, xm, epsabs=1e-12, epsrel=1e-11
    )
    J = (xm * Fm - intF) / I0
    xs = np.geomspace(1e-4, xm, 4000)
    s_ap = break_s * (alpha + p)
    k_loc = xs * (xs ** (1.0 + p)) * ((1.0 + p) - (alpha - 1.0) * (xs ** s_ap)) / ((1.0 + xs ** s_ap) ** (1.0 / break_s + 1.0)) / I0
    return I0, J, float(np.max(k_loc)), xm


def solve_coupled_2d_transalfvenic(
    eps_A=0.45, eta_refl=1.0, enable_pdi=True,
    p=-0.61, alpha=5.0 / 3.0, bs=2.0, f0_mHz=7.0, U_kms=600.0, rA_Rs=12.0,
    x_min=0.4, x_max=4.0, Nr=72, Nu=130, u_min=-6.5, u_max=5.5,
    nu_diff=0.035, t_max=22.0, steady_tol=5e-5
):
    """
    Solve the FULL COUPLED NONLINEAR time-dependent 2D expanding-wind wave-kinetic PDE
    for both N+(x, u, t) and N-(x, u, t) across the Alfven surface x = r/r_A = M_A = 1:
      dN+/dt + d_x[(1 + 1/x) N+] + d_u[(+1/x^2) N+] = A_pdi * F+ * d_u(F-) - S_refl + D_u(N+)
      dN-/dt + d_x[(1 - 1/x) N-] + d_u[(-1/x^2) N-] = A_pdi * F- * d_u(F+) + S_refl + D_u(N-)
    with exact trans-Alfvenic upwind flux splitting of (1 - 1/x) at x = 1 and full pump depletion.
    """
    f0 = f0_mHz * 1e-3
    Om = U_kms / (rA_Rs * R_SUN)
    A_pdi = np.pi ** 2 * f0 / Om
    k0A_dim = np.pi * f0 / Om
    I0, _, _, _ = broken_pl_integrals(p, alpha, bs)

    dx = (x_max - x_min) / Nr
    x = x_min + (np.arange(Nr) + 0.5) * dx
    x_face = x_min + np.arange(Nr + 1) * dx

    u = np.linspace(u_min, u_max, Nu)
    du = u[1] - u[0]
    k = np.exp(u)

    vp_c = 1.0 + 1.0 / x
    up_c = +1.0 / (x ** 2)
    um_c = -1.0 / (x ** 2)

    vp_f = (1.0 + 1.0 / x_face)[:, None]
    vm_f = (1.0 - 1.0 / x_face)[:, None]
    vm_pos = np.maximum(vm_f, 0.0)
    vm_neg = np.minimum(vm_f, 0.0)

    def wkb_N(x_arr):
        X = np.asarray(x_arr)[:, None]
        K = k[None, :]
        wkb = 2.0 * X / (X + 1.0)
        xi = K / wkb
        g = (xi ** (1.0 + p)) / ((1.0 + xi ** (bs * (alpha + p))) ** (1.0 / bs))
        Fp_w = (eps_A ** 2 / I0) * (wkb ** 2) * g
        return Fp_w / K, Fp_w

    Np_wkb, Fp_wkb = wkb_N(x)
    Np_bc_left = wkb_N(np.array([x_face[0]]))[0][0]

    X2d = x[:, None]
    K2d = k[None, :]
    om_r = 0.5 * (1.0 + 1.0 / X2d) / X2d
    two_kvA = 2.0 * K2d * k0A_dim / X2d
    gam_refl = eta_refl * (om_r ** 2) / np.sqrt(two_kvA ** 2 + (2.0 * om_r) ** 2)

    Np = Np_wkb.copy()
    if eta_refl > 0.0:
        Fm_init = eta_refl * ((om_r / np.sqrt(two_kvA ** 2 + (2.0 * om_r) ** 2)) ** 2) * Fp_wkb
        Nm = Fm_init / K2d
    else:
        Nm = 1e-6 * Np_wkb
    Nm_bc_umax = Nm[:, -1].copy()

    k_umin = np.exp(u[0] - 0.5 * du)
    wkb_c = 2.0 * x / (x + 1.0)
    xi_umin = k_umin / wkb_c
    g_umin = (xi_umin ** (1.0 + p)) / ((1.0 + xi_umin ** (bs * (alpha + p))) ** (1.0 / bs))
    Np_bc_umin = ((eps_A ** 2 / I0) * (wkb_c ** 2) * g_umin) / k_umin

    # Pre-allocated block-tridiagonal SPD buffers for direct LAPACK dptsv
    d_2d = np.empty((Nr, Nu))
    e_pad = np.zeros((Nr, Nu))
    d_1d = d_2d.ravel()
    e_1d = e_pad.ravel()[:-1]
    cD_buf = np.empty((Nr, Nu - 1))

    def solve_u_diff_cD(rhs_2d):
        np.negative(cD_buf, out=e_pad[:, :-1])
        e_pad[:, -1] = 0.0
        np.add(cD_buf, 1.0, out=d_2d[:, :-1])
        d_2d[:, -1] = 1.0
        d_2d[:, 1:] += cD_buf
        _, _, x_sol, info = dptsv(d_1d, e_1d, rhs_2d.ravel(), overwrite_d=1, overwrite_e=1, overwrite_b=1)
        assert info == 0
        return x_sol.reshape(Nr, Nu)

    # Pre-allocated work buffers and constants (algebraically identical step loop)
    inv_2du = 1.0 / (2.0 * du)
    inv_dx = 1.0 / dx
    inv_du = 1.0 / du
    inv_du2 = 1.0 / (du * du)
    A_K2d = A_pdi * K2d
    K2d_sq = K2d * K2d
    eps_sens = 1e-300 / K2d
    diff_pref = 0.5 * nu_diff * du * A_pdi
    vp_f1 = vp_f[1:]
    # Exact split index where vm_f = 1 - 1/x_face changes sign (vm_f[:i_A] <= 0, vm_f[i_A:] >= 0)
    i_A = int(np.searchsorted(x_face, 1.0))
    vm_f_sub = vm_f[1:i_A]
    vm_f_sup = vm_f[i_A:-1]
    up_c2 = up_c[:, None]
    um_c2 = um_c[:, None]

    Fp = np.empty((Nr, Nu))
    Fm = np.empty((Nr, Nu))
    dFm = np.zeros((Nr, Nu))
    dFp = np.zeros((Nr, Nu))
    gp = np.empty((Nr, Nu))
    gm = np.empty((Nr, Nu))
    fx_p = np.empty((Nr + 1, Nu))
    fx_p[0, :] = vp_f[0, 0] * Np_bc_left
    fu_p = np.empty((Nr, Nu + 1))
    fu_p[:, 0] = up_c * Np_bc_umin
    fx_m = np.empty((Nr + 1, Nu))
    fu_m = np.empty((Nr, Nu + 1))
    fu_m[:, -1] = um_c * Nm_bc_umax
    Np1 = np.empty((Nr, Nu))
    Nm1 = np.empty((Nr, Nu))
    Np2 = np.empty((Nr, Nu))
    Nm2 = np.empty((Nr, Nu))
    tmp_2d = np.empty((Nr, Nu))
    tmp_2d_b = np.empty((Nr, Nu))
    sens_buf = np.empty((Nr, Nu))
    sf_buf = np.empty((Nr, Nu - 1))

    dt_adv = 0.42 / (np.max(vp_c) / dx + np.max(up_c) / du)
    t = 0.0
    steps = 0
    max_rel_dF = 1.0
    while t < t_max - 1e-12 and steps < 35000:
        np.multiply(K2d, Np, out=Fp)
        np.multiply(K2d, Nm, out=Fm)
        if enable_pdi:
            np.subtract(Fm[:, 2:], Fm[:, :-2], out=dFm[:, 1:-1])
            dFm[:, 1:-1] *= inv_2du
            np.subtract(Fp[:, 2:], Fp[:, :-2], out=dFp[:, 1:-1])
            dFp[:, 1:-1] *= inv_2du
            np.multiply(A_K2d, dFm, out=gp)
            np.multiply(A_K2d, dFp, out=gm)
            Fm_max = np.maximum(Fm.max(axis=1, keepdims=True), 1e-30)
            active = (gm > 0.0) | (Fm > 1e-6 * Fm_max)
            gp_abs = max(abs(float(gp.min())), abs(float(gp.max())))
            if active.any():
                gm_act = gm[active]
                gm_abs = max(abs(float(gm_act.min())), abs(float(gm_act.max())))
            else:
                gm_abs = 0.0
            rate_pdi = max(gp_abs, gm_abs, 1e-30)
            dt = min(dt_adv, 0.20 / rate_pdi, t_max - t)
        else:
            dt = min(dt_adv, t_max - t)

        dt_dx = dt * inv_dx
        dt_du = dt * inv_du

        np.multiply(vp_f1, Np, out=fx_p[1:])
        np.multiply(up_c2, Np, out=fu_p[:, 1:])
        np.subtract(fx_p[1:], fx_p[:-1], out=tmp_2d)
        tmp_2d *= dt_dx
        np.subtract(Np, tmp_2d, out=Np1)
        np.subtract(fu_p[:, 1:], fu_p[:, :-1], out=tmp_2d)
        tmp_2d *= dt_du
        Np1 -= tmp_2d

        np.multiply(Nm[0, :], vm_f[0, 0], out=fx_m[0, :])
        if i_A > 1:
            np.multiply(vm_f_sub, Nm[1:i_A, :], out=fx_m[1:i_A, :])
        if i_A < Nr:
            np.multiply(vm_f_sup, Nm[i_A - 1:Nr - 1, :], out=fx_m[i_A:Nr, :])
        np.multiply(Nm[-1, :], vm_f[-1, 0], out=fx_m[-1, :])

        np.multiply(um_c2, Nm, out=fu_m[:, :-1])
        np.subtract(fx_m[1:], fx_m[:-1], out=tmp_2d)
        tmp_2d *= dt_dx
        np.subtract(Nm, tmp_2d, out=Nm1)
        np.subtract(fu_m[:, 1:], fu_m[:, :-1], out=tmp_2d)
        tmp_2d *= dt_du
        Nm1 -= tmp_2d

        if enable_pdi:
            dtA = dt * A_pdi
            np.multiply(Fp, dFm, out=tmp_2d)
            tmp_2d *= dtA
            tmp_2d += Np1
            np.maximum(1e-300, tmp_2d, out=Np2)

            np.multiply(Fm, dFp, out=tmp_2d)
            tmp_2d *= dtA
            tmp_2d += Nm1
            np.maximum(1e-300, tmp_2d, out=Nm2)
            np.multiply(gm, dt, out=tmp_2d_b)
            mask_exp = tmp_2d_b < -0.5
            if mask_exp.any():
                Nm2[mask_exp] = Nm1[mask_exp] * np.exp(np.clip(tmp_2d_b[mask_exp], -100.0, 0.0))
        else:
            np.maximum(1e-300, Np1, out=Np2)
            np.maximum(1e-300, Nm1, out=Nm2)

        if eta_refl > 0.0:
            np.subtract(Np2, Nm2, out=tmp_2d)
            np.maximum(0.0, tmp_2d, out=tmp_2d)
            tmp_2d *= dt
            tmp_2d *= gam_refl
            np.multiply(Np2, 0.1, out=tmp_2d_b)
            np.minimum(tmp_2d_b, tmp_2d, out=tmp_2d)
            Np2 -= tmp_2d
            Nm2 += tmp_2d

        if enable_pdi:
            np.multiply(Np2, 1e-3, out=sens_buf)
            sens_buf += Nm2
            sens_buf += eps_sens
            np.divide(Nm2, sens_buf, out=sens_buf)
            np.add(sens_buf[:, :-1], sens_buf[:, 1:], out=sf_buf)
            sf_buf *= 0.5

            c_diff = (dt * inv_du2) * diff_pref
            np.multiply(K2d_sq, Nm2, out=tmp_2d)
            np.add(tmp_2d[:, :-1], tmp_2d[:, 1:], out=cD_buf)
            cD_buf *= c_diff
            # Compute Dm coefficients before Np2 is overwritten by dptsv
            np.multiply(K2d_sq, Np2, out=tmp_2d_b)
            Np_new = solve_u_diff_cD(Np2)

            np.add(tmp_2d_b[:, :-1], tmp_2d_b[:, 1:], out=cD_buf)
            cD_buf *= c_diff
            cD_buf *= sf_buf
            Nm_new = solve_u_diff_cD(Nm2)
        else:
            Np_new, Nm_new = Np2, Nm2

        if steps % 300 == 299:
            Fp_new, Fm_new = K2d * Np_new, K2d * Nm_new
            denom_chk = dt * float(Fp_new.max()) + 1e-30
            max_rel_dF = float(max(
                np.abs(Fp_new - Fp).max() / denom_chk,
                np.abs(Fm_new - Fm).max() / denom_chk
            ))
            if t > 4.5 and max_rel_dF < steady_tol:
                Np, Nm = Np_new.copy(), Nm_new.copy()
                t += dt
                steps += 1
                break
        # Swap pre-allocated arrays (Np_new/Nm_new alias Np2/Nm2) with zero allocation
        Np, Np2 = Np_new, Np
        Nm, Nm2 = Nm_new, Nm
        t += dt
        steps += 1

    # Exact 2D steady-state wave-action box conservation residual (including exact PDI u-fluxes)
    Fp = K2d * Np
    Fm = K2d * Nm
    fx_tot_L = float(np.sum(vp_f[0, 0] * Np_bc_left + vm_f[0, 0] * Nm[0, :]) * du)
    fx_tot_R = float(np.sum(vp_f[-1, 0] * Np[-1, :] + vm_f[-1, 0] * Nm[-1, :]) * du)
    pdi_bot = 0.5 * A_pdi * (Fp[:, 0] * Fm[:, 1] + Fp[:, 1] * Fm[:, 0]) if enable_pdi else 0.0
    pdi_top = 0.5 * A_pdi * (Fp[:, -2] * Fm[:, -1] + Fp[:, -1] * Fm[:, -2]) if enable_pdi else 0.0
    fu_tot_bot = float(np.sum((up_c * Np_bc_umin + um_c * Nm[:, 0] - pdi_bot) * dx))
    fu_tot_top = float(np.sum((up_c * Np[:, -1] + um_c * Nm_bc_umax - pdi_top) * dx))
    cons_res = abs((fx_tot_R - fx_tot_L) + (fu_tot_top - fu_tot_bot)) / (abs(fx_tot_L) + abs(fu_tot_bot) + 1e-30)

    return dict(x=x, k=k, Fp=Fp, Fm=Fm, steps=steps, t=t, dFdt=max_rel_dF, cons_res=cons_res, f0_mHz=f0_mHz, rA_Rs=rA_Rs)


def extract_2d_diagnostics(res, Fp_wkb):
    x, k, Fp, Fm = res["x"], res["k"], res["Fp"], res["Fm"]
    f0_mHz = res["f0_mHz"]
    rats, deps, sls, fEs = [], [], [], []
    for ii in range(len(x)):
        k0_loc = 2.0 * x[ii] / (x[ii] + 1.0)
        f_mHz = k * (1.0 + 1.0 / x[ii]) / 2.0 * f0_mHz
        m_un = (k >= 0.05 * k0_loc) & (k <= 0.95 * k0_loc)
        rats.append(float(np.max(Fm[ii, m_un] / (Fp[ii, m_un] + 1e-30))))
        deps.append(float(np.max(Fp[ii, :]) / np.max(Fp_wkb[ii, :])))
        m_sl = (f_mHz >= 0.5) & (f_mHz <= 2.0)
        sls.append(float(np.polyfit(np.log(f_mHz[m_sl]), np.log(Fp[ii, m_sl] / f_mHz[m_sl]), 1)[0]))
        m_fE = (f_mHz >= 0.37) & (f_mHz <= 1000.0)
        fEs.append(float(np.exp(np.sum(np.log(f_mHz[m_fE]) * Fp[ii, m_fE]) / np.sum(Fp[ii, m_fE]))))
    rats, deps, sls, fEs = map(np.array, (rats, deps, sls, fEs))
    fc = lambda cond: float(x[np.where(cond)[0][0]]) if np.any(cond) else np.nan
    return dict(
        ma_dep20=fc(deps <= 0.80),
        ma_sl80=fc(sls <= -0.80),
        ma_sl95=fc(sls <= -0.95),
        ma_r03=fc(rats >= 0.03),
        ma_r10=fc(rats >= 0.10),
        max_ratio=float(np.max(rats)),
        r_at_07=float(rats[np.argmin(np.abs(x - 0.7))]),
        r_at_10=float(rats[np.argmin(np.abs(x - 1.0))]),
        dep_at_35=float(deps[np.argmin(np.abs(x - 3.5))]),
        sl_at_35=float(sls[np.argmin(np.abs(x - 3.5))]),
        fE_07=float(fEs[np.argmin(np.abs(x - 0.7))]),
        fE_35=float(fEs[np.argmin(np.abs(x - 3.5))]),
    )


def run_expanding_pde(
    r_start_Rs=12.5, r_end_Rs=215.0, rA_Rs=12.0, U_kms=600.0,
    f0_mHz=7.0, p=-0.61, alpha=5.0 / 3.0, break_s=2.0, eps_A=0.45,
    Nu=450, nu_diff=0.025, with_refl=False, C_turb=0.0, enable_pdi=True,
    targets=None
):
    """Super-Alfvenic steady-state radial marching solver (r_start > r_A, both U +/- v_A > 0)."""
    rA = rA_Rs * R_SUN
    u = np.linspace(np.log(1e-10), np.log(4e-3), Nu)
    du = u[1] - u[0]
    k = np.exp(u)
    r = r_start_Rs * R_SUN
    vp0 = U_kms * (1.0 + rA / r)
    vm0 = U_kms * (1.0 - rA / r)
    vA0 = U_kms * rA / r
    k0_r = 2.0 * np.pi * (f0_mHz * 1e-3) / vp0
    x = k / k0_r
    I0, _, _, _ = broken_pl_integrals(p, alpha, break_s)
    F0_A = (eps_A ** 2) / I0
    Fp = ((2.0 * U_kms / vp0) ** 2) * F0_A * (x ** (1.0 + p)) / ((1.0 + x ** (break_s * (alpha + p))) ** (1.0 / break_s))
    if with_refl:
        om_r0 = 0.5 * vp0 / r
        Fm = (om_r0 ** 2 / ((2.0 * k * vA0) ** 2 + (2.0 * om_r0) ** 2)) * Fp
    else:
        Fm = 1e-6 * Fp
    Jp = vp0 * Fp / k
    Jm = vm0 * Fm / k
    Q0 = float(np.sum(Jp + Jm) * du)

    if targets is None:
        targets = [17.4, 27.4, 45.7, 64.5, 100.0, 215.0]
    t_list = [tt for tt in targets if r_start_Rs - 1e-9 <= tt <= r_end_Rs + 1e-9]
    t_km = [tt * R_SUN for tt in t_list]
    r_end = r_end_Rs * R_SUN
    ni = 0
    steps = 0
    r_onset = np.nan
    snaps = {}

    def record(rc, Jpc, Jmc):
        vA = U_kms * rA / rc
        vp, vm = U_kms + vA, U_kms - vA
        Fpc, Fmc = k * Jpc / vp, k * Jmc / vm
        f_mHz = k * vp / (2.0 * np.pi) * 1e3
        m_sh = f_mHz >= 0.01
        idx_b = np.where(m_sh)[0][np.argmax(Fmc[m_sh])]
        f_sh = float(f_mHz[idx_b])
        loc_sl = np.gradient(np.log(Fpc + 1e-300), du) - 1.0
        m_1f = (np.abs(loc_sl + 1.0) <= 0.15) & (Fpc >= 0.25 * np.max(Fpc))
        best_l, bs, be, cs_i = 0, -1, -1, -1
        for ii in range(Nu):
            if m_1f[ii]:
                if cs_i < 0:
                    cs_i = ii
            else:
                if cs_i >= 0:
                    if ii - cs_i > best_l:
                        best_l, bs, be = ii - cs_i, cs_i, ii - 1
                    cs_i = -1
        if cs_i >= 0 and Nu - cs_i > best_l:
            best_l, bs, be = Nu - cs_i, cs_i, Nu - 1
        f_lo = float(f_mHz[bs]) if best_l >= 3 else np.nan
        f_hi = float(f_mHz[be]) if best_l >= 3 else np.nan
        w_1f = float(np.log10(f_hi / f_lo)) if best_l >= 3 else 0.0
        m_pl = (f_mHz >= 2.5 * f_sh) & (f_mHz <= 20.0)
        F_pl = float(np.exp(np.mean(np.log(Fpc[m_pl])))) if np.sum(m_pl) >= 3 else float(np.max(Fpc))
        m_D23 = (f_mHz >= 0.4) & (f_mHz <= 3.0)
        a_D23 = float(np.polyfit(np.log10(f_mHz[m_D23]), np.log10(Fpc[m_D23] / f_mHz[m_D23]), 1)[0])
        m_E = (f_mHz >= 0.37) & (f_mHz <= 1000.0)
        f_E = float(np.exp(np.sum(np.log(f_mHz[m_E]) * Fpc[m_E]) / np.sum(Fpc[m_E])))
        Q_rat = float(np.sum(Jpc + Jmc) * du / Q0)
        return dict(r_Rs=rc / R_SUN, f_sh=f_sh, f_lo=f_lo, f_hi=f_hi, w_1f=w_1f, F_pl=F_pl,
                    a_D23=a_D23, f_E=f_E, Q_rat=Q_rat, f_mHz=f_mHz, Fp=Fpc, Fm=Fmc, loc_sl=loc_sl)

    # Pre-allocated 1D work buffers and constants for direct LAPACK dptsv / BLAS dtbsv
    inv_du = 1.0 / du
    inv_2du = 1.0 / (2.0 * du)
    inv_du2 = 1.0 / (du * du)
    pi_U = np.pi * U_kms
    pi_U_k = pi_U * k
    k_sq = k * k
    inv_k = 1.0 / k
    inv_du_k = inv_du * inv_k
    diff_pref_1d = 0.5 * nu_diff * du * pi_U
    fm_thresh_fac = 1e-5 if C_turb > 0.0 else 1e-10
    sqrt_rA = np.sqrt(rA)
    k0_pref = 2.0 * np.pi * (f0_mHz * 1e-3)

    Fp = np.empty(Nu)
    Fm = np.empty(Nu)
    dFm = np.zeros(Nu)
    dFp = np.zeros(Nu)
    gp = np.empty(Nu)
    gm = np.empty(Nu)
    fp = np.zeros(Nu + 1)
    fm = np.zeros(Nu + 1)
    Jp1 = np.empty(Nu)
    Jm1 = np.empty(Nu)
    Jp2 = np.empty(Nu)
    Jm2 = np.empty(Nu)
    tmp1 = np.empty(Nu)
    tmp2 = np.empty(Nu)
    d_tr = np.empty(Nu)
    e_tr = np.empty(Nu - 1)
    cD_1d = np.empty(Nu - 1)
    ab_tu = np.zeros((2, Nu), order="F")
    sens_1d = np.empty(Nu)
    need_onset = True

    while r < r_end - 1e-6 and steps < 200000:
        vA = U_kms * rA / r
        vp, vm = U_kms + vA, U_kms - vA
        inv_vp, inv_vm = 1.0 / vp, 1.0 / vm
        ap, am = +rA / (r * (r + rA)), -rA / (r * (r - rA))
        np.multiply(k, Jp, out=Fp); Fp *= inv_vp
        np.multiply(k, Jm, out=Fm); Fm *= inv_vm
        if enable_pdi:
            np.subtract(Fm[2:], Fm[:-2], out=dFm[1:-1])
            dFm[1:-1] *= inv_2du
            np.subtract(Fp[2:], Fp[:-2], out=dFp[1:-1])
            dFp[1:-1] *= inv_2du
            np.multiply(pi_U_k, dFm, out=gp); gp *= inv_vp
            np.multiply(pi_U_k, dFp, out=gm); gm *= inv_vm
            Fm_max = float(Fm.max())
            active_m = (gm > 0.0) | (Fm > fm_thresh_fac * Fm_max)
            if active_m.any():
                gm_a = gm[active_m]
                rate_gm = max(abs(float(gm_a.min())), abs(float(gm_a.max())))
            else:
                rate_gm = 1e-30
            rate_gp = max(abs(float(gp.min())), abs(float(gp.max())))
        else:
            rate_gp = 0.0
            rate_gm = 1e-30
        dr = min(0.18 / max(abs(ap) * inv_du, abs(am) * inv_du, rate_gp, rate_gm, 1e-30), 0.015 * r, r_end - r)
        if ni < len(t_km):
            dr = min(dr, t_km[ni] - r)
        if dr <= 0.0:
            break

        dr_du = dr * inv_du
        np.multiply(Jp, ap, out=fp[1:])
        np.subtract(fp[1:], fp[:-1], out=tmp1); tmp1 *= dr_du; np.subtract(Jp, tmp1, out=Jp1)
        np.multiply(Jm, am, out=fm[:-1])
        np.subtract(fm[1:], fm[:-1], out=tmp1); tmp1 *= dr_du; np.subtract(Jm, tmp1, out=Jm1)

        if enable_pdi:
            dr_piU = dr * pi_U
            np.multiply(Fp, dFm, out=tmp1); tmp1 *= dr_piU; tmp1 += Jp1; np.maximum(1e-300, tmp1, out=Jp2)
            np.multiply(Fm, dFp, out=tmp1); tmp1 *= dr_piU; tmp1 += Jm1; np.maximum(1e-300, tmp1, out=Jm2)
            np.multiply(gm, dr, out=tmp2)
            mask_exp = tmp2 < -0.5
            if mask_exp.any():
                Jm2[mask_exp] = Jm1[mask_exp] * np.exp(np.clip(tmp2[mask_exp], -100.0, 0.0))
        else:
            np.maximum(1e-300, Jp1, out=Jp2)
            np.maximum(1e-300, Jm1, out=Jm2)

        if with_refl:
            om_r = 0.5 * vp / r
            om_r2 = om_r * om_r
            gam_refl = om_r2 / np.sqrt((4.0 * vA * vA) * k_sq + 4.0 * om_r2)
            np.multiply(Jp2, inv_vp, out=tmp1)
            np.multiply(Jm2, inv_vm, out=tmp2)
            tmp1 -= tmp2
            np.maximum(0.0, tmp1, out=tmp1)
            tmp1 *= dr
            tmp1 *= gam_refl
            np.multiply(Jp2, 0.1, out=tmp2)
            np.minimum(tmp2, tmp1, out=tmp1)
            Jp2 -= tmp1
            Jm2 += tmp1

        if C_turb > 0.0:
            c_pref = C_turb * U_kms * (sqrt_rA / np.sqrt(r))
            fac = dr * inv_du_k
            # cp = c_pref * inv_vp * k^2 * sqrt(max(k * inv_vm * Jm2, 1e-300))
            np.multiply(k, Jm2, out=tmp1); tmp1 *= inv_vm; np.maximum(1e-300, tmp1, out=tmp1); np.sqrt(tmp1, out=tmp1)
            tmp1 *= k_sq; tmp1 *= (c_pref * inv_vp)
            ab_tu[0, :] = 1.0 + fac * tmp1
            ab_tu[1, :-1] = -fac[1:] * tmp1[:-1]
            # cm = c_pref * inv_vm * k^2 * sqrt(max(k * inv_vp * Jp2, 1e-300)) (compute before Jp2 overwritten)
            np.multiply(k, Jp2, out=tmp2); tmp2 *= inv_vp; np.maximum(1e-300, tmp2, out=tmp2); np.sqrt(tmp2, out=tmp2)
            tmp2 *= k_sq; tmp2 *= (c_pref * inv_vm)
            Jp2 = dtbsv(1, ab_tu, Jp2, lower=1, trans=0, diag=0, overwrite_x=1)
            np.maximum(1e-300, Jp2, out=Jp2)
            ab_tu[0, :] = 1.0 + fac * tmp2
            ab_tu[1, :-1] = -fac[1:] * tmp2[:-1]
            Jm2 = dtbsv(1, ab_tu, Jm2, lower=1, trans=0, diag=0, overwrite_x=1)
            np.maximum(1e-300, Jm2, out=Jm2)

        if enable_pdi:
            np.multiply(k, Jp2, out=tmp1); tmp1 *= inv_vp  # Fpm
            np.multiply(k, Jm2, out=tmp2); tmp2 *= inv_vm  # Fmm
            np.multiply(tmp1, 1e-3, out=sens_1d); sens_1d += tmp2; sens_1d += 1e-300; np.divide(tmp2, sens_1d, out=sens_1d)
            c = dr * inv_du2

            tmp2 *= k  # k * Fmm
            np.add(tmp2[:-1], tmp2[1:], out=cD_1d)
            cD_1d *= c * diff_pref_1d * inv_vp
            np.negative(cD_1d, out=e_tr)
            np.add(cD_1d, 1.0, out=d_tr[:-1]); d_tr[-1] = 1.0; d_tr[1:] += cD_1d
            _, _, Jp_sol, info_p = dptsv(d_tr, e_tr, Jp2, overwrite_d=1, overwrite_e=1, overwrite_b=1)
            assert info_p == 0

            tmp1 *= k  # k * Fpm
            np.add(tmp1[:-1], tmp1[1:], out=cD_1d)
            cD_1d *= (c * diff_pref_1d * inv_vm * 0.5) * (sens_1d[:-1] + sens_1d[1:])
            np.negative(cD_1d, out=e_tr)
            np.add(cD_1d, 1.0, out=d_tr[:-1]); d_tr[-1] = 1.0; d_tr[1:] += cD_1d
            _, _, Jm_sol, info_m = dptsv(d_tr, e_tr, Jm2, overwrite_d=1, overwrite_e=1, overwrite_b=1)
            assert info_m == 0
            Jp, Jp2 = Jp_sol, Jp
            Jm, Jm2 = Jm_sol, Jm
        else:
            Jp, Jp2 = Jp2, Jp
            Jm, Jm2 = Jm2, Jm

        r += dr
        steps += 1
        if need_onset:
            Fpc, Fmc = (k * inv_vp) * Jp, (k * inv_vm) * Jm
            k0_loc = k0_pref * inv_vp
            m_un = (k >= 0.05 * k0_loc) & (k <= 0.95 * k0_loc)
            if float((Fmc[m_un] / (Fpc[m_un] + 1e-300)).max()) >= 0.05:
                r_onset = r / R_SUN
                need_onset = False
        if ni < len(t_km) and r >= t_km[ni] - 1e-6:
            snaps[t_list[ni]] = record(r, Jp, Jm)
            ni += 1
    return r_onset, snaps, steps


def part5_expanding_wind_pdi():
    print("\n" + "=" * 76)
    print("PART 5: THEOREM 5 — EXPANDING-WIND WAVE-KINETIC THEORY OF PDI")
    print("=" * 76)

    # --- 5a. Exact Chandran (2018) Homogeneous Benchmark ---
    print("\n[5a] Exact Chandran (2018) homogeneous benchmark (Eqs. 2.11, 6.7-6.8, B5-B9):")
    Nu = 650
    u = np.linspace(np.log(1e-4), np.log(1e3), Nu)
    du = u[1] - u[0]; k = np.exp(u)
    p, alpha = -0.5, 2.0
    Np = (k ** p) / (1.0 + k ** (alpha + p))
    Nm = 1e-12 * np.ones(Nu)
    Q0 = float(np.sum(Np + Nm) * du)
    t, t_end = 0.0, 1000.0
    steps = 0
    inv_2du_5a = 1.0 / (2.0 * du)
    inv_du2_5a = 1.0 / (du * du)
    pi_k_5a = np.pi * k
    diff_5a = 0.025 * du * np.pi * 0.5
    dFm_5a = np.zeros(Nu); dFp_5a = np.zeros(Nu)
    d_5a = np.empty(Nu); e_5a = np.empty(Nu - 1); cD_5a = np.empty(Nu - 1); kF_5a = np.empty(Nu)
    while t < t_end - 1e-9 and steps < 60000:
        Fp, Fm = k * Np, k * Nm
        np.subtract(Fm[2:], Fm[:-2], out=dFm_5a[1:-1]); dFm_5a[1:-1] *= inv_2du_5a
        np.subtract(Fp[2:], Fp[:-2], out=dFp_5a[1:-1]); dFp_5a[1:-1] *= inv_2du_5a
        gm = pi_k_5a * dFp_5a
        Fm_max = np.max(Fm)
        active = (gm > 0.0) | (Fm > 1e-10 * Fm_max)
        dt = min(0.18 / max(np.max(np.abs(pi_k_5a * dFm_5a)), np.max(np.abs(gm[active])), 1e-30), 10.0, t_end - t)
        dt_pi = dt * np.pi
        Np1 = np.maximum(1e-300, Np + dt_pi * Fp * dFm_5a)
        Nm1 = np.maximum(1e-300, Nm + dt_pi * Fm * dFp_5a)
        dt_gm = dt * gm
        mask_exp = dt_gm < -0.5
        if np.any(mask_exp):
            Nm1[mask_exp] = Nm[mask_exp] * np.exp(np.clip(dt_gm[mask_exp], -100.0, 0.0))
        Fpm, Fmm = k * Np1, k * Nm1
        sens = Fmm / (Fmm + 1e-3 * Fpm + 1e-300)
        c = dt * inv_du2_5a
        np.multiply(k, Fmm, out=kF_5a)
        np.add(kF_5a[:-1], kF_5a[1:], out=cD_5a)
        cD_5a *= c * diff_5a
        np.negative(cD_5a, out=e_5a)
        np.add(cD_5a, 1.0, out=d_5a[:-1]); d_5a[-1] = 1.0; d_5a[1:] += cD_5a
        _, _, Np, info_p = dptsv(d_5a, e_5a, Np1, overwrite_d=1, overwrite_e=1, overwrite_b=1)
        assert info_p == 0
        np.multiply(k, Fpm, out=kF_5a)
        np.add(kF_5a[:-1], kF_5a[1:], out=cD_5a)
        cD_5a *= (c * diff_5a * 0.5) * (sens[:-1] + sens[1:])
        np.negative(cD_5a, out=e_5a)
        np.add(cD_5a, 1.0, out=d_5a[:-1]); d_5a[-1] = 1.0; d_5a[1:] += cD_5a
        _, _, Nm, info_m = dptsv(d_5a, e_5a, Nm1, overwrite_d=1, overwrite_e=1, overwrite_b=1)
        assert info_m == 0
        t += dt; steps += 1
    Q_end = float(np.sum(Np + Nm) * du)
    b_num = float(k[np.argmax(k * Nm)])
    b_ana = float((((p + 2.0) * (p + 1.0) / (1.0 - p)) * np.pi * t_end) ** (-1.0 / (p + 2.0)))
    m1f = (k >= 5.0 * b_num) & (k <= 0.5)
    a1f = float(np.polyfit(np.log(k[m1f]), np.log(Np[m1f]), 1)[0])
    aEm = float(np.polyfit(np.log(k[m1f]), np.log(Nm[m1f]), 1)[0])
    assert abs(Q_end / Q0 - 1.0) < 1e-8 and abs(b_num / b_ana - 1.0) < 0.25
    assert abs(a1f + 1.0) < 0.05 and abs(aEm + 2.0) < 0.15
    print(f"  Steps={steps}, Q/Q0={Q_end/Q0:.10f}, b(1000)={b_num:.5f} vs Eq.(B5)={b_ana:.5f} (ratio={b_num/b_ana:.3f})")
    print(f"  1/f slopes: E+ ~ k^{a1f:.3f} (exact -1.000), E- ~ k^{aEm:.3f} (exact -2.000)")

    # --- 5b-1. Exact Alfven-Surface Critical-Point Thresholds & Linear Fixed-F+ Sensitivity Audit ---
    print("\n[5b-1] Exact Alfven-surface critical-point thresholds & linear fixed-F+ audit:")
    print(f"  {'Stream':30s} | {'Omega_A(/s)':>11s} | {'eps_crit(s=1)':>13s} | {'eps_crit(s=2)':>13s} | {'eps_crit(s=inf)':>15s}")
    for lbl, U_A, rA_Rs, f0_mHz, p_s, a_s in [
        ("PSP coronal median (Huang+26)", 500.0, 14.0, 6.5, -0.69, 1.5),
        ("PSP E10 fast stream (Davis+23)", 550.0, 12.0, 7.0, -0.61, 5.0 / 3.0),
        ("Chandran18-mapped fast wind", 733.0, 13.2, 10.0, -0.50, 2.0),
        ("Slow Alfvenic wind", 350.0, 18.0, 6.2, -0.69, 1.5),
    ]:
        Om_A = U_A / (rA_Rs * R_SUN)
        f0 = f0_mHz * 1e-3
        _, _, K1, _ = broken_pl_integrals(p_s, a_s, 1.0)
        _, _, K2, _ = broken_pl_integrals(p_s, a_s, 2.0)
        Kinf = ((1.0 + p_s) ** 2) * (a_s - 1.0) / (a_s + p_s)
        ec1 = np.sqrt(2.0 * Om_A / (np.pi ** 2 * f0 * K1))
        ec2 = np.sqrt(2.0 * Om_A / (np.pi ** 2 * f0 * K2))
        ecinf = np.sqrt(2.0 * Om_A / (np.pi ** 2 * f0 * Kinf))
        print(f"  {lbl:30s} | {Om_A:11.3e} | {ec1:13.3f} | {ec2:13.3f} | {ecinf:15.3f}")

    # Parker (1958) isothermal accelerating wind correction to Omega_A
    cs = 165.0
    r_s_Rs = GM_SUN / (2.0 * cs ** 2) / R_SUN
    def parker_U(r_Rs):
        rhs = 4.0 * np.log(r_Rs / r_s_Rs) + 4.0 * (r_s_Rs / r_Rs) - 3.0
        y = optimize.brentq(lambda yy: yy - np.log(yy) - rhs, 1.0 + 1e-10, rhs + 20.0)
        return cs * np.sqrt(y)
    rA_pk = 13.0
    U_pk = parker_U(rA_pk)
    dU_pk = (2.0 * cs ** 2 / (U_pk * rA_pk * R_SUN)) * (1.0 - r_s_Rs / rA_pk) / (1.0 - (cs / U_pk) ** 2)
    om_ratio = 1.0 + 0.5 * (rA_pk * R_SUN / U_pk) * dU_pk
    assert abs(om_ratio - 1.1866) < 1e-3
    print(f"  Parker (1958) isothermal wind (c_s=165 km/s -> r_s={r_s_Rs:.2f} Rs, r_A=13 Rs): "
          f"U(r_A)={U_pk:.1f} -> U(1au)={parker_U(215.0):.1f} km/s; Omega_A ratio = {om_ratio:.4f} (+{(np.sqrt(om_ratio)-1)*100:.1f}% on eps_crit).")

    # Linear fixed-WKB-F+ 2D solver across r = r_A (explicitly documenting threshold dependence & blowup)
    Nr, Nu2 = 131, 200
    r_grid = np.linspace(0.4, 3.0, Nr)
    dr2 = r_grid[1] - r_grid[0]
    idx_rA = int(np.argmin(np.abs(r_grid - 1.0)))
    assert abs(r_grid[idx_rA] - 1.0) < 1e-12
    u_grid = np.linspace(-5.5, 2.5, Nu2)
    du2 = u_grid[1] - u_grid[0]
    k_grid = np.exp(u_grid)
    p2, a2, bs2, f0_2, U2, rA2 = -0.61, 5.0 / 3.0, 2.0, 7.0e-3, 600.0, 12.0
    Om2 = U2 / (rA2 * R_SUN)
    I0_2, _, _, _ = broken_pl_integrals(p2, a2, bs2)
    R2 = r_grid[:, None]; K2 = k_grid[None, :]
    wkb = 2.0 * R2 / (R2 + 1.0)
    X2 = K2 / wkb
    s_ap = bs2 * (a2 + p2)
    g2d = (X2 ** (1.0 + p2)) / ((1.0 + X2 ** s_ap) ** (1.0 / bs2))
    dg_dlnx = (X2 ** (1.0 + p2)) * ((1.0 + p2) - (a2 - 1.0) * (X2 ** s_ap)) / ((1.0 + X2 ** s_ap) ** (1.0 / bs2 + 1.0))
    k0A_dim = np.pi * f0_2 / Om2
    om_r_dim = 0.5 * (1.0 + 1.0 / R2) / R2
    two_kvA_dim = 2.0 * K2 * k0A_dim / R2
    vr2 = 1.0 - 1.0 / r_grid
    vu2 = 1.0 / (r_grid ** 2)

    # Pure linear reflection floor (gamma_PI = 0) showing why F-/F+ >= 0.03 triggers at M_A = 0.40
    Fp2d_ref = (0.45 ** 2 / I0_2) * (wkb ** 2) * g2d
    S_refl_ref = (om_r_dim ** 2 / two_kvA_dim) * Fp2d_ref
    Fm0 = np.zeros((Nr, Nu2))
    Fm0[:, -1] = (om_r_dim[:, -1] / two_kvA_dim[:, -1]) ** 2 * Fp2d_ref[:, -1]
    for j in range(Nu2 - 2, -1, -1):
        gm_mid = -2.0 * vu2
        sm_mid = 0.5 * (S_refl_ref[:, j] + S_refl_ref[:, j + 1])
        M_sub = 10; ddu = du2 / M_sub; F_cur = Fm0[:, j + 1].copy()
        xs = gm_mid * ddu / vu2; ex = np.exp(xs); phi = np.expm1(xs) / gm_mid
        for _ in range(M_sub):
            F_adv = F_cur.copy()
            for ii in range(idx_rA + 1, Nr):
                ar, au = vr2[ii] / dr2, vu2[ii] / ddu
                F_adv[ii] = (ar * F_adv[ii - 1] + au * F_cur[ii]) / (ar + au)
            for ii in range(idx_rA - 1, -1, -1):
                ar, au = (-vr2[ii]) / dr2, vu2[ii] / ddu
                F_adv[ii] = (ar * F_adv[ii + 1] + au * F_cur[ii]) / (ar + au)
            F_cur = F_adv * ex + sm_mid * phi
        Fm0[:, j] = F_cur
    r0_04 = float(np.max(Fm0[0, (k_grid >= 0.05 * 2 * 0.4 / 1.4) & (k_grid <= 0.95 * 2 * 0.4 / 1.4)] /
                         Fp2d_ref[0, (k_grid >= 0.05 * 2 * 0.4 / 1.4) & (k_grid <= 0.95 * 2 * 0.4 / 1.4)]))
    r0_10 = float(np.max(Fm0[idx_rA, (k_grid >= 0.05) & (k_grid <= 0.95)] /
                         Fp2d_ref[idx_rA, (k_grid >= 0.05) & (k_grid <= 0.95)]))
    assert r0_04 > 0.03
    print(f"\n  Linear fixed-WKB-F+ estimate across r = r_A (no pump depletion; threshold-sensitivity audit):")
    print(f"  Pure linear reflection baseline (gamma_PI=0): max(F-/F+) = {r0_04:.4f} at M_A=0.40, {r0_10:.4f} at M_A=1.00.")
    print(f"  {'eps_A':>5s} | {'R_A':>6s} | {'R(3)/R(.5)':>10s} | {'M_A(0.03)':>9s} | {'M_A(0.10)':>9s} | {'M_A(0.30)':>9s} | {'maxR(M_A=2)':>11s} | {'r_A ODE err':>11s}")
    for eps_t in [0.30, 0.40, 0.45, 0.55]:
        A0 = (np.pi ** 2 * f0_2 / Om2) * (eps_t ** 2)
        Fp2d = (eps_t ** 2 / I0_2) * (wkb ** 2) * g2d
        gam2d = A0 * K2 * (wkb ** 2) * (dg_dlnx / I0_2)
        S_refl = (om_r_dim ** 2 / two_kvA_dim) * Fp2d
        R_A_v = float(np.max(gam2d[idx_rA]) / 2.0)
        R_05 = float(np.max(gam2d[np.argmin(np.abs(r_grid - 0.5))]) / (2.0 / 0.25))
        R_30 = float(np.max(gam2d[np.argmin(np.abs(r_grid - 3.0))]) / (2.0 / 9.0))
        R_jump = R_30 / R_05
        assert abs(R_jump - (8.0 * 243.0 / 64.0) / (8.0 * 0.03125 / 3.375)) < 0.5

        Fm = np.zeros((Nr, Nu2))
        Fm[:, -1] = (om_r_dim[:, -1] / two_kvA_dim[:, -1]) ** 2 * Fp2d[:, -1]
        Fm_ode_rA = np.zeros(Nu2)
        Fm_ode_rA[-1] = Fm[idx_rA, -1]
        for j in range(Nu2 - 2, -1, -1):
            gm_mid = 0.5 * (gam2d[:, j] + gam2d[:, j + 1]) - 2.0 * vu2
            sm_mid = 0.5 * (S_refl[:, j] + S_refl[:, j + 1])
            xA = gm_mid[idx_rA] * du2 / vu2[idx_rA]
            phiA = np.expm1(xA) / gm_mid[idx_rA] if abs(xA) > 1e-8 else du2 / vu2[idx_rA]
            Fm_ode_rA[j] = Fm_ode_rA[j + 1] * np.exp(xA) + sm_mid[idx_rA] * phiA
            M_sub = 10
            ddu = du2 / M_sub
            F_cur = Fm[:, j + 1].copy()
            xs = gm_mid * ddu / vu2
            ex = np.exp(np.clip(xs, -50.0, 50.0))
            phi = np.where(np.abs(xs) > 1e-7, np.expm1(np.clip(xs, -50.0, 50.0)) / np.where(np.abs(gm_mid) > 1e-30, gm_mid, 1.0), ddu / vu2)
            for _ in range(M_sub):
                F_adv = F_cur.copy()
                for ii in range(idx_rA + 1, Nr):
                    ar, au = vr2[ii] / dr2, vu2[ii] / ddu
                    F_adv[ii] = (ar * F_adv[ii - 1] + au * F_cur[ii]) / (ar + au)
                for ii in range(idx_rA - 1, -1, -1):
                    ar, au = (-vr2[ii]) / dr2, vu2[ii] / ddu
                    F_adv[ii] = (ar * F_adv[ii + 1] + au * F_cur[ii]) / (ar + au)
                F_cur = F_adv * ex + sm_mid * phi
            Fm[:, j] = F_cur
        ode_rel_err = float(np.max(np.abs(Fm[idx_rA] - Fm_ode_rA) / (Fm_ode_rA + 1e-30)))
        assert ode_rel_err < 1e-10
        rats_lin = np.array([
            float(np.max(Fm[ii, (k_grid >= 0.05 * 2 * r_grid[ii] / (r_grid[ii] + 1)) & (k_grid <= 0.95 * 2 * r_grid[ii] / (r_grid[ii] + 1))] /
                         Fp2d[ii, (k_grid >= 0.05 * 2 * r_grid[ii] / (r_grid[ii] + 1)) & (k_grid <= 0.95 * 2 * r_grid[ii] / (r_grid[ii] + 1))]))
            for ii in range(Nr)
        ])
        fc_l = lambda thr: float(r_grid[np.where(rats_lin >= thr)[0][0]]) if np.any(rats_lin >= thr) else np.nan
        ma03, ma10, ma30 = fc_l(0.03), fc_l(0.10), fc_l(0.30)
        r_ma2 = float(rats_lin[np.argmin(np.abs(r_grid - 2.0))])
        # Confirm reviewer's check: 0.03 triggers immediately at M_A = 0.40 for all four amplitudes!
        assert abs(ma03 - 0.40) < 1e-9
        print(f"  {eps_t:5.2f} | {R_A_v:6.2f} | {R_jump:10.1f} | {ma03:9.2f} | {ma10:9.2f} | {ma30:9.2f} | {r_ma2:11.2e} | {ode_rel_err:11.2e}")

    # --- 5b-2. FULL COUPLED NONLINEAR 2D PDE ACROSS r = r_A (M_A in [0.4, 4.0]) ---
    print("\n[5b-2] FULL COUPLED NONLINEAR 2D PDE across r = r_A (M_A in [0.4, 4.0], with pump depletion):")
    wkb_72 = solve_coupled_2d_transalfvenic(eps_A=0.45, eta_refl=0.0, enable_pdi=False, Nr=72, Nu=130)
    assert wkb_72["cons_res"] < 1e-6 and wkb_72["dFdt"] < 1e-6
    print(f"  Pure WKB 2D baseline (72x130): dF/dt={wkb_72['dFdt']:.2e}, 2D box cons_res={wkb_72['cons_res']:.2e}")
    print(f"  {'Case':26s} | {'cons_res':>8s} | {'M_A(d20)':>8s} | {'M_A(-.8)':>8s} | {'M_A(-.95)':>9s} | {'max(F-/F+)':>10s} | {'r(M_A=.7)':>9s} | {'f_E(.7->3.5)':>12s}")
    nl_45_coarse = None
    for eps_t in [0.30, 0.40, 0.45, 0.55]:
        wkb_Fp_e = wkb_72["Fp"] * ((eps_t / 0.45) ** 2)
        res_e = solve_coupled_2d_transalfvenic(eps_A=eps_t, eta_refl=1.0, enable_pdi=True, Nr=72, Nu=130, nu_diff=0.035)
        diag = extract_2d_diagnostics(res_e, wkb_Fp_e)
        assert res_e["dFdt"] < 2e-4 and res_e["cons_res"] < 1e-4
        # Nonlinear saturation keeps F-/F+ bounded O(0.1-0.25) (never blowing up!) and raises f_E!
        assert 0.10 < diag["max_ratio"] < 0.25
        assert diag["fE_35"] > diag["fE_07"] + 0.8
        assert diag["sl_at_35"] < -0.98
        if abs(eps_t - 0.45) < 1e-9:
            nl_45_coarse = diag
        print(f"  {f'NL+refl eps={eps_t:.2f} (72x130)':26s} | {res_e['cons_res']:8.2e} | {diag['ma_dep20']:8.2f} | {diag['ma_sl80']:8.2f} | "
              f"{diag['ma_sl95']:9.2f} | {diag['max_ratio']:10.4f} | {diag['r_at_07']:9.4f} | {diag['fE_07']:5.2f}->{diag['fE_35']:5.2f}")

    # Grid convergence at eps_A = 0.45 (108x195, nu=0.025)
    wkb_108 = solve_coupled_2d_transalfvenic(eps_A=0.45, eta_refl=0.0, enable_pdi=False, Nr=108, Nu=195)
    res_108 = solve_coupled_2d_transalfvenic(eps_A=0.45, eta_refl=1.0, enable_pdi=True, Nr=108, Nu=195, nu_diff=0.025)
    diag_108 = extract_2d_diagnostics(res_108, wkb_108["Fp"])
    assert res_108["dFdt"] < 1e-4 and res_108["cons_res"] < 1e-5
    assert abs(diag_108["ma_dep20"] - nl_45_coarse["ma_dep20"]) / diag_108["ma_dep20"] < 0.08
    assert abs(diag_108["ma_sl80"] - nl_45_coarse["ma_sl80"]) / diag_108["ma_sl80"] < 0.08
    print(f"  {'NL+refl eps=0.45 (108x195)':26s} | {res_108['cons_res']:8.2e} | {diag_108['ma_dep20']:8.2f} | {diag_108['ma_sl80']:8.2f} | "
          f"{diag_108['ma_sl95']:9.2f} | {diag_108['max_ratio']:10.4f} | {diag_108['r_at_07']:9.4f} | {diag_108['fE_07']:5.2f}->{diag_108['fE_35']:5.2f}")

    # Reflection-seed sensitivity at eps_A = 0.45 (eta_refl = 0.1 and 0.01)
    for eta_t in [0.1, 0.01]:
        res_s = solve_coupled_2d_transalfvenic(eps_A=0.45, eta_refl=eta_t, enable_pdi=True, Nr=72, Nu=130, nu_diff=0.035)
        diag_s = extract_2d_diagnostics(res_s, wkb_72["Fp"])
        assert res_s["dFdt"] < 1e-4 and res_s["cons_res"] < 1e-4
        assert diag_s["ma_dep20"] > nl_45_coarse["ma_dep20"]
        print(f"  {f'NL eps=0.45 eta={eta_t:g}':26s} | {res_s['cons_res']:8.2e} | {diag_s['ma_dep20']:8.2f} | {diag_s['ma_sl80']:8.2f} | "
              f"{diag_s['ma_sl95']:9.2f} | {diag_s['max_ratio']:10.4f} | {diag_s['r_at_07']:9.4f} | {diag_s['fE_07']:5.2f}->{diag_s['fE_35']:5.2f}")

    # --- 5c. Super-Alfvenic Radial PDE (12.5 -> 215-430 Rs): Conservation, Scaling, Ablation ---
    print("\n[5c] Super-Alfvenic nonlinear radial PDE (12.5 -> 215-430 Rs; conservation, scaling, ablation):")

    ron_cons, sn_cons, st_cons = run_expanding_pde(Nu=450, nu_diff=0.025, with_refl=False, r_end_Rs=215.0)
    Q_err = abs(sn_cons[215.0]["Q_rat"] - 1.0)
    assert Q_err < 1e-6
    print(f"  Pure WKB+PDI exact wave-action flux conservation (12.5->215 Rs, {st_cons} steps): Q/Q0 = {sn_cons[215.0]['Q_rat']:.10f} (|err|={Q_err:.2e})")

    ron_2au, sn_2au, _ = run_expanding_pde(Nu=450, nu_diff=0.025, with_refl=False, r_end_Rs=430.0,
                                           targets=[45.7, 64.5, 100.0, 150.0, 215.0, 300.0, 430.0])
    rs_asym = np.array([100.0, 150.0, 215.0, 300.0, 430.0])
    fsh_asym = np.array([sn_2au[rr]["f_sh"] for rr in rs_asym])
    Fpl_asym = np.array([sn_2au[rr]["F_pl"] for rr in rs_asym])
    p_ref = -0.61
    ex_f = -1.0 / (p_ref + 2.0)
    ex_F = -(p_ref + 1.0) / (p_ref + 2.0)
    y_lin = fsh_asym ** (-(p_ref + 2.0))
    A_fit, B_fit = np.polyfit(rs_asym, y_lin, 1)
    r0_eff = float(-B_fit / A_fit)
    R2_lin = float(1.0 - np.sum((y_lin - (A_fit * rs_asym + B_fit)) ** 2) / np.sum((y_lin - np.mean(y_lin)) ** 2))
    exp_f_v0 = float(np.polyfit(np.log(rs_asym - r0_eff), np.log(fsh_asym), 1)[0])
    exp_F_ron = float(np.polyfit(np.log(rs_asym - ron_2au), np.log(Fpl_asym), 1)[0])
    I0_ref, _, _, _ = broken_pl_integrals(p_ref, 5.0 / 3.0, 2.0)
    C_pref = (4.0 * (p_ref + 2.0) * (p_ref + 1.0) / ((1.0 - p_ref) * I0_ref)) * np.pi * (0.45 ** 2)
    tau_dim = 2.0 * np.pi * 7.0e-3 * (215.0 - ron_2au) * R_SUN / 600.0
    f_ana_1au = 7.0 * ((C_pref * tau_dim) ** ex_f)
    assert R2_lin > 0.995 and abs(exp_f_v0 - ex_f) < 0.06 and abs(exp_F_ron - ex_F) < 0.04
    assert abs(sn_2au[215.0]["f_sh"] / f_ana_1au - 1.0) < 0.15
    assert sn_2au[215.0]["f_E"] > 9.0 and sn_2au[215.0]["f_hi"] > 100.0
    print(f"  Super-Alfvenic radial scaling (100->430 Rs, r_on={ron_2au:.1f} Rs, virtual origin r0={r0_eff:.1f} Rs):")
    print(f"    Linearity of f_sh^-(p+2) vs r: R^2 = {R2_lin:.6f}")
    print(f"    f_min exponent (vs r-r0):   num={exp_f_v0:.4f} vs exact -1/(p+2)={ex_f:.4f}")
    print(f"    F_plat exponent (vs r-ron): num={exp_F_ron:.4f} vs exact -(p+1)/(p+2)={ex_F:.4f} => [f*P_B]_1/f ~ r^{(-3.0 + exp_F_ron):.3f} (exact r^{(-3.0 + ex_F):.3f})")
    print(f"    1 au shock frequency: num={sn_2au[215.0]['f_sh']:.4f} mHz vs closed-form asymptotic={f_ana_1au:.4f} mHz (2 au: {sn_2au[430.0]['f_sh']:.4f} mHz)")
    print(f"    Pure 1D PDI upper-end failure: f_hi(1au)={sn_2au[215.0]['f_hi']:.1f} mHz, f_E(1au)={sn_2au[215.0]['f_E']:.2f} mHz (drifts UP vs obs DOWN!)")

    print("\n  Grid convergence & Davis+23 E10 radial steepening (super-Alfvenic reflection + PDI):")
    ron_350, sn_350, _ = run_expanding_pde(Nu=350, nu_diff=0.04, with_refl=True, r_end_Rs=215.0)
    ron_550, sn_550, _ = run_expanding_pde(Nu=550, nu_diff=0.02, with_refl=True, r_end_Rs=215.0)
    assert abs(ron_550 - ron_350) / ron_550 < 0.03
    assert abs(sn_550[215.0]["f_sh"] - sn_350[215.0]["f_sh"]) / sn_550[215.0]["f_sh"] < 0.05
    assert abs(sn_550[215.0]["F_pl"] - sn_350[215.0]["F_pl"]) / sn_550[215.0]["F_pl"] < 0.03
    assert -0.78 < sn_550[17.4]["a_D23"] < -0.60 and -1.06 < sn_550[45.7]["a_D23"] < -0.94
    print(f"    Nu=350, nu=0.04: r_on={ron_350:.2f} Rs | aD23(17.4,27.4,45.7)=({sn_350[17.4]['a_D23']:+.3f},{sn_350[27.4]['a_D23']:+.3f},{sn_350[45.7]['a_D23']:+.3f}) | 1au f_sh={sn_350[215.0]['f_sh']:.4f} mHz")
    print(f"    Nu=550, nu=0.02: r_on={ron_550:.2f} Rs | aD23(17.4,27.4,45.7)=({sn_550[17.4]['a_D23']:+.3f},{sn_550[27.4]['a_D23']:+.3f},{sn_550[45.7]['a_D23']:+.3f}) | 1au f_sh={sn_550[215.0]['f_sh']:.4f} mHz")

    # Two-scale 1/f bandwidth sensitivity audit (f_b/f_min ~ r^delta, delta = 1/(p+2) - (b-a)/(alpha-1))
    b_H25 = 3.76
    a_H25 = 3.12
    a_pdi_69 = 3.0 + (-0.69 + 1.0) / (-0.69 + 2.0)
    a_pdi_61 = 3.0 + (-0.61 + 1.0) / (-0.61 + 2.0)
    bw_cases = [
        ("Model a_PDI=3.237 (p=-0.69), obs b, a=5/3", -0.69, a_pdi_69, 5.0 / 3.0),
        ("Model a_PDI=3.237 (p=-0.69), obs b, a=3/2", -0.69, a_pdi_69, 1.5),
        ("Obs a_H25=3.12 (p=-0.69), obs b, a=5/3", -0.69, a_H25, 5.0 / 3.0),
        ("Obs a_H25=3.12 (p=-0.69), obs b, a=3/2", -0.69, a_H25, 1.5),
        ("Obs a_H25=3.12 (p=-0.69), med a=1.63", -0.69, a_H25, 1.63),
        ("Model a_PDI=3.281 (p=-0.61), obs b, a=5/3", -0.61, a_pdi_61, 5.0 / 3.0),
        ("Model a_PDI=3.281 (p=-0.61), obs b, a=3/2", -0.61, a_pdi_61, 1.5),
        ("Obs a_H25=3.12 (p=-0.61), obs b, a=5/3", -0.61, a_H25, 5.0 / 3.0),
        ("Obs a_H25=3.12 (p=-0.61), obs b, a=3/2", -0.61, a_H25, 1.5),
    ]
    print(f"\n  Two-scale 1/f bandwidth sensitivity audit (b={b_H25}, Huang+25 obs range migration R^-[0.95..1.26], Sec. 3.2: 0.96..1.28):")
    print(f"    {'Parameter combination':42s} | {'beta_min':>8s} | {'beta_b':>8s} | {'delta':>8s}")
    deltas = {}
    for lbl, p_v, a_v, al_v in bw_cases:
        bmin_v = 1.0 / (p_v + 2.0)
        bb_v = (b_H25 - a_v) / (al_v - 1.0)
        d_v = bmin_v - bb_v
        deltas[lbl] = (bmin_v, bb_v, d_v)
        assert bmin_v < 0.80  # strictly slower than Huang+25's observed R^-0.95 to R^-1.26 migration
        print(f"    {lbl:42s} | {bmin_v:8.4f} | {bb_v:8.4f} | {d_v:+8.4f}")
    assert abs(deltas["Model a_PDI=3.237 (p=-0.69), obs b, a=5/3"][2] - (-0.0217)) < 1e-3
    assert abs(deltas["Model a_PDI=3.237 (p=-0.69), obs b, a=3/2"][2] - (-0.2834)) < 1e-3
    assert abs(deltas["Obs a_H25=3.12 (p=-0.69), obs b, a=5/3"][2] - (-0.1966)) < 1e-3
    assert abs(deltas["Obs a_H25=3.12 (p=-0.69), obs b, a=3/2"][2] - (-0.5166)) < 1e-3
    print(f"    Conclusion: delta = -0.0217 is fragile (mixing model a=3.237 with obs b and alpha=5/3);")
    print(f"    obs a=3.12 gives delta=-0.1966 (5/3) / -0.5166 (3/2), model a with 3/2 gives -0.2834,")
    print(f"    and 1D PDI lower-edge migration r^-0.763 (p=-0.69) / r^-0.719 (p=-0.61) is slower than")
    print(f"    Huang+25's R^-[0.95..1.26] (Sec. 3.2: 0.96..1.28); constant-width migration remains OPEN.")

    _, sn_tu_no_pdi, _ = run_expanding_pde(Nu=350, with_refl=True, C_turb=1.0, enable_pdi=False, r_end_Rs=215.0, targets=[215.0])
    _, sn_tu_pdi, _ = run_expanding_pde(Nu=350, with_refl=True, C_turb=1.0, enable_pdi=True, r_end_Rs=215.0, targets=[215.0])
    f_grid_1 = sn_2au[215.0]["f_mHz"]
    sl_pure = sn_2au[215.0]["loc_sl"][(f_grid_1 >= 0.5) & (f_grid_1 <= 20.0)]
    f_grid_2 = sn_tu_pdi[215.0]["f_mHz"]
    sl_tu = sn_tu_pdi[215.0]["loc_sl"][(f_grid_2 >= 0.2) & (f_grid_2 <= 5.0)]
    sl_nopdi = sn_tu_no_pdi[215.0]["loc_sl"][(f_grid_2 >= 0.2) & (f_grid_2 <= 5.0)]
    assert np.std(sl_pure) < 0.015 and (np.max(sl_tu) - np.min(sl_tu)) > 0.15
    print(f"\n  Isotropic Tu (1988) cascade ablation at 1 au (C_T=1.0):")
    print(f"    Pure expanding-wind PDI [0.5-20 mHz]:  loc_slope mean={np.mean(sl_pure):+.3f}, std={np.std(sl_pure):.4f} (razor-flat 1/f plateau)")
    print(f"    Tu cascade + PDI [0.2-5 mHz]:          loc_slope range=[{np.min(sl_tu):+.3f}, {np.max(sl_tu):+.3f}] (smeared; strong z- damping kills PDI)")
    print(f"    Tu cascade ONLY (PDI=0) [0.2-5 mHz]:   loc_slope range=[{np.min(sl_nopdi):+.3f}, {np.max(sl_nopdi):+.3f}] (rounded peak, no 1/f)")

    print("\n  Fast vs Slow solar-wind 1 au PDI lower-frequency floor (unconstrained WKB upper-speed bound):")
    for lbl, rA_t, U_t, f0_t, p_t, a_t, eps_t in [
        ("Fast E10 (p=-0.61, eps=0.45)", 12.0, 600.0, 7.0, -0.61, 5.0 / 3.0, 0.45),
        ("Fast cor-med (p=-0.69, eps=0.45)", 14.0, 550.0, 6.5, -0.69, 1.5, 0.45),
        ("Fast high-amp (p=-0.61, eps=0.60)", 12.0, 650.0, 7.0, -0.61, 5.0 / 3.0, 0.60),
        ("Slow Alfvenic (U=350, eps=0.40)", 18.0, 350.0, 6.2, -0.69, 1.5, 0.40),
        ("Slow weak-amp (U=350, eps=0.25)", 18.0, 350.0, 6.2, -0.69, 1.5, 0.25),
    ]:
        ron_s, sn_s, _ = run_expanding_pde(r_start_Rs=rA_t + 0.5, r_end_Rs=215.0, rA_Rs=rA_t, U_kms=U_t,
                                           f0_mHz=f0_t, p=p_t, alpha=a_t, eps_A=eps_t, Nu=400, nu_diff=0.025,
                                           with_refl=False, targets=[215.0])
        f_sh_Hz = sn_s[215.0]["f_sh"] * 1e-3
        assert f_sh_Hz > 1.5e-5, f"Unexpectedly low f_sh: {f_sh_Hz}"
        print(f"    {lbl:34s}: r_on={ron_s:5.1f} Rs | f_min^PDI(1 au) = {f_sh_Hz:.2e} Hz ({f_sh_Hz*1e3:.4f} mHz)")


if __name__ == "__main__":
    t_start = time.time()
    part1_parseval_bounds()
    part2_wiener_khinchin_sf()
    part3_vmf_spectral_gap()
    part4_memoryless_transforms()
    part5_expanding_wind_pdi()
    elapsed = time.time() - t_start
    print("\n" + "=" * 76)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 76)
