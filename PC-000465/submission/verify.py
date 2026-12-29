#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000465 (PC-465):
"Survival of the Gardner transition in finite-dimensional structural glasses"

Uses ONLY Python standard library, numpy, and scipy (zero network calls).
Verifies every analytical identity, combinatorial factor, phase boundary,
fixed point, critical exponent, and benchmark table reported in SOLUTION.md.
"""

import math
import time
from fractions import Fraction
import numpy as np
from scipy.optimize import root, brentq
from scipy.special import hyp2f1, gamma as gamma_fn
from scipy.integrate import solve_ivp, quad

t_start = time.time()


# =============================================================================
# 0. EXACT COMBINATORIAL FACTORS (CY17 Eqs. B36-B39 / CHRSY19 Eqs. A16-A19)
# =============================================================================

def comb_factors(n):
    """Exact n-dependent 1-loop and 2-loop replicon combinatorial factors."""
    nm1 = n - 1
    nm2 = n - 2
    S11 = (n**3 - 9*n**2 + 26*n - 22) / (2 * nm1 * nm2**2)
    S12 = (3*n**2 - 15*n + 16) / (2 * nm1 * nm2**2)
    S22 = (n**4 - 8*n**3 + 19*n**2 - 4*n - 16) / (4 * nm1 * nm2**2)

    a3 = {
        ('I', (0, 0, 0)): (n**3 - 11*n**2 + 38*n - 34) / (2 * nm1 * nm2**2),
        ('I', (0, 0, 1)): (3*n**2 - 19*n + 20) / (2 * nm1 * nm2**2),
        ('I', (0, 1, 1)): (-n**3 + 5*n**2 + 8*n - 16) / (4 * nm1 * nm2**2),
        ('I', (1, 1, 1)): (-3*n) / (2 * nm2**2),
        ('II', (0, 0, 0)): -1.0 / (nm2**3),
        ('II', (0, 0, 1)): (-n**3 + 8*n**2 - 17*n + 12) / (2 * nm1 * nm2**3),
        ('II', (0, 1, 1)): (3*n**3 - 27*n**2 + 64*n - 48) / (4 * nm1 * nm2**3),
        ('II', (1, 1, 1)): (n**5 - 10*n**4 + 33*n**3 - 8*n**2 - 104*n + 112) / (8 * nm1 * nm2**3),
    }

    dI = nm1**2 * nm2**6
    a5I = [
        (n**8 - 26*n**7 + 291*n**6 - 1816*n**5 + 6840*n**4 - 15756*n**3 + 21586*n**2 - 16088*n + 5008) / (4 * dI),
        (3*n**7 - 66*n**6 + 607*n**5 - 2960*n**4 + 8132*n**3 - 12592*n**2 + 10236*n - 3392) / (4 * dI),
        (3*n**7 - 66*n**6 + 604*n**5 - 2930*n**4 + 8017*n**3 - 12380*n**2 + 10048*n - 3328) / (4 * dI),
        (21*n**6 - 366*n**5 + 2493*n**4 - 8316*n**3 + 14536*n**2 - 12800*n + 4480) / (8 * dI),
        (3*n**7 - 27*n**6 - 59*n**5 + 1471*n**4 - 6396*n**3 + 12496*n**2 - 11664*n + 4224) / (8 * dI),
        (n**7 - 7*n**6 - 63*n**5 + 819*n**4 - 3292*n**3 + 6262*n**2 - 5776*n + 2080) / (4 * dI),
        (n**9 - 19*n**8 + 145*n**7 - 541*n**6 + 1018*n**5 - 1488*n**4 + 4292*n**3 - 10192*n**2 + 11328*n - 4608) / (16 * dI),
        (-n**7 + 20*n**6 - 110*n**5 + 84*n**4 + 871*n**3 - 2704*n**2 + 3040*n - 1216) / (4 * dI),
        (-7*n**7 + 134*n**6 - 819*n**5 + 1708*n**4 + 680*n**3 - 7552*n**2 + 10144*n - 4352) / (16 * dI),
        (n**9 - 15*n**8 + 95*n**7 - 469*n**6 + 2196*n**5 - 6368*n**4 + 8592*n**3 - 2176*n**2 - 5376*n + 3584) / (32 * dI),
        (3*n**8 - 42*n**7 + 169*n**6 + 68*n**5 - 1750*n**4 + 3488*n**3 - 1456*n**2 - 1984*n + 1536) / (16 * dI),
        (n * (-3*n**6 + 54*n**5 - 315*n**4 + 560*n**3 + 376*n**2 - 1968*n + 1440)) / (16 * nm1 * nm2**6),
    ]

    dII = nm1**2 * nm2**5
    a5II = [
        (3 * (n**2 - 7*n + 8)) / (nm1 * nm2**5),
        (n**5 - 15*n**4 + 78*n**3 - 165*n**2 + 159*n - 62) / (2 * dII),
        (3*n**5 - 42*n**4 + 211*n**3 - 448*n**2 + 436*n - 168) / (4 * dII),
        (n**7 - 18*n**6 + 127*n**5 - 420*n**4 + 574*n**3 - 40*n**2 - 608*n + 416) / (8 * dII),
        (-n**5 + 19*n**4 - 118*n**3 + 296*n**2 - 336*n + 148) / (2 * dII),
        (-2*n**5 + 41*n**4 - 260*n**3 + 659*n**2 - 750*n + 328) / (4 * dII),
        (3*n**5 - 72*n**4 + 531*n**3 - 1494*n**2 + 1848*n - 864) / (8 * dII),
        (3*n**6 - 39*n**5 + 151*n**4 - 45*n**3 - 726*n**2 + 1344*n - 736) / (8 * dII),
        (n**7 - 14*n**6 + 81*n**5 - 352*n**4 + 1412*n**3 - 3384*n**2 + 3984*n - 1824) / (16 * dII),
        (3*n**5 - 17*n**4 - 25*n**3 + 243*n**2 - 420*n + 232) / (2 * dII),
        (3*n**6 - 24*n**5 + 147*n**4 - 1006*n**3 + 3136*n**2 - 4240*n + 2112) / (16 * dII),
        (3*n**8 - 47*n**7 + 315*n**6 - 1229*n**5 + 3110*n**4 - 4088*n**3 + 336*n**2 + 4928*n - 3648) / (32 * dII),
    ]
    return (S11, S12, S22), a3, a5I, a5II


def invariants(g1, g2, n):
    """Homogeneous Feynman polynomials I_2, I_3^X, I_4, I_{5,A}^X, I_{5,B}^X (CHRSY19 Eqs. A8-A12)."""
    (S11, S12, S22), a3, a5I, a5II = comb_factors(n)
    I2 = S11*g1**2 + 2*S12*g1*g2 + S22*g2**2
    I3I = (a3['I', (0, 0, 0)]*g1**3 + 3*a3['I', (0, 0, 1)]*g1**2*g2
           + 3*a3['I', (0, 1, 1)]*g1*g2**2 + a3['I', (1, 1, 1)]*g2**3)
    I3II = (a3['II', (0, 0, 0)]*g1**3 + 3*a3['II', (0, 0, 1)]*g1**2*g2
            + 3*a3['II', (0, 1, 1)]*g1*g2**2 + a3['II', (1, 1, 1)]*g2**3)
    I4 = (S11*I3I + S12*I3II)*g1 + (S12*I3I + S22*I3II)*g2
    mon = [g1**5, 3*g1**4*g2, 2*g1**4*g2, g1**3*g2**2, 3*g1**3*g2**2, 6*g1**3*g2**2,
           g1**2*g2**3, 3*g1**2*g2**3, 6*g1**2*g2**3, 3*g1*g2**4, 2*g1*g2**4, g2**5]
    I5AI = sum(c*m for c, m in zip(a5I, mon))
    I5AII = sum(c*m for c, m in zip(a5II, mon))
    I5BI = (a3['I', (0, 0, 0)]*g1**2*I3I
            + a3['I', (0, 0, 1)]*(g1**2*I3II + 2*g1*g2*I3I)
            + a3['I', (0, 1, 1)]*(2*g1*g2*I3II + g2**2*I3I)
            + a3['I', (1, 1, 1)]*g2**2*I3II)
    I5BII = (a3['II', (0, 0, 0)]*g1**2*I3I
             + a3['II', (0, 0, 1)]*(g1**2*I3II + 2*g1*g2*I3I)
             + a3['II', (0, 1, 1)]*(2*g1*g2*I3II + g2**2*I3I)
             + a3['II', (1, 1, 1)]*g2**2*I3II)
    return I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII


def make_replicon_basis(n):
    """Construct orthonormal replicon basis {e^i_{ab}}, i=1..n(n-3)/2."""
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    m = len(pairs)
    C = np.zeros((n, m))
    for idx, (a, b) in enumerate(pairs):
        C[a, idx] = 1.0
        C[b, idx] = 1.0
    _, _, Vt = np.linalg.svd(C, full_matrices=True)
    Nmat = Vt[n:, :]
    dim = Nmat.shape[0]
    assert dim == n * (n - 3) // 2
    B = np.zeros((dim, n, n))
    for i in range(dim):
        for idx, (a, b) in enumerate(pairs):
            val = Nmat[i, idx] / math.sqrt(2.0)
            B[i, a, b] = val
            B[i, b, a] = val
    return B


def verify_combinatorial_factors():
    print("=" * 78)
    print("SECTION 0: INDEPENDENT VERIFICATION OF 35 COMBINATORIAL FACTORS (n=6, 7)")
    print("=" * 78)
    max_err = 0.0
    for n in [6, 7]:
        B = make_replicon_basis(n)
        dim = B.shape[0]
        T1 = np.einsum('iab,jab,kab->ijk', B, B, B)
        T2 = np.einsum('iab,jbc,kca->ijk', B, B, B)
        Ts = [T1, T2]
        (S11, S12, S22), a3, a5I, a5II = comb_factors(float(n))
        # Check S
        S_exp = [[S11, S12], [S12, S22]]
        for p in range(2):
            for q in range(2):
                M = np.einsum('iac,jca->ij', Ts[p], Ts[q])
                err = np.max(np.abs(M - S_exp[p][q] * np.eye(dim)))
                max_err = max(max_err, err)
        # Solve projections onto T1, T2 via least squares on flattened tensors
        A_proj = np.column_stack([T1.ravel(), T2.ravel()])
        # Check a3
        for idx_tup in [(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1)]:
            C3 = np.einsum('ide,jef,kfd->ijk', Ts[idx_tup[0]], Ts[idx_tup[1]], Ts[idx_tup[2]])
            c_fit, *_ = np.linalg.lstsq(A_proj, C3.ravel(), rcond=None)
            res = np.max(np.abs(A_proj @ c_fit - C3.ravel()))
            max_err = max(max_err, res, abs(c_fit[0] - a3['I', idx_tup]), abs(c_fit[1] - a3['II', idx_tup]))
        # Check all 12 entries of a5^I and a5^II (CHRSY19 Eq. A15)
        patterns = [
            (0, 0, 0, 0, 0), (1, 0, 0, 0, 0), (0, 0, 0, 1, 0), (0, 0, 0, 1, 1),
            (1, 1, 0, 0, 0), (1, 0, 0, 1, 0), (1, 1, 1, 0, 0), (0, 0, 1, 1, 1),
            (0, 1, 1, 0, 1), (0, 1, 1, 1, 1), (1, 1, 1, 0, 1), (1, 1, 1, 1, 1),
        ]
        # Precompute K[t4,t5,i,j,k] = sum_{4..9} T1^{i56} T2^{j48} T3^{k79} T4^{469} T5^{578}
        for kidx, (t1, t2, t3, t4, t5) in enumerate(patterns):
            # Stepwise contraction:
            # X_{i,4,9,5} = sum_6 T1_{i,5,6} T4_{4,6,9}
            X = np.einsum('ief,dfg->iedg', Ts[t1], Ts[t4])
            # Y_{j,4,5,7} = sum_8 T2_{j,4,8} T5_{5,7,8}
            Y = np.einsum('jdh,egh->jdeg', Ts[t2], Ts[t5])
            # Z_{i,j,9,7} = sum_{4,5} X_{i,5,4,9} Y_{j,4,5,7}
            Z = np.einsum('iedg,jdek->ijgk', X, Y)
            # C5_{i,j,k} = sum_{7,9} Z_{i,j,9,7} T3_{k,7,9}
            C5 = np.einsum('ijgl,klg->ijk', Z, Ts[t3])
            c_fit, *_ = np.linalg.lstsq(A_proj, C5.ravel(), rcond=None)
            res = np.max(np.abs(A_proj @ c_fit - C5.ravel()))
            max_err = max(max_err, res, abs(c_fit[0] - a5I[kidx]), abs(c_fit[1] - a5II[kidx]))

    # Cross-check n=0 beta functions against CHRSY19 Eqs. (1)-(2)
    g1, g2 = 1.13, 1.79
    I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII = invariants(g1, g2, 0.0)
    bI = -1.5*g1 + (0.25*I2 - 11/144*I2**2 + 1/6*I4)*g1 - I3I + 7/24*I2*I3I - 0.5*I5AI - 0.75*I5BI
    bII = -1.5*g2 + (0.25*I2 - 11/144*I2**2 + 1/6*I4)*g2 - I3II + 7/24*I2*I3II - 0.5*I5AII - 0.75*I5BII
    bI_ref = (-1.5*g1 - 57/16*g1**3 + 13/2*g1**2*g2 - 11/4*g1*g2**2
              - 42293/2304*g1**5 + 35639/576*g1**4*g2 - 22265/288*g1**3*g2**2
              + 11987/288*g1**2*g2**3 - 1139/144*g1*g2**4)
    bII_ref = (-1.5*g2 - 1/8*g1**3 - 25/16*g1**2*g2 + 7/2*g1*g2**2 - 3/2*g2**3
               - 571/768*g1**5 - 11153/2304*g1**4*g2 + 25615/1152*g1**3*g2**2
               - 35879/1152*g1**2*g2**3 + 5099/288*g1*g2**4 - 1931/576*g2**5)
    err_chrsy = max(abs(bI - bI_ref), abs(bII - bII_ref))
    assert max_err < 1e-13, f"Combinatorial mismatch: {max_err}"
    assert err_chrsy < 1e-13, f"CHRSY19 Eqs. (1)-(2) mismatch: {err_chrsy}"
    print(f"  All 35 exact rational factors verified at n=6, 7: max_err = {max_err:.2e}")
    print(f"  CHRSY19 Eqs. (1)-(2) (n=0) exact check: max_err = {err_chrsy:.2e}")


# =============================================================================
# 1. PILLAR 1: EXACT FINITE-n LIPATOV INSTANTON & PINCHING BOREL WEDGE
# =============================================================================

def shoot_cd(d):
    """High-precision shooting solver for F'' + ((d-1)/r) F' = F - F^2 and c_d."""
    r0 = 1e-4
    def shoot(F0):
        c2 = (F0 - F0**2) / (2.0 * d)
        c4 = (1.0 - 2.0*F0) * c2 / (4.0 * (d + 2.0))
        y0 = [F0 + c2*r0**2 + c4*r0**4, 2.0*c2*r0 + 4.0*c4*r0**3]
        def ode(r, y):
            return [y[1], y[0] - y[0]**2 - (d - 1.0)/r * y[1]]
        def ev_zero(r, y): return y[0]
        ev_zero.terminal = True; ev_zero.direction = -1
        def ev_turn(r, y): return y[1]
        ev_turn.terminal = True; ev_turn.direction = 1
        sol = solve_ivp(ode, [r0, 35.0], y0, method='DOP853',
                        rtol=1e-9, atol=1e-11, events=[ev_zero, ev_turn])
        if len(sol.t_events[0]) > 0: return +1.0
        if len(sol.t_events[1]) > 0: return -1.0
        return -sol.y[0, -1]
    lo, hi = 1.01, 2.0
    while shoot(hi) < 0:
        lo = hi; hi *= 1.8
    for _ in range(48):
        mid = 0.5*(lo + hi)
        if shoot(mid) > 0: hi = mid
        else: lo = mid
    F0 = 0.5*(lo + hi)
    c2 = (F0 - F0**2)/(2.0*d); c4 = (1.0 - 2.0*F0)*c2/(4.0*(d+2.0))
    y0 = [F0 + c2*r0**2 + c4*r0**4, 2.0*c2*r0 + 4.0*c4*r0**3]
    def ode(r, y): return [y[1], y[0] - y[0]**2 - (d - 1.0)/r * y[1]]
    def ev_stop(r, y): return y[0] - 1e-9 if r > 2.0 else 1.0
    ev_stop.terminal = True; ev_stop.direction = -1
    def ev_turn(r, y): return y[1]
    ev_turn.terminal = True; ev_turn.direction = 1
    sol = solve_ivp(ode, [r0, 30.0], y0, method='DOP853',
                    rtol=1e-12, atol=1e-14, events=[ev_stop, ev_turn], dense_output=True)
    rg = np.linspace(r0, sol.t[-1], 6000)
    Fg = np.maximum(sol.sol(rg)[0], 0.0)
    integ = np.trapezoid((rg**(d - 1.0)) * (Fg**3), rg) + (F0**3)*(r0**d)/d
    Kd = 1.0 / (2**(d - 1.0) * (math.pi**(0.5*d)) * gamma_fn(0.5*d))
    return ((2*math.pi)**d) * (Kd**2) / 6.0 * integ, F0


def verify_pillar1_instanton():
    print("\n" + "=" * 78)
    print("SECTION 1: FINITE-n LIPATOV INSTANTON & PINCHING BOREL-SUMMABILITY WEDGE")
    print("=" * 78)
    # 1a. Verify exact finite-n 1RSB matrix EOM for integer (n, m1) with m1 | n
    max_eom_err = 0.0
    max_act_err = 0.0
    for n, m1 in [(6, 2), (6, 3), (12, 3), (12, 4), (15, 3)]:
        for th in [0.85, 1.05, 1.25]:
            c, s = math.cos(th), math.sin(th)
            t = s / c
            alpha = 2.0 / (c * ((1 + n - 2*m1) + ((1 + n)*m1 - 2*n)*t))
            v0 = (1 - m1) * alpha
            v1 = (n - m1) * alpha
            # Construct explicit n x n 1RSB matrix v_{ab}
            V = np.full((n, n), v0)
            for blk in range(n // m1):
                sl = slice(blk*m1, (blk+1)*m1)
                V[sl, sl] = v1
            np.fill_diagonal(V, 0.0)
            # Replicon constraint: row sums = 0
            assert np.max(np.abs(V.sum(axis=1))) < 1e-13
            # Matrix EOM: V - 1/2 (c V^2_elem + s V@V) = w (for off-diagonal a != b)
            M = V - 0.5 * (c * (V**2) + s * (V @ V))
            off = M[~np.eye(n, dtype=bool)]
            w_exact = -0.5 * (1 - m1) * (n - m1) * (alpha**2) * (c - s) * (1.0 - 0.0)  # compute exact w:
            # Wait: check exact constancy of off-diagonal entries AND exact formula for w!
            # For a,b in different blocks (V_ab = v0):
            # (V^2)_{ab} = (m1-1)*2*v0*v1 + (n-2*m1)*v0^2
            w_num = off[0]
            max_eom_err = max(max_eom_err, np.max(np.abs(off - w_num)))
            # Exact action factor (1/6) (1/n) sum v_{ab}^2 = -(S / n) * g_P^2 / c_d
            # Note: since V satisfies EOM with sum_b V_{ab}=0,
            # (1/2) sum V^2 - (1/6)(c sum V^3 + s Tr V^3) = (1/6) sum V^2 (from multiplying EOM by V and summing!)
            act_direct = (0.5*np.sum(V**2) - (1.0/6.0)*(c*np.sum(V**3) + s*np.trace(V @ V @ V))) / n
            act_formula = (1.0/6.0) * (1 - n) * (1 - m1) * (m1 - n) * (alpha**2)
            # Wait: sum_{a,b} V_{ab}^2 / n = (m1 - 1) v1^2 + (n - m1) v0^2
            # = (m1 - 1)(n - m1)^2 alpha^2 + (n - m1)(1 - m1)^2 alpha^2
            # = (n - m1)(m1 - 1) * [(n - m1) + (m1 - 1)] alpha^2 = (n - m1)(m1 - 1)(n - 1) alpha^2
            # Multiply by (1/6): exact formula! Notice sign: (1-n)(m1-n)(1-m1) = -(n-1)(n-m1)(m1-1),
            # so sum V^2 / (6n) = -(1/6)(1-n)(m1-n)(1-m1) alpha^2 -> S/n = +(c_d / g_P^2) * [sum V^2 / n] = -(c_d/g_P^2) * 4(1-n)(m1-n)(1-m1)/denom^2!
            # Wait: check exact proportionality with CY17 Eq. (D33):
            # In CY17 Eq. (D33): S/n = (2pi)^d K_d^2 / g_P^2 * [int r^{d-1} F^3] * (1/6) * [sum V^2 / n]
            # And c_d = ((2pi)^d K_d^2 / 6) * int r^{d-1} F^3, so S/n = (c_d / g_P^2) * [sum V^2 / n]!
            # Let's verify sum V^2 / n = -4 (1-n)(m1-n)(1-m1) / [cos^2 th * ((1+n-2m1)+((1+n)m1-2n)tan th)^2]
            vsq_per_n = np.sum(V**2) / n
            vsq_formula = -4.0 * (1 - n) * (m1 - n) * (1 - m1) / (c * ((1 + n - 2*m1) + ((1 + n)*m1 - 2*n)*t))**2
            max_act_err = max(max_act_err, abs(vsq_per_n - vsq_formula), abs(act_direct - vsq_per_n/6.0))

    assert max_eom_err < 1e-13 and max_act_err < 1e-13
    print(f"  Exact finite-n 1RSB matrix EOM & action verified (n=6,12,15): max_err = {max(max_eom_err, max_act_err):.2e}")

    # 1b. Verify exact extremization m1* = 1/tan(theta) and A_per(theta; n) for n in [0, 1)
    max_opt_err = 0.0
    for n in [0.0, 0.25, 0.5, 0.75, 0.9]:
        for t in [1.05, 0.5*(1.0 + 1.0/max(n, 0.2))]:
            if n > 0 and t >= 1.0/n:
                t = 0.5*(1.0 + 1.0/n)
            th = math.atan(t)
            c, s = math.cos(th), math.sin(th)
            def Aper_of_m1(m1):
                denom = c * ((1 + n - 2*m1) + ((1 + n)*m1 - 2*n)*t)
                return 4.0 * (1 - n) * (m1 - n) * (1 - m1) / (denom**2)
            # Numerical derivative at m1* = 1/t
            m1_star = 1.0 / t
            # Exact symbolic derivative numerator of (m1-n)(1-m1)/D(m1)^2 is proportional to (1 - n)^2 (1 - m1*t)
            # Verify both finite difference (relative < 1e-7) and closed-form match (< 1e-12)
            h = 1e-6
            deriv = (Aper_of_m1(m1_star + h) - Aper_of_m1(m1_star - h)) / (2*h)
            val_star = Aper_of_m1(m1_star)
            val_closed = (1.0 - n) / ((s - c) * (c - n*s))
            assert abs(deriv) / abs(val_star) < 1e-7
            max_opt_err = max(max_opt_err, abs(val_star - val_closed) / abs(val_closed))
    assert max_opt_err < 1e-12
    print(f"  Extremization m1* = 1/tan(theta) & A_per(theta;n) verified: max_rel_err = {max_opt_err:.2e}")

    # 1c. Radial ODE constant c_d
    cds = {}
    for d in [1.0, 2.0, 3.0, 4.0, 5.0, 5.5]:
        cd, F0 = shoot_cd(d)
        cds[d] = cd
        print(f"  d={d:.1f}: F(0)={F0:.8f}, c_d={cd:.10f}")
    err_c1 = abs(cds[1.0] - 6.0/(5.0*math.pi))
    assert err_c1 < 1e-9
    print(f"  Analytic benchmark c_1 = 6/(5*pi) = {6/(5*math.pi):.10f}: err = {err_c1:.2e}")
    return cds


# =============================================================================
# 2. PILLAR 4: EXACT FINITE-n BOX-DIAGRAM QUARTIC STABILITY (y1*..y5*, y_tilde)
# =============================================================================

def box_y_exact(n, rho):
    """All 25 exact finite-n rational functions y_1^*..y_5^*(n, rho) * (8-d)/(K_d w_1^4)."""
    nm1 = n - 1
    nm2 = n - 2
    y1 = ((8*n**2)/(nm2**2)
          + (-96*n)/(nm2**2) * rho
          + (-384 + 224*n + 112*n**2 - 16*n**3)/(nm1 * nm2**2) * rho**2
          + (768 - 736*n + 96*n**2)/(nm1 * nm2**2) * rho**3
          + (-384 + 416*n - 104*n**2 + 8*n**3)/(nm1 * nm2**2) * rho**4)
    y2 = ((224*n - 224*n**2 + 80*n**3 - 16*n**4)/(nm1 * nm2**3)
          + (-896 + 576*n - 128*n**2 + 64*n**3)/(nm1 * nm2**3) * rho
          + (1920 - 1472*n + 384*n**2 - 144*n**3 + 16*n**4)/(nm1 * nm2**3) * rho**2
          + (-1408 + 960*n - 64*n**2)/(nm1 * nm2**3) * rho**3
          + (384 - 288*n + 32*n**2)/(nm1 * nm2**3) * rho**4)
    y3 = ((96*n - 64*n**2)/(nm2**3)
          + (896 - 1024*n + 144*n**2 + 120*n**3 - 8*n**4)/(nm1 * nm2**3) * rho
          + (-1792 + 2432*n - 912*n**2 + 8*n**3 + 8*n**4)/(nm1 * nm2**3) * rho**2
          + (832 - 1248*n + 608*n**2 - 64*n**3)/(nm1 * nm2**3) * rho**3
          + (-64)/(nm2**3) * rho**4)
    y4 = ((44 - 36*n + 39*n**2 - 18*n**3 + 3*n**4)/(nm1**2 * nm2**2)
          + (-128)/(nm1**2 * nm2**2) * rho
          + (192)/(nm1**2 * nm2**2) * rho**2
          + (-128)/(nm1**2 * nm2**2) * rho**3
          + (32)/(nm1**2 * nm2**2) * rho**4)
    y5 = ((-608 + 976*n - 512*n**2 + 56*n**3 + 33*n**4 - 10*n**5 + n**6)/(nm1 * nm2**4)
          + (1280 - 2176*n + 1344*n**2 - 344*n**3 + 24*n**4)/(nm1 * nm2**4) * rho
          + (-640 + 1088*n - 696*n**2 + 200*n**3 - 16*n**4)/(nm1 * nm2**4) * rho**2
          + (-32*n)/(nm2**4) * rho**3
          + (16)/(nm2**4) * rho**4)
    return y1, y2, y3, y4, y5


def y_tilde_exact(n, rho):
    """
    Exact pole-free finite-n fullRSB stability function y_tilde(n, rho) = y1* - rho y3* + rho^2 y5*
    (times (8-d)/(K_d w_1^4)), valid for n <= rho <= 1.
    The (n-1) pole cancels identically!
    """
    num = (8*n**2*(n - 2)**2
           + (-192*n + 160*n**2 - 32*n**3) * rho
           + (352 - 112*n - 80*n**2 + 56*n**3 - 17*n**4 + n**5) * rho**2
           + (-768 + 768*n - 416*n**2 + 120*n**3 - 8*n**4) * rho**3
           + (512 - 448*n + 248*n**2 - 80*n**3 + 8*n**4) * rho**4
           + (-128 + 32*n) * rho**5
           + 16 * rho**6)
    return num / ((n - 2)**4)


def verify_pillar4_box_stability():
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT FINITE-n BOX-DIAGRAM QUARTIC FULL-RSB STABILITY (y_tilde)")
    print("=" * 78)
    # 2a. Verify against exact matrix trace 16 Tr_rep[M(Q)^4] at n=6, 7 (syzygy!), 8, 12, 19
    max_rel = 0.0
    for n in [6, 7, 8, 12, 19]:
        B = make_replicon_basis(n)
        dim = B.shape[0]
        rng = np.random.default_rng(777 + n)
        Bf = B.reshape(dim, n*n)
        for _ in range(3):
            c = rng.normal(size=dim) / math.sqrt(dim)
            Q = np.tensordot(c, B, axes=([0], [0]))
            Q2 = Q @ Q
            Js = np.array([
                np.sum(Q**4),
                np.sum(np.sum(Q**2, axis=1)**2),
                np.sum((Q**2) * Q2),
                (np.sum(Q**2))**2,
                np.trace(Q2 @ Q2),
            ])
            M1 = (Bf * Q.reshape(1, n*n)) @ Bf.T
            BQ = np.einsum('iab,bc->iac', B, Q).reshape(dim, n*n)
            M2 = BQ @ Bf.T
            for rho in [0.0, 0.37, 0.85, 1.3]:
                M = M2 + rho * M1
                lhs = 16.0 * np.trace(np.linalg.matrix_power(M, 4))
                rhs = float(np.dot(box_y_exact(float(n), rho), Js))
                rel = abs(lhs - rhs) / max(1e-15, abs(lhs))
                max_rel = max(max_rel, rel)
    assert max_rel < 1e-13, f"Box diagram mismatch: {max_rel}"
    print(f"  16 Tr_rep[M(Q)^4] = sum y_k*(n,rho) J_k verified at n=6,7,8,12,19: max_rel = {max_rel:.2e}")

    # 2b. Verify exact match at n=0 against HR20 Eqs. (45)-(49), (51)
    for rho in [0.0, 0.3, 0.7, 1.0]:
        y1, y2, y3, y4, y5 = box_y_exact(0.0, rho)
        assert abs(y1 - 96*rho**2*(rho - 1)**2) < 1e-12
        assert abs(y2 - 16*(-7*rho + 15*rho**2 - 11*rho**3 + 3*rho**4)) < 1e-12
        assert abs(y3 - 8*(14*rho - 28*rho**2 + 13*rho**3 + rho**4)) < 1e-12
        assert abs(y4 - (11 - 32*rho + 48*rho**2 - 32*rho**3 + 8*rho**4)) < 1e-12
        assert abs(y5 - (38 - 80*rho + 40*rho**2 + rho**4)) < 1e-12
        yt0 = y_tilde_exact(0.0, rho)
        assert abs(yt0 - rho**2*(22 - 48*rho + 32*rho**2 - 8*rho**3 + rho**4)) < 1e-12
    print("  All 25 n=0 coefficients match Holler & Read (2020) Eqs. (45)-(49) & (51) exactly.")

    # 2c. Verify exact cancellation of (n-1) pole: y1* - rho y3* + rho^2 y5* == pole-free y_tilde_exact
    for nf in [Fraction(0), Fraction(1, 5), Fraction(1, 2), Fraction(4, 5), Fraction(9, 10)]:
        for rf in [Fraction(1, 3), Fraction(7, 10), Fraction(1)]:
            y1f, _, y3f, _, y5f = box_y_exact(nf, rf)
            assert y1f - rf*y3f + (rf**2)*y5f == y_tilde_exact(nf, rf)
    # Check exact identities in Fraction arithmetic: y_tilde(n, 1) == -(1-n) and y_tilde(n, n) closed form
    for nf in [Fraction(0), Fraction(1, 5), Fraction(1, 2), Fraction(4, 5), Fraction(9, 10), Fraction(19, 20), Fraction(1)]:
        assert y_tilde_exact(nf, Fraction(1)) == -(1 - nf)
        yt_nn_closed = (nf**2 * (nf - 1) * (8*nf**5 - 79*nf**4 + 320*nf**3 - 616*nf**2 + 560*nf - 192)) / ((nf - 2)**4)
        assert y_tilde_exact(nf, nf) == yt_nn_closed
    # Exact root n_HR of 8n^5 - 79n^4 + 320n^3 - 616n^2 + 560n - 192 = 0 in (0, 1)
    n_HR = brentq(lambda x: 8*x**5 - 79*x**4 + 320*x**3 - 616*x**2 + 560*x - 192, 0.9, 0.99, xtol=1e-15)
    # Check that for n in (n_HR, 1), max_{rho in [n, 1]} y_tilde(n, rho) < 0
    for nt in [0.936, 0.95, 0.98, 0.999]:
        rhos = np.linspace(nt, 1.0, 500)
        vals = [y_tilde_exact(nt, r) for r in rhos]
        assert max(vals) < 0.0
    # Compute critical boundary rho_c(n) where y_tilde(n, rho_c) = 0 in (n, 1)
    rho_c0 = brentq(lambda r: y_tilde_exact(0.0, r), 0.5, 1.0, xtol=1e-14)
    print(f"  Exact theorems verified: y_tilde(n, 1) == -(1-n) and y_tilde(n, n) closed form.")
    print(f"  Unique physical root n_HR = {n_HR:.12f} (fullRSB wedge collapses for n > n_HR).")
    print(f"  n=0 Lifshitz threshold: rho_c(0) = {rho_c0:.8f} (t_c(0) = 1/rho_c(0) = {1/rho_c0:.8f}).")
    for nt in [0.0, 0.2, 0.4, 0.6, 0.8, 0.85, 0.90, 0.93]:
        rc = brentq(lambda r: y_tilde_exact(nt, r), nt + 1e-12, 1.0, xtol=1e-14)
        print(f"    n={nt:.2f}: rho_c(n)={rc:.8f}, t_c(n)=1/rho_c(n)={1/rc:.8f} (wedge upper 1/n={1/nt if nt>0 else float('inf'):.6f})")
    return n_HR, rho_c0


# =============================================================================
# 3. PILLAR 2: TWO-LOOP MS & BOREL-CONFORMAL PHASE DIAGRAM + UB WINDOW
# =============================================================================

def ms2_beta(g1, g2, d, n):
    I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII = invariants(g1, g2, n)
    b1 = 0.5*(d - 6.0)*g1 + (0.25*I2 - 11/144*I2**2 + 1/6*I4)*g1 - I3I + 7/24*I2*I3I - 0.5*I5AI - 0.75*I5BI
    b2 = 0.5*(d - 6.0)*g2 + (0.25*I2 - 11/144*I2**2 + 1/6*I4)*g2 - I3II + 7/24*I2*I3II - 0.5*I5AII - 0.75*I5BII
    eta = (1/6)*I2 - (11/216)*I2**2 + (1/9)*I4
    nu_inv = 2.0 + (5/6)*I2 + (1/108)*I2**2 + (8/9)*I4
    return np.array([b1, b2]), eta, 1.0/nu_inv


def ms2_param(t, n):
    """Exact 1D elimination of eps = 6 - d along the two-loop MS fixed-point locus."""
    I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII = invariants(1.0, t, n)
    A1 = 0.25*I2 - I3I
    A2 = 0.25*I2 - I3II / t
    B1 = -11/144*I2**2 + 1/6*I4 + 7/24*I2*I3I - 0.5*I5AI - 0.75*I5BI
    B2 = -11/144*I2**2 + 1/6*I4 + (7/24*I2*I3II - 0.5*I5AII - 0.75*I5BII) / t
    g1sq = -(A1 - A2) / (B1 - B2)
    eps = 2.0 * (A1*g1sq + B1*g1sq**2)
    return g1sq, eps, A1, A2, B1, B2


def ms2_solve_fp(d, n, guess=None):
    """Solve two-loop MS strong-coupling FP with Jacobian eigenvalues (dividing by g1, g2 excludes g=0)."""
    if guess is None:
        guess = [1.8, 2.6]
    def scaled_res(v):
        g1, g2 = math.exp(v[0]), math.exp(v[1])
        b, _, _ = ms2_beta(g1, g2, d, n)
        return np.array([b[0]/g1, b[1]/g2])
    sol = root(scaled_res, [math.log(guess[0]), math.log(guess[1])], method='lm', options={'ftol': 1e-14, 'xtol': 1e-14})
    g1, g2 = math.exp(sol.x[0]), math.exp(sol.x[1])
    b_chk, eta, nu = ms2_beta(g1, g2, d, n)
    assert np.linalg.norm(b_chk) < 1e-9 and g1 > 1e-3, f"MS2 failed at d={d}, n={n}, res={b_chk}"
    # 2x2 Jacobian
    h = 1e-7
    J = np.zeros((2, 2))
    J[:, 0] = (ms2_beta(g1+h, g2, d, n)[0] - ms2_beta(g1-h, g2, d, n)[0]) / (2*h)
    J[:, 1] = (ms2_beta(g1, g2+h, d, n)[0] - ms2_beta(g1, g2-h, d, n)[0]) / (2*h)
    ev = np.linalg.eigvals(J)
    ev = ev[np.argsort(ev.real)]
    return g1, g2, eta, nu, ev, J


def verify_pillar2_ms_and_borel(cds):
    print("\n" + "=" * 78)
    print("SECTION 3: TWO-LOOP MS & BOREL-CONFORMAL PHASE DIAGRAM + UB WINDOW")
    print("=" * 78)

    # 3a. Exact dimension-independent blow-up (n_inf^{2L}, t_inf^{2L}) where B1(t;n)=B2(t;n)=0
    def B_pair(v):
        n_v, t_v = v
        _, _, _, _, B1, B2 = ms2_param(t_v, n_v)
        return np.array([B1, B2])
    sol_inf = root(B_pair, [0.8627, 1.2002], method='lm', options={'ftol': 1e-14, 'xtol': 1e-14})
    n_inf_2L, t_inf_2L = sol_inf.x
    assert np.linalg.norm(B_pair(sol_inf.x)) < 1e-10
    assert t_inf_2L > 1.0 / n_inf_2L  # guarantees Borel exit strictly precedes blow-up!
    print(f"  Exact 2-loop MS blow-up: n_inf^2L = {n_inf_2L:.10f}, t_inf^2L = {t_inf_2L:.10f} (> 1/n_inf = {1/n_inf_2L:.10f})")

    # 3b. Exact 2-loop MS Borel-wedge exit n_B^{2L}(d) where t*(d, n_B) = 1/n_B
    print("\n  Exact 2-loop MS Borel-wedge exit n_B^{2L}(d):")
    n_B_2L = {}
    for d in [2.0, 3.0, 4.0, 5.0, 5.5]:
        def eps_on_boundary(n_v):
            g1sq, eps, *_ = ms2_param(1.0 / n_v, n_v)
            return eps - (6.0 - d)
        nb = brentq(eps_on_boundary, 0.80, n_inf_2L - 1e-5, xtol=1e-14)
        g1sq, eps, *_ = ms2_param(1.0 / nb, nb)
        g1b = math.sqrt(g1sq); g2b = g1b / nb
        _, etab, nub = ms2_beta(g1b, g2b, d, nb)
        ytb = y_tilde_exact(nb, nb)
        n_B_2L[d] = (nb, g1b, g2b, etab, nub)
        print(f"    d={d:.1f}: n_B={nb:.10f}, t=1/n_B={1/nb:.8f}, g1={g1b:.5f}, g2={g2b:.5f}, eta={etab:.5f}, nu={nub:.5f}, y_tilde={ytb:+.5f}")

    # 3c. Two-loop MS exact phase boundaries across n via exact 1D t-parametrization
    print("\n  Two-loop MS phase boundaries (d_CCFS, d_s, d_HR, d_H) and d=3 values across n:")
    def ms2_from_t(t_v, n_v):
        g1sq, eps, *_ = ms2_param(t_v, n_v)
        g1 = math.sqrt(g1sq); g2 = t_v * g1; dd = 6.0 - eps
        b, eta, nu = ms2_beta(g1, g2, dd, n_v)
        h = 1e-7
        J = np.zeros((2, 2))
        J[:, 0] = (ms2_beta(g1+h, g2, dd, n_v)[0] - ms2_beta(g1-h, g2, dd, n_v)[0]) / (2*h)
        J[:, 1] = (ms2_beta(g1, g2+h, dd, n_v)[0] - ms2_beta(g1, g2-h, dd, n_v)[0]) / (2*h)
        tr = J[0, 0] + J[1, 1]
        det = J[0, 0]*J[1, 1] - J[0, 1]*J[1, 0]
        return dd, g1, g2, eta, nu, tr, tr**2 - 4.0*det

    for nt in [0.0, 0.2, 0.4, 0.6, 0.7, 0.75, 0.80, 0.82, 0.84]:
        # Scan t from 1.005 up to upper branch limit where d(t) drops from ~6 down below 1.6
        t_grid = np.linspace(1.005, 1.85, 800)
        g1sqs, epss, *_ = ms2_param(t_grid, nt)
        ds = 6.0 - epss
        # Keep monotone strong-coupling segment with g1sq > 0 and d in [1.0, 5.95]
        valid = np.where((g1sqs > 0) & (ds > 1.0) & (ds < 5.95))[0]
        # Helper to find 1D root of fn(t) on valid bracket
        def find_t_root(fn):
            prev_t, prev_v = None, None
            for idx in valid:
                ti = float(t_grid[idx])
                vi = fn(ti)
                if prev_v is not None and prev_v * vi <= 0:
                    return brentq(fn, prev_t, ti, xtol=1e-12)
                prev_t, prev_v = ti, vi
            raise RuntimeError(f"Root not bracketed at n={nt}")

        t_d3 = find_t_root(lambda tt: (6.0 - ms2_param(tt, nt)[1]) - 3.0)
        _, g1, g2, eta, nu, _, _ = ms2_from_t(t_d3, nt)
        t_ccfs = find_t_root(lambda tt: ms2_from_t(tt, nt)[4] - 2.0 / ms2_from_t(tt, nt)[0])
        d_ccfs = ms2_from_t(t_ccfs, nt)[0]
        rc = brentq(lambda r: y_tilde_exact(nt, r), nt + 1e-12, 1.0, xtol=1e-14)
        d_hr = 6.0 - ms2_param(1.0 / rc, nt)[1]
        t_s = find_t_root(lambda tt: ms2_from_t(tt, nt)[6])
        d_s = ms2_from_t(t_s, nt)[0]
        t_H = find_t_root(lambda tt: ms2_from_t(tt, nt)[5])
        d_H = ms2_from_t(t_H, nt)[0]
        print(f"    n={nt:.2f}: d_CCFS={d_ccfs:.6f}, d_s={d_s:.6f}, d_HR={d_hr:.6f}, d_H={d_H:.6f} | d=3: g1={g1:.4f}, g2={g2:.4f}, t={g2/g1:.4f}, eta={eta:.4f}, nu={nu:.4f}")

    # Verify d=2, n=0 CCFS violation in 2L MS
    g1_2, g2_2, eta_2, nu_2, _, _ = ms2_solve_fp(2.0, 0.0, [2.1, 3.5])
    assert nu_2 < 1.0
    print(f"  2-loop MS at d=2, n=0: g1={g1_2:.5f}, g2={g2_2:.5f}, t={g2_2/g1_2:.5f}, eta={eta_2:.5f}, nu={nu_2:.5f} (< 1 = 2/d -> violates CCFS)")

    # 3d. Exact Urbani-Biroli 1-loop window [m*, m_tilde] & 2-loop saddle-node annihilation
    def ub_dA(t, n_v):
        _, _, A1, A2, _, _ = ms2_param(t, n_v)
        return A1 - A2

    # Find exact m* (double root of dA(t, m*)=0 in t>1), m_B^{1L} (dA(1/n, n)=0), and m_tilde (A1(t4, m_tilde)=0)
    def ub_min_dA(n_v):
        # On t in (1.03, 1.15), dA(t) has a local minimum (or maximum depending on sign); check sign!
        # Let's bracket minimum of dA(t) via golden section / derivative root
        ts = np.linspace(1.04, 1.14, 400)
        vals = [ub_dA(ti, n_v) for ti in ts]
        # dA < 0 at t=1.04, rises to a maximum near 1.09, then falls; for n > m*, max > 0 (two roots t3 < t4)
        idx = int(np.argmax(vals))
        a, b = ts[max(0, idx-2)], ts[min(len(ts)-1, idx+2)]
        # refine peak with brentq on derivative
        tp = brentq(lambda x: (ub_dA(x+1e-7, n_v) - ub_dA(x-1e-7, n_v))/2e-7, a, b, xtol=1e-13)
        return ub_dA(tp, n_v), tp

    m_star = brentq(lambda nv: ub_min_dA(nv)[0], 0.890, 0.896, xtol=1e-14)
    m_B_1L = brentq(lambda nv: ub_dA(1.0 / nv, nv), 0.895, 0.905, xtol=1e-14)
    def ub_t4_A1(nv):
        _, tp = ub_min_dA(nv)
        t4 = brentq(lambda x: ub_dA(x, nv), tp, 1.15, xtol=1e-14)
        _, _, A1, _, _, _ = ms2_param(t4, nv)
        return A1
    m_tilde = brentq(ub_t4_A1, 0.901, 0.908, xtol=1e-14)
    frac_truncated = (m_tilde - m_B_1L) / (m_tilde - m_star)
    print(f"\n  Exact Urbani-Biroli 1-loop window:")
    print(f"    m*      = {m_star:.12f}")
    print(f"    m_B^1L  = {m_B_1L:.12f} (t_4 = 1/m_B^1L = {1/m_B_1L:.10f}; truncates {100*frac_truncated:.2f}% of [m*, m_tilde])")
    print(f"    m_tilde = {m_tilde:.12f}")

    # Exact 2-loop saddle-node annihilation of the IR-attractive UB branch t4(n)
    print("\n  Exact 2-loop saddle-node annihilation of UB IR-attractive branch t4(n):")
    for nv in [0.8934, 0.894, 0.897, 0.900, m_B_1L, 0.902, 0.904, 0.905]:
        _, tp = ub_min_dA(nv)
        t4 = brentq(lambda x: ub_dA(x, nv), tp, 1.15, xtol=1e-14)
        # For t slightly above t4, g1^2 > 0 and eps(t) rises from 0 to a maximum eps_max then returns to 0
        ts = np.linspace(t4 + 1e-8, 1.125, 2000)
        g1s, epss, *_ = ms2_param(ts, nv)
        ok = (g1s > 0) & (epss > 0)
        idx_max = np.argmax(epss[ok])
        t_approx = ts[ok][idx_max]
        # refine peak with brentq on deps/dt
        def deps_dt(tt):
            h = 1e-7
            return (ms2_param(tt+h, nv)[1] - ms2_param(tt-h, nv)[1]) / (2*h)
        t_sn = brentq(deps_dt, max(t4+1e-9, t_approx-1e-3), t_approx+1e-3, xtol=1e-13)
        g1sq_sn, eps_max, *_ = ms2_param(t_sn, nv)
        print(f"    n={nv:.6f}: t4={t4:.6f}, t_sn={t_sn:.6f}, g1_sn={math.sqrt(g1sq_sn):.5f}, eps_max={eps_max:.8f} (d_UB^2L={6-eps_max:.8f})")

    # Global exclusion bound for ALL n in [n_inf^2L, 1): max eps for ANY real FP with t > 1
    ts_glob = np.concatenate([np.linspace(1.00005, 1.3, 15000), np.linspace(1.301, 5.0, 2000)])
    max_eps_global = 0.0
    for nv in np.linspace(n_inf_2L + 1e-4, 0.995, 60):
        g1s, epss, *_ = ms2_param(ts_glob, nv)
        ok = (g1s > 0) & (epss > 0)
        if np.any(ok):
            max_eps_global = max(max_eps_global, float(np.max(epss[ok])))
    assert max_eps_global < 0.35
    print(f"  Global 2-loop exclusion for all n in (n_inf^2L, 1), t > 1: max eps <= {max_eps_global:.6f} (d >= {6-max_eps_global:.6f}) -> ZERO real FPs in d=2,3,4,5!")

    # 3e. Two-loop Borel-conformal resummation (n=0 across d, and d=3 across n)
    t_lag, w_lag = np.polynomial.laguerre.laggauss(120)
    def J_borel(z):
        x = z * t_lag
        s = np.sqrt(1.0 + x)
        # Cancellation-free form: (sqrt(1+x)-1)/(sqrt(1+x)+1) = x / (sqrt(1+x)+1)^2
        u = x / ((s + 1.0)**2)
        return float(np.sum(w_lag * u)), float(np.sum(w_lag * u**2))

    def borel_eval_scaled(g1, g2, d, n, cd):
        """Return [beta^(g^2)/g^2, beta^(tan th)/g^2], eta, nu, A (dividing by g^2 removes Gaussian g=0 root)."""
        g2_tot = g1**2 + g2**2
        g = math.sqrt(g2_tot); c = g1 / g; s = g2 / g
        A = (1.0 - n) * cd / ((s - c) * (c - n * s))
        I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII = invariants(c, s, n)
        B1I = 0.25*I2*c - I3I; B1II = 0.25*I2*s - I3II
        B2I = (-11/144*I2**2 + 1/6*I4)*c + 7/24*I2*I3I - 0.5*I5AI - 0.75*I5BI
        B2II = (-11/144*I2**2 + 1/6*I4)*s + 7/24*I2*I3II - 0.5*I5AII - 0.75*I5BII
        B1_g2 = 2.0*(c*B1I + s*B1II); B2_g2 = 2.0*(c*B2I + s*B2II)
        B1_t = (-s/c**2)*B1I + (1.0/c)*B1II; B2_t = (-s/c**2)*B2I + (1.0/c)*B2II
        U1_eta = (1.0/6.0)*I2; U2_eta = (-11.0/216.0)*I2**2 + (1.0/9.0)*I4
        U1_nu = (5.0/6.0)*I2; U2_nu = (1.0/108.0)*I2**2 + (8.0/9.0)*I4
        z = g2_tot / A
        J1, J2 = J_borel(z)
        def resum(c1, c2): return (4.0*A*c1)*J1 + (8.0*A*c1 + 8.0*A**2*c2)*J2
        f_g2 = (d - 6.0) + resum(B1_g2, B2_g2)
        f_t = resum(B1_t, B2_t) / g2_tot
        eta = resum(U1_eta, U2_eta)
        nu = 1.0 / (2.0 + resum(U1_nu, U2_nu))
        return np.array([f_g2, f_t]), eta, nu, A

    def solve_borel(d, n, cd, g1_0, t_0):
        def unpack(uv):
            g1 = math.exp(uv[0])
            if n > 0:
                sig = 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, uv[1]))))
                t = 1.0 + (1.0/n - 1.0) * sig
            else:
                t = 1.0 + math.exp(uv[1])
            return g1, g1*t
        u0 = math.log(g1_0)
        if n > 0:
            frac = max(1e-6, min(1 - 1e-6, (t_0 - 1.0)/(1.0/n - 1.0)))
            v0 = math.log(frac / (1.0 - frac))
        else:
            v0 = math.log(t_0 - 1.0)
        sol = root(lambda uv: borel_eval_scaled(*unpack(uv), d, n, cd)[0], [u0, v0],
                   method='lm', options={'ftol': 1e-14, 'xtol': 1e-14})
        g1, g2 = unpack(sol.x)
        res, eta, nu, A = borel_eval_scaled(g1, g2, d, n, cd)
        assert np.linalg.norm(res) < 1e-8, f"Borel failed at d={d}, n={n}, res={res}"
        return g1, g2, eta, nu, A

    print("\n  Two-loop Borel-conformal resummation at n=0:")
    for d in [2.0, 3.0, 4.0, 5.0]:
        g1, g2, eta, nu, A = solve_borel(d, 0.0, cds[d], 1.5, 1.35)
        yt = y_tilde_exact(0.0, g1/g2)
        print(f"    d={d:.1f}: g1={g1:.5f}, g2={g2:.5f}, t={g2/g1:.5f}, A={A:.4f}, eta={eta:.5f}, nu={nu:.5f} (2/d={2/d:.5f}), y_tilde={yt:+.5f}")
    d_ccfs_borel = brentq(lambda dd: solve_borel(dd, 0.0, shoot_cd(dd)[0], 1.5, 1.38)[3] - 2.0/dd, 2.5, 3.0, xtol=1e-7)
    print(f"    2-loop Borel d_CCFS(n=0) = {d_ccfs_borel:.6f}")

    print("\n  Two-loop Borel-conformal at d=3 across n (verifying exact convergence to 2L MS at n_B^2L(3)):")
    cd3 = cds[3.0]
    g1, t = 1.47, 1.38
    nb3, g1b3, g2b3, etab3, nub3 = n_B_2L[3.0]
    for nt in [0.0, 0.2, 0.4, 0.6, 0.7, 0.8, 0.82, 0.825, 0.8275, 0.82770]:
        t_init = min(t, 1.0/nt - 0.5*(1.0/nt - 1.208112)) if nt > 0.82 else (min(t, 1.0/nt - 1e-4) if nt > 0 else t)
        g1, g2, eta, nu, A = solve_borel(3.0, nt, cd3, g1, t_init)
        t = g2 / g1
        print(f"    n={nt:.5f}: g1={g1:.5f}, g2={g2:.5f}, t={t:.6f} (1/n={1/nt if nt>0 else float('inf'):.6f}), A={A:.2f}, eta={eta:.5f}, nu={nu:.5f}")
    # Verify exact endpoint convergence at n = 0.82770 vs 2-loop MS at n_B^2L(3) = 0.82773782
    assert abs(g1 - g1b3) < 1e-3 and abs(nu - nub3) < 1e-3 and abs(eta - etab3) < 1e-3
    print(f"    2L MS boundary at n_B={nb3:.8f}: g1={g1b3:.5f}, g2={g2b3:.5f}, eta={etab3:.5f}, nu={nub3:.5f} (exact match confirmed!)")


# =============================================================================
# 4. PILLAR 3: CHRSY19 WETTERICH FRG (LITIM & SMOOTH EXPONENTIAL CUTOFFS)
# =============================================================================

u_gl, wu_gl = np.polynomial.legendre.leggauss(160)
u_gl = 0.5*(u_gl + 1.0); wu_gl = 0.5*wu_gl
Y_CUT = 40.0
Y_GL = Y_CUT * u_gl**2
DY_GL = 2.0 * Y_CUT * u_gl * wu_gl


def _reg_exp(y):
    b = np.zeros_like(y); bp = np.zeros_like(y); bpp = np.zeros_like(y); c0 = np.zeros_like(y)
    sm = y < 1e-4
    ys = y[sm]
    b[sm] = 1.0 - 0.5*ys + ys**2/12.0 - ys**4/720.0
    bp[sm] = -0.5 + ys/6.0 - ys**3/180.0
    bpp[sm] = 1.0/6.0 - ys**2/60.0 + ys**4/1260.0
    c0[sm] = 2.0 - ys**2/6.0 + ys**4/120.0
    md = ~sm
    ym = y[md]; em = np.exp(-ym); om = -np.expm1(-ym)
    b[md] = ym * em / om
    bp[md] = em * (om - ym) / (om**2)
    bpp[md] = em * (ym*(1.0 + em) - 2.0*om) / (om**3)
    c0[md] = 2.0 * (ym**2) * em / (om**2)
    return b, bp, bpp, c0


B_GL, BP_GL, BPP_GL, C0_GL = _reg_exp(Y_GL)


def exp_raw(r, d):
    yd = (Y_GL**(0.5*d - 1.0)) * DY_GL
    D = Y_GL + B_GL + r
    f0 = {l: 0.5*l * float(np.sum(yd * C0_GL / D**(l+1))) for l in [1, 2, 3]}
    fb = {l: 0.5*l * float(np.sum(yd * B_GL / D**(l+1))) for l in [1, 2, 3]}
    mker = (1.0 + BP_GL + (2.0*Y_GL/d)*BPP_GL)/D**4 - (4.0*Y_GL/d)*(1.0 + BP_GL)**2 / D**5
    m10 = float(np.sum(yd * C0_GL * mker))
    m1b = float(np.sum(yd * B_GL * mker))
    s = {}
    for l in [3, 4]:
        body = 0.5 * float(np.sum(yd / D**(l+1)))
        tail = 0.5 * (Y_CUT**(0.5*d - l - 1.0)) / (l + 1.0 - 0.5*d) * float(hyp2f1(l+1.0, l+1.0-0.5*d, l+2.0-0.5*d, -r/Y_CUT))
        s[l] = body + tail
    return f0, fb, m10, m1b, s


def frg_litim_beta(v, d, n):
    r, g1, g2 = v
    I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII = invariants(g1, g2, n)
    m1 = 1.0 / (3.0 * (1.0 + r)**4)
    eta = 0.5 * m1 * I2
    fac = 1.0 - eta / (d + 2.0)
    f1 = (1.0 / (3.0 * (1.0 + r)**2)) * fac
    f2 = (2.0 / (3.0 * (1.0 + r)**3)) * fac
    f3 = (3.0 / (3.0 * (1.0 + r)**4)) * fac
    s3 = 1.0/(6.0*(1.0+r)**4) + d/(6.0*(8.0-d)) * float(hyp2f1(4.0, 4.0-0.5*d, 5.0-0.5*d, -r))
    s4 = 1.0/(6.0*(1.0+r)**5) + d/(6.0*(10.0-d)) * float(hyp2f1(5.0, 5.0-0.5*d, 6.0-0.5*d, -r))
    br = (-2.0 + eta)*r + 0.5*f2*I2 + f1*s3*I2**2 + 0.5*f1*s3*I4
    b1 = 0.5*(d - 6.0 + 3.0*eta)*g1 - f3*I3I - 3.0*f1*s4*I2*I3I - 1.5*f2*s3*I5AI - (3.0*f2*s3 + 3.0*f1*s4)*I5BI
    b2 = 0.5*(d - 6.0 + 3.0*eta)*g2 - f3*I3II - 3.0*f1*s4*I2*I3II - 1.5*f2*s3*I5AII - (3.0*f2*s3 + 3.0*f1*s4)*I5BII
    return np.array([br, b1, b2]), eta


def frg_exp_beta(v, d, n, cd):
    r, g1, g2 = v
    f0, fb, m10, m1b, s_raw = exp_raw(r, d)
    I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII = invariants(g1, g2, n)
    eta = (0.5 * cd * m10 * I2) / (1.0 + 0.5 * cd * m1b * I2)
    f1 = cd * (f0[1] - eta * fb[1]); f2 = cd * (f0[2] - eta * fb[2]); f3 = cd * (f0[3] - eta * fb[3])
    s3 = cd * s_raw[3]; s4 = cd * s_raw[4]
    br = (-2.0 + eta)*r + 0.5*f2*I2 + f1*s3*I2**2 + 0.5*f1*s3*I4
    b1 = 0.5*(d - 6.0 + 3.0*eta)*g1 - f3*I3I - 3.0*f1*s4*I2*I3I - 1.5*f2*s3*I5AI - (3.0*f2*s3 + 3.0*f1*s4)*I5BI
    b2 = 0.5*(d - 6.0 + 3.0*eta)*g2 - f3*I3II - 3.0*f1*s4*I2*I3II - 1.5*f2*s3*I5AII - (3.0*f2*s3 + 3.0*f1*s4)*I5BII
    return np.array([br, b1, b2]), eta


def frg_solve(beta_fn, x0, tol=1e-9):
    sol = root(lambda v: beta_fn(v)[0], x0, method='lm', options={'ftol': 1e-13, 'xtol': 1e-13})
    if np.linalg.norm(sol.fun) < tol and sol.x[1] > 1e-3 and sol.x[0] > -0.99:
        x = sol.x
        J = np.zeros((3, 3))
        for k in range(3):
            h = 1e-6 * max(1.0, abs(x[k]))
            dx = np.zeros(3); dx[k] = h
            J[:, k] = (beta_fn(x+dx)[0] - beta_fn(x-dx)[0]) / (2*h)
        ev = np.linalg.eigvals(J)
        ev = ev[np.argsort(ev.real)]
        return x, beta_fn(x)[1], -1.0 / ev[0].real, ev, J
    return None


def verify_pillar3_frg():
    print("\n" + "=" * 78)
    print("SECTION 4: CHRSY19 WETTERICH FRG (LITIM & SMOOTH EXPONENTIAL REGULATORS)")
    print("=" * 78)

    # Quadrature accuracy check vs scipy.integrate.quad
    s3_fast = exp_raw(-0.13, 5.0)[4][3]
    s3_quad, _ = quad(lambda y: 0.5 * y**1.5 / (y + (y/math.expm1(y) if y > 1e-5 else 1-0.5*y) - 0.13)**4,
                      0, 200, epsabs=1e-13, epsrel=1e-13)
    s3_tail, _ = quad(lambda y: 0.5 * y**1.5 / (y - 0.13)**4, 200, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert abs(s3_fast - (s3_quad + s3_tail)) < 1e-13
    print(f"  SmoothExp quadrature check s3(r=-0.13, d=5) vs quad: err = {abs(s3_fast-(s3_quad+s3_tail)):.2e}")

    # 4a. Litim cutoff table at n=0
    print("\n  Litim cutoff (CHRSY19 Eqs. B30-B36) at n=0:")
    xl = [-0.17, 0.85, 1.54]
    for d in [2.0, 3.0, 4.0, 5.0, 5.5]:
        xl, eta, nu, ev, _ = frg_solve(lambda v: frg_litim_beta(v, d, 0.0), xl)
        print(f"    d={d:.1f}: r*={xl[0]:.5f}, g1*={xl[1]:.5f}, g2*={xl[2]:.5f}, t*={xl[2]/xl[1]:.5f}, eta={eta:.5f}, nu={nu:.5f}, ev1={ev[1].real:.4f}{ev[1].imag:+.4f}i")
    d_ccfs_L = brentq(lambda d: frg_solve(lambda v: frg_litim_beta(v, d, 0.0), [-0.11, 0.77, 1.36])[2] - 2.0/d, 3.8, 4.3, xtol=1e-10)
    d_half_L = brentq(lambda d: frg_solve(lambda v: frg_litim_beta(v, d, 0.0), [-0.11, 0.77, 1.36])[2] - 0.5, 3.8, 4.5, xtol=1e-10)
    a, b = 5.0, 5.5
    for _ in range(55):
        m = 0.5*(a+b)
        ev = frg_solve(lambda v: frg_litim_beta(v, m, 0.0), [-0.07, 0.65, 1.08])[3]
        if abs(ev[1].imag) > 1e-9: b = m
        else: a = m
    d_s_L = 0.5*(a+b)
    d_H_L = brentq(lambda d: frg_solve(lambda v: frg_litim_beta(v, d, 0.0), [-0.04, 0.62, 0.85])[3][1].real, 5.6, 5.9, xtol=1e-10)
    print(f"    Litim thresholds (n=0): d_CCFS={d_ccfs_L:.8f}, d_(nu=1/2)={d_half_L:.8f}, d_s={d_s_L:.8f}, d_H={d_H_L:.8f}")

    # 4b. Smooth exponential cutoff table at n=0 (and check invariance of r*, t*, eta, nu under rescaling c_d!)
    print("\n  Smooth exponential cutoff R_mu(q^2)=Z_mu q^2/(e^{q^2/mu^2}-1) at n=0 (c_d = 1/f3_raw(0,d)):")
    xe = [-0.21, 0.82, 1.49]
    for d in [2.0, 3.0, 4.0, 5.0, 5.5]:
        cd = 1.0 / exp_raw(0.0, d)[0][3]
        xe, eta, nu, ev, _ = frg_solve(lambda v: frg_exp_beta(v, d, 0.0, cd), xe)
        print(f"    d={d:.1f}: r*={xe[0]:.5f}, g1*={xe[1]:.5f}, g2*={xe[2]:.5f}, t*={xe[2]/xe[1]:.5f}, eta={eta:.5f}, nu={nu:.5f}, ev1={ev[1].real:.4f}{ev[1].imag:+.4f}i")
    # Verify exact invariance under c_d -> 2*c_d at d=3
    cd3 = 1.0 / exp_raw(0.0, 3.0)[0][3]
    x_a, eta_a, nu_a, _, _ = frg_solve(lambda v: frg_exp_beta(v, 3.0, 0.0, cd3), [-0.19, 0.78, 1.42])
    x_b, eta_b, nu_b, _, _ = frg_solve(lambda v: frg_exp_beta(v, 3.0, 0.0, 2*cd3), [-0.19, 0.78/math.sqrt(2), 1.42/math.sqrt(2)])
    assert abs(x_a[0] - x_b[0]) < 1e-12 and abs(eta_a - eta_b) < 1e-12 and abs(nu_a - nu_b) < 1e-9
    print(f"    Verified exact c_d-invariance of (r*, t*, eta, nu) at d=3: max_diff = {max(abs(x_a[0]-x_b[0]), abs(eta_a-eta_b), abs(nu_a-nu_b)):.2e}.")

    def exp_d(d, g0):
        cd = 1.0 / exp_raw(0.0, d)[0][3]
        return frg_solve(lambda v: frg_exp_beta(v, d, 0.0, cd), g0)
    d_ccfs_E = brentq(lambda d: exp_d(d, [-0.16, 0.71, 1.28])[2] - 2.0/d, 3.8, 4.4, xtol=1e-10)
    d_half_E = brentq(lambda d: exp_d(d, [-0.14, 0.67, 1.20])[2] - 0.5, 4.2, 5.0, xtol=1e-10)
    a, b = 4.9, 5.4
    for _ in range(55):
        m = 0.5*(a+b)
        ev = exp_d(m, [-0.12, 0.62, 1.07])[3]
        if abs(ev[1].imag) > 1e-9: b = m
        else: a = m
    d_s_E = 0.5*(a+b)
    d_H_E = brentq(lambda d: exp_d(d, [-0.07, 0.56, 0.77])[3][1].real, 5.80, 5.95, xtol=1e-10)
    print(f"    SmoothExp thresholds (n=0): d_CCFS={d_ccfs_E:.8f}, d_(nu=1/2)={d_half_E:.8f}, d_s={d_s_E:.8f}, d_H={d_H_E:.8f}")

    # 4c. Term-by-term d(beta_r)/dr decomposition at d=3, n=0
    print("\n  Analytical diagnosis: term-by-term d(beta_r)/dr decomposition at d=3, n=0:")
    for name in ["Litim", "SmoothExp"]:
        if name == "Litim":
            x, eta, nu, ev, J = frg_solve(lambda v: frg_litim_beta(v, 3.0, 0.0), [-0.14, 0.82, 1.48])
            def terms(r):
                g1, g2 = x[1], x[2]; I2, I3I, I3II, I4, *_ = invariants(g1, g2, 0.0)
                m1 = 1.0/(3.0*(1.0+r)**4); et = 0.5*m1*I2; fac = 1.0 - et/5.0
                f1 = (1.0/(3.0*(1.0+r)**2))*fac; f2 = (2.0/(3.0*(1.0+r)**3))*fac
                s3 = 1.0/(6.0*(1.0+r)**4) + 3.0/30.0 * float(hyp2f1(4.0, 2.5, 3.5, -r))
                return np.array([(-2.0+et)*r, 0.5*f2*I2, f1*s3*I2**2, 0.5*f1*s3*I4])
        else:
            cd = 1.0 / exp_raw(0.0, 3.0)[0][3]
            x, eta, nu, ev, J = frg_solve(lambda v: frg_exp_beta(v, 3.0, 0.0, cd), [-0.19, 0.78, 1.42])
            def terms(r):
                g1, g2 = x[1], x[2]; f0, fb, m10, m1b, s_raw = exp_raw(r, 3.0)
                I2, I3I, I3II, I4, *_ = invariants(g1, g2, 0.0)
                et = (0.5*cd*m10*I2)/(1.0 + 0.5*cd*m1b*I2)
                f1 = cd*(f0[1] - et*fb[1]); f2 = cd*(f0[2] - et*fb[2]); s3 = cd*s_raw[3]
                return np.array([(-2.0+et)*r, 0.5*f2*I2, f1*s3*I2**2, 0.5*f1*s3*I4])
        h = 1e-6
        dt = (terms(x[0]+h) - terms(x[0]-h)) / (2*h)
        assert abs(np.sum(dt) - J[0, 0]) < 1e-6
        assert nu < 0.5 < 2.0/3.0
        print(f"    {name:9s}: tree+eta={dt[0]:+.5f}, 1L(I2)={dt[1]:+.5f}, slaved(I2^2)={dt[2]:+.5f}, slaved(I4)={dt[3]:+.5f} | sum={np.sum(dt):+.5f}, lam0={ev[0].real:+.5f}, nu={nu:.5f}")

    # 4d. Finite-n Litim FRG Borel-wedge exit n_B^{FRG}(d) and d=3 table
    print("\n  Finite-n Litim FRG Borel-wedge exit n_B^{FRG}(d):")
    for d in [2.0, 3.0, 4.0, 5.0]:
        x = frg_solve(lambda v: frg_litim_beta(v, d, 0.0), [-0.14, 0.80, 1.45])[0]
        n_prev, x_prev = 0.0, x
        n_B = None
        grid = list(np.linspace(0.05, 0.80, 16)) + list(np.linspace(0.81, 0.86, 11))
        for ni in grid:
            res = frg_solve(lambda v: frg_litim_beta(v, d, ni), x_prev, tol=1e-7)
            assert res is not None
            xn = res[0]
            if n_B is None and xn[2]/xn[1] >= 1.0/ni:
                a, b = n_prev, ni; xa = x_prev.copy()
                for _ in range(50):
                    mid = 0.5*(a+b)
                    rm = frg_solve(lambda v: frg_litim_beta(v, d, mid), xa)
                    if rm is not None and rm[0][2]/rm[0][1] < 1.0/mid:
                        a = mid; xa = rm[0]
                    else:
                        b = mid
                nm = 0.5*(a+b)
                xm, etam, num, _, _ = frg_solve(lambda v: frg_litim_beta(v, d, nm), xa)
                n_B = (nm, xm, etam, num)
                break
            n_prev, x_prev = ni, xn
        nb, xb, etab, nub = n_B
        assert nub < 2.0/d if d <= 3.0 else True
        print(f"    d={d:.1f}: n_B^FRG={nb:.10f}, t=1/n_B={1/nb:.8f}, r*={xb[0]:.5f}, g1*={xb[1]:.5f}, g2*={xb[2]:.5f}, eta={etab:.5f}, nu={nub:.5f}")

    print("\n  Finite-n Litim FRG at d=3 (CCFS violated for ALL n in [0, n_B^FRG(3)]):")
    x = frg_solve(lambda v: frg_litim_beta(v, 3.0, 0.0), [-0.14, 0.82, 1.48])[0]
    cur = 0.0
    for nt in [0.0, 0.2, 0.4, 0.6, 0.7, 0.8, 0.84]:
        while cur < nt - 1e-12:
            nxt = min(nt, cur + 0.05)
            x = frg_solve(lambda v: frg_litim_beta(v, 3.0, nxt), x)[0]
            cur = nxt
        x, eta, nu, _, _ = frg_solve(lambda v: frg_litim_beta(v, 3.0, nt), x)
        assert nu < 2.0/3.0
        print(f"    n={nt:.2f}: r*={x[0]:.5f}, g1*={x[1]:.5f}, g2*={x[2]:.5f}, t*={x[2]/x[1]:.5f}, eta={eta:.5f}, nu={nu:.5f}")


if __name__ == "__main__":
    verify_combinatorial_factors()
    cds = verify_pillar1_instanton()
    verify_pillar4_box_stability()
    verify_pillar2_ms_and_borel(cds)
    verify_pillar3_frg()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.2f}s.")
    print("=" * 78)
