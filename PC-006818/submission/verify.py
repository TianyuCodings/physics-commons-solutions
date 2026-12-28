#!/usr/bin/env python3
"""
Verification script for PC-006818:
Rigorous Reactive-Depolarization Upper Bounds, Sharpened Metallic s-Wave /
Anomalous-Skin-Effect Scaling, Patch/Charge Noise-Floor Discrimination, and
Quantitative Audit of arXiv:2403.06051 for Thermally Enhanced Non-Contact
Electromagnetic Casimir Friction.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""

import time
import numpy as np
from scipy import integrate, special

# Fundamental SI constants (CODATA 2018 / exact SI)
HBAR = 1.054571817e-34      # J s
KB = 1.380649e-23           # J / K
C0 = 2.99792458e8           # m / s
EPS0 = 8.8541878128e-12     # F / m
MU0 = 4.0e-7 * np.pi        # H / m
E_CHG = 1.602176634e-19     # C
SIGMA_SB = (np.pi**2 * KB**4) / (60.0 * HBAR**3 * C0**2)

# =============================================================================
# Published material models (all parameters from opened literature)
# =============================================================================
def eps_SiO2(w):
    """Amorphous SiO2 2-oscillator model: Volokitin, Phys. Rev. B 94, 235450 (2016) [arXiv:1608.06042]."""
    eps_inf = 2.0014
    s1, w1, g1 = 4.4767e27, 8.6732e13, 3.3026e12
    s2, w2, g2 = 2.3584e28, 2.0219e14, 8.3983e12
    return eps_inf + s1 / (w1**2 - w**2 - 1j * g1 * w) + s2 / (w2**2 - w**2 - 1j * g2 * w)

def eps_SiC(w):
    """SiC polar oscillator model: Volokitin & Persson, Phys. Rev. B 68, 155420 (2003) [cond-mat/0605522], Eq. (68)."""
    eps_inf = 6.7
    wL, wT, gam = 1.8e14, 1.49e14, 8.9e11
    return eps_inf * (1.0 + (wL**2 - wT**2) / (wT**2 - w**2 - 1j * gam * w))

def eps_BST(w):
    """BST GHz oscillator model from Xu et al. [arXiv:2403.06051] SM Sec. II:
    eps_inf=2.9, wL=1.3e10 s^-1, wT=5.7e9 s^-1, gamma=2.8e8 s^-1 (w_s = 2pi * 1.84 GHz)."""
    eps_inf = 2.9
    wL, wT, gam = 1.3e10, 5.7e9, 2.8e8
    return eps_inf * (1.0 + (wL**2 - wT**2) / (wT**2 - w**2 - 1j * gam * w))

def eps_meta5k(w):
    """Hypothetical 5 kHz metamaterial model from Xu et al. [arXiv:2403.06051] SM Sec. II:
    wT=2pi*5000 s^-1, gamma=2pi*100 s^-1, B=5e9 s^-2, eps_inf=10 (matching w_s=2pi*1.18e4 Hz & Im(eps(wT))=2533)."""
    eps_inf = 10.0
    wT, gam, B = 2.0 * np.pi * 5000.0, 2.0 * np.pi * 100.0, 5.0e9
    return eps_inf * (1.0 + B / (wT**2 - w**2 - 1j * gam * w))

WP_AU = 1.71e16
GAM_AU_300 = 4.05e13
VF_AU = 1.40e6
SIG_AU_300 = EPS0 * WP_AU**2 / GAM_AU_300

WP_CU = 1.6e16
GAM_CU_273 = 2.5e13
VF_CU = 1.57e6
SIG_CU_273 = EPS0 * WP_CU**2 / GAM_CU_273

def eps_Au(w, gam=GAM_AU_300):
    return 1.0 - WP_AU**2 / (w * (w + 1j * gam))

def eps_Cu(w, gam=GAM_CU_273):
    return 1.0 - WP_CU**2 / (w * (w + 1j * gam))

# =============================================================================
# Core bound helpers
# =============================================================================
def T_opt(M):
    return 1.0 if M >= 1.0 else 4.0 * M / ((1.0 + M)**2)

def d_min_ab(a, b):
    if a >= 0.0:
        return a * a + b * b
    elif a <= -1.0:
        return (a + 1.0)**2 + b * b
    else:
        return b * b

def d_min_chi(chi):
    inv = 1.0 / chi
    a, b = inv.real, -inv.imag
    dm = d_min_ab(a, b)
    return dm, (b * b) / dm, a, b

def I3_opt_closed(M):
    """Closed-form analytical momentum integral int_0^inf x^3 T_opt(M e^{-2x}) dx."""
    if M <= 1e-7:
        return 1.5 * M * (1.0 - M / 8.0 + M**2 / 27.0)
    if M <= 1.0:
        val, _ = integrate.quad(
            lambda t: (t**2) * M / (np.exp(t) + M),
            0.0, 60.0, epsabs=1e-14, epsrel=1e-13
        )
        return 0.75 * val
    L = np.log(M)
    return (
        L**4 / 64.0
        + L**3 / 8.0
        + 0.75 * np.log(2.0) * L**2
        + (np.pi**2 / 8.0) * L
        + 1.125 * special.zeta(3)
    )

def mixed_rank1_bound(chiA, chiB, g):
    """Closed-form 1D maximization of the rigorous two-body reactive-depolarization bound."""
    invA, invB = 1.0 / chiA, 1.0 / chiB
    aA, bA = invA.real, -invA.imag
    aB, bB = invB.real, -invB.imag

    def one_dir(a1, b1, a2, b2):
        rmax = (g**2) / d_min_ab(a1, b1)
        cands = [0.0, rmax]
        if abs(a1) > 1e-18:
            r0 = -a2 / a1
            if 0.0 < r0 < rmax:
                cands.append(r0)
        if abs(a1 + 1.0) > 1e-18:
            r1 = -(a2 + 1.0) / (a1 + 1.0)
            if 0.0 < r1 < rmax:
                cands.append(r1)
        for P, R in [
            (a1**2 + b1**2, a2**2 + b2**2),
            ((a1 + 1.0)**2 + b1**2, (a2 + 1.0)**2 + b2**2),
            (b1**2, b2**2),
        ]:
            if P > 0.0 and R > 0.0:
                rs = np.sqrt(R / P)
                if 0.0 < rs < rmax:
                    cands.append(rs)
        best = 0.0
        for r in cands:
            ell = np.clip(-(a1 * r + a2) / (1.0 + r), 0.0, 1.0)
            val = 4.0 * b1 * b2 * r / (((a1 + ell) * r + (a2 + ell))**2 + (b1 * r + b2)**2)
            if val > best:
                best = val
        return best

    return min(one_dir(aA, bA, aB, bB), one_dir(aB, bB, aA, bA))

# =============================================================================
# Section 1: Exact Kubo-Rytov Matrix Identity & Random-Matrix Bound Stress Tests
# =============================================================================
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: Kubo-Rytov Identity, Closed-Form I3_opt, and 7,000 Random PSD Tests")
    print("=" * 78)
    rng = np.random.default_rng(20261227)

    # 1A. Kubo-Rytov identity 4 Tr[G Y_BB G^T Y_AA - G Y_BA G Y_BA] == 4 Tr[B_A W_AB B_B W_AB^dag]
    max_id_err = 0.0
    for NA, NB in [(1, 1), (2, 3), (4, 4), (6, 5)]:
        N = NA + NB
        Q, _ = np.linalg.qr(rng.standard_normal((N, N)))
        L = (Q * rng.uniform(0.01, 0.99, N)) @ Q.T
        cA = rng.uniform(-4.0, 4.0) + 1j * rng.uniform(0.1, 3.0)
        cB = rng.uniform(-4.0, 4.0) + 1j * rng.uniform(0.1, 3.0)
        invV = np.diag([1.0 / cA] * NA + [1.0 / cB] * NB)
        W = np.linalg.inv(invV + L)
        Y = W.imag
        G = L[:NA, NA:]
        BA = -(invV[:NA, :NA]).imag
        BB = -(invV[NA:, NA:]).imag
        T_rytov = 4.0 * np.real(np.trace(BA @ W[:NA, NA:] @ BB @ W[:NA, NA:].conj().T))
        T_kubo = 4.0 * np.trace(G @ Y[NA:, NA:] @ G.T @ Y[:NA, :NA] - G @ Y[NA:, :NA] @ G @ Y[NA:, :NA])
        rel = abs(T_rytov - T_kubo) / T_rytov
        max_id_err = max(max_id_err, rel)
    print(f"Kubo-Rytov identity max relative error (arbitrary NA x NB): {max_id_err:.2e}")
    assert max_id_err < 1e-12

    # 1B. Closed-form I3_opt(M) vs direct quadrature
    max_i3_err = 0.0
    for M in [0.01, 0.1, 0.5, 1.0, 2.0, 10.0, 1e3, 1e6]:
        pts = [0.5 * np.log(M)] if M > 1.0 else None
        direct, _ = integrate.quad(
            lambda x: (x**3) * T_opt(M * np.exp(-2.0 * x)),
            0.0, 60.0, epsabs=1e-13, epsrel=1e-12, points=pts
        )
        cf = I3_opt_closed(M)
        rel = abs(direct - cf) / direct
        max_i3_err = max(max_i3_err, rel)
    # Check flat-plate resonance attainment I3_sc(M) = -3/2 Li_3(-M) vs I3_opt(M):
    ratio_1e3 = I3_opt_closed(1e3) / (0.75 * integrate.quad(lambda t: t**2 * 1e3 / (np.exp(t) + 1e3), 0.0, 80.0)[0])
    ratio_1e6 = I3_opt_closed(1e6) / (0.75 * integrate.quad(lambda t: t**2 * 1e6 / (np.exp(t) + 1e6), 0.0, 80.0)[0])
    print(f"Closed-form I3_opt(M) max relative error vs quad: {max_i3_err:.2e}")
    print(f"Opt-to-planar-resonance ratio I3_opt/I3_sc: M<=1 => 1.000, M=1e3 => {ratio_1e3:.4f}, M=1e6 => {ratio_1e6:.4f}")
    assert max_i3_err < 1e-11

    # 1C. 7,000 random 2-body PSD matrices 0 <= L_tot <= I across all 3 identical + 4 mixed regimes
    regimes = [
        ("Identical dielectric (a>0)",       lambda: (rng.uniform(0.3, 10.0) + 1j * rng.uniform(0.01, 1.0), None)),
        ("Identical polariton (-1<a<0)",     lambda: (-rng.uniform(1.1, 10.0) + 1j * rng.uniform(0.05, 1.0), None)),
        ("Identical ENZ/weak-neg (a<-1)",    lambda: (-rng.uniform(0.05, 0.9) + 1j * rng.uniform(0.01, 0.3), None)),
        ("Mixed: metal + dielectric",        lambda: (-rng.uniform(2.0, 20.0) + 1j * rng.uniform(0.1, 5.0),
                                                      rng.uniform(0.5, 8.0) + 1j * rng.uniform(0.01, 1.0))),
        ("Mixed: two distinct dielectrics",  lambda: (rng.uniform(0.5, 10.0) + 1j * rng.uniform(0.01, 1.0),
                                                      rng.uniform(0.5, 10.0) + 1j * rng.uniform(0.01, 1.0))),
        ("Mixed: ENZ + dielectric",          lambda: (-rng.uniform(0.1, 0.8) + 1j * rng.uniform(0.01, 0.2),
                                                      rng.uniform(0.5, 10.0) + 1j * rng.uniform(0.01, 1.0))),
        ("Mixed: metal + ENZ",               lambda: (-rng.uniform(2.0, 10.0) + 1j * rng.uniform(0.1, 2.0),
                                                      -rng.uniform(0.1, 0.8) + 1j * rng.uniform(0.01, 0.2))),
    ]
    for name, gen in regimes:
        max_ratio = 0.0
        for _ in range(1000):
            cA, cB = gen()
            identical = cB is None
            if identical:
                cB = cA
            NA, NB = 4, 4
            QA, _ = np.linalg.qr(rng.standard_normal((NA, NA)))
            QB, _ = np.linalg.qr(rng.standard_normal((NB, NB)))
            LAA = (QA * rng.uniform(0.02, 0.98, NA)) @ QA.T
            LBB = (QB * rng.uniform(0.02, 0.98, NB)) @ QB.T
            u = rng.standard_normal(NA); u /= np.linalg.norm(u)
            v = rng.standard_normal(NB); v /= np.linalg.norm(v)
            c0 = (u @ np.linalg.solve(LAA, u)) * (v @ np.linalg.solve(LBB, v))
            c1 = (u @ np.linalg.solve(np.eye(NA) - LAA, u)) * (v @ np.linalg.solve(np.eye(NB) - LBB, v))
            g = rng.uniform(0.05, 1.0) * min(0.5, 0.999 / np.sqrt(max(c0, c1)))
            G = g * np.outer(u, v)
            L = np.block([[LAA, G], [G.T, LBB]])
            ev = np.linalg.eigvalsh(L)
            assert ev[0] >= -1e-11 and ev[-1] <= 1.0 + 1e-11
            invV = np.diag([1.0 / cA] * NA + [1.0 / cB] * NB)
            W = np.linalg.inv(invV + L)
            BA = -(invV[:NA, :NA]).imag
            BB = -(invV[NA:, NA:]).imag
            T_ex = 4.0 * np.real(np.trace(BA @ W[:NA, NA:] @ BB @ W[:NA, NA:].conj().T))
            if identical:
                dm, cr, _, _ = d_min_chi(cA)
                bnd = cr * T_opt((g**2) / dm)
            else:
                bnd = mixed_rank1_bound(cA, cB, g)
            ratio = T_ex / bnd
            if ratio > max_ratio:
                max_ratio = ratio
        print(f"  {name:34s}: max(T_exact / bound) = {max_ratio:.6f} <= 1.0")
        assert max_ratio <= 1.0 + 1e-10

    # 1D. Blackbody propagating-wave limit at 300 K
    gamma_bb_300 = SIGMA_SB * (300.0**4) / (C0**2)
    print(f"Propagating-wave blackbody limit Gamma_BB(300K) = sigma_SB T^4 / c^2 = {gamma_bb_300:.4e} kg s^-1 m^-2")
    assert abs(gamma_bb_300 - 5.1072e-15) / 5.1072e-15 < 1e-3

# =============================================================================
# Section 2: Plate-Plate Reactive-Depolarization Bounds for Real Materials
# =============================================================================
def verify_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: Plate-Plate Reactive-Depolarization Bounds vs Retarded Planar Values")
    print("=" * 78)

    w_ir = np.unique(np.concatenate([
        np.geomspace(1e8, 5e13, 120),
        np.linspace(5e13, 2.8e14, 1000),
        np.geomspace(2.8e14, 2e15, 100),
    ]))
    w_bst = np.unique(np.concatenate([
        np.geomspace(1e5, 4e9, 100),
        np.linspace(4e9, 1.6e10, 1200),
        np.geomspace(1.6e10, 1e13, 100),
    ]))
    w_5k = np.unique(np.concatenate([
        np.geomspace(1e1, 2e4, 100),
        np.linspace(2e4, 1.0e5, 1400),
        np.geomspace(1.0e5, 1e8, 100),
    ]))

    xs = np.unique(np.concatenate([np.geomspace(1e-5, 0.1, 30), np.linspace(0.1, 22.0, 150)]))
    em2 = np.exp(-2.0 * xs)

    def eval_identical(name, eps_fn, d, T, w_grid):
        v_rp = np.zeros(len(w_grid))
        v_rs = np.zeros(len(w_grid))
        v_qp = np.zeros(len(w_grid))
        v_bp = np.zeros(len(w_grid))
        for i, w in enumerate(w_grid):
            xth = HBAR * w / (2.0 * KB * T)
            if xth > 300.0:
                continue
            tpref = (KB * T / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * T * np.sinh(xth)**2))
            eps = eps_fn(w)
            chi = eps - 1.0
            dm, cr, _, _ = d_min_chi(chi)
            v_bp[i] = w * tpref * cr * I3_opt_closed(0.25 / dm) / (4.0 * np.pi * d**4)
            Rp_qs = chi / (chi + 2.0)
            Tp_qs = 4.0 * (Rp_qs.imag**2) * em2 / np.abs(1.0 - (Rp_qs**2) * em2)**2
            v_qp[i] = w * tpref * np.trapezoid((xs**3) * Tp_qs, xs) / (4.0 * np.pi * d**4)
            k0 = w / C0
            kap = xs / d
            q2 = kap**2 + k0**2
            kz = 1j * kap
            kzm = np.sqrt(eps * k0**2 - q2 + 0j)
            kzm = np.where(kzm.imag < 0, -kzm, kzm)
            Rp = (eps * kz - kzm) / (eps * kz + kzm)
            Rs = (kz - kzm) / (kz + kzm)
            Tp = 4.0 * (Rp.imag**2) * em2 / np.abs(1.0 - (Rp**2) * em2)**2
            Ts = 4.0 * (Rs.imag**2) * em2 / np.abs(1.0 - (Rs**2) * em2)**2
            v_rp[i] = w * tpref * np.trapezoid((q2 * kap / d) * Tp, xs) / (4.0 * np.pi)
            v_rs[i] = w * tpref * np.trapezoid((q2 * kap / d) * Ts, xs) / (4.0 * np.pi)
        lnw = np.log(w_grid)
        rp = np.trapezoid(v_rp, lnw)
        rs = np.trapezoid(v_rs, lnw)
        qp = np.trapezoid(v_qp, lnw)
        bp = np.trapezoid(v_bp, lnw)
        assert qp <= bp
        print(f"{name:12s} d={d*1e9:4.0f}nm T={T:3.0f}K | Ret_p={rp:.4e} | Ret_s={rs:.3e} | QS_p={qp:.4e} | Bnd_p={bp:.4e} | Bnd/QS={bp/qp:6.2f}x")
        return rp, rs, qp, bp

    res = {}
    for T in [77.0, 300.0, 600.0]:
        res[("SiO2", T)] = eval_identical("SiO2-SiO2", eps_SiO2, 100e-9, T, w_ir)
    for T in [77.0, 300.0, 600.0]:
        res[("SiC", T)] = eval_identical("SiC-SiC", eps_SiC, 100e-9, T, w_ir)
    res[("BST", 300.0)] = eval_identical("BST-BST", eps_BST, 100e-9, 300.0, w_bst)
    res[("Meta5k", 300.0)] = eval_identical("Meta5kHz", eps_meta5k, 100e-9, 300.0, w_5k)

    # Mixed dielectric pair SiO2-SiC (strictly finite frequency-integrated bound)
    xs_m = np.unique(np.concatenate([np.geomspace(1e-4, 0.1, 20), np.linspace(0.1, 18.0, 90)]))
    em2_m = np.exp(-2.0 * xs_m)
    gs_m = 0.5 * np.exp(-xs_m)
    v_flat = np.zeros(len(w_ir))
    v_bnd = np.zeros(len(w_ir))
    for i, w in enumerate(w_ir):
        xth = HBAR * w / (2.0 * KB * 300.0)
        if xth > 300.0:
            continue
        tpref = (KB * 300.0 / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * 300.0 * np.sinh(xth)**2))
        cA, cB = eps_SiO2(w) - 1.0, eps_SiC(w) - 1.0
        RA, RB = cA / (cA + 2.0), cB / (cB + 2.0)
        Tf = 4.0 * RA.imag * RB.imag * em2_m / np.abs(1.0 - RA * RB * em2_m)**2
        Tb = np.array([mixed_rank1_bound(cA, cB, g) for g in gs_m])
        v_flat[i] = w * tpref * np.trapezoid((xs_m**3) * Tf, xs_m) / (4.0 * np.pi * (100e-9)**4)
        v_bnd[i] = w * tpref * np.trapezoid((xs_m**3) * Tb, xs_m) / (4.0 * np.pi * (100e-9)**4)
    gf_mix = np.trapezoid(v_flat, np.log(w_ir))
    gb_mix = np.trapezoid(v_bnd, np.log(w_ir))
    assert gf_mix < gb_mix
    print(f"SiO2-SiC     d= 100nm T=300K | QS_p={gf_mix:.4e} | Mixed_Bnd_p={gb_mix:.4e} | Bnd/QS={gb_mix/gf_mix:6.2f}x")

    # Spectral tightness vs naive Venkataram-Molesky-Jin-Rodriguez (VMJR) zeta-bound at w = 1e12 rad/s
    print("\nLow-frequency spectral comparison at w = 1e12 rad/s (dimensionless Phi*4*pi*d^4):")
    for name, fn in [("SiO2", eps_SiO2), ("SiC", eps_SiC)]:
        w = 1e12
        chi = fn(w) - 1.0
        dm, cr, _, _ = d_min_chi(chi)
        phi_ours = cr * I3_opt_closed(0.25 / dm)
        zeta = abs(chi)**2 / chi.imag
        phi_vmjr = I3_opt_closed(0.25 * zeta**2)
        Rp = chi / (chi + 2.0)
        x_f = np.linspace(0.0, 20.0, 400)
        em_f = np.exp(-2.0 * x_f)
        phi_flat = np.trapezoid((x_f**3) * 4.0 * (Rp.imag**2) * em_f / np.abs(1.0 - (Rp**2) * em_f)**2, x_f)
        print(f"  {name:4s}: flat={phi_flat:.3e} | Ours={phi_ours:.3e} ({phi_ours/phi_flat:.1f}x) | Naive VMJR={phi_vmjr:.3e} (VMJR/Ours={phi_vmjr/phi_ours:.2e}x)")
        assert phi_flat <= phi_ours < 1e-9 * phi_vmjr

    return res

# =============================================================================
# Section 3: Exact Metallic s-Wave Constants (Local & Anomalous Skin Effect)
# =============================================================================
def f_t_vec(u):
    """Reuter-Sondheimer / Kliewer-Fuchs transverse response function (Q << 2 k_F)."""
    out = np.empty_like(u, dtype=complex)
    big = np.abs(u) > 50.0
    ub = u[big]
    out[big] = 1.0 + 0.2 / (ub**2) + (3.0 / 35.0) / (ub**4)
    us = u[~big]
    out[~big] = 0.75 * us * (2.0 * us + (1.0 - us**2) * np.log((us + 1.0) / (us - 1.0)))
    return out

def verify_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: Exact Metallic s-Wave Constants (Local & Kliewer-Fuchs Anomalous)")
    print("=" * 78)

    # 3A. Exact local skin-depth constants C_{s,par} and C_{s,perp}
    def R_loc(u):
        s = np.sqrt(1.0 - 1j * u)
        return (1.0 - s) / (1.0 + s)

    def inner_x_par(u):
        R = R_loc(u)
        R2 = R**2
        val, _ = integrate.quad(lambda t: -np.log(t) / (abs(1.0 - R2 * t)**2), 0.0, 1.0, epsabs=1e-13, epsrel=1e-12)
        return (R.imag**2) * val

    def inner_x_perp(u):
        R = R_loc(u)
        R2 = R**2
        imR2 = R.imag**2
        imR2_sq = (R2.imag)**2
        val, _ = integrate.quad(
            lambda t: (-0.25 * np.log(t)) * (4.0 * imR2 / (abs(1.0 - R2 * t)**2) + 8.0 * imR2_sq * t / (abs(1.0 - R2 * t)**4)),
            0.0, 1.0, epsabs=1e-13, epsrel=1e-12
        )
        return val

    I_par, _ = integrate.quad(lambda u: inner_x_par(u) / (u**2), 0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200)
    I_perp, _ = integrate.quad(lambda u: inner_x_perp(u) / (u**2), 0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200)
    C_s_par = I_par / (8.0 * np.pi**2)
    C_s_par_born = (3.0 * np.pi - 8.0) / (96.0 * np.pi**2)
    C_s_perp = I_perp / (4.0 * np.pi**2)
    C_s_perp_born = (3.0 * np.pi - 8.0) / (48.0 * np.pi**2)
    # Cross-check closed-form Born integral directly
    I_par_born_num, _ = integrate.quad(lambda u: (R_loc(u).imag**2) / (u**2), 0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200)
    assert abs(I_par_born_num / (8.0 * np.pi**2) - C_s_par_born) / C_s_par_born < 1e-10
    print(f"Local s-wave C_{{s,par}}       = {C_s_par:.10e}  (Born (3pi-8)/(96pi^2) = {C_s_par_born:.10e}, {100*C_s_par_born/C_s_par:.2f}%)")
    print(f"Local s-wave C_{{s,perp}}      = {C_s_perp:.10e}  (Born (3pi-8)/(48pi^2) = {C_s_perp_born:.10e}, {100*C_s_perp_born/C_s_perp:.2f}%)")
    print(f"VP 2003 [cond-mat/0605522] Eq. (58) factor 1/4 overestimates parallel by {0.25/C_s_par:.2f}x and normal by {0.25/C_s_perp:.2f}x")
    assert abs(0.25 / C_s_par - 164.6722) < 0.01
    assert abs(0.25 / C_s_perp - 68.5770) < 0.01

    # 3B. Exact extreme anomalous-skin-effect constants C_{s,par}^anom and C_{s,perp}^anom
    th128, wt128 = np.polynomial.legendre.leggauss(128)
    th128 = 0.25 * np.pi * (th128 + 1.0)
    wt128 = 0.25 * np.pi * wt128
    cos3 = np.cos(th128)**3

    def R_anom_over_v(v):
        """Cancellation-free R_anom(v)/v: since F(v) - 1 = (2i v / pi) int cos^3(t)/(1 - i v cos^3(t)) dt."""
        Fm1_over_v = (2j / np.pi) * np.sum(wt128 * cos3 / (1.0 - 1j * v * cos3))
        F = 1.0 + v * Fm1_over_v
        return Fm1_over_v / (F + 1.0)

    def exact_t_integrals(R):
        """Exact closed-form int_0^1 dt/|1-R^2 t|^2 and int_0^1 t dt/|1-R^2 t|^4."""
        z = R * R
        a, b = z.real, abs(z.imag)
        r2 = a * a + b * b
        if r2 < 1e-12:
            # Smooth Taylor expansion around z = 0 (avoids 0/0 in b -> 0)
            return 1.0 + a + (4.0 * a * a - r2) / 3.0, 0.5 + (4.0 / 3.0) * a
        if b < 1e-15:
            i1 = 1.0 / (1.0 - a)
            i2 = 1.0 / (2.0 * (1.0 - a)**2)
            return i1, i2
        u0, u1 = -a, r2 - a
        j1 = (np.arctan2(u1, b) - np.arctan2(u0, b)) / b
        t1 = -0.5 * (1.0 / (u1 * u1 + b * b) - 1.0 / (u0 * u0 + b * b))
        t2 = (0.5 / (b * b)) * (u1 / (u1 * u1 + b * b) - u0 / (u0 * u0 + b * b) + j1)
        return j1, t1 + a * t2

    def integrand_anom_par(v):
        Rv = R_anom_over_v(v)
        R = v * Rv
        j1, _ = exact_t_integrals(R)
        return 2.0 * (Rv.imag**2) * j1

    def integrand_anom_perp(v):
        Rv = R_anom_over_v(v)
        R = v * Rv
        j1, j2 = exact_t_integrals(R)
        im_R2_over_v = (R * Rv).imag
        return 2.0 * (Rv.imag**2) * j1 + 4.0 * (im_R2_over_v**2) * j2

    I_ap_1, _ = integrate.quad(integrand_anom_par, 0.0, 20.0, epsabs=1e-13, epsrel=1e-11, limit=200)
    I_ap_2, _ = integrate.quad(lambda s: integrand_anom_par(np.exp(s)) * np.exp(s), np.log(20.0), 25.0, epsabs=1e-13, epsrel=1e-11, limit=200)
    I_ap = I_ap_1 + I_ap_2
    I_ap_born_1, _ = integrate.quad(lambda v: 2.0 * (R_anom_over_v(v).imag**2), 0.0, 20.0, epsabs=1e-13, epsrel=1e-11, limit=200)
    I_ap_born_2, _ = integrate.quad(lambda s: 2.0 * (R_anom_over_v(np.exp(s)).imag**2) * np.exp(s), np.log(20.0), 25.0, epsabs=1e-13, epsrel=1e-11, limit=200)
    I_ap_born = I_ap_born_1 + I_ap_born_2
    I_aperp_1, _ = integrate.quad(integrand_anom_perp, 0.0, 20.0, epsabs=1e-13, epsrel=1e-11, limit=200)
    I_aperp_2, _ = integrate.quad(lambda s: integrand_anom_perp(np.exp(s)) * np.exp(s), np.log(20.0), 25.0, epsabs=1e-13, epsrel=1e-11, limit=200)
    I_aperp = I_aperp_1 + I_aperp_2
    C_s_anom_par = (3.0 / (32.0 * np.pi)) * I_ap
    C_s_anom_par_born = (3.0 / (32.0 * np.pi)) * I_ap_born
    C_s_anom_perp = (3.0 / (16.0 * np.pi)) * I_aperp
    print(f"Anomalous s-wave C_{{s,par}}^anom  = {C_s_anom_par:.10e}  (Born = {C_s_anom_par_born:.10e}, {100*C_s_anom_par_born/C_s_anom_par:.2f}%)")
    print(f"Anomalous s-wave C_{{s,perp}}^anom = {C_s_anom_perp:.10e}")
    assert abs(C_s_anom_par - 5.001512e-3) / 5.001512e-3 < 1e-4

    # 3C. Cu 273K benchmark (Volokitin & Persson PRB 68, 155420 (2003))
    th64, wt64 = np.polynomial.legendre.leggauss(64)
    th64 = 0.25 * np.pi * (th64 + 1.0)
    wt64 = 0.25 * np.pi * wt64
    tan64 = np.tan(th64)
    sec2_wt64 = wt64 / (np.cos(th64)**2)

    def gamma_s_metal(d, T, wp, gam, vF, nonlocal_flag=True):
        ws = np.geomspace(1e4, min(1.5e15, 30.0 * KB * T / HBAR), 140)
        xs = np.unique(np.concatenate([np.geomspace(1e-5, 0.1, 25), np.linspace(0.1, 16.0, 60)]))
        em2 = np.exp(-2.0 * xs)
        vals = np.zeros(len(ws))
        for i, w in enumerate(ws):
            xth = HBAR * w / (2.0 * KB * T)
            if xth > 300.0:
                continue
            tpref = (KB * T / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * T * np.sinh(xth)**2))
            k0 = w / C0
            kap = xs / d
            q2 = kap**2 + k0**2
            q = np.sqrt(q2)
            kz = 1j * kap
            if not nonlocal_flag:
                eps = 1.0 - wp**2 / (w * (w + 1j * gam))
                kzm = np.sqrt(eps * k0**2 - q2 + 0j)
                kzm = np.where(kzm.imag < 0, -kzm, kzm)
                Rs = (kz - kzm) / (kz + kzm)
            else:
                scale = np.maximum(q, np.sqrt(wp**2 / C0**2 * (w / max(gam, w))) + 1e7)[:, None]
                qz = scale * tan64[None, :]
                dqz = scale * sec2_wt64[None, :]
                Q = np.sqrt(q2[:, None] + qz**2)
                u = (w + 1j * gam) / (Q * vF)
                ft = f_t_vec(u)
                eps_t = 1.0 - (wp**2 / (w * (w + 1j * gam))) * ft
                Zs = (2j / np.pi) * np.sum(dqz / ((k0**2) * eps_t - Q**2), axis=1)
                Rs = (kz * Zs - 1.0) / (kz * Zs + 1.0)
            Ts = 4.0 * (Rs.imag**2) * em2 / np.abs(1.0 - (Rs**2) * em2)**2
            vals[i] = w * tpref * np.trapezoid((q2 * kap / d) * Ts, xs) / (4.0 * np.pi)
        return np.trapezoid(vals, np.log(ws))

    print("\nCu (T=273K, wp=1.6e16, gam=2.5e13) benchmark vs Exact Asymptote & VP 2003 Eq. (58):")
    for d in [10e-9, 100e-9, 1e-6]:
        g_loc = gamma_s_metal(d, 273.0, WP_CU, GAM_CU_273, VF_CU, False)
        g_nl = gamma_s_metal(d, 273.0, WP_CU, GAM_CU_273, VF_CU, True)
        g_asym = C_s_par * MU0 * SIG_CU_273 * KB * 273.0 / (d**2)
        g_vp58 = 0.25 * MU0 * SIG_CU_273 * KB * 273.0 / (d**2)
        print(f"  d={d*1e9:6.1f}nm: Local={g_loc:.4e} | Nonlocal={g_nl:.4e} | Asym={g_asym:.4e} ({g_loc/g_asym:.4f}) | VP58/Loc={g_vp58/g_loc:.1f}x")
    # At d=1 um, local full integral matches our exact asymptote within 2%
    g_cu_1um = gamma_s_metal(1e-6, 273.0, WP_CU, GAM_CU_273, VF_CU, False)
    assert abs(g_cu_1um / (C_s_par * MU0 * SIG_CU_273 * KB * 273.0 / 1e-12) - 1.0) < 0.02

    print("\nAu s-wave Thermal Casimir Friction: Local Drude vs Kliewer-Fuchs Nonlocal (Anomalous Skin Effect):")
    au_table = {}
    for d in [10e-9, 50e-9, 100e-9, 154e-9, 500e-9]:
        g_anom_4K = C_s_anom_par * (WP_AU**2 * KB * 4.0) / (C0**2 * VF_AU * d)
        for label, T, rrr in [("300K (RRR=1)", 300.0, 1.0), ("77K (RRR=5)", 77.0, 5.0),
                              ("4K (RRR=100)", 4.0, 100.0), ("4K (RRR=1000)", 4.0, 1000.0)]:
            gam = GAM_AU_300 / rrr
            gl = gamma_s_metal(d, T, WP_AU, gam, VF_AU, False)
            gn = gamma_s_metal(d, T, WP_AU, gam, VF_AU, True)
            au_table[(d, label)] = (gl, gn)
            extra = f" | Anom4K_asym={g_anom_4K:.3e}" if label == "4K (RRR=1000)" else ""
            print(f"  d={d*1e9:5.1f}nm | {label:14s} | Local={gl:.4e} | Nonlocal={gn:.4e} | NL/Loc={gn/gl:.4f}{extra}")

    # Assert dramatic cryogenic suppression & RRR saturation
    assert au_table[(100e-9, "4K (RRR=1000)")][1] / au_table[(100e-9, "4K (RRR=1000)")][0] < 0.012
    assert au_table[(10e-9, "4K (RRR=1000)")][1] / au_table[(10e-9, "4K (RRR=1000)")][0] < 0.002
    # Assert cooling 300K -> 4K reduces nonlocal friction while local Drude falsely increases it
    assert au_table[(100e-9, "4K (RRR=100)")][0] > au_table[(100e-9, "300K (RRR=1)")][0]
    assert au_table[(100e-9, "4K (RRR=100)")][1] < 0.15 * au_table[(100e-9, "300K (RRR=1)")][1]
    return C_s_par, C_s_perp, C_s_anom_par, au_table

# =============================================================================
# Section 4: Patch-Potential Ohmic Friction, Trapped-Charge NCF, Particle Bounds,
#            and Quantitative Audit of arXiv:2403.06051
# =============================================================================
def verify_section_4(au_table, plate_res):
    print("\n" + "=" * 78)
    print("SECTION 4: Patch-Potential Friction, Trapped-Charge NCF, Particles & 2403.06051 Audit")
    print("=" * 78)

    # 4A. Behunin et al. (2012) [arXiv:1108.1761] Au patch spectra:
    # Sharp-cutoff, Exponential, and Exact Quasi-Local circular-patch model (uniform diameter in [25, 300] nm)
    V_rms = 80.8e-3
    l_min, l_max = 25e-9, 300e-9
    k_min, k_max = 2.0 * np.pi / l_max, 2.0 * np.pi / l_min

    # Precompute Behunin quasi-local spectrum C_QL[k] = 4 pi V_rms^2 / (l_max - l_min) * int_{l_min}^{l_max} J_1(k l/2)^2 / k^2 dl
    l_pts, l_wts = np.polynomial.legendre.leggauss(64)
    l_grid = 0.5 * (l_max - l_min) * l_pts + 0.5 * (l_max + l_min)
    l_w = 0.5 * l_wts  # normalized so sum(l_w) = 1 (uniform Pi(l) = 1/(l_max - l_min))
    l2_mean = np.sum(l_w * l_grid**2)

    def C_QL(k):
        if k < 1e-10:
            return 0.25 * np.pi * l2_mean * (V_rms**2)
        j1 = special.j1(0.5 * k * l_grid)
        return 4.0 * np.pi * (V_rms**2) * np.sum(l_w * (j1**2)) / (k**2)

    # Verify Behunin normalization: (1/(2pi)) int_0^inf dk k C_QL[k] == V_rms^2
    norm_ql, _ = integrate.quad(lambda k: k * C_QL(k) / (2.0 * np.pi), 0.0, 2e9, limit=200, epsrel=1e-6)
    print(f"Behunin QL spectrum check: int dk k C_QL/(2pi) / V_rms^2 = {norm_ql / V_rms**2:.5f} (exact=1.0), sqrt(<l^2>)={np.sqrt(l2_mean)*1e9:.1f}nm")
    assert abs(norm_ql / V_rms**2 - 1.0) < 0.01

    print("\nAu Patch-Potential Ohmic Friction vs Clean-Au s-Wave Casimir Friction (T=300K):")
    def inv_sinh2(x):
        if x > 350.0:
            return 0.0
        em2 = np.exp(-2.0 * x)
        return 4.0 * em2 / ((1.0 - em2)**2)

    for d in [10e-9, 100e-9, 154e-9, 500e-9, 2000e-9]:
        # Identical Au plates: (eps0^2 / (4 pi)) * (2 / sigma) * int_0^inf dk k^4 C[k] / sinh^2(kd)
        C0_sc = 4.0 * np.pi * V_rms**2 / (k_max**2 - k_min**2)
        val_sc, _ = integrate.quad(lambda k: (k**4) * inv_sinh2(k * d), k_min, k_max, epsabs=1e-30, epsrel=1e-11)
        gp_sc = (EPS0**2 / (2.0 * np.pi * SIG_AU_300)) * C0_sc * val_sc

        val_ql, _ = integrate.quad(lambda k: (k**4) * C_QL(k) * inv_sinh2(k * d), 0.0, min(2e9, 40.0 / d), epsabs=1e-30, epsrel=1e-9, limit=200)
        gp_ql = (EPS0**2 / (2.0 * np.pi * SIG_AU_300)) * val_ql

        # Exact large-gap asymptote (d >> l_max): pi^4 eps0^2 <l^2> V_rms^2 / (240 sigma d^5)
        gp_ql_asym = (np.pi**4) * (EPS0**2) * l2_mean * (V_rms**2) / (240.0 * SIG_AU_300 * (d**5))

        ell_p = 100e-9
        val_ex, _ = integrate.quad(
            lambda k: (k**4) * (2.0 * np.pi * V_rms**2 * ell_p**2 / ((1.0 + (k * ell_p)**2)**1.5)) * inv_sinh2(k * d),
            0.0, 50.0 / d, epsabs=1e-30, epsrel=1e-10
        )
        gp_ex = (EPS0**2 / (2.0 * np.pi * SIG_AU_300)) * val_ex

        if d in [10e-9, 100e-9, 154e-9, 500e-9]:
            g_au_nl = au_table[(d, "300K (RRR=1)")][1]
            print(f"  d={d*1e9:6.1f}nm | Sharp={gp_sc:.3e} | Behunin_QL={gp_ql:.3e} (d^-5 asym={gp_ql_asym:.3e}) | Exp100nm={gp_ex:.3e} | Au_s_NL/QL={g_au_nl/gp_ql:.2e}x")
            if d >= 100e-9:
                assert g_au_nl / gp_ql > 1e4
        else:
            print(f"  d={d*1e9:6.1f}nm | Behunin_QL={gp_ql:.3e} | d^-5 asym={gp_ql_asym:.3e} (ratio={gp_ql/gp_ql_asym:.5f})")
            assert abs(gp_ql / gp_ql_asym - 1.0) < 0.01

    # 4B. Quantitative Audit of arXiv:2403.06051 (70 um diameter => R=35 um Au sphere at d=154 nm, T=300 K)
    R_sph = 35e-6
    d_exp = 154e-9
    A_eff_static = (2.0 / 3.0) * np.pi * R_sph * d_exp   # 1.129e-11 m^2 (reported 1.13e-11 m^2 in 2403.06051)
    A_eff_swave = 2.0 * np.pi * R_sph * d_exp            # 3.387e-11 m^2 (PFA effective area for 1/d^2 s-wave drag)
    g_au_154_nl = au_table[(154e-9, "300K (RRR=1)")][1]
    # Also compute exact EM normal s-wave at 154 nm
    ws_n = np.geomspace(1e4, 1.5e15, 250)
    xs_n = np.unique(np.concatenate([np.geomspace(1e-5, 0.1, 25), np.linspace(0.1, 18.0, 80)]))
    em2_n = np.exp(-2.0 * xs_n)
    vs_perp = np.zeros(len(ws_n))
    for i, w in enumerate(ws_n):
        xth = HBAR * w / (2.0 * KB * 300.0)
        if xth > 300.0:
            continue
        tpref = (KB * 300.0 / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * 300.0 * np.sinh(xth)**2))
        eps = eps_Au(w)
        k0 = w / C0
        kap = xs_n / d_exp
        q2 = kap**2 + k0**2
        kz = 1j * kap
        kzm = np.sqrt(eps * k0**2 - q2 + 0j)
        kzm = np.where(kzm.imag < 0, -kzm, kzm)
        Rs = (kz - kzm) / (kz + kzm)
        Ts = 4.0 * (Rs.imag**2) * em2_n / np.abs(1.0 - (Rs**2) * em2_n)**2
        Ms_perp = Ts + 8.0 * (em2_n**2) * (((Rs**2).imag)**2) / np.abs(1.0 - (Rs**2) * em2_n)**4
        vs_perp[i] = w * tpref * np.trapezoid((kap**3 / d_exp) * Ms_perp, xs_n) / (2.0 * np.pi)
    g_au_154_perp = np.trapezoid(vs_perp, np.log(ws_n))
    ratio_par = 783.0 / g_au_154_nl
    ratio_perp = 783.0 / g_au_154_perp
    Gamma_sp_mech = 783.0 * A_eff_static
    Gamma_sp_em_par = A_eff_swave * g_au_154_nl
    Gamma_sp_em_perp = A_eff_swave * g_au_154_perp
    print("\nQuantitative Audit of arXiv:2403.06051 (70 um dia => R=35 um Au sphere at d=154 nm, T=300 K):")
    print(f"  EM Au parallel (nonlocal s-wave): {g_au_154_nl:.4e} kg s^-1 m^-2  (783 / EM_par  = {ratio_par:.2e}x)")
    print(f"  EM Au normal   (local s-wave)   : {g_au_154_perp:.4e} kg s^-1 m^-2  (783 / EM_perp = {ratio_perp:.2e}x)")
    print(f"  Total sphere-plate drag: EM_par(A=2piRd={A_eff_swave:.3e})={Gamma_sp_em_par:.3e} kg/s, EM_perp={Gamma_sp_em_perp:.3e} kg/s vs Mech(A=2piRd/3={A_eff_static:.3e})={Gamma_sp_mech:.3e} kg/s (Mech/EM_par={Gamma_sp_mech/Gamma_sp_em_par:.2e}x)")
    assert ratio_par > 3.5e10 and ratio_perp > 1.5e10
    assert Gamma_sp_mech / Gamma_sp_em_par > 1.3e10

    # Finite-velocity Doppler saturation check for Meta5kHz (d=100nm, T=300K, exact 2403.06051 SM Sec. II model)
    wT_5k = 2.0 * np.pi * 5000.0
    ws_5k = np.sqrt(wT_5k**2 + (10.0 / 11.0) * 5.0e9)  # Re(eps(ws)) = -1 => 2pi * 1.184e4 Hz (matches 2403.06051!)
    def F_vel_meta5k(v):
        u_res = 2.0 * ws_5k * 100e-9 / max(v, 1e-12)
        u_parts = [np.geomspace(1e-3, 0.2, 15), np.linspace(0.2, 10.0, 60)]
        if 0.05 < u_res < 12.0:
            du_w = max(0.02, 5.0 * (2.0 * np.pi * 100.0) * 100e-9 / v)
            u_parts.append(np.linspace(max(0.01, u_res - 3.0 * du_w), u_res + 3.0 * du_w, 60))
        us = np.unique(np.concatenate(u_parts))
        ys = np.unique(np.concatenate([np.geomspace(1e-3, 0.2, 15), np.linspace(0.2, 10.0, 45)]))
        w_pos = np.unique(np.concatenate([
            np.linspace(1e-3 * wT_5k, 0.8 * wT_5k, 25),
            np.linspace(0.8 * wT_5k, 3.0 * wT_5k, 280),
            np.linspace(3.0 * wT_5k, 8.0 * wT_5k, 30),
        ]))
        ws = np.concatenate([-w_pos[::-1], w_pos])
        tot_u = np.zeros(len(us))
        for iu, u in enumerate(us):
            dv = (u / 100e-9) * v
            wa = np.sort(np.unique(np.concatenate([ws, ws - dv])))
            w1, w2 = wa, wa + dv
            m = (np.abs(w1) > 1e-6 * wT_5k) & (np.abs(w2) > 1e-6 * wT_5k)
            w1, w2 = w1[m], w2[m]
            e1, e2 = eps_meta5k(w1), eps_meta5k(w2)
            R1, R2 = (e1 - 1.0) / (e1 + 1.0), (e2 - 1.0) / (e2 + 1.0)
            num_w = 4.0 * (R1.imag / w1) * (R2.imag / w2)
            R12 = R1 * R2
            em2 = np.exp(-2.0 * np.sqrt(u**2 + ys**2))[:, None]
            integ = (num_w[None, :] * em2) / (np.abs(1.0 - R12[None, :] * em2)**2)
            inner_y = np.trapezoid(integ, ys, axis=0)
            tot_u[iu] = (u**2) * np.trapezoid(inner_y, w1)
        return (KB * 300.0 * v / (4.0 * np.pi**3 * (100e-9)**4)) * np.trapezoid(tot_u, us)

    F_lin = F_vel_meta5k(1e-6)
    F_sat = F_vel_meta5k(2e-4)
    F_dip = F_vel_meta5k(1e-3)
    F_res = F_vel_meta5k(5.2e-3)
    print(f"Meta5kHz finite-v Doppler curve (d=100nm, T=300K, f_s={ws_5k/(2*np.pi):.0f} Hz): v=1e-6 => F/(Av)={F_lin/1e-6:.2f}, v=2e-4 => F/A={F_sat:.3e}, v=1e-3 => F/A={F_dip:.3e}, v=5.2e-3 (Cherenkov) => F/A={F_res:.3e} N/m^2")
    assert abs(F_lin / 1e-6 / plate_res[("Meta5k", 300.0)][2] - 1.0) < 0.03
    assert F_dip < F_sat and F_res > 5.0 * F_dip

    # 4C. Arabmoheghi et al. (2025) [arXiv:2509.10237] thermal floor & trapped-charge NCF
    S_F_th = 3.0e-36  # N^2/Hz
    Gamma_th = S_F_th / (4.0 * KB * 300.0)
    eps_r_SiO2, tand = 3.9, 1.0e-4
    Omega_m = 2.0 * np.pi * 5.0e5
    im_rp_diel = 2.0 * eps_r_SiO2 * tand / ((eps_r_SiO2 + 1.0)**2)
    Gamma_q_lo = (1.2e13) * (E_CHG**2 / (32.0 * np.pi * EPS0 * (100e-9)**3 * Omega_m)) * im_rp_diel
    Gamma_q_hi = (8.3e13) * (E_CHG**2 / (32.0 * np.pi * EPS0 * (100e-9)**3 * Omega_m)) * im_rp_diel
    A_min_Au_100 = Gamma_th / au_table[(100e-9, "300K (RRR=1)")][1]
    A_min_Au_50 = Gamma_th / au_table[(50e-9, "300K (RRR=1)")][1]
    print("\nArabmoheghi et al. (2025) [2509.10237] Trapped-Charge NCF & Ultracoherent Floor (T=300K):")
    print(f"  Thermal damping floor (S_F=3 aN^2/Hz): Gamma_th = {Gamma_th:.3e} kg/s")
    print(f"  Uncorrelated trapped charges (1.2-8.3e9 e/cm^2, d=100nm, f=500kHz, tan_d=1e-4): {Gamma_q_lo:.3e} to {Gamma_q_hi:.3e} kg s^-1 m^-2")
    print(f"  Ratio Trapped-Charge / SiO2-Bound = {Gamma_q_lo / plate_res[('SiO2', 300.0)][3]:.0f}x to {Gamma_q_hi / plate_res[('SiO2', 300.0)][3]:.0f}x")
    print(f"  Min clean-Au plate area for SNR=1 at Gamma_th: A_min(100nm)={A_min_Au_100:.2e} m^2 (L={np.sqrt(A_min_Au_100)*1e6:.1f} um), A_min(50nm)={A_min_Au_50:.2e} m^2 (L={np.sqrt(A_min_Au_50)*1e6:.1f} um)")
    assert Gamma_q_lo > 400.0 * plate_res[("SiO2", 300.0)][3]

    # 4D. Particle-surface numbers (87Rb atom, SiO2/SiC/BST/Au nanoparticles at z_a = 100 nm, T = 300 K)
    alpha0_Rb = 4.73e-29 * (4.0 * np.pi * EPS0)
    def rb_muT(z_a, T, sigma):
        return (3.0 / (256.0 * np.pi)) * (alpha0_Rb**2) * ((KB * T)**2) / (HBAR * (sigma**2) * (z_a**8))

    print("\nParticle-Surface Thermal Friction (z_a = 100 nm, T = 300 K):")
    rb_au_100 = rb_muT(100e-9, 300.0, SIG_AU_300)
    rb_si_100 = rb_muT(100e-9, 300.0, 1.0)
    print(f"  87Rb atom (spin-momentum locked -mu_T^r/mu_T^t = 1/2): above Au = {rb_au_100:.3e} kg/s | above Si(1 S/m) = {rb_si_100:.3e} kg/s")

    R_np = 10e-9
    V_np = (4.0 / 3.0) * np.pi * (R_np**3)
    w_ir = np.unique(np.concatenate([np.geomspace(1e9, 5e13, 100), np.linspace(5e13, 2.8e14, 1000), np.geomspace(2.8e14, 2e15, 80)]))
    w_bst = np.unique(np.concatenate([np.geomspace(1e5, 4e9, 100), np.linspace(4e9, 1.6e10, 1200), np.geomspace(1.6e10, 1e13, 80)]))
    for name, fn, wg in [("SiO2/SiO2", eps_SiO2, w_ir), ("SiC/SiC", eps_SiC, w_ir), ("BST/BST", eps_BST, w_bst)]:
        vs, vb = np.zeros(len(wg)), np.zeros(len(wg))
        for i, w in enumerate(wg):
            xth = HBAR * w / (2.0 * KB * 300.0)
            if xth > 300.0:
                continue
            tpref = (KB * 300.0 / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * 300.0 * np.sinh(xth)**2))
            eps = fn(w); chi = eps - 1.0
            a_sph = 3.0 * EPS0 * V_np * chi / (chi + 3.0)
            Rp = chi / (chi + 2.0)
            dm, _, _, b = d_min_chi(chi)
            vs[i] = w * tpref * (3.0 / (4.0 * np.pi * EPS0 * (100e-9)**5)) * a_sph.imag * Rp.imag
            vb[i] = w * tpref * (3.0 * V_np / (8.0 * np.pi * (100e-9)**5)) * ((b / dm)**2)
        gs, gb = np.trapezoid(vs, np.log(wg)), np.trapezoid(vb, np.log(wg))
        assert gs < gb
        print(f"  {name:10s} NP(R=10nm): Sphere={gs:.3e} kg/s | Shape-indep Dipolar Bnd={gb:.3e} kg/s ({gb/gs:.1f}x)")

    # Au NP electric vs magnetic eddy-current drag
    w_au = np.geomspace(1e5, 1.5e15, 220)
    xs_np = np.unique(np.concatenate([np.geomspace(1e-4, 0.1, 20), np.linspace(0.1, 18.0, 80)]))
    ve, vm = np.zeros(len(w_au)), np.zeros(len(w_au))
    for i, w in enumerate(w_au):
        xth = HBAR * w / (2.0 * KB * 300.0)
        if xth > 300.0:
            continue
        tpref = (KB * 300.0 / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * 300.0 * np.sinh(xth)**2))
        eps = eps_Au(w); k0 = w / C0
        a_e = 4.0 * np.pi * EPS0 * (R_np**3) * (eps - 1.0) / (eps + 2.0)
        kmR = np.sqrt(eps + 0j) * k0 * R_np
        a_m = 2.0 * np.pi * (R_np**3) * ((kmR**2) / 15.0 + 2.0 * (kmR**4) / 315.0) if abs(kmR) < 1e-3 else -2.0 * np.pi * (R_np**3) * (1.0 - 3.0 / (kmR**2) + 3.0 / (kmR * np.tan(kmR)))
        kap = xs_np / 100e-9; q2 = kap**2 + k0**2; kz = 1j * kap
        kzm = np.sqrt(eps * k0**2 - q2 + 0j); kzm = np.where(kzm.imag < 0, -kzm, kzm)
        Rp = (eps * kz - kzm) / (eps * kz + kzm)
        Rs = (kz - kzm) / (kz + kzm)
        ve[i] = w * tpref * (1.0 / np.pi) * np.trapezoid((q2 * kap**2 / 100e-9) * (a_e.imag / EPS0) * Rp.imag * np.exp(-2.0 * xs_np), xs_np)
        vm[i] = w * tpref * (1.0 / np.pi) * np.trapezoid((q2 * kap**2 / 100e-9) * a_m.imag * Rs.imag * np.exp(-2.0 * xs_np), xs_np)
    ge_au, gm_au = np.trapezoid(ve, np.log(w_au)), np.trapezoid(vm, np.log(w_au))
    print(f"  Au/Au      NP(R=10nm): Electric p-pol={ge_au:.3e} kg/s | Magnetic s-pol={gm_au:.3e} kg/s (s/p = {gm_au/ge_au:.2e}x)")
    assert gm_au > 1e6 * ge_au


if __name__ == "__main__":
    t_start = time.time()
    verify_section_1()
    plate_res = verify_section_2()
    _, _, _, au_table = verify_section_3()
    verify_section_4(au_table, plate_res)
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")
    print("=" * 78)
