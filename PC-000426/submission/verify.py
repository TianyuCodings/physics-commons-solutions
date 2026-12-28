#!/usr/bin/env python3
"""
Standalone verification script for PC-000426:
  "Quantum nonlinear response of cavity-coupled solution-processed emitters"

Dependencies: Python 3 stdlib, numpy, scipy only (zero network access).
Verifies every analytical theorem, numerical phase boundary, platform audit
table, 5-level perovskite EFSR calculation, N-emitter Tavis-Cummings scaling,
and PMC13632752 quantitative check reported in SOLUTION.md.
"""
import time
from math import factorial
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.optimize import brentq, minimize_scalar


# ==============================================================================
# CORE OPEN-QUANTUM-SYSTEM SOLVERS (PERTURBATIVE + INDEPENDENT FULL SPARSE)
# ==============================================================================
def D_super(O, I):
    """Lindblad dissipator superoperator D[O] rho = O rho O^dag - 1/2 {O^dag O, rho}."""
    OdO = O.conj().T @ O
    return (sparse.kron(O.conj(), O, format='csc')
            - 0.5 * sparse.kron(I, OdO, format='csc')
            - 0.5 * sparse.kron(OdO.T, I, format='csc'))


def block_superop(H0, jumps, idx_ket, idx_bra):
    """Exact Liouvillian L0 restricted to block |ket><bra| for excitation-conserving dephasing/EFSR."""
    nk, nb = len(idx_ket), len(idx_bra)
    Hk = H0[np.ix_(idx_ket, idx_ket)]
    Hb = H0[np.ix_(idx_bra, idx_bra)]
    Ik = np.eye(nk, dtype=complex)
    Ib = np.eye(nb, dtype=complex)
    L = -1j * (np.kron(Ib, Hk) - np.kron(Hb.T, Ik))
    for rate, O in jumps:
        if rate == 0.0:
            continue
        OdO = O.conj().T @ O
        OdOk = OdO[np.ix_(idx_ket, idx_ket)]
        OdOb = OdO[np.ix_(idx_bra, idx_bra)]
        L -= 0.5 * rate * (np.kron(Ib, OdOk) + np.kron(OdOb.T, Ik))
        Ok = O[np.ix_(idx_ket, idx_ket)]
        Ob = O[np.ix_(idx_bra, idx_bra)]
        if np.any(Ok) and np.any(Ob):
            L += rate * np.kron(Ob.conj(), Ok)
    return L


def g2_3ls_pert(g, kappa, gamma_X, gamma_star, d_c, d_a,
                Delta_XX=0.0, gamma_Auger=0.0, eta_XX=1.0,
                gamma_XX_rad=None, xi_open=0.0):
    """
    Exact weak-drive (Omega -> 0) steady-state Lindblad g^(2)(0) for a 3-level CQD
    (|G>, |X>, |XX>) coupled to a single linearly polarized cavity mode.
    Set eta_XX = 0.0 for an exact 2-level emitter (Pauli-blocked trion or chiral cavity).
    """
    if gamma_XX_rad is None:
        gamma_XX_rad = 2.0 * gamma_X
    H0 = np.zeros((6, 6), dtype=complex)
    H0[1, 1] = d_c
    H0[2, 2] = d_a
    H0[1, 2] = H0[2, 1] = g
    H0[3, 3] = 2.0 * d_c
    H0[4, 4] = d_c + d_a
    H0[5, 5] = 2.0 * d_a - Delta_XX
    H0[3, 4] = H0[4, 3] = np.sqrt(2.0) * g
    H0[4, 5] = H0[5, 4] = eta_XX * g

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
    Xd = E_plus + E_plus.conj().T

    jumps = [
        (kappa, a),
        (gamma_X, s1),
        (gamma_XX_rad + gamma_Auger, s2),
        (gamma_star, pX + 2.0 * pXX),
    ]

    sec0, sec1 = [0], [1, 2]
    sec2 = [3, 4] if eta_XX == 0.0 else [3, 4, 5]
    n2 = len(sec2)
    rho0 = np.zeros((6, 6), dtype=complex); rho0[0, 0] = 1.0

    def dcomm(r, ik, ib):
        return (-1j * (Xd @ r - r @ Xd))[np.ix_(ik, ib)].reshape(-1, order='F')

    v10 = np.linalg.solve(block_superop(H0, jumps, sec1, sec0), -dcomm(rho0, sec1, sec0))
    rho1 = np.zeros((6, 6), dtype=complex)
    rho1[np.ix_(sec1, sec0)] = v10.reshape((2, 1), order='F')
    rho1[np.ix_(sec0, sec1)] = rho1[np.ix_(sec1, sec0)].conj().T

    v11 = np.linalg.solve(block_superop(H0, jumps, sec1, sec1), -dcomm(rho1, sec1, sec1))
    rho2 = np.zeros((6, 6), dtype=complex)
    rho2[np.ix_(sec1, sec1)] = v11.reshape((2, 2), order='F')

    v20 = np.linalg.solve(block_superop(H0, jumps, sec2, sec0), -dcomm(rho1, sec2, sec0))
    rho2[np.ix_(sec2, sec0)] = v20.reshape((n2, 1), order='F')
    rho2[np.ix_(sec0, sec2)] = rho2[np.ix_(sec2, sec0)].conj().T

    v21 = np.linalg.solve(block_superop(H0, jumps, sec2, sec1), -dcomm(rho2, sec2, sec1))
    rho3 = np.zeros((6, 6), dtype=complex)
    rho3[np.ix_(sec2, sec1)] = v21.reshape((n2, 2), order='F')
    rho3[np.ix_(sec1, sec2)] = rho3[np.ix_(sec2, sec1)].conj().T

    v22 = np.linalg.solve(block_superop(H0, jumps, sec2, sec2), -dcomm(rho3, sec2, sec2))
    rho4 = np.zeros((6, 6), dtype=complex)
    rho4[np.ix_(sec2, sec2)] = v22.reshape((n2, n2), order='F')

    Em = E_plus.conj().T
    I1 = np.real(np.trace(Em @ E_plus @ rho2))
    I2 = np.real(np.trace(Em @ Em @ E_plus @ E_plus @ rho4))
    E_coh = np.trace(E_plus @ rho1)
    f_coh = (abs(E_coh)**2) / I1
    return I2 / (I1**2), I1, f_coh, E_coh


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


def g2_perovskite_triplet_efsr(g, kappa, Gamma_rad, gamma_star, d_c,
                               coupled_state='b', T_K=4.0,
                               Delta1=0.48, Delta2=0.15, r_efsr=0.64,
                               Delta_XX=25.0, gamma_Auger=0.0, eta_XX=1.0):
    """
    Exact weak-drive steady-state Lindblad solver for a 5-level orthorhombic CsPbBr3 pQD
    (|G>, bright triplet {|b>, |Z>, |a>}, biexciton |XX>) with acoustic-phonon EFSR
    (Sverko et al., arXiv:2609.07739, 2026) coupled to a linearly polarized cavity mode.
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
    E1 = [d_c + (E_bare[i] - E_shift) for i in [1, 2, 3]]
    E_XX = 2.0 * d_c - Delta_XX

    dim = 10
    H0 = np.zeros((dim, dim), dtype=complex)
    H0[1, 1] = d_c
    H0[2, 2], H0[3, 3], H0[4, 4] = E1[0], E1[1], E1[2]
    s1_c = 1 + idx_c
    s2_c = 5 + idx_c
    H0[1, s1_c] = H0[s1_c, 1] = g

    H0[5, 5] = 2.0 * d_c
    H0[6, 6], H0[7, 7], H0[8, 8] = d_c + E1[0], d_c + E1[1], d_c + E1[2]
    H0[9, 9] = E_XX
    H0[5, s2_c] = H0[s2_c, 5] = np.sqrt(2.0) * g
    H0[s2_c, 9] = H0[9, s2_c] = eta_XX * g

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
    rho0 = np.zeros((dim, dim), dtype=complex); rho0[0, 0] = 1.0
    def dcomm(r, ik, ib):
        return (-1j * (Xd @ r - r @ Xd))[np.ix_(ik, ib)].reshape(-1, order='F')

    v10 = np.linalg.solve(block_superop(H0, jumps, sec1, sec0), -dcomm(rho0, sec1, sec0))
    rho1 = np.zeros((dim, dim), dtype=complex)
    rho1[np.ix_(sec1, sec0)] = v10.reshape((4, 1), order='F')
    rho1[np.ix_(sec0, sec1)] = rho1[np.ix_(sec1, sec0)].conj().T

    v11 = np.linalg.solve(block_superop(H0, jumps, sec1, sec1), -dcomm(rho1, sec1, sec1))
    rho2 = np.zeros((dim, dim), dtype=complex)
    rho2[np.ix_(sec1, sec1)] = v11.reshape((4, 4), order='F')

    v20 = np.linalg.solve(block_superop(H0, jumps, sec2, sec0), -dcomm(rho1, sec2, sec0))
    rho2[np.ix_(sec2, sec0)] = v20.reshape((5, 1), order='F')
    rho2[np.ix_(sec0, sec2)] = rho2[np.ix_(sec2, sec0)].conj().T

    v21 = np.linalg.solve(block_superop(H0, jumps, sec2, sec1), -dcomm(rho2, sec2, sec1))
    rho3 = np.zeros((dim, dim), dtype=complex)
    rho3[np.ix_(sec2, sec1)] = v21.reshape((5, 4), order='F')
    rho3[np.ix_(sec1, sec2)] = rho3[np.ix_(sec2, sec1)].conj().T

    v22 = np.linalg.solve(block_superop(H0, jumps, sec2, sec2), -dcomm(rho3, sec2, sec2))
    rho22 = v22.reshape((5, 5), order='F')

    n_cav = np.real(rho2[1, 1])
    n2_cav = 2.0 * np.real(rho22[0, 0])
    p_coupled = np.real(rho2[s1_c, s1_c])
    p_shelved = sum(np.real(rho2[k, k]) for k in [2, 3, 4] if k != s1_c)
    return n2_cav / (n_cav**2), n_cav, p_coupled, p_shelved, rho1[1, 0]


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


def solve_N_emitters_perm_inv(N, g1, kap, gam, gs, n_empty, N_cav=10):
    """Exact permutation-invariant steady-state Lindblad solver for N identical 2LS with local gam, gs."""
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

    Omega = 0.5 * kap * np.sqrt(n_empty)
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
    C_drv = -1j * Omega * ((C_La + C_Lad) - (C_Ra + C_Rad))

    L = (sparse.kron(C_diss + C_drv, I_e, format='csc')
         + sparse.kron(C_I, E_diss, format='csc')
         - 1j * g1 * (sparse.kron(C_Lad, E_Lm, format='csc')
                      + sparse.kron(C_La, E_Lp, format='csc')
                      - sparse.kron(C_Rad, E_Rm, format='csc')
                      - sparse.kron(C_Ra, E_Rp, format='csc')))

    dim_tot = nc * nc * ne
    tr_row = np.zeros(dim_tot, dtype=complex)
    for m in range(nc):
        for si, s in enumerate(states):
            if s[1] == 0 and s[2] == 0:
                tr_row[idx(m, m, si)] = mult[si]

    L_lil = L.tolil()
    L_lil[0, :] = tr_row
    rhs = np.zeros(dim_tot, dtype=complex); rhs[0] = 1.0
    x = spsolve(L_lil.tocsc(), rhs)

    a_exp = 0.0j
    n_cav = 0.0
    p_top = 0.0
    for si, s in enumerate(states):
        if s[1] == 0 and s[2] == 0:
            w = mult[si]
            for m in range(nc - 1):
                a_exp += np.sqrt(m + 1) * w * x[idx(m + 1, m, si)]
            for m in range(nc):
                n_cav += m * w * np.real(x[idx(m, m, si)])
            p_top += w * np.real(x[idx(nc - 1, nc - 1, si)])
    a_emp = -2j * Omega / kap
    r_coh = np.real(1.0 - 2.0 * (a_exp / a_emp))
    return r_coh, n_cav, p_top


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
# VERIFICATION SECTION 1: THEOREM 1 (2LS PHOTON BLOCKADE UNDER PURE DEPHASING)
# ==============================================================================
def verify_section_1():
    print("=" * 80)
    print("SECTION 1: THEOREM 1 -- 2LS PHOTON BLOCKADE UNDER ARBITRARY PURE DEPHASING")
    print("=" * 80)
    # 1A: Cross-check block-perturbative solver vs independent full sparse Lindblad (2LS & 3LS)
    for label, pars, om_sp in [
        ("2LS strong", (3.0, 1.0, 0.2, 1.5, 3.0, 3.0, 0.0, 0.0, 0.0), 2e-4),
        ("2LS intermed", (1.15, 1.0, 0.05, 0.7, 1.15, 1.15, 0.0, 0.0, 0.0), 2e-4),
        ("3LS biexciton", (2.5, 1.0, 0.1, 1.2, 2.5, 2.5, 0.8, 0.3, 1.0), 1.5e-3),
    ]:
        g, kap, gam, gs, dc, da, Dxx, gA, eta = pars
        g2_p, I1_p, _, _ = g2_3ls_pert(g, kap, gam, gs, dc, da, Delta_XX=Dxx, gamma_Auger=gA, eta_XX=eta)
        g2_s, I1_s = g2_3ls_full_sparse(g, kap, gam, gs, dc, da, Delta_XX=Dxx, gamma_Auger=gA, eta_XX=eta, Omega=om_sp)
        rel_g2 = abs(g2_p - g2_s) / abs(g2_s)
        rel_I1 = abs(I1_p - I1_s) / abs(I1_s)
        print(f"  Cross-check [{label:13s}]: pert={g2_p:.8f}, sparse={g2_s:.8f} (rel={rel_g2:.2e}, I1_rel={rel_I1:.2e})")
        assert g2_s > 0.0 and rel_g2 < 5e-5 and rel_I1 < 5e-5

    # 1B: Verify exact 6-line bare-basis algebraic proof of Theorem 1 to machine precision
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

    # 1C: Verify Theorem 1 against numerical Lindblad at g = 1e5 & confirm 18x dephasing protection
    g_big = 1e5
    for kap, gam, gs in [(1.0, 0.0, 0.0), (1.0, 0.0, 1.0), (1.0, 0.0, 10.0), (1.0, 0.0, 100.0),
                         (1.0, 1.0, 0.0), (1.0, 1.0, 2.5), (1.0, 3.0, 7.0)]:
        g2_num = g2_3ls_pert(g_big, kap, gam, gs, g_big, g_big, eta_XX=0.0)[0]
        g2_ana = g2_thm1(g_big, kap, gam, gs)
        g2_nh = 9.0 * (kap + gam + gs)**2 / (4.0 * g_big**2)
        rel = abs(g2_num - g2_ana) / g2_ana
        print(f"  Thm 1 (k={kap}, g_rad={gam}, g*={gs:5.1f}): g^2*g2={g_big**2*g2_num:10.4f} vs {g_big**2*g2_ana:10.4f} (rel={rel:.2e}, NH/exact={g2_nh/g2_ana:5.2f}x)")
        assert rel < 1e-6
    # Verify exact room-T factorization (gam=0) and 18x limit
    assert abs(g2_thm1(1.0, 1.0, 0.0, 1000.0) - (1009.0 * 1002.0) / 8.0) < 1e-10
    assert abs((9.0 / 4.0) / (1.0 / 8.0) - 18.0) < 1e-15
    print("  [PASS] Section 1 verified.")


# ==============================================================================
# VERIFICATION SECTION 2: THEOREM 2 (BIEXCITON DARK-STATE FLOOR & PLASMONICS)
# ==============================================================================
def verify_section_2():
    print("\n" + "=" * 80)
    print("SECTION 2: THEOREM 2 -- BIEXCITON FLOOR, HARMONIC COLLAPSE & PLASMONIC AUDIT")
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
        # At gamma = gamma* = 0, exact harmonic collapse yields g^(2)(0) = 1 identically for all eta_XX > 0!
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
    # Verify exact 5/57 and universal 4/33 ceiling
    assert abs(g2_floor_analytic(1.0, 1.0, 1.0) - 5.0 / 57.0) < 1e-15
    assert abs(g2_floor_analytic(1.0, 1e6, 1.0) - 4.0 / 33.0) < 1e-6

    # 2C: Exact 2LS vs 3LS phase boundaries across gamma*/kappa
    print("\n  Phase boundaries (gamma_X -> 0, Delta_XX = 0, eta_XX = 1):")
    print(f"  {'gs/k':5s} | {'2LS LP<1':8s} | {'2LS LP<.5':9s} | {'2LS opt<.5':10s} | {'3LS LP<1':8s} | {'3LS LP<.5':9s} | {'C_c(2LS)':8s} | {'C_c(3LS)':8s} | {'g2_inf':8s}")
    for gs in [0.0, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
        kap, gam = 1.0, 1e-8
        g2_1 = 0.0 if gs == 0.0 else brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, eta_XX=0.0)[0] - 1.0, 0.1, 30.0)
        g2_05 = brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, eta_XX=0.0)[0] - 0.5, 0.1, 30.0)
        def min_2ls_dca0(g):
            grid = np.linspace(0.0, 3.0 * max(g, kap), 61)
            vs = [g2_3ls_pert(g, kap, gam, gs, dc, dc, eta_XX=0.0)[0] for dc in grid]
            i0 = int(np.argmin(vs))
            res = minimize_scalar(lambda dc: g2_3ls_pert(g, kap, gam, gs, dc, dc, eta_XX=0.0)[0],
                                  bounds=(grid[max(0, i0 - 1)], grid[min(len(grid) - 1, i0 + 1)]), method='bounded')
            return res.fun
        g2_opt05 = brentq(lambda g: min_2ls_dca0(g) - 0.5, 0.1, 30.0)
        g3_1 = brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, Delta_XX=0.0, eta_XX=1.0)[0] - 1.0, 0.1, 40.0)
        g3_05 = brentq(lambda g: g2_3ls_pert(g, kap, gam, gs, g, g, Delta_XX=0.0, eta_XX=1.0)[0] - 0.5, 0.1, 60.0)
        C2 = np.inf if gs == 0.0 else 4.0 * g2_05**2 / (kap * gs)
        C3 = np.inf if gs == 0.0 else 4.0 * g3_05**2 / (kap * gs)
        g2_inf = g2_floor_analytic(kap, gs, 1.0)
        print(f"  {gs:5.1f} | {g2_1:8.4f} | {g2_05:9.4f} | {g2_opt05:10.4f} | {g3_1:8.4f} | {g3_05:9.4f} | {C2:8.2f} | {C3:8.2f} | {g2_inf:8.5f}")
        if gs == 1.0:
            assert abs(g2_1 - 1.2538) < 1e-3
            assert abs(g2_05 - 2.2956) < 1e-3
            assert abs(g2_opt05 - 1.9580) < 1e-3
            assert abs(g3_05 - 5.5424) < 1e-3
            assert abs(C3 / C2 - 5.83) < 0.02

    # 2D: Room-temperature single-CQD plasmonic audit table
    print("\n  Room-temperature single-CQD plasmonic platforms (Delta_XX=20 meV, gamma_Auger=0.03 meV):")
    platforms = [
        ("Santhosh 2016 (bowtie, 1 QD max)", 120.0, 385.0, 130.0, 2e-5),
        ("Leng 2018 (NPoM, g*=70 meV)",      115.0, 100.0,  70.0, 2e-5),
        ("Leng 2018 (NPoM, opt g*=40 meV)",  115.0, 100.0,  40.0, 2e-5),
        ("Park 2019 (Tip, Fig2A g_JC=71.5)",  71.5, 126.0,  97.0, 2e-5),
        ("Park 2019 (Tip, max g_JC=81.5)",    81.5, 126.0,  97.0, 2e-5),
        ("Qin 2025 (Au slit, mean g=72.4)",   72.4, 128.9, 111.4, 2e-5),
        ("Qin 2025 (Au slit, best g=76.0)",   76.0, 109.8, 101.8, 2e-5),
    ]
    print(f"  {'Platform':34s} | {'g/k':4s} | {'C':5s} | {'2LS(LP)':7s} | {'2LS(d=0)':8s} | {'2LS(bnd)':8s} | {'3LS(LP)':7s} | {'3LS(d=0)':8s} | {'3LS(bnd)':8s}")
    for name, g, kap, gs, gamX in platforms:
        C = 4.0 * g**2 / (kap * (gamX + gs))
        I_emp = 4.0 / kap**2
        v2_lp = g2_3ls_pert(g, kap, gamX, gs, g, g, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=0.0)[0]
        v3_lp = g2_3ls_pert(g, kap, gamX, gs, g, g, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=1.0)[0]
        dcs = np.linspace(-3.0 * max(g, kap), 3.0 * max(g, kap), 241)
        v2_d0 = min(g2_3ls_pert(g, kap, gamX, gs, dc, dc, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=0.0)[0] for dc in dcs)
        v3_d0 = min(g2_3ls_pert(g, kap, gamX, gs, dc, dc, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=1.0)[0] for dc in dcs)
        dcas = np.linspace(-1.5 * kap, 1.5 * kap, 31)
        dcs_b = np.linspace(-3.0 * max(g, kap), 3.0 * max(g, kap), 81)
        v2_bnd, v3_bnd = 1e9, 1e9
        for dca in dcas:
            for dc in dcs_b:
                g2_2, I2, _, _ = g2_3ls_pert(g, kap, gamX, gs, dc, dc - dca, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=0.0)
                if I2 >= 0.05 * I_emp and g2_2 < v2_bnd:
                    v2_bnd = g2_2
                g2_3, I3, _, _ = g2_3ls_pert(g, kap, gamX, gs, dc, dc - dca, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=1.0)
                if I3 >= 0.05 * I_emp and g2_3 < v3_bnd:
                    v3_bnd = g2_3
        print(f"  {name:34s} | {g/kap:4.2f} | {C:5.2f} | {v2_lp:7.4f} | {v2_d0:8.4f} | {v2_bnd:8.4f} | {v3_lp:7.4f} | {v3_d0:8.4f} | {v3_bnd:8.4f}")
        if "opt" not in name:
            # All 4 nominal published room-T single-CQD plasmonic devices are strictly bunched in 3LS!
            assert v3_bnd > 1.00
        if "g*=70" in name:
            assert abs(v2_d0 - 0.7615) < 1e-3 and abs(v2_bnd - 0.5707) < 2e-3 and v3_bnd > 1.01
    # Open dark-field scattering check on Leng 2018 (xi_open=0.05, |d_ca|<=150 meV)
    g2_open_2ls = g2_3ls_pert(115.0, 100.0, 2e-5, 70.0, -225.0, -75.0, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=0.0, xi_open=0.05)[0]
    g2_open_3ls_res = min(g2_3ls_pert(115.0, 100.0, 2e-5, 70.0, dc, dc, Delta_XX=20.0, gamma_Auger=0.03, eta_XX=1.0, xi_open=0.05)[0]
                          for dc in np.linspace(-250, 250, 201))
    print(f"  Leng 2018 open scattering (xi=0.05): 3LS(d_ca=0) min={g2_open_3ls_res:.4f} (>1), 2LS(d_ca=-150)={g2_open_2ls:.4f} (<0.5!)")
    assert g2_open_3ls_res > 1.02 and g2_open_2ls < 0.48
    print("  [PASS] Section 2 verified.")


# ==============================================================================
# VERIFICATION SECTION 3: THEOREM 3 (REFLECTION FIDELITY & PMC13632752 AUDIT)
# ==============================================================================
def verify_section_3():
    print("\n" + "=" * 80)
    print("SECTION 3: THEOREM 3 -- REFLECTION PARTITION, FIDELITY & PMC13632752 AUDIT")
    print("=" * 80)
    # 3A: Exact coherent/incoherent reflection energy partition
    for g, kap, gam, gs, eta_c in [
        (1.0, 1.0, 0.01, 3.99, 1.0),
        (1.0, 1.0, 0.01, 0.99, 1.0),
        (0.5, 1.0, 0.50, 0.50, 1.0),
        (0.037, 0.106, 0.010, 0.240, 0.9),
        (115.0, 100.0, 2e-5, 70.0, 0.5),
    ]:
        C = 4.0 * g**2 / (kap * (gam + gs))
        _, n_cav, _, a_coh = g2_3ls_pert(g, kap, gam, gs, 0.0, 0.0, eta_XX=0.0)
        r_coh = 1.0 - 2.0 * eta_c / (1.0 + C)
        P_inc_num = (eta_c * kap)**2 * (n_cav - abs(a_coh)**2)
        R = 4.0 * g**2 / (kap + gam + gs)
        gam_eff = kap * R / (kap + R)
        P_inc_ana = (4.0 * eta_c**2 * C / (1.0 + C)**2) * (gs / (gam + gs)) * (gam_eff / (gam + gam_eff))
        assert abs(P_inc_num - P_inc_ana) < 1e-12
    print("  Exact reflection partition |r_coh|^2 + P_inc_refl verified to < 1e-12.")

    # 3B: Exact Duan-Kimble postselected fidelity cooperativity penalties (eta_c = 1)
    C_rad_90 = np.sqrt(0.90 / 0.10)              # 3.0000
    C_deph_90 = np.sqrt(0.90) / (1.0 - np.sqrt(0.90))  # 18.4868
    C_rad_99 = np.sqrt(0.99 / 0.01)              # 9.9499
    C_deph_99 = np.sqrt(0.99) / (1.0 - np.sqrt(0.99))  # 198.4975
    print(f"  DK F_post>=0.90: C_rad={C_rad_90:.4f}, C_deph={C_deph_90:.4f} (penalty={C_deph_90/C_rad_90:.2f}x)")
    print(f"  DK F_post>=0.99: C_rad={C_rad_99:.4f}, C_deph={C_deph_99:.4f} (penalty={C_deph_99/C_rad_99:.2f}x)")
    assert abs(C_deph_90 / C_rad_90 - 6.1623) < 1e-3
    assert abs(C_deph_99 / C_rad_99 - 19.9497) < 1e-3

    # 3C: Off-resonant phase-shift bound check (Cagnon-Trouche 2026 & PMC13632752 upper bound)
    dels = np.linspace(-2.0, 2.0, 40001)
    C_ct = 4.0 * 0.037**2 / (0.106 * 0.250)
    r_emp = 1.0 - 2.0 / (1.0 - 2j * dels / 0.106)
    r_cpl = 1.0 - 2.0 / (1.0 - 2j * dels / 0.106 + C_ct / (1.0 - 2j * dels / 0.250))
    dphi_ct = np.max(np.abs(np.angle(r_cpl * np.conj(r_emp))))
    print(f"  Cagnon-Trouche 2026 (C={C_ct:.4f}, eta_c=1): max |Delta_phi| = {dphi_ct:.5f} rad ({np.degrees(dphi_ct):.2f} deg)")
    assert abs(np.degrees(dphi_ct) - 3.475) < 0.02 and dphi_ct < np.arcsin(C_ct)

    # 3D: Five-point quantitative electromagnetic & cQED audit of PMC13632752 (Hu et al., Sci. Adv. 2026)
    h = 6.62607015e-34; hbar = h / (2.0 * np.pi); c = 2.99792458e8
    eps0 = 8.8541878128e-12; e_q = 1.602176634e-19; Debye = 3.33564e-30
    lam_probe = 780e-9; n_su8 = 1.57; L_su8 = 2.37e-6; Q_sim = 63.0
    omega_p = 2.0 * np.pi * c / lam_probe
    lam_n = lam_probe / n_su8
    V_dl = lam_n**3
    V_fp_lb = 0.5 * L_su8 * (lam_n**2)  # generous lower bound: 2.39 (lam/n)^3
    hbar_kap = (hbar * omega_p / e_q) / Q_sim * 1e3  # 25.24 meV
    E_749 = h * c / (749e-9 * e_q); E_805 = h * c / (805e-9 * e_q)
    dE_fig4b = (E_749 - E_805) * 1e3  # 115.2 meV -> g_implied = 57.6 meV
    g_imp = 0.5 * dE_fig4b

    # Vacuum upper bound on mu from tau=33 ns (Qin 2025 Qdot) -> 6.8 D; extreme mu = 50 D (Saxena 2019)
    mu_33ns = np.sqrt((1.0 / 33e-9) * 3.0 * np.pi * eps0 * hbar * c**3 / omega_p**3)
    g1_33ns = (hbar * mu_33ns * np.sqrt(omega_p / (2.0 * hbar * eps0 * n_su8**2 * V_fp_lb))) / e_q * 1e3
    g1_50D = (hbar * (50.0 * Debye) * np.sqrt(omega_p / (2.0 * hbar * eps0 * n_su8**2 * V_fp_lb))) / e_q * 1e3
    C1_max = 4.0 * g1_50D**2 / (hbar_kap * 100.0)
    g_req_rad = g_imp * 1e-3 * e_q / hbar
    V_req_10D = (10.0 * Debye)**2 * omega_p / (2.0 * hbar * eps0 * n_su8**2 * g_req_rad**2) * 1e27  # nm^3
    V_req_50D = (50.0 * Debye)**2 * omega_p / (2.0 * hbar * eps0 * n_su8**2 * g_req_rad**2) * 1e27  # nm^3
    print(f"  PMC13632752 Audit (i) Dipole bound: V_FP>={V_fp_lb*1e18:.4f} um^3 ({V_fp_lb/V_dl:.2f} (lam/n)^3), "
          f"kap={hbar_kap:.2f} meV, Fig4B dE={dE_fig4b:.1f} meV (g_imp={g_imp:.1f} meV)")
    print(f"    mu(33ns)={mu_33ns/Debye:.2f} D => g1<={g1_33ns:.4f} meV ({g_imp/g1_33ns:.0f}x below); "
          f"mu=50 D => g1<={g1_50D:.4f} meV ({g_imp/g1_50D:.0f}x below), C1<={C1_max:.2e}")
    print(f"    To reach g={g_imp:.1f} meV requires V_m={V_req_10D:.1f} nm^3 (10 D) to {V_req_50D:.0f} nm^3 (50 D)")
    assert g_imp / g1_50D > 390.0 and g_imp / g1_33ns > 2800.0 and C1_max < 4e-5

    # Audit (ii): Passive single-mode cavity phase-excursion bound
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

    # Audit (iii): CW 532 nm photon flux per exciton lifetime & probe occupancy
    lam_pump = 532e-9; Q_ass = 100.0; eta_ass = 0.5
    omega_pump = 2.0 * np.pi * c / lam_pump
    P1_field = 2.0 * (omega_pump / (2.0 * Q_ass)) * hbar * omega_pump / eta_ass  # 26.4 uW
    P1_fwhm = 2.0 * (omega_pump / Q_ass) * hbar * omega_pump / eta_ass            # 52.9 uW
    photons_per_tauX_low = (P1_field / (hbar * omega_pump)) * 20e-9
    photons_per_tauX_hi = (P1_fwhm / (hbar * omega_pump)) * 33e-9
    n_probe_4nW = 0.5 * 4e-9 / (2.0 * (omega_p / (2.0 * Q_ass)) * hbar * omega_p)
    print(f"  PMC13632752 Audit (iii) CW flux: P1={P1_field*1e6:.2f}-{P1_fwhm*1e6:.2f} uW => "
          f"{photons_per_tauX_low:.2e}-{photons_per_tauX_hi:.2e} photons/tau_X; 4 nW probe n_probe={n_probe_4nW:.2e}")
    assert 1.4e6 < photons_per_tauX_low < 1.5e6 and 4.6e6 < photons_per_tauX_hi < 4.7e6 and n_probe_4nW < 4e-4

    # Audit (iv): Collective N-emitter Tavis-Cummings saturation scaling (N=1,2,3)
    print("  PMC13632752 Audit (iv) Collective N-emitter pi-flip saturation scaling:")
    g1, kap, gam, gs = 0.6, 1.0, 0.2, 0.52
    # First cross-check perm-inv vs full 2^N tensor product at N=1 and N=2!
    for N_chk, n_test in [(1, 0.4), (2, 1.4)]:
        r_pi = solve_N_emitters_perm_inv(N_chk, g1, kap, gam, gs, n_test, N_cav=8)[0]
        r_ft = solve_N_emitters_full_tensor(N_chk, g1, kap, gam, gs, n_test, N_cav=8)
        assert abs(r_pi - r_ft) < 1e-12
    print("    Cross-check perm-inv vs full 2^N Lindblad (N=1,2): exact to < 1e-12.")

    # Case A: fixed g1 = 0.6
    flips_A = []
    for N, (lo, hi) in [(1, (0.2, 0.8)), (2, (1.0, 2.0)), (3, (2.0, 3.2))]:
        nf = brentq(lambda x: solve_N_emitters_perm_inv(N, g1, kap, gam, gs, x, N_cav=10)[0], lo, hi, xtol=1e-4)
        _, ncf, ptf = solve_N_emitters_perm_inv(N, g1, kap, gam, gs, nf, N_cav=10)
        flips_A.append(nf)
        print(f"    Fixed g1=0.6, N={N}: n_empty*(pi-flip) = {nf:.5f} (n_cav*={ncf:.4f}, p_top={ptf:.2e})")
        assert ptf < 1e-4
    assert flips_A[0] < flips_A[1] < flips_A[2]
    assert abs(flips_A[0] - 0.4180) < 1e-3 and abs(flips_A[1] - 1.4537) < 1e-3 and abs(flips_A[2] - 2.5178) < 1e-3

    # Case B: fixed collective splitting sqrt(N)*g1 = 0.8 (identical linear splitting / C_N = 3.56)
    g_eff = 0.8
    flips_B = []
    for N, (lo, hi) in [(1, (0.3, 1.5)), (2, (0.8, 2.5)), (3, (1.2, 3.5))]:
        gsing = g_eff / np.sqrt(N)
        nf = brentq(lambda x: solve_N_emitters_perm_inv(N, gsing, kap, gam, gs, x, N_cav=10)[0], lo, hi, xtol=1e-4)
        _, ncf, ptf = solve_N_emitters_perm_inv(N, gsing, kap, gam, gs, nf, N_cav=10)
        flips_B.append(nf)
        print(f"    Fixed sqrt(N)g1=0.8, N={N}: n_empty*(pi-flip) = {nf:.5f} ({nf/flips_B[0]:.2f}x, p_top={ptf:.2e})")
        assert ptf < 1e-5
    assert flips_B[0] < flips_B[1] < flips_B[2]
    assert abs(flips_B[2] / flips_B[0] - 1.75) < 0.02
    print("  [PASS] Section 3 verified.")


# ==============================================================================
# VERIFICATION SECTION 4: 5-LEVEL CRYOGENIC CsPbBr3 pQD + SVERKO 2026 EFSR
# ==============================================================================
def verify_section_4():
    print("\n" + "=" * 80)
    print("SECTION 4: 5-LEVEL CRYOGENIC CsPbBr3 pQD + SVERKO 2026 EFSR ROADMAP")
    print("=" * 80)
    # 4A: Independent full sparse cross-check of 5-level EFSR solver
    for st, T_K in [('b', 4.0), ('a', 4.0), ('b', 10.0), ('a', 1.8)]:
        g2_p, n_p, _, _, _ = g2_perovskite_triplet_efsr(0.20, 0.10, 0.0066, 0.02, 0.20, coupled_state=st, T_K=T_K, Delta_XX=2.0)
        g2_s, n_s = g2_perovskite_full_sparse(0.20, 0.10, 0.0066, 0.02, 0.20, coupled_state=st, T_K=T_K, Delta_XX=2.0, Omega=3e-5)
        rel_g2 = abs(g2_p - g2_s) / g2_s
        rel_n = abs(n_p - n_s) / n_s
        print(f"  5-level cross-check (|{st}>, T={T_K:4.1f}K): pert={g2_p:.8f}, sparse={g2_s:.8f} (rel={rel_g2:.2e}, n_rel={rel_n:.2e})")
        assert rel_g2 < 1e-5 and rel_n < 1e-5

    # 4B: Verify exact T=0 upper-state cooperativity & strong-coupling blockade EFSR penalties
    r_efsr = 0.64; Gam = 0.0066; kap = 0.020
    # T=0 cooperativity ratio C_a / C_b = 1 / (1 + 2*r_efsr) = 1 / 2.28 = 0.4386
    _, _, _, _, a_b0 = g2_perovskite_triplet_efsr(0.100, kap, Gam, 0.0, 0.0, coupled_state='b', T_K=0.0, Delta_XX=25.0)
    _, _, _, _, a_a0 = g2_perovskite_triplet_efsr(0.100, kap, Gam, 0.0, 0.0, coupled_state='a', T_K=0.0, Delta_XX=25.0)
    rb0 = np.real(1.0 - 1j * kap * a_b0); ra0 = np.real(1.0 - 1j * kap * a_a0)
    Cb0 = (1.0 + rb0) / (1.0 - rb0); Ca0 = (1.0 + ra0) / (1.0 - ra0)
    assert abs(Ca0 / Cb0 - 1.0 / (1.0 + 2.0 * r_efsr)) < 1e-6
    # Strong-coupling blockade penalty at g = 0.5 meV, T = 0: [(kap + 2.28*Gam)/(kap + Gam)]^2 = 1.736
    g2_b_sc = g2_perovskite_triplet_efsr(0.5, kap, Gam, 0.0, 0.5, coupled_state='b', T_K=0.0, Delta_XX=25.0)[0]
    g2_a_sc = g2_perovskite_triplet_efsr(0.5, kap, Gam, 0.0, 0.5, coupled_state='a', T_K=0.0, Delta_XX=25.0)[0]
    pred_ratio = ((kap + (1.0 + 2.0 * r_efsr) * Gam) / (kap + Gam))**2
    print(f"  T=0 EFSR penalties: C_a/C_b = {Ca0/Cb0:.5f} (exact {1/(1+2*r_efsr):.5f}); "
          f"g2_a/g2_b (g=500 ueV) = {g2_a_sc/g2_b_sc:.4f} (pred {pred_ratio:.4f})")
    assert abs(g2_a_sc / g2_b_sc - pred_ratio) < 0.01

    # 4C: Complete Cryogenic CsPbBr3 Roadmap Table (NC1: D1=0.48, D2=0.15 meV, Delta_XX=25 meV)
    print("\n  Cryogenic CsPbBr3 pQD Roadmap (Cagnon-Trouche 2026 -> High-F Fiber FP):")
    print(f"  {'Scenario':34s} | {'St':2s} | {'C_eff':6s} | {'g2(g)':7s} | {'p_sh/pX':7s} | {'F_uncond':8s} | {'F_post':8s}")
    roadmap = [
        ("Cagnon-Trouche 10K (37,106,240)",  0.037, 0.106, 0.010,  0.240, 10.0),
        ("Same cav 4K EFSR-lim (37,106,0)",  0.037, 0.106, 0.0066, 0.000,  4.0),
        ("Modest 4K (100,50,10 ueV)",        0.100, 0.050, 0.0066, 0.010,  4.0),
        ("High-F FP 4K (100,20,0 ueV)",      0.100, 0.020, 0.0066, 0.000,  4.0),
        ("High-F FP 1.8K (100,20,0 ueV)",    0.100, 0.020, 0.0066, 0.000,  1.8),
        ("Najer-class 4K (200,20,0 ueV)",    0.200, 0.020, 0.0066, 0.000,  4.0),
        ("Najer-class 1.8K (200,20,0 ueV)",  0.200, 0.020, 0.0066, 0.000,  1.8),
    ]
    for label, g, kap_v, Gam_v, gs_ext, T_K in roadmap:
        for st in ['b', 'a']:
            g2_lp, _, pc, ps, _ = g2_perovskite_triplet_efsr(g, kap_v, Gam_v, gs_ext, g, coupled_state=st, T_K=T_K, Delta_XX=25.0)
            _, nc0, _, _, a0 = g2_perovskite_triplet_efsr(g, kap_v, Gam_v, gs_ext, 0.0, coupled_state=st, T_K=T_K, Delta_XX=25.0)
            r_coh = np.real(1.0 - 1j * kap_v * a0)
            P_inc = (kap_v**2) * (nc0 - abs(a0)**2)
            C_eff = (1.0 + r_coh) / (1.0 - r_coh)
            F_uncond = (0.5 * (1.0 + r_coh))**2
            F_post = F_uncond / (0.5 * (1.0 + r_coh**2 + P_inc))
            print(f"  {label:34s} | |{st}> | {C_eff:6.2f} | {g2_lp:7.4f} | {ps/(pc+ps):7.3f} | {F_uncond:8.4f} | {F_post:8.4f}")
            if "Same cav 4K" in label and st == 'b':
                assert abs(C_eff - 5.87) < 0.05 and abs(F_post - 0.9433) < 1e-3 and g2_lp > 1.2
            if "High-F FP 4K" in label and st == 'b':
                assert abs(g2_lp - 0.1624) < 1e-3 and F_uncond > 0.99
            if "High-F FP 1.8K" in label and st == 'b':
                assert abs(g2_lp - 0.1482) < 1e-3 and F_uncond > 0.993
            if "Najer-class 1.8K" in label and st == 'b':
                assert abs(g2_lp - 0.0391) < 1e-3

    # Also check NC3 smaller splitting (D1=0.21, D2=0.21 meV) at 4 K and 1.8 K
    g2_nc3_4K = g2_perovskite_triplet_efsr(0.100, 0.020, 0.0066, 0.0, 0.100, coupled_state='b', T_K=4.0, Delta1=0.21, Delta2=0.21, Delta_XX=25.0)[0]
    g2_nc3_18K = g2_perovskite_triplet_efsr(0.100, 0.020, 0.0066, 0.0, 0.100, coupled_state='b', T_K=1.8, Delta1=0.21, Delta2=0.21, Delta_XX=25.0)[0]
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
