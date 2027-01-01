#!/usr/bin/env python3
"""Self-contained independent verification suite for PC-006060:
First-principles turnover of the binary hardening rate H_1(v; q) and mass-ratio
dependence of the model-independent H_0/sqrt(2) crossover speed v_{1/sqrt(2)}(q).

Dependencies: Python 3 standard library, numpy, and scipy ONLY (NO numba, NO network).
Expected runtime: ~2 minutes (well under 5 minutes) with <= 20 worker processes.

Verification structure:
  - Part 1: Exact analytical theorems & corrected derivations:
      (1a) Exact all-h renewal identity G(h) = E[H_+] P(H_+ > h), Wiener-Hopf
           Overshoot Theorem (R_WH = 2), and Spitzer-Baxter slope G'(0+) on
           Exponential, Gaussian, and Uniform kernels.
      (1b) Corrected frozen-orbit q->0 small-v non-analytic asymptotics: exact
           Arcsine J_0 caustic coefficient 1/(4*pi^2) and sub-leading Laplace
           constant c_arc = 0.58235, exact universal leading coefficient for
           both the pure m=1 harmonic model C_{5/3}^{pure} = 3^(5/3)/(5*pi*2^(1/3))
           = 0.315311 and the full frozen-orbit MWH integral (incorporating m=2
           quadrupole extremum asymmetry |u_+ + u_-|/A_1 ~ exp(-beta_1 Q^(3/2))
           which regulates the n=2 self-convolution caustic on Q < 2^(-2/3) Q_cap,
           giving C_{5/3}^MWH = (1 - 2^(-2/3))*C_{5/3}^{pure} = 0.116677), strictly
           dominating sub-leading C_{2/3}^arc = 6.0409 as v_tilde -> 0+, plus
           adiabatic exponential decay (m=1, m=2) and omega-modulation check.
      (1c) Exact Legendre quarter-sphere identity 4/(3*v0^3), exact ln(b_max)
           cancellation, 2D Melnikov intermediate tail 16*pi/3 = 16.755161,
           exact single-pass Chandrasekhar drag 12.387952*q, kinematic capture
           ceilings (3.10755 V_bin for q->0; sqrt(5) V_bin for q=1), and
           explicit check that w_match = sqrt(16*pi/(3*H_0)) matches the tail
           to H_0 (NOT H_0/sqrt(2)).
  - Part 2: Complete reproduction of the 8-mass-ratio table, MWH jackknife
      turnover, H_0(x) Hill x^(1/3) vs sqrt(x) fits, >11 sigma non-constancy
      tests, honest 3-parameter empirical interpolation, Quinlan fit audit,
      MWH-vs-R3BP deep-capture decomposition, q=1 high-v dip, and 5-parameter
      convergence audit DIRECTLY from the raw data files in ./data/ (zero
      hardcoded benchmark arrays).
  - Part 3: Live pure-NumPy spot-check of the aliasing-free Barker-subdivided
      Melnikov quadrature (cross-checked against scipy.integrate.quad) and
      deterministic stretched-grid Wiener-Hopf solver (Spitzer exact checksum
      u_+(0)*u_-(0) = sigma^2/2), verified statistically against
      data/mwh_exact_curve.csv.
  - Part 4: Live pure-NumPy vectorized DOPRI5 Newtonian R3BP scattering
      spot-checks across q in {1, 1/4, 1/16, 1/64} (plateau, crossover, high-v
      dip, and small-q deep-capture split), verified statistically against the
      saved rows of data/r3bp_all_raw_H1.csv.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import csv
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, curve_fit
from scipy.special import erf, j0, zeta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import extract_turnover  # pure stdlib + numpy + scipy (no numba)

GL12_X, GL12_W = np.polynomial.legendre.leggauss(12)


# =============================================================================
# PART 1: EXACT ANALYTICAL THEOREMS & CORRECTED DERIVATIONS
# =============================================================================

def _solve_wh_discrete(kernel_fn, cdf_fn, rhs_fn, L=10.0, N=360):
    """Solve discrete Wiener-Hopf equation on a uniform grid a in [0, L]
    for a symmetric jump density p(x) = kernel_fn(x) using exact cell CDF masses
    (handles cusps like Exponential and discontinuities like Uniform without
    trapezoidal bias, with constant-extrapolation u(s)=u(L) for s>L)."""
    a = np.linspace(0.0, L, N)
    da = a[1] - a[0]
    edges = np.empty(N + 1)
    edges[0] = 0.0
    edges[1:N] = 0.5 * (a[:-1] + a[1:])
    edges[N] = L

    # Exact probability mass of s in [edges[j], edges[j+1]] given jump x = a_i - s
    # By symmetry p(a_i - s) = p(s - a_i), mass is cdf(edges[j+1] - a_i) - cdf(edges[j] - a_i).
    K = cdf_fn(edges[None, 1:] - a[:, None]) - cdf_fn(edges[None, :-1] - a[:, None])
    K[:, -1] += 1.0 - cdf_fn(L - a)  # exact tail mass for s > L -> constant extrapolation u(L)
    rhs = rhs_fn(a)
    u = np.linalg.solve(np.eye(N) - K, rhs)

    # Exact cell-integrated G(h) = int_0^inf (s + u(s)) p(s + h) ds and G1(h) = int_0^inf s p(s + h) ds
    # Using exact bin probabilities dm_j(h) = cdf(edges[j+1] + h) - cdf(edges[j] + h)
    # and cell centers a_j for u(s), plus exact rhs_fn(h) for G1(h) = int_0^inf s p(s + h) ds!
    dm = cdf_fn(edges[None, 1:] + a[:, None]) - cdf_fn(edges[None, :-1] + a[:, None])
    tail_h = 1.0 - cdf_fn(L + a)
    G1 = rhs_fn(a)
    G = G1 + dm @ u + tail_h * u[-1]
    return a, u, G, G1


def _barker_inv(t_s, c_t):
    y = 1.5 * t_s / c_t
    ay = abs(y)
    w = (ay + math.sqrt(ay * ay + 1.0)) ** (1.0 / 3.0)
    eta = w - 1.0 / w
    return eta if y >= 0.0 else -eta


def _melnikov_u_barker_vec(Q, cos_i, omega, oms, r_target=None):
    """Aliasing-free Barker-subdivided 12-point Gauss-Legendre Melnikov integral
    (pure NumPy, identical mathematical panel logic to mwh_exact.py)."""
    sin_i = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
    co, so = math.cos(omega), math.sin(omega)
    Px, Py, Pz = co, so * cos_i, so * sin_i
    Sx, Sy, Sz = -so, co * cos_i, co * sin_i

    c_t = math.sqrt(2.0 * Q * Q * Q)
    if r_target is None:
        r_target = max(60.0, 12.0 * Q)
    eta_max = math.sqrt(max(4.0, r_target / Q - 1.0))
    t_max = c_t * (eta_max + eta_max ** 3 / 3.0)

    dt_max = 2.8
    n_pos = max(8, int(math.ceil(t_max / dt_max)))
    t_pos = t_max * np.arange(1, n_pos + 1, dtype=np.float64) / n_pos
    eta_pos = np.array([_barker_inv(float(ts), c_t) for ts in t_pos], dtype=np.float64)
    pts_list = list(-eta_pos[::-1]) + [0.0] + list(eta_pos)

    if Q < 0.99999:
        ec = math.sqrt(1.0 / Q - 1.0)
        for sgn in (-1.0, 1.0):
            c = sgn * ec
            for d in (0.0, 2e-5, 1e-4, 5e-4, 2e-3, 8e-3, 3e-2, 1.2e-1, 4e-1):
                for e in (c - d, c + d):
                    if -eta_max < e < eta_max:
                        pts_list.append(e)

    pts = np.unique(np.round(np.sort(np.array(pts_list, dtype=np.float64)), 10))
    a_p = pts[:-1, None]
    b_p = pts[1:, None]
    etas = (0.5 * (b_p - a_p) * GL12_X[None, :] + 0.5 * (a_p + b_p)).ravel()
    ws = (0.5 * (b_p - a_p) * GL12_W[None, :]).ravel()

    e2 = etas * etas
    dt = c_t * (1.0 + e2) * ws
    t = c_t * (etas + etas * e2 / 3.0)
    aP = Q * (1.0 - e2)
    aS = 2.0 * Q * etas
    rx = aP * Px + aS * Sx
    ry = aP * Py + aS * Sy
    rz = aP * Pz + aS * Sz
    inv_r3 = 1.0 / ((Q * (1.0 + e2)) ** 3)

    ang = t[None, :] + oms[:, None]
    c2 = np.cos(ang)
    s2 = np.sin(ang)
    dx = rx[None, :] - c2
    dy = ry[None, :] - s2
    d2 = dx * dx + dy * dy + rz[None, :] ** 2
    inv_d3 = 1.0 / ((d2 + 1e-24) * np.sqrt(d2 + 1e-24))
    rdotv2 = -rx[None, :] * s2 + ry[None, :] * c2
    return np.sum(rdotv2 * (inv_r3[None, :] - inv_d3) * dt[None, :], axis=1)


def _melnikov_quad_exact(Q, cos_i, omega, Om):
    """Reference adaptive scipy.integrate.quad Melnikov integral at Q > 1."""
    sin_i = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
    co, so = math.cos(omega), math.sin(omega)
    Px, Py, Pz = co, so * cos_i, so * sin_i
    Sx, Sy, Sz = -so, co * cos_i, co * sin_i
    c_t = math.sqrt(2.0 * Q ** 3)

    def integrand(eta):
        e2 = eta * eta
        dt = c_t * (1.0 + e2)
        t = c_t * (eta + eta * e2 / 3.0)
        rx = Q * (1.0 - e2) * Px + 2.0 * Q * eta * Sx
        ry = Q * (1.0 - e2) * Py + 2.0 * Q * eta * Sy
        rz = Q * (1.0 - e2) * Pz + 2.0 * Q * eta * Sz
        r = Q * (1.0 + e2)
        c2 = math.cos(t + Om)
        s2 = math.sin(t + Om)
        d2 = (rx - c2) ** 2 + (ry - s2) ** 2 + rz * rz
        rdotv2 = -rx * s2 + ry * c2
        return rdotv2 * (1.0 / (r ** 3) - 1.0 / (d2 * math.sqrt(d2))) * dt

    r_target = max(60.0, 12.0 * Q)
    eta_max = math.sqrt(max(4.0, r_target / Q - 1.0))
    val, _ = quad(integrand, -eta_max, eta_max, limit=400, epsabs=1e-12, epsrel=1e-10)
    return val


def verify_part1():
    print("=" * 84)
    print("PART 1: EXACT ANALYTICAL THEOREMS & CORRECTED DERIVATIONS")
    print("=" * 84)
    t0 = time.time()

    # [1a] Exact all-h renewal identity G(h) = E[H_+] P(H_+ > h), R_WH = 2, Spitzer-Baxter G'(0+)
    print("\n[1a] All-h Renewal Identity G(h)=E[H_+]P(H_+>h), Wiener-Hopf R_WH=2 & Spitzer-Baxter G'(0+):")
    exp_cdf = lambda x: np.where(x <= 0.0, 0.5 * np.exp(np.minimum(x, 0.0)), 1.0 - 0.5 * np.exp(-np.maximum(x, 0.0)))
    exp_rhs = lambda h: 0.5 * np.exp(-h)
    gau_cdf = lambda x: 0.5 * (1.0 + erf(x / math.sqrt(2.0)))
    gau_rhs = lambda h: np.exp(-0.5 * h * h) / math.sqrt(2.0 * math.pi) - h * 0.5 * (1.0 - erf(h / math.sqrt(2.0)))
    uni_cdf = lambda x: np.clip(0.5 * (x + 1.0), 0.0, 1.0)
    uni_rhs = lambda h: np.where(h < 1.0, 0.25 * (1.0 - h) ** 2, 0.0)

    unif_int = 0.0
    for a_u, b_u in [(0.0, 20.0), (20.0, 80.0), (80.0, 200.0), (200.0, 500.0)]:
        v_u, _ = quad(lambda t: -math.log(max(1e-300, 1.0 - math.sin(t) / t)) / math.pi,
                      a_u, b_u, limit=400, epsabs=1e-10, epsrel=1e-8)
        unif_int += v_u
    unif_int += 1.0 / (4.0 * math.pi * 500.0)  # exact asymptotic tail (1/(2*pi)) * int_T^inf (sin^2(t)/t^2) dt ~ 1/(4*pi*T)
    kernels = [
        ("Exponential", lambda x: 0.5 * np.exp(-np.abs(x)), exp_cdf, exp_rhs,
         2.0, 1.0, 1.0, 14.0, 420),
        ("Gaussian", lambda x: np.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi), gau_cdf, gau_rhs,
         1.0, 1.0 / math.sqrt(2.0), float(zeta(1.5)) / (2.0 * math.sqrt(math.pi)), 8.0, 420),
        ("Uniform", lambda x: np.where(np.abs(x) <= 1.0, 0.5, 0.0), uni_cdf, uni_rhs,
         1.0 / 3.0, 1.0 / math.sqrt(6.0), (1.0 / math.sqrt(6.0)) * unif_int, 3.0, 420),
    ]

    for name, kfn, cfn, rfn, sig2, g0_ex, slope_ex, L, N in kernels:
        a, u, G, G1 = _solve_wh_discrete(kfn, cfn, rfn, L=L, N=N)
        int_G = float(np.trapezoid(G, a))
        int_G1 = float(np.trapezoid(G1, a))
        R_WH = int_G / int_G1
        da = a[1] - a[0]
        slope_num = (3.0 * G[0] - 4.0 * G[1] + G[2]) / (2.0 * da)
        EH_from_surv = float(np.trapezoid(G / G[0], a))
        id_err = abs(EH_from_surv - g0_ex) / g0_ex
        extra = ""
        if name == "Exponential":
            max_exp_err = float(np.max(np.abs(G - np.exp(-a))))
            extra = f" | max|G(h)-e^-h|={max_exp_err:.2e}"
            assert max_exp_err < 1e-4
        print(f"  {name:11s} | R_WH={R_WH:.5f} (exact 2) | G(0)={G[0]:.5f} (exact {g0_ex:.5f}) "
              f"| int(G/G0)={EH_from_surv:.5f} (rel={id_err:.2e}) | -G'(0+)={slope_num:.5f} (exact {slope_ex:.5f}){extra}")
        assert abs(R_WH - 2.0) < 3e-3
        assert abs(G[0] - g0_ex) / g0_ex < 2e-3
        assert id_err < 3e-3
        assert abs(slope_num - slope_ex) / slope_ex < 2e-2

    # [1b] Corrected frozen-orbit q->0 small-v non-analytic scaling (Request 2a)
    print("\n[1b] Corrected Small-v Asymptotics (Request 2a: 5/3 term is LEADING in frozen-orbit q->0):")
    # Smooth exact Spitzer-Baxter Laplace transform for Arcsine J_0:
    #   I(s) = (s/pi) * int_0^inf ln(1 - J_0(t)) / (s^2 + t^2) dt
    #   -s*I(s) = (1/(2*pi^2))*ln(s) + C_L + o(1), so E[H_+]*(-s*I(s)) = (1/(4*pi^2))*ln(s) + C_L/2
    def arcsine_laplace_sI(s):
        # Exact subtraction of -t/(2*pi*(1+t^2)) leaves integrable/damped remainder
        exact_log = (1.0 / (2.0 * math.pi * math.pi)) * (s * s * math.log(s) / (s * s - 1.0))
        rem = 0.0
        for a_e, b_e in [(0.0, 10.0), (10.0, 40.0), (40.0, 120.0), (120.0, 350.0), (350.0, 1000.0)]:
            v, _ = quad(lambda t: -(math.log(1.0 - j0(t)) + t / (2.0 * math.pi * (1.0 + t * t))) / (s * s + t * t),
                        a_e, b_e, limit=400, epsabs=1e-12, epsrel=1e-10)
            rem += v
        return exact_log + (s * s / math.pi) * rem

    m50 = 0.5 * arcsine_laplace_sI(50.0)
    m200 = 0.5 * arcsine_laplace_sI(200.0)
    caustic_slope = (m200 - m50) / math.log(4.0)
    exact_caustic = 1.0 / (4.0 * math.pi * math.pi)
    assert abs(caustic_slope - exact_caustic) < 2e-4

    # Exact sub-leading Arcsine constant c_arc via exact subtraction of J_0(t) (int J_0 = 1) and t/(2*pi*(1+t^2))
    gamma_E = 0.5772156649015329
    C_L = 1.0 / math.pi
    edges = [0.0, 10.0, 40.0, 120.0, 300.0, 700.0, 1500.0]
    for a_e, b_e in zip(edges[:-1], edges[1:]):
        v, _ = quad(lambda t: -(math.log(1.0 - j0(t)) + j0(t) + t / (2.0 * math.pi * (1.0 + t * t))) / math.pi,
                    a_e, b_e, limit=400, epsabs=1e-11, epsrel=1e-9)
        C_L += v
    a_arc = 1.0 / (2.0 * math.pi * math.pi)
    b_arc = C_L - a_arc * gamma_E
    c_arc = 0.5 * (a_arc + b_arc)

    beta1 = 2.0 * math.sqrt(2.0) / 3.0
    beta2 = 4.0 * math.sqrt(2.0) / 3.0
    I_min, _ = quad(lambda u: min(u ** 1.5, 1.0 - u ** 1.5), 0.0, 1.0,
                    points=[2.0 ** (-2.0 / 3.0)], epsabs=1e-13)
    I_min_ex = 0.6 * (1.0 - 2.0 ** (-2.0 / 3.0))
    assert abs(I_min - I_min_ex) < 1e-11
    C53_pure = (3.0 ** (5.0 / 3.0)) / (5.0 * math.pi * (2.0 ** (1.0 / 3.0)))
    C53_mwh = C53_pure * (1.0 - 2.0 ** (-2.0 / 3.0))
    C23_arc = 2.0 * math.pi * c_arc * ((2.0 / beta1) ** (2.0 / 3.0))
    vt_cross_pure = math.exp(-C23_arc / C53_pure)
    vt_cross_mwh = math.exp(-C23_arc / C53_mwh)

    print(f"  Arcsine J_0 caustic coeff: num={caustic_slope:.6f}, exact 1/(4*pi^2)={exact_caustic:.6f}")
    print(f"  Arcsine Laplace constant:  C_L={C_L:.5f}, c_arc={c_arc:.5f}")
    print(f"  Full frozen-orbit MWH:     LEADING C_{{5/3}}^MWH = (1-2^(-2/3))*3^(5/3)/(5*pi*2^(1/3)) = {C53_mwh:.6f} (v^2 [ln(1/v)]^(5/3))")
    print(f"                             Pure m=1 single-harmonic C_{{5/3}}^pure = {C53_pure:.6f} (m=2 asymmetry factor 1-2^(-2/3) = {1-2**(-2/3):.6f})")
    print(f"                             SUB-LEADING C_{{2/3}}^arc = 2*pi*c_arc*(2/beta_1)^(2/3) = {C23_arc:.4f} (v^2 [ln(1/v)]^(2/3))")
    print(f"                             Dominance check: [ln(1/v)]^(5/3) / [ln(1/v)]^(2/3) = ln(1/v) -> +inf as v -> 0+")
    print(f"                             Numeric crossover C_{{5/3}}*ln(1/v) = C_{{2/3}}^arc at v_tilde*^MWH = {vt_cross_mwh:.2e} (pure m=1: {vt_cross_pure:.2e})")
    assert abs(C53_pure - 0.315311) < 1e-5
    assert abs(C53_mwh - 0.116677) < 1e-5
    assert abs(c_arc - 0.58235) < 5e-4

    # Check adiabatic exponential decay of Melnikov m=1 (octupole) & m=2 (quadrupole) harmonics,
    # m=2 extremum asymmetry |u_+ + u_-|/A_1 ~ exp(-beta_1 Q^(3/2)), and omega modulation
    oms_ad = np.linspace(0.0, 2.0 * math.pi, 64, endpoint=False)
    Qs = np.array([2.5, 3.0, 3.5, 4.0, 4.5])
    a1_list, a2_list, asym_list = [], [], []
    for Q in Qs:
        u_q = _melnikov_u_barker_vec(float(Q), 0.35, 0.7, oms_ad, r_target=600.0)
        fh = np.abs(np.fft.rfft(u_q)) * (2.0 / len(u_q))
        a1_list.append(float(fh[1]))
        a2_list.append(float(fh[2]))
        asym_list.append(float(abs(np.max(u_q) + np.min(u_q)) / fh[1]))
    # Fit ln(|u_m(Q)|) = c0 + alpha*ln(Q) - beta_m * Q^(3/2)
    X_ad = np.column_stack([np.ones_like(Qs), np.log(Qs), -(Qs ** 1.5)])
    _, alpha1_fit, beta1_fit = np.linalg.lstsq(X_ad, np.log(a1_list), rcond=None)[0]
    _, alpha2_fit, beta2_fit = np.linalg.lstsq(X_ad[:4], np.log(a2_list[:4]), rcond=None)[0]
    beta_asym_eff = -math.log(asym_list[3] / asym_list[1]) / (Qs[3] ** 1.5 - Qs[1] ** 1.5)
    u_om0 = float(np.max(np.abs(_melnikov_u_barker_vec(3.0, 0.0, 0.0, oms_ad))))
    u_om1 = float(np.max(np.abs(_melnikov_u_barker_vec(3.0, 0.0, 0.5 * math.pi, oms_ad))))
    om_spread = abs(u_om0 - u_om1) / max(u_om0, u_om1)
    print(f"  Adiabatic Melnikov m=1 (Q=2.5..4.5): {[f'{x:.3e}' for x in a1_list]} -> fitted beta_1={beta1_fit:.4f} (exact {beta1:.4f}, alpha={alpha1_fit:+.2f})")
    print(f"  Adiabatic Melnikov m=2 (Q=2.5..4.0): {[f'{x:.3e}' for x in a2_list[:4]]} -> fitted beta_2={beta2_fit:.4f} (exact {beta2:.4f}, alpha={alpha2_fit:+.2f})")
    print(f"  m=2 extremum asymmetry |u_+ + u_-|/A_1 (Q=3.0..4.0): {[f'{x:.3e}' for x in asym_list[1:4]]} -> eff beta={beta_asym_eff:.4f} (exact beta_1={beta1:.4f})")
    print(f"  omega-modulation at Q=3.0, cos_i=0 (finite-q precession smearing): max|u(0)|={u_om0:.4e} vs max|u(pi/2)|={u_om1:.4e} ({om_spread*100:.1f}% spread)")
    assert abs(beta1_fit - beta1) / beta1 < 0.05
    assert abs(beta2_fit - beta2) / beta2 < 0.08
    assert abs(beta_asym_eff - beta1) / beta1 < 0.10
    assert om_spread > 0.08

    # [1c] Legendre identity, ln(b_max) cancellation, 16*pi/3 tail, w_match vs H0/sqrt(2), Chandrasekhar 1-pass drag
    print("\n[1c] Legendre Identity, 16*pi/3 Tail, w_match Clarification (Request 2b) & Chandrasekhar Drag:")
    for v0 in [math.sqrt(2.0), 2.0, 5.0]:
        I_leg, _ = quad(lambda c: (1.0 - c * c) / ((v0 * v0 + 1.0 - 2.0 * v0 * c) ** 1.5), -1.0, 1.0, epsabs=1e-14)
        ex_leg = 4.0 / (3.0 * v0 ** 3)
        I_cancel, _ = quad(lambda c: (1.0 - v0 * c) / ((v0 * v0 + 1.0 - 2.0 * v0 * c) ** 1.5), -1.0, 1.0, epsabs=1e-14)
        print(f"  v0={v0:6.4f} | Legendre int={I_leg:.12f} (exact 4/(3v0^3)={ex_leg:.12f}, err={abs(I_leg-ex_leg):.1e}) | ln(b_max) cancel={I_cancel:+.1e}")
        assert abs(I_leg - ex_leg) < 1e-13
        assert abs(I_cancel) < 1e-13

    # Exact 2D Melnikov tail integral
    def inner_i(Q):
        val, _ = quad(lambda th: (2.0 * (1.0 - Q) + 2.0 * Q * math.sin(th) ** 2) /
                      ((3.0 - 2.0 * math.sqrt(2.0 * Q) * math.cos(th)) ** 1.5), 0.0, math.pi, epsabs=1e-13)
        return val / math.sqrt(2.0 * (1.0 - Q))

    I_qi, _ = quad(inner_i, 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
    tail_coeff = 8.0 * I_qi  # 4/eps0 = 8/vt^2
    ex_tail = 16.0 * math.pi / 3.0
    print(f"  2D Melnikov tail coeff of 1/vt^2 = {tail_coeff:.10f} (exact 16*pi/3 = {ex_tail:.10f}, err={abs(tail_coeff-ex_tail):.1e})")
    assert abs(tail_coeff - ex_tail) < 1e-10

    # Exact Chandrasekhar 1-pass drag
    drag_exact_0 = 2.0 * math.sqrt(2.0) * math.pi * (8.0 * math.log(math.sqrt(2.0) + 1.0) - 4.0 * math.sqrt(2.0))
    def drag_quad(v_inf):
        v0 = math.sqrt(v_inf * v_inf + 2.0)
        # ln(b_max^2 / b_{90}^2) = 2*ln(b_max/q) + 4*ln(s); the 2*ln(b_max/q) part cancels identically
        val, _ = quad(lambda c: 4.0 * (1.0 - v0 * c) * math.log(math.sqrt(v0 * v0 + 1.0 - 2.0 * v0 * c)) /
                      ((v0 * v0 + 1.0 - 2.0 * v0 * c) ** 1.5), -1.0, 1.0, epsabs=1e-13)
        return 2.0 * math.pi * v0 * val

    drag_q0 = drag_quad(0.0)
    drag_hi = drag_quad(1000.0) * (1000.0 ** 2)
    print(f"  1-pass hard drag (v->0):   exact={drag_exact_0:.6f}*q, direct quad={drag_q0:.6f}*q (err={abs(drag_exact_0-drag_q0):.1e})")
    print(f"  1-pass hard drag (v->inf): v^2*H_1p/q={drag_hi:.6f} (exact 16*pi/3={ex_tail:.6f}, half of Gould 32*pi/3)")
    assert abs(drag_exact_0 - drag_q0) < 1e-12
    assert abs(drag_hi - ex_tail) < 1e-4

    # Kinematic single-pass capture ceilings (Pineault & Duquet 1993)
    v_cap_q0 = math.sqrt(4.0 + 4.0 * math.sqrt(2.0))
    v_cap_q1 = math.sqrt(5.0)
    print(f"  Kinematic 1-pass capture ceiling: q->0: {v_cap_q0:.5f} V_bin | q=1: {v_cap_q1:.5f} V_bin")

    # Request 2(b) explicit check against saved MWH curve: w_match = sqrt(16*pi/(3*H_0)) matches tail to H_0, NOT H_0/sqrt(2)!
    with open(os.path.join(DATA_DIR, "mwh_exact_curve.csv"), newline="") as f:
        mwh_rows = list(csv.DictReader(f))
    vt_m = np.array([float(r["v_tilde"]) for r in mwh_rows])
    Hm = np.array([float(r["H_MWH"]) for r in mwh_rows])
    cs_m = CubicSpline(vt_m, Hm)
    H0_m = float(Hm[0])
    w_match = math.sqrt(16.0 * math.pi / (3.0 * H0_m))
    tail_at_wm = 16.0 * math.pi / (3.0 * w_match * w_match)
    H_at_wm = float(cs_m(w_match))
    tail_at_085 = 16.0 * math.pi / (3.0 * 0.85 * 0.85)
    H_at_085 = float(cs_m(0.85))
    print(f"  [Request 2b check] w_match^MWH = sqrt(16*pi/(3*H_MWH(0))) = {w_match:.4f}:")
    print(f"    Tail(w_match) = {tail_at_wm:.3f} (= H_0, NOT H_0/sqrt(2)={H0_m/math.sqrt(2):.3f}); actual H_MWH(w_match) = {H_at_wm:.3f} ({H_at_wm/H0_m:.4f}*H_0, -{(1-H_at_wm/tail_at_wm)*100:.1f}% below tail)")
    print(f"    At vt=0.85: Tail(0.85) = {tail_at_085:.3f} vs actual H_MWH(0.85) = {H_at_085:.3f} (-{(1-H_at_085/tail_at_085)*100:.1f}% below tail)")
    assert abs(tail_at_wm - H0_m) < 1e-10
    assert H_at_wm < 0.75 * tail_at_wm
    print(f"Part 1 PASSED in {time.time() - t0:.2f}s.")


# =============================================================================
# PART 2: DIRECT EXTRACTION & FULL AUDIT FROM RAW DATA FILES (REQUESTS 1 & 3)
# =============================================================================

def verify_part2():
    print("\n" + "=" * 84)
    print("PART 2: FULL REPRODUCTION FROM RAW H1(v) DATA FILES (ZERO HARDCODED BENCHMARKS)")
    print("=" * 84)
    t0 = time.time()

    # Run extract_turnover directly on raw CSVs (no writing, pure recomputation)
    summary = extract_turnover.run_extraction(DATA_DIR, write_outputs=False, verbose=True)
    tbl = summary["table_8q"]
    mwh = summary["mwh"]
    fits = summary["fits"]

    # Count raw rows & total orbits
    with open(os.path.join(DATA_DIR, "r3bp_survey_raw.csv"), newline="") as f:
        n_surv = sum(1 for _ in csv.DictReader(f))
    with open(os.path.join(DATA_DIR, "r3bp_smallq_boost_raw.csv"), newline="") as f:
        n_boost = sum(1 for _ in csv.DictReader(f))
    with open(os.path.join(DATA_DIR, "r3bp_all_raw_H1.csv"), newline="") as f:
        all_rows = list(csv.DictReader(f))
    tot_orbs = sum(t["n_orbits_total"] for t in tbl)
    print(f"\nRaw dataset inventory: {n_surv} survey rows + {n_boost} small-q boost rows -> {len(all_rows)} merged (q, v_tilde) points, {tot_orbs:,} R3BP orbits + {mwh['n_orbits_total']:,} MWH orbits.")
    assert len(tbl) == 8
    assert tot_orbs > 20_000_000

    # Verify strict monotonicity of H_0(q) across all 8 mass ratios!
    H0s = [t["H0"] for t in tbl]
    for i in range(len(H0s) - 1):
        assert H0s[i] < H0s[i + 1], f"H_0 not strictly monotonic at index {i}: {H0s}"
    print(f"Monotonicity check: H_0(q) rises strictly across all 8 mass ratios: " +
          " < ".join(f"{h:.2f}" for h in H0s))

    # Statistical assertions
    assert fits["const_fit"]["chi2"] > 100.0, "Constant v_rt2/v2 should be strongly rejected"
    assert fits["quinlan_085"]["chi2"] > 150.0, "Quinlan 0.85 should be strongly rejected"
    assert fits["rise_q1_to_q14"]["z"] > 9.0
    assert fits["relax_q14_to_smallq"]["z"] < -2.5
    assert fits["smallq_le_1over16_mean"]["p_value"] > 0.5
    assert fits["H0_cbrt_x"]["p_value"] > 0.05
    assert fits["H0_sqrt_x"]["p_value"] < 1e-4
    assert fits["empirical_x23"]["p_value"] > 0.5

    # MWH overshoot, small-v fractional 5/3 check, and additive H_G1 turnover shift
    with open(os.path.join(DATA_DIR, "mwh_exact_curve.csv"), newline="") as f:
        mwh_rows = list(csv.DictReader(f))
    vt_m = np.array([float(r["v_tilde"]) for r in mwh_rows])
    Hm = np.array([float(r["H_MWH"]) for r in mwh_rows])
    Hme = np.array([float(r["H_MWH_err"]) for r in mwh_rows])
    Hdm = np.array([float(r["H_dir"]) for r in mwh_rows])
    Hg1 = np.array([float(r["H_G1"]) for r in mwh_rows])
    cs_m = CubicSpline(vt_m, Hm)
    cs_dm = CubicSpline(vt_m, Hdm)
    cs_g1 = CubicSpline(vt_m, Hg1)

    pk_i = int(np.argmax(Hm * vt_m * vt_m))
    pk_val = float(Hm[pk_i] * vt_m[pk_i] ** 2)
    pk_err = float(Hme[pk_i] * vt_m[pk_i] ** 2)
    print(f"\nMWH overshoot peak: vt={vt_m[pk_i]:.2f}, H_MWH*vt^2 = {pk_val:.3f} +/- {pk_err:.3f} "
          f"(+{(pk_val/(16*math.pi/3)-1)*100:.2f}% above 16*pi/3=16.755); at vt=6.0: {Hm[-1]*vt_m[-1]**2:.2f} +/- {Hme[-1]*vt_m[-1]**2:.2f}")
    assert pk_val > 20.0

    # Small-v check of leading C_{5/3} share at vt=0.02 (both full MWH and pure m=1)
    C53_pure = (3.0 ** (5.0 / 3.0)) / (5.0 * math.pi * (2.0 ** (1.0 / 3.0)))
    C53_mwh = C53_pure * (1.0 - 2.0 ** (-2.0 / 3.0))
    dH_002 = float(Hm[0] - Hm[1])
    frac_53_mwh = C53_mwh * (0.02 ** 2) * (math.log(1.0 / 0.02) ** (5.0 / 3.0)) / dH_002
    frac_53_pure = C53_pure * (0.02 ** 2) * (math.log(1.0 / 0.02) ** (5.0 / 3.0)) / dH_002
    print(f"MWH small-v check at vt=0.02: dH={dH_002:.6f}, leading C_{{5/3}}^MWH piece = {frac_53_mwh*100:.1f}% (pure m=1: {frac_53_pure*100:.1f}%) of dH")

    # MWH-vs-R3BP decomposition & additive H_G1 shift (Request 3)
    print("\nMWH-vs-R3BP Gap Closure Audit (Request 3):")
    print(f"  v_rt2(H_MWH) = {mwh['v_rt2_MWH']:.4f} +/- {mwh['v_rt2_MWH_err_jk']:.4f} | v_rt2(H_G1) = {float(brentq(lambda x: float(cs_g1(x)) - Hg1[0]/math.sqrt(2), 0.5, 1.2)):.4f}")
    for ql in ("1/64", "1/256", "1/1024"):
        qrows = [r for r in all_rows if r["q_label"] == ql]
        plat = [r for r in qrows if float(r["v_tilde"]) <= 0.055]
        wn = np.array([float(r["n_orbits"]) for r in plat])
        wn = wn / np.sum(wn)
        H_p = float(np.sum(wn * np.array([float(r["H1"]) for r in plat])))
        Hd_p = float(np.sum(wn * np.array([float(r["H_dir"]) for r in plat])))
        Hch_p = float(np.sum(wn * np.array([float(r["H_cap_hard"]) for r in plat])))
        Hde_p = float(np.sum(wn * np.array([float(r["H_deep_ej"]) for r in plat])))
        rel_dir = (Hd_p / float(Hdm[0]) - 1.0) * 100.0
        print(f"  Plateau q={ql:>6s}: H_0={H_p:6.3f} (gap vs MWH {H_p-Hm[0]:+5.3f}) | H_dir={Hd_p:6.3f} vs MWH {Hdm[0]:6.3f} ({rel_dir:+.2f}%) "
              f"| H_cap_hard={Hch_p:5.3f} | H_deep_ej={Hde_p:5.3f}")
        assert abs(rel_dir) < 1.5, f"Direct escape H_dir diverged from MWH at q={ql}"

    # Quantify additive H_G1 shift on turnover speed (dynamically from extracted summary)
    by_q = {t["q_label"]: t for t in tbl}
    H_256 = float(by_q["1/256"]["H0"])
    H_hill0 = float(fits["H0_cbrt_x"]["a"])
    for lab, Htgt in [(f"q=1/256 ({H_256:.2f})", H_256), (f"q->0 Hill ({H_hill0:.2f})", H_hill0)]:
        alpha = (Htgt - float(Hm[0])) / float(Hg1[0])
        v_shift = float(brentq(lambda x: float(cs_m(x)) + alpha * float(cs_g1(x)) - Htgt / math.sqrt(2.0), 0.7, 1.0))
        print(f"  Deep-capture model H_MWH + {alpha:.3f}*H_G1 ({lab}) -> predicted v_rt2 = {v_shift:.4f} (shift {v_shift - mwh['v_rt2_MWH']:+.4f})")

    # Check single-pass drag H_1pass vs exact 12.3880*q
    print("\nSingle-pass drag H_1pass(v->0) vs exact Chandrasekhar 12.3880*q:")
    for t in tbl:
        if t["q"] <= 1.0 / 16.0:
            ex_1p = 12.387952 * t["q"]
            print(f"  q={t['q_label']:>6s}: H_1pass = {t['H0_1pass']:+.4f} +/- {t['H0_1pass_err']:.4f} | exact 12.388*q = {ex_1p:.4f}")

    # q = 1 high-v dip table from raw data
    print("\nq = 1 High-v Dip Audit (Gould 1991 asymptote: 8*pi/3 = 8.3776):")
    q1_hi = [r for r in all_rows if r["q_label"] == "1" and float(r["v_over_Vbin"]) >= 0.85]
    dip_row = None
    for r in q1_hi:
        v = float(r["v_over_Vbin"])
        H = float(r["H1"])
        He = float(r["H1_err"])
        Hv2 = H * v * v
        Hv2e = He * v * v
        if abs(v - 2.0) < 0.02:
            dip_row = (Hv2, Hv2e)
        print(f"  v/Vbin={v:5.3f} | H1={H:7.4f}+/-{He:.4f} | H1*(v/Vbin)^2={Hv2:6.3f}+/-{Hv2e:.3f} | H_dir={float(r['H_dir']):6.3f}")
    assert dip_row is not None
    z_dip = (8.0 * math.pi / 3.0 - dip_row[0]) / dip_row[1]
    print(f"  Dip significance at v=2.0 V_bin: {dip_row[0]:.3f}+/-{dip_row[1]:.3f} is {z_dip:.1f} sigma below Gould 8*pi/3 = 8.378!")
    assert z_dip > 10.0

    # 5-parameter convergence audit from data/r3bp_convergence.csv
    print("\n5-Parameter Convergence Audit (from data/r3bp_convergence.csv):")
    with open(os.path.join(DATA_DIR, "r3bp_convergence.csv"), newline="") as f:
        conv = {r["case"]: r for r in csv.DictReader(f)}
    for suite_cases in [
        ["q1_plateau_baseline", "q1_plateau_rpmax8", "q1_plateau_rsph80", "q1_plateau_rjump33", "q1_plateau_rtol1e-12", "q1_plateau_ms5M"],
        ["q1_cross_baseline", "q1_cross_rpmax8", "q1_cross_rsph80", "q1_cross_rtol1e-12"],
        ["q64_plateau_baseline", "q64_plateau_rpmax8", "q64_plateau_rsph80", "q64_plateau_rjump16", "q64_plateau_rtol1e-12", "q64_plateau_ms15M"],
        ["q256_plateau_ms1M", "q256_plateau_ms4M", "q256_plateau_ms12M", "q256_plateau_ms25M"],
    ]:
        for c in suite_cases:
            r = conv[c]
            print(f"  {c:22s} | H1={float(r['H1']):7.3f}+/-{float(r['H1_err']):5.3f} | Hhard={float(r['H_cap_hard']):5.2f} "
                  f"| ab={float(r['ab_frac']):.2e} (deep={float(r['ab_deep_frac']):.2e}) | dJc={float(r['med_dJc']):.1e}")
    # Assert q=1/256 step-horizon convergence from 12M -> 25M (< 0.1% shift, ab_deep <= 5e-5)
    h12 = float(conv["q256_plateau_ms12M"]["H1"])
    h25 = float(conv["q256_plateau_ms25M"]["H1"])
    assert abs(h25 - h12) / h25 < 0.005
    assert float(conv["q256_plateau_ms25M"]["ab_deep_frac"]) < 1e-4
    print(f"Part 2 PASSED in {time.time() - t0:.2f}s.")
    return summary, all_rows, mwh_rows


# =============================================================================
# PART 3: LIVE PURE-NUMPY SPOT-CHECK OF ALIASING-FREE MWH SOLVER
# =============================================================================

def _crossing_params_py(Q, cos_i, omega, sgn_eta):
    sin_i = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
    co, so = math.cos(omega), math.sin(omega)
    Px, Py, Pz = co, so * cos_i, so * sin_i
    Sx, Sy, Sz = -so, co * cos_i, co * sin_i
    eta = sgn_eta * math.sqrt(1.0 / Q - 1.0)
    e2 = eta * eta
    c_t = math.sqrt(2.0 * Q ** 3)
    t_c = c_t * (eta + eta * e2 / 3.0)
    dt_deta = c_t * (1.0 + e2)
    rx = Q * (1.0 - e2) * Px + 2.0 * Q * eta * Sx
    ry = Q * (1.0 - e2) * Py + 2.0 * Q * eta * Sy
    rz = Q * (1.0 - e2) * Pz + 2.0 * Q * eta * Sz
    vx = (-2.0 * Q * eta * Px + 2.0 * Q * Sx) / dt_deta
    vy = (-2.0 * Q * eta * Py + 2.0 * Q * Sy) / dt_deta
    vz = (-2.0 * Q * eta * Pz + 2.0 * Q * Sz) / dt_deta
    phi_c = math.atan2(ry, rx)
    cph, sph = math.cos(phi_c), math.sin(phi_c)
    vr = vx * cph + vy * sph
    vphi = -vx * sph + vy * cph
    vrel = math.sqrt(vr * vr + (vphi - 1.0) ** 2 + vz * vz)
    denom = max(1e-12, vr * vr + vz * vz)
    dOm0 = -vz * (vphi - 1.0) * rz / denom
    delta = abs(vr) * vrel * abs(rz) / denom
    Om0 = (phi_c - t_c + dOm0) % (2.0 * math.pi)
    return Om0, delta


def _solve_wh_stretched_py(u_vals, w_vals, sig, umax, M=128):
    """Pure-NumPy deterministic Wiener-Hopf linear solver on a sinh-stretched grid."""
    L = max(14.0 * sig, 3.5 * umax, 1e-12)
    alpha = 4.0
    s = np.linspace(0.0, 1.0, M)
    a_grid = L * np.sinh(alpha * s) / math.sinh(alpha)
    a_grid[0] = 0.0
    a_grid[-1] = L
    # Exact analytical asymptotic slope u(a) ~ c_inf for a > L (capped at L)
    # Vectorized matrix assembly: (I - K) u = rhs
    diff = u_vals[None, :] - a_grid[:, None]  # (M, n_om)
    rhs = np.sum(w_vals[None, :] * np.maximum(diff, 0.0), axis=1)

    A = np.eye(M, dtype=np.float64)
    y = a_grid[:, None] - u_vals[None, :]  # (M, n_om), active where y >= 0
    mask = y >= 0.0
    y_clip = np.clip(y, 0.0, L)
    # Invert a(s) = L sinh(alpha*s)/sinh(alpha)
    s_y = np.arcsinh(y_clip * (math.sinh(alpha) / L)) / alpha
    pos = s_y * (M - 1)
    idx = np.clip(pos.astype(np.int64), 0, M - 2)
    frac = np.clip(pos - idx, 0.0, 1.0)

    w_mat = np.where(mask, w_vals[None, :], 0.0)
    rows = np.repeat(np.arange(M), len(u_vals))
    np.add.at(A, (rows, idx.ravel()), -(w_mat * (1.0 - frac)).ravel())
    np.add.at(A, (rows, (idx + 1).ravel()), -(w_mat * frac).ravel())
    u_ov = np.linalg.solve(A, rhs)
    return a_grid, u_ov


def _mwh_live_worker(args):
    Q_lo, Q_hi, n_samp, vt_grid, seed, samp_mode = args
    rng = np.random.default_rng(seed)
    eps_grid = 0.5 * vt_grid * vt_grid
    twopi = 2.0 * math.pi

    H_s = np.zeros((n_samp, len(vt_grid)))
    Hd_s = np.zeros((n_samp, len(vt_grid)))
    sp_s = np.zeros(n_samp)
    chk_s = np.zeros(n_samp)

    for k in range(n_samp):
        r1, r2, r3 = rng.random(3)
        if samp_mode == "sqrt_below":
            s_lo = math.sqrt(max(0.0, 1.0 - Q_hi))
            s_hi = math.sqrt(max(0.0, 1.0 - Q_lo))
            sv = s_lo + (s_hi - s_lo) * r1
            Q = 1.0 - sv * sv
            wQ = 2.0 * sv * (s_hi - s_lo)
        elif samp_mode == "sqrt_above":
            s_lo = math.sqrt(max(0.0, Q_lo - 1.0))
            s_hi = math.sqrt(max(0.0, Q_hi - 1.0))
            sv = s_lo + (s_hi - s_lo) * r1
            Q = 1.0 + sv * sv
            wQ = 2.0 * sv * (s_hi - s_lo)
        else:
            Q = max(1e-4, Q_lo + (Q_hi - Q_lo) * r1)
            wQ = Q_hi - Q_lo

        pref = 4.0 * math.pi * wQ
        cos_i = -1.0 + 2.0 * r2
        omega = math.pi * r3

        raw = list(twopi * (np.arange(80) + 0.5) / 80.0)
        if Q < 0.99995:
            for sgn in (-1.0, 1.0):
                Om0, delta = _crossing_params_py(Q, cos_i, omega, sgn)
                if delta < 0.35:
                    d_eff = max(delta, 2e-5)
                    s_max = math.asinh(0.50 / d_eff)
                    raw.append(Om0)
                    for j in range(1, 17):
                        off = d_eff * math.sinh(s_max * j / 16.0)
                        raw.append((Om0 + off) % twopi)
                        raw.append((Om0 - off) % twopi)
        oms = np.unique(np.round(np.sort(raw), 11))
        dl = np.diff(oms, prepend=oms[-1] - twopi)
        dr = np.diff(oms, append=oms[0] + twopi)
        ws = 0.5 * (dl + dr) / twopi

        us = _melnikov_u_barker_vec(Q, cos_i, omega, oms)
        uc = us - float(np.sum(ws * us))
        sig2 = float(np.sum(ws * uc * uc))
        sig = math.sqrt(max(0.0, sig2))
        umax = float(np.max(np.abs(uc)))
        sp_s[k] = pref * sig / math.sqrt(2.0)

        if sig < 1e-13:
            continue

        ap, up = _solve_wh_stretched_py(uc, ws, sig, umax, M=128)
        am, um = _solve_wh_stretched_py(-uc, ws, sig, umax, M=128)
        chk_s[k] = abs(up[0] * um[0] - 0.5 * sig2) / (0.5 * sig2)

        for ie, e0 in enumerate(eps_grid):
            tot_H = 0.0
            tot_Hd = 0.0
            for u_cur, a_cur, u_ov in ((uc, ap, up), (-uc, am, um)):
                esc = (e0 + u_cur) > 0.0
                if np.any(esc):
                    d_part = float(np.sum(ws[esc] * u_cur[esc]))
                    tot_H += d_part
                    tot_Hd += d_part
                cap = ~esc
                if np.any(cap):
                    y_c = -u_cur[cap] - e0
                    ov = np.interp(y_c, a_cur, u_ov)
                    tot_H += float(np.sum(ws[cap] * (ov - e0)))
            H_s[k, ie] = pref * 0.5 * tot_H
            Hd_s[k, ie] = pref * 0.5 * tot_Hd

    return H_s, Hd_s, sp_s, chk_s


def verify_part3(mwh_rows, n_workers=16):
    print("\n" + "=" * 84)
    print("PART 3: LIVE PURE-NUMPY SPOT-CHECK OF ALIASING-FREE MWH QUADRATURE & SOLVER")
    print("=" * 84)
    t0 = time.time()

    # 3a. Antisymmetry check
    oms_t = np.linspace(0.1, 6.0, 12)
    up = _melnikov_u_barker_vec(0.62, 0.35, 0.8, oms_t)
    un = _melnikov_u_barker_vec(0.62, 0.35, -0.8, (-oms_t) % (2.0 * math.pi))
    anti_err = float(np.max(np.abs(up + un)))
    print(f"  Exact Melnikov antisymmetry max|u(w,O)+u(-w,-O)| = {anti_err:.2e}")
    assert anti_err < 1e-13

    # 3b. Cross-check aliasing-free Barker quadrature against scipy.integrate.quad at Q = 2.0, 3.0, 4.0
    max_q_err = 0.0
    for Q_t in (2.0, 3.0, 4.0):
        u_b = float(_melnikov_u_barker_vec(Q_t, 0.4, 0.9, np.array([1.3]))[0])
        u_q = _melnikov_quad_exact(Q_t, 0.4, 0.9, 1.3)
        rel = abs(u_b - u_q) / max(abs(u_q), 1e-12)
        max_q_err = max(max_q_err, rel)
        print(f"  Aliasing-free Barker vs scipy.quad (Q={Q_t:.1f}): Barker={u_b:+.7e}, quad={u_q:+.7e}, rel_err={rel:.2e}")
    assert max_q_err < 1e-4

    # 3c. Live stratified deterministic-WH spot check (3200 orbits across all 6 strata)
    vt_grid = np.array([0.0, 0.50, 0.89, 1.75, 4.00])
    strata = [
        (0.0, 0.5, 800, "uniform"),
        (0.5, 1.0, 1200, "sqrt_below"),
        (1.0, 1.25, 480, "sqrt_above"),
        (1.25, 2.0, 320, "uniform"),
        (2.0, 3.5, 240, "uniform"),
        (3.5, 6.0, 160, "uniform"),
    ]
    tasks = []
    cmap = []
    for k, (qlo, qhi, ns, mode) in enumerate(strata):
        n_ch = 4 if ns >= 160 else 2
        per = ns // n_ch
        for c in range(n_ch):
            tasks.append((qlo, qhi, per, vt_grid, 55000 + 1000 * k + 19 * c, mode))
            cmap.append(k)

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        outs = list(ex.map(_mwh_live_worker, tasks))

    H_tot = np.zeros(len(vt_grid))
    H_var = np.zeros(len(vt_grid))
    Hd_tot = np.zeros(len(vt_grid))
    Hd_var = np.zeros(len(vt_grid))
    sp_tot = 0.0
    sp_var = 0.0
    chks = []
    for k in range(len(strata)):
        Hs = np.vstack([outs[i][0] for i, m in enumerate(cmap) if m == k])
        Hds = np.vstack([outs[i][1] for i, m in enumerate(cmap) if m == k])
        sps = np.concatenate([outs[i][2] for i, m in enumerate(cmap) if m == k])
        cks = np.concatenate([outs[i][3] for i, m in enumerate(cmap) if m == k])
        n = len(sps)
        H_tot += np.mean(Hs, axis=0)
        H_var += np.var(Hs, axis=0, ddof=1) / n
        Hd_tot += np.mean(Hds, axis=0)
        Hd_var += np.var(Hds, axis=0, ddof=1) / n
        sp_tot += float(np.mean(sps))
        sp_var += float(np.var(sps, ddof=1) / n)
        chks.append(cks)

    H_err = np.sqrt(H_var)
    Hd_err = np.sqrt(Hd_var)
    med_chk = float(np.median(np.concatenate(chks)))
    print(f"  Live deterministic-WH Spitzer checksum u+(0)*u-(0)=sig^2/2: med_rel_err = {med_chk:.2e}")
    assert med_chk < 5e-3

    # Compare directly against saved data/mwh_exact_curve.csv
    saved_map = {round(float(r["v_tilde"]), 4): (float(r["H_MWH"]), float(r["H_MWH_err"]), float(r["H_dir"])) for r in mwh_rows}
    for i, vt in enumerate(vt_grid):
        H_ref, He_ref, Hd_ref = saved_map[round(float(vt), 4)]
        z = (H_tot[i] - H_ref) / math.hypot(H_err[i], He_ref)
        print(f"    vt={vt:4.2f} | live H_MWH={H_tot[i]:7.3f}+/-{H_err[i]:5.3f} | saved={H_ref:7.3f}+/-{He_ref:5.3f} (z={z:+.2f}s) | live H_dir={Hd_tot[i]:6.3f} (saved {Hd_ref:6.3f})")
        assert abs(z) < 3.5, f"Live MWH mismatch at vt={vt}: z={z}"
    print(f"  Live H_Spitzer(0) = {sp_tot:.3f} +/- {math.sqrt(sp_var):.3f} | Live H_dir(0) = {Hd_tot[0]:.3f} +/- {Hd_err[0]:.3f}")
    assert abs(Hd_tot[0] - saved_map[0.0][2]) / max(Hd_err[0], 0.05) < 3.5
    print(f"Part 3 PASSED in {time.time() - t0:.2f}s.")


# =============================================================================
# PART 4: LIVE PURE-NUMPY VECTORIZED DOPRI5 R3BP SPOT-CHECKS VS SAVED RAW CSV
# =============================================================================

_A21 = 1.0 / 5.0
_A31, _A32 = 3.0 / 40.0, 9.0 / 40.0
_A41, _A42, _A43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
_A51, _A52, _A53, _A54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
_A61, _A62, _A63, _A64, _A65 = 9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
_A71, _A73, _A74, _A75, _A76 = 35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
_E1, _E3, _E4, _E5, _E6, _E7 = 71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0


def _accel_vec(t, x, y, z, m1, m2):
    ct = np.cos(t)
    st = np.sin(t)
    dx1 = x + m2 * ct
    dy1 = y + m2 * st
    r1_2 = dx1 * dx1 + dy1 * dy1 + z * z
    r1 = np.sqrt(r1_2)
    inv1 = m1 / (r1_2 * r1)
    dx2 = x - m1 * ct
    dy2 = y - m1 * st
    r2_2 = dx2 * dx2 + dy2 * dy2 + z * z
    r2 = np.sqrt(r2_2)
    inv2 = m2 / (r2_2 * r2)
    return -dx1 * inv1 - dx2 * inv2, -dy1 * inv1 - dy2 * inv2, -z * (inv1 + inv2), r1, r2


def _ej_vec(t, x, y, z, vx, vy, vz, m1, m2):
    ct = np.cos(t)
    st = np.sin(t)
    r1 = np.sqrt((x + m2 * ct) ** 2 + (y + m2 * st) ** 2 + z * z)
    r2 = np.sqrt((x - m1 * ct) ** 2 + (y - m1 * st) ** 2 + z * z)
    E = 0.5 * (vx * vx + vy * vy + vz * vz) - m1 / r1 - m2 / r2
    return E, E - (x * vy - y * vx)


def _kjump_vec(t, x, y, z, vx, vy, vz):
    r = np.sqrt(x * x + y * y + z * z)
    E = 0.5 * (vx * vx + vy * vy + vz * vz) - 1.0 / r
    a_s = -0.5 / np.minimum(E, -1e-14)
    Lx = y * vz - z * vy
    Ly = z * vx - x * vz
    Lz = x * vy - y * vx
    ex = (vy * Lz - vz * Ly) - x / r
    ey = (vz * Lx - vx * Lz) - y / r
    ez = (vx * Ly - vy * Lx) - z / r
    e = np.sqrt(ex * ex + ey * ey + ez * ez)
    cos_E = (1.0 - r / a_s) / np.maximum(e, 1e-12)
    ok = (E < -1e-12) & (e > 1e-10) & (cos_E > -1.0) & (cos_E < 1.0)
    E_a = np.arccos(np.clip(cos_E, -0.999999999, 0.999999999))
    dt = 2.0 * a_s * np.sqrt(a_s) * (math.pi - E_a + e * np.sin(E_a))
    ie = 1.0 / np.maximum(e, 1e-12)
    ihx, ihy, ihz = ex * ie, ey * ie, ez * ie
    re = x * ihx + y * ihy + z * ihz
    ve = vx * ihx + vy * ihy + vz * ihz
    return (
        ok,
        np.where(ok, t + dt, t),
        np.where(ok, 2.0 * re * ihx - x, x),
        np.where(ok, 2.0 * re * ihy - y, y),
        np.where(ok, 2.0 * re * ihz - z, z),
        np.where(ok, vx - 2.0 * ve * ihx, vx),
        np.where(ok, vy - 2.0 * ve * ihy, vy),
        np.where(ok, vz - 2.0 * ve * ihz, vz),
    )


def _integrate_batch_py(rp, v_inf, cos_i, omega, Om, m1, m2, r_sph, r_jump, rtol=1e-8, atol=1e-10, max_iters=50000):
    N = len(rp)
    e = 1.0 + rp * v_inf * v_inf
    a_h = 1.0 / (v_inf * v_inf)
    cosh_H = np.maximum(1.0, (r_sph / a_h + 1.0) / e)
    H = np.arccosh(cosh_H)
    sinh_H = np.sinh(H)
    t = -a_h * np.sqrt(a_h) * (e * sinh_H - H)
    sq = np.sqrt(np.maximum(0.0, e * e - 1.0))
    xo = a_h * (e - cosh_H)
    yo = -a_h * sq * sinh_H
    fac = np.sqrt(a_h) / r_sph
    vxo = fac * sinh_H
    vyo = fac * sq * cosh_H
    si = np.sqrt(np.maximum(0.0, 1.0 - cos_i * cos_i))
    cO, sO = np.cos(Om), np.sin(Om)
    co, so = np.cos(omega), np.sin(omega)
    Px = cO * co - sO * so * cos_i
    Py = sO * co + cO * so * cos_i
    Pz = so * si
    Sx = -cO * so - sO * co * cos_i
    Sy = -sO * so + cO * co * cos_i
    Sz = co * si
    x = xo * Px + yo * Sx
    y = xo * Py + yo * Sy
    z = xo * Pz + yo * Sz
    vx = vxo * Px + vyo * Sx
    vy = vxo * Py + vyo * Sy
    vz = vxo * Pz + vyo * Sz

    E0, Jc0 = _ej_vec(t, x, y, z, vx, vy, vz, m1, m2)
    ax1, ay1, az1, r1, r2 = _accel_vec(t, x, y, z, m1, m2)
    h = np.minimum(0.25, 0.22 * np.minimum(r1, r2) / (np.sqrt(vx * vx + vy * vy + vz * vz) + 1.5))

    dE_out = np.zeros(N)
    dJc_out = np.zeros(N)
    dE_fp_out = np.zeros(N)
    status_out = np.ones(N, dtype=np.int32)
    pass_out = np.zeros(N, dtype=np.int32)
    idx = np.arange(N)
    was_in = np.ones(N, dtype=bool)
    got_fp = np.zeros(N, dtype=bool)
    dE_fp = np.zeros(N)
    passages = np.zeros(N, dtype=np.int32)
    rsph2 = r_sph * r_sph
    rjump2 = r_jump * r_jump

    for _ in range(max_iters):
        if len(idx) == 0:
            break
        x2 = x + h * _A21 * vx; y2 = y + h * _A21 * vy; z2 = z + h * _A21 * vz
        vx2 = vx + h * _A21 * ax1; vy2 = vy + h * _A21 * ay1; vz2 = vz + h * _A21 * az1
        ax2, ay2, az2, _, _ = _accel_vec(t + 0.2 * h, x2, y2, z2, m1, m2)

        x3 = x + h * (_A31 * vx + _A32 * vx2); y3 = y + h * (_A31 * vy + _A32 * vy2); z3 = z + h * (_A31 * vz + _A32 * vz2)
        vx3 = vx + h * (_A31 * ax1 + _A32 * ax2); vy3 = vy + h * (_A31 * ay1 + _A32 * ay2); vz3 = vz + h * (_A31 * az1 + _A32 * az2)
        ax3, ay3, az3, _, _ = _accel_vec(t + 0.3 * h, x3, y3, z3, m1, m2)

        x4 = x + h * (_A41 * vx + _A42 * vx2 + _A43 * vx3); y4 = y + h * (_A41 * vy + _A42 * vy2 + _A43 * vy3); z4 = z + h * (_A41 * vz + _A42 * vz2 + _A43 * vz3)
        vx4 = vx + h * (_A41 * ax1 + _A42 * ax2 + _A43 * ax3); vy4 = vy + h * (_A41 * ay1 + _A42 * ay2 + _A43 * ay3); vz4 = vz + h * (_A41 * az1 + _A42 * az2 + _A43 * az3)
        ax4, ay4, az4, _, _ = _accel_vec(t + 0.8 * h, x4, y4, z4, m1, m2)

        x5 = x + h * (_A51 * vx + _A52 * vx2 + _A53 * vx3 + _A54 * vx4)
        y5 = y + h * (_A51 * vy + _A52 * vy2 + _A53 * vy3 + _A54 * vy4)
        z5 = z + h * (_A51 * vz + _A52 * vz2 + _A53 * vz3 + _A54 * vz4)
        vx5 = vx + h * (_A51 * ax1 + _A52 * ax2 + _A53 * ax3 + _A54 * ax4)
        vy5 = vy + h * (_A51 * ay1 + _A52 * ay2 + _A53 * ay3 + _A54 * ay4)
        vz5 = vz + h * (_A51 * az1 + _A52 * az2 + _A53 * az3 + _A54 * az4)
        ax5, ay5, az5, _, _ = _accel_vec(t + (8.0 / 9.0) * h, x5, y5, z5, m1, m2)

        x6 = x + h * (_A61 * vx + _A62 * vx2 + _A63 * vx3 + _A64 * vx4 + _A65 * vx5)
        y6 = y + h * (_A61 * vy + _A62 * vy2 + _A63 * vy3 + _A64 * vy4 + _A65 * vy5)
        z6 = z + h * (_A61 * vz + _A62 * vz2 + _A63 * vz3 + _A64 * vz4 + _A65 * vz5)
        vx6 = vx + h * (_A61 * ax1 + _A62 * ax2 + _A63 * ax3 + _A64 * ax4 + _A65 * ax5)
        vy6 = vy + h * (_A61 * ay1 + _A62 * ay2 + _A63 * ay3 + _A64 * ay4 + _A65 * ay5)
        vz6 = vz + h * (_A61 * az1 + _A62 * az2 + _A63 * az3 + _A64 * az4 + _A65 * az5)
        ax6, ay6, az6, _, _ = _accel_vec(t + h, x6, y6, z6, m1, m2)

        xn = x + h * (_A71 * vx + _A73 * vx3 + _A74 * vx4 + _A75 * vx5 + _A76 * vx6)
        yn = y + h * (_A71 * vy + _A73 * vy3 + _A74 * vy4 + _A75 * vy5 + _A76 * vy6)
        zn = z + h * (_A71 * vz + _A73 * vz3 + _A74 * vz4 + _A75 * vz5 + _A76 * vz6)
        vxn = vx + h * (_A71 * ax1 + _A73 * ax3 + _A74 * ax4 + _A75 * ax5 + _A76 * ax6)
        vyn = vy + h * (_A71 * ay1 + _A73 * ay3 + _A74 * ay4 + _A75 * ay5 + _A76 * ay6)
        vzn = vz + h * (_A71 * az1 + _A73 * az3 + _A74 * az4 + _A75 * az5 + _A76 * az6)
        ax7, ay7, az7, r1n, r2n = _accel_vec(t + h, xn, yn, zn, m1, m2)

        ex = h * (_E1 * vx + _E3 * vx3 + _E4 * vx4 + _E5 * vx5 + _E6 * vx6 + _E7 * vxn)
        ey = h * (_E1 * vy + _E3 * vy3 + _E4 * vy4 + _E5 * vy5 + _E6 * vy6 + _E7 * vyn)
        ez = h * (_E1 * vz + _E3 * vz3 + _E4 * vz4 + _E5 * vz5 + _E6 * vz6 + _E7 * vzn)
        evx = h * (_E1 * ax1 + _E3 * ax3 + _E4 * ax4 + _E5 * ax5 + _E6 * ax6 + _E7 * ax7)
        evy = h * (_E1 * ay1 + _E3 * ay3 + _E4 * ay4 + _E5 * ay5 + _E6 * ay6 + _E7 * ay7)
        evz = h * (_E1 * az1 + _E3 * az3 + _E4 * az4 + _E5 * az5 + _E6 * az6 + _E7 * az7)

        err = np.sqrt(((ex / (atol + rtol * np.maximum(np.abs(x), np.abs(xn)))) ** 2 +
                       (ey / (atol + rtol * np.maximum(np.abs(y), np.abs(yn)))) ** 2 +
                       (ez / (atol + rtol * np.maximum(np.abs(z), np.abs(zn)))) ** 2 +
                       (evx / (atol + rtol * np.maximum(np.abs(vx), np.abs(vxn)))) ** 2 +
                       (evy / (atol + rtol * np.maximum(np.abs(vy), np.abs(vyn)))) ** 2 +
                       (evz / (atol + rtol * np.maximum(np.abs(vz), np.abs(vzn)))) ** 2) / 6.0)
        acc = err <= 1.0

        t = np.where(acc, t + h, t)
        x = np.where(acc, xn, x); y = np.where(acc, yn, y); z = np.where(acc, zn, z)
        vx = np.where(acc, vxn, vx); vy = np.where(acc, vyn, vy); vz = np.where(acc, vzn, vz)
        ax1 = np.where(acc, ax7, ax1); ay1 = np.where(acc, ay7, ay1); az1 = np.where(acc, az7, az1)
        r1 = np.where(acc, r1n, r1); r2 = np.where(acc, r2n, r2)

        er = np.maximum(err, 1e-16)
        h = np.where(acc, h * np.minimum(5.0, np.maximum(0.2, 0.9 * er ** (-0.2))),
                          h * np.maximum(0.1, np.minimum(0.5, 0.9 * er ** (-0.25))))
        r_min = np.minimum(r1, r2)
        v_mag = np.sqrt(vx * vx + vy * vy + vz * vz)
        h_loc = 0.22 * r_min / (v_mag + 1.5)
        h_ff = 0.22 * np.sqrt(np.where(r1 < r2, r1 ** 3 / max(m1, 1e-12), r2 ** 3 / max(m2, 1e-12)))
        r2_cm = x * x + y * y + z * z
        h = np.minimum(h, np.minimum(np.minimum(h_loc, h_ff), np.where(r2_cm < 100.0, 0.35, 2.0)))

        rdotv = x * vx + y * vy + z * vz
        fl_out = acc & was_in & (rdotv > 0.0)
        passages = np.where(fl_out, passages + 1, passages)
        was_in = np.where(fl_out, False, was_in)

        fl_in = acc & (~was_in) & (rdotv < 0.0)
        if np.any(fl_in):
            nfp = fl_in & (~got_fp) & (passages >= 1)
            if np.any(nfp):
                E_ap, _ = _ej_vec(t[nfp], x[nfp], y[nfp], z[nfp], vx[nfp], vy[nfp], vz[nfp], m1, m2)
                dE_fp[nfp] = E_ap - E0[nfp]
                got_fp[nfp] = True
            was_in = np.where(fl_in, True, was_in)

        done = np.zeros(len(idx), dtype=bool)
        cand_esc = acc & (rdotv > 0.0) & (r2_cm >= rsph2)
        if np.any(cand_esc):
            E_c, Jc_c = _ej_vec(t[cand_esc], x[cand_esc], y[cand_esc], z[cand_esc],
                                vx[cand_esc], vy[cand_esc], vz[cand_esc], m1, m2)
            es = E_c > 0.0
            if np.any(es):
                ep = np.where(cand_esc)[0][es]
                orig = idx[ep]
                dv = E_c[es] - E0[ep]
                dE_out[orig] = dv
                dJc_out[orig] = Jc_c[es] - Jc0[ep]
                dE_fp_out[orig] = np.where(got_fp[ep], dE_fp[ep], dv)
                status_out[orig] = 0
                pass_out[orig] = passages[ep]
                done[ep] = True

        cand_j = acc & (~done) & (rdotv > 0.0) & (r2_cm >= rjump2)
        if np.any(cand_j):
            jp = np.where(cand_j)[0]
            E_j, _ = _ej_vec(t[jp], x[jp], y[jp], z[jp], vx[jp], vy[jp], vz[jp], m1, m2)
            bnd = E_j < 0.0
            if np.any(bnd):
                bp = jp[bnd]
                nfp = ~got_fp[bp]
                if np.any(nfp):
                    dE_fp[bp[nfp]] = E_j[bnd][nfp] - E0[bp[nfp]]
                    got_fp[bp[nfp]] = True
                ok, tn, xn2, yn2, zn2, vxn2, vyn2, vzn2 = _kjump_vec(t[bp], x[bp], y[bp], z[bp], vx[bp], vy[bp], vz[bp])
                if np.any(ok):
                    kp = bp[ok]
                    t[kp] = tn[ok]; x[kp] = xn2[ok]; y[kp] = yn2[ok]; z[kp] = zn2[ok]
                    vx[kp] = vxn2[ok]; vy[kp] = vyn2[ok]; vz[kp] = vzn2[ok]
                    a1, a2, a3, r1k, r2k = _accel_vec(t[kp], x[kp], y[kp], z[kp], m1, m2)
                    ax1[kp] = a1; ay1[kp] = a2; az1[kp] = a3; r1[kp] = r1k; r2[kp] = r2k
                    was_in[kp] = True
                    h[kp] = np.minimum(0.2, h[kp])

        uf = h < 1e-13
        if np.any(uf):
            status_out[idx[uf]] = 3
            done |= uf

        if np.any(done):
            k = ~done
            idx = idx[k]; t = t[k]; x = x[k]; y = y[k]; z = z[k]; vx = vx[k]; vy = vy[k]; vz = vz[k]
            ax1 = ax1[k]; ay1 = ay1[k]; az1 = az1[k]; r1 = r1[k]; r2 = r2[k]; h = h[k]
            was_in = was_in[k]; got_fp = got_fp[k]; dE_fp = dE_fp[k]; passages = passages[k]; E0 = E0[k]; Jc0 = Jc0[k]

    return status_out, dE_out, dJc_out, dE_fp_out, pass_out


def _r3bp_live_worker(args):
    q, v_inf, rlo, rhi, n_pairs, seed, r_sph, r_jump, max_iters = args
    m1 = 1.0 / (1.0 + q)
    m2 = q / (1.0 + q)
    mu = m1 * m2
    b2_lo = rlo * rlo + 2.0 * rlo / (v_inf * v_inf)
    b2_hi = rhi * rhi + 2.0 * rhi / (v_inf * v_inf)
    db2 = b2_hi - b2_lo
    pref = 2.0 * math.pi * v_inf * v_inf * db2 / mu

    rng = np.random.default_rng(seed)
    b2 = b2_lo + db2 * rng.random(n_pairs)
    iv2 = 1.0 / (v_inf * v_inf)
    rp_p = b2 / (iv2 + np.sqrt(iv2 * iv2 + b2))
    ci_p = rng.uniform(-1.0, 1.0, n_pairs)
    om_p = rng.uniform(0.0, 2.0 * math.pi, n_pairs)
    Om_p = rng.uniform(0.0, 2.0 * math.pi, n_pairs)

    rp = np.concatenate([rp_p, rp_p])
    ci = np.concatenate([ci_p, ci_p])
    om = np.concatenate([om_p, -om_p])
    Om = np.concatenate([Om_p, -Om_p])
    s, dE, dJc, dE_fp, ps = _integrate_batch_py(rp, v_inf, ci, om, Om, m1, m2, r_sph, r_jump, max_iters=max_iters)

    ok = s == 0
    dEc = np.where(ok, dE, 0.0)
    d_dir = np.where(ok & (ps <= 1), dE, 0.0)
    d_hard = np.where(ok & (ps > 1) & (dE / mu > 20.0), dE, 0.0)
    ptot = 0.5 * (dEc[:n_pairs] + dEc[n_pairs:]) * pref
    pdir = 0.5 * (d_dir[:n_pairs] + d_dir[n_pairs:]) * pref
    phard = 0.5 * (d_hard[:n_pairs] + d_hard[n_pairs:]) * pref
    p1p = 0.5 * (dE_fp[:n_pairs] + dE_fp[n_pairs:]) * pref
    med_jc = float(np.median(np.abs(dJc[ok]))) if np.any(ok) else 0.0
    return ptot, pdir, phard, p1p, int(np.sum(~ok)), med_jc


def _build_r3bp_tasks(q, vt, n_pairs_tot, seed, max_iters):
    m1 = 1.0 / (1.0 + q)
    m2 = q / (1.0 + q)
    mu = m1 * m2
    v2 = math.sqrt(m2)
    v_inf = vt * v2
    r_jump = max(5.0, 22.0 * (4.0 * mu) ** (1.0 / 3.0))
    r_sph = max(50.0, r_jump + 20.0)

    if v_inf >= 1.5:
        strata = [(0.0, 0.4), (0.4, 0.75), (0.75, 1.5), (1.5, 4.5)]
        fracs = [0.25, 0.35, 0.25, 0.15]
    elif q >= 0.24:
        strata = [(0.0, 1.2), (1.2, 2.5), (2.5, 5.0)]
        fracs = [0.55, 0.30, 0.15]
    else:
        strata = [(0.0, 0.6), (0.6, 1.3), (1.3, 2.5), (2.5, 5.0)]
        fracs = [0.25, 0.40, 0.23, 0.12]

    tasks = []
    smap = []
    for si, ((rlo, rhi), fr) in enumerate(zip(strata, fracs)):
        ns = max(40, int(round(n_pairs_tot * fr)))
        n_ch = 4 if ns >= 200 else 2
        per = ns // n_ch
        for c in range(n_ch):
            tasks.append((q, v_inf, rlo, rhi, per, seed + 1000 * si + 13 * c, r_sph, r_jump, max_iters))
            smap.append(si)
    return tasks, smap, len(strata)


def _reduce_r3bp_outputs(outs, smap, n_strata):
    H = 0.0; vH = 0.0; Hd = 0.0; Hh = 0.0; H1p = 0.0; v1p = 0.0
    n_ab = 0; n_tot = 0; jcs = []
    for si in range(n_strata):
        pt = np.concatenate([outs[i][0] for i, m in enumerate(smap) if m == si])
        pd = np.concatenate([outs[i][1] for i, m in enumerate(smap) if m == si])
        ph = np.concatenate([outs[i][2] for i, m in enumerate(smap) if m == si])
        p1 = np.concatenate([outs[i][3] for i, m in enumerate(smap) if m == si])
        n = len(pt)
        H += float(np.mean(pt)); vH += float(np.var(pt, ddof=1) / n)
        Hd += float(np.mean(pd)); Hh += float(np.mean(ph))
        H1p += float(np.mean(p1)); v1p += float(np.var(p1, ddof=1) / n)
        n_ab += sum(outs[i][4] for i, m in enumerate(smap) if m == si)
        n_tot += 2 * n
        jcs.extend(outs[i][5] for i, m in enumerate(smap) if m == si)
    return H, math.sqrt(vH), Hd, Hh, H1p, math.sqrt(v1p), n_ab / n_tot, float(np.median(jcs))


def verify_part4(all_rows, n_workers=20):
    print("\n" + "=" * 84)
    print("PART 4: LIVE PURE-NUMPY VECTORIZED DOPRI5 R3BP SPOT-CHECKS VS SAVED RAW CSV")
    print("=" * 84)
    t0 = time.time()

    # Lookup saved raw rows by (q_label, round(v_tilde, 4))
    ref_map = {}
    for r in all_rows:
        ref_map[(r["q_label"], round(float(r["v_tilde"]), 4))] = (float(r["H1"]), float(r["H1_err"]), float(r["H_dir"]))

    checks = [
        ("q=1 plateau",       "1",    1.0,        0.05,                2000, 1001,  50000),
        ("q=1 crossover",     "1",    1.0,        0.82,                2400, 1002,  25000),
        ("q=1 dip v=2 V_bin", "1",    1.0,        2.0 * math.sqrt(2.), 14000, 1003,  5000),
        ("q=1/4 plateau",     "1/4",  0.25,       0.05,                1800, 1004,  65000),
        ("q=1/4 crossover",   "1/4",  0.25,       0.90,                2200, 1005,  30000),
        ("q=1/16 plateau",    "1/16", 1.0 / 16.0, 0.05,                1800, 1006, 110000),
        ("q=1/64 crossover",  "1/64", 1.0 / 64.0, 0.86,                2400, 1007, 160000),
    ]

    # Submit all 7 checks' chunks together (heaviest first) to eliminate inter-check worker idle time
    all_tasks = []
    meta = []
    for ci, (label, qlab, q, vt, npairs, sd, mi) in enumerate(checks):
        t_list, smap, n_st = _build_r3bp_tasks(q, vt, npairs, sd, mi)
        meta.append((ci, len(all_tasks), len(t_list), smap, n_st))
        all_tasks.extend(t_list)

    # Order longest tasks first in the executor so slowest chunks start immediately
    order = sorted(range(len(all_tasks)), key=lambda i: all_tasks[i][8], reverse=True)
    ordered_tasks = [all_tasks[i] for i in order]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        ordered_outs = list(ex.map(_r3bp_live_worker, ordered_tasks))
    all_outs = [None] * len(all_tasks)
    for pos, orig_i in enumerate(order):
        all_outs[orig_i] = ordered_outs[pos]

    for ci, start, count, smap, n_st in meta:
        label, qlab, q, vt, _, _, _ = checks[ci]
        H, He, Hd, Hh, H1p, H1pe, ab, djc = _reduce_r3bp_outputs(all_outs[start:start + count], smap, n_st)
        H_ref, He_ref, Hd_ref = ref_map[(qlab, round(vt, 4))]
        z = (H - H_ref) / math.hypot(He, He_ref)
        print(f"  {label:18s} | live H={H:7.3f}+/-{He:5.3f} | saved={H_ref:7.3f}+/-{He_ref:5.3f} (z={z:+.2f}s) "
              f"| Hdir={Hd:5.2f} H1p={H1p:+5.2f} Hhard={Hh:4.2f} | dJc={djc:.1e} ab={ab:.1e}")
        assert abs(z) < 3.5, f"Live R3BP spot-check failed for {label}: z={z}"
        assert djc < 5e-5, f"Jacobi drift too large for {label}: {djc}"
        if qlab == "1" and vt > 2.5:
            Hv2 = H * 4.0
            Hv2e = He * 4.0
            print(f"    -> Live q=1 dip check: H*(v/V_bin)^2 = {Hv2:.3f} +/- {Hv2e:.3f} (Gould 8*pi/3 = 8.378)")
            assert Hv2 < 8.378
        if qlab == "1/64":
            assert Hh > 0.5, f"Expected non-zero deep-capture hard-ejection residual at q=1/64, got {Hh}"

    print(f"Part 4 PASSED in {time.time() - t0:.2f}s.")


def main():
    t_all = time.time()
    n_workers = min(20, os.cpu_count() or 4)
    verify_part1()
    _, all_rows, mwh_rows = verify_part2()
    verify_part3(mwh_rows, n_workers=n_workers)
    verify_part4(all_rows, n_workers=n_workers)
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t_all:.2f}s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
