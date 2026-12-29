#!/usr/bin/env python3
"""
Self-contained verification suite for Physics Commons PC-001411 (Revision 2):
  "Time-to-solution scaling of non-stoquastic quantum annealing"

Requirements verified:
  - Python 3 stdlib + numpy + scipy ONLY (no external packages, no network)
  - Total runtime < 5 minutes
  - Reproduces and asserts every quantitative result in SOLUTION.md & CHANGES.md:
      1. Published baseline reproductions: Capecci et al. (arXiv:2606.09995, Fig. 1d)
         and Albash (PRA 99, 042334, 2019, Fig. 10a).
      2. Restated Theorem 1 (exact local stability of m_z=0 excluding continuous transitions
         for all T>0, AND exact necessary and sufficient existence conditions 0 < T < T_F(s,lam)
         <= c_c * T_c^cl(p) for an ordered ferromagnetic phase and hence a first-order transition,
         with exact fixed-lambda ceiling T_max(lam) = lam * T_c^cl(p) and complete-schedule
         ceiling T_c^cl(p)), Theorem 2 (small-T barrier scaling down to T=1e-18), classical
         s=1 barriers, and full-2^N SU(2) quantum partition-function convergence up to N=160.
      3. Exact Schur-Weyl O(N^3) reduction of the full-2^N independent-qubit Ohmic Adiabatic
         Master Equation (AME) validated to <1e-8 vs brute-force 2^N x 2^N integration at N=4,6
         (p-spin) and N=4 (weak-strong), exact Gibbs stationary state ||W p_Gibbs|| < 1e-13,
         and machine-precision (<1e-12) validation of the substepped Chebyshev Markov expm solver.
      4. Full-2^N open-system AME on p=5 p-spin up to N=48 (dim = 2^48 = 2.81e14):
         (a) Explicit time-step (nsteps / dt) convergence checks at small and large tf, plus
             local avoided-crossing s-grid refinement check at N=48;
         (b) Strictly matched (eta, T, N) collective-vs-independent bath comparisons across ALL
             three protocols (Stoquastic lam=0, Albash lam=2.75, Capecci A=0.9) and ALL three
             (eta, T) regimes ((1e-3, 0.20), (1e-2, 0.20), (1e-2, 0.50)), optimized over common
             wide anneal-time grids (tf = 1 .. 131072 / 65536, plus fine collective points),
             demonstrating BOTH the true matched 700x-40,000x independent-bath penalty AND
             the complete reversal under realistic independent baths in which stoquastic QA
             outperforms both frustrated non-stoquastic protocols at every tested N=8..48.
      5. Theorem 3 & Structural Dichotomy on Albash's 2-local Weak-Strong Cluster (unfrustrated
         bipartite XX catalyst): positive T_crit(lam) > 0, O(1) gap opening, surviving
         open-system independent-bath advantage at T < T_crit over a common wide tf grid (4..64)
         for both lam=0 and lam=2.275, collapse at T ~ T_crit, exact classical coexistence,
         and classical dequantization via non-equilibrium SA and cold O(2) SVMC.
      6. Geometrically local Two-Ring Ising (Albash 2019 Sec. IV & Capecci 2606.09995 Sec. 4):
         symmetry-sector inversion into (+,-), exact N=8 full-2^N independent-qubit AME leakage,
         FWHT vs dense eigh validation, static ICE scaling (N=8..14) with 2,000-resample matched-
         window paired bootstrap CIs, and complete classical superiority via exact O(N) treewidth-3
         transfer matrix (up to N=1024), black-box PT-ICM, and tuned SA (polynomial vs exponential).
"""
import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_var] = "1"

import time
import math
import multiprocessing as mp
from math import comb
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigh, expm
from scipy.optimize import minimize_scalar, brentq
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
from scipy.special import gammaln, ive

_MP_CTX = mp.get_context("spawn")


# ============================================================================
# SHARED UTILITIES & EXACT MARKOV EXPONENTIATORS
# ============================================================================

def markov_expm_vec(W, max_out, dt, p):
    """Exact scaling-and-Taylor action exp(dt * W) @ p for a Markov rate matrix W (||h*W||_1 <= 0.5)."""
    norm1 = dt * 2.0 * float(max_out)
    if norm1 == 0.0:
        return p.copy()
    m_sub = max(1, int(math.ceil(norm1 / 0.5)))
    h = dt / m_sub
    v = p.astype(np.float64, copy=True)
    for _ in range(m_sub):
        term = v
        acc = v.copy()
        for k in range(1, 22):
            term = (h / k) * (W @ term)
            acc += term
            if float(np.max(np.abs(term))) < 1e-15:
                break
        v = acc
    return v


def cheb_markov_expm_vec(W, max_out, dt, p, tol=1e-16, a_max=100.0):
    """
    Exact substepped Chebyshev expansion of exp(dt * W) @ p for any KMS-reversible Markov rate
    matrix W (similar to a real symmetric negative-semidefinite matrix, spectrum in [-2*max_out, 0]).
    Uses exponentially scaled modified Bessel functions ive(k, a) = exp(-a)*I_k(a); O(sqrt(dt*max_out))
    matvecs per substep and machine-precision agreement (<1e-12) with markov_expm_vec.
    """
    if max_out <= 0.0 or dt <= 0.0:
        return p.copy()
    R = 2.0 * float(max_out)
    a_tot = 0.5 * R * dt
    if a_tot <= 1.5:
        return markov_expm_vec(W, max_out, dt, p)
    n_sub = max(1, int(math.ceil(a_tot / a_max)))
    a = a_tot / n_sub
    inv_half_R = 2.0 / R
    M = int(math.ceil(math.sqrt(90.0 * a) + 40))
    cs = ive(np.arange(M + 1), a)
    nz = np.where(cs > tol * 0.05)[0]
    M_eff = int(nz[-1]) if len(nz) else 0
    v = p.astype(np.float64, copy=True)
    for _ in range(n_sub):
        t0 = v
        acc = cs[0] * t0
        if M_eff >= 1:
            t1 = t0 + inv_half_R * (W @ t0)
            acc = acc + (2.0 * cs[1]) * t1
            for k in range(2, M_eff + 1):
                t2 = 2.0 * (t1 + inv_half_R * (W @ t1)) - t0
                acc += (2.0 * cs[k]) * t2
                t0, t1 = t1, t2
        v = acc
    return v


def tts99(work, p):
    if p >= 0.99:
        return float(work)
    if p <= 1e-15:
        return float('inf')
    return float(work) * math.log(0.01) / math.log1p(-p)


def log_mult(N, S):
    """Exact log degeneracy d(N, S) = (2S+1)/(N/2+S+1) * C(N, N/2-S) of SU(2) spin-S irrep."""
    k = int(round(0.5 * N - S))
    return (math.log(2.0 * S + 1.0)
            - math.log(0.5 * N + S + 1.0)
            + float(gammaln(N + 1.0) - gammaln(k + 1.0) - gammaln(N - k + 1.0)))


def sw_coeffs(N, S):
    """Exact Schur-Weyl Clebsch-Gordan weights for sum_{i=1}^N sigma_i^z (.) sigma_i^z."""
    c0 = (N + 2.0) / (S * (S + 1.0)) if S > 0.0 else 0.0
    cm = (N + 2.0 * S + 2.0) / (S * (2.0 * S + 1.0)) if S >= 1.0 else 0.0
    cp = (N - 2.0 * S) / ((S + 1.0) * (2.0 * S + 1.0)) if S < 0.5 * N - 1e-9 else 0.0
    return c0, cm, cp


def gamma_ohmic_vec(w, eta, beta, wc=8.0 * math.pi):
    """Ohmic KMS spectral density gamma(w) = 2*pi*eta*w*exp(-|w|/wc)/(1 - exp(-beta*w))."""
    w = np.asarray(w, dtype=np.float64)
    out = np.empty_like(w, dtype=np.float64)
    if not np.isfinite(beta):
        pos = w > 1e-14
        out[~pos] = 0.0
        out[pos] = 2.0 * math.pi * eta * w[pos] * np.exp(-w[pos] / wc)
        return out
    small = np.abs(w) < 1e-10
    out[small] = (2.0 * math.pi * eta / beta) * (1.0 + 0.5 * beta * w[small])
    ns = ~small
    wn = w[ns]
    bw = beta * wn
    res = np.zeros_like(wn)
    hi = bw > 35.0
    lo = bw < -35.0
    mid = (~hi) & (~lo)
    res[hi] = 2.0 * math.pi * eta * wn[hi] * np.exp(-wn[hi] / wc)
    lo_ok = lo & (bw > -700.0)
    res[lo_ok] = 2.0 * math.pi * eta * (-wn[lo_ok]) * np.exp(bw[lo_ok] + wn[lo_ok] / wc)
    res[mid] = 2.0 * math.pi * eta * wn[mid] * np.exp(-np.abs(wn[mid]) / wc) / (-np.expm1(-bw[mid]))
    out[ns] = res
    return out


def spin_ops_1d(S):
    m = np.arange(-S, S + 0.5, 1.0)
    d = len(m)
    Sz = np.diag(m)
    if d > 1:
        off = 0.5 * np.sqrt(S * (S + 1.0) - m[:-1] * (m[:-1] + 1.0))
        Sx = np.diag(off, 1) + np.diag(off, -1)
    else:
        Sx = np.zeros((1, 1))
    return m, Sz, Sx


def precompute_pspin_sw(N, p=5):
    smin = 0.5 if (N % 2) else 0.0
    ops = []
    S = smin
    while S <= 0.5 * N + 1e-9:
        m, Sz, Sx = spin_ops_1d(S)
        Hc = np.diag(-N * ((2.0 * m / N) ** p))
        Hd = -2.0 * Sx
        Hcat = (4.0 / N) * (Sx @ Sx)
        c0, cm, cp = sw_coeffs(N, S)
        fd = np.sqrt(np.maximum(0.0, S * S - m[1:-1] ** 2)) if len(m) >= 3 else np.array([])
        fu = np.sqrt(np.maximum(0.0, (S + 1.0) ** 2 - m ** 2)) if S < 0.5 * N - 1e-9 else np.array([])
        ops.append((S, m, Hc, Hd, Hcat, c0, cm, cp, fd, fu))
        S += 1.0
    return ops


def build_two_ring_edges(N):
    L = N // 2
    edges = []
    for r in (0, L):
        for i in range(L):
            u = r + i
            v = r + (i + 1) % L
            J = -0.5 if (i == 0 or (i + 1) % L == 0) else -1.0
            edges.append((u, v, J))
    edges.append((0, L, -1.0))
    edges.append((L // 2, L + L // 2, 5.0 / 6.0))
    return edges


# ============================================================================
# SECTION 1: BASELINE REPRODUCTIONS (2606.09995 & ALBASH 2019)
# ============================================================================

def verify_baselines():
    print("\n" + "=" * 78)
    print("SECTION 1: PUBLISHED BASELINE REPRODUCTIONS (2606.09995 & ALBASH 2019)")
    print("=" * 78)

    Ns = np.arange(10, 61, 5)
    for A, pub in [(0.7, (-1.34, -8.68e-2, 5.43e-4)), (0.9, (-2.23, -9.46e-2, 6.84e-4))]:
        gaps = []
        s_grid = np.linspace(0.30, 0.50, 201)
        for N in Ns:
            S = 0.5 * N
            m, _, Sx = spin_ops_1d(S)
            Hc = np.diag(-N * ((2.0 * m / N) ** 5))
            Hd = -2.0 * Sx
            Hcat = (4.0 / N) * (Sx @ Sx)
            mg, sg = 1e9, 0.4
            for s in s_grid:
                lam = 1.0 - A * math.sin(math.pi * s)
                ev = eigh(s * lam * Hc + s * (1.0 - lam) * Hcat + (1.0 - s) * Hd,
                          subset_by_index=[0, 1], eigvals_only=True)
                g = float(ev[1] - ev[0])
                if g < mg:
                    mg, sg = g, s
            for s in np.linspace(sg - 0.002, sg + 0.002, 41):
                lam = 1.0 - A * math.sin(math.pi * s)
                ev = eigh(s * lam * Hc + s * (1.0 - lam) * Hcat + (1.0 - s) * Hd,
                          subset_by_index=[0, 1], eigvals_only=True)
                mg = min(mg, float(ev[1] - ev[0]))
            gaps.append(mg)
        c2, c1, c0 = np.polyfit(Ns, np.log(gaps), 2)
        print(f"  [2606.09995 Fig. 1d] p=5, A={A}: fit=({c0:.3f}, {c1:.4e}, {c2:.4e}) vs pub={pub}")
        assert abs(c0 - pub[0]) < 0.02 and abs(c1 - pub[1]) < 1e-3 and abs(c2 - pub[2]) < 1e-5

    def two_ring_gap_Spp(N, lam):
        dim = 1 << N
        L = N // 2
        edges = build_two_ring_edges(N)
        idx = np.arange(dim, dtype=np.int64)
        P_img = (dim - 1) ^ idx
        S_img = ((idx & ((1 << L) - 1)) << L) | (idx >> L)
        PS_img = P_img[S_img]
        reps = np.minimum(np.minimum(idx, P_img), np.minimum(S_img, PS_img))
        uniq_reps = np.unique(reps)
        rep_to_id = np.full(dim, -1, dtype=np.int32)
        rep_to_id[uniq_reps] = np.arange(len(uniq_reps), dtype=np.int32)
        orb_id = rep_to_id[reps]
        orb_size = np.bincount(orb_id).astype(np.float64)
        n_orb = len(uniq_reps)

        ez = np.zeros(n_orb, dtype=np.float64)
        for u, v, J in edges:
            ez += J * (1.0 - 2.0 * ((uniq_reps >> u) & 1)) * (1.0 - 2.0 * ((uniq_reps >> v) & 1))

        def build_sym_op(flip_masks, coeff):
            rows, cols, vals = [], [], []
            for mask in flip_masks:
                src = np.arange(n_orb, dtype=np.int32)
                dst = orb_id[uniq_reps ^ mask]
                rows.append(dst); cols.append(src)
                vals.append(coeff * np.sqrt(orb_size[src] / orb_size[dst]))
            return csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                              shape=(n_orb, n_orb))

        Hx = build_sym_op([1 << i for i in range(N)], -1.0)
        Hcat = build_sym_op([(1 << u) ^ (1 << v) for (u, v, _) in edges], 1.0)
        Hz_sp = csr_matrix((ez, (np.arange(n_orb), np.arange(n_orb))), shape=(n_orb, n_orb))

        def gap_at(s):
            H = s * Hz_sp + (1.0 - s) * Hx + lam * s * (1.0 - s) * Hcat
            if n_orb <= 80:
                ev = eigh(H.toarray(), subset_by_index=[0, 1], eigvals_only=True)
            else:
                ev = np.sort(eigsh(H, k=2, which='SA', tol=1e-9, return_eigenvectors=False))
            return float(ev[1] - ev[0])

        s_grid = np.linspace(0.55, 0.99, 60)
        vals = [gap_at(float(s)) for s in s_grid]
        mg = min(vals)
        for i in range(1, len(s_grid) - 1):
            if vals[i] <= vals[i - 1] and vals[i] <= vals[i + 1]:
                r = minimize_scalar(gap_at, bounds=(float(s_grid[i - 1]), float(s_grid[i + 1])),
                                    method='bounded', options={'xatol': 1e-6})
                mg = min(mg, float(r.fun))
        return mg

    Ns_tr = np.array([8, 10, 12, 14])
    for lam, pub_sl, tol in [(0.0, -0.62, 0.02), (-2.0, -0.31, 0.03)]:
        gs = [two_ring_gap_Spp(int(N), lam) for N in Ns_tr]
        sl = float(np.polyfit(Ns_tr, np.log(gs), 1)[0])
        print(f"  [Albash 2019 Fig. 10a] two-ring S'' lam={lam:4.1f} (N=8..14): slope={sl:+.4f} vs pub={pub_sl:+.2f}")
        assert abs(sl - pub_sl) < tol
    print("  [PASS] Section 1 baseline reproductions verified!")


# ============================================================================
# SECTION 2: RESTATED THEOREM 1 (EXACT ORDERED-PHASE BOUNDARY) & THEOREM 2
# ============================================================================

def H2_scalar(x):
    if x <= 0.0 or x >= 1.0:
        return 0.0
    return -x * math.log(x) - (1.0 - x) * math.log(1.0 - x)


def classical_Tc_pspin(p):
    """Exact classical p-spin first-order Curie temperature T_c^cl(p) = max_{m in (0,1]} m^p / (ln2 - H2((1+m)/2))."""
    res = minimize_scalar(
        lambda m: -(m ** p) / (math.log(2.0) - H2_scalar(0.5 * (1.0 + m))),
        bounds=(1e-6, 1.0 - 1e-12),
        method='bounded',
        options={'xatol': 1e-13},
    )
    return float(-res.fun), float(res.x)


def phi_min_over_mx(mz, p, cc, ck, cd, T):
    """Exact global minimum of variational free energy Phi(T; mz, mx) over |mx| <= sqrt(1 - mz^2)."""
    if mz >= 1.0 - 1e-15:
        return -cc * (mz ** p), 0.0
    max_mx = math.sqrt(max(0.0, 1.0 - mz * mz))
    if cd == 0.0:
        mx = 0.0
    else:
        lo, hi = 0.0, max_mx * (1.0 - 1e-15)
        for _ in range(85):
            mid = 0.5 * (lo + hi)
            r = math.hypot(mz, mid)
            if r >= 1.0 - 1e-15:
                hi = mid
                continue
            deriv = 2.0 * ck * mid - cd + T * (mid / r) * math.atanh(r)
            if deriv < 0.0:
                lo = mid
            else:
                hi = mid
        mx = 0.5 * (lo + hi)
    r = math.hypot(mz, mx)
    val = -cc * (mz ** p) + ck * mx * mx - cd * mx - T * H2_scalar(0.5 * (1.0 + r))
    return val, mx


def delta_phi_F_min(p, cc, ck, cd, T):
    """Exact minimum ferromagnetic excess min_{mz > 0} [Phi_min(mz) - Phi(0, mx0)]."""
    phi0, mx0 = phi_min_over_mx(0.0, p, cc, ck, cd, T)
    mzs = np.concatenate([np.geomspace(1e-4, 0.2, 50), np.linspace(0.2, 0.999999, 160)])
    vals = [phi_min_over_mx(float(m), p, cc, ck, cd, T)[0] - phi0 for m in mzs]
    im = int(np.argmin(vals))
    lo = float(mzs[max(0, im - 1)])
    hi = float(mzs[min(len(mzs) - 1, im + 1)])
    res = minimize_scalar(lambda m: phi_min_over_mx(m, p, cc, ck, cd, T)[0] - phi0,
                          bounds=(lo, hi), method='bounded', options={'xatol': 1e-10})
    mz_opt = float(res.x)
    val_opt, mx_opt = phi_min_over_mx(mz_opt, p, cc, ck, cd, T)
    return val_opt - phi0, mz_opt, mx_opt, mx0


def find_TF_exact(p, cc, ck, cd, tc_cl):
    """Exact equilibrium ordering temperature T_F(cc, ck, cd) from Theorem 1(b)."""
    E_P = ck - cd if cd >= 2.0 * ck else (-(cd * cd) / (4.0 * ck) if ck > 0 else -cd)
    res0 = minimize_scalar(
        lambda mx: -cc * ((1.0 - mx * mx) ** (0.5 * p)) + ck * mx * mx - cd * mx,
        bounds=(0.0, 1.0 - 1e-12), method='bounded', options={'xatol': 1e-11},
    )
    if float(res0.fun) - E_P >= -1e-12:
        return 0.0
    hi = cc * tc_cl
    if cd == 0.0:
        return hi
    lo = 1e-7
    if delta_phi_F_min(p, cc, ck, cd, lo)[0] >= 0.0:
        return 0.0
    assert delta_phi_F_min(p, cc, ck, cd, hi)[0] > 0.0
    return float(brentq(lambda T: delta_phi_F_min(p, cc, ck, cd, T)[0], lo, hi, xtol=1e-9))


def find_Tsp_exact(p, cc, ck, cd, tf_hint):
    """Exact spinodal temperature T_sp(cc, ck, cd): max T where a local F minimum exists."""
    def min_deriv(T):
        mzs = np.linspace(0.05, 0.9999, 140)
        best = 1e9
        for m in mzs:
            _, mx = phi_min_over_mx(float(m), p, cc, ck, cd, T)
            r = math.hypot(float(m), mx)
            d = -p * cc * (m ** (p - 1)) + T * (m / r) * math.atanh(min(r, 1.0 - 1e-15))
            if d < best:
                best = d
        return best
    lo = tf_hint if tf_hint > 0.0 else 1e-5
    if min_deriv(lo) >= 0.0:
        return 0.0
    hi = max(lo * 1.5, cc * 2.5)
    while min_deriv(hi) < 0.0:
        hi *= 1.5
    return float(brentq(min_deriv, lo, hi, xtol=1e-7))


def solve_pspin_mx_at_mz(mz, p, cc, ck, cd, beta):
    hi = min(1.0, cd / (2.0 * ck)) if ck > 0 else 1.0
    lo = 0.0
    hz = p * cc * (mz ** (p - 1))
    for _ in range(85):
        mid = 0.5 * (lo + hi)
        hx = cd - 2.0 * ck * mid
        he = math.hypot(hz, hx)
        val = mid - (hx / he) * math.tanh(beta * he) if he > 0 else mid
        if val < 0:
            lo = mid
        else:
            hi = mid
    mx = 0.5 * (lo + hi)
    hx = cd - 2.0 * ck * mx
    he = math.hypot(hz, hx)
    bh = beta * he
    l2c = bh + (math.log1p(math.exp(-2.0 * bh)) if bh < 350.0 else 0.0)
    f = (p - 1) * cc * (mz ** p) - ck * (mx ** 2) - l2c / beta
    return f, mx, hx


def find_pspin_coexistence(coeffs_fn, p, T):
    beta = 1.0 / T
    mzs_F = np.linspace(0.05, 0.99999, 250)

    def eval_s(s):
        cc, ck, cd = coeffs_fn(s)
        f0, mx0, hx0 = solve_pspin_mx_at_mz(0.0, p, cc, ck, cd, beta)
        fs = np.array([solve_pspin_mx_at_mz(float(m), p, cc, ck, cd, beta)[0] - f0 for m in mzs_F])
        im = int(np.argmin(fs))
        return float(fs[im]), float(mzs_F[im]), mx0, hx0, cc, ck, cd

    s_grid = np.linspace(0.05, 0.995, 65)
    vals = [eval_s(float(s))[0] for s in s_grid]
    s_lo = s_hi = None
    for i in range(len(s_grid) - 1):
        if vals[i] >= 0 and vals[i + 1] < 0:
            s_lo, s_hi = float(s_grid[i]), float(s_grid[i + 1])
            break
    if s_lo is None:
        return None
    for _ in range(36):
        sm = 0.5 * (s_lo + s_hi)
        if eval_s(sm)[0] > 0:
            s_lo = sm
        else:
            s_hi = sm
    s_star = 0.5 * (s_lo + s_hi)
    _, mz_F, mx0, hx0, cc, ck, cd = eval_s(s_star)
    f0, _, _ = solve_pspin_mx_at_mz(0.0, p, cc, ck, cd, beta)
    mzs_b = np.concatenate([np.geomspace(1e-5, min(0.1, mz_F * 0.9), 60),
                            np.linspace(min(0.1, mz_F * 0.9), mz_F, 120)])
    dfs = np.array([solve_pspin_mx_at_mz(float(m), p, cc, ck, cd, beta)[0] - f0 for m in mzs_b])
    ib = int(np.argmax(dfs))
    return s_star, float(dfs[ib]), float(dfs[ib] * beta), float(mzs_b[ib]), mz_F, mx0, hx0


def solve_theorem2_zero_cancel(p, lam, T):
    """Exact zero-cancellation solver in eps = (1 - mx*)/2 down to T = 1e-18."""
    sc = 1.0 / (3.0 - 2.0 * lam)

    def build_df_fn(eps):
        s = 1.0 / (3.0 - 2.0 * lam - 4.0 * (1.0 - lam) * eps)
        a = 2.0 * s * (1.0 - lam)
        lo, hi = 0.0, 1.0 - 2.0 * eps
        for _ in range(95):
            mid = 0.5 * (lo + hi)
            x = 2.0 * eps + mid
            if a * mid - 0.5 * T * math.log((2.0 - x) / x) < 0:
                lo = mid
            else:
                hi = mid
        d0 = 0.5 * (lo + hi)
        x0 = 2.0 * eps + d0
        t_ent0 = -T * math.log1p(-0.5 * x0)

        def df_of_mz(mz):
            hz = p * s * lam * (mz ** (p - 1))
            lo_d, hi_d = 0.0, 1.0 - 2.0 * eps
            for _ in range(90):
                d = 0.5 * (lo_d + hi_d)
                hx = a * d
                he = math.hypot(hz, hx)
                t1 = (hz * hz) / (he * (he + hx)) if he > 0 else 1.0
                y = 2.0 * he / T
                t2 = (hx / he) * (2.0 / (math.exp(y) + 1.0)) if (he > 0 and y < 700.0) else 0.0
                if (2.0 * eps + d) - (t1 + t2) < 0:
                    lo_d = d
                else:
                    hi_d = d
            d = 0.5 * (lo_d + hi_d)
            x = 2.0 * eps + d
            hx = a * d
            he = math.hypot(hz, hx)
            y = 2.0 * he / T
            t_ent1 = T * math.log1p(math.exp(-y)) if y < 700.0 else 0.0
            return ((p - 1) * s * lam * (mz ** p)
                    - (hz * hz) / (he + hx)
                    - 0.5 * a * (d - d0) * (x + x0)
                    - (t_ent1 - t_ent0))

        return df_of_mz

    scale_e = (T * math.log(1.0 / T)) ** (2.0 / (p - 2))

    def min_df(eps):
        fn = build_df_fn(eps)
        m_est = 2.0 * math.sqrt(eps)
        mzs = np.geomspace(max(1e-30, 0.1 * m_est), min(0.9999, 10.0 * m_est), 120)
        dfs = np.array([fn(float(m)) for m in mzs])
        im = int(np.argmin(dfs))
        return float(dfs[im]), float(mzs[im]), fn

    lo_e = 1e-2 * scale_e
    hi_e = min(0.49, 50.0 * scale_e)
    while min_df(lo_e)[0] < 0:
        lo_e *= 0.25
    while min_df(hi_e)[0] > 0:
        hi_e = min(0.49, hi_e * 2.0)
    for _ in range(48):
        mid = 0.5 * (lo_e + hi_e)
        if min_df(mid)[0] > 0:
            lo_e = mid
        else:
            hi_e = mid
    eps_st = 0.5 * (lo_e + hi_e)
    _, mz_F, fn = min_df(eps_st)
    mzs_b = np.geomspace(1e-2 * mz_F, mz_F, 180)
    dfs_b = np.array([fn(float(m)) for m in mzs_b])
    ib = int(np.argmax(dfs_b))
    df_bar = float(dfs_b[ib])
    mz_bar = float(mzs_b[ib])
    bdf = df_bar / T
    Cf_th = ((4.0 ** (-p / (p - 2))) * (1.0 - 2.0 / p)
             * ((2.0 / p) ** (2.0 / (p - 2)))
             * ((sc * lam) ** (-2.0 / (p - 2)))
             * ((2.0 / (p - 2)) ** (p / (p - 2))))
    Cf_num = bdf / ((T ** (2.0 / (p - 2))) * (math.log(1.0 / T) ** (p / (p - 2))))
    c_shape = (1.0 - 2.0 / p) * ((2.0 / p) ** (2.0 / (p - 2)))
    eps_ratio = bdf / (c_shape * eps_st * math.log(1.0 / eps_st))
    return eps_st, bdf, Cf_num, Cf_th, eps_ratio, mz_bar / mz_F, (2.0 / p) ** (1.0 / (p - 2))


def verify_theorems_1_and_2():
    print("\n" + "=" * 78)
    print("SECTION 2: RESTATED THEOREM 1 (EXACT ORDERED-PHASE BOUNDARY) & THEOREM 2")
    print("=" * 78)

    # 2a. Exact classical first-order Curie & spinodal temperatures T_c^cl(p), T_sp^cl(p)
    print("  [Theorem 1(b)] Exact classical p-spin Curie & spinodal temperatures (s=1, c_c=1):")
    tc_map = {}
    for p in (3, 4, 5, 6, 7):
        tc, mstar = classical_Tc_pspin(p)
        tsp = find_Tsp_exact(p, 1.0, 0.0, 0.0, tc)
        tc_map[p] = tc
        print(f"    p={p}: T_c^cl(p) = {tc:.6f} (m_F = {mstar:.5f}), T_sp^cl(p) = {tsp:.6f}")
    assert abs(tc_map[3] - 1.487908) < 1e-5
    assert abs(tc_map[5] - 1.444810) < 1e-5
    assert abs(tc_map[6] - 1.443210) < 1e-5
    assert abs(tc_map[7] - 1.442823) < 1e-5
    tc5 = tc_map[5]

    # 2b. Exact ordered-phase boundary T_F(s, lam) and T_sp(s, lam) verifying Theorem 1(b)-(c)
    print("  [Theorem 1(c)] Exact ordered-phase ceiling T_F(s, lam) <= c_c * T_c^cl(5) (p=5):")
    for lam in (0.1, 0.2, 0.5, 1.0):
        tfs = []
        for s in (0.45, 0.65, 0.85, 1.00):
            cc, ck, cd = s * lam, s * (1.0 - lam), 1.0 - s
            tf = find_TF_exact(5, cc, ck, cd, tc5)
            tsp = find_Tsp_exact(5, cc, ck, cd, tf)
            assert tf <= cc * tc5 + 1e-9
            tfs.append((s, tf, tsp))
        # Verify strict monotonicity in s once positive and exact endpoint T_F(1, lam) = lam * T_c^cl(5)
        assert abs(tfs[-1][1] - lam * tc5) < 1e-7
        for i in range(len(tfs) - 1):
            if tfs[i][1] > 0:
                assert tfs[i + 1][1] > tfs[i][1]
        print(f"    SN lam={lam:.1f} [T_max = lam*T_c^cl = {lam*tc5:.5f}]: "
              + " | ".join(f"s={s:.2f}: T_F={tf:.5f} (T_sp={tsp:.5f})" for s, tf, tsp in tfs))
    # Verify lam=0.1, T=0.20 lies strictly above T_max(0.1) = 0.14448 while lam=0.2 lies below T_max(0.2) = 0.28896
    assert 0.1 * tc5 < 0.20 < 0.2 * tc5

    # 2c. Exact variational Phi <-> Hubbard-Stratonovich f equivalence & local-stability Hessian check
    for lam_ck, T_ck in [(0.1, 0.05), (0.2, 0.20)]:
        s_ck, df_hs, bdf_hs, mz_b_hs, mz_F_hs, _, _ = find_pspin_coexistence(
            lambda s, l=lam_ck: (l * s, (1.0 - l) * s, 1.0 - s), 5, T_ck)
        cc, ck, cd = s_ck * lam_ck, s_ck * (1.0 - lam_ck), 1.0 - s_ck
        phi0, mx0 = phi_min_over_mx(0.0, 5, cc, ck, cd, T_ck)
        h_zz = T_ck * math.atanh(mx0) / mx0 if mx0 > 0 else T_ck
        h_xx = 2.0 * ck + T_ck / (1.0 - mx0 * mx0)
        assert h_zz > T_ck and h_xx > T_ck
        res_bar = minimize_scalar(lambda m: -(phi_min_over_mx(m, 5, cc, ck, cd, T_ck)[0] - phi0),
                                  bounds=(0.1, mz_F_hs), method='bounded', options={'xatol': 1e-10})
        bdf_phi = float(-res_bar.fun) / T_ck
        assert abs(bdf_phi - bdf_hs) < 1e-4, f"Phi={bdf_phi} vs HS={bdf_hs}"
    print("  [Theorem 1(a)] Variational Phi <-> HS f barrier equivalence & positive-definite Hessian verified!")

    # 2d. Exact thermodynamic barriers across ALL published p=5 protocols at T=0.05 and T=0.20
    schedules = [
        ("SN lam=0.1",          lambda s: (0.1 * s, 0.9 * s, 1.0 - s)),
        ("SN lam=0.2",          lambda s: (0.2 * s, 0.8 * s, 1.0 - s)),
        ("Capecci A=0.9",       lambda s: (s * (1.0 - 0.9 * math.sin(math.pi * s)), s * 0.9 * math.sin(math.pi * s), 1.0 - s)),
        ("Capecci A=0.7",       lambda s: (s * (1.0 - 0.7 * math.sin(math.pi * s)), s * 0.7 * math.sin(math.pi * s), 1.0 - s)),
        ("Albash lam=2.75",     lambda s: (s, 2.75 * s * (1.0 - s), 1.0 - s)),
        ("Albash lam=0 (stoq)", lambda s: (s, 0.0, 1.0 - s)),
    ]
    for T in (0.05, 0.20):
        print(f"  [Theorem 1] Exact full-2^N thermodynamic coexistence & barrier (p=5, T={T:.2f}):")
        for name, fn in schedules:
            res = find_pspin_coexistence(fn, 5, T)
            if res is None:
                print(f"    {name:20s}: NO F phase (T={T:.2f} > T_max = 0.1*T_c^cl = {0.1*tc5:.5f}; paramagnetic for all s in [0,1])")
                assert name == "SN lam=0.1" and T == 0.20
            else:
                s_st, df, bdf, mz_b, mz_F, mx0, hx0 = res
                print(f"    {name:20s}: s*={s_st:.5f}, hx0={hx0:.5f}>0, mz_b={mz_b:.4f}, mz_F={mz_F:.4f}, beta*df={bdf:.5f}, N_cross={1.0/bdf:5.1f}")
                assert hx0 > 0.0 and bdf > 0.08
                if name == "SN lam=0.1" and T == 0.05:
                    assert abs(s_st - 0.52086) < 2e-4 and abs(bdf - 0.13607) < 5e-4
                if name == "Capecci A=0.9" and T == 0.20:
                    assert abs(s_st - 0.67059) < 2e-4 and abs(bdf - 0.15151) < 5e-4
                if name == "Albash lam=2.75" and T == 0.20:
                    assert abs(s_st - 0.23719) < 2e-4 and abs(bdf - 0.14310) < 5e-4

    # 2e. Classical s=1 barrier beta*df_cl(T) (explains late-time thermal relaxation in Section 4)
    print("  [Classical s=1 Barrier] p=5 late-time barrier beta*df_cl(T) at c_c=1, c_k=c_d=0:")
    mzs_cl = np.linspace(1e-4, 0.99999, 4000)
    H2v = -(0.5 * (1 + mzs_cl)) * np.log(0.5 * (1 + mzs_cl)) - (0.5 * (1 - mzs_cl)) * np.log(0.5 * (1 - mzs_cl))
    for T_cl, exp_bdf in [(0.05, 0.01411), (0.20, 0.03632), (0.50, 0.06914), (1.00, 0.11534)]:
        dphi = -(mzs_cl ** 5) + T_cl * (math.log(2.0) - H2v)
        iF = int(np.argmin(dphi)); ib = int(np.argmax(dphi[:iF + 1]))
        bdf_cl = float(dphi[ib] / T_cl)
        print(f"    T={T_cl:.2f}: beta*df_cl={bdf_cl:.5f} (mz_b={mzs_cl[ib]:.4f}, N_cross={1.0/bdf_cl:4.1f})")
        assert abs(bdf_cl - exp_bdf) < 2e-4

    # 2f. Exact Theorem 2 small-T asymptotics down to T=1e-18 (zero-cancellation)
    print("  [Theorem 2] Zero-cancellation asymptotic barrier scaling (lam=0.1, T=1e-18):")
    for p, Cf_exp, r_exp in [(5, 0.151604, 0.73681), (6, 0.090010, 0.75984), (7, 0.065329, 0.77837)]:
        eps_st, bdf, Cf_num, Cf_th, eps_rat, r_num, r_th = solve_theorem2_zero_cancel(p, 0.1, 1e-18)
        print(f"    p={p}: Cf_th={Cf_th:.6f}, Cf_num(1e-18)={Cf_num:.6f}, eps*-form ratio={eps_rat:.5f}, mz_b/mz_F={r_num:.5f} (th={r_th:.5f})")
        assert abs(Cf_th - Cf_exp) < 1e-5 and abs(r_th - r_exp) < 1e-5
        assert abs(eps_rat - 1.0) < 0.04 and abs(r_num - r_th) < 0.02

    # 2g. Exact finite-N full-2^N SU(2) quantum partition function convergence up to N=160
    print("  [Theorem 1 Finite-N Check] Exact full-2^N SU(2) quantum Gibbs averages (p=5, lam=0.1, T=0.05):")
    lam = 0.1; beta = 20.0
    for N in (20, 40, 80, 120, 160):
        ops = precompute_pspin_sw(N, 5)
        vals = {}
        for s in (0.510, 0.540):
            lws, mzs, Ss = [], [], []
            for (S, m, Hc, Hd, Hcat, *_) in ops:
                ev, U = eigh(s * lam * Hc + s * (1.0 - lam) * Hcat + (1.0 - s) * Hd)
                lws.append(log_mult(N, S) - beta * ev)
                mzs.append((U.T ** 2) @ (2.0 * m / N))
                Ss.append(np.full(len(ev), S / (0.5 * N)))
            alw = np.concatenate(lws); amz = np.concatenate(mzs); aS = np.concatenate(Ss)
            w = np.exp(alw - np.max(alw)); Z = np.sum(w)
            ws = np.exp(lws[-1] - np.max(lws[-1]))
            vals[s] = (float(np.sum(w * amz) / Z), float(np.sum(w * aS) / Z),
                       float(np.sum(ws * mzs[-1]) / np.sum(ws)))
        print(f"    N={N:3d}: s=0.510 -> mz={vals[0.510][0]:.4f}, S={vals[0.510][1]:.3f} (sym mz={vals[0.510][2]:.3f}) | "
              f"s=0.540 -> mz={vals[0.540][0]:.4f}, S={vals[0.540][1]:.3f}")
        if N == 160:
            assert vals[0.510][0] < 0.002 and vals[0.510][2] > 0.89
            assert vals[0.540][0] > 0.91 and vals[0.540][1] > 0.998
    print("  [PASS] Section 2 Restated Theorem 1 & Theorem 2 verified!")


# ============================================================================
# SECTION 3: EXACT SCHUR-WEYL O(N^3) AME ENGINE + MACHINE-PRECISION VALIDATION
# ============================================================================

def sw_ame_pspin_multi_tf(N, p, schedule_type, param, tf_list, eta, T,
                          wc=8.0 * math.pi, nsteps=400, mode='independent',
                          s_edges=None, check_invariants=False):
    """
    Exact Schur-Weyl O(N^3) secular Ohmic AME simultaneously propagating all tf in tf_list
    on the same s-grid (sharing H(s) eigendecomposition and W(s) assembly across tf values).
    Uses exact dense expm for collective mode (dim = N+1) and exact substepped Chebyshev
    expm for independent mode (exact to <1e-12 vs Taylor markov_expm_vec).
    """
    if s_edges is None:
        s_edges = np.linspace(0.0, 1.0, nsteps + 1)
    n_seg = len(s_edges) - 1

    ops = precompute_pspin_sw(N, p)
    if mode in ('collective', 'closed'):
        ops = [ops[-1]]
    nB = len(ops)
    dims = [len(o[1]) for o in ops]
    offsets = np.cumsum([0] + dims)
    tot_pop = int(offsets[-1])
    beta = 1.0 / T if T > 0 else float('inf')

    ks = np.arange(N + 1, dtype=np.float64)
    log_c = gammaln(N + 1.0) - gammaln(ks + 1.0) - gammaln(N - ks + 1.0) - N * math.log(2.0)
    psi0 = np.exp(0.5 * log_c).astype(np.complex128)

    # Store density matrices as batched arrays R_k of shape (n_tf, d_k, d_k) in the previous eigenbasis,
    # using a single basis-change matrix V_k = U_k^T @ U_{prev,k} per step (2x fewer matmuls, vectorized!).
    n_tf = len(tf_list)
    tf_arr = np.asarray(tf_list, dtype=np.float64)
    R_blocks = [np.zeros((n_tf, d, d), dtype=np.complex128) for d in dims]
    rho0 = np.outer(psi0, psi0.conj())
    R_blocks[-1][:] = rho0[None, :, :]
    prev_evecs = None

    g0 = float(gamma_ohmic_vec(0.0, eta, beta, wc)) if (eta > 0 and T > 0) else 0.0
    diag_idx = np.arange(tot_pop)
    max_gibbs_res = 0.0

    for step in range(n_seg):
        ds = float(s_edges[step + 1] - s_edges[step])
        s = 0.5 * float(s_edges[step] + s_edges[step + 1])
        if schedule_type == 'albash':
            c_cost, c_cat, c_drv = s, param * s * (1.0 - s), 1.0 - s
        else:
            lam = 1.0 - param * math.sin(math.pi * s)
            c_cost, c_cat, c_drv = s * lam, s * (1.0 - lam), 1.0 - s

        evals_list, evecs_list = [], []
        for (S, m, Hc, Hd, Hcat, *_) in ops:
            ev, U = eigh(c_cost * Hc + c_cat * Hcat + c_drv * Hd)
            evals_list.append(ev); evecs_list.append(U)

        if eta > 0 and mode != 'closed':
            if mode == 'collective':
                S, m, *_ = ops[0]
                ev, U = evals_list[0], evecs_list[0]
                K0 = U.T @ (m[:, None] * U)
                d0 = np.diag(K0)
                deph0 = 0.5 * g0 * 4.0 * ((d0[:, None] - d0[None, :]) ** 2)
                W_dense = 4.0 * gamma_ohmic_vec(ev[None, :] - ev[:, None], eta, beta, wc) * (K0 ** 2)
                np.fill_diagonal(W_dense, 0.0)
                out0 = np.sum(W_dense, axis=0)
                W_dense[diag_idx, diag_idx] = -out0
                decay0 = deph0 + 0.5 * (out0[:, None] + out0[None, :])
            else:
                rows_idx, cols_idx, vals_arr = [], [], []
                out_rates = [np.zeros(d, dtype=np.float64) for d in dims]
                deph_mats = [np.zeros((d, d), dtype=np.float64) for d in dims]

                def add_blk(r0, c0, R):
                    rr, cc = np.nonzero(R > 1e-18)
                    if len(rr):
                        rows_idx.append(r0 + rr); cols_idx.append(c0 + cc); vals_arr.append(R[rr, cc])

                for k in range(nB):
                    S, m, Hc, Hd, Hcat, c0, cm, cp, fd, fu = ops[k]
                    ev, U = evals_list[k], evecs_list[k]
                    ok = offsets[k]
                    if c0 > 0:
                        K0 = U.T @ (m[:, None] * U)
                        d0 = np.diag(K0)
                        deph_mats[k] += 0.5 * g0 * c0 * ((d0[:, None] - d0[None, :]) ** 2)
                        R = c0 * gamma_ohmic_vec(ev[None, :] - ev[:, None], eta, beta, wc) * (K0 ** 2)
                        np.fill_diagonal(R, 0.0)
                        add_blk(ok, ok, R)
                        out_rates[k] += np.sum(R, axis=0)
                    if cm > 0 and k > 0 and len(fd) > 0:
                        ev2, U2 = evals_list[k - 1], evecs_list[k - 1]
                        o2 = offsets[k - 1]
                        Km = U2.T @ (fd[:, None] * U[1:-1, :])
                        R = cm * gamma_ohmic_vec(ev[None, :] - ev2[:, None], eta, beta, wc) * (Km ** 2)
                        add_blk(o2, ok, R)
                        out_rates[k] += np.sum(R, axis=0)
                    if cp > 0 and k < nB - 1 and len(fu) > 0:
                        ev2, U2 = evals_list[k + 1], evecs_list[k + 1]
                        o2 = offsets[k + 1]
                        Kp = U2[1:-1, :].T @ (fu[:, None] * U)
                        R = cp * gamma_ohmic_vec(ev[None, :] - ev2[:, None], eta, beta, wc) * (Kp ** 2)
                        add_blk(o2, ok, R)
                        out_rates[k] += np.sum(R, axis=0)

                all_out = np.concatenate(out_rates)
                max_out = float(np.max(all_out)) if len(all_out) else 0.0
                rows_idx.append(diag_idx); cols_idx.append(diag_idx); vals_arr.append(-all_out)
                W_csr = csr_matrix((np.concatenate(vals_arr), (np.concatenate(rows_idx), np.concatenate(cols_idx))),
                                   shape=(tot_pop, tot_pop))
                decay_list = [deph_mats[k] + 0.5 * (out_rates[k][:, None] + out_rates[k][None, :]) for k in range(nB)]
                if check_invariants and step == n_seg // 2:
                    lws = np.concatenate([log_mult(N, ops[k][0]) - beta * evals_list[k] for k in range(nB)])
                    p_gibbs = np.exp(lws - np.max(lws))
                    p_gibbs /= np.sum(p_gibbs)
                    max_gibbs_res = float(np.max(np.abs(W_csr @ p_gibbs)))

        dts_arr = tf_arr * ds
        # Single batched basis change V_k = U_k^T @ U_{prev,k} + first half-step unitary phase
        for k in range(nB):
            U, ev = evecs_list[k], evals_list[k]
            V = U.T if prev_evecs is None else (U.T @ prev_evecs[k])
            Rk = (V @ R_blocks[k]) @ V.T
            ph = np.exp(-0.5j * dts_arr[:, None] * ev[None, :])
            Rk *= ph[:, :, None]
            Rk *= ph[:, None, :].conj()
            R_blocks[k] = Rk

        if eta > 0 and mode != 'closed':
            if mode == 'collective':
                dk = dims[0]
                d_idx = np.arange(dk)
                p_mat = np.real(R_blocks[0][:, d_idx, d_idx])
                R_blocks[0] *= np.exp(-dts_arr[:, None, None] * decay0[None, :, :])
                for j in range(n_tf):
                    R_blocks[0][j, d_idx, d_idx] = expm(float(dts_arr[j]) * W_dense) @ p_mat[j]
            else:
                p_all = np.concatenate([np.real(np.diagonal(R_blocks[k], axis1=1, axis2=2)) for k in range(nB)], axis=1)
                p_new_all = np.empty_like(p_all)
                for j in range(n_tf):
                    p_new_all[j] = cheb_markov_expm_vec(W_csr, max_out, float(dts_arr[j]), p_all[j])
                for k in range(nB):
                    ok, dk = offsets[k], dims[k]
                    d_idx = np.arange(dk)
                    R_blocks[k] *= np.exp(-dts_arr[:, None, None] * decay_list[k][None, :, :])
                    R_blocks[k][:, d_idx, d_idx] = p_new_all[:, ok:ok + dk]

        # Second half-step unitary phase (stay in eigenbasis for next step!)
        for k in range(nB):
            ev = evals_list[k]
            ph = np.exp(-0.5j * dts_arr[:, None] * ev[None, :])
            R_blocks[k] *= ph[:, :, None]
            R_blocks[k] *= ph[:, None, :].conj()
        prev_evecs = evecs_list

    # Transform back to computational/Dicke basis once at the end
    for k in range(nB):
        U = prev_evecs[k]
        R_blocks[k] = (U @ R_blocks[k]) @ U.T

    out = []
    for j, tf in enumerate(tf_list):
        pgs = float(np.real(R_blocks[-1][j, -1, -1]))
        p_sym = float(np.real(np.trace(R_blocks[-1][j])))
        tr_tot = sum(float(np.real(np.trace(R_blocks[k][j]))) for k in range(nB))
        S_end = sum(float(np.real(np.trace(R_blocks[k][j]))) * ops[k][0] / (0.5 * N) for k in range(nB))
        min_ev = min(float(np.min(eigh(R_blocks[k][j], eigvals_only=True))) for k in range(nB)) if check_invariants else 0.0
        out.append((tf, pgs, p_sym, S_end, tts99(tf, pgs), tr_tot, min_ev, max_gibbs_res))
    return out


def precompute_ws_blocks(N, h1=1.0, h2=0.49):
    n = N // 2
    smin = 0.5 if (n % 2) else 0.0
    S_vals = []
    S = smin
    while S <= 0.5 * n + 1e-9:
        S_vals.append(S); S += 1.0
    ops1 = {S: spin_ops_1d(S) for S in S_vals}
    blocks, idx_map = [], {}
    for i1, S1 in enumerate(S_vals):
        m1, Sz1, Sx1 = ops1[S1]; d1 = len(m1); I1 = np.eye(d1)
        for i2, S2 in enumerate(S_vals):
            m2, Sz2, Sx2 = ops1[S2]; d2 = len(m2); I2 = np.eye(d2)
            S1z = np.kron(Sz1, I2); S2z = np.kron(I1, Sz2)
            S1x = np.kron(Sx1, I2); S2x = np.kron(I1, Sx2)
            Hdrv = -2.0 * (S1x + S2x)
            Hcost = -(2.0 * h1 * S1z - 2.0 * h2 * S2z + (4.0 / N) * (S1z @ S1z + S2z @ S2z + S1z @ S2z))
            Hcat = (8.0 / N) * (S1x @ S2x)
            idx_map[(i1, i2)] = len(blocks)
            blocks.append((i1, i2, S1, S2, d1, d2, m1, m2, Hcost, Hdrv, Hcat))
    return n, S_vals, blocks, idx_map


def sw_ame_ws_multi_tf(N, lam, tf_list, eta, T, wc=8.0 * math.pi, nsteps=240,
                       mode='independent', check_invariants=False):
    n, S_vals, blocks, idx_map = precompute_ws_blocks(N)
    if mode in ('collective', 'closed'):
        blocks = [blocks[-1]]
        idx_map = {(len(S_vals) - 1, len(S_vals) - 1): 0}
    nB = len(blocks)
    dims = [b[4] * b[5] for b in blocks]
    offsets = np.cumsum([0] + dims)
    tot_pop = int(offsets[-1])
    beta = 1.0 / T if T > 0 else float('inf')

    psi1 = np.array([math.sqrt(comb(n, k) / (2.0 ** n)) for k in range(n + 1)], dtype=np.complex128)
    psi0 = np.kron(psi1, psi1)
    dts = [tf / nsteps for tf in tf_list]
    rhos_all = []
    for _ in tf_list:
        r = [np.zeros((d, d), dtype=np.complex128) for d in dims]
        r[-1] = np.outer(psi0, psi0.conj())
        rhos_all.append(r)

    g0 = float(gamma_ohmic_vec(0.0, eta, beta, wc)) if (eta > 0 and T > 0) else 0.0
    swc = {S: sw_coeffs(n, S) for S in S_vals}
    diag_idx = np.arange(tot_pop)
    max_gibbs_res = 0.0

    for step in range(nsteps):
        s = (step + 0.5) / nsteps
        evals_list, evecs_list = [], []
        for b in blocks:
            ev, U = eigh((1.0 - s) * b[9] + s * b[8] + lam * s * (1.0 - s) * b[10])
            evals_list.append(ev); evecs_list.append(U)

        if eta > 0 and mode != 'closed':
            rows_idx, cols_idx, vals_arr = [], [], []
            out_rates = [np.zeros(d, dtype=np.float64) for d in dims]
            deph_mats = [np.zeros((d, d), dtype=np.float64) for d in dims]

            def add_blk(r0, c0, R):
                rr, cc = np.nonzero(R > 1e-18)
                if len(rr):
                    rows_idx.append(r0 + rr); cols_idx.append(c0 + cc); vals_arr.append(R[rr, cc])

            for k, b in enumerate(blocks):
                i1, i2, S1, S2, d1, d2, m1, m2, *_ = b
                ev, U = evals_list[k], evecs_list[k]
                ok, dk = offsets[k], dims[k]
                Ut = U.reshape(d1, d2, dk)
                c0_1, cm_1, cp_1 = swc[S1]
                c0_2, cm_2, cp_2 = swc[S2]

                if c0_1 > 0:
                    m1f = np.repeat(m1, d2)
                    K0 = U.T @ (m1f[:, None] * U); d0 = np.diag(K0)
                    deph_mats[k] += 0.5 * g0 * c0_1 * ((d0[:, None] - d0[None, :]) ** 2)
                    R = c0_1 * gamma_ohmic_vec(ev[None, :] - ev[:, None], eta, beta, wc) * (K0 ** 2)
                    np.fill_diagonal(R, 0.0); add_blk(ok, ok, R); out_rates[k] += np.sum(R, axis=0)
                if cm_1 > 0 and (i1 - 1, i2) in idx_map and d1 >= 3:
                    k2 = idx_map[(i1 - 1, i2)]; ev2, U2 = evals_list[k2], evecs_list[k2]; o2 = offsets[k2]
                    fd1 = np.sqrt(np.maximum(0.0, S1 * S1 - m1[1:-1] ** 2))
                    Km = U2.T @ (fd1[:, None, None] * Ut[1:-1, :, :]).reshape((d1 - 2) * d2, dk)
                    R = cm_1 * gamma_ohmic_vec(ev[None, :] - ev2[:, None], eta, beta, wc) * (Km ** 2)
                    add_blk(o2, ok, R); out_rates[k] += np.sum(R, axis=0)
                if cp_1 > 0 and (i1 + 1, i2) in idx_map:
                    k2 = idx_map[(i1 + 1, i2)]; ev2, U2 = evals_list[k2], evecs_list[k2]; o2 = offsets[k2]; dk2 = dims[k2]
                    fu1 = np.sqrt(np.maximum(0.0, (S1 + 1.0) ** 2 - m1 ** 2))
                    U2t = U2.reshape(d1 + 2, d2, dk2)
                    Kp = U2t[1:-1, :, :].reshape(d1 * d2, dk2).T @ (fu1[:, None, None] * Ut).reshape(d1 * d2, dk)
                    R = cp_1 * gamma_ohmic_vec(ev[None, :] - ev2[:, None], eta, beta, wc) * (Kp ** 2)
                    add_blk(o2, ok, R); out_rates[k] += np.sum(R, axis=0)

                if c0_2 > 0:
                    m2f = np.tile(m2, d1)
                    K0 = U.T @ (m2f[:, None] * U); d0 = np.diag(K0)
                    deph_mats[k] += 0.5 * g0 * c0_2 * ((d0[:, None] - d0[None, :]) ** 2)
                    R = c0_2 * gamma_ohmic_vec(ev[None, :] - ev[:, None], eta, beta, wc) * (K0 ** 2)
                    np.fill_diagonal(R, 0.0); add_blk(ok, ok, R); out_rates[k] += np.sum(R, axis=0)
                if cm_2 > 0 and (i1, i2 - 1) in idx_map and d2 >= 3:
                    k2 = idx_map[(i1, i2 - 1)]; ev2, U2 = evals_list[k2], evecs_list[k2]; o2 = offsets[k2]
                    fd2 = np.sqrt(np.maximum(0.0, S2 * S2 - m2[1:-1] ** 2))
                    Km = U2.T @ (fd2[None, :, None] * Ut[:, 1:-1, :]).reshape(d1 * (d2 - 2), dk)
                    R = cm_2 * gamma_ohmic_vec(ev[None, :] - ev2[:, None], eta, beta, wc) * (Km ** 2)
                    add_blk(o2, ok, R); out_rates[k] += np.sum(R, axis=0)
                if cp_2 > 0 and (i1, i2 + 1) in idx_map:
                    k2 = idx_map[(i1, i2 + 1)]; ev2, U2 = evals_list[k2], evecs_list[k2]; o2 = offsets[k2]; dk2 = dims[k2]
                    fu2 = np.sqrt(np.maximum(0.0, (S2 + 1.0) ** 2 - m2 ** 2))
                    U2t = U2.reshape(d1, d2 + 2, dk2)
                    Kp = U2t[:, 1:-1, :].reshape(d1 * d2, dk2).T @ (fu2[None, :, None] * Ut).reshape(d1 * d2, dk)
                    R = cp_2 * gamma_ohmic_vec(ev[None, :] - ev2[:, None], eta, beta, wc) * (Kp ** 2)
                    add_blk(o2, ok, R); out_rates[k] += np.sum(R, axis=0)

            all_out = np.concatenate(out_rates)
            max_out = float(np.max(all_out)) if len(all_out) else 0.0
            rows_idx.append(diag_idx); cols_idx.append(diag_idx); vals_arr.append(-all_out)
            W_csr = csr_matrix((np.concatenate(vals_arr), (np.concatenate(rows_idx), np.concatenate(cols_idx))),
                               shape=(tot_pop, tot_pop))
            decay_list = [deph_mats[k] + 0.5 * (out_rates[k][:, None] + out_rates[k][None, :]) for k in range(nB)]
            if check_invariants and step == nsteps // 2:
                lws = np.concatenate([log_mult(n, blocks[k][2]) + log_mult(n, blocks[k][3]) - beta * evals_list[k]
                                      for k in range(nB)])
                p_gibbs = np.exp(lws - np.max(lws))
                p_gibbs /= np.sum(p_gibbs)
                max_gibbs_res = float(np.max(np.abs(W_csr @ p_gibbs)))

        for j, dt in enumerate(dts):
            rhos = rhos_all[j]
            rhos_e = []
            for k in range(nB):
                U, ev = evecs_list[k], evals_list[k]
                re = U.T @ rhos[k] @ U
                ph = np.exp(-0.5j * dt * ev)
                rhos_e.append((ph[:, None] * re) * ph[None, :].conj())
            if eta > 0 and mode != 'closed':
                p_vec = np.concatenate([np.real(np.diag(re)) for re in rhos_e])
                p_new = cheb_markov_expm_vec(W_csr, max_out, dt, p_vec)
                for k in range(nB):
                    ok, dk = offsets[k], dims[k]
                    rhos_e[k] *= np.exp(-dt * decay_list[k])
                    np.fill_diagonal(rhos_e[k], p_new[ok:ok + dk])
            for k in range(nB):
                U, ev = evecs_list[k], evals_list[k]
                ph = np.exp(-0.5j * dt * ev)
                rhos[k] = U @ ((ph[:, None] * rhos_e[k]) * ph[None, :].conj()) @ U.T

    out = []
    for j, tf in enumerate(tf_list):
        rhos = rhos_all[j]
        pgs = float(np.real(rhos[-1][-1, -1]))
        S_end = sum(float(np.real(np.trace(r))) * (b[2] + b[3]) / (0.5 * N) for b, r in zip(blocks, rhos))
        out.append((tf, pgs, S_end, tts99(tf, pgs), max_gibbs_res))
    return out


def brute_force_2N_ame(H_of_s, N, tf, eta, T, wc=8.0 * math.pi, nsteps=12):
    """Exact full-2^N secular Davies/AME density matrix (reference oracle for N=4, 6)."""
    dim = 1 << N
    idx = np.arange(dim)
    sz_list = [1.0 - 2.0 * ((idx >> i) & 1) for i in range(N)]
    beta = 1.0 / T
    dt = tf / nsteps
    psi0 = np.ones(dim, dtype=np.complex128) / math.sqrt(dim)
    rho = np.outer(psi0, psi0.conj())

    for step in range(nsteps):
        s = (step + 0.5) / nsteps
        ev, U = eigh(H_of_s(s))
        re = U.T @ rho @ U
        ph = np.exp(-0.5j * dt * ev)
        re = (ph[:, None] * re) * ph[None, :].conj()

        A_e = [(U.T * sz[None, :]) @ U for sz in sz_list]
        ev_r = np.round(ev, 7)
        uniq_e, inv = np.unique(ev_r, return_inverse=True)
        nE = len(uniq_e)
        clusters = [np.where(inv == k)[0] for k in range(nE)]
        freq_map = {}
        for a in range(nE):
            for b in range(nE):
                w = round(float(uniq_e[b] - uniq_e[a]), 6)
                freq_map.setdefault(w, []).append((a, b))
        jump_ops = []
        for w, pairs in freq_map.items():
            gw = float(gamma_ohmic_vec(w, eta, beta, wc))
            if gw < 1e-18:
                continue
            mask = np.zeros((dim, dim), dtype=bool)
            for a, b in pairs:
                mask[np.ix_(clusters[a], clusters[b])] = True
            for Ai in A_e:
                Lw = np.where(mask, Ai, 0.0)
                if gw * float(np.max(np.abs(Lw))) ** 2 > 1e-18:
                    Lw_sp = csr_matrix(Lw)
                    jump_ops.append((gw, Lw_sp, (Lw_sp.T @ Lw_sp)))

        def D_apply(r):
            out = np.zeros_like(r)
            for gw, Lw_sp, LdL_sp in jump_ops:
                Lr = Lw_sp @ r
                out += gw * (Lr @ Lw_sp.T - 0.5 * (LdL_sp @ r + r @ LdL_sp))
            return out

        h = 0.5 * dt
        for _ in range(2):
            k1 = D_apply(re)
            k2 = D_apply(re + 0.5 * h * k1)
            k3 = D_apply(re + 0.5 * h * k2)
            k4 = D_apply(re + h * k3)
            re = re + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        re = (ph[:, None] * re) * ph[None, :].conj()
        rho = U @ re @ U.T
    return float(np.real(rho[0, 0]))


def verify_schur_weyl_exactness():
    print("\n" + "=" * 78)
    print("SECTION 3: EXACT SCHUR-WEYL O(N^3) AME & CHEBYSHEV EXPM VALIDATION")
    print("=" * 78)

    for N, nsteps in ((4, 20), (6, 4)):
        dim = 1 << N
        idx = np.arange(dim)
        Sz_f = 0.5 * sum(1.0 - 2.0 * ((idx >> i) & 1) for i in range(N))
        Hc_f = np.diag(-N * ((2.0 * Sz_f / N) ** 5))
        Sx_f = np.zeros((dim, dim))
        for i in range(N):
            Sx_f[idx, idx ^ (1 << i)] += 0.5
        Hd_f = -2.0 * Sx_f
        Hcat_f = (4.0 / N) * (Sx_f @ Sx_f)

        def H_ps(s):
            lam = 1.0 - 0.9 * math.sin(math.pi * s)
            return s * lam * Hc_f + s * (1.0 - lam) * Hcat_f + (1.0 - s) * Hd_f

        pgs_f = brute_force_2N_ame(H_ps, N, 3.0, 0.01, 0.2, nsteps=nsteps)
        _, pgs_sw, _, _, _, tr, min_ev, gibbs_res = sw_ame_pspin_multi_tf(
            N, 5, 'capecci', 0.9, [3.0], 0.01, 0.2, nsteps=nsteps, mode='independent', check_invariants=True)[0]
        diff = abs(pgs_f - pgs_sw)
        print(f"  [p-spin N={N}, dim={dim:2d}, steps={nsteps:2d}] full={pgs_f:.12f}, SW={pgs_sw:.12f}, diff={diff:.2e} | "
              f"|Tr-1|={abs(tr-1):.1e}, min_ev={min_ev:.1e}, ||W p_Gibbs||={gibbs_res:.1e}")
        assert diff < 1e-8 and abs(tr - 1.0) < 1e-11 and min_ev > -1e-12 and gibbs_res < 1e-13

    N = 4; dim = 16; idx = np.arange(dim)
    sz = [1.0 - 2.0 * ((idx >> i) & 1) for i in range(N)]
    S1z = 0.5 * (sz[0] + sz[1]); S2z = 0.5 * (sz[2] + sz[3])
    Hcost_f = np.diag(-(2.0 * S1z - 2.0 * 0.49 * S2z + (4.0 / N) * (S1z ** 2 + S2z ** 2 + S1z * S2z)))
    S1x = np.zeros((dim, dim)); S2x = np.zeros((dim, dim))
    for i in (0, 1): S1x[idx, idx ^ (1 << i)] += 0.5
    for i in (2, 3): S2x[idx, idx ^ (1 << i)] += 0.5
    Hdrv_f = -2.0 * (S1x + S2x); Hcat_f = (8.0 / N) * (S1x @ S2x)
    pgs_f = brute_force_2N_ame(lambda s: (1 - s) * Hdrv_f + s * Hcost_f + 2.0 * s * (1 - s) * Hcat_f,
                               4, 4.0, 0.01, 0.2, nsteps=20)
    _, pgs_sw, _, _, gibbs_res = sw_ame_ws_multi_tf(
        4, 2.0, [4.0], 0.01, 0.2, nsteps=20, mode='independent', check_invariants=True)[0]
    diff = abs(pgs_f - pgs_sw)
    print(f"  [Weak-Strong N=4, dim=16, steps=20] full={pgs_f:.12f}, SW={pgs_sw:.12f}, diff={diff:.2e} | "
          f"||W p_Gibbs||={gibbs_res:.1e}")
    assert diff < 1e-8 and gibbs_res < 1e-13

    # Validate Chebyshev Markov expm vs Taylor markov_expm_vec on N=24 independent rate matrix
    N_c = 24; ops = precompute_pspin_sw(N_c, 5); nB = len(ops)
    dims = [len(o[1]) for o in ops]; offsets = np.cumsum([0] + dims); tot_pop = int(offsets[-1])
    s = 0.35; c_c, c_k, c_d = s, 2.75 * s * (1.0 - s), 1.0 - s
    evals_list, evecs_list = [], []
    for (S, m, Hc, Hd, Hcat, *_) in ops:
        ev, U = eigh(c_c * Hc + c_k * Hcat + c_d * Hd)
        evals_list.append(ev); evecs_list.append(U)
    rows_idx, cols_idx, vals_arr = [], [], []
    out_rates = [np.zeros(d) for d in dims]
    for k in range(nB):
        S, m, Hc, Hd, Hcat, c0, cm, cp, fd, fu = ops[k]
        ev, U = evals_list[k], evecs_list[k]; ok = offsets[k]
        if c0 > 0:
            K0 = U.T @ (m[:, None] * U)
            R = c0 * gamma_ohmic_vec(ev[None, :] - ev[:, None], 0.01, 5.0) * (K0 ** 2)
            np.fill_diagonal(R, 0.0); rr, cc = np.nonzero(R > 1e-18)
            if len(rr): rows_idx.append(ok + rr); cols_idx.append(ok + cc); vals_arr.append(R[rr, cc])
            out_rates[k] += np.sum(R, axis=0)
        if cm > 0 and k > 0 and len(fd) > 0:
            ev2, U2 = evals_list[k - 1], evecs_list[k - 1]; o2 = offsets[k - 1]
            Km = U2.T @ (fd[:, None] * U[1:-1, :])
            R = cm * gamma_ohmic_vec(ev[None, :] - ev2[:, None], 0.01, 5.0) * (Km ** 2)
            rr, cc = np.nonzero(R > 1e-18)
            if len(rr): rows_idx.append(o2 + rr); cols_idx.append(ok + cc); vals_arr.append(R[rr, cc])
            out_rates[k] += np.sum(R, axis=0)
        if cp > 0 and k < nB - 1 and len(fu) > 0:
            ev2, U2 = evals_list[k + 1], evecs_list[k + 1]; o2 = offsets[k + 1]
            Kp = U2[1:-1, :].T @ (fu[:, None] * U)
            R = cp * gamma_ohmic_vec(ev[None, :] - ev2[:, None], 0.01, 5.0) * (Kp ** 2)
            rr, cc = np.nonzero(R > 1e-18)
            if len(rr): rows_idx.append(o2 + rr); cols_idx.append(ok + cc); vals_arr.append(R[rr, cc])
            out_rates[k] += np.sum(R, axis=0)
    all_out = np.concatenate(out_rates); max_out = float(np.max(all_out))
    didx = np.arange(tot_pop)
    rows_idx.append(didx); cols_idx.append(didx); vals_arr.append(-all_out)
    W_test = csr_matrix((np.concatenate(vals_arr), (np.concatenate(rows_idx), np.concatenate(cols_idx))),
                        shape=(tot_pop, tot_pop))
    p0 = np.random.default_rng(7).random(tot_pop); p0 /= p0.sum()
    max_ch_err = 0.0
    for dt_t in (0.5, 4.0, 40.96):
        err = float(np.max(np.abs(markov_expm_vec(W_test, max_out, dt_t, p0)
                                  - cheb_markov_expm_vec(W_test, max_out, dt_t, p0))))
        max_ch_err = max(max_ch_err, err)
    print(f"  [Chebyshev vs Taylor Markov expm, N=24, dt=0.5..40.96] max_err={max_ch_err:.2e}")
    assert max_ch_err < 1e-10
    print("  [PASS] Section 3 exact Schur-Weyl AME & Chebyshev expm verified!")


# ============================================================================
# SECTION 4: FULL-2^N OPEN-SYSTEM AME ON p=5 p-SPIN UP TO N=48 (POINTS 1 & 3)
# ============================================================================

def _pspin_multi_job(args):
    tag, sched, param, mode, eta, T, N, tf_list, nsteps, s_edges = args
    rows = sw_ame_pspin_multi_tf(N, 5, sched, param, tf_list, eta, T,
                                 nsteps=nsteps, mode=mode, s_edges=s_edges)
    # Strip invariant fields to keep return compact
    compact = [(r[0], r[1], r[2], r[3], r[4]) for r in rows]
    return (tag, sched, param, mode, eta, T, N, nsteps, compact)


def _refined_crossing_grid(n_base, s_star, half_w=0.0020, n_ref=100):
    e1 = np.linspace(0.0, s_star - half_w, max(2, int(round(n_base * (s_star - half_w)))) + 1)
    e2 = np.linspace(s_star - half_w, s_star + half_w, n_ref + 1)
    e3 = np.linspace(s_star + half_w, 1.0, max(2, int(round(n_base * (1.0 - s_star - half_w)))) + 1)
    return np.unique(np.concatenate([e1, e2, e3]))


def verify_pspin_open_ame(pool):
    print("\n" + "=" * 78)
    print("SECTION 4: FULL-2^N OPEN-SYSTEM AME ON p=5 p-SPIN UP TO N=48 (POINTS 1 & 3)")
    print("=" * 78)

    # ---- 4a. Explicit time-step (nsteps / dt) convergence checks ----
    print("  [4a. Time-Step Convergence Checks across small & large tf (incl. N=32, tf=16384 & N=48)]:")
    # Locate exact N=48 stoquastic avoided crossing for local refinement check
    ops48 = precompute_pspin_sw(48, 5)
    _, _, Hc48, Hd48, *_ = ops48[-1]
    sf = np.linspace(0.463, 0.466, 301)
    g48 = [float(np.diff(eigh(s * Hc48 + (1.0 - s) * Hd48, subset_by_index=[0, 1], eigvals_only=True))[0]) for s in sf]
    s48_star = float(sf[int(np.argmin(g48))])
    print(f"    N=48 stoquastic avoided crossing: s*={s48_star:.6f}, min_gap={min(g48):.4e}")

    conv_tasks = [
        ("conv_N32_stoq_1e3", 'albash',  0.0,  'independent', 1e-3, 0.20, 32, [16384.0], 400,  None),
        ("conv_N32_stoq_1e3", 'albash',  0.0,  'independent', 1e-3, 0.20, 32, [16384.0], 800,  None),
        ("conv_N32_stoq_1e3", 'albash',  0.0,  'independent', 1e-3, 0.20, 32, [16384.0], 1600, None),
        ("conv_N32_alb_1e3",  'albash',  2.75, 'independent', 1e-3, 0.20, 32, [512.0],   400,  None),
        ("conv_N32_alb_1e3",  'albash',  2.75, 'independent', 1e-3, 0.20, 32, [512.0],   800,  None),
        ("conv_N32_alb_1e3",  'albash',  2.75, 'independent', 1e-3, 0.20, 32, [512.0],   1600, None),
        ("conv_N48_alb_1e2",  'albash',  2.75, 'independent', 1e-2, 0.20, 48, [32768.0], 400,  None),
        ("conv_N48_alb_1e2",  'albash',  2.75, 'independent', 1e-2, 0.20, 48, [32768.0], 800,  None),
        ("conv_N48_alb_T05",  'albash',  2.75, 'independent', 1e-2, 0.50, 48, [1.0, 2.0, 4.0], 400,  None),
        ("conv_N48_alb_T05",  'albash',  2.75, 'independent', 1e-2, 0.50, 48, [1.0, 2.0, 4.0], 800,  None),
        ("conv_N48_alb_T05",  'albash',  2.75, 'independent', 1e-2, 0.50, 48, [1.0, 2.0, 4.0], 1600, None),
        ("conv_N48_stoq_ref", 'albash',  0.0,  'independent', 1e-2, 0.20, 48, [8192.0],  497, _refined_crossing_grid(400, s48_star, 0.0020, 100)),
        ("conv_N48_stoq_ref", 'albash',  0.0,  'independent', 1e-2, 0.20, 48, [8192.0],  647, _refined_crossing_grid(400, s48_star, 0.0020, 250)),
    ]
    # ---- 4b. Common wide-tf optimization at STRICTLY MATCHED (eta, T, N) ----
    Ns_main = [8, 16, 24, 32, 40, 48]
    tf_grid_1e3 = [float(2 ** k) for k in range(0, 18)]  # 1 .. 131072 (18 values)
    tf_grid_1e2 = [float(2 ** k) for k in range(0, 17)]  # 1 .. 65536  (17 values)

    tasks = []
    # Regime 1: matched (eta=1e-3, T=0.20) on common grid 1 .. 131072
    for sched, param in [('albash', 0.0), ('albash', 2.75), ('capecci', 0.9)]:
        for mode in ('collective', 'independent'):
            for N in Ns_main:
                tfs = list(tf_grid_1e3)
                if mode == 'collective' and N == 48:
                    tfs = sorted(set(tfs + [384.0, 768.0]))
                if sched == 'albash' and param == 0.0 and mode == 'independent' and N == 48:
                    tfs = tfs + [262144.0]
                ns = 800 if mode == 'collective' else 400
                tasks.append(("main", sched, param, mode, 1e-3, 0.20, N, tfs, ns, None))

    # Regime 2: matched (eta=1e-2, T=0.20) on common grid 1 .. 65536
    for sched, param in [('albash', 0.0), ('albash', 2.75), ('capecci', 0.9)]:
        for mode in ('collective', 'independent'):
            for N in Ns_main:
                tfs = list(tf_grid_1e2)
                if mode == 'collective' and N == 48:
                    tfs = sorted(set(tfs + [40.0, 48.0, 80.0]))
                ns = 800 if mode == 'collective' else 400
                tasks.append(("main", sched, param, mode, 1e-2, 0.20, N, tfs, ns, None))

    # Regime 3: matched (eta=1e-2, T=0.50) on common grid 1 .. 65536
    for sched, param in [('albash', 0.0), ('albash', 2.75), ('capecci', 0.9)]:
        for mode in ('collective', 'independent'):
            for N in Ns_main:
                tfs = list(tf_grid_1e2)
                if mode == 'collective' and N == 48:
                    tfs = sorted(set(tfs + [40.0, 48.0]))
                ns = 800 if mode == 'collective' else 400
                tasks.append(("main", sched, param, mode, 1e-2, 0.50, N, tfs, ns, None))

    # Closed stoquastic p=5 slope check (N=12..32)
    for N in (12, 16, 20, 24, 28, 32):
        tasks.append(("closed_stoq", 'albash', 0.0, 'closed', 0.0, 0.0, N, [16.0, 64.0, 256.0, 512.0], 2400, None))

    # Combine 4a convergence tasks + 4b main sweep tasks into ONE single sorted pool.map (eliminates pool barrier idle!)
    all_tasks = list(conv_tasks) + list(tasks)
    all_tasks.sort(key=lambda t: (0 if t[3] == 'independent' else (1 if t[3] == 'closed' else 2),
                                  -t[6], -t[8], -t[4]))
    all_res = list(pool.map(_pspin_multi_job, all_tasks))

    by_conv = defaultdict(list)
    scan_db = {}
    closed_stoq = {}
    for tag, sched, param, mode, eta, T, N, ns, rows in all_res:
        if tag.startswith("conv_"):
            by_conv[tag].append((ns, rows))
        elif tag == "closed_stoq":
            closed_stoq[N] = min(rows, key=lambda x: x[4])
        else:
            scan_db[(sched, param, mode, eta, T, N)] = rows

    for tag in ("conv_N32_stoq_1e3", "conv_N32_alb_1e3", "conv_N48_alb_1e2", "conv_N48_stoq_ref", "conv_N48_alb_T05"):
        entries = sorted(by_conv[tag], key=lambda x: x[0])
        parts = []
        for ns, rows in entries:
            if len(rows) == 1:
                tf, pgs, _, _, t99 = rows[0]
                parts.append(f"ns={ns}(dt={tf/ns:.3f}): pgs={pgs:.6f}, TTS={t99:.1f}")
            else:
                parts.append(f"ns={ns}: " + ",".join(f"tf{r[0]:.0f}={r[4]:.0f}" for r in rows))
        print(f"    {tag:18s}: " + " | ".join(parts))
    p_s32_400 = sorted(by_conv["conv_N32_stoq_1e3"])[0][1][0][1]
    p_s32_1600 = sorted(by_conv["conv_N32_stoq_1e3"])[-1][1][0][1]
    assert abs(p_s32_400 - p_s32_1600) / p_s32_1600 < 0.015
    p_a32_400 = sorted(by_conv["conv_N32_alb_1e3"])[0][1][0][1]
    p_a32_1600 = sorted(by_conv["conv_N32_alb_1e3"])[-1][1][0][1]
    assert abs(p_a32_400 - p_a32_1600) / p_a32_1600 < 0.015
    p_a48_400 = sorted(by_conv["conv_N48_alb_1e2"])[0][1][0][1]
    p_a48_800 = sorted(by_conv["conv_N48_alb_1e2"])[-1][1][0][1]
    assert abs(p_a48_400 - p_a48_800) / p_a48_800 < 0.002
    p_r48_100 = sorted(by_conv["conv_N48_stoq_ref"])[0][1][0][1]
    p_r48_250 = sorted(by_conv["conv_N48_stoq_ref"])[-1][1][0][1]
    assert abs(p_r48_100 - p_r48_250) / p_r48_250 < 0.002
    alb_T05_N48_ns1600 = sorted(by_conv["conv_N48_alb_T05"])[-1][1]

    # Print matched summary tables for all 3 (eta, T) regimes
    for eta, T, w_label in [(1e-3, 0.20, "1..131072"), (1e-2, 0.20, "1..65536"), (1e-2, 0.50, "1..65536")]:
        print(f"\n  [4b. Strictly Matched Regime: eta={eta:.0e}, T={T:.2f}, common tf in {w_label}]")
        for sched, param, pname in [('albash', 0.0, 'Stoq lam=0'), ('albash', 2.75, 'Albash lam=2.75'), ('capecci', 0.9, 'Capecci A=0.9')]:
            print(f"    --- {pname} ---")
            for N in Ns_main:
                rc = scan_db[(sched, param, 'collective', eta, T, N)]
                ri = scan_db[(sched, param, 'independent', eta, T, N)]
                bc = min(rc, key=lambda x: x[4])
                bi = min(ri, key=lambda x: x[4])
                rat = bi[4] / bc[4]
                extra = ""
                if sched == 'albash' and param == 2.75 and eta == 1e-2 and T == 0.20 and N == 48:
                    bi_512 = min([r for r in ri if r[0] <= 512.0], key=lambda x: x[4])
                    extra = f" | tf<=512: {bi_512[4]:.1f}(tf={bi_512[0]:.0f}, {bi_512[4]/bc[4]:.1f}x)"
                print(f"      N={N:2d}: Coll={bc[4]:9.2f}(tf*={bc[0]:5.0f},p={bc[1]:.4f}) | "
                      f"Indep={bi[4]:11.2f}(tf*={bi[0]:6.0f},p={bi[1]:.5f},S={bi[3]:.3f}) | Ind/Coll={rat:8.1f}x{extra}")

        # Assert complete stoquastic vs non-stoquastic reversal under independent baths at EVERY N!
        for N in Ns_main:
            t_st = min(scan_db[('albash', 0.0, 'independent', eta, T, N)], key=lambda x: x[4])[4]
            t_al = min(scan_db[('albash', 2.75, 'independent', eta, T, N)], key=lambda x: x[4])[4]
            t_ca = min(scan_db[('capecci', 0.9, 'independent', eta, T, N)], key=lambda x: x[4])[4]
            assert t_st < t_al < t_ca, f"Expected Stoq < Albash < Capecci at eta={eta}, T={T}, N={N}: {t_st}, {t_al}, {t_ca}"
        # Assert collective-bath artifact reverses it at N=48 (Albash < Capecci < Stoq)!
        c_st = min(scan_db[('albash', 0.0, 'collective', eta, T, 48)], key=lambda x: x[4])[4]
        c_al = min(scan_db[('albash', 2.75, 'collective', eta, T, 48)], key=lambda x: x[4])[4]
        c_ca = min(scan_db[('capecci', 0.9, 'collective', eta, T, 48)], key=lambda x: x[4])[4]
        assert c_al < c_ca < c_st

    # Matched N=48 headline assertions (addressing Reviewer Points 1 & 3 explicitly!)
    alb_c_1e2_02 = min(scan_db[('albash', 2.75, 'collective',  1e-2, 0.20, 48)], key=lambda x: x[4])[4]
    alb_i_1e2_02 = min(scan_db[('albash', 2.75, 'independent', 1e-2, 0.20, 48)], key=lambda x: x[4])[4]
    alb_i_1e2_02_512 = min([r for r in scan_db[('albash', 2.75, 'independent', 1e-2, 0.20, 48)] if r[0] <= 512.0], key=lambda x: x[4])[4]
    alb_c_1e2_05 = min(scan_db[('albash', 2.75, 'collective',  1e-2, 0.50, 48)], key=lambda x: x[4])[4]
    alb_i_1e2_05 = min(alb_T05_N48_ns1600, key=lambda x: x[4])[4]  # converged ns=1600
    alb_c_1e3_02 = min(scan_db[('albash', 2.75, 'collective',  1e-3, 0.20, 48)], key=lambda x: x[4])[4]
    alb_i_1e3_02 = min(scan_db[('albash', 2.75, 'independent', 1e-3, 0.20, 48)], key=lambda x: x[4])[4]
    cap_c_1e3_02 = min(scan_db[('capecci', 0.9, 'collective',  1e-3, 0.20, 48)], key=lambda x: x[4])[4]
    cap_i_1e3_02 = min(scan_db[('capecci', 0.9, 'independent', 1e-3, 0.20, 48)], key=lambda x: x[4])[4]
    cap_c_1e2_02 = min(scan_db[('capecci', 0.9, 'collective',  1e-2, 0.20, 48)], key=lambda x: x[4])[4]
    cap_i_1e2_02 = min(scan_db[('capecci', 0.9, 'independent', 1e-2, 0.20, 48)], key=lambda x: x[4])[4]
    cap_c_1e2_05 = min(scan_db[('capecci', 0.9, 'collective',  1e-2, 0.50, 48)], key=lambda x: x[4])[4]
    cap_i_1e2_05 = min(scan_db[('capecci', 0.9, 'independent', 1e-2, 0.50, 48)], key=lambda x: x[4])[4]

    print(f"\n  [Matched N=48 Indep/Coll Ratios]")
    print(f"    Capecci A=0.9   (eta=1e-3, T=0.20): {cap_i_1e3_02/cap_c_1e3_02:8.1f}x ({cap_i_1e3_02:.1f} vs {cap_c_1e3_02:.2f})")
    print(f"    Albash lam=2.75 (eta=1e-3, T=0.20): {alb_i_1e3_02/alb_c_1e3_02:8.1f}x ({alb_i_1e3_02:.1f} vs {alb_c_1e3_02:.2f})")
    print(f"    Albash lam=2.75 (eta=1e-2, T=0.20): {alb_i_1e2_02/alb_c_1e2_02:8.1f}x global ({alb_i_1e2_02:.1f} vs {alb_c_1e2_02:.2f}); "
          f"{alb_i_1e2_02_512/alb_c_1e2_02:.1f}x in tf<=512 ({alb_i_1e2_02_512:.1f} vs {alb_c_1e2_02:.2f})")
    print(f"    Albash lam=2.75 (eta=1e-2, T=0.50): {alb_i_1e2_05/alb_c_1e2_05:8.1f}x converged ns=1600 ({alb_i_1e2_05:.1f} vs {alb_c_1e2_05:.2f})")
    print(f"    Capecci A=0.9   (eta=1e-2, T=0.20): {cap_i_1e2_02/cap_c_1e2_02:8.1f}x in tf<=65536 ({cap_i_1e2_02:.1f} vs {cap_c_1e2_02:.2f})")
    print(f"    Capecci A=0.9   (eta=1e-2, T=0.50): {cap_i_1e2_05/cap_c_1e2_05:8.1f}x ({cap_i_1e2_05:.1f} vs {cap_c_1e2_05:.2f})")

    assert 45.0 < alb_c_1e2_02 < 50.0 and 44.0 < alb_c_1e2_05 < 50.0
    assert alb_i_1e2_02_512 / alb_c_1e2_02 > 1800.0
    assert alb_i_1e2_02 / alb_c_1e2_02 > 1000.0
    assert alb_i_1e2_05 / alb_c_1e2_05 > 2300.0
    assert alb_i_1e3_02 / alb_c_1e3_02 > 650.0
    assert cap_i_1e3_02 / cap_c_1e3_02 > 2800.0
    assert cap_i_1e2_02 / cap_c_1e2_02 > 10000.0
    assert cap_i_1e2_05 / cap_c_1e2_05 > 35000.0

    # Closed stoquastic slope check
    stoq_N = np.array([12, 16, 20, 24, 28, 32], dtype=float)
    stoq_T = np.array([closed_stoq[int(n)][4] for n in stoq_N])
    b_stoq = float(np.polyfit(stoq_N, np.log(stoq_T), 1)[0])
    print(f"  [Stoquastic p=5 closed N=12..32] exp slope b = {b_stoq:.4f}")
    assert abs(b_stoq - 0.362) < 0.01
    print("  [PASS] Section 4 matched full-2^N p-spin open-system AME & wide-tf optimization verified!")


# ============================================================================
# SECTION 5: THEOREM 3 — UNFRUSTRATED BIPARTITE WEAK-STRONG CLUSTER & SVMC/SA
# ============================================================================

def _ws_multi_job(args):
    lam, mode, eta, T, N, tf_list, nsteps = args
    rows = sw_ame_ws_multi_tf(N, lam, tf_list, eta, T, nsteps=nsteps, mode=mode)
    return (lam, mode, eta, T, N, [(r[0], r[1], r[2], r[3]) for r in rows])


def vectorized_sa_ws(N, n_sweeps, beta0, beta1, n_runs, seed):
    rng = np.random.default_rng(seed)
    n = N // 2
    h1, h2 = 1.0, 0.49
    k1 = rng.binomial(n, 0.5, size=n_runs).astype(np.int32)
    k2 = rng.binomial(n, 0.5, size=n_runs).astype(np.int32)
    found = (k1 == n) & (k2 == n)

    def energy(a1, a2):
        s1 = a1 - 0.5 * n; s2 = a2 - 0.5 * n
        return -(2.0 * h1 * s1 - 2.0 * h2 * s2 + (4.0 / N) * (s1 * s1 + s2 * s2 + s1 * s2))

    betas = np.linspace(beta0, beta1, n_sweeps) if n_sweeps > 1 else np.array([beta1])
    for sw in range(n_sweeps):
        bt = float(betas[sw])
        for _ in range(N):
            E_old = energy(k1, k2)
            pick1 = rng.random(n_runs) < 0.5
            u_dir = rng.random(n_runs)
            u_acc = rng.random(n_runs)
            dk1 = np.where(u_dir < k1 / float(n), -1, 1)
            dk2 = np.where(u_dir < k2 / float(n), -1, 1)
            k1n = np.where(pick1, k1 + dk1, k1)
            k2n = np.where(pick1, k2, k2 + dk2)
            dE = energy(k1n, k2n) - E_old
            acc = (dE <= 0.0) | (u_acc < np.exp(-bt * np.maximum(dE, 0.0)))
            k1 = np.where(acc, k1n, k1)
            k2 = np.where(acc, k2n, k2)
            found |= (k1 == n) & (k2 == n)
    return float(np.mean(found))


def vectorized_svmc_ws(N, lam, beta, step_size, n_sweeps, n_runs, seed):
    rng = np.random.default_rng(seed)
    n = N // 2
    h1, h2 = 1.0, 0.49
    invN = 1.0 / float(N)
    th1 = np.full((n_runs, n), 0.5 * math.pi, dtype=np.float64)
    th2 = np.full((n_runs, n), 0.5 * math.pi, dtype=np.float64)
    Z1 = np.zeros(n_runs, dtype=np.float64)
    Z2 = np.zeros(n_runs, dtype=np.float64)
    X1 = np.full(n_runs, float(n), dtype=np.float64)
    X2 = np.full(n_runs, float(n), dtype=np.float64)
    ar = np.arange(n_runs)

    for sw in range(n_sweeps):
        s = (sw + 0.5) / n_sweeps
        c_drv = -(1.0 - s)
        c_cat = 2.0 * lam * s * (1.0 - s) * invN
        for _ in range(N):
            if rng.random() < 0.5:
                idx = rng.integers(0, n, size=n_runs)
                old = th1[ar, idx]
                new = (rng.random(n_runs) * (2.0 * math.pi) if step_size >= math.pi
                       else old + (rng.random(n_runs) * 2.0 - 1.0) * step_size)
                dz = np.cos(new) - np.cos(old); dx = np.sin(new) - np.sin(old)
                Z1n = Z1 + dz; X1n = X1 + dx
                dE = c_drv * dx - s * (h1 * dz + invN * (Z1n * Z1n - Z1 * Z1 + dz * Z2)) + c_cat * dx * X2
                acc = (dE <= 0.0) | (rng.random(n_runs) < np.exp(-beta * np.maximum(dE, 0.0)))
                th1[ar, idx] = np.where(acc, new, old)
                Z1 = np.where(acc, Z1n, Z1); X1 = np.where(acc, X1n, X1)
            else:
                idx = rng.integers(0, n, size=n_runs)
                old = th2[ar, idx]
                new = (rng.random(n_runs) * (2.0 * math.pi) if step_size >= math.pi
                       else old + (rng.random(n_runs) * 2.0 - 1.0) * step_size)
                dz = np.cos(new) - np.cos(old); dx = np.sin(new) - np.sin(old)
                Z2n = Z2 + dz; X2n = X2 + dx
                dE = c_drv * dx - s * (-h2 * dz + invN * (Z2n * Z2n - Z2 * Z2 + dz * Z1)) + c_cat * dx * X1
                acc = (dE <= 0.0) | (rng.random(n_runs) < np.exp(-beta * np.maximum(dE, 0.0)))
                th2[ar, idx] = np.where(acc, new, old)
                Z2 = np.where(acc, Z2n, Z2); X2 = np.where(acc, X2n, X2)

    ok = np.all(np.cos(th1) > 0.0, axis=1) & np.all(np.cos(th2) > 0.0, axis=1)
    return float(np.mean(ok))


def verify_weak_strong_bipartite(pool):
    print("\n" + "=" * 78)
    print("SECTION 5: THEOREM 3 — UNFRUSTRATED BIPARTITE WEAK-STRONG CLUSTER")
    print("=" * 78)

    def tracks_true(lam, T, n_s=200):
        beta = 1.0 / T
        m1z, m2z, m1x, m2x = 0.0, 0.0, 1.0, 1.0
        for s in np.linspace(0.01, 0.99, n_s):
            for _ in range(900):
                h1z = s * (1.0 + m1z + 0.5 * m2z)
                h2z = s * (-0.49 + m2z + 0.5 * m1z)
                h1x = (1.0 - s) - lam * s * (1.0 - s) * m2x
                h2x = (1.0 - s) - lam * s * (1.0 - s) * m1x
                H1 = math.hypot(h1z, h1x); H2 = math.hypot(h2z, h2x)
                t1 = math.tanh(beta * H1) / H1 if H1 > 1e-15 else beta
                t2 = math.tanh(beta * H2) / H2 if H2 > 1e-15 else beta
                nm1z, nm2z, nm1x, nm2x = h1z * t1, h2z * t2, h1x * t1, h2x * t2
                err = max(abs(nm1z - m1z), abs(nm2z - m2z), abs(nm1x - m1x), abs(nm2x - m2x))
                m1z = 0.6 * m1z + 0.4 * nm1z; m2z = 0.6 * m2z + 0.4 * nm2z
                m1x = 0.6 * m1x + 0.4 * nm1x; m2x = 0.6 * m2x + 0.4 * nm2x
                if err < 1e-12:
                    break
        return m2z > 0.5

    print("  [Theorem 3] Positive thermal survival threshold T_crit(lam) for bipartite XX catalyst:")
    for lam, exp_tc in [(0.0, 0.0), (1.5, 0.327), (2.275, 0.502), (2.5, 0.521), (3.0, 0.0)]:
        if not tracks_true(lam, 0.02):
            tc = 0.0
        else:
            lo, hi = 0.02, 0.70
            for _ in range(20):
                mid = 0.5 * (lo + hi)
                if tracks_true(lam, mid): lo = mid
                else: hi = mid
            tc = 0.5 * (lo + hi)
        print(f"    lam={lam:5.3f}: T_crit = {tc:.5f}")
        assert abs(tc - exp_tc) < 0.005

    print("  [Closed Gap] Weak-Strong Cluster (S1=n/2, S2=n/2) min_gap(N):")
    for lam in (0.0, 2.275):
        g_list = []
        for N in (8, 16, 24, 32):
            n = N // 2; d = n + 1
            m, Sz, Sx = spin_ops_1d(0.5 * n); I = np.eye(d)
            S1z = np.kron(Sz, I); S2z = np.kron(I, Sz); S1x = np.kron(Sx, I); S2x = np.kron(I, Sx)
            Hdrv = -2.0 * (S1x + S2x)
            Hcost = -(2.0 * S1z - 2.0 * 0.49 * S2z + (4.0 / N) * (S1z @ S1z + S2z @ S2z + S1z @ S2z))
            Hcat = (8.0 / N) * (S1x @ S2x)
            s_grid = np.linspace(0.68, 0.82, 29) if lam == 0.0 else np.linspace(0.55, 0.78, 24)
            mg, sg = 1e9, 0.7
            for s in s_grid:
                ev = eigh((1 - s) * Hdrv + s * Hcost + lam * s * (1 - s) * Hcat,
                          subset_by_index=[0, 1], eigvals_only=True)
                if ev[1] - ev[0] < mg:
                    mg, sg = float(ev[1] - ev[0]), float(s)
            for s in np.linspace(sg - 0.01, sg + 0.01, 21):
                ev = eigh((1 - s) * Hdrv + s * Hcost + lam * s * (1 - s) * Hcat,
                          subset_by_index=[0, 1], eigvals_only=True)
                mg = min(mg, float(ev[1] - ev[0]))
            g_list.append((N, mg))
        print(f"    lam={lam:5.3f}: " + ", ".join(f"N={N}:{g:.5f}" for N, g in g_list))
        if lam == 0.0: assert g_list[-1][1] < 0.001
        else: assert g_list[-1][1] > g_list[0][1] and g_list[-1][1] > 0.11

    print("  [Open-System AME] Exact full-2^N (S1, S2) independent AME over common wide tf in [4..64]:")
    Ns_ws = [8, 12, 16, 20]
    ws_tfs = [4.0, 8.0, 16.0, 32.0, 64.0]
    ws_cfgs = [
        (0.0,   'closed',      0.0,  0.0),
        (2.275, 'closed',      0.0,  0.0),
        (0.0,   'independent', 1e-3, 0.20),
        (2.275, 'independent', 1e-3, 0.20),
        (0.0,   'independent', 1e-2, 0.20),
        (2.275, 'independent', 1e-2, 0.20),
        (0.0,   'independent', 1e-2, 0.50),
        (2.275, 'independent', 1e-2, 0.50),
    ]
    tasks = [(lam, mode, eta, T, N, ws_tfs, 160) for (lam, mode, eta, T) in ws_cfgs for N in Ns_ws]
    tasks.sort(key=lambda t: (0 if t[1] == 'independent' else 1, -t[4]))
    res = list(pool.map(_ws_multi_job, tasks))
    by_ws = {}
    for lam, mode, eta, T, N, rows in res:
        by_ws[(lam, mode, eta, T, N)] = rows
    ws_slopes = {}
    for lam, mode, eta, T in ws_cfgs:
        t99s, parts = [], []
        for N in Ns_ws:
            tf_o, pgs, Se, t99 = min(by_ws[(lam, mode, eta, T, N)], key=lambda x: x[3])
            assert tf_o not in (ws_tfs[0], ws_tfs[-1])  # strictly interior optimum
            t99s.append(t99)
            parts.append(f"N={N}:{t99:.1f}(tf={tf_o:.0f},S={Se:.4f})")
        sl = float(np.polyfit(Ns_ws, np.log(t99s), 1)[0])
        ws_slopes[(lam, mode, eta, T)] = (sl, t99s[-1], Se)
        print(f"    lam={lam:5.3f} {mode:11s} eta={eta:5.0e} T={T:.2f} [b={sl:+.4f}]: " + " | ".join(parts))
    assert ws_slopes[(2.275, 'independent', 1e-3, 0.20)][2] > 0.997
    assert ws_slopes[(2.275, 'independent', 1e-3, 0.20)][0] < 0.042
    assert ws_slopes[(0.0,   'independent', 1e-3, 0.20)][0] > 0.088
    assert ws_slopes[(2.275, 'independent', 1e-2, 0.20)][0] < 0.050
    assert ws_slopes[(0.0,   'independent', 1e-2, 0.20)][0] > 0.090
    assert ws_slopes[(2.275, 'independent', 1e-2, 0.50)][0] > 0.080

    def H2(x):
        x = np.clip(x, 1e-15, 1.0 - 1e-15)
        return -x * np.log(x) - (1.0 - x) * np.log(1.0 - x)

    def cl_fdiff(beta):
        m2s = np.linspace(-0.9999, 0.9999, 1001)
        m1 = np.full_like(m2s, 0.9)
        for _ in range(60):
            m1 = np.tanh(beta * (1.0 + m1 + 0.5 * m2s))
        fs = (-0.5 * m1 + 0.245 * m2s - 0.25 * (m1 ** 2 + m2s ** 2 + m1 * m2s)
              - (0.5 * H2(0.5 * (1.0 + m1)) + 0.5 * H2(0.5 * (1.0 + m2s))) / beta)
        neg = m2s < 0
        i_n = int(np.argmin(fs[neg]))
        i_p = int(np.argmin(fs[~neg])) + int(np.sum(neg))
        fmax = float(np.max(fs[i_n:i_p + 1]))
        return float(fs[i_p] - fs[i_n]), fmax - float(fs[i_n])

    lo, hi = 1.14, 1.24
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if cl_fdiff(mid)[0] > 0: lo = mid
        else: hi = mid
    beta_star = 0.5 * (lo + hi)
    _, df_cl = cl_fdiff(beta_star)
    bdf_cl = beta_star * df_cl
    print(f"  [Classical Equilibrium] beta*={beta_star:.5f}, beta*df={bdf_cl:.6f}, N_cross={1.0/bdf_cl:.1f}")
    assert abs(beta_star - 1.18785) < 5e-4 and abs(bdf_cl - 0.012245) < 5e-4

    print("  [Classical SA & SVMC on Weak-Strong Cluster] Pure-NumPy vectorized runs:")
    sa_t = []
    for N, nsw in [(16, 4), (32, 8), (64, 16), (128, 32)]:
        p = vectorized_sa_ws(N, nsw, 0.2, 6.0, 600, 100 + N)
        sa_t.append((N, tts99(nsw, p), p))
    print("    Non-eq SA (cost-only): " + ", ".join(f"N={N}:{t:.1f}sw(p={p:.3f})" for N, t, p in sa_t))
    assert sa_t[-1][1] < 1300.0

    p_sv_0 = vectorized_svmc_ws(64, 0.0, 50.0, 0.25, 256, 150, 77)
    p_sv_ns_32 = vectorized_svmc_ws(32, 2.275, 50.0, 0.25, 256, 150, 78)
    p_sv_ns_64 = vectorized_svmc_ws(64, 2.275, 50.0, 0.25, 256, 150, 79)
    p_sv_ns_128 = vectorized_svmc_ws(128, 2.275, 50.0, 0.25, 256, 120, 80)
    p_sv_hot_128 = vectorized_svmc_ws(128, 2.275, 5.0, math.pi, 128, 200, 81)
    print(f"    Cold SVMC (beta=50, 256sw): lam=0 N=64 -> p={p_sv_0:.3f} | "
          f"lam=2.275 N=32,64,128 -> p={p_sv_ns_32:.3f}, {p_sv_ns_64:.3f}, {p_sv_ns_128:.3f}")
    print(f"    Matched-T SVMC (beta=5, 128sw): lam=2.275 N=128 -> p={p_sv_hot_128:.3f}")
    assert p_sv_0 < 0.02 and p_sv_ns_32 > 0.25 and p_sv_ns_64 > 0.25 and p_sv_ns_128 > 0.20
    assert p_sv_hot_128 < 0.06
    print("  [PASS] Section 5 Weak-Strong bipartite dichotomy & classical dequantization verified!")


# ============================================================================
# SECTION 6: TWO-RING ISING — SYMMETRY BREAKING, OPEN AME, ICE, CLASSICAL
# ============================================================================

_HAD_CACHE = {}


def _hadamard_matrix(k):
    if k not in _HAD_CACHE:
        H = np.array([[1.0]], dtype=np.float64)
        s2 = 1.0 / math.sqrt(2.0)
        for _ in range(k):
            H = s2 * np.block([[H, H], [H, -H]])
        _HAD_CACHE[k] = np.ascontiguousarray(H)
    return _HAD_CACHE[k]


def fwht_batch_np(x):
    B, dim = x.shape
    N = dim.bit_length() - 1
    a = N // 2; b = N - a
    da, db = 1 << a, 1 << b
    Ha = _hadamard_matrix(a); Hb = _hadamard_matrix(b)
    xr = np.ascontiguousarray(x.real.reshape(B, da, db))
    xi = np.ascontiguousarray(x.imag.reshape(B, da, db))
    return ((Ha @ xr) @ Hb + 1j * ((Ha @ xi) @ Hb)).reshape(B, dim)


def _tworing_ame_N8_worker(lam):
    N = 8; dim = 256; L = 4
    edges = build_two_ring_edges(N)
    idx = np.arange(dim, dtype=np.int64)
    ez = np.zeros(dim); Hx = np.zeros((dim, dim)); Hcat = np.zeros((dim, dim))
    for u, v, J in edges:
        ez += J * (1.0 - 2.0 * ((idx >> u) & 1)) * (1.0 - 2.0 * ((idx >> v) & 1))
        Hcat[idx, idx ^ (1 << u) ^ (1 << v)] += 1.0
    for i in range(N): Hx[idx, idx ^ (1 << i)] -= 1.0
    Hz = np.diag(ez)
    P_perm = (dim - 1) ^ idx
    S_perm = ((idx & ((1 << L) - 1)) << L) | (idx >> L)
    bit_masks = [((idx >> i) & 1).astype(bool) for i in range(N)]
    beta = 5.0; eta = 0.01; wc = 8.0 * math.pi; tf = 64.0; nsteps = 128; dt = tf / nsteps
    g0 = float(gamma_ohmic_vec(0.0, eta, beta, wc))
    psi0 = np.full(dim, 1.0 / math.sqrt(dim), dtype=np.complex128)
    rho = np.outer(psi0, psi0.conj())
    max_wpm = 0.0; min_wpp = 1.0
    I_dim = np.eye(dim, dtype=np.float64)
    for step in range(nsteps):
        s = (step + 0.5) / nsteps
        ev, U = eigh(s * Hz + (1 - s) * Hx + lam * s * (1 - s) * Hcat)
        re = U.T @ rho @ U
        ph = np.exp(-0.5j * dt * ev)
        re = (ph[:, None] * re) * ph[None, :].conj()
        W = np.zeros((dim, dim), dtype=np.float64)
        deph = np.zeros((dim, dim), dtype=np.float64)
        gam = gamma_ohmic_vec(ev[None, :] - ev[:, None], eta, beta, wc)
        np.fill_diagonal(gam, 0.0)
        for bm in bit_masks:
            U1 = U[bm, :]
            K = I_dim - 2.0 * (U1.T @ U1)
            dK = np.diag(K)
            deph += 0.5 * g0 * ((dK[:, None] - dK[None, :]) ** 2)
            W += gam * (K ** 2)
        out_r = np.sum(W, axis=0)
        W[np.arange(dim), np.arange(dim)] -= out_r
        p_new = markov_expm_vec(W, float(np.max(out_r)), dt, np.real(np.diag(re)))
        re *= np.exp(-dt * (deph + 0.5 * (out_r[:, None] + out_r[None, :])))
        np.fill_diagonal(re, p_new)
        re = (ph[:, None] * re) * ph[None, :].conj()
        rho = U @ re @ U.T
        eP = float(np.real(np.sum(rho[idx, P_perm])))
        eS = float(np.real(np.sum(rho[idx, S_perm])))
        ePS = float(np.real(np.sum(rho[idx, P_perm[S_perm]])))
        min_wpp = min(min_wpp, 0.25 * (1.0 + eP + eS + ePS))
        max_wpm = max(max_wpm, 0.25 * (1.0 + eP - eS - ePS))
    pgs = float(np.real(rho[0, 0] + rho[-1, -1]))
    return (lam, pgs, min_wpp, max_wpm)


def evolve_tworing_batch_np(N, ez_batch, ex_drv, ex_cat, lam, tf, nsteps):
    B, dim = ez_batch.shape
    psi = np.full((B, dim), 1.0 / math.sqrt(float(dim)), dtype=np.complex128)
    h = tf / nsteps
    ph_z = np.exp((-0.25j * h / nsteps) * ez_batch)
    step_z = np.exp((-0.5j * h / nsteps) * ez_batch)
    drv_vals = np.arange(-N, N + 1, dtype=np.float64)
    cat_vals = np.arange(-(N + 2), N + 3, dtype=np.float64)
    drv_idx = np.rint(ex_drv).astype(np.int32) + N
    cat_idx = np.rint(ex_cat).astype(np.int32) + (N + 2)
    for step in range(nsteps):
        s = (step + 0.5) / nsteps
        psi *= ph_z
        psi = fwht_batch_np(psi)
        ph_d = np.exp((-1j * h * (1.0 - s)) * drv_vals)
        ph_c = np.exp((-1j * h * lam * s * (1.0 - s)) * cat_vals)
        psi *= (ph_d[drv_idx] * ph_c[cat_idx])[None, :]
        psi = fwht_batch_np(psi)
        psi *= ph_z
        ph_z *= step_z
    return (np.abs(psi[:, 0]) ** 2) + (np.abs(psi[:, -1]) ** 2)


def _tworing_ice_worker(args):
    sh, lam, N_i, tf_v, seed_list = args
    n_seeds = len(seed_list)
    d_i = 1 << N_i
    id_i = np.arange(d_i, dtype=np.int64)
    ed_i = build_two_ring_edges(N_i)
    ex_d = np.zeros(d_i); ex_c = np.zeros(d_i)
    z_s = [1.0 - 2.0 * ((id_i >> j) & 1) for j in range(N_i)]
    for j in range(N_i): ex_d -= z_s[j]
    for u, v, _ in ed_i: ex_c += z_s[u] * z_s[v]
    ez_b = np.zeros((n_seeds, d_i), dtype=np.float64)
    for k_idx, sd in enumerate(seed_list):
        rng = np.random.default_rng(2000 + sd)
        for u, v, J in ed_i:
            dJ = rng.normal(0.0, sh) if sh > 0 else 0.0
            ez_b[k_idx] += (J + dJ) * z_s[u] * z_s[v]
        if sh > 0:
            for j in range(N_i):
                ez_b[k_idx] += rng.normal(0.0, sh) * z_s[j]
    nsteps_v = max(40, int(math.ceil(tf_v / 0.12)))
    ps = evolve_tworing_batch_np(N_i, ez_b, ex_d, ex_c, lam, tf_v, nsteps_v)
    return (sh, lam, N_i, tf_v, seed_list, ps)


def solve_tworing_transfer_matrix(N):
    L = N // 2; mid = L // 2

    def chain_M(Js):
        M = np.array([[0.0, 1e18], [1e18, 0.0]])
        for J in Js:
            step = np.array([[J, -J], [-J, J]])
            M = np.minimum(M[:, 0:1] + step[0:1, :], M[:, 1:2] + step[1:2, :])
        return M

    M_up = chain_M([-0.5 if i == 0 else -1.0 for i in range(mid)])
    M_lo = chain_M([-0.5 if i == L - 1 else -1.0 for i in range(mid, L)])
    M_ring = M_up + M_lo.T
    best_E = 1e18; spins = (1.0, -1.0)
    for a0 in (0, 1):
        for am in (0, 1):
            for b0 in (0, 1):
                for bm in (0, 1):
                    E = M_ring[a0, am] + M_ring[b0, bm] - spins[a0] * spins[b0] + (5.0 / 6.0) * spins[am] * spins[bm]
                    if E < best_E: best_E = E
    return float(best_E)


def vectorized_sa_tworing(N, n_sweeps, beta0, beta1, n_runs, seed):
    rng = np.random.default_rng(seed)
    edges = build_two_ring_edges(N); E0 = -N + 11.0 / 6.0
    nbr = [[] for _ in range(N)]; Jnbr = [[] for _ in range(N)]
    for u, v, J in edges:
        nbr[u].append(v); Jnbr[u].append(J); nbr[v].append(u); Jnbr[v].append(J)
    nbr_arr = [np.array(x, dtype=np.int32) for x in nbr]
    J_arr = [np.array(x, dtype=np.float64) for x in Jnbr]
    s = rng.choice(np.array([-1, 1], dtype=np.int8), size=(n_runs, N))
    E = np.zeros(n_runs, dtype=np.float64)
    for u, v, J in edges: E += J * s[:, u] * s[:, v]
    best_E = E.copy()
    betas = np.linspace(beta0, beta1, n_sweeps) if n_sweeps > 1 else np.array([beta1])
    for sw in range(n_sweeps):
        bt = float(betas[sw])
        for i in range(N):
            loc = s[:, nbr_arr[i]] @ J_arr[i]
            dE = -2.0 * s[:, i] * loc
            acc = (dE <= 0.0) | (rng.random(n_runs) < np.exp(-bt * np.maximum(dE, 0.0)))
            s[acc, i] *= -1; E[acc] += dE[acc]; best_E = np.minimum(best_E, E)
    return float(np.mean(best_E <= E0 + 1e-9))


def vectorized_pticm_tworing(N, betas, n_icm, n_steps, n_runs, seed):
    rng = np.random.default_rng(seed)
    edges = build_two_ring_edges(N); E0 = -N + 11.0 / 6.0; M = len(betas)
    nbr = [[] for _ in range(N)]; Jnbr = [[] for _ in range(N)]
    for u, v, J in edges:
        nbr[u].append(v); Jnbr[u].append(J); nbr[v].append(u); Jnbr[v].append(J)
    nbr_arr = [np.array(x, dtype=np.int32) for x in nbr]
    J_arr = [np.array(x, dtype=np.float64) for x in Jnbr]

    def calc_E(cfg):
        out = np.zeros(cfg.shape[:-1], dtype=np.float64)
        for u, v, J in edges: out += J * cfg[..., u] * cfg[..., v]
        return out

    sA = rng.choice(np.array([-1, 1], dtype=np.int8), size=(n_runs, M, N))
    sB = rng.choice(np.array([-1, 1], dtype=np.int8), size=(n_runs, M, N))
    EA = calc_E(sA); EB = calc_E(sB)
    found = (np.min(EA, axis=1) <= E0 + 1e-9) | (np.min(EB, axis=1) <= E0 + 1e-9)
    bt_col = betas[None, :]
    for sw in range(n_steps):
        for i in range(N):
            locA = np.tensordot(sA[:, :, nbr_arr[i]], J_arr[i], axes=([-1], [0]))
            dEA = -2.0 * sA[:, :, i] * locA
            accA = (dEA <= 0.0) | (rng.random((n_runs, M)) < np.exp(-bt_col * np.maximum(dEA, 0.0)))
            sA[:, :, i] = np.where(accA, -sA[:, :, i], sA[:, :, i]); EA = np.where(accA, EA + dEA, EA)
            locB = np.tensordot(sB[:, :, nbr_arr[i]], J_arr[i], axes=([-1], [0]))
            dEB = -2.0 * sB[:, :, i] * locB
            accB = (dEB <= 0.0) | (rng.random((n_runs, M)) < np.exp(-bt_col * np.maximum(dEB, 0.0)))
            sB[:, :, i] = np.where(accB, -sB[:, :, i], sB[:, :, i]); EB = np.where(accB, EB + dEB, EB)
        for t in range(M - n_icm, M):
            diff = (sA[:, t, :] != sB[:, t, :])
            cnt = np.sum(diff, axis=1)
            active = (cnt > 0) & (cnt < N)
            if np.any(active):
                act_idx = np.where(active)[0]
                shifts = rng.integers(0, N, size=len(act_idx))
                mask = np.zeros((len(act_idx), N), dtype=bool)
                for row_i, (r, sh) in enumerate(zip(act_idx, shifts)):
                    for k in range(N):
                        site = (int(sh) + k) % N
                        if diff[r, site]: mask[row_i, site] = True; break
                d_sub = diff[act_idx]
                for _ in range(N // 2 + 1):
                    nxt = mask.copy()
                    for u, v, _ in edges:
                        nxt[:, u] |= (mask[:, v] & d_sub[:, u])
                        nxt[:, v] |= (mask[:, u] & d_sub[:, v])
                    if np.array_equal(nxt, mask): break
                    mask = nxt
                non_full = np.sum(mask, axis=1) < N
                if np.any(non_full):
                    rows_ok = act_idx[non_full]; m_ok = mask[non_full]
                    tmp = sA[rows_ok, t, :].copy()
                    sA[rows_ok, t, :] = np.where(m_ok, sB[rows_ok, t, :], sA[rows_ok, t, :])
                    sB[rows_ok, t, :] = np.where(m_ok, tmp, sB[rows_ok, t, :])
                    EA[rows_ok, t] = calc_E(sA[rows_ok, t, :]); EB[rows_ok, t] = calc_E(sB[rows_ok, t, :])
        par = sw & 1
        for t in range(par, M - 1, 2):
            db = float(betas[t + 1] - betas[t])
            dA = db * (EA[:, t + 1] - EA[:, t])
            swA = (dA >= 0.0) | (rng.random(n_runs) < np.exp(np.minimum(dA, 0.0)))
            if np.any(swA):
                tmp = sA[swA, t, :].copy(); sA[swA, t, :] = sA[swA, t + 1, :]; sA[swA, t + 1, :] = tmp
                tE = EA[swA, t].copy(); EA[swA, t] = EA[swA, t + 1]; EA[swA, t + 1] = tE
            dB = db * (EB[:, t + 1] - EB[:, t])
            swB = (dB >= 0.0) | (rng.random(n_runs) < np.exp(np.minimum(dB, 0.0)))
            if np.any(swB):
                tmp = sB[swB, t, :].copy(); sB[swB, t, :] = sB[swB, t + 1, :]; sB[swB, t + 1, :] = tmp
                tE = EB[swB, t].copy(); EB[swB, t] = EB[swB, t + 1]; EB[swB, t + 1] = tE
        found |= (np.min(EA, axis=1) <= E0 + 1e-9) | (np.min(EB, axis=1) <= E0 + 1e-9)
    return float(np.mean(found))


def vectorized_sa_pspin(N, p, n_sweeps, beta0, beta1, n_runs, seed):
    rng = np.random.default_rng(seed)
    k = rng.binomial(N, 0.5, size=n_runs).astype(np.int32)
    best_k = k.copy()
    betas = np.linspace(beta0, beta1, n_sweeps) if n_sweeps > 1 else np.array([beta1])
    for sw in range(n_sweeps):
        bt = float(betas[sw])
        for _ in range(N):
            E_old = -N * (((2.0 * k - N) / N) ** p)
            kn = np.where(rng.random(n_runs) < k / float(N), k - 1, k + 1)
            dE = -N * (((2.0 * kn - N) / N) ** p) - E_old
            acc = (dE <= 0.0) | (rng.random(n_runs) < np.exp(-bt * np.maximum(dE, 0.0)))
            k = np.where(acc, kn, k); best_k = np.maximum(best_k, k)
    return float(np.mean(best_k == N))


def _tworing_classical_worker(args):
    N_c, nsw_sa, st_pt = args
    betas_pt = np.geomspace(0.2, 6.0, 8)
    p_sa = vectorized_sa_tworing(N_c, nsw_sa, 0.2, 6.0, 500, 300 + N_c)
    p_pt = vectorized_pticm_tworing(N_c, betas_pt, 4, st_pt, 250, 400 + N_c)
    return (N_c, tts99(nsw_sa, p_sa), p_sa, tts99(st_pt * 16, p_pt), p_pt)


def verify_two_ring_and_classical(pool):
    print("\n" + "=" * 78)
    print("SECTION 6: TWO-RING ISING — SYMMETRY BREAKING, OPEN AME, ICE & CLASSICAL")
    print("=" * 78)

    N = 8; dim = 256; L = 4
    edges = build_two_ring_edges(N)
    idx = np.arange(dim, dtype=np.int64)
    ez = np.zeros(dim); Hx = np.zeros((dim, dim)); Hcat = np.zeros((dim, dim))
    for u, v, J in edges:
        ez += J * (1.0 - 2.0 * ((idx >> u) & 1)) * (1.0 - 2.0 * ((idx >> v) & 1))
        Hcat[idx, idx ^ (1 << u) ^ (1 << v)] += 1.0
    for i in range(N): Hx[idx, idx ^ (1 << i)] -= 1.0
    Hz = np.diag(ez)
    P_perm = (dim - 1) ^ idx
    S_perm = ((idx & ((1 << L) - 1)) << L) | (idx >> L)

    print("  [Symmetry-Sector Inversion, N=8] Max(E_{0''} - E_0^global) over s in [0.1, 0.9]:")
    for lam in (0.0, -2.0, 1.5, 4.0):
        max_inv = 0.0; inv_sec = "(+,+)"
        for s in np.linspace(0.10, 0.90, 17):
            ev, U = eigh(s * Hz + (1 - s) * Hx + lam * s * (1 - s) * Hcat)
            v0 = U[:, 0]
            p0 = float(np.sum(v0 * v0[P_perm])); s0 = float(np.sum(v0 * v0[S_perm]))
            e_pp = None
            for k in range(12):
                vk = U[:, k]
                if np.sum(vk * vk[P_perm]) > 0.5 and np.sum(vk * vk[S_perm]) > 0.5:
                    e_pp = float(ev[k]); break
            if e_pp - float(ev[0]) > max_inv:
                max_inv = e_pp - float(ev[0])
                inv_sec = f"({'+' if p0>0 else '-'},{'+' if s0>0 else '-'})"
        print(f"    lam={lam:4.1f}: max(E_0'' - E_0^glob) = {max_inv:.5f} (global GS sector {inv_sec})")
        if lam <= 0.0: assert max_inv < 1e-10
        else: assert max_inv > 0.15

    ex_drv = np.zeros(dim); ex_cat = np.zeros(dim)
    for i in range(N): ex_drv -= (1.0 - 2.0 * ((idx >> i) & 1))
    for u, v, _ in edges: ex_cat += (1.0 - 2.0 * ((idx >> u) & 1)) * (1.0 - 2.0 * ((idx >> v) & 1))
    p_fwht = float(evolve_tworing_batch_np(N, ez[None, :], ex_drv, ex_cat, 1.5, 16.0, 200)[0])
    psi = np.full(dim, 1.0 / math.sqrt(dim), dtype=np.complex128)
    for step in range(200):
        s = (step + 0.5) / 200
        ev, U = eigh(s * Hz + (1 - s) * Hx + 1.5 * s * (1 - s) * Hcat)
        psi = U @ (np.exp(-1j * (16.0 / 200) * ev) * (U.T @ psi))
    p_eigh = float(abs(psi[0]) ** 2 + abs(psi[-1]) ** 2)
    print(f"  [FWHT vs Dense eigh Validation, N=8, lam=1.5, tf=16] FWHT={p_fwht:.7f}, eigh={p_eigh:.7f}, diff={abs(p_fwht-p_eigh):.2e}")
    assert abs(p_fwht - p_eigh) < 5e-5

    print("  [Exact N=8 Full-2^N Independent-Qubit AME (dim=256, tf=64, eta=0.01, T=0.20)]:")
    ame_res = list(pool.map(_tworing_ame_N8_worker, [0.0, -2.0, 1.5, 4.0]))
    w_pm_max = {}
    for lam, pgs, min_wpp, max_wpm in ame_res:
        w_pm_max[lam] = max_wpm
        print(f"    lam={lam:4.1f}: pgs={pgs:.4f}, min_w(+,+)={min_wpp:.3f}, max_w(+,-)={max_wpm:.3f}")
    assert w_pm_max[-2.0] < 0.02 and w_pm_max[0.0] < 0.06
    assert w_pm_max[1.5] > 0.18 and w_pm_max[4.0] > 0.40

    print("  [Two-Ring Static ICE Scaling (N=8..14, common tf in [4..256], 2000-resample paired bootstrap)]:")
    Ns_ice = [8, 10, 12, 14]
    ice_tasks = []
    # Common wide tf grid [4, 8, 16, 32, 64, 128, 256] for noiseless, and bracketing common grid for ICE
    for sh in (0.0, 0.05):
        for lam in (0.0, -2.0, 1.5):
            tf_grid = (4.0, 8.0, 16.0, 32.0, 64.0, 128.0, 256.0) if sh == 0.0 else (
                (4.0, 8.0, 16.0) if lam <= 0.0 else (32.0, 64.0, 128.0, 256.0)
            )
            for N_i in Ns_ice:
                for tf_v in tf_grid:
                    if sh == 0.0:
                        ice_tasks.append((sh, lam, N_i, tf_v, [0]))
                    elif N_i == 14 and tf_v >= 128.0:
                        for c0 in range(0, 24, 3):
                            ice_tasks.append((sh, lam, N_i, tf_v, list(range(c0, c0 + 3))))
                    elif N_i >= 12 and tf_v >= 64.0:
                        for c0 in range(0, 24, 6):
                            ice_tasks.append((sh, lam, N_i, tf_v, list(range(c0, c0 + 6))))
                    else:
                        ice_tasks.append((sh, lam, N_i, tf_v, list(range(24))))
    ice_tasks.sort(key=lambda t: (-t[2], -t[3], -len(t[4])))
    ice_out = list(pool.map(_tworing_ice_worker, ice_tasks))
    raw_ice = defaultdict(dict)
    for sh, lam, N_i, tf_v, s_list, ps in ice_out:
        for sd, pv in zip(s_list, ps):
            raw_ice[(sh, lam, N_i, tf_v)][sd] = float(pv)
    by_ice = defaultdict(lambda: defaultdict(list))
    for (sh, lam, N_i, tf_v), sd_map in raw_ice.items():
        ps_arr = np.array([sd_map[k] for k in sorted(sd_map.keys())], dtype=np.float64)
        pm = float(np.mean(ps_arr))
        by_ice[(sh, lam)][N_i].append((tts99(tf_v, pm), tf_v, pm, ps_arr))

    ice_rows = {}
    for sh in (0.0, 0.05):
        for lam in (0.0, -2.0, 1.5):
            rows = []
            for N_i in Ns_ice:
                t99, tf_o, pm, ps = min(by_ice[(sh, lam)][N_i], key=lambda x: x[0])
                rows.append((N_i, t99, tf_o, pm, ps))
            sl = float(np.polyfit(Ns_ice, np.log([r[1] for r in rows]), 1)[0])
            ice_rows[(sh, lam)] = (sl, rows)
            ci_txt = ""
            if sh > 0:
                rng_b = np.random.default_rng(123)
                bsl = []
                for _ in range(2000):
                    bt = [tts99(r[2], float(np.mean(rng_b.choice(r[4], size=len(r[4]), replace=True)))) for r in rows]
                    bsl.append(float(np.polyfit(Ns_ice, np.log(bt), 1)[0]))
                lo, hi = np.percentile(bsl, [2.5, 97.5])
                ci_txt = f" [95% CI: {lo:+.4f}, {hi:+.4f}]"
            print(f"    sigma={sh:.2f}, lam={lam:4.1f} [b={sl:+.4f}{ci_txt}]: "
                  + ", ".join(f"N={r[0]}:{r[1]:.1f}(tf={r[2]:.0f})" for r in rows))

    rng_p = np.random.default_rng(456)
    r_ns = ice_rows[(0.05, 1.5)][1]; r_st = ice_rows[(0.05, -2.0)][1]
    dbs = []
    for _ in range(2000):
        idx_s = rng_p.integers(0, 24, size=24)
        bt_ns = [tts99(r[2], float(np.mean(r[4][idx_s]))) for r in r_ns]
        bt_st = [tts99(r[2], float(np.mean(r[4][idx_s]))) for r in r_st]
        dbs.append(float(np.polyfit(Ns_ice, np.log(bt_ns), 1)[0] - np.polyfit(Ns_ice, np.log(bt_st), 1)[0]))
    db_pt = ice_rows[(0.05, 1.5)][0] - ice_rows[(0.05, -2.0)][0]
    db_lo, db_hi = np.percentile(dbs, [2.5, 97.5])
    deg_ns_14 = r_ns[-1][1] / ice_rows[(0.0, 1.5)][1][-1][1]
    deg_st_14 = r_st[-1][1] / ice_rows[(0.0, -2.0)][1][-1][1]
    print(f"  [Paired Bootstrap sigma=0.05, N=8..14] Delta_b(lam=1.5 vs -2.0) = {db_pt:+.4f} [95% CI: {db_lo:+.4f}, {db_hi:+.4f}]")
    print(f"  [ICE Degradation at N=14 (sigma=0.05/0)] lam=1.5: {deg_ns_14:.2f}x vs lam=-2.0: {deg_st_14:.2f}x")
    assert db_lo > 0.20 and deg_ns_14 > 1.8 and deg_st_14 < 1.10

    print("  [Classical Exact O(N) Treewidth-3 Transfer Matrix on Two-Ring]:")
    for N_tm in (8, 16, 64, 256, 1024):
        ts = time.perf_counter()
        E0 = solve_tworing_transfer_matrix(N_tm)
        dt_ms = (time.perf_counter() - ts) * 1e3
        assert abs(E0 - (-N_tm + 11.0 / 6.0)) < 1e-12
        print(f"    N={N_tm:4d}: E0={E0:10.4f} (exact), time={dt_ms:.3f} ms")

    print("  [Classical Black-Box PT-ICM & SA on Two-Ring (N=8..32) — Polynomial O(N^2)]:")
    cl_jobs = [(32, 256, 64), (24, 256, 32), (16, 256, 16), (12, 256, 8), (8, 2, 1)]
    cl_res = sorted(pool.map(_tworing_classical_worker, cl_jobs), key=lambda x: x[0])
    pt_vals, sa_vals = [], []
    for N_c, t_sa, p_sa, t_pt, p_pt in cl_res:
        sa_vals.append((N_c, t_sa)); pt_vals.append((N_c, t_pt))
        print(f"    N={N_c:2d}: SA TTS99*={t_sa:7.1f} sw (p={p_sa:.3f}) | PT-ICM TTS99*={t_pt:7.1f} sw (p={p_pt:.3f})")
    alpha_pt = float(np.polyfit(np.log([x[0] for x in pt_vals]), np.log([x[1] for x in pt_vals]), 1)[0])
    alpha_sa = float(np.polyfit(np.log([x[0] for x in sa_vals]), np.log([x[1] for x in sa_vals]), 1)[0])
    print(f"    --> Power-law fits (N=8..32): PT-ICM ~ N^{alpha_pt:.2f}, SA ~ N^{alpha_sa:.2f} (vs exponential QA!)")
    assert alpha_pt < 2.6 and alpha_sa < 2.6 and pt_vals[-1][1] < 2000.0

    print("  [Classical Tuned SA on p=5 Ferromagnetic p-Spin (N=8..32) — Polynomial O(N^1.2)]:")
    ps_sa = []
    for N_c, nsw in [(8, 16), (16, 32), (24, 64), (32, 128)]:
        p_s = vectorized_sa_pspin(N_c, 5, nsw, 0.1, 4.0, 600, 500 + N_c)
        ps_sa.append((N_c, tts99(nsw, p_s), p_s))
    alpha_ps = float(np.polyfit(np.log([x[0] for x in ps_sa]), np.log([x[1] for x in ps_sa]), 1)[0])
    print("    " + ", ".join(f"N={N}:{t:.1f}sw(p={p:.3f})" for N, t, p in ps_sa) + f" | pow ~ N^{alpha_ps:.2f}")
    assert alpha_ps < 1.5 and ps_sa[-1][1] < 200.0
    print("  [PASS] Section 6 two-ring symmetry breaking, open AME, ICE & classical baselines verified!")


def main():
    t0 = time.time()
    n_workers = min(12, os.cpu_count() or 1)
    print(f"PC-001411 Verification Suite Rev 2 (pure stdlib + numpy + scipy, workers={n_workers})")
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=_MP_CTX) as pool:
        for name, fn in [
            ("Sec 1", lambda: verify_baselines()),
            ("Sec 2", lambda: verify_theorems_1_and_2()),
            ("Sec 3", lambda: verify_schur_weyl_exactness()),
            ("Sec 4", lambda: verify_pspin_open_ame(pool)),
            ("Sec 5", lambda: verify_weak_strong_bipartite(pool)),
            ("Sec 6", lambda: verify_two_ring_and_classical(pool)),
        ]:
            ts = time.time()
            fn()
            print(f"  [{name} elapsed: {time.time() - ts:.1f}s]", flush=True)
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t0:.1f}s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
