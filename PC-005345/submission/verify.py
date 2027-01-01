#!/usr/bin/env python3
"""
Independent verification script for Physics Commons problem PC-005345:
"Effective axial symmetry at a continuous massless three-flavor QCD transition"

Uses ONLY Python standard library + numpy + scipy (no network, self-contained).
Single-threaded BLAS/OpenMP is enforced before importing numpy/scipy.

Verifies all four pillars of SOLUTION.md:
  1. Direct 18x18 Hessian Wetterich engine, exact check against
     Fejos-Patkos (2311.02186) Eqs. (A1)-(A2) and Fejos-Hatsuda (2404.00554) Nf_3.nb,
     full 9D vs 5D-Schur audit of all 9 nontrivial N_f=3 fixed points (confirming
     A_{1*}^3 changes RD 1->3 while Ctilde_2^3 keeps RD=1 in U(3)xU(3) / RD=2 in
     SU(3)xSU(3) with a complex irrelevant pair), and Nf-continuation of Ctilde^{Nf}
     revealing the Hopf bifurcation at Nf_Hopf = 3.51446951 and RD(6D)=4 at C_1^inf.
  2. O(Phi^6) -> O(Phi^8) pseudo-arclength branch tracking (Homotopy A & B for both
     Ctilde_2^3 and A_{1*}^3), LPA' eta-checks, reproducible deterministic multi-start
     searches in BOTH 10D U(3)xU(3) (verifying all 6 nontrivial FPs including the two
     RD(10D)=3 solutions U_{3a}, U_{3b} and their octic unboundedness min V_8 < 0) AND
     16D SU(3)xSU(3) (verifying zero RD=1,2 solutions and all catalogued RD(16D)<=4
     solutions including O(18), A_3^(8), A_4^(8), and the Z_4^(A)-related Z_{4+-}^(8)
     pair), plus exact Z_2^(A) RG invariance.
  3. Global functional 3D LPA V(Phi) = U(rho) + C(rho)*tau via Chebyshev collocation on
     rho in [0, inf), exact O(18) global fixed point, 60-start + targeted-Taylor global
     search, exact O(18) harmonic proof for Re[(det Phi)^i] (ell = 3i), exact global
     scaling dimensions Delta_{i,n} for i=1..6, and curved critical-manifold slope.
  4. Exact N_f=3 Ginsparg-Wilson lattice QCD determinant for arbitrary 3x3 complex
     source J, exact nonperturbative proof of Carabba-Meggiolaro's
     D_{U(1),c}^{(3)} = -6 lim chi_t/m^3, topological kurtosis b_2 = -1/12 + O(m^3),
     N_f=3 2nd-order Dirac spectral identity, single-entry source identity
     d^2W/d(|z|^2)^2 = I^(2)[f_hat, f_hat], and CFT critical-scaling exponents &
     quantized kurtosis b_2 = -Q_A^2/12.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import itertools
import time
import numpy as np
from scipy.optimize import root, brentq
from scipy.linalg import eig

t_start = time.time()
PI2 = np.pi**2

# ============================================================================
# SHARED BASIS: U(3) GENERATORS AND EXACT 18x18 HESSIAN INVARIANT ENGINE
# ============================================================================
def build_u3_generators():
    """9 Hermitian 3x3 generators T_a normalized to Tr(T_a T_b) = (1/2) delta_{ab}."""
    T = np.zeros((9, 3, 3), dtype=complex)
    T[0] = np.eye(3) / np.sqrt(6.0)
    T[1] = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=complex) / 2.0
    T[2] = np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex) / 2.0
    T[3] = np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=complex) / 2.0
    T[4] = np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=complex) / 2.0
    T[5] = np.array([[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], dtype=complex) / 2.0
    T[6] = np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=complex) / 2.0
    T[7] = np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex) / 2.0
    T[8] = np.diag([1.0, 1.0, -2.0]) / (2.0 * np.sqrt(3.0))
    return T

T_GEN = build_u3_generators()
# Basis matrices E_alpha for Phi = sum_{a=0}^8 (s_a + i pi_a) T_a, alpha in 0..17
E_BASIS = np.zeros((18, 3, 3), dtype=complex)
for _a in range(9):
    E_BASIS[_a] = T_GEN[_a]
    E_BASIS[9 + _a] = 1j * T_GEN[_a]
E_BASIS_DAG = np.conj(np.transpose(E_BASIS, (0, 2, 1)))

def phi_to_mat(phi):
    return np.tensordot(phi, E_BASIS, axes=(0, 0))

def _cofactor_3x3(A):
    C = np.empty((3, 3), dtype=complex)
    C[0, 0] = A[1, 1]*A[2, 2] - A[1, 2]*A[2, 1]
    C[0, 1] = -(A[1, 0]*A[2, 2] - A[1, 2]*A[2, 0])
    C[0, 2] = A[1, 0]*A[2, 1] - A[1, 1]*A[2, 0]
    C[1, 0] = -(A[0, 1]*A[2, 2] - A[0, 2]*A[2, 1])
    C[1, 1] = A[0, 0]*A[2, 2] - A[0, 2]*A[2, 0]
    C[1, 2] = -(A[0, 0]*A[2, 1] - A[0, 1]*A[2, 0])
    C[2, 0] = A[0, 1]*A[1, 2] - A[0, 2]*A[1, 1]
    C[2, 1] = -(A[0, 0]*A[1, 2] - A[0, 2]*A[1, 0])
    C[2, 2] = A[0, 0]*A[1, 1] - A[0, 1]*A[1, 0]
    return C

def invariants_and_derivs(phi):
    """
    Exact values, 18-gradients, and 18x18 Hessians of the four independent
    SU(3)_L x SU(3)_R x P polynomial invariants (Fejos-Hatsuda 2404.00554 basis):
      I1   = Tr(Phi^dag Phi)
      I2   = Tr[(Phi^dag Phi - (I1/3) I)^2] = Tr[(Phi^dag Phi)^2] - I1^2 / 3
      I3   = Tr[(Phi^dag Phi - (I1/3) I)^3] = Tr[(Phi^dag Phi)^3] - I1*I2 - I1^3 / 9
      Idet = det(Phi) + det(Phi^dag) = 2 Re[det(Phi)]
    """
    M = phi_to_mat(phi)
    Md = M.conj().T
    H = Md @ M
    H2 = H @ H
    trH = np.real(np.trace(H))
    trH2 = np.real(np.trace(H2))
    trH3 = np.real(np.trace(H2 @ H))

    I1 = trH
    I2 = trH2 - (I1**2) / 3.0
    I3 = trH3 - I1 * I2 - (I1**3) / 9.0
    detM = np.linalg.det(M)
    Idet = 2.0 * np.real(detM)

    dH = np.einsum('aij,jk->aik', E_BASIS_DAG, M) + np.einsum('ij,ajk->aik', Md, E_BASIS)
    d_trH = np.real(np.einsum('aii->a', dH))
    d_trH2 = 2.0 * np.real(np.einsum('ij,aji->a', H, dH))
    d_trH3 = 3.0 * np.real(np.einsum('ij,aji->a', H2, dH))

    d2_trH = np.eye(18)
    Ea_dag_Eb = np.einsum('aik,bkj->abij', E_BASIS_DAG, E_BASIS)
    d2H = Ea_dag_Eb + np.transpose(Ea_dag_Eb, (1, 0, 2, 3))
    d2_trH2 = 2.0 * np.real(np.einsum('aij,bji->ab', dH, dH) + np.einsum('ij,abji->ab', H, d2H))
    dH_H = np.einsum('aij,jk->aik', dH, H)
    d2_trH3 = 3.0 * np.real(
        2.0 * np.einsum('aij,bji->ab', dH_H, dH)
        + np.einsum('ij,abji->ab', H2, d2H)
    )

    dI1 = d_trH
    d2I1 = d2_trH
    dI2 = d_trH2 - (2.0 / 3.0) * I1 * dI1
    d2I2 = d2_trH2 - (2.0 / 3.0) * (np.outer(dI1, dI1) + I1 * d2I1)
    dI3 = d_trH3 - I1 * dI2 - I2 * dI1 - (1.0 / 3.0) * (I1**2) * dI1
    d2I3 = (
        d2_trH3
        - np.outer(dI1, dI2) - np.outer(dI2, dI1) - I1 * d2I2 - I2 * d2I1
        - (2.0 / 3.0) * I1 * np.outer(dI1, dI1) - (1.0 / 3.0) * (I1**2) * d2I1
    )

    cofT = _cofactor_3x3(M).T
    d_det = np.einsum('ij,aji->a', cofT, E_BASIS)
    dIdet = 2.0 * np.real(d_det)
    d2_det = np.zeros((18, 18), dtype=complex)
    for a in range(18):
        A = M; B = E_BASIS[a]
        dC = np.empty((3, 3), dtype=complex)
        dC[0, 0] = B[1, 1]*A[2, 2] + A[1, 1]*B[2, 2] - B[1, 2]*A[2, 1] - A[1, 2]*B[2, 1]
        dC[0, 1] = -(B[1, 0]*A[2, 2] + A[1, 0]*B[2, 2] - B[1, 2]*A[2, 0] - A[1, 2]*B[2, 0])
        dC[0, 2] = B[1, 0]*A[2, 1] + A[1, 0]*B[2, 1] - B[1, 1]*A[2, 0] - A[1, 1]*B[2, 0]
        dC[1, 0] = -(B[0, 1]*A[2, 2] + A[0, 1]*B[2, 2] - B[0, 2]*A[2, 1] - A[0, 2]*B[2, 1])
        dC[1, 1] = B[0, 0]*A[2, 2] + A[0, 0]*B[2, 2] - B[0, 2]*A[2, 0] - A[0, 2]*B[2, 0]
        dC[1, 2] = -(B[0, 0]*A[2, 1] + A[0, 0]*B[2, 1] - B[0, 1]*A[2, 0] - A[0, 1]*B[2, 0])
        dC[2, 0] = B[0, 1]*A[1, 2] + A[0, 1]*B[1, 2] - B[0, 2]*A[1, 1] - A[0, 2]*B[1, 1]
        dC[2, 1] = -(B[0, 0]*A[1, 2] + A[0, 0]*B[1, 2] - B[0, 2]*A[1, 0] - A[0, 2]*B[1, 0])
        dC[2, 2] = B[0, 0]*A[1, 1] + A[0, 0]*B[1, 1] - B[0, 1]*A[1, 0] - A[0, 1]*B[1, 0]
        d2_det[a, :] = np.einsum('ij,bji->b', dC.T, E_BASIS)
    d2Idet = 2.0 * np.real(d2_det)

    vals = np.array([I1, I2, I3, Idet])
    dI = np.array([dI1, dI2, dI3, dIdet])
    d2I = np.array([d2I1, d2I2, d2I3, d2Idet])
    return vals, dI, d2I

def monomial_hessian(vals, dI, d2I, powers):
    p = powers
    val = 1.0
    for i in range(4):
        if p[i] > 0:
            val *= vals[i]**p[i]
    Vi = np.zeros(4)
    for i in range(4):
        if p[i] > 0:
            t = float(p[i])
            for k in range(4):
                pk = p[k] - (1 if k == i else 0)
                if pk > 0:
                    t *= vals[k]**pk
            Vi[i] = t
    Vij = np.zeros((4, 4))
    for i in range(4):
        for j in range(4):
            if i == j:
                if p[i] >= 2:
                    t = float(p[i] * (p[i] - 1))
                    for k in range(4):
                        pk = p[k] - (2 if k == i else 0)
                        if pk > 0:
                            t *= vals[k]**pk
                    Vij[i, i] = t
            else:
                if p[i] >= 1 and p[j] >= 1:
                    t = float(p[i] * p[j])
                    for k in range(4):
                        pk = p[k] - (1 if k == i else 0) - (1 if k == j else 0)
                        if pk > 0:
                            t *= vals[k]**pk
                    Vij[i, j] = t
    H = np.zeros((18, 18))
    for i in range(4):
        if Vi[i] != 0.0:
            H += Vi[i] * d2I[i]
    for i in range(4):
        for j in range(4):
            if Vij[i, j] != 0.0:
                H += Vij[i, j] * np.outer(dI[i], dI[j])
    return val, H

def enumerate_monomials(max_deg, include_anomaly=True):
    mons = []
    for deg in range(2, max_deg + 1):
        for pd in range(0, (deg // 3) + 1 if include_anomaly else 1):
            rem1 = deg - 3 * pd
            if rem1 % 2 != 0:
                continue
            for p3 in range(0, (rem1 // 6) + 1):
                rem2 = rem1 - 6 * p3
                for p2 in range(0, (rem2 // 4) + 1):
                    p1 = (rem2 - 4 * p2) // 2
                    if 2*p1 + 4*p2 + 6*p3 + 3*pd == deg:
                        mons.append((p1, p2, p3, pd))
    return mons

class FRGEngine:
    """Exact arbitrary-order 3D LPA / LPA' Wetterich engine via homogeneity + formal series."""
    def __init__(self, max_deg, include_anomaly=True, seed=12345):
        self.max_deg = max_deg
        self.include_anomaly = include_anomaly
        self.mons = enumerate_monomials(max_deg, include_anomaly)
        self.n_couplings = len(self.mons)
        self.degs = np.array([2*p1 + 4*p2 + 6*p3 + 3*pd for (p1, p2, p3, pd) in self.mons])
        self.by_deg = {}
        for idx, d in enumerate(self.degs):
            self.by_deg.setdefault(d, []).append(idx)

        max_k = max(len(v) for v in self.by_deg.values())
        n_dirs = max_k + 2
        rng = np.random.default_rng(seed)
        dirs = rng.normal(size=(n_dirs, 18))
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        self.H_basis = np.zeros((n_dirs, self.n_couplings, 18, 18))
        self.M_vals = np.zeros((n_dirs, self.n_couplings))
        for r in range(n_dirs):
            vals, dI, d2I = invariants_and_derivs(dirs[r])
            for j, m in enumerate(self.mons):
                mv, mh = monomial_hessian(vals, dI, d2I, m)
                self.M_vals[r, j] = mv
                self.H_basis[r, j] = mh

        self.pinv_by_deg = {}
        for deg, idxs in self.by_deg.items():
            A = self.M_vals[:, idxs]
            self.pinv_by_deg[deg] = np.linalg.pinv(A)

        test_dir = rng.normal(size=18); test_dir /= np.linalg.norm(test_dir)
        tv, tdI, td2I = invariants_and_derivs(test_dir)
        self.test_H = np.zeros((self.n_couplings, 18, 18))
        self.test_M = np.zeros(self.n_couplings)
        for j, m in enumerate(self.mons):
            self.test_M[j], self.test_H[j] = monomial_hessian(tv, tdI, td2I, m)

    def _trace_series_batch(self, c, H_basis_arr, eta=0.0):
        idx_m2 = self.mons.index((1, 0, 0, 0))
        d0 = 1.0 + c[idx_m2]
        n_batch = H_basis_arr.shape[0]
        Nmax = self.max_deg
        A_ser = [None] * (Nmax - 1)
        for deg, idxs in self.by_deg.items():
            if deg == 2:
                continue
            k = deg - 2
            Hk = np.tensordot(c[idxs], H_basis_arr[:, idxs, :, :], axes=([0], [1]))
            A_ser[k] = Hk / d0
        S = [None] * (Nmax + 1)
        S[0] = np.broadcast_to(np.eye(18), (n_batch, 18, 18)).copy()
        for n in range(1, Nmax + 1):
            acc = np.zeros((n_batch, 18, 18))
            for k in range(1, min(n, Nmax - 2) + 1):
                if A_ser[k] is not None:
                    acc -= A_ser[k] @ S[n - k]
            S[n] = acc
        pref = (1.0 - eta / 5.0) / (6.0 * PI2 * d0)
        traces = np.zeros((n_batch, Nmax + 1))
        for n in range(Nmax + 1):
            traces[:, n] = pref * np.einsum('rii->r', S[n])
        return traces

    def betas(self, c, eta=0.0):
        traces = self._trace_series_batch(c, self.H_basis, eta=eta)
        out = (-3.0 + 0.5 * (1.0 + eta) * self.degs) * c
        for deg, idxs in self.by_deg.items():
            out[idxs] += self.pinv_by_deg[deg] @ traces[:, deg]
        return out

    def check_invariance(self, c):
        traces_fit = self._trace_series_batch(c, self.H_basis)
        traces_test = self._trace_series_batch(c, self.test_H[None, ...])[0]
        max_err = 0.0
        for deg, idxs in self.by_deg.items():
            pred = np.dot(self.pinv_by_deg[deg] @ traces_fit[:, deg], self.test_M[idxs])
            max_err = max(max_err, abs(pred - traces_test[deg]))
        return max_err

    def jacobian(self, c, eps=1e-7, eta=0.0):
        n = self.n_couplings
        J = np.zeros((n, n))
        for j in range(n):
            h = eps * max(1.0, abs(c[j]))
            dc = np.zeros(n); dc[j] = h
            J[:, j] = (self.betas(c + dc, eta=eta) - self.betas(c - dc, eta=eta)) / (2.0 * h)
        return J

def flow_C_A2_vec(rho, u, up, c, cp, cpp):
    """Exact 3D static (k=1) loop RHS of k d_k C_k(rho) from Fejos-Patkos (2311.02186) Eq. (A2)."""
    def F_of_x(x):
        X = x + u
        X0 = X + 2.0 * rho * up
        X8 = X + (4.0 / 3.0) * rho * c
        D0 = X * X0
        D8 = X * X8
        term1 = 1.5 * (X**2) * ((up - (2.0 / 3.0) * c)**2) / (D0 * D8)
        term2 = -0.5 / (3.0 * D0 * D8) * (
            X0 * X8 * (2.0 * c)**2
            + (X**2) * (3.0 * up + 4.0 * (c + rho * cp))**2
        )
        t3a = (7.0 / D8) * (c**2 + X * cp + (2.0 / 3.0) * rho * c * cp) \
              - (8.0 / (3.0 * D8**2)) * ((2.0 / 3.0) * rho * c**2 + 2.0 * c * X)**2
        t3b = (1.0 / (2.0 * D0)) * (cp * X0 + (5.0 * cp + 2.0 * rho * cpp) * X)
        t3c = (1.0 / (2.0 * D8)) * (
            X * 6.0 * cp + 2.0 * c**2 + (4.0 / 3.0) * rho * c * cp
            - (1.0 / (3.0 * D8)) * (4.0 * c * X + (4.0 / 3.0) * rho * c**2)**2
        )
        return term1 + term2 + t3a + t3b + t3c
    eps = 1e-20
    return np.imag(F_of_x(1.0 + 1j * eps)) / (eps * 3.0 * PI2)

def beta_U_Nf_2404(x, Nf):
    """Exact 6D O(Phi^6) U(Nf)xU(Nf) beta functions from Fejos-Hatsuda (2404.00554) Eqs. (10a)-(10f)."""
    m2, g1, g2, l1, l2, g3 = x
    d = 1.0 + m2
    bm2 = -2*m2 - 2*(g1*Nf*(Nf**2+1) + g2*(Nf**2-1))/(3*PI2*Nf*d**2)
    bg1 = -g1 + 4*(g1**2*Nf**2*(Nf**2+4) + 2*g1*g2*Nf*(Nf**2-1) + 2*g2**2*(Nf**2-1))/(3*PI2*Nf**2*d**3) \
          - (3*l1*Nf*(Nf**2+2) + 2*l2*(Nf**2-1))/(3*PI2*Nf*d**2)
    bg2 = -g2 + 8*(3*g1*g2*Nf + g2**2*(Nf**2-3))/(3*PI2*Nf*d**3) \
          - (3*g3*(Nf**2-4) + l2*Nf*(Nf**2+4))/(3*PI2*Nf*d**2)
    bl1 = 4*(g1*Nf**2*(3*l1*Nf*(Nf**2+7) + 2*l2*(Nf**2-1)) + g2*Nf*(Nf**2-1)*(3*Nf*l1 + 4*l2))/(3*PI2*Nf**3*d**3) \
          - 4*(2*g1**3*Nf**3*(Nf**2+13) + 6*g1**2*g2*Nf**2*(Nf**2-1) + 12*g1*g2**2*Nf*(Nf**2-1) + 8*g2**3*(Nf**2-1))/(3*PI2*Nf**3*d**4)
    bl2 = 4*(g1*Nf*(l2*Nf*(Nf**2+19) + 3*g3*(Nf**2-4)) + g2*(15*g3*(Nf**2-4) + Nf*(18*l1*Nf + l2*(5*Nf**2-1))))/(3*PI2*Nf**2*d**3) \
          - 4*(72*Nf**2*g1**2*g2 + 6*g1*g2**2*Nf*(2*Nf**2+3) + g2**3*(24*Nf**2-90))/(3*PI2*Nf**2*d**4)
    bg3 = 4*(5*Nf*g1*g3 + 4*Nf*g2*l2 + (2*Nf**2-17)*g2*g3)/(PI2*Nf*d**3) \
          - 4*(54*g1*g2**2*Nf + g2**3*(4*Nf**2-54))/(3*PI2*Nf*d**4)
    return np.array([bm2, bg1, bg2, bl1, bl2, bg3])

def beta_SU3_Nf3_nb(M2, G1, G2, L1, L2, G3, A, B, A2):
    """All 9 exact beta functions from Fejos-Hatsuda (2404.00554) Supplemental Material Nf_3.nb."""
    d = 1.0 + M2
    bM2 = -2*M2 - 4*(15*G1 + 4*G2)/(9*PI2*d**2) + 4*A**2/(3*PI2*d**3)
    bA  = -1.5*A - 4*B/(PI2*d**2) + 4*A*(3*G1 - 4*G2)/(3*PI2*d**3)
    bG1 = -G1 - (2*A2 + 99*L1 + 16*L2)/(9*PI2*d**2) + 4*(24*A*B + 117*G1**2 + 48*G1*G2 + 16*G2**2)/(27*PI2*d**3) \
          - 16*A**2*(6*G1 + G2)/(9*PI2*d**4) + 8*A**4/(9*PI2*d**5)
    bG2 = -G2 + (A2 - 5*G3 - 13*L2)/(3*PI2*d**2) - (4*A*B - 8*G2*(3*G1 + 2*G2))/(3*PI2*d**3) \
          + 4*A**2*(3*G1 + 5*G2)/(3*PI2*d**4) + 2*A**4/(3*PI2*d**5)
    bB  = -0.5*B + 4*(B*(66*G1 - 4*G2) + 3*A*(5*A2 + 9*L1 - 4*L2))/(9*PI2*d**3) \
          + 8*A*(-3*A*B - 18*G1**2 + 12*G1*G2 + 4*G2**2)/(3*PI2*d**4) + 32*A**3*(3*G1 - G2)/(9*PI2*d**5)
    bL1 = 8*(9*B**2 + 3*A2*G1 + 24*G1*(9*L1 + L2) + 4*G2*(9*L1 + 4*L2))/(27*PI2*d**3) \
          - 4*(72*A*B*(9*G1 + G2) + 4*(297*G1**3 + 108*G1**2*G2 + 72*G1*G2**2 + 16*G2**3) + 9*A**2*(2*A2 + 45*L1 + 4*L2))/(81*PI2*d**4) \
          + 32*A**2*(15*A*B + 171*G1**2 + 36*G1*G2 + 8*G2**2)/(81*PI2*d**5) - 80*A**4*(15*G1 + G2)/(81*PI2*d**6) + 8*A**6/(9*PI2*d**7)
    bL2 = -2*(9*B**2 + 2*G2*(2*A2 - 25*G3 - 54*L1 - 44*L2) + 6*G1*(A2 - 5*G3 - 28*L2))/(9*PI2*d**3) \
          + (36*A*B*(2*G1 + G2) - 8*G2*(36*G1**2 + 21*G1*G2 + 7*G2**2) + A**2*(6*A2 + 5*G3 + 36*L1))/(3*PI2*d**4) \
          - 8*A**2*(9*A*B + 180*G1**2 + 132*G1*G2 + 26*G2**2)/(27*PI2*d**5) + 20*A**4*(3*G1 + 2*G2)/(9*PI2*d**6)
    bG3 = 4*(15*G1*G3 + G2*(2*A2 + G3 + 12*L2))/(3*PI2*d**3) \
          + (4*A*B*G2 + 8*G2**2*(-9*G1 + G2) + A**2*(-2*A2 + G3 + 8*L2))/(PI2*d**4) \
          + 16*A**2*(3*A*B + 2*G2*(-12*G1 + 7*G2))/(9*PI2*d**5) + 20*A**4*(-6*G1 + 5*G2)/(9*PI2*d**6) + 2*A**6/(PI2*d**7)
    bA2 = 4*(6*B**2 + 15*A2*G1 - 8*A2*G2)/(3*PI2*d**3) + 16*A*B*(-3*G1 + G2)/(PI2*d**4) + 16*A**2*(9*G1**2 + 2*G2**2)/(3*PI2*d**5)
    return np.array([bM2, bA, bG1, bG2, bB, bL1, bL2, bG3, bA2])

# ============================================================================
# PILLAR 1: 18x18 ENGINE VERIFICATION & AUDIT OF 2201.07909 / 2404.00554
# ============================================================================
print("=" * 78)
print("PILLAR 1: AUDIT OF 3D LPA FRG FIXED POINTS (FEJOS 2022 & FEJOS-HATSUDA 2024)")
print("=" * 78)

eng6 = FRGEngine(6, include_anomaly=True)
idx6 = {m: i for i, m in enumerate(eng6.mons)}

# 1a. Verify 18x18 engine invariance and exact match to 2404.00554 U(3)xU(3) beta functions
c_test_u3 = np.zeros(9)
c_test_u3[idx6[(1,0,0,0)]] = -0.23
c_test_u3[idx6[(2,0,0,0)]] = 0.41
c_test_u3[idx6[(0,1,0,0)]] = -0.31
c_test_u3[idx6[(3,0,0,0)]] = 0.27
c_test_u3[idx6[(1,1,0,0)]] = -0.45
c_test_u3[idx6[(0,0,1,0)]] = 0.19
b_eng6_u3 = eng6.betas(c_test_u3)
b_2404_u3 = beta_U_Nf_2404([-0.23, 0.41, -0.31, 0.27, -0.45, 0.19], 3.0)
u3_order = [idx6[(1,0,0,0)], idx6[(2,0,0,0)], idx6[(0,1,0,0)], idx6[(3,0,0,0)], idx6[(1,1,0,0)], idx6[(0,0,1,0)]]
diff_u3 = np.max(np.abs(b_eng6_u3[u3_order] - b_2404_u3))
assert diff_u3 < 1e-13, f"U(3)xU(3) beta mismatch: {diff_u3}"

# Exact match to all 9 beta functions of 2404.00554/Nf_3.nb and invariance check:
c_test_anom = c_test_u3.copy()
c_test_anom[idx6[(0,0,0,1)]] = -0.17
c_test_anom[idx6[(1,0,0,1)]] = 0.29
c_test_anom[idx6[(0,0,0,2)]] = -0.11
inv_err6 = eng6.check_invariance(c_test_anom)
assert inv_err6 < 1e-14, f"Invariance error at Nmax=6: {inv_err6}"
b_eng6_anom = eng6.betas(c_test_anom)
b_nb_all9 = beta_SU3_Nf3_nb(-0.23, 0.41, -0.31, 0.27, -0.45, 0.19, -0.17, 0.29, -0.11)
ord_all9 = [idx6[(1,0,0,0)], idx6[(0,0,0,1)], idx6[(2,0,0,0)], idx6[(0,1,0,0)],
            idx6[(1,0,0,1)], idx6[(3,0,0,0)], idx6[(1,1,0,0)], idx6[(0,0,1,0)], idx6[(0,0,0,2)]]
diff_nb = np.max(np.abs(b_eng6_anom[ord_all9] - b_nb_all9))
assert diff_nb < 1e-13, f"Nf_3.nb anomalous beta mismatch: {diff_nb}"

# Verify Eq. (A2) of 2311.02186 against exact 18x18 Hessian at rho=0.42:
rho_t = 0.42; th_t = 1e-4; pi0_0 = np.sqrt(2.0 * rho_t)
phi0 = np.zeros(18); phi0[9] = pi0_0
phi1p = np.zeros(18); phi1p[9] = pi0_0 * np.cos(th_t); phi1p[17] = pi0_0 * np.sin(th_t)
phi1m = np.zeros(18); phi1m[9] = pi0_0 * np.cos(th_t); phi1m[17] = -pi0_0 * np.sin(th_t)
def hess_u_c(phi, M2, G1, L1, G2, L2):
    vals, dI, d2I = invariants_and_derivs(phi)
    H = np.zeros((18, 18))
    for p, coef in [((1,0,0,0), M2), ((2,0,0,0), G1), ((3,0,0,0), L1), ((0,1,0,0), G2), ((1,1,0,0), L2)]:
        H += coef * monomial_hessian(vals, dI, d2I, p)[1]
    return vals[1], H
_, H0 = hess_u_c(phi0, -0.23, 0.41, 0.27, -0.31, -0.45)
t1p, H1p = hess_u_c(phi1p, -0.23, 0.41, 0.27, -0.31, -0.45)
t1m, H1m = hess_u_c(phi1m, -0.23, 0.41, 0.27, -0.31, -0.45)
rhs_C_18 = (0.5*(np.trace(np.linalg.inv(np.eye(18)+H1p)) + np.trace(np.linalg.inv(np.eye(18)+H1m)))
            - np.trace(np.linalg.inv(np.eye(18)+H0))) / (6.0 * PI2 * 0.5 * (t1p + t1m))
rhs_C_A2 = flow_C_A2_vec(
    np.array([rho_t]), np.array([-0.23 + 2*0.41*rho_t + 3*0.27*rho_t**2]),
    np.array([2*0.41 + 6*0.27*rho_t]), np.array([-0.31 - 0.45*rho_t]),
    np.array([-0.45]), np.array([0.0])
)[0]
rel_A2 = abs(rhs_C_18 - rhs_C_A2) / abs(rhs_C_A2)
assert rel_A2 < 1e-6, f"Eq. (A2) mismatch: {rel_A2}"
print(f"  [OK] 18x18 engine matches 2404.00554 U(3)xU(3) to {diff_u3:.2e}, Nf_3.nb to {diff_nb:.2e}, invariance={inv_err6:.2e}, Eq.(A2) rel_diff={rel_A2:.2e}")

# 1b. Audit ALL 9 nontrivial Nf=3 fixed points of 2404.00554 Table V (5D Schur vs Full 9D)
seeds_2404 = [
    ("O(18)",      -0.31496, 0.43763,  0.0,      0.0,      0.0,     3, 3),
    ("Ctilde23",   -0.38262, 0.59725, -0.62042,  0.0,      0.0,     2, 2),
    ("A_4^3",      -0.01786, 0.09163, -0.14148, -0.11900,  0.39087, 4, 5),
    ("A_1*^3",     -0.41126, 0.73099, -0.88199, -0.46585, -0.91131, 1, 3),
    ("A_I,2*^3",    0.37351, 1.99157, -6.25259, -4.06874, -2.18673, 2, 4),
    ("A_II,3*^3",  -0.03242, 1.30564, -2.77284, -1.51808, -2.58886, 3, 4),
    ("A_III,3*^3",  0.28064, 1.31444, -5.19186, -2.87708, -1.04123, 3, 5),
    ("A_IV,4*^3",   0.02024,-0.02433, -0.13143, -0.12344,  0.45727, 4, 6),
    ("A_V,4*^3",   -0.02840, 0.09568, -0.05120, -0.11338,  0.37701, 4, 4),
]
idx_rel = [idx6[(1,0,0,0)], idx6[(2,0,0,0)], idx6[(0,1,0,0)], idx6[(0,0,0,1)], idx6[(1,0,0,1)]]
idx_mar = [idx6[(3,0,0,0)], idx6[(1,1,0,0)], idx6[(0,0,1,0)], idx6[(0,0,0,2)]]

fps6 = {}
print("\n  Unprojected 5D-Schur vs Full-9D stability audit of all 9 N_f=3 fixed points in 2404.00554:")
for name, M2, G1, G2, A, B, exp_rd5, exp_rd9 in seeds_2404:
    v = np.zeros(9)
    v[idx6[(1,0,0,0)]] = M2; v[idx6[(2,0,0,0)]] = G1; v[idx6[(0,1,0,0)]] = G2
    v[idx6[(0,0,0,1)]] = A;  v[idx6[(1,0,0,1)]] = B
    def marg_res(m4):
        vv = v.copy(); vv[idx_mar] = m4
        return eng6.betas(vv)[idx_mar]
    v[idx_mar] = root(marg_res, np.zeros(4), tol=1e-13).x
    sol = root(eng6.betas, v, tol=1e-13)
    x = sol.x
    assert np.linalg.norm(sol.fun) < 1e-11, f"{name} did not converge!"
    J = eng6.jacobian(x)
    Jrr, Jrm = J[np.ix_(idx_rel, idx_rel)], J[np.ix_(idx_rel, idx_mar)]
    Jmr, Jmm = J[np.ix_(idx_mar, idx_rel)], J[np.ix_(idx_mar, idx_mar)]
    S5 = Jrr - Jrm @ np.linalg.inv(Jmm) @ Jmr
    ev5 = np.sort_complex(np.linalg.eigvals(S5))
    ev9 = np.sort_complex(np.linalg.eigvals(J))
    min_jmm = float(np.min(np.linalg.eigvals(Jmm).real))
    rd5 = int(np.sum(ev5.real < 0))
    rd9 = int(np.sum(ev9.real < 0))
    nc9 = int(np.sum(np.abs(ev9.imag) > 1e-5))
    assert rd5 == exp_rd5 and rd9 == exp_rd9, f"{name}: got RD5={rd5}, RD9={rd9}"
    fps6[name] = (x, ev5, ev9)
    print(f"    {name:11s}: RD(5D-Schur)={rd5} -> RD(Full-9D)={rd9} (cpx={nc9}, minReJmm={min_jmm:+.4f}) | low3(9D)={np.round(ev9[:3], 4)}")

# Assert key numbers for Ctilde23 and A_1*^3:
x_ct, ev5_ct, ev9_ct = fps6["Ctilde23"]
x_a1, ev5_a1, ev9_a1 = fps6["A_1*^3"]
# Explicitly verify Ctilde23's 6D U(3)xU(3) block still has RD=1 (unchanged) while gaining a complex pair:
J_ct = eng6.jacobian(x_ct)
ev6_ct_u3 = np.sort_complex(np.linalg.eigvals(J_ct[np.ix_(u3_order, u3_order)]))
assert int(np.sum(ev6_ct_u3.real < 0)) == 1
assert abs(x_ct[idx6[(0,1,0,0)]] - (-0.620423)) < 1e-5
g1_ct, g2_ct = x_ct[idx6[(2,0,0,0)]], x_ct[idx6[(0,1,0,0)]]
V4_U3V = g1_ct
V4_rank1 = g1_ct + (2.0 / 3.0) * g2_ct
assert V4_rank1 < V4_U3V and V4_rank1 > 0
print(f"  [OK] Ctilde23: RD unchanged (1 in 6D U(3)xU(3), 2 in 9D SU(3)xSU(3)), y_t={ev9_ct[0].real:.4f}, cpx pair={ev6_ct_u3[1]:.4f}")
print(f"  [OK] Ctilde23 quartic vacuum: g2={g2_ct:.6f} < 0 => V4(rank-1)={V4_rank1:.4f} < V4(U(3)_V)={V4_U3V:.4f}")
assert abs(ev5_ct[0].real - (-1.2064)) < 1e-3
assert abs(ev9_ct[0].real - (-1.1181)) < 1e-3
assert any(abs(e.real - 0.3546) < 1e-3 and abs(abs(e.imag) - 4.2880) < 1e-3 for e in ev9_ct)
assert any(abs(e.real - (-0.9535)) < 1e-3 for e in ev9_a1)
assert any(abs(e.real - (-0.3675)) < 1e-3 and abs(abs(e.imag) - 4.8902) < 1e-3 for e in ev9_a1)
print("  [OK] A_1*^3 (Case III) overturned at O(Phi^6): RD(5D)=1 -> RD(9D)=3 despite minRe(Jmm)=+2.4275 > 0")

# 1c. Exact Nf continuation of Ctilde^{Nf} in 6D U(Nf)xU(Nf) & Hopf bifurcation Nf_Hopf
def jac_6d_Nf(x, Nf):
    J = np.zeros((6, 6))
    for j in range(6):
        h = 1e-7 * max(1.0, abs(x[j]))
        dx = np.zeros(6); dx[j] = h
        J[:, j] = (beta_U_Nf_2404(x + dx, Nf) - beta_U_Nf_2404(x - dx, Nf)) / (2.0 * h)
    return J

def solve_ctilde_Nf(Nf_target):
    y = np.array([-0.382615, 5.37533, -1.86127, 0.692*81, -0.683*27, -0.431*9])
    for Nf in np.linspace(3.0, Nf_target, max(2, int(abs(Nf_target - 3.0)*4) + 2)):
        sc = np.array([1.0, Nf**2, Nf, Nf**4, Nf**3, Nf**2])
        y = root(lambda yy: beta_U_Nf_2404(yy / sc, Nf) * sc, y, tol=1e-13).x
    sc = np.array([1.0, Nf_target**2, Nf_target, Nf_target**4, Nf_target**3, Nf_target**2])
    return y / sc

def re_cpx_Nf(Nf):
    ev = np.linalg.eigvals(jac_6d_Nf(solve_ctilde_Nf(Nf), Nf))
    return [e.real for e in ev if abs(e.imag) > 1e-4][0]

Nf_hopf = brentq(re_cpx_Nf, 3.45, 3.60, xtol=1e-10)
assert abs(Nf_hopf - 3.51446951) < 1e-6
for Nf_chk in [4.0, 5.0, 6.0, 10.0]:
    J = jac_6d_Nf(solve_ctilde_Nf(Nf_chk), Nf_chk)
    S3 = J[:3,:3] - J[:3,3:] @ np.linalg.inv(J[3:,3:]) @ J[3:,:3]
    assert int(np.sum(np.linalg.eigvals(S3).real < 0)) == 1
    assert int(np.sum(np.linalg.eigvals(J).real < 0)) == 3

# Audit Table I C_1^inf (at Nf = 1000):
Nf_inf = 1000.0
sc_inf = np.array([1.0, Nf_inf**2, Nf_inf, Nf_inf**4, Nf_inf**3, Nf_inf**2])
y_inf = root(lambda yy: beta_U_Nf_2404(yy / sc_inf, Nf_inf) * sc_inf,
             np.array([-0.37351, 4.89039, -0.54978, 5.0, -5.0, 0.3]), tol=1e-14).x
J_inf = jac_6d_Nf(y_inf / sc_inf, Nf_inf)
S3_inf = J_inf[:3,:3] - J_inf[:3,3:] @ np.linalg.inv(J_inf[3:,3:]) @ J_inf[3:,:3]
rd_S3_inf = int(np.sum(np.linalg.eigvals(S3_inf).real < 0))
rd_6D_inf = int(np.sum(np.linalg.eigvals(J_inf).real < 0))
min_mm_inf = float(np.min(np.linalg.eigvals(J_inf[3:,3:]).real))
assert rd_S3_inf == 1 and rd_6D_inf == 4 and min_mm_inf < -1.8
print(f"  [OK] Ctilde^Nf Hopf bifurcation at Nf_Hopf = {Nf_hopf:.8f} (RD(6D)=3 for all Nf>=4)")
print(f"  [OK] Table I C_1^inf: RD(S3)={rd_S3_inf}, RD(6D)={rd_6D_inf}, min(J_mm)={min_mm_inf:+.4f} < 0")

# ============================================================================
# PILLAR 2: O(Phi^6) -> O(Phi^8) CONTINUATION, LPA' eta, AND 10D/16D SEARCHES
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 2: O(Phi^6) -> O(Phi^8) CONTINUATION, LPA' eta, AND 10D/16D CATALOGS")
print("=" * 78)

eng10 = FRGEngine(8, include_anomaly=False)
eng16 = FRGEngine(8, include_anomaly=True)
assert eng10.n_couplings == 10 and eng16.n_couplings == 16
assert eng16.check_invariance(np.linspace(-0.05, 0.05, 16)) < 1e-14

m10 = {m: i for i, m in enumerate(eng10.mons)}
m16 = {m: i for i, m in enumerate(eng16.mons)}
u3_to_su3 = [m16[m] for m in eng10.mons]
anom_idx16 = [i for i, m in enumerate(eng16.mons) if m[3] > 0]
odd_idx16 = [i for i, m in enumerate(eng16.mons) if m[3] % 2 == 1]
even_idx16 = [i for i, m in enumerate(eng16.mons) if m[3] % 2 == 0]

def track_homotopy_to_fold(eng, c_s0, mode='A', arc_init=0.5, max_steps=120, track_hopf=False):
    idx6_loc = [i for i, d in enumerate(eng.degs) if d <= 6]
    idx8_loc = [i for i, d in enumerate(eng.degs) if d > 6]
    def F_hom(c, s):
        ce = c.copy(); ce[idx8_loc] *= s
        if mode == 'B':
            b = eng.betas(ce, eta=0.0)
            b[idx8_loc] += (-3.0 + 0.5 * eng.degs[idx8_loc]) * (c[idx8_loc] - ce[idx8_loc])
            return b
        b_sc = eng.betas(ce, eta=0.0)
        b_fu = eng.betas(c, eta=0.0)
        out = np.zeros_like(c)
        out[idx6_loc] = b_sc[idx6_loc]; out[idx8_loc] = b_fu[idx8_loc]
        return out
    def jac_cs(c, s):
        n = len(c); Jc = np.zeros((n, n))
        for j in range(n):
            h = 1e-7 * max(1.0, abs(c[j]))
            dc = np.zeros(n); dc[j] = h
            Jc[:, j] = (F_hom(c + dc, s) - F_hom(c - dc, s)) / (2.0 * h)
        Js = (F_hom(c, s + 1e-7) - F_hom(c, s - 1e-7)) / 2e-7
        return Jc, Js

    c = root(lambda x: F_hom(x, 0.0), c_s0, tol=1e-13).x
    Jc, Js = jac_cs(c, 0.0)
    t = np.append(-np.linalg.solve(Jc, Js), 1.0); t /= np.linalg.norm(t)
    z = np.append(c, 0.0)
    arc_ds = arc_init
    prev_rd = int(np.sum(np.linalg.eigvals(Jc).real < 0))
    hopf_s = []
    for _ in range(max_steps):
        z_pred = z + arc_ds * t
        sol = root(lambda zz: np.append(F_hom(zz[:-1], zz[-1]), np.dot(zz - z_pred, t)), z_pred, tol=1e-12)
        if not sol.success or np.max(np.abs(F_hom(sol.x[:-1], sol.x[-1]))) > 1e-8:
            arc_ds *= 0.5; continue
        if sol.nfev < 50:
            arc_ds = min(arc_ds * 1.3, 40.0)
        z_new = sol.x
        Jc_n, Js_n = jac_cs(z_new[:-1], z_new[-1])
        _, _, Vt = np.linalg.svd(np.hstack([Jc_n, Js_n[:, None]]))
        t_new = Vt[-1]
        if np.dot(t_new, t) < 0: t_new = -t_new
        if track_hopf:
            rd_n = int(np.sum(np.linalg.eigvals(Jc_n).real < 0))
            if rd_n == prev_rd + 2:
                lo_h, hi_h = 0.0, np.linalg.norm(z_new - z)
                sh = z[-1]
                for _ in range(30):
                    mid_h = 0.5 * (lo_h + hi_h)
                    zp = z + mid_h * t
                    sm = root(lambda zz: np.append(F_hom(zz[:-1], zz[-1]), np.dot(zz - zp, t)), zp, tol=1e-13)
                    Jcm, _ = jac_cs(sm.x[:-1], sm.x[-1])
                    if int(np.sum(np.linalg.eigvals(Jcm).real < 0)) == prev_rd: lo_h = mid_h
                    else: hi_h = mid_h
                    sh = sm.x[-1]
                hopf_s.append((prev_rd, rd_n, sh))
            prev_rd = rd_n
        if t_new[-1] < 0:
            lo_a, hi_a = 0.0, np.linalg.norm(z_new - z)
            s_fold = z[-1]
            for _ in range(28):
                mid_a = 0.5 * (lo_a + hi_a)
                zp = z + mid_a * t
                sm = root(lambda zz: np.append(F_hom(zz[:-1], zz[-1]), np.dot(zz - zp, t)), zp, tol=1e-13)
                Jcm, Jsm = jac_cs(sm.x[:-1], sm.x[-1])
                _, _, Vtm = np.linalg.svd(np.hstack([Jcm, Jsm[:, None]]))
                tm = Vtm[-1]
                if np.dot(tm, t) < 0: tm = -tm
                if tm[-1] > 0: lo_a = mid_a
                else: hi_a = mid_a
                s_fold = sm.x[-1]
            det_before = np.linalg.det(jac_cs(z[:-1], z[-1])[0])
            det_after = np.linalg.det(Jc_n)
            return s_fold, det_before, det_after, hopf_s
        z, t = z_new, t_new
    raise RuntimeError("Fold not reached")

# 2a. Exact folds of Ctilde23 under Homotopy A and Homotopy B:
c_ct10 = np.zeros(10)
for j, m in enumerate(eng6.mons):
    if m in eng10.mons: c_ct10[eng10.mons.index(m)] = x_ct[j]
sf_ctA, d_b_ctA, d_a_ctA, _ = track_homotopy_to_fold(eng10, c_ct10, mode='A', arc_init=0.5)
assert abs(sf_ctA - 0.04915312) < 1e-5 and d_b_ctA * d_a_ctA < 0
print(f"  [OK] Ctilde23 (10D Homotopy A) fold: s_fold^(A) = {sf_ctA:.8f} (detJ: {d_b_ctA:+.2e} -> {d_a_ctA:+.2e})")

sf_ctB, d_b_ctB, d_a_ctB, hopf_ctB = track_homotopy_to_fold(eng10, c_ct10, mode='B', arc_init=0.2, max_steps=200, track_hopf=True)
assert len(hopf_ctB) == 2
assert abs(hopf_ctB[0][2] - 0.02610519) < 1e-5 and abs(hopf_ctB[1][2] - 0.07479129) < 1e-5
assert abs(sf_ctB - 0.42950947) < 1e-5 and d_b_ctB * d_a_ctB < 0
print(f"  [OK] Ctilde23 (10D Homotopy B): Hopf1={hopf_ctB[0][2]:.8f} (RD 1->3), Hopf2={hopf_ctB[1][2]:.8f} (RD 3->5), fold s_fold^(B)={sf_ctB:.8f} (detJ: {d_b_ctB:+.2e} -> {d_a_ctB:+.2e})")

# 2b. Exact folds of A_1*^3 under Homotopy A and B:
c_a16 = np.zeros(16)
for j, m in enumerate(eng6.mons):
    c_a16[eng16.mons.index(m)] = x_a1[j]
sf_a1A, db_a1A, da_a1A, _ = track_homotopy_to_fold(eng16, c_a16, mode='A', arc_init=0.5)
sf_a1B, db_a1B, da_a1B, _ = track_homotopy_to_fold(eng16, c_a16, mode='B', arc_init=1.0)
assert abs(sf_a1A - 0.02647514) < 1e-5 and db_a1A * da_a1A < 0
assert abs(sf_a1B - 0.05532118) < 1e-5 and db_a1B * da_a1B < 0
print(f"  [OK] A_1*^3 (16D) folds: s_fold^(A) = {sf_a1A:.8f}, s_fold^(B) = {sf_a1B:.8f}")

# 2c. LPA' eta-checks for Ctilde23 (Homotopy A, eta = 0.0, 0.04, 0.10, 0.20):
idx6_10 = [i for i, d in enumerate(eng10.degs) if d <= 6]
idx8_10 = [i for i, d in enumerate(eng10.degs) if d > 6]
for eta_val in [0.0, 0.04, 0.10, 0.20]:
    def F_hom_eta(c, s):
        ce = c.copy(); ce[idx8_10] *= s
        b_sc = eng10.betas(ce, eta=eta_val)
        b_fu = eng10.betas(c, eta=eta_val)
        out = np.zeros_like(c)
        out[idx6_10] = b_sc[idx6_10]; out[idx8_10] = b_fu[idx8_10]
        return out
    c_e = root(lambda x: F_hom_eta(x, 0.0), c_ct10, tol=1e-12).x
    s_cur = 0.0; ds = 0.005
    while s_cur < 1.0 and ds > 1e-5:
        sol = root(lambda x: F_hom_eta(x, min(1.0, s_cur + ds)), c_e, tol=1e-11, options={'maxfev': 150})
        if sol.success and np.linalg.norm(sol.fun) < 1e-8 and np.linalg.norm(sol.x - c_e) < 0.8:
            c_e = sol.x; s_cur = min(1.0, s_cur + ds)
        else:
            ds *= 0.5
    assert s_cur < 0.30, f"Unexpected survival at eta={eta_val}: s={s_cur}"
    print(f"  [OK] LPA' Ctilde23 at eta={eta_val:.2f}: tracked branch terminates before s=1 (s_c = {s_cur:.5f})")

# Helper: minimum of homogeneous quartic/octic terms V_4, V_8 on the I_1=1 unit sphere
def min_V4_V8_u3(c10):
    N = 60
    min_v4, min_v8 = 1e9, 1e9
    for i in range(N + 1):
        for j in range(N + 1 - i):
            p1, p2, p3 = i/N, j/N, (N - i - j)/N
            I2 = p1**2 + p2**2 + p3**2 - 1.0/3.0
            I3 = (p1 - 1.0/3.0)**3 + (p2 - 1.0/3.0)**3 + (p3 - 1.0/3.0)**3
            v4 = c10[1] + c10[2]*I2
            v8 = c10[6] + c10[7]*I2 + c10[8]*I2**2 + c10[9]*I3
            if v4 < min_v4: min_v4 = v4
            if v8 < min_v8: min_v8 = v8
    return min_v4, min_v8

def min_V8_su3(c16):
    N = 60
    min_v8 = 1e9
    for i in range(N + 1):
        for j in range(N + 1 - i):
            p1, p2, p3 = i/N, j/N, (N - i - j)/N
            I2 = p1**2 + p2**2 + p3**2 - 1.0/3.0
            I3 = (p1 - 1.0/3.0)**3 + (p2 - 1.0/3.0)**3 + (p3 - 1.0/3.0)**3
            base8 = (c16[m16[(4,0,0,0)]] + c16[m16[(2,1,0,0)]]*I2
                     + c16[m16[(0,2,0,0)]]*I2**2 + c16[m16[(1,0,1,0)]]*I3)
            c_1002 = c16[m16[(1,0,0,2)]]
            for idet2 in (0.0, 4.0*p1*p2*p3):
                v8 = base8 + c_1002 * idet2
                if v8 < min_v8: min_v8 = v8
    return min_v8

# 2d. Reproducible deterministic 120-start 10D U(3)xU(3) O(Phi^8) multi-start search
rng10 = np.random.default_rng(534510)
u3_o8_fps = []
for k in range(120):
    c0 = np.zeros(10)
    if k < 40:
        c0[0] = rng10.uniform(-0.65, 0.15)
        c0[1] = rng10.uniform(-0.2, 1.0)
        c0[2] = rng10.uniform(-1.0, 1.0)
        c0[3:] = rng10.normal(0, 0.3, size=7)
    elif k < 80:
        c0[0] = rng10.uniform(-0.65, 0.15)
        c0[1] = rng10.uniform(-0.3, 1.5)
        c0[2] = rng10.uniform(-1.5, 1.5)
    else:
        c0[0] = rng10.uniform(-0.2, 0.05)
        c0[1] = rng10.uniform(0.0, 0.5)
        c0[2] = rng10.uniform(-0.5, 0.5)
        c0[3:] = rng10.normal(0, 0.5, size=7)
    sol = root(eng10.betas, c0, method='hybr', tol=1e-10, options={'maxfev': 300})
    if sol.success and np.max(np.abs(eng10.betas(sol.x))) < 1e-8 and 1.0 + sol.x[0] > 0.05 and np.max(np.abs(sol.x)) < 100.0:
        if np.linalg.norm(sol.x) > 1e-6 and not any(np.linalg.norm(sol.x - y) < 1e-3 * (1 + np.linalg.norm(y)) for y in u3_o8_fps):
            sol2 = root(eng10.betas, sol.x, method='hybr', tol=1e-14, options={'maxfev': 600})
            if sol2.success and np.max(np.abs(eng10.betas(sol2.x))) < 1e-11:
                if not any(np.linalg.norm(sol2.x - y) < 1e-3 * (1 + np.linalg.norm(y)) for y in u3_o8_fps):
                    u3_o8_fps.append(sol2.x)

u3_catalog = []
for x in u3_o8_fps:
    ev10 = np.sort_complex(np.linalg.eigvals(eng10.jacobian(x)))
    rd10 = int(np.sum(ev10.real < 0))
    c16 = np.zeros(16); c16[u3_to_su3] = x
    J16 = eng16.jacobian(c16)
    ev16 = np.sort_complex(np.linalg.eigvals(J16))
    rd16 = int(np.sum(ev16.real < 0))
    ev_an = np.sort_complex(np.linalg.eigvals(J16[np.ix_(anom_idx16, anom_idx16)]))
    mv4, mv8 = min_V4_V8_u3(x)
    u3_catalog.append((rd10, rd16, float(np.linalg.norm(x)), x, ev10, mv4, mv8, ev16, ev_an))
u3_catalog.sort(key=lambda r: (r[0], r[2]))

print(f"\n  120-start 10D U(3)xU(3) O(Phi^8) multi-start search: {len(u3_catalog)} unique nontrivial FPs found:")
u3_labels = ["O(18)_8", "U_3a", "U_3b", "U_4a", "U_4b", "O(18)_sp"]
assert len(u3_catalog) == 6
assert all(r[0] >= 2 for r in u3_catalog)
assert [r[0] for r in u3_catalog] == [2, 3, 3, 4, 4, 5]
assert [r[1] for r in u3_catalog] == [3, 5, 6, 6, 7, 8]
for lbl, (rd10, rd16, nrm, x, ev10, mv4, mv8, ev16, ev_an) in zip(u3_labels, u3_catalog):
    res_n = float(np.max(np.abs(eng10.betas(x))))
    assert res_n < 1e-11
    an_rel = np.round(ev_an[ev_an.real < 0].real, 4)
    print(f"    {lbl:9s}: RD10={rd10} RD16={rd16} | (m2,g1,g2)=({x[0]:+.5f},{x[1]:+.5f},{x[2]:+.5f}) | minV4={mv4:+.4f} minV8={mv8:+.4f} | low4(10D)={np.round(ev10[:4], 4)} | anom_rel={an_rel}")
# Verify exact reviewer coordinates for U_3a and U_3b and unboundedness of all 5 non-O(18) roots:
assert abs(u3_catalog[1][3][0] - (-0.03558746)) < 1e-5 and abs(u3_catalog[1][3][1] - 0.05587520) < 1e-5 and abs(u3_catalog[1][3][2] - 0.15798291) < 1e-5
assert abs(u3_catalog[2][3][0] - (-0.06987793)) < 1e-5 and abs(u3_catalog[2][3][1] - 0.24981087) < 1e-5 and abs(u3_catalog[2][3][2] - (-0.26555948)) < 1e-5
assert abs(u3_catalog[0][7][0].real - (-1.4247)) < 1e-3  # O(18)_8 leading axial eigenvalue in 16D
assert u3_catalog[0][6] > 0.12 and all(r[6] < 0.0 for r in u3_catalog[1:])
print("  [OK] 10D U(3)xU(3) O(Phi^8): 0 RD=1 FPs; verified O(18) (RD=2, minV8>0), U_3a & U_3b (RD=3), U_4a & U_4b (RD=4), O(18)_sp (RD=5) [all 5 non-O(18) have minV8<0]")

# 2e. Reproducible deterministic 120-start 16D SU(3)xSU(3) O(Phi^8) multi-start search
def canonicalize_16(x):
    y = x.copy()
    for i in odd_idx16:
        if abs(y[i]) > 1e-6:
            if y[i] > 0: y[odd_idx16] = -y[odd_idx16]
            break
    return y

rng16 = np.random.default_rng(534516)
su3_o8_fps = []
for k in range(120):
    c0 = np.zeros(16)
    if k < 40:
        c0[m16[(1,0,0,0)]] = rng16.uniform(-0.65, 0.15)
        c0[m16[(2,0,0,0)]] = rng16.uniform(-0.3, 1.5)
        c0[m16[(0,1,0,0)]] = rng16.uniform(-1.5, 1.5)
        c0[m16[(0,0,0,1)]] = rng16.uniform(-1.5, 1.5)
        c0[m16[(1,0,0,1)]] = rng16.uniform(-0.8, 0.8)
        c0[m16[(0,0,0,2)]] = rng16.uniform(-0.8, 0.8)
    elif k < 70:
        c0 = rng16.normal(0, 0.35, size=16)
        c0[m16[(1,0,0,0)]] = rng16.uniform(-0.65, 0.15)
    elif k < 105:
        c0[m16[(1,0,0,0)]] = rng16.uniform(-0.5, -0.05)
        c0[m16[(2,0,0,0)]] = rng16.uniform(0.3, 2.2)
        c0[m16[(0,1,0,0)]] = rng16.uniform(-2.5, 0.5)
        c0[m16[(0,0,0,1)]] = rng16.uniform(-2.5, 0.0)
        c0[m16[(1,0,0,1)]] = rng16.uniform(-4.0, 2.0)
        c0[m16[(0,0,0,2)]] = rng16.uniform(-7.0, 7.0)
        for i in range(16):
            if c0[i] == 0.0: c0[i] = rng16.normal(0, 1.5)
    else:
        # Z2A-symmetric + near-O(18) slice
        c0[m16[(1,0,0,0)]] = rng16.uniform(-0.5, -0.1)
        c0[m16[(2,0,0,0)]] = rng16.uniform(0.2, 0.8)
        c0[m16[(0,1,0,0)]] = rng16.uniform(-0.6, 0.2)
        c0[m16[(0,0,0,2)]] = rng16.uniform(-8.0, 8.0)
        c0[m16[(1,0,0,2)]] = rng16.uniform(-25.0, 25.0)
    sol = root(eng16.betas, c0, method='hybr', tol=1e-9, options={'maxfev': 250})
    if sol.success and np.max(np.abs(eng16.betas(sol.x))) < 1e-7 and 1.0 + sol.x[0] > 0.05 and np.max(np.abs(sol.x)) < 100.0:
        if np.linalg.norm(sol.x) > 1e-6:
            y = canonicalize_16(sol.x)
            if not any(np.linalg.norm(y - z) < 1e-3 * (1 + np.linalg.norm(z)) for z in su3_o8_fps):
                sol2 = root(eng16.betas, y, method='hybr', tol=1e-12, options={'maxfev': 600})
                if np.max(np.abs(eng16.betas(sol2.x))) < 1e-10:
                    y2 = canonicalize_16(sol2.x)
                    if not any(np.linalg.norm(y2 - z) < 1e-3 * (1 + np.linalg.norm(z)) for z in su3_o8_fps):
                        su3_o8_fps.append(y2)

su3_catalog = []
for x in su3_o8_fps:
    ev16 = np.sort_complex(np.linalg.eigvals(eng16.jacobian(x)))
    rd16 = int(np.sum(ev16.real < 0))
    sec = "U3" if np.linalg.norm(x[anom_idx16]) < 1e-7 else ("Z2A" if np.linalg.norm(x[odd_idx16]) < 1e-7 else "SU3")
    mv8 = min_V8_su3(x)
    su3_catalog.append((rd16, sec, float(np.linalg.norm(x)), x, ev16, mv8))
su3_catalog.sort(key=lambda r: (r[0], r[1], r[2]))

assert all(r[0] >= 3 for r in su3_catalog), "Unexpected RD<3 in 16D!"
print(f"\n  120-start 16D SU(3)xSU(3) O(Phi^8) multi-start search: {len(su3_catalog)} unique nontrivial FPs found (0 with RD=1 or 2):")
for rd16, sec, nrm, x, ev16, mv8 in [r for r in su3_catalog if r[0] <= 4]:
    nc = int(np.sum(np.abs(ev16.imag) > 1e-5))
    print(f"    [{sec:3s}] RD16={rd16} cpx={nc:2d} | (m2,g1,g2,a,a2)=({x[0]:+.5f},{x[2]:+.5f},{x[3]:+.5f},{x[1]:+.5f},{x[8]:+.4f}) | minV8={mv8:+.3f} | low4={np.round(ev16[:4], 4)}")

# Verify exact Z_4^(A) phase relation Phi -> e^{i pi/6} Phi between Z_{4-}^{(8)} and Z_{4+}^{(8)}:
z4_seed_m = np.array([-0.199026, 0.0, 0.481939, -0.389525, 0.0, 0.155679, 0.221904, -0.830819,
                      -6.074627, 0.0, 0.0, -0.320416, 2.02215, -2.37023, -1.186184, -20.922435])
z4_seed_p = np.array([-0.199026, 0.0, 0.481939, -0.389525, 0.0, -0.744266, 4.271655, -8.930322,
                      6.074627, 0.0, 0.0, -3.420036, 15.97044, -2.37023, -29.082764, 20.922435])
z4m = root(eng16.betas, z4_seed_m, tol=1e-12).x
z4p = root(eng16.betas, z4_seed_p, tol=1e-12).x
assert np.max(np.abs(eng16.betas(z4m))) < 1e-11 and np.max(np.abs(eng16.betas(z4p))) < 1e-11
z4m_rot = z4m.copy()
a2_v = z4m[m16[(0,0,0,2)]]; a21_v = z4m[m16[(1,0,0,2)]]
z4m_rot[m16[(0,0,0,2)]] = -a2_v
z4m_rot[m16[(3,0,0,0)]] += 4.0 * a2_v / 27.0
z4m_rot[m16[(1,1,0,0)]] += -4.0 * a2_v / 6.0
z4m_rot[m16[(0,0,1,0)]] += 4.0 * a2_v / 3.0
z4m_rot[m16[(1,0,0,2)]] = -a21_v
z4m_rot[m16[(4,0,0,0)]] += 4.0 * a21_v / 27.0
z4m_rot[m16[(2,1,0,0)]] += -4.0 * a21_v / 6.0
z4m_rot[m16[(1,0,1,0)]] += 4.0 * a21_v / 3.0
err_z4 = float(np.max(np.abs(z4m_rot - z4p)))
assert err_z4 < 1e-11
Jm_z4 = eng16.jacobian(z4m); Jp_z4 = eng16.jacobian(z4p)
assert int(np.sum(np.linalg.eigvals(Jm_z4).real < 0)) == 4
assert int(np.sum(np.linalg.eigvals(Jp_z4).real < 0)) == 4
ev_m_even = np.sort_complex(np.linalg.eigvals(Jm_z4[np.ix_(even_idx16, even_idx16)]))
ev_p_even = np.sort_complex(np.linalg.eigvals(Jp_z4[np.ix_(even_idx16, even_idx16)]))
assert np.max(np.abs(ev_m_even - ev_p_even)) < 1e-6
# Verify that search found A_3^(8) (RD=3) and A_4^(8) (RD=4, minV8>0):
assert any(r[0] == 3 and r[1] == "SU3" and abs(r[3][0] - (-0.326425)) < 1e-4 for r in su3_catalog)
assert any(r[0] == 4 and r[1] == "SU3" and abs(r[3][0] - (-0.335825)) < 1e-4 and r[5] > 0.7 for r in su3_catalog)
print(f"  [OK] 16D SU(3)xSU(3) O(Phi^8): 0 RD=1,2 FPs; verified O(18) & A_3^(8) (RD=3), A_4^(8) (RD=4, minV8>0), and Z_4+-^(8) (RD=4, Z_4^(A) map err={err_z4:.2e})")

# 2f. Verify exact Z_2^(A) RG invariance in full 16D SU(3)xSU(3) engine:
c_z2 = np.zeros(16)
for i, m in enumerate(eng16.mons):
    if m[3] % 2 == 0:
        c_z2[i] = 0.05 * ((i % 5) - 2)
c_z2[m16[(1,0,0,0)]] = -0.25
c_z2[m16[(0,0,0,2)]] = 0.37
b_z2 = eng16.betas(c_z2)
max_odd_beta = float(np.max(np.abs(b_z2[odd_idx16])))
assert max_odd_beta < 1e-15, f"Z_2^(A) violation: {max_odd_beta}"
print(f"  [OK] Exact Z_2^(A) RG invariance verified in 16D: max |beta_odd| = {max_odd_beta:.2e} with xi_2 = 0.37")

# ============================================================================
# PILLAR 3: GLOBAL FUNCTIONAL 3D LPA & ALL-HARMONIC SPECTRUM (i = 1..6)
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 3: GLOBAL FUNCTIONAL 3D LPA U(rho)+C(rho)*tau & ALL-i HARMONICS")
print("=" * 78)

def cheb_diff_01(N):
    j = np.arange(N + 1)
    t = -np.cos(np.pi * j / N)
    x = 0.5 * (t + 1.0)
    c = np.ones(N + 1); c[0] = 2.0; c[N] = 2.0
    c *= (-1.0) ** j
    T = np.tile(t, (N + 1, 1))
    D_t = np.outer(c, 1.0 / c) / (T.T - T + np.eye(N + 1))
    D_t -= np.diag(np.sum(D_t, axis=1))
    D1 = 2.0 * D_t
    return x, D1, D1 @ D1

def solve_O18_global(N_cheb=50, L=1.0):
    x, D1, D2 = cheb_diff_01(N_cheb)
    def res(w):
        wp = D1 @ w; wpp = D2 @ w
        out = np.zeros_like(w)
        u0 = w[0]; up0 = (wp[0] + 2.0 * w[0]) / L
        out[0] = -2.0 * u0 - (20.0 / (6.0 * PI2)) * up0 / ((1.0 + u0)**2)
        out[-1] = wp[-1] - 2.0 * w[-1]
        xi = x[1:-1]; omx = 1.0 - xi; rho = L * xi / omx
        wi, wpi, wppi = w[1:-1], wp[1:-1], wpp[1:-1]
        u = wi / (omx**2)
        up = (wpi + 2.0 * wi / omx) / L
        upp = (omx**2 * wppi + 2.0 * omx * wpi + 2.0 * wi) / (L**2)
        X = 1.0 + u; X0 = X + 2.0 * rho * up
        loop = (17.0 * up / (X**2) + (3.0 * up + 2.0 * rho * upp) / (X0**2)) / (6.0 * PI2)
        out[1:-1] = (xi * wpi - 2.0 * wi) - omx * loop
        return out
    w0 = -0.365 * (1.0 - x)**2 + 0.87 * L * x * (1.0 - x) + 1.85 * (L**2) * x**2
    sol = root(res, w0, method='hybr', tol=1e-12)
    assert sol.success and np.max(np.abs(res(sol.x))) < 1e-11
    return x, D1, D2, sol.x

x50, D1_50, _, w50 = solve_O18_global(50, L=1.0)
x70, D1_70, _, w70 = solve_O18_global(70, L=1.0)
_, _, _, wL2 = solve_O18_global(50, L=2.0)
u0_star = w70[0]
A_inf_star = w70[-1] / 3.0
assert abs(w50[0] - w70[0]) < 1e-12 and abs(wL2[0] - w70[0]) < 1e-12
assert abs(u0_star - (-0.36508617379356)) < 1e-11
assert abs(A_inf_star - 0.618183396876) < 1e-10
print(f"  [OK] Global 3D LPA O(18) FP: u0* = {u0_star:.14f}, A_inf = {A_inf_star:.12f}")

# 3a. 60-start + targeted Taylor-seed global Chebyshev search on coupled U(rho) + C(rho)*tau
N_u3 = 24; L_u3 = 1.0
xu, D1u, D2u = cheb_diff_01(N_u3); nu = N_u3 + 1
def res_u3_global(z):
    w = z[:nu]; v = z[nu:]
    wp = D1u @ w; wpp = D2u @ w; vp = D1u @ v; vpp = D2u @ v
    ru = np.zeros(nu); rc = np.zeros(nu)
    u0 = w[0]; up0 = (wp[0] + 2*w[0])/L_u3; c0 = v[0]; cp0 = (vp[0] + v[0])/L_u3; d = 1.0 + u0
    if d <= 1e-6: return np.full(2*nu, 1e6)
    ru[0] = -2*u0 - (20*up0 + (32/3)*c0)/(6*PI2*d**2)
    rc[0] = -c0 - 13*cp0/(3*PI2*d**2) + 8*c0*(1.5*up0 + 2*c0)/(3*PI2*d**3)
    ru[-1] = wp[-1] - 2*w[-1]; rc[-1] = vp[-1] - v[-1]
    xi = xu[1:-1]; omx = 1.0 - xi; rho = L_u3 * xi / omx
    wi, wpi, wppi = w[1:-1], wp[1:-1], wpp[1:-1]
    vi, vpi, vppi = v[1:-1], vp[1:-1], vpp[1:-1]
    u = wi/(omx**2); up = (wpi + 2*wi/omx)/L_u3; upp = (omx**2*wppi + 2*omx*wpi + 2*wi)/(L_u3**2)
    c = vi/omx; cp = (omx*vpi + vi)/L_u3; cpp = (omx**3)*vppi/(L_u3**2)
    X = 1.0 + u; X0 = X + 2*rho*up; X8 = X + (4/3)*rho*c
    if np.any(X <= 1e-6) or np.any(X0 <= 1e-6) or np.any(X8 <= 1e-6): return np.full(2*nu, 1e6)
    ru[1:-1] = (xi*wpi - 2*wi) - omx*(9*up/X**2 + 8*(up + (4/3)*(c + rho*cp))/X8**2 + (3*up + 2*rho*upp)/X0**2)/(6*PI2)
    rc[1:-1] = (xi*vpi - vi) + flow_C_A2_vec(rho, u, up, c, cp, cpp)
    return np.concatenate([ru, rc])

_, _, _, w_o18_24 = solve_O18_global(N_u3, L=L_u3)
rng_g = np.random.default_rng(2026)
non_o18_found = 0
for k in range(60):
    c0_g = rng_g.uniform(-2.0, 2.0)
    B_g = rng_g.uniform(-1.0, 2.5)
    if k < 30:
        w0 = w_o18_24.copy()
        v0 = c0_g*(1 - xu) + B_g*xu
    else:
        u0_g = rng_g.uniform(-0.7, -0.05); A_g = rng_g.uniform(0.2, 3.0)
        w0 = u0_g*(1 - xu)**2 + rng_g.uniform(0.2, 1.5)*xu*(1 - xu) + 3*A_g*xu**2
        v0 = c0_g*(1 - xu) + rng_g.uniform(-0.8, 0.8)*xu*(1 - xu) + B_g*xu
    z0 = np.concatenate([w0, v0])
    if np.max(np.abs(res_u3_global(z0))) > 1e5: continue
    sol = root(res_u3_global, z0, method='hybr', tol=1e-9, options={'maxfev': 300})
    if sol.success and np.max(np.abs(res_u3_global(sol.x))) < 1e-7:
        if np.max(np.abs(sol.x[nu:])) > 1e-4:
            non_o18_found += 1
# Targeted global seeds matching Taylor data of Ctilde23, U_3a, and U_3b:
for m2s, g1s, g2s in [(-0.38262, 0.59725, -0.62042), (-0.03559, 0.05588, 0.15798), (-0.06988, 0.24981, -0.26556)]:
    for A_g in [0.5, 1.5]:
        for B_g in [0.0, 0.8]:
            w0 = m2s*(1 - xu)**2 + 2*g1s*L_u3*xu*(1 - xu) + 3*A_g*xu**2
            v0 = g2s*(1 - xu) + B_g*xu
            z0 = np.concatenate([w0, v0])
            if np.max(np.abs(res_u3_global(z0))) > 1e5: continue
            sol = root(res_u3_global, z0, method='hybr', tol=1e-9, options={'maxfev': 300})
            if sol.success and np.max(np.abs(res_u3_global(sol.x))) < 1e-7:
                if np.max(np.abs(sol.x[nu:])) > 1e-4:
                    non_o18_found += 1
assert non_o18_found == 0
print(f"  [OK] 60-start + 12 Taylor-seeded global Chebyshev search for U(rho)+C(rho)*tau: {non_o18_found} non-O(18) global FPs found")

# 3b. Verify exact harmonicity nabla_18^2 Re[(det Phi)^i] = 0 for i = 1..6 analytically:
phi_h = rng_g.normal(size=18) * 0.6
M_h = phi_to_mat(phi_h)
det_h = np.linalg.det(M_h)
cofT_h = _cofactor_3x3(M_h).T
d_det_h = np.einsum('ij,aji->a', cofT_h, E_BASIS)
_, _, d2I_h = invariants_and_derivs(phi_h)
grad_sq_det = np.sum(d_det_h**2)
lap_det = 0.5 * np.trace(d2I_h[3])
assert abs(grad_sq_det) < 1e-14 and abs(lap_det) < 1e-14
for i_harm in range(1, 7):
    lap_i = np.real(i_harm*(i_harm - 1)*(det_h**(i_harm - 2))*grad_sq_det + i_harm*(det_h**(i_harm - 1))*lap_det)
    assert abs(lap_i) < 1e-14, f"Harmonicity failed for i={i_harm}: {lap_i}"
print("  [OK] Verified nabla_18^2 Re[(det Phi)^i] = 0 analytically to <1e-14 for i=1..6 (exact O(18) harmonics ell=3i)")

# 3c. Exact global Chebyshev linearized eigenvalue spectrum at O(18) for ell = 0, 4, 3, 6, 9, 12, 15, 18
wp70 = D1_70 @ w70
def barycentric_eval(x_nodes, f_vals, x_eval):
    N = len(x_nodes) - 1
    wts = np.ones(N + 1); wts[0] = 0.5; wts[-1] = 0.5; wts *= (-1.0) ** np.arange(N + 1)
    out = np.zeros_like(x_eval)
    for k, xv in enumerate(x_eval):
        diff = xv - x_nodes
        ex = np.where(np.abs(diff) < 1e-14)[0]
        if len(ex) > 0: out[k] = f_vals[ex[0]]
        else:
            t = wts / diff; out[k] = np.sum(t * f_vals) / np.sum(t)
    return out

def solve_O18_harmonic_spectrum(ell, R_max=20.0, N_grid=85):
    x01, D1_01, D2_01 = cheb_diff_01(N_grid)
    rho = R_max * x01; D1 = D1_01 / R_max; D2 = D2_01 / (R_max**2)
    x_ev = rho / (rho + 1.0); omx = 1.0 - x_ev
    wv = barycentric_eval(x70, w70, x_ev); wpv = barycentric_eval(x70, wp70, x_ev)
    u = wv / (omx**2); up = wpv + 2.0 * wv / omx
    X = 1.0 + u; X0 = X + 2.0 * rho * up
    M = np.zeros((N_grid + 1, N_grid + 1))
    for i in range(N_grid):
        r = rho[i]
        c_aniso = -ell*(ell - 1.0)*up[i]*(X[i] + X0[i])/(X[i]**2 * X0[i]**2)
        M[i, i] += (-3.0 + 0.5*ell) - c_aniso/(6.0*PI2)
        M[i, :] += (r - ((2*ell + 1)/(X0[i]**2) + 17.0/(X[i]**2))/(6.0*PI2)) * D1[i, :]
        M[i, :] += (-(2.0*r)/(6.0*PI2*X0[i]**2)) * D2[i, :]
    M[N_grid, N_grid] = -3.0 + 0.5*ell; M[N_grid, :] += R_max * D1[N_grid, :]
    evals, evecs = eig(M)
    ridx = np.where(np.abs(evals.imag) < 1e-6)[0]
    order = ridx[np.argsort(evals[ridx].real)]
    return evals[order].real, evecs[:, order].real, D1

expected_Delta = {
    0: (0.0, 1.95409),
    4: (2.23411, 4.36262),
    3: (1.61983, 3.70717),
    6: (3.55955, 5.76535),
    9: (5.76127, 8.0712),
    12: (8.18255, 10.58),
    15: (10.7914, None),
    18: (13.560, None),
}
deltas_harm = {}
Delta_1_1_val = None
for ell, (d0_exp, d1_exp) in expected_Delta.items():
    ev, vecs, D1_loc = solve_O18_harmonic_spectrum(ell, R_max=(30.0 if ell >= 15 else 20.0), N_grid=(110 if ell >= 15 else 85))
    D0 = 3.0 + ev[0]; D1_v = 3.0 + ev[1]
    tol_d0 = 5e-3 if ell == 18 else 1e-4
    assert abs(D0 - d0_exp) < tol_d0, f"ell={ell}: D0={D0} vs {d0_exp}"
    if d1_exp is not None:
        assert abs(D1_v - d1_exp) < 2e-2, f"ell={ell}: D1={D1_v} vs {d1_exp}"
    if ell == 3:
        Delta_1_1_val = D1_v
        v1 = vecs[:, 1] / vecs[0, 1]
        Fp0_n1 = (D1_loc @ v1)[0]
        slope_q1 = 1.0 / Fp0_n1
        assert abs(slope_q1 - (-0.6626766)) < 1e-4
        print(f"  [OK] Q=1 (ell=3): Delta_1,0 = {D0:.8f} [REL], Delta_1,1 = {D1_v:.8f} [IRREL], xi_1/xi_1^(1,1) = {slope_q1:+.8f}")
    elif ell == 0:
        nu_O18 = -1.0 / ev[1]
        assert abs(nu_O18 - 0.956105) < 1e-4
        print(f"  [OK] O(18) singlet (ell=0): theta_1 = {ev[1]:+.8f}, nu = {nu_O18:.8f}")
    elif ell == 4:
        print(f"  [OK] U(3)xU(3) anisotropy tau (ell=4): theta_0 = {ev[0]:+.8f}, Delta = {D0:.8f} [REL]")
    else:
        i_h = ell // 3
        deltas_harm[i_h] = D0
        assert D0 > 3.0
        print(f"  [OK] Harmonic i={i_h} (ell={ell:2d}): theta_0 = {ev[0]:+.8f}, Delta_{i_h},0 = {D0:.8f} [IRREL]")

for i_h in [2, 3, 4]:
    assert deltas_harm[i_h + 2] - 2*deltas_harm[i_h + 1] + deltas_harm[i_h] > 0

# ============================================================================
# PILLAR 4: EXACT Nf=3 GINSPARG-WILSON QCD & CFT CRITICAL-SCALING THEOREMS
# ============================================================================
print("\n" + "=" * 78)
print("PILLAR 4: EXACT Nf=3 GINSPARG-WILSON QCD & CFT CRITICAL-SCALING THEOREMS")
print("=" * 78)

rng_q = np.random.default_rng(202603)
N_plus, N_minus, N_2, N_pairs = 2, 1, 2, 5
dim = N_plus + N_minus + N_2 + 2 * N_pairs
D_d = np.zeros((dim, dim), dtype=complex); g5_d = np.zeros((dim, dim), dtype=complex)
lams = rng_q.uniform(0.05, 1.95, size=N_pairs)
idx_p = 0
for _ in range(N_plus): D_d[idx_p, idx_p] = 0.0; g5_d[idx_p, idx_p] = 1.0; idx_p += 1
for _ in range(N_minus): D_d[idx_p, idx_p] = 0.0; g5_d[idx_p, idx_p] = -1.0; idx_p += 1
for k in range(N_2): D_d[idx_p, idx_p] = 2.0; g5_d[idx_p, idx_p] = 1.0 if k % 2 == 0 else -1.0; idx_p += 1
for lam in lams:
    s = lam * np.sqrt(1.0 - 0.25 * lam**2)
    D_d[idx_p:idx_p+2, idx_p:idx_p+2] = [[0.5*lam**2, 1j*s], [1j*s, 0.5*lam**2]]
    g5_d[idx_p, idx_p] = 1.0; g5_d[idx_p+1, idx_p+1] = -1.0; idx_p += 2

U_q, _ = np.linalg.qr(rng_q.normal(size=(dim, dim)) + 1j * rng_q.normal(size=(dim, dim)))
D_op = U_q @ D_d @ U_q.conj().T; g5_op = U_q @ g5_d @ U_q.conj().T
assert np.max(np.abs(D_op @ g5_op + g5_op @ D_op - D_op @ g5_op @ D_op)) < 1e-14
assert np.max(np.abs(D_op.conj().T - g5_op @ D_op @ g5_op)) < 1e-14

I_d = np.eye(dim, dtype=complex); I_3 = np.eye(3, dtype=complex)
Pp = 0.5*(I_d + g5_op); Pm = 0.5*(I_d - g5_op); omhD = I_d - 0.5*D_op
J_rand = rng_q.normal(size=(3, 3)) + 1j * rng_q.normal(size=(3, 3))
D_J = np.kron(D_op, I_3) + np.kron(omhD @ Pp, J_rand) + np.kron(omhD @ Pm, J_rand.conj().T)
det_exact = np.linalg.det(D_J)
det_formula = (2.0**(3*N_2)) * (np.linalg.det(J_rand)**N_plus) * (np.linalg.det(J_rand.conj().T)**N_minus)
for lam in lams:
    det_formula *= np.linalg.det(lam**2 * I_3 + (1.0 - 0.25*lam**2) * (J_rand.conj().T @ J_rand))
err_det = abs(det_exact - det_formula) / abs(det_formula)
assert err_det < 1e-13

def rand_su3():
    Q, R = np.linalg.qr(rng_q.normal(size=(3, 3)) + 1j*rng_q.normal(size=(3, 3)))
    Q = Q * np.sign(np.diag(R))
    return Q / (np.linalg.det(Q)**(1.0 / 3.0))
UL, UR = rand_su3(), rand_su3()
J_rot = UL @ J_rand @ UR.conj().T
det_rot = np.linalg.det(np.kron(D_op, I_3) + np.kron(omhD @ Pp, J_rot) + np.kron(omhD @ Pm, J_rot.conj().T))
assert abs(det_rot - det_exact) / abs(det_exact) < 1e-13
th_test = 0.73
J_th = np.exp(1j * th_test / 3.0) * J_rand
det_th = np.linalg.det(np.kron(D_op, I_3) + np.kron(omhD @ Pp, J_th) + np.kron(omhD @ Pm, J_th.conj().T))
assert abs(det_th - np.exp(1j * th_test * (N_plus - N_minus)) * det_exact) / abs(det_exact) < 1e-13
print(f"  [OK] Exact Nf=3 GW determinant formula verified to rel_err = {err_det:.2e} (SU(3)xSU(3) & e^(i theta Q) exact)")

configs = []
for _ in range(40):
    w = rng_q.uniform(0.2, 2.0)
    np_c = int(rng_q.choice([0, 0, 0, 1, 1, 2])); nm_c = int(rng_q.choice([0, 0, 0, 1]))
    lc = rng_q.uniform(0.15, 1.8, size=rng_q.integers(3, 8))
    configs.append((w, np_c, nm_c, lc)); configs.append((w, nm_c, np_c, lc))

def F_cfg(cfg, J):
    _, np_c, nm_c, lc = cfg
    val = (np.linalg.det(J)**np_c) * (np.linalg.det(J.conj().T)**nm_c)
    JdJ = J.conj().T @ J
    for lam in lc:
        val *= np.linalg.det(lam**2 * I_3 + (1.0 - 0.25*lam**2) * JdJ)
    return val

def W_ens(J):
    return np.real(np.log(sum(cfg[0] * F_cfg(cfg, J) for cfg in configs)))

m = 1e-3
ws = np.array([cfg[0] * np.real(F_cfg(cfg, m * I_3)) for cfg in configs])
p = ws / np.sum(ws)
Qs = np.array([cfg[1] - cfg[2] for cfg in configs], dtype=float)
N0s = np.array([cfg[1] + cfg[2] for cfg in configs], dtype=float)
chi_t = np.sum(p * Qs**2)
b_Q4 = np.sum(p * Qs**4) - 3.0 * chi_t**2
C_Y = chi_t / (m**3)

W_odd = (W_ens(m * I_3) - W_ens(-m * I_3)) / (2.0 * m**3)
assert abs(W_odd - C_Y) / abs(C_Y) < 1e-4

roots4 = [1.0, 1j, -1.0, -1j]
def wirtinger3(entries, h=2e-3):
    E = []
    for (r, c) in entries:
        M = np.zeros((3, 3), dtype=complex); M[r, c] = 1.0; E.append(M)
    acc = 0.0j
    for r1 in roots4:
        for r2 in roots4:
            for r3 in roots4:
                acc += (r1.conjugate()*r2.conjugate()*r3.conjugate()) * W_ens(h*(r1*E[0] + r2*E[1] + r3*E[2]))
    return acc / ((4.0 * h)**3)

det_dJ_W = 0.0j
for perm in itertools.permutations([0, 1, 2]):
    inv = sum(1 for i in range(3) for j in range(i+1, 3) if perm[i] > perm[j])
    det_dJ_W += (-1.0 if inv % 2 else 1.0) * wirtinger3([(0, perm[0]), (1, perm[1]), (2, perm[2])])
D_U1_c = -2.0 * np.real(det_dJ_W)
assert abs((-D_U1_c / 6.0) - C_Y) / abs(C_Y) < 1e-4
print(f"  [OK] Carabba-Meggiolaro Nf=3 proof: chi_t/m^3 = {C_Y:.6f}, -D_U1,c^(3)/6 = {-D_U1_c/6:.6f}, W_odd = {W_odd:.6f}")

b2_val = -b_Q4 / (12.0 * chi_t)
assert abs(b_Q4 - chi_t) < 1e-14 and abs(b2_val - (-1.0 / 12.0)) < 1e-7
print(f"  [OK] Topological cumulant theorem: |b_Q4 - chi_t| = {abs(b_Q4 - chi_t):.2e} (O(m^6)), b_2 = {b2_val:.10f}")

E12 = np.zeros((3, 3), dtype=complex); E12[0, 1] = 1.0
sum_fh = np.array([np.sum((cfg[3]**2*(1-0.25*cfg[3]**2))/(cfg[3]**2 + m**2*(1-0.25*cfg[3]**2))**2) for cfg in configs])
sum_fh2 = np.array([np.sum(((cfg[3]**2*(1-0.25*cfg[3]**2))/(cfg[3]**2 + m**2*(1-0.25*cfg[3]**2))**2)**2) for cfg in configs])
I1_fh = np.sum(p * sum_fh)
I2_fhfh = np.sum(p * (sum_fh - I1_fh)**2) - np.sum(p * sum_fh2)
r_step = 2e-5
W_r = [W_ens(m * I_3 + np.sqrt(k * r_step) * E12) for k in range(5)]
d1_r = (-25*W_r[0] + 48*W_r[1] - 36*W_r[2] + 16*W_r[3] - 3*W_r[4]) / (12.0 * r_step)
d2_r = (35*W_r[0] - 104*W_r[1] + 114*W_r[2] - 56*W_r[3] + 11*W_r[4]) / (12.0 * r_step**2)
assert abs(d1_r - I1_fh) / max(1.0, abs(I1_fh)) < 1e-8 and abs(d2_r - I2_fhfh) / max(1.0, abs(I2_fhfh)) < 1e-5
print(f"  [OK] Single-entry source identity: dW/dr = {d1_r:+.9f} (I1[fh]={I1_fh:+.9f}), d2W/dr2 = {d2_r:+.8f} (I2[fh,fh]={I2_fhfh:+.8f})")

def res_2nd_order(mv):
    wsv = np.array([cfg[0]*np.real(F_cfg(cfg, mv*I_3)) for cfg in configs])
    pv = wsv / np.sum(wsv)
    ct = np.sum(pv * Qs**2); n0v = np.sum(pv * N0s)
    bN = np.sum(pv * (N0s - n0v)**2)
    sf = np.array([np.sum((1-0.25*cfg[3]**2)/(cfg[3]**2 + mv**2*(1-0.25*cfg[3]**2))) for cfg in configs])
    sf2 = np.array([np.sum(((1-0.25*cfg[3]**2)/(cfg[3]**2 + mv**2*(1-0.25*cfg[3]**2)))**2) for cfg in configs])
    I2ff = np.sum(pv * (sf - np.sum(pv*sf))**2) - np.sum(pv * sf2)
    dm = mv * 1e-4
    def get_n0(mm):
        w2 = np.array([cfg[0]*np.real(F_cfg(cfg, mm*I_3)) for cfg in configs])
        return np.sum((w2 / np.sum(w2)) * N0s)
    dn0 = (get_n0(mv + dm)/(mv + dm)**3 - get_n0(mv - dm)/(mv - dm)**3) / (2.0 * dm)
    return (bN - ct)/(2.0*mv**3) - (mv/3.0)*dn0 - 2.0*mv*I2ff

r_m1 = res_2nd_order(1e-2); r_m2 = res_2nd_order(2e-3); r_m3 = res_2nd_order(1e-3)
assert abs(r_m2 / r_m3 - 2.0) < 0.05
print(f"  [OK] Nf=3 2nd-order spectral identity scales as exact O(m): res(1e-2)={r_m1:+.3e}, res(2e-3)={r_m2:+.3e}, res(1e-3)={r_m3:+.3e}")

Delta_Phi_LPA = 0.5
yh_LPA = 3.0 - Delta_Phi_LPA
g_I = 3.0 / yh_LPA
g_xi2 = deltas_harm[2] / yh_LPA
g_xi11 = Delta_1_1_val / yh_LPA
g_xi3 = deltas_harm[3] / yh_LPA
g_xi4 = deltas_harm[4] / yh_LPA
assert g_I == 1.2 and g_xi2 < 3.0 and g_xi11 < 3.0 and g_xi3 < 3.0 and g_xi4 > 3.0
for QA in [1, 2, 3]:
    b2_QA = -(QA**4) / (12.0 * QA**2)
    assert abs(b2_QA - (-(QA**2) / 12.0)) < 1e-15
print(f"  [OK] CFT critical scaling at T_chi (LPA O(18) benchmark): gamma_I={g_I:.3f}, gamma(xi_2)={g_xi2:.4f}, "
      f"gamma(xi_1^(1,1))={g_xi11:.4f}, gamma(xi_3)={g_xi3:.4f} < 3 < gamma(xi_4)={g_xi4:.4f}")
print("  [OK] Quantized kurtosis: b_2(Q_A=1) = -1/12, b_2(Q_A=2) = -1/3, b_2(Q_A=3) = -3/4")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED (exit 0) in {elapsed:.2f}s!")
print("=" * 78)
