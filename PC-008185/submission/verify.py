#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-008185 (PC-8185):
On-resonance scaling of thermal rate suppression under vibrational strong coupling.

Uses Python 3 standard library, numpy, and scipy only (no numba, no network calls).
Reproduces all theorems, exact diagonalizations, corrected large-Omega asymptotics
of MMVH Eq. (51), exact Sherman-Morrison bright-dark partition and hypothesis-dependent
dilution regimes (independent vs. orientation-correlated couplings, aligned 3D r^-3
N_eff ~ ln^2 N scaling, and physical 3D dipole-tensor slab bounds), VYH lineshape
asymptotics, published-data re-analyses, and minimax experimental-design bounds
reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy import integrate, optimize, linalg, special

# ==============================================================================
# Physical constants (CODATA 2018 exact definitions)
# ==============================================================================
H_C_OVER_KB = 1.438776877          # h*c / k_B in cm * K
R_GAS = 8.314462618e-3             # kJ / (mol * K)
CM1_TO_KJMOL = R_GAS * H_C_OVER_KB # 0.0119626565 kJ/mol per cm^-1

T_298 = 298.15                     # Thomas et al. (2020) measurement temperature (25 C)
T_300 = 300.00                     # MMVH (2026) nominal temperature
KBT_298 = T_298 / H_C_OVER_KB      # 207.2246 cm^-1
KBT_300 = T_300 / H_C_OVER_KB      # 208.5104 cm^-1

# PTA Si-C stretching mode parameters (Thomas et al. 2016, 2020)
W0_PTA = 860.0                     # cm^-1
GAMMA_M_PTA = 39.0                 # vibrational FWHM (cm^-1)
KAPPA_PTA = 28.0                   # cavity FWHM in Thomas 2020 (cm^-1)
SIGMA_PTA = GAMMA_M_PTA / (2.0 * np.sqrt(2.0 * np.log(2.0)))  # 16.5618 cm^-1

# Digitized 6-point PTA kinetic series at 25 C (Thomas et al., Nanophotonics 9, 249, 2020, Fig. 3D)
# Splittings from Fig. 2A-F (exact printed values); k/k0 from pixel centroids of 6x6 square markers in Fig. 3D
OM_THOMAS2020 = np.array([55.0, 66.0, 78.0, 87.0, 92.0, 97.0])
K_THOMAS2020  = np.array([0.667, 0.430, 0.333, 0.251, 0.299, 0.231])
# Cross-check digitization directly from MMVH (2026) Fig. 2b
K_MMVH_FIG2B  = np.array([0.663, 0.422, 0.328, 0.241, 0.287, 0.222])


def header(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# SUITE 1: Exact Operator Positivity, Many-Body Lower Bound, Dicke ED & Phase Diagrams
# ==============================================================================
def suite_1_tc_nogo() -> None:
    header("SUITE 1: EXACT OPERATOR BOUNDS, ED, AND PHASE DIAGRAMS OF H_TC (MMVH EQ. 1)")

    # 1A. Disordered exact many-body diagonalization in all excitation sectors M = 1..N
    rng = np.random.default_rng(42)
    N_small = 6
    w_dis = rng.normal(W0_PTA, 25.0, size=N_small)
    wc_dis = W0_PTA
    g_dis = rng.normal(0.0, 40.0, size=N_small)

    # Exact lowest single-excitation eigenvalue E1 via (N+1)x(N+1) matrix
    H1 = np.zeros((N_small + 1, N_small + 1))
    H1[0, 0] = wc_dis
    H1[1:, 1:] = np.diag(w_dis)
    H1[0, 1:] = g_dis
    H1[1:, 0] = g_dis
    E1 = float(linalg.eigvalsh(H1)[0])
    eta_dis = float(np.sum(g_dis**2 / (w_dis * wc_dis)))
    assert eta_dis < 1.0 and E1 > 0.0

    # Verify secular equation wc - E1 = sum_n g_n^2 / (w_n - E1)
    sec_res = abs((wc_dis - E1) - np.sum(g_dis**2 / (w_dis - E1)))
    assert sec_res < 1e-10
    print(f"[1A] Disordered many-body H_TC ED (N={N_small}, eta={eta_dis:.6f} < 1, E1={E1:.4f} cm^-1):")
    for M_sec in range(1, N_small + 1):
        states = []
        for mask in range(1 << N_small):
            nex = bin(mask).count("1")
            if nex <= M_sec:
                states.append((mask, M_sec - nex))
        idx_map = {st: i for i, st in enumerate(states)}
        dim = len(states)
        HM = np.zeros((dim, dim))
        for i, (mask, nph) in enumerate(states):
            diag_val = wc_dis * nph
            for k in range(N_small):
                if (mask >> k) & 1:
                    diag_val += w_dis[k]
                    j = idx_map[(mask ^ (1 << k), nph + 1)]
                    val = g_dis[k] * np.sqrt(nph + 1.0)
                    HM[i, j] += val
                    HM[j, i] += val
            HM[i, i] = diag_val
        emin = float(linalg.eigvalsh(HM)[0])
        margin = emin - M_sec * E1
        assert margin >= -1e-9
        if M_sec == 1:
            assert abs(margin) < 1e-10
        else:
            assert margin > 0.0
        print(f"     M={M_sec} (dim={dim:2d}): E_min={emin:9.4f} >= M*E1={M_sec*E1:9.4f} (Pauli margin={margin:+9.4f})")

    # 1B. Homogeneous symmetric Dicke subspace (j = N/2) ED at N=10^4, M=155 (PTA thermal density)
    N_dicke = 10000
    beta = 1.0 / KBT_298
    p_th = np.exp(-beta * W0_PTA) / (1.0 + np.exp(-beta * W0_PTA))
    M_dicke = int(round(N_dicke * p_th))
    Om_exp = 97.0
    Om_hom = np.sqrt(3.0) * Om_exp  # MMVH aligned convention (168.009 cm^-1)
    F0 = -N_dicke * KBT_298 * np.log(1.0 + np.exp(-beta * W0_PTA))
    eta_hom = Om_hom**2 / (4.0 * W0_PTA**2)
    eta_iso = Om_exp**2 / (4.0 * W0_PTA**2)
    assert eta_hom < 0.01 and eta_iso < 0.004

    print(f"\n[1B] Homogeneous Dicke ED (N={N_dicke}, M={M_dicke}, p_th={p_th:.5f}, Om_R={Om_hom:.2f} cm^-1):")
    print(f"     eta_hom={eta_hom:.6f}, eta_iso={eta_iso:.6f}, normal free energy F0={F0:.1f} cm^-1")
    gc = Om_hom / (2.0 * np.sqrt(N_dicke))
    nph = np.arange(0, M_dicke + 1, dtype=float)
    nex = M_dicke - nph
    off = gc * np.sqrt(nph[:-1] + 1.0) * np.sqrt(nex[:-1] * (N_dicke - nex[:-1] + 1.0))

    for d0 in [-200.0, -50.0, -3.0, 0.0, 1.0, 3.0, 50.0, 200.0]:
        wc = W0_PTA - d0
        diag = W0_PTA * nex + wc * nph
        evals, evecs = linalg.eigh_tridiagonal(diag, off)
        e_min = float(evals[0])
        nph_gs = float(np.sum(nph * np.abs(evecs[:, 0])**2))
        w_minus = 0.5 * (W0_PTA + wc) - 0.5 * np.sqrt(d0**2 + Om_hom**2)
        lb = M_dicke * w_minus
        assert e_min >= lb - 1e-8 and lb > 0.0 and e_min > 0.0 > F0
        dE_exact = (M_dicke * W0_PTA - e_min) / M_dicke
        if d0 != 0.0:
            Lam_coll = Om_hom / (2.0 * abs(d0))
            dE_mmvh = Om_hom**2 / (4.0 * abs(d0))
            E_mmvh = M_dicke * (W0_PTA - dE_mmvh)
            E_sw_true_sign = M_dicke * (W0_PTA + Om_hom**2 / (4.0 * d0))
            if abs(d0) == 3.0:
                assert E_mmvh < F0 < 0.0 < e_min
                assert dE_mmvh / dE_exact > 25.0
            print(f"     d0={d0:+6.1f} | Lam_coll={Lam_coll:5.2f} | E_exact={e_min:9.1f} >= M*w-={lb:9.1f} "
                  f"(<n_ph>={nph_gs:5.1f}) | E_SW(true)={E_sw_true_sign:10.1f} | E_MMVH={E_mmvh:10.1f} "
                  f"({dE_mmvh/dE_exact:5.2f}x)")
        else:
            print(f"     d0={d0:+6.1f} | Lam_coll=  inf | E_exact={e_min:9.1f} >= M*w-={lb:9.1f} "
                  f"(<n_ph>={nph_gs:5.1f}) | E_SW(true)=       nan | E_MMVH=      -inf")

    # 1C. Exact Hepp-Lieb (mu=0) and Eastham-Littlewood (constrained n_bar) condensation thresholds
    print("\n[1C] Exact Hepp-Lieb (mu=0) & Eastham-Littlewood (fixed n_bar) thresholds + convexity:")
    xs = np.linspace(0.0, 2.0, 500)
    def phi_of_x(x, w0=W0_PTA, Om=Om_hom, kBT=KBT_298):
        rad = np.sqrt(w0**2 + Om**2 * x)
        return w0 * x + 0.5 * w0 - kBT * np.log(2.0 * np.cosh(0.5 * rad / kBT))
    phi_vals = phi_of_x(xs)
    assert np.all(np.diff(phi_vals) > 0.0), "Phi(x) must be strictly increasing for eta < 1"
    assert np.all(np.diff(phi_vals, 2) > 0.0), "Phi(x) must be strictly convex in x = y^2"

    for label, w0_s, Om_exp_s, T_s in [
        ("PTA (Thomas 2020, max)", 860.0, 97.0, 298.15),
        ("PTA (Thomas 2016, max)", 860.0, 114.0, 298.15),
        ("Simpkins NCO (Ahn 2023)", 2260.0, 112.0, 298.15),
        ("Ebbesen NMR C-H (ref 35)", 2970.0, 83.0, 298.15),
    ]:
        kBT = T_s / H_C_OVER_KB
        Om_HL = 2.0 * w0_s / np.sqrt(np.tanh(w0_s / (2.0 * kBT)))
        Om_al = np.sqrt(3.0) * Om_exp_s
        x_el_al = optimize.brentq(lambda x: x**2 - 0.25 * Om_al**2 * np.tanh(x / (2.0 * kBT)), 1e-9, Om_al)
        x_el_is = optimize.brentq(lambda x: x**2 - 0.25 * Om_exp_s**2 * np.tanh(x / (2.0 * kBT)), 1e-9, Om_exp_s)
        p_el_al = 1.0 / (np.exp(x_el_al / kBT) + 1.0)
        p_el_is = 1.0 / (np.exp(x_el_is / kBT) + 1.0)
        p_th_s = 1.0 / (np.exp(w0_s / kBT) + 1.0)
        assert Om_HL > 8.0 * Om_al and p_el_al > 25.0 * p_th_s
        print(f"     {label:25s}: Om_HL={Om_HL:6.1f} cm^-1 ({Om_HL/Om_al:4.1f}x aligned, {Om_HL/Om_exp_s:4.1f}x iso) | "
              f"p_EL={p_el_al:.4f}/{p_el_is:.4f} vs p_th={p_th_s:.2e} ({p_el_al/p_th_s:.1e}x)")
    print("     PASSED Suite 1.")


# ==============================================================================
# SUITE 2: Internal Audit of MMVH (2026) BCS.py Cutoff Divergence, Eq. (49), Eq. (51), Eq. (52)
# ==============================================================================
def suite_2_mmvh_internal() -> None:
    header("SUITE 2: INTERNAL AUDIT OF MMVH (2026) BCS ALGORITHM, EQ. (49), EQ. (51), EQ. (52)")

    # 2A. Disordered BCS fixed-point map (exact equations of Smontillo/BCS_VSC/BCS.py)
    print("[2A] Disordered BCS fixed-point map (N=20000, w0=wc=1000, Om_R=50, sigma=20 cm^-1):")
    def run_bcs(N, eps, seed=42):
        rng = np.random.default_rng(seed)
        beta = 1.0 / KBT_300
        w_list = []
        while len(w_list) < N:
            b = rng.normal(1000.0, 20.0, size=N)
            m = (np.abs(b - 1000.0) > eps) & (np.abs(b - 1000.0) < 200.0)
            w_list.extend(b[m].tolist())
        w = np.sort(np.array(w_list[:N]))
        d0 = w - 1000.0
        g0 = 50.0 / (2.0 * np.sqrt(N))
        n_target = float(np.sum(np.exp(-beta * w) / (1.0 + np.exp(-beta * w))))

        def fields(mu, Sg, Sgd):
            xi = w - mu
            A = 0.5 * g0 * (Sg / d0 + Sgd)
            B = 0.5 * g0**2 / d0
            Da = A.copy()
            Ea = np.sqrt(xi**2 + Da**2)
            Da = 2.0 * A * Ea / (2.0 * Ea + B)
            Ea = np.sqrt(xi**2 + Da**2)
            uv = 0.5 * Da / Ea
            v2 = 0.5 * (1.0 - xi / Ea)
            return Da, xi, uv, v2

        def mu_bisect(Sg, Sgd):
            lo, hi = w.min() - 1e6, w.max() + 1e6
            for _ in range(90):
                mid = 0.5 * (lo + hi)
                if fields(mid, Sg, Sgd)[3].sum() < n_target:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)

        Sg = g0 * np.sqrt(n_target * N) * 0.5
        Sgd = 0.0
        mu = 900.0
        for _ in range(250):
            mu_n = mu_bisect(Sg, Sgd)
            Da, xi, uv, v2 = fields(mu_n, Sg, Sgd)
            Sg_n = float(g0 * np.sum(uv))
            Sgd_n = float(g0 * np.sum(uv / d0))
            err = max(abs(mu_n - mu), abs(Sg_n - Sg), abs(Sgd_n - Sgd))
            mu = 0.4 * mu + 0.6 * mu_n
            Sg = 0.4 * Sg + 0.6 * Sg_n
            Sgd = 0.4 * Sgd + 0.6 * Sgd_n
            if err < 1e-8:
                break
        Da, xi, uv, v2 = fields(mu, Sg, Sgd)
        E_mmvh = float(np.sum((w + g0**2 / d0) * v2) - np.sum(Da * uv))
        E_tc_lb = n_target * (0.5 * (w[0] + 1000.0) - 0.5 * np.sqrt((w[0] - 1000.0)**2 + 50.0**2))
        lam_max = float(g0 / np.min(np.abs(d0)))
        Lam_coll = float(np.sqrt(np.sum((g0 / d0)**2)))
        return lam_max, Lam_coll, float(np.max(np.abs(Da))), E_mmvh, E_tc_lb

    bcs_res = {}
    for eps in [1.0, 0.1, 0.01, 0.001]:
        r = run_bcs(20000, eps)
        bcs_res[eps] = r
        print(f"     eps={eps:5.3f} cm^-1 | max|lam_n|={r[0]:6.2f}, Lam_coll={r[1]:6.1f} | "
              f"max|Delta|={r[2]:9.3f} | E_MMVH(55)={r[3]:10.1f} | E_TC_LB={r[4]:9.1f}")
    assert bcs_res[1.0][2] < 0.05 and bcs_res[1.0][3] > bcs_res[1.0][4]
    assert bcs_res[0.01][3] < bcs_res[0.01][4] - 4e4
    assert bcs_res[0.001][2] > 5.0 * bcs_res[0.01][2]

    # 2B. Verify N-independence of collective SW parameter Lambda_coll(eps=0.01)
    Lam_analytic = 50.0 / (np.sqrt(2.0) * (2.0 * np.pi)**0.25 * np.sqrt(20.0 * 0.01))
    print(f"\n[2B] N-independence of collective SW norm Lambda_coll (analytic={Lam_analytic:.2f}):")
    for N_chk in [5000, 50000, 250000]:
        rng = np.random.default_rng(123)
        wl = []
        while len(wl) < N_chk:
            b = rng.normal(1000.0, 20.0, size=N_chk)
            m = (np.abs(b - 1000.0) > 0.01) & (np.abs(b - 1000.0) < 200.0)
            wl.extend(b[m].tolist())
        d0 = np.array(wl[:N_chk]) - 1000.0
        g0 = 50.0 / (2.0 * np.sqrt(N_chk))
        Lc = float(np.sqrt(np.sum((g0 / d0)**2)))
        assert abs(Lc - Lam_analytic) / Lam_analytic < 0.08
        print(f"     N={N_chk:6d}: max|lam_n|={g0/np.min(np.abs(d0)):6.3f} (O(N^-1/2)), Lambda_coll={Lc:5.2f} (O(1)!)")

    # 2C. Forbidden-gap theorem for Eq. (52) & complex-log pole of Eq. (49)
    x_pta = W0_PTA / KBT_298
    r_max_pta = float(np.exp(-(1.0 + x_pta) * np.exp(-0.5 * x_pta)))
    x_fig2 = 850.0 / KBT_300
    r_max_fig2 = float(np.exp(-(1.0 + x_fig2) * np.exp(-0.5 * x_fig2)))
    a_fig2 = 3.0 * np.sqrt(np.exp(-x_fig2)) / (4.0 * KBT_300 * 3.0)
    a_pta3 = 3.0 * np.sqrt(np.exp(-x_pta)) / (4.0 * KBT_298 * 3.0)
    om_pole_fig2 = 1.0 / np.sqrt(a_fig2)
    om_pole_pta3 = 1.0 / np.sqrt(a_pta3)
    om_crit_fig2 = np.sqrt((4.0 / 3.0) * 3.0 * (850.0 + KBT_300))
    assert r_max_pta < K_THOMAS2020[0] < 1.0
    assert om_pole_fig2 < OM_THOMAS2020[-1] and om_pole_pta3 < OM_THOMAS2020[-1]
    assert om_crit_fig2 > OM_THOMAS2020[0]

    best_unth_lin = optimize.minimize_scalar(
        lambda a: float(np.sqrt(np.mean((K_THOMAS2020 - np.exp(-a * OM_THOMAS2020**2))**2))),
        bounds=(0.0, 1e-3), method="bounded"
    )
    rmse_fig2_unth = float(np.sqrt(np.mean((K_THOMAS2020 - np.exp(-a_fig2 * OM_THOMAS2020**2))**2)))
    best_eq52 = min(
        (float(np.sqrt(np.mean((K_THOMAS2020 - np.where(
            OM_THOMAS2020 > np.sqrt((4.0/3.0)*d0*(W0_PTA + KBT_298)),
            np.exp(-(3.0*np.sqrt(np.exp(-x_pta))/(4.0*KBT_298*d0))*OM_THOMAS2020**2),
            1.0
        ))**2))), d0)
        for d0 in np.linspace(0.5, 5.0, 4501)
    )
    print(f"\n[2C] Forbidden-gap theorem (Eq. 52) & complex-log pole (Eq. 49):")
    print(f"     PTA (860 cm^-1, 298.15 K): forbidden gap ({r_max_pta:.4f}, 1.0000); Thomas(55)={K_THOMAS2020[0]} is INSIDE gap!")
    print(f"     Fig.2 (850 cm^-1, 300 K, |d0|=3): forbidden gap ({r_max_fig2:.4f}, 1), Om_crit={om_crit_fig2:.2f} cm^-1 (> 55!)")
    print(f"     Eq. (49) ln(1-X) pole: Om_R^exp = {om_pole_fig2:.2f} cm^-1 (Fig.2 params) / {om_pole_pta3:.2f} cm^-1 (PTA 860)")
    print(f"     Unthresholded Eq. (46) linear RMSE: best={best_unth_lin.fun:.4f}, Fig.2 (|d0|=3)={rmse_fig2_unth:.4f}")
    print(f"     Best Eq. (52) WITH threshold enforced: |d0|={best_eq52[1]:.3f} cm^-1, RMSE={best_eq52[0]:.4f}")
    assert best_eq52[0] > 0.095

    # 2D. On-resonance Eq. (51) full-range asymptotics (10 to 10^8 cm^-1):
    #     Intermediate-range Omega^(4/3) window vs. true large-Omega log-normal asymptotics
    alpha = 1.0 / (2.0 * KBT_298)
    c0_51 = 3.0 * np.exp(-alpha * W0_PTA) / (4.0 * KBT_298)
    a_sig = alpha * SIGMA_PTA
    om_sad = np.sqrt(SIGMA_PTA / c0_51)
    om_asym = np.sqrt(KBT_298 / c0_51)
    om_log = 1.0 / np.sqrt(alpha**3 * SIGMA_PTA**2 * c0_51)

    def solve_u_plus(Lam: float) -> float:
        logL = np.log(Lam)
        f = lambda u: 3.0 * np.log(u) + u - np.log1p(u) - logL
        lo = min(1e-12, Lam**(1.0 / 3.0) * 0.1)
        hi = max(10.0, logL + 10.0) if logL > 0.0 else 10.0
        while f(hi) < 0.0:
            hi *= 2.0
        while f(lo) > 0.0:
            lo *= 0.1
        return float(optimize.brentq(f, lo, hi, xtol=1e-14, rtol=1e-14))

    def solve_u_minus(Lam: float) -> float:
        logL = np.log(Lam)
        f = lambda s: 3.0 * np.log1p(-s) - (1.0 - s) - np.log(s) - logL
        lo = 1e-15
        while f(lo) < 0.0:
            lo *= 0.1
            if lo < 1e-300:
                return 1.0
        hi = 1.0 - 1e-15
        while f(hi) > 0.0:
            hi = 1.0 - (1.0 - hi) * 0.1
        return 1.0 - float(optimize.brentq(f, lo, hi, xtol=1e-14, rtol=1e-14))

    def H_eq51(x: float, c: float) -> float:
        return 0.5 * (x / SIGMA_PTA)**2 + c * np.exp(-alpha * x) / abs(x)

    def exact_log_eq51(Om_exp: float):
        """Log-shifted high-precision quadrature of Eq. (12) on (-inf, inf) without underflow."""
        c = c0_51 * Om_exp**2
        Lam = alpha**3 * SIGMA_PTA**2 * c
        u_p = solve_u_plus(Lam)
        x_p = u_p / alpha
        H_p = H_eq51(x_p, c)
        sig_p = SIGMA_PTA / np.sqrt((3.0 + 3.0 * u_p + u_p**2) / (1.0 + u_p))

        def gp(x):
            if x <= 0.0:
                return 0.0
            dh = H_eq51(x, c) - H_p
            return 0.0 if dh > 700.0 else np.exp(-dh)

        ap = max(0.0, x_p - 25.0 * sig_p)
        bp = x_p + 25.0 * sig_p
        ip = integrate.quad(gp, ap, x_p, limit=200, epsrel=1e-12, epsabs=0.0)[0] + \
             integrate.quad(gp, x_p, bp, limit=200, epsrel=1e-12, epsabs=0.0)[0]
        if ap > 0.0 and gp(ap) > 1e-15:
            ip += integrate.quad(gp, 0.0, ap, limit=200, epsrel=1e-12, epsabs=0.0)[0]
        if gp(bp) > 1e-15:
            ip += integrate.quad(gp, bp, np.inf, limit=200, epsrel=1e-12, epsabs=0.0)[0]
        log_Ip = -H_p + np.log(ip / (np.sqrt(2.0 * np.pi) * SIGMA_PTA))

        u_m = solve_u_minus(Lam)
        ym = u_m / alpha
        H_m = H_eq51(-ym, c)
        if H_m - H_p > 60.0:
            return log_Ip, log_Ip, -np.inf, u_p, H_p

        sig_m = SIGMA_PTA / np.sqrt(1.0 + (2.0 - 2.0 * u_m + u_m**2) / max(1e-12, 1.0 - u_m))
        def gm(y):
            if y <= 0.0:
                return 0.0
            dh = H_eq51(-y, c) - H_m
            return 0.0 if dh > 700.0 else np.exp(-dh)
        am = max(0.0, ym - 25.0 * sig_m)
        bm = ym + 25.0 * sig_m
        im = integrate.quad(gm, am, ym, limit=200, epsrel=1e-12, epsabs=0.0)[0] + \
             integrate.quad(gm, ym, bm, limit=200, epsrel=1e-12, epsabs=0.0)[0]
        if am > 0.0 and gm(am) > 1e-15:
            im += integrate.quad(gm, 0.0, am, limit=200, epsrel=1e-12, epsabs=0.0)[0]
        if gm(bm) > 1e-15:
            im += integrate.quad(gm, bm, np.inf, limit=200, epsrel=1e-12, epsabs=0.0)[0]
        log_Im = -H_m + np.log(im / (np.sqrt(2.0 * np.pi) * SIGMA_PTA))
        m = max(log_Ip, log_Im)
        return m + np.log(np.exp(log_Ip - m) + np.exp(log_Im - m)), log_Ip, log_Im, u_p, H_p

    def laplace_two_branch_log(Om_exp: float) -> float:
        c = c0_51 * Om_exp**2
        Lam = alpha**3 * SIGMA_PTA**2 * c
        u_p = solve_u_plus(Lam)
        H_p = (u_p**2 / (2.0 * a_sig**2)) * (3.0 + u_p) / (1.0 + u_p)
        log_Lp = -H_p + 0.5 * np.log((1.0 + u_p) / (3.0 + 3.0 * u_p + u_p**2))
        u_m = solve_u_minus(Lam)
        if u_m >= 1.0 - 1e-12:
            return log_Lp
        H_m = (u_m**2 / (2.0 * a_sig**2)) * (3.0 - u_m) / (1.0 - u_m)
        if H_m - H_p > 60.0:
            return log_Lp
        log_Lm = -H_m + 0.5 * np.log((1.0 - u_m) / (3.0 - 3.0 * u_m + u_m**2))
        m = max(log_Lp, log_Lm)
        return m + np.log(np.exp(log_Lp - m) + np.exp(log_Lm - m))

    def p_loc_exact(Om_exp: float) -> float:
        eps = 1e-4
        lhi = exact_log_eq51(Om_exp * (1.0 + eps))[0]
        llo = exact_log_eq51(Om_exp * (1.0 - eps))[0]
        return float((np.log(-lhi) - np.log(-llo)) / np.log((1.0 + eps) / (1.0 - eps)))

    om_cross_43 = float(np.exp(optimize.brentq(lambda z: p_loc_exact(np.exp(z)) - 4.0 / 3.0, np.log(100.0), np.log(2000.0))))
    om_cross_1  = float(np.exp(optimize.brentq(lambda z: p_loc_exact(np.exp(z)) - 1.0, np.log(5000.0), np.log(1e5))))
    om_band_lo  = float(np.exp(optimize.brentq(lambda z: p_loc_exact(np.exp(z)) - 1.1 * (4.0 / 3.0), np.log(20.0), np.log(500.0))))
    om_band_hi  = float(np.exp(optimize.brentq(lambda z: p_loc_exact(np.exp(z)) - 0.9 * (4.0 / 3.0), np.log(500.0), np.log(2e4))))
    assert 580.0 < om_cross_43 < 610.0 and 2.7e4 < om_cross_1 < 2.85e4

    print(f"\n[2D] MMVH Eq. (51) at exact resonance wc=w0=860 cm^-1 (sigma={SIGMA_PTA:.2f} cm^-1, alpha*sigma={a_sig:.5f}):")
    print(f"     Crossover scales: Om_sad={om_sad:.1f}, Om_asym={om_asym:.1f}, Om_log={om_log:.1f} cm^-1")
    print(f"     Exact local exponent crossings: p_loc=4/3 at Om={om_cross_43:.1f} cm^-1; p_loc=1 at Om={om_cross_1:.1f} cm^-1")
    print(f"     Band |p_loc - 4/3| <= 10% ([1.200, 1.467]): Om in [{om_band_lo:.1f}, {om_band_hi:.1f}] cm^-1")
    print(f"     {'Om (cm^-1)':>10s} | {'u+':>6s} | {'-ln(k/k0)':>10s} | {'p_loc(ex)':>9s} | {'4/(3+u+)':>8s} | {'Lap2_err':>9s} | {'Sym43_err(ln)':>13s} | {'frac(x<0)':>9s}")

    check_oms = [10.0, 55.0, 97.0, 150.0, 300.0, 400.0, 600.0, 1000.0, 2000.0, 1e4, 3e4, 1e5, 1e6, 1e7, 1e8]
    pl_prev = 2.0
    for Om in check_oms:
        logI, logIp, logIm, up, Hp = exact_log_eq51(Om)
        pl = p_loc_exact(Om)
        assert pl < pl_prev, "p_loc(Om) must decrease monotonically"
        pl_prev = pl
        logL2 = laplace_two_branch_log(Om)
        lap2_err = abs(np.exp(logL2 - logI) - 1.0)
        c = c0_51 * Om**2
        log_sym43 = np.log(2.0 / np.sqrt(3.0)) - 1.5 * (c / SIGMA_PTA)**(2.0 / 3.0)
        sym43_ln_err = abs((-log_sym43) - (-logI)) / (-logI)
        sym43_val_err = abs(np.exp(log_sym43 - logI) - 1.0)
        frac_m = 0.0 if logIm == -np.inf else float(np.exp(logIm - logI))
        print(f"     {Om:10.0f} | {up:6.3f} | {-logI:10.3f} | {pl:9.5f} | {4.0/(3.0+up):8.5f} | {lap2_err:9.2e} | {sym43_ln_err:13.2e} | {frac_m:9.4f}")
        if 150.0 <= Om <= 600.0:
            assert sym43_val_err < 0.05 and sym43_ln_err < 0.05
        if Om >= 1e5:
            assert pl < 0.85 and abs(pl - 4.0 / (3.0 + up)) < 5e-4 and lap2_err < 3e-5
        if Om >= 1e6:
            assert pl < 0.55 and sym43_ln_err > 10.0

    # Verify next-order Laplace correction +(alpha*sigma)^2 / (12*u+) at ultra-large Om
    logI_10, _, _, u10, H10 = exact_log_eq51(1e10)
    logL_10 = -H10 + 0.5 * np.log((1.0 + u10) / (3.0 + 3.0 * u10 + u10**2))
    delta_10 = logI_10 - logL_10
    pred_10 = a_sig**2 / (12.0 * u10)
    assert 0.80 < delta_10 / pred_10 < 0.95
    # Verify Lambert-W single-step closed form u1 = u0 + 1/(u0+2), u0 = 2*W0(sqrt(Lam)/2)
    Lam_7 = alpha**3 * SIGMA_PTA**2 * c0_51 * (1e7)**2
    u0_7 = 2.0 * float(np.real(special.lambertw(0.5 * np.sqrt(Lam_7))))
    u1_7 = u0_7 + 1.0 / (u0_7 + 2.0)
    H_W7 = (u1_7**2 / (2.0 * a_sig**2)) * (3.0 + u1_7) / (1.0 + u1_7) + 0.5 * np.log((3.0 + 3.0 * u1_7 + u1_7**2) / (1.0 + u1_7))
    logI_7 = exact_log_eq51(1e7)[0]
    w_err_7 = abs(H_W7 - (-logI_7)) / (-logI_7)
    assert w_err_7 < 2e-3
    print(f"     Asymptotic subleading check (Om=1e10, u+={u10:.2f}): logI-logLap={delta_10:+.3e} vs (a*s)^2/(12u+)={pred_10:+.3e} (ratio={delta_10/pred_10:.3f})")
    print(f"     Closed-form Lambert-W check (Om=1e7): rel err on -ln(k/k0) = {w_err_7:.3e}")
    print("     PASSED Suite 2.")


# ==============================================================================
# SUITE 3: Exact Bright-Dark Decomposition & Hypothesis-Dependent Dilution Regimes (VYH 2025/2026)
# ==============================================================================
def suite_3_vyh_dilution() -> None:
    header("SUITE 3: EXACT SHERMAN-MORRISON BRIGHT-DARK THEOREM & DILUTION REGIMES (VYH 2025/2026)")

    # 3A. Exact (N+1)x(N+1) matrix inversion vs J_eff = (1-f_B)*J0 + f_B*J_bright
    rng = np.random.default_rng(7)
    N = 100
    wQ, wc, gm, kappa, Om_R, Lam = W0_PTA, W0_PTA, GAMMA_M_PTA, KAPPA_PTA, 100.0, 2.0
    C = rng.exponential(1.0, size=N) * rng.choice([-1.0, 1.0], size=N)
    C *= np.sqrt(2.0 * wQ**2 * Lam / np.sum(C**2))
    cos_phi = rng.uniform(-1.0, 1.0, size=N)
    norm_u2 = float(np.sum(cos_phi**2))
    eta_c2 = Om_R**2 / (2.0 * wc * norm_u2)
    f_B = float((np.dot(C, cos_phi)**2) / (np.sum(C**2) * norm_u2))

    max_err = 0.0
    for w in np.linspace(700.0, 1020.0, 160):
        K = np.zeros((N + 1, N + 1), dtype=complex)
        K[:N, :N] = (wQ**2 - w**2 - 1j * w * gm) * np.eye(N) + 2.0 * wc * eta_c2 * np.outer(cos_phi, cos_phi)
        K[:N, N] = np.sqrt(2.0 * eta_c2) * wc**1.5 * cos_phi
        K[N, :N] = K[:N, N]
        K[N, N] = wc**2 - w**2 - 1j * w * kappa
        rhs = np.zeros(N + 1, dtype=complex)
        rhs[:N] = C
        sol = linalg.solve(K, rhs)
        J_full = 0.5 * float(np.imag(np.dot(C, sol[:N])))

        J0 = Lam * wQ**2 * w * gm / ((wQ**2 - w**2)**2 + (w * gm)**2)
        den_c = (wc**2 - w**2)**2 + (w * kappa)**2
        Rt = Om_R**2 * w**2 * (w**2 - wc**2 + kappa**2) / den_c
        Gb = gm + Om_R**2 * wc**2 * kappa / den_c
        Jb = Lam * wQ**2 * w * Gb / ((wQ**2 - w**2 + Rt)**2 + (w * Gb)**2)
        J_sm = (1.0 - f_B) * J0 + f_B * Jb
        max_err = max(max_err, abs(J_full - J_sm))
    assert max_err < 1e-12
    print(f"[3A] Exact (N+1)x(N+1) resolvent vs Sherman-Morrison (N={N}, f_B={f_B:.6f}): max err = {max_err:.3e}")

    # 3B. Independent couplings & unpolarized orientations: exact finite-N E[f_bright] = 1/N
    rng = np.random.default_rng(12345)
    print("\n[3B] Independent C_j and unpolarized u_j: exact finite-N identity E[f_bright] = 1/N (40,000 trials):")
    for N_mc in [10, 50, 200]:
        u = rng.uniform(-1.0, 1.0, size=(40000, N_mc))
        un2 = np.sum(u**2, axis=1)
        for pname, Cvec in [
            ("uniform C_j=1", np.ones(N_mc)),
            ("local C=e_1", np.eye(1, N_mc)[0]),
            ("power 1/j^3", 1.0 / np.arange(1, N_mc + 1)**3),
        ]:
            fB = (u @ Cvec)**2 / (np.sum(Cvec**2) * un2)
            se = fB.std() / np.sqrt(len(fB))
            assert abs(fB.mean() - 1.0 / N_mc) < 4.0 * se
            print(f"     N={N_mc:3d}, {pname:14s}: E[f_B]={fB.mean():.5f} +/- {se:.5f} (exact 1/N={1/N_mc:.5f})")

    # 3C. Orientation-correlated uniform couplings C_j = d_j.a, u_j = d_j.e (d_j ~ Unif(S^2))
    #     Proves independence is essential: f_B -> cos^2(theta), isotropic reactant mean -> 1/3 + 6/(25N)
    def sample_S2(rng_obj, shape):
        v = rng_obj.normal(size=shape + (3,))
        return v / np.linalg.norm(v, axis=-1, keepdims=True)

    rng = np.random.default_rng(2026)
    e_vec = np.array([0.0, 0.0, 1.0])
    print("\n[3C] Correlated dipole model C_j = d_j.a, u_j = d_j.e (d_j ~ Unif(S^2)): NO 1/N dilution!")
    print("     Fixed angle theta (N=50, 50,000 trials): E[f_B|theta] = cos^2 + 3*sin^2*(1-2*cos^2)/(5N):")
    for th_deg in [0.0, 30.0, 45.0, 60.0, 90.0]:
        th = np.deg2rad(th_deg)
        a_vec = np.array([np.sin(th), 0.0, np.cos(th)])
        d = sample_S2(rng, (50000, 50))
        C_c = d @ a_vec
        u_c = d @ e_vec
        fB = (np.sum(C_c * u_c, axis=1)**2) / (np.sum(C_c**2, axis=1) * np.sum(u_c**2, axis=1))
        c2, s2 = np.cos(th)**2, np.sin(th)**2
        pred = c2 + 3.0 * s2 * (1.0 - 2.0 * c2) / (5.0 * 50.0)
        se = fB.std() / np.sqrt(len(fB))
        assert abs(fB.mean() - pred) < max(4.0 * se, 5e-4)
        print(f"       theta={th_deg:4.1f} deg: E[f_B]={fB.mean():.5f} +/- {se:.5f} | analytic={pred:.5f} (limit cos^2={c2:.5f})")

    print("     Isotropic reactant axis a ~ Unif(S^2) (control variate cos^2, 30,000 trials): E[f_B] = 1/3 + 6/(25N):")
    for N_cor in [20, 50, 100, 200]:
        d = sample_S2(rng, (30000, N_cor))
        a_rnd = sample_S2(rng, (30000,))
        C_c = np.einsum("ijk,ik->ij", d, a_rnd)
        u_c = d[:, :, 2]
        fB = (np.sum(C_c * u_c, axis=1)**2) / (np.sum(C_c**2, axis=1) * np.sum(u_c**2, axis=1))
        diff_cv = fB - a_rnd[:, 2]**2
        est = 1.0 / 3.0 + float(diff_cv.mean())
        se = float(diff_cv.std() / np.sqrt(len(diff_cv)))
        pred = 1.0 / 3.0 + 6.0 / (25.0 * N_cor)
        assert abs(est - pred) < max(4.0 * se, 5e-4)
        print(f"       N={N_cor:3d}: E[f_B]={est:.6f} +/- {se:.6f} | 1/3+6/(25N)={pred:.6f} (limit 1/3=0.333333)")

    # 3D. Aligned-dipole 3D spatial falloff on simple cubic lattice Z^3 \ {0} up to R=60 (N=904,088):
    #     Aligned positive r^-3 gives N_eff ~ [(4*pi/3)^2 / Z_3(6)] * ln^2(N), NOT O(1)!
    print("\n[3D] Aligned-dipole 3D lattice Z^3 \\ {0} scaling (positive r^-3 vs r^-6 vs signed dipolar):")
    Lmax = 60
    xs = np.arange(-Lmax, Lmax + 1)
    X, Y, Z = np.meshgrid(xs, xs, xs, indexing="ij")
    R2 = X * X + Y * Y + Z * Z
    nz = R2 > 0
    r2_all = R2[nz].astype(float)
    cos2_all = (Z[nz].astype(float))**2 / r2_all
    r_all = np.sqrt(r2_all)
    # 3D Epstein zeta Z_3(6) = sum_{n != 0} |n|^-6 (spherical sum r <= Lmax + matching continuum tail 4*pi/(3*Lmax^3))
    sph_L = r2_all <= float(Lmax**2)
    Z3_6 = float(np.sum(r2_all[sph_L]**(-3.0))) + 4.0 * np.pi / (3.0 * Lmax**3)
    assert abs(Z3_6 - 8.4019239748) < 1e-6
    c_asym_r3 = (4.0 * np.pi / 3.0)**2 / Z3_6
    print(f"     3D Epstein zeta Z_3(6) = {Z3_6:.6f}, asymptotic coeff (4*pi/3)^2/Z_3(6) = {c_asym_r3:.4f}")

    neff_list = []
    lnN_list = []
    for R in [5, 10, 20, 30, 45, 60]:
        m = r_all <= R
        N_pts = int(np.sum(m))
        S1 = float(np.sum(r_all[m]**(-3.0)))
        S2 = float(np.sum(r2_all[m]**(-3.0)))
        Neff_r3 = S1**2 / S2
        S1_6 = float(np.sum(r_all[m]**(-6.0)))
        S2_6 = float(np.sum(r_all[m]**(-12.0)))
        Neff_r6 = S1_6**2 / S2_6
        C_sig = (3.0 * cos2_all[m] - 1.0) * r_all[m]**(-3.0)
        Neff_sig = float(np.sum(C_sig)**2 / np.sum(C_sig**2))
        lnN = float(np.log(N_pts))
        neff_list.append(Neff_r3)
        lnN_list.append(lnN)
        assert Neff_sig < 1e-24
        print(f"     R={R:2d}, N={N_pts:7d}: N_eff(r^-3)={Neff_r3:7.2f} (N_eff/ln^2N={Neff_r3/lnN**2:.4f}), "
              f"f_B={Neff_r3/N_pts:.3e} | N_eff(r^-6)={Neff_r6:6.3f} | N_eff(signed)={Neff_sig:.1e}")

    # Verify sqrt(N_eff) linear slope in ln(N) matches (4*pi/3)/sqrt(Z_3(6))
    slope_sqrt = (np.sqrt(neff_list[-1]) - np.sqrt(neff_list[2])) / (lnN_list[-1] - lnN_list[2])
    pred_slope = (4.0 * np.pi / 3.0) / np.sqrt(Z3_6)
    assert abs(slope_sqrt - pred_slope) / pred_slope < 0.015
    assert neff_list[-1] > 5.0 * neff_list[0]  # N_eff grows unambiguously with N (not O(1))
    print(f"     Linear fit d(sqrt(N_eff))/d(ln N) = {slope_sqrt:.5f} vs exact (4pi/3)/sqrt(Z_3(6)) = {pred_slope:.5f}")

    # Physical 3D dipole-dipole tensor v_j = T(r_j) p_0 in Fabry-Perot slab geometry (in-plane p_0 = e = x_hat)
    H_slab, R_perp = 8, 80
    xs_s = np.arange(-R_perp, R_perp + 1)
    zs_s = np.arange(-H_slab, H_slab + 1)
    Xs, Ys, Zs = np.meshgrid(xs_s, xs_s, zs_s, indexing="ij")
    R2s = Xs * Xs + Ys * Ys + Zs * Zs
    ms = (R2s > 0) & (Xs * Xs + Ys * Ys <= R_perp**2)
    rx, ry, rz = Xs[ms].astype(float), Ys[ms].astype(float), Zs[ms].astype(float)
    r2s = R2s[ms].astype(float)
    vx = 3.0 * rx * rx / r2s**2.5 - 1.0 / r2s**1.5
    vy = 3.0 * rx * ry / r2s**2.5
    vz = 3.0 * rx * rz / r2s**2.5
    sum_vx = float(np.sum(vx))
    sum_v2 = float(np.sum(vx * vx + vy * vy + vz * vz))
    N_slab = len(rx)
    asym_slab_pref = (4.0 * np.pi / 3.0)**2 / (2.0 * Z3_6)
    assert 0.5 < sum_vx**2 / sum_v2 < asym_slab_pref * 1.05
    # Direct Monte Carlo of E[N * f_bright] for correlated dipoles C_j = d_j.v_j, u_j = d_j.e_x in slab (H=6, R_perp=40)
    H_mc, Rp_mc = 6, 40
    xs_m = np.arange(-Rp_mc, Rp_mc + 1)
    zs_m = np.arange(-H_mc, H_mc + 1)
    Xm, Ym, Zm = np.meshgrid(xs_m, xs_m, zs_m, indexing="ij")
    R2m = Xm * Xm + Ym * Ym + Zm * Zm
    mm = (R2m > 0) & (Xm * Xm + Ym * Ym <= Rp_mc**2)
    rxm, rym, rzm = Xm[mm].astype(float), Ym[mm].astype(float), Zm[mm].astype(float)
    r2m = R2m[mm].astype(float)
    Vm = np.stack([3.0 * rxm * rxm / r2m**2.5 - 1.0 / r2m**1.5, 3.0 * rxm * rym / r2m**2.5, 3.0 * rxm * rzm / r2m**2.5], axis=1)
    N_mc_slab = len(rxm)
    rng_slab = np.random.default_rng(2027)
    nf_mc = np.empty(300)
    for it in range(300):
        dm = sample_S2(rng_slab, (N_mc_slab,))
        Cm = np.sum(dm * Vm, axis=1)
        um = dm[:, 0]
        nf_mc[it] = N_mc_slab * (np.dot(Cm, um)**2) / (np.dot(Cm, Cm) * np.dot(um, um))
    assert 0.5 < float(nf_mc.mean()) < 2.5
    print(f"     Physical 3D dipole-tensor slab (H={H_slab}, R_perp={R_perp}, N={N_slab}): "
          f"sum(v_x)={sum_vx:.3f} -> 4pi/3={4*np.pi/3:.3f}, coh_ratio=(sum v_x)^2/sum||v||^2={(sum_vx**2/sum_v2):.4f} -> {asym_slab_pref:.4f}")
    print(f"     Slab correlated-dipole MC (H={H_mc}, R_perp={Rp_mc}, N={N_mc_slab}, 300 trials): "
          f"E[N*f_B]={nf_mc.mean():.3f} +/- {nf_mc.std()/np.sqrt(len(nf_mc)):.3f} => E[f_B]=O(1/N)")

    # 3E. Inhomogeneous frequency disorder {w_j} + independent isotropic dipoles check
    print("\n[3E] Inhomogeneous frequency disorder w_j ~ N(860, 16.56^2) + independent isotropic dipoles:")
    for N_inh, n_rep in [(20, 300), (100, 200), (500, 60)]:
        rng = np.random.default_rng(999 + N_inh)
        sups = []
        for _ in range(n_rep):
            wj = rng.normal(W0_PTA, SIGMA_PTA, size=N_inh)
            C_i = np.ones(N_inh)
            u_i = rng.uniform(-1.0, 1.0, size=N_inh)
            eta_c2 = 100.0**2 / (2.0 * W0_PTA * np.sum(u_i**2))
            w = W0_PTA
            D0 = 1.0 / (wj**2 - w**2 - 1j * w * 20.0)
            sig_c = 2.0 * W0_PTA * eta_c2 * ((-w**2 - 1j * w * KAPPA_PTA) / (W0_PTA**2 - w**2 - 1j * w * KAPPA_PTA))
            D0u = D0 * u_i
            chi0 = np.dot(C_i, D0 * C_i)
            chi_c = chi0 - sig_c * (np.dot(C_i, D0u)**2) / (1.0 + sig_c * np.dot(u_i, D0u))
            sups.append(1.0 - np.imag(chi_c) / np.imag(chi0))
        sups = np.array(sups)
        assert sups.mean() < 1.6 / N_inh
        print(f"     N={N_inh:3d}: mean (1 - J_cav/J_0) = {sups.mean():.5f} +/- {sups.std()/np.sqrt(n_rep):.5f} (1/N = {1/N_inh:.5f})")
    print("     PASSED Suite 3.")


# ==============================================================================
# SUITE 4: Exact On-Resonance Asymptotics & Two-Point Lower Bound of VYH Bright Mode
# ==============================================================================
def J_bright_fn(w, wc, Om, w0=W0_PTA, gm=GAMMA_M_PTA, kappa=KAPPA_PTA):
    den_c = (wc**2 - w**2)**2 + (w * kappa)**2
    Rt = Om**2 * w**2 * (w**2 - wc**2 + kappa**2) / den_c
    Gb = gm + Om**2 * wc**2 * kappa / den_c
    return w0**2 * w * Gb / ((w0**2 - w**2 + Rt)**2 + (w * Gb)**2)


def suite_4_vyh_asymptotics() -> None:
    header("SUITE 4: ON-RESONANCE ASYMPTOTICS (1/Om^2 vs 1/Om^4) & TWO-POINT BOUND OF VYH")

    # 4A. Gaussian A_0 exact RWA asymptotic: I_G(Om) ~ w0 * [kappa/Om^2 + (4*(gm + 2*kappa)*sigma^2 - gm*kappa^2)/Om^4]
    print("[4A] Gaussian A_0 asymptotic I_G(Om) ~ w0*[kappa/Om^2 + (4*(gm+2*kap)*s^2 - gm*kap^2)/Om^4]:")
    for gm, kap, s in [(39.0, 28.0, SIGMA_PTA), (39.0, 10.0, SIGMA_PTA), (39.0, 1.0, SIGMA_PTA), (39.0, 0.01, SIGMA_PTA), (10.0, 28.0, SIGMA_PTA)]:
        c4_G = 4.0 * (gm + 2.0 * kap) * s**2 - gm * kap**2
        Om_cross = np.sqrt(c4_G / kap)
        exact_600, _ = integrate.quad(
            lambda x: J_bright_fn(W0_PTA + x, W0_PTA, 600.0, W0_PTA, gm, kap) * np.exp(-0.5 * (x / s)**2) / (np.sqrt(2.0 * np.pi) * s),
            -10.0 * s, 10.0 * s, limit=400, epsrel=1e-10
        )
        asym_600 = W0_PTA * (kap / 600.0**2 + c4_G / 600.0**4)
        ratio = exact_600 / asym_600
        assert abs(ratio - 1.0) < 0.025
        vals_mid = []
        for Om_m in [100.0, 150.0]:
            v, _ = integrate.quad(
                lambda x: J_bright_fn(W0_PTA + x, W0_PTA, Om_m, W0_PTA, gm, kap) * np.exp(-0.5 * (x / s)**2) / (np.sqrt(2.0 * np.pi) * s),
                -10.0 * s, 10.0 * s, limit=300, epsrel=1e-9
            )
            vals_mid.append(v)
        slope_mid = np.log(vals_mid[1] / vals_mid[0]) / np.log(150.0 / 100.0)
        print(f"     gm={gm:4.1f}, kap={kap:5.2f} (Om_x={Om_cross:7.1f} cm^-1): "
              f"slope[100,150]={slope_mid:+.3f} | Om=600 ratio exact/asym={ratio:.5f}")
        if kap <= 1.0:
            assert slope_mid < -3.8
    # Direct RWA subleading c4 check at w0 = 1e6 (verifies sign -gm*kap^2 at x=0 and +8*kap*s^2 cross-term)
    w0_rwa, Om_rwa = 1e6, 5000.0
    c4_x0 = (J_bright_fn(w0_rwa, w0_rwa, Om_rwa, w0_rwa, 39.0, 28.0) / w0_rwa - 28.0 / Om_rwa**2) * Om_rwa**4
    assert abs(c4_x0 - (-39.0 * 28.0**2)) / (39.0 * 28.0**2) < 5e-3
    ig_rwa, _ = integrate.quad(
        lambda x: J_bright_fn(w0_rwa + x, w0_rwa, Om_rwa, w0_rwa, 10.0, 28.0) * np.exp(-0.5 * (x / SIGMA_PTA)**2) / (np.sqrt(2.0 * np.pi) * SIGMA_PTA),
        -10.0 * SIGMA_PTA, 10.0 * SIGMA_PTA, limit=300, epsrel=1e-12
    )
    c4_rwa_obs = (ig_rwa / w0_rwa - 28.0 / Om_rwa**2) * Om_rwa**4
    c4_rwa_pred = 4.0 * (10.0 + 56.0) * SIGMA_PTA**2 - 10.0 * 28.0**2
    assert abs(c4_rwa_obs - c4_rwa_pred) / abs(c4_rwa_pred) < 1e-3
    print(f"     RWA c4 check (w0=1e6): x=0 gives {c4_x0:.1f} vs -gm*kap^2={-39*28**2:.1f}; "
          f"Gauss(gm=10,kap=28) gives {c4_rwa_obs:.1f} vs {c4_rwa_pred:.1f}")

    # 4B. Lorentzian A_0 exact asymptotic: I_L(Om) ~ w0 * (kappa + 2*g0) / Om^2
    print("\n[4B] Lorentzian A_0 asymptotic I_L(Om) ~ w0*(kappa + 2*g0)/Om^2 (g0 = 19.5 cm^-1):")
    g0 = 19.5
    for kap in [28.0, 1.0, 0.01]:
        exact_400, _ = integrate.quad(
            lambda x: J_bright_fn(W0_PTA + x, W0_PTA, 400.0, W0_PTA, 39.0, kap) * (g0 / np.pi) / (x**2 + g0**2),
            -850.0, 2000.0, points=[-200.0, 0.0, 200.0], limit=400, epsrel=1e-9
        )
        asym_400 = W0_PTA * (kap + 2.0 * g0) / 400.0**2
        ratio = exact_400 / asym_400
        assert abs(ratio - 1.0) < 0.03
        print(f"     kap={kap:5.2f}: Om=400 exact={exact_400:.6e}, asym={asym_400:.6e}, ratio={ratio:.5f}")

    # 4C. Exact two-point lower bound for floored Lorentzian-denominator VYH curves
    om1, y1, om2, y2_obs = 55.0, K_THOMAS2020[0], 97.0, K_THOMAS2020[-1]
    lb_97 = y1 / (y1 + (1.0 - y1) * (om2 / om1)**2)
    us = np.linspace(1e-4, y1, 5000)
    f97_vals = y1 - us * (1.0 - y1) * ((om2 / om1)**2 - 1.0) / (us + (om2 / om1)**2 * (1.0 - us))
    assert abs(float(np.min(f97_vals)) - lb_97) < 1e-12
    assert lb_97 > y2_obs + 0.15
    print(f"\n[4C] Two-point Lorentzian-VYH lower bound: f(55)={y1} => f(97) >= {lb_97:.4f} (observed: {y2_obs:.4f}, gap={lb_97-y2_obs:.4f})")
    print("     PASSED Suite 4.")


# ==============================================================================
# SUITE 5: Published PTA Data Re-Analysis & Detuning-Tolerance Diagnostic
# ==============================================================================
def suite_5_data_and_detuning() -> dict:
    header("SUITE 5: PUBLISHED PTA DATA RE-ANALYSIS & DETUNING-TOLERANCE DIAGNOSTIC")

    om_fine = np.linspace(0.0, 280.0, 561)
    den0, _ = integrate.quad(
        lambda x: J_bright_fn(W0_PTA + x, W0_PTA, 0.0) * np.exp(-0.5 * (x / SIGMA_PTA)**2) / (np.sqrt(2.0 * np.pi) * SIGMA_PTA),
        -10.0 * SIGMA_PTA, 10.0 * SIGMA_PTA, limit=200
    )
    rG_fine = np.ones_like(om_fine)
    for i, om in enumerate(om_fine):
        if om > 0.0:
            num, _ = integrate.quad(
                lambda x: J_bright_fn(W0_PTA + x, W0_PTA, om) * np.exp(-0.5 * (x / SIGMA_PTA)**2) / (np.sqrt(2.0 * np.pi) * SIGMA_PTA),
                -10.0 * SIGMA_PTA, 10.0 * SIGMA_PTA, limit=200
            )
            rG_fine[i] = num / den0
    rG = lambda arr: np.interp(arr, om_fine, rG_fine)

    l_th = np.log(K_THOMAS2020)
    l_m2 = np.log(K_MMVH_FIG2B)

    def fit_all(om, y):
        ly = np.log(y)
        out = {}
        out["M0: Null (k/k0 = 1)"] = (0, np.ones_like(om), [])
        om0 = optimize.minimize_scalar(lambda z: np.sum((ly - np.minimum(0.0, 2.0*np.log(z/om)))**2), bounds=(1.0, 120.0), method="bounded").x
        out["P2: min(1, (Om0/Om)^2)"] = (1, np.minimum(1.0, (om0 / om)**2), [om0])
        c0_g = optimize.minimize_scalar(lambda c0: np.sum((ly - np.log(c0 + (1.0 - c0)*rG(om)))**2), bounds=(0.0, 0.999), method="bounded").x
        out["VG: Exact PTA-Gauss VYH"] = (1, c0_g + (1.0 - c0_g) * rG(om), [c0_g])
        a_cu = max(0.0, float(-np.sum(ly * om**2) / np.sum(om**4)))
        out["CU: Unthresh exp(-a*Om^2)"] = (1, np.exp(-a_cu * om**2), [a_cu])
        x_p = W0_PTA / KBT_298
        best52 = (np.inf, None, None)
        for d0 in np.linspace(0.5, 5.0, 4501):
            om_c = np.sqrt((4.0/3.0) * d0 * (W0_PTA + KBT_298))
            a52 = 3.0 * np.sqrt(np.exp(-x_p)) / (4.0 * KBT_298 * d0)
            yh = np.where(om > om_c, np.exp(-a52 * om**2), 1.0)
            rss = float(np.sum((ly - np.log(yh))**2))
            if rss < best52[0]:
                best52 = (rss, yh, [d0, om_c])
        out["C52: MMVH Eq.52 (enforced)"] = (1, best52[1], best52[2])
        p43 = om**(4.0 / 3.0)
        a_43 = max(0.0, float(-np.sum(ly * p43) / np.sum(p43**2)))
        out["S43: Interm exp(-a*Om^4/3)"] = (1, np.exp(-a_43 * p43), [a_43])
        best_vl = (np.inf, None, None)
        for c0_0 in [0.0, 0.1, 0.2]:
            for lb_0 in [-9.0, -7.0]:
                res = optimize.minimize(
                    lambda p: np.sum((ly - np.log(p[0] + (1.0 - p[0]) / (1.0 + np.exp(p[1]) * om**2)))**2),
                    [c0_0, lb_0], bounds=[(0.0, 0.999), (-16.0, -2.0)]
                )
                if res.fun < best_vl[0]:
                    c0_v, b_v = float(res.x[0]), float(np.exp(res.x[1]))
                    best_vl = (res.fun, c0_v + (1.0 - c0_v) / (1.0 + b_v * om**2), [c0_v, b_v])
        out["VL: c0+(1-c0)/(1+b*Om^2)"] = (2, best_vl[1], best_vl[2])
        a_lin = max(0.0, float(-np.sum(ly * om) / np.sum(om**2)))
        out["M3: Linear dG exp(-a*Om)"] = (1, np.exp(-a_lin * om), [a_lin])
        return out

    fits_th = fit_all(OM_THOMAS2020, K_THOMAS2020)
    fits_m2 = fit_all(OM_THOMAS2020, K_MMVH_FIG2B)
    print("[5A] Log-space MLE fits on Thomas (2020) Fig. 3D [and MMVH Fig. 2b robustness check]:")
    for nm in fits_th:
        kp, yh, pars = fits_th[nm]
        _, yh2, _ = fits_m2[nm]
        rmse = float(np.sqrt(np.mean((K_THOMAS2020 - yh)**2)))
        lrmse = float(np.sqrt(np.mean((l_th - np.log(yh))**2)))
        lrmse2 = float(np.sqrt(np.mean((l_m2 - np.log(yh2))**2)))
        bic10 = float(np.sum(((l_th - np.log(yh)) / 0.10)**2) + kp * np.log(len(OM_THOMAS2020)))
        print(f"     {nm:28s} | RMSE={rmse:.4f} | logRMSE={lrmse*100:5.2f}% [{lrmse2*100:5.2f}%] | BIC(10%)={bic10:6.2f} | pars={[round(float(x), 6) for x in pars]}")

    om0_ref = fits_th["P2: min(1, (Om0/Om)^2)"][2][0]
    c0_ref = fits_th["VG: Exact PTA-Gauss VYH"][2][0]
    a_ref = fits_th["CU: Unthresh exp(-a*Om^2)"][2][0]
    b_vl_ref = fits_th["VL: c0+(1-c0)/(1+b*Om^2)"][2][1]
    print("\n[5B] Out-of-sample extrapolation from Thomas (2020) to opened Thomas (2016) benchmark:")
    for om_p, y_obs, desc in [(114.0, 1.0 / 5.5, "Thomas 2016 (3.37M)")]:
        p_p2 = (om0_ref / om_p)**2
        p_vg = c0_ref + (1.0 - c0_ref) * float(rG(om_p))
        p_cu = float(np.exp(-a_ref * om_p**2))
        p_vl = 1.0 / (1.0 + b_vl_ref * om_p**2)
        print(f"     {desc:22s} (Om={om_p:5.1f}, obs={y_obs:.4f}): "
              f"P2={p_p2:.4f}, VG={p_vg:.4f}, Cond={p_cu:.4f}, VL={p_vl:.4f}")
        assert abs(p_vg - y_obs) / y_obs < 0.07
        assert (y_obs - p_cu) / y_obs > 0.25

    ln_k_97 = 3.0 * 97.0**2 * np.sqrt(np.exp(-W0_PTA / KBT_298)) / (4.0 * KBT_298 * 3.0)
    sd_mmvh_5 = 0.05 * 3.0 / ln_k_97
    sd_mmvh_10 = 0.10 * 3.0 / ln_k_97

    def k_vyh_det(delta):
        wc = W0_PTA - delta
        num, _ = integrate.quad(
            lambda x: J_bright_fn(W0_PTA + x, wc, 97.0) * np.exp(-0.5 * (x / SIGMA_PTA)**2) / (np.sqrt(2.0 * np.pi) * SIGMA_PTA),
            -10.0 * SIGMA_PTA, 10.0 * SIGMA_PTA, limit=200
        )
        return c0_ref + (1.0 - c0_ref) * (num / den0)

    k_res = k_vyh_det(0.0)
    d5_red  = float(optimize.brentq(lambda d: np.log(k_vyh_det(+d) / k_res) - 0.05, 0.1, 80.0))
    d5_blue = float(optimize.brentq(lambda d: np.log(k_vyh_det(-d) / k_res) - 0.05, 0.1, 80.0))
    d10_red = float(optimize.brentq(lambda d: np.log(k_vyh_det(+d) / k_res) - 0.10, 0.1, 80.0))
    d10_blue = float(optimize.brentq(lambda d: np.log(k_vyh_det(-d) / k_res) - 0.10, 0.1, 80.0))
    assert d5_blue / sd_mmvh_5 > 80.0
    print(f"\n[5C] Detuning tolerance at Om_R^exp = 97 cm^-1 (for <= 5% / <= 10% rate error):")
    print(f"     MMVH Eq.(46) (|d0|=3): sigma_delta <= {sd_mmvh_5:.3f} cm^-1 (5%) / {sd_mmvh_10:.3f} cm^-1 (10%)")
    print(f"     VYH Gaussian (res)   : |delta|     <= {d5_blue:.2f} (blue) / {d5_red:.2f} (red) cm^-1 (5%); "
          f"{d10_blue:.2f} / {d10_red:.2f} cm^-1 (10%)")
    print(f"     Tolerance contrast   : {d5_blue/sd_mmvh_5:.1f}x to {d5_red/sd_mmvh_5:.1f}x")
    print("     PASSED Suite 5.")
    return dict(rG=rG, den0=den0, om0_ref=om0_ref, c0_ref=c0_ref, a_ref=a_ref)


# ==============================================================================
# SUITE 6: Exact Minimax Experimental-Design & Model-Separability Bounds
# ==============================================================================
def suite_6_separability(ctx: dict) -> None:
    header("SUITE 6: MINIMAX EXPERIMENTAL-DESIGN & SEPARABILITY BOUNDS")
    rG = ctx["rG"]
    om0_ref = ctx["om0_ref"]
    c0_ref = ctx["c0_ref"]
    a_ref = ctx["a_ref"]

    def fit_CT(om, ly):
        cands = sorted(set([0.0] + [float(o) for o in om if o <= 60.0] + [60.0]))
        best = np.inf
        for om_c in cands:
            for mask in (om > om_c, om >= om_c):
                if np.any(mask):
                    a = max(0.0, float(-np.sum(ly[mask] * om[mask]**2) / np.sum(om[mask]**4)))
                    lh = np.where(mask, -a * om**2, 0.0)
                else:
                    lh = np.zeros_like(ly)
                best = min(best, float(np.sum((ly - lh)**2)))
        return best

    def fit_VL(om, ly):
        best = np.inf
        for c0_0 in (0.0, 0.05, 0.15):
            for lb_0 in (-9.0, -7.0):
                res = optimize.minimize(
                    lambda p: np.sum((ly - np.log(p[0] + (1.0 - p[0]) / (1.0 + np.exp(p[1]) * om**2)))**2),
                    [c0_0, lb_0], bounds=[(0.0, 0.999), (-16.0, -2.0)]
                )
                best = min(best, float(res.fun))
        return best

    def fit_P2(om, ly):
        res = optimize.minimize_scalar(lambda z: np.sum((ly - np.minimum(0.0, 2.0 * np.log(z / om)))**2),
                                       bounds=(1.0, 150.0), method="bounded")
        return float(res.fun)

    def fit_CU(om, ly):
        a = max(0.0, float(-np.sum(ly * om**2) / np.sum(om**4)))
        return float(np.sum((ly + a * om**2)**2))

    print("[6A] Minimax GLRT SNR (Delta chi at sigma_ln_k = 10%):")
    grids = [
        ("Thomas 2020 [55,97] M=6",  OM_THOMAS2020),
        ("Published [55,115] M=8",   np.linspace(55.0, 115.0, 8)),
        ("Published [55,115] M=10",  np.linspace(55.0, 115.0, 10)),
        ("Extend down [25,115] M=10", np.linspace(25.0, 115.0, 10)),
        ("Extend up [55,150] M=10",  np.linspace(55.0, 150.0, 10)),
        ("Extend up [55,200] M=10",  np.linspace(55.0, 200.0, 10)),
        ("Extend both [25,175] M=10", np.linspace(25.0, 175.0, 10)),
    ]
    for desc, g in grids:
        l_VG = np.log(c0_ref + (1.0 - c0_ref) * rG(g))
        l_P2 = np.minimum(0.0, 2.0 * np.log(om0_ref / g))
        l_CT = np.where(g > 50.0, -a_ref * g**2, 0.0)
        s1 = np.sqrt(fit_CT(g, l_VG)) / 0.10
        s2 = np.sqrt(fit_CT(g, l_P2)) / 0.10
        s3 = np.sqrt(fit_P2(g, l_CT)) / 0.10
        s4 = np.sqrt(fit_VL(g, l_CT)) / 0.10
        s_th = np.sqrt(fit_CU(g, l_CT)) / 0.10
        print(f"     {desc:26s} | VG vs CT={s1:5.2f} | P2 vs CT={s2:5.2f} | CT vs P2={s3:5.2f} | "
              f"CT vs VL={s4:5.2f} | Thresh vs Unth={s_th:4.2f}")
        if desc.startswith("Thomas 2020"):
            assert max(s1, s2, s3) < 2.0
        if desc.startswith("Published [55,115] M=10"):
            assert s_th < 1e-12 and min(s2, s3) < 4.0

    print("\n[6B] Minimum upper splitting Om_max (cm^-1) for symmetric P2 (1/Om^2) vs CT (thresh exp(-a*Om^2)):")
    for M in [6, 10, 15]:
        row = []
        for sig in [0.05, 0.10, 0.15]:
            om3 = om5 = None
            for om_max in range(95, 241):
                g = np.linspace(55.0, float(om_max), M)
                l_p2 = np.minimum(0.0, 2.0 * np.log(om0_ref / g))
                l_ct = np.where(g > 50.0, -a_ref * g**2, 0.0)
                s_min = min(np.sqrt(fit_CT(g, l_p2)), np.sqrt(fit_P2(g, l_ct))) / sig
                if om3 is None and s_min >= 3.0:
                    om3 = om_max
                if om5 is None and s_min >= 5.0:
                    om5 = om_max
                    break
            assert om3 is not None and om5 is not None and om5 >= om3
            row.append(f"sig={int(sig*100):2d}%: {om3:3d}/{om5:3d}")
        print(f"     M={M:2d} (3s/5s, Om_min=55):  " + "  |  ".join(row))

    print("\n[6C] Minimum Om_max (cm^-1) to resolve nonzero floor c0=k_D/k_0 in VG vs unfloored 1/Om^2 (M=10, sig=10%):")
    for c0_t in [0.05, 0.10, 0.15]:
        om5 = None
        for om_max in range(95, 281):
            g = np.linspace(55.0, float(om_max), 10)
            ly = np.log(c0_t + (1.0 - c0_t) * rG(g))
            if np.sqrt(fit_P2(g, ly)) / 0.10 >= 5.0:
                om5 = om_max
                break
        assert om5 is not None
        print(f"     floor c0 = {c0_t:.2f} -> 5-sigma requires Om_max >= {om5} cm^-1")

    # 6D. Detuning-jitter nuisance propagation (delta ~ N(0, sig_d^2)) into VG vs CT 5-sigma Om_max
    den0 = ctx["den0"]
    gh_x, gh_w = np.polynomial.hermite.hermgauss(41)
    gh_x = gh_x * np.sqrt(2.0)
    gh_w = gh_w / np.sqrt(np.pi)
    gh_d, gh_dw = np.polynomial.hermite.hermgauss(21)
    gh_d = gh_d * np.sqrt(2.0)
    gh_dw = gh_dw / np.sqrt(np.pi)

    def rG_det(om_val, delta_val):
        ws = W0_PTA + SIGMA_PTA * gh_x
        return float(np.sum(gh_w * J_bright_fn(ws, W0_PTA - delta_val, om_val)) / den0)

    assert abs(rG_det(97.0, 0.0) - float(rG(97.0))) < 1e-6

    def vg_jitter_stats(om_arr, sig_d, c0_val=c0_ref):
        means = np.empty_like(om_arr)
        stds = np.empty_like(om_arr)
        for i, om_val in enumerate(om_arr):
            if sig_d == 0.0:
                means[i] = np.log(c0_val + (1.0 - c0_val) * rG_det(om_val, 0.0))
                stds[i] = 0.0
            else:
                lk = np.array([np.log(c0_val + (1.0 - c0_val) * rG_det(om_val, sig_d * z)) for z in gh_d])
                m = float(np.sum(gh_dw * lk))
                s = float(np.sqrt(max(0.0, np.sum(gh_dw * (lk - m)**2))))
                means[i] = m
                stds[i] = s
        return means, stds

    def fit_CT_w(om, ly, w_inv):
        cands = sorted(set([0.0] + [float(o) for o in om if o <= 60.0] + [60.0]))
        best = np.inf
        for om_c in cands:
            for mask in (om > om_c, om >= om_c):
                if np.any(mask):
                    a = max(0.0, float(-np.sum(w_inv[mask] * ly[mask] * om[mask]**2) / np.sum(w_inv[mask] * om[mask]**4)))
                    lh = np.where(mask, -a * om**2, 0.0)
                else:
                    lh = np.zeros_like(ly)
                best = min(best, float(np.sum(w_inv * (ly - lh)**2)))
        return best

    print("\n[6D] Detuning-jitter nuisance propagation (delta ~ N(0, sig_d^2), M=10, sig_ln_k=10%):")
    g150 = np.linspace(55.0, 150.0, 10)
    r0_g150 = np.array([rG_det(o, 0.0) for o in g150])
    m0_150, _ = vg_jitter_stats(np.array([150.0]), 0.0)
    prev_om5 = 0
    for sig_d in [0.0, 2.0, 5.0, 10.0, 15.0, 20.0]:
        md_150, sd_150 = vg_jitter_stats(np.array([150.0]), sig_d)
        bias_pct = (np.exp(md_150[0] - m0_150[0]) - 1.0) * 100.0
        m_c0, _ = vg_jitter_stats(g150, sig_d, c0_val=0.0)
        c0_app = float(optimize.minimize_scalar(
            lambda c: float(np.sum((m_c0 - np.log(c + (1.0 - c) * r0_g150))**2)),
            bounds=(0.0, 0.5), method="bounded"
        ).x)
        om5 = None
        for om_max in range(95, 221):
            g = np.linspace(55.0, float(om_max), 10)
            ly, s_det = vg_jitter_stats(g, sig_d, c0_val=c0_ref)
            w_inv = 1.0 / (0.10**2 + s_det**2)
            if np.sqrt(fit_CT_w(g, ly, w_inv)) >= 5.0:
                om5 = om_max
                break
        assert om5 is not None and om5 >= prev_om5
        prev_om5 = om5
        print(f"     sig_d={sig_d:4.1f} cm^-1 | bias(150)={bias_pct:+5.2f}%, std_det(150)={sd_150[0]*100:5.2f}% | "
              f"c0_app(true 0)={c0_app:.4f} | 5s VG-vs-CT Om_max={om5} cm^-1")
    print("     PASSED Suite 6.")


def main() -> None:
    t0 = time.perf_counter()
    suite_1_tc_nogo()
    suite_2_mmvh_internal()
    suite_3_vyh_dilution()
    suite_4_vyh_asymptotics()
    ctx = suite_5_data_and_detuning()
    suite_6_separability(ctx)
    elapsed = time.perf_counter() - t0
    header(f"ALL 6 VERIFICATION SUITES PASSED (runtime: {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
