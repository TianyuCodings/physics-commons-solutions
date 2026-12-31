#!/usr/bin/env python3
"""
Independent numerical and analytic verification script for PC-001695:
Constrained Euclidean Wormholes and Necessary Worldline-Destabilization Bounds
in Einstein-Maxwell-Dilaton and Multi-Scalar Gravity.

Uses only Python 3 standard library, numpy, and scipy. No network access.
Exits with status 0 iff every mathematical assertion passes.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq, root
from scipy.integrate import solve_ivp


# ---------------------------------------------------------------------------
# Helper functions for exact harmonic-coordinate EMD solutions
# ---------------------------------------------------------------------------

def S_k(k, u):
    """Solution of S'' + k S = 0 with S(0) = 0, S'(0) = 1, returning (S, S')."""
    arg2 = k * u * u
    if arg2 > 1e-12:
        c = math.sqrt(k)
        return math.sin(c * u) / c, math.cos(c * u)
    elif arg2 < -1e-12:
        mu = math.sqrt(-k)
        return math.sinh(mu * u) / mu, math.cosh(mu * u)
    else:
        return u * (1.0 - arg2 / 6.0), 1.0 - 0.5 * arg2


def solve_asymptotic_constants(D, alpha):
    """
    Solve the exact hq -> 0+ asymptotic algebraic system for purely electric
    constrained two-boundary EMD wormholes (alpha > 0):
      x cot(x) = lam_q / (D - 2)
      lam_q    = y cot(y)  (k > 0),  1 (k = 0),  y coth(y)  (k < 0)
      x^2      = sgn(k) y^2 / (xi * gamma) + alpha^2 / (2 * xi * (D - 2)^2) * lam_q^2.
    Returns (lam_q, x, sy2) where sy2 = sgn(k) * y^2.
    """
    xi = (D - 3.0) / (D - 2.0)
    gamma = 1.0 / (xi + 0.5 * alpha * alpha)

    def x_of_lq(lq):
        return brentq(lambda t: t / math.tan(t) - lq / (D - 2.0),
                      1e-12, 0.5 * math.pi - 1e-12, xtol=1e-15)

    def sy2_of_lq(lq):
        if lq < 1.0 - 1e-14:
            y = brentq(lambda t: t / math.tan(t) - lq,
                       1e-12, 0.5 * math.pi - 1e-12, xtol=1e-15)
            return y * y
        elif lq > 1.0 + 1e-14:
            y = brentq(lambda t: t / math.tanh(t) - lq,
                       1e-12, 50.0, xtol=1e-15)
            return -y * y
        return 0.0

    def res(lq):
        x = x_of_lq(lq)
        sy2 = sy2_of_lq(lq)
        return x * x - sy2 / (xi * gamma) - (alpha * alpha / (2.0 * xi * (D - 2.0) ** 2)) * lq * lq

    lqs = np.geomspace(1e-6, (D - 2.0) - 1e-4, 600)
    vals = [res(l) for l in lqs]
    for i in range(len(lqs) - 1):
        if vals[i] * vals[i + 1] <= 0.0:
            lq = brentq(res, lqs[i], lqs[i + 1], xtol=1e-15)
            return lq, x_of_lq(lq), sy2_of_lq(lq)
    raise RuntimeError(f"Failed to solve asymptotic constants for D={D}, alpha={alpha}")


def solve_electric_wormhole(D, alpha, hq):
    """
    Solve the exact Z2-symmetric constrained two-boundary electric EMD wormhole
    for dimensionless neck parameter hq = q_0 / sqrt(A_coef) > 0
    (units: A_coef = kappa_D^2 Q^2 e^{alpha phi_inf} / gamma = 1, beta = 1, Omega_{D-2} = 1).
    """
    xi = (D - 3.0) / (D - 2.0)
    gamma = 1.0 / (xi + 0.5 * alpha * alpha)
    hv = -alpha * hq / (D - 2.0)

    def eval_hk(hk):
        hw2 = hk / (xi * gamma) + 0.5 * hv * hv / xi
        if hw2 >= 1.0:
            return None
        if hw2 > 1e-24:
            w = math.sqrt(hw2)
            th0 = math.acos(w)
            u0 = (th0 - math.atan(hq / ((D - 2.0) * w))) / w
            if u0 <= 0.0:
                return None
            X_u0 = -math.log((1.0 / w) * math.cos(w * u0 - th0))
            Xp0 = -math.sqrt(1.0 - hw2)
            mode_X = ("cos", w, th0)
        elif hw2 < -1e-24:
            m = math.sqrt(-hw2)
            ratio = (D - 2.0) * m / hq
            if ratio >= 1.0:
                return None
            eta0 = math.asinh(m)
            u0 = (math.atanh(ratio) - eta0) / m
            if u0 <= 0.0:
                return None
            X_u0 = -math.log((1.0 / m) * math.sinh(m * u0 + eta0))
            Xp0 = -math.sqrt(1.0 + m * m)
            mode_X = ("sinh", m, eta0)
        else:
            u0 = (D - 2.0) / hq - 1.0
            if u0 <= 0.0:
                return None
            X_u0 = -math.log(1.0 + u0)
            Xp0 = -1.0
            mode_X = ("lin", 0.0, 0.0)

        if hk > 0.0 and math.sqrt(hk) * u0 >= 0.5 * math.pi:
            return None
        S, Sp = S_k(hk, u0)
        if S <= 0.0:
            return None
        qS = Sp / S

        Y_u0 = hv * u0
        tpsi_u0 = gamma * (xi * X_u0 + 0.5 * alpha * Y_u0)
        phi_u0 = gamma * (alpha * X_u0 - Y_u0)
        tpsi_p0 = gamma * (xi * Xp0 + 0.5 * alpha * hv)
        E_ADM = -tpsi_p0 / xi
        E_ext = gamma
        I_2 = 2.0 * (E_ADM + hq)
        R_u0 = (math.exp(-tpsi_u0) / ((D - 3.0) * S)) ** (1.0 / (D - 3.0))
        R_over_RQ = (math.exp(-tpsi_u0) / S) ** (1.0 / (D - 3.0))
        b_over_beta = math.exp(tpsi_u0)
        zeta = (R_u0 ** (D - 2.0)) * b_over_beta
        lam = -2.0 * hq / zeta
        return dict(
            res=qS - hq, hk=hk, hw2=hw2, hv=hv, u0=u0, mode_X=mode_X, Xp0=Xp0,
            E_ADM=E_ADM, E_ext=E_ext, E_ratio=E_ADM / E_ext,
            I_2=I_2, I_ratio=I_2 / (2.0 * E_ext),
            R_u0=R_u0, R_over_RQ=R_over_RQ, b_over_beta=b_over_beta,
            zeta=zeta, lam=lam, phi_u0=phi_u0, tpsi_u0=tpsi_u0, hq=hq
        )

    hk_max = xi * gamma * (1.0 - 0.5 * hv * hv / xi) - 1e-13
    grid_parts = [-np.geomspace(1e-12, 100.0, 250), np.array([0.0])]
    if hk_max > 1e-12:
        grid_parts.append(np.geomspace(1e-12, hk_max, 400))
    if alpha > 1e-6 and hq < 0.05:
        lq, _, sy2 = solve_asymptotic_constants(D, alpha)
        hk_est = sy2 * (hq / lq) ** 2
        span = max(abs(hk_est) * 0.5, hq * hq * 0.5)
        grid_parts.append(np.linspace(hk_est - span, min(hk_max, hk_est + span), 100))
    grid = np.unique(np.concatenate(grid_parts))
    grid = grid[grid < hk_max]

    prev = None
    for hk in grid:
        d = eval_hk(hk)
        if d is not None and prev is not None and d["res"] * prev["res"] <= 0.0:
            hk_root = brentq(lambda x: eval_hk(x)["res"], prev["hk"], hk, xtol=1e-30, rtol=1e-13)
            return eval_hk(hk_root)
        prev = d
    raise RuntimeError(f"No electric wormhole root found for D={D}, alpha={alpha}, hq={hq}")


# ---------------------------------------------------------------------------
# TEST 1: Exact D-dimensional Euclidean EMD Equations of Motion
# ---------------------------------------------------------------------------

def test_1_emd_eoms():
    print("\n[TEST 1] Full D-dimensional Euclidean EMD equations of motion (electric & 4D dyonic)")
    max_elec_err = 0.0
    n_checked = 0
    for D in [4, 5, 6]:
        xi = (D - 3.0) / (D - 2.0)
        for alpha in [0.0, 0.5, 1.0, math.sqrt(3.0), 2.5]:
            gamma = 1.0 / (xi + 0.5 * alpha * alpha)
            Q = 5.0
            A_coef = Q * Q / gamma
            for k in [0.16, 0.0, -0.05]:
                v_Y = 0.5
                w2 = k / (xi * gamma) + 0.5 * v_Y * v_Y / xi
                if w2 <= 0.0 or w2 >= A_coef:
                    continue
                w = math.sqrt(w2)
                th0 = math.acos(w / math.sqrt(A_coef))

                def fields(u):
                    S, _ = S_k(k, u)
                    X = -math.log((math.sqrt(A_coef) / w) * math.cos(w * u - th0))
                    Y = v_Y * u
                    tpsi = gamma * (xi * X + 0.5 * alpha * Y)
                    phi = gamma * (alpha * X - Y)
                    R = (math.exp(-tpsi) / ((D - 3.0) * S)) ** (1.0 / (D - 3.0))
                    A = math.exp(2.0 * tpsi)
                    C = R * R
                    B = (R ** (2 * D - 4)) * A
                    return A, B, C, phi, R

                u0, h = 0.15, 1e-3
                vals = [fields(u0 + m * h) for m in [-2, -1, 0, 1, 2]]
                A, B, C, phi, R = vals[2]
                lnv = [[math.log(v[0]), math.log(v[1]), math.log(v[2]), v[3]] for v in vals]
                d1 = lambda i: (-lnv[4][i] + 8 * lnv[3][i] - 8 * lnv[1][i] + lnv[0][i]) / (12 * h)
                d2 = lambda i: (-lnv[4][i] + 16 * lnv[3][i] - 30 * lnv[2][i] + 16 * lnv[1][i] - lnv[0][i]) / (12 * h * h)
                ap, bp, gp, phip = d1(0), d1(1), d1(2), d1(3)
                app, bpp, gpp, phipp = d2(0), d2(1), d2(2), d2(3)
                n = D - 2
                Rtt = -(1.0 / (2 * B)) * (app + 0.5 * ap * ap - 0.5 * ap * bp + 0.5 * n * ap * gp)
                Ruu = -(1.0 / (2 * B)) * (app + 0.5 * ap * ap - 0.5 * ap * bp + n * (gpp + 0.5 * gp * gp - 0.5 * gp * bp))
                Rii = (n - 1.0) / C - (1.0 / (2 * B)) * (gpp + 0.5 * gp * ap - 0.5 * gp * bp + 0.5 * n * gp * gp)
                E2w = (Q * Q) * math.exp(alpha * phi) / (R ** (2 * D - 4))
                rhs_tt = -xi * E2w
                rhs_uu = 0.5 * phip * phip / B - xi * E2w
                rhs_ii = (1.0 / (D - 2.0)) * E2w
                box_phi = (1.0 / B) * (phipp + phip * (0.5 * ap - 0.5 * bp + 0.5 * n * gp))
                rhs_phi = alpha * E2w
                err = max(abs(Rtt - rhs_tt), abs(Ruu - rhs_uu), abs(Rii - rhs_ii), abs(box_phi - rhs_phi))
                max_elec_err = max(max_elec_err, err)
                n_checked += 1

    # 4D dyonic alpha = 1 exact EOM check (with explicit Omega_2 = 4 pi)
    Qe, Qm, k, Ee = 2.5, 1.5, 0.2, -0.3
    Om2 = 4.0 * math.pi
    Em = -2.0 * k - Ee
    we, wm = math.sqrt(-Ee), math.sqrt(-Em)
    te, tm = math.acos(we / Qe), math.acos(wm / Qm)

    def dyon_fields(u):
        S, _ = S_k(k, u)
        pe = -math.log((Qe / we) * math.cos(we * u - te))
        pm = -math.log((Qm / wm) * math.cos(wm * u - tm))
        tpsi = 0.5 * (pe + pm)
        phi = pe - pm
        R = math.exp(-tpsi) / (Om2 * S)
        A = math.exp(2.0 * tpsi)
        return A, (Om2 ** 2) * (R ** 4) * A, R * R, phi, R

    u0, h = 0.15, 1e-3
    vals = [dyon_fields(u0 + m * h) for m in [-2, -1, 0, 1, 2]]
    A, B, C, phi, R = vals[2]
    lnv = [[math.log(v[0]), math.log(v[1]), math.log(v[2]), v[3]] for v in vals]
    d1 = lambda i: (-lnv[4][i] + 8 * lnv[3][i] - 8 * lnv[1][i] + lnv[0][i]) / (12 * h)
    d2 = lambda i: (-lnv[4][i] + 16 * lnv[3][i] - 30 * lnv[2][i] + 16 * lnv[1][i] - lnv[0][i]) / (12 * h * h)
    ap, bp, gp, phip = d1(0), d1(1), d1(2), d1(3)
    app, bpp, gpp, phipp = d2(0), d2(1), d2(2), d2(3)
    Rtt = -(1.0 / (2 * B)) * (app + 0.5 * ap * ap - 0.5 * ap * bp + ap * gp)
    Ruu = -(1.0 / (2 * B)) * (app + 0.5 * ap * ap - 0.5 * ap * bp + 2 * (gpp + 0.5 * gp * gp - 0.5 * gp * bp))
    Rii = 1.0 / C - (1.0 / (2 * B)) * (gpp + 0.5 * gp * ap - 0.5 * gp * bp + gp * gp)
    E2w = (Qe ** 2) * math.exp(+phi) / ((Om2 ** 2) * (R ** 4))
    B2w = (Qm ** 2) * math.exp(-phi) / ((Om2 ** 2) * (R ** 4))
    dyon_err = max(
        abs(Rtt + 0.5 * (E2w + B2w)),
        abs(Ruu - (0.5 * phip * phip / B - 0.5 * (E2w + B2w))),
        abs(Rii - 0.5 * (E2w + B2w)),
        abs((1.0 / B) * (phipp + phip * (0.5 * ap - 0.5 * bp + gp)) - (E2w - B2w)),
    )
    print(f"  Electric EMD ({n_checked} backgrounds): max EOM residual = {max_elec_err:.3e}")
    print(f"  4D Dyonic alpha=1 EMD (Omega_2 = 4 pi): max EOM residual = {dyon_err:.3e}")
    assert max_elec_err < 1e-8
    assert dyon_err < 1e-8


# ---------------------------------------------------------------------------
# TEST 2: Constrained Electric EMD Wormhole Identity dI_2/dzeta = -lambda,
#         Critical Couplings alpha_temp < alpha_th < alpha_c, & Static 2x2 Stability
# ---------------------------------------------------------------------------

def exterior_off_junction(D, alpha, hk, hv, u0):
    xi = (D - 3.0) / (D - 2.0)
    gamma = 1.0 / (xi + 0.5 * alpha * alpha)
    hw2 = hk / (xi * gamma) + 0.5 * hv * hv / xi
    if hw2 >= 1.0:
        return None
    if hw2 > 1e-13:
        w = math.sqrt(hw2)
        th0 = math.acos(w)
        ang = w * u0 - th0
        if ang <= -0.5 * math.pi or ang >= 0.5 * math.pi:
            return None
        X = -math.log((1.0 / w) * math.cos(ang))
        Xp = w * math.tan(ang)
        Xp0 = -math.sqrt(1.0 - hw2)
    elif hw2 < -1e-13:
        m = math.sqrt(-hw2)
        eta0 = math.asinh(m)
        X = -math.log((1.0 / m) * math.sinh(m * u0 + eta0))
        Xp = -m / math.tanh(m * u0 + eta0)
        Xp0 = -math.sqrt(1.0 + m * m)
    else:
        X = -math.log(1.0 + u0)
        Xp = -1.0 / (1.0 + u0)
        Xp0 = -1.0
    if hk > 1e-13 and math.sqrt(hk) * u0 >= math.pi:
        return None
    S, Sp = S_k(hk, u0)
    if S <= 0.0:
        return None
    Y = hv * u0
    tpsi = gamma * (xi * X + 0.5 * alpha * Y)
    phi = gamma * (alpha * X - Y)
    tpsi_p = gamma * (xi * Xp + 0.5 * alpha * hv)
    tpsi_p0 = gamma * (xi * Xp0 + 0.5 * alpha * hv)
    R = (math.exp(-tpsi) / ((D - 3.0) * S)) ** (1.0 / (D - 3.0))
    b = math.exp(tpsi)
    Rp_over_R = (-tpsi_p - Sp / S) / (D - 3.0)
    I_2 = 2.0 * (-tpsi_p0 / xi - (D - 2.0) * Rp_over_R)
    return dict(R=R, b=b, phi=phi, I_2=I_2)


def test_2_electric_wormholes_and_stability():
    print("\n[TEST 2] Electric EMD wormholes: critical couplings, dI_2/dzeta = -lambda, and 2x2 static stability")
    print("  Critical dilaton couplings (alpha_temp < alpha_th < alpha_c):")
    for D in [4, 5, 6]:
        alpha_temp = (D - 3.0) * math.sqrt(2.0 / (D - 2.0))
        alpha_th = (D - 3.0) * math.sqrt(D / (D - 2.0))
        xc = brentq(lambda t: t / math.tan(t) - 1.0 / (D - 2.0), 1e-12, 0.5 * math.pi - 1e-12, xtol=1e-15)
        alpha_c = math.sqrt(2.0 * (D - 3.0) * (D - 2.0)) * xc
        assert 0.0 < alpha_temp < alpha_th < alpha_c
        print(f"    D={D}: alpha_temp={alpha_temp:.6f}, alpha_th={alpha_th:.6f}, alpha_c={alpha_c:.6f} (x_c={xc:.6f})")

    # Verify dI_2/dzeta = -lambda across (D, alpha)
    max_lam_err = 0.0
    for D, alpha in [(4, 0.0), (4, 0.5), (4, 1.0), (4, math.sqrt(3.0)), (4, 2.5), (5, 1.0), (6, 1.5)]:
        s1 = solve_electric_wormhole(D, alpha, 0.05)
        s2 = solve_electric_wormhole(D, alpha, 0.050005)
        dI_dz = (s2["I_2"] - s1["I_2"]) / (s2["zeta"] - s1["zeta"])
        lam_mid = 0.5 * (s1["lam"] + s2["lam"])
        rel = abs(dI_dz + lam_mid) / abs(lam_mid)
        max_lam_err = max(max_lam_err, rel)
    print(f"  Thermodynamic identity dI_2/dzeta = -lambda (7 cases): max rel err = {max_lam_err:.3e}")
    assert max_lam_err < 1e-7

    # Verify sign flip of k across alpha_c(D=4) = 2.331122
    s_below = solve_electric_wormhole(4, 2.0, 1e-3)
    s_above = solve_electric_wormhole(4, 2.5, 1e-3)
    assert s_below["hk"] > 0.0 and s_above["hk"] < 0.0
    print(f"  Branch sign flip across alpha_c(4): hk(a=2.0)={s_below['hk']:+.3e} > 0, hk(a=2.5)={s_above['hk']:+.3e} < 0")

    # Verify 2x2 static constraint-preserving Hessian positive definiteness
    min_eig_all = float("inf")
    max_grad_all = 0.0
    cases = [(4, 0.5, 0.005), (4, 0.5, 0.05), (4, 1.0, 0.005), (4, 1.0, 0.05),
             (4, math.sqrt(3.0), 0.005), (4, 2.5, 0.005), (5, 1.0, 0.005), (6, 1.0, 0.005)]
    for D, alpha, hq in cases:
        s0 = solve_electric_wormhole(D, alpha, hq)
        R0, phi0, z0 = s0["R_u0"], s0["phi_u0"], s0["zeta"]
        g0 = np.array([s0["hk"], s0["hv"], s0["u0"]])

        def I2_of(dlnR, dphi):
            Rt = R0 * math.exp(dlnR)
            bt = z0 / (Rt ** (D - 2.0))
            pt = phi0 + dphi
            def eqs(x):
                d = exterior_off_junction(D, alpha, x[0], x[1], x[2])
                if d is None:
                    return np.array([1e6, 1e6, 1e6])
                return np.array([math.log(d["R"] / Rt), math.log(d["b"] / bt), d["phi"] - pt])
            sol = root(eqs, g0, tol=1e-13, method="hybr")
            assert np.linalg.norm(sol.fun) < 1e-11
            return exterior_off_junction(D, alpha, *sol.x)["I_2"]

        h = 1e-4
        f00 = I2_of(0.0, 0.0)
        fp0, fm0 = I2_of(h, 0.0), I2_of(-h, 0.0)
        f0p, f0m = I2_of(0.0, h), I2_of(0.0, -h)
        fpp, fpm, fmp, fmm = I2_of(h, h), I2_of(h, -h), I2_of(-h, h), I2_of(-h, -h)
        gR, gp = (fp0 - fm0) / (2 * h), (f0p - f0m) / (2 * h)
        H = np.array([
            [(fp0 - 2 * f00 + fm0) / (h * h), (fpp - fpm - fmp + fmm) / (4 * h * h)],
            [(fpp - fpm - fmp + fmm) / (4 * h * h), (f0p - 2 * f00 + f0m) / (h * h)]
        ])
        eigs = np.linalg.eigvalsh(H)
        max_grad_all = max(max_grad_all, math.hypot(gR, gp))
        min_eig_all = min(min_eig_all, eigs[0])
        print(f"    Static Hessian D={D}, a={alpha:.3f}, hq={hq:.3f}: |grad|={math.hypot(gR,gp):.2e}, "
              f"eigs=({eigs[0]:+.4e}, {eigs[1]:+.4e})")
    assert max_grad_all < 1e-7
    assert min_eig_all > 0.0


# ---------------------------------------------------------------------------
# TEST 3: Regime I Prefactors, RN-EMD Crossover, Single-Boundary Action,
#         and Phase III (alpha >= alpha_th) Scaling Breakdown
# ---------------------------------------------------------------------------

def test_3_cumulants_and_prefactors():
    print("\n[TEST 3] Regime I asymptotic prefactors, exact single-boundary I_GC, & Phase III breakdown")
    # 3A: Single-boundary grand-canonical action identity
    max_1b_err = 0.0
    for D in [4, 5, 6]:
        xi = (D - 3.0) / (D - 2.0)
        for alpha in [0.0, 0.5, 1.0, math.sqrt(3.0)]:
            gamma = 1.0 / (xi + 0.5 * alpha * alpha)
            Phi_ext = math.sqrt(gamma)
            Phi = 0.6 * Phi_ext
            beta = 2.5
            u = (Phi / Phi_ext) ** 2 / (1.0 - (Phi / Phi_ext) ** 2)
            r_h = ((D - 3.0) * beta / (4.0 * math.pi)) * ((1.0 - (Phi / Phi_ext) ** 2) ** gamma)
            M = (r_h ** (D - 3.0)) * ((D - 3.0) * gamma * u + 0.5 * (D - 2.0))
            Q = (D - 3.0) * (r_h ** (D - 3.0)) * math.sqrt(gamma * u * (u + 1.0))
            S = 2.0 * math.pi * (r_h ** (D - 2.0)) * ((1.0 + u) ** gamma)
            I_direct = beta * (M - Phi * Q) - S
            I_formula = (2.0 * math.pi / (D - 3.0)) * (((D - 3.0) * beta / (4.0 * math.pi)) ** (D - 2.0)) * (
                (1.0 - (Phi / Phi_ext) ** 2) ** ((D - 3.0) * gamma)
            )
            max_1b_err = max(max_1b_err, abs(I_direct - I_formula))
    print(f"  Single-boundary grand-canonical identity (12 cases): max err = {max_1b_err:.3e}")
    assert max_1b_err < 1e-14

    # 3B: Regime I two-boundary prefactors C_b, C_R, and dimensionless F_max
    for D, alpha in [(4, 0.5), (4, 1.0), (5, 1.0), (6, 1.5)]:
        xi = (D - 3.0) / (D - 2.0)
        gamma = 1.0 / (xi + 0.5 * alpha * alpha)
        p_th = gamma * (D * xi - alpha * alpha / (D - 3.0))
        c_I = 1.0 / gamma + 0.5 * alpha * alpha / (D - 3.0)
        s = 2.0 / ((D - 3.0) * p_th)
        lq, x, sy2 = solve_asymptotic_constants(D, alpha)
        y = math.sqrt(abs(sy2))
        sigma_S = (math.sin(y) / y) if sy2 > 0 else (math.sinh(y) / y if sy2 < 0 else 1.0)
        C_b = ((x / (lq * math.sin(x))) ** (xi * gamma)) * math.exp(-gamma * alpha * alpha * lq / (2.0 * (D - 2.0)))
        C_R = (1.0 / (C_b * lq * sigma_S)) ** (1.0 / (D - 3.0))

        sol = solve_electric_wormhole(D, alpha, 1e-5)
        Cb_num = sol["b_over_beta"] / (1e-5 ** (xi * gamma))
        CR_num = sol["R_over_RQ"] / (1e-5 ** (0.5 * alpha * alpha * gamma / (D - 3.0)))

        delta = 1e-4
        hq_star = delta / ((1.0 + s) * c_I)
        F_ana = ((C_b ** (0.5 * D)) / C_R) ** (D - 3.0) * (s / (1.0 + s)) * delta * (hq_star ** (0.5 * (D - 3.0) * p_th))
        hs = np.linspace(0.6 * hq_star, 1.4 * hq_star, 33)
        Fs = [((d["b_over_beta"] ** (0.5 * D)) / d["R_over_RQ"]) ** (D - 3.0) * (1.0 + delta - d["I_ratio"])
              for d in (solve_electric_wormhole(D, alpha, h) for h in hs)]
        F_num = max(Fs)
        rel_F = abs(F_ana - F_num) / F_num
        print(f"  Regime I D={D}, a={alpha:.2f}: p_th={p_th:.4f}, c_I={c_I:.4f}, C_b={C_b:.6f} ({Cb_num:.6f}), "
              f"C_R={C_R:.6f} ({CR_num:.6f}), F_rel_err={rel_F:.2e}")
        assert abs(C_b - Cb_num) / C_b < 1e-3
        assert abs(C_R - CR_num) / C_R < 1e-3
        assert rel_F < 3e-3

    # 3C: RN-to-EMD crossover at D=4, alpha=0.1
    s_rn_like = solve_electric_wormhole(4, 0.1, 1e-1)
    s_emd_like = solve_electric_wormhole(4, 0.1, 1e-5)
    assert abs((s_rn_like["I_ratio"] - 1.0) / 1e-1 - 0.25) < 0.05
    assert abs((s_emd_like["I_ratio"] - 1.0) / 1e-5 - 0.51) < 0.03
    print(f"  RN-to-EMD crossover (D=4, a=0.1): (I/2bE-1)/hq goes from {(s_rn_like['I_ratio']-1)/1e-1:.4f} (hq=1e-1) "
          f"to {(s_emd_like['I_ratio']-1)/1e-5:.4f} (hq=1e-5, exact c_I=0.5100)")

    # 3D: Phase III (alpha >= alpha_th): verify p_th <= 0, nu_1 >= (D-1)(D-2)/2, and identical exponent
    #     for kappa_1^IR and kappa_2^IR plus exact cutoff ratio constants C_b, C_R
    print("  Phase III (alpha >= alpha_th): p_th <= 0 and identical exponent nu_1 for kappa_1^IR & kappa_2^IR:")
    for D, alpha in [(4, math.sqrt(2.0)), (4, math.sqrt(3.0)), (5, 2.0 * math.sqrt(5.0 / 3.0)), (5, 3.0)]:
        xi = (D - 3.0) / (D - 2.0)
        gamma = 1.0 / (xi + 0.5 * alpha * alpha)
        p_th = gamma * (D * xi - alpha * alpha / (D - 3.0))
        nu1 = 1.0 + (D - 2.0) * alpha * alpha / (2.0 * (D - 3.0))
        nu2_reg1 = 0.5 * (D - 1.0) * (D - 2.0)
        lq, x, sy2 = solve_asymptotic_constants(D, alpha)
        y = math.sqrt(abs(sy2))
        sigma_S = (math.sin(y) / y) if sy2 > 0 else (math.sinh(y) / y if sy2 < 0 else 1.0)
        C_b = ((x / (lq * math.sin(x))) ** (xi * gamma)) * math.exp(-gamma * alpha * alpha * lq / (2.0 * (D - 2.0)))
        C_R = (1.0 / (C_b * lq * sigma_S)) ** (1.0 / (D - 3.0))
        sol = solve_electric_wormhole(D, alpha, 1e-5)
        Cb_num = sol["b_over_beta"] / (1e-5 ** (xi * gamma))
        CR_num = sol["R_over_RQ"] / (1e-5 ** (0.5 * alpha * alpha * gamma / (D - 3.0)))
        assert p_th <= 1e-12
        assert nu1 >= nu2_reg1 - 1e-12
        assert abs(C_b - Cb_num) / C_b < 1e-3
        assert abs(C_R - CR_num) / C_R < 1e-3
        print(f"    D={D}, a={alpha:.4f}: p_th={p_th:+.4f} <= 0, nu_1={nu1:.4f} >= {nu2_reg1:.1f}, "
              f"C_b={C_b:.4f}, C_R={C_R:.4f}, 4pi*C_b/(D-3)={4*math.pi*C_b/(D-3):.4f}")


# ---------------------------------------------------------------------------
# TEST 4: Worldline Destabilization Phase Diagram, Exact z_crit(D, alpha),
#         and Universal Mutual-Force Identity
# ---------------------------------------------------------------------------

def test_4_worldline_and_mutual_force():
    print("\n[TEST 4] Universal mutual-force identity & exact worldline destabilization thresholds")
    # 4A: Universal mutual-force identity d/du(I_p/beta)|_{u=0} == F_{p, BH}
    max_mf_err = 0.0
    for D, alpha, eta, z in [(4, 1.0, 0.3, 0.8), (4, 1.0, 0.8, 0.8), (5, 0.7, 1.2, 0.6), (6, 1.5, -0.4, 1.1)]:
        xi = (D - 3.0) / (D - 2.0)
        gamma = 1.0 / (xi + 0.5 * alpha * alpha)
        m0 = 1.7
        Q = math.sqrt(gamma)
        q = z * m0 / math.sqrt(gamma)

        def Ip_b(u):
            X = -math.log(1.0 + u)
            return m0 * math.exp(gamma * (xi + alpha * eta) * X) + q * Q * (-1.0 / (1.0 + u))

        h = 1e-6
        dIp = (-Ip_b(2 * h) + 8 * Ip_b(h) - 8 * Ip_b(-h) + Ip_b(-2 * h)) / (12 * h)
        F_pBH = q * Q - xi * m0 * gamma - alpha * eta * m0 * gamma
        max_mf_err = max(max_mf_err, abs(dIp - F_pBH))
    print(f"  Universal mutual-force identity (4 cases): max err = {max_mf_err:.3e}")
    assert max_mf_err < 1e-9

    # 4B: Exact analytic vs numerical z_crit and z_crit^max at eta = alpha/2
    print("  Exact z_crit (dominant saddle) and z_crit^max (edge hq=delta/c_I) at eta = alpha/2:")
    for D, alpha in [(4, 0.5), (4, 1.0), (4, 1.2), (5, 1.0), (5, 2.0), (6, 1.5), (6, 3.5)]:
        xi = (D - 3.0) / (D - 2.0)
        gamma = 1.0 / (xi + 0.5 * alpha * alpha)
        p_th = gamma * (D * xi - alpha * alpha / (D - 3.0))
        s = 2.0 / ((D - 3.0) * p_th)
        c_I = 1.0 / gamma + 0.5 * alpha * alpha / (D - 3.0)
        lq, x, _ = solve_asymptotic_constants(D, alpha)

        def check_branch(r_q):
            kw = (x / lq) * r_q
            z_int = kw / math.sqrt(1.0 + kw * kw)
            if z_int >= math.cos(x):
                z_ana, mode = z_int, "interior"
            else:
                z_ana, mode = (kw / math.sin(x)) / (1.0 + r_q / (D - 2.0)), "neck"
            delta = 1e-5
            sol = solve_electric_wormhole(D, alpha, r_q * delta)
            _, w, th0 = sol["mode_X"]
            u0 = sol["u0"]
            Xp0 = sol["Xp0"]
            th_min = th0 - w * u0
            def min_Ip(z):
                th_star = math.asin(min(max(z, 0.0), 1.0))
                th_eval = min(max(th_star, th_min), th0)
                return w / math.cos(th_eval) + z * (-w * math.tan(th_eval) - Xp0 - (1.0 + delta))
            z_num = brentq(min_Ip, 1e-4, 0.999999, xtol=1e-13)
            assert abs(z_ana - z_num) < 1e-4, f"Mismatch D={D}, a={alpha}: ana={z_ana}, num={z_num}"
            return z_ana, z_num, mode

        z1a, z1n, m1 = check_branch(1.0 / ((1.0 + s) * c_I))
        z2a, z2n, m2 = check_branch(1.0 / c_I)
        assert z1a < 1.0 and z2a < 1.0
        print(f"    D={D}, a={alpha:.2f}: z_crit={z1a:.6f} (num {z1n:.6f}, {m1:8s}) | "
              f"z_crit^max={z2a:.6f} (num {z2n:.6f}, {m2:8s})")

    # 4C: Explicit verification of all three eta-regimes at D=4, alpha=1.0 (c_I=1.5, s=2, delta=1e-4)
    delta = 1e-4
    c_I_41 = 1.5
    sol = solve_electric_wormhole(4, 1.0, delta / (3.0 * c_I_41))
    _, w, th0 = sol["mode_X"]
    us = np.concatenate([[0.0], np.geomspace(1e-6, sol["u0"], 2000)])
    X_v = -np.log((1.0 / w) * np.cos(w * us - th0))
    Y_v = sol["hv"] * us
    tpsi_v = 0.5 * (X_v + Y_v)
    phi_v = X_v - Y_v
    Phi_v = w * np.tan(w * us - th0) - sol["Xp0"]
    # (i) eta < alpha/2: self-repulsive subextremal (eta=0, z=0.95 > z_RFC=1/sqrt(2)=0.7071) fails to destabilize
    min_sr_sub = float(np.min(np.exp(tpsi_v) + 0.95 * (Phi_v - (1.0 + delta))))
    # (ii) superextremal self-attractive (eta=2.0, z=1.05 < z_RFC=sqrt(8.5)=2.915) destabilizes near infinity
    Ip_sa_sup_inf = 1.0 - 1.05 * (1.0 + delta)
    # (iii) eta = alpha/2 = 0.5: strictly subextremal, strictly self-attractive (z=0.85 < 1 = z_RFC, z > z_crit^max=0.7656)
    #       destabilizes EVERY positivity-violating wormhole hq in (0, delta/c_I)
    max_min_Ip_all_wh = -float("inf")
    for frac in [0.05, 0.25, 1.0 / 3.0, 0.6, 0.9, 0.99]:
        s_wh = solve_electric_wormhole(4, 1.0, frac * delta / c_I_41)
        _, ww, t0 = s_wh["mode_X"]
        th_min = t0 - ww * s_wh["u0"]
        th_eval = min(max(math.asin(0.85), th_min), t0)
        val = ww / math.cos(th_eval) + 0.85 * (-ww * math.tan(th_eval) - s_wh["Xp0"] - (1.0 + delta))
        max_min_Ip_all_wh = max(max_min_Ip_all_wh, val)
    # (iv) eta > alpha/2: bulk scalarization (eta=1.5, z=0.50 << z_RFC=sqrt(5)=2.236) destabilizes even at delta=0
    min_scal = float(np.min(np.exp(tpsi_v + 1.5 * phi_v) + 0.50 * (Phi_v - (1.0 + delta))))
    min_scal_d0 = float(np.min(np.exp(tpsi_v + 1.5 * phi_v) + 0.50 * (Phi_v - 1.0)))
    assert min_sr_sub > 0.0
    assert Ip_sa_sup_inf < 0.0
    assert max_min_Ip_all_wh < 0.0
    assert abs(min_scal - (-0.0625)) < 1e-3 and min_scal_d0 < -0.06
    print(f"  D=4, a=1.0 three-regime checks (delta=1e-4):")
    print(f"    eta=0 < a/2, self-repulsive subextremal (z=0.95 > z_RFC=0.7071): min I_p/(b m0) = {min_sr_sub:+.5e} > 0 (NO instability)")
    print(f"    eta=2, superextremal self-attractive (z=1.05 < z_RFC=2.915):     I_p(inf)/(b m0) = {Ip_sa_sup_inf:+.5e} < 0 (DESTABILIZES)")
    print(f"    eta=0.5 = a/2, subextremal self-attractive (z=0.85 < 1=z_RFC):   max_hq min I_p/(b m0) = {max_min_Ip_all_wh:+.5e} < 0 (DESTABILIZES ALL hq<d/c_I)")
    print(f"    eta=1.5 > a/2, subextremal self-attractive (z=0.50 << z_RFC):    min I_p/(b m0) = {min_scal:+.6f} (delta=0: {min_scal_d0:+.6f}, exact -0.062500)")


# ---------------------------------------------------------------------------
# TEST 5: 4D Dyonic EMD (alpha=1 Exact 2-Bdry Wormholes, Exact B_BH(alpha) Sandwich,
#         Diagonal CHC Worldline Tests) & Global Spectator-Modulus Two-Fermion Spectrum
# ---------------------------------------------------------------------------

def dyonic_u_from_E(A, E, t):
    if E < -1e-13:
        w = math.sqrt(-E)
        if w >= math.sqrt(A):
            return None
        return (math.acos(w / math.sqrt(A)) - math.atan(t / w)) / w
    elif E > 1e-13:
        m = math.sqrt(E)
        if m >= t:
            return None
        return (math.atanh(m / t) - math.asinh(m / math.sqrt(A))) / m
    return 1.0 / t - 1.0 / math.sqrt(A)


def dyonic_E_from_u(A, u0, t):
    E_min = -A * (1.0 - 1e-13)
    E_max = (t * t) * (1.0 - 1e-13)
    u_zero = dyonic_u_from_E(A, 0.0, t)
    if u0 < u_zero:
        lo, hi = E_min, 0.0
        while True:
            ul = dyonic_u_from_E(A, lo, t)
            if ul is not None and ul <= u0:
                break
            lo = 0.5 * (lo + hi)
        return brentq(lambda E: dyonic_u_from_E(A, E, t) - u0, lo, hi, xtol=1e-14)
    else:
        lo, hi = 0.0, E_max
        while True:
            uh = dyonic_u_from_E(A, hi, t)
            if uh is not None and uh >= u0:
                break
            hi = 0.5 * (hi + E_max)
        return brentq(lambda E: dyonic_u_from_E(A, E, t) - u0, lo, hi, xtol=1e-14)


def solve_dyonic_a1_2bdry(Qe, Qm, q0, Om2=4.0 * math.pi):
    """Exact 4D dyonic alpha=1 constrained 2-boundary wormhole (units: kappa_4 = 1, beta = 1, Omega_2 = 4 pi)."""
    Ae, Am, t = Qe * Qe, Qm * Qm, 0.5 * q0

    def eval_u(u0):
        Ee = dyonic_E_from_u(Ae, u0, t)
        Em = dyonic_E_from_u(Am, u0, t)
        k = -0.5 * (Ee + Em)
        if k > 1e-13 and math.sqrt(k) * u0 >= 0.5 * math.pi:
            return None
        S, Sp = S_k(k, u0)
        return dict(u0=u0, Ee=Ee, Em=Em, k=k, S=S, Sp=Sp, res=Sp / S - q0)

    u_scale = 1.0 / math.sqrt(q0 * math.sqrt(Qe * Qm))
    us = np.geomspace(1e-3 * u_scale, 50.0 * u_scale, 400)
    prev = None
    for u in us:
        d = eval_u(u)
        if d is not None and prev is not None and d["res"] * prev["res"] <= 0.0:
            ur = brentq(lambda x: eval_u(x)["res"], prev["u0"], u, xtol=1e-14)
            st = eval_u(ur)
            def X_vals(A, E):
                if E < -1e-13:
                    w = math.sqrt(-E)
                    th = math.acos(w / math.sqrt(A))
                    return -math.log((math.sqrt(A) / w) * math.cos(w * ur - th)), -math.sqrt(A - w * w)
                elif E > 1e-13:
                    m = math.sqrt(E)
                    et = math.asinh(m / math.sqrt(A))
                    return -math.log((math.sqrt(A) / m) * math.sinh(m * ur + et)), -math.sqrt(A + m * m)
                return -math.log(1.0 + math.sqrt(A) * ur), -math.sqrt(A)
            pe, pep0 = X_vals(Ae, st["Ee"])
            pm, pmp0 = X_vals(Am, st["Em"])
            tpsi = 0.5 * (pe + pm)
            phi = pe - pm
            E_ADM = -(pep0 + pmp0)
            I_2 = 2.0 * (E_ADM + q0)
            R_u0 = math.exp(-tpsi) / (Om2 * st["S"])
            b = math.exp(tpsi)
            zeta = Om2 * R_u0 * R_u0 * b
            lam = -2.0 * q0 / zeta
            st.update(E_ADM=E_ADM, I_2=I_2, R_u0=R_u0, b=b, zeta=zeta, lam=lam, phi_u0=phi)
            return st
        prev = d
    raise RuntimeError("No dyonic root")


def test_5_dyonic_and_spectator():
    print("\n[TEST 5] 4D dyonic EMD wormholes, exact B_BH(alpha) sandwich, diagonal CHC tests, & spectator-modulus model")
    # 5A: Exact 4D dyonic alpha=1 constrained 2-boundary wormhole & dI_2/dzeta = -lambda (with Omega_2 = 4 pi)
    Om2 = 4.0 * math.pi
    s1 = solve_dyonic_a1_2bdry(4.0, 1.0, 0.05, Om2=Om2)
    s2 = solve_dyonic_a1_2bdry(4.0, 1.0, 0.05001, Om2=Om2)
    dI_dz = (s2["I_2"] - s1["I_2"]) / (s2["zeta"] - s1["zeta"])
    lam_mid = 0.5 * (s1["lam"] + s2["lam"])
    rel = abs(dI_dz + lam_mid) / abs(lam_mid)
    s_small = solve_dyonic_a1_2bdry(4.0, 1.0, 1e-4, Om2=Om2)
    R_ext_exact = math.sqrt(4.0 * 1.0) / Om2  # kappa_4 * sqrt(Qe Qm) / (4 pi)
    print(f"  4D dyonic a=1 (Qe=4, Qm=1, Omega_2=4pi): dI_2/dzeta={dI_dz:.8f} vs -lam={-lam_mid:.8f} (rel err={rel:.2e})")
    print(f"    Near-extremal q0=1e-4: R/R_ext={s_small['R_u0']/R_ext_exact:.6f} (R_ext=sqrt(Qe Qm)/(4pi)={R_ext_exact:.6f}), "
          f"b/beta={s_small['b']:.6f} (exact {math.sqrt(1e-4/5.0):.6f}), phi_u0={s_small['phi_u0']:.5f} (phi_h={math.log(0.25):.5f})")
    assert rel < 1e-8
    assert abs(s_small["R_u0"] / R_ext_exact - 1.0) < 1e-3
    assert abs(s_small["b"] - math.sqrt(1e-4 / 5.0)) / s_small["b"] < 2e-3

    # 5B: 4D dyonic extremal mass ODE (both bulk radial ODE and exact 1st-order ODE f^2 + f'^2 = cosh(2 alpha x))
    #     Verifies the exact black hole region sandwich B_RN cneq B_BH(alpha) cneq {|Ze|+|Zm|<=1} for 0 < alpha < 1
    print("  4D dyonic black hole region B_BH(alpha) via exact 1st-order ODE f^2 + f'^2 = cosh(2 alpha x):")
    for alpha in [0.3, 0.5, 0.8, 1.0, math.sqrt(3.0)]:
        c2 = (-1.0 + math.sqrt(1.0 + 8.0 * alpha * alpha)) / 4.0
        c4 = ((2.0 / 3.0) * (alpha ** 4) - c2 * c2) / (2.0 + 16.0 * c2)
        x0 = 1e-5
        f0 = 1.0 + c2 * x0 * x0 + c4 * (x0 ** 4)
        def rhs_f(x, y):
            return [math.sqrt(max(math.cosh(2.0 * alpha * x) - y[0] * y[0], 0.0))]
        x_max = 8.0 / alpha  # Qm/Qe = exp(-16) ~ 1.13e-7
        sol_f = solve_ivp(rhs_f, [x0, x_max], [f0], method="DOP853", rtol=1e-13, atol=1e-14, max_step=0.05)
        xs, fs = sol_f.t, sol_f.y[0]
        m_over_sum = fs / np.cosh(alpha * xs)
        r = np.exp(-2.0 * alpha * xs)
        Ze = 1.0 / ((1.0 + r) * m_over_sum)
        Zm = r / ((1.0 + r) * m_over_sum)
        Z_L1 = Ze + Zm
        Z_L2 = np.sqrt(Ze * Ze + Zm * Zm)
        Z_axis = math.sqrt(0.5 * (1.0 + alpha * alpha))
        gamma = 2.0 / (1.0 + alpha * alpha)
        M_diag_over_sep = 1.0 / math.sqrt(gamma)  # M_ext(Q,Q) / (M_ext(Q,0) + M_ext(0,Q)) = sqrt((1+a^2)/2)
        print(f"    a={alpha:.4f}: Z_axis={Z_axis:.6f} (num {Ze[-1]:.6f}), M(Q,Q)/M_sep={M_diag_over_sep:.6f}, "
              f"min/max(Ze+Zm)=({np.min(Z_L1):.6f}, {np.max(Z_L1):.6f}), min/max|Z|=({np.min(Z_L2):.6f}, {np.max(Z_L2):.6f})")
        assert abs(Ze[-1] - Z_axis) < 1e-4
        if alpha < 1.0:
            # Strict sandwich: B_RN cneq B_BH(alpha) cneq {|Ze|+|Zm| <= 1}
            assert np.all(Z_L1[1:] < 1.0 + 1e-12) and np.min(Z_L1) < 1.0 - 1e-2
            assert np.all(Z_L2[1:] > 1.0 / math.sqrt(2.0) - 1e-12) and np.max(Z_L2) > 1.0 / math.sqrt(2.0) + 1e-2
            assert M_diag_over_sep < 1.0
        elif abs(alpha - 1.0) < 1e-6:
            assert np.max(np.abs(Z_L1 - 1.0)) < 1e-6
        else:
            ref = (1.0 / math.sqrt(2.0)) * ((1.0 + r ** (2.0 / 3.0)) ** 1.5) / (1.0 + r)
            assert np.max(np.abs(m_over_sum - ref)) < 1e-8
            assert np.all(Z_L1[1:] > 1.0 - 1e-12)

    # Cross-check bulk 4D radial extremal ODE against 1st-order ODE at alpha = 0.5
    alpha = 0.5
    lam = 0.5 * (-1.0 + math.sqrt(1.0 + 8.0 * alpha * alpha))
    eps = 1e-5
    denom = 4 * lam * lam + 2 * lam - 2.0
    y0 = 0.5 * alpha * alpha * eps * eps / denom
    phis0 = -lam * eps
    ys0 = 1.0 - math.sqrt(math.exp(2 * y0) * math.cosh(alpha * eps) - 0.25 * phis0 * phis0)
    def rhs_bulk(s, Y):
        y, ys, ph, phs = Y
        e2 = math.exp(2 * y)
        return [ys, ys + e2 * math.cosh(alpha * ph) - 1.0, phs, phs + 2.0 * alpha * e2 * math.sinh(alpha * ph)]
    sol_b = solve_ivp(rhs_bulk, [0.0, -40.0], [y0, ys0, eps, phis0], method="DOP853", rtol=1e-13, atol=1e-14)
    yb, ysb, phb, phsb = sol_b.y
    cons = float(np.max(np.abs(2 * (ysb - 1) ** 2 + 0.5 * phsb ** 2 - 2 * np.exp(2 * yb) * np.cosh(alpha * phb))
                        / (2 * np.exp(2 * yb) * np.cosh(alpha * phb))))
    m_bulk = (1.0 - ysb[-1]) / (math.exp(yb[-1]) * math.cosh(0.5 * alpha * phb[-1]))
    r_bulk = math.exp(-alpha * phb[-1])
    x_bulk = -0.5 * math.log(r_bulk) / alpha
    sol_f_cmp = solve_ivp(lambda x, y: [math.sqrt(max(math.cosh(2 * alpha * x) - y[0] ** 2, 0.0))],
                          [1e-5, x_bulk], [1.0 + ((-1 + math.sqrt(3)) / 4) * 1e-10],
                          method="DOP853", rtol=1e-13, atol=1e-14)
    m_1st = sol_f_cmp.y[0][-1] / math.cosh(alpha * x_bulk)
    assert cons < 1e-11 and abs(m_bulk - m_1st) < 1e-8
    print(f"  4D bulk vs 1st-order ODE cross-check (a=0.5, Qm/Qe={r_bulk:.4f}): cons={cons:.2e}, "
          f"M/(Qe+Qm)={m_bulk:.8f} vs {m_1st:.8f} (diff={abs(m_bulk-m_1st):.2e})")

    # 5C: Exact 4D constant-dilaton double-extremal dyonic wormhole worldline tests (alpha=0.5, delta=1e-4)
    #     Here 1/sqrt(2) = 0.707107 < Z_axis = sqrt((1+a^2)/2) = 0.790569 < 1 (diagonal directional CHC).
    delta = 1e-4
    Phi_rat = 1.0 + delta
    x_star = (3.0 * Phi_rat + math.sqrt(9.0 * Phi_rat ** 2 - 5.0)) / 5.0
    M_rat = (x_star + 2.0 / x_star) / 3.0
    ys_grid = np.linspace(0.0, 1.0 / x_star, 5000)
    f_rn = (ys_grid - M_rat) ** 2 + (1.0 - M_rat ** 2)
    def min_Ip_diag_dyon(Ze, Zm):
        # I_p(r)/(beta m) = sqrt(f_RN(y)) + (|Ze|+|Zm|)*(y - (1 + delta)), independent of eta
        return float(np.min(np.sqrt(f_rn) + (abs(Ze) + abs(Zm)) * (ys_grid - Phi_rat)))
    def self_force_4d(Ze, Zm, eta):
        # F_II / (kappa_4^2 m^2) = Ze^2 + Zm^2 - 1/2 - 2 eta^2
        return Ze * Ze + Zm * Zm - 0.5 - 2.0 * eta * eta

    Z_axis_05 = math.sqrt(0.5 * (1.0 + 0.5 ** 2))
    # (i) Purely electric self-repulsive SUBEXTREMAL: 1/sqrt(2) < Ze=0.75 < Z_axis=0.7906
    Ip_a, F_a = min_Ip_diag_dyon(0.75, 0.0), self_force_4d(0.75, 0.0, 0.0)
    # (ii) Purely electric self-repulsive INDIVIDUALLY SUPEREXTREMAL yet failing diagonal CHC: Z_axis < Ze=0.90 < 1
    Ip_b, F_b = min_Ip_diag_dyon(0.90, 0.0), self_force_4d(0.90, 0.0, 0.0)
    # (iii) Diagonal dyon saturating diagonal CHC (Ze=Zm=0.50), eta=1 (strictly self-attractive)
    Ip_c, F_c = min_Ip_diag_dyon(0.50, 0.50), self_force_4d(0.50, 0.50, 1.0)
    # (iv) Purely electric exceeding diagonal CHC (Ze=1.05, Zm=0), eta=2 (strictly self-attractive)
    Ip_d, F_d = min_Ip_diag_dyon(1.05, 0.0), self_force_4d(1.05, 0.0, 2.0)
    assert 1.0 / math.sqrt(2.0) < 0.75 < Z_axis_05 < 0.90 < 1.0
    assert F_a > 0.0 and Ip_a > 0.0
    assert F_b > 0.0 and Ip_b > 0.0
    assert F_c < 0.0 and Ip_c < 0.0
    assert F_d < 0.0 and Ip_d < 0.0
    print(f"  4D diagonal dyonic worldline tests (a=0.5, Z_axis={Z_axis_05:.6f}, delta=1e-4):")
    print(f"    (a) Electric self-repulsive SUBEXTREMAL (Ze=0.75, eta=0):                 F_II={F_a:+.4f}>0, min I_p/(bm)={Ip_a:+.5e}>0 (NO instab.)")
    print(f"    (b) Electric self-repulsive SUPEREXTREMAL failing diag CHC (Ze=0.90,e=0): F_II={F_b:+.4f}>0, min I_p/(bm)={Ip_b:+.5e}>0 (NO instab.)")
    print(f"    (c) Diagonal dyon saturating diag CHC (Ze=Zm=0.50, eta=1):                F_II={F_c:+.4f}<0, min I_p/(bm)={Ip_c:+.5e}<0 (DESTABILIZES)")
    print(f"    (d) Electric exceeding diag CHC (Ze=1.05, eta=2):                         F_II={F_d:+.4f}<0, min I_p/(bm)={Ip_d:+.5e}<0 (DESTABILIZES)")

    # 5D: Global spectator-modulus TWO-SPECIES C^infty Dirac fermion spectrum:
    #     At least ONE species is strictly superextremal everywhere on R (and S^1) (satisfying WGC and
    #     the necessary wormhole-destabilization condition), while BOTH species are strictly self-attractive
    #     everywhere (violating RFC everywhere). Neither species alone is superextremal everywhere!
    #     Units: k_N = 1, G_{chi chi} = 1, q = 1 => M_0 = q/sqrt(k_N) = 1.
    M0, M1, c = 1.0, 1.2, 1.2
    chis = np.linspace(0.0, 2.0 * math.pi / c, 20001)
    m1, y1 = M1 * np.sin(c * chis), c * M1 * np.cos(c * chis)
    m2, y2 = M1 * np.cos(c * chis), -c * M1 * np.sin(c * chis)
    F11 = 1.0 - (m1 ** 2 + y1 ** 2)
    F22 = 1.0 - (m2 ** 2 + y2 ** 2)
    max_self_force = max(float(np.max(F11)), float(np.max(F22)))
    max_lightest_mass = float(np.max(np.minimum(np.abs(m1), np.abs(m2))))
    max_m1 = float(np.max(np.abs(m1)))
    max_m2 = float(np.max(np.abs(m2)))
    theta_star = math.asin(M0 / M1)
    frac_sup1_ana = 2.0 * theta_star / math.pi
    frac_both_ana = 4.0 * theta_star / math.pi - 1.0
    frac_sup1_num = float(np.mean(np.abs(m1[:-1]) < M0))
    frac_both_num = float(np.mean((np.abs(m1[:-1]) < M0) & (np.abs(m2[:-1]) < M0)))
    exact_max_F = 1.0 - M1 * M1
    exact_max_m = M1 / math.sqrt(2.0)
    print(f"  Global 2-species C^infty Dirac spectrum (M0={M0}, M1={M1}, c={c}, theta_*={theta_star:.6f} rad):")
    print(f"    max F_ii over i=1,2 and all chi = {max_self_force:+.6f} (exact {exact_max_F:+.6f} < 0; BOTH self-attractive EVERYWHERE)")
    print(f"    max_chi min(|m_1|,|m_2|)        = {max_lightest_mass:.6f} (exact {exact_max_m:.6f} < M_0=1; AT LEAST ONE superextremal EVERYWHERE)")
    print(f"    max |m_1| = {max_m1:.6f} > M_0, max |m_2| = {max_m2:.6f} > M_0 (NEITHER alone is superextremal everywhere)")
    print(f"    Superextremal fraction per species = {frac_sup1_num:.6f} (exact {frac_sup1_ana:.6f}); both simultaneously = {frac_both_num:.6f} (exact {frac_both_ana:.6f})")
    assert abs(max_self_force - exact_max_F) < 1e-8 and max_self_force < 0.0
    assert abs(max_lightest_mass - exact_max_m) < 1e-6 and max_lightest_mass < M0
    assert max_m1 > M0 and max_m2 > M0
    assert abs(frac_sup1_num - frac_sup1_ana) < 1e-3 and abs(frac_both_num - frac_both_ana) < 1e-3

    # 5E: Verify linear-in-eps near-extremal EMD BH energy shift (relevant for Cotler-Jensen proper-length wormholes):
    #     M(Q, eps)/M_ext = 1 + (alpha^2 / (4 xi)) * eps + O(eps^2) where eps = z_0 / z_h = 1 / u.
    eps = 1e-5
    u = 1.0 / eps
    for D, alpha in [(4, 0.0), (4, 0.5), (4, 1.0), (4, math.sqrt(3.0)), (5, 1.0)]:
        xi = (D - 3.0) / (D - 2.0)
        gamma = 1.0 / (xi + 0.5 * alpha * alpha)
        M_ratio = (u + 1.0 / (2.0 * xi * gamma)) / math.sqrt(u * (u + 1.0))
        expected_slope = alpha * alpha / (4.0 * xi)
        if alpha == 0.0:
            assert abs((M_ratio - 1.0) / (eps * eps) - 0.125) < 1e-3
        else:
            slope_num = (M_ratio - 1.0) / eps
            assert abs(slope_num - expected_slope) / expected_slope < 1e-3
    print("  Near-extremal EMD BH linear mass shift M/M_ext = 1 + (alpha^2/(4 xi)) eps + O(eps^2) verified (RN quadratic 1+eps^2/8).")


def main():
    t0 = time.time()
    print("============================================================================")
    print("PC-001695 Verification Suite: Constrained EMD Wormholes, WGC vs. RFC")
    print("============================================================================")
    test_1_emd_eoms()
    test_2_electric_wormholes_and_stability()
    test_3_cumulants_and_prefactors()
    test_4_worldline_and_mutual_force()
    test_5_dyonic_and_spectator()
    print(f"\nALL TESTS PASSED in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
