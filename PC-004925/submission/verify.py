#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-004925 (PC-4925):
"Missing bulk thermodynamic signature at the strain-split muon onset in Sr2RuO4"
(Revision round 2 on issue #11791: repairs Sec. 2.2 step 3 and certify_I1_max
with a spline-free, all-scale piecewise LP dual certificate over every
admissible zeta^2 = E[s]/K1 and all s > 0.)

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Verifies:
  1. Model-independent [100] adiabatic elastocaloric Ehrenfest identity (with
     finite unstrained-segment thermal-dilution generalization) and parametric
     sensitivity diagnostic (no hardcoded experimental bound).
  2. Multi-band weak-coupling 2-component BCS Schur-complement jump formula,
     2-patch invariance, convexity of g(L) = I(Phi^{-1}(L)), spline-free
     all-scale piecewise LP dual certificates for Theorem 1 covering every
     zeta^2 in (0, inf) (including the proven compact admissible interval
     [s0/K1, s0]) and all s > 0 via Matsubara-Hermite-Hadamard enclosures and
     monotonicity/convexity branch-and-bound, calorimetry bounds (Li et al.
     2021), parametric scan over bare Tc2 (fixed-interaction model assumption),
     3-band Sr2RuO4 tight-binding calculations & convergence, and corrected
     audit of Roising et al. (arXiv:2209.03896).
  3. Normal-state muSR channel (arXiv:2611.27240 + 2512.24585 + 2001.08152 +
     2103.03600 + 2301.06810): anisotropic dilute-dipole Markoff integrals,
     analytical LF static Lorentzian Kubo-Toyabe decoupling, dipolar-calorimetric-
     Zeeman-susceptibility triple vise, and elastic-compliance volume-strain drift.
"""

import time
import numpy as np
from scipy import integrate, optimize, interpolate
from scipy.special import zeta, spherical_jn, kv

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
TWO_EG_OVER_PI = 2.0 * np.exp(GAMMA_E) / np.pi
PHI_S0 = 7.0 * zeta(3) / (2.0 * np.pi**2)


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ============================================================================
# SECTION 1: Model-Independent [100] Adiabatic Elastocaloric Ehrenfest Identity
#            & Parametric Sensitivity Diagnostic (No Hardcoded Experimental Bound)
# ============================================================================
banner("SECTION 1: Adiabatic Elastocaloric Ehrenfest Identity & Sensitivity Diagnostic")


def verify_elastocaloric_ehrenfest():
    """
    Construct an explicit continuous (second-order) transition free energy
    F_strain(T, eps) = F_+(T, eps) + F_ord(T, eps) plus an optional unstrained-end
    heat capacity C_unstrained(T) (Hu et al. 2026, arXiv:2608.17777, Eq. 3),
    and verify the thermodynamic jump identity:
        Delta_2 eta_meas = [alpha_th * r2 / (1 + alpha_th * r2)] * (dT2/deps - eta_meas,+)
    where alpha_th = C_strain,+ / (C_strain,+ + C_unstrained), r2 = Delta_2 C_strain / C_strain,+,
    and eta_meas = -(T / C_tot) (dS_strain / deps)_T. At alpha_th = 1 (ideal adiabatic),
    this reduces to Delta_2 eta_EC = [r2 / (1 + r2)] * (dT2/deps - eta_+).
    """
    eps_vh = -0.0044

    def gamma_bg(e):
        de = e - eps_vh
        return 0.025 + 1.2e3 * de**2 - 1.5e5 * de**3

    max_rel_err_ideal = 0.0
    max_rel_err_diluted = 0.0

    for alpha_target in [1.0, 0.6]:
        for e0 in [-0.0035, -0.0051]:
            for slope in [0.0, -50.0, +100.0, -300.0, +520.0]:
                T2_0 = 1.20
                a_coeff = 0.004

                def T2_func(e):
                    return T2_0 + slope * (e - e0) + 1.0e4 * (e - e0)**2

                def S_strain(T, e):
                    de = e - eps_vh
                    g_e = 0.025 + 1.2e3 * de**2 - 1.5e5 * de**3
                    s_p = g_e * T + (1.0 / 3.0) * 1.97e-4 * T**3
                    t2 = T2_func(e)
                    if T < t2:
                        dt = t2 - T
                        return s_p - a_coeff * dt - 0.45 * a_coeff * dt**2
                    return s_p

                c_strain_ref = gamma_bg(e0) * T2_0 + 1.97e-4 * T2_0**3
                c_unstr_coeff = (c_strain_ref / T2_0) * (1.0 - alpha_target) / alpha_target

                hT = 1e-6
                hE = 1e-9

                def get_thermo(T_eval, e_eval):
                    C_str = T_eval * (S_strain(T_eval + hT, e_eval) - S_strain(T_eval - hT, e_eval)) / (2 * hT)
                    C_unstr = c_unstr_coeff * T_eval
                    C_tot = C_str + C_unstr
                    dS_de = (S_strain(T_eval, e_eval + hE) - S_strain(T_eval, e_eval - hE)) / (2 * hE)
                    eta_m = -T_eval * dS_de / C_tot
                    return C_str, C_tot, eta_m

                d_eval = 2e-5
                Cs_p, Ct_p, et_p = get_thermo(T2_0 + d_eval, e0)
                Cs_m, Ct_m, et_m = get_thermo(T2_0 - d_eval, e0)
                Cs_p2, Ct_p2, et_p2 = get_thermo(T2_0 + 2 * d_eval, e0)
                Cs_m2, Ct_m2, et_m2 = get_thermo(T2_0 - 2 * d_eval, e0)

                C_str_plus = 2 * Cs_p - Cs_p2
                C_str_minus = 2 * Cs_m - Cs_m2
                C_tot_plus = 2 * Ct_p - Ct_p2
                eta_plus = 2 * et_p - et_p2
                eta_minus = 2 * et_m - et_m2

                alpha_th = C_str_plus / C_tot_plus
                r2 = (C_str_minus - C_str_plus) / C_str_plus
                pred_deta = (alpha_th * r2 / (1.0 + alpha_th * r2)) * (slope - eta_plus)
                obs_deta = eta_minus - eta_plus
                scale = max(abs(pred_deta), abs(eta_plus), 1.0)
                rel_err = abs(obs_deta - pred_deta) / scale
                if alpha_target == 1.0:
                    max_rel_err_ideal = max(max_rel_err_ideal, rel_err)
                else:
                    max_rel_err_diluted = max(max_rel_err_diluted, rel_err)

    print(f"Adiabatic Ehrenfest identity verified across 10 (eps, slope) cases:")
    print(f"  Ideal adiabatic (alpha_th = 1.0):   max relative error = {max_rel_err_ideal:.2e}")
    print(f"  Thermal-diluted (alpha_th = 0.6):   max relative error = {max_rel_err_diluted:.2e}")
    assert max_rel_err_ideal < 1e-7 and max_rel_err_diluted < 1e-7

    eta_low = -290.0
    eta_high = +520.0
    lever_any = 0.5 * abs(eta_high - eta_low)  # 405.0 K
    print(f"\nTwo-sided non-cancellation kinematic lever arm across eps_vH = -0.44%:")
    print(f"  eta_+(-0.35%) = {eta_low:+.1f} K, eta_+(-0.51%) = {eta_high:+.1f} K")
    print(f"  For any smooth slope dT2/deps: max |dT2/deps - eta_+| >= {lever_any:.1f} K")
    assert abs(lever_any - 405.0) < 1e-12

    cplus_hu = 0.55
    print(f"\nPredicted ECE step at calorimetry threshold (eta = 5%, C_+/C_n = {cplus_hu:.2f} from Hu 2026 Fig. 10b):")
    for dc1 in [0.80, 1.30]:
        dc2_cal = 0.05 * dc1
        r2_cal = dc2_cal / cplus_hu
        for alpha_th in [1.0, 0.6]:
            frac_h = (alpha_th * r2_cal) / (1.0 + alpha_th * r2_cal)
            frac_any = frac_h * (lever_any / abs(eta_high))
            print(f"  dC1/gT1={dc1:.2f} (r2={100*r2_cal:5.2f}%), alpha_th={alpha_th:.1f}: "
                  f"|Delta_2 eta/eta_+|(horiz)={100*frac_h:5.2f}%, min |Delta_2 eta|/520K(any slope)={100*frac_any:5.2f}%")

    print(f"\nParametric sensitivity relation (hypothetical calibrated fractional limit eps_ECE):")
    print(f"  {'eps_ECE':>8s}  {'r2_max(h,a=1)':>14s}  {'r2_max(any,a=1)':>16s}  {'dC2/gT2(h,a=1)':>15s}  {'r2_max(h,a=0.6)':>16s}")
    for eps_ece in [0.01, 0.02, 0.05, 0.10]:
        r2_h1 = eps_ece / (1.0 - eps_ece)
        delta_any = eps_ece * abs(eta_high) / lever_any
        r2_a1 = delta_any / (1.0 - delta_any)
        r2_h06 = (eps_ece / (1.0 - eps_ece)) / 0.6
        print(f"  {100*eps_ece:7.1f}%  {100*r2_h1:13.2f}%  {100*r2_a1:15.2f}%  {r2_h1*cplus_hu:15.4f}  {100*r2_h06:15.2f}%")


verify_elastocaloric_ehrenfest()


# ============================================================================
# SECTION 2: Multi-Band 2-Component BCS Theory, Universal Lower Bound Theorem,
#            Parametric Bare-Tc2 Analysis, 3-Band Sr2RuO4, & Corrected Audit of 2209.03896
# ============================================================================
banner("SECTION 2: Multi-Band BCS Theory, Dual Certificates & Corrected Audit of 2209.03896")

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
    out[~m] = np.log(TWO_EG_OVER_PI * z[~m])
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
    out[small] = PHI_S0
    zs = z[~small]
    out[~small] = (1.0 - I_v(zs)) / (2.0 * zs**2)
    return out


# ---------------------------------------------------------------------------
# Spline-free rigorous two-sided Matsubara + Hermite-Hadamard enclosures
# used EXCLUSIVELY inside the Theorem 1 certification routines below.
# ---------------------------------------------------------------------------
_N_MAT = 600
_ODD_N = 2.0 * np.arange(_N_MAT, dtype=np.float64) + 1.0
_ODD_N2 = _ODD_N ** 2
_V_N = 2.0 * _N_MAT + 1.0       # V(N)     = 2*N + 1
_V_NMH = 2.0 * _N_MAT           # V(N-1/2) = 2*(N - 1/2) + 1 = 2*N
_FP_PAD = 1e-12                 # Conservative IEEE-754 summation/evaluation pad
_Z_MAT_MAX = 14.0
assert _V_NMH > _Z_MAT_MAX / np.pi  # guarantees b_p''(v) > 0 for all v >= _V_NMH, z <= 14


def phi_bounds(z):
    """Provable (lo, hi) enclosing Phi(z) for all z >= 0 (spline-free).
    For z <= 40: Matsubara series sum_{n=0}^inf [2/(2n+1) - 2/sqrt((2n+1)^2 + y)],
    y = 4*z^2/pi^2. Each tail summand f(u) is strictly positive, decreasing, and
    strictly convex for all u >= 0, so Hermite-Hadamard gives:
        0.5*f(N) + int_N^inf f(u) du <= sum_{n=N}^inf f(n) <= int_{N-1/2}^inf f(u) du,
    with int_A^inf f(u) du = ln((V + sqrt(V^2+y))/(2V)), V = 2A + 1.
    For z > 40: exact identity Phi(z) - ln(2*e^gamma*z/pi) = int_z^inf I(u)/u du
    and elementary bound 0 < I(u) <= (2*sqrt(2*pi*u) + 2)*exp(-2u).
    """
    z = np.asarray(z, dtype=np.float64)
    scalar = (z.ndim == 0)
    z1 = np.atleast_1d(z)
    lo = np.empty_like(z1)
    hi = np.empty_like(z1)
    sm = z1 <= 40.0
    if np.any(sm):
        zs = z1[sm]
        y = (4.0 / np.pi**2) * (zs ** 2)
        r = np.sqrt(_ODD_N2[None, :] + y[:, None])
        psum = np.sum((2.0 * y[:, None]) / (_ODD_N[None, :] * r * (_ODD_N[None, :] + r)), axis=1)
        rN = np.sqrt(_V_N**2 + y)
        fN = (2.0 * y) / (_V_N * rN * (_V_N + rN))
        intN = np.log((_V_N + rN) / (2.0 * _V_N))
        rH = np.sqrt(_V_NMH**2 + y)
        intH = np.log((_V_NMH + rH) / (2.0 * _V_NMH))
        pad = _FP_PAD * (1.0 + np.abs(psum))
        lo[sm] = np.maximum(psum + 0.5 * fN + intN - pad, 0.0)
        hi[sm] = psum + intH + pad
    bg = ~sm
    if np.any(bg):
        zb = z1[bg]
        asym = np.log(TWO_EG_OVER_PI * zb)
        tail = (2.0 * np.sqrt(2.0 * np.pi * zb) + 2.0) * np.exp(-2.0 * np.minimum(zb, 350.0)) / (2.0 * zb)
        pad = _FP_PAD * (1.0 + np.abs(asym))
        lo[bg] = asym - pad
        hi[bg] = asym + tail + pad
    if scalar:
        return float(lo[0]), float(hi[0])
    return lo, hi


def I_bounds(z):
    """Provable (lo, hi) enclosing I(z) for all z >= 0 (spline-free).
    For z <= 14: I(z) = 1 - (8*z^2/pi^2) * S3(y) where b_3''(v) > 0 for all v >= _V_NMH.
    For z > 14: 0 <= I(z) <= (2*sqrt(2*pi*z) + 2)*exp(-2z).
    """
    z = np.asarray(z, dtype=np.float64)
    scalar = (z.ndim == 0)
    z1 = np.atleast_1d(z)
    lo = np.zeros_like(z1)
    hi = np.zeros_like(z1)
    sm = z1 <= _Z_MAT_MAX
    if np.any(sm):
        zs = z1[sm]
        y = (4.0 / np.pi**2) * (zs ** 2)
        pref = (8.0 / np.pi**2) * (zs ** 2)
        r = np.sqrt(_ODD_N2[None, :] + y[:, None])
        psum = np.sum(1.0 / (r ** 3), axis=1)
        rN = np.sqrt(_V_N**2 + y)
        rH = np.sqrt(_V_NMH**2 + y)
        sum_lo = psum + 0.5 / (rN ** 3) + 0.5 / (rN * (_V_N + rN)) - _FP_PAD
        sum_hi = psum + 0.5 / (rH * (_V_NMH + rH)) + _FP_PAD
        lo[sm] = np.maximum(1.0 - pref * sum_hi - _FP_PAD, 0.0)
        hi[sm] = np.minimum(1.0 - pref * sum_lo + _FP_PAD, 1.0)
    bg = ~sm
    if np.any(bg):
        zb = z1[bg]
        lo[bg] = 0.0
        hi[bg] = (2.0 * np.sqrt(2.0 * np.pi * zb) + 2.0) * np.exp(-2.0 * np.minimum(zb, 350.0)) + _FP_PAD
    if scalar:
        return float(lo[0]), float(hi[0])
    return lo, hi


def _S357_bounds(z):
    """Provable (S3_lo, S3_hi, S5_lo, S5_hi, S7_lo, S7_hi) for vectorized z in [0, 14]."""
    z = np.atleast_1d(np.asarray(z, dtype=np.float64))
    assert np.all((z >= 0.0) & (z <= _Z_MAT_MAX))
    y = (4.0 / np.pi**2) * (z ** 2)
    r = np.sqrt(_ODD_N2[None, :] + y[:, None])
    r2 = r * r
    r3 = r2 * r
    r5 = r3 * r2
    r7 = r5 * r2
    p3 = np.sum(1.0 / r3, axis=1)
    p5 = np.sum(1.0 / r5, axis=1)
    p7 = np.sum(1.0 / r7, axis=1)
    rN = np.sqrt(_V_N**2 + y)
    rH = np.sqrt(_V_NMH**2 + y)
    s3_lo = np.maximum(p3 + 0.5 / (rN**3) + 0.5 / (rN * (_V_N + rN)) - _FP_PAD, 0.0)
    s3_hi = p3 + 0.5 / (rH * (_V_NMH + rH)) + _FP_PAD
    int5_N = (3.0 * _V_N**2 + 4.0 * y) / (6.0 * (rN**3) * (2.0 * rN**3 + _V_N * (2.0 * rN**2 + y)))
    int5_H = (3.0 * _V_NMH**2 + 4.0 * y) / (6.0 * (rH**3) * (2.0 * rH**3 + _V_NMH * (2.0 * rH**2 + y)))
    s5_lo = np.maximum(p5 + 0.5 / (rN**5) + int5_N - _FP_PAD, 0.0)
    s5_hi = p5 + int5_H + _FP_PAD
    s7_lo = np.maximum(p7 - _FP_PAD, 0.0)
    s7_hi = p7 + 1.0 / (12.0 * (_V_NMH ** 6)) + _FP_PAD
    return s3_lo, s3_hi, s5_lo, s5_hi, s7_lo, s7_hi


# 2a. Verify BCS master identity 1 - z*Phi'(z) = I(z), spline accuracy & Matsubara enclosures
print("\n[2a] BCS master identity 1 - z*Phi'(z) = I(z), spline accuracy & Matsubara enclosures:")
max_id_err = 0.0
max_sp_err = 0.0
max_mat_w_phi = 0.0
max_mat_w_I = 0.0
for z in [0.05, 0.25, 0.73, 1.42, 3.17, 7.5, 13.5, 16.0]:
    eps = 1e-5 * z
    dphi_num = (phi_exact(z + eps) - phi_exact(z - eps)) / (2 * eps)
    pe = phi_exact(z)
    ie = I_exact(z)
    err_id = abs((1.0 - z * dphi_num) - ie)
    err_sp = max(abs(float(Phi_v(z)) - pe), abs(float(I_v(z)) - ie))
    pl, ph = phi_bounds(z)
    il, ih = I_bounds(z)
    assert pl <= pe <= ph, f"phi_bounds failed at z={z}: {pe} not in [{pl}, {ph}]"
    assert il <= ie <= ih, f"I_bounds failed at z={z}: {ie} not in [{il}, {ih}]"
    max_mat_w_phi = max(max_mat_w_phi, ph - pl)
    max_mat_w_I = max(max_mat_w_I, ih - il)
    if z <= 7.5:
        max_id_err = max(max_id_err, err_id)
        max_sp_err = max(max_sp_err, err_sp)
print(f"  max |1 - z*Phi'(z) - I(z)| = {max_id_err:.2e}, max spline error = {max_sp_err:.2e}")
print(f"  Matsubara-Hermite-Hadamard enclosures verified: max width(Phi) = {max_mat_w_phi:.2e}, max width(I) = {max_mat_w_I:.2e}")
assert max_id_err < 1e-9 and max_sp_err < 1e-10 and max_mat_w_phi < 1e-10 and max_mat_w_I < 1e-9


# 2b. Verify Schur-complement formula vs direct numerical dS/dT & 2-patch invariance
def bcs_entropy_norm(w, z_tot):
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


print("\n[2b] Cross-checking closed-form Schur-complement Delta C2 vs direct numerical T dS/dT:")
th_test = np.linspace(0, 2 * np.pi, 32, endpoint=False)
w_test = np.full_like(th_test, 1.0 / len(th_test))
f1_test = np.cos(2 * th_test)
f2_test = np.sin(4 * th_test)
T1_t, T2_t = 3.5, 1.2
res_schur = exact_schur_bcs(w_test, f1_test, f2_test, T1_t, T2_t)
Tc2_t = res_schur["Tc2"]

f1n_t = f1_test / np.sqrt(np.sum(w_test * f1_test**2))
f2n_t = f2_test / np.sqrt(np.sum(w_test * f2_test**2))


def solve_S_T(T, allow_d2=True):
    L1_T = np.log(T1_t / T)
    L2_T = np.log(Tc2_t / T)
    if not allow_d2:
        z1 = optimize.brentq(lambda z: float(np.sum(w_test * f1n_t**2 * Phi_v(z * np.abs(f1n_t)))) - L1_T, 1e-8, 30.0, xtol=1e-13)
        return T * bcs_entropy_norm(w_test, z1 * np.abs(f1n_t))

    def eqs(v):
        u1, u2 = v[0], v[1]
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
S_p2 = solve_S_T(T2_t + 2 * dT, allow_d2=False)
S_m1 = solve_S_T(T2_t - dT, allow_d2=True)
S_m2 = solve_S_T(T2_t - 2 * dT, allow_d2=True)
C_plus_num = (-3 * S_0 + 4 * S_p1 - S_p2) / (2 * dT)
C_minus_num = (3 * S_0 - 4 * S_m1 + S_m2) / (2 * dT)
dC2_num = C_minus_num - C_plus_num
rel_diff_schur = abs(dC2_num - res_schur["dC2"]) / res_schur["dC2"]
print(f"  Circular d+ig (T1=3.5, T2=1.2, Tc2={Tc2_t:.4f} K):")
print(f"    Schur-complement Delta C2/(gT2) = {res_schur['dC2']:.8f}")
print(f"    Direct numerical dS/dT          = {dC2_num:.8f} (rel diff = {rel_diff_schur:.2e})")
assert rel_diff_schur < 5e-4

w_2p = np.array([0.35, 0.65])
f1_2p = np.array([1.4, 0.3])
r2p_nocond = exact_schur_bcs(w_2p, f1_2p, np.array([1.0, 0.1]), 3.5, 1.2)
assert not r2p_nocond["condenses"]
dC2_2p_vals = [exact_schur_bcs(w_2p, f1_2p, np.array([1.0, ratio]), 3.5, 1.2)["dC2"]
               for ratio in [0.3, 0.5, 2.0, 10.0, 100.0]]
spread_2p = max(dC2_2p_vals) - min(dC2_2p_vals)
print(f"  2-Patch Invariance (333x variation of f2_2/f2_1 for I2>I1): Delta C2 = {dC2_2p_vals[0]:.10f}, spread = {spread_2p:.2e}")
assert spread_2p < 1e-12


# 2c. Global strict convexity certificate for g(L) = I(Phi^{-1}(L)) on ALL L > 0 (all z > 0)
print("\n[2c] Global strict convexity certificate for g(L) = I(Phi^{-1}(L)) on ALL z in (0, inf):")
# (i) Rigorous spline-free Matsubara interval proof on z in (0, 2.0]:
#     Since 1 - I(z) = 2*y*S3(y) and z*I'(z) = -4*y*S3(y) + 6*y^2*S5(y) (y = 4*z^2/pi^2),
#       g'(L)  = z*I'(z)/(1-I(z)) = -2 + 3*y*S5(y)/S3(y),
#       g''(L) = (3/S3(y)^3) * [S3(y)*S5(y) + 1.5*y*S5(y)^2 - 2.5*y*S3(y)*S7(y)].
#     Each S_p(y) is strictly decreasing in y, so _S357_bounds certifies the bracket > 0
#     on every contiguous subinterval [za, zb] covering [0, 2.0] (with zero z->0 singularity).
z_g2_edges = np.linspace(0.0, 2.0, 401)
_s3l_g, _s3h_g, _s5l_g, _s5h_g, _s7l_g, _s7h_g = _S357_bounds(z_g2_edges)
_ya_g = (4.0 / np.pi**2) * (z_g2_edges[:-1] ** 2)
_yb_g = (4.0 / np.pi**2) * (z_g2_edges[1:] ** 2)
_g2_num_lb = (
    _s3l_g[1:] * _s5l_g[1:]
    + 1.5 * _ya_g * (_s5l_g[1:] ** 2)
    - 2.5 * _yb_g * _s3h_g[:-1] * _s7h_g[:-1]
    - _FP_PAD * (10.0 + 10.0 * _yb_g)
)
min_g2_num_lb = float(np.min(_g2_num_lb))
assert min_g2_num_lb > 0.0, f"g''(L) interval certificate failed on [0, 2]: min={min_g2_num_lb}"
# (ii) Purely analytical proof on z in [2.0, inf):
#     Expanding sech^2(r) = 4*sum_{m>=1} (-1)^{m-1} m e^{-2mr} gives I(z) = 4z sum (-1)^{m-1} m K_1(2mz),
#     and (z*I'(z))' = I'(z) + z*I''(z) = 16z sum_{m>=1} (-1)^{m-1} a_m(z) with
#     a_m(z) = m^2*(m*z*K_1(2mz) - K_0(2mz)) = int_0^inf (0.5*m^3*w - m^2)*e^{-m*w} dt, w = 2z cosh(t).
#     Since d/dm[(0.5*m^3*w - m^2)e^{-m*w}] = -0.5*m*(m*w - 1)*(m*w - 4)*e^{-m*w} <= 0 for all
#     w >= 2z >= 4 and m >= 1 (< 0 for t > 0), a_1(z) > a_2(z) > ... > 0 -> I'(z)+z*I''(z) > 0
#     by Leibniz's theorem, hence g''(L) = z/((1-I)^3)*[(I'+z*I'')(1-I) + z*(I')^2] > 0 for ALL z >= 2.
for _zb in [2.0, 3.0, 5.0]:
    _ams = [m**2 * (m * _zb * float(kv(1, 2 * m * _zb)) - float(kv(0, 2 * m * _zb))) for m in range(1, 6)]
    assert all(_ams[i] > _ams[i + 1] > 0.0 for i in range(4))

_tg1, _tw1 = np.polynomial.legendre.leggauss(96)
_tg2, _tw2 = np.polynomial.legendre.leggauss(96)


def scaled_I_derivs(z):
    t_max = max(np.arcsinh(35.0 / z), 2.0 * np.arcsinh(np.sqrt(25.0 / z)))
    t_mid = min(2.0, 0.3 * t_max)
    t_arr = np.concatenate([0.5 * t_mid * (_tg1 + 1.0), t_mid + 0.5 * (t_max - t_mid) * (_tg2 + 1.0)])
    w_arr = np.concatenate([0.5 * t_mid * _tw1, 0.5 * (t_max - t_mid) * _tw2])
    ch = np.cosh(t_arr)
    r = z * ch
    r_minus_z = 2.0 * z * np.sinh(0.5 * t_arr)**2
    s2 = 4.0 * np.exp(-2.0 * np.minimum(r_minus_z, 350.0)) / (1.0 + np.exp(-2.0 * np.minimum(r, 350.0)))**2
    th = np.tanh(r)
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
print(f"  Spline-free interval certificate on z in [0, 2.0] (400 cells): min [S3*S5 + 1.5*y*S5^2 - 2.5*y*S3*S7] >= {min_g2_num_lb:.6e} > 0")
print(f"  Analytical Leibniz alternating-Bessel proof on z in [2.0, inf): a_1 > a_2 > ... > 0 => I' + z*I'' > 0 => g''(L) > 0")
print(f"  Diagnostic g''(0) = 186*zeta(5)/(49*zeta(3)^2) = {g2_0_exact:.10f} (at z=5e-3: {g2_ratio_vals[0]:.10f}, diff={err_g2_0:.2e})")
print(f"  Diagnostic g''(L)/g(L) on [5e-3, 30]: min = {min_g2_ratio:.6f} > 0, at z=30: {g2_ratio_vals[-1]:.3f} (asymp 4z^2-4z+1 = {asymp_30:.1f}, rel={rel_err_30:.2e})")
assert err_g2_0 < 5e-5 and min_g2_ratio > 2.724 and rel_err_30 < 1e-5


# 2d. Repaired All-Scale Piecewise LP Dual Certificates for Theorem 1
#     (Spline-free rigorous verification across ALL zeta^2 in (0, inf) and ALL s in (0, inf))
def certify_G_nonneg(c0, c1, ap, am):
    """Rigorous spline-free proof that G(z) = c0 + c1*Phi(z) + ap*z^2 + am/z^2 - I(z) >= 0
    for ALL z in (0, inf), given ap >= 0 and am >= 0.
    Uses:
      1. Analytic left tail (0, zL] using Phi in [0, Phi_hi(zL)], I <= 1, am/z^2 >= am/zL^2.
      2. Analytic right tail [zR, inf) using I(z) <= I_hi(zR) and Phi(z) <= Phi_hi(zR) + ln(z/zR)
         (since Phi'(u) = (1-I(u))/u < 1/u), with 2*ap*zR^2 > |c1| whenever ap > 0, c1 < 0.
      3. Vectorized adaptive branch-and-bound on [zL, zR] combining exact termwise monotonicity
         bounds with exact strict-convexity (G'' > 0) tangent-intersection lower bounds, using
         ONLY the spline-free Matsubara-Hermite-Hadamard enclosures with IEEE-754 roundoff pads.
    """
    assert ap >= 0.0 and am >= 0.0

    # 1. Left tail (0, zL]
    if am > 0.0:
        zL = min(0.1, np.sqrt(am / (abs(c0) + abs(c1) + 4.0)))
        for _ in range(40):
            _, phi_hi = phi_bounds(zL)
            eval_pad = _FP_PAD * (abs(c0) + abs(c1) * phi_hi + am / (zL**2) + 1.0)
            left_lb = c0 + min(0.0, c1 * phi_hi) + am / (zL ** 2) - 1.0 - eval_pad
            if left_lb > 0.0:
                break
            zL *= 0.5
        else:
            return False, {"reason": "left_tail_am>0"}
    else:
        zL = 1e-4
        for _ in range(50):
            _, phi_hi = phi_bounds(zL)
            eval_pad = _FP_PAD * (abs(c0) + abs(c1) * phi_hi + 1.0)
            left_lb = c0 + min(0.0, c1 * phi_hi) - 1.0 - eval_pad
            if left_lb > 0.0:
                break
            zL *= 0.5
        else:
            return False, {"reason": f"left_tail_am=0 (c0={c0})"}

    # 2. Right tail [zR, inf)
    zR = 12.0
    if ap > 0.0 and c1 < 0.0:
        zR = max(zR, np.sqrt(abs(c1) / (2.0 * ap)) * 1.1)
    for _ in range(30):
        p_lo, p_hi = phi_bounds(zR)
        _, i_hi = I_bounds(zR)
        eval_pad = _FP_PAD * (abs(c0) + abs(c1) * p_hi + ap * (zR**2) + 1.0)
        if ap > 0.0:
            if c1 >= 0.0:
                right_lb = c0 + c1 * p_lo + ap * (zR ** 2) - i_hi - eval_pad
            else:
                assert 2.0 * ap * (zR ** 2) > abs(c1) * (1.0 + _FP_PAD)
                right_lb = c0 + c1 * p_hi + ap * (zR ** 2) - i_hi - eval_pad
        else:
            if c1 < 0.0:
                return False, {"reason": "right_tail_ap=0_c1<0"}
            right_lb = c0 + c1 * p_lo - i_hi - eval_pad
        if right_lb > 0.0:
            break
        zR *= 1.5
    else:
        return False, {"reason": "right_tail_failed"}
    assert zL < zR

    # 3. Vectorized level-by-level branch-and-bound on [zL, zR]
    z_init = np.unique(np.concatenate([
        np.geomspace(zL, min(zR, _Z_MAT_MAX), 160),
        np.geomspace(min(zR, _Z_MAT_MAX), zR, 20) if zR > _Z_MAT_MAX else np.array([zR])
    ]))
    za = z_init[:-1].copy()
    zb = z_init[1:].copy()

    n_mono = 0
    n_conv = 0
    for depth in range(36):
        if len(za) == 0:
            return True, {"zL": zL, "zR": zR, "n_mono": n_mono, "n_conv": n_conv, "depth": depth}
        pts = np.concatenate([za, zb])
        pl_all, ph_all = phi_bounds(pts)
        il_all, ih_all = I_bounds(pts)
        n = len(za)
        pla, pha = pl_all[:n], ph_all[:n]
        plb, phb = pl_all[n:], ph_all[n:]
        ila, iha = il_all[:n], ih_all[:n]
        ilb, ihb = il_all[n:], ih_all[n:]

        c1_mono = c1 * pla if c1 >= 0.0 else c1 * phb
        eval_pad = _FP_PAD * (abs(c0) + abs(c1) * np.maximum(np.abs(pla), np.abs(phb))
                              + ap * (zb ** 2) + am / (za ** 2) + 1.0)
        # Fast fail on provable negative witness at endpoints
        ga_hi = c0 + (c1 * pha if c1 >= 0.0 else c1 * pla) + ap * (za ** 2) + am / (za ** 2) - ila + eval_pad
        gb_hi = c0 + (c1 * phb if c1 >= 0.0 else c1 * plb) + ap * (zb ** 2) + am / (zb ** 2) - ilb + eval_pad
        if np.any(ga_hi < 0.0) or np.any(gb_hi < 0.0):
            return False, {"reason": "negative_witness", "min_ub": float(min(np.min(ga_hi), np.min(gb_hi)))}
        lb_mono = c0 + c1_mono + ap * (za ** 2) + am / (zb ** 2) - iha - eval_pad
        ok_mono = lb_mono >= 0.0
        n_mono += int(np.sum(ok_mono))

        rem = ~ok_mono
        if not np.any(rem):
            return True, {"zL": zL, "zR": zR, "n_mono": n_mono, "n_conv": n_conv, "depth": depth + 1}

        za_r, zb_r = za[rem], zb[rem]
        pla_r, pha_r = pla[rem], pha[rem]
        plb_r, phb_r = plb[rem], phb[rem]
        iha_r, ihb_r = iha[rem], ihb[rem]
        pad_r = eval_pad[rem]

        can_conv = (zb_r <= _Z_MAT_MAX) & ((zb_r - za_r) <= 0.15 * np.maximum(za_r, 0.05))
        ok_conv = np.zeros(len(za_r), dtype=bool)
        if np.any(can_conv):
            ca, cb = za_r[can_conv], zb_r[can_conv]
            m = len(ca)
            s3l, s3h, s5l, s5h, s7l, s7h = _S357_bounds(np.concatenate([ca, cb]))
            s3la, s3ha, s3lb, s3hb = s3l[:m], s3h[:m], s3l[m:], s3h[m:]
            s5la, s5ha, s5lb, s5hb = s5l[:m], s5h[:m], s5l[m:], s5h[m:]
            s7lb = s7l[m:]

            ya = (4.0 / np.pi**2) * (ca ** 2)
            yb = (4.0 / np.pi**2) * (cb ** 2)
            phipp_lo = (8.0 / np.pi**2) * (s3lb - 3.0 * yb * s5ha)
            phipp_hi = (8.0 / np.pi**2) * (s3ha - 3.0 * ya * s5lb)
            Ipp_hi = -(16.0 / np.pi**2) * (s3lb - 7.5 * yb * s5ha + 7.5 * (ya ** 2) * s7lb) + _FP_PAD * (10.0 + yb**2)
            c1pp_lo = c1 * phipp_lo if c1 >= 0.0 else c1 * phipp_hi
            gpp_pad = _FP_PAD * (abs(c1) * (1.0 + yb) + ap + am / (cb ** 4) + 10.0)
            gpp_lo = c1pp_lo + 2.0 * ap + 6.0 * am / (cb ** 4) - Ipp_hi - gpp_pad

            ga_lo = (c0 + (c1 * pla_r[can_conv] if c1 >= 0.0 else c1 * pha_r[can_conv])
                     + ap * (ca ** 2) + am / (ca ** 2) - iha_r[can_conv] - pad_r[can_conv])
            gb_lo = (c0 + (c1 * plb_r[can_conv] if c1 >= 0.0 else c1 * phb_r[can_conv])
                     + ap * (cb ** 2) + am / (cb ** 2) - ihb_r[can_conv] - pad_r[can_conv])

            phip_a_lo, phip_a_hi = (8.0 * ca / np.pi**2) * s3la, (8.0 * ca / np.pi**2) * s3ha
            phip_b_lo, phip_b_hi = (8.0 * cb / np.pi**2) * s3lb, (8.0 * cb / np.pi**2) * s3hb
            Ip_a_hi = -(16.0 * ca / np.pi**2) * (s3la - 1.5 * ya * s5ha) + _FP_PAD * (1.0 + ca)
            Ip_b_lo = -(16.0 * cb / np.pi**2) * (s3hb - 1.5 * yb * s5lb) - _FP_PAD * (1.0 + cb)
            c1pa_lo = c1 * phip_a_lo if c1 >= 0.0 else c1 * phip_a_hi
            c1pb_hi = c1 * phip_b_hi if c1 >= 0.0 else c1 * phip_b_lo
            gpa_lo = c1pa_lo + 2.0 * ap * ca - 2.0 * am / (ca ** 3) - Ip_a_hi - _FP_PAD * (1.0 + abs(c1) + ap * ca + am / (ca ** 3))
            gpb_hi = c1pb_hi + 2.0 * ap * cb - 2.0 * am / (cb ** 3) - Ip_b_lo + _FP_PAD * (1.0 + abs(c1) + ap * cb + am / (cb ** 3))

            conv_ok_sub = (gpp_lo > 0.0) & (
                ((gpa_lo >= 0.0) & (ga_lo >= 0.0)) |
                ((gpb_hi <= 0.0) & (gb_lo >= 0.0)) |
                ((gpa_lo < 0.0) & (gpb_hi > 0.0) &
                 ((gpb_hi * ga_lo - gpa_lo * gb_lo + gpa_lo * gpb_hi * (cb - ca)) >=
                  _FP_PAD * ((gpb_hi - gpa_lo) * (1.0 + abs(ga_lo) + abs(gb_lo)) + abs(gpa_lo * gpb_hi) * (cb - ca))))
            )
            ok_conv[can_conv] = conv_ok_sub
            n_conv += int(np.sum(conv_ok_sub))

        still = ~ok_conv
        za_s, zb_s = za_r[still], zb_r[still]
        zm_s = 0.5 * (za_s + zb_s)
        za = np.concatenate([za_s, zm_s])
        zb = np.concatenate([zm_s, zb_s])

    return False, {"reason": f"max_depth with {len(za)} intervals remaining near {za[0]:.6g}"}


def certify_I2_min(L2):
    """Spline-free provable lower bound I2_cert <= I(Phi^{-1}(L2)) via Matsubara enclosures,
    padded upward on L2 to absorb float64 roundoff in ln(Tc2/T2)."""
    L2_hi = L2 + _FP_PAD * (1.0 + abs(L2))
    z_mid = optimize.brentq(lambda z: 0.5 * sum(phi_bounds(z)) - L2_hi, 1e-8, 40.0, xtol=1e-13)
    z_hi = z_mid
    while phi_bounds(z_hi)[0] < L2_hi:
        z_hi += 1e-11 * max(1.0, z_hi)
    assert phi_bounds(z_hi)[0] >= L2_hi  # provably z_hi >= Phi^{-1}(L2_exact)
    I2_lo, _ = I_bounds(z_hi)            # since I is strictly decreasing, I2_lo <= I(z_hi) <= I(Phi^{-1}(L2_exact))
    return I2_lo, z_hi


def certify_I1_max(L1, K1, pad_G=1e-9, target_gap=5e-9):
    """Construct and RIGOROUSLY certify an all-scale piecewise LP dual upper bound
    I1 <= I1_cert for EVERY probability measure P1 on (0, inf) satisfying
    E[Phi(sqrt(s))] = L1 and E[s]*E[1/s] <= K1 (covering EVERY scale x = E[s]/K1 > 0,
    including the proven compact admissible interval [s0/K1, s0]).
    Returns (I1_primal_lo, cert_dict) where I1_primal_lo <= sup I1 <= cert_dict['dual'].
    """
    assert K1 >= 1.0
    z0 = optimize.brentq(lambda z: float(Phi_v(z)) - L1, 1e-8, 40.0, xtol=1e-14)
    s0 = z0 ** 2
    if K1 == 1.0:
        z0_lo = z0
        while phi_bounds(z0_lo)[1] > L1 and z0_lo > 0.0:
            z0_lo = max(0.0, z0_lo - 1e-11 * max(1.0, z0_lo))
        z0_hi = z0
        while phi_bounds(z0_hi)[0] < L1:
            z0_hi += 1e-11 * max(1.0, z0_hi)
        i_lo, _ = I_bounds(z0_hi)
        _, i_hi = I_bounds(z0_lo)
        return i_lo, {
            "s1": s0, "s2": s0, "w1": 1.0, "x_star": s0, "s0": s0,
            "pieces": [], "dual": i_hi, "primal_lo": i_lo, "gap": i_hi - i_lo,
            "n_mono": 0, "n_conv": 0
        }

    def dI_ds_f(s):
        z = np.sqrt(s)
        return float(I_sp.derivative()(z)) / (2.0 * z) if z <= 40.0 else 0.0

    def solve_2pt_at_x(x):
        u, v = K1 * x, 1.0 / x
        s1_max = min(s0, x) * (1.0 - 1e-12)

        def phi_res(ls1):
            s1_ = np.exp(ls1)
            s2_ = (u - s1_) / (1.0 - v * s1_)
            w1_ = (s2_ - u) / (s2_ - s1_)
            return w1_ * float(Phi_v(np.sqrt(s1_))) + (1.0 - w1_) * float(Phi_v(np.sqrt(s2_))) - L1

        lo, hi = np.log(1e-11), np.log(s1_max)
        while phi_res(hi) > 0.0 and hi < np.log(x) - 1e-15:
            hi = 0.5 * (hi + np.log(x))
        if phi_res(lo) * phi_res(hi) > 0.0:
            return None
        ls1 = optimize.brentq(phi_res, lo, hi, xtol=1e-14, rtol=1e-14)
        s1_ = np.exp(ls1)
        s2_ = (u - s1_) / (1.0 - v * s1_)
        w1_ = (s2_ - u) / (s2_ - s1_)
        val = w1_ * float(I_v(np.sqrt(s1_))) + (1.0 - w1_) * float(I_v(np.sqrt(s2_)))
        A = np.array([
            [1.0, float(Phi_v(np.sqrt(s1_))), s1_, 1.0 / s1_],
            [1.0, float(Phi_v(np.sqrt(s2_))), s2_, 1.0 / s2_],
            [0.0, float(dPhi_ds_v(np.sqrt(s1_))), 1.0, -1.0 / (s1_ ** 2)],
            [0.0, float(dPhi_ds_v(np.sqrt(s2_))), 1.0, -1.0 / (s2_ ** 2)],
        ])
        rhs = np.array([float(I_v(np.sqrt(s1_))), float(I_v(np.sqrt(s2_))), dI_ds_f(s1_), dI_ds_f(s2_)])
        c0_, c1_, ap_, am_ = np.linalg.solve(A, rhs)
        return val, s1_, s2_, w1_, c0_, c1_, ap_, am_

    def U_val(c0_, c1_, ap_, am_, x_):
        return c0_ + c1_ * L1 + ap_ * K1 * x_ + am_ / x_

    # (a) Left-ray dual (0, x_lr_end] with am = 0, ap > 0 (tangent at s = 0 and s = s0)
    A_lr = np.array([[float(Phi_v(np.sqrt(s0))), s0], [float(dPhi_ds_v(np.sqrt(s0))), 1.0]])
    rhs_lr = np.array([float(I_v(np.sqrt(s0))) - 1.0, dI_ds_f(s0)])
    c1_lr, ap_lr = np.linalg.solve(A_lr, rhs_lr)
    c0_lr = 1.0 + pad_G
    assert ap_lr > 0.0

    # (b) Right-ray split point x_split where ap(x) = 0 -> covers [x_split, inf) with ap = 0, am > 0
    x_lo_adm = s0 / K1
    xs_scan = np.linspace(x_lo_adm * (1.0 + 1e-5), s0 * (1.0 - 1e-5), 80)
    prev_x, prev_ap, x_split = None, None, None
    for xv in xs_scan:
        r_scan = solve_2pt_at_x(xv)
        if r_scan is None:
            continue
        if prev_ap is not None and prev_ap > 0.0 and r_scan[6] <= 0.0:
            x_split = optimize.brentq(lambda xx: solve_2pt_at_x(xx)[6], prev_x, xv, xtol=1e-13)
            break
        prev_x, prev_ap = xv, r_scan[6]
    assert x_split is not None
    r_rr = solve_2pt_at_x(x_split)
    c0_rr, c1_rr, am_rr = r_rr[4] + pad_G, r_rr[5], r_rr[7]

    # (c) Peak x_star where dV/dx = ap*K1 - am/x^2 = 0
    x_star = optimize.brentq(
        lambda xx: solve_2pt_at_x(xx)[6] * K1 - solve_2pt_at_x(xx)[7] / (xx ** 2),
        x_lo_adm * 1.0005, x_split * 0.9999, xtol=1e-14, rtol=1e-14
    )
    r_star = solve_2pt_at_x(x_star)
    I1_primal_est, s1_st, s2_st, w1_st, c0_st0, c1_st, ap_st, am_st = r_star
    I1_target = I1_primal_est + target_gap

    # Spline-free rigorous primal lower-bound witness at (z1_wit^2, z2_wit^2):
    s2_feas = s2_st * (1.0 - 1e-10)
    z1_wit = float(np.sqrt(s1_st))
    z2_wit = float(np.sqrt(s2_feas))
    s1_wit = z1_wit ** 2
    s2_wit = z2_wit ** 2
    L1_pad = _FP_PAD * (1.0 + abs(L1))
    p1_lo, p1_hi = phi_bounds(z1_wit)
    p2_lo, p2_hi = phi_bounds(z2_wit)
    assert p1_hi < L1 - L1_pad and L1 + L1_pad < p2_lo
    # w1 = (Phi2 - L1)/(Phi2 - Phi1) is strictly increasing in both Phi1 and Phi2, decreasing in L1
    w1_lo = (p2_lo - (L1 + L1_pad)) / (p2_lo - p1_lo) - 1e-13
    w1_hi = (p2_hi - (L1 - L1_pad)) / (p2_hi - p1_hi) + 1e-13
    assert 0.0 <= w1_lo <= w1_hi <= 1.0
    w_cands = [w1_lo, w1_hi] + ([0.5] if w1_lo <= 0.5 <= w1_hi else [])
    K_witness_hi = max(1.0 + w * (1.0 - w) * (s2_wit - s1_wit)**2 / (s1_wit * s2_wit) for w in w_cands) + _FP_PAD * K1
    assert K_witness_hi <= K1
    i1_lo, _ = I_bounds(z1_wit)
    i2_lo, _ = I_bounds(z2_wit)
    assert i1_lo >= i2_lo
    I1_primal_lo = w1_lo * i1_lo + (1.0 - w1_lo) * i2_lo - 1e-13

    # (d) Build contiguous partition of (0, inf) with exact shared float64 endpoints
    x_lr_end = (I1_target - c0_lr - c1_lr * L1) / (ap_lr * K1)
    assert x_lr_end > x_lo_adm

    c0_st = c0_st0 + pad_G
    dx0 = np.sqrt(max(0.0, (target_gap - pad_G) * 0.85) * (x_star ** 3) / am_st)
    x_cL = max(x_lr_end, x_star - dx0)
    x_cR = min(x_split, x_star + dx0)
    while max(U_val(c0_st, c1_st, ap_st, am_st, x_cL), U_val(c0_st, c1_st, ap_st, am_st, x_cR)) > I1_target:
        dx0 *= 0.8
        x_cL = max(x_lr_end, x_star - dx0)
        x_cR = min(x_split, x_star + dx0)

    # March right from x_cR to right-ray takeover
    right_pieces = []
    x_cur = x_cR
    x_rr_start = x_split
    while x_cur < x_split:
        if U_val(c0_rr, c1_rr, 0.0, am_rr, x_cur) <= I1_target:
            x_rr_start = x_cur
            break

        def f_left(xm):
            rm = solve_2pt_at_x(xm)
            return U_val(rm[4] + pad_G, rm[5], rm[6], rm[7], x_cur) - (I1_target - 1e-12)

        if f_left(x_split) <= 0.0:
            xm = 0.9999 * x_split + 0.0001 * x_cur
        else:
            xm = optimize.brentq(f_left, x_cur, x_split, xtol=1e-12)
            xm = x_cur + 0.95 * (xm - x_cur)
        rm = solve_2pt_at_x(xm)
        c0m, c1m, apm, amm = rm[4] + pad_G, rm[5], rm[6], rm[7]
        if U_val(c0m, c1m, apm, amm, x_split) <= I1_target:
            x_next = x_split
        else:
            x_next = optimize.brentq(lambda xx: U_val(c0m, c1m, apm, amm, xx) - I1_target, xm, x_split, xtol=1e-13)
        right_pieces.append((x_cur, x_next, c0m, c1m, apm, amm))
        x_cur = x_next

    # March left from x_cL down to x_lr_end
    left_pieces = []
    x_cur = x_cL
    while x_cur > x_lr_end:
        def f_right(xm):
            rm = solve_2pt_at_x(xm)
            return U_val(rm[4] + pad_G, rm[5], rm[6], rm[7], x_cur) - (I1_target - 1e-12)

        if f_right(x_lr_end) <= 0.0:
            xm = x_lr_end
        else:
            xm = optimize.brentq(f_right, x_lr_end, x_cur, xtol=1e-12)
            xm = x_cur - 0.95 * (x_cur - xm)
        rm = solve_2pt_at_x(xm)
        c0m, c1m, apm, amm = rm[4] + pad_G, rm[5], rm[6], rm[7]
        if U_val(c0m, c1m, apm, amm, x_lr_end) <= I1_target:
            x_next = x_lr_end
        else:
            x_next = optimize.brentq(lambda xx: U_val(c0m, c1m, apm, amm, xx) - I1_target, x_lr_end, xm, xtol=1e-13)
        left_pieces.append((x_next, x_cur, c0m, c1m, apm, amm))
        x_cur = x_next

    left_pieces.reverse()
    pieces = (
        [(0.0, x_lr_end, c0_lr, c1_lr, ap_lr, 0.0)]
        + left_pieces
        + [(x_cL, x_cR, c0_st, c1_st, ap_st, am_st)]
        + right_pieces
        + [(x_rr_start, np.inf, c0_rr, c1_rr, 0.0, am_rr)]
    )

    # (e) Independent spline-free verification of EVERY piece and exact bit-for-bit contiguity!
    assert pieces[0][0] == 0.0 and pieces[-1][1] == np.inf
    max_U = -np.inf
    tot_mono = 0
    tot_conv = 0
    piece_summaries = []
    for idx, (xL, xR, c0m, c1m, apm, amm) in enumerate(pieces):
        assert xL < xR, f"Invalid piece ordering on piece {idx}: [{xL}, {xR}]"
        if idx > 0:
            assert xL == pieces[idx - 1][1], f"Non-contiguous boundary between pieces {idx-1} and {idx}"
        ok, st = certify_G_nonneg(c0m, c1m, apm, amm)
        assert ok, f"G_k >= 0 certification failed on piece {idx} [{xL}, {xR}]: {st}"
        tot_mono += st["n_mono"]
        tot_conv += st["n_conv"]
        if xL == 0.0:
            assert amm == 0.0 and apm >= 0.0
            u_raw = c0m + c1m * L1 + apm * K1 * xR
            u_pad = _FP_PAD * (abs(c0m) + abs(c1m) * (1.0 + abs(L1)) + apm * K1 * xR + 1.0)
        elif np.isinf(xR):
            assert apm == 0.0 and amm >= 0.0
            u_raw = c0m + c1m * L1 + amm / xL
            u_pad = _FP_PAD * (abs(c0m) + abs(c1m) * (1.0 + abs(L1)) + amm / xL + 1.0)
        else:
            assert apm >= 0.0 and amm >= 0.0
            # By convexity U''(x) = 2*am/x^3 >= 0, sup on [xL, xR] is attained at endpoints!
            u_raw = max(U_val(c0m, c1m, apm, amm, xL), U_val(c0m, c1m, apm, amm, xR))
            u_pad = _FP_PAD * (abs(c0m) + abs(c1m) * (1.0 + abs(L1)) + apm * K1 * xR + amm / xL + 1.0)
        u_cert = u_raw + u_pad
        max_U = max(max_U, u_cert)
        piece_summaries.append((xL, xR, c0m, c1m, apm, amm, u_cert))

    assert I1_primal_lo <= max_U
    return I1_primal_lo, {
        "s1": s1_st, "s2": s2_st, "w1": w1_st, "x_star": x_star, "s0": s0,
        "x_lo_adm": x_lo_adm, "x_hi_adm": s0,
        "pieces": piece_summaries, "dual": max_U, "primal_lo": I1_primal_lo,
        "gap": max_U - I1_primal_lo, "n_mono": tot_mono, "n_conv": tot_conv,
        "c0_star": c0_st0, "c1_star": c1_st, "ap_star": ap_st, "am_star": am_st
    }


print("\n[2d] Spline-free all-scale piecewise LP dual certificates for Theorem 1")
print("     (covers ALL zeta^2 in (0, inf) & ALL s > 0; calorimetry bound eta <= 5% only; fixed-V2 assumption):")
cert_store = {}
I1_cache = {}
I1_vh_store = {}
for label, T1, T2, Tc2, dc1_list in [
    ("van Hove (3.5K, 1.2K, assumed Tc2<=1.5K)", 3.5, 1.2, 1.5, [0.80, 1.00, 1.30]),
    ("van Hove (3.5K, 1.2K, assumed Tc2<=1.4K)", 3.5, 1.2, 1.4, [0.80, 1.00, 1.30]),
    ("p=-0.05  (2.2K, 1.18K, assumed Tc2<=1.45K)", 2.2, 1.18, 1.45, [0.80, 1.00, 1.15]),
]:
    L1 = np.log(T1 / T2)
    L2 = np.log(Tc2 / T2)
    I2_min, _ = certify_I2_min(L2)
    print(f"\n  Case: {label} (L1={L1:.4f}, L2={L2:.4f}, certified I2_min={I2_min:.5f})")
    for dc1 in dc1_list:
        K1 = C_BCS_JUMP / dc1
        key = (T1, T2, dc1)
        if key not in I1_cache:
            I1_cache[key] = certify_I1_max(L1, K1)
        I1_primal_lo, cert = I1_cache[key]
        I1_dual = cert["dual"]
        assert 0.0 <= cert["gap"] < 1e-8
        lb = C_BCS_JUMP * ((I2_min - I1_dual) / (1.0 - I1_dual))**2
        K2_req_5pct = lb / (0.05 * dc1)
        f_eff_max = 1.0 / K2_req_5pct
        cert_store[(T1, T2, Tc2, dc1)] = (lb, I1_dual, K2_req_5pct)
        if T1 == 3.5 and Tc2 == 1.5:
            I1_vh_store[dc1] = I1_dual
        print(f"    dC1/gT1={dc1:.2f} (K1={K1:.3f}, zeta^2 in [{cert['x_lo_adm']:.3f},{cert['x_hi_adm']:.3f}]): "
              f"I1_max={I1_dual:.6f} (gap={cert['gap']:.2e}, {len(cert['pieces'])} pcs, {cert['n_mono']}m+{cert['n_conv']}c z-cells) "
              f"=> K2*(dC2/gT2) >= {lb:.4f} | K2_min(eta<=5%)={K2_req_5pct:.1f} (f_eff<= {100*f_eff_max:.1f}%)")

# Print explicit 7-piece certificate table for headline van Hove dC1 = 0.80 case
_, cert_vh08 = I1_cache[(3.5, 1.2, 0.80)]
print(f"\n  Explicit all-scale dual cover for van Hove dC1/gT1=0.80 (s0={cert_vh08['s0']:.5f}, "
      f"admissible zeta^2 in [{cert_vh08['x_lo_adm']:.5f}, {cert_vh08['x_hi_adm']:.5f}], zeta_*^2={cert_vh08['x_star']:.5f}):")
print(f"    {'k':>2s}  {'[x_k, x_{k+1}]':>21s}  {'c0':>11s}  {'c1':>11s}  {'a_+':>10s}  {'a_-':>10s}  {'sup U_k':>12s}")
for k, (xL, xR, c0m, c1m, apm, amm, uc) in enumerate(cert_vh08["pieces"]):
    rng_s = f"({xL:.4f}, {xR:.4f}]" if xL == 0.0 else (f"[{xL:.4f}, inf)" if np.isinf(xR) else f"[{xL:.4f}, {xR:.4f}]")
    print(f"    {k:2d}  {rng_s:>21s}  {c0m:+11.6f}  {c1m:+11.6f}  {apm:10.6f}  {amm:10.6f}  {uc:12.9f}")

# Explicitly demonstrate why the old fixed-beta AM-GM step fails outside zeta_*^2:
K1_vh08 = C_BCS_JUMP / 0.80
L1_vh = np.log(3.5 / 1.2)
c2_old = np.sqrt(cert_vh08["ap_star"] * cert_vh08["am_star"])
beta_old = np.sqrt(cert_vh08["ap_star"] / cert_vh08["am_star"])
claimed_old = cert_vh08["c0_star"] + cert_vh08["c1_star"] * L1_vh + 2.0 * c2_old * np.sqrt(K1_vh08)
rhs_lo_old = cert_vh08["c0_star"] + cert_vh08["c1_star"] * L1_vh + c2_old * (beta_old * K1_vh08 * cert_vh08["x_lo_adm"] + 1.0 / (beta_old * cert_vh08["x_lo_adm"]))
rhs_hi_old = cert_vh08["c0_star"] + cert_vh08["c1_star"] * L1_vh + c2_old * (beta_old * K1_vh08 * cert_vh08["x_hi_adm"] + 1.0 / (beta_old * cert_vh08["x_hi_adm"]))
print(f"  Diagnostic (old fixed-beta AM-GM gap): single-beta RHS exceeds 2*c2*sqrt(K1) by "
      f"+{rhs_lo_old - claimed_old:.5f} at zeta^2=s0/K1 and +{rhs_hi_old - claimed_old:.5f} at zeta^2=s0; "
      f"repaired piecewise cover eliminates this gap completely.")
assert rhs_lo_old > claimed_old + 1e-3 and rhs_hi_old > claimed_old + 1e-2

# Negative sanity check: verify certify_G_nonneg rejects a slightly invalid (negative) dual
_pc3 = cert_vh08["pieces"][3]
_ok_bad, _st_bad = certify_G_nonneg(_pc3[2] - 1e-6, _pc3[3], _pc3[4], _pc3[5])
assert not _ok_bad, f"certify_G_nonneg failed to reject invalid dual: {_st_bad}"

# Parametric relaxation of bare Tc2 (allowing strain-dependent V2(eps))
print("\n  Parametric relaxation over bare Tc2 at van Hove (T1=3.5 K, T2=1.2 K; relaxing fixed-V2 assumption):")
for dc1 in [0.80, 1.00, 1.30]:
    I1m = I1_vh_store[dc1]
    z_crit = optimize.brentq(lambda z: float(I_v(z)) - I1m, 1e-4, 25.0)
    Tc2_crit = 1.2 * np.exp(float(Phi_v(z_crit)))
    I2_k25 = I1m + (1.0 - I1m) * np.sqrt(0.05 * dc1 * 2.5 / C_BCS_JUMP)
    Tc2_k25 = 1.2 * np.exp(float(Phi_v(optimize.brentq(lambda z: float(I_v(z)) - I2_k25, 1e-4, 25.0))))
    I2_k20 = I1m + (1.0 - I1m) * np.sqrt(0.05 * dc1 * 2.0 / C_BCS_JUMP)
    Tc2_k20 = 1.2 * np.exp(float(Phi_v(optimize.brentq(lambda z: float(I_v(z)) - I2_k20, 1e-4, 25.0))))
    print(f"    dC1/gT1={dc1:.2f}: K2_min(5%)=2.5 at Tc2={Tc2_k25:.3f}K, K2_min(5%)=2.0 at Tc2={Tc2_k20:.3f}K, bound=0 at Tc2_crit={Tc2_crit:.3f}K")
    assert 1.80 < Tc2_k25 < 1.95 and 2.80 < Tc2_crit < 3.40

print("    Scan of K2_min(eta<=5%) vs bare Tc2 (certified I2_min and I1_max):")
for Tc2_s in [1.30, 1.40, 1.50, 1.65, 1.80, 2.00, 2.25, 2.50]:
    I2_s, _ = certify_I2_min(np.log(Tc2_s / 1.2))
    parts = []
    for dc1 in [0.80, 1.00, 1.30]:
        I1m = I1_vh_store[dc1]
        lb_s = C_BCS_JUMP * ((I2_s - I1m) / (1.0 - I1m))**2 if I2_s > I1m else 0.0
        parts.append(f"dC1={dc1:.2f}: LB={lb_s:.4f}, K2>={lb_s/(0.05*dc1):4.1f}")
    print(f"      Tc2={Tc2_s:.2f}K (I2_min={I2_s:.5f}): " + " | ".join(parts))

print("    Weak-coupling interaction boost dV2/V2(0) from Tc2(0)=1.40 K (at constant DOS weight):")
for wc in [100.0, 200.0, 400.0]:
    lam0 = 1.0 / np.log(1.13 * wc / 1.40)
    boosts = [f"{t:.2f}K->{100*((1.0/np.log(1.13*wc/t))/lam0 - 1.0):+.1f}%" for t in [1.90, 2.00, 2.47, 3.10]]
    print(f"      omega_c={wc:5.1f}K (lam0={lam0:.3f}): " + ", ".join(boosts))

# Adversarial stress test A: 5000 diverse multi-point distributions spanning ALL admissible scales zeta^2
rng_p1 = np.random.default_rng(492502)
for lbl_a, T1_a, T2_a, dc1_a in [("van Hove dC1=0.80", 3.5, 1.2, 0.80), ("p=-0.05 dC1=0.80", 2.2, 1.18, 0.80)]:
    L1_a = np.log(T1_a / T2_a)
    K1_a = C_BCS_JUMP / dc1_a
    _, cert_a = I1_cache[(T1_a, T2_a, dc1_a)]
    I1_cert_a = cert_a["dual"]
    pieces_a = cert_a["pieces"]
    x_min_obs, x_max_obs = np.inf, -np.inf
    max_I1_obs = -np.inf
    n_tested = 0
    for trial in range(5000):
        # Mix 2-point, 3-point, and multi-point distributions (including nodal f1=0 fractions)
        M = 2 if trial < 1500 else (3 if trial < 3000 else int(rng_p1.integers(4, 14)))
        w = rng_p1.dirichlet(np.full(M, 0.4 if trial % 2 == 0 else 1.5))
        # Generate positive base gaps f1^2, rescale so E[Phi(sqrt(zeta^2 * f1^2))] = L1_a
        g_raw = np.exp(rng_p1.normal(0.0, rng_p1.uniform(0.1, 2.2), M))
        f1_sq = g_raw / float(np.sum(w * g_raw))  # normalized E_FS[f1^2] = 1
        # Optionally add nodal zero-gap fraction (1 - theta) on FS:
        # On nonzero part (measure theta), f1_nz^2 = f1_sq / theta keeps <f1^2>_FS = 1,
        # K1_fs = <f1^4>_FS = sum(w * f1_sq^2) / theta, and E_P1[s]*E_P1[1/s] = theta*K1_fs = sum(w*f1_sq^2).
        theta = 1.0 if trial % 3 != 0 else float(rng_p1.uniform(0.6, 1.0))
        p_w = w * f1_sq  # probability measure dP1 = f1^2 dmu_FS (sums to 1)
        f1_nz_sq = f1_sq / theta
        K1_fs = float(np.sum(w * (f1_sq ** 2))) / theta
        if K1_fs > K1_a:
            continue
        zeta_r = optimize.brentq(lambda z: float(np.sum(p_w * Phi_v(z * np.sqrt(f1_nz_sq)))) - L1_a, 1e-8, 200.0, xtol=1e-12)
        s_r = (zeta_r ** 2) * f1_nz_sq
        Es = float(np.sum(p_w * s_r))
        Einv = float(np.sum(p_w / s_r))
        assert Es * Einv <= K1_a + 1e-12
        x_r = Es / K1_a
        I1_r = float(np.sum(p_w * I_v(np.sqrt(s_r))))
        # Verify analytical admissible-scale theorem: x in [s0/K1, s0]
        assert cert_a["x_lo_adm"] - 1e-10 <= x_r <= cert_a["x_hi_adm"] + 1e-10
        # Verify active piece upper bound U_k(x_r) >= I1_r and I1_r <= I1_cert_a
        matched_U = None
        for (xL, xR, c0m, c1m, apm, amm, uc) in pieces_a:
            if xL <= x_r <= xR:
                matched_U = c0m + c1m * L1_a + apm * K1_a * x_r + (amm / x_r if amm > 0 else 0.0)
                break
        assert matched_U is not None and I1_r <= matched_U + 1e-10 and I1_r <= I1_cert_a + 1e-10
        x_min_obs = min(x_min_obs, x_r)
        x_max_obs = max(x_max_obs, x_r)
        max_I1_obs = max(max_I1_obs, I1_r)
        n_tested += 1
    print(f"\n  Adversarial P1-scale test ({lbl_a}): {n_tested} admissible multi-point/nodal measures tested,")
    print(f"    observed zeta^2 in [{x_min_obs:.4f}, {x_max_obs:.4f}] subset [{cert_a['x_lo_adm']:.4f}, {cert_a['x_hi_adm']:.4f}],")
    print(f"    0 violations! max observed I1 = {max_I1_obs:.6f} <= certified I1_max = {I1_cert_a:.6f}")

# Adversarial stress test B: 5000 random multi-band Fermi surfaces against full Theorem 1
rng = np.random.default_rng(4925)
T1_mc, T2_mc, Tc2_max_mc = 3.5, 1.2, 1.5
n_valid = 0
min_ratio_obs = np.inf
for _ in range(5000):
    M = int(rng.integers(3, 15))
    w_r = rng.dirichlet(np.ones(M))
    f1_r = np.abs(rng.normal(0, 1, M))**rng.uniform(0.5, 2.5)
    f2_r = np.abs(rng.normal(0, 1, M))**rng.uniform(0.5, 2.5)
    if np.sum(w_r * f1_r**2) < 1e-8 or np.sum(w_r * f2_r**2) < 1e-8:
        continue
    res_r = exact_schur_bcs(w_r, f1_r, f2_r, T1_mc, T2_mc)
    if res_r["Tc2"] <= Tc2_max_mc and res_r["K1"] <= C_BCS_JUMP / 0.80:
        n_valid += 1
        assert res_r["condenses"]
        lb_ref = cert_store[(3.5, 1.2, 1.5, 0.80)][0]
        ratio = (res_r["K2"] * res_r["dC2"]) / lb_ref
        min_ratio_obs = min(min_ratio_obs, ratio)
        assert ratio >= 1.0 - 1e-9
print(f"\n  Adversarial stress test (5000 random multi-band FS): {n_valid} valid (Tc2<=1.5K, dC1>=0.80),")
print(f"    0 violations! min observed [K2*dC2 / LB] = {min_ratio_obs:.4f} >= 1.0000")


# 2e. 3-Band Strained Sr2RuO4 Tight-Binding Model (arXiv:2209.03896 App. C, Table II)
print("\n[2e] 3-Band Strained Sr2RuO4 Tight-Binding Calculation & Grid Convergence:")
t1, t2, t3, t4, t5, tp, mu_tb, lam_mat, nu_tb = 88.0, 9.0, 80.0, 40.0, 5.0, 4.0, 109.0, 22.5, 0.508


def get_bands_3b(kx, ky, p):
    cx, cy = np.cos(kx), np.cos(ky)
    sx, sy = np.sin(kx), np.sin(ky)
    c2x, c2y = np.cos(2 * kx), np.cos(2 * ky)
    s2x, s2y = np.sin(2 * kx), np.sin(2 * ky)
    ap = 1.0 - p
    bp = 1.0 + nu_tb * p
    exz = -2 * t1 * ap * cx - 2 * t2 * bp * cy - mu_tb
    eyz = -2 * t1 * bp * cy - 2 * t2 * ap * cx - mu_tb
    exy = -2 * t3 * (ap * cx + bp * cy) - 4 * t4 * cx * cy - 2 * t5 * (ap * c2x + bp * c2y) - mu_tb
    g = -4 * tp * sx * sy

    N = len(kx)
    H = np.zeros((N, 3, 3), dtype=np.complex128)
    H[:, 0, 0] = exz; H[:, 1, 1] = eyz; H[:, 2, 2] = exy
    H[:, 0, 1] = g - 1j * lam_mat; H[:, 1, 0] = g + 1j * lam_mat
    H[:, 0, 2] = 1j * lam_mat; H[:, 2, 0] = -1j * lam_mat
    H[:, 1, 2] = -lam_mat; H[:, 2, 1] = -lam_mat
    evals, evecs = np.linalg.eigh(H)

    dHx = np.zeros((N, 3, 3), dtype=np.complex128)
    dHx[:, 0, 0] = 2 * t1 * ap * sx; dHx[:, 1, 1] = 2 * t2 * ap * sx
    dHx[:, 2, 2] = 2 * t3 * ap * sx + 4 * t4 * sx * cy + 4 * t5 * ap * s2x
    dHx[:, 0, 1] = -4 * tp * cx * sy; dHx[:, 1, 0] = -4 * tp * cx * sy

    dHy = np.zeros((N, 3, 3), dtype=np.complex128)
    dHy[:, 0, 0] = 2 * t2 * bp * sy; dHy[:, 1, 1] = 2 * t1 * bp * sy
    dHy[:, 2, 2] = 2 * t3 * bp * sy + 4 * t4 * cx * sy + 4 * t5 * bp * s2y
    dHy[:, 0, 1] = -4 * tp * sx * cy; dHy[:, 1, 0] = -4 * tp * sx * cy

    # eigh returns eigenvectors as COLUMNS evecs[n, orbital, band]
    vx = np.einsum('nji,njk,nki->ni', evecs.conj(), dHx, evecs).real
    vy = np.einsum('nji,njk,nki->ni', evecs.conj(), dHy, evecs).real
    return evals, vx, vy


# Cross-check Hellmann-Feynman band velocities against finite differences of eigenvalues
_kx_vchk = np.array([0.3, 1.1, 2.5, 0.05])
_ky_vchk = np.array([1.7, 2.2, 0.4, 3.05])
_dk_vchk = 1e-6
_, _vx_hf, _vy_hf = get_bands_3b(_kx_vchk, _ky_vchk, -0.05)
_vx_fd = (get_bands_3b(_kx_vchk + _dk_vchk, _ky_vchk, -0.05)[0] - get_bands_3b(_kx_vchk - _dk_vchk, _ky_vchk, -0.05)[0]) / (2.0 * _dk_vchk)
_vy_fd = (get_bands_3b(_kx_vchk, _ky_vchk + _dk_vchk, -0.05)[0] - get_bands_3b(_kx_vchk, _ky_vchk - _dk_vchk, -0.05)[0]) / (2.0 * _dk_vchk)
_v_hf_err = max(float(np.max(np.abs(_vx_hf - _vx_fd))), float(np.max(np.abs(_vy_hf - _vy_fd))))
print(f"  Hellmann-Feynman velocity check vs finite differences: max |v_HF - v_FD| = {_v_hf_err:.2e} meV")
assert _v_hf_err < 1e-6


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
            corners = [(i, j, E[i, j]), (i + 1, j, E[i + 1, j]), (i + 1, j + 1, E[i + 1, j + 1]), (i, j + 1, E[i, j + 1])]
            cross = []
            for a, c in [(0, 1), (1, 2), (2, 3), (3, 0)]:
                ia, ja, ea = corners[a]; ic, jc, ec = corners[c]
                if (ea <= 0 and ec > 0) or (ea > 0 and ec <= 0):
                    t = -ea / (ec - ea)
                    cross.append(((ia + t * (ic - ia)) * dk, (ja + t * (jc - ja)) * dk))
            if len(cross) == 2:
                (x1, y1), (x2, y2) = cross
                pts.append((0.5 * (x1 + x2), 0.5 * (y1 + y2), np.hypot(x2 - x1, y2 - y1), b))
    kx = np.array([q[0] for q in pts])
    ky = np.array([q[1] for q in pts])
    dl = np.array([q[2] for q in pts])
    bd = np.array([q[3] for q in pts], dtype=int)
    _, vx, vy = get_bands_3b(kx, ky, p)
    idx = np.arange(len(kx))
    vF = np.hypot(vx[idx, bd], vy[idx, bd])
    w = 4.0 * dl / ((2.0 * np.pi)**2 * vF)
    return kx, ky, w, bd


p_vh = optimize.brentq(lambda p: float(get_bands_3b(np.array([0.0]), np.array([np.pi]), p)[0][0, 1]), -0.09, -0.05)
print(f"  Lifshitz crossing at (0, pi): p_vH = {p_vh:.5f} (matches 2209.03896 p = -0.076)")
assert abs(p_vh - (-0.0769)) < 1e-3

conv_vals = []
for Ng in [150, 250, 400]:
    kx0, ky0, w0, _ = extract_fs_3b(0.0, Ngrid=Ng)
    kxv, kyv, wv, _ = extract_fs_3b(-0.075, Ngrid=Ng)
    rat_N = np.sum(wv) / np.sum(w0)
    rat_d = np.sum(wv * (np.cos(kxv) - np.cos(kyv))**2) / np.sum(w0 * (np.cos(kx0) - np.cos(ky0))**2)
    rat_dxy = np.sum(wv * (np.sin(kxv) * np.sin(kyv))**2) / np.sum(w0 * (np.sin(kx0) * np.sin(ky0))**2)
    conv_vals.append((Ng, rat_N, rat_d, rat_dxy))
    print(f"  Convergence Ngrid={Ng:3d}: N(-0.075)/N(0)={rat_N:.5f}, lam_d/0={rat_d:.5f}, lam_dxy/0={rat_dxy:.5f}")
assert abs(conv_vals[2][1] - conv_vals[1][1]) / conv_vals[2][1] < 2e-3
assert abs(conv_vals[2][2] - conv_vals[1][2]) / conv_vals[2][2] < 3e-3
assert abs(conv_vals[2][3] - conv_vals[1][3]) / conv_vals[2][3] < 1e-3

kx0, ky0, w0, _ = extract_fs_3b(0.0, Ngrid=300)
ref_lams = {
    "N": np.sum(w0),
    "d": np.sum(w0 * (np.cos(kx0) - np.cos(ky0))**2),
    "dyz": np.sum(w0 * np.sin(0.5 * ky0)**2),
    "dxy": np.sum(w0 * (np.sin(kx0) * np.sin(ky0))**2),
    "g": np.sum(w0 * (np.sin(kx0) * np.sin(ky0) * (np.cos(kx0) - np.cos(ky0)))**2),
    "dxz": np.sum(w0 * np.sin(0.5 * kx0)**2),
}
print("\n  Bare DOS pairing weight [N(p)<f^2>_FS(p)] / [N(0)<f^2>_FS(0)] vs strain p (Ngrid=300):")
for p in [0.0, -0.02, -0.05, -0.075]:
    kx, ky, w, _ = extract_fs_3b(p, Ngrid=300)
    rN = np.sum(w) / ref_lams["N"]
    rd = np.sum(w * (np.cos(kx) - np.cos(ky))**2) / ref_lams["d"]
    rdyz = np.sum(w * np.sin(0.5 * ky)**2) / ref_lams["dyz"]
    rdxy = np.sum(w * (np.sin(kx) * np.sin(ky))**2) / ref_lams["dxy"]
    rg = np.sum(w * (np.sin(kx) * np.sin(ky) * (np.cos(kx) - np.cos(ky)))**2) / ref_lams["g"]
    rdxz = np.sum(w * np.sin(0.5 * kx)**2) / ref_lams["dxz"]
    print(f"    p={p:6.3f}: N/N0={rN:.4f} | Mx-even: d={rd:.4f}, dyz={rdyz:.4f} | Mx-odd: dxy={rdxy:.4f}, g={rg:.4f}, dxz={rdxz:.4f}")
    if p == -0.075:
        assert 0.95 < rdxy < 1.0 and 0.95 < rg < 1.0 and 0.85 < rdxz < 1.0
        assert rd > 1.30 and rdyz > 1.25

print("\n  Self-consistent 2-component BCS for 3-band lattice harmonics (required bare Tc2 & jump ratio eta):")
for p, T1, T2 in [(-0.05, 2.20, 1.18), (-0.075, 3.50, 1.20)]:
    kx, ky, w, _ = extract_fs_3b(p, Ngrid=300)
    f_sp = np.cos(kx) + np.cos(ky) + 0.65 * (np.cos(2 * kx) + np.cos(2 * ky))
    f_d = np.cos(kx) - np.cos(ky)
    f_g = np.sin(kx) * np.sin(ky) * (np.cos(kx) - np.cos(ky))
    f_dxy = np.sin(kx) * np.sin(ky)
    f_dyz = np.sin(0.5 * ky)
    f_dxz = np.sin(0.5 * kx)
    print(f"    [p={p:6.3f}, T1={T1:.2f} K, T2={T2:.2f} K]:")
    for name, f1, f2 in [("s' + i d_xy", f_sp, f_dxy), ("d + i g", f_d, f_g),
                         ("d + i d_xy", f_d, f_dxy), ("d_yz + i d_xz (in-plane)", f_dyz, f_dxz)]:
        r = exact_schur_bcs(w, f1, f2, T1, T2)
        r_low = exact_schur_bcs(w, f1, f2, T1, 0.05)
        quenched_at_15 = (r_low["Tc2"] > 1.50)
        print(f"      {name:24s}: K1={r['K1']:.2f}, K2={r['K2']:.2f}, r_GL={r['r_GL']:.3f}, "
              f"Tc2_req={r['Tc2']:.3f}K, eta={100*r['eta']:.1f}%, quenched(if Tc2<=1.5K)={quenched_at_15}")
        if p == -0.075:
            assert r["Tc2"] > 1.70


# 2f. Corrected Quantitative Audit of Roising et al. (PRB 106, 174518 (2022), arXiv:2209.03896)
print("\n[2f] Corrected Quantitative Audit of Roising et al. (PRB 2022, arXiv:2209.03896):")
kx5, ky5, w5, _ = extract_fs_3b(-0.05, Ngrid=300)
w5n = w5 / np.sum(w5)
fa5_raw = np.cos(kx5) + np.cos(ky5) + 0.65 * (np.cos(2 * kx5) + np.cos(2 * ky5))
fb5_raw = np.sin(kx5) * np.sin(ky5)
fa5 = fa5_raw / np.max(np.abs(fa5_raw))
fb5 = fb5_raw / np.max(np.abs(fb5_raw))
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
B_direct_log = (ba5 / det5) * (T1_5 / T2_5) * ((mb5 / ma5) * ba5 - bab5)
A_direct_log = -(bab5 / ba5) * B_direct_log
eta_direct_log = (T1_5 / T2_5) * (A_direct_log * Ia_GL5 + B_direct_log * Ib_GL5)
B_lin_exact = (ba5 / det5) * ((mb5 / ma5) * (T1_5 / Tc2_GL5) * ba5 - bab5)
A_lin_exact = -(bab5 / ba5) * B_lin_exact
B_eq13_printed = (ba5 / det5) * ((mb5 / ma5) * (T1_5 / T2_5) * ba5 - bab5)
A_eq12_printed = -(bab5 / det5) * (bab5 + (mb5 / ma5) * (T1_5 / T2_5) * ba5)
eta_eq12_printed = (T1_5 / T2_5) * (A_eq12_printed * Ia_GL5 + B_eq13_printed * Ib_GL5)
r_bcs5 = exact_schur_bcs(w5n, fa5, fb5, T1_5, T2_5)
print(f"  (1) Display erratum in Sec. II B Eq. (12) (+beta_ab for -beta_ab) & Eqs. (12)-(13) (Tc/T_TRSB for Tc1/Tc2):")
print(f"      On p=-0.05 harmonic s'+id_xy (max|f|=1): printed Eq. (12) gives A_Eq12={A_eq12_printed:.3f} (vs -(bab/ba)B={-(bab5/ba5)*B_eq13_printed:.3f}) => eta={100*eta_eq12_printed:.2f}% < 0;")
print(f"      HOWEVER, direct Eq. (8)/(B13)-(B14) minimization (used in 2209.03896 numerics) has NO sign error: A={A_direct_log:.3f}, B={B_direct_log:.3f}, eta_GL={100*eta_direct_log:+.2f}% > 0 (vs exact BCS {100*r_bcs5['eta']:.2f}%).")
print(f"      (Exact linearized-alpha formula with Tc1/Tc2 gives A_lin={A_lin_exact:.3f}, B_lin={B_lin_exact:.3f}, satisfying A = -(bab/ba)B.)")
assert eta_eq12_printed < 0.0 and eta_direct_log > 0.0 and abs(A_lin_exact + (bab5 / ba5) * B_lin_exact) < 1e-12

c_gl = 8.0 * np.pi**2 / (7.0 * zeta(3))
print(f"  (2) Constant-beta(Tc1) GL primary-gap overshoot & competing slope bias at large splitting:")
for lbl, frac in [("p=-0.05 (1.18/2.20)", 1.18 / 2.20), ("van Hove (1.20/3.50)", 1.20 / 3.50)]:
    L = np.log(1.0 / frac)
    z_bcs = optimize.brentq(lambda z: float(Phi_v(z)) - L, 1e-8, 30.0)
    d_bcs = 2.0 * frac * z_bcs
    d_gl_log = np.sqrt(c_gl * L)
    z_gl_log = d_gl_log / (2.0 * frac)
    d_gl_lin = np.sqrt(c_gl * (1.0 - frac))
    z_gl_lin = d_gl_lin / (2.0 * frac)
    ov_log = (d_gl_log / d_bcs - 1.0) * 100.0
    sup_log = float(I_v(z_bcs)) / float(I_v(z_gl_log))
    ov_lin = (d_gl_lin / d_bcs - 1.0) * 100.0
    sup_lin = float(I_v(z_bcs)) / float(I_v(z_gl_lin))
    print(f"      Isotropic {lbl}: Eq.(9) log-alpha GL: +{ov_log:.1f}% gap overshoot, {sup_log:.2f}x I(z) suppression (lin-alpha: +{ov_lin:.1f}%, {sup_lin:.2f}x)")
    if frac < 0.4:
        assert ov_log > 75.0 and sup_log > 40.0
for p_c, T1_c, T2_c in [(-0.05, 2.20, 1.18), (-0.075, 3.50, 1.20)]:
    kxc, kyc, wc, _ = extract_fs_3b(p_c, Ngrid=300)
    wcn = wc / np.sum(wc)
    fd_c = np.cos(kxc) - np.cos(kyc); fd_c /= np.max(np.abs(fd_c))
    fg_c = np.sin(kxc) * np.sin(kyc) * (np.cos(kxc) - np.cos(kyc)); fg_c /= np.max(np.abs(fg_c))
    rb_c = exact_schur_bcs(wcn, fd_c, fg_c, T1_c, T2_c)
    mac, mbc = float(np.sum(wcn * fd_c**2)), float(np.sum(wcn * fg_c**2))
    cbc = 7.0 * zeta(3) / (16.0 * np.pi**2 * T1_c**2)
    bac = cbc * float(np.sum(wcn * fd_c**4)); bbc = cbc * float(np.sum(wcn * fg_c**4)); babc = cbc * float(np.sum(wcn * fd_c**2 * fg_c**2))
    detc = bac * bbc - babc**2
    D0c = mac * np.log(T1_c / T2_c) / (2.0 * bac)
    zc = np.sqrt(D0c) * np.abs(fd_c) / (2.0 * T2_c)
    Iac = float(np.sum(wcn * fd_c**2 * I_v(zc))) / mac
    Ibc = float(np.sum(wcn * fg_c**2 * I_v(zc))) / mac
    Bc = (bac / detc) * (T1_c / T2_c) * ((mbc / mac) * bac - babc)
    Ac = -(babc / bac) * Bc
    etac = (T1_c / T2_c) * (Ac * Iac + Bc * Ibc)
    print(f"      Nodal 3-band d+ig (p={p_c:.3f}): eta_GL(Eq.8-11)={100*etac:.2f}% vs exact BCS={100*rb_c['eta']:.2f}% (GL/BCS={etac/rb_c['eta']:.2f}x; fixed beta(Tc1) inflates B_GL)")

print(f"  (3) Implicit bare-Tc2 growth in Eq. (B13) (p=-0.05 harmonic s'+id_xy): r_GL={r_GL5:.3f} => bare Tc2_GL={Tc2_GL5:.3f} K")
assert Tc2_GL5 > 2.0

fwhm_0 = 50.0
sig_intr = fwhm_0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
strain_inhom = 0.08
print(f"  (4) Realistic broadening of flat T_mu(eps) (|dT_mu/deps| <= 1.0 K/%, Li 2021 SI Eq. S4):")
for lbl, eps_pct, dTmu_deps_K_per_pct in [("p=-0.02 (eps=-0.12%)", 0.12, 1.0),
                                          ("p=-0.03 (eps=-0.17%)", 0.17, 1.0),
                                          ("van Hove (eps=-0.44%)", 0.44, 1.0)]:
    fwhm_strain = dTmu_deps_K_per_pct * 1000.0 * strain_inhom * eps_pct
    sig_strain = fwhm_strain / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    sig_tot = np.hypot(sig_intr, sig_strain)
    print(f"      {lbl}: sigma_strain={sig_strain:.1f} mK, sigma_tot={sig_tot:.1f} mK "
          f"(~2x narrower than 2209.03896 Fig. 16 50 mK test, ~4x narrower than Fig. 8 100 mK)")
    assert sig_tot < 27.0


# ============================================================================
# SECTION 3: Normal-State muSR Channel (arXiv:2611.27240 + 2512.24585 +
#            2001.08152 + 2103.03600 + 2301.06810)
# ============================================================================
banner("SECTION 3: Normal-State muSR Anisotropy, LF Decoupling, Triple Vise & Stress")

print("\n[3a] Markoff-Walstedt-Walker Anisotropic Dilute-Dipole Ratios:")


def markoff_dipole_constants(N_th=120, N_ph=240):
    th0 = np.arccos(1.0 / np.sqrt(3.0))
    th_edges = [0.0, th0, 0.5 * np.pi, np.pi - th0, np.pi]
    x_t, w_t = np.polynomial.legendre.leggauss(N_th // 4)
    th_list, wth_list = [], []
    for a0, b0 in zip(th_edges[:-1], th_edges[1:]):
        th_list.append(0.5 * (b0 - a0) * x_t + 0.5 * (b0 + a0))
        wth_list.append(0.5 * (b0 - a0) * w_t)
    th = np.concatenate(th_list)
    w_th = np.concatenate(wth_list) * np.sin(th)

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
        dot = mx * rx + my * ry + mz * rz
        Dx, Dy, Dz = 3 * dot * rx - mx, 3 * dot * ry - my, 3 * dot * rz - mz
        D = np.sqrt(3 * dot**2 + 1.0)
        return np.array([
            np.sum(W * np.abs(Dz)),
            np.sum(W * (D**2 - Dz**2) / D),
            0.5 * np.sum(W * ((D**2 - Dx**2) + (D**2 - Dy**2)) / D)
        ])

    ic = eval_m(0.0, 0.0, 1.0)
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
assert abs(res_dip_250["Ising-c"][0] - 4.0 / (3.0 * np.sqrt(3.0))) < 1e-12
assert abs(res_dip_250["XY-plane"][0] - 2.0 / np.pi) < 1e-12
assert abs(res_dip_250["Isotropic"][1] / res_dip_250["Isotropic"][0] - 4.0 / 3.0) < 1e-6
assert np.max(np.abs(res_dip_250["XY-plane"] - res_dip_100["XY-plane"])) < 1e-10
assert np.max(np.abs(res_dip_250["XY-plane"] - res_dip_250["Ising-ab"])) < 1e-12

V0_SRO = (3.862e-10)**2 * (12.723e-10) / 2.0
C_DIP_US = (2.0 * np.pi**2 / 3.0) * (1.0 / V0_SRO) * GAMMA_MU * MU0_OVER_4PI * MU_B * 1e-6
print(f"  Dipole prefactor C_dip = {C_DIP_US:.3f} us^-1 per (c*m/mu_B) [V0 = {V0_SRO*1e30:.2f} A^3/Ru]")
print(f"  {'Model':12s} {'<|Dz|>':>8s} {'ZFc/TFc':>9s} {'ZFab/TFc':>9s} {'ZFab/ZFc':>9s} {'c*m(ZF=0.04)':>14s}")
cm_inv_store = {}
for name in ["Isotropic", "Ising-c", "XY-plane", "Ising-ab"]:
    tf_c, zf_c, zf_ab = res_dip_250[name]
    cm_ppm = 1e6 * 0.04 / (C_DIP_US * zf_c)
    cm_inv_store[name] = cm_ppm * 1e-6
    print(f"  {name:12s} {tf_c:8.5f} {zf_c/tf_c:9.4f} {zf_ab/tf_c:9.4f} {zf_ab/zf_c:9.4f} {cm_ppm:10.1f} ppm")


def mc_finite_window(mode, N_samples=25000, N_dip=150, seed=4925):
    rng_mc = np.random.default_rng(seed)
    R = (3.0 * N_dip / (4.0 * np.pi))**(1.0 / 3.0)
    chunk = 5000
    Bx_all, By_all, Bz_all = [], [], []
    for _ in range(N_samples // chunk):
        u_r = rng_mc.uniform(0.0, 1.0, (chunk, N_dip))
        r = R * np.cbrt(u_r)
        cos_t = rng_mc.uniform(-1.0, 1.0, (chunk, N_dip))
        sin_t = np.sqrt(1.0 - cos_t**2)
        phi = rng_mc.uniform(0.0, 2 * np.pi, (chunk, N_dip))
        rx, ry, rz = sin_t * np.cos(phi), sin_t * np.sin(phi), cos_t
        if mode == "Isotropic":
            cm = rng_mc.uniform(-1.0, 1.0, (chunk, N_dip))
            sm = np.sqrt(1.0 - cm**2)
            pm = rng_mc.uniform(0.0, 2 * np.pi, (chunk, N_dip))
            mx, my, mz = sm * np.cos(pm), sm * np.sin(pm), cm
        elif mode == "Ising-c":
            mx = np.zeros((chunk, N_dip)); my = np.zeros((chunk, N_dip))
            mz = rng_mc.choice([-1.0, 1.0], (chunk, N_dip))
        elif mode == "XY-plane":
            pm = rng_mc.uniform(0.0, 2 * np.pi, (chunk, N_dip))
            mx, my, mz = np.cos(pm), np.sin(pm), np.zeros((chunk, N_dip))
        inv_r3 = 1.0 / (r**3)
        dot = mx * rx + my * ry + mz * rz
        Bx_all.append(np.sum((3 * dot * rx - mx) * inv_r3, axis=1))
        By_all.append(np.sum((3 * dot * ry - my) * inv_r3, axis=1))
        Bz_all.append(np.sum((3 * dot * rz - mz) * inv_r3, axis=1))
    Bx = np.concatenate(Bx_all); By = np.concatenate(By_all); Bz = np.concatenate(Bz_all)
    B = np.sqrt(Bx**2 + By**2 + Bz**2)
    a_unit = (2.0 * np.pi**2 / 3.0) * res_dip_250[mode][0]
    scale = 0.030 / a_unit
    t_arr = np.linspace(0.0, 12.0, 61)
    G_tf = np.mean(np.cos(np.outer(scale * Bz, t_arr)), axis=0)
    cos_Bt = np.cos(np.outer(scale * B, t_arr))
    G_zfc = np.mean((Bz / B)[:, None]**2 + (1.0 - (Bz / B)[:, None]**2) * cos_Bt, axis=0)
    G_zfa = np.mean((Bx / B)[:, None]**2 + (1.0 - (Bx / B)[:, None]**2) * cos_Bt, axis=0)
    fit_exp = lambda G: optimize.minimize_scalar(lambda l: float(np.sum((G - np.exp(-l * t_arr))**2)), bounds=(0, 0.2), method='bounded').x
    return fit_exp(G_zfc), fit_exp(G_zfa), fit_exp(G_tf)


print("\n  Finite-time-window cross-check (t in [0, 12] us, a_TF = 0.030 us^-1, N_samples=25000):")
for mode in ["Isotropic", "Ising-c", "XY-plane"]:
    l_zfc, l_zfa, l_tf = mc_finite_window(mode)
    print(f"    {mode:10s}: ZFc/TFc = {l_zfc/l_tf:.3f}, ZFab/TFc = {l_zfa/l_tf:.3f}, ZFab/ZFc = {l_zfa/l_zfc:.3f}")
    if mode == "XY-plane":
        assert 1.44 <= l_zfc / l_tf <= 1.54 and 1.35 <= l_zfa / l_tf <= 1.45 and l_zfa / l_zfc < 0.95
    if mode == "Ising-c":
        assert l_zfc / l_tf < 1.10 and l_zfa / l_zfc > 1.10


# 3b. Analytical LF Static Lorentzian Kubo-Toyabe Decoupling
print("\n[3b] Analytical LF Static Lorentzian Kubo-Toyabe Decoupling:")


def Gz_LKT_exact(t, a, w0):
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
            out[idx] = (1.0 - (a / w0) * spherical_jn(1, w0 * ti) * np.exp(-a * ti)
                        - (a / w0)**2 * (spherical_jn(0, w0 * ti) * np.exp(-a * ti) - 1.0)
                        - a * (1.0 + (a / w0)**2) * integ)
    return out


b_chk = 5.0
gz_inf_an = 1.0 + b_chk**(-2) - b_chk**(-1) * (1.0 + b_chk**(-2)) * np.arctan(b_chk)
gz_inf_2d, _ = integrate.dblquad(
    lambda mu, phi: (2.0 / np.pi) * np.sin(phi)**2 * (np.tan(phi) * mu + b_chk)**2 / (np.tan(phi)**2 + b_chk**2 + 2 * np.tan(phi) * b_chk * mu),
    0.0, np.pi / 2.0, -1.0, 1.0, epsabs=1e-10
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

gamma_mu_mT = GAMMA_MU * 1e-9
t_fit = np.linspace(0.0, 10.0, 101)
for a_val in [0.025, 0.028]:
    rates = []
    for BL in [0.0, 0.075, 0.2, 0.5, 1.0, 2.0]:
        gz = Gz_LKT_exact(t_fit, a_val, gamma_mu_mT * BL)
        l_eff = optimize.minimize_scalar(lambda l: float(np.sum((gz - np.exp(-l * t_fit))**2)), bounds=(0, 0.5), method='bounded').x
        rates.append((BL, l_eff))
    lam0 = rates[0][1]

    def f_half(BL):
        gz = Gz_LKT_exact(t_fit, a_val, gamma_mu_mT * BL)
        return optimize.minimize_scalar(lambda l: float(np.sum((gz - np.exp(-l * t_fit))**2)), bounds=(0, 0.5), method='bounded').x - 0.5 * lam0

    B_half = optimize.brentq(f_half, 0.05, 2.0, xtol=1e-4)
    print(f"  a={a_val:.3f} us^-1 (B_a={a_val/gamma_mu_mT:.4f} mT, B_1/2={B_half:.3f} mT): " +
          ", ".join(f"{BL:g}mT->{r:.4f}" for BL, r in rates))
    assert rates[1][1] > 0.028 and rates[4][1] < 0.0085


# 3c. Dipolar-Calorimetric-Zeeman-Susceptibility Triple Vise
print("\n[3c] Dipolar-Calorimetric-Zeeman-Susceptibility Triple Vise:")
zeeman_nuc_mK_T = (MU_N / K_B) * 1e3
zeeman_mu_mK_T = (MU_MU / K_B) * 1e3
zeeman_e_K_T = MU_B / K_B
x_1muB_0p5T_2K = (MU_B * 0.5) / (K_B * 2.0)
print(f"  Zeeman scales: nuclear = {zeeman_nuc_mK_T:.3f} mK/T, muon (2*mu_mu) = {2*zeeman_mu_mK_T:.2f} mK/T,")
print(f"                 1 mu_B electron = {zeeman_e_K_T:.4f} K/T => mu_B*B/(k_B*T) at (0.5T, 2K) = {x_1muB_0p5T_2K:.4f}")
assert zeeman_nuc_mK_T < 0.5 and 2 * zeeman_mu_mK_T < 7.0 and abs(x_1muB_0p5T_2K - 0.1679) < 2e-4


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

Q0_xy = cm_inv_store["XY-plane"]
Q0_iso = cm_inv_store["Isotropic"]
S_el_1p1K = 38.0 * 1.1
C_curie_1muB_cgs = (N_A * (MU_B * 1e3)**2) / (3.0 * (K_B * 1e7))
print(f"  Curie constant for m=1 mu_B: C_1 = {C_curie_1muB_cgs:.5f} emu*K/mol")
assert abs(C_curie_1muB_cgs - 0.125049) < 1e-5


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
    dS_mJ = c_cl * R_GAS * np.log(deg) * 1e3
    cpk_over_R = exact_schottky_peak_over_R(deg)
    cpk_T = c_cl * R_GAS * cpk_over_R * 1e3 / 1.1
    chi_2K = C_curie_1muB_cgs * Q0 * m_val / 2.0
    print(f"  {lbl:26s} {c_cl*1e6:10.1f} {dS_mJ:12.3f} {100*dS_mJ/S_el_1p1K:7.2f}% {cpk_T:14.3f} {chi_2K:16.2e}")
    if m_val == 1.0:
        assert dS_mJ > 4.2 and dS_mJ / S_el_1p1K > 0.10 and cpk_T > 2.5
    if m_val == 5.0 and deg == 2:
        assert dS_mJ < 1.0 and cpk_T < 0.55 and chi_2K > 2.2e-4
    if m_val == 15.0:
        assert cpk_T < 0.45 and chi_2K > 7.0e-4


# 3d. Elastic Compliance Matrix (arXiv:2301.06810) & Verified Hydrostatic-to-[100] Drift
print("\n[3d] Elastic Compliance Tensor (arXiv:2301.06810) & Stress Mapping:")
C_el = np.array([
    [243.9, 137.7,  85.0],
    [137.7, 243.9,  85.0],
    [ 85.0,  85.0, 257.2]
])
S_el = np.linalg.inv(C_el)
eps_100 = S_el @ np.array([-1.0, 0.0, 0.0])
eps_hyd = S_el @ np.array([-1.0, -1.0, -1.0])
E_100 = -1.0 / eps_100[0]
nu_xy = -eps_100[1] / eps_100[0]
nu_xz = -eps_100[2] / eps_100[0]
vol_ratio = float(np.sum(eps_100) / np.sum(eps_hyd))
print(f"  Young E_100 = {E_100:.2f} GPa (Li 2022: 160 GPa), nu_xy = {nu_xy:.4f} (Li 2022: 0.508), nu_xz = {nu_xz:.4f}")
print(f"  (dV/V)_[100] = {100*np.sum(eps_100):.4f}%/GPa, (dV/V)_hydro = {100*np.sum(eps_hyd):.4f}%/GPa")
print(f"  Volume-compression ratio: (dV/V)_[100] / (dV/V)_hydro = {vol_ratio:.4f}")
slope_hyd_yli = (0.91 - 1.27) / 1.37
err_hyd_yli = np.hypot(0.03, 0.04) / 1.37
slope_hyd_grin = -0.29
err_hyd_grin = 0.05
slope_hyd_lo, slope_hyd_hi = -0.22, -0.34
obs_100 = (0.82 - 1.03) / 0.79
err_100 = np.hypot(0.08, 0.09) / 0.79
z_diff_grin = abs(obs_100 - vol_ratio * slope_hyd_grin) / err_100
print(f"  Hydrostatic dT_TRSB/dP: Grinenko 2021 (2103.03600) = {slope_hyd_grin:.2f} +/- {err_hyd_grin:.2f} K/GPa; "
      f"Y. Li 2026 (2512.24585) = {slope_hyd_yli:.3f} +/- {err_hyd_yli:.3f} K/GPa")
print(f"  Predicted pure-volume [100] drift: {vol_ratio*slope_hyd_yli:.3f} to {vol_ratio*slope_hyd_grin:.3f} K/GPa "
      f"(1-sigma band {vol_ratio*slope_hyd_lo:.3f} to {vol_ratio*slope_hyd_hi:.3f} K/GPa)")
print(f"  Observed Grinenko (2021, 2001.08152) Sample C (1.03(8) K) -> F (0.82(9) K at -0.79 GPa): "
      f"{obs_100:.3f} +/- {err_100:.3f} K/GPa (diff = {z_diff_grin:.2f} sigma)")
assert abs(E_100 - 160.14) < 0.1 and abs(nu_xy - 0.5079) < 5e-4 and abs(vol_ratio - 0.3097) < 5e-4
assert z_diff_grin < 1.5

banner(f"ALL VERIFICATION ASSERTIONS PASSED (runtime: {time.time() - t_global_start:.2f}s)")
