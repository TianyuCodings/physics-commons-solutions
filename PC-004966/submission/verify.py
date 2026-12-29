#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-004966:
Renormalization-group derivation of the temperature- and duration-dependent
correlation length in creep thermal avalanches.

Uses ONLY Python standard library, numpy, and scipy (no network, no numba).
All random seeds are fixed for deterministic reproducibility.
"""

import os

# Prevent BLAS thread oversubscription on high-core hosts
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import CubicSpline
from scipy.optimize import curve_fit
from scipy.special import lambertw
from scipy.ndimage import label
from numpy.polynomial.legendre import leggauss
from numpy.polynomial.laguerre import laggauss


MAX_WORKERS = min(8, os.cpu_count() or 1)
MP_CTX = multiprocessing.get_context("spawn")


def section(title):
    print("\n" + "=" * 76)
    print(title)
    print("=" * 76)


# ============================================================================
# TEST 1: Exact 1-loop cancellation Sigma(q=0, omega) == 0 (ATRS Ward identity)
# ============================================================================
def test_1_atrs_one_loop_cancellation():
    section("TEST 1: Exact 1-Loop Self-Energy Cancellation Sigma(q=0, omega) == 0 (ATRS)")
    test_cases = [
        (1.7, 0.4, 0.3, 2.1, 0.15),
        (0.5, 1.3, 0.7, 0.9, 1.25),
        (3.2, 0.2, 1.1, 4.5, 0.01),
        (2.4, 0.8, 0.5, 1.8, 3.70),
    ]
    max_arrh_err = 0.0
    min_cgl_mag = np.inf
    for E, eta0, v, kap, om in test_cases:
        def R(freq):
            return 1.0 / (E - 1j * eta0 * freq)

        tot_arrh = 0.0j
        t12_arrh = 0.0j
        t35_arrh = 0.0j
        tot_cgl = 0.0j
        for ks in (1.0, -1.0):
            kp = ks * kap
            w1 = -kp * v
            w2 = +kp * v
            # Arrhenius response amplitude A1 = i*kp + (eta0/v)*(-i*w1)*R(w1)*(-i*om)
            A1 = (1j * kp) + (eta0 / v) * (-1j * w1) * R(w1) * (-1j * om)
            wh1 = R(w1 + om) * A1
            # Verify exact identity wh1 == i*kp * R(w1) independent of omega!
            assert abs(wh1 - 1j * kp * R(w1)) < 1e-14

            T1 = (-1j * kp) * wh1
            T2 = (-kp**2) * R(w1)
            T3 = (eta0 / v) * ((-1j * w2) * R(w2)) * ((-1j * (w1 + om)) * wh1)
            T5 = -(eta0 / v**2) * ((-1j * w1) * R(w1)) * ((-1j * w2) * R(w2)) * (-1j * om)
            t12_arrh += 0.5 * (T1 + T2)
            t35_arrh += 0.5 * (T3 + T5)
            tot_arrh += 0.5 * (T1 + T2 + T3 + T5)

            # Standard linear-friction CGL self-energy (no Arrhenius nonlinearity):
            tot_cgl += 0.5 * ((-1j * kp) * R(w1 + om) * (1j * kp) + (-kp**2) * R(w1))

        max_arrh_err = max(max_arrh_err, abs(tot_arrh))
        min_cgl_mag = min(min_cgl_mag, abs(tot_cgl))
        print(
            f"  (E={E}, eta0={eta0}, v={v}, k={kap}, om={om:4.2f}): "
            f"|Sigma_CGL|={abs(tot_cgl):.3e}, "
            f"|T1+T2|={abs(t12_arrh):.2e}, |T3+T5|={abs(t35_arrh):.2e}, "
            f"|Sigma_ARRH|={abs(tot_arrh):.2e}"
        )

    assert max_arrh_err < 1e-13, f"ATRS cancellation failed: {max_arrh_err}"
    assert min_cgl_mag > 1e-3, "CGL self-energy unexpectedly small"
    print(f"  PASS: max |Sigma_ARRH(q=0, omega)| = {max_arrh_err:.2e} (< 1e-13) for ALL omega.")


# ============================================================================
# TEST 2: Exact 1-loop Arrhenius FRG kernel I_ARRH[Delta, lam] & RB->RF theorem
# ============================================================================
def test_2_arrhenius_frg_kernel():
    section("TEST 2: 1-Loop Arrhenius FRG Kernel I_ARRH[Delta, lam] & Exact RB->RF Flow")
    M = 1024
    L_u = 16.0
    du = L_u / M
    u_fft = np.fft.fftfreq(M, d=1.0 / L_u)
    k_grid = 2.0 * np.pi * np.fft.fftfreq(M, d=du)
    idx_neg = (-np.arange(M)) % M

    def g_fn(k, lam):
        return 1.0 / (1.0 + 1j * k * lam)

    def to_u(F_k):
        return np.fft.ifft(F_k) / du

    def to_k(f_u):
        return np.fft.fft(f_u) * du

    def conv_k(F_k, G_k):
        return to_k(to_u(F_k) * to_u(G_k))

    def compute_I_k(D_k, lam, arrh=1.0):
        k = k_grid
        g = g_fn(k, lam)
        gm = g_fn(-k, lam)
        ik = 1j * k
        alpha = 0.5 * arrh * lam
        p, q, r = ik, g, ik * g
        pm, qm, rm = -ik, gm, -ik * gm
        K22_k = (
            conv_k((p * pm) * D_k, (q * qm) * D_k)
            + conv_k((p * qm) * D_k, (q * pm) * D_k)
            + 2.0 * alpha * conv_k((p * rm) * D_k, (q * rm) * D_k)
            + 2.0 * alpha * conv_k((r * pm) * D_k, (r * qm) * D_k)
            + 2.0 * (alpha**2) * conv_k((r * rm) * D_k, (r * rm) * D_k)
        )
        scalar_gg = np.sum(D_k * g * gm) / L_u
        conv_i = conv_k((k * g) * D_k, gm)
        part_i = -k * conv_i + k * conv_i[idx_neg]
        conv_iii = conv_k((k * g * gm) * D_k, (-k) * gm)
        t3_k = (-1j * arrh * lam * k) * conv_iii
        part_iii = t3_k + t3_k[idx_neg]
        part_ii = -(k**2) * scalar_gg
        return K22_k + D_k * (part_i + part_ii + part_iii)

    # (a) Verify exact match to CGL Eq. (3308) at arrh=0
    D_g = np.exp(-0.5 * u_fft**2)
    D_g_k = to_k(D_g)
    s_gl, w_gl = laggauss(40)
    lam_chk = 0.4
    I_cgl_fft = to_u(compute_I_k(D_g_k, lam_chk, arrh=0.0)).real
    u_pts = u_fft[:40]
    I_cgl_direct = np.zeros_like(u_pts)
    for i, uv in enumerate(u_pts):
        ls = lam_chk * s_gl
        Df = lambda x: np.exp(-0.5 * x**2)
        Dpf = lambda x: -x * np.exp(-0.5 * x**2)
        Dppf = lambda x: (x**2 - 1.0) * np.exp(-0.5 * x**2)
        t1 = Dppf(uv) * np.sum(w_gl * (Df(ls) - 0.5 * (Df(uv + ls) + Df(uv - ls))))
        Ip = np.sum(w_gl * (Df(uv + ls) - Df(uv))) / lam_chk
        Im = np.sum(w_gl * (Df(uv - ls) - Df(uv))) / lam_chk
        t3 = -np.sum(w_gl * Dpf(ls) * (Df(uv + ls) + Df(uv - ls) - 2.0 * Df(uv))) / lam_chk
        I_cgl_direct[i] = t1 + Ip * Im + t3
    diff_cgl = np.max(np.abs(I_cgl_fft[:40] - I_cgl_direct))
    print(f"  FFT kernel vs CGL Eq.(3308) at lam=0.4: max diff = {diff_cgl:.3e}")
    assert diff_cgl < 1e-10

    # (b) Verify exact RB->RF theorem: int du dDelta_ARRH == (1/4) int du dDelta_CGL > 0 for all lam > 0
    for lam in [0.05, 0.1, 0.2, 0.4]:
        D_rb_k = to_k((1.0 - u_fft**2) * np.exp(-0.5 * u_fft**2))
        I_cgl_0 = compute_I_k(D_rb_k, lam, arrh=0.0)[0].real
        I_arr_0 = compute_I_k(D_rb_k, lam, arrh=1.0)[0].real
        exact_arr = 0.5 * np.sum((k_grid**4 * lam**2) / (1.0 + k_grid**2 * lam**2)**2 * np.abs(D_rb_k)**2) / L_u
        ratio = I_arr_0 / I_cgl_0
        rel_err = abs(I_arr_0 - exact_arr) / exact_arr
        print(
            f"  RB->RF lam={lam:.2f}: int dDelta_ARRH={I_arr_0:.6e}, "
            f"ratio ARRH/CGL={ratio:.10f}, exact_err={rel_err:.2e}"
        )
        assert abs(ratio - 0.25) < 1e-10
        assert rel_err < 1e-10
        assert I_arr_0 > 0.0

    # (c) Verify outer fixed point convergence: for |u| >> lam, I_ARRH[Delta^*, lam] -> I_dep[Delta^*]
    eps = 0.3
    zeta = eps / 3.0
    A = eps / 3.0
    c_reg = 1.0 / (1.0 + 1e-5)
    expo = -c_reg - 0.5 * c_reg * u_fft**2
    D_fp = A * (1.0 + 1e-5) * np.where(
        expo > -700, -np.real(lambertw(-c_reg * np.exp(np.maximum(expo, -700)), k=0)), 0.0
    )
    D_fp_k = to_k(D_fp)
    Dp_fp = to_u(1j * k_grid * D_fp_k).real
    lin_fp = (eps - 2.0 * zeta) * D_fp + zeta * u_fft * Dp_fp
    I_arr_outer = to_u(compute_I_k(D_fp_k, 0.02, arrh=1.0)).real
    outer_mask = (np.abs(u_fft) >= 0.3) & (np.abs(u_fft) <= 3.0)
    max_outer_res = np.max(np.abs(lin_fp[outer_mask] + I_arr_outer[outer_mask]))
    print(f"  Outer RF fixed-point residual (|u| >= 15*lam, lam=0.02): max |beta(u)| = {max_outer_res:.3e} (vs chi^2={A**2:.2e})")
    assert max_outer_res < 5e-4
    print("  PASS: Exact 1-loop Arrhenius FRG kernel & RB->RF theorem verified.")


# ============================================================================
# TEST 3: Complete diagnosis of CGL (2000) 1-loop FRG equations
# ============================================================================
def _solve_cgl_worker(args):
    T_init, lam_init, freeze_heating = args
    eps = 0.3
    zeta = eps / 3.0
    theta = 2.0 - eps + 2.0 * zeta
    A_rf = eps / 3.0
    chi_rf = eps / 3.0
    N = 180
    u_scale = 5e-5
    u_max = 8.0
    z = np.linspace(0.0, np.arcsinh(u_max / u_scale), N)
    dz = z[1] - z[0]
    u = u_scale * np.sinh(z)
    du_dz = u_scale * np.cosh(z)
    d2u_dz2 = u_scale * np.sinh(z)
    xi_lg, wi_lg = leggauss(16)

    def get_s_quad(sb):
        sr = np.clip(sb, 1e-6, 1.0)
        pts_q = np.unique(np.concatenate([
            [0.0], np.geomspace(max(1e-7, sr * 0.05), min(22.0, max(1.0, sr * 40.0)), 7), [5.0, 22.0]
        ]))
        pts_q = pts_q[pts_q <= 22.0]
        sa, wa = [], []
        for a, b in zip(pts_q[:-1], pts_q[1:]):
            if b - a < 1e-14:
                continue
            s = 0.5 * (a + b) + 0.5 * (b - a) * xi_lg
            sa.append(s)
            wa.append(0.5 * (b - a) * wi_lg * np.exp(-s))
        return np.concatenate(sa), np.concatenate(wa)

    def derivs(D):
        Dz = np.zeros_like(D)
        Dzz = np.zeros_like(D)
        Dz[2:-2] = (-D[4:] + 8 * D[3:-1] - 8 * D[1:-3] + D[:-4]) / (12 * dz)
        Dzz[2:-2] = (-D[4:] + 16 * D[3:-1] - 30 * D[2:-2] + 16 * D[1:-3] - D[:-4]) / (12 * dz**2)
        Dzz[0] = (-2 * D[2] + 32 * D[1] - 30 * D[0]) / (12 * dz**2)
        Dz[1] = (-D[3] + 8 * D[2] - 8 * D[0] + D[1]) / (12 * dz)
        Dzz[1] = (-D[3] + 16 * D[2] - 30 * D[1] + 16 * D[0] - D[1]) / (12 * dz**2)
        Dz[-2] = (D[-1] - D[-3]) / (2 * dz)
        Dzz[-2] = (D[-1] - 2 * D[-2] + D[-3]) / dz**2
        Dp = Dz / du_dz
        Dpp = (Dzz - d2u_dz2 * Dp) / (du_dz**2)
        return Dp, Dpp

    def rf_ftfp(u_arr, T_val):
        t = T_val / A_rf
        c = 1.0 / (1.0 + t)
        expo = -c - 0.5 * c * u_arr**2
        y = np.where(expo > -700, (1.0 + t) * (-np.real(lambertw(-c * np.exp(np.maximum(expo, -700)), k=0))), 0.0)
        return A_rf * y

    y0 = np.concatenate([rf_ftfp(u, T_init), [np.log(lam_init), np.log(T_init)]])

    def rhs(l, state):
        D = state[:N]
        lam = np.exp(state[N])
        T = np.exp(state[N + 1])
        Dp, Dpp = derivs(D)
        cs = CubicSpline(u, D, bc_type=((1, 0.0), (1, 0.0)))
        s_q, w_q = get_s_quad(T / (chi_rf * lam + 1e-30))
        ls = lam * s_q
        D_ls = np.where(ls < u_max, cs(np.minimum(ls, u_max)), 0.0)
        Dp_ls = np.where(ls < u_max, cs(np.minimum(ls, u_max), 1), 0.0)
        if lam < 0.05 * T / chi_rf:
            dln_eta = -Dpp[0]
        else:
            dln_eta = (1.0 / lam**2) * np.sum(w_q * (2.0 - s_q) * (D_ls - D[0]))
        dln_T_anom = 0.0 if freeze_heating else -(1.0 / lam) * np.sum(w_q * (2.0 - s_q) * Dp_ls)
        Up = np.abs(u[:, None] + ls[None, :])
        Um = np.abs(u[:, None] - ls[None, :])
        D_p = np.where(Up < u_max, cs(np.minimum(Up, u_max)), 0.0)
        D_m = np.where(Um < u_max, cs(np.minimum(Um, u_max)), 0.0)
        t1 = Dpp * np.sum(w_q[None, :] * (D_ls[None, :] - 0.5 * (D_p + D_m)), axis=1)
        Ip = np.sum(w_q[None, :] * (D_p - D[:, None]), axis=1) / lam
        Im = np.sum(w_q[None, :] * (D_m - D[:, None]), axis=1) / lam
        t3 = -np.sum(w_q[None, :] * Dp_ls[None, :] * (D_p + D_m - 2.0 * D[:, None]), axis=1) / lam
        dD = (eps - 2.0 * zeta) * D + zeta * u * Dp + T * Dpp + t1 + Ip * Im + t3
        dD[-1] = 0.0
        return np.concatenate([dD, [(2.0 - zeta) + dln_eta, -theta + dln_T_anom]])

    def stop_ev(l, s):
        return s[N]
    stop_ev.terminal = True
    sol = solve_ivp(rhs, [0.0, 8.0], y0, method="BDF", rtol=3e-4, atol=3e-6, events=stop_ev)
    lams = np.exp(sol.y[N])
    Ts = np.exp(sol.y[N + 1])
    if not freeze_heating:
        idx_T = int(np.argmin(np.abs(chi_rf * lams / Ts - 1.0)))
        dl = float(sol.t[-1] - sol.t[idx_T])
        return (T_init, dl, float(np.max(Ts)))
    else:
        idx_mid = int(np.argmin(np.abs(sol.t - 0.08)))
        _, Dpp_mid = derivs(sol.y[:N, idx_mid])
        lam_mid = float(np.exp(sol.y[N, idx_mid]))
        rho_mid = float(chi_rf / abs(Dpp_mid[0]))
        return (float(sol.t[idx_mid]), rho_mid / lam_mid)


def test_3_cgl_diagnosis():
    section("TEST 3: Exact Diagnosis of Chauve-Giamarchi-Le Doussal (2000) 1-Loop FRG")
    eps = 0.3
    zeta = eps / 3.0
    chi_rf = eps / 3.0
    nu_dep = 1.0 / (2.0 - zeta)
    beta_dep = 1.0 - (2.0 * eps / 9.0) / (2.0 - zeta)

    # (a) Verify exact IBP identity for heating integral int_0^inf e^-s s*lam Delta'''(s*lam) ds -> +chi/lam
    T_bl = 1e-4
    lam_test = 0.05
    def d3_bl(u):
        w = chi_rf * u / T_bl
        return 3.0 * (chi_rf**3 / T_bl**2) * w / (1.0 + w**2)**2.5

    def d1_bl(u):
        w = chi_rf * u / T_bl
        return -chi_rf * w / np.sqrt(1.0 + w**2)

    s_bl = T_bl / (chi_rf * lam_test)
    pts = [0.0, s_bl, 10.0 * s_bl, 1.0, 30.0]
    val_direct = sum(quad(lambda s: np.exp(-s) * s * lam_test * d3_bl(s * lam_test), a, b, epsrel=1e-10)[0]
                     for a, b in zip(pts[:-1], pts[1:]))
    val_ibp = sum(quad(lambda s: -(1.0 / lam_test) * np.exp(-s) * (2.0 - s) * d1_bl(s * lam_test), a, b, epsrel=1e-10)[0]
                  for a, b in zip(pts[:-1], pts[1:]))
    asymp = chi_rf / lam_test
    print(f"  CGL heating IBP identity (u_T/lam={s_bl:.3f}): direct={val_direct:.8f}, IBP={val_ibp:.8f}, chi/lam={asymp:.6f}")
    assert abs(val_direct - val_ibp) / abs(val_ibp) < 1e-8
    assert abs(val_direct / asymp - 1.0) < 0.05

    # (b) Solve FULL 1-loop CGL PDE (3 T_s values) + truncated CGL PDE in parallel
    jobs = [
        (3e-3, 0.2 * (3e-3**1.5) / (chi_rf**2), False),
        (1e-3, 0.2 * (1e-3**1.5) / (chi_rf**2), False),
        (3e-4, 0.2 * (3e-4**1.5) / (chi_rf**2), False),
        (3e-4, 3e-4 / chi_rf, True),
    ]
    with ProcessPoolExecutor(max_workers=min(4, MAX_WORKERS), mp_context=MP_CTX) as ex:
        results = list(ex.map(_solve_cgl_worker, jobs))

    dl_exact = results[:3]
    l_mid, rho_over_lam = results[3]
    print("  Full 1-loop CGL PDE (with exact heating term):")
    for T_s, dl, T_max in dl_exact:
        print(f"    T_s={T_s:.1e}: l_V - l_T = {dl:.4f}, T_max/T_s = {T_max/T_s:.2f}")
    sig_cgl_exact = (dl_exact[-1][1] - dl_exact[-2][1]) / np.log(dl_exact[-2][0] / dl_exact[-1][0])
    print(f"    Effective sigma (1e-3 -> 3e-4) = {sig_cgl_exact:.4f} (<< nu_dep={nu_dep:.4f}, nu/beta={nu_dep/beta_dep:.4f})")
    assert dl_exact[-1][2] / dl_exact[-1][0] > 1.8, "Expected runaway heating T_max > T_s"
    assert sig_cgl_exact < 0.20, "Expected sigma_eff collapsing toward 0 under runaway heating"

    print(f"  Truncated CGL PDE (heating dropped, T0=3e-4) at l={l_mid:.3f}: rho/lam = {rho_over_lam:.3f} (violates rho << lam!)")
    assert rho_over_lam > 0.5
    print("  PASS: CGL 1-loop PDE runaway heating & boundary-layer violation confirmed.")


# ============================================================================
# TEST 4: Exact Mean-Field Gumbel Front & Frullani Branching Integral
# ============================================================================
def test_4_mean_field_frullani():
    section("TEST 4: Exact Mean-Field (d >= 4) Gumbel Front & Frullani Crossover Integral")
    max_frul_err = 0.0
    for X in [0.0, 0.5, 1.5, 4.0, 8.0]:
        val, _ = quad(lambda y: np.exp(-np.exp(-y)) * (1.0 - np.exp(-np.exp(-y - X))), -15.0, 40.0, epsabs=1e-12, epsrel=1e-12)
        exact = np.log(1.0 + np.exp(-X))
        err = abs(val - exact)
        max_frul_err = max(max_frul_err, err)
        print(f"  Frullani X={X:4.1f}: numeric={val:.12f}, ln(1+e^-X)={exact:.12f}, err={err:.2e}")
    assert max_frul_err < 1e-10

    rng = np.random.default_rng(12345)
    N = 1024
    T = 0.04
    f_ext = 0.3
    f_loc_raw = np.full(N, f_ext)
    f_off = 0.0
    f_y = rng.normal(1.0, 0.3, size=N)
    while np.any(f_y <= 0.1):
        m = f_y <= 0.1
        f_y[m] = rng.normal(1.0, 0.3, size=int(np.sum(m)))

    for _ in range(12 * N):
        x = np.maximum(0.0, f_y - f_loc_raw - f_off)
        xmin = np.min(x)
        w = np.exp(np.maximum(-(x - xmin) / T, -60.0))
        cdf = np.cumsum(w)
        c = int(np.searchsorted(cdf, rng.random() * cdf[-1]))
        if c >= N:
            c = N - 1
        fl_c = f_loc_raw[c] + f_off
        df = fl_c - 0.01 * rng.standard_normal()
        f_off += df / N
        f_loc_raw[c] = (fl_c - df) - f_off
        v = 1.0 + 0.3 * rng.standard_normal()
        while v <= 0.1:
            v = 1.0 + 0.3 * rng.standard_normal()
        f_y[c] = v

    xs_list = []
    for _ in range(8):
        for _s in range(N // 2):
            x = np.maximum(0.0, f_y - f_loc_raw - f_off)
            xmin = np.min(x)
            w = np.exp(np.maximum(-(x - xmin) / T, -60.0))
            cdf = np.cumsum(w)
            c = int(np.searchsorted(cdf, rng.random() * cdf[-1]))
            if c >= N:
                c = N - 1
            fl_c = f_loc_raw[c] + f_off
            df = fl_c - 0.01 * rng.standard_normal()
            f_off += df / N
            f_loc_raw[c] = (fl_c - df) - f_off
            v = 1.0 + 0.3 * rng.standard_normal()
            while v <= 0.1:
                v = 1.0 + 0.3 * rng.standard_normal()
            f_y[c] = v
        xs_list.append(f_y - f_loc_raw - f_off)
    xs = np.concatenate(xs_list)

    hist, edges = np.histogram(xs, bins=60, range=(0.1, 1.3), density=True)
    xc_g = 0.5 * (edges[:-1] + edges[1:])
    P0 = np.max(hist)
    m2 = (xc_g < 0.7) & (hist > 0.03 * P0) & (hist < 0.85 * P0)
    slope, intercept = np.polyfit(xc_g[m2], np.log(-np.log(hist[m2] / P0)), 1)
    T_fit = -1.0 / slope
    xc_fit = intercept / (-slope)
    p_spont_0 = np.mean(1.0 - np.exp(-np.exp(-(xs - xc_fit) / T)))
    frul_0 = P0 * T * np.log(2.0)
    print(f"  Mean-field KMC (N={N}, T={T}): Gumbel front T_fit={T_fit:.4f} (exact {T:.4f}), x_c={xc_fit:.4f}")
    print(f"  Spontaneous fraction at X=0: empirical={p_spont_0:.5f}, Frullani P0*T*ln(2)={frul_0:.5f} (ratio={p_spont_0/frul_0:.3f})")
    assert abs(T_fit - T) / T < 0.25
    assert abs(p_spont_0 / frul_0 - 1.0) < 0.15
    print("  PASS: Mean-field Gumbel front & exact Frullani crossover verified.")


# ============================================================================
# TEST 5: Vectorized Pure-NumPy 1D Deterministic Continuum Arrhenius PDE
# ============================================================================
def _run_pde_worker(args):
    eps_T, u_warm_target, n_snaps, seed = args
    B = 24
    L = 384
    dt = 0.20
    X_grid = np.array([8.0, 6.0, 4.5, 3.0, 2.0, 1.2, 0.7, 0.35, 0.1, 0.0, -0.2])
    t_grid = np.exp(-X_grid)
    log_t = np.log(t_grid)
    nt = len(t_grid)
    rng = np.random.default_rng(seed)

    u = np.zeros((B, L), dtype=np.float64)
    u_int = np.zeros((B, L), dtype=np.int64)
    F0 = rng.standard_normal((B, L))
    F1 = rng.standard_normal((B, L))

    f_max_acc = np.zeros(B)
    cnt = 0
    while np.mean(u) < u_warm_target:
        frac = u - u_int
        adv = frac >= 1.0
        while np.any(adv):
            u_int[adv] += 1
            F0[adv] = F1[adv]
            F1[adv] = rng.standard_normal(int(np.sum(adv)))
            frac = u - u_int
            adv = frac >= 1.0
        fl = np.roll(u, -1, axis=1) + np.roll(u, 1, axis=1) - 2.0 * u + F0 * (1.0 - frac) + F1 * frac
        f_max = np.max(fl, axis=1, keepdims=True)
        arg = -(f_max - fl) / eps_T
        u += dt * np.where(arg > -50.0, np.exp(np.maximum(arg, -50.0)), 0.0)
        if np.mean(u) >= 0.5 * u_warm_target:
            f_max_acc += f_max[:, 0]
            cnt += 1

    F_ref = np.mean(f_max_acc / max(1, cnt))
    u_start = u.copy()
    tau = np.zeros(B)
    done = np.zeros(B, dtype=bool)
    for _ in range(12000):
        if np.all(done):
            break
        frac = u - u_int
        adv = frac >= 1.0
        while np.any(adv):
            u_int[adv] += 1
            F0[adv] = F1[adv]
            F1[adv] = rng.standard_normal(int(np.sum(adv)))
            frac = u - u_int
            adv = frac >= 1.0
        fl = np.roll(u, -1, axis=1) + np.roll(u, 1, axis=1) - 2.0 * u + F0 * (1.0 - frac) + F1 * frac
        f_max = np.max(fl, axis=1, keepdims=True)
        expo = np.clip((F_ref - f_max[:, 0]) / eps_T, -500.0, 500.0)
        tau[~done] += dt * np.exp(expo[~done])
        arg = -(f_max - fl) / eps_T
        u += dt * np.where(arg > -50.0, np.exp(np.maximum(arg, -50.0)), 0.0)
        n_mv = np.sum((u - u_start) >= 1.0, axis=1)
        done |= (n_mv >= L // 2)
    F_ref -= eps_T * np.log(np.median(tau) + 1e-300)

    Sq_acc = np.zeros(L // 2 - 1)
    pi_sum = np.zeros(nt)
    pi2_sum = np.zeros(nt)
    e1_sum = np.zeros(nt)
    e2_sum = np.zeros(nt)

    for _sn in range(n_snaps):
        u_dec_target = np.mean(u) + 4.0
        while np.mean(u) < u_dec_target:
            frac = u - u_int
            adv = frac >= 1.0
            while np.any(adv):
                u_int[adv] += 1
                F0[adv] = F1[adv]
                F1[adv] = rng.standard_normal(int(np.sum(adv)))
                frac = u - u_int
                adv = frac >= 1.0
            fl = np.roll(u, -1, axis=1) + np.roll(u, 1, axis=1) - 2.0 * u + F0 * (1.0 - frac) + F1 * frac
            f_max = np.max(fl, axis=1, keepdims=True)
            arg = -(f_max - fl) / eps_T
            u += dt * np.where(arg > -50.0, np.exp(np.maximum(arg, -50.0)), 0.0)

        ft = np.fft.rfft(u - np.mean(u, axis=1, keepdims=True), axis=1)[:, 1:L // 2]
        Sq_acc += np.mean(np.abs(ft)**2, axis=0) / (L * n_snaps)

        u_start = u.copy()
        tau = np.zeros(B)
        t_ptr = np.zeros(B, dtype=np.int64)
        while np.any(t_ptr < nt):
            frac = u - u_int
            adv = frac >= 1.0
            while np.any(adv):
                u_int[adv] += 1
                F0[adv] = F1[adv]
                F1[adv] = rng.standard_normal(int(np.sum(adv)))
                frac = u - u_int
                adv = frac >= 1.0
            fl = np.roll(u, -1, axis=1) + np.roll(u, 1, axis=1) - 2.0 * u + F0 * (1.0 - frac) + F1 * frac
            f_max = np.max(fl, axis=1, keepdims=True)
            expo = np.clip((F_ref - f_max[:, 0]) / eps_T, -500.0, 500.0)
            tau_next = tau + dt * np.exp(expo)

            for b_i in range(B):
                tp = t_ptr[b_i]
                if tp < nt and tau_next[b_i] >= t_grid[tp]:
                    mv = (u[b_i] - u_start[b_i]) >= 1.0
                    nm = int(np.sum(mv))
                    pv = 1.0 - nm / L
                    c1 = 0.0
                    c2 = 0.0
                    if nm == L:
                        c1 = float(L)
                        c2 = float(L * L)
                    elif nm > 0:
                        z0 = int(np.argmin(mv))
                        mv_r = np.roll(mv, -z0)
                        padded = np.empty(L + 2, dtype=np.int8)
                        padded[0] = 0
                        padded[1:-1] = mv_r
                        padded[-1] = 0
                        d = np.diff(padded)
                        lens = (np.where(d == -1)[0] - np.where(d == 1)[0]).astype(np.float64)
                        c1 = float(np.sum(lens))
                        c2 = float(np.sum(lens * lens))
                    while tp < nt and tau_next[b_i] >= t_grid[tp]:
                        pi_sum[tp] += pv
                        pi2_sum[tp] += pv * pv
                        e1_sum[tp] += c1
                        e2_sum[tp] += c2
                        tp += 1
                    t_ptr[b_i] = tp

            tau = tau_next
            arg = -(f_max - fl) / eps_T
            u += dt * np.where(arg > -50.0, np.exp(np.maximum(arg, -50.0)), 0.0)

    pi_m = pi_sum / (B * n_snaps)
    pi2_m = pi2_sum / (B * n_snaps)
    chi4 = L * (pi2_m - pi_m**2)
    ell_c = e2_sum / np.maximum(e1_sum, 1e-30)
    q = 2.0 * np.pi * np.arange(1, L // 2) / L
    tau_a = float(np.exp(np.interp(0.5, pi_m[::-1], log_t[::-1])))
    ell_av = float(np.interp(np.log(tau_a), log_t, ell_c))
    T_ew = float(np.mean(Sq_acc[:3] * q[:3]**2))
    return eps_T, ell_av, float(np.max(chi4)), T_ew, np.log(tau_a / t_grid), ell_c / ell_av


def test_5_1d_arrhenius_pde():
    section("TEST 5: 1D Deterministic Continuum Arrhenius PDE (Pure Vectorized NumPy)")
    jobs = [
        (0.20, 25.0, 4, 2226),
        (0.10, 50.0, 4, 2126),
        (0.05, 100.0, 4, 2076),
    ]
    with ProcessPoolExecutor(max_workers=min(3, MAX_WORKERS), mp_context=MP_CTX) as ex:
        results = list(ex.map(_run_pde_worker, jobs))

    eps_list, lavs, c4s, tews = [], [], [], []
    X_mid, phi_mid = None, None
    for eps_T, ell_av, c4m, T_ew, X_arr, phi_arr in results:
        eps_list.append(eps_T)
        lavs.append(ell_av)
        c4s.append(c4m)
        tews.append(T_ew)
        print(f"  PDE eps_T={eps_T:.2f}: ell_av={ell_av:6.2f}, chi4_max={c4m:5.2f}, T_ew={T_ew:7.3f}")
        if eps_T == 0.05:
            X_mid, phi_mid = X_arr, phi_arr

    sig_tew = -np.polyfit(np.log(eps_list), np.log(tews), 1)[0]
    sig_c4 = -np.polyfit(np.log(eps_list), np.log(c4s), 1)[0]
    sig_ell = -np.polyfit(np.log(eps_list), np.log(lavs), 1)[0]
    print(f"  PDE exponents: ell_av ~ eps_T^(-{sig_ell:.3f}), chi4_max ~ eps_T^(-{sig_c4:.3f}), T_ew ~ eps_T^(-{sig_tew:.3f})")
    print("  (Compare: nu_dep=4/3=1.333, T_ew~eps_T^(-2.000); CGL nu_dep/beta_dep ~ 5.5 is completely ruled out!)")

    mask = (X_mid >= 0.0) & (X_mid <= 7.0)
    popt, _ = curve_fit(lambda x, c0: (1.0 + x / c0)**(-4.0 / 3.0), X_mid[mask], phi_mid[mask], p0=[1.5])
    pred = (1.0 + X_mid[mask] / popt[0])**(-4.0 / 3.0)
    rms_err = np.sqrt(np.mean(((phi_mid[mask] - pred) / phi_mid[mask])**2))
    print(f"  PDE crossover fit Phi(X)=(1+X/c0)^(-4/3) at eps_T=0.05: c0={popt[0]:.3f}, RMS rel err={rms_err*100:.2f}%")
    assert 0.90 < sig_ell < 1.65, f"Unexpected PDE ell_av exponent {sig_ell}"
    assert 1.50 < sig_tew < 2.80, f"Unexpected PDE T_ew exponent {sig_tew}"
    assert rms_err < 0.12, f"Crossover fit error too large: {rms_err}"
    print("  PASS: Purely deterministic continuum Arrhenius PDE reproduces creep avalanche scaling & crossover.")


# ============================================================================
# TEST 6: Vectorized Pure-NumPy 1D Stochastic KMC (alpha=1.0 & alpha=1.5)
# ============================================================================
def _run_kmc_1d_worker(args):
    alpha, T, n_warm_sweeps, n_snaps, seed = args
    B = 24
    L = 256
    f = 0.3
    X_grid = np.array([8.0, 5.5, 3.5, 2.0, 1.0, 0.5, 0.2, 0.0, -0.2])
    t_grid = np.exp(-X_grid)
    log_t = np.log(t_grid)
    nt = len(t_grid)
    rng = np.random.default_rng(seed)

    fl = np.full((B, L), f, dtype=np.float64)
    fy = rng.normal(1.0, 0.3, size=(B, L))
    while np.any(fy <= 0.1):
        m = fy <= 0.1
        fy[m] = rng.normal(1.0, 0.3, size=int(np.sum(m)))

    def calc_lr(f_l, f_y):
        x = f_y - f_l
        E = np.where(x > 0.0, x if alpha == 1.0 else np.maximum(x, 0.0)**alpha, 0.0)
        return -E / T

    lr = calc_lr(fl, fy)
    rows = np.arange(B)

    def step_batch():
        m = np.max(lr, axis=1, keepdims=True)
        w = np.where(lr - m > -50.0, np.exp(np.maximum(lr - m, -50.0)), 0.0)
        cdf = np.cumsum(w, axis=1)
        tot = cdf[:, -1]
        u_r = rng.random(B) * tot
        c = np.minimum(np.sum(cdf < u_r[:, None], axis=1), L - 1)
        er = 0.01 * rng.standard_normal(B)
        df = fl[rows, c] - er
        fl[rows, c] = er
        ip = (c + 1) % L
        im = (c - 1) % L
        fl[rows, ip] += 0.5 * df
        fl[rows, im] += 0.5 * df
        v = 1.0 + 0.3 * rng.standard_normal(B)
        while np.any(v <= 0.1):
            mm = v <= 0.1
            v[mm] = 1.0 + 0.3 * rng.standard_normal(int(np.sum(mm)))
        fy[rows, c] = v
        for idx in (im, c, ip):
            x = fy[rows, idx] - fl[rows, idx]
            E = np.where(x > 0.0, x if alpha == 1.0 else np.maximum(x, 0.0)**alpha, 0.0)
            lr[rows, idx] = -E / T
        return m[:, 0], tot, c

    n_w = n_warm_sweeps * L
    m_acc = 0.0
    m_cnt = 0
    for st in range(n_w):
        mv, _, _ = step_batch()
        if st >= n_w // 2:
            m_acc += float(np.mean(mv))
            m_cnt += 1
    M_ref = m_acc / max(1, m_cnt)

    moved = np.zeros((B, L), dtype=bool)
    tau = np.zeros(B)
    done = np.zeros(B, dtype=bool)
    while not np.all(done):
        mv, tot, c = step_batch()
        xi = np.maximum(1e-15, rng.random(B))
        expo = np.clip(M_ref - mv, -500.0, 500.0)
        tau[~done] += (-np.log(xi[~done]) / tot[~done]) * np.exp(expo[~done])
        moved[rows, c] = True
        done |= (np.sum(moved, axis=1) >= L // 2)
    M_ref -= np.log(np.median(tau) + 1e-300)

    pi_sum = np.zeros(nt)
    pi2_sum = np.zeros(nt)
    e1_sum = np.zeros(nt)
    e2_sum = np.zeros(nt)
    for _sn in range(n_snaps):
        for _d in range(3 * L):
            step_batch()
        moved = np.zeros((B, L), dtype=bool)
        tau = np.zeros(B)
        t_ptr = np.zeros(B, dtype=np.int64)
        while np.any(t_ptr < nt):
            mv, tot, c = step_batch()
            xi = np.maximum(1e-15, rng.random(B))
            expo = np.clip(M_ref - mv, -500.0, 500.0)
            tau_next = tau + (-np.log(xi) / tot) * np.exp(expo)
            for b_i in range(B):
                tp = t_ptr[b_i]
                if tp < nt and tau_next[b_i] >= t_grid[tp]:
                    mv_b = moved[b_i]
                    nm = int(np.sum(mv_b))
                    pv = 1.0 - nm / L
                    c1 = 0.0
                    c2 = 0.0
                    if nm == L:
                        c1, c2 = float(L), float(L * L)
                    elif nm > 0:
                        z0 = int(np.argmin(mv_b))
                        mv_r = np.roll(mv_b, -z0)
                        padded = np.empty(L + 2, dtype=np.int8)
                        padded[0] = 0
                        padded[1:-1] = mv_r
                        padded[-1] = 0
                        d = np.diff(padded)
                        lens = (np.where(d == -1)[0] - np.where(d == 1)[0]).astype(np.float64)
                        c1 = float(np.sum(lens))
                        c2 = float(np.sum(lens * lens))
                    while tp < nt and tau_next[b_i] >= t_grid[tp]:
                        pi_sum[tp] += pv
                        pi2_sum[tp] += pv * pv
                        e1_sum[tp] += c1
                        e2_sum[tp] += c2
                        tp += 1
                    t_ptr[b_i] = tp
            tau = tau_next
            moved[rows, c] = True

    pi_m = pi_sum / (B * n_snaps)
    pi2_m = pi2_sum / (B * n_snaps)
    chi4 = L * (pi2_m - pi_m**2)
    ell_c = e2_sum / np.maximum(e1_sum, 1e-30)
    tau_a = float(np.exp(np.interp(0.5, pi_m[::-1], log_t[::-1])))
    ell_av = float(np.interp(np.log(tau_a), log_t, ell_c))
    return alpha, T, ell_av, float(np.max(chi4)), np.log(tau_a / t_grid), ell_c / ell_av


def test_6_1d_kmc_universality():
    section("TEST 6: 1D Stochastic KMC (alpha=1.0 vs alpha=1.5, Pure Vectorized NumPy)")
    jobs = [
        (1.0, 0.08, 80, 4, 3180),
        (1.0, 0.04, 160, 4, 3140),
        (1.0, 0.02, 400, 4, 3120),
        (1.5, 0.08, 80, 4, 3230),
        (1.5, 0.04, 160, 4, 3190),
        (1.5, 0.025, 260, 4, 3175),
    ]
    with ProcessPoolExecutor(max_workers=min(6, MAX_WORKERS), mp_context=MP_CTX) as ex:
        results = list(ex.map(_run_kmc_1d_worker, jobs))

    res_amp = {}
    for idx_a, alpha in enumerate([1.0, 1.5]):
        sub = results[3 * idx_a: 3 * idx_a + 3]
        Ts, lavs, c4s = [], [], []
        X_last, phi_last = None, None
        for _, T, ell_av, c4m, X_arr, phi_arr in sub:
            Ts.append(T)
            lavs.append(ell_av)
            c4s.append(c4m)
            print(f"  1D KMC (alpha={alpha}, T={T:.3f}): ell_av={ell_av:6.2f}, ell_av*T^(4/3)={ell_av*T**(4/3):.4f}, chi4_max={c4m:5.2f}")
            if T == 0.04:
                res_amp[alpha] = ell_av
                X_last, phi_last = X_arr, phi_arr
        sig_ell = -np.polyfit(np.log(Ts), np.log(lavs), 1)[0]
        sig_c4 = -np.polyfit(np.log(Ts), np.log(c4s), 1)[0]
        mask = (X_last >= 0.0) & (X_last <= 6.0)
        popt, _ = curve_fit(lambda x, c0: (1.0 + x / c0)**(-4.0 / 3.0), X_last[mask], phi_last[mask], p0=[1.8])
        pred = (1.0 + X_last[mask] / popt[0])**(-4.0 / 3.0)
        rms = np.sqrt(np.mean(((phi_last[mask] - pred) / phi_last[mask])**2))
        print(f"  -> alpha={alpha}: sigma(ell_av)={sig_ell:.3f}, sigma(chi4)={sig_c4:.3f} [exact 4/3=1.333], c0={popt[0]:.3f} (RMS {rms*100:.2f}%)")
        assert 1.10 < sig_ell < 1.55
        assert rms < 0.12

    amp_ratio = res_amp[1.5] / res_amp[1.0]
    theo_ratio = (1.5 * (0.89**0.5))**(4.0 / 3.0)
    print(f"  Amplitude ratio ell_av(alpha=1.5)/ell_av(alpha=1.0) at T=0.04: measured={amp_ratio:.3f}, RG prediction [E'(x_c)]^(4/3)={theo_ratio:.3f}")
    assert abs(amp_ratio / theo_ratio - 1.0) < 0.15
    print("  PASS: 1D KMC universality, nu_dep=4/3 scaling, barrier-curvature irrelevance, and amplitude ratio verified.")


# ============================================================================
# TEST 7: Exact Dimensional Moment-Ratio Theorem for ell_c vs xi_A (d=1..4)
# ============================================================================
def _run_3d_kmc_worker(args):
    T, seed = args
    rng = np.random.default_rng(seed)
    B3, L3 = 4, 12
    N3 = L3**3
    fl = np.full((B3, N3), 0.3)
    fy = rng.normal(1.0, 0.3, size=(B3, N3))
    while np.any(fy <= 0.1):
        m = fy <= 0.1
        fy[m] = rng.normal(1.0, 0.3, size=int(np.sum(m)))
    lr = -np.maximum(0.0, fy - fl) / T
    idx = np.arange(N3).reshape(L3, L3, L3)
    nbrs = np.stack([
        np.roll(idx, -1, 0), np.roll(idx, 1, 0),
        np.roll(idx, -1, 1), np.roll(idx, 1, 1),
        np.roll(idx, -1, 2), np.roll(idx, 1, 2),
    ], axis=-1).reshape(N3, 6)
    rows = np.arange(B3)

    def step():
        m = np.max(lr, axis=1, keepdims=True)
        w = np.where(lr - m > -45.0, np.exp(np.maximum(lr - m, -45.0)), 0.0)
        cdf = np.cumsum(w, axis=1)
        tot = cdf[:, -1]
        c = np.minimum(np.sum(cdf < (rng.random(B3) * tot)[:, None], axis=1), N3 - 1)
        er = 0.01 * rng.standard_normal(B3)
        df = fl[rows, c] - er
        fl[rows, c] = er
        nb = nbrs[c]
        fl[rows[:, None], nb] += df[:, None] / 6.0
        v = 1.0 + 0.3 * rng.standard_normal(B3)
        while np.any(v <= 0.1):
            mm = v <= 0.1
            v[mm] = 1.0 + 0.3 * rng.standard_normal(int(np.sum(mm)))
        fy[rows, c] = v
        lr[rows, c] = -np.maximum(0.0, fy[rows, c] - fl[rows, c]) / T
        lr[rows[:, None], nb] = -np.maximum(0.0, fy[rows[:, None], nb] - fl[rows[:, None], nb]) / T
        return m[:, 0], tot, c

    m_acc = 0.0
    m_cnt = 0
    for st in range(5 * N3):
        mv, _, _ = step()
        if st >= 2 * N3:
            m_acc += float(np.mean(mv))
            m_cnt += 1
    M_ref = m_acc / m_cnt

    moved = np.zeros((B3, N3), dtype=bool)
    tau = np.zeros(B3)
    done = np.zeros(B3, dtype=bool)
    while not np.all(done):
        mv, tot, c = step()
        xi_r = np.maximum(1e-15, rng.random(B3))
        tau[~done] += (-np.log(xi_r[~done]) / tot[~done]) * np.exp(np.clip(M_ref - mv[~done], -500.0, 500.0))
        moved[rows, c] = True
        done |= (np.sum(moved, axis=1) >= N3 // 2)
    M_ref -= np.log(np.median(tau) + 1e-300)

    t_target = np.exp(-2.0)
    e1 = e2 = a1 = a2 = p_acc = 0.0
    for _ in range(4):
        for _d in range(N3 // 2):
            step()
        moved = np.zeros((B3, N3), dtype=bool)
        tau = np.zeros(B3)
        done = np.zeros(B3, dtype=bool)
        while not np.all(done):
            mv, tot, c = step()
            xi_r = np.maximum(1e-15, rng.random(B3))
            tau_n = tau + (-np.log(xi_r) / tot) * np.exp(np.clip(M_ref - mv, -500.0, 500.0))
            newly = (~done) & (tau_n >= t_target)
            for b_i in np.where(newly)[0]:
                arr = moved[b_i].reshape(L3, L3, L3)
                p_acc += float(np.mean(arr))
                lbl, nlab = label(arr)
                if nlab > 0:
                    sizes = np.bincount(lbl.ravel())[1:].astype(np.float64)
                    ells = sizes**(1.0 / 3.0)
                    e1 += float(np.sum(ells))
                    e2 += float(np.sum(ells**2))
                    a1 += float(np.sum(sizes))
                    a2 += float(np.sum(sizes**2))
            done |= newly
            tau = tau_n
            moved[rows, c] = True
    return p_acc / (4 * B3), e2 / max(e1, 1e-30), (a2 / max(a1, 1e-30))**(1.0 / 3.0)


def test_7_dimensional_moment_theorem():
    section("TEST 7: Dimensional Moment-Ratio Theorem: <ell^2>/<ell> vs (<A^2>/<A>)^(1/d)")
    cases = [
        ("d=1 (exact qEW)", 1.0, 1.25),
        ("d=2 (qEW)      ", 2.0, 0.753),
        ("d=3 (qEW)      ", 3.0, 0.355),
        ("d=3.5 (4-eps)  ", 3.5, 0.5 / 3.0),
    ]
    xis = np.array([1e6, 1e8, 1e10, 1e12])
    for name, d, zeta in cases:
        nu = 1.0 / (2.0 - zeta)
        tau_A = 2.0 - 1.0 / (d * nu)
        tau_ell = d - 1.0 + zeta
        ell_ratios, xi_As = [], []
        for xi in xis:
            Ac = xi**d
            s_c = np.log(Ac)
            def int_pow(p):
                f_int = lambda s: np.exp(s * (p - tau_A) - np.exp(s - s_c))
                v1, _ = quad(f_int, 0.0, s_c, epsrel=1e-10)
                v2, _ = quad(f_int, s_c, s_c + 35.0, epsrel=1e-10)
                return v1 + v2
            mA1 = int_pow(2.0)
            mA2 = int_pow(3.0)
            ml1 = int_pow(1.0 + 1.0 / d)
            ml2 = int_pow(1.0 + 2.0 / d)
            ell_ratios.append(ml2 / ml1)
            xi_As.append((mA2 / mA1)**(1.0 / d))
        exp_xiA = np.polyfit(np.log(xis), np.log(xi_As), 1)[0]
        exp_ell = np.polyfit(np.log(xis), np.log(ell_ratios), 1)[0]
        theo_ell = 1.0 if tau_ell < 2.0 else (3.0 - tau_ell)
        print(
            f"  {name}: tau_ell={tau_ell:.3f} | "
            f"xi_A ~ xi^{exp_xiA:.4f} (exact 1.0000) | "
            f"<l^2>/<l> ~ xi^{exp_ell:.4f} (exact {theo_ell:.4f}; eff T-exp = {theo_ell*nu:.3f} vs nu={nu:.3f})"
        )
        assert abs(exp_xiA - 1.0) < 0.01
        assert abs(exp_ell - theo_ell) < 0.015

    with ProcessPoolExecutor(max_workers=min(2, MAX_WORKERS), mp_context=MP_CTX) as ex:
        (p_hi, ec_hi, xa_hi), (p_lo, ec_lo, xa_lo) = list(ex.map(_run_3d_kmc_worker, [(0.08, 9080), (0.02, 9020)]))

    sig_ec_3d = np.log(ec_lo / ec_hi) / np.log(4.0)
    sig_xa_3d = np.log(xa_lo / xa_hi) / np.log(4.0)
    print(f"  Direct 3D KMC (L=12, X=2.0): T=0.08 -> p={p_hi:.3f}, ell_c={ec_hi:.3f}, xi_A={xa_hi:.3f}")
    print(f"  Direct 3D KMC (L=12, X=2.0): T=0.02 -> p={p_lo:.3f}, ell_c={ec_lo:.3f}, xi_A={xa_lo:.3f}")
    print(f"  Direct 3D KMC split: sigma(xi_A)={sig_xa_3d:.3f} vs sigma(ell_c)={sig_ec_3d:.3f} (ratio={sig_xa_3d/sig_ec_3d:.2f}x)")
    assert abs(p_lo - p_hi) / max(p_lo, p_hi) < 0.25, "Expected T-independent active fraction p(X)"
    assert sig_xa_3d > 1.8 * sig_ec_3d and sig_xa_3d > 0.35
    print("  PASS: Dimensional split between <ell^2>/<ell> and (<A^2>/<A>)^(1/d) confirmed for d >= 3.")


if __name__ == "__main__":
    t_start = time.time()
    for fn in (
        test_1_atrs_one_loop_cancellation,
        test_2_arrhenius_frg_kernel,
        test_3_cgl_diagnosis,
        test_4_mean_field_frullani,
        test_5_1d_arrhenius_pde,
        test_6_1d_kmc_universality,
        test_7_dimensional_moment_theorem,
    ):
        t0 = time.time()
        fn()
        print(f"  [elapsed: {time.time() - t0:.2f}s]")
    elapsed = time.time() - t_start
    print("\n" + "=" * 76)
    print(f"ALL 7 VERIFICATION TESTS PASSED in {elapsed:.1f}s (exit code 0).")
    print("=" * 76)
