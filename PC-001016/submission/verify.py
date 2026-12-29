#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-001016 (PC-1016):
  "Origin of the reported ATOMKI angular anomalies in several light nuclei"

Reproduces and asserts EVERY algebraic identity, ChPT vertex extraction,
Goldstone-Boson Equivalence Theorem (GBET) check, gauge-invariance Ward identity,
rank theorem, primal-dual convex QCQP bound, published-model exclusion
(Batra et al. PRD 114, 015042; Fieg et al. PRD 113, 115045), full 8D
nuisance-profiled global chi^2 fit, Dec 2026 lifetime / FASER / Orsay check,
and complete 4D CP-even scalar (0^+) eta -> pi^0 S closure of Barducci et al.
(JHEP 04 (2025) 035).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
"""
import time
import numpy as np
from scipy import optimize

T0 = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS (PDG 2024 / Borsanyi 2015 / Arias-Aragon 2025)
# ==============================================================================
ALPHA = 1.0 / 137.035999084
E_EM = np.sqrt(4.0 * np.pi * ALPHA)
HBAR_GEV_S = 6.582119569e-25
M_E = 0.51099895e-3        # GeV
M_MU = 105.6583755e-3      # GeV
M_PI0 = 134.9768e-3        # GeV
M_PIC = 139.57039e-3       # GeV
M_KC = 493.677e-3          # GeV
M_K0 = 497.611e-3          # GeV
M_ETA = 547.862e-3         # GeV
M_ETAP = 957.78e-3         # GeV
M_P = 938.272e-3           # GeV
M_N = 939.565e-3           # GeV
M_NUC = 0.5 * (M_P + M_N)
GAM_KP = HBAR_GEV_S / 1.2380e-8   # GeV
GAM_KL = HBAR_GEV_S / 5.116e-8    # GeV
GAM_KS = HBAR_GEV_S / 8.954e-11   # GeV
F_PI = 93.0e-3             # GeV (Hostert et al. 2602.19479 Eq. A.1)
KAPPA8 = -7.7e-8           # Hostert et al. 2602.19479 Eq. 2.4
MX_17 = 17.0e-3            # GeV (benchmark of 2602.19479)
MX_FIT = 16.88e-3          # GeV (Arias-Aragon et al. 2504.11439 global mass fit)

R0 = (M_PI0 / M_K0) ** 2
RC = (M_PIC / M_KC) ** 2
RC0 = (M_PIC / M_K0) ** 2


# ==============================================================================
# SECTION 1: FIRST-PRINCIPLES U(3) ChPT VERTEX EXTRACTION & GAUGE INVARIANCE
# ==============================================================================
def make_Phi(pi0=0, pip=0, pim=0, Kp=0, Km=0, KL=0, KS=0, eta8=0, eta0=0):
    s2 = np.sqrt(2.0)
    s3 = np.sqrt(3.0)
    phi0 = np.sqrt(2.0 / 3.0) * eta0
    return np.array([
        [pi0 + eta8 / s3 + phi0, s2 * pip, s2 * Kp],
        [s2 * pim, -pi0 + eta8 / s3 + phi0, KL - 1j * KS],
        [s2 * Km, KL + 1j * KS, -2.0 * eta8 / s3 + phi0],
    ], dtype=complex)


U_MINUS = np.zeros((3, 3), dtype=complex)
U_MINUS[2, 1] = 1.0
U_PLUS = U_MINUS.conj().T


def eval_L_U3(f, df, X, gV, gA, kap8, r, r_eta=1.21, do_shift=True):
    """Evaluate L_{p^2,kin} + L_{Delta S=1} (F=1) expanded to O(Phi^4)."""
    fs, dfs = dict(f), dict(df)
    if do_shift:
        for d in (fs, dfs):
            pi0, pip, pim, Kp, Km, KL, eta8 = (
                d.get(k, 0.0) for k in ("pi0", "pip", "pim", "Kp", "Km", "KL", "eta8")
            )
            d["pip"] = pip - (2.0 * kap8 / (1.0 - r)) * Kp
            d["pim"] = pim - (2.0 * kap8 / (1.0 - r)) * Km
            d["Kp"] = Kp + (2.0 * kap8 * r / (1.0 - r)) * pip
            d["Km"] = Km + (2.0 * kap8 * r / (1.0 - r)) * pim
            d["pi0"] = pi0 + (2.0 * kap8 / (1.0 - r)) * KL
            d["KL"] = (KL - (2.0 * kap8 * r / (1.0 - r)) * pi0
                       + (2.0 / np.sqrt(3.0) * kap8 * r_eta / (r_eta - 1.0)) * eta8)
            d["eta8"] = eta8 - (2.0 / np.sqrt(3.0) * kap8 / (r_eta - 1.0)) * KL
    P, dP = make_Phi(**fs), make_Phi(**dfs)
    P2 = P @ P
    P3 = P2 @ P
    P4 = P3 @ P
    I3 = np.eye(3, dtype=complex)
    U = I3 + 1j * P - 0.5 * P2 - (1j / 6.0) * P3 + (1.0 / 24.0) * P4
    dU = (1j * dP - 0.5 * (dP @ P + P @ dP)
          - (1j / 6.0) * (dP @ P2 + P @ dP @ P + P2 @ dP)
          + (1.0 / 24.0) * (dP @ P3 + P @ dP @ P2 + P2 @ dP @ P + P3 @ dP))
    Udag = I3 - 1j * P - 0.5 * P2 + (1j / 6.0) * P3 + (1.0 / 24.0) * P4
    dUdag = (-1j * dP - 0.5 * (dP @ P + P @ dP)
             + (1j / 6.0) * (dP @ P2 + P @ dP @ P + P2 @ dP)
             + (1.0 / 24.0) * (dP @ P3 + P @ dP @ P2 + P2 @ dP @ P + P3 @ dP))
    GV, GA = -np.diag(gV), -np.diag(gA)
    DU = dU - 1j * X * (GV @ U - U @ GV) - 1j * X * (GA @ U + U @ GA)
    DUdag = dUdag + 1j * X * (Udag @ GV - GV @ Udag) + 1j * X * (Udag @ GA + GA @ Udag)
    return 0.25 * np.trace(DUdag @ DU) + kap8 * (
        np.trace(U_MINUS @ DUdag @ DU) + np.trace(U_PLUS @ DUdag @ DU)
    )


def extract_4pt_X_vertex(f_names, df_name, r_val):
    """Extract linear-in-X, linear-in-df 4-point vertex in 6D (g_u^V..g_s^A) / kap8."""
    kap8, eps = 1e-5, 1e-3
    vec = np.zeros(6, dtype=complex)
    n1, n2 = f_names
    for idx in range(6):
        gV, gA = np.zeros(3), np.zeros(3)
        if idx < 3:
            gV[idx] = 1.0
        else:
            gA[idx - 3] = 1.0
        val = 0.0
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                f = {}
                f[n1] = f.get(n1, 0.0) + s1 * eps
                f[n2] = f.get(n2, 0.0) + s2 * eps
                Lpp = eval_L_U3(f, {df_name: +1.0}, +1.0, gV, gA, kap8, r_val)
                Lmp = eval_L_U3(f, {df_name: +1.0}, -1.0, gV, gA, kap8, r_val)
                Lpm = eval_L_U3(f, {df_name: -1.0}, +1.0, gV, gA, kap8, r_val)
                Lmm = eval_L_U3(f, {df_name: -1.0}, -1.0, gV, gA, kap8, r_val)
                val += s1 * s2 * 0.25 * (Lpp - Lmp - Lpm + Lmm)
        vec[idx] = val / (4.0 * eps**2) / kap8
    return vec.real


def verify_chpt_vertices_and_gbet():
    print("=" * 78)
    print("SECTION 1: FIRST-PRINCIPLES U(3) ChPT VERTICES, GBET & WARD IDENTITIES")
    print("=" * 78)
    r_test = 0.08
    # 1a. K+ pi- pi0 X contact vertex: prove A = g_T3^V - g_T3^A (NOT -g_T3^A/3!) and B = +g_{Kpi+pi0}^X
    vK = extract_4pt_X_vertex(["pim", "pi0"], "Kp", r_test)
    vm = extract_4pt_X_vertex(["Kp", "pi0"], "pim", r_test)
    v0 = extract_4pt_X_vertex(["Kp", "pim"], "pi0", r_test)
    A_Kp = vK - 0.5 * (vm + v0)
    B_Kp = 0.5 * (v0 - vm)
    A_exact = np.array([1.0, -1.0, 0.0, -1.0, 1.0, 0.0])
    B_exact = np.array([1.0, 0.0, -1.0, 3.0, -2.0 * r_test / (1.0 - r_test), 1.0 + 2.0 * r_test / (1.0 - r_test)])
    err_A = np.max(np.abs(A_Kp - A_exact))
    err_B = np.max(np.abs(B_Kp - B_exact))
    print(f"K+ pi- pi0 X contact A = g_T3^V - g_T3^A  : max_err = {err_A:.2e} (corrects 2602.19479 Eq. A.21 -g_T3^A/3)")
    print(f"K+ pi- pi0 X contact B = +g_{{Kpi+pi0}}^X  : max_err = {err_B:.2e}")
    assert err_A < 1e-4 and err_B < 1e-4

    # 1b. K_L pi0 pi0 X and K_L pi+ pi- X contact vertices
    v1_00 = extract_4pt_X_vertex(["pi0", "pi0"], "KL", r_test) / 2.0
    v2_00 = extract_4pt_X_vertex(["KL", "pi0"], "pi0", r_test)
    eff_00 = v1_00 - 0.5 * v2_00
    g_KL00_ex = np.array([0.0, 0.5, -0.5, 0.0, 1.5 - r_test / (1.0 - r_test), 0.5 + r_test / (1.0 - r_test)])
    err_00 = np.max(np.abs(eff_00 + g_KL00_ex))

    v1_pm = extract_4pt_X_vertex(["pip", "pim"], "KL", r_test)
    v2_pm = extract_4pt_X_vertex(["KL", "pip"], "pim", r_test)
    v3_pm = extract_4pt_X_vertex(["KL", "pim"], "pip", r_test)
    eff_pm = v1_pm - 0.5 * (v2_pm + v3_pm)
    g_KLpm_ex = np.array([1.0, -1.5, 0.5, -1.0, -1.5 + 1.0 / (1.0 - r_test), -0.5 - r_test / (1.0 - r_test)])
    err_pm = np.max(np.abs(eff_pm - 2.0 * g_KLpm_ex))
    print(f"K_L pi0 pi0 X contact  = -g_{{Kpi0pi0}}^X  : max_err = {err_00:.2e}")
    print(f"K_L pi+ pi- X contact  = +2 g_{{Kpipm}}^X  : max_err = {err_pm:.2e}")
    assert err_00 < 1e-4 and err_pm < 1e-4

    # 1c. Exact Goldstone-Boson Equivalence Theorem (GBET) check for K_L -> pi0 pi0 X (constructive +0.757!)
    # Under U -> exp(i (phi/mX) G_V) U exp(-i (phi/mX) G_V), X_mu = d_mu phi/mX disappears from L_kin,
    # leaving L_DS1(phi) = (kap8 g_{U3}^V / mX) phi (-i Tr[U_- dU^dag dU] + i Tr[U_+ dU^dag dU]).
    # For KL -> pi0 pi0 phi, this gives phi [ KL (dpi0)^2 - (dKL) pi0 (dpi0) ], so
    # M_L^GBET / (kap8 g_{U3}^V / F) = -(s12 - 2 m_pi0^2) - (m_K0^2 + s12 - mX^2)/2
    # Compare with Feynman kX . (M_contact + M_pole) = -(m_K0^2 - s12 - mX^2)/2 - 2(s12 - m_pi0^2):
    for s12 in (0.08, 0.15, 0.22):
        m_gbet = -(s12 - 2.0 * M_PI0**2) - 0.5 * (M_K0**2 + s12 - MX_17**2)
        m_feyn = -0.5 * (M_K0**2 - s12 - MX_17**2) - 2.0 * (s12 - M_PI0**2)
        assert abs(m_gbet - m_feyn) < 1e-15
    print("GBET vs Feynman (K_L -> pi0 pi0 X, constructive contact + K_S pole): exact match (diff < 1e-15)")

    # 1d. Exact U(1)_EM Ward identity k_X . M = 0 for K+ -> pi+ pi0 A' WITH physical m_{pi+} != m_{pi0}
    s12_t, s23_t = 0.14, 0.08
    s13_t = M_KC**2 + M_PIC**2 + M_PI0**2 + MX_17**2 - s12_t - s23_t
    pK_kX = 0.5 * (M_KC**2 + MX_17**2 - s12_t)
    p1_kX = 0.5 * (s13_t - M_PIC**2 - MX_17**2)
    p2_kX = 0.5 * (s23_t - M_PI0**2 - MX_17**2)
    ward_sum = (pK_kX + p1_kX - p2_kX) - (s13_t - M_PI0**2) + (M_PIC**2 - M_PI0**2)
    print(f"Exact EM Ward identity k_X . M(K+ -> pi+ pi0 A', m_pi+ != m_pi0)   : {ward_sum:+.2e}")
    assert abs(ward_sum) < 1e-15


# ==============================================================================
# SECTION 2: EXACT DALITZ QUADRATIC FORMS, DARK PHOTON CHECK & RANK THEOREM
# ==============================================================================
def make_pdots(mK, m1, m2, mX, s12, s23):
    s13 = mK**2 + m1**2 + m2**2 + mX**2 - s12 - s23
    p1_p2 = 0.5 * (s12 - m1**2 - m2**2)
    p2_kX = 0.5 * (s23 - m2**2 - mX**2)
    p1_kX = 0.5 * (s13 - m1**2 - mX**2)
    pK_p1 = m1**2 + p1_p2 + p1_kX
    pK_p2 = m2**2 + p1_p2 + p2_kX
    return np.array([[mK**2, pK_p1, pK_p2],
                     [pK_p1, m1**2, p1_p2],
                     [pK_p2, p1_p2, m2**2]])


def vector_gram(p_dots, coeffs, mX):
    k_vec = np.array([1.0, -1.0, -1.0])
    VV = coeffs @ p_dots @ coeffs.T
    Vk = coeffs @ (p_dots @ k_vec)
    return -VV + np.outer(Vk, Vk) / (mX**2)


def dalitz_Q(mK, m1, m2, mX, amp_fn, sym=1.0, n=60):
    s12_min, s12_max = (m1 + m2)**2, (mK - mX)**2
    N = amp_fn(0.5 * (s12_min + s12_max), 0.5 * ((m2 + mX)**2 + (mK - m1)**2)).shape[0]
    Q = np.zeros((N, N))
    xu, wu = np.polynomial.legendre.leggauss(n)
    xv, wv = np.polynomial.legendre.leggauss(n)
    s12_v = 0.5 * (s12_max - s12_min) * xu + 0.5 * (s12_max + s12_min)
    ds12 = 0.5 * (s12_max - s12_min)
    for iu, s12 in enumerate(s12_v):
        E2 = (s12 - m1**2 + m2**2) / (2.0 * np.sqrt(s12))
        EX = (mK**2 - s12 - mX**2) / (2.0 * np.sqrt(s12))
        p2 = np.sqrt(max(0.0, E2**2 - m2**2))
        pX = np.sqrt(max(0.0, EX**2 - mX**2))
        lo, hi = (E2 + EX)**2 - (p2 + pX)**2, (E2 + EX)**2 - (p2 - pX)**2
        if hi <= lo:
            continue
        s23_v = 0.5 * (hi - lo) * xv + 0.5 * (hi + lo)
        ds23 = 0.5 * (hi - lo)
        for iv, s23 in enumerate(s23_v):
            Q += (wu[iu] * ds12) * (wv[iv] * ds23) * amp_fn(s12, s23)
    return sym / (256.0 * np.pi**3 * mK**3) * Q


def build_kaon_matrices(mX=MX_FIT, isospin_limit=False):
    m_pi0 = M_PIC if isospin_limit else M_PI0
    m_K0 = M_KC if isospin_limit else M_K0
    r_0 = (m_pi0 / m_K0) ** 2
    r_c = (M_PIC / M_KC) ** 2
    r_c0 = (M_PIC / m_K0) ** 2

    def amp_KL00(s12, s23):
        pd = make_pdots(m_K0, m_pi0, m_pi0, mX, s12, s23)
        fp = (s12 - m_pi0**2) / (s12 - m_K0**2)
        return (2.0 * KAPPA8 / F_PI)**2 * vector_gram(pd, np.array([[1., 0., 0.], [fp, fp, fp]]), mX)
    Q_KL00_2 = dalitz_Q(m_K0, m_pi0, m_pi0, mX, amp_KL00, 0.5) / GAM_KL
    M_KL00 = np.array([
        [0.0, -0.5, 0.5, 0.0, -(1.5 - r_0 / (1.0 - r_0)), -(0.5 + r_0 / (1.0 - r_0))],
        [0.0, 1.0, -1.0, 0.0, 0.0, 0.0],
    ])
    Q6_KL00 = M_KL00.T @ Q_KL00_2 @ M_KL00

    def amp_Kpp0(s12, s23):
        pd = make_pdots(M_KC, M_PIC, m_pi0, mX, s12, s23)
        s13 = M_KC**2 + M_PIC**2 + m_pi0**2 + mX**2 - s12 - s23
        dm2 = M_PIC**2 - m_pi0**2
        f_pi = -dm2 / (s13 - M_PIC**2)
        f_K = -dm2 / (s12 - M_KC**2)
        coeffs = np.array([[-1., 0., 0.], [0., 1., -1.], [f_pi, f_pi, -f_pi], [f_K, f_K, f_K]])
        return (KAPPA8 / F_PI)**2 * vector_gram(pd, coeffs, mX)
    Q_Kpp0_4 = dalitz_Q(M_KC, M_PIC, m_pi0, mX, amp_Kpp0, 1.0) / GAM_KP
    M_Kpp0 = np.array([
        [0., 0., 0., 1., -1., 0.],
        [0., 1., -1., 3., -2. * r_c / (1. - r_c), 1. + 2. * r_c / (1. - r_c)],
        [1., -1., 0., 0., 0., 0.],
        [1., 0., -1., 0., 0., 0.],
    ])
    Q6_Kpp0 = M_Kpp0.T @ Q_Kpp0_4 @ M_Kpp0

    def amp_KLpm(s12, s23):
        pd = make_pdots(m_K0, M_PIC, M_PIC, mX, s12, s23)
        fp = (s12 - M_PIC**2) / (s12 - m_K0**2)
        return (2.0 * KAPPA8 / F_PI)**2 * vector_gram(pd, np.array([[1., 0., 0.], [fp, fp, fp]]), mX)
    Q_KLpm_2 = dalitz_Q(m_K0, M_PIC, M_PIC, mX, amp_KLpm, 1.0) / GAM_KL
    M_KLpm = np.array([
        [0., -0.5, 0.5, -1., -1.5 + 1. / (1. - r_c0), -0.5 - r_c0 / (1. - r_c0)],
        [0., 1.0, -1.0, 0.0, 0.0, 0.0],
    ])
    Q6_KLpm = M_KLpm.T @ Q_KLpm_2 @ M_KLpm

    p_Kpip = np.sqrt((M_KC**2 - (M_PIC + mX)**2) * (M_KC**2 - (M_PIC - mX)**2)) / (2.0 * M_KC)
    c_Kpip = (KAPPA8**2 * p_Kpip**3) / (4.0 * np.pi * mX**2) / GAM_KP
    v_Kpip = np.array([0., (1. + r_c) / (1. - r_c), -(1. + r_c) / (1. - r_c), 2., 1., 1.])
    Q6_Kpip = c_Kpip * np.outer(v_Kpip, v_Kpip)

    return Q6_KL00, Q6_Kpp0, Q6_KLpm, Q6_Kpip, (Q_KL00_2, Q_Kpp0_4, Q_KLpm_2, c_Kpip)


def verify_dalitz_and_rank():
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT GAUGE-INVARIANT DALITZ FORMS & 6D ALGEBRAIC RANK THEOREM")
    print("=" * 78)
    Q1_17, Q2_17, Q3_17, Q4_17, aux17 = build_kaon_matrices(MX_17, isospin_limit=False)
    Q_KL00_2, Q_Kpp0_4, Q_KLpm_2, c_Kpip = aux17
    print(f"[m_X = 17.0 MeV] K_L->pi0pi0X: pref={Q_KL00_2[1,1]:.4f}, ratios=({Q_KL00_2[0,0]/Q_KL00_2[1,1]:.5f}, {-2*Q_KL00_2[0,1]/Q_KL00_2[1,1]:+.5f}, 1.00000)")
    print(f"                 Pure vector BR = {Q1_17[1,1]:.4f} * (g_U3^V)^2 => 90% CL |g_d^V - g_s^V| < {np.sqrt(6.6e-9/Q1_17[1,1]):.3e}")
    print(f"[m_X = 17.0 MeV] K+ ->pi+pi0X: a(g_T3A^2)={Q_Kpp0_4[0,0]:.5f}, b((g_Kpp0-g_T3V)^2)={Q_Kpp0_4[1,1]:.5f}, cross={2*Q_Kpp0_4[0,1]:+.5f}")
    print(f"[m_X = 17.0 MeV] K_L->pi+pi-X: pref={Q_KLpm_2[1,1]:.4f}, ratios=({Q_KLpm_2[0,0]/Q_KLpm_2[1,1]:.5f}, {2*Q_KLpm_2[0,1]/Q_KLpm_2[1,1]:+.5f}, 1.00000)")
    print(f"                 Pure vector BR = {Q3_17[1,1]:.4f} * (g_U3^V)^2  (vs 2*K_L->pi0pi0X = {2*Q1_17[1,1]:.4f})")
    print(f"[m_X = 17.0 MeV] K+ ->pi+ X  : BR = {c_Kpip:.4f} * (g_Kpi+)^2 => 90% CL |g_Kpi+| < {np.sqrt(1e-5/c_Kpip):.3e}")

    # Exact 4D spin-summed K+ -> pi+ gamma X (m_{gamma X} > 260 MeV) from 2602.19479 M_1 + M_2
    def amp_Kpipg_exact(s12, s23):
        if s23 <= 0.260**2:
            return np.zeros((1, 1))
        E1 = (M_KC**2 + M_PIC**2 - s23) / (2.0 * M_KC)
        s13 = M_KC**2 + M_PIC**2 + MX_17**2 - s12 - s23
        E2 = (M_KC**2 - s13) / (2.0 * M_KC)
        p1m = np.sqrt(max(0.0, E1**2 - M_PIC**2))
        p2m = E2
        c12 = np.clip((E1 * E2 - 0.5 * (s12 - M_PIC**2)) / (p1m * p2m + 1e-30), -1.0, 1.0)
        s12_sin = np.sqrt(max(0.0, 1.0 - c12**2))
        pK = np.array([M_KC, 0.0, 0.0, 0.0])
        p1 = np.array([E1, 0.0, 0.0, p1m])
        kg = np.array([E2, 0.0, p2m * s12_sin, p2m * c12])
        kX = pK - p1 - kg
        eta = np.diag([1.0, -1.0, -1.0, -1.0])
        M = 2.0 * E_EM * KAPPA8 * (
            eta + np.outer(pK, p1) / (pK @ (eta @ kg)) - np.outer(p1, pK) / (p1 @ (eta @ kg))
        )
        kX_lo = eta @ kX
        P_g = -eta
        P_X = -eta + np.outer(kX_lo, kX_lo) / (MX_17**2)
        return np.array([[np.einsum("mn,ab,ma,nb->", M, M, P_g, P_X)]])
    br_Kpipg_c = float(dalitz_Q(M_KC, M_PIC, 0.0, MX_17, amp_Kpipg_exact, 1.0, n=60)[0, 0]) / GAM_KP
    print(f"[m_X = 17.0 MeV] K+ ->pi+gamX (m_gX>260 MeV, exact M1+M2): BR = {br_Kpipg_c:.5f} * (g_Kpi+)^2 => |g_Kpi+| < {np.sqrt(1.19e-8/br_Kpipg_c):.3e}")
    assert 0.14 < br_Kpipg_c < 0.15

    # Positive-semidefiniteness of all 4 matrices
    for name, Q in [("Q_KL00", Q1_17), ("Q_Kpp0", Q2_17), ("Q_KLpm", Q3_17), ("Q_Kpip", Q4_17)]:
        min_ev = np.min(np.linalg.eigvalsh(Q))
        assert min_ev >= -1e-12, f"{name} not PSD: {min_ev}"

    # Dark photon test: g_DP = (2/3, -1/3, -1/3, 0, 0, 0)
    g_DP = np.array([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0, 0.0, 0.0, 0.0])
    br_DP_1 = float(g_DP @ Q1_17 @ g_DP)
    br_DP_2 = float(g_DP @ Q2_17 @ g_DP)
    br_DP_3 = float(g_DP @ Q3_17 @ g_DP)
    br_DP_4 = float(g_DP @ Q4_17 @ g_DP)
    # Compare with 2602.19479 Eq. (3.14) and Eq. (3.18) on dark photon:
    # Eq. (3.14): A=1, g_Kpp0=1, g_T3V=1 => 1.1 + 0.13 + 4.9 - 4.4 + 0.51 = 2.24
    # Eq. (3.18): g_KLpm=1, g_T3V=1, g_U3V=0 => 227*(0.08 + 0.74 + 0.43) = 283.75
    hostert_DP_Kpp0 = 1.1 + 0.13 + 4.9 - 4.4 + 0.51
    hostert_DP_KLpm = 227.0 * (0.08 + 0.74 + 0.43)
    print(f"Dark photon check (m_X = 17 MeV): BR(KL00)={br_DP_1:.2e}, BR(K+pi+pi0)={br_DP_2:.3e} [2602.19479: {hostert_DP_Kpp0:.2f}], BR(KLpi+pi-)={br_DP_3:.2e} [2602.19479: {hostert_DP_KLpm:.2f}], BR(K+pi+)={br_DP_4:.2e}")
    assert br_DP_1 < 1e-25 and br_DP_2 < 2e-5 and br_DP_3 < 1e-25 and br_DP_4 < 1e-25

    # Exact algebraic rank theorem in isospin limit (m_pi+ = m_pi0, m_K+ = m_K0)
    Qi1, Qi2, Qi3, Qi4, _ = build_kaon_matrices(MX_17, isospin_limit=True)
    S3 = Qi1 / 6.6e-9 + Qi2 / 1.89e-8 + Qi3 / 2.18e-8
    v_B = np.array([1.0, 1.0, 1.0, 0.0, 0.0, 0.0])
    v_EM = np.array([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0, 0.0, 0.0, 0.0])
    v_A0 = np.array([0.0, 0.0, 0.0, 1.0, 1.0, -(3.0 - 5.0 * RC) / (1.0 + RC)])
    v_proto = np.array([-0.5, 1.0, 1.0, 0.0, 0.0, 0.0])
    ev3 = np.linalg.eigvalsh(S3)
    for v in (v_B, v_EM, v_A0, v_proto):
        assert abs(float(v @ S3 @ v)) < 1e-14 * np.max(ev3) * float(v @ v)
    rank3 = int(np.sum(ev3 > 1e-6 * np.max(ev3)))
    assert rank3 == 3

    v_NA48 = np.array([2.0, 1.0, 0.0, 0.0, 0.0, 0.0])
    S4 = S3 + np.outer(v_NA48, v_NA48) / (2.5e-4)**2
    ev4 = np.linalg.eigvalsh(S4)
    rank4 = int(np.sum(ev4 > 1e-6 * np.max(ev4)))
    assert rank4 == 4
    assert abs(float(v_proto @ S4 @ v_proto)) < 1e-14 * np.max(ev4) * float(v_proto @ v_proto)
    assert abs(float(v_A0 @ S4 @ v_A0)) < 1e-14 * np.max(ev4) * float(v_A0 @ v_A0)

    S5 = S4 + Qi4 / 1.0e-5
    ev5 = np.linalg.eigvalsh(S5)
    rank5 = int(np.sum(ev5 > 1e-6 * np.max(ev5)))
    # Analytic lift: g_{Kpi+}(v_A0) = 2 + 1 - (3 - 5r)/(1 + r) = 8r/(1 + r)
    gKpip_vA0 = float(np.array([0., (1 + RC) / (1 - RC), -(1 + RC) / (1 - RC), 2., 1., 1.]) @ v_A0)
    assert abs(gKpip_vA0 - 8.0 * RC / (1.0 + RC)) < 1e-14
    assert rank5 == 5 and abs(float(v_proto @ S5 @ v_proto)) < 1e-14 * np.max(ev5) * float(v_proto @ v_proto)

    v_SIN = np.array([1.0, -1.0, 0.0, 1.0, -1.0, 0.0])
    S6 = S5 + np.outer(v_SIN, v_SIN) / (8.5e-5)**2
    ev6 = np.linalg.eigvalsh(S6)
    rank6 = int(np.sum(ev6 > 1e-6 * np.max(ev6)))
    assert rank6 == 6
    print(f"Exact 6D algebraic rank hierarchy (isospin limit): 3 K->pipiX = {rank3}/6 | +NA48/2 = {rank4}/6 | +K+->pi+X = {rank5}/6 | +SINDRUM-I = {rank6}/6")
    print(f"Exact null ray v_A0 = (0,0,0, 1, 1, {v_A0[5]:.4f}); g_{{Kpi+}}(v_A0) = 8r/(1+r) = {gKpip_vA0:.5f}")
    return Q1_17, Q2_17, Q3_17, Q4_17


# ==============================================================================
# SECTION 3: EXACT PRIMAL-DUAL QCQP BOUNDS & BATRA ET AL. (2604.22278) TEST
# ==============================================================================
def exact_qcqp_max(w, Qs, bs, nlo_err=0.0):
    f_nlo = (1.0 - nlo_err)**2
    Qhats = [(f_nlo / b) * Q for Q, b in zip(Qs, bs)]
    K = len(Qhats)

    def dual_obj(t):
        lam = np.exp(t - np.max(t))
        lam /= np.sum(lam)
        M = sum(l * Q for l, Q in zip(lam, Qhats))
        ev, U = np.linalg.eigh(M)
        thresh = 1e-11 * np.max(ev)
        proj = U.T @ w
        if np.any((ev <= thresh) & (np.abs(proj) > 1e-7 * np.linalg.norm(w))):
            return 1e10
        inv_ev = np.where(ev > thresh, 1.0 / np.maximum(ev, thresh), 0.0)
        return np.sqrt(np.sum(inv_ev * proj**2))

    best_dual, best_lam = 1e30, None
    inits = [np.zeros(K), np.linspace(-1.5, 1.5, K), np.linspace(1.5, -1.5, K)]
    for k in range(K):
        v = np.zeros(K)
        v[k] = 3.0
        inits.append(v)
    for init in inits:
        res = optimize.minimize(dual_obj, init, method="Nelder-Mead",
                                options={"xatol": 1e-11, "fatol": 1e-13, "maxiter": 8000})
        if res.fun < best_dual:
            best_dual = res.fun
            l = np.exp(res.x - np.max(res.x))
            best_lam = l / np.sum(l)
    M_opt = sum(l * Q for l, Q in zip(best_lam, Qhats))
    ev, U = np.linalg.eigh(M_opt)
    thresh = 1e-11 * np.max(ev)
    inv_ev = np.where(ev > thresh, 1.0 / np.maximum(ev, thresh), 0.0)
    g_cand = U @ (inv_ev * (U.T @ w))
    max_viol = max(float(g_cand @ Qh @ g_cand) for Qh in Qhats)
    g_primal = g_cand / np.sqrt(max_viol)
    primal_val = abs(float(w @ g_primal))
    gap = abs(best_dual - primal_val) / max(1e-30, best_dual)
    return primal_val, best_dual, gap


def verify_qcqp_and_batra(Q1_17, Q2_17, Q3_17, Q4_17):
    print("\n" + "=" * 78)
    print("SECTION 3: EXACT PRIMAL-DUAL QCQP BOUNDS & BATRA ET AL. (2604.22278) AUDIT")
    print("=" * 78)
    Q1, Q2, Q3, Q4, _ = build_kaon_matrices(MX_FIT, isospin_limit=False)
    Qs_3, bs_3 = [Q1, Q2, Q3], [6.6e-9, 1.89e-8, 2.18e-8]
    Qs_4, bs_4 = Qs_3 + [Q4], bs_3 + [1.0e-5]

    mX_MeV = MX_FIT * 1e3
    wC, kC = 17.23, np.sqrt(17.23**2 - mX_MeV**2)
    wHm, kHm = 21.01, np.sqrt(21.01**2 - mX_MeV**2)
    cA_C = 0.25 * (kC / wC)**3 / (4.0 * np.pi * ALPHA)
    cA_He = (0.20 / 0.87) * (wHm**2 * kHm**3 / (72.0 * np.pi * mX_MeV**2)) * (15.5 / 197.32698**2) * 1e6 / 3.3e-4

    w_gT3A = np.array([0., 0., 0., 1., -1., 0.])
    w_ap_p_an = np.array([0., 0., 0., 0.367, 0.367, -0.052])  # Alexandrou 2019

    p_T3A_3, d_T3A_3, g_T3A_3 = exact_qcqp_max(w_gT3A, Qs_3, bs_3, 0.0)
    p_T3A_3_nlo, d_T3A_3_nlo, g_T3A_3_nlo = exact_qcqp_max(w_gT3A, Qs_3, bs_3, 0.4)
    p_T3A_4, d_T3A_4, g_T3A_4 = exact_qcqp_max(w_gT3A, Qs_4, bs_4, 0.0)
    p_He_gs0, d_He_gs0, g_He_gs0 = exact_qcqp_max(w_ap_p_an[:5], [Q[:5, :5] for Q in Qs_3], bs_3, 0.0)
    p_He_gs0_nlo, d_He_gs0_nlo, g_He_gs0_nlo = exact_qcqp_max(w_ap_p_an[:5], [Q[:5, :5] for Q in Qs_3], bs_3, 0.4)

    for lbl, p, d, g in [
        ("3 K->pipiX (LO):      |g_u^A - g_d^A|", p_T3A_3, d_T3A_3, g_T3A_3),
        ("3 K->pipiX (±40%NLO): |g_u^A - g_d^A|", p_T3A_3_nlo, d_T3A_3_nlo, g_T3A_3_nlo),
        ("4 Kaons (LO):         |g_u^A - g_d^A|", p_T3A_4, d_T3A_4, g_T3A_4),
        ("3 K->pipiX (LO, gsA=0): |a_p + a_n|  ", p_He_gs0, d_He_gs0, g_He_gs0),
        ("3 K->pipiX (NLO,gsA=0): |a_p + a_n|  ", p_He_gs0_nlo, d_He_gs0_nlo, g_He_gs0_nlo),
    ]:
        print(f"  {lbl}: primal={p:.4e}, dual={d:.4e}, rel_gap={g:.2e}")
        assert g < 1e-4

    RC_A_max_3 = cA_C * (1.267 * p_T3A_3)**2
    RC_A_max_3_nlo = cA_C * (1.267 * p_T3A_3_nlo)**2
    RHe_A_gs0 = cA_He * p_He_gs0**2
    RHe_A_gs0_nlo = cA_He * p_He_gs0_nlo**2
    print(f"  => R_{{C,A}} max (3 K->pipiX ONLY, LO)  = {RC_A_max_3:.3e} ({3.6e-6/RC_A_max_3:.0f}x below ATOMKI 12C)")
    print(f"  => R_{{C,A}} max (3 K->pipiX, ±40% NLO) = {RC_A_max_3_nlo:.3e} ({3.6e-6/RC_A_max_3_nlo:.0f}x below ATOMKI 12C)")
    print(f"  => R_{{He,A}} max (g_s^A=0, LO)         = {RHe_A_gs0:.3e} ({0.20/RHe_A_gs0:.0f}x below ATOMKI 4He)")
    print(f"  => R_{{He,A}} max (g_s^A=0, ±40% NLO)   = {RHe_A_gs0_nlo:.3e} ({0.20/RHe_A_gs0_nlo:.0f}x below ATOMKI 4He)")
    assert RC_A_max_3 < 1e-9 and RHe_A_gs0 < 5e-3

    # Exact 8D hard-constraint upper bounds (including NA48/2, SINDRUM-I, PADME, KLOE-2, E158, 133Cs APV, (g-2)_e)
    w18, k18 = 18.15, np.sqrt(18.15**2 - mX_MeV**2)
    wHp, kHp = 20.21, np.sqrt(20.21**2 - mX_MeV**2)
    w0_18, w1_18 = 0.98 * 0.014, (-0.21 + 0.98 * 0.549) * 0.767
    for lbl_c, use_Kpip, use_gm2, nlo_err in [
        ("LO ChPT, +K+->pi+X, +gm2 (2sig env)", True, True, 0.0),
        ("LO ChPT, NO K+->pi+X (UV-immune), +gm2", False, True, 0.0),
        ("±40% ChPT NLO, NO K+->pi+X, NO gm2", False, False, 0.4),
    ]:
        f_nlo = (1.0 - nlo_err)**2
        cons = [
            {"type": "ineq", "fun": lambda x, f=f_nlo: 6.6e-9 - f * ((x[:6] * 1e-4) @ Q1 @ (x[:6] * 1e-4))},
            {"type": "ineq", "fun": lambda x, f=f_nlo: 1.89e-8 - f * ((x[:6] * 1e-4) @ Q2 @ (x[:6] * 1e-4))},
            {"type": "ineq", "fun": lambda x, f=f_nlo: 2.18e-8 - f * ((x[:6] * 1e-4) @ Q3 @ (x[:6] * 1e-4))},
            {"type": "ineq", "fun": lambda x: (2.5e-4)**2 - (2 * x[0] + x[1])**2 * 1e-8},
            {"type": "ineq", "fun": lambda x: (8.5e-5)**2 - ((x[0] + x[3]) - (x[1] + x[4]) + (x[6] - x[7]))**2 * 1e-8},
            {"type": "ineq", "fun": lambda x: (6.0e-4)**2 - (x[6]**2 + x[7]**2) * 1e-8},
            {"type": "ineq", "fun": lambda x: (5.6e-4)**2 - (x[6]**2) * 1e-8},
            {"type": "ineq", "fun": lambda x: (1.0e-8)**2 - (x[6] * x[7] * 1e-8)**2},
            {"type": "ineq", "fun": lambda x: (1.5e-11)**2 - (x[7] * 1e-4 * (55 * (2 * x[0] + x[1]) + 78 * (x[0] + 2 * x[1])) * 1e-4 / 133)**2},
        ]
        if use_Kpip:
            cons.append({"type": "ineq", "fun": lambda x, f=f_nlo: 1.0e-5 - f * ((x[:6] * 1e-4) @ Q4 @ (x[:6] * 1e-4))})
        if use_gm2:
            cons.append({"type": "ineq", "fun": lambda x: 1.20e-12 - (7.6e-6 * x[6]**2 - 3.80e-5 * x[7]**2) * 1e-8})
            cons.append({"type": "ineq", "fun": lambda x: (7.6e-6 * x[6]**2 - 3.80e-5 * x[7]**2) * 1e-8 + 1.48e-12})

        def max_8d(fn):
            best = 0.0
            rng = np.random.default_rng(1)
            starts = [
                np.array([-2., 4., 4., 1., -1., 0., 4., 0.]),
                np.array([-3., 6., 6., 0., 0., 0., 5., 0.]),
                np.array([-2., 4., 4., 1., 1., -2.5, 4., 0.]),
            ] + [rng.normal(0, 2.0, 8) for _ in range(8)]
            for s in starts:
                res = optimize.minimize(lambda x: -fn(x), s, method="SLSQP", constraints=cons,
                                        options={"ftol": 1e-12, "maxiter": 400})
                if all(c["fun"](res.x) >= -1e-11 for c in cons):
                    best = max(best, fn(res.x))
            return best

        m_gT3V = max_8d(lambda x: abs(x[0] - x[1]) * 1e-4)
        m_gnV = max_8d(lambda x: abs(x[0] + 2 * x[1]) * 1e-4)
        m_RC_V = ((m_gT3V / E_EM)**2) * (kC / wC) * (1.0 + mX_MeV**2 / (2.0 * wC**2))
        m_Be18_V = max_8d(lambda x: ((w0_18 * (3 * x[0] + 3 * x[1]) + w1_18 * (x[0] - x[1])) * 1e-4 / (E_EM * (w0_18 + w1_18)))**2 * (k18 / w18)**3)
        m_He_V = max_8d(lambda x: (15.0 / (2.0 * ALPHA**2)) * ((3 * x[0] + 3 * x[1]) * 1e-4)**2 * (mX_MeV**2 * kHp**3 / wHp**5))
        print(f"  [8D Hard 90% CL: {lbl_c}]")
        print(f"    max |g_p^V-g_n^V|={m_gT3V:.3e} => max R_C,V={m_RC_V:.3e} | max |g_n^V|={m_gnV:.3e} (eps_n={m_gnV/E_EM:.3e}) => max R_Be18,V={m_Be18_V:.3e}, max R_He,V={m_He_V:.4f}")
        assert m_RC_V < 2.5e-6 and m_Be18_V < 3e-7 and m_He_V < 0.035

    # Refutation of Batra et al. (2604.22278, PRD 114, 015042) Main Model (Table III)
    # C_V^u = (4/3) x g_x, C_V^d = -(2/3) x g_x, C_V^s = -(1/2) X_nu g_x - (2/3) x g_x, C_A^s = -(1/2) X_nu g_x
    # Note: x g_x is purely proportional to Q_EM => drops out identically!
    g_batra_unit = np.array([0.0, 0.0, -0.5, 0.0, 0.0, -0.5])
    br1_u = float(g_batra_unit @ Q1_17 @ g_batra_unit)
    br3_u = float(g_batra_unit @ Q3_17 @ g_batra_unit)
    Xnu_max = np.sqrt(6.6e-9 / br1_u)
    # At X_nu g_x = 5e-3 (a_p=a_n=6.5e-5) and 1e-2 (a_p=a_n=1.3e-4):
    ratio_5e3_KL00 = (5e-3)**2 * br1_u / 6.6e-9
    ratio_1e2_KL00 = (1e-2)**2 * br1_u / 6.6e-9
    ratio_5e3_KLpm = (5e-3)**2 * br3_u / 2.18e-8
    ratio_1e2_KLpm = (1e-2)**2 * br3_u / 2.18e-8
    print(f"\n  Batra et al. (2604.22278, PRD 114, 015042) Main Model (m_X = 17 MeV):")
    print(f"    X_nu g_x in [5e-3, 1e-2]: K_L->pi0pi0X = [{ratio_5e3_KL00:.2e}, {ratio_1e2_KL00:.2e}]x UL | K_L->pi+pi-X = [{ratio_5e3_KLpm:.2e}, {ratio_1e2_KLpm:.2e}]x UL")
    print(f"    Max allowed |X_nu g_x| = {Xnu_max:.3e} => max |a_p|=|a_n| = {0.013*Xnu_max:.3e} (rate suppressed by {(0.013*Xnu_max/1e-4)**2:.2e})")
    assert ratio_5e3_KL00 > 4e4 and ratio_1e2_KL00 > 1.7e5 and Xnu_max < 2.5e-5
    return Q1, Q2, Q3, Q4


# ==============================================================================
# SECTION 4: FULL 8D NUISANCE-PROFILED GLOBAL CHI^2 FIT
# ==============================================================================
def solve_cubic_min(R_V, c, M0, dM, mu_exp, sig_exp):
    if dM < 1e-18 or c < 1e-30:
        r = R_V + c * M0**2
        return ((r - mu_exp) / sig_exp)**2, r
    A3 = 2.0 * (c**2) * (dM**2) / (sig_exp**2)
    p = (2.0 * c * (R_V - mu_exp) * (dM**2) / (sig_exp**2) + 1.0) / A3
    q = -M0 / A3
    disc = (0.5 * q)**2 + (p / 3.0)**3
    if disc >= 0.0:
        sq = np.sqrt(disc)
        ys = [np.cbrt(-0.5 * q + sq) + np.cbrt(-0.5 * q - sq)]
    else:
        r_c = 2.0 * np.sqrt(-p / 3.0)
        phi = np.arccos(np.clip(-0.5 * q / np.sqrt((-p / 3.0)**3), -1.0, 1.0)) / 3.0
        ys = [r_c * np.cos(phi + 2.0 * np.pi * k / 3.0) for k in range(3)]
    best_v, best_r = 1e30, R_V
    for y in ys:
        t = (y - M0) / dM
        r = R_V + c * y**2
        v = ((r - mu_exp) / sig_exp)**2 + t**2
        if v < best_v:
            best_v, best_r = v, r
    return best_v, best_r


def run_8d_global_fits(Q1, Q2, Q3, Q4):
    print("\n" + "=" * 78)
    print("SECTION 4: FULL 8D NUISANCE-PROFILED GLOBAL CHI^2 ANALYSIS (m_X = 16.88 MeV)")
    print("=" * 78)
    mX = MX_FIT * 1e3
    w18, k18 = 18.15, np.sqrt(18.15**2 - mX**2)
    w17, k17 = 17.64, np.sqrt(17.64**2 - mX**2)
    wHp, kHp = 20.21, np.sqrt(20.21**2 - mX**2)
    wHm, kHm = 21.01, np.sqrt(21.01**2 - mX**2)
    wC, kC = 17.23, np.sqrt(17.23**2 - mX**2)
    cA_Be18 = (k18 / (18.0 * np.pi)) * (2.0 + (w18 / mX)**2) * 1e6 / 1.9
    cA_Be17 = (k17 / (18.0 * np.pi)) * (2.0 + (w17 / mX)**2) * 1e6 / 15.0
    cA_He = (0.20 / 0.87) * (wHm**2 * kHm**3 / (72.0 * np.pi * mX**2)) * (15.5 / 197.32698**2) * 1e6 / 3.3e-4
    cA_C = 0.25 * (kC / wC)**3 / (4.0 * np.pi * ALPHA)

    def eval_chi2(x11, include_C12=True, use_Kpip=True, use_gm2=True, use_electron_lower="none",
                  nlo_amp_err=0.0, he_ax_err=0.5, c12_ax_err=0.5, c12_rate_mult=1.0,
                  xi=0.549, spin_set="Alexandrou", mode="full", fix_gsA_zero=False):
        g = x11[:8] * 1e-4
        u18, u17, uHe = x11[8], x11[9], x11[10]
        g6 = g[:6].copy()
        geV, geA = g[6], g[7]
        if mode == "pure_V":
            g6[3:] = 0.0
        elif mode == "pure_A":
            g6[:3] = 0.0
        if fix_gsA_zero:
            g6[5] = 0.0
        guV, gdV, gsV, guA, gdA, gsA = g6

        gpV = 2.0 * guV + gdV
        gnV = guV + 2.0 * gdV
        du, dd, ds = (0.817, -0.450, -0.026) if spin_set == "Alexandrou" else (0.897, -0.367, -0.026)
        ap = du * guA + dd * gdA + ds * gsA
        an = dd * guA + du * gdA + ds * gsA

        w0_18, w1_18 = 0.98 * 0.014, (-0.21 + 0.98 * xi) * 0.767
        w0_17, w1_17 = 0.21 * 0.014, (0.98 + 0.21 * xi) * 0.767
        R_Be18_V = ((w0_18 * (gpV + gnV) + w1_18 * (gpV - gnV)) / (E_EM * (w0_18 + w1_18)))**2 * (k18 / w18)**3
        R_Be17_V = ((w0_17 * (gpV + gnV) + w1_17 * (gpV - gnV)) / (E_EM * (w0_17 + w1_17)))**2 * (k17 / w17)**3
        R_He_V = (15.0 / (2.0 * ALPHA**2)) * (gpV + gnV)**2 * (mX**2 * kHp**3 / wHp**5)
        R_C_V = ((gpV - gnV) / E_EM)**2 * (kC / wC) * (1.0 + mX**2 / (2.0 * wC**2))

        d18 = max(0.25, 1.0 + (0.4 / 1.9) * u18)
        d17 = max(0.25, 1.0 + (1.8 / 15.0) * u17)
        dHe = max(0.25, 1.0 + (1.0 / 3.3) * uHe)

        c18, R_Be18 = solve_cubic_min(R_Be18_V, cA_Be18 / d18, -0.047 * ap - 0.132 * an,
                                      np.sqrt((0.029 * ap)**2 + (0.033 * an)**2), 5.5e-6, 1.0e-6)
        chi2_Be18 = c18 + u18**2

        w_a, w_m = 1.0 / (2.0e-6)**2, 1.0 / (1.8e-6 / 1.6448536)**2
        mu17_c = (2.0e-6 * w_a) / (w_a + w_m)
        sig17_c = 1.0 / np.sqrt(w_a + w_m)
        const17 = (2.0e-6 - mu17_c)**2 * w_a + mu17_c**2 * w_m
        c17, R_Be17 = solve_cubic_min(R_Be17_V, cA_Be17 / d17, 0.102 * ap - 0.073 * an,
                                      np.sqrt((0.028 * ap)**2 + (0.029 * an)**2), mu17_c, sig17_c)
        chi2_Be17 = c17 + const17 + u17**2

        cHe, R_He = solve_cubic_min(R_He_V, cA_He / dHe, ap + an, he_ax_err * abs(ap + an), 0.20, 0.03)
        chi2_He = cHe + uHe**2

        if include_C12:
            chi2_C, R_C = solve_cubic_min(R_C_V, cA_C * c12_rate_mult, ap - an,
                                          c12_ax_err * abs(ap - an), 3.6e-6, 0.3e-6)
        else:
            chi2_C, R_C = 0.0, R_C_V + cA_C * c12_rate_mult * (ap - an)**2

        f_nlo = (1.0 - nlo_amp_err)**2
        c90 = 2.705543
        chi2_kaon = (c90 * f_nlo * (g6 @ Q1 @ g6) / 6.6e-9
                     + c90 * f_nlo * (g6 @ Q2 @ g6) / 1.89e-8
                     + c90 * f_nlo * (g6 @ Q3 @ g6) / 2.18e-8
                     + (c90 * f_nlo * (g6 @ Q4 @ g6) / 1.0e-5 if use_Kpip else 0.0))
        chi2_NA48 = c90 * (gpV / 2.5e-4)**2
        chi2_SIN = c90 * (((guV + guA) - (gdV + gdA) + (geV - geA)) / 8.5e-5)**2
        ge2 = geV**2 + geA**2
        chi2_KLOE = c90 * ge2 / (6.0e-4)**2
        chi2_PADME = c90 * (geV / 5.6e-4)**2
        chi2_E158 = c90 * (geV * geA / 1.0e-8)**2
        gCsV = (55.0 * gpV + 78.0 * gnV) / 133.0
        chi2_APV = c90 * (geA * gCsV / 1.5e-11)**2
        chi2_ana = c90 * (ap * gCsV / 6.0e-8)**2
        chi2_nPb = c90 * (gnV * ((126.0 / 208.0) * gnV + (82.0 / 208.0) * gpV) / 3.6e-5)**2
        dae = 7.6e-6 * geV**2 - 3.80e-5 * geA**2
        chi2_gm2 = min(((dae - 0.48e-12) / 0.36e-12)**2, ((dae + 0.88e-12) / 0.30e-12)**2) if use_gm2 else 0.0

        chi2_elow = 0.0
        ge_abs = np.sqrt(ge2)
        if use_electron_lower == "NA64_high" and ge_abs < 2.1e-4:
            chi2_elow = c90 * ((2.1e-4 - ge_abs) / 0.15e-4)**2
        elif use_electron_lower == "PADME_band":
            chi2_elow = ((abs(geV) - 5.1e-4) / 0.5e-4)**2
        elif use_electron_lower == "ATOMKI_tau":
            chi2_elow = ((ge_abs - 1.73e-5) / 0.21e-5)**2

        tot = (chi2_Be18 + chi2_Be17 + chi2_He + chi2_C + chi2_kaon + chi2_NA48
               + chi2_SIN + chi2_KLOE + chi2_PADME + chi2_E158 + chi2_APV
               + chi2_ana + chi2_nPb + chi2_gm2 + chi2_elow)
        return tot, (R_Be18, R_He, R_C, gpV, gnV, ap, an, geV, geA)

    def minimize_scenario(label, **kwargs):
        rng = np.random.default_rng(123)
        best_val, best_x = 1e30, None
        seeds = [
            np.array([-2.5, 5.0, 5.0, 0., 0., 0., 4.0, 0., 0., 0., 0.]),
            np.array([-2.5, 5.0, 5.0, 1.0, 1.0, -2.5, 4.0, 0., 0., 0., 0.]),
            np.array([0., 0., 0., 1.5, 1.5, -3.7, 0., 1.5, 0., 0., 0.]),
            np.array([0., 0., 0., 2.2, 2.2, -5.4, 2.5, 0., 0., 0., 0.]),
            np.array([-1., 2., 2., 1.5, 1.5, -3.7, 2.5, 0., 0., 0., 0.]),
            np.array([-4., 8., 8., 0.5, -0.5, 0.0, 5.0, 0., 0., 0., 0.]),
            np.array([0., 0., 0., 1.0, 1.0, -2.4, 0.0, 0.0, 0., 0., 0.]),
            np.array([0., 0., 0., 1.5, 1.5, -3.7, 0.17, 0.0, 0., 0., 0.]),
            np.array([0., 0., 0., 0.6, 0.6, 0.0, 2.1, 0., 0., 0., 0.]),
        ]
        for _ in range(18):
            s = np.zeros(11)
            s[:8] = rng.normal(0, 2.5, 8)
            seeds.append(s)
        for s in seeds:
            res = optimize.minimize(lambda x: eval_chi2(x, **kwargs)[0], s, method="Powell",
                                    options={"xtol": 1e-5, "ftol": 1e-5, "maxiter": 4000})
            if res.fun < best_val:
                best_val, best_x = res.fun, res.x
        res2 = optimize.minimize(lambda x: eval_chi2(x, **kwargs)[0], best_x, method="Nelder-Mead",
                                 options={"xatol": 1e-7, "fatol": 1e-7, "maxiter": 10000})
        if res2.fun < best_val:
            best_val, best_x = res2.fun, res2.x
        val, info = eval_chi2(best_x, **kwargs)
        print(f"  {label:64s}: chi2_min = {val:6.2f}  (R_C={info[2]:.2e}, |ge|=({info[7]:.2e},{info[8]:.2e}))")
        return val, info

    res = {}
    res["B1"] = minimize_scenario("B1. Pure Vector (WITH 12C, LO ChPT)", mode="pure_V", include_C12=True, use_Kpip=True)
    res["B2"] = minimize_scenario("B2. Pure Axial  (WITH 12C, LO ChPT, +K+->pi+X)", mode="pure_A", include_C12=True, use_Kpip=True)
    res["B3"] = minimize_scenario("B3. Full 8D Chiral (WITH 12C, LO, +K+->pi+X, ±50% ME)", include_C12=True, use_Kpip=True)
    res["B4"] = minimize_scenario("B4. Full 8D Chiral (WITH 12C, LO, NO K+->pi+X [UV-immune])", include_C12=True, use_Kpip=False)
    res["B4_K"] = minimize_scenario("B4b. Full 8D Chiral (WITH 12C, Kozaczuk, xi=0, NO K+->pi+X)", include_C12=True, use_Kpip=False, spin_set="Kozaczuk", xi=0.0)
    res["B5"] = minimize_scenario("B5. Full 8D Chiral (WITH 12C, ±40%NLO, NO K+->pi+X, ±100%ME, 5xC)", include_C12=True, use_Kpip=False, nlo_amp_err=0.4, he_ax_err=1.0, c12_ax_err=1.0, c12_rate_mult=5.0)
    res["B6"] = minimize_scenario("B6. Full 8D Chiral (WITH 12C, LO, NO gm2, NO K+->pi+X)", include_C12=True, use_Kpip=False, use_gm2=False)
    res["G1"] = minimize_scenario("G1. Fieg-like (gsA=0, free gsV, NO 12C, LO, +K+->pi+X, NA64)", include_C12=False, use_Kpip=True, fix_gsA_zero=True, use_electron_lower="NA64_high")
    res["G2"] = minimize_scenario("G2. Fieg-like (gsA=0, free gsV, NO 12C, LO, NO K+->pi+X, any ge)", include_C12=False, use_Kpip=False, fix_gsA_zero=True)
    res["G3"] = minimize_scenario("G3. Fieg-like (gsA=0, free gsV, NO 12C, ±40%NLO, NO K+->pi+X)", include_C12=False, use_Kpip=False, fix_gsA_zero=True, nlo_amp_err=0.4)
    res["G4"] = minimize_scenario("G4. Fieg-like (gsA=0, free gsV, NO 12C, LO, PADME excess)", include_C12=False, use_Kpip=True, fix_gsA_zero=True, use_electron_lower="PADME_band")
    res["B7"] = minimize_scenario("B7. Full 8D Fine-Tuned gsA (NO 12C, LO, +K+->pi+X, NA64 high)", include_C12=False, use_Kpip=True, use_electron_lower="NA64_high")
    res["B8"] = minimize_scenario("B8. Full 8D Fine-Tuned gsA (NO 12C, LO, +K+->pi+X, PADME excess)", include_C12=False, use_Kpip=True, use_electron_lower="PADME_band")
    res["B10"] = minimize_scenario("B10. Full 8D Fine-Tuned gsA (NO 12C, LO, NO K+->pi+X, any ge)", include_C12=False, use_Kpip=False)
    res["B12"] = minimize_scenario("B12. Full 8D Fine-Tuned gsA (NO 12C, LO, Dec 2026 tau=4.9ps)", include_C12=False, use_Kpip=True, use_electron_lower="ATOMKI_tau")

    assert res["B1"][0] > 135.0
    assert res["B2"][0] > 145.0
    assert res["B3"][0] > 75.0
    assert res["B4"][0] > 75.0
    assert res["B5"][0] > 50.0
    assert res["B6"][0] > 22.0
    assert res["G1"][0] > 30.0
    assert res["G2"][0] > 28.0
    assert res["G3"][0] > 17.5
    assert res["B7"][0] < 9.0 and res["B7"][1][2] < 2e-7
    assert res["B8"][0] > 18.0


# ==============================================================================
# SECTION 5: DEC 2026 LIFETIME vs FASER / NA64 / PADME / ORSAY CHECK
# ==============================================================================
def verify_lifetime_window():
    print("\n" + "=" * 78)
    print("SECTION 5: DEC 2026 ATOMKI LIFETIME vs FASER / NA64 / PADME / ORSAY")
    print("=" * 78)
    beta = np.sqrt(1.0 - 4.0 * M_E**2 / MX_FIT**2)
    cV = (MX_FIT / (12.0 * np.pi)) * (1.0 + 2.0 * M_E**2 / MX_FIT**2) * beta
    cA = (MX_FIT / (12.0 * np.pi)) * beta**3
    geV_4p9 = np.sqrt((HBAR_GEV_S / 4.9e-12) / cV)
    geA_4p9 = np.sqrt((HBAR_GEV_S / 4.9e-12) / cA)
    eps_4p9 = geV_4p9 / E_EM
    tau_NA64 = (HBAR_GEV_S / (cV * (2.1e-4)**2)) * 1e12
    tau_PADME = (HBAR_GEV_S / (cV * (5.1e-4)**2)) * 1e12
    tau_FASER_hi = (HBAR_GEV_S / (cV * (3.0e-4 * E_EM)**2)) * 1e12
    print(f"  At m_X = 16.88 MeV, tau = 4.9 ps => |g_e^V| = {geV_4p9:.3e} (eps_e = {eps_4p9:.3e}), |g_e^A| = {geA_4p9:.3e}")
    print(f"  Lifetime at NA64 high edge (2.1e-4) = {tau_NA64:.4f} ps ({4.9/tau_NA64:.0f}x shorter than 4.9 ps)")
    print(f"  Lifetime at PADME excess   (5.1e-4) = {tau_PADME:.4f} ps ({4.9/tau_PADME:.0f}x shorter than 4.9 ps)")
    print(f"  Lifetime at FASER high edge (eps=3e-4) = {tau_FASER_hi:.4f} ps; 4.9 ps lies inside FASER [2e-8, 3e-4] and below Orsay 6.5e-5!")
    assert 2e-8 < eps_4p9 < 3e-4 and eps_4p9 < 6.5e-5


# ==============================================================================
# SECTION 6: COMPLETE CLOSURE OF BARDUCCI ET AL. (2501.05507) CP-EVEN SCALAR 0+
# ==============================================================================
def verify_scalar_0p_closure():
    print("\n" + "=" * 78)
    print("SECTION 6: COMPLETE CLOSURE OF BARDUCCI ET AL. (2501.05507) SCALAR 0+ LOOPHOLE")
    print("=" * 78)
    m_u, m_d, m_s = 2.16, 4.70, 93.5  # MeV, PDG 2024 MS-bar at 2 GeV
    m_pi0, m_pic = M_PI0 * 1e3, M_PIC * 1e3
    m_Kp, m_K0 = M_KC * 1e3, M_K0 * 1e3
    m_eta, m_etap = M_ETA * 1e3, M_ETAP * 1e3
    m_N = M_NUC * 1e3
    m_S = MX_FIT * 1e3
    Gam_eta_PDG = 1.31  # keV (PDG 2024: 1.31 +/- 0.05 keV)
    Gam_etap_PDG = 188.0  # keV (PDG 2024: 188 +/- 8 keV)

    # 6a. Exact RG-invariant Feynman-Hellmann matching
    dM_QCD = 2.52   # MeV (Borsanyi et al. 1406.4088 Table 1: 2.52(17)(24) MeV)
    dM_QED = -1.00  # MeV (Borsanyi et al. 1406.4088 Table 1: -1.00(07)(14) MeV)
    B0 = m_pi0**2 / (m_u + m_d)
    B_diff = dM_QCD / (m_d - m_u)
    rg_ratio = (m_pi0**2 / dM_QCD) * ((m_d - m_u) / (m_d + m_u))
    assert abs(B0 / B_diff - rg_ratio) < 1e-10
    print(f"  RG-invariant B_0/(B_u - B_d) = {rg_ratio:.2f} MeV (B_0={B0:.1f} MeV, B_u-B_d={B_diff:.4f})")

    # 6b. Exact 3x3 (pi^0, eta_8, eta_0) ChPT diagonalization with strong isospin breaking (1812.05103 Eq. L5)
    v1 = np.array([0.5, 1.0 / (2.0 * np.sqrt(3.0)), 1.0 / np.sqrt(6.0)])
    v2 = np.array([-0.5, 1.0 / (2.0 * np.sqrt(3.0)), 1.0 / np.sqrt(6.0)])
    v3 = np.array([0.0, -1.0 / np.sqrt(3.0), 1.0 / np.sqrt(6.0)])
    assert np.allclose(2.0 * (np.outer(v1, v1) + np.outer(v2, v2) + np.outer(v3, v3)), np.eye(3))

    Bm_u = m_pi0**2 * m_u / (m_u + m_d)
    Bm_d = m_pi0**2 * m_d / (m_u + m_d)
    Bm_s = 0.5 * (m_Kp**2 + m_K0**2 - m_pi0**2)
    m0_sq = m_eta**2 + m_etap**2 - (m_Kp**2 + m_K0**2)
    M2 = 4.0 * (Bm_u * np.outer(v1, v1) + Bm_d * np.outer(v2, v2) + Bm_s * np.outer(v3, v3)) + np.diag([0., 0., m0_sq])
    evals, U_mix = np.linalg.eigh(M2)
    for j in range(3):
        if U_mix[j, j] < 0:
            U_mix[:, j] *= -1.0
    theta_deg = np.degrees(np.arctan2(-U_mix[2, 1], U_mix[1, 1]))
    eps_pi_eta = U_mix[0, 1]
    # Verify orthogonality => derivative kinetic term and M^2 term have ZERO off-diagonal S pi^0 eta coupling!
    assert abs((U_mix.T @ U_mix)[0, 1]) < 1e-15
    assert abs((U_mix.T @ M2 @ U_mix)[0, 1]) < 1e-9

    u1, u2, u3 = U_mix.T @ v1, U_mix.T @ v2, U_mix.T @ v3
    c_zu, c_zd, c_zs = 4.0 * B0 * u1[0] * u1[1], 4.0 * B0 * u2[0] * u2[1], 4.0 * B0 * u3[0] * u3[1]
    c_Gt = -(2.0 / 9.0) * m0_sq * U_mix[2, 0] * U_mix[2, 1] * 1e-3  # MeV / GeV^-1
    c_zu_ep, c_zd_ep, c_zs_ep = 4.0 * B0 * u1[1] * u1[2], 4.0 * B0 * u2[1] * u2[2], 4.0 * B0 * u3[1] * u3[2]
    c_Gt_ep = -(2.0 / 9.0) * m0_sq * U_mix[2, 1] * U_mix[2, 2] * 1e-3

    lam_eta = np.sqrt((1.0 - (m_pi0 / m_eta)**2 - (m_S / m_eta)**2)**2 - 4.0 * (m_pi0 / m_eta)**2 * (m_S / m_eta)**2)
    pref_eta = lam_eta / (16.0 * np.pi * m_eta)  # MeV^-1
    lam_ep = np.sqrt((1.0 - (m_eta / m_etap)**2 - (m_S / m_etap)**2)**2 - 4.0 * (m_eta / m_etap)**2 * (m_S / m_etap)**2)
    pref_ep = lam_ep / (16.0 * np.pi * m_etap)

    wC, kC = 17.23, np.sqrt(17.23**2 - m_S**2)
    zp_m_zn_cen = np.sqrt(3.6e-6 * 8.0 * np.pi * ALPHA / (kC / wC)**3)
    zp_m_zn_2sig = np.sqrt(3.0e-6 * 8.0 * np.pi * ALPHA / (kC / wC)**3)
    a_pure = 0.5 * (c_zu - c_zd) * (zp_m_zn_cen / B_diff)
    Gam_pure_keV = pref_eta * a_pure**2 * 1e3
    print(f"  3x3 mixing: theta = {theta_deg:.2f} deg, eps_{{pi eta}} = {eps_pi_eta:+.5f}")
    print(f"  a_{{S pi0 eta}} = {c_zu:+.2f} z_u {c_zd:+.2f} z_d {c_zs:+.2f} z_s {c_Gt:+.2f} (G_tilde/GeV^-1) [MeV]")
    print(f"  Pure (z_u - z_d) matching 12C(17.23) at m_S = 16.88 MeV: |z_p - z_n| = {zp_m_zn_cen:.4e}")
    print(f"    => Gamma(eta -> pi^0 S) = {Gam_pure_keV:.2f} keV = {Gam_pure_keV/Gam_eta_PDG:.2f}x PDG total width ({Gam_eta_PDG} keV)!")
    assert Gam_pure_keV > 9.5 * Gam_eta_PDG

    # 6c. Full 4D minimization over (z_u, z_d, z_s, G_tilde) with ALL interference terms
    B_sum = 2.0 * 45.0 / (m_u + m_d)
    B_s = 40.0 / m_s
    f_TG = 1.0 - (45.0 + 40.0) / m_N
    m_mu_MeV = M_MU * 1e3
    pref_SIN = m_pic**2 / (64.0 * np.pi**2 * m_mu_MeV**2 * (1.0 - m_mu_MeV**2 / m_pic**2)**2)
    rhs_SIN = 6.0e-10 / pref_SIN
    z_sum_max_SIN = (1.44e-5 + np.sqrt((1.44e-5)**2 - 4.0 * 0.024 * (6.76e-9 - rhs_SIN))) / (2.0 * 0.024)
    r_K = (m_pic / m_Kp)**2
    p_KpiS = np.sqrt((m_Kp**2 - (m_pic + m_S)**2) * (m_Kp**2 - (m_pic - m_S)**2)) / (2.0 * m_Kp)
    M_KpiS_u = 4.0 * abs(KAPPA8) * B0 / (1.0 - r_K)
    BR_KpiS_u = (p_KpiS / (8.0 * np.pi * m_Kp**2)) * (M_KpiS_u**2) / (GAM_KP * 1e3)

    def s_obs(x4):
        zu, zd, zs, Gt = x4
        Gt_MeV = Gt * 1e-3
        zp_m_zn = B_diff * (zu - zd) + (2.0 / 9.0) * Gt_MeV * dM_QED
        zp_p_zn = B_sum * (zu + zd) + 2.0 * B_s * zs - (4.0 / 9.0) * m_N * f_TG * Gt_MeV
        zp, zn = 0.5 * (zp_p_zn + zp_m_zn), 0.5 * (zp_p_zn - zp_m_zn)
        a_eta = c_zu * zu + c_zd * zd + c_zs * zs + c_Gt * Gt
        a_ep = c_zu_ep * zu + c_zd_ep * zd + c_zs_ep * zs + c_Gt_ep * Gt
        return (zp_m_zn, zp_p_zn, pref_eta * a_eta**2 * 1e3, pref_ep * a_ep**2 * 1e3,
                BR_KpiS_u * (-(1.0 - r_K) * zu - zd + r_K * zs)**2,
                abs(zn * ((126.0 / 208.0) * zn + (82.0 / 208.0) * zp)))

    for name, use_K, use_ep, min_exp in [
        ("4D Min WITH K+->pi+S + eta'->eta S", True, True, 9.5),
        ("4D Min WITHOUT K+->pi+S (eta'->eta S only)", False, True, 8.8),
    ]:
        cons = [
            {"type": "ineq", "fun": lambda x: s_obs(x)[0] - zp_m_zn_2sig},
            {"type": "ineq", "fun": lambda x: 3.0e-3 - abs(s_obs(x)[1])},
            {"type": "ineq", "fun": lambda x: z_sum_max_SIN - abs(x[0] + x[1])},
            {"type": "ineq", "fun": lambda x: 3.6e-5 - s_obs(x)[5]},
        ]
        if use_K:
            cons.append({"type": "ineq", "fun": lambda x: 1.0e-5 - s_obs(x)[4]})
        if use_ep:
            cons.append({"type": "ineq", "fun": lambda x: Gam_etap_PDG - s_obs(x)[3]})
        best = 1e30
        rng = np.random.default_rng(7)
        for _ in range(25):
            x0 = np.array([4.5e-3, -4.5e-3, 0.0, 0.0]) + rng.normal(0, [1e-3, 1e-3, 0.05, 0.5])
            res = optimize.minimize(lambda x: s_obs(x)[2], x0, method="SLSQP",
                                    bounds=[(-1, 1), (-1, 1), (-10, 10), (-100, 100)],
                                    constraints=cons, options={"ftol": 1e-12, "maxiter": 400})
            o = s_obs(res.x)
            ok = (o[0] >= zp_m_zn_2sig - 1e-5 and abs(o[1]) <= 3.01e-3
                  and abs(res.x[0] + res.x[1]) <= z_sum_max_SIN * 1.001
                  and o[5] <= 3.61e-5 and (not use_K or o[4] <= 1.01e-5)
                  and (not use_ep or o[3] <= Gam_etap_PDG + 0.5))
            if ok and o[2] < best:
                best = o[2]
        print(f"  {name:46s}: min Gamma(eta->pi0 S) = {best:.3f} keV ({best/Gam_eta_PDG:.2f}x total width)")
        assert best > min_exp

    # 6d. Simultaneous extreme 2sig/3sig hadronic + experimental edge check
    ratio_ext = (m_pi0**2 / 3.10) * ((1.0 - 0.52) / (1.0 + 0.52))
    kC_ext = np.sqrt(17.23**2 - 16.85**2)
    z_ext = np.sqrt(2.7e-6 * 8.0 * np.pi * ALPHA / (kC_ext / 17.23)**3)
    th_ext = np.radians(-10.0)
    a_ext = ratio_ext * (np.cos(th_ext) / np.sqrt(3.0) - np.sqrt(2.0 / 3.0) * np.sin(th_ext)) * z_ext
    lam_ext = np.sqrt((1.0 - (m_pi0 / m_eta)**2 - (16.85 / m_eta)**2)**2 - 4.0 * (m_pi0 / m_eta)**2 * (16.85 / m_eta)**2)
    Gam_ext_keV = (a_ext**2 / (16.0 * np.pi * m_eta)) * lam_ext * 1e3
    print(f"  Extreme simultaneous 2sig/3sig hadronic+exp edge: Gamma(eta->pi0 S) = {Gam_ext_keV:.2f} keV ({Gam_ext_keV/Gam_eta_PDG:.2f}x total width)")
    assert Gam_ext_keV > 2.4 * Gam_eta_PDG


if __name__ == "__main__":
    verify_chpt_vertices_and_gbet()
    Q1_17, Q2_17, Q3_17, Q4_17 = verify_dalitz_and_rank()
    Q1, Q2, Q3, Q4 = verify_qcqp_and_batra(Q1_17, Q2_17, Q3_17, Q4_17)
    run_8d_global_fits(Q1, Q2, Q3, Q4)
    verify_lifetime_window()
    verify_scalar_0p_closure()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS AND ASSERTIONS PASSED in {time.time() - T0:.1f} s (exit 0).")
    print("=" * 78)
