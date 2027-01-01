#!/usr/bin/env python3
"""High-precision aliasing-free deterministic Wiener-Hopf solver for the frozen-orbit
Melnikov-Wiener-Hopf (MWH) approximation to H_1(v_tilde; q -> 0).

Method:
  1. Evaluates the exact first-order parabolic Melnikov energy kick u(Q, i, omega, Omega)
     via Barker-subdivided 12-point Gauss-Legendre quadrature (dt_max = 2.8 rad, eliminating
     outer-eta oscillatory aliasing) around crossing points eta_pm = +/-sqrt(1/Q - 1) on an
     adaptive sinh-clustered phase grid resolving close-crossing dipoles down to b_min ~ 1e-5.
  2. For each sampled (Q, cos_i, omega) orbit and both antithetic signs +/-u (corresponding to
     omega and -omega), solves the Wiener-Hopf integral equation
         u_ov(a) = E[(X - a)_+] + E[u_ov(a - X) 1_{X <= a}]
     deterministically on a sinh-stretched grid a in [0, L] (default M = 256 nodes,
     L = max(14*sigma, 3.5*u_max)), eliminating all random-walk Monte Carlo noise and
     finite-step truncation bias.
  3. Checks Spitzer's exact identity u_ov^+(0) * u_ov^-(0) = sigma^2 / 2 on every single orbit!
  4. Evaluates G(eps0) = E[X 1_{X > -eps0}] + E[(u_ov(-X - eps0) - eps0) 1_{X <= -eps0}] across
     the entire v_tilde grid simultaneously, plus exact single-pass direct-escape H_dir^MWH(v_tilde)
     and exact Spitzer lower bound H_Spitzer(0).
  5. Computes exact 50-block jackknife uncertainties on v_{1/sqrt(2)}^MWH accounting for full
     orbit-to-orbit correlations between H_MWH(0) and H_MWH(v_tilde).

Outputs:
  - data/mwh_exact_curve.csv
  - data/mwh_summary.json
  - data/mwh_jackknife_blocks.npz

Caps Numba threads to <= 32.
"""
import os
os.environ.setdefault("NUMBA_NUM_THREADS", "32")
import argparse
import csv
import json
import math
import time
import numpy as np
from numba import njit, prange, set_num_threads


GL_X, GL_W = np.polynomial.legendre.leggauss(12)
GL_X = np.ascontiguousarray(GL_X, dtype=np.float64)
GL_W = np.ascontiguousarray(GL_W, dtype=np.float64)


@njit(inline="always")
def barker_inv(t_s, c_t):
    y = 1.5 * t_s / c_t
    ay = abs(y)
    w = (ay + math.sqrt(ay * ay + 1.0)) ** (1.0 / 3.0)
    eta = w - 1.0 / w
    return eta if y >= 0.0 else -eta


@njit(inline="always")
def crossing_params(Q, cos_i, omega, sgn_eta):
    sin_i = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
    co = math.cos(omega); so = math.sin(omega)
    Px = co; Py = so * cos_i; Pz = so * sin_i
    Sx = -so; Sy = co * cos_i; Sz = co * sin_i
    eta = sgn_eta * math.sqrt(1.0 / Q - 1.0)
    e2 = eta * eta
    c_t = math.sqrt(2.0 * Q * Q * Q)
    t_c = c_t * (eta + eta * e2 / 3.0)
    dt_deta = c_t * (1.0 + e2)
    rx = Q * (1.0 - e2) * Px + 2.0 * Q * eta * Sx
    ry = Q * (1.0 - e2) * Py + 2.0 * Q * eta * Sy
    rz = Q * (1.0 - e2) * Pz + 2.0 * Q * eta * Sz
    vx = (-2.0 * Q * eta * Px + 2.0 * Q * Sx) / dt_deta
    vy = (-2.0 * Q * eta * Py + 2.0 * Q * Sy) / dt_deta
    vz = (-2.0 * Q * eta * Pz + 2.0 * Q * Sz) / dt_deta
    phi_c = math.atan2(ry, rx)
    cph = math.cos(phi_c); sph = math.sin(phi_c)
    vr = vx * cph + vy * sph
    vphi = -vx * sph + vy * cph
    vrel = math.sqrt(vr * vr + (vphi - 1.0) ** 2 + vz * vz)
    denom = max(1e-12, vr * vr + vz * vz)
    dOm0 = -vz * (vphi - 1.0) * rz / denom
    delta = abs(vr) * vrel * abs(rz) / denom
    twopi = 2.0 * math.pi
    Om0 = (phi_c - t_c + dOm0) % twopi
    if Om0 < 0.0:
        Om0 += twopi
    return Om0, delta


@njit
def build_phase_grid(Q, cos_i, omega):
    twopi = 2.0 * math.pi
    n_base = 96
    max_n = n_base + 2 * (1 + 2 * 22)
    raw = np.empty(max_n, dtype=np.float64)
    cnt = 0
    for k in range(n_base):
        raw[cnt] = twopi * (k + 0.5) / n_base
        cnt += 1
    if Q < 0.99995:
        for sgn_idx in range(2):
            sgn = -1.0 if sgn_idx == 0 else 1.0
            Om0, delta = crossing_params(Q, cos_i, omega, sgn)
            if delta < 0.35:
                d_eff = max(delta, 1e-5)
                s_max = math.asinh(0.50 / d_eff)
                raw[cnt] = Om0
                cnt += 1
                for k in range(1, 23):
                    off = d_eff * math.sinh(s_max * k / 22.0)
                    v1 = (Om0 + off) % twopi
                    if v1 < 0.0: v1 += twopi
                    v2 = (Om0 - off) % twopi
                    if v2 < 0.0: v2 += twopi
                    raw[cnt] = v1; cnt += 1
                    raw[cnt] = v2; cnt += 1
    arr = np.sort(raw[:cnt])
    oms = np.empty(cnt, dtype=np.float64)
    m = 0
    for i in range(cnt):
        if m == 0 or (arr[i] - oms[m - 1]) > 1e-11:
            oms[m] = arr[i]
            m += 1
    if m > 1 and (oms[0] + twopi - oms[m - 1]) <= 1e-11:
        m -= 1
    oms = oms[:m]
    ws = np.empty(m, dtype=np.float64)
    for i in range(m):
        dl = oms[i] - oms[i - 1] if i > 0 else oms[0] + twopi - oms[m - 1]
        dr = oms[i + 1] - oms[i] if i < m - 1 else oms[0] + twopi - oms[m - 1]
        ws[i] = 0.5 * (dl + dr) / twopi
    return oms, ws


@njit
def eval_melnikov_u(Q, cos_i, omega, oms, gl_x, gl_w):
    sin_i = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
    co = math.cos(omega); so = math.sin(omega)
    Px = co; Py = so * cos_i; Pz = so * sin_i
    Sx = -so; Sy = co * cos_i; Sz = co * sin_i
    c_t = math.sqrt(2.0 * Q * Q * Q)

    # Aliasing-free outer cutoff: r_max >= max(60, 12*Q), subdivided uniformly in t with dt <= 2.8 rad
    r_target = max(60.0, 12.0 * Q)
    eta_max = max(3.0, math.sqrt(max(0.0, r_target / Q - 1.0)))
    if eta_max > 250.0:
        eta_max = 250.0

    anchors = np.empty(64, dtype=np.float64)
    na = 0
    anchors[na] = -eta_max; na += 1
    anchors[na] = 0.0; na += 1
    anchors[na] = eta_max; na += 1
    if Q < 0.999999:
        ec = math.sqrt(1.0 / Q - 1.0)
        offs = (-0.8, -0.25, -0.07, -0.018, -0.004, -0.0008, -0.00015, 0.0,
                0.00015, 0.0008, 0.004, 0.018, 0.07, 0.25, 0.8)
        for sgn_idx in range(2):
            sgn = -1.0 if sgn_idx == 0 else 1.0
            for o in offs:
                v = sgn * ec + o
                if -eta_max < v < eta_max:
                    anchors[na] = v; na += 1
    anchors_s = np.sort(anchors[:na])
    anc = np.empty(na, dtype=np.float64)
    nu = 0
    for i in range(na):
        if nu == 0 or (anchors_s[i] - anc[nu - 1]) > 1e-10:
            anc[nu] = anchors_s[i]; nu += 1

    dt_max = 2.8
    n_pan = 0
    for i in range(nu - 1):
        a = anc[i]; b = anc[i + 1]
        ta = c_t * (a + a * a * a / 3.0)
        tb = c_t * (b + b * b * b / 3.0)
        nsub = max(1, int(math.ceil(abs(tb - ta) / dt_max)))
        if abs(b - a) > 2.0 and (abs(a) < 5.0 or abs(b) < 5.0):
            nsub = max(nsub, int(math.ceil(abs(b - a) / 2.0)))
        n_pan += nsub

    pts = np.empty(n_pan + 1, dtype=np.float64)
    pidx = 0
    for i in range(nu - 1):
        a = anc[i]; b = anc[i + 1]
        ta = c_t * (a + a * a * a / 3.0)
        tb = c_t * (b + b * b * b / 3.0)
        nsub = max(1, int(math.ceil(abs(tb - ta) / dt_max)))
        if abs(b - a) > 2.0 and (abs(a) < 5.0 or abs(b) < 5.0):
            nsub = max(nsub, int(math.ceil(abs(b - a) / 2.0)))
        if nsub == 1:
            pts[pidx] = a; pidx += 1
        else:
            for s in range(nsub):
                t_s = ta + (tb - ta) * (s / nsub)
                pts[pidx] = barker_inv(t_s, c_t)
                pidx += 1
    pts[n_pan] = anc[nu - 1]

    ng = len(gl_x)
    n_tot = n_pan * ng
    t_arr = np.empty(n_tot, dtype=np.float64)
    dt_arr = np.empty(n_tot, dtype=np.float64)
    rx_arr = np.empty(n_tot, dtype=np.float64)
    ry_arr = np.empty(n_tot, dtype=np.float64)
    rz_arr = np.empty(n_tot, dtype=np.float64)
    inv_r3_arr = np.empty(n_tot, dtype=np.float64)

    idx = 0
    for p in range(n_pan):
        a_p = pts[p]; b_p = pts[p + 1]
        half = 0.5 * (b_p - a_p)
        mid = 0.5 * (a_p + b_p)
        for g in range(ng):
            eta = mid + half * gl_x[g]
            w_eta = half * gl_w[g]
            e2 = eta * eta
            t_arr[idx] = c_t * (eta + eta * e2 / 3.0)
            dt_arr[idx] = c_t * (1.0 + e2) * w_eta
            aP = Q * (1.0 - e2)
            aS = 2.0 * Q * eta
            rx_arr[idx] = aP * Px + aS * Sx
            ry_arr[idx] = aP * Py + aS * Sy
            rz_arr[idx] = aP * Pz + aS * Sz
            r = Q * (1.0 + e2)
            inv_r3_arr[idx] = 1.0 / (r * r * r)
            idx += 1

    m = len(oms)
    us = np.zeros(m, dtype=np.float64)
    for j in range(m):
        om = oms[j]
        acc = 0.0
        for i in range(n_tot):
            ang = t_arr[i] + om
            c2 = math.cos(ang); s2 = math.sin(ang)
            rx = rx_arr[i]; ry = ry_arr[i]; rz = rz_arr[i]
            dx = rx - c2; dy = ry - s2
            d2 = dx * dx + dy * dy + rz * rz
            inv_d3 = 1.0 / ((d2 + 1e-26) * math.sqrt(d2 + 1e-26))
            rdotv2 = -rx * s2 + ry * c2
            acc += rdotv2 * (inv_r3_arr[i] - inv_d3) * dt_arr[i]
        us[j] = acc
    return us


@njit(inline="always")
def interp_stretched(y, a, u_ov, M):
    if y <= 0.0:
        return u_ov[0]
    if y >= a[M - 1]:
        return u_ov[M - 1]
    lo = 0
    hi = M - 1
    while lo + 1 < hi:
        mid = (lo + hi) >> 1
        if a[mid] <= y:
            lo = mid
        else:
            hi = mid
    f = (y - a[lo]) / (a[lo + 1] - a[lo])
    return u_ov[lo] * (1.0 - f) + u_ov[lo + 1] * f


@njit
def solve_wh_stretched(u_vals, ws, sig, umax, M):
    """Deterministic Wiener-Hopf linear solver on sinh-stretched grid a in [0, L]."""
    L = max(14.0 * sig, 3.5 * umax)
    s0 = 0.04 * sig
    tmax = math.asinh(L / s0)
    a = np.empty(M, dtype=np.float64)
    for i in range(M):
        a[i] = s0 * math.sinh(tmax * i / (M - 1))
    a[0] = 0.0
    a[M - 1] = L

    A = np.eye(M, dtype=np.float64)
    rhs = np.zeros(M, dtype=np.float64)
    m = len(u_vals)
    for i in range(M):
        ai = a[i]
        r_acc = 0.0
        for k in range(m):
            uk = u_vals[k]
            wk = ws[k]
            if uk > ai:
                r_acc += wk * (uk - ai)
            else:
                y = ai - uk
                if y >= L:
                    A[i, M - 1] -= wk
                elif y <= 0.0:
                    A[i, 0] -= wk
                else:
                    lo = 0
                    hi = M - 1
                    while lo + 1 < hi:
                        mid = (lo + hi) >> 1
                        if a[mid] <= y:
                            lo = mid
                        else:
                            hi = mid
                    f = (y - a[lo]) / (a[lo + 1] - a[lo])
                    A[i, lo] -= wk * (1.0 - f)
                    A[i, lo + 1] -= wk * f
        rhs[i] = r_acc
    u_ov = np.linalg.solve(A, rhs)
    return a, u_ov


@njit(parallel=True)
def run_mwh_stratum(Q_arr, wQ_arr, ci_arr, om_arr, eps_grid, gl_x, gl_w, M_grid):
    n_samp = len(Q_arr)
    n_eps = len(eps_grid)
    H_samp = np.zeros((n_samp, n_eps), dtype=np.float64)
    H_dir_samp = np.zeros((n_samp, n_eps), dtype=np.float64)
    H_g1_samp = np.zeros((n_samp, n_eps), dtype=np.float64)
    sp_vals = np.zeros(n_samp, dtype=np.float64)
    mean_errs = np.zeros(n_samp, dtype=np.float64)
    spitzer_chk = np.zeros(n_samp, dtype=np.float64)

    for idx in prange(n_samp):
        Q = Q_arr[idx]
        pref = 4.0 * math.pi * wQ_arr[idx]
        cos_i = ci_arr[idx]
        omega = om_arr[idx]

        oms, ws = build_phase_grid(Q, cos_i, omega)
        us = eval_melnikov_u(Q, cos_i, omega, oms, gl_x, gl_w)
        m = len(oms)
        mean_u = 0.0
        for j in range(m):
            mean_u += ws[j] * us[j]
        mean_errs[idx] = abs(mean_u)
        uc = np.empty(m, dtype=np.float64)
        var_u = 0.0
        umax = 0.0
        for j in range(m):
            v = us[j] - mean_u
            uc[j] = v
            var_u += ws[j] * v * v
            av = abs(v)
            if av > umax:
                umax = av
        sig = math.sqrt(var_u)
        sp_vals[idx] = pref * sig / math.sqrt(2.0)

        if sig < 1e-13:
            spitzer_chk[idx] = 0.0
            continue

        # Solve Wiener-Hopf deterministically for +u and -u (antithetic pair omega, -omega)
        ap, up = solve_wh_stretched(uc, ws, sig, umax, M_grid)
        am, um = solve_wh_stretched(-uc, ws, sig, umax, M_grid)
        # Exact Spitzer identity checksum: u_+(0) * u_-(0) = sigma^2 / 2
        spitzer_chk[idx] = abs(up[0] * um[0] - 0.5 * var_u) / (0.5 * var_u)

        for ie in range(n_eps):
            e0 = eps_grid[ie]
            tot_H = 0.0
            tot_dir = 0.0
            tot_g1 = 0.0
            for j in range(m):
                wj = ws[j]
                # +u branch
                uj = uc[j]
                if e0 + uj > 0.0:
                    tot_dir += wj * uj
                    tot_H += wj * uj
                else:
                    tot_g1 += wj * (-uj - e0)
                    tot_H += wj * (interp_stretched(-uj - e0, ap, up, M_grid) - e0)
                # -u branch
                uj2 = -uj
                if e0 + uj2 > 0.0:
                    tot_dir += wj * uj2
                    tot_H += wj * uj2
                else:
                    tot_g1 += wj * (-uj2 - e0)
                    tot_H += wj * (interp_stretched(-uj2 - e0, am, um, M_grid) - e0)
            H_samp[idx, ie] = pref * 0.5 * tot_H
            H_dir_samp[idx, ie] = pref * 0.5 * tot_dir
            H_g1_samp[idx, ie] = pref * 0.5 * tot_g1

    return H_samp, H_dir_samp, H_g1_samp, sp_vals, mean_errs, spitzer_chk


def extract_mwh_turnover(vt_grid, H_curve):
    H0 = float(H_curve[0])
    target = H0 / math.sqrt(2.0)
    mask = (vt_grid >= 0.70) & (vt_grid <= 1.10)
    c2, c1, c0 = np.polyfit(vt_grid[mask], H_curve[mask], 2)
    roots = np.roots([c2, c1, c0 - target])
    real_roots = np.real(roots[np.isreal(roots)])
    return float(real_roots[np.argmin(np.abs(real_roots - 0.90))])


def run_mwh(n_scale=1.0, M_grid=256, out_dir="data", seed=20260101):
    set_num_threads(min(32, os.cpu_count() or 4))
    t0 = time.time()

    vt_grid = np.array([
        0.00, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60,
        0.70, 0.78, 0.82, 0.85, 0.87, 0.89, 0.91, 0.93, 0.96, 1.00,
        1.10, 1.25, 1.50, 1.75, 2.00, 2.50, 3.00, 4.00, 5.00, 6.00
    ], dtype=np.float64)
    eps_grid = 0.5 * vt_grid * vt_grid

    # 6 strata covering Q in [0, 6.0], with sqrt(|1-Q|) importance sampling on BOTH sides of Q = 1!
    # mode: 0 = uniform, 1 = s = sqrt(1-Q) for Q <= 1, 2 = s = sqrt(Q-1) for Q >= 1
    strata = [
        ("Q[0.0,0.5]",  0.0, 0.5,  int(round(10000 * n_scale)), 0),
        ("Q[0.5,1.0]",  0.5, 1.0,  int(round(15000 * n_scale)), 1),
        ("Q[1.0,1.25]", 1.0, 1.25, int(round(6000 * n_scale)),  2),
        ("Q[1.25,2.0]", 1.25, 2.0, int(round(4000 * n_scale)),  0),
        ("Q[2.0,3.5]",  2.0, 3.5,  int(round(3000 * n_scale)),  0),
        ("Q[3.5,6.0]",  3.5, 6.0,  int(round(2000 * n_scale)),  0),
    ]

    rng = np.random.default_rng(seed)
    n_blocks = 50
    H_blocks = np.zeros((n_blocks, len(vt_grid)))
    H_dir_blocks = np.zeros((n_blocks, len(vt_grid)))
    H_tot = np.zeros(len(vt_grid))
    H_var = np.zeros(len(vt_grid))
    H_dir_tot = np.zeros(len(vt_grid))
    H_dir_var = np.zeros(len(vt_grid))
    H_g1_tot = np.zeros(len(vt_grid))
    H_g1_var = np.zeros(len(vt_grid))
    sp_tot = 0.0; sp_var = 0.0
    stratum_diag = []
    n_orbits_tot = 0
    all_sp_chk = []

    for k, (lab, qlo, qhi, ns, mode) in enumerate(strata):
        ns = max(n_blocks, (ns // n_blocks) * n_blocks)
        t_s = time.time()
        r1 = rng.random(ns)
        r2 = rng.random(ns)
        r3 = rng.random(ns)
        if mode == 1:
            s_lo = math.sqrt(max(0.0, 1.0 - qhi))
            s_hi = math.sqrt(max(0.0, 1.0 - qlo))
            s = s_lo + (s_hi - s_lo) * r1
            Q_arr = 1.0 - s * s
            wQ_arr = 2.0 * s * (s_hi - s_lo)
        elif mode == 2:
            s_lo = math.sqrt(max(0.0, qlo - 1.0))
            s_hi = math.sqrt(max(0.0, qhi - 1.0))
            s = s_lo + (s_hi - s_lo) * r1
            Q_arr = 1.0 + s * s
            wQ_arr = 2.0 * s * (s_hi - s_lo)
        else:
            Q_arr = np.maximum(1e-5, qlo + (qhi - qlo) * r1)
            wQ_arr = np.full(ns, qhi - qlo, dtype=np.float64)
        ci_arr = -1.0 + 2.0 * r2
        om_arr = math.pi * r3

        Hs, Hds, Hg1s, sps, mes, spchk = run_mwh_stratum(
            Q_arr, wQ_arr, ci_arr, om_arr, eps_grid, GL_X, GL_W, M_grid
        )
        H_tot += np.mean(Hs, axis=0)
        H_var += np.var(Hs, axis=0, ddof=1) / ns
        H_dir_tot += np.mean(Hds, axis=0)
        H_dir_var += np.var(Hds, axis=0, ddof=1) / ns
        H_g1_tot += np.mean(Hg1s, axis=0)
        H_g1_var += np.var(Hg1s, axis=0, ddof=1) / ns
        sp_tot += float(np.mean(sps))
        sp_var += float(np.var(sps, ddof=1) / ns)
        n_orbits_tot += ns
        all_sp_chk.append(spchk)

        bsz = ns // n_blocks
        H_blocks += Hs.reshape(n_blocks, bsz, len(vt_grid)).mean(axis=1)
        H_dir_blocks += Hds.reshape(n_blocks, bsz, len(vt_grid)).mean(axis=1)

        stratum_diag.append({
            "stratum": lab,
            "n_orbits": ns,
            "H_MWH_0": float(np.mean(Hs[:, 0])),
            "H_MWH_0_err": float(np.std(Hs[:, 0], ddof=1) / math.sqrt(ns)),
            "H_dir_0": float(np.mean(Hds[:, 0])),
            "H_Spitzer_0": float(np.mean(sps)),
            "med_mean_u_err": float(np.median(mes)),
            "med_spitzer_rel_err": float(np.median(spchk)),
            "elapsed_s": round(time.time() - t_s, 2),
        })
        print(f"  {lab:12s} | N={ns:5d} | H0={np.mean(Hs[:,0]):7.4f}+/-{np.std(Hs[:,0],ddof=1)/math.sqrt(ns):.4f} "
              f"| Hdir0={np.mean(Hds[:,0]):6.4f} | med|<u>|={np.median(mes):.1e} | med_Sp={np.median(spchk):.1e} | {time.time()-t_s:.1f}s", flush=True)

    H_err = np.sqrt(H_var)
    H_dir_err = np.sqrt(H_dir_var)
    H_g1_err = np.sqrt(H_g1_var)
    sp_err = math.sqrt(sp_var)

    vc_full = extract_mwh_turnover(vt_grid, H_tot)
    vc_jk = np.empty(n_blocks)
    H_sum_blocks = np.sum(H_blocks, axis=0)
    for b in range(n_blocks):
        H_loo = (H_sum_blocks - H_blocks[b]) / (n_blocks - 1)
        vc_jk[b] = extract_mwh_turnover(vt_grid, H_loo)
    vc_err_jk = math.sqrt((n_blocks - 1.0) / n_blocks * float(np.sum((vc_jk - np.mean(vc_jk)) ** 2)))
    vc_g1 = extract_mwh_turnover(vt_grid, H_g1_tot)

    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "mwh_exact_curve.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["v_tilde", "eps0", "H_MWH", "H_MWH_err", "H_dir", "H_dir_err",
                    "H_G1", "H_G1_err", "H_cap", "R_WH_ratio", "H_vt2"])
        for i, vt in enumerate(vt_grid):
            ratio = float(H_tot[i] / H_g1_tot[i]) if H_g1_tot[i] > 1e-12 else float("nan")
            w.writerow([
                f"{vt:.4f}", f"{eps_grid[i]:.6f}",
                f"{H_tot[i]:.6f}", f"{H_err[i]:.6f}",
                f"{H_dir_tot[i]:.6f}", f"{H_dir_err[i]:.6f}",
                f"{H_g1_tot[i]:.6f}", f"{H_g1_err[i]:.6f}",
                f"{H_tot[i] - H_dir_tot[i]:.6f}", f"{ratio:.5f}",
                f"{H_tot[i] * vt * vt:.6f}"
            ])

    np.savez_compressed(
        os.path.join(out_dir, "mwh_jackknife_blocks.npz"),
        vt_grid=vt_grid,
        H_blocks=H_blocks,
        H_dir_blocks=H_dir_blocks,
    )

    H0 = float(H_tot[0]); H0_err = float(H_err[0])
    all_chk = np.concatenate(all_sp_chk)
    summary = {
        "n_orbits_total": n_orbits_tot,
        "M_wh_grid": M_grid,
        "n_jackknife_blocks": n_blocks,
        "seed": seed,
        "H_MWH_0": H0,
        "H_MWH_0_err": H0_err,
        "H_Spitzer_0": sp_tot,
        "H_Spitzer_0_err": sp_err,
        "H_dir_0": float(H_dir_tot[0]),
        "H_dir_0_err": float(H_dir_err[0]),
        "v_rt2_MWH": vc_full,
        "v_rt2_MWH_err_jk": vc_err_jk,
        "v_rt2_G1_MWH": vc_g1,
        "w_match_MWH": math.sqrt(16.0 * math.pi / (3.0 * H0)),
        "Phi_MWH": vc_full / math.sqrt(16.0 * math.pi / (3.0 * H0)),
        "med_spitzer_checksum_rel_err": float(np.median(all_chk)),
        "p95_spitzer_checksum_rel_err": float(np.percentile(all_chk, 95)),
        "elapsed_s": round(time.time() - t0, 2),
        "strata": stratum_diag,
    }
    with open(os.path.join(out_dir, "mwh_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\nMWH Summary ({n_orbits_tot} orbits, M={M_grid}, {time.time()-t0:.1f}s):")
    print(f"  H_MWH(0)     = {H0:.4f} +/- {H0_err:.4f}")
    print(f"  H_Spitzer(0) = {sp_tot:.4f} +/- {sp_err:.4f}")
    print(f"  H_dir(0)     = {H_dir_tot[0]:.4f} +/- {H_dir_err[0]:.4f}")
    print(f"  Spitzer checksum u+(0)*u-(0)=sig^2/2: med_rel_err={summary['med_spitzer_checksum_rel_err']:.2e}, p95={summary['p95_spitzer_checksum_rel_err']:.2e}")
    print(f"  v_rt2^MWH    = {vc_full:.4f} +/- {vc_err_jk:.4f} (jackknife) | v_rt2(G1) = {vc_g1:.4f}")
    print(f"  w_match_MWH  = {summary['w_match_MWH']:.4f} | Phi_MWH = {summary['Phi_MWH']:.4f}")
    for i, vt in enumerate(vt_grid):
        if vt in (0.0, 0.05, 0.10, 0.20, 0.50, 0.85, 0.89, 0.91, 1.50, 1.75, 2.00, 3.00, 4.00, 6.00):
            print(f"    vt={vt:4.2f} | H={H_tot[i]:7.4f}+/-{H_err[i]:.4f} | Hdir={H_dir_tot[i]:7.4f} | HG1={H_g1_tot[i]:7.4f} "
                  f"| R_WH={H_tot[i]/max(H_g1_tot[i],1e-12):.4f} | H*vt^2={H_tot[i]*vt*vt:6.3f}")


if __name__ == "__main__":
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float, default=2.5, help="Orbit count scale (2.5 = 100,000 orbits)")
    ap.add_argument("--M-grid", type=int, default=256)
    ap.add_argument("--out-dir", type=str, default=os.path.join(_script_dir, "data"))
    ap.add_argument("--seed", type=int, default=20260101)
    args = ap.parse_args()
    run_mwh(n_scale=args.scale, M_grid=args.M_grid, out_dir=args.out_dir, seed=args.seed)
