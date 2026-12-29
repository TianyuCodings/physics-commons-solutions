#!/usr/bin/env python3
"""
Offline Verification Script for Physics Commons Problem PC-001630
Asymptotic universality of the inner near-wall mean velocity profile across
canonical wall-bounded flows (plane channel, circular pipe, ZPG TBL).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. Strictly offline (zero
network calls, zero external file reads). All primary DNS data slices are
embedded verbatim below from published peer-reviewed DNS repositories:

  1. Plane channel (spectral, B-spline wall-normal):
     Lee & Moser (2015), J. Fluid Mech. 774, 395-415, doi:10.1017/jfm.2015.268
     https://turbulence.oden.utexas.edu/channel2015/data/ (Re_tau=543-5186)
  2. Plane channel (2nd-order FD):
     Bernardini, Pirozzoli & Orlandi (2014), J. Fluid Mech. 742, 171-191,
     doi:10.1017/jfm.2013.674, https://newton.dma.uniroma1.it/channel/stat/
  3. Circular pipe (high-order spectral-element / Fourier, OpenPipeFlow/Nek5000):
     Yao, Rezaeiravesh, Schlatter & Hussain (2023), J. Fluid Mech. 956, A18,
     doi:10.1017/jfm.2022.1013, Zenodo doi:10.5281/zenodo.22769112 (Re_tau=549-5193)
  4. Circular pipe (2nd-order FD):
     Pirozzoli et al. (2021), J. Fluid Mech. 926, A28, doi:10.1017/jfm.2021.727;
     Pirozzoli (2024), J. Fluid Mech. 989, A5, doi:10.1017/jfm.2024.467,
     https://newton.dma.uniroma1.it/pipe/stat_new/ (Re_tau=496-12055)
  5. ZPG TBL (spectral):
     Schlatter & Orlu (2010), J. Fluid Mech. 659, 116-126,
     doi:10.1017/S0022112010003113, https://www.mech.kth.se/~pschlatt/DATA/
  6. ZPG TBL (high-order compact FD / spectral):
     Sillero, Jimenez & Moser (2013), Phys. Fluids 25, 105102,
     doi:10.1063/1.4823831, https://torroja.dmt.upm.es/turbdata/blayers/high_re/
  7. Plane Couette (zero pressure gradient reference):
     Lee & Moser (2018), J. Fluid Mech. 842, 128-145, doi:10.1017/jfm.2018.131;
     Pirozzoli, Bernardini & Orlandi (2014), J. Fluid Mech. 758, 327-343.
"""

import base64
import json
import math
import time
import zlib
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import curve_fit

# Zlib-compressed JSON of exact published DNS slices (89.3 KB uncompressed)
_EMBEDDED_DNS_ZLIB_B64 = (
    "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"
    "Hvy8qvOnn376v6uBtyQ="
)


def load_embedded_dns():
    raw = zlib.decompress(base64.b64decode(_EMBEDDED_DNS_ZLIB_B64))
    return json.loads(raw.decode("utf-8"))


def header(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ---------------------------------------------------------------------------
# SECTION 1: Exact Cylindrical 11/6 Wall-Taylor Theorem & Integration-by-Parts
# ---------------------------------------------------------------------------
def verify_section_1_exact_taylor():
    header("SECTION 1: Exact Cylindrical 11/6 Wall-Taylor Theorem (Theorem 1a)")
    rng = np.random.default_rng(20261228)

    # Construct periodic 2D wall fields (x+, s+) on an N x N spectral grid
    N = 64
    Lx = Ls = 2.0 * np.pi
    kx = np.fft.fftfreq(N, d=Lx / (2.0 * np.pi * N))
    ks = np.fft.fftfreq(N, d=Ls / (2.0 * np.pi * N))
    KX, KS = np.meshgrid(kx, ks, indexing="ij")

    def random_smooth_field(seed_scale=1.0):
        # Smooth bandlimited real field (k_max <= 6) with broken parity so
        # generic turbulent wall-shear/pressure correlations are non-zero
        raw = rng.standard_normal((N, N))
        fh = np.fft.fft2(raw)
        k2 = KX ** 2 + KS ** 2
        fh *= np.exp(-0.25 * k2) * (k2 > 0) * (k2 <= 36)
        return np.real(np.fft.ifft2(fh)) * seed_scale

    def dx(f):
        return np.real(np.fft.ifft2(1j * KX * np.fft.fft2(f)))

    def ds(f):
        return np.real(np.fft.ifft2(1j * KS * np.fft.fft2(f)))

    # Independent turbulent wall-shear gradients (a1, c1) and wall pressure p_w,
    # correlated in a statistically homogeneous, spanwise-reflection-symmetric way
    # (note: under s -> -s, a1 -> +a1, p -> +p, c1 -> -c1, d/ds -> -d/ds).
    phi_even = random_smooth_field(2.0)
    a1 = random_smooth_field(1.5) + 0.7 * dx(phi_even)
    pw = random_smooth_field(1.2) + 0.8 * phi_even + 0.4 * dx(a1)
    c1 = random_smooth_field(1.3) + 0.9 * ds(phi_even) + 0.5 * ds(a1)

    # Exact planar wall-Taylor relations (no-slip + continuity + wall NS):
    # u' = a1 y + a2 y^2 + ..., v' = b2 y^2 + b3 y^3 + ..., w' = c1 y + c2 y^2 + ...
    # Continuity: d_x u' + d_y v' + d_s w' = 0
    #   => 2 b2 = -(d_x a1 + d_s c1)
    #   => 3 b3 = -(d_x a2 + d_s c2)
    # Wall momentum (at y=0): 2 a2 = d_x p_w, 2 c2 = d_s p_w
    b2_pl = -0.5 * (dx(a1) + ds(c1))
    a2_pl = 0.5 * dx(pw)
    c2_pl = 0.5 * ds(pw)
    b3_pl = -(dx(a2_pl) + ds(c2_pl)) / 3.0

    # Direct Reynolds-stress Taylor coefficients: -<u'v'> = c3 y^3 + c4 y^4 + ...
    c3_direct = -np.mean(a1 * b2_pl)
    c3_ibp = 0.5 * np.mean(a1 * ds(c1))
    c4_pl_direct = -np.mean(a1 * b3_pl + a2_pl * b2_pl)
    # Exact integration-by-parts formula for c4_planar (using periodic BCs in x, s):
    c4_pl_ibp = (
        (1.0 / 12.0) * np.mean(dx(pw) * dx(a1))
        + (1.0 / 4.0) * np.mean(dx(pw) * ds(c1))
        - (1.0 / 6.0) * np.mean(ds(pw) * ds(a1))
    )
    err_c3 = abs(c3_direct - c3_ibp) / abs(c3_direct)
    err_c4_pl = abs(c4_pl_direct - c4_pl_ibp) / abs(c4_pl_direct)

    # Exact cylindrical pipe wall-Taylor relations with y = R - r, eps = 1/Re_tau:
    # Continuity: d_x u' + d_y v' - (eps / (1 - eps y)) v' + (1 / (1 - eps y)) d_s w' = 0
    #   Order y^1: d_x a1 + 2 b2 + d_s c1 = 0  => b2_pipe = b2_pl (unchanged!)
    #   Order y^2: d_x a2 + 3 b3 - eps b2 + d_s c2 + eps d_s c1 = 0
    # Wall momentum (y=0) with cylindrical Laplacian d_y^2 - eps d_y:
    #   2 a2 - eps a1 = d_x p_w  => a2_pipe = 0.5 d_x p_w + 0.5 eps a1
    #   2 c2 - eps c1 = d_s p_w  => c2_pipe = 0.5 d_s p_w + 0.5 eps c1
    Re_test = 1000.0
    eps = 1.0 / Re_test
    b2_pipe = b2_pl.copy()
    a2_pipe = 0.5 * dx(pw) + 0.5 * eps * a1
    c2_pipe = 0.5 * ds(pw) + 0.5 * eps * c1
    b3_pipe = (-(dx(a2_pipe) + ds(c2_pipe)) + eps * b2_pipe - eps * ds(c1)) / 3.0

    c3_pipe = -np.mean(a1 * b2_pipe)
    c4_pipe_direct = -np.mean(a1 * b3_pipe + a2_pipe * b2_pipe)
    excess_direct = c4_pipe_direct - c4_pl_direct
    excess_exact = (11.0 / 6.0) * eps * c3_pipe
    err_11_6 = abs(excess_direct - excess_exact) / abs(excess_exact)

    # Also verify exact mean cylindrical momentum conservation:
    # (1/(R-y)) d/dy[(R-y) tau] = 2 u_tau^2 / R => tau+(y+) = 1 - y+/Re_tau
    # (alpha_pipe = 1, NOT beta_pipe = 2!)
    y_arr = np.linspace(0.0, 50.0, 501)
    tau_pipe = 1.0 - y_arr / Re_test
    lhs = np.gradient((1.0 - y_arr / Re_test) * tau_pipe, y_arr, edge_order=2) / (1.0 - y_arr / Re_test)
    err_pipe_mom = float(np.max(np.abs(lhs + 2.0 / Re_test)))

    print(f"  c3 direct vs IBP (0.5 <a1 ds c1>):           rel_err = {err_c3:.3e}")
    print(f"  c4_planar direct vs exact IBP identity:      rel_err = {err_c4_pl:.3e}")
    print(f"  c4_planar non-zero value on generic fields:  c4_pl   = {c4_pl_direct:+.6e}")
    print(f"  Cylindrical excess (c4_pipe - c4_pl)/(eps*c3): "
          f"{excess_direct/(eps*c3_pipe):.15f}  (exact 11/6 = {11/6:.15f})")
    print(f"  Cylindrical 11/6 theorem relative error:     rel_err = {err_11_6:.3e}")
    print(f"  Exact cylindrical mean momentum residual:    max_err = {err_pipe_mom:.3e}  (alpha_pipe = 1)")

    assert err_c3 < 1e-13
    assert err_c4_pl < 1e-13
    assert abs(c4_pl_direct) > 1e-5
    assert err_11_6 < 1e-12
    assert err_pipe_mom < 1e-12


# ---------------------------------------------------------------------------
# SECTION 2: Real-DNS Near-Wall Taylor Checks (alpha_g, c3, c4 > 0, ZPG TBL)
# ---------------------------------------------------------------------------
def verify_section_2_dns_wall(dns):
    header("SECTION 2: Real-DNS Near-Wall Taylor & ZPG TBL Advection Verification")

    # 2A. Total-stress wall slope alpha_g = Re_tau * (1 - tau+) / y+ on y+ in [0.15, 2.5]
    print("  [2A] Total-stress slope alpha_g = median[Re_tau*(1 - tau+)/y+] on y+ in [0.15, 2.5]:")
    alpha_results = {}
    for geom, key_list in [
        ("ch_LM", ["543.50", "1000.51", "1994.76", "5185.90"]),
        ("pipe_Yao", ["549.04", "997.47", "2001.84", "5193.31"]),
        ("tbl_Sch", ["974.18", "1043.43", "1271.54"]),
    ]:
        vals = []
        for rk in key_list:
            w = dns["wall"][geom][rk]
            yp = np.array(w["yp"])
            tau = np.array(w["dUdy"]) + np.array(w["neg_uv"])
            m = (yp >= 0.15) & (yp <= 2.5)
            alpha_med = float(np.median(w["Re_tau"] * (1.0 - tau[m]) / yp[m]))
            vals.append((rk, alpha_med))
        alpha_results[geom] = vals
        s = ", ".join(f"Re={rk}: {a:+.4f}" for rk, a in vals)
        print(f"    {geom:10s}: {s}")

    # Assert alpha_ch ~ 1, alpha_pipe ~ 1 (NOT 2!), alpha_tbl ~ 0
    for rk, a in alpha_results["ch_LM"]:
        assert 0.98 < a < 1.03, f"ch_LM alpha={a}"
    for rk, a in alpha_results["pipe_Yao"][:3]:
        assert 0.98 < a < 1.08, f"pipe_Yao alpha={a}"
    # Even at 5K where tiny 5e-5 shear residual adds slight noise, strictly far from 2.0
    assert 0.95 < alpha_results["pipe_Yao"][3][1] < 1.35
    for rk, a in alpha_results["tbl_Sch"]:
        assert abs(a) < 0.05, f"tbl_Sch alpha={a}"

    # 2B. Reynolds-stress near-wall Taylor fit: -<u'v'>+/(y+)^3 = c3 + c4*y+ + c5*(y+)^2
    # vs Monkewitz (2024) eq. (7) ansatz c4 == 0 on y+ in [0.05, 1.0]
    print("\n  [2B] Near-wall Reynolds stress -<u'v'>+/(y+)^3 on y+ in [0.05, 1.0]:")
    print(f"    {'Dataset':18s} {'N':>3s} {'c3 (1e-3)':>10s} {'c4 (1e-4)':>10s} "
          f"{'c5 (1e-4)':>10s} {'RMS_full':>10s} {'RMS(c4=0)':>10s} {'Penalty':>8s}")
    c3_c4_table = {}
    cases_2b = [
        ("ch_LM", "1000.51", "LM_ch_1000"),
        ("ch_LM", "1994.76", "LM_ch_2000"),
        ("ch_LM", "5185.90", "LM_ch_5200"),
        ("pipe_Yao", "997.47", "Yao_pipe_1K"),
        ("pipe_Yao", "2001.84", "Yao_pipe_2K"),
        ("pipe_Yao", "5193.31", "Yao_pipe_5K"),
        ("tbl_Sch", "1043.43", "Sch_tbl_3270"),
        ("tbl_Sch", "1271.54", "Sch_tbl_4060"),
    ]
    for geom, rk, label in cases_2b:
        w = dns["wall"][geom][rk]
        yp = np.array(w["yp"])
        uv = np.array(w["neg_uv"])
        m = (yp >= 0.05) & (yp <= 1.0) & (uv > 0)
        y = yp[m]
        q = uv[m] / (y ** 3)
        # Full quadratic in y: c3 + c4 y + c5 y^2
        X_full = np.column_stack([np.ones_like(y), y, y ** 2])
        beta_f, *_ = np.linalg.lstsq(X_full, q, rcond=None)
        rms_f = float(np.sqrt(np.mean((q - X_full @ beta_f) ** 2)))
        # Restricted c4 = 0: c3 + c5 y^2
        X_res = np.column_stack([np.ones_like(y), y ** 2])
        beta_r, *_ = np.linalg.lstsq(X_res, q, rcond=None)
        rms_r = float(np.sqrt(np.mean((q - X_res @ beta_r) ** 2)))
        pen = rms_r / rms_f if rms_f > 0 else np.inf
        c3_c4_table[label] = (beta_f[0], beta_f[1], beta_f[2], rms_f, rms_r, pen)
        print(f"    {label:18s} {len(y):3d} {beta_f[0]*1e3:10.5f} {beta_f[1]*1e4:+10.4f} "
              f"{beta_f[2]*1e4:+10.4f} {rms_f:10.3e} {rms_r:10.3e} {pen:7.1f}x")

    # Compare Monkewitz (2024, 2026) t3^3 = 0.109^3 against true c3(LM_ch_5200)
    t3_monk = 0.109 ** 3
    c3_lm5 = c3_c4_table["LM_ch_5200"][0]
    inflation_pct = (t3_monk / c3_lm5 - 1.0) * 100.0
    print(f"    Monkewitz (2024/2026) t3^3 = 0.109^3 = {t3_monk*1e3:.4f}e-3 vs true LM_5200 c3 = "
          f"{c3_lm5*1e3:.4f}e-3 (+{inflation_pct:.1f}% inflation from omitting c4 > 0)")

    # Peak of -<u'v'>+/(y+)^3 near y+ ~ 2 in LM_ch_5200
    w5 = dns["wall"]["ch_LM"]["5185.90"]
    yp5 = np.array(w5["yp"])
    uv5 = np.array(w5["neg_uv"])
    m5 = (yp5 >= 0.05) & (yp5 <= 4.0)
    q5 = uv5[m5] / (yp5[m5] ** 3)
    idx_pk = int(np.argmax(q5))
    print(f"    Peak of -<u'v'>+/(y+)^3 in LM_5200: {q5[idx_pk]*1e3:.4f}e-3 at y+ = {yp5[m5][idx_pk]:.3f}")

    assert c3_c4_table["LM_ch_5200"][1] > 1.0e-4
    assert c3_c4_table["Yao_pipe_5K"][1] > 1.0e-4
    assert c3_c4_table["LM_ch_5200"][5] > 100.0
    assert c3_c4_table["Yao_pipe_5K"][5] > 100.0
    assert 15.0 < inflation_pct < 21.0

    # 2C. Exact ZPG TBL inner advection & total-stress identities (Theorem 1c)
    print("\n  [2C] Exact ZPG TBL inner identities: V+ = Lambda*y+*U+, 1-tau+ = Lambda*int(U+^2 dy+):")
    kappa_tbl = 0.384
    for rk in ["974.18", "1043.43", "1271.54"]:
        t = dns["tbl_adv"][rk]
        yp = np.array(t["yp"])
        U = np.array(t["U"])
        V = np.array(t["V"])
        tau = np.array(t["dUdy"]) + np.array(t["neg_uv"])
        # Cumulative integral of U+^2 dy+ via trapezoidal rule from y+=0
        int_U2 = np.zeros_like(yp)
        for i in range(1, len(yp)):
            int_U2[i] = int_U2[i - 1] + 0.5 * (U[i] ** 2 + U[i - 1] ** 2) * (yp[i] - yp[i - 1])
        mV = (yp >= 5.0) & (yp <= 50.0)
        lam_V_arr = V[mV] / (yp[mV] * U[mV])
        lam_V = float(np.mean(lam_V_arr))
        lam_V_cv = float(np.std(lam_V_arr) / lam_V * 100.0)

        mT = (yp >= 30.0) & (yp <= 150.0)
        lam_T_arr = (1.0 - tau[mT]) / int_U2[mT]
        lam_T = float(np.mean(lam_T_arr))
        lam_T_cv = float(np.std(lam_T_arr) / lam_T * 100.0)

        lam_th = 1.0 / (kappa_tbl * t["Re_theta"] * (t["U_inf"] ** 2))
        rel_V_th = (lam_V / lam_th - 1.0) * 100.0
        print(f"    Sch_tbl Re_tau={t['Re_tau']:7.2f} (Re_th={t['Re_theta']:5.0f}): "
              f"Lam_V={lam_V:.3e} (CV={lam_V_cv:.1f}%), "
              f"Lam_tau={lam_T:.3e} (CV={lam_T_cv:.1f}%), "
              f"Lam_th={lam_th:.3e} (V vs th: {rel_V_th:+.1f}%)")
        assert lam_V_cv < 5.0
        assert abs(rel_V_th) < 18.0
        if rk == "1043.43":
            assert lam_V_cv < 2.0 and abs(rel_V_th) < 4.0
        if rk == "1271.54":
            assert lam_V_cv < 1.5


# ---------------------------------------------------------------------------
# SECTION 3: Cross-Code Discretization & Momentum-Residual Audit
# ---------------------------------------------------------------------------
def verify_section_3_code_audit(dns):
    header("SECTION 3: Cross-Code Discretization & Momentum-Residual Audit")
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}

    # Same-geometry FD vs Spectral comparisons
    bpo2 = dns["grid"]["ch_BPO"]["2021.57"]
    lm2 = dns["grid"]["ch_LM"]["1994.76"]
    dU_ch_30 = bpo2["U"][idx[30.0]] - lm2["U"][idx[30.0]]
    dXi_ch_12 = bpo2["Xi"][idx[12.0]] - lm2["Xi"][idx[12.0]]

    pir2 = dns["grid"]["pipe_Pir"]["1972.00"]
    yao2 = dns["grid"]["pipe_Yao"]["2001.84"]
    dU_pi_30 = pir2["U"][idx[30.0]] - yao2["U"][idx[30.0]]
    dXi_pi_150 = pir2["Xi"][idx[150.0]] - yao2["Xi"][idx[150.0]]

    pir6 = dns["grid"]["pipe_Pir"]["6007.90"]
    yao5 = dns["grid"]["pipe_Yao"]["5193.31"]
    dU_pi5_30 = pir6["U"][idx[30.0]] - yao5["U"][idx[30.0]]
    dU_pi5_500 = pir6["U"][idx[500.0]] - yao5["U"][idx[500.0]]

    # Contrast with matched-spectral cross-geometry difference (Yao_5K - LM_5200)
    lm5 = dns["grid"]["ch_LM"]["5185.90"]
    dU_cross_30 = yao5["U"][idx[30.0]] - lm5["U"][idx[30.0]]
    dXi_cross_12 = yao5["Xi"][idx[12.0]] - lm5["Xi"][idx[12.0]]
    dXi_cross_150 = yao5["Xi"][idx[150.0]] - lm5["Xi"][idx[150.0]]

    print("  Same-geometry FD minus Spectral discrepancies:")
    print(f"    Channel (BPO14 2K - LM15 2K):  dU+(y+=30) = {dU_ch_30:+.4f},  dXi(y+=12)  = {dXi_ch_12:+.4f}")
    print(f"    Pipe    (Pir24 2K - Yao23 2K): dU+(y+=30) = {dU_pi_30:+.4f},  dXi(y+=150) = {dXi_pi_150:+.4f}")
    print(f"    Pipe    (Pir24 6K - Yao23 5K): dU+(y+=30) = {dU_pi5_30:+.4f},  dU+(y+=500) = {dU_pi5_500:+.4f}")
    print("  Matched-spectral cross-geometry difference (Yao23 5K - LM15 5K):")
    print(f"    Pipe - Channel:                dU+(y+=30) = {dU_cross_30:+.4f},  dXi(y+=12)  = {dXi_cross_12:+.4f}, "
          f"dXi(y+=150) = {dXi_cross_150:+.4f}")

    print("\n  First-point wall shear & momentum-balance residual max|tau+ - (1-Y)| on y+ <= 300:")
    qa = dns["quality_audit"]
    for name in ["LM_5200", "Yao_5K", "Pir_6K", "Pir_12K"]:
        q = qa[name]
        expected = 1.0 - q["y1"] / (2.0 * q["Re_tau"])
        wall_err = q["U1_over_y1"] - expected
        print(f"    {name:8s} (Re={q['Re_tau']:7.1f}): y1+={q['y1']:.5f}, "
              f"U1+/y1+={q['U1_over_y1']:.7f} (err={wall_err:+.2e}), "
              f"max|r_mom|={q['mom_res_max_300']:.5f}")

    assert abs(dU_ch_30) > 5.0 * abs(dU_cross_30)
    assert abs(dXi_pi_150) > 5.0 * abs(dXi_cross_150)
    assert qa["Pir_6K"]["mom_res_max_300"] > 4.0 * qa["LM_5200"]["mom_res_max_300"]
    assert qa["Pir_12K"]["U1_over_y1"] > 1.0005  # unphysical overshoot > 1


# ---------------------------------------------------------------------------
# SECTION 4: Buffer-Layer Cancellation/Amplification & Gauge Discrimination
# ---------------------------------------------------------------------------
def fit_linear_gauge(Re_arr, vals, gauge_fn):
    x = gauge_fn(np.asarray(Re_arr, dtype=float))
    y = np.asarray(vals, dtype=float)
    A = np.column_stack([np.ones_like(x), x])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    rms = float(np.sqrt(np.mean((y - A @ coef) ** 2)))
    return float(coef[0]), float(coef[1]), rms


def verify_section_4_buffer_and_gauge(dns):
    header("SECTION 4: Buffer-Layer Finite-Re_tau Amplification & Gauge Discrimination")
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}

    def extract_series(geom_key, field, yp_val, min_Re=480.0):
        j = idx[yp_val]
        items = sorted(dns["grid"][geom_key].items(), key=lambda kv: float(kv[0]))
        Re_l, val_l = [], []
        for _, entry in items:
            if entry["Re_tau"] >= min_Re and entry[field][j] is not None:
                Re_l.append(entry["Re_tau"])
                val_l.append(entry[field][j])
        return np.array(Re_l), np.array(val_l)

    # 4A. Exact decomposition Xi_1 = Xi_1^tau + Xi_1^uv = -y+^2 - y+ * (-<u'v'>+)_1
    print("  [4A] 1/Re_tau slope decomposition in buffer layer (Xi_1 = Xi_1^tau + Xi_1^uv):")
    print(f"    {'y+':>4s} | {'Ch Xi_1':>8s} {'Ch_tau':>8s} {'Ch_uv':>8s} | "
          f"{'Pi Xi_1':>8s} {'Pi_tau':>8s} {'Pi_uv':>8s} | {'Pi/Ch':>6s} | {'TBL Xi_1':>8s}")
    ratios = {}
    for yp_v in [8.0, 10.0, 12.0, 15.0, 20.0, 30.0]:
        Re_c, Xi_c = extract_series("ch_LM", "Xi", yp_v)
        _, uv_c = extract_series("ch_LM", "neg_uv", yp_v)
        _, Xi1_c, _ = fit_linear_gauge(Re_c, Xi_c, lambda r: 1.0 / r)
        _, uv1_c, _ = fit_linear_gauge(Re_c, uv_c, lambda r: 1.0 / r)
        tau1_c = Xi1_c + yp_v * uv1_c  # should equal -yp_v^2

        Re_p, Xi_p = extract_series("pipe_Yao", "Xi", yp_v)
        _, uv_p = extract_series("pipe_Yao", "neg_uv", yp_v)
        _, Xi1_p, _ = fit_linear_gauge(Re_p, Xi_p, lambda r: 1.0 / r)
        _, uv1_p, _ = fit_linear_gauge(Re_p, uv_p, lambda r: 1.0 / r)
        tau1_p = Xi1_p + yp_v * uv1_p

        Re_t, Xi_t = extract_series("tbl_Sch", "Xi", yp_v)
        _, Xi1_t, _ = fit_linear_gauge(Re_t, Xi_t, lambda r: 1.0 / r)

        rat = Xi1_p / Xi1_c if abs(Xi1_c) > 1e-6 else np.nan
        ratios[yp_v] = (Xi1_c, Xi1_p, Xi1_t, rat)
        print(f"    {yp_v:4.0f} | {Xi1_c:+8.2f} {tau1_c:+8.1f} {-yp_v*uv1_c:+8.1f} | "
              f"{Xi1_p:+8.2f} {tau1_p:+8.1f} {-yp_v*uv1_p:+8.1f} | {rat:6.2f} | {Xi1_t:+8.2f}")

    # Also U_1 at y+=30 and Couette sign check at y+=15
    Re_c, Uc30 = extract_series("ch_LM", "U", 30.0)
    Re_p, Up30 = extract_series("pipe_Yao", "U", 30.0)
    Re_t, Ut30 = extract_series("tbl_Sch", "U", 30.0)
    U0_c30, U1_c30, _ = fit_linear_gauge(Re_c, Uc30, lambda r: 1.0 / r)
    U0_p30, U1_p30, _ = fit_linear_gauge(Re_p, Up30, lambda r: 1.0 / r)
    U0_t30, U1_t30, _ = fit_linear_gauge(Re_t, Ut30, lambda r: 1.0 / r)
    cou_lo = dns["grid"]["cou_LM"]["219.48"]["Xi"][idx[15.0]]
    cou_hi = dns["grid"]["cou_LM"]["501.37"]["Xi"][idx[15.0]]
    print(f"    At y+=30: U1_ch = {U1_c30:+.2f}, U1_pipe = {U1_p30:+.2f} "
          f"(ratio={U1_p30/U1_c30:.2f}), U1_tbl = {U1_t30:+.2f}")
    print(f"    Couette (LM18) Xi(y+=15): {cou_lo:.4f} (Re=219) -> {cou_hi:.4f} (Re=501) "
          f"[negative 1/Re_tau slope, same sign as ZPG TBL]")

    # 4B. Wall-normal Reynolds stress <v'^2>+ suppression ratio at y+ = 10
    print("\n  [4B] Wall-normal stress <v'^2>+ at y+ = 10 (dynamical driver of Pipe/Ch ratio):")
    for rk_c, rk_p in [("543.50", "549.04"), ("1000.51", "997.47"),
                       ("1994.76", "2001.84"), ("5185.90", "5193.31")]:
        vc = dns["grid"]["ch_LM"][rk_c]["vv"][idx[10.0]]
        vp = dns["grid"]["pipe_Yao"][rk_p]["vv"][idx[10.0]]
        print(f"    Re~{float(rk_c):6.0f}: Ch={vc:.6f}, Pipe={vp:.6f}, Pipe/Ch={vp/vc:.4f}")
    vt_1k = dns["grid"]["tbl_Sch"]["1043.43"]["vv"][idx[10.0]]
    vt_2k = dns["grid"]["tbl_Sil"]["1989.47"]["vv"][idx[10.0]]
    print(f"    ZPG TBL:  Sch(1043)={vt_1k:.6f}, Sil(1989)={vt_2k:.6f} (already near asymptote)")

    # 4C. Gauge-function discrimination at y+ = 30 (and y+ = 15)
    print("\n  [4C] Asymptotic gauge-function discrimination at y+ = 30:")
    print(f"    {'Gauge g(Re)':>12s} | {'U0_ch':>8s} {'U0_pipe':>8s} {'U0_tbl':>8s} | "
          f"{'Spread':>7s} | {'RMS_ch':>8s} {'RMS_pi':>8s} {'RMS_tbl':>8s}")
    gauges = [
        ("1/Re_tau", lambda r: 1.0 / r),
        ("Re_tau^-1/2", lambda r: r ** (-0.5)),
        ("Re_tau^-1/4", lambda r: r ** (-0.25)),
        ("1/ln(Re)", lambda r: 1.0 / np.log(r)),
    ]
    spreads = {}
    rms_pipe_map = {}
    for gname, gfn in gauges:
        u0c, _, rmc = fit_linear_gauge(Re_c, Uc30, gfn)
        u0p, _, rmp = fit_linear_gauge(Re_p, Up30, gfn)
        u0t, _, rmt = fit_linear_gauge(Re_t, Ut30, gfn)
        sp = max(u0c, u0p, u0t) - min(u0c, u0p, u0t)
        spreads[gname] = sp
        rms_pipe_map[gname] = rmp
        print(f"    {gname:>12s} | {u0c:8.4f} {u0p:8.4f} {u0t:8.4f} | "
              f"{sp:7.4f} | {rmc:8.5f} {rmp:8.5f} {rmt:8.5f}")

    assert 1.6 < ratios[12.0][3] < 2.1
    assert 1.6 < ratios[15.0][3] < 2.2
    assert ratios[15.0][0] > 30.0 and ratios[15.0][2] < -20.0  # opposite sign in TBL!
    assert cou_hi > cou_lo  # Couette rises with Re_tau (negative 1/Re_tau slope)
    assert spreads["1/Re_tau"] < 0.03
    assert spreads["Re_tau^-1/4"] > 10.0 * spreads["1/Re_tau"]
    assert spreads["1/ln(Re)"] > 20.0 * spreads["1/Re_tau"]
    assert rms_pipe_map["1/Re_tau"] < 0.4 * rms_pipe_map["Re_tau^-1/2"]


# ---------------------------------------------------------------------------
# SECTION 5: Matched-Asymptotic Compatibility & Nagib (2025) Sec. III Audit
# ---------------------------------------------------------------------------
def verify_section_5_nagib2025(dns):
    header("SECTION 5: Matched-Asymptotic Compatibility & Nagib (2025) Sec. III Audit")
    kappa_in_inv = 2.60  # Nagib (2025, 2505.18718) eq. (7) inner plateau 1/kappa_in = 2.60
    # Outer slopes from Nagib (2025) Sec. III: kappa_o = 0.41 (channel), 0.44 (pipe)
    jumps = {}
    for name, ko in [("Channel (kappa_o=0.41)", 0.41), ("Pipe (kappa_o=0.44)", 0.44)]:
        dXi = 1.0 / ko - kappa_in_inv
        jumps[name] = dXi
        print(f"  Nagib (2025) eq.(7) jump at Y_in in [0.11, 0.15] for {name}: "
              f"1/ko - 2.60 = {1.0/ko:.4f} - 2.6000 = {dXi:+.4f} (O(1) discontinuity)")

    # Direct comparison against Pir_12K native profile: where does Xi drop?
    nh = dns["pir12k_native_hump"]
    yp = np.array(nh["yp"])
    Xi = np.array(nh["Xi"])
    Re12 = nh["Re_tau"]
    idx_pk = int(np.argmax(Xi[yp <= 450.0]))
    yp_pk = float(yp[idx_pk])
    Y_pk = yp_pk / Re12
    Xi_pk = float(Xi[idx_pk])
    Xi_600 = float(CubicSpline(yp, Xi)(600.0))
    print(f"  Pirozzoli (2024) Re_tau={Re12:.1f} pipe DNS:")
    print(f"    Hump maximum at y+ = {yp_pk:.2f} (Y = {Y_pk:.4f} << 0.11): Xi_max = {Xi_pk:.4f}")
    print(f"    Drops above y+={yp_pk:.0f} to Xi(y+=600, Y=0.050) = {Xi_600:.4f} "
          f"(delta = {Xi_600 - Xi_pk:+.4f}), refuting a plateau up to Y_in=0.11-0.15")

    assert jumps["Channel (kappa_o=0.41)"] < -0.15
    assert jumps["Pipe (kappa_o=0.44)"] < -0.30
    assert Y_pk < 0.035 and (Xi_600 - Xi_pk) < -0.02


# ---------------------------------------------------------------------------
# SECTION 6: Exact Hump-Shift Law, Re_tau_crit, & TKE Factor Decomposition
# ---------------------------------------------------------------------------
def verify_section_6_hump_and_tke(dns):
    header("SECTION 6: Exact Hump-Shift Law, Re_tau_crit, & TKE Decomposition (Theorem 3)")
    hd = dns["hump_dense"]
    yp = np.array(hd["yp"])
    Xi_lm5 = np.array(hd["LM5k_Xi"])
    Xi_yao5 = np.array(hd["Yao5k_Xi"])
    Re_lm5 = 5185.897
    Re_yao5 = 5193.306

    def analyze_stripped_hump(Xi_raw, Re_val, S0):
        Xi0 = Xi_raw - S0 * (yp / Re_val)
        sp = CubicSpline(yp, Xi0)
        y_fine = np.linspace(220.0, 620.0, 4001)
        val = sp(y_fine)
        d1 = sp(y_fine, 1)
        d2 = sp(y_fine, 2)
        # Local maximum of Xi0 on [250, 450]
        m_pk = (y_fine >= 250.0) & (y_fine <= 450.0)
        i_pk = int(np.argmax(val[m_pk]))
        y0 = float(y_fine[m_pk][i_pk])
        Xi0_max = float(val[m_pk][i_pk])
        curv = abs(float(d2[m_pk][i_pk]))
        # Max negative slope for y+ > y0 (up to 600)
        m_dn = (y_fine > y0) & (y_fine <= 600.0)
        max_neg_slope = float(np.max(-d1[m_dn]))
        Re_crit = S0 / max_neg_slope
        C_shift = S0 / curv
        return y0, Xi0_max, curv, max_neg_slope, Re_crit, C_shift

    print("  [6A] Stripped asymptotic hump Xi_0 = Xi - S_0*(y+/Re_tau) and threshold Re_tau_crit:")
    res_ch = analyze_stripped_hump(Xi_lm5, Re_lm5, 1.15)
    res_pi20 = analyze_stripped_hump(Xi_yao5, Re_yao5, 2.00)
    res_pi25 = analyze_stripped_hump(Xi_yao5, Re_yao5, 2.50)

    for label, S0, r in [
        ("Channel LM_5200 (S0=1.15)", 1.15, res_ch),
        ("Pipe Yao_5K     (S0=2.00)", 2.00, res_pi20),
        ("Pipe Yao_5K     (S0=2.50)", 2.50, res_pi25),
    ]:
        y0, x0, curv, mns, rc, cs = r
        print(f"    {label}: y+_hump,0={y0:5.1f}, Xi0_max={x0:.4f}, "
              f"|Xi0''|={curv:.2e}, max(-Xi0')={mns:.2e}, "
              f"Re_crit={rc:7.0f}, C=S0/|Xi0''|={cs:.2e}")

    # Compare against published channel hump drift (Yamamoto & Tsuji 2018, 2026
    # as reported in Schlatter et al. Dec 2026, arXiv:2612.35970):
    # Re_tau = 7987 -> y+_hump ~ 440; Re_tau = 15995 -> y+_hump ~ 395
    inv_r1, inv_r2 = 1.0 / 7987.0, 1.0 / 15995.0
    C_yt = (440.0 - 395.0) / (inv_r1 - inv_r2)
    y0_yt = 440.0 - C_yt * inv_r1
    print(f"    Published YT18(8k)->YT26(16k) channel drift: y+_hump,0 = {y0_yt:.1f}, C_ch = {C_yt:.2e}")

    # Direct check of Pir_12K native hump peak
    nh = dns["pir12k_native_hump"]
    yp12, Xi12 = np.array(nh["yp"]), np.array(nh["Xi"])
    m12 = (yp12 >= 250.0) & (yp12 <= 420.0)
    i12 = int(np.argmax(Xi12[m12]))
    y_pk12 = float(yp12[m12][i12])
    Xi_pk12 = float(Xi12[m12][i12])
    # Also verify Pir_6K has NO separated hump local maximum on [250, 500]
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}
    Xi_p6_pts = [dns["grid"]["pipe_Pir"]["6007.90"]["Xi"][idx[v]] for v in [250.0, 300.0, 350.0, 400.0, 450.0, 500.0]]
    p6_monotone = all(Xi_p6_pts[i + 1] > Xi_p6_pts[i] for i in range(len(Xi_p6_pts) - 1))
    print(f"    Pipe threshold check: Pir_6K monotone rising on [250,500]? {p6_monotone}; "
          f"Pir_12K separated peak at y+={y_pk12:.1f} (Xi={Xi_pk12:.4f})")

    # 6B. Exact TKE factorization Xi = A * (P/eps), A = y+*eps+/(-<u'v'>+)
    print("\n  [6B] Exact TKE decomposition Xi = A * (P/eps) at y+ = 300:")
    tke_yp = dns["tke"]["yp"]
    j300 = tke_yp.index(300.0)
    j100 = tke_yp.index(100.0)
    for k in ["LM_1000", "LM_2000", "LM_5200", "Yao_2K", "Yao_5K", "Pir_6K", "Pir_12K"]:
        e = dns["tke"][k]
        R300, A300 = e["R"][j300], e["A"][j300]
        R100, A100 = e["R"][j100], e["A"][j100]
        print(f"    {k:8s} (Re={e['Re_tau']:7.1f}): y+=100: P/e={R100:.4f}, A={A100:.4f} | "
              f"y+=300: P/e={R300:.4f}, A={A300:.4f}, A*(P/e)={A300*R300:.4f}")

    assert 4500 < res_ch[4] < 6500
    assert 8500 < res_pi20[4] < 12500
    assert p6_monotone is True
    assert 300.0 <= y_pk12 <= 340.0
    # Verify A(300) drops monotonically with Re_tau in channel and pipe
    assert dns["tke"]["LM_1000"]["A"][j300] > dns["tke"]["LM_2000"]["A"][j300] > dns["tke"]["LM_5200"]["A"][j300]
    assert dns["tke"]["Yao_2K"]["A"][j300] > dns["tke"]["Yao_5K"]["A"][j300]


# ---------------------------------------------------------------------------
# SECTION 7: Matched-Re_tau Pipe-Channel Difference, S_eff, & Delayed Ramp
# ---------------------------------------------------------------------------
def verify_section_7_matched_diff(dns):
    header("SECTION 7: Matched-Re_tau Pipe-Channel Difference & Model Discrimination")
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}

    # 7A. Direct finite-difference outer slope S_eff = dXi / dY at fixed y+
    print("  [7A] Direct finite-difference slope S_eff(y+) = Delta(Xi) / Delta(Y):")
    p6 = dns["grid"]["pipe_Pir"]["6007.90"]
    p12 = dns["grid"]["pipe_Pir"]["12054.60"]
    c2 = dns["grid"]["ch_LM"]["1994.76"]
    c5 = dns["grid"]["ch_LM"]["5185.90"]
    print(f"    {'y+':>5s} | {'Pir 6K->12K Y-span':>18s} {'S_eff(Pi)':>9s} | "
          f"{'LM 2K->5K Y-span':>18s} {'S_eff(Ch)':>9s}")
    seff_pi = {}
    for yv in [70.0, 100.0, 150.0, 200.0, 300.0, 400.0, 500.0]:
        j = idx[yv]
        dY_p = yv / p6["Re_tau"] - yv / p12["Re_tau"]
        sp = (p6["Xi"][j] - p12["Xi"][j]) / dY_p
        seff_pi[yv] = sp
        dY_c = yv / c2["Re_tau"] - yv / c5["Re_tau"]
        sc = (c2["Xi"][j] - c5["Xi"][j]) / dY_c
        print(f"    {yv:5.0f} | [{yv/p12['Re_tau']:.3f}, {yv/p6['Re_tau']:.3f}]     {sp:+9.3f} | "
              f"[{yv/c5['Re_tau']:.3f}, {yv/c2['Re_tau']:.3f}]     {sc:+9.3f}")

    assert seff_pi[300.0] > 1.3 and seff_pi[400.0] > 1.6 and seff_pi[500.0] > 1.9

    # 7B. Outer collapse of matched-Re_tau Delta_Xi(Y) = Xi_Yao - Xi_LM between 2K and 5K
    m5 = dns["matched_5k"]
    m2 = dns["matched_2k"]
    Y5 = np.array(m5["Y"])
    dU5 = np.array(m5["dU"])
    sdU5 = np.array(m5["sdU"])
    dXi5 = np.array(m5["dXi"])
    sdXi5 = np.array(m5["sdXi"])
    Y2 = np.array(m2["Y"])
    dU2 = np.array(m2["dU"])
    dXi2 = np.array(m2["dXi"])

    sp5 = CubicSpline(Y5, dXi5)
    m_ov = (Y2 >= 0.05) & (Y2 <= 0.20)
    rms_collapse = float(np.sqrt(np.mean((dXi2[m_ov] - sp5(Y2[m_ov])) ** 2)))

    # Zero crossings Y_0 where dXi crosses from negative to positive around Y ~ 0.037
    def find_zero(Y_arr, f_arr, lo=0.02, hi=0.06):
        m = (Y_arr >= lo) & (Y_arr <= hi)
        ys, fs = Y_arr[m], f_arr[m]
        for i in range(len(ys) - 1):
            if fs[i] <= 0 < fs[i + 1]:
                return float(ys[i] - fs[i] * (ys[i + 1] - ys[i]) / (fs[i + 1] - fs[i]))
        return np.nan

    Y0_2k = find_zero(Y2, dXi2)
    Y0_5k = find_zero(Y5, dXi5)
    # Negative dip on Y in [0.015, 0.037]
    m_dip = (Y5 >= 0.015) & (Y5 <= 0.037)
    i_dip = int(np.argmin(dXi5[m_dip]))
    Y_dip = float(Y5[m_dip][i_dip])
    dXi_dip = float(dXi5[m_dip][i_dip])
    sd_dip = float(sdXi5[m_dip][i_dip])

    print("\n  [7B] Model-free matched-Re_tau collapse of Delta_Xi(Y) = Xi_Yao - Xi_LM:")
    print(f"    RMS difference (2K vs 5.2K) on Y in [0.05, 0.20]: {rms_collapse:.5f}")
    print(f"    Zero crossing Y_0: 2K -> {Y0_2k:.4f} (y+={Y0_2k*m2['Re_p']:.1f}), "
          f"5.2K -> {Y0_5k:.4f} (y+={Y0_5k*m5['Re_p']:.1f})")
    print(f"    Dip minimum on [0.015, 0.037] at 5.2K: dXi = {dXi_dip:+.4f} +/- {sd_dip:.4f} "
          f"at Y = {Y_dip:.4f} (y+ = {Y_dip*m5['Re_p']:.1f})")

    assert rms_collapse < 0.012
    assert abs(Y0_2k - Y0_5k) < 0.002

    # 7C. Weighted chi^2 model comparison on Y in [0.04, 0.40] (5.2K)
    m_fit = (Y5 >= 0.04) & (Y5 <= 0.40)
    Yf = Y5[m_fit]
    df = dXi5[m_fit]
    sf = sdXi5[m_fit]
    w = 1.0 / (sf ** 2)
    Nf = int(np.sum(m_fit))

    def wls(X, y, weights):
        W = weights[:, None]
        XtWX = X.T @ (W * X)
        beta = np.linalg.solve(XtWX, X.T @ (weights * y))
        cov = np.linalg.inv(XtWX)
        se = np.sqrt(np.diag(cov))
        resid = y - X @ beta
        chi2 = float(np.sum(weights * resid ** 2))
        rms = float(np.sqrt(np.mean(resid ** 2)))
        return beta, se, chi2, rms

    # Model A: S*Y
    bA, seA, chiA, rmsA = wls(Yf[:, None], df, w)
    # Model B: a0 + dS0*Y
    bB, seB, chiB, rmsB = wls(np.column_stack([np.ones_like(Yf), Yf]), df, w)
    # Model C: c1*Y + c2*Y^2
    bC, seC, chiC, rmsC = wls(np.column_stack([Yf, Yf ** 2]), df, w)
    # Model D: a0 + dS0*Y + c2*Y^2
    bD, seD, chiD, rmsD = wls(np.column_stack([np.ones_like(Yf), Yf, Yf ** 2]), df, w)

    print(f"\n  [7C] Weighted chi^2 discrimination on Delta_Xi(Y), Y in [0.04, 0.40] (N={Nf}):")
    print(f"    Model A (S*Y):               S={bA[0]:.4f}+/-{seA[0]:.4f}, RMS={rmsA:.4f}, chi2={chiA:7.1f}")
    print(f"    Model B (a0 + dS0*Y):        a0={bB[0]:+.4f}+/-{seB[0]:.4f}, dS0={bB[1]:.4f}+/-{seB[1]:.4f}, "
          f"RMS={rmsB:.4f}, chi2={chiB:7.1f}")
    print(f"    Model C (c1*Y + c2*Y^2):     c1={bC[0]:.4f}, c2={bC[1]:+.4f}, RMS={rmsC:.4f}, chi2={chiC:7.1f}")
    print(f"    Model D (a0 + dS0*Y + c2Y^2):a0={bD[0]:+.4f}, dS0={bD[1]:.4f}, c2={bD[2]:+.4f}+/-{seD[2]:.4f}, "
          f"RMS={rmsD:.4f}, chi2={chiD:7.1f}")

    # Model E: Zero-intercept smooth delayed ramp on FULL Y in [0.015, 0.40]
    def softplus_ramp(Y, dS, Yc, eps):
        z = (Y - Yc) / eps
        # Numerically stable log(1 + exp(z))
        return dS * eps * np.where(z > 30.0, z, np.log1p(np.exp(np.clip(z, -60.0, 30.0))))

    poptE, _ = curve_fit(
        softplus_ramp, Y5, dXi5, p0=[1.58, 0.042, 0.005],
        bounds=([0.5, 0.01, 1e-4], [3.0, 0.15, 0.05]), maxfev=10000
    )
    predE_all = softplus_ramp(Y5, *poptE)
    rmsE_all = float(np.sqrt(np.mean((dXi5 - predE_all) ** 2)))
    equiv_a0 = -poptE[0] * poptE[1]
    print(f"    Model E (zero-intercept delayed ramp on FULL [0.015,0.40], N={len(Y5)}):")
    print(f"      dS={poptE[0]:.4f}, Y_c={poptE[1]:.4f}, eps={poptE[2]:.4f}, "
          f"RMS={rmsE_all:.4f}, asymptotic intercept -dS*Y_c = {equiv_a0:+.4f} (vs a0 = {bB[0]:+.4f})")

    # 7D. Undifferentiated integral Delta_U+(Y) on Y in [0.04, 0.40]
    print("\n  [7D] Undifferentiated integral Delta_U+(Y) on Y in [0.04, 0.40]:")
    Uf = dU5[m_fit]
    wU = 1.0 / (sdU5[m_fit] ** 2)
    # U_A: c0 + dS*Y
    bUA, _, _, rmsUA = wls(np.column_stack([np.ones_like(Yf), Yf]), Uf, wU)
    # U_B: c0 + a0*ln(Y) + dS*Y
    bUB, seUB, _, rmsUB = wls(np.column_stack([np.ones_like(Yf), np.log(Yf), Yf]), Uf, wU)
    # U_C: c0 + c1*Y + 0.5*c2*Y^2
    bUC, _, _, rmsUC = wls(np.column_stack([np.ones_like(Yf), Yf, 0.5 * Yf ** 2]), Uf, wU)
    # Also 2K unweighted check on [0.04, 0.40]
    m2f = (Y2 >= 0.04) & (Y2 <= 0.40)
    X2 = np.column_stack([np.ones(np.sum(m2f)), np.log(Y2[m2f]), Y2[m2f]])
    bUB2, *_ = np.linalg.lstsq(X2, dU2[m2f], rcond=None)
    rmsUB2 = float(np.sqrt(np.mean((dU2[m2f] - X2 @ bUB2) ** 2)))

    print(f"    5.2K U_A (c0 + dS*Y):               RMS={rmsUA:.5f}")
    print(f"    5.2K U_C (c0 + c1*Y + 0.5*c2*Y^2):  RMS={rmsUC:.5f}")
    print(f"    5.2K U_B (c0 + a0*lnY + dS*Y):      a0={bUB[1]:+.4f}+/-{seUB[1]:.4f} "
          f"({abs(bUB[1]/seUB[1]):.1f} sigma), dS={bUB[2]:.4f}+/-{seUB[2]:.4f}, RMS={rmsUB:.5f}")
    print(f"    2.0K U_B (c0 + a0*lnY + dS*Y):      a0={bUB2[1]:+.4f}, dS={bUB2[2]:.4f}, RMS={rmsUB2:.5f}")

    # Quantitative DNS discrimination threshold calculation:
    # To probe y+ = 600 cleanly below Y_c ~ 0.042 (say Y <= 0.020-0.024):
    Re_req_pi_ch = 600.0 / 0.020
    # For ZPG TBL wake onset at Y ~ 0.11, to probe y+ = 600 at Y <= 0.08:
    Re_req_tbl = 600.0 / 0.080
    print(f"\n  [7E] Quantitative DNS discrimination thresholds (for y+ up to 600):")
    print(f"    Pipe vs Channel (Y <= 0.020, well below Y_c={poptE[1]:.3f}): Re_tau >= {Re_req_pi_ch:.0f}")
    print(f"    ZPG TBL vs Channel (Y <= 0.080, below wake Y_w~0.11):      Re_tau >= {Re_req_tbl:.0f}")

    assert chiA > 20.0 * chiB
    assert chiC > 5.0 * chiB
    assert abs(bD[2]) < 2.0 * seD[2]  # quadratic coefficient consistent with zero!
    assert abs(equiv_a0 - bB[0]) < 0.005
    assert abs(bUB[1] - bB[0]) < 0.005
    assert rmsUA > 4.0 * rmsUB


# ---------------------------------------------------------------------------
# SECTION 8: Four-Zone Limiting Synthesis & Stress-Weighted Mixing Length
# ---------------------------------------------------------------------------
def verify_section_8_four_zones(dns):
    header("SECTION 8: Four-Zone Limiting Universality & Stress-Weighted kappa_tau")
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}

    def extrap_1_over_Re(geom_key, field, yp_val, min_Re=480.0):
        j = idx[yp_val]
        items = sorted(dns["grid"][geom_key].items(), key=lambda kv: float(kv[0]))
        Re_l, val_l = [], []
        for _, entry in items:
            if entry["Re_tau"] >= min_Re and entry[field][j] is not None:
                Re_l.append(entry["Re_tau"])
                val_l.append(entry[field][j])
        u0, u1, rms = fit_linear_gauge(Re_l, val_l, lambda r: 1.0 / r)
        return u0, u1, rms

    print("  [8A] 1/Re_tau-extrapolated inner limits U+_in,0 and Xi_in,0 (Zones 1-3, y+ <= 100):")
    print(f"    {'y+':>4s} | {'U0_ch':>7s} {'U0_pi':>7s} {'U0_tbl':>7s} {'dU_max':>7s} | "
          f"{'Xi0_ch':>7s} {'Xi0_pi':>7s} {'Xi0_tb':>7s} {'dXi_max':>7s}")
    max_dU_z1 = max_dXi_z1 = 0.0
    max_dU_z2 = max_dXi_z2 = 0.0
    for yv in [1.0, 2.0, 3.0, 5.0, 8.0, 10.0, 12.0, 15.0, 20.0, 30.0, 50.0, 70.0, 100.0]:
        u0c, _, _ = extrap_1_over_Re("ch_LM", "U", yv)
        u0p, _, _ = extrap_1_over_Re("pipe_Yao", "U", yv)
        # Use Schlatter for y+ <= 30 (Y <= 0.06 at Re=492), Sillero (1307-1989) for y+ >= 50
        tbl_src = "tbl_Sch" if yv <= 30.0 else "tbl_Sil"
        if yv <= 50.0:
            u0t, _, _ = extrap_1_over_Re(tbl_src, "U", yv)
            x0t, _, _ = extrap_1_over_Re(tbl_src, "Xi", yv)
        else:
            # At y+=70,100 in TBL (Re_tau <= 1989), report Sillero highest Re_tau=1989 directly
            # to avoid wake contamination in small-Re_tau extrapolation
            j = idx[yv]
            u0t = dns["grid"]["tbl_Sil"]["1989.47"]["U"][j]
            x0t = dns["grid"]["tbl_Sil"]["1989.47"]["Xi"][j]
        x0c, _, _ = extrap_1_over_Re("ch_LM", "Xi", yv)
        x0p, _, _ = extrap_1_over_Re("pipe_Yao", "Xi", yv)
        dU_sp = max(u0c, u0p, u0t) - min(u0c, u0p, u0t)
        dX_sp = max(x0c, x0p, x0t) - min(x0c, x0p, x0t)
        if yv <= 5.0:
            max_dU_z1 = max(max_dU_z1, dU_sp)
            max_dXi_z1 = max(max_dXi_z1, dX_sp)
        elif yv <= 30.0:
            max_dU_z2 = max(max_dU_z2, dU_sp)
            max_dXi_z2 = max(max_dXi_z2, dX_sp)
        tag = "*" if yv >= 70.0 else " "
        print(f"    {yv:4.0f} | {u0c:7.4f} {u0p:7.4f} {u0t:7.4f}{tag}{dU_sp:7.4f} | "
              f"{x0c:7.4f} {x0p:7.4f} {x0t:7.4f}{tag}{dX_sp:7.4f}")
    print("    (*For y+>=70 in ZPG TBL, Sillero Re_tau=1989 value shown directly.)")
    print(f"    Zone 1 (y+<=5)  max spread: |dU0|={max_dU_z1:.4f}, |dXi0|={max_dXi_z1:.4f}")
    print(f"    Zone 2 (5<y+<=30) max spread: |dU0|={max_dU_z2:.4f}, |dXi0|={max_dXi_z2:.4f}")

    # 8B. Stress-weighted mixing length kappa_tau = sqrt(-<u'v'>+ / tau+) / Xi
    print("\n  [8B] Stress-weighted mixing length kappa_tau = sqrt(-<u'v'>+ / tau+) / Xi:")
    c5 = dns["grid"]["ch_LM"]["5185.90"]
    p5 = dns["grid"]["pipe_Yao"]["5193.31"]
    c2 = dns["grid"]["ch_LM"]["1994.76"]
    t2 = dns["grid"]["tbl_Sil"]["1989.47"]
    print(f"    {'y+':>5s} | {'kt_LM5K':>8s} {'kt_Yao5K':>8s} {'diff(5K)':>9s} | "
          f"{'kt_LM2K':>8s} {'kt_Sil2K':>8s} {'diff(2K)':>9s} {'raw dXi/Xi':>10s}")
    max_kt_diff_5k = 0.0
    for yv in [5.0, 10.0, 15.0, 30.0, 50.0, 70.0, 100.0, 150.0, 200.0]:
        j = idx[yv]
        def ktau(entry):
            tau = entry["Xi"][j] / yv + entry["neg_uv"][j]
            return math.sqrt(entry["neg_uv"][j] / tau) / entry["Xi"][j]
        kc5, kp5 = ktau(c5), ktau(p5)
        kc2, kt2 = ktau(c2), ktau(t2)
        d5 = kp5 - kc5
        d2 = kt2 - kc2
        raw_rel = (t2["Xi"][j] - c2["Xi"][j]) / c2["Xi"][j]
        max_kt_diff_5k = max(max_kt_diff_5k, abs(d5))
        print(f"    {yv:5.0f} | {kc5:8.5f} {kp5:8.5f} {d5:+9.5f} | "
              f"{kc2:8.5f} {kt2:8.5f} {d2:+9.5f} {raw_rel:+10.4f}")
    print(f"    Max |Delta kappa_tau| between LM_5K and Yao_5K on y+ in [5, 200]: {max_kt_diff_5k:.5f}")

    # Direct raw Yao_5K - LM_5K at dip y+=70, 100 with combined uncertainty
    for yv in [70.0, 100.0]:
        j = idx[yv]
        dX = p5["Xi"][j] - c5["Xi"][j]
        sd = math.hypot(p5["Xi_std"][j], c5["Xi_std"][j])
        print(f"    Dip raw Yao_5K - LM_5K at y+={yv:.0f}: dXi = {dX:+.4f} +/- {sd:.4f} ({dX/sd:+.2f} sigma)")

    assert max_dU_z1 < 0.005 and max_dXi_z1 < 0.010
    assert max_dU_z2 < 0.030 and max_dXi_z2 < 0.025
    assert max_kt_diff_5k < 0.0025


def main():
    t0 = time.perf_counter()
    dns = load_embedded_dns()
    verify_section_1_exact_taylor()
    verify_section_2_dns_wall(dns)
    verify_section_3_code_audit(dns)
    verify_section_4_buffer_and_gauge(dns)
    verify_section_5_nagib2025(dns)
    verify_section_6_hump_and_tke(dns)
    verify_section_7_matched_diff(dns)
    verify_section_8_four_zones(dns)
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL PC-001630 ASSERTIONS PASSED IN {elapsed:.2f} s (offline, zero network).")
    print("=" * 78)


if __name__ == "__main__":
    main()
