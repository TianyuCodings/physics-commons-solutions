#!/usr/bin/env python3
"""
Verification suite for PC-002275 (PC-2275) — Revision 1 (addressing Issue #12756):
Quantitative spherical-polarization identities, Krein-Markov bounds, zero-parameter
statistical closures, coronal-flux-anchored wave-action diagnostics, and conditional
3D stereological survival ceilings for inner-heliospheric magnetic switchbacks.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Reproduces every analytical identity, sharp bound, PDE benchmark, empirical
cross-check, sensitivity test, and corrected pathway bound reported in SOLUTION.md
and CHANGES.md.
"""

import time
import numpy as np
from scipy.optimize import brentq, linprog
from scipy.special import i0, i1, betainc
from scipy.integrate import quad

# Physical constants (SI) and published solar parameters
MU0 = 4.0 * np.pi * 1e-7          # H m^-1
RSUN = 6.957e8                    # m (IAU nominal solar radius)
AU = 1.495978707e11               # m
AU_RS = AU / RSUN                 # 215.03215567...
OMEGA_SUN = 2.9e-6                # rad s^-1 (Sioulas+2026 Sec. B.4)


# =============================================================================
# Core mathematical functions
# =============================================================================
def langevin(k: float) -> float:
    """Langevin function L(k) = coth(k) - 1/k with stable small/large-k asymptotics."""
    if k < 1e-5:
        return k / 3.0 - (k ** 3) / 45.0 + 2.0 * (k ** 5) / 945.0
    if k > 500.0:
        return 1.0 - 1.0 / k
    return 1.0 / np.tanh(k) - 1.0 / k


def kappa_from_A(A: float) -> float:
    """Unique von Mises-Fisher concentration kappa(A) solving L(kappa) = (1+A^2)^(-1/2)."""
    if A <= 0.0:
        return np.inf
    mu = 1.0 / np.sqrt(1.0 + A * A)
    if A < 1e-5:
        return 2.0 / (A * A)
    return float(brentq(lambda k: langevin(k) - mu, 1e-10, 1e12, xtol=1e-14))


def vmf_stats(A: float) -> dict:
    """Closed-form statistics of the 3D maximum-entropy von Mises-Fisher distribution on S^2."""
    mu = 1.0 / np.sqrt(1.0 + A * A)
    k = kappa_from_A(A)
    ex2 = 1.0 - 2.0 * mu / k
    var_x = max(0.0, ex2 - mu * mu)
    A_par = np.sqrt((1.0 + A * A) * var_x)
    A_perp = np.sqrt(max(0.0, A * A - A_par * A_par))
    Ab = (A_perp * A_perp) / (A_par * A_par) if A_par > 0.0 else np.inf
    Z_bar = 0.5 * (1.0 - mu)
    f90 = 1.0 / (np.exp(k) + 1.0) if k < 700.0 else 0.0

    def p_gt(deg: float) -> float:
        c = np.cos(np.radians(deg))
        if k > 650.0:
            return float(np.exp(-k * (1.0 - c)))
        return float((np.exp(k * c) - np.exp(-k)) / (np.exp(k) - np.exp(-k)))

    # Closed-form elasticity d ln(f_90) / d ln(A^2) using L'(k) = Var(cos theta)
    elast = 0.5 * (A * A) * (1.0 - f90) * (mu ** 3) / var_x if var_x > 0.0 else np.inf
    return dict(
        A=A, mu=mu, kappa=k, var_x=var_x, A_par=A_par, A_perp=A_perp,
        Ab=Ab, Z_bar=Z_bar, Ab_times_Z=Ab * Z_bar,
        f90=f90, p60=p_gt(60.0), p120=p_gt(120.0), elast=elast,
    )


def krein_markov_bound(A: float, A_par: float, theta_c_deg: float = 90.0) -> float:
    """Sharp Krein-Markov upper bound on P(cos(theta) < cos(theta_c)) on [-1,1]
    given mean mu = (1+A^2)^(-1/2) and variance sigma_X^2 = A_par^2/(1+A^2)."""
    c = np.cos(np.radians(theta_c_deg))
    mu = 1.0 / np.sqrt(1.0 + A * A)
    sig2 = (A_par * A_par) / (1.0 + A * A)
    m2 = mu * mu + sig2
    if mu <= c:
        return 1.0
    if sig2 <= (1.0 - mu) * (mu - c):
        # Cantelli two-point regime: {c^-, mu + sig2/(mu - c)}
        return float(sig2 / (sig2 + (mu - c) ** 2))
    # Compact-support three-point regime: {-1, c^-, +1}
    return float(1.0 - (m2 + (1.0 - c) * mu - c) / (2.0 * (1.0 - c)))


def f_vm_1d_oblique(A: float, vartheta_deg: float = 90.0, theta_c_deg: float = 90.0) -> float:
    """Maximum-entropy circular von Mises probability P(theta > theta_c) on the
    1D oblique constant-|B| circle (p . B = B0 cos(vartheta), |B| = B0 sqrt(1+A^2))."""
    vt = np.radians(vartheta_deg)
    sv, cv = np.sin(vt), np.cos(vt)
    D = A / sv
    mu_phi = 1.0 / np.sqrt(1.0 + D * D)
    if mu_phi > 1.0 - 1e-13:
        return 0.0

    def bessel_ratio(k: float) -> float:
        if k > 500.0:
            return 1.0 - 0.5 / k - 0.125 / (k * k) - 0.125 / (k ** 3)
        return float(i1(k) / i0(k))

    k = float(brentq(lambda x: bessel_ratio(x) - mu_phi, 1e-10, 1e8, xtol=1e-13))
    c_thr = np.cos(np.radians(theta_c_deg))
    rhs = (c_thr * np.sqrt(1.0 + A * A) - cv * cv) / (sv * np.sqrt(A * A + sv * sv))
    if rhs <= -1.0:
        return 0.0
    if rhs >= 1.0:
        return 1.0
    phi_c = float(np.arccos(rhs))
    if k > 500.0:
        grid = np.linspace(phi_c, np.pi, 6000)
        logw = k * (np.cos(grid) - 1.0)
        e_i0 = (1.0 / np.sqrt(2.0 * np.pi * k)) * (1.0 + 1.0 / (8.0 * k) + 9.0 / (128.0 * k * k))
        return float(np.trapezoid(np.exp(logw), grid) / (np.pi * e_i0))
    val, _ = quad(lambda phi: np.exp(k * (np.cos(phi) - 1.0)), phi_c, np.pi,
                  epsabs=1e-14, epsrel=1e-12)
    norm_e = 2.0 * np.pi * i0(k) * np.exp(-k)
    return float(2.0 * val / norm_e)


def f_beta_intermittent(A: float, a_shape: float = 0.5, theta_c_deg: float = 90.0) -> float:
    """Beta(a, b) on z = (1-cos(theta))/2 with fixed mean z_bar = (1 - (1+A^2)^(-1/2))/2."""
    z_bar = 0.5 * (1.0 - 1.0 / np.sqrt(1.0 + A * A))
    z_c = 0.5 * (1.0 - np.cos(np.radians(theta_c_deg)))
    b_shape = a_shape * (1.0 - z_bar) / z_bar
    return float(1.0 - betainc(a_shape, b_shape, z_c))


# =============================================================================
# Module 1: |B|=const identities & compressible perturbation stability bound
# =============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: |B|=const identities & finite-compressibility error bound")
    print("=" * 78)
    rng = np.random.default_rng(2026)
    N = 200_000
    k_test = 3.0
    u = rng.uniform(0.0, 1.0, N)
    cos_th = (1.0 / k_test) * np.log(np.exp(-k_test) + u * (np.exp(k_test) - np.exp(-k_test)))
    sin_th = np.sqrt(np.maximum(0.0, 1.0 - cos_th ** 2))
    phi = rng.uniform(0.0, 2.0 * np.pi, N)
    B_unit = np.column_stack([sin_th * np.cos(phi), sin_th * np.sin(phi), cos_th])
    B_mean = B_unit.mean(axis=0)
    B0 = np.linalg.norm(B_mean)
    b0_hat = B_mean / B0
    dB = B_unit - B_mean
    A_emp = np.sqrt(np.mean(np.sum(dB ** 2, axis=1))) / B0
    cos_emp = np.mean(B_unit @ b0_hat)
    cos_exact = 1.0 / np.sqrt(1.0 + A_emp ** 2)
    assert abs(cos_emp - cos_exact) < 1e-12, f"Identity mismatch: {cos_emp} vs {cos_exact}"
    print(f"Constant-|B| check (N={N}): A={A_emp:.6f}, <cos(th)>={cos_emp:.8f}, "
          f"(1+A^2)^(-1/2)={cos_exact:.8f}, err={abs(cos_emp-cos_exact):.2e}")

    for eps_target in [0.01, 0.05, 0.10]:
        X = B_unit @ b0_hat
        sig_X = np.std(X)
        B_mag = 1.0 + eps_target * (X - np.mean(X)) / sig_X
        B_vec = B_unit * B_mag[:, None]
        B_mean_c = B_vec.mean(axis=0)
        B0_c = np.linalg.norm(B_mean_c)
        b0_hat_c = B_mean_c / B0_c
        X_c = (B_vec @ b0_hat_c) / B_mag
        sig_Xc = np.std(X_c)
        A_c = np.sqrt(np.mean(np.sum((B_vec - B_mean_c) ** 2, axis=1))) / B0_c
        eps_emp = np.std(B_mag) / np.mean(B_mag)
        lhs = abs(np.mean(X_c) - np.sqrt((1.0 + eps_emp ** 2) / (1.0 + A_c ** 2)))
        rhs = eps_emp * sig_Xc
        assert lhs <= rhs + 1e-12, f"Compressible bound violated: {lhs} > {rhs}"
        print(f"  Compressible check (eps_B={eps_emp:.3f}): "
              f"|<cos(th)> - sqrt((1+eps_B^2)/(1+A^2))| = {lhs:.6f} <= eps_B*sigma_X = {rhs:.6f}")


# =============================================================================
# Module 2: Dual-certified Krein-Markov sharp bound + LP & PSP data application
# =============================================================================
def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: Sharp Krein-Markov upper bound (dual-certified + LP + PSP data)")
    print("=" * 78)
    xs = np.linspace(-1.0, 1.0, 4001)
    max_lp_err = 0.0
    n_cases = 0
    for theta_c in [60.0, 90.0, 120.0]:
        c = np.cos(np.radians(theta_c))
        xs_ext = np.sort(np.unique(np.concatenate([xs, [c - 1e-7, c]])))
        ind_ext = (xs_ext < c).astype(float)
        for A in [0.3, 0.5, 0.8, 1.0, 1.5, 2.0]:
            for frac in [0.15, 0.4, 0.7, 0.95]:
                A_par = frac * A
                mu = 1.0 / np.sqrt(1.0 + A * A)
                m2 = (1.0 + A_par * A_par) / (1.0 + A * A)
                if m2 > 1.0 - 1e-12 or mu <= c + 1e-6:
                    continue
                res = linprog(-ind_ext,
                              A_eq=[np.ones_like(xs_ext), xs_ext, xs_ext ** 2],
                              b_eq=[1.0, mu, m2],
                              bounds=(0.0, 1.0), method="highs")
                assert res.success
                ana = krein_markov_bound(A, A_par, theta_c)
                err = abs(-res.fun - ana)
                max_lp_err = max(max_lp_err, err)
                n_cases += 1

                # Verify explicit primal extremal distribution attains ana to <1e-12
                sig2 = m2 - mu * mu
                if sig2 <= (1.0 - mu) * (mu - c):
                    x2 = mu + sig2 / (mu - c)
                    p1 = ana
                    p2 = 1.0 - p1
                    assert -1.0 <= c < x2 <= 1.0 + 1e-12
                    assert abs(p1 * c + p2 * x2 - mu) < 1e-12
                    assert abs(p1 * c * c + p2 * x2 * x2 - m2) < 1e-12
                else:
                    p_plus = (m2 + (1.0 - c) * mu - c) / (2.0 * (1.0 - c))
                    p_c = (1.0 - m2) / (1.0 - c * c)
                    p_minus = 1.0 - p_plus - p_c
                    assert min(p_plus, p_c, p_minus) >= -1e-12
                    assert abs(-p_minus + c * p_c + p_plus - mu) < 1e-12
                    assert abs(p_minus + c * c * p_c + p_plus - m2) < 1e-12
                    assert abs((p_minus + p_c) - ana) < 1e-12

    assert max_lp_err < 1e-5, f"LP mismatch too large: {max_lp_err}"
    print(f"Verified {n_cases} (A, A_par, theta_c) cases: max |analytical - LP| = {max_lp_err:.3e}, "
          "all primal extremal measures exact (<1e-12).")

    for A in [0.4, 0.8, 1.2, 2.0]:
        A_par_star = np.sqrt(np.sqrt(1.0 + A * A) - 1.0)
        f_star = krein_markov_bound(A, A_par_star, 90.0)
        f_1mom = 1.0 - 1.0 / np.sqrt(1.0 + A * A)
        assert abs(f_star - f_1mom) < 1e-14
        grid_f = [krein_markov_bound(A, ap, 90.0) for ap in np.linspace(0.0, A, 500)]
        assert max(grid_f) <= f_1mom + 1e-14
    print("Verified 1-moment envelope max_{A_par} f_SB^max(A, A_par) = 1 - (1+A^2)^(-1/2) "
          "achieved at A_par^2 = sqrt(1+A^2) - 1.")

    # Direct distribution-free application to Bandyopadhyay+2022 sub-Alfvenic observed moments
    Z_sub, Ab_sub = 0.0096, 98.3
    mu_sub = 1.0 - 2.0 * Z_sub
    A_sub = np.sqrt(1.0 / (mu_sub * mu_sub) - 1.0)
    A_par_sub = A_sub / np.sqrt(1.0 + Ab_sub)
    km2_sub = krein_markov_bound(A_sub, A_par_sub, 90.0)
    km1_sub = 1.0 - mu_sub
    assert abs(km2_sub - 0.000398) < 1e-5 and abs(km1_sub - 0.0192) < 1e-5
    print(f"Direct PSP sub-Alfvenic application (Bandyopadhyay+22 E8-E9: Z_bar={Z_sub}, Ab_bar={Ab_sub}):\n"
          f"  A={A_sub:.4f}, A_par={A_par_sub:.4f} -> distribution-free KM 2-mom bound <= {km2_sub*100:.4f}% "
          f"(KM 1-mom <= {km1_sub*100:.2f}%).")


# =============================================================================
# Module 3: Nonlinear Parker-spiral saturation, Mach renormalization & censoring
# =============================================================================
def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Nonlinear saturation Phi(A^2), M_A renormalization & censoring")
    print("=" * 78)
    print(f"{'A':>5} {'A^2':>6} {'Phi(A^2)':>9} {'Phi/A^2':>8} {'X_PS/A^2':>9} {'Ma|B|/Ma0':>10}")
    for A in [0.3, 0.5, 0.7, 1.0, 1.5, 2.0]:
        phi = 2.0 * (1.0 - 1.0 / np.sqrt(1.0 + A * A))
        x_ps = (1.0 + A * A) * phi
        ratio_ma = 1.0 / np.sqrt(1.0 + A * A)
        z_bar = 0.5 * (1.0 - ratio_ma)
        A2_inv = (1.0 - 2.0 * z_bar) ** (-2) - 1.0
        assert abs(A2_inv - A * A) < 1e-13
        print(f"{A:5.2f} {A*A:6.2f} {phi:9.4f} {phi/(A*A):8.4f} {x_ps/(A*A):9.4f} {ratio_ma:10.4f}")

    # Log10 shift of true Alfven point M_A0 = 1 into magnitude-based M_A,|B|
    for A_ra in [0.5, 1.0]:
        ma_b = 1.0 / np.sqrt(1.0 + A_ra * A_ra)
        print(f"  At M_A0=1, A={A_ra:.1f}: M_A,|B|={ma_b:.4f}, log10(M_A,|B|)={np.log10(ma_b):.4f}")

    print("\nKinematic censoring threshold for instantaneous radial M_A,R^Inst < 1:")
    for A, RA, label in [
        (0.20, 1.0, "Bandyopadhyay+22 E8-E9 (A=0.20, RA=1.0)"),
        (0.40, 1.0, "Sub-Alfvenic 10 Rs (A=0.40, RA=1.0)"),
        (0.50, 0.8, "Sub-Alfvenic 10 Rs (A=0.50, RA=0.8)"),
        (0.50, 0.6, "Damped sub-Alfvenic (A=0.50, RA=0.6)"),
    ]:
        mu = 1.0 / np.sqrt(1.0 + A * A)
        Ma_crit_R = 1.0 - np.sqrt(RA) * mu
        rng = np.random.default_rng(7)
        k = kappa_from_A(A)
        u = rng.uniform(0.0, 1.0, 100_000)
        cos_th = (1.0 / k) * np.log(np.exp(-k) + u * (np.exp(k) - np.exp(-k)))
        cos_test = np.concatenate([cos_th, np.linspace(-1.0, -1e-6, 1000)])
        Ma_inst_R = (Ma_crit_R + 1e-4) + np.sqrt(RA) * (mu - cos_test)
        survivors = np.sum((cos_test < 0.0) & (Ma_inst_R < 1.0))
        assert survivors == 0, f"Censoring theorem failed: {survivors} survivors"
        Ma_tot_90_zero = np.sqrt(RA * (mu ** 2 + 1.0))
        print(f"  {label:42s}: Ma_crit(radial)={Ma_crit_R:.4f}, "
              f"Ma_tot(90deg, Ma_bulk=0)={Ma_tot_90_zero:.4f}")


# =============================================================================
# Module 4: Five spherical-polarization closures + Mallet+2021 1D nonlinear PDE
# =============================================================================
def solve_mallet_pde(A_init=0.05, theta_target_deg=88.09, A_target=1.0, A_max=1.55, N=512, seed=42):
    """Pseudospectral RK4 solver for Mallet, Squire & Chandran (2021, arXiv:2104.08321v1)
    Eqs. (59) & (61) in s = ln(a) with radial mean field."""
    rng = np.random.default_rng(seed)
    k = np.fft.rfftfreq(N, d=1.0 / N)
    th0 = np.arctan((A_target / A_init) ** 2 * np.tan(np.radians(theta_target_deg)))
    modes = np.zeros(len(k), dtype=complex)
    n_modes = 32
    modes[1:n_modes + 1] = np.exp(1j * rng.uniform(0.0, 2.0 * np.pi, n_modes))
    bn = np.fft.irfft(modes, n=N)
    bn *= A_init / np.sqrt(np.mean(bn ** 2))
    sv0 = np.sin(th0)
    C = float(brentq(lambda c: np.mean(np.sqrt(c * c - bn * bn)) - sv0,
                     np.max(np.abs(bn)) + 1e-10, np.max(np.abs(bn)) + 10.0))
    bm = -sv0 + np.sqrt(C * C - bn * bn)
    A0_act = float(np.sqrt(np.mean(bm * bm + bn * bn)))

    s_max = 2.0 * np.log(A_max / A0_act)
    n_steps = 700
    ds = s_max / n_steps
    dealias = (k <= N // 3)

    def deriv(s, bm_, bn_):
        a = np.exp(s)
        vAx = 1.0 / a
        th = np.arctan(np.tan(th0) / a)
        sv, cv = np.sin(th), np.cos(th)
        vAm = vAx * sv
        bT2 = np.mean((vAm + bm_) ** 2 + bn_ ** 2)
        dW_dlam = -2.0 * (bm_ * sv) * vAx * (0.5 + cv * cv) / bT2
        dW_hat = np.fft.rfft(dW_dlam)
        W_hat = np.zeros_like(dW_hat)
        W_hat[1:] = dW_hat[1:] / (1j * k[1:])
        W = np.fft.irfft(W_hat * dealias, n=N)
        Fm_hat = 1j * k * np.fft.rfft(W * (vAm + bm_)) * dealias
        Fn_hat = 1j * k * np.fft.rfft(W * bn_) * dealias
        dbm = -0.5 * bm_ - 0.5 * np.fft.irfft(Fm_hat, n=N)
        dbn = -0.5 * bn_ - 0.5 * np.fft.irfft(Fn_hat, n=N)
        return dbm - np.mean(dbm), dbn - np.mean(dbn)

    targets = [0.4, 0.6, 0.8, 1.0, 1.2, 1.5]
    t_idx = 0
    out = []
    s = 0.0
    for step in range(n_steps + 1):
        a = np.exp(s)
        vAx = 1.0 / a
        th = np.arctan(np.tan(th0) / a)
        A_cur = float(np.sqrt(np.mean(bm * bm + bn * bn)) / vAx)
        if t_idx < len(targets) and A_cur >= targets[t_idx]:
            b_par = vAx + bm * np.sin(th)
            bT_arr = np.sqrt((vAx * np.sin(th) + bm) ** 2 + bn * bn)
            err_b = float(np.std(bT_arr) / np.mean(bT_arr))
            f_sb = float(np.mean(b_par < 0.0))
            out.append((A_cur, float(np.degrees(th)), f_sb, err_b))
            t_idx += 1
        if step == n_steps:
            break
        k1m, k1n = deriv(s, bm, bn)
        k2m, k2n = deriv(s + 0.5 * ds, bm + 0.5 * ds * k1m, bn + 0.5 * ds * k1n)
        k3m, k3n = deriv(s + 0.5 * ds, bm + 0.5 * ds * k2m, bn + 0.5 * ds * k2n)
        k4m, k4n = deriv(s + ds, bm + ds * k3m, bn + ds * k3n)
        bm = bm + (ds / 6.0) * (k1m + 2.0 * k2m + 2.0 * k3m + k4m)
        bn = bn + (ds / 6.0) * (k1n + 2.0 * k2n + 2.0 * k3n + k4n)
        s += ds
    return out


def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: Five spherical-polarization closures, 1D threshold & Mallet+21 PDE")
    print("=" * 78)
    print(f"{'A':>5} {'3D-vMF':>9} {'1D-90deg':>9} {'1D-60deg':>9} {'1D-45deg':>9} "
          f"{'Beta(.5)':>9} {'KM-2m(vMF)':>11} {'KM-1m':>9}")
    for A in [0.30, 0.40, 0.422, 0.50, 0.60, 0.70, 0.80, 1.00, 1.20, 1.50, 2.00]:
        st = vmf_stats(A)
        v3 = st["f90"]
        v1_90 = f_vm_1d_oblique(A, 90.0)
        v1_60 = f_vm_1d_oblique(A, 60.0)
        v1_45 = f_vm_1d_oblique(A, 45.0)
        b05 = f_beta_intermittent(A, 0.5)
        km2 = krein_markov_bound(A, st["A_par"], 90.0)
        km1 = 1.0 - st["mu"]
        assert v3 <= km2 <= km1 + 1e-12
        print(f"{A:5.3f} {v3*100:8.4f}% {v1_90*100:8.4f}% {v1_60*100:8.4f}% {v1_45*100:8.4f}% "
              f"{b05*100:8.4f}% {km2*100:10.4f}% {km1*100:8.4f}%")

    print("\n1D-oblique geometric reversal cutoff A_min(vartheta) = sqrt(cot^2(vartheta) - 1):")
    for vt_deg in [20.0, 30.0, 35.0, 40.0]:
        A_min = np.sqrt((1.0 / np.tan(np.radians(vt_deg))) ** 2 - 1.0)
        assert f_vm_1d_oblique(A_min - 1e-3, vt_deg) == 0.0
        assert f_vm_1d_oblique(A_min + 0.05, vt_deg) > 0.0
        print(f"  vartheta={vt_deg:4.1f} deg: A_min = {A_min:.4f} (verified f_SB=0 below, >0 above)")

    print("\nDirect Mallet+2021 1D nonlinear PDE (Eqs. 59 & 61, 5-seed ensemble, tan(th_target)=30):")
    res_oblique = [solve_mallet_pde(0.05, 88.09, 1.0, 1.55, N=512, seed=100 + i) for i in range(5)]
    for j in range(len(res_oblique[0])):
        A_avg = float(np.mean([r[j][0] for r in res_oblique]))
        th_avg = float(np.mean([r[j][1] for r in res_oblique]))
        fsb_avg = float(np.mean([r[j][2] for r in res_oblique]))
        fsb_std = float(np.std([r[j][2] for r in res_oblique]))
        err_b = float(np.mean([r[j][3] for r in res_oblique]))
        v3 = vmf_stats(A_avg)["f90"]
        v1 = f_vm_1d_oblique(A_avg, th_avg)
        assert err_b < 0.01, f"|B| conservation degraded: {err_b}"
        assert v3 - 0.005 <= fsb_avg <= v1 + 0.005, "PDE outside analytical sandwich"
        print(f"  A={A_avg:.3f} (th={th_avg:5.1f}deg): Mallet-PDE={fsb_avg*100:5.2f}±{fsb_std*100:4.2f}% "
              f"(d|B|/|B|={err_b:.2e}) | 3D-vMF={v3*100:5.2f}% | 1D-vM={v1*100:5.2f}%")

    res_qpar = solve_mallet_pde(0.05, 30.0, 1.0, 1.25, N=512, seed=200)
    for A_c, th_c, fsb_c, _ in res_qpar:
        if th_c < 45.0:
            A_min_c = np.sqrt((1.0 / np.tan(np.radians(th_c))) ** 2 - 1.0)
            if A_c < A_min_c:
                assert fsb_c == 0.0, f"Violation of 1D geometric cutoff at A={A_c}, th={th_c}"
    print("Verified quasi-parallel Mallet-PDE (th_target=30 deg at A=1.0): "
          "f_SB = 0.00% identically whenever A < sqrt(cot^2(th)-1).")


# =============================================================================
# Module 5: Zero-free-parameter empirical checks (Bandyopadhyay+22, Bowen+25)
# =============================================================================
def run_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: Zero-free-parameter empirical validations (Bandyopadhyay+22, Bowen+25)")
    print("=" * 78)
    print("5a. Bandyopadhyay et al. (2022) PSP E8-E9 (r ~ 16 Rs): A_b * Z_bar -> 1 law")
    for label, Z_obs, Ab_obs in [
        ("Sub-Alfvenic mean (Table 1)", 0.0096, 98.3),
        ("Sub-Alfvenic mode (Sec 4.2/4.4)", 0.0084, 139.7),
        ("Super-Alfvenic mode (Sec 4.2/4.4)", 0.0180, 43.2),
        ("Super-Alfvenic mean (Table 1)", 0.0510, 39.9),
    ]:
        mu = 1.0 - 2.0 * Z_obs
        A_inf = np.sqrt(1.0 / (mu * mu) - 1.0)
        st = vmf_stats(A_inf)
        rel_diff = (st["Ab"] - Ab_obs) / Ab_obs * 100.0
        print(f"  {label:35s}: Z={Z_obs:.4f} -> A={A_inf:.3f}, "
              f"Ab_vMF={st['Ab']:6.1f} vs obs {Ab_obs:5.1f} ({rel_diff:+5.1f}%), Ab*Z={st['Ab_times_Z']:.3f}")
    mu_sub = 1.0 - 2.0 * 0.0096
    Ab_sub_pred = vmf_stats(np.sqrt(1.0 / (mu_sub * mu_sub) - 1.0))["Ab"]
    assert abs(Ab_sub_pred - 98.3) / 98.3 < 0.05

    print("\n5b. Bowen et al. (2025) PSP E10 coronal-hole stream (15-55 Rs):")
    for name, fn in [
        ("3D vMF (max-ent S^2)", lambda A, tc: vmf_stats(A)["p60"] if tc == 60.0 else vmf_stats(A)["f90"]),
        ("1D great-circle vM (vt=90)", lambda A, tc: f_vm_1d_oblique(A, 90.0, tc)),
        ("Beta(a=1.0)", lambda A, tc: f_beta_intermittent(A, 1.0, tc)),
        ("Beta(a=0.5, intermittent)", lambda A, tc: f_beta_intermittent(A, 0.5, tc)),
    ]:
        A20 = float(brentq(lambda a: fn(a, 60.0) - 0.01, 0.05, 5.0))
        A55 = float(brentq(lambda a: fn(a, 60.0) - 0.10, 0.05, 5.0))
        p90_20 = fn(A20, 90.0)
        p90_55 = fn(A55, 90.0)
        alpha_A = np.log(A55 / A20) / np.log(55.0 / 20.0)
        print(f"  {name:28s}: A20={A20:.4f}->P90={p90_20*100:.4f}% (obs<0.1%) | "
              f"A55={A55:.4f}->P90={p90_55*100:.3f}% (obs~1%) | alpha_A={alpha_A:.3f}")
    A55_vmf = float(brentq(lambda a: vmf_stats(a)["p60"] - 0.10, 0.05, 5.0))
    assert abs(vmf_stats(A55_vmf)["f90"] - 0.01) / 0.01 < 0.02
    delta_bowen = 2.0 * (1.67 - 1.22)
    T_55_over_15 = (55.0 / 15.0) ** (-delta_bowen)
    assert abs(delta_bowen - 0.90) < 1e-12
    print(f"  Measured Bowen+2025 wave-action dissipation: delta = 2*(1.67-1.22) = {delta_bowen:.2f}, "
          f"T_surv(55/15) = {T_55_over_15:.3f} ({(1-T_55_over_15)*100:.1f}% dissipated)")


# =============================================================================
# Module 6: Coronal-flux-anchored dissipative Parker-spiral wave-action identity
# =============================================================================
def Vr_Li(r): return 140.0 * (r ** 0.22)
def Ma_Li(r): return 0.04 * (r ** 1.19)
def Va_Li(r): return Vr_Li(r) / Ma_Li(r)


def psi_parker_rad(r_Rs, Vr_kms):
    return float(np.arctan(OMEGA_SUN * max(0.0, r_Rs - 2.5) * RSUN / (Vr_kms * 1e3)))


def A_wave_action(r_Rs, Vr_kms, Ma_r, Fw0=150.0, f_ss=4.0, B_1AU_nT=2.5, T_surv=1.0):
    Vr = Vr_kms * 1e3
    B_1AU = B_1AU_nT * 1e-9
    B_base = f_ss * B_1AU * (AU_RS ** 2)
    B_0r = B_1AU * (AU_RS / r_Rs) ** 2
    tan_psi = OMEGA_SUN * max(0.0, r_Rs - 2.5) * RSUN / Vr
    cos_psi = 1.0 / np.sqrt(1.0 + tan_psi * tan_psi)
    A2 = (T_surv * (MU0 * Fw0 / B_base) * (1.0 / (B_0r * Vr))
          * (Ma_r / ((Ma_r + 1.0) ** 2)) * (cos_psi ** 2))
    # Cross-check algebraic equivalence with mass-flux form
    rho = (B_0r ** 2) / (MU0 * (Vr / Ma_r) ** 2)
    Mdot_over_S0 = rho * Vr * f_ss * (r_Rs ** 2)
    A2_alt = (T_surv * (Fw0 / (Mdot_over_S0 * Vr * Vr))
              * ((Ma_r ** 3) / ((Ma_r + 1.0) ** 2)) * (cos_psi ** 2))
    assert abs(A2 - A2_alt) / max(A2, 1e-30) < 1e-12
    return float(np.sqrt(A2)), float(np.degrees(np.arctan(tan_psi)))


def run_module_6():
    print("\n" + "=" * 78)
    print("MODULE 6: Coronal-flux-anchored dissipative Parker-spiral wave-action identity")
    print("=" * 78)
    # 6a. Algebraic boundary-condition sign sensitivity & withdrawal of fast/slow resolution
    r = 35.0
    Ma = Ma_Li(r)
    T_fast = 0.50 * (r / 15.0) ** (-0.70)
    T_slow = 0.50 * (r / 15.0) ** (-1.05)
    Af_A, _ = A_wave_action(r, 390.0, Ma, Fw0=150.0, f_ss=4.0, B_1AU_nT=2.5, T_surv=T_fast)
    As_A, _ = A_wave_action(r, 230.0, Ma, Fw0=150.0, f_ss=12.0, B_1AU_nT=2.5, T_surv=T_slow)
    Af_B, _ = A_wave_action(r, 390.0, Ma, Fw0=150.0, f_ss=4.0, B_1AU_nT=2.5, T_surv=T_fast)
    As_B, _ = A_wave_action(r, 230.0, Ma, Fw0=150.0 * 3.0, f_ss=12.0, B_1AU_nT=2.5, T_surv=T_slow)
    Af_C, _ = A_wave_action(r, 390.0, Ma, Fw0=150.0, f_ss=4.0, B_1AU_nT=2.5, T_surv=1.0)
    As_C, _ = A_wave_action(r, 230.0, Ma, Fw0=150.0 * (3.0 ** 3), f_ss=12.0, B_1AU_nT=2.5, T_surv=1.0)

    print("6a. Boundary-condition sign test (r=35 Rs, M_A=2.75, f_ss=4 vs 12) & withdrawal check:")
    for lbl, af, as_ in [
        ("Fixed F_w0=150 W/m^2 + diff. decay (prev. Case A)", Af_A, As_A),
        ("Fixed (v_rms0,rho0) [f_ss cancels] + diff. decay", Af_B, As_B),
        ("Fixed A_0 (Mallet+21: F_w0 ~ f_ss^3, lossless)", Af_C, As_C),
    ]:
        ff, fs = vmf_stats(af)["f90"], vmf_stats(as_)["f90"]
        rat_f = ff / fs if fs > 0 else np.inf
        print(f"  {lbl:50s}: A_f={af:.3f} (f_vMF={ff*100:6.4f}%), A_s={as_:.3f} "
              f"(f_vMF={fs*100:6.4f}%), A_f^2/A_s^2={(af/as_)**2:.2f}, f_f/f_s={rat_f:.1f}x")
    # Confirm explicitly why previous quantitative fast/slow claim is withdrawn:
    ff_A, fs_A = vmf_stats(Af_A)["f90"], vmf_stats(As_A)["f90"]
    ratio_vmf_A = ff_A / fs_A
    ratio_1d_A = f_vm_1d_oblique(Af_A, 90.0) / f_vm_1d_oblique(As_A, 90.0)
    ratio_b05_A = f_beta_intermittent(Af_A, 0.5) / f_beta_intermittent(As_A, 0.5)
    assert 170.0 < ratio_vmf_A < 185.0
    print(f"  Withdrawal diagnostic (Case A, A_f^2/A_s^2={(Af_A/As_A)**2:.2f}): "
          f"f_SB ratio = {ratio_vmf_A:.1f}x (3D-vMF), {ratio_1d_A:.1f}x (1D-vM), "
          f"{ratio_b05_A:.1f}x (Beta 0.5) -- vastly exceeds Li+26 ~2x P_SB contrast.")
    for Af_chk in [0.85, 1.00, 1.20]:
        As_2x_vmf = float(brentq(lambda a: vmf_stats(a)["f90"] - 0.5 * vmf_stats(Af_chk)["f90"], 0.05, Af_chk))
        As_2x_1d = float(brentq(lambda a: f_vm_1d_oblique(a, 90.0) - 0.5 * f_vm_1d_oblique(Af_chk, 90.0), 0.05, Af_chk))
        print(f"    To get 2x f_SB ratio at A_f={Af_chk:.2f} requires A_f^2/A_s^2 = "
              f"{(Af_chk/As_2x_vmf)**2:.2f} (vMF) or {(Af_chk/As_2x_1d)**2:.2f} (1D-vM).")

    # 6b. High-Ma vs Low-Ma diagnostic split
    print("\n6b. High-M_A vs Low-M_A (2x M_A) diagnostic split at fixed (r, U):")
    for Ma_lo, Ma_hi in [(0.7, 1.4), (1.8, 3.6), (3.0, 6.0)]:
        g_rat = (Ma_hi ** 3 / (Ma_hi + 1.0) ** 2) / (Ma_lo ** 3 / (Ma_lo + 1.0) ** 2)
        h_rat = (Ma_hi / (Ma_hi + 1.0) ** 2) / (Ma_lo / (Ma_lo + 1.0) ** 2)
        print(f"  M_A {Ma_lo:.1f}->{Ma_hi:.1f}: Fixed-Mdot (lower B0) g-ratio={g_rat:.2f}x | "
              f"Fixed-B0 (higher rho) h-ratio={h_rat:.2f}x")

    # 6c. Radial envelope across Morton+2026 & Bowen+2025 parameters
    print("\n6c. Coronal-flux-anchored dissipative tracks across r = 10..215 Rs (f_ss=4):")
    tracks = [
        ("Lower (Fw0=100, B1=3.0, T0=0.5, d=0.9)", 100.0, 3.0, 0.50, 0.90),
        ("Central (Fw0=150, B1=2.5, T0=0.5, d=0.7)", 150.0, 2.5, 0.50, 0.70),
        ("Upper (Fw0=200, B1=2.0, T0=0.7, d=0.5)", 200.0, 2.0, 0.70, 0.50),
        ("Lossless (Fw0=100, B1=3.0, T=1.0, d=0.0)", 100.0, 3.0, 1.00, 0.00),
    ]
    for lbl, Fw0, B1, T0, delta in tracks:
        vals = []
        for r_ in [10.0, 15.0, 20.0, 35.0, 55.0, 100.0, 215.0]:
            Ts = T0 if r_ <= 15.0 else T0 * (r_ / 15.0) ** (-delta)
            A_, _ = A_wave_action(r_, Vr_Li(r_), Ma_Li(r_), Fw0=Fw0, f_ss=4.0, B_1AU_nT=B1, T_surv=Ts)
            vals.append((r_, A_, vmf_stats(A_)["f90"]))
        s_line = " | ".join([f"{int(rr)}Rs:A={aa:.2f}({ff*100:.2f}%)" for rr, aa, ff in vals])
        print(f"  {lbl}:\n    {s_line}")

    print("\n6d. Radial turnover radius r_peak(delta) from Parker spiral + turbulent dissipation:")
    rs = np.geomspace(10.0, 600.0, 4000)
    for delta in [0.0, 0.4, 0.7, 0.9, 1.1]:
        As = [A_wave_action(r_, Vr_Li(r_), Ma_Li(r_), Fw0=150.0, f_ss=4.0, B_1AU_nT=2.5,
                            T_surv=(0.5 if r_ <= 15.0 else 0.5 * (r_ / 15.0) ** (-delta)))[0] for r_ in rs]
        imax = int(np.argmax(As))
        r_pk = rs[imax]
        psi_pk = np.degrees(psi_parker_rad(r_pk, Vr_Li(r_pk)))
        print(f"  delta={delta:.1f}: r_peak = {r_pk:6.1f} Rs ({r_pk/AU_RS:.3f} au), "
              f"Psi_peak = {psi_pk:4.1f} deg, A_peak = {As[imax]:.3f}")


# =============================================================================
# Module 7: Conditional 3D stereology, corrected pathway bounds & sensitivity
# =============================================================================
def trunc_pareto_mean_over_median(alpha=2.5, R_cut=1e4):
    a1, a2 = alpha - 1.0, alpha - 2.0
    norm = (1.0 - R_cut ** (-a1)) / a1
    mean = (1.0 - R_cut ** (-a2)) / (a2 * norm)
    x_med = (1.0 - 0.5 * (1.0 - R_cut ** (-a1))) ** (-1.0 / a1)
    return float(mean / x_med)


def run_module_7():
    print("\n" + "=" * 78)
    print("MODULE 7: Conditional 3D stereology, corrected pathway bounds & sensitivity")
    print("=" * 78)
    pm_ratio = trunc_pareto_mean_over_median(2.5, 1e4)
    pm_untrunc = 3.0 / (2.0 ** (2.0 / 3.0))
    print(f"Pareto(alpha=2.5) mean/median ratio: truncated [1,1e4] = {pm_ratio:.4f}, "
          f"untruncated = {pm_untrunc:.4f}")

    # Exact published coronal jetlet (Raouafi+2023) & picoflare (Chitta+2025 / Morton+2026) numbers
    A_sun_km2 = 4.0 * np.pi * (RSUN / 1e3) ** 2
    # Raouafi+2023 Sec. III.1 & App. B: N_active = 2000 (tau=5 min) to 3600 (6/s * 10 min), L_J = 2000 km
    f_jet_2k_circ = 2000.0 * (np.pi * 1000.0 ** 2) / A_sun_km2
    f_jet_2k_sq = 2000.0 * (2000.0 ** 2) / A_sun_km2
    f_jet_36_circ = 3600.0 * (np.pi * 1000.0 ** 2) / A_sun_km2
    f_jet_36_sq = 3600.0 * (2000.0 ** 2) / A_sun_km2
    e_A = 120.0 / (9000.0 * 1800.0)
    A_e = np.pi * (0.5 ** 2)
    d_pico_100 = e_A * A_e * 100.0
    d_pico_1000 = e_A * A_e * 1000.0
    print(f"Raouafi+23 jetlets (L_J=2000 km, N=2000 [5 min] to 3600 [10 min]): "
          f"circular={f_jet_2k_circ*100:.3f}%-{f_jet_36_circ*100:.3f}%, "
          f"square={f_jet_2k_sq*100:.3f}%-{f_jet_36_sq*100:.3f}%")
    print(f"Chitta+25/Morton+26 picoflares: d(100s)={d_pico_100*100:.4f}%, d(1000s)={d_pico_1000*100:.4f}%")

    # Radial population-balance table from Li, Shi & Ding (2026) E01-E24 (10-55 Rs)
    r0 = 10.0
    Vadv0 = Vr_Li(r0) + Va_Li(r0)
    Vadv0_ps = Vr_Li(r0) + Va_Li(r0) * np.cos(psi_parker_rad(r0, Vr_Li(r0)))

    print(f"\n{'r':>4} {'Ma':>5} {'Vadv':>6} {'Bnch':>5} {'Fvol_md/mn':>13} | "
          f"{'f_pre_SS':>8} {'f_pre_WKB':>9} {'f_ins>= ':>8} | "
          f"{'f_cp(10%)':>9} {'f_cp(20%)':>9} | {'f_pre_er(.45-.90)':>17}")
    Fvol_med_r0 = None
    for r in [10.0, 15.0, 20.0, 35.0, 55.0]:
        Ma = Ma_Li(r)
        Vadv = Vr_Li(r) + Va_Li(r)
        bunch = Vadv0 / Vadv
        # Li, Shi & Ding (2026) Sec. III.1 power-law scalings: P_SB ~ r^0.8, nu_SB ~ r^0.3 (sum 1.10)
        P_sb = 0.14 * (r / r0) ** 0.80
        nu_sb = 0.78 * (r / r0) ** 0.30
        Lam_rel = (r / r0) ** 1.10
        D_med_km = 0.003 * r * (RSUN / 1e3)
        Fvol_med = P_sb * (nu_sb * 1e-6) * D_med_km
        if Fvol_med_r0 is None:
            Fvol_med_r0 = Fvol_med
        Fvol_mn = Fvol_med * pm_ratio

        f_pre_ss = bunch / Lam_rel
        f_pre_wkb = 1.0 / (Lam_rel * (r / r0))
        assert abs(Fvol_med_r0 / Fvol_med - f_pre_wkb) < 1e-14
        f_ins_min = 1.0 - f_pre_ss
        f_cp_10 = max(0.0, f_ins_min - 0.10)
        f_cp_20 = max(0.0, f_ins_min - 0.20)
        f_er_45 = f_pre_ss * (r / r0) ** (-0.45)
        f_er_90 = f_pre_ss * (r / r0) ** (-0.90)

        if r == 35.0:
            assert abs(f_pre_ss - 0.3669) < 0.0005
            assert abs(f_ins_min - 0.6331) < 0.0005
            assert abs(f_cp_20 - 0.4331) < 0.0005
        if r == 55.0:
            assert abs(f_pre_ss - 0.2272) < 0.0005
            assert abs(f_ins_min - 0.7728) < 0.0005
            assert abs(f_cp_20 - 0.5728) < 0.0005

        print(f"{r:4.0f} {Ma:5.2f} {Vadv:6.1f} {bunch:5.3f} "
              f"{Fvol_med*100:5.2f}%/{Fvol_mn*100:5.2f}% | "
              f"{f_pre_ss*100:7.2f}% {f_pre_wkb*100:8.2f}% {f_ins_min*100:7.2f}% | "
              f"{f_cp_10*100:8.2f}% {f_cp_20*100:8.2f}% | "
              f"{f_er_90*100:6.2f}% - {f_er_45*100:6.2f}%")

    # Sensitivity checks at 55 Rs (ratio definitions, Parker-spiral projection, pure flow advection)
    print("\nSensitivity checks at r = 55 Rs:")
    b55_rad = Vadv0 / (Vr_Li(55.0) + Va_Li(55.0))
    b55_ps = Vadv0_ps / (Vr_Li(55.0) + Va_Li(55.0) * np.cos(psi_parker_rad(55.0, Vr_Li(55.0))))
    b55_vr = Vr_Li(r0) / Vr_Li(55.0)
    for desc, lam55 in [
        ("Power-law fit 5.5^1.10 (Sec. III.1)", 5.5 ** 1.10),
        ("Stated ratio product 3.7*1.7 (Sec. III.1)", 3.7 * 1.7),
        ("Rounded endpoints (50/15)*(1.3/0.8) (Sec. IV)", (50.0 / 15.0) * (1.3 / 0.8)),
    ]:
        f_rad = b55_rad / lam55
        f_ps = b55_ps / lam55
        f_vr = b55_vr / lam55
        f_wkb = 1.0 / (lam55 * 5.5)
        print(f"  {desc:46s}: f_pre_SS={f_rad*100:5.2f}% (PS:{f_ps*100:5.2f}%, Vr-only:{f_vr*100:5.2f}%), "
              f"f_ins>={100*(1-f_rad):5.2f}%, f_cp(sh<=20%)>={100*(1-f_rad-0.2):5.2f}%, f_WKB={f_wkb*100:4.2f}%")


# =============================================================================
# Module 8: Closed-form vMF elasticity & nonlinear patch-contrast leverage
# =============================================================================
def run_module_8():
    print("\n" + "=" * 78)
    print("MODULE 8: Closed-form elasticity E_SB(A) = d ln(f_SB) / d ln(A^2) & patch contrast")
    print("=" * 78)
    max_el_err = 0.0
    for A in [0.4, 0.6, 0.8, 1.0, 1.5, 2.0]:
        st = vmf_stats(A)
        eps = 1e-6
        A_p = np.sqrt(A * A * np.exp(eps))
        A_m = np.sqrt(A * A * np.exp(-eps))
        el_num = (np.log(vmf_stats(A_p)["f90"]) - np.log(vmf_stats(A_m)["f90"])) / (2.0 * eps)
        err = abs(st["elast"] - el_num) / el_num
        max_el_err = max(max_el_err, err)
    assert max_el_err < 1e-7, f"Elasticity formula error: {max_el_err}"
    print(f"Verified closed-form elasticity E_SB(A) = A^2*(1-f90)*mu^3/(2*Var_X): "
          f"max rel err = {max_el_err:.2e}")

    print(f"\n{'r(Rs)':>5} {'A_bg':>5} {'f_bg%':>8} {'E_SB':>6} | "
          f"{'+30% f_p% (ctr)':>17} | {'+50% f_p% (ctr)':>17} | {'+100% f_p% (ctr)':>18}")
    for r, A_bg in [(10, 0.422), (15, 0.622), (20, 0.713), (35, 0.854), (55, 0.914)]:
        st = vmf_stats(A_bg)
        f_bg = st["f90"]
        cols = []
        for dE in [0.30, 0.50, 1.00]:
            f_p = vmf_stats(A_bg * np.sqrt(1.0 + dE))["f90"]
            ctr = f_p / f_bg if f_bg > 0 else np.inf
            cols.append(f"{f_p*100:5.2f}% ({ctr:6.1f}x)")
        print(f"{r:5d} {A_bg:5.3f} {f_bg*100:7.4f}% {st['elast']:6.2f} | "
              f"{cols[0]:>17s} | {cols[1]:>17s} | {cols[2]:>18s}")


if __name__ == "__main__":
    t0 = time.time()
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    run_module_6()
    run_module_7()
    run_module_8()
    print(f"\nALL 8 VERIFICATION MODULES PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
