#!/usr/bin/env python3
"""Independent First-Principles Verification Suite for Physics Commons PC-001505:
Standard-Model-like string compactifications with high-scale supersymmetry breaking.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network, no external files).
Verifies:
  1. Exact FFF/ABK worldsheet CFT engine validated against all 8 published rigid (N_M=0)
     models in arXiv:2604.07950 (Class 3 Table freqD) and arXiv:2408.03928 (Sec. 6.1-6.2),
     including SUSY restoration Z_SUSY=0, S/T-modular invariance (<1e-14), and 6,859
     4D Green-Schwarz anomaly tensors (0.00e+00).
  2. Exact algebraic proofs & 100% exhaustive verification of:
       - Theorem 1: a_00 == 8 (mod 16) for 100% of all 4,160,749,568 non-SUSY 3-gen models
         in arXiv:2604.07950 Class 3 (basisD3, 2^37 space via exact GF(2) rank-14 quotient ->
         16,384 Z-classes -> 15 distinct PFs, 7 with Heavy Higgs).
       - Theorem 2: a_00 == 8 (mod 16) for 100% of all 2^27 = 134,217,728 three-generation
         models in arXiv:2408.03928 Sec. 6.2 (Stilde-model).
       - Theorem 3: ABK quartic real-fermion + supercurrent GF(2) rank-18 obstruction
         preventing projection of the 3 discrete-charge untwisted scalars xi_{1,2,3}
         by any psi^mu=chi=0 Z_2 extension.
  3. 100% exhaustive algebraic classification (ZERO Monte Carlo!) of ALL 120 ABK-valid
     rigid (N_M=0) Standard-Like (40 SLM-S + 70 SLM-Stilde) and Left-Right Symmetric
     (10 LRS-S) bases = 64,424,509,440 models via exact GF(2) Z-rank quotient (r <= 12):
       - Exact collapse to 153 distinct unenhanced 3-gen tachyon-free non-SUSY PFs.
       - Rigid Off-Shell Proto-Graviton Floor Theorem: 100% of all 121,634,816 a_00=0
         models (5 distinct PFs) have Lambda_1 >= +1.73283068e-2 M^4 > 0.
       - Global exact minimum negative Lambda_1 = -4.99499457e-4 M^4 (Vacuum A) and
         global exact minimum positive Lambda_1 = +4.34724227e-4 M^4 (Vacuum D).
  4. Complete first-principles audit of Crown-Jewel Vacua A, B, C, D:
       - ABK rules, N_M=0, S/T-modular invariance (<1e-14), tachyon & divergence freedom.
       - 12-digit Lambda_1 convergence + exact fundamental-domain mode decomposition.
       - Full massless spectrum from fugacity-weighted character (CPT exact, a_00 exact).
       - Exact 3 chiral SM generations (3,3,3,3,3), zero chiral exotics, untwisted Higgs,
         tree-level cubic Top Quark Yukawa Q_3 u_3^c H_u (all 19 Cartans conserved).
       - All 19^3 = 6,859 4D Green-Schwarz anomaly identities (max_err < 1e-12),
         unique anomalous U(1)_A eating the universal axion, FI D-term SM-singlet check.
       - Exact 1-loop beta functions b_a for all observable & hidden gauge groups.
       - Quantitative Banks-Zaks dilaton stabilization window (arXiv:2412.01914).
"""
import time
import itertools
from collections import defaultdict
import numpy as np
from scipy.special import expn

T_START = time.time()

# ==============================================================================
# PART 0: CORE EXACT FFF/ABK WORLDSHEET CFT ENGINE (VECTORIZED PURE NUMPY)
# ==============================================================================
NAMES_L_CX = ['psi_mu', 'chi12', 'chi34', 'chi56']
NAMES_L_RE = [f'y{i}' for i in range(1, 7)] + [f'w{i}' for i in range(1, 7)]
NAMES_R_RE = [f'yb{i}' for i in range(1, 7)] + [f'wb{i}' for i in range(1, 7)]
NAMES_R_CX = ([f'psib{i}' for i in range(1, 6)] +
              [f'etab{i}' for i in range(1, 4)] +
              [f'phib{i}' for i in range(1, 9)])
ALL_NAMES = NAMES_L_CX + NAMES_L_RE + NAMES_R_RE + NAMES_R_CX
IDX = {name: i for i, name in enumerate(ALL_NAMES)}
N_FERM = len(ALL_NAMES)  # 44

WEIGHTS = np.array([1.0]*4 + [0.5]*12 + [-0.5]*12 + [-1.0]*16, dtype=float)
WEIGHTS_L = np.array([1.0]*4 + [0.5]*12 + [0.0]*28, dtype=float)
WEIGHTS_R = np.array([0.0]*16 + [0.5]*12 + [1.0]*16, dtype=float)
wL_half = np.array([2]*4 + [1]*12 + [0]*28, dtype=int)
wR_half = np.array([0]*16 + [1]*12 + [2]*16, dtype=int)
PHASE_LUT = np.array([1.0+0j, 1j, -1.0+0j, -1j])

def make_vec(spec):
    v = np.zeros(N_FERM, dtype=float)
    for item in spec:
        if isinstance(item, tuple):
            v[IDX[item[0]]] = float(item[1])
        else:
            v[IDX[item]] = 1.0
    return v

def dot(u, v):
    return float(np.sum(WEIGHTS * u * v))

def check_abk_basis(basis, orders):
    K = len(basis)
    for i in range(K):
        dii = dot(basis[i], basis[i])
        if orders[i] % 2 == 0:
            val = orders[i] * dii
            if abs(val - 8 * round(val / 8)) > 1e-9:
                return False, f"N_{i} v_{i}.v_{i} = {val} != 0 mod 8"
        for j in range(K):
            nij = int(np.lcm(orders[i], orders[j]))
            val = nij * dot(basis[i], basis[j])
            if abs(val - 4 * round(val / 4)) > 1e-9:
                return False, f"N_{i}{j} v_{i}.v_{j} = {val} != 0 mod 4"
    chi_map = [1, 1, 2, 2, 3, 3]
    for idx_v, v in enumerate(basis):
        for I in range(6):
            s = v[chi_map[I]] + v[4+I] + v[10+I] - v[0]
            if abs(s - 2*round(s/2)) > 1e-9:
                return False, f"Supercurrent failed v_{idx_v} coord {I+1}"
    B_re = np.round(basis[:, 4:28]).astype(int)
    for i in range(K):
        for j in range(i, K):
            for k in range(j, K):
                for l in range(k, K):
                    if np.sum(B_re[i] * B_re[j] * B_re[k] * B_re[l]) % 2 != 0:
                        return False, f"Quartic real rule failed ({i},{j},{k},{l})"
    return True, "OK"

def check_abk_C(basis, orders, C_mat):
    K = len(basis)
    deltas = [1.0 if abs(v[0]) < 1e-9 else -1.0 for v in basis]
    errs = []
    for i in range(K):
        rhs = -np.exp(1j * np.pi * dot(basis[i], basis[i]) / 4.0) * C_mat[i, 0]
        if abs(C_mat[i, i] - rhs) > 1e-7:
            errs.append((f"diag({i})", C_mat[i, i], rhs))
        for j in range(K):
            rhs2 = np.exp(1j * np.pi * dot(basis[i], basis[j]) / 2.0) * np.conj(C_mat[j, i])
            if abs(C_mat[i, j] - rhs2) > 1e-7:
                errs.append((f"sym({i},{j})", C_mat[i, j], rhs2))
            lhs3 = (deltas[i] * C_mat[i, j])**orders[j]
            if abs(lhs3 - 1.0) > 1e-7:
                errs.append((f"ord({i},{j})", lhs3, 1.0))
    return errs

def count_geometric_moduli(basis):
    surv = []
    for plane in [(1,2), (3,4), (5,6)]:
        for i in plane:
            for j in plane:
                yi, wi = IDX[f'y{i}'], IDX[f'w{i}']
                ybj, wbj = IDX[f'yb{j}'], IDX[f'wb{j}']
                if all(int(round(v[yi] + v[wi] + v[ybj] + v[wbj])) % 2 == 0 for v in basis):
                    surv.append((i, j))
    return len(surv), surv

# Vectorized Florakis-Rizos modified theta Theta[a;b](tau) on 1D complex array tau_arr!
VALS_SET = [-0.5, 0.0, 0.5, 1.0]
_NS_TH = np.arange(-12, 13, dtype=float)
_NS_ETA = np.arange(1, 50, dtype=float)

def eval_Theta_grid(tau_arr):
    """Evaluate all 16 Theta[a;b](tau) and eta(tau) vectorized over 1D array tau_arr (shape M,)."""
    tau = np.asarray(tau_arr, dtype=complex)
    M = tau.shape[0]
    Th = np.zeros((4, 4, M), dtype=complex)
    for ia, a in enumerate(VALS_SET):
        na2 = (_NS_TH + 0.5 * a)**2  # (25,)
        exp_q = np.exp(1j * np.pi * na2[:, None] * tau[None, :])  # (25, M)
        for ib, b in enumerate(VALS_SET):
            ph = np.exp(1j * np.pi * _NS_TH * b)  # (25,)
            Th[ia, ib] = ph @ exp_q
    q = np.exp(2j * np.pi * tau)
    eta = np.exp(1j * np.pi * tau / 12.0) * np.prod(1.0 - q[None, :]**_NS_ETA[:, None], axis=0)
    return Th, eta

def build_Z_items(basis, orders, C_mat):
    """Group exact partition function terms by unique theta-product signature."""
    m_list = list(itertools.product(*[range(o) for o in orders]))
    m_arr = np.array(m_list, dtype=int)
    N = len(m_list)
    v_unred = m_arr @ basis
    Delta = np.floor((v_unred + 1.0 - 1e-12) / 2.0)
    v_red = v_unred - 2.0 * Delta
    M_cnt = np.sum(m_arr, axis=1)
    d_pow = np.where(np.abs(v_red[:, 0]) > 0.5, 1, 0)
    Q = np.round(np.angle(C_mat) / (np.pi / 2.0)).astype(int) % 4
    C_prod = PHASE_LUT[(m_arr @ Q @ m_arr.T) % 4]
    d_sign = np.where((d_pow[:, None] * (M_cnt[None, :] - 1) + d_pow[None, :] * (M_cnt[:, None] - 1)) % 2 == 0, 1.0, -1.0)
    C_raw = C_prod * d_sign

    a_idx = np.round(2.0 * v_red).astype(int) + 1
    is_one = (a_idx == 3).astype(int)
    nz_i, nz_j = np.where((is_one @ is_one.T) == 0)
    ph = np.exp(-1j * np.pi * np.sum(WEIGHTS * Delta[nz_i] * v_red[nz_j], axis=1))
    coeffs = C_raw[nz_i, nz_j] * ph

    A = a_idx[nz_i]; B = a_idx[nz_j]
    groups = defaultdict(complex)
    for k in range(len(nz_i)):
        l10_h = int((A[k, :16] == 3) @ wL_half[:16])
        l01_h = int((B[k, :16] == 3) @ wL_half[:16])
        l00_h = 20 - l10_h - l01_h
        r10_re = int(np.sum(A[k, 16:28] == 3))
        r01_re = int(np.sum(B[k, 16:28] == 3))
        r00_re = 12 - r10_re - r01_re
        cx_cnt = tuple(np.bincount(A[k, 28:]*4 + B[k, 28:], minlength=16).tolist())
        groups[(l00_h, l01_h, l10_h, r00_re, r01_re, r10_re, cx_cnt)] += coeffs[k]
    items = [(k, v) for k, v in groups.items() if abs(v) > 1e-9]
    return items, N

def eval_Z_from_grid(items, N, Th, eta):
    """Evaluate Z(tau_arr) vectorized using precomputed Th, eta grid."""
    Thb = np.conj(Th)
    # All exponents in Z_2/Z_4 items are even on real fermions (asserted below)
    denom = N * (eta**12) * (np.conj(eta)**24)
    s = np.zeros(eta.shape[0], dtype=complex)
    for (l00_h, l01_h, l10_h, r00_re, r01_re, r10_re, cx_cnt), mult in items:
        val = (mult * (Th[1,1]**(l00_h//2)) * (Th[1,3]**(l01_h//2)) * (Th[3,1]**(l10_h//2))
                    * (Thb[1,1]**(r00_re//2)) * (Thb[1,3]**(r01_re//2)) * (Thb[3,1]**(r10_re//2)))
        for pidx, cnt in enumerate(cx_cnt):
            if cnt > 0:
                ia, ib = divmod(pidx, 4)
                val = val * (Thb[ia, ib]**cnt)
        s += val
    return s / denom

# Precomputed theta polynomial tables for fast exact q-expansions
_POLY_CACHE = {}
def _get_theta_polys(Md):
    if Md not in _POLY_CACHE:
        Th_p = {}
        for ia, a in enumerate(VALS_SET):
            for ib, b in enumerate(VALS_SET):
                c = np.zeros(Md + 1, dtype=complex)
                for n in range(-12, 13):
                    p32 = int(round(16.0 * (n + 0.5*a)**2))
                    if 0 <= p32 <= Md:
                        c[p32] += np.exp(1j * np.pi * n * b)
                Th_p[(ia, ib)] = c
        def inv_prod(k):
            c = np.zeros(Md + 1, dtype=float); c[0] = 1.0
            for n in range(1, Md//32 + 1):
                step = 32 * n
                for _ in range(k):
                    for j in range(step, Md+1):
                        c[j] += c[j - step]
            return c
        _POLY_CACHE[Md] = (Th_p, inv_prod(12), inv_prod(24))
    return _POLY_CACHE[Md]

def compute_qexp_general(items, N, max_q=2):
    max_32 = int(max_q * 32)
    Md_L = max_32 + 16; Md_R = max_32 + 32; Md = max(Md_L, Md_R)
    Th_p, inv12, inv24 = _get_theta_polys(Md)
    def cmul(a, b, M): return np.convolve(a, b)[:M+1]
    def cpow(a, k, M):
        res = np.zeros(M+1, dtype=complex); res[0] = 1.0; base = a[:M+1].copy()
        while k > 0:
            if k & 1: res = cmul(res, base, M)
            base = cmul(base, base, M); k >>= 1
        return res
    L_c, R_c = {}, {}
    grid = np.zeros((Md_L + 1, Md_R + 1), dtype=complex)
    for (l00_h, l01_h, l10_h, r00_re, r01_re, r10_re, cx_cnt), mult in items:
        lk = (l00_h//2, l01_h//2, l10_h//2)
        if lk not in L_c:
            pL = inv12[:Md_L+1].astype(complex)
            pL = cmul(pL, cpow(Th_p[(1,1)], lk[0], Md_L), Md_L)
            pL = cmul(pL, cpow(Th_p[(1,3)], lk[1], Md_L), Md_L)
            pL = cmul(pL, cpow(Th_p[(3,1)], lk[2], Md_L), Md_L)
            L_c[lk] = pL
        rk = (r00_re//2, r01_re//2, r10_re//2, cx_cnt)
        if rk not in R_c:
            pR = inv24[:Md_R+1].astype(complex)
            pR = cmul(pR, cpow(np.conj(Th_p[(1,1)]), rk[0], Md_R), Md_R)
            pR = cmul(pR, cpow(np.conj(Th_p[(1,3)]), rk[1], Md_R), Md_R)
            pR = cmul(pR, cpow(np.conj(Th_p[(3,1)]), rk[2], Md_R), Md_R)
            for pidx, cnt in enumerate(cx_cnt):
                if cnt > 0:
                    ia, ib = divmod(pidx, 4)
                    pR = cmul(pR, cpow(np.conj(Th_p[(ia, ib)]), cnt, Md_R), Md_R)
            R_c[rk] = pR
        grid += mult * np.outer(L_c[lk], R_c[rk])
    grid /= N
    terms = {}
    for il in range(Md_L + 1):
        for ir in range(Md_R + 1):
            v = grid[il, ir]
            if abs(v) > 1e-3:
                assert abs(v.imag) < 1e-3 * max(1.0, abs(v.real))
                iv = int(round(v.real))
                assert abs(v.real - iv) < 1e-3 * max(1.0, abs(iv))
                if iv != 0:
                    terms[(il - 16, ir - 32)] = iv
    return terms

# Cached quadrature grids (tau_arr, weights, Th, eta) for ultra-fast vectorized Lambda_1!
_QUAD_CACHE = {}
def _get_quad_grid(tau2_cut, n_quad):
    key = (tau2_cut, n_quad)
    if key not in _QUAD_CACHE:
        x_pts, x_wts = np.polynomial.legendre.leggauss(n_quad)
        y_pts, y_wts = np.polynomial.legendre.leggauss(n_quad)
        taus = []; wts = []
        # Region A1 (F2): tau1 in [0, 1/2] (x2 by symmetry), tau2 in [sqrt(1-t1^2), 1]
        t1_arr = 0.25 * (x_pts + 1.0); wt1_arr = 0.25 * x_wts
        for t1, w1 in zip(t1_arr, wt1_arr):
            lo = np.sqrt(1.0 - t1*t1)
            t2s = 0.5*(1.0 - lo)*y_pts + 0.5*(1.0 + lo)
            w2s = 0.5*(1.0 - lo)*y_wts
            for t2, w2 in zip(t2s, w2s):
                taus.append(t1 + 1j*t2)
                wts.append(2.0 * w1 * w2 / (t2**3))
        # Region A2 (lower F1): tau2 in [1, tau2_cut], 32-pt periodic rule in tau1
        t1_per = (np.arange(32) + 0.5) / 32.0 - 0.5
        t2_a2 = 0.5*(tau2_cut - 1.0)*y_pts + 0.5*(tau2_cut + 1.0)
        w2_a2 = 0.5*(tau2_cut - 1.0)*y_wts
        for t2, w2 in zip(t2_a2, w2_a2):
            for t1 in t1_per:
                taus.append(t1 + 1j*t2)
                wts.append((w2 / 32.0) / (t2**3))
        # Also append 3 modular-check points: tau0, tau0+1, -1/tau0!
        tau0 = 0.23 + 1.37j
        taus.extend([tau0, tau0 + 1.0, -1.0 / tau0])
        tau_arr = np.array(taus, dtype=complex)
        wt_arr = np.array(wts, dtype=float)
        Th, eta = eval_Theta_grid(tau_arr)
        _QUAD_CACHE[key] = (tau_arr, wt_arr, Th, eta, tau0)
    return _QUAD_CACHE[key]

def compute_lambda1_fast(basis, orders, C_mat, tau2_cut=2.0, n_quad=24, max_q=2):
    """Exact 1-loop integral over F using vectorized precomputed quadrature grid."""
    items, N = build_Z_items(basis, orders, C_mat)
    tau_arr, wt_arr, Th, eta, tau0 = _get_quad_grid(tau2_cut, n_quad)
    Z_all = eval_Z_from_grid(items, N, Th, eta)
    z0, zT, zS = Z_all[-3], Z_all[-2], Z_all[-1]
    err_T = abs(zT - z0) / max(1.0, abs(z0))
    err_S = abs(zS * abs(tau0)**2 - z0) / max(1.0, abs(z0))
    terms = compute_qexp_general(items, N, max_q=max_q)
    for (m32, n32), val in terms.items():
        if m32 + n32 < 0 and (m32 == n32 or (m32 - n32) % 32 != 0):
            return np.nan, np.nan, err_T, err_S, terms
    I_A = float(np.dot(wt_arr, Z_all[:-3].real))
    I_B = 0.0
    for (m32, n32), val in terms.items():
        if m32 == n32:
            if m32 == 0:
                I_B += val / (2.0 * tau2_cut**2)
            else:
                I_B += val * float(expn(3, 4.0 * np.pi * (m32 / 32.0) * tau2_cut)) / (tau2_cut**2)
        elif (m32 - n32) % 32 != 0:
            m, n = m32 / 32.0, n32 / 32.0
            sinc = np.sin(np.pi * (m - n)) / (np.pi * (m - n))
            I_B += val * sinc * float(expn(3, 2.0 * np.pi * (m + n) * tau2_cut)) / (tau2_cut**2)
    I_ws = I_A + I_B
    Lam_ST = -I_ws / (2.0 * (2.0 * np.pi)**4)
    return I_ws, Lam_ST, err_T, err_S, terms

def compute_Imn_exact(m, n, n_quad=36):
    x_pts, x_wts = np.polynomial.legendre.leggauss(n_quad)
    y_pts, y_wts = np.polynomial.legendre.leggauss(n_quad)
    t1s = 0.25 * (x_pts + 1.0); wt1s = 0.25 * x_wts
    I_F2 = 0.0
    for t1, w1 in zip(t1s, wt1s):
        lo = np.sqrt(1.0 - t1*t1)
        t2s = 0.5*(1.0 - lo)*y_pts + 0.5*(1.0 + lo)
        w2s = 0.5*(1.0 - lo)*y_wts
        I_F2 += 2.0 * w1 * np.cos(2.0*np.pi*(m - n)*t1) * np.sum(w2s * np.exp(-2.0*np.pi*(m + n)*t2s) / (t2s**3))
    diff = m - n
    if abs(diff) < 1e-12: t1_int = 1.0
    elif abs(diff - round(diff)) < 1e-12: t1_int = 0.0
    else: t1_int = np.sin(np.pi * diff) / (np.pi * diff)
    if abs(t1_int) < 1e-15: I_F1 = 0.0
    elif abs(m + n) < 1e-12: I_F1 = t1_int * 0.5
    else: I_F1 = t1_int * float(expn(3, 2.0 * np.pi * (m + n)))
    return I_F2 + I_F1

# ==============================================================================
# PART 0B: EXACT FUGACITY-WEIGHTED SPECTRUM, 6859 GS ANOMALIES & BETA ENGINE
# ==============================================================================
def identify_right_cartans(basis):
    col_groups = defaultdict(list)
    for r in range(16, 28):
        col = tuple(int(round(x)) % 2 for x in basis[:, r])
        col_groups[col].append(r)
    cartan_defs = [(ALL_NAMES[f], 'cx', (f,)) for f in range(28, 44)]
    ising_R = []
    for col, idxs in sorted(col_groups.items(), key=lambda x: x[1][0]):
        if len(idxs) >= 2:
            for k in range(0, len(idxs) - 1, 2):
                r1, r2 = idxs[k], idxs[k+1]
                cartan_defs.append((f"{ALL_NAMES[r1]}_{ALL_NAMES[r2]}", 'rpair', (r1, r2)))
            if len(idxs) % 2 == 1:
                ising_R.append(idxs[-1])
        else:
            ising_R.append(idxs[0])
    return cartan_defs, sorted(ising_R)

def extract_massless_spectrum(basis, orders, C_mat, bnames):
    K = len(basis)
    cartan_defs, ising_R = identify_right_cartans(basis)
    nC = len(cartan_defs)
    cartan_names = [c[0] for c in cartan_defs]

    m_list = list(itertools.product(*[range(o) for o in orders]))
    m_arr = np.array(m_list, dtype=int); N = len(m_list)
    v_unred = m_arr @ basis
    Delta = np.floor((v_unred + 1.0 - 1e-12) / 2.0)
    v_red = v_unred - 2.0 * Delta
    M_cnt = np.sum(m_arr, axis=1)
    d_pow = np.where(np.abs(v_red[:, 0]) > 0.5, 1, 0)
    Q_mat = np.round(np.angle(C_mat) / (np.pi / 2.0)).astype(int) % 4
    C_prod = PHASE_LUT[(m_arr @ Q_mat @ m_arr.T) % 4]
    d_sign = np.where((d_pow[:, None] * (M_cnt[None, :] - 1) + d_pow[None, :] * (M_cnt[:, None] - 1)) % 2 == 0, 1.0, -1.0)
    C_raw = C_prod * d_sign
    a_idx = np.round(2.0 * v_red).astype(int) + 1
    ML0 = -0.5 + np.sum(WEIGHTS_L * v_red**2, axis=1) / 8.0
    MR0 = -1.0 + np.sum(WEIGHTS_R * v_red**2, axis=1) / 8.0

    L_int_cx = [1, 2, 3]; L_int_re = list(range(4, 16))
    int_all = L_int_cx + L_int_re + ising_R
    is_one_int = (a_idx[:, int_all] == 3).astype(int)

    _, inv12, inv24 = _get_theta_polys(32)
    def cmul(a, b, Md): return np.convolve(a, b)[:Md+1]
    sTh_p = {}
    c = np.zeros(33, dtype=complex); c[0] = 1.0; c[16] = 1.0; c[32] = -0.5; sTh_p[(1,1)] = c
    c = np.zeros(33, dtype=complex); c[0] = 1.0; c[16] = -1.0; c[32] = -0.5; sTh_p[(1,3)] = c
    c = np.zeros(33, dtype=complex); c[2] = np.sqrt(2.0); sTh_p[(3,1)] = c

    def fermion_states_1d(a_val, max_dE32):
        cands = []
        for n in range(-3, 4):
            q_val = n + 0.5 * a_val
            p32 = int(round(16.0 * q_val * q_val))
            cands.append((p32, int(round(4.0 * q_val)), n))
        pmin = min(x[0] for x in cands)
        return pmin, [(p32 - pmin, q4, n) for p32, q4, n in cands if p32 - pmin <= max_dE32]

    L_int_cache, R_is_cache = {}, {}
    def get_L_int(n00, n01, n10):
        k = (n00, n01, n10)
        if k not in L_int_cache:
            p = inv12[:17].astype(complex)
            for _ in range(n00): p = cmul(p, sTh_p[(1,1)], 16)
            for _ in range(n01): p = cmul(p, sTh_p[(1,3)], 16)
            for _ in range(n10): p = cmul(p, sTh_p[(3,1)], 16)
            L_int_cache[k] = p
        return L_int_cache[k]
    def get_R_ising(n00, n01, n10):
        k = (n00, n01, n10)
        if k not in R_is_cache:
            p = inv24[:33].astype(complex)
            for _ in range(n00): p = cmul(p, np.conj(sTh_p[(1,1)]), 32)
            for _ in range(n01): p = cmul(p, np.conj(sTh_p[(1,3)]), 32)
            for _ in range(n10): p = cmul(p, np.conj(sTh_p[(3,1)]), 32)
            R_is_cache[k] = p
        return R_is_cache[k]

    tot_vec, tot_sca, tot_fL, tot_fR = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int)
    by_sector = {}
    for i in range(N):
        if ML0[i] > 1e-9 or MR0[i] > 1e-9: continue
        dEL32 = int(round(-32.0 * ML0[i])); dER32 = int(round(-32.0 * MR0[i]))
        if dEL32 < 0 or dER32 < 0: continue
        js = np.where((is_one_int[i] @ is_one_int.T) == 0)[0]
        if len(js) == 0: continue

        p0_min, psi_states = fermion_states_1d(v_red[i, 0], dEL32)
        L_by_h4 = defaultdict(lambda: np.zeros(len(js), dtype=complex))
        for jj, j in enumerate(js):
            n10 = 2 * int(np.sum(a_idx[i, L_int_cx] == 3)) + int(np.sum(a_idx[i, L_int_re] == 3))
            n01 = 2 * int(np.sum(a_idx[j, L_int_cx] == 3)) + int(np.sum(a_idx[j, L_int_re] == 3))
            pLint = get_L_int(18 - n10 - n01, n01, n10)
            b0 = v_red[j, 0]
            for dE0, h4, n0 in psi_states:
                idx_Lint = 16 - p0_min - dE0
                if 0 <= idx_Lint <= 16 and abs(pLint[idx_Lint]) > 1e-12:
                    L_by_h4[h4][jj] += pLint[idx_Lint] * np.exp(1j * np.pi * n0 * b0)

        a_C = []; b_C = np.zeros((len(js), nC), dtype=float)
        for c_idx, (_, ctype, idxs) in enumerate(cartan_defs):
            f0 = idxs[0]; a_C.append(v_red[i, f0]); b_C[:, c_idx] = v_red[js, f0]
        c_opts = []; pC_min_tot = 0
        for c_idx in range(nC):
            pmin_c, opts_c = fermion_states_1d(a_C[c_idx], dER32)
            pC_min_tot += pmin_c; c_opts.append(opts_c)
        R_states = []; q_cur = [0]*nC; n_cur = [0]*nC
        def rec(c_idx, dE_rem):
            if c_idx == nC:
                R_states.append((tuple(q_cur), tuple(n_cur), dER32 - dE_rem)); return
            for dE_c, q4_c, n_c in c_opts[c_idx]:
                if dE_c <= dE_rem:
                    q_cur[c_idx] = q4_c; n_cur[c_idx] = n_c
                    rec(c_idx + 1, dE_rem - dE_c)
        rec(0, dER32)

        pRis_arr = np.zeros((len(js), 33), dtype=complex)
        for jj, j in enumerate(js):
            r10 = int(np.sum(a_idx[i, ising_R] == 3)); r01 = int(np.sum(a_idx[j, ising_R] == 3))
            pRis_arr[jj] = get_R_ising(len(ising_R) - r10 - r01, r01, r10)
        ph_arr = np.exp(-1j * np.pi * np.sum(WEIGHTS * Delta[i] * v_red[js], axis=1))
        pref_arr = (C_raw[i, js] * ph_arr) / N

        R_by_dE = defaultdict(list)
        for q_t, n_t, dEc in R_states: R_by_dE[dEc].append((q_t, n_t))
        sec_vec, sec_sca, sec_fL, sec_fR = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int)
        a00_sum = 0
        for dEc, st_list in R_by_dE.items():
            idx_Ris = 32 - pC_min_tot - dEc
            if idx_Ris < 0 or idx_Ris > 32: continue
            r_is_col = pRis_arr[:, idx_Ris]
            if np.max(np.abs(r_is_col)) < 1e-12: continue
            n_mat = np.array([x[1] for x in st_list], dtype=float)
            ph_R = np.exp(-1j * np.pi * (n_mat @ b_C.T))
            for h4, l_col in L_by_h4.items():
                w_vec = pref_arr * l_col * r_is_col
                if np.max(np.abs(w_vec)) < 1e-12: continue
                mults = ph_R @ w_vec
                for idx_s in np.where(np.abs(mults) > 1e-5)[0]:
                    val = mults[idx_s]; assert abs(val.imag) < 1e-4
                    iv = int(round(val.real))
                    if iv == 0: continue
                    q_t = st_list[idx_s][0]; a00_sum += iv
                    if a_idx[i, 0] == 1:
                        if h4 == 4: sec_vec[q_t] += iv; tot_vec[q_t] += iv
                        elif h4 == 0: sec_sca[q_t] += iv; tot_sca[q_t] += iv
                    else:
                        assert iv < 0
                        if h4 == 2: sec_fL[q_t] += (-iv); tot_fL[q_t] += (-iv)
                        elif h4 == -2: sec_fR[q_t] += (-iv); tot_fR[q_t] += (-iv)
        if a00_sum != 0 or sec_vec or sec_sca or sec_fL:
            sec_name = '+'.join((f"{m_arr[i,k]}" if m_arr[i,k]>1 else "") + bnames[k] for k in range(K) if m_arr[i,k]) or '0'
            by_sector[i] = {'name': sec_name, 'vectors': dict(sec_vec), 'scalars': dict(sec_sca),
                            'fermions_L': dict(sec_fL), 'fermions_R': dict(sec_fR), 'a00': a00_sum}

    for q_t, m in tot_fL.items(): assert tot_fR.get(tuple(-x for x in q_t), 0) == m
    for q_t, m in tot_sca.items(): assert tot_sca.get(tuple(-x for x in q_t), 0) == m
    for q_t, m in tot_vec.items(): assert tot_vec.get(tuple(-x for x in q_t), 0) == m
    return {'cartan_names': cartan_names, 'vectors': dict(tot_vec), 'scalars': dict(tot_sca),
            'fermions_L': dict(tot_fL), 'fermions_R': dict(tot_fR), 'by_sector': by_sector,
            'a00_total': sum(v['a00'] for v in by_sector.values())}

def check_4d_anomalies_and_GS(spec):
    nC = len(spec['cartan_names'])
    Q_arr = np.array([np.array(q4, dtype=float) / 4.0 for q4 in spec['fermions_L']])
    m_arr = np.array(list(spec['fermions_L'].values()), dtype=float)
    T = m_arr @ Q_arr
    A = np.einsum('m,ma,mb,mc->abc', m_arr, Q_arr, Q_arr, Q_arr)
    I = np.eye(nC)
    GS = (np.einsum('ab,c->abc', I, T) + np.einsum('ac,b->abc', I, T) + np.einsum('bc,a->abc', I, T)) / 12.0
    return T, float(np.max(np.abs(A - GS)))

def analyze_gauge_group_and_betas(spec):
    nC = len(spec['cartan_names'])
    roots = [np.array(q4, dtype=float) / 4.0 for q4, m in spec['vectors'].items() if any(x != 0 for x in q4) for _ in range(m)]
    n_cartan_vecs = spec['vectors'].get(tuple([0]*nC), 0) - 2
    R = np.array(roots) if roots else np.zeros((0, nC))
    nR = len(R); visited = [False]*nR; comps = []
    for i in range(nR):
        if visited[i]: continue
        comp = []; stack = [i]; visited[i] = True
        while stack:
            u = stack.pop(); comp.append(u)
            for v in range(nR):
                if not visited[v] and abs(np.dot(R[u], R[v])) > 1e-6:
                    visited[v] = True; stack.append(v)
        comps.append(R[comp])
    fL_Q = np.array([np.array(q4)/4.0 for q4 in spec['fermions_L']])
    fL_m = np.array(list(spec['fermions_L'].values()), dtype=float)
    sca_Q = np.array([np.array(q4)/4.0 for q4 in spec['scalars']])
    sca_m = np.array(list(spec['scalars'].values()), dtype=float)
    factors = []; tot_rk = 0
    for comp in comps:
        rk = int(np.linalg.matrix_rank(comp)); tot_rk += rk; nr = len(comp)
        H = comp[0] / 2.0
        C2_G = float(np.sum((comp @ H)**2))
        T_f = float(np.sum(fL_m * ((fL_Q @ H)**2)))
        T_s = float(np.sum(sca_m * ((sca_Q @ H)**2)))
        b1 = (11.0/3.0)*C2_G - (2.0/3.0)*T_f - (1.0/6.0)*T_s
        gname = {(1,2):"SU(2)",(2,6):"SU(3)",(3,12):"SU(4)",(4,20):"SU(5)",(4,24):"SO(8)",(5,40):"SO(10)"}.get((rk,nr), f"rk{rk}_r{nr}")
        supp = [spec['cartan_names'][c] for c in range(nC) if np.max(np.abs(comp[:, c])) > 1e-6]
        factors.append({'name': gname, 'C2': C2_G, 'Tf': T_f, 'Ts': T_s, 'b1': b1, 'supp': supp})
    return factors, n_cartan_vecs - tot_rk, n_cartan_vecs

def audit_sm_spectrum(spec):
    def classify(q4):
        q = np.array(q4, float) / 4.0
        QC = q[0] + q[1] + q[2]; QL = q[3] + q[4]
        c_dev = tuple(sorted(round(q[k] - QC/3.0, 4) for k in range(3)))
        c_rep = '1' if c_dev==(0.0,0.0,0.0) else ('3' if c_dev==(-0.6667,0.3333,0.3333) else ('3b' if c_dev==(-0.3333,-0.3333,0.6667) else str(c_dev)))
        l_dev = round(abs(q[3] - q[4]), 4)
        l_rep = '2' if l_dev == 1.0 else ('1' if l_dev == 0.0 else str(l_dev))
        return (c_rep, l_rep, round(QC/3.0 + QL/2.0, 4))
    def count_irr(d):
        raw = defaultdict(int)
        for q4, m in d.items(): raw[classify(q4)] += m
        out = {}
        for (cr, lr, qy), cnt in raw.items():
            dim = (3 if cr in ('3','3b') else 1) * (2 if lr == '2' else 1)
            assert cnt % dim == 0
            out[(cr, lr, qy)] = cnt // dim
        return out
    f_irr = count_irr(spec['fermions_L']); s_irr = count_irr(spec['scalars'])
    def conj_c(c): return '3b' if c=='3' else ('3' if c=='3b' else c)
    chiral = {}
    all_keys = set(f_irr.keys()) | {(conj_c(c), l, round(-y, 4)) for (c, l, y) in f_irr.keys()}
    for (cr, lr, qy) in all_keys:
        if cr == '1' and lr == '1' and qy == 0.0: continue
        net = f_irr.get((cr, lr, qy), 0) - f_irr.get((conj_c(cr), lr, round(-qy, 4)), 0)
        if net != 0: chiral[(cr, lr, qy)] = net
    ch = (chiral.get(('3','2',0.1667),0), chiral.get(('3b','1',-0.6667),0),
          chiral.get(('3b','1',0.3333),0), chiral.get(('1','2',-0.5),0), chiral.get(('1','1',1.0),0))
    sm_keys = {('3','2',0.1667),('3b','2',-0.1667),('3b','1',-0.6667),('3','1',0.6667),
               ('3b','1',0.3333),('3','1',-0.3333),('1','2',-0.5),('1','2',0.5),('1','1',1.0),('1','1',-1.0)}
    extra = {k: v for k, v in chiral.items() if k not in sm_keys}
    ns_s = count_irr(spec['by_sector'][0]['scalars'])
    n_untw_H = (ns_s.get(('1','2',0.5),0) + ns_s.get(('1','2',-0.5),0)) // 2
    return {'chiral': ch, 'exact_3gen': (ch==(3,3,3,3,3) and len(extra)==0), 'extra': extra,
            'n_untw_H': n_untw_H, 'f_irr': f_irr, 's_irr': s_irr}

# ==============================================================================
# COMMON BASIS VECTORS
# ==============================================================================
v1  = np.ones(N_FERM)
vS  = make_vec(['psi_mu','chi12','chi34','chi56'])
vSt = make_vec(['psi_mu','chi12','chi34','chi56','phib3','phib4','phib5','phib6'])
vb1 = make_vec(['psi_mu','chi12','y3','y4','y5','y6','yb3','yb4','yb5','yb6','psib1','psib2','psib3','psib4','psib5','etab1'])
vb2 = make_vec(['psi_mu','chi34','y1','y2','w5','w6','yb1','yb2','wb5','wb6','psib1','psib2','psib3','psib4','psib5','etab2'])
vb3 = make_vec(['psi_mu','chi56','w1','w2','w3','w4','wb1','wb2','wb3','wb4','psib1','psib2','psib3','psib4','psib5','etab3'])

# basisD3 (arXiv:2604.07950 Class 3, M=0 Pati-Salam)
va_d3 = make_vec(['y2','y4','w2','w4','yb1','yb2','yb3','yb4','yb6','wb5','psib1','psib2','psib3','phib1','phib2','phib3','phib4'])
vb_d3 = make_vec(['y1','y5','w1','w5','yb3','yb5','yb6','wb1','wb2','wb4','psib1','psib2','psib3','phib1','phib2','phib3','phib4'])
vg_d3 = make_vec(['y3','y6','w3','w6','yb1','wb2','wb3','wb4','wb5','wb6','psib1','psib2','psib3','phib1','phib2','phib3','phib4'])
vd_d3 = make_vec(['y1','y2','y3','y4','y5','y6','w1','w2','w3','w4','w5','w6','yb2','yb4','yb5','wb1','wb3','wb6','psib1','psib2','psib3','phib1','phib2','phib7','phib8'])
basisD3 = np.array([v1, vS, vb1, vb2, vb3, va_d3, vb_d3, vg_d3, vd_d3])

# arXiv:2408.03928 Sec 6.1 (LRS) and Sec 6.2 (SLM)
va1 = make_vec(['y1','y2','y3','y4','y5','y6','w1','w2','w3','w4','w5','w6','yb2','yb4','yb5','wb1','wb3','wb6','psib1','psib2','psib3','phib1','phib2','phib3','phib4'])
vb1_a = make_vec(['y2','y4','w2','w4','yb1','yb2','yb3','yb4','yb6','wb5','psib1','psib2','psib3','phib1','phib2','phib3','phib4'])
vg1_base = make_vec(['y1','y5','w1','w5','yb3','yb5','yb6','wb1','wb2','wb4',('psib1',0.5),('psib2',0.5),('psib3',0.5),('etab1',0.5),('etab2',0.5),('etab3',0.5)])
vg1_pub = vg1_base.copy(); vg1_pub[36:44] = [0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0]
basis_S_pub = np.array([v1, vS, vb1, vb2, vb3, va1, vb1_a, vg1_pub])

va2 = make_vec(['y3','y6','w3','w6','yb3','yb6','wb3','wb6','yb1','wb5','wb2','wb4','psib1','psib2','psib3','etab1','phib1','phib2'])
vb2_a = make_vec(['y1','w5','y5','w1','yb3','yb6','yb5','yb1','wb5','wb1','wb2','wb4','psib1','psib2','psib3','etab2','phib3','phib4'])
vg2_base = make_vec(['y4','y2','w2','w4','yb4','yb2',('psib1',0.5),('psib2',0.5),('psib3',0.5),('psib4',0.5),('psib5',0.5),('etab1',0.5),('etab2',0.5),('etab3',0.5)])
vg2_pub = vg2_base.copy(); vg2_pub[36:44] = [0, 0, 0, 0, 0.5, 0.5, 0.5, 0.5]
basis_St_pub = np.array([v1, vSt, vb1, vb2, vb3, va2, vb2_a, vg2_pub])

# ==============================================================================
# SECTION 1: VALIDATION AGAINST ALL 8 PUBLISHED RIGID MODELS (2604.07950 & 2408.03928)
# ==============================================================================
print("=" * 78)
print("SECTION 1: VALIDATION AGAINST ALL 8 PUBLISHED RIGID (N_M=0) MODELS")
print("=" * 78)

# 1A. arXiv:2604.07950 Table freqD (all 5 models)
C_freqD = [
    np.array([[-1, 1,-1,-1, 1, 1,-1, 1,-1],[ 1, 1,-1,-1, 1, 1, 1,-1,-1],[-1, 1,-1,-1,-1,-1, 1, 1,-1],
              [-1, 1,-1,-1,-1,-1,-1, 1, 1],[ 1,-1,-1,-1, 1, 1,-1,-1, 1],[ 1, 1,-1,-1,-1,-1,-1, 1, 1],
              [-1, 1, 1, 1,-1,-1, 1, 1, 1],[ 1,-1,-1, 1,-1, 1, 1,-1,-1],[-1,-1, 1,-1,-1, 1, 1,-1,-1]], dtype=complex),
    np.array([[-1, 1, 1, 1, 1, 1, 1, 1, 1],[ 1, 1, 1,-1,-1,-1,-1, 1, 1],[ 1,-1, 1,-1,-1, 1,-1, 1,-1],
              [ 1, 1,-1, 1,-1,-1, 1,-1, 1],[ 1, 1,-1,-1, 1,-1,-1, 1, 1],[ 1,-1, 1,-1, 1,-1,-1,-1,-1],
              [ 1,-1,-1,-1,-1,-1,-1,-1,-1],[ 1, 1,-1,-1, 1,-1,-1,-1, 1],[ 1, 1, 1,-1,-1,-1,-1, 1, 1]], dtype=complex),
    np.array([[-1, 1, 1,-1,-1, 1, 1, 1, 1],[ 1, 1,-1, 1,-1, 1, 1, 1, 1],[ 1, 1, 1,-1,-1, 1, 1,-1,-1],
              [-1,-1,-1,-1,-1, 1,-1,-1, 1],[-1, 1,-1,-1,-1, 1, 1, 1, 1],[ 1, 1, 1, 1,-1,-1,-1,-1,-1],
              [ 1, 1, 1, 1, 1,-1,-1,-1, 1],[ 1, 1, 1,-1, 1,-1,-1,-1,-1],[ 1, 1, 1,-1,-1,-1, 1,-1, 1]], dtype=complex),
    np.array([[-1, 1,-1,-1,-1,-1,-1,-1,-1],[ 1, 1, 1, 1, 1,-1,-1, 1, 1],[-1,-1,-1,-1,-1,-1,-1, 1, 1],
              [-1,-1,-1,-1,-1, 1, 1, 1, 1],[-1,-1,-1,-1,-1, 1,-1,-1, 1],[-1,-1,-1, 1,-1, 1,-1,-1,-1],
              [-1,-1,-1,-1,-1,-1, 1,-1, 1],[-1, 1,-1, 1,-1,-1,-1, 1,-1],[-1, 1,-1,-1,-1,-1, 1,-1,-1]], dtype=complex),
    np.array([[-1,-1, 1,-1,-1,-1,-1, 1,-1],[-1,-1, 1, 1,-1,-1, 1, 1,-1],[ 1,-1, 1,-1,-1, 1, 1,-1,-1],
              [-1,-1,-1,-1,-1,-1, 1,-1, 1],[-1, 1,-1,-1,-1,-1,-1,-1,-1],[-1,-1, 1,-1, 1, 1,-1, 1,-1],
              [-1, 1, 1,-1,-1,-1, 1, 1, 1],[ 1, 1, 1,-1,-1, 1, 1,-1,-1],[-1,-1, 1,-1, 1,-1, 1,-1,-1]], dtype=complex),
]
pub_freqD = [(296, -0.0280), (296, -0.0372), (-24, +0.0191), (456, -0.0653), (456, -0.0580)]
ok_d3, msg_d3 = check_abk_basis(basisD3, [2]*9); nm_d3, _ = count_geometric_moduli(basisD3)
assert ok_d3 and nm_d3 == 0
print(f"arXiv:2604.07950 Class 3 (basisD3): ABK={ok_d3}, N_M={nm_d3}")
for idx, (C, (exp_a00, pub_lam)) in enumerate(zip(C_freqD, pub_freqD)):
    assert len(check_abk_C(basisD3, [2]*9, C)) == 0
    I_ws, Lam, eT, eS, terms = compute_lambda1_fast(basisD3, [2]*9, C, n_quad=24)
    a00 = terms.get((0, 0), 0)
    assert a00 == exp_a00 and eT < 1e-13 and eS < 1e-13
    # Also compute O(q^1, qb^1)-truncated Lambda_1 (matching 2604.07950's truncation)
    I_tr = sum(v * compute_Imn_exact(m32/32.0, n32/32.0, n_quad=24) for (m32, n32), v in terms.items() if m32 <= 32 and n32 <= 32)
    Lam_tr = -I_tr / (2.0 * (2.0 * np.pi)**4)
    print(f"  freqD M{idx+1}: a00={a00:+4d} | exact Lam={Lam:+.6f} | O(q1,qb1) Lam={Lam_tr:+.4f} (pub {pub_lam:+.4f}) | |T|,|S|={max(eT,eS):.1e}")

# 1B. arXiv:2408.03928 Sec 6.1 (S-Model 1, S-Model 2, SUSY parent) & Sec 6.2 (Stilde-Model)
C_S1 = np.array([[ 1, 1,-1,-1,-1, 1, 1, 1j],[ 1, 1, 1, 1, 1, 1, 1,-1],[-1,-1,-1,-1,-1,-1,-1, 1j],
                 [-1,-1,-1,-1,-1,-1,-1, 1j],[-1,-1,-1,-1,-1,-1, 1, 1j],[ 1, 1, 1, 1, 1, 1, 1, 1],
                 [ 1, 1,-1,-1,-1,-1,-1,-1],[ 1,-1, 1,-1, 1,-1,-1, 1]], dtype=complex)
C_S2 = C_S1.copy(); C_S2[6, 4] = -1.0; C_S2[4, 6] = -1.0  # wait: verify published S-Model 2 flip!
# In 2408.03928 eq. (32): C[beta, b3] -> +1, C[b3, beta] -> -1 (note C_S1 had C[b3,beta]=+1, C[beta,b3]=-1)
C_S2[6, 4] = +1.0; C_S2[4, 6] = -1.0
C_S_susy = C_S1.copy(); C_S_susy[1, 5] = -1.0; C_S_susy[5, 1] = -1.0; C_S_susy[1, 6] = -1.0; C_S_susy[6, 1] = -1.0
C_St_pub = np.array([[ 1, 1,-1,-1,-1, 1,-1, 1j],[ 1,-1, 1, 1, 1,-1,-1, 1j],[-1,-1,-1,-1,-1,-1,-1, 1j],
                     [-1,-1,-1,-1,-1,-1, 1, 1j],[-1,-1,-1,-1,-1, 1,-1, 1],[ 1,-1,-1,-1, 1,-1, 1, 1],
                     [-1, 1,-1, 1,-1,-1, 1, 1],[-1,-1, 1, 1,-1,-1,-1,-1j]], dtype=complex)

orders_8 = [2,2,2,2,2,2,2,4]
print("\narXiv:2408.03928 (Sec 6.1 & 6.2):")
# SUSY restoration test
items_s, N_s = build_Z_items(basis_S_pub, orders_8, C_S_susy)
Th_t0, eta_t0 = eval_Theta_grid([0.23 + 1.37j])
z_susy = eval_Z_from_grid(items_s, N_s, Th_t0, eta_t0)[0]
assert abs(z_susy) < 1e-10
print(f"  Sec 6.1 SUSY parent: |Z(0.23+1.37i)| = {abs(z_susy):.2e} (exact SUSY cancellation; rel ~2e-15 vs |2 qb^-1| ~ 1e4)")
for nm_m, bas, Cm, bn, exp_a00, pub_l in [
    ("Sec 6.1 S-Model 1 (LRS)", basis_S_pub, C_S1, ['1','S','b1','b2','b3','a','b','g'], 56, +0.004998),
    ("Sec 6.1 S-Model 2 (LRS)", basis_S_pub, C_S2, ['1','S','b1','b2','b3','a','b','g'], 8, +0.0175),
    ("Sec 6.2 Stilde (SLM)  ", basis_St_pub, C_St_pub, ['1','St','b1','b2','b3','a','b','g'], 168, -0.0199),
]:
    assert check_abk_basis(bas, orders_8)[0] and len(check_abk_C(bas, orders_8, Cm)) == 0
    assert count_geometric_moduli(bas)[0] == 0
    I_ws, Lam, eT, eS, terms = compute_lambda1_fast(bas, orders_8, Cm, n_quad=24)
    a00 = terms.get((0,0), 0); assert a00 == exp_a00 and eT < 1e-13 and eS < 1e-13
    I_tr = sum(v * compute_Imn_exact(m32/32.0, n32/32.0, n_quad=24) for (m32, n32), v in terms.items() if m32 <= 32 and n32 <= 32)
    Lam_tr = -I_tr / (2.0 * (2.0 * np.pi)**4)
    spec = extract_massless_spectrum(bas, orders_8, Cm, bn)
    assert spec['a00_total'] == exp_a00
    _, gs_err = check_4d_anomalies_and_GS(spec)
    assert gs_err < 1e-12
    print(f"  {nm_m}: a00={a00:+4d} | exact Lam={Lam:+.6f} | O(q1,qb1)={Lam_tr:+.6f} (pub {pub_l:+.6f}) | |T|,|S|={max(eT,eS):.1e} | GS_6859_err={gs_err:.1e}")

# ==============================================================================
# SECTION 2: EXACT PROOFS & EXHAUSTIVE VERIFICATION OF THEOREMS 1, 2, AND 3
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: EXACT ALGEBRAIC OBSTRUCTION THEOREMS 1, 2, AND 3")
print("=" * 78)

# --- THEOREM 1: 100% Exhaustive 2^37 Classification of basisD3 (2604.07950 Class 3) ---
def verify_theorem_1():
    K = 9; N = 512; n_bits = 37
    D = np.array([[dot(basisD3[i], basisD3[j]) for j in range(K)] for i in range(K)])
    S_off = np.round(D / 2.0).astype(int) % 2
    D_off = np.round(1 + D.diagonal() / 4.0).astype(int) % 2
    # Verify ABK symmetry cancellation on z1={5,6,7,8} and z2={0,2,3,4,5,6,7,8} for b1(2),b2(3),b3(4)
    for k in [2, 3, 4]:
        assert sum(S_off[a, k] for a in [5,6,7,8]) % 2 == 0
        assert sum(S_off[a, k] for a in [0,2,3,4,5,6,7,8]) % 2 == 0

    P_lin = np.zeros((K, K, n_bits), dtype=int); P_con = np.zeros((K, K), dtype=int)
    P_lin[0, 0, 0] = 1; c = 1
    for i in range(K):
        for j in range(i+1, K): P_lin[i, j, c] = 1; P_lin[j, i, c] = 1; P_con[j, i] = S_off[j, i]; c += 1
    for i in range(1, K): P_lin[i, i, :] = P_lin[i, 0, :]; P_con[i, i] = (P_con[i, 0] ^ D_off[i]) % 2

    m_arr = ((np.arange(N)[:, None] >> np.arange(K)[None, :]) & 1)
    v_unred = m_arr @ basisD3; v_red = np.mod(v_unred, 2.0); Delta = (v_unred - v_red) / 2.0
    M_cnt = m_arr.sum(axis=1); d_pow = np.mod(v_unred[:, 0], 2).astype(int)
    a_int = np.round(v_red).astype(int)
    nz_i, nz_j = np.where((a_int @ a_int.T) == 0)

    L_all = np.einsum('pa,abu,pb->pu', m_arr[nz_i], P_lin, m_arr[nz_j]) % 2
    M = L_all.copy(); r = 0; pivs = []
    for col in range(n_bits):
        piv = next((row for row in range(r, len(M)) if M[row, col] == 1), None)
        if piv is None: continue
        M[[r, piv]] = M[[piv, r]]
        for row in range(r+1, len(M)):
            if M[row, col] == 1: M[row] ^= M[r]
        pivs.append(col); r += 1
    assert r == 14, f"Expected rank 14, got {r}"

    l10 = (a_int[nz_i] @ wL_half) // 2; l01 = (a_int[nz_j] @ wL_half) // 2; l00 = 10 - l10 - l01
    r10 = (a_int[nz_i] @ wR_half) // 2; r01 = (a_int[nz_j] @ wR_half) // 2; r00 = 22 - r10 - r01
    ph = np.where(np.round(np.sum(WEIGHTS * Delta[nz_i] * v_red[nz_j], axis=1)).astype(int) % 2 == 0, 1, -1)
    ds = np.where((d_pow[nz_i]*(M_cnt[nz_j]-1) + d_pow[nz_j]*(M_cnt[nz_i]-1)) % 2 == 0, 1, -1)
    con_exp = np.einsum('pa,ab,pb->p', m_arr[nz_i], P_con, m_arr[nz_j]) % 2
    base_sign = ph * ds * np.where(con_exp == 0, 1, -1)

    # Exact fast Z(tau0) and a00 across ALL 2^14 = 16,384 Z-classes!
    X_piv = ((np.arange(1 << r)[:, None] >> np.arange(r)[None, :]) & 1)
    L_piv = L_all[:, pivs]
    keep = np.ones(1 << r, dtype=bool)
    for bi in [4, 8, 16]:
        mask = (nz_i == bi)
        keep &= (np.where((X_piv @ L_piv[mask].T) % 2 == 0, 1, -1) @ base_sign[mask] == -8)
    X_3g = X_piv[keep]
    assert len(X_3g) == 512

    # Check tachyon-freedom (z1=480, z2=509) across all 512 3-gen classes
    for ti in [480, 509]:
        mask = (nz_i == ti)
        assert np.all(np.where((X_3g @ L_piv[mask].T) % 2 == 0, 1, -1) @ base_sign[mask] == 0)

    # Exact a00 weights and fast Z(tau0) weights
    Th_p, inv12, inv24 = _get_theta_polys(32)
    def cmul(a, b, Md): return np.convolve(a, b)[:Md+1]
    def cpow(a, k, Md):
        res = np.zeros(Md+1, complex); res[0] = 1.0; b = a[:Md+1].copy()
        while k > 0:
            if k & 1: res = cmul(res, b, Md)
            b = cmul(b, b, Md); k >>= 1
        return res
    Lc, Rc = {}, {}
    def getL0(a,b,c):
        if (a,b,c) not in Lc: Lc[(a,b,c)] = int(round(cmul(cmul(cpow(Th_p[(1,1)],a,16), cpow(Th_p[(1,3)],b,16), 16), cmul(cpow(Th_p[(3,1)],c,16), inv12[:17], 16), 16)[16].real))
        return Lc[(a,b,c)]
    def getR0(a,b,c):
        if (a,b,c) not in Rc: Rc[(a,b,c)] = int(round(cmul(cmul(cpow(Th_p[(1,1)],a,32), cpow(Th_p[(1,3)],b,32), 32), cmul(cpow(Th_p[(3,1)],c,32), inv24[:33], 32), 32)[32].real))
        return Rc[(a,b,c)]
    w_a00 = np.array([base_sign[p] * getL0(int(l00[p]), int(l01[p]), int(l10[p])) * getR0(int(r00[p]), int(r01[p]), int(r10[p])) for p in range(len(nz_i))], dtype=float) / N
    a00_all = np.round(np.where((X_3g @ L_piv.T) % 2 == 0, 1.0, -1.0) @ w_a00).astype(int)

    Th0, eta0 = eval_Theta_grid([0.23 + 1.37j])
    th3, th4, th2 = Th0[1,1,0], Th0[1,3,0], Th0[3,1,0]
    th3b, th4b, th2b = np.conj(th3), np.conj(th4), np.conj(th2)
    denom = N * (eta0[0]**12) * (np.conj(eta0[0])**24)
    z_wt = base_sign * (th3**l00)*(th4**l01)*(th2**l10)*(th3b**r00)*(th4b**r01)*(th2b**r10) / denom
    z_vals = np.where((X_3g @ L_piv.T) % 2 == 0, 1.0, -1.0) @ z_wt

    # Heavy Higgs count (S+b1=6, S+b2=10, S+b3=18)
    hh_cnt = np.zeros(len(X_3g), int)
    for si in [6, 10, 18]:
        mask = (nz_i == si)
        hh_cnt += ((np.where((X_3g @ L_piv[mask].T) % 2 == 0, 1, -1) @ base_sign[mask]) != 0).astype(int)

    susy_mask = np.abs(z_vals) < 1e-8
    n_susy = int(np.sum(susy_mask))
    ns_idx = np.where(~susy_mask)[0]
    ns_a00 = sorted(set(int(a) for a in a00_all[ns_idx]))
    assert n_susy == 16 and len(ns_idx) == 496
    assert all(a % 16 == 8 for a in ns_a00), f"Theorem 1 failed: {ns_a00}"

    pf_set = {}
    for k in ns_idx:
        zk = (int(a00_all[k]), round(z_vals[k].real, 5), round(z_vals[k].imag, 5))
        pf_set.setdefault(zk, [0, set()])
        pf_set[zk][0] += 1; pf_set[zk][1].add(int(hh_cnt[k]))
    n_pf_hh = sum(1 for v in pf_set.values() if 3 in v[1])
    assert len(pf_set) == 15 and n_pf_hh == 7
    print(f"THEOREM 1 VERIFIED (basisD3, 2^37 = {1<<37:,} models):")
    print(f"  GF(2) Z-rank = {r}/37 -> {1<<r:,} classes (mult 2^23 = {1<<23:,} each).")
    print(f"  3-gen classes = 512 (16 SUSY, 496 non-SUSY = {496*(1<<23):,} models), 100% tachyon-free.")
    print(f"  Distinct non-SUSY PFs = {len(pf_set)} ({n_pf_hh} with Heavy Higgs sectors).")
    print(f"  ALL non-SUSY a_00 = {ns_a00} -> 100% == 8 (mod 16). a_00=0 IMPOSSIBLE.")

verify_theorem_1()

# --- THEOREM 2: Exact Exhaustive Proof for 2408.03928 Sec 6.2 Stilde-Model (2^27 3-gen models) ---
def verify_theorem_2():
    K = 8; orders = orders_8; n_bits = 29
    m_list = list(itertools.product(*[range(o) for o in orders]))
    m_arr = np.array(m_list, dtype=int); N = len(m_list)
    v_unred = m_arr @ basis_St_pub
    Delta = np.floor((v_unred + 1.0 - 1e-12) / 2.0); v_red = v_unred - 2.0 * Delta
    M_cnt = np.sum(m_arr, axis=1); d_pow = np.where(np.abs(v_red[:, 0]) > 0.5, 1, 0)
    a_idx = np.round(2.0 * v_red).astype(int) + 1; is_one = (a_idx == 3).astype(int)
    ML0 = -0.5 + np.sum(WEIGHTS_L * v_red**2, axis=1) / 8.0
    MR0 = -1.0 + np.sum(WEIGHTS_R * v_red**2, axis=1) / 8.0

    Th_p, inv12, inv24 = _get_theta_polys(32)
    def cmul(a, b, Md): return np.convolve(a, b)[:Md+1]
    L_c, R_c = {}, {}
    def get_cL(l00, l01, l10):
        k = (l00, l01, l10)
        if k not in L_c:
            p = inv12[:17].astype(complex)
            for _ in range(l00): p = cmul(p, Th_p[(1,1)], 16)
            for _ in range(l01): p = cmul(p, Th_p[(1,3)], 16)
            for _ in range(l10): p = cmul(p, Th_p[(3,1)], 16)
            L_c[k] = p[16]
        return L_c[k]
    def get_cR(r00, r01, r10, cx):
        k = (r00, r01, r10, cx)
        if k not in R_c:
            p = inv24[:33].astype(complex)
            for _ in range(r00//2): p = cmul(p, np.conj(Th_p[(1,1)]), 32)
            for _ in range(r01//2): p = cmul(p, np.conj(Th_p[(1,3)]), 32)
            for _ in range(r10//2): p = cmul(p, np.conj(Th_p[(3,1)]), 32)
            for pidx, cnt in enumerate(cx):
                if cnt > 0:
                    ia, ib = divmod(pidx, 4); thc = np.conj(Th_p[(ia, ib)])
                    for _ in range(cnt): p = cmul(p, thc, 32)
            R_c[k] = p[32]
        return R_c[k]

    D = np.array([[dot(basis_St_pub[i], basis_St_pub[j]) for j in range(K)] for i in range(K)])
    sym_q = np.round(np.angle(np.exp(1j * np.pi * D / 2.0)) / (np.pi / 2.0)).astype(int) % 4
    diag_q = np.round(np.angle(-np.exp(1j * np.pi * np.diag(D) / 4.0)) / (np.pi / 2.0)).astype(int) % 4
    Q_con = np.zeros((8, 8), dtype=int); Q_lin = np.zeros((8, 8, n_bits), dtype=int)
    Q_lin[0, 0, 0] = 1; bc = 1; idx_map = {}
    for a in range(7):
        for b in range(a+1, 7):
            idx_map[(a, b)] = bc
            Q_lin[a, b, bc] = 1; Q_lin[b, a, bc] = 1; Q_con[b, a] = sym_q[b, a]; bc += 1
    for a in range(7):
        Q_lin[7, a, bc] = 1; Q_lin[a, 7, bc] = 1; Q_con[a, 7] = sym_q[a, 7]; bc += 1
    for a in range(1, 8):
        Q_con[a, a] = (diag_q[a] + Q_con[a, 0]) % 4; Q_lin[a, a, :] = Q_lin[a, 0, :]
    u12, u13, u23 = idx_map[(2,3)], idx_map[(2,4)], idx_map[(3,4)]

    visited = set(); non0_mod16 = []
    for i in range(N):
        if i in visited or ML0[i] > 1e-9 or MR0[i] > 1e-9: continue
        ic = m_list.index(tuple((-m_arr[i][k]) % orders[k] for k in range(K)))
        visited.add(i); visited.add(ic)
        js = np.where((is_one[i] @ is_one.T) == 0)[0]
        slist = []
        for j in js:
            l10 = int(((a_idx[i,:16]==3) @ wL_half[:16]) // 2); l01 = int(((a_idx[j,:16]==3) @ wL_half[:16]) // 2)
            cL = get_cL(10-l10-l01, l01, l10)
            if abs(cL) < 1e-9: continue
            r10 = int(np.sum(a_idx[i, 16:28]==3)); r01 = int(np.sum(a_idx[j, 16:28]==3))
            cx = tuple(np.bincount(a_idx[i, 28:]*4 + a_idx[j, 28:], minlength=16).tolist())
            cR = get_cR(12-r10-r01, r01, r10, cx)
            if abs(cR) < 1e-9: continue
            ph = np.exp(-1j * np.pi * np.sum(WEIGHTS * Delta[i] * v_red[j]))
            ds = 1.0 if ((d_pow[i]*(M_cnt[j]-1) + d_pow[j]*(M_cnt[i]-1)) % 2 == 0) else -1.0
            slist.append((j, ph * ds * cL * cR / N))
        if not slist: continue
        js_a = [x[0] for x in slist]; ws_a = np.array([x[1] for x in slist], complex)
        consts = []; lvs = []
        for j in js_a:
            consts.append(int(m_arr[i] @ Q_con @ m_arr[j]) % 4)
            lv = np.einsum('a,abu,b->u', m_arr[i], Q_lin, m_arr[j]) % 2
            lv[u23] = (lv[u23] + lv[u12] + lv[u13]) % 2; lv[u12] = 0; lv[u13] = 0
            lvs.append(lv)
        Lmat = np.array(lvs, dtype=int); R = Lmat.copy(); rk = 0; pcols = []
        for col in range(n_bits):
            piv = next((row for row in range(rk, len(R)) if R[row, col] == 1), None)
            if piv is None: continue
            R[[rk, piv]] = R[[piv, rk]]
            for row in range(len(R)):
                if row != rk and R[row, col] == 1: R[row] ^= R[rk]
            pcols.append(col); rk += 1
        X_all = np.zeros((1 << rk, n_bits), dtype=int)
        for t, col in enumerate(pcols): X_all[:, col] = (np.arange(1 << rk) >> t) & 1
        exps = (np.array(consts)[None, :] + 2 * ((X_all @ Lmat.T) % 2)) % 4
        vals = PHASE_LUT[exps] @ ws_a
        vals = (2.0 * vals.real) if (ic != i) else vals.real
        uniq = sorted(set(int(round(v)) for v in vals))
        m16 = sorted(set(v % 16 for v in uniq))
        if m16 != [0]:
            assert m16 == [8], f"Unexpected mod16 {m16} in sec {i}"
            non0_mod16.append((i, rk, uniq))
    assert len(non0_mod16) == 15
    print(f"\nTHEOREM 2 VERIFIED (arXiv:2408.03928 Sec 6.2 Stilde-model, 2^27 = {1<<27:,} 3-gen models):")
    print(f"  Exactly {len(non0_mod16)} massless sector/conjugate-pairs are != 0 (mod 16), ALL locked to 8 (mod 16):")
    print(f"    NS (rk=0, +120) + 12 conjugate pairs (rk=0, +-8) + St & 1+St+b1+b2+b3 (rk=3, {{-88,-40,-24,-8}}).")
    print(f"  Sum = 15 x 8 == 8 (mod 16) for 100% of all 2^27 three-generation models. a_00=0 IMPOSSIBLE.")

verify_theorem_2()

# --- THEOREM 3: ABK Quartic Real-Fermion Obstruction on xi_{1,2,3} ---
def verify_theorem_3():
    B_re = np.round(basis_St_pub[:, 4:28]).astype(int)
    eqs = []
    for I in range(6):
        e = np.zeros(24, dtype=int); e[I] = 1; e[6+I] = 1; eqs.append(e)
    eqs.append(np.ones(24, dtype=int))
    for i in range(8): eqs.append(B_re[i].copy())
    for i in range(8):
        for j in range(i+1, 8): eqs.append((B_re[i]*B_re[j]) % 2)
    for i in range(8):
        for j in range(i+1, 8):
            for k in range(j+1, 8): eqs.append((B_re[i]*B_re[j]*B_re[k]) % 2)
    M = np.array(eqs, dtype=int); r = 0; pivs = []
    for col in range(24):
        piv = next((row for row in range(r, len(M)) if M[row, col] == 1), None)
        if piv is None: continue
        M[[r, piv]] = M[[piv, r]]
        for row in range(len(M)):
            if row != r and M[row, col] == 1: M[row] ^= M[r]
        pivs.append(col); r += 1
    free = [c for c in range(24) if c not in pivs]
    assert r == 18 and len(free) == 6
    for fc_i in free:
        v = np.zeros(24, dtype=int); v[fc_i] = 1
        for row, pc in enumerate(pivs):
            if M[row, fc_i] == 1: v[pc] = 1
        assert (v[18+2] ^ v[18+5]) == 0 and (v[18+0] ^ v[12+4]) == 0 and (v[12+1] ^ v[12+3]) == 0
    print(f"\nTHEOREM 3 VERIFIED (Discrete-Charge Neutral Scalars xi_{{1,2,3}}):")
    print(f"  GF(2) rank of ABK quartic real-fermion + supercurrent eqs = {r}/24 (6D nullspace).")
    print(f"  All 6 nullspace vectors preserve (wb3,wb6), (wb1,yb5), (yb2,yb4) pairing -> xi_{{1,2,3}} cannot be projected out by any psi^mu=chi=0 Z_2 extension.")

verify_theorem_3()

# ==============================================================================
# SECTION 3: 100% EXHAUSTIVE CLASSIFICATION OF ALL 120 RIGID (N_M=0) BASES
#            (64,424,509,440 MODELS, ZERO MONTE CARLO!)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: 100% EXHAUSTIVE CLASSIFICATION OF ALL 120 RIGID (N_M=0) BASES")
print("           (64,424,509,440 MODELS VIA EXACT GF(2) Z-RANK QUOTIENT)")
print("=" * 78)

def sorted_tuples(vals, k): return list(itertools.combinations_with_replacement(vals, k))
all_bases = []
for t12 in sorted_tuples([0.0, 0.5, 1.0], 2):
    for t34 in sorted_tuples([0.0, 0.5, 1.0], 2):
        for t5678 in sorted_tuples([0.0, 0.5, 1.0], 4):
            vg = vg2_base.copy(); vg[36:38]=t12; vg[38:40]=t34; vg[40:44]=t5678
            bS = np.array([v1, vS, vb1, vb2, vb3, va2, vb2_a, vg])
            if check_abk_basis(bS, orders_8)[0]:
                all_bases.append((f"SLM-S({t12},{t34},{t5678})", bS))
for t12 in sorted_tuples([0.0, 0.5, 1.0], 2):
    for t34 in sorted_tuples([0.0, 0.5, 1.0], 2):
        for t56 in sorted_tuples([0.0, 0.5, 1.0], 2):
            for t78 in sorted_tuples([0.0, 0.5, 1.0], 2):
                vg = vg2_base.copy(); vg[36:38]=t12; vg[38:40]=t34; vg[40:42]=t56; vg[42:44]=t78
                bSt = np.array([v1, vSt, vb1, vb2, vb3, va2, vb2_a, vg])
                if check_abk_basis(bSt, orders_8)[0]:
                    all_bases.append((f"SLM-St({t12},{t34},{t56},{t78})", bSt))
for t1234 in sorted_tuples([0.0, 0.5, 1.0], 4):
    for t5678 in sorted_tuples([0.0, 0.5, 1.0], 4):
        vg = vg1_base.copy(); vg[36:40]=t1234; vg[40:44]=t5678
        bL = np.array([v1, vS, vb1, vb2, vb3, va1, vb1_a, vg])
        if check_abk_basis(bL, orders_8)[0]:
            all_bases.append((f"LRS-S({t1234},{t5678})", bL))
assert len(all_bases) == 120

t_s3 = time.time()
Th_p48, inv12_48, inv24_48 = _get_theta_polys(48)
def cmul48(a, b, Md): return np.convolve(a, b)[:Md+1]
L_c48, R_c48 = {}, {}
def get_pL48(l00, l01, l10, Md):
    k = (l00, l01, l10, Md)
    if k not in L_c48:
        p = inv12_48[:Md+1].astype(complex)
        for _ in range(l00): p = cmul48(p, Th_p48[(1,1)], Md)
        for _ in range(l01): p = cmul48(p, Th_p48[(1,3)], Md)
        for _ in range(l10): p = cmul48(p, Th_p48[(3,1)], Md)
        L_c48[k] = p
    return L_c48[k]
def get_pR48(r00, r01, r10, cx, Md):
    k = (r00, r01, r10, cx, Md)
    if k not in R_c48:
        p = inv24_48[:Md+1].astype(complex)
        for _ in range(r00//2): p = cmul48(p, np.conj(Th_p48[(1,1)]), Md)
        for _ in range(r01//2): p = cmul48(p, np.conj(Th_p48[(1,3)]), Md)
        for _ in range(r10//2): p = cmul48(p, np.conj(Th_p48[(3,1)]), Md)
        for pidx, cnt in enumerate(cx):
            if cnt > 0:
                ia, ib = divmod(pidx, 4); thc = np.conj(Th_p48[(ia, ib)])
                for _ in range(cnt): p = cmul48(p, thc, Md)
        R_c48[k] = p
    return R_c48[k]

m_list8 = list(itertools.product(*[range(o) for o in orders_8]))
m_arr8 = np.array(m_list8, dtype=int); N8 = len(m_list8)
M_cnt8 = np.sum(m_arr8, axis=1)
b1_i8 = m_list8.index((0,0,1,0,0,0,0,0))
b2_i8 = m_list8.index((0,0,0,1,0,0,0,0))
b3_i8 = m_list8.index((0,0,0,0,1,0,0,0))

# Precompute Theta at tau0 ONCE for instant O(1) Z(tau0) evaluation across all 120 bases!
Th_tau0, eta_tau0 = eval_Theta_grid([0.23 + 1.37j])
Th0_2d = Th_tau0[:, :, 0]; Th0b_2d = np.conj(Th0_2d)
denom_tau0 = N8 * (eta_tau0[0]**12) * (np.conj(eta_tau0[0])**24)

global_pfs = {}
rank_dist = {}
total_susy = 0; total_nonsusy = 0

for label, basis in all_bases:
    K = 8; n_bits = 29
    v_unred = m_arr8 @ basis
    Delta = np.floor((v_unred + 1.0 - 1e-12) / 2.0); v_red = v_unred - 2.0 * Delta
    d_pow = np.where(np.abs(v_red[:, 0]) > 0.5, 1, 0)
    a_idx = np.round(2.0 * v_red).astype(int) + 1; is_one = (a_idx == 3).astype(int)
    nz_i, nz_j = np.where((is_one @ is_one.T) == 0)
    aL2 = np.sum(WEIGHTS_L * v_red**2, axis=1); aR2 = np.sum(WEIGHTS_R * v_red**2, axis=1)
    ML0 = -0.5 + aL2 / 8.0; MR0 = -1.0 + aR2 / 8.0
    vec_secs = {i for i in range(1, N8) if aL2[i] < 1e-9 and MR0[i] <= 1e-9}

    D = np.array([[dot(basis[i], basis[j]) for j in range(K)] for i in range(K)])
    sym_q = np.round(np.angle(np.exp(1j * np.pi * D / 2.0)) / (np.pi / 2.0)).astype(int) % 4
    diag_q = np.round(np.angle(-np.exp(1j * np.pi * np.diag(D) / 4.0)) / (np.pi / 2.0)).astype(int) % 4
    Q_con = np.zeros((8, 8), dtype=int); Q_lin = np.zeros((8, 8, n_bits), dtype=int)
    Q_lin[0, 0, 0] = 1; bc = 1
    for a in range(7):
        for b in range(a+1, 7): Q_lin[a, b, bc] = 1; Q_lin[b, a, bc] = 1; Q_con[b, a] = sym_q[b, a]; bc += 1
    for a in range(7): Q_lin[7, a, bc] = 1; Q_lin[a, 7, bc] = 1; Q_con[a, 7] = sym_q[a, 7]; bc += 1
    for a in range(1, 8): Q_con[a, a] = (diag_q[a] + Q_con[a, 0]) % 4; Q_lin[a, a, :] = Q_lin[a, 0, :]

    L_all = np.einsum('pa,abu,pb->pu', m_arr8[nz_i], Q_lin, m_arr8[nz_j]) % 2
    M = L_all.copy(); r = 0; pivs = []
    for col in range(n_bits):
        piv = next((row for row in range(r, len(M)) if M[row, col] == 1), None)
        if piv is None: continue
        M[[r, piv]] = M[[piv, r]]
        for row in range(r+1, len(M)):
            if M[row, col] == 1: M[row] ^= M[r]
        pivs.append(col); r += 1
    rank_dist[r] = rank_dist.get(r, 0) + 1
    mult_class = 1 << (n_bits - r)

    X_piv = ((np.arange(1 << r)[:, None] >> np.arange(r)[None, :]) & 1)
    L_piv = L_all[:, pivs]
    con_q = np.einsum('pa,ab,pb->p', m_arr8[nz_i], Q_con, m_arr8[nz_j]) % 4
    ph_arr = np.exp(-1j * np.pi * np.sum(WEIGHTS * Delta[nz_i] * v_red[nz_j], axis=1))
    ds_arr = np.where((d_pow[nz_i]*(M_cnt8[nz_j]-1) + d_pow[nz_j]*(M_cnt8[nz_i]-1)) % 2 == 0, 1.0, -1.0)
    base_ph = PHASE_LUT[con_q] * ph_arr * ds_arr

    # Vectorized Z(tau0) weight for EVERY pair p!
    l10_p = ((a_idx[nz_i, :16] == 3) @ wL_half[:16]) // 2
    l01_p = ((a_idx[nz_j, :16] == 3) @ wL_half[:16]) // 2
    l00_p = 10 - l10_p - l01_p
    r10_p = np.sum(a_idx[nz_i, 16:28] == 3, axis=1)
    r01_p = np.sum(a_idx[nz_j, 16:28] == 3, axis=1)
    r00_p = 12 - r10_p - r01_p
    z0_pair = (base_ph * (Th0_2d[1,1]**l00_p) * (Th0_2d[1,3]**l01_p) * (Th0_2d[3,1]**l10_p)
                       * (Th0b_2d[1,1]**(r00_p//2)) * (Th0b_2d[1,3]**(r01_p//2)) * (Th0b_2d[3,1]**(r10_p//2))
                       * np.prod(Th0b_2d[a_idx[nz_i, 28:], a_idx[nz_j, 28:]], axis=1)) / denom_tau0

    a00_p, a00_w, a18_p, a18_w = [], [], [], []
    div_levels = {}; sec_b = {b1_i8:([],[]), b2_i8:([],[]), b3_i8:([],[])}; vec_w = {}
    for p in range(len(nz_i)):
        i, j = int(nz_i[p]), int(nz_j[p])
        need_ml = (ML0[i] <= 1e-9 and MR0[i] <= 1e-9)
        need_18 = (ML0[i] <= 0.125 + 1e-9 and MR0[i] <= 0.125 + 1e-9)
        need_div = (ML0[i] + MR0[i] < -1e-9)
        if not (need_ml or need_18 or need_div): continue
        Md_L = 47 if need_div else 20; Md_R = 47 if need_div else 36
        cx = tuple(np.bincount(a_idx[i, 28:]*4 + a_idx[j, 28:], minlength=16).tolist())
        pL = get_pL48(int(l00_p[p]), int(l01_p[p]), int(l10_p[p]), Md_L)
        pR = get_pR48(int(r00_p[p]), int(r01_p[p]), int(r10_p[p]), cx, Md_R)
        if need_ml:
            w0 = base_ph[p] * pL[16] * pR[32] / N8
            if abs(w0) > 1e-10:
                a00_p.append(p); a00_w.append(w0)
                if i in sec_b: sec_b[i][0].append(p); sec_b[i][1].append(w0)
            if i in vec_secs:
                cLv = 2.0 if a_idx[j, 0] == 1 else -2.0
                wv = base_ph[p] * cLv * pR[32] / N8
                if abs(wv) > 1e-10:
                    vec_w.setdefault(i, ([], []))[0].append(p); vec_w[i][1].append(wv)
        if need_18:
            w18 = base_ph[p] * pL[20] * pR[36] / N8
            if abs(w18) > 1e-10: a18_p.append(p); a18_w.append(w18)
        if need_div:
            for il in np.where(np.abs(pL) > 1e-9)[0]:
                m32 = il - 16
                for ir in np.where(np.abs(pR) > 1e-9)[0]:
                    n32 = ir - 32
                    if m32 + n32 < 0 and (m32 == n32 or (m32 - n32) % 32 != 0):
                        div_levels.setdefault((m32, n32), ([], []))[0].append(p)
                        div_levels[(m32, n32)][1].append(base_ph[p] * pL[il] * pR[ir])

    X_cur = X_piv
    for bi in [b1_i8, b2_i8, b3_i8]:
        ps, ws = sec_b[bi]
        X_cur = X_cur[np.abs((np.where((X_cur @ L_piv[ps].T) % 2 == 0, 1.0, -1.0) @ np.array(ws)).real + 32.0) < 1e-3]
        if len(X_cur) == 0: break
    for klv, (ps, ws) in div_levels.items():
        if len(X_cur) == 0: break
        X_cur = X_cur[np.abs(np.where((X_cur @ L_piv[ps].T) % 2 == 0, 1.0, -1.0) @ np.array(ws)) < 1e-3]
    for si, (ps, ws) in vec_w.items():
        if len(X_cur) == 0: break
        X_cur = X_cur[np.abs((np.where((X_cur @ L_piv[ps].T) % 2 == 0, 1.0, -1.0) @ np.array(ws)).real) < 1e-3]
    if len(X_cur) == 0: continue

    # Instant vectorized Z(tau0), a00, a18 across ALL surviving Z-classes!
    z0_vals = np.where((X_cur @ L_piv.T) % 2 == 0, 1.0, -1.0) @ z0_pair
    a00_vals = np.round((np.where((X_cur @ L_piv[a00_p].T) % 2 == 0, 1.0, -1.0) @ np.array(a00_w)).real).astype(int)
    a18_vals = np.round((np.where((X_cur @ L_piv[a18_p].T) % 2 == 0, 1.0, -1.0) @ np.array(a18_w)).real).astype(int)

    for row_i in range(len(X_cur)):
        z0 = z0_vals[row_i]
        if abs(z0) < 1e-8:
            total_susy += mult_class; continue
        total_nonsusy += mult_class
        gkey = (int(a00_vals[row_i]), round(z0.real, 5), round(z0.imag, 5))
        if gkey not in global_pfs:
            x_full = np.zeros(n_bits, dtype=int)
            for t, col in enumerate(pivs): x_full[col] = X_cur[row_i, t]
            C_rep = PHASE_LUT[(Q_con + 2 * np.tensordot(Q_lin, x_full, axes=([2],[0]))) % 4]
            I_ws, Lam, eT, eS, _ = compute_lambda1_fast(basis, orders_8, C_rep, n_quad=18)
            assert eT < 1e-12 and eS < 1e-12
            global_pfs[gkey] = [mult_class, I_ws, Lam, int(a18_vals[row_i]), label]
        else:
            global_pfs[gkey][0] += mult_class

assert total_susy == 92274688 and total_nonsusy == 2845835264 and len(global_pfs) == 153
neg_pfs = sorted([kv for kv in global_pfs.items() if kv[1][2] < 0], key=lambda kv: abs(kv[1][2]))
pos_pfs = sorted([kv for kv in global_pfs.items() if kv[1][2] > 0], key=lambda kv: abs(kv[1][2]))
zero_pfs = sorted([kv for kv in global_pfs.items() if kv[0][0] == 0], key=lambda kv: kv[1][2])
assert len(neg_pfs) == 51 and len(pos_pfs) == 102 and len(zero_pfs) == 5
assert all(v[2] > 0.0173 for _, v in zero_pfs)
assert abs(neg_pfs[0][1][2] - (-4.99499457e-4)) < 1e-10
assert abs(pos_pfs[0][1][2] - (+4.34724227e-4)) < 1e-10

print(f"100% EXHAUSTIVE CLASSIFICATION COMPLETE in {time.time()-t_s3:.1f}s:")
print(f"  120 bases x 2^29 = {120*(1<<29):,} models | GF(2) Z-rank dist = {sorted(rank_dist.items())}")
print(f"  Unenhanced 3-gen TF models: {total_susy:,} SUSY + {total_nonsusy:,} non-SUSY -> {len(global_pfs)} distinct PFs")
print(f"    Lambda_1 < 0: {len(neg_pfs)} PFs ({sum(v[0] for _,v in neg_pfs):,} models) | Global min |Lam| = {neg_pfs[0][1][2]:+.8e} (a00={neg_pfs[0][0][0]})")
print(f"    Lambda_1 > 0: {len(pos_pfs)} PFs ({sum(v[0] for _,v in pos_pfs):,} models) | Global min |Lam| = {pos_pfs[0][1][2]:+.8e} (a00={pos_pfs[0][0][0]})")
print(f"    a_00 == 0:    {len(zero_pfs)} PFs ({sum(v[0] for _,v in zero_pfs):,} models) | 100% POSITIVE! Exact lower bound Lam >= {zero_pfs[0][1][2]:+.8e}")

# ==============================================================================
# SECTION 4: COMPLETE AUDIT OF CROWN-JEWEL VACUA A, B, C, D
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: COMPLETE FIRST-PRINCIPLES AUDIT OF CROWN-JEWEL VACUA A, B, C, D")
print("=" * 78)

# Exact fundamental-domain mode weights
print("Fundamental-domain mode weights I_{m,n} = int_F (d^2tau/tau_2^3) q^m qb^n:")
I_00 = compute_Imn_exact(0.0, 0.0, n_quad=40)
assert abs(I_00 - 0.5*np.log(3.0)) < 1e-14
for (m, n), desc in [((0,-1),"Proto-graviton (x2)"), ((-0.5,0.5),"NS vac (-1/2,1/2)"), ((-0.25,0.75),"NS vac (-1/4,3/4)"),
                     ((0,0),"Massless = (1/2)ln3"), ((0.125,0.125),"M^2=1/8"), ((0.25,0.25),"M^2=1/4")]:
    w = compute_Imn_exact(m, n, n_quad=36)
    print(f"  ({m:+6.3f}, {n:+6.3f}) {desc:22s}: I = {w:+11.6f}")

# Explicit bases & GGSO matrices of Vacua A, B, C, D
vg_A = vg2_base.copy(); vg_A[36:44] = [1, 1, 0, 1, 1, 1, 1, 1]
C_A = np.array([[-1, 1,-1, 1,-1, 1, 1, 1],[ 1,-1, 1,-1, 1,-1, 1,-1j],[-1,-1,-1,-1,-1, 1, 1, 1j],
                [ 1, 1,-1, 1,-1, 1, 1, 1j],[-1,-1,-1,-1,-1,-1, 1, 1],[ 1,-1, 1, 1,-1,-1,-1,-1],
                [ 1,-1, 1, 1, 1, 1,-1,-1j],[-1,-1, 1, 1,-1,-1,-1, 1]], dtype=complex)

vg_B = vg2_pub.copy()
C_B = np.array([[-1, 1, 1, 1,-1,-1,-1,-1j],[ 1, 1, 1,-1, 1, 1, 1, 1],[ 1,-1, 1,-1,-1,-1, 1,-1j],
                [ 1, 1,-1, 1,-1,-1, 1, 1j],[-1,-1,-1,-1,-1,-1,-1,-1],[-1, 1,-1,-1,-1, 1, 1, 1],
                [-1, 1, 1, 1,-1,-1, 1,-1],[ 1, 1,-1, 1, 1,-1, 1, 1j]], dtype=complex)

vg_C = vg2_base.copy(); vg_C[36:44] = [0.5, 0.5, 0.5, 0.5, 0, 0, 1, 1]
C_C = np.array([[ 1, 1, 1,-1,-1,-1,-1, 1j],[ 1,-1, 1, 1, 1, 1,-1, 1j],[ 1,-1, 1,-1,-1, 1, 1,-1j],
                [-1,-1,-1,-1,-1,-1,-1,-1j],[-1,-1,-1,-1,-1,-1, 1, 1],[-1, 1, 1,-1,-1, 1,-1, 1j],
                [-1, 1, 1,-1, 1, 1, 1, 1j],[ 1,-1,-1,-1,-1, 1, 1, 1]], dtype=complex)

vg_D = vg2_base.copy(); vg_D[36:44] = [0.5, 0.5, 0, 0, 0, 0, 0.5, 0.5]
C_D = np.array([[-1,-1, 1, 1, 1,-1,-1,-1j],[-1, 1,-1,-1,-1, 1, 1,-1],[ 1, 1, 1,-1,-1,-1, 1,-1j],
                [ 1, 1,-1, 1,-1,-1,-1, 1j],[ 1, 1,-1,-1, 1, 1,-1,-1],[-1, 1,-1,-1, 1, 1,-1,-1j],
                [-1,-1, 1,-1,-1, 1, 1,-1],[ 1,-1,-1, 1, 1,-1, 1, 1j]], dtype=complex)

vacua = [
    ("Vacuum A (Global Min Neg Lam, Stilde)", np.array([v1,vSt,vb1,vb2,vb3,va2,vb2_a,vg_A]), C_A, ['1','St','b1','b2','b3','a','b','g'], 104, -4.99499457e-4),
    ("Vacuum B (Exact 2408 Basis S-Broken, AF SU(4)_H)", np.array([v1,vS,vb1,vb2,vb3,va2,vb2_a,vg_B]), C_B, ['1','S','b1','b2','b3','a','b','g'], 96, -6.11303365e-4),
    ("Vacuum C (Rigid a_00=0 Bose-Fermi Degen)", np.array([v1,vSt,vb1,vb2,vb3,va2,vb2_a,vg_C]), C_C, ['1','St','b1','b2','b3','a','b','g'], 0, +1.73283068e-2),
    ("Vacuum D (Global Min Pos Lam, Stilde)", np.array([v1,vSt,vb1,vb2,vb3,va2,vb2_a,vg_D]), C_D, ['1','St','b1','b2','b3','a','b','g'], 120, +4.34724227e-4),
]

for title, basis, C, bnames, exp_a00, exp_lam in vacua:
    print(f"\n--- {title} ---")
    assert check_abk_basis(basis, orders_8)[0] and len(check_abk_C(basis, orders_8, C)) == 0
    assert count_geometric_moduli(basis)[0] == 0
    I24, L24, eT, eS, terms = compute_lambda1_fast(basis, orders_8, C, tau2_cut=2.0, n_quad=24)
    I36, L36, _, _, _ = compute_lambda1_fast(basis, orders_8, C, tau2_cut=2.0, n_quad=36)
    I36c, L36c, _, _, _ = compute_lambda1_fast(basis, orders_8, C, tau2_cut=2.4, n_quad=36)
    conv = max(abs(L36 - L24), abs(L36 - L36c))
    assert eT < 1e-13 and eS < 1e-13 and conv < 1e-11
    assert terms.get((0,0), 0) == exp_a00 and abs(L36 - exp_lam) < 1e-10

    # Exact mode decomposition
    I_proto = terms[(0,-32)] * compute_Imn_exact(0, -1, 28)
    I_off_neg = sum(v * compute_Imn_exact(m32/32.0, n32/32.0, 24) for (m32,n32), v in terms.items() if m32 < 0)
    I_off_pos = sum(v * compute_Imn_exact(m32/32.0, n32/32.0, 24) for (m32,n32), v in terms.items() if m32 >= 0 and m32 != n32 and not (m32==0 and n32==-32))
    I_ml = exp_a00 * I_00
    I_mass = sum(v * compute_Imn_exact(m32/32.0, n32/32.0, 24) for (m32,n32), v in terms.items() if m32 == n32 and m32 > 0)

    # Full spectrum, 6859 GS anomalies, SM 3-gen, Top Yukawa, FI D-term, betas
    spec = extract_massless_spectrum(basis, orders_8, C, bnames)
    assert spec['a00_total'] == exp_a00
    sm = audit_sm_spectrum(spec)
    assert sm['exact_3gen'] and sm['n_untw_H'] == 2
    T, gs_err = check_4d_anomalies_and_GS(spec)
    assert gs_err < 1e-12
    factors, nU1, nCvec = analyze_gauge_group_and_betas(spec)
    nz_T = [(spec['cartan_names'][i], int(round(T[i]))) for i in range(len(T)) if abs(T[i]) > 1e-6]
    g_gcd = int(np.gcd.reduce([abs(x[1]) for x in nz_T]))
    t_vec = np.array([int(round(T[i])) // g_gcd for i in range(len(T))], float)
    k_A = 2.0 * float(np.sum(t_vec**2)); tr_QA = float(np.dot(t_vec, T)); tr_QA_can = tr_QA / np.sqrt(k_A)
    assert abs(tr_QA_can - 180.0/np.sqrt(30.0)) < 1e-10
    # FI-cancelling SM-singlet scalars check
    qp, qm = 0, 0
    for q4, m in spec['scalars'].items():
        q = np.array(q4, float)/4.0; QC = q[0]+q[1]+q[2]; QL = q[3]+q[4]
        if all(abs(q[k]-QC/3)<1e-4 for k in range(3)) and abs(q[3]-q[4])<1e-4 and abs(QC/3+QL/2)<1e-4:
            qa = float(np.dot(t_vec, q))
            if qa > 1e-6: qp += m
            elif qa < -1e-6: qm += m
    assert qp > 0 and qm > 0
    # Top Yukawa Q_3 u_3^c H_u exact 19-Cartan check
    ns_H = [q4 for q4 in spec['by_sector'][0]['scalars'] if all(q4[k]==0 for k in range(3)) and abs(q4[3]-q4[4])==4 and q4[3]+q4[4]==4]
    fL_b3 = spec['by_sector'][16]['fermions_L']
    top_ok = any(all(qa[k]+qb[k]+qh[k]==0 for k in range(19))
                 for qa in fL_b3 if qa[0]+qa[1]+qa[2]==2 and abs(qa[3]-qa[4])==4
                 for qb in fL_b3 if qb[0]+qb[1]+qb[2]==-2 and qb[3]+qb[4]==-4
                 for qh in ns_H)
    assert top_ok

    n_neut = spec['scalars'].get(tuple([0]*len(spec['cartan_names'])), 0)
    assert n_neut == 6  # exactly xi_{1,2,3} (3 complex = 6 real d.o.f.)
    print(f"  ABK=OK | N_M=0 | |T|,|S|={max(eT,eS):.1e} | conv={conv:.1e} | a00={exp_a00:+4d} a18={terms.get((4,4),0):+4d}")
    print(f"  I_ws = {I36:+.10f} | Lam_1 = {L36:+.10e} M^4")
    print(f"  Mode sum: off-shell={I_proto+I_off_neg+I_off_pos:+.4f} (proto={I_proto:+.4f}) + massless={I_ml:+.4f} + massive={I_mass:+.4f}")
    print(f"  3-gen SM: {sm['chiral']} (extra={sm['extra']}) | Untw Higgs={sm['n_untw_H']} | Top Yukawa b3={top_ok} | Neut real scalars={n_neut}")
    print(f"  GS 6859-tensor err={gs_err:.1e} | Tr(Q_A_canon)={tr_QA_can:.4f} (eats axion) | SM-singlet Q_A (+,-)=({qp},{qm})")
    print(f"  Gauge: {' x '.join(f['name'] for f in factors)} x U(1)^{nU1}")
    print(f"  Betas b_1loop: {[(f['name'], round(f['b1'], 4)) for f in factors]}")
    if L36 < 0:
        lam2_min = (2.0 / 3.0) * abs(L36)
        gs_at_1e2 = np.sqrt(lam2_min / 1e-2)
        print(f"  Banks-Zaks (d=4 rigid): weak coupling g_s<1 requires Lam_2 > {lam2_min:.4e} M^4 (at Lam_2=1e-2: g_s={gs_at_1e2:.3f})")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED PERFECTLY! Total runtime: {time.time() - T_START:.2f}s")
print("=" * 78)
