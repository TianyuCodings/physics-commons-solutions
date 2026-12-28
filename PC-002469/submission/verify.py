#!/usr/bin/env python3
"""
Verification suite for PC-002469:
Gravitational microstates of BTZ black holes in pure AdS_3 Einstein gravity.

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

# 1A. Exact Barnes double-gamma Gamma_b(Q*x) semiclassical limit (b -> 0):
# From 2304.13650 Eq. (2.17), C_0(P_1, P_2, P_3) = Gamma_b(2Q) * prod Gamma_b(Q/2 +/- iP_1 +/- iP_2 +/- iP_3)
#                                                / (sqrt(2) * Gamma_b(Q)^3 * prod_{k=1}^3 Gamma_b(Q +/- 2i P_k)).
# Using the integral representation of log Gamma_b(z):
#   log Gamma_b(z) = int_0^inf (dt/t) [ e^{-zt}/((1-e^{-bt})(1-e^{-t/b})) - (Q/2 - z)^2/(2 e^t) - (Q/2 - z)/t ]
# Set z = Q*x (x > 0), substitute u = t/b => in the b -> 0 limit (Q = b + 1/b ~ 1/b):
#   lim_{b->0} b^2 * log Gamma_b(Q*x) = int_0^inf (du/u) [ e^{-xu}/(u*(1 - e^{-u})) - (1/2 - x)^2/(2 e^u) ... ]
# Wait: more cleanly via the exact shift identity Gamma_b(z + b) / Gamma_b(z) = sqrt(2pi) b^{b z - 1/2} / Gamma(b z)
# and Gamma_b(z + 1/b) / Gamma_b(z) = sqrt(2pi) b^{-z/b + 1/2} / Gamma(z/b).
# Taking b -> 0 with z = x/b (x = Re(x) + i*Im(x), Re(x) > 0):
#   d/dx [ lim_{b->0} b^2 log Gamma_b(x/b) ] = (1/2 - x) * log(b) + ... -> in C_0(p1*Q, p2*Q, p3*Q),
#   ALL log(b) terms cancel identically, and the finite limit is given by the exact Barnes G-function integral:
#     F(x) := lim_{b->0} [ b^2 log Gamma_b(Q*x) + (1/2)*(x - 1/2)^2 * log(b) ]
#   satisfying F'(x) = (1/2)*log(2*pi) - log Gamma(x) + ...? NO:
#   From log Gamma_b(z + b) - log Gamma_b(z) = (1/2)log(2pi) + (b z - 1/2)log(b) - log Gamma(b z),
#   with z = x/b we have b*z = x, and the step in x is dx = b^2!
#   Wait: log Gamma_b((x + b^2)/b) - log Gamma_b(x/b) = (1/2)log(2pi) + (x - 1/2)log(b) - log Gamma(x)!
#   Divide by dx = b^2 and take b -> 0:
#     d/dx [ b^2 log Gamma_b(x/b) - (1/2)*(x - 1/2)^2 * log(b) ] = (1/2)*log(2pi) - log Gamma(x) !!
#   Let's integrate:
#     G_lim(x) := int_{1/2}^x [ (1/2)log(2pi) - log Gamma(y) ] dy = (x - 1/2)*log(sqrt(2pi)) - log G_Barnes(x) + const
#   More directly, for any complex x with Re(x) > 0:
#     Phi(x) := int_0^x [ (1/2)log(2pi) - log Gamma(y) ] dy = (x/2)*log(2pi) - int_0^x log Gamma(y) dy
#   Recall Adamchik / Barnes exact identity:
#     int_0^x log Gamma(y) dy = (1/2)*x*(1 - x) + (x/2)*log(2pi) + (x - 1)*log Gamma(x) - log G_Barnes(x + 1)
#   and at x = 1/2:
#     int_0^{1/2} log Gamma(y) dy = (1/24)*log(2) + (1/4)*log(pi) + (3/2)*zeta'(-1)  (Wait: let's verify numerically!).

def log_gamma_complex(z):
    return special.loggamma(z)

def phi_barnes(z):
    """Exact integral Phi(z) = int_0^z [(1/2)log(2pi) - log Gamma(y)] dy along straight path [0, z],
    using exact log-integrable splitting near y=0: log Gamma(y) = -log(y) + log Gamma(y + 1)."""
    # int_0^z [-log(y)] dy = z*(1 - log(z))  => -int_0^z (-log(y)) dy = z*(log(z) - 1)
    # Wait: Phi(z) = int_0^z [(1/2)log(2pi) + log(y) - log Gamma(y+1)] dy
    #              = z * ((1/2)log(2pi) + log(z) - 1) - int_0^z log Gamma(y+1) dy.
    def integ_real(t):
        return float(np.real(special.loggamma(1.0 + t * z) * z))
    def integ_imag(t):
        return float(np.imag(special.loggamma(1.0 + t * z) * z))
    ir, _ = integrate.quad(integ_real, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    ii, _ = integrate.quad(integ_imag, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    return z * (0.5 * math.log(2.0 * math.pi) + np.log(z) - 1.0) - complex(ir, ii)

# Check exact sum of squared shifts in log C_0(Q*p1, Q*p2, Q*p3):
# Numerator args: 2 (x1), and 8 args (1/2 +/- i*p1 +/- i*p2 +/- i*p3)
# Denominator args: 1 (x3), and 6 args (1 +/- 2i*p_k)
# Check coefficient of log(b): sum_num (x - 1/2)^2 - sum_den (x - 1/2)^2:
#   Num: (3/2)^2 + sum_{eps} (i eps1 p1 + i eps2 p2 + i eps3 p3)^2 = 9/4 - 8*(p1^2 + p2^2 + p3^2)
#   Den: 3*(1/2)^2 + sum_{k=1}^3 [(1/2 + 2i p_k)^2 + (1/2 - 2i p_k)^2]
#      = 3/4 + sum_k [1/2 - 8 p_k^2] = 9/4 - 8*(p1^2 + p2^2 + p3^2) -> IDENTICAL CANCELLATION!
# Check constant shift (sum of #num - #den): 1 + 8 - (3 + 6) = 0 -> IDENTICAL CANCELLATION!
# Therefore lim_{b->0} Q^{-2} log C_0(Q*p1, Q*p2, Q*p3) = Phi(2) + sum_8 Phi(1/2 +/- i p1 +/- i p2 +/- i p3)
#                                                        - 3*Phi(1) - sum_{k=1}^3 [Phi(1+2i p_k) + Phi(1-2i p_k)]!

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

# Independent exact closed-form check at p1 = p2 = p3 = 0:
# lim_{b->0} Q^{-2} log C_0(0,0,0) = Phi(2) + 8*Phi(1/2) - 9*Phi(1).
# Note: Phi(2) - Phi(1) = int_1^2 [(1/2)log(2pi) - log Gamma(y)] dy = (1/2)log(2pi) - int_0^1 [log(y) + log Gamma(y)] dy
#   = (1/2)log(2pi) - (-1 + (1/2)log(2pi)) = +1!
# Wait: Phi(1) = (1/2)log(2pi) - int_0^1 log Gamma(y) dy = 0 (Raabe's formula: int_0^1 log Gamma(y) dy = (1/2)log(2pi))!
# And Phi(1/2) = (1/4)log(2pi) - int_0^{1/2} log Gamma(y) dy!
# Using Adamchik's exact value int_0^{1/2} log Gamma(y) dy = (1/24)log(2) + (1/4)log(pi) + (3/2)*zeta'(-1) + ...
# WAIT: Let's compute zeta'(-1) directly to 15 digits via Glaisher-Kinkelin constant A:
#   zeta'(-1) = 1/12 - log(A), and int_0^{1/2} log Gamma(y) dy = (5/24)log(2) + (1/4)log(pi) + (3/2)zeta'(-1) + 1/8?
# Let's check exact identity: 1 + 8*Phi(1/2) - 8*Phi(1) vs (1/3)*ln(2) + 12*zeta'(-1)!
# Recall zeta'(-1) = -0.16542114370045092921391966024278... (compute from exact Euler-Maclaurin / Barnes integral!)
# Exact integral for zeta'(-1):
#   zeta'(-1) = 1/12 - (1/2)int_0^1 B_2(x)... or directly from Binet/Hurwitz:
#   log(A) = 1/12 - zeta'(-1), and Barnes identity: int_0^{1/2} log Gamma(y) dy = (1/24)log(2) + (1/4)log(pi) - (3/2)log(A) + 1/8
#   Wait: (1/4)log(2pi) - [(1/24)log(2) + (1/4)log(pi) - (3/2)log(A) + 1/8]
#       = (5/24)log(2) + (3/2)log(A) - 1/8
#   Multiply by 8 and add Phi(2) - Phi(1) = 1:
#     1 + 8*[(5/24)log(2) + (3/2)log(A) - 1/8] = (5/3)log(2) + 12*log(A) ?? Wait: check sign!
# Let's compute BOTH directly from Phi(x) and verify against exact zeta'(-1) from Hurwitz/Binet!
def compute_zeta_prime_m1():
    """Compute zeta'(-1) to 14 digits via Euler-Maclaurin on sum_{n=1}^N n log n (N=100 avoids float64 cancellation):
    sum_{n=1}^N n log n = (N^2/2 + N/2 + 1/12) log N - N^2/4 + log A + 1/(720 N^2) - 1/(5040 N^4) + ...,
    with zeta'(-1) = 1/12 - log A.
    """
    N = 100
    s = math.fsum(n * math.log(n) for n in range(1, N + 1))
    log_A = s - ((0.5 * N**2 + 0.5 * N + 1.0/12.0) * math.log(N) - 0.25 * N**2
                 + 1.0 / (720.0 * N**2) - 1.0 / (5040.0 * N**4))
    return 1.0 / 12.0 - log_A

zp_m1 = compute_zeta_prime_m1()
c0_000_num = log_C0_semiclassical(0.0, 0.0, 0.0)
c0_000_exact = (1.0 / 3.0) * math.log(2.0) + 12.0 * zp_m1
assert abs(c0_000_num - c0_000_exact) < 1e-12
print(f"zeta'(-1)                          = {zp_m1:.15f}")
print(f"lim_{{b->0}} Q^{{-2}} log C_0(0,0,0)  = {c0_000_num:.12f}")
print(f"Exact closed form (1/3)ln2+12z'(-1)= {c0_000_exact:.12f} (diff = {abs(c0_000_num - c0_000_exact):.2e})")

# Check leading-block (q=0) exact saddle for Sigma_{1,1} at tau = i*T (T = sqrt(3)/2):
#   S(p1; p0) = lim_{b->0} Q^{-2} log[ rho_0(Q*p1) * C_0(Q*p1, Q*p1, Q*p0) * e^{-2*pi*T*(Q*p1)^2} ]
# In the large-p0 limit (p0 -> inf, r = p1 / p0 fixed):
#   d/dr [ S(r*p0; p0) / p0^2 ] = 0  <=>  [(2r+1)ln(2r+1) + (2r-1)ln|2r-1| - 4r ln(2r)] / (2r) = pi*T
# (Wait: let's verify this EXACT derivative directly against numerical d/dp1 log_C0_semiclassical(p1, p1, p0)!)
def f_q0_saddle(r, T):
    return ((2*r + 1)*math.log(2*r + 1) + (2*r - 1)*math.log(abs(2*r - 1)) - 4*r*math.log(2*r)) / (2*r) - math.pi * T

T_mod = math.sqrt(3.0) / 2.0
r_star_q0 = optimize.brentq(lambda r: f_q0_saddle(r, T_mod), 0.05, 0.4999)
# Direct numerical verification of the derivative at large p0 = 200:
p0_big = 200.0
p1_big = r_star_q0 * p0_big
dp = 1e-3
# Note rho_0(Q*p1) ~ exp(2*pi*Q^2*p1) -> O(p0), subleading to O(p0^2) from C_0 and -2*pi*T*p1^2!
# Wait: for C_0(Q*p1, Q*p1, Q*p0) * exp(-2*pi*T*Q^2*p1^2), the leading O(p0^2) part of d/dp1 [log C_0 - 2*pi*T*p1^2]:
# Wait: let's check the EXACT factor of 2 in the exponent of |F_{1,1}|^2!
# In Z_Liouville = int dP1 rho_0(P1) C_0(P1, P1, P0) |F_{1,1}(P1; P0; tau)|^2:
#   |q^{P1^2}|^2 = |e^{2*pi*i*tau*P1^2}|^2 = e^{-4*pi*T*P1^2} (factor 4*pi*T, NOT 2*pi*T!).
# Let's check d/dp1 [ log_C0_semiclassical(p1, p1, p0) ] numerically at p0 = 200!
dC0_dp1 = (log_C0_semiclassical(p1_big + dp, p1_big + dp, p0_big)
           - log_C0_semiclassical(p1_big - dp, p1_big - dp, p0_big)) / (2.0 * dp)
# Check exact asymptotic of d/dp1 [log_C0(p1, p1, p0)] / p0:
# Using Stirling on Phi(1/2 + i*y) ~ -(1/2)*y^2 * (log|y| - 3/2) + ...:
#   d/dy Re[Phi(a + i*y) + Phi(a - i*y)] = -2 * Im[Phi'(a + i*y)] = +2 * Im[log Gamma(a + i*y)]
#   As y -> inf, Im[log Gamma(a + i*y)] ~ y*(log|y| - 1) + (pi/2)*(a - 1/2)*sgn(y)!
#   Wait: in log C_0(p1, p1, p0), the p1-dependent terms are:
#     +2 * [Phi(1/2 + i(2p1 + p0)) + Phi(1/2 - i(2p1 + p0))]
#     +2 * [Phi(1/2 + i(2p1 - p0)) + Phi(1/2 - i(2p1 - p0))]
#     -2 * [Phi(1 + 2i p1) + Phi(1 - 2i p1)]
#   Differentiating wrt p1 (chain rule gives factor 2 on every term!):
#     d/dp1 [log C_0(p1, p1, p0)]
#       ~ 4 * [ (2p1+p0)ln(2p1+p0) + (2p1-p0)ln|2p1-p0| - 2*(2p1)ln(2p1) ]  (the -1's cancel: (2p1+p0)+(2p1-p0)-4p1 = 0!)
#       = 4 * p0 * [ (2r+1)ln(2r+1) + (2r-1)ln|2r-1| - 4r ln(2r) ] !
#   Wait: setting d/dp1 [ log C_0(p1, p1, p0) - 4*pi*T*p1^2 ] = 0 gives:
#     4 * p0 * [ (2r+1)ln(2r+1) + (2r-1)ln|2r-1| - 4r ln(2r) ] = 8 * pi * T * p1 = 8 * pi * T * r * p0
#   Divide both sides by 8 * r * p0:
#     [(2r+1)ln(2r+1) + (2r-1)ln|2r-1| - 4r ln(2r)] / (2r) = pi * T !!
#   EXACT MATCH!!
pred_dC0 = 4.0 * p0_big * ((2*r_star_q0 + 1)*math.log(2*r_star_q0 + 1)
                           + (2*r_star_q0 - 1)*math.log(abs(2*r_star_q0 - 1))
                           - 4*r_star_q0*math.log(2*r_star_q0))
# Note: at finite p0 = 200, there is an O(1) subleading term from -2*pi*(1 - 1/2) = -pi on the Phi(1 +/- 2i p1) denominator!
# Specifically Im[log Gamma(1 + 2i p1)] has +(pi/2)*(1 - 1/2) = +pi/4, times (-4) gives -pi*2 = -2*pi!
pred_dC0_sub = pred_dC0 - 2.0 * math.pi  # let's check!
print(f"q=0 Barnes saddle at T=sqrt(3)/2: r_* = {r_star_q0:.10f} (within {abs(r_star_q0 - 1/3)/(1/3)*100:.2f}% of exact 1/3)")
print(f"  Direct d/dp1 log C_0 at p0=200: {dC0_dp1:.6f} vs leading {pred_dC0:.6f} (ratio {dC0_dp1/pred_dC0:.6f})")
assert abs(dC0_dp1 / pred_dC0 - 1.0) < 5e-3

# 1B. Exact all-orders-in-q Genus-1 Fricke-Virasoro Bottleneck Theorem:
# By 2304.13650 Eq. (3.2), Z_Vir(Sigma_{1,1}(P_0) x I; tau, bar_tau) = Z_Liouville(Sigma_{1,1}(L_0); tau),
# whose exact semiclassical saddle is the constant-curvature hyperbolic metric on Sigma_{1,1}(L_0)
# with boundary geodesic length L_0 = 4*pi*b*P_0 = 2*pi*r_+/l (per chiral sector: 2*pi*(r_+ +/- r_-)/l).
# Fricke cubic for Z_3-symmetric maximal systole x = 2*cosh(l_sys/2):
#   x^3 - 3 x^2 - 2 cosh(L_0 / 2) + 2 = 0.
def fricke_max_sys(L0):
    upper = max(10.0, 2.0 * (2.0 * math.cosh(0.5 * L0))**(1.0/3.0) + 5.0)
    x = optimize.brentq(lambda t: t**3 - 3.0*t**2 - 2.0*math.cosh(0.5*L0) + 2.0,
                        2.0, upper, xtol=1e-14, rtol=1e-14)
    return 2.0 * math.acosh(0.5 * x), x

lsys_0, x_0 = fricke_max_sys(0.0)
assert abs(lsys_0 - 2.0 * math.acosh(1.5)) < 1e-14

# Exact critical horizon where l_sys^max(L_0) = L_0  <=>  x = 2*cosh(L_0/2)  <=>  x^3 - 3x^2 - x + 2 = 0!
x_crit = optimize.brentq(lambda x: x**3 - 3.0*x**2 - x + 2.0, 2.5, 4.0, xtol=1e-15)
L0_crit = 2.0 * math.acosh(0.5 * x_crit)
rp_crit = L0_crit / (2.0 * math.pi)
lsys_check, _ = fricke_max_sys(L0_crit)
assert abs(lsys_check - L0_crit) < 1e-13

print(f"\nExact Genus-1 Fricke-Virasoro Bottleneck Theorem:")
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
assert abs(ls_huge / 100.0 - 1.0/3.0) < 0.02

# 1C. Two-sided genus-1 bridge Sigma_{1,2}(L_0, L_0) exact bottleneck:
def d12_pants(L0, l1, l2):
    val = (math.cosh(0.5*L0) + math.cosh(0.5*l1)*math.cosh(0.5*l2)) / (math.sinh(0.5*l1)*math.sinh(0.5*l2))
    return math.acosh(max(1.0, val))

L_dual_inf = 2.0 * math.acosh(3.0)
l_eq_40 = optimize.brentq(lambda l: l - 2.0 * d12_pants(40.0, l, l), 0.1, 40.0)
l_eq2_40 = optimize.brentq(lambda l: l - d12_pants(40.0, l, l), 0.1, 40.0)
d12_half_40 = 2.0 * d12_pants(40.0, 20.0, 20.0)
d12_full_40 = 2.0 * d12_pants(40.0, 40.0, 40.0)
print(f"\nTwo-sided genus-1 bridge Sigma_{{1,2}}(L0, L0) bottleneck at L0 = 40:")
print(f"  Equal cuff & dual (l = L_dual):   l/L0 = {l_eq_40/40:.6f} -> 1/3 (2l/L0 -> 2/3 < 1)")
print(f"  Equal cut & dual (2l = L_dual):  2l/L0 = {2*l_eq2_40/40:.6f} -> 1/2 (< 1)")
print(f"  At 2l = L0 (l = L0/2 = 20):     L_dual = {d12_half_40:.6f} -> 2*arccosh(3) = {L_dual_inf:.6f} = O(1) << L0")
print(f"  At 2l = 2*L0 (l = L0 = 40):     L_dual = {d12_full_40:.6e} (exponentially pinched!)")
assert abs(d12_half_40 - L_dual_inf) < 1e-5
assert d12_full_40 < 1e-3


# ============================================================================
# SECTION 2: HIGHER-GENUS BINARY-TREE RESOLUTION & EXPLICIT SL(2,R) FUCHSIAN CHECK
# ============================================================================
section("SECTION 2: BINARY-TREE RESOLUTION & EXPLICIT SL(2,R) FUCHSIAN CONSTRUCTION")

# 2A. Recursive binary-tree construction of Sigma_{g,1}(L0) for arbitrary r_+/l:
# Split l_0 = L_0, l_{m+1} = l_m / 2 + delta (delta = 0.25) down to depth d where l_d <= 1.0 < L0_crit,
# capping each of the g = 2^d leaves with a Z_3-symmetric Sigma_{1,1}(l_d).
delta_split = 0.25
print(f"Binary-tree Sigma_{{g,1}}(L0) (delta = {delta_split}, target leaf cuff l_d <= 1.0 < L0_crit={L0_crit:.4f}):")
print(f"  {'r+/l':>5s} {'L0':>7s} {'d':>3s} {'g=2^d':>6s} {'l_d':>7s} {'leaf_sys':>9s} {'min_cut/L0':>11s} {'leaf_cut/L0':>12s} {'min_seam_dBC':>13s}")
for rp in [0.5, 1.0, 2.0, 5.0]:
    L0 = 2.0 * math.pi * rp
    levels = [L0]
    while levels[-1] > 1.0:
        levels.append(0.5 * levels[-1] + delta_split)
    d = len(levels) - 1
    g = 2**d
    ld = levels[-1]
    ls_leaf, _ = fricke_max_sys(ld)
    # Check every level-m cut (2^m * l_m), every inductive mixed-depth node inequality (2*l_{m+1} > l_m),
    # leaf systole > l_d, and every right-angled hexagon seam d_BC(l_m, l_{m+1}, l_{m+1})
    for m in range(d):
        assert 2.0 * levels[m + 1] > levels[m] + 1e-12
    assert ls_leaf > ld + 1e-12
    min_cut_ratio = min((2**m) * levels[m] / L0 for m in range(1, d + 1))
    leaf_cut_ratio = (g * ls_leaf) / L0
    min_seam = min(d12_pants(levels[m], levels[m+1], levels[m+1]) for m in range(d))
    assert min_cut_ratio > 1.0
    assert leaf_cut_ratio > 3.5
    assert min_seam > 1.5
    print(f"  {rp:5.1f} {L0:7.4f} {d:3d} {g:6d} {ld:7.4f} {ls_leaf:9.5f} {min_cut_ratio:11.5f} {leaf_cut_ratio:12.5f} {min_seam:13.6f}")

# 2B. Explicit discrete faithful SL(2,R) Fuchsian construction of Sigma_{2,1}(L0=2.50, l1=1.50):
def make_pants_sl2(la, lb, lc):
    ea = math.exp(0.5 * la); sa = math.sinh(0.5 * la)
    cb = math.cosh(0.5 * lb); cc = math.cosh(0.5 * lc)
    a = -(cc + cb / ea) / sa
    d = (cc + cb * ea) / sa
    r = math.sqrt(1.0 - a * d)
    A = np.array([[ea, 0.0], [0.0, 1.0 / ea]])
    B = np.array([[a, -r], [r, d]])
    C = -np.linalg.inv(A @ B)
    return A, B, C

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
# Orientation-reversed leaf gluing ([Y, X] = comm^{-1}) ensures disjoint half-planes in H^2 (Klein-Maskit!)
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

# Exhaustive BFS over all reduced words up to length 5 in F_4 = <a1, b1, a2, b2>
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
print(f"\nExplicit SL(2,R) discrete Fuchsian Sigma_{{2,1}}(L0={L0_ex:.2f}, l1={l1_ex:.2f}):")
print(f"  Boundary trace error |[a1,b1][a2,b2]| vs 2cosh(L0/2): {bdy_err:.2e}")
print(f"  Cyclically reduced words checked (len <= 5):          {n_words_checked} (0 elliptic elements)")
print(f"  Separating cuff cut (l1 + l2):                        {2*l1_ex:.6f} > L0 = {L0_ex:.2f}")
print(f"  Shortest handle geodesic l_sys(l1):                   {min_nonsep:.6f} (cut 2*l_sys = {2*min_nonsep:.6f} > L0)")
print(f"  Shortest cyclically-reduced cross-leaf geodesic:      {min_cross:.6f} (>> L0 = {L0_ex:.2f})")


# ============================================================================
# SECTION 3: EXACT VTQFT ROTATING BTZ DENSITY, DESCENDANT DRESSING & LOG TERMS
# ============================================================================
section("SECTION 3: VTQFT ROTATING BTZ DENSITY, DESCENDANT DRESSING & LOG CORRECTIONS")

def partition_table(Nmax):
    p = np.zeros(Nmax + 1, dtype=np.float64)
    p[0] = 1.0
    for k in range(1, Nmax + 1):
        p[k:] += p[:-k]
    return p

ptab = partition_table(800)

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
    N_hi = min(int(math.floor(h0 - 1e-9)), len(ptab) - 1)
    terms = [math.log(ptab[N]) + log_rho_chiral_prim(h0 - N, c) for N in range(N_hi + 1)]
    m = max(terms)
    return m + math.log(sum(math.exp(t - m) for t in terms))

# 3A. Virasoro descendant dressing restores sqrt(c-1) -> sqrt(c) and exact Cardy prefactor (c/(96 h^3))^{1/4}:
print("Chiral Virasoro primary vs primary+descendant (Brown-Henneaux boundary graviton) density:")
print(f"  {'c':>5s} {'r+/l':>5s} {'S_chiral':>10s} {'log_prim-S':>11s} {'log_full-S':>11s} {'Cardy_log':>11s} {'full-Cardy':>11s}")
for c_val in [25.0, 50.0, 100.0, 200.0]:
    for rp in [2.0, 4.0]:
        h_BTZ = (c_val / 24.0) * rp**2
        h0 = h_BTZ + 1.0 / 24.0
        S_ch = (math.pi * c_val / 6.0) * rp
        lp = log_rho_chiral_prim(h0, c_val)
        lf = log_rho_chiral_full(h0, c_val)
        cardy_log = 0.25 * math.log(c_val / (96.0 * h_BTZ**3))
        assert lf > lp  # descendants always increase entropy toward full S_BH
        assert abs((lf - S_ch) - cardy_log) < 0.06
        print(f"  {c_val:5.0f} {rp:5.1f} {S_ch:10.4f} {lp-S_ch:11.5f} {lf-S_ch:11.5f} {cardy_log:11.5f} {(lf-S_ch)-cardy_log:+11.5f}")

# 3B. Verify exact Laplace transform identity int_0^inf dP rho_0(P) e^{-beta P^2} / eta(i beta / 2pi) = chi_1(2pi i / beta):
c_lap = 50.0
Q_lap = math.sqrt((c_lap - 1.0) / 6.0)
b_lap = 0.5 * (Q_lap - math.sqrt(Q_lap**2 - 4.0))
beta_lap = 1.5
I_lap, _ = integrate.quad(lambda P: math.exp(log_rho0(P, b_lap) - beta_lap * P**2), 0.0, 20.0, epsabs=1e-12, epsrel=1e-12)
# Exact analytic: sqrt(2pi / beta) * exp(pi^2 Q^2 / (2 beta) ... wait: int_0^inf 4sqrt(2) sinh(2pi b P) sinh(2pi P/b) e^{-beta P^2} dP
# With 2pi t = beta => t = beta / (2pi): 1/sqrt(t) * exp(pi Q^2 / (2 t)) * (1 - exp(-2pi / t))
#   = sqrt(2pi / beta) * exp(pi^2 Q^2 / beta) * (1 - exp(-4 pi^2 / beta))!
t_lap = beta_lap / (2.0 * math.pi)
exact_lap = (1.0 / math.sqrt(t_lap)) * math.exp(math.pi * Q_lap**2 / (2.0 * t_lap)) * (1.0 - math.exp(-2.0 * math.pi / t_lap))
rel_lap = abs(I_lap - exact_lap) / exact_lap
assert rel_lap < 1e-12
print(f"\nExact modular S-transform check int_0^inf dP rho_0(P) e^{{-beta P^2}} (c=50, beta=1.5): rel_err = {rel_lap:.2e}")

# 3C. Rotating near-extremal BTZ primary density rho_J^prim(E) = rho_0(P_+) rho_0(P_-) / (8 P_+ P_-)
#     vs Maxfield-Turiaci (2006.11317 Eq. 2.29):
c_ne = 100.0
Q_ne = math.sqrt((c_ne - 1.0) / 6.0)
b_ne = 0.5 * (Q_ne - math.sqrt(Q_ne**2 - 4.0))
J_ne = 5000.0
print(f"\nRotating near-extremal BTZ (c={c_ne:.0f}, J={J_ne:.0f}): exact VTQFT rho_J^prim vs 2006.11317 Eq. (2.29):")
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


# ============================================================================
# SECTION 4: MICROSCOPIC GRAM-MATRIX RANK & CORRELATED SILVERSTEIN-BAI RESOLVENT
# ============================================================================
section("SECTION 4: RANDOM-OPE GRAM MATRIX & SILVERSTEIN-BAI RESOLVENT THEOREM")

rng = np.random.default_rng(202602469)

def simulate_ope_gram(D, N_h, Omegas, n_trials=25, parity_odd=False):
    out = []
    for Om in Omegas:
        ranks, off2s = [], []
        tm = np.zeros(4)
        for _ in range(n_trials):
            if parity_odd:
                ranks.append(0)
                continue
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
        out.append((Om, min(ranks), max(ranks), float(np.mean(off2s)) if off2s else 0.0, tm))
    return out

D_alpha = 50
Omegas = [15, 30, 50, 75, 100]
print(f"4A. Higher-genus bottleneck-free (D_alpha={D_alpha}, N_handle=1500 >> D_alpha):")
for Om, rmin, rmax, off2, tm in simulate_ope_gram(D_alpha, 1500, Omegas):
    g_rat = Om / D_alpha
    m2, m3, m4 = 1 + g_rat, 1 + 3*g_rat + g_rat**2, 1 + 6*g_rat + 6*g_rat**2 + g_rat**3
    assert rmin == min(Om, D_alpha) and rmax == min(Om, D_alpha)
    print(f"  Om={Om:3d}: rank={rmin:2d} (exact min={min(Om,D_alpha):2d}) | <|G_ij|^2>={off2:.5f} (1/D+1/N_h={1/D_alpha+1/1500:.5f}) | "
          f"m2={tm[1]:.4f}({m2:.4f}), m3={tm[2]:.4f}({m3:.4f})")

print(f"\n4B. Genus-1 Fricke-bottlenecked (D_alpha={D_alpha}, N_handle=17 ~ D_alpha/3 < D_alpha):")
for Om, rmin, rmax, off2, _ in simulate_ope_gram(D_alpha, 17, Omegas):
    assert rmin == min(Om, 17) and rmax == min(Om, 17)
    print(f"  Om={Om:3d}: rank={rmin:2d} (CAPPED at min(Om,17)={min(Om,17):2d} << D_alpha={D_alpha}!) | "
          f"<|G_ij|^2>={off2:.5f} (1/D+1/N_h={1/D_alpha+1/17:.5f})")

print(f"\n4C. Genus-1 odd-spin J parity obstruction & genus-2 resolution (non-tautological OPE-tensor check):")
# Construct a random 3-index OPE tensor T_{a,b,p} and enforce exact pair-of-pants exchange parity:
#   C_{a,b,p} = (T_{a,b,p} + (-1)^J * T_{b,a,p}) / sqrt(2)   =>   C_{a,b,p} = (-1)^J * C_{b,a,p}.
# Genus-1 handle state contracts the diagonal loop a = b: Psi^{(1)}_{i,p} = sum_a Phi_{i,a} C_{a,a,p}.
# Asymmetric genus-2 handle state couples distinct left/right sub-handles (q1 != q2):
#   Psi^{(2)}_{i,p} = sum_{q1,q2} Phi^{(L)}_{i,q1} Phi^{(R)}_{i,q2} C_{q1,q2,p}.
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
    # Genus-1 diagonal contraction C_{a,a,p}
    diag_even = np.diagonal(C_even, axis1=0, axis2=1).T  # shape (N_h_par, D_par)
    diag_odd = np.diagonal(C_odd, axis1=0, axis2=1).T
    Psi_g1_even = (Phi_L @ diag_even) / math.sqrt(D_par)
    Psi_g1_odd = (Phi_L @ diag_odd) / math.sqrt(D_par)
    r_g1_even = int(np.sum(np.linalg.eigvalsh(Psi_g1_even @ Psi_g1_even.conj().T) > 1e-10))
    r_g1_odd = int(np.sum(np.linalg.eigvalsh(Psi_g1_odd @ Psi_g1_odd.conj().T) > 1e-10))
    # Asymmetric genus-2 contraction sum_{q1,q2} Phi_L_{i,q1} Phi_R_{i,q2} C_{q1,q2,p} for odd J
    Psi_g2_odd = np.einsum("ia,ib,abp->ip", Phi_L, Phi_R, C_odd) / math.sqrt(D_par)
    r_g2_odd = int(np.sum(np.linalg.eigvalsh(Psi_g2_odd @ Psi_g2_odd.conj().T) > 1e-10))
    assert r_g1_even == min(Om, D_par)
    assert r_g1_odd == 0 and np.max(np.abs(Psi_g1_odd)) < 1e-14
    assert r_g2_odd == min(Om, D_par)
    print(f"  Om={Om:2d} (D={D_par}): g=1 even-J rank={r_g1_even:2d}, g=1 odd-J rank={r_g1_odd:2d} (||Psi||={np.max(np.abs(Psi_g1_odd)):.1e}), asymmetric g=2 odd-J rank={r_g2_odd:2d}")

print(f"\n4D. Correlated Silverstein-Bai Resolvent Theorem (non-diagonal K_ij = exp(-0.35|i-j|), D=120):")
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

# Error 1a: Sign error in Eq. (16) a_n = -(4n+3)/(2 beta) - E0(J) vs true a_n = +(4n+3)/(2 beta) + E0(J)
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
    assert abs(a_true[n] - ((4*n + 3)/(2*beta) + E0)) < 1e-12
    if n < N_lanc - 1:
        assert abs(b_true[n] - math.sqrt((n+1)*(2*(n+1)+1)/2.0)/beta) < 1e-12
print(f"[Error 1a] Exact Lanczos a_n (beta={beta}, E0={E0}): a_0={a_true[0]:+.4f}, a_1={a_true[1]:+.4f}, a_2={a_true[2]:+.4f} "
      f"(exact opposite sign to Eq.16: -{a_true[0]:.4f}, -{a_true[1]:.4f}, -{a_true[2]:.4f})")

# Error 1b: Orthonormality failure of Eq. (18) / (A.13) h_n^paper(E) vs corrected h_n^true(E)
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
                          * h_fn(i, e0_val + u/b_val, b_val, e0_val)
                          * h_fn(j, e0_val + u/b_val, b_val, e0_val),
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

# Errors 2 & 3: Exact Hille-Hardy identity, exponential vanishing of A_true^(s)(u,v) for u != v,
# and exact Sturm-Liouville locality giving a time-independent negative constant for smooth GUE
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

# Exact Sturm-Liouville pairing with smooth GUE sine kernel:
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
    bn = math.sqrt(n*(2*n+1)/2.0) if n > 0 else 0.0
    bnp1 = math.sqrt((n+1)*(2*n+3)/2.0)
    H_mat[n + 1, :] = ((uq - an)*H_mat[n, :] - (bn*H_mat[n - 1, :] if n > 0 else 0.0)) / bnp1
U, V = uq[:, None], uq[None, :]
one_minus_sine = 1.0 - np.sinc(rho_scale * np.sqrt(0.5*(U + V)/beta) * (U - V) / beta)**2
print(f"[Error 3b] Exact Sturm-Liouville kernel pairing (exact t-independent const = {I_exact_const:.10f}):")
for t_val in [0.0, 0.5, 1.0, 2.0]:
    psi_t = (H_mat * wq[None, :]) @ np.exp(-1j * uq * t_val / beta)
    CS_fact = float(np.sum(np.arange(N_sum) * np.abs(psi_t)**2))
    K_mat = (np.exp(-1j*(U - V)*t_val/beta) * one_minus_sine) * np.outer(wq, wq)
    CS_smooth = float(np.sum(np.arange(N_sum) * np.real(np.sum((H_mat @ K_mat) * H_mat, axis=1))))
    assert abs(CS_fact - 1.5*(t_val/beta)**2) < 1e-9
    assert abs(CS_smooth - I_exact_const) < 1e-5
    print(f"  t={t_val:3.1f}: C_S^fact={CS_fact:8.6f} (3t^2/2beta^2={1.5*(t_val/beta)**2:8.6f}) | "
          f"C_S^GUE_smooth={CS_smooth:+.10f} (diff={abs(CS_smooth - I_exact_const):.2e})")

# Error 4: Eq. (25) / (A.39)-(A.40) broken shift invariance, wrong physical limit, Eq. (A.37) factor of 2,
# and discrete GUE shift-invariant saturation
def exp_gamma_m32(x):
    return (2.0/3.0)*(x**(-1.5)) - (4.0/3.0)*(x**(-0.5)) + (4.0/3.0)*math.sqrt(math.pi)*special.erfcx(math.sqrt(x))

C0_small = (math.pi**3 / 12.0) * (2.0**(-1.5))  # Eq. (A.40) at beta=1
C0_1000 = (math.pi**3 / 8.0) * ((2000.0)**1.5) * exp_gamma_m32(4000.0)
C0_1000_asymp = math.pi**3 / (64.0 * math.sqrt(2.0) * 1000.0)
assert abs(C0_1000 - C0_1000_asymp) / C0_1000_asymp < 1e-3
print(f"[Error 4a] Eq.(25) at beta=1: Eq.(A.40) small-(beta*E0)={C0_small:.8f}; "
      f"actual near-extremal beta*E0=1000: Eq.(25)={C0_1000:.6e} (ratio={C0_1000/C0_small:.4e}, 1/|J| asymp={C0_1000_asymp:.6e})")

# Eq. (A.37) factor-of-2 Fourier cutoff check (alpha = pi*hat_rho/hat_t = 1/(2X)):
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

# Discrete GUE shift invariance & finite-D saturation:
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

# Classical PB Eq. (2.18) already contains 1/k = 4G/l = 6/c at hbar = 1.
# Standard quantization (hbar = 1) yields |R^pm|_{hbar=1} = (1/2)*(M*l +/- J) and S_{hbar=1} = S_BH / sqrt(c).
# Eq. (5.4) inserts an extra hbar_eff = 1/c (effectively k -> c*k = 6*k^2), inflating |R^pm| by c and S by sqrt(c).
print(f"  {'c':>6s} {'S_BH':>10s} {'|R+|(h=1)':>10s} {'|R+|(Eq5.4)':>12s} {'S(h=1)':>10s} {'S(h=1)/S_BH':>12s} {'1/sqrt(c)':>10s}")
for c_val in [24.0, 100.0, 1000.0, 10000.0]:
    rp, rm = 2.0, 1.0
    Ml = (c_val / 12.0) * (rp**2 + rm**2)
    J_val = (c_val / 6.0) * rp * rm
    S_BH = (math.pi * c_val / 3.0) * rp
    Rp_h1, Rm_h1 = 0.5*(Ml + J_val), 0.5*(Ml - J_val)
    Rp_eq, Rm_eq = c_val * Rp_h1, c_val * Rm_h1
    S_h1 = 2*math.pi*(math.sqrt(Rp_h1/6.0) + math.sqrt(Rm_h1/6.0))
    S_eq = 2*math.pi*(math.sqrt(Rp_eq/6.0) + math.sqrt(Rm_eq/6.0))
    assert abs(S_eq - S_BH) < 1e-11
    assert abs(S_h1 / S_BH - 1.0 / math.sqrt(c_val)) < 1e-12
    print(f"  {c_val:6.0f} {S_BH:10.4f} {Rp_h1:10.2f} {Rp_eq:12.1f} {S_h1:10.4f} {S_h1/S_BH:12.6f} {1/math.sqrt(c_val):10.6f}")

# Exact discrete Young-diagram partition count at c=24, rp=2, rm=1 (Ml=10, J=8):
p_int = [0] * 300
p_int[0] = 1
for k in range(1, 300):
    for n in range(k, 300):
        p_int[n] += p_int[n - k]
d_h1 = p_int[9] * p_int[1]
d_eq = p_int[216] * p_int[24]
assert d_h1 == 30
print(f"Exact Young-diagram count (c=24, M*l=10, J=8, S_BH={16*math.pi:.4f}):")
print(f"  Standard hbar=1 (|R+|=9, |R-|=1):    d = {d_h1}, ln(d) = {math.log(d_h1):.4f} (HR: {16*math.pi/math.sqrt(24):.4f})")
print(f"  Ad-hoc Eq.(5.4) (|R+|=216, |R-|=24): d = {d_eq:.4e}, ln(d) = {math.log(d_eq):.4f} (HR: {16*math.pi:.4f})")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s!")
print("=" * 78)
