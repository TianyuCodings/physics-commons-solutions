#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-006878 (PC-6878):
"Frequency dependence of surface-spin correlations in transmon relaxation"

Reproduces and certifies all analytical identities, exact 2D electromagnetic
Faraday-loss integrals and FFT crossovers, frequency-scaling bounds across
all four spin-dynamics classes, exact quantum Hilbert-space moment / KMS
f-sum rule theorems, thermodynamic Curie-Weiss cluster bounds, and transmon
quality-factor Q = omega_0 / Gamma_1 evaluations reported in SOLUTION.md.

Dependencies: Python 3 standard library, numpy, scipy only (no network).
"""

import time
import numpy as np
from scipy import integrate, linalg, optimize, special

# ==============================================================================
# PHYSICAL CONSTANTS (SI / CODATA 2018)
# ==============================================================================
HBAR = 1.054571817e-34       # J s
H_PLANCK = 2.0 * np.pi * HBAR
KB = 1.380649e-23            # J / K
MU0 = 4.0 * np.pi * 1e-7     # H / m
MUB = 9.2740100783e-24       # J / T
G_E = 2.0                    # electron spin g-factor
PHI0 = 2.067833848e-15       # Wb (h / 2e)
GAMMA_E = np.euler_gamma
L_M = MU0 * (G_E * MUB / 2.0) / (2.0 * PHI0)  # magnetic length for S=1/2, g=2


def F_imag(q):
    """
    Exact closed-form imaginary part of the 1D Fourier transform of Kruti & Riwar's
    bridge coupling profile f(u) = ln|(1-u)/(1+u)| on u in [-1, 1]:
        tilde_f(q) = int_{-1}^1 e^{-i q u} ln|(1-u)/(1+u)| du = -i * F_imag(q),
        F_imag(q) = (2/q) * [sin(q)*Si(2q) + cos(q)*(Ci(2q) - gamma_E - ln(2q))].
    """
    q = np.asarray(q, dtype=float)
    scalar = q.ndim == 0
    q = np.atleast_1d(q)
    out = np.empty_like(q)
    small = np.abs(q) < 1e-4
    qs = q[small]
    out[small] = 2.0 * qs * (1.0 - (5.0 / 18.0) * qs**2)
    ql = q[~small]
    si, ci = special.sici(2.0 * ql)
    out[~small] = (2.0 / ql) * (
        np.sin(ql) * si + np.cos(ql) * (ci - GAMMA_E - np.log(2.0 * ql))
    )
    return float(out[0]) if scalar else out


def check_section_1_bridge_kernels():
    print("=" * 78)
    print("SECTION 1: EXACT BRIDGE FORM FACTOR & DYNAMICAL KERNEL ASYMPTOTICS")
    print("=" * 78)

    # 1a. Verify closed-form F_imag(q) against direct real-space quadrature
    max_err_F = 0.0
    for qt in [0.1, 0.5, 2.0, 10.0, 30.0]:
        num, _ = integrate.quad(
            lambda u: 2.0 * np.sin(qt * u) * np.log((1.0 + u) / (1.0 - u)),
            0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=300
        )
        err = abs(F_imag(qt) - num)
        max_err_F = max(max_err_F, err)
    print(f"[PASS] Closed-form F_imag(q) vs quadrature max error: {max_err_F:.3e}")
    assert max_err_F < 1e-11

    # 1b. Parseval identity: continuous & Neumann discrete sum -> 4*pi^2/3
    qgrid = np.concatenate([
        np.linspace(1e-6, 50.0, 20001),
        np.geomspace(50.0, 2e5, 25000)[1:]
    ])
    F2 = F_imag(qgrid)**2
    pars_cont = (2.0 / np.pi) * np.trapezoid(F2, qgrid)
    exact_local = 4.0 * np.pi**2 / 3.0

    n_odd = np.arange(1, 40001, 2, dtype=float)
    q_n = n_odd * np.pi / 2.0
    cn2 = F_imag(q_n)**2
    pars_neum = 2.0 * np.sum(cn2)
    print(f"Parseval check (exact 4*pi^2/3 = {exact_local:.8f}):")
    print(f"  Continuous k_x integral = {pars_cont:.8f} (rel err {(pars_cont/exact_local - 1):.3e})")
    print(f"  Neumann discrete sum    = {pars_neum:.8f} (rel err {(pars_neum/exact_local - 1):.3e})")
    assert abs(pars_cont / exact_local - 1.0) < 3e-4
    assert abs(pars_neum / exact_local - 1.0) < 1e-4

    # 1c. Exact closed-form integrals I0, I1, I2 for small-r continuous diffusion
    I0_ex = np.pi / (2.0 * np.sqrt(2.0))
    I1_ex = -(np.pi**2) / (8.0 * np.sqrt(2.0))
    I2_ex = (3.0 * np.pi**3) / (32.0 * np.sqrt(2.0))
    I0_num, _ = integrate.quad(lambda v: 1.0 / (1.0 + v**4), 0.0, np.inf)
    I1_num, _ = integrate.quad(lambda v: np.log(v) / (1.0 + v**4), 0.0, np.inf)
    I2_num, _ = integrate.quad(lambda v: (np.log(v)**2) / (1.0 + v**4), 0.0, np.inf)
    assert abs(I0_num - I0_ex) < 1e-11
    assert abs(I1_num - I1_ex) < 1e-11
    assert abs(I2_num - I2_ex) < 1e-11
    print(f"[PASS] Exact residue integrals verified: I0={I0_ex:.8f}, I1={I1_ex:.8f}, I2={I2_ex:.8f}")

    def bridge_I(r, kernel="oz", bc="cont"):
        if bc == "cont":
            u = 2.0 * r * qgrid
            if kernel == "oz": K = 1.0 / (1.0 + u**2)
            elif kernel == "diff": K = (u**2) / (1.0 + u**4)
            elif kernel == "modelB": K = (u**2) / (1.0 + u**8)
            elif kernel == "adm": K = (u**2) / (1.0 + u**3)
            return (2.0 / np.pi) * np.trapezoid(F2 * K, qgrid)
        else:
            u = 2.0 * r * q_n
            if kernel == "oz": K = 1.0 / (1.0 + u**2)
            elif kernel == "diff": K = (u**2) / (1.0 + u**4)
            elif kernel == "modelB": K = (u**2) / (1.0 + u**8)
            elif kernel == "adm": K = (u**2) / (1.0 + u**3)
            return 2.0 * np.sum(cn2 * K)

    # Verify small-r asymptotes for conserved diffusion (z=2)
    r_test = 5e-4
    val_c = bridge_I(r_test, "diff", "cont")
    L = np.log(1.0 / r_test) + GAMMA_E
    as_c = (8.0 * r_test / np.pi) * ((np.pi**2 / 4.0 + L**2) * I0_ex + 2.0 * L * I1_ex + I2_ex)
    val_n = bridge_I(1e-4, "diff", "neum")
    as_n = np.sqrt(2.0) * (np.pi**2) * 1e-4
    print(f"Small-r conserved diffusion asymptotes:")
    print(f"  Continuous (r=5e-4): num={val_c:.6f} vs asymp={as_c:.6f} (rel err {(val_c/as_c-1)*100:+.3f}%)")
    print(f"  Neumann    (r=1e-4): num={val_n:.6f} vs asymp={as_n:.6f} (rel err {(val_n/as_n-1)*100:+.3f}%)")
    assert abs(val_c / as_c - 1.0) < 1e-3
    assert abs(val_n / as_n - 1.0) < 2e-3

    # Verify large-r asymptote (2/9)*(15 - pi^2)/r^2 for both OZ and Diff
    c_large_ex = (2.0 / 9.0) * (15.0 - np.pi**2)
    r_big = 50.0
    c_oz_big = (r_big**2) * bridge_I(r_big, "oz", "cont")
    c_df_big = (r_big**2) * bridge_I(r_big, "diff", "cont")
    print(f"Large-r (r=50) coeff (exact 2(15-pi^2)/9 = {c_large_ex:.6f}): OZ={c_oz_big:.6f}, Diff={c_df_big:.6f}")
    assert abs(c_oz_big / c_large_ex - 1.0) < 1e-2
    assert abs(c_df_big / c_large_ex - 1.0) < 1e-2

    # Peaks of I_diff(r)
    pk_c = optimize.minimize_scalar(lambda r: -bridge_I(r, "diff", "cont"), bounds=(0.05, 1.0), method="bounded")
    pk_n = optimize.minimize_scalar(lambda r: -bridge_I(r, "diff", "neum"), bounds=(0.05, 1.0), method="bounded")
    print(f"Conserved diffusion bridge peak: cont r={pk_c.x:.4f} (I={-pk_c.fun:.4f}), Neum r={pk_n.x:.4f} (I={-pk_n.fun:.4f})")

    return qgrid, F2, bridge_I


def check_section_2_wing_and_crossovers(bridge_I):
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT BIOT-SAVART WING CORRECTION & 2D FFT CROSSOVERS")
    print("=" * 78)

    # 2a. Verify Eq. (34) [eq_phi_2D_spin] against exact Biot-Savart of Eq. (44) supercurrent
    def bs_total(x0, y0, D=1.0, dz=0.01):
        r1 = np.sqrt(x0**2 + y0**2 + dz**2)
        r2 = np.sqrt(x0**2 + (D - y0)**2 + dz**2)
        b_br = (-x0 / (x0**2 + dz**2)) * (y0 / r1 + (D - y0) / r2)
        b_wings = 0.0
        for y_edge, sign_j, a1, a2 in [(0.0, -1.0, -np.pi, 0.0), (D, +1.0, 0.0, np.pi)]:
            Y0 = y0 - y_edge
            R0 = np.sqrt(x0**2 + Y0**2 + dz**2)
            val, _ = integrate.quad(
                lambda a: (sign_j / np.pi) * (Y0 * np.cos(a) - x0 * np.sin(a))
                          / (R0 * (R0 - (x0 * np.cos(a) + Y0 * np.sin(a)))),
                a1, a2, epsabs=1e-11, epsrel=1e-11, limit=200
            )
            b_wings += val
        return b_br + b_wings

    def phi1_KR(x0, y0, D=1.0, dz=0.01):
        dx = -x0
        tot = 0.0
        for y in (y0, D - y0):
            r = np.sqrt(dx**2 + y**2 + dz**2)
            h = np.log((r + dx) / (r - dx))
            tot += (1.0 / r) * (dx * y / (dx**2 + dz**2) + h / np.pi)
        return tot

    max_bs_err = 0.0
    for pt in [(-0.5, 0.5), (-0.5, -0.5), (2.0, -2.0), (5.0, -5.0), (10.0, -10.0), (0.2, -0.1)]:
        bs = bs_total(pt[0], pt[1])
        kr = phi1_KR(pt[0], pt[1])
        max_bs_err = max(max_bs_err, abs(bs - kr) / abs(kr))
    print(f"[PASS] Eq. (34) vs exact Biot-Savart of Eq. (44) max rel err: {max_bs_err:.3e}")
    assert max_bs_err < 1e-6

    # 2b. Exact near-wing & far-wing angular integrals (both wings)
    t1, _ = integrate.quad(lambda u: (1.0 - np.sin(u)) / (1.0 + np.sin(u)), 0.0, np.pi)
    t2, _ = integrate.quad(
        lambda th: -2.0 * ((1.0 + np.sin(th)) / np.cos(th)) * (1.0 / np.pi)
                   * np.log((1.0 - np.cos(th)) / (1.0 + np.cos(th))),
        -np.pi, 0.0, points=[-np.pi / 2.0], epsrel=1e-11
    )
    t3, _ = integrate.quad(
        lambda th: ((1.0 / np.pi) * np.log((1.0 - np.cos(th)) / (1.0 + np.cos(th))))**2,
        -np.pi, 0.0, epsrel=1e-11
    )
    C_near_ex = 2.0 * (4.0 + np.pi)
    C_far_ex = 8.0 * np.pi
    assert abs(t1 - (4.0 - np.pi)) < 1e-10
    assert abs(t2 - np.pi) < 1e-10
    assert abs(t3 - np.pi) < 1e-10
    print(f"[PASS] Exact wing angular coeffs (both wings):")
    print(f"  Near-wing (b<<r<<D): t1=4-pi={t1:.6f}, t2=pi={t2:.6f}, t3=pi={t3:.6f} -> C_near = 2(4+pi) = {C_near_ex:.6f} ({C_near_ex/(2*np.pi):.4f}x KR 2pi)")
    print(f"  Far-wing  (D<<r<<R): C_far = 8*pi = {C_far_ex:.6f} (4.0000x KR 2pi)")

    # 2c. Verify exact closed-form 2D FT of Eq. (42) & Parseval identity
    # |H_42(phi_k)|^2 = pi^2 + [ln((1 - |sin phi_k|)/(1 + |sin phi_k|))]^2
    pars_2d, _ = integrate.quad(
        lambda p: (np.pi**2 + (np.log((1.0 - abs(np.sin(p))) / (1.0 + abs(np.sin(p)))))**2) / (4.0 * np.pi**2),
        0.0, 2.0 * np.pi, points=[0.5*np.pi, np.pi, 1.5*np.pi], epsrel=1e-10
    )
    assert abs(pars_2d - np.pi) < 1e-9
    print(f"[PASS] Exact 2D wing FT Parseval identity: (1/4pi^2) int |H_42|^2 dphi = {pars_2d:.8f} (exact pi={np.pi:.8f})")

    # Verify conserved wing plateau formula P_p = C_near * pi / ((2+p)*sin(2*pi/(2+p)))
    plateaus = {}
    for name, p in [("Diff (z=2)", 2.0), ("Model B (z=4)", 6.0), ("ADM anomalous", 1.0)]:
        I_p_num, _ = integrate.quad(lambda u: u / (1.0 + u**(2.0 + p)), 0.0, np.inf)
        I_p_ex = np.pi / ((2.0 + p) * np.sin(2.0 * np.pi / (2.0 + p)))
        assert abs(I_p_num - I_p_ex) < 1e-11
        plateaus[name] = (C_near_ex * I_p_ex, C_far_ex * I_p_ex)
        print(f"  Conserved wing plateau [{name:13s}]: near={C_near_ex*I_p_ex:6.3f}, far={C_far_ex*I_p_ex:6.3f}")

    # 2d. Exact zero-padded 2D FFT of full regularized Eq. (34) at D/b = 20 (Lx=12.8D, Ly=6.4D, sqrt(A)=9.05D)
    D = 1.0
    b = 0.05
    gl_x16, gl_w16 = np.polynomial.legendre.leggauss(16)

    def build_wing_fft(Nx, Ny, h_step):
        xs = (np.arange(Nx) - Nx / 2.0 + 0.5) * h_step
        ys = -(np.arange(Ny) + 0.5) * h_step
        X0, Y0 = np.meshgrid(xs, ys, indexing='ij')
        dz = 0.25 * h_step
        phi_w = np.zeros_like(X0)
        phi_42 = np.zeros_like(X0)
        for xbi, wi in zip(0.5 * b * gl_x16, gl_w16):
            dx = xbi - X0
            for idx_y, y in enumerate((Y0, D - Y0)):
                r = np.sqrt(dx**2 + y**2 + dz**2)
                hv = np.where(dx >= 0, np.log((r + dx)**2 / (y**2 + dz**2)), np.log((y**2 + dz**2) / (r - dx)**2))
                phi_w += 0.5 * wi * (1.0 / r) * (dx * y / (dx**2 + dz**2) + hv / np.pi)
                if idx_y == 0:
                    phi_42 += 0.5 * wi * (1.0 / r) * (hv / np.pi)
        Px, Py = 2 * Nx, 2 * Ny
        wy = np.ones(Py // 2 + 1)
        wy[1:-1] = 2.0
        P_ex = 2.0 * (np.abs(np.fft.rfft2(phi_w, s=(Px, Py)))**2) * (h_step**2 / (Px * Py)) * wy[None, :]
        P_42 = 2.0 * (np.abs(np.fft.rfft2(phi_42, s=(Px, Py)))**2) * (h_step**2 / (Px * Py)) * wy[None, :]
        kx = 2.0 * np.pi * np.fft.fftfreq(Px, d=h_step)
        ky = 2.0 * np.pi * np.fft.rfftfreq(Py, d=h_step)
        K2 = kx[:, None]**2 + ky[None, :]**2
        return phi_w, P_ex, P_42, K2

    h = b / 4.0
    Nx, Ny = 1024, 512
    phi_wing, P_ex, P_405, K2 = build_wing_fft(Nx, Ny, h)

    # Metal-confined Neumann BC on wing at y=0 (even reflection across y=0)
    Px, Py = 2 * Nx, 2 * Ny
    phi_even = np.concatenate([phi_wing[:, ::-1], phi_wing], axis=1)
    Py_n = 4 * Ny
    wy_n = np.ones(Py_n // 2 + 1)
    wy_n[1:-1] = 2.0
    F_n = np.fft.rfft2(phi_even, s=(Px, Py_n))
    P_n = (np.abs(F_n)**2) * (h * h / (Px * Py_n)) * wy_n[None, :]

    kx = 2.0 * np.pi * np.fft.fftfreq(Px, d=h)
    ky_n = 2.0 * np.pi * np.fft.rfftfreq(Py_n, d=h)
    K2_n = kx[:, None]**2 + ky_n[None, :]**2

    local_real = 2.0 * np.sum(phi_wing**2) * h * h
    assert abs(np.sum(P_ex) / local_real - 1.0) < 1e-10
    assert abs(np.sum(P_n) / local_real - 1.0) < 1e-10
    R_eff = np.sqrt(Nx * Ny) * h
    print(f"\n[PASS] 2D FFT Parseval exact (D/b=20, sqrt(A_wing)={R_eff:.2f}D): local={local_real:.3f}")

    # Compute exact 2D FFT wing vs bridge table and crossovers
    print(f"\nWing vs Bridge at D/b=20, sqrt(A_wing)={R_eff:.2f}D:")
    print(f"{'xi/b':>6s} | {'Br_OZ':>7s} {'Wg_OZ':>7s} {'Wg_42':>7s} | {'Br_Dif':>7s} {'Wg_Dif':>7s} {'Wg_DifN':>7s} {'Wg/Br_D':>7s}")
    for r in [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
        u2 = K2 * (r * b)**2
        u2n = K2_n * (r * b)**2
        br_oz = 20.0 * bridge_I(r, "oz", "cont")
        wg_oz = np.sum(P_ex / (1.0 + u2))
        wg_405 = np.sum(P_405 / (1.0 + u2))
        br_df = 20.0 * bridge_I(r, "diff", "cont")
        wg_df = np.sum(P_ex * u2 / (1.0 + u2**2))
        wg_dfn = np.sum(P_n * u2n / (1.0 + u2n**2))
        print(f"{r:6.2f} | {br_oz:7.2f} {wg_oz:7.2f} {wg_405:7.2f} | {br_df:7.2f} {wg_df:7.2f} {wg_dfn:7.2f} {wg_df/br_df:7.3f}")

    crossovers = {}
    for kern in ["oz", "diff", "modelB", "adm"]:
        def fdiff(r):
            u2 = K2 * (r * b)**2
            if kern == "oz": wg = np.sum(P_ex / (1.0 + u2))
            elif kern == "diff": wg = np.sum(P_ex * u2 / (1.0 + u2**2))
            elif kern == "modelB": wg = np.sum(P_ex * u2 / (1.0 + u2**4))
            elif kern == "adm": wg = np.sum(P_ex * u2 / (1.0 + u2**1.5))
            return 20.0 * bridge_I(r, kern, "cont") - wg
        rc = optimize.brentq(fdiff, 0.05, 20.0)
        crossovers[kern] = rc
    rc_kr = optimize.brentq(
        lambda r: 20.0 * bridge_I(r, "oz", "cont") - 2.0 * np.pi * np.log(R_eff * 20.0 / r),
        0.05, 20.0
    )
    # Also Neumann BC conserved diffusion crossover at D/b=20
    rc_diff_n = optimize.brentq(
        lambda r: 20.0 * bridge_I(r, "diff", "neum") - np.sum(P_n * (K2_n * (r*b)**2) / (1.0 + (K2_n * (r*b)**2)**2)),
        0.1, 20.0
    )
    # Also find xi/b where wing/bridge reaches 9 (i.e. 10x Q degradation!) for OZ and Diff at D/b=20
    r_10x_oz = optimize.brentq(
        lambda r: np.sum(P_ex / (1.0 + K2 * (r*b)**2)) - 9.0 * 20.0 * bridge_I(r, "oz", "cont"),
        0.5, 20.0
    )
    r_10x_diff = optimize.brentq(
        lambda r: np.sum(P_ex * (K2 * (r*b)**2) / (1.0 + (K2 * (r*b)**2)**2)) - 9.0 * 20.0 * bridge_I(r, "diff", "cont"),
        1.0, 20.0
    )
    # Grid convergence check: h=b/2 (512x256) vs h=b/4 (1024x512) vs h=b/8 (2048x1024) on identical 12.8D x 6.4D domain
    _, P_ex_c, _, K2_c = build_wing_fft(Nx // 2, Ny // 2, 2.0 * h)
    _, P_ex_f, _, K2_f = build_wing_fft(2 * Nx, 2 * Ny, 0.5 * h)
    rc_oz_c = optimize.brentq(lambda r: 20.0 * bridge_I(r, "oz", "cont") - np.sum(P_ex_c / (1.0 + K2_c * (r*b)**2)), 0.05, 20.0)
    rc_diff_c = optimize.brentq(lambda r: 20.0 * bridge_I(r, "diff", "cont") - np.sum(P_ex_c * (K2_c*(r*b)**2) / (1.0 + (K2_c*(r*b)**2)**2)), 0.05, 20.0)
    rc_oz_f = optimize.brentq(lambda r: 20.0 * bridge_I(r, "oz", "cont") - np.sum(P_ex_f / (1.0 + K2_f * (r*b)**2)), 0.05, 20.0)
    rc_diff_f = optimize.brentq(lambda r: 20.0 * bridge_I(r, "diff", "cont") - np.sum(P_ex_f * (K2_f*(r*b)**2) / (1.0 + (K2_f*(r*b)**2)**2)), 0.05, 20.0)
    assert abs(rc_oz_f / crossovers['oz'] - 1.0) < 0.02
    assert abs(rc_diff_f / crossovers['diff'] - 1.0) < 0.02
    rc_oz_extrap = 2.0 * rc_oz_f - crossovers['oz']
    rc_diff_extrap = 2.0 * rc_diff_f - crossovers['diff']

    print("\nExact 2D FFT crossover xi_cross / b at D/b = 20, sqrt(A_wing) = 9.05 D:")
    print(f"  KR Eq. (43) approx    : {rc_kr:.4f}")
    print(f"  Exact Eq.(34) + OZ    : {crossovers['oz']:.4f}  (h=b/2: {rc_oz_c:.4f}, h=b/8: {rc_oz_f:.4f}, O(h)->0: {rc_oz_extrap:.4f}; 10x Q drop at xi/b = {r_10x_oz:.3f})")
    print(f"  Conserved Diff (cont) : {crossovers['diff']:.4f}  (h=b/2: {rc_diff_c:.4f}, h=b/8: {rc_diff_f:.4f}, O(h)->0: {rc_diff_extrap:.4f}; 10x Q drop at xi/b = {r_10x_diff:.3f})")
    print(f"  Conserved Diff (Neum) : {rc_diff_n:.4f}")
    print(f"  Model B (z=4)         : {crossovers['modelB']:.4f}")
    print(f"  ADM anomalous         : {crossovers['adm']:.4f}")
    # Analytic asymptotic scaling law for conserved diffusion crossover: sqrt(4(15-pi^2)/(9*pi*(4+pi)) * D/b)
    c_cross_diff = np.sqrt(4.0 * (15.0 - np.pi**2) / (9.0 * np.pi * (4.0 + np.pi)))
    print(f"  Asymptotic law xi_cross^diff / b = {c_cross_diff:.4f} * sqrt(D/b) -> {c_cross_diff*np.sqrt(20):.3f} (D/b=20), {c_cross_diff*np.sqrt(100):.3f} (D/b=100)")

    # 2e. Exact polar local (xi << b) wing integral across realistic transmon geometries
    gl_x32, gl_w32 = np.polynomial.legendre.leggauss(32)
    def exact_local_wing(D_over_b, R_over_D):
        b_loc = 1.0 / D_over_b
        dz_loc = 1e-4 * b_loc
        rs = np.concatenate([np.linspace(1e-4 * b_loc, 2.0 * b_loc, 100), np.geomspace(2.0 * b_loc, R_over_D, 220)[1:]])
        u_th = np.linspace(-1.0, 1.0, 241)[1:-1]
        ths = -0.5 * np.pi * (1.0 - np.sin(0.5 * np.pi * u_th))
        dth_du = (0.25 * np.pi**2) * np.cos(0.5 * np.pi * u_th)
        RR, TH = np.meshgrid(rs, ths, indexing='ij')
        X_g, Y_g = RR * np.cos(TH), RR * np.sin(TH)
        val = np.zeros_like(X_g)
        for xbi, wi in zip(0.5 * b_loc * gl_x32, gl_w32):
            dx = xbi - X_g
            for y in (Y_g, 1.0 - Y_g):
                r = np.sqrt(dx**2 + y**2 + dz_loc**2)
                hv = np.where(dx >= 0, np.log((r + dx)**2 / (y**2 + dz_loc**2)), np.log((y**2 + dz_loc**2) / (r - dx)**2))
                val += 0.5 * wi * (1.0 / r) * (dx * y / (dx**2 + dz_loc**2) + hv / np.pi)
        ang = np.trapezoid((val**2) * dth_du[None, :], u_th, axis=1)
        return 2.0 * np.trapezoid(rs * ang, rs)

    print("\nExact local (xi << b) wing-to-bridge ratio & Q factor (D = 20 um):")
    print(f"{'b(um)':>6s} {'D/b':>5s} {'R_w(um)':>7s} | {'Br_loc':>8s} {'Wg_loc':>8s} {'KR43':>7s} | {'Wg/Br':>7s} {'Q_br/Q_tot':>10s}")
    local_results = {}
    for b_um, R_um in [(2.0, 200.0), (1.0, 100.0), (1.0, 200.0), (1.0, 500.0), (0.5, 200.0), (0.2, 100.0), (0.2, 200.0), (0.2, 500.0), (0.1, 200.0)]:
        D_b = 20.0 / b_um
        R_D = R_um / 20.0
        br = (4.0 * np.pi**2 / 3.0) * D_b
        wg = exact_local_wing(D_b, R_D)
        kr = 2.0 * np.pi * np.log(R_um / b_um)
        local_results[(b_um, R_um)] = (br, wg, wg / br, 1.0 + wg / br)
        print(f"{b_um:6.2f} {D_b:5.0f} {R_um:7.0f} | {br:8.2f} {wg:8.2f} {kr:7.2f} | {wg/br:7.4f} {1.0+wg/br:9.4f}x")

    return local_results


def check_section_3_frequency_scaling():
    print("\n" + "=" * 78)
    print("SECTION 3: FREQUENCY SCALING & BOUNDS ON xi(omega) ACROSS ALL 4 CLASSES")
    print("=" * 78)

    f0_band = [3e9, 5e9, 8e9]
    w0_5 = 2.0 * np.pi * 5e9
    print(f"Qubit frequency band: f0 in [3, 8] GHz (ref 5 GHz: w0={w0_5:.4e} rad/s, hbar*w0/kB={HBAR*w0_5/KB*1e3:.2f} mK)")

    # Class I: Conserved 2D Spin Diffusion (z = 2)
    print("\n[Class I] Conserved 2D Spin Diffusion (z=2, xi(w) = sqrt(D_s/w)):")
    print(f"  Contraction xi(5GHz)/xi(1mHz) = {np.sqrt(1e-3/5e9):.3e}, xi(5GHz)/xi(1Hz) = {np.sqrt(1.0/5e9):.3e}, xi(5GHz)/xi(1kHz) = {np.sqrt(1e3/5e9):.3e}")
    diff_sets = [
        ("Lanting 2014 (20 mK)",      3.0e-12, 1.0e17),
        ("Lanting 2014 (80 mK)",     30.0e-12, 1.0e17),
        ("Lanting 2020 (12.5 mK)",    3.0e-12, 1.2e16),
        ("Faoro-Ioffe 2008 (low)",  100.0e-12, 1.0e16),
        ("Faoro-Ioffe 2008 (high)", 1000.0e-12, 1.0e16),
        ("Atalaya 2014 (RKKY)",       2.0e-8,  5.0e17),
    ]
    for name, Ds, sigma in diff_sets:
        a = sigma**(-0.5)
        xi_1mHz = np.sqrt(Ds / (2.0 * np.pi * 1e-3))
        xi_1Hz = np.sqrt(Ds / (2.0 * np.pi * 1.0))
        xi_1kHz = np.sqrt(Ds / (2.0 * np.pi * 1e3))
        xi_3G = np.sqrt(Ds / (2.0 * np.pi * 3e9))
        xi_5G = np.sqrt(Ds / (2.0 * np.pi * 5e9))
        xi_8G = np.sqrt(Ds / (2.0 * np.pi * 8e9))
        f_uv = Ds / (2.0 * np.pi * a**2)
        print(f"  {name:24s}: xi(1Hz)={xi_1Hz*1e6:6.3f}um, xi(1kHz)={xi_1kHz*1e9:7.2f}nm, xi(3-8GHz)=[{xi_8G*1e9:.4f},{xi_3G*1e9:.4f}]nm (5GHz:{xi_5G*1e9:.4f}nm, a={a*1e9:.2f}nm, f_UV={f_uv:.2e}Hz)")
        assert xi_3G < a  # Even at 3 GHz, hydrodynamic diffusion length is strictly sub-lattice!

    for b_nm in [100.0, 200.0, 1000.0]:
        Ds_req_3G = (2.0 * np.pi * 3e9) * (b_nm * 1e-9)**2
        Ds_req_5G = w0_5 * (b_nm * 1e-9)**2
        print(f"  Required D_s for xi=b={b_nm:6.1f}nm: {Ds_req_3G*1e12:.2e} um^2/s (3GHz), {Ds_req_5G*1e12:.2e} um^2/s (5GHz) [{Ds_req_5G/30e-12:.2e}x Lanting max]")

    # Class II-A: Model B (z = 4 Gaussian, z = 3.75 2D Ising)
    print("\n[Class II-A] Critical Model B (Nava Aquino & de Sousa 2022 App. A Eq. (A19): lam = d0 kB Tc a^4 / (4 hbar)):")
    print(f"  Contraction xi(5GHz)/xi(1Hz): z=4 -> {(1.0/5e9)**0.25:.4e}, z=3.75 -> {(1.0/5e9)**(1/3.75):.4e}")
    for name, Tc_mK, a_nm, d0 in [
        ("Lanting 2020 (Tc=5.7mK, d0=1)",   5.7, 3.16, 1.0),
        ("Sendelbach 2008 (Tf=55mK, d0=1)", 55.0, 1.41, 1.0),
        ("Ray 2026 (T_BKT=121mK, d0=1)",   121.0, 0.48, 1.0),
        ("Upper env (Tc=121mK, a=3.2, d0=10)", 121.0, 3.16, 10.0),
    ]:
        lam = d0 * KB * (Tc_mK * 1e-3) * (a_nm * 1e-9)**4 / (4.0 * HBAR)
        xi_1Hz = (lam / (2.0 * np.pi))**0.25
        xi_3G = (lam / (2.0 * np.pi * 3e9))**0.25
        xi_5G = (lam / w0_5)**0.25
        print(f"  {name:35s}: xi(1Hz)={xi_1Hz*1e9:7.2f}nm, xi(5GHz)={xi_5G*1e9:5.3f}nm, xi(3GHz)={xi_3G*1e9:5.3f}nm")
        assert xi_3G < 10e-9

    # Class II-B: Anomalous Subdiffusion (ADM 2015) + UV-Anchor Inversion Theorem
    print("\n[Class II-B] Anomalous Subdiffusion (ADM 2015) & UV-Anchor Inversion Theorem:")
    a_dg = 2.13e-9  # de Graaf 2017 (n = 2.2e17 m^-2)
    f_uv_atalaya = 130e9  # Atalaya 2014 J_0,max / h = 6.25 K
    f_uv_ray = 1.0e12     # Ray 2026 max NN O2 exchange 4.1 meV / h ~ 0.99 THz
    prev_xi_5G = np.inf
    for z in [2.0, 3.33, 4.0, 5.0, 10.0, 20.0]:
        xi_5G_at = a_dg * (f_uv_atalaya / 5e9)**(1.0 / z)
        xi_5G_ry = a_dg * (f_uv_ray / 5e9)**(1.0 / z)
        xi_1Hz_ry = a_dg * (f_uv_ray / 1.0)**(1.0 / z)
        assert xi_5G_ry < prev_xi_5G  # Strict UV-Anchor Inversion monotonicity!
        prev_xi_5G = xi_5G_ry
        print(f"  z={z:5.2f}: ratio(5GHz/1Hz)={(1.0/5e9)**(1/z):.3e} | UV(a=2.13nm): xi_5G(130GHz)={xi_5G_at*1e9:5.2f}nm, xi_5G(1THz)={xi_5G_ry*1e9:5.2f}nm, xi_1Hz(1THz)={xi_1Hz_ry*1e9:9.1f}nm")
    print("[PASS] UV-Anchor Inversion Theorem verified: xi(w0) strictly decreases with z for Omega_UV > w0.")

    # Class III: Fisher-Huse Droplets & Superparamagnetic Clusters
    print("\n[Class III] Fisher-Huse Droplets & Superparamagnetic Clusters:")
    for psi, desc in [(1.0, "2D droplet upper (psi=1)"), (0.5, "2D droplet lower (psi=0.5)"), (2.0, "Neel-Brown SPM (psi=2)")]:
        r_low = (np.log(1e10 / 5e9) / np.log(1e10 / 1.0))**(1.0 / psi)
        r_hi  = (np.log(1e12 / 5e9) / np.log(1e12 / 1.0))**(1.0 / psi)
        xi_5G_hi = 1.5 * ((20.0 / 50.0) * np.log(1e12 / 5e9))**(1.0 / psi)
        xi_1Hz_hi = 1.5 * ((20.0 / 50.0) * np.log(1e12 / 1.0))**(1.0 / psi)
        print(f"  {desc:27s}: ratio(5GHz/1Hz) in [{r_low:.4f}, {r_hi:.4f}] | (T=20mK, Ups=50mK, a=1.5nm): xi(1Hz)={xi_1Hz_hi:6.2f}nm, xi(5GHz)={xi_5G_hi:5.2f}nm")
    # Required anisotropy ceiling K_max for L = b = 200 nm SPM cluster to switch at 5 GHz (T=20mK, f_att=1THz, sigma=2.2e17)
    N_c_200 = 2.2e17 * (200e-9)**2
    K_max_uK = (20e-3 * np.log(1e12 / 5e9) / N_c_200) * 1e6
    print(f"  SPM switching ceiling at b=200nm (N_c={N_c_200:.0f}): K_max/kB = {K_max_uK:.2f} uK (vs dipolar J_dip(1.5nm) = 738 uK)")

    # Class IV: Coherent Spin Waves / Magnons (off-resonant)
    print("\n[Class IV] Off-Resonant Coherent Spin Waves / Magnons (Ray 2026, Lanting 2020, Quintana 2017):")
    J_ray = 0.0066e-3 * 1.602176634e-19  # 0.0066 meV in Joules
    a_ray = 0.48e-9
    c_s_ray = J_ray * a_ray / HBAR
    lam_bal_ray = c_s_ray / w0_5
    # Required J/kB to achieve wavelength b = 200 nm at 5 GHz (with a = 2.13 nm)
    J_req_lin_K = (HBAR * w0_5 / KB) * (200e-9 / a_dg)
    J_req_quad_K = (HBAR * w0_5 / KB) * (200e-9 / a_dg)**2
    print(f"  Ray 2026 O2 monolayer: J_eff/h = {J_ray/H_PLANCK/1e9:.2f} GHz, c_s = {c_s_ray:.2f} m/s, c_s/w0 = {lam_bal_ray*1e9:.3f} nm < a = 0.48 nm")
    print(f"  Required J/kB for lambda(5GHz)=200nm (a=2.13nm): linear (AF/XY) {J_req_lin_K:.1f} K, quadratic (FM) {J_req_quad_K:.1f} K")


def check_section_4_exact_theorems():
    print("\n" + "=" * 78)
    print("SECTION 4: EXACT QUANTUM THEOREMS A & B AND THERMODYNAMIC THEOREM C")
    print("=" * 78)

    # 4a. Exact 4-spin Hilbert-space checks for Theorems A & B
    sx = 0.5 * np.array([[0, 1], [1, 0]], dtype=complex)
    sy = 0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = 0.5 * np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)

    def site_op(N, i, op):
        ops = [I2] * N
        ops[i] = op
        res = ops[0]
        for o in ops[1:]:
            res = np.kron(res, o)
        return res

    N = 4
    coords = np.array([[0.0, 0.0], [1.0, 0.2], [0.3, 1.1], [1.4, 1.3]])
    Sx = [site_op(N, i, sx) for i in range(N)]
    Sy = [site_op(N, i, sy) for i in range(N)]
    Sz = [site_op(N, i, sz) for i in range(N)]

    Jmat = np.zeros((N, N))
    H_iso = np.zeros((2**N, 2**N), dtype=complex)
    for i in range(N):
        for j in range(i + 1, N):
            rij = np.linalg.norm(coords[i] - coords[j])
            Jij = ((-1)**(i + j)) / (rij**3)
            Jmat[i, j] = Jmat[j, i] = Jij
            H_iso += Jij * (Sx[i] @ Sx[j] + Sy[i] @ Sy[j] + Sz[i] @ Sz[j])

    kvec = np.array([0.4, -0.3])
    Sk = sum(np.exp(-1j * np.dot(kvec, coords[i])) * Sz[i] for i in range(N))
    comm = H_iso @ Sk - Sk @ H_iso
    comm_an = sum(
        1j * Jmat[i, j] * (np.exp(-1j * np.dot(kvec, coords[i])) - np.exp(-1j * np.dot(kvec, coords[j])))
        * (Sx[i] @ Sy[j] - Sy[i] @ Sx[j])
        for i in range(N) for j in range(i + 1, N)
    )
    assert np.max(np.abs(comm - comm_an)) < 1e-15

    S = 0.5
    M2_tr = np.real(np.trace(comm.conj().T @ comm)) / (N * 2**N)
    M2_an = (4.0 / 9.0) * (S**2 * (S + 1)**2) / N * sum(
        Jmat[i, j]**2 * np.sin(0.5 * np.dot(kvec, coords[i] - coords[j]))**2
        for i in range(N) for j in range(N) if i != j
    )
    assert abs(M2_tr - M2_an) < 1e-15

    # Finite-T spectral verification & Markov inequality
    evals, evecs = linalg.eigh(H_iso)
    beta = 2.0
    probs = np.exp(-beta * (evals - evals[0]))
    probs /= np.sum(probs)
    Sk_e = evecs.conj().T @ Sk @ evecs
    dE = evals[None, :] - evals[:, None]
    M2_spec = np.sum(probs[:, None] * (dE**2) * (np.abs(Sk_e)**2)) / N
    M2_op = np.real(np.sum(probs * np.diag(evecs.conj().T @ (comm.conj().T @ comm) @ evecs))) / N
    assert abs(M2_spec - M2_op) < 1e-14
    W_hi = np.sum(probs[:, None] * (np.abs(dE) >= 2.0) * (np.abs(Sk_e)**2)) / N
    assert W_hi <= M2_spec / 4.0 + 1e-15

    # Real-space M2(Phi) check
    alphas = np.array([1.2, -0.7, 0.5, 2.3])
    Phi_op = sum(alphas[i] * Sz[i] for i in range(N))
    c_phi = H_iso @ Phi_op - Phi_op @ H_iso
    M2_phi_tr = np.real(np.trace(c_phi.conj().T @ c_phi)) / (2**N)
    M2_phi_an = (1.0 / 9.0) * (S**2 * (S + 1)**2) * sum(
        Jmat[i, j]**2 * (alphas[i] - alphas[j])**2 for i in range(N) for j in range(N) if i != j
    )
    assert abs(M2_phi_tr - M2_phi_an) < 1e-14

    # 2-spin dipolar M_2(k=0) check
    S1x, S2x = site_op(2, 0, sx), site_op(2, 1, sx)
    S1y, S2y = site_op(2, 0, sy), site_op(2, 1, sy)
    S1z, S2z = site_op(2, 0, sz), site_op(2, 1, sz)
    H_dip2 = -2.0 * S1x @ S2x + S1y @ S2y + S1z @ S2z
    c_dip = H_dip2 @ (S1z + S2z) - (S1z + S2z) @ H_dip2
    M2_dip2 = np.real(np.trace(c_dip.conj().T @ c_dip)) / (2 * 4)
    assert abs(M2_dip2 - S**2 * (S + 1)**2) < 1e-15
    print("[PASS] Theorem A exact Hilbert-space commutator, M2(k), real-space M2(Phi), & dipolar identities verified to <1e-14.")

    # 4b. Theorem B: Exact KMS f-sum rule on non-conserving strongly-FM 4-spin chain
    H_fm = (
        -1.2 * (Sx[0] @ Sx[1] + Sy[0] @ Sy[1] + Sz[0] @ Sz[1])
        - 0.8 * (Sx[1] @ Sx[2] + Sy[1] @ Sy[2] + Sz[1] @ Sz[2])
        - 1.5 * (Sx[2] @ Sx[3] + Sy[2] @ Sy[3] + Sz[2] @ Sz[3])
        - 0.3 * (Sz[0] @ Sz[1] + Sz[1] @ Sz[2] + Sz[2] @ Sz[3])
        + 0.2 * (Sx[0] + Sx[1] + Sx[2] + Sx[3])
    )
    ev, ec = linalg.eigh(H_fm)
    pr = np.exp(-5.0 * (ev - ev[0]))
    pr /= np.sum(pr)
    rho = ec @ np.diag(pr) @ ec.conj().T
    C_03 = np.real(np.trace(rho @ Sz[0] @ Sz[3]))
    dE_fm = ev[None, :] - ev[:, None]
    for (i, j) in [(0, 1), (0, 2), (0, 3)]:
        Ai = ec.conj().T @ Sz[i] @ ec
        Bj = ec.conj().T @ Sz[j] @ ec
        lhs = 0.5 * np.real(np.sum((pr[:, None] - pr[None, :]) * dE_fm * Ai * Bj.T))
        c1 = H_fm @ Sz[i] - Sz[i] @ H_fm
        c2 = c1 @ Sz[j] - Sz[j] @ c1
        rhs = -0.5 * np.real(np.trace(rho @ c2))
        assert abs(lhs - rhs) < 1e-14
        if j - i >= 2:
            assert abs(lhs) < 1e-14
            # Verify S^+_{ij}(w>0) MUST have both positive and negative weights
            mask = dE_fm > 1e-12
            sw = 0.5 * np.real((pr[:, None] + pr[None, :]) * Ai * Bj.T)
            assert np.sum(sw[mask & (sw > 0)]) > 0.01 and np.sum(sw[mask & (sw < 0)]) < -0.01
    print(f"[PASS] Theorem B exact KMS f-sum rule verified (<1e-14): <S0z S3z>={C_03:+.4f}, f-sum(0,3)=0 forcing sign change.")

    # 4c. Quantitative 2D RKKY & Dipolar M2(pi/b)/(w0^2 M0) bounds at f0 = 5 GHz
    w0 = 2.0 * np.pi * 5e9
    a_at = 1.5e-9
    J0_at = KB * 50e-3  # Atalaya 2014: J0 = 50 mK at a = 1.5 nm
    print("\nQuantitative Theorem A bounds M2_iso(k=pi/b) / (w0^2 M0) at f0 = 5 GHz (RKKY J0=50mK, a=1.5nm):")
    for b_nm in [100.0, 200.0, 1000.0]:
        k_b = np.pi / (b_nm * 1e-9)
        for rmin_nm, lbl in [(1.5, "r_min=a=1.5nm"), (0.3, "r_min=0.3nm  ")]:
            rad_int, _ = integrate.quad(lambda r: (1.0 - special.j0(k_b * r)) / (r**5), rmin_nm * 1e-9, 100.0 / k_b, limit=200)
            frac = (J0_at / HBAR)**2 * (a_at**4) * np.pi * rad_int / (w0**2)
            print(f"  b={b_nm:6.1f}nm, {lbl}: W_(|w|>=w0)/M0 <= {frac:.3e}")
            assert frac < 1e-3

    # Dipolar k=0 M2 bound
    J_dip_coeff = (MU0 / (4.0 * np.pi)) * (G_E * MUB)**2
    for sigma, rmin_nm, lbl in [(5e17, 1.414, "Sendelbach (a=1.41nm)"), (2.2e17, 2.132, "de Graaf (a=2.13nm)")]:
        sum_Jd2 = (np.pi / 2.0) * sigma * (J_dip_coeff**2) / ((rmin_nm * 1e-9)**4)
        M2d_over_M0 = (9.0 / 4.0) * sum_Jd2 / (HBAR**2)
        print(f"  Dipolar k=0 [{lbl:21s}]: sqrt(M2/M0)/2pi = {np.sqrt(M2d_over_M0)/(2*np.pi)/1e6:5.2f} MHz, M2/(w0^2 M0) = {M2d_over_M0/w0**2:.3e}")
        assert M2d_over_M0 / w0**2 < 1e-4

    # 4d. Exact real-space conserved-exchange EMF gradient sum rule: Wg_grad / Br_grad = 1.50 * b/D
    gl_x128, gl_w128 = np.polynomial.legendre.leggauss(128)
    print("\nReal-space conserved-exchange EMF sum rule <dot_phi_wing^2>/<dot_phi_bridge^2>:")
    for b_val in [0.05, 0.01]:
        dz_g = 0.05 * b_val
        br_int, _ = integrate.quad(
            lambda x: ((2.0 / b_val) * (-(0.5*b_val - x)/((0.5*b_val - x)**2 + dz_g**2)
                                        - (0.5*b_val + x)/((0.5*b_val + x)**2 + dz_g**2)))**2,
            -0.5 * b_val, 0.5 * b_val, points=[-0.5*b_val + dz_g, 0.5*b_val - dz_g], epsrel=1e-9, limit=200
        )
        xb_a = 0.5 * b_val * gl_x128
        w_a = 0.5 * gl_w128
        def phi_bw(x0, y0):
            res = np.zeros_like(x0)
            for xbi, wi in zip(xb_a, w_a):
                dx = xbi - x0
                for y in (y0, 1.0 - y0):
                    r = np.sqrt(dx**2 + y**2 + dz_g**2)
                    hv = np.where(dx >= 0, np.log((r + dx)**2 / (y**2 + dz_g**2)), np.log((y**2 + dz_g**2) / (r - dx)**2))
                    res += wi * (1.0 / r) * (dx * y / (dx**2 + dz_g**2) + hv / np.pi)
            return res
        rs = np.concatenate([
            np.geomspace(0.05 * dz_g, 0.45 * b_val, 30),
            np.linspace(0.45 * b_val, 0.55 * b_val, 30)[1:],
            np.geomspace(0.55 * b_val, 10.0, 70)[1:]
        ])
        sg = np.linspace(1e-4, 1.0, 70)
        th_r = -0.5 * np.pi * (sg**3)
        dth_ds = 1.5 * np.pi * (sg**2)
        RR, TH = np.meshgrid(rs, th_r, indexing='ij')
        X0, Y0 = RR * np.cos(TH), RR * np.sin(TH)
        eps = 1e-4 * dz_g
        g2 = ((phi_bw(X0 + eps, Y0) - phi_bw(X0 - eps, Y0)) / (2.0 * eps))**2 + \
             ((phi_bw(X0, Y0 + eps) - phi_bw(X0, Y0 - eps)) / (2.0 * eps))**2
        wg_int = 4.0 * np.trapezoid(rs * np.trapezoid(g2 * dth_ds[None, :], sg, axis=1), rs)
        ratio = wg_int / br_int
        coeff = ratio / b_val  # since D = 1.0
        print(f"  D/b = {1.0/b_val:5.1f} (dz=0.05b): Wing/Bridge = {ratio:.5f} = {coeff:.3f} * (b/D)")
        assert 1.4 < coeff < 1.6

    # 4e. Theorem C: Curie-Weiss / Zeeman thermodynamic cluster-size bounds
    print("\nTheorem C (Curie-Weiss / Zeeman static cluster-size bounds):")
    for name, B_mT, T_mK, sigma in [
        ("Sendelbach 2008 / Atalaya 2014", 10.0, 50.0, 5.0e17),
        ("Rower 2023 (50 G, 35 mK)",        5.0, 35.0, 2.2e17),
        ("Gunzler 2025 (400 mT, 85 mK)",  400.0, 85.0, 2.2e17),
    ]:
        mu_max = (KB * T_mK * 1e-3) / (MUB * B_mT * 1e-3)
        L_fm = np.sqrt(mu_max / sigma) * 1e9
        L_gl = np.sqrt((mu_max**2) / sigma) * 1e9
        print(f"  {name:32s}: mu_c <= {mu_max:5.2f} mu_B -> L_c^FM <= {L_fm:5.2f} nm, L_c^glass <= {L_gl:5.2f} nm")
        assert L_fm < 20.0 and L_gl < 30.0
    print(f"  Compare N_c = sigma * b^2 at b = 200 nm: {1.2e16*(200e-9)**2:.0f} (Lanting 2020) to {5e17*(200e-9)**2:.0f} (Sendelbach 2008) spins.")


def check_section_5_quality_factor(local_results):
    print("\n" + "=" * 78)
    print("SECTION 5: TRANSMON QUALITY FACTOR Q = omega_0 / Gamma_1 SYNTHESIS")
    print("=" * 78)

    w0 = 2.0 * np.pi * 5e9
    T_bath = 20e-3
    x_Q = HBAR * w0 / (2.0 * KB * T_bath)
    F_Q = x_Q / np.tanh(x_Q)
    sqrt_EC_EJ = 0.1
    D_m = 20e-6

    # 5a. KR Eq. (9) baseline & exact local-regime wing-corrected Q
    print(f"Local-regime (xi(w0) << b) 1/f noise Q bounds (sqrt(EC/EJ)=0.1, D=20um, R_wing=200um):")
    for A_uPhi in [1.0, 3.0, 10.0]:
        A = A_uPhi * 1e-6
        Q_kr = sqrt_EC_EJ / (np.pi**2 * A**2)
        f_02 = local_results[(0.2, 200.0)][3]
        f_10 = local_results[(1.0, 200.0)][3]
        f_20 = local_results[(2.0, 200.0)][3]
        print(f"  A={A_uPhi:4.1f} uPhi0: Q_KR={Q_kr:.3e} -> Q_tot(b=0.2um)={Q_kr/f_02:.3e}, Q_tot(b=1um)={Q_kr/f_10:.3e}, Q_tot(b=2um)={Q_kr/f_20:.3e}")

    # 5b. Microscopic local 1/f calibration (zero free parameters beyond published sigma, lambda_max=20)
    print("\nMicroscopic local 1/f single-junction calibration (App. B Eqs. (60)-(61), lambda_max=20, D=20um, R_wing=200um):")
    for sigma, lab in [(2.2e17, "de Graaf 2017 (2.2e17 m^-2)"), (5.0e17, "Sendelbach 2008 (5.0e17 m^-2)")]:
        for b_um in [1.0, 0.2]:
            D_b = 20.0 / b_um
            wS11_br = sigma * (L_M**2) * (np.pi / 20.0) * (4.0 * np.pi**2 / 3.0) * D_b
            A_eff = (1.0 / (2.0 * np.pi)) * np.sqrt(wS11_br) * 1e6
            Q_br = np.sqrt(2.0) * sqrt_EC_EJ / wS11_br
            Q_tot = Q_br / local_results[(b_um, 200.0)][3]
            print(f"  {lab:30s}, b={b_um:3.1f}um: A_br={A_eff:.2f} uPhi0, Q_br={Q_br:.3e}, Q_tot={Q_tot:.3e}")

    # 5c. Brillouin-zone-truncated conserved spin diffusion Q (including quantum FDT F_Q=6.0 at 5 GHz, 20 mK)
    print(f"\nBrillouin-zone-truncated (k_max=pi/a) conserved spin diffusion Q (f0=5GHz, T=20mK, F_Q={F_Q:.3f}):")
    for b_um in [1.0, 0.2]:
        b_m = b_um * 1e-6
        D_b = D_m / b_m
        print(f"  Bridge D=20um, b={b_um}um (D/b={D_b:.0f}):")
        for name, Ds, sigma in [
            ("Lanting 2014 (3 um^2/s, 1e17)",   3e-12, 1.0e17),
            ("Lanting 2014 (30 um^2/s, 1e17)", 30e-12, 1.0e17),
            ("Lanting 2020 (3 um^2/s, 1.2e16)", 3e-12, 1.2e16),
            ("Faoro-Ioffe (1000 um^2/s, 1e16)", 1e-9,  1.0e16),
            ("Atalaya RKKY (2e4 um^2/s, 5e17)", 2e-8,  5.0e17),
        ]:
            a = sigma**(-0.5)
            xi = np.sqrt(Ds / w0)
            r = xi / b_m
            q_max = np.pi * b_m / (2.0 * a)
            qg = np.concatenate([np.linspace(1e-6, min(50.0, q_max), 8000), np.geomspace(min(50.0, q_max), q_max, 8000)[1:]]) if q_max > 50 else np.linspace(1e-6, q_max, 8000)
            u = 2.0 * r * qg
            I_c = (2.0 / np.pi) * np.trapezoid((F_imag(qg)**2) * (u**2) / (1.0 + u**4), qg)
            n_max = int(np.floor(2.0 * q_max / np.pi))
            n_odd = np.arange(1, max(2, n_max + 1), 2, dtype=float)
            u_n = 2.0 * r * (n_odd * np.pi / 2.0)
            I_n = 2.0 * np.sum((F_imag(n_odd * np.pi / 2.0)**2) * (u_n**2) / (1.0 + u_n**4))
            Q_c = np.sqrt(2.0) * sqrt_EC_EJ / (2.0 * sigma * (L_M**2) * F_Q * D_b * I_c)
            Q_n = np.sqrt(2.0) * sqrt_EC_EJ / (2.0 * sigma * (L_M**2) * F_Q * D_b * I_n)
            print(f"    {name:34s}: Q_Neum(F_Q)={Q_n:.2e}, Q_cont(F_Q)={Q_c:.2e}")
            if Ds <= 1e-9:
                assert Q_c > 1e11 and Q_n > 1e12


def main():
    t0 = time.time()
    _, _, bridge_I = check_section_1_bridge_kernels()
    local_results = check_section_2_wing_and_crossovers(bridge_I)
    check_section_3_frequency_scaling()
    check_section_4_exact_theorems()
    check_section_5_quality_factor(local_results)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED in {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
