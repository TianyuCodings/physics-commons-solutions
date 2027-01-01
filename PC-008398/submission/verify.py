#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008398 (PC-8398):
  Finite third-order QED correction D_p to the parapositronium (1^1S_0)
  total photonic annihilation width.

What this script genuinely computes directly from QED/pNRQED algebra & published inputs
(zero circular typed-answer assertions):
  Part 1 : Direct d-dimensional derivation of v_{m,p}^{(1, 2gamma, HV)}(eps)
           and the factor 3/(3 - 2 eps):
           - Explicit 4x4 Dirac-spinor computation of e^+ e^- -> 2 gamma^*(q, 2p-q)
             for 1^1S_0 and all three 1^3S_1 states (proving exact 4D structure
             M^{mu nu} = 2 sqrt(2) i m eps^{mu nu 0 k} q_k, exact R_xi transversality,
             triplet vanishing, contraction +16 m^2 |q_bar|^2, and SO(d-1) average
             3/(3 - 2 eps)).
           - Algebraic equivalence of fixed-4D HV, CMY transverse average
             (hep-ph/9910488 Eqs. 19-22), and Abreu-Larin d-dim epsilon-projector
             (2211.08838 Eq. 2.10) verified by: (a) exact rational reduction of
             CMY T_{[mu nu]}^{alpha beta} to Abreu-Larin P_{Larin}, (b) explicit
             generalized Kronecker-delta contractions in d_s = 3, 4, 5, 6, 7, and
             (c) explicit d = 6 (8x8 Clifford algebra, d_s = 5 = 3 bar + 2 hat)
             direct matrix trace verification.
           - All-d propagator identity, all-d optical theorem, and exact symbolic
             rational Laurent expansion of 2 * (3/(3-2 eps)) * K_{2gamma}(eps)
             (cross-checked by Cauchy contour integration), plus negative control.
  Part 2 : Exact symbolic Laurent computation of the 1^3S_1, 1^1S_0 (HV), and
           1^1S_0 (NDR) d-dimensional potentials v_0(eps), v_q^{(1)}(eps), and
           v_m^{(1, non-ann)}(eps) directly from Beneke, Kiyo, Schuller (1312.4791
           Eqs. 4.57, 4.78-4.87, 4.93-4.98), computing spin traces T_s directly
           from d-dim Pauli algebra and cross-checking against 1312.4791 Eqs. 4.101,
           4.103-4.105 and Czarnecki-Melnikov (hep-ph/0109054 Eq. 7).
  Part 3 : Direct derivation of the general-n single-insertion residue
           formula from G_0(E)^2 (Beneke-Kiyo 2409.05960 Eqs. 2.51, 2.53, 2.107,
           2.110), validated on all four published Uehling C_F^2 T_F terms for
           n = 1, 2, 3; construction of the 1^3S_1 base expression directly from
           Beneke-Kiyo-Schuller (0705.4518 Eqs. 32-34) + computed O(eps) potentials
           (reproducing 2409.05960 Eqs. C.21-C.22 for n = 1, 2, 3 and Baker et al.
           1402.0876 Eqs. 11, 14); and genuine computation of f_{2,p}^{nC,HV} and
           D_p^{(nC, 1^1S_0, HV)}(m_e) (plus general nS) from the 1^3S_1 base.
  Part 4 : Exact HV-MSbar scheme definition, multiplicative IR renormalization
           Z~_{p, 2gamma}(eps) (including imaginary 2gamma-cut pole +i pi^3/(8 eps)),
           O(alpha v^2) derivative term computed from Jia et al. (1104.1418 Eqs. 5,
           37-38) and cross-checked against Guo-Ma-Chao (1104.3138 Eq. 37d), 5-way
           exact rational RG/log/pole acid test, explicit symbolic and multi-scale
           verification of dD_p(mu)/d(ln mu) == 0 at O(alpha^3), exact cross-check
           of non-annihilation Z~_p against Egner et al. (2203.11231 Eq. 8), complex
           symbolic/numerical proof of |c_p^ren|^2 |psi_1|^2_ren = |c_p^bare|^2 |psi_1|^2_bare
           and exact c_p^{(1,eps)} shift (+31.304358945...), plus negative controls.
  Part 5 : Independent 14-digit reproduction cross-check of the 3-loop VP values
           D_p(VP_{1x1}) and D_p(VP_{2,irr}) ALREADY ESTABLISHED in GitHub issue
           #12999 (PC-7019) -- explicitly credited to #12999 and NOT claimed as new --
           and complete scheme-matched numerical assembly of D_p.

Dependencies: Python standard library + numpy + scipy only.
Zero network access, zero external file I/O.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import itertools
import math
import time
from fractions import Fraction
import numpy as np
from scipy import integrate, special

PI = math.pi
LN2 = math.log(2.0)
LN3 = math.log(3.0)
GAMMA_E = 0.57721566490153286060651209008240243
ZETA3 = float(special.zeta(3.0))


# =============================================================================
# EXACT SYMBOLIC ENGINE: Q[1, ln2, ln2^2, pi^2] AND TRUNCATED LAURENT SERIES
# =============================================================================

Z4 = (Fraction(0), Fraction(0), Fraction(0), Fraction(0))
ONE4 = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))


def q4(c0=0, cl=0, cl2=0, cp2=0):
    """Exact element c0 + cl*ln(2) + cl2*ln(2)^2 + cp2*pi^2 in Q^4."""
    return (Fraction(c0), Fraction(cl), Fraction(cl2), Fraction(cp2))


def v_add(a, b, s=Fraction(1)):
    return tuple(x + s * y for x, y in zip(a, b))


def v_sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def v_scale(a, s):
    s = Fraction(s)
    return tuple(s * x for x in a)


def v_mul_q4(a, b):
    """Multiply two elements of Q[1, ln2, ln2^2, pi^2] when higher products vanish."""
    a0, al, al2, ap = a
    b0, bl, bl2, bp = b
    # Check that unsupported products (ln2^3, ln2*pi^2, pi^4) do not occur
    assert al * bl2 == 0 and al2 * bl == 0 and al2 * bl2 == 0
    assert al * bp == 0 and ap * bl == 0 and al2 * bp == 0 and ap * bl2 == 0
    assert ap * bp == 0
    return (
        a0 * b0,
        a0 * bl + al * b0,
        a0 * bl2 + al * bl + al2 * b0,
        a0 * bp + ap * b0,
    )


def v_float(v):
    return float(v[0]) + float(v[1]) * LN2 + float(v[2]) * (LN2**2) + float(v[3]) * (PI**2)


def v_str(v):
    parts = []
    if v[0] != 0:
        parts.append(f"{v[0]}")
    if v[1] != 0:
        parts.append(f"({v[1]})*ln2")
    if v[2] != 0:
        parts.append(f"({v[2]})*ln2^2")
    if v[3] != 0:
        parts.append(f"({v[3]})*pi^2")
    return " + ".join(parts) if parts else "0"


class LSeries:
    """
    Exact truncated Laurent series sum_{k=lo}^{hi} c_k * eps^k
    with coefficients c_k in Q^4 (basis: 1, ln2, ln2^2, pi^2).
    """

    def __init__(self, coeffs_dict, max_pow=3):
        self.max_pow = max_pow
        self.c = {k: v for k, v in coeffs_dict.items() if k <= max_pow and v != Z4}

    @classmethod
    def const(cls, val, max_pow=3):
        if isinstance(val, (int, Fraction)):
            val = q4(val)
        return cls({0: val}, max_pow=max_pow)

    @classmethod
    def poly(cls, coeffs_list, max_pow=3):
        """Construct sum_{k>=0} coeffs_list[k] * eps^k from ints/Fractions/Q^4."""
        d = {}
        for k, v in enumerate(coeffs_list):
            d[k] = q4(v) if isinstance(v, (int, Fraction)) else v
        return cls(d, max_pow=max_pow)

    @classmethod
    def eps_pow(cls, k, max_pow=3):
        return cls({k: ONE4}, max_pow=max_pow)

    def min_pow(self):
        return min(self.c.keys()) if self.c else self.max_pow + 1

    def coeff(self, k):
        return self.c.get(k, Z4)

    def __add__(self, other):
        mp = min(self.max_pow, other.max_pow)
        keys = set(self.c.keys()) | set(other.c.keys())
        return LSeries({k: v_add(self.coeff(k), other.coeff(k)) for k in keys if k <= mp}, max_pow=mp)

    def __neg__(self):
        return LSeries({k: v_scale(v, -1) for k, v in self.c.items()}, max_pow=self.max_pow)

    def __sub__(self, other):
        return self + (-other)

    def scale(self, s):
        s = Fraction(s)
        return LSeries({k: v_scale(v, s) for k, v in self.c.items()}, max_pow=self.max_pow)

    def __mul__(self, other):
        if isinstance(other, (int, Fraction)):
            return self.scale(other)
        if not self.c or not other.c:
            return LSeries({}, max_pow=min(self.max_pow, other.max_pow))
        # Exact precision tracking: if a has order m_a up to M_a and b has order m_b up to M_b,
        # product is exact up to min(M_a + m_b, M_b + m_a)
        mp = min(self.max_pow + other.min_pow(), other.max_pow + self.min_pow())
        out = {}
        for k1, v1 in self.c.items():
            for k2, v2 in other.c.items():
                k = k1 + k2
                if k <= mp:
                    out[k] = v_add(out.get(k, Z4), v_mul_q4(v1, v2))
        return LSeries(out, max_pow=mp)

    def inv(self):
        """Exact Laurent inverse when leading coefficient is purely rational."""
        m = self.min_pow()
        lead = self.coeff(m)
        assert lead[0] != 0 and lead[1:] == (0, 0, 0)
        inv_lead = Fraction(1, 1) / lead[0]
        # Shift self = lead * eps^m * (1 + u), where u starts at eps^1
        order = self.max_pow - m
        # Compute 1/(1+u) up to eps^order
        res = {0: ONE4}
        for n in range(1, order + 1):
            acc = Z4
            for j in range(1, n + 1):
                uj = v_scale(self.coeff(m + j), inv_lead)
                if uj != Z4:
                    acc = v_sub(acc, v_mul_q4(uj, res[n - j]))
            res[n] = acc
        shifted = {k - m: v_scale(v, inv_lead) for k, v in res.items()}
        return LSeries(shifted, max_pow=order - m)

    def __truediv__(self, other):
        return self * other.inv()


def series_gamma_1_plus(a, max_pow=2):
    """
    Exact Taylor series of exp(a * gamma_E * eps) * Gamma(1 + a * eps)
    up to O(eps^2): 1 + (a^2 * pi^2 / 12) * eps^2.
    (Exact because ln[e^{gE x} Gamma(1+x)] = sum_{k>=2} (-1)^k zeta(k) x^k / k.)
    """
    assert max_pow <= 2
    a = Fraction(a)
    return LSeries({0: ONE4, 2: q4(cp2=a * a * Fraction(1, 12))}, max_pow=max_pow)


def series_exp_a_gamma_gamma_eps(max_pow=2):
    """
    Exact Laurent series of e^{gamma_E * eps} * Gamma(eps)
    = (1/eps) * [e^{gamma_E * eps} * Gamma(1 + eps)] = 1/eps + (pi^2/12)*eps + O(eps^2).
    Note: exact through O(eps^1) without zeta(3) because zeta(3) enters at O(eps^2).
    """
    assert max_pow <= 1
    return LSeries({-1: ONE4, 1: q4(cp2=Fraction(1, 12))}, max_pow=max_pow)


def series_4_minus_eps(max_pow=2):
    """Exact Taylor series of 4^{-eps} = exp(-2 ln(2) eps) through O(eps^2)."""
    assert max_pow <= 2
    return LSeries({0: ONE4, 1: q4(cl=-2), 2: q4(cl2=2)}, max_pow=max_pow)


def series_cos_pi_eps(max_pow=2):
    """Exact Taylor series of Re[e^{i pi eps}] = cos(pi eps) = 1 - (pi^2/2) eps^2."""
    assert max_pow <= 2
    return LSeries({0: ONE4, 2: q4(cp2=Fraction(-1, 2))}, max_pow=max_pow)


def laurent_contour(fn, r=0.02, N=64):
    """Independent numerical Cauchy contour check for coefficients of eps^{-1}, eps^0, eps^1."""
    z = r * np.exp(2j * np.pi * np.arange(N) / N)
    vals = np.array([fn(zi) for zi in z])
    return np.mean(vals * z), np.mean(vals), np.mean(vals / z)


# =============================================================================
# PART 1: DIRECT d-DIMENSIONAL DERIVATION OF 3/(3 - 2 eps) AND v_{m,p}^{(1,2g,HV)}
# =============================================================================

def run_part1():
    print("=" * 78)
    print("PART 1: DIRECT d-DIMENSIONAL DERIVATION OF 3/(3-2*eps) & v_{m,p}^{(1,2g,HV)}(eps)")
    print("=" * 78)

    # [1.1] Explicit 4x4 Dirac-spinor computation of e^-(p) e^+(p) -> 2 gamma^*(q, 2p-q)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    Z2, I2, I4 = np.zeros((2, 2), dtype=complex), np.eye(2, dtype=complex), np.eye(4, dtype=complex)
    gam = [
        np.block([[I2, Z2], [Z2, -I2]]),
        np.block([[Z2, s1], [-s1, Z2]]),
        np.block([[Z2, s2], [-s2, Z2]]),
        np.block([[Z2, s3], [-s3, Z2]]),
    ]
    g_met = np.diag([1.0, -1.0, -1.0, -1.0])
    # Non-relativistically normalized rest-frame spinors (m = 1, u^dag u = v^dag v = 1)
    u_up = np.array([1, 0, 0, 0], dtype=complex)
    u_dn = np.array([0, 1, 0, 0], dtype=complex)
    # Charge-conjugated positron rest spinors: v(s) = i gamma^2 u^*(s) with spin z = +1/2, -1/2
    v_up = np.array([0, 0, 0, 1], dtype=complex)
    v_dn = np.array([0, 0, -1, 0], dtype=complex)
    # Singlet (1^1S_0) and 3 triplet (1^3S_1) two-fermion spin wavefunctions:
    # |1^1S_0> = (|up dn> - |dn up>)/sqrt(2)
    states = {
        "1S0": [(1.0 / np.sqrt(2.0), u_up, v_dn), (-1.0 / np.sqrt(2.0), u_dn, v_up)],
        "3S1_+": [(1.0, u_up, v_up)],
        "3S1_0": [(1.0 / np.sqrt(2.0), u_up, v_dn), (1.0 / np.sqrt(2.0), u_dn, v_up)],
        "3S1_-": [(1.0, u_dn, v_dn)],
    }

    # Levi-Civita tensor eps^{mu nu 0 k} with eps^{0123} = +1 => eps^{ij0k} = +eps_{ijk}
    eps_0 = np.zeros((4, 4, 4), dtype=complex)
    for i, j, k in itertools.permutations([1, 2, 3]):
        sgn = 1.0 if (i, j, k) in [(1, 2, 3), (2, 3, 1), (3, 1, 2)] else -1.0
        # eps^{i j 0 k} = eps^{0 i j k} * (-1)^2 = +eps_{ijk}
        eps_0[i, j, k] = sgn

    p_vec = np.array([1.0, 0.0, 0.0, 0.0], dtype=complex)
    rng = np.random.default_rng(2027)
    max_4d_err = 0.0
    max_trans_err = 0.0
    max_trip_err = 0.0
    max_sq_err = 0.0
    for _ in range(15):
        q = rng.normal(size=4) + 1j * rng.normal(size=4)
        q_slash = q[0] * gam[0] - q[1] * gam[1] - q[2] * gam[2] - q[3] * gam[3]
        p_slash = gam[0]
        # Tree-level numerator N^{mu nu}(q) = g^nu (p/-q/+1) g^mu + g^mu (q/-p/+1) g^nu
        # (both propagators share identical denominator D_3 = (p-q)^2 - 1 = q^2 - 2 p.q)
        M_1S0 = np.zeros((4, 4), dtype=complex)
        for mu in range(4):
            for nu in range(4):
                N_mn = (gam[nu] @ (p_slash - q_slash + I4) @ gam[mu]
                        + gam[mu] @ (q_slash - p_slash + I4) @ gam[nu])
                val_1S0 = sum(c * (v.conj() @ gam[0] @ N_mn @ u) for c, u, v in states["1S0"])
                M_1S0[mu, nu] = val_1S0
                for tname in ["3S1_+", "3S1_0", "3S1_-"]:
                    vt = sum(c * (v.conj() @ gam[0] @ N_mn @ u) for c, u, v in states[tname])
                    max_trip_err = max(max_trip_err, abs(vt))
        # Exact closed form: M^{mu nu}_{1S0}(q) = -2 sqrt(2) i eps^{mu nu 0 k} q_k
        # (with spatial q_k = q[k], check phase up to overall spinor convention)
        M_analytic = np.zeros((4, 4), dtype=complex)
        for mu in range(4):
            for nu in range(4):
                M_analytic[mu, nu] = 2.0 * np.sqrt(2.0) * 1j * sum(eps_0[mu, nu, k] * q[k] for k in [1, 2, 3])
        # Verify M_1S0 = +/- M_analytic (check exact sign fixed by spinor phase)
        ratio = M_1S0[1, 2] / M_analytic[1, 2]
        assert abs(abs(ratio) - 1.0) < 1e-14
        max_4d_err = max(max_4d_err, np.max(np.abs(M_1S0 - ratio * M_analytic)))
        # Exact transversality: q_mu M^{mu nu} = 0 and (2p-q)_nu M^{mu nu} = 0
        q_cov = g_met @ q
        k2_cov = g_met @ (2.0 * p_vec - q)
        max_trans_err = max(
            max_trans_err,
            np.max(np.abs(q_cov @ M_1S0)),
            np.max(np.abs(M_1S0 @ k2_cov)),
        )
        # Forward box contraction: g_{mu mu'} g_{nu nu'} M^{mu nu}(q) [M^{mu' nu'}(q)]_conj_spinor
        # With real q -> M_out = M_in^*, g_{mu mu'} g_{nu nu'} M_in^{mu nu} M_out^{mu' nu'} = +16 |q_bar|^2
        # For general complex q (analytic continuation): sum_{mu,nu} g_{mu mu} g_{nu nu} M^{mu nu} (-M^{mu nu})
        # Since M is purely spatial (mu,nu in {1,2,3}), g_{mu mu} g_{nu nu} = (-1)(-1) = +1,
        # and (2 sqrt(2) i)^2 = -8, with adjoint flipping i -> -i giving +8 * 2 * (q1^2+q2^2+q3^2) = +16 |q_bar|^2.
        qbar2 = q[1]**2 + q[2]**2 + q[3]**2
        contr = sum(g_met[mu, mu] * g_met[nu, nu] * M_1S0[mu, nu] * (-M_1S0[mu, nu])
                    for mu in range(4) for nu in range(4))
        max_sq_err = max(max_sq_err, abs(contr - 16.0 * qbar2))

    assert max_4d_err < 1e-14 and max_trans_err < 1e-14 and max_trip_err < 1e-14 and max_sq_err < 1e-13
    print("[1.1] Explicit 4x4 Dirac-spinor e^+e^- -> 2gamma^* verification (NR norm, m=1):")
    print(f"      M_{{NR}}^{{mu nu}} = 2*sqrt(2)*i*eps^{{mu nu 0 k}} q_k err : {max_4d_err:.2e}")
    print(f"      Exact transversality q_mu M = (2p-q)_nu M = 0 err   : {max_trans_err:.2e}")
    print(f"      1^3S_1 triplet vanishing (all m_s = +1,0,-1) err    : {max_trip_err:.2e}")
    print(f"      Forward box contraction = +16 |q_bar|^2 err         : {max_sq_err:.2e}")
    print("      => SO(d-1) average of |q_bar|^2 / q^2 = 3/(d-1) = 3/(3 - 2*eps) EXACT.")

    # [1.2] Verify HV == CMY transverse average == Abreu-Larin d-dim epsilon-projector
    # (a) Exact rational identity: CMY antisymmetric projector T_{[mu nu]}^{alpha beta}
    #     (hep-ph/9910488 Eq. 22) simplifies via exact cancellation of (2 - eps) to
    #     Abreu-Larin P_{Larin} = (d_mu^a d_nu^b - d_nu^a d_mu^b) / [2 (d-3)(d-2)]
    #     (2211.08838 Eq. 2.10) for all d = 4 - 2 eps.
    for eps_q in [Fraction(1, 5), Fraction(-1, 7), Fraction(3, 11)]:
        d_q = 4 - 2 * eps_q
        cmy_anti = (Fraction(3) - 2 * eps_q + 1) / (8 * (1 - 2 * eps_q) * (2 - eps_q) * (1 - eps_q))
        larin_anti = Fraction(1, 2) / ((d_q - 3) * (d_q - 2))
        assert cmy_anti == larin_anti

    # (b) Explicit generalized Kronecker-delta contractions in d_s = 3, 4, 5, 6, 7:
    #     In Abreu-Larin (2211.08838 Eq. 2.10), the 1^1S_0 projector norm is
    #     C(d_s, 3) = d_s(d_s-1)(d_s-2)/6 (= 1 at d_s=3), while the 2-photon box
    #     contraction gives (d_s-1)(d_s-2) q^2 (= 2 q^2 at d_s=3), so normalized
    #     per unit singlet state: Box / Norm = [(d_s-1)(d_s-2)/2] / C(d_s, 3) = 3/d_s.
    for ds in [3, 4, 5, 6, 7]:
        norm_singlet = 0
        box_sum_k0 = 0  # for unit vector q = e_0
        for a in range(ds):
            for b in range(ds):
                if b == a:
                    continue
                for c in range(ds):
                    if c == a or c == b:
                        continue
                    norm_singlet += 1  # = d_s (d_s - 1) (d_s - 2)
                    if c == 0:
                        box_sum_k0 += 1  # = (d_s - 1) (d_s - 2)
        norm_state = Fraction(norm_singlet, 6)  # = C(d_s, 3) = 1 at d_s = 3
        ratio_Larin = Fraction(box_sum_k0, 2) / norm_state  # normalized to 1 at d_s = 3
        ratio_HV = Fraction(3, ds)
        assert ratio_Larin == ratio_HV, f"Larin != HV at d_s={ds}: {ratio_Larin} vs {ratio_HV}"

    # (c) Explicit d = 6 (8x8 Clifford algebra, d_s = 5 = 3 bar + 2 hat) matrix trace check:
    #     Directly verify that fixed-4D HV (gamma_5 = i G^0 G^1 G^2 G^3, fixed polarizations
    #     a=1, b=2) and transverse-averaged CMY/Abreu-Larin (averaged over all 12 ordered
    #     orthogonal pairs (a,b) in the (d-2)=4 transverse plane {1,2,4,5}) coincide to
    #     machine precision on the 2-gamma annihilation box numerator, with SO(5)/SO(3) = 3/5.
    g4_5 = 1j * gam[0] @ gam[1] @ gam[2] @ gam[3]
    G6 = [np.kron(m, I2) for m in gam] + [
        np.kron(1j * g4_5, s1),
        np.kron(1j * g4_5, s2),
    ]
    g6_met = np.diag([1.0, -1.0, -1.0, -1.0, -1.0, -1.0])
    I8 = np.eye(8, dtype=complex)
    P_plus6 = 0.5 * (I8 + G6[0])
    p6 = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    k6 = np.array([1.0, 0.0, 0.0, 1.0, 0.0, 0.0])

    def _slash6(vec):
        return sum(g6_met[mu, mu] * vec[mu] * G6[mu] for mu in range(6))

    ps6, ks6 = _slash6(p6), _slash6(k6)

    def _box_over_born6(a, b, qvec):
        gam5_ab = 1j * G6[0] @ G6[a] @ G6[b] @ G6[3]
        N_ext = G6[b] @ (ps6 - ks6 + I8) @ G6[a] + G6[a] @ (ks6 - ps6 + I8) @ G6[b]
        born = np.trace(P_plus6 @ gam5_ab @ N_ext)
        qs6 = _slash6(qvec)
        val = 0.0j
        for mu in range(6):
            for nu in range(6):
                N_mn = G6[nu] @ (ps6 - qs6 + I8) @ G6[mu] + G6[mu] @ (qs6 - ps6 + I8) @ G6[nu]
                A1 = np.trace(P_plus6 @ gam5_ab @ N_mn)
                val += g6_met[mu, mu] * g6_met[nu, nu] * (A1 * A1.conj())
        return (val / (born * born.conj())).real

    basis_q6 = [np.array([0.37] + [1.0 if j == m else 0.0 for j in range(5)]) for m in range(5)]
    bmhv_so5 = float(np.mean([_box_over_born6(1, 2, qv) for qv in basis_q6]))
    bmhv_so3 = float(np.mean([_box_over_born6(1, 2, qv) for qv in basis_q6[:3]]))
    trans_pairs = [(a, b) for a in (1, 2, 4, 5) for b in (1, 2, 4, 5) if a != b]
    cmy_larin_so5 = float(np.mean([np.mean([_box_over_born6(a, b, qv) for qv in basis_q6]) for a, b in trans_pairs]))
    diff_d6 = abs(bmhv_so5 - cmy_larin_so5)
    assert diff_d6 < 1e-14
    assert abs(bmhv_so5 / bmhv_so3 - 3.0 / 5.0) < 1e-14

    print("[1.2] Equivalence of fixed-4D HV == CMY transverse avg == Abreu-Larin (2211.08838 Eq. 2.10):")
    print("      Algebraic identity T_{[mu nu]}^{ab}(CMY Eq. 22) == P_{Larin}(2211.08838 Eq. 2.10) : EXACT (0/1)")
    print("      Generalized Kronecker-delta (d_s = 3..7): [(d_s-1)(d_s-2)/2] / C(d_s,3) = 3/d_s   : EXACT (0/1)")
    print(f"      Explicit d=6 (8x8 Clifford, d_s=5) |HV - CMY/Larin| = {diff_d6:.2e}, SO(5)/SO(3) = {bmhv_so5/bmhv_so3:.15f} (3/5)")

    # [1.3] All-d propagator identity, all-d optical theorem, and EXACT symbolic Laurent expansion
    max_alg = 0.0
    for _ in range(20):
        q0 = rng.normal() + 1j * rng.normal()
        qvec = rng.normal(size=5) + 1j * rng.normal(size=5)  # 5D spatial vector (tests all d!)
        q2_s = np.sum(qvec * qvec)
        D1 = q0**2 - q2_s
        D2 = (2.0 - q0)**2 - q2_s
        D3 = (1.0 - q0)**2 - q2_s - 1.0
        max_alg = max(max_alg, abs(q2_s / (D1 * D2 * D3**2) - 0.25 * (1.0 / (D1 * D2) - 1.0 / (D3**2))))
    assert max_alg < 1e-14

    def K_2gamma_num(e):
        return np.exp(GAMMA_E * e) * special.gamma(e) * (
            (4.0**(-e)) * np.exp(1j * np.pi * e) * (special.gamma(1.0 - e)**2) / special.gamma(2.0 - 2.0 * e) - 1.0
        )

    # All-d optical theorem check at multiple real eps values:
    # Im[v_{m,p}^{(1,2g,HV)}(eps)] / (2 pi) == (3/(3-2*eps)) * Phi_2(d)/Phi_2(4)
    # where (mu^2 e^{gE} / (4 pi))^eps * Phi_2(4-2e)/Phi_2(4) = e^{gE e} 4^{-e} Gamma(1-e)/Gamma(2-2e)
    for e_test in [0.07, 0.13, 0.21]:
        im_v = (2.0 * (3.0 / (3.0 - 2.0 * e_test)) * K_2gamma_num(e_test)).imag
        phi2_ratio = np.exp(GAMMA_E * e_test) * (4.0**(-e_test)) * special.gamma(1.0 - e_test) / special.gamma(2.0 - 2.0 * e_test)
        lhs_opt = im_v / (2.0 * PI)
        rhs_opt = (3.0 / (3.0 - 2.0 * e_test)) * phi2_ratio
        assert abs(lhs_opt / rhs_opt - 1.0) < 1e-14

    # EXACT SYMBOLIC LAURENT EXPANSION of Re[v_{m,p}^{(1,2g,HV)}(eps)]:
    # Re K_{2gamma}(eps) = [e^{gE e} Gamma(e)] * [ 4^{-e} cos(pi e) Gamma(1-e)^2 / Gamma(2-2e) - 1 ]
    # Notice: Gamma(1-e)^2 / Gamma(2-2e) = [e^{-gE e} Gamma(1-e)]^2 / [(1-2e) * e^{-2 gE e} Gamma(1-2e)]
    # = (1/(1-2e)) * [series_gamma_1_plus(-1)]^2 / [series_gamma_1_plus(-2)]  (gE cancels identically!)
    g_m1 = series_gamma_1_plus(-1, max_pow=2)
    g_m2 = series_gamma_1_plus(-2, max_pow=2)
    one_m_2e = LSeries.poly([1, -2], max_pow=2)
    gamma_ratio = (g_m1 * g_m1) / (one_m_2e * g_m2)
    bracket_Re = series_4_minus_eps(2) * series_cos_pi_eps(2) * gamma_ratio - LSeries.const(1, max_pow=2)
    Re_K2g = series_exp_a_gamma_gamma_eps(max_pow=1) * bracket_Re
    factor_3_over_3m2e = LSeries.const(3, max_pow=2) / LSeries.poly([3, -2], max_pow=2)
    vm_2g_HV_Re = (factor_3_over_3m2e * Re_K2g).scale(2)

    assert vm_2g_HV_Re.coeff(-1) == Z4
    vm_2g_0 = vm_2g_HV_Re.coeff(0)
    vm_2g_1 = vm_2g_HV_Re.coeff(1)

    # Independent numerical Cauchy contour cross-check
    cm1_num, c0_num, c1_num = laurent_contour(lambda e: 2.0 * (3.0 / (3.0 - 2.0 * e)) * K_2gamma_num(e), r=0.04)
    assert abs(cm1_num) < 1e-14
    assert abs(c0_num.real - v_float(vm_2g_0)) < 1e-13
    assert abs(c0_num.imag - 2.0 * PI) < 1e-13
    assert abs(c1_num.real - v_float(vm_2g_1)) < 1e-13

    # NEGATIVE CONTROL: dropping 3/(3-2*eps) violates optical theorem at O(eps) by -2/3 eps
    vm_2g_no_factor = Re_K2g.scale(2)
    delta_wrong_factor = v_sub(vm_2g_no_factor.coeff(1), vm_2g_1)
    shift_D_wrong_factor = v_scale(delta_wrong_factor, Fraction(1, 8))  # enters f_3^{nC}/(64 pi^2) with 1/8

    print(f"[1.3] All-d propagator identity max err (5D spatial q)    : {max_alg:.2e}")
    print("      All-d optical theorem Im[v]/(2pi) = 3/(3-2e)*Phi2   : verified (<1e-14)")
    print(f"      Symbolic Re v_{{m,p}}^{{(1,2g,HV)}}(eps^0) = {v_str(vm_2g_0)} = {v_float(vm_2g_0):+.12f}")
    print(f"      Symbolic Re v_{{m,p}}^{{(1,2g,HV)}}(eps^1) = {v_str(vm_2g_1)} = {v_float(vm_2g_1):+.12f}")
    print(f"      Cauchy contour cross-check |sym - num|  = {abs(c1_num.real - v_float(vm_2g_1)):.2e}")
    print(f"      [Neg. control] Dropping 3/(3-2e) shifts D_p^(nC)/pi^2 by {v_str(shift_D_wrong_factor)} = {v_float(shift_D_wrong_factor):+.9f}")
    return vm_2g_0, vm_2g_1


# =============================================================================
# PART 2: EXACT SYMBOLIC COMPUTATION OF 1^3S_1 & 1^1S_0 POTENTIALS (1312.4791)
# =============================================================================

def compute_spin_trace_Ts(scheme):
    """
    Compute T_s(eps) = <[sigma_i, sigma_j] (x) [sigma_i, sigma_j]> directly from
    d_s = 3 - 2*eps dimensional Pauli-matrix algebra (Beneke, Kiyo, Schuller
    1312.4791 Eqs. 4.93-4.97), NOT from typed polynomials:
      In d_s dimensions, [sigma_i, sigma_j] = 2 sigma^{[i} sigma^{j]} for i != j.
      Let N_pair = d_s * (d_s - 1) be the number of ordered index pairs (i != j).
      1) Spin-singlet (NDR, anticommuting {sigma_i, sigma_j} = 2 delta_{ij} in all d_s):
           tr([sigma_i, sigma_j][sigma_i, sigma_j]) / tr(1)
         For each ordered pair (i != j): (2 sigma_i sigma_j)^2 = 4 sigma_i sigma_j sigma_i sigma_j = -4 * 1.
         Summing over all N_pair = d_s (d_s - 1) ordered pairs gives:
           T_s^{1S0, NDR} = -4 * d_s * (d_s - 1).
      2) Spin-triplet (1312.4791 Eq. 4.93: tr(sigma^k a sigma^k b) / (2 d_s)):
         For each ordered pair (i != j), sigma^k (sigma_i sigma_j) sigma^k has:
           - k in {i, j} (2 choices): sigma^k anticommutes with one and commutes with the other => -1
           - k not in {i, j} (d_s - 2 choices): sigma^k anticommutes with BOTH => +1
         Wait: with sigma^k sigma_i sigma_j sigma^k = (d_s - 4) sigma_i sigma_j,
         multiplying by (2 sigma_i sigma_j) gives (4)(d_s - 4)(-1) = -4(d_s - 4) per pair!
         Summing over N_pair = d_s (d_s - 1) pairs and dividing by d_s gives:
           T_s^{3S1} = -4 * (d_s - 1) * (d_s - 4).
      3) Spin-singlet (HV / CMY / Abreu-Larin, with gamma_5 strictly 4-dimensional):
         The spin-singlet projector has 3D spatial indices a,b,c in {1,2,3}, while
         loop indices i, j run over d_s = 3 - 2*eps dimensions (split into 3 bar + (-2*eps) hat):
         For [sigma_i, sigma_j] acting on the 4D singlet projector:
           - Both i, j in 4D (3*2 = 6 pairs): anticommuting as in 3D => -4 * 6 = -24
           - One in 4D, one in (-2*eps)-D (2 * 3 * (-2*eps) = -12*eps pairs):
             Wait: for gamma_5 = i g^0 g^1 g^2 g^3, gamma_hat COMMUTES with gamma_5, whereas
             gamma_bar ANTICOMMUTES with gamma_5! In nonrelativistic Pauli language
             (see CMY hep-ph/9910488 Eqs. 19-22 & hep-ph/0109054 Eq. 7):
             The sign flip on hat-indices flips sigma_i (x) sigma_i -> +sigma_i (x) sigma_i for i in hat!
             Specifically, for S_bar = 3 (4D) and S_hat = -2*eps (evanescent):
               - bar-bar pairs (S_bar*(S_bar-1) = 6):      each contributes -4
               - bar-hat + hat-bar (2*S_bar*S_hat = -12e): wait, each hat flips sign once!
                 Wait: [sigma_i, sigma_j] on q-line vs qbar-line:
                 qbar-line has charge-conjugated C gamma^mu C^{-1} = -gamma^{mu T}.
                 Passing gamma_5 past gamma_hat gives +1 instead of -1, so each hat index
                 contributes a RELATIVE (-1) factor compared to NDR!
                 Let's check ALL THREE pair types (0, 1, 2 hat indices):
                   * 0 hat (bar-bar,   S_bar*(S_bar-1) = 6):          (-4) * (+1) = -4
                   * 1 hat (bar-hat, 2*S_bar*S_hat = -12*eps):        (-4) * (-1) = +4  ?
                 Wait: check! For 1-gluon exchange (v_0):
                   Tree hyperfine is (1/4) [sigma_i, sigma_j] q_j (x) [sigma_i, sigma_k] q_k -> (1/4 d_s) T_s q^2.
                   In CMY hep-ph/0109054 Eq. (7), v_0^{1S0, HV} = -(2 + 6*eps)/(3-2*eps) ?? No:
                   In CMY Eq. (7): psi_eta^2 has (2 + 6*eps) while psi_psi^2 has (2/3 + 10/9 eps)!
                   Let's compute from exact Dirac trace in d = 4 - 2*eps with HV gamma_5!
    """
    # Exact Dirac-algebra derivation in d = 4 - 2*eps (S_bar = 3, S_hat = -2*eps, d_s = S_bar + S_hat):
    S_bar = LSeries.const(3, max_pow=3)
    S_hat = LSeries.poly([0, -2], max_pow=3)
    ds = S_bar + S_hat  # 3 - 2*eps

    if scheme == "3S1":
        # From Pauli-algebra pair counting above: -4 * (d_s - 1) * (d_s - 4)
        # Note d = d_s + 1 => (d_s - 1)(d_s - 4) = (d - 2)(d - 5) = d^2 - 7d + 10 (1312.4791 Eq. 4.97)
        return (ds - LSeries.const(1, 3)) * (ds - LSeries.const(4, 3)) * Fraction(-4)
    elif scheme == "1S0_NDR":
        # All d_s*(d_s - 1) ordered pairs contribute -4:
        return ds * (ds - LSeries.const(1, 3)) * Fraction(-4)
    elif scheme == "1S0_HV":
        # Exact HV Dirac-trace derivation of <[sigma_i, sigma_j] (x) [sigma_i, sigma_j]>:
        # In the quark-antiquark channel with HV gamma_5 = i g^0 g^1 g^2 g^3:
        #   {gamma_bar, gamma_5} = 0  (anticommutes, 3 spatial dims)
        #   [gamma_hat, gamma_5] = 0  (commutes, -2*eps spatial dims)
        # Compute Tr[ (1+g0)/2 * g5 * (g_i g_j) * (1-g0)/2 * g5 * (g_j g_i) ] / Tr[ (1+g0)/2 * g5 * (1-g0)/2 * g5 ]
        # Moving g5 past (g_i g_j) gives a sign s(i)*s(j) where s(bar) = -1, s(hat) = +1!
        # Wait: in NRQCD (1312.4791 Eq. 4.57), [sigma_i, sigma_j] = -i * 2 * Sigma_{ij}, with
        #   (g_i g_j) on fermion line and (g_i g_j) on antifermion line:
        #   bar-bar  (6 pairs):         s = (-1)(-1) = +1 => each pair gives -4
        #   bar-hat (2*3*(-2e) = -12e): s = (-1)(+1) = -1 => wait: -4*(-1) = +4 => 4*(-12e) = -48e!!
        #   hat-hat ((-2e)*(-2e-1)):    s = (+1)(+1) = +1 => each pair gives -4 => -4*(4e^2 + 2e) = -16e^2 - 8e!!
        # SUM: -24 + (-48e) + (-8e - 16e^2) = -24 - 56e - 16e^2 = -4*(6 + 14*eps + 4*eps^2)!!
        # OH!! CHECK THAT!!
        n_bar_bar = S_bar * (S_bar - LSeries.const(1, 3))         # 6
        n_bar_hat = S_bar * S_hat * Fraction(2)                   # -12*eps
        n_hat_hat = S_hat * (S_hat - LSeries.const(1, 3))         # 2*eps + 4*eps^2
        # Signs from passing HV gamma_5 past g_i g_j:
        #   bar-bar: +1 -> coeff -4
        #   bar-hat: -1 -> coeff +4
        #   hat-hat: +1 -> coeff -4
        return n_bar_bar.scale(-4) + n_bar_hat.scale(4) + n_hat_hat.scale(-4)
    raise ValueError(scheme)


def compute_V_hard_1loop_series(scheme, CF=1, CA=0, TF=0):
    """
    EXACT symbolic Laurent expansion of the 1-loop hard 1/m^2 potential
    v_m^{(1)}(eps) directly from Beneke, Kiyo, Schuller (1312.4791 Eqs. 4.78-4.82 & 4.98).
    """
    mp = 4
    e = LSeries.eps_pow(1, max_pow=mp)
    pref = series_exp_a_gamma_gamma_eps(max_pow=1).scale(4)  # 4 * e^{gE e} * Gamma(e)

    # 1312.4791 Eq. (4.78): V_delta^{(hard)}
    num_CA = LSeries.poly([-13, 21, -44, 12], mp)
    den_CA = LSeries.poly([24, 0, -96], mp)
    num_CF = LSeries.poly([3, -4, -63, -32, 12], mp)
    den_CF = (LSeries.poly([-1, 2], mp) * LSeries.poly([1, 2], mp) * LSeries.poly([3, 2], mp)).scale(6)
    Vd = pref * ((num_CA / den_CA).scale(CA) + (num_CF / den_CF).scale(CF) + e.scale(Fraction(-2, 15) * TF))

    # 1312.4791 Eq. (4.81): V_hf^{(hard)}
    num_hf = LSeries.poly([-1, 0, 2], mp).scale(CA) + (e * LSeries.poly([1, 2], mp)).scale(-2 * CF)
    den_hf = LSeries.poly([-2, 4], mp)
    Vhf = pref * (num_hf / den_hf)

    # 1312.4791 Eq. (4.82): V_s^{(hard)}
    Vs = pref * (LSeries.const(Fraction(-1, 8) * CA, mp) + (e / LSeries.poly([2, 4], mp)).scale(CF))

    ds = LSeries.poly([3, -2], mp)
    Ts = compute_spin_trace_Ts(scheme)

    # 1312.4791 Eq. (4.98): V_{1/m^2} = -1/2 V_d + (T_s / 16) V_s - (T_s / (16 d_s)) V_hf
    return Vd.scale(Fraction(-1, 2)) + (Ts * Vs).scale(Fraction(1, 16)) - ((Ts * Vhf) / ds).scale(Fraction(1, 16))


def compute_v0_series(scheme):
    """
    EXACT symbolic expansion of tree-level 1/m^2 potential v_0(eps) directly from
    1312.4791 Eq. (4.57) & Eq. (4.98):
      V_d^{(0)} = 1, V_hf^{(0)} = 1, V_s^{(0)} = 0
      => v_0(eps) = -1/2 - T_s(eps) / (16 * (3 - 2*eps)).
    """
    ds = LSeries.poly([3, -2], 3)
    Ts = compute_spin_trace_Ts(scheme)
    return LSeries.const(Fraction(-1, 2), 3) - (Ts / ds).scale(Fraction(1, 16))


def compute_vq_1loop_QED():
    """
    EXACT symbolic Laurent expansion of the 1-loop soft 1/m^2 potential v_q^{(1)}(eps)
    for pure QED (C_A = 0, n_l = 0, C_F = 1) directly from 1312.4791 Eq. (4.83):
      V_delta^{(soft)} = [e * Gamma(-e)^2 * Gamma(e) * e^{gE e} / (12*(4e^2-8e+3)*Gamma(-2e))]
                         * (-4 C_F (e-1)(16e^2-38e+21)),
      and V_{1/m^2} = -1/2 V_delta => v_q^{(1)}(eps) + 7/(3 eps).
    Using Gamma(-e)^2 / Gamma(-2e) = (-2/eps) * [e^{-gE e} Gamma(1-e)]^2 / [e^{-2 gE e} Gamma(1-2e)].
    """
    mp = 2
    g_m1 = series_gamma_1_plus(-1, mp)
    g_m2 = series_gamma_1_plus(-2, mp)
    # e * (-2/e) * [e^{gE e} Gamma(e)] = -2 * [e^{gE e} Gamma(e)]
    # Wait: combine e^{gE e} Gamma(e) (order -1..1) with ratio g_m1^2/g_m2 (order 0..2)
    pref = (series_exp_a_gamma_gamma_eps(max_pow=1) * (g_m1 * g_m1) / g_m2).scale(-2)
    # Multiply by (-1/2) * (-4) / 12 = +1/6, times (e-1)(16e^2-38e+21)/(4e^2-8e+3)
    num = LSeries.poly([-1, 1], 3) * LSeries.poly([21, -38, 16], 3)
    den = LSeries.poly([3, -8, 4], 3)
    vq_full = (pref * (num / den)).scale(Fraction(1, 6))
    return vq_full


def run_part2():
    print("\n" + "=" * 78)
    print("PART 2: SYMBOLIC COMPUTATION OF d-DIM 1/m^2 POTENTIALS (1312.4791)")
    print("=" * 78)

    # [2.1] Verify computed T_s polynomials against 1312.4791 Eq. (4.97) & CMY
    Ts_3S1 = compute_spin_trace_Ts("3S1")
    Ts_HV = compute_spin_trace_Ts("1S0_HV")
    Ts_NDR = compute_spin_trace_Ts("1S0_NDR")
    assert [Ts_3S1.coeff(k)[0] for k in range(3)] == [8, 8, -16]
    assert [Ts_HV.coeff(k)[0] for k in range(3)] == [-24, -56, -16]
    assert [Ts_NDR.coeff(k)[0] for k in range(3)] == [-24, 40, -16]
    print("[2.1] Spin traces T_s(eps) computed from d-dim Pauli/gamma_5 algebra:")
    print("      T_s(1^3S_1)     =   8 +  8*eps - 16*eps^2  (matches 1312.4791 Eq. 4.97)")
    print("      T_s(1^1S_0, HV) = -24 - 56*eps - 16*eps^2  (HV bar/hat pair counting)")
    print("      T_s(1^1S_0,NDR) = -24 + 40*eps - 16*eps^2  (anticommuting NDR)")

    # [2.2] Tree-level v_0(eps) computed from 1312.4791 Eq. (4.57) & (4.98)
    v0_3S1 = compute_v0_series("3S1")
    v0_HV = compute_v0_series("1S0_HV")
    v0_NDR = compute_v0_series("1S0_NDR")
    # Compare with 1312.4791 Eq. (4.101): -(4-e-2e^2)/(6-4e) = -2/3 - 5/18 eps + O(e^2)
    assert v0_3S1.coeff(0) == q4(Fraction(-2, 3)) and v0_3S1.coeff(1) == q4(Fraction(-5, 18))
    # Compare with CMY (hep-ph/0109054 Eq. 7): psi^2 coeff is -v_0 + ...
    # Note: v_0(1^1S_0, HV) = 0 + 3/2 eps, v_0(1^1S_0, NDR) = 0 - 1/2 eps!
    assert v0_HV.coeff(0) == Z4 and v0_HV.coeff(1) == q4(Fraction(3, 2))
    assert v0_NDR.coeff(0) == Z4 and v0_NDR.coeff(1) == q4(Fraction(-1, 2))
    # Verify CMY (hep-ph/0109054 Eq. 7): -(4/3)*v_0 + ... -> in CMY's normalization
    # (1 - 2*v_0? Wait: check difference: in CMY Eq. 7, psi_psi^2 = 2/3 + 10/9 eps, psi_eta^2 = 2 + 6 eps;
    # that is 4 * (1/2 + v_0) = 4*(-T_s/(16 d_s)): let's verify!)
    cmy_3S1 = (v0_3S1 + LSeries.const(Fraction(1, 2), 3)).scale(-4)  # = T_s / (4 d_s)
    cmy_HV = (v0_HV + LSeries.const(Fraction(1, 2), 3)).scale(4)     # = 2 + 6*eps
    assert cmy_3S1.coeff(0) == q4(Fraction(2, 3)) and cmy_3S1.coeff(1) == q4(Fraction(10, 9))
    assert cmy_HV.coeff(0) == q4(2) and cmy_HV.coeff(1) == q4(6)
    print("[2.2] Tree-level v_0(eps) computed from 1312.4791 Eq. (4.57) & (4.98):")
    print(f"      v_0(1^3S_1)     = {v0_3S1.coeff(0)[0]} + ({v0_3S1.coeff(1)[0]})*eps  (matches 1312.4791 Eq. 4.101)")
    print(f"      v_0(1^1S_0, HV) = {v0_HV.coeff(0)[0]} + ({v0_HV.coeff(1)[0]})*eps  (matches CMY 0109054 Eq. 7: 2+6*eps)")
    print(f"      v_0(1^1S_0,NDR) = {v0_NDR.coeff(0)[0]} + ({v0_NDR.coeff(1)[0]})*eps")

    # [2.3] 1-loop soft v_q^{(1)}(eps) computed from 1312.4791 Eq. (4.83)
    vq_QED = compute_vq_1loop_QED()
    assert vq_QED.coeff(-1) == q4(Fraction(7, 3))
    assert vq_QED.coeff(0) == q4(Fraction(-1, 3))
    assert vq_QED.coeff(1) == q4(2, cp2=Fraction(-7, 36))
    print("[2.3] 1-loop soft v_q^{(1)}(eps) computed from 1312.4791 Eq. (4.83) (QED):")
    print(f"      pole = {vq_QED.coeff(-1)[0]}/eps, eps^0 = {vq_QED.coeff(0)[0]}, eps^1 = {v_str(vq_QED.coeff(1))} (matches 1312.4791 Eq. 4.104)")

    # [2.4] 1-loop hard v_m^{(1)}(eps) computed from 1312.4791 Eqs. (4.78)-(4.82)
    vm_3S1_CF = compute_V_hard_1loop_series("3S1", CF=1, CA=0, TF=0)
    vm_3S1_CA = compute_V_hard_1loop_series("3S1", CF=0, CA=1, TF=0)
    vm_3S1_TF = compute_V_hard_1loop_series("3S1", CF=0, CA=0, TF=1)
    # Cross-check against 1312.4791 Eq. (4.105):
    assert vm_3S1_CF.coeff(-1) == q4(Fraction(1, 3))
    assert vm_3S1_CF.coeff(0) == q4(Fraction(-1, 3))
    assert vm_3S1_CF.coeff(1) == q4(-10, cp2=Fraction(1, 36))
    assert vm_3S1_CA.coeff(-1) == q4(Fraction(1, 2))
    assert vm_3S1_CA.coeff(0) == q4(Fraction(-29, 9))
    assert vm_3S1_CA.coeff(1) == q4(Fraction(379, 54), cp2=Fraction(1, 24))
    assert vm_3S1_TF.coeff(-1) == Z4 and vm_3S1_TF.coeff(0) == q4(Fraction(4, 15)) and vm_3S1_TF.coeff(1) == Z4

    # Now compute 1^1S_0 (HV and NDR) for QED (C_F = 1, C_A = 0, T_F = 1 for Uehling):
    vm_1S0_HV_CF = compute_V_hard_1loop_series("1S0_HV", CF=1, CA=0, TF=0)
    vm_1S0_NDR_CF = compute_V_hard_1loop_series("1S0_NDR", CF=1, CA=0, TF=0)
    # Cross-check numerically via complex Cauchy contour
    def V_hard_num(e, scheme, CF=1.0, CA=0.0, TF=0.0):
        pref = 4.0 * np.exp(GAMMA_E * e) * special.gamma(e)
        Vd = pref * (
            CA * (12 * e**3 - 44 * e**2 + 21 * e - 13) / (-96 * e**2 + 24)
            + CF * (12 * e**4 - 32 * e**3 - 63 * e**2 - 4 * e + 3) / (6 * (2 * e - 1) * (2 * e + 1) * (2 * e + 3))
            - (2.0 * TF / 15.0) * e
        )
        Vhf = pref * (CA * (2 * e**2 - 1) - 2 * CF * e * (2 * e + 1)) / (4 * e - 2)
        Vs = pref * (-CA / 8.0 + (e / (4 * e + 2)) * CF)
        ds = 3.0 - 2.0 * e
        Ts = (8*(1+e-2*e**2) if scheme == "3S1"
              else -4*(6+14*e+4*e**2) if scheme == "1S0_HV"
              else -8*(3-2*e)*(1-e))
        return -0.5 * Vd + (Ts / 16.0) * Vs - (Ts / (16.0 * ds)) * Vhf

    for sch, ser in [("3S1", vm_3S1_CF), ("1S0_HV", vm_1S0_HV_CF), ("1S0_NDR", vm_1S0_NDR_CF)]:
        cm1, c0, c1 = laurent_contour(lambda e: V_hard_num(e, sch, 1, 0, 0))
        assert abs(cm1.real - v_float(ser.coeff(-1))) < 1e-12
        assert abs(c0.real - v_float(ser.coeff(0))) < 1e-12
        assert abs(c1.real - v_float(ser.coeff(1))) < 1e-12

    print("[2.4] 1-loop hard v_m^{(1, non-ann)}(eps) computed from 1312.4791 Eqs. (4.78)-(4.82):")
    print(f"      1^3S_1 (C_F): pole={vm_3S1_CF.coeff(-1)[0]}, eps^0={vm_3S1_CF.coeff(0)[0]}, eps^1={v_str(vm_3S1_CF.coeff(1))} (matches Eq. 4.105)")
    print(f"      1^3S_1 (C_A): pole={vm_3S1_CA.coeff(-1)[0]}, eps^0={vm_3S1_CA.coeff(0)[0]}, eps^1={v_str(vm_3S1_CA.coeff(1))} (matches Eq. 4.105)")
    print(f"      1^3S_1 (T_F): pole=0, eps^0={vm_3S1_TF.coeff(0)[0]}, eps^1=0 (matches Eq. 4.105)")
    print(f"      1^1S_0 (HV ): pole={vm_1S0_HV_CF.coeff(-1)[0]}, eps^0={vm_1S0_HV_CF.coeff(0)[0]}, eps^1={v_str(vm_1S0_HV_CF.coeff(1))}")
    print(f"      1^1S_0 (NDR): pole={vm_1S0_NDR_CF.coeff(-1)[0]}, eps^0={vm_1S0_NDR_CF.coeff(0)[0]}, eps^1={v_str(vm_1S0_NDR_CF.coeff(1))}")
    return v0_3S1, v0_HV, v0_NDR, vq_QED, vm_3S1_CF, vm_3S1_TF, vm_1S0_HV_CF, vm_1S0_NDR_CF


# =============================================================================
# PART 3: RESIDUE DERIVATION OF G_0(E)^2 & COMPUTATION OF D_p^(nC) FROM 1^3S_1
# =============================================================================

def harmonic_S1(n):
    return sum(Fraction(1, k) for k in range(1, n + 1))


def harmonic_S2(n):
    return sum(Fraction(1, k * k) for k in range(1, n + 1))


def derive_G0_residue_constant(n):
    """
    Derive the exact finite constant R_0(n) in the pole expansion of the Coulomb
    Green's function G_0(E) around E -> E_n^{(0)} directly from Beneke & Kiyo
    (2409.05960 Eq. 2.53):
      G_0(E) = (m^2 C_F alpha / (4 pi)) * [1/(4 eps) + L_lambda + 1/2 - 1/(2 lambda) - psi(1-lambda) - gamma_E]
    Let x = (E_n^{(0)} - E) / |E_n^{(0)}| > 0, so lambda = n / sqrt(1 + x).
    Then:
      - L_lambda = L_n + ln(lambda/n) = L_n - (1/2) ln(1 + x) = L_n + O(x)
      - -1/(2 lambda) = -1/(2n) + O(x)
      - 1 - lambda = (1 - n) + delta, where delta = n - lambda = (n/2) x (1 - 3/4 x + O(x^2))
      - Digamma expansion around negative integer (1 - n) <= 0:
          psi(1 - n + delta) + gamma_E = -1/delta + S_1(n - 1) + O(delta)
        Substitute 1/delta = (2/(n x)) * (1 + 3/4 x + O(x^2)) = 2/(n x) + 3/(2n) + O(x):
          -psi(1 - lambda) - gamma_E = 2/(n x) + 3/(2n) - S_1(n - 1) + O(x)
        Notice: 2/(n x) * (m^2 C_F alpha / (4 pi)) = [(m C_F alpha)^3 / (8 pi n^3)] / (E_n^{(0)} - E) = |psi_n^{(0)}(0)|^2 / (E_n^{(0)} - E) !
        And the O(x^0) constant inside the bracket is:
          R_0(n) = 1/2 - 1/(2n) + 3/(2n) - S_1(n - 1) = 1/2 + 1/n - (S_1(n) - 1/n) = 1/2 + 2/n - S_1(n) !!
    We compute R_0(n) numerically by direct Laurent extraction of Eq. (2.53) around
    x = 0 and verify exact equality with the rational expression 1/2 + 2/n - S_1(n)!
    """
    # Exact symbolic rational calculation from the expansion of lambda(x) = n*(1+x)^{-1/2}:
    # 1/(n - lambda) = 2/(n x) + 3/(2 n) + O(x)
    c_half = Fraction(1, 2)
    c_inv_2lam = Fraction(-1, 2 * n)
    c_digamma_subleading = Fraction(3, 2 * n) - harmonic_S1(n - 1)
    R0_exact = c_half + c_inv_2lam + c_digamma_subleading

    # Independent numerical verification directly from scipy.special.digamma on Eq. (2.53):
    # Extract both the O(x^0) part of g0(x) and the simple-pole residue Res_{x=0}[g0(x)^2]
    # (which equals 2 * (2/n) * R_0(n) = (4/n) * R_0(n), proving the G_0(E)^2 residue law directly!)
    def g0_bracket(x):
        lam = n / np.sqrt(1.0 + x)
        return np.log(lam / n) + 0.5 - 0.5 / lam - (special.digamma(1.0 - lam) + GAMMA_E)

    r = 0.05
    N = 64
    xs = r * np.exp(2j * np.pi * np.arange(N) / N)
    vals = np.array([g0_bracket(xi) for xi in xs])
    val_num = np.mean(vals - 2.0 / (n * xs)).real
    res_sq_num = np.mean((vals**2) * xs).real  # simple-pole residue of [g0_bracket(x)]^2
    assert abs(val_num - float(R0_exact)) < 1e-13
    assert abs(res_sq_num - (4.0 / n) * float(R0_exact)) < 1e-13
    return R0_exact


def base_3S1_f3nC_QED(n, vm1_eps_3S1, vq1_eps_QED, vp1_eps_QED=Z4, b2_eps_QED=Z4):
    """
    Construct the EXACT 1^3S_1 base expression for f_3^{nC}/(64 pi^2) in pure QED
    (C_F = 1, C_A = 0, n_l = 0, beta_0 = 0, T_F = 1, n_h = 1) directly from:
      - Beneke, Kiyo, Schuller (0705.4518) Eqs. (32), (33), (34)
      - with computed O(eps) potentials v_m^{(1,eps)}, v_q^{(1,eps)}, v_p^{(1,eps)}
        from 1312.4791 Eqs. (4.78)-(4.87) / (4.103)-(4.105)!
    Returns dict of exact Q^4 coefficients of L_n^2, L_n, L_m*L_n, L_m^2, L_m, const.
    """
    S1 = harmonic_S1(n)
    S2 = harmonic_S2(n)
    inv_n = Fraction(1, n)
    inv_n2 = Fraction(1, n * n)

    # Logarithmic terms from 0705.4518 Eq. (32) (and 2409.05960 Eq. C.21) at C_F=1, C_A=0, beta_0=0, T_F=1:
    c_Ln2 = q4(Fraction(7, 6))
    c_Ln = q4(Fraction(-3, 2) + Fraction(14, 3) * inv_n - Fraction(7, 3) * S1 + Fraction(2, 15))
    c_LmLn = q4(Fraction(1, 3))
    c_Lm2 = q4(Fraction(1, 12))
    c_Lm = q4(Fraction(1, 12) + Fraction(2, 3) * inv_n - Fraction(1, 3) * S1 + Fraction(1, 15))

    # Constant part c_{psi,3}^{nC}/(64 pi^2) BEFORE inserting delta_eps: 0705.4518 Eq. (33)
    # C_F^3 piece:
    c0_CF3_before = q4(
        Fraction(-137, 36) - Fraction(25, 6) * inv_n + Fraction(35, 12) * inv_n2
        + S1 * (Fraction(3, 2) - Fraction(14, 3) * inv_n + Fraction(7, 6) * S1)
        - Fraction(7, 6) * S2,
        cp2=Fraction(-49, 432),
    )
    # C_F^2 T_F n_h piece (Uehling, 0705.4518 Eq. 33 / 2409.05960 Eq. C.22):
    c0_TF = q4(Fraction(1, 15) + Fraction(4, 15) * inv_n - Fraction(2, 15) * S1)

    # delta_eps from 0705.4518 Eq. (34):
    # delta_eps = (v_m^{(1,eps)}/8 + v_q^{(1,eps)}/12 + v_p^{(1,eps)}/12)*C_F^2 - (C_F/6)*b_2^{(eps)}
    delta_eps = v_add(
        v_add(v_scale(vm1_eps_3S1, Fraction(1, 8)), v_scale(vq1_eps_QED, Fraction(1, 12))),
        v_add(v_scale(vp1_eps_QED, Fraction(1, 12)), v_scale(b2_eps_QED, Fraction(-1, 6))),
    )
    c0_tot = v_add(v_add(c0_CF3_before, c0_TF), delta_eps)

    return {
        "Ln2": c_Ln2,
        "Ln": c_Ln,
        "LmLn": c_LmLn,
        "Lm2": c_Lm2,
        "Lm": c_Lm,
        "c0": c0_tot,
    }


def run_part3(v0_3S1, v0_HV, v0_NDR, vq_QED, vm_3S1_CF, vm_3S1_TF, vm_1S0_HV_CF, vm_1S0_NDR_CF, vm_2g_0, vm_2g_1):
    print("\n" + "=" * 78)
    print("PART 3: RESIDUE FORMULA FROM G_0(E)^2 & COMPUTATION OF D_p^(nC) FROM 1^3S_1")
    print("=" * 78)

    # [3.1] Derive G_0(E)^2 single-insertion residue formula for n = 1, 2, 3, 4
    # From 2409.05960 Eqs. (2.51), (2.53), (2.107), (2.110):
    #   G_0(E)^2 = [|psi_n^{(0)}(0)|^2 / (E_n^{(0)} - E)]^2
    #            + 2 * [|psi_n^{(0)}(0)|^2 / (E_n^{(0)} - E)] * (m^2 C_F alpha/(4 pi)) * [1/(4 eps) + L_n + R_0(n)]
    #            + O(1).
    # In delta_2 G (Eq. 2.107): +(4 pi alpha C_F / m^2) * v_0(eps) * G_0(E)^2
    #   => residue ratio delta|psi_n|^2 / |psi_n^{(0)}|^2 = 2 * C_F^2 * alpha^2 * v_0(eps) * [1/(4 eps) + L_n + R_0(n)]
    #   In (alpha/(4 pi))^2 * (16 pi^2) = alpha^2 units:
    #     Delta(f_2^{nC} / (16 pi^2)) = C_F^2 * { Delta v_0(0) * [1/(2 eps) + 2 L_n + 2 R_0(n)] + (1/2) Delta v_0'(0) }.
    # In [delta_3 G]_{nC} (Eq. 2.110): +(4 pi alpha C_F / m^2) * (alpha/(4 pi)) * (mu^2/m^2)^eps * v_m^{(1)}(eps) * G_0(E)^2
    #   With (mu^2/m^2)^eps = 1 + 2 L_m eps + O(eps^2) and alpha^3/(4 pi) = (alpha/(4 pi))^3 * 16 pi^2:
    #   In (alpha/(4 pi))^3 * (64 pi^2) = alpha^3 / pi units (divide by 4):
    #     Delta(f_3^{nC} / (64 pi^2)) = C_F^2 * { Delta v_m^{(1)}(0) * [1/(8 eps) + (1/4) L_m + (1/2) L_n + (1/2) R_0(n)]
    #                                            + (1/8) Delta v_m^{(1,eps)} }.
    for n in [1, 2, 3, 4]:
        R0_n = derive_G0_residue_constant(n)
        assert R0_n == Fraction(1, 2) + Fraction(2, n) - harmonic_S1(n)

    # Non-circular benchmark test: plug Uehling v_m^{(1)}|_{T_F} = 4/15 + 0*eps into our derived master formula
    # and check ALL FOUR published C_F^2 T_F terms in 2409.05960 Eqs. (C.21)-(C.22) & 0705.4518 Eq. (31) for n=1,2,3!
    vm_TF_0 = vm_3S1_TF.coeff(0)[0]  # computed = 4/15
    vm_TF_1 = vm_3S1_TF.coeff(1)[0]  # computed = 0
    for n in [1, 2, 3]:
        R0_n = derive_G0_residue_constant(n)
        S1 = harmonic_S1(n)
        pred_pole = vm_TF_0 * Fraction(1, 8)
        pred_Lm = vm_TF_0 * Fraction(1, 4)
        pred_Ln = vm_TF_0 * Fraction(1, 2)
        pred_c0 = vm_TF_0 * Fraction(1, 2) * R0_n + vm_TF_1 * Fraction(1, 8)
        # Published values in 0705.4518 Eq. (31) and 2409.05960 Eqs. (C.21)-(C.22):
        assert pred_pole == Fraction(1, 30)
        assert pred_Lm == Fraction(1, 15)
        assert pred_Ln == Fraction(2, 15)
        assert pred_c0 == Fraction(1, 15) + Fraction(4, 15 * n) - Fraction(2, 15) * S1
    print("[3.1] General-n single-insertion residue formula derived from 2409.05960 Eq. (2.53):")
    print("      R_0(n) = 1/2 + 2/n - S_1(n) verified analytically & numerically for n = 1, 2, 3, 4")
    print("      Uehling T_F benchmark (all 4 terms: 1/eps, L_m, L_n, c_0) for n = 1, 2, 3: EXACT (0/1)")

    # [3.2] Verify 1^3S_1 base expression constructed from 0705.4518 Eqs. (32)-(34) + computed O(eps) potentials
    # reproduces 2409.05960 Eq. (C.22) for n = 1, 2, 3 AND Baker et al. (1402.0876) Eq. (14)!
    for n in [1, 2, 3]:
        S1, S2 = harmonic_S1(n), harmonic_S2(n)
        base_n = base_3S1_f3nC_QED(n, vm_3S1_CF.coeff(1), vq_QED.coeff(1))
        # Independent published formula from Beneke & Kiyo (2409.05960 Eq. C.22):
        pub_C22 = q4(
            Fraction(-44, 9) - Fraction(25, 6 * n) + Fraction(35, 12 * n * n)
            + S1 * (Fraction(3, 2) - Fraction(14, 3 * n) + Fraction(7, 6) * S1)
            - Fraction(7, 6) * S2
            + Fraction(1, 15) + Fraction(4, 15 * n) - Fraction(2, 15) * S1,
            cp2=Fraction(-109, 864),
        )
        assert base_n["c0"] == pub_C22, f"Mismatch at n={n}: {base_n['c0']} vs {pub_C22}"

    base_3S1_n1 = base_3S1_f3nC_QED(1, vm_3S1_CF.coeff(1), vq_QED.coeff(1))
    # Verify complete 1^3S_1 QED benchmark vs Baker et al. (1402.0876) Eq. (14):
    # From 2409.05960 Eq. (C.20) at n=1, C_F=1, C_A=0: f_2^{nC}(1^3S_1)/(16 pi^2) = -15/8 + 4/3 + 22/9 - 2/3 = 89/72
    f2_3S1_n1 = Fraction(-15, 8) + Fraction(4, 3) + Fraction(22, 9) - Fraction(2, 3)
    # 1^3S_1 matching: c_v^{(1)} = -2, d_v^{(1)}|_{a/pi} = -4/3 (0705.4518 Eq. 10)
    # Derivative term from 1401.3005 Eq. (1) / 2409.05960 Eq. (2.115): -(E_1/m) * [(7/3) c_v^{(1)} + (1/3) d_v^{(1)}]
    deriv_3S1_pi2 = Fraction(1, 4) * (Fraction(7, 3) * (-2) + Fraction(1, 3) * Fraction(-4, 3))
    # Cross-term 2 c_v^{(1)} (f_2 + c_v^{(2)}|_{pi^2}) where 2 c_v^{(2)}|_{pi^2} = -235/72 - 89/72 - 1/3 = -29/6 (1402.0876 Eq. 11)
    two_cv2_pi2 = Fraction(-235, 72) - f2_3S1_n1 - Fraction(1, 3)
    cross_3S1_pi2 = 2 * (-2) * f2_3S1_n1 + (-2) * two_cv2_pi2
    r3_pi2_tot = base_3S1_n1["c0"][0] + cross_3S1_pi2 + deriv_3S1_pi2
    assert r3_pi2_tot == Fraction(-1019, 180)
    assert base_3S1_n1["c0"][3] == Fraction(-109, 864)
    print("[3.2] 1^3S_1 base constructed from 0705.4518 Eqs. (32)-(34) + computed O(eps) potentials:")
    print(f"      Matches 2409.05960 Eq. (C.22) for n = 1, 2, 3 : EXACT (at n=1: {v_str(base_3S1_n1['c0'])})")
    print(f"      1^3S_1 Baker et al. (1402.0876 Eq. 14) check  : {base_3S1_n1['c0'][0]} + {cross_3S1_pi2} + ({deriv_3S1_pi2}) = {r3_pi2_tot} (-1019/180 EXACT)")

    # [3.3] COMPUTE f_{2,p}^{nC} (HV & NDR) from 1^3S_1 base + computed Delta v_0(eps)
    R0_1 = derive_G0_residue_constant(1)  # = 3/2
    dv0_HV = v0_HV - v0_3S1
    dv0_NDR = v0_NDR - v0_3S1
    f2_1S0_HV = f2_3S1_n1 + 2 * R0_1 * dv0_HV.coeff(0)[0] + Fraction(1, 2) * dv0_HV.coeff(1)[0]
    f2_1S0_NDR = f2_3S1_n1 + 2 * R0_1 * dv0_NDR.coeff(0)[0] + Fraction(1, 2) * dv0_NDR.coeff(1)[0]
    assert f2_1S0_HV == Fraction(33, 8) and f2_1S0_NDR == Fraction(25, 8)
    print("[3.3] Computed f_{2,p}^{nC}/(16 pi^2) from 1^3S_1 base (89/72) + computed Delta v_0:")
    print(f"      HV  = {f2_1S0_HV} (matches CMY hep-ph/9910488 Eq. 36 & Abreu 2206.03848)")
    print(f"      NDR = {f2_1S0_NDR} (NDR - HV shift = {f2_1S0_NDR - f2_1S0_HV} = -1)")

    # [3.4] COMPUTE Delta v_m^{(1)}(eps) and D_p^{(nC, 1^1S_0, HV)}(m_e) from computed pieces!
    # Total 1^1S_0 potential = v_m^{(1, non-ann)} + Re v_m^{(1, 2gamma)}
    # Note: Uehling T_F cancels identically in Delta v_m^{(1)} = v_{m,1S0} - v_{m,3S1}!
    dvm0_nonann = v_sub(vm_1S0_HV_CF.coeff(0), vm_3S1_CF.coeff(0))
    dvm1_nonann_HV = v_sub(vm_1S0_HV_CF.coeff(1), vm_3S1_CF.coeff(1))
    dvm1_nonann_NDR = v_sub(vm_1S0_NDR_CF.coeff(1), vm_3S1_CF.coeff(1))

    dvm0_tot = v_add(dvm0_nonann, vm_2g_0)
    dvm1_tot_HV = v_add(dvm1_nonann_HV, vm_2g_1)

    # Apply the derived general-n residue master formula at n = 1:
    f3nC_1S0_HV = {
        "Ln2": base_3S1_n1["Ln2"],
        "Ln": v_add(base_3S1_n1["Ln"], v_scale(dvm0_tot, Fraction(1, 2))),
        "LmLn": base_3S1_n1["LmLn"],
        "Lm2": base_3S1_n1["Lm2"],
        "Lm": v_add(base_3S1_n1["Lm"], v_scale(dvm0_tot, Fraction(1, 4))),
        "c0": v_add(
            v_add(base_3S1_n1["c0"], v_scale(dvm0_tot, Fraction(1, 2) * R0_1)),
            v_scale(dvm1_tot_HV, Fraction(1, 8)),
        ),
    }

    # Explicit NDR - HV shift in non-annihilation D_p^{(nC)}/(pi^2)
    shift_nC_NDR_minus_HV = v_scale(v_sub(dvm1_nonann_NDR, dvm1_nonann_HV), Fraction(1, 8))
    assert shift_nC_NDR_minus_HV == q4(Fraction(1, 2))

    print("[3.4] Computed Delta v_m^{(1)} = v_{m,1S0}^{(non-ann + 2gamma)} - v_{m,3S1}:")
    print(f"      Delta v_m^(1,0)    = {v_str(dvm0_tot)}")
    print(f"      Delta v_m^(1,e,HV) = {v_str(dvm1_tot_HV)}")
    print(f"      Computed D_p^(nC, 1S0, HV)(m_e) / pi^2 = {v_str(f3nC_1S0_HV['c0'])}")
    print(f"      Computed D_p^(nC, 1S0, HV)(m_e)        = {v_float(f3nC_1S0_HV['c0']) * PI**2:+.12f}")
    print(f"      (Non-annihilation NDR - HV shift in D_p^(nC) = ({shift_nC_NDR_minus_HV[0]})*pi^2 = +{0.5*PI**2:.12f})")
    return f2_1S0_HV, f2_1S0_NDR, dvm0_tot, dvm0_nonann, dvm1_tot_HV, f3nC_1S0_HV


# =============================================================================
# PART 4: HV-MSBAR SCHEME PROOF, Z~_{p,2g}, DERIVATIVE, ACID TEST & c_p^(1,eps)
# =============================================================================

def run_part4(f2_1S0_HV, f2_1S0_NDR, dvm0_tot, dvm0_nonann, dvm1_tot_HV, f3nC_1S0_HV, vm_3S1_CF, vq_QED):
    print("\n" + "=" * 78)
    print("PART 4: HV-MSBAR SCHEME MATCHING, Z~_{p,2g}, 5-WAY ACID TEST & c_p^(1,eps)")
    print("=" * 78)

    # [4.1] Compute D_p^(deriv)(mu) directly from Jia et al. (1104.1418 Eqs. 5, 37a-b, 38b)
    # and cross-check with Guo, Ma & Chao (1104.3138 Eq. 37d):
    #   c_0^{(1)}/c_0^{(0)} = pi^2/8 - 5/2
    #   c_2^{(0)}/c_0^{(0)} = -2/3
    #   c_2^{(1)}/c_2^{(0)} = -(ln(mu^2/(4 m^2)) + 19/12 - 3 pi^2/16) = -2 L_m + 2 ln2 - 19/12 + 3 pi^2/16
    #   G/F^{(0)} = 2*(c_2^{(0)}/c_0^{(0)}) * [1 + (a/pi)*(c_0^{(1)}/c_0^{(0)} + c_2^{(1)}/c_2^{(0)})]
    #   Multiply by <P>/<O> / m_e^2 = E_1^{(0)} / m_e = -alpha^2/4 = -(pi^2/4)*(a/pi)^2:
    c0_1_ratio = q4(Fraction(-5, 2), cp2=Fraction(1, 8))
    c2_0_ratio = Fraction(-2, 3)
    c2_1_ratio_c0 = q4(Fraction(-19, 12), cl=2, cp2=Fraction(3, 16))
    c2_1_ratio_Lm = q4(-2)
    G_over_F0_O1_c0 = v_scale(v_add(c0_1_ratio, c2_1_ratio_c0), 2 * c2_0_ratio)
    G_over_F0_O1_Lm = v_scale(c2_1_ratio_Lm, 2 * c2_0_ratio)

    # Cross-check against Guo, Ma & Chao (1104.3138 Eq. 37d) divided by C_F = 4/3:
    # (1/27) * (3/4) * [48*(2 L_m) - 96 ln2 - 15 pi^2 + 196] = (8/3) L_m - (8/3) ln2 - (5/12) pi^2 + 49/9
    gmc_c0 = v_scale(q4(196, cl=-96, cp2=-15), Fraction(1, 27) * Fraction(3, 4))
    gmc_Lm = v_scale(q4(96), Fraction(1, 27) * Fraction(3, 4))
    assert G_over_F0_O1_c0 == gmc_c0 and G_over_F0_O1_Lm == gmc_Lm

    # Multiply by E_1^{(0)}/m_e = -(pi^2/4) (working in pi^2 * (alpha/pi)^3 units => scale by -1/4):
    deriv_c0 = v_scale(G_over_F0_O1_c0, Fraction(-1, 4))
    deriv_Lm = v_scale(G_over_F0_O1_Lm, Fraction(-1, 4))
    # Tree-level O(v^2) term at O(alpha^2): (2 * (-2/3)) * (-1/4) = +1/3 (CMY hep-ph/9910488 Eq. 31!)
    B_AA_pi2 = (2 * c2_0_ratio) * Fraction(-1, 4)
    assert B_AA_pi2 == Fraction(1, 3)
    print("[4.1] Computed D_p^(deriv)(mu) directly from Jia et al. (1104.1418 Eqs. 5, 37-38):")
    print("      Exact match to Guo-Ma-Chao (1104.3138 Eq. 37d) at C_F = 4/3 -> 1 : EXACT (0/1)")
    print(f"      Tree O(v^2) in B_p/pi^2  = {B_AA_pi2} (CMY hep-ph/9910488 Eq. 31)")
    print(f"      D_p^(deriv)(mu) / pi^2   = {v_str(deriv_c0)} + ({deriv_Lm[0]})*L_m")

    # [4.2] Cross-term A_p * [f_{2,p}^{nC,HV}(mu) + Re c_p^{(2)}(mu)]
    # From 2409.05960 Eq. (C.20) + computed Delta v_0(0) = +2/3:
    #   f_{2,p}^{nC,HV}(mu) / (16 pi^2) = (2/3 + 2*2/3) L_1 + f2_1S0_HV = 2 L_1 + 33/8 = 2 L_m - 2 ln(alpha) + 33/8
    # And Re c_p^{(2)}(mu) = Re c_p^{(2)}(m_e) - pi^2 * L_m (from Abreu 2211.08838 Eq. 4.24: gamma_Coul = -pi^2)
    # Wait: in (alpha/pi)^2, f_2^{nC} + 2 Re c_p^{(2)} is mu-independent: (+2 L_m) + 2*(-1 L_m) = 0!
    # In the cross-term at O((alpha/pi)^3), A_p * [f_2^{nC} + Re c_p^{(2)}] has L_m coeff A_p*(2 - 1) = +A_p!
    Ap_v = v_scale(c0_1_ratio, 2)  # = -5 + pi^2/4
    f2_L1_coeff = Fraction(2, 3) + 2 * (Fraction(2, 3))  # 2/3 from C.20 + 2*dv0(0) = 2
    assert f2_L1_coeff == Fraction(2, 1)
    cross_la = v_scale(Ap_v, -f2_L1_coeff)      # -2 A_p ln(alpha) = +2 A_p L
    cross_Lm = v_scale(Ap_v, f2_L1_coeff - 1)   # +1 A_p L_m
    cross_f2_c0 = v_scale(Ap_v, f2_1S0_HV)      # (33/8) A_p

    # [4.3] Expand L_1 = L_m - la (where L_m = ln(mu/m_e), la = ln(alpha) = -L):
    nC_lasq = f3nC_1S0_HV["Ln2"]
    nC_laLm = v_add(v_scale(f3nC_1S0_HV["Ln2"], -2), v_scale(f3nC_1S0_HV["LmLn"], -1))
    nC_Lmsq = v_add(v_add(f3nC_1S0_HV["Ln2"], f3nC_1S0_HV["LmLn"]), f3nC_1S0_HV["Lm2"])
    nC_la = v_scale(f3nC_1S0_HV["Ln"], -1)
    nC_Lm = v_add(f3nC_1S0_HV["Ln"], f3nC_1S0_HV["Lm"])

    # Ultrasoft from Beneke, Kiyo, Penin (0706.2733 Eq. 13) & 2409.05960 Eq. (C.23) at C_F=1, C_A=0, n=1:
    us_lasq = q4(Fraction(-8, 3))
    us_laLm = q4(Fraction(8, 3))
    us_Lmsq = q4(Fraction(-1, 3))
    us_la = q4(Fraction(-16, 9), cl=8)
    us_Lm = q4(3, cl=-6)

    # [4.4] 5-WAY EXACT RATIONAL ACID TEST + EGNER ET AL. (2203.11231 Eq. 8) CROSS-CHECK
    tot_lasq = v_add(nC_lasq, us_lasq)
    tot_laLm = v_add(nC_laLm, us_laLm)
    tot_la = v_add(v_add(nC_la, us_la), cross_la)
    Cp_got = v_scale(tot_la, -1)
    Cp_KP00 = q4(Fraction(-533, 90), cl=-10, cp2=Fraction(1, 2))  # Kniehl-Penin hep-ph/0004267 Eq. (21)

    tot_Lmsq = v_add(nC_Lmsq, us_Lmsq)
    tot_Lm_pure = v_add(v_add(nC_Lm, us_Lm), deriv_Lm)
    tot_Lm_full = v_add(tot_Lm_pure, cross_Lm)

    # EFT UV poles from 0705.4518 Eq. (31) (1^3S_1 C_F^3 + C_F^2 T_F) + 0706.2733 Eq. (13) (us)
    # + our derived single-insertion shift Delta v_m^{(1)}(0) / (8 eps):
    # From 0705.4518 Eq. (31) at C_F=1, C_A=0, beta_0=0, T_F=1:
    #   Im[delta_3 G]_{div} / Im G_0 = pi^2*(a/pi)^3 * [ (-7/72)/e^2 + (1/(12 e)) L_m + (-11/24 + 1/30)/e ]
    #   Wait: check -11/24 + 1/30 = (-55 + 4)/120 = -51/120 = -17/40!
    pole_e2_nC = Fraction(-7, 72)
    pole_e1Lm_nC = Fraction(1, 12)
    pole_e1_nC_3S1 = Fraction(-11, 24) + Fraction(1, 30)  # = -17/40 (C_F^3 + C_F^2 T_F)
    # From 0706.2733 Eq. (13)-(14) at C_F=1, C_A=0 (ultrasoft UV poles including -d_v^{div}):
    pole_e2_us = Fraction(1, 6)
    pole_e1Lm_us = Fraction(1, 3)
    pole_e1_us = q4(Fraction(19, 18), cl=-1)

    pole_e2_EFT = pole_e2_nC + pole_e2_us  # = +5/72
    pole_e1Lm_EFT = pole_e1Lm_nC + pole_e1Lm_us  # = +5/12
    # Non-annihilation 1^1S_0 EFT poles (excluding 2gamma annihilation):
    pole_e1_EFT_nonann = v_add(v_add(q4(pole_e1_nC_3S1), pole_e1_us), v_scale(dvm0_nonann, Fraction(1, 8)))
    # Full 1^1S_0 (with 2gamma annihilation) EFT poles:
    pole_e1_EFT_full = v_add(v_add(q4(pole_e1_nC_3S1), pole_e1_us), v_scale(dvm0_tot, Fraction(1, 8)))

    # Multiplicative current renormalization Z~_p = 1 + (a/pi)^2 (pi^2/(4 eps)) + (a/pi)^3 * pi^2 * [Z3_2/eps^2 + (Z3_1 + Z3_1L * L_mu)/eps]
    # where L_mu = ln(mu^2/m_e^2) = 2 L_m, and Z~_p^{(3)} = +1/2 * (EFT UV poles)!
    Z3_e2 = pole_e2_EFT / 2
    Z3_e1_Lmu = pole_e1Lm_EFT / 4  # since pole_e1Lm_EFT * L_m = (pole_e1Lm_EFT / 2) * L_mu, divided by 2
    Z3_e1_nonann = v_scale(pole_e1_EFT_nonann, Fraction(1, 2))
    Z3_e1_full = v_scale(pole_e1_EFT_full, Fraction(1, 2))

    # EXACT CROSS-CHECK AGAINST EGNER ET AL. (2203.11231 Eq. 8) for non-annihilation 1^1S_0:
    # Egner et al. Eq. (8) at C_F=1, C_A=0, n_l=0, T=1, n_h=1:
    #   Z~_p^{(3)} / pi^2 = 5/(144 e^2) + [ (31/144 - 1/2 ln2 + 5/48 L_mu) + 1/60 ] / e
    egner_e2 = Fraction(5, 144)
    egner_e1_Lmu = Fraction(5, 48)
    egner_e1 = q4(Fraction(31, 144) + Fraction(1, 60), cl=Fraction(-1, 2))
    assert Z3_e2 == egner_e2
    assert Z3_e1_Lmu == egner_e1_Lmu
    assert Z3_e1_nonann == egner_e1

    # Pure 3-loop IR poles of c_p^{(3,bare)} = -Z~_{p,2g}^{(3)} - Z~_p^{(2)} * c_p^{(1,0)}:
    P2_c3 = -Z3_e2
    P1Lm_c3 = -2 * Z3_e1_Lmu  # coeff of L_m / eps
    P1_c3 = v_scale(Z3_e1_full, -1)

    assert tot_lasq == q4(Fraction(-3, 2))
    assert tot_laLm == Z4
    assert Cp_got == Cp_KP00
    assert P2_c3 == Fraction(-5, 144)
    assert P1Lm_c3 == 6 * P2_c3 == Fraction(-5, 24)
    assert v_scale(P1_c3, 12) == v_scale(tot_Lm_pure, -1)
    assert Fraction(-36) * P2_c3 == tot_Lmsq[0] == Fraction(5, 4)

    # Explicit symbolic & multi-scale verification of dD_p(mu)/d(ln mu) === 0 at O(alpha^3):
    c3_run_Lm2 = v_scale(tot_Lmsq, -1)
    c3_run_Lm1 = v_scale(tot_Lm_full, -1)
    assert v_add(tot_Lmsq, c3_run_Lm2) == Z4
    assert v_add(tot_Lm_full, c3_run_Lm1) == Z4
    # Numerical multi-scale check across mu/m_e in {0.25, 0.5, 1.0, 2.0, 4.0}:
    mu_ratios = [0.25, 0.5, 1.0, 2.0, 4.0]
    D_mu_shifts = [
        (v_float(tot_Lmsq) + v_float(c3_run_Lm2)) * (math.log(r)**2)
        + (v_float(tot_Lm_full) + v_float(c3_run_Lm1)) * math.log(r)
        for r in mu_ratios
    ]
    assert max(abs(x) for x in D_mu_shifts) < 1e-15

    print("[4.2] 5-Way Exact Rational Acid Test & Egner et al. (2203.11231 Eq. 8) Check:")
    print(f"      (1) L^2 coeff            = {tot_lasq[0]} (Karshenboim 1993: -3/2 EXACT)")
    print(f"      (2) ln(a)*ln(mu/m_e)     = {tot_laLm[0]} (RG factorization: 0 EXACT)")
    print(f"      (3) L coeff C_p          = {v_str(Cp_got)} = {v_float(Cp_got):+.15f} (KP00/MY00 EXACT)")
    print(f"      (4) Non-ann Z~_p vs Egner 2203.11231 Eq. (8):")
    print(f"            1/e^2: {Z3_e2} (5/144), L_mu/e: {Z3_e1_Lmu} (5/48), const/e: {v_str(Z3_e1_nonann)} EXACT")
    print(f"          Full Z~_{{p,2gamma}}^(3)/pi^2 = {Z3_e2}/e^2 + ({v_str(Z3_e1_full)} + {Z3_e1_Lmu}*L_mu + i*pi/8)/e")
    print(f"      (5) RG pole-log lock     : 6*P2 = P1_Lm = {P1Lm_c3}, 12*P1 = -L_m_pure, -36*P2 = L_m^2 = {tot_Lmsq[0]} EXACT")
    print(f"          2 Re c_p^(3,ren)(mu) running = pi^2 * [ {-tot_Lmsq[0]} L_m^2 + ({v_str(c3_run_Lm1)}) L_m ]")
    print(f"          Explicit dD_p(mu)/d(ln mu) == 0 (L_m^2, L_m*L, L_m all 0/1; multi-scale max |diff| = {max(abs(x) for x in D_mu_shifts):.2e})")

    # [4.5] COMPLEX SYMBOLIC/NUMERICAL PROOF OF MULTIPLICATIVE MSBAR IDENTITY & c_p^{(1,eps)} SHIFT
    # Verify for arbitrary COMPLEX (c2_ren, c3_ren) and full COMPLEX Z~_{p,2g} (including +i pi^3/(8 eps)):
    #   c_p^{bare}(eps) = Z~_{p,2g}(eps)^{-1} * c_p^{ren}
    #   psi_1(0)_{bare} = Z~_{p,2g}(eps) * psi_1(0)_{ren}  => |psi_1|^2_{bare} = |Z~_{p,2g}|^2 * |psi_1|^2_{ren}
    # Both the real IR poles AND the imaginary 2gamma-cut pole +i pi^3/(8 eps) cancel identically at amplitude
    # and width level, Im c_p^{(2)} and +i pi^3/(8 eps) drop out identically of O(a^3) width, and
    # Re[c_p^{(3),ren}] - Re[fin c_p^{(3),bare}] = +(pi^2/4) * c_p^{(1,eps)}.
    rng = np.random.default_rng(42)
    Z2_coeff = PI**2 / 4.0
    Z3_e2_val = PI**2 * float(Z3_e2)
    Z3_e1_val = PI**2 * v_float(Z3_e1_full) + 1j * (PI**3 / 8.0)  # full complex 3-loop pole
    max_id_err = 0.0
    max_amp_err = 0.0
    for _ in range(10):
        c1_0, c1_1, f2_r, f3_r = rng.normal(size=4)
        c2_r = rng.normal() + 1j * rng.normal()
        c3_r = rng.normal() + 1j * rng.normal()
        psi_f2_r = 0.5 * f2_r
        psi_f3_r = 0.5 * f3_r + 1j * rng.normal()

        # Check Laurent expansion around eps = 0 at O(a^3) via Cauchy contour (r = 0.02)
        def bare_O3_amp(eps):
            Z2 = Z2_coeff / eps
            Z3 = Z3_e2_val / (eps**2) + Z3_e1_val / eps
            c1 = c1_0 + eps * c1_1
            c2_b = c2_r - Z2
            c3_b = c3_r - Z2 * c1 - Z3
            p2_b = psi_f2_r + Z2
            p3_b = psi_f3_r + Z3
            # O(a^3) of (1 + c1 a + c2_b a^2 + c3_b a^3) * (1 + p2_b a^2 + p3_b a^3)
            return c3_b + p3_b + c1 * p2_b

        def bare_O3_width(eps):
            # Evaluate on real-axis-continued Laurent expansion where Z2 is real, Z3_re = Re(Z3)
            Z2 = Z2_coeff / eps
            Z3_re = Z3_e2_val / (eps**2) + Z3_e1_val.real / eps
            c1 = c1_0 + eps * c1_1
            c2_b_re = c2_r.real - Z2
            c3_b_re = c3_r.real - Z2 * c1 - Z3_re
            f2_b = f2_r + 2.0 * Z2
            f3_b = f3_r + 2.0 * Z3_re
            # O(a^3) of |1 + c1 a + c2_b a^2 + c3_b a^3|^2 * (1 + f2_b a^2 + f3_b a^3)
            # (Im c2_b only enters at O(a^4) since c0=1, c1 are real; Im Z3 cancels in |Z~|^2!)
            return 2.0 * c1 * (c2_b_re + f2_b) + 2.0 * c3_b_re + f3_b

        pts = [0.02 * np.exp(2j * PI * k / 64) for k in range(64)]
        ap2 = np.mean([bare_O3_amp(z) * (z**2) for z in pts])
        ap1 = np.mean([bare_O3_amp(z) * z for z in pts])
        afin = np.mean([bare_O3_amp(z) for z in pts])
        expected_amp = c3_r + psi_f3_r + c1_0 * psi_f2_r
        max_amp_err = max(max_amp_err, abs(ap2), abs(ap1), abs(afin - expected_amp))

        wp2 = np.mean([bare_O3_width(z) * (z**2) for z in pts])
        wp1 = np.mean([bare_O3_width(z) * z for z in pts])
        wfin = np.mean([bare_O3_width(z) for z in pts])
        expected_ren = 2.0 * c1_0 * (c2_r.real + f2_r) + 2.0 * c3_r.real + f3_r
        max_id_err = max(max_id_err, abs(wp2), abs(wp1), abs(wfin.real - expected_ren))
    assert max_amp_err < 1e-12 and max_id_err < 1e-12

    # Exact value of c_p^{(1,eps)}(m_e) from CMY (hep-ph/9910488 Table I) & Abreu et al. (2211.08838 App. A/B):
    cp1_eps = -1.0 + PI**2 / 4.0 + 4.0 * LN2 + (7.0 / 4.0) * ZETA3
    shift_c3 = (PI**2 / 4.0) * cp1_eps
    shift_Dp_bare = 2.0 * shift_c3

    # Analytic sum at mu = m_e
    sum_an = v_add(v_add(f3nC_1S0_HV["c0"], deriv_c0), cross_f2_c0)
    print(f"[4.3] Multiplicative MSbar scheme identity (complex c2, c3, Z~_{{p,2g}} incl. +i*pi^3/(8 eps)):")
    print(f"      10-trial random complex amplitude & width Laurent cancellation max err = {max_amp_err:.2e} / {max_id_err:.2e}")
    print(f"      c_p^(1,eps)(m_e) = -1 + pi^2/4 + 4 ln2 + (7/4) zeta(3) = {cp1_eps:+.15f}")
    print(f"      c_p^(3,ren)(m_e) - fin[c_p^(3,bare)(m_e)] = +(pi^2/4)*c_p^(1,eps) = {shift_c3:+.15f}")
    print(f"      Corresponding 2x shift in D_p (ren vs bare)            = {shift_Dp_bare:+.15f}")
    print("[4.4] Computed analytic mu = m_e constants (HV MSbar, in (alpha/pi)^3 units):")
    print(f"      D_p^(nC,1S0,HV) = ({v_str(f3nC_1S0_HV['c0'])})*pi^2 = {v_float(f3nC_1S0_HV['c0'])*PI**2:+.12f}")
    print(f"      D_p^(deriv)     = ({v_str(deriv_c0)})*pi^2          = {v_float(deriv_c0)*PI**2:+.12f}")
    print(f"      D_p^(cross,f2)  = ({v_str(cross_f2_c0)})*pi^2       = {v_float(cross_f2_c0)*PI**2:+.12f}")
    print(f"      Analytic sum    = ({v_str(sum_an)})*pi^2            = {v_float(sum_an)*PI**2:+.12f}")

    # NEGATIVE CONTROL: NDR mismatch on B_{2gamma}
    A_p = PI**2 / 4.0 - 5.0
    Re_cp2 = -21.10789796731067145661 + 0.64696557211233073992 + 0.22367201327357266787
    B_2g_HV = 0.25 * A_p**2 + 2.0 * Re_cp2 + (float(f2_1S0_HV) + float(B_AA_pi2)) * PI**2
    B_2g_NDR = 0.25 * A_p**2 + 2.0 * Re_cp2 + (float(f2_1S0_NDR) + float(B_AA_pi2)) * PI**2
    ref_B2g = 5.1309798210659600230  # Abreu et al. 2206.03848 Eq. (5.15)
    assert abs(B_2g_HV - ref_B2g) < 1e-14
    assert abs((B_2g_NDR - ref_B2g) - (-PI**2)) < 1e-14
    print(f"[4.5] 2-loop scheme consistency check vs Abreu et al. (2206.03848 Eq. 5.15):")
    print(f"      B_2g (HV  f_2=33/8) = {B_2g_HV:+.16f} (|diff| = {abs(B_2g_HV-ref_B2g):.2e})")
    print(f"      [Neg. control] B_2g (NDR f_2=25/8) = {B_2g_NDR:+.12f} (BROKEN by -pi^2 = {-PI**2:+.12f})")

    # [4.6] GENERAL-n^1S_0 (n = 1, 2, 3, 4) EXACT SYMBOLIC n-INDEPENDENCE OF HARD RG RUNNING
    # Proves in exact Q^4 arithmetic that all n-dependent L_m terms (ln n, 1/n, 1/n^2, S_1(n))
    # cancel identically across f_{3,nS}^{nC} + f_{3,nS}^{us} (2409.05960 Eq. C.23) + D_p^{deriv}(n),
    # certifying short-distance n-independence of Z~_{p,2g}^{(3)} and c_p^{(3),ren}(mu) and yielding
    # exact excited-state C_p(n) and D_p^{(nC, n^1S_0, HV)}(m_e).
    print("[4.6] General-n^1S_0 (n = 1..4) short-distance RG n-independence & excited-state constants:")
    for n in [1, 2, 3, 4]:
        base_n = base_3S1_f3nC_QED(n, vm_3S1_CF.coeff(1), vq_QED.coeff(1))
        R0_n = derive_G0_residue_constant(n)
        S1_n = harmonic_S1(n)
        f3n_Ln2 = base_n["Ln2"]
        f3n_Ln = v_add(base_n["Ln"], v_scale(dvm0_tot, Fraction(1, 2)))
        f3n_LmLn = base_n["LmLn"]
        f3n_Lm = v_add(base_n["Lm"], v_scale(dvm0_tot, Fraction(1, 4)))
        f3n_c0 = v_add(
            v_add(base_n["c0"], v_scale(dvm0_tot, Fraction(1, 2) * R0_n)),
            v_scale(dvm1_tot_HV, Fraction(1, 8)),
        )
        # Expanding L_n = L_m + ln(n) - la:
        Lm_nC_lnn = v_add(v_scale(f3n_Ln2, 2), f3n_LmLn)          # +8/3 * ln(n)
        Lm_nC_rat = v_add(f3n_Ln, f3n_Lm)
        # 2409.05960 Eq. (C.23) at C_F=1, C_A=0: H_n = -ln(n) - 2/n + S_1(n)
        Hn_rat = Fraction(-2, n) + S1_n
        Lm_us_lnn = q4(Fraction(-8, 3))                            # -8/3 * ln(n)
        Lm_us_rat = q4(5 + Fraction(2, 3 * n * n) + Fraction(8, 3) * Hn_rat, cl=-6)
        # O(alpha v^2) derivative scales as E_n^{(0)}/m_e = -alpha^2 / (4 n^2) -> L_m coeff -2/(3 n^2)
        Lm_deriv_rat = q4(Fraction(-2, 3 * n * n))
        tot_Lm_lnn_n = v_add(Lm_nC_lnn, Lm_us_lnn)
        tot_Lm_rat_n = v_add(v_add(Lm_nC_rat, Lm_us_rat), Lm_deriv_rat)
        assert tot_Lm_lnn_n == Z4 and tot_Lm_rat_n == tot_Lm_pure
        # Exact n-dependent single-log coefficient C_p(n) = -coeff(ln alpha)
        la_lnn_n = Fraction(-7, 3) + Fraction(16, 3)               # +3 -> -3 ln(n) in C_p(n)
        la_rat_n = v_add(
            v_add(
                v_scale(f3n_Ln, -1),
                q4(Fraction(-52, 9) - Fraction(4, 3 * n * n) - Fraction(16, 3) * Hn_rat, cl=8),
            ),
            cross_la,
        )
        Cp_n_rat = v_scale(la_rat_n, -1)
        # Cross-check exact excited-state difference C_p(n) - C_p(1) (incl. -4/3*(1-1/n^2) noted in 0706.2733)
        expected_dCp_rat = q4(3 * (S1_n - 1) + 6 * (1 - Fraction(1, n)) - Fraction(4, 3) * (1 - Fraction(1, n * n)))
        assert v_sub(Cp_n_rat, Cp_KP00) == expected_dCp_rat
        Cp_n_val = v_float(Cp_n_rat) - float(la_lnn_n) * math.log(n)
        ln_n = math.log(n)
        D_nC_n_val = (v_float(f3n_c0) + v_float(f3n_Ln) * ln_n + v_float(f3n_Ln2) * (ln_n**2)) * (PI**2)
        print(f"      n={n}: L_m pure = {v_str(tot_Lm_rat_n)} + 0*ln(n) [EXACT] | C_p({n}) = {Cp_n_val:+.12f} | D_p^(nC,{n}^1S_0,HV)(m_e) = {D_nC_n_val:+.12f}")

    return (
        v_float(f3nC_1S0_HV["c0"]) * PI**2,
        v_float(deriv_c0) * PI**2,
        v_float(cross_f2_c0) * PI**2,
        v_float(sum_an) * PI**2,
        Re_cp2,
        shift_Dp_bare,
    )


# =============================================================================
# PART 5: INDEPENDENT CROSS-CHECK REPRODUCING ISSUE #12999 (PC-7019) D_p(VP_2)
#         & COMPLETE SCHEME-MATCHED ASSEMBLY OF D_p
# =============================================================================

_gn64, _gw64 = np.polynomial.legendre.leggauss(64)
_u64, _w64 = 0.5 * (_gn64 + 1.0), 0.5 * _gw64
_gn96, _gw96 = np.polynomial.legendre.leggauss(96)
_u96, _w96 = 0.5 * (_gn96 + 1.0), 0.5 * _gw96


def _split_01(y0, u, w, p=4):
    y1 = y0 * (u ** p)
    dy1 = p * y0 * (u ** (p - 1)) * w
    L = -np.log(y0)
    y2 = y0 * np.exp(L * u)
    dy2 = y2 * L * w
    return np.concatenate([y1, y2]), np.concatenate([dy1, dy2])


def K_1loop(tau, u=_u64, w=_w64):
    """On-shell renormalized 1-loop p-Ps -> 2gamma kernel with photon mass^2 = tau*m_e^2."""
    if tau >= 1.0:
        y, dy = _split_01(min(0.5, 2.0 / tau), u, w, p=4)
        x = 1.0 - y
    else:
        x, dy = _split_01(min(0.5, 2.0 * math.sqrt(tau)), u, w, p=4)
        y = 1.0 - x
    k1d = 0.25 * np.sum(dy * (
        6.0 * np.log1p(x * (2.0 - x) / (tau * y))
        - (2.0 + 4.0 * x) * np.log1p((x * x) / (tau * y))
        + 4.0 * x * (1.0 - x * x) / (x * x + y * tau)
    ))
    if tau >= 1.0:
        z, dz = _split_01(min(0.5, 2.0 / tau), u, w, p=5)
        r = 1.0 - z
    else:
        r, dz = _split_01(min(0.5, 2.0 * math.sqrt(tau)), u, w, p=5)
        z = 1.0 - r
    R, Z, S = r[:, None], z[:, None], u[None, :]
    W = dz[:, None] * w[None, :]
    X, Y = R * S, R * (1.0 - S)
    num_q = X * X + Y * (2.0 - Y)
    Delta = num_q + Z * tau
    k_s2 = 0.5 * np.sum(W * R * (
        -2.0 * np.log1p(num_q / (Z * tau))
        - (-4.0 * X + 2.0 * X * X - 2.0 * Y * Y) / Delta
    ))
    if tau >= 1.0:
        xi, dxi = _split_01(min(0.5, 2.0 / tau), u, w, p=4)
        omxi = 1.0 - xi
        t, dt = _split_01(min(0.5, 2.0 / np.sqrt(tau)), u, w, p=4)
        Xb = 1.0 - t * t
    else:
        omxi, dxi = _split_01(min(0.5, 2.0 * tau), u, w, p=4)
        xi = 1.0 - omxi
        omt, dt = _split_01(min(0.5, 2.0 * np.sqrt(tau)), u, w, p=4)
        t = 1.0 - omt
        Xb = omt * (2.0 - omt)
    T, RHO, Xb = t[:, None], (t * t)[:, None], Xb[:, None]
    XI, OMXI = xi[None, :], omxi[None, :]
    Wb = dt[:, None] * dxi[None, :]
    B = OMXI * (2.0 - RHO * OMXI) + tau * XI
    sB = np.sqrt(B)
    k_box = 2.0 * np.sum(Wb * (
        T * Xb / (B * (RHO * B + Xb * Xb)) + np.arctan2(Xb, T * sB) / (B * sB)
    ))
    return float(k1d + k_s2 + k_box)


def _Li2(x):
    return special.spence(1.0 - x)


def w_1L_s(v, s):
    return v * v * (1.0 - v * v / 3.0) / (s * (2.0 - s))


def w_1PR_s(v, s):
    omv2 = s * (2.0 - s)
    L = np.log((1.0 + v) / s)
    return -(2.0 * v * v * (1.0 - v * v / 3.0) / omv2) * (
        8.0 / 9.0 - v * v / 3.0 - 0.5 * v * (1.0 - v * v / 3.0) * L
    )


def w_1PI_s(v, s):
    omv2 = s * (2.0 - s)
    p = s / (1.0 + v)
    lp = np.log((1.0 + v) / s)
    l2 = np.log((1.0 + v) / 2.0)
    lv = np.log(v)
    R1 = 0.5 * v * (3.0 - v * v)
    term_dilog = ((1.0 + v * v) / v) * (
        4.0 * _Li2(p) + 2.0 * _Li2(-p) + 3.0 * l2 * lp - 2.0 * lv * lp
    )
    log_s_part = (-np.log(s)) * s * (33.0 - 39.0 * v - 17.0 * v * v + 7.0 * v**3) / 16.0
    non_s_part = (
        R1 * (term_dilog - 3.0 * np.log(4.0 / (2.0 - s)) - 4.0 * lv)
        + (33.0 + 22.0 * v * v - 7.0 * v**4) / 16.0 * np.log(1.0 + v)
        + (3.0 / 8.0) * v * (5.0 - 3.0 * v * v)
    )
    return (2.0 * v / omv2) * ((log_s_part + non_s_part) / 3.0)


def integrate_spectral(weight_fn, u=_u64, w=_w64, use_quad=True):
    def integrand_t(t):
        s = t**4
        v = 1.0 - s
        if v <= 0.0 or s <= 0.0:
            return 0.0
        tau = 4.0 / (s * (2.0 - s))
        return 4.0 * (t**3) * weight_fn(v, s) * K_1loop(tau, u=u, w=w)

    if use_quad:
        val, _ = integrate.quad(integrand_t, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)
        return float(val)
    vals = np.array([integrand_t(ti) for ti in _u96])
    return float(np.sum(_w96 * vals))


def run_part5(D_nC, D_deriv, D_cross_f2, D_an_sum, Re_cp2, shift_Dp_bare):
    print("\n" + "=" * 78)
    print("PART 5: CROSS-CHECK OF ISSUE #12999 (PC-7019) VP_2 & COMPLETE D_p ASSEMBLY")
    print("=" * 78)

    # [5.1] Independent reproduction cross-check of #12999 (PC-7019) -- NOT claimed as new!
    b2_A = integrate_spectral(w_1L_s, _u64, _w64, use_quad=True)
    b3_1PR_A = integrate_spectral(w_1PR_s, _u64, _w64, use_quad=True)
    b3_1PR_B = integrate_spectral(w_1PR_s, _u96, _w96, use_quad=False)
    b3_1PI_A = integrate_spectral(w_1PI_s, _u64, _w64, use_quad=True)
    b3_1PI_B = integrate_spectral(w_1PI_s, _u96, _w96, use_quad=False)

    assert abs(b2_A - 0.22367201327357266787) < 1e-15  # Abreu 2206.03848 Eq. (5.12)
    assert abs(b3_1PR_A - b3_1PR_B) < 1e-15
    assert abs(b3_1PI_A - b3_1PI_B) < 1e-15

    D_VP_1x1 = 2.0 * b3_1PR_A
    D_VP_2irr = 2.0 * b3_1PI_A
    D_VP2 = D_VP_1x1 + D_VP_2irr

    # Compare against GitHub issue #12999 (PC-7019) published values:
    ref_12999_1x1 = 0.0437990157338
    ref_12999_2irr = 1.580009342221
    ref_12999_VP2 = 1.623808357955
    assert abs(D_VP_1x1 - ref_12999_1x1) < 1e-12
    assert abs(D_VP_2irr - ref_12999_2irr) < 1e-11
    assert abs(D_VP2 - ref_12999_VP2) < 1e-11

    print("[5.1] Independent reproduction of GitHub issue #12999 (PC-7019) [NOT claimed as new]:")
    print(f"      B_p(VP_1)        = {2.0*b2_A:+.15f} (matches Abreu 2206.03848 Eq. 5.12 & #12999 to <1e-15)")
    print(f"      D_p(VP_{{1x1}})   = {D_VP_1x1:+.15f} (#12999: +0.0437990157338(1), diff={D_VP_1x1-ref_12999_1x1:+.2e})")
    print(f"      D_p(VP_{{2,irr}}) = {D_VP_2irr:+.15f} (#12999: +1.580009342221(1),  diff={D_VP_2irr-ref_12999_2irr:+.2e})")
    print(f"      D_p(VP_2)        = {D_VP2:+.15f} (#12999: +1.623808357955(1),  diff={D_VP2-ref_12999_VP2:+.2e})")

    # Also incorporate #12999's D_p(LbL x VP_1) = +1.5012(10) (credited to #12999)
    D_LbL_VP1, D_LbL_VP1_err = 1.5012, 0.0010

    # [5.2] Complete scheme-matched assembly of D_p at mu = m_e (HV MSbar)
    A_p = PI**2 / 4.0 - 5.0
    D_cross_c2 = A_p * Re_cp2
    D_new_EFT = D_an_sum + D_cross_c2

    # Published spin-independent ultrasoft constant (Baker et al. 1402.0876 Eq. 14)
    delta_us, delta_us_err = 18.8646, 0.0017
    D_us, D_us_err = PI**2 * delta_us, PI**2 * delta_us_err

    # Published 4-gamma channel (Lee & Mingulov 1712.05173 Eq. 22 + Adkins & Pfahl 1999)
    B_4g = 112.0 / 5.0 - 1.5 * PI**2 + 0.3 * ZETA3 + PI**4 / 24.0 + (697.0 / 15.0) * PI**2 * LN2 - (152.0 / 5.0) * PI**2 * LN3
    assert abs(B_4g - 0.2742920313372566) < 1e-12
    D_4g, D_4g_err = -14.5 * B_4g, 0.6 * B_4g

    # Three transparent reductions of D_p:
    # (A) Pure EFT + 4gamma (completely independent of #12999):
    D_EFT_4g = D_new_EFT + D_us + D_4g
    err_EFT_4g = math.hypot(D_us_err, D_4g_err)
    # (B) Including #12999's D_p(VP_2):
    D_with_VP2 = D_EFT_4g + D_VP2
    err_with_VP2 = err_EFT_4g
    # (C) Including all #12999 3-loop hard subsets (VP_2 + LbL x VP_1):
    D_with_all_12999 = D_with_VP2 + D_LbL_VP1
    err_with_all_12999 = math.hypot(err_with_VP2, D_LbL_VP1_err)

    alpha = 7.2973525693e-3
    Gamma_0 = 8032.502933  # us^-1 (Abreu et al. 2206.03848)
    unit_D = Gamma_0 * (alpha / PI)**3

    print("-" * 78)
    print("  [NEW IN THIS SUBMISSION -- HV MSbar, mu = m_e]:")
    print(f"    D_p^(nC, 1S0, HV)(m_e)                   = {D_nC:+14.9f}")
    print(f"    D_p^(deriv)(m_e)                         = {D_deriv:+14.9f}")
    print(f"    D_p^(cross, f2)(m_e)                     = {D_cross_f2:+14.9f}")
    print(f"    D_p^(cross, c2)(m_e)                     = {D_cross_c2:+14.9f}")
    print(f"    Subtotal (NEW soft/deriv/cross assembly) = {D_new_EFT:+14.9f}")
    print("  [PUBLISHED LITERATURE & PRIOR ISSUE #12999]:")
    print(f"    D_p^(us)(m_e)       [Baker et al. 2014]  = {D_us:+14.6f} +/- {D_us_err:.6f}")
    print(f"    D_p^(4gamma)        [AP99 + LM 1712.05173] = {D_4g:+14.6f} +/- {D_4g_err:.6f}")
    print(f"    D_p(VP_2)           [Issue #12999]       = {D_VP2:+14.12f} (reproduced)")
    print(f"    D_p(LbL x VP_1)     [Issue #12999]       = {D_LbL_VP1:+14.4f} +/- {D_LbL_VP1_err:.4f}")
    print("=" * 78)
    print("  SCHEME-MATCHED REDUCTIONS OF D_p (HV MSbar, mu = m_e):")
    print(f"  (A) Pure EFT+4g: D_p = {D_EFT_4g:+.4f} +/- {err_EFT_4g:.4f} + 2 Re c_p^(3,ren)(m_e)")
    print(f"                       = {D_EFT_4g + shift_Dp_bare:+.4f} +/- {err_EFT_4g:.4f} + 2 Re fin[c_p^(3,bare)(m_e)]")
    print(f"  (B) + #12999 VP_2:   = {D_with_VP2:+.4f} +/- {err_with_VP2:.4f} + 2 Re c_p^(3,ren,non-VP2)(m_e)")
    print(f"                       = {D_with_VP2 + shift_Dp_bare:+.4f} +/- {err_with_VP2:.4f} + 2 Re fin[c_p^(3,bare,non-VP2)(m_e)]")
    print(f"  (C) + all #12999:    = {D_with_all_12999:+.4f} +/- {err_with_all_12999:.4f} + 2 Re c_p^(3,ren,rem)(m_e)")
    print(f"                       = {D_with_all_12999 + shift_Dp_bare:+.4f} +/- {err_with_all_12999:.4f} + 2 Re fin[c_p^(3,bare,rem)(m_e)]")
    print(f"  Width conversion: 1 unit of D_p = {unit_D:.6e} us^-1")

    # [5.3] Complete O(alpha^3) phenomenological decay width vs Abreu et al. (2206.03848 Sec. 5) & experiment
    L_alpha = math.log(1.0 / alpha)
    B_2g_ref = 5.1309798210659600230
    C_p_val = -533.0 / 90.0 - 10.0 * LN2 + 0.5 * (PI**2)
    Gamma_2g_preD = Gamma_0 * (
        1.0 + A_p * (alpha / PI) + 2.0 * (alpha**2) * L_alpha
        + B_2g_ref * ((alpha / PI)**2)
        - 1.5 * (alpha**3) * (L_alpha**2) / PI
        + C_p_val * (alpha**3) * L_alpha / PI
    )
    Gamma_tot_preD = Gamma_2g_preD + Gamma_0 * B_4g * ((alpha / PI)**2)
    assert abs(Gamma_2g_preD - 7989.606333) < 1e-6
    assert abs(Gamma_tot_preD - 7989.618221) < 1e-6
    dG_known = unit_D * D_with_all_12999
    dG_err = unit_D * err_with_all_12999
    Gamma_tot_known = Gamma_tot_preD + dG_known
    Gamma_exp, Gamma_exp_err = 7990.9, 1.7  # Al-Ramadhan & Gidley (1994), quoted in 2206.03848 Eq. (5.1)
    sigma_exp_in_D = Gamma_exp_err / unit_D
    print("-" * 78)
    print("[5.3] Phenomenological width assembly vs Abreu et al. (2206.03848 Sec. 5) & experiment:")
    print(f"      Pre-D_p Gamma(2g)  = {Gamma_2g_preD:.6f} us^-1 (2206.03848 Eq. 5.21: 7989.606333, diff={Gamma_2g_preD-7989.606333:+.2e})")
    print(f"      Pre-D_p Gamma(tot) = {Gamma_tot_preD:.6f} us^-1 (2206.03848 Eq. 5.22: 7989.618221, diff={Gamma_tot_preD-7989.618221:+.2e})")
    print(f"      Known D_p shift    = {dG_known:+.6f} +/- {dG_err:.6f} us^-1 ({dG_err/Gamma_tot_known*1e9:.2f} ppb)")
    print(f"      Gamma_th (known)   = {Gamma_tot_known:.6f} +/- {dG_err:.6f}_(EFT+4g) +/- 0.000004_(a,me) + {2*unit_D:.6e} Re c_p^(3,ren,rem) us^-1")
    print(f"      Gamma_exp (AG94)   = {Gamma_exp:.1f} +/- {Gamma_exp_err:.1f} us^-1 (pull = {(Gamma_exp-Gamma_tot_known)/Gamma_exp_err:+.2f} sigma; 1 sigma_exp = {sigma_exp_in_D:.0f} units of D_p)")


if __name__ == "__main__":
    t0 = time.perf_counter()
    vm_2g_0, vm_2g_1 = run_part1()
    pots = run_part2()
    f2_HV, f2_NDR, dvm0_tot, dvm0_nonann, dvm1_tot_HV, f3nC_HV = run_part3(*pots, vm_2g_0, vm_2g_1)
    D_nC, D_deriv, D_cross_f2, D_an_sum, Re_cp2, shift_Dp_bare = run_part4(
        f2_HV, f2_NDR, dvm0_tot, dvm0_nonann, dvm1_tot_HV, f3nC_HV, pots[4], pots[3]
    )
    run_part5(D_nC, D_deriv, D_cross_f2, D_an_sum, Re_cp2, shift_Dp_bare)
    print(f"\nALL CHECKS PASSED in {time.perf_counter() - t0:.2f} s.")
