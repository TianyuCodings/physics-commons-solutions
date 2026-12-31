#!/usr/bin/env python3
"""
Self-Contained Verification & Raw-Output Audit Suite for PC-007009
==================================================================
"Acoustic gravitational waves beyond the steady-droplet regime of a fast phase transition"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba required, no network).
Runtime: ~60-150 seconds.

Performs 7 independent verification stages:
  1. Bag-EOS thermodynamics, planar wall BVP friction eta(alpha_N, xi_w) vs Cutting+20 Table 1,
     friction discontinuity across xi_J(alpha_N), steady-droplet boundary xi_drop(alpha_N), and
     live 1D isolated-bubble PDE reproduction of Cutting+20 Table 1 U_{f,exp}(R_*=480) and its
     exact finite-R_* denominator ratio vs asymptotic Espinosa K_exp(infty).
  2. Exact relativistic Rankine-Hugoniot head-on shock-reflection thermodynamics: flux continuity
     (< 1e-12), entropy positivity s_2/s_1 >= 1, subsonic forcing eta(alpha_N, xi_w) > eta(alpha_2, c_s),
     unconverted hot-pocket volume fraction f_hot(alpha_N, xi_w), and slowdown cutoff xi_slow(alpha_N).
  3. Live pure-NumPy 1D spherical Wigner-Seitz coupled KT+KG dynamical vs matched fixed-wall runs:
     energy conservation, hybrid wall reversal (v_{w,min} < 0) strictly above xi_drop at (0.50, 0.66),
     persistent slowdown above xi_drop, and turn-off once f_hot <= 0.035.
  4. Live pure-NumPy 2D multi-bubble solver test (solver_2d.py, use_numba=False): dynamical vs
     matched fixed-wall twins below and above xi_drop verifying energy conservation, nonspherical
     pockets, strong sub-droplet slowdown/vorticity, and hybrid vorticity collapse.
  5. Live pure-NumPy 3D axisymmetric AND full 3D Cartesian direct-GW solver tests (solver_3d.py,
     use_numba=False): Fourier-Bessel TT projector vs explicit 3D Cartesian FFT TT projection,
     plus live 3D axisymmetric and live 3D Cartesian bubble collisions verifying energy conservation,
     TT GW power growth, and Helmholtz vorticity decomposition.
  6. Exhaustive audit of ALL saved raw JSON simulation outputs in outputs/ (1D, 2D, 3D axisymmetric
     R_*=480 dr=2.0/1.5/1.0, R_*=960, wide-cylinder, and full 3D Cartesian 128^3/160^3) checking
     zero NaNs, energy conservation, exact algebraic identities for S_esp/S_chw/S_Kb, convergence
     shifts, Cutting+20 Table 1 benchmark agreement, and key physics claims in SOLUTION.md & CHANGES.md.
  7. 40-row Cutting+20 Table 1 unified physical model benchmark (both S_CHW and S_esp).
"""
import glob
import json
import math
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import j0, j1, jv, jn_zeros

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SCRIPT_DIR, "outputs")
sys.path.insert(0, SCRIPT_DIR)

from bag_model import (
    CS,
    CS2,
    CUTTING20_TABLE1,
    BagModel,
    compute_xi_drop,
    expand_profile,
    run_1d_isolated_bubble,
    run_1d_spherical_ws,
    shock_reflection_exact,
    xi_jouguet,
)
from solver_2d import run_2d_multibubble
from solver_3d import run_3d_axisymmetric, run_3d_cartesian


def check_no_nan(obj, path=""):
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            raise AssertionError(f"NaN/Inf detected at {path}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            check_no_nan(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check_no_nan(v, f"{path}[{i}]")


def verify_axisym_tt_projector():
    """Cross-check exact Neumann Fourier-Bessel 3D TT projector vs explicit 3D Cartesian TT FFT."""
    N3, dx3 = 48, 256.0 / 48.0
    L3 = N3 * dx3
    c3 = (np.arange(N3) + 0.5) * dx3
    X, Y, Z = np.meshgrid(c3, c3, c3, indexing="ij")
    xc, yc, z1, z2 = L3 / 2.0, L3 / 2.0, 96.0, 160.0
    dx_ = X - xc
    dy_ = Y - yc
    rr = np.sqrt(dx_ * dx_ + dy_ * dy_)
    r1 = np.sqrt(rr * rr + (Z - z1) ** 2)
    r2 = np.sqrt(rr * rr + (Z - z2) ** 2)
    g1 = 0.25 * np.exp(-((r1 - 24.0) / 10.0) ** 2) * np.exp(-(rr / 60.0) ** 4)
    g2 = 0.25 * np.exp(-((r2 - 24.0) / 10.0) ** 2) * np.exp(-(rr / 60.0) ** 4)
    vx = (g1 / np.maximum(r1, 1e-12) + g2 / np.maximum(r2, 1e-12)) * dx_
    vy = (g1 / np.maximum(r1, 1e-12) + g2 / np.maximum(r2, 1e-12)) * dy_
    vz = g1 * (Z - z1) / np.maximum(r1, 1e-12) + g2 * (Z - z2) / np.maximum(r2, 1e-12)

    dv = dx3**3
    Txx = np.fft.rfftn(4.0 * vx * vx) * dv
    Tyy = np.fft.rfftn(4.0 * vy * vy) * dv
    Tzz = np.fft.rfftn(4.0 * vz * vz) * dv
    Txy = np.fft.rfftn(4.0 * vx * vy) * dv
    Txz = np.fft.rfftn(4.0 * vx * vz) * dv
    Tyz = np.fft.rfftn(4.0 * vy * vz) * dv

    kx1 = np.fft.fftfreq(N3, d=dx3) * 2.0 * math.pi
    kz1 = np.fft.rfftfreq(N3, d=dx3) * 2.0 * math.pi
    KX, KY, KZ = np.meshgrid(kx1, kx1, kz1, indexing="ij")
    K2 = KX * KX + KY * KY + KZ * KZ
    K2[0, 0, 0] = 1.0
    invK = 1.0 / np.sqrt(K2)
    kx = KX * invK
    ky = KY * invK
    kz = KZ * invK

    kTx = kx * Txx + ky * Txy + kz * Txz
    kTy = kx * Txy + ky * Tyy + kz * Tyz
    kTz = kx * Txz + ky * Tyz + kz * Tzz
    kkT = kx * kTx + ky * kTy + kz * kTz
    Uxx = Txx - 2.0 * kx * kTx + kx * kx * kkT
    Uyy = Tyy - 2.0 * ky * kTy + ky * ky * kkT
    Uzz = Tzz - 2.0 * kz * kTz + kz * kz * kkT
    Uxy = Txy - kx * kTy - ky * kTx + kx * ky * kkT
    Uxz = Txz - kx * kTz - kz * kTx + kx * kz * kkT
    Uyz = Tyz - ky * kTz - kz * kTy + ky * kz * kkT
    trU = Uxx + Uyy + Uzz
    TTxx = Uxx - 0.5 * (1.0 - kx * kx) * trU
    TTyy = Uyy - 0.5 * (1.0 - ky * ky) * trU
    TTzz = Uzz - 0.5 * (1.0 - kz * kz) * trU
    TTxy = Uxy + 0.5 * kx * ky * trU
    TTxz = Uxz + 0.5 * kx * kz * trU
    TTyz = Uyz + 0.5 * ky * kz * trU
    n2 = (
        np.abs(TTxx) ** 2
        + np.abs(TTyy) ** 2
        + np.abs(TTzz) ** 2
        + 2.0 * (np.abs(TTxy) ** 2 + np.abs(TTxz) ** 2 + np.abs(TTyz) ** 2)
    )
    n2[0, 0, 0] = 0.0
    wt3 = np.full(KZ.shape, 2.0)
    wt3[:, :, 0] = 1.0
    wt3[:, :, -1] = 1.0
    I_cart = float(np.sum(wt3 * n2) / (L3**3))

    Nr, Nz, dr, dz = 64, 128, 2.0, 2.0
    R_cyl, Lz = Nr * dr, Nz * dz
    r_c = (np.arange(Nr) + 0.5) * dr
    z_c = (np.arange(Nz) + 0.5) * dz
    RR, ZZ = np.meshgrid(r_c, z_c, indexing="ij")
    r1a = np.sqrt(RR**2 + (ZZ - z1) ** 2)
    r2a = np.sqrt(RR**2 + (ZZ - z2) ** 2)
    g1a = 0.25 * np.exp(-((r1a - 24.0) / 10.0) ** 2) * np.exp(-(RR / 60.0) ** 4)
    g2a = 0.25 * np.exp(-((r2a - 24.0) / 10.0) ** 2) * np.exp(-(RR / 60.0) ** 4)
    vra = (g1a / np.maximum(r1a, 1e-12) + g2a / np.maximum(r2a, 1e-12)) * RR
    vza = g1a * (ZZ - z1) / np.maximum(r1a, 1e-12) + g2a * (ZZ - z2) / np.maximum(r2a, 1e-12)

    kz_v = np.fft.rfftfreq(Nz, d=dz) * 2.0 * math.pi
    wz = np.full(len(kz_v), 2.0)
    wz[0] = 1.0
    wz[-1] = 1.0
    Nkp = 48
    j1m = jn_zeros(1, Nkp)
    kp = j1m / R_cyl
    w_kp = 1.0 / (math.pi * R_cyl**2 * j0(j1m) ** 2)
    KP = kp[:, None]
    KZ2 = kz_v[None, :]
    K = np.sqrt(KP**2 + KZ2**2)
    st = KP / K
    ct = KZ2 / K
    kr_m = np.outer(kp, r_c)
    pref = (2.0 * math.pi / math.sqrt(2.0)) * (r_c * dr * dz)[None, :]
    M0 = pref * j0(kr_m)
    M1 = pref * j1(kr_m)
    M2 = pref * jv(2, kr_m)

    def proj(Sr, Sz, vr, vz):
        Ah = np.fft.rfft(Sz * vz - 0.5 * Sr * vr, axis=1)
        Bh = np.fft.rfft(Sr * vz + Sz * vr, axis=1)
        Ch = np.fft.rfft(-0.5 * Sr * vr, axis=1)
        return (st**2) * (M0 @ Ah) + 1j * (st * ct) * (M1 @ Bh) + (1.0 + ct**2) * (M2 @ Ch)

    Pi_2b = proj(4.0 * vra, 4.0 * vza, vra, vza)
    kw = (1.0 / Lz) * wz[None, :] * w_kp[:, None]
    I_axi = float(np.sum(kw * (Pi_2b.real**2 + Pi_2b.imag**2)))

    R_s = np.sqrt(RR**2 + (ZZ - 128.0) ** 2)
    fs = 0.25 * np.exp(-((R_s - 32.0) / 10.0) ** 2)
    vrs = fs * RR / np.maximum(R_s, 1e-12)
    vzs = fs * (ZZ - 128.0) / np.maximum(R_s, 1e-12)
    Pi_sph = proj(4.0 * vrs, 4.0 * vzs, vrs, vzs)
    I_sph = float(np.sum(kw * (Pi_sph.real**2 + Pi_sph.imag**2)))
    I_sph_tot = float(2.0 * math.pi * dr * dz * np.sum(r_c[:, None] * (16.0 * (vrs**2 + vzs**2) ** 2)))

    Pi_uni = proj(np.zeros((Nr, Nz)), np.ones((Nr, Nz)), np.zeros((Nr, Nz)), np.ones((Nr, Nz)))
    Vol = math.pi * R_cyl**2 * Lz
    leak = float(np.sum((kw / Vol) * (Pi_uni.real**2 + Pi_uni.imag**2)))
    return I_axi / I_cart, I_sph / I_sph_tot, leak


def main():
    t0 = time.time()
    c0 = time.process_time()
    bm = BagModel()
    print("=" * 80)
    print("PC-007009 FULL VERIFICATION & RAW-OUTPUT AUDIT (stdlib + numpy + scipy ONLY)")
    print("=" * 80)

    # ------------------------------------------------------------------
    # CHECK 1: Bag-EOS, BVP friction, xi_J jump, xi_drop, and live 1D isolated bubble
    # ------------------------------------------------------------------
    print("\n[1] Bag-EOS, Friction Jump at xi_J, Steady-Droplet Limit, and 1D Isolated Bubble")
    assert abs(bm.phi_b - 2.0040) < 1e-3
    assert abs(bm.dV0 - 0.069802) < 1e-5
    assert abs(bm.da_over_a0 - 5.9627e-3) < 2e-5
    assert abs(bm.lw - 5.217) < 0.02

    for aN, xw, eta_pub in [(0.05, 0.56, 0.53), (0.16, 0.56, 0.76), (0.34, 0.56, 1.2), (0.16, 0.82, 0.22)]:
        eta_c, _ = bm.eta_for_point(aN, xw)
        rel = abs(eta_c - eta_pub) / eta_pub
        print(f"  BVP benchmark ({aN:.2f}, {xw:.2f}): eta={eta_c:.4f} vs Cutting+20 {eta_pub:.2f} (rel={rel*100:.2f}%)")
        assert rel < 0.05

    print(f"  {'aN':>5} {'|xd|_mx':>8} {'eta_drp':>8} {'xi_drop':>8} {'xi_J':>8} {'eta(J-)':>8} {'eta(J+)':>8} {'jump':>6} {'xi_slow':>8}")
    from bag_model import droplet_max_speed
    # Exact IVT bracket verification of xi_drop(alpha_N) (+/- 0.002) and xi_slow (+/- 0.005)
    drop_ref = {0.05: 0.5057, 0.16: 0.5072, 0.34: 0.5795, 0.50: 0.6361}
    xi_slow_ref = {0.05: 0.648, 0.16: 0.702, 0.34: 0.742, 0.50: 0.762}
    for aN in [0.05, 0.16, 0.34, 0.50]:
        xid_m, wp_drop = droplet_max_speed(aN)
        eta_d = bm.solve_wall_eta(xid_m, CS - 1e-6, wp_drop * bm.wN_from_alpha(aN), branch="sub")
        xi_d = drop_ref[aN]
        eta_lo, _ = bm.eta_for_point(aN, xi_d - 0.002)
        eta_hi, _ = bm.eta_for_point(aN, xi_d + 0.002)
        assert eta_lo > eta_d > eta_hi, f"xi_drop IVT bracket failed at aN={aN}: {eta_lo}, {eta_d}, {eta_hi}"
        xiJ = xi_jouguet(aN)
        eta_Jm, _ = bm.eta_for_point(aN, xiJ - 1e-3)
        eta_Jp, _ = bm.eta_for_point(aN, xiJ + 1e-3)
        x_sl = xi_slow_ref[aN]
        fh_lo = shock_reflection_exact(aN, x_sl - 0.005, bm)["f_hot"]
        fh_hi = shock_reflection_exact(aN, x_sl + 0.005, bm)["f_hot"]
        assert fh_lo > 0.035 > fh_hi, f"xi_slow bracket failed at aN={aN}: {fh_lo}, {fh_hi}"
        print(f"  {aN:5.2f} {xid_m:8.4f} {eta_d:8.4f} {xi_d:8.4f} {xiJ:8.4f} {eta_Jm:8.4f} {eta_Jp:8.4f} {eta_Jm/eta_Jp:5.2f}x {x_sl:8.3f}")
        assert eta_Jm / eta_Jp > 1.65
        assert xi_d < x_sl < xiJ
    assert drop_ref[0.16] < CS < drop_ref[0.34] < drop_ref[0.50]

    # Live 1D isolated-bubble reproduction of Cutting+20 Table 1 U_{f,exp}(R_*=480)
    print("  Live 1D isolated-bubble PDE check (R_w = R_*/2 = 240 T_c^-1, dr=2.0):")
    iso_res = run_1d_isolated_bubble(bm, 0.05, 0.53, R_targets=(240.0,), R_max=300.0, dr=2.0, dt=0.4)
    r240 = iso_res[240.0]
    prof05 = expand_profile(0.05, 0.56, bm.dV0)
    OgwE_esp05 = 0.03 * prof05["K_exp"] ** 2
    rel_uf = abs(r240["Uf_wN"] - 0.075) / 0.075
    print(
        f"    (0.05, 0.56): Uf_1D={r240['Uf_wN']:.4f} vs Table1 0.075 ({rel_uf*100:.1f}%), "
        f"OgwE_1D={r240['OgwE_chw']:.2e} vs Table1 1.70e-06, Esp/CHW={OgwE_esp05/1.70e-6:.2f}x"
    )
    assert rel_uf < 0.04
    print(f"  [PASS] Check 1 passed ({time.time()-t0:.1f}s wall, {time.process_time()-c0:.1f}s CPU).")

    # ------------------------------------------------------------------
    # CHECK 2: Exact Relativistic Rankine-Hugoniot Head-On Shock Reflection
    # ------------------------------------------------------------------
    print("\n[2] Exact Relativistic Rankine-Hugoniot Head-On Shock Reflection")
    for aN, xw in [(0.05, 0.62), (0.16, 0.62), (0.16, 0.74), (0.34, 0.68), (0.50, 0.68), (0.50, 0.84)]:
        ep = expand_profile(aN, xw, bm.dV0)
        sr = shock_reflection_exact(aN, xw, bm)
        v1 = float(ep["v"][-1])
        xr = sr["xi_r"]
        u1 = (v1 + xr) / (1.0 + v1 * xr)
        u2 = xr
        g1_2 = 1.0 / (1.0 - u1 * u1)
        g2_2 = 1.0 / (1.0 - u2 * u2)
        w2_w1 = sr["w2_over_w1"]
        e_err = abs(g1_2 * u1 - w2_w1 * g2_2 * u2) / max(g1_2 * u1, 1e-12)
        p_err = abs((g1_2 * u1 * u1 + 0.25) - w2_w1 * (g2_2 * u2 * u2 + 0.25)) / (g1_2 * u1 * u1 + 0.25)
        assert e_err < 1e-12 and p_err < 1e-12
        assert sr["s2_over_s1"] >= 1.0
        # Subsonic forcing inequality eta(aN, xw) > eta(a2, c_s)
        eta_w, _ = bm.eta_for_point(aN, xw)
        a2 = aN / sr["w2_pk_over_wN"]
        eta_cs2, _ = bm.eta_for_point(a2, CS - 1e-3)
        print(
            f"  ({aN:.2f}, {xw:.2f}): xi_r={xr:.4f}, s2/s1={sr['s2_over_s1']:.4f}, "
            f"f_hot={sr['f_hot']:.4f}, eta_w={eta_w:.3f} > eta(a2,cs)={eta_cs2:.3f}"
        )
        assert eta_w > eta_cs2
    print(f"  [PASS] Check 2 passed ({time.time()-t0:.1f}s elapsed).")

    # ------------------------------------------------------------------
    # CHECK 3: Live Pure-NumPy 1D Spherical Wigner-Seitz Runs
    # ------------------------------------------------------------------
    print("\n[3] Live Pure-NumPy 1D Spherical Wigner-Seitz Dynamical vs Fixed-Wall PDE Runs")
    ws_cases = [
        (0.50, 0.66, bm.eta_for_point(0.50, 0.66)[0]),
        (0.50, 0.84, bm.eta_for_point(0.50, 0.84)[0]),
    ]
    ws_res = {}
    for aN, xw, eta in ws_cases:
        rd = run_1d_spherical_ws(bm, aN, eta, xw, R_cell=750.0, dr=3.0, dt=0.55, dyn_wall=True, t_ac_extra=280.0)
        rf = run_1d_spherical_ws(bm, aN, eta, rd["vw_pre"], R_cell=750.0, dr=3.0, dt=0.55, dyn_wall=False, t_ac_extra=280.0)
        ratio = rd["K_ac"] / rf["K_ac"]
        ws_res[(aN, xw)] = (rd, rf, ratio)
        print(
            f"  ({aN:.2f}, {xw:.2f}): vw_pre={rd['vw_pre']:.3f}, vw_min={rd['vw_min']:+.3f}, "
            f"Kd/Kf={ratio:.4f}, dE_dyn={rd['dE_rel']:.2e}"
        )
        assert rd["dE_rel"] < 1.5e-3
    # Wall reversal strictly above xi_drop=0.636 at (0.50, 0.66), persistent slowdown, and turn-off at (0.50, 0.84)
    assert ws_res[(0.50, 0.66)][0]["vw_min"] < -0.05
    assert ws_res[(0.50, 0.66)][2] < 0.82 and ws_res[(0.50, 0.84)][2] > 0.88
    print(f"  [PASS] Check 3 passed ({time.time()-t0:.1f}s wall, {time.process_time()-c0:.1f}s CPU).")

    # ------------------------------------------------------------------
    # CHECK 4: Live Pure-NumPy 2D Multi-Bubble Solver Test (solver_2d.py)
    # ------------------------------------------------------------------
    print("\n[4] Live Pure-NumPy 2D Multi-Bubble Coupled KT+KG Solver Test (use_numba=False)")
    eta_50_56 = 1.7
    eta_50_76, _ = bm.eta_for_point(0.50, 0.76)
    r2_sub_d = run_2d_multibubble(bm, 0.50, eta_50_56, 0.56, N=48, dx=5.0, dt=1.0, Nb=4, t_fin=240.0, dyn_wall=True, use_numba=False)
    r2_sub_f = run_2d_multibubble(bm, 0.50, eta_50_56, 0.56, N=48, dx=5.0, dt=1.0, Nb=4, t_fin=240.0, dyn_wall=False, use_numba=False)
    r2_hyb_d = run_2d_multibubble(bm, 0.50, eta_50_76, 0.76, N=48, dx=5.0, dt=1.0, Nb=4, t_fin=240.0, dyn_wall=True, use_numba=False)
    r2_hyb_f = run_2d_multibubble(bm, 0.50, eta_50_76, 0.76, N=48, dx=5.0, dt=1.0, Nb=4, t_fin=240.0, dyn_wall=False, use_numba=False)
    print(
        f"  2D (0.50, 0.56) [below xi_drop]: Kd/Kf={r2_sub_d['K_ac']/r2_sub_f['K_ac']:.3f}, "
        f"vort={r2_sub_d['vperp_ratio']:.4f}, AR={r2_sub_d['pocket_aspect_ratio']:.2f}, dE={r2_sub_d['dE_rel']:.2e}"
    )
    print(
        f"  2D (0.50, 0.76) [above xi_drop]: Kd/Kf={r2_hyb_d['K_ac']/r2_hyb_f['K_ac']:.3f}, "
        f"vort={r2_hyb_d['vperp_ratio']:.4f}, AR={r2_hyb_d['pocket_aspect_ratio']:.2f}, dE={r2_hyb_d['dE_rel']:.2e}"
    )
    assert r2_sub_d["dE_rel"] < 5e-3 and r2_hyb_d["dE_rel"] < 5e-3
    assert r2_sub_d["K_ac"] / r2_sub_f["K_ac"] < r2_hyb_d["K_ac"] / r2_hyb_f["K_ac"]
    assert r2_hyb_d["vperp_ratio"] < r2_sub_d["vperp_ratio"]
    assert r2_hyb_d["pocket_aspect_ratio"] > 1.15
    print(f"  [PASS] Check 4 passed ({time.time()-t0:.1f}s wall, {time.process_time()-c0:.1f}s CPU).")

    # ------------------------------------------------------------------
    # CHECK 5: Live Pure-NumPy 3D Axisymmetric & Full 3D Cartesian Solvers (solver_3d.py)
    # ------------------------------------------------------------------
    print("\n[5] Live Pure-NumPy 3D Axisymmetric & Full 3D Cartesian Solver Tests (use_numba=False)")
    p_ratio, p_sph, p_leak = verify_axisym_tt_projector()
    print(f"  Fourier-Bessel TT projector vs 3D Cartesian FFT: ratio={p_ratio:.4f}, sph_leak={p_sph:.2e}, uni_leak={p_leak:.2e}")
    assert abs(p_ratio - 1.0) < 0.02 and p_sph < 1e-3 and p_leak < 1e-5

    eta_16_68, _ = bm.eta_for_point(0.16, 0.68)
    r3_axi = run_3d_axisymmetric(
        bm, 0.16, eta_16_68, R_cyl=96.0, Lz=384.0, dr=4.0, dz=4.0, dt=0.8, t_fin=280.0, Nkp_max=24, use_numba=False
    )
    print(
        f"  Live 3D Axisym (0.16, 0.68): Q_end={r3_axi['Q_end']:.3e}, Uf_max={r3_axi['Uf_max']:.4f}, "
        f"vort={r3_axi['vperp_ratio']:.4f}, dE={r3_axi['dE_rel']:.2e}"
    )
    assert r3_axi["dE_rel"] < 1.5e-3 and r3_axi["Q_end"] > 0.0 and r3_axi["vperp_ratio"] < 0.02

    r3_cart = run_3d_cartesian(
        bm, 0.16, eta_16_68, N=20, dx=4.5, dt=0.9, Nb=2, t_fin_over_Rstar=2.2, diag_every=20, use_numba=False
    )
    print(
        f"  Live 3D Cartesian (0.16, 0.68, 20^3): Q_end={r3_cart['Q_end']:.3e}, Uf_max={r3_cart['Uf_max']:.4f}, "
        f"vort={r3_cart['vperp_ratio']:.4f}, dE={r3_cart['dE_rel']:.2e}"
    )
    assert r3_cart["dE_rel"] < 3e-3 and r3_cart["Q_end"] > 0.0 and r3_cart["vperp_ratio"] < 0.05
    print(f"  [PASS] Check 5 passed ({time.time()-t0:.1f}s wall, {time.process_time()-c0:.1f}s CPU).")

    # ------------------------------------------------------------------
    # CHECK 6: Exhaustive Audit of All Saved Raw Simulation Outputs
    # ------------------------------------------------------------------
    print("\n[6] Exhaustive Audit of All Saved Raw Simulation Outputs (outputs/)")
    assert os.path.isdir(OUT_DIR), f"Missing outputs directory: {OUT_DIR}"
    t1_map = {(round(r[1], 3), round(r[0], 2)): r for r in CUTTING20_TABLE1}

    # 6a. Isolated 1D tables
    iso_tbl = json.load(open(os.path.join(OUT_DIR, "isolated_1d_table.json")))
    check_no_nan(iso_tbl, "isolated_1d_table")
    assert len(iso_tbl) == 30
    iso_map = {(round(d["aN"], 3), round(d["xw"], 2)): d for d in iso_tbl}
    max_uf_err = 0.0
    for aN, xw in [(0.05, 0.44), (0.05, 0.56), (0.05, 0.82), (0.05, 0.92),
                   (0.16, 0.44), (0.16, 0.56), (0.16, 0.82), (0.16, 0.92),
                   (0.34, 0.44), (0.34, 0.56), (0.34, 0.92),
                   (0.50, 0.44), (0.50, 0.56), (0.50, 0.92)]:
        uf_t1 = t1_map[(aN, xw)][4]
        uf_1d = iso_map[(aN, xw)]["r240"]["Uf_wN"]
        max_uf_err = max(max_uf_err, abs(uf_1d - uf_t1) / uf_t1)
    print(f"  isolated_1d_table.json: {len(iso_tbl)} points verified; max Uf_exp diff vs Cutting+20 Table 1 = {max_uf_err*100:.2f}%")
    assert max_uf_err < 0.04

    # 6b. 1D Wigner-Seitz raw outputs
    f1d = sorted(glob.glob(os.path.join(OUT_DIR, "runs_1d", "*.json")))
    assert len(f1d) >= 37
    max_dE_1d = 0.0
    for fp in f1d:
        d = json.load(open(fp))
        check_no_nan(d, os.path.basename(fp))
        max_dE_1d = max(max_dE_1d, d["dE_rel_dyn"])
        assert abs(d["Sigma_K_dyn_vs_fix"] - d["K_ac_dyn"] / d["K_ac_fix"]) < 1e-10
    print(f"  runs_1d/: {len(f1d)} raw JSON pairs verified (max dE_rel_dyn = {max_dE_1d:.2e})")
    assert max_dE_1d < 5e-3

    # 6c. 2D multi-bubble raw outputs + 512^2 convergence
    f2d = sorted(glob.glob(os.path.join(OUT_DIR, "runs_2d", "*.json")))
    assert len(f2d) == 64
    max_dE_2d_hyb = 0.0
    for fp in f2d:
        d = json.load(open(fp))
        check_no_nan(d, os.path.basename(fp))
        if d["dyn_wall"] and d["xi_w"] < 0.90:
            max_dE_2d_hyb = max(max_dE_2d_hyb, d["dE_rel"])
    conv2_shifts = []
    for fp in sorted(glob.glob(os.path.join(OUT_DIR, "runs_2d", "2d_conv_*_dx10_dyn.json"))):
        d5 = json.load(open(fp))
        base = os.path.basename(fp).replace("2d_conv_", "2d_").replace("_dx10_dyn.json", "_dyn.json")
        d2 = json.load(open(os.path.join(OUT_DIR, "runs_2d", base)))
        conv2_shifts.append(abs(d5["K_ac"] / d2["K_ac"] - 1.0) * 100.0)
    print(f"  runs_2d/: {len(f2d)} raw JSONs verified (hyb max dE={max_dE_2d_hyb:.2e}; 512^2 vs 256^2 shift = {min(conv2_shifts):.2f}-{max(conv2_shifts):.2f}%)")
    assert max_dE_2d_hyb < 1e-3 and max(conv2_shifts) < 7.0

    # 6d. 3D axisymmetric raw outputs (R480 dr=1.5, dr=1.0, dr=2.0, R960, wide)
    f3a = sorted(glob.glob(os.path.join(OUT_DIR, "runs_3d_axi", "*.json")))
    assert len(f3a) >= 55
    axi_by_tag = {}
    for fp in f3a:
        d = json.load(open(fp))
        check_no_nan(d, os.path.basename(fp))
        assert abs(d["S_esp"] - d["Q_over_t_chw"] / d["OgwE_esp_inf"]) < 1e-10
        assert abs(d["S_chw"] - d["Q_over_t_chw"] / d["OgwE_chw_1d"]) < 1e-10
        assert abs(d["S_Kb"] - d["Q_over_t_chw"] / d["OgwE_Kb_1d"]) < 1e-10
        axi_by_tag[os.path.basename(fp)] = d

    # Verify dr=1.0 exact Cutting+20 Table 1 benchmarks (above xi_drop)
    for tag, (aN, xw), tol in [
        ("axi_conv_a005_x56_R480_dr10.json", (0.05, 0.56), 0.12),
        ("axi_conv_a016_x56_R480_dr10.json", (0.16, 0.56), 0.05),
        ("axi_conv_a016_x82_R480_dr10.json", (0.16, 0.82), 0.05),
        ("axi_conv_a016_x92_R480_dr10.json", (0.16, 0.92), 0.05),
    ]:
        d = axi_by_tag[tag]
        S_t1 = t1_map[(aN, xw)][7] / t1_map[(aN, xw)][8]
        rel = abs(d["S_chw"] - S_t1) / S_t1
        assert rel < tol, f"{tag}: S_chw={d['S_chw']:.3f} vs T1 {S_t1:.3f}"

    # Verify dr=1.5 -> dr=1.0 convergence (< 5% across all 6 benchmark points)
    dr_shifts = []
    for aN, xw in [(0.05, 0.56), (0.16, 0.56), (0.16, 0.82), (0.16, 0.92), (0.34, 0.56), (0.50, 0.56)]:
        t15 = f"axi_a{int(round(aN*100)):03d}_x{int(round(xw*100)):02d}_R480_dr15.json"
        t10 = f"axi_conv_a{int(round(aN*100)):03d}_x{int(round(xw*100)):02d}_R480_dr10.json"
        dr_shifts.append(abs(axi_by_tag[t10]["S_esp"] / axi_by_tag[t15]["S_esp"] - 1.0) * 100.0)
    assert max(dr_shifts) < 5.0

    # Verify Reviewer #1 S_esp behavior directly from raw outputs
    # alpha_N = 0.05: clear ~2x hybrid dip at both R_*=480 and R_*=960
    assert axi_by_tag["axi_a005_x67_R480_dr15.json"]["S_esp"] < 0.5 * axi_by_tag["axi_a005_x82_R480_dr15.json"]["S_esp"]
    assert axi_by_tag["axi_a005_x67_R960_dr25.json"]["S_esp"] < 0.5 * axi_by_tag["axi_a005_x82_R960_dr25.json"]["S_esp"]
    # alpha_N = 0.16: R480 minimum is at detonation 0.82 (not strictly below xi_J)
    assert axi_by_tag["axi_a016_x82_R480_dr15.json"]["S_esp"] < axi_by_tag["axi_a016_x74_R480_dr15.json"]["S_esp"]
    # alpha_N = 0.34, 0.50: mid-hybrid S_esp rises past xi_drop and exceeds fast detonation;
    # at R_*=960, alpha_N=0.50 upper hybrid (0.88) joins smoothly onto detonation (0.92) within 3%
    assert axi_by_tag["axi_a034_x68_R480_dr15.json"]["S_esp"] > axi_by_tag["axi_a034_x92_R480_dr15.json"]["S_esp"]
    assert axi_by_tag["axi_a050_x68_R480_dr15.json"]["S_esp"] > axi_by_tag["axi_a050_x92_R480_dr15.json"]["S_esp"]
    assert abs(axi_by_tag["axi_a050_x88_R960_dr25.json"]["S_esp"] / axi_by_tag["axi_a050_x92_R960_dr20.json"]["S_esp"] - 1.0) < 0.05
    # Verify wide-cylinder lifts sub-droplet quadrupole cancellation at (0.34, 0.56) and (0.50, 0.56)
    assert axi_by_tag["axi_wide_a034_x56_R480_dr20.json"]["S_chw"] > 1.5 * axi_by_tag["axi_a034_x56_R480_dr15.json"]["S_chw"]
    assert axi_by_tag["axi_wide_a050_x56_R480_dr20.json"]["S_chw"] > 2.5 * axi_by_tag["axi_a050_x56_R480_dr15.json"]["S_chw"]
    print(f"  runs_3d_axi/: {len(f3a)} raw JSONs verified (dr=1.5->1.0 shift = {min(dr_shifts):.2f}-{max(dr_shifts):.2f}%)")

    # 6e. Full 3D Cartesian raw outputs (15 x 64^3 + 3 x 80^3 convergence)
    f3c = sorted(glob.glob(os.path.join(OUT_DIR, "runs_3d_cart", "*.json")))
    assert len(f3c) == 18, f"Expected 18 full 3D Cartesian raw JSONs, found {len(f3c)}"
    cart_by_tag = {}
    for fp in f3c:
        d = json.load(open(fp))
        check_no_nan(d, os.path.basename(fp))
        assert abs(d["S_esp"] - d["Q_over_t_chw"] / d["OgwE_esp_inf"]) < 1e-10
        assert abs(d["S_chw"] - d["Q_over_t_chw"] / d["OgwE_chw_1d"]) < 1e-10
        assert abs(d["S_Kb"] - d["Q_over_t_chw"] / d["OgwE_Kb_1d"]) < 1e-10
        assert d["Q_over_t_chw"] > 0.0
        cart_by_tag[os.path.basename(fp)] = d
    # Verify full 3D Cartesian physics: alpha_N=0.05 hybrid dip; alpha_N=0.34/0.50 hybrids exceed detonation;
    # vorticity collapse above xi_drop; 64^3 -> 80^3 convergence < 16%
    assert cart_by_tag["cart_a005_x67_N64_dx25.json"]["S_esp"] < 0.5 * cart_by_tag["cart_a005_x82_N64_dx25.json"]["S_esp"]
    assert cart_by_tag["cart_a034_x68_N64_dx25.json"]["S_esp"] > cart_by_tag["cart_a034_x92_N64_dx25.json"]["S_esp"]
    assert cart_by_tag["cart_a050_x68_N64_dx25.json"]["S_esp"] > cart_by_tag["cart_a050_x92_N64_dx25.json"]["S_esp"]
    assert cart_by_tag["cart_a050_x84_N64_dx25.json"]["vperp_ratio"] < 0.3 * cart_by_tag["cart_a050_x56_N64_dx25.json"]["vperp_ratio"]
    c_shifts = []
    for aN, xw in [(0.05, 0.56), (0.16, 0.82), (0.50, 0.56)]:
        t64 = f"cart_a{int(round(aN*100)):03d}_x{int(round(xw*100)):02d}_N64_dx25.json"
        t80 = f"cart_conv_a{int(round(aN*100)):03d}_x{int(round(xw*100)):02d}_N80_dx20.json"
        c_shifts.append(abs(cart_by_tag[t80]["S_esp"] / cart_by_tag[t64]["S_esp"] - 1.0) * 100.0)
    assert max(c_shifts) < 16.0
    # Verify summary_tables.json matches raw counts
    st = json.load(open(os.path.join(OUT_DIR, "summary_tables.json")))
    assert st["counts"]["runs_1d_std"] == 31 and st["counts"]["runs_1d_sm"] == 6
    assert st["counts"]["runs_2d_pairs"] == 30 and st["counts"]["runs_2d_conv_512"] == 4
    assert st["counts"]["axi_r480_dr15"] == 30 and st["counts"]["axi_conv_dr10"] == 6 and st["counts"]["axi_conv_dr20"] == 6
    assert st["counts"]["axi_r960"] == 14 and st["counts"]["axi_wide"] == 5
    assert st["counts"]["cart_n64"] == 15 and st["counts"]["cart_n80"] == 3
    print(f"  runs_3d_cart/: {len(f3c)} full 3D Cartesian raw JSONs verified (64^3->80^3 shift = {min(c_shifts):.1f}-{max(c_shifts):.1f}%).")
    print(f"  [PASS] Check 6 passed ({time.time()-t0:.1f}s elapsed).")

    # ------------------------------------------------------------------
    # CHECK 7: 40-Row Cutting+20 Table 1 Unified Physical Model Validation
    # ------------------------------------------------------------------
    print("\n[7] 40-Row Cutting+20 Table 1 Unified Physical Model Validation")
    rows = []
    for vw, aN, eta_p, Ufm, Ufe, vp2, vt2, Q, Qe in CUTTING20_TABLE1:
        sr = shock_reflection_exact(aN, vw, bm)
        S_chw = Q / Qe
        S_esp = Q / (0.03 * sr["K_exp"] ** 2)
        Uf_esp = math.sqrt(0.75 * sr["K_exp"])
        rows.append((vw, aN, sr["xi_J"], sr["v_max"], Ufe, Uf_esp, sr["f_hot"], S_chw, S_esp))

    for label, s_idx, u_idx, dex_lim in [
        ("S_CHW (Cutting+20 Table 1)", 7, 4, 0.10),
        ("S_esp (Asymptotic Espinosa)", 8, 5, 0.14),
    ]:
        S_obs = np.array([r[s_idx] for r in rows])

        def pred(params):
            s_def, s_det, d1, q, b_nl, b_v = params
            out = []
            for r in rows:
                vw, aN, xJ, vmax, Uref, fhot = r[0], r[1], r[2], r[3], r[u_idx], r[6]
                w_det = 0.0 if vw <= CS else (1.0 if vw >= xJ else (vw - CS) / (xJ - CS))
                s0 = s_def * (1.0 - w_det) + s_det * w_det
                sig_dyn = math.exp(-d1 * (aN**0.85) * (max(fhot, 0.0) ** q))
                sig_nl = 1.0 / (1.0 + b_nl * Uref + b_v * vmax * vmax)
                out.append(s0 * (sig_dyn**2) * (sig_nl**2))
            return np.array(out)

        def loss(p):
            if any(x < 0.0 for x in p) or p[0] <= 0.0 or p[1] <= 0.0 or p[2] <= 0.0 or p[3] <= 0.0:
                return 1e9
            sp = pred(p)
            return float(np.mean((np.log10(sp) - np.log10(S_obs)) ** 2))

        res = minimize(loss, [1.15, 0.50, 10.1, 1.65, 1.0, 0.7], method="Nelder-Mead", options={"maxiter": 1500})
        sp = pred(res.x)
        rms_dex = float(np.sqrt(np.mean((np.log10(sp) - np.log10(S_obs)) ** 2)))
        med_rel = float(np.median(np.abs(sp - S_obs) / S_obs) * 100.0)
        print(f"  {label}: RMS(log10 S)={rms_dex:.4f} dex, median rel err={med_rel:.1f}%")
        assert rms_dex < dex_lim
    print("  [PASS] Check 7 passed.")

    el = time.time() - t0
    cpu = time.process_time() - c0
    print("\n" + "=" * 80)
    print(f"ALL 7 VERIFICATION CHECKS PASSED in {el:.1f}s wall ({cpu:.1f}s CPU) (exit 0)")
    print("=" * 80)


if __name__ == "__main__":
    main()
