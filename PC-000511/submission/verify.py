#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000511 (PC-511):
"Do large polarons account for long carrier lifetimes in lead-halide perovskites?"

Self-contained Python 3 script using stdlib, numpy, and scipy only (no network, no external files).
Reproduces every analytical identity, published benchmark, and model estimate reported in SOLUTION.md
and CHANGES.md.
"""

import time
import numpy as np
from scipy import integrate, interpolate, linalg, optimize, special

t_start = time.perf_counter()

# =============================================================================
# Physical Constants (CODATA 2018 / SI)
# =============================================================================
e_charge = 1.602176634e-19       # C
hbar = 1.054571817e-34           # J s
h_planck = 2.0 * np.pi * hbar    # J s
m0 = 9.1093837015e-31            # kg
eps0_vac = 8.8541878128e-12      # F/m
kB = 1.380649e-23                # J/K
amu_kg = 1.66053906660e-27       # kg
eV_to_J = e_charge
kB_eV = kB / eV_to_J
bohr_m = 4.0 * np.pi * eps0_vac * hbar**2 / (m0 * e_charge**2)
Ry_eV = e_charge**2 / (8.0 * np.pi * eps0_vac * bohr_m) / eV_to_J
e2_4pieps0_eV_A = (e_charge**2 / (4.0 * np.pi * eps0_vac)) / (eV_to_J * 1e-10)
T_room = 300.0
kBT_eV = kB_eV * T_room
kBT_meV = kBT_eV * 1e3

print("=" * 84)
print("PC-000511 VERIFICATION SUITE (REVISED)")
print("=" * 84)

# =============================================================================
# MODULE 1: Audit of Emin (2018) & Established Bound/Exciton-Polaron Screening
#           (Haken 1956, Platzman 1962, Pollmann & Buttner 1977)
# =============================================================================
print("\n[MODULE 1] Audit of Emin (2018) & Established Bound/Exciton-Polaron Screening")

def f_exact(s):
    """Exact Gauss-theorem evaluation of Emin (2018) Eqs. (6)+(9) for s > 2."""
    return 1.0 - 1.0/s - 1.0/(2.0*(s**2 - 1.0)) + (1.0/(8.0*s))*np.log(((s + 1.0)/(s - 1.0))**2)

def I5_emin_num(s):
    """5th term integral in Emin (2018) Eq. (12)."""
    integrand = lambda u: (1.0/(2.0*u + s)**2) * ((1.0 - 2.0*u**2 - s*u)/np.sqrt(1.0 + 2.0*s*u + s**2) - 1.0)
    val, _ = integrate.quad(integrand, -1.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    return val

def f_emin_eq12(s):
    """Verbatim Emin (2018) Eq. (12)."""
    return (1.0 - 1.0/(2.0*(s**2 - 1.0)) + (1.0/(8.0*s))*np.log(((s + 1.0)/(s - 1.0))**2)
            + 4.0/(s**2 - 4.0) + I5_emin_num(s))

def f_emin_closed(s):
    """Exact closed form of Emin (2018) Eq. (12) using I5(s) = -2/[s(s+2)]."""
    return 1.0 - 1.0/(2.0*(s**2 - 1.0)) + (1.0/(8.0*s))*np.log(((s + 1.0)/(s - 1.0))**2) + 2.0/(s*(s - 2.0))

def emin_eq9_direct_cylindrical(S, Rp, Rm):
    """Direct 2D cylindrical quadrature of Emin (2018) Eq. (9) outside spheres B_+, B_-."""
    def rad_int(z, rmin):
        a = z - 0.5 * S
        b = z + 0.5 * S
        scale = max(1.0, z*z)
        rmin2 = rmin * rmin
        def g(t):
            u = rmin2 + scale * t
            d1 = u + a*a
            d2 = u + b*b
            s1 = np.sqrt(d1)
            s2 = np.sqrt(d2)
            diff_inv32 = (b*b - a*a) * (d2*d2 + d1*d2 + d1*d1) / ((s1*s2)**3 * (d1*s1 + d2*s2))
            Er2 = u * (diff_inv32**2)
            Ez = (a - b) / (d1 * s1) + b * diff_inv32
            return np.pi * scale * (Er2 + Ez*Ez)
        val, _ = integrate.quad(g, 0.0, np.inf, epsabs=1e-13, epsrel=1e-12, limit=200)
        return val

    z1_lo = 0.5*S + Rp
    z2_lo = 0.5*S - Rp
    z4_hi = -0.5*S + Rm
    z4_lo = -0.5*S - Rm

    I1, _ = integrate.quad(lambda z: rad_int(z, 0.0), z1_lo, np.inf, epsabs=1e-10, epsrel=1e-10)
    I2, _ = integrate.quad(lambda z: rad_int(z, np.sqrt(max(0.0, Rp*Rp - (z - 0.5*S)**2))), z2_lo, z1_lo, epsabs=1e-10, epsrel=1e-10)
    I3, _ = integrate.quad(lambda z: rad_int(z, 0.0), z4_hi, z2_lo, epsabs=1e-10, epsrel=1e-10)
    I4, _ = integrate.quad(lambda z: rad_int(z, np.sqrt(max(0.0, Rm*Rm - (z + 0.5*S)**2))), z4_lo, z4_hi, epsabs=1e-10, epsrel=1e-10)
    I5, _ = integrate.quad(lambda z: rad_int(z, 0.0), -np.inf, z4_lo, epsabs=1e-10, epsrel=1e-10)
    return (I1 + I2 + I3 + I4 + I5) / (4.0 * np.pi)

# 1A. Verify exact closed form of I5(s), exact direct quadrature vs f_exact(s), and exact 1/(s-2) error
print("1A. Equal radii (R+ = R- = 1): direct 2D quadrature of Emin Eq. (9) vs f_exact(s) vs Emin Eq. (12):")
for s in [2.5, 3.0, 5.0, 10.0, 20.0]:
    i5_n = I5_emin_num(s)
    i5_c = -2.0 / (s * (s + 2.0))
    fe = f_exact(s)
    fm = f_emin_eq12(s)
    fmc = f_emin_closed(s)
    I_dir = emin_eq9_direct_cylindrical(s, 1.0, 1.0)
    f_dir = 0.5 * I_dir
    diff = fm - fe
    err_target = 1.0 / (s - 2.0)
    assert abs(i5_n - i5_c) < 1e-13
    assert abs(fm - fmc) < 1e-13
    assert abs(f_dir - fe) < 1e-8
    assert abs(diff - err_target) < 1e-13
    print(f"    s={s:4.1f}: f_exact={fe:9.6f}, f_dir-f_exact={f_dir-fe:+.2e}, "
          f"f_Emin={fm:9.6f}, f_Emin-f_exact={diff:9.6f} == 1/(s-2)")

# 1B. Verify Region (3) cross-term radial integral vanishes identically for |z| < S/2
def cross_rad_int(S, z):
    a = z - 0.5 * S
    b = z + 0.5 * S
    integrand = lambda u: (u + a*b) / (((u + a*a)*(u + b*b))**1.5)
    val, _ = integrate.quad(integrand, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12, limit=300)
    return val

for z_in in [-1.2, -0.3, 0.0, 0.7]:
    assert abs(cross_rad_int(5.0, z_in)) < 1e-11
for z_out in [3.5, 6.0]:
    assert abs(cross_rad_int(5.0, z_out) - 1.0 / (z_out**2)) < 1e-11
print("1B. Verified Region (3) cross-term radial integral == 0 identically (|z|<S/2) and == 1/z^2 for |z|>S/2.")

# 1C. Unequal radii check
I_uneq_dir = emin_eq9_direct_cylindrical(6.0, 1.0, 2.5)
I_uneq_exact = f_exact(6.0/1.0)/1.0 + f_exact(6.0/2.5)/2.5
assert abs(I_uneq_dir - I_uneq_exact) < 1e-8
print(f"1C. Unequal radii (R+=1.0, R-=2.5, S=6.0): direct={I_uneq_dir:.8f}, exact={I_uneq_exact:.8f}, diff={I_uneq_dir-I_uneq_exact:+.2e}")

# 1D. Spherical dipole integral check (Emin Eq. 17 omitted factor 1/3)
dip_ang, _ = integrate.quad(lambda mu: 2.0*np.pi*(1.0 + 3.0*mu*mu), -1.0, 1.0)
dip_rad, _ = integrate.quad(lambda r: r**(-4), 1.0, np.inf)
assert abs(dip_ang * dip_rad - 8.0*np.pi/3.0) < 1e-14
print("1D. Verified spherical dipole integral = (8*pi/3) S^2/R_m^3 (Emin Eq. 17 omitted factor 1/3).")

# 1E. Adiabatic Frohlich-Pekar screening cancellation & Platzman (1962) bound-polaron limit
def J12_gauss(S, R1, R2):
    Rtot = np.sqrt(R1*R1 + R2*R2)
    if S < 1e-12:
        return 2.0 / (np.sqrt(np.pi) * Rtot)
    return special.erf(S / Rtot) / S

def J12_1s_same(S, a):
    x = 2.0 * S / a
    if x < 1e-6:
        return (5.0 / (8.0 * a)) * (1.0 - (x*x)/15.0)
    return (1.0 / S) * (1.0 - np.exp(-x) * (1.0 + (11.0/16.0)*x + (3.0/16.0)*x*x + (1.0/48.0)*x**3))

for eps_s_test in [24.1, 33.5, 1000.0]:
    ei_t = 4.5
    gamma_t = 1.0/ei_t - 1.0/eps_s_test
    S_grid = np.linspace(0.0, 200.0, 2001)
    U_tot = np.array([-J12_gauss(S, 26.8, 25.3)/ei_t + gamma_t*J12_gauss(S, 26.8, 25.3) for S in S_grid])
    U_stat = np.array([-J12_gauss(S, 26.8, 25.3)/eps_s_test for S in S_grid])
    assert np.max(np.abs(U_tot - U_stat)) < 1e-15
    assert np.all(U_tot < 0.0) and np.all(np.diff(U_tot) >= -1e-15)
    U_1s = np.array([-J12_1s_same(S, 26.0)/eps_s_test for S in S_grid])
    assert np.all(U_1s < 0.0) and np.all(np.diff(U_1s) >= -1e-15)

ei_m, es_m, mb_m = 4.5, 24.1, 0.12
gamma_m = 1.0/ei_m - 1.0/es_m
c_free = (5.0/16.0) * gamma_m
c_bound = (5.0/16.0) * gamma_m + 1.0/es_m
a_LP_free = bohr_m / (mb_m * c_free) * 1e10
a_LP_bound = bohr_m / (mb_m * c_bound) * 1e10
E_LP_free_meV = -Ry_eV * mb_m * (c_free**2) * 1e3
E_LP_bound_meV = -Ry_eV * mb_m * (c_bound**2) * 1e3
assert a_LP_bound < a_LP_free and E_LP_bound_meV < E_LP_free_meV
print(f"1E. Verified adiabatic Frohlich-Pekar screening cancellation (eps_s in {{24.1, 33.5, 1000}}, all S>=0).")
print(f"    1s Pekar bound polaron (+e defect, MAPbI3-e): a_free={a_LP_free:.1f} A -> a_bound={a_LP_bound:.1f} A, "
      f"E_free={E_LP_free_meV:.2f} -> E_bound={E_LP_bound_meV:.2f} meV.")

# 1F. Pollmann & Buttner (1977) exciton-polaron potential: exact Fourier identity & 1s ground state
me_f, mh_f = 0.12, 0.15
hw_f_eV = h_planck * 2.25e12 / eV_to_J
le_f = np.sqrt(hbar**2 / (2.0 * me_f * m0 * hw_f_eV * eV_to_J)) * 1e10  # 58.36 A
lh_f = np.sqrt(hbar**2 / (2.0 * mh_f * m0 * hw_f_eV * eV_to_J)) * 1e10  # 52.20 A
max_pb_fourier_err = 0.0
for r_chk in [5.0, 20.0, 50.0, 150.0]:
    q0 = 1e-4
    def f_dir(q):
        Ae = 1.0 / (1.0 + (le_f*q)**2)
        Ah = 1.0 / (1.0 + (lh_f*q)**2)
        return (Ae + Ah - Ae*Ah) * (r_chk if q == 0.0 else np.sin(q*r_chk)/q)
    v_lo, _ = integrate.quad(f_dir, 0.0, q0, epsabs=1e-13, epsrel=1e-13)
    def f_q(q):
        Ae = 1.0 / (1.0 + (le_f*q)**2)
        Ah = 1.0 / (1.0 + (lh_f*q)**2)
        return (Ae + Ah - Ae*Ah) / q
    v_hi, _ = integrate.quad(f_q, q0, 50.0, weight="sin", wvar=r_chk, limit=500, epsabs=1e-11, epsrel=1e-11)
    num = (2.0 / np.pi) * (v_lo + v_hi)
    ana = 1.0 - (mh_f/(mh_f - me_f))*np.exp(-r_chk/lh_f) + (me_f/(mh_f - me_f))*np.exp(-r_chk/le_f)
    max_pb_fourier_err = max(max_pb_fourier_err, abs(num - ana))
assert max_pb_fourier_err < 1e-9

def solve_radial_1s(V_func, mu_rel, rmax_A=800.0, N=6000):
    dr = rmax_A / (N + 1)
    r_A = np.arange(1, N + 1) * dr
    c = (hbar**2 / (2.0 * mu_rel * m0)) / (eV_to_J * 1e-20)
    diag = np.full(N, 2.0 * c / dr**2) + V_func(r_A)
    off = np.full(N - 1, -c / dr**2)
    evals, evecs = linalg.eigh_tridiagonal(diag, off, select="i", select_range=(0, 1))
    u = evecs[:, 0]
    u /= np.sqrt(np.sum(u**2) * dr)
    return evals[0] * 1e3, np.sum(r_A * u**2) * dr

mu_b_f = me_f * mh_f / (me_f + mh_f)
V_PB_f = lambda r: -e2_4pieps0_eV_A / r * (1.0/es_m + gamma_m * (mh_f*np.exp(-r/lh_f) - me_f*np.exp(-r/le_f))/(mh_f - me_f))
V_H_f  = lambda r: -e2_4pieps0_eV_A / r * (1.0/es_m + 0.5*gamma_m * (np.exp(-r/le_f) + np.exp(-r/lh_f)))
V_st_f = lambda r: -e2_4pieps0_eV_A / (es_m * r)
V_in_f = lambda r: -e2_4pieps0_eV_A / (ei_m * r)

r_grid_chk = np.logspace(-1, 4, 5000)
assert np.all(V_PB_f(r_grid_chk) < 0.0) and np.all(V_H_f(r_grid_chk) < 0.0)
assert np.all(np.diff(V_PB_f(r_grid_chk)) > 0.0) and np.all(np.diff(V_H_f(r_grid_chk)) > 0.0)
pb_over_min = float(np.min(V_PB_f(r_grid_chk) / V_st_f(r_grid_chk)))
r_pb_over = np.log(mh_f / me_f) / (1.0/lh_f - 1.0/le_f)
# Verify Platzman (1962) fixed-defect limit (m_h -> inf) of Pollmann-Buttner potential -> -e^2/(eps_s r)
mh_inf = 1e6
lh_inf = np.sqrt(hbar**2 / (2.0 * mh_inf * m0 * hw_f_eV * eV_to_J)) * 1e10
V_PB_fixed = lambda r: -e2_4pieps0_eV_A / r * (1.0/es_m + gamma_m * (mh_inf*np.exp(-r/lh_inf) - me_f*np.exp(-r/le_f))/(mh_inf - me_f))
r_fixed_chk = np.linspace(1.0, 200.0, 200)
assert np.max(np.abs((V_PB_fixed(r_fixed_chk) - V_st_f(r_fixed_chk)) / V_st_f(r_fixed_chk))) < 1e-5
E1_PB_f, r1_PB_f = solve_radial_1s(V_PB_f, mu_b_f)
E1_H_f,  r1_H_f  = solve_radial_1s(V_H_f,  mu_b_f)
E1_st_f, r1_st_f = solve_radial_1s(V_st_f, mu_b_f, rmax_A=1200.0)
E1_in_f, r1_in_f = solve_radial_1s(V_in_f, mu_b_f, rmax_A=400.0)
# Benchmark pure eps_inf 1s against exact hydrogenic formula
E1_in_exact = -Ry_eV * mu_b_f / (ei_m**2) * 1e3
assert abs(E1_in_f - E1_in_exact) < 0.02
print(f"1F. Pollmann-Buttner (1977) & Haken (1956) verification (Frost MAPbI3, l_e={le_f:.1f} A, l_h={lh_f:.1f} A):")
print(f"    PB 3D Fourier identity max error = {max_pb_fourier_err:.2e}; V_PB(r)<0 and dV_PB/dr>0 everywhere (zero barrier; mild overscreening V_PB/V_stat>={pb_over_min:.3f} for r>{r_pb_over:.1f} A).")
print(f"    1s exciton ground state (bare mu_b): PB E_1s={E1_PB_f:.2f} meV (<r>={r1_PB_f:.1f} A), "
      f"Haken(mu_b) E_1s={E1_H_f:.2f} meV (<r>={r1_H_f:.1f} A), "
      f"static E_1s={E1_st_f:.2f} meV (<r>={r1_st_f:.1f} A), eps_inf E_1s={E1_in_f:.2f} meV (<r>={r1_in_f:.1f} A).")

# =============================================================================
# MODULE 2: Finite-Temperature Feynman-Osaka Polaron Solutions (9 Materials)
# =============================================================================
print("\n[MODULE 2] Finite-Temperature Feynman-Osaka Polaron Solutions (Frost 2017 Table I/II)")

frost_materials = [
    # name,      eps_inf, eps_s, f_THz, mb,    a_pub, muK_pub, muH_pub, dM_pub, v_pub, w_pub, rf_pub
    ("MAPbI3-e", 4.5,     24.1,  2.25,  0.12,  2.39,  197,     136,     0.37,   19.9,  17.0,  26.8),
    ("MAPbI3-h", 4.5,     24.1,  2.25,  0.15,  2.68,  133,      94,     0.43,   20.1,  16.8,  25.3),
    ("CsPbI3",   6.1,     18.1,  2.57,  0.12,  1.35,  389,     258,     0.21,   16.5,  15.1,  39.6),
    ("MAPbI3-S", 5.0,     33.5,  3.38,  0.104, 1.71,  272,     195,     0.31,   13.2,  11.5,  43.1),
    ("MAPbBr3",  4.7,     32.3,  4.47,  0.117, 1.69,  212,     157,     0.36,   10.1,   8.7,  53.6),
    ("MAPbCl3",  4.0,     29.8,  6.42,  0.20,  2.19,   73,      57,     0.62,    7.6,   6.0,  61.4),
    ("CsSnI3",   6.05,    48.2,  4.56,  0.069, 1.02,  703,     487,     0.20,   9.64,  8.81,  70.0),
    ("CsSnBr3",  5.35,    32.4,  5.48,  0.082, 1.09,  511,     356,     0.24,   8.14,  7.32,  77.7),
    ("CsSnCl3",  4.80,    29.4,  7.28,  0.140, 1.39,  212,     147,     0.36,   6.51,  5.59,  85.4),
]

def frohlich_alpha(eps_inf, eps_s, f_THz, mb_rel):
    omega = 2.0 * np.pi * f_THz * 1e12
    mb = mb_rel * m0
    return (1.0 / (4.0 * np.pi * eps0_vac)) * 0.5 * (1.0/eps_inf - 1.0/eps_s) * (e_charge**2 / (hbar * omega)) * np.sqrt(2.0 * mb * omega / hbar)

def osaka_ABC(v, w, alpha, beta):
    def log_sinh(x):
        return (x - np.log(2.0)) if x > 30.0 else np.log(np.sinh(x))
    A = (3.0 / beta) * (np.log(v / w) - 0.5 * np.log(2.0 * np.pi * beta)
                        - (log_sinh(0.5 * v * beta) - log_sinh(0.5 * w * beta)))
    tmax = np.sqrt(0.5 * beta)
    inv_1m = 1.0 / (-np.expm1(-v * beta))
    denom_pref = np.sqrt(np.pi) * np.expm1(beta)
    def b_integrand(t):
        if t == 0.0:
            return (np.exp(beta) + 1.0) * (2.0 / v)
        x = t * t
        Y = inv_1m * (1.0 + np.exp(-v * beta) - np.exp(-v * x) - np.exp(v * (x - beta)))
        D = w * w * x * (1.0 - x / beta) + Y * (v * v - w * w) / v
        return 2.0 * t * (np.exp(beta - x) + np.exp(x)) / np.sqrt(D)
    B_int, _ = integrate.quad(b_integrand, 0.0, tmax, epsabs=1e-13, epsrel=1e-13, limit=100)
    B = (alpha * v / denom_pref) * B_int
    coth_vb2 = 1.0 / np.tanh(0.5 * v * beta) if 0.5 * v * beta < 30.0 else 1.0
    C = 0.75 * ((v * v - w * w) / v) * (coth_vb2 - 2.0 / (v * beta))
    F = -(A + B + C)
    F_free = (1.5 / beta) * np.log(2.0 * np.pi * beta)
    dF = F - F_free
    return A, B, C, F, dF

def solve_osaka(alpha, beta):
    def obj(p):
        w = np.exp(p[0])
        v = w + np.exp(p[1])
        return osaka_ABC(v, w, alpha, beta)[3]
    w0 = max(3.0, 5.0 / beta)
    dv0 = max(0.3, 0.1 * alpha * w0)
    res = optimize.minimize(obj, [np.log(w0), np.log(dv0)], method='Nelder-Mead',
                            options={'xatol': 1e-11, 'fatol': 1e-13, 'maxiter': 8000})
    res = optimize.minimize(obj, res.x, method='Powell', options={'xtol': 1e-10, 'ftol': 1e-13})
    w = np.exp(res.x[0])
    v = w + np.exp(res.x[1])
    A, B, C, F, dF = osaka_ABC(v, w, alpha, beta)
    return v, w, A, B, C, F, dF

def solve_feynman_T0(alpha):
    def E_T0(v, w):
        def integrand(s):
            if s == 0.0:
                return 2.0 / v
            t = s * s
            D = w * w * t + ((v * v - w * w) / v) * (-np.expm1(-v * t))
            return 2.0 * s * np.exp(-t) / np.sqrt(D)
        val, _ = integrate.quad(integrand, 0.0, 12.0, epsabs=1e-12, epsrel=1e-12, limit=200)
        return 0.75 * (v - w)**2 / v - (alpha * v / np.sqrt(np.pi)) * val
    res = optimize.minimize(lambda p: E_T0(np.exp(p[0]) + np.exp(p[1]), np.exp(p[0])),
                            [np.log(2.5), np.log(0.5)], method='Nelder-Mead',
                            options={'xatol': 1e-10, 'fatol': 1e-12, 'maxiter': 5000})
    w = np.exp(res.x[0])
    v = w + np.exp(res.x[1])
    return v, w, E_T0(v, w)

def hellwarth_mobility(v, w, alpha, beta, f_THz, mb_rel):
    omega = 2.0 * np.pi * f_THz * 1e12
    mb = mb_rel * m0
    a2 = (0.5 * beta)**2 + ((v*v - w*w)/(w*w * v)) * beta / np.tanh(0.5 * beta * v)
    b = ((v*v - w*w)/(w*w * v)) * beta / np.sinh(0.5 * beta * v)
    K_num, _ = integrate.quad(lambda u: np.cos(u) / (u*u + a2 - b*np.cos(v*u))**1.5,
                              0.0, 80.0, epsabs=1e-11, epsrel=1e-11, limit=500)
    muH_cm2 = ((w/v)**3) * (3.0 * e_charge / mb) * (np.sqrt(np.pi) * np.sinh(0.5*beta) / (omega * alpha * beta**2.5)) / K_num * 1e4
    muK_cm2 = ((w/v)**3) * (e_charge / (2.0 * mb)) * (np.exp(beta) / (omega * alpha)) * np.exp((v*v - w*w)/(w*w * v)) * 1e4
    return muH_cm2, muK_cm2

def osaka_internal_energy(v, w, alpha, beta):
    eps = 1e-5 * beta
    _, _, _, _, dFp = osaka_ABC(v, w, alpha, beta + eps)
    _, _, _, _, dFm = osaka_ABC(v, w, alpha, beta - eps)
    return ((beta + eps) * dFp - (beta - eps) * dFm) / (2.0 * eps)

print(f"{'Material':<9} {'alpha':>5} {'hw':>5} {'dM':>5} {'muH':>5} {'Ep0':>6} {'Ep0np':>5} {'dF_tot':>7} {'dF_prt':>7} {'dF_np':>6} {'e^-Ep':>6} {'e^-a/2':>6} {'prod':>6}")
polaron_results = {}
for name, ei, es, fTHz, mb, a_pub, muK_pub, muH_pub, dM_pub, v_pub, w_pub, rf_pub in frost_materials:
    alpha = frohlich_alpha(ei, es, fTHz, mb)
    hw_meV = h_planck * fTHz * 1e12 / eV_to_J * 1e3
    omega = 2.0 * np.pi * fTHz * 1e12
    beta = hw_meV / kBT_meV
    v, w, A, B, C, F, dF = solve_osaka(alpha, beta)
    dM = (v*v - w*w) / (w*w)
    muH, muK = hellwarth_mobility(v, w, alpha, beta, fTHz, mb)
    v0, w0, E0 = solve_feynman_T0(alpha)
    Ep0_meV = -E0 * hw_meV
    Ep0_np_meV = Ep0_meV - alpha * hw_meV  # Non-perturbative T=0 excess beyond -alpha*hw_LO
    dF_tot_meV = dF * hw_meV
    B_pert = alpha * np.sqrt(np.pi * beta / 4.0) * special.iv(0, 0.5 * beta) / np.sinh(0.5 * beta)
    _, B_num_pert, _, _, _ = osaka_ABC(w + 1e-6, w, alpha, beta)
    assert abs(B_pert - B_num_pert) < 1e-5
    dF_pert_meV = -B_pert * hw_meV
    dF_np_meV = dF_tot_meV - dF_pert_meV
    dU_meV = osaka_internal_energy(v, w, alpha, beta) * hw_meV
    Ep_LP_meV = 0.10851 * alpha**2 * hw_meV
    r_F_A = np.sqrt(hbar / (2.0 * mb * m0 * omega)) * 1e10
    boltz = np.exp(-Ep0_meV / kBT_meV)
    z_llp = np.exp(-0.5 * alpha)
    prod = boltz * z_llp
    assert abs(alpha - a_pub) < 0.02
    assert abs(muH - muH_pub) / muH_pub < 0.015
    assert abs(muK - muK_pub) / muK_pub < 0.015
    assert abs(dM - dM_pub) < 0.015
    polaron_results[name] = dict(
        ei=ei, es=es, fTHz=fTHz, hw_meV=hw_meV, mb=mb, alpha=alpha,
        v=v, w=w, dM=dM, mp=mb*(1.0+dM), muH=muH, muK=muK,
        Ep0_meV=Ep0_meV, Ep0_np_meV=Ep0_np_meV, dF_tot_meV=dF_tot_meV,
        dF_pert_meV=dF_pert_meV, dF_np_meV=dF_np_meV, dU_meV=dU_meV,
        Ep_LP_meV=Ep_LP_meV, r_F_A=r_F_A, boltz=boltz, z_llp=z_llp, prod=prod
    )
    print(f"{name:<9} {alpha:5.2f} {hw_meV:5.2f} {dM:5.2f} {muH:5.1f} {Ep0_meV:6.2f} {Ep0_np_meV:5.2f} "
          f"{dF_tot_meV:7.2f} {dF_pert_meV:7.2f} {dF_np_meV:6.2f} {boltz:6.3f} {z_llp:6.3f} {prod:6.3f}")

p_me = polaron_results["MAPbI3-e"]
p_mh = polaron_results["MAPbI3-h"]
all_pert_pct = [100.0 * p['dF_pert_meV'] / p['dF_tot_meV'] for p in polaron_results.values()]
all_dFnp = [abs(p['dF_np_meV']) for p in polaron_results.values()]
ibr_names = [n for n in polaron_results if "Cl" not in n]
ibr_pert_pct = [100.0 * polaron_results[n]['dF_pert_meV'] / polaron_results[n]['dF_tot_meV'] for n in ibr_names]
ibr_dFnp = [abs(polaron_results[n]['dF_np_meV']) for n in ibr_names]
assert min(all_pert_pct) > 97.2 and max(all_pert_pct) < 99.1
assert min(ibr_pert_pct) > 98.0 and max(ibr_pert_pct) < 99.1
print("    All 9 Frost (2017) Table II benchmarks reproduced within <1.5%!")
print(f"    Perturbative Fan-Migdal fraction of dF_tot(300K): "
      f"{100*p_me['dF_pert_meV']/p_me['dF_tot_meV']:.2f}% (MAPbI3-e), "
      f"{100*p_mh['dF_pert_meV']/p_mh['dF_tot_meV']:.2f}% (MAPbI3-h); "
      f"all 9: {min(all_pert_pct):.2f}%-{max(all_pert_pct):.2f}% (|dF_np|={min(all_dFnp):.2f}-{max(all_dFnp):.2f} meV); "
      f"I/Br only: {min(ibr_pert_pct):.2f}%-{max(ibr_pert_pct):.2f}% (|dF_np|={min(ibr_dFnp):.2f}-{max(ibr_dFnp):.2f} meV).")
print(f"    Perturbative fraction of T=0 Ep0 (-alpha*hw_LO):  "
      f"{100*(p_me['alpha']*p_me['hw_meV'])/p_me['Ep0_meV']:.2f}% (MAPbI3-e, np={p_me['Ep0_np_meV']:.2f} meV), "
      f"{100*(p_mh['alpha']*p_mh['hw_meV'])/p_mh['Ep0_meV']:.2f}% (MAPbI3-h, np={p_mh['Ep0_np_meV']:.2f} meV).")
print(f"    MAPbI3-e thermodynamics: dU={p_me['dU_meV']:.2f} meV, -TdS={p_me['dF_tot_meV']-p_me['dU_meV']:.2f} meV, "
      f"3*Ep_LP={3*p_me['Ep_LP_meV']:.2f} meV (e) / {3*p_mh['Ep_LP_meV']:.2f} meV (h).")

# =============================================================================
# MODULE 3: Model Estimates for SRH Defect Capture k1^pol / k1^bare
# =============================================================================
print("\n[MODULE 3] Model Estimates for SRH Defect Capture (k1^pol / k1^bare)")

# 3A. Exact numerical Sommerfeld factor (Turiansky et al. 2021 Nonrad Eqs. 17-19)
def sommerfeld_exact(Z, m_rel, eps_r, T=T_room):
    if Z == 0:
        return 1.0
    R_star_eV = Ry_eV * m_rel / (eps_r**2)
    c = 2.0 * np.pi * abs(Z) * np.sqrt(R_star_eV / (kB_eV * T))
    if Z < 0:
        def f(x):
            u = c / x
            return (4.0 / np.sqrt(np.pi)) * x*x * np.exp(-x*x) * (u / (-np.expm1(-u)) if u < 500.0 else u)
    else:
        def f(x):
            u = c / x
            if u > 500.0:
                return 0.0
            return (4.0 / np.sqrt(np.pi)) * x*x * np.exp(-x*x) * (u / np.expm1(u))
    val, _ = integrate.quad(f, 0.0, 15.0, epsabs=1e-12, epsrel=1e-12, limit=200)
    return val

R_star_K = Ry_eV * 0.2 / (33.5**2)
sa_K_asymp = 4.0 * np.sqrt(np.pi * R_star_K / kBT_eV)
sa_K_exact = sommerfeld_exact(-1, 0.2, 33.5, T_room)
assert abs(R_star_K*1e3 - 2.425) < 0.01 and abs(sa_K_asymp - 2.171) < 0.01
print(f"3A. Kirchartz (2018) Table I benchmark: R*={R_star_K*1e3:.3f} meV (pub 2.4), s_a(asymp)={sa_K_asymp:.3f} (pub 2.2), s_a(exact)={sa_K_exact:.3f}")

print(f"    {'Material':<9} {'s(-1,b)':>8} {'s(-1,p)':>8} {'s(-1)p/b':>8} {'s(-2)p/b':>8} {'s(+1)p/b':>8}")
for name in ["MAPbI3-e", "MAPbI3-h", "CsPbI3", "MAPbI3-S", "MAPbBr3", "MAPbCl3", "CsSnI3"]:
    p = polaron_results[name]
    sm1_b = sommerfeld_exact(-1, p['mb'], p['es'])
    sm1_p = sommerfeld_exact(-1, p['mp'], p['es'])
    sm2_b = sommerfeld_exact(-2, p['mb'], p['es'])
    sm2_p = sommerfeld_exact(-2, p['mp'], p['es'])
    sp1_b = sommerfeld_exact(+1, p['mb'], p['es'])
    sp1_p = sommerfeld_exact(+1, p['mp'], p['es'])
    assert sm1_p > sm1_b and sm2_p > sm2_b and sp1_p < sp1_b
    p['s_m1_ratio'] = sm1_p / sm1_b
    p['s_p1_ratio'] = sp1_p / sp1_b
    print(f"    {name:<9} {sm1_b:8.3f} {sm1_p:8.3f} {sm1_p/sm1_b:8.3f} {sm2_p/sm2_b:8.3f} {sp1_p/sp1_b:8.3f}")

# 3B. Exact 1D radial Schrodinger s-wave enhancement for Haken (defect) & Pollmann-Buttner / Haken (e-h)
def swave_haken_defect(m_rel, eps_inf, eps_s, r_p_m, E_eV, Z=1):
    m = m_rel * m0
    k = np.sqrt(2.0 * m * E_eV * eV_to_J) / hbar
    R_star_s = Ry_eV * m_rel / (eps_s**2)
    eta_s = Z * np.sqrt(R_star_s / E_eV)
    eta_dyn = 0.5 * Z * (eps_s / eps_inf - 1.0) * eta_s
    lam = k * r_p_m
    eta_tot = eta_s + eta_dyn
    rho0 = 1e-5
    u0 = rho0 * (1.0 - eta_tot * rho0)
    up0 = 1.0 - 2.0 * eta_tot * rho0
    rho_max = max(60.0, 25.0 * lam, 25.0 * eta_s)
    def rhs(rho, y):
        return [y[1], -(1.0 + (2.0 * eta_s + 2.0 * eta_dyn * np.exp(-rho / lam)) / rho) * y[0]]
    sol = integrate.solve_ivp(rhs, [rho0, rho_max], [u0, up0], method='DOP853', rtol=1e-9, atol=1e-11)
    rho = sol.t[-1]
    u, up = sol.y[0, -1], sol.y[1, -1]
    p_loc = np.sqrt(1.0 + 2.0 * eta_s / rho)
    dp_loc = -eta_s / (rho**2 * p_loc)
    A2 = p_loc * u*u + (up + 0.5 * u * dp_loc / p_loc)**2 / p_loc
    return 1.0 / A2

def swave_eh_dyn(mu_rel, eps_inf, eps_s, le_m, lh_m, me_r, mh_r, E_eV, mode="PB"):
    m = mu_rel * m0
    k = np.sqrt(2.0 * m * E_eV * eV_to_J) / hbar
    R_star_s = Ry_eV * mu_rel / (eps_s**2)
    eta_s = np.sqrt(R_star_s / E_eV)
    eta_ex = (eps_s / eps_inf - 1.0) * eta_s
    lam_e, lam_h = k * le_m, k * lh_m
    eta_tot = eta_s + eta_ex
    rho0 = 1e-5
    u0 = rho0 * (1.0 - eta_tot * rho0)
    up0 = 1.0 - 2.0 * eta_tot * rho0
    rho_max = max(60.0, 25.0 * max(lam_e, lam_h), 25.0 * eta_s)
    dm = mh_r - me_r
    def f_dyn(rho):
        if mode == "PB":
            return (mh_r * np.exp(-rho / lam_h) - me_r * np.exp(-rho / lam_e)) / dm
        return 0.5 * (np.exp(-rho / lam_e) + np.exp(-rho / lam_h))
    def rhs(rho, y):
        return [y[1], -(1.0 + (2.0 * eta_s + 2.0 * eta_ex * f_dyn(rho)) / rho) * y[0]]
    sol = integrate.solve_ivp(rhs, [rho0, rho_max], [u0, up0], method='DOP853', rtol=1e-8, atol=1e-10)
    rho = sol.t[-1]
    u, up = sol.y[0, -1], sol.y[1, -1]
    p_loc = np.sqrt(1.0 + 2.0 * eta_s / rho)
    dp_loc = -eta_s / (rho**2 * p_loc)
    A2 = p_loc * u*u + (up + 0.5 * u * dp_loc / p_loc)**2 / p_loc
    return 1.0 / A2

eta_bench = np.sqrt((Ry_eV * p_me['mb'] / (p_me['es']**2)) / kBT_eV)
s_k_exact = (2.0*np.pi*eta_bench) / (-np.expm1(-2.0*np.pi*eta_bench))
s_k_num = swave_haken_defect(p_me['mb'], p_me['es'], p_me['es'], p_me['r_F_A']*1e-10, kBT_eV, Z=1)
assert abs(s_k_num - s_k_exact) / s_k_exact < 1e-5

def thermal_avg(fn):
    f = lambda x: (4.0/np.sqrt(np.pi)) * x*x * np.exp(-x*x) * fn(max(1e-6, x*x)*kBT_eV)
    return integrate.quad(f, 0.05, 5.0, epsabs=1e-3, epsrel=1e-3)[0]

s_stat_e = sommerfeld_exact(-1, p_me['mb'], p_me['es'])
s_hak_mb = thermal_avg(lambda E: swave_haken_defect(p_me['mb'], p_me['ei'], p_me['es'], p_me['r_F_A']*1e-10, E, Z=1))
s_hak_mp = thermal_avg(lambda E: swave_haken_defect(p_me['mp'], p_me['ei'], p_me['es'], p_me['r_F_A']*1e-10, E, Z=1))
s_stat_rad_b = sommerfeld_exact(-1, mu_b_f, p_me['es'])
s_pb_rad = thermal_avg(lambda E: swave_eh_dyn(mu_b_f, p_me['ei'], p_me['es'], le_f*1e-10, lh_f*1e-10, me_f, mh_f, E, "PB"))
s_hk_rad = thermal_avg(lambda E: swave_eh_dyn(mu_b_f, p_me['ei'], p_me['es'], le_f*1e-10, lh_f*1e-10, me_f, mh_f, E, "H"))
assert s_hak_mb > 2.5 * s_stat_e and s_hak_mp > s_hak_mb and s_pb_rad > 4.0 * s_stat_rad_b
print(f"3B. Dynamic screening Sommerfeld enhancement (MAPbI3, benchmark err={abs(s_k_num-s_k_exact)/s_k_exact:.2e}):")
print(f"    +e defect (r_F={p_me['r_F_A']:.1f} A): s_stat(m_b)={s_stat_e:.3f}, s_Haken(m_b)={s_hak_mb:.3f} ({s_hak_mb/s_stat_e:.2f}x), s_Haken(m_p)={s_hak_mp:.3f} ({s_hak_mp/s_stat_e:.2f}x)")
print(f"    e-h pair (mu_b=0.067): s_stat={s_stat_rad_b:.3f}, s_Haken={s_hk_rad:.3f} ({s_hk_rad/s_stat_rad_b:.2f}x), s_PB={s_pb_rad:.3f} ({s_pb_rad/s_stat_rad_b:.2f}x)")

# 3C. Multiphonon capture: CORRECTED MARCUS REGIMES + Case A (calibrated) vs Case B (unrenormalized) + LO sideband convolution
Eph_K = 16.5e-3
a0_K = 6.3e-10
V0_K = a0_K**3
qD_K = (6.0 * np.pi**2)**(1.0/3.0) / a0_K
c_kin = (hbar**2 / (2.0 * amu_kg * 1e-20)) / eV_to_J

def ridley_I(a, b, c):
    if abs(b) < 1e-12:
        f = lambda x: (x**a) * (np.arctan(c * x)**2) / (c**2)
    else:
        f = lambda x: (x**a) * (np.sin(b * np.arctan(c * x))**2) / ((b * c)**2 * (1.0 + (c * x)**2)**b)
    val, _ = integrate.quad(f, 0.0, 1.0, epsabs=1e-12, epsrel=1e-12, limit=200)
    return val

def kirchartz_SHR(dE_eV, charge_sign, Eph_eV=Eph_K, eps_inf=5.0, eps_s=33.5, meff=0.2):
    a_star = bohr_m * eps_s / meff
    R_star = e_charge**2 / (8.0 * np.pi * eps0_vac * eps_s * a_star) / eV_to_J
    nu = np.sqrt(R_star / dE_eV)
    mu = charge_sign * nu
    c_arg = qD_K * a_star * nu / 2.0
    I_val = ridley_I(-2, 2.0 * mu, c_arg)
    return (3.0 / (2.0 * Eph_eV * eV_to_J)) * (e_charge**2 / (eps0_vac * V0_K * qD_K**2)) * (1.0/eps_inf - 1.0/eps_s) * I_val

S_pos_08 = kirchartz_SHR(0.80, +1)
S_neu_08 = kirchartz_SHR(0.80, 0)
S_neg_08 = kirchartz_SHR(0.80, -1)
assert 20.0 < S_pos_08 < 21.0 and 21.0 < S_neu_08 < 22.0 and 22.0 < S_neg_08 < 23.0
print(f"3C. Kirchartz (2018) Fig. 2a benchmark (dE=0.80 eV): S_HR(pos/neu/neg) = {S_pos_08:.2f} / {S_neu_08:.2f} / {S_neg_08:.2f}")

def huang_rhys_log_rate(dE_eV, S_HR, Eph_eV, T=T_room):
    p = dE_eV / Eph_eV
    y = Eph_eV / (2.0 * kB_eV * T)
    z = S_HR / np.sinh(y)
    ive_val = special.ive(p, z)
    if ive_val > 0 and np.isfinite(ive_val):
        return -S_HR * np.tanh(0.5 * y) + p * y + np.log(ive_val)
    x = z / p
    return p * (y + np.sqrt(1.0 + x*x) - x*np.cosh(y) - np.log((1.0 + np.sqrt(1.0 + x*x))/x)) - 0.5*np.log(2.0*np.pi*p*np.sqrt(1.0 + x*x))

# Exact finite-T LO-phonon sideband distribution W_m(S_pol = alpha/2, T=300 K)
hw_LO_eV = p_me["hw_meV"] * 1e-3
beta_LO = hw_LO_eV / kBT_eV
S_pol_e = 0.5 * p_me["alpha"]
S_pol_h = 0.5 * p_mh["alpha"]
m_grid = np.arange(-40, 41)
Wm_e = np.exp(-S_pol_e / np.tanh(0.5*beta_LO) + 0.5*m_grid*beta_LO) * special.iv(np.abs(m_grid), S_pol_e / np.sinh(0.5*beta_LO))
Wm_h = np.exp(-S_pol_h / np.tanh(0.5*beta_LO) + 0.5*m_grid*beta_LO) * special.iv(np.abs(m_grid), S_pol_h / np.sinh(0.5*beta_LO))
assert abs(np.sum(Wm_e) - 1.0) < 1e-10 and abs(np.sum(m_grid * Wm_e) - S_pol_e) < 1e-9
assert abs(np.sum(Wm_h) - 1.0) < 1e-10 and abs(np.sum(m_grid * Wm_h) - S_pol_h) < 1e-9
# Verify exact detailed balance W_{-m}/W_m = exp(-m*beta_LO) for m = 1..20 (emission m>0 favored over absorption m<0)
for m_chk in range(1, 21):
    idx_p = np.where(m_grid == m_chk)[0][0]
    idx_m = np.where(m_grid == -m_chk)[0][0]
    assert abs(Wm_e[idx_m] / Wm_e[idx_p] - np.exp(-m_chk * beta_LO)) < 1e-12
    assert abs(Wm_h[idx_m] / Wm_h[idx_p] - np.exp(-m_chk * beta_LO)) < 1e-12

Ep_e_eV = p_me["Ep0_meV"] * 1e-3
Ep_h_eV = p_mh["Ep0_meV"] * 1e-3
dF_np_e_eV = abs(p_me["dF_np_meV"]) * 1e-3
dF_np_h_eV = abs(p_mh["dF_np_meV"]) * 1e-3

def hr_conv_ratio(dE_eV, dE_shift_eV, S_val, Eph_eV, Wm_arr):
    lr0 = huang_rhys_log_rate(dE_eV, S_val, Eph_eV)
    r_shift = np.exp(huang_rhys_log_rate(dE_eV - dE_shift_eV, S_val, Eph_eV) - lr0)
    r_conv = sum(w * np.exp(huang_rhys_log_rate(dE_eV - dE_shift_eV - m*hw_LO_eV, S_val, Eph_eV) - lr0)
                 for m, w in zip(m_grid, Wm_arr) if dE_eV - dE_shift_eV - m*hw_LO_eV > 0.05)
    return r_shift, r_conv

print("    MARCUS INVERTED region (E_rel < dE, Q_c < 0; Kirchartz 2018 MAPbI3 traps):")
print(f"      {'dE(eV)':>6} {'E_rel':>6} {'CaseA(e)':>9} {'CaseA+cv':>9} {'CaseB(e)':>9} {'CaseB+cv':>9} {'CaseB(h)':>9}")
for dE in [0.40, 0.60, 0.80, 1.00, 1.20]:
    S_val = kirchartz_SHR(dE, +1)
    E_rel = S_val * Eph_K
    assert E_rel < dE  # Strictly Marcus INVERTED region!
    rAe, rAe_cv = hr_conv_ratio(dE, dF_np_e_eV, S_val, Eph_K, Wm_e)
    rBe, rBe_cv = hr_conv_ratio(dE, Ep_e_eV,    S_val, Eph_K, Wm_e)
    rBh, _      = hr_conv_ratio(dE, Ep_h_eV,    S_val, Eph_K, Wm_h)
    assert rAe > 1.0 and rBe > 1.0 and rBe_cv > rBe  # Accelerates in Marcus inverted region!
    print(f"      {dE:6.2f} {E_rel:6.3f} {rAe:8.3f}x {rAe_cv:8.3f}x {rBe:8.3f}x {rBe_cv:8.3f}x {rBh:8.3f}x")

# Exact 1D quantum vibrational overlap solver (Alkauskas / Turiansky Nonrad Eq. 1)
def make_quantum_1d_rate(V_i, V_f, Qmin, Qmax, Ngrid=1200, n_i=180, n_f=550, T=T_room, sigma_eV=0.015):
    Q = np.linspace(Qmin, Qmax, Ngrid)
    dQ = Q[1] - Q[0]
    diag = np.full(Ngrid, 2.0 * c_kin / (dQ*dQ))
    off = np.full(Ngrid - 1, -c_kin / (dQ*dQ))
    Vi_arr = V_i(Q)
    Vf_arr = V_f(Q)
    evals_i, evecs_i = linalg.eigh_tridiagonal(diag + Vi_arr, off, select='i', select_range=(0, n_i))
    evals_f, evecs_f = linalg.eigh_tridiagonal(diag + Vf_arr, off, select='i', select_range=(0, n_f))
    Q0 = Q[np.argmin(Vi_arr)]
    M2 = ((evecs_i.T * (Q - Q0)) @ evecs_f)**2
    weights = np.exp(-(evals_i - evals_i[0]) / (kB_eV * T))
    weights /= np.sum(weights)
    def rate(dE_val):
        diff = (evals_i[:, None] + dE_val) - evals_f[None, :]
        delta = np.exp(-0.5 * (diff / sigma_eV)**2) / (np.sqrt(2.0*np.pi) * sigma_eV)
        return np.sum(weights[:, None] * M2 * delta)
    return rate

def eval_1d_cases(rate_fn, dE0):
    r0 = rate_fn(dE0)
    rA = rate_fn(dE0 - dF_np_e_eV) / r0
    rB = rate_fn(dE0 - Ep_e_eV) / r0
    rA_cv = sum(w * rate_fn(dE0 - dF_np_e_eV - m*hw_LO_eV) for m, w in zip(m_grid, Wm_e)) / r0
    rB_cv = sum(w * rate_fn(dE0 - Ep_e_eV - m*hw_LO_eV) for m, w in zip(m_grid, Wm_e)) / r0
    return rA, rA_cv, rB, rB_cv

# Case 1 (MARCUS INVERTED): Kirchartz midgap harmonic (S=20.5, hw=16.5 meV, dE=0.80 eV, E_rel=0.338 eV < dE)
dQ_K = np.sqrt(4.0 * c_kin * S_pos_08 / Eph_K)
rfn_inv = make_quantum_1d_rate(
    lambda Q: (Eph_K**2/(4*c_kin))*Q**2,
    lambda Q: (Eph_K**2/(4*c_kin))*(Q - dQ_K)**2,
    -10.0, dQ_K + 10.0, Ngrid=800, n_i=80, n_f=150, sigma_eV=0.020
)
inv_A, inv_Acv, inv_B, inv_Bcv = eval_1d_cases(rfn_inv, 0.80)
assert inv_B > 1.4 and inv_Bcv > inv_B

# Case 2 (MARCUS NORMAL): Zhang et al. (2020) MAPbI3 I_i (+/0) (dE=0.48 eV, dQ=15 amu^1/2 A, hw=7/9 meV, E_rel=1.32/2.18 > dE)
Erel_z7 = ((7.0e-3)**2 / (4.0*c_kin)) * (15.0**2)
Erel_z9 = ((9.0e-3)**2 / (4.0*c_kin)) * (15.0**2)
assert Erel_z7 > 0.48 and Erel_z9 > 0.48  # Strictly Marcus NORMAL region!
rfn_z7 = make_quantum_1d_rate(
    lambda Q: ((7.0e-3)**2/(4*c_kin))*Q**2,
    lambda Q: ((7.0e-3)**2/(4*c_kin))*(Q - 15.0)**2,
    -12.0, 27.0, Ngrid=900, n_i=120, n_f=260, sigma_eV=0.015
)
rfn_z9 = make_quantum_1d_rate(
    lambda Q: ((9.0e-3)**2/(4*c_kin))*Q**2,
    lambda Q: ((9.0e-3)**2/(4*c_kin))*(Q - 15.0)**2,
    -12.0, 27.0, Ngrid=900, n_i=120, n_f=300, sigma_eV=0.015
)
z7_A, z7_Acv, z7_B, z7_Bcv = eval_1d_cases(rfn_z7, 0.48)
z9_A, z9_Acv, z9_B, z9_Bcv = eval_1d_cases(rfn_z9, 0.48)

# Case 3 (MARCUS NORMAL): Whalley et al. (2021) MAPbI3 I_i^OP (dQ=36, hw_i=4.7 meV, hw_f=6.6 meV, dE=1.70 eV, 0 < Qc < dQ)
def crossing_general(V_i, V_f, dE_eV, Q_lo, Q_hi):
    Qc = optimize.brentq(lambda Q: dE_eV + V_i(Q) - V_f(Q), Q_lo, Q_hi)
    return V_i(Qc), Qc

Vi_wh = lambda Q: ((4.7e-3)**2 / (4.0 * c_kin)) * Q**2
Vf_wh = lambda Q: ((6.6e-3)**2 / (4.0 * c_kin)) * (Q - 36.0)**2
Eb0_wh, Qc0_wh = crossing_general(Vi_wh, Vf_wh, 1.70, 0.0, 36.0)
Eb1_wh, Qc1_wh = crossing_general(Vi_wh, Vf_wh, 1.70 - Ep_e_eV, 0.0, 36.0)
assert 0.0 < Qc0_wh < 36.0 and Vf_wh(0.0) > 1.70  # Strictly Marcus NORMAL region!
eps_d = 1e-6
Ui_p = (Vi_wh(Qc0_wh + eps_d) - Vi_wh(Qc0_wh - eps_d)) / (2*eps_d)
Uf_p = (Vf_wh(Qc0_wh + eps_d) - Vf_wh(Qc0_wh - eps_d)) / (2*eps_d)
slope_wh_harm = Ui_p / (Ui_p - Uf_p)
Eb_tiny, _ = crossing_general(Vi_wh, Vf_wh, 1.70 - 1e-6, 0.0, 36.0)
assert abs(slope_wh_harm - (Eb_tiny - Eb0_wh)/1e-6) < 1e-6 and 0.0 < slope_wh_harm < 1.0

rfn_wh = make_quantum_1d_rate(Vi_wh, Vf_wh, -25.0, 65.0, Ngrid=1400, n_i=220, n_f=550, sigma_eV=0.015)
wh_A, wh_Acv, wh_B, wh_Bcv = eval_1d_cases(rfn_wh, 1.70)

# Case 4 (MARCUS NORMAL, anharmonic): Whalley (2021) I_i^OP softened PES calibrated to Eb = 148.0 meV
def solve_anharm_c():
    def err(c_a):
        Vi_a = lambda Q: ((4.7e-3)**2 / (4.0 * c_kin)) * Q**2 / (1.0 + c_a * Q**2)
        Vf_a = lambda Q: ((6.6e-3)**2 / (4.0 * c_kin)) * (Q - 36.0)**2 / (1.0 + c_a * (Q - 36.0)**2)
        Eb_a, _ = crossing_general(Vi_a, Vf_a, 1.70, 0.0, 36.0)
        return Eb_a - 0.148
    return optimize.brentq(err, 1e-5, 0.0021)

c_anh = solve_anharm_c()
Vi_anh = lambda Q: ((4.7e-3)**2 / (4.0 * c_kin)) * Q**2 / (1.0 + c_anh * Q**2)
Vf_anh = lambda Q: ((6.6e-3)**2 / (4.0 * c_kin)) * (Q - 36.0)**2 / (1.0 + c_anh * (Q - 36.0)**2)
Eb0_anh, Qc0_anh = crossing_general(Vi_anh, Vf_anh, 1.70, 0.0, 36.0)
EbA_anh, _ = crossing_general(Vi_anh, Vf_anh, 1.70 - dF_np_e_eV, 0.0, 36.0)
EbB_anh, _ = crossing_general(Vi_anh, Vf_anh, 1.70 - Ep_e_eV, 0.0, 36.0)
dEbA_anh = EbA_anh - Eb0_anh
dEbB_anh = EbB_anh - Eb0_anh
assert abs(Eb0_anh - 0.148) < 1e-6 and 0.0 < Qc0_anh < 36.0 and Vf_anh(0.0) > 1.70
assert 0.0 < dEbB_anh < Ep_e_eV
Ui_pa = (Vi_anh(Qc0_anh + eps_d) - Vi_anh(Qc0_anh - eps_d)) / (2*eps_d)
Uf_pa = (Vf_anh(Qc0_anh + eps_d) - Vf_anh(Qc0_anh - eps_d)) / (2*eps_d)
slope_wh_anh = Ui_pa / (Ui_pa - Uf_pa)
Eb_anh_tiny, _ = crossing_general(Vi_anh, Vf_anh, 1.70 - 1e-6, 0.0, 36.0)
assert abs(slope_wh_anh - (Eb_anh_tiny - Eb0_anh)/1e-6) < 1e-5 and 0.0 < slope_wh_anh < 1.0
arrh_anh_A = np.exp(-dEbA_anh / kBT_eV)
arrh_anh_B = np.exp(-dEbB_anh / kBT_eV)
# LO sideband convolution on anharmonic Arrhenius barrier
arrh_anh_A_cv = sum(w * np.exp(-(crossing_general(Vi_anh, Vf_anh, 1.70 - dF_np_e_eV - m*hw_LO_eV, 0.0, 36.0)[0] - Eb0_anh)/kBT_eV)
                    for m, w in zip(m_grid, Wm_e))
arrh_anh_B_cv = sum(w * np.exp(-(crossing_general(Vi_anh, Vf_anh, 1.70 - Ep_e_eV - m*hw_LO_eV, 0.0, 36.0)[0] - Eb0_anh)/kBT_eV)
                    for m, w in zip(m_grid, Wm_e))

print("    1D Quantum FD & Anharmonic Vibronic Ratios (Case A calibrated vs Case B unrenormalized, +/- LO conv):")
print(f"      [MARCUS INVERTED] Kirchartz midgap (S=20.5, E_rel=0.338<0.80): CaseA={inv_A:.3f}x (+cv {inv_Acv:.3f}x) | CaseB={inv_B:.3f}x (+cv {inv_Bcv:.3f}x)")
print(f"      [MARCUS NORMAL]   Zhang I_i hw=7meV (E_rel={Erel_z7:.2f}>0.48): CaseA={z7_A:.3f}x (+cv {z7_Acv:.3f}x) | CaseB={z7_B:.3f}x (+cv {z7_Bcv:.3f}x)")
print(f"      [MARCUS NORMAL]   Zhang I_i hw=9meV (E_rel={Erel_z9:.2f}>0.48): CaseA={z9_A:.3f}x (+cv {z9_Acv:.3f}x) | CaseB={z9_B:.3f}x (+cv {z9_Bcv:.3f}x)")
print(f"      [MARCUS NORMAL]   Whalley I_i^OP harm (dEb/dEp={slope_wh_harm:.3f}):  CaseA={wh_A:.3f}x (+cv {wh_Acv:.3f}x) | CaseB={wh_B:.3f}x (+cv {wh_Bcv:.3f}x)")
print(f"      [MARCUS NORMAL]   Whalley I_i^OP anharm (dEb/dEp={slope_wh_anh:.3f}, Vf(0)={Vf_anh(0.0):.2f} eV): "
      f"CaseA={arrh_anh_A:.3f}x (+cv {arrh_anh_A_cv:.3f}x) | CaseB={arrh_anh_B:.3f}x (+cv {arrh_anh_B_cv:.3f}x)")

# 3C-multi. Multi-mode ab initio LO-phonon sideband check (Schlipf, Ponce & Giustino 2018, arXiv:1808.08130 Eq. 2)
modes_hw_S = np.array([3.9, 13.0, 20.4]) * 1e-3  # Bending, Stretching, Libration (eV)
modes_g2_S = np.array([3.9, 98.9, 67.2])         # meV^2 A^-2
frac_alpha_S = modes_g2_S / (modes_hw_S * 1e3)**1.5
frac_alpha_S /= np.sum(frac_alpha_S)
hw_mean_S_eV = float(np.sum(frac_alpha_S * modes_hw_S))  # coupling-weighted mean 13.236 meV
assert abs(frac_alpha_S[0] - 0.1513) < 0.0005 and abs(frac_alpha_S[1] - 0.6307) < 0.0005 and abs(frac_alpha_S[2] - 0.2180) < 0.0005
assert abs(hw_mean_S_eV * 1e3 - 13.236) < 0.005

def build_3mode_lo_dist(alpha_tot):
    S_vec = 0.5 * alpha_tot * frac_alpha_S
    parts = []
    for s_nu, hw_nu, mmax in zip(S_vec, modes_hw_S, [18, 18, 14]):
        m_v = np.arange(-mmax, mmax + 1)
        b_v = hw_nu / kBT_eV
        w_v = np.exp(-s_nu / np.tanh(0.5 * b_v) + 0.5 * m_v * b_v) * special.iv(np.abs(m_v), s_nu / np.sinh(0.5 * b_v))
        parts.append((m_v * hw_nu, w_v))
    E12 = (parts[0][0][:, None] + parts[1][0][None, :]).ravel()
    W12 = (parts[0][1][:, None] * parts[1][1][None, :]).ravel()
    m12 = W12 > 1e-12
    E123 = (E12[m12, None] + parts[2][0][None, :]).ravel()
    W123 = (W12[m12, None] * parts[2][1][None, :]).ravel()
    m123 = W123 > 1e-11
    E_out, W_out = E123[m123], W123[m123]
    mean_ex = float(np.sum(S_vec * modes_hw_S))
    var_ex = float(np.sum(S_vec * (modes_hw_S**2) / np.tanh(0.5 * modes_hw_S / kBT_eV)))
    assert abs(np.sum(W_out) - 1.0) < 1e-8
    assert abs(np.sum(W_out * E_out) - mean_ex) < 1e-8
    assert abs(np.sum(W_out * (E_out - mean_ex)**2) - var_ex) < 1e-8
    return E_out, W_out, mean_ex, np.sqrt(var_ex)

E_3m_14, W_3m_14, mean_3m_14, std_3m_14 = build_3mode_lo_dist(1.40)
E_3m_24, W_3m_24, mean_3m_24, std_3m_24 = build_3mode_lo_dist(p_me["alpha"])
std_1m_F = float(np.sqrt(S_pol_e * (hw_LO_eV**2) / np.tanh(0.5 * beta_LO)))
# Exact T=0 Feynman & 300 K Osaka non-perturbative shift for Schlipf alpha=1.40 at coupling-weighted mean 13.236 meV
_, _, E0_sch = solve_feynman_T0(1.40)
Ep_sch_eV = -E0_sch * hw_mean_S_eV
beta_sch = hw_mean_S_eV / kBT_eV
_, _, _, _, _, _, dF_sch = solve_osaka(1.40, beta_sch)
B_pert_sch = 1.40 * np.sqrt(np.pi * beta_sch / 4.0) * special.iv(0, 0.5 * beta_sch) / np.sinh(0.5 * beta_sch)
dF_np_sch_eV = abs(dF_sch + B_pert_sch) * hw_mean_S_eV

def eval_3mode_spline(fn, dE0, is_log=False):
    grid = np.linspace(dE0 - 0.32, dE0 + 0.32, 129)
    vals = np.array([fn(x) for x in grid])
    cs = interpolate.CubicSpline(grid, vals if is_log else np.log(vals))
    # Verify spline accuracy at an off-grid test point
    x_test = dE0 - 0.0273
    v_ex = fn(x_test)
    if is_log:
        assert abs(cs(x_test) - v_ex) < 1e-8
        ref0 = fn(dE0)
    else:
        assert abs(np.exp(cs(x_test)) - v_ex) / v_ex < 1e-7
        ref0 = np.log(fn(dE0))
    r14A = float(np.sum(W_3m_14 * np.exp(cs(dE0 - dF_np_sch_eV - E_3m_14) - ref0)))
    r14B = float(np.sum(W_3m_14 * np.exp(cs(dE0 - Ep_sch_eV    - E_3m_14) - ref0)))
    r24A = float(np.sum(W_3m_24 * np.exp(cs(dE0 - dF_np_e_eV   - E_3m_24) - ref0)))
    r24B = float(np.sum(W_3m_24 * np.exp(cs(dE0 - Ep_e_eV      - E_3m_24) - ref0)))
    return r14A, r14B, r24A, r24B

m3_inv = eval_3mode_spline(rfn_inv, 0.80)
m3_z7  = eval_3mode_spline(rfn_z7,  0.48)
m3_z9  = eval_3mode_spline(rfn_z9,  0.48)
m3_wh  = eval_3mode_spline(rfn_wh,  1.70)
m3_anh = eval_3mode_spline(lambda x: -(crossing_general(Vi_anh, Vf_anh, x, 0.0, 36.0)[0] - Eb0_anh) / kBT_eV, 1.70, is_log=True)
assert m3_inv[0] > 1.2 and m3_inv[1] > 1.7 and m3_inv[2] > 1.4 and m3_inv[3] > 2.0  # Still accelerates Marcus inverted!
assert 0.80 < m3_z7[0] < 1.0 and 0.60 < m3_z7[1] < 0.85 and 0.80 < m3_anh[2] < 0.95 and 0.55 < m3_anh[3] < 0.70

print(f"    3-Mode Ab Initio LO Sideband Sensitivity (Schlipf 2018 Eq. 2: 3.9/13.0/20.4 meV, weights 15.1%/63.1%/21.8%, <hw>={hw_mean_S_eV*1e3:.2f} meV):")
print(f"      Widths: Frost 1-mode (9.31 meV, a=2.39) std={std_1m_F*1e3:.2f} meV | 3-mode Schlipf (a=1.40, Ep0={Ep_sch_eV*1e3:.2f}, dF_np={dF_np_sch_eV*1e3:.2f} meV) mean={mean_3m_14*1e3:.2f}, std={std_3m_14*1e3:.2f} meV | 3-mode (a=2.39) mean={mean_3m_24*1e3:.2f}, std={std_3m_24*1e3:.2f} meV")
print(f"      Kirchartz Inv (0.80 eV): Schlipf3m(a=1.40) A+cv={m3_inv[0]:.3f}x, B+cv={m3_inv[1]:.3f}x | 3m(a=2.39) A+cv={m3_inv[2]:.3f}x, B+cv={m3_inv[3]:.3f}x")
print(f"      Zhang I_i (7/9 meV):     Schlipf3m(a=1.40) A+cv={m3_z9[0]:.3f}-{m3_z7[0]:.3f}x, B+cv={m3_z9[1]:.3f}-{m3_z7[1]:.3f}x | 3m(a=2.39) A+cv={m3_z9[2]:.3f}-{m3_z7[2]:.3f}x, B+cv={m3_z9[3]:.3f}-{m3_z7[3]:.3f}x")
print(f"      Whalley harm / anharm:   Schlipf3m(a=1.40) A+cv={m3_wh[0]:.3f}/{m3_anh[0]:.3f}x, B+cv={m3_wh[1]:.3f}/{m3_anh[1]:.3f}x | 3m(a=2.39) A+cv={m3_wh[2]:.3f}/{m3_anh[2]:.3f}x, B+cv={m3_wh[3]:.3f}/{m3_anh[3]:.3f}x")

# 3D. Combined MAPbI3 I_i (+/0) rate-limiting C_n^+ model estimates AND heuristic sensitivity!
s_rat_e = p_me["s_m1_ratio"]
hak_rat_e = s_hak_mp / s_stat_e
tau_bare_Ii_ns = 1.0 / (1e15 * 0.7e-8) * 1e9  # 142.86 ns

# Case A (calibrated) combined
combA_stat_nocv_lo, combA_stat_nocv_hi = s_rat_e * z9_A, s_rat_e * z7_A
combA_stat_cv_lo,   combA_stat_cv_hi   = s_rat_e * z9_Acv, s_rat_e * z7_Acv
combA_hak_cv_lo,    combA_hak_cv_hi    = hak_rat_e * z9_Acv, hak_rat_e * z7_Acv
# Case B (unrenormalized) combined
combB_stat_nocv_lo, combB_stat_nocv_hi = s_rat_e * z9_B, s_rat_e * z7_B
combB_stat_cv_lo,   combB_stat_cv_hi   = s_rat_e * z9_Bcv, s_rat_e * z7_Bcv
combB_hak_nocv_lo,  combB_hak_nocv_hi  = hak_rat_e * z9_B, hak_rat_e * z7_B
combB_hak_cv_lo,    combB_hak_cv_hi    = hak_rat_e * z9_Bcv, hak_rat_e * z7_Bcv

# Heuristics (NOT universal upper bounds!)
tau_boltz_ns = tau_bare_Ii_ns / p_me["boltz"]
tau_zllp_ns  = tau_bare_Ii_ns / p_me["z_llp"]
tau_prod_ns  = tau_bare_Ii_ns / p_me["prod"]
assert 1140.0 < tau_prod_ns < 1170.0  # ~1.15 us (~1.2 us)!

print("\n3D. Combined MAPbI3 I_i (+/0) C_n^+ Model Estimates vs Phenomenological Heuristics (N_def=1e15 cm^-3, bare tau=142.9 ns):")
print(f"    Case A (calibrated, static eps_s, shift only):   {combA_stat_nocv_lo:.3f}x to {combA_stat_nocv_hi:.3f}x -> tau = {tau_bare_Ii_ns/combA_stat_nocv_hi:.1f}-{tau_bare_Ii_ns/combA_stat_nocv_lo:.1f} ns")
print(f"    Case A (calibrated, static eps_s, + LO conv):    {combA_stat_cv_lo:.3f}x to {combA_stat_cv_hi:.3f}x -> tau = {tau_bare_Ii_ns/combA_stat_cv_hi:.1f}-{tau_bare_Ii_ns/combA_stat_cv_lo:.1f} ns")
print(f"    Case A (calibrated, Haken dynamic, + LO conv):   {combA_hak_cv_lo:.2f}x to {combA_hak_cv_hi:.2f}x -> tau = {tau_bare_Ii_ns/combA_hak_cv_hi:.1f}-{tau_bare_Ii_ns/combA_hak_cv_lo:.1f} ns")
print(f"    Case B (unrenorm.,  static eps_s, shift only):   {combB_stat_nocv_lo:.3f}x to {combB_stat_nocv_hi:.3f}x -> tau = {tau_bare_Ii_ns/combB_stat_nocv_hi:.1f}-{tau_bare_Ii_ns/combB_stat_nocv_lo:.1f} ns")
print(f"    Case B (unrenorm.,  static eps_s, + LO conv):    {combB_stat_cv_lo:.3f}x to {combB_stat_cv_hi:.3f}x -> tau = {tau_bare_Ii_ns/combB_stat_cv_hi:.1f}-{tau_bare_Ii_ns/combB_stat_cv_lo:.1f} ns")
print(f"    Case B (unrenorm.,  Haken dynamic, shift/+conv): {combB_hak_cv_lo:.2f}x to {combB_hak_nocv_hi:.2f}x (conv: {combB_hak_cv_lo:.2f}-{combB_hak_cv_hi:.2f}x; no-conv: {combB_hak_nocv_lo:.2f}-{combB_hak_nocv_hi:.2f}x)")
print(f"    Heuristic 1 (thermal exp(-Ep/kT) = {p_me['boltz']:.3f}):       tau = {tau_boltz_ns:.1f} ns ({1/p_me['boltz']:.2f}x)")
print(f"    Heuristic 2 (LLP Z_p exp(-a/2)   = {p_me['z_llp']:.3f}):       tau = {tau_zllp_ns:.1f} ns ({1/p_me['z_llp']:.2f}x)")
print(f"    Heuristic 3 (product e^-Ep/kT * e^-a/2 = {p_me['prod']:.3f}): tau = {tau_prod_ns:.1f} ns = {tau_prod_ns/1e3:.2f} us ({1/p_me['prod']:.2f}x)")

# 3E. Schlipf et al. (2018) EPW sensitivity & Specified Defect-Environment Summary Table
Ep_sch_lo, Ep_sch_hi = 19.0, 31.0
a_sch = 1.4
b_sch_hi, b_sch_lo = np.exp(-Ep_sch_lo / kBT_meV), np.exp(-Ep_sch_hi / kBT_meV)
z_sch = np.exp(-0.5 * a_sch)
prod_sch_lo, prod_sch_hi = b_sch_lo * z_sch, b_sch_hi * z_sch
print(f"\n3E. Schlipf et al. (2018) EPW (alpha=1.4, Ep=19-31 meV):")
print(f"    exp(-Ep/kT) = {b_sch_lo:.3f}-{b_sch_hi:.3f}, exp(-a/2) = {z_sch:.3f}, product = {prod_sch_lo:.3f}-{prod_sch_hi:.3f} ({1/prod_sch_hi:.2f}-{1/prod_sch_lo:.2f}x)")

defect_envs = [
    ("MAPbI3: I_i (+/0/-) [Zhang2020]",    0.7e-8,  1e15, p_me),
    ("MAPbI3: I_i^OP (0/-) [Whalley2021]", 1.0e-10, 1e15, p_me),
    ("MAPbI3: V_H(N) [Zhang2022]",         1.0e-4,  1e15, p_me),
    ("FAPbI3: V_H(C) [Zhang2022]",         3.2e-8,  1e15, p_me),
    ("CsPbI3: I_Cs [Zhang2022]",           3.8e-10, 1e15, polaron_results["CsPbI3"]),
    ("CsSnI3: V_I [Zhang2023]",            1.1e-14, 1e15, polaron_results["CsSnI3"]),
]
print(f"\n    {'Defect Environment':<36} {'tau_bare':>10} {'tau(e^-Ep)':>11} {'tau(e^-a/2)':>12} {'tau(prod)':>11}")
for label, Ctot, Ndef, p in defect_envs:
    tb = 1.0 / (Ndef * Ctot) * 1e9  # ns
    print(f"    {label:<36} {tb:8.2f}ns {tb/p['boltz']:9.2f}ns {tb/p['z_llp']:10.2f}ns {tb/p['prod']:9.2f}ns")

# 3F. Actual MAPbBr3 experimental rates (Wenger et al. 2017, Nat. Commun. 8, 590) vs MAPbI3 & FAPbBr3
k_MAPbBr3_film = 3.6e7  # s^-1 (tau = 27.8 ns, Nt ~ 7e16 cm^-3)
k_MAPbBr3_SC   = 2.1e6  # s^-1 (tau = 476 ns,  Nt ~ 4e15 cm^-3)
print(f"\n3F. Experimental MAPbBr3 (Wenger 2017, Ep0={polaron_results['MAPbBr3']['Ep0_meV']:.2f} meV) vs MAPbI3 / FAPbBr3:")
print(f"    MAPbBr3 thin film:      k = {k_MAPbBr3_film:.1e} s^-1 (tau = {1e9/k_MAPbBr3_film:.1f} ns); single crystal: k = {k_MAPbBr3_SC:.1e} s^-1 (tau = {1e9/k_MAPbBr3_SC:.0f} ns, {k_MAPbBr3_film/k_MAPbBr3_SC:.1f}x ratio at fixed polaron coupling).")
print("    FAPbBr3 (Zhang 2022 Table I, strictly FAPbBr3, NOT MAPbBr3): A = 1.5-2.1e7 s^-1; MAPbI3: A = 1.4-1.5e7 s^-1; FAPbI3: 0.7e7 s^-1.")

# =============================================================================
# MODULE 4: Radiative k2 Detailed Balance, Langevin Breakdown, &
#           Quantitative Engagement with Zhang-Zhang-Lin (2018)
# =============================================================================
print("\n[MODULE 4] Radiative k2, Langevin Breakdown & Zhang-Zhang-Lin (2018) Evaluation")

# 4A. Non-diffusive Langevin breakdown
r_C_24 = e_charge**2 / (4.0 * np.pi * eps0_vac * 24.1 * kB * T_room) * 1e9
r_C_33 = e_charge**2 / (4.0 * np.pi * eps0_vac * 33.5 * kB * T_room) * 1e9
v_th_e = np.sqrt(3.0 * kB * T_room / (p_me['mp'] * m0))
tau_e_s = 0.12e-12
l_mfp_nm = v_th_e * tau_e_s * 1e9
lam_dB_nm = h_planck / np.sqrt(2.0 * np.pi * p_me['mp'] * m0 * kB * T_room) * 1e9
k_L_Frost = e_charge * ((p_me['muH'] + p_mh['muH']) * 1e-4) / (eps0_vac * 24.1) * 1e6
assert l_mfp_nm > 10.0 * r_C_24 and lam_dB_nm > 4.0 * r_C_24
print(f"4A. Langevin breakdown (MAPbI3, 300 K): r_C={r_C_24:.2f} nm (es=24.1) / {r_C_33:.2f} nm (es=33.5)")
print(f"    l_mfp={l_mfp_nm:.1f} nm ({l_mfp_nm/r_C_24:.1f}x r_C), lam_dB={lam_dB_nm:.1f} nm ({lam_dB_nm/r_C_24:.1f}x r_C); k_L={k_L_Frost:.2e} cm^3/s (k2/kL ~ {1e-10/k_L_Frost:.1e}).")

# 4B. van Roosbroeck-Shockley polaron scaling of k2
mu_b_red = (p_me['mb'] * p_mh['mb']) / (p_me['mb'] + p_mh['mb'])
mu_p_red = (p_me['mp'] * p_mh['mp']) / (p_me['mp'] + p_mh['mp'])
dos_ratio_k2 = ((mu_p_red / mu_b_red)**1.5) * ((p_me['mb']*p_mh['mb']) / (p_me['mp']*p_mh['mp']))**1.5
s_rad_b = sommerfeld_exact(-1, mu_b_red, 24.1)
s_rad_p = sommerfeld_exact(-1, mu_p_red, 24.1)
k2_vrs_ratio = dos_ratio_k2 * (s_rad_p / s_rad_b)
k2_boltz = np.exp(-(p_me['Ep0_meV'] + p_mh['Ep0_meV']) / kBT_meV)
k2_zllp  = p_me['z_llp'] * p_mh['z_llp']
k2_prod  = k2_boltz * k2_zllp
print(f"4B. van Roosbroeck-Shockley k2^pol/k2^bare (MAPbI3): DOS={dos_ratio_k2:.3f} x Sommerfeld={s_rad_p/s_rad_b:.3f} = {k2_vrs_ratio:.3f}x")
print(f"    Heuristics: exp(-(Epe+Eph)/kT)={k2_boltz:.3f}, exp(-(ae+ah)/2)={k2_zllp:.3f}, product={k2_prod:.4f}.")

# 4C. Quantitative evaluation of Zhang-Zhang-Lin (2018) short-range m0 rationale vs Kane/band/PB scales
eps_inf_ZZL = 6.5
a_lat_A = 6.3
R_p_ZZL = 28.0
Eg_MAPbI3 = 1.60

V_eh_a_65 = e2_4pieps0_eV_A / (eps_inf_ZZL * a_lat_A)   # 0.351 eV
V_eh_a_45 = e2_4pieps0_eV_A / (4.5 * a_lat_A)           # 0.508 eV

# Two-band Kane k.p non-parabolic masses at k = 1/a (a = 6.3 A):
def kane_masses(mb_rel, k_invA, Eg=Eg_MAPbI3):
    c0 = (hbar**2 / (2.0 * mb_rel * m0)) / (eV_to_J * 1e-20)
    E_par = c0 * k_invA**2
    E_k = 0.5 * Eg * (np.sqrt(1.0 + 4.0 * E_par / Eg) - 1.0)
    m_sec = mb_rel * (1.0 + E_k / Eg)
    m_opt = mb_rel * np.sqrt(1.0 + 4.0 * E_par / Eg)
    return E_k, m_sec, m_opt

_, me_sec, me_opt = kane_masses(0.12, 1.0/a_lat_A)
_, mh_sec, mh_opt = kane_masses(0.15, 1.0/a_lat_A)
mu_kane_sec = (me_sec * mh_sec) / (me_sec + mh_sec)
mu_kane_opt = (me_opt * mh_opt) / (me_opt + mh_opt)

print(f"\n4C. Evaluation of Zhang-Zhang-Lin (2018) short-range bare-mass argument (a={a_lat_A} A, 2Rp={2*R_p_ZZL:.0f} A = {2*R_p_ZZL/a_lat_A:.1f} a):")
print(f"    |V_eh(a)| = {V_eh_a_65:.3f} eV (eps_inf=6.5) / {V_eh_a_45:.3f} eV (eps_inf=4.5) << atomic core scale (~10 eV).")
print(f"    Two-band Kane k.p at k=1/a: me_opt={me_opt:.3f} m0, mh_opt={mh_opt:.3f} m0 -> mu_Kane,opt={mu_kane_opt:.3f} m0 (mu_sec={mu_kane_sec:.3f} m0).")
print(f"    {'Mass Regime':<28} {'mu_r/m0':>8} {'B_m(meV)':>9} {'L_m(A)':>8} {'exp(-2Rp/Lm)':>13}")
mass_regimes = [
    ("Bare vacuum m0 (ZZL r<=a)",    0.5000),
    ("Kane non-parabolic (k=1/a)",   mu_kane_opt),
    ("Feynman polaron mass mu_p*",   mu_p_red),
    ("Crystal band mass mu_b",       mu_b_red),
]
for lbl, mu_r in mass_regimes:
    Bm = Ry_eV * mu_r / (eps_inf_ZZL**2) * 1e3
    Lm = bohr_m * eps_inf_ZZL / mu_r * 1e10
    tun = np.exp(-2.0 * R_p_ZZL / Lm)
    print(f"    {lbl:<28} {mu_r:8.4f} {Bm:9.1f} {Lm:8.1f} {tun:13.3e}")

# Verify ZZL published values & thermal activation comparison
Bm_zzl = Ry_eV * 0.5 / (eps_inf_ZZL**2) * 1e3
Lm_zzl = bohr_m * eps_inf_ZZL / 0.5 * 1e10
assert abs(Bm_zzl - 161.0) < 1.5 and abs(Lm_zzl - 6.88) < 0.1
act_zzl_70 = np.exp(-2.0 * 70.0 / kBT_meV)
act_Ep0    = np.exp(-(p_me['Ep0_meV'] + p_mh['Ep0_meV']) / kBT_meV)
act_dFnp   = np.exp(-(abs(p_me['dF_np_meV']) + abs(p_mh['dF_np_meV'])) / kBT_meV)
E1_H_pol, r1_H_pol = solve_radial_1s(V_H_f, mu_p_red)
# Evanescent Kane k.p check inside bandgap (E = -B_m < 0): kappa_Kane / kappa_par = sqrt(1 - B_m/Eg) < 1
kappa_ratio_evan = np.sqrt(1.0 - (Ry_eV * mu_b_f / (eps_inf_ZZL**2)) / Eg_MAPbI3)
assert kappa_ratio_evan < 1.0
print(f"    Kane evanescent in-gap decay ratio kappa_Kane/kappa_par = {kappa_ratio_evan:.4f} < 1 (lengthens decay length inside gap).")
print(f"    Thermal factor exp(-2Fp/kT): ZZL Fp=70 meV -> {act_zzl_70:.4f}; Ep0_e+Ep0_h=48.9 meV -> {act_Ep0:.4f}; |dF_np,e+h|=2.69 meV -> {act_dFnp:.4f}.")
print(f"    Converged 1s exciton states (Frost MAPbI3): PB(mu_b) E_1s={E1_PB_f:.2f} meV (<r>={r1_PB_f:.1f} A), "
      f"Haken(mu_b) E_1s={E1_H_f:.2f} meV (<r>={r1_H_f:.1f} A), Haken(mu_p*) E_1s={E1_H_pol:.2f} meV (<r>={r1_H_pol:.1f} A) "
      f"(vs ZZL B_m=161.0 [pub 162] meV, L_m=6.9 [pub 6.8] A).")

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 84)
print(f"ALL ASSERTIONS PASSED CLEANLY in {elapsed:.2f} s.")
print("=" * 84)
