#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000465 (PC-465):
"Survival of the Gardner transition in finite-dimensional structural glasses"

Uses ONLY Python 3 standard library, numpy, and scipy (zero network calls).
Verifies every analytical identity, combinatorial factor, instanton calculation,
0D large-order benchmark, prescription-independent two-loop MS & FRG result,
finite-n Borel-conformal prescription sensitivity study, and box-diagram
stability theorem reported in SOLUTION.md and CHANGES.md.

Tested cleanly on Python 3.12 / NumPy 2.2.6 / SciPy 1.15.3 with zero warnings.
"""

import math
import time
from decimal import Decimal, getcontext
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
        S_exp = [[S11, S12], [S12, S22]]
        for p in range(2):
            for q in range(2):
                M = np.einsum('iac,jca->ij', Ts[p], Ts[q])
                err = np.max(np.abs(M - S_exp[p][q] * np.eye(dim)))
                max_err = max(max_err, err)
        A_proj = np.column_stack([T1.ravel(), T2.ravel()])
        for idx_tup in [(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1)]:
            C3 = np.einsum('ide,jef,kfd->ijk', Ts[idx_tup[0]], Ts[idx_tup[1]], Ts[idx_tup[2]])
            c_fit, *_ = np.linalg.lstsq(A_proj, C3.ravel(), rcond=None)
            res = np.max(np.abs(A_proj @ c_fit - C3.ravel()))
            max_err = max(max_err, res, abs(c_fit[0] - a3['I', idx_tup]), abs(c_fit[1] - a3['II', idx_tup]))
        patterns = [
            (0, 0, 0, 0, 0), (1, 0, 0, 0, 0), (0, 0, 0, 1, 0), (0, 0, 0, 1, 1),
            (1, 1, 0, 0, 0), (1, 0, 0, 1, 0), (1, 1, 1, 0, 0), (0, 0, 1, 1, 1),
            (0, 1, 1, 0, 1), (0, 1, 1, 1, 1), (1, 1, 1, 0, 1), (1, 1, 1, 1, 1),
        ]
        for kidx, (t1, t2, t3, t4, t5) in enumerate(patterns):
            X = np.einsum('ief,dfg->iedg', Ts[t1], Ts[t4])
            Y = np.einsum('jdh,egh->jdeg', Ts[t2], Ts[t5])
            Z = np.einsum('iedg,jdek->ijgk', X, Y)
            C5 = np.einsum('ijgl,klg->ijk', Z, Ts[t3])
            c_fit, *_ = np.linalg.lstsq(A_proj, C5.ravel(), rcond=None)
            res = np.max(np.abs(A_proj @ c_fit - C5.ravel()))
            max_err = max(max_err, res, abs(c_fit[0] - a5I[kidx]), abs(c_fit[1] - a5II[kidx]))

    # Cross-check replicon projector formula P_{ab,cd} = sum_i e^i_{ab} e^i_{cd} (poles ONLY at n=1, 2!)
    max_proj_err = 0.0
    for n in [4, 5, 6, 7]:
        B = make_replicon_basis(n)
        P_num = np.einsum('iab,icd->abcd', B, B)
        P_ex = np.zeros((n, n, n, n))
        for a in range(n):
            for b in range(n):
                if a == b:
                    continue
                for c in range(n):
                    for d in range(n):
                        if c == d:
                            continue
                        val = 0.5 * ((a == c and b == d) + (a == d and b == c))
                        val -= ((a == c) + (a == d) + (b == c) + (b == d)) / (2.0 * (n - 2))
                        val += 1.0 / ((n - 1) * (n - 2))
                        P_ex[a, b, c, d] = val
        max_proj_err = max(max_proj_err, float(np.max(np.abs(P_num - P_ex))))
    assert max_proj_err < 1e-14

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
    print(f"  Replicon projector P_rep (poles only at n=1,2) verified at n=4..7: max_err = {max_proj_err:.2e}")
    print(f"  CHRSY19 Eqs. (1)-(2) (n=0) exact check: max_err = {err_chrsy:.2e}")


# =============================================================================
# 1. PILLAR 1: FINITE-n LIPATOV INSTANTONS (1RSB, TWO-GROUP S_p x S_{n-p}, 0D TEST)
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


def verify_0d_n4_total_action():
    """
    Exact 0D replicon matrix integral at fixed n=4 (dim=2, t=1.5) to loop order k=22
    in true 50-digit Decimal arithmetic. Directly tests whether the large-order Borel
    singularity at fixed n is the TOTAL action S_tot = (1/6) sum V^2 = 3.25 or S_tot/n = 0.8125.
    """
    getcontext().prec = 50
    t = 1.5
    th = math.atan(t)
    c, s = math.cos(th), math.sin(th)
    # Cross-check exact closed-form n=4 orthonormal replicon cubic potential against numerical SVD basis:
    # For n=4, any replicon matrix has v12=v34=x, v13=v24=y, v14=v23=z with x+y+z=0,
    # sum V^2 = 4(x^2+y^2+z^2) = phi1^2 + phi2^2, sum V^3 = 12 xyz, Tr(V^3) = 24 xyz => T_II == 2 T_I,
    # and (1/6)(c sum V^3 + s Tr V^3) = ((c + 2s)/(12*sqrt(6))) (phi1^3 - 3 phi1 phi2^2).
    B = make_replicon_basis(4)
    T1 = np.einsum('iab,jab,kab->ijk', B, B, B)
    T2 = np.einsum('iab,jbc,kca->ijk', B, B, B)
    assert np.max(np.abs(T2 - 2.0 * T1)) < 1e-15
    T = c * T1 + s * T2
    # Invariant Frobenius norm squared of cubic tensor T: sum_{i,j,k} T_{ijk}^2 = (c + 2s)^2 * 3/2
    c0_exact = Decimal(2) / (Decimal(3) * Decimal(78).sqrt())  # at t=3/2: (c+2s)/(12*sqrt(6)) = 2/(3*sqrt(78))
    # Verify SVD tensor norm matches exact algebraic norm (rotation-invariant check):
    # (T/6) has P_3 = c0 (phi1^3 - 3 phi1 phi2^2), so sum (T_{ijk}/6)^2 = c0^2*(1 + 3*1 + 3*1 + 1) = 4*c0^2?
    # Wait: T_000/6 = c0, T_011/6 = -c0 (appears 3 times: 011, 101, 110) => sum (T_{ijk}/6)^2 = c0^2*(1 + 3) = 4*c0^2.
    assert abs(float(np.sum((T / 6.0) ** 2)) - float(4 * c0_exact ** 2)) < 1e-15
    S_tot_exact = 3.25
    S_per_exact = S_tot_exact / 4.0

    P1 = [c0_exact, Decimal(0), -Decimal(3) * c0_exact, Decimal(0)]
    K = 22
    dfact = [Decimal(1)] * (6*K + 5)
    for j in range(2, 6*K + 5):
        dfact[j] = dfact[j - 2] * (j - 1)
    fact = [Decimal(1)]
    for j in range(1, 2*K + 5):
        fact.append(fact[-1] * j)

    poly = [Decimal(1)]
    Z = [Decimal(1)]
    for m in range(1, 2*K + 1):
        newp = [Decimal(0)] * (len(poly) + 3)
        for i, ci in enumerate(poly):
            for j, pj in enumerate(P1):
                if pj != 0:
                    newp[i + j] += ci * pj
        poly = newp
        if m % 2 == 0:
            deg = 3 * m
            val = Decimal(0)
            for j in range(0, deg + 1, 2):
                val += poly[j] * dfact[deg - j] * dfact[j]
            Z.append(val / fact[m])

    F = [Decimal(0)]
    for k in range(1, K + 1):
        acc = Decimal(k) * Z[k]
        for j in range(1, k):
            acc -= Decimal(j) * F[j] * Z[k - j]
        F.append(acc / Decimal(k))

    rs = [float(Decimal(k) * F[k - 1] / F[k]) for k in range(1, K + 1)]
    R1 = [k*rs[k - 1] - (k - 1)*rs[k - 2] for k in range(2, K + 1)]
    R2 = [(k*R1[k - 2] - (k - 2)*R1[k - 3]) / 2.0 for k in range(3, K + 1)]
    rel_err = abs(R2[-1] - S_tot_exact) / S_tot_exact
    assert rel_err < 1e-3, f"0D n=4 large-order mismatch: R2={R2[-1]} vs {S_tot_exact}"
    print(f"  0D n=4 (dim=2, t=1.5) exact 50-digit k=22 ratio: r_22={rs[-1]:.6f}, R1={R1[-1]:.6f}, R2={R2[-1]:.6f}")
    print(f"    Matches TOTAL action S_tot = {S_tot_exact:.6f} (rel_err={rel_err:.2e}), NOT S_tot/4 = {S_per_exact:.6f}.")


def verify_pillar1_instanton():
    print("\n" + "=" * 78)
    print("SECTION 1: FINITE-n LIPATOV INSTANTONS (0D TEST, 1RSB, & TWO-GROUP S_p x S_{n-p})")
    print("=" * 78)

    # 1a. Exact 0D n=4 large-order test proving total action S_tot governs fixed-n asymptotics
    verify_0d_n4_total_action()

    # 1b. Exact finite-n 1RSB matrix EOM for integer (n, m1) with m1 | n
    max_eom_err = 0.0
    max_act_err = 0.0
    for n, m1 in [(6, 2), (6, 3), (12, 3), (12, 4), (15, 3)]:
        for th in [0.85, 1.05, 1.25]:
            c, s = math.cos(th), math.sin(th)
            t = s / c
            alpha = 2.0 / (c * ((1 + n - 2*m1) + ((1 + n)*m1 - 2*n)*t))
            v0 = (1 - m1) * alpha
            v1 = (n - m1) * alpha
            V = np.full((n, n), v0)
            for blk in range(n // m1):
                sl = slice(blk*m1, (blk+1)*m1)
                V[sl, sl] = v1
            np.fill_diagonal(V, 0.0)
            assert np.max(np.abs(V.sum(axis=1))) < 1e-13
            M = V - 0.5 * (c * (V**2) + s * (V @ V))
            off = M[~np.eye(n, dtype=bool)]
            max_eom_err = max(max_eom_err, float(np.max(np.abs(off - off[0]))))
            act_direct = (0.5*np.sum(V**2) - (1.0/6.0)*(c*np.sum(V**3) + s*np.trace(V @ V @ V))) / n
            vsq_per_n = np.sum(V**2) / n
            vsq_formula = -4.0 * (1 - n) * (m1 - n) * (1 - m1) / (c * ((1 + n - 2*m1) + ((1 + n)*m1 - 2*n)*t))**2
            max_act_err = max(max_act_err, abs(vsq_per_n - vsq_formula), abs(act_direct - vsq_per_n/6.0))
    assert max_eom_err < 1e-13 and max_act_err < 1e-13
    print(f"  1RSB matrix EOM & per-replica action verified (n=6,12,15): max_err = {max(max_eom_err, max_act_err):.2e}")

    # 1RSB extremization m1* = 1/tan(theta) and A_per(theta; n)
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
            m1_star = 1.0 / t
            h = 1e-6
            deriv = (Aper_of_m1(m1_star + h) - Aper_of_m1(m1_star - h)) / (2*h)
            val_star = Aper_of_m1(m1_star)
            val_closed = (1.0 - n) / ((s - c) * (c - n*s))
            assert abs(deriv) / abs(val_star) < 1e-7
            max_opt_err = max(max_opt_err, abs(val_star - val_closed) / abs(val_closed))
    assert max_opt_err < 1e-12
    print(f"  1RSB extremization m1* = 1/tan(theta) & A_per(theta;n) verified: max_rel_err = {max_opt_err:.2e}")

    # 1c. NEW: Exact two-group S_p x S_{n-p} localized total-action instanton!
    max_2g_eom = 0.0
    max_2g_act = 0.0
    for n, p in [(5, 2), (6, 2), (6, 3), (7, 2), (7, 3), (8, 3), (9, 4), (10, 3)]:
        q = n - p
        u = p * q
        N = (n - 1) * (n - 2)
        for th in [0.85, 1.05, 1.25]:
            c, s = math.cos(th), math.sin(th)
            Pc = (1 - n)*(2 - n**2) + (6 - 4*n)*u
            Ps = -n*(1 - n)*(3 - 2*n) + (-4 + n + n**2)*u
            denom_unit = (c * Pc + s * Ps) / ((n - 1) * (n - 2)**2)
            alpha = 2.0 / denom_unit
            vAA = (q * (q - 1) / N) * alpha
            vAB = (-(p - 1) * (q - 1) / N) * alpha
            vBB = (p * (p - 1) / N) * alpha
            V = np.full((n, n), vAB)
            V[:p, :p] = vAA
            V[p:, p:] = vBB
            np.fill_diagonal(V, 0.0)
            assert np.max(np.abs(V.sum(axis=1))) < 1e-13
            M = V - 0.5 * (c * (V**2) + s * (V @ V))
            wA = M[0, 1]
            wB = M[p, p + 1]
            # Check M_{ab} == (w_a + w_b)/2 for all a != b
            W = np.array([wA]*p + [wB]*q)
            M_exp = 0.5 * (W[:, None] + W[None, :])
            mask = ~np.eye(n, dtype=bool)
            max_2g_eom = max(max_2g_eom, float(np.max(np.abs(M[mask] - M_exp[mask]))))
            # Exact total action sum V^2 (NO division by n!)
            act_direct = 0.5*np.sum(V**2) - (1.0/6.0)*(c*np.sum(V**3) + s*np.trace(V @ V @ V))
            vsq_tot = float(np.sum(V**2))
            vsq_formula = 4.0 * u * (u - n + 1) * (n - 1) * ((n - 2)**3) / ((c * Pc + s * Ps)**2)
            max_2g_act = max(max_2g_act, abs(vsq_tot - vsq_formula), abs(act_direct - vsq_tot/6.0))
    assert max_2g_eom < 1e-12 and max_2g_act < 1e-12
    print(f"  Two-group S_p x S_{{n-p}} matrix EOM & TOTAL action verified (n=5..10): max_err = {max(max_2g_eom, max_2g_act):.2e}")

    # Exact Fraction proof of A_2grp(theta; n) extremization, n=0 identity with A_CY17, and n->1^- limit
    for nf in [Fraction(0), Fraction(1, 5), Fraction(1, 2), Fraction(3, 4)]:
        for tf in [Fraction(6, 5), Fraction(3, 2)]:
            if nf > 0 and tf >= Fraction(2 - nf**2, nf*(3 - 2*nf)):
                continue
            b = 1 - nf
            D0 = b * ((2 - nf**2) - tf * nf * (3 - 2*nf))
            D1 = (6 - 4*nf) + tf * (-4 + nf + nf**2)
            u_star = -b * D0 / (2*D0 - b*D1)
            assert nf - 1 < u_star < 0
            Pc = (1 - nf)*(2 - nf**2) + (6 - 4*nf)*u_star
            Ps = -nf*(1 - nf)*(3 - 2*nf) + (-4 + nf + nf**2)*u_star
            neg_sumV2 = -4 * u_star * (u_star + b) * (nf - 1) * ((nf - 2)**3) / ((Pc + tf*Ps)**2)
            closed = (1 - nf)*(2 - nf) / ((tf - 1) * ((2 - nf**2) - nf*(3 - 2*nf)*tf))
            assert neg_sumV2 == closed
            if nf == 0:
                cy17_n0 = Fraction(1, tf - 1)
                assert closed == cy17_n0
    # Strict wedge ordering: t_2grp(n) - 1/n == -(1-n)^2 / (n*(3-2n)) < 0 for all n in (0, 1)
    for nf in [Fraction(1, 10), Fraction(1, 5), Fraction(1, 2), Fraction(4, 5), Fraction(9, 10)]:
        t_2grp = (2 - nf**2) / (nf * (3 - 2*nf))
        assert t_2grp - Fraction(1, nf) == -(1 - nf)**2 / (nf * (3 - 2*nf)) < 0
    # Leading n -> 1^- coincidence across all three prescriptions at fixed theta != pi/4
    eps1 = 1e-7; n1 = 1.0 - eps1
    for t in [0.0, 0.5, 1.5, 2.0]:
        th = math.atan(t); c, s = math.cos(th), math.sin(th)
        lead = -1.0 / ((s - c)**2)
        a_per = (1 - n1) / ((s - c)*(c - n1*s)) / eps1
        a_nper = n1 * a_per
        a_2grp = (1 - n1)*(2 - n1) / ((s - c)*((2 - n1**2)*c - n1*(3 - 2*n1)*s)) / eps1
        assert max(abs(a_per - lead), abs(a_nper - lead), abs(a_2grp - lead)) < 1e-4
    print("  Exact Fraction proofs verified: A_2grp(theta; n), A_2grp(theta; 0) == A_CY17(theta), t_2grp(n) < 1/n, n->1^- coincidence.")

    # 1d. Demonstrate existence of distinct multi-block (k=2 + background) saddles at non-integer n
    def find_k2_saddle(n, p, t):
        th = math.atan(t); c, s = math.cos(th), math.sin(th)
        k = 2; q = n - k*p
        def unpack(xy):
            v_in, v_bb = xy
            v_bg = -((p - 1)*v_in + (k - 1)*p*v_bb) / q
            v_gg = -(k*p*v_bg) / (q - 1)
            return v_in, v_bb, v_bg, v_gg
        def res(xy):
            v_in, v_bb, v_bg, v_gg = unpack(xy)
            V2_in = (p - 2)*v_in**2 + p*v_bb**2 + q*v_bg**2
            V2_bb = 2*(p - 1)*v_in*v_bb + q*v_bg**2
            V2_bg = (p - 1)*v_in*v_bg + p*v_bb*v_bg + (q - 1)*v_bg*v_gg
            V2_gg = 2*p*v_bg**2 + (q - 2)*v_gg**2
            E_in = v_in - 0.5*(c*v_in**2 + s*V2_in)
            E_bb = v_bb - 0.5*(c*v_bb**2 + s*V2_bb)
            E_bg = v_bg - 0.5*(c*v_bg**2 + s*V2_bg)
            E_gg = v_gg - 0.5*(c*v_gg**2 + s*V2_gg)
            return np.array([E_in - E_bb, E_in + E_gg - 2*E_bg])
        rng = np.random.default_rng(7)
        for _ in range(25):
            sol = root(res, rng.normal(0, 1.5, size=2), method='hybr')
            if sol.success and np.linalg.norm(sol.fun) < 1e-11 and abs(sol.x[0] - sol.x[1]) > 1e-3:
                v_in, v_bb, v_bg, v_gg = unpack(sol.x)
                sv = 2*p*(p-1)*v_in**2 + 2*p**2*v_bb**2 + 4*p*q*v_bg**2 + q*(q-1)*v_gg**2
                if sv < -1e-4:
                    return -sv
        raise RuntimeError(f"k=2 non-degenerate saddle not found at n={n}, p={p}")
    sv_k2_n0 = find_k2_saddle(0.0, 0.25, 1.5)
    sv_k2_n02 = find_k2_saddle(0.2, 0.25, 1.5)
    print(f"  Non-degenerate k=2 multi-block saddles verified at t=1.5: -sumV2(n=0,p=0.25)={sv_k2_n0:.4f}, -sumV2(n=0.2,p=0.25)={sv_k2_n02:.4f}")

    # 1e. Radial ODE constant c_d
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
    """Exact pole-free finite-n fullRSB stability function y_tilde(n, rho) = y1* - rho y3* + rho^2 y5*."""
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

    for nf in [Fraction(0), Fraction(1, 5), Fraction(1, 2), Fraction(4, 5), Fraction(9, 10)]:
        for rf in [Fraction(1, 3), Fraction(7, 10), Fraction(1)]:
            y1f, _, y3f, _, y5f = box_y_exact(nf, rf)
            assert y1f - rf*y3f + (rf**2)*y5f == y_tilde_exact(nf, rf)
    for nf in [Fraction(0), Fraction(1, 5), Fraction(1, 2), Fraction(4, 5), Fraction(9, 10), Fraction(19, 20), Fraction(1)]:
        assert y_tilde_exact(nf, Fraction(1)) == -(1 - nf)
        yt_nn_closed = (nf**2 * (nf - 1) * (8*nf**5 - 79*nf**4 + 320*nf**3 - 616*nf**2 + 560*nf - 192)) / ((nf - 2)**4)
        assert y_tilde_exact(nf, nf) == yt_nn_closed
    n_HR = brentq(lambda x: 8*x**5 - 79*x**4 + 320*x**3 - 616*x**2 + 560*x - 192, 0.9, 0.99, xtol=1e-15)
    for nt in [0.936, 0.95, 0.98, 0.999]:
        rhos = np.linspace(nt, 1.0, 500)
        assert max(y_tilde_exact(nt, r) for r in rhos) < 0.0
    rho_c0 = brentq(lambda r: y_tilde_exact(0.0, r), 0.5, 1.0, xtol=1e-14)
    print(f"  Exact theorems verified: y_tilde(n, 1) == -(1-n) and y_tilde(n, n) closed form.")
    print(f"  Unique physical root n_HR = {n_HR:.12f} (fullRSB wedge collapses for n > n_HR).")
    print(f"  n=0 Lifshitz threshold: rho_c(0) = {rho_c0:.8f} (t_c(0) = 1/rho_c(0) = {1/rho_c0:.8f}).")
    for nt in [0.0, 0.2, 0.4, 0.6, 0.8, 0.85, 0.90, 0.93]:
        rc = brentq(lambda r: y_tilde_exact(nt, r), nt + 1e-12, 1.0, xtol=1e-14)
        print(f"    n={nt:.2f}: rho_c(n)={rc:.8f}, t_c(n)=1/rho_c(n)={1/rc:.8f} (1/n={1/nt if nt>0 else float('inf'):.6f})")
    return n_HR, rho_c0


# =============================================================================
# 3. PILLAR 2: TWO-LOOP MS (PRESCRIPTION-INDEPENDENT) & BOREL-CONFORMAL SENSITIVITY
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
    """Solve two-loop MS strong-coupling FP with Jacobian eigenvalues."""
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
    h = 1e-7
    J = np.zeros((2, 2))
    J[:, 0] = (ms2_beta(g1+h, g2, d, n)[0] - ms2_beta(g1-h, g2, d, n)[0]) / (2*h)
    J[:, 1] = (ms2_beta(g1, g2+h, d, n)[0] - ms2_beta(g1, g2-h, d, n)[0]) / (2*h)
    ev = np.linalg.eigvals(J)
    ev = ev[np.argsort(ev.real)]
    return g1, g2, eta, nu, ev, J


# Cancellation-free Gauss-Legendre quadrature for Borel-conformal factors Phi_1(z), Phi_2(z)
# s = 60 * u^2 on u in [0, 1] -> machine precision (< 1e-15) across all z >= 0, zero A^2 cancellation!
_u_bgl, _w_bgl = np.polynomial.legendre.leggauss(120)
_u_bgl = 0.5 * (_u_bgl + 1.0)
_w_bgl = 0.5 * _w_bgl
_S_BGL = 60.0 * (_u_bgl ** 2)
_WS_BGL = np.exp(-_S_BGL) * 120.0 * _u_bgl * _w_bgl


def borel_phi(z, ws=_WS_BGL):
    """
    Cancellation-free Borel-conformal resummation factors Phi_1(z), Phi_2(z):
      R(g^2) = c_1 g^2 Phi_1(z) + c_2 g^4 Phi_2(z),   z = g^2 / A >= 0,
      Phi_1(z) = int_0^inf e^{-s} [4 s w(zs) + 8 z s^2 w(zs)^2] ds = 1 - (9/8)z^2 + O(z^3),
      Phi_2(z) = int_0^inf e^{-s} [8 s^2 w(zs)^2] ds               = 1 - 3 z + O(z^2),
    with w(x) = (sqrt(1 + x) + 1)^{-2}. Eliminates A and A^2 multiplication completely.
    """
    x = z * _S_BGL
    w = 1.0 / ((np.sqrt(1.0 + x) + 1.0) ** 2)
    sw = _S_BGL * w
    p2 = 8.0 * float(np.sum(ws * (sw ** 2)))
    p1 = 4.0 * float(np.sum(ws * sw)) + z * p2
    return p1, p2


def borel_eval_clean(g1, t, d, n, cd, mode='Aper', ws=_WS_BGL):
    """
    Evaluate scaled two-loop Borel-conformal beta functions [beta^{(g^2)}/g^2, beta^{(tan th)}/g^2],
    eta, nu, and A in well-conditioned (g1, t) coordinates without computing A directly in resum().
    mode in {'Aper', 'A2grp', 'nAper'}.
    """
    inv_norm = 1.0 / math.sqrt(1.0 + t*t)
    c = inv_norm
    s = t * inv_norm
    g2_tot = g1 * g1 * (1.0 + t*t)
    if mode == 'Aper':
        invA = (t - 1.0) * (1.0 - n*t) / ((1.0 - n) * cd * (1.0 + t*t))
    elif mode == 'nAper':
        invA = (t - 1.0) * (1.0 - n*t) / (n * (1.0 - n) * cd * (1.0 + t*t))
    elif mode == 'A2grp':
        invA = (t - 1.0) * ((2.0 - n*n) - n*(3.0 - 2.0*n)*t) / ((1.0 - n)*(2.0 - n)*cd*(1.0 + t*t))
    else:
        raise ValueError(f"Unknown mode: {mode}")
    z = g2_tot * invA
    if z < 0.0:
        return np.array([1e6, 1e6]), 0.0, 0.0, float('nan')
    P1, P2 = borel_phi(z, ws)
    I2, I3I, I3II, I4, I5AI, I5AII, I5BI, I5BII = invariants(c, s, n)
    B1I = 0.25*I2*c - I3I
    B1II = 0.25*I2*s - I3II
    B2I = (-11/144*I2**2 + 1/6*I4)*c + 7/24*I2*I3I - 0.5*I5AI - 0.75*I5BI
    B2II = (-11/144*I2**2 + 1/6*I4)*s + 7/24*I2*I3II - 0.5*I5AII - 0.75*I5BII
    B1_g2 = 2.0*(c*B1I + s*B1II)
    B2_g2 = 2.0*(c*B2I + s*B2II)
    B1_t = (-s/(c*c))*B1I + (1.0/c)*B1II
    B2_t = (-s/(c*c))*B2I + (1.0/c)*B2II
    U1_eta = (1.0/6.0)*I2
    U2_eta = (-11.0/216.0)*I2**2 + (1.0/9.0)*I4
    U1_nu = (5.0/6.0)*I2
    U2_nu = (1.0/108.0)*I2**2 + (8.0/9.0)*I4
    f_g2 = (d - 6.0) + B1_g2 * g2_tot * P1 + B2_g2 * (g2_tot**2) * P2
    f_t = B1_t * P1 + B2_t * g2_tot * P2
    eta = U1_eta * g2_tot * P1 + U2_eta * (g2_tot**2) * P2
    nu = 1.0 / (2.0 + U1_nu * g2_tot * P1 + U2_nu * (g2_tot**2) * P2)
    A = (1.0 / invA) if invA > 0.0 else float('inf')
    return np.array([f_g2, f_t]), eta, nu, A


def solve_borel_clean(d, n, cd, g1_0, t_0, mode='Aper', ws=_WS_BGL, tol=1e-11):
    """
    Damped central-difference Newton solver directly in well-conditioned (g1, t) coordinates.
    Eliminates sigmoid ill-conditioning (cond(J) ~ 1e6 -> ~2e3), c - n*s cancellation,
    and A^2 * J2 roundoff amplification; converges cleanly to |res| < 1e-12 even at A > 1e6.
    """
    t_max = ((2.0 - n*n)/(n*(3.0 - 2.0*n)) if mode == 'A2grp' else 1.0/n) if n > 0 else 1e12
    x = np.array([g1_0, min(t_0, t_max - 1e-8) if n > 0 else t_0], dtype=float)
    for _ in range(50):
        f, eta, nu, A = borel_eval_clean(x[0], x[1], d, n, cd, mode, ws)
        if np.linalg.norm(f) < 1e-13:
            break
        J = np.zeros((2, 2))
        hg = 1e-7 * max(1.0, abs(x[0]))
        J[:, 0] = (borel_eval_clean(x[0]+hg, x[1], d, n, cd, mode, ws)[0] -
                   borel_eval_clean(x[0]-hg, x[1], d, n, cd, mode, ws)[0]) / (2.0*hg)
        ht = min(1e-7, 0.25*(t_max - x[1]), 0.25*(x[1] - 1.0)) if n > 0 else 1e-7
        J[:, 1] = (borel_eval_clean(x[0], x[1]+ht, d, n, cd, mode, ws)[0] -
                   borel_eval_clean(x[0], x[1]-ht, d, n, cd, mode, ws)[0]) / (2.0*ht)
        step = np.linalg.solve(J, -f)
        alpha = 1.0
        fnorm = np.linalg.norm(f)
        while alpha > 1e-10:
            xn = x + alpha * step
            if xn[0] > 0.05 and xn[1] > 1.0 + 1e-12 and (n == 0 or xn[1] < t_max - 1e-13):
                fn = borel_eval_clean(xn[0], xn[1], d, n, cd, mode, ws)[0]
                if np.linalg.norm(fn) < fnorm or alpha < 1e-5:
                    x = xn
                    break
            alpha *= 0.5
        else:
            break
    f, eta, nu, A = borel_eval_clean(x[0], x[1], d, n, cd, mode, ws)
    res_norm = float(np.linalg.norm(f))
    assert res_norm < tol, f"Borel ({mode}) failed at d={d}, n={n}, |res|={res_norm:.2e}"
    return x[0], x[0]*x[1], eta, nu, A, res_norm


def verify_pillar2_ms_and_borel(cds):
    print("\n" + "=" * 78)
    print("SECTION 3: TWO-LOOP MS (PRESCRIPTION-INDEPENDENT) & BOREL-CONFORMAL STUDY")
    print("=" * 78)

    # 3a. Exact prescription-independent 2-loop MS blow-up (n_inf^{2L}, t_inf^{2L})
    def B_pair(v):
        n_v, t_v = v
        _, _, _, _, B1, B2 = ms2_param(t_v, n_v)
        return np.array([B1, B2])
    sol_inf = root(B_pair, [0.8627, 1.2002], method='lm', options={'ftol': 1e-14, 'xtol': 1e-14})
    n_inf_2L, t_inf_2L = sol_inf.x
    assert np.linalg.norm(B_pair(sol_inf.x)) < 1e-10
    assert t_inf_2L > 1.0 / n_inf_2L
    print(f"  Two-loop MS blow-up (prescription-independent): n_inf^2L = {n_inf_2L:.10f}, t_inf^2L = {t_inf_2L:.10f} (> 1/n_inf = {1/n_inf_2L:.10f})")

    # 3b. Two-loop MS wedge exits across BOTH instanton wedges: 1RSB (t=1/n) and 2-group (t=(2-n^2)/(n(3-2n)))
    print("\n  Two-loop MS exits across 1RSB wedge (t = 1/n) vs two-group wedge (t = (2-n^2)/(n(3-2n))):")
    n_B_1RSB = {}
    n_B_2grp = {}
    for d in [2.0, 3.0, 4.0, 5.0, 5.5]:
        nb1 = brentq(lambda nv: ms2_param(1.0 / nv, nv)[1] - (6.0 - d), 0.80, n_inf_2L - 1e-5, xtol=1e-14)
        g1sq1, *_ = ms2_param(1.0 / nb1, nb1)
        g1b1 = math.sqrt(g1sq1); g2b1 = g1b1 / nb1
        _, etab1, nub1 = ms2_beta(g1b1, g2b1, d, nb1)
        ytb1 = y_tilde_exact(nb1, nb1)
        n_B_1RSB[d] = (nb1, g1b1, g2b1, etab1, nub1)

        nb2 = brentq(lambda nv: ms2_param((2.0 - nv*nv)/(nv*(3.0 - 2.0*nv)), nv)[1] - (6.0 - d), 0.75, n_inf_2L - 1e-5, xtol=1e-14)
        t2 = (2.0 - nb2*nb2)/(nb2*(3.0 - 2.0*nb2))
        g1sq2, *_ = ms2_param(t2, nb2)
        g1b2 = math.sqrt(g1sq2); g2b2 = g1b2 * t2
        _, etab2, nub2 = ms2_beta(g1b2, g2b2, d, nb2)
        n_B_2grp[d] = (nb2, g1b2, g2b2, etab2, nub2)

        print(f"    d={d:.1f} | 1RSB: n_B={nb1:.10f}, t={1/nb1:.6f}, g1={g1b1:.5f}, eta={etab1:+.5f}, nu={nub1:.5f}, yt={ytb1:+.5f}")
        print(f"          | 2grp: n_B={nb2:.10f}, t={t2:.6f}, g1={g1b2:.5f}, eta={etab2:+.5f}, nu={nub2:.5f}")

    # 3c. Prescription-independent two-loop MS phase boundaries across n
    print("\n  Two-loop MS phase boundaries (prescription-independent) and d=3 values across n:")
    def ms2_from_t(t_v, n_v):
        g1sq, eps, *_ = ms2_param(t_v, n_v)
        g1 = math.sqrt(g1sq); g2 = t_v * g1; dd = 6.0 - eps
        _, eta, nu = ms2_beta(g1, g2, dd, n_v)
        h = 1e-7
        J = np.zeros((2, 2))
        J[:, 0] = (ms2_beta(g1+h, g2, dd, n_v)[0] - ms2_beta(g1-h, g2, dd, n_v)[0]) / (2*h)
        J[:, 1] = (ms2_beta(g1, g2+h, dd, n_v)[0] - ms2_beta(g1, g2-h, dd, n_v)[0]) / (2*h)
        tr = J[0, 0] + J[1, 1]
        det = J[0, 0]*J[1, 1] - J[0, 1]*J[1, 0]
        return dd, g1, g2, eta, nu, tr, tr**2 - 4.0*det

    for nt in [0.0, 0.2, 0.4, 0.6, 0.7, 0.75, 0.80, 0.82, 0.84]:
        t_grid = np.linspace(1.005, 1.85, 800)
        g1sqs, epss, *_ = ms2_param(t_grid, nt)
        ds = 6.0 - epss
        valid = np.where((g1sqs > 0) & (ds > 1.0) & (ds < 5.95))[0]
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

    g1_2, g2_2, eta_2, nu_2, _, _ = ms2_solve_fp(2.0, 0.0, [2.1, 3.5])
    assert nu_2 < 1.0
    print(f"  2-loop MS at d=2, n=0: g1={g1_2:.5f}, g2={g2_2:.5f}, t={g2_2/g1_2:.5f}, eta={eta_2:.5f}, nu={nu_2:.5f} (< 1 = 2/d: 2-loop approximation unreliable in d=2)")

    # 3d. Exact Urbani-Biroli 1-loop window [m*, m_tilde] & 2-loop saddle-node annihilation
    def ub_dA(t, n_v):
        _, _, A1, A2, _, _ = ms2_param(t, n_v)
        return A1 - A2
    def ub_min_dA(n_v):
        ts = np.linspace(1.04, 1.14, 400)
        vals = [ub_dA(ti, n_v) for ti in ts]
        idx = int(np.argmax(vals))
        a, b = ts[max(0, idx-2)], ts[min(len(ts)-1, idx+2)]
        tp = brentq(lambda x: (ub_dA(x+1e-7, n_v) - ub_dA(x-1e-7, n_v))/2e-7, a, b, xtol=1e-13)
        return ub_dA(tp, n_v), tp
    def ub_t4(n_v):
        _, tp = ub_min_dA(n_v)
        return brentq(lambda x: ub_dA(x, n_v), tp, 1.15, xtol=1e-14)

    m_star = brentq(lambda nv: ub_min_dA(nv)[0], 0.890, 0.896, xtol=1e-14)
    m_B_1RSB = brentq(lambda nv: ub_dA(1.0 / nv, nv), 0.895, 0.905, xtol=1e-14)
    m_B_2grp = brentq(lambda nv: ub_t4(nv) - (2.0 - nv*nv)/(nv*(3.0 - 2.0*nv)), m_star + 1e-7, 0.905, xtol=1e-14)
    m_tilde = brentq(lambda nv: ms2_param(ub_t4(nv), nv)[2], 0.901, 0.908, xtol=1e-14)
    frac_1rsb = (m_tilde - m_B_1RSB) / (m_tilde - m_star)
    frac_2grp = (m_tilde - m_B_2grp) / (m_tilde - m_star)
    print(f"\n  Urbani-Biroli 1-loop window:")
    print(f"    m*       = {m_star:.12f}")
    print(f"    m_B^2grp = {m_B_2grp:.12f} (t_4 = t_2grp = {(2-m_B_2grp**2)/(m_B_2grp*(3-2*m_B_2grp)):.10f}; truncates {100*frac_2grp:.2f}% of [m*, m_tilde])")
    print(f"    m_B^1RSB = {m_B_1RSB:.12f} (t_4 = 1/m_B  = {1/m_B_1RSB:.10f}; truncates {100*frac_1rsb:.2f}% of [m*, m_tilde])")
    print(f"    m_tilde  = {m_tilde:.12f}")

    print("\n  Two-loop saddle-node annihilation of UB IR-attractive branch t4(n) (prescription-independent):")
    for nv in [0.8934, 0.894, 0.897, 0.900, m_B_1RSB, 0.902, 0.904, 0.905]:
        t4 = ub_t4(nv)
        ts = np.linspace(t4 + 1e-8, 1.125, 2000)
        g1s, epss, *_ = ms2_param(ts, nv)
        ok = (g1s > 0) & (epss > 0)
        t_approx = ts[ok][int(np.argmax(epss[ok]))]
        def deps_dt(tt):
            h = 1e-7
            return (ms2_param(tt+h, nv)[1] - ms2_param(tt-h, nv)[1]) / (2*h)
        t_sn = brentq(deps_dt, max(t4+1e-9, t_approx-1e-3), t_approx+1e-3, xtol=1e-13)
        g1sq_sn, eps_max, *_ = ms2_param(t_sn, nv)
        print(f"    n={nv:.6f}: t4={t4:.6f}, t_sn={t_sn:.6f}, g1_sn={math.sqrt(g1sq_sn):.5f}, eps_max={eps_max:.8f} (d_UB^2L={6-eps_max:.8f})")

    ts_glob = np.concatenate([np.linspace(1.00005, 1.3, 15000), np.linspace(1.301, 5.0, 2000)])
    max_eps_global = 0.0
    for nv in np.linspace(n_inf_2L, 0.995, 80):
        g1s, epss, *_ = ms2_param(ts_glob, nv)
        ok = (g1s > 0) & (epss > 0)
        if np.any(ok):
            max_eps_global = max(max_eps_global, float(np.max(epss[ok])))
    assert max_eps_global < 0.35
    print(f"  Global 2-loop exclusion for all n in [n_inf^2L, 1), t > 1: max eps <= {max_eps_global:.6f} (d >= {6-max_eps_global:.6f}) -> ZERO real FPs in d=2,3,4,5!")

    # 3e. Cancellation-free Borel-conformal quadrature verification against scipy.integrate.quad
    max_q_err = 0.0
    for z in [0.0, 1e-6, 1e-4, 1e-2, 0.3, 1.0, 5.0]:
        p1, p2 = borel_phi(z)
        q1, _ = quad(lambda s: math.exp(-s)*(4*s/(math.sqrt(1+z*s)+1)**2 + 8*z*s**2/(math.sqrt(1+z*s)+1)**4),
                     0.0, 100.0, epsabs=1e-13, epsrel=1e-13)
        q2, _ = quad(lambda s: math.exp(-s)*(8*s**2/(math.sqrt(1+z*s)+1)**4),
                     0.0, 100.0, epsabs=1e-13, epsrel=1e-13)
        max_q_err = max(max_q_err, abs(p1 - q1), abs(p2 - q2))
    assert max_q_err < 1e-13
    print(f"\n  Cancellation-free Borel quadrature Phi_1, Phi_2 vs quad (z in [0, 5]): max_err = {max_q_err:.2e}")

    # 3f. Two-loop Borel-conformal at n=0 (IDENTICAL for A_2grp and A_per!)
    print("\n  Two-loop Borel-conformal resummation at n=0 (A_2grp == A_per == A_CY17):")
    for d in [2.0, 3.0, 4.0, 5.0]:
        g1, g2, eta, nu, A, rn = solve_borel_clean(d, 0.0, cds[d], 1.5, 1.35, 'Aper')
        g1b, g2b, etab, nub, Ab, rnb = solve_borel_clean(d, 0.0, cds[d], 1.5, 1.35, 'A2grp')
        assert abs(g1 - g1b) < 1e-13 and abs(nu - nub) < 1e-13 and abs(A - Ab) < 1e-12
        yt = y_tilde_exact(0.0, g1/g2)
        print(f"    d={d:.1f}: g1={g1:.5f}, g2={g2:.5f}, t={g2/g1:.5f}, A={A:.4f}, eta={eta:.5f}, nu={nu:.5f} (2/d={2/d:.5f}), y_tilde={yt:+.5f}, |res|={rn:.1e}")
    d_ccfs_borel = brentq(lambda dd: solve_borel_clean(dd, 0.0, shoot_cd(dd)[0], 1.5, 1.38, 'A2grp')[3] - 2.0/dd, 2.5, 3.0, xtol=1e-7)
    print(f"    2-loop Borel d_CCFS(n=0) = {d_ccfs_borel:.6f}")

    # 3g. Three-way finite-n prescription sensitivity comparison at d=3 (A_2grp vs A_per vs n*A_per)
    print("\n  Finite-n Borel-conformal prescription sensitivity at d=3 (convention-dependent for 0 < n < 1):")
    cd3 = cds[3.0]
    g1_ap, t_ap = 1.47, 1.38
    g1_2g, t_2g = 1.47, 1.38
    for nt in [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.60, 0.70, 0.75, 0.79, 0.80, 0.82]:
        g1m, g2m, etam, num, _, _ = ms2_solve_fp(3.0, nt, [1.5, 2.2])
        g1_ap, g2_ap, eta_ap, nu_ap, A_ap, rn_ap = solve_borel_clean(3.0, nt, cd3, g1_ap, min(t_ap, 1/nt - 1e-4) if nt > 0 else t_ap, 'Aper')
        t_ap = g2_ap / g1_ap
        if nt < 0.7909:
            t_max2 = (2.0 - nt*nt)/(nt*(3.0 - 2.0*nt)) if nt > 0 else 1e12
            g1_2g, g2_2g, eta_2g, nu_2g, A_2g, rn_2g = solve_borel_clean(3.0, nt, cd3, g1_2g, min(t_2g, t_max2 - 1e-4) if nt > 0 else t_2g, 'A2grp')
            t_2g = g2_2g / g1_2g
            s_2g = f"nu={nu_2g:.5f} eta={eta_2g:+.5f} A={A_2g:7.2f}"
        else:
            s_2g = "outside A_2grp wedge       "
        if nt >= 0.05:
            g0_na = 7.5 if nt == 0.05 else (4.5 if nt == 0.10 else (3.5 if nt == 0.15 else (3.0 if nt == 0.20 else g1m)))
            t0_na = 1.034 if nt == 0.05 else (1.065 if nt == 0.10 else (1.096 if nt == 0.15 else (1.125 if nt == 0.20 else min(g2m/g1m, 1/nt - 1e-4))))
            g1_na, g2_na, eta_na, nu_na, A_na, rn_na = solve_borel_clean(3.0, nt, cd3, g0_na, t0_na, 'nAper')
            s_na = f"nu={nu_na:.5f} eta={eta_na:+.5f} g1={g1_na:6.3f} t={g2_na/g1_na:.4f}"
        else:
            s_na = "singular limit (n*Aper -> 0)"
        print(f"    n={nt:.2f} | MS2: nu={num:.5f} | Aper: nu={nu_ap:.5f} eta={eta_ap:+.5f} | A2grp: {s_2g} | n*Aper: {s_na}")

    # Verify reviewer's benchmark at d=3, n=0.20 and exact CCFS crossing of n*Aper
    r_ap_02 = solve_borel_clean(3.0, 0.20, cd3, 1.51, 1.38, 'Aper')
    r_2g_02 = solve_borel_clean(3.0, 0.20, cd3, 1.49, 1.38, 'A2grp')
    r_na_02 = solve_borel_clean(3.0, 0.20, cd3, 3.03, 1.125, 'nAper')
    assert abs(r_ap_02[3] - 0.74679) < 1e-4 and abs(r_2g_02[3] - 0.74949) < 1e-4 and abs(r_na_02[3] - 0.61611) < 1e-4
    n_ccfs_nAper = brentq(lambda nv: solve_borel_clean(3.0, nv, cd3, 2.6, 1.16, 'nAper')[3] - 2.0/3.0, 0.25, 0.30, xtol=1e-12)
    print(f"  Reviewer d=3, n=0.20 benchmark confirmed: nu(Aper)={r_ap_02[3]:.5f}, nu(A2grp)={r_2g_02[3]:.5f}, nu(n*Aper)={r_na_02[3]:.5f} (< 2/3).")
    print(f"  n*Aper crosses CCFS (nu=2/3) at d=3 at n = {n_ccfs_nAper:.8f}, then drifts to t->1+, g1->inf, nu->0+ as n->0+.")

    # 3h. High-precision boundary matching near BOTH wedge exits + 50-trial perturbation robustness test
    print("\n  High-precision boundary matching near wedge exits (cancellation-free Newton solver):")
    nb3_1, g1b3_1, g2b3_1, etab3_1, nub3_1 = n_B_1RSB[3.0]
    g1_c, t_c = 2.12, 1.218
    for nt in [0.80, 0.82, 0.825, 0.8275, 0.82770, 0.827735]:
        g1_c, g2_c, eta_c, nu_c, A_c, rn_c = solve_borel_clean(3.0, nt, cd3, g1_c, min(t_c, 1.0/nt - 1e-6), 'Aper', tol=1e-11)
        t_c = g2_c / g1_c
        print(f"    Aper  n={nt:.6f}: g1={g1_c:.5f}, g2={g2_c:.5f}, t={t_c:.6f} (1/n={1/nt:.6f}), A={A_c:11.2f}, eta={eta_c:+.5f}, nu={nu_c:.5f}, |res|={rn_c:.2e}")
    assert abs(g1_c - g1b3_1) < 1e-3 and abs(nu_c - nub3_1) < 1e-3 and abs(eta_c - etab3_1) < 1e-3
    print(f"    2L MS boundary at n_B^1RSB={nb3_1:.8f}: g1={g1b3_1:.5f}, g2={g2b3_1:.5f}, eta={etab3_1:+.5f}, nu={nub3_1:.5f} (continuous boundary match)")

    nb3_2, g1b3_2, g2b3_2, etab3_2, nub3_2 = n_B_2grp[3.0]
    g1_d, g2_d, eta_d, nu_d, A_d, rn_d = solve_borel_clean(3.0, 0.79090, cd3, g1b3_2, (2-0.79090**2)/(0.79090*(3-2*0.79090)) - 1e-5, 'A2grp', tol=1e-11)
    assert abs(g1_d - g1b3_2) < 1e-3 and abs(nu_d - nub3_2) < 1e-3 and abs(eta_d - etab3_2) < 1e-3
    print(f"    A2grp n=0.790900: g1={g1_d:.5f}, g2={g2_d:.5f}, t={g2_d/g1_d:.6f}, A={A_d:11.2f}, eta={eta_d:+.5f}, nu={nu_d:.5f}, |res|={rn_d:.2e}")
    print(f"    2L MS boundary at n_B^2grp={nb3_2:.8f}: g1={g1b3_2:.5f}, g2={g2b3_2:.5f}, eta={etab3_2:+.5f}, nu={nub3_2:.5f} (continuous boundary match)")

    # 50-trial platform/BLAS/guess robustness stress test at d=3, n=0.82770
    rng = np.random.default_rng(2026)
    max_pert_res = 0.0
    for _ in range(50):
        ws_p = _WS_BGL * (1.0 + rng.normal(0.0, 1e-13, size=len(_WS_BGL)))
        cd_p = cd3 * (1.0 + rng.normal(0.0, 1e-10))
        g1_0 = 2.30761 * (1.0 + rng.normal(0.0, 1e-2))
        t_0 = 1.20814 + rng.normal(0.0, 1e-5)
        *_, rn_p = solve_borel_clean(3.0, 0.82770, cd_p, g1_0, t_0, 'Aper', ws=ws_p, tol=1e-10)
        max_pert_res = max(max_pert_res, rn_p)
    assert max_pert_res < 1e-10
    print(f"  50-trial perturbation robustness stress test at d=3, n=0.82770: max |res| = {max_pert_res:.2e} (< 1e-10)")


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
    sm = y < 1e-2
    ys = y[sm]
    b[sm] = 1.0 - 0.5*ys + ys**2/12.0 - ys**4/720.0 + ys**6/30240.0
    bp[sm] = -0.5 + ys/6.0 - ys**3/180.0 + ys**5/5040.0
    bpp[sm] = 1.0/6.0 - ys**2/60.0 + ys**4/1008.0 - ys**6/21600.0
    c0[sm] = 2.0 - ys**2/6.0 + ys**4/120.0 - ys**6/3024.0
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

    s3_fast = exp_raw(-0.13, 5.0)[4][3]
    s3_quad, _ = quad(lambda y: 0.5 * y**1.5 / (y + (y/math.expm1(y) if y > 1e-5 else 1-0.5*y) - 0.13)**4,
                      0, 200, epsabs=1e-13, epsrel=1e-13)
    s3_tail, _ = quad(lambda y: 0.5 * y**1.5 / (y - 0.13)**4, 200, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert abs(s3_fast - (s3_quad + s3_tail)) < 1e-13
    print(f"  SmoothExp quadrature check s3(r=-0.13, d=5) vs quad: err = {abs(s3_fast-(s3_quad+s3_tail)):.2e}")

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

    print("\n  Smooth exponential cutoff R_mu(q^2)=Z_mu q^2/(e^{q^2/mu^2}-1) at n=0 (c_d = 1/f3_raw(0,d)):")
    xe = [-0.21, 0.82, 1.49]
    for d in [2.0, 3.0, 4.0, 5.0, 5.5]:
        cd = 1.0 / exp_raw(0.0, d)[0][3]
        xe, eta, nu, ev, _ = frg_solve(lambda v: frg_exp_beta(v, d, 0.0, cd), xe)
        print(f"    d={d:.1f}: r*={xe[0]:.5f}, g1*={xe[1]:.5f}, g2*={xe[2]:.5f}, t*={xe[2]/xe[1]:.5f}, eta={eta:.5f}, nu={nu:.5f}, ev1={ev[1].real:.4f}{ev[1].imag:+.4f}i")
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

    print("\n  Finite-n Litim FRG wedge exits (1RSB t=1/n and two-group t=t_2grp):")
    for d in [2.0, 3.0, 4.0, 5.0]:
        x = frg_solve(lambda v: frg_litim_beta(v, d, 0.0), [-0.14, 0.80, 1.45])[0]
        n_prev, x_prev = 0.0, x
        n_B1, n_B2 = None, None
        grid = list(np.linspace(0.05, 0.80, 16)) + list(np.linspace(0.81, 0.86, 11))
        for ni in grid:
            res = frg_solve(lambda v: frg_litim_beta(v, d, ni), x_prev, tol=1e-7)
            assert res is not None
            xn = res[0]
            t_cur = xn[2] / xn[1]
            t_2g_lim = (2.0 - ni*ni)/(ni*(3.0 - 2.0*ni))
            if n_B2 is None and t_cur >= t_2g_lim:
                a, b = n_prev, ni; xa = x_prev.copy()
                for _ in range(50):
                    mid = 0.5*(a+b)
                    rm = frg_solve(lambda v: frg_litim_beta(v, d, mid), xa)
                    if rm is not None and rm[0][2]/rm[0][1] < (2.0 - mid*mid)/(mid*(3.0 - 2.0*mid)):
                        a = mid; xa = rm[0]
                    else:
                        b = mid
                nm = 0.5*(a+b)
                xm, etam, num, _, _ = frg_solve(lambda v: frg_litim_beta(v, d, nm), xa)
                n_B2 = (nm, xm, etam, num)
            if n_B1 is None and t_cur >= 1.0/ni:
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
                n_B1 = (nm, xm, etam, num)
                break
            n_prev, x_prev = ni, xn
        nb1, xb1, etab1, nub1 = n_B1
        nb2, xb2, etab2, nub2 = n_B2
        assert nub1 < 2.0/d if d <= 3.0 else True
        print(f"    d={d:.1f} | 1RSB: n_B^FRG={nb1:.10f}, t={1/nb1:.6f}, r*={xb1[0]:+.5f}, g1*={xb1[1]:.5f}, eta={etab1:+.5f}, nu={nub1:.5f}")
        print(f"          | 2grp: n_B^FRG={nb2:.10f}, t={xb2[2]/xb2[1]:.6f}, r*={xb2[0]:+.5f}, g1*={xb2[1]:.5f}, eta={etab2:+.5f}, nu={nub2:.5f}")

    print("\n  Finite-n Litim FRG at d=3 (CCFS bound violated for ALL n in [0, n_B^FRG(3)]):")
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
