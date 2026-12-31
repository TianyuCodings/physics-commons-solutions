#!/usr/bin/env python3
"""
Verification suite for PC-002469:
Gravitational microstates of BTZ black holes in pure AdS_3 Einstein gravity
(conditional Virasoro TQFT Gram-matrix count for Maloney-type higher-genus handle states,
genus-1 Fricke-Virasoro bottleneck, separate boundary-graviton partition convolution,
and rigorous audits of arXiv:2602.02645 and arXiv:2508.02663).

Uses Python 3 standard library, numpy, and scipy ONLY. No network access.
Reproduces every numerical value and verifies every mathematical claim in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy import integrate, optimize, special

t_start = time.time()


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ============================================================================
# SECTION 1: EXACT GENUS-1 FRICKE-VIRASORO BOTTLENECK & BARNES C_0 LARGE-c LIMIT
# ============================================================================
section("SECTION 1: GENUS-1 FRICKE-VIRASORO BOTTLENECK & BARNES C_0 LIMIT")

def phi_barnes(z):
    """Exact integral Phi(z) = int_0^z [(1/2)log(2pi) - log Gamma(y)] dy along straight path [0, z],
    using exact log-integrable splitting near y=0: log Gamma(y) = -log(y) + log Gamma(y + 1)."""
    def integ_real(t):
        return float(np.real(special.loggamma(1.0 + t * z) * z))
    def integ_imag(t):
        return float(np.imag(special.loggamma(1.0 + t * z) * z))
    ir, _ = integrate.quad(integ_real, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    ii, _ = integrate.quad(integ_imag, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    return z * (0.5 * math.log(2.0 * math.pi) + np.log(z) - 1.0) - complex(ir, ii)


def log_C0_semiclassical(p1, p2, p3):
    val = phi_barnes(2.0) - 3.0 * phi_barnes(1.0)
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            for s3 in (-1, 1):
                val += phi_barnes(complex(0.5, s1 * p1 + s2 * p2 + s3 * p3))
    for p in (p1, p2, p3):
        val -= phi_barnes(complex(1.0, 2.0 * p)) + phi_barnes(complex(1.0, -2.0 * p))
    assert abs(val.imag) < 1e-12
    return float(val.real)


def compute_zeta_prime_m1():
    """Compute zeta'(-1) to 14 digits via Euler-Maclaurin on sum_{n=1}^N n log n (N=100)."""
    N = 100
    s = math.fsum(n * math.log(n) for n in range(1, N + 1))
    log_A = s - ((0.5 * N**2 + 0.5 * N + 1.0 / 12.0) * math.log(N) - 0.25 * N**2
                 + 1.0 / (720.0 * N**2) - 1.0 / (5040.0 * N**4))
    return 1.0 / 12.0 - log_A


zp_m1 = compute_zeta_prime_m1()
c0_000_num = log_C0_semiclassical(0.0, 0.0, 0.0)
c0_000_exact = (1.0 / 3.0) * math.log(2.0) + 12.0 * zp_m1
assert abs(c0_000_num - c0_000_exact) < 1e-12
print(f"zeta'(-1)                          = {zp_m1:.15f}")
print(f"lim_{{b->0}} Q^{{-2}} log C_0(0,0,0)  = {c0_000_num:.12f}")
print(f"Exact closed form (1/3)ln2+12z'(-1)= {c0_000_exact:.12f} (diff = {abs(c0_000_num - c0_000_exact):.2e})")


def f_q0_saddle(r, T):
    return ((2*r + 1)*math.log(2*r + 1) + (2*r - 1)*math.log(abs(2*r - 1)) - 4*r*math.log(2*r)) / (2*r) - math.pi * T


T_mod = math.sqrt(3.0) / 2.0
r_star_q0 = optimize.brentq(lambda r: f_q0_saddle(r, T_mod), 0.05, 0.4999)
p0_big = 200.0
p1_big = r_star_q0 * p0_big
dp = 1e-3
dC0_dp1 = (log_C0_semiclassical(p1_big + dp, p1_big + dp, p0_big)
           - log_C0_semiclassical(p1_big - dp, p1_big - dp, p0_big)) / (2.0 * dp)
pred_dC0 = 4.0 * p0_big * ((2*r_star_q0 + 1)*math.log(2*r_star_q0 + 1)
                           + (2*r_star_q0 - 1)*math.log(abs(2*r_star_q0 - 1))
                           - 4*r_star_q0*math.log(2*r_star_q0))
print(f"q=0 Barnes saddle at T=sqrt(3)/2: r_* = {r_star_q0:.10f} (within {abs(r_star_q0 - 1/3)/(1/3)*100:.2f}% of exact 1/3)")
print(f"  Direct d/dp1 log C_0 at p0=200: {dC0_dp1:.6f} vs leading {pred_dC0:.6f} (ratio {dC0_dp1/pred_dC0:.6f})")
assert abs(dC0_dp1 / pred_dC0 - 1.0) < 5e-3


# 1B. Exact all-orders-in-q Genus-1 Fricke-Virasoro Bottleneck Theorem:
def fricke_max_sys(L0):
    upper = max(10.0, 2.0 * (2.0 * math.cosh(0.5 * L0))**(1.0 / 3.0) + 5.0)
    x = optimize.brentq(lambda t: t**3 - 3.0*t**2 - 2.0*math.cosh(0.5*L0) + 2.0,
                        2.0, upper, xtol=1e-14, rtol=1e-14)
    return 2.0 * math.acosh(0.5 * x), x


lsys_0, _ = fricke_max_sys(0.0)
assert abs(lsys_0 - 2.0 * math.acosh(1.5)) < 1e-14

x_crit = optimize.brentq(lambda x: x**3 - 3.0*x**2 - x + 2.0, 2.5, 4.0, xtol=1e-15)
L0_crit = 2.0 * math.acosh(0.5 * x_crit)
rp_crit = L0_crit / (2.0 * math.pi)
lsys_check, _ = fricke_max_sys(L0_crit)
assert abs(lsys_check - L0_crit) < 1e-13

print(f"\nExact Genus-1 Fricke-Virasoro Bottleneck Theorem (unconditional over all tau in T_{{1,1}}):")
print(f"  l_sys^max(0)    = 2*arccosh(3/2) = {lsys_0:.12f}")
print(f"  x_crit          = {x_crit:.12f}  (root of x^3 - 3x^2 - x + 2 = 0)")
print(f"  L0_crit         = {L0_crit:.12f}")
print(f"  (r_+/l)_crit    = {rp_crit:.12f}")
print(f"  {'r+/l':>6s} {'L0':>8s} {'l_sys^max':>12s} {'l_sys/L0':>10s} {'regime':>18s}")
for rp in [0.1, 0.25, rp_crit, 0.5, 1.0, 2.0, 5.0, 10.0]:
    L0 = 2.0 * math.pi * rp
    ls, _ = fricke_max_sys(L0)
    reg = "bottleneck-free" if ls > L0 + 1e-9 else ("CRITICAL" if abs(ls - L0) < 1e-9 else "BOTTLENECKED")
    print(f"  {rp:6.4f} {L0:8.4f} {ls:12.6f} {ls/L0:10.6f} {reg:>18s}")
ls_huge, _ = fricke_max_sys(100.0)
assert abs(ls_huge / 100.0 - 1.0 / 3.0) < 0.02


# 1C. Two-sided genus-1 bridge Sigma_{1,2}(L_0, L_0) exact bottleneck:
def seam_pants(la, lb, lc):
    """Perpendicular seam opposite cuff la, connecting cuffs lb and lc in a hyperbolic pair of pants."""
    val = (math.cosh(0.5*la) + math.cosh(0.5*lb)*math.cosh(0.5*lc)) / (math.sinh(0.5*lb)*math.sinh(0.5*lc))
    return math.acosh(max(1.0, val))


L_dual_inf = 2.0 * math.acosh(3.0)
l_eq_40 = optimize.brentq(lambda l: l - 2.0 * seam_pants(40.0, l, l), 0.1, 40.0)
l_eq2_40 = optimize.brentq(lambda l: l - seam_pants(40.0, l, l), 0.1, 40.0)
d12_half_40 = 2.0 * seam_pants(40.0, 20.0, 20.0)
d12_full_40 = 2.0 * seam_pants(40.0, 40.0, 40.0)
print(f"\nTwo-sided genus-1 bridge Sigma_{{1,2}}(L0, L0) bottleneck at L0 = 40:")
print(f"  Equal cuff & dual (l = L_dual):   l/L0 = {l_eq_40/40:.6f} -> 1/3 (2l/L0 -> 2/3 < 1)")
print(f"  Equal cut & dual (2l = L_dual):  2l/L0 = {2*l_eq2_40/40:.6f} -> 1/2 (< 1)")
print(f"  At 2l = L0 (l = L0/2 = 20):     L_dual = {d12_half_40:.6f} -> 2*arccosh(3) = {L_dual_inf:.6f} = O(1) << L0")
print(f"  At 2l = 2*L0 (l = L0 = 40):     L_dual = {d12_full_40:.6e} (exponentially pinched!)")
assert abs(d12_half_40 - L_dual_inf) < 1e-5
assert d12_full_40 < 1e-3


# ============================================================================
# SECTION 2: HIGHER-GENUS BINARY-TREE GEOMETRY, ELEMENTARY F-MOVE BOUND,
#            UNBOUNDED SEAM DIAGNOSTIC, AND EXPLICIT SL(2,R) FUCHSIAN CHECK
# ============================================================================
section("SECTION 2: BINARY-TREE GEOMETRY, F-MOVE CHECK & SL(2,R) FUCHSIAN CHECK")

delta_split = 0.25
print(f"2A. Binary-tree Sigma_{{g,1}}(L0) (delta = {delta_split}, target leaf cuff l_d <= 1.0 < L0_crit={L0_crit:.4f}):")
print(f"  {'r+/l':>5s} {'L0':>7s} {'d':>3s} {'g=2^d':>6s} {'l_d':>7s} {'leaf_sys':>9s} {'min_cut/L0':>11s} {'leaf_cut/L0':>12s} {'min_dBC':>9s} {'root_dAB':>10s}")
for rp in [0.5, 1.0, 2.0, 5.0]:
    L0 = 2.0 * math.pi * rp
    levels = [L0]
    while levels[-1] > 1.0:
        levels.append(0.5 * levels[-1] + delta_split)
    d = len(levels) - 1
    g = 2**d
    ld = levels[-1]
    ls_leaf, _ = fricke_max_sys(ld)
    for m in range(d):
        assert 2.0 * levels[m + 1] > levels[m] + 1e-12
    assert ls_leaf > ld + 1e-12
    min_cut_ratio = min((2**m) * levels[m] / L0 for m in range(1, d + 1))
    leaf_cut_ratio = (g * ls_leaf) / L0
    min_seam_dBC = min(seam_pants(levels[m], levels[m+1], levels[m+1]) for m in range(d))
    root_seam_dAB = seam_pants(levels[1], levels[0], levels[1])
    assert min_cut_ratio > 1.0
    assert leaf_cut_ratio > 3.5
    assert min_seam_dBC > 1.5
    print(f"  {rp:5.1f} {L0:7.4f} {d:3d} {g:6d} {ld:7.4f} {ls_leaf:9.5f} {min_cut_ratio:11.5f} {leaf_cut_ratio:12.5f} {min_seam_dBC:9.6f} {root_seam_dAB:10.6f}")


# 2B. Elementary F-move (Whitehead dual-channel) exact check in 4-holed sphere (l_m, l_{m+1}, l_{m+2}, l_{m+2}):
def make_pants_sl2(la, lb, lc):
    ea = math.exp(0.5 * la); sa = math.sinh(0.5 * la)
    cb = math.cosh(0.5 * lb); cc = math.cosh(0.5 * lc)
    a = -(cc + cb / ea) / sa
    d = (cc + cb * ea) / sa
    r = math.sqrt(max(0.0, 1.0 - a * d))
    A = np.array([[ea, 0.0], [0.0, 1.0 / ea]])
    B = np.array([[a, -r], [r, d]])
    C = -np.linalg.inv(A @ B)
    return A, B, C


def fmove_min_Lt_exact(lm, delta=0.25):
    """Exact Goldman-Okai minimum dual-channel length L_t^min over all twists tau in R
    for gluing (l_m, l_1, l_1) and (l_1, l_2, l_2) along s = l_1."""
    l1 = 0.5 * lm + delta
    l2 = 0.5 * l1 + delta
    X = math.cosh(0.5 * l1); Sx = math.sinh(0.5 * l1)
    A = math.cosh(0.5 * lm); C = math.cosh(0.5 * l2)
    t1 = (A + X) * C / (X - 1.0)
    t2 = math.sqrt((A**2 + 2.0*X**2*A + 2.0*X**2 - 1.0) * (X**2 + 2.0*C**2*(X + 1.0) - 1.0)) / (Sx**2)
    return 2.0 * math.acosh(t1 + t2), l1, l2


def fmove_min_Lt_sl2_scan(lm, delta=0.25):
    l1 = 0.5 * lm + delta
    l2 = 0.5 * l1 + delta
    _, _, C1 = make_pants_sl2(l1, lm, l1)  # B1 has length lm, C1 has length l1
    _, B2, _ = make_pants_sl2(l1, l2, l2)  # B2 has length l2, C2 has length l2
    J = np.array([[0.0, 1.0], [-1.0, 0.0]])
    best_tr = 1e99
    for tau in np.linspace(-l1 - 2.0, l1 + 2.0, 801):
        T = np.array([[math.exp(0.5 * tau), 0.0], [0.0, math.exp(-0.5 * tau)]])
        U = T @ J
        B2g = U @ B2 @ np.linalg.inv(U)
        best_tr = min(best_tr, abs(np.trace(C1 @ B2g)))
    return 2.0 * math.acosh(0.5 * best_tr)


print(f"\n2B. Elementary F-move dual-channel bound L_t^min + l_2 > L0 + 2*delta (all twists tau):")
print(f"  {'L0':>7s} {'l1':>7s} {'l2':>7s} {'Lt_exact':>9s} {'Lt_SL2':>9s} {'Lt+l2-L0':>10s} {'2*delta':>8s}")
for L0_f in [2.5, 2.0*math.pi, 4.0*math.pi, 10.0*math.pi]:
    Lt_ex, l1_f, l2_f = fmove_min_Lt_exact(L0_f, delta_split)
    Lt_sl2 = fmove_min_Lt_sl2_scan(L0_f, delta_split)
    assert abs(Lt_ex - Lt_sl2) < 1e-3
    assert Lt_ex + l2_f > L0_f + 2.0 * delta_split
    print(f"  {L0_f:7.4f} {l1_f:7.4f} {l2_f:7.4f} {Lt_ex:9.4f} {Lt_sl2:9.4f} {Lt_ex+l2_f-L0_f:+10.6f} {2*delta_split:8.4f}")
Lt_60, l1_60, l2_60 = fmove_min_Lt_exact(60.0, delta_split)
assert Lt_60 + l2_60 > 60.0 + 2.0 * delta_split
print(f"  {60.0:7.4f} {l1_60:7.4f} {l2_60:7.4f} {Lt_60:9.4f} {'(exact)':>9s} {Lt_60+l2_60-60.0:+10.6f} {2*delta_split:8.4f}")


# 2C. Explicit discrete faithful SL(2,R) Fuchsian construction of Sigma_{2,1}(L0=2.50, l1=1.50):
def make_sigma11_sl2(L):
    ls, x = fricke_max_sys(L)
    el = math.exp(0.5 * ls)
    a = x / (el + 1.0)
    d = x * el / (el + 1.0)
    r = math.sqrt(a * d - 1.0)
    X = np.array([[el, 0.0], [0.0, 1.0 / el]])
    Y = np.array([[a, r], [r, d]])
    comm = X @ Y @ np.linalg.inv(X) @ np.linalg.inv(Y)
    return X, Y, comm, ls


def conj_sl2(M_src, M_tgt):
    w1, v1 = np.linalg.eig(M_src)
    w2, v2 = np.linalg.eig(M_tgt)
    i1 = np.argsort(-np.abs(w1)); i2 = np.argsort(-np.abs(w2))
    V1 = np.real(v1[:, i1]); V2 = np.real(v2[:, i2])
    if np.linalg.det(V1) * np.linalg.det(V2) < 0:
        V2[:, 0] = -V2[:, 0]
    S = V2 @ np.linalg.inv(V1)
    S /= math.sqrt(abs(np.linalg.det(S)))
    return S


L0_ex, l1_ex = 2.50, 1.50
A0, B0, C0 = make_pants_sl2(L0_ex, l1_ex, l1_ex)
X_leaf, Y_leaf, comm_leaf, ls_leaf_ex = make_sigma11_sl2(l1_ex)
Xm, Ym, cm = Y_leaf, X_leaf, np.linalg.inv(comm_leaf)
S1 = conj_sl2(cm, -B0)
S2 = conj_sl2(cm, -C0)
a1, b1 = S1 @ Xm @ np.linalg.inv(S1), S1 @ Ym @ np.linalg.inv(S1)
a2, b2 = S2 @ Xm @ np.linalg.inv(S2), S2 @ Ym @ np.linalg.inv(S2)

c1 = a1 @ b1 @ np.linalg.inv(a1) @ np.linalg.inv(b1)
c2 = a2 @ b2 @ np.linalg.inv(a2) @ np.linalg.inv(b2)
bdy_mat = c1 @ c2
bdy_err = abs(abs(np.trace(bdy_mat)) - 2.0 * math.cosh(0.5 * L0_ex))
assert bdy_err < 1e-9

gens = {"a1": a1, "b1": b1, "A1": np.linalg.inv(a1), "B1": np.linalg.inv(b1),
        "a2": a2, "b2": b2, "A2": np.linalg.inv(a2), "B2": np.linalg.inv(b2)}
inv_m = {"a1": "A1", "A1": "a1", "b1": "B1", "B1": "b1",
         "a2": "A2", "A2": "a2", "b2": "B2", "B2": "b2"}
min_nonsep, min_cross = 1e9, 1e9
n_words_checked = 0
frontier = [([], np.eye(2))]
for depth in range(1, 6):
    nxt = []
    for toks, M in frontier:
        for nm, G in gens.items():
            if toks and inv_m[toks[-1]] == nm:
                continue
            t2 = toks + [nm]
            M2 = M @ G
            if len(t2) == 1 or inv_m[t2[0]] != t2[-1]:
                n_words_checked += 1
                tr = abs(np.trace(M2))
                assert tr > 2.0 + 1e-10, f"Non-hyperbolic word {t2}!"
                Lw = 2.0 * math.acosh(0.5 * tr)
                h1 = any("1" in tok for tok in t2)
                h2 = any("2" in tok for tok in t2)
                if h1 and h2:
                    min_cross = min(min_cross, Lw)
                elif abs(Lw - l1_ex) > 1e-6:
                    min_nonsep = min(min_nonsep, Lw)
            nxt.append((t2, M2))
    frontier = nxt

assert abs(min_nonsep - ls_leaf_ex) < 1e-9
assert 2.0 * l1_ex > L0_ex and 2.0 * min_nonsep > L0_ex and min_cross > L0_ex
print(f"\n2C. Explicit SL(2,R) discrete Fuchsian Sigma_{{2,1}}(L0={L0_ex:.2f}, l1={l1_ex:.2f}):")
print(f"  Boundary trace error |[a1,b1][a2,b2]| vs 2cosh(L0/2): {bdy_err:.2e}")
print(f"  Cyclically reduced words checked (len <= 5):          {n_words_checked} (0 elliptic elements)")
print(f"  Separating cuff cut (l1 + l2):                        {2*l1_ex:.6f} > L0 = {L0_ex:.2f}")
print(f"  Shortest handle geodesic l_sys(l1):                   {min_nonsep:.6f} (cut 2*l_sys = {2*min_nonsep:.6f} > L0)")
print(f"  Shortest cyclically-reduced cross-leaf geodesic:      {min_cross:.6f} (>> L0 = {L0_ex:.2f})")


# ============================================================================
# SECTION 3: VTQFT VIRASORO-PRIMARY DENSITY (FROM WORMHOLE OVERLAPS) VS
#            SEPARATE PARTITION-NUMBER CONVOLUTION (FULL S_BH & LOG TERMS)
# ============================================================================
section("SECTION 3: PRIMARY-ONLY WORMHOLE DENSITY VS SEPARATE PARTITION CONVOLUTION")

def partition_table_exact(Nmax):
    """Exact unrestricted integer partition numbers p(0..Nmax) via sequential DP."""
    p = [0] * (Nmax + 1)
    p[0] = 1
    for k in range(1, Nmax + 1):
        for n in range(k, Nmax + 1):
            p[n] += p[n - k]
    return p


ptab = partition_table_exact(1000)
assert ptab[:11] == [1, 1, 2, 3, 5, 7, 11, 15, 22, 30, 42]
assert ptab[16] == 231 and ptab[100] == 190569292
print(f"Exact integer partitions verified: p(0..10)={ptab[:11]}, p(16)={ptab[16]}, p(100)={ptab[100]}")


def log_rho0(P, b):
    x1 = 2.0 * math.pi * b * P
    x2 = 2.0 * math.pi * P / b
    l1 = x1 + math.log(0.5 * (1.0 - math.exp(-2.0 * x1))) if x1 > 1e-4 else math.log(math.sinh(x1))
    l2 = x2 + math.log(0.5 * (1.0 - math.exp(-2.0 * x2))) if x2 > 1e-4 else math.log(math.sinh(x2))
    return math.log(4.0 * math.sqrt(2.0)) + l1 + l2


def log_rho_chiral_prim(h0, c):
    Q = math.sqrt((c - 1.0) / 6.0)
    b = 0.5 * (Q - math.sqrt(Q**2 - 4.0))
    P = math.sqrt(h0)
    return log_rho0(P, b) - math.log(2.0 * P)


def log_rho_chiral_full(h0, c):
    """Separate algebraic convolution with exact integer partition numbers p(N)."""
    N_all = int(math.floor(h0 - 1e-9))
    N_hi = min(N_all, len(ptab) - 1)
    terms = [math.log(ptab[N]) + log_rho_chiral_prim(h0 - N, c) for N in range(N_hi + 1)]
    m = max(terms)
    if N_hi < N_all:
        assert terms[-1] - m < -30.0
    return m + math.log(sum(math.exp(t - m) for t in terms))


# 3A. Non-rotating J=0 macroscopic BTZ:
#   Wormhole overlaps alone give ONLY rho_J^prim(E) = rho_0(P)^2 / (8 P^2):
#     log rho_0^prim(E) = sqrt((c-1)/c)*S_BH - log(c) - 2*log(r+/l) + log(6) + pi/(6*r+/l) + ...
#   Separate convolution with p(N)p(Nbar) gives full Cardy/BTZ density rho_J^full(E):
#     log rho_0^full(E) = S_BH - log(c) - 3*log(r+/l) + log(6) - 3/(2*S_BH) + ...
print("3A. Full 2-chiral J=0 BTZ: Wormhole primary-only vs Separate partition convolution:")
print(f"  {'c':>5s} {'r+/l':>5s} {'S_BH':>9s} {'S_BH-S_p':>9s} {'lp-S_p':>9s} {'prim_err':>10s} {'lf-S_BH':>9s} {'Cardy_log':>10s} {'full_err':>10s} {'-3/(2S)':>10s}")
for c_val in [25.0, 50.0, 100.0, 200.0]:
    for rp in [2.0, 4.0, 10.0, 20.0]:
        h_BTZ = (c_val / 24.0) * rp**2
        h0 = h_BTZ + 1.0 / 24.0
        S_BH = (math.pi * c_val / 3.0) * rp
        S_prim = math.sqrt((c_val - 1.0) / c_val) * S_BH
        log_prim = 2.0 * log_rho_chiral_prim(h0, c_val) - math.log(2.0)
        prim_asymp = S_prim - math.log(c_val) - 2.0*math.log(rp) + math.log(6.0) + math.pi/(6.0*rp)
        log_full = 2.0 * log_rho_chiral_full(h0, c_val) - math.log(2.0)
        cardy_log = -math.log(c_val) - 3.0*math.log(rp) + math.log(6.0)
        full_asymp = S_BH + cardy_log
        bessel_corr = -1.5 / S_BH
        assert log_full > log_prim
        assert abs(log_prim - prim_asymp) < 0.02
        assert abs((log_full - full_asymp) - bessel_corr) < 5.0 / (S_BH**2) + 1e-4
        print(f"  {c_val:5.0f} {rp:5.1f} {S_BH:9.3f} {S_BH-S_prim:9.4f} {log_prim-S_prim:+9.5f} {log_prim-prim_asymp:+10.6f} "
              f"{log_full-S_BH:+9.5f} {cardy_log:+10.5f} {log_full-full_asymp:+10.6f} {bessel_corr:+10.6f}")

# 3B. Exact modular S-transform identity:
c_lap = 50.0
Q_lap = math.sqrt((c_lap - 1.0) / 6.0)
b_lap = 0.5 * (Q_lap - math.sqrt(Q_lap**2 - 4.0))
beta_lap = 1.5
I_lap, _ = integrate.quad(lambda P: math.exp(log_rho0(P, b_lap) - beta_lap * P**2), 0.0, 20.0, epsabs=1e-12, epsrel=1e-12)
t_lap = beta_lap / (2.0 * math.pi)
exact_lap = (1.0 / math.sqrt(t_lap)) * math.exp(math.pi * Q_lap**2 / (2.0 * t_lap)) * (1.0 - math.exp(-2.0 * math.pi / t_lap))
rel_lap = abs(I_lap - exact_lap) / exact_lap
assert rel_lap < 1e-12
print(f"\n3B. Exact modular S-transform int_0^inf dP rho_0(P) e^{{-beta P^2}} (c=50, beta=1.5): rel_err = {rel_lap:.2e}")

# 3C. Rotating near-extremal BTZ primary density vs Maxfield-Turiaci (2006.11317 Eq. 2.29):
c_ne = 100.0
Q_ne = math.sqrt((c_ne - 1.0) / 6.0)
b_ne = 0.5 * (Q_ne - math.sqrt(Q_ne**2 - 4.0))
J_ne = 5000.0
print(f"\n3C. Rotating near-extremal BTZ (c={c_ne:.0f}, J={J_ne:.0f}): exact VTQFT rho_J^prim vs 2006.11317 Eq. (2.29):")
for dE in [1e-4, 1e-3, 1e-2]:
    Pp = math.sqrt(J_ne + 0.5 * dE)
    Pm = math.sqrt(0.5 * dE)
    log_ex = log_rho0(Pp, b_ne) + log_rho0(Pm, b_ne) - math.log(8.0 * Pp * Pm)
    x2 = 2.0 * math.pi * Pm / b_ne
    ls2 = x2 + math.log(0.5 * (1.0 - math.exp(-2.0 * x2))) if x2 > 1e-4 else math.log(math.sinh(x2))
    log_mt = math.log(2.0 * math.pi * b_ne / math.sqrt(J_ne)) + 2.0 * math.pi * Q_ne * math.sqrt(J_ne) + ls2
    diff = abs(log_ex - log_mt)
    assert diff < 5e-3
    print(f"  dE={dE:7.1e}: log_exact={log_ex:.8f}, log_MT={log_mt:.8f}, |diff|={diff:.3e}")
# Check left-moving descendant convolution shift at near-extremality (right-moving N_- = 0 since dE/2 < 1):
S0_prim = 2.0 * math.pi * Q_ne * math.sqrt(J_ne)
S0_full = 2.0 * math.pi * math.sqrt(c_ne / 6.0) * math.sqrt(J_ne)
lf_ne_L = log_rho_chiral_full(J_ne + 0.5e-4, c_ne)
lp_ne_L = log_rho_chiral_prim(J_ne + 0.5e-4, c_ne)
print(f"  Left-moving shift at J={J_ne:.0f}: S0_prim={S0_prim:.4f}, S0_full={S0_full:.4f} (diff={S0_full-S0_prim:.4f}); "
      f"exact conv - prim = {lf_ne_L - lp_ne_L:.4f}")
assert lf_ne_L > lp_ne_L


# ============================================================================
# SECTION 4: RANDOM-OPE TOY MODEL & CORRELATED SILVERSTEIN-BAI RESOLVENT
#            (UNDER THE PLANAR CYCLIC-WORMHOLE DOMINANCE ASSUMPTION)
# ============================================================================
section("SECTION 4: RANDOM-OPE GRAM MATRIX & SILVERSTEIN-BAI RESOLVENT THEOREM")

rng = np.random.default_rng(202602469)


def simulate_ope_gram(D, N_h, Omegas, n_trials=25):
    out = []
    for Om in Omegas:
        ranks, off2s = [], []
        tm = np.zeros(4)
        for _ in range(n_trials):
            C = (rng.standard_normal((N_h, D)) + 1j * rng.standard_normal((N_h, D))) / math.sqrt(2.0)
            Phi = (rng.standard_normal((Om, N_h)) + 1j * rng.standard_normal((Om, N_h))) / math.sqrt(2.0 * N_h)
            Psi = (Phi @ C) / math.sqrt(D)
            G_raw = Psi @ Psi.conj().T
            norms = np.sqrt(np.real(np.diag(G_raw)))
            G = G_raw / np.outer(norms, norms)
            ev = np.linalg.eigvalsh(G)
            ranks.append(int(np.sum(ev > 1e-10)))
            mask = ~np.eye(Om, dtype=bool)
            off2s.append(float(np.mean(np.abs(G[mask])**2)))
            for k in range(1, 5):
                tm[k - 1] += float(np.sum(ev**k)) / Om
        tm /= n_trials
        out.append((Om, min(ranks), max(ranks), float(np.mean(off2s)), tm))
    return out


D_alpha = 50
Omegas = [15, 30, 50, 75, 100]
print(f"4A. Bottleneck-free random-OPE model (D_alpha^prim={D_alpha}, N_handle=1500 >> D_alpha):")
for Om, rmin, rmax, off2, tm in simulate_ope_gram(D_alpha, 1500, Omegas):
    g_rat = Om / D_alpha
    m2, m3 = 1 + g_rat, 1 + 3*g_rat + g_rat**2
    assert rmin == min(Om, D_alpha) and rmax == min(Om, D_alpha)
    print(f"  Om={Om:3d}: rank={rmin:2d} (exact min={min(Om,D_alpha):2d}) | <|G_ij|^2>={off2:.5f} (1/D+1/N_h={1/D_alpha+1/1500:.5f}) | "
          f"m2={tm[1]:.4f}({m2:.4f}), m3={tm[2]:.4f}({m3:.4f})")

print(f"\n4B. Genus-1 Fricke-bottlenecked model (D_alpha^prim={D_alpha}, N_handle=17 ~ D_alpha/3 < D_alpha):")
for Om, rmin, rmax, off2, _ in simulate_ope_gram(D_alpha, 17, Omegas):
    assert rmin == min(Om, 17) and rmax == min(Om, 17)
    print(f"  Om={Om:3d}: rank={rmin:2d} (CAPPED at min(Om,17)={min(Om,17):2d} << D_alpha={D_alpha}!) | "
          f"<|G_ij|^2>={off2:.5f} (1/D+1/N_h={1/D_alpha+1/17:.5f})")

print(f"\n4C. Genus-1 odd-spin J parity obstruction & asymmetric genus-2 OPE-tensor check:")
N_h_par, D_par = 40, 20
rng_par = np.random.default_rng(2026024691)
T_raw = (rng_par.standard_normal((N_h_par, N_h_par, D_par)) + 1j * rng_par.standard_normal((N_h_par, N_h_par, D_par))) / math.sqrt(2.0)
C_even = (T_raw + np.swapaxes(T_raw, 0, 1)) / math.sqrt(2.0)
C_odd = (T_raw - np.swapaxes(T_raw, 0, 1)) / math.sqrt(2.0)
assert np.max(np.abs(C_even - np.swapaxes(C_even, 0, 1))) < 1e-14
assert np.max(np.abs(C_odd + np.swapaxes(C_odd, 0, 1))) < 1e-14
for Om in [15, 30]:
    Phi_L = (rng_par.standard_normal((Om, N_h_par)) + 1j * rng_par.standard_normal((Om, N_h_par))) / math.sqrt(2.0 * N_h_par)
    Phi_R = (rng_par.standard_normal((Om, N_h_par)) + 1j * rng_par.standard_normal((Om, N_h_par))) / math.sqrt(2.0 * N_h_par)
    diag_even = np.diagonal(C_even, axis1=0, axis2=1).T
    diag_odd = np.diagonal(C_odd, axis1=0, axis2=1).T
    Psi_g1_even = (Phi_L @ diag_even) / math.sqrt(D_par)
    Psi_g1_odd = (Phi_L @ diag_odd) / math.sqrt(D_par)
    r_g1_even = int(np.sum(np.linalg.eigvalsh(Psi_g1_even @ Psi_g1_even.conj().T) > 1e-10))
    r_g1_odd = int(np.sum(np.linalg.eigvalsh(Psi_g1_odd @ Psi_g1_odd.conj().T) > 1e-10))
    Psi_g2_odd = np.einsum("ia,ib,abp->ip", Phi_L, Phi_R, C_odd) / math.sqrt(D_par)
    r_g2_odd = int(np.sum(np.linalg.eigvalsh(Psi_g2_odd @ Psi_g2_odd.conj().T) > 1e-10))
    assert r_g1_even == min(Om, D_par)
    assert r_g1_odd == 0 and np.max(np.abs(Psi_g1_odd)) < 1e-14
    assert r_g2_odd == min(Om, D_par)
    print(f"  Om={Om:2d} (D={D_par}): g=1 even-J rank={r_g1_even:2d}, g=1 odd-J rank={r_g1_odd:2d} (||Psi||={np.max(np.abs(Psi_g1_odd)):.1e}), asymmetric g=2 odd-J rank={r_g2_odd:2d}")

print(f"\n4D. Correlated Silverstein-Bai Resolvent Theorem (non-diagonal K_ij = exp(-0.35|i-j|), D_prim=120):")
def solve_sb_w(z, kappas, D):
    v = 1.0 / (-z + 1.0)
    if v.imag <= 0:
        v = complex(v.real, abs(v.imag) + 1.0)
    for _ in range(500):
        denom = 1.0 + v * kappas
        v_new = 1.0 / (-z + np.sum(kappas / denom) / D)
        v_next = 0.5 * v + 0.5 * v_new
        if abs(v_next - v) < 1e-13 * (1.0 + abs(v)):
            v = v_next
            break
        v = v_next
    for _ in range(30):
        denom = 1.0 + v * kappas
        g = 1.0 / v + z - np.sum(kappas / denom) / D
        dg = -1.0 / (v * v) + np.sum((kappas * kappas) / (denom * denom)) / D
        step = g / dg
        v -= step
        if abs(step) < 1e-14 * (1.0 + abs(v)):
            break
    return -z * v


D_sb = 120
eta = 0.35
for Om in [80, 120, 200]:
    idx = np.arange(Om)
    K = np.exp(-eta * np.abs(idx[:, None] - idx[None, :]))
    kappas, U_K = np.linalg.eigh(K)
    K_half = U_K @ np.diag(np.sqrt(kappas)) @ U_K.T
    if Om > D_sb:
        u0 = optimize.brentq(lambda u: np.sum(kappas / (u + kappas)) / D_sb - 1.0, 1e-9, 1e6)
        ker_an = float(np.sum(u0 / (u0 + kappas)))
    else:
        ker_an = 0.0
    z_sm = 1e-14j
    w_sm = solve_sb_w(z_sm, kappas, D_sb)
    ker_lim = float(np.real(z_sm * np.sum(1.0 / (z_sm - w_sm * kappas))))

    z_test = 2.0 + 0.5j
    w_test = solve_sb_w(z_test, kappas, D_sb)
    m_sb = complex(np.mean(1.0 / (z_test - w_test * kappas)))

    n_ens = 40
    m_emp = 0.0j
    emp_ranks = []
    for _ in range(n_ens):
        X = (rng.standard_normal((D_sb, Om)) + 1j * rng.standard_normal((D_sb, Om))) / math.sqrt(2.0 * D_sb)
        Psi = K_half @ X.T
        ev = np.linalg.eigvalsh(Psi @ Psi.conj().T)
        emp_ranks.append(int(np.sum(ev > 1e-10)))
        m_emp += complex(np.mean(1.0 / (z_test - ev)))
    m_emp /= n_ens
    assert min(emp_ranks) == min(Om, D_sb) and max(emp_ranks) == min(Om, D_sb)
    assert abs(ker_an - max(0, Om - D_sb)) < 1e-11
    assert abs(ker_lim - max(0, Om - D_sb)) < (1e-3 if Om == D_sb else 1e-7)
    assert abs(m_sb - m_emp) < 3e-3
    print(f"  Om={Om:3d}, cond(K)={kappas[-1]/kappas[0]:5.2f}: rank={emp_ranks[0]:3d} (min={min(Om,D_sb):3d}), "
          f"dim_ker={ker_an:5.2f} (lim={ker_lim:8.5f}), |m_SB - m_emp|={abs(m_sb - m_emp):.2e}")


# ============================================================================
# SECTION 5: RIGOROUS AUDIT OF 2602.02645 (Balasubramanian et al., Feb 2026)
# ============================================================================
section("SECTION 5: RIGOROUS AUDIT OF 2602.02645 (FOUR CONCRETE MATHEMATICAL ERRORS)")

beta = 2.0
E0 = 5.0

nq_l = 40
uq_l, wq_l = special.roots_genlaguerre(nq_l, 0.5)
wq_l /= math.gamma(1.5)
Eq_l = E0 + uq_l / beta
N_lanc = 6
P_orth = np.zeros((N_lanc + 1, nq_l))
P_orth[0, :] = 1.0
a_true, b_true = np.zeros(N_lanc), np.zeros(N_lanc)
for n in range(N_lanc):
    v = Eq_l * P_orth[n, :]
    a_true[n] = float(np.sum(wq_l * P_orth[n, :] * v))
    v = v - a_true[n] * P_orth[n, :] - (b_true[n - 1] * P_orth[n - 1, :] if n > 0 else 0.0)
    b_true[n] = math.sqrt(float(np.sum(wq_l * v * v)))
    P_orth[n + 1, :] = v / b_true[n]

for n in range(N_lanc):
    assert abs(a_true[n] - ((4*n + 3) / (2*beta) + E0)) < 1e-12
    if n < N_lanc - 1:
        assert abs(b_true[n] - math.sqrt((n + 1) * (2*(n + 1) + 1) / 2.0) / beta) < 1e-12
print(f"[Error 1a] Exact Lanczos a_n (beta={beta}, E0={E0}): a_0={a_true[0]:+.4f}, a_1={a_true[1]:+.4f}, a_2={a_true[2]:+.4f} "
      f"(exact opposite sign to Eq.16: -{a_true[0]:.4f}, -{a_true[1]:.4f}, -{a_true[2]:.4f})")


def h_paper(n, E, b_val, e0_val):
    pref = math.sqrt(math.gamma(1.5) * math.factorial(n) / math.gamma(n + 1.5))
    return pref * special.eval_genlaguerre(n, 0.5, -b_val * (E + e0_val))


def h_true(n, E, b_val, e0_val):
    pref = ((-1)**n) * math.sqrt(math.gamma(1.5) * math.factorial(n) / math.gamma(n + 1.5))
    return pref * special.eval_genlaguerre(n, 0.5, +b_val * (E - e0_val))


def poly_gram(h_fn, b_val, e0_val, N=4):
    M = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            M[i, j], _ = integrate.quad(
                lambda u: (u**0.5 * math.exp(-u) / math.gamma(1.5))
                          * h_fn(i, e0_val + u / b_val, b_val, e0_val)
                          * h_fn(j, e0_val + u / b_val, b_val, e0_val),
                0.0, np.inf, epsabs=1e-12, epsrel=1e-12
            )
    return M


M_tr = poly_gram(h_true, beta, E0)
M_pa = poly_gram(h_paper, beta, E0)
M_pa0 = poly_gram(h_paper, beta, 0.0)
assert np.max(np.abs(M_tr - np.eye(4))) < 1e-13
assert abs(M_pa0[0, 1] - math.sqrt(6.0)) < 1e-12 and abs(M_pa0[1, 1] - 7.0) < 1e-12
print(f"[Error 1b] Orthonormality: corrected max|M-I| = {np.max(np.abs(M_tr - np.eye(4))):.2e}; "
      f"Eq.(18) at (beta=2,E0=5): M_01={M_pa[0,1]:.6f}, M_11={M_pa[1,1]:.6f}; "
      f"Eq.(18) at E0=0: M_01={M_pa0[0,1]:.6f} (sqrt(6)), M_11={M_pa0[1,1]:.6f} (7)")


def F_HH_exact(s, u, v):
    t = math.exp(-s)
    sq_t = math.sqrt(t); sq_uv = math.sqrt(u * v)
    w = 2.0 * sq_uv * sq_t / (1.0 - t)
    exp_plus = 2.0 * sq_uv * sq_t / (1.0 + sq_t) - t * (math.sqrt(u) - math.sqrt(v))**2 / (1.0 - t)
    return (1.0 / (4.0 * math.sqrt(1.0 - t) * sq_uv * sq_t)) * math.exp(exp_plus) * (1.0 - math.exp(-2.0 * w))


u0, v0, s0 = 2.5, 3.2, 0.1
f_sum = sum(
    (math.exp(-s0)**n)
    * math.exp(math.lgamma(1.5) + math.lgamma(n + 1) - math.lgamma(n + 1.5))
    * special.eval_genlaguerre(n, 0.5, u0) * special.eval_genlaguerre(n, 0.5, v0)
    for n in range(400)
)
f_cl = F_HH_exact(s0, u0, v0)
assert abs(f_sum - f_cl) < 1e-12
A_s001 = -(F_HH_exact(0.001 + 1e-8, u0, v0) - F_HH_exact(0.001 - 1e-8, u0, v0)) / (2e-8)
assert abs(A_s001) < 1e-12
print(f"[Error 2/3a] Hille-Hardy sum vs closed form diff = {abs(f_sum - f_cl):.2e}; "
      f"off-diagonal A_true^(s=0.001)(2.5, 3.2) = {A_s001:+.3e} -> 0 (NO 1/omega^2 double pole!)")

rho_scale = 0.2
I_exact_const = -(5.0 * math.pi**2 / (2.0 * beta**3)) * (rho_scale**2)
nq = 140
uq, wq = special.roots_genlaguerre(nq, 0.5)
wq /= math.gamma(1.5)
N_sum = 100
H_mat = np.zeros((N_sum, nq))
H_mat[0, :] = 1.0
for n in range(N_sum - 1):
    an = 2*n + 1.5
    bn = math.sqrt(n*(2*n + 1) / 2.0) if n > 0 else 0.0
    bnp1 = math.sqrt((n + 1)*(2*n + 3) / 2.0)
    H_mat[n + 1, :] = ((uq - an)*H_mat[n, :] - (bn*H_mat[n - 1, :] if n > 0 else 0.0)) / bnp1
U, V = uq[:, None], uq[None, :]
one_minus_sine = 1.0 - np.sinc(rho_scale * np.sqrt(0.5*(U + V) / beta) * (U - V) / beta)**2
print(f"[Error 3b] Exact Sturm-Liouville kernel pairing (exact t-independent const = {I_exact_const:.10f}):")
for t_val in [0.0, 0.5, 1.0, 2.0]:
    psi_t = (H_mat * wq[None, :]) @ np.exp(-1j * uq * t_val / beta)
    CS_fact = float(np.sum(np.arange(N_sum) * np.abs(psi_t)**2))
    K_mat = (np.exp(-1j*(U - V)*t_val / beta) * one_minus_sine) * np.outer(wq, wq)
    CS_smooth = float(np.sum(np.arange(N_sum) * np.real(np.sum((H_mat @ K_mat) * H_mat, axis=1))))
    assert abs(CS_fact - 1.5*(t_val / beta)**2) < 1e-9
    assert abs(CS_smooth - I_exact_const) < 1e-5
    print(f"  t={t_val:3.1f}: C_S^fact={CS_fact:8.6f} (3t^2/2beta^2={1.5*(t_val/beta)**2:8.6f}) | "
          f"C_S^GUE_smooth={CS_smooth:+.10f} (diff={abs(CS_smooth - I_exact_const):.2e})")


def exp_gamma_m32(x):
    return (2.0/3.0)*(x**(-1.5)) - (4.0/3.0)*(x**(-0.5)) + (4.0/3.0)*math.sqrt(math.pi)*special.erfcx(math.sqrt(x))


C0_small = (math.pi**3 / 12.0) * (2.0**(-1.5))
C0_1000 = (math.pi**3 / 8.0) * ((2000.0)**1.5) * exp_gamma_m32(4000.0)
C0_1000_asymp = math.pi**3 / (64.0 * math.sqrt(2.0) * 1000.0)
assert abs(C0_1000 - C0_1000_asymp) / C0_1000_asymp < 1e-3
print(f"[Error 4a] Eq.(25) at beta=1: Eq.(A.40) small-(beta*E0)={C0_small:.8f}; "
      f"actual near-extremal beta*E0=1000: Eq.(25)={C0_1000:.6e} (ratio={C0_1000/C0_small:.4e}, 1/|J| asymp={C0_1000_asymp:.6e})")

for alpha in [0.45, 0.75]:
    val, _ = integrate.quad(
        lambda w: 2.0 * (1.0 - (math.sin(alpha*w)/(alpha*w))**2) / (w*w) if w > 1e-7 else 2.0*(alpha**2)/3.0,
        0.0, 200.0, weight='cos', wvar=1.0, limit=400
    )
    X = 1.0 / (2.0 * alpha)
    exact_J = (2.0 * math.pi / 3.0) * alpha * ((1.0 - X)**3) if alpha > 0.5 else 0.0
    assert abs(val - exact_J) < 1e-4
print(f"[Error 4b] Eq.(A.37) Fourier integral vanishes for alpha <= 1/2 (2*pi*hat_rho <= hat_t, X >= 1), "
      f"confirming factor-of-2 mismatch in Eq.(A.37) pi*hat_rho(E_*) = hat_t.")


def krylov_gue(D, beta_g, shift=0.0, H_fixed=None):
    if H_fixed is None:
        A = rng.standard_normal((D, D)) + 1j * rng.standard_normal((D, D))
        H = (A + A.conj().T) / (2.0 * math.sqrt(2.0 * D))
    else:
        H = H_fixed.copy()
    H = H + shift * np.eye(D)
    ev, _ = np.linalg.eigh(H)
    w = np.exp(-0.5 * beta_g * (ev - np.min(ev)))
    phi0 = w / np.linalg.norm(w)
    K = np.zeros((D, D))
    K[0, :] = phi0
    for n in range(D - 1):
        v = ev * K[n, :]
        for _ in range(2):
            v -= (K[:n+1, :] @ v) @ K[:n+1, :]
        bn = np.linalg.norm(v)
        if bn < 1e-13:
            break
        K[n + 1, :] = v / bn
    return float(np.sum(np.arange(D) * ((K**2) @ (phi0**2)))), H


c0_gue, H_gue = krylov_gue(40, 0.5, 0.0)
max_sh_diff = max(abs(krylov_gue(40, 0.5, sh, H_gue)[0] - c0_gue) for sh in [10.0, 100.0, -50.0])
assert max_sh_diff < 1e-11
c_b0_vals = [float(np.mean([krylov_gue(D_v, 0.0)[0] for _ in range(15)])) for D_v in [20, 40, 80]]
for D_v, cv in zip([20, 40, 80], c_b0_vals):
    assert abs(cv - 0.5*(D_v - 1)) < 1e-9
print(f"[Error 4c] Discrete GUE (D=40): exact H -> H + E0*I invariance max|dC_inf| = {max_sh_diff:.2e}; "
      f"beta=0 saturation for D=(20,40,80): {c_b0_vals} = (D-1)/2.")


# ============================================================================
# SECTION 6: RIGOROUS AUDIT OF 2508.02663 (Dutta, Menon, Srivastav, Aug 2025)
# ============================================================================
section("SECTION 6: RIGOROUS AUDIT OF 2508.02663 (CHERN-SIMONS QUANTIZATION AUDIT)")

print(f"  {'c':>6s} {'S_BH':>10s} {'|R+|(h=1)':>10s} {'|R+|(Eq5.4)':>12s} {'S(h=1)':>10s} {'S(h=1)/S_BH':>12s} {'1/sqrt(c)':>10s}")
for c_val in [24.0, 100.0, 1000.0, 10000.0]:
    rp, rm = 2.0, 1.0
    Ml = (c_val / 12.0) * (rp**2 + rm**2)
    J_val = (c_val / 6.0) * rp * rm
    S_BH = (math.pi * c_val / 3.0) * rp
    Rp_h1, Rm_h1 = 0.5*(Ml + J_val), 0.5*(Ml - J_val)
    Rp_eq, Rm_eq = c_val * Rp_h1, c_val * Rm_h1
    S_h1 = 2*math.pi*(math.sqrt(Rp_h1 / 6.0) + math.sqrt(Rm_h1 / 6.0))
    S_eq = 2*math.pi*(math.sqrt(Rp_eq / 6.0) + math.sqrt(Rm_eq / 6.0))
    assert abs(S_eq - S_BH) < 1e-11
    assert abs(S_h1 / S_BH - 1.0 / math.sqrt(c_val)) < 1e-12
    print(f"  {c_val:6.0f} {S_BH:10.4f} {Rp_h1:10.2f} {Rp_eq:12.1f} {S_h1:10.4f} {S_h1/S_BH:12.6f} {1/math.sqrt(c_val):10.6f}")

d_h1 = ptab[9] * ptab[1]
d_eq = ptab[216] * ptab[24]
assert d_h1 == 30
print(f"Exact Young-diagram count (c=24, M*l=10, J=8, S_BH={16*math.pi:.4f}):")
print(f"  Standard hbar=1 (|R+|=9, |R-|=1):    d = {d_h1}, ln(d) = {math.log(d_h1):.4f} (HR: {16*math.pi/math.sqrt(24):.4f})")
print(f"  Ad-hoc Eq.(5.4) (|R+|=216, |R-|=24): d = {d_eq:.4e}, ln(d) = {math.log(d_eq):.4f} (HR: {16*math.pi:.4f})")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s!")
print("=" * 78)
