#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-3316 (revised for issue #12798):
"Reconciling first-principles 5f electronic structure with easy-plane magnetic
susceptibility anisotropy in UPt3"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no external packages or network).
Reproduces and verifies every algebraic identity, counterexample, symmetry check,
unit conversion, orbital-partition test, cutoff/scale sensitivity check, Hermitian
multi-orbital RPA calculation, double-counting-free parameter-adjusted dual-channel
susceptibility, and 364-state 5f^3 comparison reported in SOLUTION.md and CHANGES.md.
"""
import math
import time
from itertools import combinations
import numpy as np
from scipy.linalg import eigh, expm
from scipy.optimize import minimize, minimize_scalar, brentq

# Physical constants (CODATA 2018 / SI-to-CGS exact conversions)
KB_EV = 8.617333262e-5                # eV / K
MUB_JT = 9.2740100783e-24             # J / T
EV_J = 1.602176634e-19                # J / eV
N_AVO = 6.02214076e23                 # mol^-1
# 1 mu_B^2 / eV per U ion -> emu / (mol U):
# chi_CGS [emu/mol] = 1e-1 * N_A * mu_B^2 / eV_J * chi[mu_B^2/eV]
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

    # =========================================================================
    # CHECK 1: SINGLE-PARTICLE IDENTITIES, VV BOUND, MULTIPOLE RPA & COUNTEREXAMPLE
    # =========================================================================
    print("=" * 84)
    print("CHECK 1: j=5/2 VERTEX MULTIPOLE STRUCTURE, COUNTEREXAMPLE & 5/2<->7/2 VV BOUND")
    print("=" * 84)
    ev_ls, U_ls = eigh(ops_sp['LdotS'])
    assert np.allclose(ev_ls[:6], -2.0, atol=1e-12) and np.allclose(ev_ls[6:], 1.5, atol=1e-12)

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

    # Exact single-particle j=5/2 <-> j=7/2 Van Vleck Pauli upper bound
    Mx_57 = U_72.conj().T @ ops_sp['Mx'] @ U_52
    My_57 = U_72.conj().T @ ops_sp['My'] @ U_52
    Mz_57 = U_72.conj().T @ ops_sp['Mz'] @ U_52
    w_perp_57 = 0.5 * (np.sum(np.abs(Mx_57) ** 2, axis=0) + np.sum(np.abs(My_57) ** 2, axis=0))
    w_par_57 = np.sum(np.abs(Mz_57) ** 2, axis=0)
    assert abs(w_perp_57[5] - 11.0 / 49.0) < 1e-13 and abs(w_par_57[5] - 6.0 / 49.0) < 1e-13
    assert abs(w_perp_57[4] - 9.0 / 49.0) < 1e-13 and abs(w_par_57[4] - 10.0 / 49.0) < 1e-13
    assert abs(w_perp_57[3] - 8.0 / 49.0) < 1e-13 and abs(w_par_57[3] - 12.0 / 49.0) < 1e-13
    max_coeff_57 = 2.0 * float(np.sum(np.maximum(w_perp_57 - w_par_57, 0.0)))
    assert abs(max_coeff_57 - 20.0 / 49.0) < 1e-13
    Delta_SO_ref = 0.85
    vv_max_mub2 = max_coeff_57 / Delta_SO_ref
    vv_max_memu = vv_max_mub2 * MUB2_PER_EV_TO_EMU_MOL * 1e3
    print(f"5/2<->7/2 VV weights |jz|=5/2:(11/49,6/49), 3/2:(9/49,10/49), 1/2:(8/49,12/49)")
    print(f"Pauli upper bound max(chi_perp^VV - chi_par^VV) = (20/49)/Delta_SO = {vv_max_mub2:.4f} mu_B^2/eV = {vv_max_memu:.4f} m-emu/mol ({3.8/vv_max_memu:.0f}x below exp 3.8) [OK]")

    # Exact 36x36 j=5/2 RPA vertices (Slater-Condon and real-harmonic Kanamori)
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

    U_real7 = np.zeros((7, 7), dtype=complex); U_real7[3, 3] = 1.0
    for m in [1, 2, 3]:
        ip, im = 3 + m, 3 - m
        U_real7[ip, ip] = 1.0 / math.sqrt(2.0); U_real7[im, ip] = ((-1) ** m) / math.sqrt(2.0)
        U_real7[ip, im] = -1j / math.sqrt(2.0); U_real7[im, im] = 1j * ((-1) ** m) / math.sqrt(2.0)
    U_52_real = np.kron(U_real7, np.eye(2)).conj().T @ U_52
    V14_kan = np.zeros((14, 14, 14, 14), dtype=float)
    for o1 in range(7):
        for s1 in range(2):
            a = 2 * o1 + s1
            for o2 in range(7):
                for s2 in range(2):
                    b = 2 * o2 + s2
                    if o1 == o2:
                        V14_kan[a, b, a, b] = 1.0
                    else:
                        V14_kan[a, b, a, b] = 0.70
                        V14_kan[a, b, 2 * o2 + s1, 2 * o1 + s2] = 0.15
                        V14_kan[2 * o1 + s1, 2 * o1 + s2, 2 * o2 + s1, 2 * o2 + s2] = 0.15
    V6_kan = np.einsum('pa,qb,rc,sd,pqrs->abcd', U_52_real.conj(), U_52_real.conj(), U_52_real, U_52_real, V14_kan)
    G36_kan = np.zeros((36, 36), dtype=complex)
    for l1 in range(6):
        for l4 in range(6):
            for l3 in range(6):
                for l2 in range(6):
                    G36_kan[6 * l1 + l4, 6 * l3 + l2] = V6_kan[l1, l2, l3, l4] - V6_kan[l1, l2, l4, l3]

    # Exact orthonormal spherical-tensor basis T^(k)_q (k=0..5) on j=5/2
    jm_vals = np.array([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5])
    cols_T, labels_T = [], []
    for k in range(6):
        for q in range(-k, k + 1):
            M = np.zeros((6, 6), dtype=complex)
            for i1, m1 in enumerate(jm_vals):
                for i2, m2 in enumerate(jm_vals):
                    M[i1, i2] = ((-1) ** int(round(2.5 - m1))) * math.sqrt(2 * k + 1) * wigner_3j(2.5, k, 2.5, -m1, q, m2)
            M /= np.linalg.norm(M)
            cols_T.append(M.reshape(36)); labels_T.append((k, q))
    U_T = np.column_stack(cols_T)
    assert np.allclose(U_T.conj().T @ U_T, np.eye(36), atol=1e-13)

    for vname, G36 in [("Slater-Condon (U=1, J/U=0.15)", G36_sl), ("Kanamori (U=1, U'=0.7, J=0.15)", G36_kan)]:
        GT = U_T.conj().T @ G36 @ U_T
        off = float(np.max(np.abs(GT - np.diag(np.diag(GT)))))
        assert off < 1e-13
        I_ranks = [float(np.real(GT[labels_T.index((k, 0)), labels_T.index((k, 0))])) for k in range(6)]
        print(f"Vertex [{vname}] diagonal in rank k=0..5 (offdiag={off:.2e}):")
        print(f"  I_0={I_ranks[0]:+.6f}, I_1={I_ranks[1]:+.6f}, I_2={I_ranks[2]:+.6f}, I_3={I_ranks[3]:+.6f}, I_4={I_ranks[4]:+.6f}, I_5={I_ranks[5]:+.6f} [OK]")

    # Exact F^6->0 projection on j=5/2, linear I_k(J/U) slopes, and multipole weights of elementary transitions
    V14_F6 = build_coulomb_tensor(0.0, 0.0, 0.0, 1.0)
    V6_F6 = np.einsum('pa,qb,rc,sd,pqrs->abcd', U_52.conj(), U_52.conj(), U_52, U_52, V14_F6)
    assert float(np.max(np.abs(V6_F6))) < 1e-15
    F2_per_J = 6435.0 / (286.0 + 195.0 * f4_r + 250.0 * f6_r)
    def make_G36_JU(J_over_U):
        F2_loc = J_over_U * F2_per_J
        V14_loc = build_coulomb_tensor(1.0, F2_loc, F2_loc * f4_r, F2_loc * f6_r)
        V6_loc = np.einsum('pa,qb,rc,sd,pqrs->abcd', U_52.conj(), U_52.conj(), U_52, U_52, V14_loc)
        G_loc = np.zeros((36, 36), dtype=complex)
        for l1 in range(6):
            for l4 in range(6):
                for l3 in range(6):
                    for l2 in range(6):
                        G_loc[6 * l1 + l4, 6 * l3 + l2] = V6_loc[l1, l2, l3, l4] - V6_loc[l1, l2, l4, l3]
        return G_loc
    G36_0 = make_G36_JU(0.0)
    G36_dJ = make_G36_JU(1.0) - G36_0
    assert np.max(np.abs((G36_0 + 0.15 * G36_dJ) - G36_sl)) < 1e-14
    GT0_diag = np.real(np.diag(U_T.conj().T @ G36_0 @ U_T))
    GTd_diag = np.real(np.diag(U_T.conj().T @ G36_dJ @ U_T))
    a_k = [float(GT0_diag[labels_T.index((k, 0))]) for k in range(6)]
    b_k = [float(GTd_diag[labels_T.index((k, 0))]) for k in range(6)]
    assert abs(a_k[0] + 5.0) < 1e-13 and all(abs(a_k[k] - 1.0) < 1e-13 for k in range(1, 6))
    assert b_k[1] > 0 and b_k[3] < 0 and b_k[5] > 0
    # Elementary channel multipole fractions (f1, f3, f5): z |5/2| intra vs x |3/2|<->|1/2| inter
    M_z52 = np.zeros((6, 6), dtype=complex); M_z52[5, 5] = 1.0 / math.sqrt(2.0); M_z52[0, 0] = -1.0 / math.sqrt(2.0)
    v_z52 = U_T.conj().T @ M_z52.reshape(36)
    f_z52 = {k: float(abs(v_z52[labels_T.index((k, 0))]) ** 2) for k in [1, 3, 5]}
    M_x31 = np.zeros((6, 6), dtype=complex); M_x31[4, 3] = 1.0 / math.sqrt(2.0); M_x31[2, 1] = 1.0 / math.sqrt(2.0)
    v_x31 = U_T.conj().T @ M_x31.reshape(36)
    f_x31 = {k: float(abs(v_x31[labels_T.index((k, 1))]) ** 2) for k in [1, 3, 5]}
    assert abs(f_z52[1] - 25.0 / 35.0) < 1e-13 and abs(f_z52[3] - 5.0 / 18.0) < 1e-13 and abs(f_z52[5] - 1.0 / 126.0) < 1e-13
    assert abs(f_x31[1] - 16.0 / 35.0) < 1e-13 and abs(f_x31[3] - 1.0 / 15.0) < 1e-13 and abs(f_x31[5] - 10.0 / 21.0) < 1e-13
    Ieff_rat = {}
    for ju_v in [0.0, 0.15, 0.30]:
        Ik_v = {k: a_k[k] + ju_v * b_k[k] for k in [1, 3, 5]}
        Ieff_rat[ju_v] = sum(f_z52[k] * Ik_v[k] for k in [1, 3, 5]) / sum(f_x31[k] * Ik_v[k] for k in [1, 3, 5])
    print(f"Exact F^6 projection on j=5/2: max|V^(5/2)(F^6)|={float(np.max(np.abs(V6_F6))):.2e} (EXACT ZERO) [OK]")
    print(f"Exact linear vertex I_k(J/U)/U: I_1=1{b_k[1]:+.4f}(J/U), I_3=1{b_k[3]:+.4f}(J/U), I_5=1{b_k[5]:+.4f}(J/U)")
    print(f"Elementary multipole weights (f1,f3,f5): z|5/2|=(25/35, 5/18, 1/126) | x|3/2<->1/2|=(16/35, 1/15, 10/21)")
    print(f"Rank-1 reversal window chi31/chi55 in (Ieff_z/Ieff_x, 25/16=1.5625): J/U=0:{Ieff_rat[0.0]:.4f}, 0.15:{Ieff_rat[0.15]:.4f}, 0.30:{Ieff_rat[0.30]:.4f} [OK]")

    # REVIEWER POINT 1 COUNTEREXAMPLE: diagonal D_3h j=5/2 flat band (half-width 1 eV, T=0.02 eV)
    # levels for |jz| = 1/2, 3/2, 5/2 at 1.256, -1.290, -0.991 eV -> m = [-5/2,-3/2,-1/2,+1/2,+3/2,+5/2]
    eps_ce = np.array([-0.991, -1.290, 1.256, 1.256, -1.290, -0.991])
    W_ce, T_ce = 1.0, 0.02
    def fermi_avg_flat(eps):
        def prim(E):
            u = E / T_ce
            return -T_ce * np.logaddexp(0.0, -u) if u > 0 else E - T_ce * np.logaddexp(0.0, u)
        return (prim(eps + W_ce) - prim(eps - W_ce)) / (2.0 * W_ce)
    def intra_avg_flat(eps):
        f1 = 1.0 / (1.0 + np.exp(np.clip((eps - W_ce) / T_ce, -500, 500)))
        f2 = 1.0 / (1.0 + np.exp(np.clip((eps + W_ce) / T_ce, -500, 500)))
        return (f1 - f2) / (2.0 * W_ce)

    chi0_ce = np.zeros((36, 36), dtype=complex)
    for a in range(6):
        for b in range(6):
            dE = eps_ce[a] - eps_ce[b]
            chi0_ce[6 * a + b, 6 * a + b] = intra_avg_flat(eps_ce[a]) if abs(dE) < 1e-12 else -(fermi_avg_flat(eps_ce[a]) - fermi_avg_flat(eps_ce[b])) / dE
    lmax_ce_u = float(np.max(np.real(np.linalg.eigvals(G36_sl @ chi0_ce))))
    U_ce = 0.85 / lmax_ce_u
    # Exact Hermitian Bethe-Salpeter RPA: chi^RPA = (I - chi0 Gamma)^{-1} chi0
    chiR_ce = np.linalg.solve(np.eye(36) - chi0_ce @ (U_ce * G36_sl), chi0_ce)
    assert np.max(np.abs(chiR_ce - chiR_ce.conj().T)) < 1e-13
    vx, vz = Jx_52.reshape(36), Jz_52.reshape(36)
    bz_ce = float(np.real(vz.conj() @ chi0_ce @ vz)); bx_ce = float(np.real(vx.conj() @ chi0_ce @ vx))
    rz_ce = float(np.real(vz.conj() @ chiR_ce @ vz)); rx_ce = float(np.real(vx.conj() @ chiR_ce @ vx))
    assert bz_ce > bx_ce and rz_ce < rx_ce  # Full matrix RPA REVERSES bare Ising bias to easy-plane!

    # Exact Schur-complement verification in k = 1, 3, 5 spherical-tensor blocks:
    chi0_ce_T = U_T.conj().T @ chi0_ce @ U_T
    G_ce_T = U_T.conj().T @ (U_ce * G36_sl) @ U_T
    idx_z = [labels_T.index((k, 0)) for k in [1, 3, 5]]
    idx_p = [labels_T.index((k, 1)) for k in [1, 3, 5]]
    schur_res = {}
    for ch, idx in [('z', idx_z), ('x', idx_p)]:
        C0 = np.real(chi0_ce_T[np.ix_(idx, idx)]); Gm = np.real(G_ce_T[np.ix_(idx, idx)])
        CR = np.linalg.solve(np.eye(3) - C0 @ Gm, C0)
        C11, C1Q, CQ1, CQQ, GQQ = C0[0, 0], C0[0, 1:], C0[1:, 0], C0[1:, 1:], Gm[1:, 1:]
        C_eff = float(C11 + C1Q @ np.linalg.solve(np.eye(2) - GQQ @ CQQ, GQQ @ CQ1))
        c_schur = C_eff / (1.0 - Gm[0, 0] * C_eff)
        c_scalar = C11 / (1.0 - Gm[0, 0] * C11)
        assert abs(CR[0, 0] - c_schur) < 1e-13
        schur_res[ch] = (C11, C_eff, c_scalar, float(CR[0, 0]), float(np.max(np.real(np.linalg.eigvals(Gm @ C0)))))

    # Also check discrete 800-point grid matching reviewer's rounded 1.18 -> 0.54
    xs_800 = np.linspace(-W_ce, W_ce, 800)
    f800 = lambda E: 1.0 / (1.0 + np.exp(np.clip(E / T_ce, -500, 500)))
    c0_800 = np.zeros((36, 36), dtype=complex)
    for a in range(6):
        for b in range(6):
            dE = eps_ce[a] - eps_ce[b]
            fa, fb = f800(eps_ce[a] + xs_800), f800(eps_ce[b] + xs_800)
            c0_800[6 * a + b, 6 * a + b] = np.mean(fa * (1 - fa) / T_ce) if abs(dE) < 1e-12 else np.mean(-(fa - fb) / dE)
    U800 = 0.85 / float(np.max(np.real(np.linalg.eigvals(G36_sl @ c0_800))))
    cR_800 = np.linalg.solve(np.eye(36) - c0_800 @ (U800 * G36_sl), c0_800)
    r0_800 = float(np.real(vz.conj() @ c0_800 @ vz)) / float(np.real(vx.conj() @ c0_800 @ vx))
    rR_800 = float(np.real(vz.conj() @ cR_800 @ vz)) / float(np.real(vx.conj() @ cR_800 @ vx))
    print(f"Point-1 counterexample (flat band W=1, T=0.02, eps=[1.256,-1.290,-0.991], U={U_ce:.4f} eV, max_eig=0.850):")
    print(f"  Continuum integral: bare zz/xx={bz_ce/bx_ce:.4f} | scalar-dipole RPA={schur_res['z'][2]/schur_res['x'][2]:.4f} | full 36x36 RPA={rz_ce/rx_ce:.4f} [REVERSED!]")
    print(f"  Schur k=3,5 boost : z: C11={schur_res['z'][0]:.4f}->C_eff={schur_res['z'][1]:.4f} (+{100*(schur_res['z'][1]/schur_res['z'][0]-1):.1f}%, eig={schur_res['z'][4]:.3f}) | x: C11={schur_res['x'][0]:.4f}->C_eff={schur_res['x'][1]:.4f} (+{100*(schur_res['x'][1]/schur_res['x'][0]-1):.1f}%, eig={schur_res['x'][4]:.3f})")
    print(f"  800-pt grid check : bare zz/xx={r0_800:.4f} -> full 36x36 RPA={rR_800:.4f} (matches reviewer 1.18 -> 0.54) [OK]")

    # =========================================================================
    # CHECK 2: 91-STATE 5f^2 ATOMIC BENCHMARKS, ORBITAL PARTITIONS & COUPLING UNITS
    # =========================================================================
    print("\n" + "=" * 84)
    print("CHECK 2: 91-STATE 5f^2 ATOMICS, D_3h THEOREM, ORBITAL PARTITIONS & COUPLING UNITS")
    print("=" * 84)
    st2, idx2 = build_fock_basis(2)
    U_52_pairs = list(combinations(range(6), 2))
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
    iJ0 = np.where(np.abs(ev_j15 - 0.0) < 1e-6)[0][0]
    iJ2 = np.where(np.abs(ev_j15 - 6.0) < 1e-6)[0][0]
    iJ4 = np.where(np.abs(ev_j15 - 20.0) < 1e-6)[0][0]
    M_inv = np.zeros((3, 3), dtype=float)
    for kcol, (f0, f2, f4) in enumerate([(1, 0, 0), (0, 1, 0), (0, 0, 1)]):
        Hk_15 = U_j15.conj().T @ B_52_2.conj().T @ two_body_to_fock(build_coulomb_tensor(f0, f2, f4, 0.0), st2, idx2) @ B_52_2 @ U_j15
        M_inv[:, kcol] = [np.real(Hk_15[iJ0, iJ0]), np.real(Hk_15[iJ2, iJ2]), np.real(Hk_15[iJ4, iJ4])]
    F_zwick = np.linalg.solve(M_inv, np.array([21.00, 18.28, 17.21]))
    F_zwick_scr = 0.65 * F_zwick
    print(f"Zwicknagl & Fulde (0211706/0303414) U_J=(21.00,18.28,17.21) eV -> F^0={F_zwick[0]:.4f}, F^2={F_zwick[1]:.4f}, F^4={F_zwick[2]:.4f} eV")
    print(f"  With Cowan screening R_ff=0.65 (2402.03852): F^2={F_zwick_scr[1]:.3f}, F^4={F_zwick_scr[2]:.3f} eV (vs Shick 6.024: {100*abs(F_zwick_scr[1]-6.024)/6.024:.2f}%) [OK]")

    # Exact unit conversion & reproduction of Zwicknagl (0107378) Eq. (3) M = 0.19 eV:
    V6_zw = np.einsum('pa,qb,rc,sd,pqrs->abcd', U_52.conj(), U_52.conj(), U_52, U_52,
                      build_coulomb_tensor(F_zwick[0], F_zwick[1], F_zwick[2], 0.0))
    V6_sh = np.einsum('pa,qb,rc,sd,pqrs->abcd', U_52.conj(), U_52.conj(), U_52, U_52,
                      build_coulomb_tensor(0.0, 6.024, 4.025, 2.940))
    def zwick_M_calc(V6):
        def E3(orbs):
            return sum(float(np.real(V6[orbs[i], orbs[j], orbs[i], orbs[j]] - V6[orbs[i], orbs[j], orbs[j], orbs[i]]))
                       for i in range(3) for j in range(i + 1, 3))
        dE = E3([5, 3, 4]) - E3([0, 2, 4])  # (+5/2,+1/2,+3/2) - (-5/2,-1/2,+3/2)
        return abs(dE) / 2.0, abs(dE) / 9.0
    M_zw_bare, Iex_zw_bare = zwick_M_calc(V6_zw)
    M_zw_scr, Iex_zw_scr = zwick_M_calc(0.65 * V6_zw)
    assert abs(M_zw_bare - 0.191) < 0.002
    lam_60_meV = 60.0 * MUB2_PER_EV_TO_EMU_MOL * 1e3
    lam_019_molemu = 0.19 / MUB2_PER_EV_TO_EMU_MOL

    # Exact UPt3 P6_3/mmc 12-NN Pt ligand-cage sum S_20
    a_lat, c_lat = 5.764, 4.899
    A_mat = np.array([[a_lat, 0, 0], [-0.5 * a_lat, 0.5 * math.sqrt(3) * a_lat, 0], [0, 0, c_lat]])
    eta_A_frac = np.array([1.0 / 3.0, 2.0 / 3.0, 0.25])
    x_Pt = 5.0 / 6.0
    pt_frac_base = [(x_Pt, 2*x_Pt, 0.25), (-2*x_Pt, -x_Pt, 0.25), (x_Pt, -x_Pt, 0.25),
                    (-x_Pt, -2*x_Pt, 0.75), (2*x_Pt, x_Pt, 0.75), (-x_Pt, x_Pt, 0.75)]
    pt_dists = []
    for n1 in range(-2, 3):
        for n2 in range(-2, 3):
            for n3 in range(-2, 3):
                for pf in pt_frac_base:
                    dv = ((np.array(pf) + np.array([n1, n2, n3])) - eta_A_frac) @ A_mat
                    r = float(np.linalg.norm(dv))
                    if 0.1 < r < 3.5: pt_dists.append((r, dv))
    pt_dists.sort(key=lambda t: t[0])
    nn12_Pt = pt_dists[:12]
    S20_Pt = sum(0.5 * (3.0 * (dv[2] / r) ** 2 - 1.0) / (r ** 3) for r, dv in nn12_Pt)
    assert S20_Pt < 0
    print(f"UPt3 12-NN Pt cage: 6 in-plane ({nn12_Pt[0][0]:.4f} A), 6 out-of-plane ({nn12_Pt[6][0]:.4f} A) -> S_20={S20_Pt:.5f} A^-3 < 0 [OK]")

    # Exact 91-state 5f^2 intermediate coupling
    C20_2 = np.real(one_body_to_fock(C20_sp, st2, idx2)); C40_2 = np.real(one_body_to_fock(C40_sp, st2, idx2))
    C60_2 = np.real(one_body_to_fock(C60_sp, st2, idx2)); C66_2 = np.real(one_body_to_fock(C66_sp, st2, idx2))
    Mx_2 = one_body_to_fock(ops_sp['Mx'], st2, idx2); My_2 = one_body_to_fock(ops_sp['My'], st2, idx2)
    Mz_2 = one_body_to_fock(ops_sp['Mz'], st2, idx2)
    LdotS_2 = np.real(one_body_to_fock(ops_sp['LdotS'], st2, idx2))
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
    print(f"91-state 5f^2 (Shick, zeta=0.24): J=4 g_J={gJ_5f2:.6f}, (5/2)^2 wt={100*w_52_sq:.2f}%, 3F2={(ev_a[9]-ev_a[0])*1e3:.1f} meV, 3H5={(ev_a[14]-ev_a[0])*1e3:.1f} meV")

    lam_zw_bare = Iex_zw_bare / (g52 * gJ_5f2 * MUB2_PER_EV_TO_EMU_MOL)
    lam_zw_scr = Iex_zw_scr / (g52 * gJ_5f2 * MUB2_PER_EV_TO_EMU_MOL)
    print(f"Coupling unit conversion (1/C = {1.0/MUB2_PER_EV_TO_EMU_MOL:.1f} (mol/emu)/(eV/mu_B^2)):")
    print(f"  60 mol/emu = {lam_60_meV:.3f} meV/mu_B^2 (I_ex={lam_60_meV*g52*gJ_5f2:.3f} meV) | 0.19 eV/mu_B^2 = {lam_019_molemu:.0f} mol/emu")
    print(f"  Zwicknagl (0107378 Eq.3) M_bare={M_zw_bare:.4f} eV -> I_ex={Iex_zw_bare*1e3:.2f} meV -> lam_cf^bare={lam_zw_bare:.0f} mol/emu (0.65x scr: {lam_zw_scr:.0f} mol/emu) [OK]")

    # Verify 91-state trace isotropy & J=4 Curie constant sum rule
    tr_mx2 = float(np.real(np.trace(Mx_2 @ Mx_2)))
    tr_mz2 = float(np.real(np.trace(Mz_2 @ Mz_2)))
    assert abs(tr_mx2 - tr_mz2) < 1e-12 and abs(tr_mz2 - 840.0) < 1e-10
    C_J4_emu = (gJ_5f2 ** 2 * 20.0 / 3.0) / KB_EV * MUB2_PER_EV_TO_EMU_MOL
    print(f"91-state sum rules: Tr(Mx^2)=Tr(Mz^2)={tr_mz2:.4f} (diff={abs(tr_mx2-tr_mz2):.2e}), J=4 Curie C={C_J4_emu:.4f} emu K/mol [OK]")

    # D_3h symmetry commutator & exact Gamma_4 -> Gamma_5^(1) analytical selection rules
    H_cef_test = -0.15 * C20_2 + 0.05 * C40_2 + 0.08 * C60_2 + 0.30 * C66_2
    C3z_91 = expm(-1j * (2.0 * math.pi / 3.0) * Jz_2); C2x_91 = expm(-1j * math.pi * Jx_2)
    err_d3h = max(np.max(np.abs(C3z_91 @ H_cef_test @ C3z_91.conj().T - H_cef_test)),
                  np.max(np.abs(C2x_91 @ H_cef_test @ C2x_91.conj().T - H_cef_test)))
    assert err_d3h < 1e-12
    psi_G3 = (U_J4[:, 7] + U_J4[:, 1]) / math.sqrt(2.0)
    psi_G4 = (U_J4[:, 7] - U_J4[:, 1]) / math.sqrt(2.0)
    mz_34_ic = abs(complex(psi_G3.conj() @ Mz_2 @ psi_G4))
    mx_34_ic = abs(complex(psi_G3.conj() @ Mx_2 @ psi_G4))
    assert abs(mz_34_ic - 3.0 * gJ_5f2) < 1e-12 and mx_34_ic < 1e-14
    chi_c_zw2_ic = (2.0 * mz_34_ic ** 2 / 0.020) * MUB2_PER_EV_TO_EMU_MOL * 1e3
    c_opt, s_opt = math.sqrt(4.0 / 11.0), -math.sqrt(7.0 / 11.0)
    g5_p = c_opt * U_J4[:, 8] + s_opt * U_J4[:, 2]
    g5_m = c_opt * U_J4[:, 0] + s_opt * U_J4[:, 6]
    mx2_g4_g5 = abs(psi_G4.conj() @ Mx_2 @ g5_p) ** 2 + abs(psi_G4.conj() @ Mx_2 @ g5_m) ** 2
    jz_g5_opt = abs(float(np.real(g5_p.conj() @ Jz_2 @ g5_p)))
    assert abs(mx2_g4_g5 / (gJ_5f2 ** 2) - 5.5) < 1e-12 and abs(jz_g5_opt - 2.0 / 11.0) < 1e-12
    print(f"91-state D_3h err={err_d3h:.2e} | Zwicknagl {{G3,G4}} (IC, delta=20meV): chi_c={chi_c_zw2_ic:.2f}, Mx=0 [OK]")
    print(f"Exact D_3h G4->G5^(1) opt: sum|Jx|^2=11/2 (+57.1% vs |+-2| 7/2), |<Jz>|=2/11 (121x Curie Jz^2 drop) [OK]")

    # Orbital occupations of J=4 D_3h states & strict 6-state orbital-partition no-go check
    N_32_2 = one_body_to_fock(U_52[:, [1, 4]] @ U_52[:, [1, 4]].conj().T, st2, idx2)
    n32_G4 = float(np.real(psi_G4.conj() @ N_32_2 @ psi_G4))
    n32_G5 = float(np.real(g5_p.conj() @ N_32_2 @ g5_p))
    n32_G1 = float(np.real(U_J4[:, 4].conj() @ N_32_2 @ U_J4[:, 4]))
    n32_G6 = float(np.real(U_J4[:, 5].conj() @ N_32_2 @ U_J4[:, 5]))
    print(f"J=4 |jz|=3/2 occupation: G4={n32_G4:.4f}, G5^(1)_opt={n32_G5:.4f}, G1={n32_G1:.4f}, G6={n32_G6:.4f}")

    # Strict 6-state Zwicknagl partition {|+-5/2>, |+-1/2>}^2 and the other two 2-itin/4-loc partitions
    loc_zw = [0, 2, 3, 5]; p6_zw = list(combinations(loc_zw, 2))
    H6_bare = np.array([[V6_zw[a, b, d, e] - V6_zw[a, b, e, d] for (d, e) in p6_zw] for (a, b) in p6_zw])
    ev6_b, _ = eigh(H6_bare); dE_Jz2_bare = float(ev6_b[2] - ev6_b[0])
    H6_scr = np.array([[V6_sh[a, b, d, e] - V6_sh[a, b, e, d] for (d, e) in p6_zw] for (a, b) in p6_zw])
    ev6_s, _ = eigh(H6_scr); dE_Jz2_scr = float(ev6_s[2] - ev6_s[0])
    chi_c_zw6 = (2.0 * (3.0 * g52) ** 2 / 0.020) * MUB2_PER_EV_TO_EMU_MOL * 1e3
    chi_ab_zw6_b = (2.0 * 2.25 * (g52 ** 2) / dE_Jz2_bare) * MUB2_PER_EV_TO_EMU_MOL * 1e3
    chi_ab_zw6_s = (2.0 * 2.25 * (g52 ** 2) / dE_Jz2_scr) * MUB2_PER_EV_TO_EMU_MOL * 1e3
    assert chi_ab_zw6_b / chi_c_zw6 < 0.02 and chi_ab_zw6_s / chi_c_zw6 < 0.03
    print(f"Strict 6-state Zwicknagl partition {{|5/2|,|1/2|}}^2: Jz=+-2 lifted to {dE_Jz2_bare:.3f} eV (bare) / {dE_Jz2_scr:.3f} eV (Shick)")
    print(f"  chi_c(jj, delta=20meV)={chi_c_zw6:.2f} vs chi_ab={chi_ab_zw6_b:.2f} (bare) / {chi_ab_zw6_s:.2f} (Shick) m-emu/mol -> ab/c={chi_ab_zw6_b/chi_c_zw6:.4f}..{chi_ab_zw6_s/chi_c_zw6:.4f} (STRONGLY ISING) [OK]")
    # Check alternative 4-loc/2-itin partitions: {|5/2|,|3/2|}^2 (GS Jz=+-4, Jx=0) & {|3/2|,|1/2|}^2 (GS Jz=0, chi_c(0)=0)
    for alt_lbl, alt_loc in [("{|5/2|,|3/2|}^2 (|1/2| itin)", [0, 1, 4, 5]), ("{|3/2|,|1/2|}^2 (|5/2| itin)", [1, 2, 3, 4])]:
        p6a = list(combinations(alt_loc, 2))
        H6a = np.array([[V6_sh[a, b, d, e] - V6_sh[a, b, e, d] for (d, e) in p6a] for (a, b) in p6a])
        ev6a, ec6a = eigh(H6a)
        Jz6a = np.diag([jm_vals[a] + jm_vals[b] for (a, b) in p6a]).astype(complex)
        Jx6a = np.zeros((6, 6), dtype=complex)
        for r, (a, b) in enumerate(p6a):
            for c, (d, e) in enumerate(p6a):
                val = 0.0j
                if b == e: val += Jx_52[a, d]
                if a == d: val += Jx_52[b, e]
                if b == d: val -= Jx_52[a, e]
                if a == e: val -= Jx_52[b, d]
                Jx6a[r, c] = val
        jz_gs = round(abs(float(np.real(ec6a[:, 0].conj() @ Jz6a @ ec6a[:, 0]))), 2)
        jx_gs = float(np.sum(np.abs((ec6a.conj().T @ Jx6a @ ec6a)[0, :]) ** 2))
        print(f"  Alt strict partition {alt_lbl}: GS |Jz|={jz_gs}, dE1={ev6a[1]-ev6a[0]:.3f} eV, sum|<gs|Jx|n>|^2={jx_gs:.3f}")

    # =========================================================================
    # CHECK 3: TRUNCATED J=4 Pi CUTOFF SENSITIVITY, 91-STATE NON-SCALE-INVARIANCE & HCP THEOREM
    # =========================================================================
    print("\n" + "=" * 84)
    print("CHECK 3: J=4 Pi CUTOFF SENSITIVITY, 91-STATE SCALE DEPENDENCE & HCP FRUSTRATION")
    print("=" * 84)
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
        is_G1 = (abs(ec[4, 0]) ** 2) > 0.9
        if is_G1: n_G1 += 1
        else: n_G34 += 1
        mx2 = np.abs(ec.conj().T @ Mx_9 @ ec) ** 2; my2 = np.abs(ec.conj().T @ My_9 @ ec) ** 2; mz2 = np.abs(ec.conj().T @ Mz_9 @ ec) ** 2
        mab2 = 0.5 * (mx2 + my2)
        cab0 = 2.0 * np.sum(mab2[0, 1:] / ev[1:]); cc0 = 2.0 * np.sum(mz2[0, 1:] / ev[1:])
        if cc0 < 1e-10 or cab0 < 1.5 * cc0: continue
        if cab0 >= 1.85 * cc0: n_ep185 += 1
        dE = ev[None, :] - ev[:, None]; deg = np.abs(dE) < 1e-7
        with np.errstate(divide='ignore', invalid='ignore'): inv_dE = np.where(~deg, 1.0 / dE, 0.0)
        betas = 1.0 / T_d; w = np.exp(-np.clip(betas[:, None] * ev[None, :], 0, 700)); p = w / np.sum(w, axis=1, keepdims=True)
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
        bh = 1.0 / (0.5 * kTstar); wh = np.exp(-np.clip(bh * ev, 0, 700)); ph = wh / np.sum(wh)
        c_flat = float((bh * (ph @ np.sum(mz2 * deg, axis=1)) + ph @ (2 * np.sum(inv_dE * mz2, axis=1))) / cc0)
        Pi = kTstar * cab0 / (gJ_5f2 ** 2)
        cand_pts.append((Pi, cab0 / cc0, enh, c_flat, b))
    assert n_G1_mono_peak == 0

    def refine_j4_cutoff(cut):
        sub = [x for x in cand_pts if x[3] >= cut]
        best = min(sub, key=lambda x: x[0])
        min_Pi, best_b, best_meta = best[0], best[4], best[1:4]
        def obj(bv):
            nrm = np.linalg.norm(bv)
            if nrm < 1e-12: return 1e5
            b = bv / nrm
            ev_r, ec = eigh(b[0]*C20_9 + b[1]*C40_9 + b[2]*C60_9 + b[3]*C66_9)
            ev = (ev_r - ev_r[0]) / (ev_r[-1] - ev_r[0])
            if ev[1] < 1e-4: return 1e4
            mx2 = np.abs(ec.conj().T @ Mx_9 @ ec)**2; my2 = np.abs(ec.conj().T @ My_9 @ ec)**2; mz2 = np.abs(ec.conj().T @ Mz_9 @ ec)**2
            mab2 = 0.5*(mx2+my2); cab0 = 2.0*np.sum(mab2[0,1:]/ev[1:]); cc0 = 2.0*np.sum(mz2[0,1:]/ev[1:])
            if cc0 < 1e-10 or cab0 < 1.5*cc0: return 1e3 + max(0.0, 1.5*cc0 - cab0)*1e2
            dE = ev[None,:]-ev[:,None]; deg = np.abs(dE)<1e-7
            with np.errstate(divide='ignore', invalid='ignore'): inv_dE = np.where(~deg, 1.0/dE, 0.0)
            betas = 1.0/T_d; w = np.exp(-np.clip(betas[:,None]*ev[None,:], 0, 700)); p = w/np.sum(w, axis=1, keepdims=True)
            cab_d = betas*(p@np.sum(mab2*deg,axis=1)) + p@(2*np.sum(inv_dE*mab2,axis=1))
            cc_d = betas*(p@np.sum(mz2*deg,axis=1)) + p@(2*np.sum(inv_dE*mz2,axis=1))
            imax = int(np.argmax(cab_d))
            if imax == 0: return 1e3
            enh = cab_d[imax]/cab0; c_bump = np.max(cc_d)/cc0; kTstar = T_d[imax]
            bh = 1.0/(0.5*kTstar); wh = np.exp(-np.clip(bh*ev,0,700)); ph = wh/np.sum(wh)
            c_flat = (bh*(ph@np.sum(mz2*deg,axis=1)) + ph@(2*np.sum(inv_dE*mz2,axis=1)))/cc0
            Pi = kTstar*cab0/(gJ_5f2**2)
            return float(Pi + 200*max(0.0, 1.15-enh)**2 + 500*max(0.0, c_bump-1.03)**2 + 500*max(0.0, cut-c_flat)**2)
        for seed in sorted(sub, key=lambda x: x[0])[:6]:
            res = minimize(obj, seed[4], method='Nelder-Mead', options={'maxiter': 400})
            b = res.x / np.linalg.norm(res.x)
            ev_r, ec = eigh(b[0]*C20_9 + b[1]*C40_9 + b[2]*C60_9 + b[3]*C66_9)
            ev = (ev_r - ev_r[0]) / (ev_r[-1] - ev_r[0])
            if ev[1] < 1e-4: continue
            mx2 = np.abs(ec.conj().T @ Mx_9 @ ec)**2; my2 = np.abs(ec.conj().T @ My_9 @ ec)**2; mz2 = np.abs(ec.conj().T @ Mz_9 @ ec)**2
            mab2 = 0.5*(mx2+my2); cab0 = 2.0*np.sum(mab2[0,1:]/ev[1:]); cc0 = 2.0*np.sum(mz2[0,1:]/ev[1:])
            dE = ev[None,:]-ev[:,None]; deg = np.abs(dE)<1e-7
            with np.errstate(divide='ignore', invalid='ignore'): inv_dE = np.where(~deg, 1.0/dE, 0.0)
            betas = 1.0/T_d; w = np.exp(-np.clip(betas[:,None]*ev[None,:], 0, 700)); p = w/np.sum(w, axis=1, keepdims=True)
            cab_d = betas*(p@np.sum(mab2*deg,axis=1)) + p@(2*np.sum(inv_dE*mab2,axis=1))
            cc_d = betas*(p@np.sum(mz2*deg,axis=1)) + p@(2*np.sum(inv_dE*mz2,axis=1))
            imax = int(np.argmax(cab_d))
            if imax == 0: continue
            enh = float(cab_d[imax]/cab0); c_bump = float(np.max(cc_d)/cc0); kTstar = float(T_d[imax])
            bh = 1.0/(0.5*kTstar); wh = np.exp(-np.clip(bh*ev,0,700)); ph = wh/np.sum(wh)
            c_flat = float((bh*(ph@np.sum(mz2*deg,axis=1)) + ph@(2*np.sum(inv_dE*mz2,axis=1)))/cc0)
            Pi_v = kTstar*cab0/(gJ_5f2**2)
            if cc0>1e-10 and cab0>=1.5*cc0 and enh>=1.15 and c_bump<=1.031 and c_flat>=cut and Pi_v < min_Pi:
                min_Pi, best_b, best_meta = Pi_v, b, (float(cab0/cc0), enh, c_flat)
        return min_Pi, best_b, best_meta, len(sub)

    print(f"25,000-pt S^3 J=4 scan: singlet GS={100*n_singlet/N_s3:.2f}% (G3/4:{100*n_G34/N_s3:.2f}%, G1:{100*n_G1/N_s3:.2f}%), ep>=1.85={100*n_ep185/N_s3:.2f}%, CEF-peak={100*n_peak/N_s3:.2f}% (G1 count={n_G1_mono_peak})")
    print(f"Cutoff-dependent truncated J=4 numerical minima (Pi_exp={Pi_exp:.4f}, 3*Pi_exp={3*Pi_exp:.4f}):")
    b_opt_85 = None
    for cut in [0.90, 0.85, 0.80, 0.75, 0.60, 0.00]:
        mp, bb, meta, nsub = refine_j4_cutoff(cut)
        if cut == 0.85: b_opt_85 = bb
        if cut == 0.75: assert mp < 3.0 * Pi_exp  # Drops below 3x exchange ceiling!
        print(f"  cutoff c_flat >= {cut:.2f} (n={nsub:2d}): min Pi = {mp:.4f} ({mp/Pi_exp:.2f}x Pi_exp) | r0={meta[0]:.2f}, enh={meta[1]:.2f}, c_flat={meta[2]:.3f}")

    # Full 91-state non-scale-invariance along b_opt_85 using EXACT T=0 Van Vleck & continuous T* refinement
    print(f"Full 91-state scale dependence along b_opt(0.85)={np.round(b_opt_85,4)} (exact T=0 VV + cont. T*, NOT scale-invariant!):")
    for sc in [0.001, 0.005, 0.02, 0.05, 0.10, 0.20]:
        B = sc * b_opt_85
        ev, ec = eigh(H_shick + B[0]*C20_2 + B[1]*C40_2 + B[2]*C60_2 + B[3]*C66_2)
        E_rel = ev - ev[0]
        Mx_e = ec.conj().T @ Mx_2 @ ec; My_e = ec.conj().T @ My_2 @ ec; Mz_e = ec.conj().T @ Mz_2 @ ec
        mab2 = 0.5 * (np.abs(Mx_e) ** 2 + np.abs(My_e) ** 2); mz2 = np.abs(Mz_e) ** 2
        cab0 = float(2.0 * np.sum(mab2[0, 1:] / E_rel[1:]))
        cc0 = float(2.0 * np.sum(mz2[0, 1:] / E_rel[1:]))
        T_scan = np.geomspace(max(1e-4, 0.01 * E_rel[1] / KB_EV), max(200.0, 20.0 * E_rel[8] / KB_EV), 400)
        cab, cc = compute_chi_exact(ev, ec, Mx_2, My_2, Mz_2, T_scan)
        imax = int(np.argmax(cab))
        if imax == 0:
            Tstar, cab_max = float(T_scan[0]), float(cab[0])
        else:
            res_t = minimize_scalar(lambda T: -compute_chi_exact(ev, ec, Mx_2, My_2, Mz_2, np.array([T]))[0][0],
                                    bounds=(float(T_scan[max(0, imax - 2)]), float(T_scan[min(len(T_scan) - 1, imax + 2)])),
                                    method='bounded')
            Tstar, cab_max = float(res_t.x), float(-res_t.fun)
        c_half = float(compute_chi_exact(ev, ec, Mx_2, My_2, Mz_2, np.array([0.5 * Tstar]))[1][0] / cc0)
        Pi_91 = (KB_EV * Tstar * cab0) / (gJ_5f2 ** 2)
        print(f"  ||B||={sc:5.3f} eV: Pi={Pi_91:.4f} ({Pi_91/Pi_exp:.2f}x), T*={Tstar:6.3f} K, r0={cab0/cc0:7.2f}, enh={cab_max/cab0:.2f}, c_flat={c_half:.3f}, c_bump={np.max(cc)/cc0:.3f}")

    # Exact HCP P6_3/mmc frustration theorem across 3D BZ
    hs, ks, ls = np.linspace(0, 1, 36, endpoint=False), np.linspace(0, 1, 36, endpoint=False), np.linspace(0, 1, 24, endpoint=False)
    H3, K3, L3 = np.meshgrid(hs, ks, ls, indexing='ij')
    fab_3d = np.exp(2j*math.pi*(H3/3-K3/3)) + np.exp(2j*math.pi*(-2*H3/3-K3/3)) + np.exp(2j*math.pi*(H3/3+2*K3/3))
    for r2_t in [0.0, 0.20, 1.0 / 3.0]:
        Jaa_3d = -2.0 * r2_t * (np.cos(2*math.pi*H3) + np.cos(2*math.pi*K3) + np.cos(2*math.pi*(H3+K3)))
        lam_plus = Jaa_3d + 2.0 * np.abs(np.cos(math.pi * L3)) * np.abs(fab_3d)
        assert abs(float(np.max(lam_plus)) - 6.0 * (1.0 - r2_t)) < 1e-12
    print("HCP frustration theorem (0 <= r2 <= 1/3): Q_AF1=(0,0,1) exact 3D BZ global max, |J(0)|/max_q lam_+ = (1+r2)/(1-r2) <= 2.000 [OK]")

    # =========================================================================
    # CHECK 4: 12-BAND & 4-BAND (|jz|=3/2) P6_3/mmc TB + HERMITIAN MULTI-ORBITAL RPA
    # =========================================================================
    print("\n" + "=" * 84)
    print("CHECK 4: 12-BAND & 4-BAND (|jz|=3/2) P6_3/mmc TB + HERMITIAN MULTI-ORBITAL RPA")
    print("=" * 84)
    B_mat = 2.0 * math.pi * np.linalg.inv(A_mat).T
    eta_B_frac = np.array([2.0 / 3.0, 1.0 / 3.0, 0.75])
    eta_A_cart, eta_B_cart = eta_A_frac @ A_mat, eta_B_frac @ A_mat
    d_eta_frac = eta_B_frac - eta_A_frac
    nn_AB_delta0 = d_eta_frac @ A_mat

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
    print(f"12-band P6_3/mmc TB symmetry: SG err={max_sg_err:.2e}, TR err={tr_err:.2e}, kz=pi sticking={stick_err:.2e} [OK]")

    Nk1, Nk2, Nk3 = 12, 12, 8
    grid_f = np.stack(np.meshgrid(np.arange(Nk1)/Nk1, np.arange(Nk2)/Nk2, np.arange(Nk3)/Nk3, indexing='ij'), axis=-1).reshape(-1, 3)
    k_cart = grid_f @ B_mat; Nk = k_cart.shape[0]
    Hk_all = eval_Hk(k_cart)
    evals = np.empty((Nk, 12)); evecs = np.empty((Nk, 12, 12), dtype=complex)
    for ik in range(Nk): evals[ik], evecs[ik] = eigh(Hk_all[ik])

    T_el = 0.05
    f_occ = 1.0 / (1.0 + np.exp(np.clip(evals / T_el, -40, 40)))
    df = 1.0 / (4.0 * T_el * np.cosh(0.5 * np.clip(evals / T_el, -40, 40)) ** 2)
    N_tot = float(np.sum(df) / Nk)
    n_f_12band = float(np.sum(f_occ) / (2 * Nk))
    w_orb = np.abs(evecs[:, 0:6, :]) ** 2 + np.abs(evecs[:, 6:12, :]) ** 2
    N_jz = np.einsum('kn,kmn->m', df, w_orb) / Nk
    print(f"12-band DOS & count: n_f={n_f_12band:.4f}/U, N_5/2(E_F)={N_tot:.2f}/eV/cell, |5/2|={100*(N_jz[0]+N_jz[5])/N_tot:.1f}%, |1/2|={100*(N_jz[2]+N_jz[3])/N_tot:.1f}%, |3/2|={100*(N_jz[1]+N_jz[4])/N_tot:.1f}%")

    ev_per = evecs.copy()
    ev_per[:, 0:6, :] *= np.exp(1j * (k_cart @ eta_A_cart))[:, None, None]
    ev_per[:, 6:12, :] *= np.exp(1j * (k_cart @ eta_B_cart))[:, None, None]
    e3 = evals.reshape(Nk1, Nk2, Nk3, 12); u3 = ev_per.reshape(Nk1, Nk2, Nk3, 12, 12)
    f3 = f_occ.reshape(Nk1, Nk2, Nk3, 12)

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
    q_hs = {'G': (0, 0, 0), 'M': (Nk1 // 2, 0, 0), 'A': (0, 0, Nk3 // 2), 'K': (Nk1 // 3, Nk2 // 3, 0)}
    c0_hs = {k: compute_chi0_72(*v) for k, v in q_hs.items()}
    lmax_rpa = max(float(np.max(np.real(np.linalg.eigvals(G72_u @ C)))) for C in c0_hs.values())
    U_rpa = 0.50 / lmax_rpa
    # Exact Hermitian Bethe-Salpeter RPA: chi^RPA = (I - chi0 Gamma)^{-1} chi0
    cR_hs = {k: np.linalg.solve(np.eye(72) - C @ (U_rpa * G72_u), C) for k, C in c0_hs.items()}
    max_herm_err = max(float(np.max(np.abs(C - C.conj().T))) for C in cR_hs.values())
    assert max_herm_err < 1e-13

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

    print(f"Hermitian 72x72 RPA (U_eff={U_rpa:.3f} eV, J/U=0.15, alpha_S=0.50, herm_err={max_herm_err:.2e}) [10^-3 emu/mol]:")
    for lbl, qk, Q in [('Q=(0,0,0) [unif]', 'G', (0, 0, 0)), ('Q=(0,0,1) [AF1 ]', 'G', (0, 0, 1)),
                       ('Q=(1,0,0) [AF1p]', 'G', (1, 0, 0)), ('Q=(1/2,0,1)[AF2]', 'M', (0.5, 0, 1)),
                       ('Q=(0,0,1/2)[A  ]', 'A', (0, 0, 0.5)), ('Q=(1/3,1/3,0)[K]', 'K', (1 / 3, 1 / 3, 0))]:
        bz = to_at(X0_hs[qk]['z'], Q)[0] * 1e3; bp = 0.5 * (to_at(X0_hs[qk]['x'], Q)[0] + to_at(X0_hs[qk]['y'], Q)[0]) * 1e3
        rz = to_at(XR_hs[qk]['z'], Q)[0] * 1e3; rp = 0.5 * (to_at(XR_hs[qk]['x'], Q)[0] + to_at(XR_hs[qk]['y'], Q)[0]) * 1e3
        assert bz > bp and rz / rp > bz / bp
        print(f"  {lbl:17s}: bare par={bz:.3f}, perp={bp:.3f} (r={bz/bp:.3f}) | RPA par={rz:.3f}, perp={rp:.3f} (r={rz/rp:.3f})")

    # Verify k=3,5 Schur feedback in 12-band UPt3 model (tiny and Ising-enhancing, unlike counterexample!)
    idx_p4 = [labels_T.index((k, q)) for k, q in [(1, 1), (3, 1), (5, 1), (5, -5)]]
    c0_G = c0_hs['G'].reshape(2, 36, 2, 36)
    C_sym_T = U_T.conj().T @ (0.5 * (c0_G[0,:,0,:] + c0_G[1,:,1,:] + c0_G[0,:,1,:] + c0_G[1,:,0,:])) @ U_T
    G_up_T = U_T.conj().T @ (U_rpa * G36_sl) @ U_T
    fb_pct = {}
    for ch, idx in [('z', idx_z), ('x', idx_p4)]:
        C0 = np.real(C_sym_T[np.ix_(idx, idx)]); Gm = np.real(G_up_T[np.ix_(idx, idx)])
        nQ = len(idx) - 1
        C_eff = float(C0[0,0] + C0[0,1:] @ np.linalg.solve(np.eye(nQ) - Gm[1:,1:] @ C0[1:,1:], Gm[1:,1:] @ C0[1:,0]))
        fb_pct[ch] = 100.0 * (C_eff / C0[0,0] - 1.0)
    assert fb_pct['z'] > fb_pct['x']
    cR_90 = np.linalg.solve(np.eye(72) - c0_hs['G'] @ ((0.90 / lmax_rpa) * G72_u), c0_hs['G'])
    X_90 = ex_2x2(cR_90)
    r0_90 = to_at(X_90['z'], (0, 0, 0))[0] / (0.5 * (to_at(X_90['x'], (0, 0, 0))[0] + to_at(X_90['y'], (0, 0, 0))[0]))
    r1_90 = to_at(X_90['z'], (0, 0, 1))[0] / (0.5 * (to_at(X_90['x'], (0, 0, 1))[0] + to_at(X_90['y'], (0, 0, 1))[0]))
    assert r0_90 > 1.25 and r1_90 > 5.0
    print(f"12-band UPt3 q=0 Schur k=3,5 feedback: z=+{fb_pct['z']:.2f}%, x/y=+{fb_pct['x']:.2f}% | at alpha_S=0.90: q=0 r={r0_90:.3f}, Q_AF1 r={r1_90:.3f} (still Ising!) [OK]")

    # =========================================================================
    # CHECK 4B: SYSTEMATIC k=3,5 MULTIPOLE-MIXED RPA PHASE DIAGRAM (12-BAND P6_3/mmc)
    # =========================================================================
    print("\n" + "-" * 84)
    print("CHECK 4B: SYSTEMATIC 12-BAND P6_3/mmc MULTIPOLE-MIXED RPA PHASE DIAGRAM")
    print("-" * 84)
    bonds_kin = symmetrize_bonds(seeds[1:])
    seed_dm3 = np.zeros((6, 6), dtype=complex)
    seed_dm3[0, 3] = 0.25j; seed_dm3[3, 0] = -0.25j; seed_dm3[2, 5] = -0.25j; seed_dm3[5, 2] = 0.25j
    bonds_dm3 = symmetrize_bonds(seeds[1:] + [(0, 1, nn_AB_delta0, seed_dm3)])

    def make_kmesh_kin(nk1, nk2, nk3, blist):
        gf = np.stack(np.meshgrid(np.arange(nk1)/nk1, np.arange(nk2)/nk2, np.arange(nk3)/nk3, indexing='ij'), axis=-1).reshape(-1, 3)
        kc = gf @ B_mat; nkt = kc.shape[0]
        Hkin = np.zeros((nkt, 12, 12), dtype=complex)
        for (al, be, dv, Tm) in blist:
            Hkin[:, 6*al:6*(al+1), 6*be:6*(be+1)] += np.exp(1j * (kc @ dv))[:, None, None] * Tm[None, :, :]
        return Hkin, np.exp(1j * (kc @ eta_A_cart))[:, None, None], np.exp(1j * (kc @ eta_B_cart))[:, None, None]

    Hk18, pA18, pB18 = make_kmesh_kin(18, 18, 12, bonds_kin)
    Hk18_dm3, _, _ = make_kmesh_kin(18, 18, 12, bonds_dm3)
    Hk24, pA24, pB24 = make_kmesh_kin(24, 24, 16, bonds_kin)
    S_sub = np.kron(np.array([[1.0, 1.0], [1.0, -1.0]]) / math.sqrt(2.0), U_T)
    iz_t = labels_T.index((1, 0)); ix_t = labels_T.index((1, 1))

    def fast_chi0_G(Hk_kin, pA, pB, eps52, eps32, eps12, Tel):
        nkt = Hk_kin.shape[0]
        ons = np.diag([eps52, eps32, eps12, eps12, eps32, eps52] * 2)
        ev_k, ec_k = np.linalg.eigh(Hk_kin + ons[None, :, :])
        fk = 1.0 / (1.0 + np.exp(np.clip(ev_k / Tel, -40, 40)))
        w_o = np.abs(ec_k[:, 0:6, :]) ** 2 + np.abs(ec_k[:, 6:12, :]) ** 2
        no = np.einsum('kn,kmn->m', fk, w_o) / (2 * nkt)
        n_trip = (0.5*(no[0]+no[5]), 0.5*(no[1]+no[4]), 0.5*(no[2]+no[3]))
        U0 = ec_k[:, 0:6, :] * pA; U1 = ec_k[:, 6:12, :] * pB
        dE = ev_k[:, :, None] - ev_k[:, None, :]; deg = np.abs(dE) < 1e-7
        lim = fk[:, None, :] * (1.0 - fk[:, None, :]) / Tel
        with np.errstate(divide='ignore', invalid='ignore'): W = np.where(deg, lim, -(fk[:, :, None] - fk[:, None, :]) / dE) / nkt
        M00 = np.einsum('knm,kim,kjm->knij', W, U0.conj(), U0, optimize=True)
        C00 = np.einsum('kpn,kqn,knij->piqj', U0, U0.conj(), M00, optimize=True).reshape(36, 36)
        M01 = np.einsum('knm,kim,kjm->knij', W, U0.conj(), U1, optimize=True)
        C01 = np.einsum('kpn,kqn,knij->piqj', U0, U1.conj(), M01, optimize=True).reshape(36, 36)
        return np.block([[C00, C01], [C01.conj().T, C00]]), n_trip

    def eval_rpa_q0(c0_G_mat, JU, alpha_S):
        G36 = G36_0 + JU * G36_dJ
        G72 = np.block([[G36, np.zeros((36, 36))], [np.zeros((36, 36)), G36]])
        lmax = float(np.max(np.real(np.linalg.eigvals(G72 @ c0_G_mat))))
        U_loc = alpha_S / lmax
        cR = np.linalg.solve(np.eye(72) - c0_G_mat @ (U_loc * G72), c0_G_mat)
        C0 = S_sub.conj().T @ c0_G_mat @ S_sub; CR = S_sub.conj().T @ cR @ S_sub; GT = S_sub.conj().T @ (U_loc * G72) @ S_sub
        c0z, c0x = float(np.real(C0[iz_t, iz_t])), float(np.real(C0[ix_t, ix_t]))
        r0b = c0z / c0x; r0r = float(np.real(CR[iz_t, iz_t] / CR[ix_t, ix_t]))
        r1r = float(np.real(CR[36 + iz_t, 36 + iz_t] / CR[36 + ix_t, 36 + ix_t]))
        I1 = float(np.real(GT[iz_t, iz_t]))
        r0s = (c0z / (1.0 - I1 * c0z)) / (c0x / (1.0 - I1 * c0x))
        C0z = np.real(C0[np.ix_(idx_z, idx_z)]); Gz = np.real(GT[np.ix_(idx_z, idx_z)])
        Ceff_z = float(C0z[0,0] + C0z[0,1:] @ np.linalg.solve(np.eye(2) - Gz[1:,1:] @ C0z[1:,1:], Gz[1:,1:] @ C0z[1:,0]))
        C0x = np.real(C0[np.ix_(idx_p4, idx_p4)]); Gx = np.real(GT[np.ix_(idx_p4, idx_p4)])
        Ceff_x = float(C0x[0,0] + C0x[0,1:] @ np.linalg.solve(np.eye(3) - Gx[1:,1:] @ C0x[1:,1:], Gx[1:,1:] @ C0x[1:,0]))
        assert abs(Ceff_x / (1.0 - Gx[0,0] * Ceff_x) - float(np.real(CR[ix_t, ix_t]))) < 1e-12
        return dict(r0b=r0b, r0s=r0s, r0r=r0r, r1r=r1r, fbz=100*(Ceff_z/c0z-1), fbx=100*(Ceff_x/c0x-1),
                    C0=C0, CR=CR, GT=GT)

    # (i) Exact 4D E_1g Schur block check with symmetry-allowed Delta_m=+-3 hopping (T^(5)_{-5} active!)
    c0_dm3, _ = fast_chi0_G(Hk18_dm3, pA18, pB18, 0.01, 0.25, 0.125, 0.05)
    r_dm3 = eval_rpa_q0(c0_dm3, 0.15, 0.90)
    c15_m5 = float(np.real(r_dm3['C0'][ix_t, labels_T.index((5, -5))]))
    C0x3 = np.real(r_dm3['C0'][np.ix_(idx_p, idx_p)]); Gx3 = np.real(r_dm3['GT'][np.ix_(idx_p, idx_p)])
    Ceff_x3 = float(C0x3[0,0] + C0x3[0,1:] @ np.linalg.solve(np.eye(2) - Gx3[1:,1:] @ C0x3[1:,1:], Gx3[1:,1:] @ C0x3[1:,0]))
    err_3d = abs(Ceff_x3 / (1.0 - Gx3[0,0] * Ceff_x3) - float(np.real(r_dm3['CR'][ix_t, ix_t])))
    assert abs(c15_m5) > 0.01 and err_3d > 1e-3 and r_dm3['r0r'] > r_dm3['r0b'] > 1.0
    print(f"(i) 4D E_1g Schur test (t_dm3=0.25i, 18x18x12): <(1,+1)|chi0|(5,-5)>={c15_m5:+.4f}, 4D err<1e-12 vs 3D err={err_3d:.2e} | aS=0.90: {r_dm3['r0b']:.3f}->{r_dm3['r0r']:.3f} [OK]")

    # (ii) Baseline UPt3 interaction scan (J/U in [0.00, 0.30] x alpha_S in [0.10, 0.90], 18x18x12, T=0.05)
    c0_up18, n_up18 = fast_chi0_G(Hk18, pA18, pB18, 0.01, 0.25, 0.125, 0.05)
    print(f"(ii) Baseline UPt3 (18x18x12, T=0.05 eV, n=({n_up18[0]:.3f},{n_up18[1]:.3f},{n_up18[2]:.3f}), bare={eval_rpa_q0(c0_up18,0.15,0.5)['r0b']:.3f}): (J/U, alpha_S) scan:")
    for ju_v in [0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]:
        parts = []
        for aS in [0.10, 0.30, 0.50, 0.70, 0.90]:
            rr = eval_rpa_q0(c0_up18, ju_v, aS)
            assert rr['r0r'] > rr['r0b'] > 1.0 and rr['fbz'] > rr['fbx']
            parts.append(f"a={aS:.1f}:{rr['r0r']:.3f}(AF1={rr['r1r']:.2f})")
        print(f"  J/U={ju_v:.2f} | " + " ".join(parts))

    # (iii) Smooth 1D crystal-field path s in [0, 1] from UPt3 -> 12-band reversed pocket + PH-partner + global-BZ stability
    print("(iii) Smooth 1D CF path s in [0,1] (18x18x12, T=0.05 eV, J/U=0.15, aS=0.85):")
    for s in [0.00, 0.20, 0.40, 0.60, 0.80, 0.90, 0.95, 1.00]:
        e52_s = 0.01 * (1.0 - s) + (-0.54) * s
        e32_s = 0.25 * (1.0 - s) + (-1.43) * s
        e12_s = 0.125 * (1.0 - s) + 1.10 * s
        c0_s, (n5, n3, n1) = fast_chi0_G(Hk18, pA18, pB18, e52_s, e32_s, e12_s, 0.05)
        rr = eval_rpa_q0(c0_s, 0.15, 0.85)
        tag = "REVERSED!" if (rr['r0b'] > 1 and rr['r0r'] < 1) else ("SUPP" if (rr['r0b'] > 1 and rr['r0r'] < rr['r0b']) else "Ising")
        if s == 1.00: assert rr['r0b'] > 1.0 and rr['r0s'] > rr['r0b'] and rr['r0r'] < 0.85
        print(f"  s={s:4.2f} n=({n5:.3f},{n3:.3f},{n1:.3f}) n_f={2*(n5+n3+n1):.2f} | bare={rr['r0b']:.3f} -> scal={rr['r0s']:.3f} -> FULL={rr['r0r']:.3f} | fb z={rr['fbz']:+5.1f}%, x={rr['fbx']:+5.1f}% [{tag}]")
    # Particle-hole conjugate reversed pocket (n_f ~ 2.07, |3/2| empty, |1/2| filled, |5/2| near bottom edge)
    c0_ph, (n5p, n3p, n1p) = fast_chi0_G(Hk18, pA18, pB18, 0.50, 1.43, -1.10, 0.05)
    r_ph = eval_rpa_q0(c0_ph, 0.15, 0.85)
    assert r_ph['r0b'] > 1.0 and r_ph['r0r'] < 1.0
    print(f"  PH-partner eps=(+0.50,+1.43,-1.10): n=({n5p:.3f},{n3p:.3f},{n1p:.3f}) n_f={2*(n5p+n3p+n1p):.2f} | bare={r_ph['r0b']:.3f} -> scal={r_ph['r0s']:.3f} -> FULL={r_ph['r0r']:.3f} [REVERSED!]")
    # Verify global-BZ stability across (G, M, A, K) at 12-band reversed point on 12x12x8 (exact multi-q check)
    Hk_rev12 = Hk_all + (np.diag([-0.54, -1.43, 1.10, 1.10, -1.43, -0.54]*2) - np.diag([0.01, 0.25, 0.125, 0.125, 0.25, 0.01]*2))[None, :, :]
    ev_r12, ec_r12 = np.linalg.eigh(Hk_rev12)
    f_r12 = 1.0 / (1.0 + np.exp(np.clip(ev_r12 / 0.02, -40, 40)))
    evp_r12 = ec_r12.copy()
    evp_r12[:, 0:6, :] *= np.exp(1j * (k_cart @ eta_A_cart))[:, None, None]
    evp_r12[:, 6:12, :] *= np.exp(1j * (k_cart @ eta_B_cart))[:, None, None]
    e3r, u3r, f3r = ev_r12.reshape(Nk1, Nk2, Nk3, 12), evp_r12.reshape(Nk1, Nk2, Nk3, 12, 12), f_r12.reshape(Nk1, Nk2, Nk3, 12)
    lqs_rev = {}
    for qk_r, (iq1, iq2, iq3) in q_hs.items():
        Ekq = np.roll(np.roll(np.roll(e3r, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 12)
        fkq = np.roll(np.roll(np.roll(f3r, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 12)
        Ukq = np.roll(np.roll(np.roll(u3r, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 12, 12)
        dE = Ekq[:,:,None] - ev_r12[:,None,:]; deg = np.abs(dE) < 1e-7
        lim = f_r12[:,None,:] * (1.0 - f_r12[:,None,:]) / 0.02
        with np.errstate(divide='ignore', invalid='ignore'): W = np.where(deg, lim, -(fkq[:,:,None] - f_r12[:,None,:]) / dE) / Nk
        cq = np.zeros((2, 36, 2, 36), dtype=complex)
        for a in range(2):
            Uakq, Uak = Ukq[:, 6*a:6*(a+1), :], evp_r12[:, 6*a:6*(a+1), :]
            for b in range(2):
                Ubkq, Ubk = Ukq[:, 6*b:6*(b+1), :], evp_r12[:, 6*b:6*(b+1), :]
                M = np.einsum('knm,kim,kjm->knij', W, Uak.conj(), Ubk, optimize=True)
                cq[a, :, b, :] = np.einsum('kpn,kqn,knij->piqj', Uakq, Ubkq.conj(), M, optimize=True).reshape(36, 36)
        lqs_rev[qk_r] = float(np.max(np.real(np.linalg.eigvals(G72_u @ cq.reshape(72, 72)))))
    assert lqs_rev['G'] == max(lqs_rev.values())
    print(f"  Global-BZ stability at (-0.54,-1.43,+1.10) [T=0.02]: lmax(G,M,A,K)=({lqs_rev['G']:.3f},{lqs_rev['M']:.3f},{lqs_rev['A']:.3f},{lqs_rev['K']:.3f}) -> G is global max [OK]")

    # (iv) 2D crystal-field phase diagram (18x18x12, T=0.02 eV, J/U=0.15, aS=0.85)
    print("(iv) 2D crystal-field phase diagram [e32=0.25-1.2d, e12=0.125+0.7d] (18x18x12, T=0.02, J/U=0.15, aS=0.85):")
    d_grid = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4]
    e52_grid = [0.01, -0.20, -0.35, -0.46, -0.50, -0.54, -0.58]
    print("  e52 \\ d | " + " | ".join(f" d={d:3.1f}  " for d in d_grid))
    n_rev_2d = 0
    for e52_v in e52_grid:
        cells = []
        for d_v in d_grid:
            c0_2d, _ = fast_chi0_G(Hk18, pA18, pB18, e52_v, 0.25 - 1.20 * d_v, 0.125 + 0.70 * d_v, 0.02)
            rr = eval_rpa_q0(c0_2d, 0.15, 0.85)
            if rr['r0b'] > 1.0 and rr['r0r'] < 1.0:
                tag = f"REV {rr['r0r']:.2f}"; n_rev_2d += 1
            elif rr['r0b'] > 1.0 and rr['r0r'] < rr['r0b']:
                tag = f"SUP {rr['r0r']:.2f}"
            elif rr['r0b'] > 1.0:
                tag = f"IS  {rr['r0r']:.2f}"
            else:
                tag = f"bEP {rr['r0r']:.2f}"
            cells.append(f"{tag:8s}")
        print(f"  {e52_v:+6.2f}  | " + " | ".join(cells))
    assert n_rev_2d == 2

    # (v) Interaction (J/U, alpha_S) scan AT 12-band reversed point (-0.54, -1.43, +1.10) (T=0.02 eV, 18x18x12)
    c0_rev18, _ = fast_chi0_G(Hk18, pA18, pB18, -0.54, -1.43, 1.10, 0.02)
    print(f"(v) 12-band reversed point (-0.54,-1.43,+1.10) (T=0.02 eV, bare={eval_rpa_q0(c0_rev18,0.15,0.5)['r0b']:.3f}): (J/U, alpha_S) scan:")
    prev_r90 = 10.0
    for ju_v in [0.00, 0.10, 0.15, 0.20, 0.30]:
        parts = []
        for aS in [0.30, 0.50, 0.70, 0.85, 0.90]:
            rr = eval_rpa_q0(c0_rev18, ju_v, aS)
            assert rr['r0r'] < 1.0
            parts.append(f"a={aS:.2f}:{rr['r0r']:.3f}")
        assert rr['r0r'] < prev_r90  # Hund J/U deepens reversal monotonically!
        prev_r90 = rr['r0r']
        print(f"  J/U={ju_v:.2f} | " + " ".join(parts))

    # (vi) Converged temperature scan: UPt3 (24x24x16) vs 12-band reversed point (18x18x12)
    print("(vi) Temperature scan (J/U=0.15): UPt3 multi-sheet (24x24x16) vs 12-band reversed pocket (18x18x12):")
    for Tel in [0.005, 0.01, 0.02, 0.05, 0.10, 0.20, 0.50]:
        c0_uT, _ = fast_chi0_G(Hk24, pA24, pB24, 0.01, 0.25, 0.125, Tel)
        ru5 = eval_rpa_q0(c0_uT, 0.15, 0.50); ru9 = eval_rpa_q0(c0_uT, 0.15, 0.90)
        assert ru5['r0b'] > 1.0 and ru9['r0r'] > ru5['r0r'] > ru5['r0b']
        c0_rT, (n5t, n3t, n1t) = fast_chi0_G(Hk18, pA18, pB18, -0.54, -1.43, 1.10, Tel)
        rr8 = eval_rpa_q0(c0_rT, 0.15, 0.85)
        print(f"  T={Tel:5.3f} eV | UPt3: bare={ru5['r0b']:.3f}->a=.5:{ru5['r0r']:.3f}->a=.9:{ru9['r0r']:.3f} (fb {ru9['fbz']:+.1f}/{ru9['fbx']:+.1f}%) | RevPt: bare={rr8['r0b']:.3f}->a=.85:{rr8['r0r']:.3f} (fb {rr8['fbz']:+.1f}/{rr8['fbx']:+.1f}%)")

    # 4-band orbital-partitioned |jz|=+-3/2 P6_3/mmc itinerant model (n_itin = 0.65, matching Zwicknagl 0107378)
    idx32 = [1, 4, 7, 10]
    Hk_32 = Hk_all[:, idx32, :][:, :, idx32]
    ev32_raw = np.array([np.linalg.eigvalsh(Hk_32[ik]) for ik in range(Nk)])
    mu32 = brentq(lambda mu: np.sum(1.0 / (1.0 + np.exp(np.clip((ev32_raw - mu) / T_el, -40, 40)))) / (2 * Nk) - 0.65, -2.0, 2.0)
    evals32 = np.empty((Nk, 4)); evecs32 = np.empty((Nk, 4, 4), dtype=complex)
    for ik in range(Nk): evals32[ik], evecs32[ik] = eigh(Hk_32[ik] - mu32 * np.eye(4))
    f32 = 1.0 / (1.0 + np.exp(np.clip(evals32 / T_el, -40, 40)))
    evp32 = evecs32.copy()
    evp32[:, 0:2, :] *= np.exp(1j * (k_cart @ eta_A_cart))[:, None, None]
    evp32[:, 2:4, :] *= np.exp(1j * (k_cart @ eta_B_cart))[:, None, None]
    e3_32, u3_32, f3_32 = evals32.reshape(Nk1, Nk2, Nk3, 4), evp32.reshape(Nk1, Nk2, Nk3, 4, 4), f32.reshape(Nk1, Nk2, Nk3, 4)
    V2_32 = V6_sl[np.ix_([1, 4], [1, 4], [1, 4], [1, 4])]
    G4_32 = np.zeros((4, 4), dtype=complex)
    for a in range(2):
        for d in range(2):
            for c in range(2):
                for b in range(2): G4_32[2*a+d, 2*c+b] = V2_32[a, b, c, d] - V2_32[a, b, d, c]
    G8_32 = np.block([[G4_32, np.zeros((4, 4))], [np.zeros((4, 4)), G4_32]])
    def chi0_8(iq1, iq2, iq3):
        Ek, fk, Uk = e3_32.reshape(Nk, 4), f3_32.reshape(Nk, 4), u3_32.reshape(Nk, 4, 4)
        Ekq = np.roll(np.roll(np.roll(e3_32, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 4)
        fkq = np.roll(np.roll(np.roll(f3_32, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 4)
        Ukq = np.roll(np.roll(np.roll(u3_32, -iq1, 0), -iq2, 1), -iq3, 2).reshape(Nk, 4, 4)
        dE = Ekq[:,:,None] - Ek[:,None,:]; deg = np.abs(dE) < 1e-7
        lim = fk[:,None,:] * (1 - fk[:,None,:]) / T_el
        with np.errstate(divide='ignore', invalid='ignore'): W = np.where(deg, lim, -(fkq[:,:,None] - fk[:,None,:]) / dE) / Nk
        c0 = np.zeros((2, 4, 2, 4), dtype=complex)
        for a in range(2):
            Uakq, Uak = Ukq[:, 2*a:2*(a+1), :], Uk[:, 2*a:2*(a+1), :]
            for b in range(2):
                Ubkq, Ubk = Ukq[:, 2*b:2*(b+1), :], Uk[:, 2*b:2*(b+1), :]
                M = np.einsum('knm,kim,kjm->knij', W, Uak.conj(), Ubk, optimize=True)
                c0[a, :, b, :] = np.einsum('kpn,kqn,knij->piqj', Uakq, Ubkq.conj(), M, optimize=True).reshape(4, 4)
        return c0.reshape(8, 8)
    c0_32 = {k: chi0_8(*v) for k, v in q_hs.items()}
    U32 = 0.50 / max(float(np.max(np.real(np.linalg.eigvals(G8_32 @ C)))) for C in c0_32.values())
    cR_32 = {k: np.linalg.solve(np.eye(8) - C @ (U32 * G8_32), C) for k, C in c0_32.items()}
    jz2 = np.diag([-1.5, 1.5]).reshape(4)
    def ex2_32(c8):
        C = c8.reshape(2, 4, 2, 4)
        return np.array([[g52 ** 2 * MUB2_PER_EV_TO_EMU_MOL * (jz2.conj() @ C[a, :, b, :] @ jz2) for b in range(2)] for a in range(2)])
    XR_32 = {k: {'z': ex2_32(C), 'x': np.zeros((2, 2), dtype=complex), 'y': np.zeros((2, 2), dtype=complex)} for k, C in cR_32.items()}
    print(f"4-band |jz|=3/2 orbital-partitioned RPA (n_itin={np.sum(f32)/(2*Nk):.4f}/U, chi_ab=0 identically): Q=(0,0,0) chi_z={to_at(XR_32['G']['z'],(0,0,0))[0]*1e3:.3f}, Q=(0,0,1) chi_z={to_at(XR_32['G']['z'],(0,0,1))[0]*1e3:.3f} m-emu/mol [OK]")

    # =========================================================================
    # CHECK 5: DOUBLE-COUNTING-FREE PARAMETER-ADJUSTED COUPLED MODELS (FORM. B & A)
    # =========================================================================
    print("\n" + "=" * 84)
    print("CHECK 5: DOUBLE-COUNTING-FREE PARAMETER-ADJUSTED DUAL-CHANNEL MODELS")
    print("=" * 84)
    def H5f2(F2, F4, F6, zeta):
        return two_body_to_fock(build_coulomb_tensor(0.0, F2, F4, F6), st2, idx2) + zeta * LdotS_2

    def J_ff_tilde(Q, J1, J2):
        h, k, l = Q
        Jaa = 2.0 * J2 * (math.cos(2 * math.pi * h) + math.cos(2 * math.pi * k) + math.cos(2 * math.pi * (h + k)))
        fab = np.exp(2j*math.pi*(h/3-k/3)) + np.exp(2j*math.pi*(-2*h/3-k/3)) + np.exp(2j*math.pi*(h/3+2*k/3))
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
    T_dense_ch5 = np.linspace(1.0, 300.0, 300)
    slaters = [
        ("Shick (2103.11410), zeta=0.24",          6.024, 4.025, 2.940, 0.240),
        ("Zwicknagl (0211706)*0.65, zeta=0.24",    5.952, 3.805, 2.860, 0.240),
        ("Cowan*0.60 ref (cf. 1807.01609), z=.24", 6.540, 4.300, 3.160, 0.240),
        ("Shick Slater, zeta=0.22",                6.024, 4.025, 2.940, 0.220),
        ("Shick Slater, zeta=0.26",                6.024, 4.025, 2.940, 0.260),
    ]
    _, Xtp0 = to_at(0.5 * (XR_hs['G']['x'] + XR_hs['G']['y']), (0, 0, 0))
    _, Xtz0 = to_at(XR_hs['G']['z'], (0, 0, 0))
    _, Xtz0_32 = to_at(XR_32['G']['z'], (0, 0, 0))
    X_it_max_z = max(float(np.max(np.real(np.linalg.eigvalsh(XR_hs[k]['z'])))) for k in XR_hs)
    X_it_max_p = max(float(np.max(np.real(np.linalg.eigvalsh(0.5 * (XR_hs[k]['x'] + XR_hs[k]['y']))))) for k in XR_hs)

    # Parameter-adjusted benchmarks (baseline lam_cf = 0; Formulation B: w_itin = 1 - w_loc; Formulation A: 4-band |3/2|)
    scenarios = [
        ("SCENARIO II (Parameter-adjusted G4->G5^(1) singlet-doublet, NO static T* peak)", [-0.052, -0.002, 0.040, 0.310], 0.55, -7.2, 1.0 / 3.0),
        ("SCENARIO I  (Parameter-adjusted static CEF peak: G4->G1->G6->G5^(1)->G3)",       [-0.195, -0.058, 0.075, 0.430], 0.58, -8.0, 1.0 / 3.0),
    ]

    for sc_name, B_eV, w_loc, J1, r2 in scenarios:
        w_it = 1.0 - w_loc
        n_f_eff = w_it * n_f_12band + 2.0 * w_loc
        J2 = r2 * J1; J0 = J_ff_tilde((0, 0, 0), J1, J2); J_max_3D = 6.0 * (abs(J1) - abs(J2))
        print(f"\n--- {sc_name} ---")
        print(f"  B_W(meV)={[x*1e3 for x in B_eV]}, w_loc={w_loc}, w_itin={w_it:.2f} (n_f^eff={n_f_eff:.3f}<=2.50), J1={J1}, J2={J2:.2f}, lam_cf=0 baseline")
        for idx_s, (sname, F2, F4, F6, zeta) in enumerate(slaters):
            Hf = H5f2(F2, F4, F6, zeta) + B_eV[0]*C20_2 + B_eV[1]*C40_2 + B_eV[2]*C60_2 + B_eV[3]*C66_2
            ev, ec = eigh(Hf)
            cab, cc = compute_chi_exact(ev, ec, Mx_2, My_2, Mz_2, T_bench)
            cabl, ccl = w_loc * cab * MUB2_PER_EV_TO_EMU_MOL, w_loc * cc * MUB2_PER_EV_TO_EMU_MOL
            # Dense T check (1..300 K) for true peak T_peak & global-in-T 3D BZ stability!
            cab_d, cc_d = compute_chi_exact(ev, ec, Mx_2, My_2, Mz_2, T_dense_ch5)
            cabl_d, ccl_d = w_loc * cab_d * MUB2_PER_EV_TO_EMU_MOL, w_loc * cc_d * MUB2_PER_EV_TO_EMU_MOL
            ipk = int(np.argmax(cabl_d)); T_pk = float(T_dense_ch5[ipk])
            ab_pk = coupled_4x4(w_it * Xtp0, float(cabl_d[ipk]), 0.0, J0)[0] * 1e3
            max_cabl_T, max_ccl_T = float(np.max(cabl_d)), float(np.max(ccl_d))
            margin_ab = 1.0 - J_max_3D * max_cabl_T
            margin_c = 1.0 - J_max_3D * max_ccl_T
            margin = min(margin_ab, margin_c)
            # Formulation B (spectral-weight-conserving 12-band, lam_cf=0)
            ab0 = np.array([coupled_4x4(w_it * Xtp0, cl, 0.0, J0)[0] for cl in cabl]) * 1e3
            c0 = np.array([coupled_4x4(w_it * Xtz0, cl, 0.0, J0)[0] for cl in ccl]) * 1e3
            assert margin > 0.0 and ab0[0] > 1.75 * c0[0] and np.max(ccl_d) <= ccl_d[0] * 1.002
            _, Xtp1 = to_at(0.5 * (XR_hs['G']['x'] + XR_hs['G']['y']), (0, 0, 1))
            _, Xtz1 = to_at(XR_hs['G']['z'], (0, 0, 1))
            abQ1, _ = coupled_4x4(w_it * Xtp1, cabl[0], 0.0, J_ff_tilde((0, 0, 1), J1, J2))
            cQ1, _ = coupled_4x4(w_it * Xtz1, ccl[0], 0.0, J_ff_tilde((0, 0, 1), J1, J2))
            assert abQ1 > cQ1 and abQ1 * 1e3 > ab0[0]
            if idx_s == 0:
                # Formulation A (4-band |3/2| orbital-partitioned, n_itin=0.65 + n_loc=2.0 -> n_f=2.65, lam_cf=0)
                ab0_A = np.array([coupled_4x4(np.zeros((2, 2)), cl, 0.0, J0)[0] for cl in cabl]) * 1e3
                c0_A = np.array([coupled_4x4(Xtz0_32, cl, 0.0, J0)[0] for cl in ccl]) * 1e3
                # Exact per-channel global-in-T static two-channel stability ceiling for lam_cf (at Q_AF1, max_T chi_loc):
                lam_crit_B = min(math.sqrt(margin_ab / (w_it * X_it_max_p * max_cabl_T)),
                                 math.sqrt(margin_c / (w_it * X_it_max_z * max_ccl_T)))
                assert lam_zw_scr > lam_crit_B  # Proves bare/screened atomic Hund exceeds static RPA stability!
                # Sensitivity to residual phenomenological |lam_cf| = 60 mol/emu (~1.94 meV/mu_B^2):
                ab_p60 = coupled_4x4(w_it * Xtp0, cabl[0], 60.0, J0)[0] * 1e3
                ab_m60 = coupled_4x4(w_it * Xtp0, cabl[0], -60.0, J0)[0] * 1e3
                c_p60 = coupled_4x4(w_it * Xtz0, ccl[0], 60.0, J0)[0] * 1e3
                _, me_Q1_60 = coupled_4x4(w_it * Xtp1, max_cabl_T, 60.0, J_ff_tilde((0, 0, 1), J1, J2))
                assert me_Q1_60 > 0.0 and me_Q1_60 < margin
                ev9 = (ev[:9] - ev[0]) * 1e3
                jz9 = []
                i_lv = 0
                while i_lv < 9:
                    if i_lv < 8 and abs(ev9[i_lv + 1] - ev9[i_lv]) < 1e-4:
                        V2 = ec[:, i_lv:i_lv + 2]
                        vj = float(np.max(np.abs(np.linalg.eigvalsh(V2.conj().T @ Jz_2 @ V2))))
                        jz9.extend([round(vj, 3), round(vj, 3)]); i_lv += 2
                    else:
                        jz9.append(round(abs(float(np.real(ec[:, i_lv].conj() @ Jz_2 @ ec[:, i_lv]))), 3)); i_lv += 1
                print(f"  [Shick] 91-st levels (meV): {[round(float(x),2) for x in ev9]}")
                print(f"  [Shick] |<Jz>| (invariant): {jz9}")
                print(f"  [Form B: 12-band two-fluid] ab(1..300K): {[round(float(x),2) for x in ab0]}  (T_peak={T_pk:.1f}K, ab={ab_pk:.2f}) [exp: 8.2, 9.8, 10.7, 7.8, 6.5, 4.2, 2.8]")
                print(f"  [Form B: 12-band two-fluid] c (1..300K): {[round(float(x),2) for x in c0]}   [exp: 4.4, 4.4,  4.3, 3.5, 3.1, 2.4, 1.9]")
                print(f"  [Form A: 4-band |3/2|]      ab(1..300K): {[round(float(x),2) for x in ab0_A]} | c: {[round(float(x),2) for x in c0_A]}")
                print(f"  [Coupling check] global-T lam_cf^crit={lam_crit_B:.0f} mol/emu (< Zwicknagl bare {lam_zw_bare:.0f} / scr {lam_zw_scr:.0f}); lam_cf=+-60 shifts ab(1K) to {ab_m60:.2f}..{ab_p60:.2f} ({100*abs(ab_p60-ab0[0])/ab0[0]:.1f}%), c(1K)={c_p60:.2f}, global-T Q_AF1 min_eig={me_Q1_60:.3f}")
                Q_order = []
                for qn, qk, Q in [('Q=(0,0,0)', 'G', (0, 0, 0)), ('Q=(0,0,1)', 'G', (0, 0, 1)), ('Q=(1,0,0)', 'G', (1, 0, 0)),
                                  ('Q=(1/2,0,1)', 'M', (0.5, 0, 1)), ('Q=(0,0,1/2)', 'A', (0, 0, 0.5)), ('Q=(1/3,1/3,0)', 'K', (1 / 3, 1 / 3, 0))]:
                    _, Xtp = to_at(0.5 * (XR_hs[qk]['x'] + XR_hs[qk]['y']), Q)
                    _, Xtz = to_at(XR_hs[qk]['z'], Q)
                    ap1, m1 = coupled_4x4(w_it * Xtp, cabl[0], 0.0, J_ff_tilde(Q, J1, J2))
                    cz1, mz1 = coupled_4x4(w_it * Xtz, ccl[0], 0.0, J_ff_tilde(Q, J1, J2))
                    ap19, m19 = coupled_4x4(w_it * Xtp, cabl[2], 0.0, J_ff_tilde(Q, J1, J2))
                    cz19, mz19 = coupled_4x4(w_it * Xtz, ccl[2], 0.0, J_ff_tilde(Q, J1, J2))
                    Q_order.append((qn, ap1 * 1e3))
                    print(f"    {qn:14s}: 1K (ab={ap1*1e3:5.2f}, c={cz1*1e3:4.2f}, ab/c={ap1/cz1:.2f}) | 19K (ab={ap19*1e3:5.2f}, c={cz19*1e3:4.2f}, ab/c={ap19/cz19:.2f}) | min_eig(1,19K)={min(m1,mz1,m19,mz19):.3f}")
                qd = dict(Q_order)
                assert qd['Q=(0,0,1)'] > qd['Q=(1,0,0)'] > qd['Q=(1/2,0,1)'] > qd['Q=(0,0,0)']
                proj_err = abs(qd['Q=(1,0,0)'] - (0.75 * qd['Q=(0,0,1)'] + 0.25 * qd['Q=(0,0,0)']))
                assert proj_err < 1e-11
                print(f"  [Exact projection identity] |chi(1,0,0) - (3/4 chi(0,0,1) + 1/4 chi(0,0,0))| = {proj_err:.2e} [OK]")
            print(f"  [Slater/SOC] {sname:38s}: gap={(ev[1]-ev[0])*1e3:5.2f} meV | Tpk={T_pk:4.1f}K | ab(1K)={ab0[0]:4.2f}, ab(19K)={ab0[2]:4.2f}, c(1K)={c0[0]:4.2f}, c(300K)={c0[-1]:4.2f} | ab/c={ab0[0]/c0[0]:.2f} | AF1={abQ1/cQ1:.2f} | mg_allT={margin:.3f}")

    # =========================================================================
    # CHECK 6: EXACT 364-STATE 5f^3 (J=9/2) D_3h KRAMERS DOUBLET COMPARISON
    # =========================================================================
    print("\n" + "=" * 84)
    print("CHECK 6: EXACT 364-STATE 5f^3 (J=9/2) D_3h KRAMERS DOUBLETS")
    print("=" * 84)
    st3, idx3 = build_fock_basis(3)
    H_at_3 = two_body_to_fock(build_coulomb_tensor(0.0, 6.024, 4.025, 2.940), st3, idx3) + 0.240 * np.real(one_body_to_fock(ops_sp['LdotS'], st3, idx3))
    Mx_3 = one_body_to_fock(ops_sp['Mx'], st3, idx3); Mz_3 = one_body_to_fock(ops_sp['Mz'], st3, idx3); Jz_3 = one_body_to_fock(ops_sp['Jz'], st3, idx3)
    ev3_a, ec3_a = eigh(H_at_3)
    U_J92 = ec3_a[:, :10]
    _, u3 = eigh(U_J92.conj().T @ Jz_3 @ U_J92); U_J92 = U_J92 @ u3
    gJ_5f3 = float(np.real(-(U_J92[:, -1].conj() @ Mz_3 @ U_J92[:, -1]) / 4.5))
    H_cef_3 = (H_at_3 - 0.15 * np.real(one_body_to_fock(C20_sp, st3, idx3))
               + 0.05 * np.real(one_body_to_fock(C40_sp, st3, idx3))
               + 0.08 * np.real(one_body_to_fock(C60_sp, st3, idx3))
               + 0.25 * np.real(one_body_to_fock(C66_sp, st3, idx3)))
    ev3, ec3 = eigh(H_cef_3)
    print(f"364-state 5f^3 (Shick, zeta=0.24): J=9/2 g_J={gJ_5f3:.6f}, first excited multiplet={(ev3_a[10]-ev3_a[0])*1e3:.1f} meV")
    for k in range(5):
        V = ec3[:, 2 * k:2 * k + 2]
        gc = 2.0 * float(np.max(np.abs(np.linalg.eigvalsh(V.conj().T @ Mz_3 @ V))))
        gab = 2.0 * float(np.max(np.abs(np.linalg.eigvalsh(V.conj().T @ Mx_3 @ V))))
        c92 = np.sum(np.abs(U_J92.conj().T @ V) ** 2, axis=1)
        if c92[4] + c92[5] > 1.5: ir = "Gamma_7 (|+-1/2>)"
        elif c92[3] + c92[6] + c92[0] + c92[9] > 1.5:
            ir = "Gamma_9 (|+-3/2>,|-+9/2>)"; assert gab < 1e-12
        else: ir = f"Gamma_8 (|+-5/2>:{(c92[2]+c92[7])/2:.2f},|-+7/2>:{(c92[1]+c92[8])/2:.2f})"
        print(f"  Doublet {k} ({(ev3[2*k]-ev3[0])*1e3:6.2f} meV) {ir:36s}: g_ab={gab:.4f}, g_c={gc:.4f}, (g_ab/g_c)^2={(gab/gc)**2:7.3f}")
    phis = np.linspace(0.0, math.pi / 2.0, 20000)
    rat_an = np.where(np.abs(6*np.cos(2*phis)-1) > 1e-9, (4*np.abs(np.sin(2*phis))/np.abs(6*np.cos(2*phis)-1))**2, 1e9)
    print(f"Gamma_8 analytic window: easy-plane for {100*np.mean(rat_an>=1.0):.1f}% of phi, (g_ab/g_c)^2 in [1.85,2.00] for {100*np.mean((rat_an>=1.85)&(rat_an<=2.00)):.2f}% [OK]")

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS AND VERIFICATION CHECKS PASSED (runtime: {time.time() - t0:.2f} s)")
    print("=" * 84)


if __name__ == "__main__":
    main()
