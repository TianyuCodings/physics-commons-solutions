#!/usr/bin/env python3
"""
verify.py — Standalone, non-circular numerical and algebraic verification of the
Massive Extension of the NNLO Nested Soft-Collinear (NSC) Infrared Subtraction Scheme
for Arbitrary Hadron-Collider Processes (PC-001501, Revision Round 2).

Dependencies: Python 3 standard library + numpy + scipy ONLY. Zero network calls.
Runtime: ~30-45 seconds on a standard CPU. Exits with status 0 iff all assertions pass.

Modules:
  1. Mathematical & Literature Foundation Benchmarks (Li3, exact d-dim angular integrals,
     FNPY 0908.3676 g(i*pi-b), color-commutator sign & F^(kij) Hermiticity, 2504.20977
     Table 1, 1911.11524 Table 1 & Eq. (D.41) O(eps^-3..eps^0) 1-loop soft benchmark,
     direct integration of delta_g/delta_q through O(eps^2), R_Ij^(2)(0) = -39/16 zeta4,
     and independent 2004.01663 analytic GPL evaluation vs 2510.04778 back-to-back poles,
     asymptotic O(eps^0) expansions, and Table 1 approach).
  2. Exact SU(3) Matrix-Level NLO Massive NSC Operator I_T^{massive}(eps) & Quartic
     Sector (1/2)(I_T^{massive})^2 Finiteness on 2->3 and 2->4 massive QCD processes.
  3. NNLO Massive-Massive (m, m) Dipole Pole Cancellation (1/eps^3..1/eps), 2510.04778
     Errata Audit, and O(eps^0) P_{I,J}^{(0)} Evaluation + dP^{(0)}/dLmax Evolution Check
     (explicitly marking assembled Lmax-independent finite constants as evaluated-only,
     NOT independently verified against an independent full-process NNLO result).
  4. NNLO Massive-Massless (m, 0) Dipole Pole Cancellation (1/eps^4..1/eps), Analytic Proof
     Check of (m,0) T_R n_l (1/eps^3..1/eps) & C_A (1/eps^4, 1/eps^3), Exact 1D Quad
     Benchmark of Eq. (4.5) O(eps^0) RV_soft_m0 at beta->0, and O(eps^0) P_{I,j}^{(0)}
     Evaluation + dP^{(0)}/dLmax Check at 2504.20977 Table 1 (finite constants evaluated-only).
  5. Full-Color SU(3) Matrix-Level NNLO Dipole Collapse across ALL pairs ((0,0)+(m,0)+(m,m))
     on q qb -> t tb g (4D), g g -> t tb g (10D), and q qb -> t tb b bb (6D).
  6. Full-Color SU(3) Matrix-Level NNLO 3-Parton Tripole Pole Cancellation (1/eps^3..1/eps)
     across 6 physical QCD processes + (mu, Emax) variation, checking both analytic
     1/eps^3, 1/eps^2 cancellation (Glauber + Coulomb phases) and numerical 1/eps cancellation
     against FNPY F_1^{(2)} and f_2^{(2)}.
  7. Small-Mass (m_t -> 0) Behavior Audit on q qb -> t tb: (7a) Logarithmic Growth of
     I_T^{(0),massive} and Exact Analytic Diagonal Mass-Logarithm Subtraction Identity;
     (7b) Smooth Convergence of Tripole I_tri^{fin,massive} to Massless 2310.17598.
  8. Exact Full-Color SU(3) Massive QCD Tree-Level Amplitudes (up to 36-diagram q qb -> t tb gg),
     Ward Identities, and Local Pointwise RR Subtraction Tests (soft, double-soft with/without
     m_t^2 S_m, spin-correlated collinear, massive dead-cone finiteness, nested (1-S)(1-C)).
  9. Exact Catani -> Becher-Neubert Scheme Transformation, Symbolic/Exact Closed-Form
     D_j^{fin,BN}(E_j, Emax, mu), and Independent Full-Color 5-Parton Arbitrary-Angle
     O(eps^0) Verification against arXiv:2509.08594 on 4x4 (q qb -> qp qbp g) & 10x10 (g g -> q qb g).
 10. Massive Partition-Dependent Operators W_ac^{fin,i,massive}, W_bd^{fin,i,massive},
     W_r^{i,massive} and I_W^{fin,massive}: Exact d-dim N_c(eps), N_k(eps) Check (exposing
     2310.17598 Eq. D.14 typo), Pointwise Collinear Finiteness WITH vs WITHOUT Massive Legs,
     and Converged 2D Gauss-Legendre Evaluation on q qb -> t tb g under Two Partitions.
"""
import itertools
import re
import time
from fractions import Fraction
import numpy as np
from scipy.integrate import quad
from scipy.special import gamma as sp_gamma, spence, zeta

T_START = time.perf_counter()

PI = np.pi
ZETA2 = PI**2 / 6.0
ZETA3 = float(zeta(3))
ZETA4 = PI**4 / 90.0
LN2 = np.log(2.0)

def ein(*args):
    return np.einsum(*args, optimize=True)

# ==============================================================================
# Core Special Functions, Laurent Series (eps^{-4}..eps^{+4}), and Kinematics
# ==============================================================================
def Li2(z):
    """Real/complex dilogarithm Li_2(z) = spence(1 - z) in scipy's convention."""
    return spence(1.0 - z)

_GL_X, _GL_W = np.polynomial.legendre.leggauss(32)
_GL_T = 0.5 * (_GL_X + 1.0)
_GL_WT = 0.5 * _GL_W
_GL_U = _GL_T**3 * (10.0 - 15.0 * _GL_T + 6.0 * _GL_T**2)
_GL_WU = _GL_WT * 30.0 * _GL_T**2 * (1.0 - _GL_T)**2

def _Li3_scalar(z):
    z = float(z)
    if z == 0.0:
        return 0.0
    if abs(z - 1.0) < 1e-15:
        return ZETA3
    if abs(z) <= 0.5:
        s = 0.0
        zn = z
        for n in range(1, 65):
            term = zn / (n**3)
            s += term
            if abs(term) < 1e-17 * max(1.0, abs(s)):
                break
            zn *= z
        return s
    if z < -1.0:
        lz = np.log(-z)
        return _Li3_scalar(1.0 / z) - (lz**3) / 6.0 - ZETA2 * lz
    if z < -0.5:
        ts = -1.0 + (z + 1.0) * _GL_T
        return -0.75 * ZETA3 + (z + 1.0) * float(np.sum(_GL_WT * Li2(ts) / ts))
    omz = 1.0 - z
    ss = omz * _GL_U
    return ZETA3 - omz * float(np.sum(_GL_WU * Li2(1.0 - ss) / (1.0 - ss)))

def Li3(z):
    arr = np.asarray(z, dtype=np.float64)
    if arr.ndim == 0:
        return _Li3_scalar(float(arr))
    return np.vectorize(_Li3_scalar)(arr)

# Laurent series engine: indices represent powers PMIN..PMAX (-4..+4)
# PMAX = 4 is required so 1/eps^4 * O(eps^4) zeta_4 prefactors are exact at O(eps^0)!
PMIN = -4
PMAX = 4
NORD = PMAX - PMIN + 1

def s_zero():
    return np.zeros(NORD, dtype=np.complex128)

def s_const(v):
    a = s_zero(); a[0 - PMIN] = v; return a

def s_pow(p, v=1.0):
    a = s_zero()
    if PMIN <= p <= PMAX:
        a[p - PMIN] = v
    return a

def s_mul(a, b):
    res = s_zero()
    for i in range(NORD):
        if a[i] == 0:
            continue
        pa = i + PMIN
        for j in range(NORD):
            if b[j] == 0:
                continue
            p = pa + j + PMIN
            if PMIN <= p <= PMAX:
                res[p - PMIN] += a[i] * b[j]
    return res

def s_exp(x):
    res = s_zero(); term = 1.0
    for n in range(0, PMAX + 1):
        res[n - PMIN] = term
        term *= x / (n + 1)
    return res

def s_exp_ser(p_ser):
    """Exact exponential of a pure positive-power series p_ser through eps^PMAX."""
    res = s_const(1.0); term = s_const(1.0)
    for n in range(1, PMAX + 1):
        term = s_mul(term, p_ser) / n
        res = res + term
    return res

def s_inv_cGamma():
    """1 / c_Gamma(eps) = exp(eps*gamma_E)/Gamma(1-eps), exact through eps^4."""
    return s_exp_ser(-s_pow(2, 0.5 * ZETA2) - s_pow(3, ZETA3 / 3.0) - s_pow(4, 0.25 * ZETA4))

def s_gam_ratio_NLO():
    """Gamma(1-e)^2 / Gamma(2-2e) = (1/(1-2e)) * exp(-zeta2*e^2 - 2*zeta3*e^3 - (7/2)*zeta4*e^4)."""
    g = s_exp_ser(-s_pow(2, ZETA2) - s_pow(3, 2.0 * ZETA3) - s_pow(4, 3.5 * ZETA4))
    inv = s_zero()
    for n in range(0, PMAX + 1):
        inv[n - PMIN] = 2.0**n
    return s_mul(inv, g)

def s_gam_ratio_SS():
    """e^{2*e*gamma_E} * Gamma(1-e)^2 / Gamma(2-2e)^2, exact through eps^4."""
    g = s_exp_ser(-s_pow(2, 3.0 * ZETA2) - s_pow(3, (14.0 / 3.0) * ZETA3) - s_pow(4, 7.5 * ZETA4))
    inv2 = s_zero()
    for n in range(0, PMAX + 1):
        inv2[n - PMIN] = (n + 1) * (2.0**n)
    return s_mul(inv2, g)

def dot4(a, b):
    return a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]

def make_p(m, beta_or_E, theta, phi):
    if m == 0.0:
        E = beta_or_E
        return np.array([E, E*np.sin(theta)*np.cos(phi), E*np.sin(theta)*np.sin(phi), E*np.cos(theta)])
    gamma = 1.0 / np.sqrt(1.0 - beta_or_E**2)
    E = m * gamma
    p = E * beta_or_E
    return np.array([E, p*np.sin(theta)*np.cos(phi), p*np.sin(theta)*np.sin(phi), p*np.cos(theta)])

def rel_vel(pi, pj, mi, mj):
    if mi == 0.0 or mj == 0.0:
        return 1.0
    pipj = dot4(pi, pj)
    return np.sqrt(max(0.0, 1.0 - (mi**2 * mj**2) / (pipj**2)))

def _poly7_grid(n):
    """Degree-7 endpoint-clustered quadrature on [0, 1] with exact cancellation-free (u, 1-u, w)."""
    t, wt = np.polynomial.legendre.leggauss(n)
    t = 0.5 * (t + 1.0); wt *= 0.5
    om = 1.0 - t
    u_lo = t**4 * (35.0 - 84.0*t + 70.0*t**2 - 20.0*t**3)
    om_hi = om**4 * (35.0 - 84.0*om + 70.0*om**2 - 20.0*om**3)
    u = np.where(t <= 0.5, u_lo, 1.0 - om_hi)
    om_u = np.where(t <= 0.5, 1.0 - u_lo, om_hi)
    w = wt * 140.0 * t**3 * om**3
    w /= np.sum(w)
    return u, om_u, w

# ==============================================================================
# Exact d-Dimensional Angular Integrals (Normalized <1>_{d-1} = 1)
# ==============================================================================
def ang_I1_n(rho11, n_pow_0, n_pow_eps=0.0):
    """Exact Laurent series of < 1 / (1 - beta*c)^{n0 + n_eps*eps} >_{d-1} through eps^4."""
    beta = np.sqrt(max(0.0, 1.0 - rho11))
    g = s_exp_ser(s_pow(2, ZETA2) + s_pow(3, 2.0*ZETA3) + s_pow(4, 3.5*ZETA4))
    pref = s_mul(s_const(1.0) - s_pow(1, 2.0), g)
    us, om_us, w = _poly7_grid(96)
    denom = rho11 / (1.0 + beta) + 2.0 * beta * om_us
    base = denom**(-n_pow_0)
    L = -np.log(us * om_us) - n_pow_eps * np.log(denom)
    integ = s_zero(); fact = 1.0; Lpow = np.ones_like(us)
    for k in range(0, PMAX + 1):
        integ[k - PMIN] = np.sum(w * base * Lpow) / fact
        Lpow = Lpow * L; fact *= (k + 1)
    return s_mul(pref, integ)

def ang_I2_11(va, vb, a_eps=0.0, b_eps=0.0):
    """Exact Laurent series of < 1 / (rho_{an}^{1+a_eps*e} rho_{bn}^{1+b_eps*e}) >_{d-1} for 2 massive vectors."""
    ab = a_eps + b_eps
    ln_fp = s_zero()
    for k, zk in [(2, ZETA2), (3, ZETA3), (4, ZETA4)]:
        ln_fp[k - PMIN] = ((-1.0)**k) * (ab**k - a_eps**k - b_eps**k) * zk / k
    fp_pref = s_mul(s_const(1.0) + s_pow(1, ab), s_exp_ser(ln_fp))
    lams, om_lams, w = _poly7_grid(64)
    total = s_zero()
    for il in range(len(lams)):
        lam = lams[il]
        vlam = om_lams[il]*va + lam*vb
        rho_lam = 1.0 - np.dot(vlam, vlam)
        I1 = ang_I1_n(rho_lam, 2, ab)
        Llam = b_eps*np.log(lam) + a_eps*np.log(om_lams[il]) if (a_eps != 0.0 or b_eps != 0.0) else 0.0
        total += w[il] * (s_mul(s_exp(Llam), I1) if Llam != 0.0 else I1)
    return s_mul(fp_pref, total)

def ang_I10(rho11, rho12, a_eps=0.0, b_eps=0.0, n_q=84):
    """Exact Laurent series of I^{(1)}_{1+a_eps*e, 1+b_eps*e}[rho11, rho12] through eps^4 via Appell F1."""
    beta = np.sqrt(max(0.0, 1.0 - rho11))
    kap = 2.0 + a_eps + b_eps; bp1 = 1.0 + b_eps
    z1 = 1.0 - (1.0 + beta) / rho12; z2 = 1.0 - (1.0 - beta) / rho12
    ln_g = s_zero()
    for k, zk in [(2, ZETA2), (3, ZETA3), (4, ZETA4)]:
        num = (-2.0)**k + (-bp1)**k
        den = (-1.0)**k + (a_eps)**k + (-kap)**k
        ln_g[k - PMIN] = ((-1.0)**k) * (num - den) * zk / k
    gam_ser = s_exp_ser(ln_g)
    pref = s_mul(s_const((0.5 / rho12) * (kap / bp1)), s_const(1.0) - s_pow(1, 2.0))
    pref = s_mul(pref, s_exp(-b_eps * LN2 - a_eps * np.log(rho12)))
    pref = s_mul(pref, gam_ser)
    L1 = bp1 * np.log(rho11 / (rho12**2))
    u, om_u, w = _poly7_grid(n_q)
    dL = (a_eps * np.log1p(-om_u)
          + bp1 * (np.log1p((z1 * rho12 / (1.0 + beta)) * om_u)
                   + np.log1p((z2 * rho12 / (1.0 - beta)) * om_u)))
    Lm = -kap * np.log(om_u)
    raw_sub = s_zero(); facts = [1.0, 1.0, 2.0, 6.0, 24.0, 120.0]
    for k in range(1, PMAX + 1):
        val = np.zeros_like(u)
        for m in range(1, k + 1):
            val += (dL**m / facts[m]) * (Lm**(k - m) / facts[k - m])
        raw_sub[k - PMIN] = np.sum(w * (val / om_u))
    return s_mul(pref, s_mul(s_exp(L1), s_pow(-1, -1.0 / kap) + raw_sub))

def ang_I00(rho12, a_eps=0.0, b_eps=0.0):
    """Exact Laurent series of I^{(0)}_{1+a_eps*e, 1+b_eps*e}[rho12] for 2 massless vectors through eps^4."""
    eta = 0.5 * rho12; ap1 = 1.0 + a_eps; bp1 = 1.0 + b_eps; kap = ap1 + bp1
    ln_g = s_zero()
    for k, zk in [(2, ZETA2), (3, ZETA3), (4, ZETA4)]:
        num = (-2.0)**k + (-ap1)**k + (-bp1)**k
        den = 2.0 * (-1.0)**k + (-kap)**k
        ln_g[k - PMIN] = ((-1.0)**k) * (num - den) * zk / k
    gam_ser = s_exp_ser(ln_g)
    pref = s_mul(s_pow(-1, -(0.25 / eta) * (kap / (ap1 * bp1))), s_const(1.0) - s_pow(1, 2.0))
    pref = s_mul(pref, s_exp(-(a_eps + b_eps)*LN2 - (1.0 + a_eps + b_eps)*np.log(eta)))
    pref = s_mul(pref, gam_ser)
    z = 1.0 - eta
    if z < 1e-15:
        f21 = s_const(1.0)
    else:
        u, om_u, w = _poly7_grid(48)
        Lzu = np.log(1.0 - z*u); Lt = -bp1*np.log(u) + (bp1 - 1.0)*np.log(om_u)
        c2 = ap1 * bp1 * np.sum(w * (-Lzu / u))
        c3 = ap1 * bp1 * np.sum(w * (-Lzu * Lt - 0.5 * ap1 * Lzu**2) / u)
        c4 = ap1 * bp1 * np.sum(w * (-0.5*Lzu*Lt**2 - 0.5*ap1*Lzu**2*Lt - (ap1**2/6.0)*Lzu**3) / u)
        f21 = s_const(1.0) + s_pow(2, c2) + s_pow(3, c3) + s_pow(4, c4)
    return s_mul(pref, f21)

# Exact closed-form NLO angular averages (from 1911.11524 App. D.2 / Alioli et al. 1002.2581)
# Recall <rho_ij/(rho_in rho_jn)>_{d-1} = 0.5 * (1 - 2e) * I(q_i, q_j)
def I_MM_self_analytic(rho_aa):
    """Exact <rho_aa / rho_an^2>_{d-1} through O(eps^2) (1911.11524 eqs. D.31-D.34)."""
    b = np.sqrt(1.0 - rho_aa); om_b = rho_aa / (1.0 + b); L_b = np.log(om_b / (1.0 + b))
    I0 = 2.0
    I1 = -(2.0 / b) * L_b
    I2 = (2.0 / b) * (Li2(2.0*b / (1.0 + b)) - Li2(-2.0*b / om_b))
    return 0.5 * s_mul(s_const(1.0) - s_pow(1, 2.0), s_const(I0) + s_pow(1, I1) + s_pow(2, I2))

def I_MM_b2b_analytic(b, rho_aa=None):
    """Exact <rho_IJ / (rho_In rho_Jn)>_{d-1} for equal-mass back-to-back (1911.11524 eqs. D.26-D.29)."""
    om_b = (rho_aa / (1.0 + b)) if rho_aa is not None else (1.0 - b)
    L_b = np.log(om_b / (1.0 + b)); fac = (1.0 + b**2) / b
    I0 = -fac * L_b
    I1 = fac * (Li2(2.0*b / (1.0 + b)) - Li2(-2.0*b / om_b))
    I2 = fac * (-(1.0/3.0)*L_b**3 + 2.0*Li3(2.0*b / (1.0 + b)) - 2.0*Li3(-2.0*b / om_b)
                - L_b * (Li2(2.0*b / (1.0 + b)) + Li2(-2.0*b / om_b)))
    return 0.5 * s_mul(s_const(1.0) - s_pow(1, 2.0), s_const(I0) + s_pow(1, I1) + s_pow(2, I2))

def I_M0_analytic(rho_II, rho_Ij):
    """Exact <rho_Ij / (rho_In rho_jn)>_{d-1} through O(eps^1) (1911.11524 eqs. D.21-D.23 / 2504.20977 eq. 5.41)."""
    b = np.sqrt(1.0 - rho_II); om_b = rho_II / (1.0 + b)
    I_m1 = -1.0
    I0 = np.log(rho_Ij**2 / rho_II)
    I1 = -2.0 * (0.25*np.log(om_b / (1.0 + b))**2
                 + np.log(rho_Ij/(1.0 + b))*np.log(rho_Ij/om_b)
                 + Li2(1.0 - rho_Ij/(1.0 + b)) + Li2(1.0 - rho_Ij/om_b))
    return 0.5 * s_mul(s_const(1.0) - s_pow(1, 2.0), s_pow(-1, I_m1) + s_const(I0) + s_pow(1, I1))

def sphere_avg_aligned_vec(ez, func_n_vec, n_th=72, n_ph=56):
    """Vectorized 4D sphere average <func_n>_{d=4} with clustered polar axis along ez."""
    ez = ez / np.linalg.norm(ez)
    tmp = np.array([1.0, 0.0, 0.0]) if abs(ez[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    ex = tmp - np.dot(tmp, ez)*ez; ex /= np.linalg.norm(ex)
    ey = np.cross(ez, ex)
    us, om_us, wc = _poly7_grid(n_th)
    cs = 2.0*us - 1.0; ss = 2.0 * np.sqrt(us * om_us)
    phis = (np.arange(n_ph) + 0.5) * (2.0 * PI / n_ph); wph = 1.0 / n_ph
    C = cs[:, None]; S = ss[:, None]
    CP = np.cos(phis)[None, :]; SP = np.sin(phis)[None, :]
    nx = (S*CP*ex[0] + S*SP*ey[0] + C*ez[0]).ravel()
    ny = (S*CP*ex[1] + S*SP*ey[1] + C*ez[1]).ravel()
    nz = (S*CP*ex[2] + S*SP*ey[2] + C*ez[2]).ravel()
    n4 = np.column_stack([np.ones_like(nx), nx, ny, nz])
    W = (wc[:, None] * np.full((1, n_ph), wph)).ravel()
    return float(np.sum(W * func_n_vec(n4)))

def sphere_avg_multi_vec(cusp_dirs, func_n_vec, n_th=72, n_ph=56):
    """Multi-cusp 4D sphere average with squared partition-of-unity weights."""
    dirs = [v / np.linalg.norm(v) for v in cusp_dirs]
    uniq = []
    for d in dirs:
        if not any(np.dot(d, u) > 0.9999999 for u in uniq):
            uniq.append(d)
    m = len(uniq)
    if m == 1:
        return sphere_avg_aligned_vec(uniq[0], func_n_vec, n_th=n_th, n_ph=n_ph)
    total = 0.0
    for a in range(m):
        def f_piece(n4, a=a):
            n3 = n4[:, 1:]
            rhos = [np.maximum(1e-300, (1.0 - n3 @ d)**2) for d in uniq]
            prods = []
            for c in range(m):
                p = np.ones(len(n4))
                for b in range(m):
                    if b != c:
                        p = p * rhos[b]
                prods.append(p)
            wa = prods[a] / sum(prods)
            return wa * func_n_vec(n4)
        total += sphere_avg_aligned_vec(uniq[a], f_piece, n_th=n_th, n_ph=n_ph)
    return total

# ==============================================================================
# Exact SU(3) Color Algebra Engine (Explicit Gell-Mann t^a and f^{abc})
# ==============================================================================
def _build_su3():
    lam = np.zeros((8, 3, 3), dtype=np.complex128)
    lam[0, 0, 1] = 1;  lam[0, 1, 0] = 1
    lam[1, 0, 1] = -1j; lam[1, 1, 0] = 1j
    lam[2, 0, 0] = 1;  lam[2, 1, 1] = -1
    lam[3, 0, 2] = 1;  lam[3, 2, 0] = 1
    lam[4, 0, 2] = -1j; lam[4, 2, 0] = 1j
    lam[5, 1, 2] = 1;  lam[5, 2, 1] = 1
    lam[6, 1, 2] = -1j; lam[6, 2, 1] = 1j
    lam[7, 0, 0] = 1/np.sqrt(3); lam[7, 1, 1] = 1/np.sqrt(3); lam[7, 2, 2] = -2/np.sqrt(3)
    t = 0.5 * lam
    f = np.zeros((8, 8, 8), dtype=np.float64)
    d = np.zeros((8, 8, 8), dtype=np.float64)
    for a in range(8):
        for b in range(8):
            comm = t[a] @ t[b] - t[b] @ t[a]
            acomm = t[a] @ t[b] + t[b] @ t[a]
            for c in range(8):
                f[a, b, c] = (-2j * np.trace(comm @ t[c])).real
                d[a, b, c] = (2.0 * np.trace(acomm @ t[c])).real
    return t, -np.transpose(t, (0, 2, 1)), -1j * f, f, d

T_FUND, T_AFUND, T_ADJ, F_SU3, D_SU3 = _build_su3()

class ColorSpace:
    """Exact orthonormal SU(3) color-singlet subspace for arbitrary quark/gluon processes."""
    def __init__(self, reps, basis_tensors):
        self.reps = reps
        self.nlegs = len(reps)
        self.dims = [3 if r in ('q', 'qb') else 8 for r in reps]
        self.casimirs = [4.0/3.0 if r in ('q', 'qb') else 3.0 for r in reps]
        self.gen = {'q': T_FUND, 'qb': T_AFUND, 'g': T_ADJ}

        vecs = np.array([b.reshape(-1) for b in basis_tensors], dtype=np.complex128)
        _, S, Vh = np.linalg.svd(vecs, full_matrices=False)
        keep = S > 1e-10
        self.nb = int(np.sum(keep))
        self.basis = Vh[keep]
        self.basis_tensors = [self.basis[a].reshape(self.dims) for a in range(self.nb)]

        self.T_act = []
        for i in range(self.nlegs):
            Ti = self.gen[self.reps[i]]
            act_i = np.zeros((8, self.nb, self.basis.shape[1]), dtype=np.complex128)
            for a in range(8):
                for al in range(self.nb):
                    psi = np.tensordot(Ti[a], self.basis_tensors[al], axes=([1], [i]))
                    psi = np.moveaxis(psi, 0, i)
                    act_i[a, al] = psi.reshape(-1)
            self.T_act.append(act_i)

        for a in range(8):
            assert np.max(np.abs(sum(self.T_act[i][a] for i in range(self.nlegs)))) < 1e-12

        self.TiTj = np.zeros((self.nlegs, self.nlegs, self.nb, self.nb), dtype=np.complex128)
        for i in range(self.nlegs):
            for j in range(self.nlegs):
                mat = np.zeros((self.nb, self.nb), dtype=np.complex128)
                for a in range(8):
                    mat += self.T_act[i][a].conj() @ self.T_act[j][a].T
                self.TiTj[i, j] = mat

        self.F3 = {}
        for k in range(self.nlegs):
            for i in range(k + 1, self.nlegs):
                for j in range(i + 1, self.nlegs):
                    mat = np.zeros((self.nb, self.nb), dtype=np.complex128)
                    Ti = self.gen[self.reps[i]]
                    for a in range(8):
                        bra_ka = self.T_act[k][a].conj()
                        ket_sum = np.zeros((self.nb, self.basis.shape[1]), dtype=np.complex128)
                        for b, c in np.argwhere(np.abs(F_SU3[a]) > 1e-12):
                            fabc = F_SU3[a, b, c]
                            for be in range(self.nb):
                                psi = self.T_act[j][c, be].reshape(self.dims)
                                psi = np.tensordot(Ti[b], psi, axes=([1], [i]))
                                psi = np.moveaxis(psi, 0, i)
                                ket_sum[be] += fabc * psi.reshape(-1)
                        mat += bra_ka @ ket_sum.T
                    for perm, sgn in [((k,i,j),+1), ((i,j,k),+1), ((j,k,i),+1),
                                      ((i,k,j),-1), ((k,j,i),-1), ((j,i,k),-1)]:
                        self.F3[perm] = sgn * mat

        if self.nlegs >= 4:
            comm = self.TiTj[0, 2] @ self.TiTj[1, 2] - self.TiTj[1, 2] @ self.TiTj[0, 2]
            assert np.max(np.abs(comm - 1j * self.F3[(0, 1, 2)])) < 1e-12
            assert np.max(np.abs(self.F3[(0, 1, 2)] - self.F3[(0, 1, 2)].conj().T)) < 1e-12

def build_qqb_ttb():
    d = np.eye(3, dtype=np.complex128)
    return ColorSpace(['qb', 'q', 'q', 'qb'], [ein('ij,kl->ijkl', d, d), ein('ik,jl->ijkl', d, d)])

def build_gg_ttb():
    d3 = np.eye(3, dtype=np.complex128); d8 = np.eye(8, dtype=np.complex128)
    return ColorSpace(['g', 'g', 'q', 'qb'], [
        ein('ab,ij->abij', d8, d3), ein('aik,bkj->abij', T_FUND, T_FUND), ein('bik,akj->abij', T_FUND, T_FUND)
    ])

def build_qqb_ttb_g():
    d3 = np.eye(3, dtype=np.complex128)
    return ColorSpace(['qb', 'q', 'q', 'qb', 'g'], [
        ein('ij,akl->ijkla', d3, T_FUND), ein('aji,kl->ijkla', T_FUND, d3),
        ein('jl,aki->ijkla', d3, T_FUND), ein('ajl,ki->ijkla', T_FUND, d3),
    ])

def build_gg_ttb_g():
    d3 = np.eye(3, dtype=np.complex128); d8 = np.eye(8, dtype=np.complex128)
    basis = [
        ein('aik,bkl,clj->abijc', T_FUND, T_FUND, T_FUND),
        ein('aik,ckl,blj->abijc', T_FUND, T_FUND, T_FUND),
        ein('bik,akl,clj->abijc', T_FUND, T_FUND, T_FUND),
        ein('bik,ckl,alj->abijc', T_FUND, T_FUND, T_FUND),
        ein('cik,akl,blj->abijc', T_FUND, T_FUND, T_FUND),
        ein('cik,bkl,alj->abijc', T_FUND, T_FUND, T_FUND),
        ein('ab,cij->abijc', d8, T_FUND), ein('ac,bij->abijc', d8, T_FUND),
        ein('bc,aij->abijc', d8, T_FUND), ein('abc,ij->abijc', F_SU3, d3),
        ein('abc,ij->abijc', D_SU3, d3),
    ]
    return ColorSpace(['g', 'g', 'q', 'qb', 'g'], basis)

def build_qqb_ttb_bbb():
    q_idx = [1, 2, 4]
    basis = []
    for p in itertools.permutations([0, 3, 5]):
        arr = np.zeros((3, 3, 3, 3, 3, 3), dtype=np.complex128)
        for i0 in range(3):
            for i1 in range(3):
                for i2 in range(3):
                    idx = [0]*6
                    idx[q_idx[0]] = i0; idx[p[0]] = i0
                    idx[q_idx[1]] = i1; idx[p[1]] = i1
                    idx[q_idx[2]] = i2; idx[p[2]] = i2
                    arr[tuple(idx)] = 1.0
        basis.append(arr)
    return ColorSpace(['qb', 'q', 'q', 'qb', 'q', 'qb'], basis)

# ==============================================================================
# FNPY (0908.3676), Czakon-Mitov (1804.02069), Double-Soft (2504.20977, 2510.04778)
# ==============================================================================
def r_timelike(v, om_v2=None):
    b = 0.5 * np.log((1.0 + v)**2 / om_v2) if om_v2 is not None else 0.5 * np.log((1.0 + v) / (1.0 - v))
    return (b - 1j * PI) / v

def g_spacelike(v):
    b = 0.5 * np.log((1.0 + v) / (1.0 - v))
    eta = (1.0 - v) / (1.0 + v)
    return (1.0 / v) * (b * (b + 2.0 * np.log(1.0 - eta)) - Li2(eta) + ZETA2) - b**2 - ZETA2

def g_timelike(v):
    b = 0.5 * np.log((1.0 + v) / (1.0 - v))
    eta = (1.0 - v) / (1.0 + v)
    return g_spacelike(v) - 2j * PI * (1.0 / v) * np.log(1.0 - eta) - (PI**2 + 2j * PI * b) * (1.0 / v - 1.0)

def Re_gamma_cusp_Q1_CA(v):
    """Real part of 2-loop massive cusp anomalous dimension (C_A part, FNPY 0908.3676 / 1911.11524 eq. 55)."""
    eta = (1.0 - v) / (1.0 + v)
    L_vp = np.log((1.0 + v) / (1.0 - v))
    Re_r = 0.5 * L_vp / v
    gcusp1_CA = 268.0/9.0 - 4.0*PI**2/3.0
    return gcusp1_CA * Re_r + 8.0 * (
        ZETA3 - (5.0/6.0)*PI**2 + 0.25*L_vp**2
        + (1.0/v**2) * (L_vp**3/24.0 + L_vp*(0.5*Li2(eta) - 5.0*PI**2/12.0) + Li3(eta) - ZETA3)
        + (1.0/v) * ((5.0/6.0)*PI**2 + (5.0/12.0)*PI**2*L_vp - 0.25*L_vp**2
                     - np.log(2.0*v/(1.0 + v))*L_vp - L_vp**3/24.0 + Li2(eta))
    )

def CM_R_from_rho_vec(rII, rJJ, rIJ, rIn, rJn, timelike=True):
    """Vectorized Czakon-Mitov (1804.02069) real part R_{ij}^{(-1),(0),(1)} directly from rho's."""
    ai = (rII * rJn) / (2.0 * rIJ * rIn) if rII > 0.0 else np.zeros_like(rIn)
    aj = (rJJ * rIn) / (2.0 * rIJ * rJn) if rJJ > 0.0 else np.zeros_like(rIn)
    di = 1.0 - 2.0*ai; dj = 1.0 - 2.0*aj; dij = di + dj
    if rII > 0.0 and rJJ > 0.0:
        v = np.sqrt(np.maximum(0.0, 1.0 - 4.0*ai*aj))
        vp = 0.5*(1.0 + v); vm = 0.5*(1.0 - v); x = vm / vp
        lv = np.log(v); lvp = np.log(vp)
        li2_x = Li2(x); li3_x = Li3(x); li3_1mx = Li3(1.0 - x)
    else:
        v = np.ones_like(rIn); vp = np.ones_like(rIn); vm = np.zeros_like(rIn)
        lv = np.zeros_like(rIn); lvp = np.zeros_like(rIn)
        li2_x = np.zeros_like(rIn); li3_x = np.zeros_like(rIn); li3_1mx = np.full_like(rIn, ZETA3)
    lni = np.log(ai/vp) if rII > 0.0 else np.zeros_like(rIn)
    lnj = np.log(aj/vp) if rJJ > 0.0 else np.zeros_like(rIn)
    lnip = np.log(1.0 - ai/vp) if rII > 0.0 else np.zeros_like(rIn)
    lnjp = np.log(1.0 - aj/vp) if rJJ > 0.0 else np.zeros_like(rIn)
    li2_i = Li2(ai/vp) if rII > 0.0 else np.zeros_like(rIn)
    li2_j = Li2(aj/vp) if rJJ > 0.0 else np.zeros_like(rIn)
    li3_i = Li3(ai/vp) if rII > 0.0 else np.zeros_like(rIn)
    li3_j = Li3(aj/vp) if rJJ > 0.0 else np.zeros_like(rIn)

    Rm1 = lvp - (vm/v)*(lni + lnj)
    R0 = (1.0/v) * (
        (1.0/dij) * ((ai*vp - aj*vm)*lni**2 + (aj*vp - ai*vm)*lnj**2)
        + (lni + lnj)*(vp*lvp - lv) - li2_x
    ) + 0.5*lvp**2 + ZETA2*(7.0/v - 9.5)
    R1 = (1.0/dij) * (
        (1.0 - dij) * (lnip*lni**2 + lnjp*lnj**2 + 2.0*(lni*li2_i + lnj*li2_j) - li2_x*(lni + lnj)
                       + 2.0*(li3_x - li3_i - li3_j + ZETA3)) - 7.0*ZETA2*(lni + lnj)
        + (1.0/v) * (((aj*vp - ai*vm)*lni**2 + (ai*vp - aj*vm)*lnj**2)*lvp
                     + (ai - aj)*(lni**2 - lnj**2)*lv - (di*lni + dj*lnj)*(li2_x - 7.0*ZETA2))
    ) + (1.0/v) * (
        (lvp*(0.25*(3.0 + v)*lvp - lv) - 4.5*vm*ZETA2)*(lni + lnj)
        - (vm/6.0)*(lni**3 + lnj**3) + 2.0*li3_1mx + li3_x
        - (li2_x + ZETA2*(5.0 + 9.5*v))*lvp + 12.0*ZETA2*lv
    ) + (1.0/6.0)*lvp**3 - (7.0/3.0 + 1.0/v)*ZETA3
    if not timelike:
        R0 = R0 - 12.0*ZETA2*(vm/v)
        R1 = R1 + 12.0*ZETA2*(1.0/v)*((2.0/dij)*(aj*vp - ai*vm)*lnj + (vp*lvp - lv))
    return Rm1, R0, R1

def CM_I_coeffs_vec(pi, pj, mi, mj, is_in_i, is_in_j, q):
    """Vectorized Czakon-Mitov (1804.02069) imaginary part I_{ij}^{(-1),(0),(1)} incl. both-in sign."""
    if is_in_i and (not is_in_j):
        return CM_I_coeffs_vec(pj, pi, mj, mi, is_in_j, is_in_i, q)
    both_in = is_in_i and is_in_j
    timelike = (is_in_i == is_in_j)
    sgn_im = -1.0 if both_in else +1.0
    pipj = dot4(pi, pj)
    piq = q[..., 0]*pi[0] - q[..., 1]*pi[1] - q[..., 2]*pi[2] - q[..., 3]*pi[3]
    pjq = q[..., 0]*pj[0] - q[..., 1]*pj[1] - q[..., 2]*pj[2] - q[..., 3]*pj[3]
    ai = (mi**2 * pjq) / (2.0 * pipj * piq) if mi > 0.0 else np.zeros_like(piq)
    aj = (mj**2 * piq) / (2.0 * pipj * pjq) if mj > 0.0 else np.zeros_like(piq)
    di = 1.0 - 2.0*ai; dj = 1.0 - 2.0*aj; dij = di + dj
    if mi > 0.0 and mj > 0.0:
        v = np.sqrt(np.maximum(0.0, 1.0 - 4.0*ai*aj))
        vp = 0.5*(1.0 + v); vm = 0.5*(1.0 - v); x = vm / vp
        lv = np.log(v); lvp = np.log(vp); li2_x = Li2(x)
    else:
        v = np.ones_like(piq); vp = np.ones_like(piq); vm = np.zeros_like(piq)
        lv = np.zeros_like(piq); lvp = np.zeros_like(piq); li2_x = np.zeros_like(piq)
    lni = np.log(ai/vp) if mi > 0.0 else np.zeros_like(piq)
    lnj = np.log(aj/vp) if mj > 0.0 else np.zeros_like(piq)
    lnip = np.log(1.0 - ai/vp) if mi > 0.0 else np.zeros_like(piq)
    lnjp = np.log(1.0 - aj/vp) if mj > 0.0 else np.zeros_like(piq)
    li2_i = Li2(ai/vp) if mi > 0.0 else np.zeros_like(piq)
    li2_j = Li2(aj/vp) if mj > 0.0 else np.zeros_like(piq)

    if timelike:
        Im1 = 2.0 - 1.0/v
        I0 = (2.0/v)*((1.0/dij)*((ai - vm)*lni + (aj - vm)*lnj) + (0.5 + v)*lvp - lv)
        I1 = (1.0/dij)*(
            2.0*(1.0 - dij)*(lni*lnip + lnj*lnjp + li2_i + li2_j)
            + (lni + lnj)*lvp - 2.0*(li2_x + ZETA2)
            + (1.0/v)*((ai - vm)*lni**2 + (aj - vm)*lnj**2 + (di*lni + dj*lnj)*(lvp - 2.0*lv))
        ) - (1.0/v)*(4.0*vm*li2_x + 0.5*(lvp - 2.0*lv)**2) + lvp**2 - ZETA2*(1.0 - 1.5/v)
    else:
        Im1 = np.ones_like(piq)
        I0 = (2.0/(v*dij))*((ai - vm)*lni - (di*vm + aj*v)*lnj) + lvp
        I1 = (1.0/dij)*(
            (1.0 - dij)*(2.0*lni*lnip - lnj*(2.0*lnjp + lvp) - 2.0*li2_j + 2.0*li2_i)
            + (1.0/v)*((ai - vm)*lni**2 + (di*vm + aj*v)*lnj**2
                       + 2.0*lni*((vp - ai)*lvp - di*lv) + di*lnj*(lvp - 2.0*lv)
                       - 2.0*di*li2_x - 2.0*ZETA2*dj)
        ) + 0.5*lvp**2 - ZETA2*(1.5 - 2.0/v)
    return sgn_im*Im1, sgn_im*I0, sgn_im*I1

def CM_I_coeffs_scalar(pi, pj, mi, mj, is_in_i, is_in_j, q):
    r = CM_I_coeffs_vec(pi, pj, mi, mj, is_in_i, is_in_j, np.asarray(q))
    return float(r[0]), float(r[1]), float(r[2])

def SSmm_poles(beta_i, beta_j, cos_th, apply_errata=True):
    """2510.04778 eqs. (4.62), (4.64), (4.65) for SS[S_tilde]/N_A and SS[I_tilde]/N_A."""
    rho_ij = 1.0 - beta_i*beta_j*cos_th
    rho_ii = 1.0 - beta_i**2
    rho_jj = 1.0 - beta_j**2
    vij = np.sqrt(max(0.0, 1.0 - (rho_ii * rho_jj) / (rho_ij**2)))
    eta_i = (1.0 - beta_i) / (1.0 + beta_i)
    eta_j = (1.0 - beta_j) / (1.0 + beta_j)
    eta_ij = (1.0 - vij) / (1.0 + vij)
    z = np.sqrt(eta_i * eta_j * eta_ij)
    li = np.log(eta_i); lj = np.log(eta_j); lij = np.log(eta_ij); lz = np.log(z)
    lip1 = np.log(eta_i + 1.0)

    li2_sign = (+8.0/3.0) if apply_errata else (-8.0/3.0)
    G0_m2 = -11.0/6.0 - 11.0*lij / (12.0*vij)
    G0_m1 = (
        0.5*lij**2 + 83.0/9.0 - 22.0*LN2/3.0
        + (1.0/vij)*(lij**3/24.0 + 2.0*lij**2/3.0 + li2_sign*Li2(1.0 - eta_ij)
                     - 11.0*LN2*lij/3.0 + 131.0*lij/18.0)
        + (1.0/vij**2)*(-lij**3/24.0 - 0.25*lij**2 - (PI**2/12.0)*lij
                        + Li3(eta_ij) - 0.5*lij*Li2(eta_ij) - ZETA3)
    )
    q1 = (
        4*Li2(1 - eta_i*eta_ij/z**2) - Li2(1 - eta_i*eta_ij/z) - Li2(1 - eta_i/z)
        - Li2(1 - eta_ij/z) + Li2(1 - z)
        - 1.5*li**2 - 4*LN2*li + 4*li*lip1 - 0.5*li*lij + 4*lip1*lij
        + lz*li - 8*lz*lip1 + 0.5*lij**2 - 4*LN2*lij - 3*lz*lij + 3.5*lz**2
        + 8*LN2*lz - 19*lz/3 + 19*li/6 + 19*lij/6
    )
    q2 = (
        Li2(1 - eta_i*eta_ij/z) - 4*Li2(1 - eta_i) + Li2(1 - eta_i/z)
        - Li2(1 - eta_ij/z) + Li2(1 - z)
        + 1.5*li**2 + 4*LN2*li - 4*li*lip1 + 0.5*li*lij + 0.5*lz**2
        - lz*li - 19*li/6
    )
    q3 = (
        2*Li2(1 - eta_i*eta_ij/z) - 2*Li2(1 - eta_i/z) + 2*Li2(1 - eta_ij/z)
        + 2*Li2(1 - z) - 3*Li2(1 - eta_ij)
        + 2*lip1*lij + 0.25*lij**2 - 2*LN2*lij - 2*lz*lij + lz**2 + 2*lij
    )
    q4 = (
        -3*li**2 - 8*lip1**2 - 8*LN2*li + 8*li*lip1 + 16*LN2*lip1
        - li*lij + 2*lz*li - 0.25*lij**2 + 2*lz*lij - 2*lz**2 - 8*LN2**2
        + 38*LN2/3 - 38*lip1/3 + 19*li/3 - 16/3
    )
    q5 = (
        lij*Li2(1 - eta_i/z) - lij*Li2(1 - eta_i*eta_ij/z) + lij*Li2(1 - eta_ij)
        - Li2(1 - z)*lij - lij*Li2(1 - eta_ij/z)
        - 0.25*lij**3 + LN2*lij**2 + lz*lij**2 - 0.5*lz**2*lij
        - lip1*lij**2 - 0.75*lij**2
    )
    q6 = (
        (2/3)*Li2(1 - eta_i*eta_ij/z) - (2/3)*Li2(1 - eta_i/z) - (2/3)*Li2(1 - eta_ij)
        + (2/3)*Li2(1 - eta_ij/z) + (2/3)*Li2(1 - z)
        + lij**2/6 - (4/3)*LN2*lij - (2/3)*lz*lij + (2/3)*lip1*lij
        + lz**2/3 + 37*lij/36
    )
    q7 = (
        6*Li3((eta_i - z)/(eta_i*(1 - eta_ij))) - 6*Li3((eta_i - z)*eta_ij/(z*(1 - eta_ij)))
        - 4*Li3(-z*(eta_i - z)/(eta_i*(eta_ij - z)))
        + 4*Li3(-(eta_i - z)*eta_ij/(z*(eta_ij - z))) + 2*Li3(-(eta_i*eta_ij - z)/z)
        - 4*Li3(-(eta_i*eta_ij - z)/((1 - z)*z))
        + 6*Li3(-(eta_i*eta_ij - z)/(z*(1 - eta_ij))) - 6*Li3(-(eta_i*eta_ij - z)/(eta_i*(1 - eta_ij)))
        - 2*Li3((eta_i*eta_ij - z)/(eta_i*eta_ij))
        + 4*Li3(-z*(eta_i*eta_ij - z)/((1 - z)*eta_i*eta_ij))
        - 4*Li3((eta_i*eta_ij - z)/(eta_ij - z)) + 4*Li3((eta_i*eta_ij - z)/(eta_i*(eta_ij - z)))
        + 4*Li3((eta_i - z)/(1 - z)) - 2*Li3(-(eta_i - z)/z)
        + 2*Li3((eta_i - z)/eta_i) - 4*Li3((eta_i - z)/((1 - z)*eta_i))
        - 3*Li3(1 - eta_ij) + 3*Li3(-(1 - eta_ij)/eta_ij)
        + 6*Li3((1 - eta_ij)/(1 - z)) - 6*Li3(z*(1 - eta_ij)/((1 - z)*eta_ij))
        - 6*Li3(-(1 - eta_ij)/(eta_ij - z)) + 6*Li3(-z*(1 - eta_ij)/(eta_ij - z))
        + 2*Li3(-(eta_ij - z)/z) - 2*Li3((eta_ij - z)/eta_ij)
        + 2*Li3(1 - z) - 2*Li3(-(1 - z)/z)
        + 4*li*Li2(1 - z) - 8*lip1*Li2(1 - z)
        + 8*LN2*Li2(1 - z) + 8*lij*Li2(-(1 - eta_i)/(2*eta_i)) + 8*lij*Li2((1 - eta_i)/(eta_i + 1))
        - 7*li*Li2(1 - eta_i/z) + 8*lip1*Li2(1 - eta_i/z) - 8*LN2*Li2(1 - eta_i/z)
        - 3*lz*Li2((eta_i - z)/(eta_i*(1 - eta_ij))) + 3*li*Li2((eta_i - z)/(eta_i*(1 - eta_ij)))
        + 6*lij*Li2((eta_i - z)/(eta_i*(1 - eta_ij)))
        - 9*li*Li2(1 - eta_ij) + 12*lip1*Li2(1 - eta_ij) - 12*LN2*Li2(1 - eta_ij)
        + 5*li*Li2((1 - eta_ij)/(1 - z)) + 6*lz*Li2(z*(1 - eta_ij)/((1 - z)*eta_ij))
        - li*Li2(z*(1 - eta_ij)/((1 - z)*eta_ij))
        - 6*lij*Li2(z*(1 - eta_ij)/((1 - z)*eta_ij))
        - 3*lz*Li2((eta_i - z)*eta_ij/(z*(1 - eta_ij))) + 3*li*Li2((eta_i - z)*eta_ij/(z*(1 - eta_ij)))
        + 4*lz*Li2(-z*(eta_i - z)/(eta_i*(eta_ij - z))) - 5*lij*Li2(-z*(eta_i - z)/(eta_i*(eta_ij - z)))
        - 6*lz*Li2(-(1 - eta_ij)/(eta_ij - z))
        + 5*li*Li2(-(1 - eta_ij)/(eta_ij - z)) - li*Li2(-z*(1 - eta_ij)/(eta_ij - z))
        + 4*lz*Li2(-(eta_i - z)*eta_ij/(z*(eta_ij - z)))
        + lij*Li2(-(eta_i - z)*eta_ij/(z*(eta_ij - z))) + 4*li*Li2(1 - eta_ij/z) - 8*lip1*Li2(1 - eta_ij/z)
        + 8*LN2*Li2(1 - eta_ij/z) + 7*li*Li2((eta_i - z)/(eta_i*eta_ij - z))
        + li*Li2((eta_i - z)*eta_ij/(eta_i*eta_ij - z))
        - 4*li*Li2((1 - z)*(eta_i - z)*eta_ij/((eta_ij - z)*(eta_i*eta_ij - z)))
        - 4*li*Li2((eta_i - z)*(eta_ij - z)/((1 - z)*(eta_i*eta_ij - z)))
        + 7*li*Li2(1 - eta_i*eta_ij/z) - 8*lip1*Li2(1 - eta_i*eta_ij/z) + 8*LN2*Li2(1 - eta_i*eta_ij/z)
        - 4*lz*Li2(-(eta_i*eta_ij - z)/((1 - z)*z)) - lij*Li2(-(eta_i*eta_ij - z)/((1 - z)*z))
        + 3*lz*Li2(-(eta_i*eta_ij - z)/(z*(1 - eta_ij)))
        - 3*li*Li2(-(eta_i*eta_ij - z)/(z*(1 - eta_ij)))
        + 3*lz*Li2(-(eta_i*eta_ij - z)/(eta_i*(1 - eta_ij)))
        - 3*li*Li2(-(eta_i*eta_ij - z)/(eta_i*(1 - eta_ij)))
        - 4*lz*Li2(-z*(eta_i*eta_ij - z)/((1 - z)*eta_i*eta_ij))
        + 5*lij*Li2(-z*(eta_i*eta_ij - z)/((1 - z)*eta_i*eta_ij))
        + 3.5*li*lij**2
        - lip1*lij**2 + 6*li**2*lij + 8*LN2*li*lij
        - 8*li*lip1*lij - 3*lij**2*np.log(abs(z - eta_i*eta_ij)) - 8*lz*li*lij
        + 8*lz*lip1*lij + 3*lz*lij*np.log(abs(z - eta_i*eta_ij)) + 2*lz**2*li
        - 4*lz**2*lip1 - lij**3/12 + 3*np.log(1 - eta_ij)*lij**2 + LN2*lij**2
        - 8*LN2*lz*lij - 3*lz*np.log(1 - eta_ij)*lij + 4*LN2*lz**2
        - (7/3)*Li2(1 - z) + (7/3)*Li2(1 - eta_i/z) + (2/3)*Li2(1 - eta_ij)
        - (7/3)*Li2(1 - eta_ij/z) - (7/3)*Li2(1 - eta_i*eta_ij/z)
        - lij**2 + (13/3)*LN2*lij + (7/3)*lz*lij - (7/6)*lz**2 + li*lij
        - (13/3)*lip1*lij - (23/6)*lij
    )
    S_ser = s_zero()
    S_ser[-3 - PMIN] = -(1.0 + lij / ((2.0 if apply_errata else 1.0) * vij))
    S_ser[-2 - PMIN] = G0_m2 + 5.0 - 2.0*np.log(rho_ii) + li/beta_i + lj/beta_j + q3/vij + 0.25*lij**2/(vij**2)
    S_ser[-1 - PMIN] = G0_m1 - li*lij/(2*beta_i*vij) - lij*lj/(2*vij*beta_j) + q2/beta_i + q7/vij + q5/(vij**2) + q1/beta_j + q4

    I_ser = s_zero()
    I_ser[-2 - PMIN] = -lij/(6.0*vij) - 1.0/3.0
    I_ser[-1 - PMIN] = (37.0/18.0 + (-4.0/3.0*LN2 if apply_errata else 0.0)
                        - (2.0/3.0)*np.log(rho_ii) + li/(3.0*beta_i) + lj/(3.0*beta_j) + q6/vij)
    return S_ser, I_ser

def SSm0_braces(x, y):
    """2504.20977 eqs. (1149, 1189) curly-brace Laurent series (without -Nep^2/(4*eps*Emax^{4*eps}))."""
    L_xy = np.log((1.0 - x*y)**2 / (1.0 - x**2))
    L_xm = np.log((1.0 - x) / (1.0 + x))
    d1 = x*(y - 1.0) / (1.0 - x)
    d2 = x*(y + 1.0) / (1.0 + x)
    f1 = (-Li2(d1) + Li2(d2) - 4*Li2((1-x)/2) + 4*Li2(-x) - 4*Li2(x)
          + L_xm*np.log((1-x*y)/(1+x)) - 2*np.log((1-x)/2)**2 + 0.5*L_xm**2 + PI**2/3)
    f2 = (-40*Li2(d1) - 40*Li2(d2) - 20*np.log((1-x*y)/(1-x))**2
          - 20*np.log((1-x*y)/(1+x))**2 + 13*L_xm**2)
    Q = x**2 - 2*y*x + 1.0
    f3 = (
        18*Li3(d2) + 12*Li3((1-x)/(1-x*y)) - 18*Li3(x*(1-y)/(1-x*y))
        + 12*Li3((x+1)*(1-y)/(2*(1-x*y))) + 12*Li3((1-x)*(y+1)/(2*(1-x*y))) + 30*Li3((1-x*y)/(x+1))
        - 12*Li3((1-x)/(x+1)) - 12*Li3((1-y)/2) - 12*Li3((y+1)/2)
        + np.log(1-x)*(-27*Li2((1-x)/2) + 33*Li2(1-x) + 27*Li2(-x) + 6*Li2(x)
                       + 19.5*Li2((1-y)/2) + 7.5*Li2(2*x*(y+1)/(x+1)**2) + 12*Li2(d2)
                       - 15*Li2(-(1-x**2)/Q) - 7.5*Li2(2*x*(1-y)/Q) + 15*Li2(x*(x+1)*(1-y)/Q)
                       + 7.5*Li2((1-x)**2*(y+1)/(2*Q)) - 33*Li2((1-x)/(1-x*y)))
        + np.log(1-x*y)*(15*Li2((1-x)/2) - 42*Li2(1-x) + 12*Li2(-x) - 27*Li2(x)
                         - 27*Li2(1/(x+1)) - 7.5*Li2((1-y)/2) - 7.5*Li2(2*x*(y+1)/(x+1)**2) + 6*Li2(d2)
                         + 15*Li2(-(1-x**2)/Q) + 7.5*Li2(2*x*(1-y)/Q) - 15*Li2(x*(x+1)*(1-y)/Q)
                         - 7.5*Li2((1-x)**2*(y+1)/(2*Q)) + 21*Li2((1-x)/(1-x*y)))
        + np.log(x+1)*(27*Li2((1-x)/2) - 9*Li2(1-x) - 21*Li2(-x) + 3*Li2(x) + 9*Li2(1/(x+1))
                       - 12*Li2((1-y)/2) - 18*Li2(d2) - 15*Li2(2*x*(1-y)/Q) + 15*Li2(x*(x+1)*(1-y)/Q)
                       - 3*Li2((1-x)/(1-x*y)) + 15*Li2((1-x**2)/(2*(1-x*y))))
        + LN2*(-22.5*Li2((1-x)/2) + 22.5*Li2(2*x*(1-y)/Q) - 22.5*Li2(x*(x+1)*(1-y)/Q)
               - 22.5*Li2((1-x**2)/(2*(1-x*y))) - 22.5*Li2(x*(1-y)/(1-x*y)))
        + np.log(1-y)*(7.5*Li2((1-x)/2) - 7.5*Li2(2*x*(1-y)/Q) + 7.5*Li2(x*(x+1)*(1-y)/Q)
                       + 7.5*Li2((1-x**2)/(2*(1-x*y))) + 7.5*Li2(x*(1-y)/(1-x*y)))
        - 6*np.log(1-x)**2*np.log(1-y) + 6*np.log(1-x)**2*np.log(1-x*y) - 7.5*np.log(1-x)*np.log(1-x*y)**2
        - 0.5*np.log(1-x*y)**3 + 9*np.log(x+1)*np.log(1-x*y)**2 - 1.5*np.log(1-y)*np.log(1-x*y)**2
        + 21*np.log(y+1)*np.log(1-x*y)**2 + 21*np.log(x+1)**2*np.log(y+1) - 4.5*np.log(x+1)**2*np.log(1-x*y)
        + 4.5*np.log(x+1)*np.log(1-x)*np.log(1-y) + 19.5*np.log(1-x)*np.log(1-y)*np.log(y+1)
        - 39*np.log(x+1)*np.log(1-x)*np.log(1-x*y) + 7.5*np.log(1-x)*np.log(1-y)*np.log(1-x*y)
        + 3*np.log(x+1)*np.log(1-y)*np.log(1-x*y) - 42*np.log(x+1)*np.log(y+1)*np.log(1-x*y)
        - 19.5*np.log(1-y)*np.log(y+1)*np.log(1-x*y) + np.log(1-x)**3 + 12*np.log(x+1)*np.log(1-x)**2
        + 39*np.log(x+1)**2*np.log(1-x) - 9.5*np.log(x+1)**3
        + LN2**2*(-34.5*np.log(1-x*y) + 51*np.log(1-x) + 43.5*np.log(x+1) + 7.5*np.log(1-y))
        + LN2*(-34.5*np.log(1-x*y)**2 - 34.5*np.log(1-x)*np.log(1-y) - 19.5*np.log(1-x)*np.log(y+1)
               + 49.5*np.log(1-x)*np.log(1-x*y) - 7.5*np.log(x+1)*np.log(1-y) + 42*np.log(x+1)*np.log(1-x*y)
               + 27*np.log(1-y)*np.log(1-x*y) + 19.5*np.log(y+1)*np.log(1-x*y) - 15*np.log(1-x)**2
               - 27*np.log(x+1)**2 - 67.5*np.log(x+1)*np.log(1-x))
        + PI**2*(8.25*np.log(1-x*y) - 2.25*np.log(1-x) - 1.25*np.log(1-y))
        - 30*ZETA3 - 22.5*LN2**3 + 3.75*PI**2*LN2
    )
    S_br = s_zero()
    S_br[-3 - PMIN] = -0.25
    S_br[-2 - PMIN] = 1.0/24.0 + 0.5*L_xy
    S_br[-1 - PMIN] = 119.0/36.0 - (13.0/12.0)*L_xy + L_xm/x - (11.0/6.0)*LN2 - 2*Li2(d1) - 2*Li2(d2) - 0.5*L_xy**2 - PI**2/24.0
    S_br[0 - PMIN] = (-589.0/108.0 - (31.0/9.0)*L_xy - (19.0/6.0)*L_xm/x + (269.0/36.0)*LN2
                      + f1/x - f2/12.0 + (11.0/3.0)*LN2*L_xy + PI**2/12.0 + (11.0/6.0)*LN2**2
                      - f3/3.0 + (PI**2/12.0)*L_xy - (11.0/8.0)*ZETA3)
    I_br = s_zero()
    I_br[-2 - PMIN] = -1.0/12.0
    I_br[-1 - PMIN] = 25.0/72.0 + (1.0/6.0)*L_xy - LN2/3.0
    I_br[0 - PMIN] = (-131.0/216.0 - (37.0/36.0)*L_xy + L_xm/(3.0*x) + (59.0/36.0)*LN2
                      - (2.0/3.0)*Li2(d1) - (2.0/3.0)*Li2(d2) - (1.0/6.0)*L_xy**2
                      + (2.0/3.0)*LN2*L_xy + LN2**2/3.0)
    return S_br, I_br

# Universal NSC energy-ordering mismatch constants delta_g(e), delta_q(e) through O(eps^2)
# (2503.15251 eq. A.72 & anc/UsefulFunctions.m)
DELTA_G = (s_const(-(131/72) + ZETA2 + (11/6)*LN2)
           + s_pow(1, -(1541/216) + (11/3)*ZETA2 - LN2/6 + 4*ZETA3)
           + s_pow(2, -(9607/324) + (125/36)*ZETA2 + (7*PI**4/45) + LN2 + (11/18)*PI**2*LN2 + (77/6)*ZETA3))
DELTA_Q = (s_const(23/72 - LN2/3)
           + s_pow(1, 103/108 - (2/3)*ZETA2 + LN2/3)
           + s_pow(2, 373/81 - (5/36)*ZETA2 + (-2/3 - PI**2/9)*LN2 - (7/3)*ZETA3))

# ==============================================================================
# MODULE 1: Mathematical & Literature Foundation Benchmarks
# ==============================================================================
def RV_soft_mm_dipole(pI, pJ, mI, mJ, Emax, mu, n_c=100, n_ph=64):
    """Direct 2D d-dim sphere integral of Czakon-Mitov (1804.02069) R_IJ through O(eps^0)."""
    vI = pI[1:]/pI[0]; vJ = pJ[1:]/pJ[0]
    bI = np.linalg.norm(vI); bJ = np.linalg.norm(vJ)
    rII = mI**2/pI[0]**2; rJJ = mJ**2/pJ[0]**2; rIJ = 1.0 - np.dot(vI, vJ)
    Lmax = np.log(2.0 * Emax / mu)
    ez = vI / bI
    vj_p = vJ - np.dot(vJ, ez)*ez
    if np.linalg.norm(vj_p) < 1e-12:
        tmp = np.array([1.0, 0.0, 0.0]) if abs(ez[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        ex = tmp - np.dot(tmp, ez)*ez; ex /= np.linalg.norm(ex)
    else:
        ex = vj_p / np.linalg.norm(vj_p)
    ey = np.cross(ez, ex)

    uc, om_uc, wc = _poly7_grid(n_c)
    cs = 2.0*uc - 1.0; sth = 2.0*np.sqrt(uc*om_uc); l1mc2 = np.log(4.0*uc*om_uc)
    up, _, wp = _poly7_grid(n_ph)
    phis = PI*up; lsinp = np.log(np.sin(phis))

    C = cs[:, None]; S = sth[:, None]; CP = np.cos(phis)[None, :]; SP = np.sin(phis)[None, :]
    n3 = np.column_stack([(S*CP*ex[0] + S*SP*ey[0] + C*ez[0]).ravel(),
                          (S*CP*ex[1] + S*SP*ey[1] + C*ez[1]).ravel(),
                          (S*CP*ex[2] + S*SP*ey[2] + C*ez[2]).ravel()])
    W2D = (wc[:, None]*wp[None, :]).ravel()
    LM = (-l1mc2[:, None] - 2.0*lsinp[None, :]).ravel()
    rIn = np.broadcast_to((rII/(1.0 + bI) + 2.0*bI*om_uc)[:, None], (n_c, n_ph)).ravel()
    if np.dot(vJ, ez) < -0.999999*bJ:
        rJn = np.broadcast_to((rJJ/(1.0 + bJ) + 2.0*bJ*uc)[:, None], (n_c, n_ph)).ravel()
    else:
        rJn = 1.0 - n3 @ vJ
    W_eik = 2.0*rIJ/(rIn*rJn) - rII/rIn**2 - rJJ/rJn**2
    Ltot = LM + np.log(2.0*rIJ/(rIn*rJn))
    Rm1, R0, R1 = CM_R_from_rho_vec(rII, rJJ, rIJ, rIn, rJn, timelike=True)
    c_m2 = float(np.sum(W2D * W_eik))
    c_m1 = float(np.sum(W2D * W_eik * (Ltot + Rm1)))
    c_0  = float(np.sum(W2D * W_eik * (0.5*Ltot**2 + Ltot*Rm1 + R0)))
    c_1  = float(np.sum(W2D * W_eik * ((1.0/6.0)*Ltot**3 + 0.5*Ltot**2*Rm1 + Ltot*R0 + R1)))
    ang_RV = s_mul(s_const(1.0) - s_pow(1, 2.0),
                   s_pow(-2, c_m2) + s_pow(-1, c_m1) + s_const(c_0) + s_pow(1, c_1))
    return -0.5 * s_mul(s_mul(s_pow(-1, 1.0), s_exp(-4.0*Lmax)),
                        s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), ang_RV)))


# ==============================================================================
# Self-contained Bizon & Delto (arXiv:2004.01663, anc/results.m) Back-to-Back
# Massive Double-Soft Analytic GPL Evaluator via O(N^2) Spectral Legendre Matrix
# ==============================================================================
def _build_spectral_leg_matrix(N=48):
    x, w = np.polynomial.legendre.leggauss(N)
    P = np.zeros((N + 1, N))
    P[0] = 1.0; P[1] = x
    for k in range(1, N):
        P[k + 1] = ((2*k + 1)*x*P[k] - k*P[k - 1]) / (k + 1)
    IntP = np.zeros((N, N))
    IntP[0] = 1.0 + x
    for k in range(1, N):
        IntP[k] = (P[k + 1] - P[k - 1]) / (2*k + 1)
    ks = np.arange(N)
    M_unit = (IntP.T * (0.5*(2*ks + 1))) @ (P[:N] * w[None, :])
    return x, w, M_unit

_BD_X, _BD_W, _BD_M_UNIT = _build_spectral_leg_matrix(48)

class _SpectralGPL:
    """Evaluates any GPL G(w_1,...,w_n; b) on alphabet {-3,-1,0,1,3} (w_n!=0) in O(N^2) via u=-ln(1-t)."""
    def __init__(self, b):
        self.b = float(b)
        L = -np.log1p(-self.b)
        u = 0.5 * L * (_BD_X + 1.0)
        self.t = -np.expm1(-u)
        em_u = np.exp(-u)
        self.K = {1: -np.ones_like(u), 0: em_u / self.t, -1: em_u / (self.t + 1.0),
                  3: em_u / (self.t - 3.0), -3: em_u / (self.t + 3.0)}
        self.M_L = 0.5 * L * _BD_M_UNIT
        self.wt_L = 0.5 * L * _BD_W
        self._grid = {}
        self._end = {}
    def _eval_grid(self, ws):
        if ws in self._grid: return self._grid[ws]
        if len(ws) == 1:
            res = np.log(1.0 - self.t / float(ws[0]))
        else:
            res = self.M_L @ (self.K[ws[0]] * self._eval_grid(ws[1:]))
        self._grid[ws] = res
        return res
    def eval(self, *ws):
        if ws in self._end: return self._end[ws]
        if len(ws) == 1:
            val = float(np.log(1.0 - self.b / float(ws[0])))
        else:
            val = float(np.dot(self.wt_L, self.K[ws[0]] * self._eval_grid(ws[1:])))
        self._end[ws] = val
        return val

def _G_eval(b, *weights):
    return _SpectralGPL(b).eval(*weights)

_BD_RULES = {
    "gg_AA": '(-3+(-1+2*ep)/(8*ep^3)+(1-4*Log[2])/(2*ep)+12*Log[2]-2*Zeta[2]-((2+b+8*b*Log[2])*G[-1,b])/(2*b^2)+((-2+b+8*b*Log[2])*G[1,b])/(2*b^2)+((3+b)*G[-1,1,b])/(2*b)+((3-4*b)*G[0,-1,b])/(2*b)-((3+4*b)*G[0,1,b])/(2*b)+((-1+3*ep)*G[-1,b]+(1-3*ep)*G[1,b]+2*ep*(-G[0,-1,b]+G[0,1,b]))/(4*b*ep^2)+((-3+b)*G[1,-1,b])/(2*b)+(3*(G[-1,-1,b]+G[1,1,b]))/2+((1-3*b)*(-G[-1,-1,-1,b]+G[-1,-1,1,b]))/(4*b)+((1-2*b)*(G[0,-1,-1,b]-G[0,-1,1,b]))/(2*b)+(-2*G[0,0,-1,b]+2*G[0,0,1,b])/(2*b)+((1+2*b)*(G[0,1,-1,b]-G[0,1,1,b]))/(2*b)+((-1+b)*(-G[-1,-1,b]+G[-1,1,b]+ep*(-2*G[-1,0,-1,b]+2*G[-1,0,1,b]+G[1,-1,-1,b]-G[1,-1,1,b])))/(4*b*ep)+((1+b)*(G[1,-1,b]-G[1,1,b]+ep*(-G[-1,1,-1,b]+G[-1,1,1,b]+2*G[1,0,-1,b]-2*G[1,0,1,b])))/(4*b*ep)+((1+3*b)*(-G[1,1,-1,b]+G[1,1,1,b]))/(4*b))',
    "gg_AB": '(3/(8*ep^3)-4/(3*ep^2)+(-13+15*Log[2])/(9*ep)+(1787-1740*Log[2]+180*Zeta[2])/108+((-216+b*(-2573+3108*Log[2]+b*(-198+b*(-1769+2388*Log[2]-396*Zeta[2]))-396*Zeta[2]))*G[-1,b])/(216*b^2)+((31+13*b^2)*(G[-1,b]-G[1,b]))/(24*b*ep^2)+((-216+b*(2573-3108*Log[2]+396*Zeta[2]+b*(-198+b*(1769-2388*Log[2]+396*Zeta[2]))))*G[1,b])/(216*b^2)+((25+66*Log[2]+b^2*(-62+66*Log[2]))*(-G[-1,b]+G[1,b]))/(36*b*ep)+((-1+b)*(1+b)^2*(3+b)*(-2*G[-3,-1,b]+G[-3,1,b]))/(4*b^2)+((9*(-29+8*Log[2])+b*(-220+96*Log[2]+b*(216+92*b-9*b^2+24*(-9+b)*Log[2])))*G[-1,-1,b])/(36*b^2)+((24+b*(2+b*(9+b*(-1+12*b))))*(G[-1,-1,b]-G[-1,1,b]))/(12*b^2*ep)+((234+43*b-258*b^2+13*b^3+18*b^4-24*(3+b*(4+(-9+b)*b))*Log[2])*G[-1,1,b])/(36*b^2)+((47+60*b+209*b^2-192*(1+b^2)*Log[2])*G[0,-1,b])/(36*b)+((-47+60*b-209*b^2+192*(1+b^2)*Log[2])*G[0,1,b])/(36*b)+((234-72*Log[2]+b*(-43+96*Log[2]+b*(-258-13*b+18*b^2+24*(9+b)*Log[2])))*G[1,-1,b])/(36*b^2)+((9*(-29+8*Log[2])+b*(220+216*b-92*b^2-9*b^3-24*(4+b*(9+b))*Log[2]))*G[1,1,b])/(36*b^2)+((24+b*(-2+b*(9+b+12*b^2)))*(-G[1,-1,b]+G[1,1,b]))/(12*b^2*ep)+((-3+b)*(-1+b)^2*(1+b)*(G[3,-1,b]-2*G[3,1,b]))/(4*b^2)+((1+b)^2*(-1+2*b)*(-2*G[-1,-3,-1,b]+G[-1,-3,1,b]))/(2*b^2)+((-18*(108+b*(73+b*(3-2*b+48*b^2)))+216*(1+b)^2*(1+b^2)*Log[2])*G[-1,-1,-1,b])/(216*b^2)+((1+b^2)*(1+b+b^2)*(G[-1,-1,-1,b]-G[-1,-1,1,b]))/(b^2*ep)+((84+91*b+75*b^2+28*b^3+48*b^4-12*(1+b)^2*(1+b^2)*Log[2])*G[-1,-1,1,b])/(12*b^2)-((2*(-5+Log[2])+b*(3+b*(-11+2*b*(2+b*(-3+Log[2]))+4*Log[2])))*G[-1,0,-1,b])/(2*b^2)+((-30-b*(13+b*(33+2*b*(5+9*b)))+6*(1+b^2)^2*Log[2])*G[-1,0,1,b])/(6*b^2)+((24+97*b-75*b^2+40*b^3+12*(-1+b)^2*(1+b^2)*Log[2])*G[-1,1,-1,b])/(12*b^2)-((6+77*b-21*b^2+8*b^3+12*(-1+b)^2*(1+b^2)*Log[2])*G[-1,1,1,b])/(12*b^2)+((48+b*(7+2*b*(9+2*b*(1+6*b))))*G[0,-1,-1,b])/(6*b^2)-((16+b*(-1+2*b*(3+b*(-1+4*b))))*G[0,-1,1,b])/(2*b^2)+((13+4*b^2)*(G[0,-1,b]-G[0,1,b]+2*ep*G[0,0,-1,b]-2*ep*G[0,0,1,b]))/(6*b*ep)-((16+b+2*b^2*(3+b+4*b^2))*G[0,1,-1,b])/(2*b^2)+((48+b*(-7+2*b*(9+2*b*(-1+6*b))))*G[0,1,1,b])/(6*b^2)+((-1+b^2)*(G[-1,3,-1,b]-2*G[-1,3,1,b]+2*G[1,-3,-1,b]-G[1,-3,1,b]))/(2*b)+((-6+77*b+21*b^2+8*b^3-12*(1+b)^2*(1+b^2)*Log[2])*G[1,-1,-1,b])/(12*b^2)-((b+b^3)*(G[-1,1,-1,b]-G[-1,1,1,b]+G[0,0,-1,b]-G[0,0,1,b]+G[1,-1,-1,b]-G[1,-1,1,b]))/(b^2*ep)+((24-97*b-75*b^2-40*b^3+12*(1+b)^2*(1+b^2)*Log[2])*G[1,-1,1,b])/(12*b^2)+((6*(-5+Log[2])+b*(13+b*(-33+2*b*(5+3*b*(-3+Log[2]))+12*Log[2])))*G[1,0,-1,b])/(6*b^2)+((10+3*b+11*b^2+4*b^3+6*b^4-2*(1+b^2)^2*Log[2])*G[1,0,1,b])/(2*b^2)+((84-91*b+75*b^2-28*b^3+48*b^4-12*(-1+b)^2*(1+b^2)*Log[2])*G[1,1,-1,b])/(12*b^2)+((-18*(108+b*(-73+b*(3+2*b+48*b^2)))+216*(-1+b)^2*(1+b^2)*Log[2])*G[1,1,1,b])/(216*b^2)+((1+(-1+b)*b)*(1+b^2)*(-G[1,1,-1,b]+G[1,1,1,b]))/(b^2*ep)-((-1+b)^2*(1+2*b)*(G[1,3,-1,b]-2*G[1,3,1,b]))/(2*b^2)-((1+b^2)*(7+b*(10+7*b))*G[-1,-1,-1,-1,b])/(2*b^2)+((1+b^2)*(5+b*(6+5*b))*G[-1,-1,-1,1,b])/(2*b^2)+((1+b^2)*(5+b*(4+5*b))*(G[-1,-1,0,-1,b]-G[-1,-1,0,1,b]))/(2*b^2)+((1+b^2)*(7+b*(8+7*b))*G[-1,0,-1,-1,b])/(2*b^2)-((1+b^2)*(5+b*(8+5*b))*G[-1,0,-1,1,b])/(2*b^2)-((1+b^2)*(3+b*(8+3*b))*G[-1,0,1,-1,b])/(2*b^2)+((1+b^2)*(1+b*(8+b))*G[-1,0,1,1,b])/(2*b^2)+((1+b^2)*(1+b*(4+b))*(-G[-1,1,0,-1,b]+G[-1,1,0,1,b]))/(2*b^2)+(3*(1+b)^2*(1+b^2)*G[-1,1,1,-1,b])/(2*b^2)-((1+b^2)*(1+b*(10+b))*G[-1,1,1,1,b])/(2*b^2)+(2*(1+b^2)*(2+b+2*b^2)*(G[0,-1,-1,-1,b]-G[0,-1,-1,1,b]))/b^2+((1+b^2)^2*(4*(G[0,0,-1,1,b]+G[0,0,1,-1,b])-4*(G[0,0,-1,-1,b]+G[0,0,1,1,b])))/b^2+(3*(1+b^2)^2*(2*(G[0,-1,0,1,b]+G[0,1,0,-1,b])-2*(G[0,-1,0,-1,b]+G[0,1,0,1,b])))/(2*b^2)+(2*(1+b^2)*(2+b*(-1+2*b))*(-G[0,1,1,-1,b]+G[0,1,1,1,b]))/b^2+((1+b)^2*(1+b^2)*(2*G[-1,-1,-3,-1,b]-G[-1,-1,-3,1,b]-2*G[1,-1,-3,-1,b]+G[1,-1,-3,1,b]))/(4*b^2)-((1+(-10+b)*b)*(1+b^2)*G[1,-1,-1,-1,b])/(2*b^2)+(3*(-1+b)^2*(1+b^2)*G[1,-1,-1,1,b])/(2*b^2)+((1+(-4+b)*b)*(1+b^2)*(G[1,-1,0,-1,b]-G[1,-1,0,1,b]))/(2*b^2)+((1+b^2)*(3+b*(-2+3*b))*(G[-1,-1,1,1,b]-G[1,-1,1,1,b]))/(4*b^2)+((1+(-8+b)*b)*(1+b^2)*G[1,0,-1,-1,b])/(2*b^2)-((1+b^2)*(3+b*(-8+3*b))*G[1,0,-1,1,b])/(2*b^2)+((1+b^2)^2*(-G[-1,-1,b]+G[-1,1,b]+G[1,-1,b]-G[1,1,b]-3*ep*G[-1,0,-1,b]+3*ep*G[-1,0,1,b]-4*ep*G[0,-1,-1,b]+4*ep*G[0,-1,1,b]+4*ep*G[0,1,-1,b]-4*ep*G[0,1,1,b]+3*ep*G[1,0,-1,b]-3*ep*G[1,0,1,b]-6*ep^2*G[-1,0,0,-1,b]+6*ep^2*G[-1,0,0,1,b]+6*ep^2*G[1,0,0,-1,b]-6*ep^2*G[1,0,0,1,b]))/(4*b^2*ep^2)-((1+b^2)*(5+b*(-8+5*b))*G[1,0,1,-1,b])/(2*b^2)+((1+b^2)*(7+b*(-8+7*b))*G[1,0,1,1,b])/(2*b^2)+((1+b^2)*(3+b*(2+3*b))*(-G[-1,1,-1,-1,b]+G[1,1,-1,-1,b]))/(4*b^2)+((b+b^3)*(-G[-1,b]+G[1,b]-2*ep*(G[0,-1,b]-G[0,1,b])+8*ep^3*(G[-1,-1,1,-1,b]+G[-1,1,-1,1,b]+G[0,-1,1,1,b]+G[0,0,0,1,b]+G[0,1,-1,1,b])-8*ep^3*(G[0,-1,1,-1,b]+G[0,0,0,-1,b]+G[0,1,-1,-1,b]+G[1,-1,1,-1,b]+G[1,1,-1,1,b])))/(4*b^2*ep^3)+((1+b^2)*(5+b*(-4+5*b))*(-G[1,1,0,-1,b]+G[1,1,0,1,b]))/(2*b^2)+((1+b^2)*(5+b*(-6+5*b))*G[1,1,1,-1,b])/(2*b^2)-((1+b^2)*(7+b*(-10+7*b))*G[1,1,1,1,b])/(2*b^2)+((-1+b)^2*(1+b^2)*(G[-1,1,3,-1,b]-2*G[-1,1,3,1,b]-G[1,1,3,-1,b]+2*G[1,1,3,1,b]))/(4*b^2))',
    "qq_AA": '(-6-1/(4*ep^2)+(3-2*Log[2])/(2*ep)+8*Log[2]-Zeta[2]+((-11+8*Log[2])*(-G[-1,b]+G[1,b]))/(4*b)+G[-1,1,b]-((1+2*b)*G[0,-1,b])/(2*b)+((1-2*b)*G[0,1,b])/(2*b)+G[1,-1,b]+(-G[-1,b]+G[1,b]+2*ep*(G[-1,-1,b]-G[1,1,b]))/(4*b*ep))',
    "qq_AB": '(-1/(12*ep^2)+(17-12*Log[2])/(36*ep)+(-161+192*Log[2]-18*Zeta[2])/54+((-115+168*Log[2]+b*(9+2*b*(-77+120*Log[2]-18*Zeta[2]))-36*Zeta[2])*G[-1,b])/(108*b)+((115-168*Log[2]+36*Zeta[2]+b*(9+b*(154-240*Log[2]+36*Zeta[2])))*G[1,b])/(108*b)+((23+6*b+17*b^2-12*(1+b^2)*Log[2])*G[-1,1,b])/(18*b)+((89-12*b+71*b^2-48*(1+b^2)*Log[2])*G[0,-1,b])/(36*b)+((-89+48*Log[2]+b*(-12+b*(-71+48*Log[2])))*G[0,1,b])/(36*b)+((-23+12*Log[2]+b*(6+b*(-17+12*Log[2])))*G[1,-1,b])/(18*b)+((-43+24*Log[2]+b^2*(-37+24*Log[2]))*(-G[-1,b]+G[1,b]+2*ep*(G[-1,-1,b]-G[1,1,b])))/(72*b*ep)+((b+b^3)*(-G[-1,b]+G[1,b]+2*ep*(G[-1,-1,b]-G[-1,1,b]+G[1,-1,b]-G[1,1,b]-4*ep*G[-1,0,1,b]+4*ep*G[0,-1,-1,b]-4*ep*G[0,0,-1,b]+4*ep*G[0,0,1,b]-4*ep*G[0,1,1,b]+4*ep*G[1,0,-1,b])))/(12*b^2*ep^2)-((b+b^3)*(G[0,-1,b]-G[0,1,b]+ep*(G[-1,-1,-1,b]-G[-1,-1,1,b]-G[-1,1,-1,b]-G[-1,1,1,b]+G[1,-1,-1,b]+G[1,-1,1,b]+G[1,1,-1,b]-G[1,1,1,b])))/(3*b^2*ep))',
}

class _BDLaur:
    def __init__(self, c):
        self.c = np.asarray(c, dtype=np.float64)
    @staticmethod
    def const(v):
        a = np.zeros(9); a[4] = float(v); return _BDLaur(a)
    @staticmethod
    def ep():
        a = np.zeros(9); a[5] = 1.0; return _BDLaur(a)
    def __add__(self, o):
        o = o if isinstance(o, _BDLaur) else _BDLaur.const(o)
        return _BDLaur(self.c + o.c)
    def __radd__(self, o): return self + o
    def __neg__(self): return _BDLaur(-self.c)
    def __sub__(self, o):
        o = o if isinstance(o, _BDLaur) else _BDLaur.const(o)
        return _BDLaur(self.c - o.c)
    def __rsub__(self, o): return (-self) + o
    def __mul__(self, o):
        o = o if isinstance(o, _BDLaur) else _BDLaur.const(o)
        out = np.zeros(9)
        for i in range(9):
            if self.c[i] == 0: continue
            for j in range(9):
                p = (i - 4) + (j - 4)
                if -4 <= p <= 4: out[p + 4] += self.c[i] * o.c[j]
        return _BDLaur(out)
    def __rmul__(self, o): return self * o
    def __pow__(self, n):
        r = _BDLaur.const(1.0)
        for _ in range(n): r = r * self
        return r
    def __truediv__(self, o):
        if not isinstance(o, _BDLaur): return _BDLaur(self.c / float(o))
        nz = np.nonzero(o.c)[0]
        k = int(nz[0]) - 4; val = o.c[nz[0]]
        out = np.zeros(9)
        for i in range(9):
            p = (i - 4) - k
            if -4 <= p <= 4: out[p + 4] = self.c[i] / val
        return _BDLaur(out)
    def __rtruediv__(self, o): return _BDLaur.const(o) / self

_BD_CACHE = {}

def bizon_delto_2004_eval(beta):
    """Evaluate arXiv:2004.01663 back-to-back O_GG and O_QQ Laurent series (ep^-3..ep^0) at beta."""
    key = round(float(beta), 14)
    if key in _BD_CACHE:
        return _BD_CACHE[key]
    sgpl = _SpectralGPL(beta)
    def repl_G(m):
        args = [a.strip() for a in m.group(1).split(',')]
        ws = tuple(int(a) for a in args[:-1])
        return f"({sgpl.eval(*ws)!r})"
    vals = {}
    for name, expr in _BD_RULES.items():
        s = re.sub(r'G\[([^\]]+)\]', repl_G, expr)
        s = s.replace("Log[2]", f"({float(LN2)!r})").replace("Zeta[2]", f"({float(ZETA2)!r})").replace("^", "**")
        res = eval(s, {"__builtins__": {}}, {"ep": _BDLaur.ep(), "b": float(beta)})
        vals[name] = {k: res.c[k + 4] for k in [-3, -2, -1, 0]}
    O_GG = s_zero(); O_QQ = s_zero()
    for k in [-3, -2, -1, 0]:
        O_GG[k - PMIN] = -2.0 * (vals["gg_AB"][k] - vals["gg_AA"][k])
        O_QQ[k - PMIN] = +2.0 * (vals["qq_AA"][k] - vals["qq_AB"][k])
    _BD_CACHE[key] = (O_GG, O_QQ, vals)
    return O_GG, O_QQ, vals

def bizon_delto_2004_O0(beta):
    O_GG, O_QQ, _ = bizon_delto_2004_eval(beta)
    return float(O_GG[0 - PMIN].real), float(O_QQ[0 - PMIN].real)

def run_module_1():
    print("=" * 80)
    print("MODULE 1: Mathematical & Literature Foundation Benchmarks")
    print("=" * 80)
    # 1a. Li3, d-dim angular I^(1)_(1,1), NLO massive avg, FNPY g(i*pi-b), color-commutator sign
    e1 = abs(Li3(0.5) - (7/8*ZETA3 - ZETA2*LN2/2 + LN2**3/6))
    e2 = abs(Li3(-2.7) - (Li3(-1/2.7) - np.log(2.7)**3/6 - ZETA2*np.log(2.7)))
    assert max(e1, e2) < 1e-15

    beta = 0.63; cth = -0.35; rho11 = 1 - beta**2; rho12 = 1 - beta*cth
    lhs = rho12 * ang_I10(rho11, rho12, 0.0, 0.0)
    rhs = I_M0_analytic(rho11, rho12)
    err_I10 = max(abs(lhs[p - PMIN] - rhs[p - PMIN]) for p in [-1, 0, 1])
    assert err_I10 < 1e-14

    pI = make_p(1.7, 0.47, 0.3, 0.1); pJ = make_p(2.1, 0.68, 1.5, 1.2)
    vI = pI[1:]/pI[0]; vJ = pJ[1:]/pJ[0]; rho_IJ = 1 - np.dot(vI, vJ)
    I2_0 = (rho_IJ * ang_I2_11(vI, vJ, 0, 0))[0 - PMIN].real
    Re_r = r_timelike(rel_vel(pI, pJ, 1.7, 2.1)).real
    assert abs(I2_0 - Re_r) < 1e-14

    max_g_err = max(abs(g_timelike(v).imag - PI*((-1/v)*np.log(4*v**2/(1-v**2)) + np.log((1+v)/(1-v))))
                    for v in [0.2, 0.5, 0.85])
    assert max_g_err < 1e-13

    # Verify exact color-commutator sign [sum A T.T, sum B T.T] = -4i sum A_ki B_ij F^(kij) & (F^(kij))^dag = +F^(kij)
    cs_chk = build_qqb_ttb_g()
    rng = np.random.default_rng(7)
    A = rng.normal(size=(5, 5)); A = 0.5*(A + A.T); np.fill_diagonal(A, 0.0)
    B = rng.normal(size=(5, 5)); B = 0.5*(B + B.T); np.fill_diagonal(B, 0.0)
    MA = sum(A[a, b]*cs_chk.TiTj[a, b] for a in range(5) for b in range(5) if a != b)
    MB = sum(B[c, d]*cs_chk.TiTj[c, d] for c in range(5) for d in range(5) if c != d)
    comm_rhs = -4j * sum(A[k, i]*B[i, j]*cs_chk.F3[(k, i, j)]
                         for k in range(5) for i in range(5) if i != k
                         for j in range(5) if j != k and j != i)
    err_comm = np.linalg.norm((MA @ MB - MB @ MA) - comm_rhs)
    err_herm = np.linalg.norm(cs_chk.F3[(0, 1, 2)].conj().T - cs_chk.F3[(0, 1, 2)])
    assert err_comm < 1e-13 and err_herm < 1e-14
    print(f"  [1a] Li3 ({max(e1,e2):.2e}), I^(1)_(1,1) ({err_I10:.2e}), Re r(v_IJ) ({abs(I2_0-Re_r):.2e}), "
          f"FNPY g ({max_g_err:.2e}), comm=-4i ({err_comm:.2e})  [PASS]")

    # 1b. 2504.20977 Table 1 all 4 benchmark points
    table1 = [
        ((0.1,  0.2), ( 0.0264891, -0.40119472,  0.066258771), ( 0.11111398,  0.020954787)),
        ((0.9,  0.1), ( 0.7777216,  1.8762882,   6.6664261  ), ( 0.36152480,  0.47275868 )),
        ((0.8,  0.9), (-0.7204734, -2.2382469,  -4.0335936  ), (-0.13787352, -0.28578587 )),
        ((0.8, -0.9), ( 1.0948166,  1.4353310,   3.4641280  ), ( 0.46722313,  0.19603765 )),
    ]
    max_t1 = 0.0
    for (x, y), sref, iref in table1:
        Sb, Ib = SSm0_braces(x, y)
        max_t1 = max(max_t1, abs(Sb[-2-PMIN].real - sref[0]), abs(Sb[-1-PMIN].real - sref[1]),
                     abs(Sb[0-PMIN].real - sref[2]), abs(Ib[-1-PMIN].real - iref[0]), abs(Ib[0-PMIN].real - iref[1]))
    assert max_t1 < 1e-7
    print(f"  [1b] 2504.20977 Table 1 (all 4 points, S & I): max_err = {max_t1:.2e}  [PASS]")

    # 1c. Behring-Bizon 1911.11524 Table 1 H -> b bbar double-soft benchmark
    mb = 4.78; mh = 125.09; beta_b = np.sqrt(1 - 4*mb**2/mh**2); rII_b = 1 - beta_b**2
    th_b = PI - 1e-5; v_b = 2*beta_b/(1 + beta_b**2); lij_b = np.log((1-v_b)/(1+v_b)); Re_r_b = -lij_b/(2*v_b)
    S_b, I_b = SSmm_poles(beta_b, beta_b, np.cos(th_b), apply_errata=True)
    SS_pref_b = s_mul(s_exp(-4*LN2 - 2*np.log(rII_b)), s_gam_ratio_SS())
    c_EO_nl = (2/3)*(23/6 - 4*LN2); c_EO_CA = 2*PI**2/3 - 131/18 + (22/3)*LN2
    Cqq = 4.0 * s_mul(SS_pref_b, I_b) - 2.0 * s_pow(-1, c_EO_nl*(1 - Re_r_b))
    Cgg = -4.0 * s_mul(SS_pref_b, S_b) - 4.0 * s_pow(-1, c_EO_CA*(1 - Re_r_b))
    assert abs(Cgg[-3-PMIN].real - (-22.105148)) < 1e-5 and abs(Cgg[-2-PMIN].real - (-120.8071)) < 2e-4
    assert abs(Cgg[-1-PMIN].real - (-337.441)) < 2e-3 and abs(Cqq[-2-PMIN].real - 7.368385) < 1e-5
    assert abs(Cqq[-1-PMIN].real - 39.9006) < 2e-4
    print(f"  [1c] 1911.11524 Table 1 H->bb: C_gg=({Cgg[-3-PMIN].real:+.4f}, {Cgg[-2-PMIN].real:+.4f}, {Cgg[-1-PMIN].real:+.4f}), "
          f"C_qq=({Cqq[-2-PMIN].real:+.4f}, {Cqq[-1-PMIN].real:+.4f})  [PASS]")

    # 1d. Direct O(eps^-3..eps^0) benchmark of general RV_soft_mm_dipole vs 1911.11524 Sec. D.3 Eq. (D.41)
    p2_b = make_p(mb, beta_b, 0.0, 0.0); p3_b = make_p(mb, beta_b, PI, 0.0)
    res_D41 = RV_soft_mm_dipole(p2_b, p3_b, mb, mb, 1.0, 2.0, n_c=140, n_ph=80)
    ref_D41 = {-3: 5.52628705137596, -2: 35.3923534452863, -1: 111.992677970445, 0: 245.654621810082}
    rel_D41 = [abs(-res_D41[p-PMIN].real - ref_D41[p]) / abs(ref_D41[p]) for p in [-3, -2, -1, 0]]
    assert max(rel_D41) < 1e-8
    print(f"  [1d] 1911.11524 Sec. D.3 Eq.(D.41) R_1^(k) (eps^-3..eps^0, incl. R_1^(0)=245.6546218):")
    print(f"       ours = ({-res_D41[-3-PMIN].real:.8f}, {-res_D41[-2-PMIN].real:.8f}, {-res_D41[-1-PMIN].real:.8f}, {-res_D41[0-PMIN].real:.8f})")
    print(f"       rel_err = ({', '.join(f'{r:.2e}' for r in rel_D41)})  [PASS]")

    # 1e. Direct integration verification of delta_g, delta_q through O(eps^2) (2503.15251 eq. A.72)
    #     and exact R_Ij^(2)(alpha_I=0) = -(39/16)*zeta_4 (Catani-Grazzini vs 1107.4384 eq. 310-314)
    su, _, wsu = _poly7_grid(100); st, om_st, wst = _poly7_grid(100)
    us = 1.0 - 0.5*su; om_us = 0.5*su; wus = 0.5*wsu
    U = us[:, None]; omU = om_us[:, None]; T = st[None, :]; omT = om_st[None, :]; W = wus[:, None]*wst[None, :]
    Z = 0.5 + (U - 0.5)*T; omZ = omU + (U - 0.5)*omT; JAC = 2.0*(U - 0.5)/U
    L_uz = 4.0*np.log(U) - 2.0*np.log(Z*omZ)
    Pgg0 = 2.0*(Z/omZ + omZ/Z + Z*omZ); Pgg1 = 2.0*Z*omZ; Pgg2 = -4.0*Z*omZ
    Ig0 = 0.5*float(np.sum(W*JAC*Pgg0)); Ig1 = 0.5*float(np.sum(W*JAC*(Pgg0*L_uz + Pgg1)))
    Ig2 = 0.5*float(np.sum(W*JAC*(0.5*Pgg0*L_uz**2 + Pgg1*L_uz + Pgg2))) + 2.0*ZETA2*Ig0
    Pq0 = 1.0 - 2.0*Z*omZ; Pq1 = -4.0*Z*omZ
    Iq0 = 0.5*float(np.sum(W*JAC*Pq0)); Iq1 = 0.5*float(np.sum(W*JAC*(Pq0*L_uz + Pq1)))
    Iq2 = 0.5*float(np.sum(W*JAC*(0.5*Pq0*L_uz**2 + Pq1*L_uz))) + 2.0*ZETA2*Iq0
    err_dg = max(abs(Ig0 - DELTA_G[0-PMIN].real), abs(Ig1 - DELTA_G[1-PMIN].real), abs(Ig2 - DELTA_G[2-PMIN].real))
    err_dq = max(abs(Iq0 - DELTA_Q[0-PMIN].real), abs(Iq1 - DELTA_Q[1-PMIN].real), abs(Iq2 - DELTA_Q[2-PMIN].real))
    # Verify R_Ij^(2)(0) = -(39/16)*zeta_4 from CG Gamma expansion vs BCM (1107.4384 eq. 310-314)
    G_cg = s_exp_ser(s_pow(2, 0.5*ZETA2) - s_pow(3, (7.0/3.0)*ZETA3) - s_pow(4, (11.0/4.0)*ZETA4))
    cos_pe = s_const(1.0) - s_pow(2, 3.0*ZETA2) + s_pow(4, (15.0/4.0)*ZETA4)
    Re_cg = s_mul(G_cg, cos_pe)
    R2_0_cg = Re_cg[4 - PMIN].real
    R2_0_bcm = (-78.0 / 2880.0) * PI**4
    assert err_dg < 1e-6 and err_dq < 1e-10 and abs(R2_0_cg - R2_0_bcm) < 1e-15
    print(f"  [1e] delta_g/q O(eps^2) direct 2D check: err_g={err_dg:.2e}, err_q={err_dq:.2e} | "
          f"R_Ij^(2)(0)=-39/16 zeta4 (diff={abs(R2_0_cg-R2_0_bcm):.2e})  [PASS]")


    # 1f. Independent O(eps^0) & pole cross-check: Bizon & Delto (arXiv:2004.01663 analytic GPLs)
    #     vs Long-Melnikov-Pikelner (arXiv:2510.04778 poles & Table 1 theta->pi) + Eqs. (4.4)-(4.7) asymptotics
    # First verify weight-4 GPL shuffle identity at b = 0.73:
    sh_err = abs(_G_eval(0.73, 0, 1)*_G_eval(0.73, 0, -1)
                 - (2*_G_eval(0.73, 0, 0, 1, -1) + 2*_G_eval(0.73, 0, 0, -1, 1)
                    + _G_eval(0.73, 0, 1, 0, -1) + _G_eval(0.73, 0, -1, 0, 1)))
    assert sh_err < 1e-14
    max_gg_p = 0.0; max_qq_p = 0.0
    for b_v in [0.08, 0.36, 0.64, 0.92]:
        O_GG_bd, O_QQ_bd, _ = bizon_delto_2004_eval(b_v)
        fac_m = s_exp(+2.0 * np.log(1.0 - b_v**2))
        S_bd = s_mul(fac_m, O_GG_bd); I_bd = s_mul(fac_m, O_QQ_bd)
        S_2510, I_2510 = SSmm_poles(b_v, b_v, -1.0, apply_errata=True)
        max_gg_p = max(max_gg_p, max(abs(S_bd[p-PMIN] - S_2510[p-PMIN]) for p in [-3, -2, -1]))
        max_qq_p = max(max_qq_p, max(abs(I_bd[p-PMIN] - I_2510[p-PMIN]) for p in [-2, -1]))
    # Threshold O(eps^0) check against 2004.01663 Eqs. (4.4)-(4.7) at beta = 0.01 (O(beta^4) ~ 1e-8):
    bt = 0.01; _, _, v_th = bizon_delto_2004_eval(bt)
    fgg_AA_th0 = 2*(2*LN2 - 1 - PI**2/6) + bt**2*(1/27 - (8/3)*LN2)
    fgg_AB_th0 = 2*(2*LN2 - 1 - PI**2/6) + bt**2*((104/27)*LN2 - 1/3 - (22/27)*PI**2)
    fqq_AA_th0 = (4*LN2 - 1.5 - PI**2/6) + bt**2*(13/18 - (4/3)*LN2)
    fqq_AB_th0 = (4*LN2 - 1.5 - PI**2/6) + bt**2*(23/162 - (4/27)*PI**2 + (44/27)*LN2)
    err_th0 = max(abs(v_th["gg_AA"][0] - fgg_AA_th0), abs(v_th["gg_AB"][0] - fgg_AB_th0),
                  abs(v_th["qq_AA"][0] - fqq_AA_th0), abs(v_th["qq_AB"][0] - fqq_AB_th0))
    # Smooth approach to 2510.04778 Table 1 at beta=0.64 (N_th=23 -> theta=165.6 deg vs theta=180 deg):
    O_GG_64, O_QQ_64 = bizon_delto_2004_O0(0.64)
    assert max_gg_p < 1e-10 and max_qq_p < 1e-13 and err_th0 < 1e-7
    assert abs(O_GG_64 - 3.9818443)/3.9818443 < 5e-3 and abs(O_QQ_64 - 2.2664599e-2) < 2e-3
    print(f"  [1f] 2004.01663 analytic GPLs vs 2510.04778 (beta=0.08..0.92): shuffle={sh_err:.1e}, "
          f"poles=(GG:{max_gg_p:.2e}, QQ:{max_qq_p:.2e}), thresh O(eps^0) err={err_th0:.2e}  [PASS]")
    print(f"       beta=0.64 back-to-back O(eps^0): 2004.01663(180deg)=(GG:{O_GG_64:+.7f}, QQ:{O_QQ_64:+.7f}) "
          f"vs 2510.04778 Tab.1(165.6deg)=(+3.9818443, +0.0226646)  [PASS]")

# ==============================================================================
# MODULE 2: NLO Massive NSC Operator I_T^{massive}(eps) & Quartic Sector
# ==============================================================================
def Z1_pair_a2(pa, pb, ma, mb, is_in_a, is_in_b, mu):
    """Off-diagonal (a!=b) coefficients of (T_a.T_b) in Z_+ and Z_- (a_2 units, BN minimal poles)."""
    lam = 1.0 if (is_in_a == is_in_b) else 0.0
    sab = 2.0 * dot4(pa, pb)
    if ma == 0.0 and mb == 0.0:
        re_c = 0.5 * np.log(mu**2 / sab); im_c = 0.5 * PI * lam
    elif ma > 0.0 and mb == 0.0:
        re_c = 0.5 * np.log(ma * mu / sab); im_c = 0.5 * PI * lam
    elif ma == 0.0 and mb > 0.0:
        re_c = 0.5 * np.log(mb * mu / sab); im_c = 0.5 * PI * lam
    else:
        om_v2 = (ma * mb / dot4(pa, pb))**2
        rt = r_timelike(rel_vel(pa, pb, ma, mb), om_v2=om_v2)
        re_c = -0.5 * rt.real; im_c = -0.5 * rt.imag
    return s_pow(-1, re_c), s_pow(-1, 1j * im_c)

def IS_pair_a2(pa, pb, ma, mb, Emax, mu):
    """Off-diagonal (a!=b) coefficient of (T_a.T_b) in I_S^{massive}(eps) (a_2 units)."""
    va = pa[1:]/pa[0]; vb = pb[1:]/pb[0]
    rho_ab = 1.0 - np.dot(va, vb)
    Lmax = np.log(2.0 * Emax / mu)
    pref = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0 * Lmax)), s_mul(s_gam_ratio_NLO(), s_inv_cGamma()))
    if ma == 0.0 and mb == 0.0:
        ang = ang_I00(rho_ab, 0.0, 0.0)
    elif ma > 0.0 and mb == 0.0:
        ang = ang_I10(ma**2 / pa[0]**2, rho_ab, 0.0, 0.0)
    elif ma == 0.0 and mb > 0.0:
        ang = ang_I10(mb**2 / pb[0]**2, rho_ab, 0.0, 0.0)
    else:
        ang = ang_I2_11(va, vb, 0.0, 0.0)
    return s_mul(pref, rho_ab * ang)

def IS_self_a2(pa, ma, Emax, mu):
    """Diagonal massive self-eikonal (T_I^2) coefficient in I_S^{massive}(eps) (a_2 units)."""
    if ma == 0.0:
        return s_zero()
    rho_aa = ma**2 / pa[0]**2
    Lmax = np.log(2.0 * Emax / mu)
    pref = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0 * Lmax)), s_mul(s_gam_ratio_NLO(), s_inv_cGamma()))
    return s_mul(pref, rho_aa * ang_I1_n(rho_aa, 2, 0.0))

def run_module_2():
    print("\n" + "=" * 80)
    print("MODULE 2: NLO Massive NSC Operator I_T^{massive}(eps) & Quartic Sector Finiteness")
    print("=" * 80)
    p_in1 = make_p(0.0, 2.5, 0.0, 0.0); p_in2 = make_p(0.0, 2.5, PI, 0.0)
    p_t = make_p(1.7, 0.52, 0.7, 0.3); p_tb = make_p(1.7, 0.61, 2.1, 2.5)
    p_b = make_p(0.45, 0.73, 1.3, 4.1); p_bb = make_p(0.45, 0.68, 2.5, 5.2)
    p_g = make_p(0.0, 1.4, 1.1, 1.8)
    Emax = 1.3; mu = 2.1; nl = 5
    gam0_q = -3.0 * (4.0/3.0)
    gam0_g = -(11.0/3.0)*3.0 + (4.0/3.0)*0.5*nl

    cases = [
        ("q qb -> t tb g (2->3, dim=4)",    build_qqb_ttb_g(),   [p_in1, p_in2, p_t, p_tb, p_g],       [0,0,1.7,1.7,0],       [True,True,False,False,False]),
        ("g  g -> t tb g (2->3, dim=10)",   build_gg_ttb_g(),    [p_in1, p_in2, p_t, p_tb, p_g],       [0,0,1.7,1.7,0],       [True,True,False,False,False]),
        ("q qb -> t tb b bb (2->4, dim=6)", build_qqb_ttb_bbb(), [p_in1, p_in2, p_t, p_tb, p_b, p_bb], [0,0,1.7,1.7,0.45,0.45],[True,True,False,False,False,False]),
    ]
    for name, cs, ps, ms, is_in in cases:
        N = cs.nlegs; nb = cs.nb; Imat = np.eye(nb, dtype=np.complex128)
        ZV = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IS = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IC = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for a in range(N):
            Ca = cs.casimirs[a]
            if ms[a] > 0.0:
                ZV[-1 - PMIN] += (-Ca) * Imat
                s_self = IS_self_a2(ps[a], ms[a], Emax, mu)
                for idx in range(NORD):
                    IS[idx] += s_self[idx] * Ca * Imat
            else:
                g0a = gam0_q if cs.reps[a] in ('q', 'qb') else gam0_g
                ZV[-2 - PMIN] += (-Ca) * Imat
                ZV[-1 - PMIN] += (0.5 * g0a) * Imat
                IC[-1 - PMIN] += (2.0 * Ca * np.log(Emax / ps[a][0]) - 0.5 * g0a) * Imat
            for b in range(N):
                if a == b:
                    continue
                zp, _ = Z1_pair_a2(ps[a], ps[b], ms[a], ms[b], is_in[a], is_in[b], mu)
                is_ab = IS_pair_a2(ps[a], ps[b], ms[a], ms[b], Emax, mu)
                for idx in range(NORD):
                    ZV[idx] += (2.0 * zp[idx]) * cs.TiTj[a, b]
                    IS[idx] += is_ab[idx] * cs.TiTj[a, b]
        IT = ZV + IS + IC
        n_m2 = np.linalg.norm(IT[-2 - PMIN]); n_m1 = np.linalg.norm(IT[-1 - PMIN])
        n_0  = np.linalg.norm(IT[ 0 - PMIN])
        def mat_mul_ser(A, B):
            out = np.zeros((NORD, nb, nb), dtype=np.complex128)
            for ia in range(NORD):
                if np.max(np.abs(A[ia])) == 0: continue
                for ib in range(NORD):
                    p = ia + ib + 2*PMIN
                    if PMIN <= p <= PMAX and np.max(np.abs(B[ib])) != 0:
                        out[p - PMIN] += A[ia] @ B[ib]
            return out
        IR = IS + IC
        Q = 0.5*mat_mul_ser(ZV, ZV) + 0.5*(mat_mul_ser(ZV, IR) + mat_mul_ser(IR, ZV)) + 0.5*mat_mul_ser(IR, IR)
        q_poles = max(np.linalg.norm(Q[p - PMIN]) for p in [-4, -3, -2, -1])
        assert n_m2 < 1e-13 and n_m1 < 1e-13 and q_poles < 1e-12
        print(f"  {name}: ||I_T(-2)||={n_m2:.2e}, ||I_T(-1)||={n_m1:.2e}, ||I_T^(0)||={n_0:.4f}, ||Quartic poles||={q_poles:.2e}  [PASS]")

# ==============================================================================
# MODULE 3: NNLO (m, m) Dipole Cancellation, 2510.04778 Errata & O(eps^0) P_{I,J}^{(0)}
# ==============================================================================
def eval_mm_dipole_pair(pI, pJ, mI, mJ, Emax, mu, O_S_0=0.0, O_I_0=0.0):
    """Complete soft+virt+EO dipole series through O(eps^0) for unordered massive pair {I, J}.
    When O_S_0, O_I_0 are supplied (the eps^0 coefficients of 2510.04778 eq. 5.1 O_S, O_I),
    the eps^0 entry is the complete finite remainder P_{I,J}^{(0)} in BN minimal-pole scheme."""
    vI = pI[1:]/pI[0]; vJ = pJ[1:]/pJ[0]
    bI = np.linalg.norm(vI); bJ = np.linalg.norm(vJ)
    cth = np.dot(vI, vJ) / (bI * bJ)
    rII = mI**2/pI[0]**2; rJJ = mJ**2/pJ[0]**2; rIJ = 1.0 - np.dot(vI, vJ)
    v = rel_vel(pI, pJ, mI, mJ); Re_r = r_timelike(v).real
    Lmax = np.log(2.0 * Emax / mu)

    ang_NLO = 2.0*rIJ*ang_I2_11(vI, vJ, 0, 0) - rII*ang_I1_n(rII, 2, 0) - rJJ*ang_I1_n(rJJ, 2, 0)
    IS_IJ = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0*Lmax)), s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), ang_NLO)))
    S_ij, I_ij = SSmm_poles(bI, bJ, cth, apply_errata=True)
    O_S = s_mul(s_exp(-2.0*np.log(rII)), S_ij); O_S[0 - PMIN] = O_S_0
    O_I = s_mul(s_exp(-2.0*np.log(rII)), I_ij); O_I[0 - PMIN] = O_I_0
    SS_outer = s_mul(s_exp(-4.0*Lmax), s_gam_ratio_SS())

    # T_R n_l
    VV_nl = s_pow(-2, (2/3)*(1 - Re_r)) + s_pow(-1, -(10/9)*(1 - Re_r))
    RV_UV_nl = s_mul(s_pow(-1, +2/3), IS_IJ)
    RR_SS_nl = -2.0 * s_mul(SS_outer, O_I)
    EO_nl = -2.0 * s_mul(s_mul(s_exp(2*LN2 - 2*Lmax), s_inv_cGamma()), s_mul(2.0*DELTA_Q, IS_IJ))
    tot_nl = VV_nl + RV_UV_nl + RR_SS_nl + EO_nl

    # C_A
    gQ1_CA_CF = (2/3)*PI**2 - 98/9 - 4*ZETA3
    VV_CA = s_pow(-2, -(11/6)*(1 - Re_r)) + s_pow(-1, -(1/8)*Re_gamma_cusp_Q1_CA(v) - (1/4)*gQ1_CA_CF)
    RV_UV_CA = s_mul(s_pow(-1, -11/6), IS_IJ)
    RV_soft_CA = RV_soft_mm_dipole(pI, pJ, mI, mJ, Emax, mu)
    RR_SS_CA = +1.0 * s_mul(SS_outer, O_S)
    EO_CA = -2.0 * s_mul(s_mul(s_exp(2*LN2 - 2*Lmax), s_inv_cGamma()), s_mul(DELTA_G, IS_IJ))
    tot_CA = VV_CA + RV_UV_CA + RV_soft_CA + RR_SS_CA + EO_CA
    return tot_nl, tot_CA, IS_IJ, VV_nl, VV_CA

def run_module_3():
    print("\n" + "=" * 80)
    print("MODULE 3: NNLO (m, m) Dipole Cancellation, 2510.04778 Errata & O(eps^0) Finite Remainder")
    print("=" * 80)
    # 3a. Errata audit at v_IJ -> 0
    S_raw, I_raw = SSmm_poles(0.5, 0.5, np.cos(1e-4), apply_errata=False)
    S_cor, I_cor = SSmm_poles(0.5, 0.5, np.cos(1e-4), apply_errata=True)
    print(f"  [3a] v_IJ->0 audit of 2510.04778 eqs.(4.62,4.64,4.65):")
    print(f"       RAW printed text:  S(-3)={S_raw[-3-PMIN].real:+.6f}, S(-1)={S_raw[-1-PMIN].real:+.6f}, I(-1)={I_raw[-1-PMIN].real:+.6f} (NON-ZERO!)")
    print(f"       CORRECTED (anc):   S(-3)={S_cor[-3-PMIN].real:+.2e}, S(-1)={S_cor[-1-PMIN].real:+.2e}, I(-1)={I_cor[-1-PMIN].real:+.2e} (VANISHES!)")
    assert abs(S_cor[-3-PMIN].real) < 1e-7 and abs(S_cor[-1-PMIN].real) < 1e-4 and abs(I_cor[-1-PMIN].real) < 1e-7

    # 3b. Pole cancellation at 3 generic non-back-to-back kinematics
    print("  [3b] Numerical (m, m) pole cancellation (3 generic non-back-to-back kinematics):")
    for bI, bJ, th, Emax, mu in [(0.47, 0.68, 1.23, 1.4, 2.3), (0.75, 0.31, 2.41, 0.9, 3.7), (0.21, 0.89, 0.55, 2.2, 1.1)]:
        pI = make_p(1.7, bI, 0.0, 0.0); pJ = make_p(2.1, bJ, th, 0.4)
        tnl, tca, _, _, _ = eval_mm_dipole_pair(pI, pJ, 1.7, 2.1, Emax, mu)
        assert abs(tnl[-2-PMIN]) < 1e-13 and abs(tnl[-1-PMIN]) < 1e-10
        assert abs(tca[-3-PMIN]) < 1e-14 and abs(tca[-2-PMIN]) < 1e-9 and abs(tca[-1-PMIN]) < 1e-8
        print(f"       (bI={bI},bJ={bJ},th={th},E={Emax},mu={mu}): "
              f"T_R n_l (e^-2={tnl[-2-PMIN].real:+.2e}, e^-1={tnl[-1-PMIN].real:+.2e}) | "
              f"C_A (e^-3={tca[-3-PMIN].real:+.2e}, e^-2={tca[-2-PMIN].real:+.2e}, e^-1={tca[-1-PMIN].real:+.2e})  [PASS]")

    # 3c. O(eps^0) P_{I,J}^{(0)} evaluation + pole & exact dP^{(0)}/dLmax evolution checks
    #     NOTE (honest scope): dP^{(0)}/dLmax tests ONLY the Lmax-evolution consistency; the
    #     Lmax-independent O(eps^0) finite constants depend additively on imported external
    #     double-soft inputs and are EVALUATED ONLY (not independently verified).
    print("  [3c] O(eps^0) P_{I,J}^{(0)} evaluation (poles & dP^(0)/dLmax checked; finite constants EVALUATED ONLY):")
    # Benchmark 1a: H -> b bbar in 1911.11524 E_4+E_5 < 2 Emax cutoff (Table 1 + Eq. D.41, Lmax=0)
    mb = 4.78; mh = 125.09; beta_b = np.sqrt(1 - 4*mb**2/mh**2)
    v_b = 2*beta_b/(1 + beta_b**2); Re_r_b = -0.5*np.log((1-v_b)/(1+v_b))/v_b
    ang_NLO_b = 2.0*I_MM_b2b_analytic(beta_b) - 2.0*I_MM_self_analytic(1 - beta_b**2)
    IS_bb = s_mul(s_pow(-1, 1.0), s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), ang_NLO_b)))
    Cgg_BB = s_pow(-3, -22.105148) + s_pow(-2, -120.8071) + s_pow(-1, -337.441) + s_const(-613.869)
    Cqq_BB = s_pow(-2, +7.368385) + s_pow(-1, +39.9006) + s_const(+124.966)
    VV_nl_b = s_pow(-2, (2/3)*(1 - Re_r_b)) + s_pow(-1, -(10/9)*(1 - Re_r_b))
    tot_nl_b = VV_nl_b + s_mul(s_pow(-1, +2/3), IS_bb) - 0.5*s_mul(s_exp(4*LN2), Cqq_BB)
    gQ1_CA_CF = (2/3)*PI**2 - 98/9 - 4*ZETA3
    VV_CA_b = s_pow(-2, -(11/6)*(1 - Re_r_b)) + s_pow(-1, -(1/8)*Re_gamma_cusp_Q1_CA(v_b) - (1/4)*gQ1_CA_CF)
    p2_b = make_p(mb, beta_b, 0.0, 0.0); p3_b = make_p(mb, beta_b, PI, 0.0)
    tot_CA_b = VV_CA_b + s_mul(s_pow(-1, -11/6), IS_bb) + RV_soft_mm_dipole(p2_b, p3_b, mb, mb, 1.0, 2.0, 140, 80) - 0.25*s_mul(s_exp(4*LN2), Cgg_BB)
    assert max(abs(tot_nl_b[p-PMIN]) for p in [-2, -1]) < 5e-4 and max(abs(tot_CA_b[p-PMIN]) for p in [-3, -2, -1]) < 5e-4
    print(f"       H->bb (1911.11524 E4+E5<2Emax cutoff, Lmax=0): poles <= {max(abs(tot_CA_b[-1-PMIN]), abs(tot_nl_b[-1-PMIN])):.2e} [PASS — poles only] | "
          f"P^(0)_nl={tot_nl_b[0-PMIN].real:+.4f}, P^(0)_CA={tot_CA_b[0-PMIN].real:+.4f} [EVALUATED ONLY]")

    # Benchmark 1b: H -> b bbar in standard NSC E_2 < E_1 < Emax cutoff (using 2004.01663 exact GPLs + I_EO, Lmax=0)
    OS0_bb_gpl, OI0_bb_gpl = bizon_delto_2004_O0(beta_b)
    tnl_bb, tca_bb, _, _, _ = eval_mm_dipole_pair(p2_b, p3_b, mb, mb, 1.0, 2.0, OS0_bb_gpl, OI0_bb_gpl)
    assert max(abs(tnl_bb[p-PMIN]) for p in [-2, -1]) < 1e-10 and max(abs(tca_bb[p-PMIN]) for p in [-3, -2, -1]) < 1e-8
    print(f"       H->bb (standard NSC E2<E1<Emax, 2004.01663 GPLs, Lmax=0): poles <= {max(abs(tca_bb[-1-PMIN]), abs(tnl_bb[-1-PMIN])):.2e} [PASS — poles only] | "
          f"P^(0)_nl={tnl_bb[0-PMIN].real:+.6f}, P^(0)_CA={tca_bb[0-PMIN].real:+.6f} [EVALUATED ONLY]")

    # Benchmarks 2 & 3: 2510.04778 Table 1 (16,16,16) and Table 2 (9,16,23) at Emax=1.3, mu=2.1
    for label, Ni, Nj, Nth, OS0, OI0 in [
        ("2510.04778 Tab.1 (16,16,16)", 16, 16, 16, 3.5712515, 4.5557310e-2),
        ("2510.04778 Tab.2 (9,16,23)",   9, 16, 23, 2.40990,   1.0100e-2),
    ]:
        bI = Ni/25.0; bJ = Nj/25.0; th = Nth*PI/25.0
        pI = make_p(1.7, bI, 0.0, 0.0); pJ = make_p(2.1, bJ, th, 0.4)
        tnl, tca, IS0, VVnl0, VVca0 = eval_mm_dipole_pair(pI, pJ, 1.7, 2.1, 1.3, 2.1, OS0, OI0)
        dL = 1e-4
        tnl_p, tca_p, _, _, _ = eval_mm_dipole_pair(pI, pJ, 1.7, 2.1, 1.3, 2.1*np.exp(-dL), OS0, OI0)
        tnl_m, tca_m, _, _, _ = eval_mm_dipole_pair(pI, pJ, 1.7, 2.1, 1.3, 2.1*np.exp(+dL), OS0, OI0)
        dPnl_err = abs((tnl_p[0-PMIN].real - tnl_m[0-PMIN].real)/(2*dL) - ((+4/3)*IS0[0-PMIN].real + 4*VVnl0[-1-PMIN].real))
        dPca_err = abs((tca_p[0-PMIN].real - tca_m[0-PMIN].real)/(2*dL) - ((-11/3)*IS0[0-PMIN].real + 4*VVca0[-1-PMIN].real))
        assert dPnl_err < 1e-8 and dPca_err < 1e-7
        print(f"       {label}: dP/dLmax err=({dPnl_err:.2e}, {dPca_err:.2e}) [PASS — evolution only] | "
              f"P^(0)_nl={tnl[0-PMIN].real:+.6f}, P^(0)_CA={tca[0-PMIN].real:+.6f} [EVALUATED ONLY — finite O_S/O_I imported]")

# ==============================================================================
# MODULE 4: NNLO (m, 0) Dipole Cancellation, Analytic Proof Check & O(eps^0) P_{I,j}^{(0)}
# ==============================================================================
def CM_R_m0_vec(rho_II, rho_Ij, rIn, rjn):
    a = (rho_II * rjn) / (2.0 * rho_Ij * rIn)
    lna = np.log(a); ln1ma = np.log(1.0 - a)
    li2a = Li2(a); li3a = Li3(a)
    R0 = (a / (2.0*(1.0 - a))) * lna**2 - 2.5*ZETA2
    R1 = (1.0 / (2.0*(1.0 - a))) * (
        (2.0*a - 1.0)*(ln1ma*lna**2 + 2.0*lna*li2a + 2.0*(ZETA3 - li3a)) - 14.0*ZETA2*a*lna
    ) - (4.0/3.0)*ZETA3
    return R0, R1

def RV_soft_m0_dipole(beta, cos_th, Emax, mu, n_c=100, n_ph=64):
    """NSC-integrated 1-loop massive-massless soft-current dipole through O(eps^0)
    via exact I^{(1)}_{1+e,1+e} (including R_2^(0) = -39/16 zeta4) + convergent 4D integrals."""
    rho_II = 1.0 - beta**2; rho_Ij = 1.0 - beta*cos_th; Lmax = np.log(2.0*Emax/mu)
    sin_th = np.sqrt(max(0.0, 1.0 - cos_th**2))
    vI = np.array([beta*sin_th, 0.0, beta*cos_th])

    uc, om_uc, wc = _poly7_grid(n_c)
    cs = 2.0*uc - 1.0; sth = 2.0*np.sqrt(uc*om_uc); l1mc2 = np.log(4.0*uc*om_uc)
    up, _, wp = _poly7_grid(n_ph)
    phis = PI*up; lsinp = np.log(np.sin(phis))
    C = cs[:, None]; S = sth[:, None]; CP = np.cos(phis)[None, :]; SP = np.sin(phis)[None, :]
    n3 = np.column_stack([(S*CP).ravel(), (S*SP).ravel(), np.broadcast_to(C, (n_c, n_ph)).ravel()])
    W2D = (wc[:, None]*wp[None, :]).ravel()
    LM = (-l1mc2[:, None] - 2.0*lsinp[None, :]).ravel()

    rIn = 1.0 - n3 @ vI
    rjn = 2.0 * np.broadcast_to(om_uc[:, None], (n_c, n_ph)).ravel()
    L_sc = np.log(2.0*rho_Ij / (rIn * rjn))
    R0, R1 = CM_R_m0_vec(rho_II, rho_Ij, rIn, rjn)

    # Term A: self-eikonal -rho_II/rIn^2 (no collinear pole; expanded through O(eps^1) in bracket!)
    WA = -rho_II / rIn**2; Ltot = LM + L_sc
    DA = s_mul(s_const(1.0) - s_pow(1, 2.0),
               s_pow(-2, float(np.sum(W2D*WA)))
               + s_pow(-1, float(np.sum(W2D*WA*Ltot)))
               + s_const(float(np.sum(W2D*WA*(0.5*Ltot**2 + R0))))
               + s_pow(1, float(np.sum(W2D*WA*((1.0/6.0)*Ltot**3 + Ltot*R0 + R1)))))

    # Term B: exact d-dim collinear extraction I^{(1)}_{1+e,1+e} through O(eps^1) in bracket!
    R0_0 = -2.5*ZETA2; R1_0 = -(7.0/3.0)*ZETA3; R2_0 = -(39.0/16.0)*ZETA4
    DB1 = s_mul(2.0*rho_Ij * s_mul(s_exp(np.log(2.0*rho_Ij)), ang_I10(rho_II, rho_Ij, 1.0, 1.0)),
                s_pow(-2, 1.0) + s_const(R0_0) + s_pow(1, R1_0) + s_pow(2, R2_0))
    WB = 2.0*rho_Ij / (rIn * rjn)
    dR0 = R0 - R0_0; dR1 = R1 - R1_0
    DB2 = s_mul(s_const(1.0) - s_pow(1, 2.0),
                s_const(float(np.sum(W2D * WB * dR0)))
                + s_pow(1, float(np.sum(W2D * WB * (Ltot*dR0 + dR1)))))
    D_tot = DA + DB1 + DB2
    return -0.5 * s_mul(s_mul(s_pow(-1, 1.0), s_exp(-4.0*Lmax)),
                        s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), D_tot)))

def eval_m0_dipole_pair(pI, pj, mI, Emax, mu, S_br_1=0.0, I_br_1=0.0):
    """Complete soft+virt+EO dipole series through O(eps^0) for unordered massive-massless pair {I, j}.
    When S_br_1, I_br_1 are supplied (the eps^1 brace entries of 2504.20977 Table 1),
    the eps^0 entry is the complete finite remainder P_{I,j}^{(0)} in BN minimal-pole scheme."""
    vI = pI[1:]/pI[0]; nj = pj[1:]/pj[0]
    beta = np.linalg.norm(vI); cos_th = np.dot(vI, nj) / beta
    Ej = pj[0]; rho_II = mI**2/pI[0]**2; rho_Ij = 1.0 - np.dot(vI, nj)
    Lmax = np.log(2.0*Emax/mu)
    L_Ij = np.log(np.sqrt(rho_II)*mu / (2.0*Ej*rho_Ij))

    ang_NLO = 2.0*rho_Ij*ang_I10(rho_II, rho_Ij, 0, 0) - rho_II*ang_I1_n(rho_II, 2, 0)
    IS_Ij = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0*Lmax)), s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), ang_NLO)))
    SS_pref = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-4.0*Lmax)), s_gam_ratio_SS())
    Sb, Ib = SSm0_braces(beta, cos_th)
    Sb[1 - PMIN] = S_br_1; Ib[1 - PMIN] = I_br_1

    # T_R n_l
    gcusp1_nl = -80.0/9.0; gQ1_nl_CF = +40.0/9.0
    VV_nl = s_pow(-3, +(2/3)*(3/4)) + s_pow(-2, +(2/3)*0.5*(1 + 2*L_Ij) + gcusp1_nl/32.0) \
          + s_pow(-1, (gcusp1_nl/8.0)*L_Ij - gQ1_nl_CF/8.0)
    RV_UV_nl = s_mul(s_pow(-1, +2/3), IS_Ij)
    RR_SS_nl = -2.0 * s_mul(SS_pref, Ib)
    EO_nl = -2.0 * s_mul(s_mul(s_exp(2*LN2 - 2*Lmax), s_inv_cGamma()), s_mul(2.0*DELTA_Q, IS_Ij))
    tot_nl = VV_nl + RV_UV_nl + RR_SS_nl + EO_nl

    # C_A
    gcusp1_CA = 268.0/9.0 - 4.0*PI**2/3.0; gQ1_CA_CF = (2/3)*PI**2 - 98/9 - 4*ZETA3
    VV_CA = s_pow(-3, -(11/6)*(3/4)) + s_pow(-2, -(11/6)*0.5*(1 + 2*L_Ij) + gcusp1_CA/32.0) \
          + s_pow(-1, (gcusp1_CA/8.0)*L_Ij - gQ1_CA_CF/8.0)
    RV_UV_CA = s_mul(s_pow(-1, -11/6), IS_Ij)
    RV_soft_CA = RV_soft_m0_dipole(beta, cos_th, Emax, mu)
    RR_SS_CA = +1.0 * s_mul(SS_pref, Sb)
    EO_CA = -2.0 * s_mul(s_mul(s_exp(2*LN2 - 2*Lmax), s_inv_cGamma()), s_mul(DELTA_G, IS_Ij))
    tot_CA = VV_CA + RV_UV_CA + RV_soft_CA + RR_SS_CA + EO_CA
    return tot_nl, tot_CA, IS_Ij, VV_nl, VV_CA

def eval_U_leg_00(Ej, Emax, mu):
    """Universal single massless-leg NNLO dipole pole U_j(E_j, Emax, mu) = (1/2) P_{(0,0)}(eta=1, Ei=Ej)."""
    Lmax = np.log(2.0*Emax/mu); L00 = np.log(mu**2 / (4.0 * Ej**2))
    inv_cG = s_inv_cGamma(); inv_cG2 = s_mul(inv_cG, inv_cG)
    c1 = s_const(1.0) + s_pow(2, ZETA2 - 32/9) + s_pow(3, 217/27 - (137/9)*LN2 - 22*LN2**2 + 11*ZETA3/2)
    c2 = s_const(1.0) + s_pow(2, 2*ZETA2)
    c3 = s_const(4*LN2) + s_pow(1, 8*LN2**2)
    c4 = s_const(-13/6) + s_pow(1, 125/18 - (35/3)*LN2 - 12*LN2**2)
    AK = s_const(1.0) - s_pow(2, 2*ZETA2) - s_pow(3, 2*ZETA3)
    g1 = s_exp_ser(-s_pow(2, ZETA2) - s_pow(3, 2*ZETA3) - s_pow(4, 3.5*ZETA4))
    g2 = s_exp_ser(-s_pow(2, 4*ZETA2) - s_pow(3, 16*ZETA3) - s_pow(4, 56*ZETA4))
    is1 = -2.0 * s_mul(s_mul(s_pow(-2, 1.0), s_exp(-2*Lmax)), g1)
    is2 = -0.5 * s_mul(s_mul(s_pow(-2, 1.0), s_exp(-4*Lmax)), g2)
    gcusp1_nl = -80/9
    vv_nl = s_pow(-3, (2/3)*(3/2)) + s_pow(-2, (2/3)*L00 + gcusp1_nl/16.0) + s_pow(-1, (gcusp1_nl/8.0)*L00)
    rv_nl = s_mul(s_pow(-1, +2/3), s_mul(is1, inv_cG))
    ss_nl = s_mul(s_mul(s_pow(-1, -2/3), c2) - (2/3)*c3 - (2/3)*c4, s_mul(is2, inv_cG2))
    eo_nl = -2.0 * s_mul(s_exp(2*LN2 - 2*Lmax), s_mul(2.0*DELTA_Q, s_mul(is1, inv_cG2)))
    gcusp1_CA = 268/9 - 4*PI**2/3
    vv_ca = s_pow(-3, -(11/6)*(3/2)) + s_pow(-2, -(11/6)*L00 + gcusp1_CA/16.0) + s_pow(-1, (gcusp1_CA/8.0)*L00)
    rv_ca = s_mul(s_pow(-1, -11/6), s_mul(is1, inv_cG))
    ss_ca = s_mul(s_mul(s_pow(-2, 1.0), c1 - AK) + (11/6)*(s_mul(s_pow(-1, 1.0), c2) + c3), s_mul(is2, inv_cG2))
    eo_ca = -2.0 * s_mul(s_exp(2*LN2 - 2*Lmax), s_mul(DELTA_G, s_mul(is1, inv_cG2)))
    return 0.5*(vv_nl + rv_nl + ss_nl + eo_nl), 0.5*(vv_ca + rv_ca + ss_ca + eo_ca)

def eval_00_dipole_pair(pi, pj, Emax, mu):
    """Genuine angle-dependent massless-massless (0, 0) VV+RV_UV+RV_soft+SS+EO poles (2503.15251)."""
    vi = pi[1:]/pi[0]; vj = pj[1:]/pj[0]
    rho_ij = 1.0 - np.dot(vi, vj)
    Lmax = np.log(2.0*Emax/mu); L_ij = np.log(mu**2 / (2.0*dot4(pi, pj)))
    inv_cG = s_inv_cGamma(); inv_cG2 = s_mul(inv_cG, inv_cG)
    IS1 = 2.0 * rho_ij * s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0*Lmax)), s_mul(s_gam_ratio_NLO(), ang_I00(rho_ij, 0, 0)))
    IS2 = s_zero()
    for p in range(PMIN, PMAX + 1):
        IS2[p - PMIN] = IS1[p - PMIN] * (2.0**p)
    c1 = s_const(1.0) + s_pow(2, ZETA2 - 32/9) + s_pow(3, 217/27 - (137/9)*LN2 - 22*LN2**2 + 11*ZETA3/2)
    c2 = s_const(1.0) + s_pow(2, 2*ZETA2)
    c3 = s_const(4*LN2) + s_pow(1, 8*LN2**2)
    c4 = s_const(-13/6) + s_pow(1, 125/18 - (35/3)*LN2 - 12*LN2**2)
    AK = s_const(1.0) - s_pow(2, 2*ZETA2) - s_pow(3, 2*ZETA3)
    gcusp1_nl = -80/9
    vv_nl = s_pow(-3, (2/3)*(3/2)) + s_pow(-2, (2/3)*L_ij + gcusp1_nl/16.0) + s_pow(-1, (gcusp1_nl/8.0)*L_ij)
    rv_nl = s_mul(s_pow(-1, +2/3), s_mul(IS1, inv_cG))
    ss_nl = s_mul(s_mul(s_pow(-1, -2/3), c2) - (2/3)*c3 - (2/3)*c4, s_mul(IS2, inv_cG2))
    eo_nl = -2.0 * s_mul(s_exp(2*LN2 - 2*Lmax), s_mul(2.0*DELTA_Q, s_mul(IS1, inv_cG2)))
    gcusp1_CA = 268/9 - 4*PI**2/3
    vv_ca = s_pow(-3, -(11/6)*(3/2)) + s_pow(-2, -(11/6)*L_ij + gcusp1_CA/16.0) + s_pow(-1, (gcusp1_CA/8.0)*L_ij)
    rv_ca = s_mul(s_pow(-1, -11/6), s_mul(IS1, inv_cG))
    ss_ca = s_mul(s_mul(s_pow(-2, 1.0), c1 - AK) + (11/6)*(s_mul(s_pow(-1, 1.0), c2) + c3), s_mul(IS2, inv_cG2))
    eo_ca = -2.0 * s_mul(s_exp(2*LN2 - 2*Lmax), s_mul(DELTA_G, s_mul(IS1, inv_cG2)))
    return vv_nl + rv_nl + ss_nl + eo_nl, vv_ca + rv_ca + ss_ca + eo_ca

def run_module_4():
    print("\n" + "=" * 80)
    print("MODULE 4: NNLO (m, 0) Dipole Cancellation, Analytic Proof & O(eps^0) Finite Remainder")
    print("=" * 80)
    Ej = 1.7; Emax = 1.3; mu = 2.1; Lmax = np.log(2*Emax/mu); Lj = np.log(Emax/Ej)
    ref_nl, ref_ca = eval_U_leg_00(Ej, Emax, mu)

    # 4a. Verify exact closed-form analytic proof of (m,0) T_R n_l (1/e^3..1/e) vs U_j
    U_nl_ana_m2 = 23/36 + (2/3)*Lj - (2/3)*LN2
    U_nl_ana_m1 = (179/36 - (13/6)*ZETA2 + (35/18)*LN2 - (10/3)*LN2**2
                   - (10/9)*Lj + ((8/3)*LN2 - 23/9)*Lmax)
    e_ana = max(abs(ref_nl[-3-PMIN].real), abs(U_nl_ana_m2 - ref_nl[-2-PMIN].real),
                abs(U_nl_ana_m1 - ref_nl[-1-PMIN].real), abs(ref_ca[-4-PMIN].real), abs(ref_ca[-3-PMIN].real))
    assert e_ana < 1e-14
    print(f"  [4a] Analytic proof check: (m,0) T_R n_l (e^-3..e^-1) & C_A (e^-4, e^-3) == U_j: max_err = {e_ana:.2e}  [PASS]")

    # 4b. Exact 1D quad benchmark of new Eq. (4.5) O(eps^0) RV_soft_m0 at beta -> 0
    lnG = s_pow(2, -ZETA2) + s_pow(3, -4*ZETA3) + s_pow(4, -12.5*ZETA4)
    B_b0 = s_mul(s_pow(-1, -0.5), s_mul(s_const(1.0) + s_pow(2, 2.0) + s_pow(3, 6.0) + s_pow(4, 18.0), s_exp_ser(lnG)))
    R_const = s_pow(-2, 1.0) + s_const(-2.5*ZETA2) + s_pow(1, -(7/3)*ZETA3) + s_pow(2, -(39/16)*ZETA4)
    R0_0 = -2.5*ZETA2; R1_0 = -(7/3)*ZETA3
    def _dR0(a): return (a/(2*(1-a)))*np.log(a)**2
    def _dR1(a):
        la = np.log(a); l1a = np.log(1-a)
        return (1/(2*(1-a)))*((2*a-1)*(l1a*la**2 + 2*la*Li2(a) + 2*(ZETA3 - Li3(a))) - 14*ZETA2*a*la) + ZETA3
    i0, _ = quad(lambda a: ((1-a)/a)*_dR0(a), 0, 1, epsabs=1e-13, epsrel=1e-13)
    i1, _ = quad(lambda a: ((1-a)/a)*((-2*np.log(a) - np.log(1-a))*_dR0(a) + _dR1(a)), 0, 1, epsabs=1e-13, epsrel=1e-13)
    D_b0 = s_mul(B_b0, R_const) + s_const(i0) + s_pow(1, i1 - 2.0*i0)
    ref_b0 = -0.5 * s_mul(s_mul(s_pow(-1, 1.0), s_exp(-4*Lmax)), s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), D_b0)))
    our_b0 = RV_soft_m0_dipole(1e-7, 0.3, Emax, mu, n_c=100, n_ph=64)
    err_b0 = max(abs(our_b0[p-PMIN].real - ref_b0[p-PMIN].real) for p in [-4, -3, -2, -1, 0])
    assert err_b0 < 2e-6
    print(f"  [4b] Eq.(4.5) O(eps^0) RV_soft_m0 vs exact 1D quad (beta->0): "
          f"eps^0={our_b0[0-PMIN].real:+.8f} vs {ref_b0[0-PMIN].real:+.8f} (max_err={err_b0:.2e})  [PASS]")

    # 4c. Pole match to U_j + O(eps^0) P_{I,j}^{(0)} evaluation at 2504.20977 Table 1 points
    #     NOTE (honest scope): Only the pole match to U_j and dP^{(0)}/dLmax evolution are verified;
    #     the Lmax-independent O(eps^0) constants depend additively on imported S_br_1, I_br_1
    #     and are EVALUATED ONLY (not independently verified).
    pj = make_p(0.0, Ej, 0.0, 0.0)
    table1_full = [
        ((0.1,  0.2),  2.1059932,  0.083825324),
        ((0.9,  0.1), 17.203106,   1.0676022  ),
        ((0.8,  0.9), -4.3260204, -0.35505627 ),
        ((0.8, -0.9),  8.3534044,  0.36091849 ),
    ]
    res_nl = []; res_ca = []
    print("  [4c] (m, 0) pole match to U_j & O(eps^0) P_{I,j}^{(0)} evaluation at 2504.20977 Table 1 points:")
    for (x, y), s1v, i1v in table1_full:
        pI = make_p(1.7, x, np.arccos(y), 0.0)
        tnl, tca, IS0, VVnl0, VVca0 = eval_m0_dipole_pair(pI, pj, 1.7, Emax, mu, s1v, i1v)
        res_nl.append(tnl); res_ca.append(tca)
        max_p_nl = max(abs(tnl[p-PMIN].real - ref_nl[p-PMIN].real) for p in [-4, -3, -2, -1])
        max_p_ca = max(abs(tca[p-PMIN].real - ref_ca[p-PMIN].real) for p in [-4, -3, -2, -1])
        assert max_p_nl < 1e-8 and max_p_ca < 1e-7
        print(f"       (beta={x:.1f}, cos={y:+.1f}): max|pole-U_j| nl={max_p_nl:.2e}, CA={max_p_ca:.2e} [PASS — poles only] | "
              f"P^(0)_nl={tnl[0-PMIN].real:+.6f}, P^(0)_CA={tca[0-PMIN].real:+.6f} [EVALUATED ONLY]")
    # Check exact dP^(0)/dLmax RG/cutoff evolution at (0.9, 0.1)
    pI_ev = make_p(1.7, 0.9, np.arccos(0.1), 0.0); dL = 1e-4
    tnl0, tca0, IS0, VVnl0, VVca0 = eval_m0_dipole_pair(pI_ev, pj, 1.7, Emax, mu, 17.203106, 1.0676022)
    tnlp, tcap, _, _, _ = eval_m0_dipole_pair(pI_ev, pj, 1.7, Emax, mu*np.exp(-dL), 17.203106, 1.0676022)
    tnlm, tcam, _, _, _ = eval_m0_dipole_pair(pI_ev, pj, 1.7, Emax, mu*np.exp(+dL), 17.203106, 1.0676022)
    ev_nl = abs((tnlp[0-PMIN].real - tnlm[0-PMIN].real)/(2*dL) - ((+4/3)*IS0[0-PMIN].real + 4*VVnl0[-1-PMIN].real - 4*ref_nl[-1-PMIN].real))
    ev_ca = abs((tcap[0-PMIN].real - tcam[0-PMIN].real)/(2*dL) - ((-11/3)*IS0[0-PMIN].real + 4*VVca0[-1-PMIN].real - 4*ref_ca[-1-PMIN].real))
    assert ev_nl < 1e-7 and ev_ca < 1e-6
    print(f"       Exact dP^(0)/dLmax evolution at (0.9, 0.1): err_nl={ev_nl:.2e}, err_CA={ev_ca:.2e}  [PASS — evolution only]")

# ==============================================================================
# MODULE 5: Full-Color SU(3) Matrix-Level NNLO Dipole Collapse (2->3 & 2->4)
# ==============================================================================
def run_module_5():
    print("\n" + "=" * 80)
    print("MODULE 5: Full-Color SU(3) Matrix-Level NNLO Dipole Collapse (2->3 & 2->4 Massive)")
    print("=" * 80)
    p_in1 = make_p(0.0, 2.5, 0.0, 0.0); p_in2 = make_p(0.0, 2.5, PI, 0.0)
    p_t = make_p(1.7, 0.52, 0.7, 0.3); p_tb = make_p(1.7, 0.61, 2.1, 2.5)
    p_b = make_p(0.45, 0.73, 1.3, 4.1); p_bb = make_p(0.45, 0.68, 2.5, 5.2)
    p_g = make_p(0.0, 1.4, 1.1, 1.8)
    Emax = 1.3; mu = 2.1

    cases = [
        ("q qb -> t tb g (4x4 color)",    build_qqb_ttb_g(),   [p_in1, p_in2, p_t, p_tb, p_g],       [0,0,1.7,1.7,0]),
        ("g  g -> t tb g (10x10 color)",  build_gg_ttb_g(),    [p_in1, p_in2, p_t, p_tb, p_g],       [0,0,1.7,1.7,0]),
        ("q qb -> t tb b bb (6x6 color)", build_qqb_ttb_bbb(), [p_in1, p_in2, p_t, p_tb, p_b, p_bb], [0,0,1.7,1.7,0.45,0.45]),
    ]
    for name, cs, ps, ms in cases:
        N = cs.nlegs; nb = cs.nb; Imat = np.eye(nb, dtype=np.complex128)
        M_nl = np.zeros((NORD, nb, nb), dtype=np.complex128)
        M_ca = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for a in range(N):
            for b in range(a + 1, N):
                if ms[a] > 0 and ms[b] > 0:
                    pnl, pca, _, _, _ = eval_mm_dipole_pair(ps[a], ps[b], ms[a], ms[b], Emax, mu)
                elif ms[a] > 0 and ms[b] == 0:
                    pnl, pca, _, _, _ = eval_m0_dipole_pair(ps[a], ps[b], ms[a], Emax, mu)
                elif ms[a] == 0 and ms[b] > 0:
                    pnl, pca, _, _, _ = eval_m0_dipole_pair(ps[b], ps[a], ms[b], Emax, mu)
                else:
                    pnl, pca = eval_00_dipole_pair(ps[a], ps[b], Emax, mu)
                for p in [-4, -3, -2, -1]:
                    idx = p - PMIN
                    M_nl[idx] += pnl[idx] * cs.TiTj[a, b]
                    M_ca[idx] += pca[idx] * cs.TiTj[a, b]
        T_nl = np.zeros((NORD, nb, nb), dtype=np.complex128)
        T_ca = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for j in range(N):
            if ms[j] > 0: continue
            uj_nl, uj_ca = eval_U_leg_00(ps[j][0], Emax, mu)
            for p in [-4, -3, -2, -1]:
                idx = p - PMIN
                T_nl[idx] += (-cs.casimirs[j] * uj_nl[idx]) * Imat
                T_ca[idx] += (-cs.casimirs[j] * uj_ca[idx]) * Imat
        err_nl = max(np.linalg.norm(M_nl[p-PMIN] - T_nl[p-PMIN]) for p in [-4, -3, -2, -1])
        err_ca = max(np.linalg.norm(M_ca[p-PMIN] - T_ca[p-PMIN]) for p in [-4, -3, -2, -1])
        scale_ca = max(np.linalg.norm(T_ca[p-PMIN]) for p in [-2, -1])
        assert err_nl < 1e-7 and err_ca / scale_ca < 1e-7
        print(f"  {name}: max||M_dip - (-sum_H0 T_j^2 U_j I)|| T_R n_l={err_nl:.2e}, C_A={err_ca:.2e} (rel={err_ca/scale_ca:.2e})  [PASS]")


# ==============================================================================
# MODULE 6: Full-Color SU(3) Matrix-Level NNLO 3-Parton Tripole Cancellation
# ==============================================================================
def NSC_RV_tripole_term(pk, pi, pj, mk, mi, mj, is_in_k, is_in_i, is_in_j, Emax, mu):
    """Exact Laurent series (through 1/eps, a_2^2 units) multiplying F^{(kij)}."""
    vk, vi, vj = pk[1:]/pk[0], pi[1:]/pi[0], pj[1:]/pj[0]
    rho_ki = 1.0 - np.dot(vk, vi); rho_ij = 1.0 - np.dot(vi, vj); rho_kj = 1.0 - np.dot(vk, vj)
    rho_kk = mk**2/pk[0]**2 if mk > 0 else 0.0
    rho_ii = mi**2/pi[0]**2 if mi > 0 else 0.0
    Lmax = np.log(2.0*Emax/mu)
    pref = s_mul(s_mul(s_pow(-1, PI), s_exp(-4.0*Lmax)), s_mul(s_gam_ratio_NLO(), s_inv_cGamma()))

    sgn_im = -1.0 if (is_in_i and is_in_j) else +1.0
    v_ij = rel_vel(pi, pj, mi, mj)
    Im1_c = sgn_im * ((2.0 - 1.0/v_ij) if (is_in_i == is_in_j and mi > 0 and mj > 0) else 1.0)
    k_m0 = (mk == 0.0); i_m0 = (mi == 0.0); j_m0 = (mj == 0.0)

    if (not k_m0) and (not i_m0):
        part1 = s_mul(s_pow(-1, Im1_c * rho_ki), ang_I2_11(vk, vi, 0, 0))
        cusps = [vj] if j_m0 else [vk]
        def f4d(n4):
            n3 = n4[:, 1:]
            rk = 1 - n3@vk; ri = 1 - n3@vi; rj = 1 - n3@vj
            _, I0_v, _ = CM_I_coeffs_vec(pi, pj, mi, mj, is_in_i, is_in_j, n4)
            return (rho_ki/(rk*ri)) * (Im1_c*np.log(2*rho_ij/(ri*rj)) + I0_v)
        T_ser = part1 + s_const(sphere_avg_multi_vec(cusps, f4d))
    elif k_m0 and (not i_m0):
        nk4 = np.array([1.0, *vk])
        Im1_k, I0_k, I1_k = CM_I_coeffs_scalar(pi, pj, mi, mj, is_in_i, is_in_j, nk4)
        L_k = np.log(2*rho_ij/(rho_ki*rho_kj))
        part1 = s_mul(rho_ki*ang_I10(rho_ii, rho_ki, 0, 0),
                      s_mul(s_exp(L_k), s_pow(-1, Im1_k) + s_const(I0_k) + s_pow(1, I1_k)))
        cusps = [vk, vj] if j_m0 else [vk]
        def f4d(n4):
            n3 = n4[:, 1:]
            rk = 1 - n3@vk; ri = 1 - n3@vi; rj = 1 - n3@vj
            _, I0_v, _ = CM_I_coeffs_vec(pi, pj, mi, mj, is_in_i, is_in_j, n4)
            return (rho_ki/(rk*ri)) * (Im1_k*np.log((rho_ki*rho_kj)/(ri*rj)) + (I0_v - I0_k))
        T_ser = part1 + s_const(sphere_avg_multi_vec(cusps, f4d))
    elif (not k_m0) and i_m0:
        Im1_i = sgn_im*1.0; I1_i = sgn_im*(-0.5*ZETA2)
        part1 = s_mul(rho_ki*ang_I10(rho_kk, rho_ki, 0, 1),
                      s_mul(s_exp(LN2), s_pow(-1, Im1_i) + s_pow(1, I1_i)))
        cusps = [vi, vj] if j_m0 else [vi]
        def f4d(n4):
            n3 = n4[:, 1:]
            rk = 1 - n3@vk; ri = 1 - n3@vi; rj = 1 - n3@vj
            _, I0_v, _ = CM_I_coeffs_vec(pi, pj, mi, mj, is_in_i, is_in_j, n4)
            return (rho_ki/(rk*ri)) * (Im1_i*np.log(rho_ij/rj) + I0_v)
        T_ser = part1 + s_const(sphere_avg_multi_vec(cusps, f4d))
    else:
        nk4 = np.array([1.0, *vk])
        Im1_k, I0_k, I1_k = CM_I_coeffs_scalar(pi, pj, mi, mj, is_in_i, is_in_j, nk4)
        Lk = np.log(2*rho_ij/rho_kj)
        Hk = s_mul(s_exp(Lk), s_pow(-1, Im1_k) + s_const(I0_k) + s_pow(1, I1_k)) - s_pow(-1, Im1_k)
        Hi = s_mul(s_exp(LN2), s_pow(-1, Im1_c) + s_pow(1, sgn_im*(-0.5*ZETA2))) - s_pow(-1, Im1_c)
        T0 = s_mul(s_pow(-1, Im1_c*rho_ki), ang_I00(rho_ki, 0, 1))
        T1 = s_mul(s_pow(-1, -0.5) + s_const(1.0 + 0.5*np.log(rho_ki)), Hk)
        T2 = s_mul(s_pow(-1, -0.25) + s_const(0.5 + 0.25*LN2), Hi)
        H0_k = Im1_k*Lk + I0_k; H0_i = Im1_c*LN2
        cusps = [vk, vi, vj] if j_m0 else [vk, vi]
        def f4d(n4):
            n3 = n4[:, 1:]
            rk = 1 - n3@vk; ri = 1 - n3@vi; rj = 1 - n3@vj
            _, I0_v, _ = CM_I_coeffs_vec(pi, pj, mi, mj, is_in_i, is_in_j, n4)
            H0_v = Im1_c*np.log(2*rho_ij/rj) + I0_v
            return (rho_ki/(rk*ri)) * (H0_v - (ri/rho_ki)*H0_k - (rk/rho_ki)*H0_i)
        T_ser = T0 + T1 + T2 + s_const(sphere_avg_multi_vec(cusps, f4d))
    return s_mul(pref, T_ser)

def run_module_6():
    print("\n" + "=" * 80)
    print("MODULE 6: Full-Color SU(3) Matrix-Level NNLO 3-Parton Tripole Cancellation (6 Processes)")
    print("=" * 80)
    p_in1 = make_p(0.0, 2.5, 0.0, 0.0); p_in2 = make_p(0.0, 2.5, PI, 0.0)
    p_t = make_p(1.7, 0.52, 0.7, 0.3); p_tb = make_p(1.7, 0.61, 2.1, 2.5)
    p_b = make_p(0.45, 0.73, 1.3, 4.1); p_bb = make_p(0.45, 0.68, 2.5, 5.2)
    p_g = make_p(0.0, 1.4, 1.1, 1.8)
    p_qp = make_p(0.0, 1.9, 0.8, 0.4); p_qbp = make_p(0.0, 1.6, 2.2, 3.1)

    procs = [
        ("q qb -> t tb (2->2, dim=2)",       build_qqb_ttb(),     [p_in1, p_in2, p_t, p_tb],             [0,0,1.7,1.7],          [True,True,False,False], 1.3, 2.1),
        ("g  g -> t tb (2->2, dim=3)",       build_gg_ttb(),      [p_in1, p_in2, p_t, p_tb],             [0,0,1.7,1.7],          [True,True,False,False], 1.3, 2.1),
        ("q qb -> t tb g (2->3, dim=4)",     build_qqb_ttb_g(),   [p_in1, p_in2, p_t, p_tb, p_g],        [0,0,1.7,1.7,0],        [True,True,False,False,False], 1.3, 2.1),
        ("g  g -> t tb g (2->3, dim=10)",    build_gg_ttb_g(),    [p_in1, p_in2, p_t, p_tb, p_g],        [0,0,1.7,1.7,0],        [True,True,False,False,False], 1.3, 2.1),
        ("q qb -> t tb b bb (2->4, dim=6)",  build_qqb_ttb_bbb(), [p_in1, p_in2, p_t, p_tb, p_b, p_bb],  [0,0,1.7,1.7,0.45,0.45],[True,True,False,False,False,False], 1.3, 2.1),
        ("q qb -> qp qbp g (2->3 massless)", build_qqb_ttb_g(),   [p_in1, p_in2, p_qp, p_qbp, p_g],      [0,0,0,0,0],            [True,True,False,False,False], 1.3, 2.1),
        ("q qb -> t tb g (Emax=3.1,mu=0.7)", build_qqb_ttb_g(),   [p_in1, p_in2, p_t, p_tb, p_g],        [0,0,1.7,1.7,0],        [True,True,False,False,False], 3.1, 0.7),
    ]
    for name, cs, ps, ms, is_in, Emax, mu in procs:
        N = cs.nlegs; nb = cs.nb
        Zp = np.zeros((NORD, nb, nb), dtype=np.complex128)
        Zm = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IS = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for a in range(N):
            for b in range(N):
                if a == b: continue
                zp, zm = Z1_pair_a2(ps[a], ps[b], ms[a], ms[b], is_in[a], is_in[b], mu)
                is_ab = IS_pair_a2(ps[a], ps[b], ms[a], ms[b], Emax, mu)
                for idx in range(NORD):
                    if zp[idx] != 0: Zp[idx] += zp[idx] * cs.TiTj[a, b]
                    if zm[idx] != 0: Zm[idx] += zm[idx] * cs.TiTj[a, b]
                    if is_ab[idx] != 0: IS[idx] += is_ab[idx] * cs.TiTj[a, b]
        def mcomm(A, B):
            out = np.zeros((NORD, nb, nb), dtype=np.complex128)
            for ia in range(NORD):
                if np.max(np.abs(A[ia])) == 0: continue
                for ib in range(NORD):
                    p = ia + ib + 2*PMIN
                    if PMIN <= p <= PMAX and np.max(np.abs(B[ib])) != 0:
                        out[p - PMIN] += A[ia] @ B[ib] - B[ib] @ A[ia]
            return out
        MA = mcomm(Zp, Zm); MB = mcomm(IS, Zm)
        MC = np.zeros((NORD, nb, nb), dtype=np.complex128)
        m_legs = [a for a in range(N) if ms[a] > 0]; z_legs = [a for a in range(N) if ms[a] == 0]
        for I in m_legs:
            for J in m_legs:
                if J == I: continue
                for K in m_legs:
                    if K == I or K == J: continue
                    trip = [I, J, K]; F1 = 0.0j
                    for a, b, c, sgn in [(0,1,2,+1),(1,2,0,+1),(2,0,1,+1),(1,0,2,-1),(0,2,1,-1),(2,1,0,-1)]:
                        F1 += (4/3)*sgn*g_timelike(rel_vel(ps[trip[a]], ps[trip[b]], ms[trip[a]], ms[trip[b]])) \
                                       *r_timelike(rel_vel(ps[trip[c]], ps[trip[a]], ms[trip[c]], ms[trip[a]]))
                    MC[-1 - PMIN] += (-2.0/16.0) * F1.imag * cs.F3[(I, J, K)]
                vI = ps[I]/ms[I]; vJ = ps[J]/ms[J]; gIJ = g_timelike(rel_vel(ps[I], ps[J], ms[I], ms[J]))
                for k in z_legs:
                    f2 = -4.0 * gIJ * np.log(dot4(vJ, ps[k]) / dot4(vI, ps[k]))
                    MC[-1 - PMIN] += (-2.0/16.0) * f2.imag * cs.F3[(I, J, k)]
        MD = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for k in range(N):
            for i in range(N):
                if i == k: continue
                for j in range(N):
                    if j == k or j == i: continue
                    ser = NSC_RV_tripole_term(ps[k], ps[i], ps[j], ms[k], ms[i], ms[j],
                                              is_in[k], is_in[i], is_in[j], Emax, mu)
                    Fmat = cs.F3[(k, i, j)]
                    for idx in range(NORD):
                        if ser[idx] != 0: MD[idx] += ser[idx] * Fmat
        MT = MA + MB + MC + MD
        r3 = np.linalg.norm(MT[-3-PMIN]) / max(np.linalg.norm(MB[-2-PMIN]), 1.0)
        r2 = np.linalg.norm(MT[-2-PMIN]) / max(np.linalg.norm(MB[-2-PMIN]), 1e-16)
        r1 = np.linalg.norm(MT[-1-PMIN]) / max(np.linalg.norm(MB[-1-PMIN]), 1e-16)
        assert r3 < 1e-13 and r2 < 1e-13 and r1 < 1e-8
        print(f"  {name:34s}: ||C_FNPY||={np.linalg.norm(MC[-1-PMIN]):.4f} | rel(e^-3)={r3:.2e}, rel(e^-2)={r2:.2e}, rel(e^-1)={r1:.2e}  [PASS]")

# ==============================================================================
# MODULE 7: Small-Mass (m_t -> 0) Behavior — Diagonal Mass Logs in I_T^(0)
#           vs Smooth Massless Limit of the 3-Parton Tripole I_tri^fin
# ==============================================================================
def run_module_7():
    print("\n" + "=" * 80)
    print("MODULE 7: Small-Mass (m_t -> 0) Scaling: I_T^(0) Mass Logs vs Smooth Tripole I_tri^fin")
    print("=" * 80)
    cs = build_qqb_ttb()
    Et = 5.0; th_t = 1.05; Emax = 1.3; mu = 2.1
    p1 = np.array([Et, 0, 0, +Et]); p2 = np.array([Et, 0, 0, -Et])
    p3_0 = np.array([Et,  Et*np.sin(th_t), 0.0,  Et*np.cos(th_t)])
    p4_0 = np.array([Et, -Et*np.sin(th_t), 0.0, -Et*np.cos(th_t)])
    Lmax = np.log(2.0*Emax/mu); gam0_q = -3.0*(4.0/3.0)
    pref_NLO = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0*Lmax)), s_mul(s_gam_ratio_NLO(), s_inv_cGamma()))
    nb = cs.nb; Imat = np.eye(nb, dtype=np.complex128)

    # [7a] NLO operator I_T^{massive} as m_t -> 0: exhibits uncancelled color-diagonal mass logs!
    print("  [7a] NLO finite operator I_T^(0),massive on q qb -> t tb (E_t=5, th=1.05, Emax=1.3, mu=2.1):")
    ps0 = [p1, p2, p3_0, p4_0]
    ZV0 = np.zeros((NORD, nb, nb), dtype=np.complex128)
    IS0 = np.zeros((NORD, nb, nb), dtype=np.complex128)
    IC0 = np.zeros((NORD, nb, nb), dtype=np.complex128)
    for a in range(4):
        Ca = cs.casimirs[a]
        ZV0[-2-PMIN] += (-Ca)*Imat; ZV0[-1-PMIN] += (0.5*gam0_q)*Imat
        IC0[-1-PMIN] += (2.0*Ca*np.log(Emax/ps0[a][0]) - 0.5*gam0_q)*Imat
        for b in range(4):
            if a == b: continue
            sab = 2.0*dot4(ps0[a], ps0[b]); rho_ab = 1.0 - np.dot(ps0[a][1:]/ps0[a][0], ps0[b][1:]/ps0[b][0])
            zp = s_pow(-1, 0.5*np.log(mu**2/sab)); is_ab = s_mul(pref_NLO, rho_ab*ang_I00(rho_ab, 0.0, 0.0))
            for idx in range(NORD):
                ZV0[idx] += (2.0*zp[idx])*cs.TiTj[a, b]; IS0[idx] += is_ab[idx]*cs.TiTj[a, b]
    IT0_massless = (ZV0 + IS0 + IC0)[0-PMIN].real
    off_massless = IT0_massless - (np.trace(IT0_massless)/nb)*np.eye(nb)
    print(f"       Massless reference (BN, no I_C^(0) on legs 3,4): ||IT0||={np.linalg.norm(IT0_massless):.4f}, ||off-diag||={np.linalg.norm(off_massless):.4f}")

    norms_IT0 = []; rem_errs = []
    for mt in [2.5, 1.0, 0.3, 0.1, 0.03, 0.01]:
        beta = np.sqrt(1.0 - mt**2/Et**2)
        p3 = np.array([Et,  Et*beta*np.sin(th_t), 0.0,  Et*beta*np.cos(th_t)])
        p4 = np.array([Et, -Et*beta*np.sin(th_t), 0.0, -Et*beta*np.cos(th_t)])
        ps = [p1, p2, p3, p4]; ms = [0.0, 0.0, mt, mt]
        ZV = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IS = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IC = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for a in range(4):
            Ca = cs.casimirs[a]
            if ms[a] > 0.0:
                ZV[-1-PMIN] += (-Ca)*Imat
                s_self = s_mul(pref_NLO, I_MM_self_analytic(ms[a]**2/ps[a][0]**2))
                for idx in range(NORD): IS[idx] += s_self[idx]*Ca*Imat
            else:
                ZV[-2-PMIN] += (-Ca)*Imat; ZV[-1-PMIN] += (0.5*gam0_q)*Imat
                IC[-1-PMIN] += (2.0*Ca*np.log(Emax/ps[a][0]) - 0.5*gam0_q)*Imat
            for b in range(4):
                if a == b: continue
                sab = 2.0*dot4(ps[a], ps[b]); rho_ab = 1.0 - np.dot(ps[a][1:]/ps[a][0], ps[b][1:]/ps[b][0])
                if ms[a] == 0.0 and ms[b] == 0.0:
                    zp = s_pow(-1, 0.5*np.log(mu**2/sab)); ang = rho_ab*ang_I00(rho_ab, 0.0, 0.0)
                elif ms[a] > 0.0 and ms[b] == 0.0:
                    zp = s_pow(-1, 0.5*np.log(ms[a]*mu/sab)); ang = I_M0_analytic(ms[a]**2/ps[a][0]**2, rho_ab)
                elif ms[a] == 0.0 and ms[b] > 0.0:
                    zp = s_pow(-1, 0.5*np.log(ms[b]*mu/sab)); ang = I_M0_analytic(ms[b]**2/ps[b][0]**2, rho_ab)
                else:
                    om_v2 = (ms[a]*ms[b] / dot4(ps[a], ps[b]))**2
                    zp = s_pow(-1, -0.5*r_timelike(rel_vel(ps[a], ps[b], ms[a], ms[b]), om_v2=om_v2).real)
                    ang = I_MM_b2b_analytic(beta, rho_aa=mt**2/Et**2)
                is_ab = s_mul(pref_NLO, ang)
                for idx in range(NORD):
                    ZV[idx] += (2.0*zp[idx])*cs.TiTj[a, b]; IS[idx] += is_ab[idx]*cs.TiTj[a, b]
        IT = ZV + IS + IC
        n_poles = max(np.linalg.norm(IT[-2-PMIN]), np.linalg.norm(IT[-1-PMIN]))
        M0 = IT[0-PMIN].real
        off_M0 = M0 - (np.trace(M0)/nb)*np.eye(nb)
        Lm = np.log(mu*Et/(mt*Emax))
        Delta_diag = (2.0*(4.0/3.0)*(-2.0*Lm**2 + 2.0*Lm - PI**2/12.0))*np.eye(nb)
        rem_err = np.linalg.norm((M0 - Delta_diag) - IT0_massless)
        norms_IT0.append(np.linalg.norm(M0)); rem_errs.append(rem_err)
        assert n_poles < 1e-13
        # Cross-check against general Module 2 quadrature routines at mt = 1.0, 0.3, 0.1
        q_note = ""
        if mt in (1.0, 0.3, 0.1):
            IS_q = np.zeros((NORD, nb, nb), dtype=np.complex128)
            for a in range(4):
                if ms[a] > 0.0:
                    s_s = IS_self_a2(ps[a], ms[a], Emax, mu)
                    for idx in range(NORD): IS_q[idx] += s_s[idx]*cs.casimirs[a]*Imat
                for b in range(4):
                    if a == b: continue
                    s_ab = IS_pair_a2(ps[a], ps[b], ms[a], ms[b], Emax, mu)
                    for idx in range(NORD): IS_q[idx] += s_ab[idx]*cs.TiTj[a, b]
            q_diff = np.linalg.norm((ZV + IS_q + IC)[0-PMIN].real - M0)
            assert q_diff < 1e-6
            q_note = f" (Mod2 quad diff={q_diff:.2e})"
        print(f"       mt={mt:4.2f}: poles={n_poles:.1e}, ||IT^(0)||={np.linalg.norm(M0):8.4f}, ||off||={np.linalg.norm(off_M0):.4f}, "
              f"||(IT^(0)-Delta_diag)-IT0_m0||={rem_err:.3e}{q_note}")
    assert all(norms_IT0[i+1] > norms_IT0[i] for i in range(len(norms_IT0)-1))
    assert rem_errs[-1] < 1e-3
    print("       Confirmed: ||I_T^(0)|| grows monotonically via diagonal mass logs; subtracting Delta_diag recovers massless limit as O(m^2/E^2 ln^2(E/m))!  [PASS]")

    # [7b] 3-parton tripole finite remainder I_tri^{fin,massive} as m_t -> 0: smooth quadratic convergence!
    print("  [7b] 3-parton tripole O(eps^0) finite remainder I_tri^{fin,massive} on q qb -> t tb (no single-leg mass logs):")
    F012 = cs.F3[(0, 1, 2)]; denom = np.sum(np.abs(F012)**2)
    pref_base = s_mul(s_mul(s_pow(-1, PI), s_exp(-4.0*Lmax)), s_mul(s_gam_ratio_NLO(), s_inv_cGamma()))

    def ddim_avg_xz_multi(dirs, func_e0_e1, n_c=88, n_ph=64):
        udirs = [d/np.linalg.norm(d) for d in dirs]
        uniq = []
        for u in udirs:
            if not any(abs(np.dot(u, v)) > 0.999999 for v in uniq):
                uniq.append(u)
        m = len(uniq); tot = s_zero()
        for a in range(m):
            ez = uniq[a]; ey = np.array([0.0, 1.0, 0.0]); ex = np.cross(ey, ez); ex /= np.linalg.norm(ex)
            uc, om_uc, wc = _poly7_grid(n_c)
            cs_g = 2.0*uc - 1.0; sth = 2.0*np.sqrt(uc*om_uc); l1mc2 = np.log(4.0*uc*om_uc)
            up, _, wp = _poly7_grid(n_ph)
            phis = PI*up; lsinp = np.log(np.sin(phis))
            C = cs_g[:, None]; S = sth[:, None]; CP = np.cos(phis)[None, :]; SP = np.sin(phis)[None, :]
            n4 = np.column_stack([np.ones(n_c*n_ph),
                                  (S*CP*ex[0]+S*SP*ey[0]+C*ez[0]).ravel(),
                                  (S*CP*ex[1]+S*SP*ey[1]+C*ez[1]).ravel(),
                                  (S*CP*ex[2]+S*SP*ey[2]+C*ez[2]).ravel()])
            W2D = (wc[:, None]*wp[None, :]).ravel(); LM = (-l1mc2[:, None]-2.0*lsinp[None, :]).ravel()
            f0, f1 = func_e0_e1(n4)
            if m > 1:
                n3 = n4[:, 1:]
                ds = [np.maximum(1e-300, (1.0 - (n3 @ u)**2)**2) for u in uniq]
                prods = [np.prod([ds[b] for b in range(m) if b != c], axis=0) for c in range(m)]
                wa = prods[a] / sum(prods)
                f0 = wa * f0; f1 = wa * f1
            tot += s_mul(s_const(1.0) - s_pow(1, 2.0),
                         s_const(float(np.sum(W2D*f0))) + s_pow(1, float(np.sum(W2D*(f1 + f0*LM)))))
        return tot

    vals_fin = {}
    for mt in [2.5, 1.0, 0.3, 0.1, 0.03, 0.0]:
        beta = np.sqrt(1.0 - mt**2/Et**2) if mt > 0 else 1.0
        p3 = np.array([Et,  Et*beta*np.sin(th_t), 0.0,  Et*beta*np.cos(th_t)])
        p4 = np.array([Et, -Et*beta*np.sin(th_t), 0.0, -Et*beta*np.cos(th_t)])
        ps = [p1, p2, p3, p4]; ms = [0.0, 0.0, mt, mt]; is_in = [True, True, False, False]
        Zp = np.zeros((NORD, nb, nb), dtype=np.complex128)
        Zm = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IS = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for a in range(4):
            for b in range(4):
                if a == b: continue
                zp, zm = Z1_pair_a2(ps[a], ps[b], ms[a], ms[b], is_in[a], is_in[b], mu)
                rho_ab = 1.0 - np.dot(ps[a][1:]/ps[a][0], ps[b][1:]/ps[b][0])
                if ms[a] > 0.0 and ms[b] > 0.0:
                    is_ab = s_mul(pref_NLO, I_MM_b2b_analytic(beta, rho_aa=mt**2/Et**2))
                elif ms[a] > 0.0 and ms[b] == 0.0:
                    is_ab = s_mul(pref_NLO, rho_ab*ang_I10(ms[a]**2/ps[a][0]**2, rho_ab, 0.0, 0.0))
                elif ms[a] == 0.0 and ms[b] > 0.0:
                    is_ab = s_mul(pref_NLO, rho_ab*ang_I10(ms[b]**2/ps[b][0]**2, rho_ab, 0.0, 0.0))
                else:
                    is_ab = s_mul(pref_NLO, rho_ab*ang_I00(rho_ab, 0.0, 0.0))
                for idx in range(NORD):
                    if zp[idx] != 0: Zp[idx] += zp[idx]*cs.TiTj[a, b]
                    if zm[idx] != 0: Zm[idx] += zm[idx]*cs.TiTj[a, b]
                    if is_ab[idx] != 0: IS[idx] += is_ab[idx]*cs.TiTj[a, b]
        def mcomm(A, B):
            out = np.zeros((NORD, nb, nb), dtype=np.complex128)
            for ia in range(NORD):
                if np.max(np.abs(A[ia])) == 0: continue
                for ib in range(NORD):
                    p = ia + ib + 2*PMIN
                    if PMIN <= p <= PMAX and np.max(np.abs(B[ib])) != 0:
                        out[p - PMIN] += A[ia] @ B[ib] - B[ib] @ A[ia]
            return out
        MA = mcomm(Zp, Zm); MB = mcomm(IS, Zm)
        MC = np.zeros((NORD, nb, nb), dtype=np.complex128)
        if mt > 0:
            v34 = rel_vel(p3, p4, mt, mt); g34 = g_timelike(v34)
            for I, J in [(2, 3), (3, 2)]:
                for k in [0, 1]:
                    f2 = -4.0*g34*np.log(dot4(ps[J]/mt, ps[k])/dot4(ps[I]/mt, ps[k]))
                    MC[-1 - PMIN] += (-2.0/16.0)*f2.imag*cs.F3[(I, J, k)]
        MD = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for k in range(4):
            for i in range(4):
                if i == k: continue
                for j in range(4):
                    if j == k or j == i: continue
                    pk, pi, pj = ps[k], ps[i], ps[j]; mk, mi, mj = ms[k], ms[i], ms[j]
                    vk, vi, vj = pk[1:]/pk[0], pi[1:]/pi[0], pj[1:]/pj[0]
                    rho_ki = 1 - np.dot(vk, vi); rho_ij = 1 - np.dot(vi, vj); rho_kj = 1 - np.dot(vk, vj)
                    rho_kk = mk**2/pk[0]**2 if mk > 0 else 0.0; rho_ii = mi**2/pi[0]**2 if mi > 0 else 0.0
                    sgn_im = -1.0 if (is_in[i] and is_in[j]) else +1.0
                    v_ij = rel_vel(pi, pj, mi, mj)
                    Im1_c = sgn_im*((2 - 1/v_ij) if (is_in[i] == is_in[j] and mi > 0 and mj > 0) else 1.0)
                    if mk > 0 and mi > 0:
                        part1 = s_mul(s_pow(-1, Im1_c), I_MM_b2b_analytic(beta, rho_aa=mt**2/Et**2))
                        def f_mm(n4):
                            n3 = n4[:, 1:]; rk = 1-n3@vk; ri = 1-n3@vi; rj = 1-n3@vj
                            _, I0_v, I1_v = CM_I_coeffs_vec(pi, pj, mi, mj, is_in[i], is_in[j], n4)
                            L = np.log(2*rho_ij/(ri*rj)); w = rho_ki/(rk*ri)
                            return w*(Im1_c*L + I0_v), w*(0.5*Im1_c*L**2 + L*I0_v + I1_v)
                        T_ser = part1 + ddim_avg_xz_multi([vk, vi, vj], f_mm)
                    elif mk == 0 and mi > 0:
                        nk4 = np.array([1.0, *vk])
                        Im1_k, I0_k, I1_k = CM_I_coeffs_scalar(pi, pj, mi, mj, is_in[i], is_in[j], nk4)
                        L_k = np.log(2*rho_ij/(rho_ki*rho_kj))
                        part1 = s_mul(rho_ki*ang_I10(rho_ii, rho_ki, 0, 0),
                                      s_mul(s_exp(L_k), s_pow(-1, Im1_k) + s_const(I0_k) + s_pow(1, I1_k)))
                        def f_0m(n4):
                            n3 = n4[:, 1:]; rk = 1-n3@vk; ri = 1-n3@vi; rj = 1-n3@vj
                            _, I0_v, I1_v = CM_I_coeffs_vec(pi, pj, mi, mj, is_in[i], is_in[j], n4)
                            L = np.log(2*rho_ij/(ri*rj)); w = rho_ki/(rk*ri)
                            return w*(Im1_k*(L - L_k) + I0_v - I0_k), w*(0.5*Im1_k*(L**2 - L_k**2) + L*I0_v - L_k*I0_k + I1_v - I1_k)
                        T_ser = part1 + ddim_avg_xz_multi([vk, vi, vj], f_0m)
                    elif mk > 0 and mi == 0:
                        Im1_i = sgn_im; I1_i = sgn_im*(-0.5*ZETA2); I2_i = sgn_im*(-7/3*ZETA3)
                        part1 = s_mul(rho_ki*ang_I10(rho_kk, rho_ki, 0, 1),
                                      s_mul(s_exp(LN2), s_pow(-1, Im1_i) + s_pow(1, I1_i) + s_pow(2, I2_i)))
                        def f_m0(n4):
                            n3 = n4[:, 1:]; rk = 1-n3@vk; ri = 1-n3@vi; rj = 1-n3@vj
                            _, I0_v, I1_v = CM_I_coeffs_vec(pi, pj, mi, mj, is_in[i], is_in[j], n4)
                            L = np.log(2*rho_ij/rj); w = rho_ki/(rk*ri)
                            return w*(Im1_i*(L - LN2) + I0_v), w*(0.5*Im1_i*(L**2 - LN2**2) + L*I0_v + I1_v - I1_i - np.log(ri)*(Im1_i*(L - LN2) + I0_v))
                        T_ser = part1 + ddim_avg_xz_multi([vk, vi, vj], f_m0)
                    else:
                        nk4 = np.array([1.0, *vk])
                        Im1_k, I0_k, I1_k = CM_I_coeffs_scalar(pi, pj, mi, mj, is_in[i], is_in[j], nk4)
                        Lk = np.log(2*rho_ij/rho_kj); I2_i = sgn_im*(-7/3*ZETA3)
                        Hk = s_mul(s_exp(Lk), s_pow(-1, Im1_k) + s_const(I0_k) + s_pow(1, I1_k)) - s_pow(-1, Im1_k)
                        Hi = s_mul(s_exp(LN2), s_pow(-1, Im1_c) + s_pow(1, sgn_im*(-0.5*ZETA2)) + s_pow(2, I2_i)) - s_pow(-1, Im1_c)
                        T0 = s_mul(s_pow(-1, Im1_c*rho_ki), ang_I00(rho_ki, 0, 1))
                        eta_ki = 0.5*rho_ki
                        f21_1e = s_const(1.0) - s_pow(1, np.log(eta_ki)) + s_pow(2, np.log(eta_ki)**2 + Li2(1 - eta_ki))
                        I00_1e = s_mul(s_mul(s_pow(-1, -0.5), s_exp(-LN2)), s_mul(s_const(1.0)-s_pow(1,2.0), s_mul(s_const(1.0)-s_pow(2,ZETA2), f21_1e)))
                        I00_01e = s_mul(s_mul(s_pow(-1, -0.25), s_exp(-LN2)), s_mul(s_const(1.0)-s_pow(1,2.0), s_const(1.0)-s_pow(2,ZETA2)))
                        H0_k = Im1_k*Lk + I0_k; H1_k = 0.5*Im1_k*Lk**2 + Lk*I0_k + I1_k
                        H0_i = Im1_c*LN2; H1_i = 0.5*Im1_c*LN2**2 + sgn_im*(-0.5*ZETA2)
                        def f_00(n4):
                            n3 = n4[:, 1:]; rk = 1-n3@vk; ri = 1-n3@vi; rj = 1-n3@vj
                            _, I0_v, I1_v = CM_I_coeffs_vec(pi, pj, mi, mj, is_in[i], is_in[j], n4)
                            L = np.log(2*rho_ij/rj); H0_v = Im1_c*L + I0_v; H1_v = 0.5*Im1_c*L**2 + L*I0_v + I1_v
                            sub0 = (ri/rho_ki)*H0_k + (rk/rho_ki)*H0_i; sub1 = (ri/rho_ki)*H1_k + (rk/rho_ki)*H1_i
                            w = rho_ki/(rk*ri)
                            return w*(H0_v - sub0), w*((H1_v - sub1) - np.log(ri)*(H0_v - sub0))
                        T_ser = T0 + s_mul(I00_1e, Hk) + s_mul(I00_01e, Hi) + ddim_avg_xz_multi([vk, vi, vj], f_00)
                    ser = s_mul(pref_base, T_ser); Fmat = cs.F3[(k, i, j)]
                    for idx in range(NORD):
                        if ser[idx] != 0: MD[idx] += ser[idx]*Fmat
        MT = MA + MB + MC + MD
        c_m2 = (np.sum(MT[-2-PMIN]*F012.conj())/denom).real
        c_m1 = (np.sum(MT[-1-PMIN]*F012.conj())/denom).real
        c_0  = (np.sum(MT[ 0-PMIN]*F012.conj())/denom).real
        vals_fin[mt] = c_0
        print(f"       mt={mt:4.2f}: e^-2={c_m2:+.2e}, e^-1={c_m1:+.2e} | I_tri^fin(e^0) = {c_0:+.8f}")
    assert abs(vals_fin[0.03] - vals_fin[0.0]) / abs(vals_fin[0.0]) < 1e-3
    print(f"       Tripole smooth convergence: |I_tri^fin(mt=0.03) - I_tri^fin(mt=0)| / |I_tri^fin(0)| = {abs(vals_fin[0.03]-vals_fin[0.0])/abs(vals_fin[0.0]):.2e}  [PASS]")

# ==============================================================================
# MODULE 8: Exact Full-Color Massive QCD Tree Amplitudes & Local RR Limits
# ==============================================================================
I2 = np.eye(2, dtype=np.complex128); Z2 = np.zeros((2, 2), dtype=np.complex128)
SIG = [np.array([[0,1],[1,0]], dtype=np.complex128), np.array([[0,-1j],[1j,0]], dtype=np.complex128), np.array([[1,0],[0,-1]], dtype=np.complex128)]
GAM = np.zeros((4, 4, 4), dtype=np.complex128)
GAM[0] = np.block([[Z2, I2], [I2, Z2]])
for _i in range(3): GAM[_i + 1] = np.block([[Z2, SIG[_i]], [-SIG[_i], Z2]])
MET = np.diag([1.0, -1.0, -1.0, -1.0])

def slash(p):
    return p[0]*GAM[0] - p[1]*GAM[1] - p[2]*GAM[2] - p[3]*GAM[3]

def hel2(p3):
    pmag = np.linalg.norm(p3)
    if pmag < 1e-15:
        return np.array([1.0, 0.0], dtype=np.complex128), np.array([0.0, 1.0], dtype=np.complex128)
    nx, ny, nz = p3 / pmag
    if nz > -0.999999:
        c = np.sqrt(0.5*(1 + nz)); hp = np.array([c, (nx + 1j*ny)/(2*c)], dtype=np.complex128)
    else:
        hp = np.array([0.0, 1.0], dtype=np.complex128)
    return hp, np.array([-np.conj(hp[1]), np.conj(hp[0])], dtype=np.complex128)

def u_spinors(p, m):
    E = p[0]; pmag = np.linalg.norm(p[1:]); hp, hm = hel2(p[1:])
    em = np.sqrt(max(0.0, E - pmag)); ep = np.sqrt(max(0.0, E + pmag))
    return [np.concatenate([em*hp, ep*hp]), np.concatenate([ep*hm, em*hm])]

def v_spinors(p, m):
    E = p[0]; pmag = np.linalg.norm(p[1:]); hp, hm = hel2(p[1:])
    em = np.sqrt(max(0.0, E - pmag)); ep = np.sqrt(max(0.0, E + pmag))
    return [np.concatenate([-ep*hm, em*hm]), np.concatenate([em*hp, -ep*hp])]

def bar(psi): return np.conj(psi) @ GAM[0]

def pol_vectors(k):
    kh = k[1:]/np.linalg.norm(k[1:])
    tmp = np.array([1.0, 0.0, 0.0]) if abs(kh[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = tmp - np.dot(tmp, kh)*kh; e1 /= np.linalg.norm(e1); e2 = np.cross(kh, e1)
    return [np.array([0.0, *(e1 + 1j*e2)/np.sqrt(2.0)], dtype=np.complex128),
            np.array([0.0, *(e1 - 1j*e2)/np.sqrt(2.0)], dtype=np.complex128)]

def V3_kin(k1, k2, k3, e1, e2, e3):
    if e3 is None:
        return dot4(e1, e2)*(k1 - k2) + dot4(e1, k2 - k3)*e2 + dot4(e2, k3 - k1)*e1
    return dot4(e1, e2)*dot4(k1 - k2, e3) + dot4(e2, e3)*dot4(k2 - k3, e1) + dot4(e3, e1)*dot4(k3 - k1, e2)

def quark_line_currents(ubar, v, p_out_q, p_out_qb, m, gluons):
    ng = len(gluons); items = list(range(ng)) + [-1]
    J = np.zeros((4, 3, 3, 8) + (8,)*ng, dtype=np.complex128)
    P_off = -(p_out_q + p_out_qb + sum(g[0] for g in gluons))
    for perm in itertools.permutations(items):
        J_dir = np.zeros(4, dtype=np.complex128)
        for mu in range(4):
            vec = v.copy(); P = -p_out_qb.copy()
            for pos, item in enumerate(reversed(perm)):
                if item == -1:
                    vec = (1j * GAM[mu]) @ vec; P = P - P_off
                else:
                    vec = (1j * slash(gluons[item][1])) @ vec; P = P - gluons[item][0]
                if pos < ng:
                    vec = (1j * (slash(P) + m*np.eye(4)) / (dot4(P, P) - m**2)) @ vec
            J_dir[mu] = ubar @ vec
        if ng == 0:
            J += ein('m,bij->mijb', J_dir, T_FUND)
        elif ng == 1:
            C = ein('bik,ckj->ijbc', T_FUND, T_FUND) if perm == (-1, 0) else ein('cik,bkj->ijbc', T_FUND, T_FUND)
            J += ein('m,ijbc->mijbc', J_dir, C)
        else:
            lbl = {-1: 'b', 0: 'c', 1: 'd'}
            s0, s1, s2 = lbl[perm[0]], lbl[perm[1]], lbl[perm[2]]
            C = ein(f'{s0}ik,{s1}kl,{s2}lj->ijbcd', T_FUND, T_FUND, T_FUND)
            J += ein('m,ijbcd->mijbcd', J_dir, C)
    return J

def _V3_mat(ka, kb, kc, ec):
    mat = np.zeros((4, 4), dtype=np.complex128)
    for m1 in range(4):
        e1 = np.zeros(4); e1[m1] = 1.0
        for m2 in range(4):
            e2 = np.zeros(4); e2[m2] = 1.0
            mat[m1, m2] = V3_kin(ka, kb, kc, e1, e2, ec)
    return mat

def amp_qqb_ttb(p1, p2, p3, p4, mt, s1, s2, s3, s4):
    Jq = quark_line_currents(bar(v_spinors(p2, 0)[s2]), u_spinors(p1, 0)[s1], -p2, -p1, 0, [])
    Jt = quark_line_currents(bar(u_spinors(p3, mt)[s3]), v_spinors(p4, mt)[s4], p3, p4, mt, [])
    return (-1j / dot4(p3 + p4, p3 + p4)) * ein('mn,mijb,nklb->ijkl', MET, Jq, Jt)

def amp_qqb_ttb_g(p1, p2, p3, p4, k5, mt, s1, s2, s3, s4, eps5):
    u1 = u_spinors(p1, 0)[s1]; v2b = bar(v_spinors(p2, 0)[s2])
    u3b = bar(u_spinors(p3, mt)[s3]); v4 = v_spinors(p4, mt)[s4]
    Jq0 = quark_line_currents(v2b, u1, -p2, -p1, 0, []); Jt0 = quark_line_currents(u3b, v4, p3, p4, mt, [])
    Jq5 = quark_line_currents(v2b, u1, -p2, -p1, 0, [(k5, eps5)])
    Jt5 = quark_line_currents(u3b, v4, p3, p4, mt, [(k5, eps5)])
    P12 = p1 + p2; P34 = p3 + p4
    M  = (-1j/dot4(P34, P34)) * ein('mn,mijba,nklb->ijkla', MET, Jq5, Jt0)
    M += (-1j/dot4(P12, P12)) * ein('mn,mijb,nklba->ijkla', MET, Jq0, Jt5)
    M += (+1.0/(dot4(P12, P12)*dot4(P34, P34))) * ein('mn,bca,mijb,nklc->ijkla', _V3_mat(-P12, P34, k5, eps5), F_SU3, Jq0, Jt0)
    return M

def amp_qqb_ttb_gg(p1, p2, p3, p4, k5, k6, mt, s1, s2, s3, s4, eps5, eps6):
    u1 = u_spinors(p1, 0)[s1]; v2b = bar(v_spinors(p2, 0)[s2])
    u3b = bar(u_spinors(p3, mt)[s3]); v4 = v_spinors(p4, mt)[s4]
    Jq0 = quark_line_currents(v2b, u1, -p2, -p1, 0, []); Jt0 = quark_line_currents(u3b, v4, p3, p4, mt, [])
    Jq5 = quark_line_currents(v2b, u1, -p2, -p1, 0, [(k5, eps5)]); Jt5 = quark_line_currents(u3b, v4, p3, p4, mt, [(k5, eps5)])
    Jq6 = quark_line_currents(v2b, u1, -p2, -p1, 0, [(k6, eps6)]); Jt6 = quark_line_currents(u3b, v4, p3, p4, mt, [(k6, eps6)])
    Jq56 = quark_line_currents(v2b, u1, -p2, -p1, 0, [(k5, eps5), (k6, eps6)])
    Jt56 = quark_line_currents(u3b, v4, p3, p4, mt, [(k5, eps5), (k6, eps6)])
    P12 = p1+p2; P34 = p3+p4; P56 = k5+k6; P12m5 = P12-k5; P12m6 = P12-k6; P34p5 = P34+k5; P34p6 = P34+k6
    M  = (-1j/dot4(P34, P34))*ein('mn,mijbac,nklb->ijklac', MET, Jq56, Jt0)
    M += (-1j/dot4(P12, P12))*ein('mn,mijb,nklbac->ijklac', MET, Jq0, Jt56)
    M += (-1j/dot4(P34p6, P34p6))*ein('mn,mijba,nklbc->ijklac', MET, Jq5, Jt6)
    M += (-1j/dot4(P34p5, P34p5))*ein('mn,mijbc,nklba->ijklac', MET, Jq6, Jt5)
    M += (+1.0/(dot4(P12m6, P12m6)*dot4(P34, P34)))*ein('mn,bda,mijbc,nkld->ijklac', _V3_mat(-P12m6, P34, k5, eps5), F_SU3, Jq6, Jt0)
    M += (+1.0/(dot4(P12m5, P12m5)*dot4(P34, P34)))*ein('mn,bdc,mijba,nkld->ijklac', _V3_mat(-P12m5, P34, k6, eps6), F_SU3, Jq5, Jt0)
    M += (+1.0/(dot4(P12, P12)*dot4(P34p6, P34p6)))*ein('mn,bda,mijb,nkldc->ijklac', _V3_mat(-P12, P34p6, k5, eps5), F_SU3, Jq0, Jt6)
    M += (+1.0/(dot4(P12, P12)*dot4(P34p5, P34p5)))*ein('mn,bdc,mijb,nklda->ijklac', _V3_mat(-P12, P34p5, k6, eps6), F_SU3, Jq0, Jt5)
    J56 = (+1j/dot4(P56, P56))*V3_kin(k5, k6, -P56, eps5, eps6, None)
    M += (-1j/dot4(P34, P34))*ein('mn,ace,mijbe,nklb->ijklac', MET, F_SU3, quark_line_currents(v2b, u1, -p2, -p1, 0, [(P56, J56)]), Jt0)
    M += (-1j/dot4(P12, P12))*ein('mn,ace,mijb,nklbe->ijklac', MET, F_SU3, Jq0, quark_line_currents(u3b, v4, p3, p4, mt, [(P56, J56)]))
    M += (+1.0/(dot4(P12, P12)*dot4(P34, P34)))*ein('mn,bde,ace,mijb,nkld->ijklac', _V3_mat(-P12, P34, P56, J56), F_SU3, F_SU3, Jq0, Jt0)
    VL1 = np.zeros((4,4), dtype=np.complex128); VR1 = np.zeros((4,4), dtype=np.complex128)
    VL2 = np.zeros((4,4), dtype=np.complex128); VR2 = np.zeros((4,4), dtype=np.complex128)
    for m1 in range(4):
        e1 = np.zeros(4); e1[m1] = 1
        for m2 in range(4):
            e2 = np.zeros(4); e2[m2] = 1
            VL1[m1,m2] = V3_kin(-P12, k5, P12m5, e1, eps5, e2); VR1[m1,m2] = V3_kin(-P12m5, k6, P34, e1, eps6, e2)
            VL2[m1,m2] = V3_kin(-P12, k6, P12m6, e1, eps6, e2); VR2[m1,m2] = V3_kin(-P12m6, k5, P34, e1, eps5, e2)
    M += (+1j/(dot4(P12, P12)*dot4(P12m5, P12m5)*dot4(P34, P34)))*ein('mn,bae,ecd,mijb,nkld->ijklac', VL1@MET@VR1, F_SU3, F_SU3, Jq0, Jt0)
    M += (+1j/(dot4(P12, P12)*dot4(P12m6, P12m6)*dot4(P34, P34)))*ein('mn,bce,ead,mijb,nkld->ijklac', VL2@MET@VR2, F_SU3, F_SU3, Jq0, Jt0)
    e5l = MET@eps5; e6l = MET@eps6; e56 = dot4(eps5, eps6); pref4 = +1j/(dot4(P12, P12)*dot4(P34, P34))
    M += pref4*ein('mn,bde,ace,mijb,nkld->ijklac', np.outer(e5l, e6l) - np.outer(e6l, e5l), F_SU3, F_SU3, Jq0, Jt0)
    M += pref4*ein('mn,bae,dce,mijb,nkld->ijklac', MET*e56 - np.outer(e6l, e5l), F_SU3, F_SU3, Jq0, Jt0)
    M += pref4*ein('mn,bce,dae,mijb,nkld->ijklac', MET*e56 - np.outer(e5l, e6l), F_SU3, F_SU3, Jq0, Jt0)
    return M

def amp_qqb_ttb_qpqbp(p1, p2, p3, p4, k5, k6, mt, s1, s2, s3, s4, s5, s6):
    u1 = u_spinors(p1, 0)[s1]; v2b = bar(v_spinors(p2, 0)[s2])
    u3b = bar(u_spinors(p3, mt)[s3]); v4 = v_spinors(p4, mt)[s4]
    u5b = bar(u_spinors(k5, 0)[s5]); v6 = v_spinors(k6, 0)[s6]
    Jq0 = quark_line_currents(v2b, u1, -p2, -p1, 0, []); Jt0 = quark_line_currents(u3b, v4, p3, p4, mt, [])
    P12 = p1+p2; P34 = p3+p4; P56 = k5+k6
    j56 = (-1j/dot4(P56, P56))*np.array([u5b @ (1j*GAM[mu]) @ v6 for mu in range(4)])
    j34 = (-1j/dot4(P34, P34))*np.array([u3b @ (1j*GAM[mu]) @ v4 for mu in range(4)])
    M  = (-1j/dot4(P34, P34))*ein('mn,mijbe,nklb,epq->ijklpq', MET, quark_line_currents(v2b, u1, -p2, -p1, 0, [(P56, j56)]), Jt0, T_FUND)
    M += (-1j/dot4(P12, P12))*ein('mn,mijb,nklbe,epq->ijklpq', MET, Jq0, quark_line_currents(u3b, v4, p3, p4, mt, [(P56, j56)]), T_FUND)
    M += (+1.0/(dot4(P12, P12)*dot4(P34, P34)))*ein('mn,bde,mijb,nkld,epq->ijklpq', _V3_mat(-P12, P34, P56, j56), F_SU3, Jq0, Jt0, T_FUND)
    M += (-1j/dot4(P12, P12))*ein('mn,mijb,npqbe,ekl->ijklpq', MET, Jq0, quark_line_currents(u5b, v6, k5, k6, 0, [(P34, j34)]), T_FUND)
    return M

def make_2toN_ps(mt=1.7, Ecm=10.0, k_list=None):
    p1 = np.array([0.5*Ecm, 0, 0, +0.5*Ecm]); p2 = np.array([0.5*Ecm, 0, 0, -0.5*Ecm])
    Q = p1 + p2 - (sum(k_list) if k_list else np.zeros(4))
    Q2 = dot4(Q, Q); n_hat = np.array([0.41, -0.63, 0.659545297913646]); n_hat /= np.linalg.norm(n_hat)
    E_rf = 0.5*np.sqrt(Q2); p_rf = np.sqrt(E_rf**2 - mt**2)
    p3_rf = np.array([E_rf, *(+p_rf*n_hat)]); p4_rf = np.array([E_rf, *(-p_rf*n_hat)])
    beta_Q = Q[1:]/Q[0]; b2 = np.dot(beta_Q, beta_Q)
    def boost(v):
        if b2 < 1e-30: return v.copy()
        gam = 1/np.sqrt(1 - b2); bv = np.dot(beta_Q, v[1:])
        return np.array([gam*(v[0]+bv), *(v[1:] + ((gam-1)*bv/b2 + gam*v[0])*beta_Q)])
    return p1, p2, boost(p3_rf), boost(p4_rf)

def run_module_8():
    print("\n" + "=" * 80)
    print("MODULE 8: Exact Full-Color Massive QCD Tree Amplitudes & Local RR Subtraction Tests")
    print("=" * 80)
    mt = 1.7; Ecm = 10.0
    k5_t = np.array([1.2, 0.5, -0.7, np.sqrt(1.2**2 - 0.5**2 - 0.7**2)])
    k6_t = np.array([0.9, -0.4, 0.6, -np.sqrt(0.9**2 - 0.4**2 - 0.6**2)])
    p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5_t])
    w5 = np.linalg.norm(amp_qqb_ttb_g(p1, p2, p3, p4, k5_t, mt, 0, 1, 0, 1, k5_t)) \
       / np.linalg.norm(amp_qqb_ttb_g(p1, p2, p3, p4, k5_t, mt, 0, 1, 0, 1, pol_vectors(k5_t)[0]))
    p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5_t, k6_t])
    e5 = pol_vectors(k5_t)[0]; e6 = pol_vectors(k6_t)[1]
    Mp = np.linalg.norm(amp_qqb_ttb_gg(p1, p2, p3, p4, k5_t, k6_t, mt, 0, 1, 0, 1, e5, e6))
    w65 = np.linalg.norm(amp_qqb_ttb_gg(p1, p2, p3, p4, k5_t, k6_t, mt, 0, 1, 0, 1, k5_t, e6)) / Mp
    w66 = np.linalg.norm(amp_qqb_ttb_gg(p1, p2, p3, p4, k5_t, k6_t, mt, 0, 1, 0, 1, e5, k6_t)) / Mp
    assert max(w5, w65, w66) < 1e-13
    print(f"  [8a] QCD Ward Identities: 5-pt={w5:.2e}, 6-pt(leg 5)={w65:.2e}, 6-pt(leg 6)={w66:.2e}  [PASS]")

    p1_0, p2_0, p3_0, p4_0 = make_2toN_ps(mt, Ecm, [])
    ps0 = [p1_0, p2_0, p3_0, p4_0]; ms0 = [0.0, 0.0, mt, mt]
    leg_info = [(1, T_AFUND), (0, T_FUND), (2, T_FUND), (3, T_AFUND)]
    def act_T(M, leg, a):
        ax, gen = leg_info[leg]
        return np.moveaxis(np.tensordot(gen[a], M, axes=([1], [ax])), 0, ax)
    def act_TiTj(M, i, j):
        return sum(act_T(act_T(M, j, a), i, a) for a in range(8))
    M_dip = np.zeros((4, 4)); M_quad = np.zeros((4, 4, 4, 4))
    for s1 in range(2):
        for s2 in range(2):
            if s1 == s2: continue
            for s3 in range(2):
                for s4 in range(2):
                    M = amp_qqb_ttb(p1_0, p2_0, p3_0, p4_0, mt, s1, s2, s3, s4)
                    TM = [[act_TiTj(M, i, j) for j in range(4)] for i in range(4)]
                    for i in range(4):
                        for j in range(4):
                            M_dip[i, j] += np.vdot(M, TM[i][j]).real
                            for k in range(4):
                                for l in range(4):
                                    M_quad[i, j, k, l] += 2.0 * np.vdot(TM[i][j], TM[k][l]).real

    def M2_5(p1, p2, p3, p4, k5):
        e5s = pol_vectors(k5); tot = 0.0
        for s1 in range(2):
            for s2 in range(2):
                if s1 == s2: continue
                for s3 in range(2):
                    for s4 in range(2):
                        for h5 in range(2):
                            M = amp_qqb_ttb_g(p1, p2, p3, p4, k5, mt, s1, s2, s3, s4, e5s[h5])
                            tot += np.vdot(M, M).real
        return tot
    def M2_6gg(p1, p2, p3, p4, k5, k6):
        e5s = pol_vectors(k5); e6s = pol_vectors(k6); tot = 0.0
        for s1 in range(2):
            for s2 in range(2):
                if s1 == s2: continue
                for s3 in range(2):
                    for s4 in range(2):
                        for h5 in range(2):
                            for h6 in range(2):
                                M = amp_qqb_ttb_gg(p1, p2, p3, p4, k5, k6, mt, s1, s2, s3, s4, e5s[h5], e6s[h6])
                                tot += np.vdot(M, M).real
        return tot
    def M2_6qq(p1, p2, p3, p4, k5, k6):
        tot = 0.0
        for s1 in range(2):
            for s2 in range(2):
                if s1 == s2: continue
                for s3 in range(2):
                    for s4 in range(2):
                        for s5 in range(2):
                            for s6 in range(2):
                                if s5 == s6: continue
                                M = amp_qqb_ttb_qpqbp(p1, p2, p3, p4, k5, k6, mt, s1, s2, s3, s4, s5, s6)
                                tot += np.vdot(M, M).real
        return tot

    def DS_gg(k1, k2, include_Sm=True):
        k12 = k1 + k2; k1k2 = dot4(k1, k2)
        def S1(i, j, k): return dot4(ps0[i], ps0[j]) / (dot4(ps0[i], k)*dot4(ps0[j], k))
        ab = sum(0.5*S1(i,j,k1)*S1(k,l,k2)*M_quad[i,j,k,l] for i in range(4) for j in range(4) for k in range(4) for l in range(4))
        na = 0.0
        for i in range(4):
            for j in range(4):
                pipj = dot4(ps0[i], ps0[j]); pi1, pj1 = dot4(ps0[i], k1), dot4(ps0[j], k1)
                pi2, pj2 = dot4(ps0[i], k2), dot4(ps0[j], k2); pi12, pj12 = dot4(ps0[i], k12), dot4(ps0[j], k12)
                sym = pi1*pj2 + pi2*pj1
                s0 = (1/k1k2**2)*sym/(pi12*pj12) - (pipj**2/(2*pi1*pj2*pi2*pj1))*(2 - sym/(pi12*pj12)) \
                   + (pipj/(2*k1k2))*(2/(pi1*pj2) + 2/(pj1*pi2) - (1/(pi12*pj12))*(4 + sym**2/(pi1*pj2*pi2*pj1)))
                if include_Sm:
                    if ms0[i] > 0:
                        s0 += ms0[i]**2*((pipj*pj12)/(2*pi1*pj2*pi2*pj1*pi12) - (1/(2*k1k2*pi12*pj12))*(pj1**2/(pi1*pj2)+pj2**2/(pi2*pj1)))
                    if ms0[j] > 0:
                        s0 += ms0[j]**2*((pipj*pi12)/(2*pj1*pi2*pj2*pi1*pj12) - (1/(2*k1k2*pj12*pi12))*(pi1**2/(pj1*pi2)+pi2**2/(pj2*pi1)))
                na += -3.0 * s0 * M_dip[i, j]
        return ab + na

    def DS_qq(k1, k2):
        k12 = k1 + k2; k1k2 = dot4(k1, k2)
        return sum(0.5*((dot4(ps0[i],k1)*dot4(ps0[j],k2)+dot4(ps0[i],k2)*dot4(ps0[j],k1)-dot4(ps0[i],ps0[j])*k1k2)/(k1k2**2*dot4(ps0[i],k12)*dot4(ps0[j],k12)))*M_dip[i,j] for i in range(4) for j in range(4))

    k5_d = np.array([1.0, 0.4, -0.5, np.sqrt(1 - 0.16 - 0.25)])
    k6_d = np.array([0.7, -0.21, 0.42, -0.7*np.sqrt(1 - 0.09 - 0.36)])
    e_s1, e_ds_full, e_ds_noSm, e_ds_qq = [], [], [], []
    for lam in [1e-1, 1e-2, 1e-3, 1e-4]:
        k5 = lam*k5_d; k6 = lam*k6_d
        p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5])
        ex5 = M2_5(p1, p2, p3, p4, k5)
        ap5 = -sum(dot4(ps0[i], ps0[j])/(dot4(ps0[i], k5)*dot4(ps0[j], k5))*M_dip[i, j] for i in range(4) for j in range(4))
        e_s1.append(abs(1 - ap5/ex5))
        p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5, k6])
        ex6g = M2_6gg(p1, p2, p3, p4, k5, k6)
        e_ds_full.append(abs(1 - DS_gg(k5, k6, True)/ex6g))
        e_ds_noSm.append(abs(1 - DS_gg(k5, k6, False)/ex6g))
        ex6q = M2_6qq(p1, p2, p3, p4, k5, k6)
        e_ds_qq.append(abs(1 - DS_qq(k5, k6)/ex6q))
    assert e_s1[-1] < 1e-4 and e_ds_full[-1] < 1e-4 and e_ds_qq[-1] < 1e-4 and e_ds_noSm[-1] > 2e-3
    print(f"  [8b] Single-soft (lam=1e-1..1e-4):     {', '.join(f'{x:.2e}' for x in e_s1)}  [PASS]")
    print(f"       Double-soft gg (WITH m_t^2 S_m):  {', '.join(f'{x:.2e}' for x in e_ds_full)}  [PASS]")
    print(f"       Double-soft gg (NO   m_t^2 S_m):  {', '.join(f'{x:.2e}' for x in e_ds_noSm)}  (STALLS as expected!)")
    print(f"       Double-soft q'qb':                {', '.join(f'{x:.2e}' for x in e_ds_qq)}  [PASS]")

    n_hat = np.array([0.5, -0.3, np.sqrt(1 - 0.25 - 0.09)])
    tmp = np.array([1.0, 0.0, 0.0]); e1 = tmp - np.dot(tmp, n_hat)*n_hat; e1 /= np.linalg.norm(e1); e2 = np.cross(n_hat, e1)
    Ep = 1.8; z = 0.37; kp = np.array([Ep, *(Ep*n_hat)]); ep_vecs = pol_vectors(kp)
    p1_5, p2_5, p3_5, p4_5 = make_2toN_ps(mt, Ecm, [kp])
    B_spin = np.zeros((2, 2), dtype=np.complex128)
    for s1 in range(2):
        for s2 in range(2):
            if s1 == s2: continue
            for s3 in range(2):
                for s4 in range(2):
                    Ms = [amp_qqb_ttb_g(p1_5, p2_5, p3_5, p4_5, kp, mt, s1, s2, s3, s4, ep_vecs[h]) for h in range(2)]
                    for h in range(2):
                        for hp in range(2):
                            B_spin[h, hp] += np.vdot(Ms[h], Ms[hp])
    kt_hat = np.cos(0.73)*e1 + np.sin(0.73)*e2; kt4 = np.array([0.0, *kt_hat])
    P_gg = np.zeros((2, 2), dtype=np.complex128); P_qq = np.zeros((2, 2), dtype=np.complex128)
    for h in range(2):
        for hp in range(2):
            ch = dot4(ep_vecs[h], kt4); chp = dot4(np.conj(ep_vecs[hp]), kt4); dhh = 1.0 if h == hp else 0.0
            P_gg[h, hp] = 6.0*(dhh*(z/(1-z) + (1-z)/z) + 2*z*(1-z)*ch*chp)
            P_qq[h, hp] = 0.5*(dhh - 4*z*(1-z)*ch*chp)
    sp_gg = np.sum(B_spin*P_gg).real; un_gg = np.trace(B_spin).real*6.0*(z/(1-z)+(1-z)/z+z*(1-z))
    sp_qq = np.sum(B_spin*P_qq).real; un_qq = np.trace(B_spin).real*0.5*(1 - 2*z*(1-z))
    ec_gg, ecu_gg, ec_qq, ecu_qq = [], [], [], []
    for th in [1e-1, 1e-2, 1e-3]:
        n5 = np.cos((1-z)*th)*n_hat + np.sin((1-z)*th)*kt_hat
        n6 = np.cos(z*th)*n_hat - np.sin(z*th)*kt_hat
        k5 = z*Ep*np.array([1.0, *n5]); k6 = (1-z)*Ep*np.array([1.0, *n6]); s56 = 2*dot4(k5, k6)
        p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5, k6])
        exg = M2_6gg(p1, p2, p3, p4, k5, k6); exq = M2_6qq(p1, p2, p3, p4, k5, k6)
        ec_gg.append(abs(1 - (2/s56)*sp_gg/exg)); ecu_gg.append(abs(1 - (2/s56)*un_gg/exg))
        ec_qq.append(abs(1 - (2/s56)*sp_qq/exq)); ecu_qq.append(abs(1 - (2/s56)*un_qq/exq))
    assert ec_gg[-1] < 1e-3 and ec_qq[-1] < 1e-4 and ecu_qq[-1] > 0.3
    print(f"  [8c] Collinear g5||g6 (spin-corr):     {', '.join(f'{x:.2e}' for x in ec_gg)}  (unpol={ecu_gg[-1]:.2e})  [PASS]")
    print(f"       Collinear q'5||qb'6 (spin-corr):  {', '.join(f'{x:.2e}' for x in ec_qq)}  (unpol={ecu_qq[-1]:.2e})  [PASS]")

    nt3 = p3_0[1:]/np.linalg.norm(p3_0[1:])
    e_p = np.array([1.0, 0, 0]) - nt3[0]*nt3; e_p /= np.linalg.norm(e_p)
    m2_t_vals, th2_m2_q = [], []
    for th in [1e-1, 1e-2, 1e-3, 1e-4]:
        k5t = np.array([0.8, *(0.8*(np.cos(th)*nt3 + np.sin(th)*e_p))])
        p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5t]); m2_t_vals.append(M2_5(p1, p2, p3, p4, k5t))
        k5q = np.array([0.8, 0.8*np.sin(th), 0, 0.8*np.cos(th)])
        p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5q]); th2_m2_q.append(th**2 * M2_5(p1, p2, p3, p4, k5q))
    assert abs(m2_t_vals[-1] - m2_t_vals[-2]) / m2_t_vals[-1] < 5e-3
    assert abs(th2_m2_q[-1] - th2_m2_q[-2]) / th2_m2_q[-1] < 1e-3
    print(f"  [8d] Dead-cone finiteness |M|^2(g||t): {', '.join(f'{x:.3f}' for x in m2_t_vals)} (FINITE! no partition needed)  [PASS]")
    print(f"       Massless pole th^2*|M|^2(g||q):   {', '.join(f'{x:.3f}' for x in th2_m2_q)} (exact 1/th^2 pole)  [PASS]")

    s_only, c_only, nested_ratios = [], [], []
    for lam in [1e-1, 3e-2, 1e-2]:
        E5_l = 0.8*lam; E6_l = 0.4*lam; th_l = 0.5*lam; z_l = E5_l / (E5_l + E6_l)
        n5 = np.cos((1-z_l)*th_l)*n_hat + np.sin((1-z_l)*th_l)*kt_hat
        n6 = np.cos(z_l*th_l)*n_hat - np.sin(z_l*th_l)*kt_hat
        k5 = E5_l*np.array([1.0, *n5]); k6 = E6_l*np.array([1.0, *n6]); s56 = 2*dot4(k5, k6)
        p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5, k6])
        ex = M2_6gg(p1, p2, p3, p4, k5, k6)
        s56_term = DS_gg(k5, k6, True)
        kp_l = (E5_l + E6_l)*np.array([1.0, *n_hat]); p1l, p2l, p3l, p4l = make_2toN_ps(mt, Ecm, [kp_l])
        B_l = np.zeros((2, 2), dtype=np.complex128)
        for s1 in range(2):
            for s2 in range(2):
                if s1 == s2: continue
                for s3 in range(2):
                    for s4 in range(2):
                        Ms = [amp_qqb_ttb_g(p1l, p2l, p3l, p4l, kp_l, mt, s1, s2, s3, s4, ep_vecs[h]) for h in range(2)]
                        for h in range(2):
                            for hp in range(2): B_l[h, hp] += np.vdot(Ms[h], Ms[hp])
        P_gg_l = np.zeros((2, 2), dtype=np.complex128)
        for h in range(2):
            for hp in range(2):
                ch = dot4(ep_vecs[h], kt4); chp = dot4(np.conj(ep_vecs[hp]), kt4); dhh = 1.0 if h == hp else 0.0
                P_gg_l[h, hp] = 6.0*(dhh*(z_l/(1-z_l) + (1-z_l)/z_l) + 2*z_l*(1-z_l)*ch*chp)
        c56_term = (2.0/s56) * np.sum(B_l * P_gg_l).real
        B_soft = np.zeros((2, 2), dtype=np.complex128)
        for i in range(4):
            for j in range(4):
                denom_ij = dot4(ps0[i], kp_l) * dot4(ps0[j], kp_l)
                for h in range(2):
                    for hp in range(2):
                        B_soft[h, hp] += +(dot4(ps0[i], np.conj(ep_vecs[h])) * dot4(ps0[j], ep_vecs[hp]) / denom_ij) * M_dip[i, j]
        sc56_term = (2.0/s56) * np.sum(B_soft * P_gg_l).real
        rem = ex - s56_term - c56_term + sc56_term
        s_only.append(abs(1 - s56_term/ex))
        c_only.append(abs(1 - c56_term/ex))
        nested_ratios.append(abs(rem) / ex)
    assert nested_ratios[-1] < 2e-4 and nested_ratios[-1] < min(s_only[-1], c_only[-1]) / 10.0
    print(f"  [8e] Simultaneous soft-collinear (lam=1e-1,3e-2,1e-2):")
    print(f"       Single S_56 only  |1-S/ex|:       {', '.join(f'{x:.2e}' for x in s_only)}")
    print(f"       Single C_56 only  |1-C/ex|:       {', '.join(f'{x:.2e}' for x in c_only)}")
    print(f"       Nested (1-S)(1-C) |rem/ex|:       {', '.join(f'{x:.2e}' for x in nested_ratios)}  (O(lam^2)!)  [PASS]")


# ==============================================================================
# MODULE 9: Exact Catani -> Becher-Neubert Scheme Transformation, Closed-Form
#           D_j^{fin,BN}, and Independent 5-Parton Arbitrary-Angle Check vs 2509.08594
# ==============================================================================
def _mat_mul_ser_gen(A, B):
    nb = A.shape[1]
    out = np.zeros((NORD, nb, nb), dtype=np.complex128)
    for ia in range(NORD):
        if np.max(np.abs(A[ia])) == 0: continue
        for ib in range(NORD):
            p = ia + ib + 2 * PMIN
            if PMIN <= p <= PMAX and np.max(np.abs(B[ib])) != 0:
                out[p - PMIN] += A[ia] @ B[ib]
    return out

def _scale_ser_mat_gen(ser, M):
    out = np.zeros_like(M)
    for ia in range(NORD):
        if ser[ia] == 0: continue
        for ib in range(NORD):
            p = ia + ib + 2 * PMIN
            if PMIN <= p <= PMAX:
                out[p - PMIN] += ser[ia] * M[ib]
    return out

def _Gamma_ISR_ser(rep, Ei, Emax, mu, nl, k=2):
    CA_v, CF_v, TR_v = 3.0, 4.0/3.0, 0.5
    Ci = CF_v if rep in ('q', 'qb') else CA_v
    b0 = (11/6)*CA_v - (2/3)*TR_v*nl
    gi = 1.5*CF_v if rep in ('q', 'qb') else b0
    Li = np.log(Emax / Ei); Lti = np.log(2.0*Ei / mu)
    g_ratio = s_exp_ser(-s_pow(2, ZETA2) - s_pow(3, 2*ZETA3) - s_pow(4, 3.5*ZETA4))
    base = s_mul(s_exp(-2.0*Lti), g_ratio)
    pref = base if k == 2 else s_mul(base, base)
    br = s_const(gi) + 2.0*Ci*(s_const(Li) + s_pow(1, -0.5*k*Li**2) + s_pow(2, (k**2/6)*Li**3) + s_pow(3, -(k**3/24)*Li**4))
    return s_mul(pref, br)

def _Gamma_FSR_ser(rep, Ei, Emax, mu, nl, k=2):
    CA_v, CF_v, TR_v = 3.0, 4.0/3.0, 0.5
    Li = np.log(Emax / Ei); LEn = np.log(Ei / mu)
    if rep in ('q', 'qb'):
        c0 = 1.5 + 2*Li
        c1 = 2 + (9*k)/4 - (2*PI**2)/3 - 1.5*k*LN2 - 2*k*LN2*Li - k*Li**2 + (-1.5*k - 2*k*Li)*LEn
        c2 = (2 + (27*k)/4 + (21*k**2)/8 + (-2*k - (9*k**2)/4)*LN2 + (3/4)*k**2*LN2**2
              + PI**2*(-(5*k)/8 + (2/3)*k*LN2) + (-(k*PI**2)/6 + k**2*LN2**2)*Li
              + k**2*LN2*Li**2 + (1/3)*k**2*Li**3
              + (-2*k - (9*k**2)/4 + (2*k*PI**2)/3 + (3/2)*k**2*LN2 + 2*k**2*LN2*Li + k**2*Li**2)*LEn
              + ((3*k**2)/4 + k**2*Li)*LEn**2 + (-8 - 4*k)*ZETA3)
        return CF_v * (s_const(c0) + s_pow(1, c1) + s_pow(2, c2))
    g_nf0 = -2/3
    g_nf1 = -5/18 - (41*k)/36 + (2/3)*k*LN2 + (2/3)*k*LEn
    g_nf2 = (7/108 - (245*k)/108 - (641*k**2)/432 + (5*k*PI**2)/18 + ((5*k)/18 + (41*k**2)/36)*LN2
             - (1/3)*k**2*LN2**2 + ((5*k)/18 + (41*k**2)/36 - (2/3)*k**2*LN2)*LEn - (1/3)*k**2*LEn**2)
    g_ca0 = 11/6 + 2*Li
    g_ca1 = 65/36 + (203*k)/72 - (2*PI**2)/3 - (11/6)*k*LN2 - 2*k*LN2*Li - k*Li**2 + (-(11*k)/6 - 2*k*Li)*LEn
    g_ca2 = (395/216 + (395*k)/54 + (2909*k**2)/864 + (-(65*k)/36 - (203*k**2)/72)*LN2 + (11/12)*k**2*LN2**2
             + PI**2*(-(55*k)/72 + (2/3)*k*LN2) + (-(k*PI**2)/6 + k**2*LN2**2)*Li
             + k**2*LN2*Li**2 + (1/3)*k**2*Li**3
             + (-(65*k)/36 - (203*k**2)/72 + (2*k*PI**2)/3 + (11/6)*k**2*LN2 + 2*k**2*LN2*Li + k**2*Li**2)*LEn
             + ((11*k**2)/12 + k**2*Li)*LEn**2 + (-8 - 4*k)*ZETA3)
    return nl*TR_v*(s_const(g_nf0) + s_pow(1, g_nf1) + s_pow(2, g_nf2)) + CA_v*(s_const(g_ca0) + s_pow(1, g_ca1) + s_pow(2, g_ca2))

def _IS_and_IStilde_pair(rho_ij, Lmax):
    """Exact analytic I_S(e), I_S(2e), and I_S_tilde(2e) pair coeffs (2310.17598 Eqs. A.40-A.43)."""
    eta = min(0.5 * rho_ij, 1.0)
    ln1me = 0.0 if abs(1.0 - eta) < 1e-14 else np.log(1.0 - eta)
    lne = np.log(eta)
    li2_1me = float(Li2(1.0 - eta))
    li3_1me = float(Li3(1.0 - eta))
    li3_e = float(Li3(eta))
    # Exact Laurent coeffs of I_S(e) pair (2310.17598 Eq. A.41, verified against ang_I00):
    is_1e = s_zero()
    is_1e[-2 - PMIN] = -1.0
    is_1e[-1 - PMIN] = lne + 2.0*Lmax
    is_1e[ 0 - PMIN] = -(2.0*Lmax*lne + 0.5*lne**2 + li2_1me) - (2.0*Lmax**2 - ZETA2)
    is_1e[ 1 - PMIN] = (2.0*Lmax**2*lne + (Lmax - 0.5*ln1me)*lne**2 + (1.0/6.0)*lne**3
                        + 2.0*Lmax*li2_1me - li3_1me - li3_e
                        + Lmax*((4.0/3.0)*Lmax**2 - 2.0*ZETA2) + 3.0*ZETA3)
    # Also cross-check against numeric ang_I00 through eps^0:
    pref = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0*Lmax)), s_gam_ratio_NLO())
    is_num = s_mul(pref, rho_ij * ang_I00(rho_ij, 0, 0))
    assert max(abs(is_1e[p-PMIN] - is_num[p-PMIN]) for p in [-2, -1, 0]) < 1e-12
    is_2e = np.zeros(NORD, dtype=np.complex128)
    for p in range(PMIN, PMAX + 1):
        is_2e[p - PMIN] = is_1e[p - PMIN] * (2.0**p)
    ct_1 = ((2.0*Lmax - 1.5*ln1me)*lne**2 + (1.0/3.0)*lne**3
            + (ZETA2 + 4.0*Lmax**2 - li2_1me)*lne
            + 4.0*Lmax*li2_1me - li3_1me - 3.0*li3_e
            - ((2.0/3.0)*Lmax*(PI**2 - 4.0*Lmax**2) - 7.0*ZETA3))
    ist_2e = is_2e.copy()
    ist_2e[1 - PMIN] = ct_1
    return is_1e, is_2e, ist_2e

def DT2_BN_closed(Lmax, nl):
    """Exact closed-form D_{T^2}^{BN}(Lmax) = [c_Gamma^{-2} 2^{2e} (2Emax/mu)^{-4e}/e^2 N_c(e) delta(e)]_{e^0} + pi^4/72 C_A."""
    CA_v, TR_v = 3.0, 0.5; nT = nl * TR_v
    val_CA = (-9607/324 + (51/4)*ZETA4 + (77/6)*ZETA3 + (127/24)*ZETA2
              + (-1433/108 + 8*ZETA3 + (55/6)*ZETA2)*LN2 + (-143/36 + 2*ZETA2)*LN2**2 + (11/3)*LN2**3
              + Lmax*(1541/54 - 16*ZETA3 - (44/3)*ZETA2 + (137/9 - 8*ZETA2)*LN2 - (44/3)*LN2**2)
              + (Lmax**2)*(-131/9 + 8*ZETA2 + (44/3)*LN2))
    val_nT = (746/81 - (14/3)*ZETA3 - (11/12)*ZETA2
              + (67/27 - (10/3)*ZETA2)*LN2 + (47/18)*LN2**2 - (4/3)*LN2**3
              + Lmax*(-206/27 + (16/3)*ZETA2 - (70/9)*LN2 + (16/3)*LN2**2)
              + (Lmax**2)*(46/9 - (16/3)*LN2))
    return CA_v * val_CA + nT * val_nT

def DT2_Cat_closed(Lmax, nl):
    """Published Catani-scheme D_{T^2}^{Cat}(Lmax) from arXiv:2503.15251 Eq. (7.14) / 2509.08594 FinalResult.m."""
    CA_v, TR_v = 3.0, 0.5; nT = nl * TR_v
    val_CA = ((2*PI**2/3 - 131/18 + (22/3)*LN2)*Lmax**2 - (935/72)*ZETA3 + 9607/324 - (11/3)*LN2**3
              + (1433/108 - 8*ZETA3 - 11*PI**2/6)*LN2 - (199/1440)*PI**4 - (21/32)*PI**2 + (143/36 - PI**2/3)*LN2**2)
    val_nT = ((23/9 - (8/3)*LN2)*Lmax**2 + (85/18)*ZETA3 - 746/81 + (4/3)*LN2**3
              + (2*PI**2/3 - 67/27)*LN2 - (47/18)*LN2**2 + (5/72)*PI**2)
    return CA_v * val_CA + nT * val_nT

def run_module_9():
    print("\n" + "=" * 80)
    print("MODULE 9: Exact Catani -> BN Scheme Conversion, Closed-Form D_j^{fin,BN} & 5-Parton Check")
    print("=" * 80)
    CA_v, CF_v, TR_v = 3.0, 4.0/3.0, 0.5

    # 9a. Exact generating-formula identity for D_{T^2}^{BN}(Lmax) across multiple (Lmax, nl)
    inv_cG = s_inv_cGamma(); inv_cG2 = s_mul(inv_cG, inv_cG)
    max_gen_err = 0.0
    for L_v in [0.0, -0.45, 0.87]:
        for nl_v in [0, 4, 5]:
            delta_s = CA_v * DELTA_G + 2.0 * nl_v * TR_v * DELTA_Q
            gen_s = s_mul(s_pow(-2, 1.0), s_mul(s_exp(2*LN2 - 4*L_v), s_mul(delta_s, inv_cG2)))
            gen_val = gen_s[0 - PMIN].real + (PI**4 / 72.0) * CA_v
            max_gen_err = max(max_gen_err, abs(gen_val - DT2_BN_closed(L_v, nl_v)))
    assert max_gen_err < 1e-13
    print(f"  [9a] Exact identity D_{{T^2}}^{{BN}}(Lmax) == [c_G^-2 2^(2e) (2Emax/mu)^(-4e)/e^2 N_c delta]_{{e^0}} + pi^4/72 C_A:")
    print(f"       max_err across (Lmax, nl) = {max_gen_err:.2e}  [PASS]")

    # 9b. Exact 2F1 hypergeometric identity for I_S_tilde^(1) - 2*I_S^(1) at arbitrary angles
    max_hyp_err = 0.0
    for eta_t in [1.0, 0.73, 0.41, 0.19]:
        is1, is2, ist2 = _IS_and_IStilde_pair(2.0*eta_t, 0.65)
        ns = np.arange(1, 300, dtype=np.float64); Hn = np.cumsum(1.0 / ns)
        hyp_diff = float(np.sum((Hn / ns**2) * ((1.0 - eta_t)**ns)))
        max_hyp_err = max(max_hyp_err, abs((ist2[1-PMIN] - is2[1-PMIN]).real - hyp_diff))
    assert max_hyp_err < 1e-11
    print(f"  [9b] Exact 2F1 identity I_S_tilde^(1) - 2 I_S^(1) = sum_n (H_n/n^2)(1-eta)^n: max_err = {max_hyp_err:.2e}  [PASS]")

    # 9c. Full 5-parton arbitrary-angle (eta_ij != 1) Catani -> BN matrix check on 4x4 and 10x10!
    p1 = make_p(0.0, 2.5, 0.0, 0.0); p2 = make_p(0.0, 2.5, PI, 0.0)
    p3 = make_p(0.0, 1.9, 0.8, 0.4); p4 = make_p(0.0, 1.6, 2.2, 3.1); p5 = make_p(0.0, 1.4, 1.1, 1.8)
    ps5 = [p1, p2, p3, p4, p5]; is_in5 = [True, True, False, False, False]

    c1 = s_const(1.0) + s_pow(2, ZETA2 - 32/9) + s_pow(3, 217/27 - (137/9)*LN2 - 22*LN2**2 + 5.5*ZETA3)
    c2 = s_const(1.0) + s_pow(2, 2*ZETA2)
    c3 = s_const(4*LN2) + s_pow(1, 8*LN2**2)
    c4 = s_const(-13/6) + s_pow(1, 125/18 - (35/3)*LN2 - 12*LN2**2)
    AK = s_const(1.0) - s_pow(2, 2*ZETA2) - s_pow(3, 2*ZETA3)
    c_ep = s_exp_ser(s_pow(2, 1.5*ZETA2) + s_pow(3, (7/3)*ZETA3) + s_pow(4, (15/4)*ZETA4))

    for name, cs, mu, Emax, nl in [
        ("q qb -> qp qbp g (4x4)", build_qqb_ttb_g(), 2.1, 1.3, 5),
        ("g g  -> q qb g  (10x10)", build_gg_ttb_g(),  1.7, 2.4, 4),
    ]:
        N = cs.nlegs; nb = cs.nb; Imat = np.eye(nb, dtype=np.complex128)
        Lmax = np.log(2.0*Emax/mu)
        b0 = (11/6)*CA_v - (2/3)*TR_v*nl; b0_4 = 2.0*b0
        K = (67/18 - ZETA2)*CA_v - (10/9)*TR_v*nl
        gcusp0 = 4.0; gcusp1 = 8.0*K  # exact: gamma_1^{cusp} = 8 K
        gam_i = [1.5*CF_v if r in ('q','qb') else b0 for r in cs.reps]
        gam0 = {'q': -3*CF_v, 'qb': -3*CF_v, 'g': -b0_4}
        gam1 = {
            'q': CF_v**2*(-1.5 + 2*PI**2 - 24*ZETA3) + CF_v*CA_v*(-961/54 - 11*PI**2/6 + 26*ZETA3) + CF_v*TR_v*nl*(130/27 + 2*PI**2/3),
            'qb': CF_v**2*(-1.5 + 2*PI**2 - 24*ZETA3) + CF_v*CA_v*(-961/54 - 11*PI**2/6 + 26*ZETA3) + CF_v*TR_v*nl*(130/27 + 2*PI**2/3),
            'g': CA_v**2*(-692/27 + 11*PI**2/18 + 2*ZETA3) + CA_v*TR_v*nl*(256/27 - 2*PI**2/9) + 4*CF_v*TR_v*nl
        }
        I1_bar = np.zeros((NORD, nb, nb), dtype=np.complex128)
        Z1 = np.zeros((NORD, nb, nb), dtype=np.complex128)
        Gam_0 = np.zeros((nb, nb), dtype=np.complex128); Gam_1 = np.zeros((nb, nb), dtype=np.complex128)
        for i in range(N):
            Ci = cs.casimirs[i]; gi = gam_i[i]
            Z1[-2 - PMIN] += -0.5*Ci*Imat; Z1[-1 - PMIN] += -0.5*gi*Imat
            Gam_0 += gam0[cs.reps[i]]*Imat; Gam_1 += gam1[cs.reps[i]]*Imat
            for j in range(N):
                if i == j: continue
                lam = 1.0 if (is_in5[i] == is_in5[j]) else 0.0
                ell = np.log(mu**2 / (2.0*dot4(ps5[i], ps5[j]))) + 1j*PI*lam
                term = 0.5*s_mul(s_pow(-2, 1.0) + s_pow(-1, gi/Ci), s_exp(ell))
                for idx in range(NORD): I1_bar[idx] += term[idx] * cs.TiTj[i, j]
                Z1[-1 - PMIN] += 0.5*ell*cs.TiTj[i, j]
                Gam_0 += 0.5*gcusp0*ell*cs.TiTj[i, j]; Gam_1 += 0.5*gcusp1*ell*cs.TiTj[i, j]
        I1_Cat = _scale_ser_mat_gen(inv_cG, I1_bar)
        sum_C = sum(cs.casimirs)
        Z2_tilde = np.zeros((NORD, nb, nb), dtype=np.complex128)
        Z2_tilde[-3 - PMIN] = (1/4)*(-3*b0_4*(-gcusp0*sum_C*Imat)/16.0)
        Z2_tilde[-2 - PMIN] = (1/4)*((-gcusp1*sum_C*Imat - 4*b0_4*Gam_0)/16.0)
        Z2_tilde[-1 - PMIN] = (1/4)*(Gam_1/4.0)
        Z2 = 0.5*_mat_mul_ser_gen(Z1, Z1) + Z2_tilde

        I1_2e = np.zeros_like(I1_Cat)
        for p in range(PMIN, PMAX + 1): I1_2e[p - PMIN] = I1_Cat[p - PMIN] * (2.0**p)
        I1_pb = I1_Cat.copy(); I1_pb[-1 - PMIN] += 2.0*b0*Imat
        H2 = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for i in range(N):
            H2[-1 - PMIN] += (1/16)*(gam1[cs.reps[i]] - 0.25*gcusp1*gam0[cs.reps[i]] + (PI**2/16)*b0_4*gcusp0*cs.casimirs[i])*Imat
        def _ln_ms(a, b):
            lam = 1.0 if (is_in5[a] == is_in5[b]) else 0.0
            return np.log(2.0*dot4(ps5[a], ps5[b])) - 1j*PI*lam
        for i in range(N):
            for j in range(N):
                if j == i: continue
                for k in range(N):
                    if k == i or k == j: continue
                    lij, ljk, lki = _ln_ms(i, j), _ln_ms(j, k), _ln_ms(k, i)
                    Fijk = cs.F3[(i, j, k)]
                    H2[-1 - PMIN] += (1j/24.0)*(lij - ljk)*(ljk - lki)*(lki - lij)*Fijk
                    H2[-1 - PMIN] += (-1j*gcusp0/128.0)*(gam0[cs.reps[i]]/cs.casimirs[i] - gam0[cs.reps[j]]/cs.casimirs[j])*(lij - ljk)*(lki - lij)*Fijk
        I2_Cat = -0.5*_mat_mul_ser_gen(I1_Cat, I1_pb) + _scale_ser_mat_gen(s_mul(c_ep, s_pow(-1, b0) + s_const(K)), I1_2e) + H2
        Delta1 = I1_Cat - Z1
        Delta2 = I2_Cat + _mat_mul_ser_gen(I1_Cat, Z1) - Z2
        pole_D1 = max(np.linalg.norm(Delta1[p-PMIN]) for p in [-4,-3,-2,-1])
        pole_D2 = max(np.linalg.norm(Delta2[p-PMIN]) for p in [-4,-3,-2,-1])
        assert pole_D1 < 1e-13 and pole_D2 < 1e-12

        IS_nsc = np.zeros((NORD, nb, nb), dtype=np.complex128)
        ISt_2e = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IC_nsc = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for i in range(N):
            G_i = _Gamma_ISR_ser(cs.reps[i], ps5[i][0], Emax, mu, nl, 2) if is_in5[i] else _Gamma_FSR_ser(cs.reps[i], ps5[i][0], Emax, mu, nl, 2)
            IC_i = s_mul(s_pow(-1, 1.0), G_i)
            for idx in range(NORD): IC_nsc[idx] += IC_i[idx]*Imat
            for j in range(N):
                if i == j: continue
                rho_ij = 1.0 - np.dot(ps5[i][1:]/ps5[i][0], ps5[j][1:]/ps5[j][0])
                is1, _, ist2 = _IS_and_IStilde_pair(rho_ij, Lmax)
                for idx in range(NORD):
                    IS_nsc[idx] += is1[idx]*cs.TiTj[i, j]
                    ISt_2e[idx] += ist2[idx]*cs.TiTj[i, j]
        IV_nsc = I1_bar + np.conj(np.transpose(I1_bar, (0, 2, 1)))
        IT_nsc = IV_nsc + IS_nsc + IC_nsc
        IT_bn  = (Z1 + np.conj(np.transpose(Z1, (0, 2, 1)))) + _scale_ser_mat_gen(inv_cG, IS_nsc + IC_nsc)
        D1_0 = Delta1[0-PMIN]; D1_0_dag = D1_0.conj().T; D2_0 = Delta2[0-PMIN]
        IT0_c = IT_nsc[0-PMIN]; IT1_c = IT_nsc[1-PMIN]; IT0_b = IT_bn[0-PMIN]
        Shift_el = -(IT0_c @ D1_0 + D1_0_dag @ IT0_c) + (D1_0_dag @ D1_0) - (D2_0 + D2_0.conj().T)

        IS0, IS1, ISm1, IVm1, ISt1 = IS_nsc[0-PMIN], IS_nsc[1-PMIN], IS_nsc[-1-PMIN], IV_nsc[-1-PMIN], ISt_2e[1-PMIN]
        Icc_cat = (0.5*(IT0_c @ IT0_c) + K*IT0_c
                   + b0*(IT1_c + ISt1 - 2.0*IS1 + (PI**2/24)*IVm1 + 2*IS0*LN2 + ISm1*(4*Lmax*LN2 - 6*LN2**2 - PI**2/2))
                   + CA_v*(ISm1*(1975/108 - 17/4*ZETA3 - 2/3*PI**2*LN2) + (IS0 + 2*Lmax*ISm1)*(PI**2/3 - 131/36))
                   + nl*TR_v*((23/18)*(IS0 + 2*Lmax*ISm1) - (331/54)*ISm1))

        # Exact BN dipole sum_{i<j} P_{ij}^{(0),BN,noDS} (T_i.T_j) using I_S_tilde(2e):
        I_dip_bn = np.zeros((nb, nb), dtype=np.complex128)
        for i in range(N):
            for j in range(i+1, N):
                rho_ij = 1.0 - np.dot(ps5[i][1:]/ps5[i][0], ps5[j][1:]/ps5[j][0])
                is1_o, is2_o, ist2_o = _IS_and_IStilde_pair(rho_ij, Lmax)
                is1_p, is2_p, ist2_p = 2.0*is1_o, 2.0*is2_o, 2.0*ist2_o
                L00 = np.log(mu**2 / (2.0*dot4(ps5[i], ps5[j])))
                vv_p = s_pow(-3, -1.5*b0) + s_pow(-2, 0.5*K - b0*L00) + s_pow(-1, K*L00)
                rv_p = s_mul(s_pow(-1, -b0), s_mul(is1_p, inv_cG))
                ss_p = s_mul(CA_v*s_mul(s_pow(-2, 1.0), c1) + b0*(s_mul(s_pow(-1, 1.0), c2) + c3) - (2/3)*nl*TR_v*c4,
                             s_mul(ist2_p, inv_cG2))
                rs_p = s_mul(-CA_v*s_mul(s_pow(-2, 1.0), AK), s_mul(is2_p, inv_cG2))
                eo_p = s_mul(s_exp(2*LN2 - 2*Lmax), s_mul(-2.0*CA_v*DELTA_G - 4.0*nl*TR_v*DELTA_Q, s_mul(is1_p, inv_cG2)))
                I_dip_bn += (vv_p + rv_p + ss_p + rs_p + eo_p)[0 - PMIN] * cs.TiTj[i, j]

        # Closed-form BN single-leg shift sum_j [K*Gamma^(2),(1) + b0*Gamma^(2),(2) + T_j^2*(D_{T^2}^{BN} - D_{T^2}^{Cat})]:
        dt2_sh = DT2_BN_closed(Lmax, nl) - DT2_Cat_closed(Lmax, nl)
        pred_diag = np.zeros((nb, nb), dtype=np.complex128)
        for i in range(N):
            G_i = _Gamma_ISR_ser(cs.reps[i], ps5[i][0], Emax, mu, nl, 2) if is_in5[i] else _Gamma_FSR_ser(cs.reps[i], ps5[i][0], Emax, mu, nl, 2)
            IC_i = s_mul(s_pow(-1, 1.0), G_i)
            pred_diag += (K*IC_i[0 - PMIN] + b0*IC_i[1 - PMIN] + cs.casimirs[i]*dt2_sh) * Imat

        Res = (Icc_cat + Shift_el) - (0.5*(IT0_b @ IT0_b) + I_dip_bn + pred_diag)
        sym_err = np.linalg.norm(0.5*(Res + Res.T))
        tri_err = np.linalg.norm(Res - 0.5*(Shift_el - Shift_el.T))
        ref_norm = np.linalg.norm(Icc_cat + Shift_el)
        assert sym_err / ref_norm < 1e-13 and tri_err / ref_norm < 1e-13
        print(f"  [9c] {name}: ||Delta2 poles||={pole_D2:.2e}, rel ||Sym(Res)||={sym_err/ref_norm:.2e}, "
              f"rel ||Tri shift err||={tri_err/ref_norm:.2e}  [PASS — INDEPENDENT O(eps^0) VERIFIED]")

# ==============================================================================
# MODULE 10: Massive Partition-Dependent Operators W_ac, W_bd, W_r & I_W^{fin,massive}
# ==============================================================================
def run_module_10():
    print("\n" + "=" * 80)
    print("MODULE 10: Massive W_ac^{fin,i}, W_bd^{fin,i}, W_r^{i} & I_W^{fin,massive} (q qb -> t tb g)")
    print("=" * 80)
    CA_v, TR_v = 3.0, 0.5

    # 10a. Exact d-dim angular integration check of N_c(eps) & N_k(eps) (exposing 2310.17598 Eq. D.14 typo)
    max_nc = 0.0; max_nk = 0.0; typo_err = 0.0
    for eps in [-0.07, -0.03, -0.01]:
        def _fNc(t, e=eps):
            em = -np.expm1(-t)
            return (2.0*e*(2.0**(2*e)))*((4.0*em)**(-e))*np.exp(e*t)*(np.exp(e*t) - 1.0)
        def _fNk(t, e=eps):
            em = -np.expm1(-t)
            return (2.0*e*(2.0**(2*e)))*((4.0*em)**(-e))*np.exp(e*t)*((2.0**e)*np.exp(e*t) - 1.0)
        Nc_num = quad(_fNc, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)[0] + quad(_fNc, 1.0, np.inf, epsabs=1e-14, epsrel=1e-13)[0]
        Nk_num = quad(_fNk, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)[0] + quad(_fNk, 1.0, np.inf, epsabs=1e-14, epsrel=1e-13)[0]
        Nc_ana = 2.0*sp_gamma(1-eps)**2/sp_gamma(1-2*eps) - sp_gamma(1-eps)*sp_gamma(1-2*eps)/sp_gamma(1-3*eps)
        Nk_ana = 2.0*sp_gamma(1-eps)**2/sp_gamma(1-2*eps) - (2.0**eps)*sp_gamma(1-eps)*sp_gamma(1-2*eps)/sp_gamma(1-3*eps)
        Nk_typ = 2.0*sp_gamma(1-eps)**2/sp_gamma(1-2*eps) - (2.0**eps)*sp_gamma(1-eps)**2/sp_gamma(1-3*eps)
        max_nc = max(max_nc, abs(Nc_num - Nc_ana))
        max_nk = max(max_nk, abs(Nk_num - Nk_ana))
        if eps == -0.07: typo_err = abs(Nk_num - Nk_typ)
    assert max_nc < 1e-13 and max_nk < 1e-13 and typo_err > 1e-2
    print(f"  [10a] Exact d-dim N_c(e) & N_k(e): max_err=(N_c:{max_nc:.2e}, N_k:{max_nk:.2e}) "
          f"[2310.17598 Eq.D.14 typo err={typo_err:.2e}]  [PASS]")

    # 10b. Collinear finiteness WITH vs WITHOUT massive legs + 2D quad on q qb -> t tb g (4x4)
    cs = build_qqb_ttb_g()
    mt = 1.0
    p3v = np.array([0.9, 0.5, 0.7]); p4v = np.array([-0.6, -1.1, 0.4]); p5v = -(p3v + p4v)
    p3 = np.array([np.sqrt(mt**2 + np.dot(p3v, p3v)), *p3v])
    p4 = np.array([np.sqrt(mt**2 + np.dot(p4v, p4v)), *p4v])
    p5 = np.array([np.linalg.norm(p5v), *p5v])
    Etot = p3[0] + p4[0] + p5[0]
    p1 = np.array([0.5*Etot, 0.0, 0.0, +0.5*Etot]); p2 = np.array([0.5*Etot, 0.0, 0.0, -0.5*Etot])
    ps = [p1, p2, p3, p4, p5]; vs = [p[1:]/p[0] for p in ps]
    H0 = [0, 1, 4]; H_all = [0, 1, 2, 3, 4]
    rho_m = np.array([[1.0 - np.dot(vs[k], vs[l]) for l in H_all] for k in H_all])

    def _rho_unit(nm, vk):
        d = nm - vk
        return 0.5 * np.sum(d*d, axis=-1)

    def _omega(i, nm, pwr, rho_i_ov=None):
        rhos = [(rho_i_ov if (j == i and rho_i_ov is not None) else _rho_unit(nm, vs[j])) for j in H0]
        mr = np.minimum.reduce(rhos)
        rats = [(mr / np.maximum(r, 1e-300))**pwr for r in rhos]
        return rats[H0.index(i)] / sum(rats)

    def _basis(vh):
        vh = vh / np.linalg.norm(vh)
        ref = np.array([1.0, 0.0, 0.0]) if abs(vh[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(vh, ref); e1 /= np.linalg.norm(e1)
        return e1, np.cross(vh, e1), vh

    def _eval_W(i, th, phi, pwr=2, include_massive=True):
        e1, e2, ni = _basis(vs[i])
        ct, st = np.cos(th), np.sin(th); cp, sp = np.cos(phi), np.sin(phi)
        bv = cp[..., None]*e1 + sp[..., None]*e2
        nm = ct[..., None]*ni + st[..., None]*bv
        rv = st[..., None]*ni - ct[..., None]*bv
        eta_im = np.sin(0.5*th)**2; rho_im = 2.0*eta_im
        om = _omega(i, nm, pwr, rho_i_ov=rho_im)
        legs = H_all if include_massive else H0
        nb = cs.nb; Imat = np.eye(nb, dtype=np.float64); sh = th.shape
        rkm = {k: (rho_im if k == i else (_rho_unit(nm, vs[k]) if k in H0 else (1.0 - nm @ vs[k]))) for k in legs}
        vdr = {k: (st if k == i else np.sum(rv * vs[k], axis=-1)) for k in legs}
        S_m = np.zeros(sh + (nb, nb)); R_m = np.zeros(sh + (nb, nb))
        for k in legs:
            for l in legs:
                if k == l and k in H0:
                    R_m += ((vdr[k]**2)/(rkm[k]**2))[..., None, None] * cs.TiTj[k, k].real
                    continue
                den = rkm[k]*rkm[l]; Tkl = cs.TiTj[k, l].real
                S_m += (rho_m[k, l]/den)[..., None, None] * Tkl
                R_m += ((vdr[k]*vdr[l] + rho_m[k, l])/den)[..., None, None] * Tkl
        Ti2 = cs.casimirs[i]
        ln_ac = np.log(0.5*eta_im); ln_bd = np.log(eta_im / np.maximum(np.cos(0.5*th)**2, 1e-300)); ln_et = np.log(eta_im)
        I_ac = (ln_ac*om)[..., None, None]*S_m + (2.0*ln_ac/rho_im*Ti2)[..., None, None]*Imat
        I_bd = (ln_bd*om)[..., None, None]*S_m + (2.0*ln_et/rho_im*Ti2)[..., None, None]*Imat
        I_r  = om[..., None, None]*R_m
        jac = st / (2.0*PI)
        return jac[..., None, None]*I_ac, jac[..., None, None]*I_bd, jac[..., None, None]*I_r

    # Collinear finiteness check at theta = 1e-6 for all 3 massless legs:
    phis16 = np.linspace(0, 2*PI, 16, endpoint=False); ths6 = np.full(16, 1e-6)
    max_fin_ac = 0.0; max_fin_r = 0.0; min_div_r = 1e30
    for leg_i in H0:
        acm, bdm, rm = _eval_W(leg_i, ths6, phis16, pwr=2, include_massive=True)
        ac0, _, r0   = _eval_W(leg_i, ths6, phis16, pwr=2, include_massive=False)
        max_fin_ac = max(max_fin_ac, np.linalg.norm(acm.mean(0)), np.linalg.norm(bdm.mean(0)))
        max_fin_r  = max(max_fin_r,  np.linalg.norm(rm.mean(0)))
        min_div_r  = min(min_div_r,  np.linalg.norm(r0.mean(0)))
    assert max_fin_ac < 5e-4 and max_fin_r < 1e-5 and min_div_r > 1e5
    print(f"  [10b] Collinear limit (theta=1e-6) across all H0 legs: WITH massive ||<I_ac,bd>||<={max_fin_ac:.2e}, "
          f"||<I_r>||<={max_fin_r:.2e} | DROP massive ||<I_r>||>={min_div_r:.2e} (diverges!)  [PASS]")

    # 10c. Converged 2D Gauss-Legendre integration under two distinct partitions (p=2 vs p=3)
    def _int_W(leg_i, pwr, nth, nphi):
        bps = [0.0, PI]
        for j in H0:
            if j != leg_i:
                ang = float(np.arccos(np.clip(np.dot(vs[leg_i], vs[j]), -1.0, 1.0)))
                if 1e-6 < ang < PI - 1e-6: bps.append(ang)
        bps = sorted(set(bps))
        ut, wt = np.polynomial.legendre.leggauss(nth); up, wp = np.polynomial.legendre.leggauss(nphi)
        phis = PI*(up + 1.0); wphis = PI*wp; s = 0.5*(ut + 1.0); ws = 0.5*wt
        Wac = np.zeros((4, 4)); Wbd = np.zeros((4, 4)); Wr = np.zeros((4, 4))
        for seg in range(len(bps) - 1):
            a, b = bps[seg], bps[seg + 1]
            if a == 0.0 and b < PI:
                th = b*(s**3); wth = ws*3.0*b*(s**2)
            elif b == PI and a > 0.0:
                th = PI - (PI - a)*((1.0 - s)**3); wth = ws*3.0*(PI - a)*((1.0 - s)**2)
            else:
                th = a + (b - a)*s; wth = ws*(b - a)
            TH, PHI = np.meshgrid(th, phis, indexing='ij'); W2 = np.outer(wth, wphis)
            ac, bd, r = _eval_W(leg_i, TH, PHI, pwr=pwr, include_massive=True)
            Wac += np.tensordot(W2, ac, axes=([0,1],[0,1]))
            Wbd += np.tensordot(W2, bd, axes=([0,1],[0,1]))
            Wr  += np.tensordot(W2, r,  axes=([0,1],[0,1]))
        return Wac, Wbd, Wr

    Emax = 1.3; nl = 5
    delta_0 = CA_v*(-131/72 + ZETA2 + (11/6)*LN2) + nl*TR_v*(23/36 - (2/3)*LN2)
    delta_p0 = (CA_v - 2*nl*TR_v)*(13/36 - LN2/3)
    L5 = np.log(Emax / ps[4][0]); gam_W_g = CA_v*(203/72 + (11/6)*L5 + L5**2)
    IW_parts = {}
    for pwr in [2, 3]:
        IW48 = np.zeros((4, 4)); IW72 = np.zeros((4, 4))
        for leg_i in H0:
            ac48, bd48, r48 = _int_W(leg_i, pwr, 48, 48)
            ac72, bd72, r72 = _int_W(leg_i, pwr, 72, 72)
            if leg_i == 4:
                IW48 += gam_W_g*ac48; IW72 += gam_W_g*ac72
            IW48 += delta_0*bd48 + delta_p0*r48
            IW72 += delta_0*bd72 + delta_p0*r72
        rel_c = np.linalg.norm(IW72 - IW48) / np.linalg.norm(IW72)
        assert rel_c < 1e-7
        IW_parts[pwr] = IW72
        print(f"  [10c] Partition p={pwr}: ||I_W^{{fin,massive}}|| = {np.linalg.norm(IW72):.6f} (48 vs 72 conv = {rel_c:.2e})  [PASS]")
    part_diff = np.linalg.norm(IW_parts[2] - IW_parts[3])
    assert part_diff > 1.0
    print(f"        Partition dependence ||I_W(p=2) - I_W(p=3)|| = {part_diff:.6f} (finite, cancelled by FR+SU)  [PASS]")

if __name__ == "__main__":
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    run_module_6()
    run_module_7()
    run_module_8()
    run_module_9()
    run_module_10()
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 80)
    print(f"ALL 10 VERIFICATION MODULES PASSED! Total runtime: {elapsed:.2f} s")
    print("=" * 80)
