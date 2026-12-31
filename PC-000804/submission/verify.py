#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000804 (PC-804, Revision Round 2 / Hardened for issue #11887):
"Use of precise spike timing in neocortical sensory coding".

Verifies all mathematical theorems, convex Bertschinger-PID intersection
information bounds and general Markov-bottleneck timescale dominance (Theorem 1),
repaired N >= 1 causal non-monotonicity and square-root leverage counterexamples
plus 4-mechanism tri-intervention identifiability (Theorem 2: Proposition 2.1,
Theorem 2.2, Theorem 2.3), continuous-time non-identifiability with calibrated
causal timescale tau_II^causal(eps) = tau* on both R and periodic T_T (Theorem 3),
closed-form biophysical transfer-function laws, Bakry-Emery derivative identities,
global exponential-activation trichotomy, asymptotic large-mu Siegert curvature
transition (including the boundary sigma_I^2 tau_m = 1/6), numerical observations
across the full jitter range for all five Siegert LIF regimes (explicitly
verifying r_w'''(0) > 0 and non-applicability of the large-mu expansion at
mu*tau_m ~ 1), direct spiking Monte Carlo, empirical re-analysis of S1/A1/V1/OB
datasets with global profile-likelihood CIs, and finite-trial statistical power.

Dependencies: Python 3 stdlib + numpy + scipy only (offline, deterministic).
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, linprog, minimize, minimize_scalar
from scipy.special import erf, erfc, erfcx, erfinv
from scipy.stats import chi2, norm


# =============================================================================
# Core Information-Theoretic & Exact Bertschinger-PID (Pica et al. 2017) Tools
# =============================================================================

def h2(p):
    """Binary Shannon entropy in bits."""
    p_arr = np.asarray(p, dtype=float)
    p_clip = np.clip(p_arr, 0.0, 1.0)
    out = np.zeros_like(p_clip)
    m = (p_clip > 1e-15) & (p_clip < 1.0 - 1e-15)
    out[m] = -p_clip[m] * np.log2(p_clip[m]) - (1.0 - p_clip[m]) * np.log2(1.0 - p_clip[m])
    return float(out) if np.ndim(p) == 0 else out


def entropy_1d(p):
    p = np.asarray(p, dtype=float)
    m = p > 1e-15
    return float(-np.sum(p[m] * np.log2(p[m])))


def mi_2d(p):
    """Mutual information I(X; Y) in bits from 2D joint table p[x, y]."""
    px = p.sum(axis=1, keepdims=True)
    py = p.sum(axis=0, keepdims=True)
    m = p > 1e-15
    return float(np.sum(p[m] * np.log2(p[m] / (px * py)[m])))


def cmi_3d(p_xyz):
    """Conditional mutual information I(X; Y | Z) in bits from p[x, y, z]."""
    pZ = p_xyz.sum(axis=(0, 1))
    val = 0.0
    for z in range(p_xyz.shape[2]):
        if pZ[z] > 1e-15:
            val += pZ[z] * mi_2d(p_xyz[:, :, z] / pZ[z])
    return float(val)


def tv_dist(p, q):
    return 0.5 * float(np.sum(np.abs(p - q)))


def kl_div(p, q):
    m = p > 1e-15
    if np.any(q[m] <= 1e-15):
        return float("inf")
    return float(np.sum(p[m] * np.log2(p[m] / q[m])))


def I_XY_Z(q):
    """Mutual information I_q((X, Y); Z) in bits from q[x, y, z]."""
    qXY = q.sum(axis=2, keepdims=True)
    pZ = q.sum(axis=(0, 1), keepdims=True)
    m = q > 1e-15
    return float(np.sum(q[m] * np.log2(q[m] / (qXY * pZ)[m])))


def SI_bertschinger(p_xyz, ipf_iters=120, fw_iters=50, tol=1e-9):
    """
    Exact Bertschinger et al. (2014) shared (redundant) information:
        SI(Z : {X; Y}) = I(X; Z) + I(Y; Z) - min_{q in Delta_p} I_q((X, Y); Z),
    where Delta_p = {q >= 0 : q(x,z) = p(x,z), q(y,z) = p(y,z)}.
    Uses Csiszar-Tusnady alternating I-projection followed by Frank-Wolfe refinement.
    """
    nX, nY, nZ = p_xyz.shape
    pXZ = p_xyz.sum(axis=1)
    pYZ = p_xyz.sum(axis=0)
    pZ = p_xyz.sum(axis=(0, 1))

    q0 = np.zeros_like(p_xyz)
    for z in range(nZ):
        if pZ[z] > 1e-15:
            q0[:, :, z] = np.outer(pXZ[:, z], pYZ[:, z]) / pZ[z]
    q = 0.5 * q0 + 0.5 * p_xyz

    for _ in range(ipf_iters):
        r = np.maximum(q.sum(axis=2), 1e-300)
        q_new = np.zeros_like(q)
        for z in range(nZ):
            if pZ[z] <= 1e-15:
                continue
            px = pXZ[:, z]
            py = pYZ[:, z]
            M = r.copy()
            for _ in range(25):
                rs = M.sum(axis=1, keepdims=True)
                M = np.divide(M * px[:, None], rs, out=np.zeros_like(M), where=rs > 1e-300)
                cs = M.sum(axis=0, keepdims=True)
                M = np.divide(M * py[None, :], cs, out=np.zeros_like(M), where=cs > 1e-300)
            q_new[:, :, z] = M
        if np.max(np.abs(q_new - q)) < 1e-12:
            q = q_new
            break
        q = q_new

    lp_data = []
    for z in range(nZ):
        if pZ[z] <= 1e-15:
            lp_data.append(None)
            continue
        px_z = np.maximum(pXZ[:, z] / pZ[z], 0.0)
        py_z = np.maximum(pYZ[:, z] / pZ[z], 0.0)
        px_z /= px_z.sum()
        py_z /= py_z.sum()
        A_eq, b_eq = [], []
        for x in range(nX):
            row = np.zeros(nX * nY)
            row[x * nY : (x + 1) * nY] = 1.0
            A_eq.append(row)
            b_eq.append(px_z[x])
        for y in range(nY - 1):
            row = np.zeros(nX * nY)
            row[y::nY] = 1.0
            A_eq.append(row)
            b_eq.append(py_z[y])
        lp_data.append((np.array(A_eq), np.array(b_eq)))

    best_val = I_XY_Z(q)
    val_p = I_XY_Z(p_xyz)
    if val_p < best_val:
        q = p_xyz.copy()
        best_val = val_p
    for _ in range(fw_iters):
        qXY = q.sum(axis=2, keepdims=True)
        eps = 1e-15
        grad = np.log((np.maximum(q, 0.0) + eps) / (np.maximum(qXY, 0.0) + eps)) / np.log(2.0)
        s = np.zeros_like(q)
        ok = True
        for z in range(nZ):
            if lp_data[z] is None:
                continue
            A_eq, b_eq = lp_data[z]
            res = linprog(grad[:, :, z].ravel(), A_eq=A_eq, b_eq=b_eq, bounds=(0, 1), method="highs")
            if res.x is None:
                ok = False
                break
            s[:, :, z] = (res.x * pZ[z]).reshape(nX, nY)
        if not ok:
            break
        d = s - q
        gap = -float(np.sum(grad * d))
        if gap < tol:
            break
        res_ls = minimize_scalar(
            lambda a: I_XY_Z(q + a * d), bounds=(0.0, 1.0), method="bounded", options={"xatol": 1e-12}
        )
        if res_ls.fun < best_val:
            q = q + res_ls.x * d
            best_val = res_ls.fun
        else:
            break

    return mi_2d(pXZ) + mi_2d(pYZ) - best_val


def II_pica(p_SRC):
    """Pica et al. (2017) intersection information I_II(S; R; C)."""
    siC = SI_bertschinger(p_SRC)
    siS = SI_bertschinger(np.transpose(p_SRC, (1, 2, 0)))
    return min(siC, siS), siC, siS


# =============================================================================
# Wrapped Gaussian & Periodic Heat Kernel Tools (Theorem 3 & Prop. 2.1)
# =============================================================================

def q_periodic_gauss(r, sigma, T):
    """Exact acceptance probability P(d_T(eps, 0) <= r) for eps ~ N(0, sigma^2) on R/TZ."""
    if sigma <= 0.0:
        return 1.0
    if r <= 0.0:
        return 0.0
    if r >= 0.5 * T:
        return 1.0
    if sigma / T >= 0.15:
        n = np.arange(1, 80, dtype=float)
        terms = np.exp(-2.0 * (np.pi**2) * (n**2) * (sigma / T) ** 2) * np.sin(2.0 * np.pi * n * r / T) / n
        return float(2.0 * r / T + (2.0 / np.pi) * np.sum(terms))
    k = np.arange(-12, 13, dtype=float)
    denom = np.sqrt(2.0) * sigma
    return float(0.5 * np.sum(erf((k * T + r) / denom) - erf((k * T - r) / denom)))


def p_periodic_gauss_deriv(x, sigma, T):
    """Exact spatial derivative d/dx p_sigma^T(x) via Jacobi triple product / Fourier series."""
    if sigma / T >= 0.15:
        n = np.arange(1, 80, dtype=float)
        terms = n * np.exp(-2.0 * (np.pi**2) * (n**2) * (sigma / T) ** 2) * np.sin(2.0 * np.pi * n * x / T)
        return float(-(4.0 * np.pi / (T**2)) * np.sum(terms))
    k = np.arange(-12, 13, dtype=float)
    y = x + k * T
    return float(-np.sum(y * np.exp(-0.5 * (y / sigma) ** 2)) / (np.sqrt(2.0 * np.pi) * sigma**3))


def mix_mi(P_sc, q):
    """Exact mutual information f(q) = I(q P_obs(S,C) + (1-q) P_obs(S) P_obs(C))."""
    pS = P_sc.sum(axis=1, keepdims=True)
    pC = P_sc.sum(axis=0, keepdims=True)
    Pq = q * P_sc + (1.0 - q) * (pS * pC)
    return mi_2d(Pq)


# =============================================================================
# Biophysical Transfer-Function & Exact Analytical Siegert Tools (Theorem 4)
# =============================================================================

def R_single_pole(tau, tau_m, sigma):
    """Exact Fourier integral int (dw/2pi) e^{-sigma^2 w^2} cos(w tau) / (1 + w^2 tau_m^2)."""
    tau = abs(tau)
    if sigma < 1e-12:
        return float(np.exp(-tau / tau_m) / (2.0 * tau_m))
    a = sigma / tau_m
    c = tau / (2.0 * sigma)
    return float((1.0 / (4.0 * tau_m)) * np.exp(-c * c) * (erfcx(a - c) + erfcx(a + c)))


def R_double_pole(tau, tau_m, tau_s, sigma):
    """Exact autocorrelation for synaptic (tau_s) + membrane (tau_m) filter under jitter sigma."""
    return (
        tau_m**2 * R_single_pole(tau, tau_m, sigma) - tau_s**2 * R_single_pole(tau, tau_s, sigma)
    ) / (tau_m**2 - tau_s**2)


def Var_corr_lif(v_c, tau_m, tau_c, sigma):
    """Exact correlated membrane variance Var_corr(V; sigma) in NERM under Gaussian jitter sigma."""
    if abs(tau_c - tau_m) < 1e-10:
        x = sigma / tau_m
        return float(0.5 * v_c * tau_m**2 * (erfcx(x) * (1.0 - 2.0 * x**2) + 2.0 * x / np.sqrt(np.pi)))
    return float(
        (v_c * tau_m**2 * tau_c / (tau_c**2 - tau_m**2))
        * (tau_c * erfcx(sigma / tau_c) - tau_m * erfcx(sigma / tau_m))
    )


def phi_siegert(t):
    """Siegert integrand phi(t) = exp(t^2) * (1 + erf(t)) = erfcx(-t)."""
    return float(erfcx(-t)) if t <= 0.0 else float(np.exp(t * t) * (1.0 + erf(t)))


def phi_siegert_derivs(t):
    """Exact analytical phi(t), phi'(t), phi''(t), phi'''(t) with cancellation-free asymptotic tail."""
    if t < -20.0:
        x = -t
        c = 1.0 / np.sqrt(np.pi)
        p0 = p1 = p2 = p3 = 0.0
        df = 1.0
        for k in range(12):
            if k > 0:
                df *= 2 * k - 1
            coeff = c * ((-1) ** k) * df / (2.0**k)
            n = 2 * k + 1
            p0 += coeff / (x**n)
            p1 += coeff * n / (x ** (n + 1))
            p2 += coeff * n * (n + 1) / (x ** (n + 2))
            p3 += coeff * n * (n + 1) * (n + 2) / (x ** (n + 3))
        return p0, p1, p2, p3
    p0 = phi_siegert(t)
    p1 = 2.0 * t * p0 + 2.0 / np.sqrt(np.pi)
    p2 = 2.0 * p0 + 2.0 * t * p1
    p3 = 4.0 * p1 + 2.0 * t * p2
    return p0, p1, p2, p3


def r_siegert(mu, tau_m, sigma_I):
    """Exact white-noise LIF firing rate (Siegert 1951; Ibanez-Berganza et al. 2025 Eq. E2)."""
    s = sigma_I * np.sqrt(tau_m)
    Theta = (1.0 - mu * tau_m) / s
    H = (-mu * tau_m) / s
    if Theta > 25.0:
        return 0.0
    val, _ = quad(phi_siegert, H, Theta, limit=200, epsabs=1e-13, epsrel=1e-13)
    return float(1.0 / (np.sqrt(np.pi) * tau_m * val))


def r_siegert_exact_derivs(mu, tau_m, sigma_I):
    """Analytical f, f', f'', f''' of r_w(mu; fixed sigma_I) via phi'(t) = 2 t phi(t) + 2/sqrt(pi), overflow-safe."""
    s = sigma_I * np.sqrt(tau_m)
    H = (-mu * tau_m) / s
    Theta = (1.0 - mu * tau_m) / s
    if Theta > 25.0:
        return 0.0, 0.0, 0.0, 0.0
    F, _ = quad(phi_siegert, H, Theta, limit=200, epsabs=1e-13, epsrel=1e-13)
    pTh0, pTh1, pTh2, _ = phi_siegert_derivs(Theta)
    pH0, pH1, pH2, _ = phi_siegert_derivs(H)
    F1 = -(pTh0 - pH0)
    F2 = +(pTh1 - pH1)
    F3 = -(pTh2 - pH2)
    g0 = 1.0 / F
    a1, a2, a3 = F1 / F, F2 / F, F3 / F
    g1 = -g0 * a1
    g2 = g0 * (2.0 * a1**2 - a2)
    g3 = g0 * (-6.0 * a1**3 + 6.0 * a1 * a2 - a3)
    scale = 1.0 / (np.sqrt(np.pi) * tau_m)
    c = np.sqrt(tau_m) / sigma_I
    return float(scale * g0), float(scale * g1 * c), float(scale * g2 * c**2), float(scale * g3 * c**3)


def E_pulse_ffi(sigma, tau_m, tau_E, tau_I, gamma, d_FFI):
    """Total filtered pulse energy E_0(sigma) = int (dw/2pi) |G_FFI(w)|^2 e^{-sigma^2 w^2}."""
    def integrand(w):
        G = (1.0 / (1.0 + 1j * w * tau_m)) * (
            1.0 / (1.0 + 1j * w * tau_E) - gamma * np.exp(-1j * w * d_FFI) / (1.0 + 1j * w * tau_I)
        )
        return (abs(G) ** 2) * np.exp(-sigma**2 * w**2)
    val, _ = quad(integrand, 0.0, 5000.0, limit=300)
    return float(val / np.pi)


def E_delta_ffi(delta_t, sigma, tau_m, tau_E, tau_I, gamma, d_FFI):
    """Two-site simultaneous vs sequential energy difference under FFI filter and jitter sigma."""
    def integrand(w):
        G = (1.0 / (1.0 + 1j * w * tau_m)) * (
            1.0 / (1.0 + 1j * w * tau_E) - gamma * np.exp(-1j * w * d_FFI) / (1.0 + 1j * w * tau_I)
        )
        return (abs(G) ** 2) * np.exp(-sigma**2 * w**2) * 2.0 * (1.0 - np.cos(w * delta_t))
    val, _ = quad(integrand, 0.0, 5000.0, limit=300)
    return float(val / np.pi)


# =============================================================================
# Main Verification Suite
# =============================================================================

def main():
    t0 = time.perf_counter()
    rng = np.random.default_rng(20260414)

    print("=" * 78)
    print("PC-000804 VERIFICATION SUITE (REVISION ROUND 2 / HARDENED FOR ISSUE #11887)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SECTION 1: Theorem 1 — Observational DPI, Necessary-and-Sufficient
    #            Violation Criterion, Reviewer Counterexample & 0.5 H(S) Sharpness
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] Theorem 1: Stochastic DPI, Violation Criterion & 0.5 H(S) Bound")

    # 1A. Lemma 1.1: Stochastic DPI for Pica I_II
    max_dpi_viol = -1e9
    for _ in range(20):
        p_SR1C = rng.dirichlet(np.ones(2 * 3 * 2)).reshape(2, 3, 2)
        K = rng.dirichlet(np.ones(3), size=3)
        p_SR2C = np.einsum("src,rk->skc", p_SR1C, K)
        ii1, _, _ = II_pica(p_SR1C)
        ii2, _, _ = II_pica(p_SR2C)
        max_dpi_viol = max(max_dpi_viol, ii2 - ii1)
    print(f"  1A. Lemma 1.1 (Stochastic DPI over 20 random kernels): max(I_II(R2)-I_II(R1)) = {max_dpi_viol:.3e}")
    assert max_dpi_viol <= 1e-7, f"Stochastic DPI failed: {max_dpi_viol}"

    # 1B. Theorem 1(2): Markov bottleneck restoration (both I(S;Th|N)=0 and general I(S;Th|N)>0)
    max_markov_diff = 0.0
    for _ in range(15):
        pS = rng.dirichlet([1.0, 1.0])
        pN_S = rng.dirichlet([0.8, 0.8], size=2)
        pTh_N = rng.dirichlet([0.8, 0.8], size=2)
        pC_NTh = rng.dirichlet([0.6, 0.6], size=(2, 2))
        P = pS[:, None, None, None] * pN_S[:, :, None, None] * pTh_N[None, :, :, None] * pC_NTh[None, :, :, :]
        ii_N, _, _ = II_pica(P.sum(axis=2))
        ii_R, _, _ = II_pica(P.reshape(2, 4, 2))
        I_SC = mi_2d(P.sum(axis=(1, 2)))
        max_markov_diff = max(max_markov_diff, abs(ii_N - I_SC), abs(ii_R - I_SC))
    # General Markov bottleneck S -> R -> C with arbitrary I(S;Th|N) > 0 and stochastic coarsening K:
    # verify I_II(R) - I_II(R_tilde) <= I(S;R) - I(S;R_tilde) (proving tau_II^obs(eps) >= tau_enc(eps))
    rng_1b = np.random.default_rng(20260415)
    max_gen_markov_viol = -1e9
    for _ in range(20):
        pS_m = rng_1b.dirichlet([1.0, 1.0])
        pR_Sm = rng_1b.dirichlet([0.6, 0.6, 0.6, 0.6], size=2)
        pC_Rm = rng_1b.dirichlet([0.6, 0.6], size=4)
        P_SR1C = pS_m[:, None, None] * pR_Sm[:, :, None] * pC_Rm[None, :, :]
        K_m = rng_1b.dirichlet([0.8, 0.8, 0.8], size=4)
        P_SR2C = np.einsum("src,rk->skc", P_SR1C, K_m)
        ii1_m, _, _ = II_pica(P_SR1C)
        ii2_m, _, _ = II_pica(P_SR2C)
        dI_ii = ii1_m - ii2_m
        dI_enc = mi_2d(P_SR1C.sum(axis=2)) - mi_2d(P_SR2C.sum(axis=2))
        max_gen_markov_viol = max(max_gen_markov_viol, dI_ii - dI_enc)
    print(
        f"  1B. Markov bottleneck S->R->C: I(S;Th|N)=0 max|I_II-I(S;C)| = {max_markov_diff:.3e}; "
        f"general (20 models) max(dI_II - dI_enc) = {max_gen_markov_viol:.3e}"
    )
    assert max_markov_diff < 1e-6 and max_gen_markov_viol <= 1e-7

    # 1C. Theorem 1(3): Exact iff gap formula & universal 0.5 H(S) bound with arbitrary bypass
    max_siS_diff = 0.0
    max_exact_gap_err = 0.0
    max_asym_viol = -1e9
    max_halfH_viol = -1e9
    for _ in range(25):
        nS, nN, nTh, nC = 2, 3, 2, 2
        pS = rng.dirichlet(np.ones(nS))
        pN_S = rng.dirichlet(np.ones(nN) * 0.5, size=nS)
        pTh_N = rng.dirichlet(np.ones(nTh) * 0.5, size=nN)
        pC_SNTh = rng.dirichlet(np.ones(nC) * 0.3, size=(nS, nN, nTh))
        P = pS[:, None, None, None] * pN_S[:, :, None, None] * pTh_N[None, :, :, None] * pC_SNTh
        ii_N, siC_N, siS_N = II_pica(P.sum(axis=2))
        ii_R, siC_R, siS_R = II_pica(P.reshape(nS, nN * nTh, nC))
        H_S = entropy_1d(pS)
        gap = ii_R - ii_N
        exact_rhs = max(0.0, min(siC_R, siS_N) - siC_N)
        max_siS_diff = max(max_siS_diff, abs(siS_R - siS_N))
        max_exact_gap_err = max(max_exact_gap_err, abs(gap - exact_rhs))
        max_asym_viol = max(max_asym_viol, gap - max(0.0, siS_N - siC_N))
        max_halfH_viol = max(max_halfH_viol, gap - 0.5 * H_S)
    print(f"  1C. Sufficiency invariance max|SI(S:{{R;C}}) - SI(S:{{N;C}})| = {max_siS_diff:.3e}")
    print(f"      Exact gap identity max|gap - [min(SI_C(R),SI_S(N))-SI_C(N)]_+| = {max_exact_gap_err:.3e}")
    print(f"      Universal bypass bound max(gap - [SI_S-SI_C]_+) = {max_asym_viol:.3e}, max(gap - 0.5 H(S)) = {max_halfH_viol:.3e}")
    assert max_siS_diff < 1e-4 and max_exact_gap_err < 1e-4
    assert max_asym_viol < 1e-4 and max_halfH_viol <= 1e-7

    # 1D. Closed-form M-ary Erasure-Gating Counterexample (N in {1..M+1}, all N >= 1!)
    print("  1D. M-ary Erasure-Gating Counterexample (N in {1..M+1} >= 1, I(S;Th|N)=0, I(N;C)=0 -> I_II(N)=0):")
    for M in [2, 3, 4]:
        # Array index n_idx in {0..M} represents spike count N = n_idx + 1 in {1..M+1} (erasure E = M+1)
        P = np.zeros((M, M + 1, M, M))
        for s in range(M):
            for th in range(M):
                P[s, s, th, th] += (1.0 / M) * 0.5 * (1.0 / M)
                P[s, M, th, s] += (1.0 / M) * 0.5 * (1.0 / M)
        p_SNC = P.sum(axis=2)
        p_SRC = P.reshape(M, (M + 1) * M, M)
        I_SN = mi_2d(p_SNC.sum(axis=2))
        I_SR = mi_2d(p_SRC.sum(axis=2))
        I_NC = mi_2d(p_SNC.sum(axis=0))
        I_SC = mi_2d(p_SNC.sum(axis=1))
        ii_N, _, _ = II_pica(p_SNC)
        ii_R, _, _ = II_pica(p_SRC)
        exact = ((M + 1) / (2.0 * M)) * np.log2(M + 1) - 1.0
        print(
            f"      M={M}: H(S)={np.log2(M):.4f}, I(S;N)=I(S;R)={I_SN:.4f}, I(N;C)={I_NC:.2e}, "
            f"I_II(N)={ii_N:.2e}, I_II(R)={ii_R:.6f} (exact {exact:.6f}, err={abs(ii_R-exact):.2e})"
        )
        assert abs(I_SN - I_SR) < 1e-12 and abs(I_NC) < 1e-12
        assert abs(ii_N) < 1e-8 and abs(ii_R - exact) < 1e-5 and abs(I_SC - exact) < 1e-12

    for M in [8, 16, 64, 1024, 1048576]:
        H_S = np.log2(M)
        exact = ((M + 1) / (2.0 * M)) * np.log2(M + 1) - 1.0
        print(f"      M={M:7d}: H(S)={H_S:7.4f}, I_II(R)={exact:8.5f}, I_II(R)/H(S)={exact/H_S:.6f}")

    # 1E. Pure binary (2x2x2x2, e=1/4, p0=2/3, spike counts N in {1, 2}) bypass counterexample
    e = 0.25
    p0 = 0.5 / (1.0 - e)
    pS = np.array([0.5, 0.5])
    pN_S = np.array([[1.0 - e, e], [e, 1.0 - e]])  # N_idx=0 -> N=1 spike, N_idx=1 -> N=2 spikes
    pTh = np.array([p0, 1.0 - p0])
    pC_bin = np.zeros((2, 2, 2, 2))
    for s in range(2):
        for n in range(2):
            pC_bin[s, n, 0, s] = 1.0
            pC_bin[s, n, 1, 1 - n] = 1.0
    P_bin = pS[:, None, None, None] * pN_S[:, :, None, None] * pTh[None, None, :, None] * pC_bin
    ii_N_bin, _, _ = II_pica(P_bin.sum(axis=2))
    ii_R_bin, _, _ = II_pica(P_bin.reshape(2, 4, 2))
    exact_bin = 1.0 - h2(0.25)
    print(
        f"  1E. Pure binary (2x2x2x2, N in {{1,2}}, e=1/4, p0=2/3): I(S;N)=I(S;R)=I(S;C)={exact_bin:.6f}, "
        f"I_II(N)={ii_N_bin:.2e}, I_II(R)={ii_R_bin:.6f}"
    )
    assert abs(ii_N_bin) < 1e-8 and abs(ii_R_bin - exact_bin) < 1e-5

    # 1F. Round-1 Point-1 counterexample: bypass exists (S _|_! C | R), yet I_II(R) = I_II(N) = 0
    P_rev1 = np.zeros((2, 1, 1, 2))  # S ~ Bern(1/2), N=0 const (Theta=empty), C=S
    P_rev1[0, 0, 0, 0] = 0.5
    P_rev1[1, 0, 0, 1] = 0.5
    I_SC_given_R_rev1 = cmi_3d(P_rev1.reshape(2, 1, 2).transpose(0, 2, 1))
    ii_N_rev1, _, _ = II_pica(P_rev1.sum(axis=2))
    ii_R_rev1, _, _ = II_pica(P_rev1.reshape(2, 1, 2))
    print(
        f"  1F. Point-1 bypass counterexample (S~Bern(1/2), N=0, Th=empty, C=S): "
        f"I(S;C|R)={I_SC_given_R_rev1:.6f} > 0, yet I_II(N)={ii_N_rev1:.2e}, I_II(R)={ii_R_rev1:.2e}"
    )
    assert abs(I_SC_given_R_rev1 - 1.0) < 1e-12 and abs(ii_N_rev1) < 1e-12 and abs(ii_R_rev1) < 1e-12

    # 1G. Bypass with I(S;N) > 0, I(S;C|R) > 0, and I(C;Th|N) = 0 => I_II(R) = I_II(N)
    max_cth_zero_gap = 0.0
    bypass_cmis = []
    for _ in range(20):
        pS_g = rng.dirichlet([1.0, 1.0])
        pN_Sg = rng.dirichlet([0.6, 0.6], size=2)
        pTh_Ng = rng.dirichlet([0.6, 0.6], size=2)
        pC_SNg = rng.dirichlet([0.4, 0.4], size=(2, 2))
        P_g = pS_g[:, None, None, None] * pN_Sg[:, :, None, None] * pTh_Ng[None, :, :, None] * pC_SNg[:, :, None, :]
        ii_Ng, _, _ = II_pica(P_g.sum(axis=2))
        ii_Rg, _, _ = II_pica(P_g.reshape(2, 4, 2))
        bypass_cmis.append(cmi_3d(P_g.reshape(2, 4, 2).transpose(0, 2, 1)))
        max_cth_zero_gap = max(max_cth_zero_gap, abs(ii_Rg - ii_Ng))
    print(
        f"  1G. Non-trivial bypass with I(S;Th|N)=I(C;Th|N)=0 (20 random models, mean I(S;C|R)={np.mean(bypass_cmis):.4f}, "
        f"max={np.max(bypass_cmis):.4f}): max|I_II(R)-I_II(N)| = {max_cth_zero_gap:.3e}"
    )
    assert np.max(bypass_cmis) > 0.2 and max_cth_zero_gap < 1e-4

    # -------------------------------------------------------------------------
    # SECTION 2: Theorem 2 — Repaired N >= 1 Causal Non-Monotonicity (Prop. 2.1),
    #            4-Mechanism Table (Thm. 2.3), Continuity Bounds & Repaired
    #            N in {1, 2} Square-Root Leverage (Thm. 2.2(3))
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] Theorem 2: Repaired N >= 1 Counterexamples, 4-Mechanism Table & Sqrt Leverage")

    # 2A. Repaired Proposition 2.1: K=2 neurons, N=(1,1) (N_tot=2) on S=0, N=(2,1) (N_tot=3) on S=1.
    #     Every neuron fires >= 1 spike on every trial!
    #     On S=0: synchronous pair t_{1,1} = t_{2,1} = t_0; readout C = 1[N_tot >= 3] OR 1[exists(k,l): |t_{1,k}-t_{2,l}| <= r].
    #     Under unwrapped Gaussian jitter on R: p(sigma) = erf(r / (2 sigma)), I_jit(sigma) = H_2((1+p)/2) - 0.5 H_2(p).
    r_sync = 0.002  # 2 ms coincidence window
    n_mc_2a = 100000
    S_2a = rng.integers(0, 2, size=n_mc_2a)
    N_tot_2a = S_2a + 2  # 2 when S=0, 3 when S=1 -> strictly >= 2 everywhere
    assert int(np.min(N_tot_2a)) == 2
    print("  2A. Repaired Prop. 2.1 (K=2, N=(1,1) on S=0, N=(2,1) on S=1 => N_tot in {2,3}, r=2ms):")
    prev_I_2a = -1.0
    for sig_ms in [0.0, 1.0, 2.0, 5.0, 20.0, 100.0]:
        sig = sig_ms * 1e-3
        p_th = 1.0 if sig == 0.0 else float(erf(r_sync / (2.0 * sig)))
        I_th = h2(0.5 * (1.0 + p_th)) - 0.5 * h2(p_th)
        eps1 = sig * rng.standard_normal(n_mc_2a)
        eps2 = sig * rng.standard_normal(n_mc_2a)
        C_2a = np.where(N_tot_2a >= 3, 1, (np.abs(eps1 - eps2) <= r_sync).astype(int))
        P_2a = np.zeros((2, 2))
        np.add.at(P_2a, (S_2a, C_2a), 1.0)
        P_2a /= n_mc_2a
        I_mc = mi_2d(P_2a)
        assert I_th > prev_I_2a
        prev_I_2a = I_th
        assert abs(I_mc - I_th) < 0.006
        print(f"      sigma={sig_ms:5.1f} ms: p(sig)={p_th:.5f} | exact I_jit={I_th:.6f} bit | MC={I_mc:.6f} bit")
    # Also check exact derivative dI_jit/dp = 0.5 log2(p/(1+p)) < 0 and limit sigma -> inf (I_jit -> 1 bit)
    for p_chk in [0.1, 0.4, 0.8]:
        dp = 1e-6
        dI_num = ((h2(0.5 * (1.0 + p_chk + dp)) - 0.5 * h2(p_chk + dp)) - (h2(0.5 * (1.0 + p_chk - dp)) - 0.5 * h2(p_chk - dp))) / (2.0 * dp)
        dI_ex = 0.5 * np.log2(p_chk / (1.0 + p_chk))
        assert dI_ex < 0.0 and abs(dI_num - dI_ex) < 1e-7
    # Periodic window T = 100 ms, r = 2 ms: p(sigma) = q_r(sqrt(2)*sigma) -> 2r/T = 0.04
    p_per_inf = 2.0 * r_sync / 0.100
    I_per_inf = h2(0.5 * (1.0 + p_per_inf)) - 0.5 * h2(p_per_inf)
    I_per_mid = h2(0.5 * (1.0 + q_periodic_gauss(r_sync, np.sqrt(2.0) * 0.010, 0.100))) - 0.5 * h2(q_periodic_gauss(r_sync, np.sqrt(2.0) * 0.010, 0.100))
    print(f"      Limit sigma->inf on R: I_jit(0)=0.000000 -> I_jit(inf)=1.000000 bit (Delta I_jit = -1.000000)")
    print(f"      Periodic T=100ms, r=2ms: I_jit(0)=0 -> I_jit(10ms)={I_per_mid:.6f} -> I_jit(inf)={I_per_inf:.6f} bit")
    assert 0.0 < I_per_mid < I_per_inf < 1.0

    # 2B. Complete 4-Mechanism Discriminating Signature Table (all with N >= 1 a.s., programmatic interventions!)
    print("  2B. Complete 4-Mechanism Signature Table (bits; all mechanisms have N >= 1 on every trial):")
    print("      Mech | I(S;N)  I(S;Th) I(S;Th|N) | I_II(N) I_II(R) | dI_jit  dI_swap  I_vs   | Signature")

    def eval_mech(name, P_snthuc, pC_nthu, K_inf, n0_idx=0):
        """
        P_snthuc: shape (2, 2, 2, 2, 2) over (S, N_idx, Th, U, C), where N_idx in {0,1} denotes counts >= 1.
        pC_nthu:  shape (2, 2, 2, 2) = P(C | N_idx, Th, U).
        K_inf:    shape (2, 2, 2) = K_inf(Th_tilde | N_idx, Th).
        """
        P_snthc = P_snthuc.sum(axis=3)
        P_snc = P_snthc.sum(axis=2)
        P_src = P_snthc.reshape(2, 4, 2)
        I_SN = mi_2d(P_snthc.sum(axis=(2, 3)))
        I_STh = mi_2d(P_snthc.sum(axis=(1, 3)))
        I_STh_N = cmi_3d(P_snthc.sum(axis=3).transpose(0, 2, 1))
        ii_N, _, _ = II_pica(P_snc)
        ii_R, _, _ = II_pica(P_src)
        I_nat = mi_2d(P_snthc.sum(axis=(1, 2)))
        # Causal jitter: do(Th <- K_inf(. | N, Th))
        P_snthu = P_snthuc.sum(axis=4)
        P_jit_sc = np.einsum("sntu,ntk,nkuc->sc", P_snthu, K_inf, pC_nthu)
        dI_jit = I_nat - mi_2d(P_jit_sc)
        if abs(dI_jit) < 1e-12:
            dI_jit = 0.0
        # On-manifold swap: do(Th <- P(Th | N))
        pNTh = P_snthu.sum(axis=(0, 3))
        pTh_N = np.divide(pNTh, pNTh.sum(axis=1, keepdims=True), out=np.zeros_like(pNTh), where=pNTh.sum(axis=1, keepdims=True) > 1e-15)
        P_snu = P_snthu.sum(axis=2)
        P_swap_sc = np.einsum("snu,nk,nkuc->sc", P_snu, pTh_N, pC_nthu)
        dI_swap = I_nat - mi_2d(P_swap_sc)
        if abs(dI_swap) < 1e-12:
            dI_swap = 0.0
        # Fixed-count natural-timing replay I_vs with sensory bypass U decoupled (U ~ P(U))
        pS_m = P_snthu.sum(axis=(1, 2, 3))
        pU_m = P_snthu.sum(axis=(0, 1, 2))
        pSTh_n0 = P_snthu[:, n0_idx, :, :].sum(axis=2)
        # If S has zero mass at N=n0 (e.g. deterministic N=S+1), replay P(Th | S) instead at fixed N=n0
        pTh_S_replay = np.zeros((2, 2))
        for s in range(2):
            if pSTh_n0[s].sum() > 1e-15:
                pTh_S_replay[s] = pSTh_n0[s] / pSTh_n0[s].sum()
            else:
                pTh_S = P_snthu[s].sum(axis=(0, 2))
                pTh_S_replay[s] = pTh_S / pTh_S.sum()
        P_vs_sc = np.einsum("s,sk,u,kuc->sc", pS_m, pTh_S_replay, pU_m, pC_nthu[n0_idx])
        I_vs = mi_2d(P_vs_sc)
        if abs(I_vs) < 1e-12:
            I_vs = 0.0
        sig = tuple("+" if x > 1e-6 else "0" for x in (dI_jit, dI_swap, I_vs))
        print(
            f"      {name:4s} | {I_SN:6.4f}  {I_STh:6.4f}  {I_STh_N:9.4f} | {ii_N:7.4f} {ii_R:7.4f} | "
            f"{dI_jit:6.4f}   {dI_swap:6.4f}  {I_vs:6.4f} | ({sig[0]}, {sig[1]}, {sig[2]})"
        )
        return ii_N, ii_R, dI_jit, dI_swap, I_vs, sig

    # Jitter kernels for N >= 1:
    # Unif resampling of early/late timing (M0, M1, M2): K_unif(tilde_th | n, th) = 1/2
    K_unif = np.full((2, 2, 2), 0.5)
    # Desynchronizing jitter on R (M3, N_tot in {2,3}): synchrony collapses to tilde_th = 0 a.s.
    K_desync = np.zeros((2, 2, 2))
    K_desync[:, :, 0] = 1.0

    # M0: Confounded rate / bypass: N in {1,2} noisy copy of S (eN=0.30), U noisy copy of S (eZ=0.05), Th=U, C=U
    eZ, eN = 0.05, 0.30
    P0 = np.zeros((2, 2, 2, 2, 2))
    pC0 = np.zeros((2, 2, 2, 2))
    for n in range(2):
        for th in range(2):
            for u in range(2):
                pC0[n, th, u, u] = 1.0
    for s in range(2):
        for n in range(2):
            p_ns = (1.0 - eN) if n == s else eN
            for u in range(2):
                p_us = (1.0 - eZ) if u == s else eZ
                P0[s, n, u, u, u] = 0.5 * p_ns * p_us
    ii0_N, ii0_R, dj0, ds0, iv0, sig0 = eval_mech("M0", P0, pC0, K_unif)
    assert ii0_R > ii0_N + 0.5 and sig0 == ("0", "0", "0")

    # M1: Unique instructive timing: N in {1,2} uniform indep of S, Th = S, C = Th (no bypass: U=0 const)
    P1 = np.zeros((2, 2, 2, 2, 2))
    pC1 = np.zeros((2, 2, 2, 2))
    for n in range(2):
        for th in range(2):
            for u in range(2):
                pC1[n, th, u, th] = 1.0
    for s in range(2):
        for n in range(2):
            P1[s, n, s, 0, s] = 0.25
    ii1_N, ii1_R, dj1, ds1, iv1, sig1 = eval_mech("M1", P1, pC1, K_unif)
    assert abs(ii1_N) < 1e-8 and abs(ii1_R - 1.0) < 1e-6 and sig1 == ("+", "+", "+")

    # M2: Redundant timing readout: N = S+1 in {1,2}, Th = S (early/late first spike), C = Th (no bypass)
    P2 = np.zeros((2, 2, 2, 2, 2))
    pC2 = np.zeros((2, 2, 2, 2))
    for n in range(2):
        for th in range(2):
            for u in range(2):
                pC2[n, th, u, th] = 1.0
    for s in range(2):
        P2[s, s, s, 0, s] = 0.5
    ii2_N, ii2_R, dj2, ds2, iv2, sig2 = eval_mech("M2", P2, pC2, K_unif)
    assert abs(ii2_N - 1.0) < 1e-6 and abs(ii2_R - 1.0) < 1e-6 and sig2 == ("+", "0", "+")

    # M3: Permissive carrier synchrony: K=2 neurons, N=(1,1) on S=0 and N=(2,1) on S=1 (N_tot=S+2 in {2,3}),
    #     natural synchrony Th=1 a.s., C = (N_tot - 2) * Th (so C = S if synchronous, C = 0 if desynchronized)
    P3 = np.zeros((2, 2, 2, 2, 2))
    pC3 = np.zeros((2, 2, 2, 2))
    for n in range(2):
        for th in range(2):
            for u in range(2):
                pC3[n, th, u, n * th] = 1.0
    for s in range(2):
        P3[s, s, 1, 0, s] = 0.5
    ii3_N, ii3_R, dj3, ds3, iv3, sig3 = eval_mech("M3", P3, pC3, K_desync)
    assert abs(ii3_N - 1.0) < 1e-6 and abs(ii3_R - 1.0) < 1e-6 and sig3 == ("+", "0", "0")

    # 2C. Repaired Theorem 2.2(3): Exact KL-Pinsker-Continuity bound & Sharp Square-Root Leverage
    #     Shifted spike counts N in {1, 2} (strictly N >= 1 on EVERY trial!), concrete spike-time
    #     realization Theta = 1[t_1 >= T/2] on [0, T), C = 1[N = 2 OR Theta = 1].
    c_asymp = (np.log2(3.0) * np.sqrt(np.log(2.0))) / (2.0 * np.sqrt(3.0))
    print(f"  2C. Repaired Thm. 2.2(3) Square-Root Leverage (N in {{1,2}} >= 1, Theta=1[t_1>=T/2]; lim = {c_asymp:.6f}):")
    N_counts_2c = np.array([1, 2])  # Every positive-probability trial has N >= 1!
    assert np.all(N_counts_2c >= 1)
    for delta in [1e-1, 1e-2, 1e-3, 1e-4]:
        # Axis 1: n_idx=0 -> N=1 spike, n_idx=1 -> N=2 spikes
        Pz = np.zeros((2, 2, 2, 2))
        Pz[0, 0, 0, 0] = 0.5 * (0.5 + delta)   # S=0, N=1, t_1 in [0, T/2), C=0
        Pz[0, 0, 1, 1] = 0.5 * (0.5 - delta)   # S=0, N=1, t_1 in [T/2, T), C=1
        Pz[1, 0, 0, 0] = 0.25 * (0.5 - delta)  # S=1, N=1, t_1 in [0, T/2), C=0
        Pz[1, 0, 1, 1] = 0.25 * (0.5 + delta)  # S=1, N=1, t_1 in [T/2, T), C=1
        Pz[1, 1, 0, 1] = 0.25 * 0.5            # S=1, N=2, uniform spikes, C=1
        Pz[1, 1, 1, 1] = 0.25 * 0.5            # S=1, N=2, uniform spikes, C=1
        assert abs(Pz.sum() - 1.0) < 1e-15
        pSR = Pz.sum(axis=(2, 3))
        pRTh = Pz.sum(axis=(0, 3))
        pTh_R = pRTh / pRTh.sum(axis=1, keepdims=True)
        pC_RTh = np.zeros((2, 2, 2))
        pC_RTh[0, 0, 0] = 1.0
        pC_RTh[0, 1, 1] = 1.0
        pC_RTh[1, 0, 1] = 1.0
        pC_RTh[1, 1, 1] = 1.0
        Qz = pSR[:, :, None, None] * pTh_R[None, :, :, None] * pC_RTh[None, :, :, :]
        dI_enc = cmi_3d(Pz.sum(axis=3).transpose(0, 2, 1))
        dI_swap = mi_2d(Pz.sum(axis=(1, 2))) - mi_2d(Qz.sum(axis=(1, 2)))
        kl_sc = kl_div(Pz.sum(axis=(1, 2)), Qz.sum(axis=(1, 2)))
        tv_sc = tv_dist(Pz.sum(axis=(1, 2)), Qz.sum(axis=(1, 2)))
        pinsker_tv = np.sqrt(0.5 * np.log(2.0) * dI_enc)
        cont_bound = h2(min(pinsker_tv, 0.5))
        assert kl_sc <= dI_enc + 1e-12 and tv_sc <= pinsker_tv + 1e-12 and abs(dI_swap) <= cont_bound + 1e-12
        print(
            f"      delta={delta:6.4f}: dI_enc={dI_enc:.4e}, dI_swap={dI_swap:.4e}, "
            f"ratio={dI_swap/dI_enc:7.1f}x, dI_swap/sqrt(dI_enc)={dI_swap/np.sqrt(dI_enc):.6f}, "
            f"Pinsker-bound={cont_bound:.4e}"
        )
    assert abs((dI_swap / np.sqrt(dI_enc)) - c_asymp) < 2e-4

    # 2D. Alhejji-Smith (2020) tight conditional-entropy continuity bound over 6000 pairs
    max_as_viol = -1e9
    for nS in [2, 3, 4]:
        for _ in range(2000):
            pS_r = rng.dirichlet(np.ones(nS) * 0.5)
            P_r = pS_r[:, None] * rng.dirichlet(np.ones(nS) * 0.3, size=nS)
            Q_r = pS_r[:, None] * rng.dirichlet(np.ones(nS) * 0.3, size=nS)
            d_tv = tv_dist(P_r, Q_r)
            diff = abs(mi_2d(P_r) - mi_2d(Q_r))
            b_as = d_tv * np.log2(nS - 1) + h2(d_tv) if d_tv <= 1.0 - 1.0 / nS else np.log2(nS)
            max_as_viol = max(max_as_viol, diff - b_as)
    print(f"  2D. Tight conditional-entropy continuity bound over 6000 pairs: max viol = {max_as_viol:.3e}")
    assert max_as_viol <= 1e-12

    # -------------------------------------------------------------------------
    # SECTION 3: Theorem 3 — Exact Continuous-Time Non-Identifiability
    #            (on both R and periodic T_T) & Discrete Survival-Overlap Bound
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] Theorem 3: Exact Continuous-Time Non-Identifiability & Survival Bound")

    p_match_at_tau = float(erf(1.0 / np.sqrt(2.0)))
    p_loss_half_tau = float(erfc(np.sqrt(2.0)))
    T_win = 0.100
    tau_demo = 0.010
    q_inf_circle = q_periodic_gauss(tau_demo, 10.0, T_win)
    print(
        f"  3A. Uncalibrated Gaussian diagnostics: P(|eps|<=tau* at sig=tau*)={p_match_at_tau:.6f}, "
        f"early loss P(|eps|>tau* at sig=0.5*tau*)={p_loss_half_tau:.6f}, "
        f"finite-window asymptote (T=100ms, r=10ms)={q_inf_circle:.6f} (exact 2r/T={2*tau_demo/T_win:.6f})"
    )
    assert abs(p_match_at_tau - 0.68268949) < 1e-6
    assert abs(q_inf_circle - 2.0 * tau_demo / T_win) < 1e-12

    P_sc_obs = np.array([
        [0.24, 0.06, 0.02],
        [0.05, 0.25, 0.08],
        [0.03, 0.04, 0.23],
    ])
    P_sc_obs /= P_sc_obs.sum()
    I_obs_3 = mi_2d(P_sc_obs)
    pS_3o = P_sc_obs.sum(axis=1, keepdims=True)
    pC_3o = P_sc_obs.sum(axis=0, keepdims=True)
    Delta_sc = P_sc_obs - pS_3o * pC_3o

    max_f2_err = 0.0
    for q_val in [0.1, 0.3, 0.6, 0.9]:
        Pq = q_val * P_sc_obs + (1.0 - q_val) * (pS_3o * pC_3o)
        f2_anal = float(np.sum((Delta_sc**2) / Pq) / np.log(2.0))
        dq = 1e-4
        f2_num = (mix_mi(P_sc_obs, q_val + dq) - 2.0 * mix_mi(P_sc_obs, q_val) + mix_mi(P_sc_obs, q_val - dq)) / (dq**2)
        assert f2_anal > 0.0
        max_f2_err = max(max_f2_err, abs(f2_anal - f2_num) / f2_anal)
    print(f"  3B. Mixture MI f(q) (I_obs={I_obs_3:.6f} bits): f''(q)>0 exact vs FD max rel err = {max_f2_err:.2e}")
    assert max_f2_err < 1e-6

    print("  3C. Exact calibrated M_timing on R (unordered multi-spike N_tot in {1..4} dependent on S):")
    n_mc_3 = 80000
    S_mc = rng.choice(3, size=n_mc_3, p=P_sc_obs.sum(axis=1))
    N_mc = S_mc + 1 + rng.integers(0, 2, size=n_mc_3)
    P_C_given_S = P_sc_obs / P_sc_obs.sum(axis=1, keepdims=True)
    C_nat_mc = np.empty(n_mc_3, dtype=int)
    for s in range(3):
        idx = np.where(S_mc == s)[0]
        C_nat_mc[idx] = rng.choice(3, size=idx.size, p=P_C_given_S[s])
    C_marg_mc = rng.choice(3, size=n_mc_3, p=P_sc_obs.sum(axis=0))
    for trial_check in range(5):
        m = int(N_mc[trial_check])
        t_orig = rng.uniform(0.0, T_win, size=m)
        eps_k = rng.normal(0.0, 0.01, size=m)
        t_jit_sorted = np.sort(t_orig + eps_k)
        assert abs((np.sum(t_jit_sorted) - np.sum(t_orig)) - np.sum(eps_k)) < 1e-14

    Z_unit = np.array([np.sum(rng.standard_normal(m)) / np.sqrt(m) for m in N_mc])
    for tau_ms, eps_frac in [(2.0, 0.25), (10.0, 0.50), (50.0, 0.75)]:
        tau_s = tau_ms * 1e-3
        eps_val = eps_frac * I_obs_3
        q_eps = float(brentq(lambda q: mix_mi(P_sc_obs, q) - (I_obs_3 - eps_val), 1e-12, 1.0 - 1e-12))
        r_star = float(np.sqrt(2.0) * tau_s * erfinv(q_eps))
        tau_anal = float(brentq(lambda sig: mix_mi(P_sc_obs, float(erf(r_star / (np.sqrt(2.0) * sig)))) - (I_obs_3 - eps_val), 1e-6, 1.0))
        sig_grid = np.geomspace(0.35 * tau_s, 10.0 * tau_s, 25)
        I_grid = [mix_mi(P_sc_obs, float(erf(r_star / (np.sqrt(2.0) * s)))) for s in sig_grid]
        assert all(I_grid[i] > I_grid[i + 1] for i in range(len(I_grid) - 1))
        acc = np.abs(tau_s * Z_unit) <= r_star
        C_jit = np.where(acc, C_nat_mc, C_marg_mc)
        P_emp = np.zeros((3, 3))
        np.add.at(P_emp, (S_mc, C_jit), 1.0)
        P_emp /= n_mc_3
        I_emp = mi_2d(P_emp)
        I_target = I_obs_3 - eps_val
        print(
            f"      tau*={tau_ms:4.1f}ms, eps={eps_frac:.2f}*I_obs: q_eps={q_eps:.5f}, r*={r_star*1e3:6.3f}ms | "
            f"tau_causal={tau_anal*1e3:6.3f}ms (err={abs(tau_anal-tau_s):.2e}) | "
            f"MC I_jit(tau*)={I_emp:.5f} vs target {I_target:.5f}"
        )
        assert abs(tau_anal - tau_s) < 1e-12
        assert abs(I_emp - I_target) < 0.01

    max_heat_err = 0.0
    for r_ms in [5.0, 15.0, 35.0]:
        for sig_ms in [10.0, 30.0, 80.0]:
            r_v, s_v = r_ms * 1e-3, sig_ms * 1e-3
            ds2 = 1e-5 * (s_v**2)
            dq_ds2_num = (q_periodic_gauss(r_v, np.sqrt(s_v**2 + ds2), T_win) - q_periodic_gauss(r_v, np.sqrt(s_v**2 - ds2), T_win)) / (2.0 * ds2)
            dp_dx_exact = p_periodic_gauss_deriv(r_v, s_v, T_win)
            assert dp_dx_exact < 0.0
            rel = abs(dq_ds2_num - dp_dx_exact) / max(1e-15, abs(dp_dx_exact))
            max_heat_err = max(max_heat_err, rel)
    print(f"  3D. Periodic T_T heat-equation identity d(q_r)/d(sig^2) = dp/dx(r) < 0: max rel err = {max_heat_err:.2e}")
    assert max_heat_err < 1e-6

    print(f"  3E. Exact calibrated M_timing on finite periodic circle T_T (T={T_win*1e3:.0f} ms):")
    for tau_ms, eps_frac in [(5.0, 0.25), (20.0, 0.50), (45.0, 0.75), (80.0, 0.75)]:
        tau_s = tau_ms * 1e-3
        eps_val = eps_frac * I_obs_3
        q_eps = float(brentq(lambda q: mix_mi(P_sc_obs, q) - (I_obs_3 - eps_val), 1e-12, 1.0 - 1e-12, xtol=1e-14))
        r_star = float(brentq(lambda r: q_periodic_gauss(r, tau_s, T_win) - q_eps, 1e-12, 0.5 * T_win - 1e-12, xtol=1e-14))
        tau_anal = float(brentq(lambda sig: mix_mi(P_sc_obs, q_periodic_gauss(r_star, sig, T_win)) - (I_obs_3 - eps_val), 1e-6, 10.0, xtol=1e-14))
        q_inf = 2.0 * r_star / T_win
        I_inf = mix_mi(P_sc_obs, q_inf)
        sig_grid = np.geomspace(0.35 * tau_s, min(5.0 * tau_s, 1.05 * T_win), 25)
        I_grid = [mix_mi(P_sc_obs, q_periodic_gauss(r_star, s, T_win)) for s in sig_grid]
        assert all(I_grid[i] > I_grid[i + 1] for i in range(len(I_grid) - 1))
        assert 0.0 < I_inf < I_obs_3 - eps_val
        assert abs(tau_anal - tau_s) < 1e-9
        print(
            f"      tau*={tau_ms:4.1f}ms, eps={eps_frac:.2f}*I_obs: r*={r_star*1e3:6.3f}ms | "
            f"tau_causal={tau_anal*1e3:6.3f}ms (err={abs(tau_anal-tau_s):.2e}) | "
            f"finite-win I_jit(inf)={I_inf:.6f} (q_inf=2r*/T={q_inf:.6f} < q_eps={q_eps:.6f})"
        )

    max_zerospike_viol = -1e9
    for _ in range(200):
        pS_z = rng.dirichlet([1.0, 1.0])
        pN_Sz = rng.dirichlet([0.5, 0.5], size=2)
        pTh_SNz = np.zeros((2, 2, 2))
        pTh_SNz[:, 0, 0] = 1.0
        pTh_SNz[:, 1, :] = rng.dirichlet([0.7, 0.7], size=2)
        pC_SNThz = rng.dirichlet([0.5, 0.5], size=(2, 2, 2))
        K_z = np.zeros((2, 2, 2))
        K_z[0, 0, 0] = 1.0
        K_z[0, 1, 1] = 1.0
        K_z[1] = rng.dirichlet([1.0, 1.0], size=2)
        P_snt = pS_z[:, None, None] * pN_Sz[:, :, None] * pTh_SNz
        P_obs_sc = np.einsum("snt,sntc->sc", P_snt, pC_SNThz)
        P_jit_sc = np.einsum("snt,ntk,snkc->sc", P_snt, K_z, pC_SNThz)
        p_sp = float(P_snt[:, 1, :].sum())
        max_zerospike_viol = max(max_zerospike_viol, tv_dist(P_jit_sc, P_obs_sc) - p_sp)
    print(f"  3F. Zero-spike obstruction d_TV(P_jit,P_obs) <= P(N_tot>=1) over 200 SCMs: max viol = {max_zerospike_viol:.3e}")
    assert max_zerospike_viol <= 1e-12

    max_surv_viol = -1e9
    for _ in range(500):
        pS_3 = rng.dirichlet([1.0, 1.0])
        pNThU_S = rng.dirichlet(np.ones(8) * 0.4, size=2).reshape(2, 2, 2, 2)
        pC_NThU = rng.dirichlet([0.5, 0.5], size=(2, 2, 2))
        P_full = pS_3[:, None, None, None, None] * pNThU_S[:, :, :, :, None] * pC_NThU[None, :, :, :, :]
        K_th = rng.dirichlet([1.0, 1.0], size=(2, 2))
        P_jit_sc = np.einsum("sntu,ntk,nkuc->sc", pS_3[:, None, None, None] * pNThU_S, K_th, pC_NThU)
        P_obs_sc = P_full.sum(axis=(1, 2, 3))
        p_escape = float(np.sum(P_full.sum(axis=(0, 3, 4)) * (1.0 - np.diagonal(K_th, axis1=1, axis2=2))))
        max_surv_viol = max(max_surv_viol, tv_dist(P_jit_sc, P_obs_sc) - p_escape)
    print(f"  3G. Discrete survival-overlap TV bound over 500 random SCMs: max viol = {max_surv_viol:.3e}")
    assert max_surv_viol <= 1e-12

    # -------------------------------------------------------------------------
    # SECTION 4: Theorem 4 — Biophysical Transfer-Function, FFI Compression,
    #            Exact Bakry-Emery / Exponential-Trichotomy / Asymptotic
    #            Siegert Curvature Laws, Numerical Exact-Siegert Regime Sweeps,
    #            and Direct Spiking Monte Carlo
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] Theorem 4: Biophysical Jitter Laws, Exact Proofs, Siegert Numerical Sweeps & MC")

    # 4A. Exact analytical vs numerical quadrature verification
    err_sp = max(
        abs(R_single_pole(tau, tm, sig) - quad(lambda w: np.exp(-sig**2 * w**2) * np.cos(w * tau) / (1 + (w * tm) ** 2), 0, np.inf, limit=200)[0] / np.pi)
        / max(1e-15, abs(R_single_pole(tau, tm, sig)))
        for tm in [0.005, 0.015]
        for sig in [0.001, 0.010]
        for tau in [0.0, 0.005, 0.020]
    )
    err_dp = max(
        abs(R_double_pole(tau, tm, ts, sig) - quad(lambda w: np.exp(-sig**2 * w**2) * np.cos(w * tau) / ((1 + (w * tm) ** 2) * (1 + (w * ts) ** 2)), 0, np.inf, limit=200)[0] / np.pi)
        / max(1e-15, abs(R_double_pole(tau, tm, ts, sig)))
        for tm, ts in [(0.015, 0.003), (0.010, 0.002)]
        for sig in [0.001, 0.010]
        for tau in [0.0, 0.005]
    )
    err_vc = max(
        abs(Var_corr_lif(10.0, tm, tc, sig) - quad(lambda w: (tm**2 / (1 + (w * tm) ** 2)) * (20.0 * tc / (1 + (w * tc) ** 2)) * np.exp(-sig**2 * w**2), 0, np.inf, limit=200)[0] / np.pi)
        / max(1e-15, abs(Var_corr_lif(10.0, tm, tc, sig)))
        for tm, tc in [(0.005, 0.020), (0.010, 0.010), (0.015, 0.003)]
        for sig in [0.0, 0.002, 0.010, 0.050]
    )
    print(f"  4A. Exact closed-form vs quadrature max rel errors: R_1p={err_sp:.2e}, R_2p={err_dp:.2e}, Var_corr={err_vc:.2e}")
    assert err_sp < 1e-8 and err_dp < 1e-8 and err_vc < 1e-8

    # 4B. FFI compression of coincidence jitter cutoff sigma_{1/2} and 2-site dt_{1/2}
    print("  4B. Biophysical FFI Bandwidth Compression:")
    ffi_configs = [
        ("Pure excitatory (V1-like: gamma=0, tm=15ms, tE=3ms)", 0.015, 0.003, 0.006, 0.0, 0.002),
        ("Moderate FFI (gamma=0.7, tm=15ms, tE=2ms, tI=6ms, d=3ms)", 0.015, 0.002, 0.006, 0.7, 0.003),
        ("Balanced fast FFI (A1-like: gamma=1.0, tm=15ms, tE=2ms, tI=6ms, d=2ms)", 0.015, 0.002, 0.006, 1.0, 0.002),
        ("Tight balanced FFI (S1-like: gamma=1.0, tm=10ms, tE=1.5ms, tI=5ms, d=1ms)", 0.010, 0.0015, 0.005, 1.0, 0.001),
    ]
    ffi_sigmas = []
    for name, tm, tE, tI, gam, dF in ffi_configs:
        e0 = E_pulse_ffi(0.0, tm, tE, tI, gam, dF)
        sig_half = brentq(lambda s: E_pulse_ffi(s, tm, tE, tI, gam, dF) - 0.5 * e0, 1e-5, 0.2)
        dt_half = brentq(lambda dt_v: E_delta_ffi(dt_v, 0.0, tm, tE, tI, gam, dF) / (2.0 * e0) - 0.5, 1e-5, 0.2)
        ffi_sigmas.append(sig_half * 1e3)
        print(f"      {name}: sigma_1/2 = {sig_half*1e3:.2f} ms, dt_1/2 = {dt_half*1e3:.2f} ms")
    assert ffi_sigmas[0] > 14.0 and ffi_sigmas[2] < 4.5 and ffi_sigmas[3] < 3.5

    # 4C. Exact analytical Siegert derivatives, Bakry-Emery identity, numerical sweeps
    #     across full jitter domain [0, v_c0], large-mu asymptotic transition, and exponential trichotomy
    tm_ib, w_ib, tc_ib = 0.005, 0.45, 0.020
    v_c0_ib = (w_ib**2) * 20 * 9.8 * (1.0 + 19.0 * 0.9**2)  # 650.52 s^-2 (Fig. 9 exact)
    sig_c2_ib = 2.0 * tc_ib * v_c0_ib  # 26.0208 s^-1 (strictly conserved!)

    # Cross-check exact analytical Siegert derivatives against central finite differences
    max_sieg_d_err = 0.0
    for mu_c in [41.5, 190.0]:
        sig_c = np.sqrt(w_ib * mu_c)
        f0, f1, f2, f3 = r_siegert_exact_derivs(mu_c, tm_ib, sig_c)
        h_c = 1e-3
        p0, p1, p2, _ = r_siegert_exact_derivs(mu_c + h_c, tm_ib, sig_c)
        m0, m1, m2, _ = r_siegert_exact_derivs(mu_c - h_c, tm_ib, sig_c)
        f1_fd = (p0 - m0) / (2.0 * h_c)
        f2_fd = (p1 - m1) / (2.0 * h_c)
        f3_fd = (p2 - m2) / (2.0 * h_c)
        max_sieg_d_err = max(
            max_sieg_d_err,
            abs(f1 - f1_fd) / abs(f1),
            abs(f2 - f2_fd) / abs(f2),
            abs(f3 - f3_fd) / abs(f3),
        )
    assert max_sieg_d_err < 1e-7

    gh_x, gh_w = np.polynomial.hermite.hermgauss(36)
    gh_z = np.sqrt(2.0) * gh_x
    gh_wt = gh_w / np.sqrt(np.pi)
    gl_x, gl_w = np.polynomial.legendre.leggauss(12)
    lam_pts = 0.5 * (gl_x + 1.0)
    lam_wts = 0.5 * gl_w

    gh50_x, gh50_w = np.polynomial.hermite.hermgauss(50)
    gh50_z = np.sqrt(2.0) * gh50_x
    gh50_wt = gh50_w / np.sqrt(np.pi)

    def stats_v(mu_I, tm, w_syn, sig_c2, v):
        sig_I = np.sqrt(w_syn * mu_I)
        if v < 1e-13:
            f0, f1, _, _ = r_siegert_exact_derivs(mu_I, tm, sig_I)
            return f0, f0 + sig_c2 * (f1**2), f1**2
        mus = mu_I + np.sqrt(v) * gh50_z
        rs = np.array([r_siegert(m, tm, sig_I) for m in mus])
        R = float(np.sum(gh50_wt * rs))
        U = float(np.sum(gh50_wt * (rs - R) ** 2))
        return R, R + sig_c2 * (U / v), U / v

    def snr_sig(mu_m, mu_p, tm, w_syn, v_c0, tc, sig):
        v = v_c0 * float(erfcx(sig / tc)) if np.isfinite(sig) else 0.0
        sc2 = 2.0 * tc * v_c0
        rm, vm, _ = stats_v(mu_m, tm, w_syn, sc2, v)
        rp, vp, _ = stats_v(mu_p, tm, w_syn, sc2, v)
        return (rp - rm) / np.sqrt(0.5 * (vp + vm)), rm, rp, vm, vp

    def Lambda_exact(mu_m, mu_p, tm, w_syn, sig_c2):
        f0m, f1m, f2m, f3m = r_siegert_exact_derivs(mu_m, tm, np.sqrt(w_syn * mu_m))
        f0p, f1p, f2p, f3p = r_siegert_exact_derivs(mu_p, tm, np.sqrt(w_syn * mu_p))
        dRm, dRp = 0.5 * f2m, 0.5 * f2p
        dVm = dRm + sig_c2 * (f1m * f3m + 0.5 * f2m**2)
        dVp = dRp + sig_c2 * (f1p * f3p + 0.5 * f2p**2)
        Vm0 = f0m + sig_c2 * f1m**2
        Vp0 = f0p + sig_c2 * f1p**2
        return (dRp - dRm) / (f0p - f0m) - 0.5 * (dVp + dVm) / (Vp0 + Vm0)

    # 4C-i. Bakry-Emery identity verification for d(U/v)/dv
    _siegert_spline_cache = {}
    def build_siegert_splines(mu0, sig0, v_c0):
        key = (float(mu0), float(sig0), float(v_c0))
        if key in _siegert_spline_cache:
            return _siegert_spline_cache[key]
        half = 16.0 * np.sqrt(v_c0)  # covers full 2D GH corner radius sqrt(2)*max|z_36|*sqrt(v_c0) ~ 15.25*sqrt(v_c0)
        grid = np.linspace(mu0 - half, mu0 + half, 1600)
        vals = np.array([r_siegert_exact_derivs(m, tm_ib, sig0) for m in grid])
        spl = [CubicSpline(grid, vals[:, k]) for k in range(4)]
        _siegert_spline_cache[key] = spl
        return spl

    def eval_be_single(spl, mu0, sc2, v):
        if v == 0.0:
            f0, f1, f2, f3 = [float(spl[k](mu0)) for k in range(4)]
            R = f0
            dR = 0.5 * f2
            uv = f1**2
            duv = f1 * f3 + 0.5 * f2**2
            return R, R + sc2 * uv, dR, dR + sc2 * duv, duv
        pts = mu0 + np.sqrt(v) * gh_z
        R = float(np.sum(gh_wt * spl[0](pts)))
        dR = 0.5 * float(np.sum(gh_wt * spl[2](pts)))
        uv = 0.0
        duv = 0.0
        for lam, lw in zip(lam_pts, lam_wts):
            X = mu0 + np.sqrt((1.0 - lam) * v) * gh_z[:, None]
            arg = X + np.sqrt(lam * v) * gh_z[None, :]
            p1 = spl[1](arg) @ gh_wt
            p2 = spl[2](arg) @ gh_wt
            p3 = spl[3](arg) @ gh_wt
            uv += lw * float(np.sum(gh_wt * (p1**2)))
            duv += lw * float(np.sum(gh_wt * (p1 * p3 + (1.0 - lam) * (p2**2))))
        return R, R + sc2 * uv, dR, dR + sc2 * duv, duv

    max_be_err = 0.0
    for mu_t, v_t in [(41.5, 650.52), (55.0, 200.0), (190.0, 650.52)]:
        sig_I_t = np.sqrt(w_ib * mu_t)
        dv = 1e-2
        _, _, uv_p = stats_v(mu_t, tm_ib, w_ib, sig_c2_ib, v_t + dv)
        _, _, uv_m = stats_v(mu_t, tm_ib, w_ib, sig_c2_ib, v_t - dv)
        dUv_fd = (uv_p - uv_m) / (2.0 * dv)
        spl_t = build_siegert_splines(mu_t, sig_I_t, v_c0_ib)
        _, _, _, _, dUv_be = eval_be_single(spl_t, mu_t, sig_c2_ib, v_t)
        max_be_err = max(max_be_err, abs(dUv_be - dUv_fd) / abs(dUv_fd))
    print(f"  4C-i. Exact analytical Siegert derivs vs FD max rel err = {max_sieg_d_err:.2e}; Bakry-Emery d(U/v)/dv max rel err = {max_be_err:.2e}")
    assert max_be_err < 1e-7

    # 4C-ii. Non-applicability of large-mu expansion at (190, 210) & sign change of r_w''' near mu = 0
    sig_190, sig_210 = np.sqrt(w_ib * 190.0), np.sqrt(w_ib * 210.0)
    _, _, r2_0_190, r3_0_190 = r_siegert_exact_derivs(0.0, tm_ib, sig_190)
    _, _, r2_0_210, r3_0_210 = r_siegert_exact_derivs(0.0, tm_ib, sig_210)
    mu_z3_190 = float(brentq(lambda m: r_siegert_exact_derivs(m, tm_ib, sig_190)[3], -50.0, 100.0))
    mu_z3_210 = float(brentq(lambda m: r_siegert_exact_derivs(m, tm_ib, sig_210)[3], -50.0, 100.0))
    diff_r2_tail = r_siegert_exact_derivs(210.0 - 200.0, tm_ib, sig_210)[2] - r_siegert_exact_derivs(190.0 - 200.0, tm_ib, sig_190)[2]
    diff_r2_ctr = r_siegert_exact_derivs(210.0, tm_ib, sig_210)[2] - r_siegert_exact_derivs(190.0, tm_ib, sig_190)[2]
    print(
        f"  4C-ii. Siegert curvature diagnostic at (190, 210) [mu*tm = ({190*tm_ib:.2f}, {210*tm_ib:.2f}) ~ 1, NOT >> 1]:"
    )
    print(
        f"         r_w'''(0) = +{r3_0_190:.3e} (>0, zero at mu={mu_z3_190:.2f} s^-1) for sig_I(190); "
        f"+{r3_0_210:.3e} (>0, zero at mu={mu_z3_210:.2f} s^-1) for sig_I(210)"
    )
    print(
        f"         Integrand f_+''(210+x) - f_-''(190+x) changes sign: {diff_r2_ctr:+.3e} at x=0 vs {diff_r2_tail:+.3e} at x=-200"
    )
    assert r3_0_190 > 0.0 and r3_0_210 > 0.0 and diff_r2_ctr < 0.0 and diff_r2_tail > 0.0

    # 4C-iii. Exact mu_hat for Fig. 9 & FULL-RANGE 130-point Bakry-Emery numerical sweeps for all 5 LIF regimes
    mu_hat_ib = float(brentq(
        lambda m: r_siegert_exact_derivs(m, tm_ib, np.sqrt(w_ib * m))[2]
        - 2.0 * tc_ib * (r_siegert_exact_derivs(m, tm_ib, np.sqrt(w_ib * m))[1] ** 2),
        50.0,
        100.0,
    ))
    print(
        f"  4C-iii. NUMERICAL OBSERVATIONS across full jitter range v in [0, v_c0] "
        f"(Fig. 9: tm=5ms, w=0.45, tc=20ms, v_c0={v_c0_ib:.2f}, sig_c^2={sig_c2_ib:.4f}, mu_hat={mu_hat_ib:.2f} s^-1):"
    )

    def full_range_be_sweep(mu_m, mu_p, w_syn, v_c0):
        sc2 = 2.0 * tc_ib * v_c0
        spl_m = build_siegert_splines(mu_m, np.sqrt(w_syn * mu_m), v_c0)
        spl_p = build_siegert_splines(mu_p, np.sqrt(w_syn * mu_p), v_c0)
        vs = np.unique(np.concatenate([[0.0], np.geomspace(1e-4, v_c0, 30), np.linspace(0.0, v_c0, 101)[1:]]))
        snrs, dlnS, dR_arr, dV_arr = [], [], [], []
        for v in vs:
            Rm, Vm, dRm, dVm, _ = eval_be_single(spl_m, mu_m, sc2, v)
            Rp, Vp, dRp, dVp, _ = eval_be_single(spl_p, mu_p, sc2, v)
            snrs.append((Rp - Rm) / np.sqrt(0.5 * (Vp + Vm)))
            dR = dRp - dRm
            dV = dVp + dVm
            dR_arr.append(dR)
            dV_arr.append(dV)
            dlnS.append(dR / (Rp - Rm) - 0.5 * dV / (Vp + Vm))
        return vs, np.array(snrs), np.array(dlnS), np.array(dR_arr), np.array(dV_arr)

    # Regime 1: (32.65, 41.5)
    vs1, sn1, dl1, dR1, dV1 = full_range_be_sweep(32.65, 41.5, w_ib, v_c0_ib)
    snr_r1_1s = snr_sig(32.65, 41.5, tm_ib, w_ib, v_c0_ib, tc_ib, 1.0)[0]
    lam_r1 = Lambda_exact(32.65, 41.5, tm_ib, w_ib, sig_c2_ib)
    r_m_w, r_p_w = r_siegert(32.65, tm_ib, np.sqrt(w_ib * 32.65)), r_siegert(41.5, tm_ib, np.sqrt(w_ib * 41.5))
    snr_w_r1 = (r_p_w - r_m_w) / np.sqrt(0.5 * (r_p_w + r_m_w))
    sc1 = int(np.sum(dl1[:-1] * dl1[1:] < 0))
    print(
        f"      (32.65, 41.5) [<mu_hat, Lambda={lam_r1:+.3e}]: SNR(0->1s->inf)={sn1[-1]:.4f}->{snr_r1_1s:.4f}->{sn1[0]:.4f} "
        f"(<SNR_w={snr_w_r1:.4f}; SNR^2 drop 0->1s {(1-(snr_r1_1s/sn1[-1])**2)*100:.2f}%, 0->inf {(1-(sn1[0]/sn1[-1])**2)*100:.2f}%) | "
        f"d(ln S)/dv in [{dl1.min():+.3e}, {dl1.max():+.3e}] ({sc1} sign changes)"
    )
    assert lam_r1 > 0.0 and dl1.min() > 0.0 and sc1 == 0 and sn1[0] < snr_w_r1

    # Regime 2: (45.0, 55.0)
    vs2, sn2, dl2, dR2, dV2 = full_range_be_sweep(45.0, 55.0, w_ib, v_c0_ib)
    lam_r2 = Lambda_exact(45.0, 55.0, tm_ib, w_ib, sig_c2_ib)
    sc2_cnt = int(np.sum(dl2[:-1] * dl2[1:] < 0))
    res_peak = minimize_scalar(
        lambda log_s: -snr_sig(45.0, 55.0, tm_ib, w_ib, v_c0_ib, tc_ib, np.exp(log_s))[0],
        bounds=(np.log(0.01), np.log(1.0)),
        method="bounded",
        options={"xatol": 1e-7},
    )
    sig_peak_r2 = float(np.exp(res_peak.x))
    v_peak_r2 = float(v_c0_ib * erfcx(sig_peak_r2 / tc_ib))
    snr_peak_r2 = -float(res_peak.fun)
    print(
        f"      (45.00, 55.0) [<mu_hat, Lambda={lam_r2:+.3e}]: NON-MONOTONIC (numerically unimodal, {sc2_cnt} sign change): "
        f"SNR(0)={sn2[-1]:.5f} -> peak {snr_peak_r2:.5f} at sig*={sig_peak_r2*1e3:.1f}ms (v*={v_peak_r2:.2f}) -> SNR(inf)={sn2[0]:.5f} | "
        f"d(ln S)/dv in [{dl2.min():+.3e}, {dl2.max():+.3e}]"
    )
    assert 55.0 < mu_hat_ib and lam_r2 > 0.0 and sn2[-1] < sn2[0] < snr_peak_r2 and sc2_cnt == 1

    # Regime 3: (50.0, 55.0)
    vs3, sn3, dl3, dR3, dV3 = full_range_be_sweep(50.0, 55.0, w_ib, v_c0_ib)
    snr_r3_1s = snr_sig(50.0, 55.0, tm_ib, w_ib, v_c0_ib, tc_ib, 1.0)[0]
    lam_r3 = Lambda_exact(50.0, 55.0, tm_ib, w_ib, sig_c2_ib)
    sc3 = int(np.sum(dl3[:-1] * dl3[1:] < 0))
    print(
        f"      (50.00, 55.0) [<mu_hat, Lambda={lam_r3:+.3e}]: SNR(0->1s->inf)={sn3[-1]:.4f}->{snr_r3_1s:.4f}->{sn3[0]:.4f} | "
        f"d(ln S)/dv in [{dl3.min():+.3e}, {dl3.max():+.3e}] ({sc3} sign changes)"
    )
    assert 55.0 < mu_hat_ib and lam_r3 < 0.0 and dl3.max() < 0.0 and sc3 == 0

    # Regime 4: (190.0, 210.0)
    vs4, sn4, dl4, dR4, dV4 = full_range_be_sweep(190.0, 210.0, w_ib, v_c0_ib)
    snr_r4_1s = snr_sig(190.0, 210.0, tm_ib, w_ib, v_c0_ib, tc_ib, 1.0)[0]
    lam_r4 = Lambda_exact(190.0, 210.0, tm_ib, w_ib, sig_c2_ib)
    sc4 = int(np.sum(dl4[:-1] * dl4[1:] < 0))
    print(
        f"      (190.0, 210.0) [mu*tm~1, Lambda={lam_r4:+.3e}]: SNR(0->1s->inf)={sn4[-1]:.4f}->{snr_r4_1s:.4f}->{sn4[0]:.4f} | "
        f"d(dR)/dv in [{dR4.min():+.3e},{dR4.max():+.3e}], d(V++V-)/dv in [{dV4.min():+.3e},{dV4.max():+.3e}], "
        f"d(ln S)/dv in [{dl4.min():+.3e},{dl4.max():+.3e}] ({sc4} sign changes)"
    )
    assert lam_r4 < 0.0 and dR4.max() < 0.0 and dV4.min() > 0.0 and dl4.max() < 0.0 and sc4 == 0

    # Regime 5: Low-noise comparison (w=0.001, v_c0=100, (250, 300))
    w_low, v_c0_low = 0.001, 100.0
    sig_c2_low = 2.0 * tc_ib * v_c0_low
    vs5, sn5, dl5, dR5, dV5 = full_range_be_sweep(250.0, 300.0, w_low, v_c0_low)
    snr_r5_1s = snr_sig(250.0, 300.0, tm_ib, w_low, v_c0_low, tc_ib, 1.0)[0]
    lam_r5 = Lambda_exact(250.0, 300.0, tm_ib, w_low, sig_c2_low)
    sc5 = int(np.sum(dl5[:-1] * dl5[1:] < 0))
    _, _, r2_250, r3_250 = r_siegert_exact_derivs(250.0, tm_ib, np.sqrt(w_low * 250.0))
    _, _, r2_300, r3_300 = r_siegert_exact_derivs(300.0, tm_ib, np.sqrt(w_low * 300.0))
    print(
        f"      (250.0, 300.0) [w=0.001, r2=({r2_250:+.4f},{r2_300:+.4f})<0, Lambda={lam_r5:+.3e}]: "
        f"SNR(0->1s->inf)={sn5[-1]:.4f}->{snr_r5_1s:.4f}->{sn5[0]:.4f} | "
        f"d(dR)/dv in [{dR5.min():+.3e},{dR5.max():+.3e}], d(V++V-)/dv in [{dV5.min():+.3e},{dV5.max():+.3e}], "
        f"d(ln S)/dv in [{dl5.min():+.3e},{dl5.max():+.3e}] ({sc5} sign changes)"
    )
    assert r2_250 < 0.0 and r2_300 < 0.0 and r3_250 > 0.0 and lam_r5 > 0.0
    assert dR5.min() > 0.0 and dV5.max() < 0.0 and dl5.min() > 0.0 and sc5 == 0

    # 4C-iv. Asymptotic large-mu (mu*tau_m >> 1) Siegert curvature transition at sigma_I^2 * tau_m = 1/6
    mu_asym = 50000.0  # mu * tau_m = 250 >> 1
    max_sieg_asym_err = 0.0
    max_sieg_r2_err = 0.0
    bnd_r2_rel = 0.0
    for s_dim in [0.1, 0.3, 1.0 / np.sqrt(6.0), 0.5, 1.0]:
        sig_I_a = s_dim / np.sqrt(tm_ib)
        r_a, _, r2_a, r3_a = r_siegert_exact_derivs(mu_asym, tm_ib, sig_I_a)
        emp_c = (r_a - (mu_asym - 0.5 / tm_ib)) * mu_asym
        th_c = (6.0 * sig_I_a**2 * tm_ib - 1.0) / (12.0 * tm_ib**2)
        max_sieg_asym_err = max(max_sieg_asym_err, abs(emp_c - th_c) / max(1000.0, abs(th_c)))
        if abs(s_dim - 1.0 / np.sqrt(6.0)) <= 1e-6:
            # Boundary s^2 = 1/6: mu^-1 and mu^-2 terms of r_w vanish; r_w'' = +1/(10 tm^4 mu^5) > 0, r_w''' < 0
            th_r2_bnd = 1.0 / (10.0 * (tm_ib**4) * (mu_asym**5))
            bnd_r2_rel = abs(r2_a - th_r2_bnd) / th_r2_bnd
            assert r2_a > 0.0 and r3_a < 0.0 and bnd_r2_rel < 1e-2
        else:
            th_r2 = (6.0 * sig_I_a**2 * tm_ib - 1.0) / (6.0 * tm_ib**2 * mu_asym**3)
            assert (r2_a > 0.0) == (s_dim**2 > 1.0 / 6.0)
            assert (r3_a < 0.0) == (s_dim**2 > 1.0 / 6.0)
            max_sieg_r2_err = max(max_sieg_r2_err, abs(r2_a - th_r2) / abs(th_r2))
    print(
        f"  4C-iv. Asymptotic large-mu Siegert transition (sigma_I^2*tm = 1/6) at mu={mu_asym:.0f} (mu*tm={mu_asym*tm_ib:.0f}>>1): "
        f"r_w norm err = {max_sieg_asym_err:.2e}, r_w'' rel err = {max_sieg_r2_err:.2e}, boundary s^2=1/6 r_w''>0 rel err = {bnd_r2_rel:.2e}"
    )
    assert max_sieg_asym_err < 3e-3 and max_sieg_r2_err < 2e-2

    # 4C-v. Exact global exponential-activation trichotomy (all 3 phases analytically proved!)
    def exp_snr(sig, r_m, r_p, alpha, v_c0, tc):
        x = (alpha**2) * v_c0 * float(erfcx(sig / tc)) if np.isfinite(sig) else 0.0
        sc2 = 2.0 * tc * v_c0
        B1 = 0.5 * (r_p + r_m)
        B2 = 0.5 * sc2 * (alpha**2) * (r_p**2 + r_m**2)
        term2 = 1.0 if x < 1e-12 else (np.exp(x) - 1.0) / x
        D = B1 * np.exp(-0.5 * x) + B2 * term2
        return (r_p - r_m) / np.sqrt(D)

    def x_star_exp(rho):
        return float(brentq(lambda x: -0.5 * np.exp(-0.5 * x) + rho * ((x - 1.0) * np.exp(x) + 1.0) / (x**2), 1e-9, 50.0))

    print("  4C-v. Exact Global Exponential-Activation Trichotomy (f(mu)=A*exp(alpha*mu), analytically proved):")
    alpha_e, tc_e = 0.10, 0.020
    r_m1, r_p1, v_c0_1 = 2.0, 5.0, 1000.0
    rho1 = (2.0 * tc_e * v_c0_1) * (alpha_e**2) * (r_p1**2 + r_m1**2) / (r_p1 + r_m1)
    s_grid_e = [0.0, 0.005, 0.02, 0.1, 1.0, np.inf]
    p1_snrs = [exp_snr(s, r_m1, r_p1, alpha_e, v_c0_1, tc_e) for s in s_grid_e]
    assert rho1 > 1.0 and all(p1_snrs[i] < p1_snrs[i + 1] for i in range(len(p1_snrs) - 1))
    print(f"      Phase I   (rho={rho1:.3f} >= 1): strictly INC in sigma ({p1_snrs[0]:.4f} -> {p1_snrs[-1]:.4f})")

    r_m2, r_p2, v_c0_2 = 0.5, 2.0, 100.0
    rho2 = (2.0 * tc_e * v_c0_2) * (alpha_e**2) * (r_p2**2 + r_m2**2) / (r_p2 + r_m2)
    xs2 = x_star_exp(rho2)
    x0_2 = (alpha_e**2) * v_c0_2
    p2_snrs = [exp_snr(s, r_m2, r_p2, alpha_e, v_c0_2, tc_e) for s in s_grid_e]
    assert rho2 < 1.0 and x0_2 < xs2 and all(p2_snrs[i] > p2_snrs[i + 1] for i in range(len(p2_snrs) - 1))
    print(f"      Phase II  (rho={rho2:.3f} < 1, x0={x0_2:.2f} <= x*={xs2:.3f}): strictly DEC in sigma ({p2_snrs[0]:.4f} -> {p2_snrs[-1]:.4f})")

    r_m3, r_p3, v_c0_3 = 1.0, 2.0, 400.0
    rho3 = (2.0 * tc_e * v_c0_3) * (alpha_e**2) * (r_p3**2 + r_m3**2) / (r_p3 + r_m3)
    xs3 = x_star_exp(rho3)
    x0_3 = (alpha_e**2) * v_c0_3
    sig_star_3 = float(brentq(lambda s: erfcx(s / tc_e) - xs3 / x0_3, 1e-9, 10.0))
    snr_3_0 = exp_snr(0.0, r_m3, r_p3, alpha_e, v_c0_3, tc_e)
    snr_3_pk = exp_snr(sig_star_3, r_m3, r_p3, alpha_e, v_c0_3, tc_e)
    snr_3_inf = exp_snr(np.inf, r_m3, r_p3, alpha_e, v_c0_3, tc_e)
    res_e3 = minimize_scalar(lambda s: -exp_snr(s, r_m3, r_p3, alpha_e, v_c0_3, tc_e), bounds=(1e-5, 1.0), method="bounded")
    assert rho3 < 1.0 and x0_3 > xs3 and abs(res_e3.x - sig_star_3) < 1e-6
    assert snr_3_pk > snr_3_0 and snr_3_pk > snr_3_inf
    print(
        f"      Phase III (rho={rho3:.3f} < 1, x0={x0_3:.2f} > x*={xs3:.3f}): UNIMODAL! "
        f"SNR(0)={snr_3_0:.4f} -> peak {snr_3_pk:.4f} at sig*={sig_star_3*1e3:.3f}ms (num {res_e3.x*1e3:.3f}ms) -> SNR(inf)={snr_3_inf:.4f}"
    )

    # 4D. Direct Spiking-Train Monte Carlo Validation of Count-Preserving Gaussian Jitter
    T_mc, dt_mc = 20.0, 0.0005
    n_steps = int(T_mc / dt_mc)
    tm_mc, tc_mc, K_mc, mu_mc, s_rate_mc, w_mc = 0.010, 0.020, 20, 40.0, 15.0, 0.05
    v_c0_mc = (w_mc * K_mc * s_rate_mc) ** 2
    freqs = np.fft.rfftfreq(n_steps, d=dt_mc)
    omega = 2.0 * np.pi * freqs
    H_fft = tm_mc / (1.0 + 1j * omega * tm_mc)
    var_shot_cont = (w_mc**2) * K_mc * mu_mc * (tm_mc / 2.0)

    n_trials_mc = 25
    base_trains = []
    alpha_ou = np.exp(-dt_mc / tc_mc)
    s_ou = s_rate_mc * np.sqrt(1.0 - alpha_ou**2)
    for _ in range(n_trials_mc):
        x = np.empty(n_steps)
        x[0] = mu_mc + s_rate_mc * rng.standard_normal()
        z = rng.standard_normal(n_steps)
        for t in range(1, n_steps):
            x[t] = mu_mc + alpha_ou * (x[t - 1] - mu_mc) + s_ou * z[t]
        counts = rng.poisson(K_mc * np.maximum(x, 0.0) * dt_mc)
        idx = np.repeat(np.arange(n_steps), counts)
        base_trains.append((idx + rng.random(idx.size)) * dt_mc)

    print(f"  4D. Direct Spiking MC Validation (K={K_mc}, tm=10ms, tc=20ms, {n_trials_mc} trials x {T_mc:.0f}s, strict N invariance):")
    for sig_ms in [0.0, 5.0, 15.0, 40.0, 120.0]:
        sig = sig_ms * 1e-3
        v_list = []
        for t_sp in base_trains:
            t_jit = np.mod(t_sp + sig * rng.standard_normal(t_sp.size), T_mc) if sig > 0 else t_sp
            assert t_jit.size == t_sp.size
            bins = np.floor(t_jit / dt_mc).astype(int) % n_steps
            hist = np.bincount(bins, minlength=n_steps) * (w_mc / dt_mc)
            V = np.fft.irfft(np.fft.rfft(hist) * H_fft, n=n_steps)
            v_list.append(np.var(V))
        v_emp = float(np.mean(v_list))
        v_se = float(np.std(v_list, ddof=1) / np.sqrt(n_trials_mc))
        v_th = var_shot_cont + Var_corr_lif(v_c0_mc, tm_mc, tc_mc, sig)
        rel = (v_emp - v_th) / v_th
        print(f"      sigma={sig_ms:5.1f} ms: empirical Var(V)={v_emp:.5f} +- {v_se:.5f} | analytical theory={v_th:.5f} (rel={rel*100:+.2f}%)")
        assert abs(rel) < 0.05

    # -------------------------------------------------------------------------
    # SECTION 5: Empirical Re-Analysis of Published S1/A1/V1/OB Causal Studies
    #            & Finite-Trial Statistical Power Bounds
    # -------------------------------------------------------------------------
    print("\n[SECTION 5] Empirical Re-Analysis of S1/A1/V1/OB Datasets & Statistical Power")

    yz_data = {
        "S1_ctrl": [(0.3, 0, 6), (1.0, 3, 6), (3.0, 6, 6)],
        "S1_depr": [(1.0, 0, 8), (3.0, 4, 8)],
        "A1":      [(1.0, 0, 4), (3.0, 2, 7), (5.0, 10, 15), (7.0, 5, 7), (15.0, 6, 8), (35.0, 11, 13)],
        "V1":      [(5.0, 0, 7), (15.0, 2, 6), (100.0, 7, 10)],
    }
    print("  5A. Binomial MLE Population Timing Thresholds (Yang et al. 2008; Yang & Zador 2012):")
    mle_taus = {}
    unconstrained_3_nll = 0.0
    lbs_grid = np.linspace(-2.5, 4.0, 66)

    def weibull_nll(isis, ks, ns, lt, lb):
        """Overflow- and clipping-free binomial Weibull NLL: log(1-p) = -u, log(p) = log(-expm1(-u))."""
        u = np.log(2.0) * np.exp(np.clip(np.exp(lb) * (np.log(isis) - lt), -700.0, 700.0))
        log_1mp = -u
        log_p = np.where(u > 35.0, 0.0, np.log(-np.expm1(-np.maximum(u, 1e-300))))
        return -float(np.sum(ks * log_p + (ns - ks) * log_1mp))

    def prof_nll_vec(isis, ks, ns, lt):
        u = np.log(2.0) * np.exp(np.clip(np.exp(lbs_grid)[:, None] * (np.log(isis)[None, :] - lt), -700.0, 700.0))
        log_1mp = -u
        log_p = np.where(u > 35.0, 0.0, np.log(-np.expm1(-np.maximum(u, 1e-300))))
        vals = -np.sum(ks[None, :] * log_p + (ns - ks)[None, :] * log_1mp, axis=1)
        i0 = int(np.argmin(vals))
        lo_b = float(lbs_grid[max(0, i0 - 1)])
        hi_b = float(lbs_grid[min(len(lbs_grid) - 1, i0 + 1)])
        res_b = minimize_scalar(
            lambda lb: weibull_nll(isis, ks, ns, lt, lb),
            bounds=(lo_b, hi_b),
            method="bounded",
            options={"xatol": 1e-10},
        )
        return float(res_b.fun), float(res_b.x)

    for area, pts in yz_data.items():
        isis = np.array([x[0] for x in pts])
        ks = np.array([x[1] for x in pts])
        ns = np.array([x[2] for x in pts])
        prof_nll = lambda lt, _i=isis, _k=ks, _n=ns: prof_nll_vec(_i, _k, _n, lt)

        res_t = minimize_scalar(
            lambda lt: prof_nll(lt)[0], bounds=(-3.0, 6.0), method="bounded", options={"xatol": 1e-10}
        )
        lt_hat = float(res_t.x)
        nll_hat, lb_hat = prof_nll(lt_hat)
        tau50, beta = float(np.exp(lt_hat)), float(np.exp(lb_hat))
        mle_taus[area] = tau50
        if area in ("S1_ctrl", "A1", "V1"):
            unconstrained_3_nll += nll_hat
        thresh = nll_hat + 0.5 * chi2.ppf(0.95, 1)
        lo = float(np.exp(brentq(lambda lt: prof_nll(lt)[0] - thresh, -4.0, lt_hat, xtol=1e-10)))
        hi = float(np.exp(brentq(lambda lt: prof_nll(lt)[0] - thresh, lt_hat, 7.0, xtol=1e-10)))
        beta_str = "->inf (complete sep.)" if lb_hat > 3.0 else f"{beta:.2f}"
        print(f"      {area:8s}: tau_50 = {tau50:5.2f} ms [95% profile CI: {lo:5.2f} - {hi:6.2f} ms], beta = {beta_str}")
    assert mle_taus["S1_ctrl"] < mle_taus["S1_depr"] < mle_taus["A1"] < mle_taus["V1"]

    areas_3 = ["S1_ctrl", "A1", "V1"]
    def joint_nll(params):
        lb = params[3]
        tot = 0.0
        for idx, a in enumerate(areas_3):
            isis = np.array([x[0] for x in yz_data[a]])
            ks = np.array([x[1] for x in yz_data[a]])
            ns = np.array([x[2] for x in yz_data[a]])
            tot += weibull_nll(isis, ks, ns, params[idx], lb)
        return tot
    res_j = minimize(joint_nll, [0.0, np.log(4.0), np.log(40.0), np.log(1.0)], method="BFGS")
    taus_j = np.exp(res_j.x[:3])
    beta_j = float(np.exp(res_j.x[3]))
    lrt = 2.0 * (res_j.fun - unconstrained_3_nll)
    p_lrt = float(1.0 - chi2.cdf(max(0.0, lrt), df=2))
    print(
        f"      Shared-shape canonical-knob fit: beta={beta_j:.3f}, tau_50=(S1={taus_j[0]:.2f}, A1={taus_j[1]:.2f}, V1={taus_j[2]:.2f}) ms; "
        f"LRT chi2(2)={lrt:.2f}, p={p_lrt:.4f}"
    )

    I_gill_75 = 1.0 - h2(0.75)
    I_gill_85 = 1.0 - h2(0.85)
    I_gill_30 = 1.0 - h2(0.53)
    I_gill_50 = 1.0 - h2(0.52)
    loss_75 = (1.0 - I_gill_30 / I_gill_75) * 100.0
    loss_85 = (1.0 - I_gill_30 / I_gill_85) * 100.0
    print(
        f"  5B. Gill et al. (2020) OB count-preserving spread: I(10ms, >75% criterion)>{I_gill_75:.5f} bit (illustrative 85%: {I_gill_85:.5f}) -> "
        f"I(30ms, 53%)={I_gill_30:.5f} bit (>{loss_75:.2f}% loss; {loss_85:.2f}% at 85%), I(50ms, 52%)={I_gill_50:.5f} bit"
    )
    assert loss_75 > 98.5 and loss_85 > 99.0

    p0_zuo = 0.769
    I0_zuo = 1.0 - h2(p0_zuo)
    z_a = norm.ppf(0.975)
    z_b = norm.ppf(0.80)
    print(f"  5C. Finite-trial power (Zuo 2015 / Pica 2017 S1 benchmark: p0={p0_zuo:.3f}, I(S;C)={I0_zuo:.5f} bit, alpha=0.05, power=0.80):")
    for frac in [0.50, 0.25, 0.10, 0.05]:
        dI = frac * I0_zuo
        p1 = float(brentq(lambda p: (1.0 - h2(p)) - (I0_zuo - dI), 0.5, p0_zuo))
        N_arm = int(np.ceil(((z_a + z_b) ** 2 * (p0_zuo * (1.0 - p0_zuo) + p1 * (1.0 - p1))) / (p0_zuo - p1) ** 2))
        print(f"      Loss {frac*100:4.1f}% (dI={dI:.4f} bit, dp={p0_zuo-p1:.4f}): N_per_arm = {N_arm:6d} trials")
    for K_eff in [30, 100, 300, 1000]:
        f_ctrl = 30.0 / K_eff
        dI = f_ctrl * 0.70 * I0_zuo
        p1 = float(brentq(lambda p: (1.0 - h2(p)) - (I0_zuo - dI), 0.5, p0_zuo))
        N_arm = int(np.ceil(((z_a + z_b) ** 2 * (p0_zuo * (1.0 - p0_zuo) + p1 * (1.0 - p1))) / (p0_zuo - p1) ** 2))
        print(f"      30-cell holography / K_eff={K_eff:4d} (f_ctrl={f_ctrl*100:5.1f}%): dI={dI:.4f} bit -> N_per_arm = {N_arm:6d} trials")

    dt_total = time.perf_counter() - t0
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {dt_total:.2f} s.")


if __name__ == "__main__":
    main()
