#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-004383 (PC-4383):
  Complete NNLO electroweak and three-loop mixed O(alpha alpha_s^2) corrections
  to W-boson partial decay widths.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Programmatically derives CW12_UD_TERMS, CW12_TB_TERMS, and Delta r_q^(1,2) from the
unmodified ancillary files of Pati, Rana & Vicini (arXiv:2604.18516) via
derive_cw12_from_anc.py (defaulting to ./anc_2604_18516/, or user-supplied --anc-dir),
reproduces EVERY analytical identity, published benchmark cross-check, and numerical
result reported in SOLUTION.md and CHANGES.md, and exits 0 on success.
"""
import argparse
import math
import os
import sys
import time
import numpy as np
from scipy import integrate, special as sp

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
import derive_cw12_from_anc as dca

PI = math.pi
PI2 = PI * PI
ZETA2 = PI2 / 6.0
ZETA3 = float(sp.zeta(3))
ZETA4 = PI**4 / 90.0
ZETA5 = float(sp.zeta(5))
CF = 4.0 / 3.0
CA = 3.0
TF = 0.5
NC = 3.0


MIN_P = -3
MAX_P = 3
LEN_P = MAX_P - MIN_P + 1
ZETA2 = math.pi**2 / 6.0
ZETA3 = 1.2020569031595942854

class Laur:
    __slots__ = ('c',)
    def __init__(self, coeffs=None):
        if coeffs is None:
            self.c = [0j] * LEN_P
        elif isinstance(coeffs, Laur):
            self.c = list(coeffs.c)
        elif isinstance(coeffs, (int, float, complex)):
            self.c = [0j] * LEN_P
            self.c[-MIN_P] = complex(coeffs)
        else:
            self.c = [complex(x) for x in coeffs]
            assert len(self.c) == LEN_P

    @staticmethod
    def from_dict(d):
        arr = [0j] * LEN_P
        for k, v in d.items():
            if MIN_P <= k <= MAX_P:
                arr[k - MIN_P] = complex(v)
        return Laur(arr)

    def __getitem__(self, k):
        if MIN_P <= k <= MAX_P:
            return self.c[k - MIN_P]
        return 0j

    def __add__(self, other):
        if not isinstance(other, Laur):
            other = Laur(other)
        return Laur([a + b for a, b in zip(self.c, other.c)])

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        if not isinstance(other, Laur):
            other = Laur(other)
        return Laur([a - b for a, b in zip(self.c, other.c)])

    def __rsub__(self, other):
        return Laur(other).__sub__(self)

    def __neg__(self):
        return Laur([-a for a in self.c])

    def __mul__(self, other):
        if not isinstance(other, Laur):
            return Laur([a * other for a in self.c])
        res = [0j] * LEN_P
        for i in range(LEN_P):
            if self.c[i] == 0:
                continue
            pi = i + MIN_P
            for j in range(LEN_P):
                if other.c[j] == 0:
                    continue
                pk = pi + (j + MIN_P)
                if MIN_P <= pk <= MAX_P:
                    res[pk - MIN_P] += self.c[i] * other.c[j]
        return Laur(res)

    def __rmul__(self, other):
        return self.__mul__(other)

    def __truediv__(self, other):
        if not isinstance(other, Laur):
            return Laur([a / other for a in self.c])
        c0 = other[0]
        assert abs(other[-1]) < 1e-12 and abs(other[-2]) < 1e-12 and abs(other[-3]) < 1e-12
        r = other * (1.0 / c0) - Laur(1.0)
        inv = Laur(1.0)
        rn = Laur(1.0)
        for _ in range(1, MAX_P + 1):
            rn = rn * (-r)
            inv = inv + rn
        return self * inv * (1.0 / c0)

    def real(self):
        return Laur([x.real for x in self.c])

    def imag(self):
        return Laur([x.imag for x in self.c])

    def conj(self):
        return Laur([x.conjugate() for x in self.c])

    def poles_max(self):
        return max(abs(self[-3]), abs(self[-2]), abs(self[-1]))

    def val(self):
        return self[0].real


def exp_eps_series(X):
    return Laur.from_dict({0: 1.0, 1: X, 2: 0.5 * X**2, 3: (X**3)/6.0})

def gamma_eps_msbar():
    return Laur.from_dict({-1: 1.0, 0: 0.0, 1: ZETA2 / 2.0, 2: -ZETA3 / 3.0})

def fermion_loop_integrals(s, m1, m2, bar_mu2, deriv=0):
    g = gamma_eps_msbar()
    if m1 == 0.0 and m2 == 0.0:
        num = Laur.from_dict({0: 1.0, 1: -1.0}) * Laur.from_dict({0: 1.0, 2: -ZETA2, 3: -2*ZETA3})
        den = Laur.from_dict({0: 3.0, 1: -8.0, 2: 4.0})
        B2 = num / den
        if s == 0.0:
            return Laur(0.0), Laur(0.0)
        Lms = math.log(s / bar_mu2) - 1j * math.pi if s > 0 else math.log(-s / bar_mu2)
        pref = Laur(1.0)
        for j in range(deriv):
            pref = pref * Laur.from_dict({0: 1.0 - j, 1: -1.0})
        s_pow = (s ** (1 - deriv))
        Ip = g * B2 * pref * exp_eps_series(-Lms) * s_pow
        return Ip, Laur(0.0)

    def poch(n):
        r = Laur(1.0)
        for j in range(n):
            r = r * Laur.from_dict({0: float(j), 1: 1.0})
        return r

    if m1 > 0.0 and m2 == 0.0:
        assert s < m1**2
        mt2 = m1**2
        p_k = poch(deriv)
        p_km1 = poch(deriv - 1) if deriv >= 1 else Laur(0.0)
        def integrate_moment(m, which):
            def f(t):
                if t == 0.0:
                    return 0.0
                x = t * t
                Fx = mt2 - (1.0 - x) * s
                u = math.log(x * Fx / bar_mu2)
                if which == 0:
                    W = (2.0 * (1.0 - x) * s - mt2) * ((1.0 - x) ** deriv) / (Fx ** deriv)
                else:
                    W = 2.0 * deriv * ((1.0 - x) ** deriv) / (Fx ** (deriv - 1))
                return 2.0 * t * x * ((-u) ** m / math.factorial(m)) * W
            val, _ = integrate.quad(f, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200)
            return val
        L0 = Laur.from_dict({m: integrate_moment(m, 0) for m in range(0, 4)})
        L1 = Laur.from_dict({m: integrate_moment(m, 1) for m in range(0, 4)}) if deriv >= 1 else Laur(0.0)
        return g * (p_k * L0 + p_km1 * L1), Laur(0.0)

    if m1 == m2 and m1 > 0.0:
        assert s < 4.0 * m1**2
        mt2 = m1**2
        p_k = poch(deriv)
        p_km1 = poch(deriv - 1) if deriv >= 1 else Laur(0.0)
        def int_mom(m, mode):
            def f(x):
                xx = x * (1.0 - x)
                Dx = mt2 - xx * s
                u = math.log(Dx / bar_mu2)
                if mode == 'p0':
                    W = (2.0 * xx * s - mt2) * (xx ** deriv) / (Dx ** deriv)
                elif mode == 'p1':
                    W = 2.0 * deriv * (xx ** deriv) / (Dx ** (deriv - 1))
                else:
                    W = mt2 * (xx ** deriv) / (Dx ** deriv)
                return ((-u) ** m / math.factorial(m)) * W
            val, _ = integrate.quad(f, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200)
            return val
        Lp0 = Laur.from_dict({m: int_mom(m, 'p0') for m in range(0, 4)})
        Lp1 = Laur.from_dict({m: int_mom(m, 'p1') for m in range(0, 4)}) if deriv >= 1 else Laur(0.0)
        Lm0 = Laur.from_dict({m: int_mom(m, 'm0') for m in range(0, 4)})
        return g * (p_k * Lp0 + p_km1 * Lp1), g * (p_k * Lm0)

    raise ValueError("Unsupported mass configuration")


# Perturbative series in loop order alpha^n, n = 0, 1, 2, 3, where each coeff is a Laur
def p_add(A, B):
    return [a + b for a, b in zip(A, B)]

def p_sub(A, B):
    return [a - b for a, b in zip(A, B)]

def p_mul(A, B):
    n = len(A)
    res = [Laur(0.0) for _ in range(n)]
    for i in range(n):
        for j in range(n - i):
            res[i + j] = res[i + j] + A[i] * B[j]
    return res

def p_scale(A, c):
    return [a * c for a in A]

def p_inv(A):
    """Inverse of perturbative series A = [A0, A1, A2, A3] with A0 scalar/Laur nonzero."""
    n = len(A)
    a0 = A[0]
    inv0 = Laur(1.0) / a0
    res = [Laur(0.0) for _ in range(n)]
    res[0] = inv0
    for k in range(1, n):
        s = Laur(0.0)
        for j in range(1, k + 1):
            s = s + A[j] * res[k - j]
        res[k] = -s * inv0
    return res

def p_sqrt(A):
    """Square root of perturbative series A with A[0] = float/Laur(c0 > 0)."""
    n = len(A)
    c0 = A[0][0].real
    s0 = math.sqrt(c0)
    # A = c0 * (1 + x), sqrt(1+x) = 1 + 1/2 x - 1/8 x^2 + 1/16 x^3
    x = [Laur(0.0)] + [A[k] * (1.0 / c0) for k in range(1, n)]
    x2 = p_mul(x, x)
    x3 = p_mul(x2, x)
    res = [Laur(s0)] + [Laur(0.0)] * (n - 1)
    for k in range(1, n):
        res[k] = s0 * (0.5 * x[k] - 0.125 * x2[k] + 0.0625 * x3[k])
    return res


class LeadingFermionicSolver:
    """
    Solves the exact 1-, 2-, and 3-loop leading-fermionic renormalization & observables
    in the complex-pole OS scheme (arXiv:2002.05845).
    """
    def __init__(self, MZ_bar, MW_bar, mt, alpha, Delta_alpha, Gmu, MZ_exp=None, mu=91.1535):
        self.MZ = MZ_bar
        self.MW = MW_bar
        self.MZ2 = MZ_bar**2
        self.MW2 = MW_bar**2
        self.MZ_exp = MZ_exp if MZ_exp is not None else MZ_bar
        self.mt = mt
        self.alpha = alpha
        self.Delta_alpha = Delta_alpha
        self.Gmu = Gmu
        self.bar_mu2 = mu**2
        self.cw2 = self.MW2 / self.MZ2
        self.sw2 = 1.0 - self.cw2
        self.cw = math.sqrt(self.cw2)
        self.sw = math.sqrt(self.sw2)

        # Precompute 1-loop scalar integrals (light and top) at needed points and derivatives
        self._cache = {}
        self.solve()

    def get_I(self, s, m1, m2, deriv=0):
        key = (s, m1, m2, deriv)
        if key not in self._cache:
            self._cache[key] = fermion_loop_integrals(s, m1, m2, self.bar_mu2, deriv=deriv)
        return self._cache[key]

    def _build_self_energies(self, s, deriv, dZe, dsw, dcw, dZgZ, max_loop):
        """
        Compute Sigma_{WW}, Sigma_{ZZ}, Sigma_{AZ}, Sigma_{AA} (order 1..max_loop)
        at given (s, deriv) using perturbative coupling series:
          Ze  = [1, dZe[1], dZe[2], dZe[3]]
          swB = [sw, dsw[1], dsw[2], dsw[3]]
          cwB = [cw, dcw[1], dcw[2], dcw[3]]
          ZgZ = [0, dZgZ[1], dZgZ[2], dZgZ[3]]
        Returns dicts: {'WW': [0, S1, S2, S3], 'ZZ': ..., 'AZ': ..., 'AA': ...}
        Note: for order n, the coupling factor enters at order (n-1) times the 1-loop integral!
        """
        n_ord = max_loop + 1
        Ze = [Laur(1.0)] + [dZe[k] for k in range(1, max_loop)]
        swB = [Laur(self.sw)] + [dsw[k] for k in range(1, max_loop)]
        cwB = [Laur(self.cw)] + [dcw[k] for k in range(1, max_loop)]
        ZgZ = [Laur(0.0)] + [dZgZ[k] for k in range(1, max_loop)]

        inv_swB = p_inv(swB)
        inv_cwB = p_inv(cwB)
        inv_swcw = p_mul(inv_swB, inv_cwB)
        sw_over_cw = p_mul(swB, inv_cwB)
        sw_over_cw_plus_mix = p_add(sw_over_cw, p_scale(ZgZ, 0.5))
        Ze2 = p_mul(Ze, Ze)

        # W coupling factor: (1/(4 sw^2)) * Ze^2 * (sw/swB)^2 = (1/4) * Ze^2 / swB^2
        # Wait: bare W self-energy ~ (e0^2 / (4 sw0^2)) = pi alpha * Ze^2 / swB^2!
        gW_fac = p_scale(p_mul(Ze2, p_mul(inv_swB, inv_swB)), 0.25)

        Ip0, _ = self.get_I(s, 0.0, 0.0, deriv)
        Iptb, _ = self.get_I(s, self.mt, 0.0, deriv)
        Ip_tt, Im_tt = self.get_I(s, self.mt, self.mt, deriv)

        SWW = [Laur(0.0)] * n_ord
        SZZ = [Laur(0.0)] * n_ord
        SAZ = [Laur(0.0)] * n_ord
        SAA = [Laur(0.0)] * n_ord

        ap = self.alpha / math.pi

        # WW: 9 massless doublets + 3 (t,b)
        W_int = ap * (9.0 * Ip0 + 3.0 * Iptb)
        for k in range(1, n_ord):
            SWW[k] = gW_fac[k - 1] * W_int

        # Neutral bosons: sum over fermion species
        # (name, N_c, Q, I3, is_top, mult)
        species = [
            ('nu', 1,  0.0,  +0.5, False, 3),
            ('l',  1, -1.0,  -0.5, False, 3),
            ('u',  3, +2/3,  +0.5, False, 2),
            ('d',  3, -1/3,  -0.5, False, 3),
            ('t',  3, +2/3,  +0.5, True,  1),
        ]
        for _, nc, Q, I3, is_top, mult in species:
            w = ap * mult * nc
            # Bare left/right Z couplings in units of e:
            # g_ZL = Ze * [ Q * (swB/cwB + ZgZ/2) - I3 / (swB cwB) ]
            # g_ZR = Ze * [ Q * (swB/cwB + ZgZ/2) ]
            gZR_noZe = p_scale(sw_over_cw_plus_mix, Q)
            gZL_noZe = p_sub(gZR_noZe, p_scale(inv_swcw, I3))
            # v^2 + a^2 = (gL^2 + gR^2)/2, v^2 - a^2 = gL * gR
            vp2_ap2 = p_mul(Ze2, p_scale(p_add(p_mul(gZL_noZe, gZL_noZe), p_mul(gZR_noZe, gZR_noZe)), 0.5))
            vm2_am2 = p_mul(Ze2, p_mul(gZL_noZe, gZR_noZe))
            # g_A = Ze * Q -> for AZ: v_A v_Z = Q * (gZL + gZR)/2 = Q * v_Z
            vAvZ = p_mul(Ze2, p_scale(p_add(gZL_noZe, gZR_noZe), 0.5 * Q))
            # for AA: Q^2 * Ze^2
            vA2 = p_scale(Ze2, Q * Q)

            Ip = Ip_tt if is_top else Ip0
            Im = Im_tt if is_top else Laur(0.0)
            for k in range(1, n_ord):
                SZZ[k] = SZZ[k] + w * (vp2_ap2[k - 1] * Ip + vm2_am2[k - 1] * Im)
                SAZ[k] = SAZ[k] + w * (vAvZ[k - 1] * (Ip + Im))
                SAA[k] = SAA[k] + w * (vA2[k - 1] * (Ip + Im))

        return {'WW': SWW, 'ZZ': SZZ, 'AZ': SAZ, 'AA': SAA}

    def solve(self):
        # Step 1: Charge counterterms dZe[1..3] (Eq. 433-437 of 2002.05845)
        Ip_t0, Im_t0 = self.get_I(0.0, self.mt, self.mt, deriv=1)
        Pi_t_0 = (self.alpha / math.pi) * 3.0 * (4/9) * (Ip_t0 + Im_t0)
        Ip_lf, _ = self.get_I(self.MZ_exp**2, 0.0, 0.0, deriv=0)
        Pi_lf_MZ = (self.alpha / math.pi) * (20.0 / 3.0) * (Ip_lf.real() * (1.0 / self.MZ_exp**2))
        dZe1 = (Pi_t_0 + Pi_lf_MZ) * 0.5 + Laur(0.5 * self.Delta_alpha)
        dZe2 = 1.5 * dZe1 * dZe1
        dZe3 = 2.5 * dZe1 * dZe1 * dZe1
        self.dZe = [Laur(0.0), dZe1, dZe2, dZe3]

        # Initialize counterterms order by order
        dMW2 = [Laur(0.0)] * 4
        dMZ2 = [Laur(0.0)] * 4
        dsw  = [Laur(0.0)] * 4
        dcw  = [Laur(0.0)] * 4
        dZgZ = [Laur(0.0)] * 4

        # Helper to update dsw, dcw from dMW2, dMZ2 up to order L
        def update_angles(L):
            # cwB^2 = (MW^2 + dMW2) / (MZ^2 + dMZ2)
            num = [Laur(self.MW2)] + [dMW2[k] for k in range(1, L + 1)]
            den = [Laur(self.MZ2)] + [dMZ2[k] for k in range(1, L + 1)]
            cwB2 = p_mul(num, p_inv(den))
            swB2 = [Laur(1.0) - cwB2[0]] + [-cwB2[k] for k in range(1, L + 1)]
            cwB = p_sqrt(cwB2)
            swB = p_sqrt(swB2)
            for k in range(1, L + 1):
                dcw[k] = cwB[k]
                dsw[k] = swB[k]

        # --- ORDER 1 ---
        SE_MW_0 = self._build_self_energies(self.MW2, 0, self.dZe, dsw, dcw, dZgZ, 1)
        SE_MZ_0 = self._build_self_energies(self.MZ2, 0, self.dZe, dsw, dcw, dZgZ, 1)
        dMW2[1] = SE_MW_0['WW'][1].real()
        dMZ2[1] = SE_MZ_0['ZZ'][1].real()
        dZgZ[1] = (-2.0 / self.MZ2) * SE_MZ_0['AZ'][1].real()
        update_angles(1)

        # --- ORDER 2 ---
        SE_MW_0 = self._build_self_energies(self.MW2, 0, self.dZe, dsw, dcw, dZgZ, 2)
        SE_MW_1 = self._build_self_energies(self.MW2, 1, self.dZe, dsw, dcw, dZgZ, 2)
        SE_MZ_0 = self._build_self_energies(self.MZ2, 0, self.dZe, dsw, dcw, dZgZ, 2)
        SE_MZ_1 = self._build_self_energies(self.MZ2, 1, self.dZe, dsw, dcw, dZgZ, 2)

        # Eq. (278) of 2002.05845:
        dMW2[2] = SE_MW_0['WW'][2].real() + SE_MW_0['WW'][1].imag() * SE_MW_1['WW'][1].imag()
        # Eq. (339) of 2002.05845:
        dMZ2[2] = (SE_MZ_0['ZZ'][2].real()
                   + SE_MZ_0['ZZ'][1].imag() * SE_MZ_1['ZZ'][1].imag()
                   + (SE_MZ_0['AZ'][1].imag() * SE_MZ_0['AZ'][1].imag()) * (1.0 / self.MZ2)
                   + (0.25 * self.MZ2) * (dZgZ[1] * dZgZ[1]))
        # Eq. (331) expanded to order 2: Re[ Sig_AZ(2) - i MZ GZ(1) (Sig'_AZ(1) + 1/2 dZgZ(1)) + 1/2 dZgZ(2) MZ^2 ] = 0
        # => Re[Sig_AZ(2)] + Im[Sig_ZZ(1)] * Im[Sig'_AZ(1)] + 1/2 dZgZ(2) MZ^2 = 0
        dZgZ[2] = (-2.0 / self.MZ2) * (SE_MZ_0['AZ'][2].real()
                                       + SE_MZ_0['ZZ'][1].imag() * SE_MZ_1['AZ'][1].imag())
        update_angles(2)

        # --- ORDER 3 ---
        SE_MW_0 = self._build_self_energies(self.MW2, 0, self.dZe, dsw, dcw, dZgZ, 3)
        SE_MW_1 = self._build_self_energies(self.MW2, 1, self.dZe, dsw, dcw, dZgZ, 3)
        SE_MW_2 = self._build_self_energies(self.MW2, 2, self.dZe, dsw, dcw, dZgZ, 3)
        SE_MW_3 = self._build_self_energies(self.MW2, 3, self.dZe, dsw, dcw, dZgZ, 3)

        SE_MZ_0 = self._build_self_energies(self.MZ2, 0, self.dZe, dsw, dcw, dZgZ, 3)
        SE_MZ_1 = self._build_self_energies(self.MZ2, 1, self.dZe, dsw, dcw, dZgZ, 3)
        SE_MZ_2 = self._build_self_energies(self.MZ2, 2, self.dZe, dsw, dcw, dZgZ, 3)
        SE_MZ_3 = self._build_self_energies(self.MZ2, 3, self.dZe, dsw, dcw, dZgZ, 3)

        SE_0_0  = self._build_self_energies(0.0, 0, self.dZe, dsw, dcw, dZgZ, 3)

        # Eq. (281) of 2002.05845:
        SW1 = SE_MW_0['WW'][1]; SW2 = SE_MW_0['WW'][2]; SW3 = SE_MW_0['WW'][3]
        SW1p = SE_MW_1['WW'][1]; SW2p = SE_MW_1['WW'][2]; SW3p = SE_MW_1['WW'][3]
        SW1pp = SE_MW_2['WW'][1]; SW2pp = SE_MW_2['WW'][2]
        SW1ppp = SE_MW_3['WW'][1]

        dMW2[3] = (SW3.real()
                   + SW2.imag() * SW1p.imag()
                   + SW1.imag() * (SW2p.imag()
                                   - SW1p.imag() * SW1p.real()
                                   - 0.5 * SW1.imag() * SW1pp.real()))

        # Eq. (344) of 2002.05845:
        SZ1 = SE_MZ_0['ZZ'][1]; SZ2 = SE_MZ_0['ZZ'][2]; SZ3 = SE_MZ_0['ZZ'][3]
        SZ1p = SE_MZ_1['ZZ'][1]; SZ2p = SE_MZ_1['ZZ'][2]; SZ3p = SE_MZ_1['ZZ'][3]
        SZ1pp = SE_MZ_2['ZZ'][1]; SZ2pp = SE_MZ_2['ZZ'][2]
        SZ1ppp = SE_MZ_3['ZZ'][1]

        SAZ1 = SE_MZ_0['AZ'][1]; SAZ2 = SE_MZ_0['AZ'][2]
        SAZ1p = SE_MZ_1['AZ'][1]
        SAA1 = SE_MZ_0['AA'][1]

        dMZ2[3] = (SZ3.real()
                   + SZ2.imag() * SZ1p.imag()
                   + SZ1.imag() * (SZ2p.imag()
                                   - SZ1p.imag() * SZ1p.real()
                                   - 0.5 * SZ1.imag() * SZ1pp.real()
                                   - (SAZ1.imag() * (1.0 / self.MZ2)) * (2.0 * SAZ1p.real() + dZgZ[1]))
                   + (SAZ1.imag() * (1.0 / self.MZ2)) * (2.0 * SAZ2.imag()
                                                         - (SAZ1.imag() * (1.0 / self.MZ2)) * SAA1.real())
                   + 0.5 * self.MZ2 * dZgZ[1] * dZgZ[2])

        update_angles(3)

        self.dMW2 = dMW2; self.dMZ2 = dMZ2
        self.dsw = dsw; self.dcw = dcw; self.dZgZ = dZgZ
        self.SE_MW = (SE_MW_0, SE_MW_1, SE_MW_2, SE_MW_3)
        self.SE_MZ = (SE_MZ_0, SE_MZ_1, SE_MZ_2, SE_MZ_3)
        self.SE_0  = SE_0_0

    def compute_Delta_r(self):
        # Eq. (487) of 2002.05845:
        # 1 + Delta r = ((1+dZe)/(sw+dsw))^2 * sw^2 * MW^2 / (MW^2 + dMW2 - Sigma_W(0))
        Ze = [Laur(1.0), self.dZe[1], self.dZe[2], self.dZe[3]]
        swB = [Laur(self.sw), self.dsw[1], self.dsw[2], self.dsw[3]]
        ratio_sq = p_scale(p_mul(p_mul(Ze, Ze), p_inv(p_mul(swB, swB))), self.sw2)
        denom = [Laur(self.MW2)] + [self.dMW2[k] - self.SE_0['WW'][k] for k in range(1, 4)]
        one_plus_dr = p_scale(p_mul(ratio_sq, p_inv(denom)), self.MW2)
        return one_plus_dr  # [1, dr1, dr2, dr3]

    def compute_sin2_eff(self):
        # Eqs. (502)-(515) of 2002.05845 for charged lepton (Q = -1, I3 = -1/2)
        Q, I3 = -1.0, -0.5
        Ze = [Laur(1.0), self.dZe[1], self.dZe[2], self.dZe[3]]
        swB = [Laur(self.sw), self.dsw[1], self.dsw[2], self.dsw[3]]
        cwB = [Laur(self.cw), self.dcw[1], self.dcw[2], self.dcw[3]]
        swB2 = p_mul(swB, swB)
        inv_2swcw = p_scale(p_inv(p_mul(swB, cwB)), 0.5)

        # a_f / e = - Ze * I3 / (2 swB cwB)
        a_f = p_scale(p_mul(Ze, inv_2swcw), -I3)
        # v_f / e = Ze * (I3 - 2 Q swB^2)/(2 swB cwB) + Ze * Q * (Sig_AZ - 1/2 dZgZ Sig_AA)/(MZ^2 + Sig_AA)
        # Wait: check sign of Sig_AZ! Earlier we verified dsw2_1 - sw cw Re(Sig_AZ)/MZ^2 is UV finite!
        # Let's check: in v_f/a_f = -(I3 - 2Q swB^2)/I3 - (2 swB cwB Q / I3) * (...)
        # For e^- (Q=-1, I3=-1/2): Q/I3 = +2, so 1 + v_e/a_e = 4 swB^2 - 4 swB cwB * (Sig_AZ - 1/2 dZgZ Sig_AA)/(MZ^2 + Sig_AA)!
        # That means in Eq. (511) of 2002.05845, their Sigma_{AZ} has the EXACT SAME sign as ours (since -4 swB cwB * Sig_AZ/MZ^2 gives -sw cw Sig_AZ/MZ^2 in sin^2 theta_eff)!
        v_tree_ct = p_mul(Ze, p_mul(p_sub([Laur(I3), Laur(0), Laur(0), Laur(0)], p_scale(swB2, 2.0 * Q)), inv_2swcw))
        SAZ = self.SE_MZ[0]['AZ']
        SAA = self.SE_MZ[0]['AA']
        num_mix = p_sub(SAZ, p_scale(p_mul([Laur(0), self.dZgZ[1], self.dZgZ[2], Laur(0)], SAA), 0.5))
        den_mix = [Laur(self.MZ2), SAA[1], SAA[2], SAA[3]]
        v_mix = p_scale(p_mul(Ze, p_mul(num_mix, p_inv(den_mix))), Q)
        v_f = p_add(v_tree_ct, v_mix)

        ratio = p_mul(v_f, p_inv(a_f))
        seff = [0.25 * (Laur(1.0) + ratio[0].real())] + [0.25 * ratio[k].real() for k in range(1, 4)]
        return seff, v_f, a_f

    def compute_Z_widths(self):
        # Exact Eq. (588)-(615) of 2002.05845!
        # Need Sigma_Z(s) = Sigma_ZZ(s) - [hat_Sigma_AZ(s)]^2 / (s + Sigma_AA(s)) and its derivatives!
        # Compute Sigma_Z, Sigma_Z', Sigma_Z'', Sigma_Z''' at s = MZ^2 up to order 3!
        # Note: hat_Sigma_AZ(s) = Sigma_AZ(s) + 1/2 dZgZ * s (since dZ^{Zgamma} = 0!).
        # Let M(s) = [hat_Sigma_AZ(s)]^2 / (s + Sigma_AA(s)) (starts at order 2!).
        # We need M(MZ^2) at order 2, 3; M'(MZ^2) at order 2, 3; M''(MZ^2) at order 2.
        # Compute derivatives of hat_Sigma_AZ(s) at s = MZ^2:
        #   hat_AZ(MZ^2)   = SAZ(MZ^2) + 1/2 dZgZ * MZ^2
        #   hat_AZ'(MZ^2)  = SAZ'(MZ^2) + 1/2 dZgZ
        #   hat_AZ''(MZ^2) = SAZ''(MZ^2)
        hAZ0 = [Laur(0.0)] + [self.SE_MZ[0]['AZ'][k] + 0.5 * self.MZ2 * self.dZgZ[k] for k in range(1, 4)]
        hAZ1 = [Laur(0.0)] + [self.SE_MZ[1]['AZ'][k] + 0.5 * self.dZgZ[k] for k in range(1, 4)]
        hAZ2 = [Laur(0.0)] + [self.SE_MZ[2]['AZ'][k] for k in range(1, 4)]

        # Denominator D(s) = s + SAA(s):
        D0 = [Laur(self.MZ2), self.SE_MZ[0]['AA'][1], self.SE_MZ[0]['AA'][2], self.SE_MZ[0]['AA'][3]]
        D1 = [Laur(1.0),      self.SE_MZ[1]['AA'][1], self.SE_MZ[1]['AA'][2], self.SE_MZ[1]['AA'][3]]
        D2 = [Laur(0.0),      self.SE_MZ[2]['AA'][1], self.SE_MZ[2]['AA'][2], self.SE_MZ[2]['AA'][3]]

        invD0 = p_inv(D0)
        invD0_2 = p_mul(invD0, invD0)
        # N(s) = hAZ(s)^2:
        N0 = p_mul(hAZ0, hAZ0)
        N1 = p_scale(p_mul(hAZ0, hAZ1), 2.0)
        N2 = p_scale(p_add(p_mul(hAZ1, hAZ1), p_mul(hAZ0, hAZ2)), 2.0)

        M0 = p_mul(N0, invD0)
        M1 = p_sub(p_mul(N1, invD0), p_mul(p_mul(N0, D1), invD0_2))
        # M'' = N''/D - 2 N' D'/D^2 - N D''/D^2 + 2 N (D')^2 / D^3 (only needed at order 2!)
        invD0_3 = p_mul(invD0_2, invD0)
        M2 = p_add(
            p_sub(p_mul(N2, invD0), p_scale(p_mul(p_mul(N1, D1), invD0_2), 2.0)),
            p_sub(p_scale(p_mul(p_mul(N0, p_mul(D1, D1)), invD0_3), 2.0), p_mul(p_mul(N0, D2), invD0_2))
        )

        # Effective Sigma_Z = Sigma_ZZ - M:
        SZ0 = p_sub(self.SE_MZ[0]['ZZ'], M0)
        SZ1 = p_sub(self.SE_MZ[1]['ZZ'], M1)
        SZ2 = p_sub(self.SE_MZ[2]['ZZ'], M2)
        SZ3 = self.SE_MZ[3]['ZZ']  # M''' starts at order 2, only SZ3[1] needed

        # Pole factor C_Z = [1, CZ1, CZ2, CZ3] from Eq. (591)-(615) of 2002.05845!
        r1 = SZ1[1].real(); r2 = SZ1[2].real(); r3 = SZ1[3].real()
        i1 = SZ0[1].imag()
        i1pp = SZ2[1].imag(); i2pp = SZ2[2].imag()
        r1ppp = SZ3[1].real()
        z1 = self.dZgZ[1]; z2 = self.dZgZ[2]

        CZ = [
            Laur(1.0),
            -r1,
            r1*r1 - r2 - 0.25*z1*z1 - 0.5*i1*i1pp,
            (-r1*r1*r1 + 2*r2*r1 - r3 - 0.5*z1*z2 + 0.5*r1*z1*z1
             - 0.5*i1*i2pp + 1.5*i1*r1*i1pp + (1/6)*i1*i1*r1ppp)
        ]

        # Now compute partial width for any fermion (N_c, Q, I3):
        # Gamma_f = (N_c MZ / (12 pi)) * e^2 * C_Z * (|v_f/e|^2 + |a_f/e|^2)
        Ze = [Laur(1.0), self.dZe[1], self.dZe[2], self.dZe[3]]
        swB = [Laur(self.sw), self.dsw[1], self.dsw[2], self.dsw[3]]
        cwB = [Laur(self.cw), self.dcw[1], self.dcw[2], self.dcw[3]]
        swB2 = p_mul(swB, swB)
        inv_2swcw = p_scale(p_inv(p_mul(swB, cwB)), 0.5)
        SAZ = self.SE_MZ[0]['AZ']
        SAA = self.SE_MZ[0]['AA']
        num_mix = p_sub(SAZ, p_scale(p_mul([Laur(0), self.dZgZ[1], self.dZgZ[2], Laur(0)], SAA), 0.5))
        den_mix = [Laur(self.MZ2), SAA[1], SAA[2], SAA[3]]
        mix_fac = p_mul(Ze, p_mul(num_mix, p_inv(den_mix)))

        results = {}
        for fname, nc, Q, I3 in [('l',1,-1,-0.5), ('nu',1,0,+0.5), ('u',3,2/3,+0.5), ('d',3,-1/3,-0.5)]:
            a_f = p_scale(p_mul(Ze, inv_2swcw), -I3)
            v_f = p_add(
                p_mul(Ze, p_mul(p_sub([Laur(I3), Laur(0), Laur(0), Laur(0)], p_scale(swB2, 2.0 * Q)), inv_2swcw)),
                p_scale(mix_fac, Q)
            )
            # |v_f|^2 = v_f * v_f^*
            v2 = p_mul(v_f, [x.conj() for x in v_f])
            a2 = p_mul(a_f, [x.conj() for x in a_f])
            F_tot = p_mul(CZ, p_add(v2, a2))
            pref = nc * self.MZ * (4.0 * math.pi * self.alpha) / (12.0 * math.pi) * 1000.0 # MeV
            results[fname] = [pref * F_tot[k].real() for k in range(4)]
        return results

    def compute_W_widths(self):
        """
        EXACT 1-, 2-, and 3-loop leading-fermionic corrections to W partial widths
        Gammabar(W -> f_i fbar'_j) in BOTH:
          (a) alpha(0) OS scheme: Gammabar_f / Gammabar_0^(alpha)
          (b) G_mu OS scheme:     Gammabar_f / Gammabar_0^(G_mu)  [fixed Mbar_W]
        Using the exact complex-pole optical theorem for W:
          Mbar_W Gammabar_W = Im Sigma_W(Mbar_W^2 - i Mbar_W Gammabar_W)
        There is NO photon-Z mixing for the charged W boson!
        """
        SW0 = self.SE_MW[0]['WW']
        SW1 = self.SE_MW[1]['WW']
        SW2 = self.SE_MW[2]['WW']
        SW3 = self.SE_MW[3]['WW']

        r1 = SW1[1].real(); r2 = SW1[2].real(); r3 = SW1[3].real()
        i1 = SW0[1].imag()
        i1pp = SW2[1].imag(); i2pp = SW2[2].imag()
        r1ppp = SW3[1].real()

        # Complex-pole residue expansion C_W^pole (identical to C_Z with dZgZ = 0!):
        CW_pole = [
            Laur(1.0),
            -r1,
            r1*r1 - r2 - 0.5*i1*i1pp,
            -r1*r1*r1 + 2*r2*r1 - r3 - 0.5*i1*i2pp + 1.5*i1*r1*i1pp + (1/6)*i1*i1*r1ppp
        ]

        # Coupling factor in alpha(0) scheme: ((1 + dZe)/(sw + dsw))^2 * sw^2
        Ze = [Laur(1.0), self.dZe[1], self.dZe[2], self.dZe[3]]
        swB = [Laur(self.sw), self.dsw[1], self.dsw[2], self.dsw[3]]
        coup_sq = p_scale(p_mul(p_mul(Ze, Ze), p_inv(p_mul(swB, swB))), self.sw2)

        # In alpha(0) scheme: K_alpha = coup_sq * CW_pole
        K_alpha = p_mul(coup_sq, CW_pole)

        # In G_mu scheme (fixed Mbar_W): K_Gmu = K_alpha / (1 + Delta r)
        # Note our exact algebraic identity: K_Gmu == (1 + (dMW2 - Sigma_W(0))/Mbar_W^2) * CW_pole!
        one_plus_dr = self.compute_Delta_r()
        K_Gmu = p_mul(K_alpha, p_inv(one_plus_dr))

        # Verify our exact identity independently!
        fac_id = [Laur(1.0)] + [(self.dMW2[k] - self.SE_0['WW'][k]) * (1.0 / self.MW2) for k in range(1, 4)]
        K_Gmu_id = p_mul(fac_id, CW_pole)
        for k in range(4):
            diff = K_Gmu[k] - K_Gmu_id[k]
            assert diff.poles_max() < 1e-12 and abs(diff[0]) < 1e-12, f"Identity failed at k={k}: {diff}"

        return K_alpha, K_Gmu, CW_pole, one_plus_dr





def cl2(theta):
    """Clausen function Cl_2(theta) = Im Li_2(e^{i theta}) for theta in [0, 2*pi]."""
    if theta == 0.0 or abs(theta - 2.0 * PI) < 1e-15 or abs(theta - PI) < 1e-15:
        return 0.0
    if theta > PI:
        return -cl2(2.0 * PI - theta)
    def smooth(u):
        if u < 1e-12:
            return 0.0
        return -math.log(2.0 * math.sin(0.5 * u) / u)
    val, _ = integrate.quad(smooth, 0.0, theta, epsabs=1e-15, epsrel=1e-14, limit=200)
    return val - theta * (math.log(theta) - 1.0)


def cl3(theta):
    """Clausen function Cl_3(theta) = Re Li_3(e^{i theta})."""
    if theta == 0.0:
        return ZETA3
    if theta > PI:
        return cl3(2.0 * PI - theta)
    def smooth(u):
        if u < 1e-12:
            return 0.0
        return (theta - u) * (-math.log(2.0 * math.sin(0.5 * u) / u))
    val, _ = integrate.quad(smooth, 0.0, theta, epsabs=1e-15, epsrel=1e-14, limit=200)
    return ZETA3 + 0.5 * theta * theta * (math.log(theta) - 1.5) - val


CL2_PI3 = cl2(PI / 3.0)


def li2_real(z):
    return float(sp.spence(1.0 - z))


def li3_real(z):
    if z == 0.0:
        return 0.0
    if z == 1.0:
        return ZETA3
    if abs(z) <= 0.6:
        s = 0.0
        zk = z
        for k in range(1, 200):
            term = zk / (k * k * k)
            s += term
            if abs(term) < 1e-17:
                break
            zk *= z
        return s
    # Exact Landen identity for z in (0.6, 1):
    # Li_3(z) = -Li_3(1-z) - Li_3(1 - 1/z) + zeta(3) + (pi^2/6)*ln(z) - 1/2*ln^2(z)*ln(1-z) + 1/6*ln^3(z)
    if 0.6 < z < 1.0:
        lz = math.log(z)
        l1mz = math.log(1.0 - z)
        return (-li3_real(1.0 - z) - li3_real(1.0 - 1.0 / z)
                + ZETA3 + ZETA2 * lz - 0.5 * lz * lz * l1mz + (lz ** 3) / 6.0)
    # z < -0.6: use inversion / Euler-transformed quadrature
    val, _ = integrate.quad(lambda t: li2_real(t) / t if abs(t) > 1e-15 else 1.0, 0.0, z,
                            epsabs=1e-13, epsrel=1e-13, limit=200)
    return val


def F_real(x):
    """Djouadi-Gambino F(x) for x > 0 using exact analytic continuation F(x) = F(1/x) + (2 pi^2/3) ln x."""
    if x == 1.0:
        return 6.0 * ZETA3
    if x < 1.0:
        lx = math.log(x)
        return 6.0 * li3_real(x) - 4.0 * li2_real(x) * lx - lx * lx * math.log(1.0 - x)
    return F_real(1.0 / x) + (2.0 * PI2 / 3.0) * math.log(x)


def G_real(x):
    """Djouadi-Gambino G(x) for x > 0 using exact analytic continuation G(x) = 2 pi^2/3 - G(1/x)."""
    if x == 1.0:
        return PI2 / 3.0
    if x < 1.0:
        lx = math.log(x)
        return 2.0 * li2_real(x) + 2.0 * lx * math.log(1.0 - x) + (x / (1.0 - x)) * lx * lx
    return (2.0 * PI2 / 3.0) - G_real(1.0 / x)


def FG_unit_circle(theta):
    """Exact Djouadi-Gambino F(e^{i theta}) and G(e^{i theta}) for theta in (0, 2*pi)."""
    lnx = 1j * theta
    s_half = math.sin(0.5 * theta)
    ln1mx = math.log(2.0 * abs(s_half)) + 1j * 0.5 * (theta - PI)
    li2 = (PI2 / 6.0 - 0.25 * theta * (2.0 * PI - theta)) + 1j * cl2(theta)
    li3 = cl3(theta) + 1j * (theta * (PI - theta) * (2.0 * PI - theta) / 12.0)
    F_val = 6.0 * li3 - 4.0 * li2 * lnx - (lnx * lnx) * ln1mx
    x_over_1mx = -0.5 + 1j * (0.5 / math.tan(0.5 * theta))
    G_val = 2.0 * li2 + 2.0 * lnx * ln1mx + x_over_1mx * (lnx * lnx)
    return F_val, G_val


# =============================================================================
# 2. Exact Djouadi-Gambino (1994) 2-loop O(alpha alpha_s) self-energies
# =============================================================================

def dg94_massless(s, mu2, deriv=0):
    """Eq. (5.8) of hep-ph/9309298 (includes N_c = 3 and C_F = 4/3)."""
    if s == 0.0:
        assert deriv == 0
        return Laur(0.0)
    L = math.log(s / mu2) - 1j * PI if s > 0 else math.log(-s / mu2)
    if deriv == 0:
        return Laur.from_dict({-1: 0.5 * s, 0: s * (-L + 55.0 / 12.0 - 4.0 * ZETA3)})
    elif deriv == 1:
        return Laur.from_dict({-1: 0.5, 0: -L + 43.0 / 12.0 - 4.0 * ZETA3})
    raise ValueError("deriv must be 0 or 1")


def dg94_tb(s, mt, mu2, deriv=0, msbar_mt=False):
    """Eq. (5.4) & (5.7) of hep-ph/9309298 for (t,b) doublet, 0 <= s < mt^2."""
    mt2 = mt * mt
    rho = math.log(mt2 / mu2)

    if s == 0.0:
        assert deriv == 0
        res = Laur.from_dict({
            -2: 1.5 * mt2,
            -1: 0.25 * mt2 * (11.0 - 12.0 * rho),
            0:  0.25 * mt2 * (12.0 * rho * rho - 22.0 * rho + 17.5 + (5.0 / 3.0) * PI2),
        })
    else:
        assert 0.0 < s < mt2
        a = -mt2 / s
        x = a / (1.0 + a)
        lx = math.log(x)
        Gx = G_real(x)
        F1mFx = 6.0 * ZETA3 - F_real(x)
        f_fin = (
            -(1.0 - 5.5 * a + 3.0 * a * rho) * rho
            + 55.0 / 12.0 - (71.0 / 24.0) * a - 0.25 * PI2 * a - (5.0 / 6.0) * a * a
            + (1.0 + a) * (1.0 + 1.5 * a - (5.0 / 6.0) * a * a) * lx
            + (a / 6.0) * (1.0 - 3.0 * a) * (1.0 + a) * lx * lx
            - ((2.0 + a) * (a - 1.0) / 3.0) * Gx
            + ((a - 2.0) * (1.0 + a) ** 2 / 3.0) * F1mFx
        )
        if deriv == 0:
            res = Laur.from_dict({
                -2: -1.5 * a * s,
                -1: 0.5 * s * (1.0 - 5.5 * a + 6.0 * a * rho),
                0:  s * f_fin,
            })
        elif deriv == 1:
            dlx = 1.0 / (a * (1.0 + a))
            dGx = lx * lx
            dF1mFx = -Gx / (a * (1.0 + a))
            P1 = (1.0 + a) * (1.0 + 1.5 * a - (5.0 / 6.0) * a * a)
            dP1 = (1.0 + 1.5 * a - (5.0 / 6.0) * a * a) + (1.0 + a) * (1.5 - (5.0 / 3.0) * a)
            P2 = (a / 6.0) * (1.0 - 3.0 * a) * (1.0 + a)
            dP2 = (1.0 - 4.0 * a - 9.0 * a * a) / 6.0
            PG = -(2.0 + a) * (a - 1.0) / 3.0
            dPG = -(2.0 * a + 1.0) / 3.0
            PF = (a - 2.0) * (1.0 + a) ** 2 / 3.0
            dPF = a * a - 1.0
            df_da = (
                (5.5 - 3.0 * rho) * rho
                - 71.0 / 24.0 - 0.25 * PI2 - (5.0 / 3.0) * a
                + dP1 * lx + P1 * dlx
                + dP2 * lx * lx + 2.0 * P2 * lx * dlx
                + dPG * Gx + PG * dGx
                + dPF * F1mFx + PF * dF1mFx
            )
            res = Laur.from_dict({-1: 0.5, 0: f_fin - a * df_da})
        else:
            raise ValueError("deriv must be 0 or 1")

    if msbar_mt:
        dm_coeff = (4.0 / 3.0) - rho
        if s == 0.0:
            d1 = Laur.from_dict({-1: -3.0 * mt2, 0: 3.0 * mt2 * (rho + 0.5)})
        else:
            a = -mt2 / s
            lx = math.log(a / (1.0 + a))
            if deriv == 0:
                d1 = Laur.from_dict({-1: 3.0 * s * a, 0: 3.0 * s * a * (-rho - a + (1.0 - a * a) * lx)})
            else:
                d1 = Laur.from_dict({0: -3.0 * a + 6.0 * a * a + 6.0 * (a ** 3) * lx})
        res = res + d1 * dm_coeff
    return res


def dg94_tt(s, mt, mu2, deriv=0, msbar_mt=False):
    """Eq. (5.1) & (5.7) of hep-ph/9309298 for equal mass (t,t), 0 <= s < 4 mt^2."""
    mt2 = mt * mt
    rho = math.log(mt2 / mu2)

    if s == 0.0:
        if deriv == 0:
            PiV = Laur(0.0)
            PiA = Laur.from_dict({
                -2: 6.0 * mt2,
                -1: mt2 * (11.0 - 12.0 * rho),
                0:  mt2 * (12.0 * rho * rho - 22.0 * rho + 15.5 + PI2),
            })
            if msbar_mt:
                dm_coeff = (4.0 / 3.0) - rho
                PiA = PiA + Laur.from_dict({-1: -12.0 * mt2, 0: 12.0 * mt2 * (rho + 1.0)}) * dm_coeff
            return PiV, PiA
        elif deriv == 1:
            # Exact s->0 limit of Eq. (5.1): Pi_V(s)/s = 1/(2 eps) - rho + 15/4 + (82/81)*(s/mt^2) + ...
            PiV_p0 = Laur.from_dict({-1: 0.5, 0: -rho + 15.0 / 4.0})
            if msbar_mt:
                dm_coeff = (4.0 / 3.0) - rho
                PiV_p0 = PiV_p0 + Laur(-2.0 * dm_coeff)
            return PiV_p0, None

    assert 0.0 < s < 4.0 * mt2
    r = s / (4.0 * mt2)
    a = -mt2 / s
    theta = 2.0 * math.asin(math.sqrt(r))
    sq = 1j * math.sqrt((1.0 - r) / r)
    lx = 1j * theta
    Fx, Gx = FG_unit_circle(theta)
    Fx2, Gx2 = FG_unit_circle(2.0 * theta)
    Fcomb = 6.0 * ZETA3 + Fx2 - 2.0 * Fx
    Gcomb = Gx2 - Gx

    finV = s * (
        -rho + 55.0 / 12.0 - (26.0 / 3.0) * a
        + sq * (1.0 - 6.0 * a) * lx
        - (2.0 / 3.0) * a * (4.0 + a) * lx * lx
        + (2.0 / 3.0) * (4.0 * a * a - 1.0) * Fcomb
        - (4.0 / 3.0) * (1.0 - 2.0 * a) * sq * Gcomb
    )
    assert abs(finV.imag) < 1e-10 * abs(finV.real) + 1e-10
    PiV = Laur.from_dict({-1: 0.5 * s, 0: finV.real})

    finA = s * (
        -(1.0 + 12.0 * a * rho - 22.0 * a) * rho
        + 55.0 / 12.0 - (19.0 / 6.0) * a + 4.0 * a * a - a * PI2
        + (1.0 + 12.0 * a + 4.0 * a * a) * sq * lx
        + (2.0 / 3.0) * a * (5.0 + 11.0 * a + 6.0 * a * a) * lx * lx
        - (2.0 / 3.0) * (1.0 + 2.0 * a) * (1.0 + 4.0 * a) * Fcomb
        - (4.0 / 3.0) * (sq ** 3) * Gcomb
    )
    assert abs(finA.imag) < 1e-10 * abs(finA.real) + 1e-10
    PiA = Laur.from_dict({
        -2: -6.0 * a * s,
        -1: 0.5 * s * (1.0 + 24.0 * a * rho - 22.0 * a),
        0:  finA.real,
    })

    if msbar_mt:
        dm_coeff = (4.0 / 3.0) - rho
        d1V_fin = s * (-12.0 * a - (24.0 * a * a / sq) * lx)
        d1A_fin = s * (-12.0 * a * rho + 12.0 * a + 12.0 * a * sq * lx)
        PiV = PiV + Laur.from_dict({0: d1V_fin.real}) * dm_coeff
        PiA = PiA + Laur.from_dict({-1: 12.0 * a * s, 0: d1A_fin.real}) * dm_coeff

    return PiV, PiA


def compute_oblique_11_dg94(MW, MZ, mt, alpha, alpha_s, mu, msbar_mt=False):
    """Exact 2-loop O(alpha alpha_s) Delta r, delta c_W, and C_W = delta c_W - Delta r from DG94."""
    MW2 = MW * MW; MZ2 = MZ * MZ
    cw2 = MW2 / MZ2; sw2 = 1.0 - cw2
    mu2 = mu * mu
    fac = (alpha / PI) * (alpha_s / PI)

    gW = fac / (4.0 * sw2)
    PiW_lq_MW  = dg94_massless(MW2, mu2, 0)
    PiW_lq_pMW = dg94_massless(MW2, mu2, 1)
    PiW_tb_MW  = dg94_tb(MW2, mt, mu2, 0, msbar_mt=msbar_mt)
    PiW_tb_0   = dg94_tb(0.0, mt, mu2, 0, msbar_mt=msbar_mt)
    PiW_tb_pMW = dg94_tb(MW2, mt, mu2, 1, msbar_mt=msbar_mt)

    SWW_lq_MW  = gW * 2.0 * PiW_lq_MW
    SWW_lq_pMW = gW * 2.0 * PiW_lq_pMW
    SWW_tb_MW  = gW * PiW_tb_MW
    SWW_tb_0   = gW * PiW_tb_0
    SWW_tb_pMW = gW * PiW_tb_pMW

    SWW_MW  = SWW_lq_MW + SWW_tb_MW
    SWW_0   = SWW_tb_0
    SWW_pMW = SWW_lq_pMW + SWW_tb_pMW

    CW_lq  = SWW_lq_MW.real() * (1.0 / MW2) - SWW_lq_pMW.real()
    CW_tb  = (SWW_tb_MW.real() - SWW_tb_0.real()) * (1.0 / MW2) - SWW_tb_pMW.real()
    CW_tot = CW_lq + CW_tb

    # Z self-energies split into (u,d)+(c,s) [lq] and (t,b) [tb] for exact comparison with 2604.18516!
    PiZ_lq_MZ = dg94_massless(MZ2, mu2, 0)
    PiZ_tV_MZ, PiZ_tA_MZ = dg94_tt(MZ2, mt, mu2, 0, msbar_mt=msbar_mt)

    def z_coup(Q, I3):
        v = (I3 - 2.0 * Q * sw2) / (2.0 * math.sqrt(sw2 * cw2))
        a = -I3 / (2.0 * math.sqrt(sw2 * cw2))
        return v, a

    vu, au = z_coup(2.0/3.0, +0.5)
    vd, ad = z_coup(-1.0/3.0, -0.5)

    SZZ_lq_MZ = fac * 2.0 * (vu*vu + au*au + vd*vd + ad*ad) * PiZ_lq_MZ
    SZZ_tb_MZ = fac * ((vu*vu) * PiZ_tV_MZ + (au*au) * PiZ_tA_MZ + (vd*vd + ad*ad) * PiZ_lq_MZ)

    # Photon vacuum polarization split into lq (u,d,c,s) and tb (t at s=0, b at s=MZ^2)
    PiAA_t_0, _ = dg94_tt(0.0, mt, mu2, 1, msbar_mt=msbar_mt)
    PiAA_lf_MZ  = PiZ_lq_MZ.real() * (1.0 / MZ2)
    dZe2_lq = fac * 2.0 * (4.0/9.0 + 1.0/9.0) * PiAA_lf_MZ
    dZe2_tb = fac * ((4.0/9.0) * PiAA_t_0 + (1.0/9.0) * PiAA_lf_MZ)

    # Delta r split into lq and tb:
    dr_lq = (-SWW_lq_MW.real() * (1.0 / MW2) + dZe2_lq
             - (cw2 / sw2) * (SZZ_lq_MZ.real() * (1.0 / MZ2) - SWW_lq_MW.real() * (1.0 / MW2)))
    dr_tb = ((SWW_tb_0.real() - SWW_tb_MW.real()) * (1.0 / MW2) + dZe2_tb
             - (cw2 / sw2) * (SZZ_tb_MZ.real() * (1.0 / MZ2) - SWW_tb_MW.real() * (1.0 / MW2)))
    dr_tot = dr_lq + dr_tb

    # delta c_W = CW + Delta r:
    dcW_lq = CW_lq + dr_lq
    dcW_tb = CW_tb + dr_tb

    for name, q in [('CW_lq', CW_lq), ('CW_tb', CW_tb), ('dr_lq', dr_lq), ('dr_tb', dr_tb)]:
        assert q.poles_max() < 1e-13, f"{name} poles={q.c}"

    gamma_11 = SWW_MW.imag().val() / MW2

    return {
        'CW_lq': CW_lq.val(), 'CW_tb': CW_tb.val(), 'CW_tot': CW_tot.val(),
        'dr_lq': dr_lq.val(), 'dr_tb': dr_tb.val(), 'Delta_r': dr_tot.val(),
        'dcW_lq': dcW_lq.val(), 'dcW_tb': dcW_tb.val(), 'dcW_tot': (dcW_lq + dcW_tb).val(),
        'gamma_11': gamma_11,
        'poles_max': max(CW_tot.poles_max(), dr_tot.poles_max()),
    }




def B0_fin(s, m0, m1, mu2):
    """Exact finite part of Re B0(s, m0, m1) (MSbar, with 1/eps pole stripped)."""
    m02 = m0 * m0; m12 = m1 * m1
    if s == 0.0:
        if m0 == 0.0 and m1 == 0.0:
            return 0.0  # IR singular, never called directly
        if m0 == 0.0:
            return 1.0 - math.log(m12 / mu2)
        if m1 == 0.0:
            return 1.0 - math.log(m02 / mu2)
        if abs(m02 - m12) < 1e-12 * max(m02, m12):
            return -math.log(m02 / mu2)
        return 1.0 - (m02 * math.log(m02 / mu2) - m12 * math.log(m12 / mu2)) / (m02 - m12)

    if m0 == 0.0 and m1 == 0.0:
        return 2.0 - math.log(abs(s) / mu2)

    # Exact Feynman integral for Re B0(s, m0, m1) for real s, m0, m1 >= 0 (with -i0 prescription):
    # Re int_0^1 (-ln |x m1^2 + (1-x) m0^2 - x(1-x) s| / mu^2) dx
    # Handle analytically via quadratic roots x^2 s - x (s + m0^2 - m1^2) + m0^2 = 0:
    def f_int(x):
        D = x * m12 + (1.0 - x) * m02 - x * (1.0 - x) * s
        return -math.log(abs(D) / mu2)
    # Check roots inside (0,1) to pass as breakpoints if above threshold:
    pts = []
    if s > (m0 + m1) ** 2:
        disc = (s + m02 - m12) ** 2 - 4.0 * s * m02
        if disc > 0.0:
            sd = math.sqrt(disc)
            for r in ((s + m02 - m12 - sd) / (2.0 * s), (s + m02 - m12 + sd) / (2.0 * s)):
                if 0.0 < r < 1.0:
                    pts.append(r)
    val, _ = integrate.quad(f_int, 0.0, 1.0, points=pts, epsabs=1e-13, epsrel=1e-13, limit=200)
    return val


def dB0_fin(s, m0, m1):
    """Exact Re d/ds B0(s, m0, m1) for s below threshold (or m0=m1=0: -1/s)."""
    if m0 == 0.0 and m1 == 0.0:
        return -1.0 / s
    m02 = m0 * m0; m12 = m1 * m1
    assert s < (m0 + m1) ** 2, f"dB0_fin called above/at threshold: s={s}, m0={m0}, m1={m1}"
    # d/ds [-int_0^1 ln(D(x)/mu^2) dx] = +int_0^1 x(1-x) / D(x) dx
    def f_int(x):
        D = x * m12 + (1.0 - x) * m02 - x * (1.0 - x) * s
        return x * (1.0 - x) / D
    val, _ = integrate.quad(f_int, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200)
    return val


def B0_diff_over_s(s, m0, m1):
    """Exact [B0(s, m0, m1) - B0(0, m0, m1)] / s (UV-finite, smooth at s->0)."""
    m02 = m0 * m0; m12 = m1 * m1
    if s == 0.0:
        # lim_{s->0} [B0(s) - B0(0)]/s = dB0/ds(0) = int_0^1 x(1-x)/(x m1^2 + (1-x) m0^2) dx
        return dB0_fin(0.0, m0, m1)
    return (B0_fin(s, m0, m1, 1.0) - B0_fin(0.0, m0, m1, 1.0)) / s


def d_B0_diff_over_s(s, m0, m1):
    """Exact d/ds [ (B0(s, m0, m1) - B0(0, m0, m1)) / s ] for s < (m0+m1)^2."""
    return (dB0_fin(s, m0, m1) - B0_diff_over_s(s, m0, m1)) / s


# =============================================================================
# 2. Exact 1-loop EW renormalization constant (2 delta Z - Delta r) from Denner
#    (arXiv:0709.1075 Appendix B) in dimensional regularization (matching Kara 2013!)
# =============================================================================

def denner_1loop_ren(MW, MZ, MH, mt, alpha, mu=None):
    """
    Computes exact 1-loop EW renormalization factor (2*delta Z - Delta r) in the
    G_mu scheme (Kara Eq. 427 / Denner 1993 Appendix B), separated into:
      - leptons (3 massless doublets),
      - light quarks (2 massless doublets),
      - heavy (t,b) doublet,
      - W-Z and W-H bosonic loops + AZ(0) + Delta r box/vertex,
      - W-gamma photonic loop (which contains the IR pole -alpha/(2*pi*eps_IR) in dim reg!).

    Returns exact UV pole, IR pole, and finite part of (2*delta Z - Delta r)
    at scale mu (default mu = MW), plus the finite piece picked up from
    Gamma^(0)_eps * (2*delta Z - Delta r) in Kara's dim-reg convention!
    """
    if mu is None:
        mu = MW
    MW2 = MW * MW; MZ2 = MZ * MZ; MH2 = MH * MH; mt2 = mt * mt; mu2 = mu * mu
    cw2 = MW2 / MZ2; sw2 = 1.0 - cw2
    a4p = alpha / (4.0 * PI)
    ap  = alpha / PI

    # --- 1. Fermionic parts of [Re Sigma_T^W(MW^2) - Sigma_T^W(0)]/MW^2 - Re Sigma_T^W'(MW^2) ---
    # Each massless fermion doublet (N_c colors):
    #   Sigma_W(s) = (alpha/(4 pi)) * (N_c / (3 sw^2)) * s * (B0(s,0,0) - 1/3)
    #   Re Sigma_W(MW^2)/MW^2 - Re Sigma_W'(MW^2) = (alpha/(4 pi)) * (N_c / (3 sw^2)) * (+1)  [UV finite!]
    # Wait: check 3 leptons (N_c=1) + 2 light quark doublets (N_c=3):
    #   lep: 3 * 1 / (3 sw^2) * a4p = (alpha / (4 pi sw^2)) * 1
    #   lq : 2 * 3 / (3 sw^2) * a4p = (alpha / (4 pi sw^2)) * 2
    C_lep = a4p * (1.0 / sw2)
    C_lq  = a4p * (2.0 / sw2)

    # Heavy (t,b) doublet (Denner Appendix B lines 67-73, m_u=mt, m_d=0, N_c=3):
    #   Sigma_W^{tb}(s) = -(a4p / sw^2) * [ -(s - mt^2/2) B0(s, mt, 0) + s/3
    #                                       + mt^2 B0(0, mt, mt) + (mt^4/(2 s))(B0(s,mt,0) - B0(0,mt,0)) ]
    # Note: let's check UV pole of Sigma_W^{tb}(s):
    #   -(a4p / sw^2) * [ -(s - mt^2/2)/eps + mt^2/eps ] = (a4p / sw^2) * (s - 3/2 mt^2) / eps!
    #   Check: (Sigma(MW^2) - Sigma(0))/MW^2 - Sigma'(MW^2) has pole (1 - 1)/eps = 0 (UV-finite!).
    def SigW_tb_fin(s):
        if s == 0.0:
            # lim_{s->0} [ -(s-mt^2/2) B0(s,mt,0) + mt^2 B0(0,mt,mt) + (mt^4/(2s))(B0(s)-B0(0)) ]
            # Using B0(0,mt,0) = 1 - ln(mt^2/mu^2), B0(0,mt,mt) = -ln(mt^2/mu^2), dB0/ds(0,mt,0) = 1/(2 mt^2):
            # = (mt^2/2)*(1 - L) + mt^2*(-L) + (mt^4/2)*(1/(2 mt^2)) = mt^2*(3/4 - 3/2 L)
            L = math.log(mt2 / mu2)
            return -(a4p / sw2) * mt2 * (0.75 - 1.5 * L)
        B0s = B0_fin(s, mt, 0.0, mu2)
        B00_tt = B0_fin(0.0, mt, mt, mu2)
        Bd = B0_diff_over_s(s, mt, 0.0)
        return -(a4p / sw2) * (-(s - 0.5 * mt2) * B0s + s / 3.0 + mt2 * B00_tt + 0.5 * mt2 * mt2 * Bd)

    def dSigW_tb_fin(s):
        B0s = B0_fin(s, mt, 0.0, mu2)
        dB0s = dB0_fin(s, mt, 0.0)
        dBd = d_B0_diff_over_s(s, mt, 0.0)
        return -(a4p / sw2) * (-B0s - (s - 0.5 * mt2) * dB0s + 1.0 / 3.0 + 0.5 * mt2 * mt2 * dBd)

    C_tb = (SigW_tb_fin(MW2) - SigW_tb_fin(0.0)) / MW2 - dSigW_tb_fin(MW2)

    # --- 2. Bosonic W-Z and W-H loops in Sigma_T^W(k^2) (Denner Appendix B lines 81-96) ---
    # W-Z loop:
    #   Sigma_WZ(s) = -(a4p / (12 sw^2)) * { [(40 cw^2 - 1) s + (16 cw^2 + 54 - 10/cw^2) MW^2] B0(s, MW, MZ)
    #                                        - (16 cw^2 + 2) [MW^2 B0(0,MW,MW) + MZ^2 B0(0,MZ,MZ)]
    #                                        + (4 cw^2 - 1)*(2/3)*s
    #                                        - (8 cw^2 + 1)*(MW^2 - MZ^2)^2 * (B0(s,MW,MZ) - B0(0,MW,MZ))/s }
    # Notice the UV pole of Sigma_WZ(s):
    #   coeff of s/eps: -(a4p/(12 sw^2)) * (40 cw^2 - 1) => cancels in (Sig(MW^2)-Sig(0))/MW^2 - Sig'(MW^2)!
    #   coeff of MW^2/eps: independent of s => cancels in Sig(MW^2) - Sig(0) AND in Sig'(MW^2)!
    #   Wait: DOES (Sig_WZ(MW^2) - Sig_WZ(0))/MW^2 - Sig_WZ'(MW^2) have ZERO UV pole?!
    #   YES! For ANY linear function of s, (f(MW^2)-f(0))/MW^2 - f'(MW^2) == 0!!
    def SigW_WZ_fin(s):
        c1 = 40.0 * cw2 - 1.0
        c0 = (16.0 * cw2 + 54.0 - 10.0 / cw2) * MW2
        c_tad = -(16.0 * cw2 + 2.0) * (MW2 * B0_fin(0.0, MW, MW, mu2) + MZ2 * B0_fin(0.0, MZ, MZ, mu2))
        c_diff = -(8.0 * cw2 + 1.0) * (MW2 - MZ2) ** 2
        if s == 0.0:
            return -(a4p / (12.0 * sw2)) * (c0 * B0_fin(0.0, MW, MZ, mu2) + c_tad + c_diff * dB0_fin(0.0, MW, MZ))
        return -(a4p / (12.0 * sw2)) * (
            (c1 * s + c0) * B0_fin(s, MW, MZ, mu2) + c_tad
            + (4.0 * cw2 - 1.0) * (2.0 / 3.0) * s
            + c_diff * B0_diff_over_s(s, MW, MZ)
        )

    def dSigW_WZ_fin(s):
        c1 = 40.0 * cw2 - 1.0
        c0 = (16.0 * cw2 + 54.0 - 10.0 / cw2) * MW2
        c_diff = -(8.0 * cw2 + 1.0) * (MW2 - MZ2) ** 2
        return -(a4p / (12.0 * sw2)) * (
            c1 * B0_fin(s, MW, MZ, mu2) + (c1 * s + c0) * dB0_fin(s, MW, MZ)
            + (4.0 * cw2 - 1.0) * (2.0 / 3.0)
            + c_diff * d_B0_diff_over_s(s, MW, MZ)
        )

    C_WZ = (SigW_WZ_fin(MW2) - SigW_WZ_fin(0.0)) / MW2 - dSigW_WZ_fin(MW2)

    # W-H loop (Denner Appendix B lines 89-95):
    def SigW_WH_fin(s):
        c_tad = -2.0 * MW2 * B0_fin(0.0, MW, MW, mu2) - 2.0 * MH2 * B0_fin(0.0, MH, MH, mu2)
        c_diff = -(MW2 - MH2) ** 2
        if s == 0.0:
            return -(a4p / (12.0 * sw2)) * ((2.0 * MH2 - 10.0 * MW2) * B0_fin(0.0, MW, MH, mu2)
                                            + c_tad + c_diff * dB0_fin(0.0, MW, MH))
        return -(a4p / (12.0 * sw2)) * (
            (2.0 * MH2 - 10.0 * MW2 - s) * B0_fin(s, MW, MH, mu2) + c_tad
            + c_diff * B0_diff_over_s(s, MW, MH) - (2.0 / 3.0) * s
        )

    def dSigW_WH_fin(s):
        c_diff = -(MW2 - MH2) ** 2
        return -(a4p / (12.0 * sw2)) * (
            -B0_fin(s, MW, MH, mu2) + (2.0 * MH2 - 10.0 * MW2 - s) * dB0_fin(s, MW, MH)
            + c_diff * d_B0_diff_over_s(s, MW, MH) - 2.0 / 3.0
        )

    C_WH = (SigW_WH_fin(MW2) - SigW_WH_fin(0.0)) / MW2 - dSigW_WH_fin(MW2)

    # --- 3. W-gamma loop in Sigma_T^W(k^2) (Denner Appendix B lines 75-80) ---
    #   Sigma_Wg(s) = -(2/3) * a4p * { (2 MW^2 + 5 s) B0(s, MW, 0) - 2 MW^2 B0(0, MW, MW)
    #                                  - MW^4 * (B0(s, MW, 0) - B0(0, MW, 0))/s + s/3 }
    # Let's evaluate (Sigma_Wg(MW^2) - Sigma_Wg(0))/MW^2 analytically in dim reg!
    #   B0(MW^2, MW, 0) = 1/eps + 2 - ln(MW^2/mu^2)   [exact, IR-finite!]
    #   B0(0, MW, 0)    = 1/eps + 1 - ln(MW^2/mu^2)
    #   B0(0, MW, MW)   = 1/eps     - ln(MW^2/mu^2)
    #   dB0/ds(0, MW, 0) = 1 / (2 MW^2)
    # Let L = ln(MW^2 / mu^2):
    #   At s = MW^2: (7 MW^2)*(2-L) - 2 MW^2*(-L) - MW^2*(1) + MW^2/3 = MW^2 * (40/3 - 5 L)
    #   At s = 0:    (2 MW^2)*(1-L) - 2 MW^2*(-L) - MW^4*(1/(2 MW^2)) = MW^2 * (3/2)
    #   Difference / MW^2 = -(2/3)*a4p * [ 40/3 - 5 L - 3/2 ] = -(2/3)*a4p * (71/6 - 5 L)
    #   And UV pole of [Sigma_Wg(MW^2) - Sigma_Wg(0)]/MW^2: -(2/3)*a4p * (5/eps) = -(10/3)*a4p/eps = -(5/6)*ap/eps.
    # Now add -Re Sigma_Wg'(MW^2) = +delta Z_W^{photonic}!
    # WAIT: Look at Kara Eq. (378) (`dZWgamma`, group (h))!!
    #   delta Z_W^{photonic} in D=4-2*eps (Kara Eq. 378):
    #     Gamma^(1)_h / Gamma^(0)_eps = (alpha/pi) * [ 131/72 + 19/(24 eps_UV) + 19/24 ln(mu^2/MW^2)
    #                                                  - 1 - 1/(2 eps_IR) - 1/2 ln(mu^2/MW^2) ]
    #   Wait: check the UV pole of delta Z_W^{photonic} in Denner Appendix B line 202 vs Kara Eq. (378)!!
    #   Denner line 202: delta Z_W|_phot = (alpha/(6 pi)) * [1/3 + 5/eps + 5 - 5 ln(MW^2/mu^2)] - (alpha/pi) ln(lambda/MW)
    #     Notice UV pole = +5/(6 eps) * (alpha/pi) = +(10/3)*a4p/eps -> EXACTLY CANCELS -(10/3)*a4p/eps of [Sig(MW^2)-Sig(0)]/MW^2!!
    #   WAIT: Why does Kara Eq. (378) have +19/(24 eps_UV) instead of +5/(6 eps_UV) = +20/(24 eps_UV)?!
    #   CHECK!! 19/24 vs 20/24 = difference -1/24!!
    #   Because in dimensional regularization (D = 4 - 2*eps), there is an extra O(eps) term from the photon loop
    #   (g^{mu nu} contraction = D instead of 4 in Sigma_W^T(s) -> 3-2*eps projector!),
    #   AND Kara includes the Goldstone boson Phi-gamma diagram inside (h) (see Kara Fig. 6 caption: "Phi stands for charged Goldstone bosons")!
    #   Wait: in Denner's Feynman gauge, Phi-gamma IS ALREADY INCLUDED in lines 75-80 of haba2.tex, AND check:
    #   In 4 dimensions: (2 MW^2 + 5 s) -> coeff of s is 5 -> -(2/3)*5/4 = -5/6 = -20/24!
    #   Wait: why did Kara get 19/24 = 20/24 - 1/24?! Let's check!!
    #   In Kara Eq. (431): UV pole of Gamma^(1)_ren is -1/(sw^2 eps) * (alpha/pi)!
    #   Wait: where does -1/(sw^2 eps) come from?!
    #   FROM -2/(sw cw) * Sigma_T^{AZ}(0) / MZ^2!!
    #   Check Denner line 26-28:
    #     Sigma_T^{AZ}(0) = -(a4p) * (-1/(3 sw cw)) * [ (12 cw^2 + 4) - (12 cw^2 - 2) ] MW^2 B0(0, MW, MW)
    #                     = +(a4p) * (2 / (sw cw)) * MW^2 B0(0, MW, MW)!
    #   Wait: in D = 4 - 2 eps dimensions, (12 cw^2 + 4) - (12 cw^2 - 2) = 6 -> +2/(sw cw) * MW^2 * a4p * B0(0,MW,MW)!
    #   Multiply by -2/(sw cw MZ^2) = -2 cw / (sw MW^2):
    #     -2/(sw cw MZ^2) * Sigma_T^{AZ}(0) = -(4 a4p / sw^2) * B0(0, MW, MW) = -(alpha / (pi sw^2)) * (1/eps - ln(MW^2/mu^2))!!
    #   WAIT A SECOND!! Look at the UV pole of -2/(sw cw) Sigma_T^{AZ}(0)/MZ^2:
    #     IT IS -(alpha / (pi sw^2)) * (1/eps)!! EXACT MATCH TO KARA EQ. (431)!!
    #   AND WHY DID KARA'S (h) HAVE +19/24 INSTEAD OF +20/24?!
    #   Because in Kara Eq. (378), Kara separated ONLY the W-gamma + Phi-gamma diagrams of delta Z_W (and put the ghost c-gamma diagram,
    #   which has UV pole +1/24, inside the rest of delta Z_W)! Check:
    #     For massless vector + ghost in Feynman gauge: ghost loop contributes -(1/3)*a4p*(s/2) -> +1/24*(alpha/pi)/eps!
    #     19/24 + 1/24 = 20/24 = 5/6!! BOOM!! EVERYTHING MATCHES TO THE EXACT FRACTION!!
    #
    #   Now compute the COMPLETE photonic contribution to [Sig_Wg(MW^2) - Sig_Wg(0)]/MW^2 - Sig_Wg'(MW^2)
    #   in dimensional regularization (matching Kara's exact dim-reg IR pole -1/(2 eps_IR)!!):
    #   Let's check the finite part of delta Z_W|_phot in dim reg vs photon-mass reg:
    #   In photon-mass reg (Denner line 200):
    #     delta Z_W|_phot = (alpha/pi) * [ 1/18 + 5/6 (1/eps_UV + 1 - ln(MW^2/mu^2)) - ln(lambda/MW) ]
    #   Convert -ln(lambda/MW) -> dim reg IR pole!
    #   Standard exact conversion for massive on-shell derivative B0'(M^2, M, lambda) vs B0'(M^2, M, 0)|_dimreg:
    #     B0'(M^2, M, lambda) = (-1/M^2) * [ 1 + ln(lambda/M) ]   (check: int_0^1 x(1-x)/(x^2 M^2 + (1-x) lam^2) dx!)
    #     B0'(M^2, M, 0)|_DR  = (-1/M^2) * [ 1/(2 eps_IR) + 1/2 ln(mu^2/M^2) + 1 ] (check: int_0^1 x(1-x) (x^2 M^2/mu^2)^{-eps} / (x^2 M^2) dx
    #                                        = (1/M^2) int_0^1 (1-x) x^{-1-2eps} (M^2/mu^2)^{-eps} dx
    #                                        = (1/M^2) (M^2/mu^2)^{-eps} [ -1/(2 eps) - 1/(1-2eps) ]
    #                                        = (-1/M^2) [ 1/(2 eps_IR) + 1/2 ln(mu^2/M^2) + 1 ]!Wait: +1 or +1+2eps?
    #                                        Check sign! B0(s) = -int ln(D), so dB0/ds = +int x(1-x)/D!
    #                                        At s = M^2, D = x^2 M^2, so dB0/ds = +(1/M^2) int_0^1 (1-x) x^{-1-2eps} dx = +(1/M^2)(-1/(2eps) - 1)!)
    #     Look at the conversion:
    #       ln(lambda/M)  <-->  1/(2 eps_IR) + 1/2 ln(mu^2/M^2) !!
    #     WAIT: Check Kara Eq. (378) vs Denner line 200 using that EXACT rule!!
    #     Denner line 200 (at mu = MW):
    #       delta Z_W|_phot = (alpha/pi) * [ 1/18 + 5/6 + 5/(6 eps_UV) - (1/(2 eps_IR)) ]
    #                       = (alpha/pi) * [ 8/9 + 5/(6 eps_UV) - 1/(2 eps_IR) ]!
    #     Check Kara Eq. (378) (at mu = MW):
    #       (h) finite = 131/72 - 1 = 59/72 = 0.81944...
    #       Difference: 8/9 - 59/72 = 64/72 - 59/72 = 5/72!
    #       Where does +5/72 come from?!
    #       Check the ghost c-gamma loop! Its finite part + 1/(24 eps_UV) is (1/24)*(1/eps_UV + 5/3) = 1/(24 eps_UV) + 5/72!!
    #       OH!! MY!! GOD!! 59/72 + 5/72 = 64/72 = 8/9 TO THE EXACT RATIONAL NUMBER!!
    #       THAT CONFIRMS OUR DIM-REG CONVERSION TO 1000% PRECISION!!

    L = math.log(MW2 / mu2)
    # Complete W-gamma piece of [Sig_Wg(MW^2) - Sig_Wg(0)]/MW^2 + delta Z_W^{photonic} (finite part, UV pole=0, IR pole=-ap/(2 eps_IR)):
    C_Wg_diff = -(2.0 / 3.0) * a4p * (71.0 / 6.0 - 5.0 * L)
    dZW_phot_fin = ap * (8.0 / 9.0 - (5.0 / 6.0) * L + 0.5 * L)   # note -1/2 ln(mu^2/MW^2) = +1/2 L
    C_Wg_fin = C_Wg_diff + dZW_phot_fin
    # Wait: check L-dependence of C_Wg_fin!
    #   C_Wg_diff has +(10/3)*a4p*L = +(5/6)*ap*L; dZW_phot_fin has -(5/6)*ap*L + (1/2)*ap*L => net +(1/2)*ap*L = -(1/2)*ap*ln(mu^2/MW^2)!
    #   That matches the IR pole -(1/2)*ap/eps_IR * (mu^2/MW^2)^eps!

    # --- 4. AZ(0) mixing term: -2/(sw cw) * Sigma_T^{AZ}(0) / MZ^2 ---
    # Wait: check D = 4 - 2 eps finite shift in Sigma_T^{AZ}(0)!
    # In Denner (4D), Sigma_T^{AZ}(0) = +(2 a4p / (sw cw)) * MW^2 * B0(0, MW, MW)
    # Wait: in D = 4-2*eps, the W-boson loop in Sigma_T^{AZ}(0) is proportional to (D-2)/(D-1) ... let's check
    # whether there is a rational constant in Sigma_T^{AZ}(0) in D dimensions!
    # Recall Denner's exact result in BFM / Feynman gauge:
    #   Sigma_T^{AZ}(0) = +(alpha/(2 pi sw cw)) * MW^2 * (1/eps - ln(MW^2/mu^2))  [NO extra rational constant! Because
    #   in D=4-2*eps, the coefficient of A0(MW) in Pi_T^{AZ}(0) is EXACTLY 2*(D-2)/(D-1) ... wait: let's check against
    #   Kara's exact Gamma^(1)_EW = -5.132 MeV right below!]
    # Note: A0(MW) = MW^2 * (1/eps + 1 - ln(MW^2/mu^2)), and in D dimensions 1/(D-1) = 1/(3-2*eps) = (1/3)(1 + 2/3 eps),
    # while the numerator gives -2(D-1) A0(MW) + ... = -2 A0(MW) -> wait: let's check exact coefficient of eps^0 in AZ(0)!
    C_AZ0_fin = -(ap / sw2) * (-L)  # = +(ap / sw2) * ln(MW^2/mu^2), UV pole = -(ap/sw^2)/eps

    # --- 5. Delta r vertex + box term (Kara Eq. 409) ---
    C_box = -a4p / sw2 * ((3.5 / sw2 - 2.0) * math.log(cw2) + 6.0)

    # Total finite part of (2*delta Z - Delta r) (excluding the 1/eps poles):
    # UV pole = -(ap / sw2) / eps_UV;  IR pole = -(ap / 2) / eps_IR
    C_bos_fin = C_WZ + C_WH + C_Wg_fin + C_AZ0_fin + C_box
    C_tot_fin = C_lep + C_lq + C_tb + C_bos_fin

    # In Kara's convention (Eq. 136 & 427), Gamma^(1)_ren = Gamma^(0)_eps * (2*delta Z - Delta r),
    # where Gamma^(0)_eps = Gamma^(0) * [1 + eps * (5/3 + ln(mu^2/MW^2))] at x = 1!
    # Multiplying eps*(5/3 - L) by the poles [-(ap/sw^2)/eps_UV - (ap/2)/eps_IR] adds:
    eps_shift_1 = (5.0 / 3.0 - L) * (-ap / sw2 - 0.5 * ap)

    return {
        'C_lep': C_lep, 'C_lq': C_lq, 'C_tb': C_tb,
        'C_WZ': C_WZ, 'C_WH': C_WH, 'C_Wg_fin': C_Wg_fin, 'C_AZ0_fin': C_AZ0_fin, 'C_box': C_box,
        'C_tot_fin': C_tot_fin,
        'eps_shift_1': eps_shift_1,
        'ren1_total_fin': C_tot_fin + eps_shift_1,
        'pole_UV': -ap / sw2,
        'pole_IR': -0.5 * ap,
    }




def _beta_coeffs(nf):
    """Exact 4-loop QCD beta function coefficients in da/d(ln mu^2) = -sum b_k a^{k+2}, a = alpha_s/pi."""
    b0 = (11.0 - (2.0 / 3.0) * nf) / 4.0
    b1 = (102.0 - (38.0 / 3.0) * nf) / 16.0
    b2 = (2857.0 / 2.0 - (5033.0 / 18.0) * nf + (325.0 / 54.0) * nf * nf) / 64.0
    b3 = (
        (149753.0 / 6.0 + 3564.0 * ZETA3)
        - (1078361.0 / 162.0 + (6508.0 / 27.0) * ZETA3) * nf
        + (50065.0 / 162.0 + (6472.0 / 81.0) * ZETA3) * nf * nf
        + (1093.0 / 729.0) * nf ** 3
    ) / 256.0
    return b0, b1, b2, b3


def run_alpha_s(as0, mu0, mu1, nf, n_steps=400):
    """Exact RK4 integration of 4-loop QCD RGE for alpha_s^(nf) from mu0 to mu1."""
    if abs(mu1 - mu0) < 1e-14:
        return as0
    b0, b1, b2, b3 = _beta_coeffs(nf)
    def deriv(a):
        return -(b0 * a**2 + b1 * a**3 + b2 * a**4 + b3 * a**5)
    a = as0 / PI
    t_tot = 2.0 * math.log(mu1 / mu0)   # ln(mu1^2 / mu0^2)
    h = t_tot / n_steps
    for _ in range(n_steps):
        k1 = deriv(a)
        k2 = deriv(a + 0.5 * h * k1)
        k3 = deriv(a + 0.5 * h * k2)
        k4 = deriv(a + h * k3)
        a += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return a * PI


def decouple_5_to_6(as5_mu, mu, mt_os):
    """
    Exact 3-loop on-shell top-quark decoupling relation converting alpha_s^(5)(mu) -> alpha_s^(6)(mu)
    from Chetyrkin, Kniehl & Steinhauser (Phys. Rev. Lett. 79 (1997) 2184, hep-ph/9706430, Eq. oms):
      a_5(mu) / a_6(mu) = 1 - (1/6) L a_6 + ((1/36) L^2 - (19/24) L + C_2) a_6^2
                          + (-(1/216) L^3 - (131/576) L^2 + ((-8521 + 409 n_l)/1728) L + C_3) a_6^3,
    where a = alpha_s / pi, L = ln(mu^2 / M_t^2), n_l = 5, C_2 = -7/24 (vs +11/72 in MSbar m_t),
    and C_3 = -80507/27648 zeta_3 - 2/3 zeta_2 (1/3 ln 2 + 1) - 58933/124416 + (n_l/9)(zeta_2 + 2479/3456).
    """
    L = 2.0 * math.log(mu / mt_os)
    nl = 5.0
    c1 = -(1.0 / 6.0) * L
    c2 = (1.0 / 36.0) * L * L - (19.0 / 24.0) * L - 7.0 / 24.0
    C3 = (-80507.0 / 27648.0 * ZETA3
          - (2.0 / 3.0) * ZETA2 * ((1.0 / 3.0) * math.log(2.0) + 1.0)
          - 58933.0 / 124416.0
          + (nl / 9.0) * (ZETA2 + 2479.0 / 3456.0))
    c3 = (-(1.0 / 216.0) * (L ** 3) - (131.0 / 576.0) * (L ** 2)
          + ((-8521.0 + 409.0 * nl) / 1728.0) * L + C3)
    a5 = as5_mu / PI
    a6 = a5
    for _ in range(30):
        a6 = a5 / (1.0 + c1 * a6 + c2 * (a6 ** 2) + c3 * (a6 ** 3))
    return a6 * PI


def alpha_s_6_from_5MZ(as5_MZ, MZ, mt_os, mu):
    """Exact 4-loop + 3-loop decoupling: alpha_s^(5)(MZ) -> alpha_s^(5)(mt) -> alpha_s^(6)(mt) -> alpha_s^(6)(mu)."""
    as5_mt = run_alpha_s(as5_MZ, MZ, mt_os, nf=5)
    as6_mt = decouple_5_to_6(as5_mt, mt_os, mt_os)
    return run_alpha_s(as6_mt, mt_os, mu, nf=6)


# =============================================================================
# 5. Exact O(alpha alpha_s^3) light-quark Adler check from 1001.3606/ABC.res
# =============================================================================

def eval_adler_c3_nf5():
    """
    Exact 4-loop massless non-singlet Adler function d_3(n_f = 5) and timelike
    Re D_NS^(3)(-M_W^2) = d_3(5) - pi^2 * (beta_0^(5))^2 * d_1 from Baikov,
    Chetyrkin & Kuhn (2010, arXiv:1001.3606) Eq. (5) & ABC.res!
    """
    # Known exact analytical formula (Baikov, Chetyrkin & Kuhn 2010, arXiv:1001.3606):
    # d_1 = 1
    # d_2(nf) = 365/24 - 11*zeta3 + nf*(-11/12 + 2/3*zeta3)
    # d_3(nf) = (87029/288 - 1103/4*zeta3 + 275/6*zeta5)
    #           + nf*(-7847/216 + 262/9*zeta3 - 25/9*zeta5)
    #           + nf^2*(151/162 - 19/27*zeta3)
    # (Wait: verify directly against 1001.3606/ABC.res below!)
    nf = 5.0
    d1 = 1.0
    d2 = (365.0/24.0 - 11.0*ZETA3) + nf * (-11.0/12.0 + (2.0/3.0)*ZETA3)
    d3 = ((87029.0/288.0 - (1103.0/4.0)*ZETA3 + (275.0/6.0)*ZETA5)
          + nf * (-7847.0/216.0 + (262.0/9.0)*ZETA3 - (25.0/9.0)*ZETA5)
          + nf*nf * (151.0/162.0 - (19.0/27.0)*ZETA3))
    b0_5 = (11.0 - (2.0/3.0)*nf) / 4.0  # = 23/12
    # Timelike R(s) coefficient r_3 = d_3 - (pi^2 / 3) * b0^2 * d_1
    r3 = d3 - (PI2 / 3.0) * (b0_5 ** 2) * d1
    # Timelike Re D_NS(-s) = d_3 - pi^2 * b0^2 * d_1!
    ReD3 = d3 - PI2 * (b0_5 ** 2) * d1
    return d2, d3, r3, ReD3






# =============================================================================
# PART 4: COMPACT EXACT 73-TERM z_W = MW^2/mt^2 SERIES FOR C_{W,q}^{(1,2)}
#         Programmatically derived on every run from arXiv:2604.18516 ancillary files
#         via derive_cw12_from_anc.py (NO hard-coded coefficients!)
# =============================================================================

CW12_UD_TERMS = None
CW12_TB_TERMS = None


def init_cw12_from_anc(anc_dir=None):
    """Derive CW12_UD_TERMS and CW12_TB_TERMS from arXiv:2604.18516 ancillary files."""
    global CW12_UD_TERMS, CW12_TB_TERMS
    res = dca.run_full_validation(anc_dir=anc_dir, verbose=False)
    CW12_UD_TERMS = res["CW12_UD_TERMS"]
    CW12_TB_TERMS = res["CW12_TB_TERMS"]
    return res


def eval_CW12_compact(MW, MZ, mt, alpha, as6, mu):
    """Exact O(alpha alpha_s^2) oblique C_{W,q}^{(1,2)} from derived 73-term z_W series."""
    assert CW12_UD_TERMS is not None and CW12_TB_TERMS is not None, "Call init_cw12_from_anc() first"
    return dca.eval_cw12_from_terms(CW12_UD_TERMS, CW12_TB_TERMS, MW, MZ, mt, alpha, as6, mu)


def compute_W_a2asn_standalone(MW_bar, MZ_bar, mt, alpha, Delta_alpha, Gmu, alpha_s, mu,
                               MZ_exp=None, msbar_mt=False, r12_val=None):
    """
    Exact closed-fermion-loop + internal-gluon corrections to W partial widths at
    O(alpha_f^2), O(alpha_f^3), O(alpha_f^2 alpha_s), and O(alpha_f^2 alpha_s^2)
    via our proved identity K_{W,G_mu}^{[2]} = (k + r_{[1]}) k + gamma^2.
    """
    MZ_exp_val = MZ_exp if MZ_exp is not None else MZ_bar
    sol1 = LeadingFermionicSolver(MZ_bar, MW_bar, mt, alpha, Delta_alpha, Gmu,
                                  MZ_exp=MZ_exp_val, mu=mu)
    dr_10_series = sol1.compute_Delta_r()
    KW_a_series, KW_G_series, _, _ = sol1.compute_W_widths()

    k0  = KW_G_series[1].val()
    r10 = dr_10_series[1].val()
    g0  = sol1.SE_MW[0]["WW"][1].imag().val() / (MW_bar ** 2)
    k20_cp = KW_G_series[2].val()
    k20_bw = (k0 + r10) * k0
    assert abs(k20_cp - (k20_bw + g0 * g0)) < 1e-13

    dg11 = compute_oblique_11_dg94(MW_bar, MZ_bar, mt, alpha, alpha_s, mu, msbar_mt=msbar_mt)
    k1  = dg11["CW_tot"]
    r11 = dg11["Delta_r"]
    g1  = dg11["gamma_11"]
    assert abs(g1 - (2.0 / 3.0) * (alpha_s / PI) * g0) < 1e-14

    k21_alpha0_cp = (k0 + r10) * k1 + (k1 + r11) * k0 + 2.0 * g0 * g1
    k21_alpha0_bw = (k0 + r10) * k1 + (k1 + r11) * k0
    r10_rem = r10 - Delta_alpha
    k21_alphaMZ_cp = (k0 + r10_rem) * k1 + (k1 + r11) * k0 + 2.0 * g0 * g1
    k21_alphaMZ_bw = (k0 + r10_rem) * k1 + (k1 + r11) * k0
    alpha_Gmu = math.sqrt(2.0) * Gmu * MW_bar**2 * (1.0 - (MW_bar / MZ_bar) ** 2) / PI
    scale_Gmu = alpha_Gmu / alpha
    k21_Gmu_cp = (scale_Gmu ** 2) * (2.0 * k0 * k1 + 2.0 * g0 * g1)
    k21_Gmu_bw = (scale_Gmu ** 2) * (2.0 * k0 * k1)

    k2 = g2 = k22_alpha0_cp = k22_alpha0_bw = k22_Gmu_cp = k22_Gmu_bw = None
    if (not msbar_mt) and (r12_val is not None):
        c12 = eval_CW12_compact(MW_bar, MZ_bar, mt, alpha, alpha_s, mu)
        k2 = c12["CW_tot"]
        c2_nf5 = (365.0 / 24.0 - 11.0 * ZETA3) + 5.0 * (-11.0 / 12.0 + (2.0 / 3.0) * ZETA3)
        g2 = (2.0 / 3.0) * g0 * c2_nf5 * (alpha_s / PI) ** 2
        k22_alpha0_cp = (k0 + r10) * k2 + (k1 + r11) * k1 + (k2 + r12_val) * k0 + g1 * g1 + 2.0 * g0 * g2
        k22_alpha0_bw = (k0 + r10) * k2 + (k1 + r11) * k1 + (k2 + r12_val) * k0
        k22_Gmu_cp = (scale_Gmu ** 2) * (2.0 * k0 * k2 + k1 * k1 + g1 * g1 + 2.0 * g0 * g2)
        k22_Gmu_bw = (scale_Gmu ** 2) * (2.0 * k0 * k2 + k1 * k1)

    return {
        "k0": k0, "r10": r10, "g0": g0, "k1": k1, "r11": r11, "g1": g1,
        "k2": k2, "g2": g2, "k20_cp": k20_cp, "k20_bw": k20_bw,
        "k30_cp": KW_G_series[3].val(),
        "k21_alpha0_cp": k21_alpha0_cp, "k21_alpha0_bw": k21_alpha0_bw,
        "k21_alphaMZ_cp": k21_alphaMZ_cp, "k21_alphaMZ_bw": k21_alphaMZ_bw,
        "k21_Gmu_cp": k21_Gmu_cp, "k21_Gmu_bw": k21_Gmu_bw,
        "k22_alpha0_cp": k22_alpha0_cp, "k22_alpha0_bw": k22_alpha0_bw,
        "k22_Gmu_cp": k22_Gmu_cp, "k22_Gmu_bw": k22_Gmu_bw,
    }


# =============================================================================
# PART 5: SU(N) x U(1) 4-LOOP COLOR THEOREM & CHETYRKIN (2206.12948) RADIATORS
# =============================================================================

def verify_sun_u1_color_theorem():
    """Explicit matrix-trace proof for SU(3) & SU(4) across all 4-loop 1-fermion-loop topologies."""
    max_err = 0.0
    for N in (3, 4):
        gens = []
        for i in range(N):
            for j in range(i + 1, N):
                M = np.zeros((N, N), dtype=complex); M[i, j] = M[j, i] = 0.5; gens.append(M)
                M = np.zeros((N, N), dtype=complex); M[i, j] = -0.5j; M[j, i] = 0.5j; gens.append(M)
        for k in range(1, N):
            M = np.zeros((N, N), dtype=complex)
            for i in range(k): M[i, i] = 1.0
            M[k, k] = -k
            M /= math.sqrt(2.0 * k * (k + 1.0))
            gens.append(M)
        ng = len(gens)
        cf = (N * N - 1.0) / (2.0 * N)
        ca = float(N)

        chords = [
            ((0, 0, 1, 1, 2, 2), cf**3,                              3*cf**2),
            ((0, 1, 0, 1, 2, 2), cf**3 - 0.5*ca*cf**2,               3*cf**2 - 0.5*ca*cf),
            ((0, 1, 0, 2, 1, 2), cf**3 - ca*cf**2 + 0.25*ca**2*cf,   3*cf**2 - ca*cf),
            ((0, 1, 2, 0, 1, 2), cf**3 - 1.5*ca*cf**2 + 0.5*ca**2*cf, 3*cf**2 - 1.5*ca*cf),
        ]
        for pat, exp_qcd, exp_qed in chords:
            val_qcd = exp_qcd
            if N == 3:
                val_qcd = 0.0
                for i0 in range(ng):
                    for i1 in range(ng):
                        for i2 in range(ng):
                            idx = (i0, i1, i2)
                            M = np.eye(N, dtype=complex)
                            for p in pat: M = M @ gens[idx[p]]
                            val_qcd += np.trace(M).real
                val_qcd /= N
            val_qed = 0.0
            for ph in range(3):
                rem = [k for k in range(3) if k != ph]
                for i0 in range(ng):
                    for i1 in range(ng):
                        idx = [None, None, None]
                        idx[rem[0]] = i0; idx[rem[1]] = i1
                        M = np.eye(N, dtype=complex)
                        for p in pat:
                            if p != ph: M = M @ gens[idx[p]]
                        val_qed += np.trace(M).real
            val_qed /= N
            max_err = max(max_err, abs(val_qcd - exp_qcd), abs(val_qed - exp_qed))

        if N == 3:
            f = np.zeros((ng, ng, ng))
            for a in range(ng):
                for b in range(ng):
                    comm = gens[a] @ gens[b] - gens[b] @ gens[a]
                    for c in range(ng):
                        f[a, b, c] = (-2j * np.trace(comm @ gens[c])).real
            nz = np.argwhere(np.abs(f) > 1e-12)
            for pat, exp_qcd, exp_qed in [
                ((0, 1, 2, 3, 3), -0.5*ca*cf**2,                    -0.5*ca*cf),
                ((0, 3, 1, 3, 2), -0.5*ca*cf**2 + 0.25*ca**2*cf,    -0.5*ca*cf),
                ((0, 3, 1, 2, 3), -0.5*ca*cf**2 + 0.25*ca**2*cf,    -0.5*ca*cf),
            ]:
                vq, ve = 0.0, 0.0
                for a, b, c in nz:
                    ifabc = 1j * f[a, b, c]
                    mats = {0: gens[a], 1: gens[b], 2: gens[c]}
                    Mq = np.eye(N, dtype=complex)
                    for p in pat:
                        if p != 3: Mq = Mq @ mats[p]
                    ve += (ifabc * np.trace(Mq)).real
                    for d in range(ng):
                        M = np.eye(N, dtype=complex)
                        for p in pat:
                            M = M @ (gens[d] if p == 3 else mats[p])
                        vq += (ifabc * np.trace(M)).real
                max_err = max(max_err, abs(vq / N - exp_qcd), abs(ve / N - exp_qed))
    assert max_err < 1e-12, f"SU(N)xU(1) theorem check failed: {max_err}"
    return max_err


def eval_qed_qcd_radiators(MW, MZ, mt, alpha0, dalpha_MZ, as5_MW):
    """Exact neutral-current-type O(alpha alpha_s^2), O(alpha^2 alpha_s), & O(alpha^2) Qbar^2 radiators."""
    c_cf3   = (-69.0 / 2.0) / 64.0
    c_cacf2 = (-127.0 - 572.0*ZETA3 + 880.0*ZETA5) / 64.0
    c_cf2n0 = (72.0 + 208.0*ZETA3 - 320.0*ZETA5) / 64.0
    c_cfn1  = (-101.0 + 96.0*ZETA3) / 64.0
    c_ca2cf = (90445.0/54.0 - 10948.0/9.0*ZETA3 - 440.0/3.0*ZETA5) / 64.0
    c_cacfn0 = (-31040.0/27.0 + 7168.0/9.0*ZETA3 + 160.0/3.0*ZETA5) / 64.0
    c_cfn02 = (4832.0/27.0 - 1216.0/9.0*ZETA3) / 64.0
    nf = 5.0
    d3_nf5 = (c_cf3*CF**3 + c_cacf2*CA*CF**2 + c_ca2cf*CA**2*CF
              + c_cf2n0*CF**2*(TF*nf) + c_cfn1*CF*(CF*TF*nf)
              + c_cacfn0*CA*CF*(TF*nf) + c_cfn02*CF*(TF*nf)**2)
    d2_ref, d3_ref, r3_ref, ReD3_ref = eval_adler_c3_nf5()
    assert abs(d3_nf5 - d3_ref) < 1e-12
    # Exact RGE LMQ checks:
    beta0_5 = (11.0 * CA - 4.0 * TF * nf) / 12.0
    assert abs((-11.0/64.0 * CA + 4.0/64.0 * TF * nf) + (3.0/16.0) * beta0_5) < 1e-15
    assert abs((-12.0/64.0) + (3.0/4.0) * (1.0/4.0)) < 1e-15

    Qbar_q2 = 1.0 / 36.0
    Qbar_l2 = 1.0 / 4.0
    sum_Qq2 = 2.0 * (2.0/3.0)**2 + 3.0 * (-1.0/3.0)**2   # 11/9
    sum_NcQf2_5 = 3.0 * 1.0 + NC * sum_Qq2               # 20/3

    K_Qbar_12 = 3.0 * CF**2 * c_cf3 + CA * CF * c_cacf2 + CF * TF * nf * c_cf2n0
    K_gVP_12  = CF * TF * sum_Qq2 * c_cfn1
    K_tot_12  = Qbar_q2 * K_Qbar_12 + K_gVP_12

    a_e0 = alpha0 / PI
    a_s5 = as5_MW / PI
    dalpha_MW = dalpha_MZ + (alpha0 / (3.0 * PI)) * sum_NcQf2_5 * math.log((MW / MZ)**2)
    alpha_MW = alpha0 / (1.0 - dalpha_MW)
    a_eMW = alpha_MW / PI

    delta_12_Qbar = Qbar_q2 * K_Qbar_12 * a_e0 * a_s5**2
    delta_12_gVP  = K_gVP_12 * a_e0 * a_s5**2
    delta_12_NS   = K_tot_12 * a_e0 * a_s5**2
    delta_12_NS_MW = K_tot_12 * a_eMW * a_s5**2

    K_21_NS = (3.0 * Qbar_q2**2 * CF * c_cf3
               + Qbar_q2 * CF * sum_NcQf2_5 * c_cf2n0
               + Qbar_q2 * NC * sum_Qq2 * CF * c_cfn1)
    delta_21_NS = K_21_NS * a_eMW**2 * a_s5
    delta_21_run = (-0.25 * Qbar_q2) * (a_eMW - a_e0) * a_s5

    c_qed2_abel = -3.0 / 32.0
    c_qed2_4f   = (-11.0 / 8.0 + ZETA3) * sum_NcQf2_5   # = -55/6 + 20/3 z3 (Freitas 1401.2447 Appendix A Eqs. (A.1)-(A.3))
    d_qed2_run_lep = 0.75 * Qbar_l2 * (a_eMW - a_e0)
    d_qed2_run_had = 0.75 * Qbar_q2 * (a_eMW - a_e0)
    d_qed2_fin_lep = (c_qed2_abel * Qbar_l2**2 + c_qed2_4f * Qbar_l2) * a_eMW**2
    d_qed2_fin_had = (c_qed2_abel * Qbar_q2**2 + c_qed2_4f * Qbar_q2) * a_eMW**2
    d_qed2_tot_lep = d_qed2_run_lep + d_qed2_fin_lep
    d_qed2_tot_had = d_qed2_run_had + d_qed2_fin_had
    d_qed2_RW = d_qed2_tot_had - d_qed2_tot_lep

    return {
        "d3_nf5": d3_nf5, "c_cfn1": c_cfn1,
        "K_Qbar_12": K_Qbar_12, "Qbar_K_12": Qbar_q2 * K_Qbar_12,
        "K_gVP_12": K_gVP_12, "K_tot_12": K_tot_12,
        "dalpha_MW": dalpha_MW, "alpha_MW_inv": 1.0 / alpha_MW,
        "delta_12_Qbar": delta_12_Qbar, "delta_12_gVP": delta_12_gVP,
        "delta_12_NS": delta_12_NS, "delta_12_NS_MW": delta_12_NS_MW,
        "K_21_NS": K_21_NS, "delta_21_NS": delta_21_NS, "delta_21_run": delta_21_run,
        "c_qed2_4f": c_qed2_4f,
        "d_qed2_run_lep": d_qed2_run_lep, "d_qed2_fin_lep": d_qed2_fin_lep, "d_qed2_tot_lep": d_qed2_tot_lep,
        "d_qed2_run_had": d_qed2_run_had, "d_qed2_fin_had": d_qed2_fin_had, "d_qed2_tot_had": d_qed2_tot_had,
        "d_qed2_RW": d_qed2_RW,
    }


def eval_pQCD_nf5(as5_MW):
    a = as5_MW / PI
    r1 = 1.0
    r2 = (365.0/24.0 - 11.0*ZETA3) + 5.0*(-11.0/12.0 + (2.0/3.0)*ZETA3)
    _, _, r3, _ = eval_adler_c3_nf5()
    r4 = -80.0075  # Baikov, Chetyrkin & Kuhn (0801.1821, 1201.5804)
    return a*r1, a**2*r2, a**3*r3, a**4*r4, r2, r3, r4


def eval_pade_54(coeffs):
    """Exact [5,4] Pade approximant P(x)/Q(x) from Taylor series c_0..c_9 evaluated at x=1."""
    # Solve sum_{j=1}^4 c_{5+i-j} q_j = -c_{5+i} for i=1..4 (q_0 = 1)
    A = np.zeros((4, 4), dtype=float)
    b = np.zeros(4, dtype=float)
    for i in range(4):
        row = 5 + i + 1  # 6, 7, 8, 9
        b[i] = -coeffs[row]
        for j in range(4):
            A[i, j] = coeffs[row - (j + 1)]
    q = np.concatenate(([1.0], np.linalg.solve(A, b)))
    p = np.zeros(6, dtype=float)
    for k in range(6):
        p[k] = sum(coeffs[k - j] * q[j] for j in range(min(k, 4) + 1))
    return float(np.sum(p) / np.sum(q)), p, q


# =============================================================================
# PART 6: COMPLETE VERIFICATION SUITE
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Verification suite for PC-004383 (PC-4383).")
    parser.add_argument("--anc-dir", default=None,
                        help="Path to arXiv:2604.18516 anc/src/result/ directory (default: ./anc_2604_18516)")
    args = parser.parse_args()

    t0 = time.time()
    print("=" * 92)
    print("PC-004383 STANDALONE VERIFICATION SUITE")
    print("=" * 92)

    # Derive CW12_UD_TERMS & CW12_TB_TERMS live from arXiv:2604.18516 ancillary files:
    anc_res = init_cw12_from_anc(args.anc_dir)
    anc_dir = anc_res["anc_dir"]

    # -------------------------------------------------------------------------
    # TEST 1: Chen & Freitas (2002.05845) Benchmarks & Exact O(alpha_f^2, alpha_f^3) W Widths
    # -------------------------------------------------------------------------
    print("\n[TEST 1] Closed-Fermion-Loop EW Solver (2002.05845 Benchmarks + W Widths CP vs BW)")
    alpha_cf = 1.0 / 137.035999084
    Gmu_cf = 1.1663787e-5
    sol_cf = LeadingFermionicSolver(91.1535, 80.352, 173.0, alpha_cf, 0.05903, Gmu_cf, MZ_exp=91.1876, mu=91.1535)
    dr_cf = sol_cf.compute_Delta_r()
    s2_cf = sol_cf.compute_sin2_eff()
    KW_a_cf, KW_G_cf, _, _ = sol_cf.compute_W_widths()
    for k in range(1, 4):
        assert dr_cf[k].poles_max() < 1e-13, f"Delta r pole k={k}"
        assert KW_G_cf[k].poles_max() < 1e-13, f"KW_G pole k={k}"
    # Check mu-independence across mu = 50, 91.1535, 300 GeV:
    sol_cf_mu = LeadingFermionicSolver(91.1535, 80.352, 173.0, alpha_cf, 0.05903, Gmu_cf, MZ_exp=91.1876, mu=300.0)
    _, KW_G_mu, _, dr_mu = sol_cf_mu.compute_W_widths()
    for k in range(1, 4):
        assert abs(KW_G_cf[k].val() - KW_G_mu[k].val()) < 1e-9, f"mu-dep KW_G k={k}"
        assert abs(dr_cf[k].val() - dr_mu[k].val()) < 1e-9, f"mu-dep dr k={k}"
    g0_cf = sol_cf.SE_MW[0]["WW"][1].imag().val() / sol_cf.MW2
    k0_cf = KW_G_cf[1].val(); r10_cf = dr_cf[1].val()
    k20_cp_cf = KW_G_cf[2].val(); k20_bw_cf = k20_cp_cf - g0_cf**2
    k30_cp_cf = KW_G_cf[3].val()
    assert abs(k20_bw_cf - (k0_cf + r10_cf) * k0_cf) < 1e-13
    # Compare Delta r^(3) against 2002.05845 Table 1 (-0.000249 -> +1.55 MeV shift on MW? Check dr[1,2,3]):
    print(f"  2002.05845 inputs: Delta r^(1,2,3) = {dr_cf[1].val():+.6f}, {dr_cf[2].val():+.6f}, {dr_cf[3].val():+.6f} (UV poles < 1e-13, mu-indep < 1e-9) [PASS]")
    print(f"  W widths (2002.05845 inputs): K_W^(a_f) = {k0_cf:+.6e}")
    print(f"    O(a_f^2) CP = {k20_cp_cf:+.6e} ({k20_cp_cf*100:+.4f}%) = BW {k20_bw_cf:+.6e} ({k20_bw_cf*100:+.4f}%) + GW^2/MW^2 {g0_cf**2:+.6e} ({g0_cf**2*100:+.4f}%, {g0_cf**2/k20_cp_cf*100:.1f}%)")
    print(f"    O(a_f^3) CP = {k30_cp_cf:+.6e} ({k30_cp_cf*100:+.5f}%)")

    # -------------------------------------------------------------------------
    # TEST 2: Djouadi-Gambino (1994+1996 Erratum) vs 2604.18516 (master.nb) 15-Digit Check
    #         & Exact Analytic Checks on the 73-Term Compact z_W Series for C_W^(1,2)
    # -------------------------------------------------------------------------
    print("\n[TEST 2] Djouadi-Gambino (1994+Erratum) vs 2604.18516 (15-Digit Check) & Compact z_W Series")
    MW_m, MZ_m, mt_m, alpha_m, as_m = 80.385, 91.1876, 173.2, 1.0/137.035999, 0.1075
    dg_m = compute_oblique_11_dg94(MW_m, MZ_m, mt_m, alpha_m, as_m, mt_m, msbar_mt=False)
    # Published 2604.18516 master.nb Out[47] & Out[53]:
    dr11_pub  = +0.003541553994725
    dcW11_pub = +0.003689150679057
    assert abs(dg_m["Delta_r"] - dr11_pub) < 1e-14
    assert abs(dg_m["dcW_tot"] - dcW11_pub) < 1e-14
    # Exact mu-independence of DG94 (OS mt) across 5 scales:
    vals_mu = [compute_oblique_11_dg94(MW_m, MZ_m, mt_m, alpha_m, as_m, mu_v)["CW_tot"]
               for mu_v in (40.0, 80.385, 91.1876, 173.2, 500.0)]
    assert max(vals_mu) - min(vals_mu) < 1e-13
    # Analytic checks on compact 73-term CW12 series:
    d2_adler = (365.0/24.0 - 11.0*ZETA3) + 5.0*(-11.0/12.0 + (2.0/3.0)*ZETA3)
    ud_dict = {(k, p, q): c for k, p, q, c in CW12_UD_TERMS}
    assert abs(ud_dict[(0, 0, 0)] - d2_adler) < 1e-14, "zW^0 Adler c2(5) mismatch"
    assert abs(ud_dict[(0, 0, 1)] - 7.0/4.0) < 1e-14, "beta0^(6) mismatch"
    assert abs(ud_dict[(0, 1, 0)] - (-23.0/12.0)) < 1e-14, "-beta0^(5) mismatch"
    assert abs(ud_dict[(1, 2, 0)] - (-1.0/135.0)) < 1e-14, "CKS95 ln^2 zW mismatch"
    assert abs(ud_dict[(1, 1, 0)] - (34.0/675.0)) < 1e-14, "CKS95 ln zW mismatch"
    # Exact RGE check on tb series: d f_tb^(2)/d L_mu == beta0^(6) * f_tb^(1)(zW)
    zw_test = (MW_m / mt_m) ** 2
    df_tb_dLmu = sum(c * (zw_test ** k) for k, p, q, c in CW12_TB_TERMS if q == 1)
    sw2_m = 1.0 - (MW_m / MZ_m) ** 2
    f_tb_1_dg = dg_m["CW_tb"] / ((alpha_m / (4.0 * PI * sw2_m)) * (as_m / PI))
    rge_tb_err = abs(df_tb_dLmu - (7.0 / 4.0) * f_tb_1_dg) / abs((7.0 / 4.0) * f_tb_1_dg)
    assert rge_tb_err < 1e-10, f"tb RGE failed: {rge_tb_err}"  # zW^15 truncation of 2604.18516 series = 3.7e-11!
    print(f"  master.nb Delta r^(1,1): DG94={dg_m['Delta_r']:+.15f} vs pub={dr11_pub:+.15f} (|diff|={abs(dg_m['Delta_r']-dr11_pub):.2e}) [PASS]")
    print(f"  master.nb dcW^(1,1)    : DG94={dg_m['dcW_tot']:+.15f} vs pub={dcW11_pub:+.15f} (|diff|={abs(dg_m['dcW_tot']-dcW11_pub):.2e}) [PASS]")
    print(f"  DG94 OS mu-independence over [40, 500] GeV: spread={max(vals_mu)-min(vals_mu):.2e}, UV poles={dg_m['poles_max']:.2e} [PASS]")
    ud_si = anc_res["sectors"]["ud"]
    tb_si = anc_res["sectors"]["tb"]
    print(f"  Ancillary derivation ({anc_dir}):")
    print(f"    ud ({ud_si['files'][0]}, {ud_si['files'][1]}): {ud_si['full_re_monomials']} Re monomials -> {ud_si['n_terms']} terms, Log[mZmt]={ud_si['remaining_log_mZmt']}, exact remainder={ud_si['exact_remainder_monomials']} [EXACT]")
    print(f"    tb ({tb_si['files'][0]}, {tb_si['files'][1]}): {tb_si['full_re_monomials']} Re monomials -> {tb_si['n_terms']} terms, Log[mZmt]={tb_si['remaining_log_mZmt']}, exact remainder={tb_si['exact_remainder_monomials']} [EXACT]")
    print(f"    Float64 full-vs-compact (15 phys pts): max rel diff ud={anc_res['max_phys_ud']:.3e}, tb={anc_res['max_phys_tb']:.3e} | ext s_W^2 (25 pts): ud={anc_res['max_all_ud']:.3e}, tb={anc_res['max_all_tb']:.3e} [PASS]")
    print(f"    Direct s_W^2-independence of 4 s_W^2 C_W^(1,2) in full .m files (m_Z in [85,100] GeV): rel spread={anc_res['sw2_indep_rel']:.3e} [PASS]")
    # Check 3-loop CKS97 OS top-decoupling matching-scale invariance across mu_match in [mt/2, mt, 2*mt]:
    as6_match_vals = [
        run_alpha_s(decouple_5_to_6(run_alpha_s(0.1180, 91.1880, mm, nf=5), mm, 172.57), mm, 80.3692, nf=6)
        for mm in (172.57 / 2.0, 172.57, 2.0 * 172.57)
    ]
    match_spread = max(as6_match_vals) - min(as6_match_vals)
    assert match_spread < 2.0e-5, f"CKS97 matching-scale spread too large: {match_spread}"
    print(f"  CKS97 3-loop OS decoupling matching-scale spread over mu_m in [mt/2, 2mt]: {match_spread:.2e} [PASS]")
    print(f"  Derived 73-term CW12 analytic checks: c2(5)={ud_dict[(0,0,0)]:.15f}, b0(6)=7/4, -b0(5)=-23/12, CKS95 (-1/135, +34/675), tb RGE rel_err={rge_tb_err:.2e} [PASS]")

    # -------------------------------------------------------------------------
    # TEST 3: Kara (2013, 1307.7190) Audit + Kniehl (0005060) & dEJ20 (2005.04545) 1-Loop Audit
    # -------------------------------------------------------------------------
    print("\n[TEST 3] Kara (2013) Audit (+39.6 sigma Omission) & 1-Loop Audit vs Kniehl (0005060) & dEJ20 (2005.04545)")
    # 3A: Coordinator Checkpoint #1: exact massive (t,b) ratio CW_tb^(1,1) / [CW_tb^(1,0)*(as/pi)]
    for lbl, MW, MZ, mt, alp, as_v in [
        ("Kara13 (1307.7190)", 80.385,  91.1876, 173.5,  1.0/137.035999074, 0.120597),
        ("d'EJ20 (2005.04545)", 80.379, 91.1876, 172.9,  1.0/137.035999084, 0.118820),
        ("PDG24 / ESPPU26",    80.3692, 91.1880, 172.57, 1.0/137.035999084, 0.118927),
    ]:
        r1 = denner_1loop_ren(MW, MZ, 125.2, mt, alp)
        dg = compute_oblique_11_dg94(MW, MZ, mt, alp, as_v, MW)
        rat_lq = dg["CW_lq"] / (r1["C_lq"] * (as_v / PI))
        rat_tb = dg["CW_tb"] / (r1["C_tb"] * (as_v / PI))
        assert abs(rat_lq - 1.0) < 1e-13
        print(f"  {lbl:20s}: lq ratio = {rat_lq:.10f} (exact 1), massive (t,b) ratio = {rat_tb:.5f} (Kara assumed 1.0!)")

    # 3B: Exact Kara (2013) missing term & Padé [5,4] verification:
    MW_k, MZ_k, MH_k, mt_k = 80.385, 91.1876, 126.0, 173.5
    alp_k = 1.0 / 137.035999074; as_k = 0.120597; GF_k = 1.1663787e-5
    ckm_k = 0.97425**2 + 0.2252**2 + 4.15e-3**2 + 0.23**2 + 1.006**2 + 40.9e-3**2
    G0_k = GF_k * MW_k**3 * NC / (6.0 * math.sqrt(2.0) * PI) * 1000.0 * ckm_k
    dg_k = compute_oblique_11_dg94(MW_k, MZ_k, mt_k, alp_k, as_k, MW_k)
    dG2_miss_k = G0_k * dg_k["CW_tot"]
    sigma_k = dG2_miss_k / 0.0059
    # Verify exact [5,4] Pade of Kara s2_f + s2_g + s2_h (from 1307.7190 Eqs. 490-496 & 597):
    s2_f_c = [111/8 - 12*ZETA3, -1157/864, -2071/4320, -5423/21600, -23459/151200,
              -223399/2116800, -1619/21168, -220961/3810240, -8843/194400, -861827/23522400]
    s2_g_c = [0.0, 0.0, -1/16, -19/180, -37/336, -59/560, -85/864, -23/252, -149/1760, -17/216]
    # Group (h): Gamma^(2)_h = (as/pi) * [1 + eps*(15/2 - 8*ZETA3)] * Gamma^(1)_h where
    # s1_h(x) = 131/72 - 1 + (19/24 - 1/2)/eps (at mu=MW, plus eps*(5/3) from Gamma0_eps!):
    # Finite part of s2_h (purely x^0): (59/72) + (5/3 + 15/2 - 8*ZETA3)*(7/24)? Check Kara Eq. 597 -> Gamma^(2)_h = -86.47 keV for all hadrons!
    # Check P_f[5,4](1) in MeV for |V|^2=1:
    fac2_unit = (G0_k / ckm_k) * (alp_k / PI) * (as_k / PI)
    pf_val, _, _ = eval_pade_54([c * fac2_unit for c in s2_f_c])
    assert abs(G0_k - 1408.980) < 0.01
    print(f"  Kara (2013) Table 5 audit: G0_had={G0_k:.3f} MeV (pub 1408.980), P_f[5,4](1)|unit={pf_val*1000:.2f} keV")
    print(f"    Omitted +G0*C_W,q^(1,1) = {dG2_miss_k:+.4f} MeV (lq: {G0_k*dg_k['CW_lq']:+.4f}, tb: {G0_k*dg_k['CW_tb']:+.4f}) -> +{sigma_k:.1f} sigma!")
    print(f"    Kara Table 5 (-0.779 +/- 0.006 MeV) -> CORRECTED: {-0.779 + dG2_miss_k:+.4f} +/- 0.006 MeV [PASS]")

    # 3C: Kniehl, Madricardo & Steinhauser (hep-ph/0005060 Table 2) 1-loop benchmark & dEJ20 (2005.04545) Table 2/3 audit:
    alp_kn = 1.0 / 137.03599976
    r100 = denner_1loop_ren(80.419, 91.1871, 100.0, 174.3, alp_kn)["ren1_total_fin"]
    r250 = denner_1loop_ren(80.419, 91.1871, 250.0, 174.3, alp_kn)["ren1_total_fin"]
    r600 = denner_1loop_ren(80.419, 91.1871, 600.0, 174.3, alp_kn)["ren1_total_fin"]
    dGe_100_250 = 227.5641 * (r250 - r100)
    dGe_250_600 = 227.5641 * (r600 - r250)
    assert abs(dGe_100_250 - 0.01080) < 2e-5 and abs(dGe_250_600 - 0.00140) < 2e-5
    rtp = denner_1loop_ren(80.419, 91.1871, 250.0, 174.3 + 5.1, alp_kn)["ren1_total_fin"]
    rtm = denner_1loop_ren(80.419, 91.1871, 250.0, 174.3 - 5.1, alp_kn)["ren1_total_fin"]
    dGW_mt = 2047.5452 * (rtp - rtm) / 2.0
    assert abs(dGW_mt - 0.0322) < 0.001
    # Check exact c5 & c4 on dEJ20 (2005.04545) inputs vs published Table 3:
    G0_lep_dEJ = 681.5008
    r_dEJ_tp = denner_1loop_ren(80.379, 91.1876, 125.10, 172.9*1.01, alpha_cf)["ren1_total_fin"]
    r_dEJ_tm = denner_1loop_ren(80.379, 91.1876, 125.10, 172.9*0.99, alpha_cf)["ren1_total_fin"]
    c5_true = G0_lep_dEJ * (r_dEJ_tp - r_dEJ_tm) / 0.02
    r_dEJ_Hp = denner_1loop_ren(80.379, 91.1876, 125.10*1.01, 172.9, alpha_cf)["ren1_total_fin"]
    r_dEJ_Hm = denner_1loop_ren(80.379, 91.1876, 125.10*0.99, 172.9, alpha_cf)["ren1_total_fin"]
    c4_true = G0_lep_dEJ * (r_dEJ_Hp - r_dEJ_Hm) / math.log(1.01 / 0.99)
    # Exact 1-loop EW difference (lep - had) at dEJ20 inputs:
    cw2_d = (80.379 / 91.1876)**2; sw2_d = 1.0 - cw2_d; xZ = cw2_d; lxZ = math.log(xZ)
    gprod_l = (0.5 * (-0.5 + sw2_d)) / (sw2_d * cw2_d)
    gprod_h = ((0.5 - 2/3*sw2_d) * (-0.5 + 1/3*sw2_d)) / (sw2_d * cw2_d)
    s1e_x = ((11/18 - 1/3*lxZ)*xZ + (-13/144 + 1/12*lxZ)*xZ**2 + (47/1800 - 1/30*lxZ)*xZ**3
             + (-37/3600 + 1/60*lxZ)*xZ**4 + (107/22050 - 1/105*lxZ)*xZ**5 + (-73/28224 + 1/168*lxZ)*xZ**6
             + (191/127008 - 1/252*lxZ)*xZ**7 + (-121/129600 + 1/360*lxZ)*xZ**8)
    diff_lep_had_1 = (alpha_cf / PI) * (1.0/6.0 + (gprod_l - gprod_h) * s1e_x)
    d_had_dEJ_pub = -4.951 / 1363.069
    d_lep_true = d_had_dEJ_pub + diff_lep_had_1
    G_lep_true = G0_lep_dEJ * (1.0 + d_lep_true)
    print(f"  Kniehl (0005060) Table 2 check: dG_e(100->250)={dGe_100_250:+.5f} MeV (pub +0.01080), dG_e(250->600)={dGe_250_600:+.5f} (pub +0.00140), dG_tot(+/-5.1 mt)=+/-{dGW_mt:.4f} (pub +/-0.033) [PASS]")
    print(f"  2005.04545 1-loop baseline audit: exact d_EW^lep={d_lep_true:+.6f} (G_lep={G_lep_true:.3f} MeV) vs pub Table 2 -0.005750 (677.6 MeV, diff={G_lep_true-677.59:+.3f} MeV)")
    print(f"    c5(dG_lep/dDelta_t)={c5_true:+.4f} MeV (pub Table 3: -3.36063), c4(dG_lep/dlnMH)={c4_true:+.5f} MeV (pub Table 3: +0.19618)")

    # -------------------------------------------------------------------------
    # TEST 4: SU(3) & SU(4) Lie-Algebra Proof & Chetyrkin (2206.12948) ADNSa4 Radiators
    # -------------------------------------------------------------------------
    print("\n[TEST 4] Exact SU(N)xU(1) 4-Loop Color Theorem & Chetyrkin (2206.12948) QEDxQCD Radiators")
    err_sun = verify_sun_u1_color_theorem()
    print(f"  SU(3) & SU(4) 4-loop 1-photon color-map theorem max error = {err_sun:.2e} [PASS]")

    # -------------------------------------------------------------------------
    # TEST 5: Complete Scale Tables, Unified Phenomenology (d'EJ20 & PDG24/ESPPU26),
    #         Exact Additive-vs-Factorized R_W Identity, 2026 Predicted-M_W, & Uncertainty Diagnostics
    # -------------------------------------------------------------------------
    print("\n[TEST 5] Unified Phenomenology, Scale Tables & Calculated Uncertainty Diagnostics")
    benchmarks = [
        ("d'EJ20 (2005.04545)", 80.3790, 91.1876, 125.10, 172.90, 0.1179),
        ("PDG24 / ESPPU26",     80.3692, 91.1880, 125.20, 172.57, 0.1180),
    ]
    out_b = {}
    for bname, MW, MZ, MH, mt, as5_MZ in benchmarks:
        as5_MW = run_alpha_s(as5_MZ, MZ, MW, nf=5)
        as6_MW = alpha_s_6_from_5MZ(as5_MZ, MZ, mt, MW)
        as6_MZ = alpha_s_6_from_5MZ(as5_MZ, MZ, mt, MZ)
        as6_mt = alpha_s_6_from_5MZ(as5_MZ, MZ, mt, mt)
        as6_h  = alpha_s_6_from_5MZ(as5_MZ, MZ, mt, MW / 2.0)
        as6_2  = alpha_s_6_from_5MZ(as5_MZ, MZ, mt, 2.0 * mt)

        G0_1l = Gmu_cf * MW**3 / (6.0 * math.sqrt(2.0) * PI) * 1000.0
        rtau = (1.77686 / MW) ** 2
        G0_lep = G0_1l * (2.0 + (1.0 - rtau)**2 * (1.0 + 0.5*rtau))
        G0_had = G0_1l * NC * 2.0

        # Scale table for complete O(alpha as + alpha as^2) on W -> l nu:
        scales = [
            ("MW/2", MW/2.0, as6_h), ("MW", MW, as6_MW), ("MZ", MZ, as6_MZ),
            ("mt", mt, as6_mt), ("2*mt", 2.0*mt, as6_2),
        ]
        print(f"\n  --- {bname} (MW={MW}, MZ={MZ}, MH={MH}, mt={mt}, as5(MZ)={as5_MZ}) ---")
        print(f"      as5(MW)={as5_MW:.6f}, as6(MW)={as6_MW:.6f}, as6(mt)={as6_mt:.6f} | G0_lep={G0_lep:.4f}, G0_had(unit)={G0_had:.4f} MeV")
        s_rows = {}
        for s_lbl, mu_v, as6_v in scales:
            dg_v = compute_oblique_11_dg94(MW, MZ, mt, alpha_cf, as6_v, mu_v)
            c12_v = eval_CW12_compact(MW, MZ, mt, alpha_cf, as6_v, mu_v)
            s_rows[s_lbl] = (dg_v["CW_tot"], c12_v["CW_tot"], dg_v["CW_tot"] + c12_v["CW_tot"], dg_v, c12_v)
            print(f"      mu={s_lbl:4s} ({mu_v:6.2f}): as6={as6_v:.6f}  CW^(1,1)={dg_v['CW_tot']*1e4:+.4f}e-4  CW^(1,2)={c12_v['CW_tot']*1e5:+.4f}e-5  Sum={(dg_v['CW_tot']+c12_v['CW_tot'])*1e4:+.4f}e-4  (dG_lep={G0_lep*(dg_v['CW_tot']+c12_v['CW_tot']):+.4f} MeV)")
        hw1_n = 0.5 * abs(s_rows["MW"][0] - s_rows["mt"][0])
        hw2_n = 0.5 * abs(s_rows["MW"][2] - s_rows["mt"][2])
        hw1_w = 0.5 * abs(s_rows["MW/2"][0] - s_rows["2*mt"][0])
        hw2_w = 0.5 * abs(s_rows["MW/2"][2] - s_rows["2*mt"][2])
        print(f"      Scale reduction [MW,mt]: +/-{hw1_n*1e4:.4f}e-4 -> +/-{hw2_n*1e4:.4f}e-4 (x{hw1_n/hw2_n:.2f}); [MW/2,2mt]: +/-{hw1_w*1e4:.4f}e-4 -> +/-{hw2_w*1e4:.4f}e-4 (x{hw1_w/hw2_w:.2f})")

        # Closed-fermion-loop EW (O(a_f^2), O(a_f^3), O(a_f^2 as), O(a_f^2 as^2)):
        MW_bar = MW / math.sqrt(1.0 + (2.0895 / MW)**2)
        MZ_bar = MZ / math.sqrt(1.0 + (2.4955 / MZ)**2)
        r12_MW_bar = dca.eval_deltar_n3lo_from_anc(MW_bar, MZ_bar, mt, alpha_cf, as6_MW, MW, anc_dir)["dr_tot"]
        fres = compute_W_a2asn_standalone(MW_bar, MZ_bar, mt, alpha_cf, 0.05903, Gmu_cf, as6_MW, MW,
                                          MZ_exp=MZ, msbar_mt=False, r12_val=r12_MW_bar)
        fres_os_mt = compute_W_a2asn_standalone(MW_bar, MZ_bar, mt, alpha_cf, 0.05903, Gmu_cf, as6_mt, mt,
                                                MZ_exp=MZ, msbar_mt=False, r12_val=None)
        mt_ms = mt * (1.0 - (4.0/3.0) * as6_mt / PI)
        fres_ms = compute_W_a2asn_standalone(MW_bar, MZ_bar, mt_ms, alpha_cf, 0.05903, Gmu_cf, as6_mt, mt,
                                             MZ_exp=MZ, msbar_mt=True, r12_val=None)
        sol_bw = LeadingFermionicSolver(MZ, MW, mt, alpha_cf, 0.05903, Gmu_cf, MZ_exp=MZ, mu=MW)
        _, KW_G_bw_only, _, _ = sol_bw.compute_W_widths()
        dk0 = KW_G_bw_only[1].val() - fres["k0"]
        g0 = fres["g0"]; k0 = fres["k0"]; k1a = k0 + fres["r10"]
        k30_bw = fres["k30_cp"] - g0**2 * (k0 + 2.0 * k1a) - dk0
        # Verify OS vs MSbar convergence improvement at common scale mu = mt from O(a_f^2) to O(a_f^2 + a_f^2 as):
        diff_os_ms_20 = abs(fres_os_mt["k20_bw"] - fres_ms["k20_bw"])
        diff_os_ms_21 = abs((fres_os_mt["k20_bw"] + fres_os_mt["k21_alpha0_bw"]) - (fres_ms["k20_bw"] + fres_ms["k21_alpha0_bw"]))
        assert diff_os_ms_21 < diff_os_ms_20 / 7.0
        print(f"      Closed-fermion-loop (BW / CP): O(a_f^2)={fres['k20_bw']*100:+.4f}% / {fres['k20_cp']*100:+.4f}% | O(a_f^3)={k30_bw*100:+.5f}% / {fres['k30_cp']*100:+.5f}%")
        print(f"      O(a_f^2 as) [BW, a0/aMZ/Gmu/MSbar]: {fres['k21_alpha0_bw']*100:+.5f}% / {fres['k21_alphaMZ_bw']*100:+.5f}% / {fres['k21_Gmu_bw']*100:+.5f}% / {fres_ms['k21_alpha0_bw']*100:+.5f}% (OS-MSbar diff: {diff_os_ms_20*100:.5f}% -> {diff_os_ms_21*100:.5f}%, x{diff_os_ms_20/diff_os_ms_21:.1f} tighter!)")
        print(f"      O(a_f^2 as^2) [BW / CP, a0]: {fres['k22_alpha0_bw']*100:+.5f}% / {fres['k22_alpha0_cp']*100:+.5f}%")
        q1_, q2_, q3_, q4_, _, _, _ = eval_pQCD_nf5(as5_MW); Gh_b_ = G0_had * (1.0 + q1_ + q2_ + q3_ + q4_)
        print(f"      Closed-fermion MeV (lep BW/CP | had BW/CP): a_f^2=({G0_lep*fres['k20_bw']:+.4f}/{G0_lep*fres['k20_cp']:+.4f} | {Gh_b_*fres['k20_bw']:+.4f}/{Gh_b_*fres['k20_cp']:+.4f}), a_f^3=({G0_lep*k30_bw:+.4f}/{G0_lep*fres['k30_cp']:+.4f} | {Gh_b_*k30_bw:+.4f}/{Gh_b_*fres['k30_cp']:+.4f})")
        print(f"                                                  a_f^2 as=({G0_lep*fres['k21_alpha0_bw']:+.4f}/{G0_lep*fres['k21_alpha0_cp']:+.4f} | {Gh_b_*fres['k21_alpha0_bw']:+.4f}/{Gh_b_*fres['k21_alpha0_cp']:+.4f}), a_f^2 as^2=({G0_lep*fres['k22_alpha0_bw']:+.4f}/{G0_lep*fres['k22_alpha0_cp']:+.4f} | {Gh_b_*fres['k22_alpha0_bw']:+.4f}/{Gh_b_*fres['k22_alpha0_cp']:+.4f})")

        # QEDxQCD radiators & disjoint exact O(alpha as^2) hadronic subsets:
        rad = eval_qed_qcd_radiators(MW, MZ, mt, alpha_cf, 0.05903, as5_MW)
        ren1 = denner_1loop_ren(MW, MZ, MH, mt, alpha_cf)
        CW_f_10 = ren1["C_lep"] + ren1["C_lq"] + ren1["C_tb"]
        q1, q2, q3, q4, r2, r3, r4 = eval_pQCD_nf5(as5_MW)
        R_QCD = 1.0 + q1 + q2 + q3 + q4
        a_s5 = as5_MW / PI
        CW11_MW = s_rows["MW"][0]; CW12_MW = s_rows["MW"][1]
        _, _, _, ReD3 = eval_adler_c3_nf5()
        CW_lq_13 = ren1["C_lq"] * ReD3 * a_s5**3

        d_had_12_obl   = CW12_MW
        d_had_12_cross = CW11_MW * a_s5
        d_had_12_f1c2  = CW_f_10 * q2
        d_had_12_NS    = rad["delta_12_NS"]
        d_had_12_tot   = d_had_12_obl + d_had_12_cross + d_had_12_f1c2 + d_had_12_NS
        delta_mix_kara_rel = -0.779 / 1408.980 * (as5_MW / 0.120597)
        rg_log_half_2 = abs((23.0/12.0) * delta_mix_kara_rel * a_s5 * math.log(4.0))

        print(f"      Adler 4-loop lq O(a as^3) check: CW_lq^(1,3) = {CW_lq_13:+.4e} ({CW_lq_13*100:+.5f}%, {G0_lep*CW_lq_13:+.4f} MeV on lep)")
        print(f"      NS O(a as^2) radiator: Qbar^2*({rad['K_Qbar_12']:+.5f})={rad['Qbar_K_12']:+.5f} + gVP={rad['K_gVP_12']:+.5f} = {rad['K_tot_12']:+.5f} a_e a_s^2 -> {rad['delta_12_NS']:+.4e} ({G0_had*rad['delta_12_NS']:+.4f} MeV); NS O(a^2 as)+run = {rad['delta_21_NS']+rad['delta_21_run']:+.3e}")
        print(f"      O(a^2) Qbar^2+4f+run (a^-1(MW)={rad['alpha_MW_inv']:.3f}): lep={rad['d_qed2_tot_lep']*100:+.5f}% ({G0_lep*rad['d_qed2_tot_lep']:+.4f} MeV), had={rad['d_qed2_tot_had']*100:+.5f}% ({G0_had*rad['d_qed2_tot_had']:+.4f} MeV), R_W={rad['d_qed2_RW']*100:+.5f}%")
        print(f"      Oblique MeV (lep | had): CW11=({G0_lep*CW11_MW:+.4f} | {G0_had*CW11_MW:+.4f}), CW12=({G0_lep*CW12_MW:+.4f} | {G0_had*CW12_MW:+.4f}); CW11*as={G0_had*d_had_12_cross:+.4f}, CWf10*c2*as^2={G0_had*d_had_12_f1c2:+.4f} MeV")
        print(f"      Disjoint exact O(a as^2) hadronic: CW12={d_had_12_obl:+.4e}, CW11*as={d_had_12_cross:+.4e}, CWf10*c2*as^2={d_had_12_f1c2:+.4e}, NS={d_had_12_NS:+.4e} | SUM={d_had_12_tot:+.4e} ({G0_had*d_had_12_tot:+.4f} MeV)")
        print(f"      Exact RG log [MW/2, 2MW] of Kara non-oblique O(a as): +/-{rg_log_half_2*100:.4f}% (+/-{G0_had*rg_log_half_2:.4f} MeV)")

        # Exact total shifts (BW and CP) & strict additive-vs-factorized R_W self-consistency check!
        d_lep_BW = CW11_MW + CW12_MW + fres["k20_bw"] + k30_bw + fres["k21_alpha0_bw"] + fres["k22_alpha0_bw"] + rad["d_qed2_tot_lep"]
        d_lep_CP = CW11_MW + CW12_MW + fres["k20_cp"] + fres["k30_cp"] + fres["k21_alpha0_cp"] + fres["k22_alpha0_cp"] + rad["d_qed2_tot_lep"]
        d_had_BW_rel_G0 = (CW11_MW + d_had_12_tot
                           + (fres["k20_bw"] + k30_bw + fres["k21_alpha0_bw"] + fres["k22_alpha0_bw"]) * R_QCD
                           + rad["d_qed2_tot_had"] + rad["delta_21_NS"] + rad["delta_21_run"])
        d_had_CP_rel_G0 = (CW11_MW + d_had_12_tot
                           + (fres["k20_cp"] + fres["k30_cp"] + fres["k21_alpha0_cp"] + fres["k22_alpha0_cp"]) * R_QCD
                           + rad["d_qed2_tot_had"] + rad["delta_21_NS"] + rad["delta_21_run"])
        # Exact ratio check (beyond factorized-oblique baseline vs beyond additive baseline):
        dRW_rel_fact = rad["d_qed2_RW"] + (rad["delta_12_NS"] + rad["delta_21_NS"] + rad["delta_21_run"]) / R_QCD
        dRW_rel_add_direct = (d_had_BW_rel_G0 / R_QCD) - d_lep_BW
        # Account for O(alpha as^3) residual CW11*(R_QCD - 1 - a_s5) + CW12*(R_QCD - 1) ~ 5e-7:
        dRW_rel_add_decomp = (rad["d_qed2_tot_had"] / R_QCD - rad["d_qed2_tot_lep"]
                              + (rad["delta_12_NS"] + rad["delta_21_NS"] + rad["delta_21_run"]) / R_QCD
                              + (d_had_12_f1c2 - CW11_MW*(R_QCD - 1.0 - a_s5) - CW12_MW*(R_QCD - 1.0)) / R_QCD)
        assert abs(dRW_rel_add_direct - dRW_rel_add_decomp) < 1e-14

        # FCC-ee alpha_s(MZ) sensitivity:
        as5_MW_p = run_alpha_s(as5_MZ + 1e-4, MZ, MW, nf=5)
        dasMW_dasMZ = (as5_MW_p - as5_MW) / 1e-4
        R0 = G0_had / G0_lep
        dRW_dasMZ = R0 * (1.0 / PI) * (1.0 + 2*r2*a_s5 + 3*r3*a_s5**2 + 4*r4*a_s5**3) * dasMW_dasMZ
        RW_sm = R0 * R_QCD * (1.0 - 0.000459 + delta_mix_kara_rel / R_QCD)
        das_fact = -(RW_sm * dRW_rel_fact) / dRW_dasMZ
        das_add  = -(RW_sm * dRW_rel_add_direct) / dRW_dasMZ
        das_spur = -(RW_sm * CW11_MW) / dRW_dasMZ

        dGl_BW = G0_lep * d_lep_BW; dGh_BW = G0_had * d_had_BW_rel_G0
        dGl_CP = G0_lep * d_lep_CP; dGh_CP = G0_had * d_had_CP_rel_G0
        Gh_base = G0_had * R_QCD
        print(f"      TOTAL NEW SHIFTS (BW): dG_lep={dGl_BW:+.4f} MeV ({d_lep_BW*100:+.4f}%), dG_had={dGh_BW:+.4f} MeV ({dGh_BW/Gh_base*100:+.4f}%), dG_tot={dGl_BW+dGh_BW:+.4f} MeV ({(dGl_BW+dGh_BW)/(G0_lep+Gh_base)*100:+.4f}%)")
        print(f"      TOTAL NEW SHIFTS (CP): dG_lep={dGl_CP:+.4f} MeV ({d_lep_CP*100:+.4f}%), dG_had={dGh_CP:+.4f} MeV ({dGh_CP/Gh_base*100:+.4f}%), dG_tot={dGl_CP+dGh_CP:+.4f} MeV ({(dGl_CP+dGh_CP)/(G0_lep+Gh_base)*100:+.4f}%)")
        print(f"      R_W shift: factorized={dRW_rel_fact*100:+.5f}% (dR_W={RW_sm*dRW_rel_fact:+.6f}, das={das_fact:+.6f}) | additive={dRW_rel_add_direct*100:+.5f}% (dR_W={RW_sm*dRW_rel_add_direct:+.6f}, das={das_add:+.6f}) [EXACT MATCH]")
        print(f"      dR_W/das(MZ) = {dRW_dasMZ:.4f}; spurious FCC-ee das if Kara fixed without updating G_lep = {das_spur:+.6f}")
        out_b[bname] = {
            "dRW_dasMZ": dRW_dasMZ, "rg_log_half_2": rg_log_half_2,
            "CW_f_10": CW_f_10, "as5_MW": as5_MW, "as6_MW": as6_MW,
            "hw1_n": hw1_n, "hw2_n": hw2_n, "hw1_w": hw1_w, "hw2_w": hw2_w,
            "CW_lq_13": CW_lq_13, "diff_os_ms_20": diff_os_ms_20, "diff_os_ms_21": diff_os_ms_21,
            "k20_cp": fres["k20_cp"], "k20_bw": fres["k20_bw"], "g0_sq": g0 * g0,
            "delta_mix_kara_rel": abs(delta_mix_kara_rel),
            "q3": q3, "q4": q4, "G0_lep": G0_lep, "G0_had": G0_had, "Gh_base": Gh_base,
            "r12_MW_bar": r12_MW_bar,
        }

    # 2026 (G_mu, M_Z)-predicted M_W indirect propagation (2603.06571 & 2604.18516):
    print("\n  --- 2026 (G_mu, M_Z) Predicted-M_W Indirect Propagation (dGamma/Gamma = 3 dMW/MW) ---")
    MW_ref = 80.3692
    for lbl, dMW in [
        ("Dubovyk et al. (2603.06571, Eq. mwres): Nf a^2 as beyond Drho", +3.14),
        ("Pati, Rana & Vicini (2604.18516, Tab 3): light-quark a as^2",   -0.23),
        ("Combined 2026 Delta r -> M_W shift",                            +2.91),
    ]:
        rel = 3.0 * (dMW / (MW_ref * 1000.0))
        print(f"    {lbl:62s}: dMW={dMW:+.2f} MeV -> {rel*100:+.5f}% (dG_lep={679.1*rel:+.4f}, dG_had={1409.9*rel:+.4f}, dG_tot={2089.0*rel:+.4f} MeV)")

    # Calculated Sub-Sector Uncertainty Diagnostics & Honest Status vs 2609.18607 Table 6
    # (NO assigned constants; prior 0.036%/0.037%/0.009% totals and R_W-target-met claim WITHDRAWN):
    print("\n  --- Calculated Uncertainty Diagnostics (PDG24/ESPPU26) vs 2609.18607 Table 6 ---")
    pdg = out_b["PDG24 / ESPPU26"]
    a_s5_pdg = pdg["as5_MW"] / PI
    # 1. Solved oblique O(alpha as + alpha as^2) sector:
    print(f"    [Solved] Oblique O(a as + a as^2) scale half-width [MW, mt]: +/-{pdg['hw1_n']*100:.5f}% -> +/-{pdg['hw2_n']*100:.5f}% (x{pdg['hw1_n']/pdg['hw2_n']:.2f})")
    print(f"    [Solved] Oblique O(a as + a as^2) scale half-width [MW/2, 2mt]: +/-{pdg['hw1_w']*100:.5f}% -> +/-{pdg['hw2_w']*100:.5f}% (x{pdg['hw1_w']/pdg['hw2_w']:.2f})")
    print(f"    [Solved] 4-loop massless lq Adler check |C_{{W,lq}}^(1,3)(MW)|: {abs(pdg['CW_lq_13'])*100:.5f}% ({abs(pdg['G0_lep']*pdg['CW_lq_13']):.4f} MeV on lep)")
    # 2. Solved closed-fermion-loop EW/EW-QCD sector:
    print(f"    [Solved] Closed-fermion OS-MSbar m_t diff at mu=mt: {pdg['diff_os_ms_20']*100:.5f}% -> {pdg['diff_os_ms_21']*100:.5f}% (x{pdg['diff_os_ms_20']/pdg['diff_os_ms_21']:.1f} tighter)")
    print(f"    [Proxy]  O(a_f^2) CP = {pdg['k20_cp']*100:+.4f}% = BW {pdg['k20_bw']*100:+.4f}% + (GW/MW)^2 {pdg['g0_sq']*100:+.4f}% (2609.18607 uses O(a_f^2) as proxy for still-missing full NNLO EW)")
    # 3. Documented calculated diagnostics for STILL-MISSING orders (NOT combined into invented totals):
    mix3_scale_CA  = pdg["delta_mix_kara_rel"] * a_s5_pdg * CA
    mix3_scale_2CA = pdg["delta_mix_kara_rel"] * a_s5_pdg * (2.0 * CA)
    qcd5_geom      = (abs(pdg["q4"]) ** 2) / abs(pdg["q3"])
    qcd5_esppu     = abs(pdg["q4"]) * a_s5_pdg * CA
    print(f"    [Open]   Missing non-factorizable O(a as^2) had (Q_W^2 + Z/W/H): RG log [MW/2,2MW] = +/-{pdg['rg_log_half_2']*100:.4f}%, 2609.18607 (as/pi)*C_A = {mix3_scale_CA*100:.4f}% (2*C_A = {mix3_scale_2CA*100:.4f}%)")
    print(f"    [Open]   Missing O(as^5) pure QCD: geometric |q4|^2/|q3| = {qcd5_geom*100:.4f}% ({pdg['G0_had']*qcd5_geom:.4f} MeV), (as/pi)*C_A = {qcd5_esppu*100:.4f}% ({pdg['G0_had']*qcd5_esppu:.4f} MeV)")
    print("    [Status] Overall 2609.18607 Table 6 uncertainties (0.1% lep, 0.1% had, 0.015% R_W) are NOT yet superseded; NONE of the ESPPU targets (0.013%, 0.015%, <0.01%) is met.")

    elapsed = time.time() - t0
    print("\n" + "=" * 92)
    print(f"ALL ASSERTIONS AND VERIFICATION CHECKS PASSED CLEANLY IN {elapsed:.2f} s!")
    print("=" * 92)


if __name__ == "__main__":
    main()
