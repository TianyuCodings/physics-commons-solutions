#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-008185 (PC-8185):
On-resonance scaling of thermal rate suppression under vibrational strong coupling.

Uses Python 3 standard library, numpy, and scipy only (no numba, no network calls).
Reproduces all theorems, exact diagonalizations, asymptotic scalings, published-data
re-analyses, and minimax experimental-design bounds reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy import integrate, optimize, linalg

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
    # Verify strict convexity of Landau free energy Phi(x=y^2) for PTA at T=298.15 K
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
        # Exact TC lower bound: w_min = w[0], Om_R = 50 -> E1 >= w_-(w_min)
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
    assert bcs_res[1.0][2] < 0.05 and bcs_res[1.0][3] > bcs_res[1.0][4], "Negligible gap (<0.05 cm^-1) at eps=1.0"
    assert bcs_res[0.01][3] < bcs_res[0.01][4] - 4e4, "MMVH BCS violates H_TC lower bound at eps=0.01"
    assert bcs_res[0.001][2] > 5.0 * bcs_res[0.01][2], "Gap diverges as 1/eps"

    # Verify N-independence of collective SW parameter Lambda_coll(eps=0.01)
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

    # Enforce Heaviside step in Eq. (52) on Thomas 2020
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
    print(f"     Best Eq. (52) WITH threshold enforced: |d0|={best_eq52[1]:.3f} cm^-1, RMSE={best_eq52[0]:.4f}")
    assert best_eq52[0] > 0.095

    # 2D. Exact on-resonance Eq. (51) stretched-exponential Omega^(4/3) Laplace asymptotics
    def mmvh_eq51(Om_exp):
        def f(x):
            if abs(x) < 1e-12:
                return 0.0
            arg = 3.0 * Om_exp**2 * np.sqrt(np.exp(-(W0_PTA + x) / KBT_298)) / (4.0 * KBT_298 * abs(x))
            return 0.0 if arg > 700.0 else np.exp(-0.5 * (x / SIGMA_PTA)**2 - arg) / (np.sqrt(2.0 * np.pi) * SIGMA_PTA)
        vp, _ = integrate.quad(f, 0.0, 10.0 * SIGMA_PTA, limit=200, epsrel=1e-10)
        vm, _ = integrate.quad(f, -10.0 * SIGMA_PTA, 0.0, limit=200, epsrel=1e-10)
        return vp + vm

    oms51 = np.array([25.0, 55.0, 97.0, 200.0, 400.0])
    v51 = np.array([mmvh_eq51(o) for o in oms51])
    exps51 = np.diff(np.log(-np.log(v51))) / np.diff(np.log(oms51))
    c0_51 = 3.0 * np.sqrt(np.exp(-x_pta)) / (4.0 * KBT_298)
    lap400 = (2.0 / np.sqrt(3.0)) * np.exp(-1.5 * (c0_51 * 400.0**2 / SIGMA_PTA)**(2.0 / 3.0))
    assert 1.33 < exps51[-1] < 1.45 and abs(v51[-1] / lap400 - 1.0) < 0.02
    print(f"\n[2D] MMVH Eq. (51) at exact resonance wc=w0=860 cm^-1 (sigma={SIGMA_PTA:.2f} cm^-1):")
    print(f"     k/k0 at Om={[float(x) for x in oms51]}: {[round(float(x), 5) for x in v51]}")
    print(f"     Effective exponent p in -ln(k/k0) ~ Om^p: {[round(float(x), 4) for x in exps51]} -> exact 4/3 = 1.3333")
    print(f"     Laplace check at Om=400: exact={v51[-1]:.6e}, Laplace={lap400:.6e}, ratio={v51[-1]/lap400:.4f}")
    print("     PASSED Suite 2.")


# ==============================================================================
# SUITE 3: Exact Bright-Dark Decomposition & 1/N Dilution of Vega-Ying-Huo (2025)
# ==============================================================================
def suite_3_vyh_dilution() -> None:
    header("SUITE 3: EXACT SHERMAN-MORRISON BRIGHT-DARK THEOREM & 1/N DILUTION (VYH 2025)")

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

    # 3B. Exact finite-N isotropic identity E[f_B] = 1/N for arbitrary {C_j}
    rng = np.random.default_rng(12345)
    print("\n[3B] Finite-N isotropic dilution identity E[f_bright] = 1/N (40,000 trials each):")
    for N_mc in [10, 50, 200]:
        u = rng.uniform(-1.0, 1.0, size=(40000, N_mc))
        un2 = np.sum(u**2, axis=1)
        for pname, Cvec in [
            ("uniform C_j=1", np.ones(N_mc)),
            ("local C=e_1", np.eye(1, N_mc)[0]),
            ("dipolar 1/j^3", 1.0 / np.arange(1, N_mc + 1)**3),
        ]:
            fB = (u @ Cvec)**2 / (np.sum(Cvec**2) * un2)
            se = fB.std() / np.sqrt(len(fB))
            assert abs(fB.mean() - 1.0 / N_mc) < 4.0 * se
            print(f"     N={N_mc:3d}, {pname:14s}: E[f_B]={fB.mean():.5f} +/- {se:.5f} (exact 1/N={1/N_mc:.5f})")

    # 3C. Inhomogeneous frequency disorder {w_j} + isotropic dipoles check
    print("\n[3C] Inhomogeneous frequency disorder w_j ~ N(860, 16.56^2) + isotropic dipoles:")
    for N_inh, n_rep in [(20, 300), (100, 200), (500, 60)]:
        rng = np.random.default_rng(999 + N_inh)
        sups = []
        for _ in range(n_rep):
            wj = rng.normal(W0_PTA, SIGMA_PTA, size=N_inh)
            C = np.ones(N_inh)
            u = rng.uniform(-1.0, 1.0, size=N_inh)
            eta_c2 = 100.0**2 / (2.0 * W0_PTA * np.sum(u**2))
            w = W0_PTA
            D0 = 1.0 / (wj**2 - w**2 - 1j * w * 20.0)
            sig_c = 2.0 * W0_PTA * eta_c2 * ((-w**2 - 1j * w * KAPPA_PTA) / (W0_PTA**2 - w**2 - 1j * w * KAPPA_PTA))
            D0u = D0 * u
            chi0 = np.dot(C, D0 * C)
            chi_c = chi0 - sig_c * (np.dot(C, D0u)**2) / (1.0 + sig_c * np.dot(u, D0u))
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
    header("SUITE 4: EXACT ASYMPTOTICS (1/Om^2 vs 1/Om^4) & TWO-POINT BOUND OF VYH")

    # 4A. Gaussian A_0 exact asymptotic: I_G(Om) ~ w0 * [kappa/Om^2 + gm*(4*sigma^2 + kappa^2)/Om^4]
    print("[4A] Gaussian A_0 asymptotic I_G(Om) ~ w0*[kappa/Om^2 + gm*(4*s^2+kappa^2)/Om^4]:")
    for gm, kap, s in [(39.0, 28.0, SIGMA_PTA), (39.0, 1.0, SIGMA_PTA), (39.0, 0.01, SIGMA_PTA)]:
        Om_cross = np.sqrt(gm * (4.0 * s**2 + kap**2) / kap)
        exact_600, _ = integrate.quad(
            lambda x: J_bright_fn(W0_PTA + x, W0_PTA, 600.0, W0_PTA, gm, kap) * np.exp(-0.5 * (x / s)**2) / (np.sqrt(2.0 * np.pi) * s),
            -10.0 * s, 10.0 * s, limit=400, epsrel=1e-10
        )
        asym_600 = W0_PTA * (kap / 600.0**2 + gm * (4.0 * s**2 + kap**2) / 600.0**4)
        ratio = exact_600 / asym_600
        assert abs(ratio - 1.0) < 0.025
        # Check intermediate slope at [100, 150] cm^-1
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
    # f(Om) = c0 + (1-c0)/(1 + b*Om^2), c0 >= 0, b >= 0, f(Om1) = y1 => f(Om2) >= y1 / (y1 + (1-y1)*(Om2/Om1)^2)
    om1, y1, om2, y2_obs = 55.0, K_THOMAS2020[0], 97.0, K_THOMAS2020[-1]
    lb_97 = y1 / (y1 + (1.0 - y1) * (om2 / om1)**2)
    # Numerically verify by minimizing f(97) over all (c0, b) with f(55) = y1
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

    # Precompute exact PTA Gaussian-broadened VYH curve r_G(Om)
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

    # Fit all models in log-space (multiplicative kinetic error) on Thomas 2020
    l_th = np.log(K_THOMAS2020)
    l_m2 = np.log(K_MMVH_FIG2B)

    def fit_all(om, y):
        ly = np.log(y)
        out = {}
        # M0: Null
        out["M0: Null (k/k0 = 1)"] = (0, np.ones_like(om), [])
        # P2: Pure strong-splitting 1/Om^2 clamped at 1: min(1, (Om0/Om)^2)
        om0 = optimize.minimize_scalar(lambda z: np.sum((ly - np.minimum(0.0, 2.0*np.log(z/om)))**2), bounds=(1.0, 120.0), method="bounded").x
        out["P2: min(1, (Om0/Om)^2)"] = (1, np.minimum(1.0, (om0 / om)**2), [om0])
        # VG: Exact PTA-Gaussian VYH c0 + (1-c0)*rG(Om)
        c0_g = optimize.minimize_scalar(lambda c0: np.sum((ly - np.log(c0 + (1.0 - c0)*rG(om)))**2), bounds=(0.0, 0.999), method="bounded").x
        out["VG: Exact PTA-Gauss VYH"] = (1, c0_g + (1.0 - c0_g) * rG(om), [c0_g])
        # CU: Unthresholded Cond exp(-a*Om^2)
        a_cu = max(0.0, float(-np.sum(ly * om**2) / np.sum(om**4)))
        out["CU: Unthresh exp(-a*Om^2)"] = (1, np.exp(-a_cu * om**2), [a_cu])
        # C52: MMVH Eq. (52) WITH Heaviside threshold enforced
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
        # S43: On-resonance broadened Eq. (51) exp(-a*Om^(4/3))
        p43 = om**(4.0 / 3.0)
        a_43 = max(0.0, float(-np.sum(ly * p43) / np.sum(p43**2)))
        out["S43: On-res exp(-a*Om^4/3)"] = (1, np.exp(-a_43 * p43), [a_43])
        # VL: Floored Lorentzian VYH c0 + (1-c0)/(1 + b*Om^2)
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
        # M3: Linear barrier exp(-alpha*Om)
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

    # Extrapolation to RSC Adv. (2026) (3 M FSR: 1/5.1 = 0.1961 at ~110.2 cm^-1) & Thomas (2016) (3.37 M: 1/5.5 = 0.1818 at 114 cm^-1)
    om0_ref = fits_th["P2: min(1, (Om0/Om)^2)"][2][0]
    c0_ref = fits_th["VG: Exact PTA-Gauss VYH"][2][0]
    a_ref = fits_th["CU: Unthresh exp(-a*Om^2)"][2][0]
    b_vl_ref = fits_th["VL: c0+(1-c0)/(1+b*Om^2)"][2][1]
    print("\n[5B] Out-of-sample extrapolation from Thomas (2020) to higher-splitting benchmarks:")
    for om_p, y_obs, desc in [(110.2, 1.0 / 5.1, "RSC Adv 2026 (3M FSR)"), (114.0, 1.0 / 5.5, "Thomas 2016 (3.37M)")]:
        p_p2 = (om0_ref / om_p)**2
        p_vg = c0_ref + (1.0 - c0_ref) * float(rG(om_p))
        p_cu = float(np.exp(-a_ref * om_p**2))
        p_vl = 1.0 / (1.0 + b_vl_ref * om_p**2)
        print(f"     {desc:22s} (Om={om_p:5.1f}, obs={y_obs:.4f}): "
              f"P2={p_p2:.4f}, VG={p_vg:.4f}, Cond={p_cu:.4f}, VL={p_vl:.4f}")
        assert abs(p_vg - y_obs) / y_obs < 0.07
        assert (y_obs - p_cu) / y_obs > 0.25

    # 5C. Detuning tolerance comparison at Om_R^exp = 97 cm^-1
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
    return dict(rG=rG, om0_ref=om0_ref, c0_ref=c0_ref, a_ref=a_ref)


# ==============================================================================
# SUITE 6: Exact Minimax Experimental-Design & Model-Separability Bounds
# ==============================================================================
def suite_6_separability(ctx: dict) -> None:
    header("SUITE 6: EXACT MINIMAX EXPERIMENTAL-DESIGN & SEPARABILITY BOUNDS")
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

    # 6A. SNR on published grids vs extended grids at sigma_ln_k = 10%
    print("[6A] Exact minimax GLRT SNR (Delta chi at sigma_ln_k = 10%):")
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
            assert max(s1, s2, s3) < 2.0, "Thomas 2020 cannot separate P2/VG from CT at >= 2 sigma (10% err)"
        if desc.startswith("Published [55,115] M=10"):
            assert s_th < 1e-12, "No sub-threshold sensitivity when Om_min >= 55"
            assert min(s2, s3) < 4.0

    # 6B. Exact minimum Om_max table for symmetric 3-sigma and 5-sigma separation (P2 vs CT)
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

    # 6C. Minimum Om_max to detect a nonzero rate floor c0 = k_D/k_0 vs unfloored 1/Om^2 (M=10, Om_min=55, sig=10%)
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
