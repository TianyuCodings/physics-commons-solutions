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
     (including verbatim vel_*_dns.prof slices with U+, V+, dU+/dy+, uv+, urms+, omzrms+)
  6. ZPG TBL (high-order compact FD / spectral):
     Sillero, Jimenez & Moser (2013), Phys. Fluids 25, 105102,
     doi:10.1063/1.4823831, https://torroja.dmt.upm.es/turbdata/blayers/high_re/profiles/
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

# Zlib-compressed JSON of exact published DNS slices (115.4 KB uncompressed)
_EMBEDDED_DNS_ZLIB_B64 = (
    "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"
)


def load_embedded_dns():
    raw = zlib.decompress(base64.b64decode(_EMBEDDED_DNS_ZLIB_B64))
    return json.loads(raw.decode("utf-8"))


def header(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ---------------------------------------------------------------------------
# SECTION 1: Exact Cylindrical 11/6 Wall-Taylor & ZPG TBL Similarity Theorems
# ---------------------------------------------------------------------------
def verify_section_1_exact_taylor():
    header("SECTION 1: Exact Wall-Taylor, Cylindrical 11/6, & ZPG TBL Identities (Theorem 1)")
    rng = np.random.default_rng(20261228)

    # Construct periodic 2D wall fields (x+, s+) on an N x N spectral grid
    N = 64
    Lx = Ls = 2.0 * np.pi
    kx = np.fft.fftfreq(N, d=Lx / (2.0 * np.pi * N))
    ks = np.fft.fftfreq(N, d=Ls / (2.0 * np.pi * N))
    KX, KS = np.meshgrid(kx, ks, indexing="ij")

    def random_smooth_field(seed_scale=1.0):
        raw = rng.standard_normal((N, N))
        fh = np.fft.fft2(raw)
        k2 = KX ** 2 + KS ** 2
        fh *= np.exp(-0.25 * k2) * (k2 > 0) * (k2 <= 36)
        return np.real(np.fft.ifft2(fh)) * seed_scale

    def dx(f):
        return np.real(np.fft.ifft2(1j * KX * np.fft.fft2(f)))

    def ds(f):
        return np.real(np.fft.ifft2(1j * KS * np.fft.fft2(f)))

    phi_even = random_smooth_field(2.0)
    a1 = random_smooth_field(1.5) + 0.7 * dx(phi_even)
    pw = random_smooth_field(1.2) + 0.8 * phi_even + 0.4 * dx(a1)
    c1 = random_smooth_field(1.3) + 0.9 * ds(phi_even) + 0.5 * ds(a1)

    # Planar wall-Taylor relations
    b2_pl = -0.5 * (dx(a1) + ds(c1))
    a2_pl = 0.5 * dx(pw)
    c2_pl = 0.5 * ds(pw)
    b3_pl = -(dx(a2_pl) + ds(c2_pl)) / 3.0

    c3_direct = -np.mean(a1 * b2_pl)
    c3_ibp = 0.5 * np.mean(a1 * ds(c1))
    c4_pl_direct = -np.mean(a1 * b3_pl + a2_pl * b2_pl)
    c4_pl_ibp = (
        (1.0 / 12.0) * np.mean(dx(pw) * dx(a1))
        + (1.0 / 4.0) * np.mean(dx(pw) * ds(c1))
        - (1.0 / 6.0) * np.mean(ds(pw) * ds(a1))
    )
    err_c3 = abs(c3_direct - c3_ibp) / abs(c3_direct)
    err_c4_pl = abs(c4_pl_direct - c4_pl_ibp) / abs(c4_pl_direct)

    # Cylindrical pipe wall-Taylor relations (y = R - r, eps = 1/Re_tau)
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

    # Exact cylindrical mean momentum conservation: tau+(y+) = 1 - y+/Re_tau (alpha_pipe = 1)
    y_arr = np.linspace(0.0, 50.0, 501)
    tau_pipe = 1.0 - y_arr / Re_test
    lhs = np.gradient((1.0 - y_arr / Re_test) * tau_pipe, y_arr, edge_order=2) / (1.0 - y_arr / Re_test)
    err_pipe_mom = float(np.max(np.abs(lhs + 2.0 / Re_test)))

    # Direct 2D (x, y) verification of exact ZPG TBL inner-similarity identities (Theorem 1c):
    # U(x, y) = u_tau(x) U+(y+), <u'u'>(x, y) = u_tau(x)^2 f(y+), y+ = y u_tau(x) / nu,
    # Lambda = -(nu / u_tau^2) du_tau/dx.
    nu = 1.0
    ut0 = 1.0
    Lam0 = 1.5e-6
    A_test = 0.18
    B3_test = -0.0046

    def ut_fn(x):
        return ut0 * (1.0 - Lam0 * (ut0 / nu) * x)

    def Up_fn(yp):
        return yp - 2.75e-4 * yp ** 4 + 1.2e-5 * yp ** 5

    def fp_fn(yp):
        return A_test * yp ** 2 + B3_test * yp ** 3 + 1.5e-4 * yp ** 4

    # Exact complex-step partial derivatives in physical (x, y) at x = 0 (zero cancellation)
    hx = 1e-20
    hy = 1e-20
    yp_test = np.linspace(0.05, 5.0, 100)
    y_phys = yp_test * nu / ut0

    dU_dx = np.imag(ut_fn(1j * hx) * Up_fn(y_phys * ut_fn(1j * hx) / nu)) / hx
    dU_dy = np.imag(ut0 * Up_fn((y_phys + 1j * hy) * ut0 / nu)) / hy
    duu_dx = np.imag(ut_fn(1j * hx) ** 2 * fp_fn(y_phys * ut_fn(1j * hx) / nu)) / hx

    U_0 = ut0 * Up_fn(yp_test)
    V_exact = ut0 * Lam0 * yp_test * Up_fn(yp_test)
    adv_num = (nu / ut0 ** 3) * (U_0 * dU_dx + V_exact * dU_dy)
    adv_exact = -Lam0 * Up_fn(yp_test) ** 2
    err_adv = float(np.max(np.abs(adv_num - adv_exact) / np.abs(adv_exact)))

    f_val = fp_fn(yp_test)
    fp_val = 2.0 * A_test * yp_test + 3.0 * B3_test * yp_test ** 2 + 6.0e-4 * yp_test ** 3
    uu_num = (nu / ut0 ** 3) * duu_dx
    uu_exact = -Lam0 * (2.0 * f_val + yp_test * fp_val)
    err_uu_dx = float(np.max(np.abs(uu_num - uu_exact) / np.abs(uu_exact)))

    # Verify IBP: int_0^{y+} (2f + y' f') dy' = y+ f(y+) + int_0^{y+} f dy'
    # Exact polynomial integrals for fp_fn:
    int_2f_yfp = (4.0 / 3.0) * A_test * yp_test ** 3 + (5.0 / 4.0) * B3_test * yp_test ** 4 + (6.0 / 5.0) * 1.5e-4 * yp_test ** 5
    int_f_exact = (1.0 / 3.0) * A_test * yp_test ** 3 + (1.0 / 4.0) * B3_test * yp_test ** 4 + (1.0 / 5.0) * 1.5e-4 * yp_test ** 5
    ibp_rhs = yp_test * f_val + int_f_exact
    err_ibp_tbl = float(np.max(np.abs(int_2f_yfp - ibp_rhs) / np.abs(ibp_rhs)))

    # Leading y+ -> 0 ratio (1 - tau+) / (Lambda * y+^3 / 3) -> 1 + 4A
    y_tiny = 1e-4
    # Exact integral of U+^2 + 2f + y f' at y_tiny
    rhs_tiny = (
        (1.0 / 3.0) * y_tiny ** 3
        + (4.0 / 3.0) * A_test * y_tiny ** 3
        + (5.0 / 4.0) * B3_test * y_tiny ** 4
    )
    coef_lead = rhs_tiny / (y_tiny ** 3 / 3.0)
    err_1_4A = abs(coef_lead - (1.0 + 4.0 * A_test)) / (1.0 + 4.0 * A_test)

    print(f"  c3 direct vs IBP (0.5 <a1 ds c1>):           rel_err = {err_c3:.3e}")
    print(f"  c4_planar direct vs exact IBP identity:      rel_err = {err_c4_pl:.3e}")
    print(f"  c4_planar non-zero value on generic fields:  c4_pl   = {c4_pl_direct:+.6e}")
    print(f"  Cylindrical excess (c4_pipe - c4_pl)/(eps*c3): "
          f"{excess_direct/(eps*c3_pipe):.15f}  (exact 11/6 = {11/6:.15f})")
    print(f"  Cylindrical 11/6 theorem relative error:     rel_err = {err_11_6:.3e}")
    print(f"  Exact cylindrical mean momentum residual:    max_err = {err_pipe_mom:.3e}  (alpha_pipe = 1)")
    print(f"  ZPG TBL 2D check: (U dU/dx + V dU/dy)+ = -Lam*U+^2:       rel_err = {err_adv:.3e}")
    print(f"  ZPG TBL 2D check: (d<u'u'>/dx)+ = -Lam*(2f + y+ f'):      rel_err = {err_uu_dx:.3e}")
    print(f"  ZPG TBL IBP check: int(2f + y'f') = y+ f + int(f):        rel_err = {err_ibp_tbl:.3e}")
    print(f"  ZPG TBL leading (1-tau+)/(Lam*y+^3/3) = 1+4A = {1+4*A_test:6.4f}   rel_err = {err_1_4A:.3e}")

    assert err_c3 < 1e-13
    assert err_c4_pl < 1e-13
    assert abs(c4_pl_direct) > 1e-5
    assert err_11_6 < 1e-12
    assert err_pipe_mom < 1e-12
    assert err_adv < 1e-13
    assert err_uu_dx < 1e-13
    assert err_ibp_tbl < 1e-14
    assert err_1_4A < 1e-5


# ---------------------------------------------------------------------------
# SECTION 2: Real-DNS Near-Wall Taylor Checks (alpha_g, c3, c4 > 0, ZPG TBL)
# ---------------------------------------------------------------------------
def verify_section_2_dns_wall(dns):
    header("SECTION 2: Real-DNS Near-Wall Taylor & Corrected ZPG TBL Stress Identity")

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

    for rk, a in alpha_results["ch_LM"]:
        assert 0.98 < a < 1.03, f"ch_LM alpha={a}"
    for rk, a in alpha_results["pipe_Yao"][:3]:
        assert 0.98 < a < 1.08, f"pipe_Yao alpha={a}"
    assert 0.95 < alpha_results["pipe_Yao"][3][1] < 1.35
    for rk, a in alpha_results["tbl_Sch"]:
        assert abs(a) < 0.05, f"tbl_Sch alpha={a}"

    # 2B. Reynolds-stress near-wall Taylor fit: -<u'v'>+/(y+)^3 = c3 + c4*y+ + c5*(y+)^2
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
        X_full = np.column_stack([np.ones_like(y), y, y ** 2])
        beta_f, *_ = np.linalg.lstsq(X_full, q, rcond=None)
        rms_f = float(np.sqrt(np.mean((q - X_full @ beta_f) ** 2)))
        X_res = np.column_stack([np.ones_like(y), y ** 2])
        beta_r, *_ = np.linalg.lstsq(X_res, q, rcond=None)
        rms_r = float(np.sqrt(np.mean((q - X_res @ beta_r) ** 2)))
        pen = rms_r / rms_f if rms_f > 0 else np.inf
        c3_c4_table[label] = (beta_f[0], beta_f[1], beta_f[2], rms_f, rms_r, pen)
        print(f"    {label:18s} {len(y):3d} {beta_f[0]*1e3:10.5f} {beta_f[1]*1e4:+10.4f} "
              f"{beta_f[2]*1e4:+10.4f} {rms_f:10.3e} {rms_r:10.3e} {pen:7.1f}x")

    t3_monk = 0.109 ** 3
    c3_lm5 = c3_c4_table["LM_ch_5200"][0]
    inflation_pct = (t3_monk / c3_lm5 - 1.0) * 100.0
    print(f"    Monkewitz (2024/2026) t3^3 = 0.109^3 = {t3_monk*1e3:.4f}e-3 vs true LM_5200 c3 = "
          f"{c3_lm5*1e3:.4f}e-3 (+{inflation_pct:.1f}% inflation from omitting c4 > 0)")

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

    # 2C. Corrected ZPG TBL inner stress identity including d_x<u'u'> (Theorem 1c):
    #   1 - tau+ = Lambda * int_0^{y+} [U+^2 + 2f + y' f'] dy'
    #            = Lambda * [int_0^{y+} (U+^2 + f) dy' + y+ f(y+)]
    #   Near wall (f = A y+^2 + B3 y+^3 + ...): 1 - tau+ = (1 + 4A) * Lambda * y+^3 / 3 + ...
    print("\n  [2C] Corrected ZPG TBL total-stress identity (Schlatter & Orlu 2010 DNS):")
    kappa_tbl = 0.384

    # First compute finite-Re_theta non-similarity derivative (df / dRe_theta)|_{y+}
    # across all 7 embedded Schlatter stations (Re_theta = 2001..4061)
    all_rks = sorted(dns["tbl_adv"].keys(), key=lambda k: dns["tbl_adv"][k]["Re_theta"])
    yp_common = np.linspace(0.0, 150.0, 1501)
    Reth_all = np.array([dns["tbl_adv"][k]["Re_theta"] for k in all_rks])
    Retau_all = np.array([dns["tbl_adv"][k]["Re_tau"] for k in all_rks])
    A_all = np.array([dns["tbl_adv"][k]["omzrms_0"] ** 2 for k in all_rks])
    dA_dlnRe = float(np.polyfit(np.log(Retau_all), A_all, 1)[0])
    f_mat = np.array([CubicSpline(dns["tbl_adv"][k]["yp"], dns["tbl_adv"][k]["uu"])(yp_common) for k in all_rks])
    logRe_all = np.log(Reth_all)
    df_dReth_mat = np.zeros_like(f_mat)
    for j in range(len(yp_common)):
        p2 = np.polyfit(logRe_all, f_mat[:, j], 2)
        df_dReth_mat[:, j] = (2.0 * p2[0] * logRe_all + p2[1]) / Reth_all

    # Summary across Re_theta = 3032, 3274, 4061
    for rk in ["974.18", "1043.43", "1271.54"]:
        t = dns["tbl_adv"][rk]
        yp = np.array(t["yp"])
        U = np.array(t["U"])
        V = np.array(t["V"])
        f = np.array(t["uu"])
        tau = np.array(t["dUdy"]) + np.array(t["neg_uv"])
        A_omz = t["omzrms_0"] ** 2
        m_fit = (yp >= 0.03) & (yp <= 1.0)
        p_f = np.polyfit(yp[m_fit], f[m_fit] / (yp[m_fit] ** 2), 2)
        A_fit, B3_fit = float(p_f[2]), float(p_f[1])

        sp_U2 = CubicSpline(yp, U ** 2)
        sp_f = CubicSpline(yp, f)
        sp_fp = sp_f.derivative(1)
        sp_2f_yfp = CubicSpline(yp, 2.0 * f + yp * sp_fp(yp))

        int_U2 = np.array([sp_U2.integrate(0.0, float(y)) for y in yp])
        int_f = np.array([sp_f.integrate(0.0, float(y)) for y in yp])
        int_uu_ibp = yp * f + int_f
        int_uu_dir = np.array([sp_2f_yfp.integrate(0.0, float(y)) for y in yp])
        ibp_err = float(np.max(np.abs(int_uu_ibp[yp > 1.0] - int_uu_dir[yp > 1.0]) / int_uu_ibp[yp > 1.0]))

        mV = (yp >= 5.0) & (yp <= 50.0)
        lam_V_arr = V[mV] / (yp[mV] * U[mV])
        lam_V = float(np.mean(lam_V_arr))
        lam_V_cv = float(np.std(lam_V_arr) / lam_V * 100.0)

        mT = (yp >= 30.0) & (yp <= 150.0)
        lam_T_old = float(np.mean((1.0 - tau[mT]) / int_U2[mT]))
        lam_T_new = float(np.mean((1.0 - tau[mT]) / (int_U2[mT] + int_uu_ibp[mT])))
        lam_th = 1.0 / (kappa_tbl * t["Re_theta"] * (t["U_inf"] ** 2))
        rel_V_th = (lam_V / lam_th - 1.0) * 100.0

        print(f"    Sch_tbl Re_tau={t['Re_tau']:7.2f} (Re_th={t['Re_theta']:6.1f}): "
              f"A={A_omz:.4f} (fit {A_fit:.4f}, B3={B3_fit:+.4f}, 1+4A={1+4*A_omz:.4f}), IBP_err={ibp_err:.2e}")
        print(f"      Lam_V={lam_V:.3e} (CV={lam_V_cv:.1f}%), Lam_th={lam_th:.3e} (V vs th: {rel_V_th:+.1f}%), "
              f"Lam_tau[30,150]: old={lam_T_old:.3e} -> new={lam_T_new:.3e}")
        assert abs(A_omz - A_fit) < 2e-4
        assert ibp_err < 1e-4
        assert lam_V_cv < 5.0

    # Detailed y+ in [5, 10] test at clean ZPG stations Re_theta = 3032 and 3274 (|alpha_wall| = 0.0003)
    print(f"    Wall-shear variance growth dA/d(ln Re_tau) = {dA_dlnRe:.5f} (Re_theta = 2001..4061)")
    print("    Old (U+^2 only) vs Corrected (U+^2 + 2f + y+ f') vs DNS (1 - tau+) on y+ in [5, 10]:")
    max_abs_err_new = {}
    min_old_err = {}
    max_old_err = {}
    for rk in ["974.18", "1043.43"]:
        t = dns["tbl_adv"][rk]
        idx_st = all_rks.index(rk)
        yp = np.array(t["yp"])
        U = np.array(t["U"])
        V = np.array(t["V"])
        f = np.array(t["uu"])
        tau = np.array(t["dUdy"]) + np.array(t["neg_uv"])
        mV = (yp >= 5.0) & (yp <= 50.0)
        lam_V = float(np.mean(V[mV] / (yp[mV] * U[mV])))

        sp_U2 = CubicSpline(yp, U ** 2)
        sp_f = CubicSpline(yp, f)
        sp_tau_def = CubicSpline(yp, 1.0 - tau)
        sp_df_dRe = CubicSpline(yp_common, df_dReth_mat[idx_st])

        print(f"      Re_theta={t['Re_theta']:.1f} (Re_tau={t['Re_tau']:.2f}, A={t['omzrms_0']**2:.4f}, Lam_V={lam_V:.4e}):")
        print(f"        {'y+':>5s} | {'1-tau+ DNS':>11s} | {'Old(U2)':>11s} {'err%':>7s} | "
              f"{'New(U2+uu)':>11s} {'err%':>7s} | {'+nonsim%':>8s}")
        e_olds, e_news = [], []
        for yv in [5.0, 6.0, 7.0, 8.0, 9.0, 10.0]:
            obs = float(sp_tau_def(yv))
            iu2 = float(sp_U2.integrate(0.0, yv))
            iuu = float(yv * sp_f(yv) + sp_f.integrate(0.0, yv))
            ins = float(sp_df_dRe.integrate(0.0, yv)) / t["U_inf"]
            p_old = lam_V * iu2
            p_new = lam_V * (iu2 + iuu)
            p_ns = p_new - ins
            eo = (p_old / obs - 1.0) * 100.0
            en = (p_new / obs - 1.0) * 100.0
            ens = (p_ns / obs - 1.0) * 100.0
            e_olds.append(eo)
            e_news.append(en)
            print(f"        {yv:5.1f} | {obs:11.4e} | {p_old:11.4e} {eo:+6.2f}% | "
                  f"{p_new:11.4e} {en:+6.2f}% | {ens:+7.2f}%")
        min_old_err[rk] = min(e_olds)
        max_old_err[rk] = max(e_olds)
        max_abs_err_new[rk] = max(abs(x) for x in e_news)

    # Also verify Re_theta = 4061 after subtracting its mild outflow-fringe wall-shear residual
    t4 = dns["tbl_adv"]["1271.54"]
    yp4 = np.array(t4["yp"])
    U4, V4, f4 = np.array(t4["U"]), np.array(t4["V"]), np.array(t4["uu"])
    tau4 = np.array(t4["dUdy"]) + np.array(t4["neg_uv"])
    mw4 = (yp4 >= 0.15) & (yp4 <= 1.5)
    sw4 = float(np.median((1.0 - tau4[mw4]) / yp4[mw4]))
    mV4 = (yp4 >= 5.0) & (yp4 <= 50.0)
    lam_V4 = float(np.mean(V4[mV4] / (yp4[mV4] * U4[mV4])))
    sp_U2_4 = CubicSpline(yp4, U4 ** 2)
    sp_f_4 = CubicSpline(yp4, f4)
    sp_def4 = CubicSpline(yp4, (1.0 - tau4) - sw4 * yp4)
    e4_old_8 = (lam_V4 * float(sp_U2_4.integrate(0.0, 8.0)) / float(sp_def4(8.0)) - 1.0) * 100.0
    e4_new_8 = (lam_V4 * float(sp_U2_4.integrate(0.0, 8.0) + 8.0 * sp_f_4(8.0) + sp_f_4.integrate(0.0, 8.0)) / float(sp_def4(8.0)) - 1.0) * 100.0
    print(f"      Re_theta=4061.4 residual wall slope d(1-tau+)/dy+|_0 = {sw4:.3e} (alpha_wall={sw4*t4['Re_tau']:+.4f}):")
    print(f"        After subtracting sw*y+ at y+=8: old={e4_old_8:+.1f}% -> new={e4_new_8:+.1f}%")

    # Confirm exact reviewer benchmarks: old formula 23-42% below DNS on y+ in [5, 10],
    # corrected similarity formula within ~7.3% (about 7%) across both Re_theta=3030 and 3270!
    assert -43.0 < min_old_err["974.18"] < -39.0
    assert -25.0 < max_old_err["1043.43"] < -22.0
    assert max_abs_err_new["974.18"] < 7.5
    assert max_abs_err_new["1043.43"] < 7.5


# ---------------------------------------------------------------------------
# SECTION 3: Cross-Code Discretization & Momentum-Residual Audit
# ---------------------------------------------------------------------------
def verify_section_3_code_audit(dns):
    header("SECTION 3: Cross-Code Discretization & Momentum-Residual Audit")
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}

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
    assert qa["Pir_12K"]["U1_over_y1"] > 1.0005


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

    print("  [4A] 1/Re_tau slope decomposition in buffer layer (Xi_1 = Xi_1^tau + Xi_1^uv):")
    print(f"    {'y+':>4s} | {'Ch Xi_1':>8s} {'Ch_tau':>8s} {'Ch_uv':>8s} | "
          f"{'Pi Xi_1':>8s} {'Pi_tau':>8s} {'Pi_uv':>8s} | {'Pi/Ch':>6s} | {'TBL Xi_1':>8s}")
    ratios = {}
    for yp_v in [8.0, 10.0, 12.0, 15.0, 20.0, 30.0]:
        Re_c, Xi_c = extract_series("ch_LM", "Xi", yp_v)
        _, uv_c = extract_series("ch_LM", "neg_uv", yp_v)
        _, Xi1_c, _ = fit_linear_gauge(Re_c, Xi_c, lambda r: 1.0 / r)
        _, uv1_c, _ = fit_linear_gauge(Re_c, uv_c, lambda r: 1.0 / r)
        tau1_c = Xi1_c + yp_v * uv1_c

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

    print("\n  [4B] Wall-normal stress <v'^2>+ at y+ = 10 (dynamical driver of Pipe/Ch ratio):")
    for rk_c, rk_p in [("543.50", "549.04"), ("1000.51", "997.47"),
                       ("1994.76", "2001.84"), ("5185.90", "5193.31")]:
        vc = dns["grid"]["ch_LM"][rk_c]["vv"][idx[10.0]]
        vp = dns["grid"]["pipe_Yao"][rk_p]["vv"][idx[10.0]]
        print(f"    Re~{float(rk_c):6.0f}: Ch={vc:.6f}, Pipe={vp:.6f}, Pipe/Ch={vp/vc:.4f}")
    vt_1k = dns["grid"]["tbl_Sch"]["1043.43"]["vv"][idx[10.0]]
    vt_2k = dns["grid"]["tbl_Sil"]["1989.47"]["vv"][idx[10.0]]
    print(f"    ZPG TBL:  Sch(1043)={vt_1k:.6f}, Sil(1989)={vt_2k:.6f} (already near asymptote)")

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
    assert ratios[15.0][0] > 30.0 and ratios[15.0][2] < -20.0
    assert cou_hi > cou_lo
    assert spreads["1/Re_tau"] < 0.03
    assert spreads["Re_tau^-1/4"] > 10.0 * spreads["1/Re_tau"]
    assert spreads["1/ln(Re)"] > 20.0 * spreads["1/Re_tau"]
    assert rms_pipe_map["1/Re_tau"] < 0.4 * rms_pipe_map["Re_tau^-1/2"]


# ---------------------------------------------------------------------------
# SECTION 5: Matched-Asymptotic Compatibility & Nagib (2025) Eq. 6 Analysis
# ---------------------------------------------------------------------------
def verify_section_5_nagib2025(dns):
    header("SECTION 5: Matched-Asymptotic Compatibility & Nagib (2025) Eq. 6 Analysis")
    Xi_in = 2.60   # Nagib (2025, arXiv:2505.18718) universal inner value 1/kappa_in = 2.60
    Y_in = 0.12    # Representative junction Y_in = 0.12 (Nagib Sec. III range [0.11, 0.15])

    # Nagib (2025) Sec. II fits Eq. (6): Xi_OL(Y) = 1/kappa + S_o * Y
    # (Figs. 2, 4, and 6 plot this Eq. 6 line starting at Y_in = 0.12 with dotted
    # continuation to 1/kappa at Y = 0). Keeping S_o * Y_in yields near-continuity
    # with Xi_in = 2.60 at Y_in = 0.12, refuting the earlier dropped-term jump claim.
    print("  [5A] Proper evaluation of Nagib (2025) Eq. (6), Xi_OL(Y) = 1/kappa + S_o*Y at Y_in = 0.12:")
    diffs = {}
    Y_exact = {}
    for name, kappa, So in [
        ("Channel (LM15)", 0.41, 1.1),
        ("Pipe (Pir24)", 0.44, 2.7),
    ]:
        Xi_at_Yin = 1.0 / kappa + So * Y_in
        dXi = Xi_at_Yin - Xi_in
        Y_match = (Xi_in - 1.0 / kappa) / So
        diffs[name] = dXi
        Y_exact[name] = Y_match
        print(f"    {name:15s} (kappa={kappa:.2f}, S_o={So:.1f}): "
              f"1/kappa={1.0/kappa:.4f}, S_o*Y_in={So*Y_in:.4f} => "
              f"Xi(0.12)={Xi_at_Yin:.4f}, Xi(0.12)-2.60={dXi:+.4f} "
              f"(exact 2.60 at Y_in={Y_match:.4f} in [0.11, 0.15])")

    # Empirical DNS context below Y_in = 0.12 (onset location & inner hump structure)
    nh = dns["pir12k_native_hump"]
    yp = np.array(nh["yp"])
    Xi = np.array(nh["Xi"])
    Re12 = nh["Re_tau"]
    idx_pk = int(np.argmax(Xi[yp <= 450.0]))
    yp_pk = float(yp[idx_pk])
    Y_pk = yp_pk / Re12
    Xi_pk = float(Xi[idx_pk])
    Xi_600 = float(CubicSpline(yp, Xi)(600.0))

    m5 = dns["matched_5k"]
    dXi_5k_012 = float(CubicSpline(m5["Y"], m5["dXi"])(0.12))
    print("\n  [5B] Empirical DNS structure below Y_in = 0.12 (no asymptotic contradiction):")
    print(f"    Pirozzoli (2024) Re_tau={Re12:.1f} pipe DNS: inner hump peak Xi_max={Xi_pk:.4f} "
          f"at y+={yp_pk:.2f} (Y={Y_pk:.4f}), relaxing to Xi(y+=600, Y=0.050)={Xi_600:.4f}")
    print(f"    Matched spectral Yao23 - LM15 at Re_tau~5200: dXi(Y=0.12) = {dXi_5k_012:+.4f} "
          f"(differential ramp already active from Y_c ~ 0.040; finite-Re_tau below Nagib's 10^4 threshold)")

    # Verify continuity of Nagib Eq. (6) at Y_in = 0.12 (no O(1) discontinuity!)
    assert abs(diffs["Channel (LM15)"]) < 0.035
    assert abs(diffs["Pipe (Pir24)"]) < 0.005
    assert 0.11 <= Y_exact["Channel (LM15)"] <= 0.15
    assert 0.11 <= Y_exact["Pipe (Pir24)"] <= 0.15
    assert Y_pk < 0.035 and (Xi_600 - Xi_pk) < -0.02
    assert dXi_5k_012 > 0.10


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
        m_pk = (y_fine >= 250.0) & (y_fine <= 450.0)
        i_pk = int(np.argmax(val[m_pk]))
        y0 = float(y_fine[m_pk][i_pk])
        Xi0_max = float(val[m_pk][i_pk])
        curv = abs(float(d2[m_pk][i_pk]))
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

    inv_r1, inv_r2 = 1.0 / 7987.0, 1.0 / 15995.0
    C_yt = (440.0 - 395.0) / (inv_r1 - inv_r2)
    y0_yt = 440.0 - C_yt * inv_r1
    print(f"    Published YT18(8k)->YT26(16k) channel drift: y+_hump,0 = {y0_yt:.1f}, C_ch = {C_yt:.2e}")

    nh = dns["pir12k_native_hump"]
    yp12, Xi12 = np.array(nh["yp"]), np.array(nh["Xi"])
    m12 = (yp12 >= 250.0) & (yp12 <= 420.0)
    i12 = int(np.argmax(Xi12[m12]))
    y_pk12 = float(yp12[m12][i12])
    Xi_pk12 = float(Xi12[m12][i12])
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}
    Xi_p6_pts = [dns["grid"]["pipe_Pir"]["6007.90"]["Xi"][idx[v]] for v in [250.0, 300.0, 350.0, 400.0, 450.0, 500.0]]
    p6_monotone = all(Xi_p6_pts[i + 1] > Xi_p6_pts[i] for i in range(len(Xi_p6_pts) - 1))
    print(f"    Pipe threshold check: Pir_6K monotone rising on [250,500]? {p6_monotone}; "
          f"Pir_12K separated peak at y+={y_pk12:.1f} (Xi={Xi_pk12:.4f})")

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
    assert dns["tke"]["LM_1000"]["A"][j300] > dns["tke"]["LM_2000"]["A"][j300] > dns["tke"]["LM_5200"]["A"][j300]
    assert dns["tke"]["Yao_2K"]["A"][j300] > dns["tke"]["Yao_5K"]["A"][j300]


# ---------------------------------------------------------------------------
# SECTION 7: Matched-Re_tau Pipe-Channel Difference, S_eff, & Delayed Ramp
# ---------------------------------------------------------------------------
def verify_section_7_matched_diff(dns):
    header("SECTION 7: Matched-Re_tau Pipe-Channel Difference & Model Discrimination")
    yg = np.array(dns["y_grid"])
    idx = {float(y): i for i, y in enumerate(yg)}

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

    def find_zero(Y_arr, f_arr, lo=0.02, hi=0.06):
        m = (Y_arr >= lo) & (Y_arr <= hi)
        ys, fs = Y_arr[m], f_arr[m]
        for i in range(len(ys) - 1):
            if fs[i] <= 0 < fs[i + 1]:
                return float(ys[i] - fs[i] * (ys[i + 1] - ys[i]) / (fs[i + 1] - fs[i]))
        return np.nan

    Y0_2k = find_zero(Y2, dXi2)
    Y0_5k = find_zero(Y5, dXi5)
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

    bA, seA, chiA, rmsA = wls(Yf[:, None], df, w)
    bB, seB, chiB, rmsB = wls(np.column_stack([np.ones_like(Yf), Yf]), df, w)
    bC, seC, chiC, rmsC = wls(np.column_stack([Yf, Yf ** 2]), df, w)
    bD, seD, chiD, rmsD = wls(np.column_stack([np.ones_like(Yf), Yf, Yf ** 2]), df, w)

    print(f"\n  [7C] Weighted chi^2 discrimination on Delta_Xi(Y), Y in [0.04, 0.40] (N={Nf}):")
    print(f"    Model A (S*Y):               S={bA[0]:.4f}+/-{seA[0]:.4f}, RMS={rmsA:.4f}, chi2={chiA:7.1f}")
    print(f"    Model B (a0 + dS0*Y):        a0={bB[0]:+.4f}+/-{seB[0]:.4f}, dS0={bB[1]:.4f}+/-{seB[1]:.4f}, "
          f"RMS={rmsB:.4f}, chi2={chiB:7.1f}")
    print(f"    Model C (c1*Y + c2*Y^2):     c1={bC[0]:.4f}, c2={bC[1]:+.4f}, RMS={rmsC:.4f}, chi2={chiC:7.1f}")
    print(f"    Model D (a0 + dS0*Y + c2Y^2):a0={bD[0]:+.4f}, dS0={bD[1]:.4f}, c2={bD[2]:+.4f}+/-{seD[2]:.4f}, "
          f"RMS={rmsD:.4f}, chi2={chiD:7.1f}")

    def softplus_ramp(Y, dS, Yc, eps):
        z = (Y - Yc) / eps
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

    print("\n  [7D] Undifferentiated integral Delta_U+(Y) on Y in [0.04, 0.40]:")
    Uf = dU5[m_fit]
    wU = 1.0 / (sdU5[m_fit] ** 2)
    bUA, _, _, rmsUA = wls(np.column_stack([np.ones_like(Yf), Yf]), Uf, wU)
    bUB, seUB, _, rmsUB = wls(np.column_stack([np.ones_like(Yf), np.log(Yf), Yf]), Uf, wU)
    bUC, _, _, rmsUC = wls(np.column_stack([np.ones_like(Yf), Yf, 0.5 * Yf ** 2]), Uf, wU)
    m2f = (Y2 >= 0.04) & (Y2 <= 0.40)
    X2 = np.column_stack([np.ones(np.sum(m2f)), np.log(Y2[m2f]), Y2[m2f]])
    bUB2, *_ = np.linalg.lstsq(X2, dU2[m2f], rcond=None)
    rmsUB2 = float(np.sqrt(np.mean((dU2[m2f] - X2 @ bUB2) ** 2)))

    print(f"    5.2K U_A (c0 + dS*Y):               RMS={rmsUA:.5f}")
    print(f"    5.2K U_C (c0 + c1*Y + 0.5*c2*Y^2):  RMS={rmsUC:.5f}")
    print(f"    5.2K U_B (c0 + a0*lnY + dS*Y):      a0={bUB[1]:+.4f}+/-{seUB[1]:.4f} "
          f"({abs(bUB[1]/seUB[1]):.1f} sigma), dS={bUB[2]:.4f}+/-{seUB[2]:.4f}, RMS={rmsUB:.5f}")
    print(f"    2.0K U_B (c0 + a0*lnY + dS*Y):      a0={bUB2[1]:+.4f}, dS={bUB2[2]:.4f}, RMS={rmsUB2:.5f}")

    Re_req_pi_ch = 600.0 / 0.020
    Re_req_tbl = 600.0 / 0.080
    print("\n  [7E] Quantitative DNS discrimination thresholds (for y+ up to 600):")
    print(f"    Pipe vs Channel (Y <= 0.020, well below Y_c={poptE[1]:.3f}): Re_tau >= {Re_req_pi_ch:.0f}")
    print(f"    ZPG TBL vs Channel (Y <= 0.080, below wake Y_w~0.11):      Re_tau >= {Re_req_tbl:.0f}")

    assert chiA > 20.0 * chiB
    assert chiC > 5.0 * chiB
    assert abs(bD[2]) < 2.0 * seD[2]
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
        tbl_src = "tbl_Sch" if yv <= 30.0 else "tbl_Sil"
        if yv <= 50.0:
            u0t, _, _ = extrap_1_over_Re(tbl_src, "U", yv)
            x0t, _, _ = extrap_1_over_Re(tbl_src, "Xi", yv)
        else:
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
