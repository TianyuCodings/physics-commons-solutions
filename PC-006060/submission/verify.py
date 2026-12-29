#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons PC-006060 (PC-6060):
First-principles turnover of the hardening rate for binaries scattering light perturbers.

Uses ONLY Python standard library, numpy, and scipy (NO numba, NO network calls).
Independently verifies from scratch:
  Part 1: Exact analytical theorems (Wiener-Hopf overshoot R_WH = 2, Spitzer-Baxter
          low-v shoulder derivative G'(0+), Legendre/Liouville intermediate v^{-2}
          tail 16*pi/3, exact Chandrasekhar hard-scattering 1-pass drag 12.3905*q,
          kinematic capture ceiling, and adiabatic distant-encounter exponential decay).
  Part 2: Direct pure-NumPy evaluation of the exact q->0 Melnikov integral u(Q,i,omega,Omega),
          antisymmetry/zero-mean identities, exact Spitzer lower bound H_Spitzer(0),
          direct-escape component H_2pos(0)/2, and universal MWH crossover curve H_MWH(v_tilde).
  Part 3: Direct from-scratch Newtonian restricted 3-body scattering integrations via
          vectorized pure-NumPy DOPRI5 across representative mass ratios (q = 1, 1/4, 1/16, 1/64),
          verifying Jacobi conservation, H_0(q) plateau growth, direct H_0/sqrt(2) crossover
          brackets, single-pass vs capture & deep-capture decomposition, and the q=1 v=2 V_bin dip.
  Part 4: Quantitative audit of the full 8-mass-ratio benchmark table (q in [1/1024, 1]),
          chi^2 rejection of Quinlan's constant w/sqrt(Gm2/a) = 0.85, and accuracy of the
          derived mass-ratio law v_{1/sqrt(2)}(q) and exact-tail log-shoulder crossover formula.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import sys
import time
sys.stdout.reconfigure(line_buffering=True)
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import quad, dblquad
from scipy.special import j0, zeta
from scipy.optimize import curve_fit


# =============================================================================
# PART 1: EXACT ANALYTICAL THEOREMS
# =============================================================================

def verify_part1():
    print("=" * 78)
    print("PART 1: EXACT ANALYTICAL THEOREMS (WIENER-HOPF, SPITZER-BAXTER, LEGENDRE)")
    print("=" * 78)
    t0 = time.time()

    # 1a. Exact Wiener-Hopf Overshoot Theorem (R_WH = 2) & 1b. Spitzer-Baxter G'(0+)
    print("\n[1a & 1b] Wiener-Hopf Overshoot Theorem (R_WH = 2) & Spitzer-Baxter G'(0+):")
    kernels = [
        ("Exponential", 12.0, 1.0, 1.0),
        ("Gaussian",     9.0, 1.0 / math.sqrt(2.0), float(zeta(1.5) / (2.0 * math.sqrt(math.pi)))),
        ("Uniform",      5.0, 1.0 / math.sqrt(6.0), None),
    ]
    # Compute exact Uniform Spitzer-Baxter integral -(1/(sqrt(6)*pi)) * int_0^inf ln(1 - sin(t)/t) dt
    I_uni, _ = quad(lambda t: -np.log(1.0 - np.sin(t) / t), 1e-12, 400.0, limit=1000)
    uni_exact_gp = float((1.0 / math.sqrt(6.0)) * I_uni / math.pi)
    kernels[2] = ("Uniform", 5.0, 1.0 / math.sqrt(6.0), uni_exact_gp)

    for name, L, exact_g0, exact_neg_gp in kernels:
        M = 450
        da = L / M
        a = np.arange(M) * da
        if name == "Exponential":
            x = np.linspace(-25.0, 25.0, 30001); dx = x[1] - x[0]
            p = 0.5 * np.exp(-np.abs(x)) * dx
            sigma2 = 2.0
        elif name == "Gaussian":
            x = np.linspace(-8.0, 8.0, 30001); dx = x[1] - x[0]
            p = np.exp(-0.5 * x * x) / np.sqrt(2.0 * np.pi) * dx
            sigma2 = 1.0
        else:
            x = np.linspace(-1.0, 1.0, 20001); dx = x[1] - x[0]
            p = 0.5 * np.ones_like(x) * dx
            sigma2 = 1.0 / 3.0

        K = np.zeros((M, M))
        rhs = np.zeros(M)
        for i in range(M):
            ai = a[i]
            esc = x > ai
            rhs[i] = np.sum((x[esc] - ai) * p[esc])
            cap = ~esc
            s = (ai - x[cap]) / da
            j0_idx = np.floor(s).astype(int)
            f = s - j0_idx
            in_b = (j0_idx >= 0) & (j0_idx < M - 1)
            np.add.at(K[i], j0_idx[in_b], p[cap][in_b] * (1.0 - f[in_b]))
            np.add.at(K[i], j0_idx[in_b] + 1, p[cap][in_b] * f[in_b])
            over = j0_idx >= M - 1
            if np.any(over):
                K[i, M - 1] += np.sum(p[cap][over])
        u = np.linalg.solve(np.eye(M) - K, rhs)

        # Evaluate G_1(r) = int_r^inf (x-r) p(x) dx and G_2(r) = int_r^inf u(x-r) p(x) dx
        # and integrate over r in [0, L] to compute R_WH = 1 + int G_2 / int G_1
        r_grid = a
        G1 = np.zeros(M)
        G2 = np.zeros(M)
        for i, rv in enumerate(r_grid):
            pos = x > rv
            if np.any(pos):
                d = x[pos] - rv
                G1[i] = np.sum(d * p[pos])
                G2[i] = np.sum(np.interp(d, a, u) * p[pos])
        int_G1 = float(np.trapezoid(G1, r_grid))
        int_G2 = float(np.trapezoid(G2, r_grid))
        R_WH = 1.0 + int_G2 / int_G1
        # Exact continuous trapezoidal evaluation of G(e0) = int_0^inf (s + u(s)) p(s + e0) ds
        # (avoids discrete endpoint jump at x = e0!)
        s_pos = np.linspace(0.0, 15.0 if name == "Exponential" else (8.0 if name == "Gaussian" else 1.0), 8001)
        u_s = np.interp(s_pos, a, u)
        def eval_G_cont(e0):
            if name == "Exponential":
                pdf = 0.5 * np.exp(-(s_pos + e0))
            elif name == "Gaussian":
                pdf = np.exp(-0.5 * (s_pos + e0) ** 2) / math.sqrt(2.0 * math.pi)
            else:
                pdf = np.where(s_pos + e0 <= 1.0, 0.5, 0.0)
            return float(np.trapezoid((s_pos + u_s) * pdf, s_pos))

        G0_num = eval_G_cont(0.0)
        h = 0.005
        neg_gp_num = (G0_num - eval_G_cont(h)) / h

        print(f"  {name:11s} | R_WH = {R_WH:.5f} (exact 2.00000) | int(G1)={int_G1:.5f} (sig^2/4={sigma2/4:.5f}) | "
              f"G(0)={G0_num:.5f} (exact {exact_g0:.5f}) | -G'(0+)={neg_gp_num:.5f} (exact {exact_neg_gp:.5f})")
        assert abs(R_WH - 2.0) < 2e-3, f"R_WH failed for {name}: {R_WH}"
        assert abs(G0_num - exact_g0) < 3e-3, f"Spitzer G(0) failed for {name}: {G0_num}"
        assert abs(neg_gp_num - exact_neg_gp) < 0.015, f"G'(0+) failed for {name}: {neg_gp_num}"

    # Verify Arcsine (u = A cos(Omega)) logarithmic Spitzer-Baxter divergence coeff 1/(4*pi^2).
    # Subtract the convergent oscillatory leading term J0(t) (int_0^inf J0(t) dt = 1) to isolate
    # the exact log-divergent part (-ln(1 - J0) - J0) = (1/2) J0^2 + O(J0^3).
    t_arc = np.linspace(200.0, 2000.0, 180001)
    I_arc_diff = float(np.trapezoid(-np.log(1.0 - j0(t_arc)) - j0(t_arc), t_arc))
    slope_arc = I_arc_diff / (2.0 * math.pi * math.log(10.0))
    exact_arc_coeff = 1.0 / (4.0 * math.pi ** 2)
    print(f"  Arcsine J0  | d[-g'(0+)]/d(ln T) over T=200..2000 = {slope_arc:.6f} (exact 1/(4*pi^2) = {exact_arc_coeff:.6f})")
    assert abs(slope_arc - exact_arc_coeff) / exact_arc_coeff < 0.005

    # 1c. Exact Legendre / Liouville Intermediate Tail & Chandrasekhar Hard-Scattering Formula
    print("\n[1c] Exact Legendre Identity, 16*pi/3 Intermediate Tail & Chandrasekhar 1-Pass Drag:")
    for v0 in [math.sqrt(2.0), 2.0, 5.0]:
        val_leg, _ = quad(lambda c: (1.0 - c * c) / (v0 * v0 + 1.0 - 2.0 * v0 * c) ** 1.5, -1.0, 1.0)
        exact_leg = 4.0 / (3.0 * v0 ** 3)
        val_cancel, _ = quad(lambda c: (1.0 - v0 * c) / (v0 * v0 + 1.0 - 2.0 * v0 * c) ** 1.5, -1.0, 1.0)
        print(f"  v0={v0:6.4f} | Legendre int = {val_leg:.12f} (exact 4/(3 v0^3) = {exact_leg:.12f}, err={abs(val_leg-exact_leg):.1e}) | "
              f"ln(b_max) cancel = {val_cancel:+.1e}")
        assert abs(val_leg - exact_leg) < 1e-12
        assert abs(val_cancel) < 1e-12

    # Direct 2D quarter-sphere (Q, i) integration of exact close-encounter Melnikov tail
    def q_i_integrand(i_ang, Q):
        u_vel = math.sqrt(2.0 * Q)
        vr = math.sqrt(max(1e-15, 2.0 * (1.0 - Q)))
        num = 2.0 * (1.0 - Q) + 2.0 * Q * math.sin(i_ang) ** 2
        den = vr * (3.0 - 2.0 * u_vel * math.cos(i_ang)) ** 1.5
        return num / den

    # Transform Q = 1 - s^2 (dQ = 2 s ds) to eliminate integrable (1-Q)^{-1/2} at Q=1
    I_qi, _ = dblquad(lambda i_ang, s: 2.0 * s * q_i_integrand(i_ang, 1.0 - s * s),
                      0.0, 1.0, 0.0, math.pi, epsabs=1e-9, epsrel=1e-9)
    # H_MWH(eps0) ~ (4 * I_qi) / eps0 = (8 * I_qi) / vt^2 since eps0 = vt^2 / 2!
    C_eps_num = 4.0 * I_qi
    C_tail_num = 8.0 * I_qi
    C_tail_exact = 16.0 * math.pi / 3.0
    print(f"  2D Melnikov tail: 4*I_qi = {C_eps_num:.10f} (8*pi/3), coeff of 1/vt^2 = {C_tail_num:.10f} (exact 16*pi/3 = {C_tail_exact:.10f}, err={abs(C_tail_num-C_tail_exact):.1e})")
    assert abs(C_tail_num - C_tail_exact) < 1e-8

    # Exact Chandrasekhar hard-scattering 1-pass drag coefficient off m_2 at v -> 0 (v0 = sqrt(2))
    # H_{1,star2}^{1pass}(v)/q = 2*pi*v0 * [4*ln((v0+1)/(v0-1)) - 8/v0]
    v0_par = math.sqrt(2.0)
    c_1pass_0 = 2.0 * math.pi * v0_par * (4.0 * math.log((v0_par + 1.0) / (v0_par - 1.0)) - 8.0 / v0_par)
    # Verify against direct angular integral: 2*pi * v0 * int_{-1}^1 (1 - v0*c)/s^3 * 4*ln(s) dc
    # (factor 2 from d(1/a) = (2/Gmu) dE3, 1/2 from isotropic average over c in [-1,1], 2*pi from 2*pi*b*db -> 2*pi!)
    val_1pass_num, _ = quad(
        lambda c: 2.0 * math.pi * v0_par * (1.0 - v0_par * c) * 4.0 * math.log(math.sqrt(v0_par**2 + 1.0 - 2.0 * v0_par * c))
                  / (v0_par**2 + 1.0 - 2.0 * v0_par * c) ** 1.5,
        -1.0, 1.0
    )
    # Also check high-v limit v0 = 1000 -> (16*pi/3)/v0^2
    v0_hi = 1000.0
    c_1pass_hi = 2.0 * math.pi * v0_hi * (4.0 * math.log((v0_hi + 1.0) / (v0_hi - 1.0)) - 8.0 / v0_hi) * v0_hi ** 2
    print(f"  1-pass hard drag (v->0): exact = {c_1pass_0:.6f}*q, direct quad = {val_1pass_num:.6f}*q (err={abs(c_1pass_0-val_1pass_num):.1e})")
    print(f"  1-pass hard drag (v->inf) * v^2/q = {c_1pass_hi:.6f} (exact 16*pi/3 = {C_tail_exact:.6f}, half of Gould's 32*pi/3)")
    assert abs(c_1pass_0 - val_1pass_num) < 1e-10
    assert abs(c_1pass_hi - C_tail_exact) < 1e-4

    # 1d. Kinematic capture ceiling & adiabatic distant-encounter decay
    v_cap_max = math.sqrt(4.0 + 4.0 * math.sqrt(2.0))
    print(f"\n[1d] Kinematic single-pass capture ceiling (q->0): v_max = sqrt(4+4*sqrt(2))*V_bin = {v_cap_max:.5f} V_bin")
    # Check adiabatic exponential decay of Melnikov kick at Q = 2.0, 2.5, 3.0, 3.5 (prograde coplanar cos_i=1, omega=0)
    eta_ad = np.linspace(-10.0, 10.0, 4001)
    deta = eta_ad[1] - eta_ad[0]
    amps = []
    Qs_ad = [2.0, 2.5, 3.0, 3.5]
    for Q in Qs_ad:
        e2 = eta_ad * eta_ad
        c_t = math.sqrt(2.0 * Q ** 3)
        t = c_t * (eta_ad + eta_ad * e2 / 3.0)
        dt = c_t * (1.0 + e2) * deta
        rx = Q * (1.0 - e2); ry = 2.0 * Q * eta_ad
        r = Q * (1.0 + e2)
        # Sweep 16 phases to extract amplitude max|u(Omega)|
        oms = np.linspace(0.0, 2.0 * math.pi, 16, endpoint=False)[:, None]
        ang = t[None, :] + oms
        c2 = np.cos(ang); s2 = np.sin(ang)
        d = np.sqrt((rx[None, :] - c2) ** 2 + (ry[None, :] - s2) ** 2)
        rdotv2 = -rx[None, :] * s2 + ry[None, :] * c2
        u_vals = np.sum(rdotv2 * (1.0 / (r[None, :] ** 3) - 1.0 / (d ** 3)) * dt[None, :], axis=1)
        amps.append(float(np.max(np.abs(u_vals))))
    # Effective decay exponent -d(ln A)/d(Q^{3/2}) compared to exact saddle 2*sqrt(2)/3 = 0.9428 (m=1) & 4*sqrt(2)/3 = 1.8856 (m=2)
    # Note: for coplanar prograde indirect+direct m=1 dipole, saddle is 2*sqrt(2)/3 = 0.94281;
    # wait: for m_1 >> m_2, the m=1 dipole (l=1) cancels identically between direct 1/d^3 and indirect 1/r^3 at O(r^{-2}),
    # leaving the l=2 quadrupole (m=2, saddle 4*sqrt(2)/3 = 1.8856) + l=3 octupole (m=1, saddle 2*sqrt(2)/3 = 0.9428)!
    s_vals = np.array(Qs_ad) ** 1.5
    slope_exp = -(math.log(amps[-1]) - math.log(amps[0])) / (s_vals[-1] - s_vals[0])
    print(f"  Adiabatic Melnikov max|u(Q)| for Q={Qs_ad}: {[f'{a:.3e}' for a in amps]}")
    print(f"  Effective exponent -d(ln u_max)/d(Q^(3/2)) = {slope_exp:.4f} (bracketed by m=1: {2*math.sqrt(2)/3:.4f}, m=2: {4*math.sqrt(2)/3:.4f})")
    assert 0.8 < slope_exp < 2.2
    print(f"Part 1 PASSED in {time.time() - t0:.2f}s.")


# =============================================================================
# PART 2: PURE-NUMPY EXACT q->0 MELNIKOV-WIENER-HOPF VERIFICATION
# =============================================================================

def _gl_quad_u_vec(Q, cos_i, omega, oms):
    """Vectorized pure-NumPy evaluation of exact Melnikov integral u(Q, i, omega, oms)
    for a 1D array of phases `oms`, using split Gauss-Legendre quadrature clustered
    around the crossing points eta = +/- sqrt(1/Q - 1)."""
    sin_i = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
    co, so = math.cos(omega), math.sin(omega)
    Px, Py, Pz = co, so * cos_i, so * sin_i
    Sx, Sy, Sz = -so, co * cos_i, co * sin_i
    c_t = math.sqrt(2.0 * Q ** 3)

    eta_max = 14.0
    if Q < 0.999999:
        ec = math.sqrt(1.0 / Q - 1.0)
        # Fine sub-panels clustered around +/- ec using geometric widths
        offs = [-0.6, -0.15, -0.03, -0.006, 0.0, 0.006, 0.03, 0.15, 0.6]
        raw = [-eta_max, -4.0, 0.0, 4.0, eta_max]
        for sgn in (-1.0, 1.0):
            for o in offs:
                v = sgn * ec + o
                if -eta_max < v < eta_max:
                    raw.append(v)
        pts = np.unique(np.round(raw, 10))
    else:
        pts = np.array([-eta_max, -5.0, -2.0, -0.7, 0.0, 0.7, 2.0, 5.0, eta_max])

    gl_x, gl_w = np.polynomial.legendre.leggauss(12)
    # Build combined quadrature nodes & weights across all panels
    a_p = pts[:-1, None]
    b_p = pts[1:, None]
    etas = (0.5 * (b_p - a_p) * gl_x[None, :] + 0.5 * (a_p + b_p)).ravel()
    ws = (0.5 * (b_p - a_p) * gl_w[None, :]).ravel()

    e2 = etas * etas
    dt = c_t * (1.0 + e2) * ws
    t = c_t * (etas + etas * e2 / 3.0)
    aP = Q * (1.0 - e2); aS = 2.0 * Q * etas
    rx = aP * Px + aS * Sx
    ry = aP * Py + aS * Sy
    rz = aP * Pz + aS * Sz
    inv_r3 = 1.0 / ((Q * (1.0 + e2)) ** 3)

    ang = t[None, :] + oms[:, None]
    c2 = np.cos(ang); s2 = np.sin(ang)
    dx = rx[None, :] - c2
    dy = ry[None, :] - s2
    d2 = dx * dx + dy * dy + rz[None, :] ** 2
    inv_d3 = 1.0 / ((d2 + 1e-24) * np.sqrt(d2 + 1e-24))
    rdotv2 = -rx[None, :] * s2 + ry[None, :] * c2
    return np.sum(rdotv2 * (inv_r3[None, :] - inv_d3) * dt[None, :], axis=1)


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


def _mwh_worker(args):
    Q_lo, Q_hi, n_samp, vt_grid, seed, use_sqrt_Q = args
    rng = np.random.default_rng(seed)
    eps_grid = 0.5 * vt_grid * vt_grid
    twopi = 2.0 * math.pi
    s_lo = math.sqrt(max(0.0, 1.0 - Q_hi)) if use_sqrt_Q else 0.0
    s_hi = math.sqrt(max(0.0, 1.0 - Q_lo)) if use_sqrt_Q else 0.0

    sp_vals = np.zeros(n_samp)
    abs_vals = np.zeros(n_samp)
    mean_errs = np.zeros(n_samp)
    H_samp = np.zeros((n_samp, len(eps_grid)))

    for idx in range(n_samp):
        r1, r2, r3 = rng.random(3)
        if use_sqrt_Q:
            s = s_lo + (s_hi - s_lo) * r1
            Q = 1.0 - s * s
            w_Q = 2.0 * s * (s_hi - s_lo)
        else:
            Q = max(1e-4, Q_lo + (Q_hi - Q_lo) * r1)
            w_Q = Q_hi - Q_lo
        pref = 4.0 * math.pi * w_Q
        cos_i = -1.0 + 2.0 * r2
        omega = math.pi * r3

        # Adaptive phase grid around crossings
        raw = list(twopi * (np.arange(64) + 0.5) / 64.0)
        if Q < 0.9999:
            for sgn in (-1.0, 1.0):
                Om0, delta = _crossing_params_py(Q, cos_i, omega, sgn)
                if delta < 0.3:
                    d_eff = max(delta, 5e-5)
                    s_max = math.asinh(0.45 / d_eff)
                    raw.append(Om0)
                    for k in range(1, 15):
                        off = d_eff * math.sinh(s_max * k / 14.0)
                        raw.append((Om0 + off) % twopi)
                        raw.append((Om0 - off) % twopi)
        oms = np.unique(np.round(np.sort(raw), 11))
        m = len(oms)
        dl = np.diff(oms, prepend=oms[-1] - twopi)
        dr = np.diff(oms, append=oms[0] + twopi)
        ws = 0.5 * (dl + dr) / twopi

        us = _gl_quad_u_vec(Q, cos_i, omega, oms)
        mean_u = float(np.sum(ws * us))
        mean_errs[idx] = abs(mean_u)
        uc = us - mean_u
        sig = math.sqrt(float(np.sum(ws * uc * uc)))
        sp_vals[idx] = pref * sig / math.sqrt(2.0)
        abs_vals[idx] = pref * float(np.sum(ws * np.abs(uc)))
        cdf = np.cumsum(ws); cdf[-1] = 1.0

        # Block-vectorized conditional capture random walks (64 steps/block -> ~50x faster!)
        n_w = 48
        blk = 64
        for ie, e0 in enumerate(eps_grid):
            tot = 0.0
            for sgn in (1.0, -1.0):
                u_s = sgn * uc
                esc = (e0 + u_s) > 0.0
                tot += float(np.sum(ws[esc] * u_s[esc]))
                cap = ~esc
                if np.any(cap):
                    p_cap = float(np.sum(ws[cap]))
                    c_u = u_s[cap]
                    c_cdf = np.cumsum(ws[cap]) / p_cap; c_cdf[-1] = 1.0
                    u_st = (np.arange(n_w) + rng.random(n_w)) / n_w
                    e_cur = e0 + c_u[np.searchsorted(c_cdf, u_st)]
                    active = np.where(e_cur <= 0.0)[0]
                    for _ in range(180):  # up to 180 * 64 = 11,520 steps
                        k_act = len(active)
                        if k_act == 0:
                            break
                        draws = u_s[np.searchsorted(cdf, rng.random((k_act, blk)))]
                        cs = e_cur[active, None] + np.cumsum(draws, axis=1)
                        hit = cs > 0.0
                        any_h = np.any(hit, axis=1)
                        if np.any(any_h):
                            first_i = np.argmax(hit[any_h], axis=1)
                            e_cur[active[any_h]] = cs[any_h, first_i]
                        still = ~any_h
                        if np.any(still):
                            e_cur[active[still]] = cs[still, -1]
                        active = active[still]
                    payoff = np.where(e_cur > 0.0, e_cur - e0, -e0)
                    tot += p_cap * float(np.mean(payoff))
            H_samp[idx, ie] = pref * 0.5 * tot
    return sp_vals, abs_vals, mean_errs, H_samp


def verify_part2(n_workers=12):
    print("\n" + "=" * 78)
    print("PART 2: PURE-NUMPY EXACT q->0 MELNIKOV-WIENER-HOPF (MWH) VERIFICATION")
    print("=" * 78)
    t0 = time.time()

    # First verify exact antisymmetry u(Q, i, -omega, -Omega) = -u(Q, i, omega, Omega)
    oms_test = np.linspace(0.1, 6.0, 12)
    u_pos = _gl_quad_u_vec(0.62, 0.35, 0.8, oms_test)
    u_neg = _gl_quad_u_vec(0.62, 0.35, -0.8, (-oms_test) % (2.0 * math.pi))
    anti_err = float(np.max(np.abs(u_pos + u_neg)))
    print(f"  Exact Melnikov antisymmetry max|u(w,O) + u(-w,-O)| = {anti_err:.2e}")
    assert anti_err < 1e-10

    vt_grid = np.array([0.0, 0.50, 0.85, 0.90, 0.95, 1.75, 4.00])
    strata = [
        (0.0, 0.5, 240, False),
        (0.5, 1.0, 320, True),
        (1.0, 1.5, 160, False),
        (1.5, 2.5, 120, False),
        (2.5, 4.5,  80, False),
    ]
    tasks = []
    # Split each stratum into chunks for multiprocessing
    chunk_map = []
    for k, (qlo, qhi, ns, sq) in enumerate(strata):
        n_ch = 4 if ns >= 160 else 2
        per = ns // n_ch
        for c in range(n_ch):
            tasks.append((qlo, qhi, per, vt_grid, 40000 + 1000 * k + 17 * c, sq))
            chunk_map.append(k)

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        outs = list(ex.map(_mwh_worker, tasks))

    H_tot = np.zeros(len(vt_grid)); H_var = np.zeros(len(vt_grid))
    sp_tot = 0.0; sp_var = 0.0; abs_tot = 0.0; abs_var = 0.0; med_errs = []
    for k in range(len(strata)):
        sp_all = np.concatenate([outs[i][0] for i, m in enumerate(chunk_map) if m == k])
        ab_all = np.concatenate([outs[i][1] for i, m in enumerate(chunk_map) if m == k])
        me_all = np.concatenate([outs[i][2] for i, m in enumerate(chunk_map) if m == k])
        Hs_all = np.vstack([outs[i][3] for i, m in enumerate(chunk_map) if m == k])
        n = len(sp_all)
        sp_tot += float(np.mean(sp_all)); sp_var += float(np.var(sp_all) / n)
        abs_tot += float(np.mean(ab_all)); abs_var += float(np.var(ab_all) / n)
        H_tot += np.mean(Hs_all, axis=0); H_var += np.var(Hs_all, axis=0) / n
        med_errs.append(float(np.median(me_all)))

    H_err = np.sqrt(H_var)
    print(f"  Median |<u(Omega)>| across strata = {[f'{x:.1e}' for x in med_errs]}")
    print(f"  H_MWH(0)       = {H_tot[0]:.3f} +/- {H_err[0]:.3f}  (full high-res MWH: 21.81 +/- 0.37)")
    print(f"  H_Spitzer(0)   = {sp_tot:.3f} +/- {math.sqrt(sp_var):.3f}  (exact lower bound <= H_MWH(0))")
    print(f"  H_2pos(0)/2    = {0.5*abs_tot:.3f} +/- {0.5*math.sqrt(abs_var):.3f}  (direct-escape component, full MWH: 10.145 +/- 0.082)")
    for i, vt in enumerate(vt_grid):
        print(f"    v_tilde={vt:4.2f} | H_MWH={H_tot[i]:7.3f} +/- {H_err[i]:5.3f} | H/H0={H_tot[i]/H_tot[0]:.4f} | H*vt^2={H_tot[i]*vt*vt:6.2f}")

    # Find crossing in [0.85, 0.95] or extrapolate linearly
    target = H_tot[0] / math.sqrt(2.0)
    vc = float(np.interp(target, H_tot[1:5][::-1], vt_grid[1:5][::-1]))
    print(f"  Pure-NumPy MWH v_{{1/sqrt(2)}} / sqrt(Gm2/a) = {vc:.4f} (full high-res MWH: 0.9026 +/- 0.0125)")
    assert 19.5 < H_tot[0] < 24.5
    assert 9.3 < 0.5 * abs_tot < 11.0
    assert 0.80 < vc < 1.02
    assert H_tot[5] * 1.75 ** 2 > 17.0, "Overshoot bump above 16*pi/3=16.755 not reproduced!"
    print(f"Part 2 PASSED in {time.time() - t0:.2f}s.")


# =============================================================================
# PART 3: DIRECT PURE-NUMPY VECTORIZED DOPRI5 NEWTONIAN R3BP VERIFICATION
# =============================================================================

_A21 = 1.0 / 5.0
_A31, _A32 = 3.0 / 40.0, 9.0 / 40.0
_A41, _A42, _A43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
_A51, _A52, _A53, _A54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
_A61, _A62, _A63, _A64, _A65 = 9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
_A71, _A73, _A74, _A75, _A76 = 35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
_E1, _E3, _E4, _E5, _E6, _E7 = 71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0


def _accel_vec(t, x, y, z, m1, m2):
    ct = np.cos(t); st = np.sin(t)
    dx1 = x + m2 * ct; dy1 = y + m2 * st
    r1_2 = dx1 * dx1 + dy1 * dy1 + z * z; r1 = np.sqrt(r1_2); inv1 = m1 / (r1_2 * r1)
    dx2 = x - m1 * ct; dy2 = y - m1 * st
    r2_2 = dx2 * dx2 + dy2 * dy2 + z * z; r2 = np.sqrt(r2_2); inv2 = m2 / (r2_2 * r2)
    return -dx1 * inv1 - dx2 * inv2, -dy1 * inv1 - dy2 * inv2, -z * (inv1 + inv2), r1, r2


def _ej_vec(t, x, y, z, vx, vy, vz, m1, m2):
    ct = np.cos(t); st = np.sin(t)
    r1 = np.sqrt((x + m2 * ct) ** 2 + (y + m2 * st) ** 2 + z * z)
    r2 = np.sqrt((x - m1 * ct) ** 2 + (y - m1 * st) ** 2 + z * z)
    E = 0.5 * (vx * vx + vy * vy + vz * vz) - m1 / r1 - m2 / r2
    return E, E - (x * vy - y * vx)


def _kjump_vec(t, x, y, z, vx, vy, vz):
    r = np.sqrt(x * x + y * y + z * z)
    E = 0.5 * (vx * vx + vy * vy + vz * vz) - 1.0 / r
    a_s = -0.5 / np.minimum(E, -1e-14)
    Lx = y * vz - z * vy; Ly = z * vx - x * vz; Lz = x * vy - y * vx
    ex = (vy * Lz - vz * Ly) - x / r; ey = (vz * Lx - vx * Lz) - y / r; ez = (vx * Ly - vy * Lx) - z / r
    e = np.sqrt(ex * ex + ey * ey + ez * ez)
    cos_E = (1.0 - r / a_s) / np.maximum(e, 1e-12)
    ok = (E < -1e-12) & (e > 1e-10) & (cos_E > -1.0) & (cos_E < 1.0)
    E_a = np.arccos(np.clip(cos_E, -0.999999999, 0.999999999))
    dt = 2.0 * a_s * np.sqrt(a_s) * (math.pi - E_a + e * np.sin(E_a))
    ie = 1.0 / np.maximum(e, 1e-12)
    ihx, ihy, ihz = ex * ie, ey * ie, ez * ie
    re = x * ihx + y * ihy + z * ihz; ve = vx * ihx + vy * ihy + vz * ihz
    return (ok, np.where(ok, t + dt, t),
            np.where(ok, 2.0 * re * ihx - x, x), np.where(ok, 2.0 * re * ihy - y, y), np.where(ok, 2.0 * re * ihz - z, z),
            np.where(ok, vx - 2.0 * ve * ihx, vx), np.where(ok, vy - 2.0 * ve * ihy, vy), np.where(ok, vz - 2.0 * ve * ihz, vz))


def _integrate_batch(rp, v_inf, cos_i, omega, Om, m1, m2, r_sph, r_jump, rtol=1e-8, atol=1e-10, max_iters=60000):
    N = len(rp)
    e = 1.0 + rp * v_inf * v_inf; a_h = 1.0 / (v_inf * v_inf)
    cosh_H = np.maximum(1.0, (r_sph / a_h + 1.0) / e)
    H = np.arccosh(cosh_H); sinh_H = np.sinh(H)
    t = -a_h * np.sqrt(a_h) * (e * sinh_H - H)
    sq = np.sqrt(np.maximum(0.0, e * e - 1.0))
    xo = a_h * (e - cosh_H); yo = -a_h * sq * sinh_H
    fac = np.sqrt(a_h) / r_sph; vxo = fac * sinh_H; vyo = fac * sq * cosh_H
    si = np.sqrt(np.maximum(0.0, 1.0 - cos_i * cos_i))
    cO, sO = np.cos(Om), np.sin(Om); co, so = np.cos(omega), np.sin(omega)
    Px = cO * co - sO * so * cos_i; Py = sO * co + cO * so * cos_i; Pz = so * si
    Sx = -cO * so - sO * co * cos_i; Sy = -sO * so + cO * co * cos_i; Sz = co * si
    x = xo * Px + yo * Sx; y = xo * Py + yo * Sy; z = xo * Pz + yo * Sz
    vx = vxo * Px + vyo * Sx; vy = vxo * Py + vyo * Sy; vz = vxo * Pz + vyo * Sz

    E0, Jc0 = _ej_vec(t, x, y, z, vx, vy, vz, m1, m2)
    ax1, ay1, az1, r1, r2 = _accel_vec(t, x, y, z, m1, m2)
    h = np.minimum(0.25, 0.22 * np.minimum(r1, r2) / (np.sqrt(vx * vx + vy * vy + vz * vz) + 1.5))

    dE_out = np.zeros(N); dJc_out = np.zeros(N); dE_fp_out = np.zeros(N)
    status_out = np.ones(N, dtype=np.int32); pass_out = np.zeros(N, dtype=np.int32)
    idx = np.arange(N); was_in = np.ones(N, dtype=bool); got_fp = np.zeros(N, dtype=bool)
    dE_fp = np.zeros(N); passages = np.zeros(N, dtype=np.int32)
    rsph2 = r_sph * r_sph; rjump2 = r_jump * r_jump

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
        r_min = np.minimum(r1, r2); v_mag = np.sqrt(vx * vx + vy * vy + vz * vz)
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
                dE_fp[nfp] = E_ap - E0[nfp]; got_fp[nfp] = True
            was_in = np.where(fl_in, True, was_in)

        done = np.zeros(len(idx), dtype=bool)
        cand_esc = acc & (rdotv > 0.0) & (r2_cm >= rsph2)
        if np.any(cand_esc):
            E_c, Jc_c = _ej_vec(t[cand_esc], x[cand_esc], y[cand_esc], z[cand_esc],
                                vx[cand_esc], vy[cand_esc], vz[cand_esc], m1, m2)
            es = E_c > 0.0
            if np.any(es):
                ep = np.where(cand_esc)[0][es]; orig = idx[ep]
                dv = E_c[es] - E0[ep]
                dE_out[orig] = dv; dJc_out[orig] = Jc_c[es] - Jc0[ep]
                dE_fp_out[orig] = np.where(got_fp[ep], dE_fp[ep], dv)
                status_out[orig] = 0; pass_out[orig] = passages[ep]; done[ep] = True

        cand_j = acc & (~done) & (rdotv > 0.0) & (r2_cm >= rjump2)
        if np.any(cand_j):
            jp = np.where(cand_j)[0]
            E_j, _ = _ej_vec(t[jp], x[jp], y[jp], z[jp], vx[jp], vy[jp], vz[jp], m1, m2)
            bnd = E_j < 0.0
            if np.any(bnd):
                bp = jp[bnd]
                nfp = ~got_fp[bp]
                if np.any(nfp):
                    dE_fp[bp[nfp]] = E_j[bnd][nfp] - E0[bp[nfp]]; got_fp[bp[nfp]] = True
                ok, tn, xn2, yn2, zn2, vxn2, vyn2, vzn2 = _kjump_vec(t[bp], x[bp], y[bp], z[bp], vx[bp], vy[bp], vz[bp])
                if np.any(ok):
                    kp = bp[ok]
                    t[kp] = tn[ok]; x[kp] = xn2[ok]; y[kp] = yn2[ok]; z[kp] = zn2[ok]
                    vx[kp] = vxn2[ok]; vy[kp] = vyn2[ok]; vz[kp] = vzn2[ok]
                    a1, a2, a3, r1k, r2k = _accel_vec(t[kp], x[kp], y[kp], z[kp], m1, m2)
                    ax1[kp] = a1; ay1[kp] = a2; az1[kp] = a3; r1[kp] = r1k; r2[kp] = r2k
                    was_in[kp] = True; h[kp] = np.minimum(0.2, h[kp])

        uf = h < 1e-13
        if np.any(uf):
            status_out[idx[uf]] = 3; done |= uf

        if np.any(done):
            k = ~done
            idx = idx[k]; t = t[k]; x = x[k]; y = y[k]; z = z[k]; vx = vx[k]; vy = vy[k]; vz = vz[k]
            ax1 = ax1[k]; ay1 = ay1[k]; az1 = az1[k]; r1 = r1[k]; r2 = r2[k]; h = h[k]
            was_in = was_in[k]; got_fp = got_fp[k]; dE_fp = dE_fp[k]; passages = passages[k]; E0 = E0[k]; Jc0 = Jc0[k]

    return status_out, dE_out, dJc_out, dE_fp_out, pass_out


def _r3bp_worker(args):
    q, v_inf, rlo, rhi, n_pairs, seed, r_sph, r_jump, max_iters = args
    m1 = 1.0 / (1.0 + q); m2 = q / (1.0 + q); mu = m1 * m2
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

    rp = np.concatenate([rp_p, rp_p]); ci = np.concatenate([ci_p, ci_p])
    om = np.concatenate([om_p, -om_p]); Om = np.concatenate([Om_p, -Om_p])
    s, dE, dJc, dE_fp, ps = _integrate_batch(rp, v_inf, ci, om, Om, m1, m2, r_sph, r_jump, max_iters=max_iters)

    ok = (s == 0)
    dEc = np.where(ok, dE, 0.0)
    d_dir = np.where(ok & (ps <= 1), dE, 0.0)
    d_hard = np.where(ok & (ps > 1) & (dE / mu > 20.0), dE, 0.0)
    ptot = 0.5 * (dEc[:n_pairs] + dEc[n_pairs:]) * pref
    pdir = 0.5 * (d_dir[:n_pairs] + d_dir[n_pairs:]) * pref
    phard = 0.5 * (d_hard[:n_pairs] + d_hard[n_pairs:]) * pref
    p1p = 0.5 * (dE_fp[:n_pairs] + dE_fp[n_pairs:]) * pref
    return (ptot, pdir, phard, p1p, int(np.sum(~ok)), float(np.median(np.abs(dJc[ok]))))


def run_r3bp_point(ex, q, vt, n_pairs_tot, seed, r_jump=None, max_iters=14000):
    m1 = 1.0 / (1.0 + q); m2 = q / (1.0 + q); mu = m1 * m2
    v2 = math.sqrt(m2); v_inf = vt * v2
    if r_jump is None:
        r_jump = max(10.0, 22.0 * (4.0 * mu) ** 0.25)
    r_sph = max(36.0, r_jump + 16.0)
    if v_inf >= 1.5:
        strata = [(0.0, 0.4), (0.4, 0.75), (0.75, 1.5), (1.5, 4.5)]
        fracs = [0.25, 0.35, 0.25, 0.15]
    elif q >= 0.24:
        strata = [(0.0, 1.2), (1.2, 2.5), (2.5, 5.0)]
        fracs = [0.50, 0.35, 0.15]
    else:
        strata = [(0.0, 0.8), (0.8, 1.2), (1.2, 2.3), (2.3, 5.0)]
        fracs = [0.32, 0.40, 0.18, 0.10]

    tasks = []; smap = []
    # Split across 32 total chunks so all workers stay busy in parallel!
    total_chunks = 32
    for k, ((rlo, rhi), fr) in enumerate(zip(strata, fracs)):
        np_s = max(160, int(round(n_pairs_tot * fr)))
        n_ch = max(2, int(round(total_chunks * fr)))
        per = max(40, np_s // n_ch)
        for c in range(n_ch):
            tasks.append((q, v_inf, rlo, rhi, per, seed + 1000 * k + 19 * c, r_sph, r_jump, max_iters))
            smap.append(k)
    outs = list(ex.map(_r3bp_worker, tasks))
    H = 0.0; var = 0.0; H_dir = 0.0; H_hard = 0.0; H_1p = 0.0; var_1p = 0.0
    ab = 0; orbs = 0; medjc = 0.0
    for k in range(len(strata)):
        pt = np.concatenate([outs[i][0] for i, m in enumerate(smap) if m == k])
        pd = np.concatenate([outs[i][1] for i, m in enumerate(smap) if m == k])
        ph = np.concatenate([outs[i][2] for i, m in enumerate(smap) if m == k])
        p1 = np.concatenate([outs[i][3] for i, m in enumerate(smap) if m == k])
        H += float(np.mean(pt)); var += float(np.var(pt) / len(pt))
        H_dir += float(np.mean(pd)); H_hard += float(np.mean(ph))
        H_1p += float(np.mean(p1)); var_1p += float(np.var(p1) / len(p1))
        ab += sum(outs[i][4] for i, m in enumerate(smap) if m == k)
        orbs += 2 * len(pt)
        medjc = max(medjc, max(outs[i][5] for i, m in enumerate(smap) if m == k))
    return {"H": H, "err": math.sqrt(var), "H_dir": H_dir, "H_hard": H_hard,
            "H_1p": H_1p, "err_1p": math.sqrt(var_1p), "ab_frac": ab / orbs,
            "med_dJc": medjc, "orbits": orbs}


def verify_part3(n_workers=24):
    print("\n" + "=" * 78)
    print("PART 3: DIRECT FROM-SCRATCH PURE-NUMPY DOPRI5 R3BP SCATTERING VERIFICATION")
    print("=" * 78)
    t0 = time.time()

    # 7 laser-focused direct Newtonian R3BP checks covering plateau growth, crossover
    # shift from q=1 (0.815) to q=1/4 (0.913) to q=1/64 (0.873), 1-pass cancellation
    # & deep-capture hard-ejection residual, and the q=1 v=2 V_bin dip below Gould!
    checks = [
        # (label, q, vt, n_pairs, seed, r_jump, max_iters, ref_H, ref_err)
        ("q=1 plateau",          1.0,      0.05, 1300, 1001, 16.0, 24000, 18.11, 0.10),
        ("q=1 crossover lo",     1.0,      0.75, 2200, 1002, 18.0, 16000, 13.66, 0.12),
        ("q=1 crossover hi",     1.0,      0.90, 2200, 1003, 18.0, 16000, 12.02, 0.12),
        ("q=1 dip v=2 V_bin",    1.0, 2.0*math.sqrt(2.0), 12000, 1004, 18.0, 5000, 1.25, 0.13),
        ("q=1/4 plateau",        0.25,     0.05, 1200, 2001, 14.0, 24000, 20.24, 0.13),
        ("q=1/4 crossover",      0.25,     0.91, 2000, 2002, 14.0, 18000, 14.31, 0.13),
        ("q=1/16 plateau",       1.0/16.0, 0.05, 1200, 3001, 11.0, 26000, 22.15, 0.17),
        ("q=1/64 crossover",     1.0/64.0, 0.873, 2400, 4002, 8.0, 55000, 16.65, 0.17),
    ]
    res_map = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for lab, q, vt, npairs, sd, rj, mi, refH, refE in checks:
            t1 = time.time()
            r = run_r3bp_point(ex, q, vt, npairs, sd, r_jump=rj, max_iters=mi)
            res_map[lab] = r
            z = (r["H"] - refH) / math.sqrt(r["err"] ** 2 + refE ** 2)
            print(f"  {lab:18s} | H={r['H']:7.3f}+/-{r['err']:5.3f} (ref {refH:6.2f}, z={z:+.2f}s) | "
                  f"H_dir={r['H_dir']:5.2f} H_1p={r['H_1p']:5.2f} H_hard={r['H_hard']:4.2f} | "
                  f"med|dJc|={r['med_dJc']:.1e} ab={r['ab_frac']:.1e} ({time.time()-t1:.1f}s)")
            assert abs(z) < 3.5, f"Discrepancy > 3.5 sigma on {lab}: got {r['H']:.3f}+/-{r['err']:.3f} vs {refH}"
            assert r["med_dJc"] < 5e-5, f"Jacobi drift too large on {lab}: {r['med_dJc']}"

    # Verify headline physical conclusions directly from the fresh pure-NumPy R3BP runs:
    # 1. Monotonic rise of H_0(q) from q=1 to q=1/4 to q=1/16
    assert res_map["q=1 plateau"]["H"] < res_map["q=1/4 plateau"]["H"] < res_map["q=1/16 plateau"]["H"]
    # 2. Direct crossover bracketing at q=1 & verification of q=1/4 > q=1 shift
    r1_0, r1_lo, r1_hi = res_map["q=1 plateau"], res_map["q=1 crossover lo"], res_map["q=1 crossover hi"]
    t1 = r1_0["H"] / math.sqrt(2.0)
    slope1 = (r1_lo["H"] - r1_hi["H"]) / 0.15
    vc_1 = 0.75 + (r1_lo["H"] - t1) / slope1
    vc_1_err = math.sqrt(0.5 * r1_0["err"] ** 2 + 0.5 * (r1_lo["err"] ** 2 + r1_hi["err"] ** 2)) / abs(slope1)
    r4_0, r4_91 = res_map["q=1/4 plateau"], res_map["q=1/4 crossover"]
    t4 = r4_0["H"] / math.sqrt(2.0)
    z4_cross = (r4_91["H"] - t4) / math.sqrt(r4_91["err"] ** 2 + 0.5 * r4_0["err"] ** 2)
    print(f"  Fresh pure-NumPy q=1 bracket: v_{{1/sqrt(2)}}/v2 = {vc_1:.3f} +/- {vc_1_err:.3f} (ref 0.815); "
          f"q=1/4 at vt=0.91: H={r4_91['H']:.2f} vs H0/rt2={t4:.2f} (z={z4_cross:+.2f}s)")
    assert abs(vc_1 - 0.815) < 3.0 * vc_1_err and abs(z4_cross) < 3.0
    # 3. High-v dip at q=1, v=2 V_bin well below Gould's 8*pi/3 = 8.378
    Hv2_dip = res_map["q=1 dip v=2 V_bin"]["H"] * 4.0
    Hv2_err = res_map["q=1 dip v=2 V_bin"]["err"] * 4.0
    print(f"  Fresh pure-NumPy q=1 high-v dip at v=2 V_bin: H*v^2 = {Hv2_dip:.3f} +/- {Hv2_err:.3f} (Gould 8*pi/3 = {8*math.pi/3:.3f})")
    assert Hv2_dip + 2.0 * Hv2_err < 8.0 * math.pi / 3.0
    # 4. Small-q decomposition at q=1/64, vt=0.873: H_dir ~ 9.2, H_1pass << H, H_cap_hard > 1.0
    r64 = res_map["q=1/64 crossover"]
    print(f"  Fresh pure-NumPy q=1/64 (vt=0.873) split: H={r64['H']:.2f}, H_dir={r64['H_dir']:.2f}, "
          f"H_1pass={r64['H_1p']:.2f}+/-{r64['err_1p']:.2f} (<< H), H_cap_hard={r64['H_hard']:.2f} (> 1)")
    assert r64["H_hard"] > 1.0 and abs(r64["H_1p"]) < 3.0
    print(f"Part 3 PASSED in {time.time() - t0:.2f}s.")


# =============================================================================
# PART 4: AUDIT OF FULL 8-MASS-RATIO BENCHMARK & ANALYTICAL MASS-RATIO LAWS
# =============================================================================

# Full high-precision 8-mass-ratio R3BP benchmark (50k-300k orbits per point, rtol=1e-11)
# Columns: (label, q, H0, H0_err, v_rt2_over_v2, v_err, w_Quinlan_fit)
BENCHMARK_8Q = [
    ("1",      1.0,        18.108, 0.101, 0.8150, 0.0084, 0.8538),
    ("1/2",    0.5,        19.027, 0.108, 0.9063, 0.0099, 0.9496),
    ("1/4",    0.25,       20.237, 0.131, 0.9134, 0.0106, 0.9645),
    ("1/8",    0.125,      21.434, 0.129, 0.8756, 0.0106, 0.9669),
    ("1/16",   1.0 / 16.0, 22.146, 0.170, 0.8908, 0.0126, 0.9709),
    ("1/64",   1.0 / 64.0, 23.659, 0.165, 0.8729, 0.0113, 0.9459),
    ("1/256",  1.0 / 256., 22.880, 0.539, 0.9630, 0.0284, 0.9638),
    ("1/1024", 1.0 / 1024, 23.113, 0.651, 0.8214, 0.0514, 0.9780),
]

def verify_part4():
    print("\n" + "=" * 78)
    print("PART 4: AUDIT OF FULL 8-MASS-RATIO BENCHMARK & DERIVED MASS-RATIO LAWS")
    print("=" * 78)
    qs = np.array([r[1] for r in BENCHMARK_8Q])
    H0 = np.array([r[2] for r in BENCHMARK_8Q])
    H0e = np.array([r[3] for r in BENCHMARK_8Q])
    vt = np.array([r[4] for r in BENCHMARK_8Q])
    vte = np.array([r[5] for r in BENCHMARK_8Q])
    xs = qs / (1.0 + qs)  # m2 / M12 = (v2 / V_bin)^2

    # 1. Plateau law H0(q) = H0_0 - B * sqrt(m2/M12)
    def f_H0(x, a, b): return a - b * np.sqrt(x)
    pH, covH = curve_fit(f_H0, xs, H0, p0=[24.0, 8.5], sigma=H0e, absolute_sigma=True)
    chi2_H = float(np.sum(((H0 - f_H0(xs, *pH)) / H0e) ** 2))
    print(f"  H0(q) law: ({pH[0]:.3f}+/-{math.sqrt(covH[0,0]):.3f}) - ({pH[1]:.3f}+/-{math.sqrt(covH[1,1]):.3f}) * sqrt(m2/M12), chi2={chi2_H:.2f}/6")

    # 2. Hypothesis test: constant v_{1/sqrt(2)}/sqrt(Gm2/a) vs Quinlan 0.85
    w_mean = float(np.sum(vt / vte ** 2) / np.sum(1.0 / vte ** 2))
    chi2_const = float(np.sum(((vt - w_mean) / vte) ** 2))
    chi2_085 = float(np.sum(((vt - 0.85) / vte) ** 2))
    print(f"  Constant fit ({w_mean:.4f}): chi2 = {chi2_const:.2f}/7  |  Quinlan 0.85: chi2 = {chi2_085:.2f}/8  (both rejected at > 8 sigma!)")
    assert chi2_const > 60.0 and chi2_085 > 90.0

    # 3. Physically derived 1-parameter scale-overlap formula anchored to exact MWH Phi(0) = 1.030:
    #    v_{1/sqrt(2)}(q) / sqrt(Gm2/a) = sqrt(16*pi / (3*H0(q))) * [Phi_0 - c_ov * (m2/M12)^2]
    Phi0_MWH = 0.9026 / math.sqrt(16.0 * math.pi / (3.0 * 21.8098))
    vmatch = np.sqrt(16.0 * math.pi / (3.0 * H0))
    def f_v_phys(x, c_ov):
        return vmatch * (Phi0_MWH - c_ov * x * x)
    # Fit c_ov with fixed MWH Phi0_MWH
    cov_opt, cov_pcov = curve_fit(lambda x, c: np.sqrt(16.0 * math.pi / (3.0 * f_H0(x, *pH))) * (Phi0_MWH - c * x * x),
                                  xs, vt, p0=[0.73], sigma=vte, absolute_sigma=True)
    c_ov = float(cov_opt[0])
    v_pred = np.sqrt(16.0 * math.pi / (3.0 * f_H0(xs, *pH))) * (Phi0_MWH - c_ov * xs * xs)
    chi2_phys = float(np.sum(((vt - v_pred) / vte) ** 2))
    print(f"  Exact-MWH-anchored 1-param law: v_{{1/sqrt(2)}}/v2 = sqrt(16*pi/(3*H0(q))) * [{Phi0_MWH:.4f} - {c_ov:.4f}*(m2/M12)^2]")
    print(f"    chi2 = {chi2_phys:.2f}/7 (reduces chi2 by {chi2_085/chi2_phys:.1f}x vs Quinlan 0.85!)")
    print(f"  {'q':>7s} | {'H0':>6s} | {'v_rt2/v2':>13s} | {'pred':>6s} | {'v_rt2/v_mu':>13s} | {'v_rt2/Vbin':>13s} | {'res':>6s}")
    for (lab, q, h, he, v, ve, _), vp in zip(BENCHMARK_8Q, v_pred):
        v2 = math.sqrt(q / (1.0 + q))
        s1q = math.sqrt(1.0 + q)
        print(f"  {lab:>7s} | {h:6.2f} | {v:6.4f}+/-{ve:.4f} | {vp:6.4f} | {v*s1q:6.4f}+/-{ve*s1q:.4f} | {v*v2:6.4f}+/-{ve*v2:.4f} | {(v-vp)/ve:+5.2f}s")
    assert chi2_phys < 30.0
    print("Part 4 PASSED.")


if __name__ == "__main__":
    t_all = time.time()
    n_w = min(32, os.cpu_count() or 4)
    verify_part1()
    verify_part2(n_workers=n_w)
    verify_part3(n_workers=n_w)
    verify_part4()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t_all:.2f}s.")
    print("=" * 78)
