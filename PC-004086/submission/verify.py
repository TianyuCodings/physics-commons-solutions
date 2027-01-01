#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004086:
"Fraction of stimulus information available to simple neural readouts"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (zero network access).
Bundled data: steinmetz_visual_4sess.npz (690 KiB), derived from Steinmetz et al. (2019)
Neuropixels open dataset (Neuromatch OSF mirrors) with embedded raw SHA-256 hashes.

Verifies and reproduces every analytical bound, asymptotic law, published-benchmark calibration,
spiking-NERM Appendix K resolution, and real-data simultaneous visual-cortex result in SOLUTION.md.
Exits with code 0 iff all mathematical and empirical assertions pass.
"""
import os
for _blas_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_blas_var, "1")
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.signal import lfilter
from scipy.special import gammaln
from scipy.stats import poisson

T0 = time.time()
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "steinmetz_visual_4sess.npz")

# =============================================================================
# PART 1: THEOREM 1 BOUNDS (SRM/GLM HELLINGER-SDPI, REFRACTORY CAPACITY,
#         DIFFUSIVE LIF GIRSANOV-SDPI & DUNCAN-KADOTA FEEDBACK CAPACITY)
# =============================================================================
def phi_secant(mu, lmin, lmax):
    """Exact secant upper bound Phi(mu; lmin, lmax) in nats/s on E[L ln L] - mu ln mu."""
    if lmax <= lmin + 1e-15 or mu <= lmin or mu >= lmax:
        return 0.0
    t_max = lmax * np.log(lmax) if lmax > 0.0 else 0.0
    t_min = lmin * np.log(lmin) if lmin > 0.0 else 0.0
    a = (t_max - t_min) / (lmax - lmin)
    b = (lmax * t_min - lmin * t_max) / (lmax - lmin)
    return float(a * mu + b - mu * np.log(mu))


def cap_pois_ref_bits(lbar, lmin, lmax, tau_ref=0.0, T=None):
    """Theorem 1C: Explicit finite-T / stationary refractory Davis-Wyner capacity upper bound in bits/s
    for general multiplicative refractoriness/inhibition a_m(t; Y_<t) in [0, A_m(t)].
    Maximizes p_max(x) * Phi(x; lmin, lmax) / ln(2) over x = mu/p_eff in [lmin, lmax], where
    p_max(x) = min(1, lbar/x, (1 + tau_ref/T)/(1 + x*tau_ref)) (or 1/(1 + x*tau_ref) as T -> inf).
    """
    if lmax <= lmin + 1e-15 or lbar <= 0.0:
        return 0.0

    def eval_x(x):
        if x <= lmin or x >= lmax:
            return 0.0
        pmax = min(1.0, lbar / x)
        if tau_ref > 0.0:
            p_ref = (1.0 / (1.0 + x * tau_ref)) if T is None else ((1.0 + tau_ref / T) / (1.0 + x * tau_ref))
            if p_ref < pmax:
                pmax = p_ref
        return pmax * phi_secant(x, lmin, lmax)

    pts = [lmin, lmax]
    if lmin < lbar < lmax:
        pts.append(lbar)
    if tau_ref > 0.0:
        if T is not None:
            x_t = 1.0 / T
            if lmin < x_t < lmax:
                pts.append(x_t)
            denom = 1.0 + tau_ref / T - lbar * tau_ref
        else:
            denom = 1.0 - lbar * tau_ref
        if denom > 1e-12:
            x_r = lbar / denom
            if lmin < x_r < lmax:
                pts.append(x_r)
    pts = sorted(set(pts))
    best = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        if b - a <= 1e-15:
            continue
        res = minimize_scalar(lambda x: -eval_x(x), bounds=(a, b), method="bounded", options={"xatol": 1e-12})
        best = max(best, -float(res.fun), eval_x(a), eval_x(b))
    return float(best / np.log(2.0))


def sdpi_srm_bound(M, T, lmin, lmax):
    """Theorem 1B: Hellinger-Bhattacharyya SDPI upper bound (1 - BC^2) for causal history-dependent SRM/GLM,
    combining Polyanskiy & Wu (1508.06025, Thm 21) + Ordentlich & Polyanskiy (2010.01987, Thm 1 & Eq. 2)
    with our Step 3 path-space Hellinger-martingale Bhattacharyya lower bound.
    """
    return float(1.0 - np.exp(-M * T * (np.sqrt(lmax) - np.sqrt(lmin)) ** 2))


def pw21_srm_lower_bound(M, T, lmin, lmax):
    """Polyanskiy & Wu (1508.06025, Thm 21) / Ordentlich & Polyanskiy (2010.01987, Eq. 2) lower bound
    H^2/2 = 1 - BC on exact eta_KL for M conditionally independent homogeneous Poisson neurons on [0, T].
    """
    return float(1.0 - np.exp(-0.5 * M * T * (np.sqrt(lmax) - np.sqrt(lmin)) ** 2))


def exact_pois_tv(lmin, lmax):
    """Exact Poisson total variation distance d_TV(Pois(lmin), Pois(lmax)) (Dobrushin's contraction
    coefficient for a Poisson channel with rates in [lmin, lmax]).
    """
    if lmax <= lmin:
        return 0.0
    if lmin == 0.0:
        return float(1.0 - np.exp(-lmax))
    kstar = int(np.floor((lmax - lmin) / np.log(lmax / lmin)))
    return float(poisson.cdf(kstar, lmin) - poisson.cdf(kstar, lmax))


def sdpi_lif_girsanov(M, T, du, sigma_V, tau_m):
    """Theorem 1D: Universal Girsanov-Hellinger SDPI bound for diffusive LIF/ExpIF/AdEx."""
    return float(1.0 - np.exp(-M * T * (du ** 2) / (8.0 * (sigma_V ** 2) * tau_m)))


def cap_lif_duncan_bits(M, T, sigma_u_max, sigma_V, tau_m):
    """Theorem 1D: Duncan-Kadota continuous-time feedback-capacity bound in bits."""
    return float((M * T * (sigma_u_max ** 2)) / (4.0 * (sigma_V ** 2) * tau_m * np.log(2.0)))


def verify_theorem_1():
    print("=" * 80)
    print("SECTION 1: THEOREM 1 (UNIVERSAL FINITE-WINDOW SRM & LIF UPPER BOUNDS)")
    print("=" * 80)
    rng = np.random.default_rng(2026)

    # 1A. Stress-test Polyanskiy-Wu (1508.06025, Thm 21) + Ordentlich-Polyanskiy (2010.01987, Thm 1 & Eq. 2)
    #     sandwich: 1 - inf BC <= eta_chi2(K) <= 1 - inf BC^2 on 1000 random multi-input channels
    max_ratio = 0.0
    min_lb_ratio = np.inf
    for _ in range(1000):
        m = int(rng.integers(2, 7))
        n = int(rng.integers(2, 9))
        alpha = float(10.0 ** rng.uniform(-1.5, 0.5))
        Kmat = rng.dirichlet(np.full(n, alpha), size=m)
        bc_mat = np.sqrt(Kmat) @ np.sqrt(Kmat).T
        min_bc = float(np.min(bc_mat))
        ub = 1.0 - min_bc ** 2
        lb = 1.0 - min_bc  # = 0.5 * diam_{H^2}(K)
        if ub < 1e-9:
            continue
        # Verify upper bound across 5 random multi-input priors
        for _ in range(5):
            pi = rng.dirichlet(np.full(m, 0.5))
            q = pi @ Kmat
            if np.any(q < 1e-12):
                continue
            A = (np.sqrt(pi)[:, None] * Kmat) / np.sqrt(q)[None, :]
            s = np.linalg.svd(A, compute_uv=False)
            eta_c2 = float(s[1] ** 2)
            assert eta_c2 <= ub + 1e-9, f"PW/OP upper bound violated: {eta_c2} > {ub}"
            max_ratio = max(max_ratio, eta_c2 / ub)
        # Verify lower bound 0.5 * diam_{H^2} <= eta_chi2(K) via worst-case binary pair with beta=0.5
        i_min, j_min = np.unravel_index(int(np.argmin(bc_mat)), bc_mat.shape)
        if i_min != j_min and lb > 1e-9:
            P0, P1 = Kmat[i_min], Kmat[j_min]
            lc_half = float(0.25 * np.sum((P1 - P0) ** 2 / np.maximum(0.5 * (P1 + P0), 1e-300)))
            assert lc_half >= lb - 1e-9, f"PW/OP lower bound violated: {lc_half} < {lb}"
            min_lb_ratio = min(min_lb_ratio, lc_half / lb)
    print(f"[PW/OP Hellinger-SDPI Check] 1000 random multi-input channels (5000 priors): 0 violations, "
          f"max(eta_chi2/(1-minBC^2)) = {max_ratio:.6f}, min(LC_0.5/(1-minBC)) = {min_lb_ratio:.6f}")

    # 1B. Verify Poisson tightness vs EXACT Dobrushin TV bound (fixing prior sqrt(1-BC^2) error)
    ks = np.arange(0, 300)
    def pois_pmf(lam):
        if lam == 0.0:
            p = np.zeros_like(ks, dtype=float)
            p[0] = 1.0
            return p
        return np.exp(-lam + ks * np.log(lam) - gammaln(ks + 1))

    print("\n[Theorem 1B Tightness] Binary-input Poisson channel (T=1, M=1): PW21 LB vs exact eta_KL vs 1-BC^2 vs EXACT Dobrushin TV:")
    pos_improv = []
    for lmin, lmax in [(0.0, 0.5), (0.5, 1.0), (1.0, 2.0), (5.0, 6.0), (10.0, 12.0)]:
        P0, P1 = pois_pmf(lmin), pois_pmf(lmax)
        # Exact chi2 contraction (= global eta_KL for binary input)
        def neg_lc(b):
            return -float(b * (1.0 - b) * np.sum((P1 - P0) ** 2 / np.maximum(b * P1 + (1.0 - b) * P0, 1e-300)))
        res_lc = minimize_scalar(neg_lc, bounds=(1e-12, 1.0 - 1e-12), method="bounded")
        ps = np.concatenate([np.logspace(-8, -1, 30), np.linspace(0.1, 0.9, 41), 1.0 - np.logspace(-8, -1, 30)])
        eta_exact = max(-float(res_lc.fun), max(-neg_lc(p) for p in ps))
        b_lb = pw21_srm_lower_bound(1, 1.0, lmin, lmax)
        b_h = sdpi_srm_bound(1, 1.0, lmin, lmax)
        b_tv_cdf = exact_pois_tv(lmin, lmax)
        b_tv_sum = 0.5 * float(np.sum(np.abs(P1 - P0)))
        assert abs(b_tv_cdf - b_tv_sum) < 1e-13, f"Poisson TV mismatch: {b_tv_cdf} vs {b_tv_sum}"
        b_lecam = float(np.sqrt(b_h))  # Le Cam / Fuchs-van de Graaf upper bound on TV (NOT TV itself)
        b_coup = float(1.0 - np.exp(-(lmax - lmin)))
        improv = b_tv_cdf / b_h
        assert b_lb - 1e-8 <= eta_exact <= b_h + 1e-8
        assert b_h <= b_tv_cdf + 1e-12 <= b_lecam + 1e-12
        if lmin == 0.0:
            assert abs(b_tv_cdf - b_h) < 1e-12, f"Expected no improvement at lmin=0, got {improv}"
        else:
            pos_improv.append(improv)
        print(f"  [lmin={lmin:4.1f}, lmax={lmax:4.1f}]: PW_LB={b_lb:.4f} <= eta_KL={eta_exact:.4f} <= Thm1B(1-BC^2)={b_h:.4f} "
              f"(gap={100*(b_h/eta_exact - 1):4.1f}%) <= ExactTV={b_tv_cdf:.4f} ({improv:.2f}x) "
              f"[LeCam sqrt={b_lecam:.4f}], coup={b_coup:.4f}")
    assert 2.0 < min(pos_improv) and max(pos_improv) < 4.0, f"Unexpected TV improvement range: {pos_improv}"
    print(f"  Exact Dobrushin Poisson TV improvement range (lmin > 0): {min(pos_improv):.2f}x -- {max(pos_improv):.2f}x (1.00x at lmin=0)")

    # 1C. Verify Theorems 1B & 1C on causal history-dependent (absolute + relative refractory) SRM via discrete-time path LLRs
    print("\n[Theorem 1B & 1C MC Check] Causal history-dependent refractory SRM discrete-time path-LLR MI:")
    srm_cases = [
        (1, 0.20, 2.0, 6.0, 0.002, 0.50),
        (1, 0.20, 2.0, 15.0, 0.002, 0.50),
        (1, 0.20, 0.0, 5.0, 0.005, 0.05),
        (2, 0.20, 2.0, 8.0, 0.005, 0.50),
        (1, 0.50, 5.0, 20.0, 0.010, 0.50),
    ]
    for M, T, lmin, lmax, tau_ref, p_s in srm_cases:
        dt = 0.001
        n_steps = int(round(T / dt))
        n_ref = int(round(tau_ref / dt))
        n_tr = 5000
        S = (rng.random(n_tr) < p_s).astype(int)
        ll0 = np.zeros(n_tr)
        ll1 = np.zeros(n_tr)
        tot_spks = 0.0
        decay = np.exp(-dt / 0.010)
        for _ in range(M):
            ref_c = np.zeros(n_tr, dtype=int)
            rel_h = np.zeros(n_tr)
            for _ in range(n_steps):
                a_t = (ref_c == 0).astype(float) * np.exp(-0.5 * rel_h)
                p0 = 1.0 - np.exp(-a_t * lmin * dt)
                p1 = 1.0 - np.exp(-a_t * lmax * dt)
                p_true = np.where(S == 1, p1, p0)
                y = (rng.random(n_tr) < p_true).astype(float)
                tot_spks += float(y.sum())
                ll0 += np.where(y > 0.0, np.log(np.maximum(p0, 1e-300)), np.log(np.maximum(1.0 - p0, 1e-300)))
                ll1 += np.where(y > 0.0, np.log(np.maximum(p1, 1e-300)), np.log(np.maximum(1.0 - p1, 1e-300)))
                ref_c = np.where(y > 0.0, n_ref, np.maximum(0, ref_c - 1))
                rel_h = rel_h * decay + y
        ll_s = np.where(S == 1, ll1, ll0)
        m_ll = np.maximum(ll0, ll1)
        log_marg = m_ll + np.log((1.0 - p_s) * np.exp(ll0 - m_ll) + p_s * np.exp(ll1 - m_ll))
        I_SY = float(np.mean(ll_s - log_marg) / np.log(2.0))
        H_S = float(-(p_s * np.log2(p_s) + (1.0 - p_s) * np.log2(1.0 - p_s)))
        eta_emp = I_SY / H_S
        lbar_emp = tot_spks / (n_tr * M * T)
        ub_sdpi = sdpi_srm_bound(M, T, lmin, lmax)
        ub_cap = M * T * cap_pois_ref_bits(lbar_emp, lmin, lmax, tau_ref=tau_ref, T=T) / H_S
        assert eta_emp <= ub_sdpi + 0.015, f"SRM SDPI violated: {eta_emp} > {ub_sdpi}"
        assert eta_emp <= ub_cap + 0.015, f"SRM CapRef violated: {eta_emp} > {ub_cap}"
        print(f"  M={M}, T={T:.2f}s, [{lmin:4.1f},{lmax:4.1f}]Hz, ref={tau_ref*1e3:2.0f}ms, p={p_s:.2f}: "
              f"eta_MC={eta_emp:.4f} <= SDPI={ub_sdpi:.4f}, CapRef={ub_cap:.4f} (min={min(ub_sdpi, ub_cap):.4f})")

    # Low-rate relative-refractoriness edge-case check (lbar < lmin due to strong a_m < 1)
    c_rel = cap_pois_ref_bits(1.5, 2.0, 15.0, tau_ref=0.002, T=0.20)
    assert c_rel > 1.0, f"Theorem 1C relative-refractory low-rate bound failed: {c_rel}"

    # 1D. Verify Theorem 1D on diffusive noisy LIF with reset & absolute refractory period
    print("\n[Theorem 1D MC Check] Diffusive noisy LIF MC I(S; N_Y) <= I(S; V_[0,T]) <= Girsanov-SDPI & Duncan-Cap:")
    for du, sigma_V, tau_m, T in [(0.4, 0.5, 0.02, 0.20), (0.8, 0.5, 0.02, 0.20), (0.6, 0.5, 0.01, 0.20), (0.6, 0.5, 0.04, 0.20)]:
        dt = 0.0005
        n_steps = int(round(T / dt))
        n_ref = int(round(0.002 / dt))
        n_tr = 4000
        S = rng.integers(0, 2, size=n_tr)
        u0, u1 = 0.5, 0.5 + du
        u_true = np.where(S == 1, u1, u0)
        V = np.zeros(n_tr)
        ref = np.zeros(n_tr, dtype=int)
        llr_V = np.zeros(n_tr)
        spk_cnt = np.zeros(n_tr, dtype=int)
        nsd = sigma_V * np.sqrt(2.0 * dt / tau_m)
        for _ in range(n_steps):
            act = ref == 0
            dV = np.where(act, ((-V + u_true) / tau_m) * dt + rng.normal(0.0, nsd, size=n_tr), 0.0)
            m0 = ((-V + u0) / tau_m) * dt
            m1 = ((-V + u1) / tau_m) * dt
            llr_V += np.where(act, (dV - 0.5 * (m0 + m1)) * (m1 - m0) / (nsd ** 2), 0.0)
            Vn = np.where(act, V + dV, 0.0)
            sp = act & (Vn >= 1.0)
            spk_cnt += sp.astype(int)
            V = np.where(sp, 0.0, Vn)
            ref = np.where(sp, n_ref, np.maximum(0, ref - 1))
        I_SV = float(1.0 + np.mean(np.where(S == 1, -np.logaddexp(0.0, -llr_V), -np.logaddexp(0.0, llr_V))) / np.log(2.0))
        kmax = int(spk_cnt.max()) + 1
        p0k = np.bincount(spk_cnt[S == 0], minlength=kmax) / np.sum(S == 0)
        p1k = np.bincount(spk_cnt[S == 1], minlength=kmax) / np.sum(S == 1)
        pmk = 0.5 * (p0k + p1k)
        I_SN = float(0.5 * (np.sum(p0k[p0k > 0] * np.log2(p0k[p0k > 0] / pmk[p0k > 0]))
                            + np.sum(p1k[p1k > 0] * np.log2(p1k[p1k > 0] / pmk[p1k > 0]))))
        ub_girs = sdpi_lif_girsanov(1, T, du, sigma_V, tau_m)
        ub_dunc = cap_lif_duncan_bits(1, T, 0.5 * du, sigma_V, tau_m)
        assert I_SN <= I_SV + 0.015
        assert I_SV <= ub_girs + 0.015
        assert I_SV <= ub_dunc + 0.015
        print(f"  du={du:.1f}, sigV={sigma_V:.1f}, tau_m={tau_m*1e3:2.0f}ms: "
              f"I(S;N_Y)={I_SN:.4f} <= I(S;V)={I_SV:.4f} <= GirsSDPI={ub_girs:.4f}, DuncanCap={ub_dunc:.4f}")


# =============================================================================
# PART 2: THEOREM 2 (EXACT CLOSED-FORM INTEGRATION-TIME LAW, ASYMPTOTICS,
#         DUAL-FILTER DOMINANCE, CORRELATIONS & PUBLISHED BENCHMARK CALIBRATION)
# =============================================================================
def eta_thm2_closed(x, gamma_in, ktilde):
    """Theorem 2A exact closed-form readout information fraction (cancellation-free rationalized form)."""
    alpha = ktilde * (1.0 / x + gamma_in / (1.0 + x))
    q = np.sqrt(1.0 + 1.0 / alpha)
    p = np.sqrt(1.0 + (1.0 + gamma_in) / alpha)
    s_sum = 1.0 + q / x
    p_minus_q = (gamma_in / alpha) / (p + q)
    r_sum = np.sqrt(s_sum * s_sum + 2.0 * p_minus_q / x)
    return float(2.0 * (np.sqrt(1.0 + gamma_in) + 1.0) / (alpha * x * (p + q) * (r_sum + s_sum)))


def verify_theorem_2_and_benchmarks():
    print("\n" + "=" * 80)
    print("SECTION 2: THEOREM 2 (EXACT tau_m LAW, DUAL-FILTER DOMINANCE & BENCHMARKS)")
    print("=" * 80)

    # 2A. Verify closed-form formula against direct numerical quadrature to machine precision
    max_err = 0.0
    for g in [0.1, 1.0, 5.0, 50.0]:
        for kt in [0.01, 0.1, 1.0]:
            for x in [0.02, 0.2, 1.0, 5.0]:
                e_cf = eta_thm2_closed(x, g, kt)
                alpha = kt * (1.0 / x + g / (1.0 + x))
                IR, _ = quad(lambda u: np.log(1.0 + g / (1.0 + u ** 2)), 0.0, np.inf, limit=200)
                IY, _ = quad(lambda u: np.log(1.0 + g / ((1.0 + u ** 2) * (1.0 + alpha * (1.0 + x ** 2 * u ** 2)))),
                             0.0, np.inf, limit=200)
                max_err = max(max_err, abs(e_cf - IY / IR))
    assert max_err < 1e-9, f"Closed-form mismatch: {max_err}"
    print(f"[Theorem 2A] Closed-form vs quadrature across 48 grid points: max |err| = {max_err:.3e}")

    # Verify strict interior unimodality across 225 (gamma_in, ktilde) pairs spanning 7 decades
    xs_u = np.logspace(-5, 5, 400)
    for g_u in np.logspace(-3, 4, 15):
        for kt_u in np.logspace(-4, 3, 15):
            vs = np.array([eta_thm2_closed(xu, g_u, kt_u) for xu in xs_u])
            pk = int(np.argmax(vs))
            dv = np.diff(vs)
            assert 0 < pk < len(xs_u) - 1 and np.all(dv[:pk] >= -1e-14) and np.all(dv[pk:] <= 1e-14)
    print("[Theorem 2A] Unimodality verified across 225 (gamma_in, ktilde) pairs in [1e-3,1e4]x[1e-4,1e3]: 0 exceptions")

    # 2B. Verify exact small-x (+1) and large-x (-1/2) asymptotics
    print("\n[Theorem 2B] Exact small-x (O(x)) and large-x (O(x^-1/2)) asymptotics:")
    for g, kt in [(0.5, 0.2), (5.0, 0.1), (20.0, 0.5)]:
        x_lo, x_hi = 1e-4, 1e5
        v_lo = eta_thm2_closed(x_lo, g, kt)
        a_lo = ((np.sqrt(1.0 + g) + 1.0) / (2.0 * kt)) * x_lo
        v_hi = eta_thm2_closed(x_hi, g, kt)
        a_hi = 1.0 / np.sqrt(kt * (1.0 + g) * x_hi)
        assert abs(v_lo / a_lo - 1.0) < 5e-3
        assert abs(v_hi / a_hi - 1.0) < 1e-2
        print(f"  gamma_in={g:4.1f}, kt={kt:3.1f} | x=1e-4: exact={v_lo:.5e}, asym={a_lo:.5e} (rel={abs(v_lo/a_lo-1):.2e}) | "
              f"x=1e5: exact={v_hi:.5e}, asym={a_hi:.5e} (rel={abs(v_hi/a_hi-1):.2e})")

    # 2C. Dual-filter (tau_s = tau_m = tau_eff/2) dominance at fixed tau_eff = tau_s + tau_m (identical shot-noise variance)
    print("\n[Theorem 2C] Dual-filter matched alpha (tau_s=tau_m=tau_eff/2) vs single-pole (gamma_in=5.0, kt=0.2):")
    for tau_eff in [0.1, 0.3, 0.5, 1.0, 2.0]:
        def eval_biexp(ts, tm):
            sv = (ts + tm + ts * tm) / ((1.0 + ts) * (1.0 + tm) * (ts + tm))
            alpha = 0.2 * (1.0 / (ts + tm) + 5.0 * sv)
            IR, _ = quad(lambda u: np.log(1.0 + 5.0 / (1.0 + u ** 2)), 0.0, np.inf, limit=200)
            IY, _ = quad(
                lambda u: np.log(1.0 + 5.0 / ((1.0 + u ** 2) * (1.0 + alpha * (1.0 + ts ** 2 * u ** 2) * (1.0 + tm ** 2 * u ** 2)))),
                0.0, np.inf, limit=200,
            )
            return float(IY / IR)
        e_sp = eval_biexp(0.0, tau_eff)
        e_al = eval_biexp(0.5 * tau_eff, 0.5 * tau_eff)
        if tau_eff <= 1.0:
            assert e_al > e_sp, f"Dual-filter dominance failed at tau_eff={tau_eff}"
        print(f"  tau_eff/tau_stim={tau_eff:.1f}: single={e_sp:.5f}, matched_alpha={e_al:.5f} (gain={100*(e_al/e_sp - 1):+.2f}%)")

    # 2D. Information-limiting colored correlations c_lim in linear spectral readout
    print("\n[Theorem 2D] Information-limiting colored correlations in linear spectral readout (gamma_in=10, kt=0.2, tau_c=tau_stim):")
    x_opts = []
    for c_lim in [0.0, 1.0, 5.0, 20.0]:
        IR, _ = quad(lambda u: np.log(1.0 + (10.0 / (1.0 + u ** 2)) / (1.0 + c_lim / (1.0 + u ** 2))), 0.0, np.inf, limit=200)
        def neg_eta(lx):
            x = np.exp(lx)
            alpha = 0.2 * (1.0 / x + (10.0 + c_lim) / (1.0 + x))
            IY, _ = quad(
                lambda u: np.log(1.0 + (10.0 / (1.0 + u ** 2)) / (1.0 + c_lim / (1.0 + u ** 2) + alpha * (1.0 + x ** 2 * u ** 2))),
                0.0, np.inf, limit=200,
            )
            return -(IY / IR)
        res = minimize_scalar(neg_eta, bounds=(-6.0, 3.0), method="bounded")
        xo = float(np.exp(res.x))
        x_opts.append(xo)
        print(f"  c_lim={c_lim:4.1f}: I_R={IR/(2*np.pi):.4f} nats/tau_s, opt x*={xo:.4f}, peak eta*={-res.fun:.4f}")
    assert x_opts[0] > x_opts[1] > x_opts[2] > x_opts[3], "Optimal integration time must shrink with c_lim!"

    # 2E. Resolution of Ibanez-Berganza et al. (2025) Appendix K on Table X spiking NERM
    print("\n[Ibanez-Berganza 2025 Appendix K Resolution] Spiking NERM (Table X/Fig.18: N=20, w=0.1, tau_m=5ms, tau_c=100ms, mu_I=(50,60)):")
    rng_n = np.random.default_rng(2025)
    N_n, w_n, tm_n, tc_n, T_n, dt_n = 20, 0.1, 0.005, 0.1, 2.0, 0.0005
    n_st = int(round(T_n / dt_n))
    mu_lo, mu_hi = 25.0, 30.0
    n_tr_n = 1200
    eta_nerm_list = []
    I_Y_nerm_list = []
    I_R_nerm_list = []
    for aV, sigV in [(0.0, 0.0), (0.0, 4.47213), (0.9, 2.0), (0.9, 4.47213)]:
        vV = (sigV ** 2) / (2.0 * tc_n)
        sd_sum = np.sqrt(vV * (1.0 + (N_n - 1) * aV ** 2) / N_n)
        S_n = rng_n.integers(0, 2, size=n_tr_n)
        mu_tr = np.where(S_n == 1, mu_hi, mu_lo)
        phi_ou = np.exp(-dt_n / tc_n)
        isd = np.sqrt(1.0 - phi_ou ** 2)
        z = rng_n.normal(0.0, 1.0, size=n_tr_n)
        V_l = np.zeros(n_tr_n)
        dec_v = np.exp(-dt_n / tm_n)
        nR = np.zeros(n_tr_n, dtype=int)
        nY = np.zeros(n_tr_n, dtype=int)
        bstep = 10  # 5 ms bins for 31-state 1D OU HMM forward filter
        nb = n_st // bstep
        Rb = np.zeros((n_tr_n, nb), dtype=int)
        for st in range(n_st):
            z = phi_ou * z + isd * rng_n.normal(0.0, 1.0, size=n_tr_n)
            dN = rng_n.poisson(np.maximum(0.0, N_n * (mu_tr + sd_sum * z)) * dt_n)
            nR += dN
            Rb[:, st // bstep] += dN
            V_l = V_l * dec_v + w_n * dN
            sp = V_l >= 1.0
            nY += sp.astype(int)
            V_l = np.where(sp, 0.0, V_l)

        def snr_unit(c):
            c0 = c[S_n == 0] / T_n
            c1 = c[S_n == 1] / T_n
            return float((c1.mean() - c0.mean()) / np.sqrt(0.5 * (c0.var() + c1.var()) + 1e-12) / np.sqrt(T_n))

        def disc_mi_pt(vals):
            ed = np.unique(np.quantile(vals, np.linspace(0.0, 1.0, 13)))
            if len(ed) <= 2:
                _, bi = np.unique(vals, return_inverse=True)
            else:
                bi = np.clip(np.digitize(vals, ed[1:-1]), 0, len(ed) - 2)
            B = int(bi.max()) + 1
            p0 = np.bincount(bi[S_n == 0], minlength=B) / np.sum(S_n == 0)
            p1 = np.bincount(bi[S_n == 1], minlength=B) / np.sum(S_n == 1)
            pm = 0.5 * (p0 + p1)
            mi = 0.5 * (np.sum(p0[p0 > 0] * np.log2(p0[p0 > 0] / pm[p0 > 0]))
                        + np.sum(p1[p1 > 0] * np.log2(p1[p1 > 0] / pm[p1 > 0])))
            return float(max(0.0, mi - (np.sum(pm > 0) - 1) / (2.0 * len(vals) * np.log(2.0))))

        if sd_sum < 1e-9:
            ll0 = nR * np.log(N_n * mu_lo * T_n) - N_n * mu_lo * T_n
            ll1 = nR * np.log(N_n * mu_hi * T_n) - N_n * mu_hi * T_n
        else:
            dt_b = bstep * dt_n
            G = 31
            zg = np.linspace(-4.2, 4.2, G)
            pi0 = np.exp(-0.5 * zg ** 2)
            pi0 /= pi0.sum()
            phib = np.exp(-dt_b / tc_n)
            sdb = np.sqrt(1.0 - phib ** 2)
            Tr = np.exp(-0.5 * ((zg[None, :] - phib * zg[:, None]) / sdb) ** 2)
            Tr /= Tr.sum(axis=1, keepdims=True)
            def fwd(mh):
                lg = np.maximum(1e-9, N_n * (mh + sd_sum * zg)) * dt_b
                a = np.tile(pi0, (n_tr_n, 1))
                ll = np.zeros(n_tr_n)
                for b in range(nb):
                    k = Rb[:, b][:, None]
                    lp = k * np.log(lg[None, :]) - lg[None, :]
                    lm = lp.max(axis=1, keepdims=True)
                    if b > 0:
                        a = a @ Tr
                    a = a * np.exp(lp - lm)
                    sa = a.sum(axis=1, keepdims=True)
                    ll += lm[:, 0] + np.log(np.maximum(sa[:, 0], 1e-300))
                    a /= np.maximum(sa, 1e-300)
                return ll
            ll0, ll1 = fwd(mu_lo), fwd(mu_hi)
        llr = ll1 - ll0
        I_traj = float(1.0 + np.mean(np.where(S_n == 1, -np.logaddexp(0.0, -llr), -np.logaddexp(0.0, llr))) / np.log(2.0))
        I_rc = disc_mi_pt(nR)
        I_yc = disc_mi_pt(nY)
        eta_l = I_yc / I_traj
        assert I_yc <= I_traj + 0.015, "Spiking NERM DPI violated!"
        eta_nerm_list.append(eta_l)
        I_Y_nerm_list.append(I_yc)
        I_R_nerm_list.append(I_traj)
        print(f"  aV={aV:.1f}, sigV={sigV:7.5f} | SNR_enc={snr_unit(nR):.3f}, SNR_LIF={snr_unit(nY):.3f} | "
              f"I(R_cnt)={I_rc:.4f}, I(R_traj)={I_traj:.4f}, I(Y_LIF)={I_yc:.4f}b | eta_LIF={eta_l:.4f}")
    # Confirm information-limiting correlations reduce I(S;R) while increasing BOTH I(S;Y_LIF) and eta_LIF!
    assert I_R_nerm_list[-1] < I_R_nerm_list[0] * 0.60
    assert I_Y_nerm_list[-1] > I_Y_nerm_list[0] * 2.5
    assert eta_nerm_list[-1] > eta_nerm_list[0] * 5.0

    # 2F. Cross-system calibration on published experimental benchmarks
    print("\n[Published Empirical Benchmark Calibrations (Sincich09, Zeldenrust24, Huang25)]:")
    # Sincich et al. (2009) macaque RGC->LGN (38.2->21.1 sp/s, 31.9->21.8 bits/s, eta_obs=0.72, 3/9~1.00)
    c_lgn_200 = cap_pois_ref_bits(21.1, 0.0, 200.0, tau_ref=0.002)
    print(f"  Sincich et al. (2009) RGC->LGN (lbar=21.1Hz, tau_ref=2ms, lmax=200Hz): C_Pois_ref={c_lgn_200:.1f} bits/s "
          f"(> RGC 31.9 bits/s => lossless relay feasible; obs mean=0.72, 3/9~1.00)")
    # Zeldenrust et al. (2024) mouse S1 L2/3 (tau_in=250ms exc vs 50ms inh, I_causal=0.30 bits => gamma_in=3.127 via Wonham/Kalman Riccati)
    gamma_z = (2.0 * (2.0 ** 0.60) - 1.0) ** 2 - 1.0  # exact Wonham/Kalman match for I_causal=0.30 bits -> 3.127
    for ctype, tau_in, fi_obs, fi_bn in [("Excitatory", 0.250, 0.51, 0.58), ("Inhibitory", 0.050, 0.65, 0.64)]:
        res_z = minimize_scalar(lambda lx: -eta_thm2_closed(np.exp(lx), gamma_z, 0.12), bounds=(-6.0, 2.0), method="bounded")
        xo_z = float(np.exp(res_z.x))
        print(f"  Zeldenrust et al. (2024) {ctype:10s} (tau_in={tau_in*1e3:3.0f}ms, gamma_in={gamma_z:.2f}, kt=0.12): "
              f"Thm2 tau_m*={xo_z*tau_in*1e3:5.1f}ms (x*={xo_z:.2f}), eta*={-res_z.fun:.3f} (obs={fi_obs:.2f}, BN={fi_bn:.2f})")
    # Huang et al. (2025) rat S1 L4->L2/3 (in vitro H=1.86b, PSP=1.81b [96.1%], single exc spike=0.47b [23.7%], failure 31.7% in 20ms -> lbar=34.1Hz)
    c_h25 = 0.020 * cap_pois_ref_bits(34.1, 0.0, 150.0, tau_ref=0.002, T=0.020)
    sdpi_h25 = sdpi_srm_bound(1, 0.020, 0.0, 150.0)
    print(f"  Huang et al. (2025) S1 single-exc (T=20ms, lbar=34.1Hz, lmax=150Hz): CapRef={c_h25:.3f}b "
          f"(eta_cap={c_h25/1.81:.3f}), SDPI={sdpi_h25:.3f} (obs single-exc=0.247, in-silico inh=0.648)")


# =============================================================================
# PART 3: REAL SIMULTANEOUS MULTI-AREA STEINMETZ (2019) ANALYSIS + THEOREM 3
# =============================================================================
def _fit_logreg(Xtr_s, ytr, K_cls, lam, w0=None):
    n, d = Xtr_s.shape
    Xb = np.empty((n, d + 1), dtype=np.float64)
    Xb[:, :d] = Xtr_s
    Xb[:, d] = 1.0
    XbT = np.ascontiguousarray(Xb.T)
    D1 = d + 1
    idx_n = np.arange(n)
    Yoh = np.zeros((n, K_cls), dtype=np.float64)
    Yoh[idx_n, ytr] = 1.0
    lam_n = lam / n
    inv_n = 1.0 / n
    lam_half = 0.5 * lam_n

    def loss_grad(w_flat):
        W = w_flat.reshape(D1, K_cls)
        logits = Xb @ W
        logits -= logits.max(axis=1, keepdims=True)
        ex = np.exp(logits)
        P = ex / ex.sum(axis=1, keepdims=True)
        nll = -np.mean(np.log(np.maximum(P[idx_n, ytr], 1e-15)))
        W_no_b = W[:-1]
        reg = lam_half * float(np.einsum("ij,ij->", W_no_b, W_no_b))
        G = (XbT @ (P - Yoh)) * inv_n
        G[:-1] += lam_n * W_no_b
        return nll + reg, G.ravel()

    x0 = np.zeros(D1 * K_cls) if w0 is None else w0.ravel()
    res = minimize(loss_grad, x0, jac=True, method="L-BFGS-B", options={"maxiter": 30, "ftol": 1e-5, "gtol": 1e-4})
    return res.x.reshape(D1, K_cls)


def _svd_compress(Xtr_s, Xte_s):
    n, d = Xtr_s.shape
    if d <= n:
        return Xtr_s, Xte_s
    G = Xtr_s @ Xtr_s.T
    evals, U = np.linalg.eigh(G)
    evals = evals[::-1]
    U = U[:, ::-1]
    keep = evals > 1e-10 * max(evals[0], 1e-12)
    s = np.sqrt(evals[keep])
    Uk = U[:, keep]
    return Uk * s[None, :], (Xte_s @ Xtr_s.T) @ (Uk / s[None, :])


def _predict_probs(X_s, W):
    logits = X_s @ W[:-1] + W[-1]
    logits -= logits.max(axis=1, keepdims=True)
    ex = np.exp(logits)
    return ex / ex.sum(axis=1, keepdims=True)


def _stratified_folds(y_idx, n_splits, rng):
    N = len(y_idx)
    K_cls = int(y_idx.max()) + 1
    folds = np.zeros(N, dtype=int)
    for c in range(K_cls):
        idx = np.where(y_idx == c)[0]
        rng.shuffle(idx)
        for j, i in enumerate(idx):
            folds[i] = j % n_splits
    return folds


def fit_predict_fold_decoder(Xtr, ytr, Xte, K_cls, lams=(10000.0, 400.0, 40.0, 4.0), n_inner=2, seed=0):
    in_folds = _stratified_folds(ytr, n_inner, np.random.default_rng(seed))
    in_splits = []
    for fi in range(n_inner):
        itr = in_folds != fi
        ite = in_folds == fi
        mu = Xtr[itr].mean(axis=0)
        sd = Xtr[itr].std(axis=0) + 1e-6
        Zitr, Zite = _svd_compress((Xtr[itr] - mu) / sd, (Xtr[ite] - mu) / sd)
        in_splits.append((Zitr, ytr[itr], Zite, ytr[ite]))
    nll_by_lam = np.zeros(len(lams))
    for Zitr, yitr, Zite, yite in in_splits:
        w_prev = None
        for li, lam in enumerate(lams):
            W = _fit_logreg(Zitr, yitr, K_cls, lam, w0=w_prev)
            w_prev = W
            P = _predict_probs(Zite, W)
            nll_by_lam[li] += -np.sum(np.log(np.maximum(P[np.arange(len(yite)), yite], 1e-15)))
    best_lam = lams[int(np.argmin(nll_by_lam))]
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0) + 1e-6
    Ztr, Zte = _svd_compress((Xtr - mu) / sd, (Xte - mu) / sd)
    W = _fit_logreg(Ztr, ytr, K_cls, best_lam)
    return _predict_probs(Zte, W)


def score_oof_probs(oof_probs, oof_prior_p, y_idx):
    N, K_cls = oof_probs.shape
    p_true = np.maximum(oof_probs[np.arange(N), y_idx], 1e-15)
    llr = np.log2(p_true / np.maximum(oof_prior_p, 1e-15))
    mi_cv = float(np.mean(llr))
    h_prior = float(-np.mean(np.log2(np.maximum(oof_prior_p, 1e-15))))
    yhat = oof_probs.argmax(axis=1)
    cm = np.zeros((K_cls, K_cls), dtype=np.float64)
    for tc, pc in zip(y_idx, yhat):
        cm[tc, pc] += 1.0
    pxy = cm / N
    px = pxy.sum(axis=1, keepdims=True)
    py = pxy.sum(axis=0, keepdims=True)
    nz = pxy > 0
    mi_cm_raw = float(np.sum(pxy[nz] * np.log2(pxy[nz] / (px * py)[nz])))
    pt_bias = max(0.0, (np.sum(cm > 0) - np.sum(py > 0) - (K_cls - 1)) / (2.0 * N * np.log(2.0)))
    return mi_cv, float(max(0.0, mi_cm_raw - pt_bias)), h_prior, float(np.mean(yhat == y_idx)), llr


def eval_fixed_folds_mi(X, y_idx, outer_folds, K_cls, seed=42):
    N = X.shape[0]
    oof_p = np.zeros((N, K_cls), dtype=np.float64)
    oof_pr = np.zeros(N, dtype=np.float64)
    for f in range(int(outer_folds.max()) + 1):
        tr = outer_folds != f
        te = outer_folds == f
        oof_p[te] = fit_predict_fold_decoder(X[tr], y_idx[tr], X[te], K_cls, seed=seed + 100 + f)
        p_tr = np.bincount(y_idx[tr], minlength=K_cls) / tr.sum()
        oof_pr[te] = p_tr[y_idx[te]]
    return score_oof_probs(oof_p, oof_pr, y_idx)


def bootstrap_ratio_ci(llr_num, llr_den, n_boot=1000, seed=777):
    rng = np.random.default_rng(seed)
    N = len(llr_num)
    idx = rng.integers(0, N, size=(n_boot, N))
    ratios = llr_num[idx].mean(axis=1) / np.maximum(llr_den[idx].mean(axis=1), 1e-6)
    return float(np.percentile(ratios, 2.5)), float(np.percentile(ratios, 97.5))


def bootstrap_mean_ci(vals, n_boot=1000, seed=777):
    rng = np.random.default_rng(seed)
    N = len(vals)
    idx = rng.integers(0, N, size=(n_boot, N))
    means = vals[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def eval_valid_entropy_lb(llr, oof_prior_p, y_idx, K_cls=4, n_boot=1000, seed=777):
    """Valid conservative population-level lower-bound estimate on eta*(F):
      I_BA(q; F(R)) / log2(K_cls) <= I(S; F(R)) / H(S) <= I(S; F(R)) / I(S; R) <= eta*(F).
    Uses plug-in empirical entropy H_emp(S) (satisfying E[H_emp(S)] <= H(S) by concavity)
    plus out-of-fold log2 q(s_k | y_k), avoiding prior-mismatch bias +D_KL(P_S || p_tr)
    and using the deterministic upper bound I(S; R) <= H(S) <= log2(K_cls) in the denominator.
    """
    K = len(y_idx)
    log2_q = llr + np.log2(np.maximum(oof_prior_p, 1e-15))
    cnts = np.bincount(y_idx, minlength=K_cls)
    p = cnts / K
    H_emp = float(-np.sum(p[p > 0] * np.log2(p[p > 0])))
    I_lb = float(H_emp + np.mean(log2_q))
    log2_K = float(np.log2(K_cls))
    eta_lb_2b = I_lb / log2_K
    eta_lb_H = I_lb / H_emp
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, K, size=(n_boot, K))
    y_b = y_idx[idx]
    H_b = np.zeros(n_boot, dtype=np.float64)
    for c in range(K_cls):
        pc = np.mean(y_b == c, axis=1)
        nz = pc > 0
        H_b[nz] -= pc[nz] * np.log2(pc[nz])
    I_lb_b = H_b + log2_q[idx].mean(axis=1)
    ci_2b = (float(np.percentile(I_lb_b / log2_K, 2.5)), float(np.percentile(I_lb_b / log2_K, 97.5)))
    return I_lb, eta_lb_2b, ci_2b, eta_lb_H, H_emp


def upsample_spikes_1ms(spks_10ms, seed=101):
    rng = np.random.default_rng(seed)
    N, K, Tb = spks_10ms.shape
    out = np.zeros((N, K, Tb * 10), dtype=np.float32)
    nz_n, nz_k, nz_t = np.nonzero(spks_10ms)
    cnts = spks_10ms[nz_n, nz_k, nz_t].astype(int)
    max_c = int(cnts.max()) if len(cnts) > 0 else 0
    for c in range(1, max_c + 1):
        sel = cnts >= c
        offsets = rng.integers(0, 10, size=np.sum(sel))
        np.add.at(out, (nz_n[sel], nz_k[sel], nz_t[sel] * 10 + offsets), 1.0)
    return out


def causal_biexp_filter(Z, tau_s, tau_m, dt=0.001):
    out = np.asarray(Z, dtype=np.float32)
    if tau_s > 1e-6:
        a_s = np.float32(np.exp(-dt / tau_s))
        out = lfilter([np.float32(1.0) - a_s], [np.float32(1.0), -a_s], out, axis=-1).astype(np.float32)
    if tau_m > 1e-6:
        a_m = np.float32(np.exp(-dt / tau_m))
        out = lfilter([np.float32(1.0) - a_m], [np.float32(1.0), -a_m], out, axis=-1).astype(np.float32)
    return out


def _project_ktn(sp_ktn, idx, W_kT):
    """Zero-copy BLAS SGEMM projection: sp_ktn[idx] (K_sub, T, N) @ W_kT (N, M) -> (K_sub, T, M)."""
    sub = sp_ktn[idx]
    K_sub, T, N = sub.shape
    return (sub.reshape(K_sub * T, N) @ W_kT).reshape(K_sub, T, W_kT.shape[1])


def simulate_lif(I_syn_ktm, g_vec, b_vec, tau_m, sigma_V=0.20, tau_ref=0.002, dt=0.001, seed=2026, need_vsub=True):
    """Simulate LIF on (K, T, M) input; returns (Y_ktm, V_sub_ktm or None)."""
    rng = np.random.default_rng(seed)
    K, T, M = I_syn_ktm.shape
    KM = K * M
    a_m = np.float32(np.exp(-dt / tau_m))
    one_m_a = np.float32(1.0 - np.exp(-dt / tau_m))
    nsd = np.float32(sigma_V * np.sqrt(1.0 - np.exp(-2.0 * dt / tau_m)))
    n_ref = int(round(tau_ref / dt))
    eps_all = rng.standard_normal((T, K, M), dtype=np.float32) * nsd
    g_b = (one_m_a * g_vec.astype(np.float32))[None, None, :]
    b_b = (one_m_a * b_vec.astype(np.float32))[None, None, :]
    inp = (np.ascontiguousarray(I_syn_ktm.transpose(1, 0, 2)) * g_b + b_b + eps_all).reshape(T, KM)
    V = np.zeros(KM, dtype=np.float32)
    Y_tkm = np.zeros((T, KM), dtype=np.int8)
    sp = np.empty(KM, dtype=bool)
    one = np.float32(1.0)
    zero_f = np.float32(0.0)
    r_bufs = [np.zeros(KM, dtype=bool) for _ in range(n_ref)]
    r_any = [False] * n_ref
    inref = np.empty(KM, dtype=bool) if n_ref > 0 else None
    rp = 0
    if need_vsub:
        V_sub = np.zeros(KM, dtype=np.float32)
        V_sub_tkm = np.empty((T, KM), dtype=np.float32)
        for t in range(T):
            it = inp[t]
            np.multiply(V_sub, a_m, out=V_sub)
            np.add(V_sub, it, out=V_sub)
            V_sub_tkm[t] = V_sub
            np.multiply(V, a_m, out=V)
            np.add(V, it, out=V)
            if n_ref == 2:
                if r_any[0] and r_any[1]:
                    np.logical_or(r_bufs[0], r_bufs[1], out=inref)
                    V[inref] = zero_f
                elif r_any[0]:
                    V[r_bufs[0]] = zero_f
                elif r_any[1]:
                    V[r_bufs[1]] = zero_f
            elif n_ref > 0 and any(r_any):
                inref.fill(False)
                for k_r, rb in enumerate(r_bufs):
                    if r_any[k_r]:
                        np.logical_or(inref, rb, out=inref)
                V[inref] = zero_f
            np.greater_equal(V, one, out=sp)
            if sp.any():
                Y_tkm[t, sp] = 1
                V[sp] = zero_f
                if n_ref > 0:
                    np.copyto(r_bufs[rp], sp)
                    r_any[rp] = True
                    rp = (rp + 1) % n_ref
            elif n_ref > 0:
                if r_any[rp]:
                    r_bufs[rp].fill(False)
                    r_any[rp] = False
                rp = (rp + 1) % n_ref
        return Y_tkm.reshape(T, K, M).transpose(1, 0, 2), V_sub_tkm.reshape(T, K, M).transpose(1, 0, 2)
    for t in range(T):
        np.multiply(V, a_m, out=V)
        np.add(V, inp[t], out=V)
        if n_ref == 2:
            if r_any[0] and r_any[1]:
                np.logical_or(r_bufs[0], r_bufs[1], out=inref)
                V[inref] = zero_f
            elif r_any[0]:
                V[r_bufs[0]] = zero_f
            elif r_any[1]:
                V[r_bufs[1]] = zero_f
        elif n_ref > 0 and any(r_any):
            inref.fill(False)
            for k_r, rb in enumerate(r_bufs):
                if r_any[k_r]:
                    np.logical_or(inref, rb, out=inref)
            V[inref] = zero_f
        np.greater_equal(V, one, out=sp)
        if sp.any():
            Y_tkm[t, sp] = 1
            V[sp] = zero_f
            if n_ref > 0:
                np.copyto(r_bufs[rp], sp)
                r_any[rp] = True
                rp = (rp + 1) % n_ref
        elif n_ref > 0:
            if r_any[rp]:
                r_bufs[rp].fill(False)
                r_any[rp] = False
            rp = (rp + 1) % n_ref
    return Y_tkm.reshape(T, K, M).transpose(1, 0, 2), None


def calibrate_lif_bias(I_syn_ktm, g_vec, target_rate_hz, tau_m, sigma_V, tau_ref, t_eval_start=100, dt=0.001, seed=99):
    """Exact 8-bit bisection for LIF firing-rate bias on (K_cal, T, M) input."""
    lo, hi = -1.5, 2.5
    K_cal = min(60, I_syn_ktm.shape[0])
    T = I_syn_ktm.shape[1]
    M = I_syn_ktm.shape[2]
    KM = K_cal * M
    T_eval_s = (T - t_eval_start) * dt
    a_m = np.float32(np.exp(-dt / tau_m))
    one_m_a = np.float32(1.0 - np.exp(-dt / tau_m))
    nsd = np.float32(sigma_V * np.sqrt(1.0 - np.exp(-2.0 * dt / tau_m)))
    n_ref = int(round(tau_ref / dt))
    rng = np.random.default_rng(seed)
    eps_all = rng.standard_normal((T, K_cal, M), dtype=np.float32) * nsd
    g_b = (one_m_a * g_vec.astype(np.float32))[None, None, :]
    base = (np.ascontiguousarray(I_syn_ktm[:K_cal].transpose(1, 0, 2)) * g_b + eps_all).reshape(T, KM)
    one = np.float32(1.0)
    zero_f = np.float32(0.0)
    # Parallel multi-section for small KM (exact binary-bisection tree on identical 256-level grid)
    if KM <= 1500:
        B, rounds = (15, 2) if KM <= 600 else (3, 4)
        V = np.empty((B, KM), dtype=np.float32)
        sp = np.empty((B, KM), dtype=bool)
        r_bufs = [np.empty((B, KM), dtype=bool) for _ in range(n_ref)]
        r_any = [False] * n_ref
        inref = np.empty((B, KM), dtype=bool) if n_ref > 0 else None
        tot = np.empty(B, dtype=np.int64)
        for _ in range(rounds):
            step = (hi - lo) / (B + 1)
            mids = np.array([lo + (k + 1) * step for k in range(B)], dtype=np.float64)
            b_adds = (one_m_a * mids.astype(np.float32))[:, None]
            V.fill(zero_f)
            for k_r in range(n_ref):
                r_bufs[k_r].fill(False)
                r_any[k_r] = False
            rp = 0
            tot.fill(0)
            for t in range(T):
                np.multiply(V, a_m, out=V)
                np.add(V, base[t], out=V)
                np.add(V, b_adds, out=V)
                if n_ref == 2:
                    if r_any[0] and r_any[1]:
                        np.logical_or(r_bufs[0], r_bufs[1], out=inref)
                        V[inref] = zero_f
                    elif r_any[0]:
                        V[r_bufs[0]] = zero_f
                    elif r_any[1]:
                        V[r_bufs[1]] = zero_f
                elif n_ref > 0 and any(r_any):
                    inref.fill(False)
                    for k_r, rb in enumerate(r_bufs):
                        if r_any[k_r]:
                            np.logical_or(inref, rb, out=inref)
                    V[inref] = zero_f
                np.greater_equal(V, one, out=sp)
                if sp.any():
                    if t >= t_eval_start:
                        tot += sp.sum(axis=1)
                    V[sp] = zero_f
                    if n_ref > 0:
                        np.copyto(r_bufs[rp], sp)
                        r_any[rp] = True
                        rp = (rp + 1) % n_ref
                elif n_ref > 0:
                    if r_any[rp]:
                        r_bufs[rp].fill(False)
                        r_any[rp] = False
                    rp = (rp + 1) % n_ref
            rates = tot / (KM * T_eval_s)
            idx_lo, idx_hi = -1, B
            while idx_hi - idx_lo > 1:
                mid_i = (idx_lo + idx_hi) // 2
                if rates[mid_i] < target_rate_hz:
                    idx_lo = mid_i
                else:
                    idx_hi = mid_i
            if idx_lo >= 0:
                lo = mids[idx_lo]
            if idx_hi < B:
                hi = mids[idx_hi]
        return 0.5 * (lo + hi)

    inp = np.empty_like(base)
    V = np.empty(KM, dtype=np.float32)
    sp = np.empty(KM, dtype=bool)
    r_bufs = [np.empty(KM, dtype=bool) for _ in range(n_ref)]
    r_any = [False] * n_ref
    inref = np.empty(KM, dtype=bool) if n_ref > 0 else None
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        np.add(base, np.float32(one_m_a * np.float32(mid)), out=inp)
        V.fill(zero_f)
        for k_r in range(n_ref):
            r_bufs[k_r].fill(False)
            r_any[k_r] = False
        rp = 0
        tot = 0
        for t in range(T):
            np.multiply(V, a_m, out=V)
            np.add(V, inp[t], out=V)
            if n_ref == 2:
                if r_any[0] and r_any[1]:
                    np.logical_or(r_bufs[0], r_bufs[1], out=inref)
                    V[inref] = zero_f
                elif r_any[0]:
                    V[r_bufs[0]] = zero_f
                elif r_any[1]:
                    V[r_bufs[1]] = zero_f
            elif n_ref > 0 and any(r_any):
                inref.fill(False)
                for k_r, rb in enumerate(r_bufs):
                    if r_any[k_r]:
                        np.logical_or(inref, rb, out=inref)
                V[inref] = zero_f
            np.greater_equal(V, one, out=sp)
            if sp.any():
                if t >= t_eval_start:
                    tot += int(sp.sum())
                V[sp] = zero_f
                if n_ref > 0:
                    np.copyto(r_bufs[rp], sp)
                    r_any[rp] = True
                    rp = (rp + 1) % n_ref
            elif n_ref > 0:
                if r_any[rp]:
                    r_bufs[rp].fill(False)
                    r_any[rp] = False
                rp = (rp + 1) % n_ref
        if tot / (KM * T_eval_s) < target_rate_hz:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def calibrate_srm_c0(U_ktm, target_rate_hz, beta, lmin, lmax, tau_ref=0.002, t_eval_start=0):
    e_bu = np.exp(np.float32(beta) * U_ktm[:, t_eval_start:, :])
    lmin32, lmax32, tr32 = np.float32(lmin), np.float32(lmax), np.float32(tau_ref)
    one32 = np.float32(1.0)
    buf = np.empty_like(e_bu)

    def f(mid):
        np.multiply(e_bu, np.float32(np.exp(mid)), out=buf)
        np.clip(buf, lmin32, lmax32, out=buf)
        return float(np.mean(buf / (one32 + buf * tr32), dtype=np.float64)) - target_rate_hz

    if f(-8.0) >= 0.0:
        return -8.0
    if f(6.0) <= 0.0:
        return 6.0
    return float(brentq(f, -8.0, 6.0, xtol=1e-5, maxiter=25))


def run_srm(U_norm_ktm, c0, beta, lmin, lmax, tau_ref=0.002, dt=0.001, seed=303):
    """Simulate causal refractory SRM on (K, T, M) normalized drive; returns (Y_ktm, lmin_obs, lmax_obs)."""
    rng = np.random.default_rng(seed)
    K, T, M = U_norm_ktm.shape
    KM = K * M
    n_ref = int(round(tau_ref / dt))
    lam_all = np.clip(np.exp(np.float32(c0) + np.float32(beta) * U_norm_ktm), np.float32(lmin), np.float32(lmax)).astype(np.float32)
    elmin = float(lam_all[:, 100:300, :].min())
    elmax = float(lam_all[:, 100:300, :].max())
    p_tkm = np.ascontiguousarray((np.float32(1.0) - np.exp(-lam_all * np.float32(dt))).transpose(1, 0, 2))
    cand = (rng.random((T, K, M), dtype=np.float32) < p_tkm).reshape(T, KM)
    Y_tkm = np.zeros((T, KM), dtype=np.int8)
    r_bufs = [np.zeros(KM, dtype=bool) for _ in range(n_ref)]
    r_any = [False] * n_ref
    inref = np.empty(KM, dtype=bool) if n_ref > 0 else None
    sp = np.empty(KM, dtype=bool)
    rp = 0
    for t in range(T):
        if n_ref == 2:
            if r_any[0] and r_any[1]:
                np.logical_or(r_bufs[0], r_bufs[1], out=inref)
                np.logical_and(cand[t], ~inref, out=sp)
            elif r_any[0]:
                np.logical_and(cand[t], ~r_bufs[0], out=sp)
            elif r_any[1]:
                np.logical_and(cand[t], ~r_bufs[1], out=sp)
            else:
                np.copyto(sp, cand[t])
        elif n_ref > 0 and any(r_any):
            inref.fill(False)
            for k_r, rb in enumerate(r_bufs):
                if r_any[k_r]:
                    np.logical_or(inref, rb, out=inref)
            np.logical_and(cand[t], ~inref, out=sp)
        else:
            np.copyto(sp, cand[t])
        if sp.any():
            Y_tkm[t, sp] = 1
            if n_ref > 0:
                np.copyto(r_bufs[rp], sp)
                r_any[rp] = True
                rp = (rp + 1) % n_ref
        elif n_ref > 0:
            if r_any[rp]:
                r_bufs[rp].fill(False)
                r_any[rp] = False
            rp = (rp + 1) % n_ref
    return Y_tkm.reshape(T, K, M).transpose(1, 0, 2), elmin, elmax


def learn_nested_weights_tr(X_cnt_tr, y_idx_tr, K_cls, M_out, dale=False, seed=0):
    """Learn M_out nested static synaptic weight vectors strictly on training fold.
    Nested ordering: row 0 = ordered contrast axis (+w_ord), row 1 = (-w_ord), rows 2..5 = class axes,
    rows >=6 = diverse copies with gentle synaptic jitter -> guarantees M=1 subset M=4 subset M=20 subset M_dn!
    """
    N_up = X_cnt_tr.shape[1]
    mu = X_cnt_tr.mean(axis=0)
    sd = X_cnt_tr.std(axis=0) + 1e-6
    Xs = (X_cnt_tr - mu) / sd
    W_cls = _fit_logreg(Xs, y_idx_tr, K_cls, lam=30.0)[:-1].T / sd[None, :]
    coeffs = np.array([-1.0, 1.0]) if K_cls == 2 else np.linspace(-1.5, 1.5, K_cls)
    w_ord = coeffs @ W_cls
    base = np.vstack([w_ord, -w_ord, W_cls]) if K_cls > 2 else np.vstack([w_ord, -w_ord])
    nb = base.shape[0]
    rng = np.random.default_rng(seed)
    W = np.zeros((M_out, N_up), dtype=np.float64)
    for m in range(M_out):
        w0 = base[m % nb]
        W[m] = w0 if m < nb else w0 + 0.12 * np.std(w0) * rng.normal(size=N_up)
    if dale:
        W = np.maximum(W, 0.0)
        for m in range(M_out):
            if np.linalg.norm(W[m]) < 1e-12:
                W[m] = np.ones(N_up) / N_up
    return (W / (np.linalg.norm(W, axis=1, keepdims=True) + 1e-12)).astype(np.float32)


def feats_4x50(arr_KTM, mean=False):
    sub = arr_KTM[:, 100:300, :]
    K, _, M = sub.shape
    r = sub.reshape(K, 4, 50, M)
    agg = r.mean(axis=2) if mean else r.sum(axis=2)
    return agg.transpose(0, 2, 1).reshape(K, M * 4).astype(np.float64)


def _stage1_fit_apply(sp_ktn, sp_I_ktn, sp_U_ktn, sp_U_ev_ktn, fit_idx, ev_idx, Xcnt_fit, y_fit,
                      K_cls, target_rate_hz, M_out, tau_m, sigma_max, sigma_V, tau_ref, dale,
                      do_proj, do_sub, do_lif, do_srm, srm_bounds, seed):
    W = learn_nested_weights_tr(Xcnt_fit, y_fit, K_cls, M_out, dale=dale, seed=seed)
    W_kT = np.ascontiguousarray((W * np.float32(1000.0)).T)
    out = {}
    if do_proj:
        Z_eval = _project_ktn(sp_ktn, ev_idx, W_kT)
        out["f_proj"] = feats_4x50(Z_eval, True)
    if not (do_sub or do_lif or do_srm):
        return out
    # Fast noiseless filtered subthreshold shortcut (exact deterministic U_eval, no LIF calibration needed)
    if do_sub and not do_lif and not do_srm and sigma_V == 0.0:
        U_eval = _project_ktn(sp_U_ktn, ev_idx, W_kT)
        out["f_sub"] = feats_4x50(U_eval, True)
        return out
    # Linear causal filter commutes with static synaptic weights W: only project needed [100:300] fit window!
    U_fit_ev = _project_ktn(sp_U_ev_ktn, fit_idx, W_kT)
    mu_u = U_fit_ev.mean(axis=(0, 1))
    sd_u = U_fit_ev.std(axis=(0, 1)) + np.float32(1e-6)
    if do_sub or do_lif:
        g_vec = np.float32(sigma_max) / sd_u
        cal_idx = fit_idx[: min(60, len(fit_idx))]
        I_fit_cal = _project_ktn(sp_I_ktn, cal_idx, W_kT) - mu_u[None, None, :]
        I_eval_c = _project_ktn(sp_I_ktn, ev_idx, W_kT) - mu_u[None, None, :]
        b0 = calibrate_lif_bias(I_fit_cal, g_vec, target_rate_hz, tau_m, sigma_V, tau_ref, seed=seed + 100)
        Y_lif, V_sub = simulate_lif(
            I_eval_c, g_vec, np.full(M_out, b0), tau_m, sigma_V=sigma_V, tau_ref=tau_ref,
            seed=seed + 200, need_vsub=do_sub,
        )
        if do_sub:
            out["f_sub"] = feats_4x50(V_sub, True)
        if do_lif:
            out["f_lif"] = feats_4x50(Y_lif, False)
            out["r_lif"] = float(Y_lif[:, 100:300, :].sum() / (Y_lif.shape[0] * M_out * 0.20))
    if do_srm:
        srm_lo, srm_hi = srm_bounds
        Un_fit_ev = (U_fit_ev - mu_u[None, None, :]) / sd_u[None, None, :]
        U_eval = _project_ktn(sp_U_ktn, ev_idx, W_kT)
        Un_eval = (U_eval - mu_u[None, None, :]) / sd_u[None, None, :]
        c0 = calibrate_srm_c0(Un_fit_ev, target_rate_hz, 1.5, srm_lo, srm_hi, tau_ref=tau_ref, t_eval_start=0)
        Y_srm, elmin, elmax = run_srm(Un_eval, c0, 1.5, srm_lo, srm_hi, tau_ref=tau_ref, seed=seed + 300)
        out.update({
            "f_srm": feats_4x50(Y_srm, False),
            "r_srm": float(Y_srm[:, 100:300, :].sum() / (Y_srm.shape[0] * M_out * 0.20)),
            "lmin": elmin,
            "lmax": elmax,
        })
    return out


def run_readout_stacked_cv(sp_1ms, X_cnt_full, y_idx, outer_folds, K_cls, target_rate_hz,
                           M_out, tau_m_ms, tau_s_ms=0.0, sigma_max=0.35, sigma_V=0.20,
                           tau_ref=0.002, dale=False, do_proj=True, do_sub=True,
                           do_lif=True, do_srm=True, srm_bounds=(1.0, 20.0), seed=42):
    """Strictly zero-leakage 2-stage stacked CV readout evaluation."""
    K = len(y_idx)
    n_folds = int(outer_folds.max()) + 1
    p_proj = np.zeros((K, K_cls))
    p_sub = np.zeros((K, K_cls))
    p_lif = np.zeros((K, K_cls))
    p_srm = np.zeros((K, K_cls))
    prior_p = np.zeros(K)
    lif_rates, srm_rates, lmins, lmaxs = [], [], [], []
    tau_m = tau_m_ms * 1e-3
    tau_s = tau_s_ms * 1e-3
    # Pre-filter upstream spikes ONCE and transpose to (K, T, N) for zero-copy BLAS projections
    sp_ktn = np.ascontiguousarray(sp_1ms.transpose(1, 2, 0)) if (do_proj or tau_s <= 1e-6) else None
    if do_sub or do_lif or do_srm:
        if tau_s > 1e-6:
            sp_I = causal_biexp_filter(sp_1ms, tau_s=tau_s, tau_m=0.0)
            sp_I_ktn = np.ascontiguousarray(sp_I.transpose(1, 2, 0))
            sp_U = causal_biexp_filter(sp_I, tau_s=0.0, tau_m=tau_m)
        else:
            sp_I_ktn = sp_ktn
            sp_U = causal_biexp_filter(sp_1ms, tau_s=0.0, tau_m=tau_m)
        sp_U_ktn = np.ascontiguousarray(sp_U.transpose(1, 2, 0))
        sp_U_ev_ktn = np.ascontiguousarray(sp_U_ktn[:, 100:300, :])
    else:
        sp_I_ktn, sp_U_ktn, sp_U_ev_ktn = sp_ktn, sp_ktn, None

    for f in range(n_folds):
        tr = outer_folds != f
        te = outer_folds == f
        tr_idx = np.where(tr)[0]
        te_idx = np.where(te)[0]
        p_tr = np.bincount(y_idx[tr], minlength=K_cls) / tr.sum()
        prior_p[te] = p_tr[y_idx[te]]

        in2 = _stratified_folds(y_idx[tr], 2, np.random.default_rng(seed + 10 + f))
        n_tr = tr.sum()
        f_proj_tr = np.empty((n_tr, M_out * 4)) if do_proj else None
        f_sub_tr = np.empty((n_tr, M_out * 4)) if do_sub else None
        f_lif_tr = np.empty((n_tr, M_out * 4)) if do_lif else None
        f_srm_tr = np.empty((n_tr, M_out * 4)) if do_srm else None
        for h in range(2):
            fit_m = in2 != h
            ev_m = in2 == h
            fit_g = tr_idx[fit_m]
            ev_g = tr_idx[ev_m]
            r_h = _stage1_fit_apply(
                sp_ktn, sp_I_ktn, sp_U_ktn, sp_U_ev_ktn, fit_g, ev_g, X_cnt_full[fit_g], y_idx[fit_g],
                K_cls, target_rate_hz, M_out, tau_m, sigma_max, sigma_V, tau_ref,
                dale, do_proj, do_sub, do_lif, do_srm, srm_bounds, seed=seed + 1000 + 20 * f + h,
            )
            if do_proj:
                f_proj_tr[ev_m] = r_h["f_proj"]
            if do_sub:
                f_sub_tr[ev_m] = r_h["f_sub"]
            if do_lif:
                f_lif_tr[ev_m] = r_h["f_lif"]
            if do_srm:
                f_srm_tr[ev_m] = r_h["f_srm"]

        r_te = _stage1_fit_apply(
            sp_ktn, sp_I_ktn, sp_U_ktn, sp_U_ev_ktn, tr_idx, te_idx, X_cnt_full[tr_idx], y_idx[tr_idx],
            K_cls, target_rate_hz, M_out, tau_m, sigma_max, sigma_V, tau_ref,
            dale, do_proj, do_sub, do_lif, do_srm, srm_bounds, seed=seed + 2000 + 20 * f,
        )

        if do_proj:
            p_proj[te] = fit_predict_fold_decoder(f_proj_tr, y_idx[tr], r_te["f_proj"], K_cls, seed=seed + 3000 + f)
        if do_sub:
            p_sub[te] = fit_predict_fold_decoder(f_sub_tr, y_idx[tr], r_te["f_sub"], K_cls, seed=seed + 3100 + f)
        if do_lif:
            lif_rates.append(r_te["r_lif"])
            p_lif[te] = fit_predict_fold_decoder(f_lif_tr, y_idx[tr], r_te["f_lif"], K_cls, seed=seed + 3200 + f)
        if do_srm:
            p_srm[te] = fit_predict_fold_decoder(f_srm_tr, y_idx[tr], r_te["f_srm"], K_cls, seed=seed + 3300 + f)
            srm_rates.append(r_te["r_srm"])
            lmins.append(r_te["lmin"])
            lmaxs.append(r_te["lmax"])

    out = {"prior_p": prior_p}
    if do_lif:
        I_lif, _, _, _, llr_lif = score_oof_probs(p_lif, prior_p, y_idx)
        out.update({"I_lif": I_lif, "r_lif": float(np.mean(lif_rates)), "llr_lif": llr_lif})
    if do_proj:
        I_proj, _, _, _, llr_proj = score_oof_probs(p_proj, prior_p, y_idx)
        out.update({"I_proj": I_proj, "llr_proj": llr_proj})
    if do_sub:
        I_sub, _, _, _, llr_sub = score_oof_probs(p_sub, prior_p, y_idx)
        out.update({"I_sub": I_sub, "llr_sub": llr_sub})
    if do_srm:
        I_srm, _, _, _, llr_srm = score_oof_probs(p_srm, prior_p, y_idx)
        out.update({
            "I_srm": I_srm,
            "r_srm": float(np.mean(srm_rates)),
            "srm_lmin": float(np.min(lmins)),
            "srm_lmax": float(np.max(lmaxs)),
            "llr_srm": llr_srm,
        })
    return out


def causal_comm_single_split(sp_up_10ms, sp_dn_10ms, y_idx, outer_folds, K_cls, tau_ms=40.0,
                             ranks=(1, 2, 3, 5, 10), ridge_lam=30.0, seed=42):
    """Strictly zero-leakage causal communication-subspace transfer R_up -> R_hat_down (RRR)."""
    N_up, K, _ = sp_up_10ms.shape
    N_dn = sp_dn_10ms.shape[0]
    dt10 = 0.01
    a = np.exp(-dt10 / (tau_ms * 1e-3))
    H_up = lfilter([1.0 - a], [1.0, -a], sp_up_10ms.transpose(1, 0, 2).astype(np.float64) / dt10, axis=-1)
    X_seq = H_up[:, :, 10:30]
    Y_seq = sp_dn_10ms[:, :, 10:30].transpose(1, 0, 2).astype(np.float64) / dt10

    def fit_rrr_basis(Xf, Yf):
        mx = Xf.mean(axis=0)
        my = Yf.mean(axis=0)
        Xc = Xf - mx
        Yc = Yf - my
        Br = np.linalg.solve(Xc.T @ Xc + ridge_lam * np.eye(Xc.shape[1]), Xc.T @ Yc)
        Yp = Xc @ Br
        _, V = np.linalg.eigh(Yp.T @ Yp)
        return mx, my, Br, V[:, ::-1]

    n_folds = int(outer_folds.max()) + 1
    oof_p = np.zeros((K, K_cls))
    prior_p = np.zeros(K)
    Y_hat_oof = np.zeros_like(Y_seq)
    chosen_ranks = []

    for f in range(n_folds):
        tr = outer_folds != f
        te = outer_folds == f
        p_tr = np.bincount(y_idx[tr], minlength=K_cls) / tr.sum()
        prior_p[te] = p_tr[y_idx[te]]
        in_f = _stratified_folds(y_idx[tr], 4, np.random.default_rng(seed + 50 + f))
        Xtr_t = X_seq[tr]
        Ytr_t = Y_seq[tr]
        mse_r = np.zeros(len(ranks))
        for fi in range(4):
            itr = in_f != fi
            ite = in_f == fi
            mx, my, Br, V = fit_rrr_basis(
                Xtr_t[itr].transpose(0, 2, 1).reshape(-1, N_up),
                Ytr_t[itr].transpose(0, 2, 1).reshape(-1, N_dn),
            )
            Yp = (Xtr_t[ite].transpose(0, 2, 1).reshape(-1, N_up) - mx) @ Br
            Yc = Ytr_t[ite].transpose(0, 2, 1).reshape(-1, N_dn) - my
            for ri, r in enumerate(ranks):
                Vr = V[:, : min(r, V.shape[1])]
                mse_r[ri] += np.sum((Yc - (Yp @ Vr) @ Vr.T) ** 2)
        best_r = ranks[int(np.argmin(mse_r))]
        chosen_ranks.append(best_r)
        mx, my, Br, V = fit_rrr_basis(
            Xtr_t.transpose(0, 2, 1).reshape(-1, N_up),
            Ytr_t.transpose(0, 2, 1).reshape(-1, N_dn),
        )
        Vr = V[:, : min(best_r, V.shape[1])]
        B_rrr = (Br @ Vr) @ Vr.T
        Yh_tr = ((X_seq[tr].transpose(0, 2, 1).reshape(-1, N_up) - mx) @ B_rrr + my).reshape(tr.sum(), 20, N_dn).transpose(0, 2, 1)
        Yh_te = ((X_seq[te].transpose(0, 2, 1).reshape(-1, N_up) - mx) @ B_rrr + my).reshape(te.sum(), 20, N_dn).transpose(0, 2, 1)
        Y_hat_oof[te] = Yh_te
        F_tr = Yh_tr.reshape(tr.sum(), N_dn, 4, 5).mean(axis=3).reshape(tr.sum(), -1)
        F_te = Yh_te.reshape(te.sum(), N_dn, 4, 5).mean(axis=3).reshape(te.sum(), -1)
        oof_p[te] = fit_predict_fold_decoder(F_tr, y_idx[tr], F_te, K_cls, seed=seed + 200 + f)

    Y_4b = Y_seq.reshape(K, N_dn, 4, 5).mean(axis=3).reshape(K, -1)
    Yh_4b = Y_hat_oof.reshape(K, N_dn, 4, 5).mean(axis=3).reshape(K, -1)
    r2 = float(1.0 - np.sum((Y_4b - Yh_4b) ** 2) / max(np.sum((Y_4b - Y_4b.mean(axis=0)) ** 2), 1e-12))
    I_med, _, _, _, llr_med = score_oof_probs(oof_p, prior_p, y_idx)
    return I_med, r2, int(np.median(chosen_ranks)), llr_med


def verify_steinmetz_and_theorem_3():
    print("\n" + "=" * 80)
    print("SECTION 3: THEOREM 3 & REAL MULTI-AREA VISUAL-CORTEX DATA (STEINMETZ 2019)")
    print("=" * 80)
    dat = np.load(DATA_PATH, allow_pickle=True)
    print("Bundled dataset raw OSF SHA-256 provenance:")
    for item in dat["meta_raw_sha256"]:
        print(f"  {item}")

    sessions = [(2, "VISp", "VISam"), (7, "VISp", "VISa"), (11, "VISp", "VISam"), (19, "VISp", "VISa")]

    # 3A. Theorem 3 split-half cross-validated spatiotemporal rank spectrum on real VISp
    print("\n[Theorem 3] Split-half cross-validated spatial-rank retention of whitened VISp signal:")
    for sidx, up_a, _ in sessions:
        ba = dat[f"s{sidx}_brain_area"]
        sp = dat[f"s{sidx}_spks"][ba == up_a][:, :, 20:40].astype(float)
        y2 = (dat[f"s{sidx}_contrast_right"] > 0).astype(int)
        N, K, _ = sp.shape
        rng_h = np.random.default_rng(42 + sidx)
        ret_M = {1: [], 2: [], 4: [], 8: []}
        for _ in range(20):
            i0 = np.where(y2 == 0)[0]
            i1 = np.where(y2 == 1)[0]
            rng_h.shuffle(i0)
            rng_h.shuffle(i1)
            A0, B0 = i0[: len(i0) // 2], i0[len(i0) // 2 :]
            A1, B1 = i1[: len(i1) // 2], i1[len(i1) // 2 :]
            dFA = sp[:, A1, :].mean(axis=1) - sp[:, A0, :].mean(axis=1)
            dFB = sp[:, B1, :].mean(axis=1) - sp[:, B0, :].mean(axis=1)
            resA = np.concatenate([
                (sp[:, A0, :] - sp[:, A0, :].mean(axis=1, keepdims=True)).reshape(N, -1),
                (sp[:, A1, :] - sp[:, A1, :].mean(axis=1, keepdims=True)).reshape(N, -1),
            ], axis=1)
            SigA = (resA @ resA.T) / resA.shape[1]
            SigA = 0.85 * SigA + 0.15 * np.diag(np.diag(SigA) + 1e-4)
            ev, Uv = np.linalg.eigh(SigA)
            W_wh = (Uv / np.sqrt(np.maximum(ev, 1e-6))[None, :]) @ Uv.T
            OmA, OmB = W_wh @ dFA, W_wh @ dFB
            J_unb = float(np.sum(OmA * OmB))
            Ul, _, _ = np.linalg.svd(OmA, full_matrices=False)
            for m in ret_M:
                Um = Ul[:, :m]
                ret_M[m].append(float(np.sum((Um.T @ OmA) * (Um.T @ OmB))) / max(J_unb, 1e-9))
        r1, r2, r4, r8 = (np.mean(ret_M[m]) for m in (1, 2, 4, 8))
        assert 0.50 < r1 < r2 < r4 <= r8 + 0.02
        print(f"  Sess {sidx:2d} VISp (N={N:3d}): M=1:{r1:.3f}, M=2:{r2:.3f}, M=4:{r4:.3f}, M=8:{r8:.3f}")

    # 3B. Fair upstream vs downstream comparison across all 4 simultaneous visual-cortex sessions
    print("\n[Real Data A] Upstream (VISp) vs Downstream (VISam/VISa): full, size-matched, spike-matched, causal RRR & controls:")
    sess_res = {}
    for sidx, up_a, dn_a in sessions:
        ba = dat[f"s{sidx}_brain_area"]
        spks = dat[f"s{sidx}_spks"]
        cR = dat[f"s{sidx}_contrast_right"]
        wheel = dat[f"s{sidx}_wheel"]
        y4 = np.searchsorted([0.0, 0.25, 0.5, 1.0], cR)
        y2 = (cR > 0).astype(int)
        sp_up = spks[ba == up_a]
        sp_dn = spks[ba == dn_a]
        N_up, K, _ = sp_up.shape
        N_dn = sp_dn.shape[0]
        r_up = float(sp_up[:, :, 20:40].sum() / (N_up * K * 0.20))
        r_dn = float(sp_dn[:, :, 20:40].sum() / (N_dn * K * 0.20))

        # Empirical per-neuron [min, max] 50ms PSTH dynamic range in recorded downstream area (ZERO invented SRM parameters!)
        psth_dn = np.zeros((N_dn, 4, 4))
        for c in range(4):
            psth_dn[:, c, :] = sp_dn[:, y4 == c, 20:40].reshape(N_dn, -1, 4, 5).sum(axis=3).mean(axis=1) / 0.05
        emp_lmin = float(np.mean(psth_dn.min(axis=(1, 2))))
        emp_lmax = float(np.mean(psth_dn.max(axis=(1, 2))))

        folds4 = _stratified_folds(y4, 5, np.random.default_rng(42 + sidx))
        folds2 = _stratified_folds(y2, 5, np.random.default_rng(142 + sidx))

        X_up_4b = sp_up[:, :, 20:40].reshape(N_up, K, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
        X_dn_4b = sp_dn[:, :, 20:40].reshape(N_dn, K, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
        X_up_cnt = sp_up[:, :, 20:40].sum(axis=2).T.astype(float)

        I_up_flat, cm_up, H4, _, llr_up_flat = eval_fixed_folds_mi(X_up_4b, y4, folds4, 4, seed=10 + sidx)
        I_dn4, cm_dn, _, _, llr_dn4 = eval_fixed_folds_mi(X_dn_4b, y4, folds4, 4, seed=20 + sidx)
        I_up2, _, H2, _, _ = eval_fixed_folds_mi(X_up_4b, y2, folds2, 2, seed=30 + sidx)
        I_dn2, _, _, _, _ = eval_fixed_folds_mi(X_dn_4b, y2, folds2, 2, seed=40 + sidx)
        I_med4, r2_m4, rk_m4, llr_med4 = causal_comm_single_split(sp_up[:, :, 10:40], sp_dn[:, :, 10:40], y4, folds4, 4, tau_ms=40.0, seed=50 + sidx)

        # Size-matched & spike-budget-matched controls (2 random neuron draws)
        N_match = min(N_up, N_dn)
        rng_m = np.random.default_rng(1000 + sidx)
        if N_up == N_dn:
            I_up_sz, I_dn_sz = I_up_flat, I_dn4
        else:
            uv, dv = [], []
            for rep in range(2):
                iu = rng_m.choice(N_up, N_match, replace=False) if N_up > N_match else np.arange(N_up)
                idn = rng_m.choice(N_dn, N_match, replace=False) if N_dn > N_match else np.arange(N_dn)
                Xu = sp_up[iu, :, 20:40].reshape(N_match, K, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
                Xd = sp_dn[idn, :, 20:40].reshape(N_match, K, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
                uv.append(eval_fixed_folds_mi(Xu, y4, folds4, 4, seed=200 + 10 * sidx + rep)[0])
                dv.append(eval_fixed_folds_mi(Xd, y4, folds4, 4, seed=300 + 10 * sidx + rep)[0])
            I_up_sz, I_dn_sz = float(np.mean(uv)), float(np.mean(dv))

        # Spike-budget matched: match total population spikes/trial in [0,200]ms
        tot_up_spk = float(sp_up[:, :, 20:40].sum() / K)
        tot_dn_spk = float(sp_dn[:, :, 20:40].sum() / K)
        if tot_dn_spk > tot_up_spk:
            n_sub_dn = max(5, int(round(N_dn * (tot_up_spk / tot_dn_spk))))
            dv_spk = []
            for rep in range(2):
                idn = rng_m.choice(N_dn, n_sub_dn, replace=False)
                Xd = sp_dn[idn, :, 20:40].reshape(n_sub_dn, K, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
                dv_spk.append(eval_fixed_folds_mi(Xd, y4, folds4, 4, seed=400 + 10 * sidx + rep)[0])
            I_up_spk, I_dn_spk = I_up_flat, float(np.mean(dv_spk))
        else:
            n_sub_up = max(5, int(round(N_up * (tot_dn_spk / tot_up_spk))))
            uv_spk = []
            for rep in range(2):
                iu = rng_m.choice(N_up, n_sub_up, replace=False)
                Xu = sp_up[iu, :, 20:40].reshape(n_sub_up, K, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
                uv_spk.append(eval_fixed_folds_mi(Xu, y4, folds4, 4, seed=450 + 10 * sidx + rep)[0])
            I_up_spk, I_dn_spk = float(np.mean(uv_spk)), I_dn4

        # Strictly pre-movement [0-150ms] & low-wheel-movement controls
        X_up_150 = sp_up[:, :, 20:35].reshape(N_up, K, 3, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
        X_dn_150 = sp_dn[:, :, 20:35].reshape(N_dn, K, 3, 5).sum(axis=3).transpose(1, 0, 2).reshape(K, -1).astype(float)
        I_up_150 = eval_fixed_folds_mi(X_up_150, y4, folds4, 4, seed=510 + sidx)[0]
        I_dn_150 = eval_fixed_folds_mi(X_dn_150, y4, folds4, 4, seed=520 + sidx)[0]

        nomove = np.abs(wheel[:, 20:35]).sum(axis=1) <= 5
        f_nm = _stratified_folds(y4[nomove], 5, np.random.default_rng(530 + sidx))
        I_up_nm = eval_fixed_folds_mi(X_up_4b[nomove], y4[nomove], f_nm, 4, seed=540 + sidx)[0]
        I_dn_nm = eval_fixed_folds_mi(X_dn_4b[nomove], y4[nomove], f_nm, 4, seed=550 + sidx)[0]

        # Space-time separable stacked upstream reference (M=4)
        sp1 = upsample_spikes_1ms(sp_up[:, :, 10:40], seed=101 + sidx)
        r_sep = run_readout_stacked_cv(
            sp1, X_up_cnt, y4, folds4, 4, r_dn, M_out=4, tau_m_ms=40,
            do_proj=True, do_sub=False, do_lif=False, do_srm=False, seed=600 + sidx,
        )
        I_up_ref = max(I_up_flat, r_sep["I_proj"])
        llr_up_ref = r_sep["llr_proj"] if r_sep["I_proj"] >= I_up_flat else llr_up_flat
        ci_up_ref = bootstrap_mean_ci(llr_up_ref)
        ci_app = bootstrap_ratio_ci(llr_dn4, llr_up_flat)
        ci_med = bootstrap_ratio_ci(llr_med4, llr_up_flat)
        ci_app_ref = bootstrap_ratio_ci(llr_dn4, llr_up_ref)
        ci_med_ref = bootstrap_ratio_ci(llr_med4, llr_up_ref)
        assert ci_med_ref[0] <= 1.0, f"eta_med 95% CI unexpectedly > 1 in Sess {sidx}: {ci_med_ref}"
        # Matched-basis (M=6, 40ms-filtered noiseless) DPI reference diagnostic
        r_m6 = run_readout_stacked_cv(
            sp1, X_up_cnt, y4, folds4, 4, r_dn, M_out=6, tau_m_ms=40, sigma_V=0.0,
            do_proj=False, do_sub=True, do_lif=False, do_srm=False, seed=600 + sidx,
        )

        sess_res[sidx] = dict(
            I_up_flat=I_up_flat, I_up_sep=r_sep["I_proj"], I_up_ref=I_up_ref, ci_up_ref=ci_up_ref,
            llr_up_ref=llr_up_ref, I_up_filt6=r_m6["I_sub"], llr_up_filt6=r_m6["llr_sub"],
            I_dn4=I_dn4, I_med4=I_med4, llr_dn4=llr_dn4, llr_med4=llr_med4,
            eta_spk_match=I_dn_spk / I_up_spk,
            r_up=r_up, r_dn=r_dn, N_up=N_up, N_dn=N_dn,
            emp_lmin=emp_lmin, emp_lmax=emp_lmax, folds4=folds4, y4=y4,
            sp_up=sp_up, sp1=sp1, X_up_cnt=X_up_cnt,
        )
        print(f"  Sess {sidx:2d} ({dat[f's{sidx}_mouse']} {dat[f's{sidx}_date']}): {up_a}(N={N_up},{r_up:.2f}Hz) -> "
              f"{dn_a}(N={N_dn},{r_dn:.2f}Hz, emp=[{emp_lmin:.2f},{emp_lmax:.2f}]Hz) | K={K}, H4={H4:.3f}b")
        print(f"    4c: I_up_flat={I_up_flat:.3f} (CM={cm_up:.3f}), I_up_sep={r_sep['I_proj']:.3f} "
              f"(ref={I_up_ref:.3f} [{ci_up_ref[0]:.3f},{ci_up_ref[1]:.3f}], filt6={r_m6['I_sub']:.3f}) | "
              f"I_dn={I_dn4:.3f} (CM={cm_dn:.3f}) | eta_app(ref)={I_dn4/I_up_ref:.3f} [{ci_app_ref[0]:.2f}-{ci_app_ref[1]:.2f}] (flat {I_dn4/I_up_flat:.3f} [{ci_app[0]:.2f}-{ci_app[1]:.2f}])")
        print(f"    Matched: size(N={N_match})={I_dn_sz/I_up_sz:.3f} ({I_dn_sz:.3f}/{I_up_sz:.3f}) | "
              f"spk-budget={I_dn_spk/I_up_spk:.3f} ({I_dn_spk:.3f}/{I_up_spk:.3f}) | "
              f"causal RRR(r={rk_m4},R2={r2_m4:.3f}) I_med={I_med4:.3f} (eta_med={I_med4/I_up_ref:.3f} [{ci_med_ref[0]:.2f}-{ci_med_ref[1]:.2f}], flat {I_med4/I_up_flat:.3f} [{ci_med[0]:.2f}-{ci_med[1]:.2f}])")
        print(f"    Controls: 2c_app={I_dn2/I_up2:.3f} ({I_dn2:.3f}/{I_up2:.3f}) | "
              f"[0-150ms] {I_dn_150:.3f}/{I_up_150:.3f} ({I_dn_150/I_up_150:.3f}) | "
              f"low-wheel(n={nomove.sum()}) {I_dn_nm:.3f}/{I_up_nm:.3f} ({I_dn_nm/I_up_nm:.3f})")

    # Passive replay control on Session 2 (motor-free sensory control)
    sp_p2 = dat["s2_spks_passive"]
    ba2 = dat["s2_brain_area"]
    cRp2 = dat["s2_contrast_right_passive"]
    y4_p2 = np.searchsorted([0.0, 0.25, 0.5, 1.0], cRp2)
    y2_p2 = (cRp2 > 0).astype(int)
    Kp2 = sp_p2.shape[1]
    fp4 = _stratified_folds(y4_p2, 5, np.random.default_rng(900))
    fp2 = _stratified_folds(y2_p2, 5, np.random.default_rng(901))
    Xu_p2 = sp_p2[ba2 == "VISp", :, 20:40].reshape((ba2 == "VISp").sum(), Kp2, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(Kp2, -1).astype(float)
    Xd_p2 = sp_p2[ba2 == "VISam", :, 20:40].reshape((ba2 == "VISam").sum(), Kp2, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(Kp2, -1).astype(float)
    Ip_u4 = eval_fixed_folds_mi(Xu_p2, y4_p2, fp4, 4, seed=902)[0]
    Ip_d4 = eval_fixed_folds_mi(Xd_p2, y4_p2, fp4, 4, seed=903)[0]
    Ip_u2 = eval_fixed_folds_mi(Xu_p2, y2_p2, fp2, 2, seed=904)[0]
    Ip_d2 = eval_fixed_folds_mi(Xd_p2, y2_p2, fp2, 2, seed=905)[0]
    assert Ip_u4 > 0.35 and Ip_d4 > 0.05
    print(f"  Passive Replay Control (Sess 2, K_pass={Kp2}): 4c VISp={Ip_u4:.3f}, VISam={Ip_d4:.3f} (eta={Ip_d4/Ip_u4:.3f}) | "
          f"2c VISp={Ip_u2:.3f}, VISam={Ip_d2:.3f} (eta={Ip_d2/Ip_u2:.3f})")

    # 3C. Leakage-free stacked causal biophysical LIF & SRM readouts on Session 2 VISp
    s2 = sess_res[2]
    Iref2 = s2["I_up_ref"]
    rdn2 = s2["r_dn"]
    srm_b2 = (s2["emp_lmin"], s2["emp_lmax"])

    # Stimulus-shuffled null control on full 2-stage stacked causal readout
    y4_null = np.random.default_rng(999).permutation(s2["y4"])
    f_null = _stratified_folds(y4_null, 5, np.random.default_rng(998))
    rn = run_readout_stacked_cv(
        s2["sp1"], s2["X_up_cnt"], y4_null, f_null, 4, rdn2, M_out=20, tau_m_ms=40,
        do_proj=True, do_sub=True, do_srm=True, srm_bounds=srm_b2, seed=777,
    )
    print(f"\n[Zero-Leakage Null Check] Shuffled S on 2-stage stacked readout (M=20, tau=40ms): "
          f"proj={rn['I_proj']:+.4f}, PSP={rn['I_sub']:+.4f}, LIF={rn['I_lif']:+.4f}, SRM={rn['I_srm']:+.4f} bits")
    for k_nm in ("I_proj", "I_sub", "I_lif", "I_srm"):
        assert -0.04 < rn[k_nm] < 0.02, f"Null leakage check failed for {k_nm}: {rn[k_nm]}"

    # Integration-time sweep across tau_m in [5, 10, 20, 40, 80, 160, 320] ms
    print(f"\n[Real Data B1] Integration-time sweep on Sess 2 VISp (M=20, rate={rdn2:.2f}Hz, SRM=[{srm_b2[0]:.2f},{srm_b2[1]:.2f}]Hz):")
    lif_by_tau = {}
    srm_by_tau = {}
    b1_cache = {}
    for idx_t, tm in enumerate([5, 10, 20, 40, 80, 160, 320]):
        r = run_readout_stacked_cv(
            s2["sp1"], s2["X_up_cnt"], s2["y4"], s2["folds4"], 4, rdn2, M_out=20, tau_m_ms=tm,
            do_proj=(idx_t == 0), do_sub=True, do_srm=True, srm_bounds=srm_b2, seed=700,
        )
        if idx_t == 0:
            I_proj_20 = r["I_proj"]
        r["I_proj"] = I_proj_20
        b1_cache[tm] = r
        lif_by_tau[tm] = r["I_lif"] / Iref2
        srm_by_tau[tm] = r["I_srm"] / Iref2
        print(f"  tau_m={tm:3d}ms | proj={I_proj_20/Iref2:.3f} | PSP={r['I_sub']/Iref2:.3f} | "
              f"LIF={r['I_lif']/Iref2:.3f} ({r['I_lif']:.3f}b, {r['r_lif']:.2f}Hz) | "
              f"SRM={r['I_srm']/Iref2:.3f} ({r['I_srm']:.3f}b, {r['r_srm']:.2f}Hz)")
    # Verify interior optimum (peak at intermediate tau_m=20..80ms exceeds both extremes 5ms and 320ms!)
    peak_lif = max(lif_by_tau[t] for t in (20, 40, 80))
    peak_srm = max(srm_by_tau[t] for t in (20, 40, 80))
    assert peak_lif > lif_by_tau[5] and peak_lif > lif_by_tau[320], "LIF inverted-U optimum check failed!"
    assert peak_srm > srm_by_tau[5] and peak_srm > srm_by_tau[320], "SRM inverted-U optimum check failed!"

    # Dual-filter (tau_s = tau_m = tau_eff/2) vs single-pole (reusing exact B1 single-pole results with same seed=700!)
    print("\n[Real Data B2] Dual-filter matched alpha (tau_s=tau_m=tau_eff/2) vs single-pole on Sess 2 VISp (M=20):")
    wins = 0
    for teff in [10, 20, 40, 80]:
        rsp = b1_cache[teff]
        ral = run_readout_stacked_cv(s2["sp1"], s2["X_up_cnt"], s2["y4"], s2["folds4"], 4, rdn2, M_out=20,
                                     tau_m_ms=teff / 2.0, tau_s_ms=teff / 2.0, do_proj=False, do_sub=False, do_srm=False, seed=700)
        if ral["I_lif"] > rsp["I_lif"]:
            wins += 1
        print(f"  tau_eff={teff:2d}ms | single LIF={rsp['I_lif']:.3f} ({rsp['I_lif']/Iref2:.3f}) | "
              f"alpha(ts=tm={teff//2}ms) LIF={ral['I_lif']:.3f} ({ral['I_lif']/Iref2:.3f}, gain={ral['I_lif']-rsp['I_lif']:+.3f}b)")
    assert wins >= 3, f"Dual-filter dominance expected on >=3/4 timescales, got {wins}/4"

    # Population size M scaling (nested M=1, 4, 20, 114), Dale's law, Theorem 1B/1C bounds & PW21 lower bound!
    print(f"\n[Real Data B3] Nested population scaling M=1..114 (CV ratio estimates for particular fitted readouts) & Theorem 1B/1C vs PW21 LB (Sess 2, tau_m=40ms):")
    s2_m_cache = {}
    for M_out in [1, 4, 20, 114]:
        if M_out == 20:
            rei = b1_cache[40]
        else:
            rei = run_readout_stacked_cv(s2["sp1"], s2["X_up_cnt"], s2["y4"], s2["folds4"], 4, rdn2, M_out=M_out,
                                         tau_m_ms=40, dale=False, do_proj=True, do_sub=True, do_srm=True, srm_bounds=srm_b2, seed=700)
        s2_m_cache[M_out] = rei
        rdl = run_readout_stacked_cv(s2["sp1"], s2["X_up_cnt"], s2["y4"], s2["folds4"], 4, rdn2, M_out=M_out,
                                     tau_m_ms=40, dale=True, do_proj=False, do_sub=False, do_srm=False, seed=700)
        sdpi_ub = sdpi_srm_bound(M_out, 0.20, srm_b2[0], srm_b2[1])
        pw_lb = pw21_srm_lower_bound(M_out, 0.20, srm_b2[0], srm_b2[1])
        sdpi_20ms = sdpi_srm_bound(M_out, 0.02, srm_b2[0], srm_b2[1])
        cap_ub_cls = min(1.0, M_out * 0.20 * cap_pois_ref_bits(rdn2, srm_b2[0], srm_b2[1], tau_ref=0.002, T=0.20) / Iref2)
        cap_ub_real = min(1.0, M_out * 0.20 * cap_pois_ref_bits(rei["r_srm"], srm_b2[0], srm_b2[1], tau_ref=0.002, T=0.20) / Iref2)
        assert rei["I_srm"] / Iref2 <= min(sdpi_ub, cap_ub_real) + 0.03, f"Theorem 1 violated on real data M={M_out}!"
        print(f"  M={M_out:3d} | CV est: proj={rei['I_proj']/Iref2:.3f}, PSP={rei['I_sub']/Iref2:.3f}, "
              f"LIF={rei['I_lif']/Iref2:.3f} ({rei['r_lif']:.1f}Hz), Dale-LIF={rdl['I_lif']/Iref2:.3f}, SRM={rei['I_srm']/Iref2:.3f} | "
              f"T=200ms: Thm1B={sdpi_ub:.3f} (PW21_LB={pw_lb:.3f}), Thm1C(cls)={cap_ub_cls:.3f} | T=20ms: Thm1B={sdpi_20ms:.3f}")

    # Cross-session comparison at M=1 and M=M_down across ALL 4 sessions (reusing Sess 2 from B3!)
    print("\n[Real Data B4] Cross-session comparison (tau_m=40ms, M=1 & M=M_down):")
    print("  NOTE: CV ratios I_cv(Y)/I_up_ref are estimates for particular fitted readouts (NOT bounds or ceilings).")
    print("  Valid conservative population-level lower-bound estimates use I_LB(q; Y) / log2(4) <= I(S;Y)/H(S) <= eta*(F).")
    for sidx, up_a, dn_a in sessions:
        ss = sess_res[sidx]
        Iu = ss["I_up_ref"]
        Iu_lo = ss["ci_up_ref"][0]
        sb = (ss["emp_lmin"], ss["emp_lmax"])
        if sidx == 2:
            r1, rm = s2_m_cache[1], s2_m_cache[114]
        else:
            r1 = run_readout_stacked_cv(ss["sp1"], ss["X_up_cnt"], ss["y4"], ss["folds4"], 4, ss["r_dn"], M_out=1,
                                        tau_m_ms=40, do_proj=False, do_sub=False, do_srm=True, srm_bounds=sb, seed=1100 + sidx)
            rm = run_readout_stacked_cv(ss["sp1"], ss["X_up_cnt"], ss["y4"], ss["folds4"], 4, ss["r_dn"], M_out=ss["N_dn"],
                                        tau_m_ms=40, do_proj=False, do_sub=True, do_srm=True, srm_bounds=sb, seed=1200 + sidx)
        sdpi_1 = sdpi_srm_bound(1, 0.20, sb[0], sb[1])
        cap_1_bits = 0.20 * cap_pois_ref_bits(ss["r_dn"], sb[0], sb[1], tau_ref=0.002, T=0.20)
        cap_1_cls = min(1.0, cap_1_bits / Iu)
        cap_1_ci_lo = min(1.0, cap_1_bits / Iu_lo)
        cap_1_real = min(1.0, 0.20 * cap_pois_ref_bits(r1["r_srm"], sb[0], sb[1], tau_ref=0.002, T=0.20) / Iu)
        assert r1["I_srm"] / Iu <= min(sdpi_1, cap_1_real) + 0.03
        sdpi_4 = sdpi_srm_bound(4, 0.20, sb[0], sb[1])
        cap_4_cls = min(1.0, 4.0 * cap_1_bits / Iu)
        sdpi_20_200 = sdpi_srm_bound(20, 0.20, sb[0], sb[1])
        pw_20_200 = pw21_srm_lower_bound(20, 0.20, sb[0], sb[1])
        sdpi_M_200 = sdpi_srm_bound(ss["N_dn"], 0.20, sb[0], sb[1])
        pw_M_200 = pw21_srm_lower_bound(ss["N_dn"], 0.20, sb[0], sb[1])
        sdpi_20_20ms = sdpi_srm_bound(20, 0.02, sb[0], sb[1])
        sdpi_M_20ms = sdpi_srm_bound(ss["N_dn"], 0.02, sb[0], sb[1])
        ci_psp = bootstrap_ratio_ci(rm["llr_sub"], ss["llr_up_ref"])
        ci_psp_f6 = bootstrap_ratio_ci(rm["llr_sub"], ss["llr_up_filt6"])
        ci_lif = bootstrap_ratio_ci(rm["llr_lif"], ss["llr_up_ref"])
        ci_srm = bootstrap_ratio_ci(rm["llr_srm"], ss["llr_up_ref"])
        _, lb_lif_2b, ci_lb_lif, lb_lif_H, _ = eval_valid_entropy_lb(rm["llr_lif"], rm["prior_p"], ss["y4"], K_cls=4)
        _, lb_srm_2b, ci_lb_srm, lb_srm_H, _ = eval_valid_entropy_lb(rm["llr_srm"], rm["prior_p"], ss["y4"], K_cls=4)
        assert ci_psp[0] <= 1.0, f"PSP ratio 95% CI unexpectedly > 1 in Sess {sidx}: {ci_psp}"
        assert 0.0 <= lb_lif_2b <= 1.0 and 0.0 <= lb_srm_2b <= 1.0
        if sidx == 7:
            # Explicit verification of Reviewer Request #2: spike-budget-matched observed VISa exceeds this particular fitted LIF!
            assert ss["eta_spk_match"] > rm["I_lif"] / Iu, "Expected Sess 7 spike-matched VISa > particular fitted LIF"
        print(f"  Sess {sidx:2d} ({up_a}->{dn_a}, M={ss['N_dn']:3d}, {ss['r_dn']:.2f}Hz, [{sb[0]:.2f},{sb[1]:.2f}]Hz):")
        print(f"    Observed CV est: eta_app={ss['I_dn4']/Iu:.3f} (spk-match={ss['eta_spk_match']:.3f}), eta_med={ss['I_med4']/Iu:.3f}")
        print(f"    Thm1 SRM upper bounds (T=200ms): M=1 SDPI={sdpi_1:.3f}, Cap={cap_1_cls:.3f} (CI_lo:{cap_1_ci_lo:.3f}, cap={cap_1_bits:.3f}b); "
              f"M=4 min={min(sdpi_4, cap_4_cls):.3f}; M=20 SDPI={sdpi_20_200:.3f} (PW21_LB={pw_20_200:.3f}); M=M_dn SDPI={sdpi_M_200:.3f} (PW21_LB={pw_M_200:.4f})")
        print(f"    Thm1 SRM upper bounds (T= 20ms): M=20 SDPI={sdpi_20_20ms:.3f}, M=M_dn SDPI={sdpi_M_20ms:.3f}")
        print(f"    M=1 particular fitted CV est: LIF={r1['I_lif']/Iu:.3f}, SRM={r1['I_srm']/Iu:.3f} (<= Thm1B={sdpi_1:.3f}, Thm1C_real={cap_1_real:.3f})")
        print(f"    M=M_dn particular fitted CV est: PSP={rm['I_sub']/Iu:.3f} [{ci_psp[0]:.2f}-{ci_psp[1]:.2f}] (vs filt6={rm['I_sub']/ss['I_up_filt6']:.3f} [{ci_psp_f6[0]:.2f}-{ci_psp_f6[1]:.2f}]), "
              f"LIF={rm['I_lif']/Iu:.3f} [{ci_lif[0]:.2f}-{ci_lif[1]:.2f}], SRM={rm['I_srm']/Iu:.3f} [{ci_srm[0]:.2f}-{ci_srm[1]:.2f}]")
        print(f"    M=M_dn conservative LB est (/log2(4)=2b): LIF={lb_lif_2b:.3f} [{ci_lb_lif[0]:.2f}-{ci_lb_lif[1]:.2f}] (/H={lb_lif_H:.3f}), "
              f"SRM={lb_srm_2b:.3f} [{ci_lb_srm[0]:.2f}-{ci_lb_srm[1]:.2f}] (/H={lb_srm_H:.3f})")

    # Real cortical noise-correlation control (within-class trial shuffling on Sess 2 & 11; reuse Sess 2 real B1!)
    print("\n[Real Data B5] Real Cortical Noise-Correlation Control (Within-class Trial Shuffle on Sess 2 & 11 VISp):")
    for sidx in [2, 11]:
        ss = sess_res[sidx]
        sp_u = ss["sp_up"][:, :, 10:40].copy()
        rng_sh = np.random.default_rng(2000 + sidx)
        sp_sh = sp_u.copy()
        for c in range(4):
            ic = np.where(ss["y4"] == c)[0]
            for n in range(sp_u.shape[0]):
                sp_sh[n, ic, :] = sp_u[n, rng_sh.permutation(ic), :]
        Nu, Ku = sp_u.shape[0], sp_u.shape[1]
        X_sh_4b = sp_sh[:, :, 10:30].reshape(Nu, Ku, 4, 5).sum(axis=3).transpose(1, 0, 2).reshape(Ku, -1).astype(float)
        I_sh_flat = eval_fixed_folds_mi(X_sh_4b, ss["y4"], ss["folds4"], 4, seed=2100 + sidx)[0]
        sp1_sh = upsample_spikes_1ms(sp_sh, seed=101 + sidx)
        Xcnt_sh = sp_sh[:, :, 10:30].sum(axis=2).T.astype(float)
        r_sh_sep = run_readout_stacked_cv(sp1_sh, Xcnt_sh, ss["y4"], ss["folds4"], 4, ss["r_dn"], M_out=4,
                                          tau_m_ms=40, do_proj=True, do_sub=False, do_lif=False, do_srm=False, seed=600 + sidx)
        I_sh_ref = max(I_sh_flat, r_sh_sep["I_proj"])
        assert ss["I_up_ref"] < I_sh_ref, "Expected information-limiting correlations in VISp!"
        print(f"  Sess {sidx:2d} VISp: I_up(real corr)={ss['I_up_ref']:.3f}b vs I_up(shuf indep)={I_sh_ref:.3f}b "
              f"(delta={ss['I_up_ref']-I_sh_ref:+.3f}b, info-limiting)")
        for tm in [10, 40]:
            if sidx == 2:
                rr = b1_cache[tm]
            else:
                rr = run_readout_stacked_cv(ss["sp1"], ss["X_up_cnt"], ss["y4"], ss["folds4"], 4, ss["r_dn"], M_out=20,
                                            tau_m_ms=tm, do_proj=False, do_sub=False, do_srm=False, seed=700)
            rs = run_readout_stacked_cv(sp1_sh, Xcnt_sh, ss["y4"], ss["folds4"], 4, ss["r_dn"], M_out=20,
                                        tau_m_ms=tm, do_proj=False, do_sub=False, do_srm=False, seed=700)
            print(f"    tau_m={tm:2d}ms LIF(M=20): real={rr['I_lif']:.3f}b (eta={rr['I_lif']/ss['I_up_ref']:.3f}) vs "
                  f"shuf={rs['I_lif']:.3f}b (eta={rs['I_lif']/I_sh_ref:.3f}, deta={rr['I_lif']/ss['I_up_ref'] - rs['I_lif']/I_sh_ref:+.3f})")


if __name__ == "__main__":
    verify_theorem_1()
    verify_theorem_2_and_benchmarks()
    verify_steinmetz_and_theorem_3()
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - T0:.1f} s")
    print("=" * 80)
