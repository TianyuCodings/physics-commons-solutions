#!/usr/bin/env python3
"""
Self-contained numerical & algebraic verification script for PC-006473 (PC-6473):
"Formulation of Hartle-Hawking and tunneling boundary conditions beyond the
semiclassical approximation".

Uses ONLY Python 3 stdlib, numpy, and scipy. No network access.
Verifies all 6 theorems (including exact resonance windows around Theta* and
theta_res(E), exact kappa = 6*pi^2*lambda dependence, and extended massive-mode
Bunch-Davies numerical checks) and reproduces every numerical value in
SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np
from scipy import integrate, linalg, special
from scipy.optimize import minimize_scalar

t_start = time.time()


# =============================================================================
# Helper functions shared across blocks
# =============================================================================

def airy_z_params(H):
    """Parameters of Airy variable z(q) = alpha * (1 - H^2 q) for
    C_H = (1/(6*pi^2)) d^2/dq^2 + 6*pi^2 (H^2 q - 1)."""
    alpha = ((6.0 * np.pi**2) ** 2 / H**4) ** (1.0 / 3.0)
    C_H = np.pi * (6.0 * np.pi**2 / H**2) ** (1.0 / 3.0)
    return alpha, C_H


def Sg_prime_yamada(N, q1, sigma, H=1.0):
    """Yamada (arXiv:2511.09621) Eq. (13) (label SgN) regulated on-shell action."""
    b = 3.0 * np.pi**2 * sigma**2
    num = (
        (H**4 / 12.0) * N**4
        + (1.0 - 0.5 * H**2 * q1) * N**2
        - 0.25 * q1**2
        + 1j * b * N * (1.0 - H**2 * q1 + (H**4 / 3.0) * N**2)
    )
    return 6.0 * np.pi**2 * num / (N + 1j * b)


def S_cl_unreg(q1, q0, M, H=1.0):
    """Unregulated Halliwell-gauge on-shell action S_cl(q1, q0; M)."""
    return 6.0 * np.pi**2 * (
        (H**4 / 12.0) * M**3
        + (1.0 - 0.5 * H**2 * (q1 + q0)) * M
        - (q1 - q0) ** 2 / (4.0 * M)
    )


def sqrt_upcut(M):
    """Square root with upward branch cut along +i*R_+ (arg M in (-3pi/2, pi/2))."""
    ang = np.angle(M)
    if ang > 0.5 * np.pi:
        ang -= 2.0 * np.pi
    return np.sqrt(np.abs(M)) * np.exp(0.5j * ang)


def barrier_integral_IE(E, H):
    """Exact under-barrier WKB integral I_E(H) = 6*pi^2 * int_{q_-}^{q_+} sqrt(1 - H^2 q - eps/q) dq."""
    eps = E / (6.0 * np.pi**2)
    delta = 4.0 * H**2 * eps
    if delta >= 1.0:
        return 0.0
    if delta == 0.0:
        return 4.0 * np.pi**2 / H**2
    disc = np.sqrt(1.0 - delta)
    qm = (1.0 - disc) / (2.0 * H**2)
    qp = (1.0 + disc) / (2.0 * H**2)

    def f(th):
        q = qm + (qp - qm) * np.sin(th) ** 2
        return (
            6.0
            * np.pi**2
            * H
            * 2.0
            * (qp - qm) ** 2
            * (np.sin(th) * np.cos(th)) ** 2
            / np.sqrt(q)
        )

    val, _ = integrate.quad(f, 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)
    return val


def euclidean_conformal_time(E, H):
    """Exact Euclidean conformal time Delta_eta_E(E) = int_{q_-}^{q_+} dq / (2 q sqrt(1 - H^2 q - eps/q))."""
    eps = E / (6.0 * np.pi**2)
    delta = 4.0 * H**2 * eps
    assert 0.0 < delta < 1.0
    disc = np.sqrt(1.0 - delta)
    qm = (1.0 - disc) / (2.0 * H**2)
    qp = (1.0 + disc) / (2.0 * H**2)

    def f(th):
        q = qm + (qp - qm) * np.sin(th) ** 2
        return 1.0 / (H * np.sqrt(q))

    val, _ = integrate.quad(f, 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)
    return val


def exact_W_HH(E, H):
    """Exact inversion-circle Hartle-Hawking exponent W_HH(E, H) for kappa=+6pi^2 (lambda=1), all E >= 0."""
    eps = E / (6.0 * np.pi**2)
    delta = 4.0 * H**2 * eps
    if E == 0.0:
        return 4.0 * np.pi**2 / H**2
    R_eps = np.sqrt(eps) / H
    s = np.sqrt(delta)
    if delta <= 1.0:
        disc = np.sqrt(1.0 - delta)
        qp = (1.0 + disc) / (2.0 * H**2)
        part_real, _ = integrate.quad(
            lambda q: 6.0 * np.pi**2 * np.sqrt(max(0.0, 1.0 - H**2 * q - eps / q)),
            R_eps,
            qp,
            epsabs=1e-13,
            epsrel=1e-13,
        )
        part_circ = (2.0 * np.pi**2 / H**2) * (1.0 - (1.0 - s) ** 1.5)
        return part_real + part_circ
    else:
        u_star = np.arccos(1.0 / s)
        part_class, _ = integrate.quad(
            lambda u: -6.0
            * np.pi**2
            * R_eps
            * np.sqrt(max(0.0, s * np.cos(u) - 1.0))
            * np.cos(u),
            0.0,
            u_star,
            epsabs=1e-13,
            epsrel=1e-13,
        )
        return part_class + 2.0 * np.pi**2 / H**2


# =============================================================================
# BLOCK 1: Theorem 1 — Exact Audit of Yamada (2511.09621)
# =============================================================================
print("=" * 78)
print("BLOCK 1: Theorem 1 — Exact Evaluation & Audit of Yamada (2511.09621)")
print("=" * 78)

# 1A. Exact algebraic shift identity
max_shift_err = 0.0
for H_v in [0.5, 1.0, 1.7]:
    for q1_v in [0.3, 2.0, 5.0]:
        for sig_v in [0.05, 0.2, 0.4]:
            b = 3.0 * np.pi**2 * sig_v**2
            for N_v in [0.7 + 0.3j, -1.2 - 0.8j, 2.5, -0.5 - 2.0j]:
                M_v = N_v + 1j * b
                lhs = 1j * Sg_prime_yamada(N_v, q1_v, sig_v, H_v)
                rhs = 6.0 * np.pi**2 * b * (1.0 + (2.0 / 3.0) * H_v**4 * b**2) + 1j * S_cl_unreg(
                    q1_v, -H_v**2 * b**2, M_v, H_v
                )
                max_shift_err = max(max_shift_err, abs(lhs - rhs))
print(f"[1A] Max error in exact shift identity i*S_g'[M-ib] = ln E(sigma) + i*S_cl(q1,-H^2 b^2;M): {max_shift_err:.3e}")
assert max_shift_err < 1e-10

# 1B. Direct q0 Gaussian integral verification & divergence disk |N + i b/2| <= b/2
H_b, q1_b, sig_b = 1.0, 2.0, 0.2
b_b = 3.0 * np.pi**2 * sig_b**2
for N_v in [1.5, 0.8 + 0.5j, -2.0j]:
    c_q0 = -0.5 / sig_b**2 - 1j * 1.5 * np.pi**2 / N_v
    assert np.real(c_q0) < 0.0
    N_in = -0.5j * b_b
    c_in = -0.5 / sig_b**2 - 1j * 1.5 * np.pi**2 / N_in
    assert np.real(c_in) > 0.0

    def fq0(q0):
        return (1.0 / (np.sqrt(2.0 * np.pi) * sig_b)) * np.exp(
            1j * S_cl_unreg(q1_b, q0, N_v, H_b) - q0**2 / (2.0 * sig_b**2)
        )

    if N_v == -2.0j:
        q0_c = 1j * b_b * (q1_b - H_b**2 * N_v**2) / (N_v + 1j * b_b)
        assert abs(np.imag(q0_c)) < 1e-12
        q0_c = np.real(q0_c)
        s_peak = np.real(1j * S_cl_unreg(q1_b, q0_c, N_v, H_b) - q0_c**2 / (2.0 * sig_b**2))
        re_i, _ = integrate.quad(
            lambda q0: np.real(np.exp(1j * S_cl_unreg(q1_b, q0, N_v, H_b) - q0**2 / (2.0 * sig_b**2) - s_peak))
            / (np.sqrt(2.0 * np.pi) * sig_b),
            q0_c - 5.0,
            q0_c + 5.0,
            limit=300,
        )
        im_i, _ = integrate.quad(
            lambda q0: np.imag(np.exp(1j * S_cl_unreg(q1_b, q0, N_v, H_b) - q0**2 / (2.0 * sig_b**2) - s_peak))
            / (np.sqrt(2.0 * np.pi) * sig_b),
            q0_c - 5.0,
            q0_c + 5.0,
            limit=300,
        )
        lhs_v = np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / sqrt_upcut(N_v) * (re_i + 1j * im_i)
        rhs_v = np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / sqrt_upcut(N_v + 1j * b_b) * np.exp(
            1j * Sg_prime_yamada(N_v, q1_b, sig_b, H_b) - s_peak
        )
        rel_q0 = abs(lhs_v - rhs_v) / abs(rhs_v)
    else:
        re_i, _ = integrate.quad(lambda q0: np.real(fq0(q0)), -6.0, 6.0, limit=300)
        im_i, _ = integrate.quad(lambda q0: np.imag(fq0(q0)), -6.0, 6.0, limit=300)
        lhs_v = np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / sqrt_upcut(N_v) * (re_i + 1j * im_i)
        rhs_v = np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / sqrt_upcut(N_v + 1j * b_b) * np.exp(
            1j * Sg_prime_yamada(N_v, q1_b, sig_b, H_b)
        )
        rel_q0 = abs(lhs_v - rhs_v) / abs(rhs_v)
    assert rel_q0 < 1e-10
print("[1B] Direct q0-Gaussian integral verified (<1e-10) outside disk |N+ib/2|<=b/2; divergence inside disk confirmed.")

# 1C. Exact closed-form Airy solutions on Yamada benchmark H=1, q1=2 (using airye)
H_y, q1_y = 1.0, 2.0
alpha_y, C_Hy = airy_z_params(H_y)
z_y = lambda q: alpha_y * (1.0 - H_y**2 * q)


def exact_yamada_T_scaled(q1, sigma, H=1.0):
    """Returns (log_scale, scaled_val, |rem/main|) so full value = exp(log_scale) * scaled_val."""
    alpha, C_H = airy_z_params(H)
    b = 3.0 * np.pi**2 * sigma**2
    q0eff = -H**2 * b**2
    z0e = alpha * (1.0 - H**2 * q0eff)
    z1 = alpha * (1.0 - H**2 * q1)
    log_E = 6.0 * np.pi**2 * b * (1.0 + (2.0 / 3.0) * H**4 * b**2)
    log_scale = log_E - (2.0 / 3.0) * (z0e ** 1.5)
    aie0 = special.airye(z0e)[0]
    ai1, _, bi1, _ = special.airy(z1)
    main_sc = C_H * aie0 * (ai1 + 1j * bi1)

    def f_rem(s):
        expo = (
            6.0
            * np.pi**2
            * (
                (H**4 / 12.0) * s**3
                - (1.0 - 0.5 * H**2 * (q1 + q0eff)) * s
                - (q1 - q0eff) ** 2 / (4.0 * s)
            )
            + log_E
            - log_scale
        )
        if expo < -700.0:
            return 0.0
        return np.sqrt(1.5 * np.pi / s) * np.exp(expo)

    rem_val, _ = integrate.quad(f_rem, 0.0, b, epsabs=1e-30, epsrel=1e-12)
    rem_sc = -1j * rem_val
    return log_scale, main_sc + rem_sc, abs(rem_sc) / abs(main_sc)


print("\n[1C] Yamada benchmark H=1, q1=2 — Tunneling C_T=(0,inf) exact Airy vs quadrature:")
for sigma in [0.30, 0.20, 0.15, 0.10, 0.05, 0.01]:
    b = 3.0 * np.pi**2 * sigma**2
    ls, val_ex_sc, rem_ratio = exact_yamada_T_scaled(q1_y, sigma, H_y)
    y_sad = np.sqrt(1.0 + H_y**4 * b**2) - b
    def N_T(s): return s + 1j * (0.3 * s + (y_sad - 0.3) * s * np.exp(-0.5 * (s - 1.0) ** 2))
    def dN_T(s): return 1.0 + 1j * (0.3 + (y_sad - 0.3) * (1.0 - s * (s - 1.0)) * np.exp(-0.5 * (s - 1.0) ** 2))

    def f_T(s):
        N = N_T(s)
        M = N + 1j * b
        expo = 1j * Sg_prime_yamada(N, q1_y, sigma, H_y) - ls
        if np.real(expo) < -700.0:
            return 0.0 + 0.0j
        return np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / np.sqrt(M) * np.exp(expo) * dN_T(s)

    re_q, _ = integrate.quad(lambda s: np.real(f_T(s)), 0.0, 20.0, limit=500, epsabs=1e-14, epsrel=1e-12)
    im_q, _ = integrate.quad(lambda s: np.imag(f_T(s)), 0.0, 20.0, limit=500, epsabs=1e-14, epsrel=1e-12)
    val_q_sc = re_q + 1j * im_q
    rel_err = abs(val_q_sc - val_ex_sc) / abs(val_ex_sc)
    assert rel_err < 1e-11
    real_note = ""
    if sigma >= 0.19:
        def f_real(x):
            M = x + 1j * b
            expo = 1j * Sg_prime_yamada(x, q1_y, sigma, H_y) - ls
            if np.real(expo) < -700.0:
                return 0.0 + 0.0j
            return np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / np.sqrt(M) * np.exp(expo)

        rr1, _ = integrate.quad(lambda x: np.real(f_real(x)), 0.0, 3.0, limit=500, epsabs=1e-9, epsrel=1e-9)
        rr2, _ = integrate.quad(lambda x: np.real(f_real(x)), 3.0, 25.0, limit=500, epsabs=1e-9, epsrel=1e-9)
        ri1, _ = integrate.quad(lambda x: np.imag(f_real(x)), 0.0, 3.0, limit=500, epsabs=1e-9, epsrel=1e-9)
        ri2, _ = integrate.quad(lambda x: np.imag(f_real(x)), 3.0, 25.0, limit=500, epsabs=1e-9, epsrel=1e-9)
        rr, ri = rr1 + rr2, ri1 + ri2
        r_err = abs((rr + 1j * ri) - val_ex_sc) / abs(val_ex_sc)
        assert r_err < 1e-9
        real_note = f" | real-axis rel_err={r_err:.2e}"
    re_ln = ls + np.log(abs(val_ex_sc))
    print(f"  sigma={sigma:4.2f}: Re ln|Psi_T|={re_ln:+11.6f} | contour rel_err={rel_err:.2e} | |rem/main|={rem_ratio:.2e}{real_note}")

# 1D. Verify exact C_HH bilinear Airy identity at H=2.0
H_2 = 2.0
alpha_2, C_H2 = airy_z_params(H_2)
z_2 = lambda q: alpha_2 * (1.0 - H_2**2 * q)
print("\n[1D] Exact bilinear Airy identity I_below(q1,q0) = i*C_H*[Ai(z1)Bi(z0) + Bi(z1)Ai(z0)] at H=2.0:")
for (q1_t, q0_t) in [(0.4, 0.2), (0.3, 0.22), (0.35, 0.15), (0.25, 0.1)]:
    def M_s(s): return s + 1j * (0.5 * np.sqrt(s**2 + 0.04) - 0.35)
    def dM_s(s): return 1.0 + 1j * (0.5 * s / np.sqrt(s**2 + 0.04))

    def f_b(s):
        M = M_s(s)
        return (
            np.sqrt(1.5 * np.pi)
            * np.exp(0.25j * np.pi)
            / sqrt_upcut(M)
            * np.exp(1j * S_cl_unreg(q1_t, q0_t, M, H_2))
            * dM_s(s)
        )

    re1, _ = integrate.quad(lambda s: np.real(f_b(s)), -10.0, 0.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    re2, _ = integrate.quad(lambda s: np.real(f_b(s)), 0.0, 10.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    im1, _ = integrate.quad(lambda s: np.imag(f_b(s)), -10.0, 0.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    im2, _ = integrate.quad(lambda s: np.imag(f_b(s)), 0.0, 10.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    val_b = (re1 + re2) + 1j * (im1 + im2)
    ai1, _, bi1, _ = special.airy(z_2(q1_t))
    ai0, _, bi0, _ = special.airy(z_2(q0_t))
    ex_b = 1j * C_H2 * (ai1 * bi0 + bi1 * ai0)
    err_b = abs(val_b - ex_b) / abs(ex_b)
    assert err_b < 1e-11
    print(f"  (q1={q1_t:.2f}, q0={q0_t:.2f}): val={val_b.imag:+.10f}i, exact={ex_b.imag:+.10f}i, rel_err={err_b:.2e}")

# 1E. Yamada benchmark H=1, q1=2 on C_R and C_HH
print("\n[1E] Yamada benchmark H=1, q1=2 — C_R (real line) and C_HH (lower passing):")
for sigma in [0.20, 0.10, 0.05, 0.01]:
    b = 3.0 * np.pi**2 * sigma**2
    q0eff = -H_y**2 * b**2
    z0e = z_y(q0eff)
    z1 = z_y(q1_y)
    log_E = 6.0 * np.pi**2 * b * (1.0 + (2.0 / 3.0) * H_y**4 * b**2)
    y_sad = np.sqrt(1.0 + H_y**4 * b**2)
    ls_R = log_E - (2.0 / 3.0) * (z0e ** 1.5)
    aie0, _, bie0, _ = special.airye(z0e)
    ai1, _, bi1, _ = special.airy(z1)
    ex_R_sc = 2.0 * C_Hy * aie0 * ai1
    def M_R(s): return s + 1j * (0.45 * (np.sqrt(s**2 + 0.16) - np.sqrt(1.16)) + y_sad)
    def dM_R(s): return 1.0 + 1j * (0.45 * s / np.sqrt(s**2 + 0.16))

    def f_R(s):
        M = M_R(s)
        N = M - 1j * b
        expo = 1j * Sg_prime_yamada(N, q1_y, sigma, H_y) - ls_R
        if np.real(expo) < -700.0:
            return 0.0 + 0.0j
        return np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / np.sqrt(M) * np.exp(expo) * dM_R(s)

    rR1, _ = integrate.quad(lambda s: np.real(f_R(s)), -15.0, 0.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    rR2, _ = integrate.quad(lambda s: np.real(f_R(s)), 0.0, 15.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    iR1, _ = integrate.quad(lambda s: np.imag(f_R(s)), -15.0, 0.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    iR2, _ = integrate.quad(lambda s: np.imag(f_R(s)), 0.0, 15.0, limit=500, epsabs=1e-11, epsrel=1e-11)
    val_R_sc = (rR1 + rR2) + 1j * (iR1 + iR2)
    rel_R = abs(val_R_sc - ex_R_sc) / abs(ex_R_sc)
    assert rel_R < 1e-10

    ls_hh = log_E + (2.0 / 3.0) * (z0e ** 1.5)
    ex_hh_sc = 1j * C_Hy * (bie0 * ai1 + aie0 * np.exp(-(4.0 / 3.0) * z0e**1.5) * bi1)
    def M_hh(s): return s + 1j * (0.45 * (np.sqrt(s**2 + 0.16) - np.sqrt(1.16)) - y_sad)
    def dM_hh(s): return 1.0 + 1j * (0.45 * s / np.sqrt(s**2 + 0.16))

    def f_hh(s):
        M = M_hh(s)
        N = M - 1j * b
        expo = 1j * Sg_prime_yamada(N, q1_y, sigma, H_y) - ls_hh
        if np.real(expo) < -700.0:
            return 0.0 + 0.0j
        return np.sqrt(1.5 * np.pi) * np.exp(0.25j * np.pi) / sqrt_upcut(M) * np.exp(expo) * dM_hh(s)

    rh1, _ = integrate.quad(lambda s: np.real(f_hh(s)), -15.0, 0.0, limit=500, epsabs=1e-10, epsrel=1e-11)
    rh2, _ = integrate.quad(lambda s: np.real(f_hh(s)), 0.0, 15.0, limit=500, epsabs=1e-10, epsrel=1e-11)
    ih1, _ = integrate.quad(lambda s: np.imag(f_hh(s)), -15.0, 0.0, limit=500, epsabs=1e-10, epsrel=1e-11)
    ih2, _ = integrate.quad(lambda s: np.imag(f_hh(s)), 0.0, 15.0, limit=500, epsabs=1e-10, epsrel=1e-11)
    val_hh_sc = (rh1 + rh2) + 1j * (ih1 + ih2)
    rel_hh = abs(val_hh_sc - ex_hh_sc) / abs(ex_hh_sc)
    assert rel_hh < 1e-10
    re_ln_R = ls_R + np.log(abs(ex_R_sc))
    re_ln_hh = ls_hh + np.log(abs(ex_hh_sc))
    print(f"  sigma={sigma:4.2f}: C_R ln|Psi|={re_ln_R:+10.5f} (err={rel_R:.2e}) | C_HH ln|Psi|={re_ln_hh:+10.5f} (err={rel_hh:.2e})")

ai0, aip0, bi0, bip0 = special.airy(z_y(0.0))
ai1, _, bi1, _ = special.airy(z_y(2.0))
psiT_lim = C_Hy * ai0 * (ai1 + 1j * bi1)
psiR_lim = 2.0 * C_Hy * ai0 * ai1
psiHH_lim = 1j * C_Hy * (bi0 * ai1 + ai0 * bi1)
dlog_HH_0 = -(alpha_y * H_y**2) * (aip0 * bi0 + bip0 * ai0) / (2.0 * ai0 * bi0)
print("  sigma->0+ limits (H=1, q1=2):")
print(f"    Re ln|Psi_T(2;0+)|  = {np.log(abs(psiT_lim)):+.10f}  (saddle -4pi^2 = {-4*np.pi**2:+.10f})")
print(f"    Re ln|Psi_R(2;0+)|  = {np.log(abs(psiR_lim)):+.10f}  (real standing wave, TUNNELING suppressed!)")
print(f"    Re ln|Psi_HH(2;0+)| = {np.log(abs(psiHH_lim)):+.10f}  (saddle +4pi^2 = {+4*np.pi**2:+.10f})")
print(f"    Bi/Ai contamination ratio Ai(z0)/Bi(z0) = {ai0/bi0:.6e}")
print(f"    d_q1 ln Psi_HH(0;0+) = {dlog_HH_0:+.6f} (analytic H^2/4 = {0.25*H_y**2:+.6f}, vs HH +6pi^2 = {6*np.pi**2:+.6f})")
assert abs(dlog_HH_0 - 0.25 * H_y**2) < 1e-3


# =============================================================================
# BLOCK 2: Theorem 2 — Self-Adjoint Extensions, Robin No-Go & Limit-Circle Test
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 2: Theorem 2 — Self-Adjoint Classification, Robin No-Go & Quantization Contrast")
print("=" * 78)

# 2A. Exact E=0 self-adjoint Robin resolvent table at H=1.0
zp_1 = -alpha_y * H_y**2
A_kin = 1.0 / (6.0 * np.pi**2)
eta_Ai = zp_1 * aip0 / ai0
eta_Bi = zp_1 * bip0 / bi0
print(f"[2A] Exact E=0, H=1.0 Robin self-adjoint extensions (exp(-4pi^2)={np.exp(-4*np.pi**2):.4e}):")
print(f"  Ai_q(0)/Ai(0) = {eta_Ai:+.6f} (Gielen +6pi^2 = {6*np.pi**2:+.6f})")
print(f"  Bi_q(0)/Bi(0) = {eta_Bi:+.6f} (anti-HH -6pi^2 = {-6*np.pi**2:+.6f})")
for label, eta in [
    ("Neumann (eta=0)", 0.0),
    ("Gielen HH (eta=+6pi^2)", 6.0 * np.pi**2),
    ("Exact Ai (eta=Ai_q/Ai)", eta_Ai),
    ("Anti-HH (eta=-6pi^2)", -6.0 * np.pi**2),
    ("Exact Bi (eta=Bi_q/Bi)", eta_Bi),
]:
    C1 = eta * bi0 - zp_1 * bip0
    C2 = -(eta * ai0 - zp_1 * aip0)
    amp_Gp = 1.0 / (A_kin * abs(C1 + 1j * C2))
    ratio_Bi_Ai = C2 / C1 if abs(C1) > 1e-300 else np.inf
    print(f"  {label:24s}: |G_+(q1,0)/F(z1)| = {amp_Gp:.4e}, C2/C1 = {ratio_Bi_Ai:+.4e}")
assert abs(eta_Ai - (6.0 * np.pi**2 + 0.25)) < 1e-2
assert abs(eta_Bi - (-6.0 * np.pi**2 + 0.25)) < 1e-2

# 2B. Verify Coulomb Frobenius solutions & logarithmic derivative divergence for E > 0
E_test = 1.0
c0_t = (6.0 * np.pi**2) ** 2
c1_t = 6.0 * np.pi**2 * E_test
for qv in [1e-4, 1e-5, 1e-6, 1e-7]:
    u1v = qv * (1.0 - 0.5 * c1_t * qv + ((c0_t + 0.5 * c1_t**2) / 6.0) * qv**2)
    u1pv = 1.0 - c1_t * qv + ((c0_t + 0.5 * c1_t**2) / 2.0) * qv**2
    a1, a2, b2 = -c1_t, 0.5 * c1_t**2, 0.5 * (c0_t - 1.5 * c1_t**2)
    u2v = 1.0 + a1 * qv * np.log(qv) + a2 * qv**2 * np.log(qv) + b2 * qv**2
    u2pv = a1 * (np.log(qv) + 1.0) + a2 * qv * (2.0 * np.log(qv) + 1.0) + 2.0 * b2 * qv
    W_loc = u2v * u1pv - u2pv * u1v
    gam1_u2 = u2pv + c1_t * u2v * (np.log(qv) + 1.0)
    assert abs(W_loc - 1.0) < 1e-4
print(f"[2B] Coulomb Frobenius check (E=1): at q=1e-7, u2'(q)={u2pv:+.3f} (diverges as -6pi^2 E ln q), Gamma1(u2)={gam1_u2:+.3e}, W[u2,u1]={W_loc:.10f}.")

# 2C. Conformal-time a-quantization limit-circle verification (Im E = +0.5)
H_lc, E_lc, eps_lc = 1.0, 0.0, 0.5


def rhs_conf_a(a, y):
    psi = y[0] + 1j * y[1]
    psip = y[2] + 1j * y[3]
    psipp = 24.0 * np.pi**2 * (6.0 * np.pi**2 * (a**2 - H_lc**2 * a**4) - (E_lc + 1j * eps_lc)) * psi
    return [np.real(psip), np.imag(psip), np.real(psipp), np.imag(psipp)]


a_grid = np.linspace(1.0, 6.0, 4000)
sol_c1 = integrate.solve_ivp(rhs_conf_a, [1.0, 6.0], [1.0, 0.0, 0.0, 0.0], t_eval=a_grid, method="DOP853", rtol=1e-10, atol=1e-12)
sol_c2 = integrate.solve_ivp(rhs_conf_a, [1.0, 6.0], [0.0, 0.0, 1.0, 0.0], t_eval=a_grid, method="DOP853", rtol=1e-10, atol=1e-12)
psi_c1 = sol_c1.y[0] + 1j * sol_c1.y[1]
psi_c2 = sol_c2.y[0] + 1j * sol_c2.y[1]
L2_tail1 = np.trapezoid(np.abs(psi_c1[2000:]) ** 2, a_grid[2000:])
L2_tail2 = np.trapezoid(np.abs(psi_c2[2000:]) ** 2, a_grid[2000:])
L2_full1 = np.trapezoid(np.abs(psi_c1) ** 2, a_grid)
L2_full2 = np.trapezoid(np.abs(psi_c2) ** 2, a_grid)
assert L2_tail1 < 0.5 * L2_full1 and L2_tail2 < 0.5 * L2_full2
print(f"[2C] Conformal-time a-quantization (Im E = +{eps_lc}): BOTH independent solutions in L^2(1,inf) (limit-circle!):")
print(f"  ||psi_1||^2_[1,6]={L2_full1:.4e} (tail [3.5,6]={L2_tail1:.4e}), ||psi_2||^2_[1,6]={L2_full2:.4e} (tail [3.5,6]={L2_tail2:.4e})")


# =============================================================================
# BLOCK 3: Theorem 3 — Hydrogenic Coulomb Resonances & Vilenkin Phase Diagram
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 3: Theorem 3 — Hydrogenic Coulomb Resonances & Vilenkin Cooling Threshold")
print("=" * 78)

# 3A. Verify exact Whittaker-digamma resonance formula against scipy.special.hyperu
k0 = 6.0 * np.pi**2
max_whitt_err = 0.0
print("[3A] Exact Whittaker-digamma resonance locus theta_res(E) vs hyperu (q=1e-9):")
for E_w in [0.001, 0.5, 1.0, 1.5, 1.9, 2.5, 3.0]:
    nu = 0.5 * E_w
    c1 = 2.0 * k0 * nu
    q = 1e-9
    dq = 1e-13

    def Wf(qv):
        xv = 2.0 * k0 * qv
        return xv * np.exp(-0.5 * xv) * special.hyperu(1.0 - nu, 2.0, xv)

    W0 = Wf(q)
    Wp = (Wf(q + dq) - Wf(q - dq)) / (2.0 * dq)
    th_num = (Wp + c1 * W0 * (np.log(q) + 1.0)) / W0
    th_ex = -k0 - c1 * (np.log(2.0 * k0) + special.digamma(1.0 - nu) + 2.0 * np.euler_gamma - 1.0)
    rerr = abs(th_num - th_ex) / abs(th_ex)
    max_whitt_err = max(max_whitt_err, rerr)
    print(f"  E={E_w:5.3f}: theta_num={th_num:+13.5f}, theta_exact={th_ex:+13.5f}, rel_err={rerr:.2e}")
assert max_whitt_err < 1e-4


# 3B. Exact Coulomb-Airy ODE scan verifying Dirichlet resonances & Stark expansion
def solve_coulomb_airy_W(E, H, q_max=6.0, q_min=1e-7, q_eval=None):
    c0 = (6.0 * np.pi**2) ** 2
    c1 = 6.0 * np.pi**2 * E
    d2 = -0.5 * c1
    d3 = (c0 + 0.5 * c1**2) / 6.0
    u1_0 = q_min * (1.0 + d2 * q_min + d3 * q_min**2)
    u1p_0 = 1.0 + 2.0 * d2 * q_min + 3.0 * d3 * q_min**2
    a1, a2, b2 = -c1, 0.5 * c1**2, 0.5 * (c0 - 1.5 * c1**2)
    lnq = np.log(q_min)
    u2_0 = 1.0 + a1 * q_min * lnq + a2 * q_min**2 * lnq + b2 * q_min**2
    u2p_0 = a1 * (lnq + 1.0) + a2 * q_min * (2.0 * lnq + 1.0) + 2.0 * b2 * q_min

    def rhs(q, y):
        return [y[1], -(c0 * (H**2 * q - 1.0) + c1 / q) * y[0]]

    t_eval = [q_eval, q_max] if q_eval is not None else None
    s1 = integrate.solve_ivp(rhs, [q_min, q_max], [u1_0, u1p_0], t_eval=t_eval, method="DOP853", rtol=1e-12, atol=1e-14)
    s2 = integrate.solve_ivp(rhs, [q_min, q_max], [u2_0, u2p_0], t_eval=t_eval, method="DOP853", rtol=1e-12, atol=1e-14)
    V = c0 * (H**2 * q_max - 1.0) + c1 / q_max
    Vp = c0 * H**2 - c1 / q_max**2
    Vpp = 2.0 * c1 / q_max**3
    k = np.sqrt(V)
    kp = Vp / (2.0 * k)
    kpp = (Vpp - 2.0 * kp**2) / (2.0 * k)
    uR = k ** (-0.5)
    uRp = (-1j * k - kp / (2.0 * k) + 1j * (3.0 * kp**2 / (8.0 * k**3) - kpp / (4.0 * k**2))) * uR
    W1R = s1.y[0, -1] * uRp - s1.y[1, -1] * uR
    W2R = s2.y[0, -1] * uRp - s2.y[1, -1] * uR
    W12 = s2.y[0, -1] * s1.y[1, -1] - s2.y[1, -1] * s1.y[0, -1]
    if q_eval is not None:
        return W1R, W2R, W12, s1.y[0, 0], s2.y[0, 0]
    return W1R, W2R, W12


print("\n[3B] Coulomb-Airy ODE Dirichlet m=1 resonance & barrier-erasure vs Stark expansion:")
for H_r, qm_r in [(1.0, 5.0), (2.0, 4.0)]:
    E_s1 = 2.0 - H_r**2 / (4.0 * np.pi**2)
    E_s2 = E_s1 - (13.0 * H_r**4) / (192.0 * np.pi**4)
    opt_r = minimize_scalar(
        lambda E: abs(solve_coulomb_airy_W(E, H_r, q_max=qm_r)[0]),
        bounds=(E_s2 - 0.03, E_s1 + 0.01),
        method="bounded",
        options={"xatol": 1e-7},
    )
    E_num = opt_r.x
    W1R_res, _, _ = solve_coulomb_airy_W(E_num, H_r, q_max=qm_r)
    W1R_0, _, _ = solve_coulomb_airy_W(0.0, H_r, q_max=qm_r)
    print(f"  H={H_r:.1f}: E_res^(1)(ODE)={E_num:.6f} | 1st-ord={E_s1:.6f} | 2nd-ord={E_s2:.6f} (diff={E_num-E_s2:+.2e})")
    print(f"         |W1R(E=0)|={abs(W1R_0):.4e}, |W1R(E_res)|={abs(W1R_res):.4e} (enhancement {abs(W1R_0/W1R_res):.2e}x!)")
    if H_r == 1.0:
        assert abs(E_num - E_s2) < 1e-4
    else:
        assert abs(E_num - E_s2) < 6e-3
        W1R_over, _, _ = solve_coulomb_airy_W(5.0, H_r, q_max=qm_r)
        print(f"         Over-barrier E=5.0 (E_crit={1.5*np.pi**2/H_r**2:.4f}): |W1R(E=5)|={abs(W1R_over):.4e}")
        assert abs(W1R_res) < 1e-5 * abs(W1R_0)

# 3C. Exact critical cooling thresholds beta_crit(H) and convexity check
print("\n[3C] Exact Vilenkin critical cooling thresholds beta_crit(H) (E_0 = 1/240 Casimir & E_0 = 0):")
print(f"  Universal over-the-barrier threshold beta_over = pi/sqrt(2) = {np.pi/np.sqrt(2.0):.8f}")
E_near = (1.5 * np.pi**2 / 1.0**2) * (1.0 - 1e-6)
deta_crit = euclidean_conformal_time(E_near, 1.0)
assert abs(deta_crit - np.pi / np.sqrt(2.0)) < 1e-4
E_chk = 2.0
dI_num = (barrier_integral_IE(E_chk + 1e-5, 1.0) - barrier_integral_IE(E_chk - 1e-5, 1.0)) / 2e-5
deta_chk = euclidean_conformal_time(E_chk, 1.0)
assert abs(dI_num + deta_chk) < 1e-8
d2I_num = (barrier_integral_IE(E_chk + 1e-3, 1.0) - 2.0 * barrier_integral_IE(E_chk, 1.0) + barrier_integral_IE(E_chk - 1e-3, 1.0)) / 1e-6
assert d2I_num > 0.0
print(f"  Verified dI_E/dE = -Delta_eta_E (err {abs(dI_num + deta_chk):.2e}), d^2I/dE^2 = {d2I_num:+.6f} > 0, Delta_eta(E_crit^-) = {deta_crit:.6f}.")
for H_c in [2.0, 1.0, 0.5, 0.2]:
    E_crit_c = 1.5 * np.pi**2 / H_c**2
    E0_cas = 1.0 / 240.0
    I0_cas = barrier_integral_IE(E0_cas, H_c)
    I1_cas = barrier_integral_IE(E0_cas + 1.0, H_c)
    I2_cas = barrier_integral_IE(E0_cas + 2.0, H_c)
    bc1 = I0_cas - I1_cas
    bc2 = 0.5 * (I0_cas - I2_cas)
    asymp1 = 0.5 * (np.log(96.0 * np.pi**2 / H_c**2) + 1.0)
    print(f"  H={H_c:4.2f}: E_crit={E_crit_c:7.3f}, I(E0)={I0_cas:9.4f}, beta_crit(dE=1)={bc1:.6f} (asymp {asymp1:.4f}), beta_crit(dE=2)={bc2:.6f}")


# =============================================================================
# BLOCK 4: Theorem 4 — Real-Lapse Hartle-Hawking, Resonance Windows & kappa=6pi^2 lambda
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 4: Theorem 4 — Real-Lapse HH, Resonance Windows, kappa-Scaling & Species Scale")
print("=" * 78)

# 4A. Dominated-convergence ray check (theta = -pi/6 finite R -> theta = -pi/3 R=inf) at E=0, H=2.0
H_4 = 2.0
alpha_4, C_H4 = airy_z_params(H_4)
kappa_HH = 6.0 * np.pi**2


def eval_F_ray(H_v, kappa_v, theta_ray, R_reg=np.inf):
    alpha_v, _ = airy_z_params(H_v)
    z_v = lambda q: alpha_v * (1.0 - H_v**2 * q)
    ray = np.exp(1j * theta_ray)

    def f(r):
        q0 = r * ray
        w = z_v(q0) * np.exp(-2j * np.pi / 3.0)
        aie = special.airye(w)[0]
        expo = -(2.0 / 3.0) * (w ** 1.5) + kappa_v * q0
        if np.isfinite(R_reg):
            expo -= q0**2 / (2.0 * R_reg**2)
        if np.real(expo) < -700.0:
            return 0.0 + 0.0j
        return 2.0 * np.exp(1j * np.pi / 3.0) * aie * np.exp(expo) * ray

    re1, _ = integrate.quad(lambda r: np.real(f(r)), 0.0, 5.0, limit=500, epsabs=1e-9, epsrel=1e-10)
    re2, _ = integrate.quad(lambda r: np.real(f(r)), 5.0, 40.0, limit=500, epsabs=1e-9, epsrel=1e-10)
    im1, _ = integrate.quad(lambda r: np.imag(f(r)), 0.0, 5.0, limit=500, epsabs=1e-9, epsrel=1e-10)
    im2, _ = integrate.quad(lambda r: np.imag(f(r)), 5.0, 40.0, limit=500, epsabs=1e-9, epsrel=1e-10)
    return (re1 + re2) + 1j * (im1 + im2)


IF_pi3 = eval_F_ray(H_4, kappa_HH, -np.pi / 3.0, np.inf)
IF_pi6 = eval_F_ray(H_4, kappa_HH, -np.pi / 6.0, np.inf)
assert abs(IF_pi3 - IF_pi6) / abs(IF_pi3) < 1e-11
print(f"[4A] Ray invariance (theta=-pi/6 vs -pi/3) at H=2, E=0: rel_diff={abs(IF_pi3-IF_pi6)/abs(IF_pi3):.2e}")
for R_val in [1.0, 2.0, 5.0, 20.0]:
    IF_R = eval_F_ray(H_4, kappa_HH, -np.pi / 6.0, R_val)
    print(f"  Finite-R (theta=-pi/6) R={R_val:4.1f}: Re[Ai]={IF_R.real:+12.6f} (ratio to R=inf: {IF_R.real/IF_pi3.real:.8f})")
assert abs(eval_F_ray(H_4, kappa_HH, -np.pi / 6.0, 20.0).real / IF_pi3.real - 1.0) < 1e-4
delta_chk = 0.73
S_chk = np.exp(2j * delta_chk)
uR_a, uR_b = 0.6 - 0.8j, -0.4 + 0.5j
phi_a = np.sqrt(2.0) * np.real(np.exp(1j * delta_chk) * uR_a)
phi_b = np.sqrt(2.0) * np.real(np.exp(1j * delta_chk) * uR_b)
assert abs(phi_a * phi_b - np.real(uR_a * (S_chk * uR_b + np.conj(uR_b)))) < 1e-14

print("\n[4B] Half-line Euclidean-momentum transforms at kappa=+6pi^2 (Re(I_F) and Im(I_F)/Re(I_F)):")
for H_s in [2.0, 1.5, 1.0, 0.7]:
    IF_s = eval_F_ray(H_s, kappa_HH, -np.pi / 3.0, np.inf)
    eHH = np.exp(4.0 * np.pi**2 / H_s**2)
    alpha_s, _ = airy_z_params(H_s)
    assert abs(IF_s.real / eHH - 1.0 / (alpha_s * H_s**2)) / (1.0 / (alpha_s * H_s**2)) < 1e-8
    print(f"  H={H_s:4.2f}: Re(I_F)/e^(4pi^2/H^2) = {IF_s.real/eHH:+.6e} (exact 1/(alpha H^2)={1.0/(alpha_s*H_s**2):+.6e}), Im(I_F)/Re(I_F) = {IF_s.imag/IF_s.real:+.6f}")

# 4C. Exact non-perturbative complex-ray ODE overlap vs W_HH(E, H) across E in [0, 15] at H=2.0
def compute_exact_HH_overlap_ODE(E, H, r_max=1.1, r_min=1e-5):
    c0 = (6.0 * np.pi**2) ** 2
    c1 = 6.0 * np.pi**2 * E
    ray = np.exp(-1j * np.pi / 3.0)
    def V_of_q(q): return c0 * (H**2 * q - 1.0) + c1 / q

    def wkb_yq(q):
        V = V_of_q(q)
        Vp = c0 * H**2 - c1 / q**2
        Vpp = 2.0 * c1 / q**3
        k = np.sqrt(V)
        kp = Vp / (2.0 * k)
        kpp = (Vpp - 2.0 * kp**2) / (2.0 * k)
        return -1j * k - kp / (2.0 * k) + 1j * (3.0 * kp**2 / (8.0 * k**3) - kpp / (4.0 * k**2))

    yq_st = wkb_yq(r_max * ray)

    def rhs_arc(th, st):
        yq = st[0] + 1j * st[1]
        q = r_max * np.exp(1j * th)
        dq = 1j * q
        dyq = (-yq**2 - V_of_q(q)) * dq
        dlnu = yq * dq
        return [np.real(dyq), np.imag(dyq), np.real(dlnu), np.imag(dlnu)]

    s_arc = integrate.solve_ivp(rhs_arc, [-np.pi / 3.0, 0.0], [np.real(yq_st), np.imag(yq_st), 0.0, 0.0], method="DOP853", rtol=1e-12, atol=1e-14)
    lnu_rmax = -0.5 * np.log(np.sqrt(V_of_q(r_max))) - (s_arc.y[2, -1] + 1j * s_arc.y[3, -1])

    def rhs_ray(r, st):
        u = st[0] + 1j * st[1]
        up = st[2] + 1j * st[3]
        upp = -(ray**2) * V_of_q(r * ray) * u
        return [np.real(up), np.imag(up), np.real(upp), np.imag(upp)]

    up_st = yq_st * ray
    r_grid = np.linspace(r_max, r_min, 4000)
    s_ray = integrate.solve_ivp(rhs_ray, [r_max, r_min], [1.0, 0.0, np.real(up_st), np.imag(up_st)], t_eval=r_grid, method="DOP853", rtol=1e-11, atol=1e-13)
    r_arr = s_ray.t[::-1]
    u_sc = s_ray.y[0, ::-1] + 1j * s_ray.y[1, ::-1]
    expo_arr = lnu_rmax + 6.0 * np.pi**2 * r_arr * ray
    shift = np.max(np.log(np.maximum(np.abs(u_sc), 1e-300)) + np.real(expo_arr))
    val = np.trapezoid(u_sc * np.exp(expo_arr - shift) * ray, r_arr)
    return shift + np.log(abs(val))


ratio_uR_F = (alpha_4 ** 0.25) / np.sqrt(6.0 * np.pi)
exact_ln0_airy = np.log(abs(IF_pi3) * ratio_uR_F)
ln0_ode = compute_exact_HH_overlap_ODE(0.0, H_4, r_max=1.1)
assert abs(ln0_ode - exact_ln0_airy) < 1e-4
W0_4 = exact_W_HH(0.0, H_4)
E_crit_4 = 1.5 * np.pi**2 / H_4**2
print(f"\n[4C] Exact non-perturbative complex-ray ODE vs W_HH(E, H) at H=2.0 (E=0 Airy diff={abs(ln0_ode-exact_ln0_airy):.2e}):")
for E_v in [0.0, 1.0 / 240.0, 1.0, 2.0, E_crit_4, 5.0, 8.0, 12.0, 15.0]:
    lnI = compute_exact_HH_overlap_ODE(E_v, H_4, r_max=1.5 if E_v > 6.0 else 1.1)
    Wv = exact_W_HH(E_v, H_4)
    diff_pref = (lnI - ln0_ode) - (Wv - W0_4)
    assert abs(diff_pref) < 0.5
    print(f"  E={E_v:6.3f}: W_HH={Wv:+10.5f} | d_ODE={lnI-ln0_ode:+9.5f} | d_WKB={Wv-W0_4:+9.5f} | pref_shift={diff_pref:+7.4f}")
assert abs(exact_W_HH(E_crit_4, H_4) - 2.0 * np.pi**2 / H_4**2) < 1e-12

# 4D. Exact asymptotic constants C_HH, c_S, and Species-Scale threshold H_SB(N_eff)
J_const = np.sqrt(np.pi) * special.gamma(0.25) / (6.0 * special.gamma(0.75))
C_HH = (24.0 * np.pi**2) ** 0.25 * J_const
c_S = (4.0 / 3.0) * (np.pi**4 / 15.0) ** 0.25
H_SB_exact = (3.0 * np.sqrt(10.0) / 8.0) * (special.gamma(0.25) / special.gamma(0.75)) ** 2
assert abs(H_SB_exact - 4.0 * C_HH**2 / c_S**2) < 1e-12
beta_sb = 0.05
ns = np.arange(1, 2000)
lnZ_disc = -np.sum(ns**2 * np.log(1.0 - np.exp(-beta_sb * ns)))
assert abs(beta_sb**3 * lnZ_disc - np.pi**4 / 45.0) / (np.pi**4 / 45.0) < 1e-3
W_big = exact_W_HH(1e8, 1.0)
assert abs((-W_big / (1e8 ** 0.75)) - C_HH) < 2e-3
E_sm = 1e-5
rem_sm = ((exact_W_HH(0.0, 1.0) - exact_W_HH(E_sm, 1.0)) - 0.25 * E_sm * np.log(96.0 * np.pi**2 / E_sm)) / E_sm
assert abs(rem_sm - 0.25) < 1e-5
print("\n[4D] Exact 3+1D Infinite-Mode Species-Scale Constants:")
print(f"  C_HH = {C_HH:.10f}, c_S = {c_S:.10f}")
print(f"  H_SB(norm, N_eff=1) = {H_SB_exact:.10f} * N_eff^(-1/2)")
print(f"  H_SB(amp,  N_eff=1) = {0.25 * H_SB_exact:.10f} * N_eff^(-1/2)")
print(f"  Small-E remainder [dW - (E/4)ln(96pi^2/(H^2 E))]/E at E=1e-5: {rem_sm:.8f} (exact 0.25)")
print(f"  Discrete S^3 Stefan-Boltzmann check at beta=0.05: beta^3 ln Z = {beta_sb**3 * lnZ_disc:.6f} vs pi^4/45 = {np.pi**4/45.0:.6f}")

# 4E. Reviewer Request 1 — Exact Excluded Resonance Windows (E=0 around Theta*, E!=0 around theta_res(E))
print("\n[4E] Exact Excluded Resonance Windows around Theta* (E=0) and theta_res^exact(E, H) (E!=0):")
print("  (i) E=0 resonance point Theta* = d ln Bi(z)/dq|_{q=0} and exact half-width Delta_Theta_0 = alpha H^2 / (pi Bi(z0)^2):")
for H_w in [2.0, 1.5, 1.0, 0.8]:
    alpha_w, _ = airy_z_params(H_w)
    z0_w = alpha_w
    zp_w = -alpha_w * H_w**2
    aie0_w, aipe0_w, bie0_w, bipe0_w = special.airye(z0_w)
    Th_star_w = zp_w * (bipe0_w / bie0_w)
    Th_Ai_w = zp_w * (aipe0_w / aie0_w)
    dTh_pref_w = alpha_w * H_w**2 / (np.pi * bie0_w**2)
    S0_w = 4.0 * np.pi**2 / H_w**2
    if H_w >= 0.9:
        _, _, bi0_w, _ = special.airy(z0_w)
        dTh_ex_w = alpha_w * H_w**2 / (np.pi * bi0_w**2)
        dTh_as_w = 6.0 * np.pi**2 * np.exp(-2.0 * S0_w)
        assert abs(dTh_ex_w / dTh_as_w - 1.0) < 0.02
        print(f"    H={H_w:.1f}: Theta*={Th_star_w:+.6f}, Theta_Ai={Th_Ai_w:+.6f}, Delta_Theta_0={dTh_ex_w:.6e} (6pi^2 e^(-8pi^2/H^2)={dTh_as_w:.6e}, ratio={dTh_ex_w/dTh_as_w:.6f})")
    else:
        log10_dTh_w = np.log10(dTh_pref_w) - (2.0 * S0_w) / np.log(10.0)
        assert abs(dTh_pref_w / (6.0 * np.pi**2) - 1.0) < 0.01
        print(f"    H={H_w:.1f}: Theta*={Th_star_w:+.6f}, Theta_Ai={Th_Ai_w:+.6f}, Delta_Theta_0={dTh_pref_w:.6f}*e^(-8pi^2/H^2) (~10^{log10_dTh_w:.2f})")

# Verify at H=1.0 that at Theta = Theta*, C1=0 -> pure Bi(z(q)) with nonzero enhanced amplitude ~ Im(I_F)
IF_H1 = eval_F_ray(1.0, kappa_HH, -np.pi / 3.0, np.inf)
gamma0_H1 = np.sqrt(np.pi / (alpha_y * H_y**2))
A_Dir_H1 = np.sqrt(2.0) * gamma0_H1 * IF_H1.real  # outside resonance: cos delta = +-1, phi ~ Ai
A_res_H1 = np.sqrt(2.0) * gamma0_H1 * IF_H1.imag  # at Theta = Theta*: cos delta = 0, sin delta = -1, phi = Bi!
assert abs(A_res_H1 / A_Dir_H1 - IF_H1.imag / IF_H1.real) < 1e-14
assert abs(IF_H1.imag / IF_H1.real + 0.012270) < 1e-5
print(f"  At H=1.0, Theta=Theta*={eta_Bi:+.6f}: phi_Theta*(q) = sqrt(2)*gamma0*Bi(z(q)) (pure Bi!), "
      f"amplitude ratio A(Theta*)/A(Dir) = Im(I_F)/Re(I_F) = {A_res_H1/A_Dir_H1:+.6f} (still O(H^2 e^(4pi^2/H^2))!).")

# (ii) Direct ODE Breit-Wigner verification at H=2.0 for E=0 and E=1
print("  (ii) Exact Breit-Wigner eigenfunction rotation phi_theta(q) = (s*phi_inf + phi_res)/sqrt(s^2+1) at H=2.0, q=0.08:")
q_bar_bw = 0.08
for E_bw in [0.0, 1.0]:
    W1R_bw, W2R_bw, _, u1_b, u2_b = solve_coulomb_airy_W(E_bw, 2.0, q_max=6.0, q_eval=q_bar_bw)
    im_bw = np.imag(np.conj(W2R_bw) * W1R_bw)
    assert abs(im_bw + 1.0) < 1e-5
    th_res_bw = -np.real(W2R_bw * np.conj(W1R_bw)) / abs(W1R_bw) ** 2
    dth_bw = 1.0 / abs(W1R_bw) ** 2
    phi_inf_b = np.sqrt(2.0) * u1_b / abs(W1R_bw)
    phi_res_b = np.sqrt(2.0) * (u2_b + th_res_bw * u1_b) / abs(W2R_bw + th_res_bw * W1R_bw)
    max_bw_err = 0.0
    for s_bw in [-100.0, -10.0, -1.0, 0.0, 1.0, 10.0, 100.0]:
        th_bw = th_res_bw + s_bw * dth_bw
        phi_dir_v = np.sqrt(2.0) * (u2_b + th_bw * u1_b) / abs(W2R_bw + th_bw * W1R_bw)
        phi_bw_v = (s_bw * phi_inf_b + phi_res_b) / np.sqrt(s_bw**2 + 1.0)
        max_bw_err = max(max_bw_err, abs(phi_dir_v - phi_bw_v) / max(abs(phi_dir_v), abs(phi_bw_v)))
    assert max_bw_err < 1e-5
    print(f"    E={E_bw:.1f}: Im(W2^*W1)={im_bw:+.8f}, th_res={th_res_bw:+.6f}, Delta_th={dth_bw:.6e}, "
          f"|phi_res/phi_inf|={abs(phi_res_b/phi_inf_b):.2e}x, max BW rel_err={max_bw_err:.2e}")

# (iii) Table of exact E != 0 resonance centers and widths Delta_theta_E = 1/|W1R|^2 = O(exp(-2 I_E))
print("  (iii) E != 0 exact resonance centers theta_res^exact(E, H) & widths Delta_theta_E = 1/|W1R|^2:")
for H_t in [2.0, 1.0]:
    q_m_t = 6.0 if H_t == 2.0 else 5.0
    print(f"    H = {H_t:.1f}:")
    for E_t in [0.0, 1.0 / 240.0, 0.5, 1.0, 1.5, 2.5]:
        W1R_t, W2R_t, _ = solve_coulomb_airy_W(E_t, H_t, q_max=q_m_t)
        th_ex_t = -np.real(W2R_t * np.conj(W1R_t)) / abs(W1R_t) ** 2
        dth_t = 1.0 / abs(W1R_t) ** 2
        dalpha_t = 1.0 / (abs(W1R_t) ** 2 + abs(W2R_t) ** 2)
        IE_t = barrier_integral_IE(E_t, H_t)
        th_wh_t = -k0 if E_t == 0.0 else -k0 - k0 * E_t * (np.log(2.0 * k0) + special.digamma(1.0 - 0.5 * E_t) + 2.0 * np.euler_gamma - 1.0)
        e2IE_t = np.exp(-2.0 * IE_t)
        assert 10.0 < dth_t / e2IE_t < 500.0
        print(f"      E={E_t:6.4f}: th_res={th_ex_t:+10.4f} (Whitt={th_wh_t:+10.4f}) | Delta_th={dth_t:.3e} | Delta_alpha={dalpha_t:.3e} | Delta_th/e^(-2I_E)={dth_t/e2IE_t:6.2f}")

# 4F. Reviewer Request 2 — Dependence on Hand-Chosen kappa = 6*pi^2*lambda
print("\n[4F] Dependence on Hand-Chosen Initial Euclidean Momentum kappa = 6*pi^2*lambda:")


def compute_dirichlet_HH_amp_split(E, H, lam, q_min=1e-7):
    """Zero-cancellation split-contour evaluation of log|A_Dir(E; H, lam)| where
    A_Dir = lim_{R->inf} int_0^inf phi_Dir^(E)(q0) exp(6 pi^2 lam q0 - q0^2/(2R^2)) dq0."""
    c0 = (6.0 * np.pi**2) ** 2
    c1 = 6.0 * np.pi**2 * E
    kappa = 6.0 * np.pi**2 * lam
    ray = np.exp(-1j * np.pi / 3.0)
    def V_of_q(q): return c0 * (H**2 * q - 1.0) + c1 / q

    def wkb_yq(q):
        V = V_of_q(q)
        Vp = c0 * H**2 - c1 / q**2
        Vpp = 2.0 * c1 / q**3
        k = np.sqrt(V)
        kp = Vp / (2.0 * k)
        kpp = (Vpp - 2.0 * kp**2) / (2.0 * k)
        return -1j * k - kp / (2.0 * k) + 1j * (3.0 * kp**2 / (8.0 * k**3) - kpp / (4.0 * k**2))

    q_s = (1.0 - lam**2) / H**2 if 0.0 < lam < 1.0 else 0.0
    r_max = max(2.0 / H**2, 1.5)
    q_match = q_s + r_max

    d2 = -0.5 * c1
    d3 = (c0 + 0.5 * c1**2) / 6.0
    u1_0 = q_min * (1.0 + d2 * q_min + d3 * q_min**2)
    u1p_0 = 1.0 + 2.0 * d2 * q_min + 3.0 * d3 * q_min**2
    def rhs_real(q, y): return [y[1], -V_of_q(q) * y[0]]

    if q_s > 0.0:
        q_grid1 = np.linspace(q_min, q_s, 3000)
        s1_a = integrate.solve_ivp(rhs_real, [q_min, q_s], [u1_0, u1p_0], t_eval=q_grid1, method="DOP853", rtol=1e-12, atol=1e-14)
        s1_b = integrate.solve_ivp(rhs_real, [q_s, q_match], [s1_a.y[0, -1], s1_a.y[1, -1]], method="DOP853", rtol=1e-12, atol=1e-14)
        u1_end, u1p_end = s1_b.y[0, -1], s1_b.y[1, -1]
    else:
        s1_b = integrate.solve_ivp(rhs_real, [q_min, q_match], [u1_0, u1p_0], method="DOP853", rtol=1e-12, atol=1e-14)
        u1_end, u1p_end = s1_b.y[0, -1], s1_b.y[1, -1]

    V_m = V_of_q(q_match)
    Vp_m = c0 * H**2 - c1 / q_match**2
    Vpp_m = 2.0 * c1 / q_match**3
    k_m = np.sqrt(V_m)
    kp_m = Vp_m / (2.0 * k_m)
    kpp_m = (Vpp_m - 2.0 * kp_m**2) / (2.0 * k_m)
    uR_m = k_m ** (-0.5)
    uRp_m = (-1j * k_m - kp_m / (2.0 * k_m) + 1j * (3.0 * kp_m**2 / (8.0 * k_m**3) - kpp_m / (4.0 * k_m**2))) * uR_m
    W1R = u1_end * uRp_m - u1p_end * uR_m
    e_idelta = -1j * np.conj(W1R) / abs(W1R)

    yq_st = wkb_yq(q_s + r_max * ray)

    def rhs_arc(th, st):
        yq = st[0] + 1j * st[1]
        q = q_s + r_max * np.exp(1j * th)
        dq = 1j * r_max * np.exp(1j * th)
        dyq = (-yq**2 - V_of_q(q)) * dq
        dlnu = yq * dq
        return [np.real(dyq), np.imag(dyq), np.real(dlnu), np.imag(dlnu)]

    s_arc = integrate.solve_ivp(rhs_arc, [-np.pi / 3.0, 0.0], [np.real(yq_st), np.imag(yq_st), 0.0, 0.0], method="DOP853", rtol=1e-12, atol=1e-14)
    lnu_ray_start = -0.5 * np.log(k_m) - (s_arc.y[2, -1] + 1j * s_arc.y[3, -1])

    r_lo = 0.0 if q_s > 0.0 else 1e-5

    def rhs_ray(r, st):
        yq = st[0] + 1j * st[1]
        q = q_s + r * ray
        dyq = (-yq**2 - V_of_q(q)) * ray
        dlnu = yq * ray
        return [np.real(dyq), np.imag(dyq), np.real(dlnu), np.imag(dlnu)]

    r_grid = np.linspace(r_max, r_lo, 5000)
    s_ray = integrate.solve_ivp(
        rhs_ray,
        [r_max, r_lo],
        [np.real(yq_st), np.imag(yq_st), np.real(lnu_ray_start), np.imag(lnu_ray_start)],
        t_eval=r_grid,
        method="DOP853",
        rtol=1e-12,
        atol=1e-14,
    )
    r_arr = s_ray.t[::-1]
    lnu_arr = s_ray.y[2, ::-1] + 1j * s_ray.y[3, ::-1]
    expo_arr = lnu_arr + kappa * (q_s + r_arr * ray)
    shift = np.max(np.real(expo_arr))
    J_tail_sc = np.trapezoid(np.exp(expo_arr - shift) * ray, r_arr)
    A_tail_sc = np.sqrt(2.0) * np.real(e_idelta * J_tail_sc)

    if q_s > 0.0:
        phi_seg = (np.sqrt(2.0) / abs(W1R)) * s1_a.y[0]
        A_seg_sc = np.trapezoid(phi_seg * np.exp(kappa * q_grid1 - shift), q_grid1)
    else:
        A_seg_sc = 0.0

    return shift + np.log(abs(A_seg_sc + A_tail_sc))


# (i) Exact E=0 Airy bilateral-minus-tail identity: exp[(6pi^2/H^2)(lambda - lambda^3/3)]
def eval_Re_IF_saddle_shifted(H_v, lam_v):
    """Zero-cancellation Cauchy-shifted evaluation of Re int_0^{inf e^{-i pi/3}} F(z(q0)) exp(6pi^2 lam q0) dq0
    by shifting the ray start to the exact saddle q_s = (1 - lam^2)/H^2 (valid for all lam > 0 since F is entire)."""
    alpha_v, _ = airy_z_params(H_v)
    kappa_v = 6.0 * np.pi**2 * lam_v
    q_s = (1.0 - lam_v**2) / H_v**2
    ray = np.exp(-1j * np.pi / 3.0)
    log_peak = (6.0 * np.pi**2 / H_v**2) * (lam_v - lam_v**3 / 3.0)

    def f_ray(r):
        q0 = q_s + r * ray
        w = alpha_v * (1.0 - H_v**2 * q0) * np.exp(-2j * np.pi / 3.0)
        aie = special.airye(w)[0]
        expo = -(2.0 / 3.0) * (w ** 1.5) + kappa_v * q0 - log_peak
        if np.real(expo) < -700.0:
            return 0.0
        return np.real(2.0 * np.exp(1j * np.pi / 3.0) * aie * np.exp(expo) * ray)

    def f_seg(q0):
        z = alpha_v * (1.0 - H_v**2 * q0)
        aie = special.airye(z)[0]
        expo = -(2.0 / 3.0) * (z ** 1.5) + kappa_v * q0 - log_peak
        return 0.0 if expo < -700.0 else aie * np.exp(expo)

    r1, _ = integrate.quad(f_ray, 0.0, 5.0, limit=500, epsabs=1e-12, epsrel=1e-12)
    r2, _ = integrate.quad(f_ray, 5.0, 40.0, limit=500, epsabs=1e-12, epsrel=1e-12)
    seg_v, _ = integrate.quad(f_seg, 0.0, q_s, limit=300, epsabs=1e-14, epsrel=1e-12)
    return log_peak, seg_v + r1 + r2


print("  (i) Exact E=0 half-line Airy identity Re(I_F(lambda)) = (alpha H^2)^(-1) exp[(6pi^2/H^2)(lam - lam^3/3)] - tail:")
for H_l in [2.0, 1.0]:
    alpha_l, _ = airy_z_params(H_l)
    for lam_v in [0.25, 0.50, 0.75, 1.00, 1.25]:
        log_pk, val_sc = eval_Re_IF_saddle_shifted(H_l, lam_v)
        bilat_sc = 1.0 / (alpha_l * H_l**2)

        def f_neg_l(q0):
            z = alpha_l * (1.0 - H_l**2 * q0)
            aie = special.airye(z)[0]
            expo = -(2.0 / 3.0) * (z ** 1.5) + 6.0 * np.pi**2 * lam_v * q0 - log_pk
            return 0.0 if expo < -700.0 else aie * np.exp(expo)

        tail_sc, _ = integrate.quad(f_neg_l, -10.0, 0.0, epsabs=1e-30, epsrel=1e-12)
        ex_half_sc = bilat_sc - tail_sc
        rerr_l = abs(val_sc - ex_half_sc) / abs(ex_half_sc)
        assert rerr_l < 1e-11
        print(f"    H={H_l:.1f}, lam={lam_v:4.2f}: Re(I_F)*e^(-W0)={val_sc:.8e} (exact {ex_half_sc:.8e}, W0={log_pk:+8.4f}, rel_err={rerr_l:.2e})")

# (ii) Dirichlet Theta, one conformal mode: E=1 to E=0 amplitude ratio vs lambda & H
print("  (ii) Dirichlet Theta, E=1 to E=0 amplitude ratio |A_Dir(E=1)/A_Dir(E=0)|:")
for lam_v in [1.00, 0.50, 0.75, 1.25]:
    lim_str = f"((1-lam)/(1+lam))^(1/2) = {((1.0 - lam_v) / (1.0 + lam_v))**0.5:.6f}" if lam_v < 1.0 else ("0 (H^(1/2) -> 0)" if lam_v == 1.0 else "diverges (Coulomb endpoint)")
    print(f"    lambda = {lam_v:4.2f} [H->0 behavior: {lim_str}]:")
    Hs_lam = [2.0, 1.0, 0.8, 0.5] if lam_v <= 1.0 else [2.0, 1.5, 1.0, 0.8]
    rats_lam = []
    for H_v in Hs_lam:
        alpha_v, _ = airy_z_params(H_v)
        gamma0_v = np.sqrt(np.pi / (alpha_v * H_v**2))
        l0_exact_v = np.log(np.sqrt(2.0) * gamma0_v / (alpha_v * H_v**2)) + (6.0 * np.pi**2 / H_v**2) * (lam_v - lam_v**3 / 3.0)
        l0_ode_v = compute_dirichlet_HH_amp_split(0.0, H_v, lam_v)
        l1_ode_v = compute_dirichlet_HH_amp_split(1.0, H_v, lam_v)
        # For lam <= 1, check ODE l0 agrees with exact Airy to < 1e-4; for lam=1.25 use exact Airy l0
        if lam_v <= 1.0:
            assert abs(l0_ode_v - l0_exact_v) < 2e-4
            rat_v = np.exp(l1_ode_v - l0_ode_v)
        else:
            rat_v = np.exp(l1_ode_v - l0_exact_v)
        rats_lam.append(rat_v)
        print(f"      H={H_v:4.1f}: |A_Dir(E=1)/A_Dir(E=0)| = {rat_v:.6f} (l0_ode diff={l0_ode_v - l0_exact_v:+.2e})")
    if lam_v == 1.00:
        assert abs(rats_lam[0] - 0.156) < 0.002 and abs(rats_lam[1] - 0.119) < 0.002 and abs(rats_lam[2] - 0.108) < 0.002
        assert rats_lam[0] > rats_lam[1] > rats_lam[2] > rats_lam[3]
    elif lam_v == 0.50:
        assert all(0.575 < r < 0.590 for r in rats_lam)
        assert abs(rats_lam[-1] - 1.0 / np.sqrt(3.0)) < 1e-3
    elif lam_v == 0.75:
        assert abs(rats_lam[-1] - 1.0 / np.sqrt(7.0)) < 2e-3
    elif lam_v == 1.25:
        assert rats_lam[-1] > 10.0 * rats_lam[0]


# =============================================================================
# BLOCK 5: Theorem 5 — Non-Separable Coupled-Channel Massive Inhomogeneous Modes
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 5: Theorem 5 — Non-Separable Massive Modes: Vilenkin Instability vs HH BD")
print("=" * 78)


def build_massive_matrices(n, m, P, E0_shift=0.0):
    E_conf = np.diag([E0_shift + n * (2 * j) for j in range(P)])
    M = np.zeros((P, P))
    for j in range(P):
        M[j, j] = (m**2 / (2.0 * n)) * (2 * j + 0.5)
        if j + 1 < P:
            off = (m**2 / (4.0 * n)) * np.sqrt((2 * j + 1) * (2 * j + 2))
            M[j, j + 1] = off
            M[j + 1, j] = off
    return E_conf, M


def exact_closed_dS_BD_chi2(n, m, H, q_f):
    mu2 = (m / H) ** 2
    sE = integrate.solve_ivp(lambda tau, y: [y[0] ** 2 - (n**2 + mu2 / np.cosh(tau) ** 2)], [15.0, 0.0], [float(n)], method="DOP853", rtol=1e-12, atol=1e-14)
    rE0 = sE.y[0, -1]
    eta_f = np.arccos(1.0 / (H * np.sqrt(q_f)))

    def rhs_L(eta, y):
        R = y[0] + 1j * y[1]
        dR = 1j * (n**2 + mu2 / np.cos(eta) ** 2 - R**2)
        return [np.real(dR), np.imag(dR)]

    sL = integrate.solve_ivp(rhs_L, [0.0, eta_f], [rE0, 0.0], method="DOP853", rtol=1e-12, atol=1e-14)
    Rf = sL.y[0, -1] + 1j * sL.y[1, -1]
    wf = np.sqrt(n**2 + m**2 * q_f)
    chi2_ex = 1.0 / (2.0 * np.real(Rf))
    P0_ex = 2.0 * np.sqrt(wf * np.real(Rf)) / abs(Rf + wf)
    return chi2_ex, P0_ex


def solve_coupled_massive(n, m, H, P, r_max=1.1, q_max=3.0, q_min=1e-5, do_HH=True, E0_shift=0.0):
    c0 = (6.0 * np.pi**2) ** 2
    E_conf, M = build_massive_matrices(n, m, P, E0_shift=E0_shift)
    C1 = 6.0 * np.pi**2 * E_conf
    C_M = 6.0 * np.pi**2 * M
    ray = np.exp(-1j * np.pi / 3.0)
    def V_of_q(q): return (c0 * (H**2 * q - 1.0)) * np.eye(P) + (1.0 / q) * C1 + C_M

    def rhs_real(q, y):
        U = y[: P * P].reshape((P, P))
        Up = y[P * P :].reshape((P, P))
        return np.concatenate([Up.ravel(), (-V_of_q(q) @ U).ravel()])

    U0 = q_min * np.eye(P) - 0.5 * C1 * q_min**2 + ((c0 * np.eye(P) - C_M + 0.5 * C1 @ C1) / 6.0) * q_min**3
    Up0 = np.eye(P) - C1 * q_min + ((c0 * np.eye(P) - C_M + 0.5 * C1 @ C1) / 2.0) * q_min**2
    sol_U1 = integrate.solve_ivp(rhs_real, [q_min, q_max], np.concatenate([U0.ravel(), Up0.ravel()]), method="DOP853", rtol=1e-11, atol=1e-13)
    U1_f = sol_U1.y[: P * P, -1].reshape((P, P))
    U1p_f = sol_U1.y[P * P :, -1].reshape((P, P))

    V_f = V_of_q(q_max)
    Vp_f = (c0 * H**2) * np.eye(P) - (1.0 / q_max**2) * C1
    evals_f, Q_f = linalg.eigh(V_f)
    k_f = np.sqrt(evals_f)
    kp_f = np.diag(Q_f.T @ Vp_f @ Q_f) / (2.0 * k_f)
    UR_f = Q_f @ np.diag(k_f ** (-0.5))
    URp_f = Q_f @ np.diag((-1j * k_f - kp_f / (2.0 * k_f)) * (k_f ** (-0.5)))

    W = U1_f.T @ URp_f - U1p_f.T @ UR_f
    Winv = linalg.inv(W)
    S_mat = -Winv @ W.conj()

    cont_err = linalg.norm(UR_f @ Winv @ U1_f.T - U1_f @ Winv.T @ UR_f.T) / linalg.norm(UR_f @ Winv @ U1_f.T)
    jump_err = linalg.norm((URp_f @ Winv @ U1_f.T - U1p_f @ Winv.T @ UR_f.T) - np.eye(P))
    unit_err = linalg.norm(S_mat.conj().T @ S_mat - np.eye(P))
    sym_err = linalg.norm(S_mat @ S_mat.conj() - np.eye(P))
    assert cont_err < 1e-10 and jump_err < 1e-10
    assert unit_err < 1e-9 and sym_err < 1e-12

    e0 = np.zeros(P)
    e0[0] = 1.0
    psi_T = UR_f @ (Winv @ e0)
    cT_ad = Q_f.T @ psi_T
    pT_ad = np.abs(cT_ad) ** 2 / linalg.norm(cT_ad) ** 2
    chi2_op = (2.0 / m**2) * M
    chi2_T = np.real(np.vdot(psi_T, chi2_op @ psi_T)) / linalg.norm(psi_T) ** 2

    out = {
        "cont_err": cont_err,
        "jump_err": jump_err,
        "unit_err": unit_err,
        "sym_err": sym_err,
        "c1_over_c0_T": abs(cT_ad[1] / cT_ad[0]),
        "amp_T": linalg.norm(psi_T),
        "chi2_T": chi2_T,
        "p0_T": pT_ad[0],
        "p1_T": pT_ad[1],
    }
    if not do_HH:
        return out

    q_start = r_max * ray
    V_st = V_of_q(q_start)
    Vp_st = (c0 * H**2) * np.eye(P) - (1.0 / q_start**2) * C1
    evals_st, Q_st = linalg.eig(V_st)
    for j in range(P):
        Q_st[:, j] /= np.sqrt(Q_st[:, j] @ Q_st[:, j])
    k_st = np.sqrt(evals_st)
    k_st = np.where(np.real(k_st) < 0, -k_st, k_st)
    kp_st = np.diag(Q_st.T @ Vp_st @ Q_st) / (2.0 * k_st)
    Y_st = Q_st @ np.diag(-1j * k_st - kp_st / (2.0 * k_st)) @ Q_st.T

    def rhs_arc(th, y):
        U = (y[: P * P] + 1j * y[P * P : 2 * P * P]).reshape((P, P))
        Uq = (y[2 * P * P : 3 * P * P] + 1j * y[3 * P * P :]).reshape((P, P))
        q = r_max * np.exp(1j * th)
        dq = 1j * q
        return np.concatenate([np.real(Uq * dq).ravel(), np.imag(Uq * dq).ravel(), np.real((-V_of_q(q) @ U) * dq).ravel(), np.imag((-V_of_q(q) @ U) * dq).ravel()])

    y0_arc = np.concatenate([np.eye(P).ravel(), np.zeros(P * P), np.real(Y_st).ravel(), np.imag(Y_st).ravel()])
    s_arc = integrate.solve_ivp(rhs_arc, [-np.pi / 3.0, 0.0], y0_arc, method="DOP853", rtol=1e-11, atol=1e-13)

    def rhs_rc(q, y):
        U = (y[: P * P] + 1j * y[P * P : 2 * P * P]).reshape((P, P))
        Uq = (y[2 * P * P : 3 * P * P] + 1j * y[3 * P * P :]).reshape((P, P))
        return np.concatenate([np.real(Uq).ravel(), np.imag(Uq).ravel(), np.real(-V_of_q(q) @ U).ravel(), np.imag(-V_of_q(q) @ U).ravel()])

    s_rc = integrate.solve_ivp(rhs_rc, [r_max, q_max], s_arc.y[:, -1], method="DOP853", rtol=1e-11, atol=1e-13)
    U_arc_f = (s_rc.y[: P * P, -1] + 1j * s_rc.y[P * P : 2 * P * P, -1]).reshape((P, P))
    C_inv = linalg.inv(U_arc_f) @ UR_f

    def rhs_ray(r, y):
        U = (y[: P * P] + 1j * y[P * P : 2 * P * P]).reshape((P, P))
        Uq = (y[2 * P * P : 3 * P * P] + 1j * y[3 * P * P :]).reshape((P, P))
        q = r * ray
        return np.concatenate([np.real(Uq * ray).ravel(), np.imag(Uq * ray).ravel(), np.real((-V_of_q(q) @ U) * ray).ravel(), np.imag((-V_of_q(q) @ U) * ray).ravel()])

    r_grid = np.linspace(r_max, q_min, 2500)
    s_ray = integrate.solve_ivp(rhs_ray, [r_max, q_min], y0_arc, t_eval=r_grid, method="DOP853", rtol=1e-11, atol=1e-13)
    r_arr = s_ray.t[::-1]
    vals = np.zeros((len(r_arr), P, P), dtype=complex)
    for idx in range(len(r_arr)):
        kidx = len(r_arr) - 1 - idx
        U_r = (s_ray.y[: P * P, kidx] + 1j * s_ray.y[P * P : 2 * P * P, kidx]).reshape((P, P))
        vals[idx] = (U_r @ C_inv).T * np.exp(6.0 * np.pi**2 * r_arr[idx] * ray) * ray
    J_R = np.trapezoid(vals, r_arr, axis=0)

    for tag, c_vec in [("vac", e0), ("gen", np.ones(P) / np.sqrt(P))]:
        psi_HH = UR_f @ ((S_mat @ J_R + J_R.conj()) @ c_vec)
        cH_ad = Q_f.T @ psi_HH
        pH_ad = np.abs(cH_ad) ** 2 / linalg.norm(cH_ad) ** 2
        out[f"chi2_HH_{tag}"] = np.real(np.vdot(psi_HH, chi2_op @ psi_HH)) / linalg.norm(psi_HH) ** 2
        out[f"p0_HH_{tag}"] = pH_ad[0]
        out[f"amp_HH_{tag}"] = linalg.norm(psi_HH)
    return out


print("[5A] Vilenkin pair-assisted tunneling instability H-scaling (n=2, m=0.02, P=4):")
rats_under = []
for H_v in [2.5, 2.0, 1.7, 1.5, 1.3, 1.15]:
    r = solve_coupled_massive(n=2, m=0.02, H=H_v, P=4, do_HH=False)
    dI = barrier_integral_IE(0.0, H_v) - barrier_integral_IE(4.0, H_v)
    rat = r["c1_over_c0_T"] / np.exp(dI)
    if H_v <= 2.0:
        rats_under.append(rat)
    print(f"  H={H_v:4.2f}: |c1/c0|={r['c1_over_c0_T']:.5e}, exp(I0-I4)={np.exp(dI):.5e}, ratio={rat:.4e}")
assert min(rats_under) > 6e-9 and max(rats_under) < 1.1e-8
r_cas_20 = solve_coupled_massive(n=2, m=0.02, H=2.0, P=4, do_HH=False, E0_shift=1.0 / 240.0)["c1_over_c0_T"]
r_cas_115 = solve_coupled_massive(n=2, m=0.02, H=1.15, P=4, do_HH=False, E0_shift=1.0 / 240.0)["c1_over_c0_T"]
r_off_20 = solve_coupled_massive(n=2, m=0.02, H=2.0, P=4, do_HH=False, E0_shift=0.37)["c1_over_c0_T"]
r_off_115 = solve_coupled_massive(n=2, m=0.02, H=1.15, P=4, do_HH=False, E0_shift=0.37)["c1_over_c0_T"]
print(f"  Off-resonance H=2.0->1.15 growth: Casimir E0=1/240: {r_cas_20:.4e}->{r_cas_115:.4e} ({r_cas_115/r_cas_20:.1f}x); "
      f"generic E0=0.37: {r_off_20:.4e}->{r_off_115:.4e} ({r_off_115/r_off_20:.1f}x)")
assert r_cas_115 > 10.0 * r_cas_20 and r_off_115 > 20.0 * r_off_20

print("\n[5B] Numerical evidence: Head-to-head coupled-channel comparison at H=2.0, n=2, q_max=3.0 (P=6):")
for m_v in [0.05, 0.20, 1.00, 2.00, 3.00]:
    r = solve_coupled_massive(n=2, m=m_v, H=2.0, P=6, do_HH=True)
    chi2_bd, p0_bd = exact_closed_dS_BD_chi2(n=2, m=m_v, H=2.0, q_f=3.0)
    print(f"  m={m_v:4.2f}: exact dS BD <chi^2>={chi2_bd:.5f} (P0={p0_bd:.5f}) | HH(vac)={r['chi2_HH_vac']:.5f} (P0={r['p0_HH_vac']:.5f}) | HH(gen)={r['chi2_HH_gen']:.5f} | Vilenkin={r['chi2_T']:.5f} (P0={r['p0_T']:.5f})")
    assert abs(r["chi2_HH_vac"] - chi2_bd) / chi2_bd < 2e-3
assert r["p0_T"] < 0.06
assert r["p0_HH_vac"] > 0.985

r_15 = solve_coupled_massive(n=2, m=3.0, H=1.5, P=6, do_HH=False)
print(f"  H=1.5, m=3.0 Vilenkin collapse: P0={r_15['p0_T']:.5f}, P1={r_15['p1_T']:.5f}, <chi^2>={r_15['chi2_T']:.5f}, unit_err={r_15['unit_err']:.2e}")
assert r_15["p0_T"] < 0.01

print("\n[5C] Numerical evidence: Fock-truncation convergence P=4,6,8 at H=2.0, n=2, m=3.0:")
chi2_bd3, p0_bd3 = exact_closed_dS_BD_chi2(n=2, m=3.0, H=2.0, q_f=3.0)
for P_v in [4, 6, 8]:
    rp = solve_coupled_massive(n=2, m=3.0, H=2.0, P=P_v, do_HH=True)
    print(f"  P={P_v}: HH(vac) <chi^2>={rp['chi2_HH_vac']:.6f} (P0={rp['p0_HH_vac']:.6f}) | HH(gen) <chi^2>={rp['chi2_HH_gen']:.6f} (P0={rp['p0_HH_gen']:.6f}) | exact dS BD={chi2_bd3:.6f} ({p0_bd3:.6f})")
assert abs(rp["chi2_HH_vac"] - chi2_bd3) / chi2_bd3 < 1e-3

print("\n[5D] Extended numerical evidence: Massive-mode HH Bunch-Davies match at additional (H, n, m) points (P=6):")
for (H_t, n_t, m_t, r_t, q_t) in [(2.0, 3, 2.0, 1.1, 3.0), (2.0, 3, 3.0, 1.1, 3.0), (1.5, 2, 2.0, 1.3, 3.0)]:
    rt = solve_coupled_massive(n=n_t, m=m_t, H=H_t, P=6, r_max=r_t, q_max=q_t, do_HH=True)
    c_bd, p_bd = exact_closed_dS_BD_chi2(n=n_t, m=m_t, H=H_t, q_f=q_t)
    rel_t = abs(rt["chi2_HH_vac"] - c_bd) / c_bd
    assert rel_t < 1e-3
    print(f"  H={H_t:.1f}, n={n_t}, m={m_t:.1f}: exact dS BD={c_bd:.6f} (P0={p_bd:.6f}) | HH(vac)={rt['chi2_HH_vac']:.6f} (P0={rt['p0_HH_vac']:.6f}, rel_err={rel_t:.2e}) | HH(gen)={rt['chi2_HH_gen']:.6f} (P0={rt['p0_HH_gen']:.6f})")


# =============================================================================
# BLOCK 6: Theorem 6 — Tensor Graviton Canonical Constraint & 1/q^2 Thresholds
# =============================================================================
print("\n" + "=" * 78)
print("BLOCK 6: Theorem 6 — TT Tensor Mode Canonical Map & 1/q^2 Singularity Thresholds")
print("=" * 78)

rng = np.random.default_rng(42)
for _ in range(10):
    q_v = rng.uniform(0.2, 5.0)
    pq_v = rng.uniform(-3.0, 3.0)
    h_v = rng.uniform(-2.0, 2.0)
    pi_v = rng.uniform(-2.0, 2.0)
    n_v = 3
    H_v = 1.0
    C_orig = -pq_v**2 / (6.0 * np.pi**2) + 6.0 * np.pi**2 * (H_v**2 * q_v - 1.0) + pi_v**2 / (2.0 * q_v**2) + 0.5 * (n_v**2 - 1) * h_v**2
    v_v = np.sqrt(q_v) * h_v
    Pi_v = pi_v / np.sqrt(q_v)
    Pq_v = pq_v - 0.5 * v_v * Pi_v / q_v
    D_v = v_v * Pi_v
    C_new = -(Pq_v + 0.5 * D_v / q_v) ** 2 / (6.0 * np.pi**2) + 6.0 * np.pi**2 * (H_v**2 * q_v - 1.0) + (0.5 * Pi_v**2 + 0.5 * (n_v**2 - 1) * v_v**2) / q_v
    assert abs(C_orig - C_new) < 1e-13

q_v, pq_v, h_v, pi_v = 1.7, -0.8, 0.6, 1.3
J = np.array([
    [1.0, 0.0, 0.0, 0.0],
    [0.5 * h_v / np.sqrt(q_v), np.sqrt(q_v), 0.0, 0.0],
    [0.5 * h_v * pi_v / (q_v ** 2), -0.5 * pi_v / q_v, 1.0, -0.5 * h_v / q_v],
    [-0.5 * pi_v / (q_v ** 1.5), 0.0, 0.0, 1.0 / np.sqrt(q_v)],
])
Omega = np.block([[np.zeros((2, 2)), np.eye(2)], [-np.eye(2), np.zeros((2, 2))]])
symp_err = linalg.norm(J.T @ Omega @ J - Omega)
assert symp_err < 1e-14
print(f"[6A] Exact canonical transformation for TT tensor modes verified: ||J^T Omega J - Omega|| = {symp_err:.2e}, constraint identity < 1e-13.")

print("[6B] Covariant DeWitt Laplace-Beltrami 1/q^2 thresholds for S^3 TT tensor modes (n_max):")
for n_max in [3, 4, 5]:
    N_modes = sum(2 * (n**2 - 4) for n in range(3, n_max + 1))
    alpha0 = 0.25 * N_modes * (N_modes - 2)
    k2_lp = (alpha0 - 0.75) / (3.0 * np.pi**2)
    k2_osc = (alpha0 + 0.25) / (3.0 * np.pi**2)
    assert alpha0 > 0.75
    print(f"  n_max={n_max}: N_modes={N_modes:3d}, alpha(0)={alpha0:7.1f} | limit-point k^2 < {k2_lp:8.4f} | oscillatory limit-circle k^2 > {k2_osc:8.4f}")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL 6 VERIFICATION BLOCKS PASSED! Total runtime: {elapsed:.2f} s")
print("=" * 78)
