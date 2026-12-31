#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons PC-9103 (PC-009103):
Color-number dependence of the f_0(500) pole beyond current bootstrap precision.

Uses ONLY Python standard library + numpy + scipy (no numba, no network, no external files).
Reproduces and asserts every quantitative result in SOLUTION.md and CHANGES.md across four parts:
  Part 1 (Model-independent): Quantitative forensic audit of arXiv:2611.16824 (GTB varying N_c),
                              including Gaussian tension & correlation sensitivity for LEC positivity.
  Part 2 (Model-independent): Exact dispersive partial-wave sum rules & Theorems 1-2
                              (universal positivity of xi_3; double breakdown of 2-loop IAM).
  Part 3 (Model-independent): Certified dual-LP massive-pion & chiral positivity + SVZ +
                              f_2(1275) + Bonanno TEK lattice bounds on (xi_2, xi_3, w_{J=0}, w_rho),
                              exact xi_2=0 crossover scales, m_S/f_pi sensitivities, and
                              comparison with prior RChT couplings (0904.4344, 1104.2849, 1107.3247, 1407.3750).
  Part 4 (Phenomenological / Unitarized RChT+ChPT): Closed-form analytic RChT(V+S+P+T(f_2))
                              + 1-loop ChPT + once-subtracted elastic unitarization fitted to
                              GKPY CFD (arXiv:1102.2183), tracking BOTH S0 poles to N_c = 100,
                              mapping the codimension-1 double-pole separatrix w_S^crit(m_S),
                              adversarial C_00 stress test, Roskies crossing sum rules, and
                              semi-local duality FESR F_n^{21}(N_c) (arXiv:1009.6204 Eq. 13).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import math
import time
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog, root, least_squares
from scipy.special import iv
from scipy.stats import norm

t_global = time.perf_counter()


# =============================================================================
# PART 1: FORENSIC QUANTITATIVE AUDIT OF arXiv:2611.16824 (GTB VARYING N_c)
# =============================================================================
def run_part1_gtb_audit():
    print("============================================================================")
    print("PART 1 (MODEL-INDEPENDENT): FORENSIC AUDIT OF arXiv:2611.16824 (GTB)")
    print("============================================================================")
    # 1.1 Exact conformal grid from official gtb_Nc.ipynb (M=100, nu0=-20, m_pi=140 MeV)
    m_pi_gtb = 0.140
    nu0, M_grid = -20.0, 100
    k = np.arange(1, M_grid + 1)
    s_grid = nu0 + (8.0 - 2.0 * nu0) / (1.0 + np.cos((k - 0.5) * np.pi / M_grid))
    E_grid = np.sqrt(s_grid) * m_pi_gtb
    s0_mpi2 = (2.0 / m_pi_gtb) ** 2
    n0 = int(np.sum(s_grid <= s0_mpi2))
    assert n0 == 79

    def dE_at(E_val):
        idx = int(np.argmin(np.abs(E_grid - E_val)))
        return idx + 1, E_grid[idx], 0.5 * (E_grid[idx + 1] - E_grid[idx - 1])

    k_rho, E_rho_g, dE_rho = dE_at(0.78)
    k_S,   E_S_g,   dE_S   = dE_at(0.933)
    k_f2,  E_f2_g,  dE_f2  = dE_at(1.16)
    # Nyquist crossing Gamma_rho(Nc)/2 == dE_rho (GTB_Nc.tex Eq. 5.69: Gamma_rho = 0.48/Nc - 0.08/Nc^2 GeV)
    a_q = dE_rho * 1000.0
    Nc_nyq_rho = (240.0 + math.sqrt(240.0**2 - 4.0 * a_q * 40.0)) / (2.0 * a_q)
    a_f2 = dE_f2 * 1000.0
    Nc_nyq_f2 = (580.0 + math.sqrt(580.0**2 - 4.0 * a_f2 * 760.0)) / (2.0 * a_f2)
    pts_11 = (240.0 / 11.0 - 40.0 / 11.0**2) / a_q
    pts_12 = (240.0 / 12.0 - 40.0 / 12.0**2) / a_q
    assert abs(dE_rho * 1000.0 - 21.08) < 0.05
    assert 11.1 < Nc_nyq_rho < 11.3
    print(f"1.1 Conformal-grid Nyquist breakdown (gtb_Nc.ipynb: M=100, nu0=-20, n0={n0}/100):")
    print(f"    dE(m_rho=0.78 GeV) = {dE_rho*1000:.2f} MeV | dE(m_S=0.933 GeV) = {dE_S*1000:.2f} MeV | dE(m_f2=1.16 GeV) = {dE_f2*1000:.2f} MeV")
    print(f"    Gamma_rho/2 = dE(m_rho) at N_c = {Nc_nyq_rho:.2f} ({pts_11:.2f} pts at Nc=11, {pts_12:.2f} pts at Nc=12); f_2 crosses at N_c = {Nc_nyq_f2:.2f}")

    # 1.2 Large-Nc positivity tension in GTB extrapolated LECs (GTB_Nc.tex Eqs. 4.56-4.60, 5.68)
    fpi_3_gtb = 92.0 / 140.0
    c10_W = 1.0 / (8.0 * np.pi**2 * fpi_3_gtb**2)
    c00_W = c10_W / 3.0
    assert abs(c10_W - 0.02933) < 1e-4 and abs(c00_W - 0.00978) < 1e-4
    # Exact factor-of-16 typo check in Appendix A Eq. (A.1) vs Weinberg scattering length a0^0
    a00_W = 7.0 / (32.0 * math.pi * fpi_3_gtb**2)
    a00_A1 = 4.0 * math.pi * (5.0 * c00_W + (16.0 / 3.0) * c10_W)
    assert abs(a00_A1 / a00_W - 16.0) < 1e-12

    m_rho_gtb = 0.78
    M2_gtb = (m_rho_gtb / m_pi_gtb) ** 2
    m2_r = (m_pi_gtb / m_rho_gtb) ** 2
    gt2_ub = 1.0 / (1.0 - (4.0 / 3.0) * m2_r)
    sig_r, zm4_r = (4.0 / 3.0) * m2_r, 1.0 - 4.0 * m2_r
    gt2p_ub = zm4_r / ((1.0 - sig_r) * (zm4_r - (1.0 - sig_r) * math.log(2.0 - 4.0 * m2_r)))

    # Route A (c_mn, Eqs. 4.56-4.57) and Route B (bar_ell_i,inf & lambda*Nc, Eqs. 4.60a-b)
    gt2_c0  = M2_gtb * (-0.0009 + 1.25 * 0.0049) / 0.09
    gt2p_c0 = M2_gtb * (2.0 * 0.0049) / 0.09
    xi2_c0  = (44.0 * gt2_c0 - 19.0 * gt2p_c0) / 24.0

    l1_0, l1_e = -1.91, 0.73
    l2_0, l2_e = +2.51, 0.56
    lam_0, lam_e = 0.0662, 0.016
    gt2_l0  = (2.0 / (3.0 * np.pi)) * M2_gtb * lam_0 * (l1_0 + 3.0 * l2_0)
    gt2p_l0 = (8.0 / (3.0 * np.pi)) * M2_gtb * lam_0 * l2_0
    xi2_l0  = (1.0 / (9.0 * np.pi)) * M2_gtb * lam_0 * (11.0 * l1_0 + 14.0 * l2_0)
    assert abs(xi2_l0 - (44.0 * gt2_l0 - 19.0 * gt2p_l0) / 24.0) < 1e-12

    rng = np.random.default_rng(42)
    N_mc = 200000
    M2_s = (rng.normal(0.78, 0.05, N_mc) / m_pi_gtb) ** 2
    c10_s = rng.normal(0.09, 0.02, N_mc)
    c20_s = rng.normal(-0.0009, 0.0008, N_mc)
    c02_s = rng.normal(0.0049, 0.0008, N_mc)
    msk = c10_s > 0.01
    gt2_c_mc = M2_s[msk] * (c20_s[msk] + 1.25 * c02_s[msk]) / c10_s[msk]
    p_viol_c = float(np.mean(gt2_c_mc > gt2_ub))

    l1_s, l2_s, lam_s = rng.normal(l1_0, l1_e, N_mc), rng.normal(l2_0, l2_e, N_mc), rng.normal(lam_0, lam_e, N_mc)
    gt2_l_mc  = (2.0 / (3.0 * np.pi)) * M2_s * lam_s * (l1_s + 3.0 * l2_s)
    gt2p_l_mc = (8.0 / (3.0 * np.pi)) * M2_s * lam_s * l2_s
    p_viol_l  = float(np.mean(gt2_l_mc > gt2_ub))
    p_viol_lp = float(np.mean(gt2p_l_mc > gt2p_ub))

    # Scale-free check & exact z-score / correlation sensitivity (no covariance published in 2611.16824)
    fpi_lat, fpi_lat_e = 0.0713, 0.0034
    lamM2_lat = 1.0 / (32.0 * np.pi * fpi_lat**2)
    l_comb_max = gt2_ub / ((2.0 / (3.0 * np.pi)) * lamM2_lat)
    l_comb_max_err = l_comb_max * 2.0 * (fpi_lat_e / fpi_lat)
    l_comb_gtb = l1_0 + 3.0 * l2_0
    l_comb_err = math.hypot(l1_e, 3.0 * l2_e)
    z_indep = (l_comb_gtb - l_comb_max) / l_comb_err
    z_indep_lat = (l_comb_gtb - l_comb_max) / math.hypot(l_comb_err, l_comb_max_err)
    p_indep = float(norm.cdf(z_indep))
    p_indep_lat = float(norm.cdf(z_indep_lat))
    sig_pos1 = l1_e + 3.0 * l2_e
    sig_neg1 = abs(3.0 * l2_e - l1_e)
    z_pos1 = (l_comb_gtb - l_comb_max) / sig_pos1
    z_neg1 = (l_comb_gtb - l_comb_max) / sig_neg1
    z_pos1_lat = (l_comb_gtb - l_comb_max) / math.hypot(sig_pos1, l_comb_max_err)
    z_neg1_lat = (l_comb_gtb - l_comb_max) / math.hypot(sig_neg1, l_comb_max_err)
    rho_2sig = (((l_comb_gtb - l_comb_max) / 2.0) ** 2 - l1_e**2 - 9.0 * l2_e**2) / (6.0 * l1_e * l2_e)
    rho_3sig = (((l_comb_gtb - l_comb_max) / 3.0) ** 2 - l1_e**2 - 9.0 * l2_e**2) / (6.0 * l1_e * l2_e)
    rho_2sig_lat = (((l_comb_gtb - l_comb_max) / 2.0) ** 2 - l_comb_max_err**2 - l1_e**2 - 9.0 * l2_e**2) / (6.0 * l1_e * l2_e)
    rho_3sig_lat = (((l_comb_gtb - l_comb_max) / 3.0) ** 2 - l_comb_max_err**2 - l1_e**2 - 9.0 * l2_e**2) / (6.0 * l1_e * l2_e)
    assert gt2_c0 > gt2_ub and gt2_l0 > gt2_ub and 0.91 < p_viol_c < 0.94 and 0.92 < p_viol_l < 0.94
    assert abs(z_indep - 1.694) < 0.01 and abs(z_indep_lat - 1.680) < 0.01
    print(f"1.2 Large-N positivity tension in 2611.16824 extrapolated LECs (bounds: gt2 <= {gt2_ub:.4f}, gt2' <= {gt2p_ub:.4f}):")
    print(f"    Route A (c_mn):      gt2 = {gt2_c0:.3f} [P>{gt2_ub:.3f}: {p_viol_c*100:.1f}% indep. Gauss], gt2' = {gt2p_c0:.3f}, xi_2 = {xi2_c0:+.3f}")
    print(f"    Route B (bar_ell):   gt2 = {gt2_l0:.3f} [P>{gt2_ub:.3f}: {p_viol_l*100:.1f}% indep. Gauss], gt2' = {gt2p_l0:.3f} [P>{gt2p_ub:.3f}: {p_viol_lp*100:.1f}%], xi_2 = {xi2_l0:+.3f}")
    print(f"    Scale-free check:    bar_ell_1,inf + 3*bar_ell_2,inf = {l_comb_gtb:.2f} +/- {l_comb_err:.2f} vs ceiling <= {l_comb_max:.2f} +/- {l_comb_max_err:.2f}")
    print(f"    Tension (indep rho=0): z = {z_indep:.2f} sigma (P={p_indep*100:.1f}% fixed ceil) | z = {z_indep_lat:.2f} sigma (P={p_indep_lat*100:.1f}% w/ lattice err)")
    print(f"    Corr. sensitivity:   rho in [-1,+1] spans z = {z_pos1:.2f}..{z_neg1:.2f} sigma ({z_pos1_lat:.2f}..{z_neg1_lat:.2f} w/ lat err); z>=2: rho<={rho_2sig:+.3f} ({rho_2sig_lat:+.3f} w/ lat), z>=3: rho<={rho_3sig:+.3f} ({rho_3sig_lat:+.3f} w/ lat)")

    # 1.3 D0q RG systematic (GTB_Nc.tex Eqs. 3.34-3.35 vs gtb_Nc.ipynb Cell 22 FF0_D0q)
    nf = 2.0
    alpha_rat = 0.327631 / 0.60
    CF12 = (12**2 - 1.0) / 24.0
    p12 = 2.0 * (4.0 * CF12 + nf) / (11.0 * 12.0 - 2.0 * nf)
    Fq12_code = nf / (4.0 * CF12 + nf)
    Fq12_rg = Fq12_code + (0.8 - Fq12_code) * (alpha_rat ** p12)
    assert abs(Fq12_code / Fq12_rg - 0.120) < 0.01
    print(f"1.3 D0q RG systematic: p(Nc->inf) = 4/11 = {4/11:.4f}; at Nc=12 code imposes F_q(0)={Fq12_code:.4f} vs RG {Fq12_rg:.4f} (ratio {Fq12_code/Fq12_rg:.3f}, for illus. alpha_s(mu0)=0.60, F_q(0,mu0)=0.8)")
    print("    S0 saturation check: GTB Fig. 11 second pole widens to Gamma_{S0,2}(inf) = 0.64 +/- 0.04 GeV (contradicting narrow q-qbar O(1/Nc)).\n")


# =============================================================================
# PART 2: EXACT DISPERSIVE SUM RULES & THEOREMS 1-2 (1-LOOP & 2-LOOP IAM)
# =============================================================================
def run_part2_exact_theorems():
    print("============================================================================")
    print("PART 2 (MODEL-INDEPENDENT): EXACT SUM RULES & THEOREMS 1-2")
    print("============================================================================")
    # 2.1 Exact chiral partial-wave projections
    mu, w = np.polynomial.legendre.leggauss(16)
    w0 = 0.5 * w
    def avg_I0_l0(fn):
        s = np.ones_like(mu); t = -0.5 * (1.0 - mu); u = -0.5 * (1.0 + mu)
        return float(np.sum(w0 * (3.0 * fn(s, t) + 3.0 * fn(s, u) - fn(t, u))))
    c1 = avg_I0_l0(lambda x, y: x + y)
    c2_20 = avg_I0_l0(lambda x, y: x**2 + y**2)
    c2_21 = avg_I0_l0(lambda x, y: 2.0 * x * y)
    c3_30 = avg_I0_l0(lambda x, y: x**3 + y**3)
    c3_31 = avg_I0_l0(lambda x, y: x**2 * y + y**2 * x)
    fr = lambda x: Fraction(x).limit_denominator(1000)
    assert fr(c1) == 4 and fr(c2_20 / c1) == Fraction(11, 6) and fr(c2_21 / (2 * c1)) == Fraction(-19, 24)
    assert fr(c3_30 / c1) == Fraction(5, 4) and fr(c3_31 / c1) == Fraction(-5, 24)
    print(f"2.1 Exact I=0, l=0 chiral sum rules: xi_2 = (44 gt2 - 19 gt2')/24 = (11 E - 8 O)*M^2/(6 g10); xi_3 = (5/24)(6 gt3 - gt31)")
    print(f"    1-loop IAM turnaround criterion: xi_2 > 0  <=>  E/O > 8/11 = {8/11:.4f}  <=>  gt2'/gt2 < 44/19 = {44/19:.4f}")

    # 2.2 Theorem 1: Universal positivity of xi_3 via X_{3,1} = <J^2(J^2-6)/m^6> = 0
    weights_J = [(J, (6 - J * (J + 1)) * (1.0 - J * (J + 1) / 12.0)) for J in range(101)]
    assert all(val >= -1e-15 for _, val in weights_J)
    assert weights_J[0][1] == 6.0 and abs(weights_J[1][1] - 10.0 / 3.0) < 1e-14
    assert weights_J[2][1] == 0.0 and weights_J[3][1] == 0.0 and weights_J[4][1] > 0
    print(f"2.2 Theorem 1 verified: (6 - J(J+1))(1 - J(J+1)/12) >= 0 for all integer J in [0, 100]")
    print(f"    First weights (J=0..5): {[round(weights_J[J][1], 4) for J in range(6)]}  ==>  xi_3 > 0 universally!")

    # 2.3 Theorem 2: Double breakdown of 2-loop IAM (false positives on ZERO-scalar amplitudes & false negative on pure scalar)
    def extract_chiral(M_func, M2=1.0, r=0.08):
        th = np.linspace(0, 2 * np.pi, 64, endpoint=False)
        z = r * np.exp(1j * th)
        Z1, Z2 = np.meshgrid(z, z, indexing='ij')
        V = M_func(Z1, Z2)
        C = lambda a, b: float(np.real(np.mean(V * (Z1**(-a)) * (Z2**(-b)))))
        g10, g20, g21, g30, g31 = C(1, 0), C(2, 0), 0.5 * C(1, 1), C(3, 0), C(2, 1)
        gt2, gt2p, gt3, gt31 = g20 * M2 / g10, 2 * g21 * M2 / g10, g30 * M2**2 / g10, g31 * M2**2 / g10
        xi2 = (44 * gt2 - 19 * gt2p) / 24.0
        xi3 = (5.0 / 24.0) * (6 * gt3 - gt31)
        a_q, b_q = xi2**2 - xi3, -xi2
        disc = b_q**2 - 4 * a_q
        roots = sorted([x for x in [(-b_q + math.sqrt(disc)) / (2 * a_q), (-b_q - math.sqrt(disc)) / (2 * a_q)] if x > 0]) if (disc >= 0 and abs(a_q) > 1e-12) else []
        return xi2, xi3, xi3 - xi2**2, roots

    M_V_UV = lambda s, u: ((1.0 + 2 * u) / (1.0 - s)) * (1e8 / (1e8 - u)) + ((1.0 + 2 * s) / (1.0 - u)) * (1e8 / (1e8 - s)) - 2.0
    def M_RChT_rho(s, t, GV2):
        u = -s - t
        A = lambda a, b, c: a + GV2 * (b * (a - c) / (1.0 - b) + c * (a - b) / (1.0 - c))
        return 0.5 * (A(s, t, u) + A(t, s, u))
    a0_st = math.log(2.0)
    M_st = lambda s, u: 1.0 / ((1.0 - s) * (1.0 - u)) - a0_st * (1.0 / (1.0 - s) + 1.0 / (1.0 - u)) - (1.0 - 2 * a0_st)
    M_sc = lambda s, u: 1.0 / (1.0 - s) + 1.0 / (1.0 - u) - 2.0

    r_V = extract_chiral(M_V_UV)
    r_rho = extract_chiral(lambda s, t: M_RChT_rho(s, t, 0.55**2))
    r_st = extract_chiral(M_st)
    r_sc = extract_chiral(M_sc)
    assert abs(r_V[0] + 4/9) < 1e-6 and abs(r_V[1] - 5/18) < 1e-6 and abs(r_V[3][0] - 7.256) < 0.01
    assert r_rho[2] > 0 and len(r_rho[3]) == 1
    assert r_st[2] > 0 and abs(r_st[3][0] - 56.13) < 0.05
    assert r_sc[3] == []  # false negative on genuine single scalar!

    # Massive-pion (m_pi=139.57 MeV, m_rho=775.3 MeV) check of Theorem 2 on massive st-pole & RChT rho
    m2_phys = (0.13957 / 0.7753) ** 2
    alpha_m = math.log(2.0 - 4.0 * m2_phys) / (1.0 - 4.0 * m2_phys)
    def extract_massive_I0(fn):
        th = np.linspace(0, 2 * np.pi, 64, endpoint=False)
        sc = 0.08 * np.exp(1j * th)
        xq, wq = np.polynomial.legendre.leggauss(16)
        vals = []
        for sv in sc:
            tv = -0.5 * (sv - 4 * m2_phys) * (1.0 - xq)
            uv = -0.5 * (sv - 4 * m2_phys) * (1.0 + xq)
            vals.append(0.5 * np.sum(wq * (3 * fn(sv, tv) + 3 * fn(sv, uv) - fn(tv, uv))))
        vals = np.array(vals)
        c1 = float(np.real(np.mean(vals * sc**(-1))))
        c2 = float(np.real(np.mean(vals * sc**(-2))))
        c3 = float(np.real(np.mean(vals * sc**(-3))))
        xi2_m, xi3_m = c2 / c1, c3 / c1
        a_q, b_q = xi2_m**2 - xi3_m, -xi2_m
        disc = b_q**2 - 4 * a_q
        roots = sorted([x for x in [(-b_q + math.sqrt(disc)) / (2 * a_q), (-b_q - math.sqrt(disc)) / (2 * a_q)] if x > 0]) if disc >= 0 else []
        return xi2_m, xi3_m, xi3_m - xi2_m**2, roots

    M_st_m = lambda s, t: 1.0 / ((1.0 - s) * (1.0 - t)) - alpha_m * (1.0 / (1.0 - s) + 1.0 / (1.0 - t))
    def M_rho_m(s, t, GV2):
        u = 4 * m2_phys - s - t
        A = lambda a, b, c: (a - m2_phys) + GV2 * (b * (a - c) / (1.0 - b) + c * (a - b) / (1.0 - c))
        return 0.5 * (A(s, t, u) + A(t, s, u))
    rm_st = extract_massive_I0(M_st_m)
    rm_rho = extract_massive_I0(lambda s, t: M_rho_m(s, t, 0.35))
    assert rm_st[2] > 0 and abs(rm_st[3][0] - 40.27) < 0.1
    assert rm_rho[2] > 0 and abs(rm_rho[3][0] - 6.82) < 0.05

    print("2.3 Theorem 2 verified (2-loop IAM false positives & false negative):")
    print(f"    [False+] Chiral M_{{V,UV}} (0 scalars):      xi2={r_V[0]:+.4f}, xi3={r_V[1]:+.4f}, D2={r_V[2]:+.4f} -> fake pole s+/M^2={r_V[3][0]:.3f}")
    print(f"    [False+] Chiral RChT rho GV=0.55f (0 sc): xi2={r_rho[0]:+.4f}, xi3={r_rho[1]:+.4f}, D2={r_rho[2]:+.4f} -> fake pole s+/M^2={r_rho[3][0]:.3f}")
    print(f"    [False+] Chiral st-pole (0 scalars):      xi2={r_st[0]:+.4f}, xi3={r_st[1]:+.4f}, D2={r_st[2]:+.4f} -> fake pole s+/M^2={r_st[3][0]:.2f}")
    print(f"    [False+] Massive st-pole (m_pi=140 MeV):  xi2={rm_st[0]:+.4f}, xi3={rm_st[1]:+.4f}, D2={rm_st[2]:+.4f} -> fake pole s+/M^2={rm_st[3][0]:.2f}")
    print(f"    [False+] Massive RChT rho GV^2=0.35f^2:   xi2={rm_rho[0]:+.4f}, xi3={rm_rho[1]:+.4f}, D2={rm_rho[2]:+.4f} -> fake pole s+/M^2={rm_rho[3][0]:.2f}")
    print(f"    [False-] Pure spin-0 scalar (m_S=1):      xi2={r_sc[0]:+.4f}, xi3={r_sc[1]:+.4f} -> real positive roots={r_sc[3]} (missed!)\n")


# =============================================================================
# PART 3: CERTIFIED DUAL-LP MASSIVE-PION & CHIRAL POSITIVITY + SVZ + f_2 BOUNDS
# =============================================================================
_BINOM_CACHE = {}

def _binom_table(N):
    b = np.zeros((N + 1, N + 1))
    for n in range(N + 1):
        b[n, 0] = 1.0
        for k in range(1, n + 1):
            b[n, k] = b[n - 1, k - 1] + b[n - 1, k]
    return b

def _poly2d_mul(A, B, N):
    out = np.zeros((N + 1, N + 1))
    for a1 in range(N + 1):
        for b1 in range(N + 1 - a1):
            v = A[a1, b1]
            if v == 0.0:
                continue
            for a2 in range(N + 1 - a1 - b1):
                mb2 = N - a1 - b1 - a2
                out[a1 + a2, b1:b1 + mb2 + 1] += v * B[a2, :mb2 + 1]
    return out

def _legendre_taylor(J, x0, N):
    p0 = np.zeros(N + 1); p0[0] = 1.0
    if J == 0: return p0
    p1 = np.zeros(N + 1); p1[0] = x0; p1[1] = 1.0
    if J == 1: return p1
    for n in range(1, J):
        xp1 = x0 * p1
        xp1[1:] += p1[:-1]
        p2 = ((2 * n + 1) * xp1 - n * p0) / (n + 1.0)
        p0, p1 = p1, p2
    return p1

def dispersion_kernels_2d(z, J, m2, n_max):
    if n_max not in _BINOM_CACHE:
        _BINOM_CACHE[n_max] = _binom_table(n_max)
    binom = _BINOM_CACHE[n_max]
    sig = (4.0 / 3.0) * m2
    zm4 = z - 4.0 * m2
    zs = z - sig
    x0 = 1.0 + 2.0 * sig / zm4
    PJ_c = _legendre_taylor(J, x0, n_max)
    PJ_t = PJ_c * ((2.0 / zm4) ** np.arange(n_max + 1))
    K1 = np.array([0.0] + [1.0 / (zs ** (k + 1)) for k in range(1, n_max + 1)])

    Mt = np.zeros((n_max + 1, n_max + 1))
    for a in range(1, n_max + 1):
        for b in range(0, n_max + 1 - a):
            Mt[a, b] = K1[a] * PJ_t[b]
    for b in range(1, n_max + 1):
        Mt[0, b] += PJ_c[0] * K1[b]

    Mu = np.zeros((n_max + 1, n_max + 1))
    for k in range(1, n_max + 1):
        fac = PJ_c[0] / (zs ** (k + 1))
        for a in range(k + 1):
            Mu[a, k - a] += fac * binom[k, a]

    PJu = np.zeros((n_max + 1, n_max + 1))
    for k in range(n_max + 1):
        fac = PJ_t[k] * ((-1.0) ** k)
        for a in range(k + 1):
            PJu[a, k - a] += fac * binom[k, a]

    Kfold = np.zeros((n_max + 1, n_max + 1))
    for k in range(1, n_max + 1):
        inv_z = 1.0 / (zs ** (k + 1))
        Kfold[k, 0] += inv_z
        Kfold[0, k] += inv_z
        for a in range(k + 1):
            Kfold[a, k - a] -= inv_z * binom[k, a]

    Mu += (-1.0 if (J % 2 == 1) else 1.0) * _poly2d_mul(PJu, Kfold, n_max)
    sc = Mt[1, 0]
    obs = np.array([1.0, Mt[2, 0] / sc, 0.5 * Mt[1, 1] / sc, Mt[3, 0] / sc, Mt[2, 1] / sc])
    nc = []
    for tot in range(2, n_max + 1):
        for k in range(1, tot // 2 + 1):
            n = tot - k
            if n > k:
                nc.append((Mt[n, k] - Mt[k, n]) / sc)
            nc.append(((Mt[n, k] - Mu[n, k]) + (Mt[k, n] - Mu[k, n])) / sc)
    return obs, np.array(nc), sc

def impact_param_kernel(ub, m2, n_max):
    sig = (4.0 / 3.0) * m2
    c = np.zeros(n_max + 1)
    if sig == 0.0:
        for k in range(n_max + 1):
            c[k] = (ub ** k) / (math.factorial(k) ** 2)
    else:
        if ub == 0.0:
            c[0] = 1.0
        else:
            arg = 2.0 * math.sqrt(ub * sig)
            I0 = iv(0, arg)
            for k in range(n_max + 1):
                c[k] = ((ub ** k) / math.factorial(k)) * (iv(k, arg) / ((ub * sig) ** (0.5 * k))) / I0
    Mt = np.zeros((n_max + 1, n_max + 1))
    Mt[1, :] = c
    obs = np.array([1.0, 0.0, 0.5 * Mt[1, 1], 0.0, 0.0])
    nc = []
    for tot in range(2, n_max + 1):
        for k in range(1, tot // 2 + 1):
            n = tot - k
            if n > k: nc.append(Mt[n, k] - Mt[k, n])
            nc.append(Mt[n, k] + Mt[k, n])
    return obs, np.array(nc)

def asymptotic_ray(n_max):
    Mt = np.zeros((n_max + 1, n_max + 1)); Mt[1, n_max - 1] = 1.0
    nc = []
    for tot in range(2, n_max + 1):
        for k in range(1, tot // 2 + 1):
            n = tot - k
            if n > k: nc.append(Mt[n, k] - Mt[k, n])
            nc.append(Mt[n, k] + Mt[k, n])
    return np.zeros(5), np.array(nc)

class BootstrapPool:
    def __init__(self, m2, n_max, m_cut, extra_states=None, svz_Lambda=None):
        u_base = np.linspace(0.0, 1.0, 37)[1:]
        im2_base = (1.0 / m_cut**2) * (u_base**2)
        if svz_Lambda is not None and 1.0 / svz_Lambda**2 < 1.0 / m_cut**2:
            iL2 = 1.0 / svz_Lambda**2
            im2_base = np.unique(np.concatenate([im2_base, [iL2, iL2 * (1 + 1e-7), iL2 * (1 - 1e-7)]]))
        self.base_meta = []
        b_obs, b_nc = [], []
        if extra_states:
            for (m_val, J_val, tag) in extra_states:
                o, nc, _ = dispersion_kernels_2d(m_val**2, J_val, m2, n_max)
                b_obs.append(o); b_nc.append(nc); self.base_meta.append(('state', m_val**2, J_val, tag))
        for J in range(0, 29):
            for im2 in im2_base:
                z = 1.0 / im2
                o, nc, _ = dispersion_kernels_2d(z, J, m2, n_max)
                b_obs.append(o); b_nc.append(nc); self.base_meta.append(('state', z, J, 'cont'))
        for ub in np.concatenate([[0.0], np.geomspace(1e-3, 1e4, 70)]):
            o, nc = impact_param_kernel(ub, m2, n_max)
            b_obs.append(o); b_nc.append(nc); self.base_meta.append(('impact', ub, -1, 'impact'))
        o_r, nc_r = asymptotic_ray(n_max)
        b_obs.append(o_r); b_nc.append(nc_r); self.base_meta.append(('ray', np.inf, -1, 'ray'))
        self.base_OBS = np.array(b_obs); self.base_NC = np.array(b_nc).T
        self.added_scan_idx = set()

        u_scan = np.linspace(0.0, 1.0, 55)[1:]
        im2_scan = (1.0 / m_cut**2) * (u_scan**2)
        if svz_Lambda is not None and 1.0 / svz_Lambda**2 < 1.0 / m_cut**2:
            iL2 = 1.0 / svz_Lambda**2
            im2_scan = np.unique(np.concatenate([im2_scan, [iL2 * (1 + 1e-8), iL2 * (1 - 1e-8)]]))
        scan_Js = list(range(0, 46)) + [50, 60, 80, 100, 150, 250]
        self.scan_meta = []; s_obs, s_nc = [], []
        for J in scan_Js:
            for im2 in im2_scan:
                z = 1.0 / im2
                o, nc, _ = dispersion_kernels_2d(z, J, m2, n_max)
                s_obs.append(o); s_nc.append(nc); self.scan_meta.append(('state', z, J, 'cont'))
        for ub in np.geomspace(1e-4, 1e6, 220):
            o, nc = impact_param_kernel(ub, m2, n_max)
            s_obs.append(o); s_nc.append(nc); self.scan_meta.append(('impact', ub, -1, 'impact'))
        self.scan_OBS = np.array(s_obs); self.scan_NC = np.array(s_nc).T

    def solve(self, obj_fn, sense='max', extra_eq_fns=None, extra_ub_fns=None, max_iter=15, tol=1e-7):
        s_obj = obj_fn(self.scan_OBS, self.scan_meta)
        s_c = -s_obj if sense == 'max' else s_obj
        s_eq = [fn(self.scan_OBS, self.scan_meta) for (fn, _) in (extra_eq_fns or [])]
        s_ub = [fn(self.scan_OBS, self.scan_meta) for (fn, _) in (extra_ub_fns or [])]
        scan_Aeq = np.vstack([self.scan_OBS[:, 0:1].T, self.scan_NC] + [v.reshape(1, -1) for v in s_eq])
        scan_Aub = np.vstack([v.reshape(1, -1) for v in s_ub]) if s_ub else None

        for it in range(max_iter):
            a_obj = obj_fn(self.base_OBS, self.base_meta)
            c = (-a_obj if sense == 'max' else a_obj).copy()
            eq_rows = [self.base_OBS[:, 0:1].T, self.base_NC]
            b_eq_list = [np.array([1.0]), np.zeros(self.base_NC.shape[0])]
            if extra_eq_fns:
                for fn, rhs in extra_eq_fns:
                    eq_rows.append(fn(self.base_OBS, self.base_meta).reshape(1, -1))
                    b_eq_list.append(np.array([rhs]))
            A_eq = np.vstack(eq_rows); b_eq = np.concatenate(b_eq_list)
            A_ub = np.vstack([fn(self.base_OBS, self.base_meta).reshape(1, -1) for fn, _ in extra_ub_fns]) if extra_ub_fns else None
            b_ub = np.array([rhs for _, rhs in extra_ub_fns], dtype=float) if extra_ub_fns else None

            low_idx = [i for i, (k, p1, p2, t) in enumerate(self.base_meta) if k == 'state' and p2 <= 4]
            r_s = np.max(np.abs(A_eq[:, low_idx]), axis=1)
            r_s[r_s < 1e-30] = 1.0
            A_eq_sc = A_eq / r_s[:, None]; b_eq_sc = b_eq / r_s
            c_s = np.maximum(1.0, np.max(np.abs(A_eq_sc), axis=0))
            if A_ub is not None:
                c_s = np.maximum(c_s, np.max(np.abs(A_ub), axis=0))
            res = linprog(c / c_s, A_ub=(A_ub / c_s[None, :] if A_ub is not None else None), b_ub=b_ub,
                          A_eq=A_eq_sc / c_s[None, :], b_eq=b_eq_sc, bounds=(0, None), method='highs')
            if not res.success:
                return None, -1.0, it + 1
            opt = -res.fun if sense == 'max' else res.fun
            y_eq = res.eqlin.marginals / r_s
            y_ub = res.ineqlin.marginals if A_ub is not None else None
            dual_sl = s_c - (y_eq @ scan_Aeq) - ((y_ub @ scan_Aub) if y_ub is not None else 0.0)
            rel_sl = dual_sl / np.maximum(1.0, np.max(np.abs(scan_Aeq / r_s[:, None]), axis=0))
            worst_rel = float(np.min(rel_sl))
            if worst_rel >= -tol:
                return opt, worst_rel, it + 1
            viol = np.where(rel_sl < -tol)[0]
            order = viol[np.argsort(rel_sl[viol])]
            to_add, seen_J = [], set()
            for idx in order:
                if idx in self.added_scan_idx: continue
                k, p1, p2, t = self.scan_meta[idx]
                key = (k, p2) if k == 'state' else ('impact', len(to_add))
                if key not in seen_J or len(to_add) < 10:
                    to_add.append(idx); seen_J.add(key); self.added_scan_idx.add(idx)
                if len(to_add) >= 30: break
            if not to_add:
                return opt, worst_rel, it + 1
            self.base_OBS = np.vstack([self.base_OBS, self.scan_OBS[to_add]])
            self.base_NC = np.hstack([self.base_NC, self.scan_NC[:, to_add]])
            self.base_meta.extend([self.scan_meta[i] for i in to_add])
        return opt, worst_rel, max_iter

def run_part3_dual_lp():
    print("============================================================================")
    print("PART 3 (MODEL-INDEPENDENT): CERTIFIED DUAL-LP POSITIVITY + SVZ + f_2 BOUNDS")
    print("============================================================================")
    # 3.1 Verify exact massive & massless null constraints on st-pole to 1e-10 (66 NCs, n_max=12)
    def Q_exact(Jmax, x):
        M = Jmax + 120; q = np.zeros(M + 2); q[M] = 1e-300
        for n in range(M, 0, -1):
            q[n - 1] = ((2 * n + 1) * x * q[n] - (n + 1) * q[n + 1]) / n
            if abs(q[n - 1]) > 1e200: q *= 1e-200
        return q[:Jmax + 1] * (0.5 * math.log((x + 1.0) / (x - 1.0)) / q[0])

    for m2_t in [0.0, 0.03, 0.25]:
        zt = 1.0 if m2_t < 0.24 else 1.05
        zm4 = zt - 4.0 * m2_t
        Q = Q_exact(50, (3.0 * zt - 4.0 * m2_t) / zm4)
        nc_s = nc_a = None
        for J in range(1, 50):
            cJ = (2.0 / zm4) * (2 * J + 1) * Q[J]
            o, nc, sc = dispersion_kernels_2d(zt, J, m2_t, 12)
            v = cJ * sc * nc
            nc_s = v if nc_s is None else nc_s + v
            nc_a = np.abs(v) if nc_a is None else nc_a + np.abs(v)
        mrel = float(np.max(np.abs(nc_s) / (nc_a + 1e-30)))
        assert mrel < 1e-10
        print(f"3.1 st-pole NC check (m_pi^2={m2_t:.2f}, n_max=12, 66 NCs): max_rel_NC = {mrel:.2e}")

    # 3.2 Benchmarks vs published 2203.11950 & 2610.31578
    m_rho, m_pi = 0.7753, 0.13957
    m2_phys = (m_pi / m_rho) ** 2
    m_f2_pdg = 1.2755 / m_rho
    m_f2_regge = math.sqrt(2.98)
    m_S_lat = 1.203
    fpi_lat = 0.0713

    p_ch6 = BootstrapPool(0.0, 6, 1.0)
    gt2p_b, d_b, _ = p_ch6.solve(lambda O, m: 2.0 * O[:, 2], 'max')
    kink6, d_k, _ = p_ch6.solve(lambda O, m: O[:, 1], 'max',
                                extra_eq_fns=[(lambda O, m: 2.0 * O[:, 2] - 4.0 * O[:, 1], 0.0)])
    assert abs(gt2p_b - 1.0 / (1.0 - math.log(2.0))) < 2e-4 and abs(kink6 - 0.5888) < 1e-3
    assert d_b >= -1e-6 and d_k >= -1e-6

    p_bg8 = BootstrapPool(0.03, 8, 1.0 / math.sqrt(0.190),
                          extra_states=[(1.0, 1, 'rho'), (m_f2_regge, 2, 'f2')])
    ind_f2 = lambda O, m: np.array([1.0 if t == 'f2' else 0.0 for (_, _, _, t) in m])
    f2_bg8, d_bg, _ = p_bg8.solve(ind_f2, 'max')
    assert 0.144 < f2_bg8 < 0.147 and d_bg >= -1e-6
    print(f"3.2 Benchmarks: [2203.11950 n=6] gt2'={gt2p_b:.6f} (dual {d_b:.1e}), Skyrme kink={kink6:.6f} (pub 0.5888, dual {d_k:.1e})")
    print(f"    [2610.31578 m2=0.03 n=8] max tilde_g^2_f2={f2_bg8:.6f} (pub n=16: 0.138, dual {d_bg:.1e})")

    # 3.3 Pure SVZ + Bonanno lattice f_pi/(m_rho sqrtN) = 0.0713 +/- 0.0034 (NO gap above m_rho!)
    xi2_fn = lambda O, m: (44.0 * O[:, 1] - 19.0 * 2.0 * O[:, 2]) / 24.0
    xi3_fn = lambda O, m: (5.0 / 24.0) * (6.0 * O[:, 3] - O[:, 4])
    wJ0_fn = lambda O, m: np.array([1.0 if (k == 'state' and J == 0) else 0.0 for (k, z, J, t) in m])
    ind_S  = lambda O, m: np.array([1.0 if t == 'S' else 0.0 for (_, _, _, t) in m])
    ind_rho = lambda O, m: np.array([1.0 if t == 'rho' else 0.0 for (_, _, _, t) in m])
    wJ1_fac = lambda Lam: (lambda O, m: np.array([1.0 if (k == 'state' and J == 1 and z <= Lam**2 * (1 + 1e-7)) else 0.0 for (k, z, J, t) in m]))

    print("3.3 Certified Pure SVZ + Bonanno f_pi/(m_rho sqrtN)=0.0713 (physical m_pi=139.57 MeV, n_max=6, NO gap above m_rho):")
    for Lam_GeV in [0.965, 1.00, 1.05, 1.10, 1.20]:
        Lam = Lam_GeV / m_rho
        b0 = 4.0 * math.sqrt(3.0) * math.pi * fpi_lat / Lam
        p_s = BootstrapPool(m2_phys, 6, 1.0, svz_Lambda=Lam)
        ind1 = wJ1_fac(Lam)
        ub = [(lambda O, m, fn=ind1: -fn(O, m), -0.5 * b0**2)]
        x2_hi, d1, _ = p_s.solve(xi2_fn, 'max', extra_ub_fns=ub)
        x2_lo, d2, _ = p_s.solve(xi2_fn, 'min', extra_ub_fns=ub)
        w0_hi, d3, _ = p_s.solve(wJ0_fn, 'max', extra_ub_fns=ub)
        if x2_hi is None:
            print(f"    Lam={Lam_GeV:.3f} GeV (Lam/m_rho={Lam:.3f}): INFEASIBLE (tightens 2606.19420 SVZ lower bound!)")
            assert Lam_GeV < 0.97
        else:
            assert min(d1, d2, d3) >= -1e-6
            sign_tag = "xi_2<0" if x2_hi < 0.0 else "admits xi_2>0"
            print(f"    Lam={Lam_GeV:.3f} GeV: xi_2 in [{x2_lo:+.4f}, {x2_hi:+.4f}] ({sign_tag:13s}) | w_{{J=0}} <= {w0_hi:.4f} (c_d/f <= {math.sqrt(0.5*w0_hi):.3f}) | dual={min(d1,d2,d3):.1e}")
            if abs(Lam_GeV - 1.05) < 1e-6:
                assert x2_hi < -0.03 and w0_hi < 0.165
            if Lam_GeV >= 1.10:
                assert x2_hi > 0.0  # explicitly verify positive xi_2 is NOT excluded here

    # 3.4 Certified Massive-Pion bounds with explicit rho(775) + f_2(1275) + Bonanno scalar m_S=1.203 m_rho (n_max=8)
    print("3.4 Certified Massive-Pion bounds with explicit rho(775), f_2(1275) (w_f2=0.125), Bonanno m_S=933 MeV (n_max=8):")
    for gname, gap_GeV, mf2 in [
        ("Gap rho'(1465) [1.465 GeV]", 1.465, m_f2_pdg),
        ("Gap 1.600 GeV             ", 1.600, m_f2_pdg),
        ("Gap rho_3(1690) [1.689 GeV]", 1.689, m_f2_pdg),
        ("Gap kink [1.778 GeV, Regge]", 1.778, m_f2_regge),
    ]:
        p_m = BootstrapPool(m2_phys, 8, gap_GeV / m_rho,
                            extra_states=[(1.0, 1, 'rho'), (m_S_lat, 0, 'S'), (mf2, 2, 'f2')])
        f2_max, df2, _ = p_m.solve(ind_f2, 'max')
        eq = [(ind_f2, 0.125)]
        x2_hi, d1, _ = p_m.solve(xi2_fn, 'max', extra_eq_fns=eq)
        x2_lo, d2, _ = p_m.solve(xi2_fn, 'min', extra_eq_fns=eq)
        wS_hi, d3, _ = p_m.solve(ind_S,  'max', extra_eq_fns=eq)
        w0_hi, d4, _ = p_m.solve(wJ0_fn, 'max', extra_eq_fns=eq)
        wr_lo, d5, _ = p_m.solve(ind_rho, 'min', extra_eq_fns=eq)
        wr_hi, d6, _ = p_m.solve(ind_rho, 'max', extra_eq_fns=eq)
        x3_lo, d7, _ = p_m.solve(xi3_fn, 'min', extra_eq_fns=eq)
        wd = min(df2, d1, d2, d3, d4, d5, d6, d7)
        assert wd >= -1e-6 and wS_hi < 0.395
        if gap_GeV < 1.50:
            assert x2_hi > 0.0  # explicitly verify rho'(1465) without SVZ admits positive xi_2
        if gap_GeV >= 1.60:
            assert x2_hi < -0.17
        print(f"    {gname}: max f2={f2_max:.5f} | xi_2 in [{x2_lo:+.4f},{x2_hi:+.4f}] | xi_3>={x3_lo:+.4f} | "
              f"w_{{J=0}}<={w0_hi:.4f} (c_d/f<={math.sqrt(0.5*wS_hi):.3f}) | w_rho in [{wr_lo:.3f},{wr_hi:.3f}] | dual={wd:.1e}")

    # 3.5 Combined ultra-conservative gap rho'(1465) + PDG w_f2=0.125 + SVZ
    print("3.5 Certified Combined Gap rho'(1465) + PDG w_f2=0.125 + SVZ (Bonanno f_pi, n_max=8):")
    for Lam_GeV in [1.05, 1.10, 1.20, 1.35]:
        Lam = Lam_GeV / m_rho
        b0 = 4.0 * math.sqrt(3.0) * math.pi * fpi_lat / Lam
        p_c = BootstrapPool(m2_phys, 8, 1.465 / m_rho,
                            extra_states=[(1.0, 1, 'rho'), (m_S_lat, 0, 'S'), (m_f2_pdg, 2, 'f2')],
                            svz_Lambda=Lam)
        p_c.solve(ind_f2, 'max')
        ind1 = wJ1_fac(Lam)
        eq = [(ind_f2, 0.125)]
        ub = [(lambda O, m, fn=ind1: -fn(O, m), -0.5 * b0**2)]
        x2_hi, d1, _ = p_c.solve(xi2_fn, 'max', extra_eq_fns=eq, extra_ub_fns=ub)
        w0_hi, d2, _ = p_c.solve(wJ0_fn, 'max', extra_eq_fns=eq, extra_ub_fns=ub)
        if x2_hi is None:
            print(f"    SVZ Lam={Lam_GeV:.2f} GeV: INFEASIBLE")
            assert Lam_GeV <= 1.05
        else:
            assert min(d1, d2) >= -1e-6 and x2_hi < 0.0
            print(f"    SVZ Lam={Lam_GeV:.2f} GeV: xi_2 <= {x2_hi:+.4f} < 0 | w_{{J=0}} <= {w0_hi:.4f} (c_d/f <= {math.sqrt(0.5*w0_hi):.3f}) | dual={min(d1,d2):.1e}")

    # 3.6 Exact xi_2=0 crossover audit, m_S sensitivity at Gap rho_3(1690), and prior RChT w_S comparison
    print("3.6 Crossover audit (xi_2^max = 0), m_S sensitivity, and prior RChT scalar-weight comparison:")
    # Verify tight brackets around xi_2=0 crossovers for Pure SVZ (-1s, central, +1s), No-SVZ Gap, and Combined Gap+SVZ
    def _svz_x2hi(Lam_GeV, fp):
        Lam = Lam_GeV / m_rho
        b0 = 4.0 * math.sqrt(3.0) * math.pi * fp / Lam
        p = BootstrapPool(m2_phys, 6, 1.0, svz_Lambda=Lam)
        ind1 = wJ1_fac(Lam)
        x2_hi, d, _ = p.solve(xi2_fn, 'max', extra_ub_fns=[(lambda O, m, fn=ind1: -fn(O, m), -0.5 * b0**2)])
        assert x2_hi is not None and d >= -1e-6
        return x2_hi
    for tag, fp, L_lo, L_hi in [
        ("-1sig (0.0679)", 0.0713 - 0.0034, 1.015, 1.020),
        ("central (0.0713)", 0.0713,        1.057, 1.062),
        ("+1sig (0.0747)", 0.0713 + 0.0034, 1.098, 1.103),
    ]:
        v_lo, v_hi = _svz_x2hi(L_lo, fp), _svz_x2hi(L_hi, fp)
        assert v_lo < 0.0 < v_hi
        L_star = L_lo + (L_hi - L_lo) * (-v_lo) / (v_hi - v_lo)
        print(f"    Pure SVZ xi_2=0 crossover [{tag:16s}]: Lam_* = {L_star:.3f} GeV (xi_2^max({L_lo:.3f})={v_lo:+.4f}, xi_2^max({L_hi:.3f})={v_hi:+.4f})")

    # No-SVZ gap crossover bracket [1.510, 1.516] GeV
    def _gap_x2hi(gap_GeV):
        p = BootstrapPool(m2_phys, 8, gap_GeV / m_rho,
                          extra_states=[(1.0, 1, 'rho'), (m_S_lat, 0, 'S'), (m_f2_pdg, 2, 'f2')])
        p.solve(ind_f2, 'max')
        x2_hi, d, _ = p.solve(xi2_fn, 'max', extra_eq_fns=[(ind_f2, 0.125)])
        assert x2_hi is not None and d >= -1e-6
        return x2_hi
    g_lo, g_hi = 1.510, 1.516
    vg_lo, vg_hi = _gap_x2hi(g_lo), _gap_x2hi(g_hi)
    assert vg_lo > 0.0 > vg_hi
    g_star = g_lo + (g_hi - g_lo) * vg_lo / (vg_lo - vg_hi)
    print(f"    No-SVZ Gap (w_f2=0.125) xi_2=0 crossover : Lam_gap,* = {g_star:.3f} GeV (xi_2^max({g_lo:.3f})={vg_lo:+.4f}, xi_2^max({g_hi:.3f})={vg_hi:+.4f})")

    # Combined Gap rho'(1465) + w_f2=0.125 + SVZ crossover bracket [1.356, 1.362] GeV
    def _comb_x2hi(Lam_GeV):
        Lam = Lam_GeV / m_rho
        b0 = 4.0 * math.sqrt(3.0) * math.pi * fpi_lat / Lam
        p = BootstrapPool(m2_phys, 8, 1.465 / m_rho,
                          extra_states=[(1.0, 1, 'rho'), (m_S_lat, 0, 'S'), (m_f2_pdg, 2, 'f2')],
                          svz_Lambda=Lam)
        p.solve(ind_f2, 'max')
        ind1 = wJ1_fac(Lam)
        x2_hi, d, _ = p.solve(xi2_fn, 'max', extra_eq_fns=[(ind_f2, 0.125)],
                              extra_ub_fns=[(lambda O, m, fn=ind1: -fn(O, m), -0.5 * b0**2)])
        assert x2_hi is not None and d >= -1e-6
        return x2_hi
    c_lo, c_hi = 1.356, 1.362
    vc_lo, vc_hi = _comb_x2hi(c_lo), _comb_x2hi(c_hi)
    assert vc_lo < 0.0 < vc_hi
    c_star = c_lo + (c_hi - c_lo) * (-vc_lo) / (vc_hi - vc_lo)
    print(f"    Combined rho'(1465)+f2+SVZ xi_2=0 cross. : Lam_pQCD,* = {c_star:.3f} GeV (xi_2^max({c_lo:.3f})={vc_lo:+.4f}, xi_2^max({c_hi:.3f})={vc_hi:+.4f})")

    # m_S sensitivity at Gap rho_3(1690) across Bonanno m_S/m_rho = 1.203 +/- 0.058 (888, 933, 978 MeV)
    ms_out = []
    for mS_ratio in [m_S_lat - 0.058, m_S_lat, m_S_lat + 0.058]:
        p = BootstrapPool(m2_phys, 8, 1.689 / m_rho,
                          extra_states=[(1.0, 1, 'rho'), (mS_ratio, 0, 'S'), (m_f2_pdg, 2, 'f2')])
        p.solve(ind_f2, 'max')
        eq = [(ind_f2, 0.125)]
        x2h, d1, _ = p.solve(xi2_fn, 'max', extra_eq_fns=eq)
        wSh, d2, _ = p.solve(ind_S, 'max', extra_eq_fns=eq)
        w0h, d3, _ = p.solve(wJ0_fn, 'max', extra_eq_fns=eq)
        assert min(d1, d2, d3) >= -1e-6 and abs(wSh - 0.1351) < 2e-4 and abs(w0h - wSh) < 1e-6
        ms_out.append((mS_ratio * m_rho * 1000.0, x2h, wSh))
    print("    Gap rho_3(1690) m_S/m_rho=1.203+/-0.058  : " +
          " | ".join(f"m_S={m:.0f}: xi_2<={x:+.4f}, w_S=w_J0<={w:.4f}" for m, x, w in ms_out))

    # Prior RChT scalar Adler weights comparison (0904.4344, 1107.3247, 1104.2849, 1407.3750)
    Fpi_go = 92.4
    wS_1104_main = (2.0 * 15.6**2) / (3.0 * Fpi_go**2) + (4.0 * 8.7**2) / (Fpi_go**2)
    wS_1104_nonet = (2.0 * 15.6**2) / (Fpi_go**2)
    wS_1104_cons = (2.0 * 17.4**2) / (Fpi_go**2)
    wS_1407 = (2.0 * 39.8**2) / (3.0 * Fpi_go**2) + (4.0 * 20.7**2) / (Fpi_go**2)
    assert abs(wS_1104_main - 0.0545) < 1e-3 and abs(wS_1104_nonet - 0.0570) < 1e-3
    assert abs(wS_1104_cons - 0.0709) < 1e-3 and abs(wS_1407 - 0.3244) < 1e-3
    print(f"    Prior RChT w_S comparison: [0904.4344 & 1107.3247 fixed 2c_d=f_pi] w_S=0.5000 (EXCLUDED by <=0.3899);")
    print(f"      [1104.2849 fitted c_d=15.6 MeV, c~_d=8.7 MeV] w_S^tot={wS_1104_main:.4f} (2c_d^2/F^2={wS_1104_nonet:.4f}; constrained c_d=17.4: {wS_1104_cons:.4f}) (ALLOWED);")
    print(f"      [1407.3750 Bayesian fit w/ 2c_d=f_pi prior, Nc=3 only] c_d=39.8, c~_d=20.7 MeV -> w_S^tot={wS_1407:.4f}.\n")


# =============================================================================
# PART 4: NONPERTURBATIVE UNITARIZED RChT(V+S+P+T(f_2)) + 1-LOOP ChPT TRACKING
# =============================================================================
m_pi_p3 = 0.13957
m_K_p3 = 0.49368
m_K_hat = 0.468
m_eta_hat = (4.0 / 3.0) * m_K_hat
f_pi_3 = 0.09228

def gkpy_delta_S0(E):
    s = E**2; k = np.sqrt(np.maximum(0.0, s / 4.0 - m_pi_p3**2))
    s0 = 4.0 * m_K_p3**2; w = (np.sqrt(s) - np.sqrt(s0 - s)) / (np.sqrt(s) + np.sqrt(s0 - s))
    cotd = (np.sqrt(s) / (2.0 * k)) * (m_pi_p3**2 / (s - 0.5 * m_pi_p3**2)) * (
        m_pi_p3 / np.sqrt(s) + 7.14 - 25.3 * w - 33.2 * w**2 - 26.2 * w**3)
    d = np.arctan(1.0 / cotd)
    return np.where(d < 0, d + np.pi, d)

def gkpy_delta_P1(E):
    s = E**2; k = np.sqrt(np.maximum(0.0, s / 4.0 - m_pi_p3**2))
    s0 = 1.05**2; w = (np.sqrt(s) - np.sqrt(s0 - s)) / (np.sqrt(s) + np.sqrt(s0 - s))
    M_rho = 0.7736
    cotd = (np.sqrt(s) / (2.0 * k**3)) * (M_rho**2 - s) * (2.0 * m_pi_p3**3 / (M_rho**2 * np.sqrt(s)) + 1.043 + 0.19 * w)
    d = np.arctan(1.0 / cotd)
    return np.where(d < 0, d + np.pi, d)

def gkpy_delta_S2(E):
    s = E**2; k = np.sqrt(np.maximum(0.0, s / 4.0 - m_pi_p3**2))
    sl = 1.05**2; w = (np.sqrt(s) - np.sqrt(sl - s)) / (np.sqrt(s) + np.sqrt(sl - s))
    cotd = (np.sqrt(s) / (2.0 * k)) * (m_pi_p3**2 / (s - 2.0 * 0.1435**2)) * (-79.4 - 63.0 * w)
    d = np.arctan(1.0 / cotd)
    return np.where(d > 0, d - np.pi, d)

def rho_I(s):
    return np.sqrt(1.0 - 4.0 * m_pi_p3**2 / (s + 0j))

def Jbar_I(s):
    r = np.sqrt(1.0 - 4.0 * m_pi_p3**2 / (s + 0j))
    return 2.0 + r * np.log((r - 1.0) / (r + 1.0))

def I0bar_I(s):
    return (2.0 - Jbar_I(s)) / (16.0 * np.pi**2)

_LAURENT_JB = []
for _k in range(4):
    _p = np.array([1.0])
    for _ in range(2 * _k): _p = np.convolve(_p, [1.0, -1.0])
    _LAURENT_JB.append(np.convolve(_p, [1.0, 2.0, 1.0]))
_XQ16, _WQ16 = np.polynomial.legendre.leggauss(16)

def _int_tk_Jbar_all(T):
    T = complex(T)
    if abs(T) < 0.02:
        ts = 0.5 * T * (_XQ16 + 1.0)
        jv = np.array([Jbar_I(tv) for tv in ts])
        return [0.5 * T * np.sum(_WQ16 * (ts**k) * jv) for k in range(4)]
    r = np.sqrt(1.0 - 4.0 * m_pi_p3**2 / T)
    y = (r - 1.0) / (r + 1.0)
    lny = np.log(y)
    out = []
    for k in range(4):
        poly = _LAURENT_JB[k]
        res_log = 0.0j
        for idx, c in enumerate(poly):
            p = idx - (k + 2)
            if p == -1: res_log += c * 0.5 * (lny**2)
            else:
                q = p + 1
                res_log += c * ((y**q) * (q * lny - 1.0) + 1.0) / (q**2)
        out.append(2.0 * (T**(k + 1)) / (k + 1.0) + ((-m_pi_p3**2)**k) * (m_pi_p3**2) * res_log)
    return out

def _t_pole_moments(D, mR2):
    D = complex(D)
    if abs(D) < 0.08 * mR2:
        return [-sum(((-D)**(k + n)) / ((mR2**(n + 1)) * (k + n + 1.0)) for n in range(18)) for k in range(5)]
    M = [-np.log(1.0 + D / mR2) / D]
    for k in range(4):
        M.append(mR2 * M[-1] + ((-D)**k) / (k + 1.0))
    return M

def _lbar_from_L(L, mu):
    nu_K = (1.0 + math.log(m_K_hat**2 / mu**2)) / (32.0 * math.pi**2)
    nu_eta = (1.0 + math.log(m_eta_hat**2 / mu**2)) / (32.0 * math.pi**2)
    l1r = 4 * L[1] + 2 * L[3] - nu_K / 24.0
    l2r = 4 * L[2] - nu_K / 12.0
    l3r = -8 * L[4] - 4 * L[5] + 16 * L[6] + 8 * L[8] - nu_eta / 18.0
    l4r = 8 * L[4] + 4 * L[5] - nu_K / 2.0
    gam = {1: 1/3, 2: 2/3, 3: -1/2, 4: 2.0}
    return {i: (32.0 * math.pi**2 / gam[i]) * lr - math.log(m_pi_p3**2 / mu**2)
            for i, lr in [(1, l1r), (2, l2r), (3, l3r), (4, l4r)]}

class AnalyticUnitarizedRChT:
    def __init__(self, mV=0.7753, mS=0.933, mT=1.2755, w_rho=0.473, w_S=0.136, w_f2=0.125,
                 cd_cm_over_f2=0.201, C00=-0.030, C11=-0.020, C20=-0.058, mu_V=0.67, mu_S=0.59,
                 f_pi_base=f_pi_3, fpi_Nc_mode='thooft', L_fixed_fitA=None):
        self.mV, self.mS, self.mT = mV, mS, mT
        self.w_rho, self.w_S, self.w_f2 = w_rho, w_S, w_f2
        self.cd_cm_over_f2 = cd_cm_over_f2
        self.C00, self.C11, self.C20 = C00, C11, C20
        self.mu_V, self.mu_S = mu_V, mu_S
        self.f_pi_base, self.fpi_Nc_mode, self.L_fixed_fitA = f_pi_base, fpi_Nc_mode, L_fixed_fitA

    def params_at_Nc(self, Nc):
        if self.fpi_Nc_mode == 'thooft':
            f = self.f_pi_base * math.sqrt(Nc / 3.0)
        else:
            c1 = 2.0 * 0.067 / 0.1463
            f = self.f_pi_base * math.sqrt(Nc / 3.0) * ((1.0 - c1 / Nc) / (1.0 - c1 / 3.0))
        GV = math.sqrt(self.w_rho) * f
        cd = math.sqrt(0.5 * self.w_S) * f
        cm = cd if (self.cd_cm_over_f2 is None or cd < 1e-8) else (self.cd_cm_over_f2 * f**2) / cd
        gT = math.sqrt(0.75 * self.w_f2) * f
        mP = math.sqrt(2.0) * self.mS
        dm = cm / math.sqrt(2.0)
        L_SRA = {
            1: GV**2 / (8.0 * self.mV**2), 2: GV**2 / (4.0 * self.mV**2),
            3: -3.0 * GV**2 / (4.0 * self.mV**2) + cd**2 / (2.0 * self.mS**2) + gT**2 / (3.0 * self.mT**2),
            4: 0.0, 5: cd * cm / self.mS**2, 6: 0.0, 8: cm**2 / (2.0 * self.mS**2) - dm**2 / (2.0 * mP**2),
        }
        if self.L_fixed_fitA is not None:
            L_SRA3 = {k: v * (self.f_pi_base / f)**2 for k, v in L_SRA.items()}
            lbar = _lbar_from_L({k: L_SRA[k] + (self.L_fixed_fitA[k] - L_SRA3[k]) for k in L_SRA}, 0.770)
        else:
            Gamma_L = {1: 3/32, 2: 3/16, 3: 0.0, 4: 1/8, 5: 3/8, 6: 11/144, 8: 5/48}
            mu0 = 0.770
            L_run = {i: L_SRA[i] + (Gamma_L[i] / (16.0 * math.pi**2)) * math.log((self.mu_V if i <= 3 else self.mu_S) / mu0) for i in L_SRA}
            lbar = _lbar_from_L(L_run, mu0)
        return f, GV, cd, cm, dm, mP, gT, lbar

    def A_pointwise(self, s, t, u, Nc):
        f, GV, cd, cm, dm, mP, gT, lbar = self.params_at_Nc(Nc)
        m2 = m_pi_p3**2
        A2 = (m2 - s) / f**2
        dAV = (GV**2 / f**4) * (t**2 * (s - u) / (self.mV**2 * (t - self.mV**2)) + u**2 * (s - t) / (self.mV**2 * (u - self.mV**2)))
        dAS = (2.0 / f**4) * ((cd * (s - 2 * m2) + 2 * m2 * cm)**2) * s / (self.mS**2 * (s - self.mS**2))
        dAP = (8.0 * dm**2 / f**4) * m2**2 * (1.0 / (mP**2 - m2) - 1.0 / mP**2)
        dAT = -(2.0 * gT**2 / f**4) * ((t - u)**2 - ((s - 4 * m2)**2) / 3.0) * s / (self.mT**2 * (self.mT**2 - s)) if gT > 0 else 0.0
        A4 = (-1.0 / (96.0 * math.pi**2 * f**4)) * (
            (2 * lbar[1] + lbar[2] - 3.5) * s**2 + (lbar[2] - 5.0 / 6.0) * (t - u)**2
            + 4.0 * (3 * lbar[4] - 2 * lbar[1] - 1.0 / 3.0) * m2 * s
            - (3 * lbar[3] + 12 * lbar[4] - 8 * lbar[1] - 13.0 / 3.0) * m2**2
            + 3.0 * (s**2 - m2**2) * Jbar_I(s)
            + (t * (t - u) - 2 * m2 * t + 4 * m2 * u - 2 * m2**2) * Jbar_I(t)
            + (u * (u - t) - 2 * m2 * u + 4 * m2 * t - 2 * m2**2) * Jbar_I(u))
        return A2 + A4 + dAV + dAS + dAP + dAT

    def _proj_A(self, s, Nc):
        s = complex(s); m2 = m_pi_p3**2; D = s - 4.0 * m2
        f, GV, cd, cm, dm, mP, gT, lbar = self.params_at_Nc(Nc)
        P = [((-D)**k) / (k + 1.0) for k in range(6)]
        Px = [-k * ((-D)**k) / ((k + 1.0) * (k + 2.0)) for k in range(6)]
        MV = _t_pole_moments(D, self.mV**2)
        MS = _t_pole_moments(D, self.mS**2)
        MT = _t_pole_moments(D, self.mT**2) if gT > 0 else None
        JB = [0.0j] * 4 if abs(D) < 1e-11 else [-v / D for v in _int_tk_Jbar_all(-D)]
        mx = lambda M, k, mR2: (-Px[k] / mR2) if abs(D) < 1e-9 else (M[k] + (2.0 / D) * M[k + 1])
        JB_x = lambda k: (Px[k + 1] / (6.0 * m2)) if abs(D) < 1e-9 else (JB[k] + (2.0 / D) * JB[k + 1])

        A2_s0, A2_t0, A2_t1 = (m2 - s) / f**2, (m2 - P[1]) / f**2, -Px[1] / f**2
        K = 2 * s - 4 * m2
        cV = GV**2 / (f**4 * self.mV**2)
        dAV_s0 = cV * 2.0 * (K * MV[2] + MV[3])
        dAV_t0 = cV * (-K * MV[2] - MV[3])
        dAV_t1 = cV * ((s**2 / (s - self.mV**2)) * (D / 3.0) + K * mx(MV, 2, self.mV**2) + mx(MV, 3, self.mV**2))

        cS = 2.0 / (f**4 * self.mS**2); a0 = 2 * m2 * (cm - cd)
        dAS_s0 = cS * ((cd * s + a0)**2) * s / (s - self.mS**2)
        dAS_t0 = cS * (cd**2 * MS[3] + 2 * cd * a0 * MS[2] + a0**2 * MS[1])
        dAS_t1 = cS * (cd**2 * mx(MS, 3, self.mS**2) + 2 * cd * a0 * mx(MS, 2, self.mS**2) + a0**2 * mx(MS, 1, self.mS**2))

        dAP = (8.0 * dm**2 / f**4) * m2**2 * (1.0 / (mP**2 - m2) - 1.0 / mP**2)
        if gT > 0:
            b0 = K**2 - (16.0 / 3.0) * m2**2; b1 = 4.0 * s - (16.0 / 3.0) * m2; b2 = 2.0 / 3.0
            cT = (2.0 * gT**2) / (f**4 * self.mT**2)
            dAT_t0 = cT * (b0 * MT[1] + b1 * MT[2] + b2 * MT[3])
            dAT_t1 = cT * (b0 * mx(MT, 1, self.mT**2) + b1 * mx(MT, 2, self.mT**2) + b2 * mx(MT, 3, self.mT**2))
        else:
            dAT_t0 = dAT_t1 = 0.0j

        c4 = -1.0 / (96.0 * math.pi**2 * f**4)
        ps2, ptu = 2 * lbar[1] + lbar[2] - 3.5, lbar[2] - 5.0 / 6.0
        ps1 = 4.0 * (3 * lbar[4] - 2 * lbar[1] - 1.0 / 3.0) * m2
        p0 = -(3 * lbar[3] + 12 * lbar[4] - 8 * lbar[1] - 13.0 / 3.0) * m2**2
        Js = Jbar_I(s)
        A4_s0 = c4 * (ps2 * s**2 + ptu * D**2 / 3.0 + ps1 * s + p0 + 3.0 * (s**2 - m2**2) * Js
                      + 2.0 * (2.0 * JB[2] + (D - 6 * m2) * JB[1] + (-4 * m2 * D - 2 * m2**2) * JB[0]))
        q2, q1, q0 = ps2 + ptu, 2 * ptu * K + ps1, ptu * K**2 + p0
        js1, js0 = s - 4 * m2, s * K - 2 * m2 * s - 4 * m2 * D - 2 * m2**2
        ju1, ju0 = -s - 2 * m2, 4 * m2 * s - 2 * m2**2
        A4_t0 = c4 * (q2 * P[2] + q1 * P[1] + q0 * P[0] + 3.0 * (JB[2] - m2**2 * JB[0])
                      + (js1 * P[1] + js0 * P[0]) * Js + (JB[2] + ju1 * JB[1] + ju0 * JB[0]))
        A4_t1 = c4 * (q2 * Px[2] + q1 * Px[1] + 3.0 * (JB_x(2) - m2**2 * JB_x(0))
                      + (js1 * Px[1]) * Js - (JB_x(2) + ju1 * JB_x(1) + ju0 * JB_x(0)))
        return A2_s0 + A4_s0 + dAV_s0 + dAS_s0 + dAP, A2_t0 + A4_t0 + dAV_t0 + dAS_t0 + dAP + dAT_t0, A2_t1 + A4_t1 + dAV_t1 + dAS_t1 + dAT_t1, f

    def T_IJ_inv(self, s, I, J, Nc, sheet=1):
        As0, At0, At1, f = self._proj_A(s, Nc)
        s = complex(s); m2 = m_pi_p3**2
        if I == 0: T_p, T2, C = 1.5 * As0 + At0, (m2 - 2 * s) / (2 * f**2), self.C00
        elif I == 1: T_p, T2, C = At1, -(s - 4 * m2) / (6 * f**2), self.C11
        else: T_p, T2, C = At0, (s - 2 * m2) / (2 * f**2), self.C20
        I0 = I0bar_I(s)
        V = T_p - (T2**2) * (I0 + C)
        invT = -C - I0 + 1.0 / V
        if sheet == 2:
            invT += (1j / (8.0 * math.pi)) * rho_I(s)
        return invT

    def delta_IJ(self, E, I, J, Nc):
        invT = self.T_IJ_inv(E**2 + 1e-12j, I, J, Nc, 1)
        d = math.atan(-invT.imag / invT.real)
        if I == 2 and d > 0: d -= math.pi
        if I != 2 and d < 0: d += math.pi
        return d

    def find_pole_s(self, s_guess, I, J, Nc):
        def f_eq(xy):
            v = self.T_IJ_inv(xy[0] + 1j * xy[1], I, J, Nc, 2)
            return [v.real, v.imag]
        sol = root(f_eq, [s_guess.real, s_guess.imag], tol=1e-12)
        if not sol.success or abs(sol.fun[0]) + abs(sol.fun[1]) > 1e-7:
            return None
        return sol.x[0] + 1j * sol.x[1]

    def track_pole_s(self, s0, I, J, Nc_list):
        traj = {}
        s_cur = self.find_pole_s(s0, I, J, Nc_list[0])
        if s_cur is None: return traj
        traj[Nc_list[0]] = s_cur
        for Nc in Nc_list[1:]:
            Nc_last = list(traj.keys())[-1]; s_last = traj[Nc_last]
            n_sub = max(4, int(math.ceil(abs(Nc - Nc_last) / 0.25)))
            sub_grid = np.linspace(Nc_last, Nc, n_sub + 1)[1:]
            ok = True; s_prev = s_last
            for idx_s, n_s in enumerate(sub_grid):
                sg = s_last if idx_s == 0 else (2 * s_last - s_prev)
                st = self.find_pole_s(sg, I, J, n_s)
                if st is None or abs(st - s_last) > 0.25 or st.imag > -1e-9:
                    st = self.find_pole_s(s_last, I, J, n_s)
                    if st is None or abs(st - s_last) > 0.25 or st.imag > -1e-9:
                        ok = False; break
                s_prev, s_last = s_last, st
            if not ok: break
            traj[Nc] = s_last
        return traj

def run_part4_pole_tracking():
    print("============================================================================")
    print("PART 4 (UNITARIZED RChT + 1-LOOP ChPT): POLE TRACKING, SEPARATRIX & CHECKS")
    print("============================================================================")
    # 4.1 Verify exact analytic partial-wave projection vs 64-pt Gauss-Legendre at complex s AND D=1e-5
    mt = AnalyticUnitarizedRChT()
    xq, wq = np.polynomial.legendre.leggauss(64)
    for label, s_c in [("complex s=0.25-0.30i", 0.25 - 0.30j), ("near-threshold D=1e-5", 4 * m_pi_p3**2 + 1e-5)]:
        t_q = -0.5 * (s_c - 4 * m_pi_p3**2) * (1.0 - xq); u_q = -0.5 * (s_c - 4 * m_pi_p3**2) * (1.0 + xq)
        As_n = 0.5 * np.sum(wq * mt.A_pointwise(s_c, t_q, u_q, 3.0))
        At_n = 0.5 * np.sum(wq * mt.A_pointwise(t_q, s_c, u_q, 3.0))
        At1_n = 0.5 * np.sum(wq * xq * mt.A_pointwise(t_q, s_c, u_q, 3.0))
        As_a, At_a, At1_a, _ = mt._proj_A(s_c, 3.0)
        merr = max(abs(As_a - As_n) / abs(As_n), abs(At_a - At_n) / abs(At_n), abs(At1_a - At1_n) / abs(At1_n))
        assert merr < 1e-11
        print(f"4.1 Analytic projection check ({label}): max rel err = {merr:.2e}")

    # 4.2 Verbatim benchmark of ALL 5 fits of 1107.3247 Table 1 & Figs. 9-10 + lowering w_S in Fit B.1
    L_A = {1: 0.46e-3, 2: 1.49e-3, 3: -3.18e-3, 4: 0.0, 5: 1.46e-3, 6: 0.0, 8: 1.08e-3}
    b_fits = [
        ('Fit A',     L_A,  0.770, 0.770, 0.770, 1.000, -0.0210, -0.02054, -0.0594, True),
        ('Fit B.1',   None, 0.693, 0.693, 0.770, 1.000, -0.0218, -0.01996, -0.0588, True),
        ('Fit B.2',   None, 0.474, 1.550, 0.770, 1.000, -0.0278, -0.01979, -0.0621, False),
        ('Fit B.1-2', None, 0.693, 1.190, 0.770, 1.295, -0.0283, -0.01968, -0.0593, False),
        ('Fit B.3',   None, 0.520, 0.520, 0.738, 0.738, -0.0144, -0.01080, -0.0606, True),
    ]
    print("4.2 Benchmark vs Nieves-Pich-Ruiz Arriola (1107.3247 Table 1 & Figs. 9-10):")
    for nm, Lf, muV, muS, mV, mS, C00, C11, C20, exp_T in b_fits:
        m = AnalyticUnitarizedRChT(mV=mV, mS=mS, w_rho=0.50, w_S=0.50, w_f2=0.0, cd_cm_over_f2=0.25,
                                   C00=C00, C11=C11, C20=C20, mu_V=muV, mu_S=muS, f_pi_base=0.093, L_fixed_fitA=Lf)
        s3 = m.find_pole_s((0.45 - 0.24j)**2, 0, 0, 3.0)
        tr = m.track_pole_s(s3, 0, 0, [3, 6, 10, 20, 50, 100])
        is_T = (100 in tr and abs(np.sqrt(tr[100]).real - mS) < 0.04 and abs(np.sqrt(tr[100]).imag) < 0.04)
        assert is_T == exp_T
        E3 = np.sqrt(s3)
        print(f"    {nm:9s}: Nc=3 sig=({E3.real*1000:.1f}, -i {abs(E3.imag)*1000:.1f}) MeV | fate={'TURNAROUND->m_S' if is_T else 'RUNAWAY (3rd quad)'}")
    # Direct diagnostic: lowering w_S in Fit B.1 from excluded 0.50 into tighter Part I band (0.275, 0.136) flips Fit B.1 to RUNAWAY
    for wS_b1, exp_T_b1 in [(0.275, False), (0.136, False)]:
        m_b1 = AnalyticUnitarizedRChT(mV=0.770, mS=1.000, w_rho=0.50, w_S=wS_b1, w_f2=0.0, cd_cm_over_f2=0.5 * wS_b1,
                                      C00=-0.0218, C11=-0.01996, C20=-0.0588, mu_V=0.693, mu_S=0.693, f_pi_base=0.093)
        s3 = m_b1.find_pole_s((0.45 - 0.24j)**2, 0, 0, 3.0)
        tr = m_b1.track_pole_s(s3, 0, 0, [3, 6, 10, 20, 50, 100])
        is_T = (100 in tr and abs(np.sqrt(tr[100]).real - 1.000) < 0.04 and abs(np.sqrt(tr[100]).imag) < 0.04)
        assert is_T == exp_T_b1
        E3 = np.sqrt(s3)
        print(f"    Fit B.1 (w_S={wS_b1:.3f}): Nc=3 sig=({E3.real*1000:.1f}, -i {abs(E3.imag)*1000:.1f}) MeV | fate=RUNAWAY (3rd quad)")

    # 4.3 Clean GKPY CFD + threshold fit with physical m_V = 0.7753 GeV across positivity-allowed w_S
    E_S0 = np.linspace(0.29, 0.75, 24); d_S0 = gkpy_delta_S0(E_S0)
    E_P1 = np.linspace(0.32, 0.90, 24); d_P1 = gkpy_delta_P1(E_P1)
    E_S2 = np.linspace(0.30, 0.85, 18); d_S2 = gkpy_delta_S2(E_S2)
    e0, e1, e2 = np.deg2rad(1.5), np.deg2rad(1.2), np.deg2rad(1.2)
    s_th = 4 * m_pi_p3**2 + 1e-9; s_p = 4 * m_pi_p3**2 + 1e-5; k2_p = 0.25 * (s_p - 4 * m_pi_p3**2)

    def fit_gkpy_phys(w_S, m_S, w_f2=0.125, cd_cm=0.201, fpi_mode='thooft', single_mu=False, include_thresh=True):
        if single_mu:
            x0 = np.array([-0.028, -0.020, -0.058, 0.48, 0.68])
            lb, ub = np.array([-0.08, -0.05, -0.12, 0.42, 0.45]), np.array([0.02, 0.02, -0.01, 0.62, 1.45])
        else:
            x0 = np.array([-0.028, -0.020, -0.058, 0.48, 0.68, 0.75])
            lb, ub = np.array([-0.08, -0.05, -0.12, 0.42, 0.45, 0.45]), np.array([0.02, 0.02, -0.01, 0.62, 1.45, 1.50])
        def rfn(x):
            if single_mu: C00, C11, C20, w_rho, muV = x; muS = muV
            else: C00, C11, C20, w_rho, muV, muS = x
            m = AnalyticUnitarizedRChT(mV=0.7753, mS=m_S, w_rho=w_rho, w_S=w_S, w_f2=w_f2,
                                       cd_cm_over_f2=cd_cm, C00=C00, C11=C11, C20=C20, mu_V=muV, mu_S=muS, fpi_Nc_mode=fpi_mode)
            r = [(m.delta_IJ(E, 0, 0, 3.0) - ref) / e0 for E, ref in zip(E_S0, d_S0)] + \
                [(m.delta_IJ(E, 1, 1, 3.0) - ref) / e1 for E, ref in zip(E_P1, d_P1)] + \
                [(m.delta_IJ(E, 2, 0, 3.0) - ref) / e2 for E, ref in zip(E_S2, d_S2)]
            if include_thresh:
                a00 = -(1.0 / m.T_IJ_inv(s_th, 0, 0, 3.0, 1)).real / (16 * math.pi)
                a20 = -(1.0 / m.T_IJ_inv(s_th, 2, 0, 3.0, 1)).real / (16 * math.pi)
                a11 = -(1.0 / m.T_IJ_inv(s_p, 1, 1, 3.0, 1)).real / (16 * math.pi * (k2_p / m_pi_p3**2))
                r += [(a00 - 0.220) / 0.005, (a20 + 0.0444) / 0.0010, (a11 - 0.0381) / 0.0009]
            return np.array(r)
        res = least_squares(rfn, x0, bounds=(lb, ub), ftol=1e-7, xtol=1e-7, max_nfev=90)
        if single_mu: C00, C11, C20, w_rho, muV = res.x; muS = muV
        else: C00, C11, C20, w_rho, muV, muS = res.x
        m = AnalyticUnitarizedRChT(mV=0.7753, mS=m_S, w_rho=w_rho, w_S=w_S, w_f2=w_f2,
                                   cd_cm_over_f2=cd_cm, C00=C00, C11=C11, C20=C20, mu_V=muV, mu_S=muS, fpi_Nc_mode=fpi_mode)
        return m, float(np.sum(res.fun**2) / (len(res.fun) - len(x0)))

    def is_T_model(m, m_S):
        s3 = m.find_pole_s((0.45 - 0.26j)**2, 0, 0, 3.0)
        if s3 is None: return False, None
        tr = m.track_pole_s(s3, 0, 0, [3, 5, 8, 12, 20, 50, 100])
        ok = (100 in tr and abs(np.sqrt(tr[100]).real - m_S) < 0.05 and abs(np.sqrt(tr[100]).imag) < 0.04)
        return ok, tr

    print("4.3 GKPY CFD + threshold benchmark fits (m_V=775.3 MeV, Bonanno m_S=933 MeV, w_f2=0.125, cd*cm/f^2=0.201):")
    bm_models = {}
    for wS in [0.136, 0.173, 0.275, 0.390]:
        mod, c2 = fit_gkpy_phys(wS, 0.933)
        bm_models[wS] = mod
        a00 = -(1.0 / mod.T_IJ_inv(s_th, 0, 0, 3.0, 1)).real / (16 * math.pi)
        a20 = -(1.0 / mod.T_IJ_inv(s_th, 2, 0, 3.0, 1)).real / (16 * math.pi)
        a11 = -(1.0 / mod.T_IJ_inv(s_p, 1, 1, 3.0, 1)).real / (16 * math.pi * (k2_p / m_pi_p3**2))
        Es = np.sqrt(mod.find_pole_s((0.45 - 0.27j)**2, 0, 0, 3.0))
        Er = np.sqrt(mod.find_pole_s((0.76 - 0.073j)**2, 1, 1, 3.0))
        isT, tr = is_T_model(mod, 0.933)
        assert not isT
        E12 = np.sqrt(tr[12]); E20 = np.sqrt(tr[20])
        print(f"    w_S={wS:.3f}: chi2/dof={c2:.2f}, w_rho={mod.w_rho:.3f}, C00={mod.C00:+.4f}, muV={mod.mu_V:.2f}, muS={mod.mu_S:.2f} | "
              f"a00={a00:.4f}, a20={a20:.4f}, a11={a11:.4f}")
        print(f"      Nc=3: sig=({Es.real*1000:.1f},-i{abs(Es.imag)*1000:.1f}), rho=({Er.real*1000:.1f},-i{abs(Er.imag)*1000:.1f}) | "
              f"Nc=12: ({E12.real*1000:.1f},-i{abs(E12.imag)*1000:.1f}) | Nc=20: ({E20.real*1000:.1f},-i{abs(E20.imag)*1000:.1f}) => RUNAWAY")

    # 4.4 Detailed BOTH-pole trajectory from Nc=3..100 at central positivity benchmark w_S=0.136, m_S=933 MeV
    mod_bm = bm_models[0.136]
    s3_sig = mod_bm.find_pole_s((0.45 - 0.26j)**2, 0, 0, 3.0)
    s100_qq = mod_bm.find_pole_s(0.933**2 - 0.005j, 0, 0, 100.0)
    tr_sig = mod_bm.track_pole_s(s3_sig, 0, 0, [3, 4, 5, 6, 8, 10, 12, 15, 20, 30, 50, 100])
    tr_qq  = mod_bm.track_pole_s(s100_qq, 0, 0, [100, 50, 30, 20, 15, 12, 10, 8, 6, 5, 4, 3])
    print("4.4 Detailed BOTH-pole S0 trajectory (w_S=0.136, m_S=933 MeV, m_V=775.3 MeV, w_f2=0.125):")
    print(f"    {'Nc':>4s} | {'f0(500) M':>10s} {'Gam/2':>9s} {'Re s':>9s} {'Im s':>9s} | {'2nd q-qbar M':>13s} {'Gam/2':>9s}")
    for Nc in [3, 4, 6, 8, 10, 12, 15, 20, 30, 50, 100]:
        ss, sq = tr_sig.get(Nc), tr_qq.get(Nc)
        s_str = f"{np.sqrt(ss).real*1000:10.1f} {abs(np.sqrt(ss).imag)*1000:9.1f} {ss.real:+9.4f} {ss.imag:+9.4f}" if ss is not None else f"{'LHC/3rdQ':>40s}"
        q_str = f"{np.sqrt(sq).real*1000:13.1f} {abs(np.sqrt(sq).imag)*1000:9.1f}" if sq is not None else f"{'---':>23s}"
        print(f"    {Nc:4d} | {s_str} | {q_str}")
    # Verify 2nd pole narrows as 1/Nc onto m_S = 933 MeV:
    assert abs(np.sqrt(tr_qq[100]).real - 0.933) < 0.005 and abs(np.sqrt(tr_qq[100]).imag) < 0.008
    # Verify sensitivity variants (Bonanno lattice f_pi(Nc), single mu_V=mu_S at w_S=0.136 & 0.390, no f_2 & cm=cd):
    for vname, wS_v, kw in [
        ("Bonanno lattice f_pi(Nc)", 0.136, dict(fpi_mode='bonanno_lattice')),
        ("1-scale mu_V = mu_S",      0.136, dict(single_mu=True)),
        ("1-scale mu_V = mu_S",      0.390, dict(single_mu=True)),
        ("No f_2 (w_f2=0) & cm=cd",  0.136, dict(w_f2=0.0, cd_cm=None, single_mu=True)),
    ]:
        mv, _ = fit_gkpy_phys(wS_v, 0.933, **kw)
        isT_v, tr_v = is_T_model(mv, 0.933)
        assert not isT_v
        E12v = np.sqrt(tr_v[12])
        print(f"    Sensitivity [{vname:25s}] (w_S={wS_v:.3f}, m_S=933): Nc=12=({E12v.real*1000:.1f},-i{abs(E12v.imag)*1000:.1f}) MeV => RUNAWAY")

    # 4.5 Exact codimension-1 double-pole separatrix w_S^crit(m_S) & adversarial C_00 stress test
    print("4.5 Codimension-1 separatrix w_S^crit(m_S) (GKPY CFD fit, m_V=775.3 MeV, w_f2=0.125, cd*cm/f^2=0.201):")
    for m_S in [0.750, 0.800, 0.888, 0.933, 0.978]:
        m_hi, _ = fit_gkpy_phys(0.90, m_S)
        t_hi, _ = is_T_model(m_hi, m_S)
        if not t_hi:
            print(f"    m_S = {m_S*1000:4.0f} MeV: w_S^crit > 0.900 (NO turnaround up to w_S=0.90)")
            continue
        lo, hi = 0.25, 0.90
        for _ in range(11):
            mid = 0.5 * (lo + hi)
            mm, _ = fit_gkpy_phys(mid, m_S)
            tm, _ = is_T_model(mm, m_S)
            if tm: hi = mid
            else: lo = mid
        wc = 0.5 * (lo + hi)
        if m_S >= 0.888:
            assert wc > 0.50
        print(f"    m_S = {m_S*1000:4.0f} MeV: w_S^crit = {wc:.4f} (c_d/f = {math.sqrt(0.5*wc):.3f}) >> Part I bounds [0.135..0.390]!")

    # Adversarial C_00 scan at m_S = 933 MeV for w_S = 0.136, 0.275, 0.390:
    for wS_adv in [0.136, 0.275, 0.390]:
        mb = bm_models[wS_adv]
        found_T = False
        for C_try in np.linspace(mb.C00, +0.015, 25):
            mt_a = AnalyticUnitarizedRChT(mV=0.7753, mS=0.933, w_rho=mb.w_rho, w_S=wS_adv, w_f2=0.125,
                                          cd_cm_over_f2=0.201, C00=C_try, C11=mb.C11, C20=mb.C20, mu_V=mb.mu_V, mu_S=mb.mu_S)
            ok_t, _ = is_T_model(mt_a, 0.933)
            if ok_t: found_T = True; break
        assert not found_T
    print("    Adversarial C_00 stress test (m_S=933 MeV, C_00 in [C_best, +0.015]): ZERO turnaround solutions for w_S in {0.136, 0.275, 0.390}!")

    # 4.6 Exact Roskies crossing sum rules (0 <= s <= 4 m_pi^2, ZERO UV tail)
    xq_r, wq_r = np.polynomial.legendre.leggauss(48)
    m2 = m_pi_p3**2
    s_r = 2.0 * m2 * (1.0 + xq_r); ds_w = 2.0 * m2 * wq_r
    w_r1 = ds_w * (4 * m2 - s_r)
    w_r2 = ds_w * (4 * m2 - s_r) * (3 * s_r - 4 * m2)

    def roskies_errs(mod, Nc, unitarized=True):
        t0, t1, t2 = [], [], []
        for sv in s_r:
            if unitarized:
                t0.append((1.0 / mod.T_IJ_inv(sv, 0, 0, Nc, 1)).real)
                t1.append((1.0 / mod.T_IJ_inv(sv, 1, 1, Nc, 1)).real)
                t2.append((1.0 / mod.T_IJ_inv(sv, 2, 0, Nc, 1)).real)
            else:
                As0, At0, At1, _ = mod._proj_A(sv, Nc)
                t0.append((1.5 * As0 + At0).real); t1.append(At1.real); t2.append(At0.real)
        t0, t1, t2 = np.array(t0), np.array(t1), np.array(t2)
        r1 = abs(np.sum(w_r1 * (2 * t0 - 5 * t2))) / np.sum(w_r1 * (2 * np.abs(t0) + 5 * np.abs(t2)))
        r2 = abs(np.sum(w_r2 * (t0 + 2 * t2))) / np.sum(np.abs(w_r2) * (np.abs(t0) + 2 * np.abs(t2)))
        r3 = abs(np.sum(ds_w * (4 * m2 - s_r) * ((3 * s_r - 4 * m2) * (2 * t0 - 5 * t2) + 9.0 * (4 * m2 - s_r) * t1))) / (
            np.sum(np.abs(ds_w * (4 * m2 - s_r) * (3 * s_r - 4 * m2)) * (2 * np.abs(t0) + 5 * np.abs(t2))
                   + np.abs(ds_w * 9.0 * (4 * m2 - s_r)**2 * t1)))
        return float(r1), float(r2), float(r3)

    rp1, rp2, rp3 = roskies_errs(mod_bm, 3.0, unitarized=False)
    assert max(rp1, rp2, rp3) < 1e-8
    print(f"4.6 Exact Roskies crossing check (perturbative: {rp1:.1e}, {rp2:.1e}, {rp3:.1e}; unitarized vs N_c):")
    for Nc in [3, 6, 12, 20, 50, 100]:
        u1, u2, u3 = roskies_errs(mod_bm, float(Nc), unitarized=True)
        print(f"    Nc={Nc:3d}: |R1|={u1*100:.3f}%, |R2|={u2*100:.3f}%, |R3|={u3*100:.3f}%")
        if Nc == 3: assert u3 < 0.025
        if Nc == 100: assert u3 < 0.001

    # 4.7 Semi-local duality FESR F_n^{21}(t=0, N_c) (arXiv:1009.6204 Eq. 13, s_max = (1.42 GeV)^2)
    print("4.7 Semi-local duality FESR F_n^{21}(t=0, N_c) (1009.6204 Eq. 13, s_max=(1.42 GeV)^2):")
    for Nc in [3, 6, 12, 20, 50, 100]:
        mV, mS, mT = mod_bm.mV, mod_bm.mS, mod_bm.mT
        w_res = 0.08 / (Nc / 3.0)
        pts = [np.linspace(4 * m2 + 1e-5, 1.42**2, 350)]
        for mR in [mV, mS, mT]:
            d = np.geomspace(1e-5 * w_res, 0.25, 110)
            pts.extend([np.clip(mR**2 - d, 4 * m2 + 1e-5, 1.42**2), np.clip(mR**2 + d, 4 * m2 + 1e-5, 1.42**2)])
        sg = np.unique(np.concatenate(pts))
        nug = sg - 2.0 * m2
        im00 = np.array([(1.0 / mod_bm.T_IJ_inv(sv + 1e-12j, 0, 0, float(Nc), 1)).imag for sv in sg])
        im11 = np.array([(1.0 / mod_bm.T_IJ_inv(sv + 1e-12j, 1, 1, float(Nc), 1)).imag for sv in sg])
        im20 = np.array([(1.0 / mod_bm.T_IJ_inv(sv + 1e-12j, 2, 0, float(Nc), 1)).imag for sv in sg])
        rho_g = np.sqrt(1.0 - 4 * m2 / sg)
        q_rat = np.sqrt((sg - 4 * m2) / (mT**2 - 4 * m2))
        GamT = 0.1572 * (3.0 / Nc) * (q_rat**5) * (mT / np.sqrt(sg))
        im02 = -(16.0 * math.pi / rho_g) * ((mT * GamT)**2 / ((mT**2 - sg)**2 + (mT * GamT)**2))
        it1_n = (1/3) * im00 + (3/2) * im11 - (5/6) * im20
        it2_n = (1/3) * im00 - (3/2) * im11 + (1/6) * im20
        it1_y = it1_n + (5/3) * im02
        it2_y = it2_n + (5/3) * im02
        f1n = np.trapezoid(it2_n / nug, nug) / np.trapezoid(it1_n / nug, nug)
        f1y = np.trapezoid(it2_y / nug, nug) / np.trapezoid(it1_y / nug, nug)
        f2y = np.trapezoid(it2_y / nug**2, nug) / np.trapezoid(it1_y / nug**2, nug)
        f3y = np.trapezoid(it2_y / nug**3, nug) / np.trapezoid(it1_y / nug**3, nug)
        print(f"    Nc={Nc:3d}: F_1^21 (no f2)={f1n:+.4f} | F_1^21 (+f2)={f1y:+.4f} | F_2^21 (+f2)={f2y:+.4f} | F_3^21 (+f2)={f3y:+.4f}")
        if Nc == 100: assert abs(f1y) < 0.12 and abs(f2y) < 0.25
    print()


if __name__ == "__main__":
    run_part1_gtb_audit()
    run_part2_exact_theorems()
    run_part3_dual_lp()
    run_part4_pole_tracking()
    print(f"ALL VERIFICATION ASSERTIONS PASSED (exit 0). Total runtime: {time.perf_counter() - t_global:.2f} s.")
