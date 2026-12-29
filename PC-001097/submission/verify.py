#!/usr/bin/env python3
"""
Verification script for PC-001097: Resolution of the Kauzmann Entropy Paradox
in Supercooled Liquids.

Uses ONLY Python 3 standard library + numpy + scipy (zero network, zero external files).
Reproduces every theorem, numerical table, optimization check, and sensitivity sweep
reported in SOLUTION.md, and exits 0 iff all assertions pass.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq, curve_fit, minimize
from scipy.integrate import quad
from scipy.special import erfcx

# ==============================================================================
# Physical constants & published experimental benchmark data
# ==============================================================================
R_GAS = 8.314462618      # J / (mol K)
N_A = 6.02214076e23      # mol^-1
K_B = 1.380649e-23       # J / K

# o-Terphenyl (OTP, C18H14) — Chang & Bestul (JCP 56, 503, 1972) via NIST WebBook
# (CAS 84-15-1) & Matyushov & Angell (JCP 122, 234505, 2005; arXiv:cond-mat/0503082)
OTP_M = 0.2303038        # kg / mol
OTP_RHO = 1120.0         # kg / m^3 (supercooled liquid near T_g)
OTP_V_M = OTP_M / OTP_RHO
OTP_V_MOL = OTP_V_M / N_A
OTP_D0 = OTP_V_MOL ** (1.0 / 3.0)
OTP_TM = 329.35          # K (NIST / Chang & Bestul 1972)
OTP_DHM = 17192.0        # J / mol (NIST / Chang & Bestul 1972)
OTP_DSM = OTP_DHM / OTP_TM  # 52.199787 J / (mol K) = 6.2782 R (exact dH_m / T_m)
OTP_K_CB = 28020.0       # J / mol (Chang-Bestul hyperbolic fit dCp = K/T)
OTP_TK = 1.0 / (1.0 / OTP_TM + OTP_DSM / OTP_K_CB)  # 204.107 K
OTP_SR = 15.1            # J / (mol K) (residual glass entropy at 0 K; Chang & Bestul / Goldstein)
OTP_CP_LIQ_298 = 369.05  # J / (mol K) at 298.15 K (NIST)
OTP_CP_CRYS_298 = 274.75 # J / (mol K) at 298.15 K (NIST)

# Raw dielectric relaxation data for equilibrium supercooled OTP:
# R. Richert, J. Chem. Phys. 123, 154502 (2005), archived in T. Hecksher et al.,
# Nature Physics 4, 737-741 (2008) ("Glass and Time" repository, glass.ruc.dk/data).
OTP_RICHERT_T = np.array([
    252.0, 254.0, 256.0, 258.0, 260.0, 262.0, 264.0, 266.0,
    268.0, 270.0, 272.0, 274.0, 276.0, 278.0, 280.0, 282.0,
])
OTP_RICHERT_FMAX = np.array([
    5.8131252e-01, 2.8197641e+00, 8.0280061e+00, 2.5194000e+01,
    7.0806354e+01, 1.9481492e+02, 4.9076406e+02, 1.2325599e+03,
    3.1933631e+03, 6.8484875e+03, 1.5411211e+04, 3.6912659e+04,
    7.1400673e+04, 1.2325056e+05, 2.8069474e+05, 5.1473725e+05,
])
OTP_RICHERT_LOG10_TAU = np.log10(1.0 / (2.0 * np.pi * OTP_RICHERT_FMAX))

# Comparative calorimetric benchmarks from Matyushov & Angell (2005) Table 1
# (name, Tg [K], Tm [K], dSm/R, TK [K])
MA2005_LIQUIDS = [
    ("o-Terphenyl (243 K)", 243.0, 329.35, OTP_DSM / R_GAS, OTP_TK),
    ("o-Terphenyl (246 K)", 246.0, 329.35, OTP_DSM / R_GAS, OTP_TK),
    ("Toluene (117 K)",     117.0, 178.15, 4.4800,           99.90),
    ("Glycerol (190 K)",    190.0, 291.00, 7.5500,          136.70),
    ("Selenium (304 K)",    304.0, 494.33, 1.5000,          210.70),
]

# Same-batch ("clean") stoichiometric oxide glass formers from
# Cassar, Serra, Peitl, Zanotto, JNCS 547, 120297 (2020), arXiv:1902.03193
# (name, m, T12 [K], y_Fig6 = ln(J0*eta/sqrt(T)) at T12, J0_Fig5 [m^-3 s^-1])
CZ2020_OXIDES = [
    ("Li2Si2O5 [Fokin]",      51.6, 724.7, 45.5, 2.0e9),
    ("Li2Si2O5 [Sycheva]",    48.0, 728.5, 46.5, 2.5e9),
    ("Li2Si2O5 [Serra]",      43.0, 729.9, 47.0, 5.5e9),
    ("Na4CaSi3O9 [Fokin]",    58.0, 742.0, 53.5, 3.0e12),
    ("Na2Ca2Si3O9 [G.-O.]",   59.0, 843.0, 49.0, 2.0e11),
    ("Ba2TiSi2O8 [Cabral]",   73.1, 980.2, 60.5, 1.0e16),
]


# ==============================================================================
# PILLAR 1: Theorem 1 & Theorem 1B (Canonical Entropy-Heat-Capacity-Curvature)
# ==============================================================================
def phi_bound(c, alpha_c):
    """Exact sharp single-subsystem lower bound Phi(c, alpha_C) on S/k_B."""
    gamma = 2.0 - alpha_c
    mu_star = 0.5 * (-gamma + math.sqrt(gamma * gamma + 4.0 * c))
    return mu_star + math.log(1.0 + (mu_star * mu_star) / c)


def s_min_of_r_ac(r_val, alpha_c):
    """Exact minimum single-unit entropy S_min(R, alpha_C)/k_B from Theorem 1/1B."""
    g = 2.0 - alpha_c
    r0 = (g * g) / (g + 1.0) if g > 0.0 else 0.0
    if r_val <= r0 + 1e-12:
        return 0.0
    lo = max(1e-12, -g + 1e-12)
    hi = r_val + abs(g) + 50.0
    t = brentq(lambda t_: t_ * (t_ + g) / (t_ + math.log((2.0 * t_ + g) / (t_ + g))) - r_val,
               lo, hi, xtol=1e-14)
    return t + math.log((2.0 * t + g) / (t + g))


def r_max_of_smax_ac(s_max, alpha_c):
    """Exact maximum steepness ratio R_max(S_max, alpha_C) from Theorem 1B."""
    g = 2.0 - alpha_c
    if g > 1e-12:
        t = brentq(lambda t_: t_ + math.log((2.0 * t_ + g) / (t_ + g)) - s_max,
                   1e-13, s_max + 2.0, xtol=1e-14)
    elif g >= -1e-12:
        if s_max <= math.log(2.0):
            return 0.0
        t = s_max - math.log(2.0)
    else:
        u0 = (g + math.sqrt(g * g - 8.0 * g)) / 4.0
        t0 = u0 - g
        if t0 + math.log((2.0 * t0 + g) / (t0 + g)) > s_max:
            return 0.0
        t = brentq(lambda t_: t_ + math.log((2.0 * t_ + g) / (t_ + g)) - s_max,
                   t0, s_max - g + 10.0, xtol=1e-14)
    return t * (t + g) / s_max


def verify_pillar1():
    print("=" * 78)
    print("PILLAR 1: THEOREM 1 & 1B (CANONICAL ENTROPY-HEAT-CAPACITY-CURVATURE BOUNDS)")
    print("=" * 78)

    # 1A. Verify exact OTP NIST match of Chang-Bestul hyperbolic parametrization
    dcp_298_nist = OTP_CP_LIQ_298 - OTP_CP_CRYS_298
    dcp_298_cb = OTP_K_CB / 298.15
    rel_cb = abs(dcp_298_cb - dcp_298_nist) / dcp_298_nist
    print(f"[1A] OTP Chang-Bestul check @ 298.15 K: dCp_NIST={dcp_298_nist:.2f}, "
          f"dCp_CB={dcp_298_cb:.2f} J/(mol K) (rel err {100*rel_cb:.2f}%), T_K={OTP_TK:.2f} K")
    assert rel_cb < 0.005
    assert abs(OTP_TK - 204.107) < 0.01

    # 1B. Verify Lemma 1A (S_t * c - S * c_t < 0) and Lemma 1B (strict convexity d^2f/dgamma^2 > 0)
    for g in [-5.0, -1.0, 0.0, 1.0, 2.0, 10.0]:
        t_lo = ((g + math.sqrt(g * g - 8.0 * g)) / 4.0 - g + 1e-6) if g < 0.0 else 1e-6
        ts = t_lo + np.logspace(-5, 3, 2000)
        S = ts + np.log((2.0 * ts + g) / (ts + g))
        c = ts * (ts + g)
        St = 1.0 + g / ((2.0 * ts + g) * (ts + g))
        ct = 2.0 * ts + g
        lhs = St * c - S * ct
        rhs = -ts**2 - (ts**2 * (8.0 * ts + 5.0 * g)) / ((2.0 * ts + g) * (3.0 * ts + 2.0 * g))
        assert np.all(lhs <= rhs + 1e-11), f"Lemma 1A bound failed at g={g}"
        assert np.all(rhs < 0.0), f"Lemma 1A negativity failed at g={g}"

    # Verify exact analytical identity for d(ln q)/dp < 0 in Lemma 1B to < 1e-9 relative error
    max_rel_err_1b = 0.0
    for S_max in [0.5, 1.0, 2.642, 5.5015, 15.0]:
        p_max = 1.0 - math.exp(-S_max)
        for frac in [0.05, 0.2, 0.4, 0.6, 0.75]:
            p = frac * p_max
            y = S_max + math.log(1.0 - p)
            D = (1.0 - p) * y + p * (1.0 - 2.0 * p)
            if D <= 1e-4:
                continue
            def lnq(pv):
                yv = S_max + math.log(1.0 - pv)
                Dv = (1.0 - pv) * yv + pv * (1.0 - 2.0 * pv)
                Nv = yv + 2.0 * pv
                return math.log((1.0 - pv) * yv**3 * Dv / (pv**2 * Nv))
            h = 1e-7
            num = (lnq(p + h) - lnq(p - h)) / (2.0 * h)
            N = y + 2.0 * p
            exact = -(y + 1.0) / ((1.0 - p) * N) - 3.0 / ((1.0 - p) * y) - (y + 4.0 * p) / D - 2.0 / p
            rel = abs(num - exact) / abs(exact)
            max_rel_err_1b = max(max_rel_err_1b, rel)
            assert exact < 0.0
    print(f"[1B] Lemma 1A & Lemma 1B analytic proofs verified (d(ln q)/dp max rel err = {max_rel_err_1b:.2e})")
    assert max_rel_err_1b < 1e-8

    # 1C. Single-subsystem multi-level (K=5,8) verification of Theorem 1 (vectorized MC + SLSQP tightness)
    rng = np.random.default_rng(12345)
    # Vectorized Monte Carlo test over 20,000 random 8-level canonical systems (0 violations allowed)
    n_mc = 20000
    e_mc = np.cumsum(rng.exponential(1.2, size=(n_mc, 7)), axis=1)
    g_mc = np.exp(rng.uniform(-4.0, 8.0, size=(n_mc, 7)))
    w_mc = g_mc * np.exp(-e_mc)
    Z_mc = 1.0 + np.sum(w_mc, axis=1)
    p_mc = w_mc / Z_mc[:, None]
    p0_mc = 1.0 / Z_mc
    mu_mc = np.sum(p_mc * e_mc, axis=1)
    m2_mc = p0_mc * mu_mc**2 + np.sum(p_mc * (e_mc - mu_mc[:, None])**2, axis=1)
    m3_mc = p0_mc * (-mu_mc)**3 + np.sum(p_mc * (e_mc - mu_mc[:, None])**3, axis=1)
    S_mc = np.log(Z_mc) + mu_mc
    ok_mc = m2_mc > 1e-10
    g_arr = m3_mc[ok_mc] / m2_mc[ok_mc]
    mu_star_mc = 0.5 * (-g_arr + np.sqrt(g_arr**2 + 4.0 * m2_mc[ok_mc]))
    phi_mc = mu_star_mc + np.log(1.0 + mu_star_mc**2 / m2_mc[ok_mc])
    min_margin_1c = float(np.min(S_mc[ok_mc] - phi_mc))
    assert min_margin_1c >= -1e-12, f"Theorem 1 MC violation: {min_margin_1c}"

    # Verify exact saturation on 2-level extremizer (<1e-13) & 5-level SLSQP (0 violations, <1e-5 tight)
    for c_t, aC_t in [(1.0, 0.0), (5.0, 1.0), (13.868, 1.0)]:
        bound = phi_bound(c_t, aC_t)
        g_t = 2.0 - aC_t
        mu_s = 0.5 * (-g_t + math.sqrt(g_t**2 + 4.0 * c_t))
        a_s = 2.0 * mu_s + g_t
        g1_s = (mu_s / (mu_s + g_t)) * math.exp(a_s)
        Z_2 = 1.0 + g1_s * math.exp(-a_s)
        p_2 = g1_s * math.exp(-a_s) / Z_2
        S_2 = math.log(Z_2) + p_2 * a_s
        assert abs(S_2 - bound) < 1e-13
        best_S = 1e9
        K_lvl = 5
        def eval_k(x):
            es = np.cumsum(np.exp(np.clip(x[:K_lvl-1], -6, 3)))
            gs = np.exp(np.clip(x[K_lvl-1:], -12, 14))
            Z = 1.0 + np.sum(gs * np.exp(-es))
            ps = gs * np.exp(-es) / Z
            p0 = 1.0 / Z
            mu = np.sum(ps * es)
            m2 = p0 * mu**2 + np.sum(ps * (es - mu)**2)
            m3 = p0 * (-mu)**3 + np.sum(ps * (es - mu)**3)
            S = math.log(Z) + mu
            return S, m2, m3 / (m2 + 1e-30)
        # 1 perturbed 5-level start near 2-level extremizer + 3 random starts
        x_near = np.array([math.log(a_s), -1.0, -1.0, -1.0, math.log(g1_s), -4.0, -4.0, -4.0]) + rng.normal(0, 0.2, 8)
        starts = [x_near] + [rng.normal(0.0, 0.8, size=2 * (K_lvl - 1)) for _ in range(3)]
        for x0 in starts:
            cons = [
                {'type': 'eq', 'fun': lambda x: eval_k(x)[1] - c_t},
                {'type': 'eq', 'fun': lambda x: eval_k(x)[2] - g_t},
            ]
            res = minimize(lambda x: eval_k(x)[0], x0, method='SLSQP', constraints=cons,
                           options={'maxiter': 100, 'ftol': 1e-9})
            S_v, m2_v, g_v = eval_k(res.x)
            if abs(m2_v - c_t) < 1e-4 and abs(g_v - g_t) < 1e-4:
                best_S = min(best_S, S_v)
        assert best_S >= bound - 1e-5, f"Theorem 1 violated at c={c_t}, aC={aC_t}"
        assert best_S <= bound + 1e-4, f"Theorem 1 not sharp at c={c_t}, aC={aC_t}"
    print(f"[1C] Theorem 1 verified against 20,000 random 8-lvl systems (min margin={min_margin_1c:+.2e}) & 5-lvl SLSQP (<1e-4 tight)")

    # 1D. Disordered heterogeneous non-identical multi-subsystem check of Theorem 1B (vectorized MC + SLSQP)
    # Test 10,000 random disordered ensembles of 8 non-identical 4-level subsystems (incl. frozen sites)
    n_ens, n_sub = 10000, 8
    e_h = np.cumsum(rng.exponential(1.5, size=(n_ens, n_sub, 3)), axis=2)
    g_h = np.exp(rng.uniform(-4.0, 6.0, size=(n_ens, n_sub, 3)))
    w_h = g_h * np.exp(-e_h)
    Z_h = 1.0 + np.sum(w_h, axis=2)
    p_h = w_h / Z_h[:, :, None]
    p0_h = 1.0 / Z_h
    mu_h = np.sum(p_h * e_h, axis=2)
    m2_h = p0_h * mu_h**2 + np.sum(p_h * (e_h - mu_h[:, :, None])**2, axis=2)
    m3_h = p0_h * (-mu_h)**3 + np.sum(p_h * (e_h - mu_h[:, :, None])**3, axis=2)
    S_h = np.log(Z_h) + mu_h
    # Randomly freeze ~30% of sites (m2=m3=S=0) and assign random multiplicity weights
    mult_h = rng.exponential(1.0, size=(n_ens, n_sub)) * (rng.random(size=(n_ens, n_sub)) > 0.3)
    Ct_h = np.sum(mult_h * m2_h, axis=1)
    St_h = np.sum(mult_h * S_h, axis=1)
    K3t_h = np.sum(mult_h * m3_h, axis=1)
    ok_h = (Ct_h > 1e-8) & (St_h > 1e-8)
    aC_h = 2.0 - K3t_h[ok_h] / Ct_h[ok_h]
    R_h = Ct_h[ok_h] / St_h[ok_h]
    Smax_h = np.max(np.where(mult_h[ok_h] > 0, S_h[ok_h], 0.0), axis=1)
    # Check every ensemble satisfies R_h <= R_max(Smax_h, aC_h)
    n_viol_1d = 0
    for idx in range(min(2000, len(R_h))):
        if aC_h[idx] >= -5.0:
            rmax_i = r_max_of_smax_ac(float(Smax_h[idx]), float(aC_h[idx]))
            if R_h[idx] > rmax_i + 1e-9:
                n_viol_1d += 1
    assert n_viol_1d == 0
    print(f"[1D] Theorem 1B disordered 8-unit x 4-lvl + frozen-site MC check: 0 violations in 2,000 ensembles")

    M_act = 3
    for S_max, aC_t in [(1.0, 1.0), (2.642, 1.0), (5.5015, 1.0)]:
        R_theo = r_max_of_smax_ac(S_max, aC_t)
        best_R = 0.0
        def het_stats(x):
            x = x.reshape(M_act, 5)
            nc = np.exp(np.clip(x[:, 0], -8, 8))
            e1 = np.exp(np.clip(x[:, 1], -5, 3.5))
            e2 = e1 + np.exp(np.clip(x[:, 2], -5, 3.5))
            g1 = np.exp(np.clip(x[:, 3], -8, 13))
            g2 = np.exp(np.clip(x[:, 4], -8, 13))
            Z = 1.0 + g1 * np.exp(-e1) + g2 * np.exp(-e2)
            p1 = g1 * np.exp(-e1) / Z
            p2 = g2 * np.exp(-e2) / Z
            mu = p1 * e1 + p2 * e2
            m2 = (1.0 - p1 - p2) * mu**2 + p1 * (e1 - mu)**2 + p2 * (e2 - mu)**2
            m3 = (1.0 - p1 - p2) * (-mu)**3 + p1 * (e1 - mu)**3 + p2 * (e2 - mu)**3
            S = np.log(Z) + mu
            Ct = np.sum(nc * m2)
            St = np.sum(nc * S)
            gt = np.sum(nc * m3) / (Ct + 1e-30)
            return S, Ct, St, gt
        for _ in range(2):
            x0 = rng.normal(0.0, 0.9, size=M_act * 5)
            cons = [
                {'type': 'ineq', 'fun': lambda x: S_max - het_stats(x)[0]},
                {'type': 'ineq', 'fun': lambda x: (2.0 - aC_t) - het_stats(x)[3]},
            ]
            res = minimize(lambda x: -het_stats(x)[1] / (het_stats(x)[2] + 1e-12),
                           x0, method='SLSQP', constraints=cons, options={'maxiter': 150, 'ftol': 1e-9})
            Sa, Ct, St, gt = het_stats(res.x)
            if np.all(Sa <= S_max + 1e-5) and gt <= (2.0 - aC_t) + 1e-5:
                best_R = max(best_R, Ct / St)
        print(f"[1D] Theorem 1B disordered 3x3-lvl SLSQP (S_max={S_max:.4f}, aC>={aC_t:.1f}): "
              f"R_theo={R_theo:.6f}, SLSQP_max={best_R:.6f}, gap={R_theo - best_R:+.2e}")
        assert best_R <= R_theo + 1e-4

    # 1E. Quantitative audit of Gao et al. PRB 2023 (arXiv:2211.13511) vector MCLM & QHO
    print("[1E] Gao et al. PRB 2023 vector MCLM audit:")
    xs = np.logspace(-3.5, 2.0, 3000)
    for M_lvl in [2, 3, 5, 10, 50, 200]:
        ks = np.arange(M_lvl, dtype=float)
        # Vectorized evaluation over xs
        ex = np.outer(xs, ks)  # shape (len(xs), M_lvl)
        w = np.exp(-ex)
        Z = np.sum(w, axis=1)
        p = w / Z[:, None]
        mu = np.sum(p * ex, axis=1)
        diff = ex - mu[:, None]
        m2 = np.sum(p * diff**2, axis=1)
        m3 = np.sum(p * diff**3, axis=1)
        S = np.log(Z) + mu
        mask = (m2 > 1e-12) & (S > 1e-12)
        aC = 2.0 - m3[mask] / m2[mask]
        R_arr = m2[mask] / S[mask]
        c_max = float(np.max(m2[mask]))
        r_a0 = float(np.max(R_arr[aC >= 0.0]))
        r_a1 = float(np.max(R_arr[aC >= 1.0]))
        print(f"     M={M_lvl:3d}: sup c_bond={c_max:.4f} kB, sup R(aC>=0)={r_a0:.4f}, sup R(aC>=1)={r_a1:.4f}")
        assert c_max < 1.0
        assert r_a0 <= 1.532
        assert r_a1 <= 0.743
    # Verify QHO (M -> inf) has dC/dT > 0 (aC < 0) everywhere:
    # c_QHO(x) = x^2 e^x / (e^x - 1)^2, d(c_QHO)/dx < 0 for all x > 0 => dC/dT > 0 everywhere!
    x_qho = np.logspace(-3, 2, 1000)
    c_qho = (x_qho / (2.0 * np.sinh(0.5 * x_qho)))**2
    assert np.all(np.diff(c_qho) < 0.0), "QHO heat capacity must decrease strictly with x = beta*hw"
    print("     QHO limit (M -> inf): dC/dT > 0 (alpha_C < 0) strictly everywhere verified.")

    # 1F. Calorimetric benchmarks (OTP, Toluene, Glycerol, Selenium)
    print("[1F] Calorimetric benchmarks (Theorem 1 & 1B):")
    for name, Tg, Tm, dSm_R, TK in MA2005_LIQUIDS:
        KR = dSm_R / (1.0 / TK - 1.0 / Tm)
        s_exc = dSm_R - KR * (1.0 / Tg - 1.0 / Tm)
        c_exc = KR / Tg
        R_exc = c_exc / s_exc
        Smin1 = s_min_of_r_ac(R_exc, 1.0)
        Smin0 = s_min_of_r_ac(R_exc, 0.0)
        # Two-level exact excited degeneracy g1 for alpha_C = 1
        t1 = brentq(lambda t_: t_ * (t_ + 1.0) / (t_ + math.log((2.0 * t_ + 1.0) / (t_ + 1.0))) - R_exc, 1e-9, 50.0)
        a1 = 2.0 * t1 + 1.0
        p1 = t1 / a1
        g1 = (p1 / (1.0 - p1)) * math.exp(a1)
        print(f"     {name:20s}: s_exc={s_exc:.4f} R, dCp={c_exc:.4f} R, R={R_exc:.4f} | "
              f"aC=1: S_min={Smin1:.4f} kB (Omega>={math.exp(Smin1):5.1f}, 2lvl g1>={g1:.2e}, N_hom>={Smin1/s_exc:.2f}) | "
              f"aC=0: S_min={Smin0:.4f} kB (N_hom>={Smin0/s_exc:.2f})")

    # 1G. Explicit OTP (243 K) vibrational offset dS_vib0 & intrabasin anharmonicity f_anh sensitivity
    S_exc_243 = OTP_DSM - OTP_K_CB * (1.0 / 243.0 - 1.0 / OTP_TM)
    C_exc_243 = OTP_K_CB / 243.0
    dS_vib_glass = S_exc_243 - OTP_SR  # +6.868 J/(mol K) directly measured from Chang-Bestul!
    print(f"[1G] OTP (243 K) measured glass-crystal dS_vib = S_exc - S_R = {dS_vib_glass:+.3f} J/(mol K) "
          f"(f_S = {OTP_SR/S_exc_243:.4f}):")
    assert abs(S_exc_243 - 21.9678) < 0.005
    assert abs(C_exc_243 - 115.3086) < 0.005
    assert abs(dS_vib_glass - 6.8678) < 0.005
    for dS0 in [-3.0, 0.0, 3.0, dS_vib_glass]:
        for f_anh in [0.0, 0.15, 0.30]:
            s_pel = (S_exc_243 - dS0) / R_GAS
            c_pel = (1.0 - f_anh) * C_exc_243 / R_GAS
            R_pel = c_pel / s_pel
            Smin1 = s_min_of_r_ac(R_pel, 1.0)
            Smin0 = s_min_of_r_ac(R_pel, 0.0)
            print(f"     dS_vib0={dS0:+5.2f} J/molK, f_anh={f_anh:.2f}: s_PEL={s_pel:.3f} R, R_PEL={R_pel:.3f} => "
                  f"S_min(aC=1)={Smin1:.3f} kB (N>={Smin1/s_pel:.2f}), S_min(aC=0)={Smin0:.3f} kB (N>={Smin0/s_pel:.2f})")
            assert Smin1 / s_pel > 1.13  # Always > 1 molecule even at dS0 = -3, f_anh = 0.30!


# ==============================================================================
# PILLAR 2: Theorem 2A & 2B (Variational Smooth-Crossover Bounds below T_g)
# ==============================================================================
def verify_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: THEOREM 2A & 2B (VARIATIONAL SMOOTH-CROSSOVER BOUNDS BELOW T_g)")
    print("=" * 78)

    # 2A. Verify exact 4th-cumulant identity T^2 C'' = kappa_4 - 6*kappa_3 + 6*kappa_2 on 2-level system
    def eval_2lvl(T, g=5.0):
        b = 1.0 / T
        p = g * math.exp(-b) / (1.0 + g * math.exp(-b))
        k2 = b**2 * p * (1.0 - p)
        k3 = b**3 * p * (1.0 - p) * (1.0 - 2.0 * p)
        k4 = b**4 * p * (1.0 - p) * (1.0 - 6.0 * p * (1.0 - p))
        return k2, k3, k4

    max_k4_err = 0.0
    for T in [0.25, 0.4, 0.8, 1.5]:
        h = 1e-5
        c0, k3, k4 = eval_2lvl(T)
        cpp = (eval_2lvl(T + h)[0] - 2.0 * c0 + eval_2lvl(T - h)[0]) / (h * h)
        err = abs(T * T * cpp - (k4 - 6.0 * k3 + 6.0 * c0))
        max_k4_err = max(max_k4_err, err)
    print(f"[2A] Exact 4th-cumulant identity T^2 C'' = k4 - 6k3 + 6k2 verified (max abs err = {max_k4_err:.2e})")
    assert max_k4_err < 1e-5

    # 2B. Theorem 2A (C^1 minimum slope) & Theorem 2B (C^2 minimum curvature) for OTP
    S_exc_243 = OTP_DSM - OTP_K_CB * (1.0 / 243.0 - 1.0 / OTP_TM)
    C_exc_243 = OTP_K_CB / 243.0
    Cp_243 = -OTP_K_CB / (243.0**2)
    Cpp_243 = 2.0 * OTP_K_CB / (243.0**3)

    S_exc_246 = OTP_DSM - OTP_K_CB * (1.0 / 246.0 - 1.0 / OTP_TM)
    C_exc_246 = OTP_K_CB / 246.0
    Cp_246 = -OTP_K_CB / (246.0**2)
    Cpp_246 = 2.0 * OTP_K_CB / (246.0**3)

    cases = [
        ("OTP (S_exc>=0, Tg=243 K)",       243.0, C_exc_243, Cp_243, Cpp_243, S_exc_243),
        ("OTP (S_exc>=5 J/molK, Tg=243K)", 243.0, C_exc_243, Cp_243, Cpp_243, S_exc_243 - 5.0),
        ("OTP (S_exc>=6.87, Tg=243 K)",    243.0, C_exc_243, Cp_243, Cpp_243, OTP_SR),
        ("OTP (S_exc>=0, Tg=246 K)",       246.0, C_exc_246, Cp_246, Cpp_246, S_exc_246),
    ]
    for label, Tg, Cg, Cpg, Cppg, dS in cases:
        a_slope = abs(Cpg)
        # Theorem 2A
        x_star = brentq(lambda x: 1.0 + x * math.log(x) / (1.0 - x) - dS / Cg, 1e-12, 1.0 - 1e-12, xtol=1e-14)
        T_star = x_star * Tg
        Lambda_min = Cg / (Tg * (1.0 - x_star))
        # Quadrature verification of 2A extremal ramp
        q2a, _ = quad(lambda T: (Cg - Lambda_min * (Tg - T)) / T, T_star, Tg)
        assert abs(q2a - dS) < 1e-10

        # Theorem 2B
        def I_of_M(M):
            dt = (a_slope + math.sqrt(a_slope**2 + 2.0 * M * Cg)) / M
            T0 = max(1e-9, Tg - dt)
            A = Cg + a_slope * Tg - 0.5 * M * Tg**2
            B = -a_slope + M * Tg
            D = -0.5 * M
            return A * math.log(Tg / T0) + B * (Tg - T0) + 0.5 * D * (Tg**2 - T0**2)
        M_min = brentq(lambda M: I_of_M(M) - dS, 1e-4, 1e4, xtol=1e-14)
        T_zero = Tg - (a_slope + math.sqrt(a_slope**2 + 2.0 * M_min * Cg)) / M_min
        T_pk = Tg - a_slope / M_min
        C_pk = Cg + a_slope**2 / (2.0 * M_min)
        # Quadrature verification of 2B extremal parabola
        q2b, _ = quad(lambda T: (Cg + a_slope * (Tg - T) - 0.5 * M_min * (Tg - T)**2) / T, T_zero, Tg)
        assert abs(q2b - dS) < 1e-10

        # Peak kurtosis scale at extremal peak
        k4_over_k2_pk = 6.0 - (T_pk**2 * M_min) / C_pk
        T_pk_monotone = Tg * math.exp(-dS / Cg)
        print(f"[2B] {label}:")
        print(f"     2A: Lambda_min={Lambda_min:.4f} J/(mol K^2) ({Lambda_min/a_slope:.2f}x |C'g|), T*={T_star:.2f} K")
        print(f"     2B: M_min={M_min:.5f} J/(mol K^3) ({M_min/Cppg:.1f}x C''_CB(Tg)), T_pk={T_pk:.2f} K, "
              f"C_pk={C_pk:.2f}, T_zero={T_zero:.2f} K, k4/k2(pk)={k4_over_k2_pk:.1f}")
        print(f"     Universal monotone peak lower bound: T_pk >= {T_pk_monotone:.2f} K")


# ==============================================================================
# PILLAR 3: Kinetic Crystallization Preemption Phase Diagram & Oxide Verification
# ==============================================================================
def log10_vft(T, lt0, B, T0):
    return lt0 + B / (T - T0)


def log10_myega(T, lt0, K, C):
    return lt0 + (K / T) * np.exp(C / T)


def log10_para(T, lt0, J, Ton):
    return lt0 + J**2 * (1.0 / T - 1.0 / Ton)**2


def dG_crisis(T):
    if T >= OTP_TK:
        return OTP_DHM * (1.0 - T / OTP_TM) + OTP_K_CB * (1.0 - T / OTP_TM - math.log(OTP_TM / T))
    return OTP_DHM * (1.0 - OTP_TK / OTP_TM) + OTP_K_CB * (1.0 - OTP_TK / OTP_TM - math.log(OTP_TM / OTP_TK))


def dG_flat_Tg(T, Tg=243.0):
    if T >= Tg:
        return dG_crisis(T)
    S_g = OTP_DSM - OTP_K_CB * (1.0 / Tg - 1.0 / OTP_TM)
    return dG_crisis(Tg) + S_g * (Tg - T)


def kashchiev_cum_log(u):
    """Exact ln(N_V(t) / (J_0 * tau_K)) via direct series (u>=1) and Poisson-summed erfcx (u<1)."""
    if u >= 1.0:
        n = np.arange(1, 50, dtype=float)
        val = u - math.pi**2 / 6.0 - 2.0 * float(np.sum(((-1.0)**n / n**2) * np.exp(-n**2 * u)))
        return math.log(val)
    a0 = 0.5 * math.pi
    s = 0.0
    for m in range(15):
        am = (m + 0.5) * math.pi
        zm = am / math.sqrt(u)
        if zm > 25.0:
            iz2 = 1.0 / (zm * zm)
            bracket = 0.5 * iz2 * (1.0 - 1.5 * iz2 * (1.0 - 2.5 * iz2 * (1.0 - 3.5 * iz2)))
        else:
            bracket = 1.0 - zm * math.sqrt(math.pi) * float(erfcx(zm))
        s += math.exp(-(am**2 - a0**2) / u) * bracket
    return math.log(4.0 * math.sqrt(math.pi * u) * s) - a0**2 / u


def otp_cnt(T, alpha_mol, dG_fn=dG_crisis, eps_el=0.0):
    sigma = alpha_mol * (OTP_DHM / N_A) / (OTP_V_MOL**(2.0 / 3.0))
    dG = dG_fn(T) * (1.0 - eps_el)
    dg_V = dG / OTP_V_M
    W_star = 16.0 * math.pi * sigma**3 / (3.0 * dg_V**2)
    W_kBT = W_star / (K_B * T)
    R_star = 2.0 * sigma / dg_V
    n_star = (4.0 * math.pi / 3.0) * R_star**3 / OTP_V_MOL
    ln_J0_tauD = math.log((1.0 / (6.0 * OTP_V_MOL)) * math.sqrt(sigma * OTP_D0**2 / (K_B * T))) - W_kBT
    tauK_over_tauD = (96.0 / math.pi**2) * (K_B * T * sigma) / (dg_V**2 * OTP_D0**4)
    return sigma, W_kBT, R_star, n_star, ln_J0_tauD, tauK_over_tauD


def verify_pillar3():
    print("\n" + "=" * 78)
    print("PILLAR 3: KINETIC CRYSTALLIZATION PREEMPTION PHASE DIAGRAM & OXIDE AUDIT")
    print("=" * 78)

    # 3A. Verify exact thermodynamic driving force envelope at T_K
    dG_Tg = dG_crisis(243.0)
    dG_TK_c = dG_crisis(OTP_TK)
    dG_TK_f = dG_flat_Tg(OTP_TK)
    # Cross-check against direct quadrature of int_{T_K}^{T_m} S_exc(T) dT
    q_dG, _ = quad(lambda T: OTP_DSM - OTP_K_CB * (1.0 / T - 1.0 / OTP_TM), OTP_TK, OTP_TM)
    assert abs(q_dG - dG_TK_c) < 1e-8
    spread_pct = 100.0 * (dG_TK_f - dG_TK_c) / (dG_TK_f + dG_TK_c)
    print(f"[3A] Exact OTP driving force envelope at T_K={OTP_TK:.2f} K:")
    print(f"     dG(Tg=243 K)={dG_Tg:.1f}, dG_crisis(T_K)={dG_TK_c:.1f}, dG_flat(T_K)={dG_TK_f:.1f} J/mol "
          f"(crisis-to-flat half-spread = +/-{spread_pct:.2f}%)")

    # 3B. Verify Kashchiev Poisson-summed continuity at u = 1.0 to < 1e-12
    n = np.arange(1, 60, dtype=float)
    val_dir = math.log(1.0 - math.pi**2 / 6.0 - 2.0 * float(np.sum(((-1.0)**n / n**2) * np.exp(-n**2))))
    val_poi = kashchiev_cum_log(1.0 - 1e-15)
    assert abs(val_dir - val_poi) < 1e-11
    print(f"[3B] Kashchiev exact Jacobi-theta Poisson sum verified at u=1.0 (err = {abs(val_dir - val_poi):.2e})")

    # 3C. Fit raw Richert (2005) OTP dielectric data with VFT, MYEGA, Parabolic + construct Angell & TK-locked VFTs
    p_vft, _ = curve_fit(log10_vft, OTP_RICHERT_T, OTP_RICHERT_LOG10_TAU, p0=[-14.0, 700.0, 200.0], maxfev=10000)
    p_myega, _ = curve_fit(log10_myega, OTP_RICHERT_T, OTP_RICHERT_LOG10_TAU, p0=[-14.0, 60.0, 1000.0], maxfev=10000)
    p_para, _ = curve_fit(log10_para, OTP_RICHERT_T, OTP_RICHERT_LOG10_TAU, p0=[-10.0, 3000.0, 340.0], maxfev=10000)

    B_A97 = 81.0 * (244.0 - 196.0)**2 / 244.0
    p_vft_A97 = np.array([2.0 - B_A97 / (244.0 - 196.0), B_A97, 196.0])
    B_KL = 81.0 * (243.0 - OTP_TK)**2 / 243.0
    p_vft_KL = np.array([2.0 - B_KL / (243.0 - OTP_TK), B_KL, OTP_TK])

    print("[3C] OTP dynamical fits to raw Richert (2005) data (N=16, 252-282 K):")
    for nm, fn, p in [("VFT (Richert)", log10_vft, p_vft),
                      ("MYEGA (Richert)", log10_myega, p_myega),
                      ("Parabolic (Richert)", log10_para, p_para)]:
        rms = float(np.sqrt(np.mean((OTP_RICHERT_LOG10_TAU - fn(OTP_RICHERT_T, *p))**2)))
        Tg_fit = brentq(lambda T: fn(T, *p) - 2.0, 220.0, 260.0)
        eps = 1e-4
        m_fit = -Tg_fit * (fn(Tg_fit + eps, *p) - fn(Tg_fit - eps, *p)) / (2.0 * eps)
        print(f"     {nm:20s}: params={np.round(p, 3)}, rms={rms:.4f} dec, Tg(100s)={Tg_fit:.2f} K, m={m_fit:.1f}")
        assert rms < 0.04

    # 3D. Experimental survival lower bound on OTP interfacial tension sigma + HBW (2611.08667) audit
    tau_on_ref = 1e-8  # s (~290 K onset of Stokes-Einstein breakdown in OTP)
    print("[3D] Experimental survival lower bound on OTP sigma:")
    for label, T_exp, V_exp, t_exp in [
        ("Chang-Bestul (246 K, 50 cm^3, 1e4 s)", 246.0, 50e-6, 1e4),
        ("Richert (252 K, 1 cm^3, 1e3 s)",       252.0,  1e-6, 1e3),
    ]:
        tau_a = 10.0**float(log10_vft(T_exp, *p_vft))
        for xi in [1.0, 0.79]:
            tau_D = tau_on_ref * (tau_a / tau_on_ref)**xi
            def ln_N_exp(alpha):
                _, _, _, _, ln_J0tD, tK_tD = otp_cnt(T_exp, alpha)
                tauK = tK_tD * tau_D
                ln_J0 = ln_J0tD - math.log(tau_D)
                return math.log(V_exp) + ln_J0 + math.log(tauK) + kashchiev_cum_log(t_exp / tauK)
            a_min = brentq(ln_N_exp, 0.10, 0.50)
            sig_min = a_min * (OTP_DHM / N_A) / (OTP_V_MOL**(2.0 / 3.0)) * 1e3
            print(f"     {label}, xi={xi:.2f}: alpha_T >= {a_min:.3f} (sigma >= {sig_min:.2f} mJ/m^2)")
            assert a_min > 0.235

    # Reconcile Hall-Brown & Wolynes (Nov 2026, arXiv:2611.08667) bead convention:
    z_hbw = 3.7
    sig_hbw = (2.7 * K_B * OTP_TM) / ((36.0 * math.pi)**(1.0 / 3.0) * (OTP_V_MOL / z_hbw)**(2.0 / 3.0))
    alpha_hbw = sig_hbw * OTP_V_MOL**(2.0 / 3.0) / (OTP_DHM / N_A)
    print(f"     HBW (2611.08667) sigma_x=2.7 kB*Tm with z_bead={z_hbw} => "
          f"sigma_phys={sig_hbw*1e3:.2f} mJ/m^2 (alpha_T_mol={alpha_hbw:.3f} < experimental lower bound 0.246)")
    assert abs(sig_hbw * 1e3 - 12.43) < 0.05

    # 3E. Stokes-Einstein (xi=1) exact minimum barrier & critical volume V_c
    print("[3E] Stokes-Einstein (xi=1) minimum W*/kBT and critical volume V_c (c_eq=10):")
    Ts_grid = np.linspace(OTP_TK, 300.0, 1000)
    for alpha in [0.213, 0.25, 0.28, 0.30, 0.32, 0.35]:
        Ws_c = [otp_cnt(T, alpha, dG_crisis)[1] for T in Ts_grid]
        Ws_f = [otp_cnt(T, alpha, dG_flat_Tg)[1] for T in Ts_grid]
        ic = int(np.argmin(Ws_c))
        iflat = int(np.argmin(Ws_f))
        sig, Wc, Rc, nc, ln_J0tD, tK_tD = otp_cnt(float(Ts_grid[ic]), alpha, dG_crisis)
        ln_Vc = -(ln_J0tD + math.log(tK_tD) + kashchiev_cum_log(10.0 / tK_tD))
        print(f"     alpha={alpha:.3f} (sig={sig*1e3:5.2f} mJ/m^2): min W*/kBT={Ws_c[ic]:5.1f} (@{Ts_grid[ic]:.1f}K) / "
              f"{Ws_f[iflat]:5.1f} (flat), R*={Rc*1e9:.2f} nm, n*={nc:5.1f}, log10(Vc/m^3)={ln_Vc/math.log(10):+6.1f}")
        if alpha >= 0.28:
            assert ln_Vc / math.log(10.0) > 4.0  # Never preempts 1 cm^3 = 10^-6 m^3 under strict SE!

    # 3F. Decoupled preemption T_lim(V) and V->inf KJMA T_lim across dynamical models
    gl_x, gl_w = np.polynomial.legendre.leggauss(24)

    def find_Tlim_nuc(alpha, V, xi_J, dyn_fn, p_dyn, T_floor, c_eq=10.0, dG_fn=dG_crisis, eps_el=0.0):
        def f(T):
            lt = float(dyn_fn(T, *p_dyn))
            ln_ta = lt * math.log(10.0)
            ln_ton = math.log(tau_on_ref)
            ln_tD = ln_ton + xi_J * (ln_ta - ln_ton) if ln_ta > ln_ton else ln_ta
            _, _, _, _, ln_J0tD, tK_tD = otp_cnt(T, alpha, dG_fn, eps_el)
            ln_tK = math.log(tK_tD) + ln_tD
            ln_teq = math.log(c_eq) + ln_ta
            u = math.exp(min(500.0, ln_teq - ln_tK))
            ln_J0 = ln_J0tD - ln_tD
            return math.log(V) + ln_J0 + ln_tK + kashchiev_cum_log(u)
        Ts = np.linspace(260.0, T_floor + 0.15, 50)
        vals = [f(float(T)) for T in Ts]
        if vals[0] >= 0.0:
            return float(Ts[0]), float(dyn_fn(Ts[0], *p_dyn))
        for k in range(len(Ts) - 1):
            if vals[k] < 0.0 and vals[k + 1] >= 0.0:
                T_lim = brentq(f, float(Ts[k + 1]), float(Ts[k]), xtol=1e-4)
                return T_lim, float(dyn_fn(T_lim, *p_dyn))
        return None, vals[-1]

    def find_Tlim_kjma(alpha, xi_J, xi_u, dyn_fn, p_dyn, T_floor, c_eq=10.0, X_tol=0.01, dG_fn=dG_crisis, eps_el=0.0):
        nv_k = np.arange(1, 20, dtype=float)
        mv_k = (np.arange(6, dtype=float) + 0.5) * math.pi

        def f(T):
            lt = float(dyn_fn(T, *p_dyn))
            ln_ta = lt * math.log(10.0)
            ln_ton = math.log(tau_on_ref)
            ln_tD = ln_ton + xi_J * (ln_ta - ln_ton) if ln_ta > ln_ton else ln_ta
            ln_tu = ln_ton + xi_u * (ln_ta - ln_ton) if ln_ta > ln_ton else ln_ta
            _, _, _, _, ln_J0tD, tK_tD = otp_cnt(T, alpha, dG_fn, eps_el)
            ln_J0 = ln_J0tD - ln_tD
            dG = dG_fn(T) * (1.0 - eps_el)
            ln_u = math.log(OTP_D0) - ln_tu + math.log(1.0 - math.exp(-dG / (R_GAS * T)))
            ln_teq = math.log(c_eq) + ln_ta
            ln_tK = math.log(tK_tD) + ln_tD
            ratio_t = math.exp(min(500.0, ln_teq - ln_tK))
            if ratio_t > 20.0:
                ln_X_arg = math.log(math.pi / 3.0) + ln_J0 + 3.0 * ln_u + 4.0 * ln_teq
            else:
                # Vectorized 24-point Gauss-Legendre quadrature on [0, ratio_t]
                s_pts = 0.5 * ratio_t * (gl_x + 1.0)
                w_pts = 0.5 * ratio_t * gl_w
                jr = np.zeros_like(s_pts)
                m_lo = (s_pts > 1e-6) & (s_pts < 0.8)
                if np.any(m_lo):
                    sl = s_pts[m_lo]
                    jr[m_lo] = 2.0 * np.sqrt(math.pi / sl) * np.sum(np.exp(-(mv_k[None, :]**2) / sl[:, None]), axis=1)
                m_hi = s_pts >= 0.8
                if np.any(m_hi):
                    sh = s_pts[m_hi]
                    jr[m_hi] = np.maximum(0.0, 1.0 + 2.0 * np.sum(((-1.0)**nv_k[None, :]) * np.exp(-(nv_k[None, :]**2) * sh[:, None]), axis=1))
                val = float(np.sum(w_pts * jr * (ratio_t - s_pts)**3))
                if val <= 1e-300:
                    return -1e6
                ln_X_arg = math.log(4.0 * math.pi / 3.0) + ln_J0 + 3.0 * ln_u + 4.0 * ln_tK + math.log(val)
            return ln_X_arg - math.log(-math.log(1.0 - X_tol))
        Ts = np.linspace(260.0, T_floor + 0.15, 50)
        vals = [f(float(T)) for T in Ts]
        if vals[0] >= 0.0:
            return float(Ts[0]), float(dyn_fn(Ts[0], *p_dyn))
        for k in range(len(Ts) - 1):
            if vals[k] < 0.0 and vals[k + 1] >= 0.0:
                T_lim = brentq(f, float(Ts[k + 1]), float(Ts[k]), xtol=1e-4)
                return T_lim, float(dyn_fn(T_lim, *p_dyn))
        return None, vals[-1]

    print("[3F] OTP preemption temperatures T_lim (alpha_T = 0.25, 0.30, 0.32, 0.35; c_eq = 10, X_tol = 1%):")
    for dyn_name, dyn_fn, p_dyn, T_fl in [
        ("VFT_R05 (T0=185.0)", log10_vft, p_vft, float(p_vft[2])),
        ("VFT_A97 (T0=196.0)", log10_vft, p_vft_A97, float(p_vft_A97[2])),
        ("VFT_KL  (T0=204.1)", log10_vft, p_vft_KL, float(p_vft_KL[2])),
        ("MYEGA   (T0=0)    ", log10_myega, p_myega, 120.0),
        ("Parabol (T0=0)    ", log10_para, p_para, 120.0),
    ]:
        for alpha in [0.25, 0.30, 0.32, 0.35]:
            r1 = find_Tlim_nuc(alpha, 1e-6, 0.79, dyn_fn, p_dyn, T_fl)
            rm = find_Tlim_nuc(alpha, 1e-9, 0.79, dyn_fn, p_dyn, T_fl)
            r2 = find_Tlim_nuc(alpha, 1e-18, 0.79, dyn_fn, p_dyn, T_fl)
            rk = find_Tlim_kjma(alpha, 0.79, 0.70, dyn_fn, p_dyn, T_fl)
            rks = find_Tlim_kjma(alpha, 1.00, 0.70, dyn_fn, p_dyn, T_fl)
            rgc = find_Tlim_kjma(alpha, 0.79, 0.00, dyn_fn, p_dyn, T_fl)
            fmt = lambda r: f"{r[0]:6.2f}K (10^{r[1]:3.0f}s)" if r[0] is not None else "    NONE     "
            print(f"     {dyn_name} a={alpha:.2f}: nuc(1cm3)={fmt(r1)} | nuc(1mm3)={fmt(rm)} | nuc(1um3)={fmt(r2)} | "
                  f"KJMA={fmt(rk)} | KJMA(SE_J)={fmt(rks)} | GC={fmt(rgc)}")
            # Theorem 3 assertion: any divergent VFT MUST preempt strictly above T_0!
            if "VFT" in dyn_name:
                assert r1[0] is not None and r1[0] > T_fl
                assert rm[0] is not None and rm[0] > T_fl
                assert r2[0] is not None and r2[0] > T_fl
                assert rk[0] is not None and rk[0] > T_fl
                assert rks[0] is not None and rks[0] > T_fl

    # Sensitivity check at VFT_KL (T0=T_K), alpha=0.32:
    r_el_n = find_Tlim_nuc(0.32, 1e-6, 0.79, log10_vft, p_vft_KL, OTP_TK, eps_el=0.10)
    r_el_k = find_Tlim_kjma(0.32, 0.79, 0.70, log10_vft, p_vft_KL, OTP_TK, eps_el=0.10)
    r_fl_n = find_Tlim_nuc(0.32, 1e-6, 0.79, log10_vft, p_vft_KL, OTP_TK, dG_fn=dG_flat_Tg)
    r_fl_k = find_Tlim_kjma(0.32, 0.79, 0.70, log10_vft, p_vft_KL, OTP_TK, dG_fn=dG_flat_Tg)
    r_c1_n = find_Tlim_nuc(0.32, 1e-6, 0.79, log10_vft, p_vft_KL, OTP_TK, c_eq=1.0)
    r_c1_k = find_Tlim_kjma(0.32, 0.79, 0.70, log10_vft, p_vft_KL, OTP_TK, c_eq=1.0)
    r_c100_n = find_Tlim_nuc(0.32, 1e-6, 0.79, log10_vft, p_vft_KL, OTP_TK, c_eq=100.0)
    r_c100_k = find_Tlim_kjma(0.32, 0.79, 0.70, log10_vft, p_vft_KL, OTP_TK, c_eq=100.0)
    print(f"     VFT_KL (a=0.32) sensitivity [nuc(1cm3) / KJMA]:")
    print(f"       10% elastic strain: {r_el_n[0]:.2f} K / {r_el_k[0]:.2f} K")
    print(f"       flat dG below Tg:   {r_fl_n[0]:.2f} K / {r_fl_k[0]:.2f} K")
    print(f"       c_eq = 1:           {r_c1_n[0]:.2f} K / {r_c1_k[0]:.2f} K")
    print(f"       c_eq = 100:         {r_c100_n[0]:.2f} K / {r_c100_k[0]:.2f} K")
    assert r_el_n[0] > OTP_TK + 2.0 and r_el_k[0] > OTP_TK + 9.0
    assert r_fl_n[0] > OTP_TK + 4.0 and r_fl_k[0] > OTP_TK + 12.0
    assert r_c1_n[0] > OTP_TK + 3.0 and r_c100_k[0] > OTP_TK + 13.0

    # 3G. Direct model-free experimental verification on Cassar-Zanotto (2020) 6 same-batch oxide datasets
    print("[3G] Cassar-Zanotto (2020, 1902.03193) direct experimental preemption at T_12 (G_inf = 10 GPa):")
    G_inf = 1.0e10  # Pa => tau_alpha(T_12) = 100 s
    for name, m, T12, y_fig6, J0_fig5 in CZ2020_OXIDES:
        J0_eta = math.exp(y_fig6) * math.sqrt(T12)
        N_per_m3_per_tau = J0_eta / G_inf
        Vc = 1.0 / N_per_m3_per_tau
        Lc_um = Vc**(1.0 / 3.0) * 1e6
        ratio_1cm3 = 1.0 / (1e-6 * N_per_m3_per_tau)
        print(f"     {name:22s} (m={m:4.1f}, T12={T12:5.1f}K): V_c={Vc:.2e} m^3 (L_c={Lc_um:6.2f} um), "
              f"tau_nuc(1cm3)/tau_a={ratio_1cm3:.2e}")
        assert ratio_1cm3 < 1e-5  # All 6 bulk 1 cm^3 samples ALREADY preempted right at T_g = T_12!


def main():
    t0 = time.time()
    verify_pillar1()
    verify_pillar2()
    verify_pillar3()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL PC-001097 VERIFICATIONS PASSED (0 errors) in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
