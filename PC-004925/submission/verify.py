#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-004925 (PC-4925):
"Missing bulk thermodynamic signature at the strain-split muon onset in Sr2RuO4"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies every theorem, identity, LP duality certificate, 3-band Sr2RuO4 tight-binding
BCS calculation, audit of arXiv:2209.03896, exact anisotropic dilute-dipole Markoff
integrals, Uemura LF static Lorentzian Kubo-Toyabe decoupling, cluster triple-vise
bounds, elastic compliance volume-strain ratio, and numerical convergence checks.
"""

import time
import numpy as np
from scipy import integrate, optimize, interpolate
from scipy.special import zeta, spherical_jn

t_global_start = time.time()

# Physical constants (CODATA 2018 / SI)
K_B = 1.380649e-23        # J / K
N_A = 6.02214076e23       # mol^-1
R_GAS = K_B * N_A         # 8.314462618 J / (mol K)
MU_B = 9.2740100783e-24   # J / T
MU_N = 5.0507837461e-27   # J / T
MU_MU = 4.49044830e-26    # J / T  (muon magnetic moment)
GAMMA_MU = 851.616e6      # rad s^-1 T^-1 (= 851.616e-3 us^-1 mT^-1)
MU0_OVER_4PI = 1.0e-7     # T m A^-1
GAMMA_E = 0.5772156649015329
C_BCS_JUMP = 12.0 / (7.0 * zeta(3))  # 1.4261306...


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ============================================================================
# SECTION 1: Model-Independent [100] Elastocaloric Ehrenfest Identity
# ============================================================================
banner("SECTION 1: Exact Model-Independent [100] Elastocaloric Ehrenfest Bound")

def verify_elastocaloric_ehrenfest():
    """
    Construct an explicit exact free energy F(T, eps) = F_+(T, eps) + F_ord(T, eps)
    with a continuous (second-order) transition along an arbitrary boundary T2(eps)
    and non-quadratic Landau exponent or general smooth f(t), and check the exact
    identity:
        Delta_2 eta_EC = [r2 / (1 + r2)] * (dT2/deps - eta_+)
    where eta_EC = (dT/deps)_S = -(T/C_eps) (dS/deps)_T, Delta_2 X = X(T2^-) - X(T2^+),
    and r2 = Delta_2 C_eps / C_+(T2).
    """
    # Background free energy F_+(T, eps) = -0.5 * gamma(eps) * T^2 - (1/12) * b_ph * T^4
    # with nonlinear strain-dependent gamma(eps) mimicking van Hove + SC dome entropy minimum.
    eps_vh = -0.0044
    def gamma_bg(e):
        # Entropy minimum at eps_vh inside SC dome: gamma(e) = g0 + g2 * (e - eps_vh)^2 + g3 * (e - eps_vh)^3
        de = e - eps_vh
        return 0.025 + 1.2e3 * de**2 - 1.5e5 * de**3

    def F_plus(T, e):
        return -0.5 * gamma_bg(e) * T**2 - (1.0 / 12.0) * 1.97e-4 * T**4

    # Test 5 completely different phase-boundary slopes dT2/deps (including 0, +/-100, +/-500 K)
    # and different jump ratios r2, at both sides of eps_vh!
    max_rel_err = 0.0
    for e0 in [-0.0035, -0.0051]:
        for slope in [0.0, -50.0, +100.0, -300.0, +520.0]:
            T2_0 = 1.20
            a_coeff = 0.004  # controls jump magnitude Delta_2 C = 2 * a_coeff * T2_0
            def T2_func(e):
                return T2_0 + slope * (e - e0) + 1.0e4 * (e - e0)**2

            def S_total(T, e):
                # Exact S = -dF/dT for F_plus + F_ord
                de = e - eps_vh
                g_e = 0.025 + 1.2e3 * de**2 - 1.5e5 * de**3
                s_p = g_e * T + (1.0 / 3.0) * 1.97e-4 * T**3
                t2 = T2_func(e)
                if T < t2:
                    dt = t2 - T
                    # F_ord = -0.5*a*dt^2 - 0.15*a*dt^3 => -dF_ord/dT = -a*dt - 0.45*a*dt^2
                    return s_p - a_coeff * dt - 0.45 * a_coeff * dt**2
                return s_p

            # Compute exact numerical derivatives of S(T, e) just above (T2^+) and just below (T2^-)
            hT = 1e-6
            hE = 1e-9
            def get_thermo(T_eval, e_eval):
                C_val = T_eval * (S_total(T_eval + hT, e_eval) - S_total(T_eval - hT, e_eval)) / (2 * hT)
                dS_de = (S_total(T_eval, e_eval + hE) - S_total(T_eval, e_eval - hE)) / (2 * hE)
                eta = -T_eval * dS_de / C_val
                return C_val, dS_de, eta

            d_eval = 2e-5
            C_p, _, eta_p = get_thermo(T2_0 + d_eval, e0)
            C_m, _, eta_m = get_thermo(T2_0 - d_eval, e0)
            C_p2, _, eta_p2 = get_thermo(T2_0 + 2*d_eval, e0)
            C_m2, _, eta_m2 = get_thermo(T2_0 - 2*d_eval, e0)
            C_plus = 2*C_p - C_p2
            C_minus = 2*C_m - C_m2
            eta_plus = 2*eta_p - eta_p2
            eta_minus = 2*eta_m - eta_m2

            r2 = (C_minus - C_plus) / C_plus
            pred_deta = (r2 / (1.0 + r2)) * (slope - eta_plus)
            obs_deta = eta_minus - eta_plus
            scale = max(abs(pred_deta), abs(eta_plus), 1.0)
            rel_err = abs(obs_deta - pred_deta) / scale
            max_rel_err = max(max_rel_err, rel_err)

    print(f"Ehrenfest identity verified across 10 (eps, slope) cases: max relative error = {max_rel_err:.2e}")
    assert max_rel_err < 1e-7, f"Ehrenfest identity error too large: {max_rel_err}"

    # Apply to Li et al. (Nature 2022, arXiv:2201.04147) & Hu et al. (arXiv:2608.17777):
    # At T = 1.0 - 1.6 K:
    #   eps = -0.35%: T*Gamma_100 ~ +290 K => eta_+ = -290 K (Delta T_ac ~ -0.30 mK)
    #   eps = -0.51%: T*Gamma_100 ~ -520 K => eta_+ = +520 K (Delta T_ac ~ +0.52 mK)
    eta_low = -290.0   # K at eps = -0.35%
    eta_high = +520.0  # K at eps = -0.51%
    min_max_factor = 0.5 * abs(eta_high - eta_low)  # 405 K by triangle inequality!
    print(f"Two-sided non-cancellation lower bound across eps_vH = -0.44%:")
    print(f"  eta_+(-0.35%) = {eta_low:+.1f} K, eta_+(-0.51%) = {eta_high:+.1f} K")
    print(f"  For ANY smooth slope dT2/deps: max |dT2/deps - eta_+| >= {min_max_factor:.1f} K")
    # Check horizontal boundary dT2/deps = 0:
    #   |Delta_2 eta / eta_+| = r2 / (1 + r2)
    #   If |Delta_2 eta / eta_+| <= 0.05 (5% smoothness of Extended Data Fig. 1a-d):
    delta_frac_lim = 0.05
    r2_lim_horiz = delta_frac_lim / (1.0 - delta_frac_lim)
    # For arbitrary slope: |Delta_2 eta| <= 0.05 * 520 K = 26 K => (r2/(1+r2))*405 <= 26 => r2/(1+r2) <= 0.0642
    deta_lim_K = 0.05 * abs(eta_high)
    r2_lim_any = (deta_lim_K / min_max_factor) / (1.0 - deta_lim_K / min_max_factor)
    # Convert to Delta C2 / (gamma_n T2) using C_+(1.2 K)/(gamma_n T2) = 0.55 (Hu et al. 2026) and 0.35 (Li et al. 2021)
    cplus_hu = 0.55
    cplus_li = 0.35
    print(f"  Horizontal-boundary bound (5% smoothness): r2 = Delta C2 / C_+(T2) <= {100*r2_lim_horiz:.2f}%")
    print(f"    => Delta C2/(gamma_n T2) <= {r2_lim_horiz*cplus_hu:.4f} (Hu 2026 C+/Cn=0.55) or {r2_lim_horiz*cplus_li:.4f} (Li 2021 C+/Cn=0.35)")
    print(f"  Arbitrary-slope bound (|Delta_2 eta| <= {deta_lim_K:.1f} K): r2 <= {100*r2_lim_any:.2f}%")
    print(f"    => Delta C2/(gamma_n T2) <= {r2_lim_any*cplus_hu:.4f} (Hu 2026) or {r2_lim_any*cplus_li:.4f} (Li 2021)")
    assert abs(min_max_factor - 405.0) < 1e-12
    assert r2_lim_horiz < 0.055 and r2_lim_any < 0.070
    return r2_lim_horiz, r2_lim_any, cplus_hu, cplus_li

R2_LIM_HORIZ, R2_LIM_ANY, CPLUS_HU, CPLUS_LI = verify_elastocaloric_ehrenfest()


# ============================================================================
# SECTION 2: Exact Multi-Band 2-Component BCS, Universal Lower Bound Theorem,
#            LP Dual Certificates, 3-Band Sr2RuO4 Calculation, & Audit of 2209.03896
# ============================================================================
banner("SECTION 2: Exact Multi-Band BCS Theory, Dual Certificates & Audit of 2209.03896")

# High-precision vectorized Gauss-Legendre evaluators for Phi(z) and I(z)
# On [0, 30]: 1 - tanh(30) < 2e-26 and sech^2(30) < 4e-26 (far below float64 machine eps!)
_gl_x1, _gl_w1 = np.polynomial.legendre.leggauss(96)
_gl_x2, _gl_w2 = np.polynomial.legendre.leggauss(96)
_X_GL = np.concatenate([0.5 * 4.0 * (_gl_x1 + 1.0), 4.0 + 0.5 * 26.0 * (_gl_x2 + 1.0)])
_W_GL = np.concatenate([0.5 * 4.0 * _gl_w1, 0.5 * 26.0 * _gl_w2])
_TX_GL = np.tanh(_X_GL) / _X_GL
_R_TAIL = 30.0

def phi_exact(z):
    z = float(z)
    if z == 0.0:
        return 0.0
    r = np.hypot(_X_GL, z)
    val1 = float(np.sum(_W_GL * (_TX_GL - np.tanh(r) / r)))
    tail = np.log((_R_TAIL + np.hypot(_R_TAIL, z)) / (2.0 * _R_TAIL))
    return val1 + tail

def I_exact(z):
    z = float(z)
    r = np.hypot(_X_GL, z)
    return float(np.sum(_W_GL / np.cosh(np.minimum(r, 350.0))**2))

# Build high-precision spline tables on z in [0, 40] (built in < 0.05s, error < 1e-13!)
z_grid = np.unique(np.concatenate([
    np.linspace(0.0, 0.5, 250),
    np.linspace(0.5, 5.0, 450),
    np.linspace(5.0, 20.0, 450),
    np.linspace(20.0, 40.0, 200)
]))
phi_sp = interpolate.CubicSpline(z_grid, [phi_exact(z) for z in z_grid], bc_type=((1, 0.0), 'not-a-knot'))
I_sp = interpolate.CubicSpline(z_grid, [I_exact(z) for z in z_grid], bc_type=((1, 0.0), 'not-a-knot'))

def Phi_v(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    m = z <= 40.0
    out[m] = phi_sp(z[m])
    out[~m] = np.log(2.0 * np.exp(GAMMA_E) * z[~m] / np.pi)
    return out

def I_v(z):
    z = np.asarray(z, dtype=float)
    out = np.zeros_like(z)
    m = z <= 40.0
    out[m] = I_sp(z[m])
    return out

def dPhi_ds_v(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    small = z < 1e-4
    out[small] = 7.0 * zeta(3) / (2.0 * np.pi**2)
    zs = z[~small]
    out[~small] = (1.0 - I_v(zs)) / (2.0 * zs**2)
    return out

# 2a. Verify exact identity 1 - z*Phi'(z) = I(z) and spline accuracy
print("\n[2a] Exact BCS master identity 1 - z*Phi'(z) = I(z) & spline accuracy:")
max_id_err = 0.0
max_sp_err = 0.0
for z in [0.05, 0.25, 0.73, 1.42, 3.17, 7.5]:
    eps = 1e-5 * z
    dphi_num = (phi_exact(z + eps) - phi_exact(z - eps)) / (2 * eps)
    err_id = abs((1.0 - z * dphi_num) - I_exact(z))
    err_sp = max(abs(float(Phi_v(z)) - phi_exact(z)), abs(float(I_v(z)) - I_exact(z)))
    max_id_err = max(max_id_err, err_id)
    max_sp_err = max(max_sp_err, err_sp)
print(f"  max |1 - z*Phi'(z) - I(z)| = {max_id_err:.2e}, max spline error = {max_sp_err:.2e}")
assert max_id_err < 1e-9 and max_sp_err < 1e-10

# 2b. Verify exact Schur-complement formula against direct numerical dS/dT differentiation
#     of coupled 2-component BCS gap equations, AND verify 2-patch invariance theorem!
def bcs_entropy_norm(w, z_tot):
    """
    Exact BCS entropy S(T) / (gamma_n T) = (6 / pi^2) * < int_0^inf dx [ ... ] >
    Wait: recall S = -2 k_B N(0) int_{-inf}^inf dxi [f ln f + (1-f) ln(1-f)]
                   = 4 k_B N(0) (2 T) int_0^inf dx [ ln(1 + e^{-2r}) + 2r / (e^{2r} + 1) ]
    where r = sqrt(x^2 + z^2), x = xi/(2T), z = |Delta|/(2T).
    Normal state (z=0): int_0^inf dx [ ln(1+e^{-2x}) + 2x/(e^{2x}+1) ] = pi^2/12,
    so S_n = 8 k_B N(0) T * (pi^2/12) = (2 pi^2/3) k_B^2 N(0) T = gamma_n T!
    Thus S(T) / (gamma_n T) = (12 / pi^2) * < int_0^inf dx [ ln(1 + e^{-2r}) + 2r/(e^{2r}+1) ] > !
    """
    def s_single(z):
        def f(x):
            r = np.hypot(x, z)
            if r > 180.0:
                return 0.0
            e = np.exp(-2.0 * r)
            return np.log1p(e) + (2.0 * r * e) / (1.0 + e)
        val, _ = integrate.quad(f, 0.0, max(25.0, z + 25.0), epsabs=1e-13, epsrel=1e-13, limit=200)
        return (12.0 / np.pi**2) * val
    return float(np.sum(w * np.array([s_single(zi) for zi in z_tot])))

def exact_schur_bcs(w, f1, f2, T1, T2):
    w = w / np.sum(w)
    m1 = float(np.sum(w * f1**2))
    m2 = float(np.sum(w * f2**2))
    f1n = f1 / np.sqrt(m1)
    f2n = f2 / np.sqrt(m2)
    K1 = float(np.sum(w * f1n**4))
    K2 = float(np.sum(w * f2n**4))
    r_GL = float(np.sum(w * f1n**2 * f2n**2)) / K1
    dC1 = C_BCS_JUMP / K1
    L1 = np.log(T1 / T2)
    zeta_n = optimize.brentq(lambda z: float(np.sum(w * f1n**2 * Phi_v(z * np.abs(f1n)))) - L1,
                             1e-10, 500.0, xtol=1e-13)
    z_k = zeta_n * np.abs(f1n)
    L2 = float(np.sum(w * f2n**2 * Phi_v(z_k)))
    Tc2 = T2 * np.exp(L2)
    I1 = float(np.sum(w * f1n**2 * I_v(z_k)))
    I2 = float(np.sum(w * f2n**2 * I_v(z_k)))
    if I2 <= I1 + 1e-14:
        return {"dC1": dC1, "dC2": 0.0, "eta": 0.0, "Tc2": Tc2, "I1": I1, "I2": I2,
                "K1": K1, "K2": K2, "r_GL": r_GL, "zeta_n": zeta_n, "condenses": False}
    term_M22 = 2.0 * (zeta_n**2) * float(np.sum(w * (f2n**4) * dPhi_ds_v(z_k)))
    denom = (1.0 - I1) * (term_M22 * (1.0 - I1) - (1.0 - I2)**2)
    dC2 = (12.0 / np.pi**2) * (zeta_n**2) * ((I2 - I1)**2) / denom
    return {"dC1": dC1, "dC2": dC2, "eta": dC2 / dC1, "Tc2": Tc2, "I1": I1, "I2": I2,
            "K1": K1, "K2": K2, "r_GL": r_GL, "zeta_n": zeta_n, "condenses": True}

print("\n[2b] Cross-checking exact Schur-complement Delta C2 vs direct numerical T dS/dT:")
# Test on an anisotropic 20-point circular Fermi surface (d_{x^2-y^2} + i g) at T1=3.5, T2=1.2 K
th_test = np.linspace(0, 2*np.pi, 32, endpoint=False)
w_test = np.full_like(th_test, 1.0 / len(th_test))
f1_test = np.cos(2 * th_test)
f2_test = np.sin(4 * th_test)
T1_t, T2_t = 3.5, 1.2
res_schur = exact_schur_bcs(w_test, f1_test, f2_test, T1_t, T2_t)
Tc2_t = res_schur["Tc2"]

# Solve coupled BCS equations at T2 +/- dT and compute C(T)/(gamma_n T) = d(T * s_norm(T)) / dT
f1n_t = f1_test / np.sqrt(np.sum(w_test * f1_test**2))
f2n_t = f2_test / np.sqrt(np.sum(w_test * f2_test**2))

def solve_S_T(T, allow_d2=True):
    L1_T = np.log(T1_t / T)
    L2_T = np.log(Tc2_t / T)
    if not allow_d2:
        z1 = optimize.brentq(lambda z: float(np.sum(w_test * f1n_t**2 * Phi_v(z * np.abs(f1n_t)))) - L1_T, 1e-8, 30.0, xtol=1e-13)
        return T * bcs_entropy_norm(w_test, z1 * np.abs(f1n_t))
    def eqs(v):
        u1, u2 = v[0], v[1]  # z1^2, z2^2
        z_tot = np.sqrt(np.maximum(u1, 0.0) * f1n_t**2 + np.maximum(u2, 0.0) * f2n_t**2)
        p = Phi_v(z_tot)
        return [float(np.sum(w_test * f1n_t**2 * p)) - L1_T,
                float(np.sum(w_test * f2n_t**2 * p)) - L2_T]
    sol = optimize.root(eqs, [res_schur["zeta_n"]**2, 0.01], tol=1e-13)
    assert sol.success and sol.x[1] > 0, f"Coupled BCS failed at T={T}: {sol.message}"
    z_tot = np.sqrt(sol.x[0] * f1n_t**2 + sol.x[1] * f2n_t**2)
    return T * bcs_entropy_norm(w_test, z_tot)

dT = 2e-3
S_0 = solve_S_T(T2_t, allow_d2=False)
S_p1 = solve_S_T(T2_t + dT, allow_d2=False)
S_p2 = solve_S_T(T2_t + 2*dT, allow_d2=False)
S_m1 = solve_S_T(T2_t - dT, allow_d2=True)
S_m2 = solve_S_T(T2_t - 2*dT, allow_d2=True)
# 2nd-order one-sided finite differences for dS/dT at T2^+ and T2^-:
C_plus_num = (-3*S_0 + 4*S_p1 - S_p2) / (2 * dT)
C_minus_num = (3*S_0 - 4*S_m1 + S_m2) / (2 * dT)
dC2_num = C_minus_num - C_plus_num
rel_diff_schur = abs(dC2_num - res_schur["dC2"]) / res_schur["dC2"]
print(f"  Circular d+ig (T1=3.5, T2=1.2, Tc2={Tc2_t:.4f} K):")
print(f"    Exact Schur Delta C2/(gT2) = {res_schur['dC2']:.8f}")
print(f"    Direct numerical dS/dT     = {dC2_num:.8f} (rel diff = {rel_diff_schur:.2e})")
assert rel_diff_schur < 5e-4, f"Schur formula mismatch: {rel_diff_schur}"

# Verify Exact 2-Patch Invariance Theorem:
# Since f1_2/f1_1 = 0.3/1.4 = 0.2143, cooling condensation requires f2_2/f2_1 > 0.2143 (I2 > I1);
# for f2_2/f2_1 < 0.2143, I2 < I1 (no condensation on cooling), while for ALL f2_2/f2_1 > 0.2143,
# Delta C2/(gamma_n T2) is strictly independent of f2!
w_2p = np.array([0.35, 0.65])
f1_2p = np.array([1.4, 0.3])
r2p_nocond = exact_schur_bcs(w_2p, f1_2p, np.array([1.0, 0.1]), 3.5, 1.2)
assert not r2p_nocond["condenses"], "Expected no cooling condensation when I2 < I1"
dC2_2p_vals = [exact_schur_bcs(w_2p, f1_2p, np.array([1.0, ratio]), 3.5, 1.2)["dC2"]
               for ratio in [0.3, 0.5, 2.0, 10.0, 100.0]]
spread_2p = max(dC2_2p_vals) - min(dC2_2p_vals)
print(f"  2-Patch Invariance Theorem (varying f2_2/f2_1 over 333x for I2>I1): Delta C2 = {dC2_2p_vals[0]:.10f}, spread = {spread_2p:.2e}")
assert spread_2p < 1e-12, f"2-patch invariance violated: {dC2_2p_vals}"

# 2c. Underflow-free machine-precision strict convexity certificate for g(L) = I(Phi^{-1}(L))
print("\n[2c] Underflow-free strict convexity certificate for g(L) = I(Phi^{-1}(L)):")
# Substitute u = z * sinh(t) => r = z * cosh(t), du = z * cosh(t) dt, du/r = dt, r - z = z * (cosh(t) - 1) = 2 z sinh^2(t/2).
# Scaling by e^{2z} eliminates underflow completely for arbitrarily large z (even z = 30 where I(z) ~ 1e-25)!
_tg1, _tw1 = np.polynomial.legendre.leggauss(96)
_tg2, _tw2 = np.polynomial.legendre.leggauss(96)
def scaled_I_derivs(z):
    # Choose t_max so 2 z sinh^2(t_max/2) >= 40 (and r_max = z cosh(t_max) >= 35)
    t_max = max(np.arcsinh(35.0 / z), 2.0 * np.arcsinh(np.sqrt(25.0 / z)))
    t_mid = min(2.0, 0.3 * t_max)
    t_arr = np.concatenate([0.5 * t_mid * (_tg1 + 1.0), t_mid + 0.5 * (t_max - t_mid) * (_tg2 + 1.0)])
    w_arr = np.concatenate([0.5 * t_mid * _tw1, 0.5 * (t_max - t_mid) * _tw2])
    ch = np.cosh(t_arr)
    r = z * ch
    r_minus_z = 2.0 * z * np.sinh(0.5 * t_arr)**2
    s2 = 4.0 * np.exp(-2.0 * np.minimum(r_minus_z, 350.0)) / (1.0 + np.exp(-2.0 * np.minimum(r, 350.0)))**2
    th = np.tanh(r)
    # du = r dt, so:
    #   e^{2z} I(z)   = int s2 * r dt
    #   e^{2z} I'(z)  = -2 z int s2 * th dt
    #   e^{2z} I''(z) = -2 int s2 * th dt - 2 z^2 int (s2 / r) * (1 - 3 th^2 - th/r) dt
    It = float(np.sum(w_arr * s2 * r))
    Ip = float(-2.0 * z * np.sum(w_arr * s2 * th))
    Ipp = float(-2.0 * np.sum(w_arr * s2 * th) - 2.0 * z**2 * np.sum(w_arr * (s2 / r) * (1.0 - 3.0 * th**2 - th / r)))
    return It, Ip, Ipp

def g2_over_g_exact(z):
    It, Ip, Ipp = scaled_I_derivs(z)
    I_val = It * np.exp(-2.0 * z)
    Ip_val = Ip * np.exp(-2.0 * z)
    Phip = (1.0 - I_val) / z
    Phipp = -Ip_val / z - (1.0 - I_val) / z**2
    return (Ipp * Phip - Ip * Phipp) / (It * Phip**3)

g2_0_exact = 186.0 * zeta(5) / (49.0 * zeta(3)**2)
z_conv_grid = np.concatenate([np.geomspace(5e-3, 1.0, 40), np.linspace(1.2, 30.0, 60)])
g2_ratio_vals = np.array([g2_over_g_exact(z) for z in z_conv_grid])
min_g2_ratio = float(np.min(g2_ratio_vals))
err_g2_0 = abs(g2_ratio_vals[0] - g2_0_exact)
asymp_30 = 4.0 * 30.0**2 - 4.0 * 30.0 + 1.0
rel_err_30 = abs(g2_ratio_vals[-1] - asymp_30) / asymp_30
print(f"  Exact z->0 limit: g''(0) = 186*zeta(5)/(49*zeta(3)^2) = {g2_0_exact:.10f} (at z=5e-3: {g2_ratio_vals[0]:.10f}, diff={err_g2_0:.2e})")
print(f"  Scaled curvature g''(L)/g(L) on z in [5e-3, 30]: min = {min_g2_ratio:.6f} > 0, at z=30: {g2_ratio_vals[-1]:.3f} (asymp 4z^2-4z+1 = {asymp_30:.1f}, rel={rel_err_30:.2e})")
assert err_g2_0 < 5e-5 and min_g2_ratio > 2.724 and rel_err_30 < 1e-5

# 2d. Machine-Precision LP Dual Certificates for Universal BCS Lower Bound Theorem
def certify_I1_max(L1, K1):
    z0 = optimize.brentq(lambda z: float(Phi_v(z)) - L1, 1e-8, 40.0)
    s0 = z0**2
    if K1 <= 1.0 + 1e-12:
        val = float(I_v(z0))
        return val, {"s1": s0, "s2": s0, "w1": 1.0, "beta": 1.0/s0, "c0": val, "c1": 0.0, "c2": 0.0,
                     "dual": val, "gap": 0.0, "min_g": 0.0}

    def s2_from_s1(s1):
        p1 = float(Phi_v(np.sqrt(s1)))
        def eq(ls2):
            s2 = np.exp(ls2)
            p2 = float(Phi_v(np.sqrt(s2)))
            w1 = (p2 - L1) / (p2 - p1)
            w2 = 1.0 - w1
            return 1.0 + w1 * w2 * (s2 - s1)**2 / (s1 * s2) - K1
        lo = np.log(s0 * (1.0 + 1e-10))
        hi = np.log(max(1600.0, s0 * 100.0 * K1))
        while eq(hi) < 0 and hi < 30.0:
            hi += 5.0
        if eq(hi) < 0:
            return None
        return np.exp(optimize.brentq(eq, lo, hi, xtol=1e-13, rtol=1e-13))

    def obj_ls1(ls1):
        s1 = np.exp(ls1)
        s2 = s2_from_s1(s1)
        if s2 is None:
            return 1.0
        p1, p2 = float(Phi_v(np.sqrt(s1))), float(Phi_v(np.sqrt(s2)))
        w1 = (p2 - L1) / (p2 - p1)
        return -(w1 * float(I_v(np.sqrt(s1))) + (1.0 - w1) * float(I_v(np.sqrt(s2))))

    ls1_grid = np.linspace(np.log(1e-6), np.log(s0 * 0.9999), 200)
    vals = [obj_ls1(x) for x in ls1_grid]
    bi = int(np.argmin(vals))
    res = optimize.minimize_scalar(obj_ls1, bounds=(ls1_grid[max(0, bi-2)], ls1_grid[min(len(ls1_grid)-1, bi+2)]),
                                   method='bounded', options={'xatol': 1e-12})
    ls1_opt = res.x

    def dI_ds(s):
        z = np.sqrt(s)
        return float(I_sp.derivative()(z)) / (2.0 * z) if z <= 40.0 else 0.0

    def get_c(s1_, s2_, beta_):
        A = np.array([
            [1.0, float(Phi_v(np.sqrt(s1_))), beta_*s1_ + 1.0/(beta_*s1_)],
            [1.0, float(Phi_v(np.sqrt(s2_))), beta_*s2_ + 1.0/(beta_*s2_)],
            [0.0, float(dPhi_ds_v(np.sqrt(s1_))), beta_ - 1.0/(beta_*s1_**2)]
        ])
        rhs = np.array([float(I_v(np.sqrt(s1_))), float(I_v(np.sqrt(s2_))), dI_ds(s1_)])
        return np.linalg.solve(A, rhs)

    def residual_s1(ls1_):
        s1_ = np.exp(ls1_)
        s2_ = s2_from_s1(s1_)
        p1_, p2_ = float(Phi_v(np.sqrt(s1_))), float(Phi_v(np.sqrt(s2_)))
        w1_ = (p2_ - L1) / (p2_ - p1_)
        w2_ = 1.0 - w1_
        beta_ = np.sqrt((w1_/s1_ + w2_/s2_) / (w1_*s1_ + w2_*s2_))
        c0_, c1_, c2_ = get_c(s1_, s2_, beta_)
        return c1_ * float(dPhi_ds_v(np.sqrt(s2_))) + c2_ * (beta_ - 1.0/(beta_*s2_**2)) - dI_ds(s2_)

    step = 1e-3
    if residual_s1(ls1_opt - step) * residual_s1(ls1_opt + step) < 0:
        ls1_opt = optimize.brentq(residual_s1, ls1_opt - step, ls1_opt + step, xtol=1e-13, rtol=1e-13)

    s1 = np.exp(ls1_opt)
    s2 = s2_from_s1(s1)
    p1, p2 = float(Phi_v(np.sqrt(s1))), float(Phi_v(np.sqrt(s2)))
    w1 = (p2 - L1) / (p2 - p1)
    w2 = 1.0 - w1
    primal = w1 * float(I_v(np.sqrt(s1))) + w2 * float(I_v(np.sqrt(s2)))
    beta = np.sqrt((w1/s1 + w2/s2) / (w1*s1 + w2*s2))
    c0, c1, c2 = get_c(s1, s2, beta)
    assert c2 > 0.0, f"Dual multiplier c2 must be positive, got {c2}"

    # Verify global nonnegativity of g(s) on [1e-10, 1e6] + analytic endpoint bounds:
    s_test = np.unique(np.concatenate([
        np.logspace(-10, 6, 40000),
        np.linspace(max(1e-10, s1*0.9), s1*1.1, 2000),
        np.linspace(max(1e-10, s2*0.9), s2*1.1, 2000)
    ]))
    g_test = c0 + c1 * Phi_v(np.sqrt(s_test)) + c2 * (beta * s_test + 1.0 / (beta * s_test)) - I_v(np.sqrt(s_test))
    min_g = float(np.min(g_test))
    # Analytic endpoint check:
    #   For s < 1e-10: Phi(sqrt(s)) >= 0, I <= 1, and if c1 < 0 then c1*Phi(sqrt(1e-10)) >= c1*1e-10,
    #     while c2/(beta*s) >= c2/(beta*1e-10) >> 1 + |c0|.
    #   For s > 1e6: c2*beta*s grows linearly in s, while |c1|*Phi(sqrt(s)) = O(ln s) and I = 0.
    assert c2 / (beta * 1e-10) > abs(c0) + abs(c1) + 2.0, "Left asymptotic bound not yet dominant!"
    assert c2 * beta * 1e6 > abs(c0) + abs(c1) * np.log(2 * np.exp(GAMMA_E) * 1e3 / np.pi) + 2.0, "Right asymptotic bound not yet dominant!"
    # Derivative check for s > 1e6: d/ds [c2*beta*s + c1*Phi(sqrt(s))] = c2*beta + c1*(1-I)/(2s) > 0
    assert c2 * beta > abs(c1) / (2.0 * 1e6), "Right monotonicity check failed!"
    # Derivative check for s < 1e-10: d/ds [c2/(beta*s) + c1*Phi - I] = -c2/(beta*s^2) + O(1) < 0
    assert c2 / (beta * 1e-20) > abs(c1) + 10.0, "Left monotonicity check failed!"

    c0_cert = c0 + max(0.0, -min_g)
    dual_cert = c0_cert + c1 * L1 + c2 * 2.0 * np.sqrt(K1)
    return primal, {
        "s1": s1, "s2": s2, "w1": w1, "beta": beta, "c0": c0_cert, "c1": c1, "c2": c2,
        "dual": dual_cert, "gap": dual_cert - primal, "min_g": min_g
    }

print("\n[2d] Machine-precision LP dual certificates for Theorem 1 (Universal BCS Lower Bound):")
cert_store = {}
for label, T1, T2, Tc2, dc1_list in [
    ("van Hove (3.5K, 1.2K, Tc2<=1.5K)", 3.5, 1.2, 1.5, [0.80, 1.00, 1.30]),
    ("van Hove (3.5K, 1.2K, Tc2<=1.4K)", 3.5, 1.2, 1.4, [0.80, 1.00, 1.30]),
    ("p=-0.05  (2.2K, 1.18K, Tc2<=1.45K)", 2.2, 1.18, 1.45, [0.80, 1.00, 1.15]),
]:
    L1 = np.log(T1 / T2)
    L2 = np.log(Tc2 / T2)
    z2_iso = optimize.brentq(lambda z: float(Phi_v(z)) - L2, 1e-8, 40.0)
    I2_min = float(I_v(z2_iso))
    print(f"\n  Case: {label} (L1={L1:.4f}, L2={L2:.4f}, I2_min={I2_min:.5f})")
    for dc1 in dc1_list:
        K1 = C_BCS_JUMP / dc1
        I1_primal, cert = certify_I1_max(L1, K1)
        I1_dual = cert["dual"]
        assert abs(cert["gap"]) < 1e-12, f"Duality gap too large: {cert['gap']}"
        assert cert["min_g"] > -1e-9, f"Dual violation: {cert['min_g']}"
        lb = C_BCS_JUMP * ((I2_min - I1_dual) / (1.0 - I1_dual))**2
        # Compare with exact experimental limits:
        #   (i) 5% of primary jump Delta C1 / T1 (calorimetry eta <= 0.05 => Delta C2/(gT2) <= 0.05 * dc1)
        #  (ii) Exact Section 1 horizontal elastocaloric limit: r2 <= 5.263% => Delta C2/(gT2) <= R2_LIM_HORIZ * 0.55 = 0.02895
        # (iii) Exact Section 1 arbitrary-slope elastocaloric limit: r2 <= 6.860% => Delta C2/(gT2) <= R2_LIM_ANY * 0.55 = 0.03773
        K2_req_5pct_dC1 = lb / (0.05 * dc1)
        K2_req_ece_horiz = lb / (R2_LIM_HORIZ * CPLUS_HU)
        K2_req_ece_any = lb / (R2_LIM_ANY * CPLUS_HU)
        cert_store[(T1, T2, Tc2, dc1)] = (lb, I1_dual, K2_req_5pct_dC1, K2_req_ece_horiz, K2_req_ece_any)
        print(f"    dC1/gT1={dc1:.2f} (K1={K1:.3f}): I1_max={I1_dual:.6f} (gap={cert['gap']:.1e}, min_g={cert['min_g']:.1e}) "
              f"=> K2*(dC2/gT2) >= {lb:.4f} | K2_min(eta<=5%)={K2_req_5pct_dC1:.1f}, K2_min(ECE_h)={K2_req_ece_horiz:.1f}, K2_min(ECE_any)={K2_req_ece_any:.1f}")

# Monte Carlo adversarial stress-test of Theorem 1: 5000 random multi-band distributions
rng = np.random.default_rng(4925)
T1_mc, T2_mc, Tc2_max_mc = 3.5, 1.2, 1.5
L1_mc = np.log(T1_mc / T2_mc)
L2_max_mc = np.log(Tc2_max_mc / T2_mc)
z2_mc = optimize.brentq(lambda z: float(Phi_v(z)) - L2_max_mc, 1e-8, 40.0)
I2_min_mc = float(I_v(z2_mc))
n_valid = 0
min_ratio_obs = np.inf
for _ in range(5000):
    M = int(rng.integers(3, 15))
    w_r = rng.dirichlet(np.ones(M))
    # Random non-negative f1^2, f2^2 spanning diverse kurtoses
    f1_r = np.abs(rng.normal(0, 1, M))**rng.uniform(0.5, 2.5)
    f2_r = np.abs(rng.normal(0, 1, M))**rng.uniform(0.5, 2.5)
    if np.sum(w_r * f1_r**2) < 1e-8 or np.sum(w_r * f2_r**2) < 1e-8:
        continue
    res_r = exact_schur_bcs(w_r, f1_r, f2_r, T1_mc, T2_mc)
    if res_r["Tc2"] <= Tc2_max_mc and res_r["K1"] <= C_BCS_JUMP / 0.80:
        n_valid += 1
        assert res_r["condenses"], "Theorem 1 implies condensation MUST occur!"
        lb_ref = cert_store[(3.5, 1.2, 1.5, 0.80)][0]
        ratio = (res_r["K2"] * res_r["dC2"]) / lb_ref
        min_ratio_obs = min(min_ratio_obs, ratio)
        assert ratio >= 1.0 - 1e-9, f"Theorem 1 violated! ratio={ratio}"
print(f"\n  Adversarial stress test (5000 random multi-band FS): {n_valid} valid (Tc2<=1.5K, dC1>=0.80),")
print(f"    0 violations! min observed [K2*dC2 / LB] = {min_ratio_obs:.4f} >= 1.0000")

# 2e. 3-Band Strained Sr2RuO4 Tight-Binding Model (arXiv:2209.03896 App. C, Table II)
print("\n[2e] 3-Band Strained Sr2RuO4 Tight-Binding Calculation & Grid Convergence:")
t1, t2, t3, t4, t5, tp, mu_tb, lam_mat, nu_tb = 88.0, 9.0, 80.0, 40.0, 5.0, 4.0, 109.0, 22.5, 0.508

def get_bands_3b(kx, ky, p):
    cx, cy = np.cos(kx), np.cos(ky)
    sx, sy = np.sin(kx), np.sin(ky)
    c2x, c2y = np.cos(2*kx), np.cos(2*ky)
    s2x, s2y = np.sin(2*kx), np.sin(2*ky)
    ap = 1.0 - p
    bp = 1.0 + nu_tb * p
    exz = -2*t1*ap*cx - 2*t2*bp*cy - mu_tb
    eyz = -2*t1*bp*cy - 2*t2*ap*cx - mu_tb
    exy = -2*t3*(ap*cx + bp*cy) - 4*t4*cx*cy - 2*t5*(ap*c2x + bp*c2y) - mu_tb
    g = -4*tp*sx*sy

    N = len(kx)
    H = np.zeros((N, 3, 3), dtype=np.complex128)
    H[:, 0, 0] = exz; H[:, 1, 1] = eyz; H[:, 2, 2] = exy
    H[:, 0, 1] = g - 1j*lam_mat; H[:, 1, 0] = g + 1j*lam_mat
    H[:, 0, 2] = 1j*lam_mat; H[:, 2, 0] = -1j*lam_mat
    H[:, 1, 2] = -lam_mat; H[:, 2, 1] = -lam_mat
    evals, evecs = np.linalg.eigh(H)

    dHx = np.zeros((N, 3, 3), dtype=np.complex128)
    dHx[:, 0, 0] = 2*t1*ap*sx; dHx[:, 1, 1] = 2*t2*ap*sx
    dHx[:, 2, 2] = 2*t3*ap*sx + 4*t4*sx*cy + 4*t5*ap*s2x
    dHx[:, 0, 1] = -4*tp*cx*sy; dHx[:, 1, 0] = -4*tp*cx*sy

    dHy = np.zeros((N, 3, 3), dtype=np.complex128)
    dHy[:, 0, 0] = 2*t2*bp*sy; dHy[:, 1, 1] = 2*t1*bp*sy
    dHy[:, 2, 2] = 2*t3*bp*sy + 4*t4*cx*sy + 4*t5*bp*s2y
    dHy[:, 0, 1] = -4*tp*sx*cy; dHy[:, 1, 0] = -4*tp*sx*cy

    vx = np.einsum('nij,njk,nik->ni', evecs.conj(), dHx, evecs).real
    vy = np.einsum('nij,njk,nik->ni', evecs.conj(), dHy, evecs).real
    return evals, vx, vy

def extract_fs_3b(p, Ngrid=250):
    ks = np.linspace(0.0, np.pi, Ngrid)
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    evals, _, _ = get_bands_3b(KX.ravel(), KY.ravel(), p)
    evals = evals.reshape(Ngrid, Ngrid, 3)
    dk = np.pi / (Ngrid - 1)
    pts = []
    for b in range(3):
        E = evals[:, :, b]
        s_min = np.minimum(np.minimum(E[:-1, :-1], E[1:, :-1]), np.minimum(E[1:, 1:], E[:-1, 1:]))
        s_max = np.maximum(np.maximum(E[:-1, :-1], E[1:, :-1]), np.maximum(E[1:, 1:], E[:-1, 1:]))
        ii, jj = np.where((s_min <= 0.0) & (s_max >= 0.0))
        for i, j in zip(ii, jj):
            corners = [(i, j, E[i, j]), (i+1, j, E[i+1, j]), (i+1, j+1, E[i+1, j+1]), (i, j+1, E[i, j+1])]
            cross = []
            for a, c in [(0,1),(1,2),(2,3),(3,0)]:
                ia, ja, ea = corners[a]; ic, jc, ec = corners[c]
                if (ea <= 0 and ec > 0) or (ea > 0 and ec <= 0):
                    t = -ea / (ec - ea)
                    cross.append(((ia + t*(ic-ia))*dk, (ja + t*(jc-ja))*dk))
            if len(cross) == 2:
                (x1,y1),(x2,y2) = cross
                pts.append((0.5*(x1+x2), 0.5*(y1+y2), np.hypot(x2-x1, y2-y1), b))
    kx = np.array([q[0] for q in pts])
    ky = np.array([q[1] for q in pts])
    dl = np.array([q[2] for q in pts])
    bd = np.array([q[3] for q in pts], dtype=int)
    _, vx, vy = get_bands_3b(kx, ky, p)
    idx = np.arange(len(kx))
    vF = np.hypot(vx[idx, bd], vy[idx, bd])
    w = 4.0 * dl / ((2.0 * np.pi)**2 * vF)
    return kx, ky, w, bd

# Verify Lifshitz strain p_vH where gamma band crosses E(0, pi) = 0
p_vh = optimize.brentq(lambda p: float(get_bands_3b(np.array([0.0]), np.array([np.pi]), p)[0][0, 1]), -0.09, -0.05)
print(f"  Exact Lifshitz strain at (0, pi): p_vH = {p_vh:.5f} (matches 2209.03896 p = -0.076)")
assert abs(p_vh - (-0.0769)) < 1e-3

# Grid convergence test at p = -0.075 (hardest point, closest to van Hove!)
conv_vals = []
for Ng in [150, 250, 400]:
    kx0, ky0, w0, _ = extract_fs_3b(0.0, Ngrid=Ng)
    kxv, kyv, wv, _ = extract_fs_3b(-0.075, Ngrid=Ng)
    rat_N = np.sum(wv) / np.sum(w0)
    rat_d = np.sum(wv * (np.cos(kxv) - np.cos(kyv))**2) / np.sum(w0 * (np.cos(kx0) - np.cos(ky0))**2)
    rat_dxy = np.sum(wv * (np.sin(kxv)*np.sin(kyv))**2) / np.sum(w0 * (np.sin(kx0)*np.sin(ky0))**2)
    conv_vals.append((Ng, rat_N, rat_d, rat_dxy))
    print(f"  Convergence Ngrid={Ng:3d}: N(-0.075)/N(0)={rat_N:.5f}, lam_d/0={rat_d:.5f}, lam_dxy/0={rat_dxy:.5f}")
assert abs(conv_vals[2][1] - conv_vals[1][1]) / conv_vals[2][1] < 2e-3
assert abs(conv_vals[2][2] - conv_vals[1][2]) / conv_vals[2][2] < 3e-3
assert abs(conv_vals[2][3] - conv_vals[1][3]) / conv_vals[2][3] < 1e-3

# Full coupling evolution & exact BCS table at Ngrid = 300
kx0, ky0, w0, _ = extract_fs_3b(0.0, Ngrid=300)
ref_lams = {
    "N": np.sum(w0),
    "d": np.sum(w0 * (np.cos(kx0) - np.cos(ky0))**2),
    "dyz": np.sum(w0 * np.sin(0.5*ky0)**2),
    "dxy": np.sum(w0 * (np.sin(kx0)*np.sin(ky0))**2),
    "g": np.sum(w0 * (np.sin(kx0)*np.sin(ky0)*(np.cos(kx0)-np.cos(ky0)))**2),
    "dxz": np.sum(w0 * np.sin(0.5*kx0)**2),
}
print("\n  Bare pairing weight <f^2>_FS(p) / <f^2>_FS(0) vs strain p (Ngrid=300):")
for p in [0.0, -0.02, -0.05, -0.075]:
    kx, ky, w, _ = extract_fs_3b(p, Ngrid=300)
    rN = np.sum(w) / ref_lams["N"]
    rd = np.sum(w * (np.cos(kx) - np.cos(ky))**2) / ref_lams["d"]
    rdyz = np.sum(w * np.sin(0.5*ky)**2) / ref_lams["dyz"]
    rdxy = np.sum(w * (np.sin(kx)*np.sin(ky))**2) / ref_lams["dxy"]
    rg = np.sum(w * (np.sin(kx)*np.sin(ky)*(np.cos(kx)-np.cos(ky)))**2) / ref_lams["g"]
    rdxz = np.sum(w * np.sin(0.5*kx)**2) / ref_lams["dxz"]
    print(f"    p={p:6.3f}: N/N0={rN:.4f} | Mx-even: d={rd:.4f}, dyz={rdyz:.4f} | Mx-odd: dxy={rdxy:.4f}, g={rg:.4f}, dxz={rdxz:.4f}")
    if p == -0.075:
        assert abs(rdxy - 1.0) < 0.015 and abs(rg - 1.0) < 0.015 and abs(rdxz - 1.0) < 0.015
        assert rd > 1.30 and rdyz > 1.30

# Exact BCS Catch-22 at p = -0.05 (T1=2.2, T2=1.18) and p = -0.075 (T1=3.5, T2=1.2)
print("\n  Exact self-consistent 2-component BCS on 3-band Sr2RuO4 (required bare Tc2 & jump ratio eta):")
for p, T1, T2 in [(-0.05, 2.20, 1.18), (-0.075, 3.50, 1.20)]:
    kx, ky, w, _ = extract_fs_3b(p, Ngrid=300)
    f_sp = np.cos(kx) + np.cos(ky) + 0.65 * (np.cos(2*kx) + np.cos(2*ky))
    f_d = np.cos(kx) - np.cos(ky)
    f_g = np.sin(kx) * np.sin(ky) * (np.cos(kx) - np.cos(ky))
    f_dxy = np.sin(kx) * np.sin(ky)
    f_dyz = np.sin(0.5 * ky)
    f_dxz = np.sin(0.5 * kx)
    print(f"    [p={p:6.3f}, T1={T1:.2f} K, T2={T2:.2f} K]:")
    for name, f1, f2 in [("s' + i d_xy", f_sp, f_dxy), ("d + i g", f_d, f_g),
                         ("d + i d_xy", f_d, f_dxy), ("d_yz + i d_xz (in-plane)", f_dyz, f_dxz)]:
        r = exact_schur_bcs(w, f1, f2, T1, T2)
        # Also check whether T2 > 0 EVEN EXISTS if bare Tc2 is capped at physical 1.50 K!
        # Compute maximum possible T2 when Tc2 = 1.50 K (checking if Tc2_req(T2->0) <= 1.50 K):
        # At T2 -> 0, primary gap Delta1(0) satisfies ln(Delta1(0)/T1) ~ ... check at T=0.05 K!
        r_low = exact_schur_bcs(w, f1, f2, T1, 0.05)
        quenched_at_15 = (r_low["Tc2"] > 1.50)
        print(f"      {name:24s}: K1={r['K1']:.2f}, K2={r['K2']:.2f}, r_GL={r['r_GL']:.3f}, "
              f"Tc2_req={r['Tc2']:.3f}K, eta={100*r['eta']:.1f}%, quenched(Tc2<=1.5K)={quenched_at_15}")
        if p == -0.075:
            assert r["Tc2"] > 1.70, f"Expected Tc2_req > 1.7 K at van Hove for {name}"

# 2f. Direct Quantitative Audit of Roising et al. (arXiv:2209.03896)
print("\n[2f] Quantitative Audit of Roising et al. (PRB 2022, arXiv:2209.03896):")
# (i) Bug 1: Eq. (13) sign error (+beta_ab instead of -beta_ab) & T_c/T_TRSB vs T_c1/T_c2
kx5, ky5, w5, _ = extract_fs_3b(-0.05, Ngrid=300)
w5n = w5 / np.sum(w5)
fa5 = np.cos(kx5) + np.cos(ky5) + 0.65 * (np.cos(2*kx5) + np.cos(2*ky5))
fb5 = np.sin(kx5) * np.sin(ky5)
T1_5, T2_5 = 2.20, 1.18
ma5, mb5 = float(np.sum(w5n * fa5**2)), float(np.sum(w5n * fb5**2))
cb5 = 7.0 * zeta(3) / (16.0 * np.pi**2 * T1_5**2)
ba5 = cb5 * float(np.sum(w5n * fa5**4))
bb5 = cb5 * float(np.sum(w5n * fb5**4))
bab5 = cb5 * float(np.sum(w5n * fa5**2 * fb5**2))
det5 = ba5 * bb5 - bab5**2
r_GL5 = (bab5 * ma5) / (ba5 * mb5)
Tc2_GL5 = T2_5 * (T1_5 / T2_5)**r_GL5
D0sq_GL5 = ma5 * np.log(T1_5 / T2_5) / (2.0 * ba5)
z_GL5 = np.sqrt(D0sq_GL5) * np.abs(fa5) / (2.0 * T2_5)
Ia_GL5 = float(np.sum(w5n * fa5**2 * I_v(z_GL5))) / ma5
Ib_GL5 = float(np.sum(w5n * fb5**2 * I_v(z_GL5))) / ma5
B_eq14 = (ba5 / det5) * ((mb5 / ma5) * (T1_5 / T2_5) * ba5 - bab5)
A_corr = -(bab5 / ba5) * B_eq14
A_bug13 = -(bab5 / det5) * (bab5 + (mb5 / ma5) * (T1_5 / T2_5) * ba5)
eta_bug13 = (T1_5 / T2_5) * (A_bug13 * Ia_GL5 + B_eq14 * Ib_GL5)
print(f"  Bug 1 (Eq. 13 +beta_ab sign error at p=-0.05 s'+id_xy): A_true={A_corr:.3f} vs A_Eq13={A_bug13:.3f} => unphysical eta={100*eta_bug13:.2f}% < 0!")
assert eta_bug13 < 0.0 and abs(A_corr + (bab5/ba5)*B_eq14) < 1e-12

# (ii) Bug 2: Constant-beta(Tc1) GL gap overshoot & artificial I(z) suppression (isotropic check)
c_gl = 8.0 * np.pi**2 / (7.0 * zeta(3))
for lbl, frac in [("p=-0.05 (1.18/2.20)", 1.18/2.20), ("van Hove (1.20/3.50)", 1.20/3.50)]:
    L = np.log(1.0 / frac)
    z_bcs = optimize.brentq(lambda z: float(Phi_v(z)) - L, 1e-8, 30.0)
    d_bcs = 2.0 * frac * z_bcs
    d_gl_log = np.sqrt(c_gl * L)
    z_gl_log = d_gl_log / (2.0 * frac)
    overshoot = (d_gl_log / d_bcs - 1.0) * 100.0
    I_supp = float(I_v(z_bcs)) / float(I_v(z_gl_log))
    print(f"  Bug 2 ({lbl}): Delta_GL(log)/Delta_BCS = +{overshoot:.1f}%, I(z_BCS)/I(z_GL) = {I_supp:.2f}x suppression!")
    if frac < 0.4:
        assert overshoot > 75.0 and I_supp > 40.0

# (iii) Bug 4: Realistic strain-inhomogeneity smearing of T_mu(eps) using Li et al. (2021) Eq. (S6)
fwhm_0 = 50.0   # mK zero-strain FWHM in Li et al. (2021) Fig. S3
sig_intr = fwhm_0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))  # 21.23 mK
strain_inhom = 0.08  # 8% FWHM in sample S4 (Li 2021 Eq. S6)
# At p=-0.02 (-0.12% strain) to p=-0.075 (-0.44% strain), |dT_mu/deps| <= 1.0 K/% (100 K):
for lbl, eps_pct, dTmu_deps_K_per_pct in [("p=-0.02 (eps=-0.12%)", 0.12, 1.0),
                                          ("p=-0.03 (eps=-0.17%)", 0.17, 1.0),
                                          ("van Hove (eps=-0.44%)", 0.44, 1.0)]:
    fwhm_strain = dTmu_deps_K_per_pct * 1000.0 * strain_inhom * eps_pct  # mK
    sig_strain = fwhm_strain / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    sig_tot = np.hypot(sig_intr, sig_strain)
    print(f"  Bug 4 ({lbl}): sigma_strain={sig_strain:.1f} mK, sigma_tot={sig_tot:.1f} mK (vs 2209.03896 uniform 100 mK!)")
    assert sig_tot < 27.0


# ============================================================================
# SECTION 3: Normal-State muSR Channel (arXiv:2611.27240 + 2512.24585 + 2001.08152)
# ============================================================================
banner("SECTION 3: Normal-State muSR Anisotropy, LF Decoupling, Triple Vise & Stress")

# 3a. Exact Analytical Markoff-Walstedt-Walker Dilute-Dipole Integrals + Convergence
print("\n[3a] Exact Markoff-Walstedt-Walker Anisotropic Dilute-Dipole Ratios:")

def markoff_dipole_constants(N_th=120, N_ph=240):
    # Integrate over theta in [0, pi] split at theta0 = arccos(1/sqrt(3)), pi/2, pi-theta0
    # and phi in 4 quadrants [0, pi/2], ... so ALL integrands (including sqrt(1-u^2) = sin(theta)
    # and |3cos^2(theta)-1| and |cos(phi)|) are C^infty smooth on every subinterval!
    th0 = np.arccos(1.0 / np.sqrt(3.0))
    th_edges = [0.0, th0, 0.5*np.pi, np.pi - th0, np.pi]
    x_t, w_t = np.polynomial.legendre.leggauss(N_th // 4)
    th_list, wth_list = [], []
    for a0, b0 in zip(th_edges[:-1], th_edges[1:]):
        th_list.append(0.5 * (b0 - a0) * x_t + 0.5 * (b0 + a0))
        wth_list.append(0.5 * (b0 - a0) * w_t)
    th = np.concatenate(th_list)
    w_th = np.concatenate(wth_list) * np.sin(th)  # sin(theta) dtheta

    xp, wp = np.polynomial.legendre.leggauss(N_ph // 4)
    ph_list, wph_list = [], []
    for q in range(4):
        a0, b0 = q * 0.5 * np.pi, (q + 1) * 0.5 * np.pi
        ph_list.append(0.5 * (b0 - a0) * xp + 0.5 * (b0 + a0))
        wph_list.append(0.5 * (b0 - a0) * wp)
    ph = np.concatenate(ph_list)
    w_ph = np.concatenate(wph_list)

    TH, PH = np.meshgrid(th, ph, indexing="ij")
    S, U = np.sin(TH), np.cos(TH)
    W = (np.outer(w_th, w_ph) / (4.0 * np.pi)).ravel()
    rx, ry, rz = (S * np.cos(PH)).ravel(), (S * np.sin(PH)).ravel(), U.ravel()

    def eval_m(mx, my, mz):
        dot = mx*rx + my*ry + mz*rz
        Dx, Dy, Dz = 3*dot*rx - mx, 3*dot*ry - my, 3*dot*rz - mz
        D = np.sqrt(3*dot**2 + 1.0)
        return np.array([
            np.sum(W * np.abs(Dz)),
            np.sum(W * (D**2 - Dz**2) / D),
            0.5 * np.sum(W * ((D**2 - Dx**2) + (D**2 - Dy**2)) / D)
        ])

    ic = eval_m(0.0, 0.0, 1.0)
    # By azimuthal symmetry around z, averaging XY over phi_m is identical to evaluating m=(1,0,0)
    # for <|Dz|> and (D^2-Dz^2)/D, and averaging (D^2-Dx^2) and (D^2-Dy^2) for ZF_ab!
    xy = eval_m(1.0, 0.0, 0.0)
    iab = 0.5 * (eval_m(1.0, 0.0, 0.0) + eval_m(0.0, 1.0, 0.0))
    um, wum = np.polynomial.legendre.leggauss(64)
    iso = np.zeros(3)
    for cth, wt in zip(um, wum):
        sth = np.sqrt(1.0 - cth**2)
        iso += (wt / 2.0) * eval_m(sth, 0.0, cth)
    return {"Isotropic": iso, "Ising-c": ic, "XY-plane": xy, "Ising-ab": iab}

res_dip_100 = markoff_dipole_constants(80, 160)
res_dip_250 = markoff_dipole_constants(140, 280)
# Check exact analytical identities & quadrature convergence:
assert abs(res_dip_250["Ising-c"][0] - 4.0 / (3.0 * np.sqrt(3.0))) < 1e-12
assert abs(res_dip_250["XY-plane"][0] - 2.0 / np.pi) < 1e-12
assert abs(res_dip_250["Isotropic"][1] / res_dip_250["Isotropic"][0] - 4.0 / 3.0) < 1e-6
assert np.max(np.abs(res_dip_250["XY-plane"] - res_dip_100["XY-plane"])) < 1e-10
assert np.max(np.abs(res_dip_250["XY-plane"] - res_dip_250["Ising-ab"])) < 1e-12

# Low-T Sr2RuO4 volume per Ru: a = 3.862 A, c = 12.723 A, Z = 2 => V0 = 94.88 A^3
V0_SRO = (3.862e-10)**2 * (12.723e-10) / 2.0
C_DIP_US = (2.0 * np.pi**2 / 3.0) * (1.0 / V0_SRO) * GAMMA_MU * MU0_OVER_4PI * MU_B * 1e-6  # us^-1 per (c*m/mu_B)
print(f"  Dipole prefactor C_dip = {C_DIP_US:.3f} us^-1 per (c*m/mu_B) [V0 = {V0_SRO*1e30:.2f} A^3/Ru]")
print(f"  {'Model':12s} {'<|Dz|>':>8s} {'ZFc/TFc':>9s} {'ZFab/TFc':>9s} {'ZFab/ZFc':>9s} {'c*m(ZF=0.04)':>14s}")
cm_inv_store = {}
for name in ["Isotropic", "Ising-c", "XY-plane", "Ising-ab"]:
    tf_c, zf_c, zf_ab = res_dip_250[name]
    cm_ppm = 1e6 * 0.04 / (C_DIP_US * zf_c)
    cm_inv_store[name] = cm_ppm * 1e-6
    print(f"  {name:12s} {tf_c:8.5f} {zf_c/tf_c:9.4f} {zf_ab/tf_c:9.4f} {zf_ab/zf_c:9.4f} {cm_ppm:10.1f} ppm")

# Finite-time window cross-check (t in [0, 12] us, a*t in [0, 0.36]) via deterministic 3D dipole-cloud MC
def mc_finite_window(mode, N_samples=25000, N_dip=150, seed=4925):
    rng_mc = np.random.default_rng(seed)
    # Uniformly distributed N_dip dipoles in sphere of radius R = (3 N_dip / (4 pi))^(1/3) so n_d = 1
    R = (3.0 * N_dip / (4.0 * np.pi))**(1.0 / 3.0)
    # Process in chunks to keep memory small
    chunk = 5000
    Bx_all, By_all, Bz_all = [], [], []
    for _ in range(N_samples // chunk):
        u_r = rng_mc.uniform(0.0, 1.0, (chunk, N_dip))
        r = R * np.cbrt(u_r)
        cos_t = rng_mc.uniform(-1.0, 1.0, (chunk, N_dip))
        sin_t = np.sqrt(1.0 - cos_t**2)
        phi = rng_mc.uniform(0.0, 2*np.pi, (chunk, N_dip))
        rx, ry, rz = sin_t * np.cos(phi), sin_t * np.sin(phi), cos_t
        if mode == "Isotropic":
            cm = rng_mc.uniform(-1.0, 1.0, (chunk, N_dip))
            sm = np.sqrt(1.0 - cm**2)
            pm = rng_mc.uniform(0.0, 2*np.pi, (chunk, N_dip))
            mx, my, mz = sm * np.cos(pm), sm * np.sin(pm), cm
        elif mode == "Ising-c":
            mx = np.zeros((chunk, N_dip)); my = np.zeros((chunk, N_dip))
            mz = rng_mc.choice([-1.0, 1.0], (chunk, N_dip))
        elif mode == "XY-plane":
            pm = rng_mc.uniform(0.0, 2*np.pi, (chunk, N_dip))
            mx, my, mz = np.cos(pm), np.sin(pm), np.zeros((chunk, N_dip))
        inv_r3 = 1.0 / (r**3)
        dot = mx*rx + my*ry + mz*rz
        Bx_all.append(np.sum((3*dot*rx - mx) * inv_r3, axis=1))
        By_all.append(np.sum((3*dot*ry - my) * inv_r3, axis=1))
        Bz_all.append(np.sum((3*dot*rz - mz) * inv_r3, axis=1))
    Bx = np.concatenate(Bx_all); By = np.concatenate(By_all); Bz = np.concatenate(Bz_all)
    B = np.sqrt(Bx**2 + By**2 + Bz**2)
    # Match TF rate a_TF = 0.030 us^-1 using analytical a_TF_unit = (2*pi^2/3) * <|Dz|>
    a_unit = (2.0 * np.pi**2 / 3.0) * res_dip_250[mode][0]
    scale = 0.030 / a_unit
    t_arr = np.linspace(0.0, 12.0, 61)
    G_tf = np.mean(np.cos(np.outer(scale * Bz, t_arr)), axis=0)
    cos_Bt = np.cos(np.outer(scale * B, t_arr))
    G_zfc = np.mean((Bz/B)[:, None]**2 + (1.0 - (Bz/B)[:, None]**2) * cos_Bt, axis=0)
    G_zfa = np.mean((Bx/B)[:, None]**2 + (1.0 - (Bx/B)[:, None]**2) * cos_Bt, axis=0)
    fit_exp = lambda G: optimize.minimize_scalar(lambda l: float(np.sum((G - np.exp(-l*t_arr))**2)), bounds=(0, 0.2), method='bounded').x
    return fit_exp(G_zfc), fit_exp(G_zfa), fit_exp(G_tf)

print("\n  Finite-time-window cross-check (t in [0, 12] us, a_TF = 0.030 us^-1, N_samples=25000):")
for mode in ["Isotropic", "Ising-c", "XY-plane"]:
    l_zfc, l_zfa, l_tf = mc_finite_window(mode)
    print(f"    {mode:10s}: ZFc/TFc = {l_zfc/l_tf:.3f}, ZFab/TFc = {l_zfa/l_tf:.3f}, ZFab/ZFc = {l_zfa/l_zfc:.3f}")
    if mode == "XY-plane":
        assert 1.44 <= l_zfc / l_tf <= 1.54, f"XY ZFc/TFc out of range: {l_zfc/l_tf}"
        assert 1.35 <= l_zfa / l_tf <= 1.45, f"XY ZFab/TFc out of range: {l_zfa/l_tf}"
        assert l_zfa / l_zfc < 0.95
    if mode == "Ising-c":
        assert l_zfc / l_tf < 1.10 and l_zfa / l_zfc > 1.10

# 3b. Exact Analytical Uemura (1985) LF Static Lorentzian Kubo-Toyabe Decoupling
print("\n[3b] Exact Uemura (1985) Analytical LF Static Lorentzian Kubo-Toyabe Decoupling:")
def Gz_LKT_exact(t, a, w0):
    # Uemura et al., PRB 31, 546 (1985) Eq. (5), using SPHERICAL Bessel functions j_0, j_1!
    t = np.asarray(t, dtype=float)
    if w0 == 0.0:
        return (1.0 / 3.0) + (2.0 / 3.0) * (1.0 - a * t) * np.exp(-a * t)
    out = np.empty_like(t)
    for idx, ti in enumerate(t):
        if ti == 0.0:
            out[idx] = 1.0
        else:
            integ, _ = integrate.quad(
                lambda u: spherical_jn(0, w0 * u) * np.exp(-a * u),
                0.0, ti, limit=200, epsabs=1e-13, epsrel=1e-13
            )
            out[idx] = (1.0 - (a/w0) * spherical_jn(1, w0*ti) * np.exp(-a*ti)
                        - (a/w0)**2 * (spherical_jn(0, w0*ti) * np.exp(-a*ti) - 1.0)
                        - a * (1.0 + (a/w0)**2) * integ)
    return out

# Cross-check exact analytical formula vs direct 2D spherical integration at t->inf, finite t=5us, AND w0->0 ZF limit:
b_chk = 5.0
gz_inf_an = 1.0 + b_chk**(-2) - b_chk**(-1) * (1.0 + b_chk**(-2)) * np.arctan(b_chk)
gz_inf_2d, _ = integrate.dblquad(
    lambda mu, phi: (2.0/np.pi) * np.sin(phi)**2 * (np.tan(phi)*mu + b_chk)**2 / (np.tan(phi)**2 + b_chk**2 + 2*np.tan(phi)*b_chk*mu),
    0.0, np.pi/2.0, -1.0, 1.0, epsabs=1e-10
)
err_inf = abs(gz_inf_an - gz_inf_2d)

a_c, w0_c, t_c = 0.028, 0.20, 5.0
gz_fin_an = float(Gz_LKT_exact([t_c], a_c, w0_c)[0])
mu_q, w_mu = np.polynomial.legendre.leggauss(48)
w_mu = 0.5 * w_mu
def f_osc_lkt(b):
    w_tot = np.sqrt(b**2 + w0_c**2 + 2.0 * b * w0_c * mu_q)
    sin2_th = 1.0 - (b * mu_q + w0_c)**2 / (w_tot**2)
    return (4.0 / np.pi) * a_c * b**2 / (b**2 + a_c**2)**2 * np.sum(w_mu * sin2_th * np.cos(w_tot * t_c))
b_inf_c = w0_c / a_c
gz_inf_c = 1.0 + b_inf_c**(-2) - b_inf_c**(-1) * (1.0 + b_inf_c**(-2)) * np.arctan(b_inf_c)
b_edges = [0.0, 0.05, 0.2, 0.5, 1.5, 5.0, 15.0, 40.0, 100.0]
osc_val = sum(integrate.quad(f_osc_lkt, e0, e1, epsabs=1e-11, epsrel=1e-11, limit=200)[0] for e0, e1 in zip(b_edges[:-1], b_edges[1:]))
tail_val, _ = integrate.quad(lambda b: (8.0 * a_c / (3.0 * np.pi)) / (b**2 + a_c**2), 100.0, np.inf, weight="cos", wvar=t_c, limit=200)
gz_fin_2d = gz_inf_c + osc_val + tail_val
err_fin = abs(gz_fin_an - gz_fin_2d)
err_zf_lim = abs(float(Gz_LKT_exact([t_c], a_c, 1e-4)[0]) - float(Gz_LKT_exact([t_c], a_c, 0.0)[0]))
print(f"  Cross-check vs direct 2D integral: t->inf diff = {err_inf:.2e}, finite t=5us diff = {err_fin:.2e}, w0->0 ZF diff = {err_zf_lim:.2e}")
assert err_inf < 1e-9 and err_fin < 1e-6 and err_zf_lim < 1e-8

gamma_mu_mT = GAMMA_MU * 1e-9  # 0.851616 us^-1 / mT
t_fit = np.linspace(0.0, 10.0, 101)
for a_val in [0.025, 0.028]:
    rates = []
    for BL in [0.0, 0.075, 0.2, 0.5, 1.0, 2.0]:
        gz = Gz_LKT_exact(t_fit, a_val, gamma_mu_mT * BL)
        l_eff = optimize.minimize_scalar(lambda l: float(np.sum((gz - np.exp(-l*t_fit))**2)), bounds=(0, 0.5), method='bounded').x
        rates.append((BL, l_eff))
    # Compute exact half-decoupling field B_{1/2} where Lambda_eff(B_{1/2}) = 0.5 * Lambda_eff(0)
    lam0 = rates[0][1]
    def f_half(BL):
        gz = Gz_LKT_exact(t_fit, a_val, gamma_mu_mT * BL)
        return optimize.minimize_scalar(lambda l: float(np.sum((gz - np.exp(-l*t_fit))**2)), bounds=(0, 0.5), method='bounded').x - 0.5 * lam0
    B_half = optimize.brentq(f_half, 0.05, 2.0, xtol=1e-4)
    print(f"  a={a_val:.3f} us^-1 (B_a={a_val/gamma_mu_mT:.4f} mT, B_1/2={B_half:.3f} mT): " +
          ", ".join(f"{BL:g}mT->{r:.4f}" for BL, r in rates))
    assert rates[1][1] > 0.028 and rates[4][1] < 0.0085

# 3c. Dipolar-Calorimetric-Zeeman-Susceptibility Triple Vise
print("\n[3c] Dipolar-Calorimetric-Zeeman-Susceptibility Triple Vise:")
zeeman_nuc_mK_T = (MU_N / K_B) * 1e3      # 0.366 mK/T
zeeman_mu_mK_T = (MU_MU / K_B) * 1e3      # 3.252 mK/T (2*mu_mu*B/kB = 6.50 mK/T)
zeeman_e_K_T = MU_B / K_B                 # 0.67171 K/T
x_1muB_0p5T_2K = (MU_B * 0.5) / (K_B * 2.0)  # 0.16793
print(f"  Zeeman scales: nuclear = {zeeman_nuc_mK_T:.3f} mK/T, muon (2*mu_mu) = {2*zeeman_mu_mK_T:.2f} mK/T,")
print(f"                 1 mu_B electron = {zeeman_e_K_T:.4f} K/T => mu_B*B/(k_B*T) at (0.5T, 2K) = {x_1muB_0p5T_2K:.4f}")
assert zeeman_nuc_mK_T < 0.5 and 2 * zeeman_mu_mK_T < 7.0 and abs(x_1muB_0p5T_2K - 0.1679) < 2e-4

# Fit Ising (tanh) and Classical Langevin cluster moments to 2611.27240 Fig. 5a Sample A at T = 2.0 K:
# Observed approximate Lambda^TF(2 K) from Fig. 5a: 0.017 (80 mT), 0.020 (200 mT), 0.029 (500 mT), 0.037 (1.0 T),
# with high-T baseline Lambda_0 ~ 0.015 us^-1 and T->0 saturation Lambda_sat ~ 0.038 us^-1 => excess Delta Lambda(2K, B)
# reaches ~ 60% of saturation at B = 0.5 T (range 50%-75%).
def langevin(x):
    return np.where(np.abs(x) < 1e-5, x / 3.0, 1.0 / np.tanh(x) - 1.0 / x)

m_ising_lo = np.arctanh(0.50) / x_1muB_0p5T_2K
m_ising_mid = np.arctanh(0.61) / x_1muB_0p5T_2K
m_ising_hi = np.arctanh(0.75) / x_1muB_0p5T_2K
m_lang_lo = optimize.brentq(lambda x: float(langevin(x)) - 0.50, 0.1, 20.0) / x_1muB_0p5T_2K
m_lang_mid = optimize.brentq(lambda x: float(langevin(x)) - 0.61, 0.1, 20.0) / x_1muB_0p5T_2K
m_lang_hi = optimize.brentq(lambda x: float(langevin(x)) - 0.75, 0.1, 20.0) / x_1muB_0p5T_2K
print(f"  Cluster moment for 50-75% polarization at (0.5T, 2K):")
print(f"    Two-state / Ising (tanh): m_eff = {m_ising_lo:.2f} - {m_ising_hi:.2f} mu_B (mid 61%: {m_ising_mid:.2f} mu_B)")
print(f"    3D classical Langevin:    m_eff = {m_lang_lo:.2f} - {m_lang_hi:.2f} mu_B (mid 61%: {m_lang_mid:.2f} mu_B)")

# Entropy, specific heat, and Curie susceptibility vs m_eff along exact dipolar invariant Q0 = c_cl * m_eff:
Q0_xy = cm_inv_store["XY-plane"]     # 7.55e-4 mu_B/Ru
Q0_iso = cm_inv_store["Isotropic"]   # 7.94e-4 mu_B/Ru
Q0_ic = cm_inv_store["Ising-c"]      # 8.86e-4 mu_B/Ru
S_el_1p1K = 38.0 * 1.1               # 41.8 mJ/(mol K) unstrained electronic entropy at 1.1 K
dC1_T_0 = 0.72 * 38.0                # 27.4 mJ/(mol K^2) unstrained SC jump Delta C1/Tc
C_curie_1muB_cgs = (N_A * (MU_B * 1e3)**2) / (3.0 * (K_B * 1e7))  # emu K / mol for m = 1 mu_B (classical / g*sqrt(S(S+1))=1)
print(f"  Check Curie constant for m=1 mu_B: C_1 = {C_curie_1muB_cgs:.5f} emu*K/mol (exact 0.12505)")
assert abs(C_curie_1muB_cgs - 0.125049) < 1e-5

# Exact N-level uniform-Zeeman Schottky peak: C_N(x)/R = x^2 (csch^2(x) - N^2 csch^2(N*x))
# (For N=2 reduces identically to x^2 sech^2(x) with peak 0.439229; as N->infty, peak -> 1.0 for classical dipole!)
def exact_schottky_peak_over_R(N_deg):
    def c_N(x):
        t1 = (x / np.sinh(x))**2
        t2 = (N_deg * x / np.sinh(N_deg * x))**2 if N_deg * x < 300.0 else 0.0
        return t1 - t2
    res = optimize.minimize_scalar(lambda x: -c_N(x), bounds=(1e-4, 5.0), method='bounded', options={'xatol': 1e-12})
    return float(-res.fun)

print(f"  {'Scenario':26s} {'c_cl(ppm)':>10s} {'dS(mJ/molK)':>12s} {'dS/Sel':>8s} {'Cpk/T(mJ/mK2)':>14s} {'chi_2K(emu/mol)':>16s}")
for lbl, m_val, Q0, deg in [
    ("Isolated S=1/2 (1 mu_B)", 1.0, Q0_iso, 2),
    ("XY Ising cluster (5 mu_B)", 5.0, Q0_xy, 2),
    ("Iso S=5/2 cluster (5 mu_B)", 5.0, Q0_iso, 6),
    ("Langevin cluster (15 mu_B)", 15.0, Q0_iso, 16),
]:
    c_cl = Q0 / m_val
    dS_mJ = c_cl * R_GAS * np.log(deg) * 1e3  # mJ / (mol K)
    # Exact N-level uniform-Zeeman Schottky peak C_pk/T at T_pk = 1.1 K (upper bound for distributed barriers):
    cpk_over_R = exact_schottky_peak_over_R(deg)
    cpk_T = c_cl * R_GAS * cpk_over_R * 1e3 / 1.1
    # Conservative isotropic/classical powder Curie chi(2 K) = C_1 * Q0 * m_val / T
    # (quantum S(S+1)/S^2 = 1 + 1/S and easy-axis response increase chi by 1.5x-3x!)
    chi_2K = C_curie_1muB_cgs * Q0 * m_val / 2.0
    print(f"  {lbl:26s} {c_cl*1e6:10.1f} {dS_mJ:12.3f} {100*dS_mJ/S_el_1p1K:7.2f}% {cpk_T:14.3f} {chi_2K:16.2e}")
    if m_val == 1.0:
        assert dS_mJ > 4.2 and dS_mJ / S_el_1p1K > 0.10 and cpk_T > 2.5
    if m_val == 5.0 and deg == 2:
        assert dS_mJ < 1.0 and cpk_T < 0.55 and chi_2K > 2.2e-4
    if m_val == 15.0:
        assert cpk_T < 0.45 and chi_2K > 7.0e-4

# 3d. Elastic Compliance Matrix & Volume Compression Ratio ([100] vs Hydrostatic)
print("\n[3d] Elastic Compliance Tensor (Ghosh 2021 / arXiv:2301.06810) & Stress Mapping:")
C_el = np.array([
    [243.9, 137.7,  85.0],
    [137.7, 243.9,  85.0],
    [ 85.0,  85.0, 257.2]
])
S_el = np.linalg.inv(C_el)
eps_100 = S_el @ np.array([-1.0, 0.0, 0.0])   # per GPa
eps_hyd = S_el @ np.array([-1.0, -1.0, -1.0]) # per GPa
E_100 = -1.0 / eps_100[0]
nu_xy = -eps_100[1] / eps_100[0]
nu_xz = -eps_100[2] / eps_100[0]
vol_ratio = float(np.sum(eps_100) / np.sum(eps_hyd))
print(f"  Young E_100 = {E_100:.2f} GPa (Li 2022: 160 GPa), nu_xy = {nu_xy:.4f} (Barber/Li: 0.508), nu_xz = {nu_xz:.4f}")
print(f"  (dV/V)_[100] = {100*np.sum(eps_100):.4f}%/GPa, (dV/V)_hydro = {100*np.sum(eps_hyd):.4f}%/GPa")
print(f"  Exact volume-compression ratio: (dV/V)_[100] / (dV/V)_hydro = {vol_ratio:.4f}")
# Compare hydrostatic slope from arXiv:2512.24585 (T_BTRS: 1.5 K -> 0.91 K at 1.37 GPa => -0.43 K/GPa;
# or T_c: 1.5 -> 0.97 => -0.39 K/GPa; Grinenko 2021 Nat Commun ~ -0.22 to -0.35 K/GPa):
slope_hyd_lo, slope_hyd_hi = -0.22, -0.43
print(f"  Predicted pure-volume [100] drift: {vol_ratio*slope_hyd_lo:.3f} to {vol_ratio*slope_hyd_hi:.3f} K/GPa")
print(f"  Observed Grinenko (2021) Sample C (1.03(8) K at 0) -> E/F (0.82(9) K at -0.79 GPa): {(0.82-1.03)/0.79:.3f} +/- {np.hypot(0.08,0.09)/0.79:.3f} K/GPa")
assert abs(E_100 - 160.14) < 0.1 and abs(nu_xy - 0.5079) < 5e-4 and abs(vol_ratio - 0.3097) < 5e-4

banner(f"ALL VERIFICATION ASSERTIONS PASSED (runtime: {time.time() - t_global_start:.2f}s)")
