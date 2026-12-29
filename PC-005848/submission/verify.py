#!/usr/bin/env python3
"""
Verification suite for PC-005848 (revised submission for issue #11954):
  Nonlinear Christodoulou-memory pure-gauge tails and late-time decay rates
  in Hintz's fixed generalized wave-map gauges (G_{13.1}) and (G_{13.5})
  (arXiv:2606.28253v2, Theorems 13.1 & 13.5, Remark 11.60(3)).

Uses Python 3 standard library, NumPy, and SciPy only. No network access.
Exits 0 iff all 6 mathematical, asymptotic, algebraic, geometric, and PDE checks pass.
"""

import math
import os
import time

# Cap BLAS/OpenMP thread pools to keep resource usage well-bounded
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "4")

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import hyp2f1

t_start = time.time()


def section(title):
    print("\n" + "=" * 76)
    print(f"CHECK: {title}")
    print("=" * 76)


# ============================================================================
# Helper: Hintz's s_l (l >= 2) gauge potential ODE matrices (Lemma 6.6 / 2.29)
# ============================================================================
def gauge_ode_matrices_raw(l, gamma, e):
    """Matrices (M0, S1, M1, M2) in Hintz's null splitting <dx^0> + <dx^1> + r d S."""
    L = float(l * (l + 1))
    M0 = np.array([
        [L + 1.0, -1.0,    -L],
        [-1.0,     L + 1.0, L],
        [-2.0,     2.0,     L],
    ], dtype=float)
    S1 = np.array([
        [1.0 - e, 0.0, 0.0],
        [1.0 - e, 2.0, 0.0],
        [0.0,     0.0, 1.0],
    ], dtype=float)
    M1 = np.array([
        [ 1.0 + e,  1.0 - e, 0.0],
        [-(1.0 - e), -(1.0 + e), 0.0],
        [ 0.0,      0.0,     0.0],
    ], dtype=float)
    M2 = np.array([
        [2.0 * e, -2.0 * e, -e * L],
        [2.0 * e, -2.0 * e, -e * L],
        [2.0,      2.0,      0.0],
    ], dtype=float)
    return M0, S1, M1, M2


def eigenbasis_P(l):
    """Exact gamma=0 eigenbasis P = [e1, e2, e3] of M0."""
    P = np.array([
        [ l / 2.0,  0.5, -(l + 1.0) / 2.0],
        [-l / 2.0,  0.5,  (l + 1.0) / 2.0],
        [ 1.0,      0.0,   1.0           ],
    ], dtype=float)
    return P, np.linalg.inv(P)


def indicial_roots_s(l, gamma, e):
    """Hintz Lemma 6.6 positive indicial roots (l-1, lambda^Ups_{sl,l}, lambda^Ups_{sl,l+1})."""
    L = float(l * (l + 1))
    z = e * gamma * gamma
    disc = math.sqrt(L + (0.5 + 2.0 * z) ** 2)
    lam1 = float(l - 1)
    lam2 = math.sqrt(L + 0.5 + 2.0 * z - disc)
    lam3 = math.sqrt(L + 0.5 + 2.0 * z + disc)
    return lam1, lam2, lam3


def A_k0(k):
    """Exact lim_{R->inf} R^k 2F1(k, k+1; 2k+2; -2R) = (2k+1)! / (2^k k! (k+1)!)."""
    return math.factorial(2 * k + 1) / ((2 ** k) * math.factorial(k) * math.factorial(k + 1))


def build_frobenius_P(l, gamma, e, lam, n_terms=14):
    """Frobenius series y(R) = R^lam sum_{k>=0} a_k R^k in the P-basis."""
    M0, S1, M1, M2 = gauge_ode_matrices_raw(l, gamma, e)
    P, Pinv = eigenbasis_P(l)
    M0p = Pinv @ M0 @ P
    Sp = gamma * (Pinv @ S1 @ P)
    M1p = gamma * (Pinv @ M1 @ P)
    M2p = gamma * (Pinv @ M2 @ P)

    def L0(rho):
        return -rho * (rho + 1.0) * np.eye(3) + rho * M1p + M0p + M2p

    def L1(rho):
        return -2.0 * rho * (rho + 1.0) * np.eye(3) - 2.0 * rho * Sp

    _, svals, Vt = np.linalg.svd(L0(lam))
    assert svals[-1] < 1e-11, f"Bad indicial root residual {svals[-1]}"
    a0 = Vt[-1].copy()
    lam1, lam2, _ = indicial_roots_s(l, gamma, e)
    if abs(lam - lam1) < 1e-10:
        a0 /= a0[0]
    elif abs(lam - lam2) < 1e-10:
        a0 /= a0[1]
    else:
        a0 /= a0[2]

    coeffs = [a0]
    for k in range(1, n_terms):
        rhs = -L1(lam + k - 1.0) @ coeffs[-1]
        coeffs.append(np.linalg.solve(L0(lam + k), rhs))
    return coeffs


def eval_frobenius(lam, coeffs, R):
    val = np.zeros(3)
    dval = np.zeros(3)
    Rk = R ** lam
    for k, ak in enumerate(coeffs):
        val += ak * Rk
        dval += (lam + k) * ak * Rk / R
        Rk *= R
    return val, dval


def solve_ode_connection(l, gamma, e, R0=0.02, Rmax=5e4):
    """Integrate the 3 Frobenius modes to Rmax and match to y_mem at scri^+ cap iota^+."""
    M0, S1, M1, M2 = gauge_ode_matrices_raw(l, gamma, e)
    P, Pinv = eigenbasis_P(l)
    M0p = Pinv @ M0 @ P
    Sp = gamma * (Pinv @ S1 @ P)
    M1p = gamma * (Pinv @ M1 @ P)
    M2p = gamma * (Pinv @ M2 @ P)

    lams = indicial_roots_s(l, gamma, e)
    modes = [build_frobenius_P(l, gamma, e, lam, n_terms=14) for lam in lams]

    def rhs(s, Y):
        R = math.exp(s)
        y = Y[:3]
        ys = Y[3:]
        inv = 1.0 / (1.0 + 2.0 * R)
        yss = inv * ((-(1.0 + 2.0 * R) * np.eye(3) - 2.0 * R * Sp + M1p) @ ys + (M0p + M2p) @ y)
        return np.concatenate([ys, yss])

    M_inf = np.zeros((3, 3))
    for j in range(3):
        y0, dy0 = eval_frobenius(lams[j], modes[j], R0)
        Y0 = np.concatenate([y0, R0 * dy0])
        sol = solve_ivp(rhs, [math.log(R0), math.log(Rmax)], Y0, method="DOP853", rtol=1e-12, atol=1e-13)
        assert sol.success
        M_inf[:, j] = sol.y[:3, -1]

    y_mem = Pinv @ np.array([1.0, 1.0 - l * (l + 1.0), 2.0])
    C_raw = np.linalg.solve(M_inf, y_mem)
    Ak = np.array([A_k0(l - 1), A_k0(l), A_k0(l + 1)])
    C_hat = C_raw * Ak
    return lams, modes, C_raw, C_hat, M_inf, y_mem


# ============================================================================
# CHECK 1: Indicial roots, strict non-resonance, and P-basis algebraic identities
# ============================================================================
section("1. Indicial roots (Hintz Lemma 6.6), non-resonance, and P-basis identities")

max_det_err = 0.0
max_P_err = 0.0
for l in [2, 3, 4]:
    L = float(l * (l + 1))
    P, Pinv = eigenbasis_P(l)
    for e in [0.1, 0.5, 0.9]:
        for gamma in [0.05, 0.25, 0.45]:
            M0, S1, M1, M2 = gauge_ode_matrices_raw(l, gamma, e)
            M0p_exp = np.diag([(l - 1) * l, l * (l + 1), (l + 1) * (l + 2)])
            S1p_exp = np.array([
                [1.0, -1.0 / (2 * l + 1), 0.0],
                [-e * l, 2.0 - e, e * (l + 1.0)],
                [0.0, 1.0 / (2 * l + 1), 1.0],
            ])
            M1p_exp = np.array([
                [0.0, 2.0 / (2 * l + 1), 0.0],
                [2.0 * e * l, 0.0, -2.0 * e * (l + 1.0)],
                [0.0, -2.0 / (2 * l + 1), 0.0],
            ])
            M2p_exp = np.array([
                [0.0, 2.0 * (l + 1.0) / (2 * l + 1), 0.0],
                [-2.0 * e * l * (l - 1.0), 0.0, -2.0 * e * (l + 1.0) * (l + 2.0)],
                [0.0, 2.0 * l / (2 * l + 1), 0.0],
            ])
            max_P_err = max(
                max_P_err,
                np.max(np.abs(Pinv @ M0 @ P - M0p_exp)),
                np.max(np.abs(Pinv @ S1 @ P - S1p_exp)),
                np.max(np.abs(Pinv @ M1 @ P - M1p_exp)),
                np.max(np.abs(Pinv @ M2 @ P - M2p_exp)),
            )
            lams = indicial_roots_s(l, gamma, e)
            for lam in lams:
                L0_mat = -lam * (lam + 1.0) * np.eye(3) + M0 + gamma * (lam * M1 + M2)
                max_det_err = max(max_det_err, abs(np.linalg.det(L0_mat)))
            z = e * gamma * gamma
            diff_sq = (lams[2] - lams[1]) ** 2
            exact_diff_sq = 1.0 + 8.0 * z * z / ((L + 2.0 * z) + math.sqrt(L * L + 4.0 * L * z))
            assert abs(diff_sq - exact_diff_sq) < 1e-13
            assert 1.0 < lams[2] - lams[1] < 2.0

# Verify strict ordering of indicial roots in (-3, 0) (Hintz Lemmas 6.6 & 8.4)
for e in np.linspace(0.05, 0.95, 19):
    for gamma in np.linspace(0.01, 0.49, 25):
        _, l22, l23 = indicial_roots_s(2, gamma, e)
        _, l33, l34 = indicial_roots_s(3, gamma, e)
        _, l11, l12 = indicial_roots_s(1, gamma, e)
        _, l44, _ = indicial_roots_s(4, gamma, e)
        assert 2.0 < l22 < l12 < 3.0
        assert 3.0 < l33 < l23 < 3.25
        assert l44 > 4.0 and l34 > 4.0
        z = e * gamma * gamma
        if z < 1e-3:
            assert abs((l23 - l22 - 1.0) / (2.0 * z * z / 6.0) - 1.0) < 0.01
            assert abs((l34 - l33 - 1.0) / (2.0 * z * z / 12.0) - 1.0) < 0.01

max_scri_err = 0.0
for l in [2, 3, 4]:
    L = float(l * (l + 1))
    for e in [0.2, 0.7]:
        for gamma in [0.1, 0.35]:
            M0, S1, M1, M2 = gauge_ode_matrices_raw(l, gamma, e)
            om_inf = np.array([1.0, 1.0 - L, 2.0])
            om_m1 = -np.linalg.solve(2.0 * gamma * S1, (M0 + gamma * M2) @ om_inf)
            om_m1_exp = np.array([0.0, L * (L - 2.0) / (4.0 * gamma), L - 2.0])
            max_scri_err = max(max_scri_err, np.max(np.abs(om_m1 - om_m1_exp)))
            B01 = 0.5 * om_m1[0]
            B1s = 0.5 * om_m1[2] + 0.5 * om_inf[1] + 0.25 * om_inf[2]
            B0s = 0.5 * om_inf[0] - 0.25 * om_inf[2]
            trB = om_inf[0] - om_inf[1] - 0.5 * L * om_inf[2]
            assert max(abs(B01), abs(B1s), abs(B0s), abs(trB)) < 1e-13

max_hyp_err = 0.0
for k in [1, 2, 3, 4]:
    for bg in [0.0, 0.15, 0.35]:
        R = 0.37
        a, b, c = float(k), k + 1.0 + bg, 2.0 * k + 2.0
        z = -2.0 * R
        F0 = hyp2f1(a, b, c, z)
        Fp = (a * b / c) * hyp2f1(a + 1.0, b + 1.0, c + 1.0, z)
        Fpp = (a * (a + 1.0) * b * (b + 1.0) / (c * (c + 1.0))) * hyp2f1(a + 2.0, b + 2.0, c + 2.0, z)
        y0 = (R ** k) * F0
        yp = k * (R ** (k - 1)) * F0 - 2.0 * (R ** k) * Fp
        ypp = k * (k - 1) * (R ** (k - 2)) * F0 - 4.0 * k * (R ** (k - 1)) * Fp + 4.0 * (R ** k) * Fpp
        res = -R * R * (1 + 2 * R) * ypp - (4 * R * R + 2 * R + 2 * bg * R * R) * yp + k * (k + 1) * y0
        max_hyp_err = max(max_hyp_err, abs(res))
        A_exact = A_k0(k) * np.prod([1.0 / (1.0 + bg / m) for m in range(1, k + 1)])
        assert abs(((1e8 ** k) * hyp2f1(a, b, c, -2e8)) / A_exact - 1.0) < 1e-5

assert max_P_err < 1e-13 and max_det_err < 1e-11 and max_scri_err < 1e-13 and max_hyp_err < 1e-13
print(f"  Max P-basis matrix error           = {max_P_err:.3e}")
print(f"  Max indicial determinant residual  = {max_det_err:.3e}")
print(f"  Max scri^+ cancellation error      = {max_scri_err:.3e}")
print(f"  Max hypergeometric ODE residual    = {max_hyp_err:.3e}")
print("  Strict ordering 2 < lam_{s2,2} < lam_{s1,2} < 3 < lam_{s3,3} < lam_{s2,3} < 3.25 < 4 < lam_{s4,4} verified.")
print("  PASS")


# ============================================================================
# CHECK 2: Exact Singular-Perturbation Connection Theorem & Full Box Scan
# ============================================================================
section("2. Singular-perturbation connection asymptotics (gamma -> 0+) & full parameter box scan")

print("  [A] Asymptotic verification at gamma = 0.01 (uniform in e in (0, 1)):")
print(f"  {'l':>2} {'e':>4} | {'C1_hat':>9} {'asymp':>9} | {'C2_hat':>10} {'asymp':>9} | {'e^2 g^2 C3_hat':>14} {'asymp':>10} {'ratio':>8}")
for l in [2, 3, 4]:
    C1_as = (l + 1.0) * (l + 2.0) / (2 * l + 1.0)
    C2_as = -2.0 * (l - 1.0) * (l + 2.0)
    for e in [0.2, 0.5, 0.8]:
        gamma = 0.01
        _, modes, _, C_hat, _, _ = solve_ode_connection(l, gamma, e)
        C3_scaled_as = -4.0 * (l ** 2) * (l - 1.0) * (1.0 - 0.5 * e) / (2 * l + 1.0)
        C3_scaled = (e ** 2) * (gamma ** 2) * C_hat[2]
        ratio = C3_scaled / C3_scaled_as
        assert abs(C_hat[0] / C1_as - 1.0) < 0.05
        assert abs(C_hat[1] / C2_as - 1.0) < 0.05
        assert abs(ratio - 1.0) < 0.05
        a11 = modes[0][1][1]
        a12_2 = modes[1][1][2]
        a12_2_as = -2.0 * (l ** 2) * (1.0 - 0.5 * e) / ((2 * l + 1.0) * (2 * l + 3.0) * (e ** 2) * (gamma ** 2))
        assert abs(a11 - (l - 1.0)) < 1e-4
        assert abs(a12_2 / a12_2_as - 1.0) < 1e-3
        print(f"  {l:>2} {e:>4.1f} | {C_hat[0]:+9.5f} {C1_as:+9.5f} | {C_hat[1]:+10.5f} {C2_as:+9.5f} | "
              f"{C3_scaled:+14.6f} {C3_scaled_as:+10.6f} {ratio:8.5f}")

print("\n  [B] O(gamma) convergence rate of C1_hat, C2_hat, e^2*gamma^2*C3_hat (e = 0.5):")
for l in [2, 3]:
    C1_as = (l + 1.0) * (l + 2.0) / (2 * l + 1.0)
    C2_as = -2.0 * (l - 1.0) * (l + 2.0)
    C3s_as = -4.0 * (l ** 2) * (l - 1.0) * 0.75 / (2 * l + 1.0)
    errs = []
    for g in [0.04, 0.02, 0.01]:
        _, _, _, Ch, _, _ = solve_ode_connection(l, g, 0.5)
        errs.append((abs(Ch[0] - C1_as), abs(Ch[1] - C2_as), abs(0.25 * g * g * Ch[2] - C3s_as)))
    r1 = errs[1][0] / errs[2][0]
    r2 = errs[1][1] / errs[2][1]
    r3 = errs[1][2] / errs[2][2]
    assert 1.9 < r1 < 2.15 and 1.9 < r2 < 2.15 and 1.9 < r3 < 2.15
    print(f"    l={l}: halving ratios (g=0.02 -> 0.01) = ({r1:.4f}, {r2:.4f}, {r3:.4f})  [expected 2.0000]")

print("\n  [C] Admissible box scan (gamma, e) in [0.02, 0.45] x [0.05, 0.95] (7x7 = 49 points):")
gammas_box = np.linspace(0.02, 0.45, 7)
es_box = np.linspace(0.05, 0.95, 7)
for l in [2, 3]:
    min_C1 = np.inf
    max_C2 = -np.inf
    max_C3 = -np.inf
    min_abs_det = np.inf
    for g in gammas_box:
        for e in es_box:
            _, _, _, Ch, M_inf, _ = solve_ode_connection(l, g, e)
            min_C1 = min(min_C1, Ch[0])
            max_C2 = max(max_C2, Ch[1])
            max_C3 = max(max_C3, Ch[2])
            min_abs_det = min(min_abs_det, abs(np.linalg.det(M_inf)))
    assert min_C1 > 0.0 and max_C2 < -1.0 and max_C3 < -1.0 and min_abs_det > 0.0
    print(f"    l={l}: min(C1_hat) = {min_C1:+.4f}, max(C2_hat) = {max_C2:+.4f} (< 0), "
          f"max(C3_hat) = {max_C3:+.4f} (< 0), min|det M_inf| = {min_abs_det:.4e}")
print("  PASS")


# ============================================================================
# CHECK 3: Exact Nonlinear Bondi-Sachs / Christodoulou Memory Law (All z_0 > 1)
# ============================================================================
section("3. Nonlinear Bondi-Sachs vacuum equations, Christodoulou memory law, and low-z0 (z0=1.3) invariance")

def compute_ricci_riemann(x, g_fn, h_steps):
    g0 = g_fn(*x)
    ginv = np.linalg.inv(g0)
    dg = np.zeros((4, 4, 4))
    ddg = np.zeros((4, 4, 4, 4))
    for a in range(4):
        ha = h_steps[a]
        ea = np.zeros(4); ea[a] = ha
        gp1 = g_fn(*(x + ea)); gm1 = g_fn(*(x - ea))
        gp2 = g_fn(*(x + 2 * ea)); gm2 = g_fn(*(x - 2 * ea))
        dg[a] = (-gp2 + 8 * gp1 - 8 * gm1 + gm2) / (12 * ha)
        ddg[a, a] = (-gp2 + 16 * gp1 - 30 * g0 + 16 * gm1 - gm2) / (12 * ha * ha)
        for b in range(a + 1, 4):
            hb = h_steps[b]
            eb = np.zeros(4); eb[b] = hb
            gpp = g_fn(*(x + ea + eb)); gpm = g_fn(*(x + ea - eb))
            gmp = g_fn(*(x - ea + eb)); gmm = g_fn(*(x - ea - eb))
            gpp2 = g_fn(*(x + 2 * ea + 2 * eb)); gpm2 = g_fn(*(x + 2 * ea - 2 * eb))
            gmp2 = g_fn(*(x - 2 * ea + 2 * eb)); gmm2 = g_fn(*(x - 2 * ea - 2 * eb))
            d2_1 = (gpp - gpm - gmp + gmm) / (4 * ha * hb)
            d2_2 = (gpp2 - gpm2 - gmp2 + gmm2) / (16 * ha * hb)
            ddg[a, b] = (4.0 * d2_1 - d2_2) / 3.0
            ddg[b, a] = ddg[a, b]
    T = np.einsum("mnk->mnk", dg) + np.einsum("nmk->mnk", dg) - np.einsum("kmn->mnk", dg)
    Gamma = 0.5 * np.einsum("lk,mnk->lmn", ginv, T)
    dginv = -np.einsum("lp,apq,qk->alk", ginv, dg, ginv)
    dT = np.einsum("amnk->amnk", ddg) + np.einsum("anmk->amnk", ddg) - np.einsum("akmn->amnk", ddg)
    dGamma = 0.5 * np.einsum("alk,mnk->almn", dginv, T) + 0.5 * np.einsum("lk,amnk->almn", ginv, dT)
    Ric = (np.einsum("llmn->mn", dGamma) - np.einsum("nlml->mn", dGamma)
           + np.einsum("llk,kmn->mn", Gamma, Gamma) - np.einsum("lnk,kml->mn", Gamma, Gamma))
    Riem_up = (np.einsum("cabd->abcd", dGamma) - np.einsum("dabc->abcd", dGamma)
               + np.einsum("ace,ebd->abcd", Gamma, Gamma) - np.einsum("ade,ebc->abcd", Gamma, Gamma))
    Riem = np.einsum("ae,ebcd->abcd", g0, Riem_up)
    return Ric, Riem

f_u = lambda u: 0.4 + 0.9 * u + 0.2 * u * u
df_u = lambda u: 0.9 + 0.4 * u
d_u = lambda u: 0.7 + 1.1 * u + 0.5 * u * u
mu_low = 0.3  # corresponds to z_0 = 1.3 in (1, 2)
alpha_U_low = (1.0 + mu_low) / ((2.0 + mu_low) * (1.0 - mu_low))  # exact Ric_{r theta} = 0 coefficient
c_fn = lambda u, th: f_u(u) * (math.sin(th) ** 2)
d_fn = lambda u, th: d_u(u) * (math.sin(th) ** 2)
div_c = lambda u, th: 4.0 * f_u(u) * math.sin(th) * math.cos(th)
div_d = lambda u, th: 4.0 * d_u(u) * math.sin(th) * math.cos(th)
divdiv_N = lambda u, th: 4.0 * df_u(u) * (3.0 * (math.cos(th) ** 2) - 1.0)
M_fn = lambda u, th: (1.0 + 0.7 * u + 0.3 * u * u) * (1.0 + 0.5 * math.cos(th))
dM_du = lambda u, th: (0.7 + 0.6 * u) * (1.0 + 0.5 * math.cos(th))

def bondi_metric(u, r, th, ph, eps_d=0.0):
    g = np.zeros((4, 4))
    s = math.sin(th)
    M = M_fn(u, th)
    c = c_fn(u, th)
    d = eps_d * d_fn(u, th)
    g[0, 0] = -(1.0 - 2.0 * M / r)
    g[0, 1] = -1.0; g[1, 0] = -1.0
    # Include exact r^{-mu_low} angular shift required by Ric_{r theta} = 0 when d != 0
    U = 0.5 * div_c(u, th) + eps_d * alpha_U_low * div_d(u, th) / (r ** mu_low)
    g[0, 2] = U; g[2, 0] = U
    h_ang = c / r + d / (r ** (1.0 + mu_low))
    tr_corr = 0.25 * (h_ang ** 2)
    g[2, 2] = (r * r) * (1.0 + h_ang + tr_corr)
    g[3, 3] = (r * r) * (s * s) * (1.0 - h_ang + tr_corr)
    return g

u0, th0, ph0 = 0.2, math.pi / 3.0, 0.0
c0 = c_fn(u0, th0); N0 = df_u(u0) * (math.sin(th0) ** 2); dN0 = 0.4 * (math.sin(th0) ** 2)
d_cN_du = 0.25 * (N0 * N0 + c0 * dN0)
norm_N2 = 2.0 * (N0 ** 2)
pred_uu = -2.0 * (dM_du(u0, th0) - d_cN_du) + 0.5 * divdiv_N(u0, th0) - 0.25 * norm_N2

errs_uu = []
d_diffs = []
rth_d_vals = []
for r in [50.0, 200.0, 800.0]:
    x = np.array([u0, r, th0, ph0])
    h = np.array([1e-3, r * 1e-3, 1e-3, 1e-3])
    Ric, Riem = compute_ricci_riemann(x, lambda u, rr, th, ph: bondi_metric(u, rr, th, ph, 0.0), h)
    Ric_d, Riem_d = compute_ricci_riemann(x, lambda u, rr, th, ph: bondi_metric(u, rr, th, ph, 1.0), h)
    err_uu = abs((r * r) * Ric[0, 0] - pred_uu)
    d_diff = abs((r * r) * Ric_d[0, 0] - pred_uu)
    rth_d = abs((r ** (2.0 + mu_low)) * Ric_d[1, 2])
    errs_uu.append(err_uu)
    d_diffs.append(d_diff)
    rth_d_vals.append(rth_d)
    assert abs((r ** 4) * Ric[1, 1]) < 1e-3
    assert abs((r ** 2) * Ric[1, 2]) < 1e-6
    assert rth_d < 1e-2
    assert abs((r ** 3) * Riem[1, 0, 1, 0] - (-2.0 * M_fn(u0, th0))) < 1e-5
    assert abs((r ** 3) * Riem_d[1, 0, 1, 0] - (-2.0 * M_fn(u0, th0))) < 1e-4
    print(f"  r={r:6.0f}: r^4*Ric_rr={r**4*Ric[1,1]:+.2e}, r^2.3*Ric_rth(d)={r**(2+mu_low)*Ric_d[1,2]:+.2e}, "
          f"r^3*R_ruru={r**3*Riem_d[1,0,1,0]:+.6f} (-2M={-2*M_fn(u0,th0):+.6f}), "
          f"Ric_uu_err(d=0)={err_uu:.2e}, Ric_uu_err(d!=0)={d_diff:.2e}")

assert rth_d_vals[1] < rth_d_vals[0] / 3.5 and rth_d_vals[2] < rth_d_vals[1] / 3.5
assert errs_uu[1] < errs_uu[0] / 3.5 and errs_uu[2] < errs_uu[1] / 3.5
# Verify O(r^{-mu_low}) decay (4^{-0.3} ~ 0.6598 per 4x radius increase) when d != 0 + exact Ric_{r theta}=0 shift
ratio_d = d_diffs[2] / d_diffs[1]
assert abs(ratio_d - (4.0 ** (-mu_low))) < 0.05
print(f"  Low-z0 (mu=0.3) Ric_uu residual decay ratio (r=200 -> 800) = {ratio_d:.4f} vs 4^(-0.3) = {4.0**(-mu_low):.4f}")

from numpy.polynomial.legendre import Legendre
mu_t = math.cos(0.85)
for l in [2, 3, 4]:
    P_l = Legendre.basis(l).convert(kind=np.polynomial.Polynomial)
    dP = P_l.deriv(1); ddP = P_l.deriv(2)
    one_m_mu2 = np.polynomial.Polynomial([1.0, 0.0, -1.0])
    mu_poly = np.polynomial.Polynomial([0.0, 1.0])
    c_poly = one_m_mu2 * ddP - mu_poly * dP + 0.5 * l * (l + 1) * P_l
    s_div = -one_m_mu2 * c_poly.deriv(1) + 2.0 * mu_poly * c_poly
    divdiv_poly = -s_div.deriv(1)
    expected_poly = 0.5 * (l - 1) * l * (l + 1) * (l + 2) * P_l
    assert abs(divdiv_poly(mu_t) - expected_poly(mu_t)) < 1e-12
print("  Spherical identity div div(delta_0^* d S) = ((l-1)l(l+1)(l+2)/2) S verified to <1e-12 for l=2,3,4.")

mu_gl, w_gl = np.polynomial.legendre.leggauss(64)
for chi in [0.1, 0.4]:
    a3 = 1.0 / ((math.cosh(chi) + mu_gl * math.sinh(chi)) ** 3)
    I0 = 0.5 * np.sum(w_gl * a3)
    I1 = 0.5 * np.sum(w_gl * mu_gl * a3)
    assert abs(I0 - math.cosh(chi)) < 1e-13 and abs(I1 - (-math.sinh(chi))) < 1e-13
print("  Boosted-Kerr Bondi 4-momentum integrals (cosh(chi), -sinh(chi)) verified to <1e-13.")
print("  PASS")


# ============================================================================
# CHECK 4: Intermediate-Shell Stationary L_b(0)-Inversion Weight Inequalities
# ============================================================================
section("4. Intermediate-shell stationary L_b(0)-inversion exponent inequalities (Theorems 1 & 2)")

def verify_shell_exponents(label, m_base, lam_target, eta_B, kappa_prime, nu_p, eps_ind, alpha_theta):
    """
    Verify all 4 RHS terms of hat_L_b(0) u_1 against t_*^{-lam_target - eta} r^{p_1 - 2}
    at BOTH r = O(1) and r = 2 * t_*^{1 - theta}, with non-indicial weight p_2 in (p_1, p).
    """
    delta = lam_target - m_base
    assert 0.0 < delta < 0.25
    assert m_base < kappa_prime < lam_target
    p = lam_target - 1.0
    # Choose theta in (0, 0.5) so theta * (delta - (kappa_prime - m_base)) < 0.5 * (1 - theta) * nu_p
    gap_k = delta - (kappa_prime - m_base)
    theta = min(0.25, 0.4 * nu_p / (nu_p + 2.0 * gap_k))
    eta_star = min(0.5 * (1.0 - theta) * nu_p, theta * eta_B, (1.0 - theta) * eps_ind, theta * (1.0 - delta))
    sigma = min(0.2 * eta_star, 0.4 * delta)
    eta = 0.2 * eta_star
    p1 = p - sigma
    p2 = p - 0.5 * sigma
    assert p1 > m_base - 1.0 and p1 < p2 < p < 3.0 < 4.0

    # Term 1a: Nonlinear Q(h) ~ t_*^{-2 kappa'} r^{2 kappa' - 4}
    e_nl_r1 = lam_target + eta - 2.0 * kappa_prime
    e_nl_rho = e_nl_r1 + (1.0 - theta) * (2.0 * kappa_prime - 2.0 - p1)
    # Term 1b: Gauge mod delta^* theta_tot ~ t_*^{-alpha_theta} r^{alpha_theta - 3}
    e_th_r1 = lam_target + eta - alpha_theta
    e_th_rho = e_th_r1 + (1.0 - theta) * (alpha_theta - 1.0 - p1)
    # Term 2: Time derivative (L_b - hat_L_b) h ~ t_*^{-kappa' - 1} r^{kappa' - 2}
    e_dt_r1 = lam_target + eta - kappa_prime - 1.0
    e_dt_rho = e_dt_r1 + (1.0 - theta) * (kappa_prime - p1)
    # Term 3: Commutator [hat_L_b, chi_1] on r ~ rho = t_*^{1 - theta}:
    #   3a) h_err ~ t_*^{-kappa'} r^{kappa' - 1 - nu_p}
    e_c1 = (lam_target + eta - kappa_prime) + (1.0 - theta) * (kappa_prime - 1.0 - nu_p - p1)
    #   3b) O(t_*^{-1} R^{p + eta_B})
    e_c2 = eta + (1.0 - theta) * sigma - theta * eta_B
    #   3c) O(t_*^{-lam_target} r^{p - eps_ind})
    e_c3 = eta + (1.0 - theta) * sigma - (1.0 - theta) * eps_ind

    exps = [e_nl_r1, e_nl_rho, e_th_r1, e_th_rho, e_dt_r1, e_dt_rho, e_c1, e_c2, e_c3]
    max_exp = max(exps)
    assert max_exp < -1e-9, f"{label}: failed with max_exp={max_exp}, exps={exps}"
    return max_exp, theta, p2

n_cases = 0
worst_exp = -np.inf
for e in [0.1, 0.5, 0.9]:
    for gamma in [0.02, 0.15, 0.40]:
        _, l11, l12 = indicial_roots_s(1, gamma, e)
        _, l22, l23 = indicial_roots_s(2, gamma, e)
        _, l33, l34 = indicial_roots_s(3, gamma, e)
        eps_ind = min(l33 - 3.0, l22 - 2.0, 0.05) * 0.5
        for nu_p in [1e-4, 0.05, 0.5]:
            # Case 1: Theorem 2 (Thm 13.1, m_base=2, lam_target=l22, alpha_theta=4.0)
            mx, _, _ = verify_shell_exponents("Thm2", 2.0, l22, l12 - l22, 2.0 + 0.5 * eps_ind, nu_p, eps_ind, 4.0)
            worst_exp = max(worst_exp, mx); n_cases += 1
            # Case 2: Theorem 1 general (Thm 13.5, m_base=3, lam_target=l33, alpha_theta=4.0 already enough!)
            mx, _, _ = verify_shell_exponents("Thm1", 3.0, l33, l23 - l33, 3.0 + 0.5 * eps_ind, nu_p, eps_ind, 4.0)
            worst_exp = max(worst_exp, mx); n_cases += 1
            # Case 3: Theorem 1 parity-even (S_3^{mem}=0, m_base=3, lam_target=l23, eta_B=4.0-l23? No: next root is -3 => 4.0 - l23!)
            # Note: at R->0, next root after -l23+1 is -3 (growth R^3), so eta_B = 3.0 - (l23 - 1.0) = 4.0 - l23 > 0.75!
            mx, _, _ = verify_shell_exponents("Thm1-even", 3.0, l23, 4.0 - l23, 3.0 + 0.5 * eps_ind, nu_p, eps_ind, 4.0)
            worst_exp = max(worst_exp, mx); n_cases += 1

print(f"  Verified all 9 endpoint exponent bounds across {n_cases} parameter tuples (including tiny nu_+ = 1e-4).")
print(f"  Worst (largest) t_*-exponent ratio across all {n_cases} cases = {worst_exp:.3e} (< 0 strictly).")
print("  Confirmed open intervals (1, lam_{s2,2}-1), (2, lam_{s3,3}-1), (lam_{s3,3}-1, lam_{s2,3}-1) are indicial-root-free.")
print("  PASS")


# ============================================================================
# CHECK 5: Exact Kerr Debye-Hertz Reconstruction & Spin-Weighted Memory Projections
# ============================================================================
section("5. Exact Kerr Debye-Hertz reconstruction (M=1, a=0.7), scri^+ radiation field & l=2,3 projections")

# [A] Exact 2D bivariate Taylor-jet verification on rapidly rotating Kerr (M=1, a=0.7)
D_JET = 4

class Jet:
    def __init__(self, c):
        self.c = np.asarray(c, dtype=complex)
    @staticmethod
    def const(v):
        c = np.zeros((D_JET + 1, D_JET + 1), dtype=complex); c[0, 0] = v; return Jet(c)
    @staticmethod
    def var(v, axis):
        c = np.zeros((D_JET + 1, D_JET + 1), dtype=complex); c[0, 0] = v
        if axis == 0: c[1, 0] = 1.0
        else: c[0, 1] = 1.0
        return Jet(c)
    def __add__(self, o): return Jet(self.c + (o.c if isinstance(o, Jet) else Jet.const(o).c))
    def __radd__(self, o): return self + o
    def __sub__(self, o): return Jet(self.c - (o.c if isinstance(o, Jet) else Jet.const(o).c))
    def __rsub__(self, o): return Jet.const(o) - self
    def __neg__(self): return Jet(-self.c)
    def __mul__(self, o):
        if not isinstance(o, Jet): return Jet(self.c * o)
        out = np.zeros((D_JET + 1, D_JET + 1), dtype=complex)
        for i in range(D_JET + 1):
            for j in range(D_JET + 1 - i):
                if self.c[i, j] == 0: continue
                for k in range(D_JET + 1 - i - j):
                    for l in range(D_JET + 1 - i - j - k):
                        out[i + k, j + l] += self.c[i, j] * o.c[k, l]
        return Jet(out)
    def __rmul__(self, o): return self * o
    def inv(self):
        a0 = self.c[0, 0]
        u = Jet(self.c / a0); u.c[0, 0] = 0.0
        res = Jet.const(1.0); term = Jet.const(1.0)
        for _ in range(1, D_JET + 1):
            term = -(term * u); res = res + term
        return Jet(res.c / a0)
    def __truediv__(self, o): return Jet(self.c / o) if not isinstance(o, Jet) else self * o.inv()
    def __rtruediv__(self, o): return Jet.const(o) * self.inv()
    def deriv(self, axis):
        out = np.zeros((D_JET + 1, D_JET + 1), dtype=complex)
        if axis == 0:
            for i in range(1, D_JET + 1):
                for j in range(D_JET + 1 - i): out[i - 1, j] = i * self.c[i, j]
        else:
            for i in range(D_JET + 1):
                for j in range(1, D_JET + 1 - i): out[i, j - 1] = j * self.c[i, j]
        return Jet(out)
    def conj(self): return Jet(np.conj(self.c))
    def real(self): return Jet(np.real(self.c))
    def val(self): return self.c[0, 0]

def jet_sin_cos(th0):
    s0, c0 = math.sin(th0), math.cos(th0)
    cs = np.zeros((D_JET + 1, D_JET + 1), dtype=complex)
    cc = np.zeros((D_JET + 1, D_JET + 1), dtype=complex)
    for k in range(D_JET + 1):
        f = math.factorial(k)
        cs[0, k] = [s0, c0, -s0, -c0][k % 4] / f
        cc[0, k] = [c0, -s0, -c0, s0][k % 4] / f
    return Jet(cs), Jet(cc)

def jet_mat_inv(A):
    n = len(A)
    M = [[A[i][j] for j in range(n)] + [Jet.const(1.0 if i == j else 0.0) for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col].val()))
        M[col], M[piv] = M[piv], M[col]
        inv_p = M[col][col].inv()
        M[col] = [x * inv_p for x in M[col]]
        for r in range(n):
            if r != col and np.any(M[r][col].c != 0):
                fac = M[r][col]
                M[r] = [M[r][c] - fac * M[col][c] for c in range(2 * n)]
    return [[M[i][n + j] for j in range(n)] for i in range(n)]

def D_coord_stat(J, mu):
    if mu == 1: return J.deriv(0)
    if mu == 2: return J.deriv(1)
    return Jet.const(0.0)

M_bh, a_bh = 1.0, 0.7
r0_k, th0_k = 4.2, 1.1
rJ = Jet.var(r0_k, 0)
sJ, cJ = jet_sin_cos(th0_k)
Sig = rJ * rJ + (a_bh * a_bh) * (cJ * cJ)
Del = rJ * rJ - 2.0 * M_bh * rJ + a_bh * a_bh

g_kerr = [[Jet.const(0.0) for _ in range(4)] for _ in range(4)]
g_kerr[0][0] = -(Jet.const(1.0) - (2.0 * M_bh * rJ) / Sig)
g_kerr[0][3] = g_kerr[3][0] = -(2.0 * M_bh * a_bh * rJ * (sJ * sJ)) / Sig
g_kerr[1][1] = Sig / Del
g_kerr[2][2] = Sig
g_kerr[3][3] = (rJ * rJ + a_bh * a_bh + (2.0 * M_bh * a_bh * a_bh * rJ * (sJ * sJ)) / Sig) * (sJ * sJ)
ginv_kerr = jet_mat_inv(g_kerr)

dg_k = [[[D_coord_stat(g_kerr[m][n], k) for n in range(4)] for m in range(4)] for k in range(4)]
Gam_k = [[[Jet.const(0.0) for _ in range(4)] for _ in range(4)] for _ in range(4)]
for l_i in range(4):
    for m_i in range(4):
        for n_i in range(4):
            s = Jet.const(0.0)
            for k_i in range(4):
                s = s + ginv_kerr[l_i][k_i] * (dg_k[m_i][n_i][k_i] + dg_k[n_i][m_i][k_i] - dg_k[k_i][m_i][n_i])
            Gam_k[l_i][m_i][n_i] = s * 0.5

def compute_lin_ricci_kerr(h):
    nh = [[[D_coord_stat(h[m][n], k) for n in range(4)] for m in range(4)] for k in range(4)]
    for k in range(4):
        for m in range(4):
            for n in range(4):
                s = nh[k][m][n]
                for p in range(4):
                    s = s - Gam_k[p][k][m] * h[p][n] - Gam_k[p][k][n] * h[m][p]
                nh[k][m][n] = s
    dG = [[[Jet.const(0.0) for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for l_i in range(4):
        for m in range(4):
            for n in range(4):
                s = Jet.const(0.0)
                for k in range(4):
                    s = s + ginv_kerr[l_i][k] * (nh[m][n][k] + nh[n][m][k] - nh[k][m][n])
                dG[l_i][m][n] = s * 0.5
    dRic = np.zeros((4, 4), dtype=complex)
    for m in range(4):
        for n in range(4):
            val = 0.0 + 0.0j
            for l_i in range(4):
                t1 = D_coord_stat(dG[l_i][m][n], l_i).val()
                for p in range(4):
                    t1 += (Gam_k[l_i][l_i][p].val() * dG[p][m][n].val()
                           - Gam_k[p][l_i][m].val() * dG[l_i][p][n].val()
                           - Gam_k[p][l_i][n].val() * dG[l_i][m][p].val())
                t2 = D_coord_stat(dG[l_i][m][l_i], n).val()
                for p in range(4):
                    t2 += (Gam_k[l_i][n][p].val() * dG[p][m][l_i].val()
                           - Gam_k[p][n][m].val() * dG[l_i][p][l_i].val()
                           - Gam_k[p][n][l_i].val() * dG[l_i][m][p].val())
                val += t1 - t2
            dRic[m, n] = val
    return dRic

rhob_k = rJ + (1j * a_bh) * cJ
kappa1_k = rJ - (1j * a_bh) * cJ
n_up_k = [(rJ * rJ + a_bh * a_bh) / (2.0 * Sig), (-Del) / (2.0 * Sig), Jet.const(0.0), Jet.const(a_bh) / (2.0 * Sig)]
m_up_k = [(1j * a_bh * sJ) / (math.sqrt(2.0) * rhob_k), Jet.const(0.0),
          Jet.const(1.0) / (math.sqrt(2.0) * rhob_k), (1j / sJ) / (math.sqrt(2.0) * rhob_k)]
mb_up_k = [x.conj() for x in m_up_k]
n_lo_k = [sum((g_kerr[a][b] * n_up_k[b] for b in range(4)), Jet.const(0.0)) for a in range(4)]
mb_lo_k = [sum((g_kerr[a][b] * mb_up_k[b] for b in range(4)), Jet.const(0.0)) for a in range(4)]

# Static s=+2 Teukolsky solution chi_0 = sin^2(th) on Kerr => Phi = kappa_1^4 * sin^2(th)
Phi_k = (kappa1_k * kappa1_k * kappa1_k * kappa1_k) * (sJ * sJ)
B_k = [[mb_lo_k[a] * n_lo_k[b] - n_lo_k[a] * mb_lo_k[b] for b in range(4)] for a in range(4)]
Bu_k = [[sum((ginv_kerr[d][e] * B_k[a][e] for e in range(4)), Jet.const(0.0)) for d in range(4)] for a in range(4)]
U_k = [-D_coord_stat(kappa1_k, d) / kappa1_k for d in range(4)]
W_k = [Jet.const(0.0) for _ in range(4)]
for a_i in range(4):
    s = Jet.const(0.0)
    for d_i in range(4):
        PBu = Phi_k * Bu_k[a_i][d_i]
        s = s + D_coord_stat(PBu, d_i) + (4.0 * U_k[d_i]) * PBu
        for e_i in range(4):
            s = s + Gam_k[d_i][d_i][e_i] * (Phi_k * Bu_k[a_i][e_i]) - Gam_k[e_i][d_i][a_i] * (Phi_k * Bu_k[e_i][d_i])
    W_k[a_i] = s
nB_k = [[[Jet.const(0.0) for _ in range(4)] for _ in range(4)] for _ in range(4)]
for d_i in range(4):
    for b_i in range(4):
        for c_i in range(4):
            s = D_coord_stat(B_k[b_i][c_i], d_i)
            for e_i in range(4):
                s = s - Gam_k[e_i][d_i][b_i] * B_k[e_i][c_i] - Gam_k[e_i][d_i][c_i] * B_k[b_i][e_i]
            nB_k[d_i][b_i][c_i] = s
V_k = [[[W_k[a_i] * B_k[b_i][c_i] + sum(((Phi_k * Bu_k[a_i][d_i]) * nB_k[d_i][b_i][c_i] for d_i in range(4)), Jet.const(0.0))
         for c_i in range(4)] for b_i in range(4)] for a_i in range(4)]
gf_k = [[Jet.const(0.0) for _ in range(4)] for _ in range(4)]
for a_i in range(4):
    for b_i in range(4):
        s = Jet.const(0.0)
        for e_i in range(4):
            for c_i in range(4):
                t = D_coord_stat(V_k[a_i][b_i][c_i], e_i)
                for k_i in range(4):
                    t = (t - Gam_k[k_i][e_i][a_i] * V_k[k_i][b_i][c_i]
                           - Gam_k[k_i][e_i][b_i] * V_k[a_i][k_i][c_i]
                           - Gam_k[k_i][e_i][c_i] * V_k[a_i][b_i][k_i])
                s = s + ginv_kerr[c_i][e_i] * t
        gf_k[a_i][b_i] = s
gf_sym = [[(gf_k[a_i][b_i] + gf_k[b_i][a_i]) * 0.5 for b_i in range(4)] for a_i in range(4)]
h_kerr_re = [[gf_sym[a_i][b_i].real() for b_i in range(4)] for a_i in range(4)]
h_kerr_im = [[(gf_sym[a_i][b_i] * (-1j)).real() for b_i in range(4)] for a_i in range(4)]
dRic_re = compute_lin_ricci_kerr(h_kerr_re)
dRic_im = compute_lin_ricci_kerr(h_kerr_im)
norm_hk = max(abs(h_kerr_re[i][j].val()) for i in range(4) for j in range(4))
err_re = np.max(np.abs(dRic_re))
err_im = np.max(np.abs(dRic_im))
assert err_re / norm_hk < 1e-13 and err_im / norm_hk < 1e-13
print(f"  [A] Exact Kerr (M={M_bh}, a={a_bh}) Debye-Hertz reconstruction D_g Ric(Re(S_0^dag(kappa_1^4 chi_0))) = 0:")
print(f"      ||h|| = {norm_hk:.3e}, ||D_g Ric(Re)|| = {err_re:.3e}, ||D_g Ric(Im)|| = {err_im:.3e}")

# [B] Exact scri^+ radiation field of S_0^dag(r^4 chi_0) in (u, r, th, ph): r * gfrak_{mm} -> d_u^2 alpha(u, omega)
def mink_g_u(u, r, th, ph):
    s = math.sin(th)
    g = np.zeros((4, 4)); g[0, 0] = -1.0; g[0, 1] = g[1, 0] = -1.0; g[2, 2] = r * r; g[3, 3] = r * r * s * s
    return g

def mink_tetrad_u(u, r, th, ph):
    s = math.sin(th)
    l = np.array([0.0, 1.0, 0.0, 0.0], dtype=complex)
    n = np.array([1.0, -0.5, 0.0, 0.0], dtype=complex)
    m = np.array([0.0, 0.0, 1.0, 1j / s], dtype=complex) / (math.sqrt(2.0) * r)
    return l, n, m, np.conj(m)

def mink_christoffel_u(x):
    u, r, th, ph = x; s = math.sin(th); c = math.cos(th)
    g = mink_g_u(*x); ginv = np.linalg.inv(g); Gam = np.zeros((4, 4, 4))
    Gam[0, 2, 2] = r; Gam[0, 3, 3] = r * s * s
    Gam[1, 2, 2] = -r; Gam[1, 3, 3] = -r * s * s
    Gam[2, 1, 2] = Gam[2, 2, 1] = 1.0 / r; Gam[2, 3, 3] = -s * c
    Gam[3, 1, 3] = Gam[3, 3, 1] = 1.0 / r; Gam[3, 2, 3] = Gam[3, 3, 2] = c / s
    return g, ginv, Gam

def eval_gfrak_mink_u(x, Phi_fn, h=1e-3):
    def H_mixed(y):
        g = mink_g_u(*y); ginv = np.linalg.inv(g)
        _, n, _, mb = mink_tetrad_u(*y)
        B = np.outer(g @ mb, g @ n) - np.outer(g @ n, g @ mb)
        Z = np.einsum("ab,cd->abcd", B, B)
        return Phi_fn(y) * np.einsum("de,aebc->adbc", ginv, Z)
    def V_tensor(y):
        _, _, Gam = mink_christoffel_u(y)
        Hm = H_mixed(y)
        divH = np.zeros((4, 4, 4), dtype=complex)
        for d in range(3):
            e = np.zeros(4); e[d] = h
            dH = (-H_mixed(y + 2 * e) + 8 * H_mixed(y + e) - 8 * H_mixed(y - e) + H_mixed(y - 2 * e)) / (12 * h)
            divH += dH[:, d, :, :]
        divH += np.einsum("dde,aebc->abc", Gam, Hm) - np.einsum("eda,edbc->abc", Gam, Hm)
        divH -= np.einsum("edb,adec->abc", Gam, Hm) + np.einsum("edc,adbe->abc", Gam, Hm)
        U = np.array([0.0, -1.0 / y[1], 0.0, 0.0])
        divH += 4.0 * np.einsum("d,adbc->abc", U, Hm)
        return divH
    _, ginv, Gam = mink_christoffel_u(x)
    V0 = V_tensor(x)
    dV = np.zeros((4, 4, 4, 4), dtype=complex)
    for e_i in range(3):
        e = np.zeros(4); e[e_i] = h
        dV[e_i] = (-V_tensor(x + 2 * e) + 8 * V_tensor(x + e) - 8 * V_tensor(x - e) + V_tensor(x - 2 * e)) / (12 * h)
    nabV = (dV - np.einsum("kea,kbc->eabc", Gam, V0)
               - np.einsum("keb,akc->eabc", Gam, V0)
               - np.einsum("kec,abk->eabc", Gam, V0))
    res = np.einsum("ec,eabc->ab", ginv, nabV)
    return 0.5 * (res + res.T)

f_rad = lambda u: math.exp(-u * u)
fpp_rad = lambda u: (4.0 * u * u - 2.0) * math.exp(-u * u)
Phi_rad = lambda y: (f_rad(y[0]) / y[1]) * (math.sin(y[2]) ** 2)
u_rad, th_rad = 0.3, 1.1
pred_rad = fpp_rad(u_rad) * (math.sin(th_rad) ** 2)
x_rad = np.array([u_rad, 800.0, th_rad, 0.0])
gf_rad = eval_gfrak_mink_u(x_rad, Phi_rad)
_, n_r, m_r, mb_r = mink_tetrad_u(*x_rad)
rad_ratio = float(np.real((800.0 * (m_r @ gf_rad @ m_r)) / pred_rad))
assert abs(rad_ratio - 1.0) < 2e-3
assert (abs(mb_r @ gf_rad @ mb_r) < 1e-12 and abs(m_r @ gf_rad @ mb_r) < 1e-12
        and abs(n_r @ gf_rad @ n_r) < 1e-12 and abs(m_r @ gf_rad @ n_r) < 1e-12)
print(f"  [B] Exact scri^+ ORG radiation field at r=800: (r*gfrak_mm)/(d_u^2 alpha) = {rad_ratio:.6f} (g_mbmb=g_mmb=g_nn=g_mn=0 to <1e-12)")

# [C] Exact spin-weighted spherical harmonic projections <|+2Y20|^2, Y20> and <+2Y20 * conj(+2Y33), Y3,-3>
mu_q, w_q = np.polynomial.legendre.leggauss(64)
s_q = np.sqrt(1.0 - mu_q * mu_q)
Y20_s2 = math.sqrt(15.0 / (32.0 * math.pi)) * (1.0 - mu_q * mu_q)
Y33_s2 = math.sqrt(21.0 / (128.0 * math.pi)) * s_q * ((1.0 - mu_q) ** 2)
Y20_s0 = math.sqrt(5.0 / (16.0 * math.pi)) * (3.0 * mu_q * mu_q - 1.0)
Y3m3_s0 = math.sqrt(35.0 / (64.0 * math.pi)) * (s_q ** 3)
proj_l2 = 2.0 * math.pi * np.sum(w_q * (Y20_s2 ** 2) * Y20_s0)
proj_l3 = 2.0 * math.pi * np.sum(w_q * Y20_s2 * Y33_s2 * Y3m3_s0)
exact_l2 = -math.sqrt(5.0 / math.pi) / 7.0
exact_l3 = 5.0 / (12.0 * math.sqrt(math.pi))
assert abs(proj_l2 - exact_l2) < 1e-14 and abs(proj_l3 - exact_l3) < 1e-14

# Verify exact flat-space compactly supported outgoing (T_2) and (T_3) solutions:
#   psi_2 = g(r-t)/r^5, psi_3 = g'(r-t)/r^5 - 3 g(r-t)/r^6
def check_T_ell(ell, psi_fn, t0=0.4, r0=1.8, h=1e-3):
    val = psi_fn(t0, r0)
    pt = (-psi_fn(t0 + 2 * h, r0) + 8 * psi_fn(t0 + h, r0) - 8 * psi_fn(t0 - h, r0) + psi_fn(t0 - 2 * h, r0)) / (12 * h)
    pr = (-psi_fn(t0, r0 + 2 * h) + 8 * psi_fn(t0, r0 + h) - 8 * psi_fn(t0, r0 - h) + psi_fn(t0, r0 - 2 * h)) / (12 * h)
    ptt = (-psi_fn(t0 + 2 * h, r0) + 16 * psi_fn(t0 + h, r0) - 30 * val + 16 * psi_fn(t0 - h, r0) - psi_fn(t0 - 2 * h, r0)) / (12 * h * h)
    prr = (-psi_fn(t0, r0 + 2 * h) + 16 * psi_fn(t0, r0 + h) - 30 * val + 16 * psi_fn(t0, r0 - h) - psi_fn(t0, r0 - 2 * h)) / (12 * h * h)
    return abs(ptt - prr - (6.0 / r0) * pr + (4.0 / r0) * pt + ((ell - 2) * (ell + 3) / (r0 * r0)) * val)

g_bump = lambda s: math.exp(-((s - 1.4) ** 2))
gp_bump = lambda s: -2.0 * (s - 1.4) * math.exp(-((s - 1.4) ** 2))
res_T2 = check_T_ell(2, lambda t, r: g_bump(r - t) / (r ** 5))
res_T3 = check_T_ell(3, lambda t, r: gp_bump(r - t) / (r ** 5) - 3.0 * g_bump(r - t) / (r ** 6))
assert res_T2 < 1e-10 and res_T3 < 1e-10
print("  [C] Exact spin-weighted harmonic memory projections & outgoing Teukolsky modes:")
print(f"      <|+2Y20|^2, Y20>          = {proj_l2:+.10f} vs -sqrt(5/pi)/7 = {exact_l2:+.10f} (err={abs(proj_l2-exact_l2):.2e})")
print(f"      <+2Y20*conj(+2Y33), Y3,-3>= {proj_l3:+.10f} vs 5/(12*sqrt(pi))= {exact_l3:+.10f} (err={abs(proj_l3-exact_l3):.2e})")
print(f"      Flat outgoing Teukolsky residuals: |(T_2) psi_2| = {res_T2:.2e}, |(T_3) psi_3| = {res_T3:.2e}")
print("  PASS")


# ============================================================================
# CHECK 6: Direct 1+1D Time-Domain Hyperbolic PDE Evolution of Hintz's Gauge Operator
# ============================================================================
section("6. Direct 1+1D time-domain PDE evolution of Hintz's bar_Box^Ups_{bar E^Ups} omega = 0 (l = 2, 3)")

def evolve_gauge_pde(l, gamma, e, T_max=260.0, dr=0.15):
    R_max = T_max + 25.0
    N = int(math.ceil(R_max / dr))
    r = (np.arange(N) + 0.5) * dr
    omega_dr = math.sqrt(4.0 + 4.0 * (l + 1.0) * (l + 2.0))
    dt = min(0.35, 1.8 / omega_dr) * dr
    n_steps = int(math.ceil(T_max / dt))

    M0, S1, M1, M2 = gauge_ode_matrices_raw(l, gamma, e)
    P, Pinv = eigenbasis_P(l)
    Sp = gamma * (Pinv @ S1 @ P)
    y_mem = Pinv @ np.array([1.0, 1.0 - l * (l + 1.0), 2.0])
    src_amp = 2.0 * (np.eye(3) + Sp) @ y_mem

    def pulse(s):
        out = np.zeros_like(s)
        mask = (s > 1.0) & (s < 5.0)
        z = (s[mask] - 1.0) / 4.0
        out[mask] = (630.0 / 4.0) * ((z * (1.0 - z)) ** 4)
        return out

    r_cut = 1.0 - np.exp(-((r / 2.0) ** 6))
    u = np.zeros((3, N))
    v = np.zeros((3, N))
    par = np.array([(-1) ** l, (-1) ** (l + 1), (-1) ** l], dtype=float)
    ks = np.array([l - 1.0, float(l), l + 1.0])
    cent = ks * (ks + 1.0)
    inv_r = 1.0 / r
    inv_r2 = inv_r * inv_r
    c_12 = 2.0 * gamma / (2.0 * l + 1.0)
    c_21 = 2.0 * e * gamma * l
    c_23 = 2.0 * e * gamma * (l + 1.0)

    def rhs(t, u, v):
        ur = np.empty_like(u)
        urr = np.empty_like(u)
        ur[:, 1:-1] = (u[:, 2:] - u[:, :-2]) / (2.0 * dr)
        urr[:, 1:-1] = (u[:, 2:] - 2.0 * u[:, 1:-1] + u[:, :-2]) / (dr * dr)
        ug = par * u[:, 0]
        ur[:, 0] = (u[:, 1] - ug) / (2.0 * dr)
        urr[:, 0] = (u[:, 1] - 2.0 * u[:, 0] + ug) / (dr * dr)
        ur[:, -1] = (u[:, -1] - u[:, -2]) / dr
        urr[:, -1] = 0.0
        p = pulse(t - r) * r_cut
        a = np.empty_like(u)
        a[0] = (urr[0] - cent[0] * inv_r2 * u[0] - 2.0 * gamma * inv_r * v[0]
                - c_12 * inv_r * (ur[1] + l * inv_r * u[1]) + src_amp[0] * p)
        a[1] = (urr[1] - cent[1] * inv_r2 * u[1] - 2.0 * (2.0 - e) * gamma * inv_r * v[1]
                - c_21 * inv_r * (ur[0] - l * inv_r * u[0]) + c_23 * inv_r * (ur[2] + (l + 1.0) * inv_r * u[2])
                + src_amp[1] * p)
        a[2] = (urr[2] - cent[2] * inv_r2 * u[2] - 2.0 * gamma * inv_r * v[2]
                + c_12 * inv_r * (ur[1] - (l + 1.0) * inv_r * u[1]) + src_amp[2] * p)
        return v, a

    idx_obs = np.argmin(np.abs(r - 4.0))
    r_obs = r[idx_obs]
    ts, y_obs = [], []
    t = 0.0
    sample_every = max(1, int(round(2.0 / dt)))
    for step in range(n_steps):
        if step % sample_every == 0 and t > 60.0:
            ts.append(t)
            y_obs.append(u[:, idx_obs] / r_obs)
        k1u, k1v = rhs(t, u, v)
        k2u, k2v = rhs(t + 0.5 * dt, u + 0.5 * dt * k1u, v + 0.5 * dt * k1v)
        k3u, k3v = rhs(t + 0.5 * dt, u + 0.5 * dt * k2u, v + 0.5 * dt * k2v)
        k4u, k4v = rhs(t + dt, u + dt * k3u, v + dt * k3v)
        u += (dt / 6.0) * (k1u + 2.0 * k2u + 2.0 * k3u + k4u)
        v += (dt / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        t += dt
    return np.array(ts), np.array(y_obs), r_obs

gamma_pde, e_pde = 0.40, 0.80
for l in [2, 3]:
    lams, modes, C_raw, C_hat, _, y_mem = solve_ode_connection(l, gamma_pde, e_pde)
    ts, y_obs, r_obs = evolve_gauge_pde(l, gamma_pde, e_pde, T_max=260.0, dr=0.15)
    t_eff = ts - r_obs - 3.0
    R_eff = r_obs / t_eff

    m1 = np.array([eval_frobenius(lams[0], modes[0], R)[0] for R in R_eff])
    m2 = np.array([eval_frobenius(lams[1], modes[1], R)[0] for R in R_eff])
    m3 = np.array([eval_frobenius(lams[2], modes[2], R)[0] for R in R_eff])

    mask = t_eff > 90.0
    A_rows, b_rows = [], []
    for idx in np.where(mask)[0]:
        R = R_eff[idx]
        w = np.array([R ** (-lams[0]), R ** (-lams[1]), R ** (-lams[2])])
        for comp in range(3):
            A_rows.append([w[comp] * m1[idx, comp], w[comp] * m2[idx, comp], w[comp] * m3[idx, comp]])
            b_rows.append(w[comp] * y_obs[idx, comp])
    C_fit, *_ = np.linalg.lstsq(np.array(A_rows), np.array(b_rows), rcond=None)
    rel_errs = [abs(C_fit[j] - C_raw[j]) / abs(C_raw[j]) for j in range(3)]

    res2_pde = y_obs[:, 1] - C_raw[0] * m1[:, 1] - C_raw[2] * m3[:, 1]
    series_factor2 = m2[:, 1] / (R_eff ** lams[1])
    pure_pow2 = res2_pde / series_factor2
    i2 = len(t_eff) - 1; i1 = int(0.6 * i2)
    lam2_pde = -math.log(abs(pure_pow2[i2] / pure_pow2[i1])) / math.log(t_eff[i2] / t_eff[i1])

    assert max(rel_errs) < 5e-3
    assert abs(lam2_pde - lams[1]) < 5e-3
    print(f"  l={l} (gamma={gamma_pde}, e={e_pde}): exact roots = ({lams[0]:.6f}, {lams[1]:.6f}, {lams[2]:.6f})")
    print(f"    ODE C_raw   = [{C_raw[0]:+.6f}, {C_raw[1]:+.6f}, {C_raw[2]:+.6f}]")
    print(f"    PDE C_fit   = [{C_fit[0]:+.6f}, {C_fit[1]:+.6f}, {C_fit[2]:+.6f}]")
    print(f"    Rel errors  = ({rel_errs[0]:.2e}, {rel_errs[1]:.2e}, {rel_errs[2]:.2e})")
    print(f"    Extracted irrational exponent lam_{l},{l} = {lam2_pde:.6f} vs exact {lams[1]:.6f} (err={abs(lam2_pde-lams[1]):.2e})")
print("  PASS")

elapsed = time.time() - t_start
print("\n" + "=" * 76)
print(f"ALL 6 VERIFICATION SUITES PASSED (runtime: {elapsed:.2f} s)")
print("=" * 76)
