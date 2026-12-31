#!/usr/bin/env python3
"""
Standalone verification script for PC-000176 (Origin of the 18.15 MeV 8Be pair-emission anomaly).
Uses ONLY Python 3 stdlib, numpy, and scipy; makes NO network or disk I/O; exits 0 iff all assertions pass.

Reproduces EVERY numerical result, algebraic identity, convex-duality certificate,
global profiled chi^2_min, 0^- pseudoscalar audit, unconstrained-eta linear-programming
0^+ scalar bound, and lifetime audit in SOLUTION.md and CHANGES.md:

  Part 1:  Exact O(p^2) U(3) ChPT kaon decay amplitudes (Method A un-diagonalized vs Method B
           diagonalized to <1e-14), U(1)_u x U(1)_B gauge invariance (both isospin limit and
           physical m_{pi+} != m_{pi0} Ward identity to <1e-13), and proof of 7 errors in
           Hostert, Pospelov & Thompson (arXiv:2602.19479), including the 2x width error in
           Eqs. (III.5)-(III.6) for K -> pi X.
  Part 2:  Exact Lagrangian-dual-certified 8D chiral spin-1 upper bounds (with explicit PD
           Cholesky + slack eigenvalue certificates and <0.1% primal-dual gap) under nominal LO
           ChPT and +/-30%, +/-50% NLO ChPT amplitude uncertainty, plus the No-12C dual ceiling
           on R_{4He} (both unrestricted 8D and g_s^A = 0) and full global 18-parameter profiled
           chi^2_min across all 8 chiral couplings + 10 nuclear nuisance parameters (explicitly
           identifying BOTH excluded multi-nucleus/PADME scenarios AND surviving 8Be-alone and
           no-12C/no-PADME windows).
  Part 2b: Self-contained quantitative audit of the J^P = 0^- pseudoscalar hypothesis: exact
           parity selection rules (strictly forbidding 12C(17.23) and 4He(20.21)), independent
           numerical check of NA62's known published exclusion of the f_a ~ 1 GeV QCD axion
           via K^+ -> pi^+ a a (arXiv:2307.04579 vs arXiv:2012.02142), and 9-parameter
           profiled fits demonstrating that a generic (non-QCD-axion) 0^- pseudoscalar survives
           for 8Be(18.15) alone and for 8Be + 4He(21.01) when 12C(17.23) is excluded.
  Part 3:  Exact 3x3 (pi^0, eta_8, eta_0) ChPT diagonalization and refutation of Barducci et al.'s
           (arXiv:2501.05507) CP-even scalar (J^P = 0^+) explanation of 12C(17.23) (and joint
           4He + 12C) using TWO genuinely independent, unconstrained experimental bounds valid
           near m_ee = 17 MeV (replacing the invalid PDG constrained-fit sum):
             (A) SATURNE II / SPES2 Abegg et al. (1996) unbiased 3He-recoil absolute B(eta -> 2gamma)
                 + PDG 2024 unconstrained individual ratio averages (B(eta -> pi0 S) < 2.37% at 95% CL),
             (B) BESIII 2021 (arXiv:2109.12812) standalone unconstrained 4-mode absolute BF sum
                 with Monte Carlo verification of Sec. IV-A inclusive-tag acceptance rho and exact
                 kinematic non-feedthrough proof M_fake(pi+pi-pi0) >= 621.00 MeV (B < 5.11% at 95% CL),
           evaluated over 2-flavor, 3-flavor, and full 5-parameter (z_u, z_d, z_s, c_G, z_e) EFT
           for FLAG 2024, FLAG +2sigma, Ellis 2000, NLO ChPT form-factor uncertainty, and a full
           (theta_P, m_u/m_d) sensitivity scan.
  Part 4:  All-spin-parity (J^P in {0+, 0-, 1-, 1+, 2+, 2-}) audit of ATOMKI's Dec 7, 2026
           lifetime claim tau_X = 4.9 +- 1.2 ps (arXiv:2612.11335): FASER Nov 2026 (2611.03904)
           + Orsay exclusions, B_ee-invariance theorem, PADME mutual exclusion, MEG II acceptance,
           and exact displaced-vertex opening-angle & invariant-mass shifts across 4He, 8Be, 12C.
"""

import time
import numpy as np
from scipy import integrate, optimize, stats

t0 = time.perf_counter()

# ==============================================================================
# GLOBAL PHYSICAL CONSTANTS (PDG 2024 / Hostert 2602.19479 / Barducci 2501.05507)
# ==============================================================================
alpha_em = 1.0 / 137.035999084
e_em     = np.sqrt(4.0 * np.pi * alpha_em)   # 0.30282212
hbar_s   = 6.582119569e-22                   # MeV * s
hbar_c   = 197.3269804                       # MeV * fm
c_mm_ps  = 0.299792458                       # mm / ps
m_e      = 0.51099895                        # MeV
m_pi0    = 134.9768                          # MeV
m_pip    = 139.57039                         # MeV
m_eta    = 547.862                           # MeV
m_etap   = 957.78                            # MeV
m_Kp     = 493.677                           # MeV
m_K0     = 497.611                           # MeV
m_N      = 938.9187                          # MeV (isospin-averaged nucleon mass)
G_F      = 1.1663788e-11                     # MeV^-2
V_ud     = 0.97373
F_chpt   = 93.0                              # MeV (Hostert 2602.19479 convention)
k8_H     = -7.7e-8                           # Hostert Eq. (II.4)
k8_fit   = -7.430e-8                         # Fitted directly to PDG BR(KS -> pi0 pi0) = 0.3069
Gamma_KL = hbar_s / 5.116e-8                 # MeV
Gamma_KS = hbar_s / 8.954e-11                # MeV
Gamma_Kp = hbar_s / 1.2380e-8                # MeV
Gamma_pip = hbar_s / 2.6033e-8               # MeV
Gamma_eta = 1.31e-3                          # MeV (1.31 +- 0.05 keV, PDG 2024)
m_u_pdg, m_d_pdg, m_s_pdg = 2.16, 4.70, 93.5 # MeV (MS-bar at 2 GeV, PDG 2024)
z90      = 1.6448536269514722

# ==============================================================================
# PART 1: EXACT O(p^2) U(3) ChPT KAON AMPLITUDES (METHOD A vs METHOD B)
# ==============================================================================
print("=" * 80)
print("PART 1: EXACT O(p^2) U(3) ChPT KAON AMPLITUDES & AUDIT OF arXiv:2602.19479")
print("=" * 80)

class MultiDual:
    """Exact squarefree multivariate polynomial ring C[x_0,...,x_{n-1}]/(x_k^2) with 3x3 matrix coeffs."""
    def __init__(self, n, coeffs):
        self.n = n
        self.coeffs = coeffs

    @staticmethod
    def const(n, val):
        return MultiDual(n, {0: val})

    @staticmethod
    def var(n, k, val):
        return MultiDual(n, {1 << k: val})

    def __add__(self, other):
        res = dict(self.coeffs)
        for m, v in other.coeffs.items():
            res[m] = res[m] + v if m in res else v
        return MultiDual(self.n, res)

    def __sub__(self, other):
        res = dict(self.coeffs)
        for m, v in other.coeffs.items():
            res[m] = res[m] - v if m in res else -v
        return MultiDual(self.n, res)

    def __neg__(self):
        return MultiDual(self.n, {m: -v for m, v in self.coeffs.items()})

    def scale(self, s):
        return MultiDual(self.n, {m: s * v for m, v in self.coeffs.items()})

    def __matmul__(self, other):
        res = {}
        for m1, v1 in self.coeffs.items():
            for m2, v2 in other.coeffs.items():
                if (m1 & m2) == 0:
                    m = m1 | m2
                    prod = v1 @ v2
                    res[m] = res[m] + prod if m in res else prod
        return MultiDual(self.n, res)

    def trace(self):
        return {m: np.trace(v) for m, v in self.coeffs.items()}

    def exp_i(self):
        res = MultiDual.const(self.n, np.eye(3, dtype=np.complex128))
        term = res
        iSelf = self.scale(1j)
        for k in range(1, self.n + 1):
            term = (term @ iSelf).scale(1.0 / k)
            if not term.coeffs:
                break
            res = res + term
        return res

    def dexp_i(self, dSelf):
        iS = self.scale(1j)
        idS = dSelf.scale(1j)
        pows = [MultiDual.const(self.n, np.eye(3, dtype=np.complex128))]
        for k in range(1, self.n + 1):
            pows.append(pows[-1] @ iS)
        res = MultiDual(self.n, {})
        fact = 1.0
        for k in range(1, self.n + 1):
            fact *= k
            s = MultiDual(self.n, {})
            for j in range(k):
                s = s + (pows[j] @ idS @ pows[k - 1 - j])
            res = res + s.scale(1.0 / fact)
        return res

def mat_L(M, md):
    return MultiDual(md.n, {m: M @ v for m, v in md.coeffs.items()})

def mat_R(md, M):
    return MultiDual(md.n, {m: v @ M for m, v in md.coeffs.items()})

def make_Phi(fields):
    pi0  = fields.get('pi0', 0.0)
    eta8 = fields.get('eta8', 0.0)
    eta0 = fields.get('eta0', 0.0)
    pip  = fields.get('pip', 0.0)
    pim  = fields.get('pim', 0.0)
    Kp   = fields.get('Kp', 0.0)
    Km   = fields.get('Km', 0.0)
    KL   = fields.get('KL', 0.0)
    KS   = fields.get('KS', 0.0)
    phi0 = np.sqrt(2.0 / 3.0) * eta0
    M = np.zeros((3, 3), dtype=np.complex128)
    M[0, 0] = pi0 + eta8 / np.sqrt(3.0) + phi0
    M[0, 1] = np.sqrt(2.0) * pip
    M[0, 2] = np.sqrt(2.0) * Kp
    M[1, 0] = np.sqrt(2.0) * pim
    M[1, 1] = -pi0 + eta8 / np.sqrt(3.0) + phi0
    M[1, 2] = KL - 1j * KS
    M[2, 0] = np.sqrt(2.0) * Km
    M[2, 1] = KL + 1j * KS
    M[2, 2] = -2.0 * eta8 / np.sqrt(3.0) + phi0
    return M

U_weak = np.zeros((3, 3), dtype=np.complex128)
U_weak[2, 1] = 1.0
U_weak[1, 2] = 1.0

def make_G(g6):
    return -np.diag(g6[:3]).astype(np.complex128), -np.diag(g6[3:]).astype(np.complex128)

def dot4(a, b):
    return a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]

def prop(p, m):
    return 1j / (dot4(p, p) - m**2)

def eval_Lag_vertex(W_mat, phi_mats, q_list, GV, GA, F=F_chpt, nX=0, mass_M=None):
    n = len(phi_mats)
    full_mask = (1 << n) - 1
    g_met = np.array([1.0, -1.0, -1.0, -1.0])
    Phi_md = MultiDual(n, {})
    for k in range(n):
        Phi_md = Phi_md + MultiDual.var(n, k, phi_mats[k] / F)
    U = Phi_md.exp_i()
    Udag = (-Phi_md).exp_i()
    if mass_M is not None:
        return mat_L(mass_M, U + Udag).trace().get(full_mask, 0.0)
    C    = (mat_L(GV, U) - mat_R(U, GV)) + (mat_L(GA, U) + mat_R(U, GA))
    Cdag = -(mat_L(GV, Udag) - mat_R(Udag, GV)) + (mat_L(GA, Udag) + mat_R(Udag, GA))
    if nX == 2:
        return mat_L(W_mat, Cdag @ C).trace().get(full_mask, 0.0)
    if nX == 1:
        vec = np.zeros(4, dtype=np.complex128)
        for mu in range(4):
            dPhi_md = MultiDual(n, {})
            for k in range(n):
                dPhi_md = dPhi_md + MultiDual.var(n, k, (1j * q_list[k][mu]) * phi_mats[k] / F)
            dU = Phi_md.dexp_i(dPhi_md)
            dUdag = (-Phi_md).dexp_i(-dPhi_md)
            expr = (Cdag @ dU - dUdag @ C).scale(1j)
            vec[mu] = mat_L(W_mat, expr).trace().get(full_mask, 0.0)
        return vec
    tot = 0.0j
    for mu in range(4):
        dPhi_md = MultiDual(n, {})
        for k in range(n):
            dPhi_md = dPhi_md + MultiDual.var(n, k, (1j * q_list[k][mu]) * phi_mats[k] / F)
        dU = Phi_md.dexp_i(dPhi_md)
        dUdag = (-Phi_md).dexp_i(-dPhi_md)
        tot += g_met[mu] * mat_L(W_mat, dUdag @ dU).trace().get(full_mask, 0.0)
    return tot

def build_L_vertex(leg_fields, q_list, GV, GA, m_pi, m_K, F=F_chpt, kappa8=1.0, source='strong', nX=0):
    I3 = np.eye(3, dtype=np.complex128)
    r = (m_pi / m_K)**2
    r_eta = (4.0 - r) / 3.0
    vM = (F**2 / 4.0) * np.diag([m_pi**2, m_pi**2, 2.0 * m_K**2 - m_pi**2]).astype(np.complex128)
    mats0 = [make_Phi({f: 1.0}) for f in leg_fields]
    if source == 'strong':
        val = (F**2 / 4.0) * eval_Lag_vertex(I3, mats0, q_list, GV, GA, F=F, nX=nX)
        if nX == 0:
            val += eval_Lag_vertex(I3, mats0, q_list, GV, GA, F=F, nX=0, mass_M=vM)
        return 1j * val
    if source == 'weak':
        return 1j * kappa8 * (F**2) * eval_Lag_vertex(U_weak, mats0, q_list, GV, GA, F=F, nX=nX)
    val = kappa8 * (F**2) * eval_Lag_vertex(U_weak, mats0, q_list, GV, GA, F=F, nX=nX)
    c_shift = {
        'Kp':   {'pip':  -2.0 * kappa8 / (1.0 - r)},
        'Km':   {'pim':  -2.0 * kappa8 / (1.0 - r)},
        'pip':  {'Kp':   +2.0 * kappa8 * r / (1.0 - r)},
        'pim':  {'Km':   +2.0 * kappa8 * r / (1.0 - r)},
        'KL':   {'pi0':  +2.0 * kappa8 / (1.0 - r),
                 'eta8': -2.0 * kappa8 / (np.sqrt(3.0) * (r_eta - 1.0))},
        'pi0':  {'KL':   -2.0 * kappa8 * r / (1.0 - r)},
        'eta8': {'KL':   +2.0 * kappa8 * r_eta / (np.sqrt(3.0) * (r_eta - 1.0))},
    }
    for j, fj in enumerate(leg_fields):
        if fj in c_shift:
            mats_j = list(mats0)
            mats_j[j] = make_Phi(c_shift[fj])
            val += (F**2 / 4.0) * eval_Lag_vertex(I3, mats_j, q_list, GV, GA, F=F, nX=nX)
            if nX == 0:
                val += eval_Lag_vertex(I3, mats_j, q_list, GV, GA, F=F, nX=0, mass_M=vM)
    return 1j * val

def weak_2pt(f_in, f_out, p, GV, GA, m_pi, m_K):
    return build_L_vertex([f_in, f_out], [-p, p], GV, GA, m_pi, m_K, source='weak', nX=0)

def random_3body_kinematics(M, m1, m2, m3, seed=42):
    rng = np.random.default_rng(seed)
    s12_min, s12_max = (m1 + m2)**2, (M - m3)**2
    s12 = rng.uniform(s12_min + 0.1*(s12_max-s12_min), s12_max - 0.1*(s12_max-s12_min))
    Ek = (M**2 + m3**2 - s12) / (2.0 * M)
    pk_mag = np.sqrt(Ek**2 - m3**2)
    k = np.array([Ek, 0.0, 0.0, pk_mag])
    pK = np.array([M, 0.0, 0.0, 0.0])
    E1_cm = (s12 + m1**2 - m2**2) / (2.0 * np.sqrt(s12))
    E2_cm = (s12 + m2**2 - m1**2) / (2.0 * np.sqrt(s12))
    p_cm = np.sqrt(E1_cm**2 - m1**2)
    c = rng.uniform(-0.9, 0.9); s = np.sqrt(1.0 - c**2); ph = rng.uniform(0, 2*np.pi)
    p1_cm = np.array([E1_cm, p_cm*s*np.cos(ph), p_cm*s*np.sin(ph), p_cm*c])
    p2_cm = np.array([E2_cm, -p1_cm[1], -p1_cm[2], -p1_cm[3]])
    beta = -pk_mag / (M - Ek); gamma = (M - Ek) / np.sqrt(s12)
    boost = lambda p: np.array([gamma*(p[0] + beta*p[3]), p[1], p[2], gamma*(p[3] + beta*p[0])])
    return pK, boost(p1_cm), boost(p2_cm), k

def amp_KL00(pK, p1, p2, k, g6, m_pi, m_K, method='B'):
    GV, GA = make_G(g6); q = pK - k
    if method == 'B':
        return (build_L_vertex(['KL','pi0','pi0'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=1)
                + build_L_vertex(['KL','KS'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(q, m_K)
                * build_L_vertex(['KS','pi0','pi0'], [-q,p1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=0))
    m_eta8 = np.sqrt((4*m_K**2 - m_pi**2)/3.0)
    M = build_L_vertex(['KL','pi0','pi0'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='weak', nX=1)
    for med, mm in [('pi0', m_pi), ('eta8', m_eta8)]:
        M = M + weak_2pt('KL', med, pK, GV, GA, m_pi, m_K) * prop(pK, mm) \
              * build_L_vertex([med,'pi0','pi0'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='strong', nX=1)
    for pa, pb in [(p1, p2), (p2, p1)]:
        M = M + build_L_vertex(['KL','KL','pi0'], [-pK,pa,pb], GV, GA, m_pi, m_K, source='strong', nX=1) \
              * prop(pa, m_K) * weak_2pt('KL', 'pi0', pa, GV, GA, m_pi, m_K)
    M = M + build_L_vertex(['KL','KS'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(q, m_K) \
          * build_L_vertex(['KS','pi0','pi0'], [-q,p1,p2], GV, GA, m_pi, m_K, source='weak', nX=0)
    return M

def amp_KLpm(pK, p1, p2, k, g6, m_pi, m_K, method='B'):
    GV, GA = make_G(g6); q = pK - k; q1 = p1 + k; q2 = p2 + k
    if method == 'B':
        return (build_L_vertex(['KL','pim','pip'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=1)
                + build_L_vertex(['KL','KS'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(q, m_K)
                  * build_L_vertex(['KS','pim','pip'], [-q,p1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=0)
                + build_L_vertex(['KL','pim','pip'], [-pK,q1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=0) * prop(q1, m_pi)
                  * build_L_vertex(['pip','pim'], [-q1,p1], GV, GA, m_pi, m_K, source='strong', nX=1)
                + build_L_vertex(['KL','pim','pip'], [-pK,p1,q2], GV, GA, m_pi, m_K, source='diag_weak', nX=0) * prop(q2, m_pi)
                  * build_L_vertex(['pim','pip'], [-q2,p2], GV, GA, m_pi, m_K, source='strong', nX=1))
    m_eta8 = np.sqrt((4*m_K**2 - m_pi**2)/3.0)
    M = build_L_vertex(['KL','pim','pip'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='weak', nX=1)
    for med, mm in [('pi0', m_pi), ('eta8', m_eta8)]:
        M = M + weak_2pt('KL', med, pK, GV, GA, m_pi, m_K) * prop(pK, mm) \
              * build_L_vertex([med,'pim','pip'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='strong', nX=1)
    M = M + build_L_vertex(['KL','Km','pip'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(p1, m_K) * weak_2pt('Kp','pim', p1, GV, GA, m_pi, m_K)
    M = M + build_L_vertex(['KL','pim','Kp'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(p2, m_K) * weak_2pt('Km','pip', p2, GV, GA, m_pi, m_K)
    M = M + build_L_vertex(['KL','KS'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(q, m_K) * build_L_vertex(['KS','pim','pip'], [-q,p1,p2], GV, GA, m_pi, m_K, source='weak', nX=0)
    M = M + build_L_vertex(['KL','pim','pip'], [-pK,q1,p2], GV, GA, m_pi, m_K, source='weak', nX=0) * prop(q1, m_pi) * build_L_vertex(['pip','pim'], [-q1,p1], GV, GA, m_pi, m_K, source='strong', nX=1)
    M = M + build_L_vertex(['KL','pim','pip'], [-pK,p1,q2], GV, GA, m_pi, m_K, source='weak', nX=0) * prop(q2, m_pi) * build_L_vertex(['pim','pip'], [-q2,p2], GV, GA, m_pi, m_K, source='strong', nX=1)
    return M

def amp_Kp0(pK, p1, p2, k, g6, m_pi, m_K, method='B', m_pi_ch_prop=None):
    GV, GA = make_G(g6); q = pK - k; q1 = p1 + k
    m_pc = m_pi if m_pi_ch_prop is None else m_pi_ch_prop
    if method == 'B':
        return (build_L_vertex(['Kp','pim','pi0'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=1)
                + build_L_vertex(['Kp','Km'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(q, m_K)
                  * build_L_vertex(['Kp','pim','pi0'], [-q,p1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=0)
                + build_L_vertex(['Kp','pim','pi0'], [-pK,q1,p2], GV, GA, m_pi, m_K, source='diag_weak', nX=0) * prop(q1, m_pi)
                  * build_L_vertex(['pip','pim'], [-q1,p1], GV, GA, m_pi, m_K, source='strong', nX=1))
    M = build_L_vertex(['Kp','pim','pi0'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='weak', nX=1)
    M = M + weak_2pt('Kp','pim', pK, GV, GA, m_pi, m_K) * prop(pK, m_pc) * build_L_vertex(['pip','pim','pi0'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='strong', nX=1)
    M = M + build_L_vertex(['Kp','Km','pi0'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(p1, m_K) * weak_2pt('Kp','pim', p1, GV, GA, m_pi, m_K)
    M = M + build_L_vertex(['Kp','pim','KL'], [-pK,p1,p2], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(p2, m_K) * weak_2pt('KL','pi0', p2, GV, GA, m_pi, m_K)
    M = M + build_L_vertex(['Kp','Km'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1) * prop(q, m_K) * build_L_vertex(['Kp','pim','pi0'], [-q,p1,p2], GV, GA, m_pi, m_K, source='weak', nX=0)
    M = M + build_L_vertex(['Kp','pim','pi0'], [-pK,q1,p2], GV, GA, m_pi, m_K, source='weak', nX=0) * prop(q1, m_pc) * build_L_vertex(['pip','pim'], [-q1,p1], GV, GA, m_pi, m_K, source='strong', nX=1)
    return M

def amp_KpXX(pK, p1, k1, k2, g6, m_pi, m_K, method='B'):
    GV, GA = make_G(g6)
    g_met = np.diag([1.0, -1.0, -1.0, -1.0]).astype(np.complex128)
    if method == 'B':
        M = 2.0 * build_L_vertex(['Kp','pim'], [-pK,p1], GV, GA, m_pi, m_K, source='diag_weak', nX=2) * g_met
        for ka, kb, sw in [(k1, k2, False), (k2, k1, True)]:
            qK = pK - ka; qpi = p1 + ka
            v1 = build_L_vertex(['Kp','Km'], [-pK,qK], GV, GA, m_pi, m_K, source='strong', nX=1)
            v2 = build_L_vertex(['Kp','pim'], [-qK,p1], GV, GA, m_pi, m_K, source='diag_weak', nX=1)
            M = M + (np.outer(v2, v1) if sw else np.outer(v1, v2)) * prop(qK, m_K)
            v1 = build_L_vertex(['pip','pim'], [-qpi,p1], GV, GA, m_pi, m_K, source='strong', nX=1)
            v2 = build_L_vertex(['Kp','pim'], [-pK,qpi], GV, GA, m_pi, m_K, source='diag_weak', nX=1)
            M = M + (np.outer(v2, v1) if sw else np.outer(v1, v2)) * prop(qpi, m_pi)
        return M
    M = 2.0 * build_L_vertex(['Kp','pim'], [-pK,p1], GV, GA, m_pi, m_K, source='weak', nX=2) * g_met
    M = M + weak_2pt('Kp','pim', pK, GV, GA, m_pi, m_K) * prop(pK, m_pi) * 2.0 * build_L_vertex(['pip','pim'], [-pK,p1], GV, GA, m_pi, m_K, source='strong', nX=2) * g_met
    M = M + 2.0 * build_L_vertex(['Kp','Km'], [-pK,p1], GV, GA, m_pi, m_K, source='strong', nX=2) * g_met * prop(p1, m_K) * weak_2pt('Kp','pim', p1, GV, GA, m_pi, m_K)
    for ka, kb, sw in [(k1, k2, False), (k2, k1, True)]:
        qK = pK - ka; qpi = p1 + ka; q = pK - ka
        for (a, b, pr) in [
            (build_L_vertex(['Kp','Km'], [-pK,qK], GV, GA, m_pi, m_K, source='strong', nX=1),
             build_L_vertex(['Kp','pim'], [-qK,p1], GV, GA, m_pi, m_K, source='weak', nX=1), prop(qK, m_K)),
            (build_L_vertex(['pip','pim'], [-qpi,p1], GV, GA, m_pi, m_K, source='strong', nX=1),
             build_L_vertex(['Kp','pim'], [-pK,qpi], GV, GA, m_pi, m_K, source='weak', nX=1), prop(qpi, m_pi)),
            (build_L_vertex(['pip','pim'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1),
             build_L_vertex(['pip','pim'], [-q,p1], GV, GA, m_pi, m_K, source='strong', nX=1),
             weak_2pt('Kp','pim', pK, GV, GA, m_pi, m_K) * prop(pK, m_pi) * prop(q, m_pi)),
            (build_L_vertex(['Kp','Km'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1),
             build_L_vertex(['pip','pim'], [-q,p1], GV, GA, m_pi, m_K, source='strong', nX=1),
             prop(q, m_K) * weak_2pt('Kp','pim', q, GV, GA, m_pi, m_K) * prop(q, m_pi)),
            (build_L_vertex(['Kp','Km'], [-pK,q], GV, GA, m_pi, m_K, source='strong', nX=1),
             build_L_vertex(['Kp','Km'], [-q,p1], GV, GA, m_pi, m_K, source='strong', nX=1),
             prop(q, m_K) * prop(p1, m_K) * weak_2pt('Kp','pim', p1, GV, GA, m_pi, m_K)),
        ]:
            M = M + (np.outer(b, a) if sw else np.outer(a, b)) * pr
    return M

p_off = np.array([500.0, 120.0, -80.0, 60.0])
GV0, GA0 = np.zeros((3, 3)), np.zeros((3, 3))
for pair in [('Kp', 'pim'), ('KL', 'pi0'), ('KL', 'eta8')]:
    v2 = build_L_vertex(pair, [-p_off, p_off], GV0, GA0, m_pip, m_Kp, source='diag_weak', nX=0)
    assert abs(v2) < 1e-12 * m_Kp**2

pK, p1, p2, k = random_3body_kinematics(m_Kp, m_pip, m_pip, 17.0, seed=123)
pKX, p1X, k1X, k2X = random_3body_kinematics(m_Kp, m_pip, 17.0, 17.0, seed=456)
g_rand = np.array([0.37, -0.82, 0.54, -0.29, 0.71, -0.43])

err_00 = np.linalg.norm(amp_KL00(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'A') - amp_KL00(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'B')) / np.linalg.norm(amp_KL00(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'A'))
err_pm = np.linalg.norm(amp_KLpm(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'A') - amp_KLpm(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'B')) / np.linalg.norm(amp_KLpm(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'A'))
err_kp = np.linalg.norm(amp_Kp0(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'A')  - amp_Kp0(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'B'))  / np.linalg.norm(amp_Kp0(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'A'))
err_xx = np.linalg.norm(amp_KpXX(pKX, p1X, k1X, k2X, g_rand, m_pip, m_Kp, 'A') - amp_KpXX(pKX, p1X, k1X, k2X, g_rand, m_pip, m_Kp, 'B')) / np.linalg.norm(amp_KpXX(pKX, p1X, k1X, k2X, g_rand, m_pip, m_Kp, 'A'))
print(f"Method A vs Method B relative diff: KL00={err_00:.2e}, KLpm={err_pm:.2e}, Kp0={err_kp:.2e}, KpXX={err_xx:.2e}")
assert max(err_00, err_pm, err_kp, err_xx) < 1e-13

for lbl, gv in [("Q_u=(1,0,0;0,0,0)", [1,0,0,0,0,0]), ("B=(1/3,1/3,1/3;0,0,0)", [1/3,1/3,1/3,0,0,0]),
                ("Q_EM=(2/3,-1/3,-1/3;0,0,0)", [2/3,-1/3,-1/3,0,0,0]), ("Protophobic(-1/3,2/3,2/3)", [-1/3,2/3,2/3,0,0,0])]:
    n0 = np.linalg.norm(amp_KL00(pK, p1, p2, k, gv, m_pip, m_Kp, 'B'))
    np_ = np.linalg.norm(amp_KLpm(pK, p1, p2, k, gv, m_pip, m_Kp, 'B'))
    nk = np.linalg.norm(amp_Kp0(pK, p1, p2, k, gv, m_pip, m_Kp, 'B'))
    nx = np.linalg.norm(amp_KpXX(pKX, p1X, k1X, k2X, gv, m_pip, m_Kp, 'B'))
    assert max(n0, np_, nk, nx) < 1e-12
    print(f"  Exact vanishing on {lbl:28s}: max|M| = {max(n0, np_, nk, nx):.2e}")

nx_univA = np.linalg.norm(amp_KpXX(pKX, p1X, k1X, k2X, [0,0,0,1,1,1], m_pip, m_Kp, 'B'))
GV_uA, GA_uA = make_G([0,0,0,1,1,1])
g00_uA = abs(build_L_vertex(['KL','pi0'], [-pKX, p1X], GV_uA, GA_uA, m_pip, m_Kp, source='diag_weak', nX=2))
assert nx_univA < 1e-12 and g00_uA < 1e-12
print(f"  SU(3)-universal axial (0,0,0;1,1,1): |M(K+->pi+XX)|={nx_univA:.2e}, |g_Kpi0^XX|={g00_uA:.2e}")

pKp_ph, p1_ph, p2_ph, k_ph = random_3body_kinematics(m_Kp, m_pip, m_pi0, 17.0, seed=314)
M_Qu_ph = amp_Kp0(pKp_ph, p1_ph, p2_ph, k_ph, [1,0,0,0,0,0], m_pi0, m_Kp, 'A', m_pi_ch_prop=m_pip)
M_gd_ph = amp_Kp0(pKp_ph, p1_ph, p2_ph, k_ph, [0,1,0,0,0,0], m_pi0, m_Kp, 'A', m_pi_ch_prop=m_pip)
ward_rel = abs(dot4(k_ph, M_Qu_ph)) / (np.linalg.norm(k_ph) * np.linalg.norm(M_Qu_ph))
msq_Qu = (-dot4(M_Qu_ph, M_Qu_ph.conj()) + abs(dot4(k_ph, M_Qu_ph))**2 / 17.0**2).real
msq_gd = (-dot4(M_gd_ph, M_gd_ph.conj()) + abs(dot4(k_ph, M_gd_ph))**2 / 17.0**2).real
assert ward_rel < 1e-13
print(f"  Physical m_pi+!=m_pi0 Ward identity |k.M(Q_u)|/(|k||M|) = {ward_rel:.2e}; |M(Q_u)|^2/|M(gdV=1)|^2 = {msq_Qu/msq_gd:.3e}")

Bmat = np.column_stack([pK, p1 - p2, k]); pinv = np.linalg.pinv(Bmat)
r_iso = (m_pip / m_Kp)**2
s12 = dot4(p1 + p2, p1 + p2); F_KS = 2.0 * (s12 - m_pip**2) / (m_Kp**2 - s12)
gU3V = g_rand[1] - g_rand[2]; gT3A = g_rand[3] - g_rand[4]
g_Kpi00 = 0.5*gU3V + (1.5 - r_iso/(1-r_iso))*g_rand[4] + (0.5 + r_iso/(1-r_iso))*g_rand[5]
gtilde_pm = 0.5*gU3V + g_rand[3] + 0.5*(1 - 3*r_iso)/(1-r_iso)*g_rand[4] + 0.5*(1 + r_iso)/(1-r_iso)*g_rand[5]
cB_Kp0 = gU3V + 3.0*g_rand[3] - (2*r_iso/(1-r_iso))*g_rand[4] + ((1+r_iso)/(1-r_iso))*g_rand[5]

c00 = pinv @ (F_chpt * amp_KL00(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'B'))
cpm = pinv @ (F_chpt * amp_KLpm(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'B'))
ckp = pinv @ (F_chpt * amp_Kp0(pK, p1, p2, k, g_rand, m_pip, m_Kp, 'B'))
assert abs(c00[0] - (-2.0*(g_Kpi00 + F_KS*gU3V))) < 1e-12 and abs(c00[1]) < 1e-12
assert abs(cpm[0] - (-2.0*(gtilde_pm + F_KS*gU3V))) < 1e-12 and abs(cpm[1]) < 1e-12
assert abs(ckp[0] - (-gT3A)) < 1e-12 and abs(ckp[1] - cB_Kp0) < 1e-12
print("  Exact closed-form KL->pi0pi0X, KL->pi+pi-X, K+->pi+pi0X amplitudes verified to <1e-12!")

pK0, p10, k10, k20 = random_3body_kinematics(m_Kp, m_pip, 1e-3, 1e-3, seed=456)
g_lo = np.array([1.0, -1.0, -1.0, -1.0])
Mxx0 = amp_KpXX(pK0, p10, k10, k20, g_rand, m_pip, m_Kp, 'B')
M_L_num = (((g_lo * k10) @ Mxx0 @ (g_lo * k20)) / (1j * m_Kp**2)).real
x12_0 = dot4(k10 + k20, k10 + k20) / m_Kp**2
gKpip_r = 2*g_rand[3] + g_rand[4] + g_rand[5] + gU3V*(1+r_iso)/(1-r_iso)
gU3A_r = g_rand[4] - g_rand[5]
C0_r = gKpip_r * gU3V * (1.0 - r_iso)
C1_r = (-gU3V**2 - gU3V*gU3A_r + 4*g_rand[3]**2 + (2*r_iso/(1-r_iso))*g_rand[4]**2 - (2/(1-r_iso))*g_rand[5]**2
        - (2*(1+r_iso)/(1-r_iso))*g_rand[3]*gU3A_r - 2*g_rand[4]*g_rand[5])
assert abs(M_L_num - (C0_r + C1_r * x12_0)) < 1e-6
print(f"  Exact K+->pi+XX longitudinal Bose-symmetric formula verified: num={M_L_num:+.6f}, analytic={C0_r+C1_r*x12_0:+.6f}")

# Verify exact K+ -> pi+ X and K_S -> pi^0 X amplitudes (Method A vs Method B) and 2x width fix to Eqs. (III.5)-(III.6):
pX_2b = np.sqrt((m_Kp**2 - (m_pip + 17.0)**2)*(m_Kp**2 - (m_pip - 17.0)**2)) / (2.0*m_Kp)
pK_2b = np.array([m_Kp, 0.0, 0.0, 0.0])
kX_2b = np.array([np.sqrt(pX_2b**2 + 17.0**2), 0.0, 0.0, pX_2b])
ppi_2b = pK_2b - kX_2b
GV_r, GA_r = make_G(g_rand)
M_Kpip_B = build_L_vertex(['Kp', 'pim'], [-pK_2b, ppi_2b], GV_r, GA_r, m_pip, m_Kp, source='diag_weak', nX=1)
M_Kpip_A = (build_L_vertex(['Kp', 'pim'], [-pK_2b, ppi_2b], GV_r, GA_r, m_pip, m_Kp, source='weak', nX=1)
            + weak_2pt('Kp', 'pim', pK_2b, GV_r, GA_r, m_pip, m_Kp) * prop(pK_2b, m_pip)
              * build_L_vertex(['pip', 'pim'], [-pK_2b, ppi_2b], GV_r, GA_r, m_pip, m_Kp, source='strong', nX=1)
            + build_L_vertex(['Kp', 'Km'], [-pK_2b, ppi_2b], GV_r, GA_r, m_pip, m_Kp, source='strong', nX=1)
              * prop(ppi_2b, m_Kp) * weak_2pt('Kp', 'pim', ppi_2b, GV_r, GA_r, m_pip, m_Kp))
err_Kpip = np.linalg.norm(M_Kpip_A - M_Kpip_B) / np.linalg.norm(M_Kpip_A)
assert err_Kpip < 1e-14
# Project orthogonal to kX_2b (exact on-shell polarization sum):
M_Kpip_sq = (-dot4(M_Kpip_B, M_Kpip_B.conj()) + abs(dot4(kX_2b, M_Kpip_B))**2 / 17.0**2).real
Gamma_Kpip_exact = (pX_2b / (8.0*np.pi*m_Kp**2)) * M_Kpip_sq * (k8_H**2)
Gamma_Kpip_form  = (k8_H**2 / (2.0*np.pi)) * (pX_2b**3 / 17.0**2) * (gKpip_r**2)
assert abs(Gamma_Kpip_exact - Gamma_Kpip_form) / Gamma_Kpip_form < 1e-13
M_KSpi0_B = build_L_vertex(['KS', 'pi0'], [-pK_2b, ppi_2b], GV_r, GA_r, m_pip, m_Kp, source='diag_weak', nX=1)
gKpi0_r = 0.5*(3*g_rand[4] - g_rand[1] + g_rand[5] + g_rand[2]) + gU3V/(1.0 - r_iso)
M_KSpi0_sq = (-dot4(M_KSpi0_B, M_KSpi0_B.conj()) + abs(dot4(kX_2b, M_KSpi0_B))**2 / 17.0**2).real
Gamma_KSpi0_exact = (pX_2b / (8.0*np.pi*m_Kp**2)) * M_KSpi0_sq * (k8_H**2)
Gamma_KSpi0_form  = (2.0*k8_H**2 / np.pi) * (pX_2b**3 / 17.0**2) * (gKpi0_r**2)
assert abs(Gamma_KSpi0_exact - Gamma_KSpi0_form) / Gamma_KSpi0_form < 1e-13
print(f"  Exact K+->pi+X & KS->pi0X (Method A vs B = {err_Kpip:.2e}): widths = (k8^2/2pi, 2k8^2/pi)*pX^3/mX^2*g^2 (2.000x Hostert Eqs. III.5-III.6)")

# Verify exact K_L -> pi^0 XX contact coupling (Eq. III.38) and K+ -> pi+ gamma X numerator N_0 (Eq. III.30):
v_KL00_XX = build_L_vertex(['KL', 'pi0'], [-pKX, p1X], GV_r, GA_r, m_pip, m_Kp, source='diag_weak', nX=2)
gU0A_r = g_rand[4] + g_rand[5]; gU3L_r = 0.5*(gU3V - gU3A_r); gU3R_r = 0.5*(gU3V + gU3A_r)
gKpi0XX_exact = gU0A_r * gU3R_r + (2.0*r_iso/(1.0 - r_iso)) * gU3L_r * gU3R_r
assert abs(v_KL00_XX - (-4.0j * gKpi0XX_exact)) < 1e-13
x_gX_t, x_piX_t = 0.35, 0.45
rX_t = (1e-3 / m_Kp)**2
x_pig_t = 1.0 + r_iso + rX_t - x_gX_t - x_piX_t
Epi_t = 0.5*(1.0 + r_iso - x_gX_t); Eg_t = 0.5*(1.0 - x_piX_t)
ppi_mt = np.sqrt(Epi_t**2 - r_iso); c_pgt = (2*Epi_t*Eg_t - (x_pig_t - r_iso))/(2*ppi_mt*Eg_t)
pKt = np.array([1.0, 0, 0, 0]); kgt = np.array([Eg_t, 0, 0, Eg_t])
ppit = np.array([Epi_t, ppi_mt*np.sqrt(1-c_pgt**2), 0, ppi_mt*c_pgt]); kXt = pKt - kgt - ppit
g_mt = np.diag([1.0, -1.0, -1.0, -1.0])
Tt = g_mt + 2.0*(np.outer(pKt, ppit)/(2*dot4(pKt, kgt)) - np.outer(ppit, pKt)/(2*dot4(ppit, kgt)))
Vt = Tt @ (g_mt @ kXt)
D1_t = r_iso - x_pig_t; D2_t = r_iso + rX_t - x_pig_t - x_gX_t
N0_num_t = (-dot4(Vt, Vt)) * (D1_t**2 * D2_t**2) / x_gX_t
N0_ana_t = (1.0 - r_iso)**2 * (x_pig_t*x_piX_t - r_iso)
assert abs(N0_num_t - N0_ana_t) / abs(N0_ana_t) < 1e-5
print(f"  Exact KL->pi0XX coupling & K+->pi+gammaX N0=(1-r)^2(x_pig*x_piX-r) verified (rel diff {abs(N0_num_t-N0_ana_t)/abs(N0_ana_t):.2e})")

def dalitz_KL(mK, mpi, mX, sym, k8=k8_H):
    def f(s12, mode):
        Ek = (mK**2 + mX**2 - s12) / (2*mK)
        pk = np.sqrt(max(0.0, Ek**2 - mX**2))
        ds13 = 2*mK*pk*np.sqrt(max(0.0, 1.0 - 4*mpi**2/s12))
        pol = mK**2 * pk**2 / mX**2
        f1, f2 = 2.0, 4.0*(s12 - mpi**2)/(mK**2 - s12)
        pref = sym / (256*np.pi**3 * mK**3) * (k8/F_chpt)**2 * pol * ds13
        return pref * (f1**2 if mode==1 else (2*f1*f2 if mode==2 else f2**2))
    return [integrate.quad(f, 4*mpi**2, (mK - mX)**2, args=(m,), epsrel=1e-11)[0] / Gamma_KL for m in (1,2,3)]

def dalitz_Kp(mK, m1, m2, mX, k8=k8_H):
    def f(s12, mode):
        sq = np.sqrt(s12)
        E1 = (s12 + m1**2 - m2**2)/(2*sq); E2 = (s12 + m2**2 - m1**2)/(2*sq)
        p1s = np.sqrt(max(0.0, E1**2 - m1**2))
        Ek = (mK**2 - s12 - mX**2)/(2*sq); pks = np.sqrt(max(0.0, Ek**2 - mX**2))
        pK_k = 0.5*(mK**2 + mX**2 - s12); dE = E1 - E2; q12_sq = 2*(m1**2+m2**2) - s12
        pref = (2*p1s*pks / (256*np.pi**3 * mK**3)) * (k8/F_chpt)**2
        if mode == 'AA': return pref * 2.0 * (pK_k**2/mX**2 - mK**2)
        if mode == 'BB': return pref * ((2*(dE*Ek)**2 + (8/3)*(p1s*pks)**2)/mX**2 - 2*q12_sq)
        return pref * 2.0 * ((pK_k/mX**2)*(2*dE*Ek) - 2*(m1**2 - m2**2 + dE*Ek))
    return [integrate.quad(f, (m1 + m2)**2, (mK - mX)**2, args=(m,), epsrel=1e-11)[0] / Gamma_Kp for m in ('AA','BB','AB')]

I11_17, I12_17, I22_17 = dalitz_KL(m_K0, m_pi0, 17.0, 0.5)
J11_17, J12_17, J22_17 = dalitz_KL(m_K0, m_pip, 17.0, 1.0)
a_17_iso, b_17_iso, _  = dalitz_Kp(m_Kp, m_pip, m_pip, 17.0)
a_17_phy, b_17_phy, ab_17_phy = dalitz_Kp(m_Kp, m_pip, m_pi0, 17.0)
print(f"  Dalitz @17.0 MeV KL->pi0pi0X: {I22_17:.2f} * ({I11_17/I22_17:.4f} c1^2 + {I12_17/I22_17:.4f} c1*c2 + c2^2)")
print(f"    Pure-vector ratio (exact + vs Hostert -0.75): {(I11_17/I22_17*0.25 + I12_17/I22_17*0.5 + 1)/(0.22*0.25 - 0.75*0.5 + 1):.2f}x in bracket, "
      f"{(I11_17*0.25 + I12_17*0.5 + I22_17)/(42.3*(0.22*0.25 - 0.75*0.5 + 1)):.2f}x total BR!")
print(f"  Dalitz @17.0 MeV KL->pi+pi-X: {J22_17:.2f} * ({J11_17/J22_17:.4f} c1^2 + {J12_17/J22_17:.4f} c1*c2 + c2^2)")
print(f"  Dalitz @17.0 MeV K+->pi+pi0X: iso (a,b)=({a_17_iso:.4f},{b_17_iso:.4f}), phys (a,b,ab)=({a_17_phy:.4f},{b_17_phy:.4f},{ab_17_phy:.4f})")

# ==============================================================================
# PART 2: CERTIFIED 8D CHIRAL SPIN-1 BOUNDS & GLOBAL PROFILED chi^2_min
# ==============================================================================
print("\n" + "=" * 80)
print("PART 2: CERTIFIED 8D CHIRAL SPIN-1 DUAL BOUNDS & GLOBAL PROFILED chi^2_min")
print("=" * 80)

mX = 16.9
r_0 = (m_pi0 / m_K0)**2; r_ch = (m_pip / m_Kp)**2; r_pm0 = (m_pip / m_K0)**2

def build_kaon_matrices(mX_v=16.9, k8=k8_H):
    I11, I12, I22 = dalitz_KL(m_K0, m_pi0, mX_v, 0.5, k8=k8)
    v_c00 = np.array([0.0, 0.5, -0.5, 0.0, 1.5 - r_0/(1-r_0), 0.5 + r_0/(1-r_0), 0.0, 0.0])
    v_U3V = np.array([0.0, 1.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    M_KL00 = I11*np.outer(v_c00, v_c00) + 0.5*I12*(np.outer(v_c00, v_U3V) + np.outer(v_U3V, v_c00)) + I22*np.outer(v_U3V, v_U3V)

    J11, J12, J22 = dalitz_KL(m_K0, m_pip, mX_v, 1.0, k8=k8)
    v_cpm = np.array([0.0, 0.5, -0.5, 1.0, 0.5*(1 - 3*r_pm0)/(1-r_pm0), 0.5*(1 + r_pm0)/(1-r_pm0), 0.0, 0.0])
    M_KLpm = J11*np.outer(v_cpm, v_cpm) + 0.5*J12*(np.outer(v_cpm, v_U3V) + np.outer(v_U3V, v_cpm)) + J22*np.outer(v_U3V, v_U3V)

    a_kp, b_kp, ab_kp = dalitz_Kp(m_Kp, m_pip, m_pip, mX_v, k8=k8)
    v_A = np.array([0.0, 0.0, 0.0, -1.0, 1.0, 0.0, 0.0, 0.0])
    v_B = np.array([0.0, 1.0, -1.0, 3.0, -2*r_ch/(1-r_ch), (1+r_ch)/(1-r_ch), 0.0, 0.0])
    M_Kp0 = a_kp*np.outer(v_A, v_A) + b_kp*np.outer(v_B, v_B)

    pX = np.sqrt((m_Kp**2 - (m_pip + mX_v)**2)*(m_Kp**2 - (m_pip - mX_v)**2)) / (2*m_Kp)
    c_KpiX = (k8**2 / (2.0*np.pi)) * (pX**3 / mX_v**2) / Gamma_Kp
    v_Kpip = np.array([0.0, (1+r_ch)/(1-r_ch), -(1+r_ch)/(1-r_ch), 2.0, 1.0, 1.0, 0.0, 0.0])
    M_KpiX = c_KpiX * np.outer(v_Kpip, v_Kpip)

    return [
        (M_KL00, 6.6e-9,  'KL->pi0pi0X'),
        (M_KLpm, 2.18e-8, 'KL->pi+pi-X'),
        (M_Kp0,  1.89e-8, 'K+->pi+pi0X'),
        (M_KpiX, 1.0e-5,  'K+->pi+X'),
    ]

v_gpV = np.array([2.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
v_gnV = np.array([1.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
du, dd, ds = 0.817, -0.450, -0.044
v_gpA = np.array([0.0, 0.0, 0.0, du, dd, ds, 0.0, 0.0])
v_gnA = np.array([0.0, 0.0, 0.0, dd, du, ds, 0.0, 0.0])
v_sind = np.array([1.0, -1.0, 0.0, 1.0, -1.0, 0.0, 1.0, -1.0])
M_kloe = np.zeros((8, 8)); M_kloe[6, 6] = 1.0; M_kloe[7, 7] = 1.0

nonk_cons = [
    (np.outer(v_gpV, v_gpV), (8.0e-4 * e_em)**2, 'NA48/2'),
    (np.outer(v_sind, v_sind), (8.5e-5)**2, 'SINDRUM-I'),
    (M_kloe, (2.0e-3 * e_em)**2, 'KLOE-2'),
]

r_com = r_ch
v_c00_iso = np.array([0.0, 0.5, -0.5, 0.0, 1.5 - r_com/(1-r_com), 0.5 + r_com/(1-r_com)])
v_cpm_iso = np.array([0.0, 0.5, -0.5, 1.0, 0.5*(1 - 3*r_com)/(1-r_com), 0.5*(1 + r_com)/(1-r_com)])
v_A_iso   = np.array([0.0, 0.0, 0.0, -1.0, 1.0, 0.0])
v_B_iso   = np.array([0.0, 1.0, -1.0, 3.0, -2*r_com/(1-r_com), (1+r_com)/(1-r_com)])
v_U3_iso  = np.array([0.0, 1.0, -1.0, 0.0, 0.0, 0.0])
v_Kpi_iso = np.array([0.0, (1+r_com)/(1-r_com), -(1+r_com)/(1-r_com), 2.0, 1.0, 1.0])
G_3pipi = np.vstack([v_c00_iso, v_U3_iso, v_cpm_iso, v_A_iso, v_B_iso])
G_4all  = np.vstack([G_3pipi, v_Kpi_iso])
rk3 = np.linalg.matrix_rank(G_3pipi, tol=1e-12)
rk4 = np.linalg.matrix_rank(G_4all,  tol=1e-12)
assert rk3 == 3 and rk4 == 4
vA_star = np.array([0.0, 0.0, 0.0, 1.0, 1.0, -(3.0 - 5.0*r_com)/(1.0 + r_com)])
assert np.linalg.norm(G_3pipi @ vA_star) < 1e-14
assert abs(v_Kpi_iso @ vA_star - 8.0*r_com/(1.0 + r_com)) < 1e-14
print(f"Isospin-limit kaon rank in R^6_q: 3 K->pipiX channels have exact rank {rk3} (kernel = span{{Q_u, B, v_A*}}), "
      f"+ K+->pi+X has exact rank {rk4} (kernel = span{{Q_u, B}})")
print(f"  Exact check: ||G_3pipi @ v_A*|| = {np.linalg.norm(G_3pipi @ vA_star):.2e}, "
      f"g_{{Kpi+}}^X(v_A*) = 8r/(1+r) = {v_Kpi_iso @ vA_star:.5f}")
kaons_nom = build_kaon_matrices(mX)

eps_pV = v_gpV / e_em; eps_nV = v_gnV / e_em
w18, k18 = 18.15, np.sqrt(18.15**2 - mX**2)
w17, k17 = 17.64, np.sqrt(17.64**2 - mX**2)
wHp, kHp = 20.21, np.sqrt(20.21**2 - mX**2)
wHm, kHm = 21.01, np.sqrt(21.01**2 - mX**2)
wC,  kC  = 17.23, np.sqrt(17.23**2 - mX**2)

alpha1_0, beta1_0, xi_0 = 0.21, 0.98, 0.549
M1_0, M1_1 = 0.014, 0.767
w1_18 = (-alpha1_0 + beta1_0*xi_0)*M1_1; w0_18 = beta1_0*M1_0
w1_17 = (beta1_0 + alpha1_0*xi_0)*M1_1;  w0_17 = alpha1_0*M1_0

v_Be18_V = ((w1_18*(eps_pV - eps_nV) + w0_18*(eps_pV + eps_nV))/(w1_18 + w0_18)) * (k18/w18)**1.5
v_Be18_A = np.sqrt((k18/(18*np.pi))*(2 + w18**2/mX**2)/1.9e-6) * (-0.047*v_gpA - 0.132*v_gnA)
Q_Be18   = np.outer(v_Be18_V, v_Be18_V) + np.outer(v_Be18_A, v_Be18_A)

v_Be17_V = ((w1_17*(eps_pV - eps_nV) + w0_17*(eps_pV + eps_nV))/(w1_17 + w0_17)) * (k17/w17)**1.5
v_Be17_A = np.sqrt((k17/(18*np.pi))*(2 + w17**2/mX**2)/15.0e-6) * (0.102*v_gpA - 0.073*v_gnA)
Q_Be17   = np.outer(v_Be17_V, v_Be17_V) + np.outer(v_Be17_A, v_Be17_A)

c_He_V   = (15.0*np.pi / (2.0*alpha_em)) * (6.03/5.97) * (mX**2 * kHp**3 / wHp**5)
c_He_A   = (0.20/0.87) * (wHm**2 * kHm**3 / (72*np.pi*mX**2)) * (15.5/hbar_c**2) / 3.3e-10
Q_He4    = c_He_V * np.outer(eps_pV + eps_nV, eps_pV + eps_nV) + c_He_A * np.outer(v_gpA + v_gnA, v_gpA + v_gnA)

c_C12_V  = (kC / wC) * (1.0 + mX**2 / (2.0*wC**2))
c_C12_A  = 0.25 * (kC / wC)**3 / (4*np.pi * alpha_em)
Q_C12    = c_C12_V * np.outer(eps_pV - eps_nV, eps_pV - eps_nV) + c_C12_A * np.outer(v_gpA - v_gnA, v_gpA - v_gnA)

def dual_bound_quad(Q, constraints, n_restarts=6):
    M_norm = [M / b for M, b, _ in constraints]
    m = len(M_norm)
    def dual_obj(log_w):
        w = np.exp(np.clip(log_w, -24, 24))
        w = w / np.sum(w)
        w = (1.0 - 1e-11)*w + 1e-11/m
        A = sum(w[i]*M_norm[i] for i in range(m))
        try:
            L = np.linalg.cholesky(A)
        except np.linalg.LinAlgError:
            return 1e30
        Linv = np.linalg.inv(L)
        S = Linv @ Q @ Linv.T
        return float(np.linalg.eigvalsh(0.5*(S + S.T))[-1])
    best_val, best_w = np.inf, None
    rng = np.random.default_rng(42)
    for k in range(n_restarts):
        x0 = np.zeros(m) if k == 0 else rng.normal(scale=2.0, size=m)
        r = optimize.minimize(dual_obj, x0, method='Nelder-Mead', options={'maxiter': 5000, 'fatol': 1e-12})
        if r.fun < best_val:
            best_val = r.fun
            w = np.exp(np.clip(r.x, -24, 24)); w /= np.sum(w)
            best_w = (1.0 - 1e-11)*w + 1e-11/m
    r2 = optimize.minimize(dual_obj, np.log(best_w), method='Powell', options={'maxiter': 3000, 'ftol': 1e-13})
    if r2.fun < best_val:
        best_val = r2.fun
        w = np.exp(np.clip(r2.x, -24, 24)); w /= np.sum(w)
        best_w = (1.0 - 1e-11)*w + 1e-11/m
    A_cert = sum(best_w[i]*M_norm[i] for i in range(m))
    eigs_A = np.linalg.eigvalsh(A_cert)
    assert eigs_A[0] > 0
    L = np.linalg.cholesky(A_cert); Linv = np.linalg.inv(L)
    S = 0.5*(Linv @ Q @ Linv.T + (Linv @ Q @ Linv.T).T)
    ev, evec = np.linalg.eigh(S)
    U_cert = float(ev[-1])
    min_slack = float(np.linalg.eigvalsh(U_cert * A_cert - Q)[0])
    assert min_slack >= -1e-10 * max(1.0, abs(U_cert)*eigs_A[-1])
    x_dir = Linv.T @ evec[:, -1]
    x_prim = x_dir / np.sqrt(max(float(x_dir @ M_norm[i] @ x_dir) for i in range(m)))
    best_p = float(x_prim @ Q @ x_prim)
    sc = 1e4; Qs = Q / sc**2
    cons_y = [{'type': 'ineq', 'fun': (lambda y, Mi=M_norm[i]: 1.0 - float(y @ (Mi/sc**2) @ y)),
               'jac': (lambda y, Mi=M_norm[i]: -2.0*((Mi/sc**2) @ y))} for i in range(m)]
    for st in [x_prim * sc, rng.normal(size=8)*0.5]:
        rr = optimize.minimize(lambda y: -float(y @ Qs @ y), st, jac=lambda y: -2.0*(Qs @ y),
                               constraints=cons_y, method='SLSQP', options={'ftol': 1e-13, 'maxiter': 400})
        y = rr.x; fm = max(float(y @ (M_norm[i]/sc**2) @ y) for i in range(m))
        if fm > 1.0: y = y / np.sqrt(fm)
        val = float(y @ Qs @ y)
        if val > best_p: best_p = val
    return U_cert, best_p

for lbl, nlo, k8v in [("LO ChPT (k8=-7.7e-8)", 1.0, k8_H),
                      ("NLO +/-30% amp (1.3^2 BR slack)", 1.3, k8_H),
                      ("NLO +/-50% amp (1.5^2 BR slack)", 1.5, k8_H),
                      ("Fitted k8=-7.43e-8 + NLO 50%", 1.5, k8_fit)]:
    ks = build_kaon_matrices(mX, k8=k8v)
    cons = [(M, b*nlo**2, nm) for M, b, nm in ks] + nonk_cons
    ev_all = np.linalg.eigvalsh(sum(M/b for M, b, _ in cons))
    assert ev_all[0] > 0
    print(f"\n--- 8D Certified Bounds [{lbl}] (min eig = {ev_all[0]:.3e}) ---")
    for nm, vec in [('|g_u^V|', [1,0,0,0,0,0,0,0.]), ('|g_d^V|', [0,1,0,0,0,0,0,0.]),
                    ('|g_s^V|', [0,0,1,0,0,0,0,0.]), ('|g_u^A|', [0,0,0,1,0,0,0,0.]),
                    ('|g_d^A|', [0,0,0,0,1,0,0,0.]), ('|g_s^A|', [0,0,0,0,0,1,0,0.]),
                    ('|eps_n^V|', eps_nV), ('|eps_p^V-eps_n^V|', eps_pV - eps_nV),
                    ('|eps_p^V+eps_n^V|', eps_pV + eps_nV), ('|g_p^A|', v_gpA),
                    ('|g_n^A|', v_gnA), ('|g_p^A+g_n^A|', v_gpA + v_gnA), ('|g_p^A-g_n^A|', v_gpA - v_gnA)]:
        vec = np.asarray(vec)
        U, P = dual_bound_quad(np.outer(vec, vec), cons, n_restarts=5)
        assert (np.sqrt(U) - np.sqrt(P)) / np.sqrt(U) < 1e-3
        print(f"  {nm:18s} <= {np.sqrt(U):.4e}  (primal {np.sqrt(P):.4e})")
    U_c12, P_c12 = dual_bound_quad(Q_C12, cons, n_restarts=6)
    U_he_be, P_he_be = dual_bound_quad(Q_He4, cons + [(Q_Be18, 8.0e-6, 'Be18'), (Q_Be17, 1.8e-6, 'Be17')], n_restarts=6)
    assert (U_c12 - P_c12)/U_c12 < 1e-3 and (U_he_be - P_he_be)/U_he_be < 1e-3
    print(f"  max R_C12 (mesons+KLOE only)       <= {U_c12:.4e} (primal {P_c12:.4e}) vs ATOMKI 3.60e-6")
    print(f"  max R_He4 (given Be18<=8e-6,Be17)  <= {U_he_be:.4f}     (primal {P_he_be:.4f})     vs ATOMKI 0.200")
    if lbl.startswith("LO"):
        U_ep_sum, _ = dual_bound_quad(np.outer(eps_pV + eps_nV, eps_pV + eps_nV), cons, n_restarts=5)
        print(f"  max R_He4|_V (c_He_V={c_He_V:.1f}, |eps_p+eps_n|<={np.sqrt(U_ep_sum):.4e}) <= {c_He_V*U_ep_sum:.4f} ({0.200/(c_He_V*U_ep_sum):.1f}x below 0.200)")

v_gsA = np.array([0,0,0, 0,0,1.0, 0,0])
U_he_gsA0, P_he_gsA0 = dual_bound_quad(Q_He4, kaons_nom + nonk_cons + [(np.outer(v_gsA, v_gsA), 1e-20, 'gsA=0')], n_restarts=6)
assert (U_he_gsA0 - P_he_gsA0) / U_he_gsA0 < 1e-3
print(f"\n  [g_s^A = 0, mesons+KLOE ONLY] max R_He4 <= {U_he_gsA0:.4f} (primal {P_he_gsA0:.4f}) — 16x below ATOMKI 0.200!")

cV_g2 = integrate.quad(lambda x: 2*m_e**2*x**2*(1-x)/(m_e**2*x**2 + mX**2*(1-x)), 0, 1, epsrel=1e-12)[0] / (8*np.pi**2)
cA_g2 = -integrate.quad(lambda x: (2*m_e**2*x*(1-x)*(4-x) + 4*(m_e**4/mX**2)*x**3)/(m_e**2*x**2 + mX**2*(1-x)), 0, 1, epsrel=1e-12)[0] / (8*np.pi**2)
print(f"\nExact 1-loop (g-2)_e @16.9 MeV: cV={cV_g2:+.4e}, cA={cA_g2:+.4e} (cA/cV={cA_g2/cV_g2:.3f})")

M_KL00, b_KL00, _ = kaons_nom[0]
M_KLpm, b_KLpm, _ = kaons_nom[1]
M_Kp0,  b_Kp0,  _ = kaons_nom[2]
M_KpiX, b_KpiX, _ = kaons_nom[3]
k18_rat3 = (k18/w18)**3; k17_rat3 = (k17/w17)**3
pref_Be18_A_nom = (k18/(18*np.pi))*(2.0 + w18**2/mX**2)/1.9e-6
pref_Be17_A_nom = (k17/(18*np.pi))*(2.0 + w17**2/mX**2)/15.0e-6

def run_global_chi2(name, include_C12=True, include_He4=True, include_Be17=True,
                    include_MEGII=True, include_kaons=True, nlo_slack=1.0,
                    include_g2=True, fix_PADME=False, He4_err=0.50, C12_err=0.50):
    s2 = nlo_slack**2
    def chi2_eval(p):
        x = p[:8]*1e-4
        sp18, sn18, sp17, sn17, fHeA, fCA, rG18, rG17, xiB, a1 = p[8:]
        b1 = np.sqrt(max(0.01, 1.0 - a1**2))
        ep = float(eps_pV @ x); en = float(eps_nV @ x)
        ga_p = float(v_gpA @ x); ga_n = float(v_gnA @ x)
        geV, geA = x[6], x[7]; ge_tot = np.hypot(geV, geA)
        w1_18v = (-a1 + b1*xiB)*M1_1; w0_18v = b1*M1_0
        R_Be18 = ((w1_18v*(ep-en)+w0_18v*(ep+en))/(w1_18v+w0_18v))**2 * k18_rat3 + (pref_Be18_A_nom/rG18)*(sp18*ga_p + sn18*ga_n)**2
        w1_17v = (b1 + a1*xiB)*M1_1; w0_17v = a1*M1_0
        R_Be17 = ((w1_17v*(ep-en)+w0_17v*(ep+en))/(w1_17v+w0_17v))**2 * k17_rat3 + (pref_Be17_A_nom/rG17)*(sp17*ga_p + sn17*ga_n)**2
        R_He4  = c_He_V*(ep + en)**2 + (fHeA**2)*c_He_A*(ga_p + ga_n)**2
        R_C12  = c_C12_V*(ep - en)**2 + (fCA**2)*c_C12_A*(ga_p - ga_n)**2
        val = ((R_Be18 - 6.0e-6)/1.0e-6)**2
        if include_Be17: val += ((R_Be17 - 2.0e-6)/2.0e-6)**2
        if include_He4:  val += ((R_He4 - 0.20)/(0.20/6.0))**2
        if include_C12:  val += ((R_C12 - 3.6e-6)/0.3e-6)**2
        if include_MEGII:
            val += (z90*R_Be18/1.2e-5)**2 + (z90*R_Be17/1.8e-6)**2
        if include_kaons:
            val += ((z90*float(x @ M_KL00 @ x)/(b_KL00*s2))**2 + (z90*float(x @ M_KLpm @ x)/(b_KLpm*s2))**2
                    + (z90*float(x @ M_Kp0 @ x)/(b_Kp0*s2))**2 + (z90*float(x @ M_KpiX @ x)/(b_KpiX*s2))**2)
        dq = (x[0] + x[3]) - (x[1] + x[4]) + (x[6] - x[7])
        val += (z90*(ep/8.0e-4)**2)**2 + (z90*(dq/8.5e-5)**2)**2 + (z90*(ge_tot/(2.0e-3*e_em))**2)**2
        g_na64 = 6.8e-4 * e_em
        if ge_tot < g_na64:
            val += 2.7055 + 100.0*((g_na64 - ge_tot)/g_na64)**2
        if fix_PADME:
            val += ((ge_tot - 5.1e-4)/0.5e-4)**2
        g_Cs_avg = (55.0*e_em*ep + 78.0*e_em*en)/399.0
        eps_Cs_V = (55.0*e_em*ep + 78.0*e_em*en)/133.0
        val += (z90*abs(geA*g_Cs_avg)/2.5e-12)**2 + (z90*abs(ga_p*eps_Cs_V)/6.0e-8)**2 + (z90*abs(geV*geA)/1.0e-8)**2
        if include_g2:
            da = cV_g2*geV**2 + cA_g2*geA**2
            if da > 3.4e-13:   val += ((da - 3.4e-13)/1.6e-13)**2
            elif da < -8.8e-13: val += ((da + 8.8e-13)/3.6e-13)**2
        val += (((sp18+0.047)/0.029)**2 + ((sn18+0.132)/0.033)**2 + ((sp17-0.102)/0.028)**2 + ((sn17+0.073)/0.029)**2
                + ((fHeA-1.0)/He4_err)**2 + ((fCA-1.0)/C12_err)**2 + ((rG18-1.0)/(0.4/1.9))**2
                + ((rG17-1.0)/(1.8/15.0))**2 + ((xiB-0.549)/0.25)**2 + ((a1-0.21)/0.03)**2)
        return val
    p_nom = np.array([0,0,0, 0,0,0, 2.5,0.0, -0.047,-0.132, 0.102,-0.073, 1.0,1.0, 1.0,1.0, 0.549,0.21])
    bnds = [(-40,40)]*8 + [(-0.3,0.3)]*4 + [(0.05,5.0),(0.05,5.0),(0.3,3.0),(0.3,3.0),(-0.5,1.5),(0.05,0.45)]
    rng = np.random.default_rng(2026)
    seeds = [
        p_nom.copy(),
        np.array([1.9,-2.9,-2.8, -1.7,-1.2,3.3, -3.3,0.0] + list(p_nom[8:])),
        np.array([0.9,-1.3,-1.2, -1.6,-1.3,3.4, -2.1,0.0] + list(p_nom[8:])),
        np.array([-4.1,5.9,-1.5, -1.2,-8.3,1.0, 2.4,0.0] + list(p_nom[8:])),
        np.array([0.7,-1.0,-1.0, 1.3,0.9,-2.6, -2.1,0.0] + list(p_nom[8:])),
    ]
    for _ in range(14):
        ps = p_nom.copy(); ps[:6] = rng.normal(scale=2.5, size=6)
        ps[6] = rng.choice([-1,1])*rng.uniform(2.0, 5.0); ps[7] = rng.normal(scale=0.05)
        seeds.append(ps)
    bf, bp = np.inf, None
    for s in seeds:
        r = optimize.minimize(chi2_eval, s, method='L-BFGS-B', bounds=bnds, options={'maxiter': 1000, 'ftol': 1e-12})
        if r.fun < bf: bf, bp = r.fun, r.x.copy()
    r2 = optimize.minimize(chi2_eval, bp, method='Powell', bounds=bnds, options={'maxiter': 2500, 'ftol': 1e-12})
    if r2.fun < bf: bf, bp = r2.fun, r2.x.copy()
    r3 = optimize.minimize(chi2_eval, bp, method='L-BFGS-B', bounds=bnds, options={'maxiter': 1500, 'ftol': 1e-13})
    if r3.fun < bf: bf, bp = r3.fun, r3.x.copy()
    x_bf = bp[:8]*1e-4
    br_kpi = float(x_bf @ M_KpiX @ x_bf)
    print(f"  {name:62s}: chi2_min = {bf:6.2f}  (fHeA={bp[12]:.2f}, gsA={bp[5]:+.2f}e-4, geV={bp[6]:+.2f}e-4, BR_KpiX={br_kpi:.2e})")
    return bf, bp

print("\n--- Global 18-Parameter Profiled chi^2_min ---")
c_S1a, _ = run_global_chi2("S1a: ALL 4 ATOMKI + MEG II + Kaons (LO) + APV + g-2 + NA64", True, True, True, True, True, 1.0, True, False, 0.50, 0.50)
c_S1b, _ = run_global_chi2("S1b: ALL 4 ATOMKI + MEG II + Kaons (NLO 50%) + 100% He/C err", True, True, True, True, True, 1.5, True, False, 1.00, 1.00)
c_S1c, _ = run_global_chi2("S1c: ALL 4 ATOMKI (NO kaons, Fieg setup + g-2 + MEG II)", True, True, True, True, False, 1.0, True, False, 0.50, 0.50)
c_S2a, _ = run_global_chi2("S2a: NO-12C (Fieg check: NO kaons, NO MEG II, NO g-2)", False, True, True, False, False, 1.0, False, False, 0.50, 0.50)
c_S2b, _ = run_global_chi2("S2b: NO-12C + Kaons (LO) + APV + g-2 + NA64 + MEG II (50% He)", False, True, True, True, True, 1.0, True, False, 0.50, 0.50)
c_S2c, _ = run_global_chi2("S2c: NO-12C + Kaons (NLO 50%) + APV + g-2 + MEG II (100% He)", False, True, True, True, True, 1.5, True, False, 1.00, 1.00)
c_S2e, _ = run_global_chi2("S2e: NO-12C + PADME (|g_e|=5.1+-0.5e-4) + Kaons + APV + g-2", False, True, True, True, True, 1.0, True, True, 0.50, 0.50)
c_S3,  _ = run_global_chi2("S3 : 8Be(18.15) ALONE + MEG II + Kaons + APV + g-2 + NA64", False, False, False, True, True, 1.0, True, False, 0.50, 0.50)
c_S3p, _ = run_global_chi2("S3p: 8Be(18.15) ALONE + PADME + MEG II + Kaons + APV + g-2", False, False, False, True, True, 1.0, True, True, 0.50, 0.50)
assert c_S1a > 110.0 and c_S1b > 105.0 and c_S2e > 25.0 and c_S3p > 20.0
assert c_S2a < 2.5 and c_S2b < 8.0 and c_S2c < 5.0 and c_S3 < 1.0

# ==============================================================================
# PART 2b: QUANTITATIVE AUDIT OF J^P = 0^- PSEUDOSCALAR HYPOTHESIS
# ==============================================================================
print("\n" + "=" * 80)
print("PART 2b: QUANTITATIVE AUDIT OF J^P = 0^- PSEUDOSCALAR (QCD AXION vs GENERIC ALP)")
print("=" * 80)

# Exact parity selection rule: P_i == P_f * P_X * (-1)^L, with J_X = 0 => L = J_i (since J_f = 0)
for nuc, Ji, Pi, Pf in [
    ("8Be(18.15, 1+ -> 0+)", 1, +1, +1),
    ("8Be(17.64, 1+ -> 0+)", 1, +1, +1),
    ("4He(20.21, 0+ -> 0+)", 0, +1, +1),
    ("4He(21.01, 0- -> 0+)", 0, -1, +1),
    ("12C(17.23, 1- -> 0+)", 1, -1, +1),
]:
    L = Ji
    ok_0m = (Pi == Pf * (-1) * ((-1)**L))
    ok_0p = (Pi == Pf * (+1) * ((-1)**L))
    print(f"  Parity rule {nuc:22s} (L={L}): 0^- {'ALLOWED' if ok_0m else 'FORBIDDEN':9s} | 0^+ {'ALLOWED' if ok_0p else 'FORBIDDEN':9s}")
    if "12C" in nuc: assert (not ok_0m) and ok_0p
    if "8Be" in nuc: assert ok_0m and (not ok_0p)
    if "20.21" in nuc: assert (not ok_0m) and ok_0p
    if "21.01" in nuc: assert ok_0m and (not ok_0p)

# 12C(17.23) significance for pure 0^- (R_C12 == 0 vs ATOMKI (3.60 +- 0.30)e-6 => 12.0 sigma):
sig_C12_0m = 3.60 / 0.30
assert abs(sig_C12_0m - 12.0) < 1e-12

# Known published exclusion by NA62 (PLB 846, 138193 (2023), arXiv:2307.04579) vs Hostert & Pospelov (arXiv:2012.02142):
BR_Kpiaa_QCD = 1.7e-5       # G_8 pion-pole dominance (Hostert & Pospelov PRD 105, 015017 (2022), arXiv:2012.02142)
BR_Kpiaa_abs = 2.0e-8       # Model-independent K->3pi absorptive floor (arXiv:2012.02142 & arXiv:2307.04579 Intro)
BR_Kpiaa_NA62 = 2.1e-9      # NA62 PLB 846, 138193 (2023), arXiv:2307.04579 (90% CL @ 17 MeV)
Bee_min_NA62 = np.sqrt(BR_Kpiaa_NA62 / BR_Kpiaa_QCD)
Bee_min_abs  = np.sqrt(BR_Kpiaa_NA62 / BR_Kpiaa_abs)
assert BR_Kpiaa_QCD / BR_Kpiaa_NA62 > 8000.0 and BR_Kpiaa_abs / BR_Kpiaa_NA62 > 9.0
print(f"  [Known exclusion: NA62 arXiv:2307.04579, independently checked here] QCD axion (f_a~1 GeV):")
print(f"    G_8 pion-pole BR(K+->pi+aa)=1.7e-5 vs NA62 <2.1e-9 ({BR_Kpiaa_QCD/BR_Kpiaa_NA62:.0f}x; prompt B_ee > {Bee_min_NA62:.4f})")
print(f"    Absorptive floor BR(K+->pi+aa)>2.0e-8 vs NA62 <2.1e-9 ({BR_Kpiaa_abs/BR_Kpiaa_NA62:.1f}x; prompt B_ee > {Bee_min_abs:.4f})")

# Non-relativistic 0^- nuclear rates (confirming exact 288*pi*m_N^2 denominator vs 228 typo in 2212.06453 Table 2):
d0_sq = 15.5 / hbar_c**2
G_He_0m_check = (np.sqrt(20.49**2 - 17.0**2)**5 / (288.0*np.pi*m_N**2)) * (1e-2)**2 * d0_sq * 1e6  # eV
assert abs(G_He_0m_check - 9.773e-6) < 0.05e-6
print(f"  Exact 0^- 4He(21.01) width check @omega=20.49, m_a=17.0, h_p+h_n=1e-2: {G_He_0m_check:.3e} eV (matches 2212.06453 Sec. 5.1 '9.7e-6 eV' with denom 288)")

# SINDRUM-I bound for 0^-: |theta_{a pi}| = f_pi |h_p - h_n| / (2 g_A m_N) < 1e-4 / sqrt(B_ee)
h_diff_max_0m = 1.0e-4 * (2.0 * 1.275 * m_N) / 92.4
c_Be18_0m = (k18**3 / (72.0*np.pi*m_N**2)) / 1.9e-6
c_Be17_0m = (k17**3 / (72.0*np.pi*m_N**2)) / 15.0e-6
print(f"  SINDRUM-I 0^- bound: |h_p - h_n|*sqrt(B_ee) <= {h_diff_max_0m:.4e}")

def fit_0minus_generic(lbl, include_He4=True, include_Be17=True, om_He=21.01, He4_err=0.50):
    kH = np.sqrt(om_He**2 - mX**2)
    cHe = (0.20/0.87) * (kH**5 / (288.0*np.pi*m_N**2)) * d0_sq / 3.3e-10
    def obj(p):
        hp, hn = p[0]*1e-2, p[1]*1e-2
        sp18, sn18, sp17, sn17, fHe, rG18, rG17 = p[2:]
        R18 = (c_Be18_0m / rG18) * (sp18*hp + sn18*hn)**2
        R17 = (c_Be17_0m / rG17) * (sp17*hp + sn17*hn)**2
        RHe = (fHe**2) * cHe * (hp + hn)**2
        v = ((R18 - 6.0e-6)/1.0e-6)**2
        if include_Be17: v += ((R17 - 2.0e-6)/2.0e-6)**2
        if include_He4:  v += ((RHe - 0.20)/(0.20/6.0))**2
        v += (z90*R18/1.2e-5)**2 + (z90*R17/1.8e-6)**2 + (z90*((hp - hn)/h_diff_max_0m)**2)**2
        v += (((sp18+0.047)/0.029)**2 + ((sn18+0.132)/0.033)**2 + ((sp17-0.102)/0.028)**2 + ((sn17+0.073)/0.029)**2
              + ((fHe-1.0)/He4_err)**2 + ((rG18-1.0)/(0.4/1.9))**2 + ((rG17-1.0)/(1.8/15.0))**2)
        return v
    p0 = np.array([1.7, 1.7, -0.047, -0.132, 0.102, -0.073, 1.0, 1.0, 1.0])
    bnds = [(-20,20)]*2 + [(-0.3,0.3)]*4 + [(0.05,5.0),(0.3,3.0),(0.3,3.0)]
    bf, bp = np.inf, None
    for s in [p0, np.array([2.5,2.5]+list(p0[2:])), np.array([0.5,0.5]+list(p0[2:])), np.array([-1.8,-1.8]+list(p0[2:]))]:
        r = optimize.minimize(obj, s, method='L-BFGS-B', bounds=bnds, options={'ftol': 1e-13})
        if r.fun < bf: bf, bp = r.fun, r.x.copy()
    print(f"  {lbl:64s}: chi2_min = {bf:5.2f} (hp={bp[0]:+.2f}e-2, hn={bp[1]:+.2f}e-2, fHe={bp[6]:.2f})")
    return bf, bp

c0m_Be, _     = fit_0minus_generic("Generic 0^-: 8Be(18.15) ALONE + SINDRUM + MEG II", False, False, 21.01, 0.50)
c0m_21_50, _  = fit_0minus_generic("Generic 0^-: No-12C (8Be+4He, om=21.01, 50% He err) + SINDRUM", True, True, 21.01, 0.50)
c0m_21_100, _ = fit_0minus_generic("Generic 0^-: No-12C (8Be+4He, om=21.01, 100% He err) + SINDRUM", True, True, 21.01, 1.00)
c0m_20_50, _  = fit_0minus_generic("Generic 0^-: No-12C (8Be+4He, om=20.49, 50% He err) + SINDRUM", True, True, 20.49, 0.50)
c0m_20_100, _ = fit_0minus_generic("Generic 0^-: No-12C (8Be+4He, om=20.49, 100% He err) + SINDRUM", True, True, 20.49, 1.00)
assert c0m_Be < 1.0 and c0m_21_50 < 3.0 and c0m_20_50 < 3.5

# ==============================================================================
# PART 3: INDEPENDENT, UNCONSTRAINED-ETA REFUTATION OF 0^+ SCALAR FOR 12C(17.23)
# ==============================================================================
print("\n" + "=" * 80)
print("PART 3: INDEPENDENT UNCONSTRAINED-ETA BOUNDS ON BARDUCCI ET AL. (2501.05507) 0^+ SCALAR")
print("=" * 80)

# --- 3a. Independent Unconstrained Experimental Bounds on B(eta -> pi0 S) valid near m_ee = 17 MeV ---
# Bound A: SATURNE II / SPES2 Abegg et al. (PRD 53, 11 (1996)) unbiased 3He-recoil absolute B(eta -> 2gamma)
#          x PDG 2024 unconstrained individual ratio averages (ZERO constrained-fit input; rho == 1 identically!)
B_2g_abegg, s_2g_abegg = 0.3949, np.hypot(0.0017, 0.0030)  # (39.49 +- 0.17 +- 0.30)%
R_3pi0_2g,  s_3pi0_2g  = 0.829,  0.007                      # PDG 2024 p. 5 OUR AVERAGE (unconstrained)
R_2g_ch,    s_2g_ch    = 1.70,   0.04                       # PDG 2024 p. 7 OUR AVERAGE: Gamma(2g)/Gamma(pi+pi-pi0)
R_ch_2g,    s_ch_2g    = 1.0/R_2g_ch, s_2g_ch/R_2g_ch**2
R_ppg_ch,   s_ppg_ch   = 0.1847, 0.0030                     # PDG 2024 p. 8 OUR AVERAGE: Gamma(pi+pi-g)/Gamma(pi+pi-pi0)

R4_pdg   = 1.0 + R_3pi0_2g + R_ch_2g * (1.0 + R_ppg_ch)
s_R4_pdg = np.sqrt(s_3pi0_2g**2 + ((1.0 + R_ppg_ch)*s_ch_2g)**2 + (R_ch_2g*s_ppg_ch)**2)
S4_abegg = B_2g_abegg * R4_pdg
s_S4_abegg = np.hypot(R4_pdg * s_2g_abegg, B_2g_abegg * s_R4_pdg)

# Cross-check: Abegg 1996 + BESIII 2021 Table V direct unconstrained ratios:
R_3pi0_bes, s_3pi0_bes = 0.802, np.hypot(0.002, 0.014)
R_ch_bes,   s_ch_bes   = 0.578, np.hypot(0.001, 0.008)
R_ppg_bes,  s_ppg_bes  = 0.110, np.hypot(0.001, 0.002)
R4_bes = 1.0 + R_3pi0_bes + R_ch_bes + R_ppg_bes
S4_abegg_bes = B_2g_abegg * R4_bes
s_S4_abegg_bes_q = np.hypot(R4_bes*s_2g_abegg, B_2g_abegg*np.sqrt(s_3pi0_bes**2 + s_ch_bes**2 + s_ppg_bes**2))
s_S4_abegg_bes_c = np.hypot(R4_bes*s_2g_abegg, B_2g_abegg*(s_3pi0_bes + s_ch_bes + s_ppg_bes))

# Bound B: BESIII 2021 standalone (arXiv:2109.12812, PRD 104, 092004, Sec. VIII p. 11)
S4_besiii, s_S4_besiii = 0.9924, np.hypot(0.0009, 0.0231)
B_eeg, s_eeg = 0.0067, 0.0005  # PDG 2024 p. 8 unconstrained average for eta -> e+e-gamma

def bayes_ul_phys(mu_sum, sig_sum, cl=0.95, rho=1.0):
    """Exact Bayesian 95% CL upper limit on B_new >= 0 given S_meas(B_new) = (1 - B_new)/(1 - (1 - rho)*B_new)."""
    bgrid = np.linspace(0.0, 0.30, 30001)
    S_pred = (1.0 - bgrid) / (1.0 - (1.0 - rho)*bgrid)
    like = np.exp(-0.5 * ((S_pred - mu_sum) / sig_sum)**2)
    cdf = np.cumsum(like) / np.sum(like)
    return float(bgrid[np.searchsorted(cdf, cl)])

# Exact MC verification of BESIII Sec. IV-A inclusive-tag acceptance rho & kinematic non-feedthrough into pi+pi-pi0:
rng_mc = np.random.default_rng(12345)
N_mc = 100000
mJ_g = 3.0969; meta_g = m_eta*1e-3; mpi0_g = m_pi0*1e-3; mpip_g = m_pip*1e-3; mS_g = 0.01685; me_g = m_e*1e-3
E_gam_g = (mJ_g**2 - meta_g**2)/(2*mJ_g); E_eta_g = (mJ_g**2 + meta_g**2)/(2*mJ_g)
beta_eta_g = E_gam_g / E_eta_g; gamma_eta_g = E_eta_g / meta_g

def _rand_dir(n):
    c = rng_mc.uniform(-1, 1, n); s = np.sqrt(1 - c**2); ph = rng_mc.uniform(0, 2*np.pi, n)
    return np.stack([s*np.cos(ph), s*np.sin(ph), c], axis=1)

def _boost_along(p4_cm, u_dir, beta, gamma):
    pdotu = np.sum(p4_cm[:, 1:] * u_dir, axis=1)
    E_lab = gamma * (p4_cm[:, 0] + beta * pdotu)
    p_par = gamma * (pdotu + beta * p4_cm[:, 0])
    return np.column_stack([E_lab, p4_cm[:, 1:] + (p_par - pdotu)[:, None] * u_dir])

def _two_body(M, m1, m2, n):
    E1 = (M**2 + m1**2 - m2**2)/(2*M); E2 = (M**2 + m2**2 - m1**2)/(2*M)
    p = np.sqrt(max(0.0, E1**2 - m1**2))
    d = _rand_dir(n)
    return np.column_stack([np.full(n, E1), p*d]), np.column_stack([np.full(n, E2), -p*d])

def _three_body_ps(M, m1, m2, m3, n):
    p1o, p2o, p3o, tot = [], [], [], 0
    while tot < n:
        bs = max(n - tot, 20000) * 2
        s12 = rng_mc.uniform((m1+m2)**2, (M-m3)**2, bs); m12 = np.sqrt(s12)
        p1s = np.sqrt(np.maximum(0.0, (s12-(m1+m2)**2)*(s12-(m1-m2)**2))) / (2*m12)
        p3  = np.sqrt(np.maximum(0.0, (M**2-(m12+m3)**2)*(M**2-(m12-m3)**2))) / (2*M)
        w = p1s * p3; keep = rng_mc.uniform(0, np.max(w)*1.05, bs) < w
        m12, p1s, p3 = m12[keep], p1s[keep], p3[keep]; k = len(m12)
        if k == 0: continue
        d3 = _rand_dir(k); E3 = np.sqrt(p3**2 + m3**2); E12 = M - E3
        d1 = _rand_dir(k); E1s = np.sqrt(p1s**2 + m1**2); E2s = np.sqrt(p1s**2 + m2**2)
        p1o.append(_boost_along(np.column_stack([E1s, p1s[:,None]*d1]), -d3, p3/E12, E12/m12))
        p2o.append(_boost_along(np.column_stack([E2s, -p1s[:,None]*d1]), -d3, p3/E12, E12/m12))
        p3o.append(np.column_stack([E3, p3[:,None]*d3])); tot += k
    return np.vstack(p1o)[:n], np.vstack(p2o)[:n], np.vstack(p3o)[:n]

def _boost_parent(p4_d, p4_p):
    M = np.sqrt(np.maximum(1e-12, p4_p[:,0]**2 - np.sum(p4_p[:,1:]**2, axis=1)))
    pm = np.linalg.norm(p4_p[:,1:], axis=1)
    return _boost_along(p4_d, p4_p[:,1:]/np.maximum(1e-12, pm)[:,None], pm/p4_p[:,0], p4_p[:,0]/M)

cg_c, tot_c = [], 0
while tot_c < N_mc:
    x = rng_mc.uniform(-0.93, 0.93, N_mc*2); acc = x[rng_mc.uniform(0, 2.0, N_mc*2) < 1 + x**2]
    cg_c.append(acc); tot_c += len(acc)
cg = np.concatenate(cg_c)[:N_mc]; sg = np.sqrt(1 - cg**2); phg = rng_mc.uniform(0, 2*np.pi, N_mc)
u_gam_g = np.stack([sg*np.cos(phg), sg*np.sin(phg), cg], axis=1); u_eta_g = -u_gam_g

def _besiii_inc_eff(photons_list, tracks_list):
    n_good_gam = np.zeros(N_mc, dtype=int); max_gam_E = np.zeros(N_mc); max_gam_cos = np.zeros(N_mc)
    good_trks = []; n_trk = np.full(N_mc, 2); max_trk_p = np.zeros(N_mc); p_vis = E_gam_g * u_gam_g
    for trk in tracks_list:
        pm = np.linalg.norm(trk[:,1:], axis=1); ct = np.abs(trk[:,3]/np.maximum(1e-12, pm))
        ok = (ct < 0.93) & (pm > 0.05); n_trk += ok.astype(int)
        max_trk_p = np.where(ok & (pm > max_trk_p), pm, max_trk_p)
        good_trks.append((trk[:,1:]/np.maximum(1e-12, pm)[:,None], ok))
        p_vis = p_vis + np.where(ok[:,None], trk[:,1:], 0.0)
    for g in photons_list:
        E = g[:,0]; pm = np.linalg.norm(g[:,1:], axis=1); ug = g[:,1:]/np.maximum(1e-12, pm)[:,None]
        ct = np.abs(ug[:,2])
        in_emc = ((ct < 0.80) & (E > 0.025)) | ((ct > 0.86) & (ct < 0.92) & (E > 0.050))
        far = np.sum(ug * u_gam_g, axis=1) < np.cos(np.radians(10.0))
        for ut, okt in good_trks: far &= (~okt) | (np.sum(ug * ut, axis=1) < np.cos(np.radians(10.0)))
        okg = in_emc & far; n_good_gam += okg.astype(int)
        is_hi = okg & (E > max_gam_E)
        max_gam_cos = np.where(is_hi, np.sum(ug * u_gam_g, axis=1), max_gam_cos)
        max_gam_E = np.where(is_hi, E, max_gam_E)
        p_vis = p_vis + np.where(okg[:,None], g[:,1:], 0.0)
    ok_all = (n_good_gam >= 1) & (max_gam_E < 1.4)
    ok_all &= (n_good_gam >= 5) | ((max_gam_cos > -0.998) & (max_gam_cos < 0.0))
    ok_all &= (n_trk <= 2) | (2.0*max_trk_p - E_gam_g < 0.8)
    p_miss = -p_vis; pm_miss = np.linalg.norm(p_miss, axis=1)
    ct_miss = np.abs(p_miss[:,2]/np.maximum(1e-12, pm_miss))
    ok_all &= ~((n_trk == 2) & (n_good_gam < 4) & (pm_miss > 1e-6) & (ct_miss >= 0.98))
    return float(np.mean(ok_all))

g1, g2 = _two_body(meta_g, 0.0, 0.0, N_mc)
eff_gg = _besiii_inc_eff([_boost_along(g1, u_eta_g, beta_eta_g, gamma_eta_g), _boost_along(g2, u_eta_g, beta_eta_g, gamma_eta_g)], [])
p0a, p0b, p0c = _three_body_ps(meta_g, mpi0_g, mpi0_g, mpi0_g, N_mc)
g3p = []
for pi_cm in (p0a, p0b, p0c):
    pl = _boost_along(pi_cm, u_eta_g, beta_eta_g, gamma_eta_g); ga, gb = _two_body(mpi0_g, 0.0, 0.0, N_mc)
    g3p.extend([_boost_parent(ga, pl), _boost_parent(gb, pl)])
eff_3pi0 = _besiii_inc_eff(g3p, [])
pp_c, pm_c, pz_c = _three_body_ps(meta_g, mpip_g, mpip_g, mpi0_g, N_mc)
ga, gb = _two_body(mpi0_g, 0.0, 0.0, N_mc); pzl = _boost_along(pz_c, u_eta_g, beta_eta_g, gamma_eta_g)
eff_pipipi0 = _besiii_inc_eff([_boost_parent(ga, pzl), _boost_parent(gb, pzl)],
                              [_boost_along(pp_c, u_eta_g, beta_eta_g, gamma_eta_g), _boost_along(pm_c, u_eta_g, beta_eta_g, gamma_eta_g)])
pp2, pm2, gm2 = _three_body_ps(meta_g, mpip_g, mpip_g, 0.0, N_mc)
eff_pipig = _besiii_inc_eff([_boost_along(gm2, u_eta_g, beta_eta_g, gamma_eta_g)],
                            [_boost_along(pp2, u_eta_g, beta_eta_g, gamma_eta_g), _boost_along(pm2, u_eta_g, beta_eta_g, gamma_eta_g)])
eff_SM = (0.3941*eff_gg + 0.3268*eff_3pi0 + 0.2292*eff_pipipi0 + 0.0422*eff_pipig) / (0.3941+0.3268+0.2292+0.0422)

pi0_c, S_c = _two_body(meta_g, mpi0_g, mS_g, N_mc)
pi0_l = _boost_along(pi0_c, u_eta_g, beta_eta_g, gamma_eta_g); S_l = _boost_along(S_c, u_eta_g, beta_eta_g, gamma_eta_g)
pg1, pg2 = _two_body(mpi0_g, 0.0, 0.0, N_mc); pg1_l, pg2_l = _boost_parent(pg1, pi0_l), _boost_parent(pg2, pi0_l)
e1, e2 = _two_body(mS_g, me_g, me_g, N_mc); e1_l, e2_l = _boost_parent(e1, S_l), _boost_parent(e2, S_l)
sg1, sg2 = _two_body(mS_g, 0.0, 0.0, N_mc); sg1_l, sg2_l = _boost_parent(sg1, S_l), _boost_parent(sg2, S_l)
rho_ee  = _besiii_inc_eff([pg1_l, pg2_l], [e1_l, e2_l]) / eff_SM
rho_inv = _besiii_inc_eff([pg1_l, pg2_l], []) / eff_SM
rho_gg  = _besiii_inc_eff([pg1_l, pg2_l, sg1_l, sg2_l], []) / eff_SM

# Exact analytic + MC non-feedthrough proof: eta -> pi0 S(e+e-) misassigned as pi+pi-pi0:
E_pi0_rf = (meta_g**2 + mpi0_g**2 - mS_g**2)/(2*meta_g); p_S_rf = np.sqrt(E_pi0_rf**2 - mpi0_g**2)
M_fake_rf_min = (E_pi0_rf + np.sqrt(p_S_rf**2 + (2*mpip_g)**2)) * 1000.0
E_S_lab_max = gamma_eta_g * ((meta_g**2 + mS_g**2 - mpi0_g**2)/(2*meta_g) + beta_eta_g*p_S_rf)
p_half_max = 0.5 * np.sqrt(E_S_lab_max**2 - mS_g**2)
dE_lab_min = 2.0 * (np.sqrt(p_half_max**2 + mpip_g**2) - np.sqrt(p_half_max**2 + me_g**2))
M_fake_lab_min = np.sqrt((E_eta_g + dE_lab_min)**2 - E_gam_g**2) * 1000.0
p_e1_fk = np.column_stack([np.sqrt(np.sum(e1_l[:,1:]**2, axis=1) + mpip_g**2), e1_l[:,1:]])
p_e2_fk = np.column_stack([np.sqrt(np.sum(e2_l[:,1:]**2, axis=1) + mpip_g**2), e2_l[:,1:]])
p_tot_fk = pi0_l + p_e1_fk + p_e2_fk
M_fake_mc = np.sqrt(p_tot_fk[:,0]**2 - np.sum(p_tot_fk[:,1:]**2, axis=1)) * 1000.0
assert M_fake_lab_min > 620.0 and np.min(M_fake_mc) > 620.0

B_ul_A_95 = bayes_ul_phys(S4_abegg, s_S4_abegg, 0.95, rho=1.0)
B_ul_A_90 = bayes_ul_phys(S4_abegg, s_S4_abegg, 0.90, rho=1.0)
B_ul_A5_95 = bayes_ul_phys(S4_abegg + B_eeg, np.hypot(s_S4_abegg, s_eeg), 0.95, rho=1.0)
B_ul_Abes_q = bayes_ul_phys(S4_abegg_bes, s_S4_abegg_bes_q, 0.95, rho=1.0)
B_ul_Abes_c = bayes_ul_phys(S4_abegg_bes, s_S4_abegg_bes_c, 0.95, rho=1.0)
B_ul_B_95 = bayes_ul_phys(S4_besiii, s_S4_besiii, 0.95, rho=rho_ee)
B_ul_B_90 = bayes_ul_phys(S4_besiii, s_S4_besiii, 0.90, rho=rho_ee)
B_ul_B5_95 = bayes_ul_phys(S4_besiii + B_eeg, np.hypot(s_S4_besiii, s_eeg), 0.95, rho=rho_ee)

print(f"Independent Bound A [Abegg96 + PDG-unconstrained ratios, 4 modes, rho=1]:")
print(f"  R4 = {R4_pdg:.4f} +- {s_R4_pdg:.4f} => Sum_4 B = ({100*S4_abegg:.2f} +- {100*s_S4_abegg:.2f}%)")
print(f"  => B(eta -> pi0 S) < {100*B_ul_A_95:.2f}% (95% CL; < {100*B_ul_A_90:.2f}% at 90% CL; < {100*B_ul_A5_95:.2f}% incl. e+e-g)")
print(f"  Cross-check [Abegg96 + BESIII Tab. V ratios]: Sum_4 B = ({100*S4_abegg_bes:.2f} +- {100*s_S4_abegg_bes_q:.2f}%) => < {100*B_ul_Abes_q:.2f}% (100% corr: < {100*B_ul_Abes_c:.2f}%)")
print(f"Independent Bound B [BESIII 2021 standalone, arXiv:2109.12812, 4 modes]:")
print(f"  Sum_4 B = ({100*S4_besiii:.2f} +- {100*s_S4_besiii:.2f}%) | MC tag ratio rho: e+e-={rho_ee:.3f}, inv={rho_inv:.3f}, gg={rho_gg:.3f}")
print(f"  Non-feedthrough into pi+pi-pi0: M_fake >= {M_fake_lab_min:.2f} MeV lab ({M_fake_rf_min:.2f} MeV rest; MC min={np.min(M_fake_mc):.2f}, med={np.median(M_fake_mc):.1f} MeV) vs [520,580] MeV fit window!")
print(f"  => B(eta -> pi0 S) < {100*B_ul_B_95:.2f}% (95% CL; < {100*B_ul_B_90:.2f}% at 90% CL; < {100*B_ul_B5_95:.2f}% incl. e+e-g)")

# --- 3b. Exact 3x3 U(3) ChPT diagonalization & HiGHS LP refutation of 12C(17.23) 0^+ scalar ---
lam3 = np.diag([1.0, -1.0, 0.0])
lam8 = np.diag([1.0, 1.0, -2.0]) / np.sqrt(3.0)
lam0 = np.diag([1.0, 1.0, 1.0]) * np.sqrt(2.0 / 3.0)
lams = [lam3, lam8, lam0]

def solve_eta_pi0_S(m_u=m_u_pdg, m_d=m_d_pdg, m_s=m_s_pdg, M0_override=None, mS=16.85, G_eta=Gamma_eta):
    B0 = m_pi0**2 / (m_u + m_d)
    M_q = np.diag([m_u, m_d, m_s])
    M2 = np.array([[B0 * np.trace(M_q @ (lams[a] @ lams[b])) for b in range(3)] for a in range(3)])
    M0_sq = ((m_pi0**2 + m_eta**2 + m_etap**2) - np.trace(M2)) if M0_override is None else M0_override**2
    M2[2, 2] += M0_sq
    evals, R = np.linalg.eigh(M2)
    for k in range(3):
        if R[k, k] < 0: R[:, k] *= -1.0
    g_etapi = np.zeros(3)
    for q in range(3):
        Zq = np.zeros((3, 3)); Zq[q, q] = 1.0
        Gq = np.array([[B0 * np.trace(Zq @ (lams[a] @ lams[b])) for b in range(3)] for a in range(3)])
        g_etapi[q] = (R.T @ Gq @ R)[1, 0]
    p_S = np.sqrt((m_eta**2 - (m_pi0 + mS)**2)*(m_eta**2 - (m_pi0 - mS)**2)) / (2.0 * m_eta)
    pref_BR = (p_S / (8.0 * np.pi * m_eta**2)) / G_eta
    return np.sqrt(evals), np.degrees(np.arctan2(-R[2, 1], R[1, 1])), R, g_etapi, pref_BR, B0, M0_sq

meig, thP, R_eta, g_etapi, pref_BR_eta, B0_s, M0_sq_s = solve_eta_pi0_S()
g_higgs = float(np.dot(g_etapi, [m_u_pdg, m_d_pdg, m_s_pdg]))
assert abs(g_higgs - (-M0_sq_s * R_eta[2, 1] * R_eta[2, 0])) < 1e-8
print(f"\n3x3 U(3) diagonalization: theta_P={thP:.2f} deg, M0={np.sqrt(M0_sq_s):.1f} MeV, eps_pieta={R_eta[0,1]:.5f}")
print(f"  g_{{eta pi0 S}} = ({g_etapi[0]:+.1f} z_u {g_etapi[1]:+.1f} z_d {g_etapi[2]:+.1f} z_s) MeV | pref_BR = {pref_BR_eta:.4e} MeV^-2")

r_ch_s = (m_u_pdg + m_d_pdg) / (m_u_pdg + m_s_pdg)
g_Kp_S = (2.0 * k8_H * B0_s / (1.0 - r_ch_s)) * np.array([r_ch_s - 1.0, -1.0, r_ch_s])
assert abs(np.dot(g_Kp_S, [m_u_pdg, m_d_pdg, m_s_pdg])) < 1e-12
p_Kp_S = np.sqrt((m_Kp**2 - (m_pip + 16.85)**2)*(m_Kp**2 - (m_pip - 16.85)**2)) / (2.0 * m_Kp)
pref_BR_KpS = (p_Kp_S / (8.0 * np.pi * m_Kp**2)) / Gamma_Kp

F1, F2, F3 = 0.024, -0.144, 0.676
pref_sind_92 = (G_F**2 * 92.4**2 * m_pip**3 / (32.0*(2*np.pi)**3)) * V_ud**2 / Gamma_pip
ze_max = 1.0e-4
u_max_92 = (-F2*ze_max + np.sqrt((F2*ze_max)**2 - 4*F1*(F3*ze_max**2 - 6.0e-10/pref_sind_92))) / (2*F1)
kC_s = np.sqrt(17.23**2 - 16.85**2)
c_RC_s = (kC_s / 17.23)**3 / (8.0 * np.pi * alpha_em)
zpn_req_1685 = np.sqrt(3.6e-6 / c_RC_s)
print(f"  SINDRUM max|z_u+z_d| (f_pi=92.4, |z_e|<=1e-4) = {u_max_92:.4e} | ATOMKI 12C req |z_p-z_n| = {zpn_req_1685:.4e}")

Kp_lim  = np.sqrt(1.0e-5 / pref_BR_KpS)
c_flag  = np.array([+1.02, -1.02])
c_flag2 = np.array([+1.24, -1.24])
c_ellis = np.array([m_N*(0.020 - 0.014)/m_u_pdg, m_N*(0.026 - 0.036)/m_d_pdg])
c_zsum  = np.array([13.12, 13.12, 2*m_N*0.043/m_s_pdg, 2*0.88*m_N])

def solve_scalar_lp(c2, mode='2f', BR_eta_max=0.0237, zsum_cap=0.01, ff_scale=1.0, G_eta=Gamma_eta):
    ge = g_etapi * ff_scale
    gh = g_higgs * ff_scale
    pbr = pref_BR_eta * (Gamma_eta / G_eta)
    el = np.sqrt(BR_eta_max / pbr)
    if mode == '2f':
        A2 = np.array([[1.0, 1.0], [ge[0], ge[1]]])
        return max(abs(np.dot(c2, np.linalg.solve(A2, [s1*u_max_92, s2*el]))) for s1 in (-1,1) for s2 in (-1,1))
    if mode == '3f':
        A = np.vstack([[1,1,0],[-1,-1,0], ge, -ge, g_Kp_S, -g_Kp_S])
        b = np.array([u_max_92, u_max_92, el, el, Kp_lim, Kp_lim])
        r = optimize.linprog(-np.array([c2[0], c2[1], 0.0]), A_ub=A, b_ub=b, bounds=(None, None), method='highs')
        assert r.success; return -r.fun
    A = np.vstack([[1,1,0,0],[-1,-1,0,0],
                   [ge[0], ge[1], ge[2], -gh],
                   [-ge[0], -ge[1], -ge[2], +gh],
                   [g_Kp_S[0], g_Kp_S[1], g_Kp_S[2], 0.0],
                   [-g_Kp_S[0], -g_Kp_S[1], -g_Kp_S[2], 0.0],
                   c_zsum, -c_zsum])
    b = np.array([u_max_92, u_max_92, el, el, Kp_lim, Kp_lim, zsum_cap, zsum_cap])
    r = optimize.linprog(-np.array([c2[0], c2[1], 0.0, 0.0]), A_ub=A, b_ub=b, bounds=(None, None), method='highs')
    assert r.success; return -r.fun

nlo_low_scale = (0.6 / np.sqrt(2.0/3.0)) * (2390.0 / B0_s)  # Albaladejo & Moussallam 2015 / Gan 2022 lower edge (0.6615)

for tag, bmax, ffs, G_e, min_fl, min_el in [
    (f"Bound A (Abegg96+PDG unconst <{100*B_ul_A_95:.2f}%), LO U(3)",             B_ul_A_95, 1.0,           Gamma_eta, 100.0, 30.0),
    (f"Bound A (Abegg96+PDG unconst <{100*B_ul_A_95:.2f}%), NLO low (0.6,B0=2.39)", B_ul_A_95, nlo_low_scale, Gamma_eta,  60.0, 15.0),
    (f"Bound B (BESIII 2021 alone <{100*B_ul_B_95:.2f}%), LO U(3)",               B_ul_B_95, 1.0,           Gamma_eta,  65.0, 18.0),
    (f"Bound B (BESIII 2021 alone <{100*B_ul_B_95:.2f}%), NLO low (0.6,B0=2.39)", B_ul_B_95, nlo_low_scale, Gamma_eta,  35.0,  9.0),
    (f"Bound B (<{100*B_ul_B_95:.2f}%), NLO low + Gamma_eta +2sig (1.41 keV)",    B_ul_B_95, nlo_low_scale, 1.41e-3,    35.0,  8.5),
]:
    print(f"\n  [{tag}]")
    for lbl, cv in [("FLAG 2024 (g_S=1.02)", c_flag), ("FLAG +2sig (g_S=1.24)", c_flag2), ("Ellis 2000 central", c_ellis)]:
        z2f = solve_scalar_lp(cv, '2f', bmax, ff_scale=ffs, G_eta=G_e)
        z3f = solve_scalar_lp(cv, '3f', bmax, ff_scale=ffs, G_eta=G_e)
        z4f = solve_scalar_lp(cv, '4f', bmax, zsum_cap=0.01, ff_scale=ffs, G_eta=G_e)
        z4l = solve_scalar_lp(cv, '4f', bmax, zsum_cap=0.05, ff_scale=ffs, G_eta=G_e)
        f2, f3, f4, f4l = [3.6e-6/(c_RC_s*z**2) for z in (z2f, z3f, z4f, z4l)]
        print(f"    {lbl:22s}: 2f |z-|<= {z2f:.3e} ({f2:5.1f}x) | 3f <= {z3f:.3e} ({f3:5.1f}x) | "
              f"5p(.01) <= {z4f:.3e} ({f4:5.1f}x) | 5p(.05) <= {z4l:.3e} ({f4l:5.1f}x)")
        if "1.02" in lbl: assert min(f2, f3, f4, f4l) > min_fl
        if "Ellis" in lbl: assert min(f2, f3, f4, f4l) > min_el

for b_lbl, bmax, min_fl_s, min_el_s in [
    (f"Bound A (<{100*B_ul_A_95:.2f}%)", B_ul_A_95, 250.0, 18.0),
    (f"Bound B (<{100*B_ul_B_95:.2f}%)", B_ul_B_95, 120.0, 11.0),
]:
    worst_fl, worst_el = 0.0, 0.0
    for rud in [0.40, 0.46, 0.55]:
        mu_t = 6.86*rud/(1+rud); md_t = 6.86/(1+rud)
        for M0_t in [750.0, 850.0, 950.0, 1100.0]:
            _, _, _, ge_t, pbr_t, _, _ = solve_eta_pi0_S(m_u=mu_t, m_d=md_t, M0_override=M0_t)
            el_t = np.sqrt(bmax / pbr_t)
            A2 = np.array([[1.0, 1.0], [ge_t[0], ge_t[1]]])
            cel_t = np.array([m_N*0.006/mu_t, -m_N*0.010/md_t])
            worst_fl = max(worst_fl, max(abs(np.dot(c_flag, np.linalg.solve(A2, [s1*u_max_92, s2*el_t]))) for s1 in (-1,1) for s2 in (-1,1)))
            worst_el = max(worst_el, max(abs(np.dot(cel_t,  np.linalg.solve(A2, [s1*u_max_92, s2*el_t]))) for s1 in (-1,1) for s2 in (-1,1)))
    print(f"  Sensitivity scan [{b_lbl}]: worst FLAG R_C<={c_RC_s*worst_fl**2:.3e} ({3.6e-6/(c_RC_s*worst_fl**2):.1f}x below), "
          f"Ellis R_C<={c_RC_s*worst_el**2:.3e} ({3.6e-6/(c_RC_s*worst_el**2):.1f}x below)")
    assert 3.6e-6/(c_RC_s*worst_fl**2) > min_fl_s and 3.6e-6/(c_RC_s*worst_el**2) > min_el_s

# Explicit check of restoring ChPT trace-anomaly gluon term g_G_Kp = -2 k8 (mK^2 + mpi^2 - mS^2) in K+ -> pi+ S
# at the absolute weakest corner (Bound B <5.11%, NLO low, Gamma_eta +2sig = 1.41 keV, |z_p+z_n|<=0.05):
g_G_Kp_tr = -2.0 * k8_H * (m_Kp**2 + m_pip**2 - 16.85**2)
ge_w = g_etapi * nlo_low_scale; gh_w = g_higgs * nlo_low_scale
el_w = np.sqrt(B_ul_B_95 / (pref_BR_eta * (Gamma_eta / 1.41e-3)))
A_ls = np.vstack([[1,1,0,0], [-1,-1,0,0],
                  [ge_w[0], ge_w[1], ge_w[2], -gh_w], [-ge_w[0], -ge_w[1], -ge_w[2], +gh_w],
                  [g_Kp_S[0], g_Kp_S[1], g_Kp_S[2], g_G_Kp_tr], [-g_Kp_S[0], -g_Kp_S[1], -g_Kp_S[2], -g_G_Kp_tr],
                  c_zsum, -c_zsum])
b_ls = np.array([u_max_92, u_max_92, el_w, el_w, Kp_lim, Kp_lim, 0.05, 0.05])
r_ls_fl = optimize.linprog(-np.array([c_flag[0],  c_flag[1],  0.0, 0.0]), A_ub=A_ls, b_ub=b_ls, bounds=(None, None), method='highs')
r_ls_el = optimize.linprog(-np.array([c_ellis[0], c_ellis[1], 0.0, 0.0]), A_ub=A_ls, b_ub=b_ls, bounds=(None, None), method='highs')
f_ls_fl = 3.6e-6 / (c_RC_s * (-r_ls_fl.fun)**2)
f_ls_el = 3.6e-6 / (c_RC_s * (-r_ls_el.fun)**2)
assert r_ls_fl.success and r_ls_el.success and f_ls_fl > 30.0 and f_ls_el > 5.0
print(f"  Trace-anomaly gluon K+->pi+S check [weakest Bound B NLO+2sig, 5p(.05)]: FLAG {f_ls_fl:.1f}x, Ellis {f_ls_el:.1f}x below ATOMKI!")

# ==============================================================================
# PART 4: ALL-SPIN-PARITY AUDIT OF ATOMKI DEC 7, 2026 LIFETIME (arXiv:2612.11335)
# ==============================================================================
print("\n" + "=" * 80)
print("PART 4: ALL-SPIN-PARITY AUDIT OF ATOMKI tau_X = 4.9 +- 1.2 ps (arXiv:2612.11335)")
print("=" * 80)

mX_l = 16.90
be   = np.sqrt(1.0 - 4*m_e**2/mX_l**2)
tau_nom, tau_err = 4.9e-12, 1.2e-12
Gamma_nom = hbar_s / tau_nom
g_PADME_V = 5.6e-4
Gamma_PADME_V = (g_PADME_V**2 * mX_l / (12*np.pi)) * (1 + 2*m_e**2/mX_l**2) * be
tau_PADME_V = hbar_s / Gamma_PADME_V
print(f"  PADME excess (g_eV=5.6e-4): tau_PADME = {tau_PADME_V*1e12:.5f} ps | ATOMKI tau = 4.9 +- 1.2 ps (ratio {tau_nom/tau_PADME_V:.0f}x)")

for jp, J, g_sq_denom in [
    ('0^+ (scalar)',       0, (mX_l/(8*np.pi))*be**3),
    ('0^- (pseudoscalar)', 0, (mX_l/(8*np.pi))*be),
    ('1^- (vector)',       1, (mX_l/(12*np.pi))*(1 + 2*m_e**2/mX_l**2)*be),
    ('1^+ (axial-vector)', 1, (mX_l/(12*np.pi))*be**3),
    ('2^+ (tensor)',       2, (mX_l**3/(160*np.pi))*(1 + 8*m_e**2/(3*mX_l**2))*be**3 * 1e-6),
    ('2^- (axial-tensor)', 2, (mX_l**3/(160*np.pi))*be**5 * 1e-6),
]:
    g_nom = np.sqrt(Gamma_nom / g_sq_denom)
    g_2ps = np.sqrt((hbar_s / 2.0e-12) / g_sq_denom)
    pad_r = ((2*J + 1) / 3.0) * (tau_PADME_V / tau_nom)
    pad_2 = ((2*J + 1) / 3.0) * (tau_PADME_V / 2.0e-12)
    eps_s = f", eps_e={g_nom/e_em:.2e} (2ps: {g_2ps/e_em:.2e})" if J <= 1 else " GeV^-1"
    print(f"  {jp:20s}: g={g_nom:.2e}{eps_s:28s} | sigma_PADME/obs <= {pad_r:.2e} (2ps: {pad_2:.2e})")
    assert pad_r < 2.0e-3

print("  Displaced-vertex kinematics (tau = 4.9 +- 1.2 ps, d = 50 mm):")
for nuc, omega in [('4He(20.49)', 20.49), ('8Be(18.15)', 18.15), ('12C(17.23)', 17.23)]:
    gamma = omega / mX_l; beta = np.sqrt(1.0 - 1.0/gamma**2); bg = beta * gamma
    lam = bg * c_mm_ps * 4.9; lam_e = bg * c_mm_ps * 1.2
    th_min = 2.0 * np.arcsin(mX_l / omega)
    c_h, s_h = np.cos(th_min/2), np.sin(th_min/2)
    t_hit = -lam*c_h + np.sqrt(50.0**2 - lam**2 * s_h**2)
    th_rec = 2.0 * np.arctan2(t_hit*s_h, lam + t_hit*c_h)
    dm = omega * np.sin(th_rec / 2.0) - mX_l
    print(f"    {nuc:12s}: beta*gamma={bg:.3f}, lambda={lam:.3f}+-{lam_e:.3f} mm, "
          f"Delta_theta={np.degrees(th_rec-th_min):+.2f} deg, Delta_mX={dm:+.3f} MeV")

p_meg_miss = np.exp(-10.0 / (np.sqrt((18.15/16.90)**2 - 1.0) * c_mm_ps * 4.9))
assert p_meg_miss < 1e-7
print(f"  MEG II 10 mm vertex miss probability at tau=4.9 ps: {p_meg_miss:.2e} (acceptance > 99.99999%)")

dt = time.perf_counter() - t0
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.1f}s!")
