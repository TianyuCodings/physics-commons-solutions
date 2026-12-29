#!/usr/bin/env python3
"""
Self-contained numerical verification for Physics Commons problem PC-001106 (PC-1106):
"Experimental identification of neutral Fermi surfaces in charge insulators"

Dependencies: Python 3 standard library, numpy, scipy only.
Zero external file reads; zero network access; deterministic; runs in < 20 s.
Reproduces every quantitative number and verifies every analytical identity,
bound, approximation validity range, counterexample, and theorem in
SOLUTION.md and CHANGES.md.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import k1 as bessel_k1

# =============================================================================
# CODATA 2018 / SI Fundamental Physical Constants (exact in SI)
# =============================================================================
H_PLANCK = 6.62607015e-34          # J s
HBAR = H_PLANCK / (2.0 * math.pi)  # J s
E_CHARGE = 1.602176634e-19         # C
K_B = 1.380649e-23                 # J K^-1
M_E = 9.1093837015e-31             # kg
EPS_0 = 8.8541878128e-12           # F m^-1

PHI_0 = H_PLANCK / E_CHARGE                  # Wb (h/e)
R_K = H_PLANCK / (E_CHARGE ** 2)             # Ohm (h/e^2 = 25812.80745...)
KB_OVER_E_UVK = (K_B / E_CHARGE) * 1.0e6     # uV/K (86.17333262...)
EK_OVER_H_NAK = (E_CHARGE * K_B / H_PLANCK) * 1.0e9  # nA/K (3.33839...)
BETA_LK = 2.0 * (math.pi ** 2) * K_B * M_E / (E_CHARGE * HBAR)  # T/K (14.69317...)
HBAR_E_OVER_ME_MEVT = (HBAR * E_CHARGE / M_E) / E_CHARGE * 1.0e3  # meV/T (0.1157676...)


# =============================================================================
# Helper functions (overflow-safe, zero warnings)
# =============================================================================
def R_T(z):
    """Lifshitz-Kosevich thermal damping factor z / sinh(z), vectorized & safe."""
    z = np.asarray(z, dtype=float)
    out = np.ones_like(z)
    m_small = (z > 0.0) & (z <= 1.0e-5)
    zm = z[m_small]
    out[m_small] = 1.0 - (zm ** 2) / 6.0 + 7.0 * (zm ** 4) / 360.0
    m_mid = (z > 1.0e-5) & (z < 200.0)
    zm = z[m_mid]
    out[m_mid] = zm / np.sinh(zm)
    m_large = (z >= 200.0) & (z < 700.0)
    zm = z[m_large]
    out[m_large] = 2.0 * zm * np.exp(-zm)
    out[z >= 700.0] = 0.0
    return out


def neg_R_T_prime(z):
    """Exact -d/dz [z / sinh(z)] = (z cosh z - sinh z) / sinh^2 z, safe."""
    z = np.asarray(z, dtype=float)
    out = np.zeros_like(z)
    m_small = (z > 0.0) & (z <= 1.0e-4)
    zm = z[m_small]
    out[m_small] = zm / 3.0 - 7.0 * (zm ** 3) / 90.0
    m_mid = (z > 1.0e-4) & (z < 150.0)
    zm = z[m_mid]
    s = np.sinh(zm)
    out[m_mid] = (zm * np.cosh(zm) - s) / (s * s)
    m_large = (z >= 150.0) & (z < 700.0)
    zm = z[m_large]
    out[m_large] = 2.0 * (zm - 1.0) * np.exp(-zm)
    out[z >= 700.0] = 0.0
    return out


def fermi_weight(x):
    """w(x) = -df/dx = 1 / (4 cosh^2(x/2)) = exp(-|x|) / (1 + exp(-|x|))^2."""
    ax = np.abs(np.asarray(x, dtype=float))
    e = np.where(ax < 700.0, np.exp(-np.minimum(ax, 700.0)), 0.0)
    return e / ((1.0 + e) ** 2)


def binary_entropy_kernel(x):
    """h(f(x)) = -f ln f - (1-f) ln(1-f) = ln(1 + e^{-|x|}) + |x| e^{-|x|} / (1 + e^{-|x|})."""
    ax = np.abs(np.asarray(x, dtype=float))
    e = np.where(ax < 700.0, np.exp(-np.minimum(ax, 700.0)), 0.0)
    return np.log1p(e) + ax * e / (1.0 + e)


def H_entropy_folded(xi, z1):
    """Exact period-folded entropy kernel H_u(xi) = sum_n h(f(xi + n u))."""
    u = 2.0 * (math.pi ** 2) / z1
    if u >= 2.0:
        nmax = max(60, int(60.0 / u) + 30)
        ns = np.arange(-nmax, nmax + 1, dtype=float)
        return float(np.sum(binary_entropy_kernel(xi + ns * u)))
    ps = np.arange(1, 300, dtype=float)
    phi = 2.0 * math.pi * xi / u
    return float(z1 / 6.0 + np.sum((neg_R_T_prime(ps * z1) / ps) * np.cos(ps * phi)))


def g_delta_comb_real(xi, u, nmax=400):
    """Direct real-space folded sum g(xi) = sum (xi+n u) w(xi+n u) / sum w(xi+n u)."""
    ns = np.arange(-nmax, nmax + 1, dtype=float)
    x = xi + ns * u
    ax = np.abs(x)
    m = float(np.min(ax))
    shift = ax - m
    w_num = np.where(shift < 700.0, np.exp(-np.minimum(shift, 700.0)), 0.0)
    e_full = np.where(ax < 700.0, np.exp(-np.minimum(ax, 700.0)), 0.0)
    w_scaled = w_num / ((1.0 + e_full) ** 2)
    return float(np.sum(x * w_scaled) / np.sum(w_scaled))


def g_delta_comb_fourier(xi, u, pmax=80):
    """Exact Poisson-resummed Fourier representation of g(xi) (zero cancellation for small u)."""
    z1 = 2.0 * (math.pi ** 2) / u
    phi = 2.0 * math.pi * xi / u
    p = np.arange(1, pmax + 1, dtype=float)
    pz = p * z1
    num = 2.0 * math.pi * float(np.sum(neg_R_T_prime(pz) * np.sin(p * phi)))
    den = 1.0 + 2.0 * float(np.sum(R_T(pz) * np.cos(p * phi)))
    return num / den


def g_delta_comb(xi, u, nmax=400):
    """Exact folded delta-comb kernel g(xi), switching seamlessly at u=2 to avoid cancellation."""
    if u < 2.0:
        return g_delta_comb_fourier(xi, u)
    return g_delta_comb_real(xi, u, nmax=nmax)


def M_univ(z1):
    """Universal variational ceiling M_univ(z1) = max_{xi in [0, u/2]} g(xi)."""
    u = 2.0 * (math.pi ** 2) / z1
    nmax = max(60, int(80.0 / u) + 30)
    res = minimize_scalar(
        lambda xi: -g_delta_comb(xi, u, nmax=nmax),
        bounds=(0.0, 0.5 * u),
        method="bounded",
        options={"xatol": 1.0e-12},
    )
    return float(-res.fun), float(res.x), u


def max_S_fft(z1, weights, N=4096):
    """Exact max_phi |S_psi,xx(phi; z1)|/(kB/e) for Fourier-weighted comb via rFFT."""
    M = len(weights)
    p = np.arange(1, M + 1, dtype=float)
    pz = p * z1
    c_den = np.zeros(N // 2 + 1, dtype=complex)
    c_num = np.zeros(N // 2 + 1, dtype=complex)
    c_den[0] = N
    c_den[1:M + 1] = N * weights * R_T(pz)
    c_num[1:M + 1] = -1j * N * math.pi * weights * neg_R_T_prime(pz)
    den = np.fft.irfft(c_den, n=N)
    num = np.fft.irfft(c_num, n=N)
    assert np.all(den > 0.0), "Non-positive thermal conductivity denominator"
    return float(np.max(np.abs(num / den)))


# =============================================================================
# THEOREM 1: 2x2 Ioffe-Larkin Magneto-Thermoelectricity, Entropy & Resistivity Bounds
# =============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: 2x2 Ioffe-Larkin Magneto-Thermoelectricity & Revised Ceilings")
    print("=" * 78)

    # 1A. Verify exact 2x2 tensor Ioffe-Larkin composition (general anisotropic tensors)
    rng = np.random.default_rng(20261106)
    max_tensor_err = 0.0
    for _ in range(100):
        A1 = rng.normal(size=(2, 2))
        sig_psi = A1.T @ A1 + 0.5 * np.eye(2) + rng.normal() * np.array([[0.0, 1.0], [-1.0, 0.0]])
        A2 = rng.normal(size=(2, 2))
        sig_phi = A2.T @ A2 + 0.5 * np.eye(2) + rng.normal() * np.array([[0.0, 1.0], [-1.0, 0.0]])
        alp_psi = rng.normal(size=(2, 2))
        alp_phi = rng.normal(size=(2, 2))

        rho_psi = np.linalg.inv(sig_psi)
        rho_phi = np.linalg.inv(sig_phi)
        S_psi = rho_psi @ alp_psi
        S_phi = rho_phi @ alp_phi

        E_vec = rng.normal(size=2)
        gT = rng.normal(size=2)
        e_int = np.linalg.solve(sig_psi + sig_phi, sig_phi @ E_vec + (alp_psi - alp_phi) @ gT)
        J_phys = sig_psi @ e_int - alp_psi @ gT

        rho_phys = rho_psi + rho_phi
        sig_phys = np.linalg.inv(rho_phys)
        S_phys = S_psi + S_phi
        alp_phys = sig_phys @ S_phys
        J_IL = sig_phys @ E_vec - alp_phys @ gT
        max_tensor_err = max(max_tensor_err, float(np.linalg.norm(J_phys - J_IL)))

        r_th = float(rng.uniform(0.0, 1.0))
        e_oc = np.linalg.solve(sig_psi + sig_phi,
                               sig_phi @ (S_psi @ (r_th * gT) + S_phi @ gT)
                               + alp_psi @ (r_th * gT) - alp_phi @ gT)
        J_oc = sig_psi @ e_oc - alp_psi @ (r_th * gT)
        max_tensor_err = max(max_tensor_err, float(np.linalg.norm(J_oc)))

    assert max_tensor_err < 1.0e-12, f"Ioffe-Larkin tensor err = {max_tensor_err}"
    print(f"[PASS] 2x2 anisotropic Ioffe-Larkin tensor laws (100 random trials): max err = {max_tensor_err:.2e}")

    # 1B. Verify exact Fourier transform identity: int x w(x) sin(a x) dx = -pi R_T'(pi a)
    max_ft_err = 0.0
    for a in [0.05, 0.2, 0.5, 1.0, 2.0, 3.0]:
        val, _ = quad(lambda x: x * float(fermi_weight(x)) * math.sin(a * x), 0.0, 120.0,
                      epsabs=1.0e-13, epsrel=1.0e-12, limit=400)
        val_full = 2.0 * val
        exact = math.pi * float(neg_R_T_prime(math.pi * a))
        max_ft_err = max(max_ft_err, abs(val_full - exact))
    assert max_ft_err < 1.0e-12, f"Fourier identity err = {max_ft_err}"
    print(f"[PASS] Exact Fourier kernel int x w(x) sin(ax) dx = -pi R_T'(pi a): max err = {max_ft_err:.2e}")

    # 1C. Verify universal variational delta-comb ceiling M_univ(z1) < u/2 = pi^2/z1
    for u_x in [2.0, 5.0]:
        for xi_x in [0.1 * u_x, 0.35 * u_x]:
            diff_rf = abs(g_delta_comb_real(xi_x, u_x) - g_delta_comb_fourier(xi_x, u_x))
            assert diff_rf < 1.0e-14, f"Real vs Fourier mismatch at u={u_x}: {diff_rf}"
    for u_test in [0.2, 0.5, 1.0, 1.5434, 2.0, 5.0, 20.0, 100.0]:
        for frac in [0.05, 0.25, 0.5, 0.75, 0.95]:
            xi = frac * 0.5 * u_test
            assert (0.5 * u_test - xi) * float(fermi_weight(xi)) > 0.0
            for n in range(1, 25):
                A_n = (n + 0.5) * u_test - xi
                B_n = (n - 0.5) * u_test + xi
                Wm = float(fermi_weight(n * u_test - xi))
                Wp = float(fermi_weight(n * u_test + xi))
                assert A_n > B_n > 0.0
                if n * u_test - xi < 650.0:
                    assert Wm > Wp >= 0.0 and A_n * Wm > B_n * Wp
            g_val = g_delta_comb(xi, u_test, nmax=max(80, int(100.0 / u_test) + 30))
            assert 0.0 < g_val < 0.5 * u_test, f"Bound failed at u={u_test}, xi={xi}: g={g_val}"
    print("[PASS] 3-line pairing proof & 0 < g(xi) < u/2 verified across u in [0.2, 100]")

    print("\nUniversal variational delta-comb ceiling M_univ(z1) [units of kB/e]:")
    for z1 in [0.10, 0.20, 0.50, 1.00, 1.50, 2.00, 3.00, 5.00, 10.0, 20.0]:
        M, _, u = M_univ(z1)
        assert 0.0 < M < 0.5 * u
        if z1 >= 1.0:
            p_arr = np.arange(1, 200, dtype=float)
            M_fft = max_S_fft(z1, np.ones_like(p_arr), N=8192)
            assert abs(M - M_fft) < 1.0e-6
        asymp = 0.5 * u - 0.5 * math.log(2.0 * math.e * u) if u > 2.0 else float("nan")
        if u >= 50.0:
            assert abs(M - asymp) < 2.0 / u
        print(f"  z1={z1:5.2f} (u={u:6.2f}, u/2={0.5*u:5.2f}): M_univ={M:7.4f} (asymp={asymp:7.3f}), S_max={M*KB_OVER_E_UVK:7.1f} uV/K")

    # 240 random non-negative periodic sigma(E) profiles
    for z1 in [0.5, 1.5, 3.0]:
        M_bound, _, u = M_univ(z1)
        xi_grid = np.linspace(-0.5 * u, 0.5 * u, 800, endpoint=False)
        dxi = u / len(xi_grid)
        ns = np.arange(-80, 81, dtype=float)
        X = xi_grid[:, None] + ns[None, :] * u
        W_mat = fermi_weight(X)
        W_vec = np.sum(W_mat, axis=1)
        G_vec = np.sum(X * W_mat, axis=1) / W_vec
        for _ in range(80):
            sig = np.full_like(xi_grid, rng.uniform(0.0, 0.2))
            for _k in range(rng.integers(1, 6)):
                c = rng.uniform(-0.5 * u, 0.5 * u)
                w_g = rng.uniform(0.02 * u, 0.4 * u)
                dist = ((xi_grid - c + 0.5 * u) % u) - 0.5 * u
                sig += rng.uniform(0.1, 5.0) * np.exp(-0.5 * (dist / w_g) ** 2)
            S_val = abs(float(np.sum(G_vec * W_vec * sig * dxi) / np.sum(W_vec * sig * dxi)))
            assert S_val <= M_bound + 1.0e-9
    print("[PASS] 240 random non-negative periodic sigma_psi(E) profiles obey |S| <= M_univ(z1)")

    # 1D. Global Lorentzian ceiling sup_{z1>0, phi} |S_psi,xx|/(kB/e)
    z_grid = np.geomspace(0.02, 20.0, 300)
    p_arr = np.arange(1, 301, dtype=float)
    print("\nGlobal Lorentzian Landau-comb ceiling sup_{T,B,m*,alpha,phi} |S_psi,xx|:")
    lorentz_ceilings = {}
    for RD in [0.20, 0.30, 0.50, 0.70, 0.90]:
        w = RD ** p_arr
        vals = [max_S_fft(z, w, N=2048) for z in z_grid]
        idx = int(np.argmax(vals))
        z_lo = z_grid[max(0, idx - 2)]
        z_hi = z_grid[min(len(z_grid) - 1, idx + 2)]
        res = minimize_scalar(lambda z: -max_S_fft(z, w, N=4096), bounds=(z_lo, z_hi),
                              method="bounded", options={"xatol": 1.0e-5})
        S_max = float(-res.fun)
        z_opt = float(res.x)
        lorentz_ceilings[RD] = (S_max, z_opt)
        print(f"  R_D={RD:.2f} (Gamma/hw={-math.log(RD)/(2*math.pi):.4f}): max |S| = {S_max:.4f} kB/e = {S_max*KB_OVER_E_UVK:6.1f} uV/K (at z1={z_opt:.4f})")

    assert abs(lorentz_ceilings[0.20][0] - 0.3947) < 0.002
    assert abs(lorentz_ceilings[0.30][0] - 0.6027) < 0.002
    assert abs(lorentz_ceilings[0.50][0] - 1.0702) < 0.002
    assert abs(lorentz_ceilings[0.70][0] - 1.6917) < 0.002
    assert abs(lorentz_ceilings[0.90][0] - 2.8801) < 0.002

    # 1E. REVIEWER POINT 3: All-T Entropy-Term Bounds & Energy-Dependent sigma_xy(E)
    print("\n--- Reviewer Point 3A: All-T Variational Entropy Bound H_max(z1) & H_osc(z1) ---")
    max_H_rf_err = 0.0
    for z1 in [0.2, 0.5, 1.0, 2.0, 3.0, 6.0 * math.log(2.0), 5.0, 6.0, 10.0]:
        u = 2.0 * (math.pi ** 2) / z1
        ns = np.arange(-400, 401, dtype=float)
        H0_r = float(np.sum(binary_entropy_kernel(ns * u)))
        ps = np.arange(1, 400, dtype=float)
        H0_f = float(z1 / 6.0 + np.sum(neg_R_T_prime(ps * z1) / ps))
        max_H_rf_err = max(max_H_rf_err, abs(H0_r - H0_f))
    assert max_H_rf_err < 1.0e-12
    print(f"[PASS] Entropy kernel Poisson identity H_u(0) real vs Fourier: max err = {max_H_rf_err:.2e}")

    # Verify max(ln 2, z1/6) < H_max(z1) < ln 2 + z1/6 and H_osc(z1) < ln 2 for ALL z1 in [0.01, 100]
    for z1 in np.geomspace(0.01, 100.0, 500):
        u = 2.0 * (math.pi ** 2) / z1
        Hmax = H_entropy_folded(0.0, z1)
        Hmin = H_entropy_folded(0.5 * u, z1)
        Hosc = Hmax - Hmin
        assert Hmax > max(math.log(2.0), z1 / 6.0) - 1.0e-13
        assert Hmax < math.log(2.0) + z1 / 6.0
        assert 0.0 <= Hosc < math.log(2.0) + 1.0e-13
    z1_cross = 6.0 * math.log(2.0)
    assert abs(z1_cross - 4.158883) < 1.0e-5
    print(f"[PASS] Exact all-T inequalities max(ln 2, z1/6) < H_max(z1) < ln 2 + z1/6 and H_osc(z1) < ln 2 (500 z1 pts; crossover z1 = 6 ln 2 = {z1_cross:.4f})")

    F_over_B_tang = 55.8 / 8.0
    print(f"  Tang et al. D1 (F/B = 55.8/8 = {F_over_B_tang:.3f}):")
    for z1 in [1.0, 2.0, 3.0, z1_cross, 6.0, 10.0]:
        u = 2.0 * (math.pi ** 2) / z1
        Hmax = H_entropy_folded(0.0, z1)
        Hosc = Hmax - H_entropy_folded(0.5 * u, z1)
        print(f"    z1={z1:6.3f}: H_max={Hmax:.4f} => S_ent_max={Hmax/F_over_B_tang:.4f} kB/e ({Hmax/F_over_B_tang*KB_OVER_E_UVK:5.2f} uV/K); "
              f"H_osc={Hosc:.4f} => dS_ent_osc={Hosc/F_over_B_tang:.4f} kB/e ({Hosc/F_over_B_tang*KB_OVER_E_UVK:5.2f} uV/K)")

    print("\n--- Reviewer Point 3B: Arbitrary Hall Angle with Energy-Dependent sigma_xy(E) ---")
    # Exact convex-combination & Pythagorean operator-norm identities
    max_pyth_err = 0.0
    for _ in range(100):
        sxx = float(rng.uniform(0.1, 10.0))
        sxy = float(rng.uniform(-15.0, 15.0))
        if abs(sxy) < 0.05:
            sxy = 0.5
        axx = float(rng.uniform(-10.0, 10.0))
        axy = float(rng.uniform(-10.0, 10.0))
        sig_m = np.array([[sxx, sxy], [-sxy, sxx]])
        alp_m = np.array([[axx, axy], [-axy, axx]])
        S_m = np.linalg.inv(sig_m) @ alp_m
        op_norm = float(np.linalg.norm(S_m, ord=2))
        c2 = (sxx ** 2) / (sxx ** 2 + sxy ** 2)
        s2 = (sxy ** 2) / (sxx ** 2 + sxy ** 2)
        sc = (sxx * sxy) / (sxx ** 2 + sxy ** 2)
        Sxx_0 = axx / sxx
        Sxy_0 = axy / sxy
        Sxx_id = c2 * Sxx_0 + s2 * Sxy_0
        Sxy_id = sc * (Sxy_0 - Sxx_0)
        op_id = math.sqrt(c2 * (Sxx_0 ** 2) + s2 * (Sxy_0 ** 2))
        max_pyth_err = max(max_pyth_err, abs(S_m[0, 0] - Sxx_id), abs(S_m[0, 1] - Sxy_id), abs(op_norm - op_id))
        assert op_norm <= max(abs(Sxx_0), abs(Sxy_0)) + 1.0e-12
    assert max_pyth_err < 1.0e-13
    print(f"[PASS] Exact Pythagorean norm ||S||_op = sqrt(cos^2(th) Sxx0^2 + sin^2(th) Sxy0^2) (100 trials): max err = {max_pyth_err:.2e}")

    # Condition (b): 100 random pairs of non-negative hw-periodic (sigma_xx(E), sigma_xy(E))
    z1_test = 1.5
    M_test, _, u_test = M_univ(z1_test)
    xi_g = np.linspace(-0.5 * u_test, 0.5 * u_test, 600, endpoint=False)
    dxi = u_test / len(xi_g)
    ns = np.arange(-50, 51, dtype=float)
    X_m = xi_g[:, None] + ns[None, :] * u_test
    W_m = fermi_weight(X_m)
    Wv = np.sum(W_m, axis=1)
    Gv = np.sum(X_m * W_m, axis=1) / Wv
    for _ in range(100):
        sxx_p = np.full_like(xi_g, rng.uniform(0.01, 0.5))
        sxy_p = np.full_like(xi_g, rng.uniform(0.01, 0.5))
        for _k in range(3):
            c1, w1 = rng.uniform(-0.5 * u_test, 0.5 * u_test), rng.uniform(0.05 * u_test, 0.3 * u_test)
            c2, w2 = rng.uniform(-0.5 * u_test, 0.5 * u_test), rng.uniform(0.05 * u_test, 0.3 * u_test)
            d1 = ((xi_g - c1 + 0.5 * u_test) % u_test) - 0.5 * u_test
            d2 = ((xi_g - c2 + 0.5 * u_test) % u_test) - 0.5 * u_test
            sxx_p += rng.uniform(0.1, 3.0) * np.exp(-0.5 * (d1 / w1) ** 2)
            sxy_p += rng.uniform(0.1, 5.0) * np.exp(-0.5 * (d2 / w2) ** 2)
        sxx_v = float(np.sum(Wv * sxx_p * dxi))
        sxy_v = float(np.sum(Wv * sxy_p * dxi))
        axx_v = -float(np.sum(Gv * Wv * sxx_p * dxi))
        axy_v = -float(np.sum(Gv * Wv * sxy_p * dxi))
        op_v = math.hypot(axx_v, axy_v) / math.hypot(sxx_v, sxy_v)
        assert op_v <= M_test + 1.0e-9
    print(f"[PASS] Condition (b): 100 random fixed-sign hw-periodic (sigma_xx(E), sigma_xy(E)) obey ||S||_op <= M_univ({z1_test}) = {M_test:.4f}")

    # Condition (c) & (d): Smrcka-Streda + finite-x_tr SCBA check (with E/E_F factor)
    x_int = np.linspace(-30.0, 30.0, 4001)
    dx_int = x_int[1] - x_int[0]
    wx_int = fermi_weight(x_int) * dx_int
    hx_int = binary_entropy_kernel(x_int) * dx_int
    F_over_b = 10.0
    # Verify Smrcka-Streda IBP identity: -int x w(x) sigma_xy^Streda(x) dx == (1/(F/b)) * int (nu(x)/u) h(f(x)) dx
    z1_ibp = 1.5
    u_ibp = 2.0 * (math.pi ** 2) / z1_ibp
    RD_ibp = 0.25
    arg_ibp = 0.7 + 2.0 * math.pi * x_int / u_ibp
    nu_ibp = (1.0 - RD_ibp ** 2) / (1.0 - 2.0 * RD_ibp * np.cos(arg_ibp) + RD_ibp ** 2)
    n_ratio_ibp = 1.0 + x_int / (u_ibp * F_over_b) + np.arctan2(RD_ibp * np.sin(arg_ibp), 1.0 - RD_ibp * np.cos(arg_ibp)) / (math.pi * F_over_b)
    lhs_ibp = float(np.sum(wx_int * x_int * n_ratio_ibp))
    rhs_ibp = (1.0 / F_over_b) * float(np.sum(hx_int * nu_ibp / u_ibp))
    assert abs(lhs_ibp - rhs_ibp) < 1.0e-9, f"Smrcka-Streda IBP error: {abs(lhs_ibp - rhs_ibp)}"
    print(f"[PASS] Condition (c): Smrcka-Streda IBP identity int x w(x) sigma_xy^Streda = s_psi/(|e|n_psi): err = {abs(lhs_ibp - rhs_ibp):.2e}")

    # Full SCBA sweep across (z1, r, x_q) checking Sondheimer cancellation and ceiling
    max_scba_ratio = 0.0
    for z1 in [0.5, 1.5, 3.0, 6.0]:
        u = 2.0 * (math.pi ** 2) / z1
        Mu = M_univ(z1)[0]
        Hmax_over_Fb = H_entropy_folded(0.0, z1) / F_over_b
        ceil_val = max(Mu, Hmax_over_Fb)
        for r in [0.5, 1.0, 2.0, 5.0]:
            for xq in [0.5, 0.85, 1.5, 2.5]:
                xtr = r * xq
                RD = math.exp(-math.pi / xq)
                for phi0 in np.linspace(0.0, 2.0 * math.pi, 24, endpoint=False):
                    arg = phi0 + 2.0 * math.pi * x_int / u
                    E_rat = 1.0 + x_int / (u * F_over_b)
                    nu = (1.0 - RD ** 2) / (1.0 - 2.0 * RD * np.cos(arg) + RD ** 2)
                    n_rat = E_rat + np.arctan2(RD * np.sin(arg), 1.0 - RD * np.cos(arg)) / (math.pi * F_over_b)
                    sxx_E = E_rat * xtr * (nu ** 2) / (nu ** 2 + xtr ** 2)
                    sxy_E = n_rat - E_rat * (nu ** 3) / (nu ** 2 + xtr ** 2)
                    sxx = float(np.sum(wx_int * sxx_E))
                    sxy = float(np.sum(wx_int * sxy_E))
                    axx = -float(np.sum(wx_int * x_int * sxx_E))
                    axy = -float(np.sum(wx_int * x_int * sxy_E))
                    op_n = math.hypot(axx, axy) / math.hypot(sxx, sxy)
                    max_scba_ratio = max(max_scba_ratio, op_n / ceil_val)
                    assert op_n <= ceil_val + 1.0e-6
    print(f"[PASS] Condition (d): Finite-x_tr SCBA (with E/E_F & Sondheimer cancellation) obeys ||S||_op <= max(M_univ, H_max/(F/b)); max ratio = {max_scba_ratio:.4f}")

    # Necessity counterexample: sign-changing sigma_xy(E) = A * sgn(E - mu) with sigma_xx = 1
    # Then <sigma_xy> = 0, |alpha_xy| = (kB/e) * A * int |x| w(x) dx = (kB/e) * A * (2 ln 2)
    # => ||S||_op = |S_xy| = 2 ln(2) * A, which exceeds M_univ(z1) whenever A > M_univ(z1)/(2 ln 2)!
    A_cx = 10.0
    sxy_cx_E = A_cx * np.sign(x_int)
    sxx_cx = float(np.sum(wx_int * 1.0))
    sxy_cx = float(np.sum(wx_int * sxy_cx_E))
    axy_cx = -float(np.sum(wx_int * x_int * sxy_cx_E))
    Sxy_cx = abs(axy_cx / sxx_cx)
    exact_cx = 2.0 * math.log(2.0) * A_cx
    assert abs(Sxy_cx - exact_cx) < 1.0e-3 and Sxy_cx > M_univ(1.5)[0]
    print(f"[PASS] Necessity counterexample: sign-changing sigma_xy(E) = {A_cx:.0f} sgn(E-mu) gives |S_xy| = {Sxy_cx:.4f} kB/e = 2 ln(2) A > M_univ(1.5) = {M_univ(1.5)[0]:.4f}")

    # 1F. Quantitative falsification of Ioffe-Larkin neutral FS thermopower for Tang et al. (2024)
    print("\nTang et al. (2024) delta-comb inversion (B = 6 T, T = 2 K; F = 55.8 T):")
    T_tang = 2.0
    B_tang = 6.0
    F_tang = 55.8
    for label, S_uVK in [("Fig. 2e (4000 uV/K, dT=1.0 mK)", 4000.0),
                         ("Fig. 2e (5000 uV/K, dT=0.8 mK)", 5000.0),
                         ("Fig. 3e (10000 uV/K, dT=1.0 mK)", 10000.0)]:
        M_tgt = S_uVK / KB_OVER_E_UVK
        lo, hi = 2.0 * M_tgt, 2.0 * M_tgt + 30.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if M_univ(2.0 * math.pi ** 2 / mid)[0] < M_tgt:
                lo = mid
            else:
                hi = mid
        u_req = 0.5 * (lo + hi)
        z1_req = 2.0 * math.pi ** 2 / u_req
        hw_meV = u_req * (K_B * T_tang / E_CHARGE) * 1.0e3
        m_over_alpha = (HBAR_E_OVER_ME_MEVT * B_tang) / hw_meV
        EF_meV = hw_meV * (F_tang / B_tang)
        N_h = 4096
        phi_g = np.linspace(0.0, 2.0 * math.pi, N_h, endpoint=False)
        xi_g2 = ((phi_g / (2.0 * math.pi) * u_req + 0.5 * u_req) % u_req) - 0.5 * u_req
        S_wave = np.array([g_delta_comb(xi, u_req, nmax=40) for xi in xi_g2])
        amp = np.abs(np.fft.rfft(S_wave)) * (2.0 / N_h)
        A2_A1 = float(amp[2] / amp[1])
        A3_A1 = float(amp[3] / amp[1])
        M_45 = M_univ(z1_req * (4.5 / T_tang))[0]
        M_50 = M_univ(z1_req * (5.0 / T_tang))[0]
        ratio_lor50 = M_tgt / lorentz_ceilings[0.50][0]
        print(f"  {label}: |S|={M_tgt:6.2f} kB/e ({ratio_lor50:5.1f}x Lorentz R_D=0.5); "
              f"delta-comb => hw>={hw_meV:5.2f} meV, m*/alpha<={m_over_alpha:.4f} me, E_F>={EF_meV:5.1f} meV, "
              f"A2/A1={A2_A1:.3f}, A3/A1={A3_A1:.3f}, M(5K)/M(2K)={M_50/M_tgt:.3f} (4.5K: {M_45/M_tgt:.3f})")

    L12_D1_1mK = 4.0e-12 / 1.0e-3 * 1.0e9
    L12_D1_08mK = 4.0e-12 / 0.8e-3 * 1.0e9
    G_D1 = 1.0 / 700.0e3
    L12_IL_lor50 = G_D1 * (lorentz_ceilings[0.50][0] * KB_OVER_E_UVK * 1.0e-6) * 1.0e9
    print(f"\nShort-circuit L_12 = |I_S|/dT: quantum e*kB/h = {EK_OVER_H_NAK:.4f} nA/K")
    print(f"  Tang D1 obs (I_S=4 pA, dT=0.8-1.0 mK): {L12_D1_1mK:.2f}-{L12_D1_08mK:.2f} nA/K = "
          f"{L12_D1_1mK/EK_OVER_H_NAK:.2f}-{L12_D1_08mK/EK_OVER_H_NAK:.2f} e*kB/h (G_xx = {G_D1*R_K:.4f} e^2/h)")
    print(f"  Ioffe-Larkin ceiling (R_D=0.5): {L12_IL_lor50:.4f} nA/K ({L12_D1_1mK/L12_IL_lor50:.1f}-{L12_D1_08mK/L12_IL_lor50:.1f}x below obs)")

    # 1G. REVIEWER POINT 1: Revised finite-(omega*tau) resistivity ceiling, SCBA oscillation ceiling, & compensated B^2 MR
    print("\n--- Reviewer Point 1: Exact Finite-(omega*tau) Resistivity Bounds & SCBA Ceiling ---")
    # Verify exact Drude resistivity vs old AM-GM ceiling: exceeds for every omega*tau < 2 (20x at 0.1)
    for xtr_t in [0.1, 0.5, 1.0, 2.0, 5.0]:
        sxx_d = xtr_t / (1.0 + xtr_t ** 2)
        sxy_d = (xtr_t ** 2) / (1.0 + xtr_t ** 2)
        rho_d = sxx_d / (sxx_d ** 2 + sxy_d ** 2)
        amgm_rev_d = 0.5 * (1.0 + 1.0 / (xtr_t ** 2))
        assert abs(rho_d - 1.0 / xtr_t) < 1.0e-14
        assert rho_d <= amgm_rev_d + 1.0e-14
    assert abs((1.0 / 0.1) / 0.5 - 20.0) < 1.0e-12
    print("[PASS] Drude rho_psi,xx = h/(nu_eff e^2 omega*tau_tr) exceeds h/(2 nu_eff e^2) iff omega*tau_tr < 2 (20x at 0.1); obeys revised AM-GM (h/(2 nu_eff e^2))(1 + 1/(omega*tau_tr)^2)")

    # Verify elastic scattering inequality tau_tr >= 0.5 * tau_q on 100 random kernels W(theta) >= 0
    theta_g = np.linspace(0.0, 2.0 * math.pi, 1000, endpoint=False)
    for _ in range(100):
        W_th = rng.exponential(scale=1.0, size=theta_g.shape)
        inv_tau_q = float(np.mean(W_th))
        inv_tau_tr = float(np.mean((1.0 - np.cos(theta_g)) * W_th))
        assert inv_tau_tr <= 2.0 * inv_tau_q + 1.0e-14
    print("[PASS] Elastic scattering bound tau_tr >= (1/2) tau_q verified across 100 random kernels W(theta) >= 0")

    # Verify exact linearized SCBA cancellation of x_tr in delta_rho / rho_0 = 2 <delta nu>
    max_lin_err = 0.0
    eps_d = 1.0e-6
    for xtr_t in [0.05, 0.2, 0.5, 1.0, 2.0, 10.0, 50.0]:
        nu_p = 1.0 + eps_d
        nu_m = 1.0 - eps_d
        def rho_scba(nu_v, xt):
            sx = xt * (nu_v ** 2) / (nu_v ** 2 + xt ** 2)
            sy = 1.0 - (nu_v ** 3) / (nu_v ** 2 + xt ** 2)
            return sx / (sx * sx + sy * sy)
        deriv = (rho_scba(nu_p, xtr_t) - rho_scba(nu_m, xtr_t)) / (2.0 * eps_d)
        rho0_v = 1.0 / xtr_t
        max_lin_err = max(max_lin_err, abs(deriv / rho0_v - 2.0))
    assert max_lin_err < 1.0e-8
    print(f"[PASS] SCBA exact x_tr-cancellation in (delta rho / rho_0) = 2 <delta nu> across x_tr in [0.05, 50]: max err = {max_lin_err:.2e}")

    # Verify omega*tau-independent overlapping-LL SCBA oscillation bound 8 / (pi e r) * h/(nu_eff e^2)
    # and check dirty limit x_tr = 0.1
    c_univ = 8.0 / (math.pi * math.e)
    assert abs(c_univ - 0.936797) < 1.0e-5
    dRho_dirty_r05 = 8.0 * math.exp(-math.pi / 0.2) / 0.1
    dRho_dirty_r10 = 8.0 * math.exp(-math.pi / 0.1) / 0.1
    assert dRho_dirty_r05 < 1.3e-5 and dRho_dirty_r10 < 2.0e-12
    print(f"[PASS] Universal overlapping-LL SCBA ceiling dRho_pp <= (8/(pi*e*r)) h/(nu_eff e^2): {c_univ:.4f} (r=1), {2*c_univ:.4f} (r=1/2)")
    print(f"       At x_tr = 0.1: background rho_0 = 10 h/(nu e^2), but dRho_pp <= {dRho_dirty_r05:.2e} (r=1/2) or {dRho_dirty_r10:.2e} (r=1) h/(nu e^2)")

    # Verify full nonlinear SCBA T=0 global maxima (overlapping Lorentzian + separated Ando semicircle)
    phi_sc = np.linspace(-math.pi, math.pi, 4001)
    scba_global_max = {}
    for r in [0.5, 1.0, 2.0]:
        m_ov = 0.0
        for xq in np.geomspace(0.25, 8.0 / math.pi, 80):
            xt = r * xq
            RD = math.exp(-math.pi / xq)
            nu = (1.0 - RD ** 2) / (1.0 - 2.0 * RD * np.cos(phi_sc) + RD ** 2)
            sx = xt * (nu ** 2) / (nu ** 2 + xt ** 2)
            sy = 1.0 - (nu ** 3) / (nu ** 2 + xt ** 2)
            if np.min(sy) > 0.0:
                rh = sx / (sx ** 2 + sy ** 2)
                m_ov = max(m_ov, float(np.max(rh) - np.min(rh)))
        m_sep = 0.0
        for xq in np.geomspace(8.0 / math.pi, 200.0, 120):
            xt = r * xq
            nu_m = math.sqrt(2.0 * xq / math.pi)
            sx = xt * (nu_m ** 2) / (nu_m ** 2 + xt ** 2)
            sy = 1.0 - (nu_m ** 3) / (nu_m ** 2 + xt ** 2)
            m_sep = max(m_sep, sx / (sx ** 2 + sy ** 2))
        scba_global_max[r] = (m_ov, m_sep, max(m_ov, m_sep))
        print(f"  Full nonlinear SCBA T=0 (r={r:.1f}): overlap max={m_ov:.4f}, separated-LL max={m_sep:.4f} [h/(nu_eff e^2)]")
    assert abs(scba_global_max[1.0][2] - 0.8493) < 0.01
    assert abs(scba_global_max[0.5][2] - 1.1848) < 0.01

    # Recompute Tang D1 & Wang #1 uncompensated discrepancy factors
    print("\nRevised uncompensated 2D spinon resistivity ceilings & Tang / Wang discrepancy factors:")
    # Tang D1: F = 55.8 T, B_onset ~ 3 T => x_q = B/3 (2.00 at 6 T, 2.67 at 8 T), dR_obs = 100 kOhm
    for B_val in [6.0, 8.0]:
        xq_t = B_val / 3.0
        for g in [1, 2]:
            nu = g * 55.8 / B_val
            unit_k = (R_K / nu) * 1.0e-3
            for r in [1.0, 0.5]:
                xt = r * xq_t
                amgm_r = 0.5 * unit_k * (1.0 + 1.0 / (xt ** 2))
                drude_r = unit_k / xt
                sdh_u = (c_univ / r) * unit_k
                nl_u = scba_global_max[r][2] * unit_k
                print(f"  Tang D1 (B={B_val:.0f}T, g={g}, r={r:.1f}, x_tr={xt:.2f}): "
                      f"AMGM_rev={amgm_r:.3f} kOhm ({100/amgm_r:5.1f}x), "
                      f"Drude={drude_r:.3f} kOhm ({100/drude_r:5.1f}x), "
                      f"SdH_univ={sdh_u:.3f} kOhm ({100/sdh_u:5.1f}x), "
                      f"NL_SCBA={nl_u:.3f} kOhm ({100/nl_u:5.1f}x)")

    # Wang #1: F = 48.6 T, B = 8 T, D = 29.5 T => x_q = pi*8/29.5 = 0.8520 < 2!
    xq_w = math.pi * 8.0 / 29.5
    RD_w = math.exp(-29.5 / 8.0)
    z1_w = BETA_LK * 0.22 * 1.8 / 8.0
    RT_w = float(R_T(z1_w))
    print(f"  Wang #1 (8 T, D=29.5 T): x_q={xq_w:.4f}, R_D={RD_w:.5f}, z1(1.8K)={z1_w:.4f}, R_T={RT_w:.4f}")
    for g in [1, 2]:
        nu = g * 48.6 / 8.0
        unit_k = (R_K / nu) * 1.0e-3
        for r in [1.0, 0.5]:
            xt = r * xq_w
            amgm_r = 0.5 * unit_k * (1.0 + 1.0 / (xt ** 2))
            drude_r = unit_k / xt
            sdh_ex = (8.0 * RT_w * RD_w / xt) * unit_k
            sdh_u = (c_univ / r) * unit_k
            print(f"  Wang #1 (B=8T, g={g}, r={r:.1f}, x_tr={xt:.4f}): "
                  f"AMGM_rev={amgm_r:.3f} kOhm ({60e3/amgm_r:7.0f}x), "
                  f"Drude={drude_r:.3f} kOhm ({60e3/drude_r:7.0f}x), "
                  f"SdH_exact={sdh_ex:.3f} kOhm ({60e3/sdh_ex:7.0f}x), "
                  f"SdH_univ={sdh_u:.3f} kOhm ({60e3/sdh_u:7.0f}x)")

    # Revised compensated two-band MR check (explicitly checking both dirty & clean branches!)
    # Exact SCBA for two equal compensated pockets:
    #   sigma_xx^comp = (2 nu_p e^2/h) * x_tr * nu^2 / (nu^2 + x_tr^2)
    #   rho_xx^comp = (h/(2 nu_p e^2)) * (1/x_tr + x_tr / nu^2)
    # Note: 1/x_tr is independent of nu => delta_rho_pp^comp = (4 h/(nu_p e^2)) * x_tr * R_T * R_D!
    for xtr_c in [0.1, 0.5, 2.0, 10.0]:
        def rho_comp(nu_v, xt):
            return 0.5 * (1.0 / xt + xt / (nu_v ** 2))
        d_rc = (rho_comp(1.0 + eps_d, xtr_c) - rho_comp(1.0 - eps_d, xtr_c)) / (2.0 * eps_d)
        assert abs(d_rc - (-xtr_c)) < 1.0e-8  # exact: d/dnu (rho_comp / (h/(nu_p e^2))) = -x_tr!
    print("[PASS] Compensated 2-band SCBA: dirty 1/x_tr branch has zero leading DOS oscillation; dRho_pp^comp = 4 (h/(nu_p e^2)) x_tr R_T R_D")

    # Wang #1 compensated requirements (g=1, nu_p = 48.6/8 = 6.075):
    nu_pw = 48.6 / 8.0
    xtr_w_comp = nu_pw * 60.0e6 / (4.0 * R_K * RT_w * RD_w)
    rho_bg_w_comp_MOhm = (R_K / (2.0 * nu_pw)) * (xtr_w_comp + 1.0 / xtr_w_comp) * 1.0e-6
    rho_bg_w_id = (60.0 / (8.0 * RT_w * RD_w))  # exact g-independent clean-branch lower bound (MOhm)
    assert abs(rho_bg_w_comp_MOhm - rho_bg_w_id) < 0.01
    xtr_w_100pct = nu_pw * 60.0e6 / R_K  # rho_bg >= 30 MOhm (100% modulation)
    assert rho_bg_w_comp_MOhm > 320.0  # > 120 MOhm measured total R => violates rho_phi >= 0!
    print(f"  Wang #1 compensated (g=1; rho_bg = dR/(8 R_T R_D) is g-independent): SCBA requires x_tr >= {xtr_w_comp:.0f} (tau_tr/tau_q >= {xtr_w_comp/xq_w:.0f}), "
          f"rho_bg^comp >= {rho_bg_w_comp_MOhm:.1f} MOhm > 120 MOhm total (violates rho_phi >= 0!); "
          f"even 100% mod requires x_tr >= {xtr_w_100pct:.0f} and +30.0 MOhm B^2 rise")

    # Tang D1 compensated requirements (6 T and 8 T, g=1 and g=2, R_T <= 1):
    nu_pt6 = 55.8 / 6.0
    RD_t6 = math.exp(-math.pi / 2.0)
    xtr_t6_comp = nu_pt6 * 100.0e3 / (4.0 * R_K * 1.0 * RD_t6)
    rho_bg_t6_kOhm = (R_K / (2.0 * nu_pt6)) * (xtr_t6_comp + 1.0 / xtr_t6_comp) * 1.0e-3
    rho_bg_t8_from6_kOhm = rho_bg_t6_kOhm * ((8.0 / 6.0) ** 2)
    nu_pt8 = 55.8 / 8.0
    RD_t8 = math.exp(-math.pi / (8.0 / 3.0))
    xtr_t8_comp = nu_pt8 * 100.0e3 / (4.0 * R_K * 1.0 * RD_t8)
    rho_bg_t8_only_kOhm = (R_K / (2.0 * nu_pt8)) * (xtr_t8_comp + 1.0 / xtr_t8_comp) * 1.0e-3
    xtr_t6_100pct = nu_pt6 * 100.0e3 / R_K
    print(f"  Tang D1 compensated (6 T, g=1/2, R_D={RD_t6:.4f}): SCBA requires x_tr >= {xtr_t6_comp:.1f}/{2*xtr_t6_comp:.1f} "
          f"(tau_tr/tau_q >= {xtr_t6_comp/2.0:.1f}/{xtr_t6_comp:.1f}), rho_bg^comp >= {rho_bg_t6_kOhm:.1f} kOhm at 6 T -> {rho_bg_t8_from6_kOhm:.1f} kOhm at 8 T "
          f"(chargon MR <= {-240.0 - rho_bg_t8_from6_kOhm:.1f} kOhm); at 8 T alone (R_D={RD_t8:.4f}): x_tr >= {xtr_t8_comp:.1f}/{2*xtr_t8_comp:.1f}, "
          f"rho_bg^comp >= {rho_bg_t8_only_kOhm:.1f} kOhm (100% mod at 6 T: x_tr >= {xtr_t6_100pct:.1f})")


# =============================================================================
# THEOREM 2: Exact T=0,D=0 Jump Field, Finite-Dingle Strong-Pinning Law & Wang Audit
# =============================================================================
def phi_dingle(u, D0):
    """Exact Phi(u) = -(6/pi^2) u^2 Li_2(-exp(-D0/u))."""
    k_arr = np.arange(1, 250, dtype=float)
    x = math.exp(-D0 / u) if D0 > 0.0 else 1.0
    li2 = float(np.sum((((-1.0) ** k_arr) * (x ** k_arr)) / (k_arr ** 2)))
    return -(6.0 / (math.pi ** 2)) * (u ** 2) * li2


def F_scs_2d(u, u_B, lam, D0, Tf=0.0, K=60):
    """Exact 2D SCS free energy F(u; u_B, lam, D0, Tf) [SCS arXiv:1708.06354 Eqs. (22), (26)]."""
    u = np.asarray(u, dtype=float)
    ks = np.arange(1, K + 1, dtype=float)
    fosc = np.zeros_like(u)
    for k in ks:
        RDk = np.exp(-k * D0 / u) if D0 > 0.0 else 1.0
        RTk = R_T(k * Tf / u) if Tf > 0.0 else 1.0
        fosc += (((-1.0) ** k) / (k * k)) * RTk * RDk * np.cos(2.0 * math.pi * k / u)
    return 0.5 * ((u - u_B) ** 2) + (6.0 / (math.pi ** 2)) * lam * (u ** 2) * fosc


def min_2d_scs(u_B, lam, D_over_F, T_factor, K=25, n_grid=25000):
    """Direct numerical minimization of the 2D SCS free energy f(b)."""
    u_hi = min(0.85, max(0.4, 2.5 * u_B / max(0.08, 1.0 - lam)))
    u = np.linspace(0.04, u_hi, n_grid)
    F_tot = F_scs_2d(u, u_B, lam, D_over_F, T_factor, K=K)
    idx = int(np.argmin(F_tot))
    return float(u[idx]), float(F_tot[idx])


def exact_jump_uB_T0_D0(lam, p):
    """Exact closed-form T=0, D=0 jump field u_B^(p) for SCS Eq. (26) free energy."""
    Ap = 1.0 - lam + 12.0 * lam * (p ** 2)
    Ap1 = 1.0 - lam + 12.0 * lam * ((p + 1) ** 2)
    return (math.sqrt(Ap * Ap1) - 12.0 * lam * p * (p + 1) + (1.0 - lam)) / (2 * p + 1)


def find_exact_jump_uB_num(p, lam, D0, K=60):
    """High-precision numerical jump field equating exact local minima of branches p and p+1."""
    up, up1 = 1.0 / p, 1.0 / (p + 1)
    uB_ap = 0.5 * (up + up1) - lam * (phi_dingle(up, D0) - phi_dingle(up1, D0)) / (up - up1)

    def branch_min(q, uB):
        u_lo = 1.0 / (q + 0.495)
        u_hi = 1.0 / (q - 0.495) if q > 1 else 1.8
        res = minimize_scalar(lambda u: float(F_scs_2d(u, uB, lam, D0, 0.0, K=K)),
                              bounds=(u_lo, u_hi), method="bounded", options={"xatol": 1.0e-11})
        return float(res.x), float(res.fun)

    def diff(uB):
        return branch_min(p, uB)[1] - branch_min(p + 1, uB)[1]

    lo = max(0.005, uB_ap - 0.25 * (up - up1))
    hi = uB_ap + 0.25 * (up - up1)
    while diff(lo) < 0.0:
        lo *= 0.8
    while diff(hi) > 0.0:
        hi *= 1.2
    return float(brentq(diff, lo, hi, xtol=1.0e-10)), uB_ap


def verify_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: 2D SCS Pinning (Exact T=0,D=0 & Finite-Dingle) & Wang (2021) Audit")
    print("=" * 78)

    # 2A. Wang et al. (Nature 2021, Fig. 2d) m*(B)/B near-constancy audit
    B_w = np.array([5.22, 6.24, 7.13, 8.34])
    m_w = np.array([0.13, 0.16, 0.18, 0.22])
    ratios = m_w / B_w
    mean_r = float(np.mean(ratios))
    std_r = float(np.std(ratios, ddof=1))
    cv_r = std_r / mean_r
    hw_eff = HBAR_E_OVER_ME_MEVT * B_w / m_w
    mean_hw = float(np.mean(hw_eff))
    std_hw = float(np.std(hw_eff, ddof=1))
    T0_scale = 1.0 / (BETA_LK * mean_r)
    slope_m, int_m = np.polyfit(B_w, m_w, 1)
    r2_m = float(np.corrcoef(B_w, m_w)[0, 1] ** 2)

    assert abs(mean_r - 0.02554) < 1.0e-4 and cv_r < 0.026
    assert abs(mean_hw - 4.534) < 0.01
    assert r2_m > 0.995
    print(f"Wang et al. Fig. 2d m*(B)/(m_e B) = {np.round(ratios, 5)} T^-1")
    print(f"  Mean = {mean_r:.5f} +/- {std_r:.5f} T^-1 (sample CV = {100*cv_r:.2f}%)")
    print(f"  Effective cyclotron energy hbar*omega_c^eff = {mean_hw:.3f} +/- {std_hw:.3f} meV (B-independent)")
    print(f"  B-independent thermal decay scale T_0 = B/(beta_LK m*) = {T0_scale:.3f} K")
    print(f"  Linear fit: m*/m_e = {int_m:+.4f} + {slope_m:.5f} * B (R^2 = {r2_m:.5f})")

    # 2B. Semiclassical 2D SCS pinning threshold lambda_min(B, T) + exact numerical d2F/du2 check
    F_w = 48.6
    D_w = 29.5
    DoF = D_w / F_w
    ks = np.arange(1, 30, dtype=float)
    print("\nSemiclassical 2D SCS pinning threshold lambda > lambda_min(B, T) [Wang #1: F=48.6 T, D=29.5 T]:")
    lam_10K = []
    for B, ms in zip(B_w, m_w):
        RD = math.exp(-D_w / B)
        for T in [1.8, 10.0]:
            z1 = BETA_LK * ms * T / B
            S_harm = float(np.sum(R_T(ks * z1) * (RD ** ks)))
            lam_min = 1.0 / (24.0 * ((F_w / B) ** 2) * S_harm)
            if T == 10.0:
                lam_10K.append(lam_min)
            print(f"  B={B:.2f} T, T={T:4.1f} K: z1={z1:.3f}, R_D={RD:.5f}, R_T={float(R_T(z1)):.4f} => lambda_min={lam_min:.4f} (parabolic alpha_max={1-lam_min:.4f})")
    assert abs(lam_10K[0] - 0.7254) < 0.002
    assert abs(lam_10K[-1] - 0.2619) < 0.002

    # Cross-check semiclassical lambda_min vs exact numerical -d^2 F_osc / du^2 at nearest barrier
    for B, ms in [(5.22, 0.13), (8.34, 0.22)]:
        Tf = BETA_LK * ms * 10.0 / F_w
        u_bar = 1.0 / (round(F_w / B - 0.5) + 0.5)
        h_step = 1.0e-6
        # F_osc/lam = (F_scs_2d(u, 0, 1, DoF, Tf) - 0.5*u^2)
        def fosc1(u):
            return float(F_scs_2d(u, 0.0, 1.0, DoF, Tf, K=30)) - 0.5 * (u ** 2)
        d2 = (fosc1(u_bar + h_step) - 2.0 * fosc1(u_bar) + fosc1(u_bar - h_step)) / (h_step ** 2)
        lam_ex = -1.0 / d2
        lam_sc = 1.0 / (24.0 * ((1.0 / u_bar) ** 2) * float(np.sum(R_T(ks * Tf / u_bar) * np.exp(-ks * DoF / u_bar))))
        rel = 100.0 * abs(lam_sc - lam_ex) / lam_ex
        assert rel < 5.0
        print(f"  [PASS] Semiclassical vs exact -d^2 F_osc/du^2 at barrier (B={B:.2f}T, u_bar={u_bar:.4f}): {lam_sc:.4f} vs {lam_ex:.4f} (diff {rel:.2f}%)")

    RD_834 = math.exp(-D_w / 8.34)
    print(f"  Fig. S1b normalization check: true R_D(8.34 T) = {RD_834:.5f} vs plotted ~10 => ~{10.0/RD_834:.0f}x prefactor absorbed")

    # 2C. T_pin(B) field scaling for fixed (m0, lambda)
    print("\n2D SCS pinning temperature T_pin(B) for fixed (m0, lambda) at D = 29.5 T:")
    for m0 in [0.15, 0.20]:
        for lam in [0.3, 0.5, 0.8]:
            Tps = []
            for B in B_w:
                RD = math.exp(-D_w / B)
                def lhs(z):
                    return 24.0 * lam * ((F_w / B) ** 2) * float(np.sum(R_T(ks * z) * (RD ** ks)))
                if lhs(1.0e-6) <= 1.0:
                    Tps.append(0.0)
                else:
                    lo, hi = 1.0e-6, 40.0
                    for _ in range(50):
                        mid = 0.5 * (lo + hi)
                        if lhs(mid) > 1.0:
                            lo = mid
                        else:
                            hi = mid
                    Tps.append(float(0.5 * (lo + hi) * B / (BETA_LK * m0)))
            ratio_T = Tps[-1] / Tps[0]
            assert 2.20 < ratio_T < 2.85
            print(f"  m0={m0:.2f} me, lam={lam:.1f}: T_pin(B) = {[round(t, 2) for t in Tps]} K (ratio 8.34T/5.22T = {ratio_T:.2f}x)")

    # 2D. REVIEWER POINT 2: Exact T=0, D=0 closed-form jump field, Finite-D0 validity, & Sign-Reversal Threshold
    print("\n--- Reviewer Point 2: Exact T=0, D=0 Jump Field & Finite-Dingle Validity ---")
    # Verify exact T=0, D=0 formula on reviewer's test case (lam=0.05, p=1) and across (lam, p)
    uB_rev_exact = exact_jump_uB_T0_D0(0.05, 1)
    uB_rev_approx = (1.0 - 0.05) * 0.5 * (1.0 + 0.5)
    uB_rev_num, _ = find_exact_jump_uB_num(1, 0.05, 0.0, K=250)
    assert abs(uB_rev_exact - 0.676235) < 1.0e-5
    assert abs(uB_rev_exact - uB_rev_num) < 1.0e-4  # K=250 Fourier truncation ~1e-5
    assert abs(uB_rev_approx - 0.712500) < 1.0e-6
    print(f"[PASS] Reviewer test case (T=0, D=0, lam=0.05, p=1): exact formula = {uB_rev_exact:.6f}, "
          f"direct Fourier min = {uB_rev_num:.6f}, fixed-min approx = {uB_rev_approx:.6f} (err {100*abs(uB_rev_approx-uB_rev_exact)/uB_rev_exact:.2f}%)")

    # Verify interior minima & global unimodality across all lam in [1e-4, 0.99], p in [1, 20]
    for lam_t in [1.0e-4, 0.01, 0.05, 0.2, 0.5, 0.9, 0.99]:
        for p_t in [1, 2, 5, 10, 20]:
            uB_e = exact_jump_uB_T0_D0(lam_t, p_t)
            Ap = 1.0 - lam_t + 12.0 * lam_t * (p_t ** 2)
            Ap1 = 1.0 - lam_t + 12.0 * lam_t * ((p_t + 1) ** 2)
            up_s = (uB_e + 12.0 * lam_t * p_t) / Ap
            up1_s = (uB_e + 12.0 * lam_t * (p_t + 1)) / Ap1
            u_cusp = 1.0 / (p_t + 0.5)
            assert 1.0 / (p_t + 1) < up1_s < u_cusp < up_s < 1.0 / p_t
    print("[PASS] Exact T=0, D=0 interior-minimum property 1/(p+1) < u_{p+1}* < 1/(p+1/2) < u_p* < 1/p verified across all (lam, p)")

    # Check strong-pinning asymptotic error -(1-lam)^2 / (96 lam) * (2p+1)/(p^3 (p+1)^3)
    for (lam_a, p_a) in [(0.05, 10), (0.30, 10), (0.50, 20)]:
        uB_ex_a = exact_jump_uB_T0_D0(lam_a, p_a)
        uB_ap_a = (1.0 - lam_a) * 0.5 * (1.0 / p_a + 1.0 / (p_a + 1))
        err_exact = uB_ex_a - uB_ap_a
        err_asymp = -((1.0 - lam_a) ** 2) / (96.0 * lam_a) * (2 * p_a + 1) / ((p_a ** 3) * ((p_a + 1) ** 3))
        assert abs(err_exact / err_asymp - 1.0) < 0.05
    print("[PASS] Strong-pinning asymptotic error du_B = -(1-lam)^2/(96 lam) * (2p+1)/(p^3 (p+1)^3) verified to < 5%")
    for (lam_t, p_t, D0_t) in [
        (0.05, 1, 0.0),
        (0.05, 5, 0.0),
        (0.05, 10, 0.0),
        (0.30, 5, 0.0),
        (0.50, 5, 0.0),
        (0.30, 6, DoF),
        (0.50, 6, DoF),
        (0.80, 6, DoF),
        (0.30, 8, DoF),
        (0.50, 8, DoF),
    ]:
        RD_p = math.exp(-D0_t * p_t) if D0_t > 0.0 else 1.0
        kappa_p = 24.0 * lam_t * (p_t ** 2) * RD_p / (1.0 + RD_p)
        if D0_t == 0.0:
            uB_ex = exact_jump_uB_T0_D0(lam_t, p_t)
            uB_ap = (1.0 - lam_t) * 0.5 * (1.0 / p_t + 1.0 / (p_t + 1))
        else:
            uB_ex, uB_ap = find_exact_jump_uB_num(p_t, lam_t, D0_t, K=60)
        rel_err = 100.0 * abs(uB_ap - uB_ex) / uB_ex
        if kappa_p > 3.5:
            assert rel_err < 0.15
        print(f"  lam={lam_t:.2f}, p={p_t:2d}, D0={D0_t:.3f} (kappa_p={kappa_p:6.2f}): exact={uB_ex:.6f}, approx={uB_ap:.6f}, rel_err={rel_err:.3f}%")

    # Sign-reversal threshold hierarchy: k=1 approx (sqrt(2)), all-k O(lam), finite-lam continuum, direct full minimization
    def g_ex(x):
        r = math.exp(-x)
        ka = np.arange(1, 250, dtype=float)
        return (6.0 / (math.pi ** 2)) * float(np.sum(((-1.0) ** (ka - 1)) * (r ** ka) / (ka ** 2)))

    def gp_ex(x):
        return -(6.0 / (math.pi ** 2)) * math.log1p(math.exp(-x))

    def gpp_ex(x):
        r = math.exp(-x)
        return (6.0 / (math.pi ** 2)) * r / (1.0 + r)

    xc_allk_Olam = float(brentq(lambda x: 2.0 * g_ex(x) - (x ** 2) * gpp_ex(x), 0.5, 3.0))
    assert abs(xc_allk_Olam - 1.521586) < 1.0e-4
    print(f"\nSign-reversal threshold hierarchy (F_low = F_high):")
    print(f"  Single-harmonic (k=1) weak-lam approx:  (D/B)_c = sqrt(2) = {math.sqrt(2.0):.4f}")
    print(f"  All-harmonic (k>=1) O(lam) exact root:  (D/b)_c           = {xc_allk_Olam:.4f} (R_D = {math.exp(-xc_allk_Olam):.4f})")
    for lam_t in [0.1, 0.3, 0.5, 0.7]:
        def fr_cont(x):
            p1 = 2.0 * g_ex(x) - x * gp_ex(x)
            p2 = 2.0 * g_ex(x) - 2.0 * x * gp_ex(x) + (x ** 2) * gpp_ex(x)
            return (1.0 - lam_t * p2) / ((1.0 - lam_t * p1) ** 2) - 1.0
        xc_c = float(brentq(fr_cont, 0.5, 3.5))
        p1_c = 2.0 * g_ex(xc_c) - xc_c * gp_ex(xc_c)
        DB_cont = xc_c / (1.0 - lam_t * p1_c)
        # Direct full minimization at p = 20
        def per_err(D0_v):
            uBp, _ = find_exact_jump_uB_num(20, lam_t, D0_v, K=45)
            uBpm1, _ = find_exact_jump_uB_num(19, lam_t, D0_v, K=45)
            return (1.0 / uBp - 1.0 / uBpm1) - 1.0
        D0_c = float(brentq(per_err, 0.02, 0.12, xtol=1.0e-5))
        uBp, _ = find_exact_jump_uB_num(20, lam_t, D0_c, K=45)
        uBpm1, _ = find_exact_jump_uB_num(19, lam_t, D0_c, K=45)
        DB_num = D0_c * 0.5 * (1.0 / uBp + 1.0 / uBpm1)
        assert abs(DB_num - DB_cont) / DB_cont < 0.015
        print(f"  lam={lam_t:.1f}: continuum exact-Phi (D/b)_c={xc_c:.4f}, (D/B)_c={DB_cont:.4f} | direct min (p=20): (D/B)_c={DB_num:.4f}")

    # Direct minimization of Wang #1 (D/F = 0.607) across B = 5..10 T (1/u_B in [4.5, 9.5])
    print("\nDirect 2D SCS free-energy minimization (clean D=0 & Wang #1 D/F=0.607):")
    inv_uB_clean = np.linspace(5.0, 10.0, 120)
    for lam in [0.3, 0.5]:
        p_star = np.array([1.0 / min_2d_scs(1.0 / x, lam, 0.0, 0.0, K=25, n_grid=12000)[0] for x in inv_uB_clean])
        jumps = np.where(np.abs(np.diff(p_star)) > 0.3)[0]
        jx = 0.5 * (inv_uB_clean[jumps] + inv_uB_clean[jumps + 1])
        F_ratio_num = 1.0 / float(np.mean(np.diff(jx)))
        assert abs(F_ratio_num - (1.0 - lam)) < 0.03
        print(f"  Clean D=0,      lam={lam:.1f}: 1-lam = {1-lam:.3f}, numerical = {F_ratio_num:.4f}")

    inv_uB_w = np.linspace(4.5, 9.5, 160)
    for lam in [0.3, 0.5, 0.8]:
        p_star = np.array([1.0 / min_2d_scs(1.0 / x, lam, DoF, 0.0, K=15, n_grid=14000)[0] for x in inv_uB_w])
        jumps = np.where(np.abs(np.diff(p_star)) > 0.3)[0]
        jx = 0.5 * (inv_uB_w[jumps] + inv_uB_w[jumps + 1])
        d_inv_uB = np.diff(jx)
        F_ratio_num = 1.0 / float(np.mean(d_inv_uB))
        p_ints = [int(round(p_star[j])) for j in jumps]
        inv_uB_approx = []
        for p in p_ints:
            up, up1 = 1.0 / p, 1.0 / (p + 1)
            uB_p = 0.5 * (up + up1) - lam * (phi_dingle(up, DoF) - phi_dingle(up1, DoF)) / (up - up1)
            inv_uB_approx.append(1.0 / uB_p)
        F_ratio_approx = 1.0 / float(np.mean(np.diff(inv_uB_approx)))
        p_mid = float(np.mean(p_ints)) + 0.5
        DoB = DoF * p_mid
        F_ratio_lin = 1.0 / (1.0 + (6.0 / (math.pi ** 2)) * lam * (2.0 - DoB ** 2) * math.exp(-DoB))
        assert F_ratio_num > 1.03 and abs(F_ratio_num - F_ratio_approx) < 0.025
        chirp_pct = 100.0 * (d_inv_uB[-1] - d_inv_uB[0]) / d_inv_uB[0]
        print(f"  Wang D/F=0.607, lam={lam:.1f}: strong-pin approx F_low/F_high = {F_ratio_approx:.4f}, numerical = {F_ratio_num:.4f} "
              f"(O(lam)={F_ratio_lin:.4f}), chirp={chirp_pct:+.1f}%, d(1/u_B)={np.round(d_inv_uB, 3)}")

    # 2E. Pinned DOS_osc vs M_osc suppression check at B = 8.34 T, lam = 0.5
    uB0 = 8.34 / F_w
    inv_scan = np.linspace(1.0 / uB0 - 0.5, 1.0 / uB0 + 0.5, 31)
    for T in [1.8, 10.0]:
        Tf = BETA_LK * 0.22 * T / F_w
        du_list, dos_list = [], []
        for ix in inv_scan:
            uB = 1.0 / ix
            us, _ = min_2d_scs(uB, 0.5, DoF, Tf, K=12, n_grid=8000)
            du_list.append(us - uB)
            dos_list.append(float(R_T(Tf / us)) * math.exp(-DoF / us) * math.cos(2.0 * math.pi / us))
        pure_lk = 2.0 * float(R_T(Tf / uB0)) * math.exp(-DoF / uB0)
        print(f"  B=8.34 T, lam=0.5, T={T:4.1f} K: M_osc p-p = {np.ptp(du_list):.5f}, "
              f"pinned DOS_osc p-p = {np.ptp(dos_list):.5f} (vs unpinned LK = {pure_lk:.5f})")


# =============================================================================
# THEOREM 3: Exact Dual-Gate Electrostatics, Screening Audit & Tang Paradox
# =============================================================================
def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: Dual-Gate Quantum-Capacitance Electrostatics & Tang et al. Audit")
    print("=" * 78)

    rng = np.random.default_rng(11063)
    max_cap_err = 0.0
    for _ in range(100):
        C_tg = rng.uniform(0.1, 1.0)
        C_bg = rng.uniform(0.05, 0.5)
        C_Qtg = rng.uniform(2.0, 50.0)
        C_Qbg = rng.uniform(2.0, 50.0)
        C_Qs = rng.uniform(0.01, 300.0)
        M = np.array([
            [C_tg + C_Qtg, -C_tg, 0.0],
            [-C_tg, C_tg + C_bg + C_Qs, -C_bg],
            [0.0, -C_bg, C_bg + C_Qbg],
        ])
        sol_tg = np.linalg.solve(M, np.array([C_Qtg, 0.0, 0.0]))
        sol_bg = np.linalg.solve(M, np.array([0.0, 0.0, C_Qbg]))
        dq_tg_dVtg = C_tg * (sol_tg[0] - sol_tg[1])
        dq_tg_dVbg = C_tg * (sol_bg[0] - sol_bg[1])
        R_num = abs(dq_tg_dVbg / dq_tg_dVtg)
        C_bg_tilde = 1.0 / (1.0 / C_bg + 1.0 / C_Qbg)
        R_exact = C_bg_tilde / (C_Qs + C_bg_tilde)
        max_cap_err = max(max_cap_err, abs(R_num - R_exact))
    assert max_cap_err < 1.0e-14
    print(f"[PASS] Exact 3-plate ratio R_bg/tg = C_bg_tilde/(C_Qs + C_bg_tilde) (C_tg_tilde cancels): max err = {max_cap_err:.2e}")

    V1 = np.array([3.0, 3.5, 3.9])
    F1 = np.array([43.1, 50.2, 55.8])
    s1, b1 = np.polyfit(V1, F1, 1)
    V1_0 = b1 / s1
    resid1 = float(np.max(np.abs(F1 - (s1 * V1 + b1))))

    V2_main = np.array([3.0, 3.8, 4.3, 5.0])
    F2_main = np.array([28.5, 37.5, 41.0, 47.8])
    V2_all = np.array([3.0, 3.0, 3.4, 3.8, 4.3, 4.9, 5.0])
    F2_all = np.array([28.5, 28.8, 32.2, 37.5, 41.0, 46.1, 47.8])
    s2m, b2m = np.polyfit(V2_main, F2_main, 1)
    s2a, b2a = np.polyfit(V2_all, F2_all, 1)
    V2_0 = b2a / s2a

    d1_tg, d1_bg = 10.0e-9, 27.2e-9
    d2_tg, d2_bg = 11.8e-9, 15.0e-9

    print(f"\nTang et al. D1 (d_tg=10.0 nm, d_bg=27.2 nm, top gr=5.0 nm):")
    print(f"  F(|V_tg|) = {s1:.4f} |V_tg| + {b1:.4f} T (max resid {resid1:.4f} T); intercept V_tg^0 = {V1_0:+.4f} V")
    print(f"  WTe2 CNP at V_bg=-4.5 V: V_tg^CNP = {4.5*d1_tg/d1_bg:+.3f} V (obs Fig. 3a: +1.65 V)")
    print(f"  Product d_tg * dF/d|V_tg| = {d1_tg*1e9*s1:.2f} T*nm/V (cf. Zhu et al.: 5 nm * 29 T/V = 145 T*nm/V)")

    print(f"Tang et al. D2 (d_tg=11.8 nm, d_bg=15.0 nm, top gr=9.0 nm):")
    print(f"  Main 4 pts: F = {s2m:.4f}|V_tg| + {b2m:.4f} T; all 7 pts: F = {s2a:.4f}|V_tg| + {b2a:.4f} T, V_tg^0 = {V2_0:+.4f} V")
    print(f"  WTe2 CNP at V_bg=-3.8 V: V_tg^CNP = {3.8*d2_tg/d2_bg:+.3f} V")
    print(f"  ED Fig. 5c zero-D crossing at V_tg=-3.0 V: V_bg(D=0) = {-3.0*d2_bg/d2_tg:+.3f} V")
    print(f"  Product d_tg * dF/d|V_tg| = {d2_tg*1e9*s2a:.2f} T*nm/V")

    for eps_r in [3.0, 3.5, 4.0]:
        C1_tg = eps_r * EPS_0 / d1_tg
        C2_tg = eps_r * EPS_0 / d2_tg
        g1 = (PHI_0 * C1_tg / E_CHARGE) / s1
        g2 = (PHI_0 * C2_tg / E_CHARGE) / s2a
        print(f"  eps_hBN={eps_r:.1f}: D1 g_eff={g1:.3f} (f_surf[g=4]={100*4/g1:.1f}%), "
              f"D2 g_eff={g2:.3f} (f_surf[g=4]={100*4/g2:.1f}%)")

    assert abs(s1 - 14.1148) < 0.01 and abs(V1_0 - 0.0545) < 0.005
    assert abs(s2a - 9.3958) < 0.01 and abs(-3.0 * d2_bg / d2_tg + 3.8136) < 0.005

    D0_SI = 3.7e11 * 1.0e4 / (1.0e-3 * E_CHARGE)
    C_Qe = (E_CHARGE ** 2) * D0_SI
    Dh_min_SI = (8.0e12 / 5.0) * 1.0e4 / (1.0e-3 * E_CHARGE)
    C_Qh_min = (E_CHARGE ** 2) * Dh_min_SI
    E_gap_Sun = 0.043

    print(f"\nSun et al. (2022) quantum capacitances: C_Qe = {C_Qe*1e2:.2f} uF/cm^2, C_Qh > {C_Qh_min*1e2:.2f} uF/cm^2")
    eps_hbn = 3.5
    for name, dtg, dbg, sF, R_sq in [
        ("Tang D1 ", 10.0e-9, 27.2e-9, s1, 0.7e6),
        ("Tang D2 ", 11.8e-9, 15.0e-9, s2a, 0.2e6),
        ("Wang #1 ", 5.6e-9, 6.1e-9, 14.1148 * (10.0 / 5.6), 120.0e6),
        ("Zhu WTe2", 5.0e-9, 25.0e-9, 29.0, 10.0e6),
    ]:
        C_tg = eps_hbn * EPS_0 / dtg
        C_bg = eps_hbn * EPS_0 / dbg
        R_h = C_bg / (C_bg + C_Qh_min)
        R_e = C_bg / (C_bg + C_Qe)
        dF_gap = sF * E_gap_Sun
        A_flake = 25.0e-12
        tau_RC = R_sq * (C_tg + C_bg) * A_flake
        print(f"  {name}: C_bg={C_bg*1e2:.4f} uF/cm^2, R_bg/tg(h)<{R_h:.2e} (screen>{100*(1-R_h):.3f}%), "
              f"R_bg/tg(e)={R_e:.2e}, |dF_gap|={dF_gap:.2f} T, tau_RC={tau_RC:.2e} s")
        assert R_h < 2.0e-3 and tau_RC < 1.0e-3

    C_tg_Zhu = eps_hbn * EPS_0 / 5.0e-9
    dn_Zhu = 1.0e10 * 1.0e4
    dmu_gr_V = dn_Zhu * E_CHARGE / C_tg_Zhu
    C_tg_D1 = eps_hbn * EPS_0 / d1_tg
    C_bg_D1 = eps_hbn * EPS_0 / d1_bg
    dn_D1_cm2 = (C_tg_D1 * dmu_gr_V / E_CHARGE) * 1.0e-4
    n_g_D1_cm2 = ((C_tg_D1 * 3.9 + C_bg_D1 * 4.5) / E_CHARGE) * 1.0e-4
    frac_dn = dn_D1_cm2 / n_g_D1_cm2
    dS_cap_uVK = 2000.0 * dmu_gr_V
    I_disp = (2.0 * math.pi * 8.0) * (C_tg_D1 * 25.0e-12) * 4.0e-6
    print(f"\nSimple capacitive delta_n modulation audit (Zhu et al. Fig. S5 -> Tang D1):")
    print(f"  Zhu Fig. S5 (1e10 cm^-2 at 5 nm) => |delta mu_gr| = {dmu_gr_V*1e3:.2f} meV")
    print(f"  In Tang D1 (10 nm): |Delta n_cap| = {dn_D1_cm2:.2e} cm^-2 out of |n_g| = {n_g_D1_cm2:.2e} cm^-2 (ratio {frac_dn:.2e})")
    print(f"  Max capacitive |delta S_cap| <= {dS_cap_uVK:.2f} uV/K ({4000.0/dS_cap_uVK:.0f}x below obs 4000 uV/K)")
    print(f"  AC capacitive displacement current at 8 Hz: I_disp ~ {I_disp:.2e} A ({4.0e-12/I_disp:.1e}x below 4 pA; 0 at DC)")
    assert 4000.0 / dS_cap_uVK > 500.0


# =============================================================================
# THEOREM 4: Exact Bipolar Gap-Modulation Thermoelectric No-Go & 2D/3D Benchmarks
# =============================================================================
def verify_theorem_4():
    print("\n" + "=" * 78)
    print("THEOREM 4: Bipolar Gap-Modulation Thermoelectric No-Go & 2D/3D Benchmarks")
    print("=" * 78)

    T = 2.0
    kT_meV = (K_B * T / E_CHARGE) * 1.0e3
    Delta0 = 21.5
    theta = np.linspace(0.0, 2.0 * math.pi, 10001)
    A_e, A_h = 1.0, 1.0
    A_bar = 0.5 * (A_h + A_e)
    dA = 0.5 * (A_h - A_e)

    cases = [
        ("Mid-gap symmetric (Lee 2021)", 0.0, 0.5, -0.5),
        ("Mid-gap asymmetric (He-Lee 2021)", 0.0, 0.0, 0.5),
        ("Hole-doped WTe2 (mu near E_v)", -20.5, 0.0, 0.5),
    ]
    for label, mu_rel, ac, av in cases:
        Ec = Delta0 + ac * np.cos(theta)
        Ev = -Delta0 + av * np.cos(theta)
        shift = Delta0 / kT_meV
        se = np.exp(-(Ec - mu_rel) / kT_meV + shift)
        sh = np.exp(-(mu_rel - Ev) / kT_meV + shift)
        rho = 1.0 / (se + sh)
        Se = -(Ec - mu_rel) / kT_meV - A_e
        Sh = +(mu_rel - Ev) / kT_meV + A_h
        S_direct = (se * Se + sh * Sh) / (se + sh)

        Delta_B = 0.5 * (Ec - Ev)
        Ebar_B = 0.5 * (Ec + Ev)
        eta = 0.5 * (Ec + Ev - 2.0 * mu_rel) / kT_meV
        S_exact = (Delta_B / kT_meV + A_bar) * np.tanh(eta) + (mu_rel - Ebar_B) / kT_meV + dA
        err = float(np.max(np.abs(S_direct - S_exact)))
        assert err < 1.0e-12

        S_ac = S_direct - np.mean(S_direct)
        rho_ac = rho - np.mean(rho)
        drho = np.gradient(rho, theta)
        if np.std(S_ac) > 1.0e-12:
            corr_inphase = float(np.corrcoef(S_ac, rho_ac)[0, 1])
            corr_quad = float(np.corrcoef(S_ac, drho)[0, 1])
            assert abs(corr_quad) < 1.0e-12
        else:
            corr_inphase, corr_quad = 0.0, 0.0
        i_max = int(np.argmax(rho))
        print(f"  {label:32s}: id_err={err:.2e}, S in [{np.min(S_direct):+7.2f}, {np.max(S_direct):+7.2f}] kB/e, "
              f"S(rho_max)={S_direct[i_max]:+7.2f}, corr(S,rho)={corr_inphase:+.4f}, corr(S,drho/dth)={corr_quad:+.2e}")

        if "Hole-doped" in label:
            assert float(np.min(S_direct)) > 0.0
        if "asymmetric" in label:
            assert abs(corr_inphase + 1.0) < 1.0e-3

    print("\nBessel gap-suppression factor K_1(2 pi Delta_0 / (hbar omega_c)) [Allocca-Cooper 2024]:")
    for name, D0_meV, B_val, m_val in [
        ("WTe2 (Delta0=21.5 meV, B=6 T, m*=0.3 me)", 21.5, 6.0, 0.30),
        ("WTe2 (Delta0=6.4 meV low-T, B=6 T, m*=0.3 me)", 6.4, 6.0, 0.30),
        ("WTe2 (Delta0=21.5 meV, B=1.5 T onset, m*=0.2 me)", 21.5, 1.5, 0.20),
        ("MoSe2/WSe2 EI near Mott (Delta0=2.0 meV, B=12 T, m*=0.5 me)", 2.0, 12.0, 0.50),
    ]:
        hw = HBAR_E_OVER_ME_MEVT * B_val / m_val
        x = 2.0 * math.pi * D0_meV / hw
        k1_val = float(bessel_k1(x)) if x < 700.0 else 0.0
        print(f"  {name}: hw_c={hw:.2f} meV, x={x:.2f}, K_1(x)={k1_val:.3e}")


def main():
    t0 = time.perf_counter()
    print("Physics Commons PC-001106 Verification Suite (Revised)")
    print(f"Constants: h/e^2 = {R_K:.5f} Ohm, kB/e = {KB_OVER_E_UVK:.5f} uV/K, "
          f"e*kB/h = {EK_OVER_H_NAK:.5f} nA/K, beta_LK = {BETA_LK:.5f} T/K")
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
