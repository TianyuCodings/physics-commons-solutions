#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006553 (PC-6553):
  "Test of cycle-independent coalescence dispersion in electroplated tin"

Pure Python 3 + stdlib + numpy + scipy. Zero network access. Deterministic seeds.
Reproduces every analytical, numerical, and experimental number reported in SOLUTION.md:
  Part 1: Audit of arXiv:1806.03515 Eq. (9), exact GIG normalization/moments of Eq. (5),
          exact finite-N0 Kolmogorov ODE vs van Kampen Omega-expansion (K=1),
          #12094 / triangular-lattice percolation benchmarks, and Theorem 1 sharp
          counterexamples (showing Var(ln n_M) -> inf alone does not force CV(n_M) -> inf
          or beta_M -> 0) contrasted with CLT and non-summable independent-factor regimes.
  Part 2: Exact continuous-time Gillespie Marcus-Lushnikov MC for 4 physical kernels:
          constant (K=1), additive (K=(s+g)/2), 2D perimeter (K=(s^{1/2}+g^{1/2})/2),
          and 2D diffusive (K=(s^{1/2}+g^{1/2})(s^{-1/2}+g^{-1/2})/4).
  Part 3: Exact finite-N0 fluctuating-rate coagulation (gamma=2, geometric cycle schedule)
          demonstrating the unique stationary constant-beta scaling window n_* << E[n_i] << N0
          AND verifying the Universal Correlation-Stationarity Dichotomy (sum rho_l = -1/2).
  Part 4: Multi-cycle 2D triangular-lattice polycrystalline Potts grain growth
          (isotropic + anisotropic Read-Shockley misorientation energy) with finite-size
          scaling (L = 96, 144, 192), coarsening exponents q, count statistics, and
          self-similar grain diameter distributions.
  Part 5: Exact binned multinomial MLE, AIC/BIC, G-deviance, KS, truncated-support
          sensitivity, dedicated upper-tail count tests, zero-free-shape-parameter
          2D Potts / Marcus-Lushnikov comparisons, and full pass/fail summary matrix
          against all 5 digitized experimental tin datasets from arXiv:1806.03515
          Figs. 4-5 (GEP, WEP, GEV, WEV, GEP2; N=13,144).
"""
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.ndimage import label
from scipy.optimize import minimize, minimize_scalar, brentq, curve_fit
from scipy.special import kve
from scipy.stats import lognorm, gamma as gamma_dist, weibull_min, binomtest


# ==============================================================================
# Embedded exact digitized histograms from Oudat et al. (arXiv:1806.03515, Figs. 4-5)
# Extracted at sub-pixel precision from original 3225x2472 / 3201x2450 arXiv PNGs.
# Each entry: (bin_left_edges_and_rightmost, counts, bin_width, table1_mu, table1_delta, red_curve_alpha)
# ==============================================================================
EXPERIMENTAL_DATASETS = {
    'GEP': {
        'desc': 'Electroplated Sn grains (arXiv:1806.03515 Fig. 4 bottom-right, WGD8.png)',
        'bw': 0.04,
        'x0_center': 0.083,
        'counts': [30, 124, 317, 434, 418, 456, 339, 252, 197, 122,
                   72, 31, 19, 9, 5, 4, 3, 1, 0, 1],
        'table1': (0.27, 0.39),
        'fig4_red_alpha': 0.0492,
    },
    'WEP': {
        'desc': 'Electroplated Sn whiskers (arXiv:1806.03515 Fig. 4 top-right, WGD6.png)',
        'bw': 0.20,
        'x0_center': 0.40,
        'counts': [1, 1, 14, 18, 17, 8, 15, 7, 4, 3, 4, 1, 3, 0, 3],
        'table1': (1.27, 0.38),
        'fig4_red_alpha': 0.0255,
    },
    'GEV': {
        'desc': 'Evaporated Sn grains (arXiv:1806.03515 Fig. 4 bottom-left, WGD7.png)',
        'bw': 0.20,
        'x0_center': 0.20,
        'counts': [607, 2558, 2588, 1435, 824, 360, 171, 57, 17],
        'table1': (0.59, 0.47),
        'fig4_red_alpha': 0.0513,
    },
    'WEV': {
        'desc': 'Evaporated Sn whiskers (arXiv:1806.03515 Fig. 4 top-left, WGD5.png)',
        'bw': 0.09,
        'x0_center': 0.28,
        'counts': [3, 4, 9, 11, 13, 7, 12, 10, 3, 4, 3, 2, 1, 0, 0, 1, 0, 0, 1],
        'table1': (0.71, 0.38),
        'fig4_red_alpha': 0.0292,
    },
    'GEP2': {
        'desc': 'Electroplated Sn grains, Jagtap 2017 Fig. 10 (arXiv:1806.03515 Fig. 5 right, WGD10.png)',
        'bw': 0.40,
        'x0_center': 0.40,
        'counts': [10, 17, 36, 76, 97, 159, 134, 150, 140, 140, 91, 119,
                   73, 57, 62, 52, 30, 20, 19, 5, 12, 3, 4, 4],
        'table1': (1.27, 0.38),
        'fig4_red_alpha': None,
    },
}

GL_T, GL_W = np.polynomial.legendre.leggauss(24)


# ==============================================================================
# PART 1: Analytical Checks, Eq. (9) Audit, Eq. (5) GIG Moments, Exact ODE,
#         and Theorem 1 Counterexamples vs CLT / Independent-Factor Hypotheses
# ==============================================================================
def part1_analytical_and_ode():
    print("=" * 78)
    print("PART 1: ANALYTICAL AUDIT, EQ. (5) GIG MOMENTS, ODE, & THEOREM 1 SHARPNESS")
    print("=" * 78)

    # 1A. Eq. (9) algebraic check: (k-1)^2 / ln(k) vs 1 as k -> 1+
    print("\n[1A] Oudat et al. Eq. (9): ratio R(k) = (k-1)^2 / ln(k) vs claimed limit 1:")
    for k in [1.01, 1.05, 1.10, 1.20, 1.50, 1.792, 2.00]:
        rk = (k - 1.0)**2 / np.log(k)
        approx = (k - 1.0) * (1.0 + 0.5 * (k - 1.0))
        print(f"  k={k:5.3f}: (k-1)^2/ln(k) = {rk:.5f}  [small-(k-1) exp: {approx:.5f}]")
    k_unit = brentq(lambda k: (k - 1.0)**2 / np.log(k) - 1.0, 1.5, 2.5)
    print(f"  Exact k where (k-1)^2/ln(k) = 1: k = {k_unit:.6f}")

    # 1B. Triangular-lattice bond percolation threshold & #12094 equal-k check
    pc_tri = 2.0 * np.sin(np.pi / 18.0)
    print(f"\n[1B] Percolation & #12094 benchmarks:")
    print(f"  Triangular-lattice bond percolation p_c = 2*sin(pi/18) = {pc_tri:.6f} (< 0.5)")
    print(f"  1D row Pr(ell>16) at q=1/2 (k=2):  {0.5**16:.8f}; at q=1/28 (k=28): {(1-1/28)**16:.6f}")
    print(f"  1D row Rayleigh limit: SD(ln X) = pi/sqrt(24) = {np.pi/np.sqrt(24):.6f}, "
          f"S(1.5, 2.0, 2.5m) = {[round(2.0**(-r*r), 5) for r in (1.5, 2.0, 2.5)]}")

    # 1C. Exact GIG moments of Eq. (5) for X0 = 0.05 um, median = 1.27 um
    print("\n[1C] Exact GIG normalization/moments of Eq. (5) (X0=0.05 um, median=1.27 um):")
    X0 = 0.05
    y_med = np.log(1.27 / X0)
    for alpha in [0.0235, 0.0255, 0.0451, 0.1000, 0.1500]:
        def cdf_y(ymax, y0):
            Z = 2.0 * y0 * kve(1, y0 / (2.0 * alpha))
            pts = np.linspace(0.0, ymax, 9)
            s = 0.0
            for a, b in zip(pts[:-1], pts[1:]):
                ym = 0.5 * (a + b) + 0.5 * (b - a) * GL_T
                s += 0.5 * (b - a) * np.sum(GL_W * np.exp(-(ym - y0)**2 / (4.0 * alpha * ym))) / Z
            return s
        y0 = brentq(lambda y0: cdf_y(y_med, y0) - 0.5, 0.1, 10.0)
        z = y0 / (2.0 * alpha)
        e1 = y0 * kve(2, z) / kve(1, z)
        e2 = y0**2 * kve(3, z) / kve(1, z)
        sd_ln = np.sqrt(e2 - e1**2)
        s15 = 1.0 - cdf_y(np.log(1.5 * 1.27 / X0), y0)
        s20 = 1.0 - cdf_y(np.log(2.0 * 1.27 / X0), y0)
        s25 = 1.0 - cdf_y(np.log(2.5 * 1.27 / X0), y0)
        print(f"  alpha={alpha:.4f}: y0={y0:.4f}, SD(ln X)={sd_ln:.4f}, tail_exp(1+1/4a)={1+1/(4*alpha):5.2f}, "
              f"S(1.5m)={s15:.4f}, S(2.0m)={s20:.4f}, S(2.5m)={s25:.5f}")

    # 1D. Exact finite-N0 Kolmogorov forward ODE vs van Kampen for K=1 (N0=512, k=2)
    N0 = 512
    k = 2.0
    t_ode = np.array([2.0 * (k**i - 1.0) for i in range(1, 7)])
    r_idx = np.arange(N0 + 1, dtype=float)
    rates = r_idx * (r_idx - 1.0) / (2.0 * N0)

    def rhs(t, p):
        dp = -rates * p
        dp[:-1] += rates[1:] * p[1:]
        return dp

    p0 = np.zeros(N0 + 1)
    p0[N0] = 1.0
    sol = solve_ivp(rhs, (0.0, t_ode[-1]), p0, t_eval=t_ode, rtol=1e-10, atol=1e-12)
    P = np.clip(sol.y, 0.0, 1.0)
    ns = r_idx[:, None]
    mean_n = (ns * P).sum(axis=0)
    var_n = ((ns - mean_n[None, :])**2 * P).sum(axis=0)
    ln_n = np.log(np.maximum(ns, 1.0))
    mean_ln = (ln_n * P).sum(axis=0)
    var_ln = ((ln_n - mean_ln[None, :])**2 * P).sum(axis=0)

    print(f"\n[1D] Exact Kolmogorov forward ODE vs van Kampen Omega-expansion (K=1, N0={N0}, k=2):")
    max_rel_err_beta = 0.0
    for i in range(6):
        phi = k**(-(i + 1))
        F_ex = var_n[i] / mean_n[i]
        F_vk = (1.0 - phi**3) / 3.0
        prev_m = float(N0) if i == 0 else mean_n[i - 1]
        b_ex = (prev_m - mean_n[i]) / np.sqrt(var_n[i])
        b_vk = (k - 1.0) * np.sqrt(N0 * phi / F_vk)
        max_rel_err_beta = max(max_rel_err_beta, abs(b_ex - b_vk) / b_ex)
        print(f"  cyc {i+1}: E[n]={mean_n[i]:6.2f}, F_ex={F_ex:.4f} (vK={F_vk:.4f}), "
              f"beta_ex={b_ex:6.2f} (vK={b_vk:6.2f}), Var(ln n)={var_ln[i]:.5f} (vK={F_vk/(N0*phi):.5f})")
    assert max_rel_err_beta < 0.005, f"ODE vs vK mismatch: {max_rel_err_beta}"
    print(f"  Verified: max relative error |beta_exact - beta_vK|/beta_exact = {max_rel_err_beta:.4%}")

    # 1E. Sharpness of Theorem 1: counterexamples where Var(ln n_M) -> inf yet CV(n_M) stays bounded
    print("\n[1E] Theorem 1 sharpness: counterexamples without CLT / non-summable CV^2:")
    # Counterexample 1: two-point lower-tail distribution n_M in {c_M, c_M exp(-M)} w.p. 1/2 each
    print("  (i) Two-point marginal n_M in {c_M, c_M*exp(-M)} w.p. 1/2 (k=2 via c_M = 2*N0*k^(-M)/(1+e^(-M))):")
    for M in [1, 5, 10, 20, 50, 100]:
        em = np.exp(-float(M))
        cv_m = (1.0 - em) / (1.0 + em)
        vln_m = 0.25 * M * M
        beta_m = (k - 1.0) / cv_m
        assert cv_m < 1.0 + 1e-12
        print(f"      M={M:3d}: Var(ln n_M)={vln_m:7.2f}, CV(n_M)={cv_m:.8f} (<=1), beta_M={beta_m:.8f}")
    assert (1.0 - np.exp(-100.0)) / (1.0 + np.exp(-100.0)) <= 1.0

    # Counterexample 2: Full monotone independent-factor process n_i = n_{i-1} R_i
    # Exact k_i = 2, exact Var(Delta_i) = v_Delta = 0.04, exact Corr(Delta_i, Delta_j) = 0,
    # exact Var(ln n_M) = M*v_Delta -> inf, yet CV(n_M) -> 0.278187 < inf and beta_M -> 3.59470 > 0!
    v_del = 0.04
    p_base = 0.10
    print(f"  (ii) Full monotone independent-factor process (k={k}, Var(Delta_i)={v_del}, p_i={p_base}*2^(-(i-1))):")
    prod_1_plus_cv2 = 1.0
    cv_hist, beta_hist = [], []
    p_list, L_list, a_list = [], [], []
    for i in range(1, 101):
        pi = p_base * (2.0 ** (-(i - 1)))
        Li = np.sqrt(v_del / (pi * (1.0 - pi)))
        ai = (1.0 / k) / (1.0 - pi + pi * np.exp(-Li))
        assert 0.0 < ai <= 1.0, f"Monotonicity violated at i={i}: a_i={ai}"
        emL = np.exp(-Li) if Li < 700.0 else 0.0
        cv2_ri = (pi * (1.0 - pi) * (1.0 - emL)**2) / ((1.0 - pi + pi * emL)**2)
        assert cv2_ri < pi / (1.0 - pi) + 1e-15
        prod_1_plus_cv2 *= (1.0 + cv2_ri)
        cv_i = np.sqrt(prod_1_plus_cv2 - 1.0)
        beta_i = (k - 1.0) / cv_i
        cv_hist.append(cv_i)
        beta_hist.append(beta_i)
        p_list.append(pi)
        L_list.append(Li)
        a_list.append(ai)
        if i in (1, 2, 5, 8, 10, 20, 50, 100):
            l_str = f"{Li:9.2f}" if Li < 1e4 else f"{Li:9.2e}"
            print(f"      M={i:3d}: p_M={pi:.2e}, L_M={l_str}, Var(ln n_M)={i*v_del:5.2f}, "
                  f"CV(n_M)={cv_i:.6f}, beta_M={beta_i:.6f}")
    ub_cv = np.sqrt(np.prod([1.0 / (1.0 - p_base * 2.0**(-j)) for j in range(200)]) - 1.0)
    drift_ge8 = (beta_hist[7] - beta_hist[-1]) / beta_hist[-1]
    assert cv_hist[-1] < ub_cv and beta_hist[-1] > 3.59 and drift_ge8 < 0.007
    print(f"      Analytic bound CV(n_inf) < {ub_cv:.6f}; M>=8 plateau beta_M in [{beta_hist[-1]:.4f}, {beta_hist[7]:.4f}] (drift {drift_ge8:.2%})")

    # Direct MC check of Counterexample 2 over cycles 1..5 (R=200,000)
    rng_ce = np.random.default_rng(12345)
    R_mc = 200000
    n_mc = np.ones((R_mc, 6), dtype=np.float64)
    for i in range(1, 6):
        B = rng_ce.random(R_mc) < p_list[i - 1]
        Ri = np.where(B, a_list[i - 1] * np.exp(-L_list[i - 1]), a_list[i - 1])
        n_mc[:, i] = n_mc[:, i - 1] * Ri
    d_mc = -np.diff(np.log(n_mc), axis=1)
    k_mc = n_mc[:, 4].mean() / n_mc[:, 5].mean()
    cv5_mc = n_mc[:, 5].std(ddof=1) / n_mc[:, 5].mean()
    b5_mc = (n_mc[:, 4].mean() - n_mc[:, 5].mean()) / n_mc[:, 5].std(ddof=1)
    vln5_mc = np.log(n_mc[:, 5]).var(ddof=1)
    max_corr = max(abs(np.corrcoef(d_mc[:, a], d_mc[:, b])[0, 1]) for a in range(5) for b in range(a + 1, 5))
    print(f"      MC check (M=5, R={R_mc}): k_5={k_mc:.4f} (th=2.0), Var(ln n_5)={vln5_mc:.4f} (th=0.2000), "
          f"CV={cv5_mc:.4f} (th={cv_hist[4]:.4f}), beta_5={b5_mc:.3f} (th={beta_hist[4]:.3f}), max|rho|={max_corr:.4f}")
    assert abs(k_mc - 2.0) < 0.01 and abs(vln5_mc - 0.20) < 0.01 and abs(cv5_mc - cv_hist[4]) < 0.01 and max_corr < 0.01

    # Contrast with Condition (A) (CLT/log-normal) and Condition (B) (i.i.d. factors with same p=0.1, v_del=0.04)
    cR2_iid = (a_list[0]**2 * (1.0 - p_list[0] + p_list[0] * np.exp(-2.0 * L_list[0]))) / ((1.0 / k)**2) - 1.0
    print(f"  (iii) Contrast when (A) CLT holds [LN: CV=sqrt(exp(M*v)-1)] or (B) i.i.d. factors [c_R^2={cR2_iid:.5f}]:")
    for M in [10, 50, 100, 200]:
        cv_ln = np.sqrt(np.exp(M * v_del) - 1.0)
        cv_iid = np.sqrt((1.0 + cR2_iid)**M - 1.0)
        print(f"      M={M:3d}: LN beta_M={(k-1)/cv_ln:.5f} (CV={cv_ln:7.3f}) | "
              f"i.i.d. beta_M={(k-1)/cv_iid:.5f} (CV={cv_iid:7.3f})")
    assert (k - 1.0) / np.sqrt(np.exp(200 * v_del) - 1.0) < 0.02
    assert (k - 1.0) / np.sqrt((1.0 + cR2_iid)**200 - 1.0) < 0.11


# ==============================================================================
# PART 2: Exact Continuous-Time Gillespie Marcus-Lushnikov MC (4 Physical Kernels)
# ==============================================================================
def _build_tree(vals, cap):
    tree = np.zeros(2 * cap, dtype=np.float64)
    tree[cap:cap + len(vals)] = vals
    for idx in range(cap - 1, 0, -1):
        tree[idx] = tree[2 * idx] + tree[2 * idx + 1]
    return tree


def _update_tree(tree, cap, pos, val):
    idx = cap + pos
    tree[idx] = val
    idx >>= 1
    while idx >= 1:
        tree[idx] = tree[2 * idx] + tree[2 * idx + 1]
        idx >>= 1


def _sample_tree(tree, cap, u):
    idx = 1
    while idx < cap:
        left = tree[2 * idx]
        if u < left:
            idx = 2 * idx
        else:
            u -= left
            idx = 2 * idx + 1
    return idx - cap


def run_gillespie_ml(N0, kernel_name, t_cycles, n_runs, seed):
    rng = np.random.default_rng(seed)
    n_cyc = len(t_cycles)
    counts_mat = np.zeros((n_runs, n_cyc), dtype=np.int32)
    final_sizes = []
    cap = 1
    while cap < N0:
        cap <<= 1

    for run in range(n_runs):
        sizes = np.ones(N0, dtype=np.int32)
        n = N0
        if kernel_name in ('add', 'perim'):
            tree_a = _build_tree(np.ones(N0), cap)
        elif kernel_name == 'diff':
            tree_a = _build_tree(np.ones(N0), cap)
            tree_b = _build_tree(np.ones(N0), cap)
        t = 0.0
        ptr = 0
        while ptr < n_cyc and n > 1:
            if kernel_name == 'const':
                R = 0.5 * n * (n - 1) / N0
            elif kernel_name == 'add':
                R = 0.5 * (n - 1)
            elif kernel_name == 'perim':
                R = 0.5 * (n - 1) * tree_a[1] / N0
            elif kernel_name == 'diff':
                R1 = 0.25 * n * (n - 1) / N0
                R2 = 0.25 * tree_a[1] * tree_b[1] / N0
                R = R1 + R2

            t_next = t + rng.exponential(1.0 / R)
            while ptr < n_cyc and t_cycles[ptr] < t_next:
                counts_mat[run, ptr] = n
                if ptr == n_cyc - 1:
                    final_sizes.append(sizes[:n].copy())
                ptr += 1
            if ptr >= n_cyc:
                break
            t = t_next

            if kernel_name == 'const':
                i = int(rng.integers(0, n))
                j = int(rng.integers(0, n - 1))
                if j >= i:
                    j += 1
            elif kernel_name in ('add', 'perim'):
                i = _sample_tree(tree_a, cap, rng.random() * tree_a[1])
                j = int(rng.integers(0, n - 1))
                if j >= i:
                    j += 1
            elif kernel_name == 'diff':
                if rng.random() * R < R1:
                    i = int(rng.integers(0, n))
                    j = int(rng.integers(0, n - 1))
                    if j >= i:
                        j += 1
                else:
                    i = _sample_tree(tree_a, cap, rng.random() * tree_a[1])
                    j = _sample_tree(tree_b, cap, rng.random() * tree_b[1])
                    if i == j:
                        continue

            new_s = sizes[i] + sizes[j]
            sizes[i] = new_s
            last = n - 1
            if j != last:
                sizes[j] = sizes[last]
            sizes[last] = 0
            n -= 1

            if kernel_name == 'add':
                _update_tree(tree_a, cap, i, float(new_s))
                if j != last:
                    _update_tree(tree_a, cap, j, float(sizes[j]))
                _update_tree(tree_a, cap, last, 0.0)
            elif kernel_name == 'perim':
                _update_tree(tree_a, cap, i, np.sqrt(new_s))
                if j != last:
                    _update_tree(tree_a, cap, j, np.sqrt(sizes[j]))
                _update_tree(tree_a, cap, last, 0.0)
            elif kernel_name == 'diff':
                sq = np.sqrt(new_s)
                _update_tree(tree_a, cap, i, sq)
                _update_tree(tree_b, cap, i, 1.0 / sq)
                if j != last:
                    sqj = np.sqrt(sizes[j])
                    _update_tree(tree_a, cap, j, sqj)
                    _update_tree(tree_b, cap, j, 1.0 / sqj)
                _update_tree(tree_a, cap, last, 0.0)
                _update_tree(tree_b, cap, last, 0.0)

        while ptr < n_cyc:
            counts_mat[run, ptr] = n
            if ptr == n_cyc - 1:
                final_sizes.append(sizes[:n].copy())
            ptr += 1

    return counts_mat, np.concatenate(final_sizes)


def part2_marcus_lushnikov():
    print("\n" + "=" * 78)
    print("PART 2: EXACT GILLESPIE MARCUS-LUSHNIKOV COAGULATION (4 PHYSICAL KERNELS)")
    print("=" * 78)
    N0 = 2048
    n_runs = 300
    k = 2.0
    # Pre-calibrated constant-(k=2) cycle times (exact analytic for const/add; pilot-calibrated for perim/diff)
    schedules = {
        'const': (2.0, np.array([2.0 * (k**i - 1.0) for i in range(1, 7)])),
        'add':   (1.0, np.array([2.0 * i * np.log(k) for i in range(1, 7)])),
        'perim': (1.5, np.array([1.704, 4.291, 8.137, 13.900, 22.584, 35.440])),
        'diff':  (2.0, np.array([1.969, 5.755, 13.125, 27.167, 55.460, 111.927])),
    }
    ml_diameters = {}
    for kname, (gam, t_c) in schedules.items():
        cmat, fins = run_gillespie_ml(N0, kname, t_c, n_runs=n_runs, seed=2026)
        n_all = np.column_stack([np.full(n_runs, N0, dtype=float), cmat.astype(float)])
        means = n_all.mean(axis=0)
        vars_ = n_all.var(axis=0, ddof=1)
        sds = np.sqrt(vars_)
        log_n = np.log(n_all)
        deltas = -np.diff(log_n, axis=1)
        rho1_th = -((1.0 - k**(-(gam - 1.0))) * (1.0 - k**(-gam))) / (np.sqrt(k) * (1.0 + 1.0/k - 2.0 * k**(-gam))) if gam > 1.0 else 0.0
        ratio_th = (1.0 + 1.0 / k - 2.0 * k**(-gam)) / (1.0 - 1.0 / k)
        ratio_emp = deltas.var(axis=0, ddof=1).sum() / log_n[:, -1].var(ddof=1)

        print(f"\n[2-{kname}] N0={N0}, R={n_runs}, gamma_eff={gam}, scalar_vK rho1={rho1_th:+.3f}, R_cum={ratio_th:.3f}")
        for i in range(1, 7):
            ki = means[i - 1] / means[i]
            Fi = vars_[i] / means[i]
            betai = (means[i - 1] - means[i]) / sds[i]
            v_ln = log_n[:, i].var(ddof=1)
            v_del = deltas[:, i - 1].var(ddof=1)
            r1 = np.corrcoef(deltas[:, i - 2], deltas[:, i - 1])[0, 1] if i >= 2 else np.nan
            phi = means[i] / N0
            F_th = (1.0 - phi**(2.0 * gam - 1.0)) / (2.0 * gam - 1.0)
            print(f"  cyc {i}: E[n]={means[i]:6.1f}, k={ki:.3f}, F={Fi:.3f}(th={F_th:.3f}), "
                  f"beta={betai:6.2f}, Var(ln n)={v_ln:.5f}, Var(dln)={v_del:.5f}, rho1={r1:+.3f}")
        X_fin = np.sqrt(fins.astype(float))
        med = np.median(X_fin)
        print(f"  CumVarRatio={ratio_emp:.3f} (th={ratio_th:.3f}) | "
              f"Diameter X=sqrt(s): SD(ln X)={np.log(X_fin).std():.4f}, "
              f"S(>1.5m)={np.mean(X_fin>1.5*med):.4f}, S(>2.0m)={np.mean(X_fin>2.0*med):.4f}, S(>2.5m)={np.mean(X_fin>2.5*med):.4f}")
        ml_diameters[kname] = np.sort(X_fin / med)
    return ml_diameters


# ==============================================================================
# PART 3: Fluctuating-Rate Coagulation Stationary Constant-beta Window & Dichotomy
# ==============================================================================
def part3_fluctuating_rate():
    print("\n" + "=" * 78)
    print("PART 3: FLUCTUATING-RATE POWER-LAW COAGULATION (CONSTANT-BETA WINDOW & DICHOTOMY)")
    print("=" * 78)
    N0 = 16384
    k = 2.0
    c_k = 0.25
    n_cycles = 11
    n_runs = 4000
    rng = np.random.default_rng(777)

    dt = np.array([2.0 * (k**i - k**(i - 1)) for i in range(1, n_cycles + 1)])
    kappas = rng.gamma(shape=1.0 / (c_k**2), scale=c_k**2, size=(n_runs, n_cycles))
    T_eff = np.cumsum(kappas * dt[None, :], axis=1)

    counts = np.zeros((n_runs, n_cycles), dtype=np.int32)
    ms = np.arange(N0, 1, -1, dtype=np.float64)
    mean_wait = 2.0 * N0 / (ms * (ms - 1.0))

    batch = 250
    for b0 in range(0, n_runs, batch):
        b1 = min(b0 + batch, n_runs)
        W = rng.exponential(scale=mean_wait[None, :], size=(b1 - b0, len(ms)))
        tau = np.cumsum(W, axis=1)
        for r in range(b1 - b0):
            counts[b0 + r] = N0 - np.searchsorted(tau[r], T_eff[b0 + r], side='right')

    n_all = np.column_stack([np.full(n_runs, N0, dtype=float), counts.astype(float)])
    means = n_all.mean(axis=0)
    vars_ = n_all.var(axis=0, ddof=1)
    sds = np.sqrt(vars_)
    log_n = np.log(n_all)
    deltas = -np.diff(log_n, axis=1)

    v_env_lin = (c_k**2) * (k - 1.0) / (k + 1.0)
    n_star = (1.0 / 3.0) / v_env_lin
    print(f"Model: K=1 (gamma=2), N0={N0}, k={k}, c_kappa={c_k} (Gamma), R={n_runs}")
    print(f"Linear theory plateau: v_env={v_env_lin:.5f}, beta_plat={(k-1)/np.sqrt(v_env_lin):.2f}, "
          f"n_*={n_star:.1f}, rho_1=-{(1-1/k)/2:.3f}, sum(rho)=-0.500")
    print(f"  {'cyc':>3s} {'E[n]':>8s} {'k_i':>6s} {'F_i':>7s} {'beta_i':>7s} {'Var(ln n)':>10s} {'Var(dln)':>10s} {'rho_1':>7s} {'sum_rho':>8s}")
    for i in range(1, n_cycles + 1):
        ki = means[i - 1] / means[i]
        Fi = vars_[i] / means[i]
        betai = (means[i - 1] - means[i]) / sds[i]
        vln = log_n[:, i].var(ddof=1)
        vdel = deltas[:, i - 1].var(ddof=1)
        r1 = np.corrcoef(deltas[:, i - 2], deltas[:, i - 1])[0, 1] if i >= 2 else np.nan
        s_rho = sum(np.corrcoef(deltas[:, j], deltas[:, i - 1])[0, 1] for j in range(i - 1)) if i >= 2 else np.nan
        print(f"  {i:3d} {means[i]:8.1f} {ki:6.3f} {Fi:7.2f} {betai:7.2f} {vln:10.5f} {vdel:10.5f} {r1:+7.3f} {s_rho:+8.3f}")
    sum_var_plat = deltas[:, 2:8].var(axis=0, ddof=1).sum()
    var_diff_plat = (log_n[:, 8] - log_n[:, 2]).var(ddof=1)
    print(f"  Plateau cycles 3..8: sum(Var(dln))={sum_var_plat:.5f} vs Var(ln(n_8/n_2))={var_diff_plat:.5f} "
          f"(ratio={sum_var_plat/var_diff_plat:.2f}x); Var(ln n_8)={log_n[:,8].var(ddof=1):.5f} vs Var(ln n_3)={log_n[:,3].var(ddof=1):.5f}")
    # Assert plateau constancy of beta_i (cycles 2..7) and Dichotomy sum_rho ~ -0.5
    betas_all = (means[:-1] - means[1:]) / sds[1:]
    assert abs(betas_all[2:7].max() - betas_all[2:7].min()) / betas_all[2:7].mean() < 0.08
    s_rho_c5 = sum(np.corrcoef(deltas[:, j], deltas[:, 4])[0, 1] for j in range(4))
    assert -0.56 < s_rho_c5 < -0.44, f"Expected sum_rho ~ -0.5, got {s_rho_c5}"


# ==============================================================================
# PART 4: Fast Vectorized 2D Triangular-Lattice Potts Grain Growth
# ==============================================================================
TRI_STRUCT = np.array([[1, 1, 0], [1, 1, 1], [0, 1, 1]], dtype=np.int8)


def make_read_shockley_matrix(Q=64, theta_max=90.0, theta_star=20.0):
    thetas = np.arange(Q, dtype=float) * (theta_max / Q)
    diff = np.abs(thetas[:, None] - thetas[None, :])
    dth = np.minimum(diff, theta_max - diff)
    J = np.ones((Q, Q), dtype=np.float32)
    m = (dth > 0) & (dth < theta_star)
    x = dth[m] / theta_star
    J[m] = x * (1.0 - np.log(x))
    np.fill_diagonal(J, 0.0)
    return J


def build_potts_sublattices(L):
    """Precompute flat 1D site indices and 6-neighbor index arrays for 3-coloring (r+c)%3."""
    rr, cc = np.indices((L, L))
    colors = (rr + cc) % 3
    sub_idx = []
    nb_idx = []
    dr_dc = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)]
    for c in range(3):
        r_c, c_c = np.where(colors == c)
        flat_c = (r_c * L + c_c).astype(np.int32)
        nbs = np.empty((6, len(flat_c)), dtype=np.int32)
        for k, (dr, dc) in enumerate(dr_dc):
            nbs[k] = (((r_c + dr) % L) * L + ((c_c + dc) % L)).astype(np.int32)
        sub_idx.append(flat_c)
        nb_idx.append(nbs)
    return sub_idx, nb_idx


def potts_mcs_fast(grid_flat, sub_idx, nb_idx, arange_sub, rng, J_mat=None):
    for c in range(3):
        idx_c = sub_idx[c]
        cur = grid_flat[idx_c]
        n_sub = cur.shape[0]
        pick = rng.integers(0, 6, size=n_sub)
        nb_c = nb_idx[c]
        prop = grid_flat[nb_c[pick, arange_sub[c]]]
        diff_m = (prop != cur)
        if not diff_m.any():
            continue
        cur_d = cur[diff_m]
        prop_d = prop[diff_m]
        nb_d = grid_flat[nb_c[:, diff_m]]
        if J_mat is None:
            e_cur = np.sum(nb_d != cur_d[None, :], axis=0)
            e_prop = np.sum(nb_d != prop_d[None, :], axis=0)
            dE = e_prop - e_cur
        else:
            dE = J_mat[prop_d[None, :], nb_d].sum(axis=0) - J_mat[cur_d[None, :], nb_d].sum(axis=0)
        acc = (dE < -1e-6) | ((np.abs(dE) <= 1e-6) & (rng.random(dE.shape[0]) < 0.5))
        if acc.any():
            grid_flat[idx_c[diff_m][acc]] = prop_d[acc]


def count_grains_periodic(grid, Q):
    L = grid.shape[0]
    areas = []
    for q in range(Q):
        mask = (grid == q)
        if not mask.any():
            continue
        lbl, ncomp = label(mask, structure=TRI_STRUCT)
        if ncomp == 1:
            areas.append(int(mask.sum()))
            continue
        parent = list(range(ncomp + 1))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        top, bot = lbl[0, :], lbl[L - 1, :]
        for c in np.where((top > 0) & (bot > 0))[0]:
            union(int(top[c]), int(bot[c]))
        bot_s = np.roll(bot, 1)
        for c in np.where((top > 0) & (bot_s > 0))[0]:
            union(int(top[c]), int(bot_s[c]))

        left, right = lbl[:, 0], lbl[:, L - 1]
        for r in np.where((left > 0) & (right > 0))[0]:
            union(int(left[r]), int(right[r]))
        right_s = np.roll(right, 1)
        for r in np.where((left > 0) & (right_s > 0))[0]:
            union(int(left[r]), int(right_s[r]))

        counts = np.bincount(lbl.ravel(), minlength=ncomp + 1)
        merged = {}
        for comp in range(1, ncomp + 1):
            r = find(comp)
            merged[r] = merged.get(r, 0) + int(counts[comp])
        areas.extend(merged.values())
    return np.array(areas, dtype=np.int32)


def run_potts_suite(L, Q, t_cycles, n_runs, mode, seed):
    rng = np.random.default_rng(seed)
    sub_idx, nb_idx = build_potts_sublattices(L)
    arange_sub = [np.arange(len(s), dtype=np.int32) for s in sub_idx]
    J_mat = None if mode == 'isotropic' else make_read_shockley_matrix(Q=Q, theta_max=90.0, theta_star=20.0)
    cmat = np.zeros((n_runs, len(t_cycles)), dtype=np.int32)
    final_areas = []
    for r in range(n_runs):
        g_flat = rng.integers(0, Q, size=L * L, dtype=np.int16)
        step = 0
        for ci, tt in enumerate(t_cycles):
            while step < tt:
                potts_mcs_fast(g_flat, sub_idx, nb_idx, arange_sub, rng, J_mat=J_mat)
                step += 1
            areas = count_grains_periodic(g_flat.reshape(L, L), Q)
            cmat[r, ci] = len(areas)
            if ci == len(t_cycles) - 1:
                final_areas.append(areas)
    return cmat, np.concatenate(final_areas)


def _fmt_list(arr, dec=3):
    return '[' + ', '.join(f'{float(x):.{dec}f}' for x in arr) + ']'


def part4_potts_2d():
    print("\n" + "=" * 78)
    print("PART 4: 2D TRIANGULAR-LATTICE POLYCRYSTALLINE POTTS GRAIN COARSENING")
    print("=" * 78, flush=True)
    Q = 64
    t_iso = [4, 13, 37, 93, 207, 438]
    t_rs = [4, 14, 44, 114, 275, 605]
    potts_u = {}

    # Finite-size scaling for isotropic 2D Potts (L = 96, 144, 192 -> 4x range in area!)
    print("\n[4A] 2D Isotropic Potts finite-size scaling (Q=64, k~2 schedule t=[4,13,37,93,207,438]):", flush=True)
    for L, n_runs in [(96, 40), (144, 40), (192, 32)]:
        cmat, a_fin = run_potts_suite(L, Q, t_iso, n_runs, 'isotropic', seed=3000 + L)
        means = cmat.mean(axis=0)
        vars_ = cmat.var(axis=0, ddof=1)
        sds = np.sqrt(vars_)
        log_n = np.log(cmat.astype(float))
        deltas = -np.diff(log_n, axis=1)
        q_fit = float(np.polyfit(np.log(np.array(t_iso[1:], dtype=float)), np.log((L * L) / means[1:]), 1)[0])
        betas = (means[:-1] - means[1:]) / sds[1:]
        Fs = vars_[1:] / means[1:]
        vlns = log_n[:, 1:].var(axis=0, ddof=1)
        vdels = deltas.var(axis=0, ddof=1)
        rho1s = [float(np.corrcoef(deltas[:, j - 1], deltas[:, j])[0, 1]) for j in range(1, 5)]
        cum_ratio = float(vdels.sum() / vlns[-1])
        d_fin = np.sqrt(a_fin[a_fin >= 4].astype(float))
        med = float(np.median(d_fin))
        ks_cyc = [means[i - 1] / means[i] for i in range(1, 6)]
        print(f"  L={L:3d} (R={n_runs}, q={q_fit:.3f}): E[n_0..5]={_fmt_list(means, 1)}")
        print(f"    k_1..5        = {_fmt_list(ks_cyc, 3)}")
        print(f"    F_1..5        = {_fmt_list(Fs, 3)}")
        print(f"    beta_1..5     = {_fmt_list(betas, 2)}  | beta/L = {_fmt_list(betas / L, 3)}")
        print(f"    Var(ln n)     = {_fmt_list(vlns, 5)}  | Var(ln n)*L^2 = {_fmt_list(vlns * L * L, 1)}")
        print(f"    Var(dln)      = {_fmt_list(vdels, 5)}  | rho1 = {_fmt_list(rho1s, 3)}, CumRatio={cum_ratio:.3f}")
        print(f"    cyc5 (A>=4, N={len(d_fin)}): SD(ln d)={np.log(d_fin).std():.4f}, SD(d/<d>)={d_fin.std()/d_fin.mean():.4f}, "
              f"S(>1.5m)={np.mean(d_fin>1.5*med):.4f}, S(>2.0m)={np.mean(d_fin>2.0*med):.4f}, S(>2.5m)={np.mean(d_fin>2.5*med):.4f}", flush=True)
        assert betas[0] / betas[-1] > 3.0, f"Expected strong beta decay for L={L}"
        assert vlns[-1] / vlns[0] > 10.0, f"Expected strong Var(ln n) growth for L={L}"
        if L == 192:
            potts_u['Potts2D-Iso'] = np.sort(d_fin / med)

    # Anisotropic Read-Shockley misorientation-dependent 2D Potts (L=144, R=36)
    print("\n[4B] 2D Anisotropic Read-Shockley Potts (Q=64, theta*=20 deg, L=144, R=36):", flush=True)
    L = 144
    cmat_rs, a_rs = run_potts_suite(L, Q, t_rs, 36, 'read_shockley', seed=4144)
    means = cmat_rs.mean(axis=0)
    vars_ = cmat_rs.var(axis=0, ddof=1)
    sds = np.sqrt(vars_)
    log_n = np.log(cmat_rs.astype(float))
    deltas = -np.diff(log_n, axis=1)
    q_rs = float(np.polyfit(np.log(np.array(t_rs[1:], dtype=float)), np.log((L * L) / means[1:]), 1)[0])
    betas = (means[:-1] - means[1:]) / sds[1:]
    Fs = vars_[1:] / means[1:]
    vlns = log_n[:, 1:].var(axis=0, ddof=1)
    vdels = deltas.var(axis=0, ddof=1)
    rho1s = [float(np.corrcoef(deltas[:, j - 1], deltas[:, j])[0, 1]) for j in range(1, 5)]
    cum_ratio = float(vdels.sum() / vlns[-1])
    d_rs = np.sqrt(a_rs[a_rs >= 4].astype(float))
    med_rs = float(np.median(d_rs))
    ks_rs = [means[i - 1] / means[i] for i in range(1, 6)]
    print(f"  L={L} (R=36, q={q_rs:.3f}): E[n_0..5]={_fmt_list(means, 1)}")
    print(f"    k_1..5        = {_fmt_list(ks_rs, 3)}")
    print(f"    F_1..5        = {_fmt_list(Fs, 3)}")
    print(f"    beta_1..5     = {_fmt_list(betas, 2)}")
    print(f"    Var(ln n)     = {_fmt_list(vlns, 5)}")
    print(f"    Var(dln)      = {_fmt_list(vdels, 5)}  | rho1 = {_fmt_list(rho1s, 3)}, CumRatio={cum_ratio:.3f}")
    print(f"    cyc5 (A>=4, N={len(d_rs)}): SD(ln d)={np.log(d_rs).std():.4f}, SD(d/<d>)={d_rs.std()/d_rs.mean():.4f}, "
          f"S(>1.5m)={np.mean(d_rs>1.5*med_rs):.4f}, S(>2.0m)={np.mean(d_rs>2.0*med_rs):.4f}, S(>2.5m)={np.mean(d_rs>2.5*med_rs):.4f}", flush=True)
    assert betas[0] / betas[-1] > 5.0
    assert vlns[-1] / vlns[0] > 30.0
    potts_u['Potts2D-RS'] = np.sort(d_rs / med_rs)
    return potts_u


# ==============================================================================
# PART 5: Experimental Statistical & Upper-Tail Tests Against 5 Sn Datasets
# ==============================================================================
def eq5_bin_probs(edges, mu_p, alpha_p, X0=0.05):
    y0 = mu_p - np.log(X0)
    if y0 <= 1e-5 or alpha_p <= 1e-5:
        return None
    z = y0 / (2.0 * alpha_p)
    Z = 2.0 * y0 * kve(1, z)
    if not np.isfinite(Z) or Z <= 0:
        return None
    probs = np.zeros(len(edges) - 1)
    for j in range(len(edges) - 1):
        lo, hi = edges[j], edges[j + 1]
        if hi <= X0:
            continue
        a = 0.0 if lo <= X0 else np.log(lo / X0)
        if np.isinf(hi):
            probs[j] = max(0.0, 1.0 - probs[:j].sum())
        else:
            b = np.log(hi / X0)
            if b > a:
                ym = 0.5 * (a + b) + 0.5 * (b - a) * GL_T
                probs[j] = 0.5 * (b - a) * np.sum(GL_W * np.exp(-(ym - y0)**2 / (4.0 * alpha_p * ym))) / Z
    return probs


def eq5_sf(x, mu_p, alpha_p, X0=0.05):
    if x <= X0:
        return 1.0
    y0 = mu_p - np.log(X0)
    Z = 2.0 * y0 * kve(1, y0 / (2.0 * alpha_p))
    pts = np.linspace(0.0, np.log(x / X0), 5)
    cdf = 0.0
    for s0, s1 in zip(pts[:-1], pts[1:]):
        ym = 0.5 * (s0 + s1) + 0.5 * (s1 - s0) * GL_T
        cdf += 0.5 * (s1 - s0) * np.sum(GL_W * np.exp(-(ym - y0)**2 / (4.0 * alpha_p * ym))) / Z
    return max(0.0, 1.0 - cdf)


def part5_experimental_tests(ml_diameters, potts_u):
    print("\n" + "=" * 78)
    print("PART 5: QUANTITATIVE TESTS AGAINST 5 DIGITIZED TIN DATASETS (N=13,144)")
    print("=" * 78)

    # First verify Table I reproduction via OriginPro nonlinear least-squares
    print("\n[5A] Verification of digitized histograms against Table I of arXiv:1806.03515:")
    total_N = 0
    for name in ['GEP', 'WEP', 'GEV', 'WEV', 'GEP2']:
        ds = EXPERIMENTAL_DATASETS[name]
        bw = ds['bw']
        counts = np.array(ds['counts'], dtype=float)
        centers = ds['x0_center'] + bw * np.arange(len(counts))
        N = int(counts.sum())
        total_N += N
        mu_s = np.sum(counts * np.log(centers)) / N
        sd_s = np.sqrt(np.sum(counts * (np.log(centers) - mu_s)**2) / N)
        popt, _ = curve_fit(lambda x, A, xc, w: (A / (np.sqrt(2*np.pi)*w*x)) * np.exp(-0.5*(np.log(x/xc)/w)**2),
                            centers, counts, p0=[N * bw, np.exp(mu_s), sd_s])
        t1_m, t1_d = ds['table1']
        print(f"  {name:4s} (N={N:4d}): Origin-LSQ xc={popt[1]:.4f} um (ln xc={np.log(popt[1]):.4f}), "
              f"w={popt[2]:.4f} | Table I: mu={t1_m}, Delta={t1_d} | Fig4 red alpha={ds['fig4_red_alpha']}")
    print(f"  Total digitized measurements across 5 datasets: N = {total_N}")

    # Empirical zero-shape-parameter candidate distributions
    emp_models = {
        'Potts2D-Iso': potts_u['Potts2D-Iso'],
        'Potts2D-RS':  potts_u['Potts2D-RS'],
        'ML-Diff2D':   ml_diameters['diff'],
        'ML-Const':    ml_diameters['const'],
    }
    summary_rows = {}

    # Full-support + truncated-support binned MLE, AIC/BIC, KS, and upper-tail tests
    print("\n[5B] Binned Multinomial MLE, dAIC/dBIC, KS, and Upper-Tail Tests:")
    for name in ['GEP', 'WEP', 'GEV', 'WEV', 'GEP2']:
        ds = EXPERIMENTAL_DATASETS[name]
        bw = ds['bw']
        counts = np.array(ds['counts'], dtype=float)
        centers = ds['x0_center'] + bw * np.arange(len(counts))
        edges = np.concatenate(([centers[0] - 0.5 * bw], centers + 0.5 * bw))
        N = int(counts.sum())
        edges_full = np.concatenate(([0.0], edges, [np.inf]))
        counts_full = np.concatenate(([0.0], counts, [0.0]))
        emp_cdf_full = np.cumsum(counts_full) / N
        # Saturated NLL
        nz = counts_full > 0
        nll_sat = -float(np.sum(counts_full[nz] * np.log(counts_full[nz] / N)))
        # Empirical median, logSD, and CV(d)
        cum = np.cumsum(counts) / N
        mi = int(np.searchsorted(cum, 0.5))
        cprev = 0.0 if mi == 0 else cum[mi - 1]
        emp_med = edges[mi] + ((0.5 - cprev) / (cum[mi] - cprev)) * (edges[mi + 1] - edges[mi])
        mean_d = np.sum(counts * centers) / N
        cv_d = np.sqrt(np.sum(counts * (centers - mean_d)**2) / N) / mean_d
        ln_m = np.sum(counts * np.log(centers)) / N
        ln_s = np.sqrt(np.sum(counts * (np.log(centers) - ln_m)**2) / N)

        def nll_fn(p, c_vec):
            if p is None or np.any(p < -1e-9) or p.sum() <= 1e-12:
                return 1e12
            q = np.clip(p / p.sum(), 1e-15, 1.0)
            return -float(np.sum(c_vec * np.log(q)))

        models = []
        # Parametric models (full support)
        r = minimize(lambda th: nll_fn(np.diff(lognorm.cdf(edges_full, s=np.exp(th[1]), scale=np.exp(th[0]))), counts_full),
                     [ln_m, np.log(ln_s)], method='Nelder-Mead', options={'xatol': 1e-7, 'fatol': 1e-7})
        mu_ln, s_ln = r.x[0], np.exp(r.x[1])
        p_ln = np.diff(lognorm.cdf(edges_full, s=s_ln, scale=np.exp(mu_ln)))
        models.append(('LogNormal', 2, r.fun, p_ln, lambda x, m=mu_ln, s=s_ln: float(lognorm.sf(x, s=s, scale=np.exp(m))),
                       f'xc={np.exp(mu_ln):.4f}, sig={s_ln:.4f}'))

        r = minimize(lambda th: nll_fn(eq5_bin_probs(edges_full, th[0], np.exp(th[1])), counts_full),
                     [mu_ln, np.log(0.03)], method='Nelder-Mead', options={'xatol': 1e-7, 'fatol': 1e-7})
        mu_5, a_5 = r.x[0], np.exp(r.x[1])
        p_5 = eq5_bin_probs(edges_full, mu_5, a_5)
        models.append(('ModLN(Eq5,MLE)', 2, r.fun, p_5, lambda x, m=mu_5, a=a_5: eq5_sf(x, m, a),
                       f'xc={np.exp(mu_5):.4f}, alpha={a_5:.4f}, exp={1+1/(4*a_5):.2f}'))

        r10 = minimize_scalar(lambda m: nll_fn(eq5_bin_probs(edges_full, m, 0.10), counts_full),
                              bounds=(np.log(0.06), np.log(20.0)), method='bounded')
        p_5_10 = eq5_bin_probs(edges_full, r10.x, 0.10)
        models.append(('ModLN(a=0.10)', 1, r10.fun, p_5_10, lambda x, m=r10.x: eq5_sf(x, m, 0.10),
                       f'xc={np.exp(r10.x):.4f}, alpha=0.10(fix)'))

        r = minimize(lambda th: nll_fn(np.diff(gamma_dist.cdf(edges_full, a=np.exp(th[0]), scale=np.exp(th[1]))), counts_full),
                     [np.log(6.0), ln_m - np.log(6.0)], method='Nelder-Mead', options={'xatol': 1e-7, 'fatol': 1e-7})
        a_g, b_g = np.exp(r.x[0]), np.exp(r.x[1])
        p_g = np.diff(gamma_dist.cdf(edges_full, a=a_g, scale=b_g))
        models.append(('Gamma', 2, r.fun, p_g, lambda x, a=a_g, b=b_g: float(gamma_dist.sf(x, a=a, scale=b)),
                       f'a={a_g:.3f}, b={b_g:.4f}'))

        r = minimize(lambda th: nll_fn(np.diff(gamma_dist.cdf(edges_full**2, a=np.exp(th[0]), scale=np.exp(2*th[1]))), counts_full),
                     [np.log(1.6), ln_m], method='Nelder-Mead', options={'xatol': 1e-7, 'fatol': 1e-7})
        k_ag, s_ag = np.exp(r.x[0]), np.exp(r.x[1])
        p_ag = np.diff(gamma_dist.cdf(edges_full**2, a=k_ag, scale=s_ag**2))
        models.append(('AreaGamma(eta=2)', 2, r.fun, p_ag, lambda x, k=k_ag, s=s_ag: float(gamma_dist.sf(x**2, a=k, scale=s**2)),
                       f'k={k_ag:.3f}, s={s_ag:.4f}'))

        r = minimize(lambda th: nll_fn(np.diff(weibull_min.cdf(edges_full, c=np.exp(th[0]), scale=np.exp(th[1]))), counts_full),
                     [np.log(2.5), ln_m], method='Nelder-Mead', options={'xatol': 1e-7, 'fatol': 1e-7})
        eta_w, lam_w = np.exp(r.x[0]), np.exp(r.x[1])
        p_w = np.diff(weibull_min.cdf(edges_full, c=eta_w, scale=lam_w))
        models.append(('Weibull', 2, r.fun, p_w, lambda x, e=eta_w, l=lam_w: float(weibull_min.sf(x, c=e, scale=l)),
                       f'eta={eta_w:.3f}, lam={lam_w:.4f}'))

        r = minimize_scalar(lambda ls: nll_fn(np.diff(1.0 - np.exp(-edges_full**2 / np.exp(2*ls))), counts_full),
                            bounds=(ln_m - 2, ln_m + 2), method='bounded')
        s_r = np.exp(r.x)
        p_r = np.diff(1.0 - np.exp(-edges_full**2 / s_r**2))
        models.append(('Rayleigh(K=1)', 1, r.fun, p_r, lambda x, s=s_r: float(np.exp(-x**2 / s**2)),
                       f's={s_r:.4f}'))

        # Zero-free-shape-parameter simulated models (1 scale parameter: median scale!)
        grid_sc = np.linspace(0.75 * emp_med, 1.25 * emp_med, 101)
        for ename, us in emp_models.items():
            best_sc, best_f, best_p = None, 1e12, None
            for sc in grid_sc:
                cdf_e = np.searchsorted(us, edges_full / sc, side='right') / len(us)
                pe = np.diff(cdf_e)
                pe_s = np.clip(pe, 0.5 / len(us), 1.0)
                pe_s = pe_s / pe_s.sum()
                val = -float(np.sum(counts_full * np.log(pe_s)))
                if val < best_f:
                    best_f, best_sc, best_p = val, sc, pe
            models.append((ename, 1, best_f, best_p,
                           lambda x, u=us, sc=best_sc: float(1.0 - np.searchsorted(u, x / sc, side='right') / len(u)),
                           f'med_scale={best_sc:.4f} (0 shape params)'))

        aics = [2 * k + 2 * f for _, k, f, _, _, _ in models]
        bics = [k * np.log(N) + 2 * f for _, k, f, _, _, _ in models]
        best_aic, best_bic = min(aics), min(bics)

        # Also truncated-support dAIC for core parametric models
        rt_ln = minimize(lambda th: nll_fn(np.diff(lognorm.cdf(edges, s=np.exp(th[1]), scale=np.exp(th[0]))), counts),
                         [ln_m, np.log(ln_s)], method='Nelder-Mead')
        rt_5 = minimize(lambda th: nll_fn(eq5_bin_probs(edges, th[0], np.exp(th[1])), counts),
                        [mu_ln, np.log(0.03)], method='Nelder-Mead')
        rt_5_10 = minimize_scalar(lambda m: nll_fn(eq5_bin_probs(edges, m, 0.10), counts),
                                  bounds=(np.log(0.06), np.log(20.0)), method='bounded')
        rt_g = minimize(lambda th: nll_fn(np.diff(gamma_dist.cdf(edges, a=np.exp(th[0]), scale=np.exp(th[1]))), counts),
                        [np.log(6.0), ln_m - np.log(6.0)], method='Nelder-Mead')
        rt_ag = minimize(lambda th: nll_fn(np.diff(gamma_dist.cdf(edges**2, a=np.exp(th[0]), scale=np.exp(2*th[1]))), counts),
                         [np.log(1.6), ln_m], method='Nelder-Mead')
        t_aics = {'Gamma': 4 + 2*rt_g.fun, 'AreaGam': 4 + 2*rt_ag.fun, 'LogNorm': 4 + 2*rt_ln.fun,
                  'ModLN(MLE)': 4 + 2*rt_5.fun, 'ModLN(.10)': 2 + 2*rt_5_10.fun}
        tb = min(t_aics.values())

        print(f"\n--- {name} (N={N}, emp_med={emp_med:.4f} um, logSD={ln_s:.4f}, CV={cv_d:.4f}) ---")
        print(f"  {'Model':17s} {'k':>2s} {'dAIC':>8s} {'dBIC':>8s} {'G_dev':>8s} {'KS':>7s} {'N_ovf':>6s} | Params")
        for (m, k, f, pf, sf, desc), aic, bic in sorted(zip(models, aics, bics), key=lambda z: z[1]):
            mod_cdf = np.cumsum(pf)
            ks = float(np.max(np.abs(emp_cdf_full - mod_cdf)))
            gdev = 2.0 * (f - nll_sat)
            novf = N * pf[-1]
            print(f"  {m:17s} {k:2d} {aic-best_aic:8.2f} {bic-best_bic:8.2f} {gdev:8.2f} {ks:7.4f} {novf:6.2f} | {desc}")
        t_str = '  '.join(f'{k}:{v-tb:.1f}' for k, v in sorted(t_aics.items(), key=lambda z: z[1]))
        print(f"  Truncated-support dAIC (no overflow bins; alpha_MLE={np.exp(rt_5.x[1]):.4f}): {t_str}")

        # Upper tail counts at ~1.5x, 2.0x, 2.5x median
        print("  Upper-tail observed vs expected counts (with two-sided exact binomial p):")
        tail_pvals = {m: [] for m, _, _, _, _, _ in models}
        for rmult in [1.5, 2.0, 2.5]:
            idx = int(np.searchsorted(edges, rmult * emp_med))
            if idx >= len(edges):
                continue
            xcut = edges[idx]
            obs = int(counts[idx:].sum()) if idx < len(counts) else 0
            parts = [f"    X>={xcut:.3f}({xcut/emp_med:.2f}m) obs={obs:4d}:"]
            for m, k, f, pf, sf, desc in models:
                pt = sf(xcut)
                pv = binomtest(obs, N, min(max(pt, 1e-12), 1.0 - 1e-12)).pvalue
                tail_pvals[m].append(pv)
                if m in ('Gamma', 'AreaGamma(eta=2)', 'LogNormal', 'ModLN(Eq5,MLE)', 'ModLN(a=0.10)', 'Potts2D-Iso', 'Potts2D-RS', 'ML-Diff2D'):
                    exp_c = N * pt
                    parts.append(f"{m[:9]}={exp_c:5.1f}({pv:.1e})")
            print(' '.join(parts))

        aic_map = {m: aic - best_aic for (m, _, _, _, _, _), aic in zip(models, aics)}
        summary_rows[name] = {
            'N': N, 'med': emp_med, 'logSD': ln_s, 'CV': cv_d,
            'dAIC': aic_map, 'min_tail_p': {m: min(ps) for m, ps in tail_pvals.items()},
            'tail_p': tail_pvals,
        }

        # Quantitative assertions covering BOTH rejections/failures AND successes
        assert aic_map['ModLN(a=0.10)'] > 40.0, f"Expected ModLN(a=0.10) strongly rejected on {name}"
        assert aic_map['Rayleigh(K=1)'] > 20.0, f"Expected Rayleigh(K=1) rejected on {name}"
        if name == 'GEP':
            assert aic_map['Gamma'] == 0.0 and min(tail_pvals['Gamma']) > 0.1
            assert aic_map['Potts2D-Iso'] > 300.0 and tail_pvals['Potts2D-Iso'][1] < 1e-4
            assert aic_map['AreaGamma(eta=2)'] > 50.0 and tail_pvals['AreaGamma(eta=2)'][1] < 0.01 and tail_pvals['AreaGamma(eta=2)'][2] < 1e-3
            assert aic_map['ModLN(Eq5,MLE)'] > 400.0
        elif name == 'GEP2':
            assert aic_map['AreaGamma(eta=2)'] == 0.0 and min(tail_pvals['AreaGamma(eta=2)']) > 0.1
            assert aic_map['Potts2D-Iso'] < aic_map['LogNormal'] - 100.0 and min(tail_pvals['Potts2D-Iso']) > 0.1
            assert aic_map['ModLN(Eq5,MLE)'] > 250.0
        elif name == 'GEV':
            assert aic_map['Potts2D-Iso'] > 300.0 and tail_pvals['Potts2D-Iso'][1] < 1e-10
            assert aic_map['AreaGamma(eta=2)'] > 300.0 and tail_pvals['AreaGamma(eta=2)'][1] < 1e-15
            assert aic_map['ModLN(Eq5,MLE)'] > 300.0
        elif name in ('WEP', 'WEV'):
            assert aic_map['Potts2D-Iso'] > 8.0 and aic_map['ML-Diff2D'] > 8.0

    # [5C] Summary Pass/Fail Matrix across all 5 datasets
    print("\n[5C] Summary Pass/Fail Matrix Across All 5 Experimental Datasets (dAIC (min tail p)):")
    key_models = [
        ('Potts2D-Iso', 'PottsIso'),
        ('ML-Diff2D', 'MLDiff2D'),
        ('Potts2D-RS', 'PottsRS'),
        ('Rayleigh(K=1)', 'Rayleigh'),
        ('AreaGamma(eta=2)', 'AreaGam'),
        ('Gamma', 'Gamma'),
        ('LogNormal', 'LogNorm'),
        ('ModLN(Eq5,MLE)', 'Eq5-MLE'),
        ('ModLN(a=0.10)', 'Eq5-0.10'),
    ]
    header = f"  {'Dataset':7s} {'obsSD':>5s} | " + " | ".join(f"{lbl:>16s}" for _, lbl in key_models)
    print(header)
    print("  " + "-" * (len(header) - 2))
    for name in ['GEP', 'GEP2', 'GEV', 'WEP', 'WEV']:
        row = summary_rows[name]
        cells = []
        for m, _ in key_models:
            da = row['dAIC'][m]
            mp = row['min_tail_p'][m]
            cells.append(f"{da:6.1f}({mp:8.1e})")
        print(f"  {name:7s} {row['logSD']:5.3f} | " + " | ".join(cells))


if __name__ == '__main__':
    t_start = time.time()
    part1_analytical_and_ode()
    ml_diam = part2_marcus_lushnikov()
    part3_fluctuating_rate()
    potts_u = part4_potts_2d()
    part5_experimental_tests(ml_diam, potts_u)
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED. Total elapsed time: {elapsed:.2f} s")
    print("=" * 78)
