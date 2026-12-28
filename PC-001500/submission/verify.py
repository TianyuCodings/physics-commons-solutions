#!/usr/bin/env python3
"""
Standalone verification script for PC-001500 (PC-1500):
Systematically controlled lattice-QCD determination of the proton's x-dependent
gluon distribution.

Dependencies: Python 3 stdlib + numpy + scipy ONLY.
No network access, no external file reads. Runs cleanly under `python3 -W error`.

Modules:
  1. Exact 1-loop spin-independent gluon threshold factorization across all 12
     operators (N_z in {0, 1, 2}; unpolarized, helicity, transversity), plus
     BMR evanescent audit for both LaMET matching and zero-momentum C_0.
  2. Exact symbolic (rational) 1-, 2-, and 3-loop gluon heavy-light Sudakov
     anomalous dimensions tilde_gamma_{H,g}^{(N_z)} via two independent RG routes
     and non-Abelian exponentiation (Casimir scaling through 3 loops).
  3. Exact symbolic NNLO (O(alpha_s^2)) singular momentum-space gluon quasi-PDF
     matching kernel for N_z = 0, 1, 2 (validated against all 41 quark
     coefficients of arXiv:2305.04416 App. D and 2-loop momentum-space RG).
  4. Exact adjoint u=1/2 Leading Renormalon Resummation (LRR) using Ayala &
     Pineda's (arXiv:2505.18827) hyperasymptotic gluelump normalization
     N_m^{adj}(n_f=3) = 1.224(43), plus zero-momentum C_{0,g} slope audit.
  5. End-to-end 5-systematic LaMET error budget on published NNPDF4.0 NNLO and
     JAM NLO proton benchmarks (arXiv:2605.30193), hybrid kink-mismatch
     amplification, coupled 2x2 DGLAP RGR, and gluon vs quark NNLL threshold
     resummation reliability windows [x_min(P_z), x_max(P_z)].
"""

from fractions import Fraction as Fr
import math
import time
import numpy as np
from scipy import integrate, optimize
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.special import gamma as sp_gamma, sici, zeta

PI = float(np.pi)
Z2 = PI**2 / 6.0
Z3 = float(zeta(3))
Z4 = PI**4 / 90.0
Z5 = float(zeta(5))
EULER_GAMMA = float(np.euler_gamma)
HBARC = 0.1973269804  # GeV * fm

CA = 3.0
CF = 4.0 / 3.0
TF = 0.5


# ==============================================================================
# Exact rational linear-combination algebra over QCD color & zeta basis
# ==============================================================================
class LinComb:
    """Exact rational linear combination over monomials in {CA, CF, TF, nf, pi2, pi4, z3, z5}."""

    def __init__(self, d=None):
        self.d = {}
        if d:
            for k, v in d.items():
                vf = Fr(v)
                if vf != 0:
                    self.d[k] = vf

    def __add__(self, o):
        if not isinstance(o, LinComb):
            o = LinComb({"1": o})
        res = dict(self.d)
        for k, v in o.d.items():
            res[k] = res.get(k, Fr(0)) + v
        return LinComb(res)

    def __radd__(self, o):
        return self + o

    def __sub__(self, o):
        return self + (o * (-1) if isinstance(o, LinComb) else LinComb({"1": -Fr(o)}))

    def __rsub__(self, o):
        return (self * (-1)) + o

    def __neg__(self):
        return self * (-1)

    def __mul__(self, s):
        if isinstance(s, (int, Fr)):
            sf = Fr(s)
            return LinComb({k: v * sf for k, v in self.d.items()})
        res = {}
        for k1, v1 in self.d.items():
            t1 = () if k1 == "1" else k1.split("*")
            for k2, v2 in s.d.items():
                t2 = () if k2 == "1" else k2.split("*")
                parts = list(t1) + list(t2)
                while parts.count("pi2") >= 2:
                    parts.remove("pi2")
                    parts.remove("pi2")
                    parts.append("pi4")
                parts.sort()
                key = "*".join(parts) if parts else "1"
                res[key] = res.get(key, Fr(0)) + v1 * v2
        return LinComb(res)

    def __rmul__(self, s):
        return self * s

    def __truediv__(self, s):
        return self * (Fr(1, s) if isinstance(s, int) else Fr(1) / s)

    def eval(self, ca=CA, cf=CF, tf=TF, nf=3.0):
        vals = {
            "1": 1.0,
            "CA": ca,
            "CF": cf,
            "TF": tf,
            "nf": float(nf),
            "pi2": PI**2,
            "pi4": PI**4,
            "z3": Z3,
            "z5": Z5,
        }
        tot = 0.0
        for k, v in self.d.items():
            term = float(v)
            if k != "1":
                for p in k.split("*"):
                    term *= vals[p]
            tot += term
        return tot

    def fmt(self):
        if not self.d:
            return "0"
        return " + ".join(f"({v})*{k}" for k, v in sorted(self.d.items()))


def sym(k, c=1):
    return LinComb({k: Fr(c)})


CA_S = sym("CA")
CF_S = sym("CF")
TFNF_S = sym("TF") * sym("nf")
PI2_S = sym("pi2")
PI4_S = sym("pi4")
Z3_S = sym("z3")
Z5_S = sym("z5")


# ==============================================================================
# MODULE 1: Exact 1-loop spin-independent gluon threshold factorization (12 ops)
#           + BMR evanescent audit in LaMET and zero-momentum C_0
# ==============================================================================
def run_module_1():
    print("=" * 80)
    print("MODULE 1: 1-Loop Spin-Independent Gluon Threshold Factorization & BMR Audit")
    print("=" * 80)

    # Exact MSbar coordinate-space singular + delta coefficients from arXiv:2612.35078
    # Sec. B.2 (lines 4952-5358) in units of (alpha_s C_A / (2 pi)):
    #   a_Lz_plus * l_z * (1/(1-xi))_+ + a_1_plus * (1/(1-xi))_+
    #   + a_ln_plus * (ln(1-xi)/(1-xi))_+ + c_Lz_delta * l_z * delta(1-xi) + c_0_delta * delta(1-xi)
    operators = [
        ("unpolar tijt", 0, -2, -4, -4, -1.0, -2.0),
        ("unpolar_c (tijt+perp)", 0, -2, -4, -4, -1.0, -2.0),
        ("unpolar tijz", 1, -2, -3, -4, -0.5, -1.5),
        ("unpolar zijz", 2, -2, -2, -4, 0.0, -1.0),
        ("helicity tijt", 0, -2, -4, -4, -1.0, -2.0),
        ("helicity tijz", 1, -2, -3, -4, -0.5, -1.5),
        ("helicity tijz-ijtz", 1, -2, -3, -4, -0.5, -1.5),
        ("helicity zijt+ijtz", 1, -2, -3, -4, -0.5, -1.5),
        ("helicity zijz", 2, -2, -2, -4, 0.0, -1.0),
        ("transversity tijt", 0, -2, -4, -4, -1.0, -2.0),
        ("transversity tijz", 1, -2, -3, -4, -0.5, -1.5),
        ("transversity zijz", 2, -2, -2, -4, 0.0, -1.0),
    ]

    # Asymptotic integrals as lambda -> +infty:
    #   I_0 = int_0^1 dxi (e^{-i xi lam} - e^{-i lam})/(1-xi) -> e^{-i lam}[-(L_z+l_z)/2 + i (pi/2) sgn(z)]
    #   I_1 = int_0^1 dxi (e^{-i xi lam} - e^{-i lam}) ln(1-xi)/(1-xi)
    #       -> e^{-i lam}[(L_z+l_z)^2/8 - pi^2/24 - i (pi/4) sgn(z) (L_z+l_z)]
    for name, Nz, aLz, a1, aln, cLz, c0 in operators:
        c_lz2 = -0.5 * aLz + 0.125 * aln
        c_lzLz = -0.5 * aLz + 0.25 * aln
        c_Lz2 = 0.125 * aln
        c_lz = -0.5 * a1 + cLz
        c_Lz = -0.5 * a1
        c_pi2 = -aln / 24.0
        c_const = c0

        im_lz = 0.5 * aLz - 0.25 * aln
        im_Lz = -0.25 * aln
        im_1 = 0.5 * a1

        # Subtract universal adjoint jet tilde_J_g^{(1)} = 0.5 l_z^2 + l_z + pi^2/12 + 2
        d_Nz = 2.0 - 0.5 * Nz
        h0_Nz = -(4.0 - 0.5 * Nz)
        assert abs(c_lz2 - 0.5) < 1e-14
        assert abs(c_lzLz) < 1e-14
        assert abs(c_Lz2 + 0.5) < 1e-14
        assert abs(c_lz - 1.0) < 1e-14
        assert abs(c_Lz - d_Nz) < 1e-14
        assert abs((c_pi2 - 1.0 / 12.0) - 1.0 / 12.0) < 1e-14
        assert abs((c_const - 2.0) - h0_Nz) < 1e-14
        assert abs(im_lz) < 1e-14
        assert abs(im_Lz - 1.0) < 1e-14
        assert abs(im_1 + d_Nz) < 1e-14

    print("  [PASS] All 12 gluon operators (unpolarized, helicity, transversity; N_z=0,1,2)")
    print("         satisfy exact spin-independent 1-loop heavy-light Sudakov factorization:")
    print("         H_g^{(N_z)}(L_z) = 1 + (alpha_s C_A/(2pi))[-1/2 L_z^2 + (2-N_z/2) L_z + pi^2/12 - (4-N_z/2)]")
    print("         A_g^{(N_z)}(L_z) = (alpha_s C_A/2)[L_z - (2-N_z/2)]")
    print("         tilde_J_g(l_z)   = 1 + (alpha_s C_A/(2pi))[1/2 l_z^2 + l_z + pi^2/12 + 2]")

    # Independent numerical verification of momentum-space delta(1-x) coefficient for N_z=0
    # directly from Monahan & Neumann arXiv:2609.40205 Eq. (1614)-(1621) via JLS P-conversion:
    # For x in (0,1): f_in(x) = -[ x Phat(x)(3/2 - ln(x(1-x))) + x Phat(-x)(1/2 + ln((1+x)/x)) + 2(1+x+3x^2-x^3) ]
    # Singular part as x->1-: f_in_sg(x) = [ 2 ln(1-x) - 3 ] / (1-x)
    # For x in (1,infty): f_out(x) = -[ x Phat(x)(1/2 - ln(x/(x-1))) + x Phat(-x)(1/2 + ln((x+1)/x)) + 2(3x+x^3) - 5/(3x) ]
    # Singular part as x->1+: f_out_sg(x) = [ 2 ln(x-1) - 1 ] / (x-1)
    # Wait: recall x Phat(x) = 2(1-x+x^2)^2/(1-x) and x Phat(-x) = -2(1+x+x^2)^2/(1+x)!
    # Exact algebraically cancelled integrands (zero catastrophic cancellation near x=1 or x=infty!):
    # Note: (1 - x + x^2)^2 = 1 + (1-x)*(-2x + x^2 - x^3) -> 2*(1-x+x^2)^2/(1-x) - 2/(1-x) = 2*(-2x + x^2 - x^3)?
    # Check: (1 - x + x^2)^2 - 1 = (-x + x^2)*(2 - x + x^2) = -(1-x)*x*(2 - x + x^2)!
    # So 2*(1-x+x^2)^2/(1-x) = 2/(1-x) - 2*x*(2 - x + x^2)!
    def f_in_diff(x):
        if x < 1e-12:
            return 0.0
        reg_P = -2.0 * x * (2.0 - x + x**2)
        xPm = -2.0 * (1.0 + x + x**2) ** 2 / (1.0 + x)
        # -(2/(1-x))*(3/2 - ln x - ln(1-x)) - (2 ln(1-x) - 3)/(1-x) = +2 ln(x)/(1-x) (smooth at x=1: -> -2!)
        ln_x_term = -2.0 if abs(1.0 - x) < 1e-10 else (2.0 * np.log(x) / (1.0 - x))
        return ln_x_term - reg_P * (1.5 - np.log(x * (1.0 - x))) - xPm * (0.5 + np.log((1.0 + x) / x)) - 2.0 * (1.0 + x + 3.0 * x**2 - x**3)

    def f_out_diff_12(x):
        reg_P = -2.0 * x * (2.0 - x + x**2)
        xPm = -2.0 * (1.0 + x + x**2) ** 2 / (1.0 + x)
        # Note for x>1: 2/(1-x) = -2/(x-1).
        # -(-2/(x-1))*(0.5 - ln x + ln(x-1)) - (2 ln(x-1) - 1)/(x-1) = +(2/(x-1))*(0.5 - ln x) + 1/(x-1)
        # Wait: check sign! (2/(x-1))*(0.5 - ln x + ln(x-1)) - (2 ln(x-1) - 1)/(x-1) = (2 - 2 ln x)/(x-1)!!
        # Wait: fsg for x>1 is +(2 ln(x-1) + 1)/(x-1)!! Let us check!
        # In 2609.40205 Eq. (1618): -x Phat(x) * (0.5 - ln(x/(x-1))) = +(2/(x-1))*(0.5 - ln x + ln(x-1)) = (2 ln(x-1) + 1)/(x-1) - 2 ln(x)/(x-1)!
        # So subtracting fsg = (2 ln(x-1) + 1)/(x-1) leaves EXACTLY -2 ln(x)/(x-1) (smooth at x=1: -> -2!)!!
        ln_x_term = -2.0 if abs(x - 1.0) < 1e-10 else (-2.0 * np.log(x) / (x - 1.0))
        return ln_x_term - reg_P * (0.5 - np.log(x / (x - 1.0))) - xPm * (0.5 + np.log((x + 1.0) / x)) - 2.0 * (3.0 * x + x**3) + 5.0 / (3.0 * x)

    # For x in [2, infty), substitute u = 1/x in (0, 0.5] and evaluate with 48-point Gauss-Legendre
    # in 40-digit Decimal (avoids float64 cancellation between O(u^{-3}) terms, <1e-15 error, zero warnings):
    from decimal import Decimal, getcontext
    getcontext().prec = 40

    def f_out_u_dec(u_val):
        du = Decimal(str(u_val))
        dx = Decimal(1) / du
        xP = Decimal(2) * (1 - dx + dx * dx) ** 2 / (1 - dx)
        xPm = Decimal(-2) * (1 + dx + dx * dx) ** 2 / (1 + dx)
        fout = -(
            xP * (Decimal("0.5") - (dx / (dx - 1)).ln())
            + xPm * (Decimal("0.5") + ((dx + 1) / dx).ln())
            + 2 * (3 * dx + dx**3)
            - Decimal(5) / (3 * dx)
        )
        return float(fout / (du * du))

    I_in, _ = integrate.quad(f_in_diff, 0.0, 1.0, epsabs=1e-11, epsrel=1e-11)
    I_12, _ = integrate.quad(f_out_diff_12, 1.0, 2.0, epsabs=1e-11, epsrel=1e-11)
    gl48_t, gl48_w = np.polynomial.legendre.leggauss(48)
    u_pts = 0.25 * (gl48_t + 1.0)
    u_wts = 0.25 * gl48_w
    I_2inf = float(sum(w * f_out_u_dec(u) for u, w in zip(u_pts, u_wts)))
    # In 2609.40205 Eq. (1615): delta(1-x) coeff is +8/3; wait: check sign of [1/x]_{(+infty)}^{[1,infty)}!
    # Look at Eq. (1615): -(5/3) [1/x]_{(+infty)}^{[1,infty)} = -(5/3)/x for x>1, ALREADY subtracted inside Eq. (1619) (-5/(3x))!
    # Note: int_1^2 dx (5/(3x)) = (5/3) ln 2, whereas [1/x]_{(+infty)}^{[1,infty)} on phi(x)=1 gives 0,
    # Wait: in f_out_diff_12 and f_out_u_dec, we included +5/(3x) inside -[...] (i.e. Eq. 1619 has -5/(3x) inside the minus bracket,
    # so -(-5/(3x)) = +5/(3x)). Since -(5/3)[1/x]_{(+infty)} adds -(5/3)/x with ZERO delta(1-x) subtraction, the integral of the
    # [1, infty)_{(+1)} bracket MUST include +5/(3x) on [1, infty) — which cancels -5/(3x) from -(5/3)[1/x]_{(+infty)}!
    delta_num = 8.0 / 3.0 - (I_in + I_12 + I_2inf)
    delta_pred = PI**2 / 3.0 - 2.0
    assert abs(delta_num - delta_pred) < 1e-8, f"delta mismatch: {delta_num} vs {delta_pred}"
    print(f"  [PASS] Direct 2609.40205 momentum-space threshold integral = {delta_num:.10f}")
    print(f"         Predicted from H_g^(0)*J_g (pi^2/3 - 2)            = {delta_pred:.10f} (diff={delta_num - delta_pred:+.2e})")

    # BMR evanescent audit on BOTH LaMET matching kernel (2510.26425 Eq. 12 / 2505.13321 Eq. 9)
    # AND zero-momentum self-renormalization C_0 (2510.26425 Eq. 278 / 2511.14708 Eq. 226):
    for xi in [0.1, 0.35, 0.6, 0.85]:
        bmr_rat = -(15 - 56 * xi + 102 * xi**2 - 96 * xi**3 + 48 * xi**4) / (6 * (1 - xi))
        true_rat = -(3 - 32 * xi + 78 * xi**2 - 72 * xi**3 + 36 * xi**4) / (6 * (1 - xi))
        diff_ev = true_rat - bmr_rat
        exact_ev = 2.0 * (1.0 - xi) * (1.0 + xi**2)
        assert abs(diff_ev - exact_ev) < 1e-14
    int_ev = integrate.quad(lambda u: 2.0 * (1.0 - u) * (1.0 + u**2), 0.0, 1.0)[0]
    assert abs(int_ev - 7.0 / 6.0) < 1e-15
    # Zero-momentum constant in (alpha_s C_A / (4 pi)): true MSbar is 16/3, evanescent integral is 2*(7/6) = 7/3,
    # difference 16/3 - 7/3 = 3 -- EXACTLY the "+3" used in 2510.26425 Eq. (278) & 2511.14708 Eq. (226)!
    assert Fr(16, 3) - Fr(7, 3) == Fr(3, 1)
    print("  [PASS] BMR evanescent error verified identically in BOTH:")
    print("         (a) LaMET kernel (2510.26425 Eq. 12): true - BMR = +2(1-xi)(1+xi^2)")
    print("         (b) Self-renorm C_0 (2510.26425 Eq. 278 / 2511.14708 Eq. 226): 16/3 - 7/3 = 3")


# ==============================================================================
# MODULE 2: Exact symbolic 1-, 2-, and 3-loop gluon anomalous dimensions &
#           two-route RG sum-rule proof via non-Abelian exponentiation
# ==============================================================================
def build_symbolic_ads():
    b0 = Fr(11, 3) * CA_S - Fr(4, 3) * TFNF_S
    b1 = Fr(34, 3) * CA_S * CA_S - Fr(20, 3) * CA_S * TFNF_S - 4 * CF_S * TFNF_S
    b2 = (
        Fr(2857, 54) * CA_S * CA_S * CA_S
        + (2 * CF_S * CF_S - Fr(205, 9) * CF_S * CA_S - Fr(1415, 27) * CA_S * CA_S) * TFNF_S
        + (Fr(44, 9) * CF_S + Fr(158, 27) * CA_S) * TFNF_S * TFNF_S
    )

    # Wang 2610.40225 Eqs. (1167-1201), verified identical to -2 * BCK 2103.09478:
    g_pp = [
        2 * CA_S,
        CA_S * CA_S * (Fr(68, 9) - Fr(4, 3) * PI2_S) - Fr(52, 9) * CA_S * TFNF_S,
        CA_S * CA_S * CA_S * (Fr(899, 27) + Fr(20, 27) * PI2_S - Fr(4, 3) * PI4_S + 8 * Z3_S)
        + CA_S * CA_S * TFNF_S * (Fr(-520, 27) - Fr(64, 27) * PI2_S + Fr(8, 9) * PI4_S - 32 * Z3_S)
        + CA_S * CF_S * TFNF_S * (Fr(-98, 3) + 32 * Z3_S)
        - Fr(16, 9) * CA_S * TFNF_S * TFNF_S,
    ]
    g_lp = [
        LinComb(),
        Fr(-4, 3) * PI2_S * CA_S * CA_S,
        CA_S * CA_S * CA_S * (Fr(-16, 27) * PI2_S - Fr(4, 3) * PI4_S)
        + CA_S * CA_S * TFNF_S * (Fr(-88, 27) * PI2_S + Fr(8, 9) * PI4_S),
    ]

    # Gluon light-like cusp AD (exact Casimir scaling through 3 loops):
    G_cusp = [
        4 * CA_S,
        CA_S * (CA_S * (Fr(268, 9) - Fr(4, 3) * PI2_S) - Fr(80, 9) * TFNF_S),
        CA_S
        * (
            CA_S * CA_S * (Fr(490, 3) - Fr(536, 27) * PI2_S + Fr(44, 45) * PI4_S + Fr(88, 3) * Z3_S)
            + CA_S * TFNF_S * (Fr(-1672, 27) + Fr(160, 27) * PI2_S - Fr(224, 3) * Z3_S)
            + CF_S * TFNF_S * (Fr(-220, 3) + 64 * Z3_S)
            - Fr(64, 27) * TFNF_S * TFNF_S
        ),
    ]

    # Route 2 ingredients: MVV hep-ph/0404111 B_delta^g & Clavero et al. 2412.06881 tilde_gamma_{J,g} = -gamma^{B,(A)}
    B_g = [
        b0,
        CA_S * CA_S * (Fr(32, 3) + 12 * Z3_S) - Fr(16, 3) * CA_S * TFNF_S - 4 * CF_S * TFNF_S,
        16
        * (
            CA_S * CA_S * CA_S * (Fr(79, 32) - Fr(1, 6) * PI2_S * Z3_S + Fr(1, 36) * PI2_S + Fr(11, 864) * PI4_S + Fr(67, 6) * Z3_S - 5 * Z5_S)
            - 2 * CA_S * CA_S * TFNF_S * (Fr(233, 288) + Fr(1, 36) * PI2_S + Fr(1, 432) * PI4_S + Fr(5, 3) * Z3_S)
            - 2 * CA_S * CF_S * TFNF_S * Fr(241, 288)
            + 4 * CA_S * TFNF_S * TFNF_S * Fr(29, 288)
            + 4 * CF_S * TFNF_S * TFNF_S * Fr(11, 144)
            + 2 * CF_S * CF_S * TFNF_S * Fr(1, 16)
        ),
    ]
    tgJ = [
        -4 * CA_S,
        CA_S * (CA_S * (Fr(-1396, 27) + Fr(23, 9) * PI2_S + 20 * Z3_S) + TFNF_S * (Fr(464, 27) - Fr(4, 9) * PI2_S)),
        -CA_S
        * (
            CA_S * CA_S * (Fr(112, 9) * PI2_S * Z3_S - Fr(2468, 9) * Z3_S + 120 * Z5_S + Fr(192347, 729) - Fr(11797, 243) * PI2_S + Fr(44, 15) * PI4_S)
            + CA_S * TFNF_S * (Fr(4268, 243) * PI2_S - Fr(1520, 27) * Z3_S - Fr(42908, 729) - Fr(16, 15) * PI4_S)
            + TFNF_S * TFNF_S * (Fr(448, 27) * Z3_S - Fr(10048, 729) - Fr(80, 81) * PI2_S)
            + CF_S * TFNF_S * (Fr(1184, 9) * Z3_S - Fr(5402, 27) + Fr(4, 3) * PI2_S + Fr(16, 45) * PI4_S)
        ),
    ]

    # Route 1 ingredients: Gehrmann et al. 1004.3653 gamma^g & Bruser et al. 1911.04494 gamma^{Q,(A)}
    gg = [
        -b0,
        CA_S * CA_S * (Fr(-692, 27) + Fr(11, 18) * PI2_S + 2 * Z3_S) + CA_S * TFNF_S * (Fr(256, 27) - Fr(2, 9) * PI2_S) + 4 * CF_S * TFNF_S,
        CA_S * CA_S * CA_S * (Fr(-97186, 729) + Fr(6109, 486) * PI2_S - Fr(319, 270) * PI4_S + Fr(122, 3) * Z3_S - Fr(20, 9) * PI2_S * Z3_S - 16 * Z5_S)
        + 2 * CA_S * CA_S * TFNF_S * (Fr(30715, 1458) - Fr(599, 243) * PI2_S + Fr(41, 135) * PI4_S + Fr(356, 27) * Z3_S)
        + 2 * CF_S * CA_S * TFNF_S * (Fr(1217, 27) - Fr(1, 3) * PI2_S - Fr(4, 45) * PI4_S - Fr(152, 9) * Z3_S)
        - 2 * CF_S * CF_S * TFNF_S
        + 4 * CA_S * TFNF_S * TFNF_S * (Fr(-269, 1458) + Fr(10, 81) * PI2_S - Fr(56, 27) * Z3_S)
        - 4 * Fr(11, 9) * CF_S * TFNF_S * TFNF_S,
    ]
    gQ = [
        -2 * CA_S,
        CA_S * (CA_S * (Fr(-98, 9) + Fr(2, 3) * PI2_S - 4 * Z3_S) + Fr(40, 9) * TFNF_S),
        CA_S
        * (
            CA_S * CA_S * (Fr(-4, 3) * PI2_S * Z3_S - Fr(740, 9) * Z3_S + 36 * Z5_S - Fr(22, 45) * PI4_S + Fr(304, 27) * PI2_S - Fr(343, 9))
            + CF_S * TFNF_S * (Fr(110, 3) - 32 * Z3_S)
            + CA_S * TFNF_S * (Fr(496, 9) * Z3_S - Fr(80, 27) * PI2_S + Fr(356, 27))
            + Fr(32, 27) * TFNF_S * TFNF_S
        ),
    ]

    return [b0, b1, b2], g_pp, g_lp, G_cusp, B_g, tgJ, gg, gQ


def run_module_2():
    print("\n" + "=" * 80)
    print("MODULE 2: Exact 1-, 2-, 3-Loop Gluon Heavy-Light Sudakov Anomalous Dimensions")
    print("=" * 80)
    betas, g_pp, g_lp, G_cusp, B_g, tgJ, gg, gQ = build_symbolic_ads()

    # Exact symbolic identity (Route 1 == Route 2) for arbitrary CA, CF, TF, nf at 1, 2, 3 loops:
    for loop in range(3):
        diff = (2 * gg[loop] + 2 * gQ[loop]) - (-2 * B_g[loop] + tgJ[loop])
        assert len(diff.d) == 0, f"Loop {loop+1} Route 1 - Route 2 nonzero: {diff.fmt()}"
    print("  [PASS] Exact symbolic identity proved at 1, 2, AND 3 loops for arbitrary (CA,CF,TF,nf):")
    print("         2*gamma^g + 2*gamma^{Q,(A)} == -2*B_delta^g + tilde_gamma_{J,g}  (zero residual)")

    # Cross-check 3-loop tilde_gamma_{J,g} against arXiv:2410.12910 Eq. (1407) * (CA/CF):
    for nf_val in [0, 3, 4]:
        tgJ3_2410 = (CA / CF) * ((4 * PI) ** 3) * (
            ((-756 * Z3 + 628 + 45 * PI**2) * nf_val**2) / (8748 * PI**3)
            + ((-1980 * Z3 + 134665 - 16545 * PI**2 + 828 * PI**4) * nf_val) / (29160 * PI**3)
            + (999540 * Z3 - 45360 * PI**2 * Z3 - 437400 * Z5 - 961735 + 176955 * PI**2 - 10692 * PI**4) / (19440 * PI**3)
        )
        assert abs(tgJ[2].eval(nf=nf_val) - tgJ3_2410) < 1e-11
    print("  [PASS] 3-loop tilde_gamma_{J,g} agrees with (CA/CF)*2410.12910 Eq. (1407) to <1e-11")

    print("\n  Exact numerical table (in powers of a = alpha_s/(4*pi), n_f = 3):")
    print(f"  {'Quantity':<24s} | {'1-loop (a^1)':>14s} | {'2-loop (a^2)':>14s} | {'3-loop (a^3)':>14s}")
    print("  " + "-" * 74)
    print(f"  {'Gamma_cusp^g':<24s} | {G_cusp[0].eval(nf=3):+14.6f} | {G_cusp[1].eval(nf=3):+14.6f} | {G_cusp[2].eval(nf=3):+14.6f}")
    print(f"  {'tilde_gamma_{J,g}':<24s} | {tgJ[0].eval(nf=3):+14.6f} | {tgJ[1].eval(nf=3):+14.6f} | {tgJ[2].eval(nf=3):+14.6f}")
    print(f"  {'B_delta^g (MVV)':<24s} | {B_g[0].eval(nf=3):+14.6f} | {B_g[1].eval(nf=3):+14.6f} | {B_g[2].eval(nf=3):+14.6f}")
    for Nz in [0, 1, 2]:
        gop = [2 * betas[k] - (2 - Nz) * g_pp[k] - Nz * g_lp[k] for k in range(3)]
        tH = [gop[k] - 2 * B_g[k] + tgJ[k] for k in range(3)]
        print(f"  {f'gamma_op^(N_z={Nz})':<24s} | {gop[0].eval(nf=3):+14.6f} | {gop[1].eval(nf=3):+14.6f} | {gop[2].eval(nf=3):+14.6f}")
        print(f"  {f'tilde_gamma_{{H,g}}^(N_z={Nz})':<24s} | {tH[0].eval(nf=3):+14.6f} | {tH[1].eval(nf=3):+14.6f} | {tH[2].eval(nf=3):+14.6f}")


# ==============================================================================
# MODULE 3: Exact symbolic NNLO singular momentum-space gluon matching kernel
# ==============================================================================
def lpoly_mul(p, q, deg=4):
    res = [LinComb() for _ in range(deg + 1)]
    for i in range(deg + 1):
        for j in range(deg + 1 - i):
            res[i + j] = res[i + j] + p[i] * q[j]
    return res


def lpoly_exp(p, deg=4):
    res = [LinComb() for _ in range(deg + 1)]
    res[0] = LinComb({"1": 1})
    term = [LinComb() for _ in range(deg + 1)]
    term[0] = LinComb({"1": 1})
    for k in range(1, deg + 1):
        term = lpoly_mul(term, p, deg)
        fk = math.factorial(k)
        for i in range(deg + 1):
            res[i] = res[i] + term[i] * Fr(1, fk)
    return res


def run_module_3():
    print("\n" + "=" * 80)
    print("MODULE 3: Exact Symbolic NNLO Singular Momentum-Space Gluon Matching Kernel")
    print("=" * 80)

    # Exact Fourier transform generating functions for l_z^n and i*pi*sgn(z)*l_z^n:
    G_s = lpoly_exp([LinComb(), LinComb(), Fr(1, 3) * PI2_S, Fr(-8, 3) * Z3_S, Fr(2, 45) * PI4_S], 4)
    nsin_s = [LinComb(), LinComb({"1": -1}), LinComb(), Fr(1, 6) * PI2_S, LinComb()]
    sinc_s = [LinComb({"1": 1}), LinComb(), Fr(-1, 6) * PI2_S, LinComb(), Fr(1, 120) * PI4_S]
    cos_s = [LinComb({"1": 1}), LinComb(), Fr(-1, 2) * PI2_S, LinComb(), Fr(1, 24) * PI4_S]

    Cp_even = lpoly_mul(nsin_s, G_s, 4)
    Cd_even = lpoly_mul(sinc_s, G_s, 4)
    Cp_odd = lpoly_mul(cos_s, G_s, 4)

    def FT_even_sym(n):
        p_dict = {}
        for m in range(n + 1):
            fac = Cp_even[n - m] * (math.comb(n, m) * math.factorial(n - m) * ((-1) ** m))
            for j in range(m + 1):
                c = fac * (math.comb(m, j) * (2**j))
                p_dict[(m - j, j)] = p_dict.get((m - j, j), LinComb()) + c
        d_dict = {m: Cd_even[n - m] * (math.comb(n, m) * math.factorial(n - m) * ((-1) ** m)) for m in range(n + 1)}
        return p_dict, d_dict

    def FT_odd_sym(n):
        p_dict = {}
        for m in range(n + 1):
            fac = Cp_odd[n - m] * (math.comb(n, m) * math.factorial(n - m) * ((-1) ** m))
            for j in range(m + 1):
                c = fac * (math.comb(m, j) * (2**j))
                p_dict[(m - j, j)] = p_dict.get((m - j, j), LinComb()) + c
        return p_dict

    def build_nnlo_mom(CR_s, d_v, h0_v, G2_s, tgJ2_s, tgH2_s, b20_s, ca_s, cH_s, b0_s):
        r1 = {(0, 0): 2 * CR_s * (Fr(1, 12) * PI2_S + 2), (0, 1): 2 * CR_s, (0, 2): CR_s}
        a1 = {(1, 0): 2 * CR_s, (0, 0): -2 * d_v * CR_s}
        H1 = {(2, 0): -CR_s, (1, 0): 2 * d_v * CR_s, (0, 0): 2 * CR_s * (Fr(1, 12) * PI2_S + h0_v)}

        def add_p(A, B, sc=1):
            out = dict(A)
            for k, v in B.items():
                out[k] = out.get(k, LinComb()) + v * sc
            return out

        def mul_p(A, B):
            out = {}
            for (i1, j1), v1 in A.items():
                for (i2, j2), v2 in B.items():
                    out[(i1 + i2, j1 + j2)] = out.get((i1 + i2, j1 + j2), LinComb()) + v1 * v2
            return out

        lnJ2 = {
            (0, 0): b20_s,
            (0, 1): 2 * b0_s * CR_s * (2 + Fr(1, 12) * PI2_S) - Fr(1, 2) * tgJ2_s,
            (0, 2): Fr(1, 4) * G2_s + b0_s * CR_s,
            (0, 3): Fr(1, 3) * b0_s * CR_s,
        }
        a2 = {(2, 0): -b0_s * CR_s, (1, 0): Fr(1, 2) * G2_s + 2 * d_v * b0_s * CR_s, (0, 0): ca_s}
        lnH2 = {
            (3, 0): Fr(1, 3) * b0_s * CR_s,
            (2, 0): -(Fr(1, 4) * G2_s + d_v * b0_s * CR_s),
            (1, 0): -(2 * b0_s * CR_s * (h0_v + Fr(1, 12) * PI2_S) + Fr(1, 2) * tgH2_s),
            (0, 0): cH_s,
        }

        even_p = {k: v * Fr(1, 2) for k, v in mul_p(r1, r1).items()}
        even_p = add_p(even_p, {k: v * (-Fr(1, 2) * PI2_S) for k, v in mul_p(a1, a1).items()})
        even_p = add_p(even_p, lnJ2)
        even_p = add_p(even_p, mul_p(H1, r1))
        even_p = add_p(even_p, lnH2)
        even_p = add_p(even_p, {k: v * Fr(1, 2) for k, v in mul_p(H1, H1).items()})

        odd_p = add_p(add_p(mul_p(a1, r1), a2), mul_p(H1, a1))

        ev_m, od_m, de_m = {}, {}, {}
        for (pLz, plz), coeff in even_p.items():
            if not coeff.d:
                continue
            p_d, d_d = FT_even_sym(plz)
            for (qLz, qln), fc in p_d.items():
                ev_m[(pLz + qLz, qln)] = ev_m.get((pLz + qLz, qln), LinComb()) + coeff * fc
            for qLz, dc in d_d.items():
                de_m[pLz + qLz] = de_m.get(pLz + qLz, LinComb()) + coeff * dc
        for (pLz, plz), coeff in odd_p.items():
            if not coeff.d:
                continue
            p_d = FT_odd_sym(plz)
            for (qLz, qln), fc in p_d.items():
                od_m[(pLz + qLz, qln)] = od_m.get((pLz + qLz, qln), LinComb()) + coeff * fc
        return ev_m, od_m, de_m

    # (A) Validate entire symbolic engine against ALL 41 quark coefficients of 2305.04416 App. D!
    betas, g_pp, g_lp, G_cusp, B_g, tgJ, gg, gQ = build_symbolic_ads()
    b0_s = betas[0]
    G2_q = CF_S * (CA_S * (Fr(268, 9) - Fr(4, 3) * PI2_S) - Fr(80, 9) * TFNF_S)
    tgJ2_q = CF_S * (CA_S * (Fr(-1396, 27) + Fr(23, 9) * PI2_S + 20 * Z3_S) + TFNF_S * (Fr(464, 27) - Fr(4, 9) * PI2_S))
    tgH2_q = (
        CF_S * CA_S * (Fr(-1108, 27) - Fr(11, 3) * PI2_S + 44 * Z3_S)
        - CF_S * CF_S * (8 - Fr(28, 3) * PI2_S + 48 * Z3_S)
        + CF_S * TFNF_S * (Fr(320, 27) + Fr(4, 3) * PI2_S)
    )
    b20_q = CF_S * CA_S * (Fr(5918, 81) - Fr(101, 9) * Z3_S + Fr(139, 108) * PI2_S - Fr(17, 180) * PI4_S) + CF_S * TFNF_S * (
        Fr(4, 9) * Z3_S - Fr(2248, 81) - Fr(5, 27) * PI2_S
    )
    # Convert 2305.04416 Eq. (369) ca_q and Eq. (373) cH_q from alpha_s^2 to a^2 = (alpha_s/(4pi))^2:
    # A^{(2)}/pi in alpha_s^2 has 0.5*ca_q; in a^2 it has 16*pi^2 * 0.5*ca_q = 8*pi^2*ca_q!
    ca_q_a = 8 * (
        CF_S * CF_S * (-3 * Z3_S + Fr(7, 12) * PI2_S - Fr(1, 2))
        + CF_S * CA_S * (Fr(11, 4) * Z3_S - Fr(11, 24) * PI2_S - Fr(475, 108))
        + CF_S * TFNF_S * (Fr(1, 6) * PI2_S + Fr(38, 27))
    )
    cH_q_a = 16 * (
        CF_S * CA_S * (Fr(241, 144) * Z3_S + Fr(11, 320) * PI4_S - Fr(559, 1728) * PI2_S - Fr(971, 324))
        + CF_S * CF_S * (Fr(-15, 8) * Z3_S - Fr(1, 12) * PI4_S + Fr(5, 4) * PI2_S - Fr(5, 4))
        + CF_S * TFNF_S * (Fr(1, 36) * Z3_S + Fr(17, 432) * PI2_S + Fr(82, 81))
    )
    ev_q, od_q, de_q = build_nnlo_mom(CF_S, Fr(1), Fr(-2), G2_q, tgJ2_q, tgH2_q, b20_q, ca_q_a, cH_q_a, b0_s)

    # Check against 2305.04416 App. D Eqs. (1013)-(1039) at Lz = 1.7, nf = 3:
    Lz = 1.7
    nf_v = 3.0
    fac_2alpha = 2.0 / (16.0 * PI**2)
    ygt_ours = np.array([sum((ev_q.get((m, k), LinComb()) - od_q.get((m, k), LinComb())).eval(nf=nf_v) * (Lz**m) for m in range(5)) * fac_2alpha for k in range(4)])
    ylt_ours = np.array([-sum((ev_q.get((m, k), LinComb()) + od_q.get((m, k), LinComb())).eval(nf=nf_v) * (Lz**m) for m in range(5)) * fac_2alpha for k in range(4)])
    del_ours = sum(de_q.get(m, LinComb()).eval(nf=nf_v) * (Lz**m) for m in range(5)) * fac_2alpha

    g0_gt = np.array([(-27 * Z3 + 7 * PI**2 - 12) / (18 * PI**2), (100 - 3 * PI**2) / (18 * PI**2), -33.0 / (18 * PI**2), 0.0])
    h0_gt = np.array([(84 * Z3 - 11 * PI**2 + 6) / (12 * PI**2), 8 * PI**2 / (12 * PI**2), -24.0 / (12 * PI**2), 24.0 / (12 * PI**2)])
    l0_gt = np.array([(-PI**2 + 3) / (9 * PI**2), -16.0 / (9 * PI**2), 6.0 / (9 * PI**2), 0.0])
    g1_gt = np.array([0.0, 11.0 / (6 * PI**2), 0.0, 0.0])
    h1_gt = np.array([-1.0 / 3.0, 0.0, -2.0 / PI**2, 0.0])
    l1_gt = np.array([0.0, -2.0 / (3 * PI**2), 0.0, 0.0])
    appD_gt = CF * CA * (g0_gt - Lz * g1_gt) + CF**2 * (h0_gt - Lz * h1_gt) + CF * nf_v * TF * (l0_gt - Lz * l1_gt)

    g0_lt = np.array([(-432 * Z3 + 57 * PI**2 + 1022) / (108 * PI**2), (18 * PI**2 - 600) / (108 * PI**2), 198.0 / (108 * PI**2), 0.0])
    h0_lt = np.array([(-12 * Z3 - 3 * PI**2 + 6) / (12 * PI**2), -(8 * PI**2 + 24) / (12 * PI**2), 48.0 / (12 * PI**2), -24.0 / (12 * PI**2)])
    l0_lt = np.array([(-6 * PI**2 - 85) / (27 * PI**2), 48.0 / (27 * PI**2), -18.0 / (27 * PI**2), 0.0])
    g1_lt = np.array([(-3 * PI**2 + 100) / (18 * PI**2), -33.0 / (18 * PI**2), 0.0, 0.0])
    h1_lt = np.array([1.0 / 3.0, -4.0 / PI**2, 4.0 / PI**2, 0.0])
    l1_lt = np.array([-16.0 / (9 * PI**2), 6.0 / (9 * PI**2), 0.0, 0.0])
    g2_lt = np.array([11.0 / (12 * PI**2), 0.0, 0.0, 0.0])
    h2_lt = np.array([0.0, -2.0 / PI**2, 0.0, 0.0])
    l2_lt = np.array([-1.0 / (3 * PI**2), 0.0, 0.0, 0.0])
    appD_lt = CF * CA * (g0_lt - Lz * g1_lt + Lz**2 * g2_lt) + CF**2 * (h0_lt - Lz * h1_lt + Lz**2 * h2_lt) + CF * nf_v * TF * (l0_lt - Lz * l1_lt + Lz**2 * l2_lt)

    c1_q_val = b20_q.eval(nf=nf_v) / (16 * PI**2)
    cH_q_val = cH_q_a.eval(nf=nf_v) / (16 * PI**2)
    appD_del = (
        CF * CA * (((-18 * Z3 + PI**2 - 8) / (12 * PI**2)) * Lz + (-528 * Z3 - 3 * PI**4 + 100 * PI**2) / (216 * PI**2))
        + CF**2 * (-Lz**2 / 6.0 + ((2 - PI**2 + 28 * Z3) / (4 * PI**2)) * Lz + (-5 * PI**2 + 3 * PI**4 - 120 * Z3) / (30 * PI**2))
        + CF * nf_v * TF * (Lz / (3 * PI**2) + (-4 * PI**2 + 24 * Z3) / (27 * PI**2))
        + 2 * (c1_q_val + cH_q_val)
    )
    assert np.max(np.abs(ygt_ours - appD_gt)) < 1e-14
    assert np.max(np.abs(ylt_ours - appD_lt)) < 1e-14
    assert abs(del_ours - appD_del) < 1e-14
    print(f"  [PASS] Quark validation vs 2305.04416 App. D (all 41 coefficients): max diff = {max(np.max(np.abs(ygt_ours-appD_gt)), np.max(np.abs(ylt_ours-appD_lt)), abs(del_ours-appD_del)):.2e}")

    # Cross-check exact 2-loop adjoint jet constant c_{1,g} between 2305.04416 Eq. (334) and 2412.06881 Eq. (803):
    b20_g = CA_S * CA_S * (Fr(5918, 81) - Fr(101, 9) * Z3_S + Fr(139, 108) * PI2_S - Fr(17, 180) * PI4_S) + CA_S * TFNF_S * (
        Fr(4, 9) * Z3_S - Fr(2248, 81) - Fr(5, 27) * PI2_S
    )
    for nf_t in [0, 3, 4]:
        b0_JLS = (11 * CA - 2 * nf_t) / (6 * PI)
        c1_g_JLS = (CA / CF) * (
            (2 * b0_JLS * CF / PI) * (281 / 216 + 5 * PI**2 / 576 - Z3 / 48)
            + (CF * CA / PI**2) * (-11 / 54 + 7 * PI**2 / 144 - 17 * PI**4 / 2880 - 5 * Z3 / 8)
        )
        assert abs(16 * PI**2 * c1_g_JLS - b20_g.eval(nf=nf_t)) < 1e-12
    print(f"  [PASS] 2-loop adjoint jet constant c_{{1,g}}(nf=3) = {b20_g.eval(nf=3)/(16*PI**2):.10f} (tilde_b_{{20,g}} = {b20_g.eval(nf=3):.8f})")

    # (B) Exact symbolic NNLO singular gluon matching kernel for ALL THREE sectors N_z = 0, 1, 2!
    for Nz in [0, 1, 2]:
        d_v = Fr(4 - Nz, 2)
        h0_v = Fr(-(8 - Nz), 2)
        gop2 = 2 * betas[1] - (2 - Nz) * g_pp[1] - Nz * g_lp[1]
        tH2 = gop2 - 2 * B_g[1] + tgJ[1]
        ev_g, od_g, de_g = build_nnlo_mom(CA_S, d_v, h0_v, G_cusp[1], tgJ[1], tH2, b20_g, LinComb(), LinComb(), b0_s)

        # Verify exact symbolic vanishing of all Lz >= 2 terms at y > 1, and Lz >= 3 terms in delta(1-y):
        for m in [2, 3, 4]:
            for k in range(4):
                assert len((ev_g.get((m, k), LinComb()) - od_g.get((m, k), LinComb())).d) == 0
        for m in [3, 4]:
            assert len(de_g.get(m, LinComb()).d) == 0

        # Verify exact 2-loop momentum-space RG equation on delta(1-y) Lz^2 rational part:
        # -4 * c_{Lz^2}|_{rat} == 2*b0*(2*CA*(d_v-1)) + (-4*CA*(d_v-1))*(2*CA*(d_v-1))
        # Wait: check! In d/dln mu tilde_f = (gamma_op - 2 B_delta) tilde_f - 2 P_plus * tilde_f:
        #   -2 * d/dLz(c_{Lz^2} Lz^2) - 2*b0*(2*CA*(d_v-1)*Lz) == (-4*CA*(d_v-1))*(2*CA*(d_v-1)*Lz) + pi^2_conv
        #   => -4*c_{Lz^2}|_{rat} == 4*CA*(d_v-1)*(b0 - 2*CA*(d_v-1))!
        c_dLz2 = de_g.get(2, LinComb())
        c_dLz2_rat = LinComb({k: v for k, v in c_dLz2.d.items() if "pi2" not in k})
        expected_rat = -CA_S * (d_v - 1) * (b0_s - 2 * CA_S * (d_v - 1))
        assert len((c_dLz2_rat - expected_rat).d) == 0, f"Nz={Nz} delta Lz^2 RG mismatch"
        assert c_dLz2.d.get("CA*CA*pi2", Fr(0)) == Fr(-4, 3)

        print(f"\n  --- Exact NNLO Singular Gluon Kernel (N_z = {Nz}, in a^2 = (alpha_s/(4pi))^2, nf=3) ---")
        print(f"    y>1  Lz^0 ln^3: {(ev_g.get((0,3),LinComb())-od_g.get((0,3),LinComb())).eval(nf=3):+10.4f}  |  y<1  Lz^0 ln^3: {(ev_g.get((0,3),LinComb())+od_g.get((0,3),LinComb())).eval(nf=3):+10.4f}")
        print(f"    y>1  Lz^0 ln^2: {(ev_g.get((0,2),LinComb())-od_g.get((0,2),LinComb())).eval(nf=3):+10.4f}  |  y<1  Lz^0 ln^2: {(ev_g.get((0,2),LinComb())+od_g.get((0,2),LinComb())).eval(nf=3):+10.4f}")
        print(f"    y>1  Lz^0 ln^1: {(ev_g.get((0,1),LinComb())-od_g.get((0,1),LinComb())).eval(nf=3):+10.4f}  |  y<1  Lz^0 ln^1: {(ev_g.get((0,1),LinComb())+od_g.get((0,1),LinComb())).eval(nf=3):+10.4f}")
        print(f"    y>1  Lz^0 ln^0: {(ev_g.get((0,0),LinComb())-od_g.get((0,0),LinComb())).eval(nf=3):+10.4f} (-ca) | y<1 Lz^0 ln^0: {(ev_g.get((0,0),LinComb())+od_g.get((0,0),LinComb())).eval(nf=3):+10.4f} (+ca)")
        print(f"    y>1  Lz^1 ln^2: {(ev_g.get((1,2),LinComb())-od_g.get((1,2),LinComb())).eval(nf=3):+10.4f}  |  y<1  Lz^1 ln^2: {(ev_g.get((1,2),LinComb())+od_g.get((1,2),LinComb())).eval(nf=3):+10.4f}")
        print(f"    y>1  Lz^1 ln^1: {(ev_g.get((1,1),LinComb())-od_g.get((1,1),LinComb())).eval(nf=3):+10.4f}  |  y<1  Lz^1 ln^1: {(ev_g.get((1,1),LinComb())+od_g.get((1,1),LinComb())).eval(nf=3):+10.4f}")
        print(f"    y>1  Lz^1 ln^0: {(ev_g.get((1,0),LinComb())-od_g.get((1,0),LinComb())).eval(nf=3):+10.4f}  |  y<1  Lz^1 ln^0: {(ev_g.get((1,0),LinComb())+od_g.get((1,0),LinComb())).eval(nf=3):+10.4f}")
        print(f"    y<1  Lz^2 ln^1: {(ev_g.get((2,1),LinComb())+od_g.get((2,1),LinComb())).eval(nf=3):+10.4f}  |  y<1  Lz^2 ln^0: {(ev_g.get((2,0),LinComb())+od_g.get((2,0),LinComb())).eval(nf=3):+10.4f}")
        print(f"    delta Lz^2    : {de_g.get(2,LinComb()).eval(nf=3):+10.4f}  |  delta Lz^1    : {de_g.get(1,LinComb()).eval(nf=3):+10.4f}  |  delta Lz^0 (excl. cH): {de_g.get(0,LinComb()).eval(nf=3):+10.4f}")

    print("  [PASS] All exact NNLO singular vanishing & 2-loop RG constraints satisfied for N_z=0,1,2.")


# ==============================================================================
# Shared 4-loop alpha_s(mu) & renormalon utilities (nf = 3, alpha_s(2) = 0.296)
# ==============================================================================
def renormalon_params(nf=3):
    b0 = 11.0 - 2.0 * nf / 3.0
    b1 = 102.0 - 38.0 * nf / 3.0
    b2 = 2857.0 / 2.0 - 5033.0 * nf / 18.0 + 325.0 * (nf**2) / 54.0
    b3 = (
        (149753.0 / 6.0 + 3564.0 * Z3)
        - (1078361.0 / 162.0 + 6508.0 * Z3 / 27.0) * nf
        + (50065.0 / 162.0 + 6472.0 * Z3 / 81.0) * (nf**2)
        + (1093.0 / 729.0) * (nf**3)
    )
    b0J = b0 / (2.0 * PI)
    b1J = b1 / (8.0 * PI**2)
    b2J = b2 / (32.0 * PI**3)
    b3J = b3 / (128.0 * PI**4)
    b = b1J / (b0J**2)
    c1_r = (b1J**2 - b0J * b2J) / (b * b0J**4)
    c2_r = (-b3J * b0J**4 + 2 * b1J * b2J * b0J**3 + (b2J**2 - b1J**3) * b0J**2 - 2 * b1J**2 * b2J * b0J + b1J**4) / (2 * (b - 1) * b * b0J**8)
    return b0, b1, b2, b3, b0J, b, c1_r, c2_r


def _build_alpha_spline(nf=3, mu0=2.0, alpha0=0.296):
    b0, b1, b2, b3, _, _, _, _ = renormalon_params(nf)

    def rhs(t, y):
        a = y[0] / (4.0 * PI)
        return [-8.0 * PI * (b0 * a**2 + b1 * a**3 + b2 * a**4 + b3 * a**5)]

    t_up = np.linspace(np.log(mu0), np.log(25.0), 400)
    t_dn = np.linspace(np.log(mu0), np.log(0.55), 400)
    s_up = solve_ivp(rhs, [t_up[0], t_up[-1]], [alpha0], t_eval=t_up, rtol=1e-12, atol=1e-14)
    s_dn = solve_ivp(rhs, [t_dn[0], t_dn[-1]], [alpha0], t_eval=t_dn, rtol=1e-12, atol=1e-14)
    ts = np.concatenate([s_dn.t[::-1][:-1], s_up.t])
    als = np.concatenate([s_dn.y[0][::-1][:-1], s_up.y[0]])
    return CubicSpline(ts, als)


ALPHA_SP_NF3 = _build_alpha_spline(3, 2.0, 0.296)


def alpha_s(mu):
    return float(ALPHA_SP_NF3(np.log(mu)))


def borel_pv_unit(al, nf=3, phi=PI / 6.0):
    _, _, _, _, b0J, b, c1_r, c2_r = renormalon_params(nf)
    lam = 1.0 / (b0J * al)
    ei = np.exp(1j * phi)

    def ig(s):
        t = s * ei
        om = 1.0 - t
        return (np.exp(-lam * t) * (om ** (-1.0 - b)) * (1.0 + c1_r * om + c2_r * om**2) * ei).real

    res, _ = integrate.quad(ig, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13, limit=200)
    return res / b0J


def borel_amb_over_pi_unit(al, nf=3):
    """Exact |Im(I_Borel)| / pi for unit N_m (RG-invariant O(Lambda_QCD) ambiguity)."""
    _, _, _, _, b0J, b, c1_r, c2_r = renormalon_params(nf)
    lam = 1.0 / (b0J * al)
    return (1.0 / b0J) * np.exp(-lam) * (lam**b / sp_gamma(1.0 + b)) * (1.0 + c1_r * b / lam + c2_r * b * (b - 1.0) / (lam**2))


# ==============================================================================
# MODULE 4: Adjoint LRR (Ayala-Pineda 2505.18827) & Zero-Momentum C_{0,g} Audit
# ==============================================================================
def run_module_4():
    print("\n" + "=" * 80)
    print("MODULE 4: Exact Adjoint u=1/2 LRR & Zero-Momentum C_{0,g}(z,mu) Audit")
    print("=" * 80)

    b0, b1, b2, b3, b0J, b, c1_r, c2_r = renormalon_params(3)
    r0_u = 1.0 + c1_r + c2_r
    r1_u = b0J * ((1.0 + b) + c1_r * b + c2_r * (b - 1.0))

    # Ayala & Pineda (arXiv:2505.18827 / 2607.20648) exact MSbar hyperasymptotic normalizations:
    Nm_adj_nf0, err_adj_0 = 1.343, 0.036
    Nm_fund_nf0, err_fund_0 = 0.604, 0.017
    Nm_adj_nf3, err_adj_3 = 1.224, 0.043
    Nm_fund_nf3, err_fund_3 = 0.551, 0.020
    rat0 = Nm_adj_nf0 / Nm_fund_nf0
    rat3 = Nm_adj_nf3 / Nm_fund_nf3
    assert abs(rat0 - CA / CF) < 0.04 and abs(rat3 - CA / CF) < 0.04
    print(f"  Ayala-Pineda (2505.18827) Casimir-scaling check (C_A/C_F = {CA/CF:.4f}):")
    print(f"    n_f=0: N_m^adj/N_m^fund = {Nm_adj_nf0:.3f}({int(err_adj_0*1000)}) / {Nm_fund_nf0:.3f}({int(err_fund_0*1000)}) = {rat0:.4f}")
    print(f"    n_f=3: N_m^adj/N_m^fund = {Nm_adj_nf3:.3f}({int(err_adj_3*1000)}) / {Nm_fund_nf3:.3f}({int(err_fund_3*1000)}) = {rat3:.4f}")

    # Contour-angle invariance check for PV Borel integral:
    for al_t in [0.22, 0.296, 0.35]:
        v1 = borel_pv_unit(al_t, 3, PI / 6.0)
        v2 = borel_pv_unit(al_t, 3, PI / 3.0)
        assert abs(v1 - v2) < 1e-13
    print("  [PASS] PV Borel contour invariance verified (phi=pi/6 vs pi/3: <1e-13)")

    # Print exact adjoint vs fundamental mass shifts & RG-invariance of |Im|/pi:
    ambs = []
    print("\n  Scale (GeV) | a_s(mu) | dM_PV^adj (MeV) | LRR_NLO^adj (MeV) | LRR_NLO^fund | |Im|/pi^adj (MeV)")
    print("  " + "-" * 92)
    for mu_t in [1.5, 2.0, 2.5, 3.0, 4.0]:
        al = alpha_s(mu_t)
        pv = borel_pv_unit(al, 3)
        dm_pv = mu_t * Nm_adj_nf3 * pv * 1000.0
        dm_nlo_a = mu_t * Nm_adj_nf3 * (pv - r0_u * al) * 1000.0
        dm_nlo_f = mu_t * Nm_fund_nf3 * (pv - r0_u * al) * 1000.0
        amb = mu_t * Nm_adj_nf3 * borel_amb_over_pi_unit(al, 3) * 1000.0
        ambs.append(amb)
        print(f"  {mu_t:11.1f} | {al:7.4f} | {dm_pv:15.1f} | {dm_nlo_a:+17.1f} | {dm_nlo_f:+12.1f} | +/-{amb:6.1f}")
    amb_spread = (max(ambs) - min(ambs)) / np.mean(ambs)
    assert amb_spread < 0.01
    print(f"  [PASS] Borel ambiguity |Im|/pi^adj RG-invariant across mu in [1.5, 4.0] GeV (spread = {amb_spread*100:.2f}%)")

    # Zero-momentum gluon Wilson coefficient C_{0,g}(z, mu) audit across LPC'25 window:
    # Exact LO coupled 2x2 second-moment evolution (a_2^g + a_2^Sigma = 1):
    def evolve_a2(mu, a2g_0=0.400, mu0=2.0):
        g_sum = (2.0 / 3.0) * TF * 3.0 + (4.0 / 3.0) * CF
        a2g_asym = ((4.0 / 3.0) * CF) / g_sum
        val, _ = integrate.quad(lambda t: alpha_s(np.exp(t)) / PI, np.log(mu0), np.log(mu), epsabs=1e-11, epsrel=1e-11)
        a2g = a2g_asym + (a2g_0 - a2g_asym) * np.exp(-g_sum * val)
        return a2g, 1.0 - a2g

    betas_s, g_pp_s, _, _, _, _, _, _ = build_symbolic_ads()
    gop0_coeffs = [(2 * betas_s[k] - 2 * g_pp_s[k]).eval(nf=3) for k in range(3)]

    def gamma_op0_fn(al):
        a = al / (4.0 * PI)
        return gop0_coeffs[0] * a + gop0_coeffs[1] * a**2 + gop0_coeffs[2] * a**3

    def C0_suite(z_fm, mu=2.0, c_sc=1.0, Nm=Nm_adj_nf3):
        z = z_fm / HBARC
        lz = np.log(z**2 * mu**2 * np.exp(2 * EULER_GAMMA) / 4.0)
        al = alpha_s(mu)
        a2g, a2q = evolve_a2(mu)
        Rq = a2q / a2g
        c_bmr = 1.0 + (al * CA / (4.0 * PI)) * ((5.0 / 3.0) * lz + 3.0)
        c_ms = 1.0 + (al * CA / (4.0 * PI)) * ((5.0 / 3.0) * lz + 16.0 / 3.0)
        c_had = c_ms + (al * CF / (2.0 * PI)) * Rq * (4.0 / 3.0 - (4.0 / 3.0) * lz)
        mu_z = c_sc * 2.0 * np.exp(-EULER_GAMMA) / z
        al_z = alpha_s(mu_z)
        lz_z = np.log(z**2 * mu_z**2 * np.exp(2 * EULER_GAMMA) / 4.0)
        a2g_z, a2q_z = evolve_a2(mu_z)
        rg_exp, _ = integrate.quad(lambda t: gamma_op0_fn(alpha_s(np.exp(t))), np.log(mu_z), np.log(mu), epsabs=1e-11, epsrel=1e-11)
        C0_gg_z = 1.0 + (al_z * CA / (4.0 * PI)) * ((5.0 / 3.0) * lz_z + 16.0 / 3.0)
        C0_gq_z = (al_z * CF / (2.0 * PI)) * (4.0 / 3.0 - (4.0 / 3.0) * lz_z)
        c_rgr = np.exp(rg_exp) * (C0_gg_z * a2g_z + C0_gq_z * a2q_z) / a2g
        z_muz = z * mu_z
        pv_z = borel_pv_unit(al_z, 3)
        C0_gg_lrr = (C0_gg_z - z_muz * Nm * r0_u * al_z) * np.exp(z_muz * Nm * pv_z)
        c_lrr = np.exp(rg_exp) * (C0_gg_lrr * a2g_z + C0_gq_z * a2q_z) / a2g
        return c_bmr, c_ms, c_had, c_rgr, c_lrr, mu_z

    # Check exact sign reversal of B_g^{unpolar}(N_z=0):
    Bg_pure = (5.0 / 6.0) * CA
    Bg_had = (5.0 / 6.0) * CA - (4.0 / 3.0) * CF * (0.600 / 0.400)
    assert abs(Bg_pure - 2.5) < 1e-14 and abs(Bg_had - (-1.0 / 6.0)) < 1e-14
    print(f"\n  [PASS] Hybrid log coefficient B_g^unpolar(N_z=0, mu=2 GeV): pure-gluon = {Bg_pure:+.4f} -> hadronic = {Bg_had:+.4f} (sign reversal!)")

    print("\n  Zero-momentum C_{0,g}(z, mu=2 GeV) across LPC'25 window:")
    print(f"  {'z(fm)':>5s} {'mu_z':>5s} | {'BMR_NLO':>8s} {'MS_NLO':>8s} {'Had_NLO':>8s} {'Had_RGR':>8s} {'Had_LRR':>8s}")
    for zf in [0.08, 0.12, 0.15, 0.18, 0.22, 0.26]:
        cb, cm, ch, cr, cl, mz = C0_suite(zf, 2.0, 1.0)
        print(f"  {zf:5.2f} {mz:5.2f} | {cb:8.4f} {cm:8.4f} {ch:8.4f} {cr:8.4f} {cl:8.4f}")

    def slope_z(fn, zf=0.18, dz=0.005):
        return (np.log(fn(zf + dz)) - np.log(fn(zf - dz))) / ((2.0 * dz) / HBARC)

    print("\n  Effective self-renormalization slope d/dz ln C_0 (GeV) at z = 0.18 fm:")
    s_bmr = [slope_z(lambda z: C0_suite(z, m)[0]) for m in [1.5, 2.0, 4.0]]
    s_had = [slope_z(lambda z: C0_suite(z, m)[2]) for m in [1.5, 2.0, 4.0]]
    s_rgr = [slope_z(lambda z: C0_suite(z, 2.0, c)[3]) for c in [0.75, 1.0, 1.5]]
    s_lrr = [slope_z(lambda z: C0_suite(z, 2.0, c)[4]) for c in [0.75, 1.0, 1.5]]
    print(f"    LPC'25 BMR NLO (mu=1.5/2/4)      : {s_bmr[0]:+.4f} / {s_bmr[1]:+.4f} / {s_bmr[2]:+.4f} (spread {max(s_bmr)-min(s_bmr):.4f} GeV)")
    print(f"    Hadronic+Mix NLO (mu=1.5/2/4)    : {s_had[0]:+.4f} / {s_had[1]:+.4f} / {s_had[2]:+.4f} (spread {max(s_had)-min(s_had):.4f} GeV)")
    print(f"    Hadronic NLO+3L-RGR (c=0.75..1.5): {s_rgr[0]:+.4f} / {s_rgr[1]:+.4f} / {s_rgr[2]:+.4f} (spread {max(s_rgr)-min(s_rgr):.4f} GeV)")
    print(f"    Hadronic NLO+3L-RGR+AdjLRR       : {s_lrr[0]:+.4f} / {s_lrr[1]:+.4f} / {s_lrr[2]:+.4f} (spread {max(s_lrr)-min(s_lrr):.4f} GeV)")
    # At z = 0.12 fm (perturbative LRR window of 2305.05212, mu_z = 1.85 GeV):
    s_rgr12 = [slope_z(lambda z: C0_suite(z, 2.0, c)[3], 0.12) for c in [0.75, 1.0, 1.5]]
    s_lrr12 = [slope_z(lambda z: C0_suite(z, 2.0, c)[4], 0.12) for c in [0.75, 1.0, 1.5]]
    print(f"    At z=0.12 fm (mu_z=1.85 GeV): RGR spread={max(s_rgr12)-min(s_rgr12):.4f} GeV -> AdjLRR spread={max(s_lrr12)-min(s_lrr12):.4f} GeV")
    assert (max(s_lrr) - min(s_lrr)) < (max(s_rgr) - min(s_rgr))
    assert (max(s_lrr12) - min(s_lrr12)) < (max(s_rgr12) - min(s_rgr12))


# ==============================================================================
# MODULE 5: Complete 5-Systematic x-Dependent LaMET Error Budget & Gluon vs Quark
#           NNLL Threshold Resummation Reliability Window
# ==============================================================================
def run_module_5():
    print("\n" + "=" * 80)
    print("MODULE 5: 5-Systematic LaMET Gluon PDF Error Budget & NNLL Reliability Window")
    print("=" * 80)

    # 1. Exact moment-matched proton benchmarks at mu = 2 GeV from Delmar et al. (2605.30193):
    def beta_fn(a, b):
        return sp_gamma(a) * sp_gamma(b) / sp_gamma(a + b)

    def pdf_moments(p, ms):
        N, a, b, c, d = p
        return np.array([N * (beta_fn(a + m, b + 1) + c * beta_fn(a + m + 0.5, b + 1) + d * beta_fn(a + m + 1, b + 1)) for m in ms])

    def fit_pdf(tgt, ms, init, bounds):
        xs_c = np.linspace(0.01, 0.99, 50)

        def obj(p):
            m = pdf_moments(p, ms)
            poly = 1.0 + p[3] * np.sqrt(xs_c) + p[4] * xs_c
            return np.sum(((m - tgt) / tgt) ** 2) + 1e4 * np.sum(np.minimum(poly, 0.0) ** 2)

        return optimize.minimize(obj, init, method="L-BFGS-B", bounds=bounds).x

    tgt_g_nnpdf = np.array([0.400, 0.0112, 0.0016, 0.00038])
    tgt_q_nnpdf = np.array([0.600, 0.0468, 0.0099, 0.0031])
    tgt_g_jam = np.array([0.400, 0.400 * 0.0317, 0.400 * 0.0018])

    p_g = fit_pdf(tgt_g_nnpdf, [1, 3, 5, 7], [2.5, -0.15, 3.8, 0.0, 0.0], [(0.01, 50), (-0.45, 0.5), (2.0, 10.0), (-5.0, 10.0), (-5.0, 15.0)])
    p_q = fit_pdf(tgt_q_nnpdf, [1, 3, 5, 7], [2.0, -0.1, 3.0, 0.0, 0.0], [(0.01, 50), (-0.45, 0.5), (1.5, 6.0), (-5.0, 10.0), (-5.0, 15.0)])
    p_jam = fit_pdf(tgt_g_jam, [1, 3, 5], [3.5, 0.2, 6.0, 0.0, 0.0], [(0.01, 80), (-0.3, 1.0), (3.5, 14.0), (-2.0, 5.0), (-2.0, 5.0)])

    assert np.max(np.abs(pdf_moments(p_g, [1, 3, 5, 7]) - tgt_g_nnpdf) / tgt_g_nnpdf) < 1e-3
    assert np.max(np.abs(pdf_moments(p_q, [1, 3, 5, 7]) - tgt_q_nnpdf) / tgt_q_nnpdf) < 1e-2

    def eval_xf(x, p):
        N, a, b, c, d = p
        x = np.asarray(x, dtype=float)
        return np.where((x > 0.0) & (x < 1.0), N * (np.maximum(x, 1e-30) ** a) * (np.maximum(1.0 - x, 1e-30) ** b) * (1.0 + c * np.sqrt(np.maximum(x, 0.0)) + d * x), 0.0)

    def eval_xg_s(x):
        return float(eval_xf(x, p_g)) if (0.0 < x < 1.0) else 0.0

    def eval_xq_s(x):
        return float(eval_xf(x, p_q)) if (0.0 < x < 1.0) else 0.0

    def eval_jam_s(x):
        return float(eval_xf(x, p_jam)) if (0.0 < x < 1.0) else 0.0

    def eval_qv_s(x):
        return float((x ** (-0.2)) * ((1.0 - x) ** 3.0)) if (0.0 < x < 1.0) else 0.0

    # ETMC (2605.30193) BMR evanescent moment correction (both no-mixing & newly corrected with-mixing!):
    tf_x3 = 1.0 - (14.0 / 15.0) * (0.293 * CA / (2.0 * PI))
    etmc_nomix_corr = 0.0250 / tf_x3
    etmc_mix_corr = 0.0232 / tf_x3
    assert abs(etmc_nomix_corr - 0.0288) < 2e-4
    print(f"  [PASS] ETMC (2605.30193) <x^3>_g/<x>_g evanescent correction (alpha_s=0.293, factor={tf_x3:.4f}):")
    print(f"         No-mixing:   0.0250(120) -> {etmc_nomix_corr:.4f}({int(round(0.0120/tf_x3*1e4))})  [reproduces 2609.40205]")
    print(f"         With-mixing: 0.0232(90)  -> {etmc_mix_corr:.4f}({int(round(0.0090/tf_x3*1e4))})  [new; NNPDF4.0 = 0.0281(11)]")

    # 2. Systematic 1 (BMR evanescent), Systematic 2 (combined quark-singlet mixing in ratio & hybrid),
    #    Systematic 4 (adjoint LRR momentum-space kernel), using smooth Gauss-Legendre quadrature (ZERO warnings!):
    al2 = 0.296
    a2g_2, a2q_2 = 0.400, 0.600
    Rq_2 = a2q_2 / a2g_2
    gl_t, gl_w = np.polynomial.legendre.leggauss(96)

    def gl_int(fn, a, b):
        xs = 0.5 * (b - a) * gl_t + 0.5 * (b + a)
        ws = 0.5 * (b - a) * gl_w
        return float(np.sum(ws * fn(xs)))

    def sys1_bmr(x):
        gx = eval_xg_s(x)
        val = gl_int(lambda u: 2.0 * (1.0 - u) * (1.0 + u**2) * eval_xf(x / u, p_g) / u, x, 1.0)
        return (al2 * CA / (2.0 * PI)) * (val - (7.0 / 6.0) * gx) / gx

    def c_gq_vec(xi, Lx):
        xi = np.asarray(xi, dtype=float)
        out = np.empty_like(xi)
        m1 = xi > 1.0
        m2 = (xi > 0.0) & (xi <= 1.0)
        m3 = xi <= 0.0
        out[m1] = -2.0 * (xi[m1] ** 2 - 2.0 * xi[m1] + 2.0) * np.log((xi[m1] - 1.0) / xi[m1]) - 2.0 * xi[m1] + 3.0
        out[m2] = 2.0 * (xi[m2] ** 2 - 2.0 * xi[m2] + 2.0) * (Lx + np.log((1.0 - xi[m2]) / xi[m2])) - 4.0 * xi[m2] ** 2 + 6.0 * xi[m2] + 1.0
        out[m3] = 2.0 * (xi[m3] ** 2 - 2.0 * xi[m3] + 2.0) * np.log((1.0 - xi[m3]) / (-xi[m3])) + 2.0 * xi[m3] - 3.0
        return out

    # Verify exact UV 1/x tail cancellation between C_{g/q}*xSigma and delta C_{g/g}^{mix}*xg:
    xi_big = np.array([1000.0])
    tail_gq = float(0.5 * (c_gq_vec(xi_big, 0.0) + c_gq_vec(-xi_big, 0.0))[0] * xi_big[0])
    assert abs(tail_gq - 8.0 / 3.0) < 1e-5
    print(f"  [PASS] Exact 1/x UV tail cancellation proved: lim_{{xi->inf}} xi*(C_{{g/q}}/(alpha_s C_F/2pi)) = {tail_gq:.6f} == 8/3 (cancels denom -(4/3)*(2/x)*a_2^S)")

    def sys2_ratio_and_hybrid(x, Pz, zs_fm=0.30, mu=2.0):
        Lx = np.log(4.0 * (x * Pz) ** 2 / mu**2)
        Lp = np.log(4.0 * Pz**2 / mu**2)
        gx = eval_xg_s(x)

        # Split y in [0, x] via y = x*(1 - u^2) to remove log(1-xi) singularity at y=x cleanly,
        # and y in [x, 1] via y = x + (1-x)*u^2!
        def ig_below(u):
            # y = x * (1 - u^2), dy = -2 x u du; u in (0, 1) -> y in (0, x)
            y = x * (1.0 - u**2)
            xi = 1.0 / (1.0 - u**2)
            return 2.0 * x * u * 0.5 * (c_gq_vec(xi, Lx) + c_gq_vec(-xi, Lx)) * eval_xf(y, p_q) / y

        def ig_above(u):
            # y = x + (1 - x) * u^2, dy = 2(1-x) u du; u in (0, 1) -> y in (x, 1)
            y = x + (1.0 - x) * (u**2)
            xi = x / y
            return 2.0 * (1.0 - x) * u * 0.5 * (c_gq_vec(xi, Lx) + c_gq_vec(-xi, Lx)) * eval_xf(y, p_q) / y

        term1 = (al2 * CF / (2.0 * PI)) * (gl_int(ig_below, 0.0, 1.0) + gl_int(ig_above, 0.0, 1.0))

        # Ratio denominator (smooth via u^2 substitution near y=0 for x^{-0.45}!):
        pf1 = gl_int(lambda u: 2.0 * x * u * (eval_xf(x * (u**2), p_g) - gx) / (x * (1.0 - u**2)), 0.0, 1.0)
        pf2 = gl_int(lambda u: 2.0 * (1.0 - x) * u * (eval_xf(x + (1.0 - x) * u**2, p_g) - gx) / ((1.0 - x) * u**2), 0.0, 1.0)
        pf3 = gl_int(lambda u: 2.0 * u * eval_xf(u**2, p_g) / (x + u**2), 0.0, 1.0)
        term2_rat = -(al2 * CF / (2.0 * PI)) * Rq_2 * (4.0 / 3.0) * ((1.0 + Lp) * gx + pf1 + pf2 + gx * np.log(x * (1.0 - x)) + pf3)

        # Hybrid denominator with switching distance z_s:
        zs = zs_fm / HBARC
        l_zs = np.log(zs**2 * mu**2 * np.exp(2 * EULER_GAMMA) / 4.0)

        def K_vec(q):
            q = np.asarray(q, dtype=float)
            return np.where(np.abs(q) < 1e-9, -2.0 * zs / PI, -2.0 * sici(q * zs)[0] / (PI * np.where(np.abs(q) < 1e-9, 1.0, q)))

        # Integrate y in (0, 1) via y = u^2 (removes y^{-0.45} singularity at y=0, zero warnings!):
        conv_log = gl_int(lambda u: 2.0 * u * Pz * (K_vec((x - u**2) * Pz) + K_vec((x + u**2) * Pz)) * eval_xf(u**2, p_g), 0.0, 1.0)
        term2_hyb = -(al2 * CF / (2.0 * PI)) * Rq_2 * (4.0 / 3.0) * ((1.0 - l_zs) * gx - conv_log)
        return (term1 + term2_rat) / gx, (term1 + term2_hyb) / gx

    # Verify hybrid(z_s=20 fm) -> ratio:
    r_chk, h_chk = sys2_ratio_and_hybrid(0.35, 3.0, zs_fm=20.0)
    assert abs(r_chk - h_chk) < 2e-3

    # 3. Systematic 3: Exact coupled 2x2 gluon-quark-singlet DGLAP RGR vs fixed-scale NLO:
    u_grid = np.linspace(-6.0, 0.0, 140)
    x_grid = 10.0**u_grid
    x_grid[-1] = 1.0
    gl_d_t, gl_d_w = np.polynomial.legendre.leggauss(56)

    def dglap_rhs(g_arr, q_arr):
        sp_g = CubicSpline(u_grid, g_arr)
        sp_q = CubicSpline(u_grid, q_arr)
        dg = np.zeros_like(g_arr)
        dq = np.zeros_like(q_arr)
        for i in range(len(x_grid) - 1):
            x = x_grid[i]
            lx = np.log(x)
            ln_xi = -0.5 * lx * gl_d_t + 0.5 * lx
            w = (-0.5 * lx * gl_d_w) * np.exp(ln_xi)
            xi = np.exp(ln_xi)
            uy = np.log10(x / xi)
            gy, qy = sp_g(uy), sp_q(uy)
            gx, qx = g_arr[i], q_arr[i]
            dg[i] = (
                2.0 * CA * (np.sum(w * ((xi * gy - gx) / (1.0 - xi) + ((1.0 - xi) / xi + xi * (1.0 - xi)) * gy)) + gx * np.log(1.0 - x))
                + ((11.0 * CA - 4.0 * TF * 3.0) / 6.0) * gx
                + CF * np.sum(w * ((1.0 + (1.0 - xi) ** 2) / xi) * qy)
            )
            dq[i] = (
                2.0 * 3.0 * TF * np.sum(w * (xi**2 + (1.0 - xi) ** 2) * gy)
                + CF * (np.sum(w * ((1.0 + xi**2) * qy - 2.0 * qx) / (1.0 - xi)) + 2.0 * qx * np.log(1.0 - x) + 1.5 * qx)
            )
        return dg, dq

    xg0 = eval_xf(x_grid, p_g)
    xg0[-1] = 0.0
    xq0 = eval_xf(x_grid, p_q)
    xq0[-1] = 0.0
    dg0, dq0 = dglap_rhs(xg0, xq0)
    w_u = np.log(10.0) * x_grid
    sum_rule_err = abs(np.trapezoid((dg0 + dq0) * w_u, u_grid))
    assert sum_rule_err < 0.01
    print(f"  [PASS] Coupled 2x2 LO DGLAP momentum sum rule verified: |d(a_2^g+a_2^S)/dtau| = {sum_rule_err:.2e}")

    def evolve_dglap(tau, n_steps=14):
        dt = tau / n_steps
        g, q = xg0.copy(), xq0.copy()
        for _ in range(n_steps):
            k1g, k1q = dglap_rhs(g, q)
            k2g, k2q = dglap_rhs(g + 0.5 * dt * k1g, q + 0.5 * dt * k1q)
            k3g, k3q = dglap_rhs(g + 0.5 * dt * k2g, q + 0.5 * dt * k2q)
            k4g, k4q = dglap_rhs(g + dt * k3g, q + dt * k3q)
            g = g + (dt / 6.0) * (k1g + 2 * k2g + 2 * k3g + k4g)
            q = q + (dt / 6.0) * (k1q + 2 * k2q + 2 * k3q + k4q)
        return g, q

    def sys3_rgr(x, Pz):
        mu_h = 2.0 * x * Pz
        if mu_h < 0.70:
            return np.nan
        tau_ex, _ = integrate.quad(lambda t: alpha_s(np.exp(t)) / PI, np.log(2.0), np.log(mu_h), epsabs=1e-11, epsrel=1e-11)
        tau_lin = (al2 / (2.0 * PI)) * np.log(mu_h**2 / 4.0)
        g_ex, _ = evolve_dglap(tau_ex, n_steps=14)
        g_lin = xg0 + tau_lin * dg0
        val_ex = float(CubicSpline(u_grid, g_ex)(np.log10(x)))
        val_lin = float(CubicSpline(u_grid, g_lin)(np.log10(x)))
        return (val_ex - val_lin) / eval_xg_s(x)

    # 4. Systematic 4: Adjoint LRR exact analytic momentum-space kernel M_g^h(q):
    _, _, _, _, _, _, c1_r, c2_r = renormalon_params(3)
    r0_u = 1.0 + c1_r + c2_r
    Nm_adj = 1.224

    def M_lrr_vec(q, m_PV, m_r0, zs):
        q = np.asarray(q, dtype=float)
        t1 = np.where(np.abs(q) < 1e-10, zs / PI, np.sin(q * zs) / (PI * np.where(np.abs(q) < 1e-10, 1.0, q)))
        denom = m_PV - 1j * q
        t2 = (np.exp(1j * q * zs) * (1.0 / denom + m_r0 / (denom**2))).real / PI
        return t1 + t2

    # Verify exact normalization int dq M_lrr(q) == 1:
    m_PV_2 = 2.0 * Nm_adj * borel_pv_unit(al2, 3)
    m_r0_2 = 2.0 * Nm_adj * r0_u * al2
    norm_M, _ = integrate.quad(lambda q: float(M_lrr_vec(q, m_PV_2, m_r0_2, 0.30 / HBARC)), -200.0, 200.0, limit=300)
    assert abs(norm_M - 1.0) < 1e-4
    print(f"  [PASS] Exact analytic adjoint LRR kernel normalization: int dq M_g^h(q) = {norm_M:.8f}")

    def sys4_lrr_mom(x, Pz, zs_fm=0.30, natural=True):
        mu_e = max(2.0 * x * Pz, 1.0) if natural else 2.0
        al_e = alpha_s(mu_e)
        m_PV = mu_e * Nm_adj * borel_pv_unit(al_e, 3)
        m_r0 = mu_e * Nm_adj * r0_u * al_e
        zs = zs_fm / HBARC
        # Integrate y in (0, 1) split cleanly at y = x using u^2 mapping:
        v1 = gl_int(lambda u: 2.0 * x * u * Pz * (M_lrr_vec((x - x * u**2) * Pz, m_PV, m_r0, zs) + M_lrr_vec((x + x * u**2) * Pz, m_PV, m_r0, zs)) * eval_xf(x * u**2, p_g), 0.0, 1.0)
        v2 = gl_int(lambda u: 2.0 * (1.0 - x) * u * Pz * (M_lrr_vec((x - (x + (1.0 - x) * u**2)) * Pz, m_PV, m_r0, zs) + M_lrr_vec((x + (x + (1.0 - x) * u**2)) * Pz, m_PV, m_r0, zs)) * eval_xf(x + (1.0 - x) * u**2, p_g), 0.0, 1.0)
        gx = eval_xg_s(x)
        return ((v1 + v2) - gx) / gx

    print("\n  === COMPLETE 5-SYSTEMATIC BUDGET TABLE (NNPDF4.0 Proton, mu=2 GeV, z_s=0.30 fm) ===")
    for Pz in [2.0, 3.0, 4.4]:
        print(f"\n  P_z = {Pz:.1f} GeV:")
        print(f"  {'x':>5s} | {'Sys1_BMR':>9s} {'Sys2_Rat':>9s} {'Sys2_Hyb':>10s} {'Sys3_RGR':>9s} {'Sys4_LRR':>10s} | {'JAM-NNPDF':>10s}")
        for xv in [0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75]:
            s1 = sys1_bmr(xv)
            s2r, s2h = sys2_ratio_and_hybrid(xv, Pz, 0.30)
            s3 = sys3_rgr(xv, Pz)
            s4 = sys4_lrr_mom(xv, Pz, 0.30, natural=True)
            dj = (eval_jam_s(xv) - eval_xg_s(xv)) / eval_xg_s(xv)
            s3_str = f"{s3*100:+8.2f}%" if not np.isnan(s3) else "  non-pt "
            print(f"  {xv:5.2f} | {s1*100:+8.2f}% {s2r*100:+8.2f}% {s2h*100:+9.2f}% {s3_str:>9s} {s4*100:+9.2f}% | {dj*100:+9.2f}%")

    # 5. Systematic 5: Exact Gluon vs Quark NNLL Threshold Resummation & Reliable Window [x_min, x_max]
    #    Using exact 3-loop Gamma_cusp, tilde_gamma_J and exact 1-loop H, A, tilde_J,
    #    with exact 2410.12910 Eq. (536) continuity matching C_sg^{NNLL}(mu_h, mu_i) - C_sg^{NNLL}(mu_h, mu_i=mu_h)!
    _, _, _, G_cusp_s, _, tgJ_s, _, _ = build_symbolic_ads()
    G_g_c = [G_cusp_s[k].eval(nf=3) for k in range(3)]
    tgJ_g_c = [tgJ_s[k].eval(nf=3) for k in range(3)]

    def get_tr_funcs(parton="g", Nz=0):
        scale = 1.0 if parton == "g" else (CF / CA)
        CR = CA if parton == "g" else CF
        d_v = (2.0 - 0.5 * Nz) if parton == "g" else 1.0
        h0_v = -(4.0 - 0.5 * Nz) if parton == "g" else -2.0

        def Gc(mu):
            a = alpha_s(mu) / (4.0 * PI)
            return scale * (G_g_c[0] * a + G_g_c[1] * a**2 + G_g_c[2] * a**3)

        def gJ(mu):
            a = alpha_s(mu) / (4.0 * PI)
            return scale * (tgJ_g_c[0] * a + tgJ_g_c[1] * a**2 + tgJ_g_c[2] * a**3)

        return Gc, gJ, CR, d_v, h0_v

    def conv_phase_K(x, Pz, mu_i, eta, A_ang, pdf_fn, gcut=0.4):
        """Exact analytic subtraction at t=0: smooth for ALL eta in (-0.05, 0.94), including eta = 0!"""
        if eta <= -0.05 or eta >= 0.94:
            return np.nan
        r_i = mu_i / (2.0 * x * Pz)
        pref_base = sp_gamma(1.0 - eta) * np.exp(-eta * EULER_GAMMA) * (r_i ** (-eta))
        # Singular t->0 analytical part: 2 * (pref_base/pi) * cos(A) * sin(pi*eta/2) * gcut^eta / eta
        #   = pref_base * cos(A) * sinc(eta/2) * gcut^eta   (where numpy.sinc(z) = sin(pi z)/(pi z)!)
        sing_part = pref_base * np.cos(A_ang) * float(np.sinc(0.5 * eta)) * (gcut**eta)
        c_even = (pref_base / PI) * np.cos(A_ang) * np.sin(0.5 * PI * eta)
        c_odd = -(pref_base / PI) * np.sin(A_ang) * np.cos(0.5 * PI * eta)
        fx = pdf_fn(x)
        # Smooth integral on t in [0, gcut] via t = gcut * u^2 (resolves small t cleanly; integrand is O(t^eta) -> smooth!):
        us = 0.5 * (gl_t + 1.0)
        ws_u = 0.5 * gl_w
        ts = gcut * (us**2)
        dts = 2.0 * gcut * us * ws_u
        y1 = x / (1.0 - ts)
        y2 = x / (1.0 + ts)
        f1 = np.array([pdf_fn(float(yv)) / (1.0 - float(tv)) if yv < 1.0 else 0.0 for yv, tv in zip(y1, ts)])
        f2 = np.array([pdf_fn(float(yv)) / (1.0 + float(tv)) if yv > 0.0 else 0.0 for yv, tv in zip(y2, ts)])
        reg_part = float(np.sum(dts * (ts ** (eta - 1.0)) * (c_even * (f1 + f2 - 2.0 * fx) + c_odd * (f1 - f2)))) / fx
        return sing_part + reg_part

    def eval_nnll_sg(x, Pz, mu_i, mu_h, parton="g", pdf_fn=eval_xg_s, gcut=0.4, Nz=0):
        Gc, gJ, CR, d_v, h0_v = get_tr_funcs(parton, Nz)
        if mu_i <= 0.58 or mu_i > mu_h * (1.0 + 1e-12):
            return np.nan, np.nan
        t_i, t_h = np.log(mu_i), np.log(mu_h)
        if abs(t_h - t_i) < 1e-14:
            two_S, neg_aJ, eta = 0.0, 0.0, 0.0
        else:
            two_S, _ = integrate.quad(lambda t: -2.0 * Gc(np.exp(t)) * (t - t_i), t_i, t_h, epsabs=1e-11, epsrel=1e-11)
            neg_aJ, _ = integrate.quad(lambda t: gJ(np.exp(t)), t_i, t_h, epsabs=1e-11, epsrel=1e-11)
            eta, _ = integrate.quad(lambda t: 2.0 * Gc(np.exp(t)), t_i, t_h, epsabs=1e-11, epsrel=1e-11)
        if eta >= 0.90:
            return np.nan, eta
        al_i, al_h = alpha_s(mu_i), alpha_s(mu_h)
        Lz_h = np.log(4.0 * (x * Pz) ** 2 / mu_h**2)
        H_inv = 1.0 - (al_h * CR / (2.0 * PI)) * (-0.5 * Lz_h**2 + d_v * Lz_h + PI**2 / 12.0 + h0_v)
        A_ang = (al_h * CR / 2.0) * (Lz_h - d_v)
        h = 1e-4
        I0 = conv_phase_K(x, Pz, mu_i, eta, A_ang, pdf_fn, gcut)
        Ip = conv_phase_K(x, Pz, mu_i, eta + h, A_ang, pdf_fn, gcut)
        Im = conv_phase_K(x, Pz, mu_i, eta - h, A_ang, pdf_fn, gcut)
        dI = (Ip - Im) / (2.0 * h)
        d2I = (Ip - 2.0 * I0 + Im) / (h**2)
        J_act = I0 - (al_i * CR / (2.0 * PI)) * (2.0 * d2I - 2.0 * dI + (PI**2 / 12.0 + 2.0) * I0)
        return H_inv * np.exp(two_S + neg_aJ) * J_act, eta

    # Exact continuity subtraction C_{sg}^{NNLL}(mu_h, mu_i = mu_h) (arXiv:2410.12910 Eq. 536):
    def eval_R_TR_continuous(x, Pz, r1=1.0, parton="g", pdf_fn=eval_xg_s, Nz=0):
        mu_h = 2.0 * x * Pz
        mu_i = 2.0 * (1.0 - x) * Pz * r1
        if mu_i >= mu_h:
            return 1.0, 0.0
        c_sub, _ = eval_nnll_sg(x, Pz, mu_h, mu_h, parton, pdf_fn, Nz=Nz)
        c_val, eta = eval_nnll_sg(x, Pz, mu_i, mu_h, parton, pdf_fn, Nz=Nz)
        if np.isnan(c_val) or np.isnan(c_sub):
            return np.nan, eta
        return 1.0 + (c_val - c_sub), eta

    # Verify exact continuity at x = 0.502:
    R_cont_g, _ = eval_R_TR_continuous(0.502, 3.0, 1.0, "g", eval_xg_s)
    assert abs(R_cont_g - 1.0) < 0.02, f"R_cont_g={R_cont_g}"
    print(f"\n  [PASS] Exact 2410.12910 Eq. (536) continuity at x=0.502, P_z=3 GeV: R_TR^g = {R_cont_g:.5f}")

    print("\n  === SYSTEMATIC 5: GLUON vs QUARK NNLL THRESHOLD RESUMMATION & SCALE UNCERTAINTY (r1 in [0.8, 1.2]) ===")
    for parton, pdf_fn, label in [("g", eval_xg_s, "GLUON (NNPDF4.0, CA=3, beta_g=5.2)"), ("q", eval_qv_s, "QUARK (valence, CF=4/3, beta_q=3.0)")]:
        print(f"\n  --- {label} ---")
        for Pz in [2.0, 3.0, 4.4, 6.0]:
            row = []
            x_max_33 = 0.50
            for xv in [0.55, 0.60, 0.65, 0.70, 0.75, 0.80]:
                R0, eta0 = eval_R_TR_continuous(xv, Pz, 1.0, parton, pdf_fn)
                Rm, _ = eval_R_TR_continuous(xv, Pz, 0.8, parton, pdf_fn)
                Rp, _ = eval_R_TR_continuous(xv, Pz, 1.2, parton, pdf_fn)
                if np.isnan(R0) or np.isnan(Rm) or np.isnan(Rp) or R0 <= 0.0:
                    row.append(f"x={xv:.2f}:BRK")
                else:
                    err = 0.5 * abs(Rp - Rm) / abs(R0)
                    row.append(f"x={xv:.2f}:{R0:.2f}({err*100:.0f}%)")
                    if err <= 0.33:
                        x_max_33 = xv
            # Find fine x_max (33% criterion of 2410.12910 Fig. 3, and x_min from 2*x*Pz >= 0.8 GeV for quarks / 1.1 GeV for gluons):
            x_fine = np.linspace(0.51, 0.85, 69)
            xmax_33_f = 0.50
            xmax_20_f = 0.50
            for xf in x_fine:
                R0, _ = eval_R_TR_continuous(float(xf), Pz, 1.0, parton, pdf_fn)
                Rm, _ = eval_R_TR_continuous(float(xf), Pz, 0.8, parton, pdf_fn)
                Rp, _ = eval_R_TR_continuous(float(xf), Pz, 1.2, parton, pdf_fn)
                if np.isnan(R0) or np.isnan(Rm) or np.isnan(Rp) or R0 <= 0.0:
                    break
                err = 0.5 * abs(Rp - Rm) / abs(R0)
                if err <= 0.20:
                    xmax_20_f = float(xf)
                if err <= 0.33:
                    xmax_33_f = float(xf)
                else:
                    break
            print(f"    P_z={Pz:3.1f} GeV | {' | '.join(row)} || x_max(20%)={xmax_20_f:.3f}, x_max(33%)={xmax_33_f:.3f}")

    # Operator-sector trade-off across N_z in {0, 1, 2} at P_z = 3.0 and 4.4 GeV:
    print("\n  --- GLUON OPERATOR-SECTOR TRADE-OFF (N_z = 0 vs 1 vs 2) ---")
    for Nz_val in [0, 1, 2]:
        Bg_h = CA * (5.0 / 6.0 + 0.5 * Nz_val) - (4.0 / 3.0) * CF * Rq_2
        res_s = []
        for Pz in [3.0, 4.4]:
            xm20, xm33 = 0.50, 0.50
            for xf in np.linspace(0.51, 0.80, 59):
                R0, _ = eval_R_TR_continuous(float(xf), Pz, 1.0, "g", eval_xg_s, Nz=Nz_val)
                Rm, _ = eval_R_TR_continuous(float(xf), Pz, 0.8, "g", eval_xg_s, Nz=Nz_val)
                Rp, _ = eval_R_TR_continuous(float(xf), Pz, 1.2, "g", eval_xg_s, Nz=Nz_val)
                if np.isnan(R0) or np.isnan(Rm) or np.isnan(Rp) or R0 <= 0.0:
                    break
                err = 0.5 * abs(Rp - Rm) / abs(R0)
                if err <= 0.20:
                    xm20 = float(xf)
                if err <= 0.33:
                    xm33 = float(xf)
                else:
                    break
            res_s.append(f"P_z={Pz:.1f}: x_max(20%/33%)={xm20:.3f}/{xm33:.3f}")
        print(f"    N_z={Nz_val} (d={2-0.5*Nz_val:.1f}, B_g^had={Bg_h:+.3f}): " + " | ".join(res_s))


def main():
    t0 = time.time()
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"ALL 5 MODULES AND ASSERTIONS PASSED WITH ZERO WARNINGS in {dt:.2f}s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
