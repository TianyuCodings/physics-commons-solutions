#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-006701 (PC-6701, revision of #12979):
Order of the SU(3)-symmetric massless three-flavor QCD chiral phase transition
and role of the axial U_A(1) anomaly.

Verifies all four independent pillars:
  Pillar 1: (a) 2-loop 3D Phi^6 tricritical RG on the multicritical surface
            (m^2 = lam1 = lam2 = 0) for O(N), U(Nf)xU(Nf), and anomalous SU(3)^2
            (including Q=2 xi_2), algebraic instability for 3 <= Nf <= 17,
            unique positive-definite gradient metric G, and tricritical GPR runaway;
            (b) Full 7-coupling mass + quartic + sextic RG analysis in the
            Z_6-protected GPR subspace (xi_1 = xi_1^(1,1) = 0, xi_2 != 0), in both
            perturbative 1-loop quartic+sextic RG and 3D Litim-LPA-Phi^6 FRG
            (independently derived from 18x18 Wetterich trace and verified vs
            Fejos 2201.07909), algebraic degree-6 fixed-point classification
            (including det M(r)=0 and Gaussian-quartic edge cases), and
            mass-tuned ODE flows showing UV-basin & truncation dependence.
  Pillar 2: Fit-dependent re-analysis of staggered (2107.12739, 2512.15418) and
            Wilson-clover (2001.04398) lattice datasets with ODR error propagation,
            including MF vs pure-LO & LO+NLO O(2)-log comparisons (demonstrating
            pure-LO log fails on 2107.12739 Nt=4: chi^2/dof=2.26 vs 0.40 MF) and
            all four Wilson continuum ansatze in physical a/sqrt(t0) (O(a^2),
            linear O(a) with chi^2/dof=0.48 and negative intercept, MF & Z_2-log
            tricritical) plus Nt=16 discriminator predictions.
  Pillar 3: 6-loop complex-CFT walking spectrum of 3D U(Nf)xU(Nf) (xi_1=0)
            from Adzhemyan et al. (2104.12195, Pade + PBL b=0..5, including
            6-loop diagonal [2/2] for eta), walking scale and model-estimated
            endpoint mass vs Landau mean-field cubic-anomaly Z_2 CEP scaling
            and model-dependent inversion estimates of published lattice m_pi^c bounds.
  Pillar 4: SU(3)_L x SU(3)_R x P classification of all 5832 local 3-point
            correlators, Legendre connection to xi_1^IR(T), zero-disconnected-
            diagram flavor-off-diagonal susceptibilities, GW (R=1/2) and
            continuum spectral identities, and 1-point Dirac spectral obstruction
            theorem with explicit uniform IR comparability hypothesis (H-UC),
            non-asymptotic J(alpha) bound, and verification of the C^inf
            counterexample rho = m^2 exp(-(lambda/m^4)^2).

Requirements: Python 3 stdlib + numpy + scipy only; no network; < 15 s runtime.
"""

import os
for _var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_var] = "1"

from fractions import Fraction
from functools import reduce
from itertools import product
from math import gcd
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, least_squares, root
from scipy.special import beta as beta_fn, gamma as gamma_fn


# ==============================================================================
# PILLAR 1: 2-LOOP 3D PHI^6 TRICRITICAL RG & FULL 7-COUPLING GPR FLOW
# ==============================================================================

def _wirtinger_tensors_nf3(Phi):
    """Exact 3rd Wirtinger derivatives (V_{3,0}, V_{2,1}) for Nf=3 invariants."""
    Nf = 3
    P = Phi.conj()
    H = P.T @ Phi
    K = Phi @ P.T
    I1 = np.trace(H).real
    eye = np.eye(Nf)
    M = Phi @ H
    Mc = M.conj()

    eps3 = np.zeros((3, 3, 3))
    for i, j, k in product(range(3), repeat=3):
        if len({i, j, k}) == 3:
            eps3[i, j, k] = 1.0 if ((j - i) * (k - i) * (k - j)) > 0 else -1.0

    detP = np.linalg.det(Phi)
    cof = 0.5 * np.einsum('ace,bdf,cd,ef->ab', eps3, eps3, Phi, Phi)
    det_2 = np.einsum('ace,bdf,ef->abcd', eps3, eps3, Phi)
    det_3 = np.einsum('ace,bdf->abcdef', eps3, eps3)

    Q1_21 = 2.0 * (np.einsum('ae,bf,cd->abcdef', eye, eye, P)
                 + np.einsum('ce,df,ab->abcdef', eye, eye, P))
    Q2_21 = 2.0 * (np.einsum('ae,df,cb->abcdef', eye, eye, P)
                 + np.einsum('ce,bf,ad->abcdef', eye, eye, P))

    M1_30 = 6.0 * np.einsum('ab,cd,ef->abcdef', P, P, P)
    M1_21 = (6.0 * I1 * np.einsum('ae,bf,cd->abcdef', eye, eye, P)
           + 6.0 * I1 * np.einsum('ce,df,ab->abcdef', eye, eye, P)
           + 6.0 * np.einsum('ab,cd,ef->abcdef', P, P, Phi))

    J2_11 = 2.0 * (np.einsum('ae,bf->abef', eye, H) + np.einsum('bf,ea->abef', eye, K))
    M2_30 = 2.0 * (np.einsum('ab,cf,ed->abcdef', P, P, P)
                 + np.einsum('cd,af,eb->abcdef', P, P, P)
                 + np.einsum('ef,ad,cb->abcdef', P, P, P))
    M2_21 = (I1 * Q2_21
           + np.einsum('ab,cdef->abcdef', P, J2_11)
           + np.einsum('cd,abef->abcdef', P, J2_11)
           + 2.0 * np.einsum('ef,ad,cb->abcdef', Phi, P, P)
           + 2.0 * np.einsum('ae,bf,cd->abcdef', eye, eye, Mc)
           + 2.0 * np.einsum('ce,df,ab->abcdef', eye, eye, Mc))

    M3_30 = 3.0 * (np.einsum('af,cb,ed->abcdef', P, P, P)
                 + np.einsum('ad,eb,cf->abcdef', P, P, P))
    M3_21 = (3.0 * np.einsum('ce,bf,ad->abcdef', eye, eye, Mc)
           + 3.0 * np.einsum('ae,df,cb->abcdef', eye, eye, Mc)
           + 3.0 * np.einsum('cb,ae,df->abcdef', P, eye, H)
           + 3.0 * np.einsum('cb,df,ea->abcdef', P, eye, K)
           + 3.0 * np.einsum('ad,ce,bf->abcdef', P, eye, H)
           + 3.0 * np.einsum('ad,bf,ec->abcdef', P, eye, K))

    A2_30 = (detP * det_3
           + np.einsum('ab,cdef->abcdef', cof, det_2)
           + np.einsum('cd,abef->abcdef', cof, det_2)
           + np.einsum('ef,abcd->abcdef', cof, det_2))
    A2_21 = np.zeros((3,) * 6, dtype=np.complex128)

    A1_30 = 0.5 * det_3
    A1_21 = np.zeros((3,) * 6, dtype=np.complex128)

    A11_30 = 0.5 * (I1 * det_3
                  + np.einsum('ab,cdef->abcdef', P, det_2)
                  + np.einsum('cd,abef->abcdef', P, det_2)
                  + np.einsum('ef,abcd->abcdef', P, det_2))
    A11_21 = 0.5 * (np.einsum('ef,abcd->abcdef', Phi, det_2)
                  + np.einsum('ae,bf,cd->abcdef', eye, eye, cof)
                  + np.einsum('ce,df,ab->abcdef', eye, eye, cof))

    return {
        'M1': (M1_30, M1_21), 'M2': (M2_30, M2_21),
        'M3': (M3_30, M3_21), 'A2': (A2_30, A2_21),
        'Q1': (np.zeros((3,)*6, dtype=np.complex128), Q1_21),
        'Q2': (np.zeros((3,)*6, dtype=np.complex128), Q2_21),
        'A1': (A1_30, A1_21), 'A11': (A11_30, A11_21),
    }


def _B_inner(tA, tB):
    """Exact 2-loop 3D Phi^6 bilinear operator B[A, B] = (1/2) sum_{i,j,k} A_{ijk} B_{ijk}."""
    A30, A21 = tA
    B30, B21 = tB
    return (np.sum(A30 * B30.conj()).real + 3.0 * np.sum(A21 * B21.conj()).real)


def _u3_generators():
    """Standard U(3) generators T^0..T^8 with Tr(T^a T^b) = delta^{ab}/2."""
    T = np.zeros((9, 3, 3), dtype=np.complex128)
    T[0] = np.eye(3) / np.sqrt(6.0)
    T[1] = 0.5 * np.array([[0,1,0],[1,0,0],[0,0,0]])
    T[2] = 0.5 * np.array([[0,-1j,0],[1j,0,0],[0,0,0]])
    T[3] = 0.5 * np.array([[1,0,0],[0,-1,0],[0,0,0]])
    T[4] = 0.5 * np.array([[0,0,1],[0,0,0],[1,0,0]])
    T[5] = 0.5 * np.array([[0,0,-1j],[0,0,0],[1j,0,0]])
    T[6] = 0.5 * np.array([[0,0,0],[0,0,1],[0,1,0]])
    T[7] = 0.5 * np.array([[0,0,0],[0,0,-1j],[0,1j,0]])
    T[8] = np.diag([1.0, 1.0, -2.0]) / (2.0 * np.sqrt(3.0))
    return T


def _beta_frg_clean_7(y):
    """
    3D Litim-regulated LPA-Phi^6 FRG beta functions k d_k y for
    y = [m2, g1, g2, L1, L2, G3, xi2] in the Z_6-protected GPR subspace
    (xi_1 = xi_1^(1,1) = 0), with potential:
      V = m2 I1 + g1 I1^2 + g2 I2 + L1 I1^3 + L2 I1 I2 + G3 I3 + xi2 A_2,
    where I2 = Tr(H - I1/3)^2, I3 = Tr(H - I1/3)^3, A_2 = (1/2)[(det Phi)^2 + (det Phi^dag)^2].
    """
    m2, g1, g2, L1, L2, G3, xi2 = y
    c = 1.0 + m2
    c2 = c * c
    c3 = c2 * c
    c4 = c2 * c2
    pi2 = np.pi * np.pi
    bm2 = -2.0*m2 - (4.0/(9.0*pi2))*(15.0*g1 + 4.0*g2)/c2
    bg1 = -g1 - (1.0/(9.0*pi2))*(99.0*L1 + 16.0*L2)/c2 + (4.0/(27.0*pi2))*(117.0*g1*g1 + 48.0*g1*g2 + 16.0*g2*g2)/c3
    bg2 = -g2 + (1.0/(3.0*pi2))*(-5.0*G3 - 13.0*L2)/c2 + (4.0/(3.0*pi2))*(6.0*g1*g2 + 4.0*g2*g2)/c3
    bL1 = (8.0/(27.0*pi2))*(24.0*g1*(9.0*L1 + L2) + 4.0*g2*(9.0*L1 + 4.0*L2))/c3 \
          - (16.0/(81.0*pi2))*(297.0*g1**3 + 108.0*g1*g1*g2 + 72.0*g1*g2*g2 + 16.0*g2**3)/c4
    bL2 = (2.0/(9.0*pi2))*(2.0*g2*(25.0*G3 + 54.0*L1 + 44.0*L2) + 6.0*g1*(5.0*G3 + 28.0*L2))/c3 \
          - (8.0/(3.0*pi2))*g2*(36.0*g1*g1 + 21.0*g1*g2 + 7.0*g2*g2)/c4
    bG3 = (4.0/(3.0*pi2))*(15.0*g1*G3 + g2*(G3 + 12.0*L2))/c3 \
          + (8.0/pi2)*g2*g2*(g2 - 9.0*g1)/c4
    bxi2 = (4.0/(3.0*pi2))*(15.0*g1 - 8.0*g2)*xi2/c3
    return np.array([bm2, bg1, bg2, bL1, bL2, bG3, bxi2])


def _jac_frg_7(y):
    eps = 1e-7
    J = np.zeros((7, 7))
    for i in range(7):
        e = np.zeros(7); e[i] = eps
        J[:, i] = (_beta_frg_clean_7(y + e) - _beta_frg_clean_7(y - e)) / (2.0 * eps)
    return J


def verify_pillar1():
    print("=" * 78)
    print("PILLAR 1: 2-LOOP 3D PHI^6 TRICRITICAL RG & FULL 7-COUPLING GPR FLOW")
    print("=" * 78)

    # 1A. Verify exact SU(3)xSU(3)xP sextic beta tensor directly from Wirtinger 3rd derivatives
    rng = np.random.default_rng(2026)
    T_exact = np.zeros((4, 4, 4))
    T_exact[0,0,0] = 456; T_exact[0,0,1] = T_exact[0,1,0] = 144; T_exact[0,0,2] = T_exact[0,2,0] = 36
    T_exact[0,1,1] = 76;  T_exact[0,1,2] = T_exact[0,2,1] = 36;  T_exact[0,2,2] = 21;  T_exact[0,3,3] = 5
    T_exact[1,0,1] = T_exact[1,1,0] = 216; T_exact[1,0,2] = T_exact[1,2,0] = 216
    T_exact[1,1,1] = 168; T_exact[1,1,2] = T_exact[1,2,1] = 156; T_exact[1,2,2] = 162; T_exact[1,3,3] = -12
    T_exact[2,0,2] = T_exact[2,2,0] = 60;  T_exact[2,1,1] = 100
    T_exact[2,1,2] = T_exact[2,2,1] = 144; T_exact[2,2,2] = 165; T_exact[2,3,3] = 7
    T_exact[3,0,3] = T_exact[3,3,0] = 60;  T_exact[3,1,3] = T_exact[3,3,1] = -12; T_exact[3,2,3] = T_exact[3,3,2] = -12

    max_b_err = 0.0
    for _ in range(12):
        Phi = (rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))) / np.sqrt(2.0)
        k = rng.normal(size=4)
        tens = _wirtinger_tensors_nf3(Phi)
        names = ['M1', 'M2', 'M3', 'A2']
        V30 = sum(k[a] * tens[names[a]][0] for a in range(4))
        V21 = sum(k[a] * tens[names[a]][1] for a in range(4))
        lhs = _B_inner((V30, V21), (V30, V21)) / 6.0
        H = Phi.conj().T @ Phi
        I1 = np.trace(H).real
        J2 = np.trace(H @ H).real
        J3 = np.trace(H @ H @ H).real
        A2 = (np.linalg.det(Phi)**2).real
        basis_vals = np.array([I1**3, I1 * J2, J3, A2])
        beta_k = np.einsum('dbc,b,c->d', T_exact, k, k)
        rhs = float(np.dot(beta_k, basis_vals))
        max_b_err = max(max_b_err, abs(lhs - rhs) / abs(rhs))
    assert max_b_err < 1e-13

    # Exact O(18) lower-degree anomalous exponents on tricritical ray
    Phi0 = (rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))) / np.sqrt(2.0)
    t0 = _wirtinger_tensors_nf3(Phi0)
    H0 = Phi0.conj().T @ Phi0
    I10 = np.trace(H0).real
    J20 = np.trace(H0 @ H0).real
    det0 = np.linalg.det(Phi0).real
    th_u0 = 2.0 * (_B_inner(t0['M1'], t0['Q1']) / 6.0) / (456.0 * I10**2)
    Qtr_t = (t0['Q2'][0] - 0.6*t0['Q1'][0], t0['Q2'][1] - 0.6*t0['Q1'][1])
    th_u4 = 2.0 * (_B_inner(t0['M1'], Qtr_t) / 6.0) / (456.0 * (J20 - 0.6*I10**2))
    th_a1 = 2.0 * (_B_inner(t0['M1'], t0['A1']) / 6.0) / (456.0 * det0)
    th_a11 = 2.0 * (_B_inner(t0['M1'], t0['A11']) / 6.0) / (456.0 * I10 * det0)
    assert abs(th_u0 - 11.0 / 19.0) < 1e-13
    assert abs(th_u4 - 1.0 / 19.0) < 1e-13
    assert abs(th_a1 - 1.0 / 76.0) < 1e-13
    assert abs(th_a11 - 23.0 / 38.0) < 1e-13

    # Exact O(N) wing-line log exponent sigma_wing(N) = (N - 26) / (5*(3N + 22))
    sig_N = lambda N: Fraction(N - 26, 5 * (3 * N + 22))
    assert sig_N(1) == Fraction(-1, 5)
    assert sig_N(2) == Fraction(-6, 35)
    assert sig_N(4) == Fraction(-11, 85)
    assert sig_N(18) == Fraction(-2, 95)

    # 1B. Exact degree-6 resultant R(y) for U(Nf)xU(Nf) tricritical rays, Nf = 3..18
    def resultant_Unf(Nf):
        pD = np.poly1d([144.0*Nf, 24.0*Nf**2 + 96.0, 0.0])
        pN = np.poly1d([-54.0*Nf, -(3.0*Nf**2 + 120.0), 40.0*Nf, 4.0*Nf**2 + 64.0])
        A2 = np.poly1d([-144.0*Nf, 12.0*Nf**2 - 84.0])
        A1 = np.poly1d([-54.0*Nf, -(12.0*Nf**2 + 132.0), 40.0*Nf])
        A0 = np.poly1d([21.0, 24.0*Nf, 4.0*Nf**2 + 40.0])
        R = A2 * pN * pN + A1 * pN * pD + A0 * pD * pD
        roots = np.roots(R)
        real_r = [r.real for r in roots if abs(r.imag) < 1e-7]
        return R.order, real_r

    for Nf_chk in range(3, 18):
        deg, real_r = resultant_Unf(Nf_chk)
        assert deg == 6 and len(real_r) == 0
    _, real18 = resultant_Unf(18)
    assert len(real18) == 2

    def disc_R(nf_f):
        pD = np.poly1d([144.0*nf_f, 24.0*nf_f**2 + 96.0, 0.0])
        pN = np.poly1d([-54.0*nf_f, -(3.0*nf_f**2 + 120.0), 40.0*nf_f, 4.0*nf_f**2 + 64.0])
        A2 = np.poly1d([-144.0*nf_f, 12.0*nf_f**2 - 84.0])
        A1 = np.poly1d([-54.0*nf_f, -(12.0*nf_f**2 + 132.0), 40.0*nf_f])
        A0 = np.poly1d([21.0, 24.0*nf_f, 4.0*nf_f**2 + 40.0])
        R = A2*pN*pN + A1*pN*pD + A0*pD*pD
        s_norm = np.max(np.abs(R.coeffs))
        c = R.coeffs / s_norm
        cp = np.polyder(R).coeffs / s_norm
        S = np.zeros((11, 11))
        for i in range(5):
            S[i, i:i+7] = c
        for i in range(6):
            S[5+i, i:i+6] = cp
        return float(np.linalg.det(S))
    Nf_bif = brentq(disc_R, 17.4, 17.5, xtol=1e-13)
    assert abs(Nf_bif - 17.423692365526) < 1e-10

    # 1C. Anomalous SU(3)xSU(3)xP (xi_2 != 0) degree-4 Sylvester resultant: 0 real roots
    def eval_AB(k2, k3):
        k1 = (1.0 + 24.0*k2 + 24.0*k3) / 120.0
        b1_0 = 456*k1**2 + 288*k1*k2 + 72*k1*k3 + 76*k2**2 + 72*k2*k3 + 21*k3**2
        b2_0 = 432*k1*k2 + 432*k1*k3 + 168*k2**2 + 312*k2*k3 + 162*k3**2
        b3_0 = 120*k1*k3 + 100*k2**2 + 288*k2*k3 + 165*k3**2
        return 12*(b1_0 - k1) + 5*(b2_0 - k2), 7*(b2_0 - k2) + 12*(b3_0 - k3)

    pts = [(0,0), (1,0), (0,1), (1,1), (-1,0), (0,-1)]
    M_sys = np.array([[1, x, y, x*x, x*y, y*y] for x, y in pts], dtype=float)
    cA = np.linalg.solve(M_sys, [eval_AB(x, y)[0] for x, y in pts])
    cB = np.linalg.solve(M_sys, [eval_AB(x, y)[1] for x, y in pts])
    a2p, a1p, a0p = np.poly1d([cA[3]]), np.poly1d([cA[4], cA[1]]), np.poly1d([cA[5], cA[2], cA[0]])
    b2p, b1p, b0p = np.poly1d([cB[3]]), np.poly1d([cB[4], cB[1]]), np.poly1d([cB[5], cB[2], cB[0]])
    S_poly = (a2p*b0p - b2p*a0p)**2 - (a2p*b1p - b2p*a1p)*(a1p*b0p - b1p*a0p)
    r_su3 = np.roots(S_poly)
    assert S_poly.order == 4 and all(abs(r.imag) > 1e-3 for r in r_su3)

    # 1D. Unique positive-definite gradient-flow metric G & O(18) ray instability spectrum
    G_exact = 0.5 * np.array([
        [165.0,  99.0,  69.0, 0.0],
        [ 99.0, 101.0,  99.0, 0.0],
        [ 69.0,  99.0, 117.0, 0.0],
        [  0.0,   0.0,   0.0, 2.0],
    ])
    eigs_G = np.linalg.eigvalsh(G_exact)
    assert np.all(eigs_G > 0.5)
    C_tens = np.einsum('ad,dbc->abc', G_exact, T_exact)
    sym_err = max(np.max(np.abs(C_tens - np.transpose(C_tens, p)))
                  for p in [(0,2,1), (1,0,2), (1,2,0), (2,0,1), (2,1,0)])
    assert sym_err < 1e-12
    # Verify G is unique up to overall scalar via SVD of G_{ad} T^d_{bc} = G_{bd} T^d_{ac}
    _pairs_g = [(i, j) for i in range(4) for j in range(i, 4)]
    _imap_g = {}
    for _k, (_i, _j) in enumerate(_pairs_g):
        _imap_g[(_i, _j)] = _imap_g[(_j, _i)] = _k
    _rows_g = []
    for _a in range(4):
        for _b in range(_a + 1, 4):
            for _c in range(4):
                _row = np.zeros(10)
                for _d in range(4):
                    _row[_imap_g[(_a, _d)]] += T_exact[_d, _b, _c]
                    _row[_imap_g[(_b, _d)]] -= T_exact[_d, _a, _c]
                _rows_g.append(_row)
    _sv_g = np.linalg.svd(np.array(_rows_g), compute_uv=False)
    assert int(np.sum(_sv_g < 1e-10)) == 1 and _sv_g[-2] > 50.0

    k_star = np.array([1.0 / 456.0, 0.0, 0.0, 0.0])
    J_O18 = 2.0 * np.einsum('dbc,c->db', T_exact, k_star)
    eig_JmI = np.sort(np.linalg.eigvals(J_O18 - np.eye(4)).real)
    expected_eigs = np.sort([-14.0/19.0, -14.0/19.0, -1.0/19.0, +1.0])
    assert np.max(np.abs(eig_JmI - expected_eigs)) < 1e-13

    # 1E. Multicritical (tricritical) GPR runaway from (kappa1_0, 0, 0, xi2_0) [m^2 = g1 = g2 = 0]
    def beta_vec(k):
        return np.einsum('dbc,b,c->d', T_exact, k, k)

    def min_V6(k):
        k1, k2, k3, x2 = k
        ts = np.linspace(0.0, 0.5, 501)
        vals = k1 + k2*(2*ts**2 + (1-2*ts)**2) + k3*(2*ts**3 + (1-2*ts)**3) - abs(x2)*(ts**2)*(1-2*ts)
        i = int(np.argmin(vals))
        return float(vals[i]), float(ts[i])

    gpr_constants = []
    for x2_0 in [1e-2, 1e-3, 1e-4]:
        def ev_z(s, k): return min_V6(k)[0]
        ev_z.terminal = True; ev_z.direction = -1
        sol = solve_ivp(lambda s, k: -np.exp(s) * beta_vec(k) / 456.0,
                        [0.0, 25.0], [1.0, 0.0, 0.0, x2_0],
                        events=ev_z, rtol=1e-12, atol=1e-15, max_step=0.02)
        lf = np.exp(sol.t_events[0][0]) - 1.0
        _, t_min = min_V6(sol.y_events[0][0])
        assert abs(t_min - 1.0/3.0) < 2e-3
        gpr_constants.append(lf * (x2_0**(19.0 / 14.0)))
    assert abs(gpr_constants[-1] - 24.0163) < 1e-3

    # 1F. FULL 7-COUPLING MASS + QUARTIC + SEXTIC FLOW IN Z_6-PROTECTED GPR SUBSPACE
    # Independent derivation of 3D Litim-LPA-Phi^6 Wetterich betas from 18x18 Hessians
    T_u3 = _u3_generators()
    Bmat = np.zeros((18, 3, 3), dtype=np.complex128)
    for a in range(9):
        Bmat[a] = T_u3[a]
        Bmat[9 + a] = 1j * T_u3[a]
    ddH = np.einsum('iak,jal->ijkl', Bmat.conj(), Bmat)
    ddH = ddH + np.transpose(ddH, (1, 0, 2, 3))
    eps3 = np.zeros((3, 3, 3))
    for i, j, k in product(range(3), repeat=3):
        if len({i, j, k}) == 3:
            eps3[i, j, k] = 1.0 if ((j-i)*(k-i)*(k-j)) > 0 else -1.0

    def eval_clean_7(x):
        Phi = np.tensordot(x, Bmat, axes=(0, 0))
        H = Phi.conj().T @ Phi
        I1 = np.trace(H).real
        Hc = H - (I1 / 3.0) * np.eye(3)
        I2 = np.trace(Hc @ Hc).real
        I3 = np.trace(Hc @ Hc @ Hc).real
        A2 = (np.linalg.det(Phi)**2).real
        return np.array([I1, I1**2, I2, I1**3, I1*I2, I3, A2])

    def hess_clean_7(x):
        Phi = np.tensordot(x, Bmat, axes=(0, 0))
        H = Phi.conj().T @ Phi
        I1 = np.trace(H).real
        dH = np.einsum('j,ijkl->ikl', x, ddH)
        dI1 = np.einsum('ikk->i', dH).real
        ddI1 = np.einsum('ijkk->ij', ddH).real
        J2 = np.trace(H @ H).real
        dJ2 = 2.0 * np.einsum('ikl,lk->i', dH, H).real
        ddJ2 = 2.0 * (np.einsum('ijkl,lk->ij', ddH, H) + np.einsum('ikl,jlk->ij', dH, dH)).real
        H2 = H @ H
        dJ3 = 3.0 * np.einsum('ikl,lk->i', dH, H2).real
        ddJ3 = (3.0 * np.einsum('ijkl,lk->ij', ddH, H2)
                + 3.0 * np.einsum('ikl,jlm,mk->ij', dH, dH, H)
                + 3.0 * np.einsum('ikl,lm,jmk->ij', dH, H, dH)).real
        I2 = J2 - I1**2 / 3.0
        dI2 = dJ2 - (2.0/3.0) * I1 * dI1
        ddI2 = ddJ2 - (2.0/3.0) * (np.outer(dI1, dI1) + I1 * ddI1)
        ddI1_2 = 2.0 * (np.outer(dI1, dI1) + I1 * ddI1)
        ddI1_3 = 6.0 * I1 * np.outer(dI1, dI1) + 3.0 * I1**2 * ddI1
        ddI1J2 = ddI1 * J2 + np.outer(dI1, dJ2) + np.outer(dJ2, dI1) + I1 * ddJ2
        ddI1I2 = ddI1 * I2 + np.outer(dI1, dI2) + np.outer(dI2, dI1) + I1 * ddI2
        ddI3 = ddJ3 - ddI1J2 + (2.0/9.0) * ddI1_3
        detP = np.linalg.det(Phi)
        cof = 0.5 * np.einsum('ace,bdf,cd,ef->ab', eps3, eps3, Phi, Phi)
        ddet = np.einsum('ab,iab->i', cof, Bmat)
        dddet = np.einsum('ace,bdf,iab,jcd,ef->ij', eps3, eps3, Bmat, Bmat, Phi)
        # A_2 = Re[(det Phi)^2] => ddA_2 = 2 Re[ ddet x ddet + detP * dddet ]
        ddA2 = 2.0 * (np.outer(ddet, ddet) + detP * dddet).real
        return [ddI1, ddI1_2, ddI2, ddI1_3, ddI1I2, ddI3, ddA2]

    us = [np.eye(18)[0], np.eye(18)[9], np.eye(18)[8],
          0.7*np.eye(18)[8] + 0.5*np.eye(18)[9] + 0.3*np.eye(18)[3]]
    U_H = [hess_clean_7(u) for u in us]
    U_V = [eval_clean_7(u) for u in us]
    # Verify exact harmonicity Tr(A_2'') == 0
    harm_err = max(abs(np.trace(H[6])) for H in U_H)
    assert harm_err < 1e-14

    # Verify exact 1-loop perturbative anomalous dimension beta_{xi2}^{1-loop} = (15 u1 - 3 u2) xi2
    H_I12, H_I2, H_A2 = U_H[0][1], U_H[0][2], U_H[0][6]
    H_J2 = H_I2 + (1.0/3.0) * H_I12
    c_u1 = 2.0 * np.trace(H_I12 @ H_A2) / U_V[0][6]
    c_u2 = 2.0 * np.trace(H_J2 @ H_A2) / U_V[0][6]
    c_o18 = np.trace(H_I12 @ H_I12) / U_V[0][1]
    assert abs(c_u2 / c_u1 - (-1.0/5.0)) < 1e-13
    assert abs(c_u1 / c_o18 - 15.0/13.0) < 1e-13

    # Verify closed-form _beta_frg_clean_7 against direct 18x18 Wetterich trace AND Fejos (2201.07909)
    inv_M4 = np.linalg.inv(np.array([[U_V[0][1], U_V[0][2]], [U_V[2][1], U_V[2][2]]]))
    inv_M6 = np.linalg.inv(np.array([[U_V[k][3], U_V[k][4], U_V[k][5], U_V[k][6]] for k in range(4)]))
    y_chk = np.array([-0.21, 0.35, 0.42, 0.80, 0.30, -0.20, -2.70])
    c_chk = 1.0 + y_chk[0]; pref = 1.0 / (6.0 * np.pi**2)
    c2w, c4w, c6w = np.zeros(4), np.zeros(4), np.zeros(4)
    for k in range(4):
        A_m = (y_chk[1]*U_H[k][1] + y_chk[2]*U_H[k][2]) / c_chk
        B_m = (y_chk[3]*U_H[k][3] + y_chk[4]*U_H[k][4] + y_chk[5]*U_H[k][5] + y_chk[6]*U_H[k][6]) / c_chk
        c2w[k] = (pref / c_chk) * (-np.trace(A_m))
        c4w[k] = (pref / c_chk) * (np.trace(A_m @ A_m) - np.trace(B_m))
        c6w[k] = (pref / c_chk) * (-np.trace(A_m @ A_m @ A_m) + 2.0 * np.trace(A_m @ B_m))
    b_wet = np.concatenate([
        [-2.0*y_chk[0] + c2w[0]/U_V[0][0]],
        np.array([-y_chk[1], -y_chk[2]]) + inv_M4 @ np.array([c4w[0], c4w[2]]),
        inv_M6 @ c6w,
    ])
    err_wet = float(np.max(np.abs(b_wet - _beta_frg_clean_7(y_chk))))
    assert err_wet < 1e-12
    # Cross-check Fejos (2201.07909, Appendix) at a=b=0 transformed via I_det^2 = 2 A_2 + (2/27)I1^3 - (1/3)I1*I2 + (2/3)I3
    m2v, g1v, g2v, L1v, L2v, G3v, xi2v = y_chk
    a2v = 0.5 * xi2v; l1f = L1v - (2.0/27.0)*a2v; l2f = L2v + (1.0/3.0)*a2v; g3f = G3v - (2.0/3.0)*a2v
    cv = 1.0 + m2v; p2 = np.pi**2
    fb_m2 = -2*m2v - (4/(9*p2))*(15*g1v + 4*g2v)/cv**2
    fb_g1 = -g1v - (1/(9*p2))*(2*a2v + 99*l1f + 16*l2f)/cv**2 + (4/(27*p2))*(117*g1v**2 + 48*g1v*g2v + 16*g2v**2)/cv**3
    fb_g2 = -g2v + (1/(3*p2))*(a2v - 5*g3f - 13*l2f)/cv**2 + (4/(3*p2))*(6*g1v*g2v + 4*g2v**2)/cv**3
    fb_l1 = (8/(27*p2))*(3*a2v*g1v + 24*g1v*(9*l1f + l2f) + 4*g2v*(9*l1f + 4*l2f))/cv**3 \
            - (16/(81*p2))*(297*g1v**3 + 108*g1v**2*g2v + 72*g1v*g2v**2 + 16*g2v**3)/cv**4
    fb_l2 = (2/(9*p2))*(2*g2v*(25*g3f + 54*l1f + 44*l2f - 2*a2v) - 6*g1v*(a2v - 5*g3f - 28*l2f))/cv**3 \
            - (8/(3*p2))*g2v*(36*g1v**2 + 21*g1v*g2v + 7*g2v**2)/cv**4
    fb_a2 = (4/(3*p2))*(15*a2v*g1v - 8*a2v*g2v)/cv**3
    fb_g3 = (4/(3*p2))*(15*g1v*g3f + g2v*(2*a2v + g3f + 12*l2f))/cv**3 + (8/p2)*g2v**2*(g2v - 9*g1v)/cv**4
    b_fejos_clean = np.array([fb_m2, fb_g1, fb_g2, fb_l1 + (2/27)*fb_a2, fb_l2 - (1/3)*fb_a2, fb_g3 + (2/3)*fb_a2, 2*fb_a2])
    err_fejos = float(np.max(np.abs(b_fejos_clean - _beta_frg_clean_7(y_chk))))
    assert err_fejos < 1e-13

    # Exact rational/integer degree-6 algebraic fixed-point classification across all (g1, g2)
    class _QPoly:
        def __init__(self, cs):
            c = [Fraction(v) for v in cs]
            while len(c) > 1 and c[-1] == 0: c.pop()
            self.c = c
        def __add__(self, o):
            n = max(len(self.c), len(o.c))
            return _QPoly([(self.c[i] if i < len(self.c) else 0) + (o.c[i] if i < len(o.c) else 0) for i in range(n)])
        def __sub__(self, o):
            n = max(len(self.c), len(o.c))
            return _QPoly([(self.c[i] if i < len(self.c) else 0) - (o.c[i] if i < len(o.c) else 0) for i in range(n)])
        def __mul__(self, o):
            out = [Fraction(0)] * (len(self.c) + len(o.c) - 1)
            for i, a in enumerate(self.c):
                for j, b in enumerate(o.c): out[i + j] += a * b
            return _QPoly(out)
        def __neg__(self): return _QPoly([-v for v in self.c])
        def eval_c(self, z): return sum(complex(float(v)) * (z**i) for i, v in enumerate(self.c))
        def roots(self): return np.roots([float(v) for v in reversed(self.c)])

    _P = lambda *cs: _QPoly(cs)
    _M_q = [
        [_P(Fraction(64, 1), Fraction(32, 3)), _P(Fraction(64, 9), Fraction(128, 27)), _P(0)],
        [_P(0, Fraction(24, 1)), _P(Fraction(112, 3), Fraction(176, 9)), _P(Fraction(20, 3), Fraction(100, 9))],
        [_P(0), _P(0, Fraction(16, 1)), _P(Fraction(20, 1), Fraction(4, 3))],
    ]
    _rhs_q = [
        _P(Fraction(176, 3), Fraction(64, 3), Fraction(128, 9), Fraction(256, 81)),
        _P(0, Fraction(96, 1), Fraction(56, 1), Fraction(56, 3)),
        _P(0, 0, Fraction(72, 1), Fraction(-8, 1)),
    ]
    def _det3(A):
        return (A[0][0]*(A[1][1]*A[2][2] - A[1][2]*A[2][1])
              - A[0][1]*(A[1][0]*A[2][2] - A[1][2]*A[2][0])
              + A[0][2]*(A[1][0]*A[2][1] - A[1][1]*A[2][0]))
    def _rep_col(A, col, v):
        B = [row[:] for row in A]
        for i in range(3): B[i][col] = v[i]
        return B
    detM_q = _det3(_M_q)
    N_L_q = [_det3(_rep_col(_M_q, j, _rhs_q)) for j in range(3)]
    # Check det(M(r)) = 0 edge case: all 3 real roots have strictly nonzero Cramer numerators => inconsistent
    detM_real_roots = sorted([z.real for z in detM_q.roots() if abs(z.imag) < 1e-8])
    assert len(detM_real_roots) == 3
    assert np.allclose(detM_real_roots, [-6.50139627, -1.38431802, 3.0], atol=1e-5)
    for _rr in detM_real_roots:
        assert max(abs(nq.eval_c(_rr)) for nq in N_L_q) > 100.0
    num_F1_q = -(_P(11)*N_L_q[0] + _P(Fraction(16, 9))*N_L_q[1]) + detM_q * _P(Fraction(52, 3), Fraction(64, 9), Fraction(64, 27))
    num_F2_q = -(_P(Fraction(5, 3))*N_L_q[2] + _P(Fraction(13, 3))*N_L_q[1]) + detM_q * _P(0, Fraction(8, 1), Fraction(16, 3))
    # Verify num_F1 and num_F2 share no common root
    assert min(abs(num_F2_q.eval_c(z)) for z in num_F1_q.roots()) > 1e4
    P_q = num_F2_q - _P(0, 1) * num_F1_q
    _lcm = lambda a, b: a * b // gcd(a, b)
    _den = reduce(_lcm, [v.denominator for v in P_q.c], 1)
    _ic = [int(v * _den) for v in P_q.c]
    _ga = reduce(gcd, [abs(v) for v in _ic if v != 0])
    P_int_asc = [v // _ga for v in _ic]
    assert P_int_asc == [0, -533385, -466479, 5940, 2016, 30912, -7168]
    roots_P = np.roots(list(reversed(P_int_asc)))
    real_r_frg = sorted([z.real for z in roots_P if abs(z.imag) < 1e-7])
    assert len(real_r_frg) == 2 and abs(real_r_frg[0] - (-1.03878436)) < 1e-6 and abs(real_r_frg[1]) < 1e-8

    # Check g1 = 0, g2 != 0 edge case (no real fixed point exists)
    rhs_g10 = -_beta_frg_clean_7([0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0])[3:6]
    M_g10 = np.column_stack([
        _beta_frg_clean_7([0.0, 0.0, 1.0, 1.0 if j==0 else 0.0, 1.0 if j==1 else 0.0, 1.0 if j==2 else 0.0, 0.0])[3:6] + rhs_g10
        for j in range(3)
    ])
    L_g10 = np.linalg.solve(M_g10, rhs_g10)
    bg1_g10 = float(_beta_frg_clean_7([0.0, 0.0, 1.0, L_g10[0], L_g10[1], L_g10[2], 0.0])[1])
    assert abs(bg1_g10 - (-0.288202)) < 1e-4

    # Check g1 = g2 = 0 Gaussian-quartic plane: m2=0, L1=-16/99 L2, G3=-13/5 L2, arbitrary xi2
    # Strictly unbounded below on S^17 for every (L2, xi2) != (0, 0):
    assert np.max(np.abs(_beta_frg_clean_7([0.0, 0.0, 0.0, -16.0/99.0, 1.0, -13.0/5.0, 3.7]))) < 1e-14
    assert Fraction(-16, 99) + Fraction(2, 3) - Fraction(13, 5)*Fraction(2, 9) == Fraction(-4, 55)     # at (1,0,0), A2=0
    assert Fraction(-16, 99) + Fraction(1, 6) - Fraction(13, 5)*Fraction(-1, 36) == Fraction(17, 220)  # at (1/2,1/2,0), A2=0

    # Verify O(18) WF and Fejos C~^3_2 fixed points, 7x7 & Schur 3x3 stability spectra, and potential boundedness
    fp_O18 = root(_beta_frg_clean_7, [-0.315, 0.438, 0.0, 0.256, 0.0, 0.0, 0.0], tol=1e-14).x
    fp_C3 = root(_beta_frg_clean_7, [-0.383, 0.597, -0.620, 0.553, -0.623, 2.134, 0.0], tol=1e-14).x
    J_O18_7 = _jac_frg_7(fp_O18)
    J_C3_7 = _jac_frg_7(fp_C3)
    eigs_O18 = sorted(np.linalg.eigvals(J_O18_7), key=lambda z: z.real)
    eigs_C3 = sorted(np.linalg.eigvals(J_C3_7), key=lambda z: (z.real, z.imag))
    # Schur-complement 3x3 block (eliminating marginal L1,L2,G3 as in Fejos 2201.07909 -> y_t = -1.2064, nu = 0.8289)
    S_C3_3 = J_C3_7[:3, :3] - J_C3_7[:3, 3:6] @ np.linalg.inv(J_C3_7[3:6, 3:6]) @ J_C3_7[3:6, :3]
    eigs_C3_schur = np.sort(np.linalg.eigvals(S_C3_3).real)
    om_xi2_O18 = (4.0/(3.0*np.pi**2)) * (15.0*fp_O18[1] - 8.0*fp_O18[2]) / (1.0 + fp_O18[0])**3
    om_xi2_C3 = (4.0/(3.0*np.pi**2)) * (15.0*fp_C3[1] - 8.0*fp_C3[2]) / (1.0 + fp_C3[0])**3
    assert sum(z.real < -1e-7 for z in eigs_O18) == 2
    assert sum(z.real < -1e-7 for z in eigs_C3) == 1
    assert abs(eigs_C3[0].real - (-1.1181)) < 1e-3
    assert np.allclose(eigs_C3_schur, [-1.20636785, 2.68530918, 9.07490942], atol=1e-4)
    assert abs(om_xi2_O18 - 2.7586) < 1e-3 and abs(om_xi2_C3 - 7.9925) < 1e-3
    # Verify neither fixed point lies on 15 g1 - 8 g2 = 0 => zero nontrivial real FPs with xi2 != 0
    assert abs(15.0*fp_O18[1] - 8.0*fp_O18[2]) > 6.0 and abs(15.0*fp_C3[1] - 8.0*fp_C3[2]) > 13.0

    # Potential boundedness helper on S^17 (I1 = t1+t2+t3 = 1, |A2| <= t1*t2*t3)
    ts_s = np.linspace(0.0, 1.0, 101)
    def min_v4_v6(g1v, g2v, L1v, L2v, G3v, xi2v=0.0):
        mv4, mv6 = 1e9, 1e9
        for t1 in ts_s:
            for t2 in ts_s:
                t3 = 1.0 - t1 - t2
                if t3 < -1e-12: continue
                t3 = max(0.0, t3)
                J2 = t1**2 + t2**2 + t3**2; I2 = J2 - 1.0/3.0
                J3 = t1**3 + t2**3 + t3**3; I3 = J3 - J2 + 2.0/9.0
                mv4 = min(mv4, g1v + g2v*I2)
                mv6 = min(mv6, L1v + L2v*I2 + G3v*I3 - abs(xi2v)*t1*t2*t3)
        return mv4, mv6
    min_v4_c3, min_v6_c3 = min_v4_v6(*fp_C3[1:])
    assert min_v4_c3 > 0.18 and min_v6_c3 > 0.39
    # Verify all three UV initial conditions have strictly positive-definite V4 and V6 on S^17
    for uv_c in [(0.40, -0.30, 0.5, 0.0, 0.0, -10.0),
                 (0.40, +0.05, 2.0, -2.0, 0.0, -1.0),
                 (0.20, +0.20, 0.5, 0.0, 0.0, -1.0)]:
        v4u, v6u = min_v4_v6(*uv_c)
        assert v4u > 0.19 and v6u > 0.12

    # Direct 7-coupling FRG flow integration with mass fine-tuning (computing m2_c via bisection!)
    # Integrate y = [m2, g1, g2, L1, L2, G3, ln|xi2/xi2_0|] (exact since b_xi2 is linear in xi2 and decoupled)
    def _rhs_frg_log(l, y):
        return -_beta_frg_clean_7([y[0], y[1], y[2], y[3], y[4], y[5], 1.0])

    def run_frg_7(y0_6, l_max=20.0):
        def ev_pole(l, y): return y[0] + 0.90
        ev_pole.terminal = True; ev_pole.direction = -1
        def ev_sym(l, y): return y[0] - 2.0
        ev_sym.terminal = True; ev_sym.direction = +1
        def ev_blow(l, y): return 50.0 - np.linalg.norm(y[:6])
        ev_blow.terminal = True; ev_blow.direction = -1
        def ev_g1(l, y): return y[1]
        ev_g1.terminal = False; ev_g1.direction = -1
        sol = solve_ivp(_rhs_frg_log, [0.0, l_max], list(y0_6) + [0.0],
                        events=[ev_pole, ev_sym, ev_blow, ev_g1], method='BDF', rtol=1e-8, atol=1e-10)
        if len(sol.t_events[0]) > 0: return "BROKEN", sol
        if len(sol.t_events[1]) > 0: return "SYM", sol
        if len(sol.t_events[2]) > 0: return "BLOWUP", sol
        return "LONG", sol

    # Cross-check log-xi2 transformation directly against linear xi2 ODE at l=2.0
    s_lin = solve_ivp(lambda l, y: -_beta_frg_clean_7(y), [0.0, 2.0],
                      [-0.2937, 0.40, -0.30, 0.5, 0.0, 0.0, -10.0], method='BDF', rtol=1e-10, atol=1e-12)
    _, s_log = run_frg_7([-0.2937, 0.40, -0.30, 0.5, 0.0, 0.0], l_max=2.0)
    assert abs((-10.0 * np.exp(s_log.y[6, -1])) - s_lin.y[6, -1]) / abs(s_lin.y[6, -1]) < 1e-6

    def bisect_m2_frg(base_5, lo, hi, n_steps=26):
        for _ in range(n_steps):
            mid = 0.5 * (lo + hi)
            tag, sol = run_frg_7([mid] + base_5, l_max=16.0)
            if tag == "SYM" or (tag == "LONG" and sol.y[0, -1] > fp_C3[0]):
                hi = mid
            else:
                lo = mid
        m2c = 0.5 * (lo + hi)
        t_lo, s_lo = run_frg_7([m2c - 1e-6] + base_5, l_max=20.0)
        t_hi, s_hi = run_frg_7([m2c + 1e-6] + base_5, l_max=20.0)
        return m2c, (t_lo, s_lo), (t_hi, s_hi)

    # Case 1: g2_0 = -0.30, xi2_0 = -10.0 (inside C~^3_2 basin -> flows to C~^3_2, xi2 -> 0)
    m2c_neg, (t1n, s1n), (t2n, _) = bisect_m2_frg([0.40, -0.30, 0.5, 0.0, 0.0], -0.35, -0.25)
    d_c3_neg = np.linalg.norm(s1n.y[:6, :].T - fp_C3[:6], axis=1)
    i_neg = int(np.argmin(d_c3_neg))
    xi2_neg_min = -10.0 * float(np.exp(s1n.y[6, i_neg]))
    assert d_c3_neg[i_neg] < 0.02 and abs(xi2_neg_min) < 1e-20 and t1n == "BROKEN" and t2n == "SYM"

    # Case 2: g2_0 = +0.05 > 0, L1=2, L2=-2, G3=0, xi2=-1 (pos-def V4,V6 crossing into C~^3_2 basin!)
    m2c_pos_in, (t1pi, s1pi), (t2pi, _) = bisect_m2_frg([0.40, +0.05, 2.0, -2.0, 0.0], -0.46, -0.38)
    d_c3_pi = np.linalg.norm(s1pi.y[:6, :].T - fp_C3[:6], axis=1)
    i_pi = int(np.argmin(d_c3_pi))
    xi2_pi_min = -1.0 * float(np.exp(s1pi.y[6, i_pi]))
    assert d_c3_pi[i_pi] < 0.02 and abs(xi2_pi_min) < 1e-20 and t1pi == "BROKEN" and t2pi == "SYM"

    # Case 3: g2_0 = +0.20 > 0, L1=0.5, L2=0, G3=0, xi2=-1 (SU(3)_V UV outside C~^3_2 basin -> g1 -> 0^-)
    m2c_pos_out, (t1po, s1po), (t2po, _) = bisect_m2_frg([0.20, +0.20, 0.5, 0.0, 0.0], -0.28, -0.20)
    d_c3_po = float(np.min(np.linalg.norm(s1po.y[:6, :].T - fp_C3[:6], axis=1)))
    assert len(s1po.t_events[3]) > 0
    l_g1z = float(s1po.t_events[3][0])
    y_g1z = s1po.y_events[3][0]
    xi2_g1z = -1.0 * float(np.exp(y_g1z[6]))
    _, min_v6_g1z = min_v4_v6(y_g1z[1], y_g1z[2], y_g1z[3], y_g1z[4], y_g1z[5], xi2_g1z)
    assert d_c3_po > 2.0 and t1po == "BLOWUP" and t2po == "SYM" and 3.5 < l_g1z < 3.9 and abs(xi2_g1z) > 2.0 and min_v6_g1z < 0.0

    # Perturbative 1-loop quartic + 1-loop xi_2 running at d=3 (eps=1; exact sign flip event at 5 u1 = u2)
    def stab_u(l, y): return y[0] + y[1]/3.0
    stab_u.terminal = True; stab_u.direction = -1
    def flip_u(l, y): return 5.0*y[0] - y[1]
    flip_u.terminal = False; flip_u.direction = -1
    sol_p1 = solve_ivp(
        lambda l, y: [y[0] - 13*y[0]**2 - 12*y[0]*y[1] - 3*y[1]**2,
                      y[1] - 6*y[0]*y[1] - 6*y[1]**2,
                      -(15*y[0] - 3*y[1])],
        [0.0, 50.0], [0.10, 0.05, 0.0], events=[stab_u, flip_u], rtol=1e-11, atol=1e-13
    )
    l_p1_end = float(sol_p1.t_events[0][0])
    l_p1_flip = float(sol_p1.t_events[1][0])
    xi_p1_min = float(np.exp(sol_p1.y_events[1][0][2]))
    xi_p1_end = float(np.exp(sol_p1.y_events[0][0][2]))
    assert 2.0 < l_p1_flip < l_p1_end < 3.8 and xi_p1_min < 0.35 and xi_p1_end > xi_p1_min

    print(f"  [OK] 2-loop SU(3)^2xP sextic beta tensor vs Wirtinger 3rd derivs: max rel err = {max_b_err:.2e}")
    print(f"  [OK] 2-loop O(18) tricritical exponents: theta_u0=11/19, theta_u4=1/19, theta_xi1=1/76, theta_xi1^(1,1)=23/38")
    print(f"  [OK] Leading 2-loop wing log exponents sigma_wing(N)=(N-26)/(5(3N+22)): Z2=-1/5, O(2)=-6/35, O(4)=-11/85, O(18)=-2/95")
    print(f"  [OK] Tricritical resultant R(y) [deg 6]: 0 real non-O(2Nf^2) rays for 3<=Nf<=17; Nf+ = {Nf_bif:.6f}")
    print(f"  [OK] Anomalous SU(3)^2 (xi_2!=0) tricritical Sylvester resultant [deg 4]: 0 real roots")
    print(f"  [OK] Unique gradient metric G > 0 (null_dim=1): spec(G) = {np.round(eigs_G, 4)}, C_abc asym = {sym_err:.2e}")
    print(f"  [OK] O(18) tricritical eig(J-I) = {np.round(eig_JmI, 6)} (rational: -14/19, -14/19, -1/19, +1)")
    print(f"  [OK] Multicritical (m2=g1=g2=0) GPR runaway along t_min=1/3: l_inst*|xi2_0/k1_0|^(19/14) = {gpr_constants[-1]:.4f}")
    print(f"  [OK] 7-coupling 3D LPA-Phi^6 FRG (a=b=0) vs 18x18 trace ({err_wet:.2e}) & Fejos 2201.07909 ({err_fejos:.2e}); Tr(A2'')={harm_err:.1e}")
    print(f"  [OK] 1-loop pert. gamma_A2: beta_xi2=(2-2eps+15 u1-3 u2)xi2 (O(18) gamma=15/13 eps); d=3 UV (0.10,0.05) flips at l={l_p1_flip:.3f},")
    print(f"       hits u1+u2/3=0 at l={l_p1_end:.3f} (xi2/xi2_0: min={xi_p1_min:.3f} -> end={xi_p1_end:.3f})")
    eigs_C3_str = ", ".join(f"{z.real:+.4f}{z.imag:+.4f}i" if abs(z.imag) > 1e-6 else f"{z.real:+.4f}" for z in eigs_C3)
    detM_str = ", ".join(f"{r:+.5f}" for r in detM_real_roots)
    schur_str = ", ".join(f"{v:+.4f}" for v in eigs_C3_schur)
    print(f"  [OK] 7-coupling FRG integer deg-6 proof (real r={real_r_frg[0]:.8f}, 0; detM=0 roots [{detM_str}] inconsistent; g1=0 => b_g1={bg1_g10:+.4f};")
    print(f"       g1=g2=0 plane unbounded below for (L2,xi2)!=(0,0)): 0 interacting real FPs with xi2!=0; 2 at xi2=0:")
    print(f"       O(18) WF (m2={fp_O18[0]:.5f}, g1={fp_O18[1]:.5f}): 2 rel dirs, omega_xi2={om_xi2_O18:+.4f} (IR-irrelevant)")
    print(f"       Fejos C~^3_2 (m2={fp_C3[0]:.5f}, g1={fp_C3[1]:.5f}, g2={fp_C3[2]:.5f}, L1={fp_C3[3]:.5f}, L2={fp_C3[4]:.5f}, G3={fp_C3[5]:.5f}):")
    print(f"       7x7 eigs = [{eigs_C3_str}] (1 rel dir, nu={-1/eigs_C3[0].real:.4f}; Schur 3x3: [{schur_str}], nu={-1/eigs_C3_schur[0]:.4f}),")
    print(f"       omega_xi2={om_xi2_C3:+.4f} (strongly IR-irrelevant), min V4={min_v4_c3:.4f}>0, min V6={min_v6_c3:.4f}>0")
    print(f"  [OK] Mass-tuned 7-coupling FRG flows (all UV pos-def V4,V6 > 0; UV-basin dichotomy):")
    print(f"       (i)   g2=-0.30, xi2=-10  (m2_c={m2c_neg:.6f}): flows to C~^3_2 (dist={d_c3_neg[i_neg]:.4f}), xi2 -> {xi2_neg_min:+.2e}")
    print(f"       (ii)  g2=+0.05, L2=-2, xi2=-1 (m2_c={m2c_pos_in:.6f}): crosses g2=0 to C~^3_2 (dist={d_c3_pi[i_pi]:.4f}), xi2 -> {xi2_pi_min:+.2e}")
    print(f"       (iii) g2=+0.20, L2=0, xi2=-1 (m2_c={m2c_pos_out:.6f}): misses C~^3_2 (dist={d_c3_po:.2f}), g1=0 at l={l_g1z:.3f} (xi2={xi2_g1z:+.3f}, min V6={min_v6_g1z:+.3f})")


# ==============================================================================
# PILLAR 2: FIT-DEPENDENT LATTICE TRICRITICAL-LOG & PHYSICAL-SPACING ANALYSIS
# ==============================================================================

STAG_MU0 = [
    (4, 2.1, 0.00343, 0.00014, 5.2363, 0.0003), (4, 2.2, 0.00579, 0.00015, 5.2238, 0.0003),
    (4, 2.4, 0.01088, 0.00019, 5.2006, 0.0004), (4, 2.6, 0.01577, 0.00023, 5.1779, 0.0005),
    (4, 2.8, 0.02106, 0.00025, 5.1568, 0.0005), (4, 3.0, 0.0264,  0.0005,  5.1368, 0.0009),
    (4, 4.0, 0.0551,  0.0007,  5.0529, 0.0013), (4, 5.0, 0.0820,  0.0008,  4.9828, 0.0015),
    (4, 6.0, 0.1078,  0.0006,  4.9234, 0.0012), (4, 7.0, 0.1308,  0.0008,  4.8692, 0.0018),
    (4, 8.0, 0.1539,  0.0011,  4.8233, 0.0024),
    (6, 3.0, 0.0025,  0.0003,  5.2126, 0.0012), (6, 3.6, 0.00910, 0.00020, 5.1396, 0.0007),
    (6, 4.0, 0.01392, 0.00016, 5.0953, 0.0005), (6, 4.4, 0.0184,  0.0004,  5.0516, 0.0012),
    (6, 5.0, 0.02614, 0.00028, 4.9931, 0.0009), (6, 6.0, 0.04012, 0.00026, 4.9081, 0.0009),
    (6, 7.0, 0.05372, 0.00027, 4.8309, 0.0009),
    (8, 5.0, 0.00608, 0.00013, 4.9828, 0.0015), (8, 6.0, 0.0125,  0.0025,  4.847,  0.015),
    (8, 7.0, 0.0175,  0.0025,  4.731,  0.014),
]

STAG_MUI = [
    (4, 1.8, 0.0023,  0.0008,  5.3162, 0.0013), (4, 1.9, 0.0032,  0.0005,  5.3007, 0.0008),
    (4, 2.0, 0.0054,  0.0006,  5.2879, 0.0011), (4, 2.1, 0.0079,  0.0006,  5.2757, 0.0011),
    (4, 2.2, 0.0098,  0.0006,  5.2628, 0.0011), (4, 2.3, 0.0126,  0.0005,  5.2517, 0.0009),
    (4, 3.6, 0.0494,  0.0011,  5.1315, 0.0020), (4, 4.0, 0.0596,  0.0010,  5.0993, 0.0018),
    (4, 4.5, 0.0731,  0.0011,  5.0635, 0.0020), (4, 5.0, 0.0872,  0.0011,  5.0324, 0.0020),
    (4, 6.0, 0.1119,  0.0012,  4.9732, 0.0023),
    (6, 3.0, 0.0021,  0.0003,  5.2292, 0.0013), (6, 3.3, 0.00433, 0.00020, 5.1877, 0.0009),
    (6, 3.6, 0.0069,  0.0003,  5.1490, 0.0013), (6, 4.0, 0.0107,  0.0003,  5.1010, 0.0014),
    (6, 4.5, 0.0151,  0.0004,  5.0425, 0.0016), (6, 5.0, 0.02082, 0.00025, 4.9913, 0.0010),
    (6, 6.0, 0.0320,  0.0004,  4.8960, 0.0014),
    (8, 4.0, 0.00164, 0.00026, 5.1122, 0.0018), (8, 4.5, 0.00309, 0.00018, 5.0367, 0.0014),
    (8, 5.0, 0.00499, 0.00017, 4.9676, 0.0012), (8, 5.5, 0.00663, 0.00017, 4.8990, 0.0012),
    (8, 6.0, 0.00879, 0.00019, 4.8359, 0.0013),
]

WILSON_NF3 = [
    (4,  0.6545, 0.0024, 0.16409, 0.00013, 3.987,  0.012),
    (6,  0.5282, 0.0012, 0.13328, 0.00023, 3.9630, 0.0063),
    (8,  0.3977, 0.0019, 0.11845, 0.00020, 3.357,  0.016),
    (10, 0.3023, 0.0017, 0.11154, 0.00026, 2.711,  0.017),
    (12, 0.2287, 0.0057, 0.1090,  0.0010,  2.099,  0.066),
]


def _odr_fit(model, dmodel_dx, x, xerr, y, yerr, p0, bounds=(-np.inf, np.inf)):
    p = np.array(p0, dtype=float)
    for _ in range(12):
        seff = np.sqrt(yerr**2 + (dmodel_dx(x, p) * xerr)**2)
        res = least_squares(lambda q: (model(x, q) - y) / seff, p, bounds=bounds,
                            ftol=1e-13, xtol=1e-13, gtol=1e-13, max_nfev=5000)
        if np.max(np.abs(res.x - p)) < 1e-11:
            p = res.x
            break
        p = res.x
    seff = np.sqrt(yerr**2 + (dmodel_dx(x, p) * xerr)**2)
    res = least_squares(lambda q: (model(x, q) - y) / seff, p, bounds=bounds,
                        ftol=1e-13, xtol=1e-13, gtol=1e-13)
    p = res.x
    chi2 = float(np.sum(res.fun**2))
    n, k = len(y), len(p)
    dof = n - k
    cov = np.linalg.inv(res.jac.T @ res.jac)
    perr = np.sqrt(np.diag(cov))
    bic = chi2 + k * np.log(n)
    aicc = chi2 + 2*k + (2*k*(k+1)/(n - k - 1) if n > k + 1 else np.nan)
    return p, perr, chi2, dof, aicc, bic


def verify_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: FIT-DEPENDENT LATTICE TRICRITICAL-LOG & PHYSICAL-SPACING ANALYSIS")
    print("=" * 78)
    SIGMA_O2 = -6.0 / 35.0
    L_zero_O2 = float(np.sqrt(abs(SIGMA_O2) * (1.0 + abs(SIGMA_O2))))
    assert abs(L_zero_O2 - 0.44812) < 1e-4

    # 2A. Staggered beta_c(am) fits: MF LO+NLO vs pure-LO O(2)-log vs LO+NLO O(2)-log
    print(f"  [Staggered beta_c(am) fits (O(2) c1^eff=0 threshold L_zero={L_zero_O2:.4f} << 1):]")
    for tag, dataset, nt, am_max, chk_tag in [
        ("2107.12739 (mu=0) Nt=4 [N=6]", STAG_MU0, 4, 0.03125, "mu0_4"),
        ("2107.12739 (mu=0) Nt=6 [N=5]", STAG_MU0, 6, 0.03125, "mu0_6"),
        ("2512.15418 (mu_i) Nt=4 [N=9]", STAG_MUI, 4, 0.08,    "mui_4"),
        ("2512.15418 (mu_i) Nt=6 [N=6]", STAG_MUI, 6, 0.03,    "mui_6"),
    ]:
        pts = [d for d in dataset if d[0] == nt and d[2] <= am_max]
        am = np.array([d[2] for d in pts]); ame = np.array([d[3] for d in pts])
        bc = np.array([d[4] for d in pts]); bce = np.array([d[5] for d in pts])
        pmf, pemf, cmf, dmf, aic_mf, _ = _odr_fit(
            lambda x, p: p[0] + p[1]*x**0.4 + p[2]*x**0.8,
            lambda x, p: 0.4*p[1]*x**(-0.6) + 0.8*p[2]*x**(-0.2),
            am, ame, bc, bce, [5.3, 0.0, -2.5]
        )
        m0_lo = float(np.max(am)) * 1.001
        pl, pel, cl, dl, aic_l, _ = _odr_fit(
            lambda x, p: p[0] + p[1]*(x**0.4)*(np.log(p[2]/x)**SIGMA_O2),
            lambda x, p: p[1]*(x**(-0.6))*(np.log(p[2]/x)**SIGMA_O2)*(0.4 - SIGMA_O2/np.log(p[2]/x)),
            am, ame, bc, bce, [5.3, -1.0, m0_lo*1.5],
            bounds=([4.5, -50.0, m0_lo], [6.0, 0.0, 100.0])
        )
        L_min = float(np.log(pl[2] / np.max(am)))
        _, _, cl1, dl1, _, _ = _odr_fit(
            lambda x, p: p[0] + p[1]*(x**0.4)*(np.log(1.0/x)**SIGMA_O2),
            lambda x, p: p[1]*(x**(-0.6))*(np.log(1.0/x)**SIGMA_O2)*(0.4 - SIGMA_O2/np.log(1.0/x)),
            am, ame, bc, bce, [5.3, -1.0]
        )
        pln, peln, cln, dln, aic_ln, _ = _odr_fit(
            lambda x, p: p[0] + p[1]*(x**0.4)*(np.log(1.0/x)**SIGMA_O2) + p[2]*(x**0.8)*(np.log(1.0/x)**(-0.2)),
            lambda x, p: p[1]*(x**(-0.6))*(np.log(1.0/x)**SIGMA_O2)*(0.4 - SIGMA_O2/np.log(1.0/x))
                         + p[2]*(x**(-0.2))*(np.log(1.0/x)**(-0.2))*(0.8 + 0.2/np.log(1.0/x)),
            am, ame, bc, bce, [5.3, 0.0, -2.5]
        )
        if chk_tag == "mu0_4":
            assert abs(pmf[0] - 5.2571) < 5e-4 and abs(cmf/dmf - 0.399) < 0.01
            assert abs(cl/dl - 2.260) < 0.02 and L_min < 0.5  # Pure-LO log FAILS vs MF!
        if chk_tag == "mui_4":
            assert abs(cmf/dmf - 0.487) < 0.01 and abs(cl/dl - 0.430) < 0.01 and L_min < 0.55
        print(f"    {tag}: MF LO+NLO beta_tr={pmf[0]:.4f}({pemf[0]:.4f}), chi2/dof={cmf/dmf:.3f} (AICc={aic_mf:.2f}) | "
              f"Pure-LO log(free m0): {cl/dl:.3f} (AICc={aic_l:.2f}, L_min={L_min:.3f}) | "
              f"Pure-LO(m0=1): {cl1/dl1:.3f} | LO+NLO log(m0=1): {cln/dln:.3f} (A1={pln[1]:+.3f}({peln[1]:.3f}))")

    # 2B. Fixed-Nf aT_c(am) 3-point LO sensitivity checks (dof=1, fixed m0=1)
    print("  [Staggered fixed-Nf aT_c(am) 3-point LO fits (Nt=4,6,8, dof=1, m0=1): MF vs O(2)-log]")
    for dataset, tag, nfl in [(STAG_MUI, "2512.15418 (mu_i)", [4.0, 5.0, 6.0]),
                              (STAG_MU0, "2107.12739 (mu=0)", [5.0, 6.0, 7.0])]:
        for nfv in nfl:
            pts = sorted([d for d in dataset if abs(d[1] - nfv) < 1e-9], key=lambda d: d[0])
            aT = np.array([1.0/d[0] for d in pts])
            amv = np.array([d[2] for d in pts]); amve = np.array([d[3] for d in pts])
            y25 = amv**0.4; y25e = 0.4 * amv**(-0.6) * amve
            pm, pem, cm, _, _, _ = _odr_fit(lambda x, p: p[1]*(x-p[0]), lambda x, p: np.full_like(x, p[1]),
                                            aT, np.zeros_like(aT), y25, y25e, [0.05, 2.0])
            L = np.log(1.0 / amv)
            yl = (amv**0.4) * (L**SIGMA_O2)
            yle = np.abs((amv**(-0.6))*(L**SIGMA_O2)*(0.4 - SIGMA_O2/L)) * amve
            pl, pel, cl, _, _, _ = _odr_fit(lambda x, p: p[1]*(x-p[0]), lambda x, p: np.full_like(x, p[1]),
                                            aT, np.zeros_like(aT), yl, yle, [0.06, 2.0])
            assert cl < cm
            print(f"    {tag} Nf={nfv:.0f}: MF aT_tr={pm[0]:+.4f}({pem[0]:.4f}) [chi2={cm:6.2f}]  ->  O(2)-LOG aT_tr={pl[0]:+.4f}({pel[0]:.4f}) [chi2={cl:6.2f}]")

    # 2C. Wilson-clover Nf=3 (2001.04398): full ansatz comparison in physical a/sqrt(t0)
    nts = np.array([d[0] for d in WILSON_NF3], dtype=float)
    t0m = np.array([d[1] for d in WILSON_NF3]); t0me = np.array([d[2] for d in WILSON_NF3])
    t0T = np.array([d[3] for d in WILSON_NF3]); t0Te = np.array([d[4] for d in WILSON_NF3])
    moT = np.array([d[5] for d in WILSON_NF3]); moTe = np.array([d[6] for d in WILSON_NF3])
    a_phys = 1.0 / (nts * t0T); a_physe = a_phys * (t0Te / t0T)
    scale = 1347.0; scale_err = 30.0

    # Reproduce Kuramashi 1/Nt^2 rejection on Nt=8..12
    pk, _, ck, dk, _, _ = _odr_fit(lambda x, p: p[0]+p[1]*x**2, lambda x, p: 2*p[1]*x,
                                   1.0/nts[2:], np.zeros(3), t0m[2:], t0me[2:], [0.12, 15.0])
    assert abs(pk[0] - 0.1242) < 5e-4 and ck / dk > 11.0

    # Four competing 2-parameter fits on Nt=8..12 in identical a/sqrt(t0) variable (dof=1)
    x8, xe8, y8, ye8 = a_phys[2:], a_physe[2:], t0m[2:], t0me[2:]
    pa2, pea2, ca2, da2, _, bica2 = _odr_fit(lambda a, p: p[0]+p[1]*a**2, lambda a, p: 2*p[1]*a,
                                             x8, xe8, y8, ye8, [0.05, 0.3])
    m_a2 = pa2[0]*scale; me_a2 = np.hypot(pea2[0]*scale, abs(pa2[0])*scale_err)

    pa1, pea1, ca1, da1, _, bica1 = _odr_fit(lambda a, p: p[0]+p[1]*a, lambda a, p: np.full_like(a, p[1]),
                                             x8, xe8, y8, ye8, [-0.2, 0.6])
    m_a1 = pa1[0]*scale; me_a1 = np.hypot(pea1[0]*scale, abs(pa1[0])*scale_err)
    assert ca1/da1 < 0.55 and m_a1 < -250.0  # Linear-in-a works equally well with negative intercept!

    ptmf, petmf, ctmf, dtmf, _, bictmf = _odr_fit(
        lambda a, p: p[1]*np.maximum(a-p[0], 1e-12)**1.25,
        lambda a, p: 1.25*p[1]*np.maximum(a-p[0], 1e-12)**0.25,
        x8, xe8, y8, ye8, [0.25, 0.5], bounds=([0.0, 0.01], [0.7, 10.0])
    )
    M0 = np.pi
    def pylog(a_arr, p):
        out = np.zeros_like(a_arr)
        for i, av in enumerate(a_arr):
            rhs = p[1]*(av - p[0])
            out[i] = brentq(lambda yv: (yv**0.8)*(np.log(M0/yv)**(-0.2)) - rhs, 1e-10, M0*0.999) if rhs > 0 else 0.0
        return out
    def dpylog(a_arr, p):
        yv = pylog(a_arr, p); L = np.log(M0/yv)
        return p[1] / ((yv**(-0.2))*(L**(-0.2))*(0.8 + 0.2/L))
    ptlg, petlg, ctlg, dtlg, _, bictlg = _odr_fit(
        pylog, dpylog, x8, xe8, y8, ye8, [0.3, 0.6], bounds=([0.0, 0.01], [0.7, 10.0])
    )

    # Nt=6..12 quadratic O(a)+O(a^2) in a/sqrt(t0)
    x6, xe6, y6, ye6 = a_phys[1:], a_physe[1:], t0m[1:], t0me[1:]
    p6_12, pe6_12, c6_12, d6_12, _, bic6_12 = _odr_fit(
        lambda a, p: p[0] + p[1]*a + p[2]*a**2, lambda a, p: p[1] + 2*p[2]*a,
        x6, xe6, y6, ye6, [-0.1, 0.6, -0.1]
    )
    m6_12 = p6_12[0]*scale; me6_12 = np.hypot(pe6_12[0]*scale, abs(p6_12[0])*scale_err)

    # Wilson aT_c(a m_PS) Z2 log-corrected LO fit on [8,12]
    aTw = 1.0 / nts; amPS = moT / nts; amPSe = moTe / nts
    y45 = amPS**0.8; y45e = 0.8 * amPS**(-0.2) * amPSe
    pw_mf, _, cw_mf, dw_mf, _, _ = _odr_fit(lambda x, p: p[1]*(x-p[0]), lambda x, p: np.full_like(x, p[1]),
                                            aTw[2:], np.zeros(3), y45[2:], y45e[2:], [0.04, 6.0])
    Lw = np.log(np.pi / amPS[2:])
    ywl = (amPS[2:]**0.8) * (Lw**(-0.2))
    ywle = np.abs((amPS[2:]**(-0.2))*(Lw**(-0.2))*(0.8 + 0.2/Lw)) * amPSe[2:]
    pw_lg, _, cw_lg, dw_lg, _, _ = _odr_fit(lambda x, p: p[1]*(x-p[0]), lambda x, p: np.full_like(x, p[1]),
                                            aTw[2:], np.zeros(3), ywl, ywle, [0.045, 5.0])
    assert abs(pw_mf[0] - 0.04071) < 2e-4 and cw_lg < 0.01

    # Extrapolate sqrt(t0)*T_E to Nt=16 -> predictions for all four ansatze
    wT = 1.0 / t0Te[2:]**2
    XT = np.vstack([np.ones(3), 1.0 / nts[2:]**2]).T
    pT = np.linalg.solve(XT.T @ (wT[:, None]*XT), XT.T @ (wT*t0T[2:]))
    t0T_16 = float(pT[0] + pT[1] / 256.0)
    a_16 = 1.0 / (16.0 * t0T_16)
    m16_a2 = (pa2[0] + pa2[1]*a_16**2) * scale
    m16_a1 = (pa1[0] + pa1[1]*a_16) * scale
    m16_mf = (ptmf[1]*(a_16 - ptmf[0])**1.25) * scale
    m16_lg = pylog(np.array([a_16]), ptlg)[0] * scale

    print(f"  [OK] Wilson Nt=8..12 in 1/Nt^2: sqrt(t0)m0={pk[0]:.4f}, chi2/dof={ck/dk:.2f} (published 12.07) vs physical a/sqrt(t0) (n=3, dof=1):")
    print(f"       -> Pure O(a^2):   sqrt(t0)m={pa2[0]:+.4f}({pea2[0]:.4f}) => m_cont = {m_a2:+.1f} +/- {me_a2:.1f} MeV (chi2/dof={ca2/da2:.3f}, BIC={bica2:.2f})")
    print(f"       -> Linear O(a):   sqrt(t0)m={pa1[0]:+.4f}({pea1[0]:.4f}) => m_cont = {m_a1:+.1f} +/- {me_a1:.1f} MeV (chi2/dof={ca1/da1:.3f}, BIC={bica1:.2f}) [negative!]")
    print(f"       -> Tric MF LO:    a_tr   = {ptmf[0]*0.1465:.4f} fm (chi2/dof={ctmf/dtmf:.3f}, BIC={bictmf:.2f})")
    print(f"       -> Tric Z2-LOG:   a_tr   = {ptlg[0]*0.1465:.4f} fm (chi2/dof={ctlg/dtlg:.3f}, BIC={bictlg:.2f})")
    print(f"       -> Nt=6..12 O(a)+O(a^2): m_cont = {m6_12:+.1f} +/- {me6_12:.1f} MeV (chi2/dof={c6_12/d6_12:.3f}, BIC={bic6_12:.2f})")
    print(f"  [OK] Wilson aT(a m_PS) [8..12] LO: MF aT_tr={pw_mf[0]:.5f} (chi2/dof={cw_mf/dw_mf:.3f}) -> Z2-LOG aT_tr={pw_lg[0]:.5f} (chi2/dof={cw_lg/dw_lg:.4f})")
    print(f"  [OK] Wilson Nt=16 predictions (sqrt(t0)T_E={t0T_16:.5f}, a={a_16*0.1465:.4f} fm): O(a^2)={m16_a2:.1f} | Tric-MF={m16_mf:.1f} | Tric-LOG={m16_lg:.1f} | O(a)={m16_a1:.1f} MeV")


# ==============================================================================
# PILLAR 3: 6-LOOP COMPLEX-CFT WALKING (xi_1=0) vs CUBIC-ANOMALY ESTIMATES
# Exact 6-loop MS-bar RG functions for U(Nf)xU(Nf) from 2104.12195
# ==============================================================================

RG6_NF = {
    2: {
        'beta1fun': {(0,2): 3.0, (1,1): 8.0, (2,0): 8.0, (0,3): -12.0, (1,2): -30.5, (2,1): -44.0, (3,0): -28.5, (0,4): 132.51123135166048, (1,3): 533.0961940549817, (2,2): 822.1947668255998, (3,1): 718.2949254066419, (4,0): 306.2912919938422, (0,5): -1997.0307061117612, (1,4): -10224.520275845558, (2,3): -20997.152389861712, (3,2): -23334.092359576363, (4,1): -15507.996009966177, (5,0): -5044.061065982097, (0,6): 38619.85015197958, (1,5): 235816.17463256815, (2,4): 604328.6995715648, (3,3): 852667.3350030117, (4,2): 733500.9024137773, (5,1): 388630.92562121054, (6,0): 101576.07452225736, (0,7): -859982.0098670151, (1,6): -6102281.020003147, (2,5): -18660139.562868975, (3,4): -32313098.503498577, (4,3): -34974264.294368416, (5,2): -24530633.94954162, (6,1): -10800951.119787296, (7,0): -2358049.339593356},
        'beta2fun': {(0,2): 4.0, (1,1): 6.0, (0,3): -13.5, (1,2): -44.0, (2,1): -30.5, (0,4): 130.0240485137454, (1,3): 518.294925406642, (2,2): 708.9423881099632, (3,1): 327.2965112170664, (0,5): -2080.069283776065, (1,4): -10242.321157661878, (2,3): -19518.666040789936, (3,2): -17130.718141695004, (4,1): -5835.310317452765, (0,6): 39725.53946746994, (1,5): 235834.27450757907, (2,4): 569246.3949892661, (3,3): 707556.7553329966, (4,2): 457643.3091671368, (5,1): 123667.79010703106, (0,7): -876400.2636482643, (1,6): -6099532.602219276, (2,5): -17853180.99347947, (3,4): -28404421.532560974, (4,3): -26204997.8514322, (5,2): -13431424.075330373, (6,1): -3005156.4774193745},
        'phiRG': {(0,2): 1.25, (1,1): 2.0, (2,0): 1.25, (0,3): -2.0, (1,2): -5.8125, (2,1): -6.0, (3,0): -2.5, (0,4): 16.875, (1,3): 67.5, (2,2): 88.59375, (3,1): 56.25, (4,0): 17.578125, (0,5): -206.95769920753563, (1,4): -1037.634945185644, (2,3): -2029.7242238827018, (3,2): -2001.6279647278186, (4,1): -1066.8753255560418, (5,0): -266.71883138901046, (0,6): 2879.5465346358587, (1,5): 17285.779403478205, (2,4): 42777.01639727506, (3,3): 56295.91795905182, (4,2): 42669.806276493175, (5,1): 18586.908449018556, (6,0): 3872.272593545531},
        'mRG': {(0,1): -8.0, (1,0): -10.0, (0,2): 12.5, (1,1): 20.0, (2,0): 12.5, (0,3): -115.5, (1,2): -335.25, (2,1): -346.5, (3,0): -144.375, (0,4): 1312.546007252716, (1,3): 5213.728840433391, (2,2): 7686.859116282857, (3,1): 5440.14718002961, (4,0): 1700.0459937592532, (0,5): -19212.842783793018, (1,4): -95599.3107303501, (2,3): -189993.71022979319, (3,2): -193170.15531327078, (4,1): -105588.76514609068, (5,0): -26397.191286522673, (0,6): 331655.71130062034, (1,5): 1981938.0643224171, (2,4): 4935551.336575201, (3,3): 6625675.972095451, (4,2): 5163932.477573062, (5,1): 2299087.7367977425, (6,0): 478976.611832863},
    },
    3: {
        'beta1fun': {(0,2): 3.0, (1,1): 12.0, (2,0): 13.0, (0,3): -18.0, (1,2): -43.0, (2,1): -66.0, (3,0): -51.0, (0,4): 228.8854384464483, (1,3): 912.1442910824725, (2,2): 1464.4423881099633, (3,1): 1373.6923881099628, (4,0): 674.5705597308116, (0,5): -3824.7170517257464, (1,4): -20299.567922576498, (2,3): -41445.059984382606, (3,2): -48235.05880213414, (4,1): -35618.359782985426, (5,0): -13800.298017788607, (0,6): 84612.51369213474, (1,5): 528219.5518695501, (2,4): 1368669.0434002106, (3,3): 1982740.6647271754, (4,2): 1834439.836435078, (5,1): 1102739.6670947978, (6,0): 347356.3233960817, (0,7): -2142589.1189963305, (1,6): -15467607.084126333, (2,5): -47832516.423531204, (3,4): -84517521.30855124, (4,3): -95907834.75931971, (5,2): -73682671.65364952, (6,1): -37383362.45271072, (7,0): -9925682.24407518},
        'beta2fun': {(0,2): 6.0, (1,1): 6.0, (0,3): -21.0, (1,2): -66.0, (2,1): -43.0, (0,4): 219.4110727706181, (1,3): 890.0417537857934, (2,2): 997.7885821649447, (3,1): 408.79492540664194, (0,5): -4116.5454235518, (1,4): -19914.849910006276, (2,3): -35987.521718404096, (3,2): -28951.52766911759, (4,1): -9637.557117300652, (0,6): 89071.88879050023, (1,5): 526208.9995908053, (2,4): 1229564.1285448822, (3,3): 1453279.7169873293, (4,2): 897463.1670023461, (5,1): 246238.4952184935, (0,7): -2219040.6301513426, (1,6): -15432227.627176974, (2,5): -44204895.6559343, (3,4): -68019388.95661932, (4,3): -60717808.17576872, (5,2): -30704902.845338114, (6,1): -7174171.620675057},
        'phiRG': {(0,2): 2.5, (1,1): 3.0, (2,0): 2.5, (0,3): -4.875, (1,2): -12.375, (2,1): -14.625, (3,0): -8.125, (0,4): 39.53125, (1,3): 166.875, (2,2): 147.1875, (3,1): 46.875, (4,0): 19.53125, (0,5): -611.2749061930399, (1,4): -3124.574974816106, (2,3): -5687.6528678754175, (3,2): -5395.2789156988565, (4,1): -3164.899903931989, (5,0): -1054.9666346439967, (0,6): 9836.215327350072, (1,5): 59170.39568508385, (2,4): 143900.2675465988, (3,3): 183688.6126243107, (4,2): 140937.8596570961, (5,1): 69794.82460491417, (6,0): 19387.451279142828},
        'mRG': {(0,1): -12.0, (1,0): -20.0, (0,2): 25.0, (1,1): 30.0, (2,0): 25.0, (0,3): -285.75, (1,2): -732.75, (2,1): -857.25, (3,0): -476.25, (0,4): 3765.6830205170886, (1,3): 14612.612949032777, (2,2): 21254.244418331415, (3,1): 17027.741904725768, (4,0): 7094.892460302403, (0,5): -63889.832871296494, (1,4): -316499.39910729195, (2,3): -616128.0075595046, (3,2): -655253.7207958798, (4,1): -421878.7669339699, (5,0): -140626.25564465666, (0,6): 1288144.92170412, (1,5): 7655507.252359884, (2,4): 18924030.443241127, (3,3): 25884051.931882743, (4,2): 21906719.750729144, (5,1): 11700088.229298912, (6,0): 3250024.508138587},
    },
    4: {
        'beta1fun': {(0,2): 3.0, (1,1): 16.0, (2,0): 20.0, (0,3): -24.0, (1,2): -60.5, (2,1): -88.0, (3,0): -82.5, (0,4): 363.8093283791512, (1,3): 1426.1923881099633, (2,2): 2379.3390579080724, (3,1): 2384.589850813283, (4,0): 1363.411534562569, (0,5): -6647.408588409456, (1,4): -36091.72786276041, (2,3): -74128.27413894993, (3,2): -88754.76857606211, (4,1): -70984.03583603297, (5,0): -32937.97230748085, (0,6): 163090.07584604653, (1,5): 1048124.0762549547, (2,4): 2731801.1007236755, (3,3): 4089730.546831354, (4,2): 4028839.5623136843, (5,1): 2700970.509433087, (6,0): 1030674.25554762, (0,7): -4625732.145461847, (1,6): -34078325.049762845, (2,5): -106701000.65021002, (3,4): -193297148.47794986, (4,3): -230738568.14181152, (5,2): -191771482.29065883, (6,1): -110291465.13809994, (7,0): -35710556.90884553},
        'beta2fun': {(0,2): 8.0, (1,1): 6.0, (0,3): -31.5, (1,2): -88.0, (2,1): -60.5, (0,4): 338.0480970274908, (1,3): 1410.4873135166051, (2,2): 1207.8847762199264, (3,1): 386.39270527204786, (0,5): -7260.26906795253, (1,4): -35049.02047056683, (2,3): -57565.51041767728, (3,2): -42163.85766927569, (4,1): -13848.78538583422, (0,6): 176302.12875868278, (1,5): 1035121.0887443427, (2,4): 2336456.7228828436, (3,3): 2603532.176464157, (4,2): 1545428.4855946288, (5,1): 444483.2007404091, (0,7): -4874264.086908769, (1,6): -33907242.0944542, (2,5): -94806447.26507993, (3,4): -140541693.9161409, (4,3): -121620051.66740102, (5,2): -61608455.225955285, (6,1): -15604534.94345638},
        'phiRG': {(0,2): 4.25, (1,1): 4.0, (2,0): 4.25, (0,3): -10.0, (1,2): -21.5625, (2,1): -30.0, (3,0): -21.25, (0,4): 77.8125, (1,3): 345.0, (2,2): 150.46875, (3,1): -217.5, (4,0): -115.546875, (0,5): -1439.5981420366277, (1,4): -7633.838387602827, (2,3): -12403.343010733552, (3,2): -10640.607323914392, (4,1): -6172.823089774063, (5,0): -2623.4498131539776, (0,6): 26343.05732089905, (1,5): 160299.0850217165, (2,4): 378974.72164936835, (3,3): 474571.6075831932, (4,2): 363624.192014503, (5,1): 192039.3285932626, (6,0): 68013.92887678047},
        'mRG': {(0,1): -16.0, (1,0): -34.0, (0,2): 42.5, (1,1): 40.0, (2,0): 42.5, (0,3): -591.0, (1,2): -1320.75, (2,1): -1773.0, (3,0): -1255.875, (0,4): 8887.168073847824, (1,3): 32754.138444768145, (2,2): 48612.58526225096, (3,1): 44075.05542457903, (4,0): 23414.873194307613, (0,5): -168758.30463711332, (1,4): -828100.2763665369, (2,3): -1580847.1659642884, (3,2): -1774972.7771727908, (4,1): -1329405.9662835076, (5,0): -564997.5356704908, (0,6): 3861795.744037429, (1,5): 22884711.986634415, (2,4): 55942553.0249244, (3,3): 79051332.52084897, (4,2): 73218563.70439845, (5,1): 46015937.49548334, (6,0): 16297311.19631702},
    },
}


def _ps_mul(a, b, K):
    c = np.zeros(K + 1, dtype=np.complex128)
    for i in range(min(K + 1, len(a))):
        if a[i] == 0:
            continue
        for j in range(min(K + 1 - i, len(b))):
            c[i + j] += a[i] * b[j]
    return c


def _ps_eval(poly_d, g1_s, g2_s, K):
    res = np.zeros(K + 1, dtype=np.complex128)
    e0 = np.zeros(K + 1, dtype=np.complex128); e0[0] = 1.0
    p1 = {0: e0}; p2 = {0: e0}
    for d in range(1, 8):
        p1[d] = _ps_mul(p1[d - 1], g1_s, K)
        p2[d] = _ps_mul(p2[d - 1], g2_s, K)
    for (a1, a2), coeff in poly_d.items():
        res += coeff * _ps_mul(p1[a1], p2[a2], K)
    return res


def _ps_deriv(poly_d, var):
    out = {}
    for (a1, a2), coeff in poly_d.items():
        if var == 1 and a1 > 0:
            out[(a1 - 1, a2)] = out.get((a1 - 1, a2), 0.0) + a1 * coeff
        elif var == 2 and a2 > 0:
            out[(a1, a2 - 1)] = out.get((a1, a2 - 1), 0.0) + a2 * coeff
    return out


def _pade_eval(c, L, M, x=1.0):
    if M == 0:
        return sum(c[k] * x**k for k in range(L + 1)), False
    A = np.zeros((M, M), dtype=np.complex128)
    rhs = np.zeros(M, dtype=np.complex128)
    for i in range(M):
        rhs[i] = -c[L + 1 + i]
        for j in range(M):
            idx = L + i - j
            A[i, j] = c[idx] if idx >= 0 else 0.0
    q = np.linalg.solve(A, rhs)
    Q = np.concatenate([[1.0], q])
    P = np.array([sum(Q[j] * c[k - j] for j in range(min(k, M) + 1)) for k in range(L + 1)], dtype=np.complex128)
    roots = np.roots(Q[::-1])
    bad = any((abs(r.imag) < 1e-5 and 0.0 <= r.real <= 1.2) for r in roots)
    return sum(P[k] * x**k for k in range(L + 1)) / sum(Q[k] * x**k for k in range(M + 1)), bad


def _pbl_complex(c, L, M, b=1.0, x=1.0):
    N = L + M
    cb = np.array([c[k] / gamma_fn(k + b + 1.0) for k in range(N + 1)], dtype=np.complex128)
    A = np.zeros((M, M), dtype=np.complex128)
    rhs = np.zeros(M, dtype=np.complex128)
    for i in range(M):
        rhs[i] = -cb[L + 1 + i]
        for j in range(M):
            idx = L + i - j
            A[i, j] = cb[idx] if idx >= 0 else 0.0
    q = np.linalg.solve(A, rhs)
    Q = np.concatenate([[1.0], q])
    P = np.array([sum(Q[j] * cb[k - j] for j in range(min(k, M) + 1)) for k in range(L + 1)], dtype=np.complex128)
    roots = np.roots(Q[::-1])
    if any(abs(r.imag) < 0.05 and r.real > 0 for r in roots):
        return np.nan, True
    def val_t(t):
        zt = t * x
        return (t**b) * np.exp(-t) * (sum(P[k]*zt**k for k in range(L+1)) / sum(Q[k]*zt**k for k in range(M+1)))
    vr, _ = quad(lambda t: val_t(t).real, 0.0, np.inf, limit=200)
    vi, _ = quad(lambda t: val_t(t).imag, 0.0, np.inf, limit=200)
    return complex(vr, vi), False


def verify_pillar3():
    print("\n" + "=" * 78)
    print("PILLAR 3: 6-LOOP COMPLEX-CFT WALKING (xi_1=0) & CUBIC-ANOMALY ESTIMATES")
    print("=" * 78)

    assert abs(RG6_NF[3]['phiRG'][(2, 0)] / 13.0**2 - 20.0 / (2.0 * 26.0**2)) < 1e-14
    assert abs(RG6_NF[3]['mRG'][(1, 0)] / 13.0 - (-20.0 / 13.0)) < 1e-14

    K = 6
    print("  [6-loop complex-CFT walking eigenvalue omega_walk = Delta_walk - 3 (Pade & PBL)]")
    for Nf in [2, 3, 4]:
        b1, b2 = RG6_NF[Nf]['beta1fun'], RG6_NF[Nf]['beta2fun']
        gp = RG6_NF[Nf]['phiRG']
        a20, a11, a02 = b1[(2, 0)], b1[(1, 1)], b1[(0, 2)]
        c11, c02 = b2[(1, 1)], b2[(0, 2)]
        Aq = a20*c02**2 - a11*c11*c02 + a02*c11**2
        Bq = c11*c02 - 2.0*a20*c02 + a11*c11
        Cq = a20 - c11
        g2_1 = (-Bq + np.sqrt(complex(Bq**2 - 4.0*Aq*Cq))) / (2.0*Aq)
        g1_1 = (1.0 - c02*g2_1) / c11

        g1_s = np.zeros(K + 1, dtype=np.complex128); g1_s[1] = g1_1
        g2_s = np.zeros(K + 1, dtype=np.complex128); g2_s[1] = g2_1
        J1 = np.array([[-1.0 + 2*a20*g1_1 + a11*g2_1, a11*g1_1 + 2*a02*g2_1],
                       [c11*g2_1, -1.0 + c11*g1_1 + 2*c02*g2_1]], dtype=np.complex128)
        for k in range(2, K + 1):
            v1 = _ps_eval(b1, g1_s, g2_s, k + 1)
            v2 = _ps_eval(b2, g1_s, g2_s, k + 1)
            sol = np.linalg.solve(J1, -np.array([v1[k + 1], v2[k + 1]], dtype=np.complex128))
            g1_s[k], g2_s[k] = sol[0], sol[1]

        chk1 = _ps_eval(b1, g1_s, g2_s, K + 1) - np.concatenate([[0], g1_s])
        chk2 = _ps_eval(b2, g1_s, g2_s, K + 1) - np.concatenate([[0], g2_s])
        assert np.max(np.abs(chk1)) < 1e-11 and np.max(np.abs(chk2)) < 1e-11

        M11 = _ps_eval(_ps_deriv(b1, 1), g1_s, g2_s, K); M11[1] -= 1.0
        M12 = _ps_eval(_ps_deriv(b1, 2), g1_s, g2_s, K)
        M21 = _ps_eval(_ps_deriv(b2, 1), g1_s, g2_s, K)
        M22 = _ps_eval(_ps_deriv(b2, 2), g1_s, g2_s, K); M22[1] -= 1.0
        tr1 = (M11 + M22)[1:K + 1]
        det2 = (_ps_mul(M11, M22, K + 1) - _ps_mul(M12, M21, K + 1))[2:K + 2]
        S = _ps_mul(tr1, tr1, K - 1) - 4.0 * det2
        sq = np.zeros(K, dtype=np.complex128); sq[0] = np.sqrt(S[0])
        for k in range(1, K):
            sq[k] = (S[k] - sum(sq[j]*sq[k - j] for j in range(1, k))) / (2.0 * sq[0])
        omA = np.zeros(K + 1, dtype=np.complex128); omA[1:] = 0.5 * (tr1 + sq)
        omB = np.zeros(K + 1, dtype=np.complex128); omB[1:] = 0.5 * (tr1 - sq)
        om_walk = omB if abs(omA[1] - 1.0) < abs(omB[1] - 1.0) else omA
        if om_walk[1].imag < 0:
            om_walk = np.conj(om_walk)
            g1_s = np.conj(g1_s); g2_s = np.conj(g2_s)
        eta_s = _ps_eval(gp, g1_s, g2_s, K)

        p32, bad_p32 = _pade_eval(om_walk[1:], 3, 2)
        p23, bad_p23 = _pade_eval(om_walk[1:], 2, 3)
        b32, bad_b32 = _pbl_complex(om_walk[1:], 3, 2, b=1.0)
        b23, bad_b23 = _pbl_complex(om_walk[1:], 2, 3, b=1.0)
        assert not (bad_p32 or bad_p23 or bad_b32 or bad_b23)
        if Nf == 3:
            assert abs(om_walk[1] - (1.0 + 2.0j/np.sqrt(3.0))) < 1e-13
            # Full spread over pole-free Pade + PBL(b=0..5), including 6-loop diagonal [2/2] for eta
            all_om = [p32, p23]
            ep22, bad_ep22 = _pade_eval(eta_s[2:], 2, 2)
            ep21, bad_ep21 = _pade_eval(eta_s[2:], 2, 1)
            ep12, bad_ep12 = _pade_eval(eta_s[2:], 1, 2)
            assert not (bad_ep22 or bad_ep21 or bad_ep12)
            eta_6diag = [ep22.real]
            all_eta = [ep22.real, ep21.real, ep12.real]
            for bv in [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]:
                v1, f1 = _pbl_complex(om_walk[1:], 3, 2, b=bv)
                v2, f2 = _pbl_complex(om_walk[1:], 2, 3, b=bv)
                if not f1: all_om.append(v1)
                if not f2: all_om.append(v2)
                e22, ef22 = _pbl_complex(eta_s[2:], 2, 2, b=bv)
                e21, ef21 = _pbl_complex(eta_s[2:], 2, 1, b=bv)
                e12, ef12 = _pbl_complex(eta_s[2:], 1, 2, b=bv)
                if not ef22:
                    eta_6diag.append(e22.real)
                    all_eta.append(e22.real)
                if not ef21: all_eta.append(e21.real)
                if not ef12: all_eta.append(e12.real)
            re_mid = 0.5*(min(z.real for z in all_om) + max(z.real for z in all_om))
            re_err = 0.5*(max(z.real for z in all_om) - min(z.real for z in all_om))
            im_mid = 0.5*(min(z.imag for z in all_om) + max(z.imag for z in all_om))
            im_err = 0.5*(max(z.imag for z in all_om) - min(z.imag for z in all_om))
            eta6_mid = 0.5*(min(eta_6diag) + max(eta_6diag))
            eta6_err = 0.5*(max(eta_6diag) - min(eta_6diag))
            eta_mid = 0.5*(min(all_eta) + max(all_eta))
            eta_err = 0.5*(max(all_eta) - min(all_eta))
            xi_asym_lo = np.exp(2.0 * np.pi / max(z.imag for z in all_om))
            xi_asym_hi = np.exp(2.0 * np.pi / min(z.imag for z in all_om))
        xi_b32 = np.exp(2.0 * np.pi / abs(b32.imag))
        xi_b23 = np.exp(2.0 * np.pi / abs(b23.imag))
        print(f"    Nf={Nf}: 1-loop={om_walk[1].real:.4f}+{om_walk[1].imag:.4f}i | "
              f"Pade[3/2]={p32.real:+.3f}{p32.imag:+.3f}i, [2/3]={p23.real:+.3f}{p23.imag:+.3f}i | "
              f"PBL(b=1) [3/2]={b32.real:+.3f}{b32.imag:+.3f}i (xi/xi0={xi_b32:.1e}), "
              f"[2/3]={b23.real:+.3f}{b23.imag:+.3f}i (xi/xi0={xi_b23:.1e})")

    # Direct 1-loop real-coupling RG walking time for Nf=3
    def stab_ev(l, y): return y[0] + y[1] / 3.0
    stab_ev.terminal = True; stab_ev.direction = -1
    sol_uv = solve_ivp(lambda l, y: [y[0] - 13*y[0]**2 - 12*y[0]*y[1] - 3*y[1]**2,
                                     y[1] - 6*y[0]*y[1] - 6*y[1]**2],
                       [0, 100], [0.1, 0.05], events=stab_ev, rtol=1e-11, atol=1e-13)
    xi_1l_uv = np.exp(sol_uv.t_events[0][0])
    assert 35.0 < xi_1l_uv < 45.0

    # Exact cubic-anomaly Landau & Z2 CEP identities + model-dependent lattice-bound inversion estimates
    f_pi = 92.4
    xi1_vac = 4807.84  # Resch-Rennecke-Schaefer (1712.07961) Table I
    lam_t = 12.0
    c3_t = xi1_vac / (3.0 * np.sqrt(6.0))
    phi_star = 2.0 * c3_t / lam_t
    r_1st = 2.0 * c3_t**2 / lam_t
    sigma_num, _ = quad(lambda p: np.sqrt(max(0.0, 2.0*(0.5*r_1st*p**2 - c3_t*p**3 + 0.25*lam_t*p**4))), 0.0, phi_star)
    sigma_ex = xi1_vac**3 / (243.0 * np.sqrt(3.0) * lam_t**2.5)
    assert abs(sigma_num - sigma_ex) / sigma_ex < 1e-12

    y_h = 0.5 * (5.0 - eta_mid)
    mpi_walk_lo = 600.0 * (xi_asym_hi**(-y_h / 2.0))
    mpi_walk_hi = 800.0 * (xi_1l_uv**(-y_h / 2.0))
    print(f"  [OK] Nf=3 Pade+PBL(b=0..5) spread: omega_walk = ({re_mid:.2f}+/-{re_err:.2f}) +/- i({im_mid:.2f}+/-{im_err:.2f}),")
    print(f"       Re(eta) = {eta6_mid:.4f}+/-{eta6_err:.4f} (6L [2/2]; 5+6L spread {eta_mid:.3f}+/-{eta_err:.3f}, y_h={y_h:.3f}), asym xi/xi0 = {xi_asym_lo:.1e}..{xi_asym_hi:.1e}, 1-loop UV ODE = {xi_1l_uv:.1f}")
    print(f"  [OK] Model-estimated walking Z2 mass (xi_1=0, m_UV=600..800 MeV): m_pi^{{c,walk}} ~ {mpi_walk_lo:.2f} .. {mpi_walk_hi:.2f} MeV")
    print("  [OK] Landau mean-field Z2 CEP: h_c = xi_1^3/(162*sqrt(6)*lam^2), (m_pi^c)^2 = xi_1^3/(486*lam^2*f_pi), sigma_1st verified to <1e-12")
    print("  [Model-dependent estimate: Published lattice bound -> implied xi_1(T_chi)/xi_1^vac]")
    for lbl, mpic in [("HISQ Nt=6 (1701.03548)", 50.0),
                      ("Wilson cons. (2001.04398)", 110.0),
                      ("Mobius DWF (2606.28086)", 137.0),
                      ("Target future chiral lat.", 15.0)]:
        r_mf15 = (486.0 * 15.0**2 * f_pi * mpic**2)**(1.0/3.0) / xi1_vac
        r_mf20 = (486.0 * 20.0**2 * f_pi * mpic**2)**(1.0/3.0) / xi1_vac
        r_rg = (mpic / 17.0)**(6.0 / 5.0)
        print(f"    {lbl:26s} (m_pi^c<={mpic:5.1f} MeV): MFA(lam=15)<={r_mf15:.3f}, MFA(lam=20)<={r_mf20:.3f}, 3D-RG-est(RRS17)<={r_rg:.2f}")


# ==============================================================================
# PILLAR 4: LOCAL/CONNECTED 3-POINT CORRELATORS, GW IDENTITIES & 1-PT THEOREM
# ==============================================================================

def verify_pillar4():
    print("\n" + "=" * 78)
    print("PILLAR 4: 3-POINT CORRELATORS, GW (R=1/2) IDENTITIES & 1-PT SPECTRAL THEOREM")
    print("=" * 78)

    # 4A. Exact SU(3)_L x SU(3)_R x P classification of all 5832 local 3-point correlators
    T = _u3_generators()
    eps3 = np.zeros((3, 3, 3))
    for i, j, k in product(range(3), repeat=3):
        if len({i, j, k}) == 3:
            eps3[i, j, k] = 1.0 if ((j-i)*(k-i)*(k-j)) > 0 else -1.0

    E_abc = np.einsum('ijk,lmn,ali,bmj,cnk->abc', eps3, eps3, T, T, T).real
    G_5832 = np.zeros((2, 2, 2, 9, 9, 9))
    G_5832[0,0,0] = +2.0 * E_abc
    G_5832[1,1,0] = G_5832[1,0,1] = G_5832[0,1,1] = -2.0 * E_abc
    for x1, x2, x3 in product([0, 1], repeat=3):
        val = ((1j)**(x1+x2+x3) + (-1j)**(x1+x2+x3)) * E_abc
        assert np.max(np.abs(val.imag)) < 1e-14
        assert np.max(np.abs(val.real - G_5832[x1, x2, x3])) < 1e-14
    assert abs(E_abc[1, 4, 6] - 0.25) < 1e-14
    assert int(np.sum(np.abs(G_5832) > 1e-12)) == 332

    # 4B. Exact Legendre duality C_Y(T) = xi_1^IR(T) * chi_M(T)^3
    m2_t, xi1_t, lam1_t = 2.3, 0.41, 1.7
    def eval_W(J):
        Phi = J / m2_t
        for _ in range(80):
            cof = np.zeros((3, 3), dtype=np.complex128)
            for i in range(3):
                for j in range(3):
                    sub = np.delete(np.delete(Phi, i, 0), j, 1)
                    cof[i, j] = ((-1)**(i+j)) * (sub[0,0]*sub[1,1] - sub[0,1]*sub[1,0])
            tr = np.sum(np.abs(Phi)**2)
            Phi_new = (J + xi1_t * cof.conj() - 2.0 * lam1_t * tr * Phi) / m2_t
            if np.max(np.abs(Phi_new - Phi)) < 1e-15:
                Phi = Phi_new; break
            Phi = Phi_new
        tr = np.sum(np.abs(Phi)**2); detp = np.linalg.det(Phi)
        return 2.0*np.trace(J.conj().T @ Phi).real - (m2_t*tr - xi1_t*(detp + np.conj(detp)).real + lam1_t*tr**2)

    d2W = (eval_W(1e-4*T[1]) - 2*eval_W(np.zeros((3,3))) + eval_W(-1e-4*T[1])) / 1e-8
    def d3W_fd(mode, h):
        if mode == 'SSS':
            return sum(sa*sb*sc*eval_W(sa*h*T[1]+sb*h*T[4]+sc*h*T[6]) for sa,sb,sc in product([-1,1],repeat=3))/(8*h**3)
        return sum(sa*sb*sc*eval_W(1j*sa*h*T[1]+sb*h*T[4]+1j*sc*h*T[6]) for sa,sb,sc in product([-1,1],repeat=3))/(8*h**3)
    d3s = (4*d3W_fd('SSS', 5e-3) - d3W_fd('SSS', 1e-2)) / 3.0
    d3p = (4*d3W_fd('PSP', 5e-3) - d3W_fd('PSP', 1e-2)) / 3.0
    CY_ex = xi1_t / m2_t**3
    assert abs(d2W - 1.0/m2_t) < 1e-9
    assert abs(d3s - 0.5*CY_ex) / CY_ex < 1e-8 and abs(d3p + 0.5*CY_ex) / CY_ex < 1e-8

    # 4C. Exact finite-m invariant expansion for Hermitian (1,4,6)
    m_inv = 0.37
    def inv_vec(J):
        H = J.conj().T @ J
        return np.array([np.trace(H).real, np.trace(H@H).real, np.trace(H@H@H).real,
                         (np.linalg.det(J) + np.linalg.det(J.conj().T)).real])
    def d3_inv(mode, h):
        acc = np.zeros(4)
        for sa, sb, sc in product([-1, 1], repeat=3):
            J = (m_inv*np.eye(3) + sa*h*T[1] + sb*h*T[4] + sc*h*T[6] if mode == 'SSS'
                 else m_inv*np.eye(3) + 1j*sa*h*T[1] + sb*h*T[4] + 1j*sc*h*T[6])
            acc += sa * sb * sc * inv_vec(J)
        return acc / (8.0 * h**3)
    c_sss = (4*d3_inv('SSS', 5e-3) - d3_inv('SSS', 1e-2)) / 3.0
    c_psp = (4*d3_inv('PSP', 5e-3) - d3_inv('PSP', 1e-2)) / 3.0
    assert np.max(np.abs(c_sss - np.array([0, 3*m_inv, 15*m_inv**3, +0.5]))) < 1e-8
    assert np.max(np.abs(c_psp - np.array([0, 1*m_inv,  3*m_inv**3, -0.5]))) < 1e-8

    # 4D. Exact microscopic continuum & Ginsparg-Wilson (R=1/2, with doublers) identities
    rng = np.random.default_rng(777)
    def build_gw(a_lat, n_p, n_m, lams, n_dp, n_dm):
        dim = n_p + n_m + 2*len(lams) + n_dp + n_dm
        D = np.zeros((dim, dim), dtype=np.complex128)
        g5 = np.zeros((dim, dim), dtype=np.complex128)
        idx = 0
        for _ in range(n_p): g5[idx, idx] = +1.0; idx += 1
        for _ in range(n_m): g5[idx, idx] = -1.0; idx += 1
        for lam in lams:
            re_m = 0.5*a_lat*lam**2; im_m = lam*np.sqrt(1.0 - 0.25*a_lat**2*lam**2)
            D[idx:idx+2, idx:idx+2] = [[re_m, 1j*im_m], [1j*im_m, re_m]]
            g5[idx:idx+2, idx:idx+2] = [[1.0, 0.0], [0.0, -1.0]]; idx += 2
        for _ in range(n_dp): D[idx, idx] = 2.0/a_lat; g5[idx, idx] = +1.0; idx += 1
        for _ in range(n_dm): D[idx, idx] = 2.0/a_lat; g5[idx, idx] = -1.0; idx += 1
        Z = rng.normal(size=(dim, dim)) + 1j*rng.normal(size=(dim, dim))
        U, _ = np.linalg.qr(Z)
        D = U @ D @ U.conj().T; g5 = U @ g5 @ U.conj().T
        assert np.max(np.abs(D @ g5 + g5 @ D - a_lat * D @ g5 @ D)) < 1e-13
        return D, g5

    lams = np.array([0.08, 0.21, 0.45, 0.92, 1.43, 2.15])
    m_v = 0.23
    max_spec_err = 0.0
    for tag, a_lat, ndp, ndm in [("Continuum (a=0)", 0.0, 0, 0), ("GW R=1/2 (a=0.35, 5 doublers)", 0.35, 3, 2)]:
        D, g5 = build_gw(a_lat, 2, 1, lams, ndp, ndm)
        P_hat = np.eye(D.shape[0]) - 0.5*a_lat*D
        G = P_hat @ np.linalg.inv(D + m_v*P_hat)
        def ld(S, P):
            M = np.kron(np.eye(3), D) + np.kron(m_v*np.eye(3)+S, P_hat) + 1j*np.kron(P, g5@P_hat)
            s, la = np.linalg.slogdet(M)
            return la + np.log(s)
        d3_s = (4*sum(sa*sb*sc*ld(sa*2e-3*T[1]+sb*2e-3*T[4]+sc*2e-3*T[6], np.zeros((3,3))) for sa,sb,sc in product([-1,1],repeat=3))/(8*(2e-3)**3)
                - sum(sa*sb*sc*ld(sa*4e-3*T[1]+sb*4e-3*T[4]+sc*4e-3*T[6], np.zeros((3,3))) for sa,sb,sc in product([-1,1],repeat=3))/(8*(4e-3)**3)) / 3.0
        d3_p = (4*sum(sa*sb*sc*ld(sb*2e-3*T[4], sa*2e-3*T[1]+sc*2e-3*T[6]) for sa,sb,sc in product([-1,1],repeat=3))/(8*(2e-3)**3)
                - sum(sa*sb*sc*ld(sb*4e-3*T[4], sa*4e-3*T[1]+sc*4e-3*T[6]) for sa,sb,sc in product([-1,1],repeat=3))/(8*(4e-3)**3)) / 3.0

        Chi_SSS = np.trace(G @ G @ G).real
        Chi_PSP = np.trace(g5 @ G @ g5 @ G @ G).real
        Delta_pd = 0.5 * np.trace(g5 @ G @ g5 @ G + G @ G).real
        assert abs(d3_s.real - 0.25*Chi_SSS) / abs(0.25*Chi_SSS) < 1e-7
        assert abs(d3_p.real + 0.25*Chi_PSP) / abs(0.25*Chi_PSP) < 1e-7

        fac = 1.0 - 0.25*a_lat**2*lams**2
        den = lams**2 + fac*m_v**2
        s_psp = 3.0/m_v**3 + np.sum(2.0*m_v*fac**2/den**2)
        s_sss = 3.0/m_v**3 + np.sum(2.0*m_v*fac**2*(m_v**2*fac - 3.0*lams**2)/den**3)
        s_wrd = np.sum(8.0*m_v*lams**2*fac**2/den**3)
        s_ax  = 3.0/(2.0*m_v**3) + np.sum(m_v**3*fac**3/den**3)
        errs = [
            abs(Chi_PSP - s_psp) / abs(s_psp),
            abs(Chi_SSS - s_sss) / abs(s_sss),
            abs(Chi_PSP - Delta_pd / m_v) / abs(Chi_PSP),
            abs((Chi_PSP - Chi_SSS) - s_wrd) / abs(s_wrd),
            abs((3.0*Chi_PSP + Chi_SSS)/8.0 - s_ax) / abs(s_ax),
        ]
        max_spec_err = max(max_spec_err, max(errs))
        assert max(errs) < 1e-13

        if a_lat > 0:
            M_eff = m_v * fac; L_eff = lams * np.sqrt(fac)
            R_eff = np.hypot(M_eff, L_eff); th_eff = np.arctan2(L_eff, M_eff)
            for Nf_g in [2, 3, 4, 5]:
                cS = np.trace(np.linalg.matrix_power(G, Nf_g)).real
                cP = np.trace(g5 @ G @ g5 @ np.linalg.matrix_power(G, Nf_g - 1)).real
                kern = 4.0 * L_eff * (R_eff**(Nf_g - 1)) * np.sin((Nf_g - 1) * th_eff)
                diff_ex = np.sum(kern / den**Nf_g)
                assert abs((cP - cS) - diff_ex) / abs(diff_ex) < 1e-12
                if Nf_g <= 3:
                    assert np.all(kern > 0.0)
                else:
                    assert np.any(kern < 0.0) and np.any(kern > 0.0)

    # 4E. 1-point Dirac spectral obstruction theorem:
    # (a) Non-asymptotic J(alpha) integral under Uniform IR Comparability (H-UC)
    def J_exact(alpha):
        return 0.125 * (np.arctan(alpha) + alpha * (alpha**2 - 1.0) / (alpha**2 + 1.0)**2)
    for alpha in [0.5, 1.0, 2.0, 10.0]:
        j_num, _ = quad(lambda u: u**2 / (u**2 + 1.0)**3, 0.0, alpha)
        assert abs(j_num - J_exact(alpha)) < 1e-13
    assert abs(J_exact(1.0) - np.pi/32.0) < 1e-15

    # Explicit verification of C^inf counterexample without (H-UC): rho(lam; m) = m^2 exp(-(lam/m^4)^2)
    m_ce = 1e-2
    iw_ce = (m_ce**8) * quad(lambda u: u**2 * np.exp(-u**2) / (1.0 + (m_ce**6)*(u**2))**3, 0.0, 15.0)[0]
    anz_ce = (m_ce**3) * quad(lambda u: np.exp(-u**2) / (1.0 + (m_ce**6)*(u**2))**3, 0.0, 15.0)[0]
    lam_rms_ce = np.sqrt((m_ce**3) * iw_ce / anz_ce)
    assert abs(iw_ce / m_ce**8 - np.sqrt(np.pi)/4.0) < 1e-5
    assert abs(anz_ce / m_ce**3 - np.sqrt(np.pi)/2.0) < 1e-5
    assert abs(lam_rms_ce / m_ce**4 - (1.0/np.sqrt(2.0))*(1.0 - 1.5*m_ce**6)) < 1e-11
    # Verify rho_ce(0; m) = m^2 violates (16/pi)*m^3*I_W(m) by factor ~ (sqrt(pi)/4) m^(-9)
    ce_viol = (m_ce**2) / ((16.0/np.pi) * (m_ce**3) * iw_ce)
    assert ce_viol > 1e17

    # (b) Power-law exclusion Beta-function integrals
    for b_exp in [-0.5, 0.0, 1.0, 2.0]:
        iw_u, _ = quad(lambda t: 2.0 * (t**(2*b_exp + 5.0)) / (1.0 + t**4)**3, 0.0, np.inf)
        an_u, _ = quad(lambda t: 2.0 * (t**(2*b_exp + 1.0)) / (1.0 + t**4)**3, 0.0, np.inf)
        assert abs(iw_u - 0.5*beta_fn((b_exp+3)/2, (3-b_exp)/2)) < 1e-11
        assert abs(an_u - 0.5*beta_fn((b_exp+1)/2, (5-b_exp)/2)) < 1e-11
        assert abs(an_u / iw_u - (3.0 - b_exp)/(b_exp + 1.0)) < 1e-11

    # (c) Unconditional ultra-IR spike localization: rho(lam;m) = C_Y m^3 (1/lam_*) exp(-lam/lam_*), lam_* = 0.4 m^(3/2)
    C_Y_demo, c_sp = 1.5, 0.4
    m_sp = 1e-4; lam_s = c_sp * m_sp**1.5
    Anz_v, _ = quad(lambda l: (m_sp**3)*C_Y_demo*(m_sp**3)*np.exp(-l/lam_s)/(lam_s*(l**2+m_sp**2)**3), 0.0, 50*lam_s)
    IW_v, _  = quad(lambda l: (l**2)*C_Y_demo*(m_sp**3)*np.exp(-l/lam_s)/(lam_s*(l**2+m_sp**2)**3), 0.0, 50*lam_s)
    lam_rms_ratio = np.sqrt(m_sp**3 * IW_v / Anz_v) / m_sp**1.5
    assert abs(Anz_v - C_Y_demo) < 1e-3 and abs(lam_rms_ratio - np.sqrt(2)*c_sp) < 1e-3

    print(f"  [OK] All 5832 local 3-pt correlators verified in terms of 1 form factor F_3 (332 nonzero, E^146 = 1/4)")
    print(f"  [OK] Legendre transform verified: xi_1^IR(T) = C_Y(T) / chi_M(T)^3 (rel err < 1e-8)")
    print(f"  [OK] Finite-m Hermitian (1,4,6) invariants: d3W_SSS=[0, 3m, 15m^3, +1/2], d3W_PSP=[0, 1m, 3m^3, -1/2]")
    print(f"       -> Ward sum d3W_SSS+d3W_PSP = 4m W_X2 + 18m^3 W_X3 (Y_R=0); Axial proj (d3W_SSS-3*d3W_PSP)/2 = C_Y + 3m^3 W_X3")
    print(f"  [OK] Continuum & GW (R=1/2, 5 doublers) config-by-config identities (Chi_PSP === Delta_pidel/m,")
    print(f"       Ward diff = 8m sum lam^2 fac^2/den^3, Axial proj = n0/(2m^3) + m^3 sum fac^3/den^3): max rel err = {max_spec_err:.2e}")
    print(f"  [OK] General-Nf (Nf=2..5) GW Ward kernel 4 L_eff R_eff^(Nf-1) sin((Nf-1)theta) verified (<1e-12; non-negative iff Nf<=3, unique to Nf=3 among Nf>=3)")
    print(f"  [OK] 1-pt Dirac spectral obstruction (H-UC): closed-form J(alpha) verified to <1e-13 (J(1)=pi/32, J(inf)=pi/16);")
    print(f"       C^inf counterexample rho=m^2 exp(-(lam/m^4)^2) at m=1e-2: I_W/m^8={iw_ce/m_ce**8:.6f} (->sqrt(pi)/4={np.sqrt(np.pi)/4:.6f}),")
    print(f"       A_nz/m^3={anz_ce/m_ce**3:.6f}, lam_rms/m^4={lam_rms_ce/m_ce**4:.6f}, yet rho(0)/((16/pi)m^3 I_W)={ce_viol:.2e} (violates (H-UC))")
    print(f"  [OK] Power-law beta-function integrals verified to <1e-11; unconditional ultra-IR spike at m=1e-4:")
    print(f"       A_nz={Anz_v:.5f} (->{C_Y_demo}), lam_rms/m^(3/2)={lam_rms_ratio:.5f} (->{np.sqrt(2)*c_sp:.5f})")


def main():
    t0 = time.perf_counter()
    verify_pillar1()
    verify_pillar2()
    verify_pillar3()
    verify_pillar4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL PC-006701 VERIFICATION CHECKS PASSED (0 errors, 0 warnings, {dt:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
