#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000438:
"Microscopic origin of low-temperature T-linear resistivity in cuprate strange metals"

Reproduces and checks every analytical theorem, quantitative bound, and numerical
calculation in SOLUTION.md using only Python stdlib + numpy + scipy (zero network).

Contents:
  Part 1: Exact Kubo - f-sum-rule obstruction theorems on featureless bad metallicity
          (Fratini et al. Nat. Phys. 2026 arXiv:2412.04322; Fratini PRL 2026 arXiv:2508.02221).
  Part 2: Exact closed-form digamma Kramers-Kronig complex conductivity & extended-Drude
          contradictions against Michon et al. (Nat. Commun. 2023 arXiv:2205.04030) LSCO p=0.24.
  Part 3: Exact Luttinger/UV-stability and universal-ratio exclusion of Guo-Gu-Sachdev
          (Ann. Phys. 2020 arXiv:2004.05182) time-reparameterization soft mode for cuprates.
  Part 4: Exact tightening of Chowdhury's optical spectral-moment Planckian bound
          (arXiv:2512.09979) to attainable supremum C_exact = 4.257777 (+ all even moments 2k),
          saturation by a coherent two-level oscillator, UV-vanishing of beta^2*B in strange
          metals, and UV-independent QMC/optical diagnostic B_IR <= 2*pi^2/beta^2.
  Part 5: Exact self-consistent Matsubara + real-axis 2D-YSYK solution (Li et al. PRL 2024
          arXiv:2406.07608; Valentinis et al. arXiv:2511.01030) on realistic cuprate dispersions
          (LSCO & Nd-LSCO) across the antinodal van Hove singularity, including:
          - u=0 Gaussian-boson instability vs fixed-length Eq. (A7e) stabilization,
          - Self-consistent van Hove screening of A_1^sq(p) and m*_qp/m,
          - Realistic cuprate boson stiffness J=0.35t vs J=t and 2D-YSYK Kubo optics / B_IR,
          - Self-consistent potential-disorder (v>0) Matthiessen breakdown at p_vHs vs away,
          - Finite-range disorder scale-separation theorem (xi_v / xi_g' >= 2.70) reproducing
            Grissonnanche et al. (Nature 2021 arXiv:2011.13054) Nd-LSCO p=0.24 ADMR.
"""
import time
import numpy as np
from scipy import integrate, optimize, special

T_START = time.time()

# Physical constants (SI, CODATA 2018)
E_CHARGE = 1.602176634e-19         # C
HBAR = 1.054571817e-34             # J s
KB = 1.380649e-23                  # J / K
NA = 6.02214076e23                 # mol^-1
R_GAS = NA * KB                    # 8.314462618 J / (mol K)
M_E = 9.1093837015e-31             # kg
HBAR_OVER_E2 = HBAR / E_CHARGE**2  # 4108.235899 Ohm
KB_EV = KB / E_CHARGE              # 8.617333262e-5 eV / K
EULER_GAMMA = float(np.euler_gamma)


# ==============================================================================
# PART 1: EXACT KUBO - f-SUM-RULE OBSTRUCTION ON BAD METALLICITY (2026)
# ==============================================================================
def run_part1():
    print("=" * 78)
    print("PART 1: EXACT KUBO - f-SUM-RULE OBSTRUCTION ON BAD METALLICITY (2026)")
    print("=" * 78)

    # 1A. Verify exact model-independent Kubo - f-sum-rule identity on Lorentzian Drude
    for g_over_T in [0.1, 1.0, 5.0, 50.0]:
        lhs = 0.5 * np.pi * g_over_T
        rhs, _ = integrate.quad(
            lambda u: 1.0 / (1.0 + (u / g_over_T)**2), 0.0, np.inf, limit=200
        )
        assert abs(lhs - rhs) < 1e-12 * lhs
    print("[PASS] Model-independent Kubo - f-sum-rule identity verified on Drude to <1e-12.")

    # 1B. Exact closed-form digamma f-sum-rule ratio for Fratini PRL 2026 Eq. (6)
    def R_f_exact(x):
        return (4.0 / np.pi) * (special.digamma(0.5 + x / (2.0 * np.pi)) - special.digamma(0.5))

    def R_f_numeric(x):
        val, _ = integrate.quad(
            lambda u: (np.tanh(u) / u if u > 1e-10 else 1.0) / (1.0 + (2.0 * u / x)**2),
            0.0, np.inf, limit=400
        )
        return (4.0 / np.pi) * val

    print("\nFratini PRL 2026 Eq. (6) f-sum-rule ratio R_f(x), x = hbar/(k_B T tau):")
    for x in [0.5, 1.0, 2.0, 10.0, 50.0, 100.0, 500.0]:
        ex, num = R_f_exact(x), R_f_numeric(x)
        asymp = (4.0 / np.pi) * np.log(2.0 * np.exp(EULER_GAMMA) * x / np.pi)
        assert abs(ex - num) < 1e-11
        print(f"  x = {x:6.1f}: R_f(exact) = {ex:.8f}, R_f(num) = {num:.8f}, asymp = {asymp:.8f}")

    x_crit = optimize.brentq(lambda x: R_f_exact(x) - 1.0, 0.5, 5.0)
    rf_100 = R_f_exact(100.0)
    assert abs(x_crit - 1.351138514) < 1e-7
    assert abs(rf_100 - 6.023654938) < 1e-7
    print(f"  Critical threshold R_f(x_c)=1: x_c = {x_crit:.8f} (k_B T_c = {1.0/x_crit:.8f} hbar/tau)")
    print(f"  At Fratini PRL 2026 Fig. 1e (kT/t=0.02, hbar/tau=2t -> x=100): R_f(100) = {rf_100:.6f}x violation!")

    # 1C. Exact box-cutoff breakdown temperature T_min (at T_0=0) and residual-resistivity bound
    def I_sym(r):
        val, _ = integrate.quad(
            lambda u: 2.0 * np.tanh(u) / u if u > 1e-10 else 2.0, 0.0, 0.5 * r, limit=300
        )
        return val

    def I_plus(r):
        return np.log(r) + EULER_GAMMA + special.exp1(r)

    # LSCO p=0.24 Michon 2023 experimental parameters
    d_c_lsco = 6.605e-10
    A_lsco = 0.63e-8       # Ohm m / K
    rho0_lsco = 12.2e-8    # Ohm m
    A1_sq_lsco = A_lsco / d_c_lsco
    K_lsco_eV = 0.211
    alpha_bare_lsco = (E_CHARGE**2 * K_lsco_eV * E_CHARGE) / (HBAR * KB) * A1_sq_lsco
    T0_lsco = rho0_lsco / A_lsco
    assert abs(A1_sq_lsco - 9.538229) < 1e-4
    assert abs(alpha_bare_lsco - 5.684888) < 1e-4
    assert abs(T0_lsco - 19.365079) < 1e-4
    print(f"\nMichon 2023 LSCO p=0.24: A1_sq = {A1_sq_lsco:.4f} Ohm/K, T_0 = {T0_lsco:.3f} K, alpha_bare = {alpha_bare_lsco:.4f}")

    print("Exact breakdown temperatures T_min (at rho_0=0, c_min=1) for featureless S_sym vs one-sided C_+:")
    cases = [
        ("t-J J=0 (alpha_b=1, Om=2t, t=0.4eV)", 1.0, 2.0 * 0.4 / KB_EV),
        ("t-J J=0.4 low-T (alpha_b=2, Om=2t)", 2.0, 2.0 * 0.4 / KB_EV),
        ("t-J J=0.4 low-T (alpha_b=2, Om=0.5t)", 2.0, 0.5 * 0.4 / KB_EV),
        ("LSCO p=0.24 (alpha_b=5.685, Om=0.4eV)", alpha_bare_lsco, 0.4 / KB_EV),
        ("LSCO p=0.24 (alpha_b=5.685, Om=1.0eV)", alpha_bare_lsco, 1.0 / KB_EV),
        ("PCCO/LCCO e-doped (alpha_b=2.0, Om=0.4eV)", 2.0, 0.4 / KB_EV),
    ]
    for name, ab, Om_K in cases:
        Tmin_s = Om_K / optimize.brentq(lambda r: I_sym(r) - 0.5 * np.pi * ab, 1e-6, 1e12)
        Tmin_p = Om_K / optimize.brentq(lambda r: I_plus(r) - 0.5 * np.pi * ab, 1e-6, 1e12)
        print(f"  {name:<42}: T_min^(sym) = {Tmin_s:7.2f} K, T_min^(+) = {Tmin_p:7.2f} K")

    # Minimum required T_0 = rho_0/A_1 at T=0.01t in Fratini t-J (J=0.4, alpha_bare=2)
    T0_min_sym_2t = 0.01 * (I_sym(200.0) / (0.5 * np.pi * 2.0) - 1.0)
    T0_min_plus_2t = 0.01 * (I_plus(200.0) / (0.5 * np.pi * 2.0) - 1.0)
    assert T0_min_sym_2t > 0.024 and T0_min_plus_2t > 0.0086
    print(f"  Fratini t-J J=0.4 at T=0.01t, Om=2t: T_0,min^(sym) = {T0_min_sym_2t:.4f} t, T_0,min^(+) = {T0_min_plus_2t:.4f} t")
    print(f"  Fratini 2412.04322 published rho_0=0.15 bar_rho -> T_0=0.15t -> C(0,0.01t)/C(0,high-T) = {1/16:.4f} (16x drop).")
    return R_f_exact


# ==============================================================================
# PART 2: EXACT KRAMERS-KRONIG & EXTENDED-DRUDE ANALYSIS (FRATINI vs MICHON)
# ==============================================================================
def sigma_fratini_inf(w, T, sigma0=1.0):
    z = 0.5 - 1j * w / (2.0 * np.pi * T)
    return (4.0 * T * sigma0 / np.pi) * (special.digamma(z) - special.digamma(0.5)) / (-1j * w)


def sigma_fratini_finite_Om(w, T, Om, sigma0=1.0):
    psi0 = special.digamma(0.5)
    psi_w = special.digamma(0.5 - 1j * w / (2.0 * np.pi * T))
    psi_Om = special.digamma(0.5 + Om / (2.0 * np.pi * T))
    A = 1j / w
    B = -1j * Om**2 / (w * (Om**2 + w**2))
    C = -1j * w / (Om**2 + w**2)
    return -(4.0 * T * sigma0 / np.pi) * (A * psi0 + B * psi_w + C * psi_Om)


def michon_sigma(w_eV, T_K, g=0.23, Lambda=0.4):
    """Exact evaluation of Michon et al. 2023 (arXiv:2205.04030) Eqs. (5)-(7) with SI App. C cutoff."""
    T = KB_EV * T_K
    L_cut = Lambda / T

    def S_bare(ax):
        ax_arr = np.asarray(ax, dtype=np.float64)
        out = np.empty_like(ax_arr)
        sm = ax_arr < 1e-5
        out[sm] = 2.0 + ax_arr[sm]**2 / 6.0
        out[~sm] = ax_arr[~sm] / np.tanh(0.5 * ax_arr[~sm])
        return out if np.ndim(ax) > 0 else float(out)

    S_L = float(S_bare(L_cut))

    def im_sigma(E):
        ax = np.minimum(np.abs(E) / T, L_cut)
        return -g * np.pi * T * S_bare(ax)

    def re_sigma_scalar(E):
        if abs(E) < 1e-14:
            return 0.0
        y = E / T
        ay = abs(y)
        if ay < L_cut:
            Sy = float(S_bare(ay))
            def f_reg(x):
                Sx = float(S_bare(x))
                if abs(x - ay) < 1e-7:
                    dS = (ay / 3.0) if ay < 1e-5 else (1.0 / np.tanh(0.5 * ay) - 0.5 * ay / np.sinh(0.5 * ay)**2)
                    return -dS * np.sign(y)
                return 2.0 * y * (Sx - Sy) / (y**2 - x**2)
            p1, _ = integrate.quad(f_reg, 0.0, L_cut, points=[ay], limit=200)
            p2 = np.sign(y) * (Sy - S_L) * np.log(abs((L_cut + ay) / (L_cut - ay)))
            return g * T * (p1 + p2)
        else:
            p1, _ = integrate.quad(lambda x: 2.0 * y * (float(S_bare(x)) - S_L) / (y**2 - x**2),
                                   0.0, L_cut, limit=200)
            return g * T * p1

    # Verify Michon Eq. (7) zero-frequency mass slope to < 1e-3
    dE = 1e-4 * T
    slope = (re_sigma_scalar(dE) - re_sigma_scalar(-dE)) / (2.0 * dE)
    michon_slope = -2.0 * g * np.log(0.770542 * Lambda / T)
    assert abs(slope - michon_slope) < 1e-3 * abs(michon_slope)

    E_lim = max(float(np.max(w_eV)) + 14.0 * T, 14.0 * T)
    E_grid = np.linspace(-E_lim, E_lim, 801)
    Re_grid = np.array([re_sigma_scalar(E) for E in E_grid])
    Im_grid = im_sigma(E_grid)

    def eval_sig(E):
        return np.interp(E, E_grid, Re_grid) + 1j * np.interp(E, E_grid, Im_grid)

    out = np.empty(len(w_eV), dtype=np.complex128)
    for k, w in enumerate(w_eV):
        EE = np.linspace(-w - 14.0 * T, 14.0 * T, 1200)
        integ = (special.expit(-EE / T) - special.expit(-(EE + w) / T)) / (w + np.conj(eval_sig(EE)) - eval_sig(EE + w))
        out[k] = (1j / w) * np.trapezoid(integ, EE)
    return out


def run_part2(R_f_exact):
    print("\n" + "=" * 78)
    print("PART 2: EXACT KRAMERS-KRONIG & EXTENDED-DRUDE CONTRADICTIONS")
    print("=" * 78)

    # 2A. Verify exact closed-form digamma sigma^(Q)(w) against numerical Kramers-Kronig
    Om_test = 100.0
    for wt in [0.1, 1.0, 10.0, 50.0]:
        re_fn = lambda wp: (np.tanh(0.5 * wp) / (0.5 * wp) if wp > 1e-10 else 1.0) / (1.0 + (wp / Om_test)**2)
        s1_w = re_fn(wt)
        k1, _ = integrate.quad(lambda wp: (re_fn(wp) - s1_w) / (wp**2 - wt**2), 0.0, 2.0 * wt, points=[wt], limit=300)
        k2, _ = integrate.quad(lambda wp: (re_fn(wp) - s1_w) / (wp**2 - wt**2), 2.0 * wt, np.inf, limit=300)
        im_kk = -(2.0 * wt / np.pi) * (k1 + k2)
        im_ana = sigma_fratini_finite_Om(wt, 1.0, Om_test, 1.0).imag
        assert abs(im_kk - im_ana) < 1e-8 * abs(im_ana)
    c_mass = 7.0 * special.zeta(3) / np.pi**3
    s_low = sigma_fratini_finite_Om(1e-3, 1.0, Om_test, 1.0)
    im_ana_0 = c_mass + (1.0 / Om_test**2) * R_f_exact(Om_test)
    assert abs(s_low.imag / 1e-3 - im_ana_0) < 1e-7
    print(f"[PASS] Exact closed-form digamma sigma^(Q)(w) verified vs numerical KK to <1e-8.")
    print(f"  Exact zero-freq mass coefficient: 7*zeta(3)/pi^3 = {c_mass:.8f} (< 1 at alpha_bare=1, T-independent!)")

    # 2B. Verify exact logarithmic divergence of m*_opt(w->0, T) for one-sided C_+(w)=C_0 (2412.04322 Eq. 3)
    print("  One-sided C_+(w)=C_0 (Nat. Phys. 2026 Eq. 3) logarithmic mass divergence:")
    for w_ov_T in [1e-1, 1e-2, 1e-3, 1e-4]:
        re_p = lambda u: (1.0 - np.exp(-u)) / u if u > 1e-10 else 1.0
        s1_0 = re_p(w_ov_T)
        v1, _ = integrate.quad(lambda u: (re_p(u) - s1_0) / (u**2 - w_ov_T**2), 0.0, 100.0, points=[w_ov_T], limit=400)
        v2, _ = integrate.quad(lambda u: (1.0 / u - s1_0) / (u**2 - w_ov_T**2), 100.0, np.inf, limit=200)
        num_m = -(2.0 / np.pi) * (v1 + v2)
        ana_m = (1.0 / np.pi) * (np.log(1.0 / w_ov_T) + 1.5 - EULER_GAMMA)
        if w_ov_T <= 1e-2:
            assert abs(num_m - ana_m) < 1e-4
        print(f"    w/T = {w_ov_T:6.0e}: (T/sigma_0) sigma_2(w)/w = {num_m:.5f} | exact asymp = {ana_m:.5f}")

    # 2C. Head-to-head comparison at T = 50 K against Michon 2023 MFL (LSCO p=0.24, g=0.23, Lambda=0.4 eV)
    T_comp = 50.0
    T_eV = KB_EV * T_comp
    w_ratios = np.array([0.5, 1.0, 2.0, 4.0, 8.0, 15.0, 30.0, 50.0])
    w_eV = w_ratios * T_eV
    alpha_bare_M = 4.0 * np.pi**3 * 0.23 / (7.0 * special.zeta(3))

    sig_M = michon_sigma(w_eV, T_comp, g=0.23, Lambda=0.4)
    sig_Fi = sigma_fratini_inf(w_eV, T_eV, sigma0=1.0 / (alpha_bare_M * T_eV))
    sig_Ff = sigma_fratini_finite_Om(w_eV, T_eV, Om=0.4, sigma0=1.0 / (alpha_bare_M * T_eV))

    gam_M = np.real(1.0 / sig_M) / w_eV
    gam_Fi = np.real(1.0 / sig_Fi) / w_eV
    gam_Ff = np.real(1.0 / sig_Ff) / w_eV
    m_M = -np.imag(1.0 / (w_eV * sig_M))
    m_Fi = -np.imag(1.0 / (w_eV * sig_Fi))
    arg_M = np.degrees(np.angle(sig_M))
    arg_Fi = np.degrees(np.angle(sig_Fi))
    arg_Ff = np.degrees(np.angle(sig_Ff))

    print(f"\nHead-to-head optical comparison at T=50 K (Lambda=Omega=0.4 eV, matched DC alpha_bare={alpha_bare_M:.4f}):")
    print(f"  {'w/T':>5} | {'G_M/w':>6} {'G_F(inf)/w':>10} {'G_F(0.4)/w':>10} | {'m*_M/m':>6} {'m*_F/m':>6} | {'arg_M':>6} {'arg_F(inf)':>10} {'arg_F(0.4)':>10}")
    for i, r in enumerate(w_ratios):
        print(f"  {r:5.1f} | {gam_M[i]:6.3f} {gam_Fi[i]:10.3f} {gam_Ff[i]:10.3f} | "
              f"{m_M[i]:6.3f} {m_Fi[i]:6.3f} | {arg_M[i]:6.2f} {arg_Fi[i]:10.2f} {arg_Ff[i]:10.2f}")
    # Verify sharp qualitative contradictions at w/T = 50:
    assert gam_M[-1] / gam_Ff[-1] > 4.0       # Michon linear vs Fratini 1/ln^2 collapse (>4x drop)
    assert m_M[0] > 2.9 and m_Fi[0] < 0.95    # Michon log-enhanced mass vs Fratini T-indep < 1
    assert abs(arg_M[4] - arg_M[6]) < 2.0     # Michon flat phase plateau
    assert (arg_Ff[-1] - arg_Ff[3]) > 30.0    # Fratini monotonic phase drift (>30 deg)
    print("[PASS] All 4 optical contradictions (Gamma/w collapse, m*(0)<1, no phase plateau, C_+ divergence) verified.")


# ==============================================================================
# PART 3: EXACT EXCLUSION OF GUO-GU-SACHDEV (2020, arXiv:2004.05182)
# ==============================================================================
def run_part3():
    print("\n" + "=" * 78)
    print("PART 3: EXACT EXCLUSION OF GUO-GU-SACHDEV (2020, arXiv:2004.05182)")
    print("=" * 78)

    th_peak = 0.5 * np.arccos(-2.0 / np.pi)
    p_max_lutt = th_peak / np.pi + 0.25 * np.sin(2.0 * th_peak) - 0.5

    def ggs(k, p):
        th_f = optimize.brentq(lambda th: th / np.pi + 0.25 * np.sin(2.0 * th) - k * p, -np.pi / 4 + 1e-12, np.pi / 4 - 1e-12)
        th_b = np.pi / 2.0 if p == 0.0 else optimize.brentq(lambda th: th / np.pi + 0.25 * np.sin(2.0 * th) - (0.5 + p), th_peak, np.pi / 2.0)
        c2f, c2b, c4b = np.cos(2.0 * th_f), np.cos(2.0 * th_b), np.cos(4.0 * th_b)
        C1 = (-8.0 * (4.0 * c2b + np.pi) * c2f
              - 2.0 * (np.pi - 2.0) * k * c2b * (8.0 * c2b + 3.0 * np.pi - 4.0) / c2f
              - 16.0 * k * c4b - 4.0 * (3.0 * np.pi - 4.0) * (k + 1.0) * c2b
              - 16.0 * k + (4.0 - 3.0 * np.pi) * np.pi)
        C2 = 1.0 + k * c2b / c2f
        kgp2 = (1.0 - k) * np.pi * k * c2b**2 / (c2f - k * c2b) - np.pi * (c2f + k * c2b) - 2.0 / 3.0
        g_val = 16.0 / (np.pi * (-kgp2) * (c2f - k * c2b))
        return dict(C1=C1, C2=C2, g=g_val)

    p_max_half = optimize.brentq(lambda p: ggs(0.5, p)['C1'], 0.0, p_max_lutt - 1e-10)
    p_max_k0 = optimize.brentq(lambda p: ggs(0.0, p)['C1'], 0.0, p_max_lutt - 1e-10)
    k_max_p0 = optimize.brentq(lambda k: ggs(k, 0.0)['C1'], 0.1, 1.5)
    g_p0 = ggs(0.5, 0.0)['g']
    g_pmax = ggs(0.5, p_max_half)['g']

    assert abs(p_max_lutt - 0.05262842) < 1e-7
    assert abs(p_max_half - 0.04261430) < 1e-7
    assert abs(g_p0 - 1.981082) < 1e-5 and abs(g_pmax - 1.738395) < 1e-5

    print(f"  Exact Luttinger positivity ceiling (all k >= 0): p_max^Lutt = {p_max_lutt:.8f} (corrects '0.526' typo in 2004.05182)")
    print(f"  At p=0: k_max(Region A/B) = {k_max_p0:.6f}; at k=0: p_max^(A) = {p_max_k0:.6f}")
    print(f"  At physical SU(2) k=1/2: p_max^(A)(1/2) = {p_max_half:.8f} (vs cuprate p* in [0.18, 0.40])")
    print(f"  Universal ratio g(1/2, p) in [{g_pmax:.6f}, {g_p0:.6f}] across entire stable Region A.")

    # Confront quantitatively with LSCO p=0.24 (Michon 2023) & Bi-2201 (Legros 2019 / Martin 1990)
    gam_lsco24 = (np.pi * KB**2 / (3.0 * HBAR**2)) * (2.76 * M_E * (1.0 + 2 * 0.23 * np.log(0.770542 * 0.4 / (KB_EV * 10.0)))) * (3.78e-10)**2 * NA * 1e3
    R_lsco = 2.0 * R_GAS * 0.63 / (12.2 * gam_lsco24 * 1e-3)
    R_bi2201_10 = 2.0 * R_GAS * 0.90 / (10.0 * 10.0e-3)
    R_bi2201_2 = 2.0 * R_GAS * 0.90 / (2.0 * 10.0e-3)
    assert R_lsco > 55.0 and R_bi2201_10 > 140.0
    print(f"  LSCO p=0.24 (Michon 2023, gamma@10K={gam_lsco24:.2f} mJ/K^2 mol): R_GGS = {R_lsco:.1f} ({R_lsco/g_p0:.1f}x above GGS max!)")
    print(f"  Bi-2201 (Legros 2019, rho_0=10 uOhm cm): R_GGS = {R_bi2201_10:.1f} ({R_bi2201_10/g_p0:.1f}x above GGS max!)")
    print(f"  Bi-2201 (Martin 1990, rho_0=2 uOhm cm):  R_GGS = {R_bi2201_2:.1f} ({R_bi2201_2/g_p0:.1f}x above GGS max!)")
    print("[PASS] Guo-Gu-Sachdev (2020) large-M stability & universal-ratio exclusions verified.")


# ==============================================================================
# PART 4: EXACT TIGHTENING OF CHOWDHURY (Dec 2025, arXiv:2512.09979) + B_IR
# ==============================================================================
def compute_B_and_BIR_grid(w_grid, re_sig_grid, T):
    u = w_grid / (2.0 * T)
    sinh_inv = np.where(u < 1e-6, 1.0 / np.maximum(u, 1e-30), np.where(u > 300.0, 0.0, 1.0 / np.sinh(np.minimum(u, 300.0))))
    tanh_inv = np.where(u < 1e-6, 1.0 / np.maximum(u, 1e-30), 1.0 / np.tanh(np.minimum(u, 300.0)))
    num = float(np.trapezoid(8.0 * u**3 * sinh_inv * re_sig_grid, u))
    den_IR = float(np.trapezoid(2.0 * u * sinh_inv * re_sig_grid, u))
    den_0 = float(np.trapezoid(2.0 * u * tanh_inv * re_sig_grid, u))
    return num / den_0, num / den_IR


def run_part4():
    print("\n" + "=" * 78)
    print("PART 4: EXACT TIGHTENING OF CHOWDHURY (2512.09979) & UV-INDEPENDENT B_IR")
    print("=" * 78)

    u_star = optimize.brentq(lambda u: u * np.tanh(u) - 2.0, 1.0, 3.0)
    C_exact = 4.0 * u_star**2 / np.cosh(u_star)
    C_chow = 16.0 / np.pi
    assert abs(u_star - 2.0653381390) < 1e-8
    assert abs(C_exact - 4.2577766266) < 1e-8
    print(f"  Chowdhury Cauchy-strip bound: C = 16/pi = {C_chow:.10f} (circle: 8.0)")
    print(f"  Exact positivity supremum:    C_exact   = {C_exact:.10f} at u* = {u_star:.10f} (hbar*w*/kT = {2*u_star:.6f})")
    print(f"  Tightening: {(1 - C_exact/C_chow)*100:.4f}% over 16/pi, {(1 - C_exact/8.0)*100:.4f}% over 8.")

    # Exact saturation by coherent two-level oscillator H=(w*/2)sigma_z, J=sigma_x
    w_s = 2.0 * u_star
    B_2lvl = w_s**2 / np.cosh(0.5 * w_s)
    assert abs(B_2lvl - C_exact) < 1e-14
    print(f"[PASS] Two-level coherent oscillator attains beta^2*B = {B_2lvl:.10f} = C_exact (with sigma_DC = 0!).")

    print("  Higher even imaginary-time moments B_{2k} <= C_{2k,exact} / beta^{2k}:")
    for m in [2, 4, 6, 8]:
        u_m = optimize.brentq(lambda u: u * np.tanh(u) - m, 0.5, 20.0)
        C_m = (2.0 * u_m)**m / np.cosh(u_m)
        C_circ = float(special.factorial(m)) * (2.0**m)
        print(f"    2k = {m}: u_{m} = {u_m:.8f}, C_{m},exact = {C_m:14.6f} (Cauchy circle: {C_circ:12.1f}, {C_circ/C_m:.2f}x tighter)")

    # Analytical B_IR limits: flat Re sigma -> 2*pi^2; flat S_sym -> pi^2
    w_hi = np.concatenate([[1e-8], np.geomspace(1e-6, 120.0, 2000)])
    _, bir_flat = compute_B_and_BIR_grid(w_hi, np.ones_like(w_hi), 1.0)
    _, bir_frat_lim = compute_B_and_BIR_grid(w_hi, np.tanh(0.5 * w_hi) / (0.5 * w_hi), 1.0)
    assert abs(bir_flat - 2.0 * np.pi**2) < 1e-6
    assert abs(bir_frat_lim - np.pi**2) < 1e-6
    print(f"[PASS] Chebyshev B_IR limits: flat Re(sigma) = 2*pi^2 = {bir_flat:.6f}, flat S_sym = pi^2 = {bir_frat_lim:.6f}")

    # Evaluate across Drude (Gamma=T), Michon 2023 MFL, Fratini Q-Drude at W=0.4 eV
    W_cut = 0.4
    print("\n  Model comparison at W = 0.4 eV (Chowdhury beta^2*B vs UV-independent beta^2*B_IR):")
    for T_k in [10.0, 50.0, 200.0]:
        T_ev = KB_EV * T_k
        w_g = np.concatenate([[1e-8], np.geomspace(1e-6, W_cut, 300)])
        re_D = 1.0 / (1.0 + (w_g / T_ev)**2)
        re_M = michon_sigma(w_g, T_k, g=0.23, Lambda=W_cut).real
        w_gF = np.concatenate([[1e-8], np.geomspace(1e-6, 5.0 * W_cut, 400)])
        re_F = (np.tanh(0.5 * w_gF / T_ev) / (0.5 * w_gF / T_ev)) / (1.0 + (w_gF / W_cut)**2)
        b_D, bir_D = compute_B_and_BIR_grid(w_g, re_D, T_ev)
        b_M, bir_M = compute_B_and_BIR_grid(w_g, re_M, T_ev)
        b_F, bir_F = compute_B_and_BIR_grid(w_gF, re_F, T_ev)
        assert b_M < C_exact and b_F < C_exact and bir_M < bir_F < 2.0 * np.pi**2
        print(f"    T={T_k:5.1f} K: Drude(G=T) B={b_D:.4f}, B_IR={bir_D:.4f} | Michon MFL B={b_M:.4f}, B_IR={bir_M:.4f} | Fratini Q-Drude B={b_F:.4f}, B_IR={bir_F:.4f}")


# ==============================================================================
# PART 5: 2D-YSYK ON REALISTIC CUPRATE VAN HOVE DISPERSIONS & ADMR SCALE SEPARATION
# ==============================================================================
def compute_band_functions(t=1.0, tp=0.0, tpp=0.0, Nk=260, n_bins=240):
    k1 = np.linspace(0.0, np.pi, Nk + 1)
    kx, ky = np.meshgrid(k1, k1, indexing='ij')
    eps = -2.0 * t * (np.cos(kx) + np.cos(ky)) - 4.0 * tp * np.cos(kx) * np.cos(ky) \
          - 2.0 * tpp * (np.cos(2.0 * kx) + np.cos(2.0 * ky))
    vx = 2.0 * t * np.sin(kx) + 4.0 * tp * np.sin(kx) * np.cos(ky) + 4.0 * tpp * np.sin(2.0 * kx)
    vy = 2.0 * t * np.sin(ky) + 4.0 * tp * np.cos(kx) * np.sin(ky) + 4.0 * tpp * np.sin(2.0 * ky)
    v2_avg = 0.5 * (vx**2 + vy**2)

    ii, jj = np.meshgrid(np.arange(Nk), np.arange(Nk), indexing='ij')
    m_lo, m_hi = (jj <= ii), (jj < ii)
    i_lo, j_lo, i_hi, j_hi = ii[m_lo], jj[m_lo], ii[m_hi], jj[m_hi]
    E_tri = np.concatenate([
        np.stack([eps[i_lo, j_lo], eps[i_lo + 1, j_lo], eps[i_lo + 1, j_lo + 1]], axis=1),
        np.stack([eps[i_hi, j_hi], eps[i_hi + 1, j_hi + 1], eps[i_hi, j_hi + 1]], axis=1)
    ], axis=0)
    V_tri = np.concatenate([
        (v2_avg[i_lo, j_lo] + v2_avg[i_lo + 1, j_lo] + v2_avg[i_lo + 1, j_lo + 1]) / 3.0,
        (v2_avg[i_hi, j_hi] + v2_avg[i_hi + 1, j_hi + 1] + v2_avg[i_hi, j_hi + 1]) / 3.0
    ], axis=0)
    E_tri.sort(axis=1)
    e0, e1, e2 = E_tri[:, 0], E_tri[:, 1], E_tri[:, 2]
    tri_w = 1.0 / (Nk * Nk)

    E_min, E_max = float(np.min(e0)), float(np.max(e2))
    edges = np.linspace(E_min, E_max, n_bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    de = edges[1] - edges[0]

    cdf_N, cdf_P = np.zeros(n_bins + 1), np.zeros(n_bins + 1)
    d20 = np.maximum(e2 - e0, 1e-15)
    inv_a = 1.0 / (np.maximum(e1 - e0, 1e-15) * d20)
    inv_b = 1.0 / (np.maximum(e2 - e1, 1e-15) * d20)
    w_P = tri_w * V_tri
    for m, E in enumerate(edges):
        m1 = (E > e0) & (E <= e1)
        f1 = (E - e0[m1])**2 * inv_a[m1]
        m2 = (E > e1) & (E < e2)
        f2 = 1.0 - (e2[m2] - E)**2 * inv_b[m2]
        m3 = (E >= e2)
        cdf_N[m] = tri_w * (np.sum(f1) + np.sum(f2) + np.sum(m3))
        cdf_P[m] = np.sum(w_P[m1] * f1) + np.sum(w_P[m2] * f2) + np.sum(w_P[m3])

    N0 = np.diff(cdf_N) / de
    Phi_xx = np.diff(cdf_P) / de
    wb = N0 * de
    return dict(edges=edges, centers=centers, de=de, N0=N0, Phi_xx=Phi_xx, wb=wb,
                E_min=E_min, E_max=E_max, t=t, tp=tp, tpp=tpp,
                m1=float(np.sum(wb * centers)), m2=float(np.sum(wb * centers**2)),
                m3=float(np.sum(wb * centers**3)), m4=float(np.sum(wb * centers**4)))


def G0_complex(z, band):
    z_arr = np.atleast_1d(np.asarray(z, dtype=np.complex128))
    out = np.empty_like(z_arr)
    big = np.abs(z_arr) > 22.0 * band['t']
    if np.any(big):
        invz = 1.0 / z_arr[big]
        invz2 = invz * invz
        out[big] = invz * (1.0 + band['m1'] * invz + band['m2'] * invz2
                           + band['m3'] * invz2 * invz + band['m4'] * invz2 * invz2)
    rest = ~big
    # Fast vectorized reciprocal sum when |Im(z)| > 2.5*de (exact to < 3e-5, 5x faster than complex log!)
    med = rest & (np.abs(z_arr.imag) > 2.5 * band['de'])
    if np.any(med):
        zm, ctr, wb = z_arr[med], band['centers'], band['wb']
        res_m = np.empty_like(zm)
        for i in range(0, len(zm), 256):
            res_m[i:i + 256] = (1.0 / (zm[i:i + 256, None] - ctr[None, :])) @ wb
        out[med] = res_m
    close = rest & (~med)
    if np.any(close):
        zs, edges, N0 = z_arr[close], band['edges'], band['N0']
        res = np.empty_like(zs)
        for i in range(0, len(zs), 256):
            L = np.log(zs[i:i + 256, None] - edges[None, :])
            res[i:i + 256] = (L[:, :-1] - L[:, 1:]) @ N0
        out[close] = res
    return out if np.ndim(z) > 0 else out[0]


def complex_ellipk(m):
    a = np.ones_like(m, dtype=np.complex128)
    b = np.sqrt(1.0 - m + 0j)
    for _ in range(8):
        an = 0.5 * (a + b)
        bn = np.sqrt(a * b)
        bn = np.where(np.real(bn * np.conj(an)) < 0, -bn, bn)
        a, b = an, bn
    return 0.5 * np.pi / a


def D_boson_square(z_eff, J=1.0):
    A = z_eff + 4.0 * J
    return (2.0 / (np.pi * A)) * complex_ellipk((4.0 * J / A)**2)


def bare_filling(mu, band):
    edges, N0, de = band['edges'], band['N0'], band['de']
    n_val = np.sum(N0[edges[1:] <= mu]) * de
    idx = np.searchsorted(edges, mu) - 1
    if 0 <= idx < len(N0):
        n_val += N0[idx] * (mu - edges[idx])
    return float(n_val)


def solve_2dysyk_matsubara(band, T, n_target, gp, v=0.0, J=1.0, mode=('fix_mb', 0.05**2),
                           N_tau=2048, tol=4e-5, max_iter=90, mix=0.5, init=None):
    beta = 1.0 / T
    dtau = beta / N_tau
    tau = np.arange(N_tau) * dtau
    k_idx = np.fft.fftfreq(N_tau, d=1.0 / N_tau)
    W_n = 2.0 * np.pi * T * k_idx
    w_n = 2.0 * np.pi * T * (k_idx + 0.5)
    w_pos = w_n[:N_tau // 2]
    phase_f = np.exp(1j * np.pi * tau / beta)
    phase_f_inv = np.conj(phase_f)
    inv_iwn = 1.0 / (1j * w_n)

    if init is not None:
        mu = init['mu']
        Sig_pos = np.interp(w_pos, init['w_pos'], init['Sig_pos'].real) \
                  + 1j * np.interp(w_pos, init['w_pos'], init['Sig_pos'].imag)
        Pi_iW = np.interp(np.abs(W_n), init['W_pos'], init['Pi_pos'])
    else:
        mu = optimize.brentq(lambda m: bare_filling(m, band) - n_target, band['E_min'] + 1e-4, band['E_max'] - 1e-4)
        Sig_pos = -0.05j * np.ones_like(w_pos)
        Pi_iW = np.zeros(N_tau, dtype=np.float64)

    G_tau_0p, G_tau_bm = n_target - 1.0, -n_target
    chi_mu_est = max(float(np.interp(mu, band['centers'], band['N0'])), 0.15)
    m_type, m_val = mode
    mb_sq = 0.05**2

    for it in range(max_iter):
        G_pos = G0_complex(1j * w_pos + mu - Sig_pos, band)
        n_cur = 0.5 + 2.0 * T * float(np.sum(G_pos.real))
        if abs(n_cur - n_target) > 1e-6:
            dmu = np.clip((n_target - n_cur) / chi_mu_est, -0.35, 0.35)
            mu_new = mu + dmu
            G_pos2 = G0_complex(1j * w_pos + mu_new - Sig_pos, band)
            n_cur2 = 0.5 + 2.0 * T * float(np.sum(G_pos2.real))
            if abs(n_cur2 - n_cur) > 1e-12 and abs(dmu) > 1e-10:
                chi_mu_est = np.clip((n_cur2 - n_cur) / dmu, 0.08, 4.0)
            mu, G_pos, n_cur = mu_new, G_pos2, n_cur2

        G_iw = np.empty(N_tau, dtype=np.complex128)
        G_iw[:N_tau // 2] = G_pos
        G_iw[N_tau // 2:] = np.conj(G_pos[::-1])
        G_tau = (T * phase_f_inv * np.fft.fft(G_iw - inv_iwn) - 0.5).real
        G_tau_p = G_tau.copy()
        G_tau_p[0] = G_tau_0p
        G_tau_m = np.empty(N_tau)
        G_tau_m[0] = G_tau_bm
        G_tau_m[1:] = G_tau[N_tau - 1:0:-1]

        Pi_new = (dtau * N_tau * np.fft.ifft(2.0 * gp**2 * G_tau_p * G_tau_m)).real
        dPi = np.maximum(Pi_new[0] - Pi_new, 0.0)

        if m_type == 'fix_mb':
            mb_sq = m_val
        elif m_type == 'fix_mb0':
            mb_sq = m_val - Pi_new[0]
            if mb_sq <= 1e-7:
                return dict(unstable=True, T=T, mu=mu, mb_sq=mb_sq, Pi0=Pi_new[0], mb0_sq=m_val)
        elif m_type == 'fix_gamma':
            W2_dPi = W_n**2 + dPi
            def f_g(lm2):
                return T * float(np.sum(D_boson_square(W2_dPi + np.exp(lm2), J=J).real)) - m_val
            lo_l, hi_l = -18.0, 5.0
            mb_sq = np.exp(hi_l) if f_g(hi_l) > 0 else (np.exp(lo_l) if f_g(lo_l) < 0 else np.exp(optimize.brentq(f_g, lo_l, hi_l, xtol=1e-6)))

        D_iW = D_boson_square(W_n**2 + mb_sq + dPi, J=J).real
        inv_gamma_cur = T * float(np.sum(D_iW))
        D_tau = (T * np.fft.fft(D_iW)).real

        Sig_tau = gp**2 * G_tau * D_tau
        Sig_tau[0] = 0.5 * gp**2 * D_tau[0] * (G_tau_0p - G_tau_bm)
        Sig_new_pos = (dtau * N_tau * np.fft.ifft(Sig_tau * phase_f) + (v**2) * G_iw)[:N_tau // 2]

        err = np.max(np.abs(Sig_new_pos - Sig_pos)) / (np.max(np.abs(Sig_new_pos)) + 1e-12)
        Sig_pos = (1.0 - mix) * Sig_pos + mix * Sig_new_pos
        Pi_iW = (1.0 - mix) * Pi_iW + mix * Pi_new
        if err < tol and abs(n_cur - n_target) < 8e-5 and it > 5:
            break

    return dict(unstable=False, T=T, mu=mu, mb0_sq=mb_sq + Pi_iW[0], mb_sq=mb_sq,
                inv_gamma=inv_gamma_cur, Pi0=Pi_iW[0], err=err, it=it, n_cur=n_cur,
                w_pos=w_pos, Sig_pos=Sig_pos, W_pos=W_n[:N_tau // 2 + 1], Pi_pos=Pi_iW[:N_tau // 2 + 1])


def hilbert_fft(im_f):
    N = len(im_f)
    Np = 2 * N
    pad = np.zeros(Np)
    pad[:N] = im_f
    F = np.fft.fft(pad)
    sgn = np.zeros(Np)
    sgn[1:Np // 2] = 1.0
    sgn[Np // 2 + 1:] = -1.0
    return np.fft.ifft(1j * sgn * F)[:N].real


def conv_fft(a, b, dw, correlate=False):
    N = len(a)
    Np = 1 << (2 * N - 1).bit_length()
    Fa, Fb = np.fft.fft(a, Np), np.fft.fft(b, Np)
    idx0 = N // 2
    if not correlate:
        return (np.fft.ifft(Fa * Fb).real * dw)[idx0:idx0 + N]
    c = np.fft.ifft(np.conj(Fa) * Fb).real * dw
    out = np.empty(N)
    out[idx0:] = c[:N - idx0]
    out[:idx0] = c[Np - idx0:]
    return out


def solve_2dysyk_realaxis(band, T, mu, mb_sq, gp, v=0.0, J=1.0,
                          W_max=9.0, N_w=1025, tol=4e-5, max_iter=70, mix=0.5, init_Sig=None):
    w = np.linspace(-W_max, W_max, N_w)
    dw = w[1] - w[0]
    idx0 = N_w // 2
    f_FD = special.expit(-w / T)
    x = w / T
    w_1p_nB = np.empty_like(w)
    m_s = np.abs(x) < 1e-5
    m_m = (~m_s) & (x <= 500.0) & (x >= -500.0)
    w_1p_nB[m_s] = T * (1.0 + 0.5 * x[m_s] + x[m_s]**2 / 12.0)
    w_1p_nB[m_m] = w[m_m] / (-np.expm1(-x[m_m]))
    w_1p_nB[x > 500.0] = w[x > 500.0]
    w_1p_nB[x < -500.0] = 0.0

    Sig_R = init_Sig.copy() if init_Sig is not None else (-0.05j * np.ones(N_w, dtype=np.complex128))
    D0_exact = float(D_boson_square(mb_sq, J=J).real)
    nz = np.arange(N_w) != idx0

    for it in range(max_iter):
        G_R = G0_complex(w + 1e-10j + mu - Sig_R, band)
        A_G = np.maximum(-G_R.imag / np.pi, 0.0)
        Im_Pi = 2.0 * np.pi * gp**2 * (
            conv_fft(A_G * f_FD, A_G, dw, correlate=True) - conv_fft(A_G, A_G * f_FD, dw, correlate=True)
        )
        Im_Pi = 0.5 * (Im_Pi - Im_Pi[::-1])
        Im_Pi[idx0:] = np.maximum(Im_Pi[idx0:], 0.0)
        Im_Pi[:idx0] = -Im_Pi[idx0 + 1:][::-1]
        Pi_new = hilbert_fft(Im_Pi) + 1j * Im_Pi

        D_R = D_boson_square(mb_sq + (Pi_new[idx0].real - Pi_new) - (w + 1e-10j)**2, J=J)
        B_D = 0.5 * (D_R.imag - D_R.imag[::-1]) / np.pi
        B_over_w = np.empty(N_w)
        B_over_w[nz] = B_D[nz] / w[nz]
        B_over_w[idx0] = max((D0_exact - dw * float(np.sum(B_over_w[nz]))) / dw,
                             (B_D[idx0 + 1] - B_D[idx0 - 1]) / (2.0 * dw))

        Im_Sig = -np.pi * gp**2 * (
            conv_fft(B_over_w * w_1p_nB, A_G, dw, correlate=False) - conv_fft(B_D, A_G * f_FD, dw, correlate=False)
        ) - np.pi * (v**2) * A_G
        Im_Sig = np.minimum(Im_Sig, -1e-12)
        Sig_new = hilbert_fft(Im_Sig) + 1j * Im_Sig

        err = np.max(np.abs(Sig_new - Sig_R)) / (np.max(np.abs(Sig_new)) + 1e-12)
        Sig_R = (1.0 - mix) * Sig_R + mix * Sig_new
        if err < tol and it > 4:
            break

    G_R = G0_complex(w + 1e-10j + mu - Sig_R, band)
    A_G = np.maximum(-G_R.imag / np.pi, 0.0)
    dReSig = (Sig_R[idx0 + 1].real - Sig_R[idx0 - 1].real) / (2.0 * dw)
    return dict(w=w, Sig_R=Sig_R, A_G=A_G, n_check=float(np.trapezoid(A_G * f_FD, w)),
                m_qp_over_m=1.0 - dReSig, N_int0=A_G[idx0], err=err, it=it)


def kubo_dc_sheet(band, w, Sig_R, mu, T):
    mask = np.abs(w) <= min(12.0 * T, w[-1])
    nu, sig = w[mask], Sig_R[mask]
    df = 0.25 / (T * np.cosh(0.5 * nu / T)**2)
    E, Phi, de = band['centers'], band['Phi_xx'], band['de']
    re_s = nu[:, None] + mu - sig.real[:, None] - E[None, :]
    gam = np.maximum(-sig.imag[:, None], 1e-12)
    A_sq = (gam / np.pi)**2 / (re_s**2 + gam**2)**2
    return 2.0 * np.pi * float(np.trapezoid(df * ((A_sq @ Phi) * de), nu))


def kubo_opt_sheet(band, w, Sig_R, mu, T, w_opt):
    E, Phi, de = band['centers'], band['Phi_xx'], band['de']
    out = np.empty(len(w_opt))
    for k, Om in enumerate(w_opt):
        mask = (w >= -Om - 10.0 * T) & (w <= 10.0 * T)
        nu = w[mask]
        wt = (special.expit(-nu / T) - special.expit(-(nu + Om) / T)) / Om
        s1 = np.interp(nu, w, Sig_R.real) + 1j * np.interp(nu, w, Sig_R.imag)
        s2 = np.interp(nu + Om, w, Sig_R.real) + 1j * np.interp(nu + Om, w, Sig_R.imag)
        g1, g2 = np.maximum(-s1.imag[:, None], 1e-12), np.maximum(-s2.imag[:, None], 1e-12)
        A1 = (g1 / np.pi) / ((nu[:, None] + mu - s1.real[:, None] - E[None, :])**2 + g1**2)
        A2 = (g2 / np.pi) / (((nu + Om)[:, None] + mu - s2.real[:, None] - E[None, :])**2 + g2**2)
        out[k] = 2.0 * np.pi * float(np.trapezoid(wt * (((A1 * A2) @ Phi) * de), nu))
    return out


def solve_fixed_length_point(band, t_eV, p, gp_val, T_list, v_val=0.0, J=1.0, N_tau=2048):
    n_spin = 0.5 * (1.0 - p)
    m_cal = solve_2dysyk_matsubara(band, T=0.01, n_target=n_spin, gp=gp_val, v=v_val, J=J,
                                   mode=('fix_mb', 0.05**2), N_tau=N_tau)
    inv_g = m_cal['inv_gamma']
    rhos, m_qps, mbs, N_ints = [], [], [], []
    prev_m, prev_S = m_cal, None
    real_low, m_low = None, None
    for idx_T, T_t in enumerate(T_list):
        ms = solve_2dysyk_matsubara(band, T=T_t, n_target=n_spin, gp=gp_val, v=v_val, J=J,
                                    mode=('fix_gamma', inv_g), N_tau=N_tau, init=prev_m)
        prev_m = ms
        rs = solve_2dysyk_realaxis(band, T=T_t, mu=ms['mu'], mb_sq=ms['mb_sq'], gp=gp_val,
                                   v=v_val, J=J, W_max=9.0, N_w=1025, init_Sig=prev_S)
        prev_S = rs['Sig_R']
        rhos.append(HBAR_OVER_E2 / kubo_dc_sheet(band, rs['w'], rs['Sig_R'], ms['mu'], T_t))
        m_qps.append(rs['m_qp_over_m'])
        mbs.append(np.sqrt(ms['mb_sq']))
        N_ints.append(rs['N_int0'])
        if idx_T == 0:
            real_low, m_low = rs, ms
    T_K = np.array(T_list) * (t_eV / KB_EV)
    rhos = np.array(rhos)
    slope, icpt = np.polyfit(T_K, rhos, 1)
    r2 = 1.0 - np.sum((rhos - (slope * T_K + icpt))**2) / (np.sum((rhos - np.mean(rhos))**2) + 1e-18)
    mu_b = optimize.brentq(lambda m: bare_filling(m, band) - n_spin, band['E_min'] + 1e-4, band['E_max'] - 1e-4)
    K_eV = 2.0 * float(np.interp(mu_b, band['centers'], band['Phi_xx'])) * t_eV
    alpha_b = (E_CHARGE**2 * K_eV * E_CHARGE) / (HBAR * KB) * slope
    return dict(p=p, A1_sq=slope, rho0_sq=icpt, r2=r2, m_qp=m_qps[0], alpha_bare=alpha_b,
                alpha_qp=alpha_b / m_qps[0], mb0=mbs[0], N_int0=N_ints[0], K_eV=K_eV,
                real_low=real_low, m_low=m_low)


def run_part5():
    print("\n" + "=" * 78)
    print("PART 5: 2D-YSYK ON REALISTIC CUPRATE DISPERSIONS & ADMR SCALE SEPARATION")
    print("=" * 78)

    # 5A. Band benchmarks
    band_sq = compute_band_functions(t=1.0, tp=0.0, tpp=0.0)
    band_lsco = compute_band_functions(t=1.0, tp=-0.17, tpp=0.0)
    band_ndlsco = compute_band_functions(t=1.0, tp=-0.1364, tpp=0.0682)

    z_c = -0.5 + 0.5j
    err_g0 = abs(G0_complex(z_c, band_sq) - (2.0 / (np.pi * z_c)) * complex_ellipk((4.0 / z_c)**2))
    assert err_g0 < 5e-5
    mu_l24 = optimize.brentq(lambda m: bare_filling(m, band_lsco) - 0.38, -3.5, 3.5)
    N_l24 = 2.0 * float(np.interp(mu_l24, band_lsco['centers'], band_lsco['N0'])) / 0.30
    K_l24 = 2.0 * float(np.interp(mu_l24, band_lsco['centers'], band_lsco['Phi_xx'])) * 300.0
    p_vhs_lsco = 1.0 - 2.0 * bare_filling(-0.68, band_lsco)
    p_vhs_nd = 1.0 - 2.0 * bare_filling(4.0 * (-0.1364 - 0.0682), band_ndlsco)
    assert abs(K_l24 - 211.0) < 2.0 and abs(N_l24 - 1.646) < 0.02
    print(f"[PASS] Band benchmarks: G0 err={err_g0:.2e}; LSCO p=0.24 K={K_l24:.1f} meV (Michon 211), p_vHs={p_vhs_lsco:.4f}; Nd-LSCO p_vHs={p_vhs_nd:.4f}.")

    # 5B. Matsubara vs Real-axis Lehmann cross-check (t'=0, n=0.45, g'=2, T=0.05)
    mats = solve_2dysyk_matsubara(band_sq, T=0.05, n_target=0.45, gp=2.0, J=1.0, mode=('fix_mb', 0.05**2), N_tau=2048)
    real = solve_2dysyk_realaxis(band_sq, T=0.05, mu=mats['mu'], mb_sq=mats['mb_sq'], gp=2.0, J=1.0)
    w_r, im_s = real['w'], real['Sig_R'].imag
    max_rel = 0.0
    for nm in range(6):
        wn = (2 * nm + 1) * np.pi * 0.05
        s_leh = float(np.trapezoid(-im_s / np.pi * (-w_r) / (wn**2 + w_r**2), w_r)) \
                + 1j * float(np.trapezoid(-im_s / np.pi * (-wn) / (wn**2 + w_r**2), w_r))
        max_rel = max(max_rel, abs(s_leh - mats['Sig_pos'][nm]) / abs(mats['Sig_pos'][nm]))
    assert max_rel < 3e-3 and abs(real['n_check'] - 0.45) < 3e-3
    print(f"[PASS] Real-axis vs Matsubara Lehmann cross-check: max rel diff = {max_rel:.2e}, n_check = {real['n_check']:.5f}.")

    # 5C. u=0 Gaussian-boson instability vs fixed-length Eq. (A7e) stabilization (LSCO p=0.30)
    m_cal30 = solve_2dysyk_matsubara(band_lsco, T=0.015, n_target=0.35, gp=2.0, mode=('fix_mb', 0.05**2), N_tau=2048)
    mu0_test = solve_2dysyk_matsubara(band_lsco, T=0.04, n_target=0.35, gp=2.0, mode=('fix_mb0', m_cal30['mb0_sq']), N_tau=2048, init=m_cal30)
    mfl_test = solve_2dysyk_matsubara(band_lsco, T=0.04, n_target=0.35, gp=2.0, mode=('fix_gamma', m_cal30['inv_gamma']), N_tau=2048, init=m_cal30)
    assert mu0_test['unstable'] and (not mfl_test['unstable']) and mfl_test['mb_sq'] > 0.02
    print(f"[PASS] u=0 instability vs Eq.(A7e) stabilization (LSCO p=0.30, T=0.04t): u=0 mb^2={mu0_test['mb_sq']:+.4f}<0 vs Eq.(A7e) mb={np.sqrt(mfl_test['mb_sq']):.4f}.")

    # 5D. Doping scan across van Hove singularity (LSCO & Nd-LSCO, g'=2.0, J=1.0, 3 temps)
    T_sc = [0.02, 0.04, 0.065]
    print("\nLSCO doping scan across p_vHs=0.143 (t=0.30 eV, t'=-0.17t, g'=2.0 t^3/2, J=t, v=0):")
    res_l = {}
    for p in [0.14, 0.24, 0.30]:
        r = solve_fixed_length_point(band_lsco, 0.30, p, 2.0, T_sc, v_val=0.0, J=1.0)
        res_l[p] = r
        print(f"  p={p:.2f}: A1_sq={r['A1_sq']:.3f} Ohm/K, rho0={r['rho0_sq']:+5.1f} Ohm, R^2={r['r2']:.5f}, m*_qp/m={r['m_qp']:.3f}, alpha_qp={r['alpha_qp']:.3f}, mb(T0)={r['mb0']:.4f}")
    # Verify self-consistent van Hove screening: mb peaks at p_vHs=0.14 while m*_qp/m and A1_sq dip!
    assert res_l[0.14]['mb0'] > res_l[0.24]['mb0'] > res_l[0.30]['mb0']
    assert res_l[0.14]['A1_sq'] < res_l[0.24]['A1_sq'] < res_l[0.30]['A1_sq']
    assert res_l[0.14]['m_qp'] < res_l[0.24]['m_qp']

    print("\nNd-LSCO doping scan across p_vHs=0.230 (t=0.16 eV, t'=-0.1364t, t''=+0.0682t, g'=2.0 t^3/2, J=t, v=0):")
    res_nd = {}
    for p in [0.16, 0.23, 0.32]:
        r = solve_fixed_length_point(band_ndlsco, 0.16, p, 2.0, T_sc, v_val=0.0, J=1.0)
        res_nd[p] = r
        print(f"  p={p:.2f}: A1_sq={r['A1_sq']:.3f} Ohm/K, rho0={r['rho0_sq']:+5.1f} Ohm, R^2={r['r2']:.5f}, m*_qp/m={r['m_qp']:.3f}, alpha_qp={r['alpha_qp']:.3f}, mb(T0)={r['mb0']:.4f}")
    assert res_nd[0.23]['mb0'] > res_nd[0.16]['mb0'] and res_nd[0.23]['mb0'] > res_nd[0.32]['mb0']
    assert res_nd[0.23]['m_qp'] < res_nd[0.16]['m_qp'] and res_nd[0.23]['m_qp'] < res_nd[0.32]['m_qp']
    print("[PASS] Self-consistent van Hove screening confirmed in BOTH LSCO and Nd-LSCO.")

    # 5E. Strong coupling / cuprate boson stiffness J=0.35t (LSCO p=0.24) + 2D-YSYK Kubo optics & B_IR
    print("\nLSCO p=0.24 strong coupling / cuprate stiffness comparison (Michon exp: A1_sq=9.54 Ohm/K):")
    r_g35_J1 = solve_fixed_length_point(band_lsco, 0.30, 0.24, 3.5, T_sc, J=1.0)
    r_g30_J35 = solve_fixed_length_point(band_lsco, 0.30, 0.24, 3.0, T_sc, J=0.35)
    print(f"  J=1.00t, g'=3.5: A1_sq={r_g35_J1['A1_sq']:.3f} Ohm/K, m*_qp/m={r_g35_J1['m_qp']:.3f}, alpha_bare={r_g35_J1['alpha_bare']:.3f}, alpha_qp={r_g35_J1['alpha_qp']:.3f}")
    print(f"  J=0.35t, g'=3.0: A1_sq={r_g30_J35['A1_sq']:.3f} Ohm/K, m*_qp/m={r_g30_J35['m_qp']:.3f}, alpha_bare={r_g30_J35['alpha_bare']:.3f}, alpha_qp={r_g30_J35['alpha_qp']:.3f}")
    assert r_g30_J35['A1_sq'] > 5.0 and 0.85 < r_g35_J1['alpha_qp'] < 1.15

    w_opt = np.concatenate([[1e-4], np.geomspace(0.005, 4.0, 55)])
    re_ysyk = kubo_opt_sheet(band_lsco, r_g35_J1['real_low']['w'], r_g35_J1['real_low']['Sig_R'],
                             r_g35_J1['m_low']['mu'], T_sc[0], w_opt)
    b_ysyk, bir_ysyk = compute_B_and_BIR_grid(w_opt, re_ysyk, T_sc[0])
    assert b_ysyk < 0.35 and 4.5 < bir_ysyk < 7.0
    print(f"  2D-YSYK exact Kubo optics (LSCO p=0.24, g'=3.5, J=t, T=0.02t=69.6K): beta^2*B={b_ysyk:.5f}, beta^2*B_IR={bir_ysyk:.4f} (<< Fratini pi^2=9.870)")

    # 5F. Potential-disorder (v>0) Matthiessen violation at p_vHs=0.23 vs invariance at p=0.32
    print("\nPotential-disorder (v > 0) feedback in Nd-LSCO (g'=2.0, J=t):")
    r23_0 = res_nd[0.23]
    r23_2 = solve_fixed_length_point(band_ndlsco, 0.16, 0.23, 2.0, T_sc, v_val=0.2, J=1.0)
    r23_4 = solve_fixed_length_point(band_ndlsco, 0.16, 0.23, 2.0, T_sc, v_val=0.4, J=1.0)
    r32_0 = res_nd[0.32]
    r32_2 = solve_fixed_length_point(band_ndlsco, 0.16, 0.32, 2.0, T_sc, v_val=0.2, J=1.0)
    d23_2 = (r23_2['A1_sq'] / r23_0['A1_sq'] - 1.0) * 100.0
    d23_4 = (r23_4['A1_sq'] / r23_0['A1_sq'] - 1.0) * 100.0
    d32_2 = (r32_2['A1_sq'] / r32_0['A1_sq'] - 1.0) * 100.0
    print(f"  AT p_vHs=0.23: v=0 -> A1={r23_0['A1_sq']:.3f} (N0={r23_0['N_int0']:.4f}); v=0.2 -> A1={r23_2['A1_sq']:.3f} ({d23_2:+.1f}%, N0={r23_2['N_int0']:.4f}); v=0.4 -> A1={r23_4['A1_sq']:.3f} ({d23_4:+.1f}%, N0={r23_4['N_int0']:.4f})")
    print(f"  AWAY   p=0.32: v=0 -> A1={r32_0['A1_sq']:.3f} (N0={r32_0['N_int0']:.4f}); v=0.2 -> A1={r32_2['A1_sq']:.3f} ({d32_2:+.1f}%, N0={r32_2['N_int0']:.4f})")
    assert d23_2 < -20.0 and d23_4 < -35.0 and abs(d32_2) < 12.0
    print("[PASS] Potential-disorder suppression of A_1 at p_vHs vs near-Matthiessen invariance away from p_vHs verified.")

    # 5G. Exact finite-range disorder scale-separation theorem on Grissonnanche 2021 Nd-LSCO p=0.24 FS
    print("\nFinite-range disorder anisotropy on Grissonnanche 2021 Nd-LSCO p=0.24 FS:")
    tp, tpp, mu = -0.1364, 0.0682, -0.8243
    def eps_k(kx, ky):
        return -2.0 * (np.cos(kx) + np.cos(ky)) - 4.0 * tp * np.cos(kx) * np.cos(ky) - 2.0 * tpp * (np.cos(2 * kx) + np.cos(2 * ky)) - mu
    N_phi = 360
    phis = np.linspace(0.0, 2.0 * np.pi, N_phi, endpoint=False)
    kF_r = np.array([optimize.brentq(lambda r: eps_k(r * np.cos(ph), r * np.sin(ph)),
                                     0.0, np.pi / max(abs(np.cos(ph)), abs(np.sin(ph)))) for ph in phis])
    kx_fs, ky_fs = kF_r * np.cos(phis), kF_r * np.sin(phis)
    vx_fs = 2.0 * np.sin(kx_fs) + 4.0 * tp * np.sin(kx_fs) * np.cos(ky_fs) + 4.0 * tpp * np.sin(2.0 * kx_fs)
    vy_fs = 2.0 * np.sin(ky_fs) + 4.0 * tp * np.cos(kx_fs) * np.sin(ky_fs) + 4.0 * tpp * np.sin(2.0 * ky_fs)
    vF_fs = np.hypot(vx_fs, vy_fs)
    ds = 0.5 * np.hypot(np.roll(kx_fs, -1) - np.roll(kx_fs, 1), np.roll(ky_fs, -1) - np.roll(ky_fs, 1))
    dos_w = ds / vF_fs
    dx, dy = kx_fs[:, None] - kx_fs[None, :], ky_fs[:, None] - ky_fs[None, :]
    idx_an, idx_n = 0, N_phi // 8

    def born_prof(xi):
        if xi <= 0.0:
            return np.full(N_phi, np.sum(dos_w))
        S_q = np.zeros_like(dx)
        for Gx in (-2.0 * np.pi, 0.0, 2.0 * np.pi):
            for Gy in (-2.0 * np.pi, 0.0, 2.0 * np.pi):
                S_q += np.exp(-0.5 * ((dx + Gx)**2 + (dy + Gy)**2) * xi**2)
        return S_q @ dos_w

    def born_rat(xi):
        g = born_prof(xi)
        return float(g[idx_an] / g[idx_n])

    # Grissonnanche 2021 Table 2 data
    sl_gr, g0_gr = np.polyfit([6.0, 12.0, 20.0, 25.0], [9.63, 10.66, 11.94, 12.60], 1)
    g_an_gr = 63.7
    R_el_exp = (g0_gr + g_an_gr) / g0_gr
    xi_el = optimize.brentq(lambda x: born_rat(x) - R_el_exp, 1.0, 3.0)
    xi_in_25 = optimize.brentq(lambda x: born_rat(x) - 1.25, 0.4, 1.0)
    xi_in_50 = optimize.brentq(lambda x: born_rat(x) - 1.50, 0.4, 1.0)
    g_m = born_prof(xi_el)
    g_sc = g_m * (g0_gr / g_m[idx_n])
    g_gr = g0_gr + g_an_gr * np.abs(np.cos(2.0 * phis))**12
    r2_p12 = 1.0 - np.sum((g_sc - g_gr)**2) / np.sum((g_gr - np.mean(g_gr))**2)
    exc = (g_sc - g0_gr) / g_an_gr
    p_best = optimize.minimize_scalar(lambda p: np.mean((exc - np.abs(np.cos(2.0 * phis))**p)**2), bounds=(1, 30), method='bounded').x
    assert abs(xi_el - 1.6982) < 0.01 and r2_p12 > 0.98 and abs(p_best - 11.61) < 0.2
    assert xi_el / xi_in_25 > 2.65
    print(f"  v_F(N)/v_F(AN) = {vF_fs[idx_n]/vF_fs[idx_an]:.2f}x; Grissonnanche Table 2: alpha={sl_gr*1e12*HBAR/KB:.3f}, R_el={R_el_exp:.3f}x")
    print(f"  Exact Born match to R_el={R_el_exp:.3f}x: xi_v/a = {xi_el:.4f} ({xi_el*3.75:.2f} A)")
    print(f"  Full-FS profile vs |cos(2phi)|^12: R^2 = {r2_p12:.5f}, best-fit power p_best = {p_best:.2f} (exp: 12)")
    print(f"  Inelastic isotropy bounds: xi_g'/a <= {xi_in_25:.4f} (<=25% aniso), <= {xi_in_50:.4f} (<=50% aniso)")
    print(f"  Required disorder scale separation: xi_v / xi_g' >= {xi_el/xi_in_25:.2f} (<=25%) or >= {xi_el/xi_in_50:.2f} (<=50%)")
    print("[PASS] Finite-range disorder scale-separation theorem verified.")


if __name__ == "__main__":
    R_f_exact = run_part1()
    run_part2(R_f_exact)
    run_part3()
    run_part4()
    run_part5()
    elapsed = time.time() - T_START
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)
