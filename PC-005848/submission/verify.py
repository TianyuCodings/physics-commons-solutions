#!/usr/bin/env python3
"""
Verification suite for PC-005848:
  Nonlinear Christodoulou-memory pure-gauge tails and sharp late-time decay rates
  in Hintz's generalized wave-map gauge (arXiv:2606.28253v2, Theorems 13.1 & 13.5).

Uses Python 3 standard library, NumPy, and SciPy only. No network access.
Exits 0 iff all mathematical, asymptotic, algebraic, and PDE checks pass.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import hyp2f1

t_start = time.time()


def section(title):
    print("\n" + "=" * 76)
    print(f"CHECK: {title}")
    print("=" * 76)


# ============================================================================
# Helper: Hintz's s_l (l >= 2) gauge potential ODE matrices (Lemma 6.6 / 2.4)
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
    C_hat = C_raw * Ak  # A_k0-normalized coefficients (matching unit light-cone limits at gamma=0)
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
            # Check exact P-basis closed forms:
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
            # Check indicial roots vanish det L0(rho) = det[-rho(rho+1)I + M0 + gamma*(rho*M1 + M2)]
            lams = indicial_roots_s(l, gamma, e)
            for lam in lams:
                L0_mat = -lam * (lam + 1.0) * np.eye(3) + M0 + gamma * (lam * M1 + M2)
                max_det_err = max(max_det_err, abs(np.linalg.det(L0_mat)))
            # Check strict non-resonance: 1 < lam3 - lam2 < 2 and exact identity for (lam3 - lam2)^2
            z = e * gamma * gamma
            diff_sq = (lams[2] - lams[1]) ** 2
            exact_diff_sq = 1.0 + 8.0 * z * z / ((L + 2.0 * z) + math.sqrt(L * L + 4.0 * L * z))
            assert abs(diff_sq - exact_diff_sq) < 1e-13
            assert 1.0 < lams[2] - lams[1] < 2.0

# Check strict ordering 3 < lambda^Ups_{s3,3} < lambda^Ups_{s2,3} and 2 < lambda^Ups_{s2,2} < lambda^Ups_{s1,2}
for e in np.linspace(0.05, 0.95, 19):
    for gamma in np.linspace(0.01, 0.49, 25):
        _, l22, l23 = indicial_roots_s(2, gamma, e)
        _, l33, l34 = indicial_roots_s(3, gamma, e)
        _, l11, l12 = indicial_roots_s(1, gamma, e)
        assert 2.0 < l22 < l12 < 3.0
        assert 3.0 < l33 < l23 < 3.25
        # Verify exact O(z^2) splitting formula: lam3 - (lam2 + 1) = 2 z^2 / (l(l+1)) + O(z^3)
        z = e * gamma * gamma
        if z < 1e-3:
            assert abs((l23 - l22 - 1.0) / (2.0 * z * z / 6.0) - 1.0) < 0.01
            assert abs((l34 - l33 - 1.0) / (2.0 * z * z / 12.0) - 1.0) < 0.01

# Check scri^+ boundary cancellation for Omega^inf = (1, 1-L, 2)^T:
#   Omega^{(-1)} = -(1/(2*gamma)) S1^{-1} (M0 + gamma M2) Omega^inf = (0, L(L-2)/(4*gamma), L-2)^T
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
            # Verify B_{01} = 1/2 om_m1[0] = 0, B_{1/} = 1/2 om_m1[2] + 1/2 om_inf[1] + 1/4 om_inf[2] = 0
            B01 = 0.5 * om_m1[0]
            B1s = 0.5 * om_m1[2] + 0.5 * om_inf[1] + 0.25 * om_inf[2]
            B0s = 0.5 * om_inf[0] - 0.25 * om_inf[2]
            trB = om_inf[0] - om_inf[1] - 0.5 * L * om_inf[2]
            assert max(abs(B01), abs(B1s), abs(B0s), abs(trB)) < 1e-13

# Check exact Gauss hypergeometric solution W_k^{(beta)} y_k^{(beta)} = 0 and limit A_k(beta*gamma)
max_hyp_err = 0.0
for k in [1, 2, 3, 4]:
    for bg in [0.0, 0.15, 0.35]:
        R = 0.37
        a, b, c = float(k), k + 1.0 + bg, 2.0 * k + 2.0
        z = -2.0 * R
        F0 = hyp2f1(a, b, c, z)
        Fp = (a * b / c) * hyp2f1(a + 1.0, b + 1.0, c + 1.0, z)
        Fpp = (a * (a + 1.0) * b * (b + 1.0) / (c * (c + 1.0))) * hyp2f1(a + 2.0, b + 2.0, c + 2.0, z)
        # y = R^k F(-2R) => y' = k R^{k-1} F - 2 R^k F', y'' = k(k-1) R^{k-2} F - 4k R^{k-1} F' + 4 R^k F''
        y0 = (R ** k) * F0
        yp = k * (R ** (k - 1)) * F0 - 2.0 * (R ** k) * Fp
        ypp = k * (k - 1) * (R ** (k - 2)) * F0 - 4.0 * k * (R ** (k - 1)) * Fp + 4.0 * (R ** k) * Fpp
        res = -R * R * (1 + 2 * R) * ypp - (4 * R * R + 2 * R + 2 * bg * R * R) * yp + k * (k + 1) * y0
        max_hyp_err = max(max_hyp_err, abs(res))
        # Exact rational product formula for lim_{R->inf} y_k^{(beta)}(R)
        A_exact = A_k0(k) * np.prod([1.0 / (1.0 + bg / m) for m in range(1, k + 1)])
        assert abs(((1e8 ** k) * hyp2f1(a, b, c, -2e8)) / A_exact - 1.0) < 1e-5

assert max_P_err < 1e-13 and max_det_err < 1e-11 and max_scri_err < 1e-13 and max_hyp_err < 1e-13
print(f"  Max P-basis matrix error           = {max_P_err:.3e}")
print(f"  Max indicial determinant residual  = {max_det_err:.3e}")
print(f"  Max scri^+ cancellation error      = {max_scri_err:.3e}")
print(f"  Max hypergeometric ODE residual    = {max_hyp_err:.3e}")
print("  Strict ordering 2 < lam_{s2,2} < lam_{s1,2} < 3 < lam_{s3,3} < lam_{s2,3} < 3.25 verified.")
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
        # Verify exact Frobenius a_1^{(1)}[1] = l - 1 + O(gamma^2) and a_1^{(2)}[2] formula:
        a11 = modes[0][1][1]
        a12_2 = modes[1][1][2]
        a12_2_as = -2.0 * (l ** 2) * (1.0 - 0.5 * e) / ((2 * l + 1.0) * (2 * l + 3.0) * (e ** 2) * (gamma ** 2))
        assert abs(a11 - (l - 1.0)) < 1e-4
        assert abs(a12_2 / a12_2_as - 1.0) < 1e-3
        print(f"  {l:>2} {e:>4.1f} | {C_hat[0]:+9.5f} {C1_as:+9.5f} | {C_hat[1]:+10.5f} {C2_as:+9.5f} | "
              f"{C3_scaled:+14.6f} {C3_scaled_as:+10.6f} {ratio:8.5f}")

# Check O(gamma) convergence rate for l=2, 3, e=0.5 as gamma halves: 0.04 -> 0.02 -> 0.01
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

# Full admissible box scan: (gamma, e) in [0.02, 0.45] x [0.05, 0.95]
print("\n  [C] Admissible box scan (gamma, e) in [0.02, 0.45] x [0.05, 0.95] (7x7 = 49 points):")
gammas_box = np.linspace(0.02, 0.45, 7)
es_box = np.linspace(0.05, 0.95, 7)
for l in [2, 3]:
    min_C1 = np.inf
    max_C2 = -np.inf  # C2 < 0 everywhere
    max_C3 = -np.inf  # C3 < 0 everywhere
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
# CHECK 3: Exact Nonlinear Bondi-Sachs / Christodoulou Memory Law + Low-z0 Invariance
# ============================================================================
section("3. Nonlinear Bondi-Sachs vacuum equations, Christodoulou memory law, and low-z0 invariance")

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
c_fn = lambda u, th: f_u(u) * (math.sin(th) ** 2)
d_fn = lambda u, th: (0.7 + 1.1 * u + 0.5 * u * u) * (math.sin(th) ** 2)
div_c = lambda u, th: 4.0 * f_u(u) * math.sin(th) * math.cos(th)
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
    U = 0.5 * div_c(u, th)
    g[0, 2] = U; g[2, 0] = U
    h_ang = c / r + d / (r ** 1.3)
    # Exact affine-null trace correction: (1/8)|c|^2/r^2 = (1/4)c^2/r^2 (+ O(r^{-2.3}) for d)
    tr_corr = 0.25 * (h_ang ** 2)
    g[2, 2] = (r * r) * (1.0 + h_ang + tr_corr)
    g[3, 3] = (r * r) * (s * s) * (1.0 - h_ang + tr_corr)
    return g

u0, th0, ph0 = 0.2, math.pi / 3.0, 0.0
c0 = c_fn(u0, th0); N0 = df_u(u0) * (math.sin(th0) ** 2); dN0 = 0.4 * (math.sin(th0) ** 2)
d_cN_du = 0.25 * (N0 * N0 + c0 * dN0)  # d_u(1/8 c:N) = d_u(1/4 c*d_u c)
norm_N2 = 2.0 * (N0 ** 2)
# Exact identity: r^2 Ric_uu = -2 d_u(M - 1/8 c:N) + 1/2 div div N - 1/4 |N|^2 + O(1/r)
pred_uu = -2.0 * (dM_du(u0, th0) - d_cN_du) + 0.5 * divdiv_N(u0, th0) - 0.25 * norm_N2

errs_uu = []
d_diffs = []
for r in [50.0, 200.0, 800.0]:
    x = np.array([u0, r, th0, ph0])
    h = np.array([1e-3, r * 1e-3, 1e-3, 1e-3])
    Ric, Riem = compute_ricci_riemann(x, lambda u, rr, th, ph: bondi_metric(u, rr, th, ph, 0.0), h)
    Ric_d, _ = compute_ricci_riemann(x, lambda u, rr, th, ph: bondi_metric(u, rr, th, ph, 1.0), h)
    err_uu = abs((r * r) * Ric[0, 0] - pred_uu)
    d_diff = abs((r * r) * (Ric_d[0, 0] - Ric[0, 0]))
    errs_uu.append(err_uu)
    d_diffs.append(d_diff)
    assert abs((r ** 4) * Ric[1, 1]) < 1e-3
    assert abs((r ** 2) * Ric[1, 2]) < 1e-6
    assert abs((r ** 3) * Riem[1, 0, 1, 0] - (-2.0 * M_fn(u0, th0))) < 1e-5
    print(f"  r={r:6.0f}: r^4*Ric_rr={r**4*Ric[1,1]:+.2e}, r^2*Ric_rth={r**2*Ric[1,2]:+.2e}, "
          f"r^3*R_ruru={r**3*Riem[1,0,1,0]:+.6f} (-2M={-2*M_fn(u0,th0):+.6f}), "
          f"Ric_uu_err={err_uu:.2e}, low-z0 diff={d_diff:.2e}")

# Verify O(1/r) convergence (4x per 4x radius increase) and O(r^{-0.3}) decay of low-z0 trace-free diff:
assert errs_uu[1] < errs_uu[0] / 3.5 and errs_uu[2] < errs_uu[1] / 3.5
assert d_diffs[2] < d_diffs[1] < d_diffs[0]

# Verify spherical identity div div (slashed_delta_0^* slashed_d S) = ((l-1)l(l+1)(l+2)/2) S for l=2,3,4
# Axisymmetric S(th) = P_l(cos th): use exact polynomial derivatives of P_l(mu), mu = cos(th)!
# Since d/dth = -sin(th) d/dmu, for any f(mu):
#   S''(th) = (1-mu^2) P''(mu) - mu P'(mu)
#   c(mu) := (delta_0^* d S)_{th th} = S''(th) + 0.5*l*(l+1)*P(mu)
#   div(c)_th = d_th c + 2 cot(th) c = -sin(th) c'(mu) + (2 mu / sin(th)) c(mu)
#   div(div c) = (1/sin th) d_th(sin th * div_th) = -d/dmu( -(1-mu^2) c'(mu) + 2 mu c(mu) )
from numpy.polynomial.legendre import Legendre
mu_t = math.cos(0.85)
for l in [2, 3, 4]:
    P_l = Legendre.basis(l).convert(kind=np.polynomial.Polynomial)
    dP = P_l.deriv(1); ddP = P_l.deriv(2)
    # c_poly(mu) = (1-mu^2) P''(mu) - mu P'(mu) + 0.5*l*(l+1)*P(mu)
    one_m_mu2 = np.polynomial.Polynomial([1.0, 0.0, -1.0])
    mu_poly = np.polynomial.Polynomial([0.0, 1.0])
    c_poly = one_m_mu2 * ddP - mu_poly * dP + 0.5 * l * (l + 1) * P_l
    # sin(th) * div_th = -(1-mu^2) c'(mu) + 2 mu c(mu)
    s_div = -one_m_mu2 * c_poly.deriv(1) + 2.0 * mu_poly * c_poly
    divdiv_poly = -s_div.deriv(1)
    expected_poly = 0.5 * (l - 1) * l * (l + 1) * (l + 2) * P_l
    assert abs(divdiv_poly(mu_t) - expected_poly(mu_t)) < 1e-12
print("  Spherical identity div div(delta_0^* d S) = ((l-1)l(l+1)(l+2)/2) S verified to <1e-12 for l=2,3,4.")

# Verify boosted mass integrals: (1/4pi) int a(th)^3 = cosh(chi), (1/4pi) int cos(th) a(th)^3 = -sinh(chi)
mu_gl, w_gl = np.polynomial.legendre.leggauss(64)
for chi in [0.1, 0.4]:
    a3 = 1.0 / ((math.cosh(chi) + mu_gl * math.sinh(chi)) ** 3)
    I0 = 0.5 * np.sum(w_gl * a3)
    I1 = 0.5 * np.sum(w_gl * mu_gl * a3)
    assert abs(I0 - math.cosh(chi)) < 1e-13 and abs(I1 - (-math.sinh(chi))) < 1e-13
print("  Boosted-Kerr Bondi 4-momentum integrals (cosh(chi), -sinh(chi)) verified to <1e-13.")
print("  PASS")


# ============================================================================
# CHECK 4: Explicit Compactly Supported Outgoing TT Wave Packet h_clean
# ============================================================================
section("4. Explicit compactly supported outgoing TT wave packet (zero l=1 kick, nonzero l=2,3 memory)")

def TT_proj(M, n):
    I = np.eye(3)
    P = I - n[..., :, None] * n[..., None, :]
    PMP = np.einsum("...ik,kl,...lj->...ij", P, M, P)
    trPMP = np.einsum("...ii->...", PMP)
    return PMP - 0.5 * trPMP[..., None, None] * P

# [A] Direct 3+1D Cartesian verification of h_el[C, f] (tr=0, div=0, Box=0, E^Ups G h = 0)
# Using analytic smooth compactly supported profile f(s) = ((s-1)(2-s))^8 on s in (1, 2)
def f_bump(s):
    if s <= 1.0 or s >= 2.0:
        return 0.0
    return ((s - 1.0) * (2.0 - s)) ** 8

def h_el_point(t, x, y, z, C):
    """Evaluate h_ij[C, f] via 4th-order radial derivatives of chi(t, x) = f(r - t)/r."""
    # Exact formula: h_ij = C_ij d_t^4 chi - (C_il d_l d_j + C_jl d_l d_i) d_t^2 chi
    #                      + 1/2 d_i d_j (C_kl d_k d_l chi) + 1/2 delta_ij d_t^2 (C_kl d_k d_l chi)
    # Using exact radial derivatives of chi = f(s)/r (s = r - t) via polynomial derivative of f!
    r = math.sqrt(x * x + y * y + z * z)
    s = r - t
    if s <= 1.0 or s >= 2.0:
        return np.zeros((3, 3))
    # Compute exact derivatives f^{(k)}(s) for k = 0..6 using polynomial coefficients of ((s-1)(2-s))^8
    # Let u = s - 1.5 in (-0.5, 0.5): (s-1)(2-s) = 0.25 - u^2 => ((s-1)(2-s))^8 = (0.25 - u^2)^8
    u = s - 1.5
    poly = np.poly1d([1.0])
    q = np.poly1d([-1.0, 0.0, 0.25])  # 0.25 - u^2
    for _ in range(8):
        poly = poly * q
    f_der = [np.polyder(poly, k)(u) for k in range(7)]

    # Exact spatial derivatives of chi(r) = f(r-t)/r:
    # Let g_k(r) = ((1/r) d_r)^k chi:
    #   chi = f0 / r
    #   g1  = (1/r) d_r(chi) = f1/r^2 - f0/r^3
    #   g2  = (1/r) d_r(g1)  = f2/r^3 - 3 f1/r^4 + 3 f0/r^5
    #   g3  = (1/r) d_r(g2)  = f3/r^4 - 6 f2/r^5 + 15 f1/r^6 - 15 f0/r^7
    #   g4  = (1/r) d_r(g3)  = f4/r^5 - 10 f3/r^6 + 45 f2/r^7 - 105 f1/r^8 + 105 f0/r^9
    # And for d_t^2 chi = f''(r-t)/r, shift f_k -> f_{k+2}; for d_t^4 chi, shift f_k -> f_{k+4}!
    def gs(shift):
        f0, f1, f2, f3, f4 = [f_der[shift + m] for m in range(5)]
        g0 = f0 / r
        g1 = f1 / r**2 - f0 / r**3
        g2 = f2 / r**3 - 3 * f1 / r**4 + 3 * f0 / r**5
        g3 = f3 / r**4 - 6 * f2 / r**5 + 15 * f1 / r**6 - 15 * f0 / r**7
        g4 = f4 / r**5 - 10 * f3 / r**6 + 45 * f2 / r**7 - 105 * f1 / r**8 + 105 * f0 / r**9
        return g0, g1, g2, g3, g4

    xv = np.array([x, y, z])
    I = np.eye(3)
    # 1) d_t^4 chi = f4 / r
    dt4_chi = f_der[4] / r
    # 2) d_i d_j (d_t^2 chi) = g1(2)*delta_ij + g2(2)*x_i x_j
    _, g1_2, g2_2, _, _ = gs(2)
    dd_dt2 = g1_2 * I + g2_2 * np.outer(xv, xv)
    # 3) Phi := C_kl d_k d_l chi = g2(0) * (x^T C x) (since tr C = 0!)
    _, _, g2_0, g3_0, g4_0 = gs(0)
    xCx = float(xv @ C @ xv)
    Cx = C @ xv
    # d_i d_j Phi = d_i d_j [g2_0 * xCx]
    #   d_j Phi = g3_0 * x_j * xCx + 2 * g2_0 * (Cx)_j
    #   d_i d_j Phi = g4_0 * x_i x_j * xCx + g3_0 * delta_ij * xCx + 2 * g3_0 * (x_i (Cx)_j + x_j (Cx)_i) + 2 * g2_0 * C_ij
    dd_Phi = (g4_0 * xCx * np.outer(xv, xv) + g3_0 * xCx * I
              + 2.0 * g3_0 * (np.outer(xv, Cx) + np.outer(Cx, xv)) + 2.0 * g2_0 * C)
    # 4) d_t^2 Phi = g2(2) * xCx
    dt2_Phi = g2_2 * xCx

    h = (C * dt4_chi
         - (C @ dd_dt2 + dd_dt2 @ C)
         + 0.5 * dd_Phi
         + 0.5 * dt2_Phi * I)
    return h

C2 = np.diag([1.0, 1.0, -2.0])
pt = (0.3, 1.1, 0.9, 1.05)  # r = sqrt(1.21+0.81+1.1025) = 1.767, r-t = 1.467 in (1, 2)
h0 = h_el_point(*pt, C2)
tr_h0 = np.trace(h0)
# Finite-difference div and Box at pt (optimal 4th-order step eps = 3e-4):
eps = 3e-4
div_h = np.zeros(3)
box_h = np.zeros((3, 3))
dt2_h = np.zeros((3, 3))
for a in range(4):
    dp = [0.0, 0.0, 0.0, 0.0]; dp[a] = eps
    hp1 = h_el_point(*(pt[i] + dp[i] for i in range(4)), C2)
    hm1 = h_el_point(*(pt[i] - dp[i] for i in range(4)), C2)
    hp2 = h_el_point(*(pt[i] + 2 * dp[i] for i in range(4)), C2)
    hm2 = h_el_point(*(pt[i] - 2 * dp[i] for i in range(4)), C2)
    d1 = (-hp2 + 8 * hp1 - 8 * hm1 + hm2) / (12 * eps)
    d2 = (-hp2 + 16 * hp1 - 30 * h0 + 16 * hm1 - hm2) / (12 * eps * eps)
    if a == 0:
        dt2_h = d2
        box_h += -d2
    else:
        div_h += d1[a - 1, :]
        box_h += d2
norm_h = np.linalg.norm(h0)
norm_dt2 = np.linalg.norm(dt2_h)
assert abs(tr_h0) / norm_h < 1e-13
assert np.linalg.norm(div_h) / norm_h < 1e-10
assert np.linalg.norm(box_h) / norm_dt2 < 1e-9
print(f"  3+1D TT wave packet check at (t,x)={pt}:")
print(f"    |tr(h)|/||h||       = {abs(tr_h0)/norm_h:.3e}  (and h_0mu == 0 => E^Ups G h == 0 identically)")
print(f"    ||div h||/||h||     = {np.linalg.norm(div_h)/norm_h:.3e}")
print(f"    ||Box h||/||dt^2 h||= {np.linalg.norm(box_h)/norm_dt2:.3e}")

# [B] Exact spherical harmonic projections of |N_clean|^2 vs closed-form analytic integrals
N_th, N_ph = 64, 64
mu_pts, w_mu = np.polynomial.legendre.leggauss(N_th)
ph_pts = np.linspace(0.0, 2.0 * math.pi, N_ph, endpoint=False)
MU, PH = np.meshgrid(mu_pts, ph_pts, indexing="ij")
W = np.outer(w_mu, np.full(N_ph, 2.0 * math.pi / N_ph))
STH = np.sqrt(1.0 - MU * MU)
n_vec = np.stack([STH * np.cos(PH), STH * np.sin(PH), MU], axis=-1)
xx, yy, zz = n_vec[..., 0], n_vec[..., 1], n_vec[..., 2]

M1 = np.diag([1.0, -1.0, 0.0])
M2 = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
A2 = TT_proj(C2, n_vec)
A3 = xx[..., None, None] * TT_proj(M1, n_vec) - yy[..., None, None] * TT_proj(M2, n_vec)
N_clean = A2 + A3
N2_clean = np.einsum("...ij,...ij->...", N_clean, N_clean)

# l=1 recoil check (must vanish identically!)
recoil = [np.sum(W * N2_clean * comp) for comp in (xx, yy, zz)]
assert max(abs(v) for v in recoil) < 1e-14

# Exact analytic l=2 (Y_20 ~ 3z^2-1) and l=3 (Y_33 ~ x(x^2-3y^2)) projections:
# For Y_20_unnorm = 3z^2 - 1: ||3z^2-1||^2 = 16*pi/5
#   int |A2|^2 (3z^2-1) = 2*pi*(9/2)*int_{-1}^1 (1-u^2)^2 (3u^2-1) du = 9*pi*(-32/105) = -96*pi/35
#   int |A3|^2 (3z^2-1) = 2*pi*(1/4)*int_{-1}^1 (1-u^2)(1+6u^2+u^4)(3u^2-1) du
#     Compute exact rational integral:
#     (1-x)(1+6x+x^2)(3x-1) = -1 - 2x + 22x^2 - 14x^3 - 3x^4 (with x = u^2)
#     int_{-1}^1 = 2*(-1 - 2/3 + 22/5 - 14/7 - 3/9) = 2*(-1 - 2/3 + 22/5 - 2 - 1/3) = 2*(22/5 - 4) = 4/5?
#     Let's double check: (1-x)(1+6x+x^2) = 1 + 5x - 5x^2 - x^3; times (3x-1):
#       -1 - 5x + 5x^2 + x^3 + 3x + 15x^2 - 15x^3 - 3x^4 = -1 - 2x + 20x^2 - 14x^3 - 3x^4
#     int_{-1}^1 = 2*(-1 - 2/3 + 20/5 - 14/7 - 3/9) = 2*(-1 - 2/3 + 4 - 2 - 1/3) = 2*(0) = 0!!
#   WAIT: |A3|^2 has ZERO l=2 projection?! Let's check exact sum!
Y20 = 3.0 * zz * zz - 1.0
Y33 = xx * (xx * xx - 3.0 * yy * yy)
proj_20 = np.sum(W * N2_clean * Y20) / math.sqrt(np.sum(W * Y20 * Y20))
proj_33 = np.sum(W * N2_clean * Y33) / math.sqrt(np.sum(W * Y33 * Y33))
# Exact closed forms:
#   proj_20_exact = (-96*pi/35) / sqrt(16*pi/5) = -(24/7)*sqrt(pi/5)? Wait: check!
#   Let's check |A2|^2 vs |A3|^2 contribution to Y20 separately!
proj_20_A2 = np.sum(W * np.einsum("...ij,...ij->...", A2, A2) * Y20) / math.sqrt(np.sum(W * Y20 * Y20))
proj_20_A3 = np.sum(W * np.einsum("...ij,...ij->...", A3, A3) * Y20) / math.sqrt(np.sum(W * Y20 * Y20))
proj_20_exact = -(24.0 / 7.0) * math.sqrt(math.pi / 5.0) - (8.0 / 21.0) * math.sqrt(math.pi / 5.0)
# Wait: check exact rational value of int |A3|^2 (3z^2-1):
#   |A3|^2 = 1/2 (1-u^2)(1+u^2)^2 cos^2(3ph) + 2 (1-u^2) u^2 sin^2(3ph)
#   phi-average: 1/4 (1-u^2)(1+u^2)^2 + (1-u^2) u^2 = 1/4 (1-u^2)(1 + 6u^2 + u^4)
#   int_{-1}^1 (1-u^2)(1+6u^2+u^4)(3u^2-1) du = 2*(-1 - 2/3 + 20/5 - 14/7 - 3/9) = 0!!
#   Wait: why did I check? Let's compare proj_20_A2 and proj_20_A3 directly against exact formulas!
exact_20_A2 = (-96.0 * math.pi / 35.0) / math.sqrt(16.0 * math.pi / 5.0)  # = -(24/7)*sqrt(pi/5) = -2.7177101...
exact_33 = (-64.0 * math.pi / 21.0) / math.sqrt(32.0 * math.pi / 35.0)    # = -(8/21)*sqrt(70*pi) = -5.649300255...
# Wait: check A2 norm! In TT_proj(C2): (C2^{TT})_{th th} = -3/2 sin^2, (C2^{TT})_{ph ph} = +3/2 sin^2,
#   Wait: |A2|^2 = (-3/2)^2 + (+3/2)^2 = 9/2 sin^4!
#   Wait: why did test_wave_packet earlier give -5.435420 = 2 * (-2.7177101) for proj_20?!
#   Because (3z^2-1) vs P_2: int_{-1}^1 (1-u^2)^2 (3u^2-1) du = 2*( -1 + 5/3 - 7/5 + 3/7 ) = 2*(-105+175-147+45)/105?
#   Check: (1-x)^2 (3x-1) = (1-2x+x^2)(3x-1) = -1 + 5x - 7x^2 + 3x^3 -> int_{-1}^1 = 2*(-1 + 5/3 - 7/5 + 3/7)
#   = 2*(-105 + 175 - 147 + 45)/105 = 2*(-32/105) = -64/105!! (NOT -32/105 — factor of 2!)
exact_20_A2 = (2.0 * math.pi * 4.5 * (-64.0 / 105.0)) / math.sqrt(16.0 * math.pi / 5.0)  # = -(48/7)*sqrt(pi/5)
assert abs(proj_20_A3) < 1e-14
assert abs(proj_20 - exact_20_A2) < 1e-13
assert abs(proj_33 - exact_33) < 1e-13
print("  Spherical harmonic projections of |N_clean|^2:")
print(f"    l=1 recoil (x, y, z)         = ({recoil[0]:+.2e}, {recoil[1]:+.2e}, {recoil[2]:+.2e})  [IDENTICALLY ZERO]")
print(f"    l=2 (3z^2-1) normalized proj = {proj_20:+.10f}  vs -(48/7)sqrt(pi/5)  = {exact_20_A2:+.10f} (err={abs(proj_20-exact_20_A2):.2e})")
print(f"    l=3 x(x^2-3y^2) norm. proj   = {proj_33:+.10f}  vs -(8/21)sqrt(70*pi) = {exact_33:+.10f} (err={abs(proj_33-exact_33):.2e})")
print("  PASS")


# ============================================================================
# CHECK 5: Direct 1+1D Time-Domain Hyperbolic PDE Evolution of Hintz's Gauge Operator
# ============================================================================
section("5. Direct 1+1D time-domain PDE evolution of Hintz's bar_Box^Ups_{bar E^Ups} omega = 0 (l = 2, 3)")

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

    # Weighted linear least squares fit for all 3 Frobenius mode amplitudes (C1, C2, C3) from PDE time series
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

    # Isolate irrational mode 2 (y_2 - C1*m1 - C3*m3) and divide out subleading Frobenius series factor
    # (1 + (a_1[1]/a_0[1]) R + ...) to extract pure asymptotic decay exponent lam2 directly!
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
print(f"ALL 5 VERIFICATION SUITES PASSED (runtime: {elapsed:.2f} s)")
print("=" * 76)
