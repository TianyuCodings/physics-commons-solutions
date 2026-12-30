#!/usr/bin/env python3
"""
Standalone verification script for PC-000426 (Revision Round 2):
  "Quantum nonlinear response of cavity-coupled solution-processed emitters"

Dependencies: Python 3 stdlib, numpy, scipy only (zero network access).
Verifies every analytical theorem, lower-polariton vs. detuning-optimized phase boundary,
both reviewer counterexamples & exact non-LP identities (zero-detuning interference
gamma* < gamma boundary in exact rational arithmetic; dispersive (1+4C)/(1+C)^2 limit;
exact zero-dephasing lower-polariton formula), expanded 7-platform room-temperature
single-CQD plasmonic audit, 5-level perovskite EFSR model, Cagnon-Trouche existing-cavity
vs. redesign hardware-requirement sweeps (mirror coupling eta_c, cavity vibration jitter
sigma/kappa, extra pure dephasing gamma*_ext), N-emitter Tavis-Cummings scaling, and
PMC13632752 quantitative audit reported in SOLUTION.md, README.md, and CHANGES.md.
"""
import time
from fractions import Fraction
from math import factorial
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.optimize import brentq, minimize, minimize_scalar

TRAPZ = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz


# ==============================================================================
# CORE OPEN-QUANTUM-SYSTEM SOLVERS (PERTURBATIVE + INDEPENDENT FULL SPARSE)
# ==============================================================================
def D_super(O, I):
    """Lindblad dissipator superoperator D[O] rho = O rho O^dag - 1/2 {O^dag O, rho}."""
    OdO = O.conj().T @ O
    return (sparse.kron(O.conj(), O, format='csc')
            - 0.5 * sparse.kron(I, OdO, format='csc')
            - 0.5 * sparse.kron(OdO.T, I, format='csc'))


def make_3ls_solver(g, kappa, gamma_X, gamma_star,
                    Delta_XX=0.0, gamma_Auger=0.0, eta_XX=1.0,
                    gamma_XX_rad=None, xi_open=0.0):
    """
    Precompute detuning-independent operators for the exact weak-drive (Omega -> 0)
    3-level CQD (|G>, |X>, |XX>) steady-state Lindblad solver.
    Set eta_XX = 0.0 for an exact 2-level emitter (Pauli-blocked trion or chiral cavity).
    """
    if gamma_XX_rad is None:
        gamma_XX_rad = 2.0 * gamma_X

    a = np.zeros((6, 6), dtype=complex)
    a[0, 1] = 1.0; a[1, 3] = np.sqrt(2.0); a[2, 4] = 1.0
    s1 = np.zeros((6, 6), dtype=complex)
    s1[0, 2] = 1.0; s1[1, 4] = 1.0
    s2 = np.zeros((6, 6), dtype=complex)
    s2[2, 5] = 1.0
    pX = np.zeros((6, 6), dtype=complex)
    pX[2, 2] = 1.0; pX[4, 4] = 1.0
    pXX = np.zeros((6, 6), dtype=complex)
    pXX[5, 5] = 1.0

    E_plus = a + xi_open * (s1 + eta_XX * s2)
    Em = E_plus.conj().T
    EmEp = Em @ E_plus
    Em2Ep2 = Em @ Em @ E_plus @ E_plus
    Xd = E_plus + Em

    jumps = [
        (kappa, a),
        (gamma_X, s1),
        (gamma_XX_rad + gamma_Auger, s2),
        (gamma_star, pX + 2.0 * pXX),
    ]

    sec0, sec1 = [0], [1, 2]
    sec2 = [3, 4] if eta_XX == 0.0 else [3, 4, 5]
    n2 = len(sec2)

    def diss_block(ik, ib):
        nk, nb = len(ik), len(ib)
        Ik, Ib = np.eye(nk, dtype=complex), np.eye(nb, dtype=complex)
        L = np.zeros((nk * nb, nk * nb), dtype=complex)
        for rate, O in jumps:
            if rate == 0.0:
                continue
            OdO = O.conj().T @ O
            L -= 0.5 * rate * (np.kron(Ib, OdO[np.ix_(ik, ik)]) + np.kron(OdO[np.ix_(ib, ib)].T, Ik))
            Ok, Ob = O[np.ix_(ik, ik)], O[np.ix_(ib, ib)]
            if np.any(Ok) and np.any(Ob):
                L += rate * np.kron(Ob.conj(), Ok)
        return L

    D10 = diss_block(sec1, sec0)
    D11 = diss_block(sec1, sec1)
    D20 = diss_block(sec2, sec0)
    D21 = diss_block(sec2, sec1)
    D22 = diss_block(sec2, sec2)

    H1_base = np.array([[0.0, g], [g, 0.0]], dtype=complex)
    if n2 == 2:
        H2_base = np.array([[0.0, np.sqrt(2.0) * g],
                            [np.sqrt(2.0) * g, 0.0]], dtype=complex)
    else:
        H2_base = np.array([[0.0, np.sqrt(2.0) * g, 0.0],
                            [np.sqrt(2.0) * g, 0.0, eta_XX * g],
                            [0.0, eta_XX * g, -Delta_XX]], dtype=complex)

    I1 = np.eye(2, dtype=complex)
    I2 = np.eye(n2, dtype=complex)
    L10_base = -1j * H1_base + D10
    L11_base = -1j * (np.kron(I1, H1_base) - np.kron(H1_base.T, I1)) + D11
    L20_base = -1j * H2_base + D20
    L21_base = -1j * (np.kron(I1, H2_base) - np.kron(H1_base.T, I2)) + D21
    L22_base = -1j * (np.kron(I2, H2_base) - np.kron(H2_base.T, I2)) + D22

    # Precompute drive sub-blocks (avoids full 6x6 matrix multiplies per call)
    X10 = Xd[np.ix_(sec1, sec0)]
    X01 = Xd[np.ix_(sec0, sec1)]
    X21 = Xd[np.ix_(sec2, sec1)]
    X12 = Xd[np.ix_(sec1, sec2)]
    EmEp_11 = EmEp[np.ix_(sec1, sec1)]
    Em2Ep2_22 = Em2Ep2[np.ix_(sec2, sec2)]
    Ep_01 = E_plus[np.ix_(sec0, sec1)]
    rhs10 = (1j * X10).reshape(-1, order='F')

    idx1 = np.arange(2)
    idx11 = np.arange(4)
    idx2 = np.arange(n2)
    idx21 = np.arange(2 * n2)
    idx22 = np.arange(n2 * n2)

    def solve(d_c, d_a):
        e1 = np.array([d_c, d_a], dtype=complex)
        if n2 == 2:
            e2 = np.array([2.0 * d_c, d_c + d_a], dtype=complex)
        else:
            e2 = np.array([2.0 * d_c, d_c + d_a, 2.0 * d_a], dtype=complex)

        L10 = L10_base.copy()
        L10[idx1, idx1] -= 1j * e1
        r10 = np.linalg.solve(L10, rhs10).reshape((2, 1), order='F')
        r01 = r10.conj().T

        L11 = L11_base.copy()
        L11[idx11, idx11] -= 1j * (e1[:, None] - e1[None, :]).reshape(-1, order='F')
        rhs11 = (1j * (X10 @ r01 - r10 @ X01)).reshape(-1, order='F')
        r11 = np.linalg.solve(L11, rhs11).reshape((2, 2), order='F')

        L20 = L20_base.copy()
        L20[idx2, idx2] -= 1j * e2
        rhs20 = (1j * (X21 @ r10)).reshape(-1, order='F')
        r20 = np.linalg.solve(L20, rhs20).reshape((n2, 1), order='F')

        L21 = L21_base.copy()
        L21[idx21, idx21] -= 1j * (e2[:, None] - e1[None, :]).reshape(-1, order='F')
        rhs21 = (1j * (X21 @ r11 - r20 @ X01)).reshape(-1, order='F')
        r21 = np.linalg.solve(L21, rhs21).reshape((n2, 2), order='F')
        r12 = r21.conj().T

        L22 = L22_base.copy()
        L22[idx22, idx22] -= 1j * (e2[:, None] - e2[None, :]).reshape(-1, order='F')
        rhs22 = (1j * (X21 @ r12 - r21 @ X12)).reshape(-1, order='F')
        r22 = np.linalg.solve(L22, rhs22).reshape((n2, n2), order='F')

        I1_val = float(np.real(np.sum(EmEp_11.T * r11)))
        I2_val = float(np.real(np.sum(Em2Ep2_22.T * r22)))
        E_coh = complex((Ep_01 @ r10)[0, 0])
        f_coh = (abs(E_coh)**2) / I1_val
        return I2_val / (I1_val**2), I1_val, f_coh, E_coh

    return solve


def g2_3ls_pert(g, kappa, gamma_X, gamma_star, d_c, d_a,
                Delta_XX=0.0, gamma_Auger=0.0, eta_XX=1.0,
                gamma_XX_rad=None, xi_open=0.0):
    """Single-point wrapper around make_3ls_solver."""
    return make_3ls_solver(g, kappa, gamma_X, gamma_star,
                           Delta_XX=Delta_XX, gamma_Auger=gamma_Auger,
                           eta_XX=eta_XX, gamma_XX_rad=gamma_XX_rad,
                           xi_open=xi_open)(d_c, d_a)


def g2_3ls_full_sparse(g, kappa, gamma_X, gamma_star, d_c, d_a,
                       Delta_XX=0.0, gamma_Auger=0.0, eta_XX=1.0,
                       Omega=1e-4, N_cav=4):
    """Independent full sparse steady-state Lindblad solver on (N_cav+1) x (2 or 3) Hilbert space."""
    nc = N_cav + 1
    ne = 2 if eta_XX == 0.0 else 3
    Ic = sparse.eye(nc, format='csc')
    Ie = sparse.eye(ne, format='csc')
    dim = nc * ne
    I_tot = sparse.eye(dim, format='csc')
    a_c = sparse.diags(np.sqrt(np.arange(1, nc)), 1, shape=(nc, nc), format='csc')
    a = sparse.kron(a_c, Ie, format='csc')

    def ketbra(i, j):
        M = np.zeros((ne, ne), dtype=complex)
        M[i, j] = 1.0
        return sparse.kron(Ic, sparse.csc_matrix(M), format='csc')

    s1 = ketbra(0, 1)
    pX = ketbra(1, 1)
    H = d_c * (a.conj().T @ a) + d_a * pX + Omega * (a + a.conj().T)
    if ne == 2:
        H = H + g * (a.conj().T @ s1 + a @ s1.conj().T)
        N_exc = pX
    else:
        s2 = ketbra(1, 2)
        pXX = ketbra(2, 2)
        H = H + (2.0 * d_a - Delta_XX) * pXX
        sig = s1 + eta_XX * s2
        H = H + g * (a.conj().T @ sig + a @ sig.conj().T)
        N_exc = pX + 2.0 * pXX

    L = -1j * (sparse.kron(I_tot, H, format='csc') - sparse.kron(H.T, I_tot, format='csc'))
    L = L + kappa * D_super(a, I_tot) + gamma_X * D_super(s1, I_tot) + gamma_star * D_super(N_exc, I_tot)
    if ne == 3:
        L = L + (2.0 * gamma_X + gamma_Auger) * D_super(ketbra(1, 2), I_tot)

    L_lil = L.tolil()
    tr_row = np.zeros(dim * dim, dtype=complex)
    for i in range(dim):
        tr_row[i * dim + i] = 1.0
    L_lil[0, :] = tr_row
    rhs = np.zeros(dim * dim, dtype=complex); rhs[0] = 1.0
    rho = spsolve(L_lil.tocsc(), rhs).reshape((dim, dim), order='F')
    n1 = np.real(np.trace((a.conj().T @ a).toarray() @ rho))
    n2 = np.real(np.trace((a.conj().T @ a.conj().T @ a @ a).toarray() @ rho))
    return n2 / (n1**2), n1 / (Omega**2)


def solve_linear_fraction(A, b):
    """Exact Gaussian elimination over Q (fractions.Fraction) for zero-roundoff checks."""
    n = len(b)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    for col in range(n):
        piv = next(r for r in range(col, n) if M[r][col] != 0)
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= pv
        for r in range(n):
            if r != col and M[r][col] != 0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def exact_g2_zero_detuning_Q(g, kap, gam, gs):
    """Exact rational steady-state weak-drive g^(2)(0) of a 2LS at Delta_c = Delta_a = 0."""
    g, kap, gam, gs = Fraction(g), Fraction(kap), Fraction(gam), Fraction(gs)
    Gam = gam + gs
    u1, v1 = solve_linear_fraction([[kap / 2, g], [-g, Gam / 2]], [1, 0])
    nc, pe, w1 = solve_linear_fraction([
        [kap, 0, 2 * g],
        [0, gam, -2 * g],
        [-g, g, (kap + Gam) / 2],
    ], [2 * u1, 0, v1])
    x2, y2 = solve_linear_fraction([[kap, g], [-2 * g, (kap + Gam) / 2]], [u1, v1])
    p1, p2, p3, p4 = solve_linear_fraction([
        [-3 * kap / 2, -g, g, 0],
        [2 * g, -(kap + Gam / 2), 0, -g],
        [-g, 0, -(kap + Gam / 2), g],
        [0, g, -2 * g, -(kap / 2 + gam)],
    ], [nc + x2, w1 + y2, -w1, pe])
    A, _, _ = solve_linear_fraction([
        [2 * kap, 0, 4 * g],
        [0, kap + gam, -4 * g],
        [g, -g, -(3 * kap + Gam) / 2],
    ], [-4 * p1, -2 * p4, p2 - p3])
    return (2 * A) / (nc * nc)


def make_perovskite_solver(g, kappa, Gamma_rad, gamma_star,
                           coupled_state='b', T_K=4.0,
                           Delta1=0.48, Delta2=0.15, r_efsr=0.64,
                           Delta_XX=25.0, gamma_Auger=0.0, eta_XX=1.0):
    """
    Precomputed exact weak-drive steady-state Lindblad solver for a 5-level orthorhombic
    CsPbBr3 pQD (|G>, bright triplet {|b>, |Z>, |a>}, biexciton |XX>) with acoustic-phonon
    EFSR (Sverko et al., arXiv:2609.07739, 2026) coupled to a linearly polarized cavity mode,
    supporting arbitrary cavity detuning d_c = w_c - w_L and emitter detuning d_a = w_X - w_L.
    """
    kB = 0.08617333262

    def nB(dE):
        if T_K <= 1e-6:
            return 0.0
        x = dE / (kB * T_K)
        return 0.0 if x > 500.0 else 1.0 / (np.exp(x) - 1.0)

    E_bare = np.array([0.0, 0.0, Delta1, Delta1 + Delta2, 0.0])
    idx_c = 1 if coupled_state == 'b' else 3
    E_shift = E_bare[idx_c]
    dE_triplet = [E_bare[i] - E_shift for i in [1, 2, 3]]
    s1_c = 1 + idx_c
    s2_c = 5 + idx_c
    dim = 10

    a = np.zeros((dim, dim), dtype=complex)
    a[0, 1] = 1.0; a[1, 5] = np.sqrt(2.0)
    a[2, 6] = 1.0; a[3, 7] = 1.0; a[4, 8] = 1.0
    Xd = a + a.T

    jumps = [(kappa, a)]
    for m in range(3):
        sm = np.zeros((dim, dim), dtype=complex)
        sm[0, 2 + m] = 1.0; sm[1, 6 + m] = 1.0
        jumps.append((Gamma_rad, sm))
    gXX_each = (2.0 * Gamma_rad + gamma_Auger) / 3.0
    for m in range(3):
        smx = np.zeros((dim, dim), dtype=complex)
        smx[2 + m, 9] = 1.0
        jumps.append((gXX_each, smx))

    N_exc_op = np.zeros((dim, dim), dtype=complex)
    for k_idx in [2, 3, 4, 6, 7, 8]:
        N_exc_op[k_idx, k_idx] = 1.0
    N_exc_op[9, 9] = 2.0
    jumps.append((gamma_star, N_exc_op))

    gamma0 = r_efsr * Gamma_rad
    for lo, hi, dE in [(0, 1, Delta1), (1, 2, Delta2), (0, 2, Delta1 + Delta2)]:
        nb = nB(dE)
        O_down = np.zeros((dim, dim), dtype=complex)
        O_down[2 + lo, 2 + hi] = 1.0; O_down[6 + lo, 6 + hi] = 1.0
        jumps.append((gamma0 * (nb + 1.0), O_down))
        if nb > 0.0:
            jumps.append((gamma0 * nb, O_down.T.copy()))

    sec0, sec1, sec2 = [0], [1, 2, 3, 4], [5, 6, 7, 8, 9]

    def diss_block(ik, ib):
        nk, nb = len(ik), len(ib)
        Ik, Ib = np.eye(nk, dtype=complex), np.eye(nb, dtype=complex)
        L = np.zeros((nk * nb, nk * nb), dtype=complex)
        for rate, O in jumps:
            if rate == 0.0:
                continue
            OdO = O.conj().T @ O
            L -= 0.5 * rate * (np.kron(Ib, OdO[np.ix_(ik, ik)]) + np.kron(OdO[np.ix_(ib, ib)].T, Ik))
            Ok, Ob = O[np.ix_(ik, ik)], O[np.ix_(ib, ib)]
            if np.any(Ok) and np.any(Ob):
                L += rate * np.kron(Ob.conj(), Ok)
        return L

    D10 = diss_block(sec1, sec0)
    D11 = diss_block(sec1, sec1)
    D20 = diss_block(sec2, sec0)
    D21 = diss_block(sec2, sec1)
    D22 = diss_block(sec2, sec2)

    H_const = np.zeros((dim, dim), dtype=complex)
    H_const[2, 2], H_const[3, 3], H_const[4, 4] = dE_triplet
    H_const[1, s1_c] = H_const[s1_c, 1] = g
    H_const[6, 6], H_const[7, 7], H_const[8, 8] = dE_triplet
    H_const[9, 9] = -Delta_XX
    H_const[5, s2_c] = H_const[s2_c, 5] = np.sqrt(2.0) * g
    H_const[s2_c, 9] = H_const[9, s2_c] = eta_XX * g

    H1_base = H_const[np.ix_(sec1, sec1)]
    H2_base = H_const[np.ix_(sec2, sec2)]
    I1 = np.eye(4, dtype=complex)
    I2 = np.eye(5, dtype=complex)
    L10_base = -1j * H1_base + D10
    L11_base = -1j * (np.kron(I1, H1_base) - np.kron(H1_base.T, I1)) + D11
    L20_base = -1j * H2_base + D20
    L21_base = -1j * (np.kron(I1, H2_base) - np.kron(H1_base.T, I2)) + D21
    L22_base = -1j * (np.kron(I2, H2_base) - np.kron(H2_base.T, I2)) + D22

    X10 = Xd[np.ix_(sec1, sec0)]
    X01 = Xd[np.ix_(sec0, sec1)]
    X21 = Xd[np.ix_(sec2, sec1)]
    X12 = Xd[np.ix_(sec1, sec2)]
    rhs10 = (1j * X10).reshape(-1, order='F')

    idx1 = np.arange(4)
    idx11 = np.arange(16)
    idx2 = np.arange(5)
    idx21 = np.arange(20)
    idx22 = np.arange(25)
    sc_local = s1_c - 1

    def solve(d_c, d_a=None, need_n2=True):
        if d_a is None:
            d_a = d_c
        e1 = np.array([d_c, d_a, d_a, d_a], dtype=complex)
        L10 = L10_base.copy()
        L10[idx1, idx1] -= 1j * e1
        r10 = np.linalg.solve(L10, rhs10).reshape((4, 1), order='F')
        r01 = r10.conj().T

        L11 = L11_base.copy()
        L11[idx11, idx11] -= 1j * (e1[:, None] - e1[None, :]).reshape(-1, order='F')
        rhs11 = (1j * (X10 @ r01 - r10 @ X01)).reshape(-1, order='F')
        r11 = np.linalg.solve(L11, rhs11).reshape((4, 4), order='F')

        n_cav = float(np.real(r11[0, 0]))
        p_coupled = float(np.real(r11[sc_local, sc_local]))
        p_shelved = float(sum(np.real(r11[k, k]) for k in [1, 2, 3] if k != sc_local))
        a0 = complex(r10[0, 0])
        if not need_n2:
            return None, n_cav, None, p_coupled, p_shelved, a0

        e2 = np.array([2.0 * d_c, d_c + d_a, d_c + d_a, d_c + d_a, 2.0 * d_a], dtype=complex)
        L20 = L20_base.copy()
        L20[idx2, idx2] -= 1j * e2
        rhs20 = (1j * (X21 @ r10)).reshape(-1, order='F')
        r20 = np.linalg.solve(L20, rhs20).reshape((5, 1), order='F')

        L21 = L21_base.copy()
        L21[idx21, idx21] -= 1j * (e2[:, None] - e1[None, :]).reshape(-1, order='F')
        rhs21 = (1j * (X21 @ r11 - r20 @ X01)).reshape(-1, order='F')
        r21 = np.linalg.solve(L21, rhs21).reshape((5, 4), order='F')
        r12 = r21.conj().T

        L22 = L22_base.copy()
        L22[idx22, idx22] -= 1j * (e2[:, None] - e2[None, :]).reshape(-1, order='F')
        rhs22 = (1j * (X21 @ r12 - r21 @ X12)).reshape(-1, order='F')
        r22 = np.linalg.solve(L22, rhs22).reshape((5, 5), order='F')
        n2_cav = 2.0 * float(np.real(r22[0, 0]))
        return n2_cav / (n_cav**2), n_cav, n2_cav, p_coupled, p_shelved, a0

    return solve


def g2_perovskite_triplet_efsr(g, kappa, Gamma_rad, gamma_star, d_c,
                               coupled_state='b', T_K=4.0,
                               Delta1=0.48, Delta2=0.15, r_efsr=0.64,
                               Delta_XX=25.0, gamma_Auger=0.0, eta_XX=1.0):
    """Single-point resonant-cavity wrapper (d_a = d_c) around make_perovskite_solver."""
    g2, n_cav, _, p_c, p_s, a0 = make_perovskite_solver(
        g, kappa, Gamma_rad, gamma_star, coupled_state=coupled_state, T_K=T_K,
        Delta1=Delta1, Delta2=Delta2, r_efsr=r_efsr,
        Delta_XX=Delta_XX, gamma_Auger=gamma_Auger, eta_XX=eta_XX
    )(d_c, d_c, need_n2=True)
    return g2, n_cav, p_c, p_s, a0


def g2_perovskite_full_sparse(g, kappa, Gamma_rad, gamma_star, d_c,
                              coupled_state='b', T_K=4.0,
                              Delta1=0.48, Delta2=0.15, r_efsr=0.64,
                              Delta_XX=2.0, gamma_Auger=0.0, eta_XX=1.0,
                              Omega=3e-5, N_cav=3):
    """Independent full sparse steady-state Lindblad solver for 5-level CsPbBr3 pQD."""
    kB = 0.08617333262

    def nB(dE):
        if T_K <= 1e-6:
            return 0.0
        x = dE / (kB * T_K)
        return 0.0 if x > 500.0 else 1.0 / (np.exp(x) - 1.0)

    nc, ne = N_cav + 1, 5
    dim = nc * ne
    Ic = sparse.eye(nc, format='csc')
    Ie = sparse.eye(ne, format='csc')
    I_tot = sparse.eye(dim, format='csc')
    a_c = sparse.diags(np.sqrt(np.arange(1, nc)), 1, shape=(nc, nc), format='csc')
    a = sparse.kron(a_c, Ie, format='csc')

    def ketbra(i, j):
        M = np.zeros((ne, ne), dtype=complex)
        M[i, j] = 1.0
        return sparse.kron(Ic, sparse.csc_matrix(M), format='csc')

    idx_c = 1 if coupled_state == 'b' else 3
    E_bare = np.array([0.0, 0.0, Delta1, Delta1 + Delta2, 0.0])
    E_shift = E_bare[idx_c]
    E_rot = [0.0,
             d_c + (E_bare[1] - E_shift),
             d_c + (E_bare[2] - E_shift),
             d_c + (E_bare[3] - E_shift),
             2.0 * d_c - Delta_XX]

    H = d_c * (a.conj().T @ a) + Omega * (a + a.conj().T)
    for j in range(1, 5):
        H = H + E_rot[j] * ketbra(j, j)
    sig_c = ketbra(0, idx_c) + eta_XX * ketbra(idx_c, 4)
    H = H + g * (a.conj().T @ sig_c + a @ sig_c.conj().T)

    L = -1j * (sparse.kron(I_tot, H, format='csc') - sparse.kron(H.T, I_tot, format='csc'))
    L = L + kappa * D_super(a, I_tot)
    for m in [1, 2, 3]:
        L = L + Gamma_rad * D_super(ketbra(0, m), I_tot)
    gXX_each = (2.0 * Gamma_rad + gamma_Auger) / 3.0
    for m in [1, 2, 3]:
        L = L + gXX_each * D_super(ketbra(m, 4), I_tot)
    N_exc = ketbra(1, 1) + ketbra(2, 2) + ketbra(3, 3) + 2.0 * ketbra(4, 4)
    L = L + gamma_star * D_super(N_exc, I_tot)

    gamma0 = r_efsr * Gamma_rad
    for lo, hi, dE in [(1, 2, Delta1), (2, 3, Delta2), (1, 3, Delta1 + Delta2)]:
        nb = nB(dE)
        L = L + gamma0 * (nb + 1.0) * D_super(ketbra(lo, hi), I_tot)
        if nb > 0.0:
            L = L + gamma0 * nb * D_super(ketbra(hi, lo), I_tot)

    L_lil = L.tolil()
    tr_row = np.zeros(dim * dim, dtype=complex)
    for i in range(dim):
        tr_row[i * dim + i] = 1.0
    L_lil[0, :] = tr_row
    rhs = np.zeros(dim * dim, dtype=complex); rhs[0] = 1.0
    rho = spsolve(L_lil.tocsc(), rhs).reshape((dim, dim), order='F')
    n1 = np.real(np.trace((a.conj().T @ a).toarray() @ rho))
    n2 = np.real(np.trace((a.conj().T @ a.conj().T @ a @ a).toarray() @ rho))
    return n2 / (n1**2), n1 / (Omega**2)


def make_N_emitter_perm_inv_solver(N, g1, kap, gam, gs, N_cav=10):
    """Prebuild drive-independent Liouvillian for N identical 2LS with local gam, gs."""
    states = []
    idx_of = {}
    for n00 in range(N + 1):
        for n01 in range(N + 1 - n00):
            for n10 in range(N + 1 - n00 - n01):
                n11 = N - n00 - n01 - n10
                idx_of[(n00, n01, n10, n11)] = len(states)
                states.append((n00, n01, n10, n11))
    ne = len(states)
    nc = N_cav + 1
    mult = np.array([
        factorial(N) // (factorial(s[0]) * factorial(s[1]) * factorial(s[2]) * factorial(s[3]))
        for s in states
    ], dtype=float)

    def idx(m, n, si):
        return (m * nc + n) * ne + si

    def build_E_op(transitions):
        E = np.zeros((ne, ne), dtype=complex)
        for si, s in enumerate(states):
            for a, b, coeff in transitions:
                if s[a] > 0:
                    if a == b:
                        E[si, si] += coeff * s[a]
                    else:
                        sp = list(s)
                        sp[a] -= 1
                        sp[b] += 1
                        E[idx_of[tuple(sp)], si] += coeff * (s[b] + 1)
        return E

    E_Lm = sparse.csc_matrix(build_E_op([(2, 0, 1.0), (3, 1, 1.0)]))
    E_Lp = sparse.csc_matrix(build_E_op([(0, 2, 1.0), (1, 3, 1.0)]))
    E_Rm = sparse.csc_matrix(build_E_op([(0, 1, 1.0), (2, 3, 1.0)]))
    E_Rp = sparse.csc_matrix(build_E_op([(1, 0, 1.0), (3, 2, 1.0)]))
    E_dec = build_E_op([(3, 0, 1.0), (3, 3, -1.0), (1, 1, -0.5), (2, 2, -0.5)])
    E_deph = build_E_op([(1, 1, -0.5), (2, 2, -0.5)])
    E_diss = sparse.csc_matrix(gam * E_dec + gs * E_deph)
    I_e = sparse.eye(ne, format='csc')

    Ic = sparse.eye(nc, format='csc')
    a_c = sparse.diags(np.sqrt(np.arange(1, nc)), 1, shape=(nc, nc), format='csc')
    ad_c = a_c.conj().T
    n_c = ad_c @ a_c
    C_La = sparse.kron(a_c, Ic, format='csc')
    C_Lad = sparse.kron(ad_c, Ic, format='csc')
    C_Ra = sparse.kron(Ic, a_c.T, format='csc')
    C_Rad = sparse.kron(Ic, ad_c.T, format='csc')
    C_I = sparse.eye(nc * nc, format='csc')
    C_diss = kap * (sparse.kron(a_c, ad_c.T, format='csc')
                    - 0.5 * sparse.kron(n_c, Ic, format='csc')
                    - 0.5 * sparse.kron(Ic, n_c.T, format='csc'))
    C_drv_unit = -1j * ((C_La + C_Lad) - (C_Ra + C_Rad))

    L0 = (sparse.kron(C_diss, I_e, format='csc')
          + sparse.kron(C_I, E_diss, format='csc')
          - 1j * g1 * (sparse.kron(C_Lad, E_Lm, format='csc')
                       + sparse.kron(C_La, E_Lp, format='csc')
                       - sparse.kron(C_Rad, E_Rm, format='csc')
                       - sparse.kron(C_Ra, E_Rp, format='csc')))
    L_drv = sparse.kron(C_drv_unit, I_e, format='csc')

    dim_tot = nc * nc * ne
    tr_row = np.zeros(dim_tot, dtype=complex)
    diag_si = [(si, mult[si]) for si, s in enumerate(states) if s[1] == 0 and s[2] == 0]
    for m in range(nc):
        for si, w in diag_si:
            tr_row[idx(m, m, si)] = w

    L0_lil = L0.tolil()
    L0_lil[0, :] = tr_row
    L0_csc = L0_lil.tocsc()
    L_drv_lil = L_drv.tolil()
    L_drv_lil[0, :] = 0.0
    L_drv_csc = L_drv_lil.tocsc()
    rhs = np.zeros(dim_tot, dtype=complex); rhs[0] = 1.0

    def solve(n_empty):
        Omega = 0.5 * kap * np.sqrt(n_empty)
        x = spsolve(L0_csc + Omega * L_drv_csc, rhs, permc_spec='NATURAL')
        a_exp = 0.0j
        n_cav = 0.0
        p_top = 0.0
        for si, w in diag_si:
            for m in range(nc - 1):
                a_exp += np.sqrt(m + 1) * w * x[idx(m + 1, m, si)]
            for m in range(nc):
                n_cav += m * w * np.real(x[idx(m, m, si)])
            p_top += w * np.real(x[idx(nc - 1, nc - 1, si)])
        a_emp = -2j * Omega / kap
        r_coh = np.real(1.0 - 2.0 * (a_exp / a_emp))
        return r_coh, n_cav, p_top

    return solve


def solve_N_emitters_full_tensor(N, g1, kap, gam, gs, n_empty, N_cav=8):
    """Independent full 2^N tensor-product steady-state Lindblad solver (for N=1, 2 cross-check)."""
    nc = N_cav + 1
    ne = 2**N
    dim = nc * ne
    Ic = sparse.eye(nc, format='csc')
    Ie = sparse.eye(ne, format='csc')
    I_tot = sparse.eye(dim, format='csc')
    a_c = sparse.diags(np.sqrt(np.arange(1, nc)), 1, shape=(nc, nc), format='csc')
    a = sparse.kron(a_c, Ie, format='csc')
    s_m = sparse.csc_matrix([[0.0, 1.0], [0.0, 0.0]], dtype=complex)
    p_e = sparse.csc_matrix([[0.0, 0.0], [0.0, 1.0]], dtype=complex)
    I2 = sparse.eye(2, format='csc')
    sm_list, pe_list = [], []
    for k in range(N):
        op_m, op_p = sparse.eye(1, format='csc'), sparse.eye(1, format='csc')
        for j in range(N):
            op_m = sparse.kron(op_m, s_m if j == k else I2, format='csc')
            op_p = sparse.kron(op_p, p_e if j == k else I2, format='csc')
        sm_list.append(sparse.kron(Ic, op_m, format='csc'))
        pe_list.append(sparse.kron(Ic, op_p, format='csc'))
    J_minus = sum(sm_list)
    Omega = 0.5 * kap * np.sqrt(n_empty)
    H = g1 * (a.conj().T @ J_minus + a @ J_minus.conj().T) + Omega * (a + a.conj().T)
    L = -1j * (sparse.kron(I_tot, H, format='csc') - sparse.kron(H.T, I_tot, format='csc'))
    L = L + kap * D_super(a, I_tot)
    for k in range(N):
        L = L + gam * D_super(sm_list[k], I_tot) + gs * D_super(pe_list[k], I_tot)
    L_lil = L.tolil()
    tr_row = np.zeros(dim * dim, dtype=complex)
    for i in range(dim):
        tr_row[i * dim + i] = 1.0
    L_lil[0, :] = tr_row
    rhs = np.zeros(dim * dim, dtype=complex); rhs[0] = 1.0
    rho = spsolve(L_lil.tocsc(), rhs).reshape((dim, dim), order='F')
    a_exp = np.trace(a.toarray() @ rho)
    a_emp = -2j * Omega / kap
    return np.real(1.0 - 2.0 * (a_exp / a_emp))


# ==============================================================================
# VERIFICATION SECTION 1: THEOREM 1 (2LS PHOTON BLOCKADE & NON-LP BOUNDARIES)
# ==============================================================================
def verify_section_1():
    print("=" * 80)
    print("SECTION 1: THEOREM 1 -- 2LS PHOTON BLOCKADE, LP SCOPE & NON-LP REGIMES")
    print("=" * 80)
    # 1A: Independent full sparse cross-checks (including both reviewer counterexamples)
    for label, pars, om_sp in [
        ("2LS strong LP",   (3.0, 1.0, 0.2, 1.5, 3.0, 3.0, 0.0, 0.0, 0.0), 2e-4),
        ("2LS intermed LP", (1.15, 1.0, 0.05, 0.7, 1.15, 1.15, 0.0, 0.0, 0.0), 2e-4),
        ("3LS biexciton",   (2.5, 1.0, 0.1, 1.2, 2.5, 2.5, 0.8, 0.3, 1.0), 1.5e-3),
        ("Counterex (a)",   (0.05, 1.0, 0.01, 1e-4, 0.0, 0.0, 0.0, 0.0, 0.0), 1e-5),
        ("Counterex (b)",   (0.8, 1.0, 0.01, 1.0, 3.107111, 0.369755, 0.0, 0.0, 0.0), 1e-4),
    ]:
        g, kap, gam, gs, dc, da, Dxx, gA, eta = pars
        g2_p, I1_p, _, _ = g2_3ls_pert(g, kap, gam, gs, dc, da, Delta_XX=Dxx, gamma_Auger=gA, eta_XX=eta)
        g2_s, I1_s = g2_3ls_full_sparse(g, kap, gam, gs, dc, da, Delta_XX=Dxx, gamma_Auger=gA, eta_XX=eta, Omega=om_sp)
        rel_g2 = abs(g2_p - g2_s) / abs(g2_s)
        rel_I1 = abs(I1_p - I1_s) / abs(I1_s)
        print(f"  Cross-check [{label:15s}]: pert={g2_p:.8f}, sparse={g2_s:.8f} (rel={rel_g2:.2e}, I1_rel={rel_I1:.2e})")
        assert g2_s > 0.0 and rel_g2 < 5e-5 and rel_I1 < 5e-5

    # 1B: Exact Theorem 1 large-g lower-polariton proof & 18x dephasing protection
    def g2_thm1(g, kap, gam, gs):
        return ((kap + gam) / (8.0 * (3.0 * kap + gam) * g**2)) * (
            18.0 * (kap + gam) * (3.0 * kap + gam) + (33.0 * kap + 13.0 * gam) * gs + 3.0 * gs**2
        )

    for kap, gam, gs in [(1.0, 0.4, 2.3), (1.0, 0.0, 1.0), (1.0, 0.0, 100.0), (2.7, 1.3, 5.1)]:
        n_c = 4.0 / ((kap + gam) * (kap + gam + gs))
        c11 = -n_c * (kap + gam) / (kap + gam + gs)
        val_D = (3.0 * kap * (2.0 * n_c - c11)
                 + (kap + 0.5 * (gam + gs)) * 0.5 * (3.0 * n_c - 7.0 * c11)
                 + 0.75 * (kap + 2.0 * gam) * (3.0 * n_c - c11))
        SA_SB_g2 = val_D - 4.0 * (kap + gam) * n_c - 0.5 * gam * n_c
        A_g2 = (SA_SB_g2 - 0.5 * (kap + gam) * c11) / (3.0 * kap + gam)
        g2_proof = 2.0 * A_g2 / (n_c**2)
        g2_exact = g2_thm1(1.0, kap, gam, gs)
        assert abs(g2_proof - g2_exact) / g2_exact < 1e-14

    # Verify Step 4 bare-basis N=2 equations directly (signs + elimination)
    kap_t, gam_t, gs_t, g_t = 1.3, 0.4, 2.1, 1e4
    H1_t = np.array([[g_t, g_t], [g_t, g_t]], dtype=complex)
    H2_t = np.array([[2.0 * g_t, np.sqrt(2.0) * g_t], [np.sqrt(2.0) * g_t, 2.0 * g_t]], dtype=complex)
    I1_t = np.eye(2, dtype=complex)
    r10_t = np.linalg.solve(-1j * H1_t + np.diag([-0.5 * kap_t, -0.5 * (gam_t + gs_t)]), np.array([1j, 0.0])).reshape((2, 1))
    L11_t = -1j * (np.kron(I1_t, H1_t) - np.kron(H1_t.T, I1_t)) - np.diag([kap_t, 0.5 * (kap_t + gam_t + gs_t), 0.5 * (kap_t + gam_t + gs_t), gam_t])
    X10_t = np.array([[1.0], [0.0]])
    r11_t = np.linalg.solve(L11_t, (1j * (X10_t @ r10_t.conj().T - r10_t @ X10_t.T)).reshape(-1, order='F')).reshape((2, 2), order='F')
    X21_t = np.array([[np.sqrt(2.0), 0.0], [0.0, 1.0]])
    r20_t = np.linalg.solve(-1j * H2_t + np.diag([-kap_t, -0.5 * (kap_t + gam_t + gs_t)]), (1j * (X21_t @ r10_t)).reshape(-1)).reshape((2, 1))
    L21_t = -1j * (np.kron(I1_t, H2_t) - np.kron(H1_t.T, I1_t)) - np.diag([1.5 * kap_t, kap_t + 0.5 * (gam_t + gs_t), kap_t + 0.5 * (gam_t + gs_t), 0.5 * kap_t + gam_t])
    r21_t = np.linalg.solve(L21_t, (1j * (X21_t @ r11_t - r20_t @ X10_t.T)).reshape(-1, order='F')).reshape((2, 2), order='F')
    S_t = -1j * (X21_t @ r21_t.conj().T - r21_t @ X21_t.T)
    L22_t = -1j * (np.kron(I1_t, H2_t) - np.kron(H2_t.T, I1_t)) - np.diag([2.0 * kap_t, 0.5 * (3.0 * kap_t + gam_t + gs_t), 0.5 * (3.0 * kap_t + gam_t + gs_t), kap_t + gam_t])
    r22_t = np.linalg.solve(L22_t, (-S_t).reshape(-1, order='F')).reshape((2, 2), order='F')
    A_t, B_t, C_t = r22_t[0, 0].real, r22_t[1, 1].real, r22_t[0, 1]
    assert abs(2.0 * kap_t * A_t + 2.0 * np.sqrt(2.0) * g_t * C_t.imag - S_t[0, 0].real) < 1e-13
    assert abs((kap_t + gam_t) * B_t - 2.0 * np.sqrt(2.0) * g_t * C_t.imag - S_t[1, 1].real) < 1e-13
    assert abs(0.5 * (3.0 * kap_t + gam_t + gs_t) * C_t + 1j * np.sqrt(2.0) * g_t * (B_t - A_t) - S_t[0, 1]) < 1e-13

    g_big = 1e5
    for kap, gam, gs in [(1.0, 0.0, 0.0), (1.0, 0.0, 1.0), (1.0, 0.0, 10.0), (1.0, 0.0, 100.0),
                         (1.0, 1.0, 0.0), (1.0, 1.0, 2.5), (1.0, 3.0, 7.0)]:
        g2_num = g2_3ls_pert(g_big, kap, gam, gs, g_big, g_big, eta_XX=0.0)[0]
        g2_ana = g2_thm1(g_big, kap, gam, gs)
        g2_nh = 9.0 * (kap + gam + gs)**2 / (4.0 * g_big**2)
        rel = abs(g2_num - g2_ana) / g2_ana
        print(f"  Thm 1 (k={kap}, g_rad={gam}, g*={gs:5.1f}): g^2*g2={g_big**2*g2_num:10.4f} vs {g_big**2*g2_ana:10.4f} (rel={rel:.2e}, NH/exact={g2_nh/g2_ana:5.2f}x)")
        assert rel < 1e-6
    assert abs(g2_thm1(1.0, 1.0, 0.0, 1000.0) - (1009.0 * 1002.0) / 8.0) < 1e-10
    assert abs((9.0 / 4.0) / (1.0 / 8.0) - 18.0) < 1e-15

    # 1C: Exact zero-dephasing lower-polariton formula (Delta_c = Delta_a = g, gamma = gamma* = 0)
    print("\n  1C. Exact zero-dephasing LP formula & non-LP counterexamples:")
    for g in [0.2, 0.5, 1.0 / np.sqrt(2.0), 1.0, np.sqrt((11.0 + 5.0 * np.sqrt(5.0)) / 8.0), 3.0]:
        num = g2_3ls_pert(g, 1.0, 0.0, 0.0, g, g, eta_XX=0.0)[0]
        ana = (36.0 * g**2 + 1.0) / (16.0 * g**4 + 28.0 * g**2 + 1.0)
        assert abs(num - ana) < 1e-13
    g_lp0_1 = 1.0 / np.sqrt(2.0)
    g_lp0_05 = np.sqrt((11.0 + 5.0 * np.sqrt(5.0)) / 8.0)
    print(f"    Exact LP (gam=gs=0): crosses 1 at g/k = 1/sqrt(2) = {g_lp0_1:.6f}, crosses 0.5 at {g_lp0_05:.6f}")

    # Reviewer Counterexample (a): zero-detuning quantum-interference blockade at finite gamma > gamma*
    g2_a_00, I1_a_00, fc_a_00, _ = g2_3ls_pert(0.05, 1.0, 0.01, 1e-4, 0.0, 0.0, eta_XX=0.0)
    g2_a_lp = g2_3ls_pert(0.05, 1.0, 0.01, 1e-4, 0.05, 0.05, eta_XX=0.0)[0]
    g2_a_Q = float(exact_g2_zero_detuning_Q(Fraction(1, 20), Fraction(1), Fraction(1, 100), Fraction(1, 10000)))
    assert abs(g2_a_00 - g2_a_Q) < 1e-14 and abs(g2_a_00 - 0.076892) < 1e-5 and g2_a_lp > 1.01
    print(f"    Counterexample (a) [gam=0.01, gs=1e-4, g=0.05]: g2(0,0) = {g2_a_00:.6f} (I1/Iemp={I1_a_00/4.0:.4f}, fcoh={fc_a_00:.4f}) vs LP = {g2_a_lp:.6f}")

    # Exact rational verification of O(g^4) zero-detuning expansion & exact gamma* = gamma boundary
    g_tiny = Fraction(1, 10**20)
    for kap_q, gam_q, gs_q in [
        (Fraction(1), Fraction(1, 10), Fraction(0)),
        (Fraction(1), Fraction(1, 10), Fraction(1, 20)),
        (Fraction(1), Fraction(1, 10), Fraction(1, 10)),
        (Fraction(1), Fraction(1, 10), Fraction(3, 10)),
        (Fraction(3, 2), Fraction(2, 5), Fraction(7, 13)),
    ]:
        val_q = exact_g2_zero_detuning_Q(g_tiny, kap_q, gam_q, gs_q)
        c4_exact = (val_q - 1) / (g_tiny**4)
        c4_ana = -32 * (gam_q - gs_q) / (kap_q * gam_q * (gam_q + gs_q)**2 * (kap_q + gam_q + gs_q))
        assert abs(float(c4_exact - c4_ana)) < 1e-30
    # At gamma* >= gamma, verify O(g^4) vanishes at equality with O(g^6) > 0, and g^(2)(0,0) > 1 across all g > 0
    for gam_q in [Fraction(1, 100), Fraction(1, 10), Fraction(1)]:
        val_eq = exact_g2_zero_detuning_Q(Fraction(1, 10**10), Fraction(1), gam_q, gam_q)
        assert val_eq > 1
    for gam_q in [Fraction(1, 1000), Fraction(1, 100), Fraction(1, 10), Fraction(1)]:
        for mult_q in [Fraction(1), Fraction(3, 2), Fraction(10)]:
            gs_q = gam_q * mult_q
            for g_q in [Fraction(1, 1000), Fraction(1, 20), Fraction(1, 2), Fraction(2), Fraction(20)]:
                assert exact_g2_zero_detuning_Q(g_q, Fraction(1), gam_q, gs_q) > 1
    print("    Exact Q-arithmetic O(g^4) zero-detuning expansion verified to < 1e-30 (exact gamma* < gamma boundary; gamma*>=gamma > 1 across all tested g).")

    # Reviewer Counterexample (b): off-resonant detuning optimization at gamma* = kappa, g = 0.8*kappa < 1.2538*kappa
    s_b01 = make_3ls_solver(0.8, 1.0, 0.01, 1.0, eta_XX=0.0)
    res_b01 = minimize(lambda x: s_b01(x[0], x[1])[0], [3.11, 0.37], method='Nelder-Mead',
                       options={'xatol': 1e-9, 'fatol': 1e-11})
    dc_b, da_b = res_b01.x
    g2_b_01, I1_b_01, _, _ = s_b01(dc_b, da_b)
    g2_b_01_lp = s_b01(0.8, 0.8)[0]
    g2_b_0, I1_b_0, _, _ = g2_3ls_pert(0.8, 1.0, 0.0, 1.0, 3.11, 0.37, eta_XX=0.0)
    g2_b_0_lp = g2_3ls_pert(0.8, 1.0, 0.0, 1.0, 0.8, 0.8, eta_XX=0.0)[0]
    assert abs(dc_b - 3.1071) < 1e-3 and abs(da_b - 0.3698) < 1e-3 and abs(g2_b_01 - 0.950629) < 1e-5
    assert abs(g2_b_0 - 0.914824) < 1e-5 and g2_b_01_lp > 1.34 and g2_b_0_lp > 1.34
    print(f"    Counterexample (b) [gs=1.0, g=0.8]: gam=0.01 global min g2={g2_b_01:.6f} at (Dc={dc_b:.4f}, Da={da_b:.4f}, I1/Iemp={I1_b_01/4.0:.4f}); "
          f"gam=0 at (3.11,0.37) g2={g2_b_0:.6f} (I1/Iemp={I1_b_0/4.0:.4f}); LP={g2_b_0_lp:.4f}/{g2_b_01_lp:.4f}")

    # Exact dispersive limit (Delta_c -> inf, Delta_a = g^2/Delta_c):
    # Gamma_cav = (kappa + gamma + gamma*) g^2 / Delta_c^2 (Auffeves dephasing-assisted cavity transfer),
    # C_eff(Delta_c) = [Gamma_cav / (gamma + Gamma_cav)] * C, g2_disp = (1 + 4 C_eff) / (1 + C_eff)^2.
    dc_disp = 1e4
    for kap_d, gs_d, g_d, r_gam in [
        (1.0, 0.1, 0.5, 0.0), (1.0, 0.5, 0.5, 0.0), (1.0, 1.0, 1.0 / np.sqrt(2.0), 0.0),
        (1.0, 1.0, 0.8, 0.0), (1.0, 1.0, 1.0, 0.0), (1.0, 1.0, np.sqrt(0.25 * (3.0 + np.sqrt(10.0))), 0.0),
        (1.0, 2.0, 1.5, 0.0), (1.0, 5.0, 3.0, 0.0),
        (1.0, 1.0, 0.8, 0.5), (1.0, 1.0, 0.8, 1.0), (1.0, 1.0, 1.0, 1.0),
        (1.5, 2.5, 1.2, 0.7), (0.5, 0.3, 0.9, 2.0),
    ]:
        gam_d = r_gam * ((kap_d + gs_d) * g_d**2 / dc_disp**2)
        Gam_cav = (kap_d + gam_d + gs_d) * g_d**2 / dc_disp**2
        C_d = 4.0 * g_d**2 / (kap_d * (gam_d + gs_d))
        C_eff_d = C_d * (Gam_cav / (gam_d + Gam_cav))
        ana_d = (1.0 + 4.0 * C_eff_d) / (1.0 + C_eff_d)**2
        num_d = g2_3ls_pert(g_d, kap_d, gam_d, gs_d, dc_disp, g_d**2 / dc_disp, eta_XX=0.0)[0]
        assert abs(num_d - ana_d) / ana_d < 5e-6
    g2_disp_08 = (1.0 + 4.0 * 2.56) / (1.0 + 2.56)**2
    print(f"    Exact dispersive limit (Dc->inf, Da=g^2/Dc, both gam=0 and finite gam~Gamma_cav): (1+4*C_eff)/(1+C_eff)^2 verified to < 5e-6 "
          f"(at gam=0: g2<1 for C>2, g2<0.5 for C>3+sqrt(10)={3+np.sqrt(10):.4f}; at gs=1,g=0.8: {g2_disp_08:.6f}).")
    print("  [PASS] Section 1 verified.")


# ==============================================================================
# VERIFICATION SECTION 2: THEOREM 2 (BIEXCITON FLOOR & 7-PLATFORM PLASMONIC AUDIT)
# ==============================================================================
def verify_section_2():
    print("\n" + "=" * 80)
    print("SECTION 2: THEOREM 2 -- BIEXCITON FLOOR, HARMONIC COLLAPSE & 7-PLATFORM AUDIT")
    print("=" * 80)

    # 2A: Exact harmonic collapse at Delta_XX = (2 - eta_XX^2)*g
    for eta in [1.0, 0.8, 0.5]:
        g = 100.0
        Dxx_harm = (2.0 - eta**2) * g
        H2 = np.array([[0.0, np.sqrt(2.0) * g, 0.0],
                       [np.sqrt(2.0) * g, 0.0, eta * g],
                       [0.0, eta * g, -Dxx_harm]])
        evals = np.sort(np.linalg.eigvalsh(H2))
        assert abs(evals[0] - (-2.0 * g)) < 1e-12
        g2_harm_0 = g2_3ls_pert(g, 1.0, 0.0, 0.0, g, g, Delta_XX=Dxx_harm, eta_XX=eta)[0]
        g2_zero_0 = g2_3ls_pert(g, 1.0, 0.0, 0.0, g, g, Delta_XX=0.0, eta_XX=eta)[0]
        g2_harm_d = g2_3ls_pert(g, 1.0, 0.0, 0.5, g, g, Delta_XX=Dxx_harm, eta_XX=eta)[0]
        print(f"  Harmonic collapse (eta={eta:.1f}, Dxx={(2-eta**2):.2f}g): E_2- = {evals[0]:.2f}, "
              f"g2(gs=0)={g2_harm_0:.6f} (exact 1.0), g2(gs=0.5)={g2_harm_d:.4f} >> g2(Dxx=0,gs=0)={g2_zero_0:.2e}")
        assert abs(g2_harm_0 - 1.0) < 1e-4 and g2_harm_d > 500.0 * g2_zero_0 and g2_zero_0 < 1e-3

    # 2B: Exact general-(eta_XX, gamma_Auger, Delta_XX, delta_ca) dark-state floor (g -> inf)
    def g2_floor_analytic(kap, gs, eta, Delta_XX=0.0, d_ca=0.0, gamma_Auger=0.0):
        D = 2.0 + eta**2
        Delta_dark = -(2.0 * Delta_XX + (2.0 - eta**2) * d_ca) / D
        Gamma_coh = ((5.0 * eta**2 + 2.0) * kap + (eta**2 + 10.0) * gs + 4.0 * gamma_Auger) / (4.0 * D)
        r_d = 4.0 * eta**2 * gs / (D**2)
        gam_p = (kap * (6.0 + eta**2) + gamma_Auger * eta**2) / (2.0 * D)
        gam_0 = (2.0 * eta**2 * kap + 2.0 * gamma_Auger) / D
        num = eta**2 * (gam_p + r_d) + 2.0 * r_d
        den = gam_0 * (gam_p + r_d) + 2.0 * r_d * gam_p
        return (eta**2 * kap * gs / (D**2)) * (num / den) * (Gamma_coh / (Gamma_coh**2 + Delta_dark**2))

    g_big = 1e6
    for kap, gs, eta, Dxx, dca, gA in [
        (1.0, 1.0, 1.0, 0.0, 0.0, 0.0),
        (1.0, 2.5, 1.0, 0.7, 0.4, 0.0),
        (1.0, 1.3, 0.8, 0.5, -0.3, 0.0),
        (1.0, 0.7, 0.5, 1.2, 0.6, 0.4),
        (1.0, 3.0, 1.2, 0.0, 0.0, 2.0),
        (1.0, 1.0, 0.6, 0.0, 0.0, 5.0),
    ]:
        dc = 0.5 * dca + np.sqrt(g_big**2 + 0.25 * dca**2)
        da = dc - dca
        g2_num = g2_3ls_pert(g_big, kap, 0.0, gs, dc, da, Delta_XX=Dxx, gamma_Auger=gA, eta_XX=eta)[0]
        g2_ana = g2_floor_analytic(kap, gs, eta, Dxx, dca, gA)
        rel = abs(g2_num - g2_ana) / g2_ana
        print(f"  Floor (gs={gs}, eta={eta}, Dxx={Dxx}, dca={dca}, gA={gA}): num={g2_num:.8f}, ana={g2_ana:.8f} (rel={rel:.2e})")
        assert rel < 1e-5
    assert abs(g2_floor_analytic(1.0, 1.0, 1.0) - 5.0 / 57.0) < 1e-15
    assert abs(g2_floor_analytic(1.0, 1e6, 1.0) - 4.0 / 33.0) < 1e-6

    # 2C: Exact 2LS vs 3LS phase boundaries across gamma*/kappa (LP driving vs d_ca=0 opt vs dispersive benchmark)
    print("\n  Phase boundaries (gamma_X -> 0, Delta_XX = 0, eta_XX = 1):")
    print(f"  {'gs/k':5s} | {'2LS LP<1':8s} | {'2LS LP<.5':9s} | {'2LS d0<1':8s} | {'2LS d0<.5':9s} | {'disp<1':7s} | {'disp<.5':7s} | {'3LS LP<1':8s} | {'3LS LP<.5':9s} | {'C_c(2LP)':8s} | {'C_c(3LP)':8s} | {'g2_inf':7s}")
    for gs in [0.0, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
        kap, gam = 1.0, 1e-8
        g2_1 = brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, eta_XX=0.0)[0] - 1.0, 0.1, 30.0)
        g2_05 = brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, eta_XX=0.0)[0] - 0.5, 0.1, 30.0)

        def min_2ls_dca0(g):
            s = make_3ls_solver(g, kap, gam, gs, eta_XX=0.0)
            grid = np.linspace(0.0, 3.0 * max(g, kap), 61)
            vs = [s(dc, dc)[0] for dc in grid]
            i0 = int(np.argmin(vs))
            res = minimize_scalar(lambda dc: s(dc, dc)[0],
                                  bounds=(grid[max(0, i0 - 1)], grid[min(len(grid) - 1, i0 + 1)]), method='bounded')
            return res.fun

        g2_d0_1 = 0.0 if gs == 0.0 else brentq(lambda g: min_2ls_dca0(g) - 1.0, 0.05, 30.0)
        g2_d0_05 = brentq(lambda g: min_2ls_dca0(g) - 0.5, 0.1, 30.0)
        g_disp_1 = np.sqrt(0.5 * kap * gs)
        g_disp_05 = np.sqrt(0.25 * (3.0 + np.sqrt(10.0)) * kap * gs)
        g3_1 = brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, Delta_XX=0.0, eta_XX=1.0)[0] - 1.0, 0.1, 40.0)
        g3_05 = brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, Delta_XX=0.0, eta_XX=1.0)[0] - 0.5, 0.1, 60.0)
        C2 = np.inf if gs == 0.0 else 4.0 * g2_05**2 / (kap * gs)
        C3 = np.inf if gs == 0.0 else 4.0 * g3_05**2 / (kap * gs)
        g2_inf = g2_floor_analytic(kap, gs, 1.0)
        print(f"  {gs:5.1f} | {g2_1:8.4f} | {g2_05:9.4f} | {g2_d0_1:8.4f} | {g2_d0_05:9.4f} | {g_disp_1:7.4f} | {g_disp_05:7.4f} | {g3_1:8.4f} | {g3_05:9.4f} | {C2:8.2f} | {C3:8.2f} | {g2_inf:7.5f}")
        if gs == 0.0:
            assert abs(g2_1 - 1.0 / np.sqrt(2.0)) < 1e-4
            assert abs(g2_05 - np.sqrt((11.0 + 5.0 * np.sqrt(5.0)) / 8.0)) < 1e-4
            assert abs(g3_1 - 1.0) < 1e-4
        if gs == 1.0:
            assert abs(g2_1 - 1.2538) < 1e-3
            assert abs(g2_05 - 2.2956) < 1e-3
            assert abs(g2_d0_1 - 0.8107) < 1e-3
            assert abs(g2_d0_05 - 1.9580) < 1e-3
            assert abs(g_disp_1 - 0.7071) < 1e-4
            assert abs(g_disp_05 - 1.2412) < 1e-4
            assert abs(g3_05 - 5.5424) < 1e-3
            assert abs(C3 / C2 - 5.83) < 0.02

    # 2D: Expanded 7-platform room-temperature single-CQD plasmonic audit (primary texts verified verbatim)
    print("\n  Expanded 7-Platform Room-Temperature Single-CQD Plasmonic Audit (gamma_Auger=0.03 meV):")
    platforms = [
        ("Santhosh 2016 (bowtie, 1 QD max)",        120.0, 385.0, 130.0, 2e-5,  20.0, True),
        ("Gross 2018 (slit, neut g*=114, -20)",     110.0,  78.0, 114.0, 2e-5, -20.0, True),
        ("Gross 2018 (slit, neut opt g*=57)",       110.0,  78.0,  57.0, 2e-5, -20.0, False),
        ("Gross 2018 (slit, trion g_c=44)",          44.0,  78.0, 114.0, 2e-5, -20.0, False),
        ("Leng 2018 (NPoM, g*=70 meV)",             115.0, 100.0,  70.0, 2e-5,  20.0, True),
        ("Leng 2018 (NPoM, opt g*=40 meV)",         115.0, 100.0,  40.0, 2e-5,  20.0, False),
        ("Park 2019 (Tip, Fig2A g_JC=71.5)",         71.5, 126.0,  97.0, 2e-5,  20.0, True),
        ("Park 2019 (Tip, max Fig3A g=81.5)",        81.5, 126.0,  97.0, 2e-5,  20.0, True),
        ("S. Hu 2024 (NPoM, mean g=100)",           100.0, 150.0,  90.0, 2e-5,  20.0, True),
        ("S. Hu 2024 (NPoM, +1sig g=122.5)",        122.5, 150.0,  90.0, 2e-5,  20.0, True),
        ("S. Hu 2024 (NPoM, tail g=150)",           150.0, 150.0,  90.0, 2e-5,  20.0, True),
        ("Friedrich 2025 (Au slit, g=50)",           50.0, 100.0,  56.0, 2e-5,  20.0, True),
        ("Qin 2025 (Au slit, S1 mean 72.4)",         72.4, 128.9, 111.4, 2e-5,  20.0, True),
        ("Qin 2025 (Au slit, S1 max-g 76.0)",        76.0, 128.9, 128.0, 2e-5,  20.0, True),
        ("Qin 2025 (Au slit, S1/F1f comp)",          76.0, 109.8, 101.8, 2e-5,  20.0, True),
    ]
    def min_d0_refined(solver, g, kap):
        lim = 3.0 * max(g, kap)
        dcs = np.linspace(-lim, lim, 241)
        vs = [solver(dc, dc)[0] for dc in dcs]
        i0 = int(np.argmin(vs))
        res = minimize_scalar(lambda dc: solver(dc, dc)[0],
                              bounds=(dcs[max(0, i0 - 1)], dcs[min(len(dcs) - 1, i0 + 1)]), method='bounded')
        return min(vs[i0], float(res.fun))

    def min_bounded_refined(solver, g, kap):
        I_emp = 4.0 / kap**2
        dca_lim = 1.5 * kap
        dc_lim = 3.0 * max(g, kap)
        dcas = np.linspace(-dca_lim, dca_lim, 31)
        dcs_b = np.linspace(-dc_lim, dc_lim, 81)
        cands = []
        best_v = 1e9
        for dca in dcas:
            for dc in dcs_b:
                g2_v, Iv, _, _ = solver(dc, dc - dca)
                if Iv >= 0.05 * I_emp:
                    if g2_v < best_v:
                        best_v = g2_v
                    cands.append((g2_v, dca, dc))
        cands.sort(key=lambda x: x[0])
        starts = []
        for g2_v, dca, dc in cands:
            if all(abs(dca - s[0]) > 0.2 * kap or abs(dc - s[1]) > 0.2 * kap for s in starts):
                starts.append((dca, dc))
            if len(starts) >= 3:
                break
        for dca0, dc0 in starts:
            def obj(x):
                dca_x, dc_x = x
                if abs(dca_x) > dca_lim or abs(dc_x) > dc_lim:
                    return 1e6 + abs(dca_x) + abs(dc_x)
                g2_x, Ix, _, _ = solver(dc_x, dc_x - dca_x)
                if Ix < 0.05 * I_emp:
                    return 1e3 + 1e4 * (0.05 * I_emp - Ix) / I_emp
                return g2_x
            res = minimize(obj, [dca0, dc0], method='Nelder-Mead',
                           options={'xatol': 1e-4 * kap, 'fatol': 1e-7, 'maxiter': 500})
            dca_x, dc_x = res.x
            if abs(dca_x) <= dca_lim + 1e-12 and abs(dc_x) <= dc_lim + 1e-12:
                g2_x, Ix, _, _ = solver(dc_x, dc_x - dca_x)
                if Ix >= 0.05 * I_emp - 1e-15 and g2_x < best_v:
                    best_v = g2_x
        return best_v

    print(f"  {'Platform':36s} | {'g/k':4s} | {'C':5s} | {'2LS(LP)':7s} | {'2LS(d=0)':8s} | {'2LS(bnd)':8s} | {'3LS(LP)':7s} | {'3LS(d=0)':8s} | {'3LS(bnd)':8s}")
    for name, g, kap, gs, gamX, Dxx, is_nom in platforms:
        C = 4.0 * g**2 / (kap * (gamX + gs))
        s2 = make_3ls_solver(g, kap, gamX, gs, Delta_XX=Dxx, gamma_Auger=0.03, eta_XX=0.0)
        s3 = make_3ls_solver(g, kap, gamX, gs, Delta_XX=Dxx, gamma_Auger=0.03, eta_XX=1.0)
        v2_lp = s2(g, g)[0]
        v3_lp = s3(g, g)[0]
        v2_d0 = min_d0_refined(s2, g, kap)
        v3_d0 = min_d0_refined(s3, g, kap)
        v2_bnd = min_bounded_refined(s2, g, kap)
        v3_bnd = min_bounded_refined(s3, g, kap)
        print(f"  {name:36s} | {g/kap:4.2f} | {C:5.2f} | {v2_lp:7.4f} | {v2_d0:8.4f} | {v2_bnd:8.4f} | {v3_lp:7.4f} | {v3_d0:8.4f} | {v3_bnd:8.4f}")
        if is_nom:
            assert v3_bnd > 1.00
        if "Gross 2018 (slit, neut g*=114" in name:
            assert abs(v2_bnd - 0.6289) < 1e-3 and abs(v3_bnd - 1.0673) < 1e-3
            s3_pos = make_3ls_solver(g, kap, gamX, gs, Delta_XX=+20.0, gamma_Auger=0.03, eta_XX=1.0)
            assert abs(min_bounded_refined(s3_pos, g, kap) - v3_bnd) < 1e-4
        if "Gross 2018 (slit, neut opt g*=57" in name:
            assert abs(v2_bnd - 0.4572) < 1e-3 and abs(v3_bnd - 0.9673) < 1e-3 and v3_lp > 1.30
        if "Gross 2018 (slit, trion" in name:
            assert v2_bnd > 1.05
        if "Leng 2018 (NPoM, g*=70" in name:
            assert abs(v2_d0 - 0.7614) < 1e-3 and abs(v2_bnd - 0.5693) < 1e-3 and v3_bnd > 1.01
        if "S. Hu 2024 (NPoM, tail" in name:
            assert abs(v2_bnd - 0.6224) < 1e-3 and abs(v3_bnd - 1.0201) < 1e-3
        if "Friedrich 2025" in name:
            assert v2_bnd > 1.01 and v3_bnd > 1.01

    # Open dark-field scattering check on Leng 2018 (xi_open=0.05, |d_ca|<=150 meV)
    s2_open = make_3ls_solver(115.0, 100.0, 2e-5, 70.0, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=0.0, xi_open=0.05)
    s3_open = make_3ls_solver(115.0, 100.0, 2e-5, 70.0, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=1.0, xi_open=0.05)
    g2_open_2ls = min_bounded_refined(s2_open, 115.0, 100.0)
    g2_open_3ls_res = min_d0_refined(s3_open, 115.0, 100.0)
    g2_open_3ls_bnd = min_bounded_refined(s3_open, 115.0, 100.0)
    print(f"  Leng 2018 open scattering (xi=0.05): 3LS(d_ca=0)={g2_open_3ls_res:.4f} (>1), 3LS(bnd)={g2_open_3ls_bnd:.4f} (~1), 2LS(bnd)={g2_open_2ls:.4f} (<0.5!)")
    assert g2_open_3ls_res > 1.02 and g2_open_3ls_bnd > 0.99 and g2_open_2ls < 0.48

    # Illustrative parameter-range check for paywalled Li et al. (Nano Lett. 2022, g ~ 114.34 meV from PMC10359241)
    print("  [Context only -- paywalled Li et al. 2022, g~114.34 meV (secondary PMC10359241), representative kappa, gamma*]:")
    for kap_l, gs_l in [(120.0, 80.0), (150.0, 80.0), (100.0, 60.0)]:
        s2_l = make_3ls_solver(114.34, kap_l, 2e-5, gs_l, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=0.0)
        s3_l = make_3ls_solver(114.34, kap_l, 2e-5, gs_l, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=1.0)
        v2b = min_bounded_refined(s2_l, 114.34, kap_l)
        v3b = min_bounded_refined(s3_l, 114.34, kap_l)
        print(f"    (g=114.34, k={kap_l:5.1f}, g*={gs_l:4.1f}): 2LS(bnd)={v2b:.4f}, 3LS(bnd)={v3b:.4f}")
        assert v3b > 1.00
    print("  [PASS] Section 2 verified.")


# ==============================================================================
# VERIFICATION SECTION 3: THEOREM 3 (REFLECTION FIDELITY & PMC13632752 AUDIT)
# ==============================================================================
def verify_section_3():
    print("\n" + "=" * 80)
    print("SECTION 3: THEOREM 3 -- REFLECTION PARTITION, FIDELITY & PMC13632752 AUDIT")
    print("=" * 80)
    # 3A: Exact coherent/incoherent reflection energy partition (arbitrary eta_c)
    for g, kap, gam, gs, eta_c in [
        (1.0, 1.0, 0.01, 3.99, 1.0),
        (1.0, 1.0, 0.01, 0.99, 1.0),
        (0.5, 1.0, 0.50, 0.50, 1.0),
        (0.037, 0.106, 0.010, 0.240, 0.1194),
        (115.0, 100.0, 2e-5, 70.0, 0.5),
    ]:
        C = 4.0 * g**2 / (kap * (gam + gs))
        _, n_cav, _, a_coh = g2_3ls_pert(g, kap, gam, gs, 0.0, 0.0, eta_XX=0.0)
        P_inc_num = (eta_c * kap)**2 * (n_cav - abs(a_coh)**2)
        R = 4.0 * g**2 / (kap + gam + gs)
        gam_eff = kap * R / (kap + R)
        P_inc_ana = (4.0 * eta_c**2 * C / (1.0 + C)**2) * (gs / (gam + gs)) * (gam_eff / (gam + gam_eff))
        assert abs(P_inc_num - P_inc_ana) < 1e-12
    print("  Exact reflection partition |r_coh|^2 + P_inc_refl verified to < 1e-12.")

    # 3B: Exact Duan-Kimble postselected fidelity cooperativity penalties (ideal eta_c = 1)
    C_rad_90 = np.sqrt(0.90 / 0.10)
    C_deph_90 = np.sqrt(0.90) / (1.0 - np.sqrt(0.90))
    C_rad_99 = np.sqrt(0.99 / 0.01)
    C_deph_99 = np.sqrt(0.99) / (1.0 - np.sqrt(0.99))
    print(f"  DK F_post>=0.90 (eta_c=1): C_rad={C_rad_90:.4f}, C_deph={C_deph_90:.4f} (penalty={C_deph_90/C_rad_90:.2f}x)")
    print(f"  DK F_post>=0.99 (eta_c=1): C_rad={C_rad_99:.4f}, C_deph={C_deph_99:.4f} (penalty={C_deph_99/C_rad_99:.2f}x)")
    assert abs(C_deph_90 / C_rad_90 - 6.1623) < 1e-3
    assert abs(C_deph_99 / C_rad_99 - 19.9497) < 1e-3

    # 3C: Off-resonant phase-shift check at Cagnon-Trouche 10 K (actual eta_c=0.1194 vs ideal eta_c=1.0)
    dels = np.linspace(-2.0, 2.0, 40001)
    C_ct = 4.0 * 0.037**2 / (0.106 * 0.250)
    eta_ct = (1.0 - 0.9995) / (2.0 * np.pi / 1500.0)
    for lbl, ec in [("actual eta_c=0.1194", eta_ct), ("ideal eta_c=1.0", 1.0)]:
        r_emp = 1.0 - 2.0 * ec / (1.0 - 2j * dels / 0.106)
        r_cpl = 1.0 - 2.0 * ec / (1.0 - 2j * dels / 0.106 + C_ct / (1.0 - 2j * dels / 0.250))
        dphi_ct = np.max(np.abs(np.angle(r_cpl * np.conj(r_emp))))
        print(f"  Cagnon-Trouche 10K (C={C_ct:.4f}, {lbl}): max |Delta_phi| = {dphi_ct:.5f} rad ({np.degrees(dphi_ct):.2f} deg)")
        if ec == 1.0:
            assert abs(np.degrees(dphi_ct) - 3.475) < 0.02 and dphi_ct < np.arcsin(C_ct)
        else:
            assert abs(np.degrees(dphi_ct) - 2.15) < 0.05

    # 3D: Five-point quantitative electromagnetic & cQED audit of PMC13632752 (C. Hu et al., Sci. Adv. 2026)
    h = 6.62607015e-34; hbar = h / (2.0 * np.pi); c = 2.99792458e8
    eps0 = 8.8541878128e-12; e_q = 1.602176634e-19; Debye = 3.33564e-30
    lam_probe = 780e-9; n_su8 = 1.57; L_su8 = 2.37e-6; Q_sim = 63.0
    omega_p = 2.0 * np.pi * c / lam_probe
    lam_n = lam_probe / n_su8
    V_dl = lam_n**3
    V_fp_lb = 0.5 * L_su8 * (lam_n**2)
    hbar_kap = (hbar * omega_p / e_q) / Q_sim * 1e3
    E_749 = h * c / (749e-9 * e_q); E_805 = h * c / (805e-9 * e_q)
    dE_fig4b = (E_749 - E_805) * 1e3
    g_imp = 0.5 * dE_fig4b

    mu_33ns = np.sqrt((1.0 / 33e-9) * 3.0 * np.pi * eps0 * hbar * c**3 / omega_p**3)
    g1_33ns = (hbar * mu_33ns * np.sqrt(omega_p / (2.0 * hbar * eps0 * n_su8**2 * V_fp_lb))) / e_q * 1e3
    g1_50D = (hbar * (50.0 * Debye) * np.sqrt(omega_p / (2.0 * hbar * eps0 * n_su8**2 * V_fp_lb))) / e_q * 1e3
    C1_max = 4.0 * g1_50D**2 / (hbar_kap * 100.0)
    g_req_rad = g_imp * 1e-3 * e_q / hbar
    V_req_10D = (10.0 * Debye)**2 * omega_p / (2.0 * hbar * eps0 * n_su8**2 * g_req_rad**2) * 1e27
    V_req_50D = (50.0 * Debye)**2 * omega_p / (2.0 * hbar * eps0 * n_su8**2 * g_req_rad**2) * 1e27
    print(f"  PMC13632752 Audit (i) Dipole bound: V_FP>={V_fp_lb*1e18:.4f} um^3 ({V_fp_lb/V_dl:.2f} (lam/n)^3), "
          f"kap={hbar_kap:.2f} meV, Fig4B dE={dE_fig4b:.1f} meV (g_imp={g_imp:.1f} meV)")
    print(f"    mu(33ns)={mu_33ns/Debye:.2f} D => g1<={g1_33ns:.4f} meV ({g_imp/g1_33ns:.0f}x below); "
          f"mu=50 D => g1<={g1_50D:.4f} meV ({g_imp/g1_50D:.0f}x below), C1<={C1_max:.2e}")
    print(f"    To reach g={g_imp:.1f} meV requires V_m={V_req_10D:.1f} nm^3 (10 D) to {V_req_50D:.0f} nm^3 (50 D)")
    assert g_imp / g1_50D > 390.0 and g_imp / g1_33ns > 2800.0 and C1_max < 4e-5

    om = np.linspace(-200.0, 200.0, 100001)
    for eta_c, bound_pi in [(0.45, 1.0), (0.50, 2.0 + 1e-3), (0.75, 4.0 + 1e-3)]:
        max_sw = 0.0
        for gv in [0.0, 1.0, 5.0]:
            for gtv in [0.2, 1.0]:
                r = (2.0 * eta_c * 0.5) / (0.5 - 1j * om + gv**2 / (0.5 * gtv - 1j * om)) - 1.0
                phi = np.unwrap(np.angle(r))
                max_sw = max(max_sw, (np.max(phi) - np.min(phi)) / np.pi)
        print(f"  PMC13632752 Audit (ii) Passive cavity eta_c={eta_c:.2f}: max spectral phase swing = {max_sw:.4f} pi (bound <= {bound_pi:.1f} pi)")
        assert max_sw <= bound_pi

    lam_pump = 532e-9; Q_ass = 100.0; eta_ass = 0.5
    omega_pump = 2.0 * np.pi * c / lam_pump
    P1_field = 2.0 * (omega_pump / (2.0 * Q_ass)) * hbar * omega_pump / eta_ass
    P1_fwhm = 2.0 * (omega_pump / Q_ass) * hbar * omega_pump / eta_ass
    photons_per_tauX_low = (P1_field / (hbar * omega_pump)) * 20e-9
    photons_per_tauX_hi = (P1_fwhm / (hbar * omega_pump)) * 33e-9
    n_probe_4nW = 0.5 * 4e-9 / (2.0 * (omega_p / (2.0 * Q_ass)) * hbar * omega_p)
    print(f"  PMC13632752 Audit (iii) CW flux: P1={P1_field*1e6:.2f}-{P1_fwhm*1e6:.2f} uW => "
          f"{photons_per_tauX_low:.2e}-{photons_per_tauX_hi:.2e} photons/tau_X; 4 nW probe n_probe={n_probe_4nW:.2e}")
    assert 1.4e6 < photons_per_tauX_low < 1.5e6 and 4.6e6 < photons_per_tauX_hi < 4.7e6 and n_probe_4nW < 4e-4

    print("  PMC13632752 Audit (iv) Collective N-emitter pi-flip saturation scaling:")
    g1, kap, gam, gs = 0.6, 1.0, 0.2, 0.52
    for N_chk, n_test in [(1, 0.4), (2, 1.4)]:
        r_pi = make_N_emitter_perm_inv_solver(N_chk, g1, kap, gam, gs, N_cav=8)(n_test)[0]
        r_ft = solve_N_emitters_full_tensor(N_chk, g1, kap, gam, gs, n_test, N_cav=8)
        assert abs(r_pi - r_ft) < 1e-12
    print("    Cross-check perm-inv vs full 2^N Lindblad (N=1,2): exact to < 1e-12.")

    flips_A = []
    for N, (lo, hi) in [(1, (0.2, 0.8)), (2, (1.0, 2.0)), (3, (2.0, 3.2))]:
        solver_N = make_N_emitter_perm_inv_solver(N, g1, kap, gam, gs, N_cav=10)
        nf = brentq(lambda x: solver_N(x)[0], lo, hi, xtol=1e-4)
        _, ncf, ptf = solver_N(nf)
        flips_A.append(nf)
        print(f"    Fixed g1=0.6, N={N}: n_empty*(pi-flip) = {nf:.5f} (n_cav*={ncf:.4f}, p_top={ptf:.2e})")
        assert ptf < 1e-4
    assert flips_A[0] < flips_A[1] < flips_A[2]
    assert abs(flips_A[0] - 0.4180) < 1e-3 and abs(flips_A[1] - 1.4537) < 1e-3 and abs(flips_A[2] - 2.5178) < 1e-3

    g_eff = 0.8
    flips_B = []
    for N, (lo, hi) in [(1, (0.3, 1.5)), (2, (0.8, 2.5)), (3, (1.2, 3.5))]:
        gsing = g_eff / np.sqrt(N)
        solver_N = make_N_emitter_perm_inv_solver(N, gsing, kap, gam, gs, N_cav=10)
        nf = brentq(lambda x: solver_N(x)[0], lo, hi, xtol=1e-4)
        _, ncf, ptf = solver_N(nf)
        flips_B.append(nf)
        print(f"    Fixed sqrt(N)g1=0.8, N={N}: n_empty*(pi-flip) = {nf:.5f} ({nf/flips_B[0]:.2f}x, p_top={ptf:.2e})")
        assert ptf < 1e-5
    assert flips_B[0] < flips_B[1] < flips_B[2]
    assert abs(flips_B[2] / flips_B[0] - 1.75) < 0.02
    print("  [PASS] Section 3 verified.")


# ==============================================================================
# VERIFICATION SECTION 4: 5-LEVEL CRYOGENIC CsPbBr3 EFSR & HARDWARE REQUIREMENTS
# ==============================================================================
def verify_section_4():
    print("\n" + "=" * 80)
    print("SECTION 4: 5-LEVEL CRYOGENIC CsPbBr3 EFSR & REDESIGN HARDWARE REQUIREMENTS")
    print("=" * 80)
    # 4A: Independent full sparse cross-check of 5-level EFSR solver
    for st, T_K in [('b', 4.0), ('a', 4.0), ('b', 10.0), ('a', 1.8)]:
        g2_p, n_p, _, _, _ = g2_perovskite_triplet_efsr(0.20, 0.10, 0.0066, 0.02, 0.20, coupled_state=st, T_K=T_K, Delta_XX=2.0)
        g2_s, n_s = g2_perovskite_full_sparse(0.20, 0.10, 0.0066, 0.02, 0.20, coupled_state=st, T_K=T_K, Delta_XX=2.0, Omega=3e-5)
        rel_g2 = abs(g2_p - g2_s) / g2_s
        rel_n = abs(n_p - n_s) / n_s
        print(f"  5-level cross-check (|{st}>, T={T_K:4.1f}K): pert={g2_p:.8f}, sparse={g2_s:.8f} (rel={rel_g2:.2e}, n_rel={rel_n:.2e})")
        assert rel_g2 < 1e-5 and rel_n < 1e-5

    # 4B: Exact T=0 upper-state cooperativity & strong-coupling blockade EFSR penalties
    r_efsr = 0.64; Gam = 0.0066; kap = 0.020
    _, _, _, _, a_b0 = g2_perovskite_triplet_efsr(0.100, kap, Gam, 0.0, 0.0, coupled_state='b', T_K=0.0, Delta_XX=25.0)
    _, _, _, _, a_a0 = g2_perovskite_triplet_efsr(0.100, kap, Gam, 0.0, 0.0, coupled_state='a', T_K=0.0, Delta_XX=25.0)
    rb0 = np.real(1.0 - 1j * kap * a_b0); ra0 = np.real(1.0 - 1j * kap * a_a0)
    Cb0 = (1.0 + rb0) / (1.0 - rb0); Ca0 = (1.0 + ra0) / (1.0 - ra0)
    assert abs(Ca0 / Cb0 - 1.0 / (1.0 + 2.0 * r_efsr)) < 1e-6
    g2_b_sc = g2_perovskite_triplet_efsr(0.5, kap, Gam, 0.0, 0.5, coupled_state='b', T_K=0.0, Delta_XX=25.0)[0]
    g2_a_sc = g2_perovskite_triplet_efsr(0.5, kap, Gam, 0.0, 0.5, coupled_state='a', T_K=0.0, Delta_XX=25.0)[0]
    pred_ratio = ((kap + (1.0 + 2.0 * r_efsr) * Gam) / (kap + Gam))**2
    print(f"  T=0 EFSR penalties: C_a/C_b = {Ca0/Cb0:.5f} (exact {1/(1+2*r_efsr):.5f}); "
          f"g2_a/g2_b (g=500 ueV) = {g2_a_sc/g2_b_sc:.4f} (pred {pred_ratio:.4f})")
    assert abs(g2_a_sc / g2_b_sc - pred_ratio) < 0.01

    # 4C: Existing Cagnon-Trouche Cavity vs. Idealized Redesign Projections
    R_ct = 0.9995; F_ct = 1500.0
    L_tot_ct = 2.0 * np.pi / F_ct
    eta_ct = (1.0 - R_ct) / L_tot_ct
    geom_bnd_ct = 2.0 * np.arcsin(eta_ct / (1.0 - eta_ct))
    print("\n  4C. Existing Cagnon-Trouche Cavity Optics Audit:")
    print(f"    R={R_ct}, Finesse={F_ct:.0f} => L_tot={L_tot_ct*1e6:.1f} ppm, 1-R={(1-R_ct)*1e6:.0f} ppm => eta_c <= {eta_ct:.5f} (parasitic >= {(1-2*eta_ct)*100:.1f}%)")
    print(f"    Universal geometric conditional phase bound for eta_c={eta_ct:.5f} (all C>=0, all Delta): 2*arcsin(eta/(1-eta)) = {np.degrees(geom_bnd_ct):.2f} deg")
    assert abs(eta_ct - 0.11937) < 1e-4 and abs(np.degrees(geom_bnd_ct) - 15.58) < 0.05

    s_4b = make_perovskite_solver(0.037, 0.106, 0.0066, 0.0, coupled_state='b', T_K=4.0)
    _, nc_4b, _, _, _, a0_4b = s_4b(0.0, 0.0, need_n2=False)
    r1_ideal = np.real(1.0 - 1j * 0.106 * a0_4b)
    C_eff_4b = (1.0 + r1_ideal) / (1.0 - r1_ideal)
    Gamma_eff_4b = 4.0 * 0.037**2 / (0.106 * C_eff_4b)
    dels = np.linspace(-1.0, 1.0, 40001)

    print(f"\n  Mirror-Coupling Sweep at Stage-1 Cooperativity (g=37, k=106 ueV, 4 K EFSR-lim, |b>, C_eff={C_eff_4b:.2f}, sigma=0):")
    print(f"  {'eta_c':8s} | {'r0(0)':8s} | {'r1(0)':8s} | {'dphi(0)':11s} | {'max|dphi|':10s} | {'F_uncond':8s} | {'F_post':8s} | {'P_det':7s}")
    eta_bal_4b = (1.0 + C_eff_4b) / (2.0 + C_eff_4b)
    for eta_c in [eta_ct, 0.25, 0.50, 0.60, 0.75, 0.85, eta_bal_4b, 0.90, 0.95, 1.00]:
        r0 = 1.0 - 2.0 * eta_c
        r1 = np.real(1.0 - 1j * (eta_c * 0.106) * a0_4b)
        P_inc = (eta_c * 0.106)**2 * max(0.0, nc_4b - abs(a0_4b)**2)
        dphi0_s = "undef(r0=0)" if abs(r0) < 1e-12 else f"{np.degrees(abs(np.angle(r1 / r0))):6.1f} deg "
        re_a = 1.0 - 2.0 * eta_c / (1.0 + 2j * dels / 0.106)
        rc_a = 1.0 - 2.0 * eta_c / (1.0 + 2j * dels / 0.106 + C_eff_4b / (1.0 + 2j * dels / Gamma_eff_4b))
        mask = np.abs(re_a) > 1e-9
        max_dphi = np.degrees(np.max(np.abs(np.angle(rc_a[mask] * np.conj(re_a[mask])))))
        Fu = (0.5 * (r1 - r0))**2
        Pd = 0.5 * (r0**2 + r1**2 + P_inc)
        Fp = Fu / Pd
        print(f"  {eta_c:8.5f} | {r0:+8.4f} | {r1:+8.4f} | {dphi0_s:11s} | {max_dphi:7.2f} deg | {Fu:8.4f} | {Fp:8.4f} | {Pd:7.4f}")
        if abs(eta_c - eta_ct) < 1e-6:
            assert r0 > 0.0 and r1 > 0.0 and abs(max_dphi - 11.81) < 0.05
            assert abs(Fu - 0.0104) < 1e-3 and abs(Fp - 0.0138) < 1e-3
        if abs(eta_c - 0.50) < 1e-6:
            assert abs(r0) < 1e-12 and abs(Fu - 0.1825) < 1e-3 and Fp < 0.50
        if abs(eta_c - 0.85) < 1e-6:
            assert abs(Fp - 0.9687) < 1e-3
        if abs(eta_c - eta_bal_4b) < 1e-6:
            assert abs(eta_c - 0.8729) < 1e-3 and abs(Fp - 0.9699) < 1e-3
        if abs(eta_c - 1.00) < 1e-6:
            assert abs(Fu - 0.7300) < 1e-3 and abs(Fp - 0.9433) < 1e-3

    te_a = 1.0 / (1.0 + 2j * dels / 0.106)
    tc_a = 1.0 / (1.0 + 2j * dels / 0.106 + C_eff_4b / (1.0 + 2j * dels / Gamma_eff_4b))
    max_dphi_tr = np.degrees(np.max(np.abs(np.angle(tc_a * np.conj(te_a)))))
    print(f"  Transmission-mode conditional phase at 4K (C_eff={C_eff_4b:.2f}): dphi(0)=0.0 deg, max |dphi_trans|={max_dphi_tr:.2f} deg (<90 deg)")
    assert abs(max_dphi_tr - 57.61) < 0.1 and max_dphi_tr < 90.0

    # 4D: Vibration-Jitter Sweeps
    print("\n  4D-i. Vibration-Jitter Degradation on Stage-1 Redesign (g=37, k=106 ueV, 4K, |b>, eta_c=1.0, 3-level qubit):")
    print(f"  {'sigma (meV)':11s} | {'sigma/kap':9s} | {'F_uncond':9s} | {'F_post':9s} | {'P_det':8s}")
    sig_contact = 1.6 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    for lbl, sig in [
        ("0.0000", 0.0), ("0.0106", 0.10 * 0.106), ("0.0265", 0.25 * 0.106),
        ("0.0530", 0.50 * 0.106), ("0.1060", 1.00 * 0.106), ("0.2120", 2.00 * 0.106),
        ("0.6795*", sig_contact), ("2.5000**", 2.50),
    ]:
        if sig == 0.0:
            r0 = -1.0; r1 = r1_ideal
            P_inc = (0.106**2) * max(0.0, nc_4b - abs(a0_4b)**2)
            Fu = (0.5 * (r1 - r0))**2; Pd = 0.5 * (r0**2 + r1**2 + P_inc); Fp = Fu / Pd
        else:
            z_core = min(8.0, 15.0 * 0.106 / sig)
            zs1 = np.linspace(-z_core, z_core, 401)
            zs2 = np.linspace(z_core, 8.0, 121) if z_core < 8.0 else np.array([8.0])
            zs = np.unique(np.concatenate([-zs2[::-1], zs1, zs2]))
            fus, pds = [], []
            for z in zs:
                da = sig * z
                w = np.exp(-0.5 * z**2) / np.sqrt(2.0 * np.pi)
                _, nc_d, _, _, _, a0_d = s_4b(da, 0.0, need_n2=False)
                r0_d = 1.0 - 2.0 / (1.0 + 2j * da / 0.106)
                r1_d = 1.0 - 1j * 0.106 * a0_d
                pinc_d = (0.106**2) * max(0.0, nc_d - abs(a0_d)**2)
                fus.append(w * abs(0.5 * (r1_d - r0_d))**2)
                pds.append(w * 0.5 * (abs(r0_d)**2 + abs(r1_d)**2 + pinc_d))
            Fu = TRAPZ(fus, zs); Pd = TRAPZ(pds, zs); Fp = Fu / Pd
        print(f"  {lbl:11s} | {sig/0.106:9.2f} | {Fu:9.4f} | {Fp:9.4f} | {Pd:8.4f}")
        if lbl == "0.0106":
            assert abs(Fp - 0.9086) < 2e-3
        if lbl == "0.6795*":
            assert abs(Fu - 0.0613) < 2e-3 and abs(Fp - 0.0689) < 2e-3
        if lbl == "2.5000**":
            assert abs(Fu - 0.0169) < 2e-3 and abs(Fp - 0.0176) < 2e-3

    print("\n  4D-ii. Vibration-Jitter Degradation on Stage-2 Redesign (g=100, k=20 ueV, 4K, |b>, eta_c=1.0):")
    print(f"  {'sigma (ueV)':11s} | {'sigma/kap':9s} | {'F_uncond':9s} | {'F_post':9s} | {'g2_avg(LP)':10s} | {'<I1>/I1(0)':10s}")
    s_s2 = make_perovskite_solver(0.100, 0.020, 0.0066, 0.0, coupled_state='b', T_K=4.0)
    g2_0_s2, I1_0_s2, _, _, _, _ = s_s2(0.100, 0.100, need_n2=True)
    _, nc_s2_0, _, _, _, a0_s2_0 = s_s2(0.0, 0.0, need_n2=False)
    for sig_ratio in [0.0, 0.10, 0.25, 0.50, 1.00, 2.00, 5.00, 125.0]:
        sig = sig_ratio * 0.020
        if sig == 0.0:
            r0 = -1.0; r1 = np.real(1.0 - 1j * 0.020 * a0_s2_0)
            P_inc = (0.020**2) * max(0.0, nc_s2_0 - abs(a0_s2_0)**2)
            Fu = (0.5 * (r1 - r0))**2; Fp = Fu / (0.5 * (r0**2 + r1**2 + P_inc))
            g2_avg = g2_0_s2; I_rel = 1.0
        else:
            z_core = min(8.0, 20.0 * 0.020 / sig)
            zs1 = np.linspace(-z_core, z_core, 501)
            zs2 = np.geomspace(z_core, 8.0, 161) if z_core < 8.0 else np.array([8.0])
            zs = np.unique(np.concatenate([-zs2[::-1], zs1, zs2]))
            fus, pds, i1s, i2s = [], [], [], []
            for z in zs:
                da = sig * z
                w = np.exp(-0.5 * z**2) / np.sqrt(2.0 * np.pi)
                _, nc_d, _, _, _, a0_d = s_s2(da, 0.0, need_n2=False)
                r0_d = 1.0 - 2.0 / (1.0 + 2j * da / 0.020)
                r1_d = 1.0 - 1j * 0.020 * a0_d
                pinc_d = (0.020**2) * max(0.0, nc_d - abs(a0_d)**2)
                fus.append(w * abs(0.5 * (r1_d - r0_d))**2)
                pds.append(w * 0.5 * (abs(r0_d)**2 + abs(r1_d)**2 + pinc_d))
                _, i1_d, i2_d, _, _, _ = s_s2(0.100 + da, 0.100, need_n2=True)
                i1s.append(w * i1_d); i2s.append(w * i2_d)
            Fu = TRAPZ(fus, zs); Pd = TRAPZ(pds, zs); Fp = Fu / Pd
            I1_avg = TRAPZ(i1s, zs); I2_avg = TRAPZ(i2s, zs)
            g2_avg = I2_avg / (I1_avg**2); I_rel = I1_avg / I1_0_s2
        print(f"  {sig*1e3:11.2f} | {sig_ratio:9.2f} | {Fu:9.4f} | {Fp:9.4f} | {g2_avg:10.4f} | {I_rel:10.4f}")
        if sig_ratio == 0.10:
            assert abs(Fp - 0.9633) < 2e-3 and abs(g2_avg - 0.1666) < 2e-3
        if sig_ratio == 1.00:
            assert abs(g2_avg - 0.4269) < 3e-3
        if sig_ratio == 5.00:
            assert g2_avg > 1.85
        if sig_ratio == 125.0:
            assert abs(g2_avg - 40.3138) < 0.02 and Fp < 0.006

    # 4D-iii: Residual extra pure-dephasing sweep (gamma*_ext)
    print("\n  4D-iii. Extra Pure-Dephasing Sweep (gamma*_ext) at 4 K, |b>, eta_c=1.0, sigma=0:")
    def _s1_r1(gs_meV):
        s_tmp = make_perovskite_solver(0.037, 0.106, 0.0066, gs_meV, coupled_state='b', T_K=4.0)
        return float(np.real(1.0 - 1j * 0.106 * s_tmp(0.0, 0.0, need_n2=False)[5]))
    gs_pi_crit = brentq(_s1_r1, 0.0, 0.1) * 1e3
    print(f"    Stage 1 exact pi-flip cutoff (r1=0, C_eff=1): gamma*_ext = {gs_pi_crit:.2f} ueV")
    assert abs(gs_pi_crit - 42.85) < 0.05
    for stage_lbl, g_v, kap_v in [("Stage 1 (37, 106 ueV)", 0.037, 0.106), ("Stage 2 (100, 20 ueV)", 0.100, 0.020)]:
        print(f"    {stage_lbl}:")
        for gs_ueV in [0, 5, 10, 25, 43, 50, 100, 240]:
            s = make_perovskite_solver(g_v, kap_v, 0.0066, gs_ueV * 1e-3, coupled_state='b', T_K=4.0)
            g2_lp, _, _, _, _, _ = s(g_v, g_v, need_n2=True)
            _, nc0, _, _, _, a0 = s(0.0, 0.0, need_n2=False)
            r1 = np.real(1.0 - 1j * kap_v * a0)
            P_inc = (kap_v**2) * max(0.0, nc0 - abs(a0)**2)
            C_eff = (1.0 + r1) / (1.0 - r1)
            Fu = (0.5 * (1.0 + r1))**2; Fp = Fu / (0.5 * (1.0 + r1**2 + P_inc))
            print(f"      gs_ext={gs_ueV:3d} ueV | C_eff={C_eff:6.3f} | g2(LP)={g2_lp:6.4f} | r1={r1:+7.4f} | F_uncond={Fu:.4f} | F_post={Fp:.4f}")
            if g_v == 0.037 and gs_ueV == 43:
                assert r1 < 0.0 and C_eff < 1.0
            if g_v == 0.100 and gs_ueV == 100:
                assert g2_lp < 0.50

    # 4E: Complete Cryogenic CsPbBr3 Redesign Projection Table (NC1: D1=0.48, D2=0.15 meV, Delta_XX=25 meV)
    print("\n  4E. Cryogenic CsPbBr3 Redesign Projections (NC1, idealized eta_c=1, sigma=0, 3-level qubit for DK):")
    print(f"  {'Scenario':34s} | {'St':2s} | {'C_eff':6s} | {'g2(g)':7s} | {'p_sh/pX':7s} | {'F_uncond*':9s} | {'F_post*':8s}")
    roadmap = [
        ("CT-scale 10K (37,106,240; ref)",     0.037, 0.106, 0.010,  0.240, 10.0),
        ("Stage 1 proj 4K (37,106,0)",       0.037, 0.106, 0.0066, 0.000,  4.0),
        ("Modest proj 4K (100,50,10 ueV)",   0.100, 0.050, 0.0066, 0.010,  4.0),
        ("Stage 2 High-F 4K (100,20,0)",     0.100, 0.020, 0.0066, 0.000,  4.0),
        ("Stage 2 High-F 1.8K (100,20,0)",   0.100, 0.020, 0.0066, 0.000,  1.8),
        ("Stage 3 Najer 4K (200,20,0)",      0.200, 0.020, 0.0066, 0.000,  4.0),
        ("Stage 3 Najer 1.8K (200,20,0)",    0.200, 0.020, 0.0066, 0.000,  1.8),
    ]
    for label, g, kap_v, Gam_v, gs_ext, T_K in roadmap:
        for st in ['b', 'a']:
            s = make_perovskite_solver(g, kap_v, Gam_v, gs_ext, coupled_state=st, T_K=T_K, Delta_XX=25.0)
            g2_lp, _, _, pc, ps, _ = s(g, g, need_n2=True)
            _, nc0, _, _, _, a0 = s(0.0, 0.0, need_n2=False)
            r_coh = np.real(1.0 - 1j * kap_v * a0)
            P_inc = (kap_v**2) * max(0.0, nc0 - abs(a0)**2)
            C_eff = (1.0 + r_coh) / (1.0 - r_coh)
            F_uncond = (0.5 * (1.0 + r_coh))**2
            F_post = F_uncond / (0.5 * (1.0 + r_coh**2 + P_inc))
            print(f"  {label:34s} | |{st}> | {C_eff:6.2f} | {g2_lp:7.4f} | {ps/(pc+ps):7.3f} | {F_uncond:9.4f} | {F_post:8.4f}")
            if "Stage 1 proj" in label and st == 'b':
                assert abs(C_eff - 5.87) < 0.05 and abs(F_post - 0.9433) < 1e-3 and g2_lp > 1.2
            if "Stage 2 High-F 4K" in label and st == 'b':
                assert abs(g2_lp - 0.1624) < 1e-3 and F_uncond > 0.99
            if "Stage 2 High-F 1.8K" in label and st == 'b':
                assert abs(g2_lp - 0.1482) < 1e-3 and F_uncond > 0.993
            if "Stage 3 Najer 1.8K" in label and st == 'b':
                assert abs(g2_lp - 0.0391) < 1e-3

    g2_nc3_4K = g2_perovskite_triplet_efsr(0.100, 0.020, 0.0066, 0.0, 0.100, coupled_state='b', T_K=4.0, Delta1=0.21, Delta2=0.21, Delta_XX=25.0)[0]
    g2_nc3_18K = g2_perovskite_triplet_efsr(0.100, 0.020, 0.0066, 0.0, 0.100, coupled_state='b', T_K=1.8, Delta1=0.21, Delta2=0.21, Delta_XX=25.0)[0]
    g2_s2_2ls_tl = g2_3ls_pert(0.100, 0.020, 0.0066, 0.0, 0.100, 0.100, eta_XX=0.0)[0]
    g2_s2_t0_neut = g2_perovskite_triplet_efsr(0.100, 0.020, 0.0066, 0.0, 0.100, coupled_state='b', T_K=0.0, Delta_XX=25.0)[0]
    print(f"  Stage 2 transform-limited benchmarks (g=100, k=20, Gam=6.6 ueV): 2LS={g2_s2_2ls_tl:.4f}, T=0 neutral |b>={g2_s2_t0_neut:.4f}")
    assert abs(g2_s2_2ls_tl - 0.1468) < 1e-4 and abs(g2_s2_t0_neut - 0.1461) < 1e-4
    print(f"  NC3 (D1=D2=0.21 meV, g=100, k=20, |b>): g2(4K)={g2_nc3_4K:.4f}, g2(1.8K)={g2_nc3_18K:.4f}")
    assert abs(g2_nc3_4K - 0.1924) < 1e-3 and abs(g2_nc3_18K - 0.1591) < 1e-3
    print("  [PASS] Section 4 verified.")


def main():
    t0 = time.perf_counter()
    verify_section_1()
    verify_section_2()
    verify_section_3()
    verify_section_4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 80)
    print(f"ALL PC-000426 VERIFICATIONS PASSED CLEANLY in {dt:.2f} s.")
    print("=" * 80)


if __name__ == '__main__':
    main()
