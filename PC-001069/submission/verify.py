#!/usr/bin/env python3
"""
Independent numerical verification for Physics Commons PC-001069 (PC-1069, Rev. 2):
"Relational evolution beyond a single internal clock in canonical quantum gravity."

Verifies every theorem, counterexample, analytical constant, asymptotic scaling
law, spectral zero, Berkimbayev (arXiv:2608.19261) parameter mapping, reflection
phase shift vs. MBW (arXiv:2309.07825), free scalar Klein-Gordon 3+1D Bogoliubov
asymptotics, algebraic/regulator/covariance checks, and unitary/algebraic overlap
identities stated in SOLUTION.md, README.md, and CHANGES.md.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import digamma, eval_hermite, factorial, jv, k0, loggamma, sici


def ho_psi(n: int, T: float) -> float:
    """Normalized eigenfunction of H_C = -d^2/dT^2 + T^2 (hbar = 1, E_n = 2n + 1)."""
    log_norm = 0.25 * math.log(math.pi) + 0.5 * n * math.log(2.0) + 0.5 * math.lgamma(n + 1)
    return float(eval_hermite(n, T)) * math.exp(-0.5 * T * T - log_norm)


def K_inu_integral(nu: float, z: float) -> float:
    """Macdonald function K_{i*nu}(z) via exponentially convergent trapezoidal quadrature."""
    tmax = math.acosh(max(1.0, 42.0 / z) + 1.0)
    M = max(400, int(16 * nu * tmax) + 100)
    t = np.linspace(0.0, tmax, M + 1)
    dt = tmax / M
    y = np.exp(-z * np.cosh(t)) * np.cos(nu * t)
    return float(dt * (0.5 * y[0] + np.sum(y[1:-1]) + 0.5 * y[-1]))


def K_inu_series(nu_arr: np.ndarray, z: float, terms: int = 12) -> np.ndarray:
    """Small-z power series for K_{i*nu}(z) = -pi * Im(I_{i*nu}(z)) / sinh(pi*nu)."""
    z2 = 0.5 * z
    term = np.exp(1j * nu_arr * np.log(z2) - loggamma(1.0 + 1j * nu_arr))
    I_pos = term.copy()
    for m in range(1, terms):
        term = term * (z2 * z2) / (m * (m + 1j * nu_arr))
        I_pos += term
    return -np.pi * np.imag(I_pos) / np.sinh(np.pi * nu_arr)


def verify_theorem_1() -> None:
    print("=" * 78)
    print("THEOREM 1: Spectral Turning-Point Dichotomy & Dirac Audit (2608.19261 / 2309.07825)")
    print("=" * 78)

    # 1a-i. Case A finite-spectrum counterexample on H_phys
    print("\n[1a-i] Case A finite-spectrum counterexample (H_C = -d^2/dT^2 + T^2, H_S = diag(1, 3)):")
    for n in [0, 1, 2, 5]:
        norm2, _ = quad(lambda t: ho_psi(n, t) ** 2, -12.0, 12.0)
        assert abs(norm2 - 1.0) < 1e-13
    s_grid = np.linspace(0.0, math.pi, 400, endpoint=False)
    ds = math.pi / 400.0
    for T0 in [0.0, 0.5, 1.0, 2.0]:
        psis = [ho_psi(0, T0), ho_psi(1, T0)]
        M = np.zeros((2, 2), dtype=complex)
        for n in range(2):
            for m in range(2):
                M[n, m] = (1.0 / math.pi) * np.sum(np.exp(-1j * s_grid * 2 * (n - m))) * ds * psis[n] * psis[m]
        exact_diag = np.diag([
            math.exp(-T0 * T0) / math.sqrt(math.pi),
            2.0 * T0 * T0 * math.exp(-T0 * T0) / math.sqrt(math.pi),
        ])
        err = float(np.linalg.norm(M - exact_diag))
        assert err < 1e-14
        evals = np.linalg.eigvalsh(M.real)
        if T0 == 0.0:
            assert abs(evals[0]) < 1e-15 and evals[1] > 0.5
            print(
                f"  T0={T0:.1f}: G|_{{H_phys}} = diag({psis[0]**2:.10f}, {psis[1]**2:.2e}), "
                f"twirl_err={err:.2e} -> SINGULAR (1D kernel = span|E_1>|1>)"
            )
        else:
            inv_norm = 1.0 / float(evals.min())
            print(
                f"  T0={T0:.1f}: G|_{{H_phys}} = diag({psis[0]**2:.10f}, {psis[1]**2:.10f}), "
                f"||Delta_C||_{{H_phys}}={inv_norm:.6f} (BOUNDEDLY INVERTIBLE!)"
            )
            assert inv_norm < 1e3

    print("\n[1a-ii] Prufer-Gronwall decay |psi_n(T0)|^2 -> 0 on H_kin and infinite I_phys:")
    for n in [0, 2, 10, 50, 100]:
        val0 = ho_psi(n, 0.0) ** 2
        val1 = ho_psi(n, 1.0) ** 2
        wkb0 = 2.0 / (math.pi * math.sqrt(2 * n + 1))
        print(
            f"  n={n:3d} (E={2*n+1:3d}): |psi_n(0)|^2={val0:.8e} (WKB={wkb0:.8e}), "
            f"|psi_n(1)|^2={val1:.8e}"
        )
    assert abs(ho_psi(100, 0.0) ** 2 - 2.0 / (math.pi * math.sqrt(201))) < 1e-6
    assert ho_psi(100, 1.0) ** 2 < 1e-4

    # 1a-iii. Validate K_{i*nu}(z) evaluator (series vs integral at z=0.05; asymptotic at z=1e-4)
    print("\n[1a-iii] Macdonald eigenfunction K_{i*nu}(z) cross-checks:")
    for nu in [0.625, 2.5, 5.0]:
        val_s = float(K_inu_series(np.array([nu]), 0.05)[0])
        val_i = K_inu_integral(nu, 0.05)
        rel = abs(val_s - val_i) / abs(val_i)
        print(f"  z=0.05, nu={nu:5.3f}: series={val_s:.12e}, integral={val_i:.12e}, rel_err={rel:.2e}")
        assert rel < 1e-12

    for nu in [0.625, 2.0, 5.0]:
        z = 1e-4
        val = K_inu_integral(nu, z)
        argG = float(np.imag(loggamma(1.0 + 1j * nu)))
        asymp = -math.sqrt(math.pi / (nu * math.sinh(math.pi * nu))) * math.sin(nu * math.log(z / 2.0) - argG)
        rel = abs(val - asymp) / abs(val)
        print(f"  z=1e-4, nu={nu:5.3f}: K_inu={val:.12e}, asymp={asymp:.12e}, rel_err={rel:.2e}")
        assert rel < 1e-8

    # 1a-iv. Case B closed FLRW (gamma=4, hbar=1): nodal zeros, universal failure on [0,10], escape on [2,10]
    gamma = 4.0
    hbar = 1.0
    alpha0 = 0.0
    z0 = (2.0 / (gamma * hbar)) * math.exp(gamma * alpha0 / 2.0)  # z0 = 0.5

    def M_flrw(alpha_val: float, E: float) -> float:
        z_a = (2.0 / (gamma * hbar)) * math.exp(gamma * alpha_val / 2.0)
        nu = 2.0 * math.sqrt(E) / (gamma * hbar)
        return (4.0 * math.sinh(math.pi * nu) / (math.pi * gamma * hbar)) * (K_inu_integral(nu, z_a) ** 2)

    print(f"\n[1a-iv] Case B closed FLRW (gamma=4, hbar=1): nodal zeros, bounded [0,10] universal failure & [2,10] escape:")
    nus = np.linspace(0.5, 11.0, 1000)
    vals = np.array([K_inu_integral(float(v), z0) for v in nus])
    zeros = []
    for i in range(len(nus) - 1):
        if vals[i] * vals[i + 1] < 0:
            zr = float(brentq(lambda v: K_inu_integral(v, z0), float(nus[i]), float(nus[i + 1]), xtol=1e-13))
            zeros.append(zr)
    assert len(zeros) >= 8
    for idx, zr in enumerate(zeros[:8], 1):
        p_z = 0.5 * gamma * hbar * zr
        E_z = p_z * p_z
        S_val, _ = quad(lambda a: math.sqrt(max(0.0, E_z - math.exp(gamma * a))), alpha0, (2.0 / gamma) * math.log(p_z))
        resid = abs(K_inu_integral(zr, z0))
        print(
            f"  Zero #{idx} (alpha0=0): nu={zr:.10f}, p_phi={p_z:.10f}, E={E_z:.8f}, "
            f"S(E,0)/(pi*hbar)={S_val/math.pi:.6f} (WKB: {idx - 0.25:.2f}), |K|={resid:.2e}"
        )
        assert resid < 1e-12
        assert abs(S_val / math.pi - (idx - 0.25)) < 0.02

    # Reviewer Point 1 explicit verification: bounded Sigma_phys = [0, 10] FAILS at EVERY alpha0 in R via condition (iii)
    print("  Condition (iii) universal failure on BOUNDED Sigma_phys = [0, 10] (M_alpha0(E) ~ (8*K_0(z0)^2/(gamma^2 hbar^2))*sqrt(E) -> 0):")
    for a_chk in [-1.0, 0.0, 0.5, 1.0]:
        z_a = (2.0 / (gamma * hbar)) * math.exp(gamma * a_chk / 2.0)
        coeff_0 = (8.0 / (gamma * gamma * hbar * hbar)) * (float(k0(z_a)) ** 2)
        m_1e4 = M_flrw(a_chk, 1e-4)
        m_1e8 = M_flrw(a_chk, 1e-8)
        m_1e12 = M_flrw(a_chk, 1e-12)
        ratio_1e8 = m_1e8 / (coeff_0 * 1e-4)
        ratio_1e12 = m_1e12 / (coeff_0 * 1e-6)
        print(
            f"    alpha0={a_chk:+.1f} (z0={z_a:.6f}): coeff={coeff_0:.8e}, "
            f"M(1e-4)={m_1e4:.6e}, M(1e-8)={m_1e8:.6e} (ratio={ratio_1e8:.8f}), "
            f"M(1e-12)={m_1e12:.6e} (ratio={ratio_1e12:.8f}) -> 0"
        )
        assert abs(ratio_1e12 - 1.0) < 1e-6
        assert m_1e12 < m_1e8 < m_1e4

    # Compact band away from 0: Sigma_phys = [2, 10] subset (0, inf)
    # Find exact critical reading alpha_crit where E_1(alpha_crit) = 10 (nu_10 = sqrt(10)/2)
    nu_10 = 2.0 * math.sqrt(10.0) / (gamma * hbar)
    # Search for largest alpha where K_{i*nu_10}(z(alpha)) = 0 (first zero from the right, i.e. largest z < nu_10)
    a_scan = np.linspace(-1.0, 0.5, 500)
    k_scan = np.array([K_inu_integral(nu_10, 0.5 * math.exp(2.0 * float(a))) for a in a_scan])
    crossings = [i for i in range(len(a_scan) - 1) if k_scan[i] * k_scan[i + 1] < 0]
    assert len(crossings) >= 1
    i_last = crossings[-1]
    alpha_crit = float(
        brentq(lambda a: K_inu_integral(nu_10, 0.5 * math.exp(2.0 * a)), float(a_scan[i_last]), float(a_scan[i_last + 1]), xtol=1e-13)
    )
    assert abs(K_inu_integral(nu_10, 0.5 * math.exp(2.0 * alpha_crit))) < 1e-12

    E_band = np.linspace(2.0, 10.0, 201)
    M_band_0 = np.array([M_flrw(0.0, float(E)) for E in E_band])
    M_band_05 = np.array([M_flrw(0.5, float(E)) for E in E_band])
    res_max_0 = minimize_scalar(lambda E: -M_flrw(0.0, float(E)), bounds=(2.0, 10.0), method="bounded", options={"xatol": 1e-12})
    res_min_0 = minimize_scalar(lambda E: M_flrw(0.0, float(E)), bounds=(2.0, 10.0), method="bounded", options={"xatol": 1e-12})
    res_min_05 = minimize_scalar(lambda E: M_flrw(0.5, float(E)), bounds=(2.0, 10.0), method="bounded", options={"xatol": 1e-12})
    min_M_band = min(float(M_band_0.min()), float(res_min_0.fun))
    max_M_band = max(float(M_band_0.max()), float(-res_max_0.fun))
    min_M_05 = min(float(M_band_05.min()), float(res_min_05.fun))
    # Also find E_1(-1.0) to show [2, 10] hits a nodal zero for alpha0 = -1.0 < alpha_crit
    z_m1 = 0.5 * math.exp(-2.0)
    nu_m1_scan = np.linspace(0.5, 2.0, 400)
    k_m1_scan = np.array([K_inu_integral(float(v), z_m1) for v in nu_m1_scan])
    idx_m1 = [i for i in range(len(nu_m1_scan) - 1) if k_m1_scan[i] * k_m1_scan[i + 1] < 0][0]
    nu1_m1 = float(brentq(lambda v: K_inu_integral(v, z_m1), float(nu_m1_scan[idx_m1]), float(nu_m1_scan[idx_m1 + 1]), xtol=1e-13))
    E1_m1 = (0.5 * gamma * hbar * nu1_m1) ** 2
    assert 2.0 < E1_m1 < 10.0
    print(
        f"  Compact band Sigma_phys=[2,10] subset (0,inf): E_1(alpha_crit)=10 at alpha_crit={alpha_crit:.8f};"
    )
    print(
        f"    alpha0=0.0 > alpha_crit (allowed region): min M_0={min_M_band:.10f}, max M_0={max_M_band:.10f}, "
        f"||Delta_C(0)||={1.0/min_M_band:.6f} (BOUNDEDLY INVERTIBLE!)"
    )
    print(
        f"    alpha0=0.5 > alpha_crit: min M_0.5={min_M_05:.10f}, ||Delta_C(0.5)||={1.0/min_M_05:.6f} (BOUNDEDLY INVERTIBLE!)"
    )
    print(
        f"    alpha0=-1.0 < alpha_crit: hits nodal zero E_1(-1.0)={E1_m1:.8f} in [2,10] (FAILS by condition (ii)!)"
    )
    assert min_M_band > 0.4 and min_M_05 > 1e-3

    # Prufer-Gronwall large-E decay envelope M_0(E) <= 2*sqrt(E)/(E - 1):
    for E_chk in [2.0, 10.0, 30.0, 100.0]:
        m_val = M_flrw(0.0, E_chk)
        m_bnd = 2.0 * math.sqrt(E_chk) / (E_chk - 1.0)
        assert m_val <= m_bnd + 1e-12
    print(f"  Case B Prufer-Gronwall envelope verified: M_0(100)={M_flrw(0.0, 100.0):.8f} <= 2*sqrt(100)/99={20.0/99.0:.8f} -> 0")

    # Sturm-Liouville monotonicity dE_1/d(alpha0) > 0 & 1/eps blow-up of <Psi|Delta_C|Psi>:
    z0_shift = (2.0 / (gamma * hbar)) * math.exp(gamma * 0.1 / 2.0)
    nu1_shift = float(brentq(lambda v: K_inu_integral(v, z0_shift), zeros[0], zeros[1], xtol=1e-12))
    assert nu1_shift > zeros[0]
    nu1 = zeros[0]
    blow = []
    for eps_cut in [1e-2, 1e-3, 1e-4]:
        i_l, _ = quad(lambda v: 1.0 / (K_inu_integral(v, z0) ** 2), nu1 - 0.1, nu1 - eps_cut, limit=200)
        i_r, _ = quad(lambda v: 1.0 / (K_inu_integral(v, z0) ** 2), nu1 + eps_cut, nu1 + 0.1, limit=200)
        blow.append((eps_cut, i_l + i_r))
    r_blow = (blow[2][0] * blow[2][1]) / (blow[1][0] * blow[1][1])
    print(
        f"  Sturm-Liouville dE_1/dalpha_0 > 0 verified (nu1@0.1={nu1_shift:.6f} > {nu1:.6f}); "
        f"Delta_C(0) 1/eps blow-up ratio eps*I(1e-4)/eps*I(1e-3) = {r_blow:.6f} (-> 1)"
    )
    assert abs(r_blow - 1.0) < 1e-2

    # 1b-i. Exact mapping to D. Berkimbayev, arXiv:2608.19261 (Aug 2026), Eqs. (24)-(28)
    print("\n[1b-i] Exact parameter mapping to D. Berkimbayev, arXiv:2608.19261 (Aug 2026), Eqs. (24), (26), (28):")
    print("  Mapping at gamma=4, hbar=1: omega=|p_phi|, nu=omega/2, alpha_MBW = alpha_B + (1/2)*ln(6) (36*e^{4*alpha_B} = e^{4*alpha_MBW})")
    shift_alpha = 0.5 * math.log(6.0)
    for omega, alpha_B in [(1.25, -5.0), (5.0, -3.0), (24.0, -1.0), (50.0, -10.0)]:
        nu = 0.5 * omega
        alpha_MBW = alpha_B + shift_alpha
        # Identity Re psi(i*nu) == Re psi(1 + i*nu)
        psi_i = float(np.real(digamma(1j * nu)))
        psi_1i = float(np.real(digamma(1.0 + 1j * nu)))
        assert abs(psi_i - psi_1i) < 1e-14
        # Berkimbayev Eq. (24): Q_0(omega; alpha_B) = Re psi(i*omega/2) - ln(3/2) - 2*alpha_B
        Q0_berk = psi_i - math.log(1.5) - 2.0 * alpha_B
        # Our branch separation at gamma=4, hbar=1: phi_out - phi_in = -2*alpha_MBW + ln(4) + Re psi(1 + i*omega/2)
        dphi_sep = -2.0 * alpha_MBW + math.log(4.0) + psi_1i
        err_eq24 = abs(Q0_berk - dphi_sep)
        # Asymptotic MBW intercept from Berkimbayev Eq. (24): Q_0 + 2*alpha_B - 2*alpha_{t,B}
        alpha_t_B = 0.5 * math.log(omega / 6.0)
        dphi_from_berk = Q0_berk + 2.0 * alpha_B - 2.0 * alpha_t_B
        dphi_ours = math.log(2.0) + psi_1i - math.log(nu)
        err_intercept = abs(dphi_from_berk - dphi_ours)
        # Berkimbayev Eq. (25) classical duration & Eq. (26)/(28) large-omega correction
        d_cl_berk = math.acosh(omega / (6.0 * math.exp(2.0 * alpha_B)))
        d_cl_ours = math.acosh(omega * math.exp(-2.0 * alpha_MBW))
        assert abs(d_cl_berk - d_cl_ours) < 1e-14
        eq26_approx = math.log(omega / (3.0 * math.exp(2.0 * alpha_B))) + 1.0 / (3.0 * omega * omega)
        eq28_approx = (1.0 / 3.0 + 9.0 * math.exp(4.0 * alpha_B)) / (omega * omega)
        print(
            f"  omega={omega:5.2f}, alpha_B={alpha_B:+5.1f}: Q0(Eq.24)={Q0_berk:.10f}, "
            f"|Eq.24 - (phi_out-phi_in)|={err_eq24:.2e}, |intercept diff|={err_intercept:.2e}, "
            f"Q0-d_cl={Q0_berk-d_cl_berk:.8e} (Eq.28={eq28_approx:.8e})"
        )
        assert err_eq24 < 1e-14 and err_intercept < 1e-14
        if omega >= 24.0:
            assert abs(Q0_berk - eq26_approx) < 2e-6

    # 1b-ii. All-nu strict positivity proof: integral representation Re psi(1 + i*nu) - ln(nu) > 0
    print("\n[1b-ii] All-nu strict positivity identity Re psi(1+i*nu) - ln(nu) = (1/nu) int_0^inf h(t) sin(nu*t) dt > 0:")
    def h_func(t: float) -> float:
        if t < 1e-4:
            return 1.0 / 12.0 - t * t / 240.0 + (t ** 4) / 6048.0
        return 1.0 / (t * t) - 1.0 / (4.0 * math.sinh(0.5 * t) ** 2)

    ts = np.linspace(1e-3, 20.0, 20000)
    hs = 1.0 / (ts ** 2) - 1.0 / (4.0 * np.sinh(0.5 * ts) ** 2)
    assert float(hs.min()) > 0.0 and float(np.diff(hs).max()) < 0.0
    print(f"  Strict positivity & monotonicity on (0,20]: min h(t)={hs.min():.6e} > 0, max dh={np.diff(hs).max():.6e} < 0")

    for nu in [0.1, 0.625, 1.0, 2.5, 5.0]:
        exact = float(np.real(digamma(1.0 + 1j * nu)) - math.log(nu))
        val_main, _ = quad(h_func, 0.0, 40.0, weight="sin", wvar=nu, limit=400)
        _, Ci = sici(40.0 * nu)
        tail = math.sin(40.0 * nu) / 40.0 - nu * float(Ci)
        reconstructed = (val_main + tail) / nu
        diff = abs(exact - reconstructed)
        print(f"  nu={nu:5.3f}: exact={exact:.12f}, integral={reconstructed:.12f}, diff={diff:.2e}")
        assert exact > 0.0 and diff < 1e-13

    # 1b-iii. Exact Dirac reflection shift vs MBW (2309.07825) and direct Dirac wavepacket propagation
    print("\n[1b-iii] Closed-FLRW asymptotic shift (gamma=4, hbar=1): Classical vs Exact Dirac (2608.19261) vs MBW (2309.07825):")
    dphi_cl = (4.0 / gamma) * math.log(2.0)
    dphi_mbw = dphi_cl - 4.0 / gamma
    for p in [1.25, 2.0, 5.0, 10.0, 50.0]:
        nu = 2.0 * p / (gamma * hbar)
        delta_dirac = (4.0 / gamma) * (float(np.real(digamma(1.0 + 1j * nu))) - math.log(nu))
        dphi_dirac = dphi_cl + delta_dirac
        asymp = gamma * hbar ** 2 / (12.0 * p ** 2) + (gamma ** 3) * (hbar ** 4) / (480.0 * p ** 4)
        print(
            f"  p_phi={p:5.2f} (nu={nu:6.3f}): cl={dphi_cl:.8f}, Dirac={dphi_dirac:.8f} "
            f"(delta=+{delta_dirac:.8f}, asymp={asymp:.8f}), MBW={dphi_mbw:.8f}, "
            f"Dirac-MBW={dphi_dirac - dphi_mbw:.8f}"
        )
        assert delta_dirac > 0.0
    nu50 = 2.0 * 50.0 / (gamma * hbar)
    d50 = (4.0 / gamma) * (float(np.real(digamma(1.0 + 1j * nu50))) - math.log(nu50))
    a50 = gamma * hbar ** 2 / (12.0 * 50.0 ** 2) + (gamma ** 3) * (hbar ** 4) / (480.0 * 50.0 ** 4)
    assert abs(d50 - a50) < 1e-10

    print("\n[1b-iv] Direct exact Dirac wavepacket propagation at alpha = -40 (separated incoming/outgoing branches):")
    for p0, sig in [(1.25, 0.12), (2.5, 0.15), (5.0, 0.20)]:
        p_grid = np.linspace(max(0.05, p0 - 7.0 * sig), p0 + 7.0 * sig, 1201)
        dp = float(p_grid[1] - p_grid[0])
        c_p = np.exp(-0.5 * ((p_grid - p0) / sig) ** 2)
        c_p /= math.sqrt(float(np.sum(c_p ** 2)) * dp)
        nu_grid = 2.0 * p_grid / (gamma * hbar)
        alpha_eval = -40.0
        z_eval = (2.0 / (gamma * hbar)) * math.exp(gamma * alpha_eval / 2.0)
        lg = loggamma(1.0 + 1j * nu_grid)
        z2 = 0.5 * z_eval
        term = np.exp(1j * (nu_grid * math.log(z2) - np.imag(lg)))
        I_scaled = term.copy()
        for m in range(1, 6):
            term = term * (z2 * z2) / (m * (m + 1j * nu_grid))
            I_scaled += term
        psi_p = -np.imag(I_scaled)
        phi_grid = np.linspace(-100.0, 100.0, 8001)
        Psi = (np.exp(1j * np.outer(phi_grid, p_grid)) @ (c_p * psi_p)) * dp / math.sqrt(2.0 * math.pi)
        prob = np.abs(Psi) ** 2
        m_in = phi_grid < 0.0
        m_out = phi_grid > 0.0
        phi_in_mean = float(np.sum(phi_grid[m_in] * prob[m_in]) / np.sum(prob[m_in]))
        phi_out_mean = float(np.sum(phi_grid[m_out] * prob[m_out]) / np.sum(prob[m_out]))
        cl_sep_avg = float(np.sum((c_p ** 2) * (-2.0 * alpha_eval + (4.0 / gamma) * np.log(2.0 * p_grid))) * dp)
        dirac_pred = float(
            np.sum((c_p ** 2) * (4.0 / gamma) * (np.real(digamma(1.0 + 1j * nu_grid)) - np.log(nu_grid))) * dp
        )
        obs_delay = (phi_out_mean - phi_in_mean) - cl_sep_avg
        diff = abs(obs_delay - dirac_pred)
        print(
            f"  p0={p0:4.2f}, sig={sig:4.2f}: <phi>_in={phi_in_mean:.5f}, <phi>_out={phi_out_mean:.5f}, "
            f"obs_delay=+{obs_delay:.10f}, exact_pred=+{dirac_pred:.10f}, diff={diff:.2e}"
        )
        assert diff < 1e-8


def I3_k_closed(v: float) -> float:
    if v < 1e-12:
        return 0.0
    return (math.pi / (12.0 * v)) * ((3.0 - v * v) * math.log((1.0 + v) / (1.0 - v)) - 6.0 * v)


def verify_theorem_2() -> None:
    print("\n" + "=" * 78)
    print("THEOREM 2: Universal 3+1D Scalar Klein-Gordon Inhomogeneous Clock-Switching Obstruction")
    print("=" * 78)

    # 2a. Exact Bessel Bogoliubov symplectic identity sum_k (|alpha_{kl}|^2 - |beta_{kl}|^2) = 1
    print("\n[2a] Exact scalar Bessel Bogoliubov identity sum_k (|alpha_{kl}|^2 - |beta_{kl}|^2) = 1:")
    for eps, l_vec, m in [
        (0.4, (3, 2, 1), 0.0),
        (0.7, (5, -2, 4), 0.0),
        (0.9, (1, 0, 3), 0.0),
        (0.7, (5, -2, 4), 1.5),
    ]:
        l1, l2, l3 = l_vec
        om_l = math.sqrt(l1 * l1 + l2 * l2 + l3 * l3 + m * m)
        rmax = int(eps * om_l + 60)
        ra = np.arange(-rmax, rmax + 1)
        k1a = l1 - ra
        om_ka = np.sqrt(k1a * k1a + l2 * l2 + l3 * l3 + m * m)
        ma = om_ka > 0
        pref_a = (om_ka[ma] * om_l + k1a[ma] * l1 + l2 * l2 + l3 * l3 + m * m) / (
            2.0 * om_l * np.sqrt(om_ka[ma] * om_l)
        )
        sum_a2 = float(np.sum((pref_a * jv(ra[ma], eps * om_l)) ** 2))
        rb = np.arange(-rmax, rmax + 1)
        k1b = rb - l1
        om_kb = np.sqrt(k1b * k1b + l2 * l2 + l3 * l3 + m * m)
        mb = om_kb > 0
        pref_b = (om_kb[mb] * om_l + k1b[mb] * l1 - l2 * l2 - l3 * l3 - m * m) / (
            2.0 * om_l * np.sqrt(om_kb[mb] * om_l)
        )
        sum_b2 = float(np.sum((pref_b * jv(rb[mb], eps * om_l)) ** 2))
        err = abs((sum_a2 - sum_b2) - 1.0)
        print(f"  eps={eps:.1f}, l={str(l_vec):10s}, m={m:.1f}: |alpha|^2-|beta|^2-1 = {err:.2e} (|beta|^2={sum_b2:.8f})")
        assert err < 1e-14

    # 2b. Exact closed-form angular integrals I_3^{(l)}(v) = (2*pi/45)*v^4 and I_3^{(k)}(v)
    print("\n[2b] Exact closed-form angular integrals I_3^{(l)}(v) and I_3^{(k)}(v):")
    for v in [0.1, 0.5, 0.8, 0.95]:
        I_l_num, _ = quad(
            lambda u: (math.sqrt(1.0 - 2.0 * v * u + v * v) - 1.0 + v * u) ** 2
            / (4.0 * math.sqrt(1.0 - 2.0 * v * u + v * v)),
            -1.0,
            1.0,
        )
        I_l_num *= 2.0 * math.pi / 3.0
        I_l_exact = (2.0 * math.pi / 45.0) * (v ** 4)
        I_k_num, _ = quad(
            lambda u: (math.sqrt(1.0 - 2.0 * v * u + v * v) - 1.0 + v * u) ** 2
            / (4.0 * (1.0 - 2.0 * v * u + v * v) ** 2),
            -1.0,
            1.0,
        )
        I_k_num *= 2.0 * math.pi / 3.0
        I_k_exact = I3_k_closed(v)
        print(
            f"  v={v:.2f}: I3_l={I_l_exact:.12f} (diff={abs(I_l_num - I_l_exact):.2e}), "
            f"I3_k={I_k_exact:.12f} (diff={abs(I_k_num - I_k_exact):.2e})"
        )
        assert abs(I_l_num - I_l_exact) < 1e-13
        assert abs(I_k_num - I_k_exact) < 1e-13

    # 2c. Fixed-ray convergence for f(x) = eps*cos(x1) AND general 3D non-separable f(x,y,z)
    print("\n[2c] Fixed-ray convergence sum_k |beta_{kl}|^2 -> (1/(2pi)^3) int |G(lhat, grad f)|^2 d^3x:")
    def exact_line_beta2(eps: float, l_vec: tuple[int, int, int], m: float = 0.0) -> float:
        l1, l2, l3 = l_vec
        om_l = math.sqrt(l1 * l1 + l2 * l2 + l3 * l3 + m * m)
        rmax = int(eps * om_l + 55)
        r = np.arange(-rmax, rmax + 1)
        k1 = r - l1
        om_k = np.sqrt(k1 * k1 + l2 * l2 + l3 * l3 + m * m)
        mask = om_k > 0
        k1, om_k, r = k1[mask], om_k[mask], r[mask]
        pref = (om_k * om_l + k1 * l1 - l2 * l2 - l3 * l3 - m * m) / (2.0 * om_l * np.sqrt(om_k * om_l))
        return float(np.sum((pref * jv(r, eps * om_l)) ** 2))

    for eps, name, ldir in [(0.4, "pi/2", (0, 1, 0)), (0.8, "pi/2", (0, 1, 0)), (0.8, "pi/4", (1, 1, 0))]:
        th = math.acos(ldir[0] / math.sqrt(sum(c * c for c in ldir)))
        def G2_1d(x: float) -> float:
            mu = -eps * math.sin(x)
            s = math.sqrt(1.0 - 2.0 * mu * math.cos(th) + mu * mu)
            return ((s + mu * math.cos(th) - 1.0) / (2.0 * math.sqrt(s))) ** 2
        pred, _ = quad(G2_1d, 0.0, 2.0 * math.pi)
        pred /= 2.0 * math.pi
        s50 = exact_line_beta2(eps, (50 * ldir[0], 50 * ldir[1], 50 * ldir[2]))
        s200 = exact_line_beta2(eps, (200 * ldir[0], 200 * ldir[1], 200 * ldir[2]))
        s500 = exact_line_beta2(eps, (500 * ldir[0], 500 * ldir[1], 500 * ldir[2]))
        print(
            f"  1D ripple eps={eps:.1f}, theta={name:4s}: L=50:{s50:.8f}, L=200:{s200:.8f}, "
            f"L=500:{s500:.8f}, exact_int={pred:.8f} (rel_err@500={abs(s500-pred)/pred:.2e})"
        )
        assert abs(s500 - pred) / pred < 1e-4

    # General 3D non-separable smooth spacelike slice via 3D FFT
    Nfft = 64
    grid = np.linspace(0.0, 2.0 * math.pi, Nfft, endpoint=False)
    X, Y, Z = np.meshgrid(grid, grid, grid, indexing="ij")
    f3 = 0.25 * np.cos(X) + 0.20 * np.sin(Y) * np.cos(Z) + 0.15 * np.cos(X - Y + Z)
    fx = -0.25 * np.sin(X) - 0.15 * np.sin(X - Y + Z)
    fy = 0.20 * np.cos(Y) * np.cos(Z) + 0.15 * np.sin(X - Y + Z)
    fz = -0.20 * np.sin(Y) * np.sin(Z) - 0.15 * np.sin(X - Y + Z)
    grad_norm = np.sqrt(fx * fx + fy * fy + fz * fz)
    max_grad = float(np.max(grad_norm))
    C3_gen = (2.0 * math.pi / 45.0) * float(np.mean(grad_norm ** 4))
    assert max_grad < 1.0
    print(f"  General 3D slice: max|grad f|={max_grad:.6f} < 1, exact C3[f]=(2pi/45)<|grad f|^4>={C3_gen:.10f}")

    q1 = np.fft.fftfreq(Nfft, d=1.0 / Nfft)
    Q1, Q2, Q3 = np.meshgrid(q1, q1, q1, indexing="ij")
    ldir3 = np.array([1.0, 2.0, -1.0])
    lhat3 = ldir3 / np.linalg.norm(ldir3)
    p_dot_l = fx * lhat3[0] + fy * lhat3[1] + fz * lhat3[2]
    s3 = np.sqrt(1.0 - 2.0 * p_dot_l + grad_norm ** 2)
    ray_pred3 = float(np.mean(((s3 - 1.0 + p_dot_l) / (2.0 * np.sqrt(s3))) ** 2))
    for L in [3, 6, 10, 14]:
        vals_m = []
        for m in [0.0, 1.5]:
            l1, l2, l3 = int(L * ldir3[0]), int(L * ldir3[1]), int(L * ldir3[2])
            om_l = math.sqrt(l1 * l1 + l2 * l2 + l3 * l3 + m * m)
            phi_hat = np.fft.fftn(np.exp(1j * om_l * f3)) / (Nfft ** 3)
            k1, k2, k3 = Q1 - l1, Q2 - l2, Q3 - l3
            om_k = np.sqrt(k1 * k1 + k2 * k2 + k3 * k3 + m * m)
            mask = om_k > 0
            pref = np.zeros_like(om_k)
            pref[mask] = (om_k[mask] * om_l + k1[mask] * l1 + k2[mask] * l2 + k3[mask] * l3 - m * m) / (
                2.0 * om_l * np.sqrt(om_k[mask] * om_l)
            )
            vals_m.append(float(np.sum(np.abs(pref * phi_hat) ** 2)))
        print(
            f"    ray L*(1,2,-1), L={L:2d}: m=0:{vals_m[0]:.8f}, m=1.5:{vals_m[1]:.8f}, "
            f"exact_limit={ray_pred3:.8f}"
        )
    assert abs(vals_m[0] - ray_pred3) / ray_pred3 < 0.015
    assert abs(vals_m[1] - ray_pred3) / ray_pred3 < 0.015

    # 2d. Full 3D lattice sums (both l-cutoff and k-cutoff)
    print("\n[2d] Full 3D scalar lattice sums (1/Lambda^3) Tr(P_Lambda beta^dag beta) and Tr(P_Lambda beta beta^dag):")
    for eps in [0.5, 0.8]:
        pred_l = (math.pi / 60.0) * (eps ** 4)
        pred_k, _ = quad(lambda x: I3_k_closed(abs(eps * math.sin(x))), 0.0, 2.0 * math.pi)
        pred_k /= 2.0 * math.pi
        for Lam in [15, 25]:
            sum_l = 0.0
            sum_k = 0.0
            for l2 in range(0, Lam + 1):
                for l3 in range(l2, Lam + 1):
                    lperp2 = l2 * l2 + l3 * l3
                    if lperp2 > Lam * Lam:
                        continue
                    if l2 == 0 and l3 == 0:
                        mult = 1
                    elif l2 == 0 or l2 == l3:
                        mult = 4
                    else:
                        mult = 8
                    k1_max = int(math.floor(math.sqrt(Lam * Lam - lperp2)))
                    l1_max_k = int(math.ceil((k1_max + eps * Lam) / (1.0 - eps))) + 15
                    for l1 in range(0, l1_max_k + 1):
                        r2 = l1 * l1 + lperp2
                        if r2 == 0:
                            continue
                        m_l1 = 1 if l1 == 0 else 2
                        w = mult * m_l1
                        om_l = math.sqrt(r2)
                        if r2 <= Lam * Lam:
                            rmax = int(eps * om_l + 35)
                            r = np.arange(-rmax, rmax + 1)
                            k1 = r - l1
                            om_k = np.sqrt(k1 * k1 + lperp2)
                            mask = om_k > 0
                            k1m, om_km, rm = k1[mask], om_k[mask], r[mask]
                            pref = (om_km * om_l + k1m * l1 - lperp2) / (2.0 * om_l * np.sqrt(om_km * om_l))
                            b2 = (pref * jv(rm, eps * om_l)) ** 2
                            sum_l += w * float(np.sum(b2))
                            kmask = (k1m * k1m + lperp2) <= Lam * Lam
                            sum_k += w * float(np.sum(b2[kmask]))
                        else:
                            k1 = np.arange(-k1_max, k1_max + 1)
                            om_k = np.sqrt(k1 * k1 + lperp2)
                            mask = om_k > 0
                            k1m, om_km = k1[mask], om_k[mask]
                            rm = k1m + l1
                            pref = (om_km * om_l + k1m * l1 - lperp2) / (2.0 * om_l * np.sqrt(om_km * om_l))
                            b2 = (pref * jv(rm, eps * om_l)) ** 2
                            sum_k += w * float(np.sum(b2))
            rl = sum_l / (Lam ** 3)
            rk = sum_k / (Lam ** 3)
            el = abs(rl - pred_l) / pred_l
            ek = abs(rk - pred_k) / pred_k
            print(
                f"  eps={eps:.1f}, Lam={Lam:2d}: l-cut={rl:.8f} (pred={pred_l:.8f}, err={el:.4f}), "
                f"k-cut={rk:.8f} (pred={pred_k:.8f}, err={ek:.4f})"
            )
            if Lam == 25:
                assert el < 0.025 and ek < 0.025

    # 2e. Dimensional dichotomy: 1+1D finite Hilbert-Schmidt norm
    print("\n[2e] Sharp dimensional dichotomy: 1+1D (n=1) finite scalar Hilbert-Schmidt norm at eps=0.5:")
    def beta_sum_1d(eps: float, l: int, m: float) -> float:
        om_l = math.sqrt(l * l + m * m)
        rmax = int(eps * om_l + 60)
        r = np.arange(-rmax, rmax + 1)
        k = r - l
        om_k = np.sqrt(k * k + m * m)
        mask = om_k > 0
        k, om_k, r = k[mask], om_k[mask], r[mask]
        pref = (om_k * om_l + k * l - m * m) / (2.0 * om_l * np.sqrt(om_k * om_l))
        return float(np.sum((pref * jv(r, eps * om_l)) ** 2))

    hs_1d_m0 = sum(beta_sum_1d(0.5, l, 0.0) for l in range(-100, 101) if l != 0)
    hs_1d_m1 = sum(beta_sum_1d(0.5, l, 1.0) for l in range(-100, 101))
    s100_m0 = beta_sum_1d(0.5, 100, 0.0)
    s100_m1 = beta_sum_1d(0.5, 100, 1.0)
    print(f"  m=0: HS_1D(|l|<=100)={hs_1d_m0:.10e} (l=100 term={s100_m0:.3e}, exponential decay)")
    print(f"  m=1: HS_1D(|l|<=100)={hs_1d_m1:.10e} (l=100 term={s100_m1:.3e}, l^4*s={1e8*s100_m1:.4e})")
    assert s100_m0 < 1e-40 and hs_1d_m0 < 1e-2 and hs_1d_m1 < 2e-2

    # 2f. Quantum-Fluctuation No-Go Corollary (single free scalar Klein-Gordon field)
    print("\n[2f] Quantum-Fluctuation No-Go Corollary (free scalar Klein-Gordon field, truncated Gaussian E[eps]=0):")
    for sig in [0.1, 0.2, 0.3]:
        Z_norm, _ = quad(lambda e: math.exp(-0.5 * (e / sig) ** 2), -1.0, 1.0)
        E_eps4, _ = quad(lambda e: (e ** 4) * math.exp(-0.5 * (e / sig) ** 2), -1.0, 1.0)
        E_eps4 /= Z_norm
        scalar_l_coeff = (math.pi / 60.0) * E_eps4
        def C3k_1d(e: float) -> float:
            val, _ = quad(lambda x: I3_k_closed(abs(e * math.sin(x))), 0.0, 2.0 * math.pi)
            return val / (2.0 * math.pi)
        E_C3k, _ = quad(lambda e: C3k_1d(e) * math.exp(-0.5 * (e / sig) ** 2), -1.0, 1.0)
        scalar_k_coeff = E_C3k / Z_norm
        print(
            f"  sigma={sig:.1f}: E[eps]=0, E[eps^4]={E_eps4:.8e}, "
            f"E[C3_l]={scalar_l_coeff:.8e}, E[C3_k]={scalar_k_coeff:.8e} (> 0 => Lambda^3 divergence)"
        )
        assert scalar_l_coeff > 0.0 and scalar_k_coeff >= scalar_l_coeff


def verify_theorem_3() -> None:
    print("\n" + "=" * 78)
    print("THEOREM 3: Structure-Function Algebra, ADM Regulator Audit & Non-Unimodular GA")
    print("=" * 78)

    # 3a. Regularization-independent finite-dimensional Hermitian operator identity (symmetric & non-symmetric g)
    print("\n[3a] Abstract algebraic obstruction (N=15 Fourier space; symmetric f and non-symmetric g):")
    N = 15
    x = np.linspace(0.0, 2.0 * math.pi, N, endpoint=False)
    ks = np.fft.fftfreq(N, d=1.0 / N)
    F_mat = np.exp(-1j * np.outer(ks, x)) / math.sqrt(N)
    D_mat = F_mat.conj().T @ np.diag(ks) @ F_mat
    f_mat = np.diag(2.0 + np.cos(x))
    h_mat = np.diag(0.5 * np.sin(2.0 * x))
    g_mat = f_mat + 1j * h_mat
    psi0 = np.ones(N, dtype=complex) / math.sqrt(N)

    assert np.linalg.norm(D_mat - D_mat.conj().T) < 1e-14
    assert np.linalg.norm(f_mat - f_mat.conj().T) < 1e-14
    assert np.linalg.norm(D_mat @ psi0) < 1e-14

    comm_on_psi0 = (D_mat @ f_mat - f_mat @ D_mat) @ psi0
    expected_on_psi0 = (1j * np.sin(x)) * psi0
    comm_err = float(np.linalg.norm(comm_on_psi0 - expected_on_psi0))
    R_right = 1j * (f_mat @ D_mat)
    R_sym = 0.5j * (f_mat @ D_mat + D_mat @ f_mat)
    right_skew_on_psi0 = float(np.linalg.norm((R_right + R_right.conj().T) @ psi0))
    sym_skew_err = float(np.linalg.norm(R_sym + R_sym.conj().T))
    spurious_norm = float(np.linalg.norm(R_sym @ psi0))
    exact_spurious = 1.0 / (2.0 * math.sqrt(2.0))

    sec_ns = (D_mat @ g_mat.conj().T - g_mat.conj().T @ D_mat) @ psi0
    expected_ns = (1j * np.sin(x) - np.cos(2.0 * x)) * psi0
    ns_err = float(np.linalg.norm(sec_ns - expected_ns))
    ns_norm = float(np.linalg.norm(sec_ns))

    print(f"  ||([D, f] - i*sin(x))|psi0>|| = {comm_err:.2e}")
    print(f"  Right-ordered skew-symmetry defect ||(R_right + R_right^dag)|psi0>|| = {right_skew_on_psi0:.10f} (= 1/sqrt(2) = {1/math.sqrt(2):.10f})")
    print(f"  Weyl-ordered skew-symmetry error ||R_sym + R_sym^dag|| = {sym_skew_err:.2e}")
    print(f"  Weyl-ordered spurious secondary constraint ||R_sym|psi0>|| = {spurious_norm:.10f} (= 1/(2*sqrt(2)) = {exact_spurious:.10f})")
    print(f"  Non-symmetric g = (2+cos x) + i*(0.5*sin 2x): ||([D, g^dag] - exact)|psi0>|| = {ns_err:.2e}, ||[D, g^dag]|psi0>|| = {ns_norm:.10f} (= 1.0)")
    assert comm_err < 1e-14 and ns_err < 1e-14
    assert abs(right_skew_on_psi0 - 1.0 / math.sqrt(2.0)) < 1e-14
    assert sym_skew_err < 1e-14
    assert abs(spurious_norm - exact_spurious) < 1e-14
    assert abs(ns_norm - 1.0) < 1e-14

    # 3b. Continuum 3+1D ADM regulator dependence (K_eps(0)=0 kernel), non-covariance, and covariant cancellation
    print("\n[3b] Continuum 3+1D ADM point-splitting audit (K_eps(0)=0 kernel, non-covariance, covariant cancellation):")
    eps = 0.25
    def G_rad(r: float, e: float) -> float:
        return ((2.0 * math.pi * e * e) ** (-1.5)) * math.exp(-r * r / (2.0 * e * e))
    def K2_rad(r: float, e: float) -> float:
        return (r * r / (3.0 * e * e)) * G_rad(r, e)

    int_G, _ = quad(lambda r: 4.0 * math.pi * r * r * G_rad(r, eps), 0.0, 20.0 * eps)
    int_K2, _ = quad(lambda r: 4.0 * math.pi * r * r * K2_rad(r, eps), 0.0, 20.0 * eps)
    G0 = G_rad(0.0, eps)
    K2_0 = K2_rad(0.0, eps)
    weak_02, _ = quad(lambda r: 4.0 * math.pi * r * r * K2_rad(r, 0.2) * math.cos(r), 0.0, 4.0)
    weak_005, _ = quad(lambda r: 4.0 * math.pi * r * r * K2_rad(r, 0.05) * math.cos(r), 0.0, 1.0)
    print(f"  Gaussian G_eps (eps={eps}): int={int_G:.12f}, G_eps(0)={G0:.8f} != 0")
    print(
        f"  Even K_eps(0)=0 kernel K_eps^(2)=(|z|^2/3eps^2)G_eps (eps={eps}): int={int_K2:.12f}, "
        f"K2(0)={K2_0:.2e}, |int K2*cos|z| - 1|: {abs(weak_02-1.0):.6f} (eps=0.2) -> {abs(weak_005-1.0):.6f} (eps=0.05)"
    )
    assert abs(int_G - 1.0) < 1e-13 and abs(int_K2 - 1.0) < 1e-13 and K2_0 == 0.0
    assert abs(weak_005 - 1.0) < abs(weak_02 - 1.0) < 0.1

    Ng = 32
    g1 = np.linspace(0.0, 2.0 * math.pi, Ng, endpoint=False)
    Y1, Y2, Y3 = np.meshgrid(g1, g1, g1, indexing="ij")
    dy = 2.0 * math.pi / Ng

    def eval_q_and_dq(y1: np.ndarray, y2: np.ndarray, y3: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        shp = np.broadcast_shapes(np.shape(y1), np.shape(y2), np.shape(y3))
        y1 = np.broadcast_to(np.asarray(y1, dtype=float), shp)
        y2 = np.broadcast_to(np.asarray(y2, dtype=float), shp)
        y3 = np.broadcast_to(np.asarray(y3, dtype=float), shp)
        q_m = np.zeros(shp + (3, 3))
        q_m[..., 0, 0] = 2.0 + 0.4 * np.cos(y1) + 0.2 * np.sin(y2)
        q_m[..., 1, 1] = 2.2 + 0.3 * np.cos(y2 + y3)
        q_m[..., 2, 2] = 1.8 + 0.35 * np.sin(y3 - y1)
        q_m[..., 0, 1] = q_m[..., 1, 0] = 0.25 * np.sin(y1 - y2) + 0.1 * np.cos(y3)
        q_m[..., 0, 2] = q_m[..., 2, 0] = 0.20 * np.cos(y1 + y3)
        q_m[..., 1, 2] = q_m[..., 2, 1] = 0.15 * np.sin(y2 + y3)

        dq_m = np.zeros(shp + (3, 3, 3))
        dq_m[..., 0, 0, 0] = -0.4 * np.sin(y1)
        dq_m[..., 0, 2, 2] = -0.35 * np.cos(y3 - y1)
        dq_m[..., 0, 0, 1] = dq_m[..., 0, 1, 0] = 0.25 * np.cos(y1 - y2)
        dq_m[..., 0, 0, 2] = dq_m[..., 0, 2, 0] = -0.20 * np.sin(y1 + y3)
        dq_m[..., 1, 0, 0] = 0.2 * np.cos(y2)
        dq_m[..., 1, 1, 1] = -0.3 * np.sin(y2 + y3)
        dq_m[..., 1, 0, 1] = dq_m[..., 1, 1, 0] = -0.25 * np.cos(y1 - y2)
        dq_m[..., 1, 1, 2] = dq_m[..., 1, 2, 1] = 0.15 * np.cos(y2 + y3)
        dq_m[..., 2, 1, 1] = -0.3 * np.sin(y2 + y3)
        dq_m[..., 2, 2, 2] = 0.35 * np.cos(y3 - y1)
        dq_m[..., 2, 0, 1] = dq_m[..., 2, 1, 0] = -0.1 * np.sin(y3)
        dq_m[..., 2, 0, 2] = dq_m[..., 2, 2, 0] = -0.20 * np.sin(y1 + y3)
        dq_m[..., 2, 1, 2] = dq_m[..., 2, 2, 1] = 0.15 * np.cos(y2 + y3)
        return q_m, dq_m

    q, dq = eval_q_and_dq(Y1, Y2, Y3)
    assert float(np.min(np.linalg.eigvalsh(q))) > 0.5
    q_inv = np.linalg.inv(q)
    sqrt_q = np.sqrt(np.linalg.det(q))

    N1 = 1.5 + 0.5 * np.sin(Y1) + 0.3 * np.cos(Y2)
    N2 = 1.2 + 0.4 * np.cos(Y1 + Y3) + 0.25 * np.sin(Y2 - Y3)
    k1 = np.fft.fftfreq(Ng, d=1.0 / Ng)
    K1, K2, K3 = np.meshgrid(k1, k1, k1, indexing="ij")
    Ks = [K1, K2, K3]

    def d_spec(arr: np.ndarray, axis: int) -> np.ndarray:
        extra = arr.shape[3:]
        k_axis = Ks[axis].reshape((Ng, Ng, Ng) + (1,) * len(extra))
        return np.fft.ifftn(1j * k_axis * np.fft.fftn(arr, axes=(0, 1, 2)), axes=(0, 1, 2)).real

    v = np.stack([N1 * d_spec(N2, c) - N2 * d_spec(N1, c) for c in range(3)], axis=-1)
    dq_inv = np.stack([d_spec(q_inv, m) for m in range(3)], axis=-3)
    da_qac = np.einsum("...aac->...c", dq_inv)
    I_flat_y = float(np.sum(np.einsum("...c,...c->...", v, da_qac)) * (dy ** 3))

    Gamma = 0.5 * (
        np.einsum("...il,...jkl->...ijk", q_inv, dq)
        + np.einsum("...il,...kjl->...ijk", q_inv, dq)
        - np.einsum("...il,...ljk->...ijk", q_inv, dq)
    )
    nabla_qac = (
        da_qac
        + np.einsum("...aab,...bc->...c", Gamma, q_inv)
        + np.einsum("...cab,...ab->...c", Gamma, q_inv)
    )
    max_nabla_y = float(np.max(np.abs(nabla_qac)))
    I_cov_y = float(np.sum(sqrt_q * np.einsum("...c,...c->...", v, nabla_qac)) * (dy ** 3))

    J = np.zeros((Ng, Ng, Ng, 3, 3))
    J[..., 0, 0] = 1.0 + 0.25 * np.cos(Y1 + Y2)
    J[..., 0, 1] = 0.25 * np.cos(Y1 + Y2)
    J[..., 1, 1] = 1.0 + 0.20 * np.cos(Y2 - Y3)
    J[..., 1, 2] = -0.20 * np.cos(Y2 - Y3)
    J[..., 2, 2] = 1.0 + 0.15 * np.cos(Y3 + Y1)
    J[..., 2, 0] = 0.15 * np.cos(Y3 + Y1)
    detJ = np.linalg.det(J)
    assert float(np.min(detJ)) > 0.3
    Jinv = np.linalg.inv(J)

    q_inv_t = np.einsum("...ar,...cs,...rs->...ac", J, J, q_inv)
    q_t = np.linalg.inv(q_inv_t)
    v_t = np.einsum("...rc,...r->...c", Jinv, v)
    dq_inv_t_y = np.stack([d_spec(q_inv_t, m) for m in range(3)], axis=-3)
    da_qac_t = np.einsum("...ma,...mac->...c", Jinv, dq_inv_t_y)
    I_flat_yt = float(np.sum(detJ * np.einsum("...c,...c->...", v_t, da_qac_t)) * (dy ** 3))

    dq_t_y = np.stack([d_spec(q_t, m) for m in range(3)], axis=-3)
    dq_t_yt = np.einsum("...mj,...mab->...jab", Jinv, dq_t_y)
    Gamma_t = 0.5 * (
        np.einsum("...il,...jkl->...ijk", q_inv_t, dq_t_yt)
        + np.einsum("...il,...kjl->...ijk", q_inv_t, dq_t_yt)
        - np.einsum("...il,...ljk->...ijk", q_inv_t, dq_t_yt)
    )
    nabla_qac_t = (
        da_qac_t
        + np.einsum("...aab,...bc->...c", Gamma_t, q_inv_t)
        + np.einsum("...cab,...ab->...c", Gamma_t, q_inv_t)
    )
    max_nabla_yt = float(np.max(np.abs(nabla_qac_t)))
    I_cov_yt = float(np.sum(detJ * np.sqrt(np.linalg.det(q_t)) * np.einsum("...c,...c->...", v_t, nabla_qac_t)) * (dy ** 3))

    inv_y = float(np.sum(sqrt_q * np.einsum("...ac,...a,...c->...", q_inv, v, v)) * (dy ** 3))
    inv_yt = float(np.sum(detJ * np.sqrt(np.linalg.det(q_t)) * np.einsum("...ac,...a,...c->...", q_inv_t, v_t, v_t)) * (dy ** 3))

    y_star = np.array([1.1, 2.3, 0.7])
    def gamma_at(pt: np.ndarray) -> np.ndarray:
        qp, dqp = eval_q_and_dq(pt[0], pt[1], pt[2])
        qinv_p = np.linalg.inv(qp)
        return 0.5 * (
            np.einsum("il,jkl->ijk", qinv_p, dqp)
            + np.einsum("il,kjl->ijk", qinv_p, dqp)
            - np.einsum("il,ljk->ijk", qinv_p, dqp)
        )
    Gamma_star = gamma_at(y_star)
    delta_pt = 1e-3
    dg_num = np.zeros((3, 3, 3))
    for b in range(3):
        eb = np.zeros(3)
        eb[b] = 1.0
        def pt_step(h_step: float) -> np.ndarray:
            G_mat = np.eye(3)
            n_sub = 4
            dt = h_step / n_sub
            for step in range(n_sub):
                t0 = step * dt
                A1 = -gamma_at(y_star + t0 * eb)[:, b, :]
                k1 = A1 @ G_mat
                A2 = -gamma_at(y_star + (t0 + 0.5 * dt) * eb)[:, b, :]
                k2 = A2 @ (G_mat + 0.5 * dt * k1)
                k3 = A2 @ (G_mat + 0.5 * dt * k2)
                A4 = -gamma_at(y_star + (t0 + dt) * eb)[:, b, :]
                k4 = A4 @ (G_mat + dt * k3)
                G_mat = G_mat + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            return G_mat
        dg_num[b] = (
            -pt_step(2.0 * delta_pt) + 8.0 * pt_step(delta_pt)
            - 8.0 * pt_step(-delta_pt) + pt_step(-2.0 * delta_pt)
        ) / (12.0 * delta_pt)
    pt_err = float(np.max(np.abs(dg_num + np.transpose(Gamma_star, (1, 0, 2)))))
    q_star, dq_star = eval_q_and_dq(y_star[0], y_star[1], y_star[2])
    qinv_star = np.linalg.inv(q_star)
    dqinv_star = -np.einsum("ai,mij,jc->mac", qinv_star, dq_star, qinv_star)
    cov_trace_pt = (
        np.einsum("aac->c", dqinv_star)
        - np.einsum("bc,baa->c", qinv_star, dg_num)
        - np.einsum("ab,bca->c", qinv_star, dg_num)
    )
    cov_trace_pt_err = float(np.linalg.norm(cov_trace_pt))

    A_flat_G_y = -G0 * I_flat_y
    A_flat_G_yt = -G0 * I_flat_yt
    A_flat_K2_y = abs(-K2_0 * I_flat_y)
    A_flat_K2_yt = abs(-K2_0 * I_flat_yt)

    print(f"  Flat non-covariant integral: y-chart={I_flat_y:+.10f}, yt-chart={I_flat_yt:+.10f} (CHANGES SIGN => NOT coordinate-invariant!)")
    print(f"  Flat point-split defect A_flat[G_eps]:  y={A_flat_G_y:+.8f}, yt={A_flat_G_yt:+.8f}")
    print(f"  Flat point-split defect A_flat[K2_eps]: y={A_flat_K2_y:.2e}, yt={A_flat_K2_yt:.2e} (IDENTICALLY ZERO!)")
    print(f"  Control covariant scalar int sqrt(q) q^{{ac}} v_a v_c: y={inv_y:.10f}, yt={inv_yt:.10f}, diff={abs(inv_y-inv_yt):.2e}")
    print(
        f"  Covariant geodesic point splitting: parallel-transport ODE err max|d_b g^r_s + Gamma^r_{{bs}}|={pt_err:.2e}, "
        f"pointwise ||trace_cov||={cov_trace_pt_err:.2e}"
    )
    print(
        f"  Global T^3 covariant trace: max|nabla_a q^{{ac}}|={max_nabla_y:.2e} (y), {max_nabla_yt:.2e} (yt); "
        f"|I_cov(y)|={abs(I_cov_y):.2e}, |I_cov(yt)|={abs(I_cov_yt):.2e}"
    )
    assert abs(I_flat_y - I_flat_yt) > 25.0
    assert A_flat_K2_y == 0.0 and A_flat_K2_yt == 0.0
    assert abs(inv_y - inv_yt) < 1e-12
    assert pt_err < 1e-11 and cov_trace_pt_err < 1e-11
    assert max_nabla_y < 1e-10 and max_nabla_yt < 1e-9

    # 3c. Exact non-unimodular Aff(R) left-Haar group-averaging breakdown on L^2(Aff(R), dmu_L)
    print("\n[3c] Non-unimodular Aff(R) group-averaging breakdown on L^2(Aff(R), dmu_L):")
    c0 = 0.30
    IL_phi_num = math.sqrt(math.pi) * quad(lambda u: math.exp(-u * u - u), -10.0, 10.0)[0]
    IR_phi_num = math.sqrt(math.pi) * quad(lambda u: math.exp(-u * u), -10.0, 10.0)[0]
    IL_psi_num = math.sqrt(math.pi) * quad(lambda u: (c0 + u) * math.exp(-u * u - u), -10.0, 10.0)[0]
    IR_psi_num = math.sqrt(math.pi) * quad(lambda u: (c0 + u) * math.exp(-u * u), -10.0, 10.0)[0]
    IM_psi_num = math.sqrt(math.pi) * quad(lambda u: (c0 + u) * math.exp(-u * u - 0.5 * u), -10.0, 10.0)[0]

    phi_etaL_psi_exact = (math.pi ** 2) * math.exp(0.25) * c0
    etaL_phi_psi_exact = (math.pi ** 2) * math.exp(0.25) * (c0 - 0.5)
    psi_etaL_psi_exact = (math.pi ** 2) * math.exp(0.25) * c0 * (c0 - 0.5)
    psi_etaM_psi_exact = (math.pi ** 2) * math.exp(0.125) * ((c0 - 0.25) ** 2)

    phi_etaL_psi = IL_phi_num * IR_psi_num
    etaL_phi_psi = IR_phi_num * IL_psi_num
    psi_etaL_psi = IL_psi_num * IR_psi_num
    psi_etaM_psi = IM_psi_num ** 2

    print(f"  <phi | eta_L psi> = {phi_etaL_psi:+.10f} (exact {phi_etaL_psi_exact:+.10f})")
    print(f"  <eta_L phi | psi> = {etaL_phi_psi:+.10f} (exact {etaL_phi_psi_exact:+.10f}) [NON-HERMITIAN!]")
    print(f"  <psi | eta_L psi> = {psi_etaL_psi:+.10f} (exact {psi_etaL_psi_exact:+.10f}) [STRICTLY NEGATIVE NORM!]")
    print(f"  <psi | eta_M psi> = {psi_etaM_psi:+.10f} (exact {psi_etaM_psi_exact:+.10f}) [positive under modular twist]")
    assert abs(phi_etaL_psi - phi_etaL_psi_exact) < 1e-13
    assert abs(etaL_phi_psi - etaL_phi_psi_exact) < 1e-13
    assert abs(psi_etaL_psi - psi_etaL_psi_exact) < 1e-13
    assert abs(psi_etaM_psi - psi_etaM_psi_exact) < 1e-13
    assert psi_etaL_psi < 0.0 and psi_etaM_psi > 0.0


def verify_theorem_4() -> None:
    print("\n" + "=" * 78)
    print("THEOREM 4: Constructive Boundary — Closed-S^3 Multi-Clock Model & T^3 Scalar Weyl Maps")
    print("=" * 78)

    # 4a. Closed-S^3 conformally coupled scalar + closed FLRW exact unitary multi-clock switching
    print("\n[4a] Closed-S^3 FLRW + inhomogeneous conformally coupled scalar field (E_max=15):")
    Emax = 15
    inhom_states = []
    for n2a in range(Emax // 2 + 1):
        for n2b in range((Emax - 2 * n2a) // 2 + 1):
            for n3 in range((Emax - 2 * n2a - 2 * n2b) // 3 + 1):
                E = 2 * n2a + 2 * n2b + 3 * n3
                if E <= Emax:
                    inhom_states.append((n2a, n2b, n3, E))
    phys_basis = []
    for idx_N, (_, _, _, E_N) in enumerate(inhom_states):
        for k in range((Emax - 1) // 2 + 1):
            m = (2 * k + 1) - E_N
            if m >= 0:
                phys_basis.append((k, m, idx_N))
    dim_phys = len(phys_basis)
    print(f"  Truncated basis sizes: {len(inhom_states)} inhomogeneous Fock states, dim(H_phys) = {dim_phys}")

    rng = np.random.default_rng(1069)
    c_phys = rng.normal(size=dim_phys) + 1j * rng.normal(size=dim_phys)
    c_phys /= np.linalg.norm(c_phys)

    th_a = 0.73
    th_chi = 1.91
    Ra = np.diag([np.exp(-1j * (2 * k + 1) * th_a) for (k, _, _) in phys_basis])
    Rchi = np.diag([np.exp(-1j * m * th_chi) for (_, m, _) in phys_basis])
    Lam = Rchi @ Ra.conj().T

    err_Ra = float(np.linalg.norm(Ra.conj().T @ Ra - np.eye(dim_phys)))
    err_Rchi = float(np.linalg.norm(Rchi.conj().T @ Rchi - np.eye(dim_phys)))
    err_Lam = float(np.linalg.norm(Lam.conj().T @ Lam - np.eye(dim_phys)))
    print(f"  Unitarity errors: Ra={err_Ra:.2e}, Rchi={err_Rchi:.2e}, Lambda_{{a->chi0}}={err_Lam:.2e}")
    assert max(err_Ra, err_Rchi, err_Lam) < 1e-14

    dth = 1e-6
    psi_a_p = np.array([c_phys[i] * np.exp(-1j * (2 * k + 1) * (th_a + dth)) for i, (k, _, _) in enumerate(phys_basis)])
    psi_a_m = np.array([c_phys[i] * np.exp(-1j * (2 * k + 1) * (th_a - dth)) for i, (k, _, _) in enumerate(phys_basis)])
    H_red_a = np.array([(m + 0.5) + inhom_states[idx_N][3] - 0.5 for (_, m, idx_N) in phys_basis])
    sch_a_err = float(np.linalg.norm(1j * (psi_a_p - psi_a_m) / (2.0 * dth) - H_red_a * (Ra @ c_phys)))
    psi_c_p = np.array([c_phys[i] * np.exp(-1j * m * (th_chi + dth)) for i, (_, m, _) in enumerate(phys_basis)])
    psi_c_m = np.array([c_phys[i] * np.exp(-1j * m * (th_chi - dth)) for i, (_, m, _) in enumerate(phys_basis)])
    H_red_c = np.array([(2 * k + 1.5) - inhom_states[idx_N][3] - 0.5 for (k, _, idx_N) in phys_basis])
    sch_c_err = float(np.linalg.norm(1j * (psi_c_p - psi_c_m) / (2.0 * dth) - H_red_c * (Rchi @ c_phys)))
    print(f"  Reduced Schrodinger generator errors: clock a = {sch_a_err:.2e}, clock chi0 = {sch_c_err:.2e}")
    assert sch_a_err < 1e-8 and sch_c_err < 1e-8

    idx_map_a = {(m, idx_N): i for i, (_, m, idx_N) in enumerate(phys_basis)}
    inhom_idx = {(n2a, n2b, n3): i for i, (n2a, n2b, n3, _) in enumerate(inhom_states)}
    X2a_a = np.zeros((dim_phys, dim_phys), dtype=complex)
    for col, (_, m, idx_N) in enumerate(phys_basis):
        n2a, n2b, n3, _ = inhom_states[idx_N]
        if (n2a + 1, n2b, n3) in inhom_idx:
            j_N = inhom_idx[(n2a + 1, n2b, n3)]
            if (m, j_N) in idx_map_a:
                X2a_a[idx_map_a[(m, j_N)], col] += 0.5 * math.sqrt(n2a + 1)
        if n2a > 0 and (n2a - 1, n2b, n3) in inhom_idx:
            j_N = inhom_idx[(n2a - 1, n2b, n3)]
            if (m, j_N) in idx_map_a:
                X2a_a[idx_map_a[(m, j_N)], col] += 0.5 * math.sqrt(n2a)
    assert np.linalg.norm(X2a_a - X2a_a.conj().T) < 1e-14

    O_phys = Ra.conj().T @ X2a_a @ Ra
    O_chi = Lam @ X2a_a @ Lam.conj().T
    psi_a = Ra @ c_phys
    psi_chi = Rchi @ c_phys

    evals_p, evecs_p = np.linalg.eigh(O_phys)
    evals_a, evecs_a = np.linalg.eigh(X2a_a)
    evals_c, evecs_c = np.linalg.eigh(O_chi)
    probs_p = np.abs(evecs_p.conj().T @ c_phys) ** 2
    probs_a = np.abs(evecs_a.conj().T @ psi_a) ** 2
    probs_c = np.abs(evecs_c.conj().T @ psi_chi) ** 2
    uniq = []
    for ev in evals_p:
        if not uniq or abs(ev - uniq[-1]) > 1e-9:
            uniq.append(float(ev))
    max_pdiff = 0.0
    for ev in uniq:
        pp = float(probs_p[np.abs(evals_p - ev) < 1e-9].sum())
        pa = float(probs_a[np.abs(evals_a - ev) < 1e-9].sum())
        pc = float(probs_c[np.abs(evals_c - ev) < 1e-9].sum())
        max_pdiff = max(max_pdiff, abs(pp - pa), abs(pp - pc), abs(pa - pc))
    exp_p = float(np.vdot(c_phys, O_phys @ c_phys).real)
    exp_a = float(np.vdot(psi_a, X2a_a @ psi_a).real)
    exp_c = float(np.vdot(psi_chi, O_chi @ psi_chi).real)
    print(f"  Field quadrature X_{{2a}}: <O>_phys={exp_p:.12f}, <O>_a={exp_a:.12f}, <O>_chi={exp_c:.12f}")
    print(f"  Max spectral probability discrepancy across all {len(uniq)} distinct eigenvalues: {max_pdiff:.2e}")
    assert max_pdiff < 1e-14

    # Exact SO(4) momentum constraint invariance on full 4-mode n=2 shell (E <= 12)
    shell2 = []
    for n1 in range(7):
        for n2 in range(7 - n1):
            for n3 in range(7 - n1 - n2):
                for n4 in range(7 - n1 - n2 - n3):
                    shell2.append((n1, n2, n3, n4))
    sh_idx = {st: i for i, st in enumerate(shell2)}
    d_sh = len(shell2)
    J_ops = []
    for i in range(4):
        for j in range(i + 1, 4):
            J = np.zeros((d_sh, d_sh), dtype=complex)
            for col, st in enumerate(shell2):
                if st[j] > 0:
                    st2 = list(st)
                    st2[i] += 1
                    st2[j] -= 1
                    J[sh_idx[tuple(st2)], col] += -1j * math.sqrt((st[i] + 1) * st[j])
                if st[i] > 0:
                    st2 = list(st)
                    st2[j] += 1
                    st2[i] -= 1
                    J[sh_idx[tuple(st2)], col] += +1j * math.sqrt((st[j] + 1) * st[i])
            J_ops.append(J)
    S_pair = np.zeros((d_sh, d_sh), dtype=complex)
    for col, st in enumerate(shell2):
        ntot = sum(st)
        for i in range(4):
            if ntot + 2 <= 6:
                st2 = list(st)
                st2[i] += 2
                S_pair[sh_idx[tuple(st2)], col] += 0.5 * math.sqrt((st[i] + 1) * (st[i] + 2))
            if st[i] >= 2:
                st2 = list(st)
                st2[i] -= 2
                S_pair[sh_idx[tuple(st2)], col] += 0.5 * math.sqrt(st[i] * (st[i] - 1))
    max_so4_comm = max(float(np.linalg.norm(J @ S_pair - S_pair @ J)) for J in J_ops)
    Casimir = sum(J @ J for J in J_ops)
    cevals, cevecs = np.linalg.eigh(Casimir)
    sing_mask = np.abs(cevals) < 1e-10
    n_singlets = int(np.sum(sing_mask))
    V_sing = cevecs[:, sing_mask]
    E_sh = np.diag([2.0 * sum(st) for st in shell2])
    E_sing_mat = V_sing.conj().T @ E_sh @ V_sing
    sevals, sevecs = np.linalg.eigh(E_sing_mat)
    V_sing = V_sing @ sevecs
    sing_energies = [int(round(float(e))) for e in sevals]
    assert sing_energies == [0, 4, 8, 12]
    S_sing = V_sing.conj().T @ S_pair @ V_sing

    so4_phys = [(k, (2 * k + 1) - sing_energies[s], s) for s in range(4) for k in range(8) if (2 * k + 1) >= sing_energies[s]]
    d_so4 = len(so4_phys)
    c_so4 = rng.normal(size=d_so4) + 1j * rng.normal(size=d_so4)
    c_so4 /= np.linalg.norm(c_so4)
    Ra_s = np.diag([np.exp(-1j * (2 * k + 1) * th_a) for (k, _, _) in so4_phys])
    Rchi_s = np.diag([np.exp(-1j * m * th_chi) for (_, m, _) in so4_phys])
    Lam_s = Rchi_s @ Ra_s.conj().T
    map_a_s = {(m, s): i for i, (_, m, s) in enumerate(so4_phys)}
    S_in_a = np.zeros((d_so4, d_so4), dtype=complex)
    for col, (_, m, s) in enumerate(so4_phys):
        for s2 in range(4):
            if (m, s2) in map_a_s:
                S_in_a[map_a_s[(m, s2)], col] = S_sing[s2, s]
    assert np.linalg.norm(S_in_a - S_in_a.conj().T) < 1e-14
    O_so4_phys = Ra_s.conj().T @ S_in_a @ Ra_s
    O_so4_chi = Lam_s @ S_in_a @ Lam_s.conj().T
    psi_a_s, psi_chi_s = Ra_s @ c_so4, Rchi_s @ c_so4
    ep, vp = np.linalg.eigh(O_so4_phys)
    ea, va = np.linalg.eigh(S_in_a)
    ec, vc = np.linalg.eigh(O_so4_chi)
    pp_s, pa_s, pc_s = np.abs(vp.conj().T @ c_so4) ** 2, np.abs(va.conj().T @ psi_a_s) ** 2, np.abs(vc.conj().T @ psi_chi_s) ** 2
    uniq_s = []
    for ev in ep:
        if not uniq_s or abs(ev - uniq_s[-1]) > 1e-9:
            uniq_s.append(float(ev))
    max_so4_pdiff = max(
        max(
            abs(float(pp_s[np.abs(ep - ev) < 1e-9].sum()) - float(pa_s[np.abs(ea - ev) < 1e-9].sum())),
            abs(float(pp_s[np.abs(ep - ev) < 1e-9].sum()) - float(pc_s[np.abs(ec - ev) < 1e-9].sum())),
        )
        for ev in uniq_s
    )
    print(
        f"  SO(4) n=2 shell (N_tot<=6, dim={d_sh}): {n_singlets} exact SO(4) singlets (E={sing_energies}), "
        f"max||[J_{{ij}}, S_2+S_2^dag]||={max_so4_comm:.2e}, dim(H_phys^SO4)={d_so4}, "
        f"max spectral prob diff={max_so4_pdiff:.2e}"
    )
    assert n_singlets == 4 and max_so4_comm < 1e-13 and max_so4_pdiff < 1e-14

    def P_chi_given_a(t_chi: float, t_a: float) -> float:
        psi_a_t = np.array([c_phys[i] * np.exp(-1j * (2 * k + 1) * t_a) for i, (k, _, _) in enumerate(phys_basis)])
        acc: dict[int, complex] = {}
        for i, (_, m, idx_N) in enumerate(phys_basis):
            acc[idx_N] = acc.get(idx_N, 0.0j) + psi_a_t[i] * np.exp(-1j * m * t_chi)
        return float(sum(abs(v) ** 2 for v in acc.values()) / (2.0 * math.pi))

    def P_a_given_chi(t_a: float, t_chi: float) -> float:
        psi_c_t = np.array([c_phys[i] * np.exp(-1j * m * t_chi) for i, (_, m, _) in enumerate(phys_basis)])
        acc: dict[int, complex] = {}
        for i, (k, _, idx_N) in enumerate(phys_basis):
            acc[idx_N] = acc.get(idx_N, 0.0j) + psi_c_t[i] * np.exp(-1j * (2 * k + 1) * t_a)
        return float(sum(abs(v) ** 2 for v in acc.values()) / math.pi)

    p_ca = P_chi_given_a(th_chi, th_a)
    p_ac = P_a_given_chi(th_a, th_chi)
    bayes_diff = abs(2.0 * math.pi * p_ca - math.pi * p_ac)
    norm_chi, _ = quad(lambda tc: P_chi_given_a(tc, th_a), 0.0, 2.0 * math.pi, limit=200)
    norm_a, _ = quad(lambda ta: P_a_given_chi(ta, th_chi), 0.0, math.pi, limit=200)
    print(
        f"  Overlap distribution check: 2pi*P(th_chi|th_a)={2*math.pi*p_ca:.10f}, "
        f"pi*P(th_a|th_chi)={math.pi*p_ac:.10f} (diff={bayes_diff:.2e}), "
        f"int P(th_chi|th_a)={norm_chi:.12f}, int P(th_a|th_chi)={norm_a:.12f}"
    )
    assert bayes_diff < 1e-14 and abs(norm_chi - 1.0) < 1e-12 and abs(norm_a - 1.0) < 1e-12

    # Direct contrast with failing sharp configuration conditioning |a0><a0| (infinite I_phys = Z_{>=0})
    def psi_odd_half(k: int, a: float) -> float:
        n = 2 * k + 1
        return (
            math.sqrt(2.0)
            * (math.pi ** (-0.25))
            / math.sqrt((2.0 ** n) * float(factorial(n, exact=True)))
            * float(eval_hermite(n, a))
            * math.exp(-0.5 * a * a)
        )

    a0_root = math.sqrt(1.5)
    eig_k1 = psi_odd_half(1, a0_root) ** 2
    cond10 = max(psi_odd_half(k, 1.0) ** 2 for k in range(10)) / min(psi_odd_half(k, 1.0) ** 2 for k in range(10))
    cond50 = max(psi_odd_half(k, 1.0) ** 2 for k in range(50)) / min(psi_odd_half(k, 1.0) ** 2 for k in range(50))
    print(
        f"  Sharp |a0><a0| contrast (I_phys=Z_>=0 infinite): at a0=sqrt(3/2), |psi_3(a0)|^2={eig_k1:.2e} (exact kernel!); "
        f"at non-root a0=1.0, cond(K=10)={cond10:.4e}, cond(K=50)={cond50:.4e} (diverges as K->inf)"
    )
    assert eig_k1 < 1e-30 and cond50 > cond10

    # 4b. Covariant Weyl-algebra *-isomorphism for free massless scalar field on R x T^3 (f(x) = 0.7 cos(x1))
    print("\n[4b] Covariant Weyl-algebra *-isomorphism for free scalar field on R x T^3 (f(x) = 0.7*cos(x1)):")
    eps = 0.7
    l2, l3 = 2, -1
    lperp2 = l2 * l2 + l3 * l3
    Kmax = 60
    L_supp = np.arange(-4, 5)
    k1_arr = np.arange(-Kmax, Kmax + 1)
    rng_w = np.random.default_rng(42)
    a1_p = rng_w.normal(size=len(L_supp)) + 1j * rng_w.normal(size=len(L_supp))
    a1_m = rng_w.normal(size=len(L_supp)) + 1j * rng_w.normal(size=len(L_supp))
    a2_p = rng_w.normal(size=len(L_supp)) + 1j * rng_w.normal(size=len(L_supp))
    a2_m = rng_w.normal(size=len(L_supp)) + 1j * rng_w.normal(size=len(L_supp))

    om_k = np.sqrt(k1_arr ** 2 + lperp2)
    def bog_fwd(ap: np.ndarray, am: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        bp = np.zeros(len(k1_arr), dtype=complex)
        bm = np.zeros(len(k1_arr), dtype=complex)
        for idx, l1 in enumerate(L_supp):
            om_l = math.sqrt(int(l1) ** 2 + lperp2)
            pref_a = (om_k * om_l + k1_arr * l1 + lperp2) / (2.0 * om_l * np.sqrt(om_k * om_l))
            alpha_col = pref_a * ((-1j) ** (l1 - k1_arr)) * jv(l1 - k1_arr, eps * om_l)
            pref_b = (om_k * om_l + k1_arr * l1 - lperp2) / (2.0 * om_l * np.sqrt(om_k * om_l))
            beta_col = pref_b * ((1j) ** (k1_arr + l1)) * jv(k1_arr + l1, eps * om_l)
            bp += alpha_col * ap[idx] + beta_col * np.conj(am[idx])
            bm += alpha_col * am[idx] + beta_col * np.conj(ap[idx])
        return bp, bm

    b1_p, b1_m = bog_fwd(a1_p, a1_m)
    b2_p, b2_m = bog_fwd(a2_p, a2_m)
    Omega_orig = float(2.0 * np.imag(np.vdot(a1_p, a2_p) + np.vdot(a1_m, a2_m)))
    Omega_trans = float(2.0 * np.imag(np.vdot(b1_p, b2_p) + np.vdot(b1_m, b2_m)))
    symp_err = abs(Omega_orig - Omega_trans)

    a1_rec_p = np.zeros(len(L_supp), dtype=complex)
    a1_rec_m = np.zeros(len(L_supp), dtype=complex)
    for idx, l1 in enumerate(L_supp):
        om_l = math.sqrt(int(l1) ** 2 + lperp2)
        pref_a = (om_k * om_l + k1_arr * l1 + lperp2) / (2.0 * om_l * np.sqrt(om_k * om_l))
        alpha_col = pref_a * ((-1j) ** (l1 - k1_arr)) * jv(l1 - k1_arr, eps * om_l)
        pref_b = (om_k * om_l + k1_arr * l1 - lperp2) / (2.0 * om_l * np.sqrt(om_k * om_l))
        beta_col = pref_b * ((1j) ** (k1_arr + l1)) * jv(k1_arr + l1, eps * om_l)
        a1_rec_p[idx] = np.sum(np.conj(alpha_col) * b1_p - beta_col * np.conj(b1_m))
        a1_rec_m[idx] = np.sum(np.conj(alpha_col) * b1_m - beta_col * np.conj(b1_p))
    inv_err = float(math.sqrt(float(np.sum(np.abs(a1_rec_p - a1_p) ** 2) + np.sum(np.abs(a1_rec_m - a1_m) ** 2))))

    norm0_sq = float(np.sum(np.abs(a1_p) ** 2) + np.sum(np.abs(a1_m) ** 2))
    normT_sq = float(np.sum(np.abs(b1_p) ** 2) + np.sum(np.abs(b1_m) ** 2))
    w0_orig = math.exp(-0.5 * norm0_sq)
    w0_trans = math.exp(-0.5 * normT_sq)
    norm_rec_sq = float(np.sum(np.abs(a1_rec_p) ** 2) + np.sum(np.abs(a1_rec_m) ** 2))
    wf_trans = math.exp(-0.5 * norm_rec_sq)
    weyl_err = abs(wf_trans - w0_orig)

    print(f"  Symplectic preservation: Omega={Omega_orig:.12f}, Omega(T_f)={Omega_trans:.12f}, diff={symp_err:.2e}")
    print(f"  Exact symplectic inversion ||T_f^{{-1}}(T_f phi1) - phi1|| = {inv_err:.2e}")
    print(
        f"  Weyl expectation preservation: omega_0(W(phi1))={w0_orig:.12e}, "
        f"omega_f(W(T_f phi1))={wf_trans:.12e} (diff={weyl_err:.2e}), "
        f"while omega_0(W(T_f phi1))={w0_trans:.12e} (ratio {w0_trans/w0_orig:.6f})"
    )
    assert symp_err < 1e-13 and inv_err < 1e-13 and weyl_err < 1e-18


def main() -> None:
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
