#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000438 (Revision 2):
"Microscopic origin of low-temperature T-linear resistivity in cuprate strange metals"

Reproduces and asserts every analytical theorem, quantitative bound, and numerical
calculation in SOLUTION.md and CHANGES.md using only Python stdlib + numpy + scipy
(zero network access, zero external file I/O).

Contents:
  Part 1: Exact Kubo - f-sum-rule constraints on the 2026 quantum-Drude / bad-metal models
          (Fratini PRL 2026 arXiv:2508.02221 Eq. 6; Fratini et al. Nat. Phys. 2026
          arXiv:2412.04322 J=0 single-hole spectral-width bound + 10-site ED check;
          conditional flat-span bounds for clean cuprates).
  Part 2: Exact closed-form digamma Kramers-Kronig complex conductivity & extended-Drude
          contradictions against Michon et al. (Nat. Commun. 2023 arXiv:2205.04030) LSCO p=0.24,
          including the logarithmic optical-mass divergence of one-sided C_+(w) = C_0/(1+C_1|w|).
  Part 3: Complete large-M time-reparameterization analysis across BOTH:
          (A) the Delta_f = Delta_b = 1/4 deconfined critical point (Guo-Gu-Sachdev 2020,
              arXiv:2004.05182), AND
          (B) the overdoped critical phase 1/4 < Delta_f < 1/2 (Christos et al. 2022,
              arXiv:2203.16548): exact resonance spectrum & UV stability, exact exchange-operator
              sublinear crossover at p_{3/8} = 0.303326 (h_J = 8*Delta_f - 1 = 2), exact
              closed-form Kubo conductivity kernel I_cond(h) for general h, exact J^2-dominated
              sublinear resistivity, diverging C_v/T, and distinct ratio g_J(p) != g_III(p)
              below p_{3/8}, exact elementary closed-form universal ratio g_III(p), independent
              Matsubara Schwinger-Dyson verification of BOTH J-universality above p_{3/8} AND
              finite-J breakdown & spin-glass instability below p_{3/8} (p=0.23-0.24), and
              domain-consistent cuprate confrontation restricted to overdoped Bi-2201 (p ~ 0.40).
  Part 4: Exact tightening of Chowdhury's optical spectral-moment Planckian bound
          (arXiv:2512.09979) to attainable supremum C_exact = 4.257777 (+ all even moments 2k),
          saturation by a coherent two-level oscillator, UV-vanishing of beta^2*B in strange
          metals, and UV-independent QMC/optical diagnostic B_IR <= 2*pi^2/beta^2.
  Part 5: Exact self-consistent Matsubara + real-axis 2D-YSYK solution (Li et al. PRL 2024
          arXiv:2406.07608; Valentinis et al. arXiv:2511.01030) on realistic cuprate dispersions
          (LSCO & Nd-LSCO) across the antinodal van Hove singularity, plus finite-range
          disorder scale-separation theorem (xi_v / xi_g' >= 2.70) on Grissonnanche et al.
          (Nature 2021 arXiv:2011.13054) Nd-LSCO p=0.24 ADMR.
"""
import time
from itertools import combinations
import numpy as np
from scipy import integrate, linalg, optimize, special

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
# PART 1: EXACT KUBO - f-SUM-RULE CONSTRAINTS ON 2026 QUANTUM-DRUDE / t-J MODELS
# ==============================================================================
def run_part1():
    print("=" * 78)
    print("PART 1: EXACT KUBO - f-SUM-RULE CONSTRAINTS (2508.02221 & 2412.04322)")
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

    print("\nFratini PRL 2026 Eq. (6) (arXiv:2508.02221) f-sum-rule ratio R_f(x), x = hbar/(k_B T tau):")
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

    # 1C. Direct exact spectral-width bound on J=0 single-hole 2D t-J model (arXiv:2412.04322)
    def I_sym(r):
        val, _ = integrate.quad(
            lambda u: 2.0 * np.tanh(u) / u if u > 1e-10 else 2.0, 0.0, 0.5 * r, limit=300
        )
        return val

    def I_plus(r):
        return np.log(r) + EULER_GAMMA + special.exp1(r)

    alpha_J0 = 1.003  # arXiv:2412.04322 Fig. 1A,C (J=0, 1 hole, down to T_FM ~ 0.1t)
    rhs_J0 = 0.5 * np.pi * alpha_J0  # exact upper bound since K(T) = (1/(2Ns))<-H_kin> <= 2 t p
    r_sym_c1 = optimize.brentq(lambda r: I_sym(r) - rhs_J0, 1e-6, 100.0)
    r_plus_c1 = optimize.brentq(lambda r: I_plus(r) - rhs_J0, 1e-6, 100.0)
    r_sym_chalf = optimize.brentq(lambda r: 0.5 * I_sym(r) - rhs_J0, 1e-6, 100.0)
    r_plus_chalf = optimize.brentq(lambda r: 0.5 * I_plus(r) - rhs_J0, 1e-6, 100.0)
    dec_sym = I_sym(10.0) - I_sym(1.0)
    dec_plus = I_plus(10.0) - I_plus(1.0)
    assert abs(r_sym_c1 - 1.690601) < 1e-5 and abs(r_plus_c1 - 2.659318) < 1e-5
    assert abs(r_sym_chalf - 4.238680) < 1e-5 and dec_sym > rhs_J0 and dec_plus > rhs_J0
    print("\nDirect exact f-sum-rule spectral-width ceiling on J=0 t-J (arXiv:2412.04322, alpha=1.003, K<=2tp):")
    print(f"  Exact integral ceiling: (pi/2)*alpha_bare <= {rhs_J0:.6f}")
    print(f"  Max flat-plateau span (phi >= 1)  : Omega_0^(sym) <= {r_sym_c1:.4f} k_B T ({0.1*r_sym_c1:.4f} t at T=0.1t)")
    print(f"                                      Omega_0^(+)   <= {r_plus_c1:.4f} k_B T ({0.1*r_plus_c1:.4f} t at T=0.1t)")
    print(f"  Max half-height span  (phi >= 1/2): Omega_1/2^(sym) <= {r_sym_chalf:.4f} k_B T ({0.1*r_sym_chalf:.4f} t at T=0.1t)")
    print(f"                                      Omega_1/2^(+)   <= {r_plus_chalf:.4f} k_B T ({0.1*r_plus_chalf:.4f} t at T=0.1t)")
    print(f"  Single-decade [k_B T, 10 k_B T] weight: I_sym(10)-I_sym(1) = {dec_sym:.4f} > {rhs_J0:.4f}; I_+(10)-I_+(1) = {dec_plus:.4f} > {rhs_J0:.4f}")

    # Direct 10-site exact-diagonalization illustration of J=0 single-hole t-J model (1 hole, Sz=1/2)
    Ns = 10
    nbr_px = [(s + 3) % 10 for s in range(10)]
    nbr_mx = [(s - 3) % 10 for s in range(10)]
    nbr_py = [(s + 1) % 10 for s in range(10)]
    nbr_my = [(s - 1) % 10 for s in range(10)]
    states = []
    state_idx = {}
    for h in range(Ns):
        others = [s for s in range(Ns) if s != h]
        for downs in combinations(others, 4):
            mask = 0
            for d in downs:
                mask |= (1 << d)
            state_idx[(h, mask)] = len(states)
            states.append((h, mask))
    dim = len(states)
    H = np.zeros((dim, dim), dtype=np.complex128)
    Jx = np.zeros((dim, dim), dtype=np.complex128)
    ex, ey = np.exp(1j * 0.13), np.exp(1j * 0.27)
    for idx, (h, mask) in enumerate(states):
        for j, phase, is_x, sgn_x in [
            (nbr_px[h], np.conj(ex), True, -1.0),
            (nbr_mx[h], ex,          True, +1.0),
            (nbr_py[h], np.conj(ey), False, 0.0),
            (nbr_my[h], ey,          False, 0.0),
        ]:
            spin_j = (mask >> j) & 1
            new_mask = (mask & ~(1 << j)) | (spin_j << h)
            j_idx = state_idx[(j, new_mask)]
            fsgn = -1.0 if ((abs(h - j) - 1) % 2 == 1) else 1.0
            amp = -1.0 * fsgn * phase
            H[j_idx, idx] += amp
            if is_x:
                Jx[j_idx, idx] += (-1j * sgn_x) * amp
    evals, evecs = linalg.eigh(H)
    J2 = np.abs(evecs.conj().T @ Jx @ evecs)**2
    assert abs(np.mean(evals**2) - 4.0) < 1e-12 and abs(np.mean(np.sum(J2, axis=1)) - 2.0) < 1e-12
    dE = evals[:, None] - evals[None, :]
    wb = np.exp(-(1.0 / 0.15) * (evals - evals[0]))
    probs = wb / np.sum(wb)
    K_ed = (-0.5 * np.sum(probs * evals)) / Ns
    w_all = 0.5 * (probs[None, :] + probs[:, None]) * J2
    sig_w = 0.15
    ws_ed = np.array([0.0, 0.20, 0.50, 1.20])
    S_ed = np.array([
        (np.pi / Ns) * float(np.sum(w_all * np.exp(-0.5 * ((w - dE) / sig_w)**2) / (np.sqrt(2.0 * np.pi) * sig_w)))
        for w in ws_ed
    ])
    phi_ed = S_ed / S_ed[0]
    assert K_ed * Ns < 2.0 and phi_ed[1] < 0.6 and phi_ed[2] < 0.15
    print(f"  [PASS] 10-site J=0 ED check (T=0.15t, eta=0.15t): <H^2>=4, <Jx^2>=2, K/p={K_ed*Ns:.4f}t (<2t), "
          f"phi_sym(0, 0.2t, 0.5t, 1.2t) = ({phi_ed[0]:.2f}, {phi_ed[1]:.2f}, {phi_ed[2]:.2f}, {phi_ed[3]:.2f}).")

    # 1D. Conditional flat-span / T_min bounds for clean cuprates & J=0.4 C(0,T) suppression
    d_c_lsco = 6.605e-10
    A_lsco = 0.63e-8       # Ohm m / K (Michon 2023 arXiv:2205.04030)
    rho0_lsco = 12.2e-8    # Ohm m
    A1_sq_lsco = A_lsco / d_c_lsco
    K_lsco_eV = 0.211
    alpha_bare_lsco = (E_CHARGE**2 * K_lsco_eV * E_CHARGE) / (HBAR * KB) * A1_sq_lsco
    T0_lsco = rho0_lsco / A_lsco
    assert abs(A1_sq_lsco - 9.538229) < 1e-4
    assert abs(alpha_bare_lsco - 5.684888) < 1e-4
    assert abs(T0_lsco - 19.365079) < 1e-4
    r_lsco_c1 = optimize.brentq(lambda r: I_sym(r) - 0.5 * np.pi * alpha_bare_lsco, 1e-6, 1e12)
    Tmin_lsco_04 = (0.4 / KB_EV) / r_lsco_c1
    Tmin_lsco_10 = (1.0 / KB_EV) / r_lsco_c1
    Om_max_lsco_10K = r_lsco_c1 * KB_EV * 10.0 * 1e3  # meV
    assert abs(Tmin_lsco_04 - 60.556) < 0.05 and abs(Om_max_lsco_10K - 66.054) < 0.05
    print(f"\nConditional flat-correlator (phi_sym >= 1 on [0, Omega_0], T_0=0) ceilings for cuprates:")
    print(f"  LSCO p=0.24 (Michon 2023): A1_sq = {A1_sq_lsco:.4f} Ohm/K, T_0 = {T0_lsco:.3f} K, alpha_bare = {alpha_bare_lsco:.4f}")
    print(f"    Max flat span at T=10 K (T_0=0): Omega_0^(sym) <= {Om_max_lsco_10K:.2f} meV (<< 400-1000 meV bandwidth)")
    print(f"    Equivalent T_min^(sym): {Tmin_lsco_04:.2f} K (Omega_0=0.4 eV), {Tmin_lsco_10:.2f} K (Omega_0=1.0 eV)")
    print(f"  Note on 2412.04322 J=0.4 (rho_0 ~ 0.15 bar_rho, T_0 ~ 0.15t): C_+(0,0.01t)/[1/A_1] = 1/16 = {1/16:.4f} (16x drop).")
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

    # 2A. Exact closed-form digamma sigma^(Q)(w) vs numerical Kramers-Kronig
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
    print("[PASS] Exact closed-form digamma sigma^(Q)(w) verified vs numerical KK to <1e-8.")
    print(f"  Exact zero-freq mass coefficient: 7*zeta(3)/pi^3 = {c_mass:.8f} (< 1 at alpha_bare=1, T-independent!)")

    # 2B. Logarithmic divergence of m*_opt(w->0, T) for one-sided C_+(w) = C_0 and C_0/(1 + C_1|w|)
    print("  One-sided C_+(w)=C_0 (2412.04322 Eq. 3) logarithmic mass divergence:")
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

    # Also verify strengthened divergence for 2412.04322 Methods fit C_+(w) = C_0 / (1 + C_1 |w|)
    c1_T = 0.5
    m_vals_c1 = []
    for w_ov_T in [1e-3, 1e-4]:
        re_c1 = lambda u: ((1.0 - np.exp(-u)) / u if u > 1e-10 else 1.0) / (1.0 + c1_T * u)
        s1_0 = re_c1(w_ov_T)
        v1, _ = integrate.quad(lambda u: (re_c1(u) - s1_0) / (u**2 - w_ov_T**2), 0.0, 100.0, points=[w_ov_T], limit=400)
        v2, _ = integrate.quad(lambda u: (1.0 / (u * (1.0 + c1_T * u)) - s1_0) / (u**2 - w_ov_T**2), 100.0, np.inf, limit=200)
        m_vals_c1.append(-(2.0 / np.pi) * (v1 + v2))
    slope_log_c1 = (m_vals_c1[1] - m_vals_c1[0]) / np.log(10.0)
    expected_slope_c1 = (1.0 + 2.0 * c1_T) / np.pi
    assert abs(slope_log_c1 - expected_slope_c1) < 2e-3
    print(f"  [PASS] 2412.04322 Methods fit C_0/(1+C_1|w|) (C_1*T=0.5): log-divergence slope = {slope_log_c1:.5f} "
          f"(exact (1+2*C_1*T)/pi = {expected_slope_c1:.5f}).")

    # 2C. Head-to-head comparison at T = 50 K against Michon 2023 MFL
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
    assert gam_M[-1] / gam_Ff[-1] > 4.0
    assert m_M[0] > 2.9 and m_Fi[0] < 0.95
    assert abs(arg_M[4] - arg_M[6]) < 2.0
    assert (arg_Ff[-1] - arg_Ff[3]) > 30.0
    print("[PASS] All 4 optical contradictions (Gamma/w collapse, m*(0)<1, no phase plateau, C_+ divergence) verified.")


# ==============================================================================
# PART 3: COMPLETE LARGE-M TIME-REPARAMETERIZATION ANALYSIS
#         BOTH Delta_f = Delta_b = 1/4 (2004.05182) AND 1/4 < Delta_f < 1/2 (2203.16548)
# ==============================================================================
def w_block_general(Delta, theta, h):
    pref = (special.gamma(2.0 * Delta - 1.0 + h) * special.gamma(2.0 * Delta - h)
            / (special.gamma(2.0 * Delta) * special.gamma(2.0 * Delta - 1.0) * np.sin(2.0 * np.pi * Delta)))
    return pref * np.array([
        [np.sin(np.pi * h + 2.0 * theta), -np.sin(2.0 * np.pi * Delta) + np.sin(2.0 * theta)],
        [-np.sin(2.0 * np.pi * Delta) - np.sin(2.0 * theta), np.sin(np.pi * h - 2.0 * theta)]
    ])


WG_PHASE_III = np.array([
    [1.0, 0.0, 1.0, 1.0],
    [0.0, 1.0, 1.0, 1.0],
    [1.0, 1.0, 1.0, 0.0],
    [1.0, 1.0, 0.0, 1.0]
])


def KG_phase_iii(Df, Db, tf, tb, h):
    W_sig = np.zeros((4, 4), dtype=np.result_type(h, 1.0))
    W_sig[:2, :2] = w_block_general(Db, tb, h)
    W_sig[2:, 2:] = w_block_general(Df, tf, h)
    return W_sig @ WG_PHASE_III


def solve_phase_iii_params(p, k=0.5, kappa=0.5):
    """Solve arXiv:2203.16548 Eqs. (S29)-(S30) for (Delta_f, Delta_b, theta_f, theta_b) and exact closed-form g_III(p)."""
    def th_f_of(Df):
        rhs = 0.5 - kappa + k * p
        return optimize.brentq(lambda th: th / np.pi + (0.5 - Df) * np.sin(2.0 * th) / np.sin(2.0 * np.pi * Df) - rhs,
                               -np.pi * Df + 1e-13, np.pi * Df - 1e-13)

    def th_b_branches(Db):
        rhs = 0.5 + p
        g = lambda th: th / np.pi + (0.5 - Db) * np.sin(2.0 * th) / np.sin(2.0 * np.pi * Db) - rhs
        cp = -np.sin(2.0 * np.pi * Db) / (np.pi * (1.0 - 2.0 * Db))
        if abs(cp) >= 1.0:
            return []
        tp = 0.5 * np.arccos(cp)
        if g(tp) < 0.0:
            return []
        br = []
        if g(np.pi * Db + 1e-13) < 0.0:
            br.append(optimize.brentq(g, np.pi * Db + 1e-13, tp))
        if g(0.5 * np.pi - 1e-13) < 0.0:
            br.append(optimize.brentq(g, tp, 0.5 * np.pi - 1e-13))
        return br

    def k_of(Db, bi):
        Df = 0.5 - Db
        tf = th_f_of(Df)
        br = th_b_branches(Db)
        if len(br) <= bi:
            return np.nan
        tb = br[bi]
        num = special.gamma(2.0 - 2.0 * Df) * special.gamma(2.0 * Df) * np.sin(np.pi * Df + tf) * np.sin(np.pi * Df - tf)
        den = special.gamma(2.0 - 2.0 * Db) * special.gamma(2.0 * Db) * np.sin(np.pi * Db + tb) * np.sin(np.pi * Db - tb)
        return -num / den

    Db_hi = optimize.brentq(
        lambda Db: (0.5 * np.arccos(-np.sin(2.0 * np.pi * Db) / (np.pi * (1.0 - 2.0 * Db))) / np.pi
                    + (0.5 - Db) * np.sqrt(1.0 - (np.sin(2.0 * np.pi * Db) / (np.pi * (1.0 - 2.0 * Db)))**2) / np.sin(2.0 * np.pi * Db)
                    - (0.5 + p)), 1e-9, 0.24999
    ) if p > 0.0526285 else 0.249999

    for bi in [0, 1]:
        grid = np.geomspace(1e-8, Db_hi - 1e-10, 300)
        vals = [k_of(d, bi) - k for d in grid]
        for i in range(len(grid) - 1):
            if np.isfinite(vals[i]) and np.isfinite(vals[i + 1]) and vals[i] * vals[i + 1] <= 0.0:
                Db = optimize.brentq(lambda d: k_of(d, bi) - k, grid[i], grid[i + 1], xtol=1e-13)
                Df = 0.5 - Db
                tf = th_f_of(Df)
                tb = th_b_branches(Db)[bi]
                Af = (1.0 - 2.0 * Df) / (np.pi * np.sin(2.0 * np.pi * Df)) * np.sin(np.pi * Df + tf) * np.sin(np.pi * Df - tf)
                Ab = (1.0 - 2.0 * Db) / (np.pi * np.sin(2.0 * np.pi * Db)) * np.sin(np.pi * Db + tb) * np.sin(np.pi * Db - tb)
                den_u = (1.0 / (16.0 * Db * Df) - 0.75) + (np.pi / np.sin(2.0 * np.pi * Df)) * (
                    Db * (1.0 - Db) * np.cos(2.0 * tb) + Df * (1.0 - Df) * np.cos(2.0 * tf)
                )
                kgp2 = -den_u / (0.5 - Db**2 - Df**2)
                g_III = 3.0 / (4.0 * np.pi**2 * Af * den_u)
                return dict(Df=Df, Db=Db, tf=tf, tb=tb, Af=Af, Ab=Ab, kgp2=kgp2, g_III=g_III, branch=bi)
    raise RuntimeError(f"Phase-III parameters not found for p={p}")


def solve_2203_matsubara_sd(p, T, t=1.0, J=0.0, k=0.5, kappa=0.5, N_tau=4096, tol=1e-10, max_iter=600, init=None):
    """Exact finite-T Matsubara Schwinger-Dyson solver for arXiv:2203.16548 Eqs. (5)-(8)."""
    beta = 1.0 / T
    dtau = beta / N_tau
    tau = np.arange(N_tau) * dtau
    idx = np.fft.fftfreq(N_tau, d=1.0 / N_tau)
    W_n = 2.0 * np.pi * T * idx
    w_n = 2.0 * np.pi * T * (idx + 0.5)
    phase_f = np.exp(1j * np.pi * tau / beta)
    phase_f_inv = np.conj(phase_f)
    inv_iwn = 1.0 / (1j * w_n)
    inv_iWn = np.zeros(N_tau, dtype=np.complex128)
    inv_iWn[idx != 0] = 1.0 / (1j * W_n[idx != 0])
    nf_target, nb_target = kappa - k * p, p

    if init is not None:
        Sig_f_iw = np.interp(w_n, init['w_n_s'], init['Sig_f_s'].real) + 1j * np.interp(w_n, init['w_n_s'], init['Sig_f_s'].imag)
        Sig_b_iW = np.interp(W_n, init['W_n_s'], init['Sig_b_s'].real) + 1j * np.interp(W_n, init['W_n_s'], init['Sig_b_s'].imag)
    else:
        Sig_f_iw = np.zeros(N_tau, dtype=np.complex128)
        Sig_b_iW = np.zeros(N_tau, dtype=np.complex128)

    mix = 0.4
    for it in range(max_iter):
        mu_f = optimize.brentq(lambda mf: 0.5 + T * float(np.sum((1.0 / (1j * w_n + mf - Sig_f_iw)).real)) - nf_target,
                               -20.0, 20.0, xtol=1e-13)
        Sb0 = Sig_b_iW[0].real
        lo, hi = 1e-12, 100.0
        while (-0.5 - T * float(np.sum((1.0 / (1j * W_n - lo - (Sig_b_iW - Sb0))).real))) < nb_target:
            lo *= 0.1
        while (-0.5 - T * float(np.sum((1.0 / (1j * W_n - hi - (Sig_b_iW - Sb0))).real))) > nb_target:
            hi *= 2.0
        r_inv = optimize.brentq(lambda ri: -0.5 - T * float(np.sum((1.0 / (1j * W_n - ri - (Sig_b_iW - Sb0))).real)) - nb_target,
                                lo, hi, xtol=1e-14, rtol=1e-13)

        Gf_iw = 1.0 / (1j * w_n + mu_f - Sig_f_iw)
        Gb_iW = 1.0 / (1j * W_n - r_inv - (Sig_b_iW - Sb0))
        Gf_tau = (T * phase_f_inv * np.fft.fft(Gf_iw - inv_iwn) - 0.5).real
        Gb_tau = (T * np.fft.fft(Gb_iW - inv_iWn) + (tau / beta - 0.5)).real

        Gf_p = Gf_tau.copy(); Gf_p[0] = nf_target - 1.0
        Gf_m = np.empty(N_tau); Gf_m[0] = nf_target; Gf_m[1:] = -Gf_tau[N_tau - 1:0:-1]
        Gb_p = Gb_tau.copy(); Gb_p[0] = -(1.0 + nb_target)
        Gb_m = np.empty(N_tau); Gb_m[0] = -nb_target; Gb_m[1:] = Gb_tau[N_tau - 1:0:-1]

        Sig_b_tau_p = -t**2 * Gf_p * Gf_m * Gb_p
        Sig_b_tau_m = -t**2 * Gf_m * Gf_p * Gb_m
        Sig_b_tau = Sig_b_tau_p.copy(); Sig_b_tau[0] = 0.5 * (Sig_b_tau_p[0] + Sig_b_tau_m[0])
        Sig_f_tau_p = -J**2 * (Gf_p**2) * Gf_m + k * t**2 * Gf_p * Gb_p * Gb_m
        Sig_f_beta_m = J**2 * (Gf_m[0]**2) * Gf_p[0] - k * t**2 * Gf_m[0] * Gb_p[0] * Gb_m[0]
        Sig_f_tau = Sig_f_tau_p.copy(); Sig_f_tau[0] = 0.5 * (Sig_f_tau_p[0] - Sig_f_beta_m)

        Sig_f_new = beta * np.fft.ifft(Sig_f_tau * phase_f)
        Sig_b_new = beta * np.fft.ifft(Sig_b_tau)
        err = max(np.max(np.abs(Sig_f_new - Sig_f_iw)), np.max(np.abs(Sig_b_new - Sig_b_iW)))
        Sig_f_iw = (1.0 - mix) * Sig_f_iw + mix * Sig_f_new
        Sig_b_iW = (1.0 - mix) * Sig_b_iW + mix * Sig_b_new
        if err < tol and it > 10:
            break

    E_tau = k * t**2 * dtau * float(np.sum(Gf_p * Gf_m * Gb_p * Gb_m)) - 0.5 * J**2 * dtau * float(np.sum((Gf_p * Gf_m)**2))
    ord_w = np.argsort(w_n); ord_W = np.argsort(W_n)
    return dict(T=T, E_tau=E_tau, tau=tau, Gf_tau=Gf_tau, Gb_tau=Gb_tau, err=err, it=it,
                w_n_s=w_n[ord_w], Sig_f_s=Sig_f_iw[ord_w], W_n_s=W_n[ord_W], Sig_b_s=Sig_b_iW[ord_W])


def run_part3():
    print("\n" + "=" * 78)
    print("PART 3: LARGE-M TIME-REPARAMETERIZATION (2004.05182 & 2203.16548)")
    print("=" * 78)

    # 3A. Branch (i): Delta_f = Delta_b = 1/4 (Guo-Gu-Sachdev 2020, arXiv:2004.05182)
    th_peak = 0.5 * np.arccos(-2.0 / np.pi)
    p_max_lutt = th_peak / np.pi + 0.25 * np.sin(2.0 * th_peak) - 0.5

    def ggs_branch_i(k, p):
        th_f = optimize.brentq(lambda th: th / np.pi + 0.25 * np.sin(2.0 * th) - k * p, -np.pi / 4 + 1e-12, np.pi / 4 - 1e-12)
        th_b = np.pi / 2.0 if p == 0.0 else optimize.brentq(lambda th: th / np.pi + 0.25 * np.sin(2.0 * th) - (0.5 + p), th_peak, np.pi / 2.0)
        c2f, c2b, c4b = np.cos(2.0 * th_f), np.cos(2.0 * th_b), np.cos(4.0 * th_b)
        C1 = (-8.0 * (4.0 * c2b + np.pi) * c2f
              - 2.0 * (np.pi - 2.0) * k * c2b * (8.0 * c2b + 3.0 * np.pi - 4.0) / c2f
              - 16.0 * k * c4b - 4.0 * (3.0 * np.pi - 4.0) * (k + 1.0) * c2b
              - 16.0 * k + (4.0 - 3.0 * np.pi) * np.pi)
        kgp2 = (1.0 - k) * np.pi * k * c2b**2 / (c2f - k * c2b) - np.pi * (c2f + k * c2b) - 2.0 / 3.0
        g_val = 16.0 / (np.pi * (-kgp2) * (c2f - k * c2b))
        return dict(C1=C1, g=g_val, th_f=th_f, th_b=th_b, kgp2=kgp2)

    p_max_half = optimize.brentq(lambda p: ggs_branch_i(0.5, p)['C1'], 0.0, p_max_lutt - 1e-10)
    gI_p0 = ggs_branch_i(0.5, 0.0)['g']
    gI_pmax = ggs_branch_i(0.5, p_max_half)['g']
    assert abs(p_max_lutt - 0.05262842) < 1e-7
    assert abs(p_max_half - 0.04261430) < 1e-7
    assert abs(gI_p0 - 1.981082) < 1e-5 and abs(gI_pmax - 1.738395) < 1e-5
    print("3A. Branch (i) Delta_f = Delta_b = 1/4 (arXiv:2004.05182):")
    print(f"  Luttinger ceiling (all k>=0): p_max^Lutt = {p_max_lutt:.8f} (corrects '0.526' typo in Sec. 4.5)")
    print(f"  Physical k=1/2 UV stability : p_max^(A)(1/2) = {p_max_half:.8f}; g_I(1/2, p) in [{gI_pmax:.6f}, {gI_p0:.6f}]")

    # 3B. Branch (iii): Exact extension to entire overdoped critical phase 1/4 < Delta_f < 1/2 (arXiv:2203.16548)
    print("\n3B. Branch (iii) Critical Phase 1/4 < Delta_f < 1/2 (arXiv:2203.16548) — Exact Conformal Theory:")

    # (i) Verify exact J -> 0 boundary match against GGS g(k, theta_f, theta_b) (2004.05182 Sec. 3/4.4) at BOTH p=0 (k=1) and p=0.04 (k=1.129702)
    for p_b in [0.0, 0.04]:
        th_b_b = np.pi / 2.0 if p_b == 0.0 else optimize.brentq(lambda th: th / np.pi + 0.25 * np.sin(2.0 * th) - (0.5 + p_b), th_peak, np.pi / 2.0)
        k_b = 1.0 if p_b == 0.0 else optimize.brentq(
            lambda kk: np.cos(2.0 * optimize.brentq(lambda th: th / np.pi + 0.25 * np.sin(2.0 * th) - kk * p_b, -np.pi/4+1e-12, np.pi/4-1e-12)) + kk * np.cos(2.0 * th_b_b),
            0.5, 3.0
        )
        r_ggs = ggs_branch_i(k_b, p_b)
        tf_b, tb_b = r_ggs['th_f'], r_ggs['th_b']
        Df_b = Db_b = 0.25
        Af_b = (1.0 - 2.0 * Df_b) / (np.pi * np.sin(2.0 * np.pi * Df_b)) * np.sin(np.pi * Df_b + tf_b) * np.sin(np.pi * Df_b - tf_b)
        den_b = (1.0 / (16.0 * Db_b * Df_b) - 0.75) + (np.pi / np.sin(2.0 * np.pi * Df_b)) * (
            Db_b * (1.0 - Db_b) * np.cos(2.0 * tb_b) + Df_b * (1.0 - Df_b) * np.cos(2.0 * tf_b)
        )
        g_iii_b = 3.0 / (4.0 * np.pi**2 * Af_b * den_b)
        assert abs(g_iii_b - r_ggs['g']) < 1e-12
    print("  [PASS] Closed-form g_III matches 2004.05182 g(k,theta_f,theta_b) identically (<1e-12) on J->0 boundary (p=0 & p=0.04).")

    # (ii) Verify exact h=2 eigenvectors, UV-source cancellation, closed-form k_G'(2), and UV/principal-series stability
    dh = 1e-6
    for p_chk in [0.05, 0.24, 1.0 / 3.0, 0.50, 0.70, 0.90]:
        r = solve_phase_iii_params(p_chk)
        Df, Db, tf, tb = r['Df'], r['Db'], r['tf'], r['tb']
        assert abs(r['Af'] + 0.5 * r['Ab']) < 1e-12
        sb, sf = np.sin(2.0 * tb) / np.sin(2.0 * np.pi * Db), np.sin(2.0 * tf) / np.sin(2.0 * np.pi * Df)
        vR = np.array([8 * Db * (1 - (2 - 2 * Db) * sb), 8 * Db * (1 + (2 - 2 * Db) * sb),
                       8 * Df * (1 - (2 - 2 * Df) * sf), 8 * Df * (1 + (2 - 2 * Df) * sf)])
        vL = np.array([1.0 - Db, 1.0 - Db, 1.0 - Df, 1.0 - Df]) / (16.0 * (0.5 - Db**2 - Df**2))
        W_sig2 = np.zeros((4, 4))
        W_sig2[:2, :2] = w_block_general(Db, tb, 2.0)
        W_sig2[2:, 2:] = w_block_general(Df, tf, 2.0)
        K2 = W_sig2 @ WG_PHASE_III
        assert np.linalg.norm(K2 @ vR - vR) < 1e-12
        assert np.linalg.norm(vL @ K2 - vL) < 1e-12
        assert abs(np.dot(vL, vR) - 1.0) < 1e-12
        # Exact UV-source cancellation: vL @ W_sig(2) = [Db, Db, Df, Df] / (16*(1/2 - Db^2 - Df^2))
        vL_W_exact = np.array([Db, Db, Df, Df]) / (16.0 * (0.5 - Db**2 - Df**2))
        assert np.linalg.norm(vL @ W_sig2 - vL_W_exact) < 1e-12
        # Closed-form k_G'(2) vs numerical derivative
        Kp2 = (KG_phase_iii(Df, Db, tf, tb, 2.0 + dh) - KG_phase_iii(Df, Db, tf, tb, 2.0 - dh)) / (2.0 * dh)
        kgp2_num = float(vL @ Kp2 @ vR)
        assert abs(r['kgp2'] - kgp2_num) < 1e-7 * abs(kgp2_num)
        # Real resonance scan on (0.5, 2.0) \ {1}: verify ZERO hits
        poles = sorted([1.0 - 2.0 * Db, 1.0 + 2.0 * Db, 1.0 + 2.0 * Df])
        pts = sorted(set([0.5, 1.0, 2.0] + poles))
        for a, b in zip(pts[:-1], pts[1:]):
            if b - a < 1e-5:
                continue
            eps = min(1e-4, 1e-2 * (b - a))
            hs = np.concatenate([a + np.geomspace(eps, 0.5 * (b - a), 40), b - np.geomspace(eps, 0.5 * (b - a), 40)[::-1]])
            dets = np.array([np.linalg.det(np.eye(4) - KG_phase_iii(Df, Db, tf, tb, hh)) for hh in hs])
            for ii in range(len(hs) - 1):
                if dets[ii] * dets[ii + 1] < 0.0:
                    hz = optimize.brentq(lambda hh: np.linalg.det(np.eye(4) - KG_phase_iii(Df, Db, tf, tb, hh)), hs[ii], hs[ii + 1])
                    evs = np.linalg.eigvals(KG_phase_iii(Df, Db, tf, tb, hz))
                    assert np.min(np.abs(evs - 1.0)) > 1e-3, f"Unexpected resonance at p={p_chk}, h={hz}"
        # Principal-series check h = 1/2 + i*s
        for s_im in [0.05, 0.5, 2.0, 10.0]:
            evs_c = np.linalg.eigvals(KG_phase_iii(Df, Db, tf, tb, 0.5 + 1j * s_im))
            assert np.min(np.abs(evs_c - 1.0)) > 0.25
    print("  [PASS] Exact v_2^R, v_2^L, UV-source cancellation (<1e-12), closed-form k_G'(2) (<1e-7), and global UV/complex stability verified across p in (0,1).")

    # (iii) Exact exchange-operator crossover p_{3/8} where h_J = 8*Delta_f - 1 = 2,
    #       exact closed-form Kubo conductivity kernel I_cond(h), and exact J^2 asymptotics below p_{3/8}
    p_38 = optimize.brentq(lambda p: solve_phase_iii_params(p)['Df'] - 0.375, 0.25, 0.35, xtol=1e-12)
    r_38 = solve_phase_iii_params(p_38)
    r_25 = solve_phase_iii_params(0.25)
    r_35 = solve_phase_iii_params(0.35)
    det_25 = float(np.linalg.det(np.eye(4) - KG_phase_iii(r_25['Df'], r_25['Db'], r_25['tf'], r_25['tb'], 8 * r_25['Df'] - 1.0)))
    det_35 = float(np.linalg.det(np.eye(4) - KG_phase_iii(r_35['Df'], r_35['Db'], r_35['tf'], r_35['tb'], 8 * r_35['Df'] - 1.0)))
    assert abs(p_38 - 0.30332588) < 1e-7 and det_25 < 0.0 and det_35 > 0.0

    def I_cond_closed(h):
        return (4.0 * ((2.0 * np.pi)**(h - 1.0)) / (np.pi * h * (h - 1.0))) \
               * (special.gamma(h)**2 / special.gamma(2.0 * h - 1.0)) * np.sin(0.5 * np.pi * (h - 1.0))

    def im_f_Sh_realtime(t, h):
        a = 0.5 * (1.0 - h)
        cn = (2.0**(1.0 - h)) * (special.gamma(0.5 * h)**2) / (np.sqrt(np.pi) * special.gamma(h - 0.5))
        th = np.tanh(0.5 * t)
        th2 = th * th
        t1_im = (2.0**(1.0 - h)) * np.sin(0.5 * np.pi * (1.0 - h)) * (th**(1.0 - h)) * special.hyp2f1(a, a + 0.5, 2.0 * a + 0.5, th2)
        if abs(h - 2.0) < 1e-13:
            return -0.5 / th
        c2 = np.sqrt(np.pi) * special.gamma(0.5 - h) / (special.gamma(a)**2)
        t2_im = cn * c2 * np.sin(0.5 * np.pi * h) * (th**h) * special.hyp2f1(0.5 * h, 0.5 * h + 0.5, h + 0.5, th2)
        return t1_im + t2_im

    def I_cond_realtime_num(h):
        A = np.sin(0.5 * np.pi * (h - 1.0))
        a = 0.5 * (1.0 - h)
        c_t2 = A * (-1.0 / 12.0 - (1.0 - h) / 12.0 + 0.25 * a * (a + 0.5) / (2.0 * a + 0.5))
        def g_int(t):
            sh = np.sinh(0.5 * t)
            return (t / (2.0 * sh)) * (-im_f_Sh_realtime(t, h) / (2.0 * sh))
        t0 = 1e-3
        i0 = c_t2 * (t0**(3.0 - h)) / (3.0 - h)
        i1, _ = integrate.quad(lambda t: g_int(t) - A * (t**(-h)), t0, 1.0, limit=300, epsabs=1e-11, epsrel=1e-11)
        i2, _ = integrate.quad(g_int, 1.0, 30.0, limit=300, epsabs=1e-11, epsrel=1e-11)
        return (4.0 / np.pi) * ((2.0 * np.pi)**(h - 1.0)) * (-(i0 + i1 + A / (1.0 - h) + i2))

    # Verify closed-form f_Sh, late-time limit L_inf(h), and closed-form Kubo kernel I_cond(h)
    th_test = np.linspace(0.3, np.pi - 0.1, 10)
    f2_ex = (1.0 / np.pi) * (1.0 + 0.5 * (np.pi - th_test) / np.tan(0.5 * th_test))
    f2_hyp = (1.0 / np.pi) * (np.sin(0.5 * th_test)**(-1.0)) * special.hyp2f1(-0.5, -0.5, 0.5, np.cos(0.5 * th_test)**2)
    assert np.max(np.abs(f2_ex - f2_hyp)) < 1e-12
    for h_chk in [1.75, 1.884089, 1.899475, 2.0, 2.155585]:
        L_ex = (special.gamma(h_chk)**2 / special.gamma(2.0 * h_chk - 1.0)) * np.sin(0.5 * np.pi * (h_chk - 1.0))
        assert abs(-im_f_Sh_realtime(24.0, h_chk) - L_ex) < 1e-10
        assert abs(I_cond_closed(h_chk) - I_cond_realtime_num(h_chk)) < 1e-6 * I_cond_closed(h_chk)
    assert abs(I_cond_closed(2.0) - 2.0) < 1e-14

    def eval_J2_asymptotics(p_val):
        rp = solve_phase_iii_params(p_val)
        Df, Db, tf, tb = rp['Df'], rp['Db'], rp['tf'], rp['tb']
        hJ = 8.0 * Df - 1.0
        pref_F = -0.25 * (special.gamma(2.0 * Df) / np.pi)**4 * (np.sin(np.pi * Df + tf) * np.sin(np.pi * Df - tf))**2 \
                 * ((2.0 * np.pi)**(8.0 * Df)) * special.gamma(1.0 - 8.0 * Df) / (special.gamma(1.0 - 4.0 * Df)**2)
        c_gam = -pref_F * hJ * (hJ - 1.0)
        sJ = (special.gamma(2.0 * Df)**3 / (np.pi**2 * special.gamma(2.0 - 2.0 * Df))) * np.sin(np.pi * Df + tf) * np.sin(np.pi * Df - tf)
        Ws = np.zeros((4, 4))
        Ws[:2, :2] = w_block_general(Db, tb, hJ)
        Ws[2:, 2:] = w_block_general(Df, tf, hJ)
        dG = np.linalg.solve(np.eye(4) - Ws @ WG_PHASE_III, Ws @ np.array([0.0, 0.0, sJ, sJ]))
        dGc_S = 0.5 * ((dG[2] + dG[1]) + (dG[3] + dG[0]))
        c_rho = (-dGc_S) * I_cond_closed(hJ)
        g_J = (hJ - 1.0) * c_rho / c_gam
        return dict(hJ=hJ, dGc_S=dGc_S, c_rho=c_rho, c_gam=c_gam, g_J=g_J, g_III=rp['g_III'])

    j2_15 = eval_J2_asymptotics(0.15)
    j2_23 = eval_J2_asymptotics(0.23)
    j2_24 = eval_J2_asymptotics(0.24)
    j2_25 = eval_J2_asymptotics(0.25)
    j2_38m = eval_J2_asymptotics(0.3033258)
    j2_40 = eval_J2_asymptotics(0.40)
    assert j2_23['c_rho'] > 0.6 and j2_23['c_gam'] > 0.5 and abs(j2_23['g_J'] - 1.144135) < 1e-4
    assert j2_24['c_rho'] > 0.7 and j2_24['c_gam'] > 0.6 and abs(j2_24['g_J'] - 1.061874) < 1e-4
    assert abs(j2_25['dGc_S'] - (-0.38314)) < 1e-4 and abs(j2_25['c_rho'] - 0.806354) < 1e-4
    assert abs(j2_38m['g_J'] / j2_38m['g_III'] - 1.0) < 1e-5
    assert j2_40['c_gam'] < 0.0 and j2_40['hJ'] > 2.15
    print(f"  Exact J^2 sublinear crossover (h_J = 8*Delta_f - 1 = 2): p_(3/8) = {p_38:.8f} (g_III = {r_38['g_III']:.6f})")
    print(f"    det(1 - K_G(h_J)) changes sign across p_(3/8): {det_25:+.5f} (p=0.25) -> {det_35:+.5f} (p=0.35)")
    print("    [PASS] Closed-form Kubo kernel I_cond(h) verified vs real-time integral (<1e-6); I_cond(2)=2.")
    print(f"    Exact J^2 asymptotics below p_(3/8) (both drho/dT and C_v/T diverge as +T^(8*Df-3) => g_III undefined at J>0):")
    print(f"      p=0.15 (h_J={j2_15['hJ']:.5f}): c_rho={j2_15['c_rho']:+.5f}, c_gam={j2_15['c_gam']:+.5f} => g_J={j2_15['g_J']:.6f} vs g_III={j2_15['g_III']:.6f} ({j2_15['g_J']/j2_15['g_III']:.3f}x)")
    print(f"      p=0.23 (h_J={j2_23['hJ']:.5f}): c_rho={j2_23['c_rho']:+.5f}, c_gam={j2_23['c_gam']:+.5f} => g_J={j2_23['g_J']:.6f} vs g_III={j2_23['g_III']:.6f} ({j2_23['g_J']/j2_23['g_III']:.3f}x)")
    print(f"      p=0.24 (h_J={j2_24['hJ']:.5f}): c_rho={j2_24['c_rho']:+.5f}, c_gam={j2_24['c_gam']:+.5f} => g_J={j2_24['g_J']:.6f} vs g_III={j2_24['g_III']:.6f} ({j2_24['g_J']/j2_24['g_III']:.3f}x)")
    print(f"      p=0.25 (h_J={j2_25['hJ']:.5f}): dGc_S={j2_25['dGc_S']:+.5f}, c_rho={j2_25['c_rho']:+.5f}, c_gam={j2_25['c_gam']:+.5f} => g_J={j2_25['g_J']:.6f}")
    print(f"      Pole coalescence p->p_(3/8)- (0.3033258): g_J={j2_38m['g_J']:.6f} vs g_III={j2_38m['g_III']:.6f} (ratio={j2_38m['g_J']/j2_38m['g_III']:.6f})")
    print(f"      Above p_(3/8) (p=0.40, h_J={j2_40['hJ']:.5f}>2): c_gam={j2_40['c_gam']:+.5f} (<0, subleading to h=2 Schwarzian).")

    # (iv) Exact g_III(p) profile, global minimum, valid finite-J range, and p->1 asymptote
    gIII_0 = 108.0 / (9.0 * np.sqrt(3.0) * np.pi + 4.0 * np.pi**2)
    r_24 = solve_phase_iii_params(0.24)
    r_13 = solve_phase_iii_params(1.0 / 3.0)
    r_40 = solve_phase_iii_params(0.40)
    r_50 = solve_phase_iii_params(0.50)
    r_70 = solve_phase_iii_params(0.70)
    res_min = optimize.minimize_scalar(lambda p: solve_phase_iii_params(p)['g_III'], bounds=(0.55, 0.80), method='bounded')
    p_cross_38 = optimize.brentq(lambda p: solve_phase_iii_params(p)['g_III'] - r_38['g_III'], 0.80, 0.99)
    p_cross_g0 = optimize.brentq(lambda p: solve_phase_iii_params(p)['g_III'] - gIII_0, 0.90, 0.995)
    p_cross_gI = optimize.brentq(lambda p: solve_phase_iii_params(p)['g_III'] - gI_p0, 0.95, 0.999)
    p_cross_bi2201 = optimize.brentq(lambda p: solve_phase_iii_params(p)['g_III'] - 18.7075, 0.98, 0.99999)
    r_9999 = solve_phase_iii_params(0.9999)
    asymp_coeff = 3.0 / (4.0 * np.pi**4)
    assert abs(r_9999['Db'] * r_9999['g_III'] - asymp_coeff) < 2e-5
    print(f"  Exact g_III(p) profile (k=1/2):")
    print(f"    J=0 boundary g_III(0+) = 108/(9*sqrt(3)*pi+4*pi^2) = {gIII_0:.6f} | p_(3/8): {r_38['g_III']:.6f} | p=1/3: {r_13['g_III']:.6f} | p=0.40: {r_40['g_III']:.6f}")
    print(f"    Global min: {res_min.fun:.6f} at p={res_min.x:.4f}; finite-J valid range p in (p_(3/8), {p_cross_38:.4f}] has g_III <= {r_38['g_III']:.6f}")
    print(f"    Full J=0 range: g_III <= 1.2210 for p <= {p_cross_g0:.4f}; <= 1.9811 for p <= {p_cross_gI:.4f}")
    print(f"    p->1- asymptote: Delta_b * g_III -> 3/(4*pi^4) = {asymp_coeff:.7f} (at p=0.9999: {r_9999['Db']*r_9999['g_III']:.7f}); reaches Bi-2201 R_GGS=18.7 only at p={p_cross_bi2201:.6f}.")

    # 3C. Independent numerical verification via full finite-T Matsubara Schwinger-Dyson solver (arXiv:2203.16548 Eqs. 5-8)
    print("\n3C. Independent Matsubara Schwinger-Dyson verification of g_III(p), J-universality above p_(3/8), and finite-J breakdown below p_(3/8):")
    dtau_fix = 1.0 / 128.0
    betas = [32, 48, 64, 96, 128]
    def run_sd_series(p_sd, J_sd):
        sols = []
        prev = None
        for beta in betas:
            s = solve_2203_matsubara_sd(p_sd, 1.0 / beta, t=1.0, J=J_sd, N_tau=int(round(beta / dtau_fix)), tol=1e-10, init=prev)
            prev = s
            sols.append(s)
        Ts = np.array([s['T'] for s in sols])
        Es = np.array([s['E_tau'] for s in sols])
        gams = np.array([2.0 * (Es[i] - Es[i + 1]) / (Ts[i]**2 - Ts[i + 1]**2) for i in range(len(Ts) - 1)])
        T_mids = np.array([0.5 * (Ts[i] + Ts[i + 1]) for i in range(len(Ts) - 1)])
        aGs = []
        for s in sols:
            T_c = s['T']
            N_c = len(s['tau'])
            theta = 2.0 * np.pi * np.arange(N_c) / N_c
            Gc = np.zeros(N_c); Gc[1:] = -s['Gf_tau'][1:] * s['Gb_tau'][N_c - 1:0:-1]
            PiJ = np.zeros(N_c); PiJ[1:] = Gc[1:] * Gc[N_c - 1:0:-1]
            mask = (theta >= 1.3) & (theta <= np.pi)
            th_m = theta[mask]
            fS2 = (1.0 / np.pi) * (1.0 + 0.5 * (np.pi - th_m) / np.tan(0.5 * th_m))
            sl, _ = np.polyfit(fS2, np.log(PiJ[mask] * np.sin(0.5 * th_m)**2), 1)
            aGs.append(-sl / (16.0 * np.pi * T_c))
        aGs = np.array(aGs)
        gam0 = np.polyfit(T_mids[-3:], gams[-3:], 1)[1]
        aG0 = np.polyfit(Ts[-3:], aGs[-3:], 1)[1]
        # Also compute M=2 spin-glass stability coefficient 1 - (J^2/2)*chi(iw=0)^2 at lowest T (beta=128)
        s_low = sols[-1]
        N_l = len(s_low['tau'])
        Gf_p = s_low['Gf_tau'].copy(); Gf_p[0] = (0.5 - 0.5 * p_sd) - 1.0
        Gf_m = np.empty(N_l); Gf_m[0] = (0.5 - 0.5 * p_sd); Gf_m[1:] = -s_low['Gf_tau'][N_l - 1:0:-1]
        chi0 = (s_low['tau'][1] - s_low['tau'][0]) * float(np.sum(-Gf_p * Gf_m))
        sg_coeff_M2 = 1.0 - 0.5 * (J_sd**2) * (chi0**2)
        return dict(gam0=gam0, aG0=aG0, g_num=8.0 * aG0 / gam0, gams=gams, aGs=aGs, chi0=chi0, sg_coeff_M2=sg_coeff_M2)

    checks_sd = [
        (0.24, 0.0, r_24['g_III'], "strictly J=0 random-t check"),
        (0.40, 0.0, r_40['g_III'], "above p_(3/8) & p_c"),
        (0.50, 0.0, r_50['g_III'], "above p_(3/8) & p_c"),
        (0.70, 0.0, r_70['g_III'], "above p_(3/8) & p_c"),
        (0.70, 0.5, r_70['g_III'], "finite-J universality above p_(3/8)"),
        (0.70, 1.0, r_70['g_III'], "finite-J universality above p_(3/8)"),
    ]
    for p_sd, J_sd, g_ex, note in checks_sd:
        res_sd = run_sd_series(p_sd, J_sd)
        rel_err = (res_sd['g_num'] / g_ex - 1.0) * 100.0
        assert abs(rel_err) < 4.0, f"SD check failed at p={p_sd}, J={J_sd}: rel_err={rel_err:.2f}%"
        print(f"  p={p_sd:.2f}, J={J_sd:.1f} ({note}): gamma(0)={res_sd['gam0']:.4f}, alpha_G(0)={res_sd['aG0']:.5f} => g_num={res_sd['g_num']:.5f} vs exact g_III={g_ex:.5f} ({rel_err:+.2f}%)")

    # Demonstrate directly that turning on finite J at p=0.24 (< p_(3/8)) breaks g_III AND triggers spin-glass instability at M=2, J=1
    sd_24_J05 = run_sd_series(0.24, 0.5)
    sd_24_J10 = run_sd_series(0.24, 1.0)
    err_24_J05 = (sd_24_J05['g_num'] / r_24['g_III'] - 1.0) * 100.0
    err_24_J10 = (sd_24_J10['g_num'] / r_24['g_III'] - 1.0) * 100.0
    assert sd_24_J05['aGs'][-1] > sd_24_J05['aGs'][0] and err_24_J05 > 50.0
    assert sd_24_J10['aGs'][-1] > 2.0 * sd_24_J10['aGs'][0] and err_24_J10 > 100.0
    assert sd_24_J10['sg_coeff_M2'] < -0.30
    # Verify M=2 spin-glass stability at p=0.40 for J=0.5 and J=1.0 (T=1/128)
    s40_J05 = solve_2203_matsubara_sd(0.40, 1.0 / 128.0, t=1.0, J=0.5, N_tau=int(round(128.0 / dtau_fix)), tol=1e-10)
    s40_J10 = solve_2203_matsubara_sd(0.40, 1.0 / 128.0, t=1.0, J=1.0, N_tau=int(round(128.0 / dtau_fix)), tol=1e-10)
    def sg_coeff(s, p_val, J_val):
        Nl = len(s['tau'])
        Gp = s['Gf_tau'].copy(); Gp[0] = (0.5 - 0.5 * p_val) - 1.0
        Gm = np.empty(Nl); Gm[0] = (0.5 - 0.5 * p_val); Gm[1:] = -s['Gf_tau'][Nl - 1:0:-1]
        chi0 = (s['tau'][1] - s['tau'][0]) * float(np.sum(-Gp * Gm))
        return 1.0 - 0.5 * (J_val**2) * (chi0**2)
    sg40_05, sg40_10 = sg_coeff(s40_J05, 0.40, 0.5), sg_coeff(s40_J10, 0.40, 1.0)
    assert sg40_05 > 0.80 and sg40_10 > 0.45
    print(f"  [PASS] Direct finite-J breakdown of g_III at p=0.24 (< p_(3/8)):")
    print(f"         J=0.5: aG_eff rises {sd_24_J05['aGs'][0]:.3f}->{sd_24_J05['aGs'][-1]:.3f}, gamma rises {sd_24_J05['gams'][0]:.3f}->{sd_24_J05['gams'][-1]:.3f} => g_extrap={sd_24_J05['g_num']:.4f} ({err_24_J05:+.1f}% off g_III)")
    print(f"         J=1.0: aG_eff rises {sd_24_J10['aGs'][0]:.3f}->{sd_24_J10['aGs'][-1]:.3f}, gamma rises {sd_24_J10['gams'][0]:.3f}->{sd_24_J10['gams'][-1]:.3f} => g_extrap={sd_24_J10['g_num']:.4f} ({err_24_J10:+.1f}% off g_III); M=2 spin-glass coeff={sd_24_J10['sg_coeff_M2']:+.4f} < 0")
    print(f"  [PASS] At p=0.40 (> p_(3/8), p_c): M=2 spin-glass coeff is strictly positive at T=1/128: {sg40_05:+.4f} (J=0.5), {sg40_10:+.4f} (J=1.0).")

    # Also verify J^2-driven low-T divergence of C_v/T at p=0.15 (< p_{3/8}), J=1 vs saturation at J=0
    gams_15 = {}
    for J_sd in [0.0, 1.0]:
        sols = []; prev = None
        for beta in [32, 48, 128, 192]:
            s = solve_2203_matsubara_sd(0.15, 1.0 / beta, t=1.0, J=J_sd, N_tau=int(round(beta / dtau_fix)), tol=1e-10, init=prev)
            prev = s; sols.append(s)
        Ts = np.array([s['T'] for s in sols]); Es = np.array([s['E_tau'] for s in sols])
        gams_15[J_sd] = [
            2.0 * (Es[0] - Es[1]) / (Ts[0]**2 - Ts[1]**2),
            2.0 * (Es[2] - Es[3]) / (Ts[2]**2 - Ts[3]**2),
        ]
    ratio_J0 = gams_15[0.0][1] / gams_15[0.0][0]
    ratio_J1 = gams_15[1.0][1] / gams_15[1.0][0]
    assert ratio_J1 > 1.8 and ratio_J1 > ratio_J0 + 0.5
    print(f"  [PASS] Below p_(3/8) (p=0.15, h_J=1.771<2): cooling beta 32->192 boosts gamma(T) by {ratio_J1:.2f}x at J=1 "
          f"({gams_15[1.0][0]:.3f}->{gams_15[1.0][1]:.3f}) vs {ratio_J0:.2f}x at J=0 ({gams_15[0.0][0]:.3f}->{gams_15[0.0][1]:.3f}).")

    # 3D. Domain-consistent confrontation with cuprate data (restricted strictly to p > max(p_(3/8), p_c))
    print("\n3D. Domain-consistent comparison of finite-J large-M g_III (strictly for p > p_(3/8)=0.3033 and p > p_c~0.25-0.33):")
    print("  Note: LSCO (p=0.24), Bi-2212 (p=0.23), and Nd-LSCO (p=0.24) are WITHDRAWN from g_III comparison")
    print("        because p=0.23-0.24 < p_(3/8)=0.3033 (J^2 dominates; g_III undefined at finite J) and < p_c~0.25-0.33 (spin-glass phase at M=2).")
    R_bi2201_mean = 2.0 * R_GAS * 0.90 / (80.0 * 10.0e-3)   # Legros 2019 SI Sec. 10 (mean A1=0.90, gam=10) + Hartnoll-Mackenzie Fig. 2 (rho0~80)
    R_bi2201_fig2 = 2.0 * R_GAS * 0.74 / (80.0 * 10.0e-3)   # Single Martin 1990 crystal plotted in 2107.07802 Fig. 2 (A1=0.74, rho0~80)
    R_bi2201_low  = 2.0 * R_GAS * 0.70 / (85.0 * 12.0e-3)   # Conservative lower bound across quoted error bars (A1=0.70, rho0=85, gam=12)
    assert abs(R_bi2201_mean - 18.7075) < 0.05 and abs(R_bi2201_fig2 - 15.3818) < 0.05 and R_bi2201_low > 11.4
    print(f"  Bi-2201 p~0.40 (1805.02512 SI Sec. 10 + 2107.07802 Fig. 2; h_J=2.156>2, spin-glass stable):")
    print(f"    Legros two-crystal mean (A1=0.90, rho0=80, gam=10): R_GGS = {R_bi2201_mean:5.2f} ({R_bi2201_mean/r_40['g_III']:4.1f}x > g_III(0.40)={r_40['g_III']:.6f})")
    print(f"    Martin Fig. 2 crystal   (A1=0.74, rho0=80, gam=10): R_GGS = {R_bi2201_fig2:5.2f} ({R_bi2201_fig2/r_40['g_III']:4.1f}x > g_III(0.40))")
    print(f"    Conservative lower bound(A1=0.70, rho0=85, gam=12): R_GGS = {R_bi2201_low:5.2f} ({R_bi2201_low/r_40['g_III']:4.1f}x > g_III(0.40))")
    print("[PASS] Large-M time-reparameterization analysis verified cleanly across both Delta_f=1/4 and 1/4<Delta_f<1/2.")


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

    w_hi = np.concatenate([[1e-8], np.geomspace(1e-6, 120.0, 2000)])
    _, bir_flat = compute_B_and_BIR_grid(w_hi, np.ones_like(w_hi), 1.0)
    _, bir_frat_lim = compute_B_and_BIR_grid(w_hi, np.tanh(0.5 * w_hi) / (0.5 * w_hi), 1.0)
    assert abs(bir_flat - 2.0 * np.pi**2) < 1e-6
    assert abs(bir_frat_lim - np.pi**2) < 1e-6
    print(f"[PASS] Chebyshev B_IR limits: flat Re(sigma) = 2*pi^2 = {bir_flat:.6f}, flat S_sym = pi^2 = {bir_frat_lim:.6f}")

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

    m_cal30 = solve_2dysyk_matsubara(band_lsco, T=0.015, n_target=0.35, gp=2.0, mode=('fix_mb', 0.05**2), N_tau=2048)
    mu0_test = solve_2dysyk_matsubara(band_lsco, T=0.04, n_target=0.35, gp=2.0, mode=('fix_mb0', m_cal30['mb0_sq']), N_tau=2048, init=m_cal30)
    mfl_test = solve_2dysyk_matsubara(band_lsco, T=0.04, n_target=0.35, gp=2.0, mode=('fix_gamma', m_cal30['inv_gamma']), N_tau=2048, init=m_cal30)
    assert mu0_test['unstable'] and (not mfl_test['unstable']) and mfl_test['mb_sq'] > 0.02
    print(f"[PASS] u=0 instability vs fixed-length stabilization (LSCO p=0.30, T=0.04t): u=0 mb^2={mu0_test['mb_sq']:+.4f}<0 vs fixed-length mb={np.sqrt(mfl_test['mb_sq']):.4f}.")

    T_sc = [0.02, 0.04, 0.065]
    print("\nLSCO doping scan across p_vHs=0.143 (t=0.30 eV, t'=-0.17t, g'=2.0 t^3/2, J=t, v=0):")
    res_l = {}
    for p in [0.14, 0.24, 0.30]:
        r = solve_fixed_length_point(band_lsco, 0.30, p, 2.0, T_sc, v_val=0.0, J=1.0)
        res_l[p] = r
        print(f"  p={p:.2f}: A1_sq={r['A1_sq']:.3f} Ohm/K, rho0={r['rho0_sq']:+5.1f} Ohm, R^2={r['r2']:.5f}, m*_qp/m={r['m_qp']:.3f}, alpha_qp={r['alpha_qp']:.3f}, mb(T0)={r['mb0']:.4f}")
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

    sl_gr, g0_gr = np.polyfit([6.0, 12.0, 20.0, 25.0], [9.628, 10.663, 11.937, 12.595], 1)
    g_an_gr = np.mean([63.929, 63.599, 63.565, 63.823])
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
    assert abs(xi_el - 1.698) < 0.01 and r2_p12 > 0.98 and abs(p_best - 11.61) < 0.2
    assert xi_el / xi_in_25 > 2.65
    print(f"  v_F(N)/v_F(AN) = {vF_fs[idx_n]/vF_fs[idx_an]:.2f}x; Grissonnanche Table 2: alpha={sl_gr*1e12*HBAR/KB:.3f}, g0={g0_gr:.3f}, g_an={g_an_gr:.3f}, R_el={R_el_exp:.3f}x")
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
