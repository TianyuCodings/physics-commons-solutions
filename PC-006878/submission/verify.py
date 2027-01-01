#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-006878 (PC-6878):
"Frequency dependence of surface-spin correlations in transmon relaxation"

Reproduces and certifies all analytical identities, exact 2D electromagnetic
Faraday-loss integrals and FFT crossovers (D/b = 20 and D/b = 100), UV- vs
IR-anchored frequency-scaling laws (including Sank et al. arXiv:1111.2890 and
Braumuller et al. arXiv:2002.09372 reconciliation and consistent ceilings),
exact all-temperature and high-temperature quantum sum rules (Theorems A1, A2,
B), static thermodynamic bounds (Theorem C), and regime-resolved transmon
quality-factor Q = omega_0 / Gamma_1 evaluations reported in SOLUTION.md.

Dependencies: Python 3 standard library, numpy, scipy only (no network).
"""

import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy import integrate, linalg, optimize, special

# ==============================================================================
# PHYSICAL CONSTANTS (SI / CODATA 2018)
# ==============================================================================
HBAR = 1.054571817e-34       # J s
H_PLANCK = 2.0 * np.pi * HBAR
KB = 1.380649e-23            # J / K
EV = 1.602176634e-19         # J / eV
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
        tilde_f(q) = int_{-1}^1 e^{-i q u} ln|(1-u)/(1+u)| du = +i * F_imag(q),
        F_imag(q) = (2/q) * [sin(q)*Si(2q) + cos(q)*(Ci(2q) - gamma_E - ln(2q))].
    """
    q = np.asarray(q, dtype=float)
    scalar = q.ndim == 0
    q = np.atleast_1d(q)
    out = np.empty_like(q)
    small = np.abs(q) < 1e-4
    qs = q[small]
    out[small] = 2.0 * qs * (1.0 - (1.0 / 9.0) * qs**2)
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

    # 1a. Verify closed-form F_imag(q) (and small-q Taylor 1 - q^2/9) against direct real-space quadrature
    max_err_F = 0.0
    for qt in [1e-5, 0.01, 0.1, 0.5, 2.0, 10.0, 30.0]:
        num, _ = integrate.quad(
            lambda u: 2.0 * np.sin(qt * u) * np.log((1.0 + u) / (1.0 - u)),
            0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=300
        )
        err = abs(F_imag(qt) - num)
        max_err_F = max(max_err_F, err)
    c2_num = (F_imag(0.01) / (2.0 * 0.01) - 1.0) / (0.01**2)
    assert abs(c2_num + 1.0 / 9.0) < 1e-5
    print(f"[PASS] Closed-form F_imag(q) vs quadrature max error: {max_err_F:.3e} (q^2 coeff={c2_num:.7f}, exact -1/9)")
    assert max_err_F < 1e-11

    # 1b. Parseval identity: continuous & Neumann discrete sum -> 4*pi^2/3
    qgrid = np.concatenate([
        np.geomspace(1e-6, 0.5, 4000),
        np.linspace(0.5, 50.0, 20001)[1:],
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

    # 1d. Small-r asymptotes for conserved diffusion (z=2)
    r_test = 5e-4
    val_c = bridge_I(r_test, "diff", "cont")
    L = np.log(1.0 / r_test) + GAMMA_E
    as_c = (8.0 * r_test / np.pi) * ((np.pi**2 / 4.0 + L**2) * I0_ex + 2.0 * L * I1_ex + I2_ex)
    val_n = bridge_I(1e-4, "diff", "neum")
    as_n = np.sqrt(2.0) * (np.pi**2) * 1e-4
    print("Small-r conserved diffusion asymptotes:")
    print(f"  Continuous (r=5e-4): num={val_c:.6f} vs asymp={as_c:.6f} (rel err {(val_c/as_c-1)*100:+.3f}%)")
    print(f"  Neumann    (r=1e-4): num={val_n:.6f} vs asymp={as_n:.6f} (rel err {(val_n/as_n-1)*100:+.3f}%)")
    assert abs(val_c / as_c - 1.0) < 1e-3
    assert abs(val_n / as_n - 1.0) < 2e-3

    # 1e. Large-r asymptotes:
    # OZ and Diff: (2/9)*(15 - pi^2) / r^2
    # Model B (u^2/(1+u^8)): 1/(8*cos(pi/8)) / r^3
    c_large_ex = (2.0 / 9.0) * (15.0 - np.pi**2)
    c_mB_ex = 1.0 / (8.0 * np.cos(np.pi / 8.0))
    r_big = 50.0
    c_oz_big = (r_big**2) * bridge_I(r_big, "oz", "cont")
    c_df_big = (r_big**2) * bridge_I(r_big, "diff", "cont")
    c_mB_big = (r_big**3) * bridge_I(r_big, "modelB", "cont")
    c_mB_100 = (100.0**3) * bridge_I(100.0, "modelB", "cont")
    c_mB_500 = (500.0**3) * bridge_I(500.0, "modelB", "cont")
    print(f"Large-r (r=50) OZ/Diff coeff (exact 2(15-pi^2)/9 = {c_large_ex:.6f}): OZ={c_oz_big:.6f}, Diff={c_df_big:.6f}")
    print(f"Large-r Model B coeff (exact 1/(8cos(pi/8)) = {c_mB_ex:.6f}): r=50 -> {c_mB_big:.6f}, r=100 -> {c_mB_100:.6f}, r=500 -> {c_mB_500:.6f}")
    assert abs(c_oz_big / c_large_ex - 1.0) < 1e-2
    assert abs(c_df_big / c_large_ex - 1.0) < 1e-2
    assert abs(c_mB_big / c_mB_ex - 1.0) < 1e-4
    assert abs(c_mB_100 / c_mB_ex - 1.0) < 3e-5
    assert abs(c_mB_500 / c_mB_ex - 1.0) < 1e-5

    # 1f. Peaks of I_diff(r) and I_modelB(r)
    pk_c = optimize.minimize_scalar(lambda r: -bridge_I(r, "diff", "cont"), bounds=(0.05, 1.0), method="bounded")
    pk_n = optimize.minimize_scalar(lambda r: -bridge_I(r, "diff", "neum"), bounds=(0.05, 1.0), method="bounded")
    pk_mB = optimize.minimize_scalar(lambda r: -bridge_I(r, "modelB", "cont"), bounds=(0.05, 1.0), method="bounded")
    print(f"Conserved diffusion bridge peak: cont r={pk_c.x:.4f} (I={-pk_c.fun:.4f}), Neum r={pk_n.x:.4f} (I={-pk_n.fun:.4f})")
    print(f"Conserved Model B bridge peak:   cont r={pk_mB.x:.4f} (I={-pk_mB.fun:.4f})")

    return qgrid, F2, bridge_I


def check_section_2_wing_and_crossovers(bridge_I):
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT BIOT-SAVART WING CORRECTION & 2D FFT CROSSOVERS")
    print("=" * 78)

    # 2a. Verify Eq. (34) against exact Biot-Savart of Eq. (44) supercurrent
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
    print("[PASS] Exact wing angular coeffs (both wings):")
    print(f"  Near-wing (b<<r<<D): t1=4-pi={t1:.6f}, t2=pi={t2:.6f}, t3=pi={t3:.6f} -> C_near = 2(4+pi) = {C_near_ex:.6f} ({C_near_ex/(2*np.pi):.4f}x KR 2pi)")
    print(f"  Far-wing  (D<<r<<R): C_far = 8*pi = {C_far_ex:.6f} (4.0000x KR 2pi)")

    # 2c. Exact closed-form 2D FT of Eq. (42) & Parseval identity
    pars_2d, _ = integrate.quad(
        lambda p: (np.pi**2 + (np.log((1.0 - abs(np.sin(p))) / (1.0 + abs(np.sin(p)))))**2) / (4.0 * np.pi**2),
        0.0, 2.0 * np.pi, points=[0.5*np.pi, np.pi, 1.5*np.pi], epsrel=1e-10
    )
    assert abs(pars_2d - np.pi) < 1e-9
    print(f"[PASS] Exact 2D wing FT Parseval identity: (1/4pi^2) int |H_42|^2 dphi = {pars_2d:.8f} (exact pi={np.pi:.8f})")

    # Conserved wing plateaus
    for name, p in [("Diff (z=2)", 2.0), ("Model B (z=4)", 6.0), ("ADM anomalous", 1.0)]:
        I_p_num, _ = integrate.quad(lambda u: u / (1.0 + u**(2.0 + p)), 0.0, np.inf)
        I_p_ex = np.pi / ((2.0 + p) * np.sin(2.0 * np.pi / (2.0 + p)))
        assert abs(I_p_num - I_p_ex) < 1e-11
        print(f"  Conserved wing plateau [{name:13s}]: near={C_near_ex*I_p_ex:6.3f}, far={C_far_ex*I_p_ex:6.3f}")

    # 2d. Zero-padded 2D FFT helper for arbitrary D/b
    gl_x16, gl_w16 = np.polynomial.legendre.leggauss(16)

    def build_wing_fft(Db, Nx, Ny, h_step):
        D = 1.0
        b_val = D / Db
        xs = (np.arange(Nx) - Nx / 2.0 + 0.5) * h_step
        ys = -(np.arange(Ny) + 0.5) * h_step
        X0, Y0 = np.meshgrid(xs, ys, indexing='ij')
        dz = 0.25 * h_step
        phi_w = np.zeros_like(X0)
        phi_42 = np.zeros_like(X0)
        for xbi, wi in zip(0.5 * b_val * gl_x16, gl_w16):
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

    # --- D/b = 20 (b = 1.0 um, D = 20 um, sqrt(A_wing) = 9.05 D = 181 um) ---
    b20 = 1.0 / 20.0
    h20 = b20 / 4.0
    Nx20, Ny20 = 1024, 512
    phi_wing, P_ex20, _, K2_20 = build_wing_fft(20.0, Nx20, Ny20, h20)

    # Neumann BC on wing at y=0 (even reflection)
    Px, Py = 2 * Nx20, 2 * Ny20
    phi_even = np.concatenate([phi_wing[:, ::-1], phi_wing], axis=1)
    Py_n = 4 * Ny20
    wy_n = np.ones(Py_n // 2 + 1)
    wy_n[1:-1] = 2.0
    F_n = np.fft.rfft2(phi_even, s=(Px, Py_n))
    P_n20 = (np.abs(F_n)**2) * (h20 * h20 / (Px * Py_n)) * wy_n[None, :]
    kx20 = 2.0 * np.pi * np.fft.fftfreq(Px, d=h20)
    ky_n20 = 2.0 * np.pi * np.fft.rfftfreq(Py_n, d=h20)
    K2_n20 = kx20[:, None]**2 + ky_n20[None, :]**2

    local_real = 2.0 * np.sum(phi_wing**2) * h20 * h20
    assert abs(np.sum(P_ex20) / local_real - 1.0) < 1e-10
    assert abs(np.sum(P_n20) / local_real - 1.0) < 1e-10
    R_eff = np.sqrt(Nx20 * Ny20) * h20
    print(f"\n[PASS] 2D FFT Parseval exact (D/b=20, sqrt(A_wing)={R_eff:.2f}D): local={local_real:.3f}")

    def eval_wing(r, b_val, P_arr, K2_arr, kern):
        u2 = K2_arr * (r * b_val)**2
        if kern == "oz": return float(np.sum(P_arr / (1.0 + u2)))
        elif kern == "diff": return float(np.sum(P_arr * u2 / (1.0 + u2**2)))
        elif kern == "modelB": return float(np.sum(P_arr * u2 / (1.0 + u2**4)))
        elif kern == "adm": return float(np.sum(P_arr * u2 / (1.0 + u2**1.5)))

    cross20 = {}
    r10x20 = {}
    for kern in ["oz", "diff", "modelB", "adm"]:
        cross20[kern] = optimize.brentq(
            lambda r: 20.0 * bridge_I(r, kern, "cont") - eval_wing(r, b20, P_ex20, K2_20, kern),
            0.05, 20.0
        )
    for kern in ["oz", "modelB", "diff"]:
        r10x20[kern] = optimize.brentq(
            lambda r: eval_wing(r, b20, P_ex20, K2_20, kern) - 9.0 * 20.0 * bridge_I(r, kern, "cont"),
            0.5, 20.0
        )
    rc_kr = optimize.brentq(
        lambda r: 20.0 * bridge_I(r, "oz", "cont") - 2.0 * np.pi * np.log(R_eff * 20.0 / r),
        0.05, 20.0
    )
    rc_diff_n = optimize.brentq(
        lambda r: 20.0 * bridge_I(r, "diff", "neum") - eval_wing(r, b20, P_n20, K2_n20, "diff"),
        0.1, 20.0
    )
    # 3-grid convergence at D/b=20: h=b/2, b/4, b/8
    _, P_ex_c, _, K2_c = build_wing_fft(20.0, Nx20 // 2, Ny20 // 2, 2.0 * h20)
    _, P_ex_f, _, K2_f = build_wing_fft(20.0, 2 * Nx20, 2 * Ny20, 0.5 * h20)
    rc_oz_c = optimize.brentq(lambda r: 20.0 * bridge_I(r, "oz", "cont") - eval_wing(r, b20, P_ex_c, K2_c, "oz"), 0.05, 20.0)
    rc_diff_c = optimize.brentq(lambda r: 20.0 * bridge_I(r, "diff", "cont") - eval_wing(r, b20, P_ex_c, K2_c, "diff"), 0.05, 20.0)
    rc_oz_f = optimize.brentq(lambda r: 20.0 * bridge_I(r, "oz", "cont") - eval_wing(r, b20, P_ex_f, K2_f, "oz"), 0.05, 20.0)
    rc_diff_f = optimize.brentq(lambda r: 20.0 * bridge_I(r, "diff", "cont") - eval_wing(r, b20, P_ex_f, K2_f, "diff"), 0.05, 20.0)
    assert abs(rc_oz_f / cross20["oz"] - 1.0) < 0.02
    assert abs(rc_diff_f / cross20["diff"] - 1.0) < 0.02
    rc_oz_extrap = 2.0 * rc_oz_f - cross20["oz"]
    rc_diff_extrap = 2.0 * rc_diff_f - cross20["diff"]

    print("\nExact 2D FFT crossover xi_cross / b at D/b = 20, sqrt(A_wing) = 9.05 D (181 um):")
    print(f"  KR Eq. (43) approx    : {rc_kr:.4f}")
    print(f"  Exact Eq.(34) + OZ    : {cross20['oz']:.4f}  (h=b/2: {rc_oz_c:.4f}, h=b/8: {rc_oz_f:.4f}, O(h)->0: {rc_oz_extrap:.4f}; 10x Q drop at xi/b = {r10x20['oz']:.3f})")
    print(f"  Conserved Model B     : {cross20['modelB']:.4f}  (10x Q drop at xi/b = {r10x20['modelB']:.3f})")
    print(f"  Conserved Diff (cont) : {cross20['diff']:.4f}  (h=b/2: {rc_diff_c:.4f}, h=b/8: {rc_diff_f:.4f}, O(h)->0: {rc_diff_extrap:.4f}; 10x Q drop at xi/b = {r10x20['diff']:.3f})")
    print(f"  Conserved Diff (Neum) : {rc_diff_n:.4f}")
    print(f"  ADM anomalous (K_1)   : {cross20['adm']:.4f}")

    # --- D/b = 100 (b = 0.2 um, D = 20 um, matched sqrt(A_wing) = 9.05 D = 181 um) ---
    b100 = 1.0 / 100.0
    h100 = b100 / 2.0
    Nx100, Ny100 = 2560, 1280  # 12.8 D x 6.4 D -> sqrt(A_wing) = 9.05 D!
    phi_w100, P_ex100, _, K2_100 = build_wing_fft(100.0, Nx100, Ny100, h100)
    local100 = 2.0 * np.sum(phi_w100**2) * h100 * h100
    assert abs(np.sum(P_ex100) / local100 - 1.0) < 1e-10
    cross100 = {}
    r10x100 = {}
    for kern in ["oz", "modelB", "diff"]:
        cross100[kern] = optimize.brentq(
            lambda r: 100.0 * bridge_I(r, kern, "cont") - eval_wing(r, b100, P_ex100, K2_100, kern),
            0.1, 30.0
        )
        r10x100[kern] = optimize.brentq(
            lambda r: eval_wing(r, b100, P_ex100, K2_100, kern) - 9.0 * 100.0 * bridge_I(r, kern, "cont"),
            0.5, 60.0
        )
    # Grid convergence check on 8D x 4D domain at D/b=100 (h=0.5b vs h=0.3125b)
    _, P100_c, _, K100_c = build_wing_fft(100.0, 1600, 800, 0.5 * b100)
    _, P100_f, _, K100_f = build_wing_fft(100.0, 2560, 1280, 0.3125 * b100)
    rc100_mB_c = optimize.brentq(lambda r: 100.0 * bridge_I(r, "modelB", "cont") - eval_wing(r, b100, P100_c, K100_c, "modelB"), 0.1, 30.0)
    rc100_mB_f = optimize.brentq(lambda r: 100.0 * bridge_I(r, "modelB", "cont") - eval_wing(r, b100, P100_f, K100_f, "modelB"), 0.1, 30.0)
    assert abs(rc100_mB_f / rc100_mB_c - 1.0) < 0.015

    # Closed-form asymptotic crossover scaling laws
    c_cross_diff = np.sqrt(4.0 * (15.0 - np.pi**2) / (9.0 * np.pi * (4.0 + np.pi)))
    P_mB_ex = C_near_ex * np.pi / (4.0 * np.sqrt(2.0))
    c_cross_mB = ((1.0 / (8.0 * np.cos(np.pi / 8.0))) / P_mB_ex)**(1.0 / 3.0)
    assert abs(cross100["modelB"] / (c_cross_mB * 100.0**(1.0 / 3.0)) - 1.0) < 0.01
    assert abs(cross100["diff"] / (c_cross_diff * np.sqrt(100.0)) - 1.0) < 0.03

    print("\nExact 2D FFT crossover xi_cross / b at D/b = 100 (b=0.2um, D=20um), sqrt(A_wing) = 9.05 D (181 um):")
    print(f"  Exact Eq.(34) + OZ    : {cross100['oz']:.4f} ({cross100['oz']*200:.1f} nm; 10x Q drop at xi/b = {r10x100['oz']:.3f} = {r10x100['oz']*200:.1f} nm)")
    print(f"  Conserved Model B     : {cross100['modelB']:.4f} ({cross100['modelB']*200:.1f} nm; 10x Q drop at xi/b = {r10x100['modelB']:.3f} = {r10x100['modelB']*200:.1f} nm; 8D grid conv {rc100_mB_c:.4f}->{rc100_mB_f:.4f})")
    print(f"  Conserved Diff (cont) : {cross100['diff']:.4f} ({cross100['diff']*200:.1f} nm; 10x Q drop at xi/b = {r10x100['diff']:.3f} = {r10x100['diff']*200:.1f} nm)")
    print(f"  Asymptotic laws: Diff = {c_cross_diff:.4f}*(D/b)^(1/2) -> {c_cross_diff*np.sqrt(20):.3f} (20), {c_cross_diff*np.sqrt(100):.3f} (100), {c_cross_diff*np.sqrt(200):.3f} (200)")
    print(f"                   ModB = {c_cross_mB:.4f}*(D/b)^(1/3) -> {c_cross_mB*20**(1/3):.3f} (20), {c_cross_mB*100**(1/3):.3f} (100), {c_cross_mB*200**(1/3):.3f} (200)")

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

    # Build fine near-wing grids for spectral-split evaluation at small xi << h_coarse (resolves conserved kernels down to 10 nm)
    _, P_uv20, _, K2_uv20 = build_wing_fft(20.0, 2048, 1024, b20 / 128.0)   # 0.8D x 0.4D, h = 7.81 nm at b=1um
    _, P_uv100, _, K2_uv100 = build_wing_fft(100.0, 2048, 1024, b100 / 64.0)  # 0.32D x 0.16D, h = 3.125 nm at b=0.2um
    ksplit2_20 = (np.pi / (2.0 * (0.5 * h20)))**2
    ksplit2_100 = (np.pi / (2.0 * h100))**2

    def eval_wing_split(r, b_val, Pc, K2c, Pf, K2f, ks2, kern):
        mc = K2c < ks2
        mf = K2f >= ks2
        uc = K2c[mc] * (r * b_val)**2
        uf = K2f[mf] * (r * b_val)**2
        if kern == "oz":
            fc, ff = 1.0 / (1.0 + uc), 1.0 / (1.0 + uf)
        elif kern == "diff":
            fc, ff = uc / (1.0 + uc**2), uf / (1.0 + uf**2)
        elif kern == "modelB":
            fc, ff = uc / (1.0 + uc**4), uf / (1.0 + uf**4)
        elif kern == "adm":
            fc, ff = uc / (1.0 + uc**1.5), uf / (1.0 + uf**1.5)
        return float(np.sum(Pc[mc] * fc) + np.sum(Pf[mf] * ff))

    fft_models = {
        20: (b20, P_ex_f, K2_f, P_uv20, K2_uv20, ksplit2_20, eval_wing_split),
        100: (b100, P_ex100, K2_100, P_uv100, K2_uv100, ksplit2_100, eval_wing_split),
    }
    return local_results, fft_models


def check_section_3_frequency_scaling():
    print("\n" + "=" * 78)
    print("SECTION 3: FREQUENCY SCALING, UV-VS-IR ANCHORING, SANK-BRAUMULLER & CEILINGS")
    print("=" * 78)

    w0_5 = 2.0 * np.pi * 5e9
    print(f"Qubit frequency band: f0 in [3, 8] GHz (ref 5 GHz: w0={w0_5:.4e} rad/s, hbar*w0/kB={HBAR*w0_5/KB*1e3:.2f} mK)")

    # Track every UV-anchored 5 GHz and 3 GHz value to assert ceiling consistency!
    uv_5G_nm = []
    uv_3G_nm = []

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
        xi_1Hz = np.sqrt(Ds / (2.0 * np.pi * 1.0))
        xi_1kHz = np.sqrt(Ds / (2.0 * np.pi * 1e3))
        xi_3G = np.sqrt(Ds / (2.0 * np.pi * 3e9))
        xi_5G = np.sqrt(Ds / (2.0 * np.pi * 5e9))
        xi_8G = np.sqrt(Ds / (2.0 * np.pi * 8e9))
        f_uv = Ds / (2.0 * np.pi * a**2)
        print(f"  {name:24s}: xi(1Hz)={xi_1Hz*1e6:6.3f}um, xi(1kHz)={xi_1kHz*1e9:7.2f}nm, xi(3-8GHz)=[{xi_8G*1e9:.4f},{xi_3G*1e9:.4f}]nm (5GHz:{xi_5G*1e9:.4f}nm, a={a*1e9:.2f}nm, f_UV={f_uv:.2e}Hz)")
        # Continuum breakdown: formal diffusion length is strictly below spin spacing a even at 3 GHz!
        assert xi_3G < a
        assert f_uv < 3e9
        uv_5G_nm.append((f"Diff:{name}", xi_5G * 1e9))
        uv_3G_nm.append((f"Diff:{name}", xi_3G * 1e9))

    # Lanting 2014 D_s = 3-30 um^2/s evaluated in Sank's (1e-3 - 0.1 Hz) & Braumuller's (10 kHz - 1 MHz) bands!
    print("  Lanting 2014 (D_s=3-30 um^2/s) in Sank & Braumuller bands:")
    for f_hz, band in [(1e-3, "Sank low (1 mHz)"), (1e-2, "Sank mid (10 mHz)"), (1e-1, "Sank high (0.1 Hz)"), (1e4, "Braum low (10 kHz)"), (1e6, "Braum high (1 MHz)")]:
        lo = np.sqrt(3e-12 / (2.0 * np.pi * f_hz))
        hi = np.sqrt(30e-12 / (2.0 * np.pi * f_hz))
        print(f"    {band:20s}: xi = [{lo*1e6:.4f}, {hi*1e6:.4f}] um  ([{lo*1e9:.2f}, {hi*1e9:.2f}] nm)")
    assert 6.0 < np.sqrt(30e-12 / (2.0 * np.pi * 1e-3)) * 1e6 < 400.0
    assert np.sqrt(30e-12 / (2.0 * np.pi * 1e4)) * 1e9 < 400.0

    for b_nm in [100.0, 200.0, 1000.0]:
        Ds_req_5G = w0_5 * (b_nm * 1e-9)**2
        print(f"  Required D_s for xi(5GHz)=b={b_nm:6.1f}nm: {Ds_req_5G*1e12:.2e} um^2/s [{Ds_req_5G/30e-12:.2e}x Lanting max]")

    # Class II-A: Model B (Nava Aquino & de Sousa 2022 App. A Eq. (A19))
    print("\n[Class II-A] Critical Model B (Nava Aquino & de Sousa 2022 HA, lam = d0 kB Tc a^4 / (4 hbar)):")
    for name, Tc_mK, a_nm, d0 in [
        ("Lanting 2020 (Tc=5.7mK, a=9.13nm, d0=1)", 5.7, 9.13, 1.0),
        ("Sendelbach 2008 (Tf=55mK, a=1.41nm, d0=1)", 55.0, 1.41, 1.0),
        ("Ray 2026 (T_BKT=121mK, a=0.48nm, d0=1)", 121.0, 0.48, 1.0),
        ("Upper env (Tc=121mK, a=3.16nm, d0=10)", 121.0, 3.16, 10.0),
    ]:
        lam = d0 * KB * (Tc_mK * 1e-3) * (a_nm * 1e-9)**4 / (4.0 * HBAR)
        xi_1Hz = (lam / (2.0 * np.pi))**0.25
        xi_3G = (lam / (2.0 * np.pi * 3e9))**0.25
        xi_5G = (lam / w0_5)**0.25
        print(f"  {name:41s}: xi(1Hz)={xi_1Hz*1e9:7.2f}nm, xi(5GHz)={xi_5G*1e9:5.3f}nm, xi(3GHz)={xi_3G*1e9:5.3f}nm (a0={a_nm:.2f}nm)")
        if d0 == 1.0:
            assert xi_5G * 1e9 < a_nm  # All d0=1 Model B entries also fall below lattice spacing a_0 at 5 GHz!
        uv_5G_nm.append((f"ModelB:{name}", xi_5G * 1e9))
        uv_3G_nm.append((f"ModelB:{name}", xi_3G * 1e9))

    # Class II-B: UV-Anchored Power-Law / ADM Anomalous Subdiffusion (INCLUDING z=5/3=1.67 and z=2!)
    print("\n[Class II-B] UV-Anchored Power-Law / ADM Scaling (xi_UV(w) = a_UV * (f_UV/f)^(1/z)):")
    a_dg = 2.13e-9        # de Graaf 2017 (sigma = 2.2e17 m^-2)
    a_ray = 0.48e-9       # Ray 2026 O2 lattice spacing
    a_at_min = 0.30e-9    # Atalaya 2014 minimum atomic pair spacing
    f_uv_at = 130e9       # Atalaya 2014 J_0,max / h (6.25 K)
    f_uv_ray = 1.0e12     # Ray 2026 max NN O2 exchange (4.1 meV / h ~ 0.99 THz -> 1.0 THz envelope)
    f_uv_ray_exact = 4.1e-3 * EV / H_PLANCK  # 0.991 THz
    prev_xi_5G = np.inf
    adm_rows = [
        (5.0 / 3.0,  "ADM low-T lower (alpha=0.70, z=5/3)"),
        (2.0,        "Diff / ADM low-T (alpha=0.75, z=2)"),
        (10.0 / 3.0, "ADM high-T lower (alpha=0.70, z=10/3)"),
        (3.75,       "2D Ising Model B (z=3.75)"),
        (4.0,        "Gaussian Model B (z=4)"),
        (5.0,        "ADM high-T 0.80 / low-T 0.90 (z=5)"),
        (10.0,       "ADM high-T 0.90 / low-T 0.95 (z=10)"),
        (20.0,       "ADM high-T upper (alpha=0.95, z=20)"),
    ]
    for z, desc in adm_rows:
        xi5_130 = a_dg * (f_uv_at / 5e9)**(1.0 / z) * 1e9
        xi5_1T = a_dg * (f_uv_ray / 5e9)**(1.0 / z) * 1e9
        xi3_1T = a_dg * (f_uv_ray / 3e9)**(1.0 / z) * 1e9
        xi5_matched_ray = a_ray * (f_uv_ray_exact / 5e9)**(1.0 / z) * 1e9
        xi5_matched_at = a_at_min * (f_uv_at / 5e9)**(1.0 / z) * 1e9
        assert xi5_1T < prev_xi_5G  # Strict UV-anchor monotonicity: d(xi_UV)/dz < 0!
        prev_xi_5G = xi5_1T
        uv_5G_nm.append((f"UV-ADM z={z:.2f}", xi5_1T))
        uv_3G_nm.append((f"UV-ADM z={z:.2f}", xi3_1T))
        print(f"  z={z:5.2f} [{desc:38s}]: 5GHz(130G)={xi5_130:5.2f}nm, 5GHz(1T)={xi5_1T:5.2f}nm, 3GHz(1T)={xi3_1T:5.2f}nm | matched(Ray={xi5_matched_ray:5.2f}nm, At={xi5_matched_at:4.2f}nm)")
    print("[PASS] UV-anchor monotonicity verified: xi_UV(w0) strictly decreases with z for f_UV > f0.")

    # Class II-C: IR-Anchored Power-Law Scaling (Sank et al. arXiv:1111.2890 & Braumuller et al. arXiv:2002.09372)
    print("\n[Class II-C] IR-Anchored Power-Law Scaling (xi_IR(w0) = xi_IR * (f_IR/f0)^(1/z)):")
    # Verify strict IR-anchor monotonicity: d(xi_IR)/dz > 0!
    for f_ir in [0.1, 1e-3]:
        print(f"  Sank et al. (6-400 um) anchored at f_IR = {f_ir} Hz:")
        prev_ir = 0.0
        for z in [2.0, 3.75, 4.0, 5.0, 10.0]:
            fac_5G = (f_ir / 5e9)**(1.0 / z)
            fac_3G = (f_ir / 3e9)**(1.0 / z)
            fac_10k = (f_ir / 1e4)**(1.0 / z)
            fac_100k = (f_ir / 1e5)**(1.0 / z)
            fac_1M = (f_ir / 1e6)**(1.0 / z)
            xi5_lo, xi5_hi = 6e3 * fac_5G, 400e3 * fac_5G
            xi3_lo, xi3_hi = 6e3 * fac_3G, 400e3 * fac_3G
            f_uv_lo = f_ir * (6e-6 / a_dg)**z
            f_uv_hi = f_ir * (400e-6 / a_dg)**z
            assert xi5_hi > prev_ir  # Strict IR-anchor monotonicity: d(xi_IR)/dz > 0!
            prev_ir = xi5_hi
            print(f"    z={z:4.2f}: 5GHz=[{xi5_lo:6.2f}, {xi5_hi:8.1f}]nm | 3GHz=[{xi3_lo:6.2f}, {xi3_hi:8.1f}]nm | 10kHz=[{6*fac_10k:.3f}, {400*fac_10k:.2f}]um | 100kHz=[{6*fac_100k:.3f}, {400*fac_100k:.2f}]um | 1MHz=[{6*fac_1M:.3f}, {400*fac_1M:.2f}]um | f_UV(2.13nm)=[{f_uv_lo:.2e}, {f_uv_hi:.2e}]Hz")
    # Certify exact reviewer-checked Sank z=4 numbers from 0.1 Hz -> 5 GHz (12.69 - 845.90 nm)
    sank_z4_lo = 6e3 * (0.1 / 5e9)**0.25
    sank_z4_hi = 400e3 * (0.1 / 5e9)**0.25
    assert abs(sank_z4_lo - 12.688) < 0.01 and abs(sank_z4_hi - 845.897) < 0.01
    print("[PASS] IR-anchor monotonicity verified: xi_IR(w0) strictly increases with z for f_IR < f0.")

    # Braumuller et al. anchor (xi <= 0.4 um at 10 kHz - 1 MHz) & joint Sank-Braumuller z=4 constraint
    print("\n  Braumuller et al. (xi <= 0.4 um at 10 kHz - 1 MHz) & joint Sank-Braumuller constraint:")
    for f_ir, lbl in [(1e4, "10 kHz"), (1e5, "100 kHz"), (1e6, "1 MHz")]:
        print(f"    Braumuller f_IR = {lbl} (xi_IR <= 400 nm):")
        for z in [2.0, 3.75, 4.0, 5.0, 10.0, 20.0]:
            xi5 = 400.0 * (f_ir / 5e9)**(1.0 / z)
            xi3 = 400.0 * (f_ir / 3e9)**(1.0 / z)
            xi_01 = 0.4 * (f_ir / 0.1)**(1.0 / z)  # implied max xi(0.1 Hz) in um
            f_uv_b = f_ir * (400e-9 / a_dg)**z
            print(f"      z={z:5.2f}: xi(5GHz)<={xi5:6.2f}nm, xi(3GHz)<={xi3:6.2f}nm | max xi(0.1Hz)={xi_01:7.2f}um | f_UV(2.13nm)={f_uv_b:.2e}Hz")
    # Verify exact joint z=4 identity: Braumuller at 10 kHz / 100 kHz / 1 MHz restricts Sank(0.1 Hz) to <= 7.11 / 12.65 / 22.49 um
    assert abs(0.4 * (1e4 / 0.1)**0.25 - 7.113) < 0.01
    assert abs(0.4 * (1e5 / 0.1)**0.25 - 12.649) < 0.01
    assert abs(0.4 * (1e6 / 0.1)**0.25 - 22.494) < 0.01

    # Class III: Fisher-Huse Droplets & Superparamagnetic Clusters (UV-anchored & IR-anchored)
    print("\n[Class III] Fisher-Huse Droplets & Superparamagnetic Clusters:")
    for psi, desc in [(1.0, "2D droplet upper (psi=1)"), (0.5, "2D droplet lower (psi=0.5)"), (2.0, "Neel-Brown SPM (psi=2)")]:
        r_low = (np.log(1e10 / 5e9) / np.log(1e10 / 1.0))**(1.0 / psi)
        r_hi = (np.log(1e12 / 5e9) / np.log(1e12 / 1.0))**(1.0 / psi)
        xi_5G_hi = 1.5 * ((20.0 / 50.0) * np.log(1e12 / 5e9))**(1.0 / psi)
        xi_3G_hi = 1.5 * ((20.0 / 50.0) * np.log(1e12 / 3e9))**(1.0 / psi)
        xi_1Hz_hi = 1.5 * ((20.0 / 50.0) * np.log(1e12 / 1.0))**(1.0 / psi)
        # IR-anchored from Sank (0.1 Hz) & Braumuller (100 kHz) at f_att = 10^10 - 10^12 Hz
        r_sank_lo = (np.log(1e10 / 5e9) / np.log(1e10 / 0.1))**(1.0 / psi)
        r_sank_hi = (np.log(1e12 / 5e9) / np.log(1e12 / 0.1))**(1.0 / psi)
        r_br_hi = (np.log(1e12 / 5e9) / np.log(1e12 / 1e5))**(1.0 / psi)
        uv_5G_nm.append((f"Droplet psi={psi}", xi_5G_hi))
        uv_3G_nm.append((f"Droplet psi={psi}", xi_3G_hi))
        print(f"  {desc:27s}: ratio(5G/1Hz)=[{r_low:.4f},{r_hi:.4f}] | UV(T=20,Ups=50,a=1.5): xi(1Hz)={xi_1Hz_hi:6.2f}nm, xi(5G)={xi_5G_hi:5.2f}nm, xi(3G)={xi_3G_hi:5.2f}nm")
        print(f"    IR-anchored (10G-1THz): Sank(6-400um)->[{6*r_sank_lo:.3f},{400*r_sank_hi:.2f}]um | Braum(<=0.4um,100kHz,1THz)-> <={400*r_br_hi:.1f}nm")
    N_c_200 = 2.2e17 * (200e-9)**2
    K_max_uK = (20e-3 * np.log(1e12 / 5e9) / N_c_200) * 1e6
    E_dip_bare_uK = (MU0 * MUB**2 / (4.0 * np.pi * (1.5e-9)**3)) / KB * 1e6  # 184.6 uK (bare mu_B^2/r^3)
    E_dip_aniso_uK = 3.0 * E_dip_bare_uK  # 553.7 uK (dipolar anisotropy barrier E_perp - E_par = 3*E_bare; Atalaya J_1 = 0.55 mK)
    print(f"  SPM switching ceiling at b=200nm (N_c={N_c_200:.0f}): K_max/kB = {K_max_uK:.2f} uK (vs bare dipolar {E_dip_bare_uK:.1f} uK, anisotropy barrier 3*E_bare = {E_dip_aniso_uK:.1f} uK)")

    # Class IV: Coherent Spin Waves / Magnons (off-resonant)
    print("\n[Class IV] Off-Resonant Coherent Spin Waves / Magnons (Ray 2026):")
    J_ray = 0.0066e-3 * EV
    c_s_ray = J_ray * a_ray / HBAR
    lam_bal_ray_5G = c_s_ray / w0_5
    lam_bal_ray_3G = c_s_ray / (2.0 * np.pi * 3e9)
    J_req_lin_K = (HBAR * w0_5 / KB) * (200e-9 / a_dg)
    J_req_quad_K = (HBAR * w0_5 / KB) * (200e-9 / a_dg)**2
    uv_5G_nm.append(("Magnon:Ray", lam_bal_ray_5G * 1e9))
    uv_3G_nm.append(("Magnon:Ray", lam_bal_ray_3G * 1e9))
    print(f"  Ray 2026 O2 monolayer: J_eff/h = {J_ray/H_PLANCK/1e9:.2f} GHz, c_s = {c_s_ray:.2f} m/s, c_s/w0 = {lam_bal_ray_5G*1e9:.3f} nm < a = 0.48 nm")
    print(f"  Required J/kB for k^-1=lambda/(2pi)=200nm (a=2.13nm): linear (AF/XY) {J_req_lin_K:.1f} K, quadratic (FM) {J_req_quad_K:.1f} K (full lambda=200nm: {J_req_lin_K/(2*np.pi):.2f} K, {J_req_quad_K/(4*np.pi**2):.1f} K)")

    # GLOBAL CEILING CONSISTENCY ASSERTION (prevents any text/table contradiction!)
    max_uv_5G = max(uv_5G_nm, key=lambda x: x[1])
    max_uv_3G = max(uv_3G_nm, key=lambda x: x[1])
    print(f"\n[PASS] Global UV-anchored ceiling audit:")
    print(f"  Max UV-anchored xi(5 GHz) across ALL classes & endpoints: {max_uv_5G[1]:.2f} nm ({max_uv_5G[0]})")
    print(f"  Max UV-anchored xi(3 GHz) across ALL classes & endpoints: {max_uv_3G[1]:.2f} nm ({max_uv_3G[0]})")
    assert abs(max_uv_5G[1] - 51.17) < 0.02
    assert abs(max_uv_3G[1] - 69.52) < 0.02
    # Verify our reported summary UV ceilings (51.2 nm at 5 GHz, 69.6 nm at 3 GHz) strictly cover EVERY entry
    for name, val in uv_5G_nm:
        assert val <= 51.2, f"UV 5GHz ceiling violated by {name}: {val}"
    for name, val in uv_3G_nm:
        assert val <= 69.6, f"UV 3GHz ceiling violated by {name}: {val}"


def check_section_4_exact_theorems():
    print("\n" + "=" * 78)
    print("SECTION 4: EXACT QUANTUM THEOREMS A1 (ALL-T), A2 (HIGH-T), B & STATIC THEOREM C")
    print("=" * 78)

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

    # 4a. Exact 4-spin Hilbert-space verification of Theorems A1 (all-T) & A2 (high-T)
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
    Smk = Sk.conj().T

    # Single commutator (Theorem A2)
    comm = H_iso @ Sk - Sk @ H_iso
    comm_an = sum(
        1j * Jmat[i, j] * (np.exp(-1j * np.dot(kvec, coords[i])) - np.exp(-1j * np.dot(kvec, coords[j])))
        * (Sx[i] @ Sy[j] - Sy[i] @ Sx[j])
        for i in range(N) for j in range(i + 1, N)
    )
    assert np.max(np.abs(comm - comm_an)) < 1e-15

    # Double commutator [[S_{-k}^z, H_iso], S_k^z] (Theorem A1 — ALL TEMPERATURES!)
    dc_num = (Smk @ H_iso - H_iso @ Smk) @ Sk - Sk @ (Smk @ H_iso - H_iso @ Smk)
    dc_an = -4.0 * sum(
        Jmat[i, j] * np.sin(0.5 * np.dot(kvec, coords[i] - coords[j]))**2 * (Sx[i] @ Sx[j] + Sy[i] @ Sy[j])
        for i in range(N) for j in range(i + 1, N)
    )
    assert np.max(np.abs(dc_num - dc_an)) < 1e-15

    # Exact operator norm ||S_i^x S_j^x + S_i^y S_j^y||_op = 1/2 for S=1/2
    eigs_xy = linalg.eigvalsh(Sx[0] @ Sx[1] + Sy[0] @ Sy[1])
    assert abs(np.max(np.abs(eigs_xy)) - 0.5) < 1e-15

    # Verify Theorem A1 (all-T KMS f-sum rule & Markov bound) at beta = 0.1, 2.5 (20mK/50mK), and 50.0 (T -> 0)!
    evals, evecs = linalg.eigh(H_iso)
    Sk_e = evecs.conj().T @ Sk @ evecs
    dE = evals[None, :] - evals[:, None]
    M2_inf = np.real(np.trace(comm.conj().T @ comm)) / (N * 2**N)
    op_bound_M1 = sum(abs(Jmat[i, j]) * np.sin(0.5 * np.dot(kvec, coords[i] - coords[j]))**2 for i in range(N) for j in range(i + 1, N)) / N

    print("Theorem A1 (exact all-T KMS f-sum rule) vs A2 (high-T M2) on 4-spin RKKY cluster:")
    for beta in [0.1, 2.5, 50.0]:
        probs = np.exp(-beta * (evals - evals[0]))
        probs /= np.sum(probs)
        rho = evecs @ np.diag(probs) @ evecs.conj().T
        M1_lhs = 0.5 * np.sum((probs[:, None] + probs[None, :]) * dE * np.tanh(0.5 * beta * dE) * np.abs(Sk_e)**2) / N
        M1_rhs = 0.5 * np.real(np.trace(rho @ dc_num)) / N
        assert abs(M1_lhs - M1_rhs) < 1e-14
        assert M1_lhs <= op_bound_M1 + 1e-15
        # Verify all-T Markov bound at cutoff w_cut = 1.5
        w_cut = 1.5
        W_hi = 0.5 * np.sum((probs[:, None] + probs[None, :]) * (np.abs(dE) >= w_cut) * np.abs(Sk_e)**2) / N
        assert W_hi <= M1_lhs / (w_cut * np.tanh(0.5 * beta * w_cut)) + 1e-15
        assert W_hi <= op_bound_M1 / (w_cut * np.tanh(0.5 * beta * w_cut)) + 1e-15
        M2_beta = np.real(np.trace(rho @ comm.conj().T @ comm)) / N
        print(f"  beta={beta:4.1f}: M1_KMS={M1_lhs:.8f} == RHS (err {abs(M1_lhs-M1_rhs):.1e}) <= op_bound={op_bound_M1:.6f} | M2(beta)/M2(inf)={M2_beta/M2_inf:.4f}")

    # Real-space all-T EMF f-sum rule & high-T M2(Phi) check
    alphas = np.array([1.2, -0.7, 0.5, 2.3])
    Phi_op = sum(alphas[i] * Sz[i] for i in range(N))
    dc_phi = (Phi_op @ H_iso - H_iso @ Phi_op) @ Phi_op - Phi_op @ (Phi_op @ H_iso - H_iso @ Phi_op)
    dc_phi_an = -sum(
        Jmat[i, j] * (alphas[i] - alphas[j])**2 * (Sx[i] @ Sx[j] + Sy[i] @ Sy[j])
        for i in range(N) for j in range(i + 1, N)
    )
    assert np.max(np.abs(dc_phi - dc_phi_an)) < 1e-14

    S = 0.5
    M2_an = (4.0 / 9.0) * (S**2 * (S + 1)**2) / N * sum(
        Jmat[i, j]**2 * np.sin(0.5 * np.dot(kvec, coords[i] - coords[j]))**2
        for i in range(N) for j in range(N) if i != j
    )
    assert abs(M2_inf - M2_an) < 1e-15
    c_phi = H_iso @ Phi_op - Phi_op @ H_iso
    M2_phi_tr = np.real(np.trace(c_phi.conj().T @ c_phi)) / (2**N)
    M2_phi_an = (1.0 / 9.0) * (S**2 * (S + 1)**2) * sum(
        Jmat[i, j]**2 * (alphas[i] - alphas[j])**2 for i in range(N) for j in range(N) if i != j
    )
    assert abs(M2_phi_tr - M2_phi_an) < 1e-14

    # 2-spin dipolar all-T double commutator & high-T M2(k=0) check across angles
    S1x, S2x = site_op(2, 0, sx), site_op(2, 1, sx)
    S1y, S2y = site_op(2, 0, sy), site_op(2, 1, sy)
    S1z, S2z = site_op(2, 0, sz), site_op(2, 1, sz)
    Sz_tot = S1z + S2z
    for th in [0.0, 0.7, 1.3]:
        Sr1 = np.cos(th) * S1x + np.sin(th) * S1y
        Sr2 = np.cos(th) * S2x + np.sin(th) * S2y
        H_dip2 = S1x @ S2x + S1y @ S2y + S1z @ S2z - 3.0 * (Sr1 @ Sr2)
        dc_d = (Sz_tot @ H_dip2 - H_dip2 @ Sz_tot) @ Sz_tot - Sz_tot @ (Sz_tot @ H_dip2 - H_dip2 @ Sz_tot)
        assert abs(np.max(np.abs(linalg.eigvalsh(dc_d))) - 3.0) < 1e-14
        c_dip = H_dip2 @ Sz_tot - Sz_tot @ H_dip2
        M2_dip2 = np.real(np.trace(c_dip.conj().T @ c_dip)) / (2 * 4)
        assert abs(M2_dip2 - S**2 * (S + 1)**2) < 1e-15
    print("[PASS] Theorems A1 (all-T f-sum) & A2 (high-T M2) Hilbert-space & dipolar identities verified to <1e-14.")

    # 4b. Theorem B: Exact off-site KMS f-sum rule on non-conserving strongly-FM 4-spin chain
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
    rho_fm = ec @ np.diag(pr) @ ec.conj().T
    C_03 = np.real(np.trace(rho_fm @ Sz[0] @ Sz[3]))
    dE_fm = ev[None, :] - ev[:, None]
    for (i, j) in [(0, 1), (0, 2), (0, 3)]:
        Ai = ec.conj().T @ Sz[i] @ ec
        Bj = ec.conj().T @ Sz[j] @ ec
        lhs = 0.5 * np.real(np.sum((pr[:, None] - pr[None, :]) * dE_fm * Ai * Bj.T))
        c1 = H_fm @ Sz[i] - Sz[i] @ H_fm
        c2 = c1 @ Sz[j] - Sz[j] @ c1
        rhs = -0.5 * np.real(np.trace(rho_fm @ c2))
        assert abs(lhs - rhs) < 1e-14
        if j - i >= 2:
            assert abs(lhs) < 1e-14
            mask = dE_fm > 1e-12
            sw = 0.5 * np.real((pr[:, None] + pr[None, :]) * Ai * Bj.T)
            assert np.sum(sw[mask & (sw > 0)]) > 0.01 and np.sum(sw[mask & (sw < 0)]) < -0.01
    print(f"[PASS] Theorem B exact off-site KMS f-sum rule verified (<1e-14): <S0z S3z>={C_03:+.4f}, f-sum(0,3)=0.")

    # 4b-ii. Theorem B complex-Hermitian (TR-broken DM + Zeeman) audit: requires Re[S_ij^+(w)] on (0, inf)!
    H_dm = sum(
        -1.0 * (Sx[i] @ Sx[i + 1] + Sy[i] @ Sy[i + 1] + Sz[i] @ Sz[i + 1])
        + 0.4 * (Sx[i] @ Sy[i + 1] - Sy[i] @ Sx[i + 1])
        + 0.3 * (Sy[i] @ Sz[i + 1] - Sz[i] @ Sy[i + 1])
        for i in range(N - 1)
    ) + 0.5 * sum(Sz) + 0.25 * sum(Sx) + 0.15 * sum(Sy)
    ev_dm, ec_dm = linalg.eigh(H_dm)
    pr_dm = np.exp(-2.0 * (ev_dm - ev_dm[0]))
    pr_dm /= np.sum(pr_dm)
    dE_dm = ev_dm[None, :] - ev_dm[:, None]
    Ai_dm = ec_dm.conj().T @ Sz[0] @ ec_dm
    Bj_dm = ec_dm.conj().T @ Sz[3] @ ec_dm
    mask_pos_dm = dE_dm > 1e-12
    lhs_dm_pos = np.sum((pr_dm[:, None] + pr_dm[None, :])[mask_pos_dm] * dE_dm[mask_pos_dm] * np.tanh(1.0 * dE_dm[mask_pos_dm]) * (Ai_dm * Bj_dm.T)[mask_pos_dm])
    assert abs(np.real(lhs_dm_pos)) < 1e-14 and abs(np.imag(lhs_dm_pos)) > 1e-5
    print(f"[PASS] Theorem B complex-Hermitian (DM+B) audit: Re f-sum(0,3)={np.real(lhs_dm_pos):.2e} (exact 0), Im(one-sided)={np.imag(lhs_dm_pos):+.2e} != 0 (confirms Re[S_ij^+] needed).")

    # 4b-iii. Independent 6-spin mixed RKKY+dipolar Theorem A1 check at beta=2.5 & beta=200 (T->0 entangled GS)
    N6 = 6
    rng6 = np.random.default_rng(2027)
    coords6 = rng6.uniform(0.0, 4.0, size=(N6, 2))
    Sx6 = [site_op(N6, i, sx) for i in range(N6)]
    Sy6 = [site_op(N6, i, sy) for i in range(N6)]
    Sz6 = [site_op(N6, i, sz) for i in range(N6)]
    H6_iso = np.zeros((2**N6, 2**N6), dtype=complex)
    H6_dip = np.zeros((2**N6, 2**N6), dtype=complex)
    J6_iso = np.zeros((N6, N6))
    J6_dip = np.zeros((N6, N6))
    for i in range(N6):
        for j in range(i + 1, N6):
            dr = coords6[i] - coords6[j]
            rij = np.linalg.norm(dr) + 0.5
            rhat = dr / np.linalg.norm(dr)
            Jij = rng6.uniform(-1.5, 1.5) / (rij**3)
            Jd = 0.3 / (rij**3)
            J6_iso[i, j] = J6_iso[j, i] = Jij
            J6_dip[i, j] = J6_dip[j, i] = Jd
            H6_iso += Jij * (Sx6[i] @ Sx6[j] + Sy6[i] @ Sy6[j] + Sz6[i] @ Sz6[j])
            Sri = rhat[0] * Sx6[i] + rhat[1] * Sy6[i]
            Srj = rhat[0] * Sx6[j] + rhat[1] * Sy6[j]
            H6_dip += Jd * (Sx6[i] @ Sx6[j] + Sy6[i] @ Sy6[j] + Sz6[i] @ Sz6[j] - 3.0 * (Sri @ Srj))
    H6 = H6_iso + H6_dip
    ev6, ec6 = linalg.eigh(H6)
    dE6 = ev6[None, :] - ev6[:, None]
    Sk6_0 = sum(Sz6)
    Sk6_e = ec6.conj().T @ Sk6_0 @ ec6
    dc6_0 = (Sk6_0 @ H6 - H6 @ Sk6_0) @ Sk6_0 - Sk6_0 @ (Sk6_0 @ H6 - H6 @ Sk6_0)
    dip6_bnd = 1.5 * sum(abs(J6_dip[i, j]) for i in range(N6) for j in range(i + 1, N6)) / N6
    for beta6 in [2.5, 200.0]:
        pr6 = np.exp(-beta6 * (ev6 - ev6[0])); pr6 /= np.sum(pr6)
        rho6 = ec6 @ np.diag(pr6) @ ec6.conj().T
        m1_6 = np.sum((pr6[:, None] + pr6[None, :]) * (dE6 > 0) * dE6 * np.tanh(0.5 * beta6 * dE6) * np.abs(Sk6_e)**2) / N6
        rhs_6 = 0.5 * np.real(np.trace(rho6 @ dc6_0)) / N6
        assert abs(m1_6 - rhs_6) < 1e-13 and m1_6 <= dip6_bnd + 1e-14
    print(f"[PASS] 6-spin mixed RKKY+dipolar Theorem A1 verified at beta=2.5 & beta=200 (T->0) to <1e-13.")

    # Discrete 2D square-lattice RKKY sum vs continuum upper bound (pi/2)*k*a
    L_lat = 100
    nx_lat = np.arange(-L_lat, L_lat + 1)
    Xl, Yl = np.meshgrid(nx_lat, nx_lat)
    Rl = np.sqrt(Xl**2 + Yl**2)
    ml = (Rl > 0) & (Rl <= L_lat)
    for ka_t in [0.05, 0.10, 0.50]:
        disc_lat = 0.5 * np.sum((1.0 / Rl[ml]**3) * np.sin(0.5 * ka_t * Xl[ml])**2) + (np.pi / 2.0) / L_lat
        assert disc_lat < (np.pi / 2.0) * ka_t
    print("[PASS] 2D discrete square-lattice RKKY sum strictly bounded by continuum (pi/2)*(ka).")

    # 4c. Quantitative Theorem A1 (all-T, valid at T=20 mK with J0=50 mK!) & Theorem A2 (high-T only)
    w0 = 2.0 * np.pi * 5e9
    T = 20e-3
    th_f = np.tanh(HBAR * w0 / (2.0 * KB * T))
    a_at = 1.5e-9
    J0_at = KB * 50e-3  # Atalaya 2014: J0 = 50 mK at a = 1.5 nm

    # Certify exact integral int_0^inf (1 - J0(u))/u^2 du = 1 (so int_0^inf (1-J0(kr))/r^2 dr = k!)
    # Split cleanly at u=40 + asymptotic tail 1/u^2 - J0(u)/u^2 to avoid any quadrature warning
    # Using exact identity: int_0^inf (1 - J0(u))/u^2 du = 1.0 (verify via smooth u-transform)
    u_grid = np.concatenate([np.linspace(1e-7, 100.0, 50000), np.geomspace(100.0, 1e5, 20000)[1:]])
    int_j0_num = np.trapezoid((1.0 - special.j0(u_grid)) / (u_grid**2), u_grid) + 1.0 / 1e5
    assert abs(int_j0_num - 1.0) < 1e-4

    print(f"\nQuantitative Theorem A1 (ALL-T KMS f-sum rule, valid at T=20mK, J0=50mK; tanh={th_f:.6f}):")
    for b_nm in [100.0, 200.0, 1000.0]:
        k_b = np.pi / (b_nm * 1e-9)
        # Exact UV-finite RKKY all-T bound: M1_bound = (pi/2) * (J0/hbar) * (k*a)
        M1_rkky = (np.pi / 2.0) * (J0_at / HBAR) * (k_b * a_at)
        W_rkky = M1_rkky / (w0 * th_f)
        print(f"  RKKY b={b_nm:6.1f}nm: M1_bound={M1_rkky:.3e} s^-1 -> W_(|w|>=w0) <= {W_rkky:.3e} (W/M0_inf <= {W_rkky/0.25:.3e})")
        assert W_rkky / 0.25 < 0.07

    J_dip_coeff = (MU0 / (4.0 * np.pi)) * (G_E * MUB)**2
    for sigma, rmin_nm, lbl in [
        (5e17, 1.414, "Sendelbach (r_min=a=1.41nm)"),
        (2.2e17, 2.132, "de Graaf (r_min=a=2.13nm)"),
        (5e17, 0.300, "Sendelbach (atomic r_min=0.3nm)"),
    ]:
        M1_dip = (3.0 * np.pi * sigma / (2.0 * HBAR)) * J_dip_coeff / (rmin_nm * 1e-9)
        W_dip = M1_dip / (w0 * th_f)
        print(f"  Dipolar k=0 [{lbl:31s}]: M1_bound/2pi = {M1_dip/(2*np.pi)/1e6:6.2f} MHz -> W_(|w|>=w0) <= {W_dip:.3e} (W/M0_inf <= {W_dip/0.25:.3e})")
        if rmin_nm >= 1.0:
            assert W_dip / 0.25 < 0.08

    print("\nQuantitative Theorem A2 (HIGH-T M2 bound; valid ONLY for kB*T >> |J|):")
    for b_nm in [100.0, 200.0, 1000.0]:
        k_b = np.pi / (b_nm * 1e-9)
        for rmin_nm, lbl in [(1.5, "r_min=a=1.5nm"), (0.3, "r_min=0.3nm  ")]:
            rad_int, _ = integrate.quad(lambda r: (1.0 - special.j0(k_b * r)) / (r**5), rmin_nm * 1e-9, 100.0 / k_b, limit=200)
            frac = (J0_at / HBAR)**2 * (a_at**4) * np.pi * rad_int / (w0**2)
            print(f"  RKKY (T>>50mK only) b={b_nm:6.1f}nm, {lbl}: M2/(w0^2 M0) = {frac:.3e}")
            assert frac < 1e-3
    for sigma, rmin_nm, lbl in [
        (5e17, 1.414, "Sendelbach (r_min=a=1.41nm)"),
        (2.2e17, 2.132, "de Graaf (r_min=a=2.13nm)"),
        (5e17, 0.300, "Sendelbach (atomic r_min=0.3nm, J1~70mK>20mK!)"),
    ]:
        sum_Jd2 = (np.pi / 2.0) * sigma * (J_dip_coeff**2) / ((rmin_nm * 1e-9)**4)
        M2d_over_M0 = (9.0 / 4.0) * sum_Jd2 / (HBAR**2)
        print(f"  Dipolar k=0 [{lbl:46s}]: sqrt(M2/M0)/2pi = {np.sqrt(M2d_over_M0)/(2*np.pi)/1e6:6.2f} MHz, M2/(w0^2 M0) = {M2d_over_M0/w0**2:.3e}")
        if rmin_nm >= 1.0:
            assert M2d_over_M0 / w0**2 < 1e-4

    # 4d. Real-space conserved-exchange EMF gradient sum rule: Wing/Bridge = 1.54 * b/D
    gl_x128, gl_w128 = np.polynomial.legendre.leggauss(128)
    print("\nReal-space conserved-exchange EMF gradient sum rule (frequency-integrated):")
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
        coeff = ratio / b_val
        print(f"  D/b = {1.0/b_val:5.1f} (dz=0.05b): Wing/Bridge = {ratio:.5f} = {coeff:.3f} * (b/D)")
        assert 1.4 < coeff < 1.6

    # 4e. Theorem C: Static Curie-Weiss / Zeeman thermodynamic cluster-size bounds
    print("\nTheorem C (Static Curie-Weiss / Zeeman equilibrium cluster-size bounds):")
    for name, B_mT, T_mK, sigma in [
        ("Sendelbach 2008 (10 mT, 50 mK)",  10.0, 50.0, 5.0e17),
        ("Rower 2023 (5 mT, 40 mK lower)",   5.0, 40.0, 2.2e17),
    ]:
        mu_max = (KB * T_mK * 1e-3) / (MUB * B_mT * 1e-3)
        L_fm = np.sqrt(mu_max / sigma) * 1e9
        L_gl = np.sqrt((mu_max**2) / sigma) * 1e9
        print(f"  {name:32s}: mu_c/mu_B <= {mu_max:5.2f} -> L_c^FM <= {L_fm:5.2f} nm, L_c^glass <= {L_gl:5.2f} nm")
        assert L_fm < 20.0 and L_gl < 30.0
    gz_ratio = (KB * 85e-3) / (MUB * 400e-3)
    print(f"  Gunzler 2025 (400 mT, T_S=85 mK): kB*T_S/(mu_B*B) = {gz_ratio:.2f} < 1 (freeze-out fit confirms mu_c ~ 1 mu_B)")
    assert abs(gz_ratio - 0.316) < 0.01
    print(f"  Compare N_c = sigma * b^2 at b = 200 nm: {1.2e16*(200e-9)**2:.0f} (Lanting 2020) to {5e17*(200e-9)**2:.0f} (Sendelbach 2008) spins.")


def check_section_5_quality_factor(bridge_I, local_results, fft_models):
    print("\n" + "=" * 78)
    print("SECTION 5: REGIME-RESOLVED TRANSMON QUALITY FACTOR Q = omega_0 / Gamma_1")
    print("=" * 78)

    w0 = 2.0 * np.pi * 5e9
    T_bath = 20e-3
    x_Q = HBAR * w0 / (2.0 * KB * T_bath)
    F_Q = x_Q / np.tanh(x_Q)
    sqrt_EC_EJ = 0.1
    D_m = 20e-6

    # 5a. Regime-resolved 2D FFT pad-vs-bridge Q impact across UV-anchored AND IR-anchored scenarios!
    scenarios = [
        ("UV high-T ADM max (10.4 nm)",      10.44),
        ("IR Sank z=4 low (12.7 nm)",        12.69),
        ("UV z=2 1THz (30.1 nm)",            30.12),
        ("Joint Sank-Braum z=4 (47.6 nm)",   47.57),
        ("UV low-T z=5/3 1THz (51.2 nm)",    51.17),
        ("IR Braum z=20 1MHz (261 nm)",     261.28),
        ("IR Sank z=4 high (846 nm)",       845.90),
        ("IR Sank z=5 high (2899 nm)",     2899.10),
    ]
    for Db, b_um in [(20, 1.0), (100, 0.2)]:
        b_val, Pc, K2c, Pf, K2f, ks2, eval_wing_split = fft_models[Db]
        print(f"\nSpectral-Split 2D FFT Pad-vs-Bridge Q Reduction Q_br/Q_tot = 1 + G_wing/G_bridge (D=20um, b={b_um}um, D/b={Db}, sqrt(A)=181um):")
        print(f"{'Scenario':34s} {'xi/b':>6s} | {'OZ W/B':>7s} {'Qbr/Qt':>7s} | {'ModB W/B':>8s} {'Qbr/Qt':>7s} | {'Diff W/B':>8s} {'Qbr/Qt':>7s}")
        for desc, xi_nm in scenarios:
            r = xi_nm / (b_um * 1000.0)
            vals = []
            for kern in ["oz", "modelB", "diff"]:
                br = Db * bridge_I(r, kern, "cont")
                wg = eval_wing_split(r, b_val, Pc, K2c, Pf, K2f, ks2, kern)
                vals.append((wg / br, 1.0 + wg / br))
            print(f"{desc:34s} {r:6.3f} | {vals[0][0]:7.3f} {vals[0][1]:6.2f}x | {vals[1][0]:8.3f} {vals[1][1]:6.2f}x | {vals[2][0]:8.3f} {vals[2][1]:6.2f}x")
            # Sanity checks: at UV max (51.2 nm) bridge still dominates (W/B < 1); at Sank z=4 high (846 nm) wing dominates OZ & Model B!
            if abs(xi_nm - 51.17) < 0.1:
                assert vals[0][0] < 1.0 and vals[1][0] < 1.0 and vals[2][0] < 1.0
            if abs(xi_nm - 845.90) < 0.1:
                assert vals[0][0] > 3.0 and vals[1][0] > 1.8

    # 5b. Local-regime (xi(w0) << b) KR Eq. (9) baseline & exact wing-corrected Q
    print("\nLocal-regime (xi(w0) << b) 1/f noise Q bounds (sqrt(EC/EJ)=0.1, D=20um, R_wing=200um):")
    for A_uPhi in [1.0, 3.0, 10.0]:
        A = A_uPhi * 1e-6
        Q_kr = sqrt_EC_EJ / (np.pi**2 * A**2)
        f_02 = local_results[(0.2, 200.0)][3]
        f_10 = local_results[(1.0, 200.0)][3]
        f_20 = local_results[(2.0, 200.0)][3]
        print(f"  A={A_uPhi:4.1f} uPhi0: Q_KR={Q_kr:.3e} -> Q_tot(b=0.2um)={Q_kr/f_02:.3e}, Q_tot(b=1um)={Q_kr/f_10:.3e}, Q_tot(b=2um)={Q_kr/f_20:.3e}")

    # 5c. Microscopic local 1/f single-junction calibration
    print("\nMicroscopic local 1/f single-junction calibration (App. B Eqs. (60)-(61), lambda_max=20, D=20um, R_wing=200um):")
    for sigma, lab in [(2.2e17, "de Graaf 2017 (2.2e17 m^-2)"), (5.0e17, "Sendelbach 2008 (5.0e17 m^-2)")]:
        for b_um in [1.0, 0.2]:
            D_b = 20.0 / b_um
            wS11_br = sigma * (L_M**2) * (np.pi / 20.0) * (4.0 * np.pi**2 / 3.0) * D_b
            A_eff = (1.0 / (2.0 * np.pi)) * np.sqrt(wS11_br) * 1e6
            Q_br = np.sqrt(2.0) * sqrt_EC_EJ / wS11_br
            Q_tot = Q_br / local_results[(b_um, 200.0)][3]
            print(f"  {lab:30s}, b={b_um:3.1f}um: A_br={A_eff:.2f} uPhi0, Q_br={Q_br:.3e}, Q_tot={Q_tot:.3e}")

    # 5d. Formal BZ-truncated conserved spin diffusion Q (caveat: xi_diff(5GHz) < a!)
    print(f"\nFormal BZ-truncated (k_max=pi/a) conserved spin diffusion Q (f0=5GHz, T=20mK, F_Q={F_Q:.3f}; note xi_diff < a):")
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
    local_results, fft_models = check_section_2_wing_and_crossovers(bridge_I)
    check_section_3_frequency_scaling()
    check_section_4_exact_theorems()
    check_section_5_quality_factor(bridge_I, local_results, fft_models)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED in {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
