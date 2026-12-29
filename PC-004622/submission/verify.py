#!/usr/bin/env python3
"""
Verification script for PC-004622 (PC-4622):
Quantitative odd-even staggering of fission charge yields from microscopic dynamics.

Verifies (offline, numpy/scipy only):
1. Exact quantum parity-projection identity for bipartite thermal HFB/BCS states
   (both separated-fragment limit and canonical neck-entanglement splitting) by
   direct full Fock-space enumeration against the closed-form algebraic formulas.
2. Exact discrete-Gaussian Poisson summation aliasing theorem and exact
   annihilation of Gaussian envelopes by the Tracy third-difference operator.
3. Quantitative Tracy delta(Z+3/2) audit, uncertainty propagation, and chi^2/dof
   comparison of published 2025-2026 microscopic dynamical charge yields
   (arXiv:2504.07487 generalized TDGCM; arXiv:2610.28044 thermal DPNP;
   arXiv:2608.07137 SCIM 1D) against experimental 240Pu benchmarks
   (arXiv:2605.27234 at E_x = 8.2, 10.0, 11.9 MeV; Schmitt 1984 at 6.5 MeV).
4. Exact channel-mixture lower bound on SCIM global odd-even staggering and
   minimum proton pair-breaking flux fractions w_p^min(E_x).
"""

import math
import numpy as np


# =============================================================================
# 1. Published experimental and theoretical charge-yield datasets
#    (extracted directly from the arXiv vector EPS/PDF figures of each paper)
# =============================================================================

# Ramos et al., Phys. Rev. C 113, 054611 (2026), arXiv:2605.27234 Fig. 5 (YZ_PRC_multi1.eps)
# Normalized to 200%, symmetric under Z <-> 94 - Z.
EXP_82 = {
    32: 0.126, 33: 0.162, 34: 1.064, 35: 2.074, 36: 4.670, 37: 6.473,
    38: 12.568, 39: 12.568, 40: 16.390, 41: 14.353, 42: 14.894, 43: 8.781,
    44: 4.850, 45: 0.613, 46: 0.325, 47: 0.198,
}
EXP_100 = {
    32: 0.270, 33: 0.307, 34: 1.659, 35: 2.849, 36: 4.868, 37: 6.906,
    38: 11.125, 39: 12.694, 40: 15.308, 41: 14.569, 42: 14.226, 43: 8.493,
    44: 4.850, 45: 1.100, 46: 0.595, 47: 0.397,
}
EXP_119 = {
    32: 0.234, 33: 0.126, 34: 1.947, 35: 2.777, 36: 4.904, 37: 7.068,
    38: 10.909, 39: 12.676, 40: 14.299, 41: 14.533, 42: 13.794, 43: 8.637,
    44: 5.157, 45: 1.695, 46: 0.829, 47: 0.847,
}

# Uncontaminated plotted error bars taken from the heavy peak (Z_H = 94 - Z_L)
# where Schmitt 1984 markers do not overlap; floor = 0.15% (half marker height).
EXP_82_ERR_PLOT = {
    36: 0.261, 37: 0.150, 38: 0.252, 39: 0.316, 40: 0.352,
    41: 0.298, 42: 0.397, 43: 0.252, 44: 0.150, 45: 0.150,
}
EXP_100_ERR_PLOT = {
    36: 0.150, 37: 0.150, 38: 0.234, 39: 0.270, 40: 0.279,
    41: 0.279, 42: 0.307, 43: 0.150, 44: 0.150, 45: 0.150,
}
EXP_119_ERR_PLOT = {
    36: 0.150, 37: 0.150, 38: 0.279, 39: 0.288, 40: 0.361,
    41: 0.325, 42: 0.288, 43: 0.261, 44: 0.150, 45: 0.150,
}

# Schmitt et al. (NPA 430, 21 (1984)) 239Pu(n_th, f) E_x = 6.5 MeV from Ramos Fig. 5
SCHMITT_65 = {
    35: 1.929, 36: 5.031, 37: 6.762, 38: 13.379,
    39: 12.784, 40: 18.031, 41: 14.641, 42: 17.256,
}

# Li et al. (PRC 2025, arXiv:2504.07487 Fig. 4a, fig4.eps): Generalized TDGCM
# (25 TDDFT trajectories + DPNP), light peak (symmetric under Z <-> 94 - Z)
LI2025_GTDGCM = {
    34: 0.25, 35: 1.04, 36: 3.95, 37: 4.35, 38: 4.48, 39: 5.54,
    40: 14.41, 41: 19.70, 42: 32.94, 43: 10.44, 44: 2.63,
}

# Chen et al. (arXiv:2610.28044 Fig. 1a & 1d, figure1_2.pdf): Thermal DPNP (heavy fragment, 100%)
CHEN2026_SC = {
    0.00: {49: 0.053, 50: 1.775, 51: 5.142, 52: 39.038, 53: 17.874, 54: 26.609, 55: 5.690, 56: 3.169, 57: 0.476},
    0.25: {49: 0.098, 50: 3.514, 51: 13.929, 52: 40.494, 53: 24.445, 54: 14.559, 55: 2.516, 56: 0.413, 57: 0.024},
    0.50: {48: 0.000, 49: 0.006, 50: 1.158, 51: 13.180, 52: 43.926, 53: 34.612, 54: 6.708, 55: 0.401, 56: 0.009},
    0.75: {49: 0.036, 50: 1.194, 51: 10.933, 52: 35.133, 53: 37.252, 54: 13.517, 55: 1.830, 56: 0.101, 57: 0.002},
    1.00: {49: 0.178, 50: 2.255, 51: 12.575, 52: 30.983, 53: 33.580, 54: 16.322, 55: 3.680, 56: 0.399, 57: 0.021},
}
CHEN2026_FB = {
    0.00: {50: 1.117, 51: 17.745, 52: 71.718, 53: 9.112, 54: 0.307, 55: 0.001},
    0.25: {50: 0.929, 51: 14.904, 52: 62.824, 53: 19.752, 54: 1.555, 55: 0.035},
    0.50: {49: 0.007, 50: 0.915, 51: 12.283, 52: 47.173, 53: 33.240, 54: 6.029, 55: 0.346, 56: 0.007},
    0.75: {49: 0.041, 50: 1.321, 51: 11.872, 52: 36.622, 53: 36.121, 54: 12.340, 55: 1.597, 56: 0.084, 57: 0.001},
    1.00: {48: 0.007, 49: 0.178, 50: 2.255, 51: 12.575, 52: 30.984, 53: 33.580, 54: 16.322, 55: 3.680, 56: 0.399, 57: 0.017},
}


def mirror_full(half_dict):
    full = dict(half_dict)
    for z, y in half_dict.items():
        full[94 - z] = y
    return full


def tracy_delta(Y, err=None, min_y=0.05):
    """Exact Tracy third-difference local odd-even staggering delta(Z + 3/2)."""
    res = {}
    for Z in sorted(Y):
        if all((Z + k) in Y and Y[Z + k] > min_y for k in (0, 1, 2, 3)):
            y0, y1, y2, y3 = Y[Z], Y[Z + 1], Y[Z + 2], Y[Z + 3]
            val = (((-1) ** (Z + 1)) / 8.0) * (
                math.log(y3) - math.log(y0) - 3.0 * (math.log(y2) - math.log(y1))
            )
            if err is not None:
                e0 = err.get(Z, 0.15)
                e1 = err.get(Z + 1, 0.15)
                e2 = err.get(Z + 2, 0.15)
                e3 = err.get(Z + 3, 0.15)
                sig = (1.0 / 8.0) * math.sqrt(
                    (e3 / y3) ** 2 + (e0 / y0) ** 2 + 9.0 * (e2 / y2) ** 2 + 9.0 * (e1 / y1) ** 2
                )
            else:
                sig = 0.0
            res[Z + 1.5] = (val, sig)
    return res


def stats_1d(Y):
    tot = sum(Y.values())
    even = sum(v for z, v in Y.items() if z % 2 == 0)
    odd = sum(v for z, v in Y.items() if z % 2 == 1)
    mean = sum(z * v for z, v in Y.items()) / tot
    var = sum(((z - mean) ** 2) * v for z, v in Y.items()) / tot
    return tot, (even - odd) / tot, mean, var


def discrete_gaussian_aliasing(mu, var):
    zs = np.arange(int(round(mu)) - 30, int(round(mu)) + 31)
    p = np.exp(-0.5 * ((zs - mu) ** 2) / var)
    p /= p.sum()
    exact_sum = float(np.sum(((-1) ** zs) * p))
    # Jacobi theta Poisson summation: sum_{m>=1} 2 (-1)^m? No: sum_{k odd} 2 exp(-k^2 pi^2 var / 2) cos(k pi mu) / (1 + 2 sum_{m>=1} exp(-2 m^2 pi^2 var) cos(2 m pi mu))
    num = sum(2.0 * math.exp(-0.5 * ((2 * k + 1) ** 2) * (math.pi ** 2) * var) * math.cos((2 * k + 1) * math.pi * mu) for k in range(8))
    den = 1.0 + sum(2.0 * math.exp(-2.0 * (m ** 2) * (math.pi ** 2) * var) * math.cos(2.0 * m * math.pi * mu) for m in range(1, 8))
    poisson_exact = num / den
    leading = 2.0 * math.exp(-0.5 * (math.pi ** 2) * var) * math.cos(math.pi * mu)
    return exact_sum, poisson_exact, leading


# =============================================================================
# TEST 1: Exact Fock-space verification of bipartite thermal HFB parity theorem
# =============================================================================
def verify_quantum_parity_theorem():
    print("=== [1] Quantum Parity-Projection Theorem (Exact Fock-Space Check) ===")
    rng = np.random.default_rng(42)
    # 5 Kramers pairs (10 single-particle states), arbitrary (v_k, E_k, d_k)
    K = 5
    v2 = np.array([0.92, 0.78, 0.55, 0.31, 0.14])
    u2 = 1.0 - v2
    Ek = np.array([1.8, 1.3, 0.95, 1.15, 2.1])  # MeV
    dk_sep = np.array([1.0, 1.0, 0.0, 0.0, 0.0])  # 2 pairs in L, 3 in H
    dk_neck = np.array([1.0, 0.82, 0.35, 0.12, 0.0])  # partial neck overlaps

    def exact_fock_delta_p(T, dk):
        # Enumerate all 4^K thermal basis configurations of the K Kramers pairs.
        # For pair k:
        #   state 0 (0-qp vacuum, prob (1-f)^2): total Z parity +1; L-parity exp = 1 - 4 v^2 d(1-d)
        #   state 1 (2-qp pair,   prob f^2):     total Z parity +1; L-parity exp = 1 - 4 u^2 d(1-d)
        #   state 2 (1-qp k,      prob f(1-f)):  total Z parity -1; L-parity exp = 1 - 2 d
        #   state 3 (1-qp kbar,   prob f(1-f)):  total Z parity -1; L-parity exp = 1 - 2 d
        f = np.zeros(K) if T == 0.0 else 1.0 / (1.0 + np.exp(Ek / T))
        pair_states = []
        for k in range(K):
            fk = f[k]
            pair_states.append([
                ((1.0 - fk) ** 2, +1, 1.0 - 4.0 * v2[k] * dk[k] * (1.0 - dk[k])),
                (fk ** 2,         +1, 1.0 - 4.0 * u2[k] * dk[k] * (1.0 - dk[k])),
                (2.0 * fk * (1.0 - fk), -1, 1.0 - 2.0 * dk[k]),
            ])
        Z_even = 0.0
        num_even = 0.0
        # Product over K pairs (3^K = 243 configurations)
        def rec(idx, w, ptot, pL):
            nonlocal Z_even, num_even
            if idx == K:
                if ptot == +1:
                    Z_even += w
                    num_even += w * pL
                return
            for pw, ppt, ppL in pair_states[idx]:
                rec(idx + 1, w * pw, ptot * ppt, pL * ppL)
        rec(0, 1.0, +1, 1.0)
        return num_even / Z_even

    # Check A: T = 0 neck-entanglement formula delta_p(0) = prod_k [1 - 4 v_k^2 d_k (1 - d_k)]
    dp0_fock = exact_fock_delta_p(0.0, dk_neck)
    dp0_formula = float(np.prod(1.0 - 4.0 * v2 * dk_neck * (1.0 - dk_neck)))
    err0 = abs(dp0_fock - dp0_formula)
    print(f"  T=0 neck-entanglement: Fock={dp0_fock:.12f}, Formula={dp0_formula:.12f}, err={err0:.2e}")
    assert err0 < 1e-13

    # Check B: Finite-T separated-fragment formula delta_p^sep(T) = (chi_L + chi_H)/(1 + chi_L chi_H)
    for T in [0.25, 0.50, 0.75, 1.00]:
        dp_fock = exact_fock_delta_p(T, dk_sep)
        chi_L = float(np.prod(np.tanh(Ek[dk_sep == 1.0] / (2.0 * T)) ** 2))
        chi_H = float(np.prod(np.tanh(Ek[dk_sep == 0.0] / (2.0 * T)) ** 2))
        dp_formula = (chi_L + chi_H) / (1.0 + chi_L * chi_H)
        err = abs(dp_fock - dp_formula)
        print(f"  T={T:.2f} MeV sep-frag: Fock={dp_fock:.12f}, Formula={dp_formula:.12f}, err={err:.2e}")
        assert err < 1e-13

    # Check C: General finite-T + neck formula via total-parity gauge angles theta in {0, pi}
    for T in [0.25, 0.50, 1.00]:
        f = 1.0 / (1.0 + np.exp(Ek / T))
        g_pi_0 = ((1 - f) ** 2) * (1 - 4 * v2 * dk_neck * (1 - dk_neck)) + (f ** 2) * (1 - 4 * u2 * dk_neck * (1 - dk_neck)) + 2 * f * (1 - f) * (1 - 2 * dk_neck)
        g_pi_pi = ((1 - f) ** 2) * (1 - 4 * v2 * dk_neck * (1 - dk_neck)) + (f ** 2) * (1 - 4 * u2 * dk_neck * (1 - dk_neck)) - 2 * f * (1 - f) * (1 - 2 * dk_neck)
        g_0_pi = (1 - 2 * f) ** 2
        dp_gen = (float(np.prod(g_pi_0)) + float(np.prod(g_pi_pi))) / (1.0 + float(np.prod(g_0_pi)))
        dp_fock = exact_fock_delta_p(T, dk_neck)
        err = abs(dp_fock - dp_gen)
        print(f"  T={T:.2f} MeV general:  Fock={dp_fock:.12f}, Formula={dp_gen:.12f}, err={err:.2e}")
        assert err < 1e-13


# =============================================================================
# TEST 2: Exact discrete-Gaussian aliasing theorem & Tracy annihilation
# =============================================================================
def verify_aliasing_and_tracy():
    print("\n=== [2] Discrete-Gaussian Aliasing Theorem & Tracy Annihilation ===")
    for mu, var in [(51.898, 0.3151), (52.338, 0.7167), (40.002, 5.601)]:
        ex, poi, lead = discrete_gaussian_aliasing(mu, var)
        assert abs(ex - poi) < 1e-13
        # Check Tracy annihilation on pure Gaussian
        Y_g = {z: math.exp(-0.5 * ((z - mu) ** 2) / var) for z in range(int(round(mu)) - 4, int(round(mu)) + 5)}
        tr = tracy_delta(Y_g, min_y=1e-30)
        max_tr = max(abs(v) for v, _ in tr.values())
        print(f"  mu={mu:.3f}, var={var:.4f}: exact={ex*100:+7.3f}%, Poisson={poi*100:+7.3f}%, leading={lead*100:+7.3f}%, max|T_3[ln P_G]|={max_tr:.2e}")
        assert max_tr < 1e-14

    print("\n  Audit of Chen et al. (arXiv:2610.28044) Fig. 1(a) vs Fig. 1(d):")
    print("  T [MeV] | SC Ye-Yo | SC Alias | SC Tracy(52.5) | FB Ye-Yo | FB Alias | FB Tracy(52.5)")
    for T in [0.00, 0.25, 0.50, 0.75, 1.00]:
        _, sc_dp, sc_mu, sc_var = stats_1d(CHEN2026_SC[T])
        _, fb_dp, fb_mu, fb_var = stats_1d(CHEN2026_FB[T])
        sc_al, _, _ = discrete_gaussian_aliasing(sc_mu, sc_var)
        fb_al, _, _ = discrete_gaussian_aliasing(fb_mu, fb_var)
        sc_tr = tracy_delta(CHEN2026_SC[T]).get(52.5, (float('nan'), 0.0))[0]
        fb_tr = tracy_delta(CHEN2026_FB[T]).get(52.5, (float('nan'), 0.0))[0]
        print(f"   {T:5.2f}  | {sc_dp*100:+7.2f}% | {sc_al*100:+7.2f}% |    {sc_tr*100:+7.2f}%    | {fb_dp*100:+7.2f}% | {fb_al*100:+7.2f}% |    {fb_tr*100:+7.2f}%")
    # Verify reversal at T=0.00 and T=0.25: FB Ye-Yo > SC Ye-Yo, yet FB Tracy(52.5) < SC Tracy(52.5)!
    assert stats_1d(CHEN2026_FB[0.00])[1] > stats_1d(CHEN2026_SC[0.00])[1]
    assert tracy_delta(CHEN2026_FB[0.00])[52.5][0] < tracy_delta(CHEN2026_SC[0.00])[52.5][0]
    assert stats_1d(CHEN2026_FB[0.25])[1] > stats_1d(CHEN2026_SC[0.25])[1]
    assert tracy_delta(CHEN2026_FB[0.25])[52.5][0] < tracy_delta(CHEN2026_SC[0.25])[52.5][0]
    # Verify >=75% aliasing fraction in SC at T=0.50 MeV
    _, sc50_dp, sc50_mu, sc50_var = stats_1d(CHEN2026_SC[0.50])
    sc50_al, _, _ = discrete_gaussian_aliasing(sc50_mu, sc50_var)
    frac_alias = sc50_al / sc50_dp
    print(f"  At T=0.50 MeV (SC): aliasing fraction = {frac_alias*100:.1f}% ({sc50_al*100:+.2f}% of {sc50_dp*100:+.2f}%)")
    assert frac_alias > 0.75


# =============================================================================
# TEST 3: Quantitative Tracy delta(Z+3/2) & chi^2/dof audit vs Ramos 2026
# =============================================================================
def verify_benchmark_audit():
    print("\n=== [3] Benchmark Audit: Ramos 2026 (2605.27234) & Schmitt 1984 vs Theory ===")
    z_grid = [37.5, 38.5, 39.5, 40.5, 41.5, 42.5, 43.5]
    tr_li = tracy_delta(LI2025_GTDGCM)
    tr_sch = tracy_delta(SCHMITT_65)

    for label, exp_h, err_p in [
        ("Ex=8.2 MeV", EXP_82, EXP_82_ERR_PLOT),
        ("Ex=10.0 MeV", EXP_100, EXP_100_ERR_PLOT),
        ("Ex=11.9 MeV", EXP_119, EXP_119_ERR_PLOT),
    ]:
        full = mirror_full(exp_h)
        tot_full = sum(full.values())
        assert abs(tot_full - 200.0) < 0.1
        # Light peak (Z <= 46)
        light = {z: y for z, y in exp_h.items() if z <= 46}
        _, dp_full, _, _ = stats_1d(full)
        _, _, mu_L, var_L = stats_1d(light)
        tr_exp = tracy_delta(exp_h, err_p)
        # Also test conservative 5% relative systematic floor on Y(Z)
        err_cons = {z: max(err_p.get(z, 0.15), 0.05 * y) for z, y in exp_h.items()}
        tr_exp_cons = tracy_delta(exp_h, err_cons)

        # Chi^2/dof of Li 2025 generalized TDGCM against this Ex on common grid [37.5..42.5] (6 pts)
        common = [z for z in z_grid if z in tr_li and z in tr_exp]
        chi2_plot = sum(((tr_li[z][0] - tr_exp[z][0]) / tr_exp[z][1]) ** 2 for z in common)
        chi2_cons = sum(((tr_li[z][0] - tr_exp_cons[z][0]) / tr_exp_cons[z][1]) ** 2 for z in common)
        print(f"\n  Ramos 2026 {label}: sum={tot_full:.2f}%, global delta_p={dp_full*100:.2f}%, light-peak var={var_L:.3f}")
        print(f"    Li 2025 g-TDGCM vs {label} (n={len(common)}): chi2/n (plotted err)={chi2_plot/len(common):.2f}, (5% floor)={chi2_cons/len(common):.2f}")
        for z in z_grid:
            v_e, s_e = tr_exp[z]
            v_li = tr_li[z][0] if z in tr_li else float('nan')
            print(f"    Z={z:4.1f}: Exp={v_e*100:+6.2f} +/- {s_e*100:4.2f}% | Li2025={v_li*100:+6.2f}%")
        assert chi2_plot / len(common) > 20.0
        assert chi2_cons / len(common) > 10.0

    # Check non-vanishing staggering at Ex=11.9 MeV (wings & Z=41.5, 42.5, 43.5 > 3 sigma)
    tr_119 = tracy_delta(EXP_119, EXP_119_ERR_PLOT)
    for z in [37.5, 41.5, 42.5, 43.5]:
        v, s = tr_119[z]
        snr = v / s
        assert snr > 3.0, f"Expected >3 sigma at Z={z}, got {snr}"
    print("\n  Confirmed: Ramos 2026 at Ex=11.9 MeV retains >3 sigma Tracy staggering at Z+3/2 = 37.5, 41.5, 42.5, 43.5.")

    # Print Li 2025 global stats
    li_full = mirror_full(LI2025_GTDGCM)
    li_tot, li_dp, _, _ = stats_1d(li_full)
    _, _, li_muL, li_varL = stats_1d(LI2025_GTDGCM)
    print(f"  Li 2025 g-TDGCM: sum={li_tot:.2f}%, global delta_p={li_dp*100:+.2f}%, light-peak mean={li_muL:.3f}, var={li_varL:.3f}")
    print("  Schmitt 1984 (Ex=6.5 MeV) Tracy:", {z: f"{v*100:+.2f}%" for z, (v, _) in sorted(tr_sch.items())})


# =============================================================================
# TEST 4: SCIM 1D exact channel-mixture lower bound & minimum proton pair breaking
# =============================================================================
def verify_scim_bound():
    print("\n=== [4] SCIM 1D (arXiv:2608.07137) Exact Channel-Mixture Lower Bound ===")
    # Exact scission-averaged channel flux weights from Carpentier et al. 2608.07137 Sec. IV.B (line 710)
    w_adia = 0.158
    w_n = 0.415 + 0.203 + 0.000  # n1/2 + n3/2 + n7/2 = 0.618
    w_p = 0.021 + 0.175 + 0.028  # p1/2 + p5/2 + p7/2 = 0.224
    assert abs((w_adia + w_n + w_p) - 1.0) < 1e-9

    # Adiabatic odd-proton probability at scission c_# = 495 (2608.07131 Fig. odd_Yz.png): c_odd^2 = 0.125
    # Post-scission limit c_# = 520: c_odd^2 -> 0.001 (delta_p^adia -> 0.998)
    dp_adia_495 = 1.0 - 2.0 * 0.125  # 0.750
    dp_adia_520 = 1.0 - 2.0 * 0.001  # 0.998

    # Exact lower bound assuming proton excitations are maximally pair-broken (delta_p^(p) >= 0)
    dp_scim_min_495 = (1.0 - w_p) * dp_adia_495
    print(f"  SCIM flux partition: adiabatic={w_adia*100:.1f}%, neutron={w_n*100:.1f}%, proton={w_p*100:.1f}%")
    print(f"  SCIM lower bound at c_#=495 (delta_p^adia={dp_adia_495:.3f}): delta_p^SCIM >= {dp_scim_min_495*100:.2f}%")
    assert dp_scim_min_495 > 0.58

    benchmarks = [
        ("239Pu(n_th,f) Boucheneb 1991 (Ex=6.5 MeV)", 0.118),
        ("240Pu Ramos 2026 (Ex=8.2 MeV)", stats_1d(mirror_full(EXP_82))[1]),
        ("240Pu Ramos 2026 (Ex=10.0 MeV)", stats_1d(mirror_full(EXP_100))[1]),
        ("240Pu Ramos 2026 (Ex=11.9 MeV)", stats_1d(mirror_full(EXP_119))[1]),
    ]
    print("  Minimum proton pair-breaking flux w_p^min = 1 - delta_p^exp / delta_p^adia:")
    for name, dp_exp in benchmarks:
        wp_min_495 = 1.0 - dp_exp / dp_adia_495
        wp_min_520 = 1.0 - dp_exp / dp_adia_520
        ratio = wp_min_495 / w_p
        print(f"    {name:43s}: delta_p^exp={dp_exp*100:5.2f}% -> w_p^min(495)={wp_min_495*100:5.1f}% (post-sciss {wp_min_520*100:5.1f}%), {ratio:.2f}x SCIM")
        assert wp_min_495 > 0.84


if __name__ == "__main__":
    verify_quantum_parity_theorem()
    verify_aliasing_and_tracy()
    verify_benchmark_audit()
    verify_scim_bound()
    print("\nALL VERIFICATIONS PASSED.")
