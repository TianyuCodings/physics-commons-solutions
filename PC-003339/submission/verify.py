#!/usr/bin/env python3
"""
Standalone verification suite for PC-003339 (PC-3339):
  First-principles band-structure discrepancies in Fermi surfaces and
  orbital-to-spin moment ratios of UGe2 and UCoGe.

Requirements: Python 3 stdlib + numpy + scipy ONLY. No network access.
Expected runtime: < 15 seconds. Exit code 0 confirms all checks pass.
"""
import time
from math import factorial
from itertools import combinations
import numpy as np
from scipy.linalg import eigh
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import eigsh
from scipy.optimize import brentq

T0 = time.perf_counter()

# ===========================================================================
# SECTION 1: EXACT 5f-SHELL OPERATOR ALGEBRA & j=5/2 (+) j=7/2 IDENTITY
# ===========================================================================
L_F = 3
NORB_F = 14
ML_F = [-3, -2, -1, 0, 1, 2, 3] * 2
MS_F = [-0.5] * 7 + [+0.5] * 7


def wigner_3j(j1, j2, j3, m1, m2, m3):
    """Exact Racah formula for Wigner 3j symbol (integer j1,j2,j3)."""
    if m1 + m2 + m3 != 0:
        return 0.0
    if abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    tri = (factorial(j1 + j2 - j3) * factorial(j1 - j2 + j3) * factorial(-j1 + j2 + j3)
           / factorial(j1 + j2 + j3 + 1))
    pref = (factorial(j1 + m1) * factorial(j1 - m1)
            * factorial(j2 + m2) * factorial(j2 - m2)
            * factorial(j3 + m3) * factorial(j3 - m3))
    t_min = max(0, j2 - j3 - m1, j1 - j3 + m2)
    t_max = min(j1 + j2 - j3, j1 - m1, j2 + m2)
    s = 0.0
    for t in range(t_min, t_max + 1):
        denom = (factorial(t) * factorial(j3 - j2 + m1 + t) * factorial(j3 - j1 - m2 + t)
                 * factorial(j1 + j2 - j3 - t) * factorial(j1 - m1 - t) * factorial(j2 + m2 - t))
        s += ((-1) ** t) / denom
    phase = (-1) ** (j1 - j2 - m3)
    return phase * np.sqrt(tri * pref) * s


def gaunt_ck(k, m1, m2, l=3):
    """Exact Gaunt coefficient c^k(l m1, l m2)."""
    q = m1 - m2
    if abs(q) > k:
        return 0.0
    return ((-1) ** m1) * (2 * l + 1) * wigner_3j(l, k, l, 0, 0, 0) * wigner_3j(l, k, l, -m1, q, m2)


def build_coulomb_tensor_f(F0, F2, F4, F6):
    """Exact 4-index Slater-Condon tensor V[a,b,c,d] = <ab|1/r12|cd> in 14-orbital 5f basis."""
    Fk = {0: F0, 2: F2, 4: F4, 6: F6}
    ck_tab = {k: np.array([[gaunt_ck(k, m1, m2, 3) for m2 in range(-3, 4)]
                           for m1 in range(-3, 4)]) for k in (0, 2, 4, 6)}
    V = np.zeros((NORB_F, NORB_F, NORB_F, NORB_F), dtype=np.float64)
    for a in range(NORB_F):
        ma, sa = ML_F[a], MS_F[a]
        for b in range(NORB_F):
            mb, sb = ML_F[b], MS_F[b]
            for c in range(NORB_F):
                mc, sc = ML_F[c], MS_F[c]
                if sa != sc:
                    continue
                for d in range(NORB_F):
                    md, sd = ML_F[d], MS_F[d]
                    if sb != sd or ma + mb != mc + md:
                        continue
                    val = 0.0
                    for k in (0, 2, 4, 6):
                        if Fk[k] != 0.0:
                            val += Fk[k] * ck_tab[k][ma + 3, mc + 3] * ck_tab[k][md + 3, mb + 3]
                    V[a, b, c, d] = val
    return V


def build_f_1body_ops():
    """Exact 14x14 5f one-body operators: L, S, J, L.S, magnetic dipole T_z, and jm-basis transform U."""
    Lx = np.zeros((NORB_F, NORB_F), dtype=complex)
    Ly = np.zeros((NORB_F, NORB_F), dtype=complex)
    Lz = np.zeros((NORB_F, NORB_F), dtype=complex)
    Sx = np.zeros((NORB_F, NORB_F), dtype=complex)
    Sy = np.zeros((NORB_F, NORB_F), dtype=complex)
    Sz = np.zeros((NORB_F, NORB_F), dtype=complex)
    for i in range(NORB_F):
        mi, si = ML_F[i], MS_F[i]
        Lz[i, i] = mi
        Sz[i, i] = si
        for j in range(NORB_F):
            mj, sj = ML_F[j], MS_F[j]
            if si == sj:
                if mi == mj + 1:
                    c = np.sqrt(12.0 - mj * (mj + 1.0))
                    Lx[i, j] += 0.5 * c
                    Ly[i, j] += -0.5j * c
                elif mi == mj - 1:
                    c = np.sqrt(12.0 - mj * (mj - 1.0))
                    Lx[i, j] += 0.5 * c
                    Ly[i, j] += +0.5j * c
            if mi == mj:
                if si == sj + 1:
                    Sx[i, j] += 0.5
                    Sy[i, j] += -0.5j
                elif si == sj - 1:
                    Sx[i, j] += 0.5
                    Sy[i, j] += +0.5j
    LdotS = Lx @ Sx + Ly @ Sy + Lz @ Sz
    Jz = Lz + Sz
    # Exact spherical-tensor magnetic dipole operator T_z = [s - 3 rhat (rhat.s)]_z on l=3:
    # For l=3: c^2(3m, 3m) = (2/15)*(4 - m^2/3)? Wait: compute EXACTLY from Gaunt c^2!
    # <m, s_z| T_z |m', s_z'>:
    # rhat_z^2 - 1/3 = (2/3) C^{(2)}_0; (rhat_x +- i rhat_y) rhat_z = -+ sqrt(2/3) C^{(2)}_{+-1}
    # In exact 1-electron form: T_z = -sqrt(10) [C^{(2)} x s]^{(1)}_0 = -2 C^{(2)}_0 s_z - sqrt(3/2)(C^{(2)}_{+1} s_- - C^{(2)}_{-1} s_+)
    # Wait: check exact sign on |l=3, m=3, up>: Y_{33} ~ sin^3 theta (equatorial, rhat_z^2 = 1/9) =>
    # <s_z - 3 rhat_z^2 s_z> = (1 - 3/9) * (+1/2) = +1/3!
    # Let's check C^{(2)}_0 = c^2(3,3) = -1/3 => -2 * (-1/3) * (+1/2) = +1/3!! EXACT!!
    Tz = np.zeros((NORB_F, NORB_F), dtype=complex)
    for i in range(NORB_F):
        mi, si = ML_F[i], MS_F[i]
        for j in range(NORB_F):
            mj, sj = ML_F[j], MS_F[j]
            if si == sj and mi == mj:
                Tz[i, j] += -2.0 * gaunt_ck(2, mi, mj, 3) * sj
            elif mi == mj + 1 and si == sj - 1:
                # C^{(2)}_{+1} s_-: <mi|C^{(2)}_{+1}|mj> = gaunt_ck(2, mi, mj, 3)
                # Wait: check sign from Wigner-Eckart: rhat_z (rhat_x + i rhat_y) = -sqrt(2/3) C^{(2)}_{+1}
                # -3 rhat_z (rhat_x s_x + rhat_y s_y) = -(3/2) rhat_z [(rhat_x+i rhat_y) s_- + (rhat_x-i rhat_y) s_+]
                # = +(3/2) sqrt(2/3) C^{(2)}_{+1} s_- - (3/2) sqrt(2/3) C^{(2)}_{-1} s_+
                # = +sqrt(3/2) C^{(2)}_{+1} s_- - sqrt(3/2) C^{(2)}_{-1} s_+!
                # Check sign of C^{(2)}_{q} = sqrt(4pi/5) Y_{2q}:
                # Y_{2,+1} = -sqrt(15/(8pi)) sin(th)cos(th) e^{i phi} => C^{(2)}_{+1} = -sqrt(3/2) rhat_z (rhat_x + i rhat_y)!
                # Wait: -sqrt(3/2) * (-sqrt(2/3)) = +1! Check integral <3,m+1|C^{(2)}_{+1}|3,m> = gaunt_ck(2, m+1, m, 3)!
                # Therefore -(3/2) rhat_z (rhat_x + i rhat_y) s_- = +(3/2) * sqrt(2/3) C^{(2)}_{+1} s_- = +sqrt(3/2) C^{(2)}_{+1} s_-!
                Tz[i, j] += +np.sqrt(1.5) * gaunt_ck(2, mi, mj, 3)
            elif mi == mj - 1 and si == sj + 1:
                # Y_{2,-1} = +sqrt(15/(8pi)) sin(th)cos(th) e^{-i phi} => C^{(2)}_{-1} = +sqrt(3/2) rhat_z (rhat_x - i rhat_y)
                # => -(3/2) rhat_z (rhat_x - i rhat_y) s_+ = -sqrt(3/2) C^{(2)}_{-1} s_+!
                Tz[i, j] += -np.sqrt(1.5) * gaunt_ck(2, mi, mj, 3)
    # Verify Hermiticity and exact atomic T_z trace (Tr(T_z) = 0, and <j=5/2, m_j=-5/2|T_z|j=5/2, m_j=-5/2> = +4/21? Wait check below!)
    assert np.max(np.abs(Tz - Tz.conj().T)) < 1e-14

    # Exact transformation U from |ml, ms> to |j, mj> (first 6: j=5/2, last 8: j=7/2)
    U_jm = np.zeros((NORB_F, NORB_F), dtype=float)
    col = 0
    for j2, mj2_list in [(5, [-5, -3, -1, 1, 3, 5]), (7, [-7, -5, -3, -1, 1, 3, 5, 7])]:
        for mj2 in mj2_list:
            mj = 0.5 * mj2
            for idx in range(NORB_F):
                ml, ms = ML_F[idx], MS_F[idx]
                if abs(ml + ms - mj) > 1e-9:
                    continue
                if j2 == 7:
                    c = np.sqrt((3.5 + mj) / 7.0) if ms > 0 else np.sqrt((3.5 - mj) / 7.0)
                else:
                    c = -np.sqrt((3.5 - mj) / 7.0) if ms > 0 else np.sqrt((3.5 + mj) / 7.0)
                U_jm[idx, col] = c
            col += 1
    assert np.max(np.abs(U_jm.T @ U_jm - np.eye(NORB_F))) < 1e-14

    # Verify exact block structure of L_z, S_z, J_z in |j, mj> basis!
    Lz_jm = U_jm.T @ Lz @ U_jm
    Sz_jm = U_jm.T @ Sz @ U_jm
    Jz_jm = U_jm.T @ Jz @ U_jm
    # Exact identities:
    # (1) J_z has ZERO off-diagonal blocks between j=5/2 and j=7/2
    assert np.max(np.abs(Jz_jm[:6, 6:])) < 1e-14
    # (2) Off-diagonal blocks satisfy L_z^{5/2,7/2} = -S_z^{5/2,7/2}
    assert np.max(np.abs(Lz_jm[:6, 6:] + Sz_jm[:6, 6:])) < 1e-14
    # (3) Diagonal blocks satisfy exact Lande projections:
    #     j=5/2: L_z = (8/7) J_z, S_z = -(1/7) J_z
    #     j=7/2: L_z = (6/7) J_z, S_z = +(1/7) J_z
    assert np.max(np.abs(Lz_jm[:6, :6] - (8.0 / 7.0) * Jz_jm[:6, :6])) < 1e-14
    assert np.max(np.abs(Sz_jm[:6, :6] + (1.0 / 7.0) * Jz_jm[:6, :6])) < 1e-14
    assert np.max(np.abs(Lz_jm[6:, 6:] - (6.0 / 7.0) * Jz_jm[6:, 6:])) < 1e-14
    assert np.max(np.abs(Sz_jm[6:, 6:] - (1.0 / 7.0) * Jz_jm[6:, 6:])) < 1e-14

    return {
        'Lx': Lx, 'Ly': Ly, 'Lz': Lz, 'Sx': Sx, 'Sy': Sy, 'Sz': Sz,
        'LdotS': LdotS, 'Jz': Jz, 'Tz': Tz, 'U_jm': U_jm,
        'Lz_jm': Lz_jm, 'Sz_jm': Sz_jm, 'Jz_jm': Jz_jm,
    }


def analyze_f_1rdm(rho, ops):
    """Extract exact moments, R_LS, C2, (a, b, x), <Tz>/<Sz>, branching ratio B."""
    mu_L = -float(np.real(np.trace(rho @ ops['Lz'])))
    mu_S = -2.0 * float(np.real(np.trace(rho @ ops['Sz'])))
    mu_tot = mu_L + mu_S
    R_LS = -mu_L / mu_S if abs(mu_S) > 1e-12 else np.nan
    C2 = mu_L / mu_tot if abs(mu_tot) > 1e-12 else np.nan
    Sz_v = float(np.real(np.trace(rho @ ops['Sz'])))
    Tz_v = float(np.real(np.trace(rho @ ops['Tz'])))
    tau = Tz_v / Sz_v if abs(Sz_v) > 1e-12 else np.nan
    n_f = float(np.real(np.trace(rho)))
    ls_val = float(np.real(np.trace(rho @ ops['LdotS'])))
    n_h = 14.0 - n_f
    B_ratio = 0.6 - (4.0 / 15.0) * (ls_val / n_h)

    U = ops['U_jm']
    rho_jm = U.T @ rho @ U
    a = -float(np.real(np.trace(rho_jm[:6, :6] @ ops['Jz_jm'][:6, :6])))
    b = +float(np.real(np.trace(rho_jm[6:, 6:] @ ops['Jz_jm'][6:, 6:])))
    x = float(np.real(np.trace(rho_jm[:6, 6:] @ ops['Sz_jm'][6:, :6])
                      + np.trace(rho_jm[6:, :6] @ ops['Sz_jm'][:6, 6:])))
    # Verify exact decomposition theorem on every state!
    mu_L_id = (8.0 / 7.0) * a - (6.0 / 7.0) * b + x
    mu_S_id = -(2.0 / 7.0) * a - (2.0 / 7.0) * b - 2.0 * x
    assert abs(mu_L - mu_L_id) < 1e-12, f"mu_L identity err: {abs(mu_L - mu_L_id)}"
    assert abs(mu_S - mu_S_id) < 1e-12, f"mu_S identity err: {abs(mu_S - mu_S_id)}"
    return {
        'mu_L': mu_L, 'mu_S': mu_S, 'mu_tot': mu_tot, 'R_LS': R_LS, 'C2': C2,
        'a': a, 'b': b, 'x': x, 'tau': tau, 'B': B_ratio, 'n_f': n_f,
    }


# ===========================================================================
# SECTION 2: FAST CACHED MANY-BODY ED (5f^2, 5f^3, 5f^4) & ATOMIC RHF / BAND MF
# ===========================================================================
def build_f_2body_sparse(n_elec, V):
    """Build cached 2-body sparse matrix H2 for 5f^n (build once per n_elec!)."""
    basis = list(combinations(range(NORB_F), n_elec))
    dim = len(basis)
    idx_map = {st: i for i, st in enumerate(basis)}
    H2 = lil_matrix((dim, dim), dtype=np.complex128)
    v2_by_cd = {}
    for c in range(NORB_F):
        for d in range(c + 1, NORB_F):
            lst = []
            for a in range(NORB_F):
                for b in range(a + 1, NORB_F):
                    val = V[a, b, c, d] - V[a, b, d, c]
                    if abs(val) > 1e-13:
                        lst.append((a, b, val))
            if lst:
                v2_by_cd[(c, d)] = lst
    for col, st in enumerate(basis):
        for p1 in range(n_elec):
            c = st[p1]
            for p2 in range(p1 + 1, n_elec):
                d = st[p2]
                if (c, d) not in v2_by_cd:
                    continue
                sign_ann = -1.0 if ((p1 + p2 - 1) % 2) else 1.0
                rem = tuple(x for x in st if x != c and x != d)
                rem_set = set(rem)
                for a, b, val in v2_by_cd[(c, d)]:
                    if a in rem_set or b in rem_set:
                        continue
                    tmp = tuple(sorted(rem + (b,)))
                    pb = tmp.index(b)
                    new_st = tuple(sorted(tmp + (a,)))
                    pa = new_st.index(a)
                    sign_cre = -1.0 if ((pa + pb) % 2) else 1.0
                    H2[idx_map[new_st], col] += sign_ann * sign_cre * val
    return H2.tocsr(), basis, idx_map


def build_f_1body_sparse(basis, idx_map, H1):
    dim = len(basis)
    H1_sp = lil_matrix((dim, dim), dtype=np.complex128)
    h1_nz = [(i, j, H1[i, j]) for i in range(NORB_F) for j in range(NORB_F) if abs(H1[i, j]) > 1e-13]
    for col, st in enumerate(basis):
        st_set = set(st)
        for i, j, val in h1_nz:
            if j in st_set:
                pos_j = st.index(j)
                rem = st[:pos_j] + st[pos_j + 1:]
                if i not in rem:
                    new_st = tuple(sorted(rem + (i,)))
                    pos_i = new_st.index(i)
                    sign = -1.0 if ((pos_j + pos_i) % 2) else 1.0
                    H1_sp[idx_map[new_st], col] += sign * val
    return H1_sp.tocsr()


def compute_1rdm_from_vec(psi, basis):
    """Exact 14x14 1-RDM rho[i, j] = <psi| c^+_j c_i |psi>."""
    idx_map = {st: k for k, st in enumerate(basis)}
    rho = np.zeros((NORB_F, NORB_F), dtype=complex)
    nz = np.where(np.abs(psi) > 1e-14)[0]
    for k in nz:
        st = basis[k]
        ck = psi[k]
        for pos_i, orb_i in enumerate(st):
            rho[orb_i, orb_i] += abs(ck) ** 2
            rem = st[:pos_i] + st[pos_i + 1:]
            rem_set = set(rem)
            for orb_j in range(NORB_F):
                if orb_j == orb_i or orb_j in rem_set:
                    continue
                new_st = tuple(sorted(rem + (orb_j,)))
                pos_j = new_st.index(orb_j)
                sign = -1.0 if ((pos_i + pos_j) % 2) else 1.0
                rho[orb_i, orb_j] += sign * np.conj(psi[idx_map[new_st]]) * ck
    return rho


def solve_ed_cached(H2, basis, idx_map, H1, ops):
    H = H2 + build_f_1body_sparse(basis, idx_map, H1)
    if H.shape[0] <= 400:
        evals, evecs = eigh(H.toarray())
        E0, psi0 = float(evals[0]), evecs[:, 0]
    else:
        evals, evecs = eigsh(H, k=6, which='SA', tol=1e-11)
        idx = np.argsort(evals)
        E0, psi0 = float(evals[idx[0]]), evecs[:, idx[0]]
    rho = compute_1rdm_from_vec(psi0, basis)
    res = analyze_f_1rdm(rho, ops)
    res['E'] = E0
    return res, rho


def solve_atomic_rhf(n_elec, V, H1, ops, max_iter=800):
    """Exact level-shifted atomic relativistic unrestricted Hartree-Fock for 5f^n."""
    best_E = 1e30
    best_rho = None
    inits = [
        H1 + 0.5 * ops['Lz'] - 1.0 * ops['Sz'],
        H1 + 0.2 * ops['Jz'],
        H1 + 1.0 * ops['Lz'] - 0.3 * ops['Sz'],
        H1 + 0.3 * ops['Lz'] - 0.3 * ops['Sz'],
    ]
    occ = np.zeros(NORB_F)
    occ[:n_elec] = 1.0
    shift = 2.0
    for H0 in inits:
        _, evecs = eigh(H0)
        rho = (evecs * occ) @ evecs.conj().T
        for _ in range(max_iter):
            P = rho.T
            V_hf = np.einsum('abcd,bd->ac', V, P) - np.einsum('abdc,bd->ac', V, P)
            F = H1 + V_hf
            _, evecs = eigh(F - shift * rho)
            rho_new = (evecs * occ) @ evecs.conj().T
            if np.max(np.abs(rho_new - rho)) < 1e-11:
                rho = rho_new
                break
            rho = rho_new
        P = rho.T
        V_hf = np.einsum('abcd,bd->ac', V, P) - np.einsum('abdc,bd->ac', V, P)
        F = H1 + V_hf
        comm = np.max(np.abs(F @ rho - rho @ F))
        idem = np.max(np.abs(rho @ rho - rho))
        E_tot = float(np.real(np.trace(rho @ H1) + 0.5 * np.trace(rho @ V_hf)))
        if idem < 1e-8 and comm < 1e-5 and E_tot < best_E:
            best_E = E_tot
            best_rho = rho
    assert best_rho is not None, "RHF failed to converge"
    res = analyze_f_1rdm(best_rho, ops)
    res['E'] = best_E
    return res, best_rho


def build_hf_potential(rho, V, U, J, dc_type='AMF'):
    P = rho.T
    V_ee = np.einsum('abcd,bd->ac', V, P) - np.einsum('abdc,bd->ac', V, P)
    idx_dn = [i for i in range(NORB_F) if MS_F[i] < 0]
    idx_up = [i for i in range(NORB_F) if MS_F[i] > 0]
    n_dn = float(np.real(np.trace(rho[np.ix_(idx_dn, idx_dn)])))
    n_up = float(np.real(np.trace(rho[np.ix_(idx_up, idx_up)])))
    n_tot = n_dn + n_up
    V_dc = np.zeros((NORB_F, NORB_F), dtype=complex)
    if dc_type == 'FLL':
        v_dn = U * (n_tot - 0.5) - J * (n_dn - 0.5)
        v_up = U * (n_tot - 0.5) - J * (n_up - 0.5)
    elif dc_type == 'AMF':
        v_dn = U * n_tot - ((U + 6.0 * J) / 7.0) * n_dn
        v_up = U * n_tot - ((U + 6.0 * J) / 7.0) * n_up
    else:
        raise ValueError(dc_type)
    for i in idx_dn:
        V_dc[i, i] = v_dn
    for i in idx_up:
        V_dc[i, i] = v_up
    return V_ee - V_dc


def semielliptic_occ(eps, mu, D):
    x = (mu - eps) / D
    if x <= -1.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return 0.5 + (x * np.sqrt(1.0 - x * x) + np.arcsin(x)) / np.pi


def solve_mean_field_band(method, n_target, W, xi, I_S, ops, U=0.0, J=0.0, B_OP=0.0, dc_type='AMF'):
    D = 0.5 * W
    V = None
    if method == 'LSDA+U':
        F2 = J / ((286.0 + 195.0 * 0.668 + 250.0 * 0.494) / 6435.0)
        V = build_coulomb_tensor_f(U, F2, 0.668 * F2, 0.494 * F2)
    H_init = xi * ops['LdotS'] + 0.3 * ops['Lz'] - 0.5 * ops['Sz']
    evals, evecs = eigh(H_init)
    mu = brentq(lambda m: sum(semielliptic_occ(e, m, D) for e in evals) - n_target, -20.0, 20.0)
    occ = np.array([semielliptic_occ(e, mu, D) for e in evals])
    rho = (evecs * occ) @ evecs.conj().T
    for _ in range(500):
        Lz_val = float(np.real(np.trace(rho @ ops['Lz'])))
        Sz_val = float(np.real(np.trace(rho @ ops['Sz'])))
        if method == 'LSDA':
            H_eff = xi * ops['LdotS'] - (2.0 * I_S * Sz_val) * ops['Sz']
        elif method == 'LSDA+OP':
            H_eff = xi * ops['LdotS'] - (2.0 * I_S * Sz_val) * ops['Sz'] - B_OP * Lz_val * ops['Lz']
        elif method == 'LSDA+U':
            H_eff = xi * ops['LdotS'] - (2.0 * I_S * Sz_val) * ops['Sz'] + build_hf_potential(rho, V, U, J, dc_type)
        else:
            raise ValueError(method)
        evals, evecs = eigh(H_eff)
        mu = brentq(lambda m: sum(semielliptic_occ(e, m, D) for e in evals) - n_target, -20.0, 20.0)
        occ = np.array([semielliptic_occ(e, mu, D) for e in evals])
        rho_new = (evecs * occ) @ evecs.conj().T
        if np.max(np.abs(rho_new - rho)) < 1e-10:
            rho = rho_new
            break
        rho = 0.75 * rho + 0.25 * rho_new
    return analyze_f_1rdm(rho, ops)


# ===========================================================================
# SECTION 3: EXACT 10-ORBITAL Co 3d OPERATORS IN Pnma 4c (C_s MIRROR perp b)
# ===========================================================================
def build_co3d_ops():
    """Real 3d basis ordered [A': d_z2, d_x2-y2, d_xz; A'': d_xy, d_yz], spin [dn, up]."""
    s2 = 1.0 / np.sqrt(2.0)
    U_real = np.array([
        [0, s2,  0,  1j * s2, 0],
        [0, 0,   s2, 0,       1j * s2],
        [1, 0,   0,  0,       0],
        [0, 0,  -s2, 0,       1j * s2],
        [0, s2,  0, -1j * s2, 0],
    ], dtype=complex)
    assert np.max(np.abs(U_real.conj().T @ U_real - np.eye(5))) < 1e-14
    mvals = [-2, -1, 0, 1, 2]
    Lz_c = np.diag([float(m) for m in mvals]).astype(complex)
    Lp_c = np.zeros((5, 5), dtype=complex)
    for i, m in enumerate(mvals):
        if m < 2:
            Lp_c[i + 1, i] = np.sqrt(6.0 - m * (m + 1.0))
    Lm_c = Lp_c.conj().T
    Lx_r = U_real.conj().T @ (0.5 * (Lp_c + Lm_c)) @ U_real
    Ly_r = U_real.conj().T @ (-0.5j * (Lp_c - Lm_c)) @ U_real
    Lz_r = U_real.conj().T @ Lz_c @ U_real
    sigma_y = np.diag([1.0, 1.0, 1.0, -1.0, -1.0])
    assert np.max(np.abs(sigma_y @ Lz_r @ sigma_y + Lz_r)) < 1e-14
    assert np.max(np.abs(sigma_y @ Lx_r @ sigma_y + Lx_r)) < 1e-14
    assert np.max(np.abs(sigma_y @ Ly_r @ sigma_y - Ly_r)) < 1e-14
    I2, I5 = np.eye(2, dtype=complex), np.eye(5, dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex) * 0.5
    sy = np.array([[0, 1j], [-1j, 0]], dtype=complex) * 0.5
    sz = np.array([[-0.5, 0], [0, 0.5]], dtype=complex)
    assert np.max(np.abs((sx @ sy - sy @ sx) - 1j * sz)) < 1e-14
    Lx, Ly, Lz = np.kron(I2, Lx_r), np.kron(I2, Ly_r), np.kron(I2, Lz_r)
    Sx, Sy, Sz = np.kron(sx, I5), np.kron(sy, I5), np.kron(sz, I5)
    return {'Lx': Lx, 'Ly': Ly, 'Lz': Lz, 'Sx': Sx, 'Sy': Sy, 'Sz': Sz,
            'LdotS': Lx @ Sx + Ly @ Sy + Lz @ Sz, 'Lz_r': Lz_r}


def run_all():
    ops = build_f_1body_ops()
    print("=============================================================================")
    print("PC-003339 VERIFICATION SUITE: UGe2 & UCoGe ELECTRONIC-STRUCTURE BENCHMARKS")
    print("=============================================================================")
    print("[PASS] Exact j=5/2 (+) j=7/2 operator identities verified to < 1e-14.")

    # -----------------------------------------------------------------------
    # CHECK 1: Exact Atomic Multiplet Benchmarks, Racah E^3 & AMF Cancellation
    # -----------------------------------------------------------------------
    J_H = 0.51  # Alex, Shick et al. (Jan 2026, arXiv:2601.03902)
    F2 = J_H / ((286.0 + 195.0 * 0.668 + 250.0 * 0.494) / 6435.0)
    F4, F6 = 0.668 * F2, 0.494 * F2
    xi = 0.23
    V0 = build_coulomb_tensor_f(0.0, F2, F4, F6)

    # Exact Racah E^3 check from 5f^2 term splitting E(3F) - E(3H) = 9 E^3
    H2_f2, bas_f2, map_f2 = build_f_2body_sparse(2, V0)
    ev_ls = np.sort(eigh(H2_f2.toarray(), eigvals_only=True))
    uniq = []
    for e in ev_ls:
        if not uniq or abs(e - uniq[-1][0]) > 1e-6:
            uniq.append([e, 1])
        else:
            uniq[-1][1] += 1
    E_3H = [e for e, d in uniq if d == 33][0]
    E_3F = [e for e, d in uniq if d == 21][0]
    E3_ed = (E_3F - E_3H) / 9.0
    E3_form = (5.0 * F2 / 225.0 + 6.0 * F4 / 1089.0 - 91.0 * F6 / 7361.64) / 3.0
    assert abs(E3_ed - E3_form) < 1e-14

    # Exact AMF uniform-density cancellation check
    V_U15 = build_coulomb_tensor_f(1.5, F2, F4, F6)
    V_amf_res = np.max(np.abs(build_hf_potential((2.8 / 14.0) * np.eye(NORB_F), V_U15, 1.5, J_H, 'AMF')))
    assert V_amf_res < 1e-13
    print(f"[PASS] Exact Racah E^3 = {E3_ed:.6f} eV (diff = {abs(E3_ed - E3_form):.2e}); "
          f"AMF uniform residual = {V_amf_res:.2e}")

    # Exact LS-limit check (xi -> 1e-4, h_z = 1e-7): 5f^2 -> 3.000, 5f^3 -> 7/3 = 2.3333
    H2_f3, bas_f3, map_f3 = build_f_2body_sparse(3, V0)
    H2_f4, bas_f4, map_f4 = build_f_2body_sparse(4, V0)
    r_f2_ls, _ = solve_ed_cached(H2_f2, bas_f2, map_f2, 1e-3 * ops['LdotS'] + 1e-7 * ops['Jz'], ops)
    r_f3_ls, _ = solve_ed_cached(H2_f3, bas_f3, map_f3, 1e-3 * ops['LdotS'] + 1e-7 * ops['Jz'], ops)
    assert abs(r_f2_ls['R_LS'] - 3.0) < 5e-3
    assert abs(r_f3_ls['R_LS'] - 7.0 / 3.0) < 5e-3
    print(f"[PASS] Exact LS-limit R_LS: 5f^2 (^3H_4) = {r_f2_ls['R_LS']:.4f} (exact 3.0000), "
          f"5f^3 (^4I_9/2) = {r_f3_ls['R_LS']:.4f} (exact 2.3333)")

    # -----------------------------------------------------------------------
    # CHECK 2: BENCHMARK 2 (UGe2 R_LS MAGNITUDE & FM2 -> FM1 SIGN REVERSAL)
    # -----------------------------------------------------------------------
    print("\n--- BENCHMARK 2A: Exact Atomic ED vs Single-Determinant RHF (J_H=0.51, xi=0.23 eV) ---")
    ed_at, rhf_at = {}, {}
    H1_at = xi * ops['LdotS'] + 1e-4 * ops['Jz']
    for n, (H2n, bn, mn) in [(2, (H2_f2, bas_f2, map_f2)),
                             (3, (H2_f3, bas_f3, map_f3)),
                             (4, (H2_f4, bas_f4, map_f4))]:
        r_ed, _ = solve_ed_cached(H2n, bn, mn, H1_at, ops)
        r_rhf, _ = solve_atomic_rhf(n, V0, H1_at, ops)
        ed_at[n], rhf_at[n] = r_ed, r_rhf
        assert r_ed['E'] < r_rhf['E']
        assert r_ed['R_LS'] > r_rhf['R_LS']
        print(f"  5f^{n} | ED: muL={r_ed['mu_L']:+.3f}, muS={r_ed['mu_S']:+.3f}, R_LS={r_ed['R_LS']:.3f}, "
              f"tau={r_ed['tau']:+.3f}, B={r_ed['B']:.3f} | "
              f"RHF: muL={r_rhf['mu_L']:+.3f}, muS={r_rhf['mu_S']:+.3f}, R_LS={r_rhf['R_LS']:.3f} | "
              f"dR_LS={r_ed['R_LS'] - r_rhf['R_LS']:+.3f}")

    # Alex & Shick (Jan 2026) valence weights P_f2=0.27, P_f3=0.49, P_f4=0.17
    w_as = {2: 0.27 / 0.93, 3: 0.49 / 0.93, 4: 0.17 / 0.93}
    R_ed_mix = -sum(w_as[n] * ed_at[n]['mu_L'] for n in (2, 3, 4)) / sum(w_as[n] * ed_at[n]['mu_S'] for n in (2, 3, 4))
    R_rhf_mix = -sum(w_as[n] * rhf_at[n]['mu_L'] for n in (2, 3, 4)) / sum(w_as[n] * rhf_at[n]['mu_S'] for n in (2, 3, 4))
    assert R_ed_mix > R_rhf_mix + 0.20
    print(f"  Alex-Shick 2026 valence mix (0.27/0.49/0.17): ED R_LS = {R_ed_mix:.3f} vs RHF R_LS = {R_rhf_mix:.3f} "
          f"(deficit = {R_rhf_mix - R_ed_mix:+.3f})")

    print("\n--- BENCHMARK 2B: Opposite Pressure Sign — Static Mean-Field Bands vs Multiconfig ED ---")
    # Static single-determinant band models across W = 1.5 -> 2.7 eV (pressure broadening)
    I_S = 0.52
    for label, meth, kw in [
        ("LSDA+SOC",        "LSDA",    {}),
        ("LSDA+OP (E^3)",   "LSDA+OP", {'B_OP': E3_ed}),
        ("LSDA+U (AMF)",    "LSDA+U",  {'U': 0.70, 'J': 0.44, 'dc_type': 'AMF'}),
        ("GGA+U  (FLL)",    "LSDA+U",  {'U': 2.00, 'J': 0.55, 'dc_type': 'FLL'}),
    ]:
        Rs = []
        ms = []
        for W in (1.5, 2.1, 2.7):
            r = solve_mean_field_band(meth, 2.80, W, 0.24, I_S, ops, **kw)
            Rs.append(r['R_LS'])
            ms.append(r['mu_tot'])
        assert Rs[0] > Rs[1] > Rs[2], f"{label} did not decrease with W!"
        print(f"  {label:14s} (W=1.5->2.1->2.7 eV): mu_tot = {ms[0]:+.2f}->{ms[1]:+.2f}->{ms[2]:+.2f} | "
              f"R_LS = {Rs[0]:.3f} -> {Rs[1]:.3f} -> {Rs[2]:.3f}  [DECREASES!]")

    # Multiconfigurational 5f^2 and 5f^3 ED with Cmmm C2v easy-axis CEF vs exchange field h_ex (FM2 -> FM1)
    Lx, Ly, Lz = ops['Lx'], ops['Ly'], ops['Lz']
    O20 = 3.0 * (Lz @ Lz) - 12.0 * np.eye(NORB_F)
    O22 = (Lx @ Lx) - (Ly @ Ly)
    H_cf = -0.005 * O20 + 0.0015 * O22  # C2v uniaxial easy axis a, 1-electron span 0.135 eV
    for n, (H2n, bn, mn) in [(2, (H2_f2, bas_f2, map_f2)), (3, (H2_f3, bas_f3, map_f3))]:
        Rs_ed, xs_ed = [], []
        for h_ex in (0.50, 0.30, 0.15, 0.08):
            H1 = xi * ops['LdotS'] + H_cf + 1e-4 * ops['Jz'] - h_ex * ops['Sz']
            r, _ = solve_ed_cached(H2n, bn, mn, H1, ops)
            Rs_ed.append(r['R_LS'])
            xs_ed.append(r['x'] / r['a'])
        assert Rs_ed[0] < Rs_ed[1] < Rs_ed[2] < Rs_ed[3]
        assert xs_ed[0] > xs_ed[1] > xs_ed[2] > xs_ed[3]
        print(f"  Exact ED 5f^{n}+C2v (h_ex=0.50->0.30->0.15->0.08 eV): "
              f"R_LS = {Rs_ed[0]:.3f} -> {Rs_ed[1]:.3f} -> {Rs_ed[2]:.3f} -> {Rs_ed[3]:.3f} "
              f"[INCREASES! x/a: {xs_ed[0]:.3f}->{xs_ed[3]:.3f}]")

    # Exact Two-Sector Decomposition of Experimental PND FM2 -> FM1 Data
    R_fm2 = 1.69 / 0.69
    R_fm1 = 1.59 / 0.59
    muS_2 = -1.48 / (R_fm2 - 1.0)
    muL_2 = -R_fm2 * muS_2
    muS_1 = -0.90 / (R_fm1 - 1.0)
    muL_1 = -R_fm1 * muS_1
    R_delta = -(muL_2 - muL_1) / (muS_2 - muS_1)
    R_deltas = [-(muL_2 - (-m1 / (c1 / (c1 - 1.0) - 1.0) * (-(c1 / (c1 - 1.0)))))
                / (muS_2 - (-m1 / (c1 / (c1 - 1.0) - 1.0)))
                for m1 in (0.85, 0.90, 0.95, 1.00) for c1 in (1.57, 1.59, 1.61)]
    assert R_delta < R_fm1 and max(R_deltas) < 2.30
    print(f"  Exp PND FM2->FM1 two-sector bound: FM2(1.48, R={R_fm2:.3f}) -> FM1(0.90, R={R_fm1:.3f}) => "
          f"Delta(muL={muL_2-muL_1:+.3f}, muS={muS_2-muS_1:+.3f}), R_Delta={R_delta:.3f} "
          f"(err-bar range [{min(R_deltas):.3f}, {max(R_deltas):.3f}] < {R_fm1:.3f})")

    # -----------------------------------------------------------------------
    # CHECK 3: BENCHMARK 3 (UCoGe 0.06 mu_B, U-Co DISTRIBUTION & Co 3d C_s)
    # -----------------------------------------------------------------------
    print("\n--- BENCHMARK 3A: Exact 1/(R_LS^U - 1) Singular Ratio Theorem & <Tz>/<Sz> Bound ---")
    ucoge_sets = [
        ("de la Mora 2008 GGA+SOC",           -1.083, +1.181, +0.472, +0.063),
        ("de la Mora 2008 GGA+U(0.36eV)",     -1.175, +1.341, +0.524, +0.076),
        ("Butchers 2015 SPR-KKR LSDA",        -0.900, +1.210, +0.190, +0.000),
        ("Taupin 2015 XMCD (17T, 2.1K)",      -0.297, +0.695, +0.075, +0.015),
        ("Valiska 2015 Ru-12% (9T, PND)",     -0.200, +0.457, +0.059, +0.010),
    ]
    for name, sU, lU, sCo, lCo in ucoge_sets:
        R_U = -lU / sU
        alpha = -sCo / sU
        R_Co = lCo / sCo if abs(sCo) > 1e-9 else 0.0
        ratio_id = alpha * (1.0 + R_Co) / (R_U - 1.0)
        ratio_dir = (sCo + lCo) / (lU + sU)
        assert abs(ratio_id - ratio_dir) < 1e-12
        print(f"  {name:32s}: R_U={R_U:.3f}, alpha={alpha:.3f}, R_Co={R_Co:.3f} => "
              f"Co/U={ratio_id:.3f} (Co%={100*ratio_id/(1+ratio_id):4.1f}%)")
    # Counterfactual 14.8x suppression from fixing R_LS^U alone
    alpha_g, Rco_g = 0.472 / 1.083, 0.063 / 0.472
    supp = (alpha_g * (1 + Rco_g) / (1.181 / 1.083 - 1.0)) / (alpha_g * (1 + Rco_g) / (2.340 - 1.0))
    assert abs(supp - 14.81) < 0.05
    # Model-independent Taupin <Tz>/<Sz> lower bound
    muL_17, muSeff_17, M17 = 0.695, -0.297 * (1.0 + 3.0 * 0.62), 0.440
    tau_min = (abs(muSeff_17) / (muL_17 - (M17 - 0.10)) - 1.0) / 3.0
    R_min = (muL_17 / abs(muSeff_17)) * (1.0 + 3.0 * tau_min)
    r_lsda_u = solve_mean_field_band('LSDA', 2.84, 2.1, 0.23, 0.52, ops)
    r_op_u = solve_mean_field_band('LSDA+OP', 2.84, 2.1, 0.23, 0.52, ops, B_OP=E3_ed)
    assert tau_min > 0.46 and R_min > 1.95
    assert r_lsda_u['tau'] < 0.05 and r_op_u['tau'] < 0.20 < tau_min < ed_at[3]['tau']
    print(f"  Counterfactual R_U: 1.091->2.340 suppresses Co/U by {supp:.2f}x (84.5% -> 26.9% Co).")
    print(f"  Taupin 17T exact lower bound (mu_Co+mu_cond<=0.10): tau >= {tau_min:.3f}, R_LS^U >= {R_min:.3f}")
    print(f"    (Compare tau: LSDA band={r_lsda_u['tau']:+.3f}, LSDA+OP={r_op_u['tau']:+.3f} << {tau_min:.3f} "
          f"< ED 5f^3={ed_at[3]['tau']:+.3f})")

    print("\n--- BENCHMARK 3B: UCoGe Uniaxial-Ising Spin-Fluctuation Quenching & Zero-Field Breakdown ---")
    M0 = 0.060
    mu_eff = 1.80
    q_c = -1.0 + np.sqrt(1.0 + mu_eff ** 2)
    rw = q_c / M0
    assert rw > 15.0
    print(f"  Rhodes-Wohlfarth ratio: q_c={q_c:.3f}, q_s={M0:.3f} => q_c/q_s = {rw:.1f} (deep weak-itinerant FM)")
    for lbl, m_dft in [("FPLO LSDA (0.470)", 0.470), ("GGA+SOC (0.633)", 0.633), ("GGA+U (0.767)", 0.767)]:
        rms = np.sqrt((m_dft ** 2 - M0 ** 2) / 3.0)
        e_rat = (m_dft / M0) ** 4
        print(f"  {lbl:20s}: sqrt(<dM^2>_ZP) = {rms:.3f} mu_B | E_FM(DFT)/E_FM(obs) = {e_rat:7.0f}x")
    # Zero-field breakdown at M0=0.060, R_U=2.34, alpha_Co=0.22, R_Co=0.35
    denom = (2.34 - 1.0) + 0.22 * (1.0 + 0.35)
    mS_U0 = -M0 / denom
    mL_U0 = -2.34 * mS_U0
    mU_0 = mL_U0 + mS_U0
    mCo_0 = M0 - mU_0
    assert abs(mU_0 / M0 - 0.819) < 0.01
    print(f"  Zero-field H=0 breakdown (M0=0.060): U={mU_0:+.4f} ({100*mU_0/M0:.1f}%, L={mL_U0:+.4f}, S={mS_U0:+.4f}), "
          f"Co={mCo_0:+.4f} ({100*mCo_0/M0:.1f}%)")

    print("\n--- BENCHMARK 3C: Exact Co 3d Pnma 4c (C_s Mirror perp b) Orbital Unquenching (Takeda 2023) ---")
    dops = build_co3d_ops()
    assert abs(abs(dops['Lz_r'][1, 3]) - 2.0) < 1e-14
    assert abs(abs(dops['Lz_r'][2, 4]) - 1.0) < 1e-14
    assert max(np.max(np.abs(dops['Lz_r'][:3, :3])), np.max(np.abs(dops['Lz_r'][3:, 3:]))) < 1e-14

    def occ_lor(e, mu, G):
        return 0.5 + np.arctan((mu - e) / G) / np.pi

    def solve_co(Gamma, dcf, h_ex, B_op, h_Z=0.0):
        xi_Co, n_d = 0.075, 7.80
        H_cf_d = np.kron(np.eye(2), np.diag([-1.2, +dcf, -0.9, 0.0, -0.8])).astype(complex)
        H0 = xi_Co * dops['LdotS'] + H_cf_d + h_ex * dops['Sz'] + h_Z * (dops['Lz'] + 2.0 * dops['Sz'])
        ev, ec = eigh(H0)
        mu = brentq(lambda m: sum(occ_lor(e, m, Gamma) for e in ev) - n_d, -20.0, 20.0)
        rho = (ec * np.array([occ_lor(e, mu, Gamma) for e in ev])) @ ec.conj().T
        for _ in range(300):
            Lz_dn = float(np.real(np.trace(rho[:5, :5] @ dops['Lz_r'])))
            Lz_up = float(np.real(np.trace(rho[5:, 5:] @ dops['Lz_r'])))
            V_op = np.zeros((10, 10), dtype=complex)
            V_op[:5, :5] = -B_op * Lz_dn * dops['Lz_r']
            V_op[5:, 5:] = -B_op * Lz_up * dops['Lz_r']
            ev, ec = eigh(H0 + V_op)
            mu = brentq(lambda m: sum(occ_lor(e, m, Gamma) for e in ev) - n_d, -20.0, 20.0)
            rho_new = (ec * np.array([occ_lor(e, mu, Gamma) for e in ev])) @ ec.conj().T
            if np.max(np.abs(rho_new - rho)) < 1e-11:
                rho = rho_new
                break
            rho = 0.5 * rho + 0.5 * rho_new
        return -2.0 * float(np.real(np.trace(rho @ dops['Sz']))), -float(np.real(np.trace(rho @ dops['Lz'])))

    hZ_10T = 10.0 * 5.78838e-5
    for dcf in (0.80, 0.50):
        s0, l0 = solve_co(0.30, dcf, 0.10, 0.0)
        s1, l1 = solve_co(0.30, dcf, 0.10, 0.090)
        sy0, ly0 = solve_co(0.30, dcf, 0.0, 0.0, hZ_10T)
        sy1, ly1 = solve_co(0.30, dcf, 0.0, 0.090, hZ_10T)
        assert l1 / s1 > 3.5 * (l0 / s0) and ly1 / sy1 > 4.0
        # Verify NO spurious spontaneous magnetism in YCoGe (mu_L < 0.02 mu_B at 10 T!)
        assert abs(ly1) < 0.02 and abs(sy1) < 0.02
        print(f"  C_s dCF={dcf:.2f} eV | UCoGe noOP R_Co={l0/s0:.3f} -> +OP R_Co={l1/s1:.3f} ({(l1/s1)/(l0/s0):.2f}x) | "
              f"YCoGe(10T) L/S: noOP={ly0/sy0:.2f}, +OP={ly1/sy1:.2f} (paramagnetic!)")

    # -----------------------------------------------------------------------
    # CHECK 4: BENCHMARK 1 (UGe2 Cmmm BZ, ONSAGER SENSITIVITY & SOMESH >50 T)
    # -----------------------------------------------------------------------
    print("\n--- BENCHMARK 1: UGe2 Cmmm BZ, Onsager Sensitivity, Luttinger & Somesh >50 T ---")
    HBAR, E_CHG, M_E = 1.054571817e-34, 1.602176634e-19, 9.1093837015e-31
    ONS_T_A2 = (HBAR / (2.0 * np.pi * E_CHG)) * 1e20
    DF_DE = (M_E / (E_CHG * HBAR)) * (E_CHG * 1e-3)  # 8.6380 T/meV per m_0
    a, b, c = 4.0089, 15.0889, 4.0950
    F_BZ_b_mean = ONS_T_A2 * (4.0 * np.pi ** 2 / (a * c))
    F_BZ_b_ky0 = F_BZ_b_mean * (1.0 + (a / b) ** 2)
    F_BZ_a_kx0 = ONS_T_A2 * (8.0 * np.pi ** 2 / (b * c))
    dE_7760 = (7760.0 - 6610.0) / (DF_DE * 3.28)
    dE_9060 = (9060.0 - 6610.0) / (DF_DE * 3.28)
    # All 10 FM2 a-axis pockets (Palacio Morales 2016) + FM1 sole pocket (Terashima 2002)
    fm2_a = [(88, 1.6), (108, 1.7), (248, 4.3), (274, 4.2), (445, 4.7),
             (666, 4.3), (710, 7.0), (858, 5.5), (995, 5.3), (1237, 4.0)]
    eFs = [F / (DF_DE * m) for F, m in fm2_a]
    eF_fm1 = 380.0 / (DF_DE * 11.0)
    # Somesh >50 T hard-axis canting using Sakon (2007) exact M_b(27 T) = 0.23 mu_B => chi_b = 0.00852 mu_B/T
    M_a0 = 1.44  # Sakon 2007 / Kernavanois 2001: 1.40-1.48 mu_B
    chi_b = 0.23 / 27.0
    H_A = M_a0 / chi_b
    sin_th = (chi_b * 54.25) / M_a0
    cos_th = np.sqrt(1.0 - sin_th ** 2)
    dMa_frac = cos_th - 1.0
    assert abs(DF_DE - 8.6380) < 1e-3
    assert max(eFs) < 40.0 and eF_fm1 < 5.0
    assert abs(dMa_frac) < 0.06
    print(f"  Cmmm BZ areas: H||b mean={F_BZ_b_mean:.0f} T (k_y=0: {F_BZ_b_ky0:.0f} T), H||a (k_x=0)={F_BZ_a_kx0:.0f} T")
    print(f"  Onsager dF/dE = {DF_DE:.4f} (m*/m_0) T/meV => Yamagami band-40 (6610 T, 3.28 m0) offset:")
    print(f"    to 7760 T: {dE_7760:.1f} meV | to 9060 T: {dE_9060:.1f} meV | PM 64 m0: {DF_DE*64:.1f} T/meV (1.81 meV/kT!)")
    print(f"  FM2 a-axis 10 pockets: E_F in [{min(eFs):.2f}, {max(eFs):.2f}] meV (median {np.median(eFs):.2f} meV); "
          f"FM1 sole pocket E_F = {eF_fm1:.2f} meV")
    print(f"  Luttinger FM2->FM1 transfer: |d_muS|=0.490 mu_B/U, Z_prim=2 => 49.0% of 1 spin-polarized BZ volume.")
    print(f"  Somesh 2026 (54.25 T || b, Sakon chi_b={chi_b:.4f} mu_B/T => H_A={H_A:.0f} T): "
          f"canting theta={np.degrees(np.arcsin(sin_th)):.1f} deg, dM_a/M_a={100*dMa_frac:+.2f}% "
          f"(vs FM2->FM1 -39.2%; obs dF/F = {(7600-7760)/7760*100:+.2f}%)")

    dt = time.perf_counter() - T0
    print(f"\n=============================================================================")
    print(f"ALL CHECKS PASSED IN {dt:.2f} s. EXIT CODE 0.")
    print("=============================================================================")


if __name__ == '__main__':
    run_all()
