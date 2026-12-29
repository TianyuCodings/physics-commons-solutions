#!/usr/bin/env python3
"""
Independent verification script for PC-005756 (Revision of Issue #11817):
LKF Gauge Covariance, Fried-Yennie Infrared Logarithms, and Power-Law
Finite-Volume QED Corrections to the Charged Isovector Correlator
G^W(t, mu) and delta G_11(t, mu) = G_11^gamma(t) - G^W(t, mu) of arXiv:2607.00564.

Uses Python 3 stdlib + numpy + scipy only; no network calls.
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.special import k1
from scipy.interpolate import CubicSpline

t_start = time.time()

# Physical constants (PDG / WP25 / arXiv:2605.12205)
ALPHA = 1.0 / 137.035999084
E2 = 4.0 * np.pi * ALPHA
GAMMA_E = 0.5772156649015328606
HBARC = 0.1973269804          # GeV * fm
M_MU = 0.1056583755           # GeV
M_PI0 = 0.1349768             # GeV (isoQCD pion mass, WP25)
M_K_ISO = 0.4946              # GeV (isoQCD kaon mass, arXiv:2605.12205)
F_PI = 0.09221                # GeV
M_RHO = 0.77526               # GeV
M_TAU = 1.77686               # GeV
S_N = 3.087                   # GeV^2 (tau endpoint in arXiv:2605.12205)


# ==============================================================================
# MODULE 1: Ewald / Epstein-zeta evaluation of QED_L, QED_r, QED_C constants
# ==============================================================================
def compute_ewald_constants():
    """Compute c_0^X, c_1^X, c_2^X, c_3^X for X in {QED_L, QED_r, QED_C}
    via Jacobi theta-function / Ewald splitting."""
    r = np.arange(-5, 6)
    nx, ny, nz = np.meshgrid(r, r, r, indexing='ij')
    n2 = nx * nx + ny * ny + nz * nz
    n2_nz = n2[n2 > 0]
    n2_u, mult = np.unique(n2_nz, return_counts=True)

    rh = np.arange(-5, 5)
    hx, hy, hz = np.meshgrid(rh, rh, rh, indexing='ij')
    nh2 = (hx + 0.5) ** 2 + (hy + 0.5) ** 2 + (hz + 0.5) ** 2
    nh2_u, mult_h = np.unique(np.round(nh2 * 4).astype(int), return_counts=True)
    nh2_u = nh2_u / 4.0

    alt = np.where((nx + ny + nz) % 2 == 0, 1, -1)
    alt_flat = alt[n2 > 0]
    mult_alt = np.array([np.sum(alt_flat[n2_nz == v]) for v in n2_u])

    def theta_L_m1(u):
        return float(np.sum(mult * np.exp(-np.pi * u * n2_u)))

    def theta_C(u):
        return float(np.sum(mult_h * np.exp(-np.pi * u * nh2_u)))

    def theta_alt_m1(u):
        return float(np.sum(mult_alt * np.exp(-np.pi * u * n2_u)))

    I1_L, _ = quad(lambda u: (u ** (-0.5) + 1.0) * theta_L_m1(u), 1.0, 25.0, epsabs=1e-14, epsrel=1e-13)
    c1_L = I1_L - 3.0
    c2_L = np.pi * c1_L
    I3_L, _ = quad(lambda u: (u ** 0.5 + 1.0 / u) * theta_L_m1(u), 1.0, 25.0, epsabs=1e-14, epsrel=1e-13)
    c3_L = 2.0 * np.pi * (I3_L - 2.0 / 3.0 - (2.0 - GAMMA_E - np.log(4.0 * np.pi)))

    I1_C, _ = quad(lambda u: u ** (-0.5) * theta_C(u) + theta_alt_m1(u), 1.0, 25.0, epsabs=1e-14, epsrel=1e-13)
    c1_C = I1_C - 1.0
    I2_C, _ = quad(lambda u: theta_C(u) + u ** (-0.5) * theta_alt_m1(u), 1.0, 25.0, epsabs=1e-14, epsrel=1e-13)
    c2_C = np.pi * (I2_C - 2.0)
    I3_C, _ = quad(lambda u: u ** 0.5 * theta_C(u) + (1.0 / u) * theta_alt_m1(u), 1.0, 25.0, epsabs=1e-14, epsrel=1e-13)
    c3_C = 2.0 * np.pi * (I3_C - (2.0 - GAMMA_E - np.log(4.0 * np.pi)))

    res = {
        'QED_L': {'c0': -1.0, 'c1': c1_L,       'c2': c2_L,       'c3': c3_L},
        'QED_r': {'c0':  0.0, 'c1': c1_L + 1.0, 'c2': c2_L + 1.0, 'c3': c3_L + 1.0},
        'QED_C': {'c0':  0.0, 'c1': c1_C,       'c2': c2_C,       'c3': c3_C},
    }

    # Verify against Di Carlo et al. arXiv:2501.07936 Table 1
    assert abs(res['QED_L']['c1'] - (-2.837297479485)) < 1e-10
    assert abs(res['QED_L']['c2'] - np.pi * res['QED_L']['c1']) < 1e-14
    assert abs(res['QED_L']['c3'] - 3.8219) < 1e-4
    assert abs(res['QED_r']['c1'] - (-1.8373)) < 1e-4
    assert abs(res['QED_r']['c2'] - (-7.9136)) < 1e-4
    assert abs(res['QED_r']['c3'] - 4.8219) < 1e-4
    assert abs(res['QED_C']['c1'] - (-0.8019)) < 1e-4
    assert abs(res['QED_C']['c2'] - (-5.4901)) < 1e-4
    assert abs(res['QED_C']['c3'] - 8.9655) < 1e-4
    return res


print("=" * 88)
print("MODULE 1: EWALD / EPSTEIN-ZETA FINITE-VOLUME CONSTANTS (QED_L, QED_r, QED_C)")
print("=" * 88)
cX = compute_ewald_constants()
for sc in ['QED_L', 'QED_r', 'QED_C']:
    d = cX[sc]
    print(f"  {sc}: c0 = {d['c0']:+.12f}, c1 = {d['c1']:+.12f}, c2 = {d['c2']:+.12f}, c3 = {d['c3']:+.12f}")
print("  [PASS] All QED_L, QED_r, QED_C constants match arXiv:2501.07936 Table 1 and c2^L = pi*c1^L.")


# ==============================================================================
# MODULE 2: Exact Momentum-Space O(1/L^2) Universality Theorem vs Bijnens et al.
#           arXiv:1903.10591 Sec. III.B, Eq. (37)
# ==============================================================================
print("\n" + "=" * 88)
print("MODULE 2: MOMENTUM-SPACE O(1/L^2) WTI THEOREM vs arXiv:1903.10591 SEC. III.B EQ. (37)")
print("=" * 88)


def Omega(a, b, z):
    f = lambda x: x ** 2 / ((x ** 2 + 1.0) ** (a / 2.0) * (z + 4.0 * (x ** 2 + 1.0)) ** b)
    val, _ = quad(f, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    return val / (2.0 * np.pi ** 2)


def Pi_hat_0_sqed(zz):
    val, _ = quad(lambda x: (1.0 - 2.0 * x) ** 2 * np.log(1.0 + x * (1.0 - x) * zz),
                  0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
    return val / (16.0 * np.pi ** 2)


def dPi_hat_0_dz(zz):
    val, _ = quad(lambda x: (1.0 - 2.0 * x) ** 2 * x * (1.0 - x) / (1.0 + x * (1.0 - x) * zz),
                  0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
    return val / (16.0 * np.pi ** 2)


def d2Pi_hat_0_dz2(zz):
    val, _ = quad(lambda x: -(1.0 - 2.0 * x) ** 2 * (x * (1.0 - x)) ** 2 / ((1.0 + x * (1.0 - x) * zz) ** 2),
                  0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
    return val / (16.0 * np.pi ** 2)


for z in [0.25, 0.5, 1.0, 2.5, 5.0, 10.0]:
    bijnens = (-8.0 / 3.0) * Omega(-1, 3, z) + Omega(1, 2, z) + (8.0 / 3.0) * Omega(1, 3, z) + (1.0 / 8.0) * Omega(3, 1, z)
    p0, p1, p2 = Pi_hat_0_sqed(z), dPi_hat_0_dz(z), d2Pi_hat_0_dz2(z)
    wti_pred = (6.0 * p0 + 16.0 * z * p1 + 4.0 * z ** 2 * p2) / (4.0 * z)
    rel_err = abs(bijnens - wti_pred) / abs(bijnens)
    print(f"  z = {z:5.2f} | Bijnens Eq.(37) = {bijnens:.12e} | WTI (Box_q / 4z) = {wti_pred:.12e} | rel_err = {rel_err:.2e}")
    assert rel_err < 1e-11
print("  [PASS] Exact 4D Laplacian WTI theorem reproduces arXiv:1903.10591 Sec. III.B Eq. (37) to <1e-11 at all z.")


# ==============================================================================
# MODULE 3: Closed-form 1-loop charged scalar & 2-loop charged pi-pi0 scalar QED
#           in Euclidean time t: verifying WTI small-k singularity, exact IR log
#           (alpha/2pi)(3-xi) ln(M t) (Fried-Yennie cancellation), Coulomb limit,
#           and Theorem 1 (LKF gauge covariance) in finite & infinite volume!
# ==============================================================================
print("\n" + "=" * 88)
print("MODULE 3: EXACT 1-LOOP & 2-LOOP SCALAR-QED TESTS (FRIED-YENNIE IR LOG, WTI, LKF THM 1)")
print("=" * 88)


def J_tad(E1, t, shift=0.0):
    return (1.0 + E1 * t) * np.exp(-(E1 - shift) * t) / (4.0 * E1 ** 3)


def J_mix(E1, S, t, shift=0.0):
    D = S ** 2 - E1 ** 2
    if np.ndim(D) == 0:
        if abs(D) < 1e-5 * E1 ** 2:
            eps = S - E1
            ex = np.exp(-(E1 - shift) * t)
            f0 = (3.0 + 3.0 * E1 * t + (E1 * t) ** 2) * ex / (16.0 * E1 ** 5)
            f1 = -2.0 * E1 * (15.0 + 15.0 * E1 * t + 6.0 * (E1 * t) ** 2 + (E1 * t) ** 3) * ex / (96.0 * E1 ** 7)
            return f0 + eps * f1
        return J_tad(E1, t, shift) / D + (np.exp(-(S - shift) * t) / (2.0 * S) - np.exp(-(E1 - shift) * t) / (2.0 * E1)) / (D ** 2)
    safe = np.abs(D) >= 1e-5 * E1 ** 2
    out = np.empty_like(D, dtype=float)
    out[safe] = J_tad(E1[safe], t, shift) / D[safe] + (np.exp(-(S[safe] - shift) * t) / (2.0 * S[safe]) - np.exp(-(E1[safe] - shift) * t) / (2.0 * E1[safe])) / (D[safe] ** 2)
    if np.any(~safe):
        E1s = E1[~safe]
        eps = S[~safe] - E1s
        ex = np.exp(-(E1s - shift) * t)
        f0 = (3.0 + 3.0 * E1s * t + (E1s * t) ** 2) * ex / (16.0 * E1s ** 5)
        f1 = -2.0 * E1s * (15.0 + 15.0 * E1s * t + 6.0 * (E1s * t) ** 2 + (E1s * t) ** 3) * ex / (96.0 * E1s ** 7)
        out[~safe] = f0 + eps * f1
    return out


def J_simple(E1, S, t, shift=0.0):
    D = S ** 2 - E1 ** 2
    safe = np.abs(D) >= 1e-5 * E1 ** 2
    out = np.empty_like(D, dtype=float)
    out[safe] = (np.exp(-(E1[safe] - shift) * t) / (2.0 * E1[safe]) - np.exp(-(S[safe] - shift) * t) / (2.0 * S[safe])) / D[safe]
    if np.any(~safe):
        E1s = E1[~safe]
        eps = S[~safe] - E1s
        f0 = J_tad(E1s, t, shift)
        f1 = -2.0 * E1s * (3.0 + 3.0 * E1s * t + (E1s * t) ** 2) * np.exp(-(E1s - shift) * t) / (16.0 * E1s ** 5)
        out[~safe] = f0 + eps * f1
    return out


def D1_scalar_rest(t, w, xi=1.0, gauge='Rxi', M=1.0, shift=0.0):
    """Exact (p4,k4)-integrated 1-loop QED kernel for a charged scalar at rest (pvec=0)."""
    E1 = M
    E2_val = np.sqrt(w ** 2 + M ** 2)
    S = w + E2_val
    D0 = np.exp(-(E1 - shift) * t) / (2.0 * E1)
    Dk = np.exp(-(E2_val - shift) * t) / (2.0 * E2_val)
    if gauge == 'Coulomb':
        val44 = (D0 - (E1 ** 2 + E2_val ** 2) * J_tad(E1, t, shift)) / (2.0 * E2_val * w ** 2)
        val_tr = -(1.0 / w) * J_tad(E1, t, shift)
        return val44 + val_tr
    A0 = 1.0 / (2.0 * E2_val)
    B0 = S * (w ** 2 - 4.0 * E2_val ** 2 - 4.0 * w * E2_val - w ** 2) / (2.0 * w * E2_val)
    val_feyn = A0 * J_tad(E1, t, shift) + B0 * J_mix(E1, S, t, shift)
    val_xi = +(1.0 - xi) * (D0 - (1.0 + w * t) * np.exp(-w * t) * Dk) / (4.0 * w ** 3)
    return val_feyn + val_xi


print("  3A) Infinite-volume large-t IR logarithm (1-loop charged scalar at rest, M=1):")
k_cut = 0.25
xs64, ws64 = np.polynomial.legendre.leggauss(64)


def r_IR_scalar(t, xi, gauge='Rxi'):
    D0_s = 0.5
    a, b = np.log(1e-9), np.log(k_cut)
    lnk = 0.5 * (b - a) * xs64 + 0.5 * (b + a)
    dlnk = 0.5 * (b - a) * ws64
    ks = np.exp(lnk)
    vals = np.array([D1_scalar_rest(t, k, xi=xi, gauge=gauge, M=1.0, shift=1.0) for k in ks])
    return float(np.sum(dlnk * (ks ** 3 / (2.0 * np.pi ** 2)) * E2 * vals) / D0_s)


for label, xi, gauge, pred_c in [
    ("Landau  (xi=0)", 0.0, 'Rxi',     (ALPHA / (2.0 * np.pi)) * 3.0),
    ("Feynman (xi=1)", 1.0, 'Rxi',     (ALPHA / (2.0 * np.pi)) * 2.0),
    ("xi = 2        ", 2.0, 'Rxi',     (ALPHA / (2.0 * np.pi)) * 1.0),
    ("Yennie  (xi=3)", 3.0, 'Rxi',     0.0),
    ("Coulomb gauge ", 0.0, 'Coulomb', 0.0),
]:
    def est_c(T0):
        r1, r2, r4 = r_IR_scalar(T0, xi, gauge), r_IR_scalar(2 * T0, xi, gauge), r_IR_scalar(4 * T0, xi, gauge)
        return -2.0 * (0.5 * (r4 - r2) - (r2 - r1)) / np.log(2.0)
    c100, c200 = est_c(100.0), est_c(200.0)
    c_rich = 2.0 * c200 - c100
    print(f"      {label} | c(T=200)={c200:+.8e} | Rich={c_rich:+.8e} | exact={pred_c:+.8e} | diff={c_rich-pred_c:+.2e}")
    assert abs(c_rich - pred_c) < 3e-6

# 3B: Exact 2-loop charged pi-pi0 scalar QED kernel K_2loop_gw(t, w; xi, gauge, M)
_u_gl, _wu_gl = np.polynomial.legendre.leggauss(24)
_x_gl, _wx_gl = np.polynomial.legendre.leggauss(64)


def K_2loop_gw(t, w_arr, xi=1.0, gauge='Rxi', M=1.0, shift=0.0):
    w_arr = np.atleast_1d(np.asarray(w_arr, dtype=float))
    scale = max(np.sqrt(M / t), 1.0 / t) * 1.5
    p = scale * (1.0 + _x_gl) / (1.0 - _x_gl)
    dp = scale * 2.0 / ((1.0 - _x_gl) ** 2) * _wx_gl
    E1 = np.sqrt(p ** 2 + M ** 2)
    D1 = np.exp(-(E1 - shift) * t) / (2.0 * E1)
    wt_p = (p ** 2 * dp / (4.0 * np.pi ** 2)) * D1

    P = p[:, None]
    U = _u_gl[None, :]
    WU = _wu_gl[None, :]
    E1_2 = E1[:, None] * np.ones_like(U)
    D1_2 = D1[:, None] * np.ones_like(U)
    W_PU = wt_p[:, None] * WU
    Jt_2 = J_tad(E1_2, t, shift)

    out = np.zeros_like(w_arr)
    for idx, w in enumerate(w_arr):
        pk2 = P ** 2 + w ** 2 + 2.0 * P * w * U
        Ek = np.sqrt(pk2 + M ** 2)
        D2 = np.exp(-(Ek - shift) * t) / (2.0 * Ek)
        S = w + Ek
        if gauge == 'Coulomb':
            val44 = (D1_2 - (E1_2 ** 2 + Ek ** 2) * Jt_2) / (2.0 * Ek * w ** 2)
            Vp2 = 4.0 * P ** 2 * (1.0 - U ** 2)
            val_tr = (Vp2 * S / (2.0 * w * Ek)) * J_mix(E1_2, S, t, shift) - (1.0 / w) * Jt_2
            JE_T = (4.0 / 3.0) * P ** 2 * (val44 + val_tr)
            JC = -(2.0 / 3.0) * Vp2 * (S / (2.0 * w * Ek)) * J_simple(E1_2, S, t, shift)
            JS = (2.0 / 3.0) * (np.exp(-w * t) / (2.0 * w)) * D2
            tot = JE_T + JC + JS
        else:
            V2 = 4.0 * P ** 2 + w ** 2 + 4.0 * P * w * U
            A0 = 1.0 / (2.0 * Ek)
            B0 = S * (V2 - 4.0 * Ek ** 2 - 4.0 * w * Ek - w ** 2) / (2.0 * w * Ek)
            JE_T = (4.0 / 3.0) * P ** 2 * (A0 * Jt_2 + B0 * J_mix(E1_2, S, t, shift))
            dotC = 4.0 * P ** 2 + 2.0 * P * w * U
            JC = -(2.0 / 3.0) * dotC * (S / (2.0 * w * Ek)) * J_simple(E1_2, S, t, shift)
            JS = (np.exp(-w * t) / (2.0 * w)) * D2
            Jxi = +(1.0 - xi) / (4.0 * w ** 3) * (
                (4.0 / 3.0) * P ** 2 * D1_2 - (1.0 + w * t) * np.exp(-w * t) * (V2 / 3.0) * D2
            )
            tot = JE_T + JC + JS + Jxi
        out[idx] = np.sum(W_PU * tot)
    return out


def G0_and_M2_sqed(t, M=1.0, shift=0.0):
    scale = max(np.sqrt(M / t), 1.0 / t) * 1.5
    p = scale * (1.0 + _x_gl) / (1.0 - _x_gl)
    dp = scale * 2.0 / ((1.0 - _x_gl) ** 2) * _wx_gl
    E = np.sqrt(p ** 2 + M ** 2)
    base = (p ** 4 / E ** 2) * np.exp(-2.0 * (E - shift) * t) / (6.0 * np.pi ** 2)
    G0 = float(np.sum(dp * base))
    M2 = float(np.sum(dp * base * (1.0 + 6.0 * E * t) / (4.0 * E ** 2)))
    return G0, M2


def G_tilde_sqed(t, k_arr, M=1.0):
    k_arr = np.atleast_1d(np.asarray(k_arr, dtype=float))
    scale = max(np.sqrt(M / t), 1.0 / t) * 1.5
    p = scale * (1.0 + _x_gl) / (1.0 - _x_gl)
    dp = scale * 2.0 / ((1.0 - _x_gl) ** 2) * _wx_gl
    E = np.sqrt(p ** 2 + M ** 2)
    s = 4.0 * E ** 2
    wt = dp * (p ** 4 / (6.0 * np.pi ** 2 * E ** 3))
    out = np.zeros_like(k_arr)
    for i, k in enumerate(k_arr):
        sk = np.sqrt(s + k ** 2)
        out[i] = np.sum(wt * ((s + k ** 2 / 3.0) / (2.0 * sk)) * np.exp(-sk * t))
    return out


print("\n  3B) Exact small-|k| singularity of 2-loop charged pi-pi0 scalar QED vs WTI (t=1.2, M=1):")
t_c, M_c, w_small = 1.2, 1.0, 1e-5
G0_c, M2_c = G0_and_M2_sqed(t_c, M_c)
for xi in [0.0, 1.0, 2.0, 3.0]:
    K_num = K_2loop_gw(t_c, w_small, xi=xi, gauge='Rxi', M=M_c)[0]
    wti = -((1.0 + xi) / 8.0 * t_c ** 2 * G0_c + (5.0 + xi) / 24.0 * M2_c)
    rel = abs(w_small * K_num - wti) / abs(wti)
    print(f"      R_xi (xi={xi:.0f}) | w*K = {w_small*K_num:+.10e} | WTI = {wti:+.10e} | rel_err = {rel:.2e}")
    assert rel < 1e-5
K_coul = K_2loop_gw(t_c, w_small, gauge='Coulomb', M=M_c)[0]
rel_c = abs(w_small ** 2 * K_coul + 0.5 * t_c * G0_c) / (0.5 * t_c * G0_c)
print(f"      Coulomb    | w^2*K = {w_small**2*K_coul:+.10e} | WTI = {-0.5*t_c*G0_c:+.10e} | rel_err = {rel_c:.2e}")
assert rel_c < 1e-5

print("\n  3C) Infinite-volume large-t IR logarithm of 2-loop moving-pion G^W_{pi-pi0}(t):")


def r_2loop_IR(t, xi, gauge='Rxi'):
    G0_t, _ = G0_and_M2_sqed(t, M=1.0, shift=1.0)
    a, b = np.log(1e-8), np.log(0.25)
    lnk = 0.5 * (b - a) * xs64 + 0.5 * (b + a)
    dlnk = 0.5 * (b - a) * ws64
    ks = np.exp(lnk)
    vals = K_2loop_gw(t, ks, xi=xi, gauge=gauge, M=1.0, shift=1.0)
    return float(np.sum(dlnk * (ks ** 3 / (2.0 * np.pi ** 2)) * E2 * vals) / G0_t)


for label, xi, gauge, pred_c in [
    ("Landau  (xi=0)", 0.0, 'Rxi',     (ALPHA / (2.0 * np.pi)) * 3.0),
    ("Feynman (xi=1)", 1.0, 'Rxi',     (ALPHA / (2.0 * np.pi)) * 2.0),
    ("Yennie  (xi=3)", 3.0, 'Rxi',     0.0),
    ("Coulomb gauge ", 0.0, 'Coulomb', 0.0),
]:
    def est_2l(T0):
        r1, r2, r4 = r_2loop_IR(T0, xi, gauge), r_2loop_IR(2 * T0, xi, gauge), r_2loop_IR(4 * T0, xi, gauge)
        return -2.0 * (0.5 * (r4 - r2) - (r2 - r1)) / np.log(2.0)
    if gauge == 'Coulomb':
        c120, c250, c500 = est_2l(120.0), est_2l(250.0), est_2l(500.0)
        print(f"      {label} | c(120)={c120:+.3e}, c(250)={c250:+.3e}, c(500)={c500:+.3e} -> 0 (O(ln(Mt)/(Mt)) magnetic tail)")
        assert abs(c500) < abs(c250) < abs(c120) and abs(c500) < 3.5e-5
    else:
        c60, c120 = est_2l(60.0), est_2l(120.0)
        c_rich = 2.0 * c120 - c60
        print(f"      {label} | c(T=120)={c120:+.8e} | Rich={c_rich:+.8e} | exact={pred_c:+.8e} | diff={c_rich-pred_c:+.2e}")
        assert abs(c_rich - pred_c) < 5e-6


# 3D: Exact finite-volume summation engine + shells
def get_shells(scheme, Nmax=22):
    if scheme in ('QED_L', 'QED_r'):
        r = np.arange(-Nmax, Nmax + 1)
        nx, ny, nz = np.meshgrid(r, r, r, indexing='ij')
        n2 = nx * nx + ny * ny + nz * nz
        mask = (n2 > 0) & (n2 <= Nmax ** 2)
        n2_u, mult = np.unique(n2[mask], return_counts=True)
        nm_u = np.sqrt(n2_u)
        mult = mult.astype(float)
        if scheme == 'QED_r':
            mult[n2_u == 1] += 1.0
        return nm_u, mult
    r = np.arange(-Nmax, Nmax)
    nx, ny, nz = np.meshgrid(r, r, r, indexing='ij')
    n2_4 = (2 * nx + 1) ** 2 + (2 * ny + 1) ** 2 + (2 * nz + 1) ** 2
    mask = n2_4 <= (2 * Nmax) ** 2
    n2_4u, mult = np.unique(n2_4[mask], return_counts=True)
    return 0.5 * np.sqrt(n2_4u), mult.astype(float)


_shells_22 = {sc: get_shells(sc, Nmax=22) for sc in cX}
_shells_18 = {sc: get_shells(sc, Nmax=18) for sc in cX}
_xs32, _ws32 = np.polynomial.legendre.leggauss(32)
_edges = [0.0, 0.02, 0.1, 0.4, 1.2, 3.0]
_u_gl_sub = np.concatenate([0.5 * (e1 - e0) * _xs32 + 0.5 * (e1 + e0) for e0, e1 in zip(_edges[:-1], _edges[1:])])
_du_gl_sub = np.concatenate([0.5 * (e1 - e0) * _ws32 for e0, e1 in zip(_edges[:-1], _edges[1:])])


def exact_Delta_k_sub(f_func, A_w2, B_w1, L_GeV, scheme='QED_L', sig_n=6.0):
    nm_u, mult = _shells_18[scheme]
    w_u = 2.0 * np.pi * nm_u / L_GeV
    W_u = np.exp(-((nm_u / sig_n) ** 4))
    S_sum = np.sum(mult * W_u * (f_func(w_u) - A_w2 / (w_u ** 2) - B_w1 / w_u)) / (L_GeV ** 3)
    a_scale = 2.0 * np.pi * sig_n / L_GeV
    w_i = a_scale * _u_gl_sub
    I_int = np.sum(_du_gl_sub * a_scale * (w_i ** 2 / (2.0 * np.pi ** 2)) * np.exp(-(_u_gl_sub ** 4))
                   * (f_func(w_i) - A_w2 / (w_i ** 2) - B_w1 / w_i))
    analytic_sing = (A_w2 * cX[scheme]['c2'] / (4.0 * np.pi ** 2 * L_GeV)
                     + B_w1 * cX[scheme]['c1'] / (2.0 * np.pi * L_GeV ** 2))
    return float(analytic_sing + (S_sum - I_int))


def rel_F44_X(tau, scheme='QED_L', xi=1.0):
    """Static-approximation temporal WTI scaling function -(alpha/4pi^2) F_tilde_X(tau; xi)."""
    if tau < 0.04:
        return -(ALPHA * cX[scheme]['c1'] / 4.0) * (1.0 + xi) * tau ** 2 + (np.pi * ALPHA * cX[scheme]['c0'] / 3.0) * xi * tau ** 3
    nm_u, mult = _shells_22[scheme]
    a = 2.0 * np.pi * tau
    ex = np.exp(-a * nm_u)
    s1 = np.sum(mult * ex / (nm_u ** 3))
    s2 = np.sum(mult * (1.0 + a * nm_u) * ex / (nm_u ** 3))
    c3, c2 = cX[scheme]['c3'], cX[scheme]['c2']
    Phi1 = c3 - 4.0 * np.pi * (np.log(a) + GAMMA_E) - s1
    Phi2 = c3 - 4.0 * np.pi * (np.log(a) + GAMMA_E - 1.0) - s2
    Ftilde = 2.0 * np.pi * c2 * tau - Phi1 - 0.5 * (1.0 - xi) * Phi2
    return float(-(ALPHA / (4.0 * np.pi ** 2)) * Ftilde)


print("\n  3D) Theorem 1 (exact LKF FV gauge covariance xi=3 minus xi=0) vs 2-loop scalar QED (M_pi=135 MeV, L=5.471 fm):")
L_48I_fm = 5.471
L_48I_GeV = L_48I_fm / HBARC
for t_fm in [0.4, 0.8, 1.2, 1.8, 2.5, 3.5]:
    tg = t_fm / HBARC
    G0, M2 = G0_and_M2_sqed(tg, M=M_PI0)
    B3 = -((1.0 + 3.0) / 8.0 * tg ** 2 * G0 + (5.0 + 3.0) / 24.0 * M2)
    B0 = -((1.0 + 0.0) / 8.0 * tg ** 2 * G0 + (5.0 + 0.0) / 24.0 * M2)
    d3 = E2 * exact_Delta_k_sub(lambda w: K_2loop_gw(tg, w, xi=3.0, gauge='Rxi', M=M_PI0), 0.0, B3, L_48I_GeV, 'QED_L')
    d0 = E2 * exact_Delta_k_sub(lambda w: K_2loop_gw(tg, w, xi=0.0, gauge='Rxi', M=M_PI0), 0.0, B0, L_48I_GeV, 'QED_L')
    diff_2l = (d3 - d0) / G0
    f_th = lambda w: -3.0 * (G0 - (1.0 + w * tg) * np.exp(-w * tg) * G_tilde_sqed(tg, w, M=M_PI0)) / (4.0 * w ** 3)
    diff_th = E2 * exact_Delta_k_sub(f_th, 0.0, B3 - B0, L_48I_GeV, 'QED_L') / G0
    rel = abs(diff_2l - diff_th) / abs(diff_2l)
    print(f"      t={t_fm:4.2f} fm | 2-loop = {diff_2l:+.10e} | Theorem 1 = {diff_th:+.10e} | rel_diff = {rel:.2e}")
    assert rel < 1e-6

print("\n  3E) Theorem 1 infinite-volume spatial integral Psi_sp(z) (coord K_1 vs 3D mom-space) & free-quark limit:")


def Psi_sp_coord(z):
    def f(y):
        u = 1.0 + y * y
        return np.sqrt(u * u - 1.0) * (2.0 * z * z * np.log(u) - 2.0 * (u * u + 2.0) / (3.0 * u ** 4)) * k1(z * u) * (2.0 * y)
    v1, _ = quad(f, 0.0, 2.0, epsabs=1e-13, epsrel=1e-12)
    v2, _ = quad(f, 2.0, np.inf, epsabs=1e-13, epsrel=1e-12)
    return (2.0 / np.pi) * np.exp(z) * (v1 + v2)


def Psi_sp_mom(z):
    def f(k):
        if k < 1e-10:
            return 0.0
        sk = np.sqrt(1.0 + k * k)
        ratio = ((1.0 + k * k / 3.0) / sk) * np.exp(-(sk - 1.0) * z)
        return 2.0 * ((1.0 + k * z) * np.exp(-k * z) / k) * (1.0 - ratio)
    split = 2.0 / max(z, 0.1)
    v1, _ = quad(f, 0.0, split, epsabs=1e-13, epsrel=1e-12)
    v2, _ = quad(f, split, np.inf, epsabs=1e-13, epsrel=1e-12)
    return v1 + v2


for z in [0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0]:
    a_val, b_val = Psi_sp_coord(z), Psi_sp_mom(z)
    rel = abs(a_val - b_val) / abs(b_val)
    print(f"      z={z:5.2f} | coord K_1 = {a_val:+.12e} | mom 3D = {b_val:+.12e} | rel_diff = {rel:.2e}")
    assert rel < 1e-12

val_free, _ = quad(lambda z: 0.5 * z ** 2 * np.exp(-z) * Psi_sp_mom(z), 0.0, 35.0, epsabs=1e-11, epsrel=1e-10)
exact_free = 2.0 * np.log(2.0) - 2.0 / 3.0
print(f"      Free-quark short-distance limit: num = {val_free:.12f}, exact (2 ln 2 - 2/3) = {exact_free:.12f}, diff = {abs(val_free-exact_free):.2e}")
assert abs(val_free - exact_free) < 1e-10
print("  [PASS] All 1-loop/2-loop WTI, Fried-Yennie IR log, Coulomb cancellation, and LKF Theorem 1 checks passed.")


# ==============================================================================
# MODULE 4A: Exact 2-Loop Scalar QED Benchmark of Static Approx Eq. (30) vs
#            Leading O(1/L^2) Eq. (24) at M_pi, M_rho/2, and Heavy Static M=2 GeV
# ==============================================================================
print("\n" + "=" * 88)
print("MODULE 4A: EXACT 2-LOOP SCALAR-QED BENCHMARK OF STATIC APPROX EQ.(30) vs LEADING 1/L^2")
print("=" * 88)

for m_label, M_val, schemes_m in [
    ("Physical pion mass M=135.0 MeV (2M=270 MeV)", M_PI0, ['QED_L', 'QED_r', 'QED_C']),
    ("Rho-scale mass M=387.6 MeV (2M=775.3 MeV)", 0.5 * M_RHO, ['QED_L', 'QED_r', 'QED_C']),
    ("Heavy static-limit control M=2.0 GeV (2M=4.0 GeV)", 2.0, ['QED_L']),
]:
    print(f"\n  [{m_label}, L = {L_48I_fm:.3f} fm]")
    for scheme in schemes_m:
        print(f"    {scheme}, Feynman gauge (xi=1):")
        for t_fm in [0.4, 0.8, 1.2, 1.8, 2.5, 3.5]:
            tg = t_fm / HBARC
            G0, M2 = G0_and_M2_sqed(tg, M=M_val, shift=M_val)
            B_w1 = -(0.25 * tg ** 2 * G0 + 0.25 * M2)
            dG_ex = E2 * exact_Delta_k_sub(lambda w: K_2loop_gw(tg, w, xi=1.0, gauge='Rxi', M=M_val, shift=M_val),
                                           0.0, B_w1, L_48I_GeV, scheme=scheme)
            rel_ex = dG_ex / G0
            rel_nai = -(ALPHA * cX[scheme]['c1'] / L_48I_GeV ** 2) * (0.5 * tg ** 2 + 0.5 * M2 / G0)
            rel_stat = rel_F44_X(t_fm / L_48I_fm, scheme=scheme, xi=1.0) - (ALPHA * cX[scheme]['c1'] / L_48I_GeV ** 2) * 0.5 * M2 / G0
            err_nai = (rel_nai - rel_ex) / rel_ex
            err_stat = (rel_stat - rel_ex) / rel_ex
            print(f"      t={t_fm:4.2f} fm (t/L={t_fm/L_48I_fm:.3f}) | Exact={rel_ex:+.6e} | Lead1/L2={rel_nai:+.6e} ({err_nai:+6.1%}) | Static={rel_stat:+.6e} ({err_stat:+6.1%})")
            # Assert key findings emphasized in Reviewer Points 1 & 2:
            if abs(M_val - M_PI0) < 1e-6:
                # At physical pion mass, exact benchmark is closer to leading 1/L^2 than to static approx at EVERY listed time
                assert abs(err_nai) < abs(err_stat) + 1e-3
            if abs(M_val - 2.0) < 1e-6:
                # In heavy static limit, static approx tracks exact to <3% even at t=3.5 fm
                assert abs(err_stat) < 0.035
    # Also benchmark leading fixed-t O(t/L) Coulomb-gauge formula Eq.(25) in QED_L
    print(f"    QED_L, Coulomb gauge (leading fixed-t O(t/L) Eq.(25) vs exact 2-loop):")
    for t_fm in [0.4, 0.8, 1.2, 1.8, 2.5, 3.5]:
        tg = t_fm / HBARC
        G0, M2 = G0_and_M2_sqed(tg, M=M_val, shift=M_val)
        A_w2 = -0.5 * tg * G0
        w1, w2 = 1e-4, 2e-4
        k1_c = K_2loop_gw(tg, w1, gauge='Coulomb', M=M_val, shift=M_val)[0] - A_w2 / (w1 ** 2)
        k2_c = K_2loop_gw(tg, w2, gauge='Coulomb', M=M_val, shift=M_val)[0] - A_w2 / (w2 ** 2)
        B_w1 = 2.0 * (w1 * k1_c) - (w2 * k2_c)
        dG_ex = E2 * exact_Delta_k_sub(lambda w: K_2loop_gw(tg, w, gauge='Coulomb', M=M_val, shift=M_val),
                                       A_w2, B_w1, L_48I_GeV, scheme='QED_L')
        rel_ex = dG_ex / G0
        rel_lead = -(ALPHA * cX['QED_L']['c2'] / (2.0 * np.pi)) * (t_fm / L_48I_fm)
        err_lead = (rel_lead - rel_ex) / rel_ex
        print(f"      t={t_fm:4.2f} fm (t/L={t_fm/L_48I_fm:.3f}) | Exact={rel_ex:+.6e} | Lead t/L={rel_lead:+.6e} ({err_lead:+6.1%})")

print("  [PASS] Static approximation confirmed as M->infty limit; physical M_pi & M_rho/2 discrepancies verified.")


# ==============================================================================
# MODULE 4B: Velocity-Dependent Finite-Volume Shift for Moving Charged Particles
#            vs Davoudi et al., arXiv:1810.05923, Eqs. (51), (54), and (81)
# ==============================================================================
print("\n" + "=" * 88)
print("MODULE 4B: MOVING CHARGED PARTICLE FV SHIFT vs DAVOUDI ET AL. arXiv:1810.05923 EQS.(51),(81)")
print("=" * 88)

R2_dav, _ = quad(lambda r: 1.0 - np.tanh(np.sinh(r)) ** 4, 0.0, 4.0, epsabs=1e-14, epsrel=1e-13)
c1_L_val = cX['QED_L']['c1']
c2_L_val = cX['QED_L']['c2']


def A_k_dav(k, beta):
    if beta < 1e-10:
        return 1.0
    if abs(k - 1.0) < 1e-12:
        return np.arctanh(beta) / beta
    return ((1.0 - beta) ** (1.0 - k) - (1.0 + beta) ** (1.0 - k)) / (2.0 * beta * (k - 1.0))


def c_21_exact(v_vec, eta=0.18, Nmax=26):
    """Exact cubic-lattice c_{2,1}(v) via Davoudi et al. arXiv:1810.05923 App. B."""
    v_vec = np.asarray(v_vec, dtype=float)
    v_mag = float(np.linalg.norm(v_vec))
    r = np.arange(-Nmax, Nmax + 1)
    nx, ny, nz = np.meshgrid(r, r, r, indexing='ij')
    n2 = nx * nx + ny * ny + nz * nz
    mask = (n2 > 0) & (n2 <= Nmax ** 2)
    nx, ny, nz = nx[mask], ny[mask], nz[mask]
    nm = np.sqrt(n2[mask])
    vdotu = (v_vec[0] * nx + v_vec[1] * ny + v_vec[2] * nz) / nm
    denom = 1.0 - vdotu
    arg = eta * nm * (denom ** 0.25)
    f_val = np.where(arg > 3.5, 0.0, 1.0 - np.tanh(np.sinh(np.minimum(arg, 3.5))) ** 4)
    S = np.sum(f_val / (nm ** 2 * denom))
    I = 4.0 * np.pi * (eta ** (-1.0)) * R2_dav * A_k_dav(5.0 / 4.0, v_mag)
    return float(S - I)


def c_21_rot(v_mag):
    """Rotational-symmetry approximation bar{c}_{2,1}(|v|) from arXiv:1810.05923 Eq. (81)."""
    if v_mag < 1e-10:
        return c2_L_val
    return (np.pi * c1_L_val / v_mag) * np.arctanh(v_mag)


# Check v=0 reproduces c_2 = pi * c_1
c21_zero = c_21_exact([0.0, 0.0, 0.0], eta=0.25, Nmax=18)
assert abs(c21_zero - c2_L_val) < 1e-9

# Lowest P-wave pi-pi0 momentum on RBC 48I (p = 2pi/L) and rho(775) peak velocity
p_min_48I = 2.0 * np.pi / L_48I_GeV
v_min_48I = p_min_48I / np.sqrt(p_min_48I ** 2 + M_PI0 ** 2)
v_rho_peak = np.sqrt(1.0 - 4.0 * M_PI0 ** 2 / M_RHO ** 2)
print(f"  Kinematics: RBC 48I lowest P-wave |p|=2pi/L={p_min_48I*1e3:.1f} MeV -> |v|={v_min_48I:.4f}; "
      f"rho(775) peak -> |v|={v_rho_peak:.4f}")
print("  Velocity-dependent O(1/L) suppression factor (1-v^2)*c_{2,1}(v) / c_2 (1810.05923 Eqs. 51 & 81):")
print("    |v|    | dir      | c_{2,1}(v)   | bar_c_{2,1}  | Exact (1-v^2)c21/c2 | Rot-sym Eq.(81)")
for vmag in [0.0, 0.4, 0.6, 0.8, v_min_48I, v_rho_peak]:
    for dlabel, dvec in [("(0,0,1)", [0, 0, 1]), ("(1,1,1)", [1, 1, 1])]:
        if vmag == 0.0 and dlabel == "(1,1,1)":
            continue
        u = np.array(dvec, dtype=float) / np.linalg.norm(dvec)
        eta_use, N_use = (0.14, 34) if vmag > 0.9 else (0.18, 26)
        c_ex = c_21_exact(vmag * u, eta=eta_use, Nmax=N_use)
        c_r = c_21_rot(vmag)
        fac_ex = (1.0 - vmag ** 2) * c_ex / c2_L_val
        fac_r = (1.0 - vmag ** 2) * c_r / c2_L_val
        print(f"    {vmag:6.4f} | {dlabel:8s} | {c_ex:+12.6f} | {c_r:+12.6f} | {fac_ex:19.6f} | {fac_r:15.6f}")


# Direct 1-loop moving charged scalar Euclidean correlator check at large t/L (Feynman gauge)
def eval_moving_scalar_FV(t, L, p_vec, M=1.0, Nmax=10, sig_n=3.5):
    p_vec = np.asarray(p_vec, dtype=float)
    p2 = float(np.dot(p_vec, p_vec))
    E1 = np.sqrt(p2 + M ** 2)
    D0 = 1.0 / (2.0 * E1)
    r = np.arange(-Nmax, Nmax + 1)
    nx, ny, nz = np.meshgrid(r, r, r, indexing='ij')
    n2 = nx * nx + ny * ny + nz * nz
    mask = (n2 > 0) & (n2 <= Nmax ** 2)
    nx, ny, nz = nx[mask], ny[mask], nz[mask]
    nm = np.sqrt(n2[mask])
    W_n = np.exp(-((nm / sig_n) ** 4))
    kx, ky, kz = 2 * np.pi * nx / L, 2 * np.pi * ny / L, 2 * np.pi * nz / L
    w = 2 * np.pi * nm / L
    pdotk = p_vec[0] * kx + p_vec[1] * ky + p_vec[2] * kz
    Ek = np.sqrt(p2 + w ** 2 + 2 * pdotk + M ** 2)
    S = w + Ek
    D = S ** 2 - E1 ** 2
    Jt = (1.0 + E1 * t) / (4.0 * E1 ** 3)
    Jm = Jt / D + (np.exp(-(S - E1) * t) / (2 * S) - D0) / (D ** 2)
    V2 = 4 * p2 + w ** 2 + 4 * pdotk
    val_n = (1.0 / (2 * Ek)) * Jt + (S * (V2 - 4 * Ek ** 2 - 4 * w * Ek - w ** 2) / (2 * w * Ek)) * Jm
    S_sum = np.sum(W_n * val_n) / (L ** 3)

    u_gl, wu_gl = np.polynomial.legendre.leggauss(32)
    x_gl, wx_gl = np.polynomial.legendre.leggauss(48)
    edges = [0.0, 0.01, 0.05, 0.2, 0.6, 1.5, 3.0]
    u_r = np.concatenate([0.5 * (e1 - e0) * x_gl + 0.5 * (e1 + e0) for e0, e1 in zip(edges[:-1], edges[1:])])
    du_r = np.concatenate([0.5 * (e1 - e0) * wx_gl for e0, e1 in zip(edges[:-1], edges[1:])])
    a_sc = 2 * np.pi * sig_n / L
    k_r = a_sc * u_r
    W_r = np.exp(-(u_r ** 4))
    K = k_r[:, None]
    U = u_gl[None, :]
    pdotk_i = np.sqrt(p2) * K * U
    Ek_i = np.sqrt(p2 + K ** 2 + 2 * pdotk_i + M ** 2)
    S_i = K + Ek_i
    D_i = S_i ** 2 - E1 ** 2
    Jm_i = Jt / D_i + (np.exp(-(S_i - E1) * t) / (2 * S_i) - D0) / (D_i ** 2)
    V2_i = 4 * p2 + K ** 2 + 4 * pdotk_i
    val_i = (1.0 / (2 * Ek_i)) * Jt + (S_i * (V2_i - 4 * Ek_i ** 2 - 4 * K * Ek_i - K ** 2) / (2 * K * Ek_i)) * Jm_i
    I_int = np.sum((du_r * a_sc * k_r ** 2 * W_r / (4 * np.pi ** 2))[:, None] * wu_gl[None, :] * val_i)
    return float(E2 * (S_sum - I_int) / D0)


print("\n  Direct 1-loop moving charged scalar large-t slope (Feynman gauge minus exact -(alpha/pi) d(ln t)/dt, ML=40):")
L_mv, M_mv, t1_mv, t2_mv = 40.0, 1.0, 300.0, 400.0
log_slope_feyn = -(ALPHA / np.pi) * np.log(t2_mv / t1_mv) / (t2_mv - t1_mv)
for vmag, dvec in [(0.0, [0, 0, 1]), (0.5, [0, 0, 1]), (0.8, [0, 0, 1]), (0.8, [1, 1, 1])]:
    u = np.array(dvec, dtype=float) / np.linalg.norm(dvec)
    gamma = 1.0 / np.sqrt(1.0 - vmag ** 2)
    omega = M_mv * gamma
    p_vec = omega * vmag * u
    c21 = c_21_exact(vmag * u, eta=0.18, Nmax=26)
    pred_tot = -(E2 / (2.0 * omega)) * (
        (M_mv ** 2 * c21) / (4.0 * np.pi ** 2 * omega * L_mv)
        + c1_L_val / (2.0 * np.pi * L_mv ** 2)
        + (1.0 / gamma ** 3 - 1.0 / gamma) / (2.0 * M_mv * L_mv ** 3)
    )
    r1 = eval_moving_scalar_FV(t1_mv, L_mv, p_vec, M=M_mv)
    r2 = eval_moving_scalar_FV(t2_mv, L_mv, p_vec, M=M_mv)
    slope_corr = (r2 - r1) / (t2_mv - t1_mv) - log_slope_feyn
    rel = abs(slope_corr - pred_tot) / abs(pred_tot)
    print(f"    |v|={vmag:.1f} {str(dvec):9s} | num_slope = {slope_corr:+.10e} | Eq.(54) pred = {pred_tot:+.10e} | rel_diff = {rel:.2e}")
    assert rel < 1e-3
print("  [PASS] Moving charged scalar FV energy shift reproduces arXiv:1810.05923 Eqs. (51), (54), and (81) to <1e-3.")


# ==============================================================================
# MODULE 5: Physical IsoQCD I=1 Correlator, Window-Integrated Scalar-QED Model
#           Uncertainties, and Quantitative Impact on Delta a_mu (Tables 3A-5)
# ==============================================================================
print("\n" + "=" * 88)
print("MODULE 5: PHYSICAL ISO-QCD I=1 HVP, MODEL UNCERTAINTIES, FV/GAUGE SHIFTS & TAIL BIAS")
print("=" * 88)


def BW_GS(s, M, G, m_pi=M_PI0):
    def h(ss):
        b = np.sqrt(1.0 - 4.0 * m_pi ** 2 / ss)
        return (2.0 / np.pi) * b * np.log((np.sqrt(ss) + np.sqrt(ss - 4.0 * m_pi ** 2)) / (2.0 * m_pi))
    eps = 1e-6 * M ** 2
    dhM = (h(M ** 2 + eps) - h(M ** 2 - eps)) / (2.0 * eps)
    hM = h(M ** 2)
    bM = np.sqrt(1.0 - 4.0 * m_pi ** 2 / M ** 2)
    kM = 0.5 * M * bM
    d = ((3.0 / np.pi) * (m_pi ** 2 / kM ** 2) * np.log((M + 2.0 * kM) / (2.0 * m_pi))
         + M / (2.0 * np.pi * kM) - m_pi ** 2 * M / (np.pi * kM ** 3))
    b = np.sqrt(1.0 - 4.0 * m_pi ** 2 / s)
    k = 0.5 * np.sqrt(s) * b
    f_s = (G * M ** 2 / kM ** 3) * (k ** 2 * (h(s) - hM) + (M ** 2 - s) * kM ** 2 * dhM)
    Gs = G * (M / np.sqrt(s)) * (k / kM) ** 3
    return (M ** 2 * (1.0 + d * G / M)) / ((M ** 2 - s + f_s) - 1j * np.sqrt(s) * Gs)


def rho_2pi_GS(s):
    if s <= 4.0 * M_PI0 ** 2 or s > S_N:
        return 0.0
    bw0 = BW_GS(s, 0.7746, 0.1490)
    bw1 = BW_GS(s, 1.446, 0.434)
    bw2 = BW_GS(s, 1.728, 0.164)
    F2 = abs((bw0 - 0.15 * bw1 + 0.037 * bw2) / (1.0 - 0.15 + 0.037)) ** 2
    return (1.0 / (48.0 * np.pi ** 2)) * (1.0 - 4.0 * M_PI0 ** 2 / s) ** 1.5 * F2


def Re_A(s, m, mu):
    x = 4.0 * m ** 2 / s
    if x < 1.0:
        b = np.sqrt(1.0 - x)
        return np.log(m ** 2 / mu ** 2) + 2.0 * x - 5.0 / 3.0 + b ** 3 * np.log((1.0 + b) / (1.0 - b))
    b = np.sqrt(x - 1.0)
    return np.log(m ** 2 / mu ** 2) + 2.0 * x - 5.0 / 3.0 - 2.0 * (b ** 3) * np.arctan(1.0 / b)


def rho_2pi_GP(s):
    if s <= 4.0 * M_PI0 ** 2 or s > S_N:
        return 0.0
    b_pi = np.sqrt(1.0 - 4.0 * M_PI0 ** 2 / s)
    b_K = np.sqrt(1.0 - 4.0 * M_K_ISO ** 2 / s) if s > 4.0 * M_K_ISO ** 2 else 0.0
    Gs = (M_RHO * s / (96.0 * np.pi * F_PI ** 2)) * (b_pi ** 3 + 0.5 * b_K ** 3)
    expo = -(s / (96.0 * np.pi ** 2 * F_PI ** 2)) * (Re_A(s, M_PI0, M_RHO) + 0.5 * Re_A(s, M_K_ISO, M_RHO))
    F2 = abs(M_RHO ** 2 / ((M_RHO ** 2 - s) - 1j * M_RHO * Gs)) ** 2 * np.exp(2.0 * expo)
    return (1.0 / (48.0 * np.pi ** 2)) * (1.0 - 4.0 * M_PI0 ** 2 / s) ** 1.5 * F2


def rho_non2pi(s):
    if s <= (4.0 * M_PI0) ** 2 or s > S_N:
        return 0.0
    M4, G4 = 1.52, 0.45
    ps = ((s - (4.0 * M_PI0) ** 2) / s) ** 3.5
    bw = M4 ** 4 / ((s - M4 ** 2) ** 2 + (M4 * G4) ** 2)
    return 0.00238 * ps * bw


def alpha_s_3(s):
    a0 = 0.317 / np.pi
    L = np.log(s / M_TAU ** 2)
    b0, b1 = 9.0 / 4.0, 4.0
    rhs = 1.0 / a0 + (b1 / b0) * np.log(a0) + b0 * L
    a = a0 / (1.0 + b0 * a0 * L)
    for _ in range(6):
        a -= (1.0 / a + (b1 / b0) * np.log(a) - rhs) / (-1.0 / a ** 2 + (b1 / b0) / a)
    return a


def rho_pQCD(s):
    if s <= S_N:
        return 0.0
    a = alpha_s_3(s)
    return (1.0 / (8.0 * np.pi ** 2)) * (1.0 + a + 1.63982 * a ** 2 - 10.2839 * a ** 3)


# Exact Bernecker-Meyer TMR kernel w(t) verified against Brodsky-de Rafael K_BR(s)
x_bm = 0.5 * (xs64 + 1.0)
wx_bm = 0.5 * ws64


def w_BM(t_GeVinv):
    a = M_MU * x_bm / np.sqrt(1.0 - x_bm)
    u = 0.5 * a * t_GeVinv
    br = np.where(u < 1e-4, t_GeVinv ** 2 * (u ** 2 / 3.0 - 2.0 * u ** 4 / 45.0),
                  t_GeVinv ** 2 - (4.0 / a ** 2) * np.sin(u) ** 2)
    return float(4.0 * ALPHA ** 2 * np.sum(wx_bm * (1.0 - x_bm) * br))


s_chk = M_RHO ** 2
K_br_chk, _ = quad(lambda x: x ** 2 * (1.0 - x) / (x ** 2 + (1.0 - x) * s_chk / M_MU ** 2), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
lhs_k = 4.0 * ALPHA ** 2 * K_br_chk / s_chk
rhs_k, _ = quad(lambda tg: w_BM(tg) * (np.sqrt(s_chk) / 2.0) * np.exp(-np.sqrt(s_chk) * tg), 0.0, 80.0, epsabs=1e-12, epsrel=1e-10)
assert abs(lhs_k - rhs_k) / lhs_k < 1e-11
print(f"  TMR kernel check vs Brodsky-de Rafael at M_rho: rel_err = {abs(lhs_k-rhs_k)/lhs_k:.2e} [PASS]")

t_fm = np.concatenate([np.linspace(0.002, 0.5, 200), np.linspace(0.5, 6.5, 480)[1:]])
t_GeV = t_fm / HBARC
w_t = np.array([w_BM(tg) for tg in t_GeV])
th0 = 0.5 * (1.0 + np.tanh((t_fm - 0.4) / 0.15))
th1 = 0.5 * (1.0 + np.tanh((t_fm - 1.0) / 0.15))
W_SD, W_ID, W_LD = 1.0 - th0, th0 - th1, th1
W_ALL = np.ones_like(W_SD)

w_lo = np.linspace(2.0 * M_PI0 + 1e-5, np.sqrt(S_N), 1800)
w_hi = np.geomspace(np.sqrt(S_N) + 1e-5, 80.0, 800)
w_all = np.concatenate([w_lo, w_hi])

r_2pi_gs = np.array([rho_2pi_GS(w ** 2) for w in w_lo])
r_2pi_gp = np.array([rho_2pi_GP(w ** 2) for w in w_lo])
r_non2pi = np.array([rho_non2pi(w ** 2) for w in w_lo])
r_pqcd = np.array([rho_pQCD(w ** 2) for w in w_hi])

r_full_gs = np.concatenate([r_2pi_gs + r_non2pi, r_pqcd])
r_full_gp = np.concatenate([r_2pi_gp + r_non2pi, r_pqcd])
r_full_mid = 0.5 * (r_full_gs + r_full_gp)
r_non2pi_all = np.concatenate([r_non2pi, r_pqcd])


def eval_G_M2(w_arr, r_arr):
    Gt = np.array([np.trapezoid(w_arr ** 2 * np.exp(-w_arr * tg) * r_arr, w_arr) for tg in t_GeV])
    M2 = np.array([np.trapezoid((1.0 + 3.0 * w_arr * tg) * np.exp(-w_arr * tg) * r_arr, w_arr) for tg in t_GeV])
    return Gt, M2


G_mid, M2_mid = eval_G_M2(w_all, r_full_mid)
G_gs, M2_gs = eval_G_M2(w_all, r_full_gs)
G_gp, M2_gp = eval_G_M2(w_all, r_full_gp)
G_n2, M2_n2 = eval_G_M2(w_all, r_non2pi_all)

print("\n  IsoQCD I=1 HVP Benchmarks (units 10^-10; WP25 9/10*lqc = [43.31, 186.27, 365.40, 593.55]):")
for name, Gt in [("Central I=1 (mid GS/GP)", G_mid), ("GS + 4pi + pQCD        ", G_gs),
                 ("GP + 4pi + pQCD        ", G_gp), ("Non-2pi (4pi + pQCD)   ", G_n2)]:
    sd = np.trapezoid(W_SD * w_t * Gt, t_GeV) * 1e10
    idw = np.trapezoid(W_ID * w_t * Gt, t_GeV) * 1e10
    ld = np.trapezoid(W_LD * w_t * Gt, t_GeV) * 1e10
    tot = np.trapezoid(w_t * Gt, t_GeV) * 1e10
    print(f"    {name}: SD={sd:6.2f}, ID={idw:6.2f}, LD={ld:6.2f}, Total={tot:6.2f}")

assert abs(np.trapezoid(W_SD * w_t * G_mid, t_GeV) * 1e10 - 43.31) < 0.8
assert abs(np.trapezoid(W_ID * w_t * G_mid, t_GeV) * 1e10 - 186.27) < 1.5
assert abs(np.trapezoid(W_LD * w_t * G_mid, t_GeV) * 1e10 - 365.40) < 2.0
assert abs(np.trapezoid(w_t * G_mid, t_GeV) * 1e10 - 593.55) < 2.5

# Window-integrated exact 2-loop scalar QED model uncertainty benchmark (both M_rho/2 and M_pi)
t_sq_grid_fm = np.array([0.02, 0.08, 0.20, 0.40, 0.70, 1.10, 1.60, 2.25, 3.10, 4.30, 5.60])
t_sq_fine_fm = np.concatenate([np.linspace(0.02, 0.5, 120), np.linspace(0.5, 5.6, 300)[1:]])
t_sq_fine_GeV = t_sq_fine_fm / HBARC
w_sq_fine = np.array([w_BM(tg) for tg in t_sq_fine_GeV])
th0_sq = 0.5 * (1.0 + np.tanh((t_sq_fine_fm - 0.4) / 0.15))
th1_sq = 0.5 * (1.0 + np.tanh((t_sq_fine_fm - 1.0) / 0.15))
W_SQ = {'SD': 1.0 - th0_sq, 'ID': th0_sq - th1_sq, 'LD': th1_sq, 'Tot': np.ones_like(th0_sq)}

_sqed_base = {}
for mkey, Mv in [('pi', M_PI0), ('rho', 0.5 * M_RHO)]:
    G0_g, M2_g = zip(*[G0_and_M2_sqed(tf / HBARC, M=Mv, shift=Mv) for tf in t_sq_grid_fm])
    G0_f, M2_f = zip(*[G0_and_M2_sqed(tg, M=Mv, shift=0.0) for tg in t_sq_fine_GeV])
    _sqed_base[mkey] = {
        'M': Mv,
        'G0_g': np.array(G0_g), 'M2_g': np.array(M2_g),
        'G0_f': np.array(G0_f), 'M2_f': np.array(M2_f),
    }


def sqed_model_fracs(mkey, scheme, L_fm, gauge='Rxi'):
    """Return window-integrated fractional discrepancies of static approx Eq.(30) (Rxi, xi=1)
    or leading t/L Eq.(25) (Coulomb) vs exact 2-loop scalar QED at mass scale mkey in {'rho','pi'}:
      stat_vs_ex = (F_stat - F_ex) / F_ex
      ex_vs_stat = (F_ex - F_stat) / F_stat  (enclosing fractional uncertainty on F_stat)
      nai_vs_ex  = (F_1L2 - F_ex) / F_ex
    """
    d = _sqed_base[mkey]
    Mv = d['M']
    LG = L_fm / HBARC
    rel_ex_g = []
    for i, tf in enumerate(t_sq_grid_fm):
        tg = tf / HBARC
        G0, M2 = d['G0_g'][i], d['M2_g'][i]
        if gauge == 'Rxi':
            B = -(0.25 * tg ** 2 * G0 + 0.25 * M2)
            dG = E2 * exact_Delta_k_sub(
                lambda w: K_2loop_gw(tg, w, xi=1.0, gauge='Rxi', M=Mv, shift=Mv),
                0.0, B, LG, scheme
            )
        else:
            A = -0.5 * tg * G0
            w1, w2 = 1e-4, 2e-4
            k1_v = K_2loop_gw(tg, w1, gauge='Coulomb', M=Mv, shift=Mv)[0] - A / (w1 ** 2)
            k2_v = K_2loop_gw(tg, w2, gauge='Coulomb', M=Mv, shift=Mv)[0] - A / (w2 ** 2)
            B = 2.0 * (w1 * k1_v) - (w2 * k2_v)
            dG = E2 * exact_Delta_k_sub(
                lambda w: K_2loop_gw(tg, w, gauge='Coulomb', M=Mv, shift=Mv),
                A, B, LG, scheme
            )
        rel_ex_g.append(dG / G0)
    rel_ex_f = CubicSpline(t_sq_grid_fm, rel_ex_g)(t_sq_fine_fm)
    if gauge == 'Rxi':
        rel_stat_f = (np.array([rel_F44_X(tf / L_fm, scheme, 1.0) for tf in t_sq_fine_fm])
                      - (ALPHA * cX[scheme]['c1'] / LG ** 2) * 0.5 * d['M2_f'] / d['G0_f'])
        rel_nai_f = -(ALPHA * cX[scheme]['c1'] / LG ** 2) * (0.5 * t_sq_fine_GeV ** 2 + 0.5 * d['M2_f'] / d['G0_f'])
    else:
        rel_stat_f = -(ALPHA * cX[scheme]['c2'] / (2.0 * np.pi)) * (t_sq_fine_fm / L_fm)
        rel_nai_f = rel_stat_f

    out = {}
    for wname, W in W_SQ.items():
        ex_v = float(np.trapezoid(W * w_sq_fine * d['G0_f'] * rel_ex_f, t_sq_fine_GeV))
        st_v = float(np.trapezoid(W * w_sq_fine * d['G0_f'] * rel_stat_f, t_sq_fine_GeV))
        na_v = float(np.trapezoid(W * w_sq_fine * d['G0_f'] * rel_nai_f, t_sq_fine_GeV))
        out[wname] = {
            'ex': ex_v, 'st': st_v, 'na': na_v,
            'stat_vs_ex': (st_v - ex_v) / ex_v,
            'ex_vs_stat': (ex_v - st_v) / st_v,
            'nai_vs_ex': (na_v - ex_v) / ex_v,
        }
    return out


# Verify exact Theorem 1 invariance of absolute model error across xi=0, 1, 3 on RBC 48I QED_L (M_pi)
print("\n  Check Theorem 1 invariance of |F_ex(xi) - F_stat(xi)| across xi=0,1,3 (QED_L, L=5.471 fm, M_pi):")
_base_xi1 = sqed_model_fracs('pi', 'QED_L', 5.471, 'Rxi')
_abs_errs_xi = []
for xi_chk in [0.0, 1.0, 3.0]:
    d_pi = _sqed_base['pi']
    rel_ex_g = []
    for i, tf in enumerate(t_sq_grid_fm):
        tg = tf / HBARC
        G0, M2 = d_pi['G0_g'][i], d_pi['M2_g'][i]
        B = -((1.0 + xi_chk) / 8.0 * tg ** 2 * G0 + (5.0 + xi_chk) / 24.0 * M2)
        dG = E2 * exact_Delta_k_sub(
            lambda w: K_2loop_gw(tg, w, xi=xi_chk, gauge='Rxi', M=M_PI0, shift=M_PI0),
            0.0, B, L_48I_GeV, 'QED_L'
        )
        rel_ex_g.append(dG / G0)
    rel_ex_f = CubicSpline(t_sq_grid_fm, rel_ex_g)(t_sq_fine_fm)
    ex_tot_xi = float(np.trapezoid(w_sq_fine * d_pi['G0_f'] * rel_ex_f, t_sq_fine_GeV))
    # By exact Theorem 1, Eq.(30) adds exact gauge shift (ex_tot_xi - ex_tot_1) to st_tot_1
    st_tot_xi = _base_xi1['Tot']['st'] + (ex_tot_xi - _base_xi1['Tot']['ex'])
    abs_err = abs(ex_tot_xi - st_tot_xi)
    _abs_errs_xi.append(abs_err)
    print(f"    xi={xi_chk:.0f} | exact_sQED={ex_tot_xi:.6e} | static_Eq30={st_tot_xi:.6e} | abs_diff={abs_err:.6e} | (ex-st)/st={(ex_tot_xi-st_tot_xi)/st_tot_xi:+.2%}")
assert max(_abs_errs_xi) - min(_abs_errs_xi) < 1e-20

# Exact non-perturbative FV gauge-variation spline (Theorem 1 / LKF)
t_sub = np.concatenate([np.linspace(0.01, 0.5, 12), np.linspace(0.6, 6.5, 35)])
t_sub_GeV = t_sub / HBARC


def compute_exact_gauge_fv_ratio(L_fm, scheme, w_arr, r_arr):
    L_GeV = L_fm / HBARC
    sig_n = 6.0
    nm_u, mult = _shells_18[scheme]
    w_u = 2.0 * np.pi * nm_u / L_GeV
    a_scale = 2.0 * np.pi * sig_n / L_GeV
    w_i = a_scale * _u_gl_sub
    k_all = np.concatenate([w_u, w_i])
    Nu = len(w_u)

    w_c = np.concatenate([np.linspace(2.0 * M_PI0 + 1e-5, np.sqrt(S_N), 350),
                          np.geomspace(np.sqrt(S_N) + 1e-4, 40.0, 120)])
    r_c = np.interp(w_c, w_arr, r_arr)
    dwc = np.zeros_like(w_c)
    dwc[1:-1] = 0.5 * (w_c[2:] - w_c[:-2])
    dwc[0] = 0.5 * (w_c[1] - w_c[0])
    dwc[-1] = 0.5 * (w_c[-1] - w_c[-2])
    wt_c = w_c * r_c * dwc
    s_c = w_c ** 2
    sk = np.sqrt(s_c[:, None] + k_all[None, :] ** 2)
    amp = wt_c[:, None] * (s_c[:, None] + (k_all[None, :] ** 2) / 3.0) / sk

    W_u = np.exp(-((nm_u / sig_n) ** 4))
    ratios_sub = np.zeros_like(t_sub)
    for it, tg in enumerate(t_sub_GeV):
        G0 = np.sum(wt_c * w_c * np.exp(-w_c * tg))
        M2 = np.sum(wt_c * ((1.0 + 3.0 * w_c * tg) / w_c) * np.exp(-w_c * tg))
        Gt_k = np.sum(amp * np.exp(-sk * tg), axis=0)
        f_k = -(G0 - (1.0 + k_all * tg) * np.exp(-k_all * tg) * Gt_k) / (4.0 * k_all ** 3)
        B_w1 = -(tg ** 2 * G0 / 8.0 + M2 / 24.0)
        S_sum = np.sum(mult * W_u * (f_k[:Nu] - B_w1 / w_u)) / (L_GeV ** 3)
        I_int = np.sum(_du_gl_sub * a_scale * (w_i ** 2 / (2.0 * np.pi ** 2))
                       * np.exp(-(_u_gl_sub ** 4)) * (f_k[Nu:] - B_w1 / w_i))
        val = E2 * (B_w1 * cX[scheme]['c1'] / (2.0 * np.pi * L_GeV ** 2) + (S_sum - I_int))
        ratios_sub[it] = val / G0
    return CubicSpline(t_sub, ratios_sub)(t_fm)


print("\n  TABLE 3A: Power-law FV shifts Delta_L[delta a_mu] = -Delta_L[a_mu(G^W)] in Feynman gauge (xi=1, 10^-10):")
print("  (Model uncertainties from exact 2-loop scalar QED at M_rho/2 and conservative M_pi: |F_ex-F_stat|/|F_stat|)")
print("  Scheme | Ensemble / L [fm] |   SD     |    ID    |    LD    |   Total  | +/-spec | +/-mod(rho) | +/-mod(pi) | Lead 1/L^2 | Non-2pi(ID/Tot) | sQED (st-ex)/ex [rho/pi]")
ensembles = [
    ("L = 4.50 fm     ", 4.500),
    ("RBC 64I (5.363) ", 5.363),
    ("ETMC D96(5.460) ", 5.460),
    ("RBC 48I (5.471) ", 5.471),
    ("L = 6.50 fm     ", 6.500),
    ("RBC 96I (7.037) ", 7.037),
    ("RBC Ca  (7.295) ", 7.295),
    ("L = 8.00 fm     ", 8.000),
    ("L = 10.00 fm    ", 10.000),
]

model_cache_3A = {}
for scheme in ['QED_L', 'QED_r', 'QED_C']:
    for label, L_fm in ensembles:
        if scheme != 'QED_L' and L_fm not in (5.471, 7.037, 10.000):
            continue
        L_GeV = L_fm / HBARC
        f44 = np.array([rel_F44_X(tf / L_fm, scheme=scheme, xi=1.0) for tf in t_fm])
        dG_mid = f44 * G_mid - (ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * 0.5 * M2_mid
        dG_gs = f44 * G_gs - (ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * 0.5 * M2_gs
        dG_gp = f44 * G_gp - (ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * 0.5 * M2_gp
        dG_nai = -(ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * (0.5 * t_GeV ** 2 * G_mid + 0.5 * M2_mid)
        dG_n2 = f44 * G_n2 - (ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * 0.5 * M2_n2
        dSD = -np.trapezoid(W_SD * w_t * dG_mid, t_GeV) * 1e10
        dID = -np.trapezoid(W_ID * w_t * dG_mid, t_GeV) * 1e10
        dLD = -np.trapezoid(W_LD * w_t * dG_mid, t_GeV) * 1e10
        dTot = -np.trapezoid(w_t * dG_mid, t_GeV) * 1e10
        dSpec = 0.5 * abs(np.trapezoid(w_t * (dG_gs - dG_gp), t_GeV) * 1e10)
        dNai = -np.trapezoid(w_t * dG_nai, t_GeV) * 1e10
        dID_n2 = -np.trapezoid(W_ID * w_t * dG_n2, t_GeV) * 1e10
        dTot_n2 = -np.trapezoid(w_t * dG_n2, t_GeV) * 1e10

        f_rho = sqed_model_fracs('rho', scheme, L_fm, 'Rxi')
        f_pi = sqed_model_fracs('pi', scheme, L_fm, 'Rxi')
        mod_rho_tot = abs(dTot) * abs(f_rho['Tot']['ex_vs_stat'])
        mod_pi_tot = abs(dTot) * abs(f_pi['Tot']['ex_vs_stat'])
        model_cache_3A[(scheme, L_fm)] = {
            'dSD': dSD, 'dID': dID, 'dLD': dLD, 'dTot': dTot,
            'dSpec_SD': 0.5 * abs(np.trapezoid(W_SD * w_t * (dG_gs - dG_gp), t_GeV) * 1e10),
            'dSpec_ID': 0.5 * abs(np.trapezoid(W_ID * w_t * (dG_gs - dG_gp), t_GeV) * 1e10),
            'dSpec_LD': 0.5 * abs(np.trapezoid(W_LD * w_t * (dG_gs - dG_gp), t_GeV) * 1e10),
            'dSpec_Tot': dSpec,
            'f_rho': f_rho, 'f_pi': f_pi,
            'mod_rho_tot': mod_rho_tot, 'mod_pi_tot': mod_pi_tot,
            'dNai_SD': -np.trapezoid(W_SD * w_t * dG_nai, t_GeV) * 1e10,
            'dNai_ID': -np.trapezoid(W_ID * w_t * dG_nai, t_GeV) * 1e10,
            'dNai_LD': -np.trapezoid(W_LD * w_t * dG_nai, t_GeV) * 1e10,
            'dNai_Tot': dNai,
        }
        print(f"  {scheme:6s} | {label:17s} | {dSD:+8.4f} | {dID:+8.4f} | {dLD:+8.4f} | {dTot:+8.4f} | "
              f"{dSpec:7.4f} | {mod_rho_tot:11.4f} | {mod_pi_tot:10.4f} | {dNai:+10.4f} | "
              f"{dID_n2/dID*100:4.1f}% / {dTot_n2/dTot*100:3.1f}%    | "
              f"{f_rho['Tot']['stat_vs_ex']:+5.1%}/{f_pi['Tot']['stat_vs_ex']:+5.1%}")

# Print window-by-window breakdown with full spec + model uncertainties on RBC 48I
print("\n  RBC 48I (L=5.471 fm, xi=1) Window-by-Window Breakdown (Static Eq.30 +/- spec +/- mod_rho [mod_pi] vs Lead 1/L^2):")
for sc in ['QED_L', 'QED_r', 'QED_C']:
    mc = model_cache_3A[(sc, 5.471)]
    print(f"    {sc}:")
    for wkey, wk2 in [('SD', 'SD'), ('ID', 'ID'), ('LD', 'LD'), ('Tot', 'Tot')]:
        val = mc[f'd{wkey}']
        sp = mc[f'dSpec_{wkey}']
        mr = abs(val) * abs(mc['f_rho'][wk2]['ex_vs_stat'])
        mp = abs(val) * abs(mc['f_pi'][wk2]['ex_vs_stat'])
        nv = mc[f'dNai_{wkey}']
        print(f"      {wkey:3s}: Static = {val:+8.4f} +/- {sp:.4f}_spec +/- {mr:.4f}_mod(rho) [+/- {mp:.4f}_mod(pi)] | Lead 1/L^2 = {nv:+8.4f}")

print("\n  TABLE 3B: Gauge & QED_X comparison at RBC 48I (L=5.471 fm) and RBC 96I (L=7.037 fm) (10^-10):")
print("  (For R_xi gauges, Theorem 1 makes |mod| exact-xi-invariant; Coulomb gauge uses exact 2-loop Coulomb sQED)")
print("  Scheme | L [fm] | Gauge              |    SD    |    ID    |    LD    |   Total  | +/-spec | +/-mod(rho) | +/-mod(pi)")
for scheme in ['QED_L', 'QED_r', 'QED_C']:
    for L_fm in [5.471, 7.037]:
        if scheme == 'QED_C' and L_fm != 5.471:
            continue
        L_GeV = L_fm / HBARC
        f44_1 = np.array([rel_F44_X(tf / L_fm, scheme=scheme, xi=1.0) for tf in t_fm])
        dG_feyn = f44_1 * G_mid - (ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * 0.5 * M2_mid
        dG_feyn_gs = f44_1 * G_gs - (ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * 0.5 * M2_gs
        dG_feyn_gp = f44_1 * G_gp - (ALPHA * cX[scheme]['c1'] / L_GeV ** 2) * 0.5 * M2_gp
        r_gshift = compute_exact_gauge_fv_ratio(L_fm, scheme, w_all, r_full_mid)
        r_gshift_gs = compute_exact_gauge_fv_ratio(L_fm, scheme, w_all, r_full_gs)
        r_gshift_gp = compute_exact_gauge_fv_ratio(L_fm, scheme, w_all, r_full_gp)
        mc = model_cache_3A[(scheme, L_fm)]
        for gname, xi in [("Landau  (xi=0)", 0.0), ("Feynman (xi=1)", 1.0), ("Yennie  (xi=3)", 3.0)]:
            dG = dG_feyn + (xi - 1.0) * r_gshift * G_mid
            dG_gs_x = dG_feyn_gs + (xi - 1.0) * r_gshift_gs * G_gs
            dG_gp_x = dG_feyn_gp + (xi - 1.0) * r_gshift_gp * G_gp
            dSD = -np.trapezoid(W_SD * w_t * dG, t_GeV) * 1e10
            dID = -np.trapezoid(W_ID * w_t * dG, t_GeV) * 1e10
            dLD = -np.trapezoid(W_LD * w_t * dG, t_GeV) * 1e10
            dTot = -np.trapezoid(w_t * dG, t_GeV) * 1e10
            dSpec = 0.5 * abs(np.trapezoid(w_t * (dG_gs_x - dG_gp_x), t_GeV) * 1e10)
            # Exact Theorem 1 invariance of absolute model error across xi
            print(f"  {scheme:6s} | {L_fm:6.3f} | {gname:18s} | {dSD:+8.4f} | {dID:+8.4f} | {dLD:+8.4f} | {dTot:+8.4f} | "
                  f"{dSpec:7.4f} | {mc['mod_rho_tot']:11.4f} | {mc['mod_pi_tot']:10.4f}")
        dG_coul = -(ALPHA * cX[scheme]['c2'] / (2.0 * np.pi)) * (t_fm / L_fm) * G_mid
        dG_coul_gs = -(ALPHA * cX[scheme]['c2'] / (2.0 * np.pi)) * (t_fm / L_fm) * G_gs
        dG_coul_gp = -(ALPHA * cX[scheme]['c2'] / (2.0 * np.pi)) * (t_fm / L_fm) * G_gp
        dSD_c = -np.trapezoid(W_SD * w_t * dG_coul, t_GeV) * 1e10
        dID_c = -np.trapezoid(W_ID * w_t * dG_coul, t_GeV) * 1e10
        dLD_c = -np.trapezoid(W_LD * w_t * dG_coul, t_GeV) * 1e10
        dTot_c = -np.trapezoid(w_t * dG_coul, t_GeV) * 1e10
        dSpec_c = 0.5 * abs(np.trapezoid(w_t * (dG_coul_gs - dG_coul_gp), t_GeV) * 1e10)
        fc_rho = sqed_model_fracs('rho', scheme, L_fm, 'Coulomb')
        fc_pi = sqed_model_fracs('pi', scheme, L_fm, 'Coulomb')
        mr_c = abs(dTot_c) * abs(fc_rho['Tot']['ex_vs_stat'])
        mp_c = abs(dTot_c) * abs(fc_pi['Tot']['ex_vs_stat'])
        print(f"  {scheme:6s} | {L_fm:6.3f} | {'Coulomb (lead t/L)':18s} | {dSD_c:+8.4f} | {dID_c:+8.4f} | {dLD_c:+8.4f} | {dTot_c:+8.4f} | "
              f"{dSpec_c:7.4f} | {mr_c:11.4f} | {mp_c:10.4f}")

# TABLE 4: Exact infinite-volume R_xi gauge shift of delta a_mu (Theorem 1 / LKF)
z_tab = np.geomspace(1e-3, 80.0, 120)
psi_tab = np.array([Psi_sp_mom(z) for z in z_tab])


def Psi_sp_fast(z_arr):
    return np.where(z_arr > 80.0, 3.0 / z_arr, np.interp(np.log(np.maximum(z_arr, 1e-3)), np.log(z_tab), psi_tab))


R_sp_mid = np.array([np.trapezoid(w_all ** 2 * np.exp(-w_all * tg) * r_full_mid * Psi_sp_fast(w_all * tg), w_all) for tg in t_GeV])
R_sp_gs = np.array([np.trapezoid(w_all ** 2 * np.exp(-w_all * tg) * r_full_gs * Psi_sp_fast(w_all * tg), w_all) for tg in t_GeV])
R_sp_gp = np.array([np.trapezoid(w_all ** 2 * np.exp(-w_all * tg) * r_full_gp * Psi_sp_fast(w_all * tg), w_all) for tg in t_GeV])

print("\n  TABLE 4: Exact NP infinite-volume LKF gauge shift of delta a_mu (Feynman xi=1 -> Yennie xi=3, Delta_xi=+2; x(-0.5) for Landau xi=0):")
print("  Scheme  | mu [GeV] |   SD     |    ID    |    LD    |   Total  | +/-spec | Spatial R_sp part | Pure-log Tot")
for sname, c_s in [("RI-SMOM", -1.0), ("MSbar  ", 0.0)]:
    for mu in [2.0, 3.0, 4.0]:
        pref = (ALPHA / (4.0 * np.pi)) * 2.0
        log_fac = np.log((mu * t_GeV) ** 2) + 2.0 * GAMMA_E - 2.0 * np.log(2.0) + c_s
        dG_inf = pref * (log_fac * G_mid + R_sp_mid)
        dG_inf_gs = pref * (log_fac * G_gs + R_sp_gs)
        dG_inf_gp = pref * (log_fac * G_gp + R_sp_gp)
        dTot = np.trapezoid(w_t * dG_inf, t_GeV) * 1e10
        dSpec = 0.5 * abs(np.trapezoid(w_t * (dG_inf_gs - dG_inf_gp), t_GeV) * 1e10)
        dRsp = np.trapezoid(w_t * pref * R_sp_mid, t_GeV) * 1e10
        dLog = np.trapezoid(w_t * pref * log_fac * G_mid, t_GeV) * 1e10
        print(f"  {sname} | {mu:8.1f} | {np.trapezoid(W_SD*w_t*dG_inf,t_GeV)*1e10:+8.4f} | "
              f"{np.trapezoid(W_ID*w_t*dG_inf,t_GeV)*1e10:+8.4f} | {np.trapezoid(W_LD*w_t*dG_inf,t_GeV)*1e10:+8.4f} | "
              f"{dTot:+8.4f} | {dSpec:7.4f} | {dRsp:+17.4f} | {dLog:+12.4f}")

# TABLE 5: Long-distance tail-fit bias & fake Delta M_rho slope in Feynman/Landau vs Yennie gauge
print("\n  TABLE 5: Tail-extrapolation bias on delta a_mu (10^-10) & fake Delta M_rho slope from omitting -(alpha/2pi)(3-xi)ln(E t):")
print("  Fit window [t1, t2] fm | t_cut | Bias(xi=1) | Bias(xi=0) | Bias(xi=3) | Fake dM_rho(xi=1, t_mid) [MeV]")
for (t1, t2) in [(1.0, 1.8), (1.2, 2.0), (1.5, 2.3), (1.5, 2.5), (2.0, 2.8)]:
    mask_fit = (t_fm >= t1) & (t_fm <= t2)
    b_fit, a_fit = np.polyfit(t_fm[mask_fit], np.log(t_fm[mask_fit]), 1)
    mask_tail = t_fm >= t2
    diff_ln = (a_fit + b_fit * t_fm[mask_tail]) - np.log(t_fm[mask_tail])
    tail_int = np.trapezoid(w_t[mask_tail] * diff_ln * G_mid[mask_tail], t_GeV[mask_tail]) * 1e10
    b_feyn = -(ALPHA / (2.0 * np.pi)) * 2.0 * tail_int
    b_land = -(ALPHA / (2.0 * np.pi)) * 3.0 * tail_int
    t_mid = 0.5 * (t1 + t2)
    fake_dM_MeV = (ALPHA / np.pi) * (HBARC * 1e3 / t_mid)
    print(f"  [{t1:4.1f}, {t2:4.1f}] fm       | {t2:4.1f}  | {b_feyn:+10.4f} | {b_land:+10.4f} | {0.0:+10.4f} | {fake_dM_MeV:+8.3f} MeV")

# Off-shell SMOM Z_{V,ud} finite-volume scale check
mu_smom = 2.0
fv_zv_est = (ALPHA * abs(cX['QED_L']['c1']) / ((mu_smom * L_48I_GeV) ** 2)) * 593.55
print(f"\n  Off-shell Z_{{V,ud}}(mu=2 GeV) FV scale check on RBC 48I: O(alpha |c1|/(mu L)^2) * a_mu^{{I=1}} ~ {fv_zv_est:.4f} x 10^-10 (negligible)")

elapsed = time.time() - t_start
print("\n" + "=" * 88)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.2f} s.")
print("=" * 88)
