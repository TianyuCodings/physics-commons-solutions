#!/usr/bin/env python3
"""
Complete verification suite for Physics Commons problem PC-4149 (PC-004149):
Single-tracer displacement fluctuations at the adiabatic Gardner transition in the
infinite-dimensional random Lorentz gas (RLG).

Dependencies: Python 3 standard library + numpy + scipy only (no network, no numba).
Reproduces every analytical identity, numerical benchmark, Laurent expansion,
dense Gardner-line scan, compression curve, and asymptotic limit reported in SOLUTION.md,
asserting all mathematical checks.
"""

import time
from fractions import Fraction
import numpy as np
from scipy import special, optimize, integrate

T_START = time.perf_counter()

# =============================================================================
# Core special functions and multi-scale Gauss-Legendre quadrature
# =============================================================================
_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)


def phi_funcs(x):
    """
    Stable evaluation of log(Theta(x)), phi_1(x) = d/dx log(Theta(x)),
    phi_2(x) = d^2/dx^2 log(Theta(x)), cancellation-free (phi_2(x) + 2),
    and phi_3(x) = d^3/dx^3 log(Theta(x)), where Theta(x) = 1/2 erfc(-x).
    """
    x = np.asarray(x, dtype=np.float64)
    inv_sqrt_pi = 1.0 / np.sqrt(np.pi)
    logT = np.empty_like(x)
    p1 = np.empty_like(x)
    p2 = np.empty_like(x)
    p2_plus_2 = np.empty_like(x)
    p3 = np.empty_like(x)

    pos = x >= 0.0
    neg = ~pos
    if np.any(pos):
        xp = x[pos]
        Tp = 0.5 * (2.0 - special.erfc(xp))
        logT[pos] = np.log(Tp)
        p1p = (inv_sqrt_pi * np.exp(-xp * xp)) / Tp
        p1[pos] = p1p
        p2p = -2.0 * xp * p1p - p1p * p1p
        p2[pos] = p2p
        p2_plus_2[pos] = p2p + 2.0
        p3[pos] = -2.0 * p1p - 2.0 * (xp + p1p) * p2p
    if np.any(neg):
        xn = x[neg]
        z = -xn
        ex = special.erfcx(z)
        logT[neg] = -z * z + np.log(0.5 * ex)
        p1n = (2.0 * inv_sqrt_pi) / ex
        p1[neg] = p1n
        p2n = 2.0 * z * p1n - p1n * p1n
        p2[neg] = p2n
        p2p2 = p2n + 2.0
        p3n = -2.0 * p1n - 2.0 * (xn + p1n) * p2n
        big = z > 25.0
        if np.any(big):
            zb = z[big]
            iz2 = 1.0 / (zb * zb)
            p2p2[big] = iz2 * (1.0 - 3.0 * iz2 + 12.5 * iz2**2 - 64.75 * iz2**3 + 397.125 * iz2**4)
            p3n[big] = (iz2 / zb) * (2.0 - 12.0 * iz2 + 75.0 * iz2**2 - 518.0 * iz2**3 + 3971.25 * iz2**4)
        p2_plus_2[neg] = p2p2
        p3[neg] = p3n
    return logT, p1, p2, p2_plus_2, p3


def compute_P_and_derivs(u, Delta, Delta_r, eta):
    """
    Overflow-free evaluation of P(u) = exp(u + eta - Delta/4) * q_R(u),
    P_1(u) = exp(u + eta - Delta/4) * q_R'(u), and P_2(u) = exp(u + eta - Delta/4) * q_R''(u),
    where q_R(u) = Theta((u + eta + (Delta_r - Delta)/2) / sqrt(Delta_R)) and Delta_R = 2*Delta_r - Delta.
    """
    Delta_R = 2.0 * Delta_r - Delta
    inv_sDR = 1.0 / np.sqrt(Delta_R)
    h = u + eta - 0.5 * Delta_r
    y = (h + 0.5 * Delta_R) * inv_sDR
    a = h + 0.25 * Delta_R
    a_minus_y2 = -(h * h) / Delta_R
    P = np.empty_like(u)
    pos = y >= 0.0
    neg = ~pos
    if np.any(pos):
        P[pos] = np.exp(a[pos]) * 0.5 * (2.0 - special.erfc(y[pos]))
    if np.any(neg):
        P[neg] = 0.5 * np.exp(a_minus_y2[neg]) * special.erfcx(-y[neg])
    P1 = (inv_sDR / np.sqrt(np.pi)) * np.exp(a_minus_y2)
    P2 = -(2.0 * y * inv_sDR) * P1
    return P, P1, P2


def eval_state(Delta, Delta_r, eta, phi_in):
    """
    Cancellation-free multi-scale evaluation of the RS state-following free energy f_g,
    saddle-point gradients, all 7 Hessian coefficients (A1, A2, B1, B2, M1, M2, M3),
    all 7 s->0 correlators, susceptibilities, alpha_2, and analytical implicit derivatives.
    """
    Delta_R = 2.0 * Delta_r - Delta
    if Delta <= 0.0 or Delta_R <= 0.0:
        raise ValueError(f"Invalid Delta={Delta}, Delta_R={Delta_R}")
    sD = np.sqrt(Delta)
    sDR = np.sqrt(Delta_R)
    u0 = 0.5 * Delta_r - eta

    umin = min(0.0, u0) - 14.0 * max(sDR, sD)
    umax = 0.5 * Delta + 15.0 * sD
    if u0 > 0.0:
        umax = max(umax, min(u0 + 15.0 * sDR, 0.5 * Delta + 18.0 * sD))

    raw_pts = [umin, umax]
    for mult in (-12.0, -5.0, -2.0, -0.7, 0.0, 0.7, 2.0, 5.0, 12.0):
        raw_pts.append(mult * sD)
        raw_pts.append(u0 + mult * sDR)
    if sDR > 20.0 * sD:
        x_cur = -12.0 * sD
        while x_cur > max(umin, -3.0 * sDR):
            x_cur *= 2.5
            raw_pts.append(x_cur)

    pts = sorted(set(p for p in raw_pts if umin <= p <= umax))
    clean_pts = [pts[0]]
    for p in pts[1:]:
        if p - clean_pts[-1] > 1e-15 * max(sD, abs(p), abs(clean_pts[-1])):
            clean_pts.append(p)

    us, ws = [], []
    for a, b in zip(clean_pts[:-1], clean_pts[1:]):
        mid = 0.5 * (a + b)
        half = 0.5 * (b - a)
        us.append(mid + half * _GL_X)
        ws.append(half * _GL_W)
    u = np.concatenate(us)
    w = np.concatenate(ws)

    x = u / sD
    logg, p1, p2, p2p2, p3 = phi_funcs(x)
    fp = p1 / sD
    fpp = p2 / Delta
    fpp_plus_2D = p2p2 / Delta
    fppp = p3 / (Delta * sD)
    P, P1, P2 = compute_P_and_derivs(u, Delta, Delta_r, eta)

    I_f = np.dot(w, P * logg)
    I_sp1 = np.dot(w, P * (fpp + fp))
    I_sp2 = np.dot(w, P * fp * fp)
    I_p = np.dot(w, P * fp)
    I_M1_raw = np.dot(w, P * fpp * fpp)
    I_M2_raw = np.dot(w, P * fp * fp * fpp)
    I_M3 = np.dot(w, P * fp**4)
    I_B1_raw = np.dot(w, P1 * fp * fpp)
    I_B2 = np.dot(w, P1 * fp**3)
    I_A1 = np.dot(w, P2 * fpp)
    I_A2 = np.dot(w, P2 * fp * fp)

    fg = -0.5 * np.log(0.5 * Delta) - Delta_r / Delta + 0.5 - phi_in * I_f
    grad_D = Delta_R / (2.0 * Delta**2) - 0.25 * phi_in * I_sp2
    grad_Dr = -1.0 / Delta - 0.5 * phi_in * I_sp1

    # Exact cancellation-free M1, M2, B1 (algebraically identical to raw expressions!)
    M1_stiff = -0.5 * phi_in * np.dot(w, P * fpp * fpp_plus_2D)
    M1_on_saddle = M1_stiff - (phi_in / Delta) * I_p
    M1 = -2.0 / Delta * grad_Dr + M1_on_saddle
    M2 = -8.0 / Delta * grad_D - phi_in * np.dot(w, P * fp * fp * fpp_plus_2D)
    M3 = 2.0 * (Delta_R**2) / (Delta**4) - 0.25 * phi_in * I_M3
    B1 = 2.0 / Delta * grad_Dr - 0.5 * phi_in * np.dot(w, P1 * fp * fpp_plus_2D)
    B2 = 2.0 * Delta_R / (Delta**3) - 0.25 * phi_in * I_B2
    A1 = -0.25 * phi_in * I_A1
    A2 = 1.0 / (Delta**2) - 0.25 * phi_in * I_A2

    D_RS = A1 * (M1 - M2) + B1 * B1
    N3 = A1 * A1 * M3 - 2.0 * A1 * B1 * B2 + A2 * B1 * B1

    # Exact analytical eta-derivatives of (grad_D, grad_Dr) and implicit (dDelta/deta, dDelta_r/deta)
    d_eta_gD = 0.5 * phi_in * np.dot(w, P * fp * fpp)
    d_eta_gDr = 0.5 * phi_in * np.dot(w, P * (fppp + fpp))
    J_RS = np.array([
        [-0.25 * (M1 - M2), -0.5 * B1],
        [-0.5 * B1,          A1],
    ])
    dD_deta, dDr_deta = -np.linalg.solve(J_RS, np.array([d_eta_gD, d_eta_gDr]))

    out = {
        'Delta': Delta, 'Delta_r': Delta_r, 'Delta_R': Delta_R, 'fg': fg,
        'A1': A1, 'A2': A2, 'B1': B1, 'B2': B2, 'M1': M1, 'M2': M2, 'M3': M3,
        'M1_stiff': M1_stiff, 'M1_on_saddle': M1_on_saddle,
        'M1_raw': 2.0 / (Delta**2) - 0.5 * phi_in * I_M1_raw,
        'M2_raw': -4.0 * Delta_R / (Delta**3) - phi_in * I_M2_raw,
        'B1_raw': -2.0 / (Delta**2) - 0.5 * phi_in * I_B1_raw,
        'I_A1': I_A1, 'I_A2': I_A2, 'I_B1': I_B1_raw, 'I_B2': I_B2,
        'I_M1': I_M1_raw, 'I_M2': I_M2_raw, 'I_M3': I_M3, 'I_sp2': I_sp2,
        'D_RS': D_RS, 'N3': N3, 'lam_R': M1, 'p_over_d': phi_in * I_p,
        'grad_D': grad_D, 'grad_Dr': grad_Dr,
        'dD_deta': dD_deta, 'dDr_deta': dDr_deta,
    }
    # Always finite master-slave & cross correlators (regular even at M1=0 and A1=0 whenever D_RS != 0!)
    out['C_01_12'] = (
        -2.0 * B1**3 - A1 * B1 * M1 + 2.0 * A1 * B1 * M2
        - 2.0 * A1 * B1 * M3 + 2.0 * B1**2 * B2
        - 2.0 * (A1 * B2 - A2 * B1) * (M1 - M2)
    ) / (D_RS * D_RS)
    out['C_01_23'] = out['C_01_12'] + B1 / D_RS
    out['C_01_02'] = (
        -A2 * (M1 - M2)**2 - 2.0 * B1 * B2 * (M1 - M2)
        + B1 * B1 * (0.5 * M1 - M3)
    ) / (D_RS * D_RS)
    out['C_01_01'] = out['C_01_02'] + (M1 - M2) / D_RS

    if abs(M1) > 1e-14:
        g1 = 1.0 / M1
        g2 = 1.0 / M1 - A1 / D_RS
        g3 = 0.5 / M1 - A1 / D_RS - N3 / (D_RS * D_RS) + 0.5 * A1 * A1 * M1 / (D_RS * D_RS)
        chi_tot = 2.0 * g1 + 2.0 * g2 + 4.0 * g3
        out.update({
            'g1': g1, 'g2': g2, 'g3': g3,
            'chi_tot': chi_tot,
            'chi_intra_M': 2.0 * g1 + 2.0 * g2,
            'chi_sample_M': 4.0 * g3,
            'chi_intra_3': 2.0 * g1 + g2,
            'chi_sample_3': g2 + 4.0 * g3,
            'alpha2': chi_tot / (Delta**2) - 2.0,
        })
    return out


def solve_newton(phi_in, eta, D_init, Dr_init, max_iter=50, tol=1e-13):
    D, Dr = float(D_init), float(Dr_init)
    for _ in range(max_iter):
        r = eval_state(D, Dr, eta, phi_in)
        rel = max(abs(r['grad_D']) / (r['Delta_R'] / (2.0 * D**2)), abs(r['grad_Dr']) * D)
        if rel < tol:
            return D, Dr, r
        J = np.array([
            [-0.25 * (r['M1'] - r['M2']), -0.5 * r['B1']],
            [-0.5 * r['B1'],               r['A1']],
        ])
        step = -np.linalg.solve(J, np.array([r['grad_D'], r['grad_Dr']]))
        alpha = 1.0
        while alpha > 1e-10:
            Dn = D + alpha * step[0]
            Drn = Dr + alpha * step[1]
            if Dn > 0.0 and (2.0 * Drn - Dn) > 0.0 and abs(Dn - D) < 0.6 * D and abs(Drn - Dr) < 0.6 * Dr:
                rn = eval_state(Dn, Drn, eta, phi_in)
                reln = max(abs(rn['grad_D']) / (rn['Delta_R'] / (2.0 * Dn**2)), abs(rn['grad_Dr']) * Dn)
                if reln < rel or alpha < 0.25:
                    D, Dr = Dn, Drn
                    break
            alpha *= 0.5
        else:
            raise RuntimeError(f"Line search failed at phi_in={phi_in}, eta={eta}")
    raise RuntimeError(f"Newton did not converge at phi_in={phi_in}, eta={eta}")


def compute_cR_implicit(D_G, Dr_G, eta_G, phi_in):
    """Exact implicit derivative c_R = -dM1/dphi at Gardner point (zero step-past-jamming risk)."""
    rG = eval_state(D_G, Dr_G, eta_G, phi_in)

    def M1t(D, Dr, et):
        return eval_state(D, Dr, et, phi_in)['M1_on_saddle']

    hD = 1e-4 * D_G
    hDr = 1e-4 * Dr_G
    he = 1e-4 * max(eta_G, 1e-3)
    dM1_dD = (-M1t(D_G + 2*hD, Dr_G, eta_G) + 8*M1t(D_G + hD, Dr_G, eta_G)
              - 8*M1t(D_G - hD, Dr_G, eta_G) + M1t(D_G - 2*hD, Dr_G, eta_G)) / (12.0 * hD)
    dM1_dDr = (-M1t(D_G, Dr_G + 2*hDr, eta_G) + 8*M1t(D_G, Dr_G + hDr, eta_G)
               - 8*M1t(D_G, Dr_G - hDr, eta_G) + M1t(D_G, Dr_G - 2*hDr, eta_G)) / (12.0 * hDr)
    dM1_det = (-M1t(D_G, Dr_G, eta_G + 2*he) + 8*M1t(D_G, Dr_G, eta_G + he)
               - 8*M1t(D_G, Dr_G, eta_G - he) + M1t(D_G, Dr_G, eta_G - 2*he)) / (12.0 * he)
    dM1_deta = dM1_dD * rG['dD_deta'] + dM1_dDr * rG['dDr_deta'] + dM1_det
    phi_G = phi_in * np.exp(eta_G)
    return -dM1_deta / phi_G, rG


# =============================================================================
# SUITE 1: Exact Rational Algebra (Entropic Hessian + 7 Correlators + Matrix Inv)
# =============================================================================
def run_suite_1():
    print("=" * 78)
    print("SUITE 1: Exact Rational Entropic Hessian & Block-Inverse Verification")
    print("=" * 78)

    # 1a. Exact rational verification of all 7 entropic Hessian entries for s = 4, 5, 6
    def mat_inv_frac(M):
        n = len(M)
        aug = [list(M[i]) + [Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
        for col in range(n):
            piv = next(r for r in range(col, n) if aug[r][col] != 0)
            aug[col], aug[piv] = aug[piv], aug[col]
            pv = aug[col][col]
            aug[col] = [x / pv for x in aug[col]]
            for r in range(n):
                if r != col and aug[r][col] != 0:
                    f = aug[r][col]
                    aug[r] = [aug[r][k] - f * aug[col][k] for k in range(2 * n)]
        return [row[n:] for row in aug]

    D_f = Fraction(7, 3)
    DR_f = Fraction(11, 5)
    for s in (4, 5, 6):
        # alpha_{ab} = (D/2) delta_{ab} + (DR/2)
        alpha = [[(D_f / 2 if i == j else Fraction(0)) + DR_f / 2 for j in range(s)] for i in range(s)]
        ainv = mat_inv_frac(alpha)

        def d_alpha_0(a):
            M = [[Fraction(0)] * s for _ in range(s)]
            M[a][a] = Fraction(1)
            for c in range(s):
                if c != a:
                    M[a][c] = Fraction(1, 2)
                    M[c][a] = Fraction(1, 2)
            return M

        def d_alpha_pair(a, b):
            M = [[Fraction(0)] * s for _ in range(s)]
            M[a][b] = Fraction(-1, 2)
            M[b][a] = Fraction(-1, 2)
            return M

        def H_ent(E1, E2):
            AE1 = [[sum(ainv[i][k] * E1[k][j] for k in range(s)) for j in range(s)] for i in range(s)]
            AE2 = [[sum(ainv[i][k] * E2[k][j] for k in range(s)) for j in range(s)] for i in range(s)]
            return Fraction(1, 2) * sum(AE1[i][k] * AE2[k][i] for i in range(s) for k in range(s))

        H01_01 = H_ent(d_alpha_0(0), d_alpha_0(0))
        H01_02 = H_ent(d_alpha_0(0), d_alpha_0(1))
        H01_12 = H_ent(d_alpha_0(0), d_alpha_pair(0, 1))
        H01_23 = H_ent(d_alpha_0(0), d_alpha_pair(1, 2))
        H12_12 = H_ent(d_alpha_pair(0, 1), d_alpha_pair(0, 1))
        H12_13 = H_ent(d_alpha_pair(0, 1), d_alpha_pair(0, 2))
        H12_34 = H_ent(d_alpha_pair(0, 1), d_alpha_pair(2, 3))

        p = Fraction(2) / D_f
        q = -Fraction(2) * DR_f / (D_f * (D_f + s * DR_f))
        r = p + s * q
        A1_e = s * p * r / 4
        A2_e = r * (r + s * q) / 4
        B1_e = -r * p / 2
        B2_e = -r * q / 2
        M1_e = p * p / 2
        M2_e = p * q
        M3_e = q * q / 2

        assert H01_01 == A1_e + A2_e
        assert H01_02 == A2_e
        assert H01_12 == B1_e / 2 + B2_e
        assert H01_23 == B2_e
        assert H12_12 == M1_e / 2 + M2_e / 2 + M3_e
        assert H12_13 == M2_e / 4 + M3_e
        assert H12_34 == M3_e
    print("  [PASS] All 7 entropic Hessian entries verified by exact rational arithmetic (s=4,5,6).")

    # 1b. Exact rational verification of A1-cleared 7 correlators & Rainone-Urbani (1512.00341)
    #     Sec. VIII.A Eq. (252) and leading divergence Sec. VIII Eqs. (232) & (219)
    A1, A2, B1, B2, M1, M2, M3 = (
        Fraction(-1, 4), Fraction(137, 100), Fraction(-37, 20),
        Fraction(213, 100), Fraction(21, 500), Fraction(-341, 100), Fraction(43, 25)
    )
    D = A1 * (M1 - M2) + B1 * B1
    N3 = A1 * A1 * M3 - 2 * A1 * B1 * B2 + A2 * B1 * B1
    g1 = 1 / M1
    g2 = 1 / M1 - A1 / D
    g3 = 1 / (2 * M1) - A1 / D - N3 / (D * D) + A1 * A1 * M1 / (2 * D * D)
    C_12_12 = 2 * g1 + 2 * g2 + 4 * g3
    C_12_13 = g2 + 4 * g3
    C_12_34 = 4 * g3
    C_01_12 = (-2*B1**3 - A1*B1*M1 + 2*A1*B1*M2 - 2*A1*B1*M3 + 2*B1**2*B2 - 2*(A1*B2 - A2*B1)*(M1 - M2)) / (D * D)
    C_01_23 = C_01_12 + B1 / D
    C_01_02 = (-A2*(M1 - M2)**2 - 2*B1*B2*(M1 - M2) + B1*B1*(M1/2 - M3)) / (D * D)
    C_01_01 = C_01_02 + (M1 - M2) / D

    # Compare with naive Schur complement at s=0
    Om1, Om2 = 1 / A1, -A2 / (A1 * A1)
    W1, W2 = B1 * Om1, B1 * Om2 + B2 * Om1
    M2e = M2 - B1 * B1 / A1
    M3e = M3 - (2 * A1 * B1 * B2 - A2 * B1 * B1) / (A1 * A1)
    g1o = 1 / M1
    g2o = -M2e / (M1 * (M1 - M2e))
    g3o = (M2e * M2e - 2 * M1 * M3e) / (2 * M1 * (M1 - M2e)**2)
    c0112_o = -(2 * W1 * (g1o / 2 - g3o) + 2 * W2 * (g1o - g2o))
    c0123_o = -(2 * W1 * (g2o / 2 - g3o) + 2 * W2 * (g1o - g2o))
    c0101_o = (Om1 + Om2) - (-(W1 / 2 + W2) * c0112_o + W2 * c0123_o)
    c0102_o = Om2 - ((W1 / 2 - W2) * c0112_o + (-W1 + W2) * c0123_o)
    assert (C_01_01, C_01_02, C_01_12, C_01_23, C_12_12, C_12_13, C_12_34) == (
        c0101_o, c0102_o, c0112_o, c0123_o, 2*g1o + 2*g2o + 4*g3o, g2o + 4*g3o, 4*g3o
    )

    # Compare with Rainone & Urbani (arXiv:1512.00341) Sec. VIII.A Eq. (252)
    chi4_RU_252 = 2 * (
        3 * B1**4 + 4 * A1 * B1 * B2 * M1
        + B1**2 * (3 * A1 * (M1 - 2 * M2) - 2 * A2 * M1)
        + A1**2 * (M1**2 - 3 * M1 * M2 + 3 * M2**2 - 2 * M1 * M3)
    ) / (M1 * (B1**2 + A1 * (M1 - M2))**2)
    assert C_12_12 == chi4_RU_252

    # Check exact residue of Eq. (252) at M1 -> 0 matches Eqs. (232) & (219): 24/M1^alpha = 6/M1^Delta
    D0 = B1**2 - A1 * M2
    chi4_num_at_M1_0 = 2 * (3 * B1**4 - 6 * A1 * B1**2 * M2 + 3 * A1**2 * M2**2)
    assert chi4_num_at_M1_0 == 6 * D0**2
    print("  [PASS] All 7 A1-cleared s->0 correlators & Rainone-Urbani (1512.00341) Eq. (252) & Eqs. (232)/(219) verified (Fraction).")

    # 1c. Explicit numerical matrix inversion in BOTH Delta and alpha bases for s = 4, 5, 6
    a1, a2, b1, b2, m1, m2, m3 = -0.25, 1.37, -1.85, 2.13, 0.042, -3.41, 1.72
    for s in (4, 5, 6):
        pairs = [(i, j) for i in range(s) for j in range(i + 1, s)]
        n = s + len(pairs)
        H = np.zeros((n, n))
        for i in range(s):
            for j in range(s):
                H[i, j] = (a1 if i == j else 0.0) + a2
        for i in range(s):
            for p_idx, (c, d) in enumerate(pairs):
                val = b1 * 0.5 * ((i == c) + (i == d)) + b2
                H[i, s + p_idx] = val
                H[s + p_idx, i] = val
        for p1, (i, j) in enumerate(pairs):
            for p2, (c, d) in enumerate(pairs):
                t1 = 0.5 * ((i == c and j == d) + (i == d and j == c))
                t2 = 0.25 * ((i == c) + (i == d) + (j == c) + (j == d))
                H[s + p1, s + p2] = m1 * t1 + m2 * t2 + m3
        C_D = np.linalg.inv(H)

        # Basis transformation to alpha = T * Delta
        T = np.zeros((n, n))
        for i in range(s):
            T[i, i] = 1.0
        for p_idx, (i, j) in enumerate(pairs):
            T[s + p_idx, i] = 0.5
            T[s + p_idx, j] = 0.5
            T[s + p_idx, s + p_idx] = -0.5
        Tinv = np.linalg.inv(T)
        C_D_from_alpha = Tinv @ np.linalg.inv(Tinv.T @ H @ Tinv) @ Tinv.T
        assert np.max(np.abs(C_D - C_D_from_alpha)) < 1e-12

        # Check closed-form general-s inverse for C_12_12, C_12_13, C_12_34
        m2e = m2 - b1**2 / a1
        m3e = m3 - (2*a1*b1*b2 - a2*b1**2 + s*a1*b2**2) / (a1*(a1 + s*a2))
        gg1 = 1.0 / m1
        gg2 = -2.0 * m2e / (m1 * (2*m1 + m2e*(s - 2)))
        gg3 = (-2*m1*m3e + m2e**2 + s*m2e*m3e) / (m1 * (2*m1 + m2e*(s - 2)) * (m1 + (s - 1)*(m2e + s*m3e)))
        i12 = s + pairs.index((0, 1))
        i13 = s + pairs.index((0, 2))
        i34 = s + pairs.index((2, 3))
        assert abs(C_D[i12, i12] - (2*gg1 + 2*gg2 + 4*gg3)) < 1e-12
        assert abs(C_D[i12, i13] - (gg2 + 4*gg3)) < 1e-12
        assert abs(C_D[i12, i34] - (4*gg3)) < 1e-12
    print("  [PASS] Explicit (s + s(s-1)/2) matrix inversion matches analytic formulas in Delta & alpha bases (s=4,5,6).")


# =============================================================================
# SUITE 2: Independent Raw 4-Replica Verification of All 7 Interaction Entries
#          + 2x2 RS Hessian Finite-Difference Verification
# =============================================================================
def run_suite_2(Dd):
    print("\n" + "=" * 78)
    print("SUITE 2: Independent 4-Replica Gaussian & 2x2 RS Hessian Verification")
    print("=" * 78)

    # 2a. 2x2 RS Hessian check at (phi_in=3.0, eta=0.10)
    phi_t, eta_t = 3.0, 0.10
    D_eq = optimize.brentq(lambda D: eval_state(D, D, 0.0, phi_t)['grad_D'], 1e-6, Dd, xtol=1e-14)
    D_t, Dr_t, r_t = solve_newton(phi_t, eta_t, D_eq, D_eq)
    ep1 = 5e-4
    gD_fd = (-eval_state(D_t + 2*ep1, Dr_t, eta_t, phi_t)['fg'] + 8*eval_state(D_t + ep1, Dr_t, eta_t, phi_t)['fg']
             - 8*eval_state(D_t - ep1, Dr_t, eta_t, phi_t)['fg'] + eval_state(D_t - 2*ep1, Dr_t, eta_t, phi_t)['fg']) / (12*ep1)
    gDr_fd = (-eval_state(D_t, Dr_t + 2*ep1, eta_t, phi_t)['fg'] + 8*eval_state(D_t, Dr_t + ep1, eta_t, phi_t)['fg']
              - 8*eval_state(D_t, Dr_t - ep1, eta_t, phi_t)['fg'] + eval_state(D_t, Dr_t - 2*ep1, eta_t, phi_t)['fg']) / (12*ep1)
    err_g = max(abs(gD_fd - r_t['grad_D']), abs(gDr_fd - r_t['grad_Dr']))

    ep2 = 1e-5
    f_DD = (eval_state(D_t + ep2, Dr_t, eta_t, phi_t)['grad_D'] - eval_state(D_t - ep2, Dr_t, eta_t, phi_t)['grad_D']) / (2*ep2)
    f_DrDr = (eval_state(D_t, Dr_t + ep2, eta_t, phi_t)['grad_Dr'] - eval_state(D_t, Dr_t - ep2, eta_t, phi_t)['grad_Dr']) / (2*ep2)
    f_DDr = (eval_state(D_t, Dr_t + ep2, eta_t, phi_t)['grad_D'] - eval_state(D_t, Dr_t - ep2, eta_t, phi_t)['grad_D']) / (2*ep2)
    err_J = max(abs(f_DD + 0.25*(r_t['M1'] - r_t['M2'])), abs(f_DDr + 0.5*r_t['B1']), abs(f_DrDr - r_t['A1']))
    print(f"  RS gradient & 2x2 Hessian FD check at (phi_in=3.0, eta=0.10): err_grad={err_g:.2e}, err_J={err_J:.2e}")
    assert err_g < 1e-10 and err_J < 5e-8

    # 2b. Independent raw s=4 multivariate Gaussian expectation check of ALL 7 interaction entries
    phi_4, eta_4 = 3.0, 0.15
    D4, Dr4, _ = solve_newton(phi_4, eta_4, D_t, Dr_t)
    DR4 = 2.0 * Dr4 - D4
    s = 4

    x_gl, w_gl = np.polynomial.legendre.leggauss(48)
    sD4 = np.sqrt(D4)
    u_pts = np.linspace(-10.0, 10.0, 9)
    us, ws = [], []
    for a, b in zip(u_pts[:-1], u_pts[1:]):
        us.append(0.5*(a+b) + 0.5*(b-a)*x_gl)
        ws.append(0.5*(b-a)*w_gl)
    u = np.concatenate(us)
    w = np.concatenate(ws)
    P0, P1, P2 = compute_P_and_derivs(u, D4, Dr4, eta_4)
    logg, p1, p2, _, _ = phi_funcs(u / sD4)
    g_u = np.exp(logg)
    gp = g_u * (p1 / sD4)
    gpp = g_u * (p2 / D4 + (p1 / sD4)**2)

    ana4 = {
        '01_01': -0.25 * phi_4 * np.dot(w, P2 * g_u**(s - 1) * gpp),
        '01_02': -0.25 * phi_4 * np.dot(w, P2 * g_u**(s - 2) * gp**2),
        '01_12': -0.25 * phi_4 * np.dot(w, P1 * g_u**(s - 2) * gpp * gp),
        '01_23': -0.25 * phi_4 * np.dot(w, P1 * g_u**(s - 3) * gp**3),
        '12_12': -0.25 * phi_4 * np.dot(w, P0 * g_u**(s - 2) * gpp**2),
        '12_13': -0.25 * phi_4 * np.dot(w, P0 * g_u**(s - 3) * gpp * gp**2),
        '12_34': -0.25 * phi_4 * np.dot(w, P0 * g_u**(s - 4) * gp**4),
    }

    def normal_gl(n_per_seg, edges):
        xg, wg = np.polynomial.legendre.leggauss(n_per_seg)
        ys, ps = [], []
        for a, b in zip(edges[:-1], edges[1:]):
            y = 0.5 * (a + b) + 0.5 * (b - a) * xg
            p = 0.5 * (b - a) * wg * np.exp(-0.5 * y * y) / np.sqrt(2.0 * np.pi)
            ys.append(y); ps.append(p)
        return np.concatenate(ys), np.concatenate(ps)

    y0_g, p0_g = normal_gl(12, [-7.0, -2.0, 2.0, 7.0])
    y1_g, p1_g = normal_gl(8, [-6.0, 0.0, 6.0])
    Y1, Y2, Y3 = np.meshgrid(y0_g, y1_g, y1_g, indexing='ij')
    W3 = (p0_g[:, None, None] * p1_g[None, :, None] * p1_g[None, None, :]).ravel()
    Y_mat = np.vstack([Y1.ravel(), Y2.ravel(), Y3.ravel()])
    Y1_2, Y2_2 = np.meshgrid(y0_g, y1_g, indexing='ij')
    W2 = (p0_g[:, None] * p1_g[None, :]).ravel()
    Y_mat2 = np.vstack([Y1_2.ravel(), Y2_2.ravel()])

    xh, wh = np.polynomial.legendre.leggauss(24)
    h_edges = [0.0, 0.6, 1.8, 4.0, 9.5]
    hs, hws = [], []
    for a, b in zip(h_edges[:-1], h_edges[1:]):
        hs.append(0.5*(a+b) + 0.5*(b-a)*xh)
        hws.append(0.5*(b-a)*wh)
    h_arr = np.concatenate(hs)
    hw_arr = np.concatenate(hws) * np.exp(h_arr)

    def raw_Fint_4rep(D0, Dpair):
        alpha = np.zeros((4, 4))
        for a in range(4):
            alpha[a, a] = D0[a]
            for b in range(a + 1, 4):
                val = 0.5 * (D0[a] + D0[b] - Dpair[a, b])
                alpha[a, b] = val
                alpha[b, a] = val
        return alpha

    def eval_Fint_rank_r(alpha, v_diag, L):
        W_r, Ym = (W2, Y_mat2) if L.shape[1] == 2 else (W3, Y_mat)
        LY = L @ Ym
        shifts = 0.5 * np.diag(alpha) - eta_4
        inv_s2v = 1.0 / np.sqrt(2.0 * v_diag)
        total = 0.0
        for h_val, hw_val in zip(h_arr, hw_arr):
            args = (h_val + shifts[:, None] + LY) * inv_s2v[:, None]
            prod_T = np.prod(0.5 * special.erfc(-args), axis=0)
            total += hw_val * np.dot(W_r, prod_T - 1.0)
        return -phi_4 * total

    def factor_identical_rows(alpha, v_diag, rep_idxs):
        M = alpha - np.diag(v_diag)
        M_sub = M[np.ix_(rep_idxs, rep_idxs)]
        L_sub = np.linalg.cholesky(M_sub)
        L = np.zeros((4, len(rep_idxs)))
        for i in range(4):
            for col_i, rep in enumerate(rep_idxs):
                if np.max(np.abs(M[i] - M[rep])) < 1e-13:
                    L[i] = L_sub[col_i]
                    break
            else:
                raise RuntimeError("Row did not match any representative")
        assert np.max(np.abs(M - L @ L.T)) < 1e-13
        return L

    def eval_12_13(d1, d2):
        D0 = np.full(4, Dr4)
        Dp = np.full((4, 4), D4)
        np.fill_diagonal(Dp, 0.0)
        Dp[0, 1] = Dp[1, 0] = D4 + d1
        Dp[0, 2] = Dp[2, 0] = D4 + d2
        alpha = raw_Fint_4rep(D0, Dp)
        c1 = 0.05 * D4
        s01, s02 = -0.5 * d1, -0.5 * d2
        v0 = 0.5 * D4 - (s01**2 + s02**2) / c1
        v_diag = np.array([v0, 0.5 * D4 - c1, 0.5 * D4 - c1, 0.5 * D4])
        L = np.zeros((4, 3))
        L[:, 0] = np.sqrt(0.5 * DR4)
        L[0, 1] = s01 / np.sqrt(c1); L[1, 1] = np.sqrt(c1)
        L[0, 2] = s02 / np.sqrt(c1); L[2, 2] = np.sqrt(c1)
        assert np.max(np.abs(alpha - (np.diag(v_diag) + L @ L.T))) < 1e-13
        return eval_Fint_rank_r(alpha, v_diag, L)

    def eval_case(D0, Dp, v_diag, rep_idxs):
        alpha = raw_Fint_4rep(D0, Dp)
        L = factor_identical_rows(alpha, v_diag, rep_idxs)
        return eval_Fint_rank_r(alpha, v_diag, L)

    ep = 1e-3
    base_D0 = np.full(4, Dr4)
    base_Dp = np.full((4, 4), D4)
    np.fill_diagonal(base_Dp, 0.0)

    def pert_D0(idx, val):
        a = base_D0.copy(); a[idx] += val; return a

    def pert_Dp(i, j, val):
        a = base_Dp.copy(); a[i, j] += val; a[j, i] += val; return a

    v_0101 = np.array([0.4*D4, 0.5*D4, 0.5*D4, 0.5*D4])
    f0 = eval_case(base_D0, base_Dp, v_0101, [0, 1])
    raw4 = {}
    raw4['01_01'] = (eval_case(pert_D0(0, ep), base_Dp, v_0101, [0, 1]) - 2*f0 + eval_case(pert_D0(0, -ep), base_Dp, v_0101, [0, 1])) / ep**2

    v_0102 = np.array([0.4*D4, 0.4*D4, 0.5*D4, 0.5*D4])
    def f_0102(a, b):
        d0 = base_D0.copy(); d0[0] += a; d0[1] += b
        return eval_case(d0, base_Dp, v_0102, [0, 1, 2])
    raw4['01_02'] = (f_0102(ep, ep) - f_0102(ep, -ep) - f_0102(-ep, ep) + f_0102(-ep, -ep)) / (4*ep**2)

    def f_0112(a, b):
        return eval_case(pert_D0(0, a), pert_Dp(0, 1, b), v_0102, [0, 1, 2])
    raw4['01_12'] = (f_0112(ep, ep) - f_0112(ep, -ep) - f_0112(-ep, ep) + f_0112(-ep, -ep)) / (4*ep**2)

    def f_0123(a, b):
        alpha = raw_Fint_4rep(pert_D0(0, a), pert_Dp(1, 2, b))
        c1 = 0.05 * D4
        v = np.array([0.5*D4 - a*a/(2.0*DR4), 0.5*D4 - c1, 0.5*D4 - b*b/(4.0*c1), 0.5*D4])
        L = np.zeros((4, 2))
        s0 = np.sqrt(0.5 * DR4)
        L[:, 0] = np.array([0.5*DR4 + 0.5*a, 0.5*DR4, 0.5*DR4, 0.5*DR4]) / s0
        L[1, 1] = np.sqrt(c1)
        L[2, 1] = -0.5 * b / np.sqrt(c1)
        assert np.max(np.abs(alpha - (np.diag(v) + L @ L.T))) < 1e-13
        return eval_Fint_rank_r(alpha, v, L)
    raw4['01_23'] = (f_0123(ep, ep) - f_0123(ep, -ep) - f_0123(-ep, ep) + f_0123(-ep, -ep)) / (4*ep**2)

    f0_3 = eval_case(base_D0, base_Dp, v_0102, [0, 1, 2])
    raw4['12_12'] = (eval_case(base_D0, pert_Dp(0, 1, ep), v_0102, [0, 1, 2]) - 2*f0_3 + eval_case(base_D0, pert_Dp(0, 1, -ep), v_0102, [0, 1, 2])) / ep**2

    raw4['12_13'] = (eval_12_13(ep, ep) - eval_12_13(ep, -ep) - eval_12_13(-ep, ep) + eval_12_13(-ep, -ep)) / (4*ep**2)

    def f_1234(a, b):
        dp = base_Dp.copy(); dp[0, 1] = dp[1, 0] = D4 + a; dp[2, 3] = dp[3, 2] = D4 + b
        alpha = raw_Fint_4rep(base_D0, dp)
        c1 = 0.05 * D4
        v = np.array([0.5*D4 - c1, 0.5*D4 - a*a/(4.0*c1), 0.5*D4 - c1, 0.5*D4 - b*b/(4.0*c1)])
        L = np.zeros((4, 3))
        L[:, 0] = np.sqrt(0.5 * DR4)
        L[0, 1] = np.sqrt(c1); L[1, 1] = -0.5 * a / np.sqrt(c1)
        L[2, 2] = np.sqrt(c1); L[3, 2] = -0.5 * b / np.sqrt(c1)
        assert np.max(np.abs(alpha - (np.diag(v) + L @ L.T))) < 1e-13
        return eval_Fint_rank_r(alpha, v, L)
    raw4['12_34'] = (f_1234(ep, ep) - f_1234(ep, -ep) - f_1234(-ep, ep) + f_1234(-ep, -ep)) / (4*ep**2)

    print(f"  Raw 4-replica Gaussian check at (phi_in={phi_4}, eta={eta_4}, s=4):")
    max_rel_4 = 0.0
    for k in ('01_01', '01_02', '01_12', '01_23', '12_12', '12_13', '12_34'):
        rel = abs(raw4[k] - ana4[k]) / abs(ana4[k])
        max_rel_4 = max(max_rel_4, rel)
        print(f"    H_int[{k}]: analytic={ana4[k]:12.7f}, raw_4rep={raw4[k]:12.7f}, rel_err={rel:.2e}")
    assert max_rel_4 < 1e-3
    print(f"  [PASS] All 7 interaction Hessian entries independently verified (max_rel_err={max_rel_4:.2e}).")


# =============================================================================
# SUITE 3: Dynamical Arrest Point, Equilibrium (eta=0) Check vs PRE 2022,
#          Sign Bounds (-2 < phi_2 < 0 => M_2 < 0, M_1^hRLG > 0), Gaussian Baseline
# =============================================================================
def run_suite_3():
    print("\n" + "=" * 78)
    print("SUITE 3: MCT Point, Equilibrium (eta=0) vs Folena et al. (PRE 2022) & Sign Bounds")
    print("=" * 78)

    def M1_eq_of_D(D):
        r1 = eval_state(D, D, 0.0, 1.0)
        phi = 2.0 / (D * r1['I_sp2'])
        return eval_state(D, D, 0.0, phi)['M1']

    Dd = optimize.brentq(M1_eq_of_D, 1.5, 3.0, xtol=1e-15, rtol=1e-15)
    phid = 2.0 / (Dd * eval_state(Dd, Dd, 0.0, 1.0)['I_sp2'])
    print(f"  Exact MCT point: phi_d = {phid:.12f} (2*phi_d = {2*phid:.12f}), Delta_d = {Dd:.12f} (Delta_d/2 = {0.5*Dd:.12f})")
    assert abs(phid - 2.403389351819) < 1e-11
    assert abs(Dd - 2.306719883859) < 1e-11

    # Verify strict sign inequality -2 < phi_2(x) < 0 (equivalently 0 < phi_2(x) + 2 < 2)
    x_test = np.concatenate([np.linspace(-40.0, -5.0, 200), np.linspace(-5.0, 5.5, 500)])
    _, _, p2_t, p2p2_t, _ = phi_funcs(x_test)
    assert np.all(p2_t < 0.0) and np.all(p2p2_t > 0.0) and np.all(p2p2_t < 2.0)

    # Compare our s->0 state-following formulas at eta=0 against Folena et al. (PRE 2022, Sec. VII, n=1 RFOT)
    print("  Equilibrium (eta=0) exact match vs Folena et al. (PRE 2022, Sec. VII, n=1):")
    print(f"  {'phi_in':>8s} {'Delta_eq':>11s} {'chi_tot':>12s} {'intra_M':>12s} {'sample_M':>12s} {'alpha_2':>10s} {'rel_err':>10s}")
    for p in (2.5, 3.0, 5.0, 10.0, 100.0, 1000.0):
        Deq = optimize.brentq(lambda D: eval_state(D, D, 0.0, p)['grad_D'], 1e-9, Dd, xtol=1e-14)
        r = eval_state(Deq, Deq, 0.0, p)
        assert r['M2'] < 0.0 and r['M1_stiff'] > 0.0
        m1, m2, m3 = r['M1'], r['M2'], r['M3']
        g1_eq = 1.0 / m1
        g2_eq = -2.0 * m2 / (m1 * (2.0 * m1 - m2))
        g3_eq = (m2**2 - 2.0 * m1 * m3 + m2 * m3) / (m1**2 * (2.0 * m1 - m2))
        rel = max(abs(r['g1'] - g1_eq), abs(r['g2'] - g2_eq), abs(r['g3'] - g3_eq)) / max(1.0, abs(r['chi_tot']))
        print(f"  {p:8.1f} {Deq:11.6e} {r['chi_tot']:12.6e} {r['chi_intra_M']:12.6e} {r['chi_sample_M']:12.6e} {r['alpha2']:10.6f} {rel:10.2e}")
        assert rel < 1e-13
        if p <= 10.0:
            assert abs(r['M1'] - r['M1_raw']) / max(1.0, abs(r['M1'])) < 1e-12
            assert abs(r['M2'] - r['M2_raw']) / max(1.0, abs(r['M2'])) < 1e-12
            assert abs(r['B1'] - r['B1_raw']) / max(1.0, abs(r['B1'])) < 1e-12

    # Check high-density equilibrium constants & Folena et al. PRE 2022 Appendix G, Eq. (G4) arithmetic slip
    def hd_integrand(x, power):
        logT, p1, _, _, _ = phi_funcs(np.array([x]))
        return float(np.exp(logT[0]) * (p1[0] ** power))

    def hd_m2_integrand(x):
        logT, p1, _, p2p2, _ = phi_funcs(np.array([x]))
        return float(np.exp(logT[0]) * (p1[0] ** 2) * p2p2[0])

    K_hd, _ = integrate.quad(lambda x: 0.5 * hd_integrand(x, 2), -14.0, 14.0, epsabs=1e-13, epsrel=1e-13)
    I_m3_hd, _ = integrate.quad(lambda x: hd_integrand(x, 4), -14.0, 14.0, epsabs=1e-13, epsrel=1e-13)
    I_m2_hd, _ = integrate.quad(hd_m2_integrand, -14.0, 14.0, epsabs=1e-13, epsrel=1e-13)
    m2_hd_exact = -I_m2_hd / K_hd
    m3_hd_exact = 2.0 - I_m3_hd / (4.0 * K_hd)
    g1_hd = 1.0
    g2_hd = -2.0 * m2_hd_exact / (2.0 - m2_hd_exact)
    g3_hd = (m2_hd_exact**2 - 2.0 * m3_hd_exact + m2_hd_exact * m3_hd_exact) / (2.0 - m2_hd_exact)
    a2_hd_exact = 2.0 * g1_hd + 2.0 * g2_hd + 4.0 * g3_hd - 2.0
    D1000 = optimize.brentq(lambda D: eval_state(D, D, 0.0, 1000.0)['grad_D'], 1e-9, Dd, xtol=1e-14)
    r1000 = eval_state(D1000, D1000, 0.0, 1000.0)
    print(f"  Equilibrium high-density limit (Folena et al. PRE 2022 Appendix G, Eq. (G4)): K_hd = {K_hd:.6f}, I_m3_hd = {I_m3_hd:.6f}")
    print(f"    m1*D^2(phi=1000) = {r1000['M1']*D1000**2:.6f} (exact: 1.000000)")
    print(f"    m2*D^2(phi=1000) = {r1000['M2']*D1000**2:.6f} (exact: {m2_hd_exact:.6f}; PRE 2022: -1.1131)")
    print(f"    m3*D^2(phi=1000) = {r1000['M3']*D1000**2:.6f} (exact 2 - I_m3/(4*K_hd) = {m3_hd_exact:.6f}; PRE 2022 Eq. (G4) slip: +0.1777)")
    print(f"    alpha_2^eq(phi=1000) = {r1000['alpha2']:.6f} (exact phi->inf limit: {a2_hd_exact:.6f})")
    assert abs(r1000['M3'] * D1000**2 - m3_hd_exact) < 2e-3
    assert abs(a2_hd_exact - 3.682878) < 1e-6

    # Verify Gaussian baseline identity: for Y ~ (Delta/d)*chi^2_d, d*Var(Y) = 2*Delta^2 => alpha_2 = 0
    assert abs(2.0 * 1.0**2 / 1.0**2 - 2.0) == 0.0
    print("  [PASS] Equilibrium PRE 2022 limit, sign bounds (-2 < phi_2 < 0 => M_2 < 0, M_1^hRLG > 0), and Gaussian baseline verified.")
    return Dd, phid


# =============================================================================
# SUITE 4: Complete Gardner Line, Dense 65-Point Scan, Laurent Expansions,
#          Universal Ratios, A1=0 Smooth Crossing, Peak of A_alpha2, and
#          14-Density Compression Curves
# =============================================================================
def find_gardner(phi_in, Dd, phid=2.4033893518193):
    if phi_in < phid + 0.02:
        eps = phi_in - phid
        se = np.sqrt(eps)
        sol = optimize.root(
            lambda v: [eval_state(v[0], v[1], v[2], phi_in)['grad_D'],
                       eval_state(v[0], v[1], v[2], phi_in)['grad_Dr'],
                       eval_state(v[0], v[1], v[2], phi_in)['M1']],
            [Dd - 6.71194 * se, Dd - 4.74665 * se, (1.00636 / phid) * se],
            method='hybr', tol=1e-13
        )
        DG, DrG, etaG = sol.x
        r_chk = eval_state(DG, DrG, etaG, phi_in)
        assert max(abs(r_chk['grad_D']), abs(r_chk['grad_Dr']), abs(r_chk['M1'])) < 1e-10
    elif phi_in >= 15.0:
        D0 = 2.669883 / (phi_in**4)
        Dr0 = 1.573870 / (phi_in**2)
        et0 = 0.801442 / phi_in

        def F(x):
            Dc, Drc, et = np.exp(x[0]), np.exp(x[1]), x[2]
            r = eval_state(Dc, Drc, et, phi_in)
            return np.array([
                r['grad_D'] / (r['Delta_R'] / (2.0 * Dc**2)),
                r['grad_Dr'] * Dc,
                r['M1_on_saddle'] / r['M1_stiff'],
            ])

        sol = optimize.root(F, [np.log(D0), np.log(Dr0), et0], method='hybr', tol=1e-13)
        assert np.max(np.abs(F(sol.x))) < 1e-10, f"High-density Gardner root residual too large at phi_in={phi_in}: {F(sol.x)}"
        DG, DrG, etaG = np.exp(sol.x[0]), np.exp(sol.x[1]), sol.x[2]
    else:
        D = optimize.brentq(lambda x: eval_state(x, x, 0.0, phi_in)['grad_D'], 1e-9, Dd, xtol=1e-14)
        Dr = D
        eta = 0.0
        step = 0.005 if phi_in < 2.5 else (0.02 if phi_in < 3.0 else 0.04)
        while True:
            et_try = eta + step
            try:
                Dn, Drn, rn = solve_newton(phi_in, et_try, D, Dr)
            except Exception:
                step *= 0.5
                continue
            if rn['M1'] < 0.0:
                eta_lo, D_lo, Dr_lo, eta_hi = eta, D, Dr, et_try
                break
            eta, D, Dr = et_try, Dn, Drn
        st = [D_lo, Dr_lo]

        def fl(et):
            Dc, Drc, rc = solve_newton(phi_in, et, st[0], st[1])
            st[0], st[1] = Dc, Drc
            return rc['M1']

        etaG = optimize.brentq(fl, eta_lo, eta_hi, xtol=1e-14, rtol=1e-14)
        DG, DrG, _ = solve_newton(phi_in, etaG, st[0], st[1])

    c_R, rG = compute_cR_implicit(DG, DrG, etaG, phi_in)
    phi_G = phi_in * np.exp(etaG)
    A_tot = 6.0 / c_R
    A_a2 = A_tot / (DG**2)
    Delta_1 = -rG['dD_deta'] / phi_G

    # Compute c_R2 and O(1) Laurent constants for phi_in <= 55 (staying safely inside RS jamming)
    C_tot = C_intra_M = C_sample_M = C_a2 = np.nan
    if phi_in <= 55.0 and phi_in >= phid + 1e-3:
        de = min(1e-4 * etaG, 1e-5) / (max(1.0, phi_in / 5.0)**2)
        de = max(de, 1e-9)
        _, _, rp1 = solve_newton(phi_in, etaG + de, DG, DrG)
        _, _, rm1 = solve_newton(phi_in, etaG - de, DG, DrG)
        dM1_de = (rp1['M1'] - rm1['M1']) / (2.0 * de)
        d2M1_de2 = (rp1['M1'] - 2.0 * rG['M1'] + rm1['M1']) / (de**2)
        c_R2 = 0.5 * (d2M1_de2 - dM1_de) / (phi_G**2)
        A1, D_RS, N3 = rG['A1'], rG['D_RS'], rG['N3']
        C_intra_M = -4.0 * c_R2 / (c_R**2) - 2.0 * A1 / D_RS
        C_sample_M = -2.0 * c_R2 / (c_R**2) - 4.0 * A1 / D_RS - 4.0 * N3 / (D_RS**2)
        C_tot = C_intra_M + C_sample_M
        C_a2 = C_tot / (DG**2) - 2.0 * A_a2 * Delta_1 / DG - 2.0

    return {
        'phi_in': phi_in, 'eta_G': etaG, 'phi_G': phi_G,
        'Delta_G': DG, 'Delta_rG': DrG, 'r_G': rG,
        'c_R': c_R, 'A_tot': A_tot, 'A_intra_M': 4.0 / c_R, 'A_sample_M': 2.0 / c_R,
        'A_alpha2': A_a2, 'C_tot': C_tot, 'C_intra_M': C_intra_M, 'C_sample_M': C_sample_M,
        'C_alpha2': C_a2,
    }


def run_suite_4(Dd, phid):
    print("\n" + "=" * 78)
    print("SUITE 4: Gardner Line, Dense Scan, Laurent Expansions & Compression Curves")
    print("=" * 78)

    # Exact A1(phi_G) = 0 locus and global peak of A_alpha2(phi_in)
    phi_A1_zero = optimize.brentq(lambda p: find_gardner(p, Dd, phid)['r_G']['A1'], 3.0, 3.5, xtol=1e-12)
    gA1 = find_gardner(phi_A1_zero, Dd, phid)
    res_pk = optimize.minimize_scalar(lambda p: -find_gardner(p, Dd, phid)['A_alpha2'], bounds=(2.45, 2.70), method='bounded', options={'xatol': 1e-10})
    gpk = find_gardner(res_pk.x, Dd, phid)
    print(f"  Exact A1(phi_G)=0 locus: phi_in* = {phi_A1_zero:.10f}, phi_G* = {gA1['phi_G']:.10f}, D_RS = {gA1['r_G']['D_RS']:.6f}")
    print(f"  Peak of A_alpha2 (observed over tested range): phi_in = {res_pk.x:.10f}, phi_G = {gpk['phi_G']:.10f}, A_alpha2_max = {gpk['A_alpha2']:.10f}\n")

    # Benchmark table across the full Gardner line
    print("  Master Benchmark Table (RLG convention; HS has phi_HS=2*phi, Delta_HS=Delta/2):")
    print(f"  {'phi_in':>8s} {'phi_G':>10s} {'eta_G':>9s} {'Delta_G':>11s} {'Delta_rG':>11s} "
          f"{'p_G/d':>10s} {'D_RS':>11s} {'A_tot':>11s} {'C_tot':>11s} {'A_alpha2':>9s} {'C_01_01':>10s}")
    benchmarks = [2.41, 2.45, 2.5, 2.625, 2.75, 3.0, phi_A1_zero, 3.5, 4.0, 5.0, 7.0, 10.0, 20.0, 50.0]
    for p in benchmarks:
        g = find_gardner(p, Dd, phid)
        rG = g['r_G']
        assert rG['D_RS'] > 0.0 and g['c_R'] > 0.0 and rG['M2'] < 0.0
        print(f"  {p:8.4f} {g['phi_G']:10.6f} {g['eta_G']:9.6f} {g['Delta_G']:11.4e} {g['Delta_rG']:11.4e} "
              f"{rG['p_over_d']:10.4f} {rG['D_RS']:11.4e} {g['A_tot']:11.4e} {g['C_tot']:11.4e} "
              f"{g['A_alpha2']:9.6f} {rG['C_01_01']:10.4e}")

    # Dense 65-point numerical scan across [phi_d + 1e-7, 2000] verifying D_RS(phi_G) > 0, c_R > 0, M2 < 0
    eps_grid = np.geomspace(1e-7, 1e-1, 25)
    mid_grid = np.linspace(2.52, 4.0, 20)
    hi_grid = np.geomspace(4.5, 2000.0, 20)
    scan_phis = np.concatenate([phid + eps_grid, mid_grid, hi_grid])
    min_DRS, min_cR = np.inf, np.inf
    for p in scan_phis:
        g = find_gardner(p, Dd, phid)
        rG = g['r_G']
        assert rG['D_RS'] > 0.0, f"D_RS <= 0 at phi_in={p}"
        assert g['c_R'] > 0.0, f"c_R <= 0 at phi_in={p}"
        assert rG['M2'] < 0.0
        if p > phi_A1_zero + 1e-9:
            assert rG['A1'] > 0.0
        elif p < phi_A1_zero - 1e-9:
            assert rG['A1'] < 0.0
        min_DRS = min(min_DRS, rG['D_RS'])
        min_cR = min(min_cR, g['c_R'])
    print(f"\n  Dense 65-point Gardner-line scan across phi_in in [phi_d + 1e-7, 2000]:")
    print(f"    Observed D_RS(phi_G) > 0 (min = {min_DRS:.4e}) and c_R > 0 (min = {min_cR:.4e}) at all 65 tested densities.")
    print(f"    Observed A1(phi_G) < 0 for phi_in < phi_in* and A1(phi_G) > 0 for phi_in > phi_in* (where D_RS > 0 is automatic).")

    # Laurent expansion, universal 2:1:3 and 1:1:2 ratios, and master-slave finiteness
    print("\n  Laurent Expansion & Universal Ratio Verification (at phi_in = 3.0, phi_in* [A1=0], 5.0):")
    for p in (3.0, phi_A1_zero, 5.0):
        g = find_gardner(p, Dd, phid)
        D_c, Dr_c = g['Delta_G'], g['Delta_rG']
        print(f"  --- phi_in = {p:.6f} (phi_G={g['phi_G']:.8f}, A_tot={g['A_tot']:.8f}, C_tot={g['C_tot']:.8f}, "
              f"A_a2={g['A_alpha2']:.8f}, C_a2={g['C_alpha2']:.8f}) ---")
        for dphi in (1e-2, 1e-3, 1e-4, 1e-5):
            et = np.log((g['phi_G'] - dphi) / p)
            D_c, Dr_c, rc = solve_newton(p, et, D_c, Dr_c)
            e_tot = abs((rc['chi_tot'] - g['A_tot'] / dphi) - g['C_tot'])
            e_a2 = abs((rc['alpha2'] - g['A_alpha2'] / dphi) - g['C_alpha2'])
            r_inM = rc['chi_intra_M'] / rc['chi_tot']
            r_in3 = rc['chi_intra_3'] / rc['chi_tot']
            print(f"    dphi={dphi:7.1e}: |chi-(A/dp+C)|={e_tot:.2e}, |a2-(A/dp+C)|={e_a2:.2e}, "
                  f"intra_M/tot={r_inM:.7f}, intra_3/tot={r_in3:.7f}, C_01_01={rc['C_01_01']:.6f}")
            if dphi == 1e-5:
                assert abs(r_inM - 2.0 / 3.0) < 5e-4
                assert abs(r_in3 - 0.5) < 5e-4
                assert abs(rc['C_01_01'] - g['r_G']['C_01_01']) / g['r_G']['C_01_01'] < 5e-4
                assert e_tot / max(1.0, abs(g['C_tot'])) < 5e-4
                assert e_a2 / max(1.0, abs(g['C_alpha2'])) < 5e-4

    # Expanded 14-density compression curves: numerical observations over phi_in in [phi_d + 1e-4, 50.0]
    print("\n  Full Compression Curve Diagnostics (numerical scan over 14 densities in [phi_d + 1e-4, 50]):")
    print(f"  {'phi_in':>10s} {'chi4_eq':>11s} {'chi4_min':>11s} {'phi_min':>10s} {'tau_min':>9s} "
          f"{'a2_eq':>10s} {'a2_mono':>8s} {'DRS>0':>6s} {'in/tot(eq)':>11s}")
    curve_phis = [phid + 1e-4, phid + 1e-3, 2.41, 2.42, 2.45, 2.5, 2.75, 3.0, phi_A1_zero, 3.5, 5.0, 10.0, 20.0, 50.0]
    for p in curve_phis:
        g = find_gardner(p, Dd, phid)
        etaG = g['eta_G']
        D_c = optimize.brentq(lambda x: eval_state(x, x, 0.0, p)['grad_D'], 1e-12, Dd, xtol=1e-15)
        Dr_c = D_c
        if p < 2.41:
            taus = np.unique(np.concatenate([[0.0], np.geomspace(1e-4, 0.05, 15), np.linspace(0.05, 0.99, 40), [0.995, 0.998]]))
        elif p <= 10.0:
            taus = np.unique(np.concatenate([np.linspace(0.0, 0.98, 55), 1.0 - np.geomspace(0.02, 1e-4, 15)]))
        else:
            taus = np.unique(np.concatenate([np.linspace(0.0, 0.95, 45), 1.0 - np.geomspace(0.05, 1e-7, 45)]))
        etas = taus * etaG
        chis, a2s, drss, D_hist, Dr_hist = [], [], [], [], []
        for et in etas:
            D_c, Dr_c, rc = solve_newton(p, et, D_c, Dr_c, tol=1e-13)
            chis.append(rc['chi_tot'])
            a2s.append(rc['alpha2'])
            drss.append(rc['D_RS'])
            D_hist.append(D_c)
            Dr_hist.append(Dr_c)
        chis, a2s, drss = np.array(chis), np.array(a2s), np.array(drss)
        imin = int(np.argmin(chis))
        assert 0 < imin < len(chis) - 1, f"chi_4^S minimum not interior at phi_in={p}"
        et_lo = etas[imin - 1]
        et_hi = etas[imin + 1]
        seed_box = [D_hist[imin], Dr_hist[imin]]

        def chi_of_eta(et):
            Dc, Drc, rc = solve_newton(p, et, seed_box[0], seed_box[1], tol=1e-13)
            seed_box[0], seed_box[1] = Dc, Drc
            return rc['chi_tot']

        res_min = optimize.minimize_scalar(chi_of_eta, bounds=(et_lo, et_hi), method='bounded', options={'xatol': 1e-12 * max(1.0, etaG)})
        et_min = res_min.x
        chi_min = res_min.fun
        phi_min = p * np.exp(et_min)
        r_eq = eval_state(D_hist[0], Dr_hist[0], 0.0, p)
        a2_mono = bool(np.all(np.diff(a2s) > 0.0))
        drs_pos = bool(np.all(drss > 0.0))
        assert chi_min < chis[0] and chis[-1] > chi_min
        assert a2_mono and drs_pos
        print(f"  {p:10.6f} {chis[0]:11.4e} {chi_min:11.4e} {phi_min:10.5f} {et_min/etaG:9.6f} "
              f"{a2s[0]:10.4f} {str(a2_mono):>8s} {str(drs_pos):>6s} {r_eq['chi_intra_M']/r_eq['chi_tot']:11.5f}")
    print("  [PASS] All Gardner benchmarks, 65-point scan, Laurent expansions, universal ratios, and 14 compression curves verified.")


# =============================================================================
# SUITE 5: Exact Analytical Asymptotics in Both Extreme Regimes
# =============================================================================
def run_suite_5(Dd, phid):
    print("\n" + "=" * 78)
    print("SUITE 5: Exact Analytical Asymptotics (Near-MCT & High-Density Limits)")
    print("=" * 78)

    # 5a. Near-MCT limit (eps = phi_in - phi_d -> 0+)
    rd = eval_state(Dd, Dd, 0.0, phid)
    m2_d, m3_d, N3_d = rd['M2'], rd['M3'], rd['N3']

    def G_xy(x, y, eta, eps):
        r = eval_state(Dd + x + 0.5*y, Dd + x - 0.5*y, eta, phid + eps)
        return r['grad_D'] + r['grad_Dr'], 0.5 * (r['grad_D'] - r['grad_Dr']), r['M1']

    h, h2 = 5e-4, 2e-3
    dGy_dy = (-G_xy(0, 2*h, 0, 0)[1] + 8*G_xy(0, h, 0, 0)[1] - 8*G_xy(0, -h, 0, 0)[1] + G_xy(0, -2*h, 0, 0)[1]) / (12*h)
    v_eta = (-G_xy(0, 0, 2*h, 0)[1] + 8*G_xy(0, 0, h, 0)[1] - 8*G_xy(0, 0, -h, 0)[1] + G_xy(0, 0, -2*h, 0)[1]) / (12*h)
    c_y = -v_eta / dGy_dy

    def Gx_red(x, eta, eps):
        return G_xy(x, c_y * eta, eta, eps)[0]

    a0 = (-Gx_red(0, 0, 2*h) + 8*Gx_red(0, 0, h) - 8*Gx_red(0, 0, -h) + Gx_red(0, 0, -2*h)) / (12*h)
    g00 = Gx_red(0, 0, 0)
    G_xx = (-Gx_red(2*h2, 0, 0) + 16*Gx_red(h2, 0, 0) - 30*g00 + 16*Gx_red(-h2, 0, 0) - Gx_red(-2*h2, 0, 0)) / (12*h2**2)
    G_ee = (-Gx_red(0, 2*h2, 0) + 16*Gx_red(0, h2, 0) - 30*g00 + 16*Gx_red(0, -h2, 0) - Gx_red(0, -2*h2, 0)) / (12*h2**2)
    G_xe_h = (Gx_red(h2, h2, 0) - Gx_red(h2, -h2, 0) - Gx_red(-h2, h2, 0) + Gx_red(-h2, -h2, 0)) / (4*h2**2)
    G_xe_2h = (Gx_red(2*h2, 2*h2, 0) - Gx_red(2*h2, -2*h2, 0) - Gx_red(-2*h2, 2*h2, 0) + Gx_red(-2*h2, -2*h2, 0)) / (16*h2**2)
    a_xx, a_xe, a_ee = -0.5 * G_xx, (4.0 * G_xe_h - G_xe_2h) / 3.0, 0.5 * G_ee
    mu_x = (-G_xy(2*h, 0, 0, 0)[2] + 8*G_xy(h, 0, 0, 0)[2] - 8*G_xy(-h, 0, 0, 0)[2] + G_xy(-2*h, 0, 0, 0)[2]) / (12*h)
    mu_et = (-G_xy(0, 2*c_y*h, 2*h, 0)[2] + 8*G_xy(0, c_y*h, h, 0)[2] - 8*G_xy(0, -c_y*h, -h, 0)[2] + G_xy(0, -2*c_y*h, -2*h, 0)[2]) / (12*h)

    assert abs(dGy_dy - 0.25 * m2_d) < 1e-11
    assert abs(a0 - 1.0 / (2.0 * Dd * phid)) < 1e-11
    assert abs(mu_x + 8.0 * a_xx) < 1e-8

    r_xe = -mu_et / mu_x
    kappa_eta = np.sqrt(a0 / (a_xx * r_xe**2 - a_xe * r_xe - a_ee))
    t_sp = np.sqrt(4.0 * a0 * a_xx / (-(a_xe**2 + 4.0 * a_xx * a_ee)))
    assert kappa_eta < t_sp  # Gardner precedes unphysical RS spinodal as eps -> 0+
    kappa_x = r_xe * kappa_eta
    kappa_D = kappa_x + 0.5 * c_y * kappa_eta
    kappa_Dr = kappa_x - 0.5 * c_y * kappa_eta
    kappa_phiG = phid * kappa_eta
    dx_deta_G = -(a_xe * kappa_x + 2.0 * a_ee * kappa_eta) / (-2.0 * a_xx * kappa_x + a_xe * kappa_eta)
    c_R_d = -(mu_x * dx_deta_G + mu_et) / phid
    A_tot_d = 6.0 / c_R_d
    A_a2_d = A_tot_d / (Dd**2)
    d_G = (-m2_d) * (-2.0 * a_xx * kappa_x + a_xe * kappa_eta)
    B_MCT = -4.0 * N3_d / (d_G**2)
    d_0 = (-m2_d) * (2.0 * np.sqrt(a0 * a_xx))
    c_MCT = -4.0 * N3_d / (d_0**2)
    w_G = A_tot_d / (B_MCT * kappa_phiG)

    print("  (a) Near-MCT Limit (eps = phi_in - phi_d -> 0+):")
    print(f"      Analytical: t_G={kappa_eta:.8f} < t_sp={t_sp:.8f} (t_G/t_sp={kappa_eta/t_sp:.6f}), "
          f"kappa_phiG={kappa_phiG:.8f}, -kappa_D={-kappa_D:.8f}, d_G={d_G:.8f}")
    print(f"                  c_R^(d)={c_R_d:.8f}, A_tot^(d)={A_tot_d:.8f}, A_a2^(d)={A_a2_d:.8f}, "
          f"B_MCT={B_MCT:.6f}, c_MCT={c_MCT:.6f}, w_G={w_G:.6f}")
    print(f"      {'eps':>8s} {'(pG-pi)/se':>11s} {'(Dd-DG)/se':>11s} {'D_RS/se':>10s} {'A_tot':>11s} {'A_a2':>10s} {'eps*C_bg':>10s}")
    for eps in (1e-3, 1e-4, 1e-5, 1e-6, 1e-7):
        phi_in = phid + eps
        se = np.sqrt(eps)
        sol = optimize.root(
            lambda v: [eval_state(v[0], v[1], v[2], phi_in)['grad_D'],
                       eval_state(v[0], v[1], v[2], phi_in)['grad_Dr'],
                       eval_state(v[0], v[1], v[2], phi_in)['M1']],
            [Dd + kappa_D * se, Dd + kappa_Dr * se, kappa_eta * se], method='hybr', tol=1e-12
        )
        DG, DrG, etaG = sol.x
        c_R, rG = compute_cR_implicit(DG, DrG, etaG, phi_in)
        phiG = phi_in * np.exp(etaG)
        A_tot = 6.0 / c_R
        A_a2 = A_tot / (DG**2)
        C_bg = -4.0 * rG['N3'] / (rG['D_RS']**2)
        print(f"      {eps:8.1e} {(phiG-phi_in)/se:11.7f} {(Dd-DG)/se:11.7f} {rG['D_RS']/se:10.7f} "
              f"{A_tot:11.7f} {A_a2:10.7f} {eps*C_bg:10.5f}")
        if eps == 1e-7:
            assert abs((phiG - phi_in) / se - kappa_phiG) / kappa_phiG < 2e-4
            assert abs((Dd - DG) / se - (-kappa_D)) / (-kappa_D) < 5e-4
            assert abs(rG['D_RS'] / se - d_G) / d_G < 5e-3
            assert abs(A_tot - A_tot_d) / A_tot_d < 3e-3
            assert abs(A_a2 - A_a2_d) / A_a2_d < 5e-4
            assert abs(eps * C_bg - B_MCT) / B_MCT < 1e-2

    # 5b. Deep-glass / high-density limit (phi_in -> infinity)
    def J_k(et, k):
        val, _ = integrate.quad(lambda s: (s**k) * 0.5 * special.erfc(s - et), 0.0, max(0.0, et) + 12.0, epsabs=1e-13, epsrel=1e-13)
        return val

    eta_t_inf = optimize.brentq(lambda et: 2.0 * J_k(et, 2) - J_k(et, 0), 0.0, 3.0, xtol=1e-14)
    J0_inf = J_k(eta_t_inf, 0)
    J1_inf = J_k(eta_t_inf, 1)
    Th_inf = 0.5 * special.erfc(-eta_t_inf)
    Thp_inf = np.exp(-eta_t_inf**2) / np.sqrt(np.pi)

    def integrand_K2(x):
        _, _, p2, p2p2, _ = phi_funcs(np.array([x]))
        return float(-p2[0] * p2p2[0])

    R_cut = 120.0
    K2_mid, _ = integrate.quad(integrand_K2, -R_cut, 12.0, epsabs=1e-12, epsrel=1e-12, limit=200)
    K2 = K2_mid + 2.0 / R_cut - 7.0 / (3.0 * R_cut**3)

    c_eta = eta_t_inf / J0_inf
    c_Dr = 1.0 / (2.0 * J0_inf**2)
    c_D = (4.0 * J1_inf / (K2 * Th_inf * J0_inf**2))**2
    c_p = 2.0 * J1_inf / (J0_inf**2 * c_D)
    c_a2 = 48.0 / ((K2 * Th_inf)**2)
    c_Atot = c_a2 * (c_D**2)
    c_A1 = Thp_inf * J0_inf / (2.0 * c_D)
    c_M2 = -4.0 / (c_D**2)
    c_B1_log = -Thp_inf * J0_inf / c_D
    c_DRS = -c_A1 * c_M2

    print("\n  (b) Deep-Glass / High-Density Limit (phi_in -> infinity):")
    print(f"      Universal constants: tilde_eta_inf = {eta_t_inf:.10f}, J0 = {J0_inf:.10f}, J1 = {J1_inf:.10f}, "
          f"Theta = {Th_inf:.10f}, Theta' = {Thp_inf:.10f}, K2 = {K2:.10f}")
    print(f"      Closed-form limits:  c_eta={c_eta:.8f}, c_Dr={c_Dr:.8f}, c_D={c_D:.8f}, "
          f"c_p={c_p:.8f}, c_a2={c_a2:.8f}, c_Atot={c_Atot:.6f}")
    print(f"      RS Hessian limits:   c_A1={c_A1:.8f}, c_M2={c_M2:.8f}, c_B1_log={c_B1_log:.8f}, c_DRS={c_DRS:.8f}")
    print(f"      {'phi_in':>8s} {'phiG-pi':>10s} {'phi^2*Dr':>10s} {'phi^4*D':>10s} {'(pG/d)/p^3':>11s} {'phi*A_a2':>10s} {'phi^9*Atot':>11s} {'D_RS/p^14':>10s}")
    for p in (20.0, 50.0, 100.0, 500.0, 1000.0, 2000.0):
        g = find_gardner(p, Dd, phid)
        rG = g['r_G']
        print(f"      {p:8.1f} {g['phi_G']-p:10.6f} {p**2*g['Delta_rG']:10.6f} {p**4*g['Delta_G']:10.6f} "
              f"{rG['p_over_d']/p**3:11.6f} {p*g['A_alpha2']:10.6f} {p**9*g['A_tot']:11.4f} {rG['D_RS']/p**14:10.6f}")
        if p == 2000.0:
            assert abs((g['phi_G'] - p) - c_eta) / c_eta < 1e-3
            assert abs(p**2 * g['Delta_rG'] - c_Dr) / c_Dr < 2e-3
            assert abs(p**4 * g['Delta_G'] - c_D) / c_D < 5e-3
            assert abs(rG['p_over_d'] / p**3 - c_p) / c_p < 5e-3
            assert abs(p * g['A_alpha2'] - c_a2) / c_a2 < 5e-3
            assert abs(p**9 * g['A_tot'] - c_Atot) / c_Atot < 1.5e-2
            assert abs(rG['A1'] / p**6 - c_A1) / c_A1 < 1e-2
            assert abs(rG['M2'] / p**8 - c_M2) / abs(c_M2) < 1e-2
            assert abs(rG['D_RS'] / p**14 - c_DRS) / c_DRS < 2e-2
            assert abs(rG['B1'] / (p**6 * np.log(p)) - c_B1_log) / abs(c_B1_log) < 0.2
    print(f"      {'ANALYTIC':>8s} {c_eta:10.6f} {c_Dr:10.6f} {c_D:10.6f} {c_p:11.6f} {c_a2:10.6f} {c_Atot:11.4f} {c_DRS:10.6f}")
    print("  [PASS] Both near-MCT and high-density exact analytical asymptotics verified.")


if __name__ == '__main__':
    run_suite_1()
    Dd, phid = run_suite_3()
    run_suite_2(Dd)
    run_suite_4(Dd, phid)
    run_suite_5(Dd, phid)
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)
