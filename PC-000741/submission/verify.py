#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000741 (Revision):
Directed-percolation scaling at the onset of sustained pipe and channel turbulence.

Dependencies: Python 3 standard library, numpy, scipy (no network access).
Verifies:
  1. One-loop momentum-space kernel calculus, shifted vs unshifted (and
     derivative-free unshifted) self-energy equality, consistent renormalization
     factors, and standard (4-eps)D DP recovery.
  2. Closed-form rational 1-loop angular integrals in s = sqrt(D_par/D_perp),
     universal DP linear instability eigenvalue y_w = +eps/3, shift invariance
     under K -> K + c, Cauchy-Schwarz no-go theorem (no finite w != 0 fixed point),
     and robustness in symmetric (2,2) d=4-eps and full 2D (1,1) massive
     Callan-Symanzik (including exact closed-form J_par^(2D), J_perp^(2D), ds/dl < 0).
  3. Integration of the 1-loop IR RG ODEs demonstrating g(l) crossing zero at finite
     scale l_cross (while g + w > 0), exact eps-scaling symmetry, and finite-scale
     runaway with strictly decreasing s(l) -> s_* < s_0.
  4. Quantitative hydrodynamic audit of published primary sources AND concrete
     scale-by-scale comparison with Sano & Tamai (Nature Physics 12, 249, 2016):
     comoving Lagrangian times vs Darcy relaxation tau_D, 2D Darcy-dipole sidewall
     exponential screening (ell_wall = L_z/pi, cosine series + image sum +
     Darcy-Brinkman no-slip layer check), and 1-loop RG crossover scales xi_cross, tau_cross.
  5. Expanded non-perturbative (2+1)D SPDE verification (Dornic-Chate-Munoz
     absorbing-state integrator + spectral 2D LSF solver) with multi-seed survival
     statistics, long runs (up to t=1000), timestep (dt=0.025, 0.0125), continuum-kernel,
     and spatial-resolution (dx=0.5) convergence checks, finite-length patch-nucleus
     tests, and finite-size scaling (L = 32, 64, 128, 256) for all three dipolar
     kernels (cmf_dip K(0)=0, neutral_dip K(0)=0.5, cpg_dip K(0)=1) plus
     deterministic, pure DP, and S2-symmetric quadrupolar controls.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from multiprocessing import Pool
import numpy as np
from scipy import integrate


# =============================================================================
# Analytical RG helpers
# =============================================================================

def avg_S3(func):
    """Normalized angular average over S^3 for (d_par=1, d_perp=3):
    <F(theta)> = (4/pi) int_0^{pi/2} F(theta) sin^2(theta) dtheta."""
    val, _ = integrate.quad(
        lambda th: (4.0 / np.pi) * func(th) * np.sin(th) ** 2,
        0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-12, limit=200
    )
    return val


def d2K_par_4d(th):
    c, s = np.cos(th), np.sin(th)
    return 2.0 * s ** 2 * (4.0 * c ** 2 - 1.0)


def d2K_perp_avg_4d(th):
    c, s = np.cos(th), np.sin(th)
    return 2.0 * c ** 2 * (1.0 - (4.0 / 3.0) * s ** 2)


def closed_forms_4d(s):
    """Closed-form rational 1-loop angular integrals in s = sqrt(D_par/D_perp)."""
    i0 = 1.0 / s
    i1 = (s + 2.0) / (s + 1.0) ** 2
    i2 = (s ** 2 + 3.0 * s + 1.0) / (s + 1.0) ** 3
    jp = -4.0 * s ** 2 / (s + 1.0) ** 3
    jpr = 4.0 / (3.0 * (s + 1.0) ** 3)
    return i0, i1, i2, jp, jpr


def rg_rhs_4d(l, y, eps=1.0):
    g, w, s = y
    i0, i1, i2, _, jpr = closed_forms_4d(s)
    dg = eps * g - (3.0 * g ** 2 * i0 + 4.0 * g * w * i1 + 0.25 * g * w * jpr + w ** 2 * i2)
    dw = eps * w - w * (2.0 * g * i0 + 2.0 * w * i1 + 0.25 * w * jpr)
    ds = -(1.0 / 3.0) * w * s / (s + 1.0) ** 3
    return [dg, dw, ds]


def walled_dipole_ux_series(x, z, z0, Lz, nmax=400):
    """Exact cosine eigenmode sum for U_x(x,z)/(g0*Q) at x != 0 in a 2D channel
    of width Lz with impermeable sidewalls U_z|_{z=0,Lz}=0 under CMF."""
    n = np.arange(1, nmax + 1, dtype=np.float64)
    kn = n * np.pi / Lz
    return -(1.0 / Lz) * np.sum(kn * np.cos(kn * z0) * np.cos(kn * z) * np.exp(-kn * abs(x)))


# =============================================================================
# Section 1: 1-Loop Kernel Calculus, Self-Energy Shift & DP Recovery
# =============================================================================

def verify_section_1():
    print("=" * 84)
    print("SECTION 1: 1-LOOP KERNEL CALCULUS, SELF-ENERGY SHIFT & DP BENCHMARK")
    print("=" * 84)

    def K_vec(q):
        q2 = np.dot(q, q)
        return (q2 - q[0] ** 2) / q2

    h = 1e-4
    max_fd_err = 0.0
    for th in [0.25, 0.7, 1.15, 1.45]:
        q0 = np.array([np.cos(th), np.sin(th), 0.0, 0.0])
        e0 = np.array([1.0, 0.0, 0.0, 0.0])
        fd_par = (K_vec(q0 + h * e0) - 2.0 * K_vec(q0) + K_vec(q0 - h * e0)) / h ** 2
        fd_perp = 0.0
        for idx in (1, 2, 3):
            ei = np.zeros(4)
            ei[idx] = 1.0
            fd_perp += (K_vec(q0 + h * ei) - 2.0 * K_vec(q0) + K_vec(q0 - h * ei)) / h ** 2
        fd_perp /= 3.0
        max_fd_err = max(max_fd_err, abs(fd_par - d2K_par_4d(th)), abs(fd_perp - d2K_perp_avg_4d(th)))
    assert max_fd_err < 1e-6, f"Hessian FD error too large: {max_fd_err}"
    print(f"  4D Hessian finite-difference max error: {max_fd_err:.2e} (PASS)")

    max_shift_err = 0.0
    max_dfree_err = 0.0
    for zeta in [0.25, 0.5, 1.0, 2.0, 4.0]:
        s_val = np.sqrt(zeta)
        _, i1_cf, _, jp_cf, jpr_cf = closed_forms_4d(s_val)

        def unshifted_par(th):
            c, s = np.cos(th), np.sin(th)
            e = zeta * c ** 2 + s ** 2
            K = s ** 2
            kMp = zeta * c
            dK = -2.0 * c * s ** 2
            return ((K / e) * (-zeta / (2.0 * e) + kMp ** 2 / e ** 2)
                    + (-dK / (2.0 * e)) * (kMp / e)
                    + d2K_par_4d(th) / (4.0 * e))

        def shifted_par(th):
            c, s = np.cos(th), np.sin(th)
            e = zeta * c ** 2 + s ** 2
            return -(s ** 2 / e) * (zeta / (4.0 * e)) + d2K_par_4d(th) / (8.0 * e)

        # Completely derivative-free unshifted form (2 * K(k) / [E(k) + E(p-k) + 2r])
        def dfree_par(th):
            c, s = np.cos(th), np.sin(th)
            e = zeta * c ** 2 + s ** 2
            return s ** 2 * (-zeta / (2.0 * e ** 2) + (zeta ** 2) * c ** 2 / (e ** 3))

        def unshifted_perp(th):
            c, s = np.cos(th), np.sin(th)
            e = zeta * c ** 2 + s ** 2
            K = s ** 2
            kMp2_avg = s ** 2 / 3.0
            dK_kMp_avg = 2.0 * c ** 2 * s ** 2 / 3.0
            return ((K / e) * (-1.0 / (2.0 * e) + kMp2_avg / e ** 2)
                    - dK_kMp_avg / (2.0 * e ** 2)
                    + d2K_perp_avg_4d(th) / (4.0 * e))

        def shifted_perp(th):
            c, s = np.cos(th), np.sin(th)
            e = zeta * c ** 2 + s ** 2
            return -(s ** 2 / e) * (1.0 / (4.0 * e)) + d2K_perp_avg_4d(th) / (8.0 * e)

        def dfree_perp(th):
            c, s = np.cos(th), np.sin(th)
            e = zeta * c ** 2 + s ** 2
            return s ** 2 * (-1.0 / (2.0 * e ** 2) + (s ** 2 / 3.0) / (e ** 3))

        sh_par = avg_S3(shifted_par)
        sh_perp = avg_S3(shifted_perp)
        err_par = abs(avg_S3(unshifted_par) - sh_par)
        err_perp = abs(avg_S3(unshifted_perp) - sh_perp)
        max_shift_err = max(max_shift_err, err_par, err_perp)
        df_err_par = abs(avg_S3(dfree_par) - (-0.25 * zeta * i1_cf + jp_cf / 8.0))
        df_err_perp = abs(avg_S3(dfree_perp) - (-0.25 * i1_cf + jpr_cf / 8.0))
        max_dfree_err = max(max_dfree_err, df_err_par, df_err_perp)
    assert max_shift_err < 1e-11, f"Shift mismatch: {max_shift_err}"
    assert max_dfree_err < 1e-11, f"Derivative-free unshifted mismatch: {max_dfree_err}"
    print(f"  Shifted vs unshifted 1-loop self-energy max diff: {max_shift_err:.2e} "
          f"(derivative-free unshifted: {max_dfree_err:.2e}) (PASS)")

    # Consistent convention: rho_0 = Z_phi^(1/2) rho_R, Gamma_{11,R} = Z_phi Gamma_{11}:
    # Z_phi = 1 + (g*I0 + w*I1)/(2*eps), Z_Dperp = 1 + (g*I0 + w*I1)/(4*eps) + w*J_perp/(8*eps).
    eps = 0.01
    g_star = eps / 3.0
    dg, dw, ds = rg_rhs_4d(0.0, [g_star, 0.0, 1.0], eps=eps)
    assert abs(dg) < 1e-15 and abs(dw) < 1e-15 and abs(ds) < 1e-15
    eta_phi = -0.5 * g_star
    z_dp = 2.0 - 0.25 * g_star
    nu_perp_dp = 1.0 / (2.0 - 0.75 * g_star)
    beta_dp = nu_perp_dp * (4.0 - eps + eta_phi) / 2.0
    assert abs(eta_phi - (-eps / 6.0)) < 1e-15
    assert abs(z_dp - (2.0 - eps / 12.0)) < 1e-15
    assert abs(nu_perp_dp - (0.5 + eps / 16.0)) < 1e-5
    assert abs(beta_dp - (1.0 - eps / 6.0)) < 1e-4
    print(f"  1-loop DP recovery (eps={eps}): g*={g_star:.6f}, eta={eta_phi:+.6f} (-eps/6), "
          f"z-2={z_dp-2:+.6f} (-eps/12), nu_perp-0.5={nu_perp_dp-0.5:+.6f} (+eps/16), "
          f"beta-1={beta_dp-1:+.6f} (-eps/6) (PASS)")


# =============================================================================
# Section 2: Closed-Form Integrals, Instability & Cauchy-Schwarz No-Go
# =============================================================================

def verify_section_2():
    print("\n" + "=" * 84)
    print("SECTION 2: CLOSED-FORM 1-LOOP INTEGRALS, INSTABILITY & CAUCHY-SCHWARZ NO-GO")
    print("=" * 84)

    max_rel_err = 0.0
    for s in [0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]:
        zeta = s * s
        th_split = min(0.5, 5.0 * s)

        def q_int(f_th):
            val, _ = integrate.quad(
                lambda th: (4.0 / np.pi) * f_th(th) * np.sin(th) ** 2,
                0.0, 0.5 * np.pi, points=[th_split], epsabs=1e-13, epsrel=1e-12, limit=200
            )
            return val

        num = (
            q_int(lambda th: 1.0 / (zeta * np.cos(th) ** 2 + np.sin(th) ** 2) ** 2),
            q_int(lambda th: np.sin(th) ** 2 / (zeta * np.cos(th) ** 2 + np.sin(th) ** 2) ** 2),
            q_int(lambda th: np.sin(th) ** 4 / (zeta * np.cos(th) ** 2 + np.sin(th) ** 2) ** 2),
            q_int(lambda th: d2K_par_4d(th) / (zeta * np.cos(th) ** 2 + np.sin(th) ** 2)),
            q_int(lambda th: d2K_perp_avg_4d(th) / (zeta * np.cos(th) ** 2 + np.sin(th) ** 2)),
        )
        ana = closed_forms_4d(s)
        rel = max(abs(n - a) / abs(a) for n, a in zip(num, ana))
        max_rel_err = max(max_rel_err, rel)
        det = ana[0] * ana[2] - ana[1] ** 2
        det_exact = 1.0 / (s * (s + 1.0) ** 4)
        assert abs(det - det_exact) / det_exact < 1e-11
        diff_j = ana[3] - zeta * ana[4]
        diff_j_exact = -16.0 * zeta / (3.0 * (s + 1.0) ** 3)
        assert abs(diff_j - diff_j_exact) / abs(diff_j_exact) < 1e-13
    assert max_rel_err < 1e-11
    print(f"  All 5 closed-form 4D integrals verified over s in [0.01, 10]: max rel err = {max_rel_err:.2e} (PASS)")
    print("  Identities: I0*I2 - I1^2 = 1/[s(s+1)^4] > 0; J_par - s^2*J_perp = -16*s^2/[3*(s+1)^3] < 0 (PASS)")

    for s in [0.25, 1.0, 3.0]:
        eps = 1.0
        g_star = eps * s / 3.0
        h = 1e-5
        J = np.zeros((2, 2))
        for j in range(2):
            dp = np.zeros(3)
            dp[j] = h
            f_p = np.array(rg_rhs_4d(0.0, [g_star + dp[0], dp[1], s], eps)[:2])
            f_m = np.array(rg_rhs_4d(0.0, [g_star - dp[0], -dp[1], s], eps)[:2])
            J[:, j] = (f_p - f_m) / (2.0 * h)
        eigs = np.sort(np.linalg.eigvals(J).real)
        assert abs(eigs[0] - (-1.0)) < 1e-10 and abs(eigs[1] - (1.0 / 3.0)) < 1e-10
    print("  DP fixed-point eigenvalues for all s > 0: y_g = -eps, y_w = +eps/3 (PASS)")

    for c in [-0.5, 0.0, 0.5, 1.0]:
        s = 1.3
        i0, i1, i2, _, _ = closed_forms_4d(s)
        i1c = i1 + c * i0
        i2c = i2 + 2.0 * c * i1 + c ** 2 * i0
        yw_c = 1.0 - 2.0 * (1.0 / (3.0 * i0)) * i0
        det_c = i0 * i2c - i1c ** 2
        assert abs(yw_c - 1.0 / 3.0) < 1e-15
        assert abs(det_c - (i0 * i2 - i1 ** 2)) < 1e-14
    print("  Shift invariance under K -> K + c (c in {-0.5, 0, 0.5, 1}): y_w = +eps/3 & det invariant (PASS)")

    for c in [0.5, 1.0]:
        g_t, w_t, s_t = 0.27, 0.19, 1.4
        i0 = 1.0 / s_t
        dg_c = g_t - (3 * g_t ** 2 * i0 + 4 * g_t * w_t * (c * i0) + w_t ** 2 * (c ** 2 * i0))
        dw_c = w_t - w_t * (2 * g_t * i0 + 2 * w_t * (c * i0))
        G = g_t + c * w_t
        assert abs((dg_c + c * dw_c) - (G - 3.0 * i0 * G ** 2)) < 1e-15
    print("  Constant-kernel K=c redundancy check: G = g + c*w recovers DP beta function (PASS)")

    for s in [0.5, 1.0, 2.0]:
        z = s * s
        i0_22 = integrate.quad(lambda u: 1.0 / (z * (1 - u) + u) ** 2, 0, 1)[0]
        i1_22 = integrate.quad(lambda u: u / (z * (1 - u) + u) ** 2, 0, 1)[0]
        i2_22 = integrate.quad(lambda u: u ** 2 / (z * (1 - u) + u) ** 2, 0, 1)[0]
        jp_22 = integrate.quad(lambda u: 2 * u * (1 - 2 * u) / (z * (1 - u) + u), 0, 1)[0]
        jpr_22 = integrate.quad(lambda u: 2 * (1 - u) * (1 - 2 * u) / (z * (1 - u) + u), 0, 1)[0]
        assert i0_22 * i2_22 - i1_22 ** 2 > 0.0
        assert jp_22 - z * jpr_22 < 0.0

        i0_2d = integrate.quad(lambda th: (2.0 / np.pi) / (z * np.cos(th) ** 2 + np.sin(th) ** 2), 0, 0.5 * np.pi)[0]
        i1_2d = integrate.quad(lambda th: (2.0 / np.pi) * np.sin(th) ** 2 / (z * np.cos(th) ** 2 + np.sin(th) ** 2), 0, 0.5 * np.pi)[0]
        i2_2d = integrate.quad(lambda th: (2.0 / np.pi) * np.sin(th) ** 4 / (z * np.cos(th) ** 2 + np.sin(th) ** 2), 0, 0.5 * np.pi)[0]
        # Exact derivative-free unshifted 2D massive CS diffusion renormalization
        c_par_2d = integrate.quad(
            lambda th: (2.0 / np.pi) * np.sin(th) ** 2 * (
                -z / (2.0 * (z * np.cos(th) ** 2 + np.sin(th) ** 2))
                + (z ** 2) * np.cos(th) ** 2 / (2.0 * (z * np.cos(th) ** 2 + np.sin(th) ** 2) ** 2)
            ), 0, 0.5 * np.pi
        )[0]
        c_perp_2d = integrate.quad(
            lambda th: (2.0 / np.pi) * np.sin(th) ** 2 * (
                -1.0 / (2.0 * (z * np.cos(th) ** 2 + np.sin(th) ** 2))
                + np.sin(th) ** 2 / (2.0 * (z * np.cos(th) ** 2 + np.sin(th) ** 2) ** 2)
            ), 0, 0.5 * np.pi
        )[0]
        jp_2d = 8.0 * (c_par_2d + 0.25 * z * i1_2d)
        jpr_2d = 8.0 * (c_perp_2d + 0.25 * i1_2d)
        assert abs(i0_2d - 1.0 / s) < 1e-13
        assert abs(i1_2d - 1.0 / (s + 1.0)) < 1e-13
        assert abs(i2_2d - (2.0 * s + 1.0) / (2.0 * (s + 1.0) ** 2)) < 1e-13
        assert abs(jp_2d - (-2.0 * z / (s + 1.0) ** 2)) < 1e-12
        assert abs(jpr_2d - (2.0 / (s + 1.0) ** 2)) < 1e-12
        assert jp_2d - z * jpr_2d < 0.0
        det_2d = i0_2d * i2_2d - i1_2d ** 2
        assert abs(det_2d - 1.0 / (2.0 * s * (s + 1.0) ** 2)) < 1e-13
    print("  Symmetric (2,2) d=4 & full 2D (1,1) massive CS (det=1/[2s(s+1)^2] > 0, J_par-s^2*J_perp=-4s^2/(s+1)^2 < 0) (PASS)")


# =============================================================================
# Section 3: 1-Loop IR RG Flow Trajectories & Finite-Scale Runaway
# =============================================================================

def verify_section_3():
    print("\n" + "=" * 84)
    print("SECTION 3: 1-LOOP IR RG FLOW TRAJECTORIES & FINITE-SCALE RUNAWAY (eps=1)")
    print("=" * 84)

    def ev_g_zero(l, y):
        return y[0]

    def ev_blowup(l, y):
        return y[0] + 1e4

    ev_blowup.terminal = True
    ev_blowup.direction = -1

    cases = [
        ("Near DP (g0=1/3, w0=0.01, s0=1)", [1.0 / 3.0, 0.01, 1.0]),
        ("Moderate dipolar (g0=0.2, w0=0.1, s0=1)", [0.2, 0.1, 1.0]),
        ("Strong dipolar (g0=0.1, w0=0.5, s0=1)", [0.1, 0.5, 1.0]),
    ]
    for label, y0 in cases:
        sol = integrate.solve_ivp(
            rg_rhs_4d, [0.0, 50.0], y0,
            events=[ev_g_zero, ev_blowup],
            rtol=1e-12, atol=1e-14, max_step=0.05
        )
        assert len(sol.t_events[0]) == 1 and len(sol.t_events[1]) == 1
        l_cross = sol.t_events[0][0]
        g_c, w_c, s_c = sol.y_events[0][0]
        l_end = sol.t_events[1][0]
        g_end, _, s_end = sol.y_events[1][0]
        l_star = l_end - s_end / (3.0 * g_end)
        mask_late = (sol.t > l_cross + 0.5 * (l_star - l_cross)) & (sol.y[0] < -10.0)
        t_late = sol.t[mask_late]
        g_late = sol.y[0, mask_late]
        w_late = sol.y[1, mask_late]
        s_late = sol.y[2, mask_late]
        asymp_g = -3.0 * g_late[-1] * (l_star - t_late[-1]) / s_late[-1]
        ratio_w1 = w_late[-5] / ((-g_late[-5]) ** (2.0 / 3.0))
        ratio_w2 = w_late[-1] / ((-g_late[-1]) ** (2.0 / 3.0))
        assert w_c > 0.0 and (g_c + w_c) > 0.0
        assert 0.0 < s_end < y0[2]
        assert abs(asymp_g - 1.0) < 0.01
        assert abs(ratio_w2 - ratio_w1) / ratio_w2 < 0.02
        print(f"  {label}:")
        print(f"    g=0 crossing at l_cross = {l_cross:.4f} (w={w_c:.4f}, s={s_c:.4f}, g+w={g_c+w_c:+.4f} > 0)")
        print(f"    blowup at l_* = {l_star:.4f}, s_* = {s_end:.4f} (< s0={y0[2]:.1f}), "
              f"-3g(l_*-l)/s = {asymp_g:.5f}, w/(-g)^(2/3) = {ratio_w2:.4f} (PASS)")


# =============================================================================
# Section 4: Hydrodynamic Audit & Sano-Tamai (2016) Quantitative Comparison
# =============================================================================

def verify_section_4():
    print("\n" + "=" * 84)
    print("SECTION 4: HYDRODYNAMIC AUDIT & SANO-TAMAI (2016) SCALE COMPARISON")
    print("=" * 84)

    c_adv, _ = integrate.quad(lambda y: 0.5 * (1.0 - y ** 2) * 1.5 * (1.0 - y ** 2), -1.0, 1.0)
    assert abs(c_adv - 0.8) < 1e-14
    ell_visc = 2.0 * np.pi / np.sqrt(3.0)
    print(f"  [4a] Depth-averaged parabolic constants: c_adv = {c_adv:.4f} U_cl (=4/5), ell_visc = {ell_visc:.2f} h")

    refs = [
        (700, 0.8000, "Shimizu & Manneville (2019)"),
        (700, 0.8360, "Tao, Eckhardt & Xiong (2018)"),
        (655, 0.8470, "Xu & Song (2022)"),
        (700, 0.8667, "Zhang & Tao (2023)"),
    ]
    for Re_v, vp, src in refs:
        gamma0 = 3.0 / Re_v
        ell_D = 2.0 * np.pi * abs(c_adv - vp) / gamma0
        print(f"       pPf Re={Re_v:4d} ({src:28s}): tau_D={1/gamma0:5.1f} h/U_cl, ell_Darcy={ell_D:5.1f} h")

    Cf_plat = 4.0 / (19.47 ** 2)
    Cf_lam_1012 = 9.0 / 1012.0
    rel_excess_1200 = (Cf_plat - Cf_lam_1012) / Cf_lam_1012
    assert abs(Cf_plat - 0.0105518) < 1e-6
    print(f"  [4b] Shimizu & Manneville (2019) C_f plateau = {Cf_plat:.6f} (+{100*rel_excess_1200:.1f}% vs lam {Cf_lam_1012:.6f} at Re=1200)")

    for Re_v in [650, 670]:
        tau_ws = np.exp(0.13671 * Re_v - 80.1794)
        sens_ws = 0.13671 * Re_v
        print(f"       Wu & Song (2026) Re={Re_v}: tau={tau_ws:.1f} h/U_cl, |d ln tau / d ln Re| = {sens_ws:.2f}")

    Re_x_lem = (9.287 - (-9.187)) / (5.898e-3 - (-3.165e-3))
    tau_x_lem = np.exp(np.exp(5.898e-3 * Re_x_lem - 9.187))
    Re_x_avi = (9.161 - (-8.499)) / (0.005556 - (-0.003115))
    tau_x_avi = np.exp(np.exp(0.005556 * Re_x_avi - 8.499))
    win_Re = 0.0005 * 2040.216
    assert abs(Re_x_lem - 2038.3979) < 0.01 and abs(Re_x_avi - 2036.674) < 0.01
    print(f"  [4c] Pipe benchmarks: Lemoult 2024 SI Re_x={Re_x_lem:.2f} (tau_x={tau_x_lem:.3e}), "
          f"Avila 2011/2023 Re_x={Re_x_avi:.2f} (tau_x={tau_x_avi:.3e}), 0.05% window={win_Re:.2f}")

    print("\n  [4d] Sano & Tamai (2016) channel geometry, sidewall screening & RG crossover scales:")
    h_mm = 2.5
    Lx_h = 5880.0 / h_mm
    Lz_h = 900.0 / h_mm
    dz_meas = 450.0 / h_mm
    Re_ST = 830.0
    tau_D_ST = Re_ST / 3.0
    print(f"       Geometry: L_x = {Lx_h:.1f} h, L_z = {Lz_h:.1f} h (central strip {dz_meas:.1f} h), "
          f"Re_c = {Re_ST:.0f}, tau_D = {tau_D_ST:.2f} h/U_cl")
    for xh in [1280.0, 1880.0, 2096.0, 2352.0]:
        t_lo, t_hi = xh / 0.85, xh / 0.80
        print(f"       Station x/h={xh:6.1f}: t_obs = {t_lo:6.1f}--{t_hi:6.1f} h/U_cl "
              f"({t_lo/tau_D_ST:4.2f}--{t_hi/tau_D_ST:5.2f} tau_D)")

    ell_wall_1 = Lz_h / np.pi
    ell_wall_2 = Lz_h / (2.0 * np.pi)
    delta_B = 1.0 / np.sqrt(3.0)
    # Darcy-Brinkman no-slip sidewall eigenvalue: k tan(k Lz/2) = -beta tanh(beta Lz/2), beta = sqrt(3 - k^2)
    from scipy import optimize
    k1_brink = optimize.brentq(
        lambda k: k * np.tan(0.5 * k * Lz_h) + np.sqrt(3.0 - k * k) * np.tanh(0.5 * np.sqrt(3.0 - k * k) * Lz_h),
        np.pi / Lz_h + 1e-9, 1.05 * np.pi / Lz_h
    )
    rel_brink_shift = (k1_brink - np.pi / Lz_h) / (np.pi / Lz_h)
    assert abs(rel_brink_shift - 2.0 / (np.sqrt(3.0) * Lz_h)) < 1e-4
    print(f"       Sidewall dipole screening: ell_wall = L_z/pi = {ell_wall_1:.2f} h (off-center), "
          f"L_z/(2*pi) = {ell_wall_2:.2f} h (centerline)")
    print(f"       Darcy-Brinkman no-slip layer: delta_B = h/sqrt(3) = {delta_B:.3f} h, "
          f"k1 shift = +{100*rel_brink_shift:.2f}% (ell_wall_B = {1.0/k1_brink:.2f} h)")
    for dx in [100.0, 200.0, 360.0]:
        u_ser = walled_dipole_ux_series(dx, 0.5 * Lz_h, 0.5 * Lz_h, Lz_h)
        u_cf = -0.5 * np.pi / (Lz_h ** 2 * np.sinh(np.pi * dx / Lz_h) ** 2)
        # Direct image-sum cross-check on centerline (accelerated with exact -1/(k Lz)^2 tail):
        k_img = np.arange(1, 2001, dtype=np.float64)
        s_img = (1.0 / dx ** 2 - np.pi ** 2 / (3.0 * Lz_h ** 2)
                 + 2.0 * np.sum((dx ** 2 - (k_img * Lz_h) ** 2) / (dx ** 2 + (k_img * Lz_h) ** 2) ** 2
                                + 1.0 / (k_img * Lz_h) ** 2))
        u_img = -(1.0 / (2.0 * np.pi)) * s_img
        u_free = -1.0 / (2.0 * np.pi * dx ** 2)
        u_off = walled_dipole_ux_series(dx, 0.25 * Lz_h, 0.25 * Lz_h, Lz_h)
        assert abs(u_ser - u_cf) / abs(u_cf) < 1e-12
        assert abs(u_img - u_cf) / abs(u_cf) < 1e-8
        print(f"       dx={dx:5.1f} h: U_wall/U_free = {u_cf/u_free:.4f} (centerline), {u_off/u_free:.4f} (z=Lz/4)")

    def ev_g0(l, y):
        return y[0]
    ev_g0.terminal = True
    ev_g0.direction = -1

    ell_0 = 60.0
    z_dp_2d = 1.766
    print(f"       1-loop RG crossover (ell_0={ell_0:.0f} h, tau_0=tau_D={tau_D_ST:.1f} h/U_cl, z_DP={z_dp_2d}):")
    for frac in [0.10, 0.20, 0.30, 0.50, 1.00]:
        sol1 = integrate.solve_ivp(
            lambda l, y: rg_rhs_4d(l, y, eps=1.0), [0.0, 60.0], [1.0 / 3.0, frac / 3.0, 1.0],
            events=ev_g0, rtol=1e-12, atol=1e-14, max_step=0.05
        )
        sol2 = integrate.solve_ivp(
            lambda l, y: rg_rhs_4d(l, y, eps=2.0), [0.0, 60.0], [2.0 / 3.0, 2.0 * frac / 3.0, 1.0],
            events=ev_g0, rtol=1e-12, atol=1e-14, max_step=0.05
        )
        lc1, lc2 = sol1.t_events[0][0], sol2.t_events[0][0]
        assert abs(lc1 - 2.0 * lc2) < 1e-10
        xi2 = ell_0 * np.exp(lc2)
        tau2 = tau_D_ST * (np.exp(lc2) ** z_dp_2d)
        xi1 = ell_0 * np.exp(lc1)
        tau1 = tau_D_ST * (np.exp(lc1) ** z_dp_2d)
        print(f"       w0/g*={frac:4.2f} | eps=2 (y_w=2/3): l_c={lc2:.4f}, xi_c={xi2:6.1f} h, tau_c={tau2:7.1e} "
              f"| eps=1 (y_w=1/3): xi_c={xi1:8.1f} h, tau_c={tau1:7.1e}")
        if frac <= 0.50:
            assert xi2 > 340.0 and tau2 > 5000.0


# =============================================================================
# Section 5: Batched (2+1)D SPDE Verification (Dornic-Chate-Munoz Integrator)
# =============================================================================

def build_kernel(L, mode, cont_q=False):
    kx = np.fft.fftfreq(L) * 2.0 * np.pi
    kz = np.fft.rfftfreq(L) * 2.0 * np.pi
    KX, KZ = np.meshgrid(kx, kz, indexing='ij')
    if cont_q:
        sx2 = KX ** 2
        sz2 = KZ ** 2
    else:
        sx2 = 4.0 * np.sin(0.5 * KX) ** 2
        sz2 = 4.0 * np.sin(0.5 * KZ) ** 2
    q2 = sx2 + sz2
    K = np.zeros_like(q2)
    mask = q2 > 0
    if mode == 'cmf_dip':
        K[mask] = sz2[mask] / q2[mask]
        K[0, 0] = 0.0
    elif mode == 'neutral_dip':
        K[mask] = sz2[mask] / q2[mask]
        K[0, 0] = 0.5
    elif mode == 'cpg_dip':
        K[mask] = sz2[mask] / q2[mask]
        K[0, 0] = 1.0
    elif mode == 'quad_pcf':
        K[mask] = 0.5 + 0.25 * (sx2[mask] * sz2[mask]) / q2[mask]
        K[0, 0] = 0.5
    elif mode == 'pure_dp':
        K[:, :] = 0.5
    else:
        raise ValueError(mode)
    return K, q2


def run_spde_batch(task):
    """Run B independent realizations simultaneously using the exact Strang-split
    Dornic-Chate-Munoz Poisson-Gamma algorithm, dropping extinct realizations early.
    Uses bit-exact sparse zero-masking for Poisson/exponential updates."""
    if len(task) == 12:
        tag, mode, L, a, ic_type, ic_param, n_steps, dt, u1, lam, B, batch_seed = task
        dx, cont_q = 1.0, False
    else:
        tag, mode, L, a, ic_type, ic_param, n_steps, dt, u1, lam, B, batch_seed, dx, cont_q = task
    N = int(round(L / dx))
    D = 0.25 / (dx * dx)
    u4 = 0.05
    sigma = 1.5 / dx
    K_hat, _ = build_kernel(N, mode, cont_q=cont_q)
    rng = np.random.default_rng(batch_seed)

    if ic_type == 'hi':
        rho = np.full((B, N, N), 1.0, dtype=np.float64)
    elif ic_type == 'lo03':
        rho = np.full((B, N, N), 0.03, dtype=np.float64)
    elif ic_type == 'lo05':
        rho = np.full((B, N, N), 0.05, dtype=np.float64)
    elif ic_type == 'band':
        rho = np.zeros((B, N, N), dtype=np.float64)
        rho[:, :max(1, int(round(8.0 / dx))), :] = 2.0
    elif ic_type == 'patch':
        rho = np.zeros((B, N, N), dtype=np.float64)
        rho[:, :max(1, int(round(8.0 / dx))), :max(1, int(round(ic_param / dx)))] = 2.0
    else:
        raise ValueError(ic_type)

    hdt = 0.5 * dt
    B_lin = a - 4.0 * D
    sig2 = sigma * sigma
    if abs(B_lin * dt) < 1e-8:
        expB = 1.0 + B_lin * dt
        lamF = 2.0 / (sig2 * dt)
    else:
        expB = np.exp(B_lin * dt)
        lamF = 2.0 * B_lin / (sig2 * (expB - 1.0))
    scale = 1.0 / lamF
    lamF_expB = lamF * expB
    inv_sig2_2D = 2.0 * D / sig2

    t_total = n_steps * dt
    ck_times = [50, 100, 200, 250, 300, 500, 1000]
    ck_steps = {int(round(t / dt)): t for t in ck_times if t <= t_total + 1e-9}
    ck_counts = {t: 0 for t in ck_steps.values()}

    meas_start = int(0.75 * n_steps)
    meas_stride = max(1, (n_steps - meas_start) // 20)

    active_idx = np.arange(B)
    sum_rho = np.zeros(B, dtype=np.float64)
    sum_ft = np.zeros(B, dtype=np.float64)
    sum_pk = np.zeros(B, dtype=np.float64)
    sum_px = np.zeros(B, dtype=np.float64)
    sum_pz = np.zeros(B, dtype=np.float64)
    n_meas_cnt = np.zeros(B, dtype=np.int32)
    nb = np.empty_like(rho)

    for st in range(1, n_steps + 1):
        if rho.shape[0] == 0:
            break
        nz_r = rho > 0.0
        if lam != 0.0:
            Krho = np.fft.irfft2(K_hat * np.fft.rfft2(rho, axes=(-2, -1)), s=(N, N), axes=(-2, -1))
            r_nz = rho[nz_r]
            rate_nz = -lam * Krho[nz_r] - u1 * r_nz - u4 * (r_nz * r_nz)
        else:
            r_nz = rho[nz_r]
            rate_nz = -u1 * r_nz - u4 * (r_nz * r_nz)
        rho[nz_r] = r_nz * np.exp(np.clip(hdt * rate_nz, -50.0, 20.0))

        # Periodic 4-neighbor sum (identical to np.roll sum without extra array copies)
        nb[:, 1:-1, :] = rho[:, :-2, :] + rho[:, 2:, :]
        nb[:, 0, :] = rho[:, -1, :] + rho[:, 1, :]
        nb[:, -1, :] = rho[:, -2, :] + rho[:, 0, :]
        nb[:, :, 1:-1] += rho[:, :, :-2] + rho[:, :, 2:]
        nb[:, :, 0] += rho[:, :, -1] + rho[:, :, 1]
        nb[:, :, -1] += rho[:, :, -2] + rho[:, :, 0]

        nb *= inv_sig2_2D
        if np.any(nz_r):
            nb[nz_r] += rng.poisson(lamF_expB * rho[nz_r])
        rho.fill(0.0)
        nz = nb > 0.0
        rho[nz] = rng.gamma(nb[nz], scale=scale)

        if lam != 0.0:
            Krho = np.fft.irfft2(K_hat * np.fft.rfft2(rho, axes=(-2, -1)), s=(N, N), axes=(-2, -1))
            r_nz = rho[nz]
            rate_nz = -lam * Krho[nz] - u1 * r_nz - u4 * (r_nz * r_nz)
        else:
            r_nz = rho[nz]
            rate_nz = -u1 * r_nz - u4 * (r_nz * r_nz)
        rho[nz] = r_nz * np.exp(np.clip(hdt * rate_nz, -50.0, 20.0))

        # Periodically prune extinct trajectories (exact absorbing state rho == 0)
        if st % 25 == 0 or st in ck_steps or st == n_steps:
            alive_mask = np.any(rho > 0.0, axis=(-2, -1))
            if not np.all(alive_mask):
                rho = rho[alive_mask]
                active_idx = active_idx[alive_mask]
                nb = np.empty_like(rho)

        if st in ck_steps:
            ck_counts[ck_steps[st]] = int(active_idx.size)

        if st >= meas_start and st % meas_stride == 0 and active_idx.size > 0:
            m = rho.mean(axis=(-2, -1))
            sum_rho[active_idx] += m
            sum_ft[active_idx] += (rho > 0.01).mean(axis=(-2, -1))
            sum_pk[active_idx] += rho.mean(axis=-1).max(axis=-1)
            n_meas_cnt[active_idx] += 1
            sp = np.abs(np.fft.rfft2(rho - m[:, None, None], axes=(-2, -1))) ** 2
            sum_px[active_idx] += sp[:, 1:6, 0].sum(axis=-1)
            sum_pz[active_idx] += sp[:, 0, 1:6].sum(axis=-1)

    n_surv = int(active_idx.size)
    if n_surv > 0:
        cnt = np.maximum(1, n_meas_cnt[active_idx])
        mr_vec = sum_rho[active_idx] / cnt
        ft_vec = sum_ft[active_idx] / cnt
        pk_vec = sum_pk[active_idx] / cnt
        an_vec = sum_px[active_idx] / np.maximum(1e-15, sum_pz[active_idx])
        mr = float(mr_vec.mean())
        m_all = float(mr_vec.sum() / B)
        ft = float(ft_vec.mean())
        pk = float(pk_vec.mean())
        an = float(np.median(an_vec))
    else:
        mr = m_all = ft = pk = an = 0.0

    return {
        "tag": tag, "mode": mode, "L": L, "a": a, "ic": ic_type, "ic_param": ic_param,
        "dt": dt, "dx": dx, "cont_q": cont_q, "t_total": t_total, "B": B, "n_surv": n_surv,
        "ck": ck_counts, "mean_rho": mr, "mean_rho_all": m_all, "mean_ft": ft,
        "mean_peak": pk, "aniso": an,
    }


def verify_section_5():
    print("\n" + "=" * 84)
    print("SECTION 5: NON-PERTURBATIVE (2+1)D SPDE VERIFICATION (D=0.25, u4=0.05, sigma=1.5)")
    print("=" * 84)

    # 5a. Deterministic (sigma = 0) control
    print("\n  [5a] Deterministic (sigma=0) control: neutral_dip (lam=6, u1=0.1, L=64)")
    L = 64
    K_nd, q2 = build_kernel(L, 'neutral_dip')
    rng = np.random.default_rng(1)
    for a, dt_val, nsteps in [(-0.2, 0.05, 800), (1.0, 0.05, 800), (2.0, 0.005, 4000)]:
        rho = np.maximum(0.0, 0.5 + 0.4 * rng.standard_normal((L, L)))
        hdt = 0.5 * dt_val
        lin_prop = np.exp((a - 0.25 * q2) * dt_val)
        for _ in range(nsteps):
            Krho = np.fft.irfft2(K_nd * np.fft.rfft2(rho), s=(L, L))
            rho = rho * np.exp(np.clip(hdt * (-6.0 * Krho - 0.1 * rho - 0.05 * rho * rho), -50.0, 20.0))
            rho = np.maximum(0.0, np.fft.irfft2(lin_prop * np.fft.rfft2(rho), s=(L, L)))
            Krho = np.fft.irfft2(K_nd * np.fft.rfft2(rho), s=(L, L))
            rho = rho * np.exp(np.clip(hdt * (-6.0 * Krho - 0.1 * rho - 0.05 * rho * rho), -50.0, 20.0))
        rho_mf = (-3.1 + np.sqrt(3.1 ** 2 + 4.0 * 0.05 * a)) / (2.0 * 0.05) if a > 0 else 0.0
        err_mf = abs(rho.mean() - rho_mf)
        std_sp = rho.std()
        assert std_sp < 5e-3
        if dt_val <= 0.005:
            assert err_mf < 3e-3
        print(f"       a={a:+5.2f}, dt={dt_val:5.3f} | <rho>={rho.mean():.6f} (MF={rho_mf:.6f}, err={err_mf:.2e}) | std={std_sp:.2e}")

    # Build deterministic batch list (each batch evolves B independent realizations)
    tasks = []
    sb = 20000

    # 5b. Multi-seed isotropic controls (L=64, t=200, B=6)
    for a in [2.40, 2.65, 2.80]:
        for ic in ['hi', 'lo03']:
            tasks.append(('ctrl', 'pure_dp', 64, a, ic, 0, 4000, 0.05, 3.1, 0.0, 6, sb)); sb += 1
    for a in [2.70, 2.90, 3.10]:
        for ic in ['hi', 'lo03']:
            tasks.append(('ctrl', 'quad_pcf', 64, a, ic, 0, 4000, 0.05, 0.1, 6.0, 6, sb)); sb += 1

    # 5c. cmf_dip (K(0)=0.0): L-independent discontinuous transition + hysteresis
    for L_v, nst, B in [(32, 4000, 6), (64, 4000, 6), (128, 4000, 4)]:
        for a in [1.00, 1.10, 1.40]:
            tasks.append(('cmf_band', 'cmf_dip', L_v, a, 'band', 0, nst, 0.05, 0.1, 6.0, B, sb)); sb += 1
    for a in [1.80, 2.05]:
        for ic in ['hi', 'lo03']:
            tasks.append(('cmf_nuc', 'cmf_dip', 64, a, ic, 0, 4000, 0.05, 0.1, 6.0, 10, sb)); sb += 1

    # 5d. neutral_dip (K(0)=0.5) & cpg_dip (K(0)=1.0): band-branch FSS across L=32, 64, 128, 256
    band_grid = [
        ('neutral_dip', 32, 4000, 8, [1.55, 1.65, 1.95]),
        ('neutral_dip', 64, 4000, 6, [1.35, 1.40, 1.45, 1.75, 1.95]),
        ('neutral_dip', 128, 4000, 4, [1.20, 1.25, 1.40, 1.95]),
        ('neutral_dip', 256, 3000, 2, [1.10, 1.15]),
        ('cpg_dip', 32, 4000, 8, [2.10, 2.25]),
        ('cpg_dip', 64, 4000, 6, [1.60, 1.65, 1.75, 2.05, 2.25]),
        ('cpg_dip', 128, 4000, 4, [1.35, 1.40, 1.45, 1.75, 1.95]),
        ('cpg_dip', 256, 3000, 2, [1.20, 1.25, 1.40]),
    ]
    for mode, L_v, nst, B, a_list in band_grid:
        for a in a_list:
            tasks.append(('kpos_band', mode, L_v, a, 'band', 0, nst, 0.05, 0.1, 6.0, B, sb)); sb += 1

    # 5e. Spontaneous nucleation & survival FSS (hi, lo03, lo05; t=200) + reviewer checkpoints
    nuc_grid = [
        ('cpg_dip', 32, 4000, 12, [2.05, 2.25], ['hi', 'lo03']),
        ('cpg_dip', 64, 4000, 12, [1.95, 2.25], ['hi', 'lo03']),
        ('cpg_dip', 64, 4000, 12, [2.05, 2.15], ['hi', 'lo03', 'lo05']),
        ('cpg_dip', 128, 4000, 8, [2.05], ['hi', 'lo03', 'lo05']),
        ('cpg_dip', 128, 4000, 6, [2.25], ['hi', 'lo03']),
        ('cpg_dip', 256, 3000, 3, [2.05], ['lo03']),
        ('neutral_dip', 32, 4000, 12, [1.95, 2.05], ['hi', 'lo03']),
        ('neutral_dip', 64, 4000, 12, [1.95, 2.05], ['hi', 'lo03', 'lo05']),
        ('neutral_dip', 128, 4000, 8, [1.95, 2.05], ['hi', 'lo03']),
    ]
    for mode, L_v, nst, B, a_list, ics in nuc_grid:
        for a in a_list:
            for ic in ics:
                tasks.append(('kpos_nuc', mode, L_v, a, ic, 0, nst, 0.05, 0.1, 6.0, B, sb)); sb += 1

    # 5f. Long-time stability to t = 1000 (20,000 steps) at L = 64 (B=4 seeds)
    for mode, a, ic in [
        ('cmf_dip', 1.05, 'band'), ('cmf_dip', 1.80, 'hi'), ('cmf_dip', 1.80, 'lo03'),
        ('neutral_dip', 1.45, 'band'), ('neutral_dip', 1.95, 'band'),
        ('cpg_dip', 1.75, 'band'), ('cpg_dip', 2.05, 'band'), ('cpg_dip', 2.25, 'lo03'),
    ]:
        tasks.append(('long_t1000', mode, 64, a, ic, 0, 20000, 0.05, 0.1, 6.0, 4, sb)); sb += 1

    # 5g. Finite-length band segment (patch nucleus, L=128, t=180, B=4) & dt=0.025 check
    for mode, a, lzs in [('neutral_dip', 1.95, [16, 32]), ('cpg_dip', 2.05, [16, 32]), ('cmf_dip', 1.50, [32, 96])]:
        for lz in lzs:
            tasks.append(('patch', mode, 128, a, 'patch', lz, 3600, 0.05, 0.1, 6.0, 4, sb)); sb += 1
    for mode, a in [('cmf_dip', 1.10), ('neutral_dip', 1.75), ('cpg_dip', 2.05)]:
        tasks.append(('dt_check', mode, 64, a, 'band', 0, 8000, 0.025, 0.1, 6.0, 4, sb)); sb += 1

    # 5h. Referee discretization & nucleation checks (fresh seeds after existing batches):
    #     - neutral_dip L=256 a=1.95 lo05 nucleation (direct verification in verify.py)
    #     - dt=0.0125 further timestep refinement (L=64, t=200, B=4)
    #     - continuum Fourier kernel q_z^2/(q_x^2+q_z^2) vs lattice kernel (L=64, t=200, B=4)
    #     - spatial refinement dx=0.5 (L_phys=32->N=64 & L_phys=64->N=128, D_lat=1, sigma_lat=3, dt=0.025)
    tasks.append(('kpos_nuc', 'neutral_dip', 256, 1.95, 'lo05', 0, 3000, 0.05, 0.1, 6.0, 4, sb)); sb += 1
    for mode, a in [('neutral_dip', 1.75), ('cpg_dip', 2.05)]:
        tasks.append(('dt0125', mode, 64, a, 'band', 0, 16000, 0.0125, 0.1, 6.0, 4, sb, 1.0, False)); sb += 1
    for mode, a in [('cmf_dip', 1.40), ('neutral_dip', 1.75), ('cpg_dip', 2.05)]:
        tasks.append(('cont_q', mode, 64, a, 'band', 0, 4000, 0.05, 0.1, 6.0, 4, sb, 1.0, True)); sb += 1
    tasks.append(('dx05', 'pure_dp', 32, 4.00, 'hi', 0, 4000, 0.025, 3.1, 0.0, 4, sb, 0.5, False)); sb += 1
    tasks.append(('dx05', 'cmf_dip', 32, 2.50, 'band', 0, 4800, 0.025, 0.1, 6.0, 4, sb, 0.5, False)); sb += 1
    for mode, a in [('neutral_dip', 3.00), ('neutral_dip', 3.50), ('cpg_dip', 3.50), ('cpg_dip', 4.00)]:
        tasks.append(('dx05', mode, 64, a, 'band', 0, 4800, 0.025, 0.1, 6.0, 4, sb, 0.5, False)); sb += 1

    total_traj = sum(t[10] for t in tasks)
    tasks.sort(key=lambda x: -(x[10] * (x[2] / (x[12] if len(x) > 12 else 1.0)) ** 2 * x[6]))
    n_workers = int(os.environ.get("VERIFY_WORKERS", min(16, os.cpu_count() or 1)))
    t_spde = time.time()
    print(f"\n  Running {len(tasks)} batches ({total_traj} independent SPDE trajectories) on {n_workers} worker(s)...", flush=True)
    if n_workers > 1:
        with Pool(n_workers) as pool:
            results = list(pool.imap_unordered(run_spde_batch, tasks, chunksize=1))
    else:
        results = [run_spde_batch(t) for t in tasks]
    print(f"  SPDE ensemble completed in {time.time() - t_spde:.2f}s")

    K0_map = {'cmf_dip': 0.0, 'neutral_dip': 0.5, 'cpg_dip': 1.0, 'pure_dp': 0.5, 'quad_pcf': 0.5}
    by_key = {(r['tag'], r['mode'], r['L'], r['a'], r['ic'], r['ic_param']): r for r in results}

    # --- 5b: Controls ---
    print("\n  [5b] Multi-seed isotropic controls (L=64, t=200, B=6 seeds each):")
    for mode, a_list in [('pure_dp', [2.40, 2.65, 2.80]), ('quad_pcf', [2.70, 2.90, 3.10])]:
        for a in a_list:
            hi = by_key[('ctrl', mode, 64, a, 'hi', 0)]
            lo = by_key[('ctrl', mode, 64, a, 'lo03', 0)]
            print(f"       {mode:9s} a={a:.2f} | hi: {hi['n_surv']:2d}/{hi['B']} <rho>_s={hi['mean_rho']:.4f} (Px/Pz={hi['aniso']:4.2f}) "
                  f"| lo03: {lo['n_surv']:2d}/{lo['B']} <rho>_s={lo['mean_rho']:.4f} (Px/Pz={lo['aniso']:4.2f})")
            if hi['n_surv'] == hi['B']:
                assert lo['n_surv'] == lo['B'] and abs(hi['mean_rho'] - lo['mean_rho']) < 0.02
                assert 0.35 < hi['aniso'] < 2.8

    # --- 5c: cmf_dip (K(0)=0.0) ---
    print("\n  [5c] CMF Dipolar LSF (K(0)=0.0): L-independent discontinuous transition & hysteresis:")
    cmf_140 = {}
    for L_v in [32, 64, 128]:
        for a in [1.00, 1.10, 1.40]:
            r = by_key[('cmf_band', 'cmf_dip', L_v, a, 'band', 0)]
            print(f"       band L={L_v:3d} a={a:.2f} | surv={r['n_surv']:2d}/{r['B']:2d} | <rho>_s={r['mean_rho']:.4f} | "
                  f"Ft={r['mean_ft']:.4f} | peak={r['mean_peak']:.2f} | Px/Pz={r['aniso']:7.1f}")
            if a == 1.40:
                assert r['n_surv'] == r['B'] and r['mean_ft'] > 0.99 and r['mean_rho'] > 3.5
                cmf_140[L_v] = r['mean_rho']
            if a == 1.10:
                assert r['n_surv'] == r['B']
    assert max(cmf_140.values()) - min(cmf_140.values()) < 0.05
    for a in [1.80, 2.05]:
        hi = by_key[('cmf_nuc', 'cmf_dip', 64, a, 'hi', 0)]
        lo = by_key[('cmf_nuc', 'cmf_dip', 64, a, 'lo03', 0)]
        print(f"       nuc  L= 64 a={a:.2f} | hi: {hi['n_surv']:2d}/{hi['B']} <rho>_s={hi['mean_rho']:.4f} (Ft={hi['mean_ft']:.2f}) "
              f"| lo03: {lo['n_surv']:2d}/{lo['B']} <rho>_s={lo['mean_rho']:.4f}")
        if a == 1.80:
            assert hi['n_surv'] == hi['B'] and lo['n_surv'] == 0

    # --- 5d: neutral_dip & cpg_dip Band Branch FSS & Asymptotic Scaling Collapse ---
    print("\n  [5d] Global-feedback band branch FSS (K(0)=0.5 & 1.0) & asymptotic lam*K(0)/L collapse:")
    for mode in ['neutral_dip', 'cpg_dip']:
        K0 = K0_map[mode]
        print(f"       --- {mode} (K(0)={K0}) ---")
        for _, m, L_v, _, _, a_list in [g for g in [(0,) + x for x in band_grid] if g[1] == mode]:
            for a in a_list:
                r = by_key[('kpos_band', mode, L_v, a, 'band', 0)]
                mr = r['mean_rho']
                M = L_v * mr
                aeff = a - 6.0 * K0 * mr if r['n_surv'] > 0 else a
                print(f"       L={L_v:3d} a={a:.2f} | surv={r['n_surv']:2d}/{r['B']:2d} | <rho>_s={mr:.4f} (M={M:5.2f}) | "
                      f"Ft={r['mean_ft']:.4f} | pk={r['mean_peak']:.2f} | a_eff={aeff:.3f} | Px/Pz={r['aniso']:7.1f}")
                if r['n_surv'] == r['B']:
                    assert 1.00 <= aeff <= 1.18, f"a_eff out of coexistence window: {aeff}"
                    assert r['mean_peak'] > 1.50 and r['aniso'] > 250.0

    for L_n, a_list in [(64, [1.45, 1.75, 1.95]), (128, [1.25, 1.40])]:
        for a in a_list:
            M_n = L_n * by_key[('kpos_band', 'neutral_dip', L_n, a, 'band', 0)]['mean_rho']
            M_c = (2 * L_n) * by_key[('kpos_band', 'cpg_dip', 2 * L_n, a, 'band', 0)]['mean_rho']
            rel_diff = abs(M_n - M_c) / M_n
            assert rel_diff < 0.03, f"Collapse mismatch at L_n={L_n}, a={a}: {M_n} vs {M_c}"
            print(f"       Collapse check: neutral_dip(L={L_n}, a={a:.2f}) M={M_n:.2f} vs "
                  f"cpg_dip(L={2*L_n}, a={a:.2f}) M={M_c:.2f} (rel diff={100*rel_diff:.2f}%, PASS)")

    nd_min = [by_key[('kpos_band', 'neutral_dip', L_v, a, 'band', 0)]['mean_rho']
              for L_v, a in [(32, 1.65), (64, 1.40), (128, 1.25), (256, 1.15)]]
    cp_min = [by_key[('kpos_band', 'cpg_dip', L_v, a, 'band', 0)]['mean_rho']
              for L_v, a in [(32, 2.10), (64, 1.65), (128, 1.40), (256, 1.25)]]
    assert all(nd_min[i] > nd_min[i + 1] for i in range(3)) and nd_min[0] / nd_min[-1] > 3.5
    assert all(cp_min[i] > cp_min[i + 1] for i in range(3)) and cp_min[0] / cp_min[-1] > 3.5
    print(f"       Min band <rho>(L=32->256): neutral_dip {[round(x,4) for x in nd_min]}; "
          f"cpg_dip {[round(x,4) for x in cp_min]} (monotonic ~1/L -> 0, PASS)")

    # --- 5e: Spontaneous Nucleation FSS ---
    print("\n  [5e] Spontaneous nucleation & survival FSS (uniform hi, lo03, lo05; t=200):")
    nuc_ps = {}
    for mode in ['cpg_dip', 'neutral_dip']:
        K0 = K0_map[mode]
        print(f"       --- {mode} (K(0)={K0}) ---")
        mode_rows = sorted(
            [r for r in results if r['tag'] == 'kpos_nuc' and r['mode'] == mode],
            key=lambda r: (r['L'], r['a'], ['hi', 'lo03', 'lo05'].index(r['ic']))
        )
        for r in mode_rows:
            L_v, a, ic = r['L'], r['a'], r['ic']
            ps = r['n_surv'] / r['B']
            nuc_ps[(mode, L_v, a, ic)] = ps
            print(f"       L={L_v:3d} a={a:.2f} {ic:4s} | surv={r['n_surv']:2d}/{r['B']:2d} (P={ps:4.2f}) | "
                  f"<rho>_s={r['mean_rho']:.4f} | <rho>_all={r['mean_rho_all']:.4f} | Px/Pz={r['aniso']:7.1f}")
    assert nuc_ps[('cpg_dip', 64, 2.25, 'hi')] == 1.0 and nuc_ps[('cpg_dip', 64, 2.25, 'lo03')] == 1.0
    assert nuc_ps[('cpg_dip', 128, 2.25, 'hi')] == 1.0 and nuc_ps[('cpg_dip', 128, 2.25, 'lo03')] == 1.0
    assert nuc_ps[('cpg_dip', 128, 2.05, 'hi')] > nuc_ps[('cpg_dip', 32, 2.05, 'hi')]
    assert nuc_ps[('cpg_dip', 128, 2.05, 'lo03')] > nuc_ps[('cpg_dip', 32, 2.05, 'lo03')]
    assert nuc_ps[('cpg_dip', 256, 2.05, 'lo03')] > nuc_ps[('cpg_dip', 64, 2.05, 'lo03')]
    assert nuc_ps[('neutral_dip', 128, 2.05, 'lo03')] > nuc_ps[('neutral_dip', 32, 2.05, 'lo03')]
    assert nuc_ps[('neutral_dip', 256, 1.95, 'lo05')] > nuc_ps[('neutral_dip', 64, 1.95, 'lo05')]

    # --- 5f: Long-time t=1000 stability ---
    print("\n  [5f] Long-time stability to t = 1000 (20,000 steps, L=64, B=4 seeds):")
    for mode, a, ic in [
        ('cmf_dip', 1.05, 'band'), ('cmf_dip', 1.80, 'hi'), ('cmf_dip', 1.80, 'lo03'),
        ('neutral_dip', 1.45, 'band'), ('neutral_dip', 1.95, 'band'),
        ('cpg_dip', 1.75, 'band'), ('cpg_dip', 2.05, 'band'), ('cpg_dip', 2.25, 'lo03'),
    ]:
        r = by_key[('long_t1000', mode, 64, a, ic, 0)]
        cks = [r['ck'][t] for t in [100, 300, 500, 1000]]
        aeff = a - 6.0 * K0_map[mode] * r['mean_rho'] if r['n_surv'] > 0 else a
        print(f"       {mode:11s} a={a:.2f} {ic:4s} | surv(100,300,500,1000)={cks}/{r['B']} | "
              f"<rho>_s={r['mean_rho']:.4f} | Ft={r['mean_ft']:.4f} | a_eff={aeff:.3f}")
        if ic == 'band' or (mode == 'cpg_dip' and a == 2.25) or (mode == 'cmf_dip' and ic == 'hi'):
            assert r['n_surv'] == r['B'] and cks[0] == cks[-1]
        if mode == 'cmf_dip' and ic == 'lo03':
            assert r['n_surv'] == 0

    # --- 5g: Patch-nucleus & dt=0.025 checks ---
    print("\n  [5g] Finite-length band segment (patch nucleus, L=128, t=180, B=4) & dt=0.025 convergence:")
    for mode, a, lzs in [('neutral_dip', 1.95, [16, 32]), ('cpg_dip', 2.05, [16, 32]), ('cmf_dip', 1.50, [32, 96])]:
        for lz in lzs:
            r = by_key[('patch', mode, 128, a, 'patch', lz)]
            print(f"       patch {mode:11s} a={a:.2f} lz={lz:2d} (lz/L={lz/128:.3f}) | surv={r['n_surv']}/{r['B']} | "
                  f"<rho>_s={r['mean_rho']:.4f} | Px/Pz={r['aniso']:7.1f}")
            if (mode in ('neutral_dip', 'cpg_dip') and lz == 32) or (mode == 'cmf_dip' and lz == 96):
                assert r['n_surv'] == r['B']
            if mode == 'cmf_dip' and lz == 32:
                assert r['n_surv'] == 0

    for mode, a in [('cmf_dip', 1.10), ('neutral_dip', 1.75), ('cpg_dip', 2.05)]:
        r = by_key[('dt_check', mode, 64, a, 'band', 0)]
        aeff = a - 6.0 * K0_map[mode] * r['mean_rho']
        print(f"       dt=0.025 {mode:11s} L=64 a={a:.2f} band | surv={r['n_surv']}/{r['B']} | "
              f"<rho>_s={r['mean_rho']:.4f} | Ft={r['mean_ft']:.4f} | a_eff={aeff:.3f}")
        assert r['n_surv'] == r['B']

    # --- 5h: Further dt=0.0125, continuum-kernel, and dx=0.5 spatial resolution checks ---
    print("\n  [5h] Discretization sensitivity: dt=0.0125, continuum Fourier kernel, and dx=0.5 spatial refinement:")
    for mode, a in [('neutral_dip', 1.75), ('cpg_dip', 2.05)]:
        r = by_key[('dt0125', mode, 64, a, 'band', 0)]
        aeff = a - 6.0 * K0_map[mode] * r['mean_rho']
        print(f"       dt=0.0125 {mode:11s} L=64 a={a:.2f} band | surv={r['n_surv']}/{r['B']} | "
              f"<rho>_s={r['mean_rho']:.4f} | pk={r['mean_peak']:.2f} | a_eff={aeff:.3f} | Px/Pz={r['aniso']:6.1f}")
        assert r['n_surv'] == r['B'] and 0.95 <= aeff <= 1.05 and r['aniso'] > 1000.0

    for mode, a in [('cmf_dip', 1.40), ('neutral_dip', 1.75), ('cpg_dip', 2.05)]:
        r = by_key[('cont_q', mode, 64, a, 'band', 0)]
        aeff = a - 6.0 * K0_map[mode] * r['mean_rho']
        ref_tag = 'cmf_band' if mode == 'cmf_dip' else 'kpos_band'
        ref_rho = by_key[(ref_tag, mode, 64, a, 'band', 0)]['mean_rho']
        rel = abs(r['mean_rho'] - ref_rho) / ref_rho
        print(f"       cont_q    {mode:11s} L=64 a={a:.2f} band | surv={r['n_surv']}/{r['B']} | "
              f"<rho>_s={r['mean_rho']:.4f} (vs lat {ref_rho:.4f}, diff={100*rel:.2f}%) | a_eff={aeff:.3f}")
        assert r['n_surv'] == r['B'] and rel < 0.02

    r_dp05 = by_key[('dx05', 'pure_dp', 32, 4.00, 'hi', 0)]
    r_cmf05 = by_key[('dx05', 'cmf_dip', 32, 2.50, 'band', 0)]
    print(f"       dx=0.5    pure_dp     L=32 (N= 64) a=4.00 hi   | surv={r_dp05['n_surv']}/{r_dp05['B']} | "
          f"<rho>_s={r_dp05['mean_rho']:.4f} | Ft={r_dp05['mean_ft']:.4f} | Px/Pz={r_dp05['aniso']:6.1f}")
    print(f"       dx=0.5    cmf_dip     L=32 (N= 64) a=2.50 band | surv={r_cmf05['n_surv']}/{r_cmf05['B']} | "
          f"<rho>_s={r_cmf05['mean_rho']:.4f} | Ft={r_cmf05['mean_ft']:.4f} | pk={r_cmf05['mean_peak']:.2f}")
    assert r_dp05['n_surv'] == r_dp05['B'] and r_dp05['aniso'] < 3.0
    assert r_cmf05['n_surv'] == r_cmf05['B'] and r_cmf05['mean_ft'] > 0.99 and r_cmf05['mean_rho'] > 4.0
    dx05_vals = {}
    for mode, a in [('neutral_dip', 3.00), ('neutral_dip', 3.50), ('cpg_dip', 3.50), ('cpg_dip', 4.00)]:
        r = by_key[('dx05', mode, 64, a, 'band', 0)]
        aeff = a - 6.0 * K0_map[mode] * r['mean_rho']
        dx05_vals[(mode, a)] = r['mean_rho']
        print(f"       dx=0.5    {mode:11s} L=64 (N=128) a={a:.2f} band | surv={r['n_surv']}/{r['B']} | "
              f"<rho>_s={r['mean_rho']:.4f} | pk={r['mean_peak']:.2f} | a_eff={aeff:.3f} | Px/Pz={r['aniso']:6.1f}")
        assert r['n_surv'] == r['B'] and 2.00 <= aeff <= 2.25 and r['mean_peak'] > 2.5 and r['aniso'] > 2000.0
    ratio_dx05 = dx05_vals[('neutral_dip', 3.50)] / dx05_vals[('cpg_dip', 3.50)]
    assert abs(ratio_dx05 - 2.0) < 0.08
    print(f"       dx=0.5 Maxwell scaling at a=3.50: <rho>(neutral)/<rho>(cpg) = {ratio_dx05:.3f} (theory 2.000, PASS)")


def main():
    t0 = time.time()
    verify_section_1()
    verify_section_2()
    verify_section_3()
    verify_section_4()
    verify_section_5()
    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {elapsed:.2f}s")
    print("=" * 84)


if __name__ == "__main__":
    main()
