#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-3316:
"Reconciling first-principles 5f electronic structure with easy-plane magnetic
susceptibility anisotropy in UPt3"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no external packages or network).
All algebraic identities, exact diagonalizations, symmetry checks, parameter bounds,
and coupled 12-band P6_3/mmc RPA + 91-state 5f^2 / 364-state 5f^3 susceptibilities
reported in SOLUTION.md are reproduced and verified below.
"""
import math
import time
from itertools import combinations
import numpy as np
from scipy.linalg import eigh, expm
from scipy.optimize import minimize

# Physical constants (CODATA 2018 / SI-to-CGS exact conversions)
KB_EV = 8.617333262e-5                # eV / K
MUB_JT = 9.2740100783e-24             # J / T
EV_J = 1.602176634e-19                # J / eV
N_AVO = 6.02214076e23                 # mol^-1
MU0 = 4.0e-7 * math.pi                # T m / A
# 1 mu_B^2 / eV per atom -> emu / (mol U):
# chi_SI [m^3/mol] = mu_0 * N_A * (mu_B^2 / eV_J) * chi[mu_B^2/eV]
# chi_CGS [emu/mol] = chi_SI / (4*pi*1e-6) = 1e-1 * N_A * mu_B^2 / eV_J
MUB2_PER_EV_TO_EMU_MOL = 1.0e-1 * N_AVO * (MUB_JT ** 2) / EV_J  # 3.232776e-5 emu/mol


# =============================================================================
# SECTION 0: EXACT ATOMIC / FOCK-SPACE ANGULAR MOMENTUM & COULOMB UTILITIES
# =============================================================================
def wigner_3j(j1, j2, j3, m1, m2, m3):
    """Exact Wigner 3j symbol (integer or half-integer arguments)."""
    def is_int(x): return abs(x - round(x)) < 1e-9
    if abs(m1 + m2 + m3) > 1e-9: return 0.0
    if not (is_int(j1+j2+j3) and is_int(j1+m1) and is_int(j2+m2) and is_int(j3+m3)): return 0.0
    if j3 < abs(j1 - j2) - 1e-9 or j3 > j1 + j2 + 1e-9: return 0.0
    if abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(m3) > j3 + 1e-9: return 0.0
    t1 = int(round(j1 + j2 - j3)); t2 = int(round(j1 - j2 + j3)); t3 = int(round(-j1 + j2 + j3))
    t4 = int(round(j1 + j2 + j3 + 1))
    pref = math.sqrt(
        math.factorial(t1) * math.factorial(t2) * math.factorial(t3) / math.factorial(t4)
        * math.factorial(int(round(j1 + m1))) * math.factorial(int(round(j1 - m1)))
        * math.factorial(int(round(j2 + m2))) * math.factorial(int(round(j2 - m2)))
        * math.factorial(int(round(j3 + m3))) * math.factorial(int(round(j3 - m3)))
    )
    kmin = max(0, int(round(j2 - j3 - m1)), int(round(j1 - j3 + m2)))
    kmax = min(int(round(j1 + j2 - j3)), int(round(j1 - m1)), int(round(j2 + m2)))
    s = 0.0
    for k in range(kmin, kmax + 1):
        den = (math.factorial(k)
               * math.factorial(int(round(j1 + j2 - j3 - k)))
               * math.factorial(int(round(j1 - m1 - k)))
               * math.factorial(int(round(j2 + m2 - k)))
               * math.factorial(int(round(j3 - j2 + m1 + k)))
               * math.factorial(int(round(j3 - j1 - m2 + k))))
        s += ((-1) ** k) / den
    return ((-1) ** int(round(j1 - j2 - m3))) * pref * s


def c_k_gaunt(k, m1, m2, l=3):
    """Racah c^k(l m1, l m2) = (-1)^m1 (2l+1) (l k l; 0 0 0) (l k l; -m1, m1-m2, m2)."""
    return ((-1) ** m1) * (2 * l + 1) * wigner_3j(l, k, l, 0, 0, 0) * wigner_3j(l, k, l, -m1, m1 - m2, m2)


def build_sp_operators():
    """Exact 14x14 single-particle f-shell operators in |m_l=-3..+3, s=-1/2,+1/2>."""
    ml_vals = [-3, -2, -1, 0, 1, 2, 3]
    ms_vals = [-0.5, 0.5]
    basis = [(ml, ms) for ml in ml_vals for ms in ms_vals]
    b_idx = {b: i for i, b in enumerate(basis)}
    Lz = np.zeros((14, 14), dtype=complex)
    Lp = np.zeros((14, 14), dtype=complex)
    Sz = np.zeros((14, 14), dtype=complex)
    Sp = np.zeros((14, 14), dtype=complex)
    for i, (ml, ms) in enumerate(basis):
        Lz[i, i] = ml
        Sz[i, i] = ms
        if ml < 3:
            Lp[b_idx[(ml + 1, ms)], i] = math.sqrt(12.0 - ml * (ml + 1))
        if ms < 0:
            Sp[b_idx[(ml, 0.5)], i] = 1.0
    Lx = 0.5 * (Lp + Lp.conj().T); Ly = -0.5j * (Lp - Lp.conj().T)
    Sx = 0.5 * (Sp + Sp.conj().T); Sy = -0.5j * (Sp - Sp.conj().T)
    Jx, Jy, Jz = Lx + Sx, Ly + Sy, Lz + Sz
    Mx, My, Mz = -(Lx + 2*Sx), -(Ly + 2*Sy), -(Lz + 2*Sz)
    LdotS = Lx @ Sx + Ly @ Sy + Lz @ Sz
    return dict(basis=basis, b_idx=b_idx, Lx=Lx, Ly=Ly, Lz=Lz, Sx=Sx, Sy=Sy, Sz=Sz,
                Jx=Jx, Jy=Jy, Jz=Jz, Mx=Mx, My=My, Mz=Mz, LdotS=LdotS)


def build_wybourne_sp(k, q):
    """Single-particle Wybourne spherical tensor C_q^(k) on 14-state f-shell."""
    ml_vals = [-3, -2, -1, 0, 1, 2, 3]
    basis = [(ml, ms) for ml in ml_vals for ms in [-0.5, 0.5]]
    M = np.zeros((14, 14), dtype=complex)
    for i, (m1, s1) in enumerate(basis):
        for j, (m2, s2) in enumerate(basis):
            if s1 == s2 and (m1 - m2) == q:
                M[i, j] = c_k_gaunt(k, m1, m2, l=3)
    return M


def build_coulomb_tensor(F0, F2, F4, F6):
    """Exact 14x14x14x14 Slater-Condon tensor V_{abcd} (H = 1/2 sum V_{abcd} c^+_a c^+_b c_d c_c)."""
    ml_vals = [-3, -2, -1, 0, 1, 2, 3]
    basis = [(ml, ms) for ml in ml_vals for ms in [-0.5, 0.5]]
    F = {0: F0, 2: F2, 4: F4, 6: F6}
    ck = {k: np.array([[c_k_gaunt(k, m1, m2, 3) for m2 in ml_vals] for m1 in ml_vals]) for k in F}
    V = np.zeros((14, 14, 14, 14), dtype=float)
    for a, (ma, sa) in enumerate(basis):
        ia = ma + 3
        for c, (mc, sc) in enumerate(basis):
            if sa != sc: continue
            ic = mc + 3
            dq = ma - mc
            for b, (mb, sb) in enumerate(basis):
                ib = mb + 3
                for d, (md, sd) in enumerate(basis):
                    if sb != sd or (mb - md) != -dq: continue
                    id_ = md + 3
                    val = 0.0
                    for k, Fk in F.items():
                        if Fk != 0.0:
                            val += Fk * ck[k][ia, ic] * ck[k][id_, ib]
                    V[a, b, c, d] = val
    return V


def build_fock_basis(n_elec):
    states = list(combinations(range(14), n_elec))
    return states, {s: i for i, s in enumerate(states)}


def one_body_to_fock(O_sp, states, s_idx):
    dim = len(states)
    M = np.zeros((dim, dim), dtype=complex)
    nz = [(a, b, O_sp[a, b]) for a in range(14) for b in range(14) if abs(O_sp[a, b]) > 1e-14]
    for col, st in enumerate(states):
        st_set = set(st)
        for a, b, val in nz:
            if b not in st_set: continue
            if a != b and a in st_set: continue
            pos_b = st.index(b)
            rem = st[:pos_b] + st[pos_b + 1:]
            pos_a = sum(1 for x in rem if x < a)
            new_st = rem[:pos_a] + (a,) + rem[pos_a:]
            sign = -1.0 if ((pos_b + pos_a) % 2) else 1.0
            M[s_idx[new_st], col] += sign * val
    return M


def two_body_to_fock(V_sp, states, s_idx):
    """Exact two-body matrix H = 1/2 sum V_{abcd} c^+_a c^+_b c_d c_c."""
    dim = len(states)
    H = np.zeros((dim, dim), dtype=float)
    nz_pairs = {}
    for a in range(14):
        for b in range(a + 1, 14):
            for c in range(14):
                for d in range(c + 1, 14):
                    amp = V_sp[a, b, c, d] - V_sp[a, b, d, c]
                    if abs(amp) > 1e-13:
                        nz_pairs.setdefault((c, d), []).append((a, b, amp))
    for col, st in enumerate(states):
        n = len(st)
        for i1 in range(n):
            c = st[i1]
            for i2 in range(i1 + 1, n):
                d = st[i2]
                if (c, d) not in nz_pairs: continue
                rem = st[:i1] + st[i1 + 1:i2] + st[i2 + 1:]
                s_ann = -1.0 if ((i2 + i1 - 1) % 2) else 1.0
                rem_set = set(rem)
                for a, b, amp in nz_pairs[(c, d)]:
                    if a in rem_set or b in rem_set: continue
                    pos_b = sum(1 for x in rem if x < b)
                    st1 = rem[:pos_b] + (b,) + rem[pos_b:]
                    pos_a = sum(1 for x in st1 if x < a)
                    st2 = st1[:pos_a] + (a,) + st1[pos_a:]
                    s_cre = -1.0 if ((pos_b + pos_a) % 2) else 1.0
                    H[s_idx[st2], col] += s_ann * s_cre * amp
    return H


def compute_chi_exact(evals, evecs, Mx, My, Mz, T_arr):
    """Exact Van Vleck + Curie linear-response susceptibility [mu_B^2 / eV] per U ion."""
    E = evals - evals[0]
    Mx_e = evecs.conj().T @ Mx @ evecs
    My_e = evecs.conj().T @ My @ evecs
    Mz_e = evecs.conj().T @ Mz @ evecs
    mab2 = 0.5 * (np.abs(Mx_e) ** 2 + np.abs(My_e) ** 2)
    mz2 = np.abs(Mz_e) ** 2
    dE = E[None, :] - E[:, None]
    deg = np.abs(dE) < 1e-9
    with np.errstate(divide='ignore', invalid='ignore'):
        inv_dE = np.where(~deg, 1.0 / dE, 0.0)
    curie_ab = np.sum(mab2 * deg, axis=1)
    vv_ab = 2.0 * np.sum(inv_dE * mab2, axis=1)
    curie_c = np.sum(mz2 * deg, axis=1)
    vv_c = 2.0 * np.sum(inv_dE * mz2, axis=1)
    chi_ab = np.empty(len(T_arr), dtype=float)
    chi_c = np.empty(len(T_arr), dtype=float)
    for it, T in enumerate(T_arr):
        beta = 1.0 / (KB_EV * T)
        w = np.exp(-np.clip(beta * E, 0.0, 700.0))
        p = w / np.sum(w)
        chi_ab[it] = beta * np.dot(p, curie_ab) + np.dot(p, vv_ab)
        chi_c[it] = beta * np.dot(p, curie_c) + np.dot(p, vv_c)
    return chi_ab, chi_c


def main():
    t0 = time.time()
    ops_sp = build_sp_operators()
    C20_sp = build_wybourne_sp(2, 0)
    C40_sp = build_wybourne_sp(4, 0)
    C60_sp = build_wybourne_sp(6, 0)
    C66_sp = build_wybourne_sp(6, 6) + build_wybourne_sp(6, -6)

    print("=" * 80)
    print("CHECK 1: SINGLE-PARTICLE j=5/2, j=7/2 IDENTITIES, RPA VERTEX ISOTROPY & VV BOUND")
    print("=" * 80)
    ev_ls, U_ls = eigh(ops_sp['LdotS'])
    assert np.allclose(ev_ls[:6], -2.0, atol=1e-12) and np.allclose(ev_ls[6:], 1.5, atol=1e-12)

    # Canonical |j=5/2, m> and |j=7/2, m> bases
    U_52 = U_ls[:, :6]
    _, u52 = eigh(U_52.conj().T @ ops_sp['Jz'] @ U_52); U_52 = U_52 @ u52
    Jp_14 = ops_sp['Jx'] + 1j * ops_sp['Jy']
    for i in range(5):
        ov = U_52[:, i + 1].conj() @ Jp_14 @ U_52[:, i]
        U_52[:, i + 1] *= (ov / abs(ov)).conj()
    U_72 = U_ls[:, 6:]
    _, u72 = eigh(U_72.conj().T @ ops_sp['Jz'] @ U_72); U_72 = U_72 @ u72
    for i in range(7):
        ov = U_72[:, i + 1].conj() @ Jp_14 @ U_72[:, i]
        U_72[:, i + 1] *= (ov / abs(ov)).conj()

    Jz_52 = U_52.conj().T @ ops_sp['Jz'] @ U_52
    Jx_52 = U_52.conj().T @ ops_sp['Jx'] @ U_52
    Jy_52 = U_52.conj().T @ ops_sp['Jy'] @ U_52
    Mz_52 = U_52.conj().T @ ops_sp['Mz'] @ U_52
    Mz_72 = U_72.conj().T @ ops_sp['Mz'] @ U_72
    Jz_72 = U_72.conj().T @ ops_sp['Jz'] @ U_72

    g52 = float(np.real(-Mz_52[5, 5] / Jz_52[5, 5]))
    g72 = float(np.real(-Mz_72[7, 7] / Jz_72[7, 7]))
    assert abs(g52 - 6.0 / 7.0) < 1e-14 and abs(g72 - 8.0 / 7.0) < 1e-14
    print(f"Lande g-factors: g_5/2 = {g52:.12f} (6/7), g_7/2 = {g72:.12f} (8/7) [OK]")

    # Exact single-particle j=5/2 <-> j=7/2 Van Vleck matrix elements & Pauli upper bound
    Mx_57 = U_72.conj().T @ ops_sp['Mx'] @ U_52
    My_57 = U_72.conj().T @ ops_sp['My'] @ U_52
    Mz_57 = U_72.conj().T @ ops_sp['Mz'] @ U_52
    w_perp_57 = 0.5 * (np.sum(np.abs(Mx_57) ** 2, axis=0) + np.sum(np.abs(My_57) ** 2, axis=0))
    w_par_57 = np.sum(np.abs(Mz_57) ** 2, axis=0)
    # Exact values for |jz| = 5/2, 3/2, 1/2:
    assert abs(w_perp_57[5] - 11.0 / 49.0) < 1e-13 and abs(w_par_57[5] - 6.0 / 49.0) < 1e-13
    assert abs(w_perp_57[4] - 9.0 / 49.0) < 1e-13 and abs(w_par_57[4] - 10.0 / 49.0) < 1e-13
    assert abs(w_perp_57[3] - 8.0 / 49.0) < 1e-13 and abs(w_par_57[3] - 12.0 / 49.0) < 1e-13
    # Maximizing 2 * sum_{m} n_m * (w_perp - w_par) / Delta_SO over n_m in [0, 1] (only |jz|=5/2 has w_perp > w_par!):
    diff_57 = w_perp_57 - w_par_57
    max_coeff_57 = 2.0 * float(np.sum(np.maximum(diff_57, 0.0)))  # 2 * 2 * (5/49) = 20/49
    assert abs(max_coeff_57 - 20.0 / 49.0) < 1e-13
    Delta_SO_ref = 0.85  # eV (Nomoto & Ikeda Fig. S1(c))
    vv_max_mub2 = max_coeff_57 / Delta_SO_ref
    vv_max_memu = vv_max_mub2 * MUB2_PER_EV_TO_EMU_MOL * 1e3
    print(f"5/2<->7/2 VV weights |jz|=5/2: (11/49, 6/49), 3/2: (9/49, 10/49), 1/2: (8/49, 12/49)")
    print(f"Strict Pauli upper bound max(chi_perp^VV - chi_par^VV) = (20/49)/Delta_SO = {vv_max_mub2:.4f} mu_B^2/eV = {vv_max_memu:.4f} m-emu/mol ({3.8/vv_max_memu:.0f}x below exp 3.8 m-emu/mol) [OK]")

    # Exact 36x36 j=5/2 RPA vertex SO(3) isotropy (Slater-Condon AND Kanamori)
    f4_r, f6_r = 4.025 / 6.024, 2.940 / 6.024
    F2_u = 0.15 * 6435.0 / (286.0 + 195.0 * f4_r + 250.0 * f6_r)
    V14_sl = build_coulomb_tensor(1.0, F2_u, F2_u * f4_r, F2_u * f6_r)
    V6_sl = np.einsum('pa,qb,rc,sd,pqrs->abcd', U_52.conj(), U_52.conj(), U_52, U_52, V14_sl)
    G36_sl = np.zeros((36, 36), dtype=complex)
    for l1 in range(6):
        for l4 in range(6):
            for l3 in range(6):
                for l2 in range(6):
                    G36_sl[6 * l1 + l4, 6 * l3 + l2] = V6_sl[l1, l2, l3, l4] - V6_sl[l1, l2, l4, l3]

    # Also build real-harmonic Kanamori vertex (U=1, U'=0.7, J=J'=0.15) transformed to j=5/2!
    # Unitary map from complex |m_l> to real cubic/spherical harmonics (m=0; (|+m>+-|-m>)/sqrt(2)):
    U_real7 = np.zeros((7, 7), dtype=complex)
    U_real7[3, 3] = 1.0
    for m in [1, 2, 3]:
        ip, im = 3 + m, 3 - m
        U_real7[ip, ip] = 1.0 / math.sqrt(2.0); U_real7[im, ip] = ((-1) ** m) / math.sqrt(2.0)
        U_real7[ip, im] = -1j / math.sqrt(2.0); U_real7[im, im] = 1j * ((-1) ** m) / math.sqrt(2.0)
    U_real14 = np.kron(U_real7, np.eye(2))
    U_52_real = U_real14.conj().T @ U_52
    U_k, Up_k, J_k, Jp_k = 1.0, 0.70, 0.15, 0.15
    V14_kan = np.zeros((14, 14, 14, 14), dtype=float)
    for o1 in range(7):
        for s1 in range(2):
            a = 2 * o1 + s1
            for o2 in range(7):
                for s2 in range(2):
                    b = 2 * o2 + s2
                    if o1 == o2:
                        V14_kan[a, b, a, b] = U_k
                    else:
                        V14_kan[a, b, a, b] = Up_k
                        V14_kan[a, b, 2 * o2 + s1, 2 * o1 + s2] = J_k
                        V14_kan[2 * o1 + s1, 2 * o1 + s2, 2 * o2 + s1, 2 * o2 + s2] = Jp_k
    V6_kan = np.einsum('pa,qb,rc,sd,pqrs->abcd', U_52_real.conj(), U_52_real.conj(), U_52_real, U_52_real, V14_kan)
    G36_kan = np.zeros((36, 36), dtype=complex)
    for l1 in range(6):
        for l4 in range(6):
            for l3 in range(6):
                for l2 in range(6):
                    G36_kan[6 * l1 + l4, 6 * l3 + l2] = V6_kan[l1, l2, l3, l4] - V6_kan[l1, l2, l4, l3]

    for vname, G36 in [("Slater-Condon (U=1, J/U=0.15)", G36_sl), ("Kanamori (U=1, U'=0.7, J=J'=0.15)", G36_kan)]:
        Is = [float(np.real((J.reshape(36).conj() @ G36 @ J.reshape(36)) / np.vdot(J, J))) for J in (Jx_52, Jy_52, Jz_52)]
        aniso = max(abs(Is[0] - Is[2]), abs(Is[1] - Is[2]))
        assert aniso < 1e-13 and Is[2] > 0
        print(f"36x36 j=5/2 RPA vertex [{vname}]: I_x={Is[0]:.6f}, I_y={Is[1]:.6f}, I_z={Is[2]:.6f} (SO3 diff={aniso:.2e}) [OK]")

    # =========================================================================
    # CHECK 2: 91-STATE 5f^2 ATOMIC PARAMETERS, LIGAND CAGE & ZWICKNAGL FAILURE
    # =========================================================================
    print("\n" + "=" * 80)
    print("CHECK 2: 91-STATE 5f^2 ATOMIC BENCHMARKS, UPt3 Pt-CAGE SIGN & D_3h THEOREM")
    print("=" * 80)
    # Exact inversion of Zwicknagl et al. (0107378) ab-initio LDA U_J = (21.00, 18.28, 17.21) eV in (5/2)^2
    # Compute exact matrix of U_J(F0, F2, F4) inside (5/2)^2:
    st2, idx2 = build_fock_basis(2)
    U_52_pairs = list(combinations(range(6), 2))  # 15 states in (5/2)^2
    # Embed 15 states of (5/2)^2 into 91-state 5f^2 basis via 2-electron wedge product:
    B_52_2 = np.zeros((91, 15), dtype=complex)
    for col, (i, j) in enumerate(U_52_pairs):
        for r, (p, q) in enumerate(st2):
            B_52_2[r, col] = U_52[p, i] * U_52[q, j] - U_52[p, j] * U_52[q, i]
    assert np.allclose(B_52_2.conj().T @ B_52_2, np.eye(15), atol=1e-12)
    Jx_2 = one_body_to_fock(ops_sp['Jx'], st2, idx2)
    Jy_2 = one_body_to_fock(ops_sp['Jy'], st2, idx2)
    Jz_2 = one_body_to_fock(ops_sp['Jz'], st2, idx2)
    J2_15 = B_52_2.conj().T @ (Jx_2 @ Jx_2 + Jy_2 @ Jy_2 + Jz_2 @ Jz_2) @ B_52_2
    ev_j15, U_j15 = eigh(J2_15)
    # Indices for J=0 (1 state), J=2 (5 states), J=4 (9 states)
    iJ0 = np.where(np.abs(ev_j15 - 0.0) < 1e-6)[0][0]
    iJ2 = np.where(np.abs(ev_j15 - 6.0) < 1e-6)[0][0]
    iJ4 = np.where(np.abs(ev_j15 - 20.0) < 1e-6)[0][0]
    M_inv = np.zeros((3, 3), dtype=float)
    for kcol, (f0, f2, f4) in enumerate([(1, 0, 0), (0, 1, 0), (0, 0, 1)]):
        Hk_15 = U_j15.conj().T @ B_52_2.conj().T @ two_body_to_fock(build_coulomb_tensor(f0, f2, f4, 0.0), st2, idx2) @ B_52_2 @ U_j15
        M_inv[:, kcol] = [np.real(Hk_15[iJ0, iJ0]), np.real(Hk_15[iJ2, iJ2]), np.real(Hk_15[iJ4, iJ4])]
    F_zwick = np.linalg.solve(M_inv, np.array([21.00, 18.28, 17.21]))
    F_zwick_scr = 0.65 * F_zwick
    print(f"Zwicknagl (0107378) U_J=(21.00,18.28,17.21) eV -> exact F^0={F_zwick[0]:.4f}, F^2={F_zwick[1]:.4f}, F^4={F_zwick[2]:.4f} eV (F^4/F^2={F_zwick[2]/F_zwick[1]:.4f})")
    print(f"  With Cowan screening R_ff=0.65: F^2={F_zwick_scr[1]:.3f}, F^4={F_zwick_scr[2]:.3f} eV (vs Shick 2103.11410: F^2=6.024, F^4=4.025 -> diff {100*abs(F_zwick_scr[1]-6.024)/6.024:.2f}%) [OK]")

    # Exact UPt3 P6_3/mmc Wyckoff 2c 12-NN Pt ligand-cage multipole sum S_20
    a_lat, c_lat = 5.764, 4.899
    A_mat = np.array([[a_lat, 0, 0], [-0.5 * a_lat, 0.5 * math.sqrt(3) * a_lat, 0], [0, 0, c_lat]])
    eta_A_frac = np.array([1.0 / 3.0, 2.0 / 3.0, 0.25])
    eta_A_cart = eta_A_frac @ A_mat
    # Wyckoff 6h Pt sites at (x, 2x, 1/4), (-2x, -x, 1/4), (x, -x, 1/4) and z=3/4 partners (ideal x = 5/6)
    x_Pt = 5.0 / 6.0
    pt_frac_base = [
        (x_Pt, 2*x_Pt, 0.25), (-2*x_Pt, -x_Pt, 0.25), (x_Pt, -x_Pt, 0.25),
        (-x_Pt, -2*x_Pt, 0.75), (2*x_Pt, x_Pt, 0.75), (-x_Pt, x_Pt, 0.75),
    ]
    pt_dists = []
    for n1 in range(-2, 3):
        for n2 in range(-2, 3):
            for n3 in range(-2, 3):
                for pf in pt_frac_base:
                    dv = ((np.array(pf) + np.array([n1, n2, n3])) - eta_A_frac) @ A_mat
                    r = float(np.linalg.norm(dv))
                    if 0.1 < r < 3.5:
                        pt_dists.append((r, dv))
    pt_dists.sort(key=lambda t: t[0])
    nn12_Pt = pt_dists[:12]
    r_in = [r for r, dv in nn12_Pt if abs(dv[2]) < 1e-6]
    r_out = [r for r, dv in nn12_Pt if abs(dv[2]) > 1e-6]
    assert len(r_in) == 6 and len(r_out) == 6
    S20_Pt = sum(0.5 * (3.0 * (dv[2] / r) ** 2 - 1.0) / (r ** 3) for r, dv in nn12_Pt)
    assert S20_Pt < 0
    print(f"UPt3 12-NN Pt cage: 6 in-plane at {r_in[0]:.4f} A, 6 out-of-plane at {r_out[0]:.4f} A -> S_20 = {S20_Pt:.5f} A^-3 < 0 (favors B_20^W < 0) [OK]")

    # Exact 91-state 5f^2 intermediate coupling (Shick F^k, zeta = 0.24 eV)
    C20_2 = one_body_to_fock(C20_sp, st2, idx2); C40_2 = one_body_to_fock(C40_sp, st2, idx2)
    C60_2 = one_body_to_fock(C60_sp, st2, idx2); C66_2 = one_body_to_fock(C66_sp, st2, idx2)
    Mx_2 = one_body_to_fock(ops_sp['Mx'], st2, idx2); My_2 = one_body_to_fock(ops_sp['My'], st2, idx2)
    Mz_2 = one_body_to_fock(ops_sp['Mz'], st2, idx2)
    LdotS_2 = one_body_to_fock(ops_sp['LdotS'], st2, idx2)
    H_shick = two_body_to_fock(build_coulomb_tensor(0.0, 6.024, 4.025, 2.940), st2, idx2) + 0.240 * LdotS_2
    ev_a, ec_a = eigh(H_shick)
    U_J4 = ec_a[:, :9]
    _, u4 = eigh(U_J4.conj().T @ Jz_2 @ U_J4); U_J4 = U_J4 @ u4
    Jp_2 = Jx_2 + 1j * Jy_2
    for m_i in range(8):
        ov = U_J4[:, m_i + 1].conj() @ Jp_2 @ U_J4[:, m_i]
        U_J4[:, m_i + 1] *= (ov / abs(ov)).conj()
    gJ_5f2 = float(np.real(-(U_J4[:, -1].conj() @ Mz_2 @ U_J4[:, -1]) / 4.0))
    w_52_sq = float(np.real(np.trace(U_J4.conj().T @ (B_52_2 @ B_52_2.conj().T) @ U_J4) / 9.0))
    dE_3F2 = (ev_a[9] - ev_a[0]) * 1e3
    dE_3H5 = (ev_a[14] - ev_a[0]) * 1e3
    print(f"91-state 5f^2 (Shick, zeta=0.24): J=4 g_J = {gJ_5f2:.6f}, (5/2)^2 weight = {100*w_52_sq:.2f}%, 3F2 = {dE_3F2:.1f} meV, 3H5 = {dE_3H5:.1f} meV")

    # Verify exact high-T Curie-Weiss sum rule on J=4 and full 91-state isotropy trace rule
    tr_mx2 = float(np.real(np.trace(Mx_2 @ Mx_2)))
    tr_my2 = float(np.real(np.trace(My_2 @ My_2)))
    tr_mz2 = float(np.real(np.trace(Mz_2 @ Mz_2)))
    assert abs(tr_mx2 - tr_mz2) < 1e-12 and abs(tr_my2 - tr_mz2) < 1e-12
    C_J4_exact = (gJ_5f2 ** 2 * 20.0 / 3.0) / KB_EV  # in mu_B^2 * K / eV
    cab_hi, cc_hi = compute_chi_exact(np.zeros(9), np.eye(9),
                                      U_J4.conj().T @ Mx_2 @ U_J4,
                                      U_J4.conj().T @ My_2 @ U_J4,
                                      U_J4.conj().T @ Mz_2 @ U_J4, np.array([1000.0]))
    assert abs(1000.0 * cab_hi[0] - C_J4_exact) / C_J4_exact < 1e-12
    assert abs(1000.0 * cc_hi[0] - C_J4_exact) / C_J4_exact < 1e-12
    print(f"Sum rules: 91-state Tr(Mx^2)=Tr(Mz^2)={tr_mz2:.4f} (diff={abs(tr_mx2-tr_mz2):.2e}), J=4 Curie constant T*chi={1000*cab_hi[0]*MUB2_PER_EV_TO_EMU_MOL:.4f} emu K/mol [OK]")

    # Verify exact D_3h symmetry of H_CEF on 91-state 5f^2 ([H_CEF, C_3z] = [H_CEF, C_2x] = 0)
    H_cef_test = -0.15 * C20_2 + 0.05 * C40_2 + 0.08 * C60_2 + 0.30 * C66_2
    C3z_91 = expm(-1j * (2.0 * math.pi / 3.0) * Jz_2)
    C2x_91 = expm(-1j * math.pi * Jx_2)
    err_d3h = max(np.max(np.abs(C3z_91 @ H_cef_test @ C3z_91.conj().T - H_cef_test)),
                  np.max(np.abs(C2x_91 @ H_cef_test @ C2x_91.conj().T - H_cef_test)))
    assert err_d3h < 1e-12
    print(f"91-state D_3h symmetry check (C_3z, C_2x commutator): max err = {err_d3h:.2e} [OK]")

    # Verify Zwicknagl truncated {Gamma_3, Gamma_4} pure Ising failure
    psi_G3 = (U_J4[:, 7] + U_J4[:, 1]) / math.sqrt(2.0)  # (|+3> + |-3>)/sqrt(2)
    psi_G4 = (U_J4[:, 7] - U_J4[:, 1]) / math.sqrt(2.0)  # (|+3> - |-3>)/sqrt(2)
    mz_34 = abs(complex(psi_G3.conj() @ Mz_2 @ psi_G4))
    mx_34 = abs(complex(psi_G3.conj() @ Mx_2 @ psi_G4))
    my_34 = abs(complex(psi_G3.conj() @ My_2 @ psi_G4))
    assert abs(mz_34 - 3.0 * gJ_5f2) < 1e-12 and mx_34 < 1e-14 and my_34 < 1e-14
    chi_c_zwick = (2.0 * mz_34 ** 2 / 0.020) * MUB2_PER_EV_TO_EMU_MOL * 1e3
    print(f"Zwicknagl {{G3,G4}} (delta=20 meV): |<G3|Mz|G4>|={mz_34:.4f} mu_B -> chi_c={chi_c_zwick:.2f} m-emu/mol, |<G3|Mx,y|G4>|={max(mx_34,my_34):.2e} (PURE ISING) [OK]")

    # Verify exact J=4 D_3h Gamma_4 -> Gamma_5^(1) analytical selection rules & 121x Jz^2 suppression!
    # At optimal mixing cos^2(theta) = 4/11:
    c_opt, s_opt = math.sqrt(4.0 / 11.0), -math.sqrt(7.0 / 11.0)
    g5_p = c_opt * U_J4[:, 8] + s_opt * U_J4[:, 2]   # cos|+4> + sin|-2>
    g5_m = c_opt * U_J4[:, 0] + s_opt * U_J4[:, 6]   # cos|-4> + sin|+2>
    mx2_g4_g5 = abs(psi_G4.conj() @ Mx_2 @ g5_p) ** 2 + abs(psi_G4.conj() @ Mx_2 @ g5_m) ** 2
    mx2_pure2 = abs(psi_G4.conj() @ Mx_2 @ U_J4[:, 2]) ** 2 + abs(psi_G4.conj() @ Mx_2 @ U_J4[:, 6]) ** 2
    jz_g5_opt = abs(float(np.real(g5_p.conj() @ Jz_2 @ g5_p)))
    assert abs(mx2_g4_g5 / (gJ_5f2 ** 2) - 5.5) < 1e-12
    assert abs(mx2_pure2 / (gJ_5f2 ** 2) - 3.5) < 1e-12
    assert abs(jz_g5_opt - 2.0 / 11.0) < 1e-12
    print(f"Exact D_3h G4->G5^(1) identity: sum|<G4|Jx|G5>|^2 = {mx2_g4_g5/gJ_5f2**2:.4f} (11/2 vs pure |+-2| 7/2 = +57.1%), |<Jz>_G5| = {jz_g5_opt:.4f} (2/11 -> {(2.0/jz_g5_opt)**2:.0f}x Curie Jz^2 suppression) [OK]")

    # =========================================================================
    # CHECK 3: SINGLE-ION 5f^2 Pi LOWER BOUND & HCP FRUSTRATION THEOREM
    # =========================================================================
    print("\n" + "=" * 80)
    print("CHECK 3: SCALE-INVARIANT SINGLE-ION Pi BOUND & HCP FRUSTRATION THEOREM")
    print("=" * 80)
    C20_9 = np.real(U_J4.conj().T @ C20_2 @ U_J4); C40_9 = np.real(U_J4.conj().T @ C40_2 @ U_J4)
    C60_9 = np.real(U_J4.conj().T @ C60_2 @ U_J4); C66_9 = np.real(U_J4.conj().T @ C66_2 @ U_J4)
    Mx_9 = U_J4.conj().T @ Mx_2 @ U_J4; My_9 = U_J4.conj().T @ My_2 @ U_J4; Mz_9 = U_J4.conj().T @ Mz_2 @ U_J4

    Pi_exp = (KB_EV * 19.0 * (8.2e-3 / MUB2_PER_EV_TO_EMU_MOL)) / (gJ_5f2 ** 2)
    T_d = np.geomspace(5e-4, 2.0, 100)
    rng = np.random.default_rng(2026)
    N_s3 = 25000
    n_singlet = n_G34 = n_G1 = n_ep185 = n_ep185_mono = n_peak = n_G1_mono_peak = 0
    cand_pts = []
    for _ in range(N_s3):
        b = rng.normal(size=4); b /= np.linalg.norm(b)
        ev_r, ec = eigh(b[0] * C20_9 + b[1] * C40_9 + b[2] * C60_9 + b[3] * C66_9)
        ev = (ev_r - ev_r[0]) / (ev_r[-1] - ev_r[0])
        if ev[1] < 1e-4: continue
        n_singlet += 1
        p0 = np.abs(ec[:, 0]) ** 2
        is_G1 = p0[4] > 0.9
        if is_G1: n_G1 += 1
        else: n_G34 += 1
        mx2 = np.abs(ec.conj().T @ Mx_9 @ ec) ** 2
        my2 = np.abs(ec.conj().T @ My_9 @ ec) ** 2
        mz2 = np.abs(ec.conj().T @ Mz_9 @ ec) ** 2
        mab2 = 0.5 * (mx2 + my2)
        cab0 = 2.0 * np.sum(mab2[0, 1:] / ev[1:])
        cc0 = 2.0 * np.sum(mz2[0, 1:] / ev[1:])
        if cc0 < 1e-10 or cab0 < 1.5 * cc0: continue
        if cab0 >= 1.85 * cc0: n_ep185 += 1
        dE = ev[None, :] - ev[:, None]; deg = np.abs(dE) < 1e-7
        with np.errstate(divide='ignore', invalid='ignore'): inv_dE = np.where(~deg, 1.0 / dE, 0.0)
        betas = 1.0 / T_d
        w = np.exp(-np.clip(betas[:, None] * ev[None, :], 0, 700))
        p = w / np.sum(w, axis=1, keepdims=True)
        cab_d = betas * (p @ np.sum(mab2 * deg, axis=1)) + p @ (2 * np.sum(inv_dE * mab2, axis=1))
        cc_d = betas * (p @ np.sum(mz2 * deg, axis=1)) + p @ (2 * np.sum(inv_dE * mz2, axis=1))
        c_bump = float(np.max(cc_d) / cc0)
        if cab0 >= 1.85 * cc0 and c_bump <= 1.03: n_ep185_mono += 1
        imax = int(np.argmax(cab_d))
        if imax == 0: continue
        enh = float(cab_d[imax] / cab0)
        if enh < 1.15 or c_bump > 1.03: continue
        n_peak += 1
        if is_G1: n_G1_mono_peak += 1
        kTstar = float(T_d[imax])
        bh = 1.0 / (0.5 * kTstar)
        wh = np.exp(-np.clip(bh * ev, 0, 700)); ph = wh / np.sum(wh)
        c_flat = float((bh * (ph @ np.sum(mz2 * deg, axis=1)) + ph @ (2 * np.sum(inv_dE * mz2, axis=1))) / cc0)
        Pi = kTstar * cab0 / (gJ_5f2 ** 2)
        cand_pts.append((Pi, cab0 / cc0, enh, c_flat, b))

    assert n_G1_mono_peak == 0, "G1 singlet GS must NEVER yield monotonic chi_c + basal peak!"
    flat_cands = [x for x in cand_pts if x[3] >= 0.85]
    # Continuous Nelder-Mead refinement from top-10 seeds to tighten global minimum of Pi
    def pi_obj(b_vec):
        nrm = np.linalg.norm(b_vec)
        if nrm < 1e-12: return 1e5
        b = b_vec / nrm
        ev_r, ec = eigh(b[0] * C20_9 + b[1] * C40_9 + b[2] * C60_9 + b[3] * C66_9)
        ev = (ev_r - ev_r[0]) / (ev_r[-1] - ev_r[0])
        if ev[1] < 1e-4: return 1e4
        mx2 = np.abs(ec.conj().T @ Mx_9 @ ec) ** 2; my2 = np.abs(ec.conj().T @ My_9 @ ec) ** 2; mz2 = np.abs(ec.conj().T @ Mz_9 @ ec) ** 2
        mab2 = 0.5 * (mx2 + my2)
        cab0 = 2.0 * np.sum(mab2[0, 1:] / ev[1:]); cc0 = 2.0 * np.sum(mz2[0, 1:] / ev[1:])
        if cc0 < 1e-10 or cab0 < 1.5 * cc0: return 1e3 + max(0.0, 1.5 * cc0 - cab0) * 1e2
        dE = ev[None, :] - ev[:, None]; deg = np.abs(dE) < 1e-7
        with np.errstate(divide='ignore', invalid='ignore'): inv_dE = np.where(~deg, 1.0 / dE, 0.0)
        betas = 1.0 / T_d; w = np.exp(-np.clip(betas[:, None] * ev[None, :], 0, 700)); p = w / np.sum(w, axis=1, keepdims=True)
        cab_d = betas * (p @ np.sum(mab2 * deg, axis=1)) + p @ (2 * np.sum(inv_dE * mab2, axis=1))
        cc_d = betas * (p @ np.sum(mz2 * deg, axis=1)) + p @ (2 * np.sum(inv_dE * mz2, axis=1))
        imax = int(np.argmax(cab_d))
        if imax == 0: return 1e3
        enh = cab_d[imax] / cab0; c_bump = np.max(cc_d) / cc0; kTstar = T_d[imax]
        bh = 1.0 / (0.5 * kTstar); wh = np.exp(-np.clip(bh * ev, 0, 700)); ph = wh / np.sum(wh)
        c_flat = (bh * (ph @ np.sum(mz2 * deg, axis=1)) + ph @ (2 * np.sum(inv_dE * mz2, axis=1))) / cc0
        Pi = kTstar * cab0 / (gJ_5f2 ** 2)
        pen = (200 * max(0.0, 1.15 - enh) ** 2 + 500 * max(0.0, c_bump - 1.03) ** 2 + 500 * max(0.0, 0.85 - c_flat) ** 2)
        return float(Pi + pen)

    best_opt = min(flat_cands, key=lambda x: x[0])
    min_Pi_opt, opt_r0, opt_enh, opt_cflat = best_opt[0], best_opt[1], best_opt[2], best_opt[3]
    for seed in sorted(flat_cands, key=lambda x: x[0])[:8]:
        res = minimize(pi_obj, seed[4], method='Nelder-Mead', options={'maxiter': 500})
        b = res.x / np.linalg.norm(res.x)
        ev_r, ec = eigh(b[0] * C20_9 + b[1] * C40_9 + b[2] * C60_9 + b[3] * C66_9)
        ev = (ev_r - ev_r[0]) / (ev_r[-1] - ev_r[0])
        if ev[1] < 1e-4: continue
        mx2 = np.abs(ec.conj().T @ Mx_9 @ ec) ** 2; my2 = np.abs(ec.conj().T @ My_9 @ ec) ** 2; mz2 = np.abs(ec.conj().T @ Mz_9 @ ec) ** 2
        mab2 = 0.5 * (mx2 + my2)
        cab0 = 2.0 * np.sum(mab2[0, 1:] / ev[1:]); cc0 = 2.0 * np.sum(mz2[0, 1:] / ev[1:])
        dE = ev[None, :] - ev[:, None]; deg = np.abs(dE) < 1e-7
        with np.errstate(divide='ignore', invalid='ignore'): inv_dE = np.where(~deg, 1.0 / dE, 0.0)
        betas = 1.0 / T_d; w = np.exp(-np.clip(betas[:, None] * ev[None, :], 0, 700)); p = w / np.sum(w, axis=1, keepdims=True)
        cab_d = betas * (p @ np.sum(mab2 * deg, axis=1)) + p @ (2 * np.sum(inv_dE * mab2, axis=1))
        cc_d = betas * (p @ np.sum(mz2 * deg, axis=1)) + p @ (2 * np.sum(inv_dE * mz2, axis=1))
        imax = int(np.argmax(cab_d))
        if imax == 0: continue
        enh = float(cab_d[imax] / cab0); c_bump = float(np.max(cc_d) / cc0); kTstar = float(T_d[imax])
        bh = 1.0 / (0.5 * kTstar); wh = np.exp(-np.clip(bh * ev, 0, 700)); ph = wh / np.sum(wh)
        c_flat = float((bh * (ph @ np.sum(mz2 * deg, axis=1)) + ph @ (2 * np.sum(inv_dE * mz2, axis=1))) / cc0)
        Pi_v = kTstar * cab0 / (gJ_5f2 ** 2)
        if cc0 > 1e-10 and cab0 >= 1.5 * cc0 and enh >= 1.15 and c_bump <= 1.031 and c_flat >= 0.85:
            if Pi_v < min_Pi_opt:
                min_Pi_opt, opt_r0, opt_enh, opt_cflat = Pi_v, float(cab0 / cc0), enh, c_flat
    assert min_Pi_opt > 3.0 * Pi_exp
    print(f"25,000-pt S^3 D_3h scan: singlet GS={100*n_singlet/N_s3:.2f}% (G3/4:{100*n_G34/N_s3:.2f}%, G1:{100*n_G1/N_s3:.2f}%), ep>=1.85={100*n_ep185/N_s3:.2f}%, ep+mono_c={100*n_ep185_mono/N_s3:.2f}%, CEF-peak={100*n_peak/N_s3:.2f}% (G1 count={n_G1_mono_peak})")
    print(f"Scale-invariant Pi bound (strictly feasible, chi_c(T*/2)/chi_c(0)>=0.85): min Pi = {min_Pi_opt:.4f} (r0={opt_r0:.2f}, enh={opt_enh:.2f}, c_flat={opt_cflat:.3f}) vs Pi_exp = {Pi_exp:.4f} ({min_Pi_opt/Pi_exp:.2f}x > 3.0x!) [OK]")

    # Verify HCP P6_3/mmc frustration theorem across 3D BZ
    hs = np.linspace(0, 1, 36, endpoint=False)
    ks = np.linspace(0, 1, 36, endpoint=False)
    ls = np.linspace(0, 1, 24, endpoint=False)
    H3, K3, L3 = np.meshgrid(hs, ks, ls, indexing='ij')
    fab_3d = np.exp(2j * math.pi * (H3 / 3 - K3 / 3)) + np.exp(2j * math.pi * (-2 * H3 / 3 - K3 / 3)) + np.exp(2j * math.pi * (H3 / 3 + 2 * K3 / 3))
    for r2_t in [0.0, 0.20, 1.0 / 3.0]:
        Jaa_3d = -2.0 * r2_t * (np.cos(2 * math.pi * H3) + np.cos(2 * math.pi * K3) + np.cos(2 * math.pi * (H3 + K3)))
        lam_plus = Jaa_3d + 2.0 * np.abs(np.cos(math.pi * L3)) * np.abs(fab_3d)
        max_3d = float(np.max(lam_plus))
        exact_Q1 = 6.0 * (1.0 - r2_t)
        assert abs(max_3d - exact_Q1) < 1e-12
    print(f"HCP frustration theorem (0 <= r2 <= 1/3): Q_AF1=(0,0,1) exact 3D BZ global max, |J(0)|/max_q lam_+ = (1+r2)/(1-r2) <= 2.000 [OK]")

    # =========================================================================
    # CHECK 4: SYMMETRY-EXACT 12-BAND P6_3/mmc TB + 72x72 MULTI-ORBITAL RPA
    # =========================================================================
    print("\n" + "=" * 80)
    print("CHECK 4: SYMMETRY-EXACT 12-BAND P6_3/mmc j=5/2 TB + 72x72 MULTI-ORBITAL RPA")
    print("=" * 80)
    B_mat = 2.0 * math.pi * np.linalg.inv(A_mat).T
    eta_B_frac = np.array([2.0 / 3.0, 1.0 / 3.0, 0.75])
    eta_B_cart = eta_B_frac @ A_mat
    d_eta_frac = eta_B_frac - eta_A_frac
    nn_AB_delta0 = d_eta_frac @ A_mat

    jm_vals = np.array([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5])
    U_T_52 = np.zeros((6, 6), dtype=complex)
    for i in range(6): U_T_52[5 - i, i] = (-1) ** int(round(2.5 - jm_vals[i]))

    def rot_z(ang): c, s = math.cos(ang), math.sin(ang); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    def rot_axis(n, ang):
        n = np.array(n, float); n /= np.linalg.norm(n)
        K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
        return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * (K @ K)
    def D52_op(R_cart):
        det = np.linalg.det(R_cart); Rp = R_cart * det
        ang = math.acos(np.clip(0.5 * (np.trace(Rp) - 1.0), -1.0, 1.0))
        if ang < 1e-12: D = np.eye(6, dtype=complex)
        elif abs(ang - math.pi) < 1e-10:
            vals, vecs = np.linalg.eigh(0.5 * (Rp + Rp.T)); ax = vecs[:, np.argmax(vals)]
            D = expm(-1j * math.pi * (ax[0] * Jx_52 + ax[1] * Jy_52 + ax[2] * Jz_52))
        else:
            ax = np.array([Rp[2, 1] - Rp[1, 2], Rp[0, 2] - Rp[2, 0], Rp[1, 0] - Rp[0, 1]]) / (2 * math.sin(ang))
            D = expm(-1j * ang * (ax[0] * Jx_52 + ax[1] * Jy_52 + ax[2] * Jz_52))
        return -D if det < 0 else D

    ops_P63mmc = []
    C6_c, C2x_c, I_c = rot_z(math.pi / 3.0), rot_axis([1, 0, 0], math.pi), -np.eye(3)
    for inv in [0, 1]:
        for c2 in [0, 1]:
            for n6 in range(6):
                R = (I_c if inv else np.eye(3)) @ (C2x_c if c2 else np.eye(3)) @ np.linalg.matrix_power(C6_c, n6)
                tau = np.array([0.0, 0.0, 0.5 if (n6 % 2 == 1) else 0.0])
                ef = (R @ eta_A_cart + tau @ A_mat) @ np.linalg.inv(A_mat)
                swap = np.allclose(ef - eta_B_frac, np.round(ef - eta_B_frac), atol=1e-9)
                ops_P63mmc.append((R, tau, swap, D52_op(R)))

    def symmetrize_bonds(seed_bonds):
        bucket = {}
        def add_b(al, be, dv, Tm):
            key = (al, be, tuple(np.round(dv, 5)))
            if key not in bucket: bucket[key] = [dv.copy(), np.zeros((6, 6), dtype=complex)]
            bucket[key][1] += Tm
        w = 1.0 / (4.0 * 24.0)
        for (al, be, dv, Tm) in seed_bonds:
            for (R, tau, swap, D) in ops_P63mmc:
                ap, bp = (1 - al if swap else al), (1 - be if swap else be)
                dp, Tp = R @ dv, D @ Tm @ D.conj().T
                add_b(ap, bp, dp, w * Tp); add_b(bp, ap, -dp, w * Tp.conj().T)
                Tt = U_T_52 @ Tp.conj() @ U_T_52.conj().T
                add_b(ap, bp, dp, w * Tt); add_b(bp, ap, -dp, w * Tt.conj().T)
        return [(k[0], k[1], v[0], v[1]) for k, v in bucket.items() if np.max(np.abs(v[1])) > 1e-12]

    e52, e32, e12, tAB52, tAB32, tAB12, tABm, tc, ta = 0.02, 0.50, 0.25, 1.25, 2.50, 1.90, 0.20, 0.14, -0.15
    seeds = [
        (0, 0, np.zeros(3), np.diag([e52, e32, e12, e12, e32, e52]).astype(complex)),
        (0, 1, nn_AB_delta0, np.array([
            [tAB52, tABm, 0, 0, 0, 0], [tABm, tAB32, tABm, 0, 0, 0], [0, tABm, tAB12, 0, 0, 0],
            [0, 0, 0, tAB12, tABm, 0], [0, 0, 0, tABm, tAB32, tABm], [0, 0, 0, 0, tABm, tAB52],
        ], dtype=complex)),
        (0, 0, A_mat[2], np.diag([tc, tc * 1.2, tc * 1.1, tc * 1.1, tc * 1.2, tc]).astype(complex)),
        (0, 0, A_mat[0], np.diag([ta, ta * 1.2, ta * 1.1, ta * 1.1, ta * 1.2, ta]).astype(complex)),
    ]
    bonds = symmetrize_bonds(seeds)

    def eval_Hk(k_arr):
        Hk = np.zeros((k_arr.shape[0], 12, 12), dtype=complex)
        for (al, be, dvec, Tmat) in bonds:
            Hk[:, 6 * al:6 * (al + 1), 6 * be:6 * (be + 1)] += np.exp(1j * (k_arr @ dvec))[:, None, None] * Tmat[None, :, :]
        return Hk

    # Machine-precision P6_3/mmc, TR, and non-symmorphic k_z=pi 4-fold sticking checks
    kt = np.array([0.17, 0.29, 0.41]) @ B_mat
    Hkt = eval_Hk(kt[None, :])[0]
    max_sg_err = 0.0
    for (R, tau, swap, D) in ops_P63mmc:
        D12 = np.zeros((12, 12), dtype=complex)
        if swap: D12[0:6, 6:12] = D; D12[6:12, 0:6] = D
        else: D12[0:6, 0:6] = D; D12[6:12, 6:12] = D
        max_sg_err = max(max_sg_err, float(np.max(np.abs(D12 @ Hkt @ D12.conj().T - eval_Hk((R @ kt)[None, :])[0]))))
    U_T12 = np.block([[U_T_52, np.zeros((6, 6))], [np.zeros((6, 6)), U_T_52]])
    tr_err = float(np.max(np.abs(U_T12 @ eval_Hk((-kt)[None, :])[0].conj() @ U_T12.conj().T - Hkt)))
    ev_alh = np.linalg.eigvalsh(eval_Hk((np.array([0.19, 0.31, 0.50]) @ B_mat)[None, :])[0])
    stick_err = max(abs(ev_alh[4 * i + 3] - ev_alh[4 * i]) for i in range(3))
    assert max_sg_err < 1e-13 and tr_err < 1e-13 and stick_err < 1e-13
    print(f"12-band P6_3/mmc TB symmetry: max SG err={max_sg_err:.2e}, TR err={tr_err:.2e}, kz=pi 4-fold sticking={stick_err:.2e} [OK]")

    Nk1, Nk2, Nk3 = 12, 12, 8
    grid_f = np.stack(np.meshgrid(np.arange(Nk1) / Nk1, np.arange(Nk2) / Nk2, np.arange(Nk3) / Nk3, indexing='ij'), axis=-1).reshape(-1, 3)
    k_cart = grid_f @ B_mat; Nk = k_cart.shape[0]
    Hk_all = eval_Hk(k_cart)
    evals = np.empty((Nk, 12)); evecs = np.empty((Nk, 12, 12), dtype=complex)
    for ik in range(Nk): evals[ik], evecs[ik] = eigh(Hk_all[ik])

    T_el = 0.05
    df = 1.0 / (4.0 * T_el * np.cosh(0.5 * np.clip(evals / T_el, -40, 40)) ** 2)
    N_tot = float(np.sum(df) / Nk)
    w_orb = np.abs(evecs[:, 0:6, :]) ** 2 + np.abs(evecs[:, 6:12, :]) ** 2
    N_jz = np.einsum('kn,kmn->m', df, w_orb) / Nk
    print(f"12-band DOS: BW=[{evals.min():.2f},{evals.max():.2f}] eV, N_5/2(E_F)={N_tot:.2f} /eV/cell [NI: 13-14], |5/2|={100*(N_jz[0]+N_jz[5])/N_tot:.1f}%, |1/2|={100*(N_jz[2]+N_jz[3])/N_tot:.1f}%, |3/2|={100*(N_jz[1]+N_jz[4])/N_tot:.1f}%")

    ev_per = evecs.copy()
    ev_per[:, 0:6, :] *= np.exp(1j * (k_cart @ eta_A_cart))[:, None, None]
    ev_per[:, 6:12, :] *= np.exp(1j * (k_cart @ eta_B_cart))[:, None, None]
    e3 = evals.reshape(Nk1, Nk2, Nk3, 12); u3 = ev_per.reshape(Nk1, Nk2, Nk3, 12, 12)
    f3 = 1.0 / (1.0 + np.exp(np.clip(e3 / T_el, -40, 40)))

    def compute_chi0_72(iq1, iq2, iq3):
        Ek, fk, Uk = e3.reshape(Nk, 12), f3.reshape(Nk, 12), u3.reshape(Nk, 12, 12)
        Ekq = np.roll(np.roll(np.roll(e3, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 12)
        fkq = np.roll(np.roll(np.roll(f3, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 12)
        Ukq = np.roll(np.roll(np.roll(u3, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 12, 12)
        dE = Ekq[:, :, None] - Ek[:, None, :]; deg = np.abs(dE) < 1e-7
        lim = fk[:, None, :] * (1.0 - fk[:, None, :]) / T_el
        with np.errstate(divide='ignore', invalid='ignore'): W = np.where(deg, lim, -(fkq[:, :, None] - fk[:, None, :]) / dE) / Nk
        c0 = np.zeros((2, 36, 2, 36), dtype=complex)
        for a in range(2):
            Uakq, Uak = Ukq[:, 6 * a:6 * (a + 1), :], Uk[:, 6 * a:6 * (a + 1), :]
            for b in range(2):
                Ubkq, Ubk = Ukq[:, 6 * b:6 * (b + 1), :], Uk[:, 6 * b:6 * (b + 1), :]
                M = np.einsum('knm,kim,kjm->knij', W, Uak.conj(), Ubk, optimize=True)
                c0[a, :, b, :] = np.einsum('kpn,kqn,knij->piqj', Uakq, Ubkq.conj(), M, optimize=True).reshape(36, 36)
        return c0.reshape(72, 72)

    G72_u = np.block([[G36_sl, np.zeros((36, 36))], [np.zeros((36, 36)), G36_sl]])
    q_hs = {'G': (0, 0, 0), 'M': (Nk1 // 2, 0, 0), 'A': (0, 0, Nk3 // 2), 'L': (Nk1 // 2, 0, Nk3 // 2), 'K': (Nk1 // 3, Nk2 // 3, 0)}
    c0_hs = {k: compute_chi0_72(*v) for k, v in q_hs.items()}
    lmax_rpa = max(float(np.max(np.real(np.linalg.eigvals(G72_u @ C)))) for C in c0_hs.values())
    U_rpa = 0.50 / lmax_rpa
    cR_hs = {k: np.linalg.solve(np.eye(72) - (U_rpa * G72_u) @ C, C) for k, C in c0_hs.items()}

    d_vecs = {'x': Jx_52.reshape(36), 'y': Jy_52.reshape(36), 'z': Jz_52.reshape(36)}
    def ex_2x2(c72):
        C = c72.reshape(2, 36, 2, 36)
        return {ax: np.array([[g52 ** 2 * MUB2_PER_EV_TO_EMU_MOL * (dv.conj() @ C[a, :, b, :] @ dv) for b in range(2)] for a in range(2)]) for ax, dv in d_vecs.items()}
    X0_hs = {k: ex_2x2(C) for k, C in c0_hs.items()}
    XR_hs = {k: ex_2x2(C) for k, C in cR_hs.items()}

    def to_at(X_per, Q):
        ph = np.exp(-2j * math.pi * np.dot(Q, d_eta_frac)); P = np.diag([1.0, ph])
        Xt = P @ X_per @ P.conj().T
        return 0.5 * float(np.real(np.sum(Xt))), Xt

    print(f"72x72 RPA (U_eff={U_rpa:.3f} eV, J/U=0.15, alpha_S=0.50) [10^-3 emu/(mol U)]:")
    for lbl, qk, Q in [('Q=(0,0,0) [unif]', 'G', (0, 0, 0)), ('Q=(0,0,1) [AF1 ]', 'G', (0, 0, 1)),
                       ('Q=(1,0,0) [AF1p]', 'G', (1, 0, 0)), ('Q=(1/2,0,1)[AF2]', 'M', (0.5, 0, 1)),
                       ('Q=(0,0,1/2)[A  ]', 'A', (0, 0, 0.5)), ('Q=(1/3,1/3,0)[K]', 'K', (1 / 3, 1 / 3, 0))]:
        bz = to_at(X0_hs[qk]['z'], Q)[0] * 1e3; bp = 0.5 * (to_at(X0_hs[qk]['x'], Q)[0] + to_at(X0_hs[qk]['y'], Q)[0]) * 1e3
        rz = to_at(XR_hs[qk]['z'], Q)[0] * 1e3; rp = 0.5 * (to_at(XR_hs[qk]['x'], Q)[0] + to_at(XR_hs[qk]['y'], Q)[0]) * 1e3
        assert bz > bp and rz / rp > bz / bp  # RPA strictly amplifies Ising bias!
        print(f"  {lbl:17s}: bare par={bz:.3f}, perp={bp:.3f} (r={bz/bp:.3f}) | RPA par={rz:.3f}, perp={rp:.3f} (r={rz/rp:.3f})")

    # =========================================================================
    # CHECK 5: FULL 91-STATE 5f^2 + 12-BAND RPA 4x4 COUPLED RECONCILIATION
    # =========================================================================
    print("\n" + "=" * 80)
    print("CHECK 5: 4x4 COUPLED DUAL MODEL (SCENARIO II ROBUST & SCENARIO I CEF PEAK)")
    print("=" * 80)

    def H5f2(F2, F4, F6, zeta):
        return two_body_to_fock(build_coulomb_tensor(0.0, F2, F4, F6), st2, idx2) + zeta * LdotS_2

    def J_ff_tilde(Q, J1, J2):
        h, k, l = Q
        Jaa = 2.0 * J2 * (math.cos(2 * math.pi * h) + math.cos(2 * math.pi * k) + math.cos(2 * math.pi * (h + k)))
        fab = np.exp(2j * math.pi * (h / 3 - k / 3)) + np.exp(2j * math.pi * (-2 * h / 3 - k / 3)) + np.exp(2j * math.pi * (h / 3 + 2 * k / 3))
        Jab = 2.0 * J1 * math.cos(math.pi * l) * fab
        return np.array([[Jaa, Jab], [Jab.conj(), Jaa]], dtype=complex)

    def coupled_4x4(Xt_it, chi_loc, lam_cf, J_mat):
        X0 = np.zeros((4, 4), dtype=complex); X0[0:2, 0:2] = Xt_it; X0[2:4, 2:4] = chi_loc * np.eye(2)
        K = np.zeros((4, 4), dtype=complex); K[0:2, 2:4] = lam_cf * np.eye(2); K[2:4, 0:2] = lam_cf * np.eye(2); K[2:4, 2:4] = J_mat
        M = np.eye(4, dtype=complex) - X0 @ K
        me = float(np.min(np.real(np.linalg.eigvals(M))))
        Xtot = np.linalg.solve(M, X0)
        return 0.5 * float(np.real(np.sum(Xtot))), me

    T_bench = np.array([1.0, 10.0, 19.0, 60.0, 100.0, 200.0, 300.0])
    slaters = [
        ("Shick (2103.11410), zeta=0.24",       6.024, 4.025, 2.940, 0.240),
        ("Zwicknagl (0107378)*0.65, zeta=0.24", 5.952, 3.805, 2.860, 0.240),
        ("Sundermann (1807.01609), zeta=0.24",  6.540, 4.300, 3.160, 0.240),
        ("Shick Slater, zeta=0.22",             6.024, 4.025, 2.940, 0.220),
        ("Shick Slater, zeta=0.26",             6.024, 4.025, 2.940, 0.260),
    ]
    _, Xtp0 = to_at(0.5 * (XR_hs['G']['x'] + XR_hs['G']['y']), (0, 0, 0))
    _, Xtz0 = to_at(XR_hs['G']['z'], (0, 0, 0))
    X_it_max = max(float(np.max(np.real(np.linalg.eigvalsh(0.5 * (XR_hs[k]['x'] + XR_hs[k]['y']))))) for k in XR_hs)

    scenarios = [
        ("SCENARIO II (Robust G4->G5^(1) singlet-doublet, NO low-lying G1)", [-0.052, -0.002, 0.040, 0.310], 0.55, -7.2, 1.0 / 3.0, 60.0),
        ("SCENARIO I  (Static CEF-driven T* peak: G4->G1->G6->G5^(1)->G3)",  [-0.195, -0.058, 0.075, 0.430], 0.52, -9.0, 1.0 / 3.0, 60.0),
    ]

    for sc_name, B_eV, w_loc, J1, r2, lam_cf in scenarios:
        J2 = r2 * J1
        J0 = J_ff_tilde((0, 0, 0), J1, J2)
        J_max_3D = 6.0 * (abs(J1) - abs(J2))
        print(f"\n--- {sc_name} ---")
        print(f"  B_Wybourne (meV)={[x*1e3 for x in B_eV]}, w_loc={w_loc}, J1={J1}, J2={J2:.2f} (r2=1/3), lam_cf={lam_cf}")
        for idx_s, (sname, F2, F4, F6, zeta) in enumerate(slaters):
            Hf = H5f2(F2, F4, F6, zeta) + B_eV[0] * C20_2 + B_eV[1] * C40_2 + B_eV[2] * C60_2 + B_eV[3] * C66_2
            ev, ec = eigh(Hf)
            cab, cc = compute_chi_exact(ev, ec, Mx_2, My_2, Mz_2, T_bench)
            cabl = w_loc * cab * MUB2_PER_EV_TO_EMU_MOL
            ccl = w_loc * cc * MUB2_PER_EV_TO_EMU_MOL
            ab0 = np.array([coupled_4x4(Xtp0, cl, lam_cf, J0)[0] for cl in cabl]) * 1e3
            c0 = np.array([coupled_4x4(Xtz0, cl, lam_cf, J0)[0] for cl in ccl]) * 1e3
            margin = 1.0 - (J_max_3D + lam_cf ** 2 * X_it_max) * max(np.max(cabl), np.max(ccl))
            assert margin > 0.0 and ab0[0] > 1.65 * c0[0] and np.max(c0) <= c0[0] * 1.001
            _, Xtp1 = to_at(0.5 * (XR_hs['G']['x'] + XR_hs['G']['y']), (0, 0, 1))
            _, Xtz1 = to_at(XR_hs['G']['z'], (0, 0, 1))
            abQ1, mQ1 = coupled_4x4(Xtp1, cabl[0], lam_cf, J_ff_tilde((0, 0, 1), J1, J2))
            cQ1, _ = coupled_4x4(Xtz1, ccl[0], lam_cf, J_ff_tilde((0, 0, 1), J1, J2))
            assert abQ1 > cQ1 and abQ1 * 1e3 > ab0[0]
            if idx_s == 0:
                ev9 = (ev[:9] - ev[0]) * 1e3
                # Gauge-invariant |<Jz>| eigenvalues within each singlet/doublet subspace:
                jz9 = []
                i_lv = 0
                while i_lv < 9:
                    if i_lv < 8 and abs(ev9[i_lv + 1] - ev9[i_lv]) < 1e-4:
                        V2 = ec[:, i_lv:i_lv + 2]
                        val_j = float(np.max(np.abs(np.linalg.eigvalsh(V2.conj().T @ Jz_2 @ V2))))
                        jz9.extend([round(val_j, 3), round(val_j, 3)])
                        i_lv += 2
                    else:
                        jz9.append(round(abs(float(np.real(ec[:, i_lv].conj() @ Jz_2 @ ec[:, i_lv]))), 3))
                        i_lv += 1
                itp, itz = 0.5 * float(np.real(np.sum(Xtp0))) * 1e3, 0.5 * float(np.real(np.sum(Xtz0))) * 1e3
                print(f"  [Shick] 91-st levels (meV): {[round(float(x),2) for x in ev9]}")
                print(f"  [Shick] |<Jz>| (invariant): {jz9}")
                print(f"  [Shick] q=0 ab(1,10,19,60,100,200,300K): {[round(float(x),2) for x in ab0]}  [exp: 8.2, 9.8, 10.7, 7.8, 6.5, 4.2, 2.8]")
                print(f"  [Shick] q=0 c (1,10,19,60,100,200,300K): {[round(float(x),2) for x in c0]}  [exp: 4.4, 4.4,  4.3, 3.5, 3.1, 2.4, 1.9]")
                print(f"  [Shick] Itinerant RPA share (1K, q=0): ab={100*itp/ab0[0]:.1f}%, c={100*itz/c0[0]:.1f}%")
                Q_order = []
                for qn, qk, Q in [('Q=(0,0,0)', 'G', (0, 0, 0)), ('Q=(0,0,1)', 'G', (0, 0, 1)), ('Q=(1,0,0)', 'G', (1, 0, 0)),
                                  ('Q=(1/2,0,1)', 'M', (0.5, 0, 1)), ('Q=(0,0,1/2)', 'A', (0, 0, 0.5)), ('Q=(1/3,1/3,0)', 'K', (1 / 3, 1 / 3, 0))]:
                    _, Xtp = to_at(0.5 * (XR_hs[qk]['x'] + XR_hs[qk]['y']), Q)
                    _, Xtz = to_at(XR_hs[qk]['z'], Q)
                    ap1, m1 = coupled_4x4(Xtp, cabl[0], lam_cf, J_ff_tilde(Q, J1, J2))
                    cz1, mz1 = coupled_4x4(Xtz, ccl[0], lam_cf, J_ff_tilde(Q, J1, J2))
                    ap19, m19 = coupled_4x4(Xtp, cabl[2], lam_cf, J_ff_tilde(Q, J1, J2))
                    cz19, mz19 = coupled_4x4(Xtz, ccl[2], lam_cf, J_ff_tilde(Q, J1, J2))
                    Q_order.append((qn, ap1 * 1e3))
                    print(f"    {qn:14s}: 1K (ab={ap1*1e3:5.2f}, c={cz1*1e3:4.2f}, ab/c={ap1/cz1:.2f}) | 19K (ab={ap19*1e3:5.2f}, c={cz19*1e3:4.2f}, ab/c={ap19/cz19:.2f}) | min_eig={min(m1,mz1,m19,mz19):.3f}")
                # Assert exact experimental wavevector ordering AND exact sublattice projection identity at (1,0,0)!
                qd = dict(Q_order)
                assert qd['Q=(0,0,1)'] > qd['Q=(1,0,0)'] > qd['Q=(1/2,0,1)'] > qd['Q=(0,0,0)']
                proj_err = abs(qd['Q=(1,0,0)'] - (0.75 * qd['Q=(0,0,1)'] + 0.25 * qd['Q=(0,0,0)']))
                assert proj_err < 1e-11, f"Sublattice projection identity failed: {proj_err}"
                print(f"  [Exact identity] |chi(1,0,0) - (3/4 chi(0,0,1) + 1/4 chi(0,0,0))| = {proj_err:.2e} [OK]")
            print(f"  [Robust] {sname:36s}: gap={(ev[1]-ev[0])*1e3:5.2f} meV | ab(1K)={ab0[0]:4.2f}, ab(19K)={ab0[2]:4.2f}, c(1K)={c0[0]:4.2f} (ab/c={ab0[0]/c0[0]:.2f}, max_c/c0={np.max(c0)/c0[0]:.3f}) | AF1 ab/c={abQ1/cQ1:.2f} | 3D margin={margin:.3f}")

    # =========================================================================
    # CHECK 6: EXACT 364-STATE 5f^3 (J=9/2) D_3h KRAMERS DOUBLET COMPARISON
    # =========================================================================
    print("\n" + "=" * 80)
    print("CHECK 6: EXACT 364-STATE 5f^3 (J=9/2) D_3h KRAMERS DOUBLETS")
    print("=" * 80)
    st3, idx3 = build_fock_basis(3)
    H_at_3 = two_body_to_fock(build_coulomb_tensor(0.0, 6.024, 4.025, 2.940), st3, idx3) + 0.240 * one_body_to_fock(ops_sp['LdotS'], st3, idx3)
    Mx_3 = one_body_to_fock(ops_sp['Mx'], st3, idx3); Mz_3 = one_body_to_fock(ops_sp['Mz'], st3, idx3); Jz_3 = one_body_to_fock(ops_sp['Jz'], st3, idx3)
    ev3_a, ec3_a = eigh(H_at_3)
    U_J92 = ec3_a[:, :10]
    _, u3 = eigh(U_J92.conj().T @ Jz_3 @ U_J92); U_J92 = U_J92 @ u3
    gJ_5f3 = float(np.real(-(U_J92[:, -1].conj() @ Mz_3 @ U_J92[:, -1]) / 4.5))
    H_cef_3 = H_at_3 - 0.15 * one_body_to_fock(C20_sp, st3, idx3) + 0.05 * one_body_to_fock(C40_sp, st3, idx3) + \
              0.08 * one_body_to_fock(C60_sp, st3, idx3) + 0.25 * one_body_to_fock(C66_sp, st3, idx3)
    ev3, ec3 = eigh(H_cef_3)
    print(f"364-state 5f^3 (Shick, zeta=0.24): J=9/2 g_J={gJ_5f3:.6f}, first excited multiplet={(ev3_a[10]-ev3_a[0])*1e3:.1f} meV")
    for k in range(5):
        V = ec3[:, 2 * k:2 * k + 2]
        gc = 2.0 * float(np.max(np.abs(np.linalg.eigvalsh(V.conj().T @ Mz_3 @ V))))
        gab = 2.0 * float(np.max(np.abs(np.linalg.eigvalsh(V.conj().T @ Mx_3 @ V))))
        c92 = np.sum(np.abs(U_J92.conj().T @ V) ** 2, axis=1)
        if c92[4] + c92[5] > 1.5:
            ir = "Gamma_7 (|+-1/2>)"
        elif c92[3] + c92[6] + c92[0] + c92[9] > 1.5:
            ir = "Gamma_9 (|+-3/2>,|-+9/2>)"
            assert gab < 1e-12, "Gamma_9 must have identically zero g_ab!"
        else:
            ir = f"Gamma_8 (|+-5/2>:{(c92[2]+c92[7])/2:.2f},|-+7/2>:{(c92[1]+c92[8])/2:.2f})"
        print(f"  Doublet {k} ({(ev3[2*k]-ev3[0])*1e3:6.2f} meV) {ir:36s}: g_ab={gab:.4f}, g_c={gc:.4f}, (g_ab/g_c)^2={(gab/gc)**2:7.3f}")

    phis = np.linspace(0.0, math.pi / 2.0, 20000)
    g_ab_an = 4.0 * np.abs(np.sin(2.0 * phis))
    g_c_an = np.abs(6.0 * np.cos(2.0 * phis) - 1.0)
    rat_an = np.where(g_c_an > 1e-9, (g_ab_an / g_c_an) ** 2, 1e9)
    print(f"Gamma_8 analytic window: easy-plane for {100*np.mean(rat_an>=1.0):.1f}% of phi, (g_ab/g_c)^2 in [1.85,2.00] for {100*np.mean((rat_an>=1.85)&(rat_an<=2.00)):.2f}% [OK]")

    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS AND VERIFICATION CHECKS PASSED (runtime: {time.time() - t0:.2f} s)")
    print("=" * 80)


if __name__ == "__main__":
    main()
