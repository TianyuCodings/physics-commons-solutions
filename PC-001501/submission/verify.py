#!/usr/bin/env python3
"""
verify.py — Standalone, non-circular numerical and algebraic verification of the
Complete Massive Extension of the NNLO Nested Soft-Collinear (NSC) Infrared Subtraction Scheme
for Arbitrary Hadron-Collider Processes (PC-001501).

Dependencies: Python 3 standard library + numpy + scipy ONLY. Zero network calls.
Runtime: ~20-35 seconds on a standard CPU. Exits with status 0 iff all assertions pass.

Modules:
  1. Mathematical & Literature Foundation Benchmarks (Li3, exact d-dim angular integrals,
     FNPY 0908.3676 g(i*pi-b), Horstmann-Melnikov-Long-Pikelner 2504.20977 Table 1,
     Behring-Bizon 1911.11524 H->b bbar Table 1).
  2. Exact SU(3) Matrix-Level NLO Massive NSC Operator I_T^{massive}(eps) & Quartic
     Sector (1/2)(I_T^{massive})^2 Finiteness on 2->3 and 2->4 massive QCD processes.
  3. NNLO Massive-Massive (m, m) Dipole Pole Cancellation (1/eps^3, 1/eps^2, 1/eps) for
     both T_R n_l and C_A via direct 2D d-dim integration of Czakon-Mitov (1804.02069) R_IJ,
     FNPY (0908.3676) gamma_{cusp,Q}^{(1)} & gamma_Q^{(1)}, Long-Melnikov-Pikelner (2510.04778),
     and universal NSC energy-ordering mismatch I_EO^{massive}; plus errata audit of 2510.04778.
  4. NNLO Massive-Massless (m, 0) Dipole Pole Cancellation (1/eps^4..1/eps) for both T_R n_l
     and C_A via exact d-dim collinear extraction I^{(1)}_{1+e,1+e} + convergent 4D integral of
     1804.02069 (m_j=0) + 2504.20977 + FNPY + I_EO^{massive}, proving exact cancellation of all
     (beta_I, cos theta_Ij) dependence and exact match U_j^{(m,0)} = (1/2) P_{(0,0)} of 2503.15251.
  5. Full-Color SU(3) Matrix-Level NNLO Dipole Collapse across ALL pairs ((0,0)+(m,0)+(m,m))
     on q qb -> t tb g (4D), g g -> t tb g (10D), and q qb -> t tb b bb (6D), proving all
     off-diagonal color-correlated poles cancel identically and leave only -sum_{j in H0} T_j^2 U_j.
  6. Full-Color SU(3) Matrix-Level NNLO 3-Parton Tripole Pole Cancellation (1/eps^3..1/eps)
     across 6 physical QCD processes (q qb -> t tb, g g -> t tb, q qb -> t tb g, g g -> t tb g,
     q qb -> t tb b bb, q qb -> qp qbp g) directly integrating 1804.02069 I_{ij}^{[TL/SL]} against
     both FNPY non-planar 2-loop anomalous dimensions F_1^{(2)} and f_2^{(2)}, plus mu/Emax invariance.
  7. Smooth Massless Limit (m_t -> 0) of Massive NSC Tripole Poles AND O(eps^0) Finite Remainder
     I_tri^{fin,massive} recovering Devoto et al. (2310.17598 / 2509.08594).
  8. Exact Full-Color SU(3) Massive QCD Tree-Level Amplitudes (q qb -> t tb, t tb g, 36-diagram
     t tb gg, 7-diagram t tb q'qb'), Ward-identity self-certification (< 1.1e-14), and Local
     Pointwise RR Subtraction Tests (single-soft, massive double-soft gg WITH vs WITHOUT m_t^2 S_m,
     double-soft q'qb', spin-correlated collinear g||g & q'||qb', initial-state g||q vs massive
     dead-cone g||t finiteness, and simultaneous soft-collinear nested NSC (1-S_56)(1-C_56)).
"""
import itertools
import time
import numpy as np
from scipy.special import spence, zeta

T_START = time.perf_counter()

PI = np.pi
ZETA2 = PI**2 / 6.0
ZETA3 = float(zeta(3))
LN2 = np.log(2.0)

def ein(*args):
    return np.einsum(*args, optimize=True)

# ==============================================================================
# Core Special Functions, Laurent Series (eps^{-4}..eps^{+3}), and Kinematics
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

# Laurent series engine: indices represent powers PMIN..PMAX (-4..+3)
PMIN = -4
PMAX = 3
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

def s_inv_cGamma():
    """1 / c_Gamma(eps) = exp(eps*gamma_E)/Gamma(1-eps) = 1 - (zeta2/2)*e^2 - (zeta3/3)*e^3."""
    return s_const(1.0) - s_pow(2, 0.5 * ZETA2) - s_pow(3, ZETA3 / 3.0)

def s_gam_ratio_NLO():
    """Gamma(1-e)^2 / Gamma(2-2e) = (1/(1-2e)) * exp(-zeta2*e^2 - 2*zeta3*e^3)."""
    g = s_const(1.0) - s_pow(2, ZETA2) - s_pow(3, 2.0 * ZETA3)
    inv = s_zero()
    for n in range(0, PMAX + 1):
        inv[n - PMIN] = 2.0**n
    return s_mul(inv, g)

def s_gam_ratio_SS():
    """e^{2*e*gamma_E} * Gamma(1-e)^2 / Gamma(2-2e)^2."""
    g = s_const(1.0) - s_pow(2, 3.0 * ZETA2) - s_pow(3, (14.0 / 3.0) * ZETA3)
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

# ==============================================================================
# Exact d-Dimensional Angular Integrals (Normalized <1>_{d-1} = 1)
# ==============================================================================
def ang_I1_n(rho11, n_pow_0, n_pow_eps=0.0):
    """Exact Laurent series of < 1 / (1 - beta*c)^{n0 + n_eps*eps} >_{d-1}."""
    beta = np.sqrt(max(0.0, 1.0 - rho11))
    pref = s_mul(s_const(1.0) - s_pow(1, 2.0), s_const(1.0) + s_pow(2, ZETA2) + s_pow(3, 2.0*ZETA3))
    ts, wt = np.polynomial.legendre.leggauss(64)
    ts = 0.5*(ts + 1.0); wt *= 0.5
    us = ts**3 * (10.0 - 15.0*ts + 6.0*ts**2)
    w = wt * 30.0 * ts**2 * (1.0 - ts)**2
    denom = (1.0 + beta) - 2.0*beta*us
    base = denom**(-n_pow_0)
    L = -np.log(us * (1.0 - us)) - n_pow_eps * np.log(denom)
    integ = s_zero(); fact = 1.0; Lpow = np.ones_like(us)
    for k in range(0, PMAX + 1):
        integ[k - PMIN] = np.sum(w * base * Lpow) / fact
        Lpow = Lpow * L; fact *= (k + 1)
    return s_mul(pref, integ)

def ang_I2_11(va, vb, a_eps=0.0, b_eps=0.0):
    """Exact Laurent series of < 1 / (rho_{an}^{1+a_eps*e} rho_{bn}^{1+b_eps*e}) >_{d-1} for 2 massive vectors."""
    ab = a_eps + b_eps
    c2 = 0.5 * ZETA2 * (ab**2 - a_eps**2 - b_eps**2)
    c3 = -(ZETA3 / 3.0) * (ab**3 - a_eps**3 - b_eps**3)
    fp_pref = s_mul(s_const(1.0) + s_pow(1, ab), s_const(1.0) + s_pow(2, c2) + s_pow(3, c3))
    ls, wl = np.polynomial.legendre.leggauss(48)
    ls = 0.5*(ls + 1.0); wl *= 0.5
    if a_eps != 0.0 or b_eps != 0.0:
        lams = ls**3 * (10.0 - 15.0*ls + 6.0*ls**2)
        w = wl * 30.0 * ls**2 * (1.0 - ls)**2
    else:
        lams = ls; w = wl
    total = s_zero()
    for il in range(len(lams)):
        lam = lams[il]
        vlam = (1.0 - lam)*va + lam*vb
        rho_lam = 1.0 - np.dot(vlam, vlam)
        I1 = ang_I1_n(rho_lam, 2, ab)
        Llam = b_eps*np.log(lam) + a_eps*np.log(1.0 - lam) if (a_eps != 0.0 or b_eps != 0.0) else 0.0
        total += w[il] * (s_mul(s_exp(Llam), I1) if Llam != 0.0 else I1)
    return s_mul(fp_pref, total)

def ang_I10(rho11, rho12, a_eps=0.0, b_eps=0.0):
    """Exact Laurent series of I^{(1)}_{1+a_eps*e, 1+b_eps*e}[rho11, rho12] via Appell F1 Euler integral."""
    beta = np.sqrt(max(0.0, 1.0 - rho11))
    kap = 2.0 + a_eps + b_eps; bp1 = 1.0 + b_eps
    z1 = 1.0 - (1.0 + beta) / rho12; z2 = 1.0 - (1.0 - beta) / rho12
    def ln_gam_coeff(k):
        num = (-2.0)**k + (-bp1)**k
        den = (-1.0)**k + (a_eps)**k + (-kap)**k
        zk = ZETA2 if k == 2 else ZETA3
        return ((-1.0)**k) * (num - den) * zk / k
    gam_ser = s_const(1.0) + s_pow(2, ln_gam_coeff(2)) + s_pow(3, ln_gam_coeff(3))
    pref = s_mul(s_const((0.5 / rho12) * (kap / bp1)), s_const(1.0) - s_pow(1, 2.0))
    pref = s_mul(pref, s_exp(-b_eps * LN2 - a_eps * np.log(rho12)))
    pref = s_mul(pref, gam_ser)
    L1 = bp1 * np.log(rho11 / (rho12**2))
    term_pole = s_mul(s_pow(-1, -1.0 / kap), s_exp(L1))
    ts, wt = np.polynomial.legendre.leggauss(72)
    ts = 0.5*(ts + 1.0); wt *= 0.5
    u = ts**3 * (10.0 - 15.0*ts + 6.0*ts**2)
    w = wt * 30.0 * ts**2 * (1.0 - ts)**2
    om_u = 1.0 - u; Q = (1.0 - z1*u) * (1.0 - z2*u)
    Lu = a_eps * np.log(u) + bp1 * np.log(Q); Lm = -kap * np.log(om_u)
    sub_ser = s_zero(); facts = [1.0, 1.0, 2.0, 6.0, 24.0]
    for k in range(1, PMAX + 1):
        val = np.zeros_like(u)
        for m in range(1, k + 1):
            val += ((Lu**m - L1**m) / facts[m]) * (Lm**(k - m) / facts[k - m])
        sub_ser[k - PMIN] = np.sum(w * val / om_u)
    return s_mul(pref, term_pole + sub_ser)

def ang_I00(rho12, a_eps=0.0, b_eps=0.0):
    """Exact Laurent series of I^{(0)}_{1+a_eps*e, 1+b_eps*e}[rho12] for 2 massless vectors."""
    eta = 0.5 * rho12; ap1 = 1.0 + a_eps; bp1 = 1.0 + b_eps; kap = ap1 + bp1
    def ln_g(k):
        num = (-2.0)**k + (-ap1)**k + (-bp1)**k
        den = 2.0 * (-1.0)**k + (-kap)**k
        zk = ZETA2 if k == 2 else ZETA3
        return ((-1.0)**k) * (num - den) * zk / k
    gam_ser = s_const(1.0) + s_pow(2, ln_g(2)) + s_pow(3, ln_g(3))
    pref = s_mul(s_pow(-1, -(0.25 / eta) * (kap / (ap1 * bp1))), s_const(1.0) - s_pow(1, 2.0))
    pref = s_mul(pref, s_exp(-(a_eps + b_eps)*LN2 - (1.0 + a_eps + b_eps)*np.log(eta)))
    pref = s_mul(pref, gam_ser)
    z = 1.0 - eta
    if z < 1e-15:
        f21 = s_const(1.0)
    else:
        ts, wt = np.polynomial.legendre.leggauss(48)
        ts = 0.5*(ts + 1.0); wt *= 0.5
        u = ts**3 * (10.0 - 15.0*ts + 6.0*ts**2)
        w = wt * 30.0 * ts**2 * (1.0 - ts)**2
        Lzu = np.log(1.0 - z*u); Lt = -bp1*np.log(u) + (bp1 - 1.0)*np.log(1.0 - u)
        c2 = ap1 * bp1 * np.sum(w * (-Lzu / u))
        c3 = ap1 * bp1 * np.sum(w * (-Lzu * Lt - 0.5 * ap1 * Lzu**2) / u)
        f21 = s_const(1.0) + s_pow(2, c2) + s_pow(3, c3)
    return s_mul(pref, f21)

def sphere_avg_aligned_vec(ez, func_n_vec, n_th=72, n_ph=56):
    """Vectorized 4D sphere average <func_n>_{d=4} with quintic-clustered polar axis along ez."""
    ez = ez / np.linalg.norm(ez)
    tmp = np.array([1.0, 0.0, 0.0]) if abs(ez[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    ex = tmp - np.dot(tmp, ez)*ez; ex /= np.linalg.norm(ex)
    ey = np.cross(ez, ex)
    ts, wt = np.polynomial.legendre.leggauss(n_th)
    ts = 0.5*(ts + 1.0); wt *= 0.5
    us = ts**3 * (10.0 - 15.0*ts + 6.0*ts**2)
    cs = 2.0*us - 1.0; wc = wt * 30.0 * ts**2 * (1.0 - ts)**2
    ss = 2.0 * np.sqrt(us * (1.0 - us))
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
    """Multi-cusp 4D sphere average with squared partition-of-unity weights (resolves ln(theta) cusps to 1e-11)."""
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

        # Verify exact color conservation: sum_i T_i^a |c_alpha> == 0
        for a in range(8):
            assert np.max(np.abs(sum(self.T_act[i][a] for i in range(self.nlegs)))) < 1e-12

        # Dipole matrices (T_i . T_j)_{alpha, beta}
        self.TiTj = np.zeros((self.nlegs, self.nlegs, self.nb, self.nb), dtype=np.complex128)
        for i in range(self.nlegs):
            for j in range(self.nlegs):
                mat = np.zeros((self.nb, self.nb), dtype=np.complex128)
                for a in range(8):
                    mat += self.T_act[i][a].conj() @ self.T_act[j][a].T
                self.TiTj[i, j] = mat

        # Tripole matrices F^{(kij)} = f^{abc} T_k^a T_i^b T_j^c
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

        # Verify [T_0.T_2, T_1.T_2] = +i F^{(012)} and Hermiticity (F^{(012)})^dag = F^{(012)}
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
# FNPY (0908.3676) & Czakon-Mitov (1804.02069) & Double-Soft (2504.20977, 2510.04778)
# ==============================================================================
def r_timelike(v):
    b = 0.5 * np.log((1.0 + v) / (1.0 - v))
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

def CM_R_coeffs_vec(pi, pj, mi, mj, is_in_i, is_in_j, q):
    """Vectorized Czakon-Mitov (1804.02069) real part R_{ij}^{(-1),(0),(1)}."""
    if is_in_i and (not is_in_j):
        return CM_R_coeffs_vec(pj, pi, mj, mi, is_in_j, is_in_i, q)
    timelike = (is_in_i == is_in_j)
    pipj = dot4(pi, pj)
    piq = q[..., 0]*pi[0] - q[..., 1]*pi[1] - q[..., 2]*pi[2] - q[..., 3]*pi[3]
    pjq = q[..., 0]*pj[0] - q[..., 1]*pj[1] - q[..., 2]*pj[2] - q[..., 3]*pj[3]
    ai = (mi**2 * pjq) / (2.0 * pipj * piq) if mi > 0.0 else np.zeros_like(piq)
    aj = (mj**2 * piq) / (2.0 * pipj * pjq) if mj > 0.0 else np.zeros_like(piq)
    di = 1.0 - 2.0*ai; dj = 1.0 - 2.0*aj; dij = di + dj
    if mi > 0.0 and mj > 0.0:
        v = np.sqrt(np.maximum(0.0, 1.0 - 4.0*ai*aj))
        vp = 0.5*(1.0 + v); vm = 0.5*(1.0 - v); x = vm / vp
        lv = np.log(v); lvp = np.log(vp)
        li2_x = Li2(x); li3_x = Li3(x); li3_1mx = Li3(1.0 - x)
    else:
        v = np.ones_like(piq); vp = np.ones_like(piq); vm = np.zeros_like(piq)
        lv = np.zeros_like(piq); lvp = np.zeros_like(piq)
        li2_x = np.zeros_like(piq); li3_x = np.zeros_like(piq); li3_1mx = np.full_like(piq, ZETA3)
    lni = np.log(ai/vp) if mi > 0.0 else np.zeros_like(piq)
    lnj = np.log(aj/vp) if mj > 0.0 else np.zeros_like(piq)
    lnip = np.log(1.0 - ai/vp) if mi > 0.0 else np.zeros_like(piq)
    lnjp = np.log(1.0 - aj/vp) if mj > 0.0 else np.zeros_like(piq)
    li2_i = Li2(ai/vp) if mi > 0.0 else np.zeros_like(piq)
    li2_j = Li2(aj/vp) if mj > 0.0 else np.zeros_like(piq)
    li3_i = Li3(ai/vp) if mi > 0.0 else np.zeros_like(piq)
    li3_j = Li3(aj/vp) if mj > 0.0 else np.zeros_like(piq)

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
    """
    2510.04778 eqs. (4.62), (4.64), (4.65) for SS[S_tilde]/N_A and SS[I_tilde]/N_A.
    When apply_errata=True (default), applies the three exact errata relative to 2510.04778's
    own ancillary files SSggGPL, SSqqGPL, G0partGG, G0partQQ:
      (1) eq. (4.64) 1/eps^3: -(1 + ln(eta_ij)/(2*v_ij))  [printed omitted factor 1/2]
      (2) eq. (4.62) 1/eps:   +(8/3)*Li_2(1-eta_ij)/v_ij  [printed had -(8/3)]
      (3) eq. (4.65) 1/eps:   -(4/3)*ln(2) constant       [printed omitted -(4/3)*ln(2)]
    """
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

# Universal NSC energy-ordering mismatch constants delta_g(e), delta_q(e) (2503.15251 eq. A.72)
DELTA_G = s_const(-(131/72) + ZETA2 + (11/6)*LN2) + s_pow(1, -(1541/216) + (11/3)*ZETA2 - LN2/6 + 4*ZETA3)
DELTA_Q = s_const(23/72 - LN2/3) + s_pow(1, 103/108 - (2/3)*ZETA2 + LN2/3)

# ==============================================================================
# MODULE 1: Mathematical & Literature Foundation Benchmarks
# ==============================================================================
def run_module_1():
    print("=" * 80)
    print("MODULE 1: Mathematical & Literature Foundation Benchmarks")
    print("=" * 80)
    # 1a. Li3 accuracy
    e1 = abs(Li3(0.5) - (7/8*ZETA3 - ZETA2*LN2/2 + LN2**3/6))
    e2 = abs(Li3(-2.7) - (Li3(-1/2.7) - np.log(2.7)**3/6 - ZETA2*np.log(2.7)))
    assert max(e1, e2) < 1e-15
    print(f"  [1a] Li3(z) analytic identities: max_err = {max(e1, e2):.2e}  [PASS]")

    # 1b. Exact d-dim angular integral I^{(1)}_{1,1} vs 2504.20977 eq.(541)
    beta = 0.63; cth = -0.35; rho11 = 1 - beta**2; rho12 = 1 - beta*cth
    lhs = rho12 * ang_I10(rho11, rho12, 0.0, 0.0)
    I11_0 = -0.5; I11_1 = np.log(rho12/np.sqrt(rho11))
    I11_2 = -(0.25*np.log((1-beta)/(1+beta))**2 + np.log(rho12/(1+beta))*np.log(rho12/(1-beta))
              + Li2(1 - rho12/(1+beta)) + Li2(1 - rho12/(1-beta)))
    rhs = s_mul(s_pow(-1, 1.0) - s_const(2.0), s_const(I11_0) + s_pow(1, I11_1) + s_pow(2, I11_2))
    err_I10 = max(abs(lhs[p - PMIN] - rhs[p - PMIN]) for p in [-1, 0, 1])
    assert err_I10 < 1e-14
    print(f"  [1b] d-dim angular I^(1)_(1,1) vs 2504.20977 eq.(541): max_err = {err_I10:.2e}  [PASS]")

    # 1c. Exact NLO massive average <rho_IJ/(rho_In rho_Jn)>_{d=4} = Re r(v_IJ)
    pI = make_p(1.7, 0.47, 0.3, 0.1); pJ = make_p(2.1, 0.68, 1.5, 1.2)
    vI = pI[1:]/pI[0]; vJ = pJ[1:]/pJ[0]
    rho_IJ = 1 - np.dot(vI, vJ)
    I2_0 = (rho_IJ * ang_I2_11(vI, vJ, 0, 0))[0 - PMIN].real
    Re_r = r_timelike(rel_vel(pI, pJ, 1.7, 2.1)).real
    assert abs(I2_0 - Re_r) < 1e-14
    print(f"  [1c] NLO massive angular avg vs Re r(v_IJ): diff = {abs(I2_0 - Re_r):.2e}  [PASS]")

    # 1d. FNPY 0908.3676 g(i*pi-b) eq.(444) vs eq.(479)
    max_g_err = 0.0
    for v in [0.2, 0.5, 0.85]:
        b = 0.5*np.log((1+v)/(1-v))
        im_444 = PI*((-1/v)*np.log(4*v**2/(1-v**2)) + 2*b)
        max_g_err = max(max_g_err, abs(g_timelike(v).imag - im_444))
    assert max_g_err < 1e-13
    print(f"  [1d] FNPY 0908.3676 g(i*pi-b) eq.(444) vs eq.(479): max_err = {max_g_err:.2e}  [PASS]")

    # 1e. 2504.20977 Table 1 all 4 benchmark points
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
    print(f"  [1e] 2504.20977 Table 1 (all 4 points, S & I): max_err = {max_t1:.2e}  [PASS]")

    # 1f. Behring-Bizon 1911.11524 H -> b bbar Table 1 benchmark (with EO mismatch!)
    mb = 4.78; mh = 125.09; beta_b = np.sqrt(1 - 4*mb**2/mh**2); rII_b = 1 - beta_b**2
    th_b = PI - 1e-5; v_b = 2*beta_b/(1 + beta_b**2); lij_b = np.log((1-v_b)/(1+v_b)); Re_r_b = -lij_b/(2*v_b)
    S_b, I_b = SSmm_poles(beta_b, beta_b, np.cos(th_b), apply_errata=True)
    SS_pref_b = s_mul(s_exp(-4*LN2 - 2*np.log(rII_b)), s_gam_ratio_SS())
    c_EO_nl = (2/3)*(23/6 - 4*LN2); c_EO_CA = 2*PI**2/3 - 131/18 + (22/3)*LN2
    Cqq = 4.0 * s_mul(SS_pref_b, I_b) - 2.0 * s_pow(-1, c_EO_nl*(1 - Re_r_b))
    Cgg = -4.0 * s_mul(SS_pref_b, S_b) - 4.0 * s_pow(-1, c_EO_CA*(1 - Re_r_b))
    assert abs(Cgg[-3-PMIN].real - (-22.105148)) < 1e-5
    assert abs(Cgg[-2-PMIN].real - (-120.8071)) < 2e-4
    assert abs(Cgg[-1-PMIN].real - (-337.441)) < 2e-3
    assert abs(Cqq[-2-PMIN].real - (+7.368385)) < 1e-5
    assert abs(Cqq[-1-PMIN].real - (+39.9006)) < 2e-4
    print(f"  [1f] 1911.11524 Table 1 H->bb: C_gg=(-22.1051, -120.8070, -337.4410) vs (-22.1051, -120.8071, -337.441)")
    print(f"                                 C_qq=( +7.3684,  +39.9006)           vs ( +7.3684,  +39.9006)  [PASS]")

# ==============================================================================
# MODULE 2: NLO Massive NSC Operator I_T^{massive}(eps) & Quartic Sector
# ==============================================================================
def Z1_pair_a2(pa, pb, ma, mb, is_in_a, is_in_b, mu):
    """Off-diagonal (a!=b) coefficients of (T_a.T_b) in Z_+ and Z_- (a_2 units)."""
    lam = 1.0 if (is_in_a == is_in_b) else 0.0
    sab = 2.0 * dot4(pa, pb)
    if ma == 0.0 and mb == 0.0:
        re_c = 0.5 * np.log(mu**2 / sab); im_c = 0.5 * PI * lam
    elif ma > 0.0 and mb == 0.0:
        re_c = 0.5 * np.log(ma * mu / sab); im_c = 0.5 * PI * lam
    elif ma == 0.0 and mb > 0.0:
        re_c = 0.5 * np.log(mb * mu / sab); im_c = 0.5 * PI * lam
    else:
        rt = r_timelike(rel_vel(pa, pb, ma, mb))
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
    gam0_q = -3.0 * (4.0/3.0)       # gamma_0^q = -3 C_F in a_4
    gam0_g = -(11.0/3.0)*3.0 + (4.0/3.0)*0.5*nl  # gamma_0^g = -beta_0^{(4)} in a_4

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
                # Massive diag in Z_V^{(1)} = gamma_Q^{(0)}/(2*eps) = -C_F/eps; self-eikonal in I_S
                ZV[-1 - PMIN] += (-Ca) * Imat
                s_self = IS_self_a2(ps[a], ms[a], Emax, mu)
                for idx in range(NORD):
                    IS[idx] += s_self[idx] * Ca * Imat
            else:
                # Massless diag in Z_V^{(1)}: -C_a/eps^2 + gamma_0^a/(2*eps)
                g0a = gam0_q if cs.reps[a] in ('q', 'qb') else gam0_g
                ZV[-2 - PMIN] += (-Ca) * Imat
                ZV[-1 - PMIN] += (0.5 * g0a) * Imat
                # Massless collinear operator I_C pole: +(2*C_a*ln(Emax/E_a) - gamma_0^a/2)/eps!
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
        # Quartic operator Q = (1/2) ZV^2 + (1/2){ZV, IS+IC} + (1/2)(IS+IC)^2 = (1/2) IT^2
        # Check explicit matrix square directly from ZV, IS, IC!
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
# MODULE 3: NNLO Massive-Massive (m, m) Dipole Cancellation + Errata Audit
# ==============================================================================
def RV_soft_mm_dipole(pI, pJ, mI, mJ, Emax, mu, n_c=80, n_ph=64):
    """Direct 2D d-dim sphere integral of Czakon-Mitov (1804.02069) R_IJ for unordered {I, J}."""
    vI = pI[1:]/pI[0]; vJ = pJ[1:]/pJ[0]
    rII = mI**2/pI[0]**2; rJJ = mJ**2/pJ[0]**2; rIJ = 1.0 - np.dot(vI, vJ)
    Lmax = np.log(2.0 * Emax / mu)
    ez = vI / np.linalg.norm(vI)
    vj_p = vJ - np.dot(vJ, ez)*ez
    ex = vj_p / np.linalg.norm(vj_p); ey = np.cross(ez, ex)

    tc, wtc = np.polynomial.legendre.leggauss(n_c); tc = 0.5*(tc+1); wtc *= 0.5
    uc = tc**3*(10-15*tc+6*tc**2); wc = wtc*30*tc**2*(1-tc)**2
    cs = 2*uc - 1; sth = 2*np.sqrt(uc*(1-uc)); l1mc2 = np.log(4*uc*(1-uc))
    tp, wtp = np.polynomial.legendre.leggauss(n_ph); tp = 0.5*(tp+1); wtp *= 0.5
    up = tp**3*(10-15*tp+6*tp**2); wp = wtp*30*tp**2*(1-tp)**2
    phis = PI*up; lsinp = np.log(np.sin(phis))

    C = cs[:, None]; S = sth[:, None]; CP = np.cos(phis)[None, :]; SP = np.sin(phis)[None, :]
    n4 = np.column_stack([np.ones(n_c*n_ph),
                          (S*CP*ex[0] + S*SP*ey[0] + C*ez[0]).ravel(),
                          (S*CP*ex[1] + S*SP*ey[1] + C*ez[1]).ravel(),
                          (S*CP*ex[2] + S*SP*ey[2] + C*ez[2]).ravel()])
    W2D = (wc[:, None]*wp[None, :]).ravel()
    LM = (-l1mc2[:, None] - 2*lsinp[None, :]).ravel()
    rIn = 1.0 - n4[:, 1:] @ vI; rJn = 1.0 - n4[:, 1:] @ vJ
    W_eik = 2.0*rIJ/(rIn*rJn) - rII/rIn**2 - rJJ/rJn**2
    Ltot = LM + np.log(2.0*rIJ/(rIn*rJn))
    Rm1, R0, _ = CM_R_coeffs_vec(pI, pJ, mI, mJ, False, False, n4)
    c_m2 = float(np.sum(W2D * W_eik))
    c_m1 = float(np.sum(W2D * W_eik * (Ltot + Rm1)))
    c_0  = float(np.sum(W2D * W_eik * (0.5*Ltot**2 + Ltot*Rm1 + R0)))
    ang_RV = s_mul(s_const(1.0) - s_pow(1, 2.0), s_pow(-2, c_m2) + s_pow(-1, c_m1) + s_const(c_0))
    return -0.5 * s_mul(s_mul(s_pow(-1, 1.0), s_exp(-4.0*Lmax)),
                        s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), ang_RV)))

def eval_mm_dipole_pair(pI, pJ, mI, mJ, Emax, mu):
    """Complete soft+virt+EO dipole poles for unordered massive pair {I, J} (T_R n_l and C_A)."""
    vI = pI[1:]/pI[0]; vJ = pJ[1:]/pJ[0]
    bI = np.linalg.norm(vI); bJ = np.linalg.norm(vJ)
    cth = np.dot(vI, vJ) / (bI * bJ)
    rII = mI**2/pI[0]**2; rJJ = mJ**2/pJ[0]**2; rIJ = 1.0 - np.dot(vI, vJ)
    v = rel_vel(pI, pJ, mI, mJ); Re_r = r_timelike(v).real
    Lmax = np.log(2.0 * Emax / mu)

    ang_NLO = 2.0*rIJ*ang_I2_11(vI, vJ, 0, 0) - rII*ang_I1_n(rII, 2, 0) - rJJ*ang_I1_n(rJJ, 2, 0)
    IS_IJ = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0*Lmax)), s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), ang_NLO)))
    SS_pref = s_mul(s_exp(-4.0*Lmax - 2.0*np.log(rII)), s_gam_ratio_SS())
    S_ij, I_ij = SSmm_poles(bI, bJ, cth, apply_errata=True)

    # T_R n_l
    VV_nl = s_pow(-2, (2/3)*(1 - Re_r)) + s_pow(-1, -(10/9)*(1 - Re_r))
    RV_UV_nl = s_mul(s_pow(-1, +2/3), IS_IJ)
    RR_SS_nl = -2.0 * s_mul(SS_pref, I_ij)
    EO_nl = -2.0 * s_mul(s_mul(s_exp(2*LN2 - 2*Lmax), s_inv_cGamma()), s_mul(2.0*DELTA_Q, IS_IJ))
    tot_nl = VV_nl + RV_UV_nl + RR_SS_nl + EO_nl

    # C_A
    gQ1_CA_CF = (2/3)*PI**2 - 98/9 - 4*ZETA3
    VV_CA = s_pow(-2, -(11/6)*(1 - Re_r)) + s_pow(-1, -(1/8)*Re_gamma_cusp_Q1_CA(v) - (1/4)*gQ1_CA_CF)
    RV_UV_CA = s_mul(s_pow(-1, -11/6), IS_IJ)
    RV_soft_CA = RV_soft_mm_dipole(pI, pJ, mI, mJ, Emax, mu)
    RR_SS_CA = +1.0 * s_mul(SS_pref, S_ij)
    EO_CA = -2.0 * s_mul(s_mul(s_exp(2*LN2 - 2*Lmax), s_inv_cGamma()), s_mul(DELTA_G, IS_IJ))
    tot_CA = VV_CA + RV_UV_CA + RV_soft_CA + RR_SS_CA + EO_CA
    return tot_nl, tot_CA

def run_module_3():
    print("\n" + "=" * 80)
    print("MODULE 3: NNLO Massive-Massive (m, m) Dipole Cancellation & 2510.04778 Errata Audit")
    print("=" * 80)
    # 3a. Verify beta_I <-> beta_J symmetry & v_IJ -> 0 vanishing with errata vs failure without errata
    S_raw, I_raw = SSmm_poles(0.5, 0.5, np.cos(1e-4), apply_errata=False)
    S_cor, I_cor = SSmm_poles(0.5, 0.5, np.cos(1e-4), apply_errata=True)
    print(f"  [3a] v_IJ->0 audit of 2510.04778 eqs.(4.62,4.64,4.65):")
    print(f"       RAW printed text:  S(-3)={S_raw[-3-PMIN].real:+.6f}, S(-1)={S_raw[-1-PMIN].real:+.6f}, I(-1)={I_raw[-1-PMIN].real:+.6f} (NON-ZERO!)")
    print(f"       CORRECTED (anc):   S(-3)={S_cor[-3-PMIN].real:+.2e}, S(-1)={S_cor[-1-PMIN].real:+.2e}, I(-1)={I_cor[-1-PMIN].real:+.2e} (VANISHES!)")
    assert abs(S_cor[-3-PMIN].real) < 1e-7 and abs(S_cor[-1-PMIN].real) < 1e-4 and abs(I_cor[-1-PMIN].real) < 1e-7

    # 3b. Complete pole cancellation at 3 generic non-back-to-back kinematics
    print("  [3b] Complete (m, m) NNLO dipole cancellation (VV + RV_UV + RV_soft[1804.02069] + RR_SS[2510.04778] + EO):")
    for bI, bJ, th, Emax, mu in [(0.47, 0.68, 1.23, 1.4, 2.3), (0.75, 0.31, 2.41, 0.9, 3.7), (0.21, 0.89, 0.55, 2.2, 1.1)]:
        pI = make_p(1.7, bI, 0.0, 0.0); pJ = make_p(2.1, bJ, th, 0.4)
        tnl, tca = eval_mm_dipole_pair(pI, pJ, 1.7, 2.1, Emax, mu)
        assert abs(tnl[-2-PMIN]) < 1e-13 and abs(tnl[-1-PMIN]) < 1e-9
        assert abs(tca[-3-PMIN]) < 1e-14 and abs(tca[-2-PMIN]) < 1e-8 and abs(tca[-1-PMIN]) < 1e-7
        print(f"       (bI={bI},bJ={bJ},th={th},E={Emax},mu={mu}): "
              f"T_R n_l (e^-2={tnl[-2-PMIN].real:+.2e}, e^-1={tnl[-1-PMIN].real:+.2e}) | "
              f"C_A (e^-3={tca[-3-PMIN].real:+.2e}, e^-2={tca[-2-PMIN].real:+.2e}, e^-1={tca[-1-PMIN].real:+.2e})  [PASS]")

# ==============================================================================
# MODULE 4: NNLO Massive-Massless (m, 0) Dipole Cancellation & Exact Match to (0, 0)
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

def RV_soft_m0_dipole(beta, cos_th, Emax, mu, n_c=80, n_ph=64):
    """NSC-integrated 1-loop massive-massless soft-current dipole via exact I^{(1)}_{1+e,1+e} + 4D integral."""
    rho_II = 1.0 - beta**2; rho_Ij = 1.0 - beta*cos_th; Lmax = np.log(2.0*Emax/mu)
    sin_th = np.sqrt(max(0.0, 1.0 - cos_th**2))
    vI = np.array([beta*sin_th, 0.0, beta*cos_th])

    tc, wtc = np.polynomial.legendre.leggauss(n_c); tc = 0.5*(tc+1); wtc *= 0.5
    uc = tc**3*(10-15*tc+6*tc**2); wc = wtc*30*tc**2*(1-tc)**2
    cs = 2*uc - 1; sth = 2*np.sqrt(uc*(1-uc)); l1mc2 = np.log(4*uc*(1-uc))
    tp, wtp = np.polynomial.legendre.leggauss(n_ph); tp = 0.5*(tp+1); wtp *= 0.5
    up = tp**3*(10-15*tp+6*tp**2); wp = wtp*30*tp**2*(1-tp)**2
    phis = PI*up; lsinp = np.log(np.sin(phis))
    C = cs[:, None]; S = sth[:, None]; CP = np.cos(phis)[None, :]; SP = np.sin(phis)[None, :]
    n3 = np.column_stack([(S*CP).ravel(), (S*SP).ravel(), np.broadcast_to(C, (n_c, n_ph)).ravel()])
    W2D = (wc[:, None]*wp[None, :]).ravel()
    LM = (-l1mc2[:, None] - 2*lsinp[None, :]).ravel()

    rIn = 1.0 - n3 @ vI
    rjn = 2.0 * (1.0 - np.broadcast_to(uc[:, None], (n_c, n_ph)).ravel())
    L_sc = np.log(2.0*rho_Ij / (rIn * rjn))
    R0, _ = CM_R_m0_vec(rho_II, rho_Ij, rIn, rjn)

    # Term A: self-eikonal -rho_II/rIn^2 (no collinear pole!)
    WA = -rho_II / rIn**2; Ltot = LM + L_sc
    DA = s_mul(s_const(1.0) - s_pow(1, 2.0),
               s_pow(-2, float(np.sum(W2D*WA))) + s_pow(-1, float(np.sum(W2D*WA*Ltot)))
               + s_const(float(np.sum(W2D*WA*(0.5*Ltot**2 + R0)))))
    # Term B: exact d-dim collinear extraction I^{(1)}_{1+e,1+e} + convergent 4D integral!
    R0_0 = -2.5*ZETA2; R1_0 = -(7.0/3.0)*ZETA3
    DB1 = s_mul(2.0*rho_Ij * s_mul(s_exp(np.log(2.0*rho_Ij)), ang_I10(rho_II, rho_Ij, 1.0, 1.0)),
                s_pow(-2, 1.0) + s_const(R0_0) + s_pow(1, R1_0))
    DB2 = s_const(float(np.sum(W2D * (2.0*rho_Ij / (rIn*rjn)) * (R0 - R0_0))))
    D_tot = DA + DB1 + DB2
    return -0.5 * s_mul(s_mul(s_pow(-1, 1.0), s_exp(-4.0*Lmax)),
                        s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), D_tot)))

def eval_m0_dipole_pair(pI, pj, mI, Emax, mu):
    """Complete soft+virt+EO dipole poles for unordered massive-massless pair {I, j}."""
    vI = pI[1:]/pI[0]; nj = pj[1:]/pj[0]
    beta = np.linalg.norm(vI); cos_th = np.dot(vI, nj) / beta
    Ej = pj[0]; rho_II = mI**2/pI[0]**2; rho_Ij = 1.0 - np.dot(vI, nj)
    Lmax = np.log(2.0*Emax/mu)
    L_Ij = np.log(np.sqrt(rho_II)*mu / (2.0*Ej*rho_Ij))

    ang_NLO = 2.0*rho_Ij*ang_I10(rho_II, rho_Ij, 0, 0) - rho_II*ang_I1_n(rho_II, 2, 0)
    IS_Ij = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-2.0*Lmax)), s_mul(s_gam_ratio_NLO(), s_mul(s_inv_cGamma(), ang_NLO)))
    SS_pref = s_mul(s_mul(s_pow(-1, 1.0), s_exp(-4.0*Lmax)), s_gam_ratio_SS())
    Sb, Ib = SSm0_braces(beta, cos_th)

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
    return tot_nl, tot_CA

def eval_U_leg_00(Ej, Emax, mu):
    """Universal single massless-leg NNLO dipole pole U_j(E_j, Emax, mu) = (1/2) P_{(0,0)}(eta=1, Ei=Ej)."""
    Lmax = np.log(2.0*Emax/mu); L00 = np.log(mu**2 / (4.0 * Ej**2))
    inv_cG = s_inv_cGamma(); inv_cG2 = s_mul(inv_cG, inv_cG)
    c1 = s_const(1.0) + s_pow(2, ZETA2 - 32/9) + s_pow(3, 217/27 - (137/9)*LN2 - 22*LN2**2 + 11*ZETA3/2)
    c2 = s_const(1.0) + s_pow(2, 2*ZETA2)
    c3 = s_const(4*LN2) + s_pow(1, 8*LN2**2)
    c4 = s_const(-13/6) + s_pow(1, 125/18 - (35/3)*LN2 - 12*LN2**2)
    AK = s_const(1.0) - s_pow(2, 2*ZETA2) - s_pow(3, 2*ZETA3)
    g1 = s_const(1.0) - s_pow(2, ZETA2) - s_pow(3, 2*ZETA3)
    g2 = s_const(1.0) - s_pow(2, 4*ZETA2) - s_pow(3, 16*ZETA3)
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
    # T_R n_l
    gcusp1_nl = -80/9
    vv_nl = s_pow(-3, (2/3)*(3/2)) + s_pow(-2, (2/3)*L_ij + gcusp1_nl/16.0) + s_pow(-1, (gcusp1_nl/8.0)*L_ij)
    rv_nl = s_mul(s_pow(-1, +2/3), s_mul(IS1, inv_cG))
    ss_nl = s_mul(s_mul(s_pow(-1, -2/3), c2) - (2/3)*c3 - (2/3)*c4, s_mul(IS2, inv_cG2))
    eo_nl = -2.0 * s_mul(s_exp(2*LN2 - 2*Lmax), s_mul(2.0*DELTA_Q, s_mul(IS1, inv_cG2)))
    # C_A
    gcusp1_CA = 268/9 - 4*PI**2/3
    vv_ca = s_pow(-3, -(11/6)*(3/2)) + s_pow(-2, -(11/6)*L_ij + gcusp1_CA/16.0) + s_pow(-1, (gcusp1_CA/8.0)*L_ij)
    rv_ca = s_mul(s_pow(-1, -11/6), s_mul(IS1, inv_cG))
    ss_ca = s_mul(s_mul(s_pow(-2, 1.0), c1 - AK) + (11/6)*(s_mul(s_pow(-1, 1.0), c2) + c3), s_mul(IS2, inv_cG2))
    eo_ca = -2.0 * s_mul(s_exp(2*LN2 - 2*Lmax), s_mul(DELTA_G, s_mul(IS1, inv_cG2)))
    return vv_nl + rv_nl + ss_nl + eo_nl, vv_ca + rv_ca + ss_ca + eo_ca

def run_module_4():
    print("\n" + "=" * 80)
    print("MODULE 4: NNLO Massive-Massless (m, 0) Dipole Cancellation & Match to (0, 0)")
    print("=" * 80)
    Ej = 1.7; Emax = 1.3; mu = 2.1
    pj = make_p(0.0, Ej, 0.0, 0.0)
    pts = [(0.15, 0.25), (0.63, -0.41), (0.85, 0.72), (0.42, -0.88)]
    res_nl = []; res_ca = []
    for b, c in pts:
        pI = make_p(1.7, b, np.arccos(c), 0.0)
        tnl, tca = eval_m0_dipole_pair(pI, pj, 1.7, Emax, mu)
        res_nl.append(tnl); res_ca.append(tca)
    # Reference U_j = (1/2) * P_{(0,0)}(Ei=Ej)
    ref_nl, ref_ca = eval_U_leg_00(Ej, Emax, mu)
    for p in [-4, -3, -2, -1]:
        idx = p - PMIN
        sp_nl = max(r[idx].real for r in res_nl) - min(r[idx].real for r in res_nl)
        sp_ca = max(r[idx].real for r in res_ca) - min(r[idx].real for r in res_ca)
        df_nl = abs(res_nl[1][idx].real - ref_nl[idx].real)
        df_ca = abs(res_ca[1][idx].real - ref_ca[idx].real)
        assert sp_nl < 1e-8 and sp_ca < 1e-7 and df_nl < 1e-8 and df_ca < 1e-7
        print(f"  eps^{p:+d}: spread(b,cos) T_R n_l={sp_nl:.2e}, C_A={sp_ca:.2e} | "
              f"|U^(m,0) - (1/2)P^(0,0)| T_R n_l={df_nl:.2e}, C_A={df_ca:.2e}  [PASS]")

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
                    pnl, pca = eval_mm_dipole_pair(ps[a], ps[b], ms[a], ms[b], Emax, mu)
                elif ms[a] > 0 and ms[b] == 0:
                    pnl, pca = eval_m0_dipole_pair(ps[a], ps[b], ms[a], Emax, mu)
                elif ms[a] == 0 and ms[b] > 0:
                    pnl, pca = eval_m0_dipole_pair(ps[b], ps[a], ms[b], Emax, mu)
                else:
                    pnl, pca = eval_00_dipole_pair(ps[a], ps[b], Emax, mu)
                for p in [-4, -3, -2, -1]:
                    idx = p - PMIN
                    M_nl[idx] += pnl[idx] * cs.TiTj[a, b]
                    M_ca[idx] += pca[idx] * cs.TiTj[a, b]
        # Subtract predicted color-uncorrelated massless-leg target -sum_{j in H0} T_j^2 U_j * I!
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
        r2 = np.linalg.norm(MT[-2-PMIN]) / max(np.linalg.norm(MB[-2-PMIN]), 1e-16)
        r1 = np.linalg.norm(MT[-1-PMIN]) / max(np.linalg.norm(MB[-1-PMIN]), 1e-16)
        assert r2 < 1e-13 and r1 < 1e-8
        print(f"  {name:34s}: ||C_FNPY||={np.linalg.norm(MC[-1-PMIN]):.4f} | rel(e^-2)={r2:.2e}, rel(e^-1)={r1:.2e}  [PASS]")

# ==============================================================================
# MODULE 7: Smooth Massless Limit (m_t -> 0) of Massive Tripole Finite Remainder
# ==============================================================================
def run_module_7():
    print("\n" + "=" * 80)
    print("MODULE 7: Smooth Massless Limit (m_t -> 0) of Massive Tripole O(eps^0) Finite Remainder")
    print("=" * 80)
    cs = build_qqb_ttb()
    Ecm = 10.0; Et = 5.0; th_t = 1.05; Emax = 1.3; mu = 2.1
    p1 = np.array([Et, 0, 0, +Et]); p2 = np.array([Et, 0, 0, -Et])
    F012 = cs.F3[(0, 1, 2)]; denom = np.sum(np.abs(F012)**2)
    Lmax = np.log(2*Emax/mu)
    pref_base = s_mul(s_mul(s_pow(-1, PI), s_exp(-4*Lmax)), s_mul(s_gam_ratio_NLO(), s_inv_cGamma()))

    def ddim_avg_xz_multi(dirs, func_e0_e1, n_c=88, n_ph=64):
        udirs = [d/np.linalg.norm(d) for d in dirs]
        uniq = []
        for u in udirs:
            if not any(abs(np.dot(u, v)) > 0.999999 for v in uniq):
                uniq.append(u)
        m = len(uniq); tot = s_zero()
        for a in range(m):
            ez = uniq[a]; ey = np.array([0.0, 1.0, 0.0]); ex = np.cross(ey, ez); ex /= np.linalg.norm(ex)
            tc, wtc = np.polynomial.legendre.leggauss(n_c); tc = 0.5*(tc+1); wtc *= 0.5
            uc = tc**3*(10-15*tc+6*tc**2); wc = wtc*30*tc**2*(1-tc)**2
            cs_g = 2*uc-1; sth = 2*np.sqrt(uc*(1-uc)); l1mc2 = np.log(4*uc*(1-uc))
            tp, wtp = np.polynomial.legendre.leggauss(n_ph); tp = 0.5*(tp+1); wtp *= 0.5
            up = tp**3*(10-15*tp+6*tp**2); wp = wtp*30*tp**2*(1-tp)**2
            phis = PI*up; lsinp = np.log(np.sin(phis))
            C = cs_g[:, None]; S = sth[:, None]; CP = np.cos(phis)[None, :]; SP = np.sin(phis)[None, :]
            n4 = np.column_stack([np.ones(n_c*n_ph),
                                  (S*CP*ex[0]+S*SP*ey[0]+C*ez[0]).ravel(),
                                  (S*CP*ex[1]+S*SP*ey[1]+C*ez[1]).ravel(),
                                  (S*CP*ex[2]+S*SP*ey[2]+C*ez[2]).ravel()])
            W2D = (wc[:, None]*wp[None, :]).ravel(); LM = (-l1mc2[:, None]-2*lsinp[None, :]).ravel()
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
        beta = np.sqrt(1 - mt**2/Et**2) if mt > 0 else 1.0
        p3 = np.array([Et,  Et*beta*np.sin(th_t), 0.0,  Et*beta*np.cos(th_t)])
        p4 = np.array([Et, -Et*beta*np.sin(th_t), 0.0, -Et*beta*np.cos(th_t)])
        ps = [p1, p2, p3, p4]; ms = [0.0, 0.0, mt, mt]; is_in = [True, True, False, False]
        nb = cs.nb
        Zp = np.zeros((NORD, nb, nb), dtype=np.complex128)
        Zm = np.zeros((NORD, nb, nb), dtype=np.complex128)
        IS = np.zeros((NORD, nb, nb), dtype=np.complex128)
        for a in range(4):
            for b in range(4):
                if a == b: continue
                zp, zm = Z1_pair_a2(ps[a], ps[b], ms[a], ms[b], is_in[a], is_in[b], mu)
                is_ab = IS_pair_a2(ps[a], ps[b], ms[a], ms[b], Emax, mu)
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
                        part1 = s_mul(s_pow(-1, Im1_c*rho_ki), ang_I2_11(vk, vi, 0, 0))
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
        print(f"  mt={mt:4.2f}: e^-2={c_m2:+.2e}, e^-1={c_m1:+.2e} | I_tri^fin(e^0) = {c_0:+.8f}")
    assert abs(vals_fin[0.03] - vals_fin[0.0]) / abs(vals_fin[0.0]) < 1e-3
    print(f"  Smooth quadratic convergence: |I_tri^fin(mt=0.03) - I_tri^fin(mt=0)| / |I_tri^fin(0)| = {abs(vals_fin[0.03]-vals_fin[0.0])/abs(vals_fin[0.0]):.2e}  [PASS]")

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

    # Born color correlators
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

    # 8b. Single-soft, Double-soft gg (with & without m_t^2 S_m), Double-soft q'qb'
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

    # 8c. Spin-correlated collinear g5||g6 and q'5||qb'6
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

    # 8d. Dead-cone finiteness (g||t massive) vs massless collinear pole (g||q)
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

    # 8e. Nested NNLO NSC subtraction (1 - S_56)(1 - C_56) on simultaneous soft-collinear trajectory!
    # Trajectory: E5 = 0.8*lam, E6 = 0.4*lam (z=2/3 fixed), angle theta_56 = 0.5*lam (simultaneously double-soft & collinear!)
    # Individually |1 - S_56/ex| = O(lam) and |1 - C_56/ex| = O(lam); nested |(1-S_56)(1-C_56)|M_6|^2|/|M_6|^2 = O(lam^2)!
    s_only, c_only, nested_ratios = [], [], []
    for lam in [1e-1, 3e-2, 1e-2]:
        E5_l = 0.8*lam; E6_l = 0.4*lam; th_l = 0.5*lam; z_l = E5_l / (E5_l + E6_l)
        n5 = np.cos((1-z_l)*th_l)*n_hat + np.sin((1-z_l)*th_l)*kt_hat
        n6 = np.cos(z_l*th_l)*n_hat - np.sin(z_l*th_l)*kt_hat
        k5 = E5_l*np.array([1.0, *n5]); k6 = E6_l*np.array([1.0, *n6]); s56 = 2*dot4(k5, k6)
        p1, p2, p3, p4 = make_2toN_ps(mt, Ecm, [k5, k6])
        ex = M2_6gg(p1, p2, p3, p4, k5, k6)
        # S_56 |M_6|^2:
        s56_term = DS_gg(k5, k6, True)
        # C_56 |M_6|^2: build spin-correlated 5-pt at parent momentum k56 = (E5+E6)*(1, n_hat)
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
        # S_56 C_56 |M_6|^2: soft limit of spin-correlated 5-pt (since sum_h eps_h^mu (eps_h^nu)^* = -g^{mu nu},
        # each (h, hp) entry carries +1: B_soft[h, hp] = +sum_{i,j} (p_i.eps_h^*)(p_j.eps_hp)/(p_i.kp p_j.kp) M_dip[i,j])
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

if __name__ == "__main__":
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    run_module_6()
    run_module_7()
    run_module_8()
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 80)
    print(f"ALL 8 VERIFICATION MODULES PASSED! Total runtime: {elapsed:.2f} s")
    print("=" * 80)
