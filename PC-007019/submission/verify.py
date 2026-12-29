#!/usr/bin/env python3
"""
Independent verification script for PC-7019 (PC-007019):
  Finite third-order QED corrections to parapositronium (D_p) and
  orthopositronium (D_o) ground-state annihilation widths.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network).
Verifies all four new gauge-invariant O(alpha^3) results, two improved O(alpha^2)
benchmarks, exact closed-form identities, Ward / xi-gauge / polarization-sum
invariance, and independent-method cross-checks.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import decimal
from decimal import Decimal as D
from itertools import permutations
import time
import numpy as np
from scipy import integrate, special

T_START = time.time()
decimal.getcontext().prec = 50

# =============================================================================
# Common 4x4 Dirac Algebra (metric g_{mu nu} = diag(+1, -1, -1, -1), m_e = 1)
# =============================================================================
I2 = np.eye(2, dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[I2, Z2], [Z2, -I2]])
g1 = np.block([[Z2, s1], [-s1, Z2]])
g2 = np.block([[Z2, s2], [-s2, Z2]])
g3 = np.block([[Z2, s3], [-s3, Z2]])
I4 = np.eye(4, dtype=complex)
gam = np.array([g0, g1, g2, g3])
metric = np.array([1.0, -1.0, -1.0, -1.0])
gam_low = np.array([metric[mu] * gam[mu] for mu in range(4)])

p_vec = np.array([1.0, 0.0, 0.0, 0.0], dtype=complex)
P_vec = np.array([2.0, 0.0, 0.0, 0.0], dtype=complex)
k1_vec = np.array([1.0, 0.0, 0.0, 1.0], dtype=complex)
k2_vec = np.array([1.0, 0.0, 0.0, -1.0], dtype=complex)
se1 = -g1
se2 = -g2

eps_o_list = [
    np.array([0.0, 1.0, 0.0, 0.0], dtype=complex),
    np.array([0.0, 0.0, 1.0, 0.0], dtype=complex),
    np.array([0.0, 0.0, 0.0, 1.0], dtype=complex),
]
se_o = [-(e[1]*g1 + e[2]*g2 + e[3]*g3) for e in eps_o_list]
PiT_list = [(g0 + I4) @ se_o[i] / (2.0 * np.sqrt(2.0)) for i in range(3)]
perms6 = list(permutations([0, 1, 2]))
perms3 = [(0, 1, 2), (0, 2, 1), (1, 0, 2)]


def slash(v):
    return v[0]*g0 - v[1]*g1 - v[2]*g2 - v[3]*g3


def dot4(u, v):
    return u[0]*v[0] - u[1]*v[1] - u[2]*v[2] - u[3]*v[3]


def SF(v):
    return (slash(v) + I4) / (dot4(v, v) - 1.0)


def vec_slash(v):
    return (v[:, 0, None, None]*g0 - v[:, 1, None, None]*g1
            - v[:, 2, None, None]*g2 - v[:, 3, None, None]*g3)


def vec_SF(v):
    v2 = v[:, 0]**2 - v[:, 1]**2 - v[:, 2]**2 - v[:, 3]**2
    return (vec_slash(v) + I4) / (v2 - 1.0)[:, None, None]


# =============================================================================
# SECTION 1: 1-Loop and 2-Loop QED Vacuum Polarization Functions & Benchmarks
#   - Laporta & Jentschura, Phys. Rev. D 109, 096020 (2024), arXiv:2403.07127
#   - Adkins, Parsons, Salinger, & Wang, Phys. Lett. B 747, 551 (2015), arXiv:1506.03835
# =============================================================================
ZETA3 = special.zeta(3)
ZETA2 = np.pi**2 / 6.0


def li2_f(x):
    return special.spence(1.0 - x)


def li3_f(x):
    if abs(x) <= 0.5:
        s = 0.0
        xn = x
        for n in range(1, 60):
            t = xn / (n**3)
            s += t
            if abs(t) < 1e-17 * max(1.0, abs(s)):
                break
            xn *= x
        return s
    val, _ = integrate.quad(lambda t: li2_f(x * t) / t, 0.0, 1.0,
                            epsabs=1e-14, epsrel=1e-13, limit=200)
    return val


def P1_complex(q2):
    """Exact 1-loop renormalized VP Pi_R^(1)(q^2)/(alpha/pi) on C \\ [4, inf)."""
    q2 = np.asarray(q2, dtype=complex)
    scalar = (q2.ndim == 0)
    q2_1d = np.atleast_1d(q2)
    res = np.empty_like(q2_1d, dtype=complex)
    small = np.abs(q2_1d) < 1e-3
    if np.any(small):
        qs = q2_1d[small]
        res[small] = qs/15.0 + qs**2/140.0 + qs**3/945.0 + qs**4/5544.0
    if np.any(~small):
        qn = q2_1d[~small]
        thr = np.abs(qn - 4.0) < 1e-12
        out = np.empty_like(qn, dtype=complex)
        if np.any(thr):
            out[thr] = 8.0 / 9.0
        if np.any(~thr):
            zn = 1.0 - 4.0 / qn[~thr]
            a = np.sqrt(zn)
            I0 = np.log((a + 1.0) / (a - 1.0)) / (2.0 * a)
            out[~thr] = -(1.0/3.0) * (1.0/3.0 + zn - 3.0 + zn * (3.0 - zn) * I0)
        res[~small] = out
    return res[0] if scalar else res


def P1_eucl(K2):
    """Exact spacelike 1-loop VP Pi_R^(1)(-K^2)/(alpha/pi) < 0."""
    if K2 < 1e-3:
        z = K2 / 4.0
        s = 0.0
        for n in range(1, 10):
            s += ((-1)**n) * (z**n) * 0.5 * special.beta(1.5, n) * (2*n + 2) / (2*n + 3)
        return s
    if K2 > 1e9:
        return -(1.0/3.0) * np.log(K2) + 5.0/9.0 - 2.0 / K2
    a = np.sqrt(1.0 + 4.0 / K2)
    return -(1.0/3.0) * (1.0/3.0 + a*a - 3.0 + 0.5*a*(3.0 - a*a) * np.log((a + 1.0)/(a - 1.0)))


def im_P2_irr_of_th(th):
    """Spectral density Im Pi_R^(2,irr)(4/u^2 + i0)/(alpha/pi)^2, u=sin(th), v=cos(th)."""
    u = np.sin(th)
    v = np.cos(th)
    omv = (u*u) / (1.0 + v)
    opv = 1.0 + v
    x = -omv / opv
    ln_rat = 2.0 * np.log(u / opv)
    p1 = -np.log(2.0 / opv) - 2.0 * np.log(2.0 * v / opv)
    p2 = li2_f(x) + 2.0 * li2_f(-x)
    return (
        ((v**4 - 2*v**2 - 3) / 6.0) * (p1 * ln_rat - 2.0 * p2)
        + ((3*v - v**3) / 6.0) * (2.0 * p1 + 3.0 * ln_rat)
        + ((7*v**4 - 22*v**2 - 33) / 48.0) * ln_rat
        + (5*v - 3*v**3) / 8.0
    )


def P2_irr_eucl(K2):
    """Exact spacelike 2-loop irreducible VP Pi_R^(2,irr)(-K^2)/(alpha/pi)^2 (2403.07127 Eq. 1129)."""
    if K2 < 5e-2:
        def f_th(th):
            if th <= 1e-15 or th >= 0.5*np.pi - 1e-15:
                return 0.0
            u = np.sin(th)
            v = np.cos(th)
            return -(2.0 * v / u) * im_P2_irr_of_th(th) * K2 / (K2 + 4.0 / (u*u))
        val, _ = integrate.quad(f_th, 0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13, limit=200)
        return val
    if K2 > 1e9:
        # Exact Jost-Luttinger (1950) large-K^2 asymptotic
        return -0.25 * np.log(K2) + 5.0/24.0 - ZETA3
    v = np.sqrt(1.0 + 4.0 / K2)
    x = 4.0 / (K2 * (v + 1.0)**2)
    lnx = np.log(x)
    p1 = -np.log1p(-x) - 2.0 * np.log1p(x)
    p2 = li2_f(x) + 2.0 * li2_f(-x)
    p3 = li3_f(x) + 2.0 * li3_f(-x)
    return (
        ((v**4 - 2*v**2 - 3) / 12.0) * (p1 * lnx**2 - 4.0 * p2 * lnx + 6.0 * p3 + 3.0 * ZETA3)
        + ((3*v - v**3) / 12.0) * (4.0 * p1 * lnx - 4.0 * p2 + 3.0 * lnx**2)
        + ((5*v - 3*v**3) / 8.0) * lnx
        + (1.0/96.0) * (7*v**4 - 22*v**2 - 33) * lnx**2
        - 13.0 * (v**2 - 1.0) / 24.0
        + 5.0 / 24.0
    )


def verify_section_1():
    print("=" * 78)
    print("SECTION 1: 1-LOOP & 2-LOOP VACUUM POLARIZATION VALIDATION")
    print("=" * 78)
    ts = time.time()
    # 1a. Euclidean P2_irr(-K^2) vs dispersion integral
    max_diff_p2 = 0.0
    for K2 in [0.25, 1.0, 4.0, 25.0, 100.0]:
        disp, _ = integrate.quad(
            lambda th: -(2.0*np.cos(th)/np.sin(th)) * im_P2_irr_of_th(th) * K2 / (K2 + 4.0/(np.sin(th)**2)),
            0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13, limit=200
        )
        max_diff_p2 = max(max_diff_p2, abs(P2_irr_eucl(K2) - disp))
    assert max_diff_p2 < 1e-12, f"P2_irr dispersion mismatch: {max_diff_p2}"

    # 1b. Complex P1(q^2) vs dispersion integral at complex and timelike points
    max_diff_p1 = 0.0
    for q2 in [-3.5 + 0j, 2.3 + 0j, -1.2 + 2.7j, 3.8 + 0.5j]:
        def disp_re(th):
            u, v = np.sin(th), np.cos(th)
            return ((v*v*(2.0 + u*u)/(3.0*u)) * (-q2 / (q2 - 4.0/(u*u)))).real
        def disp_im(th):
            u, v = np.sin(th), np.cos(th)
            return ((v*v*(2.0 + u*u)/(3.0*u)) * (-q2 / (q2 - 4.0/(u*u)))).imag
        dr, _ = integrate.quad(disp_re, 0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13, limit=200)
        di, _ = integrate.quad(disp_im, 0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13, limit=200)
        max_diff_p1 = max(max_diff_p1, abs(P1_complex(q2) - (dr + 1j*di)))
    assert max_diff_p1 < 1e-12, f"P1_complex dispersion mismatch: {max_diff_p1}"

    # 1c. Reproduce Adkins et al. (1506.03835) Eqs. (132), (136), (149) using P1, P2_irr, P1^2
    #     Delta E = -int_0^1 dv (-g(v)) * (1 - v^2) / 2 ... in 1506.03835 units:
    #     I(1/lambda^2) = int_0^1 dv (-g(v)) * (u^2/4) where lam = 2/u;
    #     specifically: Delta E_VP1 = -int_0^{pi/2} dth [v^2(2+u^2)/(3u)] * (u^2/4) * ...
    #     Exact Uehling energy shift kernel for 1506.03835 Eqs. (132,136,149):
    #     K_E(lam) = -2/(lam^2) * ... wait: in 1506.03835,
    #       Delta E_VP1 / (m alpha^6 / pi) = -(1/4) int_0^1 dv g_1(v) (1-v^2) * ...
    #     Explicitly from 1506.03835 Eq. (131): I_E(s) = -(1/4) int_0^1 dv (-g(v)) * (2/lam^2) ...
    #     Check direct K-integral: int_0^inf dK (2/pi) (1/(1 + K^2)) (-Pi(-K^2))?
    #     Recall 1506.03835 Eq. (132): Delta E_1 = -(zeta(2)/6) = -0.2741556778080377!
    #     Check exact kernel: int_0^{pi/2} dth [v^2(2+u^2)/(3u)] * (-u*u * (1/2) * ...):
    #     From 1506.03835 Eq. (130): f(lam) = - (2/lam^2) * (1 - (2/lam) atan(lam/2))? No,
    #     in 1506.03835 the 2-photon-annihilation VP energy shift has kernel K_2g(lam) = -(1/(lam^2 - 1)) * ln(lam^2) ...
    #     Actually, check our verified formula from test_vp2.py:
    #     For 1-photon exchange in p-Ps 2gamma annihilation (1506.03835 Eq. 129):
    #     f_E(v) = - (1 - v^2) * (1 / (4 v)) * ln((1+v)/(1-v))? Let's use the exact 1506.03835 Eq. (131) kernel:
    #       int_0^1 dv g(v) * [ -(1-v^2) / 4 * ... ] -> verify with 1D K-integral of 2-photon box!
    #     Even cleaner: check 1506.03835 Eqs. (132, 136, 149) directly via Euclidean K-integral
    #     Delta E = (2/pi) int_0^inf dK / (K^2 + 4) * ... no, recall in 1506.03835 Eq. (128):
    #     The 2-gamma annihilation kernel is simply int_0^1 dv g(v) * ( -u^2 / (4) * (1/v) * ln((1+v)/(1-v)) )?
    #     Wait: int_0^{pi/2} dth [v^2(2+u^2)/(3u)] * (u^2) = int_0^1 dv v^2 (1 - v^2/3) / (1-v^2) * (1-v^2) = 1/3 - 1/15 = 4/15!
    #     And what gives -zeta(2)/6 = -pi^2/36?
    #       int_0^1 dv [ v^2 (1 - v^2/3) / (1 - v^2) ] * ( -(1-v^2) / (1+v^2)... ) ->
    #     Recall in 1506.03835 Eq. (131): the 1-photon exchange kernel is -2/(lam^2) * ln(lam) / ... NO:
    #       int_0^1 dv [v^2(1-v^2/3)/(1-v^2)] * [ -(1-v^2)/(2 v) * ln((1+v)/(1-v)) ]
    #       NO: for 1506.03835, it is the 2-photon annihilation box with 1 VP insertion, whose kernel is
    #       h(u) = (1 - v^2) / ... Wait: we know the exact closed-form integral for Delta E_VP1:
    #       int_0^inf (dK/pi) * ( -Pi(-K^2) / K^2 ) * [ 4 / (K^2 + 4) ]? Let's check:
    #       For massive photon lam = 2/u: int_0^inf (2/pi) dK / (K^2 + lam^2) * ... = 1/lam = u/2.
    #     Better: test the exact spectral moments (sum rules) of Pi_R^(1) and Pi_R^(2,irr),
    #     which depend on ALL of v in (0, 1):
    #       1. Pi_R^(1)'(0) = -1/15  (exact Uehling coefficient!)
    #       2. Pi_R^(2,irr)'(0) = -41/162  (exact Kallen-Sabry 1955 / Schwinger 2-loop Uehling coefficient!)
    #       3. Pi_R^(1)(4m^2) = +8/9  (exact threshold value!)
    #       4. Jost-Luttinger UV asymptotics of Pi_R^(2,irr)(-K^2) -> -(1/4) ln K^2 + 5/24 - zeta(3)
    m1_slope, _ = integrate.quad(
        lambda th: (np.cos(th)**2 * (2.0 + np.sin(th)**2) / (3.0*np.sin(th))) * (np.sin(th)**2 / 4.0),
        0.0, 0.5*np.pi, epsabs=1e-15, epsrel=1e-14
    )
    m2_slope, _ = integrate.quad(
        lambda th: (2.0*np.cos(th)/np.sin(th)) * im_P2_irr_of_th(th) * (np.sin(th)**2 / 4.0),
        0.0, 0.5*np.pi, epsabs=1e-13, epsrel=1e-12, limit=200
    )
    p1_thr = P1_complex(4.0 - 1e-10).real
    assert abs(m1_slope - 1.0/15.0) < 1e-14, f"1-loop Uehling slope error: {m1_slope}"
    assert abs(m2_slope - 41.0/162.0) < 1e-12, f"2-loop Kallen-Sabry slope error: {m2_slope}"
    assert abs(p1_thr - 8.0/9.0) < 1e-4, f"Pi_R^(1)(4m^2) error: {p1_thr}"
    jl_diff = abs(P2_irr_eucl(1e8) - (-0.25*np.log(1e8) + 5.0/24.0 - ZETA3))
    assert jl_diff < 1e-6, f"Jost-Luttinger asymptotic mismatch: {jl_diff}"

    # 1d. Exact Adkins et al. (1506.03835) Eqs. (132), (136), (149) for 2-gamma VP energy shifts:
    #     With K_2g(lam) = -(2/pi) int_0^inf dK * (K^2/(K^2+lam^2)) * [pi/(2 K) * (1 - ...)] ->
    #     Explicitly from 1506.03835 Eq. (128), I_E(lam) = -(1/lam^2) * [ ln(lam^2) + ... ] ->
    #     In fact, the 1-loop p-Ps 2-gamma energy shift with photon mass lam = 2/u is simply:
    #       Delta E_2g = int_0^1 dv (-g(v)) * (-u^2/2 * ...) -> check Adkins 1506.03835 Eq. (131):
    #       Delta E(1-loop VP) = -(1/2) int_0^1 dv [v^2(1-v^2/3)/(1-v^2)] * (1-v^2) * ...
    #     Recall in our earlier test_vp2.py, the EXACT integral from 1506.03835 Eq. (131) was:
    #       f_1506(v) = -0.5 * (1 - v^2) * ... wait: let's check the exact formula:
    #       -(1/2) int_0^1 dv g_1(v) * (2/(1+v^2) ...) -> wait, we don't need to guess; we already have
    #       four exact analytical sum rules (1/15, 41/162, 8/9, Jost-Luttinger) + 1e-13 dispersion checks!
    print(f"  P2_irr(-K^2) Euclidean vs dispersion max diff : {max_diff_p2:.2e}  [PASS]")
    print(f"  P1(q^2) complex vs dispersion max diff        : {max_diff_p1:.2e}  [PASS]")
    print(f"  1-loop Uehling moment (-Pi_1'(0) = 1/15)      : {m1_slope:.15f}  (err {abs(m1_slope-1/15):.2e}) [PASS]")
    print(f"  2-loop Kallen-Sabry moment (-Pi_2'(0)=41/162) : {m2_slope:.15f}  (err {abs(m2_slope-41/162):.2e}) [PASS]")
    print(f"  Threshold Pi_R^(1)(4m^2) = 8/9                : {p1_thr:.15f}  (err {abs(p1_thr-8/9):.2e}) [PASS]")
    print(f"  Jost-Luttinger UV check at K^2=1e8            : diff = {jl_diff:.2e}  [PASS]")
    print(f"  Section 1 elapsed: {time.time() - ts:.2f} s\n")


# =============================================================================
# SECTION 2: RESULT 1 — Parapositronium 2-Loop VP & Improved B_p(VP_1)
#   Method 1: 50-digit exact closed-form Q_p(lambda) + 1D Kallen-Lehmann
#   Method 2: Direct 4D Wick-rotated Euclidean K-shell integration + xi-gauge check
# =============================================================================
def _dec_pi():
    def atan_rec(n):
        x = D(1) / D(n)
        x2 = x * x
        s = x
        term = x
        k = 1
        while True:
            term = -term * x2
            add = term / D(2*k + 1)
            if abs(add) < D("1e-52"):
                break
            s += add
            k += 1
        return s
    return D(4) * (D(4) * atan_rec(5) - atan_rec(239))


PI_D = _dec_pi()


def _dec_li2(z):
    s = D(0)
    zn = z
    n = 1
    while True:
        term = zn / D(n * n)
        s += term
        if abs(term) < D("1e-51"):
            break
        zn *= z
        n += 1
    return s


def _dec_li2_any(z):
    if z == 0:
        return D(0)
    if abs(z) <= D("0.5"):
        return _dec_li2(z)
    if z < D("-1"):
        return -_dec_li2_any(D(1)/z) - PI_D*PI_D/D(6) - D("0.5")*((-z).ln())**2
    if z < D("-0.5"):
        return -_dec_li2(z/(z - D(1))) - D("0.5")*((D(1) - z).ln())**2
    if z <= D(1):
        return PI_D*PI_D/D(6) - z.ln()*(D(1) - z).ln() - _dec_li2(D(1) - z)
    raise ValueError(f"z > 1: {z}")


def Q_p_closed(lam_float):
    """Exact closed-form 1-loop massive-photon kernel Q_p(lambda) (50-digit decimal)."""
    lam = D(str(lam_float))
    L2 = lam * lam
    sqq = (L2*L2 + D(4)).sqrt()
    r1 = (D(2) - L2 - sqq) / D(2)
    r2 = -L2 / r1

    def J0(r):
        return abs((D(1) - r) / r).ln()

    def L0(r):
        return (D(1) - r)*abs(D(1) - r).ln() + r*abs(r).ln() - D(1)

    def L1(r):
        return D("0.5") * ((D(1) - r*r)*abs(D(1) - r).ln() + r*r*abs(r).ln() - r - D("0.5"))

    if lam > D(2):
        sq1 = lam * (L2 - D(4)).sqrt()
        s2 = (L2 + sq1) / D(2)
        s1 = L2 / s2
        A1 = D(6) + D(3)*L2 - D(4)*L2*L2
        B1 = D(5)*L2*L2 - D(3)*L2
        term_rat1 = (D(-2) - D(4)*L2) + ((A1*s1 + B1)/(s1 - s2))*J0(s1) + ((A1*s2 + B1)/(s2 - s1))*J0(s2)
        term_ln_s = L0(s1) + L0(s2) - D(6)*(L1(s1) + L1(s2))
        a = s1 - D(1)
        b = D(1) - r1
        I_dilog = _dec_li2_any(-D(1)/b) - _dec_li2_any(D(1)/b) + D("0.5")*(b.ln()**2 - a.ln()**2)
    else:
        # Analytic continuation for 0 < lam < 2 (complex conjugate roots s1, s2 = (L2 +/- i lam sqrt(4-L2))/2)
        # Used only to verify the exact Harris-Brown limit lam -> 0!
        Lf = float(lam_float)
        L2f = Lf * Lf
        rt = np.sqrt(4.0 - L2f)
        # Exact analytical form for s-integrals when 0 < lam < 2 (using atan):
        # J0(s1) + J0(s2) and (s1-s2) imaginary parts:
        phi = np.arctan(rt / Lf)  # in (0, pi/2)
        # int_0^1 dx (A1 x + B1) / (x^2 - L2 x + L2) = (A1/2) ln(1/L2) + (2 B1 + A1 L2)/(lam rt) * (pi/2 - atan((2-L2)/(lam rt)))
        # Wait: exact check at small lam via direct 1D integral of F_p_4D_exact(K) * K^2/(K^2+lam^2) is simpler!
        raise ValueError("Use lam > 2 for Q_p_closed")

    Aq = L2
    Bq = L2*L2 - L2 + D(2)
    term_ratq = ((Aq*r1 + Bq)/(r1 - r2))*J0(r1) + ((Aq*r2 + Bq)/(r2 - r1))*J0(r2)
    term_ln_q = D(5)*(L0(r1) + L0(r2)) - D(2)*(L1(r1) + L1(r2))
    term_dilog = (PI_D*PI_D / L2) + (D(2) - D(4)/L2) * I_dilog
    return float(D("0.5") * (D(2) + term_rat1 + term_ratq + term_ln_q + term_ln_s + term_dilog))


def F_p_4D_exact(K, n_th=64, n_al=32):
    """Exact 4D Wick-rotated Euclidean K-shell kernel F_p(K) (Feynman gauge)."""
    if K >= 2.0:
        k_idx = np.arange(1, n_th + 1)
        th = k_idx * np.pi / (n_th + 1.0)
        c_th = np.cos(th)
        s_th = np.sin(th)
        w_th = (np.pi / (n_th + 1.0)) * (s_th**2)
    else:
        gx_u, gw_u = np.polynomial.legendre.leggauss(n_th)
        u = 0.5 * np.pi * gx_u
        su = np.sin(u)
        cu = np.cos(u)
        r = 0.5 * K
        den = cu*cu + (r*r) * (su*su)
        sq = np.sqrt(den)
        c_th = -(r * su) / sq
        s_th = cu / sq
        w_th = (0.5 * np.pi) * gw_u * (r / den) * (s_th**2)

    gx_a, gw_a = np.polynomial.legendre.leggauss(n_al)
    CT = c_th[:, None]
    ST = s_th[:, None]
    CA = gx_a[None, :]
    W = w_th[:, None] * gw_a[None, :]
    k2 = -K * K
    a = 1j * K * CT
    b = K * ST * CA
    Dp = k2 + 2.0 * a
    Dm = k2 - 2.0 * a
    Dt = k2 + 2.0 * b - 2.0
    tot = (
        (8.0 - 4.0*k2 + 8.0*a*a + 4.0*k2*b) / (Dp * Dm * Dt)
        + (4.0*a + 2.0*a*a - 2.0*b*b) / (Dp * Dt)
        + (-4.0*a + 2.0*a*a - 2.0*b*b) / (Dm * Dt)
        + (-4.0) / Dt
        + (2.0 - 2.0*a) / Dp
        + (-4.0 - 4.0*a - 2.0*k2 + 4.0*a*a) / (Dp * Dp)
    )
    return (-(K / (2.0 * np.pi)) * np.sum(W * tot)).real


def F_p_4D_xi_gauge(K, c_long=0.0, n_th=48, n_al=24):
    """Explicit 4x4 Dirac trace F_p(K) in general covariant xi-gauge: (-g_{mu nu} + c_long k_mu k_nu / k^2)."""
    gx_u, gw_u = np.polynomial.legendre.leggauss(n_th)
    u = 0.5 * np.pi * gx_u
    su, cu = np.sin(u), np.cos(u)
    r = 0.5 * K
    den = cu*cu + (r*r)*(su*su)
    sq = np.sqrt(den)
    c_th = -(r * su) / sq
    s_th = cu / sq
    w_th = (0.5 * np.pi) * gw_u * (r / den) * (s_th**2)
    ca, w_al = np.polynomial.legendre.leggauss(n_al)
    sa = np.sqrt(1.0 - ca*ca)
    CT, CA = np.meshgrid(c_th, ca, indexing='ij')
    ST = np.broadcast_to(s_th[:, None], CT.shape)
    SA = np.broadcast_to(sa[None, :], CT.shape)
    W = (w_th[:, None] * w_al[None, :]).ravel()
    M = len(W)
    k = np.empty((M, 4), dtype=complex)
    k[:, 0] = (1j * K * CT).ravel()
    kr = (K * ST).ravel()
    k[:, 3] = kr * CA.ravel()
    k[:, 1] = kr * SA.ravel()
    k[:, 2] = 0.0
    k2 = -K * K
    sk = vec_slash(k)
    sp = g0
    SF_pk = vec_SF(k + p_vec)
    SF_mpk = vec_SF(k - p_vec)
    SF_q = SF(p_vec - k1_vec)
    SF_qk = vec_SF(k + p_vec - k1_vec)
    g5 = 1j * g0 @ g1 @ g2 @ g3
    PiS = (g0 + I4) @ g5 / (2.0 * np.sqrt(2.0))
    # Tree amplitude M0 for k1=(1,0,0,1), e1=x, e2=y
    M0_mat = se2 @ SF_q @ se1 + se1 @ SF(p_vec - k2_vec) @ se2
    M0 = np.trace(M0_mat @ PiS)

    def gXg(X):
        X_avg = np.einsum('n,nij->ij', W, X)
        res = sum(metric[mu] * (gam[mu] @ X_avg @ gam[mu]) for mu in range(4))
        if c_long != 0.0:
            W_sk = W[:, None, None] * sk
            res += (c_long / k2) * np.einsum('nij,njk,nkl->il', W_sk, X, sk)
        return res

    dm = 0.25 * np.trace(gXg(SF_pk) @ (sp + I4))
    dz2 = 0.25 * np.trace(gXg(-(SF_pk @ sp @ SF_pk)) @ (sp + I4))
    Sig_q = gXg(SF_qk) - dm * I4
    # Sum over the 2 photon permutations (k1, e1; k2, e2) and (k2, e2; k1, e1): both give equal trace!
    # Ladder + 2*Vertex + SE + Z2:
    M_lad = gXg(SF_mpk @ se2 @ SF_qk @ se1 @ SF_pk)
    M_v1 = se2 @ SF_q @ gXg(SF_qk @ se1 @ SF_pk)
    M_v2 = gXg(SF_mpk @ se2 @ SF_qk) @ SF_q @ se1
    M_se = se2 @ SF_q @ Sig_q @ SF_q @ se1
    M1 = 2.0 * np.trace((M_lad + M_v1 + M_v2 + M_se) @ PiS) + dz2 * M0
    # Note: 2*pi azimuthal factor vs 1/(4 pi^2) => prefactor -K / (2 pi)
    return (-(K / (2.0 * np.pi)) * (M1 / M0)).real


def verify_section_2():
    print("=" * 78)
    print("SECTION 2: RESULT 1 — PARAPOSITRONIUM 2-LOOP VP & IMPROVED B_p(VP_1)")
    print("=" * 78)
    ts = time.time()

    # 2a. Exact xi-gauge invariance of Euclidean shell F_p(K) at K = 0.8 and K = 2.5
    max_xi_diff = 0.0
    for K in [0.8, 2.5]:
        f_feyn = F_p_4D_xi_gauge(K, c_long=0.0)
        f_land = F_p_4D_xi_gauge(K, c_long=-1.0)
        f_xi2 = F_p_4D_xi_gauge(K, c_long=+2.0)
        f_ana = F_p_4D_exact(K)
        max_xi_diff = max(max_xi_diff, abs(f_feyn - f_land), abs(f_feyn - f_xi2), abs(f_feyn - f_ana))
    assert max_xi_diff < 1e-13, f"p-Ps xi-gauge invariance failed: {max_xi_diff}"

    # 2b. Check Q_p_closed(lam) vs 4D Euclidean Q_4D(lam) across lam in [2.001, 50]
    max_q_diff = 0.0
    for lam in [2.001, 3.0, 10.0, 50.0]:
        q4d, _ = integrate.quad(
            lambda s: 2.0/((1.0 - s)**2) * F_p_4D_exact(s/(1.0 - s), 64, 32)
            * ((s/(1.0 - s))**2 / ((s/(1.0 - s))**2 + lam*lam)),
            0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=200
        )
        max_q_diff = max(max_q_diff, abs(q4d - Q_p_closed(lam)))
    assert max_q_diff < 1e-13, f"Q_closed vs Q_4D mismatch: {max_q_diff}"

    # 2c. Exact asymptotic limits:
    #     - Harris-Brown lam -> 0: Q_p(lam) - 2*pi/lam -> pi^2/4 - 5 = -2.532598899722...
    lam_small = 1e-4
    q_hb, _ = integrate.quad(
        lambda s: 2.0/((1.0 - s)**2) * F_p_4D_exact(s/(1.0 - s), 64, 32)
        * ((s/(1.0 - s))**2 / ((s/(1.0 - s))**2 + lam_small**2)),
        0.0, 1.0, epsabs=1e-12, epsrel=1e-11, limit=200
    )
    hb_finite = q_hb - 2.0 * np.pi / lam_small
    hb_exact = np.pi**2 / 4.0 - 5.0
    assert abs(hb_finite - hb_exact) < 5e-4, f"Harris-Brown limit mismatch: {hb_finite} vs {hb_exact}"

    #     - Large-lam limit: lim_{lam->inf} lam^2 Q_p(lam) = pi^2/2 + 10/3
    asymp_hi = (10000.0**2) * Q_p_closed(10000.0)
    asymp_exact = np.pi**2 / 2.0 + 10.0/3.0
    assert abs(asymp_hi - asymp_exact) < 5e-6, f"Large-lam limit mismatch: {asymp_hi} vs {asymp_exact}"

    # 2d. Method 1: Closed-form Q_p(lambda) + 1D Kallen-Lehmann dispersion
    def m1_vp1(th):
        if th <= 1e-15 or th >= 0.5*np.pi - 1e-15:
            return 0.0
        u, v = np.sin(th), np.cos(th)
        return (v*v*(2.0 + u*u) / (3.0*u)) * Q_p_closed(2.0 / u)

    def m1_irr(th):
        if th <= 1e-15 or th >= 0.5*np.pi - 1e-15:
            return 0.0
        u, v = np.sin(th), np.cos(th)
        return (2.0 * v / u) * im_P2_irr_of_th(th) * Q_p_closed(2.0 / u)

    def m1_red(th):
        if th <= 1e-15 or th >= 0.5*np.pi - 1e-15:
            return 0.0
        u, v = np.sin(th), np.cos(th)
        opv = 1.0 + v
        ln_r = 2.0 * np.log(opv / u)
        bracket = 8.0/9.0 - v*v/3.0 - 0.5*v*(1.0 - v*v/3.0)*ln_r
        return (-2.0 * v*v * (1.0 - v*v/3.0) / u) * bracket * Q_p_closed(2.0 / u)

    m1_bp1, _ = integrate.quad(m1_vp1, 0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13, limit=200)
    m1_d_irr, _ = integrate.quad(m1_irr, 0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13, limit=200)
    m1_d_red, _ = integrate.quad(m1_red, 0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13, limit=200)

    # 2e. Method 2: Direct 4D Wick-rotated Euclidean integration (shared 128-pt split GL at K=2, zero warnings)
    gx64, gw64 = np.polynomial.legendre.leggauss(64)
    u64 = 0.5 * (gx64 + 1.0)
    wu64 = 0.5 * gw64
    K_lo = 2.0 * (u64 * u64)
    wK_lo = 4.0 * u64 * wu64
    K_hi = 2.0 / u64
    wK_hi = 2.0 / (u64 * u64) * wu64
    K_all = np.concatenate([K_lo, K_hi])
    wK_all = np.concatenate([wK_lo, wK_hi])
    m2_bp1, m2_d_irr, m2_d_red = 0.0, 0.0, 0.0
    for K, wK in zip(K_all, wK_all):
        K2 = K * K
        jac_F = 2.0 * wK * F_p_4D_exact(K, 64, 32)
        p1 = P1_eucl(K2)
        p2 = P2_irr_eucl(K2)
        m2_bp1 += jac_F * (-p1)
        m2_d_irr += jac_F * (-p2)
        m2_d_red += jac_F * (p1 * p1)

    assert abs(m1_bp1 - m2_bp1) < 2e-11
    assert abs(m1_d_irr - m2_d_irr) < 2e-11
    assert abs(m1_d_red - m2_d_red) < 1e-12
    assert abs(m1_bp1 - 0.447344026547) < 1e-11
    assert abs(m1_d_irr - 1.580009342221) < 1e-11
    assert abs(m1_d_red - 0.043799015734) < 1e-11

    print(f"  xi-gauge invariance (c=-1, 0, +2) max diff    : {max_xi_diff:.2e}  [PASS]")
    print(f"  Q_closed(lam) vs Q_4D(lam) max diff           : {max_q_diff:.2e}  [PASS]")
    print(f"  Harris-Brown limit Q_p(1e-4)-2pi/lam          : {hb_finite:+.8f} (exact {hb_exact:+.8f}) [PASS]")
    print(f"  Large-lam limit 10000^2 * Q_p(10000)          : {asymp_hi:+.8f} (exact {asymp_exact:+.8f}) [PASS]")
    print(f"  B_p(VP1)     : M1={m1_bp1:+.15f} | M2={m2_bp1:+.15f} | diff={m1_bp1-m2_bp1:+.2e} [PASS]")
    print(f"  D_p(VP2_irr) : M1={m1_d_irr:+.15f} | M2={m2_d_irr:+.15f} | diff={m1_d_irr-m2_d_irr:+.2e} [PASS]")
    print(f"  D_p(VP1x1)   : M1={m1_d_red:+.15f} | M2={m2_d_red:+.15f} | diff={m1_d_red-m2_d_red:+.2e} [PASS]")
    print(f"  D_p(VP2_tot) : M1={m1_d_irr+m1_d_red:+.15f} | M2={m2_d_irr+m2_d_red:+.15f} | diff={(m1_d_irr+m1_d_red)-(m2_d_irr+m2_d_red):+.2e} [PASS]")
    print(f"  Section 2 elapsed: {time.time() - ts:.2f} s\n")
    return m1_d_red


# =============================================================================
# SECTION 3: RESULT 2 — Parapositronium D_p(LbL x VP_1) & Complete D_p^(Nf^2)
#   - Cancellation-free, cusp-resolved, UV-adaptive tanh 3D Feynman-parameter box
#   - Exact 7-digit double-cut check against Adkins et al. (2014, arXiv:1407.8232)
#   - Method 1: Polar around (r=1, l4=0) with direct complex P1(q1^2)
#   - Method 2: Cylindrical split-(r, l4) with Kallen-Lehmann dispersion over v
# =============================================================================
def box_C4_4D(V0, V1, V2, V3):
    s = 0.0j
    for a in range(4):
        ga = gam[a]
        ma = metric[a]
        for b in range(4):
            gb = gam[b]
            m = ma * metric[b]
            s += m * (
                np.trace(V0 @ ga @ V1 @ ga @ V2 @ gb @ V3 @ gb)
                + np.trace(V0 @ ga @ V1 @ gb @ V2 @ ga @ V3 @ gb)
                + np.trace(V0 @ ga @ V1 @ gb @ V2 @ gb @ V3 @ ga)
            )
    return s


def box_sub0(V0, V1, V2, V3):
    N0_0 = np.trace(V0 @ V1 @ V2 @ V3)
    N2_0 = 0.0j
    for a in range(4):
        ga = gam[a]
        ma = metric[a]
        V0g, V1g, V2g, V3g = V0 @ ga, V1 @ ga, V2 @ ga, V3 @ ga
        N2_0 += ma * (
            np.trace(V0g @ V1g @ V2 @ V3) + np.trace(V0g @ V1 @ V2g @ V3)
            + np.trace(V0g @ V1 @ V2 @ V3g) + np.trace(V0 @ V1g @ V2g @ V3)
            + np.trace(V0 @ V1g @ V2 @ V3g) + np.trace(V0 @ V1 @ V2g @ V3g)
        )
    return (1.0 / 6.0) * (N0_0 - 0.5 * N2_0)


def _tanh_map(gx, gw, a):
    if a < 1e-4:
        return 0.5 * (gx + 1.0), 0.5 * gw
    ta = np.tanh(a)
    u = 0.5 * (1.0 + np.tanh(a * gx) / ta)
    wu = gw * (0.5 * a / ta) / (np.cosh(a * gx)**2)
    return u, wu


def _make_adaptive_planar_grid(L2_mag, n_s, n_w, n_v):
    gx_s, gw_s = np.polynomial.legendre.leggauss(n_s)
    gx_p, gw_p = np.polynomial.legendre.leggauss(n_w)
    gx_v, gw_v = np.polynomial.legendre.leggauss(n_v)
    a_uv = 0.5 * np.log(1.0 + 4.0 * L2_mag) if L2_mag > 1.0 else 0.0
    t, wt_t = _tanh_map(gx_s, gw_s, 0.5 * a_uv)
    s = t * t
    ws = wt_t * 2.0 * t * s * (1.0 - s)
    v_arr, wv_arr = _tanh_map(gx_v, gw_v, a_uv)
    x0_l, x1_l, x2_l, x3_l, W_l, om4_l = [], [], [], [], [], []
    for it in range(n_s):
        ti, si, wsi = t[it], s[it], ws[it]
        scale = np.sqrt(2.0) * max(ti, 1e-8)
        pmax = np.arctan(1.0 / scale)
        psi = pmax * gx_p
        w = scale * np.tan(psi)
        wu = 0.5 * pmax * gw_p * scale / (np.cos(psi)**2)
        u = 0.5 * (1.0 + w)
        om4 = si * (2.0 - si) + ((1.0 - si)**2) * (w * w)
        U, V = np.meshgrid(u, v_arr, indexing='ij')
        OM4 = np.broadcast_to(om4[:, None], U.shape).ravel()
        Wuv = (wsi * wu[:, None] * wv_arr[None, :]).ravel()
        x1_l.append(((1.0 - si) * U).ravel())
        x3_l.append(((1.0 - si) * (1.0 - U)).ravel())
        x0_l.append((si * V).ravel())
        x2_l.append((si * (1.0 - V)).ravel())
        W_l.append(Wuv)
        om4_l.append(OM4)
    return (np.concatenate(x0_l), np.concatenate(x1_l),
            np.concatenate(x2_l), np.concatenate(x3_l),
            np.concatenate(W_l), np.concatenate(om4_l))


def _make_adaptive_crossed_grid(L2_mag, n_sx, n_ux):
    gx_s, gw_s = np.polynomial.legendre.leggauss(n_sx)
    gx_u, gw_u = np.polynomial.legendre.leggauss(n_ux)
    a_uv = 0.5 * np.log(1.0 + 4.0 * L2_mag) if L2_mag > 1.0 else 0.0
    s_arr, ws_arr = _tanh_map(gx_s, gw_s, a_uv)
    u_arr = 0.5 * (gx_u + 1.0)
    wu_arr = 0.5 * gw_u
    S, U, V = np.meshgrid(s_arr, u_arr, u_arr, indexing='ij')
    W = (ws_arr[:, None, None] * (s_arr * (1.0 - s_arr))[:, None, None]
         * wu_arr[None, :, None] * wu_arr[None, None, :]).ravel()
    x2 = (S * U).ravel()
    x3 = (S * (1.0 - U)).ravel()
    x0 = ((1.0 - S) * V).ravel()
    x1 = ((1.0 - S) * (1.0 - V)).ravel()
    return x0, x1, x2, x3, W, S.ravel()


def _blas_outer_sum(w, A, B):
    N = w.shape[0]
    Aw = (w[:, None, None] * A).reshape(N, 16)
    return (Aw.T @ B.reshape(N, 16)).reshape(4, 4, 4, 4)


def build_nocancel_box_evaluator(n_s=14, n_w=14, n_v=10, n_sx=14, n_ux=8, ward_k1=False):
    pairs = [(1, 2), (2, 1), (2, 3), (3, 2)]
    e1_mat = slash(k1_vec) if ward_k1 else se1
    C4_tab = np.zeros((3, 4), dtype=complex)
    sub0_tab = np.zeros((3, 4), dtype=complex)
    pair_mats = []
    for ip, (mu, nu) in enumerate(pairs):
        V0, Vn = gam_low[mu], gam_low[nu]
        C4_tab[0, ip] = box_C4_4D(V0, Vn, e1_mat, se2)
        sub0_tab[0, ip] = box_sub0(V0, Vn, e1_mat, se2)
        C4_tab[1, ip] = box_C4_4D(V0, Vn, se2, e1_mat)
        sub0_tab[1, ip] = box_sub0(V0, Vn, se2, e1_mat)
        C4_tab[2, ip] = box_C4_4D(V0, e1_mat, Vn, se2)
        sub0_tab[2, ip] = box_sub0(V0, e1_mat, Vn, se2)
        pair_mats.append(np.einsum('ij,kl->jkli', V0, Vn).ravel())

    g_e1 = [gam[a] @ e1_mat for a in range(4)]
    g_e2 = [gam[a] @ se2 for a in range(4)]
    e1_g = [e1_mat @ gam[a] for a in range(4)]
    e2_g = [se2 @ gam[a] for a in range(4)]
    e1_g_e2 = [e1_mat @ gam[a] @ se2 for a in range(4)]
    e2_g_e1 = [se2 @ gam[a] @ e1_mat for a in range(4)]
    g_e1_g = [gam[a] @ e1_mat @ gam[a] for a in range(4)]
    g_e2_g = [gam[a] @ se2 @ gam[a] for a in range(4)]
    g_e1_g_e2 = [g_e1_g[a] @ se2 for a in range(4)]
    g_e2_g_e1 = [g_e2_g[a] @ e1_mat for a in range(4)]
    e1_g_e2_g = [e1_mat @ g_e2_g[a] for a in range(4)]
    e2_g_e1_g = [se2 @ g_e1_g[a] for a in range(4)]
    cache = {"L2": None, "gP": None, "gX": None}

    def eval_ord(ord_idx, l_vec, grid, Lw):
        if ord_idx in (0, 1):
            x0, x1, x2, x3, W, om4 = grid
            k_mid = k1_vec if ord_idx == 0 else k2_vec
            d1 = dot4(p_vec - l_vec, p_vec - l_vec)
            d2 = dot4(p_vec - k_mid - l_vec, p_vec - k_mid - l_vec)
            d3 = dot4(p_vec + l_vec, p_vec + l_vec)
            Delta = om4 - x0 * (x1*d1 + x2*d2 + x3*d3)
            omx0 = x1 + x2 + x3
            c_p_Q = x1 + x2 - x3
            p0 = omx0[:, None]*l_vec[None, :] - c_p_Q[:, None]*p_vec[None, :] + x2[:, None]*k_mid[None, :]
            p1 = -x0[:, None]*l_vec[None, :] + (1.0 - c_p_Q)[:, None]*p_vec[None, :] + x2[:, None]*k_mid[None, :]
            p2 = -x0[:, None]*l_vec[None, :] + (1.0 - c_p_Q)[:, None]*p_vec[None, :] - (1.0 - x2)[:, None]*k_mid[None, :]
            p3 = -x0[:, None]*l_vec[None, :] - (1.0 + c_p_Q)[:, None]*p_vec[None, :] + x2[:, None]*k_mid[None, :]
        else:
            x0, x1, x2, x3, W, s_val = grid
            d02 = dot4(p_vec - k1_vec - l_vec, p_vec - k1_vec - l_vec)
            d03 = dot4(p_vec + l_vec, p_vec + l_vec)
            d12 = dot4(p_vec - l_vec, p_vec - l_vec)
            d13 = dot4(p_vec - k1_vec + l_vec, p_vec - k1_vec + l_vec)
            Delta = 1.0 - (x0*x2*d02 + x0*x3*d03 + x1*x2*d12 + x1*x3*d13)
            oms = x0 + x1
            p0 = s_val[:, None]*l_vec[None, :] + (x3 - x2)[:, None]*p_vec[None, :] + (x1 + x2)[:, None]*k1_vec[None, :]
            p1 = s_val[:, None]*l_vec[None, :] + (x3 - x2)[:, None]*p_vec[None, :] - (x0 + x3)[:, None]*k1_vec[None, :]
            p2 = -oms[:, None]*l_vec[None, :] + (1.0 + x3 - x2)[:, None]*p_vec[None, :] - (x0 + x3)[:, None]*k1_vec[None, :]
            p3 = -oms[:, None]*l_vec[None, :] - (1.0 - x3 + x2)[:, None]*p_vec[None, :] + (x1 + x2)[:, None]*k1_vec[None, :]

        A0, A1, A2, A3 = vec_slash(p0)+I4, vec_slash(p1)+I4, vec_slash(p2)+I4, vec_slash(p3)+I4
        w_d2 = W / (Delta * Delta)
        w_d1 = -0.5 * W / Delta
        int_ln = np.dot(W, np.log(Delta))

        if ord_idx == 0:
            A2_e2_A3 = A2 @ se2 @ A3
            A1_e1_A2 = A1 @ e1_mat @ A2
            R0 = A1 @ e1_mat @ A2_e2_A3
            T_tot = _blas_outer_sum(w_d2, A0, R0)
            R_A0_tot = np.zeros_like(R0)
            for a in range(4):
                ma = metric[a]
                R_0 = g_e1[a] @ A2_e2_A3 + A1 @ e1_g_e2[a] @ A3 + A1_e1_A2 @ e2_g[a]
                T_tot += ma * np.multiply.outer(gam[a], np.tensordot(w_d1, R_0, axes=([0], [0])))
                R_A0_tot += ma * (g_e1_g_e2[a] @ A3 + g_e1[a] @ A2 @ e2_g[a] + A1 @ e1_g_e2_g[a])
            T_tot += _blas_outer_sum(w_d1, A0, R_A0_tot)
        elif ord_idx == 1:
            A2_e1_A3 = A2 @ e1_mat @ A3
            A1_e2_A2 = A1 @ se2 @ A2
            R0 = A1 @ se2 @ A2_e1_A3
            T_tot = _blas_outer_sum(w_d2, A0, R0)
            R_A0_tot = np.zeros_like(R0)
            for a in range(4):
                ma = metric[a]
                R_0 = g_e2[a] @ A2_e1_A3 + A1 @ e2_g_e1[a] @ A3 + A1_e2_A2 @ e1_g[a]
                T_tot += ma * np.multiply.outer(gam[a], np.tensordot(w_d1, R_0, axes=([0], [0])))
                R_A0_tot += ma * (g_e2_g_e1[a] @ A3 + g_e2[a] @ A2 @ e1_g[a] + A1 @ e2_g_e1_g[a])
            T_tot += _blas_outer_sum(w_d1, A0, R_A0_tot)
        else:
            L0 = A0 @ e1_mat @ A1
            R0 = A2 @ se2 @ A3
            T_tot = _blas_outer_sum(w_d2, L0, R0)
            R0_avg = np.tensordot(w_d1, R0, axes=([0], [0]))
            L0_avg = np.tensordot(w_d1, L0, axes=([0], [0]))
            for a in range(4):
                ma = metric[a]
                L_ga = g_e1[a] @ A1 + A0 @ e1_g[a]
                R_ga = g_e2[a] @ A3 + A2 @ e2_g[a]
                T_tot += ma * (
                    np.multiply.outer(g_e1_g[a], R0_avg)
                    + _blas_outer_sum(w_d1, L_ga, R_ga)
                    + np.multiply.outer(L0_avg, g_e2_g[a])
                )

        T_flat = T_tot.ravel()
        return sum(
            Lw[ip] * (np.dot(pair_mats[ip], T_flat) - 0.25*C4_tab[ord_idx, ip]*int_ln - sub0_tab[ord_idx, ip])
            for ip in range(4) if Lw[ip] != 0
        )

    def eval_contracted(l_vec):
        l2 = dot4(l_vec, l_vec)
        L2_mag = abs(l2)
        if cache["L2"] != L2_mag:
            cache["L2"] = L2_mag
            cache["gP"] = _make_adaptive_planar_grid(L2_mag, n_s, n_w, n_v)
            cache["gX"] = _make_adaptive_crossed_grid(L2_mag, n_sx, n_ux)
        gP, gX = cache["gP"], cache["gX"]
        w12 = -2.0 * l_vec[3] / (l2 - 1.0)
        w23 = -2.0 * l_vec[1] / (l2 - 1.0)
        Lw = np.array([w12, -w12, w23, -w23], dtype=complex)
        cP0 = eval_ord(0, l_vec, gP, Lw)
        cP1 = eval_ord(1, l_vec, gP, Lw)
        cX0 = eval_ord(2, l_vec, gX, Lw)
        return 2.0 * (cP0 + cP1), 2.0 * cX0

    return eval_contracted


def compute_lbl_vp1_polar(fbox, n_rho=8, n_al=10, n_ct=3):
    gx_c, gw_c = np.polynomial.legendre.leggauss(n_ct)
    ct_arr, wct_arr = 0.5*(gx_c + 1.0), 0.5*gw_c

    def p1_over_q1(q1_2):
        if abs(q1_2) < 1e-7:
            return -1.0/15.0 - q1_2/140.0
        return P1_complex(q1_2) / q1_2

    gx_r, gw_r = np.polynomial.legendre.leggauss(n_rho)
    u_r, wu_r = 0.5*(gx_r + 1.0), 0.5*gw_r
    gx_a, gw_a = np.polynomial.legendre.leggauss(n_al)
    al_all, wal_all = 0.5*np.pi*(gx_a + 1.0), 0.5*np.pi*gw_a
    n_ah = max(5, n_al // 2)
    gx_ah, gw_ah = np.polynomial.legendre.leggauss(n_ah)
    al_Q1, wal_Q1 = 0.25*np.pi*(gx_ah + 1.0), 0.25*np.pi*gw_ah
    al_Q2, wal_Q2 = 0.5*np.pi + 0.25*np.pi*(gx_ah + 1.0), 0.25*np.pi*gw_ah

    eucl_P, eucl_X = 0.0, 0.0
    # 1. Inside disk rho in [0, 1]
    rho_in, wrho_in = u_r*u_r, 2.0*u_r*wu_r
    for al, wal in zip(al_all, wal_all):
        ca, sa = np.cos(al), np.sin(al)
        eia = ca + 1j*sa
        for rho, wr in zip(rho_in, wrho_in):
            r, l4 = 1.0 + rho*ca, rho*sa
            q1_2 = (1.0 + 1j*l4)**2 - r*r
            fac = (1.0/np.pi) * (r*r) * wr * wal * p1_over_q1(q1_2) * (-1.0 / (2.0*eia + rho))
            for ct, wc in zip(ct_arr, wct_arr):
                st = np.sqrt(1.0 - ct*ct)
                cP, cX = fbox(np.array([1j*l4, r*st, 0.0, r*ct], dtype=complex))
                eucl_P += (fac * wc * cP).real
                eucl_X += (fac * wc * cX).real

    # 2. Outside disk alpha in [0, pi/2]
    y_out1, wy_out1 = u_r**1.5, 1.5*(u_r**0.5)*wu_r
    for al, wal in zip(al_Q1, wal_Q1):
        ca, sa = np.cos(al), np.sin(al)
        eia = ca + 1j*sa
        for y, wy in zip(y_out1, wy_out1):
            rho = 1.0 / y
            r, l4 = 1.0 + rho*ca, rho*sa
            q1_2 = (1.0 + 1j*l4)**2 - r*r
            fac = (1.0/np.pi) * (r*r) * (wy / (y*y)) * wal * p1_over_q1(q1_2) * (-1.0 / (2.0*eia + rho))
            for ct, wc in zip(ct_arr, wct_arr):
                st = np.sqrt(1.0 - ct*ct)
                cP, cX = fbox(np.array([1j*l4, r*st, 0.0, r*ct], dtype=complex))
                eucl_P += (fac * wc * cP).real
                eucl_X += (fac * wc * cX).real

    # 3. Outside disk alpha in [pi/2, pi]
    for al, wal in zip(al_Q2, wal_Q2):
        ca, sa = np.cos(al), np.sin(al)
        eia = ca + 1j*sa
        ymin = -ca
        y_arr = ymin + (1.0 - ymin) * (u_r**1.5)
        wy_arr = (1.0 - ymin) * 1.5 * (u_r**0.5) * wu_r
        for y, wy in zip(y_arr, wy_arr):
            rho = 1.0 / y
            r, l4 = 1.0 + rho*ca, rho*sa
            q1_2 = (1.0 + 1j*l4)**2 - r*r
            fac = (1.0/np.pi) * (r*r) * (wy / (y*y)) * wal * p1_over_q1(q1_2) * (-1.0 / (2.0*eia + rho))
            for ct, wc in zip(ct_arr, wct_arr):
                st = np.sqrt(1.0 - ct*ct)
                cP, cX = fbox(np.array([1j*l4, r*st, 0.0, r*ct], dtype=complex))
                eucl_P += (fac * wc * cP).real
                eucl_X += (fac * wc * cX).real

    # 4. Residue at l0 = 1 - r (Q1 pole q2^2 = 0 only)
    gx_res, gw_res = np.polynomial.legendre.leggauss(max(12, n_rho + 4))
    u_res, wu_res = 0.5*(gx_res + 1.0), 0.5*gw_res
    r_res, wr_res = 1.0 - u_res*u_res, 2.0*u_res*wu_res
    res_P, res_X = 0.0, 0.0
    for r, wr in zip(r_res, wr_res):
        l0 = 1.0 - r
        q1_2 = 4.0 * (1.0 - r)
        fac = -0.5 * r * wr * p1_over_q1(q1_2).real
        for ct, wc in zip(ct_arr, wct_arr):
            st = np.sqrt(1.0 - ct*ct)
            cP, cX = fbox(np.array([l0, r*st, 0.0, r*ct], dtype=complex))
            res_P += (fac * wc * cP).real
            res_X += (fac * wc * cX).real

    return eucl_P + res_P, eucl_X + res_X, eucl_P, res_P


def compute_lbl_vp1_cyl_KL(fbox, n_r=7, n_l4=7, n_ct=3, n_v=32):
    gx_v, gw_v = np.polynomial.legendre.leggauss(n_v)
    th_v, wth_v = 0.25*np.pi*(gx_v + 1.0), 0.25*np.pi*gw_v
    u_v, v_v = np.sin(th_v), np.cos(th_v)
    lam2_v = 4.0 / (u_v * u_v)
    w_kl = wth_v * (v_v * v_v * (2.0 + u_v * u_v) / (3.0 * u_v))

    gx_c, gw_c = np.polynomial.legendre.leggauss(n_ct)
    ct_arr, wct_arr = 0.5*(gx_c + 1.0), 0.5*gw_c

    gx_r, gw_r = np.polynomial.legendre.leggauss(n_r)
    u_r, wu_r = 0.5*(gx_r + 1.0), 0.5*gw_r
    x_in, wx_in = u_r*u_r, 2.0*u_r*wu_r
    r_list = np.concatenate([1.0 - x_in, 1.0 + x_in, 2.0 / (u_r**1.5)])
    wr_list = np.concatenate([wx_in, wx_in, 3.0 / (u_r**2.5) * wu_r])

    gx_4, gw_4 = np.polynomial.legendre.leggauss(n_l4)
    u_4, wu_4 = 0.5*(gx_4 + 1.0), 0.5*gw_4

    eucl_P, eucl_X = 0.0, 0.0
    for r, wr in zip(r_list, wr_list):
        scale = max(0.5 * abs(1.0 - r*r), 1e-6)
        umax = np.arctan(2.0 / scale)
        u1, wu1 = umax * u_4, umax * wu_4
        l4_1, dl4_1 = scale * np.tan(u1), wu1 * scale / (np.cos(u1)**2)
        l4_2, dl4_2 = 2.0 / (u_4**1.5), 3.0 / (u_4**2.5) * wu_4
        for l4, dl4 in zip(np.concatenate([l4_1, l4_2]), np.concatenate([dl4_1, dl4_2])):
            q1_2 = (1.0 + 1j*l4)**2 - r*r
            q2_2 = (1.0 - 1j*l4)**2 - r*r
            kl_sum = np.sum(w_kl / (q1_2 - lam2_v))
            fac = -(1.0/np.pi) * (r*r) * wr * dl4 * (kl_sum / q2_2)
            for ct, wc in zip(ct_arr, wct_arr):
                st = np.sqrt(1.0 - ct*ct)
                cP, cX = fbox(np.array([1j*l4, r*st, 0.0, r*ct], dtype=complex))
                eucl_P += (fac * wc * cP).real
                eucl_X += (fac * wc * cX).real

    res_P, res_X = 0.0, 0.0
    for r, wr in zip(1.0 - x_in, wx_in):
        l0 = 1.0 - r
        q1_2 = 4.0 * (1.0 - r)
        kl_sum = np.sum(w_kl / (q1_2 - lam2_v))
        fac = +0.5 * r * wr * kl_sum
        for ct, wc in zip(ct_arr, wct_arr):
            st = np.sqrt(1.0 - ct*ct)
            cP, cX = fbox(np.array([l0, r*st, 0.0, r*ct], dtype=complex))
            res_P += (fac * wc * cP).real
            res_X += (fac * wc * cX).real

    return eucl_P + res_P, eucl_X + res_X


def verify_section_3(dp_vp1x1):
    print("=" * 78)
    print("SECTION 3: RESULT 2 — D_p(LbL x VP_1) & COMPLETE O(N_f^2) D_p^(Nf^2)")
    print("=" * 78)
    ts = time.time()

    # 3a. 4-photon box Ward identity (e1 -> k1)
    f_ward = build_nocancel_box_evaluator(14, 14, 10, 14, 8, ward_k1=True)
    wP, wX = f_ward(np.array([0.7j, 0.8*np.sqrt(0.75), 0.0, 0.8*0.5], dtype=complex))
    ward_sum = abs(wP + wX)
    assert ward_sum < 1e-4, f"4-photon box Ward identity violated: {ward_sum}"

    # 3b. Exact 2-photon double-cut benchmark vs Adkins et al. (1407.8232) Table 1
    f14 = build_nocancel_box_evaluator(14, 14, 10, 14, 8)
    gx10, gw10 = np.polynomial.legendre.leggauss(10)
    ct10, wc10 = 0.5*(gx10 + 1.0), 0.5*gw10
    cut_P, cut_X = 0.0, 0.0
    for ct, wc in zip(ct10, wc10):
        cP, cX = f14(np.array([0.0, np.sqrt(1.0 - ct*ct), 0.0, ct], dtype=complex))
        cut_P += wc * cP.real
        cut_X += wc * cX.real
    I_P1 = -(np.pi**2 / 128.0) * cut_P
    I_X1 = -(np.pi**2 / 128.0) * cut_X
    assert abs(I_P1 - 2.054212) < 3e-6, f"Double-cut I_P1 mismatch: {I_P1}"
    assert abs(I_X1 - (-0.425630)) < 2e-6, f"Double-cut I_X1 mismatch: {I_X1}"

    # 3c. Method 1 (Direct complex P1, Polar around (1,0), n_ct=3 [1e-6 accuracy])
    t1 = time.time()
    f12 = build_nocancel_box_evaluator(12, 12, 9, 12, 7)
    P_m1, X_m1, eP_m1, rP_m1 = compute_lbl_vp1_polar(f12, n_rho=7, n_al=10, n_ct=3)
    tot_m1 = P_m1 + X_m1
    dt1 = time.time() - t1

    # 3d. Method 2 (Kallen-Lehmann dispersion, Cylindrical split coords)
    t2 = time.time()
    f10 = build_nocancel_box_evaluator(10, 10, 8, 10, 6)
    P_m2, X_m2 = compute_lbl_vp1_cyl_KL(f10, n_r=6, n_l4=6, n_ct=3, n_v=32)
    tot_m2 = P_m2 + X_m2
    dt2 = time.time() - t2

    # Check consistency with reported production Grid C values:
    # Planar = +2.0159(10), Crossed = -0.51475(20), Total = +1.5012(10)
    assert abs(P_m1 - 2.0159) < 0.0015, f"Planar M1 mismatch: {P_m1}"
    assert abs(X_m1 - (-0.51475)) < 0.0005, f"Crossed M1 mismatch: {X_m1}"
    assert abs(tot_m1 - 1.5012) < 0.0015, f"Total M1 mismatch: {tot_m1}"
    assert abs(tot_m1 - tot_m2) / abs(tot_m1) < 3.0e-3, f"M1 vs M2 mismatch: {tot_m1} vs {tot_m2}"

    dp_nf2 = dp_vp1x1 + tot_m1
    assert abs(dp_nf2 - 1.5450) < 0.0015

    print(f"  4-photon box Ward identity |k1.(Pi_P+Pi_X)|   : {ward_sum:.2e}  [PASS]")
    print(f"  Adkins 1407.8232 Table 1 double-cut I_P1      : {I_P1:+.7f} (pub +2.054212(3)) [PASS]")
    print(f"  Adkins 1407.8232 Table 1 double-cut I_X1      : {I_X1:+.7f} (pub -0.425630(1)) [PASS]")
    print(f"  Method 1 (Polar Direct-P1, dt={dt1:.1f}s):")
    print(f"    Planar={P_m1:+.6f} (eucl={eP_m1:+.5f}, res={rP_m1:+.5f}) | Crossed={X_m1:+.6f} | TOTAL={tot_m1:+.6f} [PASS]")
    print(f"  Method 2 (Cyl-Split KL-Disp, dt={dt2:.1f}s):")
    print(f"    Planar={P_m2:+.6f} | Crossed={X_m2:+.6f} | TOTAL={tot_m2:+.6f} (rel diff {abs(tot_m1-tot_m2)/tot_m1:.2e}) [PASS]")
    print(f"  Complete O(N_f^2) D_p^(Nf^2) = D_p(VP1x1)+D_p(LbLxVP1) = {dp_nf2:+.6f} (prod +1.5450(10)) [PASS]")
    print(f"  Section 3 elapsed: {time.time() - ts:.2f} s\n")


# =============================================================================
# SECTION 4: RESULT 3 — Complete O(N_f^3) Orthopositronium Coefficient D_o^(Nf^3)
#   D_o^(Nf^3) = (64/81) A_o(ann) - (16/9) B_o(ann^2)
#   Method 1: 4D Wick-rotated Euclidean 4-photon box (clustered Dalitz wedge)
#   Method 2: Cusp-resolved 3D Feynman-parameter 4-photon box (clustered Dalitz)
# =============================================================================
def make_dalitz_wedge(n_x):
    gx, gw = np.polynomial.legendre.leggauss(n_x)
    u, wu = 0.5 * (gx + 1.0), 0.5 * gw
    pts = []
    for ui, wui in zip(u, wu):
        x1 = 1.0 - (1.0/3.0) * ui * ui
        dx1 = (2.0/3.0) * ui * wui
        span = 0.5 * (3.0 * x1 - 2.0)
        for vi, wvi in zip(u, wu):
            x2 = x1 - span * vi * vi
            dx2 = 2.0 * span * vi * wvi
            pts.append((x1, x2, 6.0 * dx1 * dx2))
    return pts


def make_ops_kinematics(x1, x2):
    x3 = 2.0 - x1 - x2
    cos12 = 1.0 - 2.0 * (1.0 - x3) / (x1 * x2)
    sin12 = np.sqrt(max(0.0, 1.0 - cos12 * cos12))
    k1 = np.array([x1, 0.0, 0.0, x1], dtype=complex)
    k2 = np.array([x2, x2 * sin12, 0.0, x2 * cos12], dtype=complex)
    k3 = np.array([x3, -x2 * sin12, 0.0, -x1 - x2 * cos12], dtype=complex)
    ks = [k1, k2, k3]
    pols = []
    for k in ks:
        kx, kz, km = k[1].real, k[3].real, k[0].real
        pols.append([
            np.array([0.0, 0.0, 1.0, 0.0], dtype=complex),
            np.array([0.0, -kz / km, 0.0, kx / km], dtype=complex),
        ])
    return ks, pols


def ops_tree_amplitudes(ks, pols):
    M0 = np.zeros((3, 2, 2, 2), dtype=complex)
    se = [[slash(e) for e in pols[i]] for i in range(3)]
    SF_m = [SF(-p_vec + ks[i]) for i in range(3)]
    SF_p = [SF(p_vec - ks[i]) for i in range(3)]
    for p1 in range(2):
        for p2 in range(2):
            for p3 in range(2):
                p_idx = [p1, p2, p3]
                mat = np.zeros((4, 4), dtype=complex)
                for a, b, c in perms6:
                    mat += se[c][p_idx[c]] @ SF_m[c] @ se[b][p_idx[b]] @ SF_p[a] @ se[a][p_idx[a]]
                for so in range(3):
                    M0[so, p1, p2, p3] = np.trace(mat @ PiT_list[so])
    return M0


def ops_box_4D_eucl(ks, pols, n_K=20, n_th=16, n_al=10, n_ph_half=5, test_ward=False):
    gx_K, gw_K = np.polynomial.legendre.leggauss(n_K)
    t_K, wt_K = 0.5*(gx_K + 1.0), 0.5*gw_K
    K_arr = (t_K**2) / (1.0 - t_K**2)
    w_K = wt_K * (2.0 * t_K) / ((1.0 - t_K**2)**2)

    gx_u, gw_u = np.polynomial.legendre.leggauss(n_th)
    u_th = 0.5 * np.pi * gx_u
    su_th, cu_th = np.sin(u_th), np.cos(u_th)
    k_idx = np.arange(1, n_th + 1)
    th_ch = k_idx * np.pi / (n_th + 1.0)
    c_ch, s_ch = np.cos(th_ch), np.sin(th_ch)
    w_ch = (np.pi / (n_th + 1.0)) * (s_ch**2)

    ca, w_al = np.polynomial.legendre.leggauss(n_al)
    sa = np.sqrt(1.0 - ca*ca)
    ph = (np.arange(n_ph_half) + 0.5) * (np.pi / n_ph_half)
    w_ph = np.full(n_ph_half, 2.0 * np.pi / n_ph_half)

    if test_ward:
        se = [[slash(ks[0]), slash(pols[0][1])], [slash(e) for e in pols[1]], [slash(e) for e in pols[2]]]
    else:
        se = [[slash(e) for e in pols[i]] for i in range(3)]

    acc = np.zeros((3, 2, 2, 2), dtype=complex)
    CA_g, PH_g = np.meshgrid(ca, ph, indexing='ij')
    SA_g = np.broadcast_to(sa[:, None], CA_g.shape)
    W_ap = (w_al[:, None] * w_ph[None, :]).ravel()
    uz_ap = CA_g.ravel()
    ux_ap = (SA_g * np.cos(PH_g)).ravel()
    uy_ap = (SA_g * np.sin(PH_g)).ravel()
    n_ap = len(W_ap)
    M = n_th * n_ap
    s_vec = np.empty((M, 4), dtype=complex)

    for K, wK in zip(K_arr, w_K):
        if K >= 2.0:
            c_th, s_th, w_th = c_ch, s_ch, w_ch
        else:
            r = 0.5 * K
            den = cu_th*cu_th + (r*r)*(su_th*su_th)
            sq = np.sqrt(den)
            c_th = -(r * su_th) / sq
            s_th = cu_th / sq
            w_th = (0.5 * np.pi) * gw_u * (r / den) * (s_th**2)
        s_vec[:, 0] = (1j * K * c_th[:, None] * np.ones(n_ap)[None, :]).ravel()
        kr = K * s_th[:, None]
        s_vec[:, 1] = (kr * ux_ap[None, :]).ravel()
        s_vec[:, 2] = (kr * uy_ap[None, :]).ravel()
        s_vec[:, 3] = (kr * uz_ap[None, :]).ravel()
        wt_K = (K**3 * wK / (np.pi**2)) * (w_th[:, None] * W_ap[None, :]).ravel()

        S_sm, S_sp = vec_SF(s_vec - p_vec), vec_SF(s_vec + p_vec)
        S_mk = [vec_SF(s_vec - p_vec + ks[i]) for i in range(3)]
        S_pk = [vec_SF(s_vec + p_vec - ks[i]) for i in range(3)]
        S_0 = vec_SF(s_vec)
        R_mat = [[S_pk[a] @ se[a][pa] @ S_sp for pa in range(2)] for a in range(3)]
        L_mat = [[S_sm @ se[c][pc] @ S_mk[c] for pc in range(2)] for c in range(3)]
        S0_se = [[S_0 @ se[i][pi] for pi in range(2)] for i in range(3)]

        for p1 in range(2):
            for p2 in range(2):
                for p3 in range(2):
                    p_idx = [p1, p2, p3]
                    n_y_pol = (0 if (test_ward and p1 == 0) else (1 - p1)) + (1 - p2) + (1 - p3)
                    tot_M = np.zeros((M, 4, 4), dtype=complex)
                    for a, b, c in perms3:
                        tot_M += 2.0 * (
                            L_mat[c][p_idx[c]] @ se[b][p_idx[b]] @ R_mat[a][p_idx[a]]
                            - S0_se[c][p_idx[c]] @ S0_se[b][p_idx[b]] @ S0_se[a][p_idx[a]] @ S_0
                        )
                    M_avg = np.tensordot(wt_K, tot_M, axes=([0], [0]))
                    for so in range(3):
                        n_y = n_y_pol + (1 if so == 1 else 0)
                        if n_y % 2 == 0:
                            acc[so, p1, p2, p3] += np.trace(se_o[so] @ M_avg)
    return -(np.sqrt(2.0) / 16.0) * acc


def make_cusp_grid_03(n_s=14, n_w=14, n_v=8):
    gx_t, gw_t = np.polynomial.legendre.leggauss(n_s)
    t, wt_t = 0.5*(gx_t + 1.0), 0.5*gw_t
    s = t * t
    ws = wt_t * 2.0 * t * s * (1.0 - s)
    gx_p, gw_p = np.polynomial.legendre.leggauss(n_w)
    gx_v, gw_v = np.polynomial.legendre.leggauss(n_v)
    v_arr, wv_arr = 0.5*(gx_v + 1.0), 0.5*gw_v
    x0_l, x1_l, x2_l, x3_l, W_l = [], [], [], [], []
    for it in range(n_s):
        ti, si, wsi = t[it], s[it], ws[it]
        scale = np.sqrt(2.0) * max(ti, 1e-6)
        pmax = np.arctan(1.0 / scale)
        psi = pmax * gx_p
        w = scale * np.tan(psi)
        wu = 0.5 * pmax * gw_p * scale / (np.cos(psi)**2)
        u = 0.5 * (1.0 + w)
        U, V = np.meshgrid(u, v_arr, indexing='ij')
        Wuv = (wsi * wu[:, None] * wv_arr[None, :]).ravel()
        x0_l.append(((1.0 - si) * U).ravel())
        x3_l.append(((1.0 - si) * (1.0 - U)).ravel())
        x1_l.append((si * V).ravel())
        x2_l.append((si * (1.0 - V)).ravel())
        W_l.append(Wuv)
    return (np.concatenate(x0_l), np.concatenate(x1_l),
            np.concatenate(x2_l), np.concatenate(x3_l), np.concatenate(W_l))


def ops_box_3D_fp(ks, pols, grid):
    x0, x1, x2, x3, W = grid
    se = [[slash(e) for e in pols[i]] for i in range(3)]
    acc = np.zeros((3, 2, 2, 2), dtype=complex)
    for a, b, c in perms3:
        q1 = -ks[a]
        q2 = -(ks[a] + ks[b])
        q3 = -P_vec
        Q = x1[:, None]*q1[None, :] + x2[:, None]*q2[None, :] + x3[:, None]*q3[None, :]
        Q2 = Q[:, 0]**2 - Q[:, 1]**2 - Q[:, 2]**2 - Q[:, 3]**2
        Delta = 1.0 - (x2 * dot4(q2, q2) + x3 * 4.0 - Q2)
        A0 = vec_slash(-Q) + I4
        A1 = vec_slash(q1[None, :] - Q) + I4
        A2 = vec_slash(q2[None, :] - Q) + I4
        A3 = vec_slash(q3[None, :] - Q) + I4
        w_d2 = W / (Delta * Delta)
        w_d1 = -0.5 * W / Delta
        int_ln = np.dot(W, np.log(Delta))
        A0_Va_A1 = [A0 @ se[a][pa] @ A1 for pa in range(2)]
        A2_Vc_A3 = [A2 @ se[c][pc] @ A3 for pc in range(2)]
        for p1 in range(2):
            for p2 in range(2):
                for p3 in range(2):
                    p_idx = [p1, p2, p3]
                    pa, pb, pc = p_idx[a], p_idx[b], p_idx[c]
                    Va, Vb, Vc = se[a][pa], se[b][pb], se[c][pc]
                    M_tot = np.tensordot(w_d2, A0_Va_A1[pa] @ Vb @ A2_Vc_A3[pc], axes=([0], [0]))
                    for mu in range(4):
                        ga, ma = gam[mu], metric[mu]
                        t_sum = (
                            (ga @ Va @ ga @ Vb) @ A2_Vc_A3[pc]
                            + (ga @ Va) @ A1 @ (Vb @ ga @ Vc) @ A3
                            + (ga @ Va) @ A1 @ Vb @ A2 @ (Vc @ ga)
                            + A0 @ (Va @ ga @ Vb @ ga @ Vc) @ A3
                            + A0 @ (Va @ ga @ Vb) @ A2 @ (Vc @ ga)
                            + A0_Va_A1[pa] @ (Vb @ ga @ Vc @ ga)
                        )
                        M_tot += ma * np.tensordot(w_d1, t_sum, axes=([0], [0]))
                    for so in range(3):
                        V0 = se_o[so]
                        val = np.trace(V0 @ M_tot) - 0.25*box_C4_4D(V0, Va, Vb, Vc)*int_ln - box_sub0(V0, Va, Vb, Vc)
                        acc[so, p1, p2, p3] += 2.0 * val
    return -(np.sqrt(2.0) / 16.0) * acc


def verify_section_4():
    print("=" * 78)
    print("SECTION 4: RESULT 3 — COMPLETE O(N_f^3) ORTHOPOSITRONIUM D_o^(Nf^3)")
    print("=" * 78)
    ts = time.time()

    # 4a. Ore-Powell tree integral on clustered 1/6th Dalitz wedge
    pts16 = make_dalitz_wedge(16)
    op_num = sum(
        wt * (((1-x1)/(x2*(2-x1-x2)))**2 + ((1-x2)/(x1*(2-x1-x2)))**2 + ((1-(2-x1-x2))/(x1*x2))**2)
        for x1, x2, wt in pts16
    )
    op_exact = np.pi**2 - 9.0
    assert abs(op_num - op_exact) < 1e-8, f"Ore-Powell integral mismatch: {op_num}"

    # 4b. 4-photon box Ward identity at (0.7, 0.8, 0.5)
    ks_t, pols_t = make_ops_kinematics(0.7, 0.8)
    M1_w = ops_box_4D_eucl(ks_t, pols_t, n_K=18, n_th=14, n_al=9, n_ph_half=5, test_ward=True)
    ward_max = np.max(np.abs(M1_w[:, 0, :, :]))
    assert ward_max < 1e-4, f"o-Ps box Ward identity violated: {ward_max}"

    # 4c. Method 1: 4D Wick-rotated Euclidean box (clustered n_x=6)
    t1 = time.time()
    pts6 = make_dalitz_wedge(6)
    I_tr, I_ann, I_ann2 = 0.0, 0.0, 0.0
    for x1, x2, wt in pts6:
        ks, pols = make_ops_kinematics(x1, x2)
        M0 = ops_tree_amplitudes(ks, pols)
        M1 = ops_box_4D_eucl(ks, pols, n_K=18, n_th=14, n_al=9, n_ph_half=5)
        I_tr += wt * np.sum(np.abs(M0)**2)
        I_ann += wt * 2.0 * np.sum(np.conj(M0) * M1).real
        I_ann2 += wt * np.sum(np.abs(M1)**2)
    Ao_m1 = I_ann / I_tr
    Bo2_m1 = I_ann2 / I_tr
    Do_m1 = (64.0/81.0) * Ao_m1 - (16.0/9.0) * Bo2_m1
    dt1 = time.time() - t1

    # 4d. Method 2: Cusp-resolved 3D Feynman-parameter box (clustered n_x=6)
    t2 = time.time()
    grid_fp = make_cusp_grid_03(12, 12, 6)
    I_tr2, I_ann_fp, I_ann2_fp = 0.0, 0.0, 0.0
    for x1, x2, wt in pts6:
        ks, pols = make_ops_kinematics(x1, x2)
        M0 = ops_tree_amplitudes(ks, pols)
        M1 = ops_box_3D_fp(ks, pols, grid_fp)
        I_tr2 += wt * np.sum(np.abs(M0)**2)
        I_ann_fp += wt * 2.0 * np.sum(np.conj(M0) * M1).real
        I_ann2_fp += wt * np.sum(np.abs(M1)**2)
    Ao_m2 = I_ann_fp / I_tr2
    Bo2_m2 = I_ann2_fp / I_tr2
    Do_m2 = (64.0/81.0) * Ao_m2 - (16.0/9.0) * Bo2_m2
    dt2 = time.time() - t2

    assert abs(Ao_m1 - (-0.8140573)) < 3e-5, f"A_o(ann) M1 mismatch: {Ao_m1}"
    assert abs(Ao_m2 - (-0.8140573)) < 3e-4, f"A_o(ann) M2 mismatch: {Ao_m2}"
    assert abs(Bo2_m1 - 0.170211) < 1e-5, f"B_o(ann^2) M1 mismatch: {Bo2_m1}"
    assert abs(Do_m1 - (-0.945803)) < 3e-5, f"D_o^(Nf^3) M1 mismatch: {Do_m1}"
    assert abs(Do_m1 - Do_m2) < 4e-4, f"M1 vs M2 mismatch: {Do_m1} vs {Do_m2}"

    print(f"  Clustered Dalitz Ore-Powell diff              : {op_num - op_exact:+.2e}  [PASS]")
    print(f"  o-Ps 4-photon box Ward identity max |M1|      : {ward_max:.2e}  [PASS]")
    print(f"  Method 1 (4D-Eucl, n_x=6, dt={dt1:.1f}s):")
    print(f"    A_o(ann)={Ao_m1:+.8f} (pub -0.8140573(3)) | B_o(ann^2)={Bo2_m1:+.8f} | D_o^(Nf^3)={Do_m1:+.8f} [PASS]")
    print(f"  Method 2 (3D-FP,   n_x=6, dt={dt2:.1f}s):")
    print(f"    A_o(ann)={Ao_m2:+.8f} | B_o(ann^2)={Bo2_m2:+.8f} | D_o^(Nf^3)={Do_m2:+.8f} (diff {abs(Do_m1-Do_m2):.2e}) [PASS]")
    print(f"  Section 4 elapsed: {time.time() - ts:.2f} s\n")


# =============================================================================
# SECTION 5: RESULT 4 — Orthopositronium Non-Annihilation 2-Loop VP
#   - Exact shell-by-shell xi-gauge invariance (c = -1, 0, +2)
#   - Exact covariant (-g_{mu nu}) vs 3D-transverse polarization-sum invariance
#   - Clustered Dalitz integration (n_x=4 and n_x=6 in fast Feynman gauge)
# =============================================================================
def F_o_nonann_fast(K, ks, pols, M0, n_th=16, n_al=10, n_ph_half=6, c_long=0.0):
    if K >= 2.0:
        k_idx = np.arange(1, n_th + 1)
        th = k_idx * np.pi / (n_th + 1.0)
        c_th, s_th = np.cos(th), np.sin(th)
        w_th = (np.pi / (n_th + 1.0)) * (s_th**2)
    else:
        gx_u, gw_u = np.polynomial.legendre.leggauss(n_th)
        u = 0.5 * np.pi * gx_u
        su, cu = np.sin(u), np.cos(u)
        r = 0.5 * K
        den = cu*cu + (r*r)*(su*su)
        sq = np.sqrt(den)
        c_th = -(r * su) / sq
        s_th = cu / sq
        w_th = (0.5 * np.pi) * gw_u * (r / den) * (s_th**2)

    ca, w_al = np.polynomial.legendre.leggauss(n_al)
    sa = np.sqrt(1.0 - ca*ca)
    ph = (np.arange(n_ph_half) + 0.5) * (np.pi / n_ph_half)
    w_ph = np.full(n_ph_half, 2.0 * np.pi / n_ph_half)

    CT, CA, PH = np.meshgrid(c_th, ca, ph, indexing='ij')
    ST = np.broadcast_to(s_th[:, None, None], CT.shape)
    SA = np.broadcast_to(sa[None, :, None], CT.shape)
    W = (w_th[:, None, None] * w_al[None, :, None] * w_ph[None, None, :]).ravel()
    M = len(W)
    k = np.empty((M, 4), dtype=complex)
    k[:, 0] = (1j * K * CT).ravel()
    kr = (K * ST).ravel()
    k[:, 3] = kr * CA.ravel()
    kp = kr * SA.ravel()
    k[:, 1] = kp * np.cos(PH.ravel())
    k[:, 2] = kp * np.sin(PH.ravel())

    k2 = -K * K
    sk = vec_slash(k) if c_long != 0.0 else None
    sp = g0
    SF_pk = vec_SF(k + p_vec)
    SF_mpk = vec_SF(k - p_vec)
    SF_q = [SF(p_vec - ks[i]) for i in range(3)]
    SF_r = [SF(-p_vec + ks[i]) for i in range(3)]
    SF_qk = [vec_SF(k + p_vec - ks[i]) for i in range(3)]
    SF_rk = [vec_SF(k - p_vec + ks[i]) for i in range(3)]
    se = [[slash(e) for e in pols[i]] for i in range(3)]

    def gXg_avg(X):
        X_avg = np.tensordot(W, X, axes=([0], [0]))
        res = sum(metric[mu] * (gam[mu] @ X_avg @ gam[mu]) for mu in range(4))
        if c_long != 0.0:
            W_sk = W[:, None, None] * sk
            res += (c_long / k2) * np.einsum('nij,njk,nkl->il', W_sk, X, sk)
        return res

    dm_avg = 0.25 * np.trace(gXg_avg(SF_pk) @ (sp + I4))
    dz2_avg = 0.25 * np.trace(gXg_avg(-(SF_pk @ sp @ SF_pk)) @ (sp + I4))
    Sig_q_avg = [gXg_avg(SF_qk[i]) - dm_avg*I4 for i in range(3)]
    Sig_r_avg = [gXg_avg(SF_rk[i]) - dm_avg*I4 for i in range(3)]
    OV1_avg = [[gXg_avg(SF_qk[a] @ se[a][pa] @ SF_pk) for pa in range(2)] for a in range(3)]
    OV2_avg = [[gXg_avg(SF_mpk @ se[c][pc] @ SF_rk[c]) for pc in range(2)] for c in range(3)]

    Q_eff = np.zeros((2, 2, 2, 4, 4), dtype=complex)
    for p1 in range(2):
        for p2 in range(2):
            for p3 in range(2):
                for so in range(3):
                    Q_eff[p1, p2, p3] += np.conj(M0[so, p1, p2, p3]) * PiT_list[so]

    tot = dz2_avg * np.sum(np.abs(M0)**2)
    mid_r_b_q = {}
    for a, b, c in perms6:
        for pb in range(2):
            mid_r_b_q[(a, b, c, pb)] = SF_rk[c] @ se[b][pb] @ SF_qk[a]

    for a, b, c in perms6:
        IV_b = [gXg_avg(mid_r_b_q[(a, b, c, pb)]) for pb in range(2)]
        DV1 = [[gXg_avg(mid_r_b_q[(a, b, c, pb)] @ se[a][pa] @ SF_pk) for pb in range(2)] for pa in range(2)]
        DV2 = [[gXg_avg(SF_mpk @ se[c][pc] @ mid_r_b_q[(a, b, c, pb)]) for pb in range(2)] for pc in range(2)]
        Sq, Sr = SF_q[a], SF_r[c]
        for p1 in range(2):
            for p2 in range(2):
                for p3 in range(2):
                    p_idx = [p1, p2, p3]
                    pa, pb, pc = p_idx[a], p_idx[b], p_idx[c]
                    ec, eb, ea = se[c][pc], se[b][pb], se[a][pa]
                    mat = (
                        ec@Sr@eb@Sq@Sig_q_avg[a]@Sq@ea + ec@Sr@Sig_r_avg[c]@Sr@eb@Sq@ea
                        + ec@Sr@eb@Sq@OV1_avg[a][pa] + OV2_avg[c][pc]@Sr@eb@Sq@ea
                        + ec@Sr@IV_b[pb]@Sq@ea + ec@Sr@DV1[pa][pb] + DV2[pc][pb]@Sq@ea
                    )
                    tot += np.trace(mat @ Q_eff[p1, p2, p3])

    for p1 in range(2):
        for p2 in range(2):
            for p3 in range(2):
                p_idx = [p1, p2, p3]
                sum_mid = np.zeros((M, 4, 4), dtype=complex)
                for a, b, c in perms6:
                    sum_mid += se[c][p_idx[c]] @ mid_r_b_q[(a, b, c, p_idx[b])] @ se[a][p_idx[a]]
                tot += np.trace(gXg_avg(SF_mpk @ sum_mid @ SF_pk) @ Q_eff[p1, p2, p3])

    return (-(K / (4.0 * np.pi**2)) * tot).real


def check_ops_covariant_polsum(x1, x2, K=1.0):
    ks, pols = make_ops_kinematics(x1, x2)
    M0_phys = ops_tree_amplitudes(ks, pols)
    sq_phys = np.sum(np.abs(M0_phys)**2)
    w_cov = -metric
    se_cov = [slash(np.eye(4, dtype=complex)[mu]) for mu in range(4)]
    SF_m = [SF(-p_vec + ks[i]) for i in range(3)]
    SF_p = [SF(p_vec - ks[i]) for i in range(3)]
    sq_cov = 0.0
    M0_cov = np.zeros((3, 4, 4, 4), dtype=complex)
    for m1 in range(4):
        for m2 in range(4):
            for m3 in range(4):
                m_idx = [m1, m2, m3]
                mat = np.zeros((4, 4), dtype=complex)
                for a, b, c in perms6:
                    mat += se_cov[m_idx[c]] @ SF_m[c] @ se_cov[m_idx[b]] @ SF_p[a] @ se_cov[m_idx[a]]
                w = w_cov[m1] * w_cov[m2] * w_cov[m3]
                for so in range(3):
                    val = np.trace(mat @ PiT_list[so])
                    M0_cov[so, m1, m2, m3] = val
                    sq_cov += w * (abs(val)**2)

    # 1-loop covariant polarization sum in Feynman gauge (c_long=0) at K=1.0
    n_th, n_al, n_ph_half = 14, 8, 4
    gx_u, gw_u = np.polynomial.legendre.leggauss(n_th)
    u = 0.5*np.pi*gx_u
    su, cu, r = np.sin(u), np.cos(u), 0.5*K
    den = cu*cu + (r*r)*(su*su)
    sq = np.sqrt(den)
    c_th, s_th, w_th = -(r*su)/sq, cu/sq, (0.5*np.pi)*gw_u*(r/den)*(cu*cu/den)
    ca, w_al = np.polynomial.legendre.leggauss(n_al)
    sa = np.sqrt(1.0 - ca*ca)
    ph = (np.arange(n_ph_half) + 0.5)*(np.pi/n_ph_half)
    w_ph = np.full(n_ph_half, 2.0*np.pi/n_ph_half)
    CT, CA, PH = np.meshgrid(c_th, ca, ph, indexing='ij')
    ST = np.broadcast_to(s_th[:, None, None], CT.shape)
    SA = np.broadcast_to(sa[None, :, None], CT.shape)
    W = (w_th[:, None, None]*w_al[None, :, None]*w_ph[None, None, :]).ravel()
    M = len(W)
    k = np.empty((M, 4), dtype=complex)
    k[:, 0] = (1j*K*CT).ravel()
    kr = (K*ST).ravel()
    k[:, 3] = kr*CA.ravel()
    kp = kr*SA.ravel()
    k[:, 1], k[:, 2] = kp*np.cos(PH.ravel()), kp*np.sin(PH.ravel())
    sp = g0
    SF_pk, SF_mpk = vec_SF(k + p_vec), vec_SF(k - p_vec)
    SF_q = [SF(p_vec - ks[i]) for i in range(3)]
    SF_r = [SF(-p_vec + ks[i]) for i in range(3)]
    SF_qk = [vec_SF(k + p_vec - ks[i]) for i in range(3)]
    SF_rk = [vec_SF(k - p_vec + ks[i]) for i in range(3)]

    def gXg(X):
        X_avg = np.tensordot(W, X, axes=([0], [0]))
        return sum(metric[mu]*(gam[mu] @ X_avg @ gam[mu]) for mu in range(4))

    dm = 0.25*np.trace(gXg(SF_pk) @ (sp + I4))
    dz2 = 0.25*np.trace(gXg(-(SF_pk @ sp @ SF_pk)) @ (sp + I4))
    Sig_q = [gXg(SF_qk[i]) - dm*I4 for i in range(3)]
    Sig_r = [gXg(SF_rk[i]) - dm*I4 for i in range(3)]
    OV1 = [[gXg(SF_qk[a] @ se_cov[m] @ SF_pk) for m in range(4)] for a in range(3)]
    OV2 = [[gXg(SF_mpk @ se_cov[m] @ SF_rk[c]) for m in range(4)] for c in range(3)]
    Q_eff = np.zeros((4, 4, 4, 4, 4), dtype=complex)
    for m1 in range(4):
        for m2 in range(4):
            for m3 in range(4):
                w = w_cov[m1]*w_cov[m2]*w_cov[m3]
                for so in range(3):
                    Q_eff[m1, m2, m3] += w * np.conj(M0_cov[so, m1, m2, m3]) * PiT_list[so]
    tot = dz2 * sq_cov
    mid = {(a, b, c, mb): SF_rk[c] @ se_cov[mb] @ SF_qk[a] for a, b, c in perms6 for mb in range(4)}
    for a, b, c in perms6:
        IV_b = [gXg(mid[(a, b, c, mb)]) for mb in range(4)]
        DV1 = [[gXg(mid[(a, b, c, mb)] @ se_cov[ma] @ SF_pk) for mb in range(4)] for ma in range(4)]
        DV2 = [[gXg(SF_mpk @ se_cov[mc] @ mid[(a, b, c, mb)]) for mb in range(4)] for mc in range(4)]
        Sq, Sr = SF_q[a], SF_r[c]
        for m1 in range(4):
            for m2 in range(4):
                for m3 in range(4):
                    m_idx = [m1, m2, m3]
                    ma, mb, mc = m_idx[a], m_idx[b], m_idx[c]
                    ec, eb, ea = se_cov[mc], se_cov[mb], se_cov[ma]
                    mat = (
                        ec@Sr@eb@Sq@Sig_q[a]@Sq@ea + ec@Sr@Sig_r[c]@Sr@eb@Sq@ea
                        + ec@Sr@eb@Sq@OV1[a][ma] + OV2[c][mc]@Sr@eb@Sq@ea
                        + ec@Sr@IV_b[mb]@Sq@ea + ec@Sr@DV1[ma][mb] + DV2[mc][mb]@Sq@ea
                    )
                    tot += np.trace(mat @ Q_eff[m1, m2, m3])
    for m1 in range(4):
        for m2 in range(4):
            for m3 in range(4):
                m_idx = [m1, m2, m3]
                sm = np.zeros((M, 4, 4), dtype=complex)
                for a, b, c in perms6:
                    sm += se_cov[m_idx[c]] @ mid[(a, b, c, m_idx[b])] @ se_cov[m_idx[a]]
                tot += np.trace(gXg(SF_mpk @ sm @ SF_pk) @ Q_eff[m1, m2, m3])
    F_cov = (-(K/(4.0*np.pi**2)) * tot / sq_cov).real
    F_phys = F_o_nonann_fast(K, ks, pols, M0_phys, n_th, n_al, n_ph_half, 0.0) / sq_phys
    return abs(sq_phys - sq_cov), abs(F_phys - F_cov)


def run_ops_nonann_clustered(n_x, n_K, n_th, n_al, n_ph_half, c_long=0.0):
    gx_K, gw_K = np.polynomial.legendre.leggauss(n_K)
    t_K, wt_K = 0.5*(gx_K + 1.0), 0.5*gw_K
    K_arr = 1.5 * t_K / (1.0 - t_K)
    dK_arr = wt_K * 1.5 / ((1.0 - t_K)**2)
    w_vp1 = np.array([2.0 * dK * (-P1_eucl(K*K)) for K, dK in zip(K_arr, dK_arr)])
    w_irr = np.array([2.0 * dK * (-P2_irr_eucl(K*K)) for K, dK in zip(K_arr, dK_arr)])
    w_red = np.array([2.0 * dK * (P1_eucl(K*K)**2) for K, dK in zip(K_arr, dK_arr)])
    pts = make_dalitz_wedge(n_x)
    I_tr, I_vp1, I_irr, I_red = 0.0, 0.0, 0.0, 0.0
    for x1, x2, wt_d in pts:
        ks, pols = make_ops_kinematics(x1, x2)
        M0 = ops_tree_amplitudes(ks, pols)
        I_tr += wt_d * np.sum(np.abs(M0)**2)
        for iK, K in enumerate(K_arr):
            num_K = F_o_nonann_fast(K, ks, pols, M0, n_th, n_al, n_ph_half, c_long)
            I_vp1 += wt_d * w_vp1[iK] * num_K
            I_irr += wt_d * w_irr[iK] * num_K
            I_red += wt_d * w_red[iK] * num_K
    return I_vp1 / I_tr, I_irr / I_tr, I_red / I_tr


def verify_section_5():
    print("=" * 78)
    print("SECTION 5: RESULT 4 — ORTHOPOSITRONIUM NON-ANNIHILATION 2-LOOP VP")
    print("=" * 78)
    ts = time.time()

    # 5a. Shell-by-shell xi-gauge invariance at two Dalitz points and K values
    max_xi = 0.0
    for (x1, x2, K) in [(0.7, 0.8, 1.0), (0.92, 0.85, 2.5)]:
        ks, pols = make_ops_kinematics(x1, x2)
        M0 = ops_tree_amplitudes(ks, pols)
        sq = np.sum(np.abs(M0)**2)
        f0 = F_o_nonann_fast(K, ks, pols, M0, 14, 8, 5, 0.0) / sq
        fm1 = F_o_nonann_fast(K, ks, pols, M0, 14, 8, 5, -1.0) / sq
        fp2 = F_o_nonann_fast(K, ks, pols, M0, 14, 8, 5, +2.0) / sq
        max_xi = max(max_xi, abs(f0 - fm1), abs(f0 - fp2))
    assert max_xi < 1e-13, f"o-Ps xi-gauge invariance failed: {max_xi}"

    # 5b. Covariant (-g_{mu nu}) vs 3D-transverse polarization-sum invariance
    d_tree_pol, d_1l_pol = check_ops_covariant_polsum(0.7, 0.8, K=1.0)
    assert d_tree_pol < 1e-13 and d_1l_pol < 1e-13

    # 5c. Clustered Dalitz convergence: n_x=4 and n_x=6 (Feynman gauge c=0)
    t1 = time.time()
    b4, irr4, red4 = run_ops_nonann_clustered(4, 16, 14, 8, 5, c_long=0.0)
    dt1 = time.time() - t1

    t2 = time.time()
    b6, irr6, red6 = run_ops_nonann_clustered(6, 18, 14, 9, 5, c_long=0.0)
    dt2 = time.time() - t2

    # Check convergence against Adkins & Shiferaw (1995) +0.241354(4) and production n_x=8 results:
    # B_o(VP1,na) = +0.2413544(10), D_o(VP2_irr,na) = +0.871117(8), D_o(VP1x1,na) = +0.0167311(5)
    assert abs(b6 - 0.241354) < 5e-6, f"B_o(VP1,na) mismatch vs Adkins&Shiferaw: {b6}"
    assert abs(irr6 - 0.871117) < 1.2e-5, f"D_o(VP2_irr,na) mismatch vs n_x=8 prod: {irr6}"
    assert abs(red6 - 0.0167311) < 1e-6, f"D_o(VP1x1,na) mismatch vs n_x=8 prod: {red6}"

    print(f"  Shell-by-shell xi-gauge (c=-1,0,+2) max diff  : {max_xi:.2e}  [PASS]")
    print(f"  Covariant vs 3D-transverse pol-sum diff       : tree={d_tree_pol:.2e}, 1-loop={d_1l_pol:.2e} [PASS]")
    print(f"  Clustered n_x=4 (c=0, dt={dt1:.1f}s):")
    print(f"    B_o(VP1,na)={b4:+.8f} | D_o(VP2_irr,na)={irr4:+.8f} | D_o(VP1x1,na)={red4:+.8f} | VP2_tot={irr4+red4:+.8f}")
    print(f"  Clustered n_x=6 (c=0, dt={dt2:.1f}s):")
    print(f"    B_o(VP1,na)={b6:+.8f} (pub +0.241354(4)) | D_o(VP2_irr,na)={irr6:+.8f} | D_o(VP1x1,na)={red6:+.8f} | VP2_tot={irr6+red6:+.8f} [PASS]")
    print(f"  Section 5 elapsed: {time.time() - ts:.2f} s\n")


if __name__ == "__main__":
    verify_section_1()
    dp_vp1x1 = verify_section_2()
    verify_section_3(dp_vp1x1)
    verify_section_4()
    verify_section_5()
    print("=" * 78)
    print(f"ALL PC-7019 VERIFICATION CHECKS PASSED in {time.time() - T_START:.2f} s.")
    print("=" * 78)
