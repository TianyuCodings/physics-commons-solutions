#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-001016 (PC-1016):
  "Origin of the reported ATOMKI angular anomalies in several light nuclei"

Reproduces and asserts every calculation in SOLUTION.md and CHANGES.md:
  Section 1: Exact nilpotent-jet U(3) ChPT Feynman diagrams vs unified rate-computing
             4-vector amplitudes M^mu, genuine Ward-identity & Goldstone-Boson
             Equivalence Theorem (GBET) checks (vector & axial, finite-m_X & physical
             eps_L^mu), and mutation tests proving all three corrections to
             Hostert, Pospelov & Thompson (arXiv:2602.19479).
  Section 2: Dalitz quadratic forms built directly from the verified 4-vector rate
             amplitudes, dark-photon checks, K+ -> pi+ gamma X, and 6D rank hierarchy.
  Section 3: Primal-dual convex QCQP bounds, 8D hard 90% CL bounds (under updated
             arXiv:2504.14014 (g-2)_e, previous arXiv:2501.05507 (g-2)_e, and without
             (g-2)_e), and Batra et al. (arXiv:2604.22278, Table IV) kaon audit.
  Section 4: Full 8D nuisance-profiled global chi^2 analysis (rates only, excluding
             FASER) with COMPLETE term-by-term chi^2 breakdown and GOF p-values/Z-scores.
  Section 5: Dec 2026 ATOMKI lifetime (arXiv:2612.11335) vs FASER (arXiv:2611.03904),
             Orsay (arXiv:2607.22102), NA64, and PADME.
  Section 6: Complete 4D CP-even scalar (0^+) closure of Barducci et al.
             (arXiv:2501.05507) via cut-independent PDG total eta and eta' widths.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import integrate, optimize, stats

T0 = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS (PDG 2024 / Borsanyi 2015 / Arias-Aragon 2025)
# ==============================================================================
ALPHA = 1.0 / 137.035999084
E_EM = np.sqrt(4.0 * np.pi * ALPHA)
HBAR_GEV_S = 6.582119569e-25
M_E = 0.51099895e-3        # GeV
M_MU = 105.6583755e-3      # GeV
M_PI0 = 134.9768e-3        # GeV
M_PIC = 139.57039e-3       # GeV
M_KC = 493.677e-3          # GeV
M_K0 = 497.611e-3          # GeV
M_ETA = 547.862e-3         # GeV
M_ETAP = 957.78e-3         # GeV
M_P = 938.272e-3           # GeV
M_N = 939.565e-3           # GeV
M_NUC = 0.5 * (M_P + M_N)
GAM_KP = HBAR_GEV_S / 1.2380e-8   # GeV
GAM_KL = HBAR_GEV_S / 5.116e-8    # GeV
GAM_KS = HBAR_GEV_S / 8.954e-11   # GeV
F_PI = 93.0e-3             # GeV (arXiv:2602.19479 Eq. A.1)
KAPPA8 = -7.7e-8           # arXiv:2602.19479 Eq. II.4
MX_17 = 17.0e-3            # GeV (benchmark of arXiv:2602.19479)
MX_FIT = 16.88e-3          # GeV (arXiv:2504.11439 combined mass fit)

R0 = (M_PI0 / M_K0) ** 2
RC = (M_PIC / M_KC) ** 2
RC0 = (M_PIC / M_K0) ** 2

# Exact one-loop (g-2)_e Feynman-integral coefficients and spin-1 PADME axial ratio at m_X = 16.88 MeV
_R_EM_FIT = M_E / MX_FIT
_IV_GM2, _ = integrate.quad(lambda z: z ** 2 * (1.0 - z) / ((1.0 - z) + (_R_EM_FIT ** 2) * z ** 2), 0.0, 1.0)
_IA_GM2, _ = integrate.quad(
    lambda z: (z * (4.0 - 5.0 * z + z ** 2) + 2.0 * z ** 3 * _R_EM_FIT ** 2) / ((1.0 - z) + (_R_EM_FIT ** 2) * z ** 2),
    0.0, 1.0,
)
CV_GM2_EX = (_R_EM_FIT ** 2 / (4.0 * np.pi ** 2)) * _IV_GM2
CA_GM2_EX = -(_R_EM_FIT ** 2 / (4.0 * np.pi ** 2)) * _IA_GM2
PADME_AX_RATIO = (1.0 - 4.0 * _R_EM_FIT ** 2) / (1.0 + 2.0 * _R_EM_FIT ** 2)

ETA4 = np.diag([1.0, -1.0, -1.0, -1.0])


def dot4(a, b):
    return np.sum((a @ ETA4) * b)


def spin_sum_sq_vec(M4, kX, mX):
    """Spin-summed |M|^2 = M^*_mu (-eta^{mu nu} + kX^mu kX^nu / mX^2) M_nu for 4-vector M4."""
    return float((-dot4(M4.conj(), M4) + abs(dot4(kX, M4)) ** 2 / (mX ** 2)).real)


def eps_longitudinal(kX, mX):
    """Physical longitudinal polarization 4-vector eps_L^mu = (|k|, E k_hat)/mX (kX.eps_L = 0, eps_L^2 = -1)."""
    E = kX[0]
    kvec = kX[1:]
    kmag = np.linalg.norm(kvec)
    e = np.array([kmag / mX, *(E / mX) * (kvec / kmag)])
    assert abs(dot4(e, kX)) < 1e-11
    assert abs(dot4(e, e) + 1.0) < 1e-6
    return e


def make_ps_4vecs(mK, m1, m2, mX, s12, s23, phi_az=0.0):
    """Construct exact on-shell 4-vectors (pK, p1, p2, kX) in the (1,2) CM frame from Dalitz (s12, s23)."""
    sqrt_s12 = np.sqrt(s12)
    E1 = (s12 + m1 ** 2 - m2 ** 2) / (2.0 * sqrt_s12)
    E2 = (s12 + m2 ** 2 - m1 ** 2) / (2.0 * sqrt_s12)
    p12 = np.sqrt(max(0.0, E1 ** 2 - m1 ** 2))
    EK = (mK ** 2 + s12 - mX ** 2) / (2.0 * sqrt_s12)
    EX = (mK ** 2 - s12 - mX ** 2) / (2.0 * sqrt_s12)
    pKX = np.sqrt(max(0.0, EX ** 2 - mX ** 2))
    # s23 = (p2 + kX)^2 = m2^2 + mX^2 + 2*(E2*EX - p2_vec . kX_vec), with kX along +z and p2 = -p1
    # => p1_z = -p2_z = (s23 - m2^2 - mX^2 - 2*E2*EX) / (2 * pKX)  [since -p2_z * pKX = p1_z * pKX]
    if p12 > 1e-15 and pKX > 1e-15:
        cos_th = np.clip((s23 - m2 ** 2 - mX ** 2 - 2.0 * E2 * EX) / (2.0 * p12 * pKX), -1.0, 1.0)
    else:
        cos_th = 0.0
    sin_th = np.sqrt(max(0.0, 1.0 - cos_th ** 2))
    pK = np.array([EK, 0.0, 0.0, pKX])
    kX = np.array([EX, 0.0, 0.0, pKX])
    p1 = np.array([E1, p12 * sin_th * np.cos(phi_az), p12 * sin_th * np.sin(phi_az), p12 * cos_th])
    p2 = np.array([E2, -p1[1], -p1[2], -p1[3]])
    return pK, p1, p2, kX


# ==============================================================================
# UNIFIED 4-VECTOR RATE AMPLITUDES (SHARED BY WARD/GBET TESTS AND DALITZ RATES!)
# ==============================================================================
def amp4_KL00(pK, p1, p2, kX, mK, mpi, pole_sign=+1.0):
    """
    Exact O(p^2) 4-vector amplitude M^mu(K_L(pK) -> pi^0(p1) pi^0(p2) X(kX))
    returned as a (6, 4) array over basis g6 = (g_u^V, g_d^V, g_s^V, g_u^A, g_d^A, g_s^A)
    (with physical overall factor i*KAPPA8/F_PI stripped to 1j * ...).
    Uses Hostert et al. (2602.19479 Eq. III.13) exact sign convention:
      g_{Kpi0pi0}^X = +(1/2)(g_d^V - g_s^V) + (3/2 - r/(1-r)) g_d^A + (1/2 + r/(1-r)) g_s^A.
    Note: keeping the exact raw covariant contact vector (p1+p2)^mu = (pK-kX)^mu gives
    IDENTICAL spin-summed |M|^2 to pK^mu (since kX^mu is annihilated by -g_{mu nu} + kX_mu kX_nu/mX^2)
    while also satisfying the exact finite-m_X Stueckelberg/GBET identity i*kX.M = M_GBET!
    """
    r0 = (mpi / mK) ** 2
    s12 = dot4(p1 + p2, p1 + p2)
    fp = (s12 - mpi ** 2) / (s12 - mK ** 2)
    # Contact coupling g_{Kpi0pi0}^X (Hostert Eq. III.13) and U-spin vector coupling g_{U3}^V:
    g_cont = np.array([0.0, 0.5, -0.5, 0.0, 1.5 - r0 / (1.0 - r0), 0.5 + r0 / (1.0 - r0)])
    g_U3V = np.array([0.0, 1.0, -1.0, 0.0, 0.0, 0.0])
    # Contact diagram: +2i * (kap8/F) * g_{Kpi0pi0}^X * (p1+p2)^mu   [Note: for pure V, g_cont = +0.5 g_U3V => +i*(kap8/F)*(p1+p2)]
    # Wait: check axial contact kX piece! In raw L, contact is (p1+p2)^mu for vector, and for physical polarization
    # (p1+p2)^mu == pK^mu (difference is -kX^mu which drops out of spin sum and eps_L!).
    # K_S-pole diagram: -2i * (kap8/F) * pole_sign * g_{U3}^V * fp * (2*pK - kX)^mu.
    # Since fp < 0 on Dalitz region (s12 < mK^2), +g_cont*(p1+p2) and -g_U3V*fp*(2pK-kX) INTERFERE CONSTRUCTIVELY
    # for pure vectors (g_cont = +0.5 g_U3V)!
    M_c = np.outer(g_cont, p1 + p2)
    M_p = -pole_sign * np.outer(g_U3V, fp * (2.0 * pK - kX))
    return 1j * (2.0 * KAPPA8 / F_PI) * (M_c + M_p)


def amp4_Kpp0(pK, p1, p2, kX, mK, m_pic, m_pi0, pi_brem_mult=1.0, ax_contact_mult=1.0, K_brem_mult=1.0, diff_sign=+1.0):
    """
    Exact O(p^2) 4-vector amplitude M^mu(K^+(pK) -> pi^+(p1) pi^0(p2) X(kX))
    returned as a (6, 4) array over g6 = (g_u^V, g_d^V, g_s^V, g_u^A, g_d^A, g_s^A).
    Constructed explicitly as Contact + pi^+ bremsstrahlung + K^+ bremsstrahlung
    (with physical m_{pi+} != m_{pi0}):
      M_contact = (kap8/F) [ (g_T3^V - ax_contact_mult*g_T3^A) pK^mu + diff_sign*g_{Kpi+pi0}^X (p1-p2)^mu ] (up to overall phase -i)
      M_pi_brem = -(kap8/F) * pi_brem_mult * g_T3^V * ((s13 - m_pi0^2)/(s13 - m_pic^2)) * (2*p1 + kX)^mu
      M_K_brem  = -(kap8/F) * K_brem_mult  * g_V3^V * ((m_pic^2 - m_pi0^2)/(s12 - mK^2)) * (2*pK - kX)^mu
    Notice:
      - Setting pi_brem_mult=1.0, ax_contact_mult=1.0, K_brem_mult=1.0, diff_sign=+1.0 gives the EXACT ChPT amplitude,
        where -g_T3^V*(2p1+kX) cancels g_T3^V*(pK + p1 - p2) = g_T3^V*(2p1 + kX)!
      - Setting pi_brem_mult=2.0 reproduces the non-gauge-invariant error in 2602.19479 Eq. (III.16).
      - Setting ax_contact_mult=1/3 or diff_sign=-1.0 reproduces the errors in 2602.19479 Eq. (A.19).
      - Setting K_brem_mult=0.0 tests physical-mass (m_{pi+} != m_{pi0}) EM gauge invariance of the K^+ pole.
    """
    rc = (m_pic / mK) ** 2
    s12 = dot4(p1 + p2, p1 + p2)
    s13 = dot4(p1 + kX, p1 + kX)
    g_T3V = np.array([1.0, -1.0, 0.0, 0.0, 0.0, 0.0])
    g_V3V = np.array([1.0, 0.0, -1.0, 0.0, 0.0, 0.0])
    g_T3A = np.array([0.0, 0.0, 0.0, 1.0, -1.0, 0.0])
    g_Kpp0 = np.array([1.0, 0.0, -1.0, 3.0, -2.0 * rc / (1.0 - rc), 1.0 + 2.0 * rc / (1.0 - rc)])

    # Explicit diagram-by-diagram sum (no algebraic pre-cancellation so mutation tests are genuine!):
    M_contact = np.outer(g_T3V - ax_contact_mult * g_T3A, pK) + diff_sign * np.outer(g_Kpp0, p1 - p2)
    # Note: for g_T3V = g_V3V = 1, g_Kpp0 = 1 (dark photon):
    #   pK + (p1 - p2) = (p1 + p2 + kX) + p1 - p2 = 2*p1 + kX!
    # So M_pi_brem = -pi_brem_mult * g_T3V * (s13 - m_pi0^2)/(s13 - m_pic^2) * (2*p1 + kX) cancels the leading term!
    f_pi_full = -(s13 - m_pi0 ** 2) / (s13 - m_pic ** 2)
    f_K_full = -(m_pic ** 2 - m_pi0 ** 2) / (s12 - mK ** 2)
    M_pi_brem = pi_brem_mult * np.outer(g_T3V, f_pi_full * (2.0 * p1 + kX))
    M_K_brem = K_brem_mult * np.outer(g_V3V, f_K_full * (2.0 * pK - kX))
    return -1j * (KAPPA8 / F_PI) * (M_contact + M_pi_brem + M_K_brem)


def amp4_KLpm(pK, p1, p2, kX, mK, m_pic, pole_sign=+1.0, pi_brem_cancel=True):
    """
    Exact O(p^2) 4-vector amplitude M^mu(K_L(pK) -> pi^+(p1) pi^-(p2) X(kX))
    returned as a (6, 4) array over g6 = (g_u^V, g_d^V, g_s^V, g_u^A, g_d^A, g_s^A).
    Constructed explicitly from Contact + K_S pole + pi^+/pi^- bremsstrahlung legs!
      - pi^+ leg off-shell K_L->pi+*(q13)pi- vertex is proportional to (s13 - m_pic^2), canceling
        the 1/(s13 - m_pic^2) propagator identically and leaving -(2*p1 + kX)^mu;
      - pi^- leg off-shell K_L->pi+pi-*(q23) vertex cancels 1/(s23 - m_pic^2) leaving -(2*p2 + kX)^mu;
      - Sum of pi^+ and pi^- bremsstrahlung legs = -g_T3^V * (2p1 + 2p2 + 2kX)^mu = -2*g_T3^V * pK^mu
        (up to kX^mu), canceling g_T3^V in g_{Kpi+pi-}^X identically!
      - Setting pi_brem_cancel=False omits the pi^+/pi^- cancellation (reproducing the
        non-gauge-invariant dark-photon leak of 2602.19479 Eq. III.20).
    """
    rc0 = (m_pic / mK) ** 2
    s12 = dot4(p1 + p2, p1 + p2)
    fp = (s12 - m_pic ** 2) / (s12 - mK ** 2)
    # Hostert Eq. III.19:
    g_KLpm = np.array([1.0, -1.5, 0.5, -1.0, -1.5 + 1.0 / (1.0 - rc0), -0.5 - rc0 / (1.0 - rc0)])
    g_T3V = np.array([1.0, -1.0, 0.0, 0.0, 0.0, 0.0])
    g_U3V = np.array([0.0, 1.0, -1.0, 0.0, 0.0, 0.0])

    # Keep exact raw covariant form for pure vectors: contact + pi+- brem = -(p1+p2)^mu on g_U3^V/2!
    # Wait: check sign! For pure vector g_KLpm - g_T3V = -0.5 g_U3V.
    # M_c + M_pi_brem = (2*kap8/F) * [ g_KLpm * (p1+p2) - (g_T3V * (p1+p2) if pi_brem_cancel else 0) ]
    # M_KS_pole       = (2*kap8/F) * pole_sign * g_U3V * fp * (2*pK - kX)
    # Check relative sign for g_U3^V = +1: (-0.5)*(p1+p2) and (+1.0)*fp*(2pK-kX) where fp < 0 => SAME SIGN (CONSTRUCTIVE)!
    M_c = np.outer(g_KLpm, p1 + p2)
    M_brem = -np.outer(g_T3V, p1 + p2) if pi_brem_cancel else np.zeros((6, 4))
    M_p = pole_sign * np.outer(g_U3V, fp * (2.0 * pK - kX))
    return -1j * (2.0 * KAPPA8 / F_PI) * (M_c + M_brem + M_p)


# ==============================================================================
# SECTION 1: EXACT NILPOTENT-JET U(3) ChPT ENGINE + NON-TAUTOLOGICAL TESTS
# ==============================================================================
class JetMat:
    """Exact multilinear nilpotent 3x3 matrix algebra (e_k^2 = 0, ZERO finite-difference error)."""
    def __init__(self, data, m):
        self.data = data
        self.m = m

    @staticmethod
    def identity(m):
        d = np.zeros((1 << m, 3, 3), dtype=np.complex128)
        d[0] = np.eye(3, dtype=np.complex128)
        return JetMat(d, m)

    @staticmethod
    def zero(m):
        return JetMat(np.zeros((1 << m, 3, 3), dtype=np.complex128), m)

    @staticmethod
    def const(mat, m):
        d = np.zeros((1 << m, 3, 3), dtype=np.complex128)
        d[0] = mat
        return JetMat(d, m)

    def __add__(self, o):
        return JetMat(self.data + o.data, self.m)

    def __sub__(self, o):
        return JetMat(self.data - o.data, self.m)

    def __neg__(self):
        return JetMat(-self.data, self.m)

    def scale(self, c):
        return JetMat(self.data * c, self.m)

    def __matmul__(self, o):
        N = 1 << self.m
        out = np.zeros((N, 3, 3), dtype=np.complex128)
        nz_a = [i for i in range(N) if np.any(self.data[i] != 0)]
        nz_b = [j for j in range(N) if np.any(o.data[j] != 0)]
        for i in nz_a:
            Ai = self.data[i]
            for j in nz_b:
                if (i & j) == 0:
                    out[i | j] += Ai @ o.data[j]
        return JetMat(out, self.m)

    def trace(self):
        return np.trace(self.data, axis1=1, axis2=2)


class JetScalar:
    def __init__(self, data, m):
        self.data = data
        self.m = m

    @staticmethod
    def zero(m):
        return JetScalar(np.zeros(1 << m, dtype=np.complex128), m)

    def __mul__(self, o):
        N = 1 << self.m
        out = np.zeros(N, dtype=np.complex128)
        nz_a = np.nonzero(self.data)[0]
        nz_b = np.nonzero(o.data)[0]
        for i in nz_a:
            ai = self.data[i]
            for j in nz_b:
                if (i & j) == 0:
                    out[i | j] += ai * o.data[j]
        return JetScalar(out, self.m)

    def mul_mat(self, M):
        N = 1 << self.m
        out = np.zeros((N, 3, 3), dtype=np.complex128)
        nz_s = np.nonzero(self.data)[0]
        nz_m = [j for j in range(N) if np.any(M.data[j] != 0)]
        for i in nz_s:
            si = self.data[i]
            for j in nz_m:
                if (i & j) == 0:
                    out[i | j] += si * M.data[j]
        return JetMat(out, self.m)


def _jet_exp_and_deriv(iP, idP_list):
    m = iP.m
    pows = [JetMat.identity(m)]
    for _ in range(m):
        pows.append(pows[-1] @ iP)
    U = JetMat.identity(m)
    dUs = [JetMat.zero(m) for _ in idP_list]
    fact = 1.0
    for k in range(1, m + 1):
        fact *= k
        U = U + pows[k].scale(1.0 / fact)
        for mu, idP in enumerate(idP_list):
            s = JetMat.zero(m)
            for j in range(k):
                s = s + (pows[j] @ idP @ pows[k - 1 - j])
            dUs[mu] = dUs[mu] + s.scale(1.0 / fact)
    return U, dUs


_S2, _S3 = np.sqrt(2.0), np.sqrt(3.0)
_FIELD_MAT = {
    "pi0":  np.diag([1.0, -1.0, 0.0]).astype(np.complex128),
    "pip":  np.array([[0, _S2, 0], [0, 0, 0], [0, 0, 0]], dtype=np.complex128),
    "pim":  np.array([[0, 0, 0], [_S2, 0, 0], [0, 0, 0]], dtype=np.complex128),
    "Kp":   np.array([[0, 0, _S2], [0, 0, 0], [0, 0, 0]], dtype=np.complex128),
    "Km":   np.array([[0, 0, 0], [0, 0, 0], [_S2, 0, 0]], dtype=np.complex128),
    "KL":   np.array([[0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]], dtype=np.complex128),
    "KS":   np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=np.complex128),
    "eta8": np.diag([1.0 / _S3, 1.0 / _S3, -2.0 / _S3]).astype(np.complex128),
    "eta0": np.diag([np.sqrt(2.0 / 3.0)] * 3).astype(np.complex128),
}
_U_MINUS = np.zeros((3, 3), dtype=np.complex128)
_U_MINUS[2, 1] = 1.0
_U_PLUS = _U_MINUS.conj().T


def exact_chpt_vertex(legs, gV, gA, kap8_order, m_pi0, m_K0, F_val=F_PI, gbet=False, em_dm2=0.0):
    """
    Extract exact O(kap8^kap8_order) Feynman rule i*V directly from:
      L = (F^2/4)<(D_mu U)^dag D^mu U> + v<M(U+U^dag)> + (F^2/2) em_dm2 <Q U Q U^dag>
          + kap8 F^2 <(U_- + U_+)(D_mu U)^dag D^mu U>.
    When gbet=True, sets X_mu = 0 and transforms U -> e^{i theta G_R} U e^{-i theta G_L},
    extracting the independent Goldstone-boson (theta = phi/m_X) Feynman rule!
    """
    n = len(legs)
    has_k = (kap8_order == 1)
    m = n + (1 if has_k else 0)
    k_bit = (1 << n) if has_k else 0

    m_pi0_2 = m_pi0 ** 2
    m_pic_2 = m_pi0 ** 2 + em_dm2
    m_K0_2 = m_K0 ** 2
    m_Kc_2 = m_K0 ** 2 + em_dm2
    m_eta_2 = (4.0 * m_K0_2 - m_pi0_2) / 3.0
    r0 = m_pi0_2 / m_K0_2
    rc = m_pic_2 / m_Kc_2
    r_eta = m_eta_2 / m_K0_2

    shift_map = {
        "Kp":   [("pip", -2.0 / (1.0 - rc))],
        "Km":   [("pim", -2.0 / (1.0 - rc))],
        "pip":  [("Kp",  +2.0 * rc / (1.0 - rc))],
        "pim":  [("Km",  +2.0 * rc / (1.0 - rc))],
        "KL":   [("pi0", +2.0 / (1.0 - r0)), ("eta8", -2.0 / (_S3 * (r_eta - 1.0)))],
        "pi0":  [("KL",  -2.0 * r0 / (1.0 - r0))],
        "eta8": [("KL",  +2.0 * r_eta / (_S3 * (r_eta - 1.0)))],
    }

    P = JetMat.zero(m)
    dPs = [JetMat.zero(m) for _ in range(4)]
    X_lo = [JetScalar.zero(m) for _ in range(4)]
    theta = JetScalar.zero(m)

    for idx, (name, p4_up) in enumerate(legs):
        bit = 1 << idx
        if isinstance(name, tuple) and name[0] == "X":
            X_lo[name[1]].data[bit] += 1.0
        elif name == "theta":
            theta.data[bit] += 1.0
        else:
            p_lo = ETA4 @ p4_up
            mat0 = _FIELD_MAT[name] / F_val
            P.data[bit] += mat0
            for mu in range(4):
                dPs[mu].data[bit] += (-1j * p_lo[mu]) * mat0
            if has_k and name in shift_map:
                for tf, cf in shift_map[name]:
                    mat1 = (cf / F_val) * _FIELD_MAT[tf]
                    P.data[bit | k_bit] += mat1
                    for mu in range(4):
                        dPs[mu].data[bit | k_bit] += (-1j * p_lo[mu]) * mat1

    iP = P.scale(1j)
    idPs = [dP.scale(1j) for dP in dPs]
    U, dUs = _jet_exp_and_deriv(iP, idPs)
    Udag, dUdags = _jet_exp_and_deriv(-iP, [-dP for dP in idPs])

    GV = -np.diag(gV).astype(np.complex128)
    GA = -np.diag(gA).astype(np.complex128)
    GR_j = JetMat.const(GV + GA, m)
    GL_j = JetMat.const(GV - GA, m)

    if gbet:
        eR = JetMat.identity(m) + theta.mul_mat(GR_j).scale(1j)
        eR_inv = JetMat.identity(m) + theta.mul_mat(GR_j).scale(-1j)
        eL = JetMat.identity(m) + theta.mul_mat(GL_j).scale(1j)
        eL_inv = JetMat.identity(m) + theta.mul_mat(GL_j).scale(-1j)
        U = eR @ U @ eL_inv
        Udag = eL @ Udag @ eR_inv
        DUs = [eR @ dUs[mu] @ eL_inv for mu in range(4)]
        DUdags = [eL @ dUdags[mu] @ eR_inv for mu in range(4)]
    else:
        comm_U = GR_j @ U - U @ GL_j
        comm_Udag = Udag @ GR_j - GL_j @ Udag
        DUs = [dUs[mu] + X_lo[mu].mul_mat(comm_U).scale(-1j) for mu in range(4)]
        DUdags = [dUdags[mu] + X_lo[mu].mul_mat(comm_Udag).scale(+1j) for mu in range(4)]

    kin_mat = JetMat.zero(m)
    for mu, s_eta in enumerate((1.0, -1.0, -1.0, -1.0)):
        kin_mat = kin_mat + (DUdags[mu] @ DUs[mu]).scale(s_eta)

    M_hat = JetMat.const(np.diag([m_pi0_2, m_pi0_2, 2.0 * m_K0_2 - m_pi0_2]).astype(np.complex128), m)
    L_tot = (kin_mat.trace() * (0.25 * F_val ** 2)
             + (M_hat @ (U + Udag)).trace() * (0.25 * F_val ** 2))
    if em_dm2 != 0.0:
        Q_EM = JetMat.const(np.diag([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0]).astype(np.complex128), m)
        L_tot = L_tot + (Q_EM @ U @ Q_EM @ Udag).trace() * (0.5 * F_val ** 2 * em_dm2)
    if has_k:
        kap_s = JetScalar.zero(m)
        kap_s.data[k_bit] = 1.0
        ds1_tr = (JetMat.const(_U_MINUS + _U_PLUS, m) @ kin_mat).trace() * (F_val ** 2)
        L_tot = L_tot + (kap_s * JetScalar(ds1_tr, m)).data
    return 1j * L_tot[(1 << m) - 1]


def verify_amplitudes_ward_and_gbet():
    """
    Non-tautological verification of the EXACT 4-vector amplitude functions
    (amp4_KL00, amp4_Kpp0, amp4_KLpm) used to compute all Dalitz decay rates.
    """
    print("=" * 78)
    print("SECTION 1: NON-TAUTOLOGICAL ChPT AMPLITUDE, WARD & GBET VERIFICATION")
    print("=" * 78)
    rng = np.random.default_rng(2026)
    em_dm2 = M_PIC ** 2 - M_PI0 ** 2
    m_Kc_em = np.sqrt(M_K0 ** 2 + em_dm2)

    # 1a. Verify exact O(kap8) quadratic diagonalization (zero K-pi & K-eta mixing)
    p_chk = np.array([0.6, 0.1, 0.2, 0.3])
    for f1, f2 in [("KL", "pi0"), ("KL", "eta8"), ("Kp", "pim")]:
        v_mix = exact_chpt_vertex([(f1, p_chk), (f2, -p_chk)], [0, 0, 0], [0, 0, 0], 1, M_PI0, M_K0, em_dm2=em_dm2)
        assert abs(v_mix) < 1e-14, f"2-pt mixing ({f1},{f2}) = {v_mix}"
    print("  [1a] Quadratic kinetic+mass diagonalization (em_dm2 != 0): max residual < 1e-15")

    # Helper to draw random valid interior Dalitz points
    def rand_ps(mK, m1, m2, mX):
        s12 = rng.uniform((m1 + m2) ** 2 + 0.015, (mK - mX) ** 2 - 0.015)
        E2 = (s12 - m1 ** 2 + m2 ** 2) / (2.0 * np.sqrt(s12))
        EX = (mK ** 2 - s12 - mX ** 2) / (2.0 * np.sqrt(s12))
        p2m, pXm = np.sqrt(E2 ** 2 - m2 ** 2), np.sqrt(EX ** 2 - mX ** 2)
        lo, hi = (E2 + EX) ** 2 - (p2m + pXm) ** 2, (E2 + EX) ** 2 - (p2m - pXm) ** 2
        s23 = rng.uniform(lo + 0.15 * (hi - lo), hi - 0.15 * (hi - lo))
        return make_ps_4vecs(mK, m1, m2, mX, s12, s23, phi_az=rng.uniform(0.0, 2.0 * np.pi))

    # 1b. First-principles Feynman-diagram sum from L_{p^2} + L_{EM} + L_{Delta S=1}
    #     compared directly against rate amplitudes amp4_KL00, amp4_Kpp0, amp4_KLpm!
    max_err_KL00, max_err_Kpp0_iso, max_err_KLpm_iso, max_err_Kpp0_emV, max_err_KLpm_emV = 0.0, 0.0, 0.0, 0.0, 0.0
    for _ in range(3):
        g6 = rng.normal(0.0, 1.0, 6)
        gV, gA = g6[:3], g6[3:]
        # K_L -> pi^0 pi^0 X
        pK, p1, p2, kX = rand_ps(M_K0, M_PI0, M_PI0, MX_17)
        q12 = p1 + p2
        s12 = dot4(q12, q12)
        iMc = np.array([exact_chpt_vertex([("KL", pK), ("pi0", -p1), ("pi0", -p2), (("X", mu), -kX)], gV, gA, 1, M_PI0, M_K0) for mu in range(4)])
        iV1 = np.array([exact_chpt_vertex([("KL", pK), ("KS", -q12), (("X", mu), -kX)], gV, gA, 0, M_PI0, M_K0) for mu in range(4)])
        iV2 = exact_chpt_vertex([("KS", q12), ("pi0", -p1), ("pi0", -p2)], gV, gA, 1, M_PI0, M_K0)
        M_feyn = KAPPA8 * (iMc + iV1 * (1j / (s12 - M_K0 ** 2)) * iV2) / 1j
        M_rate = g6 @ amp4_KL00(pK, p1, p2, kX, M_K0, M_PI0)
        sq_f, sq_r = spin_sum_sq_vec(M_feyn, kX, MX_17), spin_sum_sq_vec(M_rate, kX, MX_17)
        max_err_KL00 = max(max_err_KL00, abs(sq_f - sq_r) / sq_f)

        # K^+ -> pi^+ pi^0 X (isospin limit: all 6D couplings exact to 1e-15!)
        pK, p1, p2, kX = rand_ps(M_K0, M_PI0, M_PI0, MX_17)
        q12, q13 = p1 + p2, p1 + kX
        s12, s13 = dot4(q12, q12), dot4(q13, q13)
        iMc = np.array([exact_chpt_vertex([("Kp", pK), ("pim", -p1), ("pi0", -p2), (("X", mu), -kX)], gV, gA, 1, M_PI0, M_K0) for mu in range(4)])
        iV1 = exact_chpt_vertex([("Kp", pK), ("pim", -q13), ("pi0", -p2)], gV, gA, 1, M_PI0, M_K0)
        iV2 = np.array([exact_chpt_vertex([("pip", q13), ("pim", -p1), (("X", mu), -kX)], gV, gA, 0, M_PI0, M_K0) for mu in range(4)])
        iV3 = np.array([exact_chpt_vertex([("Kp", pK), ("Km", -q12), (("X", mu), -kX)], gV, gA, 0, M_PI0, M_K0) for mu in range(4)])
        iV4 = exact_chpt_vertex([("Kp", q12), ("pim", -p1), ("pi0", -p2)], gV, gA, 1, M_PI0, M_K0)
        M_feyn = KAPPA8 * (iMc + iV1 * (1j / (s13 - M_PI0 ** 2)) * iV2 + iV3 * (1j / (s12 - M_K0 ** 2)) * iV4) / 1j
        M_rate = g6 @ amp4_Kpp0(pK, p1, p2, kX, M_K0, M_PI0, M_PI0)
        sq_f, sq_r = spin_sum_sq_vec(M_feyn, kX, MX_17), spin_sum_sq_vec(M_rate, kX, MX_17)
        max_err_Kpp0_iso = max(max_err_Kpp0_iso, abs(sq_f - sq_r) / sq_f)

        # K^+ -> pi^+ pi^0 X WITH physical EM splitting (m_{pi+} != m_{pi0}, all vector couplings exact to 1e-14!)
        g6V = np.array([gV[0], gV[1], gV[2], 0.0, 0.0, 0.0])
        pK, p1, p2, kX = rand_ps(m_Kc_em, M_PIC, M_PI0, MX_17)
        q12, q13 = p1 + p2, p1 + kX
        s12, s13 = dot4(q12, q12), dot4(q13, q13)
        iMc = np.array([exact_chpt_vertex([("Kp", pK), ("pim", -p1), ("pi0", -p2), (("X", mu), -kX)], gV, np.zeros(3), 1, M_PI0, M_K0, em_dm2=em_dm2) for mu in range(4)])
        iV1 = exact_chpt_vertex([("Kp", pK), ("pim", -q13), ("pi0", -p2)], gV, np.zeros(3), 1, M_PI0, M_K0, em_dm2=em_dm2)
        iV2 = np.array([exact_chpt_vertex([("pip", q13), ("pim", -p1), (("X", mu), -kX)], gV, np.zeros(3), 0, M_PI0, M_K0, em_dm2=em_dm2) for mu in range(4)])
        iV3 = np.array([exact_chpt_vertex([("Kp", pK), ("Km", -q12), (("X", mu), -kX)], gV, np.zeros(3), 0, M_PI0, M_K0, em_dm2=em_dm2) for mu in range(4)])
        iV4 = exact_chpt_vertex([("Kp", q12), ("pim", -p1), ("pi0", -p2)], gV, np.zeros(3), 1, M_PI0, M_K0, em_dm2=em_dm2)
        M_feyn = KAPPA8 * (iMc + iV1 * (1j / (s13 - M_PIC ** 2)) * iV2 + iV3 * (1j / (s12 - m_Kc_em ** 2)) * iV4) / 1j
        M_rate = g6V @ amp4_Kpp0(pK, p1, p2, kX, m_Kc_em, M_PIC, M_PI0)
        sq_f, sq_r = spin_sum_sq_vec(M_feyn, kX, MX_17), spin_sum_sq_vec(M_rate, kX, MX_17)
        max_err_Kpp0_emV = max(max_err_Kpp0_emV, abs(sq_f - sq_r) / sq_f)

        # K_L -> pi^+ pi^- X (isospin limit: all 6D couplings exact to 1e-15!)
        pK, p1, p2, kX = rand_ps(M_K0, M_PI0, M_PI0, MX_17)
        q12, q13, q23 = p1 + p2, p1 + kX, p2 + kX
        s12, s13, s23 = dot4(q12, q12), dot4(q13, q13), dot4(q23, q23)
        iMc = np.array([exact_chpt_vertex([("KL", pK), ("pim", -p1), ("pip", -p2), (("X", mu), -kX)], gV, gA, 1, M_PI0, M_K0) for mu in range(4)])
        iV1 = np.array([exact_chpt_vertex([("KL", pK), ("KS", -q12), (("X", mu), -kX)], gV, gA, 0, M_PI0, M_K0) for mu in range(4)])
        iV2 = exact_chpt_vertex([("KS", q12), ("pim", -p1), ("pip", -p2)], gV, gA, 1, M_PI0, M_K0)
        iV3 = exact_chpt_vertex([("KL", pK), ("pim", -q13), ("pip", -p2)], gV, gA, 1, M_PI0, M_K0)
        iV4 = np.array([exact_chpt_vertex([("pip", q13), ("pim", -p1), (("X", mu), -kX)], gV, gA, 0, M_PI0, M_K0) for mu in range(4)])
        iV5 = exact_chpt_vertex([("KL", pK), ("pim", -p1), ("pip", -q23)], gV, gA, 1, M_PI0, M_K0)
        iV6 = np.array([exact_chpt_vertex([("pim", q23), ("pip", -p2), (("X", mu), -kX)], gV, gA, 0, M_PI0, M_K0) for mu in range(4)])
        M_feyn = KAPPA8 * (iMc + iV1 * (1j / (s12 - M_K0 ** 2)) * iV2
                           + iV3 * (1j / (s13 - M_PI0 ** 2)) * iV4
                           + iV5 * (1j / (s23 - M_PI0 ** 2)) * iV6) / 1j
        M_rate = g6 @ amp4_KLpm(pK, p1, p2, kX, M_K0, M_PI0)
        sq_f, sq_r = spin_sum_sq_vec(M_feyn, kX, MX_17), spin_sum_sq_vec(M_rate, kX, MX_17)
        max_err_KLpm_iso = max(max_err_KLpm_iso, abs(sq_f - sq_r) / sq_f)

        # K_L -> pi^+ pi^- X WITH physical EM splitting (m_{pi+} != m_{pi0}, all vector couplings exact to 1e-15!)
        pK, p1, p2, kX = rand_ps(M_K0, M_PIC, M_PIC, MX_17)
        q12, q13, q23 = p1 + p2, p1 + kX, p2 + kX
        s12, s13, s23 = dot4(q12, q12), dot4(q13, q13), dot4(q23, q23)
        iMc = np.array([exact_chpt_vertex([("KL", pK), ("pim", -p1), ("pip", -p2), (("X", mu), -kX)], gV, np.zeros(3), 1, M_PI0, M_K0, em_dm2=em_dm2) for mu in range(4)])
        iV1 = np.array([exact_chpt_vertex([("KL", pK), ("KS", -q12), (("X", mu), -kX)], gV, np.zeros(3), 0, M_PI0, M_K0, em_dm2=em_dm2) for mu in range(4)])
        iV2 = exact_chpt_vertex([("KS", q12), ("pim", -p1), ("pip", -p2)], gV, np.zeros(3), 1, M_PI0, M_K0, em_dm2=em_dm2)
        iV3 = exact_chpt_vertex([("KL", pK), ("pim", -q13), ("pip", -p2)], gV, np.zeros(3), 1, M_PI0, M_K0, em_dm2=em_dm2)
        iV4 = np.array([exact_chpt_vertex([("pip", q13), ("pim", -p1), (("X", mu), -kX)], gV, np.zeros(3), 0, M_PI0, M_K0, em_dm2=em_dm2) for mu in range(4)])
        iV5 = exact_chpt_vertex([("KL", pK), ("pim", -p1), ("pip", -q23)], gV, np.zeros(3), 1, M_PI0, M_K0, em_dm2=em_dm2)
        iV6 = np.array([exact_chpt_vertex([("pim", q23), ("pip", -p2), (("X", mu), -kX)], gV, np.zeros(3), 0, M_PI0, M_K0, em_dm2=em_dm2) for mu in range(4)])
        M_feyn = KAPPA8 * (iMc + iV1 * (1j / (s12 - M_K0 ** 2)) * iV2
                           + iV3 * (1j / (s13 - M_PIC ** 2)) * iV4
                           + iV5 * (1j / (s23 - M_PIC ** 2)) * iV6) / 1j
        M_rate = g6V @ amp4_KLpm(pK, p1, p2, kX, M_K0, M_PIC)
        sq_f, sq_r = spin_sum_sq_vec(M_feyn, kX, MX_17), spin_sum_sq_vec(M_rate, kX, MX_17)
        max_err_KLpm_emV = max(max_err_KLpm_emV, abs(sq_f - sq_r) / sq_f)

    print(f"  [1b] Exact jet-Feynman vs rate |M|^2 (3 random 6D points each):")
    print(f"       K_L->pi0pi0X (6D)={max_err_KL00:.2e} | K+->pi+pi0X (6D iso)={max_err_Kpp0_iso:.2e} | K+->pi+pi0X (3V, em)={max_err_Kpp0_emV:.2e}")
    print(f"       K_L->pi+pi-X (6D iso)={max_err_KLpm_iso:.2e} | K_L->pi+pi-X (3V, em)={max_err_KLpm_emV:.2e}")
    assert max(max_err_KL00, max_err_Kpp0_iso, max_err_Kpp0_emV, max_err_KLpm_iso, max_err_KLpm_emV) < 1e-13

    # Also verify exact K^+ -> pi^+ X two-body amplitude normalization (proving 1/(2pi) vs 2602.19479 Eq. III.6 1/(4pi)):
    pX_2b = np.sqrt((M_KC ** 2 - (M_PIC + MX_17) ** 2) * (M_KC ** 2 - (M_PIC - MX_17) ** 2)) / (2.0 * M_KC)
    pK_2b = np.array([M_KC, 0.0, 0.0, 0.0])
    ppi_2b = np.array([np.sqrt(M_PIC ** 2 + pX_2b ** 2), 0.0, 0.0, pX_2b])
    kX_2b = pK_2b - ppi_2b
    v_Kpip_ex = np.array([0.0, (1.0 + RC) / (1.0 - RC), -(1.0 + RC) / (1.0 - RC), 2.0, 1.0, 1.0])
    g6_rand = rng.normal(0.0, 1.0, 6)
    M_Kpip = KAPPA8 * np.array([exact_chpt_vertex([("Kp", pK_2b), ("pim", -ppi_2b), (("X", mu), -kX_2b)], g6_rand[:3], g6_rand[3:], 1, M_PIC, M_KC) for mu in range(4)]) / 1j
    sq_Kpip_jet = spin_sum_sq_vec(M_Kpip, kX_2b, MX_17)
    sq_Kpip_th = (KAPPA8 * float(v_Kpip_ex @ g6_rand)) ** 2 * (4.0 * M_KC ** 2 * pX_2b ** 2 / MX_17 ** 2)
    err_Kpip = abs(sq_Kpip_jet - sq_Kpip_th) / sq_Kpip_th
    print(f"       K+->pi+X 2-body |M|^2 vs exact 1/(2pi) rate (2x Eq. III.6): rel_err = {err_Kpip:.2e}")
    assert err_Kpip < 1e-13

    # 1c. Genuine U(1)_EM & U(1)_B Ward identities evaluated DIRECTLY on rate amplitudes
    #     amp4_KL00, amp4_Kpp0, amp4_KLpm (physical m_{pi+} != m_{pi0}, m_{K+} != m_{K0})
    #     + MUTATION tests proving broken pole coefficients fail at O(1)!
    g_DP = np.array([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0, 0.0, 0.0, 0.0])
    g_B = np.array([1.0, 1.0, 1.0, 0.0, 0.0, 0.0])
    scale = (abs(KAPPA8) / F_PI) * (M_K0 ** 2)
    max_ward_DP, max_ward_B = 0.0, 0.0
    min_mut_Kpp0_ward, min_mut_Kpp0_Kbrem, min_mut_Kpp0_diff, min_mut_KLpm_ward = 1e30, 1e30, 1e30, 1e30
    for _ in range(5):
        pK1, p11, p21, kX1 = rand_ps(M_K0, M_PI0, M_PI0, MX_17)
        pK2, p12, p22, kX2 = rand_ps(M_KC, M_PIC, M_PI0, MX_17)
        pK3, p13, p23, kX3 = rand_ps(M_K0, M_PIC, M_PIC, MX_17)
        for g_test, is_dp in ((g_DP, True), (g_B, False)):
            w1 = abs(dot4(kX1, g_test @ amp4_KL00(pK1, p11, p21, kX1, M_K0, M_PI0))) / scale
            w2 = abs(dot4(kX2, g_test @ amp4_Kpp0(pK2, p12, p22, kX2, M_KC, M_PIC, M_PI0))) / scale
            w3 = abs(dot4(kX3, g_test @ amp4_KLpm(pK3, p13, p23, kX3, M_K0, M_PIC))) / scale
            if is_dp:
                max_ward_DP = max(max_ward_DP, w1, w2, w3)
            else:
                max_ward_B = max(max_ward_B, w1, w2, w3)
        # Mutation tests on the EXACT SAME rate functions!
        w2_mut = abs(dot4(kX2, g_DP @ amp4_Kpp0(pK2, p12, p22, kX2, M_KC, M_PIC, M_PI0, pi_brem_mult=2.0))) / scale
        w2_Kbrem = abs(dot4(kX2, g_DP @ amp4_Kpp0(pK2, p12, p22, kX2, M_KC, M_PIC, M_PI0, K_brem_mult=0.0))) / scale
        w2_diff = abs(dot4(kX2, g_DP @ amp4_Kpp0(pK2, p12, p22, kX2, M_KC, M_PIC, M_PI0, diff_sign=-1.0))) / scale
        w3_mut = abs(dot4(kX3, g_DP @ amp4_KLpm(pK3, p13, p23, kX3, M_K0, M_PIC, pi_brem_cancel=False))) / scale
        min_mut_Kpp0_ward = min(min_mut_Kpp0_ward, w2_mut)
        min_mut_Kpp0_Kbrem = min(min_mut_Kpp0_Kbrem, w2_Kbrem)
        min_mut_Kpp0_diff = min(min_mut_Kpp0_diff, w2_diff)
        min_mut_KLpm_ward = min(min_mut_KLpm_ward, w3_mut)
    print(f"  [1c] Genuine Ward identity |k_X . M_rate| / (|kap8| m_K^2 / F) on physical masses (5 pts):")
    print(f"       Dark photon (all 3 channels): max = {max_ward_DP:.2e} | Baryon (all 3): max = {max_ward_B:.2e}")
    print(f"       MUTATION K+->pi+pi0X (2x pi+ brem, Eq. III.16): min = {min_mut_Kpp0_ward:.3e} | (no K+ brem): min = {min_mut_Kpp0_Kbrem:.3e} | (-g_{{Kpp0}}, Eq. A.19): min = {min_mut_Kpp0_diff:.3e}")
    print(f"       MUTATION K_L->pi+pi-X (no pi+- cancel, Eq. III.20): min = {min_mut_KLpm_ward:.3e} (BROKEN!)")
    assert max_ward_DP < 1e-14 and max_ward_B < 1e-14
    assert min_mut_Kpp0_ward > 0.05 and min_mut_Kpp0_Kbrem > 4e-3 and min_mut_Kpp0_diff > 4e-3 and min_mut_KLpm_ward > 0.2

    # 1d. Genuine Goldstone-Boson Equivalence Theorem (GBET) directly on amp4_KL00, amp4_Kpp0, amp4_KLpm:
    #     Compare BOTH exact finite-m_X (i*k_X . M_rate) AND FULL 6D (vector + axial!) physical longitudinal
    #     polarization (i*m_X * eps_L . M_rate) at m_X = 0.2 MeV against independent M_GBET extracted from
    #     L_GBET = L(e^{i theta G_R} U e^{-i theta G_L}, X_mu = 0) with exact 4x4 (pi^0, eta_8, eta_0, K_L)
    #     propagator inversion, PLUS mutation checks across all 3 channels!
    g_U3V = np.array([0.0, 1.0, 0.0, 0.0, 0.0, 0.0])  # g_d^V = 1 => g_U3^V = +1
    max_gbet_KL00, max_gbet_Kpp0, max_gbet_KLpm = 0.0, 0.0, 0.0
    min_mut_KL00_gbet, min_mut_KLpm_gbet = 1e30, 1e30
    for _ in range(3):
        pK1, p11, p21, kX1 = rand_ps(M_K0, M_PI0, M_PI0, MX_17)
        M_r1 = g_U3V @ amp4_KL00(pK1, p11, p21, kX1, M_K0, M_PI0)
        M_r1_mut = g_U3V @ amp4_KL00(pK1, p11, p21, kX1, M_K0, M_PI0, pole_sign=-1.0)
        M_gb1 = KAPPA8 * exact_chpt_vertex([("KL", pK1), ("pi0", -p11), ("pi0", -p21), ("theta", -kX1)], g_U3V[:3], np.zeros(3), 1, M_PI0, M_K0, gbet=True) / 1j
        max_gbet_KL00 = max(max_gbet_KL00, abs(1j * dot4(kX1, M_r1) - M_gb1) / abs(M_gb1))
        min_mut_KL00_gbet = min(min_mut_KL00_gbet, abs(1j * dot4(kX1, M_r1_mut) - M_gb1) / abs(M_gb1))

        pK2, p12, p22, kX2 = rand_ps(m_Kc_em, M_PIC, M_PI0, MX_17)
        M_r2 = g_U3V @ amp4_Kpp0(pK2, p12, p22, kX2, m_Kc_em, M_PIC, M_PI0)
        M_gb2 = KAPPA8 * exact_chpt_vertex([("Kp", pK2), ("pim", -p12), ("pi0", -p22), ("theta", -kX2)], g_U3V[:3], np.zeros(3), 1, M_PI0, M_K0, gbet=True, em_dm2=em_dm2) / 1j
        max_gbet_Kpp0 = max(max_gbet_Kpp0, abs(1j * dot4(kX2, M_r2) - M_gb2) / abs(M_gb2))

        pK3, p13, p23, kX3 = rand_ps(M_K0, M_PIC, M_PIC, MX_17)
        M_r3 = g_U3V @ amp4_KLpm(pK3, p13, p23, kX3, M_K0, M_PIC)
        M_r3_mut = g_U3V @ amp4_KLpm(pK3, p13, p23, kX3, M_K0, M_PIC, pole_sign=-1.0)
        M_gb3 = KAPPA8 * exact_chpt_vertex([("KL", pK3), ("pim", -p13), ("pip", -p23), ("theta", -kX3)], g_U3V[:3], np.zeros(3), 1, M_PI0, M_K0, gbet=True, em_dm2=em_dm2) / 1j
        max_gbet_KLpm = max(max_gbet_KLpm, abs(1j * dot4(kX3, M_r3) - M_gb3) / abs(M_gb3))
        min_mut_KLpm_gbet = min(min_mut_KLpm_gbet, abs(1j * dot4(kX3, M_r3_mut) - M_gb3) / abs(M_gb3))

    def eval_M_gbet_full6D(channel, pK, p1, p2, kX, gV, gA, m_pi0, m_K0):
        """Exact L_GBET scalar amplitude including full 4x4 (pi^0, eta_8, eta_0, K_L) pole matrix."""
        legs_3 = ([("KL", pK), ("pi0", -p1), ("pi0", -p2)] if channel == "KL00"
                  else ([("Kp", pK), ("pim", -p1), ("pi0", -p2)] if channel == "Kpp0"
                        else [("KL", pK), ("pim", -p1), ("pip", -p2)]))
        iM = exact_chpt_vertex(legs_3 + [("theta", -kX)], gV, gA, 1, m_pi0, m_K0, gbet=True)
        pnames = ["pi0", "eta8", "eta0", "KL"]
        K0, K1 = np.zeros((4, 4), dtype=np.complex128), np.zeros((4, 4), dtype=np.complex128)
        v4_0, v4_1 = np.zeros(4, dtype=np.complex128), np.zeros(4, dtype=np.complex128)
        v2_0, v2_1 = np.zeros(4, dtype=np.complex128), np.zeros(4, dtype=np.complex128)
        z3 = np.zeros(3)
        for a, pa in enumerate(pnames):
            v4_0[a] = exact_chpt_vertex(legs_3 + [(pa, -kX)], z3, z3, 0, m_pi0, m_K0, gbet=False)
            v4_1[a] = exact_chpt_vertex(legs_3 + [(pa, -kX)], z3, z3, 1, m_pi0, m_K0, gbet=False)
            v2_0[a] = exact_chpt_vertex([(pa, kX), ("theta", -kX)], gV, gA, 0, m_pi0, m_K0, gbet=True)
            v2_1[a] = exact_chpt_vertex([(pa, kX), ("theta", -kX)], gV, gA, 1, m_pi0, m_K0, gbet=True)
            for b, pb in enumerate(pnames):
                K0[a, b] = exact_chpt_vertex([(pa, kX), (pb, -kX)], z3, z3, 0, m_pi0, m_K0, gbet=False) / 1j
                K1[a, b] = exact_chpt_vertex([(pa, kX), (pb, -kX)], z3, z3, 1, m_pi0, m_K0, gbet=False) / 1j
        K0_inv = np.linalg.inv(K0)
        D0, D1 = 1j * K0_inv, -1j * (K0_inv @ K1 @ K0_inv)
        iM += v4_1 @ D0 @ v2_0 + v4_0 @ D0 @ v2_1 + v4_0 @ D1 @ v2_0
        return KAPPA8 * iM / 1j

    # Full 6D (vector + axial) physical longitudinal polarization eps_L^mu test at m_X = 0.2 MeV on ALL 3 channels!
    # (For g^A != 0, X-meson kinetic mixing k_X^mu/(m_X^2 - m_phi^2) vanishes on physical eps_L . k_X = 0,
    #  leaving the exact O(m_X^2/m_pi^2) ~ 1e-5 GBET residual at m_X = 0.2 MeV.)
    g6_gb = rng.normal(0.0, 1.0, 6)
    pK_s, p1_s, p2_s, kX_s = make_ps_4vecs(M_K0, M_PI0, M_PI0, 0.0002, 0.14, 0.085, phi_az=0.5)
    eL_s = eps_longitudinal(kX_s, 0.0002)
    err_6D = {}
    for ch, M_fn in [
        ("KL00", lambda: g6_gb @ amp4_KL00(pK_s, p1_s, p2_s, kX_s, M_K0, M_PI0)),
        ("Kpp0", lambda: g6_gb @ amp4_Kpp0(pK_s, p1_s, p2_s, kX_s, M_K0, M_PI0, M_PI0)),
        ("KLpm", lambda: g6_gb @ amp4_KLpm(pK_s, p1_s, p2_s, kX_s, M_K0, M_PI0)),
    ]:
        rhs_6 = eval_M_gbet_full6D(ch, pK_s, p1_s, p2_s, kX_s, g6_gb[:3], g6_gb[3:], M_PI0, M_K0)
        err_6D[ch] = abs(1j * 0.0002 * dot4(eL_s, M_fn()) - rhs_6) / abs(rhs_6)

    # Specific Eq. III.14 (flipped K_S pole in KL00) & Eq. A.19 (-g_T3^A/3 in Kpp0) physical eps_L^mu mutation tests
    M_gb_v = eval_M_gbet_full6D("KL00", pK_s, p1_s, p2_s, kX_s, g_U3V[:3], np.zeros(3), M_PI0, M_K0)
    lhs_v = 1j * 0.0002 * dot4(eL_s, g_U3V @ amp4_KL00(pK_s, p1_s, p2_s, kX_s, M_K0, M_PI0))
    lhs_v_mut = 1j * 0.0002 * dot4(eL_s, g_U3V @ amp4_KL00(pK_s, p1_s, p2_s, kX_s, M_K0, M_PI0, pole_sign=-1.0))
    err_epsL_vec = abs(lhs_v - M_gb_v) / abs(M_gb_v)
    err_epsL_vec_mut = abs(lhs_v_mut - M_gb_v) / abs(M_gb_v)

    g_ax_iso = np.array([0.0, 0.0, 0.0, 1.0, -1.0, 0.0])  # pure isovector axial g_T3^A = +2
    M_gb_a = eval_M_gbet_full6D("Kpp0", pK_s, p1_s, p2_s, kX_s, np.zeros(3), g_ax_iso[3:], M_PI0, M_K0)
    lhs_a = 1j * 0.0002 * dot4(eL_s, g_ax_iso @ amp4_Kpp0(pK_s, p1_s, p2_s, kX_s, M_K0, M_PI0, M_PI0))
    lhs_a_mut = 1j * 0.0002 * dot4(eL_s, g_ax_iso @ amp4_Kpp0(pK_s, p1_s, p2_s, kX_s, M_K0, M_PI0, M_PI0, ax_contact_mult=1.0 / 3.0))
    err_epsL_ax = abs(lhs_a - M_gb_a) / abs(M_gb_a)
    err_epsL_ax_mut = abs(lhs_a_mut - M_gb_a) / abs(M_gb_a)

    print(f"  [1d] Genuine GBET (L_GBET vs rate amplitudes M_rate):")
    print(f"       Finite-m_X (17 MeV) vector |i*k_X.M_rate - M_GBET|/|M_GBET|: KL00={max_gbet_KL00:.2e}, Kpp0={max_gbet_Kpp0:.2e}, KLpm={max_gbet_KLpm:.2e}")
    print(f"       Full 6D (V+A) physical eps_L^mu (0.2 MeV) rel_err          : KL00={err_6D['KL00']:.2e}, Kpp0={err_6D['Kpp0']:.2e}, KLpm={err_6D['KLpm']:.2e}")
    print(f"       Physical eps_L^mu (0.2 MeV) vector KL00 rel_err = {err_epsL_vec:.2e} | MUTATION (flipped K_S pole, Eq. III.14): err = {err_epsL_vec_mut:.2f} ({min_mut_KL00_gbet:.2f} at 17 MeV, KLpm={min_mut_KLpm_gbet:.2f})")
    print(f"       Physical eps_L^mu (0.2 MeV) axial  Kpp0 rel_err = {err_epsL_ax:.2e} | MUTATION (-g_T3^A/3, Eq. A.19)        : err = {err_epsL_ax_mut:.2f} (BROKEN!)")
    assert max(max_gbet_KL00, max_gbet_Kpp0, max_gbet_KLpm) < 1e-13
    assert max(err_6D.values()) < 5e-5 and err_epsL_vec < 1e-5 and err_epsL_ax < 1e-5
    assert err_epsL_vec_mut > 1.0 and min_mut_KL00_gbet > 1.0 and min_mut_KLpm_gbet > 1.0 and err_epsL_ax_mut > 0.4


# ==============================================================================
# SECTION 2: DALITZ QUADRATIC FORMS (INTEGRATING THE VERIFIED amp4_* DIRECTLY!)
# ==============================================================================
def dalitz_Q_from_amp4(mK, m1, m2, mX, amp4_fn, sym=1.0, n=60):
    """Integrate spin-summed M_a^* . (-g + kX kX / mX^2) . M_b directly from 4-vector amp4_fn."""
    s12_min, s12_max = (m1 + m2) ** 2, (mK - mX) ** 2
    xu, wu = np.polynomial.legendre.leggauss(n)
    xv, wv = np.polynomial.legendre.leggauss(n)
    s12_v = 0.5 * (s12_max - s12_min) * xu + 0.5 * (s12_max + s12_min)
    ds12 = 0.5 * (s12_max - s12_min)
    Q = None
    for iu, s12 in enumerate(s12_v):
        E2 = (s12 - m1 ** 2 + m2 ** 2) / (2.0 * np.sqrt(s12))
        EX = (mK ** 2 - s12 - mX ** 2) / (2.0 * np.sqrt(s12))
        p2m = np.sqrt(max(0.0, E2 ** 2 - m2 ** 2))
        pXm = np.sqrt(max(0.0, EX ** 2 - mX ** 2))
        lo, hi = (E2 + EX) ** 2 - (p2m + pXm) ** 2, (E2 + EX) ** 2 - (p2m - pXm) ** 2
        if hi <= lo:
            continue
        s23_v = 0.5 * (hi - lo) * xv + 0.5 * (hi + lo)
        ds23 = 0.5 * (hi - lo)
        for iv, s23 in enumerate(s23_v):
            pK, p1, p2, kX = make_ps_4vecs(mK, m1, m2, mX, s12, s23)
            M = amp4_fn(pK, p1, p2, kX)  # shape (N, 4)
            # Metric contraction: -M^* @ ETA4 @ M.T + (M^* @ ETA4 @ kX)(M @ ETA4 @ kX)^T / mX^2
            M_eta = M @ ETA4
            Mk = M_eta @ kX
            gram = (-M.conj() @ M_eta.T + np.outer(Mk.conj(), Mk) / (mX ** 2)).real
            w = (wu[iu] * ds12) * (wv[iv] * ds23)
            if Q is None:
                Q = w * gram
            else:
                Q += w * gram
    return sym / (256.0 * np.pi ** 3 * mK ** 3) * Q


def build_kaon_matrices(mX=MX_FIT, isospin_limit=False):
    m_pi0 = M_PIC if isospin_limit else M_PI0
    m_K0 = M_KC if isospin_limit else M_K0
    r_c = (M_PIC / M_KC) ** 2

    # Integrate the EXACT SAME amp4_KL00, amp4_Kpp0, amp4_KLpm verified in Section 1!
    Q6_KL00 = dalitz_Q_from_amp4(
        m_K0, m_pi0, m_pi0, mX, lambda pK, p1, p2, kX: amp4_KL00(pK, p1, p2, kX, m_K0, m_pi0), 0.5
    ) / GAM_KL
    Q6_Kpp0 = dalitz_Q_from_amp4(
        M_KC, M_PIC, m_pi0, mX, lambda pK, p1, p2, kX: amp4_Kpp0(pK, p1, p2, kX, M_KC, M_PIC, m_pi0), 1.0
    ) / GAM_KP
    Q6_KLpm = dalitz_Q_from_amp4(
        m_K0, M_PIC, M_PIC, mX, lambda pK, p1, p2, kX: amp4_KLpm(pK, p1, p2, kX, m_K0, M_PIC), 1.0
    ) / GAM_KL

    # Conservative K+ -> pi+ X rate (retaining 2602.19479 Eq. III.6's 1/(4pi) factor; exact Lagrangian gives 2x = 1/(2pi))
    p_Kpip = np.sqrt((M_KC ** 2 - (M_PIC + mX) ** 2) * (M_KC ** 2 - (M_PIC - mX) ** 2)) / (2.0 * M_KC)
    c_Kpip = (KAPPA8 ** 2 * p_Kpip ** 3) / (4.0 * np.pi * mX ** 2) / GAM_KP
    v_Kpip = np.array([0.0, (1.0 + r_c) / (1.0 - r_c), -(1.0 + r_c) / (1.0 - r_c), 2.0, 1.0, 1.0])
    Q6_Kpip = c_Kpip * np.outer(v_Kpip, v_Kpip)

    # Also extract the 2x2 / 4x4 basis coefficients cleanly for display (using Hostert's exact g_{Kpi0pi0}^X!)
    def basis_KL00(pK, p1, p2, kX):
        s12 = dot4(p1 + p2, p1 + p2)
        fp = (s12 - m_pi0 ** 2) / (s12 - m_K0 ** 2)
        return (2.0 * KAPPA8 / F_PI) * np.vstack([p1 + p2, -fp * (2.0 * pK - kX)])

    def basis_Kpp0(pK, p1, p2, kX):
        s12, s13 = dot4(p1 + p2, p1 + p2), dot4(p1 + kX, p1 + kX)
        dm2 = M_PIC ** 2 - m_pi0 ** 2
        return (KAPPA8 / F_PI) * np.vstack([
            -pK, p1 - p2, -(dm2 / (s13 - M_PIC ** 2)) * (2.0 * p1 + kX), -(dm2 / (s12 - M_KC ** 2)) * (2.0 * pK - kX)
        ])

    def basis_KLpm(pK, p1, p2, kX):
        s12 = dot4(p1 + p2, p1 + p2)
        fp = (s12 - M_PIC ** 2) / (s12 - m_K0 ** 2)
        return (2.0 * KAPPA8 / F_PI) * np.vstack([p1 + p2, fp * (2.0 * pK - kX)])

    Q_KL00_2 = dalitz_Q_from_amp4(m_K0, m_pi0, m_pi0, mX, basis_KL00, 0.5) / GAM_KL
    Q_Kpp0_4 = dalitz_Q_from_amp4(M_KC, M_PIC, m_pi0, mX, basis_Kpp0, 1.0) / GAM_KP
    Q_KLpm_2 = dalitz_Q_from_amp4(m_K0, M_PIC, M_PIC, mX, basis_KLpm, 1.0) / GAM_KL

    return Q6_KL00, Q6_Kpp0, Q6_KLpm, Q6_Kpip, (Q_KL00_2, Q_Kpp0_4, Q_KLpm_2, c_Kpip)


def verify_dalitz_and_rank():
    print("\n" + "=" * 78)
    print("SECTION 2: DALITZ QUADRATIC FORMS (FROM VERIFIED amp4_*), DARK PHOTON & RANK")
    print("=" * 78)
    Q1_17, Q2_17, Q3_17, Q4_17, aux17 = build_kaon_matrices(MX_17, isospin_limit=False)
    Q_KL00_2, Q_Kpp0_4, Q_KLpm_2, c_Kpip = aux17
    print(f"  [m_X=17.0 MeV] K_L->pi0pi0X (Hostert g_{{Kpi0pi0}}^X): pref={Q_KL00_2[1,1]:.4f}, ratios=({Q_KL00_2[0,0]/Q_KL00_2[1,1]:.5f}, {2*Q_KL00_2[0,1]/Q_KL00_2[1,1]:+.5f}, 1.00000)")
    print(f"                 Pure vector BR = {Q1_17[1,1]:.4f}*(g_U3^V)^2 => 90% CL |g_d^V-g_s^V| < {np.sqrt(6.6e-9/Q1_17[1,1]):.3e}")
    print(f"  [m_X=17.0 MeV] K+ ->pi+pi0X: a(g_T3A^2)={Q_Kpp0_4[0,0]:.5f}, b((g_Kpp0-g_T3V)^2)={Q_Kpp0_4[1,1]:.5f}, cross={2*Q_Kpp0_4[0,1]:+.5f}")
    print(f"  [m_X=17.0 MeV] K_L->pi+pi-X: pref={Q_KLpm_2[1,1]:.4f}, ratios=({Q_KLpm_2[0,0]/Q_KLpm_2[1,1]:.5f}, {2*Q_KLpm_2[0,1]/Q_KLpm_2[1,1]:+.5f}, 1.00000)")
    print(f"                 Pure vector BR = {Q3_17[1,1]:.4f}*(g_U3^V)^2 (vs 2*K_L->pi0pi0X = {2*Q1_17[1,1]:.4f})")
    print(f"  [m_X=17.0 MeV] K+ ->pi+ X  : conservative BR = {c_Kpip:.4f}*(g_Kpi+)^2 => |g_Kpi+| < {np.sqrt(1e-5/c_Kpip):.3e} (exact 1/(2pi) is 2x)")

    # Exact 4D spin-summed K+ -> pi+ gamma X (m_{gamma X} > 260 MeV)
    def amp_Kpipg_exact(s12, s23):
        if s23 <= 0.260 ** 2:
            return 0.0
        E1 = (M_KC ** 2 + M_PIC ** 2 - s23) / (2.0 * M_KC)
        s13 = M_KC ** 2 + M_PIC ** 2 + MX_17 ** 2 - s12 - s23
        E2 = (M_KC ** 2 - s13) / (2.0 * M_KC)
        p1m = np.sqrt(max(0.0, E1 ** 2 - M_PIC ** 2))
        c12 = np.clip((E1 * E2 - 0.5 * (s12 - M_PIC ** 2)) / (p1m * E2 + 1e-30), -1.0, 1.0)
        pK = np.array([M_KC, 0.0, 0.0, 0.0])
        p1 = np.array([E1, 0.0, 0.0, p1m])
        kg = np.array([E2, 0.0, E2 * np.sqrt(max(0.0, 1.0 - c12 ** 2)), E2 * c12])
        kX = pK - p1 - kg
        M = 2.0 * E_EM * KAPPA8 * (ETA4 + np.outer(pK, p1) / dot4(pK, kg) - np.outer(p1, pK) / dot4(p1, kg))
        kX_lo = ETA4 @ kX
        P_X = -ETA4 + np.outer(kX_lo, kX_lo) / (MX_17 ** 2)
        return float(np.einsum("mn,ab,ma,nb->", M, M, -ETA4, P_X))

    # Integrate K+ -> pi+ gamma X
    s12_min, s12_max = M_PIC ** 2, (M_KC - MX_17) ** 2
    xu, wu = np.polynomial.legendre.leggauss(60)
    xv, wv = np.polynomial.legendre.leggauss(60)
    s12_v = 0.5 * (s12_max - s12_min) * xu + 0.5 * (s12_max + s12_min)
    ds12 = 0.5 * (s12_max - s12_min)
    acc = 0.0
    for iu, s12 in enumerate(s12_v):
        E2 = (s12 - M_PIC ** 2) / (2.0 * np.sqrt(s12))
        EX = (M_KC ** 2 - s12 - MX_17 ** 2) / (2.0 * np.sqrt(s12))
        pXm = np.sqrt(max(0.0, EX ** 2 - MX_17 ** 2))
        lo, hi = (E2 + EX) ** 2 - (E2 + pXm) ** 2, (E2 + EX) ** 2 - (E2 - pXm) ** 2
        if hi <= lo:
            continue
        s23_v = 0.5 * (hi - lo) * xv + 0.5 * (hi + lo)
        ds23 = 0.5 * (hi - lo)
        for iv, s23 in enumerate(s23_v):
            acc += (wu[iu] * ds12) * (wv[iv] * ds23) * amp_Kpipg_exact(s12, s23)
    br_Kpipg_c = acc / (256.0 * np.pi ** 3 * M_KC ** 3) / GAM_KP
    print(f"  [m_X=17.0 MeV] K+ ->pi+gamX (m_gX>260 MeV): BR = {br_Kpipg_c:.5f}*(g_Kpi+)^2 => |g_Kpi+| < {np.sqrt(1.19e-8/br_Kpipg_c):.3e}")
    assert 0.14 < br_Kpipg_c < 0.15

    # PSD check
    for name, Q in [("Q_KL00", Q1_17), ("Q_Kpp0", Q2_17), ("Q_KLpm", Q3_17), ("Q_Kpip", Q4_17)]:
        assert np.min(np.linalg.eigvalsh(Q)) >= -1e-12, f"{name} not PSD"

    # Dark photon check directly on rate matrices + mutated 2602.19479 Eq. III.16 / III.20 rates!
    g_DP = np.array([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0, 0.0, 0.0, 0.0])
    br_DP_1 = float(g_DP @ Q1_17 @ g_DP)
    br_DP_2 = float(g_DP @ Q2_17 @ g_DP)
    br_DP_3 = float(g_DP @ Q3_17 @ g_DP)
    br_DP_4 = float(g_DP @ Q4_17 @ g_DP)
    hostert_DP_Kpp0 = 1.1 + 0.13 + 4.9 - 4.4 + 0.51
    hostert_DP_KLpm = 227.0 * (0.08 + 0.74 + 0.43)
    print(f"  Dark photon (17 MeV): BR(KL00)={br_DP_1:.2e}, BR(K+pi+pi0)={br_DP_2:.3e} [Eq. III.16: {hostert_DP_Kpp0:.2f}], BR(KLpi+pi-)={br_DP_3:.2e} [Eq. III.20: {hostert_DP_KLpm:.2f}], BR(K+pi+)={br_DP_4:.2e}")
    assert br_DP_1 < 1e-25 and abs(br_DP_2 - 1.418e-5) < 1e-7 and br_DP_3 < 1e-25 and br_DP_4 < 1e-25

    # Exact 6D algebraic rank hierarchy in isospin limit
    Qi1, Qi2, Qi3, Qi4, _ = build_kaon_matrices(MX_17, isospin_limit=True)
    S3 = Qi1 / 6.6e-9 + Qi2 / 1.89e-8 + Qi3 / 2.18e-8
    v_B = np.array([1.0, 1.0, 1.0, 0.0, 0.0, 0.0])
    v_EM = np.array([2.0 / 3.0, -1.0 / 3.0, -1.0 / 3.0, 0.0, 0.0, 0.0])
    v_A0 = np.array([0.0, 0.0, 0.0, 1.0, 1.0, -(3.0 - 5.0 * RC) / (1.0 + RC)])
    v_proto = np.array([-0.5, 1.0, 1.0, 0.0, 0.0, 0.0])
    ev3 = np.linalg.eigvalsh(S3)
    for v in (v_B, v_EM, v_A0, v_proto):
        assert abs(float(v @ S3 @ v)) < 1e-13 * np.max(ev3) * float(v @ v)
    rank3 = int(np.sum(ev3 > 1e-6 * np.max(ev3)))
    assert rank3 == 3

    S4 = S3 + np.outer(np.array([2., 1., 0., 0., 0., 0.]), np.array([2., 1., 0., 0., 0., 0.])) / (2.5e-4) ** 2
    ev4 = np.linalg.eigvalsh(S4)
    rank4 = int(np.sum(ev4 > 1e-6 * np.max(ev4)))
    assert rank4 == 4 and abs(float(v_proto @ S4 @ v_proto)) < 1e-13 * np.max(ev4) * float(v_proto @ v_proto)
    assert abs(float(v_A0 @ S4 @ v_A0)) < 1e-13 * np.max(ev4) * float(v_A0 @ v_A0)

    S5 = S4 + Qi4 / 1.0e-5
    ev5 = np.linalg.eigvalsh(S5)
    rank5 = int(np.sum(ev5 > 1e-6 * np.max(ev5)))
    gKpip_vA0 = float(np.array([0., (1 + RC) / (1 - RC), -(1 + RC) / (1 - RC), 2., 1., 1.]) @ v_A0)
    assert abs(gKpip_vA0 - 8.0 * RC / (1.0 + RC)) < 1e-14
    assert rank5 == 5 and abs(float(v_proto @ S5 @ v_proto)) < 1e-13 * np.max(ev5) * float(v_proto @ v_proto)

    S6 = S5 + np.outer(np.array([1., -1., 0., 1., -1., 0.]), np.array([1., -1., 0., 1., -1., 0.])) / (8.5e-5) ** 2
    rank6 = int(np.sum(np.linalg.eigvalsh(S6) > 1e-6 * np.max(np.linalg.eigvalsh(S6))))
    assert rank6 == 6
    print(f"  Exact 6D rank hierarchy (isospin limit): 3 K->pipiX={rank3}/6 | +NA48/2={rank4}/6 | +K+->pi+X={rank5}/6 | +SINDRUM-I={rank6}/6")
    print(f"  Exact axial flat ray v_A0 = (0,0,0, 1, 1, {v_A0[5]:.4f}); g_{{Kpi+}}(v_A0) = 8r/(1+r) = {gKpip_vA0:.5f}")
    return Q1_17, Q2_17, Q3_17, Q4_17


# ==============================================================================
# SECTION 3: PRIMAL-DUAL CONVEX QCQP BOUNDS & BATRA ET AL. (2604.22278) AUDIT
# ==============================================================================
def exact_qcqp_max(w, Qs, bs, nlo_err=0.0):
    f_nlo = (1.0 - nlo_err) ** 2
    Qhats = [(f_nlo / b) * Q for Q, b in zip(Qs, bs)]
    K = len(Qhats)

    def dual_obj(t):
        lam = np.exp(t - np.max(t))
        lam /= np.sum(lam)
        M = sum(l * Q for l, Q in zip(lam, Qhats))
        ev, U = np.linalg.eigh(M)
        thresh = 1e-11 * np.max(ev)
        proj = U.T @ w
        if np.any((ev <= thresh) & (np.abs(proj) > 1e-7 * np.linalg.norm(w))):
            return 1e10
        inv_ev = np.where(ev > thresh, 1.0 / np.maximum(ev, thresh), 0.0)
        return np.sqrt(np.sum(inv_ev * proj ** 2))

    best_dual, best_lam = 1e30, None
    inits = [np.zeros(K), np.linspace(-1.5, 1.5, K), np.linspace(1.5, -1.5, K)]
    for k in range(K):
        v = np.zeros(K)
        v[k] = 3.0
        inits.append(v)
    for init in inits:
        res = optimize.minimize(dual_obj, init, method="Nelder-Mead",
                                options={"xatol": 1e-11, "fatol": 1e-13, "maxiter": 8000})
        if res.fun < best_dual:
            best_dual = res.fun
            l = np.exp(res.x - np.max(res.x))
            best_lam = l / np.sum(l)
    M_opt = sum(l * Q for l, Q in zip(best_lam, Qhats))
    ev, U = np.linalg.eigh(M_opt)
    thresh = 1e-11 * np.max(ev)
    inv_ev = np.where(ev > thresh, 1.0 / np.maximum(ev, thresh), 0.0)
    g_cand = U @ (inv_ev * (U.T @ w))
    max_viol = max(float(g_cand @ Qh @ g_cand) for Qh in Qhats)
    g_primal = g_cand / np.sqrt(max_viol)
    primal_val = abs(float(w @ g_primal))
    gap = abs(best_dual - primal_val) / max(1e-30, best_dual)
    return primal_val, best_dual, gap


def verify_qcqp_and_batra(Q1_17, Q2_17, Q3_17, Q4_17):
    print("\n" + "=" * 78)
    print("SECTION 3: PRIMAL-DUAL QCQP BOUNDS & BATRA ET AL. (2604.22278) AUDIT")
    print("=" * 78)
    Q1, Q2, Q3, Q4, _ = build_kaon_matrices(MX_FIT, isospin_limit=False)
    Qs_3, bs_3 = [Q1, Q2, Q3], [6.6e-9, 1.89e-8, 2.18e-8]
    Qs_4, bs_4 = Qs_3 + [Q4], bs_3 + [1.0e-5]

    mX_MeV = MX_FIT * 1e3
    wC, kC = 17.23, np.sqrt(17.23 ** 2 - mX_MeV ** 2)
    wHm, kHm = 21.01, np.sqrt(21.01 ** 2 - mX_MeV ** 2)
    cA_C = 0.25 * (kC / wC) ** 3 / (4.0 * np.pi * ALPHA)
    cA_He = (0.20 / 0.87) * (wHm ** 2 * kHm ** 3 / (72.0 * np.pi * mX_MeV ** 2)) * (15.5 / 197.32698 ** 2) * 1e6 / 3.3e-4

    w_gT3A = np.array([0., 0., 0., 1., -1., 0.])
    w_ap_p_an = np.array([0., 0., 0., 0.367, 0.367, -0.052])  # Alexandrou du,dd + Kozaczuk ds

    p_T3A_3, d_T3A_3, g_T3A_3 = exact_qcqp_max(w_gT3A, Qs_3, bs_3, 0.0)
    p_T3A_3_nlo, d_T3A_3_nlo, g_T3A_3_nlo = exact_qcqp_max(w_gT3A, Qs_3, bs_3, 0.4)
    p_T3A_4, d_T3A_4, g_T3A_4 = exact_qcqp_max(w_gT3A, Qs_4, bs_4, 0.0)
    p_He_gs0, d_He_gs0, g_He_gs0 = exact_qcqp_max(w_ap_p_an[:5], [Q[:5, :5] for Q in Qs_3], bs_3, 0.0)
    p_He_gs0_nlo, d_He_gs0_nlo, g_He_gs0_nlo = exact_qcqp_max(w_ap_p_an[:5], [Q[:5, :5] for Q in Qs_3], bs_3, 0.4)

    for lbl, p, d, g in [
        ("3 K->pipiX (LO):       |g_u^A - g_d^A|", p_T3A_3, d_T3A_3, g_T3A_3),
        ("3 K->pipiX (±40% NLO): |g_u^A - g_d^A|", p_T3A_3_nlo, d_T3A_3_nlo, g_T3A_3_nlo),
        ("4 Kaons (LO):          |g_u^A - g_d^A|", p_T3A_4, d_T3A_4, g_T3A_4),
        ("3 K->pipiX (LO, gsA=0):  |a_p + a_n|  ", p_He_gs0, d_He_gs0, g_He_gs0),
        ("3 K->pipiX (NLO, gsA=0): |a_p + a_n|  ", p_He_gs0_nlo, d_He_gs0_nlo, g_He_gs0_nlo),
    ]:
        print(f"  {lbl}: primal={p:.4e}, dual={d:.4e}, rel_gap={g:.2e}")
        assert g < 1e-4

    RC_A_max_3 = cA_C * (1.267 * p_T3A_3) ** 2
    RC_A_max_3_nlo = cA_C * (1.267 * p_T3A_3_nlo) ** 2
    RHe_A_gs0 = cA_He * p_He_gs0 ** 2
    RHe_A_gs0_nlo = cA_He * p_He_gs0_nlo ** 2
    print(f"  => R_{{C,A}} max (3 K->pipiX ONLY, LO)  = {RC_A_max_3:.3e} ({3.6e-6/RC_A_max_3:.0f}x below ATOMKI 12C)")
    print(f"  => R_{{C,A}} max (3 K->pipiX, ±40% NLO) = {RC_A_max_3_nlo:.3e} ({3.6e-6/RC_A_max_3_nlo:.0f}x below ATOMKI 12C)")
    print(f"  => R_{{He,A}} max (g_s^A=0, LO)         = {RHe_A_gs0:.3e} ({0.20/RHe_A_gs0:.0f}x below ATOMKI 4He)")
    print(f"  => R_{{He,A}} max (g_s^A=0, ±40% NLO)   = {RHe_A_gs0_nlo:.3e} ({0.20/RHe_A_gs0_nlo:.0f}x below ATOMKI 4He)")
    assert RC_A_max_3 < 1e-9 and RHe_A_gs0 < 5e-3

    # 8D hard 90% CL upper bounds under:
    #   (a) Updated arXiv:2504.14014 (Fan 2023) (g-2)_e 2sig envelope: [-1.548e-12, +0.660e-12]
    #   (b) Previous arXiv:2501.05507 (Hanneke 2008) (g-2)_e 2sig envelope: [-1.48e-12, +1.20e-12]
    #   (c) Ultra-conservative: ±40% NLO, NO K+->pi+X, NO (g-2)_e
    w18, k18 = 18.15, np.sqrt(18.15 ** 2 - mX_MeV ** 2)
    wHp, kHp = 20.21, np.sqrt(20.21 ** 2 - mX_MeV ** 2)
    w0_18, w1_18 = 0.98 * 0.014, (-0.21 + 0.98 * 0.549) * 0.767
    for lbl_c, use_Kpip, gm2_env, nlo_err in [
        ("LO, NO K+->pi+X, +gm2 [2504.14014 Fan23 2sig]", False, "new_2504", 0.0),
        ("LO, +K+->pi+X,   +gm2 [2501.05507 old  2sig]", True,  "old_2501", 0.0),
        ("LO, NO K+->pi+X, +gm2 [2501.05507 old  2sig]", False, "old_2501", 0.0),
        ("±40% NLO, NO K+->pi+X, NO gm2               ", False, "none",     0.4),
    ]:
        f_nlo = (1.0 - nlo_err) ** 2
        cons = [
            {"type": "ineq", "fun": lambda x, f=f_nlo: 6.6e-9 - f * ((x[:6] * 1e-4) @ Q1 @ (x[:6] * 1e-4))},
            {"type": "ineq", "fun": lambda x, f=f_nlo: 1.89e-8 - f * ((x[:6] * 1e-4) @ Q2 @ (x[:6] * 1e-4))},
            {"type": "ineq", "fun": lambda x, f=f_nlo: 2.18e-8 - f * ((x[:6] * 1e-4) @ Q3 @ (x[:6] * 1e-4))},
            {"type": "ineq", "fun": lambda x: (2.5e-4) ** 2 - (2 * x[0] + x[1]) ** 2 * 1e-8},
            {"type": "ineq", "fun": lambda x: (8.5e-5) ** 2 - ((x[0] + x[3]) - (x[1] + x[4]) + (x[6] - x[7])) ** 2 * 1e-8},
            {"type": "ineq", "fun": lambda x: (6.0e-4) ** 2 - (x[6] ** 2 + x[7] ** 2) * 1e-8},
            {"type": "ineq", "fun": lambda x: (5.6e-4) ** 2 - (x[6] ** 2 + PADME_AX_RATIO * x[7] ** 2) * 1e-8},
            {"type": "ineq", "fun": lambda x: (1.0e-8) ** 2 - (x[6] * x[7] * 1e-8) ** 2},
            {"type": "ineq", "fun": lambda x: (1.5e-11) ** 2 - (x[7] * 1e-4 * (55 * (2 * x[0] + x[1]) + 78 * (x[0] + 2 * x[1])) * 1e-4 / 133) ** 2},
        ]
        if use_Kpip:
            cons.append({"type": "ineq", "fun": lambda x, f=f_nlo: 1.0e-5 - f * ((x[:6] * 1e-4) @ Q4 @ (x[:6] * 1e-4))})
        if gm2_env == "old_2501":
            cons.append({"type": "ineq", "fun": lambda x: 1.20e-12 - (7.6e-6 * x[6] ** 2 - 3.80e-5 * x[7] ** 2) * 1e-8})
            cons.append({"type": "ineq", "fun": lambda x: (7.6e-6 * x[6] ** 2 - 3.80e-5 * x[7] ** 2) * 1e-8 + 1.48e-12})
        elif gm2_env == "new_2504":
            cons.append({"type": "ineq", "fun": lambda x: 0.660e-12 - (CV_GM2_EX * x[6] ** 2 + CA_GM2_EX * x[7] ** 2) * 1e-8})
            cons.append({"type": "ineq", "fun": lambda x: (CV_GM2_EX * x[6] ** 2 + CA_GM2_EX * x[7] ** 2) * 1e-8 + 1.548e-12})

        def max_8d(fn):
            best = 0.0
            rng_l = np.random.default_rng(1)
            starts = [
                np.array([-2.0, 4.0, 4.0, 1.3, 0.0, -0.8, 3.0, 0.0]),
                np.array([-2.0, 4.0, 4.0, 1.3, 0.0, -0.8, 4.0, 0.0]),
                np.array([-3.0, 6.0, 6.0, 2.2, 0.0, -1.3, 5.6, 0.0]),
                np.array([-2.0, 4.0, 4.0, 1.0, -1.0, 0.0, 4.0, 0.0]),
                np.array([-3.0, 6.0, 6.0, 0.0, 0.0, 0.0, 5.0, 0.0]),
                np.array([-2.0, 4.0, 4.0, 1.0, 1.0, -2.5, 4.0, 0.0]),
                np.array([0.8, -1.0, -1.0, 0.0, 0.0, 0.0, 0.0, 2.0]),
                np.array([-1.0, 2.0, 2.0, 0.0, 0.0, 0.0, 0.0, -2.0]),
            ] + [rng_l.normal(0, 2.0, 8) for _ in range(4)]
            for s in starts:
                res = optimize.minimize(lambda x: -fn(x), s, method="SLSQP", constraints=cons,
                                        options={"ftol": 1e-12, "maxiter": 350})
                if all(c["fun"](res.x) >= -1e-11 for c in cons):
                    best = max(best, fn(res.x))
            return best

        m_gT3V = max_8d(lambda x: abs(x[0] - x[1]) * 1e-4)
        m_gnV = max_8d(lambda x: abs(x[0] + 2 * x[1]) * 1e-4)
        m_RC_V = ((m_gT3V / E_EM) ** 2) * (kC / wC) * (1.0 + mX_MeV ** 2 / (2.0 * wC ** 2))
        m_Be18_V = max_8d(lambda x: ((w0_18 * (3 * x[0] + 3 * x[1]) + w1_18 * (x[0] - x[1])) * 1e-4 / (E_EM * (w0_18 + w1_18))) ** 2 * (k18 / w18) ** 3)
        # Exact E0 vector ratio: 15/(8 alpha^2) (g_p^V+g_n^V)^2 m_X^2 k^3 / omega^5 (2006.01151 Eq. 1086; 2212.06453 Sec. 3)
        m_He_V = max_8d(lambda x: (15.0 / (8.0 * ALPHA ** 2)) * ((3 * x[0] + 3 * x[1]) * 1e-4) ** 2 * (mX_MeV ** 2 * kHp ** 3 / wHp ** 5))
        print(f"  [8D Hard 90% CL: {lbl_c}]")
        print(f"    max |g_p^V-g_n^V|={m_gT3V:.3e} => max R_C,V={m_RC_V:.3e} | max |g_n^V|={m_gnV:.3e} (eps_n={m_gnV/E_EM:.3e}) => max R_Be18,V={m_Be18_V:.3e}, max R_He,V={m_He_V:.4f}")
        assert m_RC_V < 2.5e-6 and m_Be18_V < 3e-7 and m_He_V < 0.01

    # Refutation of Batra et al. (2604.22278, PRD 114, 015042) Main Model (Table IV)
    g_batra_unit = np.array([0.0, 0.0, -0.5, 0.0, 0.0, -0.5])
    br1_u = float(g_batra_unit @ Q1_17 @ g_batra_unit)
    br3_u = float(g_batra_unit @ Q3_17 @ g_batra_unit)
    Xnu_max = np.sqrt(6.6e-9 / br1_u)
    ratio_5e3_KL00 = (5e-3) ** 2 * br1_u / 6.6e-9
    ratio_1e2_KL00 = (1e-2) ** 2 * br1_u / 6.6e-9
    ratio_5e3_KLpm = (5e-3) ** 2 * br3_u / 2.18e-8
    ratio_1e2_KLpm = (1e-2) ** 2 * br3_u / 2.18e-8
    print(f"\n  Batra et al. (2604.22278, PRD 114, 015042) Main Model (Table IV, m_X = 17 MeV):")
    print(f"    BR(KL->pi0pi0X) = {br1_u:.3f}*(X_nu g_x)^2 | BR(KL->pi+pi-X) = {br3_u:.3f}*(X_nu g_x)^2")
    print(f"    X_nu g_x in [5e-3, 1e-2]: K_L->pi0pi0X = [{ratio_5e3_KL00:.2e}, {ratio_1e2_KL00:.2e}]x UL | K_L->pi+pi-X = [{ratio_5e3_KLpm:.2e}, {ratio_1e2_KLpm:.2e}]x UL")
    print(f"    Max allowed |X_nu g_x| = {Xnu_max:.3e} => max |a_p|=|a_n| = {0.013*Xnu_max:.3e} (rate suppressed by {(0.013*Xnu_max/1e-4)**2:.2e})")
    assert ratio_5e3_KL00 > 4e4 and ratio_1e2_KL00 > 1.7e5 and Xnu_max < 2.5e-5
    return Q1, Q2, Q3, Q4


# ==============================================================================
# SECTION 4: FULL 8D NUISANCE-PROFILED GLOBAL CHI^2 (RATES ONLY, NO FASER)
#            WITH COMPLETE TERM-BY-TERM BREAKDOWN & GOF CRITERIA
# ==============================================================================
def solve_cubic_min(R_V, c, M0, dM, mu_exp, sig_exp):
    if dM < 1e-18 or c < 1e-30:
        r = R_V + c * M0 ** 2
        return ((r - mu_exp) / sig_exp) ** 2, r, 0.0
    A3 = 2.0 * (c ** 2) * (dM ** 2) / (sig_exp ** 2)
    p = (2.0 * c * (R_V - mu_exp) * (dM ** 2) / (sig_exp ** 2) + 1.0) / A3
    q = -M0 / A3
    disc = (0.5 * q) ** 2 + (p / 3.0) ** 3
    if disc >= 0.0:
        sq = np.sqrt(disc)
        ys = [np.cbrt(-0.5 * q + sq) + np.cbrt(-0.5 * q - sq)]
    else:
        r_c = 2.0 * np.sqrt(-p / 3.0)
        phi = np.arccos(np.clip(-0.5 * q / np.sqrt((-p / 3.0) ** 3), -1.0, 1.0)) / 3.0
        ys = [r_c * np.cos(phi + 2.0 * np.pi * k / 3.0) for k in range(3)]
    best_v, best_r, best_t = 1e30, R_V, 0.0
    for y in ys:
        t = (y - M0) / dM
        r = R_V + c * y ** 2
        v = ((r - mu_exp) / sig_exp) ** 2 + t ** 2
        if v < best_v:
            best_v, best_r, best_t = v, r, t
    return best_v, best_r, best_t


def _eval_chi2_global(x11, Q1, Q2, Q3, Q4, include_C12=True, use_Kpip=True, gm2_mode="old_2501",
                      use_electron_lower="none", nlo_amp_err=0.0, he_ax_err=0.5,
                      c12_ax_err=0.5, c12_rate_mult=1.0, xi=0.549, spin_set="Alexandrou_Kds",
                      mode="full", fix_gsA_zero=False, use_kaons=True):
    mX = MX_FIT * 1e3
    w18, k18 = 18.15, np.sqrt(18.15 ** 2 - mX ** 2)
    w17, k17 = 17.64, np.sqrt(17.64 ** 2 - mX ** 2)
    wHp, kHp = 20.21, np.sqrt(20.21 ** 2 - mX ** 2)
    wHm, kHm = 21.01, np.sqrt(21.01 ** 2 - mX ** 2)
    wC, kC = 17.23, np.sqrt(17.23 ** 2 - mX ** 2)
    cA_Be18 = (k18 / (18.0 * np.pi)) * (2.0 + (w18 / mX) ** 2) * 1e6 / 1.9
    cA_Be17 = (k17 / (18.0 * np.pi)) * (2.0 + (w17 / mX) ** 2) * 1e6 / 15.0
    cA_He = (0.20 / 0.87) * (wHm ** 2 * kHm ** 3 / (72.0 * np.pi * mX ** 2)) * (15.5 / 197.32698 ** 2) * 1e6 / 3.3e-4
    cA_C = 0.25 * (kC / wC) ** 3 / (4.0 * np.pi * ALPHA)

    g = x11[:8] * 1e-4
    u18, u17, uHe = x11[8], x11[9], x11[10]
    g6 = g[:6].copy()
    geV, geA = g[6], g[7]
    if mode == "pure_V":
        g6[3:] = 0.0
    elif mode == "pure_A":
        g6[:3] = 0.0
    if fix_gsA_zero:
        g6[5] = 0.0
    guV, gdV, gsV, guA, gdA, gsA = g6

    gpV = 2.0 * guV + gdV
    gnV = guV + 2.0 * gdV
    if spin_set == "Alexandrou_Kds":
        du, dd, ds = 0.817, -0.450, -0.026
    elif spin_set == "Alexandrou_full":
        du, dd, ds = 0.817, -0.450, -0.061
    else:
        du, dd, ds = 0.897, -0.367, -0.026
    ap = du * guA + dd * gdA + ds * gsA
    an = dd * guA + du * gdA + ds * gsA

    w0_18, w1_18 = 0.98 * 0.014, (-0.21 + 0.98 * xi) * 0.767
    w0_17, w1_17 = 0.21 * 0.014, (0.98 + 0.21 * xi) * 0.767
    R_Be18_V = ((w0_18 * (gpV + gnV) + w1_18 * (gpV - gnV)) / (E_EM * (w0_18 + w1_18))) ** 2 * (k18 / w18) ** 3
    R_Be17_V = ((w0_17 * (gpV + gnV) + w1_17 * (gpV - gnV)) / (E_EM * (w0_17 + w1_17))) ** 2 * (k17 / w17) ** 3
    # Exact E0 vector ratio: 15/(8 alpha^2) (g_p^V+g_n^V)^2 m_X^2 k^3 / omega^5 (2006.01151 Eq. 1086; 2212.06453 Sec. 3)
    R_He_V = (15.0 / (8.0 * ALPHA ** 2)) * (gpV + gnV) ** 2 * (mX ** 2 * kHp ** 3 / wHp ** 5)
    R_C_V = ((gpV - gnV) / E_EM) ** 2 * (kC / wC) * (1.0 + mX ** 2 / (2.0 * wC ** 2))

    d18 = max(0.25, 1.0 + (0.4 / 1.9) * u18)
    d17 = max(0.25, 1.0 + (1.8 / 15.0) * u17)
    dHe = max(0.25, 1.0 + (1.0 / 3.3) * uHe)

    c18, R_Be18, t18 = solve_cubic_min(R_Be18_V, cA_Be18 / d18, -0.047 * ap - 0.132 * an,
                                       np.sqrt((0.029 * ap) ** 2 + (0.033 * an) ** 2), 5.5e-6, 1.0e-6)
    chi2_Be18 = c18 + u18 ** 2

    w_a, w_m = 1.0 / (2.0e-6) ** 2, 1.0 / (1.8e-6 / 1.6448536) ** 2
    mu17_c = (2.0e-6 * w_a) / (w_a + w_m)
    sig17_c = 1.0 / np.sqrt(w_a + w_m)
    const17 = (2.0e-6 - mu17_c) ** 2 * w_a + mu17_c ** 2 * w_m
    c17, R_Be17, t17 = solve_cubic_min(R_Be17_V, cA_Be17 / d17, 0.102 * ap - 0.073 * an,
                                       np.sqrt((0.028 * ap) ** 2 + (0.029 * an) ** 2), mu17_c, sig17_c)
    chi2_Be17 = c17 + const17 + u17 ** 2

    cHe, R_He, tHe = solve_cubic_min(R_He_V, cA_He / dHe, ap + an, he_ax_err * abs(ap + an), 0.20, 0.03)
    chi2_He = cHe + uHe ** 2

    if include_C12:
        chi2_C, R_C, tC = solve_cubic_min(R_C_V, cA_C * c12_rate_mult, ap - an,
                                          c12_ax_err * abs(ap - an), 3.6e-6, 0.3e-6)
    else:
        chi2_C, R_C, tC = 0.0, R_C_V + cA_C * c12_rate_mult * (ap - an) ** 2, 0.0

    f_nlo = (1.0 - nlo_amp_err) ** 2
    c90 = 2.705543
    chi2_KL00 = c90 * f_nlo * (g6 @ Q1 @ g6) / 6.6e-9 if use_kaons else 0.0
    chi2_Kpp0 = c90 * f_nlo * (g6 @ Q2 @ g6) / 1.89e-8 if use_kaons else 0.0
    chi2_KLpm = c90 * f_nlo * (g6 @ Q3 @ g6) / 2.18e-8 if use_kaons else 0.0
    chi2_Kpip = (c90 * f_nlo * (g6 @ Q4 @ g6) / 1.0e-5) if (use_kaons and use_Kpip) else 0.0
    chi2_kaon = chi2_KL00 + chi2_Kpp0 + chi2_KLpm + chi2_Kpip

    chi2_NA48 = c90 * (gpV / 2.5e-4) ** 2
    chi2_SIN = c90 * (((guV + guA) - (gdV + gdA) + (geV - geA)) / 8.5e-5) ** 2
    ge2 = geV ** 2 + geA ** 2
    ge_padme_sq = geV ** 2 + PADME_AX_RATIO * geA ** 2
    ge_padme = np.sqrt(ge_padme_sq)
    chi2_KLOE = c90 * ge2 / (6.0e-4) ** 2
    # Avoid double-counting PADME Run III: positive excess band REPLACES the zero-centered UL
    if use_electron_lower == "PADME_band":
        chi2_PADME = ((ge_padme - 5.1e-4) / 0.5e-4) ** 2
    else:
        chi2_PADME = c90 * ge_padme_sq / (5.6e-4) ** 2
    chi2_E158 = c90 * (geV * geA / 1.0e-8) ** 2
    gCsV = (55.0 * gpV + 78.0 * gnV) / 133.0
    chi2_APV = c90 * (geA * gCsV / 1.5e-11) ** 2
    chi2_ana = c90 * (ap * gCsV / 6.0e-8) ** 2
    chi2_nPb = c90 * (gnV * ((126.0 / 208.0) * gnV + (82.0 / 208.0) * gpV) / 3.6e-5) ** 2

    if gm2_mode == "old_2501":
        dae = 7.6e-6 * geV ** 2 - 3.80e-5 * geA ** 2
        chi2_gm2 = min(((dae - 0.48e-12) / 0.36e-12) ** 2, ((dae + 0.88e-12) / 0.30e-12) ** 2)
    elif gm2_mode == "new_2504":
        dae = CV_GM2_EX * geV ** 2 + CA_GM2_EX * geA ** 2
        chi2_gm2 = min(((dae - 0.338e-12) / 0.161e-12) ** 2, ((dae + 1.020e-12) / 0.264e-12) ** 2)
    else:
        chi2_gm2 = 0.0

    chi2_elow = 0.0
    ge_abs = np.sqrt(ge2)
    if use_electron_lower == "NA64_high" and ge_abs < 2.1e-4:
        chi2_elow = c90 * ((2.1e-4 - ge_abs) / 0.15e-4) ** 2
    elif use_electron_lower == "ATOMKI_tau":
        chi2_elow = ((ge_abs - 1.73e-5) / 0.21e-5) ** 2

    tot = (chi2_Be18 + chi2_Be17 + chi2_He + chi2_C + chi2_kaon + chi2_NA48
           + chi2_SIN + chi2_KLOE + chi2_PADME + chi2_E158 + chi2_APV
           + chi2_ana + chi2_nPb + chi2_gm2 + chi2_elow)
    terms = {
        "Be18": chi2_Be18, "Be17": chi2_Be17, "He": chi2_He, "C12": chi2_C,
        "KL00": chi2_KL00, "Kpp0": chi2_Kpp0, "KLpm": chi2_KLpm, "Kpip": chi2_Kpip,
        "kaon": chi2_kaon, "NA48": chi2_NA48, "SIN": chi2_SIN, "KLOE": chi2_KLOE,
        "PADME": chi2_PADME, "E158": chi2_E158, "APV": chi2_APV, "ana": chi2_ana,
        "nPb": chi2_nPb, "gm2": chi2_gm2, "elow": chi2_elow, "const17": const17,
        "R_Be18": R_Be18, "R_Be17": R_Be17, "R_He": R_He, "R_C": R_C,
        "geV": geV, "geA": geA, "gpV": gpV, "gnV": gnV, "ap": ap, "an": an,
    }
    return tot, terms


def _fit_one_scenario(args):
    code, desc, kwargs, Q1, Q2, Q3, Q4, v_near = args
    rng = np.random.default_rng(123)
    best_val, best_x = 1e30, None
    seeds = [
        np.array([-2.5, 5.0, 5.0, 0., 0., 0., 4.0, 0., 0., 0., 0.]),
        np.array([-2.5, 5.0, 5.0, 1.0, 1.0, -2.5, 4.0, 0., 0., 0., 0.]),
        np.array([-3.0, 6.0, 6.0, 0., 0., 0., 9.5, 0., 0., 0., 0.]),
        np.array([0., 0., 0., 1.5, 1.5, -3.7, 0., 1.5, 0., 0., 0.]),
        np.array([0., 0., 0., 2.2, 2.2, -5.4, 2.5, 0., 0., 0., 0.]),
        np.array([-1., 2., 2., 1.5, 1.5, -3.7, 2.5, 0., 0., 0., 0.]),
        np.array([-4., 8., 8., 0.5, -0.5, 0.0, 5.0, 0., 0., 0., 0.]),
        np.array([0., 0., 0., 1.0, 1.0, -2.4, 0.0, 0.0, 0., 0., 0.]),
        np.array([0., 0., 0., 1.5, 1.5, -3.7, 0.17, 0.0, 0., 0., 0.]),
        np.array([0., 0., 0., 0.6, 0.6, 0.0, 2.1, 0., 0., 0., 0.]),
        # Cs-(g-2)_e axial-electron + 133Cs-phobic seeds (188*guV + 211*gdV = 0 => guV/gdV = -211/188)
        np.array([-0.5, 0.5, 0.5, 1.0, 0.5, 0.0, 0.0, -1.5, 0., 0., 0.]),
        np.array([1.1, -1.0, -1.0, 1.5, 1.5, -3.7, 0.0, 1.5, 0., 0., 0.]),
        np.array([-1.1, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, -1.5, 0., 0., 0.]),
        np.array([0.0, 0.0, 0.0, 0.5, 0.5, 0.0, 0.0, 1.5, 0., 0., 0.]),
        np.array([0.0, 0.0, 0.0, 0.5, 0.5, 0.0, 0.0, -1.5, 0., 0., 0.]),
    ]
    # Physical-mass near-flat axial eigenvector v_near of 3-channel K->pipiX (critical when K+->pi+X is dropped!)
    for amp in (160.0, -160.0, 260.0, -260.0):
        for vec0, geV0, geA0 in [
            (np.array([4.9, -4.4, -4.4]), -3.0, 0.2),
            (np.array([-4.9, 4.4, 4.4]), 3.0, -0.2),
            (np.array([0.0, 0.0, 0.0]), 0.0, 1.5),
        ]:
            s = np.zeros(11)
            s[:6] = amp * v_near
            s[:3] += vec0
            s[6], s[7] = geV0, geA0
            seeds.append(s)
    for _ in range(6):
        s = np.zeros(11)
        s[:8] = rng.normal(0, 2.5, 8)
        seeds.append(s)

    obj = lambda x: _eval_chi2_global(x, Q1, Q2, Q3, Q4, **kwargs)[0]
    cands = []
    for s in seeds:
        r_g = optimize.minimize(obj, s, method="L-BFGS-B", options={"ftol": 1e-13, "gtol": 1e-8, "maxiter": 1500})
        cands.append((r_g.fun, r_g.x))
    cands.sort(key=lambda pair: pair[0])
    # Polish top 6 seeds (including diverse basins) with Powell + L-BFGS-B + Nelder-Mead
    top_starts = [cands[0][1]]
    for _, x_c in cands[1:]:
        if len(top_starts) >= 6:
            break
        if all(np.linalg.norm(x_c[:8] - xt[:8]) > 0.3 for xt in top_starts):
            top_starts.append(x_c)
    for x0 in top_starts:
        r1 = optimize.minimize(obj, x0, method="Powell", options={"xtol": 1e-7, "ftol": 1e-7, "maxiter": 5000})
        r2 = optimize.minimize(obj, r1.x, method="L-BFGS-B", options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 2000})
        if r2.fun < best_val:
            best_val, best_x = r2.fun, r2.x
    for meth, opts in [
        ("Powell", {"xtol": 1e-8, "ftol": 1e-8, "maxiter": 6000}),
        ("Nelder-Mead", {"xatol": 1e-8, "fatol": 1e-8, "maxiter": 15000}),
        ("L-BFGS-B", {"ftol": 1e-14, "gtol": 1e-9, "maxiter": 2000}),
    ]:
        rp = optimize.minimize(obj, best_x, method=meth, options=opts)
        if rp.fun < best_val:
            best_val, best_x = rp.fun, rp.x
    val, t = _eval_chi2_global(best_x, Q1, Q2, Q3, Q4, **kwargs)
    elow_mode = kwargs.get("use_electron_lower", "none")
    # PADME_band replaces the PADME UL (0 additional observables); NA64_high & ATOMKI_tau add +1 observable
    n_obs = ((5 if kwargs.get("include_C12", True) else 4)
             + ((4 if kwargs.get("use_Kpip", True) else 3) if kwargs.get("use_kaons", True) else 0)
             + 8
             + (0 if kwargs.get("gm2_mode", "old_2501") == "none" else 1)
             + (1 if elow_mode in ("NA64_high", "ATOMKI_tau") else 0))
    mode = kwargs.get("mode", "full")
    use_kaons = kwargs.get("use_kaons", True)
    fix_gsA = kwargs.get("fix_gsA_zero", False)
    if mode == "pure_V":
        n_par = 5 - (0 if use_kaons else 1)
    elif mode == "pure_A":
        n_par = 5 - (1 if fix_gsA else 0)
    else:
        n_par = 8 - (1 if fix_gsA else 0) - (0 if use_kaons else 1)
    dof = n_obs - n_par
    pval = float(stats.chi2.sf(val, dof))
    zsig = float(stats.norm.isf(pval / 2.0)) if pval > 0 else np.inf
    return code, desc, val, dof, pval, zsig, t


def run_8d_global_fits(Q1, Q2, Q3, Q4):
    print("\n" + "=" * 78)
    print("SECTION 4: 8D GLOBAL CHI^2 (RATES ONLY, NO FASER) — TERM-BY-TERM BREAKDOWN")
    print("=" * 78)
    print("  GOF criterion (nominal dof = N_obs - N_par):")
    print("    p >= 0.05 (<2sig): viable | 2.7e-3 <= p < 0.05 (2-3sig): mild tension")
    print("    5.7e-7 <= p < 2.7e-3 (3-5sig): disfavored/tension | p < 5.7e-7 (>5sig): strongly excluded")

    scenarios = [
        ("B1", "Pure V, +12C, LO, old gm2", dict(mode="pure_V", include_C12=True, use_Kpip=True, gm2_mode="old_2501")),
        ("B2", "Pure A, +12C, LO, +Kpip, old gm2", dict(mode="pure_A", include_C12=True, use_Kpip=True, gm2_mode="old_2501")),
        ("B3", "8D +12C, LO, +Kpip, old 2501 gm2", dict(include_C12=True, use_Kpip=True, gm2_mode="old_2501")),
        ("B3*", "8D +12C, LO, +Kpip, 2504.14014 gm2", dict(include_C12=True, use_Kpip=True, gm2_mode="new_2504")),
        ("B4", "8D +12C, LO, NO Kpip, old 2501 gm2", dict(include_C12=True, use_Kpip=False, gm2_mode="old_2501")),
        ("B4*", "8D +12C, LO, NO Kpip, 2504.14014 gm2", dict(include_C12=True, use_Kpip=False, gm2_mode="new_2504")),
        ("B4b", "8D +12C, Kozaczuk, xi=0, NO Kpip", dict(include_C12=True, use_Kpip=False, spin_set="Kozaczuk", xi=0.0, gm2_mode="old_2501")),
        ("B4c", "8D +12C, Alexandrou ds=-0.061, NO Kpip", dict(include_C12=True, use_Kpip=False, spin_set="Alexandrou_full", gm2_mode="old_2501")),
        ("B5", "8D +12C, ±40%NLO, ±100%ME, 5xC, old gm2", dict(include_C12=True, use_Kpip=False, nlo_amp_err=0.4, he_ax_err=1.0, c12_ax_err=1.0, c12_rate_mult=5.0, gm2_mode="old_2501")),
        ("B5*", "8D +12C, ±40%NLO, ±100%ME, 5xC, 2504 gm2", dict(include_C12=True, use_Kpip=False, nlo_amp_err=0.4, he_ax_err=1.0, c12_ax_err=1.0, c12_rate_mult=5.0, gm2_mode="new_2504")),
        ("B6", "8D +12C, LO, NO gm2, NO Kpip", dict(include_C12=True, use_Kpip=False, gm2_mode="none")),
        ("B6K", "8D +12C, LO, NO gm2, +Kpip", dict(include_C12=True, use_Kpip=True, gm2_mode="none")),
        ("B6_0K", "8D +12C, LO, NO gm2, NO KAONS (diag)", dict(include_C12=True, use_Kpip=False, gm2_mode="none", use_kaons=False)),
        ("G1", "Fieg gsA=0, NO 12C, +Kpip, NA64, old gm2", dict(include_C12=False, use_Kpip=True, fix_gsA_zero=True, use_electron_lower="NA64_high", gm2_mode="old_2501")),
        ("G1*", "Fieg gsA=0, NO 12C, +Kpip, NA64, 2504gm2", dict(include_C12=False, use_Kpip=True, fix_gsA_zero=True, use_electron_lower="NA64_high", gm2_mode="new_2504")),
        ("G2", "Fieg gsA=0, NO 12C, NO Kpip, any ge", dict(include_C12=False, use_Kpip=False, fix_gsA_zero=True, gm2_mode="old_2501")),
        ("G2_0g", "Fieg gsA=0, NO 12C, NO Kpip, NO gm2", dict(include_C12=False, use_Kpip=False, fix_gsA_zero=True, gm2_mode="none")),
        ("G3", "Fieg gsA=0, NO 12C, ±40%NLO, NO Kpip", dict(include_C12=False, use_Kpip=False, fix_gsA_zero=True, nlo_amp_err=0.4, gm2_mode="old_2501")),
        ("G4", "Fieg gsA=0, NO 12C, +Kpip, PADME, oldgm2", dict(include_C12=False, use_Kpip=True, fix_gsA_zero=True, use_electron_lower="PADME_band", gm2_mode="old_2501")),
        ("G4*", "Fieg gsA=0, NO 12C, +Kpip, PADME, 2504gm2", dict(include_C12=False, use_Kpip=True, fix_gsA_zero=True, use_electron_lower="PADME_band", gm2_mode="new_2504")),
        ("B7", "8D gsA-tuned, NO 12C, +Kpip, NA64, old", dict(include_C12=False, use_Kpip=True, use_electron_lower="NA64_high", gm2_mode="old_2501")),
        ("B7*", "8D gsA-tuned, NO 12C, +Kpip, NA64, 2504", dict(include_C12=False, use_Kpip=True, use_electron_lower="NA64_high", gm2_mode="new_2504")),
        ("B8", "8D gsA-tuned, NO 12C, +Kpip, PADME, old", dict(include_C12=False, use_Kpip=True, use_electron_lower="PADME_band", gm2_mode="old_2501")),
        ("B8*", "8D gsA-tuned, NO 12C, +Kpip, PADME, 2504", dict(include_C12=False, use_Kpip=True, use_electron_lower="PADME_band", gm2_mode="new_2504")),
        ("B8_0g", "8D gsA-tuned, NO 12C, +Kpip, PADME, NOg", dict(include_C12=False, use_Kpip=True, use_electron_lower="PADME_band", gm2_mode="none")),
        ("B10", "8D gsA-tuned, NO 12C, NO Kpip, any ge", dict(include_C12=False, use_Kpip=False, gm2_mode="old_2501")),
        ("B12", "8D gsA-tuned, NO 12C, +Kpip, tau=4.9ps", dict(include_C12=False, use_Kpip=True, use_electron_lower="ATOMKI_tau", gm2_mode="old_2501")),
    ]
    # Physical-mass near-flat axial eigenvector of the 3-channel K->pipiX quadratic form (eigenvalue ~2.9e3 vs 10^8-10^10)
    S3_phys = Q1 / 6.6e-9 + Q2 / 1.89e-8 + Q3 / 2.18e-8
    evals_S3, evecs_S3 = np.linalg.eigh(S3_phys)
    ax_idx = min((i for i in range(6) if abs(evecs_S3[3, i]) > 0.3), key=lambda i: evals_S3[i])
    v_near = evecs_S3[:, ax_idx] / evecs_S3[3, ax_idx]
    # Remove gauge/baryon projection so guV=gdV=0 while keeping g_U3^V = gdV - gsV invariant
    v_near[2] = v_near[2] - v_near[1]
    v_near[0], v_near[1] = 0.0, 0.0

    tasks = [(c, d, kw, Q1, Q2, Q3, Q4, v_near) for c, d, kw in scenarios]
    res = {}
    with ProcessPoolExecutor(max_workers=4) as ex:
        for code, desc, val, dof, pval, zsig, t in ex.map(_fit_one_scenario, tasks):
            other = t["E158"] + t["APV"] + t["ana"] + t["nPb"]
            print(f"  {code:6s} ({desc:42s}): chi2={val:6.2f} dof={dof:2d} p={pval:.2e} ({zsig:4.2f}s) | "
                  f"Be18={t['Be18']:4.2f} Be17={t['Be17']:4.2f} He={t['He']:5.2f} C12={t['C12']:5.2f} | "
                  f"K={t['kaon']:5.2f} NA48={t['NA48']:4.2f} SIN={t['SIN']:5.2f} KLOE={t['KLOE']:4.2f} PAD={t['PADME']:4.2f} gm2={t['gm2']:5.2f} oth={other:4.2f} elow={t['elow']:5.2f} | "
                  f"R_C={t['R_C']:.2e} ge=({t['geV']:+.2e},{t['geA']:+.2e})")
            res[code] = (val, dof, pval, zsig, t)

    # Print highlighted B6 best-fit nuclear rates & term breakdown explicitly
    tB6 = res["B6"][4]
    print("\n  Highlighted Scenario B6 (8D +12C, LO, NO (g-2)_e, NO K+->pi+X):")
    print(f"    Best-fit rates: R_Be18={tB6['R_Be18']:.2e} (vs 5.5±1.0e-6: {(tB6['R_Be18']-5.5e-6)/1.0e-6:+.2f}sig), "
          f"R_He={tB6['R_He']:.3f} (vs 0.20±0.03: {(tB6['R_He']-0.20)/0.03:+.2f}sig), "
          f"R_C={tB6['R_C']:.2e} (vs 3.6±0.3e-6: {(tB6['R_C']-3.6e-6)/0.3e-6:+.2f}sig)")
    print(f"    Kaon terms    : KL00={tB6['KL00']:.2f} + Kpp0={tB6['Kpp0']:.2f} + KLpm={tB6['KLpm']:.2f} = {tB6['kaon']:.2f} (< 1)")
    print(f"    KLOE + PADME  : {tB6['KLOE']:.2f} + {tB6['PADME']:.2f} = {tB6['KLOE']+tB6['PADME']:.2f} ({100*(tB6['KLOE']+tB6['PADME'])/res['B6'][0]:.1f}% of chi2={res['B6'][0]:.2f}) at |g_e^V|={abs(tB6['geV']):.2e}")

    assert res["B1"][0] > 145.0
    assert res["B3"][0] > 75.0 and res["B3*"][0] > 100.0
    assert res["B4"][0] > 75.0 and res["B4*"][0] > 85.0
    assert res["B5"][0] > 55.0 and res["B5*"][0] > 58.0
    assert 22.5 < res["B6"][0] < 25.0 and tB6["kaon"] < 1.0 and (tB6["KLOE"] + tB6["PADME"]) > 14.0
    assert abs(tB6["R_Be18"] - 5.5e-6) < 1.0e-6 and abs(tB6["R_He"] - 0.20) < 0.03 and abs(tB6["R_C"] - 3.6e-6) < 0.3e-6
    assert res["B6_0K"][1] == 6 and res["G4"][1] == 10 and res["B8"][1] == 9 and res["B8_0g"][1] == 8
    assert res["G1"][0] > 30.0 and res["G2"][0] > 28.0 and res["G2_0g"][0] > 28.0
    assert res["B7"][0] < 9.0 and res["B7*"][0] < 9.0 and res["B7"][4]["R_C"] < 2e-7
    assert res["B8*"][0] > 29.0 and res["B8_0g"][0] < 10.5


# ==============================================================================
# SECTION 5: DEC 2026 LIFETIME vs FASER / NA64 / PADME / ORSAY CHECK
# ==============================================================================
def verify_lifetime_window():
    print("\n" + "=" * 78)
    print("SECTION 5: DEC 2026 ATOMKI LIFETIME vs FASER / NA64 / PADME / ORSAY")
    print("=" * 78)
    beta = np.sqrt(1.0 - 4.0 * M_E ** 2 / MX_FIT ** 2)
    cV = (MX_FIT / (12.0 * np.pi)) * (1.0 + 2.0 * M_E ** 2 / MX_FIT ** 2) * beta
    cA = (MX_FIT / (12.0 * np.pi)) * beta ** 3
    geV_4p9 = np.sqrt((HBAR_GEV_S / 4.9e-12) / cV)
    geA_4p9 = np.sqrt((HBAR_GEV_S / 4.9e-12) / cA)
    eps_4p9 = geV_4p9 / E_EM
    tau_NA64 = (HBAR_GEV_S / (cV * (2.1e-4) ** 2)) * 1e12
    tau_PADME = (HBAR_GEV_S / (cV * (5.1e-4) ** 2)) * 1e12
    tau_FASER_hi = (HBAR_GEV_S / (cV * (3.0e-4 * E_EM) ** 2)) * 1e12
    print(f"  At m_X = 16.88 MeV, tau = 4.9 ps => |g_e^V| = {geV_4p9:.3e} (eps_e = {eps_4p9:.3e}), |g_e^A| = {geA_4p9:.3e}")
    print(f"  Lifetime at NA64 high edge (2.1e-4) = {tau_NA64:.4f} ps ({4.9/tau_NA64:.0f}x shorter than 4.9 ps)")
    print(f"  Lifetime at PADME excess   (5.1e-4) = {tau_PADME:.4f} ps ({4.9/tau_PADME:.0f}x shorter than 4.9 ps)")
    print(f"  Lifetime at FASER high edge (eps=3e-4) = {tau_FASER_hi:.4f} ps; eps_e=5.72e-5 lies inside FASER [2e-8, 3e-4] and below Orsay 6.5e-5!")
    assert 2e-8 < eps_4p9 < 3e-4 and eps_4p9 < 6.5e-5


# ==============================================================================
# SECTION 6: COMPLETE CLOSURE OF BARDUCCI ET AL. (2501.05507) CP-EVEN SCALAR 0+
# ==============================================================================
def verify_scalar_0p_closure():
    print("\n" + "=" * 78)
    print("SECTION 6: COMPLETE CLOSURE OF BARDUCCI ET AL. (2501.05507) SCALAR 0+ LOOPHOLE")
    print("=" * 78)
    m_u, m_d, m_s = 2.16, 4.70, 93.5  # MeV, PDG 2024 MS-bar at 2 GeV
    m_pi0, m_pic = M_PI0 * 1e3, M_PIC * 1e3
    m_Kp, m_K0 = M_KC * 1e3, M_K0 * 1e3
    m_eta, m_etap = M_ETA * 1e3, M_ETAP * 1e3
    m_N = M_NUC * 1e3
    m_S = MX_FIT * 1e3
    Gam_eta_PDG = 1.31  # keV (PDG 2024: 1.31 +/- 0.05 keV)
    Gam_etap_PDG = 188.0  # keV (PDG 2024: 188 +/- 8 keV)

    # 6a. Exact RG-invariant Feynman-Hellmann matching
    dM_QCD = 2.52   # MeV (Borsanyi et al. 1406.4088 Table 1: 2.52(17)(24) MeV)
    dM_QED = -1.00  # MeV (Borsanyi et al. 1406.4088 Table 1: -1.00(07)(14) MeV)
    B0 = m_pi0 ** 2 / (m_u + m_d)
    B_diff = dM_QCD / (m_d - m_u)
    rg_ratio = (m_pi0 ** 2 / dM_QCD) * ((m_d - m_u) / (m_d + m_u))
    assert abs(B0 / B_diff - rg_ratio) < 1e-10
    print(f"  RG-invariant B_0/(B_u - B_d) = {rg_ratio:.2f} MeV (B_0={B0:.1f} MeV, B_u-B_d={B_diff:.4f})")

    # 6b. Exact 3x3 (pi^0, eta_8, eta_0) ChPT diagonalization (1812.05103 Sec. II)
    #     L_S = -S sum z_q qbar q + (alpha_s/(4 pi)) G_tilde S G^2
    #         = -S [ sum z_q qbar q + (2/9) G_tilde (Theta^mu_mu - sum m_q qbar q) ]
    v1 = np.array([0.5, 1.0 / (2.0 * np.sqrt(3.0)), 1.0 / np.sqrt(6.0)])
    v2 = np.array([-0.5, 1.0 / (2.0 * np.sqrt(3.0)), 1.0 / np.sqrt(6.0)])
    v3 = np.array([0.0, -1.0 / np.sqrt(3.0), 1.0 / np.sqrt(6.0)])
    assert np.allclose(2.0 * (np.outer(v1, v1) + np.outer(v2, v2) + np.outer(v3, v3)), np.eye(3))

    Bm_u = m_pi0 ** 2 * m_u / (m_u + m_d)
    Bm_d = m_pi0 ** 2 * m_d / (m_u + m_d)
    Bm_s = 0.5 * (m_Kp ** 2 + m_K0 ** 2 - m_pi0 ** 2)
    m0_sq = m_eta ** 2 + m_etap ** 2 - (m_Kp ** 2 + m_K0 ** 2)
    M2 = 4.0 * (Bm_u * np.outer(v1, v1) + Bm_d * np.outer(v2, v2) + Bm_s * np.outer(v3, v3)) + np.diag([0., 0., m0_sq])
    _, U_mix = np.linalg.eigh(M2)
    for j in range(3):
        if U_mix[j, j] < 0:
            U_mix[:, j] *= -1.0
    theta_deg = np.degrees(np.arctan2(-U_mix[2, 1], U_mix[1, 1]))
    eps_pi_eta = U_mix[0, 1]
    assert abs((U_mix.T @ U_mix)[0, 1]) < 1e-15
    assert abs((U_mix.T @ M2 @ U_mix)[0, 1]) < 1e-9

    u1, u2, u3 = U_mix.T @ v1, U_mix.T @ v2, U_mix.T @ v3
    c_zu, c_zd, c_zs = 4.0 * B0 * u1[0] * u1[1], 4.0 * B0 * u2[0] * u2[1], 4.0 * B0 * u3[0] * u3[1]
    c_Gt = +(2.0 / 9.0) * m0_sq * U_mix[2, 0] * U_mix[2, 1] * 1e-3  # MeV / GeV^-1
    c_zu_ep, c_zd_ep, c_zs_ep = 4.0 * B0 * u1[1] * u1[2], 4.0 * B0 * u2[1] * u2[2], 4.0 * B0 * u3[1] * u3[2]
    c_Gt_ep = +(2.0 / 9.0) * m0_sq * U_mix[2, 1] * U_mix[2, 2] * 1e-3

    lam_eta = np.sqrt((1.0 - (m_pi0 / m_eta) ** 2 - (m_S / m_eta) ** 2) ** 2 - 4.0 * (m_pi0 / m_eta) ** 2 * (m_S / m_eta) ** 2)
    pref_eta = lam_eta / (16.0 * np.pi * m_eta)
    lam_ep = np.sqrt((1.0 - (m_eta / m_etap) ** 2 - (m_S / m_etap) ** 2) ** 2 - 4.0 * (m_eta / m_etap) ** 2 * (m_S / m_etap) ** 2)
    pref_ep = lam_ep / (16.0 * np.pi * m_etap)

    wC, kC = 17.23, np.sqrt(17.23 ** 2 - m_S ** 2)
    zp_m_zn_cen = np.sqrt(3.6e-6 * 8.0 * np.pi * ALPHA / (kC / wC) ** 3)
    zp_m_zn_2sig = np.sqrt(3.0e-6 * 8.0 * np.pi * ALPHA / (kC / wC) ** 3)
    a_pure = 0.5 * (c_zu - c_zd) * (zp_m_zn_cen / B_diff)
    Gam_pure_keV = pref_eta * a_pure ** 2 * 1e3
    print(f"  3x3 mixing: theta = {theta_deg:.2f} deg, eps_{{pi eta}} = {eps_pi_eta:+.5f}")
    print(f"  a_{{S pi0 eta}} = {c_zu:+.2f} z_u {c_zd:+.2f} z_d {c_zs:+.2f} z_s {c_Gt:+.2f} (G_tilde/GeV^-1) [MeV]")
    print(f"  Pure (z_u - z_d) matching 12C(17.23) at m_S = 16.88 MeV: |z_p - z_n| = {zp_m_zn_cen:.4e}")
    print(f"    => Gamma(eta -> pi^0 S) = {Gam_pure_keV:.2f} keV = {Gam_pure_keV/Gam_eta_PDG:.2f}x PDG total width ({Gam_eta_PDG} keV)!")
    assert Gam_pure_keV > 9.5 * Gam_eta_PDG

    # 6c. Exact unbounded 4D global minimization over R^4 via Linear Programming (HiGHS)
    #     plus exact algebraic identity & nilpotent-jet check of K^+ -> pi^+ S
    B_sum = 2.0 * 45.0 / (m_u + m_d)
    B_s = 40.0 / m_s
    f_TG = 1.0 - (45.0 + 40.0) / m_N
    m_mu_MeV = M_MU * 1e3
    pref_SIN = m_pic ** 2 / (64.0 * np.pi ** 2 * m_mu_MeV ** 2 * (1.0 - m_mu_MeV ** 2 / m_pic ** 2) ** 2)
    rhs_SIN = 6.0e-10 / pref_SIN
    # Barducci et al. (2501.05507 App. C): 0.024 (zu+zd)^2 - 0.144 z_e (zu+zd) + 0.676 z_e^2 <= rhs_SIN
    z_sum_max_SIN = (1.44e-5 + np.sqrt((1.44e-5) ** 2 - 4.0 * 0.024 * (6.76e-9 - rhs_SIN))) / (2.0 * 0.024)  # |z_e| <= 1e-4
    z_sum_max_any_ze = np.sqrt(rhs_SIN / (0.024 - 0.144 ** 2 / (4.0 * 0.676)))  # arbitrary z_e in R (strictly PD quadratic)

    # Exact ChPT verification of LO quark K+ -> pi+ S amplitude (2*kap8*B0/(1-r_K) * [(1-r_K)zu + zd - r_K zs])
    # Checked TWO ways: (i) undiagonalized K+/pi+ pole sum from kap8 F^2 <(U_-+U_+) dU^dag dU>,
    #                   (ii) diagonalized Eq. (A.9) field-shift contact term in -(B0/2) S Tr[Z Phi^2].
    r_K = (m_pic / m_Kp) ** 2
    p_KpiS = np.sqrt((m_Kp ** 2 - (m_pic + m_S) ** 2) * (m_Kp ** 2 - (m_pic - m_S) ** 2)) / (2.0 * m_Kp)
    M_KpiS_u = 2.0 * abs(KAPPA8) * B0 / (1.0 - r_K)
    M_KpiS_max = np.sqrt(1.0e-5 * (GAM_KP * 1e3) * 8.0 * np.pi * m_Kp ** 2 / p_KpiS)
    z_test = np.array([0.37, -0.53, 0.21])
    Z_mat = np.diag(z_test)
    # (i) Undiagonalized pole sum: L_DS1 = kap8 * Tr[(U_-+U_+) dPhi dPhi] => c_{Kpi} = Tr[lam6 (T_{K+} T_{pi-} + T_{pi-} T_{K+})] = 2
    c_Kpi = float(np.trace((_U_MINUS + _U_PLUS) @ (_FIELD_MAT["Kp"] @ _FIELD_MAT["pim"] + _FIELD_MAT["pim"] @ _FIELD_MAT["Kp"])).real)
    iV_SKK = -1j * 0.5 * B0 * np.trace(Z_mat @ (_FIELD_MAT["Kp"] @ _FIELD_MAT["Km"] + _FIELD_MAT["Km"] @ _FIELD_MAT["Kp"]))
    iV_Spp = -1j * 0.5 * B0 * np.trace(Z_mat @ (_FIELD_MAT["pip"] @ _FIELD_MAT["pim"] + _FIELD_MAT["pim"] @ _FIELD_MAT["pip"]))
    iM_poles = (iV_SKK * (1j / (m_pic ** 2 - m_Kp ** 2)) * (1j * KAPPA8 * c_Kpi * m_pic ** 2)
                + (1j * KAPPA8 * c_Kpi * m_Kp ** 2) * (1j / (m_Kp ** 2 - m_pic ** 2)) * iV_Spp)
    # (ii) Diagonalized field-shift contact term (Eq. A.9: K+ -> K+ + 2 kap8 r_K/(1-r_K) pi+, pi+ -> pi+ - 2 kap8/(1-r_K) K+)
    Phi_K = _FIELD_MAT["Kp"] - (2.0 * KAPPA8 / (1.0 - r_K)) * _FIELD_MAT["pip"]
    Phi_pi = _FIELD_MAT["pim"] + (2.0 * KAPPA8 * r_K / (1.0 - r_K)) * _FIELD_MAT["Km"]
    M_diag = (-0.5 * B0 * np.trace(Z_mat @ (Phi_K @ Phi_pi + Phi_pi @ Phi_K))).real
    M_formula = (2.0 * KAPPA8 * B0 / (1.0 - r_K)) * ((1.0 - r_K) * z_test[0] + z_test[1] - r_K * z_test[2])
    assert abs((-1j * iM_poles).real / M_formula - 1.0) < 1e-14 and abs(M_diag / M_formula - 1.0) < 1e-14
    # Verify exact SM-Higgs-like quark-mass cancellation: for z_q proportional to m_q with B0(m_u+m_d)=m_{pi+}^2, B0(m_u+m_s)=m_{K+}^2
    assert abs((1.0 - r_K) * Bm_u + (m_pic ** 2 - Bm_u) - r_K * (m_Kp ** 2 - Bm_u)) / (m_Kp ** 2) < 1e-15

    # Exact linear vectors in 4D coupling space x = (z_u, z_d, z_s, G_tilde [GeV^-1])
    c_eta = np.array([c_zu, c_zd, c_zs, c_Gt])
    c_ep = np.array([c_zu_ep, c_zd_ep, c_zs_ep, c_Gt_ep])
    c_zpm = np.array([B_diff, -B_diff, 0.0, -(2.0 / 9.0) * dM_QED * 1e-3])
    c_zpp = np.array([B_sum, B_sum, 2.0 * B_s, (4.0 / 9.0) * m_N * f_TG * 1e-3])
    c_sum = np.array([1.0, 1.0, 0.0, 0.0])
    # Exact 4D algebraic identity: a_{S pi0 eta} = w0*(zp-zn) + w1*(zp+zn) + w2*(zu+zd) + w3*a_{S eta etap}
    w_id = np.linalg.solve(np.column_stack([c_zpm, c_zpp, c_sum, c_ep]), c_eta)
    assert np.allclose(w_id[0] * c_zpm + w_id[1] * c_zpp + w_id[2] * c_sum + w_id[3] * c_ep, c_eta, rtol=1e-13)
    a_ep_max = np.sqrt(Gam_etap_PDG / (pref_ep * 1e3))
    a_eta_1x = np.sqrt(Gam_eta_PDG / (pref_eta * 1e3))
    zsum_needed_1x = (w_id[0] * zp_m_zn_2sig - abs(w_id[1]) * 3.0e-3 - abs(w_id[3]) * a_ep_max - a_eta_1x) / abs(w_id[2])
    print(f"  Exact 4D identity: a_{{S pi0 eta}} = {w_id[0]:+.2f}(z_p-z_n) {w_id[1]:+.2f}(z_p+z_n) "
          f"{w_id[2]:+.2f}(z_u+z_d) {w_id[3]:+.5f} a_{{S eta eta'}} [MeV]")
    print(f"    => Evading Gamma(eta->pi0 S) > Gamma_tot(eta) without K+->pi+S requires |z_u+z_d| >= {zsum_needed_1x:.3f} "
          f"({zsum_needed_1x/z_sum_max_SIN:.0f}x SINDRUM)!")

    # LO K+->pi+S linear rows: quark-only (exact 2*kap8*B0) and quark + Leutwyler-Shifman Lambda_QCD^4 gluon scaling
    cK_q = M_KpiS_u * np.array([1.0 - r_K, 1.0, -r_K, 0.0])
    cK_Gt = (4.0 / 9.0) * abs(KAPPA8) * (m_Kp ** 2 + m_pic ** 2 - m_S ** 2) * 1e-3
    cK_qG = cK_q + np.array([0.0, 0.0, 0.0, cK_Gt])

    for name, cK_vec, zsum_lim, min_exp in [
        ("Exact R^4 LP: NO K+->pi+S (|z_e|<=1e-4)",            None,  z_sum_max_SIN,    9.0),
        ("Exact R^4 LP: NO K+->pi+S (arbitrary z_e in R)",     None,  z_sum_max_any_ze, 9.0),
        ("Exact R^4 LP: NO K+->pi+S (66x looser SINDRUM 0.1)", None,  0.10,             6.5),
        ("Exact R^4 LP: +K+->pi+S (LO quark-only, exact 2x)",  cK_q,  z_sum_max_SIN,    9.7),
        ("Exact R^4 LP: +K+->pi+S (LO quark + LS gluon)",      cK_qG, z_sum_max_SIN,   10.3),
    ]:
        A_ub = [-c_zpm, c_zpp, -c_zpp, c_sum, -c_sum, c_ep, -c_ep]
        b_ub = [-zp_m_zn_2sig, 3.0e-3, 3.0e-3, zsum_lim, zsum_lim, a_ep_max, a_ep_max]
        if cK_vec is not None:
            A_ub += [cK_vec, -cK_vec]
            b_ub += [M_KpiS_max, M_KpiS_max]
        lp = optimize.linprog(c_eta, A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * 4, method="highs")
        assert lp.success and lp.fun > 0.0
        Gam_min = pref_eta * (lp.fun ** 2) * 1e3
        zpm_v, zpp_v = float(c_zpm @ lp.x), float(c_zpp @ lp.x)
        zp_v, zn_v = 0.5 * (zpp_v + zpm_v), 0.5 * (zpp_v - zpm_v)
        nPb_v = abs(zn_v * ((126.0 / 208.0) * zn_v + (82.0 / 208.0) * zp_v))
        assert nPb_v <= 3.6e-5  # n-208Pb scattering automatically satisfied at LP vertex!
        print(f"  {name:52s}: min Gamma = {Gam_min:.3f} keV ({Gam_min/Gam_eta_PDG:.2f}x PDG) | n-Pb={nPb_v:.2e}")
        assert Gam_min > min_exp

    # 6d. Simultaneous extreme 2sig/3sig hadronic + experimental edge check
    ratio_ext = (m_pi0 ** 2 / 3.10) * ((1.0 - 0.52) / (1.0 + 0.52))
    kC_ext = np.sqrt(17.23 ** 2 - 16.85 ** 2)
    z_ext = np.sqrt(2.7e-6 * 8.0 * np.pi * ALPHA / (kC_ext / 17.23) ** 3)
    th_ext = np.radians(-10.0)
    a_ext = ratio_ext * (np.cos(th_ext) / np.sqrt(3.0) - np.sqrt(2.0 / 3.0) * np.sin(th_ext)) * z_ext
    lam_ext = np.sqrt((1.0 - (m_pi0 / m_eta) ** 2 - (16.85 / m_eta) ** 2) ** 2 - 4.0 * (m_pi0 / m_eta) ** 2 * (16.85 / m_eta) ** 2)
    Gam_ext_keV = (a_ext ** 2 / (16.0 * np.pi * m_eta)) * lam_ext * 1e3
    print(f"  Extreme simultaneous 2sig/3sig hadronic+exp edge: Gamma(eta->pi0 S) = {Gam_ext_keV:.2f} keV ({Gam_ext_keV/Gam_eta_PDG:.2f}x total width)")
    assert Gam_ext_keV > 2.4 * Gam_eta_PDG


if __name__ == "__main__":
    verify_amplitudes_ward_and_gbet()
    Q1_17, Q2_17, Q3_17, Q4_17 = verify_dalitz_and_rank()
    Q1, Q2, Q3, Q4 = verify_qcqp_and_batra(Q1_17, Q2_17, Q3_17, Q4_17)
    run_8d_global_fits(Q1, Q2, Q3, Q4)
    verify_lifetime_window()
    verify_scalar_0p_closure()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS AND ASSERTIONS PASSED in {time.time() - T0:.1f} s (exit 0).")
    print("=" * 78)
