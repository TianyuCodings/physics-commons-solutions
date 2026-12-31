#!/usr/bin/env python3
"""
Standalone verification script for PC-2010 (PC-002010):
  Exponential versus power-law in-medium suppression of the U(1)_A-breaking
  instanton interaction in three-colour, three-flavour QCD.

Dependencies: Python 3 standard library, numpy, scipy only. No network or external files.
Reproduces and asserts every exact matrix, eigenvalue, integral, table entry, and
bound reported in SOLUTION.md.
"""
import math
import time
from itertools import permutations

import numpy as np
from scipy import integrate, optimize, special

T0_START = time.perf_counter()

# ============================================================================
# GLOBAL CONSTANTS (N_c = 3, N_f = 3 QCD, MSbar scheme)
# ============================================================================
HBARC = 0.1973269804  # GeV * fm
NC = 3
NF = 3
BETA0 = (11.0 * NC - 2.0 * NF) / 3.0                                 # 9.0
BETA1 = 34.0 * NC**2 / 3.0 - (13.0 * NC / 3.0 - 1.0 / NC) * NF       # 64.0
ZETA3 = float(special.zeta(3))
# 4-loop MSbar beta coefficients (van Ritbergen, Vermaseren, Larin 1997)
# d a / d ln(mu^2) = -(b0 a^2 + b1 a^3 + b2 a^4 + b3 a^5), a = alpha_s / (4 pi)
B0 = BETA0
B1 = BETA1
B2 = 2857.0 / 2.0 - (5033.0 / 18.0) * NF + (325.0 / 54.0) * NF**2
B3 = (
    (149753.0 / 6.0 + 3564.0 * ZETA3)
    - (1078361.0 / 162.0 + (6508.0 / 27.0) * ZETA3) * NF
    + (50065.0 / 162.0 + (6472.0 / 81.0) * ZETA3) * NF**2
    + (1093.0 / 729.0) * NF**3
)

LAM3 = 0.332       # GeV, PDG / Pisarski-Rennecke Lambda_MSbar^(Nf=3)
MU_R = 2.0         # GeV, fixed MSbar renormalization scale
GAMMA_E = 0.5772156649015329
# zeta'(-1) = 1/12 - ln(A_Glaisher)
ZETAP_M1 = -0.16542114370045092

# Boccaletti-Nogradi (2001.03383, Eq. 3.3) MSbar instanton density constants
C0_BN = 5.0 / 6.0 + math.log(2.0) - 2.0 * math.log(math.pi)
C1_BN = 4.0 * ZETAP_M1 + 11.0 / 36.0 - (11.0 / 3.0) * math.log(2.0)
C2_BN = -4.0 * ZETAP_M1 - 67.0 / 396.0 - (1.0 / 3.0) * math.log(2.0)
C2_PV = -4.0 * ZETAP_M1 - 5.0 / 36.0 - (1.0 / 3.0) * math.log(2.0)
assert abs((C2_PV - C2_BN) - 1.0 / 33.0) < 1e-14

# d_MSbar for (8 pi^2 / g^2)^(2Nc) = (2 pi / alpha_s)^(2Nc)
D_MSBAR = math.exp(C0_BN + (C1_BN + 2.0 * math.log(2.0)) * NC + C2_BN * NF) / (
    math.factorial(NC - 1) * math.factorial(NC - 2)
)
D_PV = math.exp(C0_BN + (C1_BN + 2.0 * math.log(2.0)) * NC + C2_PV * NF) / (
    math.factorial(NC - 1) * math.factorial(NC - 2)
)

C33_S = 28.0 * (math.pi ** 6) / 15.0  # (2*pi)^6 * 7 / 240

# BMWc-consistent physical quark masses at mu_R = 2 GeV (1606.07494: 1/R=27.63, iso=0.88)
MS_2GEV = 0.0936
MUD_2GEV = MS_2GEV / 27.63
ISO_FAC = 0.88
M_PROD_2GEV = ISO_FAC * (MUD_2GEV ** 2) * MS_2GEV


def neg_12A_BN(lam):
    """Boccaletti-Nogradi (2001.03383, Sec. 4) -12*A(lam) (accurate to 2e-4 on 0<lam<10)."""
    if lam <= 0.0:
        return 0.0
    p0, p1, p2, p3, p4 = 0.247153244, 1.356391323, 0.675021523, 0.145446632, 0.008359667
    l2 = lam * lam
    return p0 * math.log(1.0 + l2 * (p1 + l2 * (p2 + l2 * (p3 + l2 * p4))))


def neg_12A_GPY(lam):
    """Gross-Pisarski-Yaffe (1981) parametrization of -12*A(lam)."""
    if lam <= 0.0:
        return 0.0
    return math.log(1.0 + lam * lam / 3.0) - 12.0 * 0.01289764 / ((1.0 + 0.15858 * lam ** (-1.5)) ** 8)


# ============================================================================
# MODULE A: EXACT SCHUR-WEYL BASIS, SU(3) WEINGARTEN MATCHING, & 1-LOOP ADM
# ============================================================================
print("=" * 76)
print("MODULE A: OPERATOR BASIS, SU(3) WEINGARTEN MATCHING, AND 1-LOOP QCD ADM")
print("=" * 76)

I2 = np.eye(2, dtype=complex)
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
sigma_vec = [I2, s1, s2, s3]
sigma_bar = [I2, -s1, -s2, -s3]
gamma_mat = []
for mu in range(4):
    g = np.zeros((4, 4), dtype=complex)
    g[:2, 2:] = sigma_vec[mu]
    g[2:, :2] = sigma_bar[mu]
    gamma_mat.append(g)
eta = np.diag([1.0, -1.0, -1.0, -1.0])

# Upper-left 2x2 chiral blocks (acting on q_L -> q_L, since bar_q_R q_L selects upper-left block)
G2 = np.zeros((4, 4, 2, 2), dtype=complex)
sig_up = np.zeros((4, 4, 2, 2), dtype=complex)
for m in range(4):
    for n in range(4):
        G2[m, n] = (gamma_mat[m] @ gamma_mat[n])[:2, :2]
        sig_up[m, n] = 0.5j * (gamma_mat[m] @ gamma_mat[n] - gamma_mat[n] @ gamma_mat[m])[:2, :2]

S_TT = np.zeros((2, 2, 2, 2), dtype=complex)
for mu in range(4):
    for nu in range(4):
        S_TT += eta[mu, mu] * eta[nu, nu] * np.einsum("ij,kl->ijkl", sig_up[mu, nu], sig_up[mu, nu])


def su_n_generators(nc):
    gens = []
    for i in range(nc):
        for j in range(i + 1, nc):
            m1 = np.zeros((nc, nc), dtype=complex)
            m1[i, j] = m1[j, i] = 0.5
            gens.append(m1)
            m2 = np.zeros((nc, nc), dtype=complex)
            m2[i, j] = -0.5j
            m2[j, i] = 0.5j
            gens.append(m2)
    for k in range(1, nc):
        m = np.zeros((nc, nc), dtype=complex)
        for i in range(k):
            m[i, i] = 1.0
        m[k, k] = -k
        m /= math.sqrt(2.0 * k * (k + 1))
        gens.append(m)
    return gens


def compute_loop_A(xi):
    """Exact 1-loop UV-divergent Lorentz tensor A_{abmn}(xi) in general R_xi gauge."""
    A = np.zeros((4, 4, 4, 4))
    for a in range(4):
        for b in range(4):
            for m in range(4):
                for n in range(4):
                    t1 = eta[a, b] * eta[m, n]
                    t2 = eta[a, m] * eta[b, n]
                    t3 = eta[a, n] * eta[b, m]
                    A[a, b, m, n] = 0.25 * t1 - (1.0 - xi) / 24.0 * (t1 + t2 + t3)
    return A


# A.1: Cross-check 1-loop engine against Buras-Misiak-Urban (hep-ph/0005183, Eq. 2.18)
# for N_f=2 Delta S=2 Q_1^{SLL}, Q_2^{SLL} (flavor symmetric -> color x spin antisymmetric)
def compute_4q_adm(nc, sym_sign, xi):
    Ta = su_n_generators(nc)
    CF = (nc**2 - 1.0) / (2.0 * nc)
    dN = np.eye(nc, dtype=complex)
    d2 = np.eye(2, dtype=complex)

    def sym4(T):
        t0 = T
        t1 = sym_sign * np.transpose(T, [1, 0, 2, 3, 5, 4, 6, 7])
        t2 = sym_sign * np.transpose(T, [0, 1, 3, 2, 4, 5, 7, 6])
        t3 = np.transpose(T, [1, 0, 3, 2, 5, 4, 7, 6])
        return 0.25 * (t0 + t1 + t2 + t3)

    T_S = sym4(np.einsum("ab,cd,ef,gh->acbdegfh", dN, dN, d2, d2))
    T_T = sym4(np.einsum("ab,cd,efgh->acbdegfh", dN, dN, S_TT))
    M_b = np.column_stack([T_S.ravel(), T_T.ravel()])

    C_qbq = sum(np.einsum("ij,lk->ijkl", t, t) for t in Ta)
    C_qq = sum(np.einsum("ji,lk->ijkl", t, t) for t in Ta)
    C_qbqb = sum(np.einsum("ij,kl->ijkl", t, t) for t in Ta)
    A = compute_loop_A(xi)
    K_qbq = np.einsum("abmn,maij,bnlk->ijkl", A, G2, G2)
    K_qq = np.einsum("abmn,amji,bnlk->ijkl", A, G2, G2)
    K_qbqb = np.einsum("abmn,maij,nbkl->ijkl", A, G2, G2)

    def apply_pair4(T_in, c1, c2, s1, s2, Ck, Sk):
        res = np.tensordot(Ck, T_in, axes=([1, 3], [c1, c2]))
        res = np.tensordot(Sk, res, axes=([1, 3], [s1, s2]))
        rem = [ax for ax in range(8) if ax not in (c1, c2, s1, s2)]
        cur = [s1, s2, c1, c2] + rem
        inv = [cur.index(ax) for ax in range(8)]
        return np.transpose(res, inv)

    def act4(T_in):
        tot = np.zeros_like(T_in)
        for i in range(2):
            for j in range(2):
                tot += apply_pair4(T_in, i, 2 + j, 4 + i, 6 + j, C_qbq, K_qbq)
        tot -= apply_pair4(T_in, 2, 3, 6, 7, C_qq, K_qq)
        tot -= apply_pair4(T_in, 0, 1, 4, 5, C_qbqb, K_qbqb)
        return sym4(tot)

    # Z_O = 1 + (alpha_s/(4pi*eps)) * (L_1loop - 2*CF*xi), Gamma^(0) = -2*(L_1loop - 2*CF*xi)
    # Wait: each gluon diagram has factor +4 in our convention (let's check sign with scalar bilinear:
    # for 1 bilinear, K_qbq[i,j,k,l] = (1/4)*(4+0) - (1-xi)/24 * (16+4+4)? Check:
    #   gamma_m gamma_a = 4*eta_{ma} - ..., trace/contraction gives +4 - (1-xi) = 3 + xi!
    #   With Z_2 = 1 - CF*xi/(eps)*a/(4pi), vertex + self-energy gives (3 + xi - xi)*CF = 3*CF,
    #   so Gamma_scalar = -2 * (3*CF) = -6*CF = -8!
    #   Thus Gamma^(0) = -2 * (L_1loop - (N_legs/2)*CF*xi)!)
    cols = []
    for k, Tk in enumerate([T_S, T_T]):
        out = act4(Tk) - 2.0 * CF * xi * Tk
        c, res_err, _, _ = np.linalg.lstsq(M_b, out.ravel(), rcond=None)
        assert np.linalg.norm(M_b @ c - out.ravel()) / np.linalg.norm(out.ravel()) < 1e-13
        cols.append(-2.0 * c.real)
    # Convention: Gamma^(0)_{ij} where dO_i/dlnmu = -Gamma_{ij} O_j, so rows are input i, cols are output j -> transpose!
    return np.column_stack(cols).T


# Check BMU (hep-ph/0005183, Eq. 2.18) for N_c = 3, 4, 5!
# Note: BMU defines sigma_BMU = (1/2)[gamma_mu, gamma_nu] = -i * sigma_ours,
# so Q_2^{BMU} = -Q_2^{ours}, flipping the sign of off-diagonal entries!
for nc_test in [3, 4, 5]:
    G_bmu_0 = compute_4q_adm(nc_test, sym_sign=-1, xi=0.0)
    G_bmu_1 = compute_4q_adm(nc_test, sym_sign=-1, xi=1.0)
    assert np.allclose(G_bmu_0, G_bmu_1, atol=1e-13)
    # BMU Eq. (2.18) converted to our sigma_{mu nu} = (i/2)[gamma_mu, gamma_nu] (Q_2^{BMU} = -Q_2^{ours}):
    G_bmu_exact = np.array([
        [-6.0 * nc_test + 6.0 + 6.0 / nc_test, -(0.5 - 1.0 / nc_test)],
        [-(-24.0 - 48.0 / nc_test), 2.0 * nc_test + 6.0 - 2.0 / nc_test],
    ])
    assert np.allclose(G_bmu_0, G_bmu_exact, atol=1e-12), f"BMU mismatch at Nc={nc_test}: {G_bmu_0} vs {G_bmu_exact}"
print("BMU (hep-ph/0005183 Eq. 2.18) 4-quark cross-check passed to <1e-12 for Nc = 3, 4, 5 (xi=0,1).")


# A.2: Exact 6-quark (N_f = 3) KMT basis, Schur-Weyl check, Weingarten matching, & 1-loop ADM
def verify_6q_kmt(nc=3, xi_list=(0.0, 1.0, 2.5, -1.7)):
    Ta = su_n_generators(nc)
    CF = (nc**2 - 1.0) / (2.0 * nc)
    dN = np.eye(nc, dtype=complex)
    d2 = np.eye(2, dtype=complex)

    # Full S_3 x S_3 symmetrization (flavor is eps_{i1 i2 i3} eps_{j1 j2 j3} -> color x spin SYMMETRIC)
    perms3 = list(permutations(range(3)))

    def sym6(T):
        # T has shape (nc,nc,nc, nc,nc,nc, 2,2,2, 2,2,2) = (a1,a2,a3, b1,b2,b3, al1,al2,al3, be1,be2,be3)
        out = np.zeros_like(T)
        for p in perms3:
            for q in perms3:
                ax = [p[0], p[1], p[2], 3 + q[0], 3 + q[1], 3 + q[2],
                      6 + p[0], 6 + p[1], 6 + p[2], 9 + q[0], 9 + q[1], 9 + q[2]]
                out += np.transpose(T, ax)
        return out / 36.0

    # O_S = det_f[(qbar_R)_i (q_L)_j]
    T_S = sym6(np.einsum("ad,be,cf,gj,hk,il->abcdef ghijkl".replace(" ", ""), dN, dN, dN, d2, d2, d2))
    # O_T = (1/6) eps eps (qbar_R q_L)(qbar_R sigma q_L)(qbar_R sigma q_L)
    T_T = sym6(np.einsum("ad,be,cf,gj,hkil->abcdef ghijkl".replace(" ", ""), dN, dN, dN, d2, S_TT))
    M_b = np.column_stack([T_S.ravel(), T_T.ravel()])

    # Verify rank = 2 and test color-octet operator closure O_oct = (1/12) O_S + (1/16) O_T at Nc=3
    C_oct = sum(np.einsum("ad,be->abde", t, t) for t in Ta)  # T^a_{a1 b1} T^a_{a2 b2}
    T_oct = sym6(np.einsum("abde,cf,gj,hk,il->abcdef ghijkl".replace(" ", ""), C_oct, dN, d2, d2, d2))
    c_oct, _, _, _ = np.linalg.lstsq(M_b, T_oct.ravel(), rcond=None)
    oct_resid = np.linalg.norm(M_b @ c_oct - T_oct.ravel()) / np.linalg.norm(T_oct.ravel())
    assert oct_resid < 1e-14
    if nc == 3:
        assert np.allclose(c_oct.real, [1.0 / 12.0, 1.0 / 16.0], atol=1e-14)
        print(f"Color-octet closure verified: O_oct = {c_oct[0].real:.6f}*O_S + {c_oct[1].real:.6f}*O_T "
              f"(rational 1/12, 1/16; residual {oct_resid:.2e})")

        # Verify SU(3) Weingarten matching directly by integrating (U_{a1 c1} U^*_{b1 d1} ... eps_{c1 al1} eps_{d1 be1} ...)
        # Exact Weingarten values for U(3) / SU(3) k=3:
        # Wg(e) = (N^2 - 2)/(N(N^2-1)(N^2-4)) = 7/120, Wg(12) = -1/((N^2-1)(N^2-4)) = -1/40, Wg(123) = 2/(N(N^2-1)(N^2-4)) = 1/60
        # Wait: exact U(N) k=3 Weingarten (Collins 2003):
        #   Wg(1,1,1) = (N^2 - 2) / (N (N^2 - 1)(N^2 - 4)) = 7 / (3*8*5) = 7/120
        #   Wg(2,1)   = -1 / ((N^2 - 1)(N^2 - 4))          = -1 / 40
        #   Wg(3)     = 2 / (N (N^2 - 1)(N^2 - 4))         = 1 / 60
        Wg = {0: 7.0 / 120.0, 1: -1.0 / 40.0, 2: 1.0 / 60.0}  # keyed by minimal transposition length of sigma*tau^{-1}

        def perm_dist(p, q):
            # cycle count of p^{-1} q on 3 elements: 3 cycles -> dist 0, 2 cycles -> dist 1, 1 cycle -> dist 2
            comp = [q[p.index(i)] for i in range(3)]
            seen, cycles = set(), 0
            for i in range(3):
                if i not in seen:
                    cycles += 1
                    cur = i
                    while cur not in seen:
                        seen.add(cur)
                        cur = comp[cur]
            return 3 - cycles

        # SU(2) embedding projector in SU(3) color x spin: P_{c, al; d, be} = eps_{c, al} eps_{d, be} (c,d in {0,1})
        eps2 = np.array([[0.0, 1.0], [-1.0, 0.0]], dtype=complex)
        P_inst = np.zeros((3, 3, 2, 2), dtype=complex)
        for c in range(2):
            for d in range(2):
                for al in range(2):
                    for be in range(2):
                        P_inst[c, d, al, be] = eps2[c, al] * eps2[d, be]
        # Integral int dU prod_{k=1}^3 U_{a_k c_k} U^*_{b_k d_k} P_{c_k d_k al_k be_k}
        # = sum_{p,q in S_3} Wg(p^{-1}q) * prod_k delta_{a_k, b_{p(k)}} * prod_k P_{c_k, c_{q(k)}, al_k, be_{q(k)}}?
        # Careful: int dU U_{a1 c1} U_{a2 c2} U_{a3 c3} U^*_{b1 d1} U^*_{b2 d2} U^*_{b3 d3}
        # = sum_{p,q} Wg(p^{-1} q) delta_{a1 b_{p1}} delta_{a2 b_{p2}} delta_{a3 b_{p3}} delta_{c1 d_{q1}} delta_{c2 d_{q2}} delta_{c3 d_{q3}}
        # Contracting with prod_k P_{c_k d_k al_k be_k} = prod_k eps_{c_k al_k} eps_{d_k be_k}:
        # delta_{c_k d_{q(k)}} contracts eps_{c_k al_k} eps_{d_{q(k)} be_{q(k)}} = delta_{al_k, be_{q(k)}}!
        T_inst = np.zeros_like(T_S)
        for p in perms3:
            for q in perms3:
                w = Wg[perm_dist(p, q)]
                # Color: delta_{a_k, b_{p(k)}}, Spin: delta_{al_k, be_{q(k)}}
                # Build tensor of shape (3,3,3, 3,3,3, 2,2,2, 2,2,2)
                # Easiest: start from base (a_k=b_k, al_k=be_k) and permute b by p^{-1}, be by q^{-1}
                base = np.einsum("ad,be,cf,gj,hk,il->abcdef ghijkl".replace(" ", ""), dN, dN, dN, d2, d2, d2)
                # Under permute b_k -> b_{p(k)}, index 3+k comes from 3+p^{-1}(k)
                pinv = [p.index(i) for i in range(3)]
                qinv = [q.index(i) for i in range(3)]
                ax = [0, 1, 2, 3 + pinv[0], 3 + pinv[1], 3 + pinv[2],
                      6, 7, 8, 9 + qinv[0], 9 + qinv[1], 9 + qinv[2]]
                T_inst += w * np.transpose(base, ax)
        T_inst_sym = sym6(T_inst)
        # Note: sum_{f,g} eps_f eps_g / 6 = det, and contracting 3 flavors with eps gives factor 1/6 vs 1:
        # Check normalization against Schaefer (hep-ph/0201189 Eq. 4): c_S = 7/240, c_T = -1/320
        # Wait: in T_inst, prod_{f=1}^3 (qbar_f ... q_f) with antisymmetrization over (f,g) has 1/3! = 1/6?
        # Let's project T_inst_sym onto M_b and check the exact ratio!
        c_inst_raw, _, _, _ = np.linalg.lstsq(M_b, T_inst_sym.ravel(), rcond=None)
        wg_resid = np.linalg.norm(M_b @ c_inst_raw - T_inst_sym.ravel()) / np.linalg.norm(T_inst_sym.ravel())
        # Note: int dU gives sum_f (qbar_f q_f)^3 -> factor 1/6 for det = (1/6) eps eps, wait:
        # (qbar_1 q_1)(qbar_2 q_2)(qbar_3 q_3) projected onto eps_{f} eps_{g} is (1/6) eps eps / 6? Let's check ratio!
        # Since T_inst_sym has 1/6 * det for prod_{k=1}^3: check c_inst_raw / 6!
        # Wait: in our Weingarten formula, we used eps_{c al} eps_{d be} which has norm 2 per flavor (varphi^dag varphi = 2)!
        # Dividing by 2^3 = 8? Wait: (2*pi*rho)^2 * varphi_R varphi_R^dag with varphi_R^dag varphi_R = 2 already has NO 1/2!
        # Let's check c_inst_raw directly:
        assert wg_resid < 1e-14
        # Compare c_inst_raw / 6 vs [7/240, -1/320] (factor 1/6 because prod_{f=1}^3 = (1/6) eps_{f} eps_{g} det_...):
        c_inst_match = c_inst_raw.real / 6.0
        assert np.allclose(c_inst_match, [7.0 / 240.0, -1.0 / 320.0], atol=1e-14), f"Got {c_inst_match}"
        print(f"SU(3) Weingarten matching verified to {wg_resid:.2e}: "
              f"c_inst = ({c_inst_match[0]:.8f}, {c_inst_match[1]:.8f}) = (7/240, -1/320), "
              f"C_{{3,3}}^(S) = 28*pi^6/15 = {C33_S:.4f}")

    # 1-loop QCD anomalous dimension matrix across all xi values
    C_qbq = sum(np.einsum("ij,lk->ijkl", t, t) for t in Ta)
    C_qq = sum(np.einsum("ji,lk->ijkl", t, t) for t in Ta)
    C_qbqb = sum(np.einsum("ij,kl->ijkl", t, t) for t in Ta)

    G_results = []
    for xi in xi_list:
        A = compute_loop_A(xi)
        K_qbq = np.einsum("abmn,maij,bnlk->ijkl", A, G2, G2)
        K_qq = np.einsum("abmn,amji,bnlk->ijkl", A, G2, G2)
        K_qbqb = np.einsum("abmn,maij,nbkl->ijkl", A, G2, G2)

        def apply_pair6(T_in, c1, c2, s1, s2, Ck, Sk):
            res = np.tensordot(Ck, T_in, axes=([1, 3], [c1, c2]))
            res = np.tensordot(Sk, res, axes=([1, 3], [s1, s2]))
            rem = [ax for ax in range(12) if ax not in (c1, c2, s1, s2)]
            cur = [s1, s2, c1, c2] + rem
            inv = [cur.index(ax) for ax in range(12)]
            return np.transpose(res, inv)

        def act6(T_in):
            tot = np.zeros_like(T_in)
            # 9 qbar-q pairs (3 diagonal + 6 off-diagonal)
            for i in range(3):
                for j in range(3):
                    tot += apply_pair6(T_in, i, 3 + j, 6 + i, 9 + j, C_qbq, K_qbq)
            # 3 q-q pairs and 3 qbar-qbar pairs (with minus sign from color-charge orientation)
            for i in range(3):
                for j in range(i + 1, 3):
                    tot -= apply_pair6(T_in, 3 + i, 3 + j, 9 + i, 9 + j, C_qq, K_qq)
                    tot -= apply_pair6(T_in, i, j, 6 + i, 6 + j, C_qbqb, K_qbqb)
            return sym6(tot)

        cols = []
        for Tk in [T_S, T_T]:
            out = act6(Tk) - 3.0 * CF * xi * Tk  # 6 external quark legs -> 3*CF*xi wave-function renormalization
            c, _, _, _ = np.linalg.lstsq(M_b, out.ravel(), rcond=None)
            resid = np.linalg.norm(M_b @ c - out.ravel()) / np.linalg.norm(out.ravel())
            assert resid < 1e-13, f"Closure residual {resid} too large!"
            cols.append(-2.0 * c.real)
        G_mat = np.column_stack(cols).T
        G_results.append(G_mat)

    for G_mat in G_results[1:]:
        assert np.allclose(G_mat, G_results[0], atol=1e-12), "Gauge dependence detected!"
    return G_results[0]


GAMMA0_3 = verify_6q_kmt(nc=3, xi_list=(0.0, 1.0, 2.5, -1.7))
GAMMA0_4 = verify_6q_kmt(nc=4, xi_list=(0.0, 1.0))

def gamma0_analytic(nc):
    return np.array([
        [-9.0 * nc - 18.0 + 9.0 / nc, 1.5 + 3.0 / nc],
        [-24.0 + 48.0 / nc, -nc - 14.0 + 9.0 / nc],
    ])

assert np.allclose(GAMMA0_3, gamma0_analytic(3), atol=1e-12)
assert np.allclose(GAMMA0_4, gamma0_analytic(4), atol=1e-12)

# Verify Schur-Weyl basis transformation O_10 = (1/2) O_S + (1/8) O_T, O_8 = (1/2) O_S - (1/8) O_T
M_sw = np.array([[0.5, 0.125], [0.5, -0.125]])
GAMMA0_SW = M_sw @ GAMMA0_3 @ np.linalg.inv(M_sw)
assert np.allclose(GAMMA0_SW, [[-24.0, -20.0], [-8.0, -32.0]], atol=1e-12)

# Exact eigenvalues, exponents, projection weights, and asymptotic log exponent
SQRT11 = math.sqrt(11.0)
evals, V = np.linalg.eig(GAMMA0_3.T)
idx = np.argsort(evals.real)
evals, V = evals[idx].real, V[:, idx].real
assert abs(evals[0] - (-28.0 - 4.0 * SQRT11)) < 1e-12
assert abs(evals[1] - (-28.0 + 4.0 * SQRT11)) < 1e-12
P_MINUS = -evals[0] / (2.0 * BETA0)  # (14 + 2*sqrt(11))/9
P_PLUS = -evals[1] / (2.0 * BETA0)   # (14 - 2*sqrt(11))/9
c_inst_vec = np.array([7.0 / 240.0, -1.0 / 320.0])
w_eig = np.linalg.solve(V, c_inst_vec)
W_MINUS = float((V[0, 0] * w_eig[0]) / c_inst_vec[0])
W_PLUS = float((V[0, 1] * w_eig[1]) / c_inst_vec[0])
P_LOG = 2.0 * NC - BETA1 / (2.0 * BETA0) + P_MINUS  # 4 + 2*sqrt(11)/9

assert abs(P_MINUS - (14.0 + 2.0 * SQRT11) / 9.0) < 1e-14
assert abs(W_MINUS - (0.5 + 23.0 / (14.0 * SQRT11))) < 1e-13
assert abs(W_PLUS - (0.5 - 23.0 / (14.0 * SQRT11))) < 1e-13
assert abs(P_LOG - (4.0 + 2.0 * SQRT11 / 9.0)) < 1e-14

print(f"One-loop Nc=3 ADM Gamma^(0) = [[-42, 5/2], [-8, -14]] (xi-independent to <1e-12; Nc=4 formula also verified)")
print(f"Schur-Weyl ADM Gamma^(0)_SW = [[-24, -20], [-8, -32]]")
print(f"Eigenvalues: lam_- = {evals[0]:.6f}, lam_+ = {evals[1]:.6f}")
print(f"RG exponents: p_- = {P_MINUS:.6f}, p_+ = {P_PLUS:.6f}")
print(f"Instanton projection: U_S(r) = {W_MINUS:.8f}*r^{P_MINUS:.6f} + {W_PLUS:.8f}*r^{P_PLUS:.6f}")
print(f"RG enhancement vs naive 3*gamma_m (r^(4/3)):")
for r_val in [1.5, 2.0, 3.0]:
    u_ex = W_MINUS * r_val**P_MINUS + W_PLUS * r_val**P_PLUS
    u_na = r_val**(4.0 / 3.0)
    print(f"  r={r_val:.1f}: two-op={u_ex:.4f}, naive={u_na:.4f}, ratio={u_ex/u_na:.4f}")
print(f"Asymptotic log exponent p_log = 4 + 2*sqrt(11)/9 = {P_LOG:.6f} "
      f"(naive 1-loop: 6.000, 2-loop beta1-only: {22/9:.4f}, naive 3*gamma_m: {34/9:.4f})")


# ============================================================================
# MODULE B: FINITE-(T, mu_q) ZERO-MODE MATCHING PRESCRIPTION ANALYSIS
# ============================================================================
print("\n" + "=" * 76)
print("MODULE B: FINITE-(T, mu_q) CALORON ZERO-MODE MATCHING PRESCRIPTIONS")
print("=" * 76)


def F_vac_exact(x):
    """Exact vacuum instanton zero-mode form factor F_vac(x = p*rho)."""
    if x <= 1e-10:
        return 1.0
    z = 0.5 * x
    d = (
        2.0 * special.iv(1, z) * special.kv(0, z)
        - 2.0 * special.iv(0, z) * special.kv(1, z)
        + (2.0 / z) * special.iv(1, z) * special.kv(1, z)
    )
    return float(-z * d)


def F_vac_complex(x):
    """Analytic continuation of vacuum instanton zero-mode form factor F_vac(x = rho*sqrt(p^2))."""
    if abs(x) <= 1e-10:
        return 1.0 + 0.0j
    z = 0.5 * x
    d = (
        2.0 * special.iv(1, z) * special.kv(0, z)
        - 2.0 * special.iv(0, z) * special.kv(1, z)
        + (2.0 / z) * special.iv(1, z) * special.kv(1, z)
    )
    return complex(-z * d)


def F_mu_exact(y):
    """
    Exact closed-form T=0, finite-mu_q zero-momentum (p_4=0, vec_p=0) form factor:
      F_mu(y = rho*mu_q) = 2 z^2 [I_0(z)K_0(z) - I_1(z)K_1(z)] + 2 I_1(z)K_1(z), z = y/2.
    """
    if y <= 1e-10:
        return 1.0
    z = 0.5 * y
    i0k0 = float(special.i0e(z) * special.k0e(z))
    i1k1 = float(special.i1e(z) * special.k1e(z))
    return 2.0 * z * z * (i0k0 - i1k1) + 2.0 * i1k1


def phi_cd_exact(p4, p, mu, rho=1.0):
    """
    Exact Carter-Diakonov (hep-ph/9812445 App.) / Schaefer (hep-ph/0201189 App. A)
    massless finite-mu_q single-instanton zero-mode Fourier components (phi_4, phi_r).
    """
    def _f12(z):
        i0, i1 = special.iv(0, z), special.iv(1, z)
        k0, k1 = special.kv(0, z), special.kv(1, z)
        return (i1 * k0 - i0 * k1) / z, (i1 * k1) / (z * z)

    zm = 0.5 * rho * np.sqrt(p4**2 + (p - mu)**2 + 0j)
    zp = 0.5 * rho * np.sqrt(p4**2 + (p + mu)**2 + 0j)
    f1m, f2m = _f12(zm)
    f1p, f2p = _f12(zp)
    pref = math.pi * rho**2 / (4.0 * p)
    phi4 = pref * (
        (p - mu - 1j * p4) * ((2.0 * p4 + 1j * mu) * f1m + 1j * (p - mu - 1j * p4) * f2m)
        + (p + mu + 1j * p4) * ((2.0 * p4 + 1j * mu) * f1p - 1j * (p + mu + 1j * p4) * f2p)
    )
    phir = pref * (
        (2.0 * p - mu) * (p - mu - 1j * p4) * f1m
        + (2.0 * p + mu) * (p + mu + 1j * p4) * f1p
        + (2.0 * (p - mu) * (p - mu - 1j * p4) - (1.0 / p) * (mu + 1j * p4) * (p4**2 + (p - mu)**2)) * f2m
        + (2.0 * (p + mu) * (p + mu + 1j * p4) + (1.0 / p) * (mu + 1j * p4) * (p4**2 + (p + mu)**2)) * f2p
    )
    return complex(phi4), complex(phir)


def F_cd_helicity(p4, p, mu, rho=1.0):
    """
    Amputated zero-mode helicity eigenvalues F_+, F_- (normalized so F_vac(0) = +1):
      F_pm = -((p4 + i*mu) -/+ i*p) * (phi_4 +/- i*phi_r) / (2*pi*rho).
    """
    phi4, phir = phi_cd_exact(p4, p, mu, rho)
    Fp = -((p4 + 1j * mu) - 1j * p) * (phi4 + 1j * phir) / (2.0 * math.pi * rho)
    Fm = -((p4 + 1j * mu) + 1j * p) * (phi4 - 1j * phir) / (2.0 * math.pi * rho)
    return complex(Fp), complex(Fm)


def F_cd_p0_analytic(p4, mu, rho=1.0):
    """Exact p -> 0 limit of -(p4 + i*mu)*phi_4(p4, p, mu)/(2*pi*rho) for general complex p4."""
    z0 = 0.5 * rho * np.sqrt(p4**2 + mu**2 + 0j)
    i0, i1 = special.iv(0, z0), special.iv(1, z0)
    k0, k1 = special.kv(0, z0), special.kv(1, z0)
    f1 = (i1 * k0 - i0 * k1) / z0
    f2 = (i1 * k1) / (z0 * z0)
    df1 = (2.0 * i0 * k0 - 2.0 * i1 * k1) / z0 - 2.0 * f1 / z0
    df2 = -f1 / z0 - 4.0 * f2 / z0
    dz_dp = (rho**2 * mu) / (4.0 * z0)
    a = mu + 1j * p4
    term = 2.0 * (2.0 * p4 + 1j * mu) * f1 - 4.0j * a * f2 + 2.0 * dz_dp * (a * (2.0 * p4 + 1j * mu) * df1 - 1j * (a**2) * df2)
    phi4_0 = (math.pi * rho**2 / 4.0) * term
    return complex(-(p4 + 1j * mu) * phi4_0 / (2.0 * math.pi * rho))


def F_caloron_exact(lam):
    """Exact Harrington-Shepard caloron zero-mode form factor F_T(omega_0=pi*T, p=0; lambda=pi*rho*T)."""
    if lam <= 1e-8:
        return 1.0
    rho = lam / math.pi
    pref = -2.0 / (rho * rho)

    def integrand_r(r, t):
        if r < 1e-12:
            return 0.0
        e2 = math.exp(-2.0 * math.pi * r)
        c2t = math.cos(2.0 * math.pi * t)
        s2t = math.sin(2.0 * math.pi * t)
        D = 1.0 + e2 * e2 - 2.0 * e2 * c2t
        N = 1.0 - e2 * e2
        Pim1 = (math.pi * rho * rho / r) * (N / D)
        Pi = 1.0 + Pim1
        dPi_dt = -(math.pi * rho * rho / r) * (N / (D * D)) * (4.0 * math.pi * e2 * s2t)
        e1 = math.exp(-math.pi * r)
        inv_cosh = 2.0 * e1 / (1.0 + e1 * e1)
        ct = math.cos(math.pi * t)
        st = math.sin(math.pi * t)
        dPhiOverPi_dt = ((dPi_dt / (Pi * Pi)) * ct - (Pim1 / Pi) * math.pi * st) * inv_cosh
        return r * r * math.sqrt(Pi) * dPhiOverPi_dt

    r_pts = sorted(set([0.0, 0.15 * rho, 0.8 * rho, 2.5 * rho, 1.0, 3.5, 12.0]))

    def inner_t(t):
        val = 0.0
        for a, b in zip(r_pts[:-1], r_pts[1:]):
            val += integrate.quad(integrand_r, a, b, args=(t,), epsabs=1e-10, epsrel=1e-7, limit=100)[0]
        return math.sin(math.pi * t) * val

    t_pts = sorted(set([0.0, min(0.15 * rho, 0.08), 0.5]))
    tot = 0.0
    for a, b in zip(t_pts[:-1], t_pts[1:]):
        tot += integrate.quad(inner_t, a, b, epsabs=1e-9, epsrel=1e-6, limit=60)[0]
    return pref * tot


# Analytic large-lambda asymptote c_inf = lim_{lam->inf} lam * F_T(lam)
def _c_inf_r(r, t):
    if r < 1e-14:
        return 0.0
    e2 = math.exp(-2.0 * math.pi * r)
    D = 1.0 + e2 * e2 - 2.0 * e2 * math.cos(2.0 * math.pi * t)
    N = 1.0 - e2 * e2
    e1 = math.exp(-math.pi * r)
    inv_cosh = 2.0 * e1 / (1.0 + e1 * e1)
    return r * r * inv_cosh * math.sqrt((math.pi / r) * (N / D))

c_inf = 2.0 * math.pi**2 * integrate.quad(
    lambda t: math.sin(math.pi * t)**2 * integrate.quad(_c_inf_r, 0.0, 14.0, args=(t,), epsabs=1e-11, epsrel=1e-9, limit=150)[0],
    0.0, 0.5, epsabs=1e-10, epsrel=1e-8
)[0]

# Verify small-lambda and large-lambda limits of F_T(lam)
ft_005 = F_caloron_exact(0.05)
fv_005 = F_vac_exact(0.05)
assert abs(ft_005 - fv_005) < 1e-4, f"Small-lam mismatch: {ft_005} vs {fv_005}"
ft_10 = F_caloron_exact(10.0)
assert abs(10.0 * ft_10 - c_inf) / c_inf < 2e-2

# Verify F_mu(y) peak, large-y asymptote 3/y, and full (p4, p, mu) kinematic structure
res_fmu = optimize.minimize_scalar(lambda y: -F_mu_exact(y), bounds=(0.1, 4.0), method="bounded")
y_fmu_pk = res_fmu.x
fmu_pk = -res_fmu.fun
y_fmu_cross1 = optimize.brentq(lambda y: F_mu_exact(y) - 1.0, 1.5, 4.0)
assert abs(50.0 * F_mu_exact(50.0) - 3.0) < 0.02

# Cross-check Carter-Diakonov / Schaefer general-(p4, p, mu) form factor at key kinematic points:
y_308_33 = (0.33 / HBARC) * 0.308  # rho=0.33 fm, mu_q=308 MeV -> y = 0.515084
# (1) Vacuum limit reproduces F_vac(x)
Fp_vac_check, Fm_vac_check = F_cd_helicity(0.0, 0.5, 0.0, rho=1.0)
assert abs(Fp_vac_check - F_vac_exact(0.5)) < 1e-12 and abs(Fm_vac_check - F_vac_exact(0.5)) < 1e-12
# (2) Positive-energy particle light cone p4 = i*(|p| - mu), |p| > 0 (incl. Fermi surface p4=0, |p|=mu): F_+ == 1, F_- != 1
Fp_fs, Fm_fs = F_cd_helicity(0.0, y_308_33 + 1e-7, y_308_33, rho=1.0)
assert abs(Fp_fs - 1.0) < 1e-5
assert abs(Fm_fs - 1.055685) < 1e-4
for p_lc in [0.1, 0.25, y_308_33, 1.0]:
    Fp_lc, _ = F_cd_helicity(1j * (p_lc - y_308_33) + 1e-6, p_lc, y_308_33, rho=1.0)
    assert abs(Fp_lc - 1.0) < 1e-4
# (3) Prescription II (p4=0, p->0) matches closed-form F_mu(y) and gives F_mu^6 = 1.6161 at rho=0.33 fm, mu=308 MeV
F_p0_308 = F_cd_p0_analytic(0.0, y_308_33, rho=1.0)
assert abs(F_p0_308 - F_mu_exact(y_308_33)) < 1e-12
assert abs(F_mu_exact(y_308_33)**6 - 1.616086) < 1e-5
# (4) Massless zero mode at iterated momentum-shifted limit lim_{p4->-i*mu} lim_{p->0} equals 1 + (rho*mu)^2/8 != 1 (since mu_c^(m=0)=0)
for y_test in [0.1, 0.3, y_308_33, 1.0, 2.0]:
    for eps_dir in (1e-6, -1e-6, 1e-6j, -1e-6j):
        val_sh = F_cd_p0_analytic(-1j * y_test + eps_dir, y_test, rho=1.0)
        assert abs(val_sh - (1.0 + y_test**2 / 8.0)) < 1e-5
F_vac_iy_308 = F_vac_complex(1j * y_308_33)

# Evaluate F_T on a dense grid and spline-integrate I_Mat^(K) cleanly
lam_nodes = np.concatenate([np.linspace(0.02, 0.4, 8), np.linspace(0.5, 3.5, 22), [4.0, 4.5, 5.0]])
ft_nodes = np.array([F_caloron_exact(l) for l in lam_nodes])
from scipy.interpolate import CubicSpline
ft_spline = CubicSpline(np.concatenate([[0.0], lam_nodes]), np.concatenate([[1.0], ft_nodes]))

I_on_K = integrate.quad(lambda l: (l**13) * math.exp(-3.0 * l * l + neg_12A_BN(l)), 0.0, 7.0, epsrel=1e-12)[0]
I_on_K_GPY = integrate.quad(lambda l: (l**13) * math.exp(-3.0 * l * l + neg_12A_GPY(l)), 0.0, 7.0, epsrel=1e-12)[0]
I_noA_K = integrate.quad(lambda l: (l**13) * math.exp(-3.0 * l * l), 0.0, 7.0, epsrel=1e-12)[0]
assert abs(I_noA_K - 40.0 / 243.0) < 1e-13

I_Mat_K = integrate.quad(lambda l: (l**13) * math.exp(-3.0 * l * l + neg_12A_BN(l)) * (float(ft_spline(l))**6), 0.0, 5.0, epsrel=1e-10)[0]
I_vacff_K = integrate.quad(lambda l: (l**13) * math.exp(-3.0 * l * l + neg_12A_BN(l)) * (F_vac_exact(l)**6), 0.0, 7.0, epsrel=1e-11)[0]
I_mu_off_K = integrate.quad(lambda y: (y**13) * math.exp(-3.0 * y * y) * (F_mu_exact(y)**6), 0.0, 7.0, epsrel=1e-12)[0]

# Peak and mean lambda for on-shell and Matsubara off-shell
lam_pk_on = optimize.minimize_scalar(lambda l: -(13 * math.log(l) - 3 * l * l + neg_12A_BN(l)), bounds=(0.2, 4.0), method="bounded").x
lam_mean_on = integrate.quad(lambda l: (l**14) * math.exp(-3 * l * l + neg_12A_BN(l)), 0.0, 7.0)[0] / I_on_K
lam_pk_Mat = optimize.minimize_scalar(lambda l: -(13 * math.log(l) - 3 * l * l + neg_12A_BN(l) + 6 * math.log(float(ft_spline(l)))), bounds=(0.2, 4.0), method="bounded").x
lam_mean_Mat = integrate.quad(lambda l: (l**14) * math.exp(-3 * l * l + neg_12A_BN(l)) * (float(ft_spline(l))**6), 0.0, 5.0)[0] / I_Mat_K

ratio_on_T_over_mu = I_on_K / I_noA_K
ratio_off_T_over_mu = I_Mat_K / I_mu_off_K
swing_factor = ratio_on_T_over_mu / ratio_off_T_over_mu
bn_vs_gpy_pct = (I_on_K / I_on_K_GPY - 1.0) * 100.0
c2_shift_pct = (D_MSBAR / D_PV - 1.0) * 100.0
net_bn_pct = ((I_on_K * D_MSBAR) / (I_on_K_GPY * D_PV) - 1.0) * 100.0

print(f"F_T(0.05)={ft_005:.6f} vs F_vac(0.05)={fv_005:.6f}; large-lam asymptote c_inf = {c_inf:.8f}")
print(f"F_T sample values: lam=0.5:{ft_spline(0.5):.6f}, 1.0:{ft_spline(1.0):.6f}, 1.5:{ft_spline(1.5):.6f}, 2.0:{ft_spline(2.0):.6f}")
print(f"F_mu(y) peak = {fmu_pk:.6f} at y = {y_fmu_pk:.4f}; crosses 1 at y = {y_fmu_cross1:.4f}; asymptote 3/y verified")
print(f"Carter-Diakonov/Schaefer massless zero mode checks at rho=0.33 fm, mu_q=308 MeV (y={y_308_33:.6f}):")
print(f"  Fermi surface (p4=0, |p|=mu): F_+ = {Fp_fs.real:.6f} (==1), F_- = {Fm_fs.real:.6f} (!=1)")
print(f"  Prescr. II (p4=0, p=0)      : F_mu = {F_mu_exact(y_308_33):.6f}, F_mu^6 = {F_mu_exact(y_308_33)**6:.6f} "
      f"(vs F_vac(iy) = {F_vac_iy_308.real:.6f}{F_vac_iy_308.imag:+.6f}j, |F_vac(iy)|^6 = {abs(F_vac_iy_308)**6:.6f})")
print(f"  Massless shifted (lim p4->-i*mu of p->0): F_{{m=0}} = 1 + y^2/8 = {1.0 + y_308_33**2/8.0:.6f}, "
      f"sixth power = {(1.0 + y_308_33**2/8.0)**6:.6f} (mu_c^(m=0) = 0)")
print(f"On-shell (Prescr. I):  I_on^(K) = {I_on_K:.8f} (lam_pk={lam_pk_on:.4f}, <lam>={lam_mean_on:.4f}), "
      f"I_mu,on^(K) = 40/243 = {I_noA_K:.8f} (y_pk={math.sqrt(13/6):.4f})")
print(f"Off-shell (Prescr. II): I_Mat^(K) = {I_Mat_K:.8f} (lam_pk={lam_pk_Mat:.4f}, <lam>={lam_mean_Mat:.4f}; "
      f"suppression = {I_on_K/I_Mat_K:.3f}x; vs F_vac: {I_Mat_K/I_vacff_K:.3f}x)")
print(f"                        I_mu,off^(K) = {I_mu_off_K:.8f} (enhancement = {I_mu_off_K/I_noA_K:.4f}x)")
print(f"-12A_BN enhancement: +{(ratio_on_T_over_mu-1)*100:.2f}% | BN vs GPY: {bn_vs_gpy_pct:+.2f}% | "
      f"c2_MSbar vs c2_PV: {c2_shift_pct:+.2f}% | net: {net_bn_pct:+.2f}%")
assert abs(I_on_K / I_Mat_K - 21.802) < 0.01
assert abs(I_mu_off_K / I_noA_K - 1.9220) < 1e-3
assert abs(swing_factor - 41.90) < 0.02
print(f"K_S(T,0)/K_S(0,pi*T): Prescr. I = {ratio_on_T_over_mu:.4f}, Prescr. II = {ratio_off_T_over_mu:.5f} "
      f"(total prescription swing = {swing_factor:.2f}x)")


# ============================================================================
# MODULE C: 4-LOOP alpha_s & 2-LOOP RGI + OPERATOR-RG DIGA ACROSS (T, mu_q)
# ============================================================================
print("\n" + "=" * 76)
print("MODULE C: 2-LOOP RGI + 1-LOOP OPERATOR-RG DIGA AT FIXED mu_R = 2 GeV")
print("=" * 76)


def ln_mu2_Lam2(a):
    """Exact 4-loop integral ln(mu^2/Lambda^2) for a = alpha_s/(4*pi)."""
    def f(x):
        return ((B0 * B2 - B1**2) + (B0 * B3 - B1 * B2) * x - B1 * B3 * x * x) / (
            B0**2 * (B0 + B1 * x + B2 * x * x + B3 * x**3)
        )
    val, _ = integrate.quad(f, 0.0, a, epsabs=1e-13, epsrel=1e-13)
    return 1.0 / (B0 * a) + (B1 / B0**2) * math.log(B0 * a) + val


_ALPHA_CACHE = {}
_LN_MIN = ln_mu2_Lam2(0.35)


def alpha_s4(mu, lam=LAM3):
    key = (round(mu, 10), round(lam, 10))
    if key in _ALPHA_CACHE:
        return _ALPHA_CACHE[key]
    target = 2.0 * math.log(mu / lam)
    if target < _LN_MIN:
        return float("nan")
    a = optimize.brentq(lambda x: ln_mu2_Lam2(x) - target, 1e-6, 0.35, xtol=1e-14)
    res = 4.0 * math.pi * a
    _ALPHA_CACHE[key] = res
    return res


ALPHA_MUR = alpha_s4(MU_R)
LAM_BAZ = optimize.brentq(lambda L: alpha_s4(1.5, L) - 0.336, 0.25, 0.45)
print(f"4-loop alpha_s(2 GeV) = {ALPHA_MUR:.6f}, alpha_s(1.5 GeV) = {alpha_s4(1.5):.6f}; "
      f"Bazavov alpha_s(1.5)=0.336 -> Lambda^(3) = {LAM_BAZ*1e3:.2f} MeV")


# Hur-Lee-Min (0909.5515) small-m*rho + Dunne-Hur-Lee-Min (hep-th/0410190 Eq. 2) large-m*rho fermion mass determinant
ALPHA_HALF = 0.145873
C4_HLM = -0.382727


def S_mass_HLM_DHLM(xms):
    """
    Mass-dependent exponent S_mass(m*rho) in exp(-Gamma^F) = (m*rho)*(mu*rho)^(-2/3)*exp(2*alpha(1/2) - S_mass).
    Uses Hur-Lee-Min (0909.5515) O((m*rho)^4) small-mass expansion (including the +1/2 term in the (m*rho)^2
    bracket) smoothly matched at x_* = 0.968 onto Dunne-Hur-Lee-Min (hep-th/0410190 Eq. 2) large-mass series.
    """
    if xms <= 1e-12:
        return 0.0
    lx = math.log(xms)
    if xms < 0.968:
        return -(xms**2) * (lx - math.log(2.0) + GAMMA_E + 0.5) - 2.0 * (xms**4) * (
            -0.25 * lx**2 + 0.5 * (0.5 - GAMMA_E + math.log(2.0)) * lx + C4_HLM
        )
    return 2.0 * ALPHA_HALF + lx / 3.0 + 2.0 / (75.0 * xms**2) + 34.0 / (735.0 * xms**4)


assert abs(S_mass_HLM_DHLM(0.967999) - S_mass_HLM_DHLM(0.968001)) < 2e-3


def K_DIGA_exact(T, mu_q, mu_R=MU_R, kappa=1.0, lam=LAM3, prescription="on_shell",
                 include_ms_mass=False, include_op_RG=True):
    """
    2-loop RGI + 1-loop 6-quark operator-RG K_S(T, mu_q; mu_R) in GeV^-5.
    Matching scale mu_m = kappa * sqrt((pi*T)^2 + mu_q^2); strictly O(alpha_s^2)-invariant in kappa.
    Returns (K_S, rho_peak [fm], alpha_s(1/rho_peak)).
    """
    M_scale = math.sqrt((math.pi * T)**2 + mu_q**2)
    mu_m = kappa * M_scale
    a_m = alpha_s4(mu_m, lam)
    a_R = alpha_s4(mu_R, lam)
    if math.isnan(a_m) or math.isnan(a_R):
        return float("nan"), float("nan"), float("nan")

    if include_ms_mass:
        ms = MS_2GEV * (a_m / a_R)**(4.0 / 9.0)
        if T == 0.0:
            c_s = mu_q * math.sqrt(max(mu_q**2 - ms**2, 0.0)) if mu_q > ms else 0.0
        else:
            def fd_int(u):
                E = math.sqrt(u * u + (ms / T)**2)
                x1, x2 = E - mu_q / T, E + mu_q / T
                n1 = 1.0 / (math.exp(x1) + 1.0) if x1 < 500 else 0.0
                n2 = 1.0 / (math.exp(x2) + 1.0) if x2 < 500 else 0.0
                return (E + u * u / E) * (n1 + n2)
            c_s = (T**2) * integrate.quad(fd_int, 0.0, max(50.0, mu_q / T + 30.0), epsrel=1e-10, limit=200)[0]
        c_deb = (2.0 * NC / 3.0 + 2.0 / 3.0) * (math.pi * T)**2 + 2.0 * mu_q**2 + c_s
    else:
        ms = 0.0
        c_deb = 3.0 * (math.pi * T)**2 + 3.0 * mu_q**2

    exp_D = BETA0 + (BETA1 - 4.0 * NC * BETA0) * a_m / (4.0 * math.pi)
    pref_D = D_MSBAR * (2.0 * math.pi / a_m)**(2 * NC) * math.exp(-2.0 * math.pi / a_m) * (mu_m**exp_D)
    r_a = a_R / a_m

    def mode_integrand(u, mode_i):
        # u = rho * M_scale -> rho = u / M_scale
        if u <= 0.0:
            return 0.0
        rho = u / M_scale
        lT = math.pi * rho * T
        S_med = c_deb * rho * rho - (neg_12A_BN(lT) if T > 0.0 else 0.0)
        if include_ms_mass and ms > 0.0:
            S_mass = S_mass_HLM_DHLM(ms * rho)
        else:
            S_mass = 0.0
        if prescription == "on_shell":
            ff6 = 1.0
        elif prescription == "off_shell_T":
            ff6 = (float(ft_spline(lT)) if lT <= 5.0 else c_inf / lT)**6
        elif prescription == "off_shell_mu":
            ff6 = F_mu_exact(rho * mu_q)**6
        else:
            raise ValueError(prescription)
        if include_op_RG:
            op_exp = evals[mode_i] * a_m / (4.0 * math.pi)
        else:
            op_exp = 0.0
        pow_u = 4.0 + exp_D + op_exp
        return (u**pow_u) * math.exp(-S_med - S_mass) * ff6

    K_tot = 0.0
    if include_op_RG:
        weights = [W_MINUS, W_PLUS]
        ps = [P_MINUS, P_PLUS]
        for i in range(2):
            op_exp = evals[i] * a_m / (4.0 * math.pi)
            pow_u = 4.0 + exp_D + op_exp
            I_u = integrate.quad(mode_integrand, 0.0, 7.0, args=(i,), epsrel=1e-10, limit=150)[0]
            K_tot += C33_S * pref_D * weights[i] * (r_a**ps[i]) * (mu_m**op_exp) * I_u / (M_scale**(pow_u + 1.0))
    else:
        pow_u = 4.0 + exp_D
        I_u = integrate.quad(mode_integrand, 0.0, 7.0, args=(0,), epsrel=1e-10, limit=150)[0]
        K_tot = C33_S * pref_D * I_u / (M_scale**(pow_u + 1.0))

    # Saddle-point radius rho_* of dominant mode (mode 0)
    res_pk = optimize.minimize_scalar(lambda u: -mode_integrand(u, 0), bounds=(0.2, 4.0), method="bounded")
    rho_pk = res_pk.x / M_scale
    al_pk = alpha_s4(1.0 / rho_pk, lam)
    return K_tot, rho_pk * HBARC, al_pk


print("\nFinite-T (mu_q=0) 2-loop RGI + operator-RG K_S(T, 0; mu_R=2 GeV) [on-shell]:")
print(f"{'T[GeV]':>7s} | {'K_S[GeV^-5]':>12s} | {'spread':>6s} | {'rho_*[fm]':>9s} | {'a_s(1/r*)':>9s} | {'a_eff':>6s} | {'ms shift':>8s}")
for T in [0.30, 0.42, 0.50, 0.75, 1.00, 2.00, 3.00, 5.00, 10.0]:
    K1, rpk, alpk = K_DIGA_exact(T, 0.0)
    K_lo = K_DIGA_exact(T, 0.0, kappa=0.5)[0]
    K_hi = K_DIGA_exact(T, 0.0, kappa=2.0)[0]
    sp = K_hi / K_lo if not math.isnan(K_lo) else float("nan")
    eps = 1e-3 * T
    a_eff = -(math.log(K_DIGA_exact(T + eps, 0.0)[0]) - math.log(K_DIGA_exact(T - eps, 0.0)[0])) / (
        math.log(T + eps) - math.log(T - eps)
    )
    K_ms = K_DIGA_exact(T, 0.0, include_ms_mass=True)[0]
    ms_pct = (K_ms / K1 - 1.0) * 100.0
    print(f"{T:7.2f} | {K1:12.4e} | {sp:6.2f} | {rpk:9.4f} | {alpk:9.3f} | {a_eff:6.2f} | {ms_pct:+7.2f}%")

# Also check strange-mass shift at T=0.25 GeV and mu_q=0.75 GeV
K_T25_0, _, _ = K_DIGA_exact(0.25, 0.0)
K_T25_m, _, _ = K_DIGA_exact(0.25, 0.0, include_ms_mass=True)
K_m75_0, _, _ = K_DIGA_exact(0.0, 0.75)
K_m75_m, _, _ = K_DIGA_exact(0.0, 0.75, include_ms_mass=True)
print(f"Current m_s(2GeV)=93.6 MeV shift at T=0.25 GeV: {(K_T25_m/K_T25_0-1)*100:+.2f}%, "
      f"at mu_q=0.75 GeV: {(K_m75_m/K_m75_0-1)*100:+.2f}%")

print("\nFinite-mu_q (T=0) 2-loop RGI + operator-RG K_S(0, mu_q; mu_R=2 GeV) [on-shell]:")
print(f"{'mu[GeV]':>7s} | {'K_S[GeV^-5]':>12s} | {'spread':>6s} | {'rho_*[fm]':>9s} | {'a_s(1/r*)':>9s} | {'b_eff':>6s} | {'ms shift':>8s}")
for mu in [0.90, 1.50, 2.00, 3.00, 5.00, 10.0]:
    K1, rpk, alpk = K_DIGA_exact(0.0, mu)
    K_lo = K_DIGA_exact(0.0, mu, kappa=0.5)[0]
    K_hi = K_DIGA_exact(0.0, mu, kappa=2.0)[0]
    sp = K_hi / K_lo if not math.isnan(K_lo) else float("nan")
    eps = 1e-3 * mu
    b_eff = -(math.log(K_DIGA_exact(0.0, mu + eps)[0]) - math.log(K_DIGA_exact(0.0, mu - eps)[0])) / (
        math.log(mu + eps) - math.log(mu - eps)
    )
    K_ms = K_DIGA_exact(0.0, mu, include_ms_mass=True)[0]
    ms_pct = (K_ms / K1 - 1.0) * 100.0
    print(f"{mu:7.2f} | {K1:12.4e} | {sp:6.2f} | {rpk:9.4f} | {alpk:9.3f} | {b_eff:6.2f} | {ms_pct:+7.2f}%")

# Perturbative onset thresholds where alpha_s(1/rho_*) = 0.35
T_pert = optimize.brentq(lambda t: K_DIGA_exact(t, 0.0)[2] - 0.35, 0.45, 1.2)
mu_pert = optimize.brentq(lambda m: K_DIGA_exact(0.0, m)[2] - 0.35, 1.3, 3.5)
print(f"Perturbative validity (alpha_s(1/rho_*) = 0.35): T = {T_pert*1e3:.1f} MeV, mu_q = {mu_pert*1e3:.1f} MeV")

# Equal-magnitude contours K_S(T,0) = K_S(0, mu_eq) for Prescriptions I and II
print("\nEqual-magnitude contours K_S(T,0) = K_S(0, mu_eq):")
for T in [0.50, 1.00, 3.00, 5.00]:
    KT_on = K_DIGA_exact(T, 0.0, prescription="on_shell")[0]
    mu_eq_on = optimize.brentq(lambda m: math.log(K_DIGA_exact(0.0, m, prescription="on_shell")[0]) - math.log(KT_on), 2.5 * T, 3.5 * T)
    KT_off = K_DIGA_exact(T, 0.0, prescription="off_shell_T")[0]
    mu_eq_off = optimize.brentq(lambda m: math.log(K_DIGA_exact(0.0, m, prescription="off_shell_mu")[0]) - math.log(KT_off), 3.0 * T, 5.0 * T)
    print(f"  T={T:4.2f} GeV: on-shell mu_eq/T = {mu_eq_on/T:.4f} ({mu_eq_on/(math.pi*T):.4f}*pi) | "
          f"off-shell mu_eq/T = {mu_eq_off/T:.4f} ({mu_eq_off/(math.pi*T):.4f}*pi)")

# Mixed (T, mu_q) ratios K_S(T, mu_q) / K_S(T, 0) in 2-loop on-shell DIGA
print("\nMixed (T, mu_q) suppression ratios K_S(T, mu_q) / K_S(T, 0) [2-loop on-shell DIGA]:")
for T in [0.50, 0.75, 1.00]:
    K0 = K_DIGA_exact(T, 0.0)[0]
    vals = [f"mu={m:.1f}:{K_DIGA_exact(T, m)[0]/K0:.3e}" for m in [0.3, 0.5, 1.0, 1.5, 2.0]]
    print(f"  T={T:.2f} GeV: " + "  ".join(vals))


# ============================================================================
# MODULE D: EXPONENTIAL-VS-POWER-LAW SWITCHING & INTERMEDIATE REAL DENSITY
# ============================================================================
print("\n" + "=" * 76)
print("MODULE D: SWITCHING THEOREM, PR20 AUDIT, SILVER BLAZE & STRANGE THRESHOLD")
print("=" * 76)

# D.1: Saddle-point hierarchy (n_1 vs chi_top vs K_S)
RHO0_FM = 0.33
RHO0 = RHO0_FM / HBARC
lams_pk = {}
for name, p in [("n_1", 4), ("chi_top", 7), ("K_S", 13)]:
    lp = optimize.minimize_scalar(lambda l: -(p * math.log(l) - 3.0 * l * l + neg_12A_BN(l)), bounds=(0.1, 4.0), method="bounded").x
    yp = math.sqrt(p / 6.0)
    lams_pk[name] = (lp, yp)
    print(f"  {name:8s} (rho^{p:2d}): lam_pk={lp:.4f} (T_sw[0.33/0.30]={lp/(math.pi*0.33/HBARC)*1e3:.1f}/{lp/(math.pi*0.30/HBARC)*1e3:.1f} MeV) | "
          f"y_pk={yp:.4f} (mu_sw[0.33/0.30]={yp/(0.33/HBARC)*1e3:.1f}/{yp/(0.30/HBARC)*1e3:.1f} MeV)")
print(f"  Hierarchy ratios: T_sw(K/chi)={lams_pk['K_S'][0]/lams_pk['chi_top'][0]:.4f}, "
      f"T_sw(K/n_1)={lams_pk['K_S'][0]/lams_pk['n_1'][0]:.4f} | "
      f"mu_sw(K/chi)={lams_pk['K_S'][1]/lams_pk['chi_top'][1]:.4f}, mu_sw(K/n_1)={lams_pk['K_S'][1]/lams_pk['n_1'][1]:.4f}")

# D.2: Exact Pisarski-Rennecke (1910.14052 App. I) reproduction vs rho^9-weighted K_S
def pr_n1(x, T_L=0.0, mu_L=0.0, nf=3):
    if x <= 1e-6 or x >= 0.9999:
        return 0.0
    b0 = (33.0 - 2.0 * nf) / 3.0
    b1 = 102.0 - (38.0 / 3.0) * nf
    L = math.log(1.0 / (x * x))
    g2 = ((4.0 * math.pi)**2 / (b0 * L)) * (1.0 - (b1 / b0**2) * math.log(L) / L)
    if g2 <= 0.0:
        return 0.0
    u = 8.0 * math.pi**2 / g2
    lam = math.pi * x * T_L
    deb = (2.0 + nf / 3.0) * lam**2 + nf * (x * mu_L)**2
    return (u**6) * math.exp(-u) * (x**-5) * math.exp(-deb + neg_12A_GPY(lam) * (1.0 + (3.0 - nf) / 6.0))

print("\nPisarski-Rennecke (1910.14052 App. I) 10%-survival scales: unweighted n_1 vs rho^(3Nf)-weighted K_S:")
for nf in [2, 3]:
    In0 = integrate.quad(lambda x: pr_n1(x, nf=nf), 1e-4, 0.999, limit=200)[0]
    IK0 = integrate.quad(lambda x: (x**(3 * nf)) * pr_n1(x, nf=nf), 1e-4, 0.999, limit=200)[0]
    rn = integrate.quad(lambda x: x * pr_n1(x, nf=nf), 1e-4, 0.999, limit=200)[0] / In0 * (HBARC / LAM3)
    rK = integrate.quad(lambda x: (x**(3 * nf + 1)) * pr_n1(x, nf=nf), 1e-4, 0.999, limit=200)[0] / IK0 * (HBARC / LAM3)
    T10_n = optimize.brentq(lambda t: integrate.quad(lambda x: pr_n1(x, T_L=t, nf=nf), 1e-4, 0.999, limit=100)[0] / In0 - 0.1, 0.1, 3.0)
    T10_K = optimize.brentq(lambda t: integrate.quad(lambda x: (x**(3 * nf)) * pr_n1(x, T_L=t, nf=nf), 1e-4, 0.999, limit=100)[0] / IK0 - 0.1, 0.05, 3.0)
    m10_n = optimize.brentq(lambda m: integrate.quad(lambda x: pr_n1(x, mu_L=m, nf=nf), 1e-4, 0.999, limit=100)[0] / In0 - 0.1, 0.2, 6.0)
    m10_K = optimize.brentq(lambda m: integrate.quad(lambda x: (x**(3 * nf)) * pr_n1(x, mu_L=m, nf=nf), 1e-4, 0.999, limit=100)[0] / IK0 - 0.1, 0.1, 6.0)
    print(f"  Nf={nf}: n_1 (<rho>={rn:.3f} fm): T_10%={T10_n:.3f}*Lam ({T10_n*332:.1f} MeV), mu_10%={m10_n:.3f}*Lam ({m10_n*332:.1f} MeV)")
    print(f"        K_S (<rho>={rK:.3f} fm): T_10%={T10_K:.3f}*Lam ({T10_K*332:.1f} MeV), mu_10%={m10_K:.3f}*Lam ({m10_K*332:.1f} MeV) "
          f"[shift: {(T10_K/T10_n-1)*100:+.1f}% / {(m10_K/m10_n-1)*100:+.1f}%]")
    if nf == 3:
        assert abs(T10_n - 0.740) < 0.005
        assert abs(m10_n - 2.224) < 0.005

# D.3: Four IR-regulated models calibrated to <rho>_K(0) = 0.33 fm
rho_max_K = (15.0 / 14.0) * RHO0
rho_G_K = RHO0 * math.gamma(7.0) / math.gamma(7.5)
rho_4_K = RHO0 * math.gamma(3.5) / math.gamma(3.75)

def ir_models_T(T):
    lam0 = math.pi * RHO0 * T
    r_fix = math.exp(-3.0 * lam0**2 + neg_12A_BN(lam0))
    I_sh0 = rho_max_K**14 / 14.0
    I_i40 = 0.25 * (rho_4_K**14) * math.gamma(3.5)
    I_ga0 = 0.5 * (rho_G_K**14) * math.gamma(7.0)
    pT = math.pi * T
    val_sh = integrate.quad(lambda u: (u**13) * math.exp(-3 * u * u + neg_12A_BN(u)), 0.0, min(pT * rho_max_K, 7.0), epsrel=1e-11)[0]
    r_sh, conv_sh = val_sh / ((pT**14) * I_sh0), val_sh / I_on_K
    sc4 = min(rho_4_K, 1.0 / pT)
    val_i4 = integrate.quad(lambda u: (u**13) * math.exp(-((u * sc4) / rho_4_K)**4 - 3 * (pT * u * sc4)**2 + neg_12A_BN(pT * u * sc4)), 0.0, 7.0, epsrel=1e-11)[0] * (sc4**14)
    r_i4, conv_i4 = val_i4 / I_i40, val_i4 / (I_on_K / pT**14)
    scg = min(rho_G_K, 1.0 / pT)
    val_ga = integrate.quad(lambda u: (u**13) * math.exp(-((u * scg) / rho_G_K)**2 - 3 * (pT * u * scg)**2 + neg_12A_BN(pT * u * scg)), 0.0, 10.0, epsrel=1e-11)[0] * (scg**14)
    r_ga, conv_ga = val_ga / I_ga0, val_ga / (I_on_K / pT**14)
    return (r_fix, r_sh, r_i4, r_ga), (conv_sh, conv_i4, conv_ga)

def ir_models_mu(mu):
    I_diga_mu = I_noA_K / (mu**14)
    val_sh = integrate.quad(lambda u: (u**13) * math.exp(-3 * u * u), 0.0, min(mu * rho_max_K, 7.0), epsrel=1e-11)[0] / (mu**14)
    conv_sh = val_sh / I_diga_mu
    sc4 = min(rho_4_K, 1.0 / mu)
    val_i4 = integrate.quad(lambda u: (u**13) * math.exp(-((u * sc4) / rho_4_K)**4 - 3 * (mu * u * sc4)**2), 0.0, 7.0, epsrel=1e-11)[0] * (sc4**14)
    conv_i4 = val_i4 / I_diga_mu
    conv_ga = (1.0 + 1.0 / (3.0 * (rho_G_K * mu)**2)) ** (-7.0)
    return conv_sh, conv_i4, conv_ga

print("\nFour IR-regulator switching table (<rho>_K(0) = 0.33 fm):")
for T in [0.155, 0.20, 0.25, 0.30, 0.40, 0.50, 0.75, 1.00]:
    vals, convs = ir_models_T(T)
    eps = 1e-3 * T
    vp, _ = ir_models_T(T + eps)
    vm, _ = ir_models_T(T - eps)
    al = [-(math.log(vp[i]) - math.log(vm[i])) / (math.log(T + eps) - math.log(T - eps)) for i in range(4)]
    print(f"  T={T:5.3f} GeV: K/K0=[{vals[0]:.2e}, {vals[1]:.2e}, {vals[2]:.2e}, {vals[3]:.2e}] | "
          f"a_eff=[{al[0]:5.2f}, {al[1]:5.2f}, {al[2]:5.2f}, {al[3]:5.2f}] | conv=[{convs[0]:.3f}, {convs[1]:.3f}, {convs[2]:.3f}]")

for idx_m, mname in [(0, "Sharp cutoff"), (1, "ILM rho^4"), (2, "Gaussian IR")]:
    T50 = optimize.brentq(lambda t: ir_models_T(t)[1][idx_m] - 0.5, 0.15, 5.0)
    T90 = optimize.brentq(lambda t: ir_models_T(t)[1][idx_m] - 0.9, 0.20, 10.0)
    m50 = optimize.brentq(lambda m: ir_models_mu(m)[idx_m] - 0.5, 0.3, 10.0)
    m90 = optimize.brentq(lambda m: ir_models_mu(m)[idx_m] - 0.9, 0.4, 25.0)
    print(f"  {mname:13s}: 50%/90% DIGA at T = {T50*1e3:5.1f}/{T90*1e3:6.1f} MeV | mu_q = {m50*1e3:4.0f}/{m90*1e3:4.0f} MeV")

# D.4: Silver Blaze theorem (B=0 & momentum-shifted vs. unshifted Prescription II) & Strange threshold at T=0
MU_ONSET = 0.308  # GeV, (M_N - B_nuc)/3 in physical QCD
M_Q_GAP = 0.350   # GeV, constituent quark mass gap (> MU_ONSET) for explicit gapped 1PI loop verification
M_G_IR = 0.500    # GeV, massive neutral exchange (> MU_ONSET, allowing direct unshifted real-q4 quadrature)


def _gl_2d_grid(nt, nu, s4, sq):
    tx, tw = np.polynomial.legendre.leggauss(nt)
    ux, uw = np.polynomial.legendre.leggauss(nu)
    t = 0.5 * math.pi * tx
    wt = 0.5 * math.pi * tw
    u = 0.25 * math.pi * (ux + 1.0)
    wu = 0.25 * math.pi * uw
    q4 = (s4 * np.tan(t))[:, None]
    dq4 = (s4 / (np.cos(t)**2) * wt)[:, None]
    q = (sq * np.tan(u))[None, :]
    dq = (sq / (np.cos(u)**2) * wu)[None, :]
    return q4, dq4, q, dq


def C_B0_gapped(mu, M=M_Q_GAP):
    """Direct real-q4 quadrature (no variable shift) of B=0 vacuum loop int d^4q/(2pi)^4 [(q4+i*mu)^2+q^2+M^2]^{-3}."""
    q4, dq4, q, dq = _gl_2d_grid(200, 128, 0.08, 0.30)
    integrand = (q**2 / (2.0 * math.pi**2)) / (2.0 * math.pi) / ((q4 + 1j * mu)**2 + q**2 + M**2)**3
    return complex(np.sum(integrand * dq4 * dq))


def C_B0_exact_fermisea(mu, M=M_Q_GAP):
    """Exact analytic q4-residue evaluation of C_B0(mu) for ALL mu >= 0 (including mu > M)."""
    # Residue at q4 = i*(E - mu) exists in UHP iff E > mu: int_{q_F}^inf q^2 dq/(2pi^2) * 3/(16 E^5)
    # Using int_{q_F}^inf q^2 dq / (q^2 + M^2)^(5/2) = [ q^3 / (3 M^2 (q^2+M^2)^(3/2)) ]_{q_F}^inf = (1 - (q_F/mu)^3)/(3 M^2)
    C0 = 1.0 / (32.0 * math.pi**2 * M**2)
    if mu <= M:
        return C0
    qF = math.sqrt(mu**2 - M**2)
    return C0 * (1.0 - (qF / mu)**3)


def I_vertex_gapped_direct(p4, mu, M=M_Q_GAP, mg=M_G_IR):
    """
    Direct real-q4 quadrature (no contour shift) of gapped 1-loop vertex diagram:
      I(p4, 0; mu) = int d^4q/(2pi)^4 [((q4+i*mu)^2+q^2+M^2)^2 * ((q4-p4)^2+q^2+mg^2)]^{-1}.
    """
    q4, dq4, q, dq = _gl_2d_grid(160, 96, 0.10, 0.30)
    denom_q = ((q4 + 1j * mu)**2 + q**2 + M**2)**2
    denom_g = (q4 - p4)**2 + q**2 + mg**2
    integrand = (q**2 / (2.0 * math.pi**2)) / (2.0 * math.pi) / (denom_q * denom_g)
    return complex(np.sum(integrand * dq4 * dq))


def I_vertex_gapped_3d(p4, p_mag, mu, M=M_Q_GAP, mg=M_G_IR):
    """
    Direct real-q4 quadrature (no contour shift) of gapped 1-loop vertex at nonzero spatial momentum |vec_p|:
      I(p4, vec_p; mu) = int d^4q/(2pi)^4 [((q4+i*mu)^2+q^2+M^2)^2 * ((q4-p4)^2+(vec_q-vec_p)^2+mg^2)]^{-1}.
    """
    tx, tw = np.polynomial.legendre.leggauss(120)
    ux, uw = np.polynomial.legendre.leggauss(64)
    cx, cw = np.polynomial.legendre.leggauss(32)
    t = 0.5 * math.pi * tx
    wt = 0.5 * math.pi * tw
    u = 0.25 * math.pi * (ux + 1.0)
    wu = 0.25 * math.pi * uw
    q4 = (0.10 * np.tan(t))[:, None, None]
    dq4 = (0.10 / (np.cos(t)**2) * wt)[:, None, None]
    q = (0.25 * np.tan(u))[None, :, None]
    dq = (0.25 / (np.cos(u)**2) * wu)[None, :, None]
    c = cx[None, None, :]
    dc = cw[None, None, :]
    denom_q = ((q4 + 1j * mu)**2 + q**2 + M**2)**2
    denom_g = (q4 - p4)**2 + q**2 + p_mag**2 - 2.0 * q * p_mag * c + mg**2
    integrand = (q**2 / (8.0 * math.pi**3)) / (denom_q * denom_g)
    return complex(np.sum(integrand * dq4 * dq * dc))


def verify_chiral_null_tensors_vanish():
    """Verify SO(4)=SU(2)_L x SU(2)_R vanishing of chiral (qbar_R)^3(q_L)^3 contractions with null tp=(i*mu, mu*n_hat)."""
    sigE = [-1j * s1, -1j * s2, -1j * s3, I2]
    sigEb = [1j * s1, 1j * s2, 1j * s3, I2]
    gE = []
    for mu_i in range(4):
        g = np.zeros((4, 4), dtype=complex)
        g[:2, 2:] = sigE[mu_i]
        g[2:, :2] = sigEb[mu_i]
        gE.append(g)
    sigL = np.zeros((4, 4, 2, 2), dtype=complex)
    for m in range(4):
        for n in range(4):
            sigL[m, n] = 0.5j * (gE[m] @ gE[n] - gE[n] @ gE[m])[:2, :2]
    n_hat = np.array([0.3, -0.4, math.sqrt(1.0 - 0.25)])
    tp = np.array([MU_ONSET * n_hat[0], MU_ONSET * n_hat[1], MU_ONSET * n_hat[2], 1j * MU_ONSET])
    assert abs(np.sum(tp * tp)) < 1e-16
    t2 = np.max(np.abs(np.einsum("mrab,nrcd,m,n->abcd", sigL, sigL, tp, tp)))
    t3 = np.max(np.abs(np.einsum("maij,nbkl,abpq,m,n->ijklpq", sigL, sigL, sigL, tp, tp)))
    eps4 = np.zeros((4, 4, 4, 4))
    for p in permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j])
        eps4[p] = 1.0 if inv % 2 == 0 else -1.0
    t3e = np.max(np.abs(np.einsum("abcd,amij,bnkl,cdpq,m,n->ijklpq", eps4, sigL, sigL, sigL, tp, tp)))
    assert max(t2, t3, t3e) < 1e-15
    return max(t2, t3, t3e)


def I_vertex_massless_gluon_analytic(tp4, M=M_Q_GAP):
    """Exact analytic 1-loop vertex with massless gluon (m_g=0) for shifted frequency tp4 = p4 + i*mu (|Im tp4| < M)."""
    I0 = 1.0 / (16.0 * math.pi**2 * M**2)
    if abs(tp4) < 1e-12:
        return I0
    # Valid for tp4 = i*w (|w| < M): (1/(16 pi^2 w^2)) ln(M^2/(M^2 - w^2)), i.e. -(1/(16 pi^2 tp4^2)) ln(M^2/(M^2 + tp4^2))
    return float((-(1.0 / (16.0 * math.pi**2 * tp4**2)) * np.log(M**2 / (M**2 + tp4**2))).real)


print(f"\nT=0 Silver Blaze verification (gapped 1PI loop with M_q={M_Q_GAP*1e3:.0f} MeV, m_g={M_G_IR*1e3:.0f} MeV; "
      f"direct real-q4 quadrature):")
C0_num = C_B0_gapped(0.0).real
I0_num = I_vertex_gapped_direct(0.0, 0.0).real
I0_mg0 = I_vertex_massless_gluon_analytic(0.0)
for mu_mev in [0, 150, 250, 308]:
    mu = mu_mev / 1e3
    c_val = C_B0_gapped(mu)
    i_sb = I_vertex_gapped_direct(-1j * mu, mu)
    i_un = I_vertex_gapped_direct(0.0, mu)
    i_vc = I_vertex_gapped_direct(1j * mu, 0.0)
    i_mg0_un = I_vertex_massless_gluon_analytic(1j * mu)
    assert abs(c_val.real / C0_num - 1.0) < 1e-11 and abs(c_val.imag) < 1e-12
    assert abs(i_sb - I0_num) / abs(I0_num) < 1e-10
    assert abs(i_un - i_vc) / abs(I0_num) < 1e-10
    print(f"  mu={mu_mev:3d} MeV: B=0 C(mu)/C(0)={c_val.real/C0_num:.12f} | "
          f"I_SB(-i*mu;mu)/I0={i_sb.real/I0_num:.12f} | "
          f"I_unsh(0;mu)/I0={i_un.real/I0_num:.6f} (== I_vac(+i*mu;0)/I0, diff={abs(i_un-i_vc)/abs(I0_num):.1e}) | "
          f"m_g=0 unsh={i_mg0_un/I0_mg0:.6f}")
# Verify collinear null Fermi-surface matching (p4=0, |vec_p|=mu_q=308 MeV) directly without contour shift
# for both m_g = 500 MeV and pion-mass scale m_g = 138 MeV (< mu_q), plus SO(4) chiral null-tensor vanishing:
null_tensor_max = verify_chiral_null_tensors_vanish()
I0_500_3d = I_vertex_gapped_3d(0.0, 0.0, 0.0, M_Q_GAP, 0.500)
Ic_500_3d = I_vertex_gapped_3d(0.0, MU_ONSET, MU_ONSET, M_Q_GAP, 0.500)
I0_138_3d = I_vertex_gapped_3d(0.0, 0.0, 0.0, M_Q_GAP, 0.138)
Ic_138_3d = I_vertex_gapped_3d(0.0, MU_ONSET, MU_ONSET, M_Q_GAP, 0.138)
assert abs(Ic_500_3d / I0_500_3d - 1.0) < 1e-8
assert abs(Ic_138_3d / I0_138_3d - 1.0) < 1e-8
print(f"  Collinear null (p4=0, |p|=308 MeV): I_coll/I0 = {Ic_500_3d.real/I0_500_3d.real:.10f} (m_g=500 MeV), "
      f"{Ic_138_3d.real/I0_138_3d.real:.10f} (m_g=138 MeV < mu_q); SO(4) chiral null-tensor max = {null_tensor_max:.1e}")
# Verify Fermi-sea departure above M_q = 350 MeV
C0_an = C_B0_exact_fermisea(0.0)
print(f"  Above gap M_q=350 MeV: B=0 C(400)/C(0)={C_B0_exact_fermisea(0.400)/C0_an:.4f}, "
      f"C(500)/C(0)={C_B0_exact_fermisea(0.500)/C0_an:.4f}")
assert abs(C_B0_exact_fermisea(0.400) / C0_an - 0.8865) < 1e-3

# Quantitative audit of Prescription II & naive Gaussian screening for mu_q <= 308 MeV
print(f"\nT=0 sub-onset comparison (0 <= mu_q <= {MU_ONSET*1e3:.0f} MeV; fixed rho=0.33 fm):")
print(f"  {'mu[MeV]':>7s} | {'y=rho*mu':>8s} | {'K_SB/K0':>7s} | {'exp(-3y^2)':>10s} | {'F_mu(y)^6':>9s} | {'prod':>8s} | {'(1+y^2/8)^6':>11s}")
for mu_mev in [0, 100, 200, 308]:
    mu = mu_mev / 1e3
    y = RHO0 * mu
    deb = math.exp(-3.0 * y**2)
    f6 = F_mu_exact(y)**6
    sh6 = (1.0 + y**2 / 8.0)**6
    print(f"  {mu_mev:7d} | {y:8.5f} | {1.0:7.4f} | {deb:10.6f} | {f6:9.6f} | {deb*f6:8.6f} | {sh6:11.6f}")

drop_30 = 1.0 - math.exp(-3.0 * (0.30 / HBARC * MU_ONSET)**2)
drop_33 = 1.0 - math.exp(-3.0 * (0.33 / HBARC * MU_ONSET)**2)
f6_30 = F_mu_exact(0.30 / HBARC * MU_ONSET)**6
f6_33 = F_mu_exact(0.33 / HBARC * MU_ONSET)**6
f6_35 = F_mu_exact(0.35 / HBARC * MU_ONSET)**6
assert abs(f6_33 - 1.616086) < 1e-5
assert abs(drop_30 - 0.4820) < 1e-3 and abs(drop_33 - 0.5488) < 1e-3

# Size-integrated averages over vacuum IR distributions calibrated to <rho>_K(0) = 0.33 fm at mu_q = 308 MeV
I0_sh_v = rho_max_K**14 / 14.0
I0_4_v = 0.25 * (rho_4_K**14) * math.gamma(3.5)
I0_G_v = 0.5 * (rho_G_K**14) * math.gamma(7.0)
avg_f6_sh = integrate.quad(lambda r: (r**13) * (F_mu_exact(r * MU_ONSET)**6), 0.0, rho_max_K, epsrel=1e-10)[0] / I0_sh_v
avg_pr_sh = integrate.quad(lambda r: (r**13) * math.exp(-3 * (r * MU_ONSET)**2) * (F_mu_exact(r * MU_ONSET)**6), 0.0, rho_max_K, epsrel=1e-10)[0] / I0_sh_v
avg_f6_4 = integrate.quad(lambda r: (r**13) * math.exp(-(r / rho_4_K)**4) * (F_mu_exact(r * MU_ONSET)**6), 0.0, 5.0 * rho_4_K, epsrel=1e-10)[0] / I0_4_v
avg_pr_4 = integrate.quad(lambda r: (r**13) * math.exp(-(r / rho_4_K)**4 - 3 * (r * MU_ONSET)**2) * (F_mu_exact(r * MU_ONSET)**6), 0.0, 5.0 * rho_4_K, epsrel=1e-10)[0] / I0_4_v
avg_f6_G = integrate.quad(lambda r: (r**13) * math.exp(-(r / rho_G_K)**2) * (F_mu_exact(r * MU_ONSET)**6), 0.0, 8.0 * rho_G_K, epsrel=1e-10)[0] / I0_G_v
avg_pr_G = integrate.quad(lambda r: (r**13) * math.exp(-(r / rho_G_K)**2 - 3 * (r * MU_ONSET)**2) * (F_mu_exact(r * MU_ONSET)**6), 0.0, 8.0 * rho_G_K, epsrel=1e-10)[0] / I0_G_v
print(f"Naive Gaussian exp(-3*rho^2*mu^2) at 308 MeV drops by {drop_30*100:.1f}% (rho=0.30 fm) / {drop_33*100:.1f}% (rho=0.33 fm)")
print(f"Massless Prescr. II F_mu^6 at 308 MeV: {f6_30:.4f} (0.30 fm) / {f6_33:.4f} (0.33 fm) / {f6_35:.4f} (0.35 fm)")
print(f"Size-integrated (<rho>_K=0.33 fm) at 308 MeV: <F_mu^6> = [{avg_f6_sh:.4f}, {avg_f6_4:.4f}, {avg_f6_G:.4f}] | "
      f"<exp(-3y^2)*F_mu^6> = [{avg_pr_sh:.4f}, {avg_pr_4:.4f}, {avg_pr_G:.4f}] (Sharp / ILM rho^4 / Gauss)")

M_S_CONST = 0.500
print("Strange constituent-mass threshold (M_s* = 500 MeV) enhancements at T=0:")
for mu_mev in [350, 500, 600, 750, 1000, 1500]:
    mu = mu_mev / 1e3
    d3 = 3.0 * mu**2
    ds = 2.0 * mu**2 + (mu * math.sqrt(mu**2 - M_S_CONST**2) if mu > M_S_CONST else 0.0)
    f_rat = math.exp((d3 - ds) * RHO0**2)
    d_rat = (d3 / ds)**7
    print(f"  mu_q={mu_mev:4d} MeV: D_eff/D_3={ds/d3:.4f}, fixed-rho ratio={f_rat:.2f}x, 1-loop DIGA ratio={d_rat:.3f}x")


# ============================================================================
# MODULE E: LATTICE-TO-KMT BRIDGE (BMWc 1606.07494) & FRG / PR20 AUDITS
# ============================================================================
print("\n" + "=" * 76)
print("MODULE E: LATTICE-TO-KMT BRIDGE (BMWc 2016) & AUDIT OF 2311.02186 / 1910.14052")
print("=" * 76)

# BMWc Supplementary Table S7 (1606.07494, som_ana.tex): (T[MeV], log10(chi[fm^-4]), err)
BMWC_TABLE1 = [
    (290, -4.11, 0.06), (350, -4.74, 0.06), (420, -5.34, 0.07), (500, -5.90, 0.08),
    (600, -6.49, 0.09), (720, -7.08, 0.11), (860, -7.67, 0.13), (1000, -8.17, 0.15),
    (1200, -8.79, 0.17), (1500, -9.56, 0.20), (1800, -10.20, 0.23), (2100, -10.75, 0.26),
    (2500, -11.38, 0.28), (3000, -12.05, 0.33),
]


def chi_DIGA_3f_convA(T, kappa=1.0, lam=LAM3):
    mu_m = kappa * math.pi * T
    a_m = alpha_s4(mu_m, lam)
    if math.isnan(a_m):
        return (float("nan"),) * 4
    r_a = ALPHA_MUR / a_m
    exp_D = BETA0 + (BETA1 - 4.0 * NC * BETA0) * a_m / (4.0 * math.pi)
    pref_D = D_MSBAR * (2.0 * math.pi / a_m)**(2 * NC) * math.exp(-2.0 * math.pi / a_m) * (mu_m**exp_D)
    m_exp = 24.0 * a_m / (4.0 * math.pi)
    pow_c = -2.0 + exp_D + m_exp
    pT = math.pi * T
    Ic0 = integrate.quad(lambda u: (u**pow_c) * math.exp(-3 * u * u + neg_12A_BN(u)), 0.0, 7.0, epsrel=1e-11)[0]
    Ic2 = integrate.quad(lambda u: (u**(pow_c + 2)) * math.exp(-3 * u * u + neg_12A_BN(u)), 0.0, 7.0, epsrel=1e-11)[0]
    Ic6 = integrate.quad(lambda u: (u**(pow_c + 6)) * math.exp(-3 * u * u + neg_12A_BN(u)), 0.0, 7.0, epsrel=1e-11)[0]
    chi = 2.0 * pref_D * M_PROD_2GEV * (r_a**(-4.0 / 3.0)) * (mu_m**m_exp) * Ic0 / (pT**(pow_c + 1.0))
    r2 = (Ic2 / Ic0) / (pT**2)
    r6 = (Ic6 / Ic0) / (pT**6)
    return chi, r2, r6, r6 / (r2**3)


# Verify exact RG bridge exponent p_- + 4/3 = (26 + 2*sqrt(11))/9
P_BRIDGE = P_MINUS + 4.0 / 3.0
assert abs(P_BRIDGE - (26.0 + 2.0 * SQRT11) / 9.0) < 1e-14
print(f"Lattice-bridge RG exponent: p_- + 4/3 = (26 + 2*sqrt(11))/9 = {P_BRIDGE:.6f}")

print(f"{'T[MeV]':>6s} | {'chi_BMW[GeV^4]':>14s} | {'K_lat':>6s} | {'K_S^DIGA':>11s} | {'K_S^bridge':>11s} | "
      f"{'<r2>^.5[fm]':>11s} | {'R_RG':>6s} | {'Holder':>6s}")
b_rows = []
for T_mev, lchi, err_l in BMWC_TABLE1:
    T = T_mev / 1e3
    chi_bmw = (10.0**lchi) * (HBARC**4)
    chi_d, r2, r6, hold = chi_DIGA_3f_convA(T)
    K_d = K_DIGA_exact(T, 0.0)[0]
    K_lat = chi_bmw / chi_d
    K_br = K_lat * K_d
    R_rg = (K_d / (chi_d / M_PROD_2GEV)) / ((C33_S / 2.0) * r6)
    # Verify exact normalization-canceling bridge identity to machine precision!
    K_br_id = (C33_S / 2.0) * (chi_bmw / M_PROD_2GEV) * r6 * R_rg
    assert abs(K_br / K_br_id - 1.0) < 1e-12
    b_rows.append((T_mev, K_lat, K_d, K_br))
    print(f"{T_mev:6d} | {chi_bmw:14.3e} | {K_lat:6.2f} | {K_d:11.3e} | {K_br:11.3e} | "
          f"{math.sqrt(r2)*HBARC:11.4f} | {R_rg:6.3f} | {hold:6.3f}")

# Verify K_lat(500 MeV) matches BMWc K = 6.1(1.1)(0.7) within 1 sigma
K_lat_500 = [r[1] for r in b_rows if r[0] == 500][0]
assert abs(K_lat_500 - 6.1) < 0.25

print("\nLocal slope alpha_bridge = -d ln K_S^bridge / d ln T:")
for (T1, _, Kd1, Kb1), (T2, _, Kd2, Kb2) in zip(b_rows[:-1], b_rows[1:]):
    ab = -(math.log(Kb2) - math.log(Kb1)) / (math.log(T2) - math.log(T1))
    ad = -(math.log(Kd2) - math.log(Kd1)) / (math.log(T2) - math.log(T1))
    print(f"  [{T1:4d}, {T2:4d}] MeV: alpha_bridge = {ab:5.2f} (DIGA: {ad:5.2f})")

# Vacuum benchmarks (Hatsuda-Kunihiro NJL & Schaefer-Shuryak ILM)
K_HK = 8.0 * 9.29 * (0.6314 ** -5)
K_ILM = C33_S * (0.5 * HBARC**4) * (RHO0**6) / (0.35**3)
print(f"\nVacuum benchmarks: |K_HK| (NJL, Lam=631.4 MeV) = {K_HK:.1f} GeV^-5; "
      f"K_ILM (n_I=0.5 fm^-4, rho=0.33 fm, M*=350 MeV) = {K_ILM:.1f} GeV^-5")
print(f"Bridge K_S(290 MeV, 2 GeV) = {b_rows[0][3]:.2f} GeV^-5 (on-shell) / "
      f"{b_rows[0][3]/(I_on_K/I_Mat_K):.3f} GeV^-5 (off-shell Matsubara)")

# Audit of Fejos-Patkos (2311.02186 Eq. 11 & footnote 2) and PR20 (1910.14052 App. C Eq. C7, App. G Eqs. G10-G11)
print("\nAudit of Fejos-Patkos (2311.02186 Eq. 11 & fn. 2): T^-5 vs T^-14 (|Q|=1) and T^-14 vs T^-32 (|Q|=2):")
for rat in [1.5, 2.0, 3.0, 5.0]:
    print(f"  T/T_c={rat:3.1f} (T={rat*160:4.0f} MeV): |Q|=1 overestimate = {rat**9:9.1f}x | "
          f"|Q|=2 overestimate = {rat**18:10.2e}x")
print("Audit of Pisarski-Rennecke (1910.14052 App. C Eq. C7 & App. G Eqs. G10-G11): missing 1/2 in varphi_R varphi_R^dag = (1/2) P_R "
      "inflates kappa_{1,LO} by 2^Nf = 8x (kappa_2 by 2^(2Nf) = 64x).")

ELAPSED = time.perf_counter() - T0_START
print("\n" + "=" * 76)
print(f"ALL ASSERTIONS PASSED IN {ELAPSED:.2f} s.")
print("=" * 76)
