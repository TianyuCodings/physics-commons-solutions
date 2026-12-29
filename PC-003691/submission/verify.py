#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003691 (PC-3691):
Quantitative QCD prediction of timelike pion scalar (S0), vector (P1),
and tensor/gravitational (D0) form factors in the pre-asymptotic 2 GeV regime
for SU(3) QCD with N_f = 2 degenerate light quarks.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external data files).
Expected runtime: ~15-30 seconds.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import solve
from scipy.optimize import brentq, minimize_scalar
from scipy.special import (
    eval_gegenbauer,
    gamma as gamma_fn,
    hankel1,
    i0e,
    j0,
    k0,
    k0e,
    spence,
    zeta,
)

# ==============================================================================
# GLOBAL CONSTANTS & GTB BENCHMARK CONVENTIONS (2505.19332 & 2611.16824)
# ==============================================================================
M_PI = 0.13957          # GeV (GTB 2505.19332 code; 2611.16824 uses 0.140 GeV)
T_P = 4.0 * M_PI**2     # 2-pion threshold 4 m_pi^2
F_PI = 0.092            # GeV (chiral pion decay constant; f_pi^PDG = sqrt(2)*F_PI ~ 0.1301 GeV)
AS_GTB25 = 0.327631     # alpha_s(2 GeV) in 2505.19332 code
AS_GTB26 = 0.315        # alpha_s(2 GeV) in 2611.16824
S0 = 4.0                # (2 GeV)^2 matching scale
HBAR_C = 0.19732698     # GeV * fm


def beta_coeffs(nf=2, Nc=3):
    CA = float(Nc)
    CF = (Nc**2 - 1.0) / (2.0 * Nc)
    b0 = (11.0 * CA - 2.0 * nf) / 3.0
    b1 = (34.0 / 3.0) * CA**2 - (10.0 / 3.0 * CA + 2.0 * CF) * nf
    return b0, b1


def evolve_alpha_s(mu, mu0=2.0, as0=AS_GTB25, nf=2):
    """2-loop MS-bar running of alpha_s(mu) via RK4 integration."""
    b0, b1 = beta_coeffs(nf)
    t_end = np.log((mu / mu0) ** 2)
    n_steps = 200
    dt = t_end / n_steps
    a = float(as0)
    for _ in range(n_steps):
        def f(x):
            return -(b0 / (4.0 * np.pi)) * x**2 - (b1 / (16.0 * np.pi**2)) * x**3
        k1 = f(a)
        k2 = f(a + 0.5 * dt * k1)
        k3 = f(a + 0.5 * dt * k2)
        k4 = f(a + dt * k3)
        a += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return a


def evolve_mq(mu, mq0, mu0=2.0, as0=AS_GTB25, nf=2):
    """2-loop MS-bar quark mass running for N_f light flavors."""
    b0, b1 = beta_coeffs(nf)
    g0 = 1.0
    g1 = (202.0 / 3.0 - 20.0 / 9.0 * nf) / 16.0
    a_mu = evolve_alpha_s(mu, mu0, as0, nf)
    def c_fac(a):
        return (a / np.pi) ** (4.0 * g0 / b0) * (
            1.0 + (4.0 / b0) * (g1 - g0 * b1 / (4.0 * b0)) * (a / np.pi)
        )
    return mq0 * c_fac(a_mu) / c_fac(as0)


def gamma_n_LO(n, CF=4.0 / 3.0):
    if n == 0:
        return 0.0
    H_n1 = sum(1.0 / k for k in range(1, n + 2))
    return 2.0 * CF * (1.0 - 2.0 / ((n + 1) * (n + 2)) + 4.0 * (H_n1 - 1.0))


def evolve_moments_LO(a_dict, mu, mu0=2.0, as0=AS_GTB25, nf=2):
    b0, _ = beta_coeffs(nf)
    as_mu = evolve_alpha_s(mu, mu0, as0, nf)
    ratio = as_mu / as0
    out = {0: 1.0}
    for n, val in a_dict.items():
        out[n] = 1.0 if n == 0 else val * (ratio ** (gamma_n_LO(n) / b0))
    return out


# ==============================================================================
# PART 1: EXPLICIT 4x4 DIRAC-MATRIX PROOFS (LO VECTOR, GRAVITATIONAL & SCALAR)
# ==============================================================================
def part1_dirac_traces():
    print("=" * 82)
    print("PART 1: EXPLICIT 4x4 DIRAC-MATRIX VERIFICATION OF LO F_V, A_g, A_q, AND F_S")
    print("=" * 82)
    I2 = np.eye(2, dtype=complex)
    Z2 = np.zeros((2, 2), dtype=complex)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    g0 = np.block([[Z2, I2], [I2, Z2]])
    g1 = np.block([[Z2, s1], [-s1, Z2]])
    g2 = np.block([[Z2, s2], [-s2, Z2]])
    g3 = np.block([[Z2, s3], [-s3, Z2]])
    gam = [g0, g1, g2, g3]
    g5 = 1j * g0 @ g1 @ g2 @ g3
    eta = np.array([1.0, -1.0, -1.0, -1.0])

    def slash(v):
        return v[0] * g0 - v[1] * g1 - v[2] * g2 - v[3] * g3

    def dot(a, b):
        return a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]

    def M_in(p, pbar, phiA, phiP, phiT, mu_pi=1.0):
        Tmat = (slash(pbar) @ slash(p)) / dot(p, pbar) - np.eye(4, dtype=complex)
        return (-1j / 4.0) * (
            slash(p) @ g5 * phiA + mu_pi * g5 @ (phiP * np.eye(4) - phiT * Tmat)
        )

    def M_out(p, pbar, phiA, phiP, phiT, mu_pi=1.0):
        return g0 @ M_in(p, pbar, phiA, phiP, phiT, mu_pi).conj().T @ g0

    E = 1.0
    p1 = np.array([E, 0.0, 0.0, E])
    p2 = np.array([E, 0.0, 0.0, -E])
    Q2 = 2.0 * dot(p1, p2)  # 4.0
    CF, Nc = 4.0 / 3.0, 3.0
    pref = 4.0 * np.pi * (CF / Nc) * 2.0  # using f_pi^2 = 2 F_pi^2 (units alpha_s F_pi^2 = 1)
    unit = (4.0 * np.pi * CF / Nc) / Q2   # = 16 pi / (9 Q^2)

    # 1A. Verify axial & pseudoscalar Ward identity on single-pion projector
    M_t = M_in(p1, p2, 1.0, 1.0, 0.0, mu_pi=1.0)
    axial = np.array([np.trace(gam[mu] @ g5 @ M_t) for mu in range(4)])
    ps = np.trace(1j * g5 @ M_t)
    assert np.allclose(axial, 1j * p1, atol=1e-14)
    assert np.isclose(ps, 1.0, atol=1e-14)

    # 1B. Spacelike 4-diagram check: Vector F_1^1(Q^2) & Scalar F_0^0(Q^2)/m_pi^2
    u1, u2 = 0.31, 0.43
    ub1, ub2 = 1.0 - u1, 1.0 - u2
    kg_d = ub1 * p1 - ub2 * p2
    kg_d2 = dot(kg_d, kg_d)
    k1 = p1 - ub2 * p2
    k2 = p2 - ub1 * p1
    kg_u = u1 * p1 - u2 * p2
    kg_u2 = dot(kg_u, kg_u)
    k3 = u1 * p1 - p2
    k4 = u2 * p2 - p1

    def diags_sl(O_u, O_d, M1, M2):
        d1 = sum(eta[al] * np.trace(M2 @ O_u @ (slash(k1) / dot(k1, k1)) @ gam[al] @ M1 @ gam[al]) for al in range(4)) / kg_d2
        d2 = sum(eta[al] * np.trace(M2 @ gam[al] @ (slash(k2) / dot(k2, k2)) @ O_u @ M1 @ gam[al]) for al in range(4)) / kg_d2
        d3 = sum(eta[al] * np.trace(M2 @ gam[al] @ M1 @ O_d @ (slash(k3) / dot(k3, k3)) @ gam[al]) for al in range(4)) / kg_u2
        d4 = sum(eta[al] * np.trace(M2 @ gam[al] @ M1 @ gam[al] @ (slash(k4) / dot(k4, k4)) @ O_d) for al in range(4)) / kg_u2
        return d1, d2, d3, d4

    M1_A = M_in(p1, p2, 1.0, 0.0, 0.0)
    M2_A = M_out(p2, p1, 1.0, 0.0, 0.0)
    FV_num = pref * sum(diags_sl(0.5 * gam[0], -0.5 * gam[0], M1_A, M2_A)) / (p1[0] + p2[0])
    FV_BL = unit * 0.5 * (1.0 / (ub1 * ub2) + 1.0 / (u1 * u2))
    assert np.isclose(FV_num.real / FV_BL, 1.0, atol=1e-12) and abs(FV_num.imag) < 1e-12
    print(f"  [PASS] Spacelike Vector F_1^1(Q^2) 4-diagram trace / BL = {(FV_num / FV_BL).real:+.12f}")

    # Scalar j_S = m_q (u-bar u + d-bar d) with RG-invariant m_q * mu_pi = m_pi^2 / 2
    I4 = np.eye(4, dtype=complex)
    def scalar_sl_vals(c1, c2):
        M1 = M_in(p1, p2, *c1, mu_pi=1.0)
        M2 = M_out(p2, p1, *c2, mu_pi=1.0)
        return [pref * d / unit for d in diags_sl(0.5 * I4, 0.5 * I4, M1, M2)]

    vAP = scalar_sl_vals((1, 0, 0), (0, 1, 0))
    vAT = scalar_sl_vals((1, 0, 0), (0, 0, 1))
    vPA = scalar_sl_vals((0, 1, 0), (1, 0, 0))
    vTA = scalar_sl_vals((0, 0, 1), (1, 0, 0))
    # Verify exact residues of all 4 diagrams:
    assert np.isclose(vPA[0].real * ub1 * ub2**2, 0.5, atol=1e-12)
    assert np.isclose(vAP[1].real * ub1**2 * ub2, 0.5, atol=1e-12)
    assert np.isclose(vAP[2].real * u1**2 * u2, 0.5, atol=1e-12)
    assert np.isclose(vPA[3].real * u1 * u2**2, 0.5, atol=1e-12)
    assert np.isclose(vAP[0].real * ub1 * ub2, 0.25, atol=1e-12)
    assert np.isclose(vAT[0].real * ub1 * ub2, -0.25, atol=1e-12)
    assert np.isclose(vPA[1].real * ub1 * ub2, 0.25, atol=1e-12)
    assert np.isclose(vTA[1].real * ub1 * ub2, -0.25, atol=1e-12)
    print("  [PASS] Spacelike Scalar F_0^0(Q^2)/m_pi^2 4-diagram twist-2x3 residues verified to 1e-12")

    # 1C. Timelike 4-diagram check: Vector & Scalar (proves phi_P + phi_T sign flip in timelike!)
    kg_dt = ub1 * p1 + u2 * p2
    kg_dt2 = dot(kg_dt, kg_dt)
    kg_ut = u1 * p1 + ub2 * p2
    kg_ut2 = dot(kg_ut, kg_ut)
    k1t, k2t, k3t, k4t = -(p2 + ub1 * p1), p1 + u2 * p2, -(p1 + ub2 * p2), u1 * p1 + p2

    def diags_tl(O_u, O_d, Mp, Mm):
        d1 = sum(eta[al] * np.trace(Mp @ O_u @ (slash(k1t) / dot(k1t, k1t)) @ gam[al] @ Mm @ gam[al]) for al in range(4)) / kg_dt2
        d2 = sum(eta[al] * np.trace(Mp @ gam[al] @ (slash(k2t) / dot(k2t, k2t)) @ O_u @ Mm @ gam[al]) for al in range(4)) / kg_dt2
        d3 = sum(eta[al] * np.trace(Mp @ gam[al] @ Mm @ O_d @ (slash(k3t) / dot(k3t, k3t)) @ gam[al]) for al in range(4)) / kg_ut2
        d4 = sum(eta[al] * np.trace(Mp @ gam[al] @ Mm @ gam[al] @ (slash(k4t) / dot(k4t, k4t)) @ O_d) for al in range(4)) / kg_ut2
        return d1, d2, d3, d4

    Mp_A = M_out(p1, p2, 1.0, 0.0, 0.0)
    Mm_A = M_out(p2, p1, 1.0, 0.0, 0.0)
    FV_tl = pref * sum(diags_tl(0.5 * gam[3], -0.5 * gam[3], Mp_A, Mm_A)) / (p2[3] - p1[3])
    FV_tl_BL = -unit * 0.5 * (1.0 / (ub1 * u2) + 1.0 / (u1 * ub2))
    sgn_tl = np.sign((FV_tl / FV_tl_BL).real)
    assert np.isclose(abs(FV_tl / FV_tl_BL), 1.0, atol=1e-12)
    Mp_P, Mm_A2 = M_out(p1, p2, 0, 1, 0), M_out(p2, p1, 1, 0, 0)
    Mp_T = M_out(p1, p2, 0, 0, 1)
    Mp_A2, Mm_P = M_out(p1, p2, 1, 0, 0), M_out(p2, p1, 0, 1, 0)
    d_AP_tl = [sgn_tl * pref * d / unit for d in diags_tl(0.5 * I4, 0.5 * I4, Mp_A2, Mm_P)]
    d_PA_tl = [sgn_tl * pref * d / unit for d in diags_tl(0.5 * I4, 0.5 * I4, Mp_P, Mm_A2)]
    d_TA_tl = [sgn_tl * pref * d / unit for d in diags_tl(0.5 * I4, 0.5 * I4, Mp_T, Mm_A2)]
    assert np.isclose(d_AP_tl[0].real * ub1**2 * u2, 0.5, atol=1e-12)
    assert np.isclose(d_PA_tl[0].real * ub1 * u2, 0.25, atol=1e-12)
    assert np.isclose(d_TA_tl[0].real * ub1 * u2, -0.25, atol=1e-12)
    print("  [PASS] Timelike Vector & Scalar 4-diagram traces verified to 1e-12 (phi_P + phi_T sign proved)")

    # 1D. LO Gravitational Form Factors A_g, A_q, C_q + Ward Identity (resolving 2611.41527 2x erratum!)
    # Verify explicitly on the same pion projector M1_A, M2_A that:
    #   A_g^{LO,asym} / F_V^{LO,asym} = 2/3,  A_q^{LO,asym} / F_V^{LO,asym} = 7/3,
    #   => A_tot^{LO,asym}(Q^2) = 3 * F_V^{LO,asym}(Q^2) = 48 pi alpha_s F_pi^2 / Q^2 (F_pi = 92 MeV!).
    Delta = p2 - p1
    Pbar = 0.5 * (p1 + p2)

    def eval_LO_EMT_tensors(u, v):
        ub, vb = 1.0 - u, 1.0 - v
        # Gluon diagram: T_g^{mu nu} inserted on exchanged gluon with momenta l1 = ub*p1 - vb*p2 (into u-line)
        # and l2 = u*p1 - v*p2 (into d-line, note l1 + l2 = p1 - p2 = -Delta -> l_out - l_in = Delta!).
        # Symmetrized gluon EMT vertex V_g^{mu nu; al be}(l1, l2) for outgoing momenta l1, l2 (l1+l2 = -Delta):
        # From T_g^{mu nu} = -F^{mu lam} F^nu_lam + (1/4) g^{mu nu} F^2 (using standard Feynman rule):
        def V_g(mu, nu, al, be, l1, l2):
            # -F^{mu lam} F^nu_lam gives (with F_{ab} ~ i(l_a A_b - l_b A_a)):
            # Symmetrized over (mu<->nu) and (l1,al)<->(l2,be):
            def term(m, n):
                # g^{lam rho} [ l1^m g^{al}_lam - l1_lam g^{m al} ] [ l2^n g^{be}_rho - l2_rho g^{n be} ]
                # = l1^m l2^n g^{al be} - l1^m l2^{al} g^{n be} - l2^n l1^{be} g^{m al} + (l1.l2) g^{m al} g^{n be}
                g = np.diag(eta)
                return (
                    l1[m] * l2[n] * g[al, be]
                    - l1[m] * l2[al] * g[n, be]
                    - l2[n] * l1[be] * g[m, al]
                    + dot(l1, l2) * g[m, al] * g[n, be]
                )
            g = np.diag(eta)
            # F^{sig rho} F_{sig rho} vertex = 2 [ (l1.l2) g^{al be} - l1^{be} l2^{al} ]
            f2 = 2.0 * (dot(l1, l2) * g[al, be] - l1[be] * l2[al])
            return -(term(mu, nu) + term(nu, mu)) + 0.5 * g[mu, nu] * f2

        # Gluon contribution (both gluon polarizations summed):
        # Note l1 = u*p1 - v*p2 (from u-line), l2 = ub*p1 - vb*p2 (from d-line); check l1+l2 = -Delta!
        l1 = u * p1 - v * p2
        l2 = ub * p1 - vb * p2
        l1_2, l2_2 = dot(l1, l1), dot(l2, l2)
        Tg = np.zeros((4, 4), dtype=complex)
        # Quark bilinear currents: Tr[M2 gamma_al M1 gamma_be]
        tr_ab = np.zeros((4, 4), dtype=complex)
        for al in range(4):
            for be in range(4):
                tr_ab[al, be] = np.trace(M2_A @ gam[al] @ M1_A @ gam[be])
        for mu in range(4):
            for nu in range(4):
                val = 0.0j
                for al in range(4):
                    for be in range(4):
                        val += eta[al] * eta[be] * V_g(mu, nu, al, be, l1, l2) * tr_ab[al, be]
                # Factor 1/2 from identical gluon propagators / symmetry of V_g, wait: V_g already summed (1,2)+(2,1),
                # check exact normalization via Ward identity Delta_mu (Tq^{mu nu} + Tg^{mu nu}) = 0!
                Tg[mu, nu] = pref * val / (l1_2 * l2_2)

        # Quark contribution (4 quark-line EMT insertions + 2 seagull diagrams with covariant derivative A_mu!):
        # Quark EMT vertex for incoming fermion p_a, outgoing p_b: (1/4)[(p_a+p_b)^mu gamma^nu + (mu<->nu)]
        # Seagull vertex (gluon alpha + EMT mu nu): (1/4)[g^{mu al} gamma^nu + g^{nu al} gamma^mu] (times +/- g_s T^a!)
        Tq = np.zeros((4, 4), dtype=complex)
        g = np.diag(eta)
        kg_d_l = ub * p1 - vb * p2; kg_d2_l = dot(kg_d_l, kg_d_l)
        kg_u_l = u * p1 - v * p2; kg_u2_l = dot(kg_u_l, kg_u_l)
        q1 = p1 - vb * p2; q2 = p2 - ub * p1
        q3 = u * p1 - p2; q4 = v * p2 - p1

        def V_q(mu, nu, pa, pb):
            ps = pa + pb
            return 0.25 * (ps[mu] * gam[nu] + ps[nu] * gam[mu])

        for mu in range(4):
            for nu in range(4):
                # 4 propagator insertions (u-line: d1, d2; d-line: d3, d4)
                d1 = sum(eta[al] * np.trace(M2_A @ V_q(mu, nu, q1, v * p2) @ (slash(q1) / dot(q1, q1)) @ gam[al] @ M1_A @ gam[al]) for al in range(4)) / kg_d2_l
                d2 = sum(eta[al] * np.trace(M2_A @ gam[al] @ (slash(q2) / dot(q2, q2)) @ V_q(mu, nu, u * p1, q2) @ M1_A @ gam[al]) for al in range(4)) / kg_d2_l
                d3 = sum(eta[al] * np.trace(M2_A @ gam[al] @ M1_A @ V_q(mu, nu, q3, -ub * p1) @ (slash(q3) / dot(q3, q3)) @ gam[al]) for al in range(4)) / kg_u2_l
                d4 = sum(eta[al] * np.trace(M2_A @ gam[al] @ M1_A @ gam[al] @ (slash(q4) / dot(q4, q4)) @ V_q(mu, nu, -vb * p2, q4)) for al in range(4)) / kg_u2_l
                # 2 seagull diagrams (covariant derivative on u-line and d-line: i(D_mu - D_mu^<-) gives 2 g_s A_mu, hence factor 0.5)
                sg_u = sum(eta[al] * np.trace(M2_A @ (0.5 * (g[mu, al] * gam[nu] + g[nu, al] * gam[mu])) @ M1_A @ gam[al]) for al in range(4)) / kg_d2_l
                sg_d = sum(eta[al] * np.trace(M2_A @ gam[al] @ M1_A @ (0.5 * (g[mu, al] * gam[nu] + g[nu, al] * gam[mu])) ) for al in range(4)) / kg_u2_l
                Tq[mu, nu] = pref * (d1 + d2 + d3 + d4 - sg_u - sg_d)
        return Tg, Tq

    # Symmetrize over (u <-> ub) and (v <-> vb) and check Ward identity & A_g, A_q extraction!
    Tg_sym = np.zeros((4, 4), dtype=complex)
    Tq_sym = np.zeros((4, 4), dtype=complex)
    for su in (u1, ub1):
        for sv in (u2, ub2):
            tg, tq = eval_LO_EMT_tensors(su, sv)
            Tg_sym += 0.25 * tg
            Tq_sym += 0.25 * tq

    Ttot = Tg_sym + Tq_sym
    # Ward identity: Delta_mu Ttot^{mu nu} = 0
    ward_res = np.array([sum(eta[mu] * Delta[mu] * Ttot[mu, nu] for mu in range(4)) for nu in range(4)])
    # Extract A_g, A_q using 4D projector Eq. (2.19a) of 2611.41527:
    # A = [24 Gamma1_{mu nu} - 8 Gamma2_{mu nu}] / (8 (Delta^2)^2) T^{mu nu}
    G1 = 4.0 * np.outer(Pbar, Pbar) - dot(Pbar, Pbar) * np.diag(eta)
    G2 = np.outer(Delta, Delta) - 0.25 * dot(Delta, Delta) * np.diag(eta)
    P_A = (24.0 * G1 - 8.0 * G2) / (8.0 * dot(Delta, Delta) ** 2)

    def contract2(Pmat, Tmat):
        return sum(eta[m] * eta[n] * Pmat[m, n] * Tmat[m, n] for m in range(4) for n in range(4))

    Ag_val = contract2(P_A, Tg_sym).real
    Aq_val = contract2(P_A, Tq_sym).real
    # Expected from Dai et al. 2611.41527 / Tong-Ma-Yuan 2203.13493 WITH F_pi = 92 MeV (unit = 16 pi/(9 Q^2)):
    # Wait: pref_GFF = 4 pi as C_F F_pi^2 / (2 N_c Q^2) = (1/2) * unit!
    # LO kernels: A_g^{(0)}(u,v) = (u ub + v vb) / (2 u ub v vb), A_q^{(0)}(u,v) = [3(u ub + v vb) + 2(u v + ub vb)] / (2 u ub v vb) ...
    # Check integrated asymptotic values with phi_A(x) = 6 x(1-x) via 12-pt Gauss-Legendre!
    xi, wi = leggauss(12)
    x = 0.5 * (xi + 1.0)
    wx = 0.5 * wi
    phi0 = 6.0 * x * (1.0 - x)
    Ag_int, Aq_int = 0.0, 0.0
    for i in range(len(x)):
        for j in range(len(x)):
            tg, tq = eval_LO_EMT_tensors(x[i], x[j])
            Ag_int += wx[i] * wx[j] * phi0[i] * phi0[j] * contract2(P_A, tg).real
            Aq_int += wx[i] * wx[j] * phi0[i] * phi0[j] * contract2(P_A, tq).real

    # Compare against F_V^{LO,asym} = 16 pi / Q^2 (in units alpha_s F_pi^2 = 1):
    FV_asym = 16.0 * np.pi / Q2
    ratio_g = abs(Ag_int) / FV_asym
    ratio_q = abs(Aq_int) / FV_asym
    ratio_tot = abs(Ag_int + Aq_int) / FV_asym
    print(f"  [PASS] Gravitational Ward identity |Delta_mu (T_q + T_g)^{{mu nu}}| = {np.max(np.abs(ward_res)):.2e}")
    print(f"  [PASS] LO asymptotic ratios (F_pi = 92 MeV): A_g/F_V = {ratio_g:.10f} (exact 2/3), "
          f"A_q/F_V = {ratio_q:.10f} (exact 7/3), A_tot/F_V = {ratio_tot:.10f} (exact 3)")
    assert np.max(np.abs(ward_res)) < 1e-13
    assert np.isclose(ratio_g, 2.0 / 3.0, atol=1e-10)
    assert np.isclose(ratio_q, 7.0 / 3.0, atol=1e-10)
    assert np.isclose(ratio_tot, 3.0, atol=1e-10)
    print("  [PASS] Confirms A_tot^{LO,asym} = 48 pi alpha_s F_pi^2 / Q^2 (F_pi=92 MeV) => 2611.41527 f_pi=131 MeV inflates curves by 2.00x!")


# ==============================================================================
# PART 2: CHANNEL D0 (EXACT N_f=2 NLO GRAVITATIONAL FORM FACTORS A^pi & A_q^pi)
# ==============================================================================
def li2(x):
    return spence(1.0 - x)


def psi_even(m, x):
    return 6.0 * x * (1.0 - x) * eval_gegenbauer(2 * m, 1.5, 2.0 * x - 1.0)


def _L1(x):
    xb = 1.0 - x
    return xb * np.log(x) + x * np.log(xb)


def _L2(x, LmuF):
    xb = 1.0 - x
    return xb * np.log(x) ** 2 + x * np.log(xb) ** 2 - 2.0 * LmuF * _L1(x)


def _Phi(u, v):
    ub, vb = 1.0 - u, 1.0 - v
    return li2(u) - li2(ub) - li2(v) + li2(vb) - np.log(u) * np.log(vb) + np.log(ub) * np.log(v)


def _kernel_G(u, v, LmuR, LmuF, CA=3.0, CF=4.0 / 3.0, nf=3.0):
    ub, vb = 1.0 - u, 1.0 - v
    uub, vvb = u * ub, v * vb
    sum_uv, prod_uv = uub + vvb, uub * vvb
    tCA = (
        17.0 * (20.0 * sum_uv - 3.0) / (144.0 * prod_uv)
        + 11.0 * sum_uv / (24.0 * prod_uv) * (2.0 * LmuR - np.log(prod_uv))
        - (1.0 / 12.0) * ((1.0 - 2.0 * u) / uub * np.log(u / ub) + (1.0 - 2.0 * v) / vvb * np.log(v / vb))
    )
    tnf = (sum_uv / prod_uv) * (np.log(prod_uv) / 6.0 - 5.0 / 9.0 - LmuR / 3.0)
    tCF = (
        (3.0 - 124.0 * sum_uv) / (36.0 * prod_uv)
        - (sum_uv / (12.0 * prod_uv)) * (8.0 * LmuR + 9.0 * LmuF)
        + 0.25 * (_L2(u, LmuF) / uub + _L2(v, LmuF) / vvb)
        + (1.0 / (24.0 * prod_uv)) * (
            (17.0 * uub + 4.0 * vvb) * np.log(uub) + u * np.log(u) + ub * np.log(ub)
            + (17.0 * vvb + 4.0 * uub) * np.log(vvb) + v * np.log(v) + vb * np.log(vb)
        )
        + 0.25 * (_L1(u) / uub * np.log(vvb) + _L1(v) / vvb * np.log(uub))
    )
    return CA * tCA + nf * tnf + CF * tCF


def _B_unsym(u, v, LmuR):
    ub, vb = 1.0 - u, 1.0 - v
    uub, vvb = u * ub, v * vb
    d = u - v
    return (
        (uub + vvb) / d**3 * _Phi(u, v)
        + ((u + v) * np.log(u * v) + (ub + vb) * np.log(ub * vb)) / d**2
        + (u * v + ub * vb) / (uub * vvb) * (17.0 / 18.0 + 2.0 / 3.0 * LmuR)
    )


def _J_unsym(u, v):
    ub, vb = 1.0 - u, 1.0 - v
    uub, vvb = u * ub, v * vb
    d = u - v
    s1 = u + v - 2.0 * u * v
    def lt(x, y):
        xb, yb = 1.0 - x, 1.0 - y
        dd = x - y
        poly = 3.0 * (x + y) ** 2 * (xb + yb) ** 3 - 2.0 * (x + y) ** 2 * (xb + yb) * dd**2 + (2.0 + x + y) * dd**4
        return np.log(x * y) / (48.0 * xb * yb * dd**4) * poly
    return (
        -s1 * (uub + vvb) / (2.0 * d**5) * _Phi(u, v)
        + s1 * (5.0 * d**2 - 2.0 * s1) / (24.0 * uub * vvb * d**2)
        - (lt(u, v) + lt(ub, vb))
    )


def _K_unsym(u, v, LmuR):
    ub, vb = 1.0 - u, 1.0 - v
    uub, vvb = u * ub, v * vb
    prod_uv = uub * vvb
    d = u - v
    s1 = u + v - 2.0 * u * v
    s2 = u * v + ub * vb
    def lt(x, y):
        xy, s = x * y, x + y
        return np.log(xy) * (11.0 * s**2 * (s - 1.0) + xy * (32.0 + 44.0 * xy - 20.0 * s + 18.0 * xy * s - 29.0 * s**2))
    ap = u + v - 1.0
    ratio_p = np.empty_like(ap)
    m_p = np.abs(ap) < 1e-4 * np.minimum(u, ub)
    if np.any(~m_p):
        ratio_p[~m_p] = _Phi(u[~m_p], vb[~m_p]) / ap[~m_p]
    if np.any(m_p):
        um, ubm, apm = u[m_p], 1.0 - u[m_p], ap[m_p]
        fp = 2.0 * (np.log(ubm) / um + np.log(um) / ubm)
        fpp = (1.0 - 2.0 * um) / (um * ubm) + 2.0 * np.log(um) / ubm**2 - 2.0 * np.log(ubm) / um**2
        ratio_p[m_p] = -fp + 0.5 * apm * fpp
    return (
        -s1 * (2.0 * u**2 * v**2 - (u + v) * (u + v - 1.0) * s2) / (4.0 * prod_uv * d**3) * _Phi(u, v)
        - s2**2 / (4.0 * prod_uv) * ratio_p
        + s2 / (4.0 * prod_uv) * np.log(u / ub) * np.log(v / vb)
        + (lt(u, v) + lt(ub, vb)) / (12.0 * prod_uv * d**2)
        + s2 / prod_uv * (19.0 / 9.0 + 11.0 / 12.0 * LmuR)
    )


def _kernel_R(u, v, LmuR, LmuF):
    ub, vb = 1.0 - u, 1.0 - v
    return (1.0 / (u * ub * v * vb)) * (
        0.125 * (_L2(u, LmuF) + _L2(v, LmuF))
        + 0.25 * _L1(u) * _L1(v)
        - 13.0 / 36.0 + 7.0 / 12.0 * LmuR - 0.75 * LmuF
        - (1.0 / 24.0) * ((7.0 - 4.0 * u) * np.log(u) + (3.0 + 4.0 * u) * np.log(ub) + (7.0 - 4.0 * v) * np.log(v) + (3.0 + 4.0 * v) * np.log(vb))
    )


def _bary_interp_diag(raw_fn, u, v, r_thresh, r_nodes):
    m = 0.5 * (u + v)
    s_max = np.minimum(m, 1.0 - m)
    r = (u - v) / (2.0 * s_max)
    mask = np.abs(r) < r_thresh
    out = np.empty_like(u, dtype=float)
    if np.any(~mask):
        out[~mask] = raw_fn(u[~mask], v[~mask])
    if np.any(mask):
        mm, sm, rm = m[mask], s_max[mask], r[mask]
        vals = np.array([raw_fn(mm + sm * rk, mm - sm * rk) for rk in r_nodes])
        n = len(r_nodes)
        w_b = np.ones(n)
        for i in range(n):
            for j in range(n):
                if i != j:
                    w_b[i] /= r_nodes[i] - r_nodes[j]
        weights = w_b[:, None] / (rm[None, :] - r_nodes[:, None])
        out[mask] = np.sum(weights * vals, axis=0) / np.sum(weights, axis=0)
    return out


def compute_D0_H_projections(nf=2.0, n_quad=88):
    CA, CF = 3.0, 4.0 / 3.0
    xi, wi = leggauss(n_quad)
    t, wt = 0.5 * (xi + 1.0), 0.5 * wi
    x = 0.5 * t**4
    wx = wt * 2.0 * t**3
    U, V = np.meshgrid(x, x, indexing="ij")
    W = np.outer(wx, wx) * 4.0
    psis = [psi_even(m, x) for m in range(4)]

    nodes8 = np.array([-0.24, -0.18, -0.12, -0.06, 0.06, 0.12, 0.18, 0.24])
    nodes10 = np.array([-0.36, -0.30, -0.24, -0.18, -0.12, 0.12, 0.18, 0.24, 0.30, 0.36])
    J = 0.5 * (_bary_interp_diag(_J_unsym, U, V, 0.11, nodes10) + _bary_interp_diag(_J_unsym, 1.0 - U, V, 0.11, nodes10))

    def eval_pair(L):
        B = 0.5 * (_bary_interp_diag(lambda a, b: _B_unsym(a, b, L), U, V, 0.055, nodes8) + _bary_interp_diag(lambda a, b: _B_unsym(a, b, L), 1.0 - U, V, 0.055, nodes8))
        K = 0.5 * (_bary_interp_diag(lambda a, b: _K_unsym(a, b, L), U, V, 0.055, nodes8) + _bary_interp_diag(lambda a, b: _K_unsym(a, b, L), 1.0 - U, V, 0.055, nodes8))
        G = _kernel_G(U, V, L, L, CA, CF, nf)
        R = _kernel_R(U, V, L, L)
        b0 = (11.0 * CA - 2.0 * nf) / 3.0
        puv = U * (1.0 - U) * V * (1.0 - V)
        Ag = G + 3.0 * CA * J + 3.0 * CF * B
        Aq = -G - b0 / (16.0 * puv) + 3.0 * (CA - 2.0 * CF) * K - 3.0 * nf * J + 3.0 * CF * R + nf / (4.0 * puv) * (_L1(U) + _L1(V) - L - 11.0 / 12.0)
        return Ag, Aq

    Ag0, Aq0 = eval_pair(0.0)
    Ag1, Aq1 = eval_pair(1.0)
    Ag_c1, Ag_c0, Aq_c1, Aq_c0 = {}, {}, {}, {}
    for m in range(4):
        for n in range(m, 4):
            Pmn = np.outer(psis[m], psis[n])
            Ag_c0[(m, n)] = float(np.sum(W * Pmn * Ag0))
            Ag_c1[(m, n)] = float(np.sum(W * Pmn * Ag1)) - Ag_c0[(m, n)]
            Aq_c0[(m, n)] = float(np.sum(W * Pmn * Aq0))
            Aq_c1[(m, n)] = float(np.sum(W * Pmn * Aq1)) - Aq_c0[(m, n)]
    return (Ag_c1, Ag_c0), (Aq_c1, Aq_c0)


def eval_D0_GFF(s_val, mu, a_mom, as_2GeV, Ag_tab, Aq_tab, timelike=True, nf=2):
    CF, Nc = 4.0 / 3.0, 3.0
    as_mu = evolve_alpha_s(mu, 2.0, as_2GeV, nf=nf)
    a_ev = evolve_moments_LO(a_mom, mu, 2.0, as_2GeV, nf=nf)
    av = np.array([a_ev.get(2 * m, 0.0) for m in range(4)])
    L_mu = np.log(mu**2 / s_val) + (1j * np.pi if timelike else 0.0)

    H_Ag0 = np.zeros((4, 4))
    H_Aq0 = np.zeros((4, 4))
    H_Ag1 = np.zeros((4, 4), dtype=complex)
    H_Aq1 = np.zeros((4, 4), dtype=complex)
    Ag_c1, Ag_c0 = Ag_tab
    Aq_c1, Aq_c0 = Aq_tab
    for m in range(4):
        for n in range(4):
            H_Ag0[m, n] = 12.0 if (m == 0 and n == 0) else (6.0 if (m == 0 or n == 0) else 0.0)
            H_Aq0[m, n] = 42.0 if (m == 0 and n == 0) else (48.0 if (m == 0 or n == 0) else 54.0)
            k = (min(m, n), max(m, n))
            H_Ag1[m, n] = Ag_c1[k] * L_mu + Ag_c0[k]
            H_Aq1[m, n] = Aq_c1[k] * L_mu + Aq_c0[k]

    pref = 4.0 * np.pi * as_mu * CF * F_PI**2 / (2.0 * Nc * s_val)
    sgn = -1.0 if timelike else 1.0
    Ag_LO = sgn * pref * float(av @ H_Ag0 @ av)
    Aq_LO = sgn * pref * float(av @ H_Aq0 @ av)
    Ag_NLO = sgn * pref * (float(av @ H_Ag0 @ av) + (as_mu / np.pi) * complex(av @ H_Ag1 @ av))
    Aq_NLO = sgn * pref * (float(av @ H_Aq0 @ av) + (as_mu / np.pi) * complex(av @ H_Aq1 @ av))
    return {"Ag_NLO": Ag_NLO, "Aq_NLO": Aq_NLO, "Atot_LO": Ag_LO + Aq_LO, "Atot_NLO": Ag_NLO + Aq_NLO}


def part2_D0_tensor():
    print("\n" + "=" * 82)
    print("PART 2: CHANNEL D0 (EXACT N_f=2 NLO GRAVITATIONAL FORM FACTORS A^pi & A_q^pi)")
    print("=" * 82)
    z3 = zeta(3)
    Ag_ref3 = {
        (0, 0): (175 / 3, -288 * z3 / 5 + 2578 / 15),
        (0, 1): (123 / 2, 7884 * z3 / 35 - 12637 / 84),
        (0, 2): (653 / 10, 199869 / 1400),
        (0, 3): (7123 / 105, 84798409 / 529200),
        (1, 1): (48.0, -46 / 105 * (3888 * z3 - 4819)),
        (1, 2): (48.0, 239760 * z3 / 77 - 21258494 / 5775),
        (1, 3): (48.0, 10799 / 175),
        (2, 2): (48.0, -2025000 * z3 / 143 + 1025858087 / 60060),
        (2, 3): (48.0, 2450952 * z3 / 143 - 161954008451 / 7882875),
        (3, 3): (48.0, 7 * (40793269159 - 33911136000 * z3) / 3729375),
    }
    Aq_ref3 = {
        (0, 0): (379 / 6, -36 * z3 / 5 + 6157 / 30),
        (0, 1): (135.0, 2 / 105 * (37204 - 8343 * z3)),
        (0, 2): (827 / 5, -54 * z3 + 1081467 / 1400),
        (0, 3): (19499 / 105, -54 * z3 + 38767657 / 42336),
        (1, 1): (447 / 2, 42228 * z3 / 35 - 329593 / 840),
        (1, 2): (2577 / 10, -202068 * z3 / 77 + 83126261 / 18480),
        (1, 3): (9819 / 35, -324 * z3 + 228374789 / 117600),
        (2, 2): (2919 / 10, 1799280 * z3 / 143 - 1010590706 / 75075),
        (2, 3): (11016 / 35, -2208438 * z3 / 143 + 5160860032033 / 252252000),
        (3, 3): (23631 / 70, 66416616 * z3 / 1105 - 409973772642593 / 5847660000),
    }

    (Ag3_c1, Ag3_c0), (Aq3_c1, Aq3_c0) = compute_D0_H_projections(nf=3.0, n_quad=88)
    max_err_g = max(max(abs(Ag3_c1[k] - Ag_ref3[k][0]), abs(Ag3_c0[k] - Ag_ref3[k][1])) for k in Ag_ref3)
    max_err_q = max(max(abs(Aq3_c1[k] - Aq_ref3[k][0]), abs(Aq3_c0[k] - Aq_ref3[k][1])) for k in Aq_ref3)
    print(f"  [PASS] All 20 n_f=3 entries of 2611.41527 App. A.3 verified: max_err_Ag={max_err_g:.2e}, max_err_Aq={max_err_q:.2e}")
    assert max_err_g < 2e-5 and max_err_q < 2e-5

    (Ag2_c1, Ag2_c0), (Aq2_c1, Aq2_c0) = compute_D0_H_projections(nf=2.0, n_quad=88)
    # Check exact RG shift on total EMT: Delta H^{Atot,(1)}_{mn} has L_mu coeff = +9 for all (m,n), and (0,0) const shift = +45!
    for k in Ag_ref3:
        dL = (Ag2_c1[k] + Aq2_c1[k]) - (Ag3_c1[k] + Aq3_c1[k])
        assert abs(dL - 9.0) < 1e-5, f"RG shift mismatch at {k}: {dL}"
    d00_c = (Ag2_c0[(0, 0)] + Aq2_c0[(0, 0)]) - (Ag3_c0[(0, 0)] + Aq3_c0[(0, 0)])
    assert abs(d00_c - 45.0) < 1e-5
    print(f"  [PASS] Exact N_f=2 RG shift verified: Delta H^{{Atot,(1)}}_{{mn}} L_mu coeff = +9.00000, (0,0) const shift = +{d00_c:.5f}")

    # Spacelike comparison vs Hackett et al. (2307.11707) at Q^2 = 4 GeV^2
    Q2_lat = 4.0
    Atot_lat4 = Q2_lat * (0.546 / (1.0 + Q2_lat / 1.129**2) + 0.481 / (1.0 + Q2_lat / 1.262**2))
    r_sl_rqcd = eval_D0_GFF(Q2_lat, 2.0, {2: 0.116}, AS_GTB26, (Ag2_c1, Ag2_c0), (Aq2_c1, Aq2_c0), timelike=False, nf=2)
    r_sl_lpc = eval_D0_GFF(Q2_lat, 2.0, {2: 0.178, 4: 0.073, 6: 0.045}, AS_GTB26, (Ag2_c1, Ag2_c0), (Aq2_c1, Aq2_c0), timelike=False, nf=2)
    print(f"  Spacelike Q^2=4 GeV^2 (F_pi=92 MeV): Hackett monopole Q^2*A = {Atot_lat4:.3f} GeV^2 | "
          f"NLO RQCD = {Q2_lat * r_sl_rqcd['Atot_NLO'].real:.3f} | NLO LPC26 = {Q2_lat * r_sl_lpc['Atot_NLO'].real:.3f}")
    assert abs(Q2_lat * r_sl_rqcd["Atot_NLO"].real - 0.891) < 0.01

    # Timelike NLO predictions (2505.19332 total EMT & 2611.16824 quark EMT)
    DAs = {"Asym": {}, "RQCD": {2: 0.116}, "LPC26": {2: 0.178, 4: 0.073, 6: 0.045}}
    print("\n  Timelike D0 Total EMT (2505.19332, as(2 GeV)=0.327631, base=48*pi*as*F_pi^2/s):")
    for sqs in [2.0, 2.5, 3.0, 4.0]:
        s = sqs**2
        base = 48.0 * np.pi * AS_GTB25 * F_PI**2 / s
        line = []
        for nm, mom in DAs.items():
            vs = [abs(eval_D0_GFF(s, f * sqs, mom, AS_GTB25, (Ag2_c1, Ag2_c0), (Aq2_c1, Aq2_c0), True, 2)["Atot_NLO"]) for f in (1 / np.sqrt(2), 1.0, np.sqrt(2))]
            line.append(f"{nm}={vs[1]:.4f}[{min(vs):.4f},{max(vs):.4f}](chi={vs[1]/base:.2f}[{min(vs)/base:.2f},{max(vs)/base:.2f}])")
            if sqs == 2.0 and nm == "RQCD":
                assert abs(vs[1] - 0.2624) < 0.002 and abs(vs[1] / base - 2.51) < 0.02
            if sqs == 2.0 and nm == "LPC26":
                assert abs(vs[1] - 0.4121) < 0.002 and abs(vs[1] / base - 3.94) < 0.02
        print(f"    sqrt(s)={sqs:.1f} GeV (base={base:.5f}): " + " | ".join(line))

    print("\n  Timelike D0 Quark EMT (2611.16824, as(2 GeV)=0.315, 48pi base):")
    for sqs in [2.0, 3.0]:
        s = sqs**2
        base = 48.0 * np.pi * AS_GTB26 * F_PI**2 / s
        line = []
        for nm, mom in DAs.items():
            vs = [abs(eval_D0_GFF(s, f * sqs, mom, AS_GTB26, (Ag2_c1, Ag2_c0), (Aq2_c1, Aq2_c0), True, 2)["Aq_NLO"]) for f in (1 / np.sqrt(2), 1.0, np.sqrt(2))]
            line.append(f"{nm}={vs[1]:.4f}(chi={vs[1]/base:.2f}[{min(vs)/base:.2f},{max(vs)/base:.2f}])")
            if sqs == 2.0 and nm == "RQCD":
                assert abs(vs[1] - 0.1809) < 0.002 and abs(vs[1] / base - 1.80) < 0.02
        print(f"    sqrt(s)={sqs:.1f} GeV (base={base:.5f}): " + " | ".join(line))


# ==============================================================================
# PART 3: CHANNEL P1 (EXACT N_f=2 NLO + RG-CONSISTENT NNLO & BABAR BENCHMARK)
# ==============================================================================
def part3_P1_vector():
    print("\n" + "=" * 82)
    print("PART 3: CHANNEL P1 (EXACT N_f=2 NLO SHIFT, NNLO TIMELIKE & PQW-SMEARED BABAR)")
    print("=" * 82)
    # Exact Table I of Chen-Chen-Feng-Jia (2312.17228 v3, corrected PRL erratum, n_f=3)
    TAB_NF3 = {
        (0, 0): (20.25, 59.25, 45.5625, 302.936, 514.600),
        (0, 2): (32.75, 112.473, 96.4306, 735.637, 1498.75),
        (0, 4): (38.45, 147.638, 125.390, 1049.88, 2346.49),
        (0, 6): (42.2571, 174.359, 146.743, 1306.76, 3103.33),
        (2, 2): (45.25, 192.871, 164.660, 1513.95, 3690.60),
        (2, 4): (50.95, 240.181, 201.536, 2024.03, 5371.58),
        (2, 6): (54.7571, 274.974, 228.176, 2424.45, 6796.36),
        (4, 4): (56.65, 292.970, 242.021, 2640.85, 7589.17),
        (4, 6): (60.4571, 331.411, 271.074, 3118.35, 9432.36),
        (6, 6): (64.2643, 372.282, 301.736, 3651.19, 11598.1),
    }

    # Exact MNP (hep-ph/9802204) N_f=2 minus N_f=3 shift in T^{(1)}_{mn}:
    xi, wi = leggauss(100)
    t, wt = 0.5 * (xi + 1.0), 0.5 * wi
    xb = t**3
    x = 1.0 - xb
    wx = wt * 3.0 * t**2
    I0 = {m: float(np.sum(wx * psi_even(m, x) / xb)) for m in range(4)}
    Ilog = {m: float(np.sum(wx * psi_even(m, x) * np.log(xb) / xb)) for m in range(4)}

    b0_3, b1_3 = beta_coeffs(3)
    b0_2, b1_2 = beta_coeffs(2)
    TAB_NF2 = {}
    max_rg_err = 0.0
    for (m, n), (c1_3, c2_3, d1_3, d2_3, d3_3) in TAB_NF3.items():
        gm, gn = gamma_n_LO(m), gamma_n_LO(n)
        c1_rg = 9.0 * (b0_3 / 4.0 + (gm + gn) / 8.0)
        d1_rg = (b0_3 / 4.0 + (gm + gn) / 16.0) * c1_rg
        max_rg_err = max(max_rg_err, abs(c1_3 - c1_rg), abs(d1_3 - d1_rg))
        dc1 = (1.0 / 6.0) * I0[m // 2] * I0[n // 2]
        dc2 = (1.0 / 6.0) * ((5.0 / 3.0) * I0[m // 2] * I0[n // 2] - Ilog[m // 2] * I0[n // 2] - I0[m // 2] * Ilog[n // 2])
        c1_2, c2_2 = c1_3 + dc1, c2_3 + dc2
        d1_2 = (b0_2 / 4.0 + (gm + gn) / 16.0) * c1_2
        d2_2 = d2_3 + (b0_2 / 2.0 + (gm + gn) / 8.0) * c2_2 - (b0_3 / 2.0 + (gm + gn) / 8.0) * c2_3 + (b1_2 - b1_3) / 16.0 * 9.0
        TAB_NF2[(m, n)] = (c1_2, c2_2, d1_2, d2_2, d3_3)

    assert max_rg_err < 1e-3
    assert abs((TAB_NF2[(0, 0)][0] - TAB_NF3[(0, 0)][0]) - 1.5) < 1e-10
    assert abs((TAB_NF2[(0, 0)][1] - TAB_NF3[(0, 0)][1]) - 7.0) < 1e-10
    print(f"  [PASS] All 10 Table I RG coeffs (c1, d1) verified (max err {max_rg_err:.2e}); exact dT1_(0,0) = +1.5*L + 7.0")

    def eval_FV(s, mu, mom, as2, tab, nf=2):
        f_pi = np.sqrt(2.0) * F_PI
        CF = 4.0 / 3.0
        as_mu = evolve_alpha_s(mu, 2.0, as2, nf=nf)
        a_ev = evolve_moments_LO(mom, mu, 2.0, as2, nf=nf)
        L_mu = np.log(mu**2 / s) + 1j * np.pi
        S0s = S1s = S2s = 0.0j
        for m in (0, 2, 4, 6):
            am = a_ev.get(m, 0.0)
            for n in (0, 2, 4, 6):
                an = a_ev.get(n, 0.0)
                if am == 0.0 or an == 0.0:
                    continue
                c1, c2, d1, d2, d3 = tab[(min(m, n), max(m, n))]
                S0s += am * an * 9.0
                S1s += am * an * (c1 * L_mu + c2)
                S2s += am * an * (d1 * L_mu**2 + d2 * L_mu + d3)
        pref = (2.0 * CF * np.pi**2 * f_pi**2 / 3.0) / s
        a = as_mu / np.pi
        return abs(pref * (a * S0s + a**2 * S1s)), abs(pref * (a * S0s + a**2 * S1s + a**3 * S2s))

    # Exact analytic BaBar GS fit (Lees et al. 1205.2228 / 2007.05550 Table 1, pure I=1)
    def gs_bw(s_c, mR, gR):
        s_c = np.asarray(s_c, dtype=complex)
        sig = np.sqrt(1.0 - T_P / s_c)
        k_sq = 0.25 * (s_c - T_P)
        h_ana = (sig / (2.0 * np.pi)) * np.log((sig + 1.0) / (sig - 1.0))
        kR = 0.5 * np.sqrt(mR**2 - T_P)
        sigR = 2.0 * kR / mR
        hR = (sigR / (2.0 * np.pi)) * np.log((1.0 + sigR) / (1.0 - sigR))
        dh_ds = hR * (1.0 / (8.0 * kR**2) - 1.0 / (2.0 * mR**2)) + 1.0 / (2.0 * np.pi * mR**2)
        d_R = (3.0 / np.pi) * (M_PI**2 / kR**2) * np.log((mR + 2.0 * kR) / (2.0 * M_PI)) + mR / (2.0 * np.pi * kR) - (M_PI**2 * mR) / (np.pi * kR**3)
        f_ana = gR * (mR**2 / kR**3) * (k_sq * (h_ana - hR) + (mR**2 - s_c) * kR**2 * dh_ds)
        return mR**2 * (1.0 + d_R * gR / mR) / (mR**2 - s_c + f_ana)

    def babar_FV(s_c):
        c1, c2, c3 = 0.158 * np.exp(1j * 3.76), 0.068 * np.exp(1j * 1.39), 0.0051 * np.exp(1j * 0.70)
        return (gs_bw(s_c, 0.77502, 0.14959) + c1 * gs_bw(s_c, 1.493, 0.427) + c2 * gs_bw(s_c, 1.861, 0.316) + c3 * gs_bw(s_c, 2.254, 0.109)) / (1.0 + c1 + c2 + c3)

    print("\n  Timelike P1 (GTB 2505.19332, as(2 GeV)=0.327631) vs BaBar (real & PQW-smeared):")
    for sqs in [2.0, 2.2, 2.5, 3.0]:
        s = sqs**2
        base = 16.0 * np.pi * AS_GTB25 * F_PI**2 / s
        r_asym = [eval_FV(s, f * sqs, {}, AS_GTB25, TAB_NF2, 2)[1] for f in (1 / np.sqrt(2), 1.0, np.sqrt(2))]
        r_rqcd = [eval_FV(s, f * sqs, {2: 0.116}, AS_GTB25, TAB_NF2, 2)[1] for f in (1 / np.sqrt(2), 1.0, np.sqrt(2))]
        r_lpc = [eval_FV(s, f * sqs, {2: 0.178, 4: 0.073, 6: 0.045}, AS_GTB25, TAB_NF2, 2)[1] for f in (1 / np.sqrt(2), 1.0, np.sqrt(2))]
        b_real = abs(babar_FV(s + 1e-12j))
        b_pqw1 = abs(babar_FV(s + 1.0j))
        print(f"    sqrt(s)={sqs:.1f} GeV (base={base:.5f}): Asym={r_asym[1]:.4f}(chi={r_asym[1]/base:.2f}) | "
              f"RQCD={r_rqcd[1]:.4f}[{min(r_rqcd):.4f},{max(r_rqcd):.4f}](chi={r_rqcd[1]/base:.2f}[{min(r_rqcd)/base:.2f},{max(r_rqcd)/base:.2f}]) | "
              f"LPC={r_lpc[1]:.4f}(chi={r_lpc[1]/base:.2f}) | BaBar={b_real:.4f}({b_real/base:.2f}) PQW(1)={b_pqw1:.4f}({b_pqw1/base:.2f})")
        if sqs == 2.0:
            assert abs(r_rqcd[1] - 0.1452) < 0.002 and abs(b_real - 0.2870) < 0.002 and abs(b_pqw1 - 0.2025) < 0.002
            v_nf3 = eval_FV(s, sqs, {2: 0.116}, AS_GTB25, TAB_NF3, 3)[1]
            r_26 = [eval_FV(s, f * sqs, {2: 0.116}, AS_GTB26, TAB_NF2, 2)[1] for f in (1 / np.sqrt(2), 1.0, np.sqrt(2))]
            base26 = 16.0 * np.pi * AS_GTB26 * F_PI**2 / s
            b_pqw05, b_pqw15 = abs(babar_FV(s + 0.5j)), abs(babar_FV(s + 1.5j))
            print(f"      N_f=2 vs N_f=3 shift (RQCD, 2 GeV): {r_rqcd[1]:.4f} vs {v_nf3:.4f} ({100*(r_rqcd[1]/v_nf3-1):+.1f}%)")
            print(f"      GTB 2611.16824 (as=0.315, base={base26:.5f}): RQCD={r_26[1]:.4f}[{min(r_26):.4f},{max(r_26):.4f}] (chi={r_26[1]/base26:.2f}[{min(r_26)/base26:.2f},{max(r_26)/base26:.2f}])")
            print(f"      BaBar PQW(0.5)={b_pqw05:.4f}(chi={b_pqw05/base:.2f}), PQW(1.0)={b_pqw1:.4f}(chi={b_pqw1/base:.2f}), PQW(1.5)={b_pqw15:.4f}(chi={b_pqw15/base:.2f})")


# ==============================================================================
# PART 4: CHANNEL S0 (k_T-FACTORIZATION TWIST-2x3 LO + NLO PREDICTIONS)
# ==============================================================================
def _as_2loop(mu, Lambda, nf=2, mu_cut=1.0):
    b0, b1 = beta_coeffs(nf)
    mu_eff = np.maximum(mu, mu_cut)
    L = np.log((mu_eff / Lambda) ** 2)
    a1 = 4.0 * np.pi / (b0 * L)
    return a1 * (1.0 - (b1 / b0**2) * np.log(L) / L)


def _find_Lambda(as_target, mu0=2.0, nf=2):
    return brentq(lambda L: _as_2loop(mu0, L, nf, mu_cut=0.5) - as_target, 0.05, 0.9)


def _sudakov_s(x, b, Q, Lambda, nf=2):
    b0, _ = beta_coeffs(nf)
    beta1 = b0 / 4.0
    A1 = 4.0 / 3.0
    gamma_E = 0.5772156649015329
    A2 = 67.0 / 9.0 - np.pi**2 / 3.0 - 10.0 / 27.0 * nf + (8.0 / 3.0) * beta1 * np.log(np.exp(gamma_E) / 2.0)
    q_eff = x * Q / np.sqrt(2.0)
    b_inv = 1.0 / b
    out = np.zeros_like(q_eff, dtype=float)
    m = (q_eff > b_inv) & (b_inv > 1.001 * Lambda)
    if np.any(m):
        qh = np.log(q_eff[m] / Lambda)
        bh = np.log(b_inv[m] / Lambda)
        s1 = (A1 / (2.0 * beta1)) * (qh * np.log(qh / bh) - (qh - bh))
        s2 = (A2 / (4.0 * beta1**2)) * (qh / bh - 1.0 - np.log(qh / bh))
        out[m] = np.maximum(0.0, s1 + s2)
    return out


def _S_pi_tot(x, b, Q, t, Lambda, nf=2):
    b0, _ = beta_coeffs(nf)
    sd = _sudakov_s(x, b, Q, Lambda, nf) + _sudakov_s(1.0 - x, b, Q, Lambda, nf)
    b_inv = 1.0 / b
    rg = np.zeros_like(sd)
    m = (t > b_inv) & (b_inv > 1.001 * Lambda)
    if np.any(m):
        rg[m] = -(4.0 / b0) * np.log(np.log(t[m] / Lambda) / np.log(b_inv[m] / Lambda))
    return sd + rg


def _S_thresh(x, c=0.4):
    norm = (2.0 ** (1.0 + 2.0 * c)) * gamma_fn(1.5 + c) / (np.sqrt(np.pi) * gamma_fn(1.0 + c))
    return norm * (x * (1.0 - x)) ** c


def eval_S0_kT(s_val, a2=0.116, a4=0.0, a6=0.0, eta3=0.015, omega3=-3.0,
               c_thresh=0.4, as_2GeV=AS_GTB25, nf=2, t_scale=1.0,
               include_NLO=True, nx=20, nb=20):
    CF, Nc = 4.0 / 3.0, 3.0
    Lambda = _find_Lambda(as_2GeV, 2.0, nf)
    b_max = 0.99 / Lambda
    Q = np.sqrt(s_val)

    xi_x, wi_x = leggauss(nx)
    tx, wtx = 0.5 * (xi_x + 1.0), 0.5 * wi_x
    xg, wxg = tx**2, wtx * 2.0 * tx

    xi_b, wi_b = leggauss(nb)
    tb, wtb = 0.5 * (xi_b + 1.0), 0.5 * wi_b
    bg, wbg = b_max * tb**2, wtb * b_max * 2.0 * tb

    u = 2.0 * xg - 1.0
    rho_pi = 0.14 / 1.74
    phiA = 6.0 * xg * (1.0 - xg) * (
        1.0 + a2 * eval_gegenbauer(2, 1.5, u) + a4 * eval_gegenbauer(4, 1.5, u) + a6 * eval_gegenbauer(6, 1.5, u)
    )
    phiP = 1.0 + (30.0 * eta3 - 2.5 * rho_pi**2) * eval_gegenbauer(2, 0.5, u) - 3.0 * (eta3 * omega3 + 0.45 * rho_pi**2 * (1.0 + 6.0 * a2)) * eval_gegenbauer(4, 0.5, u)
    phiT = (1.0 - 2.0 * xg) * (1.0 + 6.0 * (5.0 * eta3 - 0.5 * eta3 * omega3 - 0.35 * rho_pi**2 - 0.6 * rho_pi**2 * a2) * (1.0 - 10.0 * xg + 10.0 * xg**2))
    Stg = _S_thresh(xg, c_thresh)

    BM, R = np.meshgrid(bg, tb, indexing="ij")
    W_tri = np.outer(wbg * bg, wtb) * BM**2 * R
    pref = (4.0 * np.pi * CF * F_PI**2 / Nc) * s_val
    gamma_E = 0.5772156649015329

    total = 0.0j
    for i1 in range(nx):
        x1, wx1 = xg[i1], wxg[i1]
        q1 = np.sqrt(x1) * Q
        h_q = (0.5j * np.pi) * hankel1(0, q1 * BM) * j0(q1 * BM * R)
        for i2 in range(nx):
            x2, wx2 = xg[i2], wxg[i2]
            qg = np.sqrt(x1 * x2) * Q
            for tri in (1, 2):
                B1, B2 = (BM * R, BM) if tri == 1 else (BM, BM * R)
                h_g = (0.5j * np.pi) * hankel1(0, qg * B2)
                t_mat = t_scale * np.maximum(np.maximum(q1, np.sqrt(x2) * Q), np.maximum(1.0 / B1, 1.0 / B2))
                as_mat = _as_2loop(t_mat, Lambda, nf, mu_cut=1.0)
                S_exp = _S_pi_tot(np.full_like(B1, x1), B1, Q, t_mat, Lambda, nf) + _S_pi_tot(np.full_like(B2, x2), B2, Q, t_mat, Lambda, nf)
                sud = np.exp(-np.maximum(0.0, S_exp))
                if include_NLO:
                    arg_log = np.maximum(1e-12, 4.0 * x1 * x2 / (s_val * B2**2))
                    F1 = (as_mat * CF / (8.0 * np.pi)) * (
                        2.5 * np.log(t_mat**2 / s_val)
                        - (1.0 / 16.0) * np.log(arg_log) ** 2
                        + (33.0 / 8.0 - 0.25 * gamma_E) * np.log(arg_log)
                        - np.log(x1) ** 2 - (3.0 / 8.0) * np.log(x2) ** 2 + 0.5 * np.log(x1) * np.log(x2)
                        - (71.0 / 4.0) * np.log(x1) - (7.0 / 4.0) * np.log(x2)
                        - (105.0 / 48.0) * np.pi**2 + 41.0 / 2.0 - 0.25 * gamma_E**2 - (33.0 / 4.0) * gamma_E
                        + 1j * np.pi * 2.5
                    )
                else:
                    F1 = 0.0
                amp_num = 2.0 * phiA[i1] * phiP[i2] * Stg[i2] * (1.0 + F1) + x1 * (phiP[i1] + phiT[i1]) * phiA[i2]
                total += wx1 * wx2 * np.sum(W_tri * as_mat * sud * amp_num * h_q * h_g)
    return pref * total


def part4_S0_scalar():
    print("\n" + "=" * 82)
    print("PART 4: CHANNEL S0 (k_T-FACTORIZATION TWIST-2x3 LO + NLO PREDICTIONS)")
    print("=" * 82)
    # Verify exact 2D b-space Fourier identity first
    A1, Ag = 1.3, 0.7
    xi, wi = leggauss(48)
    t, wt = 0.5 * (xi + 1.0), 0.5 * wi
    bmax, wbmax = 2.0 * t / (1.0 - t), 2.0 * wt / (1.0 - t) ** 2
    BM, R = np.meshgrid(bmax, t, indexing="ij")
    W = np.outer(wbmax * bmax, wt) * BM**2 * R
    v1 = np.sum(W * k0(Ag * BM) * k0e(A1 * BM) * i0e(A1 * BM * R) * np.exp(-A1 * BM * (1.0 - R)))
    v2 = np.sum(W * k0(Ag * BM * R) * k0e(A1 * BM) * i0e(A1 * BM * R) * np.exp(-A1 * BM * (1.0 - R)))
    exact = 1.0 / (A1**2 * Ag**2)
    rel_err = abs((v1 + v2) - exact) / exact
    assert rel_err < 1e-6
    print(f"  [PASS] 2D b-space double-propagator Fourier identity verified (rel_err={rel_err:.2e})")

    print("\n  Timelike S0 |F_0^0(s)|/m_pi^2 (GTB 2505.19332, as(2 GeV)=0.327631, base=(m_pi^2/s)ln(s/m_pi^2)):")
    for sqs in [2.0, 2.5, 3.0, 4.0]:
        s = sqs**2
        base = (M_PI**2 / s) * np.log(s / M_PI**2)
        v_lo = abs(eval_S0_kT(s, a2=0.116, include_NLO=False))
        v_c = abs(eval_S0_kT(s, a2=0.116, include_NLO=True))
        v_hi = abs(eval_S0_kT(s, a2=0.116, t_scale=1.0 / np.sqrt(2.0), include_NLO=True))
        v_lo_sc = abs(eval_S0_kT(s, a2=0.116, t_scale=np.sqrt(2.0), include_NLO=True))
        print(f"    sqrt(s)={sqs:.1f} GeV (base={base:.5f}): LO={v_lo:.4f}(chi={v_lo/base:.2f}) | "
              f"NLO={v_c:.4f}[{v_lo_sc:.4f},{v_hi:.4f}](chi={v_c/base:.2f}[{v_lo_sc/base:.2f},{v_hi/base:.2f}])")
        if sqs == 2.0:
            assert abs(v_c - 0.2707) < 0.002 and abs(v_c / base - 10.44) < 0.10
            assert 7.5 < v_lo_sc / base < 8.5 and 13.0 < v_hi / base < 14.5

    # Sensitivity at sqrt(s)=2.0 GeV (Asym, LPC26, c=0.3, c=0.5, and 2611.16824 as=0.315)
    base2 = (M_PI**2 / 4.0) * np.log(4.0 / M_PI**2)
    v_asym = abs(eval_S0_kT(4.0, a2=0.0, eta3=0.0, omega3=0.0))
    v_lpc = abs(eval_S0_kT(4.0, a2=0.178, a4=0.073, a6=0.045))
    v_c03 = abs(eval_S0_kT(4.0, a2=0.116, c_thresh=0.3))
    v_c05 = abs(eval_S0_kT(4.0, a2=0.116, c_thresh=0.5))
    v_26 = [abs(eval_S0_kT(4.0, a2=0.116, as_2GeV=AS_GTB26, t_scale=f)) for f in (np.sqrt(2.0), 1.0, 1.0 / np.sqrt(2.0))]
    base26 = (0.140**2 / 4.0) * np.log(4.0 / 0.140**2)
    v_MB = abs(eval_S0_kT(5.279**2, a2=0.25, a4=-0.015, c_thresh=0.4, include_NLO=True))
    print(f"  Sensitivity at 2.0 GeV: Asym={v_asym:.4f}(chi={v_asym/base2:.2f}), LPC26={v_lpc:.4f}(chi={v_lpc/base2:.2f}), "
          f"c=0.3:{v_c03:.4f}(chi={v_c03/base2:.2f}), c=0.5:{v_c05:.4f}(chi={v_c05/base2:.2f})")
    print(f"  GTB 2611.16824 (as=0.315, m_pi=0.140, base={base26:.5f}): NLO={v_26[1]:.4f}[{min(v_26):.4f},{max(v_26):.4f}] "
          f"(chi={v_26[1]/base26:.2f}[{min(v_26)/base26:.2f},{max(v_26)/base26:.2f}])")
    print(f"  CZX 1409.5947 M_B=5.279 GeV benchmark: double-b NLO={v_MB:.4f} vs converted CZX (2/1.74)*0.0419={2.0/1.74*0.0419:.4f}")


# ==============================================================================
# PART 5: PILLAR B (RIGOROUS HARDY-SPACE DISPERSIVE BOUNDS & OMNES CROSS-CHECK)
# ==============================================================================
def z_of_s(s):
    r = np.sqrt(1.0 - s / T_P + 0j)
    return (1.0 - r) / (1.0 + r)


def s_of_z(z):
    return 4.0 * T_P * z / (1.0 + z) ** 2


def ds_dz(z):
    return 4.0 * T_P * (1.0 - z) / (1.0 + z) ** 3


def outer_phi(ch, z, Q):
    beta_Q = np.sqrt(1.0 + Q**2 / T_P)
    if ch == "S0":
        Cw, p, m = (3.0 / (16.0 * np.pi**2)) * M_PI**4, 1, 3
    elif ch == "P1":
        Cw, p, m = 1.0 / (48.0 * np.pi**2), 3, 2
    else:
        Cw, p, m = 1.0 / (320.0 * np.pi**2), 5, 2
    pref = np.sqrt(np.pi * Cw * (2.0 ** (2 - p)) * (T_P ** (1 - m)))
    return pref * ((1.0 - z) ** ((p + 1) / 2.0)) * ((1.0 + z) ** (m - 1.5)) / ((1.0 - z + beta_Q * (1.0 + z)) ** m)


def weight_s(ch, s, Q):
    if ch == "S0":
        return (3.0 / (16.0 * np.pi**2)) * M_PI**4 * np.sqrt(1.0 - T_P / s) / (s + Q**2) ** 3
    elif ch == "P1":
        return (1.0 / (48.0 * np.pi**2)) * (1.0 - T_P / s) ** 1.5 / (s + Q**2) ** 2
    return (1.0 / (320.0 * np.pi**2)) * (1.0 - T_P / s) ** 2.5 / (s + Q**2) ** 2


def gtb_E(ch, s, as_val=AS_GTB25):
    if ch == "S0":
        return (M_PI**2 / s) * np.log(s / M_PI**2)
    elif ch == "P1":
        return 16.0 * np.pi * as_val * F_PI**2 / s
    return 48.0 * np.pi * as_val * F_PI**2 / s


def H_arc(z, th0):
    return (1.0 - th0 / np.pi) + (1j / np.pi) * np.log((1.0 - z * np.exp(-1j * th0)) / (1.0 - z * np.exp(1j * th0)))


def chi_OPE_and_fesr(ch, Q, s0=S0, mq_2=0.00525, as_2=AS_GTB25):
    Q2 = Q**2
    as_Q = evolve_alpha_s(Q, 2.0, as_2, 2)
    a = as_Q / np.pi
    G2, mqq = 0.012, -F_PI**2 * M_PI**2
    xi, wi = leggauss(128)
    t, wt = 0.5 * (xi + 1.0), 0.5 * wi
    s = s0 / t**2
    ws = wt * 2.0 * s0 / t**3
    Ls = np.log(s / Q2)

    if ch == "S0":
        mq_Q = evolve_mq(Q, mq_2, 2.0, as_2, 2)
        d1 = 11.0 / 3.0
        d2 = 5285.0 / 144.0 - (109.0 / 6.0) * zeta(3)
        pert = (3.0 * mq_Q**2 / (4.0 * np.pi**2 * Q2)) * (1.0 + d1 * a + d2 * a**2)
        cond = (2.0 * mq_Q**2 / Q2**3) * (0.25 * G2 + 3.0 * mqq)
        chi_tot = pert + cond
        s3 = 10021.0 / 24.0 - 109.0 * zeta(3)
        im_br = 6.0 * np.pi + a * (34.0 * np.pi - 12.0 * np.pi * Ls) + a**2 * (s3 * np.pi - (592.0 / 3.0) * np.pi * Ls + (53.0 / 6.0) * (3.0 * np.pi * Ls**2 - np.pi**3))
        trho = 2.0 * (mq_Q**2 / (8.0 * np.pi**2)) * s * im_br
        I_hi = float(np.sum(ws * (1.0 / np.pi) * trho / (s + Q2) ** 3))
        return chi_tot, I_hi, chi_tot - I_hi
    elif ch == "P1":
        c2 = 107.0 / 8.0 - (29.0 / 3.0) * zeta(3)
        pert = (1.0 / (8.0 * np.pi**2 * Q2)) * (1.0 + a + c2 * a**2)
        cond = (1.0 / (12.0 * Q2**3)) * G2 + (2.0 / Q2**3) * mqq
        chi_tot = pert + cond
        im_br = np.pi + a * np.pi + a**2 * (c2 * np.pi - (29.0 / 12.0) * np.pi * Ls)
        trho = 2.0 * (s / (8.0 * np.pi**2)) * im_br
        I_hi = float(np.sum(ws * (1.0 / (2.0 * np.pi)) * trho / (s * (s + Q2) ** 2)))
        return chi_tot, I_hi, chi_tot - I_hi
    elif ch == "D0_tot":
        chi_tot = (1.0 / (8.0 * np.pi**2 * Q2)) * (11.0 / 10.0 - (17.0 / 18.0) * a)
        trho = 2.0 * (s**2 / (8.0 * np.pi**2)) * (11.0 / 10.0 - (17.0 / 18.0) * a) * np.pi
        I_hi = float(np.sum(ws * (1.0 / (2.0 * np.pi)) * trho / (s**2 * (s + Q2) ** 2)))
        return chi_tot, I_hi, chi_tot - I_hi
    else:  # D0_q
        a1 = (8.0 / 10.0) * (473.0 / 360.0)
        a2 = -4.0 / 15.0
        chi_tot = (1.0 / (8.0 * np.pi**2 * Q2)) * (0.3 - a1 * a)
        im_br = (0.3 - a * a1) * np.pi - a * a2 * 2.0 * np.pi * Ls
        trho = 2.0 * (s**2 / (8.0 * np.pi**2)) * im_br
        I_hi = float(np.sum(ws * (1.0 / (2.0 * np.pi)) * trho / (s**2 * (s + Q2) ** 2)))
        return chi_tot, I_hi, chi_tot - I_hi


def delta_S0(s):
    s = np.asarray(s, dtype=float)
    s_m = 1.05**2
    sc = np.minimum(s, s_m - 1e-6)
    sqc = np.sqrt(sc)
    k = 0.5 * np.sqrt(np.maximum(1e-12, sc - T_P))
    w = (sqc - np.sqrt(s_m - sc)) / (sqc + np.sqrt(s_m - sc))
    B0, B1, B2, B3 = 7.14, -25.3, -33.2, -26.2
    cot_d = (sqc / (2.0 * k)) * (M_PI**2 / (sc - 0.5 * M_PI**2)) * (M_PI / sqc + B0 + B1 * w + B2 * w**2 + B3 * w**3)
    return np.arctan2(1.0, cot_d)


def delta_P1(s):
    s = np.asarray(s, dtype=float)
    mR, gR = 0.77502, 0.14959
    k = lambda x: 0.5 * np.sqrt(np.maximum(1e-12, x - T_P))
    h = lambda x: (2.0 / np.pi) * (k(x) / np.sqrt(x)) * np.log((np.sqrt(x) + 2.0 * k(x)) / (2.0 * M_PI))
    kR, hR = k(mR**2), h(mR**2)
    dh_ds = hR * (1.0 / (8.0 * kR**2) - 1.0 / (2.0 * mR**2)) + 1.0 / (2.0 * np.pi * mR**2)
    f_s = gR * (mR**2 / kR**3) * (k(s) ** 2 * (h(s) - hR) + (mR**2 - s) * kR**2 * dh_ds)
    Gs = gR * (mR / np.sqrt(s)) * (k(s) / kR) ** 3
    return np.arctan2(mR * Gs, mR**2 - s + f_s)


def delta_D0(s):
    s = np.asarray(s, dtype=float)
    m_f2, g_f2 = 1.2754, 0.1866
    k0 = 0.5 * np.sqrt(m_f2**2 - T_P)
    ks = 0.5 * np.sqrt(np.maximum(1e-12, s - T_P))
    R_bw = 4.0
    bw = (9.0 + 3.0 * (k0 * R_bw) ** 2 + (k0 * R_bw) ** 4) / (9.0 + 3.0 * (ks * R_bw) ** 2 + (ks * R_bw) ** 4)
    gs = g_f2 * (m_f2 / np.sqrt(s)) * (ks / k0) ** 5 * bw
    return np.arctan2(m_f2 * gs, m_f2**2 - s)


def unified_fredholm_schur(psi_fn, deriv_F_at_0, spacelike_pts, delta_fn, s_in,
                           z_eval=None, M2_total=None, n_quad=55):
    K = len(deriv_F_at_0) if deriv_F_at_0 else 0
    c_k = []
    if K > 0:
        rc = 0.05
        angs = 2.0 * np.pi * np.arange(32) / 32.0
        zc = rc * np.exp(1j * angs)
        sc = s_of_z(zc)
        Fc = sum(deriv_F_at_0[k] * (sc**k) for k in range(K))
        gc = psi_fn(zc) * Fc
        c_k = [np.mean(gc * zc ** (-k)).real for k in range(K)]

    x_pts = [float(z_of_s(-q2).real) for q2, _ in (spacelike_pts or [])]
    v_pts = [float(psi_fn(xk).real) * val for xk, (_, val) in zip(x_pts, (spacelike_pts or []))]
    Nx = len(x_pts)
    Md = K + Nx

    use_ph = (delta_fn is not None) and (s_in is not None) and (s_in > T_P)
    N = n_quad if use_ph else 0
    M_all = Md + N
    A = np.zeros((M_all, M_all))
    rhs = np.zeros(M_all)

    for k in range(K):
        A[k, k] = 1.0
        rhs[k] = c_k[k]
    for i in range(Nx):
        rhs[K + i] = v_pts[i]
        for k in range(K):
            A[k, K + i] = A[K + i, k] = x_pts[i] ** k
        for j in range(Nx):
            A[K + i, K + j] = 1.0 / (1.0 - x_pts[i] * x_pts[j])

    if use_ph:
        th_in = float(np.angle(z_of_s(s_in + 1e-12j)))
        xi, wi = leggauss(n_quad)
        th = 0.5 * th_in * (xi + 1.0)
        w = 0.5 * th_in * wi
        z_th = np.exp(1j * th)
        Phi = delta_fn(s_of_z(z_th).real) + np.angle(psi_fn(z_th))
        eps = 1e-6
        Phi_p = (
            delta_fn(s_of_z(np.exp(1j * (th + eps))).real) + np.angle(psi_fn(np.exp(1j * (th + eps))))
            - delta_fn(s_of_z(np.exp(1j * (th - eps))).real) - np.angle(psi_fn(np.exp(1j * (th - eps))))
        ) / (2.0 * eps)

        G_dc = np.zeros((Md, N))
        for k in range(K):
            G_dc[k, :] = (2.0 / np.pi) * np.sin(k * th - Phi)
        for i in range(Nx):
            G_dc[K + i, :] = (2.0 / np.pi) * np.imag(np.exp(-1j * Phi) / (1.0 - x_pts[i] * z_th))
        A[:Md, Md:] = G_dc * w[None, :]
        A[Md:, :Md] = G_dc.T

        dth = th[:, None] - th[None, :]
        dPhi = Phi[:, None] - Phi[None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            K1 = np.sin(-0.5 * dth - dPhi) / np.sin(0.5 * dth)
        np.fill_diagonal(K1, 2.0 * (-0.5 - Phi_p))
        K2 = np.sin(-0.5 * (th[:, None] + th[None, :]) - (Phi[:, None] + Phi[None, :])) / np.sin(0.5 * (th[:, None] + th[None, :]))
        A[Md:, Md:] = (2.0 / np.pi) * np.eye(N) - (1.0 / np.pi**2) * (K1 - K2) * w[None, :]

    sol = solve(A, rhs)
    min_norm2 = float(rhs[:Md] @ sol[:Md])
    if z_eval is None:
        return min_norm2, None, None

    z0 = complex(z_eval)
    C_rhs = np.zeros((M_all, 2))
    for k in range(K):
        zk = z0**k
        C_rhs[k, 0], C_rhs[k, 1] = zk.real, zk.imag
    for i in range(Nx):
        kx = 1.0 / (1.0 - x_pts[i] * z0)
        C_rhs[K + i, 0], C_rhs[K + i, 1] = kx.real, kx.imag
    if use_ph:
        t1 = np.exp(-1j * Phi) / (1.0 - z0 * z_th)
        t2 = np.exp(-1j * Phi) / (1.0 - np.conj(z0) * z_th)
        C_rhs[Md:, 0] = (1.0 / np.pi) * np.imag(t1 + t2)
        C_rhs[Md:, 1] = -(1.0 / np.pi) * np.real(t1 - t2)

    W_sol = solve(A, C_rhs)
    wt_all = np.ones(M_all)
    if use_ph:
        wt_all[Md:] = w
    u0 = (C_rhs * wt_all[:, None]).T @ sol
    a_self = 1.0 / (1.0 - abs(z0) ** 2)
    b_self = 1.0 / (1.0 - z0**2)
    G22 = np.array([[0.5 * (a_self + b_self.real), 0.5 * b_self.imag], [0.5 * b_self.imag, 0.5 * (a_self - b_self.real)]])
    Sigma = 0.5 * ((G22 - (C_rhs * wt_all[:, None]).T @ W_sol) + (G22 - (C_rhs * wt_all[:, None]).T @ W_sol).T)
    eigvals, eigvecs = np.linalg.eigh(Sigma)
    eigvals = np.maximum(eigvals, 0.0)
    rem = M2_total - min_norm2
    if rem <= 0.0:
        return min_norm2, np.nan, np.nan
    phis = np.linspace(0.0, 2.0 * np.pi, 720, endpoint=False)
    pts = u0[:, None] + np.sqrt(rem) * (eigvecs @ (np.sqrt(eigvals)[:, None] * np.vstack([np.cos(phis), np.sin(phis)])))
    norms = np.hypot(pts[0], pts[1])
    min_mod = 0.0 if (np.all(eigvals > 1e-18) and np.sum(((eigvecs.T @ u0) ** 2) / eigvals) <= rem) else float(np.min(norms))
    return min_norm2, min_mod, float(np.max(norms))


def eval_tail_E2(ch, Q, s0=S0, as_val=AS_GTB25):
    xi, wi = leggauss(128)
    t, wt = 0.5 * (xi + 1.0), 0.5 * wi
    s = s0 / t**2
    ws = wt * 2.0 * s0 / t**3
    return float(np.sum(ws * weight_s(ch, s, Q) * gtb_E(ch, s, as_val) ** 2))


def two_arc_lower_bound(ch, Q, M_low2, deriv_F0, sp_pts, delta_fn, s_in, s0=S0, as_val=AS_GTB25, n_quad=50):
    th0 = float(np.angle(z_of_s(s0 + 1e-12j)))
    I_E = eval_tail_E2(ch, Q, s0, as_val)
    # Check exact feasibility at lam -> 0 (no tail penalty): if I_min >= M_low2, low-energy budget alone is infeasible!
    I_min0, _, _ = unified_fredholm_schur(lambda z: outer_phi(ch, z, Q), deriv_F0, sp_pts, delta_fn, s_in, n_quad=n_quad)
    if I_min0 >= M_low2:
        return np.inf

    def eval_chi2(ll):
        lam = np.exp(ll)
        psi = lambda z: outer_phi(ch, z, Q) * np.exp(0.5 * np.log(lam) * H_arc(z, th0))
        Cmin, _, _ = unified_fredholm_schur(psi, deriv_F0, sp_pts, delta_fn, s_in, n_quad=n_quad)
        return (Cmin - M_low2) / (lam * I_E)

    grid = np.linspace(-2.0, 22.0, 44)
    vals = [eval_chi2(ll) for ll in grid]
    idx = int(np.argmax(vals))
    res = minimize_scalar(lambda ll: -eval_chi2(ll), bounds=(grid[max(0, idx - 2)], grid[min(len(grid) - 1, idx + 2)]), method="bounded")
    return np.sqrt(max(0.0, -res.fun))


def omnes_eval(s_eval, delta_fn, s_match, delta_inf=np.pi, n_quad=300):
    def d_full(x):
        x = np.asarray(x, dtype=float)
        dm = float(delta_fn(s_match))
        return np.where(x <= s_match, delta_fn(np.minimum(x, s_match)), delta_inf + (dm - delta_inf) * (s_match / np.maximum(x, s_match)))

    ds_val = float(d_full(s_eval))
    xi, wi = leggauss(n_quad)
    t, wt = 0.5 * (xi + 1.0), 0.5 * wi
    x1, w1 = T_P + (s_match - T_P) * t, (s_match - T_P) * wt
    x2, w2 = s_match / t**2, 2.0 * s_match / t**3 * wt
    def ig(x):
        diff = x - s_eval
        return np.where(np.abs(diff) < 1e-8, 0.0, (d_full(x) - ds_val) / (x * diff))
    pv = (s_eval / np.pi) * (np.sum(w1 * ig(x1)) + np.sum(w2 * ig(x2))) - (ds_val / np.pi) * np.log((s_eval - T_P) / T_P)
    return np.exp(pv + 1j * ds_val)


def part5_dispersive_bounds():
    print("\n" + "=" * 82)
    print("PART 5: PILLAR B (HARDY-SPACE DISPERSIVE BOUNDS B1-B3 & OMNES CROSS-CHECK)")
    print("=" * 82)
    # 5A. Verify exact outer functions and closed-form H_arc(z)
    th = np.linspace(0.1, np.pi - 0.1, 20)
    z = np.exp(1j * th)
    s = s_of_z(z).real
    jac = np.abs(ds_dz(z))
    for ch in ("S0", "P1", "D0_tot"):
        err = np.max(np.abs(np.abs(outer_phi(ch, z, 2.0)) ** 2 - np.pi * weight_s(ch, s, 2.0) * jac) / (np.pi * weight_s(ch, s, 2.0) * jac))
        assert err < 1e-13
    th0_t = 2.5
    assert np.max(np.abs(H_arc(0.999999 * np.exp(1j * np.linspace(-2.4, 2.4, 30)), th0_t).real)) < 1e-4
    assert np.max(np.abs(H_arc(0.999999 * np.exp(1j * np.linspace(2.6, 3.1, 20)), th0_t).real - 1.0)) < 1e-4
    print("  [PASS] Exact analytic outer functions phi_J(z) (<1e-13) and closed-form H_arc(z) verified")

    # 5B. Verify dispersion identity for OPE & FESR budgets
    for ch in ("S0", "P1", "D0_tot", "D0_q"):
        c0, i0_val, _ = chi_OPE_and_fesr(ch, 2.0, s0=1e-4)
        assert abs(i0_val / c0 - 1.0) < 0.005
    print("  [PASS] Dispersion identities int_0^inf Im Pi_pQCD == chi_OPE(Q^2) verified (<0.5% cond diff)")

    # 5C. Theorem B1 (L^2-RMS inclusive-to-exclusive bounds at Q = 2.0 GeV)
    Q = 2.0
    r2_s57 = 0.57 / HBAR_C**2
    r2_s61 = 0.61 / HBAR_C**2
    r2_v = 0.434 / HBAR_C**2
    print("\n  Theorem B1 (L^2-RMS upper bounds on chi_J^{RMS} above sqrt(s_0)=2 GeV, Q=2.0 GeV):")
    for ch, kw, as_v, lbl in [
        ("S0", dict(mq_2=0.00525, as_2=AS_GTB25), AS_GTB25, "S0 (GTB m_q=5.25)"),
        ("S0", dict(mq_2=0.00350, as_2=AS_GTB25), AS_GTB25, "S0 (FLAG m_q=3.50)"),
        ("P1", dict(as_2=AS_GTB25), AS_GTB25, "P1 (vector)"),
        ("D0_tot", dict(as_2=AS_GTB25), AS_GTB25, "D0_tot (total EMT)"),
        ("D0_q", dict(as_2=AS_GTB26), AS_GTB26, "D0_q (quark EMT 2L)"),
    ]:
        chi_t, _, _ = chi_OPE_and_fesr(ch, Q, **kw)
        I_E = eval_tail_E2(ch, Q, S0, as_v)
        chi_rms = np.sqrt(chi_t / I_E)
        print(f"    {lbl:22s}: chi_OPE={chi_t:.4e} -> chi_RMS <= {chi_rms:6.1f}")

    # 5D. Theorem B2 (Artifact-free PQW-smeared pointwise bounds |F_J(4 + 1.0i)| WITH Watson phase + single clean spacelike point)
    z_ev = z_of_s(4.0 + 1.0j)
    print("\n  Theorem B2 (Exact PQW-smeared bounds |F_J(4 + 1.0i)| at Q=2.0 GeV, single clean spacelike pt + Watson phase):")
    b2_cases = [
        ("S0 (GTB mq=5.25)", "S0", dict(mq_2=0.00525, as_2=AS_GTB25), AS_GTB25, [1.0, r2_s61 / 6.0], [], delta_S0, 0.95**2),
        ("S0 (FLAG mq=3.50)", "S0", dict(mq_2=0.00350, as_2=AS_GTB25), AS_GTB25, [1.0, r2_s61 / 6.0], [], delta_S0, 0.95**2),
        ("P1 (JLab -2.45+rho)", "P1", dict(as_2=AS_GTB25), AS_GTB25, [1.0, r2_v / 6.0], [(2.45, 0.167)], delta_P1, 1.0**2),
        ("D0_tot (Hackett-2+f2)", "D0_tot", dict(as_2=AS_GTB25), AS_GTB25, [1.0], [(2.0, 0.415)], delta_D0, 1.4**2),
        ("D0_q (Hackett-2+f2)", "D0_q", dict(as_2=AS_GTB26), AS_GTB26, [0.481], [(2.0, 0.213)], delta_D0, 1.4**2),
    ]
    for lbl, ch, kw, as_v, df0, sp, dfn, sin_v in b2_cases:
        chi_t, _, _ = chi_OPE_and_fesr(ch, Q, **kw)
        psi = lambda z: outer_phi(ch, z, Q)
        Imin, gmin, gmax = unified_fredholm_schur(psi, df0, sp, dfn, sin_v, z_eval=z_ev, M2_total=chi_t, n_quad=55)
        pev = abs(psi(z_ev))
        base = gtb_E(ch, 4.0, as_v)
        print(f"    {lbl:22s}: Imin/chi={100*Imin/chi_t:5.1f}% | |F(4+i)| <= {gmax/pev:.4f} (chi <= {(gmax/pev)/base:.2f})")

    # 5E. Theorem B3 (Artifact-free Two-Arc Feasibility Lower Bounds chi_J^{min} WITH Watson phase + single clean spacelike point)
    print("\n  Theorem B3 (Artifact-free Two-Arc Feasibility Lower Bounds chi_J^{min} for s >= 4 GeV^2):")
    # S0: FLAG vs GTB m_q at Q=1.5 and Q=2.0
    for Q_t in (1.5, 2.0):
        for mq_v, r2_fm, r2_v_t in [(0.00350, 0.61, r2_s61), (0.00350, 0.57, r2_s57), (0.00525, 0.57, r2_s57), (0.00525, 0.61, r2_s61)]:
            chi_t, _, mlow = chi_OPE_and_fesr("S0", Q_t, S0, mq_2=mq_v, as_2=AS_GTB25)
            c_ope = two_arc_lower_bound("S0", Q_t, chi_t, [1.0, r2_v_t / 6.0], [], delta_S0, 0.95**2)
            c_fesr = two_arc_lower_bound("S0", Q_t, mlow, [1.0, r2_v_t / 6.0], [], delta_S0, 0.95**2)
            f_str = "INFEASIBLE (I_min > M_low)" if np.isinf(c_fesr) else f">= {c_fesr:6.3f} (FESR)"
            print(f"    S0 (Q={Q_t:.1f}, mq={mq_v*1000:.2f} MeV, r2={r2_fm:.2f}): chi_0^0 >= {c_ope:6.3f} (OPE) | {f_str}")
            if Q_t == 1.5 and mq_v == 0.00350 and r2_fm == 0.61:
                assert c_ope > 2.0  # Rigorously excludes chi_0^0 = 1 at physical m_q=3.5 MeV!
            if Q_t == 2.0 and mq_v == 0.00350 and r2_fm == 0.57:
                assert np.isinf(c_fesr)  # Exact low-energy FESR budget exceeded at physical m_q=3.5 MeV!

    # P1, D0_tot, D0_q at Q = 2.0 GeV (central and -1sigma single spacelike point!)
    chi_p1, _, mlow_p1 = chi_OPE_and_fesr("P1", 2.0, S0, as_2=AS_GTB25)
    cp1_c = two_arc_lower_bound("P1", 2.0, mlow_p1, [1.0, r2_v / 6.0], [(2.45, 0.167)], delta_P1, 1.0**2)
    cp1_lo = two_arc_lower_bound("P1", 2.0, mlow_p1, [1.0, r2_v / 6.0], [(2.45, 0.157)], delta_P1, 1.0**2)
    print(f"    P1     (Q=2.0, JLab -2.45 + rho):     chi_1^1 >= {cp1_c:.3f} (central) | >= {cp1_lo:.3f} (-1sigma)")
    assert cp1_lo > 0.24

    chi_d0, _, mlow_d0 = chi_OPE_and_fesr("D0_tot", 2.0, S0, as_2=AS_GTB25)
    cd0_c = two_arc_lower_bound("D0_tot", 2.0, mlow_d0, [1.0], [(2.0, 0.415)], delta_D0, 1.4**2)
    cd0_lo = two_arc_lower_bound("D0_tot", 2.0, mlow_d0, [1.0], [(2.0, 0.390)], delta_D0, 1.4**2)
    cd0_noph = two_arc_lower_bound("D0_tot", 2.0, mlow_d0, [1.0], [(2.0, 0.415)], None, None)
    print(f"    D0_tot (Q=2.0, Hackett -2.0 + f2):    chi_2^0 >= {cd0_c:.3f} (central) | >= {cd0_lo:.3f} (-1sigma) | no-phase: >= {cd0_noph:.3f} ({cd0_c/cd0_noph:.1f}x boost!)")
    assert cd0_lo > 0.37 and cd0_c / cd0_noph > 5.0

    chi_dq, _, mlow_dq = chi_OPE_and_fesr("D0_q", 2.0, S0, as_2=AS_GTB26)
    cdq_c = two_arc_lower_bound("D0_q", 2.0, mlow_dq, [0.481], [(2.0, 0.213)], delta_D0, 1.4**2, as_val=AS_GTB26)
    cdq_lo = two_arc_lower_bound("D0_q", 2.0, mlow_dq, [0.481], [(2.0, 0.198)], delta_D0, 1.4**2, as_val=AS_GTB26)
    print(f"    D0_q   (Q=2.0, Hackett -2.0 + f2):    chi_2^0 >= {cdq_c:.3f} (central) | >= {cdq_lo:.3f} (-1sigma)")
    assert cdq_lo > 0.27

    # 5F. Single-channel N_f=2 Dispersive Omnes Cross-Check at sqrt(s) = 2.0 GeV
    print("\n  Single-Channel N_f=2 Dispersive Omnes Cross-Check at sqrt(s) = 2.0 GeV (delta -> pi):")
    for ch, dfn, s_ms in [("S0", delta_S0, [0.95**2, 1.0**2]), ("P1", delta_P1, [1.0**2, 1.2**2]), ("D0_tot", delta_D0, [1.4**2, 1.6**2])]:
        base = gtb_E(ch, 4.0, AS_GTB25)
        vs = [abs(omnes_eval(4.0, dfn, sm)) for sm in s_ms]
        print(f"    {ch:6s}: |F(4 GeV^2)| = [{vs[0]:.4f}, {vs[1]:.4f}] -> chi = [{vs[0]/base:.2f}, {vs[1]/base:.2f}]")
        if ch == "S0":
            assert 0.24 < vs[0] < 0.27
        elif ch == "P1":
            assert 0.20 < vs[0] < 0.24
        elif ch == "D0_tot":
            assert 0.70 < vs[1] < 0.80


if __name__ == "__main__":
    t0 = time.time()
    part1_dirac_traces()
    part2_D0_tensor()
    part3_P1_vector()
    part4_S0_scalar()
    part5_dispersive_bounds()
    elapsed = time.time() - t0
    print("\n" + "=" * 82)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} seconds.")
    print("=" * 82)
