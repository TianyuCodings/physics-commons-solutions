#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-003156:
"Physical origin of the 1/f magnetic power spectrum in the solar-wind injection range"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network).
Verifies all analytical theorems, bounds, spectral-gap inequalities, Wiener-Khinchin
structure-function curves, memoryless saturation no-go theorems, exact expanding-wind
wave-kinetic conservation laws, trans-Alfvenic 2D regularization, Chandran (2018)
benchmark, grid convergence, ablation tests, and observational comparisons.
"""

import time
import numpy as np
from scipy import integrate, linalg, optimize, special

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
    d1 = np.sum(w3 * np.sqrt(d2))
    L0 = float(np.sum(wm * pm * m))
    d2_rms = np.sqrt(2.0 * (1.0 - L0 ** 2))
    eps = np.sqrt(2.0 / (kappa * L0)) if kappa > 1e-6 else np.inf
    return d1, d2_rms, L0, eps


def part1_parseval_bounds():
    print("=" * 72)
    print("PART 1: THEOREM 1 — EXACT S^2 PARSEVAL BOUNDS & HUANG+26 EQ. (4) LAMBDA TEST")
    print("=" * 72)

    # Verify uniform-sphere exact <dB>/B = 4/3 and hemisphere (kappa=1.8, L0=0.5006) ~ 1.13
    d1_iso, d2_iso, L_iso, _ = vmf_longlag_stats(1e-6)
    d1_hem, _, L_hem, _ = vmf_longlag_stats(1.8)
    assert abs(d1_iso - 4.0 / 3.0) < 1e-4, f"Uniform sphere <dB>/B={d1_iso} != 4/3"
    assert abs(d2_iso - np.sqrt(2.0)) < 1e-4
    assert abs(d1_hem - 1.1275) < 1e-3 and abs(L_hem - 0.5006) < 1e-3
    print(f"  Uniform sphere:  E[|db|]/B = {d1_iso:.6f} (exact 4/3 = {4/3:.6f}), rms = {d2_iso:.6f}")
    print(f"  Hemisphere-like (kappa=1.80): L0 = {L_hem:.4f}, E[|db|]/B = {d1_hem:.4f} (Huang+26: ~1.13)")

    # Exact Parseval bounds across published datasets (Bale+26, Huang+26, Matteini+18)
    print("\n  Exact S^2 Parseval ceilings c_{1/f,max} and c_{steep,max}:")
    print(f"  {'Dataset':42s} | {'kappa':>6s} | {'L0':>6s} | {'1-L0^2':>6s} | {'c_1f_max':>8s} | {'c_stp_max':>9s}")
    datasets = [
        ("PSP inner corona (10.6 Rs, Bale+26)", 0.26, None, 1.5, 1.0),
        ("PSP coronal med (Huang+26 <dB>/B=0.45)", None, 15.13, 1.5, 1.0),
        ("PSP outer E1-E28 (56.8 Rs, Bale+26)", 0.57, None, 5.0 / 3.0, 1.0),
        ("Helios 0.3 au (Matteini+18, k=1.8)", None, 1.80, 5.0 / 3.0, 1.5),
        ("Ulysses 2.0 au (Matteini+18, k=0.8)", None, 0.80, 5.0 / 3.0, 1.5),
    ]
    for label, eps_in, k_in, alpha, dec in datasets:
        if k_in is None:
            k_val = optimize.brentq(lambda k: np.sqrt(2.0 / (k * langevin(k))) - eps_in, 1e-4, 1e4)
        else:
            k_val = k_in
        L0 = langevin(k_val)
        var = 1.0 - L0 ** 2
        R = 10.0 ** dec
        c_1f = var / (np.log(R) + 1.0 / (alpha - 1.0))
        c_stp = var * (alpha - 1.0) / (R ** (alpha - 1.0))
        assert c_1f < var and c_stp < c_1f
        print(f"  {label:42s} | {k_val:6.2f} | {L0:6.4f} | {var:6.4f} | {c_1f:8.4f} | {c_stp:9.4f}")

    # Exact Huang+26 Eq.(4) Lambda_abs (sphere L0>=0) & Lambda_hemi (hemisphere L0>=0.5)
    R_H26 = 8.0 / 0.37  # Huang+26 coronal break 8 mHz to lowest resolved 0.37 mHz
    p_cor = -0.69       # Huang+26 median coronal slope in 0.5-2 mHz
    print(f"\n  Exact Parseval Lambda_abs & Lambda_hemi at Huang+26 Eq. (4) crossings (R=8.0/0.37={R_H26:.2f}, p={p_cor}):")
    print(f"  {'Regime (<dB>/|B|)':22s} | {'kappa':>5s} | {'1-L0^2':>6s} | {'Lam_abs(3/2)':>12s} | {'Lam_hem(3/2)':>12s} | {'Lam_abs(5/3)':>12s} | {'Lam_hem(5/3)':>12s}")
    lam_med = {}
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
        vals = {}
        for alpha in [1.5, 5.0 / 3.0]:
            denom_cor = (1.0 - R_H26 ** (-(1.0 + p_cor))) / (1.0 + p_cor) + 1.0 / (alpha - 1.0)
            cb = var / denom_cor
            la = np.sqrt(cb * (R_H26 ** (alpha - 1.0)) / (alpha - 1.0))
            lh = la / np.sqrt(0.75)
            vals[alpha] = (la, lh)
        if target_d1 == 0.45:
            lam_med = vals
        print(f"  {label:22s} | {km:5.2f} | {var:6.4f} | {vals[1.5][0]:12.3f} | {vals[1.5][1]:12.3f} | "
              f"{vals[5/3][0]:12.3f} | {vals[5/3][1]:12.3f}")

    # Assert that at the coronal boundary median (0.45), BOTH sphere and hemisphere bounds are < 1!
    assert lam_med[1.5][0] < 0.60 and lam_med[1.5][1] < 0.65
    assert lam_med[5.0 / 3.0][0] < 0.70 and lam_med[5.0 / 3.0][1] < 0.80

    # Exact directional autocorrelation floor-crossing lag (Huang+25 Fig. 4)
    tau_star_fmin = np.exp(-np.euler_gamma) / (2.0 * np.pi)
    assert abs(tau_star_fmin - 0.089359) < 1e-5
    print(f"\n  Exact R(tau) logarithmic-decline crossing lag: tau_* * f_min = exp(-gamma_E)/(2*pi) = {tau_star_fmin:.6f}")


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
    print("\n" + "=" * 72)
    print("PART 2: THEOREM 2 — EXACT WIENER-KHINCHIN SF CURVE (HUANG+23 FIG. 4b)")
    print("=" * 72)
    f1, f2 = 1e-5, 1.0
    f_win = np.geomspace(10.0 ** (-2.5), 1e-1, 40)
    print(f"  Single power-law P(f) = f^alpha0 on [1e-5, 1] Hz, fit window [10^-2.5, 10^-1] Hz:")
    print(f"  {'alpha0':>7s} | {'naive':>8s} | {'beta2(1/2dt)':>12s} | {'beta2(1/dt)':>11s} | {'deviation':>10s}")
    b_at_m1 = None
    for a0 in [-2.00, -1.67, -1.50, -1.20, -1.00, -0.80, -0.60, -0.40, 0.00]:
        naive = (a0 + 1.0) / 2.0 if a0 < -1.0 else 0.0
        S2_h23 = exact_S2(1.0 / (2.0 * f_win), a0, f1, f2)
        b_h23 = np.polyfit(np.log10(f_win), 0.5 * np.log10(S2_h23), 1)[0]
        S2_std = exact_S2(1.0 / f_win, a0, f1, f2)
        b_std = np.polyfit(np.log10(f_win), 0.5 * np.log10(S2_std), 1)[0]
        if abs(a0 + 1.0) < 1e-9:
            b_at_m1 = b_h23
        print(f"  {a0:+7.2f} | {naive:+8.4f} | {b_h23:+12.4f} | {b_std:+11.4f} | {b_h23 - naive:+10.4f}")

    # Assert exact match to Huang+23's empirical -0.09 saturation boundary!
    assert abs(b_at_m1 - (-0.0888)) < 1e-3, f"Expected -0.0888, got {b_at_m1}"

    # Broken power-law test: f^p on [1e-5, 1e-2] Hz, f^{-5/3} on [1e-2, 1] Hz, fit over [3e-4, 5e-3] Hz
    f_b = 1e-2
    f_low = np.geomspace(3e-4, 5e-3, 30)
    print(f"\n  Broken power-law (f_b=10 mHz, inertial -5/3, low-f fit window [0.3, 5] mHz):")
    for p in [-1.20, -1.00, -0.80, -0.61, -0.40, 0.00]:
        S2_bpl = exact_S2(1.0 / (2.0 * f_low), p, 1e-5, f_b) * (f_b ** (-p)) + \
                 exact_S2(1.0 / (2.0 * f_low), -5.0 / 3.0, f_b, 1.0) * (f_b ** (5.0 / 3.0))
        b_bpl = np.polyfit(np.log10(f_low), 0.5 * np.log10(S2_bpl), 1)[0]
        print(f"    p = {p:+5.2f} -> beta_2(low) = {b_bpl:+.4f} (naive = {min(0.0, (p + 1.0) / 2.0):+.4f})")
        if abs(p + 1.0) < 1e-9:
            assert abs(b_bpl - (-0.0968)) < 1e-3
        if abs(p + 0.61) < 1e-9:
            assert abs(b_bpl - (-0.0314)) < 1e-3


def part3_vmf_spectral_gap():
    print("\n" + "=" * 72)
    print("PART 3: THEOREM 3 — EXACT vMF SMOLUCHOWSKI SPECTRUM & NO-GO ON S^2")
    print("=" * 72)

    N = 90
    M = 2 * N + 30
    mu, w = np.polynomial.legendre.leggauss(M)

    # Precompute orthonormal associated Legendre functions P_l^0 and P_l^1 on Gauss-Legendre nodes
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

    # Verify completion-of-squares algebraic identity on a non-trivial smooth test function h(mu) = 1 + 0.4*mu - 0.3*mu^2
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

        # Exact PSD and 1/f-band width where |d ln P / d ln omega + 1| <= 0.1
        lams = np.concatenate([ev0[1:30], ev1[:30]])
        cs = np.concatenate([c_par[1:30], c_perp[:30]])
        om = np.geomspace(1e-2, 1e4, 15000)
        denom = lams[:, None] ** 2 + om[None, :] ** 2
        terms = (2.0 * cs * lams)[:, None] / denom
        P_om = np.sum(terms, axis=0)
        slope = np.sum(terms * (-2.0 * om[None, :] ** 2 / denom), axis=0) / P_om
        in_band = np.abs(slope + 1.0) <= 0.1
        w_dec = float(np.sum(in_band) * np.log10(om[1] / om[0]))

        # Wronskian <mu>_{psi_1^2}, Hellmann-Feynman d(lam1)/dkappa, and h_kappa'(mu) < 0 check
        psi1 = vec1[:, 0] @ P1
        if psi1[M // 2] < 0:
            psi1 = -psi1
        mu_exp = float(np.sum(w * mu * psi1 ** 2))
        dlam_dk = float(np.sum(w * (0.5 * kappa * (1.0 - mu ** 2) - mu) * psi1 ** 2))
        # Check h_kappa(mu) = psi1 / (sqrt(1-mu^2) * exp(kappa*(mu-1)/2)) strictly decreasing
        h_k = psi1 / (s_mu * np.exp(0.5 * kappa * (mu - 1.0)))
        if kappa > 0:
            # Restrict slightly inside (-0.99, 0.99) to avoid endpoint underflow at large kappa
            mask_in = np.abs(mu) < 0.95
            dh = np.diff(h_k[mask_in])
            assert np.all(dh < 0), f"h_kappa not strictly decreasing at kappa={kappa}!"

        darboux_err = float(np.max(np.abs(ev0[1:11] - evM2[:10])))
        return ev0[0], ev1[0], ev0[1], darboux_err, mu_exp, dlam_dk, w_dec, parseval_err

    print(f"  {'kappa':>5s} | {'lam0(0)':>9s} | {'lam1=lam0(1)':>12s} | {'lam1(0)':>10s} | {'lam1-k':>10s} | {'dlam1/dk':>8s} | {'<mu>_1':>7s} | {'Darboux':>9s} | {'W_1/f(dec)':>10s}")
    max_w_dec = 0.0
    prev_lam1 = -1.0
    for k in [0.0, 0.5, 1.0, 2.0, 4.0, 7.1, 10.0, 15.0, 20.0]:
        l00, l01, l10, derr, mu1, dl, wdec, perr = solve_kappa(k)
        max_w_dec = max(max_w_dec, wdec)
        assert abs(l00) < 1e-11, f"Zero eigenvalue error: {l00}"
        assert derr < 1e-10, f"Darboux intertwining error: {derr}"
        assert perr < 1e-12, f"Parseval sum error: {perr}"
        assert l01 > prev_lam1, "lam1 not strictly increasing!"
        prev_lam1 = l01
        if k > 0.0:
            assert l01 > max(2.0, k), f"Lower bound violated at k={k}: {l01}"
            assert l01 < l10, f"m=1 < m=0 ordering violated at k={k}"
            assert mu1 > 0.0 and dl > 0.0
            # Verify Hellmann-Feynman against central finite difference at k=2.0
            if abs(k - 2.0) < 1e-9:
                dk = 1e-4
                fd = (solve_kappa(k + dk)[1] - solve_kappa(k - dk)[1]) / (2.0 * dk)
                assert abs(fd - dl) < 1e-7, f"Hellmann-Feynman mismatch: {dl} vs {fd}"
        print(f"  {k:5.1f} | {l00:+9.2e} | {l01:12.8f} | {l10:10.6f} | {l01 - k:10.3e} | {dl:8.5f} | {mu1:7.4f} | {derr:9.2e} | {wdec:10.5f}")

    w_lor = np.log10(1.1 / 0.9)
    assert max_w_dec < 0.095, f"Unexpectedly wide 1/f band: {max_w_dec}"
    print(f"  Analytic single-Lorentzian 1/f-band width = log10(11/9) = {w_lor:.5f} dec; max over all kappa = {max_w_dec:.5f} dec (< 0.095 dec).")


def part4_memoryless_transforms():
    print("\n" + "=" * 72)
    print("PART 4: THEOREM 4 — MEMORYLESS SPHERICAL SATURATION NO-GO RESULTS")
    print("=" * 72)

    # 4a. Geodesic exponential wrapping: R(tau) = exp(-|tau|^s), exact rotated contour transform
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
        assert abs(slopes[2]) < 0.03, f"Low-omega slope not white noise: {slopes[2]}"
        assert abs(slopes[-3] + gamma) < 0.02, f"High-omega slope mismatch: {slopes[-3]}"
        assert w_dec < 0.40, f"Unexpected 1/f plateau: {w_dec}"
        print(f"  Geodesic wrapping {name}: slope(low)={slopes[2]:+.4f} (->0), slope(high)={slopes[-3]:+.4f} (->-{gamma:.3f}), "
              f"1/f-width={w_dec:.3f} dec")

    # 4b. Exact 3D radial projection G_3(rho) = (8/(3*pi)) * rho * 2F1(1/2, 1/2; 5/2; rho^2)
    print("  3D radial projection G_3(rho) near-unity expansion check:")
    for eps_r in [1e-2, 1e-3, 1e-4]:
        rho = 1.0 - eps_r
        G3 = (8.0 / (3.0 * np.pi)) * rho * special.hyp2f1(0.5, 0.5, 2.5, rho ** 2)
        asym = 2.0 * eps_r - (16.0 * np.sqrt(2.0) / (3.0 * np.pi)) * (eps_r ** 1.5)
        err = abs((1.0 - G3) - asym)
        assert err < 3.5 * (eps_r ** 2)
        print(f"    1-rho={eps_r:.0e}: 1-G3={1.0 - G3:.8e}, asym={asym:.8e}, (diff)/eps^2={((1.0 - G3) - asym) / eps_r**2:+.4f}")

    # Monte Carlo cross-check of G_3(rho) at rho = 0.7 (200k samples, fixed seed)
    rng = np.random.default_rng(3156)
    n_mc = 200000
    rho_mc = 0.7
    X1 = rng.standard_normal((n_mc, 3))
    X2 = rho_mc * X1 + np.sqrt(1.0 - rho_mc ** 2) * rng.standard_normal((n_mc, 3))
    b1 = X1 / np.linalg.norm(X1, axis=1, keepdims=True)
    b2 = X2 / np.linalg.norm(X2, axis=1, keepdims=True)
    mc_val = float(np.mean(np.sum(b1 * b2, axis=1)))
    ex_val = float((8.0 / (3.0 * np.pi)) * rho_mc * special.hyp2f1(0.5, 0.5, 2.5, rho_mc ** 2))
    assert abs(mc_val - ex_val) < 4e-3, f"MC mismatch: {mc_val} vs {ex_val}"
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


def run_expanding_pde(
    r_start_Rs=12.5, r_end_Rs=215.0, rA_Rs=12.0, U_kms=600.0,
    f0_mHz=7.0, p=-0.61, alpha=5.0 / 3.0, break_s=2.0, eps_A=0.45,
    Nu=450, nu_diff=0.025, with_refl=False, C_turb=0.0, enable_pdi=True,
    targets=None
):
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
        # Longest contiguous 1/f plateau where |slope + 1| <= 0.15 and Fp >= 0.25*max(Fp)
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

    while r < r_end - 1e-6 and steps < 200000:
        vA = U_kms * rA / r
        vp, vm = U_kms + vA, U_kms - vA
        ap, am = +rA / (r * (r + rA)), -rA / (r * (r - rA))
        Fp, Fm = k * Jp / vp, k * Jm / vm
        dFm = np.zeros(Nu)
        dFp = np.zeros(Nu)
        dFm[1:-1] = (Fm[2:] - Fm[:-2]) / (2.0 * du)
        dFp[1:-1] = (Fp[2:] - Fp[:-2]) / (2.0 * du)
        gp = np.pi * U_kms * (k / vp) * dFm if enable_pdi else np.zeros(Nu)
        gm = np.pi * U_kms * (k / vm) * dFp if enable_pdi else np.zeros(Nu)
        Fm_max = np.max(Fm)
        # In the high-k damped inertial tail (gm < 0), exponential damping is unconditionally stable;
        # enforce explicit CFL on all growing modes (gm > 0), all gp modes, and active damped modes (Fm > 1e-5*Fm_max).
        active_m = (gm > 0.0) | (Fm > (1e-5 if C_turb > 0.0 else 1e-10) * Fm_max)
        rate_gm = np.max(np.abs(gm[active_m])) if np.any(active_m) else 1e-30
        dr = min(0.18 / max(abs(ap) / du, abs(am) / du, np.max(np.abs(gp)), rate_gm, 1e-30), 0.015 * r, r_end - r)
        if ni < len(t_km):
            dr = min(dr, t_km[ni] - r)
        if dr <= 0.0:
            break

        # 1. Conservative upwind WKB wavenumber-shift advection
        fp = np.zeros(Nu + 1)
        fp[1:-1] = ap * Jp[:-1]
        fp[-1] = ap * Jp[-1]
        fm = np.zeros(Nu + 1)
        fm[1:-1] = am * Jm[1:]
        fm[0] = am * Jm[0]
        Jp1 = Jp - (dr / du) * (fp[1:] - fp[:-1])
        Jm1 = Jm - (dr / du) * (fm[1:] - fm[:-1])

        # 2. Exact telescoping PDI update
        if enable_pdi:
            Jp2 = np.maximum(1e-300, Jp1 + dr * (np.pi * U_kms * Fp * dFm))
            dJm = dr * (np.pi * U_kms * Fm * dFp)
            Jm2 = np.where(dr * gm < -0.5, Jm1 * np.exp(np.clip(dr * gm, -100.0, 0.0)), np.maximum(1e-300, Jm1 + dJm))
        else:
            Jp2, Jm2 = np.maximum(1e-300, Jp1), np.maximum(1e-300, Jm1)

        # 3. Optional conservative regularized non-WKB linear reflection coupling
        if with_refl:
            om_r = 0.5 * vp / r
            gam_refl = (om_r ** 2) / np.sqrt((2.0 * k * vA) ** 2 + (2.0 * om_r) ** 2)
            Fp2, Fm2 = k * Jp2 / vp, k * Jm2 / vm
            dJ_ex = np.minimum(0.1 * Jp2, dr * (gam_refl / k) * np.maximum(0.0, Fp2 - Fm2))
            Jp2 = Jp2 - dJ_ex
            Jm2 = Jm2 + dJ_ex

        # 4. Optional Tu (1988) implicit lower-bidiagonal forward turbulent cascade
        if C_turb > 0.0:
            MA = r / rA
            Fp2, Fm2 = k * Jp2 / vp, k * Jm2 / vm
            cp = C_turb * (U_kms / np.sqrt(MA)) * (k ** 2 / vp) * np.sqrt(np.maximum(Fm2, 1e-300))
            cm = C_turb * (U_kms / np.sqrt(MA)) * (k ** 2 / vm) * np.sqrt(np.maximum(Fp2, 1e-300))
            fac = dr / (du * k)
            abp = np.zeros((2, Nu)); abp[0, :] = 1.0 + fac * cp; abp[1, :-1] = -fac[1:] * cp[:-1]
            abm = np.zeros((2, Nu)); abm[0, :] = 1.0 + fac * cm; abm[1, :-1] = -fac[1:] * cm[:-1]
            Jp2 = np.maximum(1e-300, linalg.solve_banded((1, 0), abp, Jp2, overwrite_ab=True, overwrite_b=True, check_finite=False))
            Jm2 = np.maximum(1e-300, linalg.solve_banded((1, 0), abm, Jm2, overwrite_ab=True, overwrite_b=True, check_finite=False))

        # 5. Shock-sensored implicit tridiagonal conservative u-diffusion
        if enable_pdi:
            Fpm, Fmm = k * Jp2 / vp, k * Jm2 / vm
            sensor = Fmm / (Fmm + 1e-3 * Fpm + 1e-300)
            sensor_f = 0.5 * (sensor[:-1] + sensor[1:])
            Dp = nu_diff * du * np.pi * U_kms * 0.5 * (k[:-1] * Fmm[:-1] + k[1:] * Fmm[1:]) / vp
            Dm = nu_diff * du * sensor_f * np.pi * U_kms * 0.5 * (k[:-1] * Fpm[:-1] + k[1:] * Fpm[1:]) / vm
            c = dr / (du * du)
            ab = np.zeros((3, Nu)); ab[0, 1:] = -c * Dp; ab[2, :-1] = -c * Dp; ab[1, :] = 1.0; ab[1, :-1] += c * Dp; ab[1, 1:] += c * Dp
            Jp = linalg.solve_banded((1, 1), ab, Jp2, overwrite_ab=True, overwrite_b=True, check_finite=False)
            ab = np.zeros((3, Nu)); ab[0, 1:] = -c * Dm; ab[2, :-1] = -c * Dm; ab[1, :] = 1.0; ab[1, :-1] += c * Dm; ab[1, 1:] += c * Dm
            Jm = linalg.solve_banded((1, 1), ab, Jm2, overwrite_ab=True, overwrite_b=True, check_finite=False)
        else:
            Jp, Jm = Jp2, Jm2

        r += dr
        steps += 1
        if np.isnan(r_onset):
            Fpc, Fmc = k * Jp / vp, k * Jm / vm
            k0_loc = 2.0 * np.pi * (f0_mHz * 1e-3) / vp
            m_un = (k >= 0.05 * k0_loc) & (k <= 0.95 * k0_loc)
            if np.max(Fmc[m_un] / (Fpc[m_un] + 1e-300)) >= 0.05:
                r_onset = r / R_SUN
        if ni < len(t_km) and r >= t_km[ni] - 1e-6:
            snaps[t_list[ni]] = record(r, Jp, Jm)
            ni += 1
    return r_onset, snaps, steps


def part5_expanding_wind_pdi():
    print("\n" + "=" * 72)
    print("PART 5: THEOREM 5 — EXPANDING-WIND WAVE-KINETIC THEORY OF PDI")
    print("=" * 72)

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
    while t < t_end - 1e-9 and steps < 60000:
        Fp, Fm = k * Np, k * Nm
        dFm = np.zeros(Nu); dFp = np.zeros(Nu)
        dFm[1:-1] = (Fm[2:] - Fm[:-2]) / (2.0 * du)
        dFp[1:-1] = (Fp[2:] - Fp[:-2]) / (2.0 * du)
        gm = np.pi * k * dFp
        Fm_max = np.max(Fm)
        active = (gm > 0.0) | (Fm > 1e-10 * Fm_max)
        dt = min(0.18 / max(np.max(np.abs(np.pi * k * dFm)), np.max(np.abs(gm[active])), 1e-30), 10.0, t_end - t)
        Np1 = np.maximum(1e-300, Np + dt * np.pi * Fp * dFm)
        Nm1 = np.where(dt * gm < -0.5, Nm * np.exp(np.clip(dt * gm, -100.0, 0.0)), np.maximum(1e-300, Nm + dt * np.pi * Fm * dFp))
        Fpm, Fmm = k * Np1, k * Nm1
        sens = Fmm / (Fmm + 1e-3 * Fpm + 1e-300)
        sf = 0.5 * (sens[:-1] + sens[1:])
        Dp = 0.025 * du * np.pi * 0.5 * (k[:-1] * Fmm[:-1] + k[1:] * Fmm[1:])
        Dm = 0.025 * du * sf * np.pi * 0.5 * (k[:-1] * Fpm[:-1] + k[1:] * Fpm[1:])
        c = dt / (du * du)
        ab = np.zeros((3, Nu)); ab[0, 1:] = -c * Dp; ab[2, :-1] = -c * Dp; ab[1, :] = 1.0; ab[1, :-1] += c * Dp; ab[1, 1:] += c * Dp
        Np = linalg.solve_banded((1, 1), ab, Np1, overwrite_ab=True, overwrite_b=True, check_finite=False)
        ab = np.zeros((3, Nu)); ab[0, 1:] = -c * Dm; ab[2, :-1] = -c * Dm; ab[1, :] = 1.0; ab[1, :-1] += c * Dm; ab[1, 1:] += c * Dm
        Nm = linalg.solve_banded((1, 1), ab, Nm1, overwrite_ab=True, overwrite_b=True, check_finite=False)
        t += dt; steps += 1
    Q_end = float(np.sum(Np + Nm) * du)
    b_num = float(k[np.argmax(k * Nm)])
    b_ana = float((((p + 2.0) * (p + 1.0) / (1.0 - p)) * np.pi * t_end) ** (-1.0 / (p + 2.0)))
    m1f = (k >= 5.0 * b_num) & (k <= 0.5)
    a1f = float(np.polyfit(np.log(k[m1f]), np.log(Np[m1f]), 1)[0])
    aEm = float(np.polyfit(np.log(k[m1f]), np.log(Nm[m1f]), 1)[0])
    assert abs(Q_end / Q0 - 1.0) < 1e-8
    assert abs(b_num / b_ana - 1.0) < 0.25
    assert abs(a1f + 1.0) < 0.05 and abs(aEm + 2.0) < 0.15
    print(f"  Steps={steps}, Q/Q0={Q_end/Q0:.10f}, b(1000)={b_num:.5f} vs Eq.(B5)={b_ana:.5f} (ratio={b_num/b_ana:.3f})")
    print(f"  1/f slopes: E+ ~ k^{a1f:.3f} (exact -1.000), E- ~ k^{aEm:.3f} (exact -2.000)")

    # --- 5b. Exact Alfvén-Surface Critical-Point Thresholds & 2D Trans-Alfvénic PDE ---
    print("\n[5b] Exact Alfvén-surface critical-point thresholds & 2D trans-Alfvénic PDE:")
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
          f"U(r_A)={U_pk:.1f} -> U(1au)={parker_U(215.0):.1f} km/s; Omega_A(Parker)/Omega_A(const-U) = {om_ratio:.4f} (+{(np.sqrt(om_ratio)-1)*100:.1f}% on eps_crit).")

    # Exact 2D trans-Alfvénic PDE across r = r_A (M_A in [0.4, 3.0]) with continuous non-WKB reflection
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

    print("\n  Exact 2D trans-Alfvénic PDE nonlinear onset (F^-/F^+ >= 0.1 in k < k_0) across r = r_A:")
    print(f"  {'eps_A':>5s} | {'R_A':>6s} | {'R(0.5)':>6s} | {'R(3.0)':>6s} | {'M_A_onset':>9s} | {'r_onset(Rs)':>11s} | {'r_A ODE err':>11s}")
    for eps_t in [0.30, 0.40, 0.45, 0.55]:
        A0 = (np.pi ** 2 * f0_2 / Om2) * (eps_t ** 2)
        Fp2d = (eps_t ** 2 / I0_2) * (wkb ** 2) * g2d
        gam2d = A0 * K2 * (wkb ** 2) * (dg_dlnx / I0_2)
        S_refl = (om_r_dim ** 2 / two_kvA_dim) * Fp2d
        # Verify exact R(M_A) = 8*M_A^5/(M_A+1)^3 * R_A scaling
        R_A_v = float(np.max(gam2d[idx_rA]) / 2.0)
        R_05 = float(np.max(gam2d[np.argmin(np.abs(r_grid - 0.5))]) / (2.0 / 0.25))
        R_30 = float(np.max(gam2d[np.argmin(np.abs(r_grid - 3.0))]) / (2.0 / 9.0))
        assert abs(R_30 / R_05 - (8.0 * 243.0 / 64.0) / (8.0 * 0.03125 / 3.375)) < 0.5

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
        # Find exact onset M_A where max(F-/F+) in unstable band crosses 0.1
        MA_on = np.nan
        for ii in range(Nr):
            k0_loc = 2.0 * r_grid[ii] / (r_grid[ii] + 1.0)
            m_un = (k_grid >= 0.05 * k0_loc) & (k_grid <= 0.95 * k0_loc)
            if np.max(Fm[ii, m_un] / Fp2d[ii, m_un]) >= 0.1:
                MA_on = float(r_grid[ii])
                break
        assert 1.0 <= MA_on <= 2.4, f"Onset MA out of expected trans-Alfvenic band: {MA_on}"
        print(f"  {eps_t:5.2f} | {R_A_v:6.2f} | {R_05:6.3f} | {R_30:6.2f} | {MA_on:9.2f} | {MA_on * rA2:11.1f} | {ode_rel_err:11.2e}")

    # --- 5c. Full Nonlinear Expanding-Wind PDE: Conservation, Convergence, Radial Laws, Ablation ---
    print("\n[5c] Full nonlinear expanding-wind PDE (conservation, convergence, scaling laws, ablation):")

    # 1. Exact wave-action conservation test (pure WKB + PDI, with_refl=False, 12.5 -> 215 Rs)
    ron_cons, sn_cons, st_cons = run_expanding_pde(Nu=450, nu_diff=0.025, with_refl=False, r_end_Rs=215.0)
    Q_err = abs(sn_cons[215.0]["Q_rat"] - 1.0)
    assert Q_err < 1e-6, f"Wave-action conservation error too large: {Q_err}"
    print(f"  Pure WKB+PDI exact wave-action flux conservation (12.5->215 Rs, {st_cons} steps): Q/Q0 = {sn_cons[215.0]['Q_rat']:.10f} (|err|={Q_err:.2e})")

    # Verify super-Alfvenic radial scaling laws on pure WKB+PDI run (100, 150, 215, 300, 430 Rs)
    ron_2au, sn_2au, _ = run_expanding_pde(Nu=450, nu_diff=0.025, with_refl=False, r_end_Rs=430.0,
                                           targets=[45.7, 64.5, 100.0, 150.0, 215.0, 300.0, 430.0])
    rs_asym = np.array([100.0, 150.0, 215.0, 300.0, 430.0])
    fsh_asym = np.array([sn_2au[rr]["f_sh"] for rr in rs_asym])
    Fpl_asym = np.array([sn_2au[rr]["F_pl"] for rr in rs_asym])
    p_ref = -0.61
    ex_f = -1.0 / (p_ref + 2.0)
    ex_F = -(p_ref + 1.0) / (p_ref + 2.0)
    # Exact Chandran-mapped linear relation: f_sh^{-(p+2)} = A * r + B (R^2 -> 1, virtual origin r0 = -B/A)
    y_lin = fsh_asym ** (-(p_ref + 2.0))
    A_fit, B_fit = np.polyfit(rs_asym, y_lin, 1)
    r0_eff = float(-B_fit / A_fit)
    R2_lin = float(1.0 - np.sum((y_lin - (A_fit * rs_asym + B_fit)) ** 2) / np.sum((y_lin - np.mean(y_lin)) ** 2))
    exp_f_v0 = float(np.polyfit(np.log(rs_asym - r0_eff), np.log(fsh_asym), 1)[0])
    exp_F_ron = float(np.polyfit(np.log(rs_asym - ron_2au), np.log(Fpl_asym), 1)[0])
    # Closed-form asymptotic f_min(215 Rs)
    I0_ref, _, _, _ = broken_pl_integrals(p_ref, 5.0 / 3.0, 2.0)
    C_pref = (4.0 * (p_ref + 2.0) * (p_ref + 1.0) / ((1.0 - p_ref) * I0_ref)) * np.pi * (0.45 ** 2)
    tau_dim = 2.0 * np.pi * 7.0e-3 * (215.0 - ron_2au) * R_SUN / 600.0
    f_ana_1au = 7.0 * ((C_pref * tau_dim) ** ex_f)
    assert R2_lin > 0.995, f"f_sh^-(p+2) vs r linearity R^2={R2_lin}"
    assert abs(exp_f_v0 - ex_f) < 0.06 and abs(exp_F_ron - ex_F) < 0.04
    assert abs(sn_2au[215.0]["f_sh"] / f_ana_1au - 1.0) < 0.15
    print(f"  Super-Alfvenic radial scaling (100->430 Rs, r_on={ron_2au:.1f} Rs, virtual origin r0={r0_eff:.1f} Rs):")
    print(f"    Linearity of f_sh^-(p+2) vs r: R^2 = {R2_lin:.6f}")
    print(f"    f_min exponent (vs r-r0):   num={exp_f_v0:.4f} vs exact -1/(p+2)={ex_f:.4f}")
    print(f"    F_plat exponent (vs r-ron): num={exp_F_ron:.4f} vs exact -(p+1)/(p+2)={ex_F:.4f} => [f*P_B]_1/f ~ r^{(-3.0 + exp_F_ron):.3f} (exact r^{(-3.0 + ex_F):.3f})")
    print(f"    1 au shock frequency: num={sn_2au[215.0]['f_sh']:.4f} mHz vs closed-form asymptotic={f_ana_1au:.4f} mHz (2 au: {sn_2au[430.0]['f_sh']:.4f} mHz)")
    # Assert pure 1D PDI drives f_E and f_hi UPWARD (clean negative diagnosis)
    assert sn_2au[215.0]["f_E"] > 9.0 and sn_2au[215.0]["f_hi"] > 100.0
    print(f"    Pure 1D PDI upper-end failure: f_hi(1au)={sn_2au[215.0]['f_hi']:.1f} mHz, f_E(1au)={sn_2au[215.0]['f_E']:.2f} mHz (drifts UP vs obs DOWN!)")

    # 2. Grid convergence & Davis+23 E10 radial steepening with continuous regularized non-WKB reflection
    print("\n  Grid convergence & Davis+23 E10 radial steepening (conservative non-WKB reflection + PDI):")
    ron_350, sn_350, _ = run_expanding_pde(Nu=350, nu_diff=0.04, with_refl=True, r_end_Rs=215.0)
    ron_550, sn_550, _ = run_expanding_pde(Nu=550, nu_diff=0.02, with_refl=True, r_end_Rs=215.0)
    assert abs(ron_550 - ron_350) / ron_550 < 0.03
    assert abs(sn_550[215.0]["f_sh"] - sn_350[215.0]["f_sh"]) / sn_550[215.0]["f_sh"] < 0.05
    assert abs(sn_550[215.0]["F_pl"] - sn_350[215.0]["F_pl"]) / sn_550[215.0]["F_pl"] < 0.03
    print(f"    Nu=350, nu=0.04: r_on={ron_350:.2f} Rs | aD23(17.4,27.4,45.7)=({sn_350[17.4]['a_D23']:+.3f},{sn_350[27.4]['a_D23']:+.3f},{sn_350[45.7]['a_D23']:+.3f}) | 1au f_sh={sn_350[215.0]['f_sh']:.4f} mHz")
    print(f"    Nu=550, nu=0.02: r_on={ron_550:.2f} Rs | aD23(17.4,27.4,45.7)=({sn_550[17.4]['a_D23']:+.3f},{sn_550[27.4]['a_D23']:+.3f},{sn_550[45.7]['a_D23']:+.3f}) | 1au f_sh={sn_550[215.0]['f_sh']:.4f} mHz")
    assert -0.78 < sn_550[17.4]["a_D23"] < -0.60 and -1.06 < sn_550[45.7]["a_D23"] < -0.94

    # 3. Exact two-scale bandwidth-preservation exponent (Huang+25 Sec. 4.1 paradox)
    a_pdi_69 = 3.0 + (-0.69 + 1.0) / (-0.69 + 2.0)
    b_H25 = 3.76
    w_exp_53 = 1.0 / (-0.69 + 2.0) - (b_H25 - a_pdi_69) / (5.0 / 3.0 - 1.0)
    w_exp_H25 = 1.0 / (-0.69 + 2.0) - (b_H25 - 3.12) / (5.0 / 3.0 - 1.0)
    assert abs(w_exp_53) < 0.05
    print(f"\n  Two-scale 1/f bandwidth exponent (f_b/f_min ~ r^delta):")
    print(f"    Using PDI a={a_pdi_69:.3f} (p=-0.69), Huang+25 b={b_H25}, alpha=5/3: delta = {w_exp_53:+.4f} (virtually constant width!)")
    print(f"    Using Huang+25 obs a=3.12, b=3.76, alpha=5/3:                     delta = {w_exp_H25:+.4f}")

    # 4. Isotropic Tu (1988) forward-cascade ablation at 1 au (proving scale/anisotropy separation is required!)
    _, sn_tu_no_pdi, _ = run_expanding_pde(Nu=350, with_refl=True, C_turb=1.0, enable_pdi=False, r_end_Rs=215.0, targets=[215.0])
    _, sn_tu_pdi, _ = run_expanding_pde(Nu=350, with_refl=True, C_turb=1.0, enable_pdi=True, r_end_Rs=215.0, targets=[215.0])
    # Measure slope variation across [0.2, 5.0] mHz: pure PDI is flat (std < 0.02); isotropic Tu smears monotonically (range > 0.25)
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

    # 5. Fast vs Slow solar-wind 1 au lower-frequency floor (separating dynamic vs solar-origin 1/f!)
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
        # Assert ALL streams remain strictly above slow-wind solar-origin 1/f floor (~1e-5 Hz)!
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
    print("\n" + "=" * 72)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 72)
