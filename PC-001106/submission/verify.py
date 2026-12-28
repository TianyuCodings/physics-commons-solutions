#!/usr/bin/env python3
"""
Self-contained numerical verification for Physics Commons problem PC-001106 (PC-1106):
"Experimental identification of neutral Fermi surfaces in charge insulators"

Dependencies: Python 3 standard library, numpy, scipy only.
Zero external file reads; zero network access; deterministic; runs in < 15 s.
Reproduces every quantitative number and verifies every analytical bound and theorem
in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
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
EK_OVER_H_NAK = (E_CHARGE * K_B / H_PLANCK) * 1.0e9  # nA/K (3.33804...)
BETA_LK = 2.0 * (math.pi ** 2) * K_B * M_E / (E_CHARGE * HBAR)  # T/K (14.6936...)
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
# THEOREM 1: Exact 2x2 Ioffe-Larkin Magneto-Thermoelectricity & Universal Ceilings
# =============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: 2x2 Ioffe-Larkin Magneto-Thermoelectricity & Universal Ceilings")
    print("=" * 78)

    # 1A. Verify exact 2x2 tensor Ioffe-Larkin composition (general anisotropic tensors)
    rng = np.random.default_rng(20261106)
    max_tensor_err = 0.0
    for _ in range(100):
        # Construct positive-definite symmetric + antisymmetric conductivity tensors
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

        # Solve J_psi = J_phi = J for internal field e given (E, gradT_psi, gradT_phi)
        E_vec = rng.normal(size=2)
        gT = rng.normal(size=2)
        # sig_psi e - alp_psi gT = sig_phi (E - e) - alp_phi gT
        # => (sig_psi + sig_phi) e = sig_phi E + (alp_psi - alp_phi) gT
        e_int = np.linalg.solve(sig_psi + sig_phi, sig_phi @ E_vec + (alp_psi - alp_phi) @ gT)
        J_phys = sig_psi @ e_int - alp_psi @ gT

        # Compare against exact Ioffe-Larkin tensor formulas:
        rho_phys = rho_psi + rho_phi
        sig_phys = np.linalg.inv(rho_phys)
        S_phys = S_psi + S_phi
        alp_phys = sig_phys @ S_phys
        J_IL = sig_phys @ E_vec - alp_phys @ gT
        max_tensor_err = max(max_tensor_err, float(np.linalg.norm(J_phys - J_IL)))

        # Also check thermal decoupling gradT_psi = r * gradT_phi (|r| <= 1)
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

    # 1C. Verify exact universal variational delta-comb ceiling M_univ(z1) < u/2 = pi^2/z1
    #     across ALL regimes (u << 1, u ~ 1.54, u >> 1) AND check exact term-by-term pairing!
    # First cross-check real-space sum vs Poisson Fourier representation at u = 2.0, 5.0
    for u_x in [2.0, 5.0]:
        for xi_x in [0.1 * u_x, 0.35 * u_x]:
            diff_rf = abs(g_delta_comb_real(xi_x, u_x) - g_delta_comb_fourier(xi_x, u_x))
            assert diff_rf < 1.0e-14, f"Real vs Fourier mismatch at u={u_x}: {diff_rf}"
    for u_test in [0.2, 0.5, 1.0, 1.5434, 2.0, 5.0, 20.0, 100.0]:
        for frac in [0.05, 0.25, 0.5, 0.75, 0.95]:
            xi = frac * 0.5 * u_test
            # Check exact 3-line pairing inequality term-by-term (uses ONLY monotonicity of w(x)!)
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
    print("[PASS] 3-line pairing proof & 0 < g(xi) < u/2 verified across all u in [0.2, 100] (incl. u=1.5434; real=Fourier <1e-14)")

    print("\nUniversal variational delta-comb ceiling M_univ(z1) [units of kB/e]:")
    for z1 in [0.10, 0.20, 0.50, 1.00, 1.50, 2.00, 3.00, 5.00, 10.0, 20.0]:
        M, xis, u = M_univ(z1)
        assert 0.0 < M < 0.5 * u, f"Strict inequality failed at z1={z1}"
        # Cross-check against Fourier series of delta-comb (w_p = 1) at z1 >= 1.0
        if z1 >= 1.0:
            p_arr = np.arange(1, 200, dtype=float)
            M_fft = max_S_fft(z1, np.ones_like(p_arr), N=8192)
            assert abs(M - M_fft) < 1.0e-6, f"FFT vs folded mismatch at z1={z1}: {M} vs {M_fft}"
        asymp = 0.5 * u - 0.5 * math.log(2.0 * math.e * u) if u > 2.0 else float("nan")
        if u >= 50.0:
            assert abs(M - asymp) < 2.0 / u, f"Asymptotic mismatch at u={u}: {M} vs {asymp}"
        print(f"  z1={z1:5.2f} (u={u:6.2f}, u/2={0.5*u:5.2f}): M_univ={M:7.4f} (asymp={asymp:7.3f}), S_max={M*KB_OVER_E_UVK:7.1f} uV/K")

    # Direct numerical test of 200 random non-negative periodic sigma(E) against M_univ(z1)
    for z1 in [0.5, 1.5, 3.0]:
        M_bound, _, u = M_univ(z1)
        xi_grid = np.linspace(-0.5 * u, 0.5 * u, 800, endpoint=False)
        dxi = u / len(xi_grid)
        # Precompute W(xi) and g(xi) on grid
        ns = np.arange(-80, 81, dtype=float)
        X = xi_grid[:, None] + ns[None, :] * u
        W_mat = fermi_weight(X)
        W_vec = np.sum(W_mat, axis=1)
        G_vec = np.sum(X * W_mat, axis=1) / W_vec
        for _ in range(80):
            # Random positive periodic profile: sum of random Gaussians + floor
            sig = np.full_like(xi_grid, rng.uniform(0.0, 0.2))
            for _k in range(rng.integers(1, 6)):
                c = rng.uniform(-0.5 * u, 0.5 * u)
                w_g = rng.uniform(0.02 * u, 0.4 * u)
                dist = ((xi_grid - c + 0.5 * u) % u) - 0.5 * u
                sig += rng.uniform(0.1, 5.0) * np.exp(-0.5 * (dist / w_g) ** 2)
            S_val = abs(float(np.sum(G_vec * W_vec * sig * dxi) / np.sum(W_vec * sig * dxi)))
            assert S_val <= M_bound + 1.0e-9, f"Random periodic sigma exceeded M_univ: {S_val} > {M_bound}"
    print("[PASS] 240 random non-negative periodic sigma_psi(E) profiles strictly obey |S| <= M_univ(z1)")

    # 1D. Global Lorentzian ceiling sup_{z1>0, phi} |S_psi,xx|/(kB/e) across ALL (T, B, m*, alpha)
    z_grid = np.geomspace(0.02, 20.0, 300)
    p_arr = np.arange(1, 301, dtype=float)
    print("\nGlobal Lorentzian Landau-comb ceiling sup_{T,B,m*,alpha,phi} |S_psi,xx|:")
    lorentz_ceilings = {}
    for RD in [0.20, 0.30, 0.50, 0.70, 0.90]:
        w = RD ** p_arr
        vals = [max_S_fft(z, w, N=2048) for z in z_grid]
        idx = int(np.argmax(vals))
        # Refine z1 locally around z_grid[idx]
        z_lo = z_grid[max(0, idx - 2)]
        z_hi = z_grid[min(len(z_grid) - 1, idx + 2)]
        res = minimize_scalar(lambda z: -max_S_fft(z, w, N=4096), bounds=(z_lo, z_hi),
                              method="bounded", options={"xatol": 1.0e-5})
        S_max = float(-res.fun)
        z_opt = float(res.x)
        lorentz_ceilings[RD] = (S_max, z_opt)
        print(f"  R_D={RD:.2f} (Gamma/hw={-math.log(RD)/(2*math.pi):.4f}): max |S| = {S_max:.4f} kB/e = {S_max*KB_OVER_E_UVK:6.1f} uV/K (at z1={z_opt:.4f})")

    assert abs(lorentz_ceilings[0.30][0] - 0.6027) < 0.002
    assert abs(lorentz_ceilings[0.50][0] - 1.0702) < 0.002
    assert abs(lorentz_ceilings[0.70][0] - 1.6917) < 0.002
    assert abs(lorentz_ceilings[0.90][0] - 2.8801) < 0.002

    # 1E. Verify Cauchy-Schwarz Hall/Nernst operator norm <= 1 and Obraztsov/CHR bound
    for sxx in [0.05, 0.5, 2.0, 10.0]:
        for sxy in [-20.0, -3.0, 0.0, 3.0, 20.0]:
            rho = np.linalg.inv(np.array([[sxx, sxy], [-sxy, sxx]]))
            op_norm = float(np.linalg.norm(sxx * rho, ord=2))
            exact_norm = sxx / math.hypot(sxx, sxy)
            assert abs(op_norm - exact_norm) < 1.0e-14 and op_norm <= 1.0 + 1.0e-15
    S_chr_tang = (math.log(2.0) / (55.8 / 8.0)) * KB_OVER_E_UVK  # B=8 T, F=55.8 T
    print(f"\n[PASS] Hall/Nernst mixing norm ||sigma_xx rho_psi||_op <= 1 exact; Obraztsov/CHR at Tang (8 T, 55.8 T): <= {S_chr_tang:.2f} uV/K ({S_chr_tang/KB_OVER_E_UVK:.4f} kB/e)")

    # 1F. Quantitative falsification of Ioffe-Larkin neutral FS for Tang et al. (2024) & Wang et al. (2021)
    print("\nTang et al. (2024) delta-comb inversion (B = 6 T, T = 2 K; F = 55.8 T):")
    T_tang = 2.0
    B_tang = 6.0
    F_tang = 55.8
    for label, S_uVK in [("Fig. 2e (4000 uV/K, dT=1.0 mK)", 4000.0),
                         ("Fig. 2e (5000 uV/K, dT=0.8 mK)", 5000.0),
                         ("Fig. 3e (10000 uV/K, dT=1.0 mK)", 10000.0)]:
        M_tgt = S_uVK / KB_OVER_E_UVK
        # Invert M_univ(2 pi^2 / u) = M_tgt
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
        # Harmonics of delta-comb waveform
        N_h = 4096
        phi_g = np.linspace(0.0, 2.0 * math.pi, N_h, endpoint=False)
        xi_g = ((phi_g / (2.0 * math.pi) * u_req + 0.5 * u_req) % u_req) - 0.5 * u_req
        S_wave = np.array([g_delta_comb(xi, u_req, nmax=40) for xi in xi_g])
        amp = np.abs(np.fft.rfft(S_wave)) * (2.0 / N_h)
        A2_A1 = float(amp[2] / amp[1])
        A3_A1 = float(amp[3] / amp[1])
        M_45 = M_univ(z1_req * (4.5 / T_tang))[0]
        M_50 = M_univ(z1_req * (5.0 / T_tang))[0]
        ratio_lor50 = M_tgt / lorentz_ceilings[0.50][0]
        print(f"  {label}: |S|={M_tgt:6.2f} kB/e ({ratio_lor50:5.1f}x Lorentz R_D=0.5); "
              f"delta-comb => hw>={hw_meV:5.2f} meV, m*/alpha<={m_over_alpha:.4f} me, E_F>={EF_meV:5.1f} meV, "
              f"A2/A1={A2_A1:.3f}, A3/A1={A3_A1:.3f}, M(5K)/M(2K)={M_50/M_tgt:.3f} (4.5K: {M_45/M_tgt:.3f})")

    # Short-circuit thermoelectric conductance L12 = I_S / dT
    L12_D1_1mK = 4.0e-12 / 1.0e-3 * 1.0e9  # nA/K (I_S ~ 4 pA, dT ~ 1 mK)
    L12_D1_08mK = 4.0e-12 / 0.8e-3 * 1.0e9
    G_D1 = 1.0 / 700.0e3  # S
    L12_IL_lor50 = G_D1 * (lorentz_ceilings[0.50][0] * KB_OVER_E_UVK * 1.0e-6) * 1.0e9  # nA/K
    print(f"\nShort-circuit L_12 = |I_S|/dT: quantum e*kB/h = {EK_OVER_H_NAK:.4f} nA/K")
    print(f"  Tang D1 obs (I_S=4 pA, dT=0.8-1.0 mK): {L12_D1_1mK:.2f}-{L12_D1_08mK:.2f} nA/K = "
          f"{L12_D1_1mK/EK_OVER_H_NAK:.2f}-{L12_D1_08mK/EK_OVER_H_NAK:.2f} e*kB/h (G_xx = {G_D1*R_K:.4f} e^2/h)")
    print(f"  Ioffe-Larkin ceiling (R_D=0.5): {L12_IL_lor50:.4f} nA/K ({L12_D1_1mK/L12_IL_lor50:.1f}-{L12_D1_08mK/L12_IL_lor50:.1f}x below obs)")

    # 1G. AM-GM uncompensated 2D spinon resistivity ceiling & compensated B^2-MR check
    print("\nAM-GM uncompensated 2D spinon resistivity ceiling rho_psi,xx <= h/(2 nu_eff e^2):")
    for name, F_obs, B_val, dR_obs_kOhm in [
        ("Tang et al. D1 (Fig. 2c, 6 T)", 55.8, 6.0, 100.0),
        ("Tang et al. D1 (Fig. 2c, 8 T)", 55.8, 8.0, 100.0),
        ("Wang et al. #1 (Fig. 2a, 8 T)", 48.6, 8.0, 60000.0),
    ]:
        nu_g1 = F_obs / B_val
        nu_g2 = 2.0 * F_obs / B_val
        rho_max_g1_kOhm = (R_K / (2.0 * nu_g1)) * 1.0e-3
        rho_max_g2_kOhm = (R_K / (2.0 * nu_g2)) * 1.0e-3
        print(f"  {name}: nu(g=1)={nu_g1:.2f} => rho_max={rho_max_g1_kOhm:.3f} kOhm "
              f"(obs/max = {dR_obs_kOhm/rho_max_g1_kOhm:.1f}x); "
              f"nu(g=2)={nu_g2:.2f} => rho_max={rho_max_g2_kOhm:.3f} kOhm "
              f"(obs/max = {dR_obs_kOhm/rho_max_g2_kOhm:.1f}x)")

    # Compensated two-band spinon MR requirement at Wang #1 (8 T) & Tang D1 (6 T):
    # rho_psi^comp = (h/e^2) * (1 + (w*tau)^2) / (2 * nu_pocket * w * tau)
    wt_wang_req = 2.0 * (48.6 / 8.0) * (60.0e6 / R_K)
    wt_tang_req = 2.0 * (55.8 / 6.0) * (100.0e3 / R_K)
    print(f"  Compensated 2-band MR loophole check: reaching dR_obs requires w*tau_tr >= {wt_wang_req:.0f} (Wang #1, "
          f"predicting +B^2 rise >= 60 MOhm vs flat 120 MOhm) and >= {wt_tang_req:.1f} (Tang D1, "
          f"predicting +B^2 rise >= 100 kOhm vs observed NEGATIVE MR -240 kOhm).")


# =============================================================================
# THEOREM 2: Exact 2D SCS Pinning, Finite-Dingle Chirp Law, & Wang 2021 Audit
# =============================================================================
def min_2d_scs(u_B, lam, D_over_F, T_factor, K=25, n_grid=25000):
    """Direct numerical minimization of the exact 2D SCS free energy f(b)."""
    u_hi = min(0.85, max(0.4, 2.5 * u_B / max(0.08, 1.0 - lam)))
    u = np.linspace(0.04, u_hi, n_grid)
    ks = np.arange(1, K + 1, dtype=float)
    fosc = np.zeros_like(u)
    for k in ks:
        RDk = np.exp(-k * D_over_F / u) if D_over_F > 0.0 else 1.0
        RTk = R_T(k * T_factor / u) if T_factor > 0.0 else 1.0
        fosc += (((-1.0) ** k) / (k * k)) * RTk * RDk * np.cos(2.0 * math.pi * k / u)
    F_tot = 0.5 * ((u - u_B) ** 2) + (6.0 / (math.pi ** 2)) * lam * (u ** 2) * fosc
    idx = int(np.argmin(F_tot))
    return float(u[idx]), float(F_tot[idx])


def verify_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: 2D SCS Pinning, Finite-Dingle Chirp Law & Wang et al. (2021) Audit")
    print("=" * 78)

    # 2A. Wang et al. (Nature 2021, Fig. 2d) m*(B)/B constancy audit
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
    print(f"  Effective cyclotron energy hbar*omega_c^eff = {mean_hw:.3f} +/- {std_hw:.3f} meV (B-independent!)")
    print(f"  B-independent thermal decay scale T_0 = B/(beta_LK m*) = {T0_scale:.3f} K")
    print(f"  Linear fit: m*/m_e = {int_m:+.4f} + {slope_m:.5f} * B (R^2 = {r2_m:.5f})")

    # 2B. Exact 2D SCS pinning threshold lambda_min(B, T) for Wang #1 (F = 48.6 T, D = 29.5 T)
    F_w = 48.6
    D_w = 29.5
    ks = np.arange(1, 30, dtype=float)
    print("\nExact 2D SCS pinning threshold lambda > lambda_min(B, T) [Wang #1: F=48.6 T, D=29.5 T]:")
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
    assert abs(lam_10K[0] - 0.7255) < 0.002  # B=5.22 T, T=10 K
    assert abs(lam_10K[-1] - 0.2620) < 0.002  # B=8.34 T, T=10 K

    # Fig. S1b normalization artifact: R_D(8.34 T) = exp(-29.5/8.34) = 0.0291 vs plotted ~10
    RD_834 = math.exp(-D_w / 8.34)
    print(f"  Fig. S1b normalization check: true R_D(8.34 T) = {RD_834:.5f} vs plotted ~10 => ~{10.0/RD_834:.0f}x prefactor absorbed")

    # 2C. T_pin(B) field scaling for fixed (m0, lambda) across B = 5.22..8.34 T
    print("\n2D SCS pinning temperature T_pin(B) for fixed (m0, lambda) at D = 29.5 T:")
    for m0 in [0.15, 0.20]:
        for lam in [0.3, 0.5, 0.8]:
            Tps = []
            for B in B_w:
                RD = math.exp(-D_w / B)
                # Solve 24 * lam * (F/B)^2 * sum R_T(k z1) RD^k = 1 for z1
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

    # 2D. Direct numerical minimization of 2D SCS free energy:
    #     (i) verify clean-limit F_low/F_high = 1 - lambda
    #     (ii) verify exact nonlinear finite-Dingle jump-field formula:
    #          u_B^(p) = 0.5*(u_p + u_{p+1}) - lam * (Phi(u_p) - Phi(u_{p+1})) / (u_p - u_{p+1})
    #          with Phi(u) = -(6/pi^2) u^2 Li_2(-exp(-D0/u)), and O(lam) sign reversal at D/B = sqrt(2)!
    def phi_dingle(u, D0):
        k_arr = np.arange(1, 200, dtype=float)
        x = math.exp(-D0 / u) if D0 > 0.0 else 1.0
        li2 = float(np.sum((((-1.0) ** k_arr) * (x ** k_arr)) / (k_arr ** 2)))
        return -(6.0 / (math.pi ** 2)) * (u ** 2) * li2

    print("\nDirect 2D SCS free-energy minimization & exact finite-Dingle jump-field law:")
    inv_uB_clean = np.linspace(5.0, 10.0, 120)
    for lam in [0.3, 0.5]:
        p_star = np.array([1.0 / min_2d_scs(1.0 / x, lam, 0.0, 0.0, K=25, n_grid=12000)[0] for x in inv_uB_clean])
        jumps = np.where(np.abs(np.diff(p_star)) > 0.3)[0]
        jx = 0.5 * (inv_uB_clean[jumps] + inv_uB_clean[jumps + 1])
        F_ratio_num = 1.0 / float(np.mean(np.diff(jx)))
        assert abs(F_ratio_num - (1.0 - lam)) < 0.03
        print(f"  Clean D=0,      lam={lam:.1f}: exact F_low/F_high = 1-lam = {1-lam:.3f}, numerical = {F_ratio_num:.4f}")

    # Wang #1 D/F = 29.5 / 48.6 = 0.6070: compare exact nonlinear jump formula vs direct minimization
    DoF = D_w / F_w
    inv_uB_w = np.linspace(4.5, 9.5, 160)
    for lam in [0.3, 0.5, 0.8]:
        p_star = np.array([1.0 / min_2d_scs(1.0 / x, lam, DoF, 0.0, K=15, n_grid=14000)[0] for x in inv_uB_w])
        jumps = np.where(np.abs(np.diff(p_star)) > 0.3)[0]
        jx = 0.5 * (inv_uB_w[jumps] + inv_uB_w[jumps + 1])
        d_inv_uB = np.diff(jx)
        F_ratio_num = 1.0 / float(np.mean(d_inv_uB))
        # Exact closed-form jump fields u_B^(p) for the observed integer filling transitions p -> p+1
        p_ints = [int(round(p_star[j])) for j in jumps]
        inv_uB_exact = []
        for p in p_ints:
            up, up1 = 1.0 / p, 1.0 / (p + 1)
            uB_p = 0.5 * (up + up1) - lam * (phi_dingle(up, DoF) - phi_dingle(up1, DoF)) / (up - up1)
            inv_uB_exact.append(1.0 / uB_p)
        d_inv_uB_exact = np.diff(inv_uB_exact)
        F_ratio_exact = 1.0 / float(np.mean(d_inv_uB_exact))
        # Also evaluate perturbative O(lam) formula at midpoint for reference
        p_mid = float(np.mean(p_ints)) + 0.5
        DoB = DoF * p_mid
        F_ratio_lin = 1.0 / (1.0 + (6.0 / (math.pi ** 2)) * lam * (2.0 - DoB ** 2) * math.exp(-DoB))
        assert F_ratio_num > 1.03, "Expected positive frequency upshift for D/B > sqrt(2)"
        assert abs(F_ratio_num - F_ratio_exact) < 0.025, f"Exact finite-Dingle law mismatch: {F_ratio_num} vs {F_ratio_exact}"
        chirp_pct = 100.0 * (d_inv_uB[-1] - d_inv_uB[0]) / d_inv_uB[0]
        print(f"  Wang D/F=0.607, lam={lam:.1f}: exact-jump F_low/F_high = {F_ratio_exact:.4f}, numerical = {F_ratio_num:.4f} "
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

    # 3A. Verify exact 3-plate capacitance cross-coupling ratio R_bg/tg = C_bg_tilde / (C_Qs + C_bg_tilde)
    #     and exact cancellation of C_tg_tilde using direct 3x3 linear algebra
    rng = np.random.default_rng(11063)
    max_cap_err = 0.0
    for _ in range(100):
        C_tg = rng.uniform(0.1, 1.0)
        C_bg = rng.uniform(0.05, 0.5)
        C_Qtg = rng.uniform(2.0, 50.0)
        C_Qbg = rng.uniform(2.0, 50.0)
        C_Qs = rng.uniform(0.01, 300.0)
        # Unknowns: (phi_tg, phi_s, phi_bg) at fixed grounded sample bar_mu_s = 0,
        # top gate at V_tg (bar_mu_tg = -e V_tg), bottom gate at V_bg (bar_mu_bg = -e V_bg):
        # Charge balance on each plate:
        #   q_tg = C_tg (phi_tg - phi_s) = C_Qtg (V_tg - phi_tg)
        #   q_bg = C_bg (phi_bg - phi_s) = C_Qbg (V_bg - phi_bg)
        #   q_s  = C_tg (phi_s - phi_tg) + C_bg (phi_s - phi_bg) = -C_Qs phi_s
        M = np.array([
            [C_tg + C_Qtg, -C_tg, 0.0],
            [-C_tg, C_tg + C_bg + C_Qs, -C_bg],
            [0.0, -C_bg, C_bg + C_Qbg],
        ])
        sol_tg = np.linalg.solve(M, np.array([C_Qtg, 0.0, 0.0]))  # d/dV_tg
        sol_bg = np.linalg.solve(M, np.array([0.0, 0.0, C_Qbg]))  # d/dV_bg
        dq_tg_dVtg = C_tg * (sol_tg[0] - sol_tg[1])
        dq_tg_dVbg = C_tg * (sol_bg[0] - sol_bg[1])
        R_num = abs(dq_tg_dVbg / dq_tg_dVtg)
        C_bg_tilde = 1.0 / (1.0 / C_bg + 1.0 / C_Qbg)
        R_exact = C_bg_tilde / (C_Qs + C_bg_tilde)
        max_cap_err = max(max_cap_err, abs(R_num - R_exact))
    assert max_cap_err < 1.0e-14
    print(f"[PASS] Exact 3-plate ratio R_bg/tg = C_bg_tilde/(C_Qs + C_bg_tilde) (C_tg_tilde cancels): max err = {max_cap_err:.2e}")

    # 3B. Tang et al. (2024) D1 & D2 frequency regressions, Luttinger g_eff, CNPs, and zero-D crossing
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
    print(f"  WTe2 CNP at V_bg=-4.5 V: V_tg^CNP = +4.5*(10.0/27.2) = {4.5*d1_tg/d1_bg:+.3f} V (obs Fig. 3a: +1.65 V)")
    print(f"  Product d_tg * dF/d|V_tg| = {d1_tg*1e9*s1:.2f} T*nm/V (cf. Zhu et al.: 5 nm * 29 T/V = 145 T*nm/V)")

    print(f"Tang et al. D2 (d_tg=11.8 nm, d_bg=15.0 nm, top gr=9.0 nm):")
    print(f"  Main 4 pts: F = {s2m:.4f}|V_tg| + {b2m:.4f} T; all 7 pts: F = {s2a:.4f}|V_tg| + {b2a:.4f} T, V_tg^0 = {V2_0:+.4f} V")
    print(f"  WTe2 CNP at V_bg=-3.8 V: V_tg^CNP = +3.8*(11.8/15.0) = {3.8*d2_tg/d2_bg:+.3f} V")
    print(f"  ED Fig. 5c zero-D crossing at V_tg=-3.0 V: V_bg(D=0) = -3.0*(15.0/11.8) = {-3.0*d2_bg/d2_tg:+.3f} V (swept -6 to +4 V!)")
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

    # 3C. Thermodynamic screening ratios using Sun et al. (Nat. Phys. 2022) measured mu(n_g)
    D0_SI = 3.7e11 * 1.0e4 / (1.0e-3 * E_CHARGE)      # m^-2 J^-1
    C_Qe = (E_CHARGE ** 2) * D0_SI                    # F/m^2
    Dh_min_SI = (8.0e12 / 5.0) * 1.0e4 / (1.0e-3 * E_CHARGE)
    C_Qh_min = (E_CHARGE ** 2) * Dh_min_SI            # F/m^2
    E_gap_Sun = 0.043                                 # V (43 meV)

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
        A_flake = 25.0e-12  # 5 um x 5 um
        tau_RC = R_sq * (C_tg + C_bg) * A_flake
        print(f"  {name}: C_bg={C_bg*1e2:.4f} uF/cm^2, R_bg/tg(h)<{R_h:.2e} (screen>{100*(1-R_h):.3f}%), "
              f"R_bg/tg(e)={R_e:.2e}, |dF_gap|={dF_gap:.2f} T, tau_RC={tau_RC:.2e} s")
        assert R_h < 2.0e-3 and tau_RC < 1.0e-3

    # 3D. Dual-edged exclusion of simple capacitive delta_n modulation for Tang et al. V_S
    C_tg_Zhu = eps_hbn * EPS_0 / 5.0e-9
    dn_Zhu = 1.0e10 * 1.0e4  # 1.0e10 cm^-2 -> m^-2 (Zhu et al. Fig. S5 upper range)
    dmu_gr_V = dn_Zhu * E_CHARGE / C_tg_Zhu  # V (~2.58 mV)
    C_tg_D1 = eps_hbn * EPS_0 / d1_tg
    C_bg_D1 = eps_hbn * EPS_0 / d1_bg
    dn_D1_cm2 = (C_tg_D1 * dmu_gr_V / E_CHARGE) * 1.0e-4  # cm^-2
    n_g_D1_cm2 = ((C_tg_D1 * 3.9 + C_bg_D1 * 4.5) / E_CHARGE) * 1.0e-4
    frac_dn = dn_D1_cm2 / n_g_D1_cm2
    # Conservative upper bound on smooth |dS_0 / dV_tg| <= 2000 uV/K per V on hole plateau
    dS_cap_uVK = 2000.0 * dmu_gr_V
    # AC displacement current at 2*omega = 2*pi*(8 Hz) with dphi_gr ~ 4 uV
    I_disp = (2.0 * math.pi * 8.0) * (C_tg_D1 * 25.0e-12) * 4.0e-6
    print(f"\nSimple capacitive delta_n modulation audit (Zhu et al. Fig. S5 -> Tang D1):")
    print(f"  Zhu Fig. S5 (1e10 cm^-2 at 5 nm) => |delta mu_gr| = {dmu_gr_V*1e3:.2f} meV")
    print(f"  In Tang D1 (10 nm): |Delta n_cap| = {dn_D1_cm2:.2e} cm^-2 out of |n_g| = {n_g_D1_cm2:.2e} cm^-2 (ratio {frac_dn:.2e})")
    print(f"  Max capacitive |delta S_cap| <= {dS_cap_uVK:.2f} uV/K ({4000.0/dS_cap_uVK:.0f}x below obs 4000 uV/K; cannot reverse sign around 0)")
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
    Delta0 = 21.5  # meV (half of Sun et al. 43 meV gap)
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
        # Shift exponents by common constant Delta0/kT to prevent underflow at deep gap
        shift = Delta0 / kT_meV
        se = np.exp(-(Ec - mu_rel) / kT_meV + shift)
        sh = np.exp(-(mu_rel - Ev) / kT_meV + shift)
        rho = 1.0 / (se + sh)
        Se = -(Ec - mu_rel) / kT_meV - A_e
        Sh = +(mu_rel - Ev) / kT_meV + A_h
        S_direct = (se * Se + sh * Sh) / (se + sh)

        # Exact analytical bipolar formula (with PLUS sign on (mu - E_bar)/kT!)
        Delta_B = 0.5 * (Ec - Ev)
        Ebar_B = 0.5 * (Ec + Ev)
        eta = 0.5 * (Ec + Ev - 2.0 * mu_rel) / kT_meV
        S_exact = (Delta_B / kT_meV + A_bar) * np.tanh(eta) + (mu_rel - Ebar_B) / kT_meV + dA
        err = float(np.max(np.abs(S_direct - S_exact)))
        assert err < 1.0e-12, f"Bipolar identity error {err} in {label}"

        S_ac = S_direct - np.mean(S_direct)
        rho_ac = rho - np.mean(rho)
        drho = np.gradient(rho, theta)
        if np.std(S_ac) > 1.0e-12:
            corr_inphase = float(np.corrcoef(S_ac, rho_ac)[0, 1])
            corr_quad = float(np.corrcoef(S_ac, drho)[0, 1])
            assert abs(corr_quad) < 1.0e-12, f"Non-zero quadrature correlation: {corr_quad}"
        else:
            corr_inphase, corr_quad = 0.0, 0.0
        i_max, i_min = int(np.argmax(rho)), int(np.argmin(rho))
        print(f"  {label:32s}: id_err={err:.2e}, S in [{np.min(S_direct):+7.2f}, {np.max(S_direct):+7.2f}] kB/e, "
              f"S(rho_max)={S_direct[i_max]:+7.2f}, corr(S,rho)={corr_inphase:+.4f}, corr(S,drho/dth)={corr_quad:+.2e}")

        if "Hole-doped" in label:
            assert float(np.min(S_direct)) > 0.0, "Hole-doped must remain strictly positive!"
        if "asymmetric" in label:
            assert abs(corr_inphase + 1.0) < 1.0e-3  # 180 deg in-phase lock, zero quadrature!

    # Allocca & Cooper (2023) / Knolle & Cooper (2015) Bessel K_1(2 pi Delta_0 / hw_c) suppression
    # Check WTe2 (Delta_0 = 21.5 meV, B = 6 T, m* = 0.3 me) vs dipolar EI (Delta_0 = 3-5 meV, B = 12 T, m* = 0.5 me)
    print("\nBessel gap-suppression factor K_1(2 pi Delta_0 / (hbar omega_c)) [Allocca-Cooper 2023]:")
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
    print("Physics Commons PC-001106 Verification Suite")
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
