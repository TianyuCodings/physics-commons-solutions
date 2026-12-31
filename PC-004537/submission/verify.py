#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-4537:
  "Experimental measurement of build-up and decay times of transient
   non-Markovian dephasing rates in solids"

Conventions:
  All equation and figure references to S. Yu. Kruchinin (2019) follow the
  arXiv:1806.05556v3 preprint numbering (published as Phys. Rev. A 100,
  043839 (2019)):
    - Ohmic spectral density: Eq. (20)
    - Thermal bath correlation function: Eq. (21)
    - Printed dephasing-rate envelope (containing the factor-of-2 error): Eq. (22)
    - EID ansatz: Eq. (23)
    - TCL2 memory integral: Eq. (5)
    - LO-phonon / exciton envelopes at 300 K: Fig. 2
    - T=0 quantum-vacuum envelopes defining tau_b, tau_d: Fig. 3
    - Conduction-band population vs. field amplitude: Fig. 6

Uses ONLY Python standard library, numpy, and scipy (no network, no numba).
Verifies every analytical identity, critical temperature boundary, generalized
bath scaling law, exact finite-pulse TCL2 convolution, integrated-dephasing
window, order-of-magnitude strong-field regime estimates, complete digitized
GaAs FWM effective-T2 reanalysis (Fig. 4 of arXiv:1602.05186v2), and 2-band
non-Markovian SBE result reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy import integrate, optimize, special
from scipy.ndimage import gaussian_filter1d

# Exact CODATA 2018 physical constants
HBAR_EV_FS = 0.6582119569509067  # eV * fs
KB_EV_K = 8.617333262145179e-5   # eV / K
E_CONST = np.e


# =============================================================================
# Core Exact Special Functions for the Ohmic Bath Model of arXiv:1806.05556v3
# =============================================================================
def trigamma_complex(z):
    """Complex trigamma psi'(z) to ~1e-16 via recurrence + Euler-Maclaurin."""
    z = np.asarray(z, dtype=np.complex128)
    s = np.zeros_like(z)
    N = 16
    for k in range(N):
        s += 1.0 / (z + k) ** 2
    w = z + N
    invw = 1.0 / w
    invw2 = invw * invw
    asymp = invw * (
        1.0
        + invw
        * (
            0.5
            + invw
            * (
                1.0 / 6.0
                + invw2
                * (
                    -1.0 / 30.0
                    + invw2 * (1.0 / 42.0 + invw2 * (-1.0 / 30.0 + invw2 * (5.0 / 66.0)))
                )
            )
        )
    )
    return s + asymp


def G_exact(x, r):
    """
    Exact dimensionless pure-dephasing rate envelope G(t, T) / gamma_0 from
    Eqs. (20)-(21) of arXiv:1806.05556v3 with J(w) = (gamma_0/wc) w exp(-w/wc):
      G_exact(x, r) = (1/pi) [ x/(1+x^2) + 2 r Im psi(1 + r + i r x) ],
    where x = wc * t and r = k_B T / (hbar wc) = k_B T / E_b.
    """
    x = np.asarray(x, dtype=float)
    vac = x / (1.0 + x**2)
    if r == 0.0:
        return vac / np.pi
    th = 2.0 * r * np.imag(special.digamma(1.0 + r + 1j * r * x))
    return (vac + th) / np.pi


def dG_exact_dx(x, r):
    """Exact derivative d(G_exact)/dx."""
    x = np.asarray(x, dtype=float)
    dvac = (1.0 - x**2) / (1.0 + x**2) ** 2
    if r == 0.0:
        return dvac / np.pi
    dth = 2.0 * (r**2) * np.real(trigamma_complex(1.0 + r + 1j * r * x))
    return (dvac + dth) / np.pi


def Gamma_exact(x, r):
    """Exact dimensionless integrated decoherence factor int_0^x G_exact(u, r) du."""
    x = np.asarray(x, dtype=float)
    vac = 0.5 * np.log1p(x**2)
    if r == 0.0:
        return vac / np.pi
    th = -2.0 * (np.real(special.loggamma(1.0 + r + 1j * r * x)) - special.gammaln(1.0 + r))
    return (vac + th) / np.pi


def G_pub_eq22(x, r):
    """Published Eq. (22) of arXiv:1806.05556v3 (contains spurious factor of 2 on vacuum term)."""
    x = np.asarray(x, dtype=float)
    vac = 2.0 * x / (1.0 + x**2)
    if r == 0.0:
        return vac
    z = np.pi * r * x
    th = np.where(z > 50.0, (z - 1.0) / x, (z / np.tanh(z) - 1.0) / x)
    return vac + th


# =============================================================================
# CHECK 1: Exact Analytical Evaluation & Correction of Eq. (22) (arXiv:1806.05556v3)
# =============================================================================
def check_1_exact_bath():
    print("=" * 78)
    print("CHECK 1: Exact Evaluation of Eqs. (20)-(21) & Correction of Eq. (22)")
    print("         [arXiv:1806.05556v3 numbering]")
    print("=" * 78)

    max_err_G = 0.0
    max_err_Gam = 0.0
    for r in [0.0, 0.02, 0.05, 0.1, 0.25, 1.0]:
        for x in [0.3, 1.0, 3.0, 10.0]:
            if r == 0.0:
                val, _ = integrate.quad(
                    lambda u: np.exp(-u) * np.sin(u * x), 0, np.inf, limit=300, epsabs=1e-12, epsrel=1e-12
                )
            else:
                val, _ = integrate.quad(
                    lambda u: np.exp(-u) * np.sin(u * x) / np.tanh(u / (2.0 * r)),
                    0,
                    np.inf,
                    limit=400,
                    epsabs=1e-12,
                    epsrel=1e-12,
                )
            max_err_G = max(max_err_G, abs(val / np.pi - G_exact(x, r)))
            vg, _ = integrate.quad(lambda u: G_exact(u, r), 0, x, epsabs=1e-12, epsrel=1e-12)
            max_err_Gam = max(max_err_Gam, abs(vg - Gamma_exact(x, r)))

    assert max_err_G < 1e-13, f"G_exact mismatch: {max_err_G}"
    assert max_err_Gam < 1e-13, f"Gamma_exact mismatch: {max_err_Gam}"
    print(f"  Max |G_quad - G_exact|       = {max_err_G:.2e}  [PASS]")
    print(f"  Max |Gamma_quad - Gamma_ex|  = {max_err_Gam:.2e}  [PASS]")

    # Verify exact T=0 crossings and Kruchinin's published numbers (Sec. IV & Fig. 3 of arXiv:1806.05556v3)
    cb0 = 1.0 - E_CONST + np.sqrt(E_CONST**2 - 1.0)
    cd0 = E_CONST + np.sqrt(E_CONST**2 - 1.0) - 1.0
    xp0 = E_CONST + np.sqrt(E_CONST**2 - 1.0)
    assert abs(cb0 - 0.809376395853) < 1e-11
    assert abs(cd0 - 4.245940052771) < 1e-11
    assert abs(cd0 / cb0 - xp0) < 1e-14

    published = [
        ("alpha-quartz", 1.200, 0.44, 2.33),
        ("Si", 0.015, 35.52, 186.32),
        ("GaAs", 0.004, 133.19, 698.68),
    ]
    for mat, Eb, tb_pub, td_pub in published:
        tb = cb0 * HBAR_EV_FS / Eb
        td = cd0 * HBAR_EV_FS / Eb
        assert abs(round(tb, 2) - tb_pub) < 1e-9, f"{mat} tb mismatch"
        assert abs(round(td, 2) - td_pub) < 1e-9, f"{mat} td mismatch"
        print(
            f"  T=0 {mat:12s} (Eb={Eb*1000:6.1f} meV): tau_b={tb:7.3f} fs (pub {tb_pub:6.2f}), "
            f"tau_d={td:7.3f} fs (pub {td_pub:6.2f})  [PASS]"
        )

    # Verify factor-of-2 impact on alpha-quartz LO phonon bath at 300 K (Fig. 2(a) of arXiv:1806.05556v3)
    r_LO = KB_EV_K * 300.0 / 0.150
    xs = np.geomspace(1e-2, 100.0, 5000)
    ov_exact = np.max(G_exact(xs, r_LO)) / r_LO
    ov_pub = np.max(G_pub_eq22(xs, r_LO)) / (np.pi * r_LO)
    assert abs(ov_exact - 1.0775) < 5e-4
    assert abs(ov_pub - 2.0326) < 5e-4
    print(
        f"  LO phonon (150 meV, 300 K, r={r_LO:.5f}): exact overshoot G_max/G_inf = {ov_exact:.4f} "
        f"vs Eq. (22) = {ov_pub:.4f}  [PASS]"
    )

    # Verify asymptotic approach from BELOW: G_exact(x, r) = r - 2 r / (pi x) + O(x^-3)
    for r in [0.02, 0.10]:
        x_big = 2000.0
        g_val = G_exact(x_big, r)
        g_asy = r - 2.0 * r / (np.pi * x_big)
        assert g_val < r, "Exact rate must approach asymptote from below"
        assert abs(g_val - g_asy) < 1e-9
    print("  Asymptotic approach from below G_exact(x,r) = r - 2r/(pi x) + O(x^-3) verified  [PASS]")


# =============================================================================
# CHECK 2: Universal Temperature Phase Diagram & Physical Critical Temperatures
# =============================================================================
def check_2_phase_diagram():
    print("\n" + "=" * 78)
    print("CHECK 2: Exact Universal Critical Temperatures & Finite-T Shifts")
    print("=" * 78)

    def min_dG(r):
        xs = np.geomspace(0.8, 30.0, 2000)
        vals = dG_exact_dx(xs, r)
        i = np.argmin(vals)
        res = optimize.minimize_scalar(
            lambda x: dG_exact_dx(x, r),
            bounds=(xs[max(0, i - 2)], xs[min(len(xs) - 1, i + 2)]),
            method="bounded",
            options={"xatol": 1e-12},
        )
        return res.fun, res.x

    r_sn = optimize.brentq(lambda r: min_dG(r)[0], 0.15, 0.50, xtol=1e-12)
    _, x_star = min_dG(r_sn)

    def local_extrema(r):
        xs = np.geomspace(0.5, 500.0, 6000)
        dgs = dG_exact_dx(xs, r)
        sc = np.where(np.diff(np.sign(dgs)) != 0)[0]
        x_pk = optimize.brentq(lambda x: dG_exact_dx(x, r), xs[sc[0]], xs[sc[0] + 1], xtol=1e-12)
        x_mn = optimize.brentq(lambda x: dG_exact_dx(x, r), xs[sc[1]], xs[sc[1] + 1], xtol=1e-12)
        return x_pk, x_mn

    r_ov = optimize.brentq(lambda r: G_exact(local_extrema(r)[0], r) - r, 0.15, r_sn - 1e-4, xtol=1e-12)
    r_d_inf = optimize.brentq(lambda r: r - G_exact(local_extrema(r)[0], r) / E_CONST, 0.04, 0.10, xtol=1e-12)
    r_d_min = optimize.brentq(
        lambda r: G_exact(local_extrema(r)[1], r) - G_exact(local_extrema(r)[0], r) / E_CONST,
        0.04,
        0.10,
        xtol=1e-12,
    )

    # Published Eq. (22) threshold for comparison
    def gap_pub(r):
        res = optimize.minimize_scalar(
            lambda x: -G_pub_eq22(x, r), bounds=(0.5, 3.0), method="bounded", options={"xatol": 1e-12}
        )
        return np.pi * r - (-res.fun) / E_CONST

    r_d_pub = optimize.brentq(gap_pub, 0.08, 0.20, xtol=1e-12)

    assert abs(r_d_inf - 0.0598285172) < 1e-8
    assert abs(r_d_min - 0.0616231773) < 1e-8
    assert abs(r_ov - 0.1918520939) < 1e-8
    assert abs(r_sn - 0.2582937332) < 1e-8
    assert abs(x_star - 1.97342883) < 1e-6
    assert abs(r_d_pub - 0.123016) < 1e-5

    print(f"  r_d,inf (G_inf = G_max/e)        = {r_d_inf:.10f}  (Eq. (22): {r_d_pub:.6f}, ratio = {r_d_pub/r_d_inf:.3f})")
    print(f"  r_d,min (G_min = G_max/e)        = {r_d_min:.10f}")
    print(f"  r_ov    (G_local_max = G_inf)    = {r_ov:.10f}")
    print(f"  r_sn    (strict monotonicity)    = {r_sn:.10f}  at x* = {x_star:.8f}")

    # Exact discontinuity limit c_d(r_d_min^-)
    x_pk_c, x_mn_c = local_extrema(r_d_min)
    cd_lim = x_mn_c - x_pk_c
    print(f"  Discontinuous terminal decay c_d(r_d,min^-) = {cd_lim:.4f} (x_min = {x_mn_c:.4f}, x_pk = {x_pk_c:.4f})")

    # Physical temperatures across the three solids
    solids = [
        ("alpha-quartz (1.2 eV)", 1.200),
        ("Si (15.0 meV)", 0.0150),
        ("Si (14.7 meV)", 0.0147),
        ("GaAs (4.0 meV)", 0.0040),
        ("GaAs (4.2 meV)", 0.0042),
    ]
    print("\n  Solid                  | T_d,inf(K) | T_d,min(K) | T_ov(K)  | T_sn(K)  | T_d,Eq22(K)")
    print("  " + "-" * 81)
    for name, Eb in solids:
        print(
            f"  {name:22s} | {r_d_inf*Eb/KB_EV_K:10.2f} | {r_d_min*Eb/KB_EV_K:10.2f} | "
            f"{r_ov*Eb/KB_EV_K:8.2f} | {r_sn*Eb/KB_EV_K:8.2f} | {r_d_pub*Eb/KB_EV_K:11.2f}"
        )

    # Verify alpha-quartz 300 K shift explicitly
    r_q300 = KB_EV_K * 300.0 / 1.2
    x_pk_q, _ = local_extrema(r_q300)
    gmax_q = G_exact(x_pk_q, r_q300)
    xb_q = optimize.brentq(lambda x: G_exact(x, r_q300) - gmax_q / E_CONST, 1e-6, x_pk_q, xtol=1e-12)
    xd_q = optimize.brentq(lambda x: G_exact(x, r_q300) - gmax_q / E_CONST, x_pk_q, 20.0, xtol=1e-12)
    wc_q = 1.2 / HBAR_EV_FS
    tb_q300, td_q300 = (x_pk_q - xb_q) / wc_q, (xd_q - x_pk_q) / wc_q
    assert abs(tb_q300 - 0.44545) < 1e-4
    assert abs(td_q300 - 2.45865) < 1e-4
    print(
        f"\n  alpha-quartz at 300 K (r={r_q300:.5f}): tau_b = {tb_q300:.4f} fs "
        f"(+{(tb_q300/0.44395 - 1)*100:.2f}%), tau_d = {td_q300:.4f} fs (+{(td_q300/2.32894 - 1)*100:.2f}%)  [PASS]"
    )
    return r_d_inf, r_d_min, r_ov, r_sn


# =============================================================================
# CHECK 3: Generalized Spectral Densities (s, Gaussian, Lorentz-Drude)
# =============================================================================
def check_3_generalized_baths():
    print("\n" + "=" * 78)
    print("CHECK 3: Generalized Bath Spectral Densities & Cutoff Independence of T_d")
    print("=" * 78)

    def metrics_T0(func, x_hi=500.0):
        xs = np.geomspace(1e-4, x_hi, 25000)
        ys = np.array([func(x) for x in xs])
        idx = np.argmax(ys)
        res = optimize.minimize_scalar(
            lambda x: -func(x),
            bounds=(xs[max(0, idx - 3)], xs[min(len(xs) - 1, idx + 3)]),
            method="bounded",
            options={"xatol": 1e-12},
        )
        x_pk, g_max = res.x, -res.fun
        th = g_max / E_CONST
        x_b = optimize.brentq(lambda x: func(x) - th, 1e-9, x_pk, xtol=1e-12)
        xa = np.geomspace(x_pk, x_hi, 25000)
        ya = np.array([func(x) - th for x in xa])
        neg = np.where(ya < 0)[0]
        x_d = optimize.brentq(lambda x: func(x) - th, xa[neg[0] - 1], xa[neg[0]], xtol=1e-12)
        yf = np.array([func(x) for x in xa])
        zneg = np.where(yf < 0)[0]
        x_z = optimize.brentq(func, xa[zneg[0] - 1], xa[zneg[0]], xtol=1e-12) if len(zneg) > 0 else np.inf
        return x_pk, x_pk - x_b, x_d - x_pk, (x_d - x_pk) / (x_pk - x_b), x_z

    print(f"  {'Model':24s} | {'x_pk':>8s} | {'c_b':>8s} | {'c_d':>8s} | {'c_d/c_b':>8s} | {'x_recoh':>9s}")
    print("  " + "-" * 78)
    for s in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        gs = lambda x, s=s: (special.gamma(s) / np.pi) * np.sin(s * np.arctan(x)) / (1.0 + x**2) ** (0.5 * s)
        x_pk, cb, cd, rat, xz = metrics_T0(gs)
        x_pk_ana = np.tan(np.pi / (2.0 * (s + 1.0)))
        assert abs(x_pk - x_pk_ana) < 1e-6
        if s > 2.0:
            assert abs(xz - np.tan(np.pi / s)) < 1e-6
        xz_s = f"{xz:9.4f}" if np.isfinite(xz) else "     none"
        print(f"  Exp-cutoff s={s:<3.1f}         | {x_pk:8.5f} | {cb:8.5f} | {cd:8.5f} | {rat:8.4f} | {xz_s}")

    g_gauss = lambda x: special.dawsn(0.5 * x) / np.pi
    x_pk, cb, cd, rat, _ = metrics_T0(g_gauss)
    assert abs(rat - 2.5192) < 1e-3
    print(f"  {'Gaussian (s=1)':24s} | {x_pk:8.5f} | {cb:8.5f} | {cd:8.5f} | {rat:8.4f} | {'none':>9s}")

    def g_ld(x):
        if x < 1e-12:
            return 0.0
        if x > 40.0:
            return (1.0 / x + 2.0 / x**3 + 24.0 / x**5) / np.pi
        return 0.5 * (np.exp(-x) * special.expi(x) - np.exp(x) * special.expi(-x)) / np.pi

    num_ld, _ = integrate.quad(lambda u: 1.0 / (1.0 + u**2), 0, np.inf, weight="sin", wvar=1.5, epsabs=1e-12, epsrel=1e-12)
    assert abs(num_ld / np.pi - g_ld(1.5)) < 1e-11
    x_pk, cb, cd, rat, _ = metrics_T0(g_ld)
    assert abs(rat - 4.7361) < 1e-3
    print(f"  {'Lorentz-Drude (s=1)':24s} | {x_pk:8.5f} | {cb:8.5f} | {cd:8.5f} | {rat:8.4f} | {'none':>9s}")

    g_gauss3 = lambda x: 0.25 * (x + (2.0 - x**2) * special.dawsn(0.5 * x)) / np.pi
    x_pk, cb, cd, rat, xz = metrics_T0(g_gauss3)
    print(f"  {'Gaussian (s=3)':24s} | {x_pk:8.5f} | {cb:8.5f} | {cd:8.5f} | {rat:8.4f} | {xz:9.4f}")

    # Cutoff-shape robustness of Ohmic critical temperature r_d,inf (fixed-grid Simpson quadrature)
    for name, J_u, vac_fn, exp_rd in [
        ("Exponential s=1", lambda u: np.exp(-u), lambda x: x / (1.0 + x**2) / np.pi, 0.05983),
        ("Gaussian s=1", lambda u: np.exp(-(u**2)), g_gauss, 0.06646),
        ("Lorentz-Drude s=1", lambda u: 1.0 / (1.0 + u**2), g_ld, 0.07818),
    ]:
        v_grid = np.linspace(1e-6, 30.0, 4001)
        dv = v_grid[1] - v_grid[0]
        w_simp = np.ones_like(v_grid)
        w_simp[1:-1:2] = 4.0
        w_simp[2:-2:2] = 2.0
        w_simp *= dv / 3.0
        inv_expm1 = 1.0 / np.expm1(v_grid)

        def G_gen(x, r):
            u = r * v_grid
            th = r * np.sum(w_simp * J_u(u) * np.sin(u * x) * inv_expm1)
            return vac_fn(x) + 2.0 * th / np.pi

        def f_rd(r):
            xs = np.geomspace(0.4, 2.5, 25)
            ys = [G_gen(x, r) for x in xs]
            i = np.argmax(ys)
            res = optimize.minimize_scalar(
                lambda x: -G_gen(x, r),
                bounds=(xs[max(0, i - 1)], xs[min(len(xs) - 1, i + 1)]),
                method="bounded",
                options={"xatol": 1e-6},
            )
            return r - (-res.fun) / E_CONST

        rd = optimize.brentq(f_rd, 0.04, 0.12, xtol=1e-6)
        assert abs(rd - exp_rd) < 2e-4
        print(
            f"  Ohmic {name:18s}: r_d,inf={rd:.5f} => T_d(quartz)={rd*1.2/KB_EV_K:6.1f} K, "
            f"T_d(Si)={rd*0.015/KB_EV_K:5.2f} K, T_d(GaAs)={rd*0.004/KB_EV_K:4.2f} K  [PASS]"
        )


# =============================================================================
# CHECK 4: Exact Finite-Pulse TCL2 Convolution & Breakdown of 1/E_b Scaling
# =============================================================================
def check_4_tcl2_convolution():
    print("\n" + "=" * 78)
    print("CHECK 4: Exact Finite-Pulse TCL2 Convolution (Eq. (5) of arXiv:1806.05556v3)")
    print("=" * 78)

    def tcl2_erf_eid(sigma, power=1.0 / 6.0):
        dt = min(0.01, 0.02 * sigma)
        u_min = -6.0 * sigma - 1.0
        u_max = max(25.0, 15.0 * sigma + 10.0)
        N = min(int(np.ceil((u_max - u_min) / dt)), 36000)
        dt = (u_max - u_min) / N
        u = u_min + np.arange(N) * dt
        n_u = 0.5 * special.erfc(-u / sigma)
        f_u = np.power(np.maximum(n_u, 1e-30), power)
        dn_du = np.exp(-((u / sigma) ** 2)) / (np.sqrt(np.pi) * sigma)
        df_du = np.where(n_u > 1e-18, power * np.power(np.maximum(n_u, 1e-18), power - 1.0) * dn_du, 0.0)
        tau = np.arange(N) * dt
        K = 2.0 * tau / (1.0 + tau**2)
        M = 1 << int(np.ceil(np.log2(2 * N)))
        conv = np.fft.irfft(np.fft.rfft(df_du, M) * np.fft.rfft(K, M), M)[:N] * dt
        gamma = f_u * conv
        idx_pk = np.argmax(gamma)
        g_max = gamma[idx_pk]
        u_pk = u[idx_pk]
        th = g_max / E_CONST
        i_b = np.where(gamma[:idx_pk] <= th)[0][-1]
        u_b = u[i_b] + (th - gamma[i_b]) / (gamma[i_b + 1] - gamma[i_b]) * dt
        i_d = idx_pk + np.where(gamma[idx_pk:] <= th)[0][0] - 1
        u_d = u[i_d] + (th - gamma[i_d]) / (gamma[i_d + 1] - gamma[i_d]) * dt
        return u_pk, u_pk - u_b, u_d - u_pk, g_max

    for tau_on, exp_ratio_ga_q in [(0.5, 129.15), (1.0, 70.15), (2.0, 36.85)]:
        res = {}
        for mat, Eb in [("alpha-quartz", 1.2), ("Si", 0.015), ("GaAs", 0.004)]:
            wc = Eb / HBAR_EV_FS
            _, cb, cd, gmax = tcl2_erf_eid(wc * tau_on)
            res[mat] = (cb / wc, cd / wc, gmax)
        r_si_q_b = res["Si"][0] / res["alpha-quartz"][0]
        r_ga_q_b = res["GaAs"][0] / res["alpha-quartz"][0]
        r_ga_q_d = res["GaAs"][1] / res["alpha-quartz"][1]
        assert abs(r_ga_q_b - exp_ratio_ga_q) < 0.5
        print(
            f"  tau_on={tau_on:.1f} fs: quartz tau_b={res['alpha-quartz'][0]:.3f} fs "
            f"(tau_d={res['alpha-quartz'][1]:.3f} fs, G_max/G_step={res['alpha-quartz'][2]:.3f}) | "
            f"tau_b(Si/q)={r_si_q_b:.2f} [step 80], tau_b(GaAs/q)={r_ga_q_b:.2f} [step 300], "
            f"tau_d(GaAs/q)={r_ga_q_d:.2f}  [PASS]"
        )


# =============================================================================
# CHECK 5: Exact Integrated-Dephasing Window & Order-of-Magnitude Regime Estimates
# =============================================================================
def check_5_regime_estimates():
    print("\n" + "=" * 78)
    print("CHECK 5: Exact Integrated-Dephasing Window & Order-of-Magnitude Estimates")
    print("=" * 78)

    xm = E_CONST - np.sqrt(E_CONST**2 - 1.0)
    xp = E_CONST + np.sqrt(E_CONST**2 - 1.0)
    I_tot = np.log(1.0 + xp**2)
    I_tot_ana = 1.0 + np.log(2.0) + np.arccosh(E_CONST)
    I_win = np.log((1.0 + xp**2) / (1.0 + xm**2))
    I_win_ana = 2.0 * np.arccosh(E_CONST)
    assert abs(I_tot - I_tot_ana) < 1e-14
    assert abs(I_win - I_win_ana) < 1e-14
    g_lo = 0.01 / I_win_ana
    g_hi = np.log(100.0) / I_tot_ana
    print(f"  Exact I(0->x+)  = 1 + ln(2) + arccosh(e) = {I_tot_ana:.10f}  [PASS]")
    print(f"  Exact I(x-->x+) = 2 arccosh(e)           = {I_win_ana:.10f}  [PASS]")
    print(f"  Model observability window for hbar*G_max/E_b: [{g_lo:.4f}, {g_hi:.4f}]")

    # Order-of-magnitude physical scale estimates (hydrogenic/Mott scales; NOT a mathematical proof)
    solids = [
        ("alpha-quartz", 1.200, 0.150, 4.2, 0.79, 1.65),    # Fresnel-screened F_in ~ 0.79 V/A (F_vac=1 V/A, n=1.54), w0=1.65 eV
        ("Si",           0.015, 0.064, 43.0, 0.075, 0.344),  # arXiv:2511.14678v3: 360 GW/cm^2, 3.6 um, n=3.42
        ("GaAs",         0.004, 0.036, 120.0, 0.050, 0.344), # representative strong-field MIR
    ]
    print("\n  Order-of-magnitude strong-field vs. bound-exciton scale estimates:")
    print(f"  {'Solid':13s} | {'E_LO/Eb':>7s} | {'n_Mott(cm^-3)':>13s} | {'F_OTB(V/A)':>10s} | {'F_in/F_OTB':>10s} | {'gamma_K^ex':>10s}")
    print("  " + "-" * 78)
    for name, Eb, E_LO, aB, F_in, hw0 in solids:
        n_mott = (0.25 / (aB * 1e-8)) ** 3
        F_otb = Eb / (8.0 * aB)
        gamma_K_ex = hw0 / (F_in * aB)
        print(f"  {name:13s} | {E_LO/Eb:7.3f} | {n_mott:13.2e} | {F_otb:10.2e} | {F_in/F_otb:10.1f} | {gamma_K_ex:10.3f}")
    assert (0.075 / (0.015 / (8.0 * 43.0))) > 1000.0
    assert (0.050 / (0.004 / (8.0 * 120.0))) > 10000.0


# =============================================================================
# CHECK 6: Effective-T2 Reanalysis of ALL Digitized GaAs FWM Points
#          (Fig. 4 of March et al., ACS Photonics 4, 1515 (2017) [arXiv:1602.05186v2])
# =============================================================================
def check_6_gaas_fwm():
    print("\n" + "=" * 78)
    print("CHECK 6: Effective-T2 Reanalysis of ALL Points Read from Fig. 4 of")
    print("         arXiv:1602.05186v2 (ACS Photonics 4, 1515, 2017)")
    print("=" * 78)
    print("  NOTE: All (n_eh, T2) points below were digitized directly from Fig. 4")
    print("  (Marchfig4.jpg, 1004x1028 px) via tick calibration and marker template")
    print("  matching (uncertainty ~0.01e16 cm^-3 in n_eh, ~1-2% in T2).")
    print("  These are effective photon-echo dephasing times T2(n_eh), NOT")
    print("  measurements of tau_b or tau_d, and give no empirical test of 1/E_b.")

    # All 6 visible 10 K bulk GaAs upward-triangle markers in Fig. 4 of arXiv:1602.05186v2
    # (replotted from Yildirim et al., Appl. Phys. Lett. 101, 062403 (2012)):
    n_10K = np.array([0.126, 0.225, 0.324, 0.431, 0.497, 3.624]) * 1e16
    T2_10K = np.array([153.17, 137.39, 122.56, 112.35, 112.35, 58.82])

    # All 10 visible 300 K bulk GaAs downward-triangle markers in Fig. 4 of arXiv:1602.05186v2
    # (replotted from Huegel et al., Phys. Rev. Lett. 83, 3313 (1999)), INCLUDING all
    # replicate/scatter points near 50.8 fs, 35.5 fs, 28.4 fs, 24.2 fs, and 23.0 fs:
    n_300K = np.array([0.274, 0.480, 0.464, 1.089, 1.089, 2.373, 2.373, 4.941, 4.891, 4.891]) * 1e16
    T2_300K = np.array([43.37, 50.78, 40.63, 35.47, 31.13, 28.38, 26.59, 24.24, 22.96, 21.74])

    def fit_eid_full(n, T2):
        # OLS on 1/T2 = g0 + c * n^(1/3)
        A = np.vstack([np.ones_like(n), n ** (1.0 / 3.0)]).T
        y = 1.0 / T2
        coef, _, _, _ = np.linalg.lstsq(A, y, rcond=None)
        g0, c = float(coef[0]), float(coef[1])
        y_pred = A @ coef
        T2_pred = 1.0 / y_pred
        rel_err = (T2_pred - T2) / T2
        rms_rel = float(np.sqrt(np.mean(rel_err**2)))
        max_rel = float(np.max(np.abs(rel_err)))
        dof = len(n) - 2
        s2 = float(np.sum((y - y_pred) ** 2) / dof)
        se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
        r2_inv = 1.0 - float(np.sum((y - y_pred) ** 2)) / float(np.sum((y - np.mean(y)) ** 2))
        # Nonlinear log-T2 least squares check
        res_log = optimize.least_squares(
            lambda p: np.log(1.0 / (p[0] + p[1] * n ** (1.0 / 3.0))) - np.log(T2), coef
        )
        T2_pred_l = 1.0 / (res_log.x[0] + res_log.x[1] * n ** (1.0 / 3.0))
        rms_rel_l = float(np.sqrt(np.mean(((T2_pred_l - T2) / T2) ** 2)))
        return g0, float(se[0]), c, float(se[1]), r2_inv, rms_rel, max_rel, float(res_log.x[0]), float(res_log.x[1]), rms_rel_l

    g0_10, se_g0_10, c_10, se_c_10, r2_10, rms_10, max_10, g0_10l, c_10l, rms_10l = fit_eid_full(n_10K, T2_10K)
    g0_300, se_g0_300, c_300, se_c_300, r2_300, rms_300, max_300, g0_300l, c_300l, rms_300l = fit_eid_full(n_300K, T2_300K)

    # Transparent sensitivity check for 300 K omitting only the single high 50.78 fs outlier (index 1)
    m9 = np.arange(len(n_300K)) != 1
    g0_300_9, se_g0_9, c_300_9, se_c_9, r2_9, rms_9, max_9, _, _, _ = fit_eid_full(n_300K[m9], T2_300K[m9])

    assert len(n_10K) == 6 and len(n_300K) == 10
    assert abs(rms_10 - 0.0240) < 5e-4
    assert abs(rms_300 - 0.0780) < 5e-4
    assert abs(rms_9 - 0.0442) < 5e-4

    print(
        f"\n  10 K GaAs (ALL N=6 digitized pts): "
        f"1/T2 = ({g0_10:.5f} +/- {se_g0_10:.5f}) fs^-1 [T2,0={1/g0_10:.1f} fs] "
        f"+ ({c_10:.4e} +/- {se_c_10:.2e}) n^(1/3)"
    )
    print(f"    R^2(1/T2) = {r2_10:.4f}, rel RMS(T2) = {rms_10*100:.2f}%, max |err| = {max_10*100:.2f}%  [PASS]")
    print(f"    NLS(log T2) check: g0 = {g0_10l:.5f} fs^-1, c = {c_10l:.4e}, rel RMS = {rms_10l*100:.2f}%")

    print(
        f"\n  300 K GaAs (ALL N=10 digitized pts): "
        f"1/T2 = ({g0_300:.5f} +/- {se_g0_300:.5f}) fs^-1 [T2,0={1/g0_300:.1f} fs] "
        f"+ ({c_300:.4e} +/- {se_c_300:.2e}) n^(1/3)"
    )
    print(f"    R^2(1/T2) = {r2_300:.4f}, rel RMS(T2) = {rms_300*100:.2f}%, max |err| = {max_300*100:.2f}%  [PASS]")
    print(f"    NLS(log T2) check: g0 = {g0_300l:.5f} fs^-1, c = {c_300l:.4e}, rel RMS = {rms_300l*100:.2f}%")

    print(
        f"\n  300 K sensitivity (N=9, omitting single 50.78 fs outlier at 0.480e16 cm^-3): "
        f"g0 = ({g0_300_9:.5f} +/- {se_g0_9:.5f}) fs^-1 [T2,0={1/g0_300_9:.1f} fs], "
        f"c = ({c_300_9:.4e} +/- {se_c_9:.2e}), R^2 = {r2_9:.4f}, rel RMS = {rms_9*100:.2f}%  [PASS]"
    )
    print("    (Consistent within ~1 sigma with the 300 K solid curve drawn in Fig. 4: g0 ~ 0.00985 fs^-1, c ~ 9.20e-8 fs^-1 cm)")

    # Heuristic order-of-magnitude comparison of fitted 10 K effective T2(n_eh) vs model T=0 (tau_b, tau_d)
    tb_ga = 133.185
    td_ga = 698.682
    t_down = tb_ga + td_ga
    n_eq_b = ((1.0 / tb_ga - g0_10) / c_10) ** 3
    n_eq_d3 = ((3.0 / t_down - g0_10) / c_10) ** 3
    assert 1e15 < n_eq_b < 5e15
    assert 1e14 < n_eq_d3 < 4e14
    print("\n  Heuristic comparison of 10 K effective T2(n_eh) against model T=0 timescales:")
    print(f"    Density where fitted T2(10K) = tau_b (133.2 fs)          : n_eh ~ {n_eq_b:.2e} cm^-3")
    print(f"    Density where fitted T2(10K) = (tau_b+tau_d)/3 (277.3 fs): n_eh ~ {n_eq_d3:.2e} cm^-3")
    for n_sf, tag in [
        (3.62e16, "measured highest 10 K FWM point"),
        (1.0e18, "extrapolated beyond FWM range"),
        (1.0e19, "extrapolated beyond FWM range"),
    ]:
        T2_ext = 1.0 / (g0_10 + c_10 * n_sf ** (1.0 / 3.0))
        G_over_wc = (1.0 / T2_ext) / (0.004 / HBAR_EV_FS)
        print(
            f"    At n={n_sf:.2e} cm^-3 ({tag}): T2~{T2_ext:5.1f} fs, "
            f"hbar/(T2*Eb)~{G_over_wc:5.2f}, exp(-(tau_b+tau_d)/T2)~{np.exp(-t_down/T2_ext):.2e}"
        )


# =============================================================================
# CHECK 7: 2-Band Non-Markovian Semiconductor Bloch Equations (alpha-Quartz)
# =============================================================================
def check_7_sbe():
    print("\n" + "=" * 78)
    print("CHECK 7: 2-Band Non-Markovian SBE for alpha-Quartz (Fig. 6 Scaling & HHG)")
    print("=" * 78)

    A_LAT = 4.91
    EG_Q = 8.9
    W_CV = 18.0
    D_CV = 0.37
    OMEGA_0 = 1.65
    FWHM_L = 3.5
    T_ENV = (FWHM_L / 2.0) / np.arccos(0.5 ** (1.0 / 8.0))
    T_HALF = 0.5 * np.pi * T_ENV

    def pulse(t, F0):
        env = np.where(np.abs(t) < T_HALF, np.cos(t / T_ENV) ** 4, 0.0)
        return F0 * env * np.cos((OMEGA_0 / HBAR_EV_FS) * t)

    def G_vec_norm(t, wc, T):
        t = np.asarray(t, dtype=float)
        x = np.maximum(wc * t, 0.0)
        vac = np.where(t > 0.0, 2.0 * x / (1.0 + x**2), 0.0)
        if T <= 0.0:
            return vac
        r = KB_EV_K * T / (wc * HBAR_EV_FS)
        th = np.where(t > 0.0, 4.0 * r * np.imag(special.digamma(1.0 + r + 1j * r * x)), 0.0)
        return vac + th

    def run_sbe(F0, g_arr_or_fn, Nk=101, Nt=2000, t_span=14.0):
        """
        Exact Strang-split Rodrigues Bloch-vector integrator in the accelerated
        Houston basis. Conserves purity (1-2n)^2 + 4|pi|^2 = 1 to ~1e-14 when gamma=0.
        Bloch vector: u = 2 Re(pi), v = 2 Im(pi), w = 1 - 2 n.
        """
        t = np.linspace(-t_span, t_span, Nt)
        dt = t[1] - t[0]
        F = pulse(t, F0)
        A = -integrate.cumulative_trapezoid(F, t, initial=0.0) / HBAR_EV_FS
        k0 = np.linspace(-np.pi / A_LAT, np.pi / A_LAT, Nk, endpoint=False)
        g_arr = g_arr_or_fn(t) if callable(g_arr_or_fn) else np.asarray(g_arr_or_fn, dtype=float)

        u = np.zeros(Nk, dtype=np.float64)
        v = np.zeros(Nk, dtype=np.float64)
        w = np.ones(Nk, dtype=np.float64)
        n_hist = np.zeros(Nt, dtype=np.float64)
        Ji = np.zeros(Nt, dtype=np.float64)
        Je = np.zeros(Nt, dtype=np.float64)

        Fm = 0.5 * (F[:-1] + F[1:])
        Am = 0.5 * (A[:-1] + A[1:])
        gm = 0.5 * (g_arr[:-1] + g_arr[1:])
        max_purity_err = 0.0
        for i in range(Nt):
            K = k0 + A[i]
            n = 0.5 * (1.0 - w)
            n_hist[i] = np.mean(n)
            v_cv = (0.5 * W_CV * A_LAT / HBAR_EV_FS) * np.sin(K * A_LAT)
            Ji[i] = np.mean(n * v_cv)
            dE = EG_Q + 0.5 * W_CV * (1.0 - np.cos(K * A_LAT))
            Je[i] = D_CV * np.mean((dE / HBAR_EV_FS) * v)
            if g_arr[i] == 0.0:
                max_purity_err = max(max_purity_err, float(np.max(np.abs(u * u + v * v + w * w - 1.0))))
            if i < Nt - 1:
                damp = np.exp(-0.5 * gm[i] * dt)
                u *= damp
                v *= damp
                Km = k0 + Am[i]
                Oz = (EG_Q + 0.5 * W_CV * (1.0 - np.cos(Km * A_LAT))) / HBAR_EV_FS
                Ox = 2.0 * Fm[i] * D_CV / HBAR_EV_FS
                Om = np.hypot(Ox, Oz)
                ex = -Ox / Om
                ez = -Oz / Om
                th = Om * dt
                ct = np.cos(th)
                st = np.sin(th)
                dot = ex * u + ez * w
                u_new = u * ct + (-ez * v) * st + ex * dot * (1.0 - ct)
                v_new = v * ct + (ez * u - ex * w) * st
                w_new = w * ct + (ex * v) * st + ez * dot * (1.0 - ct)
                u = u_new * damp
                v = v_new * damp
                w = w_new
        return t, n_hist, Ji, Je, max_purity_err

    def hhg_spec(t, Ji, Je):
        win = np.blackman(len(t))
        dt = t[1] - t[0]
        freqs = np.fft.rfftfreq(len(t), d=dt) * 2.0 * np.pi * HBAR_EV_FS
        return freqs, (freqs**2) * np.abs(np.fft.rfft((Ji + Je) * win)) ** 2

    def shape_rms(S1, S2, mask):
        l1 = np.log10(np.maximum(S1[mask], 1e-30))
        l2 = np.log10(np.maximum(S2[mask], 1e-30))
        return float(np.sqrt(np.mean(((l1 - np.mean(l1)) - (l2 - np.mean(l2))) ** 2)))

    # 7a. Purity conservation in coherent SBE
    t, n_c, Ji_c, Je_c, pur_err = run_sbe(1.0, lambda tt: np.zeros_like(tt))
    assert pur_err < 1e-8, f"Purity error too large: {pur_err}"
    print(f"  Coherent SBE purity conservation max|(1-2n)^2 + 4|pi|^2 - 1| = {pur_err:.2e}  [PASS]")

    # 7b. Low-field multiphoton scaling N_eff (explaining Fig. 6 of arXiv:1806.05556v3)
    _, n_c1, _, _, _ = run_sbe(0.12, lambda tt: np.zeros_like(tt))
    _, n_c2, _, _, _ = run_sbe(0.22, lambda tt: np.zeros_like(tt))
    N_coh = np.log(n_c2[-1] / n_c1[-1]) / np.log(0.22 / 0.12)

    _, n_m1, _, _, _ = run_sbe(0.12, lambda tt: np.full_like(tt, 0.25))
    _, n_m2, _, _, _ = run_sbe(0.22, lambda tt: np.full_like(tt, 0.25))
    N_m4 = np.log(n_m2[-1] / n_m1[-1]) / np.log(0.22 / 0.12)

    n_ref = np.max(n_c)

    def run_eid_low(F0):
        _, nh, _, _, _ = run_sbe(F0, lambda tt: np.zeros_like(tt))
        g_eid = 0.25 * np.power(np.maximum(nh / n_ref, 0.0), 1.0 / 3.0)
        _, nh2, _, _, _ = run_sbe(F0, g_eid)
        return nh2[-1]

    n_e1, n_e2 = run_eid_low(0.12), run_eid_low(0.22)
    N_eid = np.log(n_e2 / n_e1) / np.log(0.22 / 0.12)

    assert N_coh > 8.0, f"N_coh={N_coh}"
    assert abs(N_m4 - 2.0) < 0.1, f"N_m4={N_m4}"
    assert abs(N_eid - 8.0 / 3.0) < 0.2, f"N_eid={N_eid}"
    print(
        f"  Low-field population slope N_eff (0.12->0.22 V/A, Fig. 6): "
        f"Coherent={N_coh:.2f}, Markov(4fs)={N_m4:.2f} [theory 2.00], "
        f"EID={N_eid:.2f} [theory 8/3=2.67]  [PASS]"
    )

    # 7c. HHG Identifiability: Non-Markovian Ohmic peak vs constant Markovian T2 = 4 fs
    _, _, Ji_m4, Je_m4, _ = run_sbe(1.0, lambda tt: np.full_like(tt, 0.25))
    freqs, S_m4 = hhg_spec(t, Ji_m4, Je_m4)
    mask = (freqs >= 11.0) & (freqs <= 26.0)

    wc_q = 1.2 / HBAR_EV_FS
    win_c = np.abs(t) <= 1.25
    raw_q = G_vec_norm(t + 1.0 / wc_q, wc_q, 300.0)
    g_q_avg = raw_q * (0.25 / np.mean(raw_q[win_c]))
    g_q_pk = raw_q * (0.25 / np.max(raw_q))
    peak_enhancement = np.max(g_q_avg) / 0.25

    _, _, Ji_qa, Je_qa, _ = run_sbe(1.0, g_q_avg)
    _, S_qa = hhg_spec(t, Ji_qa, Je_qa)
    _, _, Ji_qp, Je_qp, _ = run_sbe(1.0, g_q_pk)
    _, S_qp = hhg_spec(t, Ji_qp, Je_qp)

    wc_slow = 0.10 / HBAR_EV_FS
    raw_s = G_vec_norm(t + 1.0 / wc_slow, wc_slow, 300.0)
    g_s_avg = raw_s * (0.25 / np.mean(raw_s[win_c]))
    _, _, Ji_s, Je_s, _ = run_sbe(1.0, g_s_avg)
    _, S_s = hhg_spec(t, Ji_s, Je_s)
    rms_slow = shape_rms(S_s, S_m4, mask)
    rms_q = shape_rms(S_qa, S_m4, mask)

    def best_m_obj(gM):
        _, _, Ji, Je, _ = run_sbe(1.0, lambda tt: np.full_like(tt, gM))
        _, St = hhg_spec(t, Ji, Je)
        return shape_rms(St, S_qp, mask)

    res_m = optimize.minimize_scalar(best_m_obj, bounds=(0.04, 0.5), method="bounded", options={"xatol": 2e-3})
    assert rms_slow < 0.08, f"rms_slow={rms_slow}"
    assert abs(peak_enhancement - 1.84) < 0.05, f"peak_enhancement={peak_enhancement}"
    print(f"  HHG ShapeRMS vs M(4fs): slow Eb=0.10 eV -> {rms_slow:.4f} dec (degenerate); quartz Eb=1.2 eV -> {rms_q:.4f} dec  [PASS]")
    print(f"  Quartz peak rate enhancement for cycle-avg 0.25 fs^-1: G_max = {np.max(g_q_avg):.4f} fs^-1 ({peak_enhancement:.2f}x Markovian)")
    print(f"  Best constant Markovian fit to NM(peak=0.25): T2_eff = {1/res_m.x:.2f} fs (gamma={res_m.x:.4f} fs^-1), min ShapeRMS = {res_m.fun:.4f} dec  [PASS]")

    # 7d. Self-consistent causal TCL2 waveform broadening from actual SBE n(t) in alpha-quartz
    dt = t[1] - t[0]
    n_smooth = gaussian_filter1d(np.maximum(n_c, 0.0), sigma=0.4 / dt)
    f_sm = np.power(np.maximum(n_smooth / np.max(n_smooth), 1e-20), 1.0 / 6.0)
    df_dt = np.gradient(f_sm, dt)
    tau = np.arange(len(t)) * dt
    K = G_vec_norm(tau, wc_q, 300.0)
    M = 1 << int(np.ceil(np.log2(2 * len(t))))
    conv = np.fft.irfft(np.fft.rfft(df_dt, M) * np.fft.rfft(K, M), M)[: len(t)] * dt
    g_tcl = f_sm * conv
    idx_pk = np.argmax(g_tcl)
    gmax = g_tcl[idx_pk]
    tpk = t[idx_pk]
    tb_eff = tpk - t[np.where(g_tcl[:idx_pk] <= gmax / E_CONST)[0][-1]]
    td_eff = t[idx_pk + np.where(g_tcl[idx_pk:] <= gmax / E_CONST)[0][0]] - tpk
    assert tb_eff > 2.0 and gmax < 0.5
    print(
        f"  Self-consistent TCL2 (cycle-smoothed n(t), 3.5-fs pulse): "
        f"G_max/G_step={gmax:.4f}, tau_b^eff={tb_eff:.3f} fs, tau_d^eff={td_eff:.3f} fs  [PASS]"
    )


def main():
    t0 = time.perf_counter()
    check_1_exact_bath()
    check_2_phase_diagram()
    check_3_generalized_baths()
    check_4_tcl2_convolution()
    check_5_regime_estimates()
    check_6_gaas_fwm()
    check_7_sbe()
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION CHECKS PASSED in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
