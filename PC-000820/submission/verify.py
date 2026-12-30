#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-000820 (PC-820):
"Is the El Nino-Southern Oscillation damped or self-sustained?"

Requirements: Python 3 stdlib, numpy, scipy only. No network access.
Deterministic seeds throughout. Expected runtime: ~100-140 seconds (< 3 minutes).

Embedded public-domain observational datasets (downloaded 2026-12-27):
  1. HadISST1.1 Nino3 & Nino3.4 monthly SST anomalies (1870-01 to 2024-12, N=1860 mo)
     Source: NOAA Physical Sciences Laboratory (PSL)
     URLs: https://psl.noaa.gov/data/timeseries/month/data/nino3.long.anom.csv
           https://psl.noaa.gov/data/timeseries/month/data/nino34.long.anom.csv
  2. ERSSTv5 Nino3 & Nino3.4 monthly SST anomalies (1980-01 to 2026-06, N=558 mo)
     Source: NOAA Climate Prediction Center (CPC)
     URL:  https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii
  3. Equatorial Pacific (5N-5S, 120E-80W) and Western Pacific (5N-5S, 120E-155W)
     Warm Water Volume (WWV) anomalies (1980-01 to 2026-06, N=558 mo, units 1e14 m^3)
     Source: NOAA Pacific Marine Environmental Laboratory (PMEL) GTMBA Project Office
     URLs: https://www.pmel.noaa.gov/tao/wwv/data/wwv.dat
           https://www.pmel.noaa.gov/tao/wwv/data/wwv_west.dat
"""

import base64
import hashlib
import json
import time
import zlib

import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.integrate import solve_ivp
from scipy.special import erfcx
from scipy.stats import kurtosis, skew

# ---------------------------------------------------------------------------
# 0. Embedded NOAA public-domain datasets & SHA-256 integrity verification
# ---------------------------------------------------------------------------
NOAA_PAYLOAD_SHA256 = "6f263b3ec140289616d1469791b375b84c461dda4a447f50b51b14399c5dc2c9"
NOAA_PAYLOAD_B64 = (
    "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"
)


def load_embedded_noaa():
    raw = zlib.decompress(base64.b64decode(NOAA_PAYLOAD_B64))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == NOAA_PAYLOAD_SHA256, f"SHA-256 mismatch: {digest} != {NOAA_PAYLOAD_SHA256}"
    return json.loads(raw.decode("ascii"))


# ---------------------------------------------------------------------------
# Core numerical tools: 2D Fokker-Planck PDE solver & Seasonal Trapz-IV
# ---------------------------------------------------------------------------
def kurt_analytic_hopf(Lam):
    """Exact stochastic-averaging stationary kurtosis Kurt(T) = (3/2)*(1 + Lam*M(Lam))/M(Lam)^2."""
    mills = np.sqrt(2.0 / np.pi) / erfcx(-np.asarray(Lam, dtype=float) / np.sqrt(2.0))
    M = Lam + mills
    return 1.5 * (1.0 + Lam * M) / (M**2)


def solve_fp_2d(R, eps, F1, F2, bT, cT, bh, B, sigT, sigH,
                strat=False, NT=141, Nh=141, LT=6.0, Lh=6.0,
                Tmin=None, Tmax=None, hmin=None, hmax=None):
    """2nd-order conservative finite-volume solver for the stationary 2D Fokker-Planck PDE:
       -d_T(f_T p) - d_h(f_h p) + d_TT(D_T p) + D_h d_hh p = 0
    on [Tmin, Tmax] x [hmin, hmax] (default [-LT, LT] x [-Lh, Lh]) with zero-flux boundaries.
    """
    T = np.linspace(-LT if Tmin is None else Tmin, LT if Tmax is None else Tmax, NT)
    h = np.linspace(-Lh if hmin is None else hmin, Lh if hmax is None else hmax, Nh)
    dT = T[1] - T[0]
    dh = h[1] - h[0]
    N = NT * Nh

    def idx(i, j):
        return i * Nh + j

    TT, HH = np.meshgrid(T, h, indexing="ij")
    pos_c = TT > 0.0
    s_drift = (0.5 * sigT**2 * B * np.where(pos_c, 1.0 + B * TT, 0.0)) if strat else 0.0
    fT = R * TT + F1 * HH + bT * TT**2 - cT * TT**3 + s_drift
    gT = sigT * (1.0 + B * np.where(pos_c, TT, 0.0))
    DT = 0.5 * gT**2
    fh = -eps * HH - F2 * TT - bh * TT**2
    Dh = 0.5 * sigH**2

    I, J = np.meshgrid(np.arange(NT - 1), np.arange(Nh), indexing="ij")
    id_i = idx(I, J).ravel()
    id_ip1 = idx(I + 1, J).ravel()
    c_i = (0.5 * fT[:-1, :] + DT[:-1, :] / dT) / dT
    c_ip1 = (0.5 * fT[1:, :] - DT[1:, :] / dT) / dT

    I2, J2 = np.meshgrid(np.arange(NT), np.arange(Nh - 1), indexing="ij")
    id_j = idx(I2, J2).ravel()
    id_jp1 = idx(I2, J2 + 1).ravel()
    ch_j = (0.5 * fh[:, :-1] + Dh / dh) / dh
    ch_jp1 = (0.5 * fh[:, 1:] - Dh / dh) / dh

    rows = np.concatenate([id_i, id_i, id_ip1, id_ip1, id_j, id_j, id_jp1, id_jp1])
    cols = np.concatenate([id_i, id_ip1, id_i, id_ip1, id_j, id_jp1, id_j, id_jp1])
    vals = np.concatenate([
        -c_i.ravel(), -c_ip1.ravel(), c_i.ravel(), c_ip1.ravel(),
        -ch_j.ravel(), -ch_jp1.ravel(), ch_j.ravel(), ch_jp1.ravel(),
    ])
    M = sp.coo_matrix((vals, (rows, cols)), shape=(N, N)).tolil()
    M[-1, :] = dT * dh
    rhs = np.zeros(N)
    rhs[-1] = 1.0
    p = spla.spsolve(M.tocsc(), rhs).reshape(NT, Nh)
    w = p * dT * dh
    w /= w.sum()
    pT = p.sum(axis=1) * dh
    pT /= (pT.sum() * dT)
    mu = float(np.sum(T * pT) * dT)
    var = float(np.sum((T - mu)**2 * pT) * dT)
    sk = float(np.sum((T - mu)**3 * pT) * dT / (var**1.5))
    kt = float(np.sum((T - mu)**4 * pT) * dT / (var**2))
    bdry = float((np.abs(p[0, :]).sum() + np.abs(p[-1, :]).sum()
                  + np.abs(p[:, 0]).sum() + np.abs(p[:, -1]).sum()) * dT * dh)
    return {
        "TT": TT, "HH": HH, "w": w, "fT": fT, "fh": fh, "gT": gT,
        "mu": mu, "std": np.sqrt(var), "skew": sk, "kurt": kt, "bdry": bdry,
    }


DT_MO = 1.0 / 12.0


def _solve_linear(A, b):
    try:
        return np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        return la.lstsq(A, b)[0]


def build_trapz_iv_mats(T, h, lag=2, seasonal=True, full_cubic=False, include_bh=True):
    N = len(T)
    s0 = lag - 1
    T0, T1 = T[s0:-1], T[s0 + 1:]
    h0, h1 = h[s0:-1], h[s0 + 1:]
    Tz, hz = T[:N - lag], h[:N - lag]
    dT = (T1 - T0) / DT_MO
    dh = (h1 - h0) / DT_MO
    ones = np.ones_like(T0)
    t0 = np.arange(s0, N - 1)
    t1 = np.arange(s0 + 1, N)
    tm = 0.5 * (t0 + t1)

    def basisT(a, b, ti):
        cols = [ones, a, b]
        if seasonal:
            cols += [a * np.cos(2.0 * np.pi * ti / 12.0), a * np.sin(2.0 * np.pi * ti / 12.0)]
        if full_cubic:
            cols += [a**2, a * b, b**2, a**3, a**2 * b, a * b**2, b**3]
        else:
            cols += [a**2, a**3]
        return np.column_stack(cols)

    WT = 0.5 * (basisT(T0, h0, t0) + basisT(T1, h1, t1))
    ZT = basisT(Tz, hz, tm)
    if full_cubic:
        Wh = 0.5 * (
            np.column_stack([ones, T0, h0, T0**2, T0 * h0, h0**2, T0**3, T0**2 * h0, T0 * h0**2, h0**3])
            + np.column_stack([ones, T1, h1, T1**2, T1 * h1, h1**2, T1**3, T1**2 * h1, T1 * h1**2, h1**3])
        )
        Zh = np.column_stack([ones, Tz, hz, Tz**2, Tz * hz, hz**2, Tz**3, Tz**2 * hz, Tz * hz**2, hz**3])
    elif include_bh:
        Wh = 0.5 * (np.column_stack([ones, T0, h0, T0**2]) + np.column_stack([ones, T1, h1, T1**2]))
        Zh = np.column_stack([ones, Tz, hz, Tz**2])
    else:
        Wh = 0.5 * (np.column_stack([ones, T0, h0]) + np.column_stack([ones, T1, h1]))
        Zh = np.column_stack([ones, Tz, hz])
    return WT, ZT, dT, Wh, Zh, dh, Tz


def solve_trapz_iv_fp(WT, ZT, dT, Wh, Zh, dh, Tz=None, weighted=False, B_w=0.6,
                      full_cubic=False, include_bh=True, compute_hac=False, L_hac=6):
    w = (1.0 / (1.0 + B_w * np.maximum(0.0, Tz))**2) if (weighted and Tz is not None) else np.ones(len(dT))
    ZTw = ZT * w[:, None] if (weighted and Tz is not None) else ZT
    bT = _solve_linear(ZTw.T @ WT, ZTw.T @ dT)
    bH = _solve_linear(Zh.T @ Wh, Zh.T @ dh)
    c0, R0, F1 = bT[0], bT[1], bT[2]
    d0, a_hT, a_hh = bH[0], bH[1], bH[2]
    eps = -a_hh
    g_mean = 0.5 * (R0 - eps)

    if not full_cubic:
        b_T, c_T = bT[-2], bT[-1]
        a_hT2 = bH[3] if include_bh else 0.0
        if abs(a_hh) > 1e-6 and abs(c_T) > 1e-8:
            poly = [c_T, b_T - F1 * a_hT2 / a_hh, R0 - F1 * a_hT / a_hh, c0 - F1 * d0 / a_hh]
            roots = np.roots(poly)
            rr = roots[np.abs(roots.imag) < 1e-6].real
            Tstar = float(rr[np.argmin(np.abs(rr))]) if len(rr) > 0 else 0.0
        elif abs(a_hh) > 1e-6:
            denom = R0 - F1 * a_hT / a_hh
            Tstar = float(-(c0 - F1 * d0 / a_hh) / denom) if abs(denom) > 1e-6 else 0.0
        else:
            Tstar = 0.0
        R_fp = R0 + 2.0 * b_T * Tstar + 3.0 * c_T * Tstar**2
        g_fp = 0.5 * (R_fp - eps)
    else:
        c_T = bT[8] if WT.shape[1] == 12 else bT[6]
        Tstar = 0.0
        R_fp = R0
        g_fp = g_mean

    out = {"g_mean": float(g_mean), "g_fp": float(g_fp), "Tstar": float(Tstar),
           "R0": float(R0), "R_fp": float(R_fp), "eps": float(eps), "cT": float(c_T)}
    if compute_hac:
        eT = dT - WT @ bT
        eH = dh - Wh @ bH
        G = np.hstack([ZTw * eT[:, None], Zh * eH[:, None]])
        n = G.shape[0]
        S = (G.T @ G) / n
        for l in range(1, L_hac + 1):
            wt = 1.0 - l / (L_hac + 1.0)
            Gl = (G[l:].T @ G[:-l]) / n
            S += wt * (Gl + Gl.T)
        pT, pH = WT.shape[1], Wh.shape[1]
        J = np.zeros((pT + pH, pT + pH))
        J[:pT, :pT] = (ZTw.T @ WT) / n
        J[pT:, pT:] = (Zh.T @ Wh) / n
        Jinv = la.inv(J)
        V = (Jinv @ S @ Jinv.T) / n
        c_vec = np.zeros(pT + pH)
        c_vec[1] = 0.5
        c_vec[pT + 2] = 0.5
        out["se_mean"] = float(np.sqrt(c_vec @ V @ c_vec))
        idx_cT = (pT - 1) if not full_cubic else (8 if WT.shape[1] == 12 else 6)
        out["se_cT"] = float(np.sqrt(V[idx_cT, idx_cT]))
    return out


# ---------------------------------------------------------------------------
# SECTION 1: Theorem 1 — Universal LRO Negativity, Nonlinear FDT, Boxcar ID
# ---------------------------------------------------------------------------
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: UNIVERSAL LRO NEGATIVITY, NONLINEAR FDT & 2D BOXCAR IDENTITY")
    print("=" * 78)

    # 1A. Deterministic pure circle (gamma_true = 0) -> exact FD identity
    om = 2.0 * np.pi / 3.7  # yr^-1
    dt = DT_MO
    t = np.arange(12000) * dt
    X_circ = np.vstack([np.cos(om * t), np.sin(om * t)])  # (2, N)
    S0 = (X_circ @ X_circ.T) / X_circ.shape[1]
    S1 = (X_circ[:, 1:] @ X_circ[:, :-1].T) / (X_circ.shape[1] - 1)
    Phi = S1 @ la.inv(S0)
    g_lro_circ = 0.5 * np.trace((Phi - np.eye(2)) / dt)
    S0_inv_sqrt = la.fractional_matrix_power(S0, -0.5).real
    dZ = S0_inv_sqrt @ np.diff(X_circ, axis=1)
    g_ident_circ = -0.25 * np.mean(np.sum(dZ**2, axis=0)) / dt
    g_exact_circ = (np.cos(om * dt) - 1.0) / dt
    print(f"[1A] Pure harmonic cycle (period 3.7 yr): g_LRO={g_lro_circ:+.6f}, "
          f"-E||dZ||^2/(4dt)={g_ident_circ:+.6f}, (cos(w dt)-1)/dt={g_exact_circ:+.6f}")
    assert abs(g_lro_circ - g_ident_circ) < 1e-4
    assert abs(g_lro_circ - g_exact_circ) < 1e-4
    assert g_lro_circ < -0.10

    # 1B. Nonlinear Ito FDT identity gamma_eff^LRO = -0.25 * tr(Sigma_0^-1 bar_Q) via 2D FP PDE
    print("[1B] Nonlinear Ito Fluctuation-Dissipation Identity (2D Fokker-Planck PDE):")
    fdt_cases = [
        ("WT25 Self-Sust (white eqv)",    (0.45, 0.26, 0.21, 15.0, 0.79, 1.35, 0.0, 0.0,
                                           2.63 * np.sqrt(2 * 3 / 360.0), 13.8 * np.sqrt(2 * 3 / 360.0)), 4.0, 40.0),
        ("Han Tbl2 SS-1 (v2, BJ=+0.05)",  (0.20, 0.10, 0.20, 0.20, 0.0, 0.02, 0.0, 0.0, 0.20, 0.20), 6.0, 6.0),
        ("SS_opt2 (Ra=0, B=0.9 Ito)",     (0.08, 0.06, 0.14, 0.15, 0.03, 0.075, 0.07, 0.9, 0.30, 0.28), 8.0, 8.0),
    ]
    for name, p, LT, Lh in fdt_cases:
        R, eps, F1, F2, bT, cT, bh, B, sT, sH = p
        fp = solve_fp_2d(*p, NT=141, Nh=141, LT=LT, Lh=Lh)
        TT, HH, w, fT, fh, gT = fp["TT"], fp["HH"], fp["w"], fp["fT"], fp["fh"], fp["gT"]
        Tc = TT - np.sum(w * TT)
        hc = HH - np.sum(w * HH)
        Sig0 = np.array([[np.sum(w * Tc * Tc), np.sum(w * Tc * hc)],
                         [np.sum(w * Tc * hc), np.sum(w * hc * hc)]])
        EfX = np.array([[np.sum(w * fT * Tc), np.sum(w * fT * hc)],
                        [np.sum(w * fh * Tc), np.sum(w * fh * hc)]])
        g_eff = 0.5 * np.trace(EfX @ la.inv(Sig0))
        Qbar = np.diag([np.sum(w * gT**2), sH**2])
        g_fdt = -0.25 * np.trace(la.inv(Sig0) @ Qbar)
        print(f"     {name:29s}: gamma_true={0.5*(R-eps):+.5f} | g_eff^LRO={g_eff:+.6f} "
              f"| -1/4 tr(Sig^-1 Qbar)={g_fdt:+.6f} | diff={g_eff - g_fdt:+.2e}")
        assert g_eff < 0.0
        assert abs(g_eff - g_fdt) < 1e-6

    # 1C. Exact 2D boxcar temporal-aggregation identity: bar_Sigma_2 bar_Sigma_1^-1 = exp(A dt)
    A_d = np.array([[-1.08, 0.19], [-16.7, -0.13]])
    Q_d = np.diag([3.11**2 * 2 * 3 / 360.0, 20.1**2 * 2 * 3 / 360.0])
    Sig0 = la.solve_continuous_lyapunov(A_d, -Q_d)
    x_gl, w_gl = np.polynomial.legendre.leggauss(32)
    u = 0.5 * dt * (x_gl + 1.0)
    wu = 0.5 * w_gl

    def bar_Sig(k):
        S = np.zeros((2, 2))
        for i in range(len(u)):
            for j in range(len(u)):
                tau = k * dt + u[i] - u[j]
                C = (la.expm(A_d * tau) @ Sig0) if tau >= 0 else (Sig0 @ la.expm(A_d.T * (-tau)))
                S += wu[i] * wu[j] * C
        return S

    bS0, bS1, bS2 = bar_Sig(0), bar_Sig(1), bar_Sig(2)
    Phi_true = la.expm(A_d * dt)
    Phi_b1 = bS1 @ la.inv(bS0)
    Phi_iv = bS2 @ la.inv(bS1)
    g_true = 0.5 * np.trace(A_d)
    g_fd_snap = 0.5 * np.trace((Phi_true - np.eye(2)) / dt)
    g_fd_box = 0.5 * np.trace((Phi_b1 - np.eye(2)) / dt)
    g_log_box = 0.5 * np.trace(la.logm(Phi_b1).real / dt)
    g_log_iv = 0.5 * np.trace(la.logm(Phi_iv).real / dt)
    err_iv = la.norm(Phi_iv - Phi_true)
    print(f"[1C] 2D Boxcar Aggregation (WT25 Damped, true g={g_true:+.6f} yr^-1):")
    print(f"     Snapshot FD={g_fd_snap:+.6f} (FD bias {g_fd_snap-g_true:+.6f}) | "
          f"Boxcar lag-1 logm={g_log_box:+.6f} (boxcar bias {g_log_box-g_true:+.6f}) | "
          f"Boxcar lag-1 FD={g_fd_box:+.6f}")
    print(f"     Boxcar lag-2 IV logm={g_log_iv:+.6f}, ||bar_S2 bar_S1^-1 - exp(A dt)||_F = {err_iv:.2e}")
    assert err_iv < 1e-13
    assert abs(g_log_iv - g_true) < 1e-13
    assert abs((g_log_box - g_true) - abs(g_true) / 3.0) < 0.005


# ---------------------------------------------------------------------------
# SECTION 2: Theorem 2 — 3*pi/4 Kurtosis Ceiling, 2D FP PDE, Seasonal & B-noise
# ---------------------------------------------------------------------------
def verify_section_2(noaa):
    print("\n" + "=" * 78)
    print("SECTION 2: 3*pi/4 SUPERCRITICAL KURTOSIS CEILING & BREAKING MECHANISMS")
    print("=" * 78)

    # 2A. Exact monotonicity & limits of Kurt_avg(Lam)
    k0 = float(kurt_analytic_hopf(0.0))
    assert abs(k0 - 3.0 * np.pi / 4.0) < 1e-12
    Lams = np.linspace(-8.0, 8.0, 1601)
    ks = kurt_analytic_hopf(Lams)
    assert np.all(np.diff(ks) < 0.0), "Kurt_avg(Lam) must be strictly decreasing!"
    assert abs(kurt_analytic_hopf(-20.0) - 3.0) < 0.015
    assert abs(kurt_analytic_hopf(+20.0) - 1.5) < 0.004
    print(f"[2A] Analytical Kurt_avg(Lam): Lam=-20->{kurt_analytic_hopf(-20.0):.4f}, "
          f"Lam=0->{k0:.6f} (3pi/4={3*np.pi/4:.6f}), Lam=+20->{kurt_analytic_hopf(20.0):.4f}; strictly decreasing OK")

    # 2B. 2D FP PDE grid convergence on exact Gaussian + verification of strict ceiling <= 3pi/4
    k_grid = []
    for Ngrid in [81, 121, 161]:
        fp = solve_fp_2d(0.10, 0.20, 0.20, 0.20, 0.0, 0.0, 0.0, 0.0, 0.20, 0.20,
                         NT=Ngrid, Nh=Ngrid, LT=7.0, Lh=7.0)
        k_grid.append(fp["kurt"])
    ratio_conv = (k_grid[0] - 3.0) / (k_grid[1] - 3.0)
    print(f"[2B] 2D FP Gaussian convergence (N=81,121,161): kurt={k_grid[0]:.6f}, {k_grid[1]:.6f}, {k_grid[2]:.6f} "
          f"(O(h^2) error ratio={ratio_conv:.3f}, exact 2.250)")
    assert abs(k_grid[2] - 3.0) < 0.0025
    assert abs(ratio_conv - 2.25) < 0.02

    # 2C. Critical Hopf convergence up to 3pi/4 as cT -> 0+
    print("[2C] 2D FP PDE at critical Hopf (Lam=0) vs cT -> 0+ and supercritical Han Table 2 SS-1/SS-2 (v2):")
    crit_ks = []
    for cT in [0.08, 0.02, 0.005, 0.001, 0.0002]:
        om = np.sqrt(0.20 * 0.20 - 0.15**2)
        Deff = (0.04 * 0.04 + 0.04 * 0.04) / (2.0 * om**2)
        r_star = (Deff / (0.375 * cT))**0.25
        fp = solve_fp_2d(0.15, 0.15, 0.20, 0.20, 0.0, cT, 0.0, 0.0, 0.20, 0.20,
                         NT=131, Nh=131, LT=5.2 * r_star, Lh=5.2 * r_star)
        crit_ks.append(fp["kurt"])
        enl = np.sqrt(cT * Deff) / om
        print(f"     Crit cT={cT:.4f} (sqrt(cT*Deff)/w={enl:.4f}): Kurt_FP2D={fp['kurt']:.5f} (< 3pi/4={3*np.pi/4:.5f})")
        assert fp["kurt"] < 3.0 * np.pi / 4.0
    assert np.all(np.diff(crit_ks) > 0.0) and crit_ks[-1] > 2.32

    for name, p, LT, Lh in [
        ("Han Tbl2 SS-1 (v2, +0.05)", (0.20, 0.10, 0.20, 0.20, 0.0, 0.02, 0.0, 0.0, 0.20, 0.20), 5.5, 5.5),
        ("Han Tbl2 SS-2/WT25 (bT=0)", (0.038, 0.022, 0.155, 0.138, 0.0, 0.088, 0.0, 0.0, 0.193, 0.144), 3.5, 3.5),
        ("Han Tbl2 SS-2/WT25 (bT>0)", (0.038, 0.022, 0.155, 0.138, 0.02, 0.088, 0.0, 0.0, 0.193, 0.144), 3.5, 3.5),
    ]:
        R, eps, F1, F2, bT, cT, bh, B, sT, sH = p
        om = np.sqrt(F1 * F2 - 0.25 * (R + eps)**2)
        Deff = (F1 * F2 * sT**2 + F1**2 * sH**2) / (2.0 * om**2)
        Lam = 0.5 * (R - eps) / np.sqrt(0.375 * cT * Deff)
        ka = float(kurt_analytic_hopf(Lam))
        fp = solve_fp_2d(*p, NT=131, Nh=131, LT=LT, Lh=Lh)
        print(f"     {name:26s}: Lam={Lam:+.3f}, Kurt_avg={ka:.4f}, Kurt_FP2D={fp['kurt']:.4f}, std={fp['std']:.3f}")
        assert fp["kurt"] < ka < 3.0 * np.pi / 4.0

    # 2D. Exact 2D FP PDE breaking of 3pi/4 by multiplicative WWB noise B alone (Ra=0!)
    print("[2D] 2D FP PDE breaking of 3pi/4 via multiplicative WWB noise B (Ra=0, BJ=+0.008/mo):")
    for B in [0.0, 0.4, 0.7, 1.0]:
        fp_i = solve_fp_2d(0.038, 0.022, 0.155, 0.138, 0.020, 0.020, 0.02, B, 0.193, 0.144,
                           strat=False, NT=131, Nh=131, LT=8.0, Lh=8.0)
        fp_s = solve_fp_2d(0.038, 0.022, 0.155, 0.138, 0.020, 0.020, 0.02, B, 0.193, 0.144,
                           strat=True, NT=131, Nh=131, LT=8.0, Lh=8.0)
        print(f"     B={B:.1f}: Ito (std={fp_i['std']:.3f}, sk={fp_i['skew']:+.3f}, kurt={fp_i['kurt']:.4f}) | "
              f"Strat (std={fp_s['std']:.3f}, sk={fp_s['skew']:+.3f}, kurt={fp_s['kurt']:.4f})")
        if B == 0.0:
            assert fp_i["kurt"] < 3.0 * np.pi / 4.0
        if B == 1.0:
            assert fp_i["kurt"] > 3.0 and fp_s["kurt"] > 2.8

    # 2E. Real HadISST seasonal scale-mixture kurtosis decomposition (1870-2020 & 1970-2024)
    print("[2E] Real HadISST seasonal scale-mixture kurtosis decomposition:")
    n_tot = len(noaa["hadisst_nino3"])
    yrs = np.repeat(np.arange(1870, 2025), 12)
    mos = np.tile(np.arange(1, 13), 155)
    assert len(yrs) == n_tot
    obs_50yr_n3 = {}
    for label, key in [("Nino3", "hadisst_nino3"), ("Nino3.4", "hadisst_nino34")]:
        vals = np.array(noaa[key], dtype=float)
        for pname, y1, y2 in [("1870-2020", 1870, 2020), ("1970-2024", 1970, 2024)]:
            mask = (yrs >= y1) & (yrs <= y2)
            x = vals[mask].copy()
            m = mos[mask]
            for k in range(1, 13):
                x[m == k] -= x[m == k].mean()
            s_m = np.array([x[m == k].std() for k in range(1, 13)])
            k_m = np.array([kurtosis(x[m == k], fisher=False) for k in range(1, 13)])
            S_seas = float(np.mean(s_m**4) / (np.mean(s_m**2)**2))
            xt = np.empty_like(x)
            for k in range(1, 13):
                xt[m == k] = x[m == k] / s_m[k - 1]
            k_all = float(kurtosis(x, fisher=False))
            k_std = float(kurtosis(xt, fisher=False))
            print(f"     HadISST {label:7s} {pname}: Kurt_all={k_all:.3f}, Kurt_var_deseas={k_std:.3f}, "
                  f"S_seas={S_seas:.3f}, k_Dec={k_m[11]:.2f}, k_May={k_m[4]:.2f}, s_max/s_min={s_m.max()/s_m.min():.2f}")
            if label == "Nino3.4" and pname == "1970-2024":
                assert S_seas > 1.24 and k_m[11] < 2.356 and k_m[4] < 2.356
        if label == "Nino3":
            stds, sks, kts, acs = [], [], [], []
            for y0 in range(1870, 1971, 5):
                mk = (yrs >= y0) & (yrs < y0 + 50)
                x = vals[mk].copy(); m = mos[mk]
                for k in range(1, 13):
                    x[m == k] -= x[m == k].mean()
                stds.append(x.std()); sks.append(skew(x)); kts.append(kurtosis(x, fisher=False))
                acs.append([np.corrcoef(x[:-l], x[l:])[0, 1] for l in [1, 3, 6, 12, 18, 24, 36]])
            obs_50yr_n3 = {
                "std_med": float(np.median(stds)), "sk_med": float(np.median(sks)), "kt_med": float(np.median(kts)),
                "std_ci": np.percentile(stds, [5, 95]), "sk_ci": np.percentile(sks, [5, 95]),
                "kt_ci": np.percentile(kts, [5, 95]), "ac_med": np.median(acs, axis=0),
            }
            ac_o = ",".join(f"{a:+.2f}" for a in obs_50yr_n3["ac_med"])
            print(f"     HadISST Nino3 50-yr windows (21 windows, 1870-2020): "
                  f"std_med={obs_50yr_n3['std_med']:.2f} 90%CI=[{obs_50yr_n3['std_ci'][0]:.2f},{obs_50yr_n3['std_ci'][1]:.2f}], "
                  f"sk_med={obs_50yr_n3['sk_med']:+.2f}, kt_med={obs_50yr_n3['kt_med']:.2f} "
                  f"90%CI=[{obs_50yr_n3['kt_ci'][0]:.2f},{obs_50yr_n3['kt_ci'][1]:.2f}]")
            print(f"       Obs median AC(1,3,6,12,18,24,36)=({ac_o})")

    # 2F. Explicit self-sustained counterexamples SS_T3_strict, SS_opt2 & SS_opt3: Floquet + LC + full Han26 benchmarks
    print("[2F] Exact Floquet exponents, noise-free limit cycles & full Han et al. (2026) benchmarks:")
    models = [
        ("Han26 Opt Damped (BJ=-0.050)", (0.03, 0.16, 0.13, 0.14, 0.16, 0.02, 0.001, 0.03, 0.4, 0.20, 0.20), -0.600),
        ("SS_T3_strict (Tbl3+6,+.12/yr)",(0.08, 0.16, 0.06, 0.15, 0.15, 0.05, 0.060, 0.05, 1.00, 0.25, 0.25), +0.120),
        ("SS_opt2 (BJ=+0.010, +0.12/yr)",(0.08, 0.17, 0.06, 0.14, 0.15, 0.03, 0.075, 0.07, 0.90, 0.30, 0.28), +0.120),
        ("SS_opt3 (BJ=+0.020, +0.24/yr)",(0.10, 0.17, 0.06, 0.14, 0.15, 0.035, 0.095, 0.07, 0.95, 0.32, 0.28), +0.240),
    ]
    omega_a = 2.0 * np.pi / 12.0
    for name, p, g_true_yr in models:
        R0, Ra, eps, F1, F2, bT, cT, bh, B, sigT, sigH = p

        def lin_rhs(t, y):
            R = R0 + Ra * np.sin(omega_a * t)
            return (np.array([[R, F1], [-F2, -eps]]) @ y.reshape(2, 2)).ravel()

        sol = solve_ivp(lin_rhs, [0.0, 12.0], np.eye(2).ravel(), rtol=1e-12, atol=1e-14)
        M = sol.y[:, -1].reshape(2, 2)
        fl_yr = np.log(np.abs(la.eigvals(M)))
        liouv = np.exp(12.0 * (R0 - eps))
        assert abs(la.det(M) - liouv) < 1e-7
        assert np.allclose(fl_yr, g_true_yr, atol=1e-4)

        def nl_rhs(t, y):
            T, h = y
            R = R0 + Ra * np.sin(omega_a * t)
            return [R * T + F1 * h + bT * T**2 - cT * T**3, -eps * h - F2 * T - bh * T**2]

        sol_nl = solve_ivp(nl_rhs, [0.0, 2400.0], [0.05, 0.0],
                           t_eval=np.linspace(1800.0, 2400.0, 3001), rtol=1e-10, atol=1e-12)
        T_lc_std = float(sol_nl.y[0].std())
        if g_true_yr > 0:
            assert T_lc_std > 0.35, f"Expected self-sustained limit cycle for {name}"
        else:
            assert T_lc_std < 1e-6

        rng = np.random.default_rng(7)
        n_ens = 200; dt = 0.025; spm = 40; skip_mo = 40 * 12; tot_mo = (51 + 40) * 12
        sqdt = np.sqrt(dt)
        T = np.zeros(n_ens); h = np.zeros(n_ens)
        Tout = np.empty((n_ens, 51 * 12))
        for mo in range(tot_mo):
            for s in range(spm):
                t = mo + s * dt
                R = R0 + Ra * np.sin(omega_a * t)
                pos = T > 0.0
                g = sigT * (1.0 + B * np.where(pos, T, 0.0))
                T = np.clip(T + (R * T + F1 * h + bT * T**2 - cT * T**3) * dt
                            + g * rng.standard_normal(n_ens) * sqdt, -30, 30)
                h = np.clip(h + (-eps * h - F2 * T - bh * T**2) * dt
                            + sigH * rng.standard_normal(n_ens) * sqdt, -30, 30)
            if mo >= skip_mo:
                Tout[:, mo - skip_mo] = T
        Tk = Tout * 0.88
        s_raw = Tk[:, :600].reshape(n_ens, 50, 12).std(axis=(0, 1))
        start_m = (int(np.argmax(s_raw)) + 1) % 12
        T3 = Tk[:, start_m:start_m + 600].reshape(n_ens, 50, 12).copy()
        T3 -= T3.mean(axis=1, keepdims=True)
        Tf = T3.reshape(n_ens, 600)
        s_m = T3.std(axis=(0, 1))
        std_med = float(np.median(Tf.std(axis=1)))
        sk_med = float(np.median(skew(Tf, axis=1)))
        kt_med = float(np.median(kurtosis(Tf, axis=1, fisher=False)))
        kt_des = float(np.median(kurtosis((T3 / s_m[None, None, :]).reshape(n_ens, 600), axis=1, fisher=False)))
        assert kt_des < kt_med, f"Seasonal deseasonalization must reduce kurtosis for {name}"
        acs = np.array([np.mean([np.corrcoef(Tf[i, :-l], Tf[i, l:])[0, 1] for i in range(n_ens)])
                        for l in [1, 3, 6, 12, 18, 24, 36]])
        ac_rmse = float(np.sqrt(np.mean((acs - obs_50yr_n3["ac_med"])**2)))
        T_dec = T3[:, :, 11]
        q80, q20 = np.percentile(T_dec, [80, 20])
        en_m = T_dec[:, :-2] > q80; ln_m = T_dec[:, :-2] < q20
        tr = (float(np.mean(T_dec[:, 1:-1][en_m] < -0.5)),
              float(np.mean(T_dec[:, 2:][en_m] < -0.5)),
              float(np.mean(T_dec[:, 1:-1][ln_m] < -0.5)),
              float(np.mean(T_dec[:, 2:][ln_m] < -0.5)))
        thr = 0.25 * Tf.std()
        dur_en, dur_ln = [], []
        for i in range(n_ens):
            for y in range(47):
                m0 = y * 12 + 11
                if T_dec[i, y] > q80:
                    b0 = np.where(Tf[i, m0:m0 + 36] < thr)[0]
                    dur_en.append(b0[0] if len(b0) else 36)
                elif T_dec[i, y] < q20:
                    a0 = np.where(Tf[i, m0:m0 + 36] > -thr)[0]
                    dur_ln.append(a0[0] if len(a0) else 36)
        ac_s = ",".join(f"{a:+.2f}" for a in acs)
        print(f"     {name:30s}: Fl={fl_yr[0]:+.4f}/yr, LC_std={T_lc_std:.3f} | "
              f"std={std_med:.2f} sk={sk_med:+.2f} kt={kt_med:.2f} (deseas={kt_des:.2f}) srat={s_m.max()/s_m.min():.2f}")
        print(f"       AC=({ac_s}) rmse={ac_rmse:.3f} | dur=({np.mean(dur_en):.1f}/{np.mean(dur_ln):.1f}mo) | "
              f"Tr={100*tr[0]:.0f}%/{100*tr[1]:.0f}%/{100*tr[2]:.0f}%/{100*tr[3]:.0f}%")
        if "SS_opt2" in name:
            assert 0.70 <= std_med <= 0.90
            assert 0.20 <= sk_med <= 0.90
            assert 2.80 <= kt_med <= 4.50
            assert ac_rmse < 0.04
        if "SS_T3_strict" in name:
            assert 0.70 <= std_med <= 0.90
            assert 0.65 <= sk_med <= 0.90
            assert 3.00 <= kt_med <= 4.50
            assert ac_rmse < 0.07

    # 2G. Han et al. (2026, arXiv:2506.11206v2) Sec. 4 'Self-sustained 3' (B=1.0, bT=0.05) reproduction,
    #     common-random-number ablation of SS_opt2/SS_opt3 vs Table 3/6 ranges, and b_h x c_T skewness reversal
    print("[2G] Han et al. (2026, v2) Sec. 4 Self-sustained 3 (B=1.0, bT=0.05) & SS_opt2/SS_opt3 ablation:")

    # 2G-1: Reproduce Table 3 (Self-sustained 3, R > eps, cT >= 0.02) baseline vs Sec. 4 extra (B=1.0, bT=0.05)
    re_pairs = [(r / 100.0, e / 100.0) for r in range(0, 32, 2) for e in range(0, 32, 2) if r > e]
    cT_vals = [c / 100.0 for c in range(2, 22, 2)]
    F_vals = [0.15, 0.20, 0.25]
    s_vals = [0.15, 0.20, 0.25]
    rng_g = np.random.default_rng(20260)
    n_samp = 2000
    re_idx = rng_g.integers(0, len(re_pairs), size=n_samp)
    R_s = np.array([re_pairs[i][0] for i in re_idx])
    e_s = np.array([re_pairs[i][1] for i in re_idx])
    F1_s = rng_g.choice(F_vals, size=n_samp)
    F2_s = rng_g.choice(F_vals, size=n_samp)
    cT_s = rng_g.choice(cT_vals, size=n_samp)
    sT_s = rng_g.choice(s_vals, size=n_samp)
    sH_s = rng_g.choice(s_vals, size=n_samp)
    BJ_s = 0.5 * (R_s - e_s)
    disc_s = F1_s * F2_s - 0.25 * (R_s + e_s)**2
    osc_s = disc_s > 0.0
    wyrtki_s = np.sqrt(np.maximum(0.0, disc_s))
    print(f"  [2G-1] Han Table 3 grid sample (n={n_samp} of 97,200 combos with R>eps, cT>=0.02): "
          f"mean BJ={BJ_s.mean():.4f}/mo ({12*BJ_s.mean():.2f}/yr), frac(BJ<=0.02)={np.mean(BJ_s<=0.0201):.3f}, "
          f"oscillatory={osc_s.sum()}/{n_samp} ({100*osc_s.mean():.1f}%)")
    dt_g = 0.025; spm_g = 40; sqdt_g = np.sqrt(dt_g); skip_g = 100 * 12; keep_g = 50 * 12
    sec4_stats = {}
    for tag, bT_v, B_v in [("Tbl3 base (B=0, bT=0)", 0.0, 0.0),
                           ("Sec4 extra (B=1, bT=.05)", 0.05, 1.0)]:
        rng_s = np.random.default_rng(777)
        T = np.zeros(n_samp); h = np.zeros(n_samp)
        Tout = np.empty((n_samp, keep_g))
        for mo in range(skip_g + keep_g):
            for _ in range(spm_g):
                g = sT_s * (1.0 + B_v * np.where(T > 0.0, T, 0.0))
                T = np.clip(T + (R_s * T + F1_s * h + bT_v * T**2 - cT_s * T**3) * dt_g
                            + g * rng_s.standard_normal(n_samp) * sqdt_g, -50.0, 50.0)
                h = np.clip(h + (-e_s * h - F2_s * T) * dt_g
                            + sH_s * rng_s.standard_normal(n_samp) * sqdt_g, -50.0, 50.0)
            if mo >= skip_g:
                Tout[:, mo - skip_g] = T
        Tk = Tout * 0.88
        Tk -= Tk.mean(axis=1, keepdims=True)
        stds = Tk.std(axis=1); sks = skew(Tk, axis=1); kts = kurtosis(Tk, axis=1, fisher=False)
        ok = np.isfinite(sks) & np.isfinite(kts) & (stds < 20.0)
        real_osc = ok & osc_s & (wyrtki_s >= 0.10) & (wyrtki_s <= 0.20) & (stds >= 0.7) & (stds <= 0.9)
        m_osc = ok & osc_s
        m_w1 = m_osc & (BJ_s <= 0.0101)
        m_hi = m_osc & (BJ_s > 0.0501)
        sec4_stats[tag] = (float(sks[m_osc].mean()), float(np.median(sks[m_osc])),
                           float(kts[m_osc].mean()), float(np.median(kts[m_osc])),
                           float(np.mean(sks[real_osc] >= 0.90)))
        print(f"     {tag:24s} | osc (n={m_osc.sum()}): sk={sks[m_osc].mean():+.3f} (med {np.median(sks[m_osc]):+.3f}, q90 {np.percentile(sks[m_osc],90):+.3f}), "
              f"kt={kts[m_osc].mean():.2f} (med {np.median(kts[m_osc]):.2f}, P>=2.8={np.mean(kts[m_osc]>=2.8):.3f})")
        print(f"       real-osc+amp (n={real_osc.sum():3d}): sk={sks[real_osc].mean():+.3f} (med {np.median(sks[real_osc]):+.3f}, P>=0.9={np.mean(sks[real_osc]>=0.9):.3f}), "
              f"kt={kts[real_osc].mean():.2f} | BJ=0.01: sk={sks[m_w1].mean():+.3f}, kt={kts[m_w1].mean():.2f} | "
              f"BJ>0.05: sk={sks[m_hi].mean():+.3f}, kt={kts[m_hi].mean():.2f}")
    assert abs(sec4_stats["Tbl3 base (B=0, bT=0)"][0]) < 0.05 and sec4_stats["Tbl3 base (B=0, bT=0)"][2] < 2.0
    assert 0.30 < sec4_stats["Sec4 extra (B=1, bT=.05)"][0] < 0.45 and sec4_stats["Sec4 extra (B=1, bT=.05)"][4] < 0.02

    # Exact 2D FP PDE at favorable weakly supercritical corner on Table 3 grid (B=1.0, bT=0.05, Ra=0, bh=0)
    fp_t3 = solve_fp_2d(0.08, 0.06, 0.15, 0.15, 0.05, 0.06, 0.0, 1.0, 0.25, 0.15, NT=131, Nh=131, LT=10.0, Lh=10.0)
    print(f"     Weak-BJ corner on Tbl3 grid (R=.08,e=.06,F=.15,c=.06,s=.25/.15,B=1,bT=.05,Ra=0,bh=0) 2D FP: "
          f"std={fp_t3['std']*0.88:.2f}K, sk={fp_t3['skew']:+.3f}, kt={fp_t3['kurt']:.3f}")
    assert 0.70 < fp_t3["std"] * 0.88 < 0.90 and fp_t3["skew"] > 0.70 and fp_t3["kurt"] > 3.20

    # 2G-2: Common-random-number leave-one-out ablation of SS_opt2 and SS_opt3 vs Han Table 3 / Table 6
    print("  [2G-2] Common-random-number ablation of SS_opt2 & SS_opt3 (200 x 50 yr, shared Wiener paths):")
    ss2_p = (0.08, 0.17, 0.06, 0.14, 0.15, 0.030, 0.075, 0.07, 0.90, 0.30, 0.28)
    ss3_p = (0.10, 0.17, 0.06, 0.14, 0.15, 0.035, 0.095, 0.07, 0.95, 0.32, 0.28)
    pnames = ["R0", "Ra", "eps", "F1", "F2", "bT", "cT", "bh", "B", "sT", "sH"]

    def mod_p(base, **kw):
        lst = list(base)
        for k, v in kw.items():
            lst[pnames.index(k)] = v
        return tuple(lst)

    ab_specs = [
        ("SS_opt2 FULL",                       ss2_p),
        ("  SS2 - B=0 (no mult noise)",        mod_p(ss2_p, B=0.0)),
        ("  SS2 - bh=0 (no quad h disch)",     mod_p(ss2_p, bh=0.0)),
        ("  SS2 - bh=0.05 (Tbl6 max)",         mod_p(ss2_p, bh=0.05)),
        ("  SS2 - bT=0 (no quad T)",           mod_p(ss2_p, bT=0.0)),
        ("  SS2 - sT=sH=0.25 (Tbl3 max)",      mod_p(ss2_p, sT=0.25, sH=0.25)),
        ("  SS2 - Ra=0 (no seasonality)",      mod_p(ss2_p, Ra=0.0)),
        ("  SS2 - F1=0.15 (Tbl3 min)",         mod_p(ss2_p, F1=0.15)),
        ("  SS2 clamp Tbl3 (Ra=0,bh=0,F1,s)",  mod_p(ss2_p, Ra=0.0, bh=0.0, F1=0.15, sT=0.25, sH=0.25)),
        ("  SS2 clamp Tbl3+Sec4 (B=1,bT=.05)", mod_p(ss2_p, Ra=0.0, bh=0.0, F1=0.15, sT=0.25, sH=0.25, B=1.0, bT=0.05)),
        ("SS_opt3 FULL",                       ss3_p),
        ("  SS3 - B=0 (no mult noise)",        mod_p(ss3_p, B=0.0)),
        ("  SS3 - bh=0 (no quad h disch)",     mod_p(ss3_p, bh=0.0)),
        ("  SS3 - bh=0.05 (Tbl6 max)",         mod_p(ss3_p, bh=0.05)),
        ("  SS3 - bT=0 (no quad T)",           mod_p(ss3_p, bT=0.0)),
        ("  SS3 - sT=sH=0.25 (Tbl3 max)",      mod_p(ss3_p, sT=0.25, sH=0.25)),
        ("  SS3 - Ra=0 (no seasonality)",      mod_p(ss3_p, Ra=0.0)),
        ("  SS3 - F1=0.15 (Tbl3 min)",         mod_p(ss3_p, F1=0.15)),
        ("  SS3 clamp Tbl3 (Ra=0,bh=0,F1,s)",  mod_p(ss3_p, Ra=0.0, bh=0.0, F1=0.15, sT=0.25, sH=0.25)),
        ("  SS3 clamp Tbl3+Sec4 (B=1,bT=.05)", mod_p(ss3_p, Ra=0.0, bh=0.0, F1=0.15, sT=0.25, sH=0.25, B=1.0, bT=0.05)),
    ]
    n_ab = len(ab_specs); n_ea = 200; dt_a = 0.025; spm_a = 40; sqdt_a = np.sqrt(dt_a)
    skip_a = 40 * 12; tot_a = (51 + 40) * 12
    P_ab = np.array([p for _, p in ab_specs])
    R0_a, Ra_a, eps_a, F1_a, F2_a, bT_a, cT_a, bh_a, B_a, sT_a, sH_a = [P_ab[:, k:k + 1] for k in range(11)]
    rng_a = np.random.default_rng(7)
    T_a = np.zeros((n_ab, n_ea)); h_a = np.zeros((n_ab, n_ea))
    Tout_a = np.empty((n_ab, n_ea, 51 * 12))
    for mo in range(tot_a):
        for s in range(spm_a):
            t = mo + s * dt_a
            zT = rng_a.standard_normal(n_ea) * sqdt_a
            zH = rng_a.standard_normal(n_ea) * sqdt_a
            R = R0_a + Ra_a * np.sin(omega_a * t)
            g = sT_a * (1.0 + B_a * np.where(T_a > 0.0, T_a, 0.0))
            T_a = np.clip(T_a + (R * T_a + F1_a * h_a + bT_a * T_a**2 - cT_a * T_a**3) * dt_a + g * zT[None, :], -30.0, 30.0)
            h_a = np.clip(h_a + (-eps_a * h_a - F2_a * T_a - bh_a * T_a**2) * dt_a + sH_a * zH[None, :], -30.0, 30.0)
        if mo >= skip_a:
            Tout_a[:, :, mo - skip_a] = T_a
    ab_res = {}
    for j, (lbl, p) in enumerate(ab_specs):
        Tk = Tout_a[j] * 0.88
        s_raw = Tk[:, :600].reshape(n_ea, 50, 12).std(axis=(0, 1))
        st_m = (int(np.argmax(s_raw)) + 1) % 12 if p[1] > 0 else 0
        T3 = Tk[:, st_m:st_m + 600].reshape(n_ea, 50, 12).copy()
        T3 -= T3.mean(axis=1, keepdims=True)
        Tf = T3.reshape(n_ea, 600); s_m = T3.std(axis=(0, 1))
        st_med = float(np.median(Tf.std(axis=1)))
        sk_med = float(np.median(skew(Tf, axis=1)))
        kt_med = float(np.median(kurtosis(Tf, axis=1, fisher=False)))
        kt_des = float(np.median(kurtosis((T3 / s_m[None, None, :]).reshape(n_ea, 600), axis=1, fisher=False)))
        ab_res[lbl] = (st_med, sk_med, kt_med, kt_des)
        ref_key = "SS_opt2 FULL" if (j < 10) else "SS_opt3 FULL"
        dsk = sk_med - ab_res[ref_key][1]
        dkt = kt_med - ab_res[ref_key][2]
        print(f"     {lbl:36s}: std={st_med:.2f}K | sk={sk_med:+.2f} (dsk={dsk:+.2f}) | "
              f"kt={kt_med:.2f} (dkt={dkt:+.2f}, des={kt_des:.2f}) | srat={s_m.max()/s_m.min():.2f}")
    # Verify ranking: B > bh > bT > (sT,sH) / Ra >> F1 (negligible)
    assert ab_res["SS_opt2 FULL"][1] - ab_res["  SS2 - B=0 (no mult noise)"][1] > 0.25
    assert ab_res["SS_opt2 FULL"][1] - ab_res["  SS2 - bh=0 (no quad h disch)"][1] > 0.14
    assert abs(ab_res["SS_opt2 FULL"][1] - ab_res["  SS2 - F1=0.15 (Tbl3 min)"][1]) < 0.03
    assert ab_res["SS_opt3 FULL"][1] - ab_res["  SS3 - B=0 (no mult noise)"][1] > 0.28
    assert ab_res["SS_opt3 FULL"][1] - ab_res["  SS3 - bh=0 (no quad h disch)"][1] > 0.15
    assert abs(ab_res["SS_opt3 FULL"][1] - ab_res["  SS3 - F1=0.15 (Tbl3 min)"][1]) < 0.03

    # 2G-3: Exact 2D FP PDE verification of b_h x c_T mean-rectification skewness sign reversal
    print("  [2G-3] Exact 2D FP PDE verification of b_h x c_T skewness sign reversal (Ra=0):")
    fp_h0 = solve_fp_2d(0.10, 0.20, 0.20, 0.20, 0.00, 0.001, 0.015, 0.0, 0.20, 0.20, NT=131, Nh=131, LT=9.0, Lh=9.0)
    print(f"     Han Sec6 Damped (cT=.001, bh=.015): mu_T={fp_h0['mu']:+.3f}, induced -3cT*muT={-3*0.001*fp_h0['mu']:+.4f} -> sk={fp_h0['skew']:+.3f} (<0!)")
    assert fp_h0["skew"] < -0.15
    for name_b, base_b in [
        ("SS_opt2 (Ra=0, cT=.075, B=.90)", (0.08, 0.06, 0.14, 0.15, 0.030, 0.075, 0.90, 0.30, 0.28)),
        ("SS_opt3 (Ra=0, cT=.095, B=.95)", (0.10, 0.06, 0.14, 0.15, 0.035, 0.095, 0.95, 0.32, 0.28)),
    ]:
        R, eps, F1, F2, bT, cT, B, sT, sH = base_b
        sk_seq = []
        for bh in [0.00, 0.05, 0.07]:
            fp_b = solve_fp_2d(R, eps, F1, F2, bT, cT, bh, B, sT, sH, NT=131, Nh=131, LT=9.0, Lh=9.0)
            bT_eff = bT - 3.0 * cT * fp_b["mu"]
            sk_seq.append(fp_b["skew"])
            print(f"     {name_b} bh={bh:.2f}: mu_T={fp_b['mu']:+.3f}, bT_eff={bT_eff:+.4f} (induced {-3*cT*fp_b['mu']:+.4f}) -> sk={fp_b['skew']:+.3f}, kt={fp_b['kurt']:.3f}")
        assert sk_seq[2] > sk_seq[1] > sk_seq[0] and (sk_seq[2] - sk_seq[0]) > 0.10


# ---------------------------------------------------------------------------
# SECTION 3: Coordinate-Invariant Seasonal Trapz-IV Validation
# ---------------------------------------------------------------------------
def verify_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: COORDINATE-INVARIANT TRAPZ-IV VALIDATION ON WT25 & HAN26 MODELS")
    print("=" * 78)

    # 3A. Exact algebraic verification of coordinate invariance of gamma_FP under arbitrary shift mu_T
    R_t, eps_t, F1_t, F2_t, b_t, c_t, bh_t = 0.96, 0.72, 1.68, 1.80, 0.36, -0.90, 0.84
    muT, muh = -0.381, -1.15
    c0_s = R_t * muT + F1_t * muh + b_t * muT**2 + c_t * muT**3
    R_s = R_t + 2 * b_t * muT + 3 * c_t * muT**2
    b_s = b_t + 3 * c_t * muT
    d0_s = -eps_t * muh - F2_t * muT - bh_t * muT**2
    a_hT_s = -F2_t - 2 * bh_t * muT
    poly = [c_t, b_s - F1_t * (-bh_t) / (-eps_t), R_s - F1_t * a_hT_s / (-eps_t), c0_s - F1_t * d0_s / (-eps_t)]
    rr = np.roots(poly)
    rr = rr[np.abs(rr.imag) < 1e-8].real
    Tstar_rec = rr[np.argmin(np.abs(rr - (-muT)))]
    R_fp_rec = R_s + 2 * b_s * Tstar_rec + 3 * c_t * Tstar_rec**2
    print(f"[3A] Exact mean-shift invariance: true R={R_t:.6f}, shifted R_mean={R_s:+.6f}, "
          f"recovered T*={Tstar_rec:+.6f} (-muT={-muT:+.6f}), R_FP={R_fp_rec:.6f}")
    assert abs(Tstar_rec + muT) < 1e-12
    assert abs(R_fp_rec - R_t) < 1e-12

    # 3B. Weeks & Tziperman (2025) Table 1 benchmarks (100 yr monthly, 3-day red noise) + wrong nonlinearities
    def sim_wt(R, eps, F1, F2, bT, cT, cH, sT, sH, n_ens=80, years=100, skip_yr=40,
               tau_days=3.0, seed=1, tanh_sat=False):
        rng = np.random.default_rng(seed)
        dt_d = 1.0 / 360.0
        rho = np.exp(-dt_d / (tau_days / 360.0)) if tau_days > 0 else 0.0
        inn = np.sqrt(1.0 - rho**2)
        T = np.zeros(n_ens); h = np.zeros(n_ens)
        zT = rng.standard_normal(n_ens) * sT; zH = rng.standard_normal(n_ens) * sH
        Tm = np.empty((n_ens, years * 12)); hm = np.empty((n_ens, years * 12))
        for mo in range((years + skip_yr) * 12):
            accT = np.zeros(n_ens); accH = np.zeros(n_ens)
            for _ in range(30):
                zT = rho * zT + inn * sT * rng.standard_normal(n_ens) if tau_days > 0 else sT * rng.standard_normal(n_ens)
                zH = rho * zH + inn * sH * rng.standard_normal(n_ens) if tau_days > 0 else sH * rng.standard_normal(n_ens)
                if tanh_sat:
                    r_damp = 1.5; h0 = 10.0; alpha_th = F1 * h0; d_coup = (R + r_damp) / F1
                    dT = (-r_damp * T + alpha_th * np.tanh((h + d_coup * T) / h0) + zT) * dt_d
                else:
                    dT = (R * T + F1 * h + bT * T**2 + cT * T**3 + zT) * dt_d
                dh = (-eps * h - F2 * T + cH * h**3 + zH) * dt_d
                T = np.clip(T + dT, -20, 20); h = np.clip(h + dh, -200, 200)
                accT += T; accH += h
            if mo >= skip_yr * 12:
                Tm[:, mo - skip_yr * 12] = accT / 30.0
                hm[:, mo - skip_yr * 12] = accH / 30.0
        return Tm, hm

    print("[3B] Weeks & Tziperman (2025) Table 1 + wrong-nonlinearity stress tests (100 yr monthly, 3d red noise):")
    wt_tests = [
        ("WT25 Damped (true=-0.605)",     (-1.08, 0.13, 0.19, 16.7, 0.28, -0.028, 0.0, 3.11, 20.1), False, False, 1),
        ("WT25 Self-Sust (true=+0.095)",  ( 0.45, 0.26, 0.21, 15.0, 0.79, -1.35,  0.0, 2.63, 13.8), False, False, 2),
        ("Wrong NL: cH*h^3 (true=+0.095)",( 0.45, 0.26, 0.21, 15.0, 0.0,   0.0, -0.008,2.63, 13.8), False, True,  11),
        ("Wrong NL: ZC tanh (true=+0.095)",(0.45, 0.26, 0.21, 15.0, 0.0,   0.0,  0.0,  2.63, 13.8), True,  True,  12),
    ]
    for label, p, use_tanh, use_fc, seed in wt_tests:
        Tm, hm = sim_wt(*p, n_ens=80, years=100, skip_yr=40, tau_days=3.0, seed=seed, tanh_sat=use_tanh)
        g_lro, g_nro, g_iv = [], [], []
        for i in range(Tm.shape[0]):
            T = Tm[i] - Tm[i].mean(); h = hm[i] - hm[i].mean()
            X = np.column_stack([T[:-1], h[:-1]])
            aT = la.lstsq(X, np.diff(T) / DT_MO)[0]
            aH = la.lstsq(X, np.diff(h) / DT_MO)[0]
            g_lro.append(0.5 * (aT[0] + aH[1]))
            Xn = np.column_stack([np.ones(len(T) - 1), T[:-1], h[:-1], T[:-1]**2, T[:-1]**3])
            anT = la.lstsq(Xn, np.diff(T) / DT_MO)[0]
            g_nro.append(0.5 * (anT[1] + aH[1]))
            mats = build_trapz_iv_mats(T, h, lag=2, seasonal=False, full_cubic=use_fc, include_bh=False)
            res = solve_trapz_iv_fp(*mats[:6], full_cubic=use_fc, include_bh=False)
            g_iv.append(res["g_fp"])
        g_lro, g_nro, g_iv = map(np.array, (g_lro, g_nro, g_iv))
        tag = "FullCubic-IV" if use_fc else "TrapzIV_FP"
        print(f"     {label:32s}: LRO_FD={g_lro.mean():+.3f} | NRO_FD={g_nro.mean():+.3f} | "
              f"{tag}={g_iv.mean():+.3f} +/- {g_iv.std():.3f} | P(>0)={np.mean(g_iv > 0):.2f}")
        if "Damped" in label:
            assert -0.66 < g_iv.mean() < -0.54 and np.mean(g_iv > 0) == 0.0
        elif "WT25 Self-Sust" in label:
            assert g_nro.mean() < 0.0 and 0.06 < g_iv.mean() < 0.14 and np.mean(g_iv > 0) >= 0.78
        elif "cH*h^3" in label:
            assert g_nro.mean() < -0.10 and g_iv.mean() > 0.08 and np.mean(g_iv > 0) >= 0.85
        elif "tanh" in label:
            assert g_nro.mean() < -0.10 and g_iv.mean() > 0.03 and np.mean(g_iv > 0) >= 0.60

    # 3C. WT25 Fig. 4 sweep across gamma_true in [-0.80, +0.80] yr^-1 (vectorized across all 7 gamma values)
    print("[3C] Sweep gamma_true in [-0.80, +0.80] yr^-1 (100 yr monthly, 3d red noise, 100 ens/pt):")
    rng = np.random.default_rng(2026)
    g_grid = np.array([-0.80, -0.40, 0.00, +0.10, +0.20, +0.40, +0.80])
    n_g = len(g_grid); n_ens = 100; M_tot = n_g * n_ens
    eps_v = np.full(M_tot, 0.25)
    R_v = eps_v + 2.0 * np.repeat(g_grid, n_ens)
    F1_v = np.full(M_tot, 0.20); F2_v = np.full(M_tot, 15.5); b_v = np.full(M_tot, 0.50)
    c_v = np.where(np.repeat(g_grid, n_ens) >= -0.2, -1.20, -0.30)
    dt_d = 1.0 / 360.0; rho3 = np.exp(-dt_d / (3.0 / 360.0)); inn3 = np.sqrt(1.0 - rho3**2)
    T = np.zeros(M_tot); h = np.zeros(M_tot)
    zT = rng.standard_normal(M_tot) * 2.80; zH = rng.standard_normal(M_tot) * 15.0
    Tm_all = np.empty((M_tot, 1200)); hm_all = np.empty((M_tot, 1200))
    for mo in range(1680):
        accT = np.zeros(M_tot); accH = np.zeros(M_tot)
        for _ in range(30):
            zT = rho3 * zT + inn3 * 2.80 * rng.standard_normal(M_tot)
            zH = rho3 * zH + inn3 * 15.0 * rng.standard_normal(M_tot)
            T = np.clip(T + (R_v * T + F1_v * h + b_v * T**2 + c_v * T**3 + zT) * dt_d, -20, 20)
            h = np.clip(h + (-eps_v * h - F2_v * T + zH) * dt_d, -200, 200)
            accT += T; accH += h
        if mo >= 480:
            Tm_all[:, mo - 480] = accT / 30.0; hm_all[:, mo - 480] = accH / 30.0
    for j, g_true in enumerate(g_grid):
        Tm = Tm_all[j * n_ens:(j + 1) * n_ens]; hm = hm_all[j * n_ens:(j + 1) * n_ens]
        gl, gn, gi = [], [], []
        for i in range(n_ens):
            Ti = Tm[i] - Tm[i].mean(); hi = hm[i] - hm[i].mean()
            X = np.column_stack([Ti[:-1], hi[:-1]])
            aT = la.lstsq(X, np.diff(Ti) / DT_MO)[0]; aH = la.lstsq(X, np.diff(hi) / DT_MO)[0]
            gl.append(0.5 * (aT[0] + aH[1]))
            Xn = np.column_stack([np.ones(len(Ti) - 1), Ti[:-1], hi[:-1], Ti[:-1]**2, Ti[:-1]**3])
            anT = la.lstsq(Xn, np.diff(Ti) / DT_MO)[0]
            gn.append(0.5 * (anT[1] + aH[1]))
            mats = build_trapz_iv_mats(Ti, hi, lag=2, seasonal=False, full_cubic=False, include_bh=False)
            gi.append(solve_trapz_iv_fp(*mats[:6], full_cubic=False, include_bh=False)["g_fp"])
        print(f"     g_true={g_true:+.2f}: LRO_FD={np.mean(gl):+.3f} | NRO_FD={np.mean(gn):+.3f} | "
              f"TrapzIV_FP={np.median(gi):+.3f} (mean {np.mean(gi):+.3f} +/- {np.std(gi):.3f})")
        assert np.mean(gl) < 0.0
        assert abs(np.median(gi) - g_true) < 0.07

    # 3D. Seasonal multiplicative-noise validation (Han26 Damped vs SS_opt2, 250 x 100 yr = 25,000 yr)
    print("[3D] Seasonal multiplicative-noise validation (250 x 100 yr pooled + per-century, demeaned anomalies):")
    for label, p, g_true in [
        ("Han26 Opt Damped (true=-0.600)", (0.03, 0.16, 0.13, 0.14, 0.16, 0.02, 0.001, 0.03, 0.4, 0.20, 0.20), -0.600),
        ("SS_opt2 Matched  (true=+0.120)", (0.08, 0.17, 0.06, 0.14, 0.15, 0.03, 0.075, 0.07, 0.9, 0.30, 0.28), +0.120),
    ]:
        R0, Ra, eps, F1, F2, bT, cT, bh, B, sT, sH = p
        rng = np.random.default_rng(77)
        n_ens = 250; dt = 0.025; spm = 40; omega_a = 2.0 * np.pi / 12.0; sqdt = np.sqrt(dt)
        T = np.zeros(n_ens); h = np.zeros(n_ens)
        Tm = np.empty((n_ens, 1200)); hm = np.empty((n_ens, 1200))
        Ts = np.empty((n_ens, 1200)); hs = np.empty((n_ens, 1200))
        vi_acc = 0.0; vi_cnt = 0
        for mo in range(1680):
            accT = np.zeros(n_ens); accH = np.zeros(n_ens); accT2 = np.zeros(n_ens)
            for s in range(spm):
                t = mo + s * dt
                R = R0 + Ra * np.sin(omega_a * t)
                g = sT * (1.0 + B * np.where(T > 0.0, T, 0.0))
                T = np.clip(T + (R * T + F1 * h + bT * T**2 - cT * T**3) * dt + g * rng.standard_normal(n_ens) * sqdt, -30, 30)
                h = np.clip(h + (-eps * h - F2 * T - bh * T**2) * dt + sH * rng.standard_normal(n_ens) * sqdt, -30, 30)
                accT += T; accH += h; accT2 += T**2
            if mo >= 480:
                Tm[:, mo - 480] = accT / spm; hm[:, mo - 480] = accH / spm
                Ts[:, mo - 480] = T; hs[:, mo - 480] = h
                if mo >= 1560:
                    vi_acc += float(np.mean(accT2 / spm - (accT / spm)**2))
                    vi_cnt += 1
        vi_mean = vi_acc / vi_cnt
        muT_true = float(Tm.mean()); muh_true = float(hm.mean())
        gms, gfps, glros = [], [], []
        ZTW_m = np.zeros((7, 7)); ZTd_m = np.zeros(7); ZhW_m = np.zeros((4, 4)); Zhd_m = np.zeros(4)
        ZTW_s = np.zeros((7, 7)); ZTd_s = np.zeros(7); ZhW_s = np.zeros((4, 4)); Zhd_s = np.zeros(4)
        for i in range(n_ens):
            Ti = Tm[i] - Tm[i].mean(); hi = hm[i] - hm[i].mean()
            X = np.column_stack([Ti[:-1], hi[:-1]])
            aT = la.lstsq(X, np.diff(Ti) / DT_MO)[0]; aH = la.lstsq(X, np.diff(hi) / DT_MO)[0]
            glros.append(0.5 * (aT[0] + aH[1]))
            mats = build_trapz_iv_mats(Ti, hi, lag=2, seasonal=True, full_cubic=False, include_bh=True)
            res = solve_trapz_iv_fp(*mats[:6], full_cubic=False, include_bh=True)
            gms.append(res["g_mean"]); gfps.append(res["g_fp"])
            WT, ZT, dT, Wh, Zh, dh, _ = build_trapz_iv_mats(Tm[i] - muT_true, hm[i] - muh_true, lag=2, seasonal=True, full_cubic=False, include_bh=True)
            ZTW_m += ZT.T @ WT; ZTd_m += ZT.T @ dT; ZhW_m += Zh.T @ Wh; Zhd_m += Zh.T @ dh
            WTs, ZTs, dTs, Whs, Zhs, dhs, _ = build_trapz_iv_mats(Ts[i] - Ts.mean(), hs[i] - hs.mean(), lag=2, seasonal=True, full_cubic=False, include_bh=True)
            ZTW_s += ZTs.T @ WTs; ZTd_s += ZTs.T @ dTs; ZhW_s += Zhs.T @ Whs; Zhd_s += Zhs.T @ dhs

        def fp_from_pooled(ZTW, ZTd, ZhW, Zhd):
            bT_p = la.solve(ZTW, ZTd); bH_p = la.solve(ZhW, Zhd)
            c0, R0e, F1e, _, _, bTe, cTe = bT_p
            d0, ahT, ahh, ahT2 = bH_p
            epse = -ahh
            poly = [cTe, bTe - F1e * ahT2 / ahh, R0e - F1e * ahT / ahh, c0 - F1e * d0 / ahh]
            rr = np.roots(poly); rr = rr[np.abs(rr.imag) < 1e-6].real
            Tst = float(rr[np.argmin(np.abs(rr))]) if len(rr) > 0 else 0.0
            Rfp = R0e + 2.0 * bTe * Tst + 3.0 * cTe * Tst**2
            return 0.5 * (R0e - epse), 0.5 * (Rfp - epse), Tst

        gm_pool_m, gfp_pool_m, Tst_m = fp_from_pooled(ZTW_m, ZTd_m, ZhW_m, Zhd_m)
        gm_pool_s, gfp_pool_s, Tst_s = fp_from_pooled(ZTW_s, ZTd_s, ZhW_s, Zhd_s)
        jensen_pred = -1.5 * (12.0 * cT) * vi_mean
        print(f"     {label:30s}: true E[T]={muT_true:+.3f}, pooled T*={Tst_m:+.3f} | LRO_FD={np.mean(glros):+.3f}")
        print(f"       Pooled 25kyr: g_mean={gm_pool_m:+.3f} -> g_FP(snap)={gfp_pool_s:+.4f}, g_FP(boxcar)={gfp_pool_m:+.4f} "
              f"(boxcar-snap={gfp_pool_m-gfp_pool_s:+.4f}, Jensen -1.5*cT*v_intra={jensen_pred:+.4f}) | 100yr SD={np.std(gfps):.2f}")
        if "Damped" in label:
            assert abs(gfp_pool_m - g_true) < 0.03 and abs(gfp_pool_s - g_true) < 0.03
        else:
            assert gfp_pool_s > 0.06 and gfp_pool_m > 0.03 and gm_pool_m < -0.15
            assert (gfp_pool_m - gm_pool_m) > 0.25
            assert abs((gfp_pool_m - gfp_pool_s) - jensen_pred) < 0.02
            assert abs(Tst_m + muT_true) < 0.04


# ---------------------------------------------------------------------------
# SECTION 4: Fisher Information, VIF_3, Matched Sign-Flip CR & KL Bounds
# ---------------------------------------------------------------------------
def verify_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: EXACT CONTINUOUS-TIME FISHER INFO, MATCHED SIGN-FLIP CR & KL BOUNDS")
    print("=" * 78)

    # 4A. Exact analytical VIF_3 = (1 - kappa^2 / mu_6)^-1
    vif_gauss = 1.0 / (1.0 - 9.0 / 15.0)
    vif_crit = 1.0 / (1.0 - (9.0 * np.pi / 40.0))
    vif_lc = 1.0 / (1.0 - 9.0 / 10.0)
    print(f"[4A] Analytical cubic-linear VIF_3: Gaussian={vif_gauss:.4f}x, "
          f"Critical Hopf={vif_crit:.4f}x, Limit Cycle={vif_lc:.4f}x")
    assert abs(vif_gauss - 2.5) < 1e-12
    assert abs(vif_crit - 40.0 / (40.0 - 9.0 * np.pi)) < 1e-12
    assert abs(vif_crit - 3.4113214) < 1e-5
    assert abs(vif_lc - 10.0) < 1e-12

    z2 = (1.6448536 + 0.8416212)**2  # 6.18256 for one-sided alpha=0.05, 80% power

    def eval_cr_and_kl(p, tu, LT, Lh, calc_kl=False, box=None, Ngrid=131):
        R, eps, F1, F2, bT, cT, bh, B, sT, sH = p
        if box is not None:
            Tmin, Tmax, hmin, hmax = box
            fp = solve_fp_2d(*p, NT=Ngrid, Nh=Ngrid, Tmin=Tmin, Tmax=Tmax, hmin=hmin, hmax=hmax)
        else:
            fp = solve_fp_2d(*p, NT=Ngrid, Nh=Ngrid, LT=LT, Lh=Lh)
        assert fp["bdry"] < 1e-5, f"2D FP domain truncation too large: bdry={fp['bdry']:.2e}"
        T = fp["TT"].ravel(); h = fp["HH"].ravel(); w = fp["w"].ravel(); gT = fp["gT"].ravel()
        wT = w / (gT**2); wH = w / (sH**2); ones = np.ones_like(T)
        fac = 12.0 if tu == "month" else 1.0
        Tc = T - np.sum(w * T); hc = h - np.sum(w * h)
        Sig0 = np.array([[np.sum(w * Tc * Tc), np.sum(w * Tc * hc)],
                         [np.sum(w * Tc * hc), np.sum(w * hc * hc)]])
        Qbar = np.diag([np.sum(w * gT**2), sH**2])
        g_lro_abs = float(0.25 * np.trace(la.inv(Sig0) @ Qbar) * fac)

        def cr_g(PT, iR, PH, iE):
            vR = la.inv((PT.T * wT) @ PT)[iR, iR]
            vE = la.inv((PH.T * wH) @ PH)[iE, iE]
            return float(np.sqrt(fac * 0.25 * (vR + vE))), float(vR), float(vE)

        P_lin = np.column_stack([ones, T, h])
        s_lin, vRl_c, vEl_c = cr_g(P_lin, 1, P_lin, 2)
        s_nro, vRn, vEn = cr_g(np.column_stack([ones, T, h, T**2, T**3]), 1, P_lin, 2)
        fc = np.column_stack([ones, T, h, T**2, T * h, h**2, T**3, T**2 * h, T * h**2, h**3])
        s_fc, _, _ = cr_g(fc, 1, fc, 2)
        g_yr = 0.5 * (R - eps) * fac
        fT = vRl_c / (vRl_c + vEl_c)
        vif_c = vRn / vRl_c
        # Verify exact FDT-Cramer-Rao identity for all additive-noise (B=0) models!
        if B == 0.0:
            assert abs(s_lin**2 - g_lro_abs) < 1e-11, f"FDT-CR mismatch: {s_lin**2} vs {g_lro_abs}"
            t_id = z2 * (g_lro_abs / g_yr**2) * (fT * vif_c + (1.0 - fT))
            assert abs(t_id - z2 * (s_nro**2) / (g_yr**2)) < 1e-9
        out = {
            "g": g_yr, "g_lro": g_lro_abs, "sig2_lin": s_lin**2,
            "std": fp["std"], "kurt": fp["kurt"], "vif": vif_c, "fT": fT,
            "s_nro": s_nro, "s_fc": s_fc,
            "t_nro": z2 * (s_nro**2) / (g_yr**2),
            "t_fc": z2 * (s_fc**2) / (g_yr**2),
            "bdry": fp["bdry"],
        }
        if calc_kl:
            Phi_d = np.column_stack([ones, T, h, T**2])
            b_proj = la.solve((Phi_d.T * wT) @ Phi_d, (Phi_d.T * wT) @ fp["fT"].ravel())
            dkl_unit = 0.5 * float(np.sum(wT * (fp["fT"].ravel() - Phi_d @ b_proj)**2))
            dkl_yr = dkl_unit * fac
            g_proj = 0.5 * (b_proj[1] - eps) * fac
            out["dkl_yr"] = dkl_yr
            out["t_kl"] = 3.0 / dkl_yr
            out["g_proj"] = g_proj
        return out

    # 4B. Matched sign-flip Cramer-Rao comparison (+gamma vs -gamma with ALL other parameters fixed!)
    print("[4B] Matched sign-flip Cramer-Rao bounds (+gamma vs -gamma, all other params fixed; exact FDT-CR verified for B=0):")
    flip_bases = [
        ("WT25_SS (|g|=0.095/yr)", (0.45, 0.26, 0.21, 15.0, 0.79, 1.35, 0.0, 0.0,
                                    2.63 * np.sqrt(2 * 3 / 360.0), 13.8 * np.sqrt(2 * 3 / 360.0)), "year", 4.0, 40.0, True),
        ("SS_T3_strict (0.120/yr)",(0.08, 0.06, 0.15, 0.15, 0.05, 0.060, 0.05, 1.00, 0.25, 0.25), "month", 9.0, 9.0, False),
        ("SS_opt2 (|g|=0.120/yr)", (0.08, 0.06, 0.14, 0.15, 0.03, 0.075, 0.07, 0.90, 0.30, 0.28), "month", 8.0, 8.0, True),
        ("SS_opt3 (|g|=0.240/yr)", (0.10, 0.06, 0.14, 0.15, 0.035, 0.095, 0.07, 0.95, 0.32, 0.28), "month", 8.0, 8.0, True),
        ("Han Tbl2 SS-1 (v2,0.60)",(0.20, 0.10, 0.20, 0.20, 0.0, 0.02, 0.0, 0.0, 0.20, 0.20), "month", 6.0, 6.0, False),
    ]
    for label, p, tu, LT, Lh, calc_kl in flip_bases:
        R, eps, F1, F2, bT, cT, bh, B, sT, sH = p
        p_shiftR = (2.0 * eps - R, eps, F1, F2, bT, cT, bh, B, sT, sH)
        p_swap = (eps, R, F1, F2, bT, cT, bh, B, sT, sH)
        r_pos = eval_cr_and_kl(p, tu, LT, Lh, calc_kl=calc_kl)
        r_shR = eval_cr_and_kl(p_shiftR, tu, LT, Lh, calc_kl=False)
        r_swp = eval_cr_and_kl(p_swap, tu, LT, Lh, calc_kl=False)
        print(f"  {label}:")
        print(f"    +gamma ({r_pos['g']:+.3f}/yr)          : std={r_pos['std']:.3f} |gLRO|={r_pos['g_lro']:.3f} VIF_c={r_pos['vif']:.2f}x "
              f"CR_NRO={r_pos['s_nro']:.3f} T_NRO={r_pos['t_nro']:6.1f} yr | T_FC={r_pos['t_fc']:6.1f} yr")
        print(f"    -gamma shiftR ({r_shR['g']:+.3f}/yr)   : std={r_shR['std']:.3f} |gLRO|={r_shR['g_lro']:.3f} VIF_c={r_shR['vif']:.2f}x "
              f"CR_NRO={r_shR['s_nro']:.3f} T_NRO={r_shR['t_nro']:6.1f} yr | T_FC={r_shR['t_fc']:6.1f} yr")
        print(f"    -gamma swap(R,e) ({r_swp['g']:+.3f}/yr): std={r_swp['std']:.3f} |gLRO|={r_swp['g_lro']:.3f} VIF_c={r_swp['vif']:.2f}x "
              f"CR_NRO={r_swp['s_nro']:.3f} T_NRO={r_swp['t_nro']:6.1f} yr | T_FC={r_swp['t_fc']:6.1f} yr")
        # Crucial sign-flip verification: at matched |gamma| and fixed other params, damped needs LONGER records!
        assert r_shR["t_nro"] > r_pos["t_nro"] and r_swp["t_nro"] > r_pos["t_nro"]
        assert r_shR["t_fc"] > r_pos["t_fc"] and r_swp["t_fc"] > r_pos["t_fc"]
        assert r_shR["std"] < r_pos["std"] and r_swp["std"] < r_pos["std"]
        if calc_kl:
            print(f"    -> Min Girsanov KL to cT=0 manifold (g_proj={r_pos['g_proj']:+.3f}/yr): "
                  f"D_KL={r_pos['dkl_yr']:.4f} nats/yr -> T_KL(3 nats)={r_pos['t_kl']:.1f} yr")
            assert r_pos["g_proj"] < 0.0 and 8.0 < r_pos["t_kl"] < 30.0

    # 4C. Contrasting short-T_min regimes at |g| = 0.12-0.24/yr (NO universal multi-century barrier!) + causal bridge
    print("[4C] Contrasting damped/low-noise benchmarks & causal 3-step bridge at gamma=-0.24/yr:")
    ref_contrast = [
        ("Han26 Opt Damped (-0.600)",       (0.03, 0.13, 0.14, 0.16, 0.02, 0.001, 0.03, 0.40, 0.20, 0.20), "month", 7.0, 7.0, (-12.0, 20.0, -18.0, 12.0), 181),
        ("WT25 Damped (-0.605, white)",     (-1.08, 0.13, 0.19, 16.7, 0.28, 0.028, 0.0, 0.0,
                                             3.11 * np.sqrt(2 * 3 / 360.0), 20.1 * np.sqrt(2 * 3 / 360.0)), "year", 6.0, 50.0, None, 131),
        ("Han-like WeakDamp (-0.240)",      (0.06, 0.10, 0.14, 0.16, 0.02, 0.001, 0.03, 0.40, 0.125, 0.125), "month", 8.0, 8.0, (-10.0, 16.0, -14.0, 10.0), 151),
        ("Han-like WeakDamp (-0.120)",      (0.07, 0.09, 0.14, 0.16, 0.02, 0.001, 0.03, 0.40, 0.090, 0.090), "month", 8.0, 8.0, (-10.0, 16.0, -14.0, 10.0), 151),
        ("LowNoise SS (+0.240,cT=.04,s=.08)",(0.10, 0.06, 0.14, 0.15, 0.00, 0.040, 0.00, 0.00, 0.080, 0.080), "month", 6.0, 6.0, None, 131),
        ("LowNoise SS (+0.120,cT=.02,s=.08)",(0.08, 0.06, 0.14, 0.15, 0.00, 0.020, 0.00, 0.00, 0.080, 0.080), "month", 6.0, 6.0, None, 131),
        ("Bridge-1 (-0.24: s->.32/.28 only)",(0.06, 0.10, 0.14, 0.16, 0.02, 0.001, 0.03, 0.40, 0.320, 0.280), "month", 14.0, 14.0, (-24.0, 52.0, -54.0, 24.0), 181),
        ("Bridge-2 (-0.24: + cT->0.095)",   (0.06, 0.10, 0.14, 0.16, 0.02, 0.095, 0.03, 0.40, 0.320, 0.280), "month", 8.0, 8.0, None, 131),
        ("Bridge-3 (-0.24: + B->0.95)",     (0.06, 0.10, 0.14, 0.16, 0.02, 0.095, 0.03, 0.95, 0.320, 0.280), "month", 8.0, 8.0, None, 131),
    ]
    bridge_t = {}
    for label, p, tu, LT, Lh, box, Ngrid in ref_contrast:
        r = eval_cr_and_kl(p, tu, LT, Lh, calc_kl=False, box=box, Ngrid=Ngrid)
        bridge_t[label] = r["t_nro"]
        print(f"  {label:36s}: g={r['g']:+.3f} std={r['std']:.3f} kt={r['kurt']:.2f} |gLRO|={r['g_lro']:.3f} "
              f"VIF_c={r['vif']:.2f}x CR_NRO={r['s_nro']:.3f} T_NRO={r['t_nro']:5.1f} yr | T_FC={r['t_fc']:5.1f} yr")
        if "Opt Damped" in label or "WT25 Damped" in label:
            assert r["t_nro"] < 25.0 and r["t_fc"] < 35.0
        elif "WeakDamp (-0.240)" in label:
            # Explicitly shorter than the 46.5-yr satellite record for BOTH NRO and FullCubic!
            assert r["t_nro"] < 40.0 and r["t_fc"] < 46.5
        elif "WeakDamp (-0.120)" in label:
            assert 70.0 < r["t_nro"] < 90.0
        elif "LowNoise SS (+0.240" in label:
            assert r["t_nro"] < 30.0 and r["kurt"] < 2.0
    assert bridge_t["Bridge-1 (-0.24: s->.32/.28 only)"] < 50.0
    assert bridge_t["Bridge-2 (-0.24: + cT->0.095)"] > 280.0
    assert bridge_t["Bridge-3 (-0.24: + B->0.95)"] > 360.0


# ---------------------------------------------------------------------------
# SECTION 5: Real NOAA Observations (ERSSTv5 + PMEL WWV, 1980-2026, 46.5 yr)
# ---------------------------------------------------------------------------
def verify_section_5(noaa):
    print("\n" + "=" * 78)
    print("SECTION 5: REAL NOAA OBSERVATIONS (ERSSTv5 + PMEL WWV, 1980-2026, N=558 mo)")
    print("=" * 78)
    N = len(noaa["ersst5_nino3"])
    assert N == 558
    mos = np.arange(N) % 12
    t_yr = np.arange(N) / 12.0

    def prep(arr, detrend=False):
        x = np.array(arr, dtype=float)
        if detrend:
            x -= np.polyval(np.polyfit(t_yr, x, 1), t_yr)
        for m in range(12):
            x[mos == m] -= x[mos == m].mean()
        return x / x.std()

    pairs = [
        ("Nino3",   noaa["ersst5_nino3"],  "WWV_eq",   noaa["pmel_wwv_eq_1e14m3"]),
        ("Nino3",   noaa["ersst5_nino3"],  "WWV_west", noaa["pmel_wwv_west_1e14m3"]),
        ("Nino3.4", noaa["ersst5_nino34"], "WWV_eq",   noaa["pmel_wwv_eq_1e14m3"]),
        ("Nino3.4", noaa["ersst5_nino34"], "WWV_west", noaa["pmel_wwv_west_1e14m3"]),
    ]

    obs_gfp = {}
    obs_fc = {}
    rng_boot = np.random.default_rng(42)
    print("[5A] Estimators, Newey-West HAC SEs & 36-mo Block Bootstrap (2000 resamples):")
    for tname, traw, hname, hraw in pairs:
        T = prep(traw, detrend=False)
        h = prep(hraw, detrend=False)
        X = np.column_stack([T[:-1], h[:-1]])
        aT = la.lstsq(X, np.diff(T) / DT_MO)[0]
        aH = la.lstsq(X, np.diff(h) / DT_MO)[0]
        g_lro_fd = 0.5 * (aT[0] + aH[1])
        Phi1 = np.vstack([aT * DT_MO + [1.0, 0.0], aH * DT_MO + [0.0, 1.0]])
        g_logm = 0.5 * np.trace(la.logm(Phi1).real) / DT_MO
        Xn = np.column_stack([np.ones(N - 1), T[:-1], h[:-1], T[:-1]**2, T[:-1]**3])
        anT = la.lstsq(Xn, np.diff(T) / DT_MO)[0]
        g_nro_fd = 0.5 * (anT[1] + aH[1])
        m2 = build_trapz_iv_mats(T, h, lag=2, seasonal=True, full_cubic=False, include_bh=True)
        r2 = solve_trapz_iv_fp(*m2[:6], Tz=m2[6], weighted=False, compute_hac=True)
        rw = solve_trapz_iv_fp(*m2[:6], Tz=m2[6], weighted=True, B_w=0.6, compute_hac=True)
        m3 = build_trapz_iv_mats(T, h, lag=3, seasonal=True, full_cubic=False, include_bh=True)
        r3 = solve_trapz_iv_fp(*m3[:6], compute_hac=True)
        mfc = build_trapz_iv_mats(T, h, lag=2, seasonal=True, full_cubic=True, include_bh=True)
        rfc = solve_trapz_iv_fp(*mfc[:6], full_cubic=True, compute_hac=True)
        Td = prep(traw, detrend=True); hd = prep(hraw, detrend=True)
        md = build_trapz_iv_mats(Td, hd, lag=2, seasonal=True, full_cubic=False, include_bh=True)
        rd = solve_trapz_iv_fp(*md[:6], compute_hac=True)

        WT, ZT, dT, Wh, Zh, dh = m2[:6]
        n_rows = len(dT); blk = 36; n_blks = int(np.ceil(n_rows / blk))
        gfp_b = np.empty(2000)
        for b in range(2000):
            starts = rng_boot.integers(0, n_rows - blk + 1, size=n_blks)
            idx = np.concatenate([np.arange(s, s + blk) for s in starts])[:n_rows]
            rb = solve_trapz_iv_fp(WT[idx], ZT[idx], dT[idx], Wh[idx], Zh[idx], dh[idx])
            gfp_b[b] = rb["g_fp"]
        p_pos = float(np.mean(gfp_b >= 0.0))
        lo, hi = np.percentile(gfp_b, [2.5, 97.5])
        key = f"{tname}+{hname}"
        obs_gfp[key] = r2["g_fp"]
        obs_fc[key] = rfc["g_mean"]

        print(f"     {tname:7s}+{hname:8s}: LRO_FD={g_lro_fd:+.2f} logm={g_logm:+.2f} NRO_FD={g_nro_fd:+.2f} | "
              f"SeasIV R0={r2['R0']:+.2f} eps={r2['eps']:+.2f} g_mean={r2['g_mean']:+.2f}+/-{r2['se_mean']:.2f} "
              f"g_FP={r2['g_fp']:+.3f} 95%CI=[{lo:+.2f},{hi:+.2f}] p_boot(>=0)={p_pos:.4f}")
        print(f"       c3={r2['cT']:+.3f}+/-{r2['se_cT']:.2f} T*={r2['Tstar']:+.3f} | "
              f"W-SeasIV={rw['g_mean']:+.2f}+/-{rw['se_mean']:.2f} | lag3={r3['g_mean']:+.2f}+/-{r3['se_mean']:.2f} | "
              f"FullCubic={rfc['g_mean']:+.3f}+/-{rfc['se_mean']:.2f} | detrend g_FP={rd['g_fp']:+.3f}")
        assert r2["g_fp"] < -0.70
        assert p_pos < 0.005
        assert rd["g_fp"] < -0.70

    pair_keys = ["Nino3.4+WWV_eq", "Nino3+WWV_eq", "Nino3.4+WWV_west", "Nino3+WWV_west"]
    obs_vals_gfp = [obs_gfp[k] for k in pair_keys]
    obs_vals_fc = [obs_fc[k] for k in pair_keys]
    omega_a = 2.0 * np.pi / 12.0
    m_idx = np.arange(N) % 12

    # 5B. Exact 300-run reproduction on ALL FOUR observed pairs (auditing original 5-null setup, seed=100)
    print("[5B] Model-based 46.5-yr Monte Carlo test on ALL FOUR pairs (original 5-null, n=300, seed=100):")
    nulls_orig = [
        ("Han26 Opt Damped (g=-0.60)", (0.03, 0.16, 0.13, 0.14, 0.16, 0.02, 0.001, 0.03, 0.4, 0.20, 0.20)),
        ("Critical SeasRO  (g= 0.00)", (0.07, 0.16, 0.07, 0.14, 0.15, 0.025, 0.045, 0.05, 0.7, 0.25, 0.25)),
        ("SS_opt2 Matched  (g=+0.12)", (0.08, 0.17, 0.06, 0.14, 0.15, 0.03, 0.075, 0.07, 0.9, 0.30, 0.28)),
        ("SS_opt3 Matched  (g=+0.24)", (0.10, 0.17, 0.06, 0.14, 0.15, 0.035, 0.095, 0.07, 0.95, 0.32, 0.28)),
        ("WT25 Self-Sust   (g=+0.095)",(0.0375, 0.0, 0.0217, 0.155, 0.138, 0.020, 0.088, 0.0, 0.0, 0.193, 0.144)),
    ]
    n_ens3 = 300; M3 = len(nulls_orig) * n_ens3
    p3 = np.array([p for _, p in nulls_orig])
    R0_v, Ra_v, eps_v, F1_v, F2_v, bT_v, cT_v, bh_v, B_v, sT_v, sH_v = [np.repeat(p3[:, k], n_ens3) for k in range(11)]
    rng3 = np.random.default_rng(100)
    dt = 0.025; spm = 40; skip_mo = 480; sqdt = np.sqrt(dt)
    T = np.zeros(M3); h = np.zeros(M3)
    Tm3 = np.empty((M3, N)); hm3 = np.empty((M3, N))
    for mo in range(N + skip_mo):
        accT = np.zeros(M3); accH = np.zeros(M3)
        for s in range(spm):
            t = mo + s * dt
            R = R0_v + Ra_v * np.sin(omega_a * t)
            g = sT_v * (1.0 + B_v * np.where(T > 0.0, T, 0.0))
            T = np.clip(T + (R * T + F1_v * h + bT_v * T**2 - cT_v * T**3) * dt + g * rng3.standard_normal(M3) * sqdt, -30, 30)
            h = np.clip(h + (-eps_v * h - F2_v * T - bh_v * T**2) * dt + sH_v * rng3.standard_normal(M3) * sqdt, -30, 30)
            accT += T; accH += h
        if mo >= skip_mo:
            Tm3[:, mo - skip_mo] = accT / spm; hm3[:, mo - skip_mo] = accH / spm
    for idx_n, (name, _) in enumerate(nulls_orig):
        Tm = Tm3[idx_n * n_ens3:(idx_n + 1) * n_ens3]
        hm = hm3[idx_n * n_ens3:(idx_n + 1) * n_ens3]
        gfps = np.empty(n_ens3); c3s = np.empty(n_ens3)
        for i in range(n_ens3):
            Ti = Tm[i].copy(); hi = hm[i].copy()
            for k in range(12):
                Ti[m_idx == k] -= Ti[m_idx == k].mean()
                hi[m_idx == k] -= hi[m_idx == k].mean()
            Ti /= Ti.std(); hi /= hi.std()
            mats = build_trapz_iv_mats(Ti, hi, lag=2, seasonal=True, full_cubic=False, include_bh=True)
            res = solve_trapz_iv_fp(*mats[:6])
            gfps[i] = res["g_fp"]; c3s[i] = res["cT"]
        ps = [float(np.mean(gfps <= v)) for v in obs_vals_gfp]
        print(f"     {name:27s}: med={np.median(gfps):+.3f} IQR=[{np.percentile(gfps,25):+.2f},{np.percentile(gfps,75):+.2f}] "
              f"med_c3={np.median(c3s):+.2f} | p(<=N34eq,N3eq,N34w,N3w)=[{ps[0]:.4f}, {ps[1]:.4f}, {ps[2]:.4f}, {ps[3]:.4f}]")
        if "Han26 Opt Damped" in name:
            # Verify reviewer audit: damped Han gives p < 0.05 on 3 of 4 pairs!
            assert ps[1] < 0.05 and ps[2] < 0.01 and ps[3] < 0.01
        if "SS_opt3" in name:
            # Verify reviewer audit: self-sustained SS_opt3 is NOT rejected at 5% on 3 of 4 pairs!
            assert ps[0] > 0.10 and ps[1] > 0.05 and ps[2] > 0.05 and ps[3] < 0.05

    # 5C. High-precision 8-null Monte Carlo suite (n=1000 per model, vectorized), BOTH 11-param SeasTrapz-IV g_FP & 22-param seasonal FullCubic!
    print("[5C] High-precision 46.5-yr Monte Carlo suite (n=1000/model, 11-param SeasIV g_FP & 22-param FullCubic, all 4 pairs):")
    nulls_exp = [
        ("Han26 Reg Damped (-1.01)", (0.028, 0.115, 0.196, 0.143, 0.208, 0.024, 0.001, 0.012, 0.40, 0.269, 0.231)),
        ("Han26 Opt Damped (-0.60)", (0.03,  0.16,  0.13,  0.14,  0.16,  0.02,  0.001, 0.03,  0.40, 0.20,  0.20)),
        ("SS_opt3 Damped-sw(-0.24)", (0.06,  0.17,  0.10,  0.14,  0.15,  0.035, 0.095, 0.07,  0.95, 0.32,  0.28)),
        ("SS_opt2 Damped-sw(-0.12)", (0.06,  0.17,  0.08,  0.14,  0.15,  0.03,  0.075, 0.07,  0.90, 0.30,  0.28)),
        ("Critical SeasRO  ( 0.00)", (0.07,  0.16,  0.07,  0.14,  0.15,  0.025, 0.045, 0.05,  0.70, 0.25,  0.25)),
        ("WT25 Self-Sust   (+0.095)",(0.0375,0.0,   0.0217,0.155, 0.138, 0.020, 0.088, 0.0,   0.00, 0.193, 0.144)),
        ("SS_opt2 Matched  (+0.12)", (0.08,  0.17,  0.06,  0.14,  0.15,  0.03,  0.075, 0.07,  0.90, 0.30,  0.28)),
        ("SS_opt3 Matched  (+0.24)", (0.10,  0.17,  0.06,  0.14,  0.15,  0.035, 0.095, 0.07,  0.95, 0.32,  0.28)),
    ]
    n_ens = 1000
    skip_mo_c = 240  # 20 yr spin-up (>5 ENSO periods)
    M_exp = len(nulls_exp) * n_ens
    p_exp = np.array([p for _, p in nulls_exp])
    R0_e, Ra_e, eps_e, F1_e, F2_e, bT_e, cT_e, bh_e, B_e, sT_e, sH_e = [np.repeat(p_exp[:, k], n_ens) for k in range(11)]
    rng_e = np.random.default_rng(2026)
    T = np.zeros(M_exp); h = np.zeros(M_exp)
    Tm_e = np.empty((M_exp, N)); hm_e = np.empty((M_exp, N))
    for mo in range(N + skip_mo_c):
        accT = np.zeros(M_exp); accH = np.zeros(M_exp)
        for s in range(spm):
            t = mo + s * dt
            R = R0_e + Ra_e * np.sin(omega_a * t)
            g = sT_e * (1.0 + B_e * np.where(T > 0.0, T, 0.0))
            T = np.clip(T + (R * T + F1_e * h + bT_e * T**2 - cT_e * T**3) * dt + g * rng_e.standard_normal(M_exp) * sqdt, -30, 30)
            h = np.clip(h + (-eps_e * h - F2_e * T - bh_e * T**2) * dt + sH_e * rng_e.standard_normal(M_exp) * sqdt, -30, 30)
            accT += T; accH += h
        if mo >= skip_mo_c:
            Tm_e[:, mo - skip_mo_c] = accT / spm; hm_e[:, mo - skip_mo_c] = accH / spm
    mc_ps = {}
    for idx_m, (name, _) in enumerate(nulls_exp):
        Tm = Tm_e[idx_m * n_ens:(idx_m + 1) * n_ens]
        hm = hm_e[idx_m * n_ens:(idx_m + 1) * n_ens]
        gfps = np.empty(n_ens); gfcs = np.empty(n_ens)
        for i in range(n_ens):
            Ti = Tm[i].copy(); hi = hm[i].copy()
            for k in range(12):
                Ti[m_idx == k] -= Ti[m_idx == k].mean()
                hi[m_idx == k] -= hi[m_idx == k].mean()
            Ti /= Ti.std(); hi /= hi.std()
            mats = build_trapz_iv_mats(Ti, hi, lag=2, seasonal=True, full_cubic=False, include_bh=True)
            gfps[i] = solve_trapz_iv_fp(*mats[:6])["g_fp"]
            mfc = build_trapz_iv_mats(Ti, hi, lag=2, seasonal=True, full_cubic=True, include_bh=True)
            gfcs[i] = solve_trapz_iv_fp(*mfc[:6], full_cubic=True)["g_mean"]
        ps = [float(np.mean(gfps <= v)) for v in obs_vals_gfp]
        p2 = [2.0 * min(float(np.mean(gfps <= v)), float(np.mean(gfps >= v))) for v in obs_vals_gfp]
        pfc = [float(np.mean(gfcs <= v)) for v in obs_vals_fc]
        mc_ps[name] = ps
        print(f"     {name:25s}: med_gFP={np.median(gfps):+.3f} (SD={np.std(gfps):.2f}, 5%={np.percentile(gfps,5):+.2f}, P>0={np.mean(gfps>0):.2f})")
        print(f"       SeasIV gFP 1s p(<=obs) = [{ps[0]:.4f}, {ps[1]:.4f}, {ps[2]:.4f}, {ps[3]:.4f}] | "
              f"2s = [{p2[0]:.4f}, {p2[1]:.4f}, {p2[2]:.4f}, {p2[3]:.4f}]")
        print(f"       FullCubic  med={np.median(gfcs):+.3f} 1s p(<=obs) = [{pfc[0]:.4f}, {pfc[1]:.4f}, {pfc[2]:.4f}, {pfc[3]:.4f}]")
        if "Han26 Opt Damped" in name:
            # Even at n=1000, Han26 Opt Damped is rejected on both WWV_west pairs under SeasIV g_FP
            assert ps[2] < 0.02 and ps[3] < 0.01
            assert all(x > 0.10 for x in pfc)
        if "SS_opt2 Matched" in name:
            # Under FullCubic, SS_opt2 is NOT rejected at 5% on ANY of the 4 pairs
            assert all(x > 0.05 for x in pfc)
        if "SS_opt3 Matched" in name:
            # Under SeasIV g_FP, SS_opt3 is NOT rejected at 5% on N34+eq (and two-sided on 3 of 4 pairs),
            # and has higher left-tail p than Han26 Opt Damped on both WWV_west pairs; under FullCubic, NOT rejected on ANY pair!
            assert ps[0] > 0.05 and p2[1] > 0.05 and p2[2] > 0.05
            assert all(x > 0.05 for x in pfc)
        if "WT25 Self-Sust" in name:
            assert ps[0] < 0.005 and ps[1] < 0.005
    ps_han = mc_ps["Han26 Opt Damped (-0.60)"]
    ps_ss3 = mc_ps["SS_opt3 Matched  (+0.24)"]
    # SS_opt3 has strictly larger left-tail p than Han26 Opt Damped on both WWV_west pairs (and comparable ~0.04-0.06 on N3+eq)
    assert ps_ss3[2] > ps_han[2] and ps_ss3[3] > ps_han[3]


def main():
    t0 = time.time()
    noaa = load_embedded_noaa()
    verify_section_1()
    verify_section_2(noaa)
    verify_section_3()
    verify_section_4()
    verify_section_5(noaa)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
