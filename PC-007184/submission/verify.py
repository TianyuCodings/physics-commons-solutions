#!/usr/bin/env python3
"""
Self-contained verification script for PC-007184 (PC-7184, Revision 1):
"Survival and phase of spin-triplet neutron pairing in neutron-star cores"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access, no external files.
Runtime target: < 60 seconds. Exits 0 if and only if all assertions pass.

Suites:
  1. Exact chiral N^2LO 3-neutron force (arXiv:0911.0483):
     - Table I benchmark (explicitly demonstrating L=1 spin-orbit cancellation in (2J+1) sum)
     - Independent J-resolved partial-wave benchmark vs HS10 Fig. 3 (3P0, 3P1, 3P2; C, C+T, SO)
     - Independent analytical cross-check vs Holt-Kaiser-Weise (2010) [arXiv:0910.1249] PNM SO
     - Exact L.S / S_12 ratios and Spin-Flip Theorem threshold alpha_SO^(0)(kF)
  2. Part A — Sourced inputs, benchmarks, per-potential/per-screening model estimates & integral check:
     - Ding+16 Table II central LRC benchmark & Fig. 13(b) N3LO+3N+SRC benchmark
     - SF04 Figs. 2-3 benchmark & direct derivation of f_SO = 1.215
     - Per-potential / per-screening / per-c3 survival table (with explicit Tc(1.04 n0), Tc(1.23 n0),
       eta_F range, and B=0 low-T vs near-Tc ground-state phases)
     - Critical screening boundary alpha_SO^crit and 96-pt 2-channel integral BCS cross-check
  3. Part A — Comprehensive parameter sensitivity matrix (m*, V13, V33, alpha_T, f_SO, Z_eff 3N drop)
  4. Part B — Exact coupled 3P2-3F2 invariant theory, 6th-order root, I_12 D2-BN window, S_z=0 weights
  5. Part B — Exact MYN20 (arXiv:1908.07944) CEP benchmark & realistic G_0 = +0.84 2nd-order transition
  6. Part B — Non-perturbative Matsubara BdG-FL (n_b, T, B) phase map & per-potential core evaluation
  7. Part B — Sauls-Serene strong-coupling cyclic exclusion & magnetar PH-asymmetry FM sliver
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from fractions import Fraction
import numpy as np
from scipy.optimize import minimize_scalar, brentq

T_START = time.perf_counter()

# ==============================================================================
# PHYSICAL CONSTANTS (arXiv:0911.0483, arXiv:1908.07944, CODATA)
# ==============================================================================
HBARC = 197.3269804                  # MeV fm
M_N = 939.56542                      # neutron mass [MeV]
G_A = 1.29                           # axial coupling (Hebeler & Schwenk 2010, arXiv:0911.0483)
F_PI = 92.4 / HBARC                  # pion decay constant [fm^-1]
M_PI = 138.04 / HBARC                # average pion mass [fm^-1]
LAM_EM500 = 500.0 / HBARC            # 2.53386... fm^-1 (Entem & Machleidt 2003, nucl-th/0304018)
KB_MEV_PER_K = 8.617333262e-11       # Boltzmann constant [MeV/K]
TC_TARGET_MEV = 1.0e8 * KB_MEV_PER_K # 10^8 K = 8.617333e-3 MeV
ABS_MU_N_MEV_PER_G = 6.030774e-18    # |mu_n| = (1/2)|gamma_n| [MeV/G]
EULER_GAMMA = 0.5772156649015329
DELTA_OVER_TC_ISO = np.pi * np.exp(-EULER_GAMMA)  # 1.7638772...

def n_over_n0(kF):
    return (kF**3 / (3.0 * np.pi**2)) / 0.16

def lindhard_U(x):
    """Static Lindhard function U(q/kF) with U(0)=1, U(2)=1/2."""
    y = 0.5 * np.asarray(x, dtype=float)
    res = np.empty_like(y)
    m0 = y < 1e-8
    m1 = np.abs(y - 1.0) < 1e-8
    mg = (~m0) & (~m1)
    res[m0] = 1.0
    res[m1] = 0.5
    yg = y[mg]
    res[mg] = 0.5 + ((1.0 - yg**2) / (4.0 * yg)) * np.log(np.abs((1.0 + yg) / (1.0 - yg)))
    return res

# ==============================================================================
# SUITE 1: EXACT ANALYTICAL CHIRAL N^2LO 3-NEUTRON FORCE (0911.0483 & 0910.1249)
# ==============================================================================
_sx = np.array([[0, 1], [1, 0]], dtype=complex)
_sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
_sz = np.array([[1, 0], [0, -1]], dtype=complex)
_sigs = [_sx, _sy, _sz]
_Bm = [1j * s @ _sy / np.sqrt(2.0) for s in _sigs]
IS_OP = np.zeros((3, 3, 3), dtype=float)
for _a in range(3):
    for _mu in range(3):
        for _nu in range(3):
            IS_OP[_a, _mu, _nu] = (1j * np.trace(_Bm[_mu].conj().T @ (_sigs[_a] @ _Bm[_nu] + _Bm[_nu] @ _sigs[_a].T))).real

# Orthonormal 5-component real symmetric traceless basis for ^3P_2 and ^3F_2 (<|A n|^2>_{S^2} = 1):
AS_BASIS = np.sqrt(3.0) * np.array([
    np.diag([-0.5, -0.5, 1.0]) / np.sqrt(1.5),
    np.diag([1.0, -1.0, 0.0]) / np.sqrt(2.0),
    np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]]) / np.sqrt(2.0),
    np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]]) / np.sqrt(2.0),
    np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]]) / np.sqrt(2.0),
])

def compute_vbar_3N_pw(k, kp, kF, c1_GeV=-0.81, c3_GeV=-3.2, lam3N=2.533,
                       n_x=12, n_r=10, n_th=10, n_ph=8, so_sign=+1.0):
    """
    Exact partial-wave matrix elements of the chiral N^2LO 3-neutron force Vbar_3N(k, k'; kF)
    from Hebeler & Schwenk (2010) [arXiv:0911.0483, Eqs. (11)-(18)], normalized to the direct
    two-body BCS pairing addition Delta V_3N^{BCS} = Vbar_{3N, Sll'J}/2 in [fm] (hbar^2/m = 1).
    Note: Hebeler & Schwenk Fig. 3 plots Vbar_{3N, Sll'J} = 2 * Delta V_3N^{BCS}.
    The optional parameter so_sign (+1 or -1) allows explicitly testing sign-reversal invariance
    of Table I vs. sensitivity of J-resolved Fig. 3 partial waves.
    """
    xs, wxs = np.polynomial.legendre.leggauss(n_x)
    sxs = np.sqrt(1.0 - xs**2)

    ur, wr = np.polynomial.legendre.leggauss(n_r)
    k3_r = 0.5 * kF * (ur + 1.0)
    w_r = 0.5 * kF * wr * (k3_r**2)
    fR_r = np.exp(-((k**2 + k3_r**2/3.0)**2 + (kp**2 + k3_r**2/3.0)**2) / (lam3N**4))
    w_r_reg = w_r * fR_r / ((2.0 * np.pi)**3)

    mu3, w_mu3 = np.polynomial.legendre.leggauss(n_th)
    phi3 = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    w_ph = 2.0 * np.pi / n_ph

    KR, MU3, PH3 = np.meshgrid(k3_r, mu3, phi3, indexing='ij')
    WR, WMU3, _ = np.meshgrid(w_r_reg, w_mu3, np.ones(n_ph), indexing='ij')
    W3 = (WR * WMU3 * w_ph).ravel()
    SMU3 = np.sqrt(1.0 - MU3**2)
    K3 = np.stack([KR*SMU3*np.cos(PH3), KR*SMU3*np.sin(PH3), KR*MU3], axis=-1).reshape(-1, 3)

    I_reg = float(np.sum(W3))
    k_vec = np.array([0.0, 0.0, k])
    kp_vecs = np.stack([kp*sxs, np.zeros_like(xs), kp*xs], axis=-1)

    p = K3 + k_vec[None, :]
    Dp = np.sum(p**2, axis=-1) + M_PI**2
    eye3 = np.eye(3)[None, :, :]

    def calc_block(q2_vecs):
        pp = q2_vecs[:, None, :] + K3[None, :, :]
        Dpp = np.sum(pp**2, axis=-1) + M_PI**2
        dot_p_pp = np.einsum('nj,xnj->xn', p, pp)
        inv_Dp_Dpp = 1.0 / (Dp[None, :] * Dpp)
        a1 = np.einsum('n,xn->x', W3, dot_p_pp * inv_Dp_Dpp)
        a2 = np.einsum('n,xn->x', W3, (dot_p_pp**2) * inv_Dp_Dpp)
        cross_p_pp = np.cross(p[None, :, :], pp)
        c0 = np.einsum('n,xna->xa', W3, cross_p_pp * inv_Dp_Dpp[:, :, None])
        c1 = np.einsum('n,xna->xa', W3, (dot_p_pp * inv_Dp_Dpp)[:, :, None] * cross_p_pp)

        S = k_vec[None, :] + q2_vecs
        S2 = np.sum(S**2, axis=-1)
        DS = S2 + M_PI**2
        S_dot_p = np.einsum('xi,ni->xn', S, p)
        S_dot_pp = np.einsum('xi,xni->xn', S, pp)
        inv_DS_Dp = 1.0 / (DS[:, None] * Dp[None, :])
        inv_DS_Dpp = 1.0 / (DS[:, None] * Dpp)

        b1_bar = np.einsum('n,xn->x', W3, S_dot_p * inv_DS_Dp + S_dot_pp * inv_DS_Dpp)
        b2_bar = np.einsum('n,xn->x', W3, (S_dot_p**2) * inv_DS_Dp + (S_dot_pp**2) * inv_DS_Dpp)

        V0_tot = np.einsum('n,xn,nb->xb', W3, inv_DS_Dp, p) + np.einsum('n,xn,xnb->xb', W3, inv_DS_Dpp, pp)
        V1_tot = np.einsum('n,xn,nb->xb', W3, S_dot_p * inv_DS_Dp, p) + np.einsum('n,xn,xnb->xb', W3, S_dot_pp * inv_DS_Dpp, pp)
        d0_bar = 0.5*(S[:,:,None]*V0_tot[:,None,:] + S[:,None,:]*V0_tot[:,:,None]) - (1.0/3.0)*eye3*b1_bar[:,None,None]
        d1_bar = 0.5*(S[:,:,None]*V1_tot[:,None,:] + S[:,None,:]*V1_tot[:,:,None]) - (1.0/3.0)*eye3*b2_bar[:,None,None]

        return dict(S=S, S2=S2, rho0=I_reg/(DS**2), rho2=S2*I_reg/(DS**2), rho4=(S2**2)*I_reg/(DS**2),
                    a1=a1, a2=a2, b1_bar=b1_bar, b2_bar=b2_bar, c0=c0, c1=c1, d0_bar=d0_bar, d1_bar=d1_bar)

    P = calc_block(kp_vecs)
    M = calc_block(-kp_vecs)

    c1 = c1_GeV * (HBARC / 1000.0)
    c3 = c3_GeV * (HBARC / 1000.0)
    pref_all = (G_A**2) / (4.0 * F_PI**4)
    wA = -2.0 * c1 * (M_PI**2)
    wB = c3

    A_s0 = (2.0*(P['rho2'] + 2*P['a1'] - M['a1'] - P['b1_bar'])
            + 2.0*(2*M['rho2'] + P['rho2'] + 3*M['a1'] - P['b1_bar'] - 2*M['b1_bar']))
    B_s0 = (-2.0*(P['rho4'] + 2*P['a2'] - M['a2'] - P['b2_bar'])
            - 2.0*(2*M['rho4'] + P['rho4'] + 3*M['a2'] - P['b2_bar'] - 2*M['b2_bar']))
    V_s0 = pref_all * (wA * A_s0 + wB * B_s0)

    A_cent_s = (2.0*(P['rho2'] + 2*P['a1'] - M['a1'] - P['b1_bar'])
                - (2.0/3.0)*(2*M['rho2'] + P['rho2'] + 3*M['a1'] - P['b1_bar'] - 2*M['b1_bar']))
    B_cent_s = (-2.0*(P['rho4'] + 2*P['a2'] - M['a2'] - P['b2_bar'])
                + (2.0/3.0)*(2*M['rho4'] + P['rho4'] + 3*M['a2'] - P['b2_bar'] - 2*M['b2_bar']))
    M_cent = pref_all * (wA * A_cent_s + wB * B_cent_s)[:, None, None] * eye3

    def S12_mat(v, v2):
        return -2.0 * (v[:, :, None]*v[:, None, :] - (1.0/3.0)*v2[:, None, None]*eye3)

    A_tens = (4.0*(S12_mat(P['S'], P['S2'])*P['rho0'][:,None,None] - S12_mat(M['S'], M['S2'])*M['rho0'][:,None,None])
              + 8.0*(P['d0_bar'] - M['d0_bar']))
    B_tens = (-4.0*(S12_mat(P['S'], P['S2'])*P['rho2'][:,None,None] - S12_mat(M['S'], M['S2'])*M['rho2'][:,None,None])
              - 8.0*(P['d1_bar'] - M['d1_bar']))
    M_tens = pref_all * (wA * A_tens + wB * B_tens)

    # Bra=k', ket=k convention of HS10 (q_i = k'_i - k_i); proj() contracts da_k on left, db_kp on right:
    A_so = so_sign * (+2.0) * np.einsum('xa,amn->xmn', (P['c0'] - M['c0']), IS_OP)
    B_so = so_sign * (-2.0) * np.einsum('xa,amn->xmn', (P['c1'] - M['c1']), IS_OP)
    M_so = pref_all * (wA * A_so + wB * B_so)
    M_tot = M_cent + M_tens + M_so

    kh = np.array([0.0, 0.0, 1.0])
    kph = np.stack([sxs, np.zeros_like(xs), xs], axis=-1)
    dP0_k = kh[None, :]; dP0_kp = kph[:, None, :]
    dP1_k = np.sqrt(1.5) * np.cross(np.eye(3), kh[None, :])
    dP1_kp = np.sqrt(1.5) * np.cross(np.eye(3)[None, :, :], kph[:, None, :])
    dP2_k = np.einsum('aij,j->ai', AS_BASIS, kh)
    dP2_kp = np.einsum('aij,xj->xai', AS_BASIS, kph)
    cF = 5.0 / np.sqrt(6.0)
    dF2_k = cF * (kh[None, :] * np.einsum('i,aij,j->a', kh, AS_BASIS, kh)[:, None] - 0.4 * dP2_k)
    dF2_kp = cF * (kph[:, None, :] * np.einsum('xi,aij,xj->xa', kph, AS_BASIS, kph)[:, :, None] - 0.4 * dP2_kp)

    def proj(M_x, da_k, db_kp):
        return 0.5 * float(np.sum(wxs * np.einsum('ai,xij,xaj->x', da_k, M_x, db_kp) / da_k.shape[0]))

    conv_dir = M_N / (8.0 * np.pi * HBARC)
    res = {'1S0': 0.5 * float(np.sum(wxs * V_s0)) * conv_dir}
    for name, M_mat in [('tot', M_tot), ('cent', M_cent), ('tens', M_tens), ('so', M_so)]:
        res[f'3P0_{name}'] = proj(M_mat, dP0_k, dP0_kp) * conv_dir
        res[f'3P1_{name}'] = proj(M_mat, dP1_k, dP1_kp) * conv_dir
        res[f'3P2_{name}'] = proj(M_mat, dP2_k, dP2_kp) * conv_dir
        res[f'3F2_{name}'] = proj(M_mat, dF2_k, dF2_kp) * conv_dir
        res[f'3PF2_{name}'] = proj(M_mat, dP2_k, dF2_kp) * conv_dir
    return res

def hkw10_pnm_VSO_pw(p, kF, c1_GeV=-0.81, c3_GeV=-3.2):
    """
    Completely independent analytical 1D Fermi-sphere derivation of the unregulated pure-neutron-matter
    chiral N^2LO 3NF spin-orbit partial waves from Holt, Kaiser & Weise (2010) [arXiv:0910.1249,
    Eqs. (20) & (34) (med3 + medi3 in PNM limit, where all c_4 terms cancel identically)],
    projected onto ^3P_0, ^3P_1, ^3P_2 via HKW10 Sec. III.A.
    """
    m = M_PI
    c1 = c1_GeV * (HBARC / 1000.0)
    c3 = c3_GeV * (HBARC / 1000.0)
    G0_p = (kF - m*(np.arctan((kF+p)/m) + np.arctan((kF-p)/m))
            + ((m**2 + kF**2 - p**2)/(4.0*p))*np.log((m**2 + (kF+p)**2)/(m**2 + (kF-p)**2)))
    G1_p = ((kF/(4.0*p**2))*(m**2 + kF**2 + p**2) - G0_p
            - (1.0/(16.0*p**3))*(m**2 + (kF+p)**2)*(m**2 + (kF-p)**2)*np.log((m**2 + (kF+p)**2)/(m**2 + (kF-p)**2)))
    zs, wzs = np.polynomial.legendre.leggauss(28)
    ks, wks = np.polynomial.legendre.leggauss(36)
    ks = 0.5 * kF * (ks + 1.0); wks = 0.5 * kF * wks
    Ap = (m**2 + (ks + p)**2) * (m**2 + (ks - p)**2)
    pref = (G_A**2 * M_N) / (128.0 * np.pi**3 * (F_PI**4) * HBARC)

    U_SO = np.zeros_like(zs)
    for i, z in enumerate(zs):
        q = p * np.sqrt(max(2.0*(1.0 - z), 1e-14))
        sq = np.sqrt(Ap + (q*ks)**2)
        ln_t = np.log((q*ks + sq) / np.sqrt(Ap))
        G0_pq = (2.0/q) * np.sum(wks * (ks / sq) * ln_t)
        Gs_pq = (2.0/q) * np.sum(wks * (ks**3 / sq) * ln_t)
        G1_pq = (G0_p - (m**2 + p**2)*G0_pq - Gs_pq) / (4.0*p**2 - q**2)
        U_SO[i] = pref * (
            -2.0 * c3 * (2.0*G0_p + 2.0*G1_p - (2.0*m**2 + q**2)*(G0_pq + 2.0*G1_pq))
            - 8.0 * c1 * (m**2) * (G0_pq + 2.0*G1_pq)
        )
    I_3P1 = 0.5 * float(np.sum(wzs * (p**2) * (1.0 - zs**2) * U_SO))
    return {'3P0': +2.0*I_3P1, '3P1': +I_3P1, '3P2': -I_3P1}

# Exact vector-digitized curves from Hebeler & Schwenk (2010) arXiv:0911.0483 Fig. 3
# (matrix_elements_panel3.eps, kF=1.6 fm^-1, Lam_3NF=2.0 fm^-1, c1=-0.81, c3=-3.20):
# Format: k -> (V_tot, V_CT, V_C, V_SO) in fm for Vbar_{3N, Sll'J} = 2 * Delta V_3N^{BCS}
HS10_FIG3_DIGITIZED = {
    '3P0': {
        0.75: (+0.02972, -0.05747, +0.08029, +0.08720),
        1.00: (+0.06214, -0.04677, +0.08207, +0.10891),
        1.25: (+0.07397, -0.02506, +0.06230, +0.09903),
        1.50: (+0.05955, -0.00755, +0.03491, +0.06710),
        1.60: (+0.04982, -0.00366, +0.02470, +0.05348),
    },
    '3P1': {
        0.75: (+0.19374, +0.14707, +0.08062, +0.04668),
        1.00: (+0.20152, +0.14674, +0.08207, +0.05478),
        1.25: (+0.15663, +0.10622, +0.06230, +0.05041),
        1.50: (+0.08775, +0.05468, +0.03491, +0.03306),
        1.60: (+0.06473, +0.03994, +0.02470, +0.02480),
    },
    '3P2': {
        0.75: (+0.02259, +0.06684, +0.08029, -0.04425),
        1.00: (+0.01481, +0.06959, +0.08207, -0.05478),
        1.25: (+0.00347, +0.05371, +0.06230, -0.05024),
        1.50: (-0.00399, +0.03021, +0.03426, -0.03420),
        1.60: (-0.00496, +0.02032, +0.02470, -0.02528),
    },
}

def run_suite_1():
    print("=============================================================================")
    print("SUITE 1: Chiral N^2LO 3NF (0911.0483) & Independent Partial-Wave SO Checks")
    print("=============================================================================")
    # 1a. Hebeler & Schwenk (2010) Table I Hartree-Fock benchmark + explicit SO-cancellation proof!
    hs10_targets = [(1.3, 2.0, 0.94), (1.3, 2.5, 1.00), (1.5, 2.0, 2.24),
                    (1.5, 2.5, 2.51), (1.7, 2.0, 4.54), (1.7, 2.5, 5.40)]
    max_rel_err = 0.0
    max_rel_err_flip = 0.0
    max_L1_so_sum = 0.0
    for kF, lam, tgt in hs10_targets:
        n_b = kF**3 / (3.0 * np.pi**2)
        ks, wks = np.polynomial.legendre.leggauss(8)
        ks = 0.5 * kF * (ks + 1.0); wks = 0.5 * kF * wks
        E_sum = 0.0; E_sum_flip = 0.0
        for k, wk in zip(ks, wks):
            r = compute_vbar_3N_pw(k, k, kF, -0.81, -3.2, lam, n_x=10, n_r=8, n_th=8, n_ph=8)
            max_L1_so_sum = max(max_L1_so_sum, abs(r['3P0_so'] + 3.0*r['3P1_so'] + 5.0*r['3P2_so']))
            pw = r['1S0'] + r['3P0_tot'] + 3*r['3P1_tot'] + 5*r['3P2_tot'] + 5*r['3F2_tot']
            # Flipping sign of ALL spin-orbit terms subtracts 2*(L=1 SO sum = 0 + 5*3F2_so):
            pwf = pw - 2.0*(r['3P0_so'] + 3*r['3P1_so'] + 5*r['3P2_so'] + 5*r['3F2_so'])
            fac = wk * (k**2) * (8.0/3.0) * (kF - k)**2 * (2*kF + k) * (8.0 * np.pi * HBARC**2 / M_N)
            E_sum += fac * pw
            E_sum_flip += fac * pwf
        E_per_N = (1.0 / 6.0) * (1.0 / (8.0 * np.pi**4)) * E_sum / n_b
        E_per_N_flip = (1.0 / 6.0) * (1.0 / (8.0 * np.pi**4)) * E_sum_flip / n_b
        rel_err = abs(E_per_N - tgt) / tgt
        rel_err_flip = abs(E_per_N_flip - tgt) / tgt
        max_rel_err = max(max_rel_err, rel_err)
        max_rel_err_flip = max(max_rel_err_flip, rel_err_flip)
        print(f"  HS10 Table I (kF={kF:.1f}, Lam={lam:.1f}): E^(1)_3N/N = {E_per_N:.3f} MeV vs {tgt:.2f} MeV (err={rel_err*100:.2f}%, SO-flipped={E_per_N_flip:.3f} MeV, err={rel_err_flip*100:.2f}%)")
        assert rel_err < 0.015
    assert max_L1_so_sum < 1e-14 and max_rel_err_flip < 0.01
    print(f"  [Note] Table I L=1 (2J+1) SO sum = {max_L1_so_sum:.2e}; reversing ALL SO terms still matches Table I within {max_rel_err_flip*100:.2f}%!")

    # 1b. Independent J-resolved partial-wave benchmark vs HS10 Fig. 3 (matrix_elements_panel3.eps, kF=1.6, Lam=2.0)!
    print("\n  Independent J-Resolved Partial-Wave Benchmark vs. HS10 Fig. 3 (kF=1.6, Lam_3NF=2.0 fm^-1):")
    print(f"  {'Ch':>4} {'k':>4} | {'Fig3_tot':>9} {'2*our_tot':>9} {'Fig3_SO':>9} {'2*our_SO':>9} | {'SO_err':>7} | {'flipped_tot':>11}")
    r_fig3 = {kv: compute_vbar_3N_pw(kv, kv, 1.6, -0.81, -3.2, 2.0) for kv in [0.75, 1.00, 1.25, 1.50, 1.60]}
    max_so_abs_err = 0.0
    for ch in ['3P0', '3P1', '3P2']:
        for kv in [0.75, 1.00, 1.25, 1.50, 1.60]:
            ft, fct, fc, fso = HS10_FIG3_DIGITIZED[ch][kv]
            r = r_fig3[kv]
            ot = 2.0 * r[f'{ch}_tot']
            oso = 2.0 * r[f'{ch}_so']
            ot_flip = 2.0 * (r[f'{ch}_cent'] + r[f'{ch}_tens'] - r[f'{ch}_so'])
            so_rel = abs(oso - fso) / abs(fso)
            max_so_abs_err = max(max_so_abs_err, abs(oso - fso))
            print(f"  {ch:>4} {kv:4.2f} | {ft:+9.5f} {ot:+9.5f} {fso:+9.5f} {oso:+9.5f} | {so_rel*100:6.2f}% | {ot_flip:+11.5f}")
            assert abs(ot - ft) < 0.0025 and abs(oso - fso) < 0.0035
    # Verify reversing SO sign catastrophically fails HS10 Fig. 3 in 3P2!
    r16 = r_fig3[1.60]
    r10 = r_fig3[1.00]
    v3p2_16_ok = 2.0 * r16['3P2_tot']
    v3p2_16_flip = 2.0 * (r16['3P2_cent'] + r16['3P2_tens'] - r16['3P2_so'])
    v3p2_10_flip = 2.0 * (r10['3P2_cent'] + r10['3P2_tens'] - r10['3P2_so'])
    assert v3p2_16_ok < 0.0 and v3p2_16_flip > +0.045  # Wrong sign and >900% error if SO flipped!
    assert abs(v3p2_10_flip - 0.01481) / 0.01481 > 7.0  # >700% error at k=1.0!
    print(f"  [PASS] HS10 Fig. 3 J-resolved match (max |2*our_SO - Fig3_SO| = {max_so_abs_err:.4f} fm; flipped SO fails 3P2 by >700%!).")

    # 1c. Completely independent analytical cross-check vs Holt, Kaiser & Weise (2010) [arXiv:0910.1249]!
    print("\n  Independent Analytical Cross-Check: HKW10 (0910.1249 Eqs. med3+medi3 PNM) vs HS10 unregulated (Lam=1e5):")
    max_hkw_rel = 0.0
    for kF in [1.2, 1.4, 1.6, 1.8, 2.0]:
        hkw = hkw10_pnm_VSO_pw(kF, kF, -0.81, -3.2)
        hs = compute_vbar_3N_pw(kF, kF, kF, -0.81, -3.2, lam3N=1e5, n_x=16, n_r=14, n_th=14, n_ph=10)
        rel = abs(hkw['3P2'] - hs['3P2_so']) / abs(hs['3P2_so'])
        max_hkw_rel = max(max_hkw_rel, rel)
        print(f"    kF={kF:.1f}: HKW10 3P2_SO={hkw['3P2']:+.6f}, HS10 3P2_SO={hs['3P2_so']:+.6f} (ratio={hkw['3P2']/hs['3P2_so']:.5f}, rel_diff={rel*100:.3f}%) | 3P0: {hkw['3P0']:+.6f} vs {hs['3P0_so']:+.6f}")
        assert rel < 0.001
    print(f"  [PASS] HKW10 independent analytical PNM spin-orbit verified (max rel_diff = {max_hkw_rel*100:.3f}%).")

    # 1d. Exact operator ratios & Sign-Flip Theorem threshold alpha_SO^(0)(kF)
    r_chk = compute_vbar_3N_pw(1.6, 1.6, 1.6, -0.81, -3.2, 2.533)
    assert abs(r_chk['3P0_so'] / r_chk['3P2_so'] - (-2.0)) < 1e-10
    assert abs(r_chk['3P1_so'] / r_chk['3P2_so'] - (-1.0)) < 1e-10
    assert abs(r_chk['3P0_tens'] / r_chk['3P2_tens'] - 10.0) < 1e-10
    assert r_chk['3P2_so'] < 0.0 and r_chk['3P2_cent'] > 0.0 and r_chk['3P0_tot'] > 0.0

    print("\n  Chiral N2LO 3NF Sign-Flip Threshold alpha_SO^(0)(kF) [Lam_3NF = 2.533 fm^-1 (500 MeV)]:")
    print(f"  {'kF':>5} {'n/n0':>5} | {'V_C+T(fm)':>10} {'V_SO(fm)':>10} {'V_13(fm)':>9} {'V_3P0(fm)':>9} | {'a0(-3.2)':>8} {'a0(-4.78)':>9}")
    a0_map = {}
    for kF in [1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4]:
        r1 = compute_vbar_3N_pw(kF, kF, kF, -0.81, -3.2, 2.533)
        r2 = compute_vbar_3N_pw(kF, kF, kF, -0.76, -4.78, 2.533)
        a0_1 = 1.0 - (r1['3P2_cent'] + r1['3P2_tens']) / abs(r1['3P2_so'])
        a0_2 = 1.0 - (r2['3P2_cent'] + r2['3P2_tens']) / abs(r2['3P2_so'])
        a0_map[kF] = (a0_1, a0_2, r1, r2)
        print(f"  {kF:5.2f} {n_over_n0(kF):5.2f} | {r1['3P2_cent']+r1['3P2_tens']:+10.5f} {r1['3P2_so']:+10.5f} {r1['3PF2_tot']:+9.5f} {r1['3P0_tot']:+9.5f} | {a0_1:8.4f} {a0_2:9.4f}")
    assert a0_map[1.2][0] < 0.10 and a0_map[1.8][0] < 0.22 and a0_map[2.4][0] > 0.35
    print(f"  [PASS] Suite 1 verified (Table I max err={max_rel_err*100:.2f}%, Fig.3 J-resolved verified, HKW10 max diff={max_hkw_rel*100:.3f}%).\n")
    return a0_map

# ==============================================================================
# SUITE 2 & 3: PART A — SOURCED INPUTS, BENCHMARKS, MODEL ESTIMATES & SENSITIVITY
# ==============================================================================
# Ding et al. (2016) arXiv:1601.01600 Table II (coupled ^3PF_2 gaps):
DING16_TABLE2 = {
    'CDBonn_SRC':   (0.60, 1.01, 2.21, 2.33, 0.43),
    'CDBonn_SRC+P': (0.41, 1.03, 0.56, 2.81, 1.00),
    'Av18_SRC':     (0.09, 1.01, 0.64, 1.98, 0.005),
    'Av18_SRC+P':   (0.17, 1.10, 0.35, 2.18, 0.05),
    'N3LO_SRC':     (0.43, 1.13, 0.83, 2.59, 0.41),
    'N3LO_SRC+P':   (0.60, 1.11, 0.69, 2.79, 0.53),
}

def ding16_gap(kF, key):
    D0, k0, k1, k2, k3 = DING16_TABLE2[key]
    if kF <= k0 or kF >= k2:
        return 0.0
    return D0 * ((kF - k0)**2 / ((kF - k0)**2 + k1)) * ((kF - k2)**2 / ((kF - k2)**2 + k3))

# Landau parameters from Ding et al. (2016) Fig. 6 (Cao et al. 2006) and HKW13 (1209.5296) Table 5:
def landau_F0_G0_Ding16(kF):
    k_pts = np.array([0.5, 1.0, 1.2, 1.5, 1.7, 2.0, 2.5, 3.0])
    F0_pts = np.array([-0.19, -0.04, 0.08, 0.36, 0.53, 0.77, 1.17, 1.56])
    G0_pts = np.array([0.70, 0.82, 0.79, 0.70, 0.64, 0.55, 0.40, 0.25])
    return float(np.interp(kF, k_pts, F0_pts)), float(np.interp(kF, k_pts, G0_pts))

def landau_G0_chiral(kF):
    k_pts = np.array([1.0, 1.4, 1.7, 2.0, 2.4])
    G0_pts = np.array([0.85, 0.85, 0.84, 0.76, 0.65])
    return float(np.interp(kF, k_pts, G0_pts))

# Z_eff(kF) directly from Ding et al. (2016) arXiv:1601.01600 Fig. 5(a)-(c) at k/kF = 1:
def Z_eff_Ding16(kF, pot='N3LO'):
    k_pts = np.array([1.0, 1.33, 1.68, 1.92, 2.12, 2.50])
    tbl = {
        'N3LO':   np.array([0.90, 0.885, 0.885, 0.865, 0.845, 0.81]),
        'CDBonn': np.array([0.88, 0.870, 0.860, 0.840, 0.825, 0.80]),
        'Av18':   np.array([0.85, 0.840, 0.840, 0.825, 0.800, 0.77]),
    }
    return float(np.interp(kF, k_pts, tbl[pot]))

# Effective mass arrays directly digitized from primary sources:
# 1. Drischler et al. (2017) arXiv:1610.05213 Fig. 7 right column, top row (EM 500 MeV, 7 figs total in arXiv!)
#    extended from kF=2.2 to 2.4 using Srinivas & Ramanan (2016) arXiv:1606.09053 Fig. 6 (EM500 bare min ~0.705 at 2.3):
K_MSTAR = np.array([1.0, 1.2, 1.4, 1.6, 1.7, 1.8, 2.0, 2.2, 2.4])
MSTAR_TABLES = {
    'EM500_NN':   np.array([0.91, 0.87, 0.83, 0.80, 0.78, 0.76, 0.73, 0.70, 0.71]),
    'EM500_3Nlo': np.array([0.91, 0.87, 0.83, 0.79, 0.77, 0.76, 0.74, 0.78, 0.82]),
    'EM500_3Nmd': np.array([0.91, 0.87, 0.83, 0.80, 0.79, 0.79, 0.80, 0.84, 0.88]),
    'EM500_3Nhi': np.array([0.91, 0.87, 0.83, 0.81, 0.81, 0.82, 0.85, 0.90, 0.95]),
    # 2. Baldo et al. (1998) nucl-th/9806097 Fig. 6 (masses.tex) BHF NN-only effective masses:
    'BHF_CDBonn': np.array([1.05, 1.03, 1.00, 0.96, 0.942, 0.926, 0.898, 0.878, 0.867]),
    'BHF_Av18':   np.array([1.05, 1.03, 1.00, 0.955, 0.934, 0.912, 0.870, 0.828, 0.786]),
}

def mstar_ratio(kF, ms_mode='EM500_3Nmd'):
    return float(np.interp(kF, K_MSTAR, MSTAR_TABLES[ms_mode]))

# Diagonal V33_NN(kF) directly from Baldo et al. (1998) nucl-th/9806097 Fig. 4 (potsdiag.tex, CD-Bonn & Av18)
# and Srinivas & Ramanan (2016) arXiv:1606.09053 Fig. 1 K33=-tan(delta_3F2)/kF (N3LO, consistent with Ding+16 Fig. 11):
K_V33 = np.array([1.2, 1.5, 1.7, 2.0, 2.2, 2.4])
V33_SOURCED = {
    'CDBonn': np.array([-0.0191, -0.0222, -0.0212, -0.0161, -0.0095, +0.0006]),
    'Av18':   np.array([-0.0174, -0.0189, -0.0135, +0.0084, +0.0326, +0.0692]),
    'N3LO':   np.array([-0.0131, -0.0175, -0.0216, -0.0192, -0.0143, -0.0058]),
}

# Off-diagonal V13_NN(kF) alternative sourced tables for sensitivity brackets:
# - V13_PC17_BCS: coupled ^3PF2 vs uncoupled ^3P2 AV18 BCS inversion from Papakonstantinou & Clark (2017) arXiv:1705.10463 Fig. 1
# - V13_K13_SR16: on-shell K-matrix lower bound K13 = tan(2|eps2|)/(2kF) from Srinivas & Ramanan (2016) arXiv:1606.09053 Fig. 1
K_V13 = np.array([1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4])
V13_PC17_BCS = np.array([0.0725, 0.0709, 0.0658, 0.0620, 0.0585, 0.0559, 0.0565])
V13_K13_SR16 = np.array([0.0365, 0.0340, 0.0292, 0.0224, 0.0157, 0.0111, 0.0087])

# Spin-orbit fraction f_SO = 1.2154 directly derived from SF04 Figs. 2 & 3 (soinducedv2.eps & 3p2gaps.eps) at kF=1.7 fm^-1:
F_SO_SF04 = 1.2154

def delta_lambda_cent_LRC(F0, G0):
    x, wx = np.polynomial.legendre.leggauss(48)
    U = lindhard_U(np.sqrt(np.maximum(2.0 - 2.0*x, 0.0)))
    kern = (F0**2 * U / (1.0 + F0*U) + G0**2 * U / (1.0 + G0*U))
    P3 = 0.5 * (5.0*x**3 - 3.0*x)
    return float(0.25 * np.sum(wx * x * kern)), float(0.25 * np.sum(wx * P3 * kern))

def alpha_SO_models(kF, G0, ms):
    x, wx = np.polynomial.legendre.leggauss(48)
    w_so = 1.0 - x**2
    nw = np.sum(wx * w_so)
    U1 = lindhard_U(np.sqrt(np.maximum(2.0 - 2.0*x, 0.0)))
    U2 = lindhard_U(np.sqrt(np.maximum(2.0 + 2.0*x, 0.0)))
    avg_2nd = float(np.sum(wx * w_so * (U1 + U2)) / nw)
    avg_rpa = float(np.sum(wx * w_so * (U1/(1.0 + G0*U1) + U2/(1.0 + G0*U2))) / nw)
    kappa_FR = 1.0 / (1.0 + (kF / 2.275)**2)
    a_2nd = G0 * (0.5 * ms) * avg_2nd * kappa_FR
    a_rpa = G0 * (0.5 * ms) * avg_rpa * kappa_FR
    a_parq = min(0.65, 1.50 * a_2nd)
    return a_2nd, a_rpa, a_parq

def compute_ope_3pf2(kF):
    xs, wxs = np.polynomial.legendre.leggauss(24)
    sxs = np.sqrt(1.0 - xs**2)
    kh = np.array([0.0, 0.0, 1.0])
    kph = np.stack([sxs, np.zeros_like(xs), xs], axis=-1)
    q = kF * (kh[None, :] - kph)
    q2 = np.sum(q**2, axis=-1)
    eye3 = np.eye(3)[None, :, :]
    pref = -(G_A**2) / (4.0 * F_PI**2)
    M_ope = pref * (q2[:, None, None]*eye3 - 2.0*q[:, :, None]*q[:, None, :]) / (q2 + M_PI**2)[:, None, None]
    conv = M_N / (4.0 * np.pi * HBARC)
    dP2_k = np.einsum('aij,j->ai', AS_BASIS, kh)
    dP2_kp = np.einsum('aij,xj->xai', AS_BASIS, kph)
    cF = 5.0 / np.sqrt(6.0)
    dF2_k = cF * (kh[None, :] * np.einsum('i,aij,j->a', kh, AS_BASIS, kh)[:, None] - 0.4 * dP2_k)
    dF2_kp = cF * (kph[:, None, :] * np.einsum('xi,aij,xj->xa', kph, AS_BASIS, kph)[:, :, None] - 0.4 * dP2_kp)
    dP0_k = kh[None, :]; dP0_kp = kph[:, None, :]
    dP1_k = np.sqrt(1.5)*np.cross(np.eye(3), kh[None, :])
    dP1_kp = np.sqrt(1.5)*np.cross(np.eye(3)[None,:,:], kph[:,None,:])
    def proj(da, db):
        return 0.5 * float(np.sum(wxs * np.einsum('ai,xij,xaj->x', da, M_ope, db) / da.shape[0])) * conv
    return {'3P0': proj(dP0_k, dP0_kp), '3P1': proj(dP1_k, dP1_kp),
            '3P2': proj(dP2_k, dP2_kp), '3F2': proj(dF2_k, dF2_kp), '3PF2': proj(dP2_k, dF2_kp)}

def coupled_eigen(V11, V13, V33):
    avg = 0.5 * (V11 + V33)
    diff = 0.5 * (V33 - V11)
    rad = np.sqrt(diff**2 + V13**2)
    V_minus = avg - rad
    eta_F = -V13 / max(diff + rad, 1e-12)
    return float(V_minus), float(eta_F)

def eval_unified_point(kF, pot='N3LO', c1=-0.81, c3_val=-3.2, lam3N=2.533,
                       pol_mode='RPA', include_3N=True,
                       ms_nn_mode='EM500_NN', ms_3n_mode='EM500_3Nmd',
                       V13_mode='OPE_EM6', V33_mode='sourced',
                       f_SO=F_SO_SF04, alpha_T=0.30, Z3N_drop=0.0,
                       alpha_SO_override=None, r3_cache=None):
    """
    Coupled ^3P_2-^3F_2 Fermi-surface model estimate:
    - Single scalar eigenvalue V_minus_NN(kF) inverted from Ding+16 Table II SRC gap
    - V33_NN(kF) from Baldo98 Fig. 4 (CDBonn, Av18) / SR16 Fig. 1 & Ding+16 Fig. 11 (N3LO)
    - V13_NN(kF) from exact OPE (verified to 5-12% vs PC17 Fig. 1 AV18 BCS inversion),
      with Entem-Machleidt 2003 Eq. (1) 1pi-exchange regulator exp(-2*(kF/Lam_EM)^6) for N3LO
    - V11_NN(kF) algebraically solved from (V_minus_NN, V13_NN, V33_NN)
    - f_SO = 1.2154 derived directly from SF04 Figs. 2-3
    - m*(kF)/m digitized from Drischler+17 (arXiv:1610.05213) Fig. 7 right column (EM 500 MeV)
    - alpha_T = 0.30 phenomenological tensor-screening closure (motivated by SF04 Table I & HKW13 Tables 3-4)
    """
    EF2 = (HBARC**2 / M_N) * kF**2
    Delta_src = ding16_gap(kF, f'{pot}_SRC')
    if Delta_src < 1e-6:
        return None
    Z_nn = Z_eff_Ding16(kF, pot=pot)
    ms_nn = mstar_ratio(kF, ms_nn_mode)
    ms_3n = mstar_ratio(kF, ms_3n_mode)
    ms = ms_3n if include_3N else ms_nn

    # Invert the SINGLE coupled eigenvalue V_minus_NN from Ding et al. Table II SRC gap:
    lam_src = 1.0 / np.log(EF2 / Delta_src)
    V_minus_NN = -lam_src / (Z_nn**2 * ms_nn * (2.0 * kF / np.pi))

    ope = compute_ope_3pf2(kF)
    if V33_mode == 'sourced':
        V33_NN = float(np.interp(kF, K_V33, V33_SOURCED[pot]))
    elif V33_mode == 'zero':
        V33_NN = 0.0
    elif V33_mode == 'pos_old':
        V33_NN = 0.045 * (kF / 1.7)**1.5
    else:
        raise ValueError(V33_mode)

    if V13_mode == 'OPE_EM6':
        V13_NN = ope['3PF2'] * (np.exp(-2.0*(kF/LAM_EM500)**6) if pot == 'N3LO' else 1.0)
    elif V13_mode == 'OPE_EM4':
        V13_NN = ope['3PF2'] * (np.exp(-2.0*(kF/LAM_EM500)**4) if pot == 'N3LO' else 1.0)
    elif V13_mode == 'PC17_BCS':
        V13_NN = float(np.interp(kF, K_V13, V13_PC17_BCS)) * (np.exp(-2.0*(kF/LAM_EM500)**6) if pot == 'N3LO' else 1.0)
    elif V13_mode == 'K13_SR16':
        V13_NN = float(np.interp(kF, K_V13, V13_K13_SR16))
    else:
        raise ValueError(V13_mode)

    V11_NN = V_minus_NN + (V13_NN**2) / (V33_NN - V_minus_NN)
    V11_SO_NN = f_SO * V11_NN
    V11_CT_NN = (1.0 - f_SO) * V11_NN

    Z_eff = Z_nn - (Z3N_drop * max(0.0, (kF - 1.4) / 1.0) if include_3N else 0.0)
    F0, G0_ding = landau_F0_G0_Ding16(kF)
    G0 = landau_G0_chiral(kF) if include_3N else G0_ding

    if include_3N:
        r3 = r3_cache if r3_cache is not None else compute_vbar_3N_pw(kF, kF, kF, c1, c3_val, lam3N)
        V11_3N_ct = r3['3P2_cent'] + r3['3P2_tens']
        V11_3N_so = r3['3P2_so']
        V13_3N = r3['3PF2_tot']
        V33_3N = r3['3F2_tot']
    else:
        V11_3N_ct = V11_3N_so = V13_3N = V33_3N = 0.0

    dlam_P_cent, dlam_F_cent = delta_lambda_cent_LRC(F0, G0)
    fac_dos = (2.0 * kF / np.pi) * ms
    V11_cent_ind = -dlam_P_cent / fac_dos
    V33_cent_ind = -dlam_F_cent / fac_dos

    a_2nd, a_rpa, a_parq = alpha_SO_models(kF, G0, ms)
    aT_eff = alpha_T
    if alpha_SO_override is not None:
        alpha_SO = alpha_SO_override
    elif pol_mode == 'none':
        alpha_SO = 0.0; aT_eff = 0.0; V11_cent_ind = 0.0; V33_cent_ind = 0.0
    elif pol_mode == 'central_only':
        alpha_SO = 0.0; aT_eff = 0.0
    elif pol_mode == 'RPA':
        alpha_SO = a_rpa
    elif pol_mode == 'SF04':
        alpha_SO = a_2nd
    elif pol_mode == 'Parquet':
        alpha_SO = a_parq
    else:
        raise ValueError(pol_mode)

    V11_eff = V11_CT_NN + V11_3N_ct + (1.0 - alpha_SO)*(V11_SO_NN + V11_3N_so) + V11_cent_ind
    V13_eff = (1.0 - aT_eff)*V13_NN + V13_3N
    V33_eff = V33_NN*(1.0 - 0.5*alpha_SO) + V33_3N + V33_cent_ind

    V_minus_eff, eta_F = coupled_eigen(V11_eff, V13_eff, V33_eff)
    lam_eff = Z_eff**2 * fac_dos * (-V_minus_eff)
    lam_crit = 1.0 / np.log((EF2 / DELTA_OVER_TC_ISO) / TC_TARGET_MEV)
    if lam_eff > 1e-4:
        Delta_0 = EF2 * np.exp(-1.0 / lam_eff)
        Tc_1e8K = (Delta_0 / DELTA_OVER_TC_ISO) / TC_TARGET_MEV
    else:
        Delta_0 = 0.0; Tc_1e8K = 0.0

    return dict(kF=kF, n_n0=n_over_n0(kF), lam_eff=lam_eff, lam_crit=lam_crit,
                Tc_1e8K=Tc_1e8K, Delta_0_MeV=Delta_0, eta_F=eta_F,
                alpha_SO=alpha_SO, V11_eff=V11_eff, V13_eff=V13_eff, V33_eff=V33_eff,
                Z_eff=Z_eff, ms=ms, G0=G0, EF2=EF2)

def solve_2channel_integral_Tc_and_gap(kF, V11, V13, V33, Z_eff, ms):
    """96-point sinh-clustered coupled 2-channel integral Thouless Tc and T=0 BCS solver."""
    EF_star = (HBARC**2 / (2.0 * M_N * ms)) * kF**2
    u, wu = np.polynomial.legendre.leggauss(96)
    c_map = 14.0
    xi = EF_star * np.sinh(c_map * u) / np.sinh(c_map)
    dxi = wu * EF_star * c_map * np.cosh(c_map * u) / np.sinh(c_map)
    k2 = kF**2 + (2.0 * M_N * ms / HBARC**2) * xi
    k = np.sqrt(np.maximum(k2, 1e-12))
    phi1 = np.exp(-0.15 * ((k - kF) / kF)**2)
    phi3 = np.exp(-0.15 * ((k - kF) / kF)**2)
    Vmat = np.array([[V11, V13], [V13, V33]])
    w_base = (Z_eff**2 / np.pi) * k * ms * dxi

    def max_eig_K(T):
        ax = np.abs(xi)
        ker_T = np.where(ax > 1e-12, np.tanh(ax / (2.0 * T)) / ax, 1.0 / (2.0 * T))
        I11 = float(np.sum(w_base * phi1 * phi1 * ker_T))
        I33 = float(np.sum(w_base * phi3 * phi3 * ker_T))
        evals, evecs = np.linalg.eig(-Vmat @ np.diag([I11, I33]))
        idx = int(np.argmax(evals.real))
        return float(evals[idx].real), evecs[:, idx].real

    Tc_MeV = brentq(lambda T: max_eig_K(T)[0] - 1.0, 1e-7, 10.0, xtol=1e-10, rtol=1e-9)
    _, vec_Tc = max_eig_K(Tc_MeV)
    eta_int_Tc = float(vec_Tc[1] / vec_Tc[0])

    D1, D3 = 1.76 * Tc_MeV, 1.76 * Tc_MeV * eta_int_Tc
    for _ in range(200):
        Ek = np.sqrt(xi**2 + (D1 * phi1)**2 + (D3 * phi3)**2)
        c1 = float(np.sum(w_base * phi1 * (D1 * phi1) / Ek))
        c3 = float(np.sum(w_base * phi3 * (D3 * phi3) / Ek))
        D1_new = -(V11 * c1 + V13 * c3)
        D3_new = -(V13 * c1 + V33 * c3)
        if abs(D1_new - D1) + abs(D3_new - D3) < 1e-11:
            D1, D3 = D1_new, D3_new; break
        D1 = 0.6 * D1_new + 0.4 * D1
        D3 = 0.6 * D3_new + 0.4 * D3
    return Tc_MeV, float(np.hypot(D1, D3)), float(D3 / D1), eta_int_Tc

def phase_label_B0(eta_F):
    """Exact Part-B B=0 ground-state phase labels at T->Tc and T->0."""
    ph_Tc = "D4" if eta_F < -0.15405674 else "UN"
    ph_T0 = "D4" if eta_F < -0.2350 else ("D2" if eta_F < -0.2053 else "UN")
    return ph_Tc, ph_T0

def run_suite_2():
    print("=============================================================================")
    print("SUITE 2: Part A — Sourced Benchmarks, Per-Model Survival Estimates & Integral")
    print("=============================================================================")
    # 2a. Central LRC benchmark against Ding+16 Table II (N3LO SRC vs SRC+P)
    max_dlam_err = 0.0
    for kF in [1.3, 1.5, 1.7, 1.9, 2.1, 2.3]:
        F0, G0 = landau_F0_G0_Ding16(kF)
        dP, _ = delta_lambda_cent_LRC(F0, G0)
        EF2 = (HBARC**2 / M_N) * kF**2
        dlam_ding = 1.0/np.log(EF2/ding16_gap(kF, 'N3LO_SRC+P')) - 1.0/np.log(EF2/ding16_gap(kF, 'N3LO_SRC'))
        max_dlam_err = max(max_dlam_err, abs(dP - dlam_ding))
    print(f"  Ding+16 Table II central LRC benchmark (kF=1.3..2.3): max |dlam_calc - dlam_Ding| = {max_dlam_err:.4f}")
    assert max_dlam_err < 0.003

    # 2b. SF04 Figs. 2-3 benchmark & direct derivation of f_SO = 1.2154!
    a2_17, ar_17, _ = alpha_SO_models(1.7, 0.842, 0.83)
    a2_10, ar_10, _ = alpha_SO_models(1.0, 0.850, 0.93)
    EF2_17 = (HBARC**2 / M_N) * 1.7**2
    lam_dir_17 = 1.0 / np.log(EF2_17 / 0.11198)  # 3p2gaps.eps Curve 1 (direct, m*)
    lam_so_17  = 1.0 / np.log(EF2_17 / 0.000493) # 3p2gaps.eps Curve 4 (+SO induced)
    f_SO_derived = (1.0 - lam_so_17 / lam_dir_17) / 0.3600  # soinducedv2.eps alpha_SO(1.7)=0.3600
    Delta_SF_SO = EF2_17 * np.exp(-1.0 / (lam_dir_17 * (1.0 - f_SO_derived * a2_17))) * 1e3
    print(f"  SF04 Fig. 2-3 derivation @ kF=1.7: alpha_SF04={a2_17:.4f} (fig=0.3600), alpha_RPA={ar_17:.4f},")
    print(f"    derived f_SO = (1 - {lam_so_17:.4f}/{lam_dir_17:.4f})/0.3600 = {f_SO_derived:.4f}, Delta_+SO = {Delta_SF_SO:.3f} keV (fig=0.493 keV)")
    print(f"  SF04 Fig. 2 cross-check @ kF=1.0: alpha_SF04={a2_10:.4f} vs fig=0.5748 (within {abs(a2_10-0.5748)/0.5748*100:.1f}%)")
    assert abs(a2_17 - 0.3600) < 0.002 and abs(f_SO_derived - F_SO_SF04) < 0.001 and abs(Delta_SF_SO - 0.493) < 0.01

    # 2c. Direct benchmark of sourced N3LO+3N+SRC (no LRC) vs Ding et al. (2016) Fig. 13(b) (gap_3NF.pdf)!
    print("\n  Benchmark vs. Ding+16 Fig. 13(b) [N3LO + chiral N2LO 3NF + SRC, no LRC, c3=-3.20]:")
    ding13b_pts = [(1.52, 0.082), (1.81, 0.160), (2.02, 0.215), (2.21, 0.275)]
    for kf_d, D_fig in ding13b_pts:
        r3d = compute_vbar_3N_pw(kf_d, kf_d, kf_d, -0.81, -3.2, 2.533)
        p_md = eval_unified_point(kf_d, pot='N3LO', pol_mode='none', include_3N=True, ms_3n_mode='EM500_3Nmd', r3_cache=r3d)
        p_lo = eval_unified_point(kf_d, pot='N3LO', pol_mode='none', include_3N=True, ms_3n_mode='EM500_3Nlo', r3_cache=r3d)
        p_nn = eval_unified_point(kf_d, pot='N3LO', pol_mode='none', include_3N=True, ms_3n_mode='EM500_NN',   r3_cache=r3d)
        print(f"    kF={kf_d:.2f}: Fig.13b={D_fig:.3f} MeV | model(EM500_lo)={p_lo['Delta_0_MeV']:.3f}, (EM500_md)={p_md['Delta_0_MeV']:.3f}, (NN m*)={p_nn['Delta_0_MeV']:.3f} MeV")
        # Fig. 13(b) sits cleanly inside [NN m*, EM500_md] at kF >= 1.8!
        if kf_d >= 1.8:
            assert p_nn['Delta_0_MeV'] <= D_fig * 1.15 and D_fig <= p_md['Delta_0_MeV'] * 1.15

    # 2d. Unified per-potential / per-screening / per-c3 model estimates!
    kF_scan = [1.3, 1.5, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4]
    r3_cache_32 = {k: compute_vbar_3N_pw(k, k, k, -0.81, -3.2, 2.533) for k in kF_scan}
    r3_cache_48 = {k: compute_vbar_3N_pw(k, k, k, -0.76, -4.78, 2.533) for k in kF_scan}

    print("\n  Sourced Coupled 3P2-3F2 Model-Estimate Survival Summary (Drischler+17 Fig.7 EM500_md m*, Baldo98/SR16 V33, EM6-reg OPE V13, f_SO=1.215, a_T=0.30):")
    print(f"    {'Pot':6s} | {'Pol':7s} | {'c3':>5s} | {'Tc(1.04)':>8s} {'Tc(1.23)':>8s} | {'Tc_max':>13s} | {'Window (>1e8K)':>14s} | {'eta_pk':>7s} {'eta_surv_rng':>15s} | {'B=0 low-T phases'}")
    summary_rows = {}
    profiles = {}
    for pot in ['N3LO', 'CDBonn', 'Av18']:
        for pol in ['RPA', 'SF04', 'Parquet']:
            for c3v, cache in [(-3.2, r3_cache_32), (-4.78, r3_cache_48)]:
                c1v = -0.81 if c3v == -3.2 else -0.76
                pts = []
                for kF in kF_scan:
                    r = eval_unified_point(kF, pot=pot, c1=c1v, c3_val=c3v, pol_mode=pol,
                                           include_3N=True, r3_cache=cache[kF])
                    if r is not None:
                        pts.append(r)
                profiles[(pot, pol, c3v)] = pts
                best = max(pts, key=lambda x: x['Tc_1e8K'])
                p17 = [x for x in pts if abs(x['kF'] - 1.7) < 1e-6][0]
                p18 = [x for x in pts if abs(x['kF'] - 1.8) < 1e-6][0]
                surv = [x for x in pts if x['Tc_1e8K'] > 1.0]
                win = f"[{surv[0]['n_n0']:.2f},{surv[-1]['n_n0']:.2f}] n0" if surv else "NONE"
                if surv:
                    erng = f"[{min(x['eta_F'] for x in surv):+.3f},{max(x['eta_F'] for x in surv):+.3f}]"
                    phs = []
                    for x in surv:
                        _, ph0 = phase_label_B0(x['eta_F'])
                        if ph0 not in phs: phs.append(ph0)
                    ph_str = "/".join(phs)
                else:
                    erng = "N/A"
                    ph_str = "N/A"
                summary_rows[(pot, pol, c3v)] = (best, surv, p17, p18)
                print(f"    {pot:6s} | {pol:7s} | {c3v:5.2f} | {p17['Tc_1e8K']:7.2f}  {p18['Tc_1e8K']:7.2f}  | {best['Tc_1e8K']:5.2f} @{best['n_n0']:.2f}n0 | {win:14s} | {best['eta_F']:+7.3f} {erng:>15s} | {ph_str}")

    # Verify reconciled Part-A headline assertions (per potential & per screening model!):
    # (1) Under RPA: N3LO and CDBonn ALREADY exceed 10^8 K at 1.04 n0 (NOT suppressed up to 1.23 n0!)
    assert summary_rows[('N3LO', 'RPA', -3.2)][2]['Tc_1e8K'] > 2.0
    assert summary_rows[('CDBonn', 'RPA', -3.2)][2]['Tc_1e8K'] > 1.3
    assert summary_rows[('Av18', 'RPA', -3.2)][2]['Tc_1e8K'] < 1.0   # Av18 (c3=-3.2) is <1e8 K at 1.04 n0
    assert summary_rows[('Av18', 'RPA', -3.2)][3]['Tc_1e8K'] > 1.0   # crosses 1e8 K by 1.23 n0
    # (2) Under unscreened SF04: ALL THREE potentials are < 1e8 K at 1.04 n0 (and N3LO/CDBonn/Av18 at 1.23 n0 for c3=-3.2)
    for pot in ['N3LO', 'CDBonn', 'Av18']:
        assert summary_rows[(pot, 'SF04', -3.2)][2]['Tc_1e8K'] < 1.0
        assert summary_rows[(pot, 'SF04', -3.2)][3]['Tc_1e8K'] < 1.0
    # (3) Under Parquet: CDBonn and Av18 collapse < 1e8 K everywhere; N3LO is < 1e8 K for c3=-3.2 and marginal ~1.1e8 K for c3=-4.78
    assert summary_rows[('CDBonn', 'Parquet', -3.2)][0]['Tc_1e8K'] < 1.0
    assert summary_rows[('Av18', 'Parquet', -3.2)][0]['Tc_1e8K'] < 1.0
    assert summary_rows[('N3LO', 'Parquet', -3.2)][0]['Tc_1e8K'] < 1.0

    # Print explicit per-density profile for N3LO+3N (RPA) showing the D4 -> D2 -> UN crossover at high density!
    print("\n  Density-by-Density Profile for N3LO+3N (RPA) — Reconciling High-Density eta_F > -0.235:")
    for c3v in [-3.2, -4.78]:
        print(f"    --- N3LO | RPA | c3={c3v:.2f} ---")
        for x in profiles[('N3LO', 'RPA', c3v)]:
            if x['kF'] >= 1.5:
                ph_Tc, ph_T0 = phase_label_B0(x['eta_F'])
                print(f"      kF={x['kF']:.1f} ({x['n_n0']:.2f}n0): Tc={x['Tc_1e8K']:6.2f}e8K | a_SO={x['alpha_SO']:.3f} | eta_F={x['eta_F']:+.4f} | B=0: T->Tc:{ph_Tc}, T->0:{ph_T0}")

    # 2e. Exact critical spin-orbit screening threshold alpha_SO^crit (T_c = 10^8 K) at peak density (both +3N m* and NN-only m*!)
    print("\n  Exact Critical Spin-Orbit Screening Threshold alpha_SO^crit (T_c = 10^8 K) at Peak Density:")
    for pot, kF_pk in [('N3LO', 2.2), ('CDBonn', 2.1), ('Av18', 1.9)]:
        a_c32 = brentq(lambda a: eval_unified_point(kF_pk, pot=pot, c1=-0.81, c3_val=-3.2,
                                                    include_3N=True, alpha_SO_override=a,
                                                    r3_cache=r3_cache_32[kF_pk])['Tc_1e8K'] - 1.0,
                       0.0, 0.70, xtol=1e-4)
        a_c48 = brentq(lambda a: eval_unified_point(kF_pk, pot=pot, c1=-0.76, c3_val=-4.78,
                                                    include_3N=True, alpha_SO_override=a,
                                                    r3_cache=r3_cache_48[kF_pk])['Tc_1e8K'] - 1.0,
                       0.0, 0.70, xtol=1e-4)
        a_c32_nnm = brentq(lambda a: eval_unified_point(kF_pk, pot=pot, c1=-0.81, c3_val=-3.2,
                                                        include_3N=True, ms_3n_mode='EM500_NN',
                                                        alpha_SO_override=a,
                                                        r3_cache=r3_cache_32[kF_pk])['Tc_1e8K'] - 1.0,
                           0.0, 0.70, xtol=1e-4)
        r_rpa = eval_unified_point(kF_pk, pot=pot, c1=-0.81, c3_val=-3.2, pol_mode='RPA', r3_cache=r3_cache_32[kF_pk])
        print(f"    {pot:6s} @ kF={kF_pk:.1f} ({n_over_n0(kF_pk):.2f}n0): a_crit(c3=-3.2)={a_c32:.3f} [NN-m*: {a_c32_nnm:.3f}], a_crit(c3=-4.78)={a_c48:.3f} (vs a_RPA={r_rpa['alpha_SO']:.3f})")
        assert a_c32 > r_rpa['alpha_SO'] and a_c32_nnm > r_rpa['alpha_SO'] - 0.02

    # 2f. Full 96-pt 2-channel integral check (CDBonn+3N+SRC+RPA @ kF=2.0, 1.69 n0)
    r_int = eval_unified_point(2.0, pot='CDBonn', c1=-0.81, c3_val=-3.2, pol_mode='RPA', r3_cache=r3_cache_32[2.0])
    Tc_int, D0_int, eta_int_0, eta_int_Tc = solve_2channel_integral_Tc_and_gap(
        2.0, r_int['V11_eff'], r_int['V13_eff'], r_int['V33_eff'], r_int['Z_eff'], r_int['ms'])
    ratio_bcs = D0_int / Tc_int
    print(f"\n  Full 96-pt 2-channel integral check (CDBonn+3N+SRC+RPA @ kF=2.0, 1.69n0):")
    print(f"    Tc_int = {Tc_int/TC_TARGET_MEV:.2f}e8K (KKC={r_int['Tc_1e8K']:.2f}e8K), Delta0/Tc = {ratio_bcs:.4f} (exact BCS={DELTA_OVER_TC_ISO:.4f}), eta_int = {eta_int_0:+.4f} (KKC={r_int['eta_F']:+.4f})")
    assert abs(ratio_bcs - DELTA_OVER_TC_ISO) < 0.015 and abs(eta_int_0 - r_int['eta_F']) < 0.005
    print("  [PASS] Suite 2 verified.\n")
    return r3_cache_32, r3_cache_48, profiles

def run_suite_3(r3_cache_32):
    print("=============================================================================")
    print("SUITE 3: Part A — Comprehensive Parameter Sensitivity Analysis (c3 = -3.20)")
    print("=============================================================================")
    kF_scan = [1.3, 1.5, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4]
    variants = [
        ("Baseline (EM500_3Nmd, EM6-OPE, Baldo/SR16 V33, fSO=1.215, aT=0.30)", {}),
        ("m* = NN-only (Drischler+17 Fig.7 black; NO 3N m* boost)",           dict(ms_3n_mode='EM500_NN')),
        ("m* = Drischler+17 Fig.7 +N2LO 3N lower edge",                      dict(ms_3n_mode='EM500_3Nlo')),
        ("m* = Drischler+17 Fig.7 +N2LO 3N upper edge",                      dict(ms_3n_mode='EM500_3Nhi')),
        ("m* = Baldo98 BHF NN-only (CDBonn/Av18 BHF; EM500_NN for N3LO)",    dict(ms_nn_mode='BHF', ms_3n_mode='BHF')),
        ("V13 = EM4-reg OPE (2n=4 for N3LO)",                                dict(V13_mode='OPE_EM4')),
        ("V13 = PC17 Fig.1 AV18 coupled-vs-uncoupled BCS-inv",               dict(V13_mode='PC17_BCS')),
        ("V13 = K13 on-shell lower bound (SR16 Fig.1 mixing angle eps2)",    dict(V13_mode='K13_SR16')),
        ("V33 = 0 (neglect diagonal 3F2 NN)",                                dict(V33_mode='zero')),
        ("V33 = +0.045*(kF/1.7)^1.5 (previous unsourced positive form)",     dict(V33_mode='pos_old')),
        ("alpha_T = 0.00 (no tensor screening)",                             dict(alpha_T=0.00)),
        ("alpha_T = 0.45 (strong tensor screening, HKW13 Vlowk ph)",         dict(alpha_T=0.45)),
        ("f_SO = 1.00 (zero central+tensor 3P2 NN)",                         dict(f_SO=1.00)),
        ("f_SO = 1.35 (stronger spin-orbit fraction)",                       dict(f_SO=1.35)),
        ("Z_eff 3N drop (-0.04*(kF-1.4) for kF>1.4)",                        dict(Z3N_drop=0.04)),
    ]
    print(f"  {'Variant':65s} | {'N3LO RPA (eta)':>16s} | {'CDBonn RPA (eta)':>16s} | {'Av18 RPA (eta)':>16s} | {'N3LO SF04':>9s}")
    base_peaks = {}
    nn_mstar_peaks = {}
    for label, kw in variants:
        row = []
        for pot, pol in [('N3LO', 'RPA'), ('CDBonn', 'RPA'), ('Av18', 'RPA'), ('N3LO', 'SF04')]:
            kw_eff = dict(kw)
            if kw_eff.get('ms_nn_mode') == 'BHF':
                mkey = 'BHF_CDBonn' if pot == 'CDBonn' else ('BHF_Av18' if pot == 'Av18' else 'EM500_NN')
                kw_eff['ms_nn_mode'] = mkey; kw_eff['ms_3n_mode'] = mkey
            pts = [eval_unified_point(k, pot=pot, pol_mode=pol, r3_cache=r3_cache_32[k], **kw_eff) for k in kF_scan]
            pts = [p for p in pts if p is not None]
            best = max(pts, key=lambda x: x['Tc_1e8K'])
            if pol == 'RPA':
                row.append(f"{best['Tc_1e8K']:5.2f} ({best['eta_F']:+.3f})")
                if label.startswith("Baseline"): base_peaks[pot] = best['Tc_1e8K']
                if label.startswith("m* = NN-only"): nn_mstar_peaks[pot] = best['Tc_1e8K']
            else:
                row.append(f"{best['Tc_1e8K']:5.2f}e8K")
        print(f"  {label:65s} | {row[0]:>16s} | {row[1]:>16s} | {row[2]:>16s} | {row[3]:>9s}")

    # Verify exact NN-only m* reduction factor (Reviewer 2 check: factor ~1.4-2.5x lower RPA peak!)
    r_n3 = base_peaks['N3LO'] / nn_mstar_peaks['N3LO']
    r_cd = base_peaks['CDBonn'] / nn_mstar_peaks['CDBonn']
    r_av = base_peaks['Av18'] / nn_mstar_peaks['Av18']
    print(f"\n  NN-only m* sensitivity ratios (Baseline / NN-only m*): N3LO={r_n3:.2f}x, CDBonn={r_cd:.2f}x, Av18={r_av:.2f}x")
    assert 1.3 < r_av < 3.0 and 1.5 < r_cd < 3.0 and 2.0 < r_n3 < 3.2
    print("  [PASS] Suite 3 sensitivity matrix verified.\n")

# ==============================================================================
# SUITE 4: PART B — EXACT INVARIANT THEORY & ANALYTICAL COUPLED 3P2-3F2 THEOREMS
# ==============================================================================
_muf, _wmuf = np.polynomial.legendre.leggauss(20)
_phf = np.linspace(0.0, 2.0*np.pi, 32, endpoint=False)
_MUF, _PHF = np.meshgrid(_muf, _phf, indexing='ij')
W_S2 = (np.outer(_wmuf, np.full(32, 2.0*np.pi/32)) / (4.0*np.pi)).ravel()
_STF = np.sqrt(1.0 - _MUF**2)
K_S2 = np.stack([_STF*np.cos(_PHF), _STF*np.sin(_PHF), _MUF], axis=-1).reshape(-1, 3)

_u8, _wu8 = np.polynomial.legendre.leggauss(10)
_mu_oct = 0.5*(_u8 + 1.0); _wmu_oct = 0.5*_wu8
_v8, _wv8 = np.polynomial.legendre.leggauss(8)
_ph_oct = 0.25*np.pi*(_v8 + 1.0); _wph_oct = 0.25*np.pi*_wv8
_MUO, _PHO = np.meshgrid(_mu_oct, _ph_oct, indexing='ij')
W_OCT = (np.outer(_wmu_oct, _wph_oct) / (0.5*np.pi)).ravel()
_STO = np.sqrt(1.0 - _MUO**2)
K_OCT = np.stack([_STO*np.cos(_PHO), _STO*np.sin(_PHO), _MUO], axis=-1).reshape(-1, 3)

def d_vector_coupled(A, eta_F=0.0, K=K_S2):
    dP = K @ A.T
    if eta_F == 0.0:
        return dP
    kAk = np.einsum('ni,ij,nj->n', K, A, K)
    dF = (5.0 / np.sqrt(6.0)) * (K * kAk[:, None] - 0.4 * dP)
    return dP + eta_F * dF

def nematic_matrix(r, Delta=1.0):
    vals = np.array([1.0, r, -1.0 - r], dtype=float)
    norm = np.sqrt(np.sum(vals**2) / 3.0)
    return np.diag(vals * (Delta / norm))

def run_suite_4():
    print("=============================================================================")
    print("SUITE 4: Part B — Exact Coupled 3P2-3F2 Invariant Theory & Analytical Bounds")
    print("=============================================================================")
    ope17 = compute_ope_3pf2(1.7)
    print(f"  Exact V_OPE(kF=1.7) [fm]: 3P0={ope17['3P0']:+.4f}, 3P1={ope17['3P1']:+.4f}, 3P2={ope17['3P2']:+.4f}, 3PF2={ope17['3PF2']:+.4f}, 3F2={ope17['3F2']:+.4f}")
    assert ope17['3P0'] < 0 and ope17['3P1'] > 0 and ope17['3P2'] < 0 and ope17['3PF2'] > 0 and ope17['3F2'] < 0
    _, eta_ope_chk = coupled_eigen(-0.15, ope17['3PF2'], ope17['3F2'])
    assert eta_ope_chk < 0.0

    A_un = np.diag([-0.5, -0.5, 1.0]) / np.sqrt(1.5)
    A_d4 = np.diag([-1.0, 0.0, 1.0]) / np.sqrt(2.0)
    v_fm = np.array([1.0, 1.0j, 0.0]) / np.sqrt(2.0)
    A_fm = np.outer(v_fm, v_fm)
    dP = d_vector_coupled(A_un, 0.0, K_S2)
    dF = d_vector_coupled(A_un, 1.0, K_S2) - dP
    assert abs(np.sum(W_S2 * np.sum(dP.conj()*dF, axis=-1))) < 1e-14
    assert abs(np.sum(W_S2 * np.sum(np.abs(dP)**2, axis=-1)) - 1.0/3.0) < 1e-14
    assert abs(np.sum(W_S2 * np.sum(np.abs(dF)**2, axis=-1)) - 1.0/3.0) < 1e-14

    us = np.linspace(-1.0, 1.0, 9)
    diffs = [float(np.sum(W_S2*(np.sum(d_vector_coupled(A_un, u/np.sqrt(6), K_S2)**2, axis=-1)**3
                                - np.sum(d_vector_coupled(A_d4, u/np.sqrt(6), K_S2)**2, axis=-1)**3))) for u in us]
    c_u = np.polyfit(us, diffs, 6)[::-1]
    exact_fracs = [Fraction(4, 945), Fraction(4, 315), Fraction(13, 2079),
                   Fraction(548, 81081), Fraction(424, 243243), Fraction(459, 955895), Fraction(28, 521235)]
    for k, (cv, fr) in enumerate(zip(c_u, exact_fracs)):
        assert abs(cv - float(fr)) < 1e-11, f"u^{k} mismatch: {cv} vs {float(fr)}"
    roots_eta = sorted([r.real/np.sqrt(6.0) for r in np.roots(c_u[::-1]) if abs(r.imag) < 1e-10])
    eta_c_Tc = roots_eta[-1]
    print(f"  Exact 6th-order root eta_{{F,c}}^{{(T->Tc)}} = {eta_c_Tc:.8f} (I6(UN)-I6(D4) polynomial exact to <1e-11)")
    assert abs(eta_c_Tc - (-0.15405674425)) < 1e-8

    Xs, I6s, I8s, I10s, I12s = [], [], [], [], []
    for r in np.linspace(-1.0, -0.5, 11):
        A = np.diag([r, -1.0-r, 1.0]); A /= np.sqrt(np.sum(A**2))
        Xs.append(np.linalg.det(A)**2)
        d2 = np.sum(d_vector_coupled(A, -0.212, K_S2)**2, axis=-1)
        I6s.append(np.sum(W_S2 * d2**3))
        I8s.append(np.sum(W_S2 * d2**4))
        I10s.append(np.sum(W_S2 * d2**5))
        I12s.append(np.sum(W_S2 * d2**6))
    r6 = np.max(np.abs(I6s - np.polyval(np.polyfit(Xs, I6s, 1), Xs)))
    r8 = np.max(np.abs(I8s - np.polyval(np.polyfit(Xs, I8s, 1), Xs)))
    r10 = np.max(np.abs(I10s - np.polyval(np.polyfit(Xs, I10s, 1), Xs)))
    r12 = np.max(np.abs(I12s - np.polyval(np.polyfit(Xs, I12s, 1), Xs)))
    print(f"  Exact X=(det A)^2 linearity residuals: I6={r6:.2e}, I8={r8:.2e}, I10={r10:.2e} | I12={r12:.2e} (1st nonlinear!)")
    assert r6 < 1e-15 and r8 < 1e-15 and r10 < 1e-15 and r12 > 1e-7

    def J0_func(r, eta):
        A = np.diag([r, -1.0-r, 1.0]); A /= np.sqrt(np.sum(A**2))
        d2n = np.sum(d_vector_coupled(A, eta, K_S2)**2, axis=-1) / (1.0 + eta**2)
        return 0.5 * float(np.sum(W_S2 * d2n * np.log(np.maximum(d2n, 1e-30))))
    eta_UN_D2 = brentq(lambda e: J0_func(-0.52, e) - J0_func(-0.50, e), -0.23, -0.18, xtol=1e-6)
    eta_D2_D4 = brentq(lambda e: J0_func(-0.98, e) - J0_func(-1.00, e), -0.25, -0.20, xtol=1e-6)
    r_mid = minimize_scalar(lambda r: J0_func(r, -0.212), bounds=(-1.0, -0.5), method='bounded').x
    print(f"  Exact T=0, B=0 phase boundaries: UN (eta>{eta_UN_D2:.4f}) | D2-BN ({eta_D2_D4:.4f}<eta<{eta_UN_D2:.4f}, r={r_mid:.3f} @ -0.212) | D4-BN (eta<{eta_D2_D4:.4f})")
    assert -0.210 < eta_UN_D2 < -0.200 and -0.240 < eta_D2_D4 < -0.230 and -0.80 < r_mid < -0.70

    for nm, A_s, exp_c0, exp_c2 in [
        ("UN (B perp axis)", nematic_matrix(-0.5, 1.0), Fraction(1, 6), Fraction(2, 7)),
        ("D4-BN (B || z)",   nematic_matrix(-1.0, 1.0), Fraction(0, 1), Fraction(5, 21)),
        ("Cyclic",           np.diag([1.0, np.exp(2j*np.pi/3), np.exp(4j*np.pi/3)]), Fraction(1, 3), Fraction(1, 3)),
        ("FM (m_J=+2)",      A_fm * np.sqrt(3.0), Fraction(0, 1), Fraction(5, 21)),
    ]:
        dP_s = d_vector_coupled(A_s, 0.0, K_S2)
        dF_s = d_vector_coupled(A_s, 1.0, K_S2) - dP_s
        c0 = float(np.sum(W_S2 * np.abs(dP_s[:, 2])**2))
        c1 = float(np.sum(W_S2 * 2.0 * (dP_s[:, 2].conj() * dF_s[:, 2]).real))
        c2 = float(np.sum(W_S2 * np.abs(dF_s[:, 2])**2))
        assert abs(c0 - float(exp_c0)) < 1e-13 and abs(c1) < 1e-13 and abs(c2 - float(exp_c2)) < 1e-13
        print(f"  Exact <|d_z|^2> [{nm:16s}] = {exp_c0} + ({exp_c2})*eta_F^2  (verified to <1e-13)")
    print("  [PASS] Suite 4 verified.\n")

# ==============================================================================
# SUITE 5 & 6: EXACT NON-PERTURBATIVE MATSUBARA BdG + FERMI-LIQUID SOLVER
# ==============================================================================
def delta_f_BdG_and_dm(d_vec, T, h):
    d_perp2 = np.abs(d_vec[:, 0])**2 + np.abs(d_vec[:, 1])**2
    d_z2 = np.abs(d_vec[:, 2])**2
    d2 = d_perp2 + d_z2
    avg_d2 = float(np.sum(W_OCT * d2))
    scale = max(2.5, float(np.sqrt(np.max(d2))), abs(h))
    n_mats = int(np.clip(np.ceil(7.0 * scale / (2.0 * np.pi * max(T, 0.03))), 36, 450))
    wn = (2.0 * np.arange(n_mats, dtype=float) + 1.0) * np.pi * T
    r_perp = np.sqrt(wn[:, None]**2 + d_perp2[None, :])
    s = np.sqrt((r_perp + 1j * h)**2 + d_z2[None, :])
    tail_sum_w3 = 1.0 / (8.0 * (n_mats**2) * ((np.pi * T)**3))
    term_f = d2[None, :] / wn[:, None] - 2.0 * (s.real - wn[:, None])
    f_sum = 2.0 * np.pi * T * (np.sum(term_f, axis=0) + 0.25*(d2**2 + 4.0*h**2*d_z2)*tail_sum_w3)
    Delta_f = avg_d2 * np.log(T) + float(np.sum(W_OCT * f_sum))
    term_m = ((r_perp + 1j * h) / s).imag
    m_sum = 2.0 * np.pi * T * (np.sum(term_m, axis=0) + 2.0*h*d_z2*tail_sum_w3)
    return Delta_f, float(np.sum(W_OCT * m_sum))

def solve_sc_h(d_vec, T, h0, G0):
    if abs(h0) < 1e-12:
        df, _ = delta_f_BdG_and_dm(d_vec, T, 0.0)
        return 0.0, df, 0.0
    if abs(G0) < 1e-12:
        df, dm = delta_f_BdG_and_dm(d_vec, T, h0)
        return h0, df, dm
    h = h0 / (1.0 + G0)
    for _ in range(25):
        df, dm = delta_f_BdG_and_dm(d_vec, T, h)
        h_new = (h0 + G0 * dm) / (1.0 + G0)
        if abs(h_new - h) < 1e-8 * (1.0 + abs(h0)):
            h = h_new; df, dm = delta_f_BdG_and_dm(d_vec, T, h); break
        w = 0.5 if G0 < -0.5 else 0.85
        h = (1.0 - w)*h + w*h_new
    else:
        lo, hi = min(h0, h0/(1.0+G0))*0.99, max(h0, h0/(1.0+G0))*1.01
        h = brentq(lambda hv: (1.0+G0)*hv - G0*delta_f_BdG_and_dm(d_vec, T, hv)[1] - h0, lo, hi, xtol=1e-8)
        df, dm = delta_f_BdG_and_dm(d_vec, T, h)
    return h, df - (G0 / (1.0 + G0)) * (dm**2), dm

def eval_fixed_r(r, T, h0, G0, eta_F, D_guess=None):
    A1 = nematic_matrix(r, 1.0)
    dv1 = d_vector_coupled(A1, eta_F, K_OCT) / np.sqrt(1.0 + eta_F**2)
    D_est = 1.76 * np.sqrt(max(1.0 - T**2, 0.01)) if D_guess is None else D_guess
    hi = max(0.3, min(2.6, 1.7*D_est + 0.35))
    res = minimize_scalar(lambda D: 0.0 if D <= 1e-8 else solve_sc_h(D*dv1, T, h0, G0)[1],
                          bounds=(0.0, hi), method='bounded', options={'xatol': 2e-5})
    return float(res.fun), float(res.x)

def best_nematic(T, h0, G0, eta_F, n_grid=9):
    rs = np.linspace(-1.0, -0.5, n_grid)
    vals = [eval_fixed_r(rv, T, h0, G0, eta_F) for rv in rs]
    oms = np.array([v[0] for v in vals])
    imin = int(np.argmin(oms))
    r_lo = rs[max(0, imin - 1)]; r_hi = rs[min(n_grid - 1, imin + 1)]
    res = minimize_scalar(lambda rv: eval_fixed_r(rv, T, h0, G0, eta_F, D_guess=vals[imin][1])[0],
                          bounds=(r_lo, r_hi), method='bounded', options={'xatol': 1e-3})
    om_b, D_b = eval_fixed_r(res.x, T, h0, G0, eta_F, D_guess=vals[imin][1])
    r_b = float(res.x)
    for idx in (0, n_grid - 1):
        if vals[idx][0] < om_b:
            om_b, D_b, r_b = vals[idx][0], vals[idx][1], float(rs[idx])
    return om_b, D_b, r_b

def run_suite_5_and_6(profiles):
    print("=============================================================================")
    print("SUITE 5: Exact MYN20 (1908.07944) CEP Benchmark & Positive G_0 (>0) Behavior")
    print("=============================================================================")
    for G0, T_cep, b_cep in [(-0.70, 0.4895, 0.07906), (-0.40, 0.2857, 0.18438), (0.00, 0.1500, 0.31110)]:
        _, _, r_lo = best_nematic(T_cep, 0.5*np.pi*(0.92*b_cep), G0, 0.0, n_grid=9)
        _, _, r_hi = best_nematic(T_cep, 0.5*np.pi*(1.04*b_cep), G0, 0.0, n_grid=9)
        print(f"  MYN20 CEP (G0={G0:+.1f}, T={T_cep:.4f}, b_cep={b_cep:.5f}): r(0.92*b_cep)={r_lo:.3f}, r(1.04*b_cep)={r_hi:.3f}")
        assert r_lo > -0.90 and r_hi < -0.98

    _, _, r_g84_a = best_nematic(0.20, 0.5*np.pi*0.562, +0.84, 0.0, n_grid=11)
    _, _, r_g84_b = best_nematic(0.20, 0.5*np.pi*0.570, +0.84, 0.0, n_grid=11)
    _, _, r_g84_c = best_nematic(0.20, 0.5*np.pi*0.580, +0.84, 0.0, n_grid=11)
    print(f"  Realistic G0=+0.84 (T=0.20, eta=0): r(0.562)={r_g84_a:.3f} -> r(0.570)={r_g84_b:.3f} -> r(0.580)={r_g84_c:.3f} (2nd-order!)")
    assert -0.90 < r_g84_a < -0.80 and -0.96 < r_g84_b < -0.88 and r_g84_c < -0.98
    print("  [PASS] Suite 5 verified.\n")

    print("=============================================================================")
    print("SUITE 6: Coupled 3P2-3F2 Non-Perturbative (n_b, T, B) Phase Map (G0=+0.84)")
    print("=============================================================================")
    checks_B0 = [
        (0.00, 0.30, "UN"),
        (-0.15, 0.70, "UN"),
        (-0.17, 0.30, "UN"),
        (-0.17, 0.70, "D4"),
        (-0.19, 0.30, "UN"),
        (-0.19, 0.50, "D4"),
        (-0.21, 0.10, "D2"),
        (-0.21, 0.30, "D4"),
        (-0.25, 0.10, "D4"),
        (-0.30, 0.50, "D4"),
    ]
    for eta, T, expected in checks_B0:
        _, _, rb = best_nematic(T, 0.0, +0.84, eta, n_grid=9)
        ph = "UN" if rb > -0.53 else ("D4" if rb < -0.97 else "D2")
        print(f"  B=0 (eta_F={eta:+.2f}, T/Tc={T:.2f}): r_opt={rb:.3f} -> {ph} (expected {expected})")
        assert ph == expected

    B_scale_5e8K = np.pi * (5.0e8 * KB_MEV_PER_K) / (2.0 * ABS_MU_N_MEV_PER_G)
    print(f"\n  Finite-B D2->D4 boundary b_c(T, eta_F) at G0=+0.84 (B_scale @ Tc=5e8 K: b=1 <-> {B_scale_5e8K:.3e} G):")
    bc_prev = 1.0
    for eta in [0.00, -0.10, -0.15, -0.18, -0.25]:
        T_chk = 0.40
        _, _, r0 = best_nematic(T_chk, 0.0, +0.84, eta, n_grid=9)
        if r0 < -0.98:
            bc = 0.0
        else:
            blo, bhi = 0.0, 0.65
            for _ in range(10):
                bm = 0.5 * (blo + bhi)
                _, _, rm = best_nematic(T_chk, 0.5*np.pi*bm, +0.84, eta, n_grid=7)
                if rm < -0.98: bhi = bm
                else: blo = bm
            bc = 0.5 * (blo + bhi)
        B_G = bc * B_scale_5e8K
        print(f"    eta_F={eta:+.2f}, T=0.40Tc: b_c={bc:.4f}  =>  B_c(Tc=5e8K) = {B_G:.2e} G")
        assert bc <= bc_prev + 1e-4
        bc_prev = bc
    assert bc == 0.0

    # Direct BdG-FL evaluation at representative Part-A surviving-core densities (reconciling Request 1!)
    print("\n  Direct BdG-FL B=0 Evaluation at Representative Part-A RPA Surviving-Core Densities (c3=-3.20):")
    for pot, kf_rep, T_lo in [('N3LO', 1.8, 0.15), ('N3LO', 2.2, 0.05), ('N3LO', 2.3, 0.15), ('N3LO', 2.4, 0.15), ('CDBonn', 2.1, 0.15), ('Av18', 1.9, 0.15)]:
        pt = [x for x in profiles[(pot, 'RPA', -3.2)] if abs(x['kF'] - kf_rep) < 1e-6][0]
        _, _, r_loT = best_nematic(T_lo, 0.0, pt['G0'], pt['eta_F'], n_grid=9)
        _, _, r_hiT = best_nematic(0.75, 0.0, pt['G0'], pt['eta_F'], n_grid=9)
        p_lo = "UN" if r_loT > -0.53 else ("D4" if r_loT < -0.97 else "D2")
        p_hi = "UN" if r_hiT > -0.53 else ("D4" if r_hiT < -0.97 else "D2")
        print(f"    {pot:6s} @ {pt['n_n0']:.2f}n0 (Tc={pt['Tc_1e8K']:5.2f}e8K, eta={pt['eta_F']:+.3f}, G0={pt['G0']:.2f}): T={T_lo:.2f}Tc -> {p_lo} (r={r_loT:.3f}), T=0.75Tc -> {p_hi} (r={r_hiT:.3f})")
        if pot == 'N3LO' and kf_rep in (2.3, 2.4):
            assert p_lo == "UN" and p_hi == "D4"  # Thermal D4 -> UN transition upon cooling!
        if pot in ('CDBonn', 'Av18'):
            assert p_lo == "D4" and p_hi == "D4"  # All-T D4-BN under baseline OPE V13!
    print("  [PASS] Suite 6 verified.\n")

# ==============================================================================
# SUITE 7: STRONG-COUPLING SAULS-SERENE BOUND & MAGNETAR PH-ASYMMETRY FM SLIVER
# ==============================================================================
def run_suite_7():
    print("=============================================================================")
    print("SUITE 7: Sauls-Serene Strong-Coupling Bound & Magnetar PH-Asymmetry FM Sliver")
    print("=============================================================================")
    A_un  = np.diag([-0.5, -0.5, 1.0]) / np.sqrt(1.5)
    A_cyc = np.diag([1.0, np.exp(2j*np.pi/3), np.exp(4j*np.pi/3)]) / np.sqrt(3.0)
    v_fm  = np.array([1.0, 1.0j, 0.0]) / np.sqrt(2.0)
    A_fm  = np.outer(v_fm, v_fm)

    for eta, exp_cyc_min in [(0.0, 1.333), (-0.20, 1.410), (-0.30, 1.403)]:
        vals = []
        for A in [A_un, A_cyc, A_fm]:
            d = d_vector_coupled(A, eta, K_S2)
            d2 = np.sum(np.abs(d)**2, axis=-1)
            q2 = np.sum(np.abs(np.cross(d.conj(), d))**2, axis=-1)
            vals.append(float(np.sum(W_S2 * (d2**2 + q2))))
        r_cyc = vals[1] / vals[0]; r_fm = vals[2] / vals[0]
        print(f"  eta_F={eta:+.2f}: I4(Cyc)/I4(Nem) = {r_cyc:.4f},  I4(FM)/I4(Nem) = {r_fm:.4f}")
        assert r_cyc > exp_cyc_min - 0.001

    sf_3He = (-0.70 / (1.0 - 0.70))**2
    sf_NM  = (+0.84 / (1.0 + 0.84))**2
    supp_ratio = sf_3He / sf_NM
    Tc_over_EF = (5.0e8 * KB_MEV_PER_K) / 80.0
    d_beta_NM = 0.25 * (Tc_over_EF / 2.5e-3) * (sf_NM / sf_3He)
    print(f"  Spin-fluctuation factor: 3He={sf_3He:.3f} vs NM(G0=+0.84)={sf_NM:.4f} (ratio={supp_ratio:.1f}x smaller!)")
    print(f"  Scaled strong-coupling |Delta beta_SC / beta_0| <= {d_beta_NM:.4f} << 0.40 (Cyclic excluded at B=0!)")
    assert supp_ratio > 25.0 and d_beta_NM < 0.01

    print("  Magnetar PH-asymmetry FM (m_J=+2) sliver near Tc (Tc=5e8K, EF*=80MeV, lam=0.14, G0=+0.84):")
    for B in [1e15, 1e16, 1e17]:
        h_eff = ABS_MU_N_MEV_PER_G * B / 1.84
        dTc_Tc = (1.0 / 0.14) * (h_eff / (2.0 * 80.0))
        print(f"    B = {B:.0e} G: h_eff = {h_eff:.3e} MeV -> FM sliver delta_Tc/Tc = {dTc_Tc:.3e}")
    assert abs((1.0/0.14)*(ABS_MU_N_MEV_PER_G*1e16/1.84)/(160.0) - 1.463e-3) < 1e-4
    print("  [PASS] Suite 7 verified.\n")

if __name__ == "__main__":
    run_suite_1()
    r3_32, r3_48, profiles = run_suite_2()
    run_suite_3(r3_32)
    run_suite_4()
    run_suite_5_and_6(profiles)
    run_suite_7()
    elapsed = time.perf_counter() - T_START
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
